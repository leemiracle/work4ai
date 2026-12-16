# Page: Overview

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

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Gruntfile.js
- afterwriting.zip
- bundle/js/afterwriting.js
- dev.html
- html/afterwriting.html
- html/index.html
- index.html
- js/main.js
- js/utils/common.js
- package-lock.json
- package.json

</details>



This document provides an overview of the afterwriting-labs project structure, explaining how the codebase is organized and how different components fit together. For information about getting started with the project, see [Getting Started](#1.2).

## Overview

afterwriting-labs is a tool for post-processing Fountain screenplays, offering PDF generation, script analysis, and editing capabilities. The codebase follows a plugin-based architecture built on top of RequireJS for module loading and Protoplast for dependency injection.

Sources: [package.json:1-87](), [js/main.js:1-62]()

## Directory Structure

```mermaid
graph TD
    subgraph "Root"
        root["afterwriting-labs"]
    end
    
    subgraph "Source Code"
        js["js/"]
        css["css/"]
        html["html/"]
        fonts["fonts/"]
    end
    
    subgraph "Build Artifacts"
        bundle["bundle/"]
        afterwriting["afterwriting.zip"]
    end
    
    subgraph "Documentation"
        doc["docs/"]
    end
    
    subgraph "Testing"
        test["test/"]
    end
    
    subgraph "Configuration"
        package["package.json"]
        gruntfile["Gruntfile.js"]
    end
    
    root --> js
    root --> css
    root --> html
    root --> fonts
    root --> bundle
    root --> afterwriting
    root --> doc
    root --> test
    root --> package
    root --> gruntfile
```

The repository is organized into several key directories:

- **js/**: Contains the application source code, organized by modules and components
- **css/**: Stylesheet files
- **html/**: HTML templates and entry pages
- **fonts/**: Font files used for PDF generation
- **bundle/**: Directory containing the built application (created during build)
- **test/**: Test files (unit, integration, and acceptance tests)
- **docs/**: Documentation files

Sources: [package.json:1-87](), [Gruntfile.js:1-351]()

## JavaScript Code Organization

```mermaid
graph TD
    subgraph "js/"
        bootstrap["bootstrap/"]
        fonts["fonts/"]
        libs["libs/"]
        utils["utils/"]
        modules["(feature modules)"]
        main["main.js"]
    end
    
    subgraph "Key Files"
        main_js["main.js - RequireJS configuration"]
        bootstrap_index["bootstrap/index.js - App initialization"]
    end
    
    js --> bootstrap
    js --> fonts
    js --> libs
    js --> utils
    js --> modules
    js --> main
    
    main --> main_js
    bootstrap --> bootstrap_index
```

The `js/` directory is organized as follows:

- **main.js**: Configures RequireJS paths and dependencies
- **bootstrap/**: Contains startup code for different environments (browser, CLI)
- **libs/**: Third-party libraries
- **fonts/**: JavaScript files related to font handling for PDF generation
- **utils/**: Utility functions and helpers
- *Feature modules*: Various modules for different application features

Sources: [js/main.js:1-62](), [js/utils/common.js:1-8]()

## Application Architecture

The application follows a plugin-based architecture, with clear separation of concerns through the Model-View-Presenter pattern.

```mermaid
graph TD
    subgraph "Entry Points"
        browser["Browser Entry - index.html/afterwriting.html"]
        cli["CLI Entry - awc.js"]
    end
    
    subgraph "Core"
        bootstrap["Bootstrap System"]
        plugins["Plugin System"]
        context["Protoplast Context"]
    end
    
    subgraph "Plugins"
        editor["Editor Plugin"]
        stats["Stats Plugin"]
        preview["Preview Plugin"]
        io["IO Plugin"]
        settings["Settings Plugin"]
        info["Info Plugin"]
    end
    
    subgraph "Models"
        script["Script Model"]
        config["Configuration"]
    end
    
    subgraph "Services"
        parser["Fountain Parser"]
        liner["Fountain Liner"]
        pdfMaker["PDF Maker"]
        storage["Storage Services"]
    end
    
    browser --> bootstrap
    cli --> bootstrap
    bootstrap --> plugins
    bootstrap --> context
    
    plugins --> editor
    plugins --> stats
    plugins --> preview
    plugins --> io
    plugins --> settings
    plugins --> info
    
    editor --> script
    preview --> script
    io --> script
    stats --> script
    
    script --> parser
    script --> liner
    preview --> pdfMaker
    pdfMaker --> parser
    io --> storage
```

The architecture consists of:

1. **Entry Points**: Both browser-based and command-line interfaces
2. **Bootstrap System**: Initializes the application and loads plugins
3. **Plugin System**: Encapsulates different features as plugins
4. **Models**: Store and manage application data
5. **Services**: Provide core functionality like parsing and PDF generation

Sources: [html/index.html:1-21](), [html/afterwriting.html:1-19](), [package.json:16-19]()

## Module Loading and Dependencies

The application uses RequireJS for AMD (Asynchronous Module Definition) module loading. Dependencies are defined in `main.js`:

```mermaid
graph TD
    subgraph "Core Dependencies"
        jquery["jquery"]
        handlebars["handlebars"]
        d3["d3"]
        pdfkit["pdfkit"]
        protoplast["protoplast"]
    end
    
    subgraph "Script Processing"
        awParser["aw-parser"]
        awLiner["aw-liner"]
    end
    
    subgraph "Storage"
        dropbox["dropbox"]
        saveAs["saveAs"]
    end
    
    subgraph "UI Components"
        jqueryUI["jquery-ui"]
        jstree["jstree"]
        impromptu["impromptu"]
    end
    
    main["main.js"] --> jquery
    main --> handlebars
    main --> d3
    main --> pdfkit
    main --> protoplast
    main --> awParser
    main --> awLiner
    main --> dropbox
    main --> saveAs
    main --> jqueryUI
    main --> jstree
    main --> impromptu
```

The RequireJS configuration in `main.js` defines paths to all dependencies and shims for non-AMD libraries. Key dependencies include:

- **jquery**: DOM manipulation
- **handlebars**: HTML templating
- **d3**: Data visualization
- **pdfkit**: PDF generation
- **aw-parser**: Fountain script parser
- **aw-liner**: Line layout for scripts
- **protoplast**: Dependency injection framework
- **dropbox**: Dropbox integration

Sources: [js/main.js:1-62]()

## Build System

The project uses Grunt for building and task automation:

```mermaid
graph TD
    subgraph "Source Files"
        js["JavaScript Files"]
        css["CSS Files"]
        templates["Handlebars Templates"]
        html_files["HTML Files"]
    end
    
    subgraph "Build Tasks"
        clean["clean - Clear build directories"]
        require["requirejs - Bundle JS modules"]
        concat["concat - Combine files"]
        cssmin["cssmin - Minify CSS"]
        copy["copy - Copy static assets"]
        compress["compress - Create ZIP"]
        replace["replace - Update version info"]
    end
    
    subgraph "Build Artifacts"
        bundle_js["bundle/js/afterwriting.js"]
        bundle_css["bundle/css/afterwriting.css"]
        bundle_fonts["bundle/fonts/"]
        bundle_html["index.html, afterwriting.html"]
        zip["afterwriting.zip"]
    end
    
    js --> clean
    css --> clean
    templates --> clean
    html_files --> clean
    
    clean --> require
    require --> concat
    concat --> bundle_js
    
    clean --> cssmin
    cssmin --> bundle_css
    
    clean --> copy
    copy --> bundle_fonts
    copy --> bundle_html
    
    bundle_js --> compress
    bundle_css --> compress
    bundle_fonts --> compress
    bundle_html --> compress
    compress --> zip
    
    html_files --> replace
```

The build process:

1. Cleans previous build artifacts
2. Combines and optimizes JavaScript using RequireJS
3. Minifies CSS files
4. Copies static assets (fonts, HTML)
5. Creates a ZIP archive for distribution

The key Grunt tasks are defined in `Gruntfile.js`, with the main build task combining multiple subtasks:

- **clean**: Remove previous build artifacts
- **handlebars**: Compile templates
- **replace**: Update version information
- **concat**: Combine files
- **requirejs**: Bundle JS modules
- **cssmin**: Minify CSS
- **copy**: Copy static assets
- **compress**: Create ZIP archive

Sources: [Gruntfile.js:1-351]()

## Testing Infrastructure

The project has a comprehensive testing infrastructure:

```mermaid
graph TD
    subgraph "Test Types"
        unit["Unit Tests"]
        integration["Integration Tests"]
        acceptance["Acceptance Tests"]
    end
    
    subgraph "Test Files"
        unit_files["test/unit/**/*.js"]
        integration_files["test/integration/**/*.js"]
        acceptance_files["test/acceptance/spec/**/*.js"]
    end
    
    subgraph "Test Runners"
        runner["test/runner.html"]
        integration_runner["test/integration-runner.html"]
        acceptance_runner["acceptance.html"]
    end
    
    subgraph "Tasks"
        utest["utest"]
        itest["itest"]
        atest["atest"]
        coverage["coverage"]
    end
    
    unit --> unit_files
    integration --> integration_files
    acceptance --> acceptance_files
    
    unit_files --> runner
    integration_files --> integration_runner
    acceptance_files --> acceptance_runner
    
    runner --> utest
    integration_runner --> itest
    acceptance_runner --> atest
    
    utest --> coverage
    itest --> coverage
    atest --> coverage
```

The testing framework includes:

1. **Unit Tests**: Test individual components in isolation
2. **Integration Tests**: Test interactions between components
3. **Acceptance Tests**: Test end-to-end functionality

Test runners are HTML files generated from templates. Test tasks are defined in the Gruntfile and include:

- **utest**: Run unit tests
- **itest**: Run integration tests
- **atest**: Run acceptance tests
- **coverage**: Generate test coverage reports

Sources: [Gruntfile.js:335-346]()

## Entry Points and Bootstrapping

```mermaid
graph TD
    subgraph "Entry Points"
        browser["Browser Entry Points"]
        cli["Command Line Interface"]
    end
    
    subgraph "Browser Endpoints"
        index["index.html - Main Application"]
        afterwriting["afterwriting.html - Offline Version"]
        dev["dev.html - Development Version"]
    end
    
    subgraph "Bootstrapping"
        main_js["main.js - RequireJS Config"]
        bootstrap_index["bootstrap/index.js - App Init"]
        afterwriting_bootstrap["afterwriting-bootstrap.js - Combined File"]
    end
    
    browser --> index
    browser --> afterwriting
    browser --> dev
    
    index --> main_js
    afterwriting --> main_js
    dev --> main_js
    
    main_js --> bootstrap_index
    main_js --> afterwriting_bootstrap
```

The application has multiple entry points:

1. **Browser Entry Points**:
   - `index.html`: Main application in the browser
   - `afterwriting.html`: Offline version
   - `dev.html`: Development version with unminified resources

2. **Command Line Interface**:
   - `awc.js`: CLI tool for PDF generation

The bootstrapping process:
- `main.js` configures RequireJS with paths to dependencies
- `bootstrap/index.js` initializes the application
- During build, these are combined into `afterwriting-bootstrap.js`

Sources: [html/index.html:1-21](), [html/afterwriting.html:1-19](), [dev.html:1-29](), [Gruntfile.js:67-74]()

## Plugin System

The application uses a plugin architecture to encapsulate features:

```mermaid
graph TD
    subgraph "Plugin System"
        bootstrap["Bootstrap"]
        plugins["Plugin Manager"]
        context["Protoplast Context"]
    end
    
    subgraph "Core Plugins"
        editor["Editor Plugin - Script Editing"]
        preview["Preview Plugin - PDF Preview"]
        stats["Stats Plugin - Script Analysis"]
        io["IO Plugin - File Operations"]
        settings["Settings Plugin - Configuration"]
        info["Info Plugin - Documentation"]
    end
    
    subgraph "Plugin Components"
        model["Model - Data"]
        view["View - UI"]
        presenter["Presenter - Logic"]
    end
    
    bootstrap --> plugins
    plugins --> context
    
    plugins --> editor
    plugins --> preview
    plugins --> stats
    plugins --> io
    plugins --> settings
    plugins --> info
    
    editor --> model
    editor --> view
    editor --> presenter
    
    preview --> model
    preview --> view
    preview --> presenter
```

Each plugin follows the Model-View-Presenter pattern:
- **Model**: Manages data and business logic
- **View**: Handles user interface
- **Presenter**: Coordinates between Model and View

The plugin system provides:
- Modular architecture
- Clear separation of concerns
- Extensibility

Sources: [js/main.js:1-62]()

## Conclusion

The afterwriting-labs project has a well-organized structure built around RequireJS for module loading and a plugin-based architecture. The codebase is divided into logical components with clear separation of concerns, making it maintainable and extensible.

The build system uses Grunt to create optimized distributions, and the testing infrastructure ensures code quality through unit, integration, and acceptance tests.

---

# Page: Getting Started

# Getting Started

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



This guide will help you install and begin using 'afterwriting labs, a powerful toolkit for processing screenplays written in Fountain format. Whether you're looking to generate properly formatted PDFs, analyze screenplay statistics, or use the integrated screenplay editor, this document covers the initial setup and basic operations to get you started.

For details about the project structure and organization, see [Project Structure](#1.1). For more advanced usage information about specific features, refer to the relevant sections in [Features](#3).

## Installation Options

'afterwriting labs offers three different ways to use the application, each suited to different needs and workflows.

### Diagram: Installation Methods

```mermaid
graph TD
    User["User"]
    
    subgraph "Installation Options"
        Online["Online Version"]
        Offline["Offline Version"]
        CLI["Command-Line Interface (awc.js)"]
    end
    
    User --> Online
    User --> Offline
    User --> CLI
    
    Online -->|"Visit afterwriting.com"| WebApp["Web Application"]
    Offline -->|"Extract afterwriting.zip & open index.html"| LocalApp["Local Web Application"]
    CLI -->|"npm install -g afterwriting"| NodeApp["Node.js Application"]
    
    WebApp --> Plugins["Plugin System"]
    LocalApp --> Plugins
    NodeApp --> CLIFeatures["PDF Generation<br>Statistics<br>Script Analysis"]
    
    subgraph "Core Plugins"
        EditorPlugin["Editor Plugin"]
        StatsPlugin["Stats Plugin"]
        PreviewPlugin["Preview Plugin"]
        IoPlugin["IO Plugin"]
        SettingsPlugin["Settings Plugin"]
        InfoPlugin["Info Plugin"]
    end
    
    Plugins --> EditorPlugin
    Plugins --> StatsPlugin
    Plugins --> PreviewPlugin
    Plugins --> IoPlugin
    Plugins --> SettingsPlugin
    Plugins --> InfoPlugin
```

Sources: [package.json:1-87](), [README.md:1-37](), [html/index.html:1-21](), [html/afterwriting.html:1-19]()

### Online Version

The easiest way to use 'afterwriting labs:

1. Open your web browser
2. Navigate to [http://afterwriting.com](http://afterwriting.com)
3. The application will initialize after the "Loading..." message disappears

The online version provides all features including cloud storage integration with Dropbox and Google Drive.

Sources: [README.md:21-24](), [html/index.html:1-21]()

### Offline Version

For offline use:

1. Download the offline package from [https://afterwriting.com/afterwriting.zip](https://afterwriting.com/afterwriting.zip)
2. Extract the zip file to a directory on your local machine
3. Open the extracted directory and open `index.html` or `afterwriting.html` in your web browser

The offline version provides the same functionality as the online version except for cloud storage integration.

Sources: [README.md:21-24](), [afterwriting.zip:1-224](), [html/afterwriting.html:1-19]()

### Command-Line Interface (CLI)

To install the CLI version:

1. Ensure Node.js (v0.10.0+) is installed on your system
2. Open a terminal or command prompt
3. Install the package globally with npm:

```bash
npm install -g afterwriting
```

4. Once installed, you can use the `afterwriting` command (which runs the `awc.js` script)

Sources: [package.json:16-19](), [package.json:70-72](), [README.md:25]()

## System Requirements

### Web Versions (Online & Offline)
- Modern web browser with JavaScript enabled
- Internet connection (for online version and cloud storage features)

### Command-Line Interface
- Node.js (version 0.10.0 or later)
- npm (Node Package Manager, typically bundled with Node.js)

Sources: [package.json:70-72]()

## Basic Usage

### Diagram: Script Processing Workflow

```mermaid
graph LR
    FountainScript["Fountain Script"] --> Parser["Fountain Parser"]
    Parser --> Liner["Fountain Liner"]
    Liner --> Processing["Processing"]
    Processing --> Output["Output"]
    
    subgraph "Input Sources"
        LocalFile["Local File"]
        DropboxFile["Dropbox File"]
        GDriveFile["Google Drive File"]
        EditorInput["Editor Input"]
    end
    
    LocalFile --> FountainScript
    DropboxFile --> FountainScript
    GDriveFile --> FountainScript
    EditorInput --> FountainScript
    
    subgraph "Processing Components"
        PdfController["PDF Controller"]
        PdfMaker["PDF Maker"]
        TextStats["Text Stats"]
    end
    
    Processing --> PdfController
    PdfController --> PdfMaker
    Processing --> TextStats
    
    subgraph "Output Options"
        PDFDocument["PDF Document"]
        Statistics["Statistics"]
        Preview["PDF Preview"]
    end
    
    PdfMaker --> PDFDocument
    TextStats --> Statistics
    PDFDocument --> Preview
```

Sources: [js/utils/common.js:1-8]()

### Web Interface Navigation

When you open the application (online or offline), you'll be presented with a user interface consisting of:

1. **Main Navigation**: Menu for accessing different plugins (Editor, PDF, Stats, etc.)
2. **Plugin Panel**: Options and controls specific to the currently active plugin
3. **Main Content Area**: Where you'll edit scripts, preview PDFs, and view statistics

### Opening or Creating a Script

1. Navigate to the "Open" section in the menu
2. Choose one of the following methods:
   - **Create New**: Start with a blank screenplay
   - **Sample**: Load a sample screenplay to explore features
   - **Open File**: Load a Fountain (.fountain) or Final Draft (.fdx) file from your device
   - **Dropbox** (online only): Connect to Dropbox and select a file
   - **Google Drive** (online only): Connect to Google Drive and select a file

Sources: [README.md:12-19]()

### Editing a Script

The editor supports Fountain syntax with helpful features like auto-completion:

1. Navigate to the "Editor" section in the menu
2. Write or edit your screenplay using Fountain syntax
3. The editor will provide syntax highlighting and auto-complete suggestions

Sources: [README.md:17-19]()

### Converting to PDF

To convert your screenplay to a properly formatted PDF:

1. Navigate to the "PDF" section in the menu
2. Configure PDF settings if needed (paper size, margins, font, page numbers, etc.)
3. Click "Generate PDF" to create the PDF
4. Use the preview to check the formatting
5. Click "Save PDF" to download or save the generated file

Sources: [README.md:10]()

### Viewing Statistics

To analyze your screenplay:

1. Navigate to the "Stats" section in the menu
2. Review various statistics and visualizations:
   - Page count and scene distribution
   - Action vs. dialogue ratio
   - Character analysis (speaking time, relationships)
   - Location breakdowns
   - Experimental features like "script pulse"

Sources: [README.md:11-13]()

## Cloud Storage Integration (Online Version Only)

### Diagram: File Storage System

```mermaid
graph TD
    subgraph "User Interface"
        OpenView["Open View"]
        SaveView["Save View"]
    end

    subgraph "Controllers"
        OpenController["Open Controller"]
        SaveController["Save Controller"]
        EditorController["Editor Controller"]
    end

    subgraph "Models"
        IoModel["IO Model"]
        ScriptModel["Script Model"]
    end

    subgraph "Storage Services"
        LocalStorage["Local Storage"]
        Dropbox["Dropbox API"]
        GoogleDrive["Google Drive API"]
    end

    OpenView --> OpenController
    SaveView --> SaveController
    
    OpenController --> IoModel
    SaveController --> IoModel
    OpenController --> ScriptModel
    SaveController --> ScriptModel
    EditorController --> ScriptModel

    OpenController -- "load_file()" --> LocalStorage
    OpenController -- "load_file()" --> Dropbox
    OpenController -- "load_file()" --> GoogleDrive
    
    SaveController -- "save()" --> LocalStorage
    SaveController -- "save()" --> Dropbox
    SaveController -- "save()" --> GoogleDrive
    
    EditorController -- "autoSave" --> SaveController
    EditorController -- "sync" --> OpenController
```

Sources: [README.md:17-18](), [package.json:40-41]()

### Dropbox Integration

To use Dropbox with the online version:

1. Navigate to the "Open" or "Save" section in the menu
2. Select "Dropbox" as the storage option
3. Authorize 'afterwriting to access your Dropbox when prompted
4. Browse and select files from your Dropbox account

Sources: [README.md:17]()

### Google Drive Integration

To use Google Drive with the online version:

1. Navigate to the "Open" or "Save" section in the menu
2. Select "Google Drive" as the storage option
3. Authorize 'afterwriting to access your Google Drive when prompted
4. Browse and select files from your Google Drive

Sources: [README.md:18]()

## Command-Line Usage

The CLI provides a powerful way to process screenplays via the command line. Common usage examples:

Convert a Fountain file to PDF:
```bash
afterwriting --source screenplay.fountain --pdf screenplay.pdf
```

Generate screenplay statistics:
```bash
afterwriting --source screenplay.fountain --stats
```

For a complete list of available options:
```bash
afterwriting --help
```

Sources: [package.json:16-19](), [README.md:25]()

## Next Steps

Now that you're familiar with the basics of 'afterwriting labs, you might want to explore:

- Advanced PDF customization options in the [Settings Plugin](#3.2)
- Detailed screenplay statistics in the [Stats Plugin](#3.5)
- Additional information about the command-line interface in the [CLI Documentation](#6.1)
- Details about file storage options in [File Storage](#3.3)

Sources: [README.md:8-19](), [js/utils/common.js:1-8]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- js/bootstrap.js
- js/plugin/editor/controller/editor-controller.js
- js/plugin/editor/editor-plugin.js
- js/plugin/editor/view/editor-view-presenter.js
- js/plugin/io/io-plugin.js
- js/plugin/preview/preview-plugin.js
- js/plugin/settings/controller/settings-controller.js
- js/plugin/settings/settings-plugin.js
- js/plugin/stats/stats-plugin.js
- js/view/app-view.js
- test/acceptance/setup.js

</details>



## Introduction

This document explains the fundamental architectural patterns and design of the afterwriting-labs application. It describes the key components, their interactions, and the core design principles that form the foundation of the system. For information about specific features like the Fountain Parser or PDF generation, see [Features](#3).

## Architectural Overview

AfterWriting Labs is built using a modular, plugin-based architecture centered around the Protoplast framework, which provides dependency injection and component management capabilities. The system follows the Model-View-Presenter (MVP) pattern for UI components and uses a publish-subscribe pattern for communication between components.

### Core Architecture Diagram

```mermaid
graph TD
    subgraph "Application Initialization"
        Bootstrap["Bootstrap"]
        Config["Config"]
    end

    subgraph "Foundation Layer"
        Context["Protoplast Context"]
        EventBus["Event Bus (pub/sub)"]
    end

    subgraph "Core System"
        Plugin["Plugin System"]
        AppView["App View"]
    end

    subgraph "Plugins"
        EditorPlugin["Editor Plugin"]
        IoPlugin["IO Plugin"]
        PreviewPlugin["Preview Plugin"]
        StatsPlugin["Stats Plugin"]
        SettingsPlugin["Settings Plugin"]
    end

    Bootstrap --> Context
    Bootstrap --> AppView
    Bootstrap --> EventBus
    Context --> Plugin
    Config --> Context
    Plugin --> EditorPlugin
    Plugin --> IoPlugin
    Plugin --> PreviewPlugin
    Plugin --> StatsPlugin
    Plugin --> SettingsPlugin
    AppView --> BubbleTheme["Bubble Theme"]
```

Sources: [js/bootstrap.js](), [js/plugin/editor/editor-plugin.js](), [js/plugin/io/io-plugin.js](), [js/plugin/preview/preview-plugin.js](), [js/plugin/stats/stats-plugin.js](), [js/plugin/settings/settings-plugin.js](), [js/view/app-view.js]()

## Bootstrap System

The Bootstrap system initializes the application, sets up the dependency injection context, and renders the main view. It's implemented in [js/bootstrap.js]() and follows a specific sequence of operations:

1. Create and configure a Protoplast Context for dependency injection
2. Register components with the Context
3. Build the Context to resolve dependencies
4. Create and render the main view
5. Publish the 'app/init' event to trigger plugin initialization

### Bootstrap Sequence Diagram

```mermaid
sequenceDiagram
    participant App as "Application Entry"
    participant Bootstrap as "Bootstrap"
    participant Context as "Protoplast Context"
    participant Config as "Config"
    participant MainView as "Main View"
    participant Plugins as "Plugins"

    App->>Bootstrap: init(Config)
    Bootstrap->>Bootstrap: _bootstrap(Config)
    Bootstrap->>Context: create()
    Bootstrap->>Config: init(context)
    Bootstrap->>Context: register(this)
    Bootstrap->>Context: build()
    Context-->>Bootstrap: _onContextReady()
    Bootstrap->>MainView: create()
    Bootstrap->>App: pub('app/init')
    App->>Plugins: initialize
```

Sources: [js/bootstrap.js:19-53](), [test/acceptance/setup.js:5-14]()

Key aspects of the Bootstrap implementation:

1. The `init` method receives a `Config` object that specifies what components to register with the context
2. The `_bootstrap` method creates the Protoplast Context and initializes it
3. The `_onContextReady` handler creates the main view when dependencies are resolved
4. Finally, it publishes the 'app/init' event to trigger initialization of other components

## Plugin Architecture

The application's functionality is organized into plugins that encapsulate specific features. Each plugin is responsible for registering its components (controllers, models, views) with the Protoplast Context.

### Plugin System Diagram

```mermaid
graph TD
    subgraph "Core Plugin Infrastructure"
        Plugin["Core Plugin Base Class"]
    end

    subgraph "Feature Plugins"
        EditorPlugin["Editor Plugin"]
        IoPlugin["IO Plugin"]
        PreviewPlugin["Preview Plugin"]
        StatsPlugin["Stats Plugin"]
        SettingsPlugin["Settings Plugin"]
    end

    subgraph "Plugin Components (Example: Editor)"
        EditorPlugin --> EditorModel["Editor Model"]
        EditorPlugin --> EditorController["Editor Controller"]
        EditorPlugin --> InitEditorController["Init Editor Controller"]
    end

    Plugin --> EditorPlugin
    Plugin --> IoPlugin
    Plugin --> PreviewPlugin
    Plugin --> StatsPlugin
    Plugin --> SettingsPlugin
```

Sources: [js/plugin/editor/editor-plugin.js](), [js/plugin/io/io-plugin.js](), [js/plugin/preview/preview-plugin.js](), [js/plugin/stats/stats-plugin.js](), [js/plugin/settings/settings-plugin.js]()

Each plugin typically consists of:

1. A main plugin class that extends the core `Plugin` class
2. An initialization controller that sets up the plugin
3. Domain-specific controllers that implement the plugin's functionality
4. Models that store the plugin's data

For example, the Editor Plugin [js/plugin/editor/editor-plugin.js:8-19]() registers:
- `InitEditorController` - handles plugin initialization
- `EditorModel` - stores editor state (cursor position, settings)
- `EditorController` - implements editor operations (auto-save, sync)

## Dependency Injection

The application uses Protoplast's Context for dependency injection. Components declare their dependencies using the `inject` property, and the Context resolves and injects these dependencies at runtime.

### Dependency Injection Diagram

```mermaid
graph TD
    subgraph "Protoplast Context"
        Registration["Component Registration"]
        Resolution["Dependency Resolution"]
        Injection["Dependency Injection"]
    end

    subgraph "Component"
        DependencyDeclaration["Dependency Declaration"]
        ComponentMethods["Component Methods"]
    end

    subgraph "Dependency Types"
        NamedDependency["Named Dependency: inject: 'name'"]
        TypeDependency["Type Dependency: inject: Type"]
    end

    Registration --> NamedRegistration["context.register('name', instance)"]
    Registration --> TypeRegistration["context.register(instance)"]

    DependencyDeclaration --> NamedDependency
    DependencyDeclaration --> TypeDependency

    Resolution --> DependencyDeclaration
    Injection --> ComponentMethods
```

Sources: [js/plugin/editor/controller/editor-controller.js:14-34](), [js/plugin/settings/controller/settings-controller.js:8-26]()

Example of dependency declaration from `EditorController` [js/plugin/editor/controller/editor-controller.js:14-34]():

```
pub: {
    inject: 'pub'
},
scriptModel: {
    inject: 'script'
},
ioModel: {
    inject: IoModel
},
editorModel: {
    inject: EditorModel
},
themeController: {
    inject: ThemeController
}
```

The Context supports two types of dependency injection:
1. **Named dependencies** - injected by name (e.g., 'pub', 'script')
2. **Type dependencies** - injected by type (e.g., IoModel, EditorModel)

## Model-View-Presenter Pattern

The UI components follow the Model-View-Presenter (MVP) pattern, which separates the UI (View) from the data (Model) with a Presenter that handles the interaction logic.

### Model-View-Presenter Diagram

```mermaid
graph TD
    subgraph "MVP Components"
        Model["Model (Data)"]
        View["View (UI)"]
        Presenter["Presenter (Logic)"]
    end

    subgraph "Communication"
        ViewEvents["View Events"]
        ModelEvents["Model Events"]
        ViewUpdate["View Updates"]
        ModelUpdate["Model Updates"]
    end

    View -- "Triggers" --> ViewEvents
    ViewEvents -- "Handled by" --> Presenter
    Presenter -- "Updates" --> Model
    Model -- "Triggers" --> ModelEvents
    ModelEvents -- "Handled by" --> Presenter
    Presenter -- "Updates" --> View

    View -- "Declares presenter in $meta" --> Presenter
    Presenter -- "Injected with" --> Model
    Presenter -- "References" --> View
```

Sources: [js/plugin/editor/view/editor-view-presenter.js](), [js/view/app-view.js]()

The MVP pattern in the application works as follows:

1. **View** - Renders the UI and captures user interactions
   - Declares its presenter in the `$meta` property
   - Triggers events when the user interacts with it

2. **Presenter** - Contains the interaction logic
   - Is injected with the model and references the view
   - Handles view events and updates the model
   - Observes model changes and updates the view

3. **Model** - Contains the application data
   - Stores the state and business logic
   - Triggers events when its data changes

Example MVP implementation from `EditorViewPresenter` [js/plugin/editor/view/editor-view-presenter.js:27-68]():

```
init: function() {
    BaseSectionViewPresenter.init.call(this);
    // Handle view events
    this.view.on('editorContentChanged', this._editorContentChanged, this);
    // Bind model to view
    Protoplast.utils.bindProperty(this.editorModel, 'isSyncEnabled', this.view, 'isSyncEnabled');
    // Observe model changes
    Protoplast.utils.bind(this.scriptModel, 'script', function() {
        this.view.content = this.scriptModel.script;
    }.bind(this));
}
```

## Event System

The application uses a publish-subscribe (pub/sub) pattern for communication between components. This enables loose coupling and modular design.

### Event System Diagram

```mermaid
graph LR
    subgraph "Components"
        Publisher["Publisher Component"]
        Subscriber1["Subscriber Component 1"]
        Subscriber2["Subscriber Component 2"]
    end

    subgraph "Event Bus"
        Events["Event Registry"]
        Dispatch["Event Dispatcher"]
    end

    Publisher -- "pub('event/name', data)" --> Dispatch
    Dispatch -- "Notify" --> Events
    Events -- "Trigger handlers" --> Subscriber1
    Events -- "Trigger handlers" --> Subscriber2

    Subscriber1 -- "sub: 'event/name'" --> Events
    Subscriber2 -- "subscribe('event/name', handler)" --> Events
```

Sources: [js/bootstrap.js:47](), [js/plugin/settings/controller/settings-controller.js:37-50](), [js/plugin/editor/controller/editor-controller.js:97-102]()

Components can interact with the event system in several ways:

1. **Publishing events** - Components can publish events using the `pub` function:
   ```
   this.pub('app/init');
   ```

2. **Subscribing to events** - Components can subscribe to events using a declaration:
   ```
   _loadSettings: {
       sub: 'app/init',
       value: function() {
           // Handle event
       }
   }
   ```

Common events in the system include:
- `app/init` - Published by Bootstrap when the application initializes
- `plugin/editor/auto-save/enabled` - Published when auto-save is enabled
- `plugin/editor/auto-reload/enabled` - Published when auto-reload is enabled

## Component System

The UI is built using Protoplast's component system. Components are self-contained UI elements with their own HTML template, lifecycle methods, and child components.

### Component System Diagram

```mermaid
graph TD
    subgraph "Component Hierarchy"
        ProtoplastComponent["Protoplast.Component"]
        AppView["App View"]
        Theme["Bubble Theme"]
        Section1["Editor Section"]
        Section2["Preview Section"]
        Section3["Stats Section"]
    end

    subgraph "Component Structure"
        HTMLTemplate["HTML Template"]
        ChildComponents["Child Components"]
        Lifecycle["Lifecycle Methods"]
    end

    ProtoplastComponent --> AppView
    AppView --> Theme
    Theme --> Section1
    Theme --> Section2
    Theme --> Section3

    HTMLTemplate -- "Defines" --> ProtoplastComponent
    ChildComponents -- "Contained in" --> ProtoplastComponent
    Lifecycle -- "Manages" --> ProtoplastComponent
    Lifecycle --> Init["init()"]
    Lifecycle --> Destroy["destroy()"]
```

Sources: [js/view/app-view.js:12-53]()

Components in the application are defined using Protoplast's component system:

1. **HTML Template** - Each component defines its HTML structure using the `html` property
2. **Child Components** - Components can contain child components declared as properties
3. **Lifecycle Methods** - Components have lifecycle methods like `init` and `destroy`

Example component definition from `AppView` [js/view/app-view.js:12-53]():

```
var AppView = Protoplast.Component.extend({
    $meta: {
        presenter: AppViewPresenter
    },
    html: '<div class="app"><div data-comp="theme"></div></div>',
    theme: {
        component: BubbleTheme
    },
    init: function() {
        $('.loader').remove();
    },
    destroy: function() {
        Protoplast.Component.destroy.call(this);
        $.jstree.destroy();
        this._cleanUpJsTree();
        $.prompt.close();
    }
});
```

## Code Organization

The codebase is organized hierarchically by feature, using AMD modules with RequireJS.

### Code Structure Diagram

```mermaid
graph TD
    subgraph "Core Framework"
        Bootstrap["bootstrap.js"]
        Core["core/*.js"]
        Utils["utils/*.js"]
    end

    subgraph "Plugins"
        PluginEditor["plugin/editor/*.js"]
        PluginIO["plugin/io/*.js"]
        PluginPreview["plugin/preview/*.js"]
        PluginStats["plugin/stats/*.js"]
        PluginSettings["plugin/settings/*.js"]
    end

    subgraph "Plugin Structure"
        PluginMain["plugin/feature/feature-plugin.js"]
        Controllers["plugin/feature/controller/*.js"]
        Models["plugin/feature/model/*.js"]
        Views["plugin/feature/view/*.js"]
    end

    subgraph "UI Theme"
        ThemeMain["theme/aw-bubble/view/main.js"]
        ThemeControllers["theme/aw-bubble/controller/*.js"]
        ThemeViews["theme/aw-bubble/view/*.js"]
    end

    Core --> PluginEditor
    Core --> PluginIO
    Core --> PluginPreview
    Core --> PluginStats
    Core --> PluginSettings

    PluginEditor --> PluginMain
    PluginMain --> Controllers
    PluginMain --> Models
    PluginMain --> Views
```

Sources: [js/bootstrap.js](), [js/plugin/editor/editor-plugin.js](), [js/plugin/io/io-plugin.js](), [js/plugin/preview/preview-plugin.js](), [js/plugin/stats/stats-plugin.js](), [js/plugin/settings/settings-plugin.js]()

The codebase follows these organizational principles:

1. **AMD Modules** - Each file is an AMD module, loaded using RequireJS
2. **Feature-Based Organization** - Code is organized by feature (plugins)
3. **Consistent Structure** - Plugins follow a consistent structure:
   - Main plugin file that registers components
   - Controllers that implement plugin logic
   - Models that store plugin data
   - Views that render the UI

This organization promotes modularity and makes the code easier to understand and maintain.

## Summary

The afterwriting-labs architecture is built around several key principles:

1. **Modular Plugin-Based Design** - Functionality is encapsulated in plugins
2. **Dependency Injection** - Components declare dependencies that are injected at runtime
3. **Model-View-Presenter Pattern** - UI components follow the MVP pattern for separation of concerns
4. **Event-Based Communication** - Components communicate through events for loose coupling
5. **Component-Based UI** - The UI is composed of self-contained components

These architectural choices promote maintainability, testability, and extensibility, making the application robust and flexible. For more details on the plugin architecture, see [Plugin Architecture](#2.2).

---

# Page: Bootstrap System

# Bootstrap System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- js/bootstrap.js
- js/view/app-view.js
- test/acceptance/setup.js

</details>



## Purpose and Scope

The Bootstrap System is the core initialization component of AfterWriting Labs. It is responsible for setting up the application environment, initializing the dependency injection context, creating the main view, and orchestrating the startup sequence. This document explains how the Bootstrap System works and how it fits into the overall application architecture. 

For information about the Plugin Architecture that the Bootstrap System initializes, see [Plugin Architecture](#2.2).

## System Overview

The Bootstrap System serves as the bridge between the application entry points (browser or CLI) and the actual functionality. It sets up the foundation upon which all other components are built.

```mermaid
graph TD
    subgraph "Entry Points"
        Browser["Browser Entry"]
        CLI["CLI Entry"]
    end

    subgraph "Bootstrap System"
        Bootstrap["Bootstrap Class"]
        Context["Protoplast Context"]
        Config["Configuration"]
    end

    subgraph "User Interface"
        Root["Root Component"]
        MainView["Main View"]
    end

    subgraph "Application Core"
        Plugins["Plugin System"]
        Events["Event Bus"]
    end

    Browser --> Bootstrap
    CLI --> Bootstrap
    Bootstrap --> Context
    Config --> Bootstrap
    Bootstrap --> Root
    Root --> MainView
    Context --> Plugins
    Bootstrap --> Events
```

Sources: [js/bootstrap.js]()

## Initialization Process

The Bootstrap System follows a well-defined initialization sequence:

1. The Bootstrap instance is created with a specific configuration
2. A Protoplast context is created for dependency injection
3. The configuration initializes the context with required dependencies
4. The context is built, which resolves all dependencies
5. The main view is created and added to the DOM (if running in a browser)
6. An application initialization event is published
7. Any configured afterHooks are executed

```mermaid
sequenceDiagram
    participant App as "App Entry Point"
    participant BS as "Bootstrap"
    participant Config as "Configuration"
    participant Context as "Protoplast Context"
    participant Root as "Component Root"
    participant MainView as "Main View"
    participant EventBus as "Event Bus"

    App->>BS: init(Config)
    BS->>BS: _bootstrap(Config)
    BS->>Context: create()
    BS->>Config: init(context)
    BS->>Context: register(bootstrap)
    BS->>Context: build()
    Note over Context: Resolves all dependencies
    Context->>BS: _onContextReady()
    BS->>Root: Component.Root(document.body, context)
    BS->>MainView: Config.MainView.create()
    BS->>Root: add(mainView)
    BS->>EventBus: pub('app/init')
    BS->>Config: afterHook()
```

Sources: [js/bootstrap.js:19-53]()

## Core Bootstrap Class

The Bootstrap class is the central component of the Bootstrap System. It is responsible for initializing the application and setting up the required infrastructure.

### Key Properties

| Property | Type | Description |
|----------|------|-------------|
| `Config` | Object | Configuration object that defines application behavior |
| `context` | Protoplast.Context | Dependency injection context |
| `root` | Protoplast.Component.Root | Root component for the UI |
| `mainView` | Component | Main view of the application |
| `pub` | Function | Event publishing mechanism (injected) |

### Key Methods

| Method | Description |
|--------|-------------|
| `init(Config)` | Initializes the Bootstrap with a configuration |
| `destroy()` | Cleans up resources when the application is shutting down |
| `_bootstrap(Config)` | Internal method that sets up the context |
| `_onContextReady()` | Callback executed when the context is ready |

Sources: [js/bootstrap.js:5-55]()

## Configuration

The Bootstrap System requires a Configuration object that defines how the application should be initialized. This configuration object is passed to the Bootstrap's constructor and is responsible for:

1. Defining the application's MainView
2. Initializing the context with required dependencies
3. Providing any afterHooks to be executed after initialization

### Configuration Structure

```mermaid
classDiagram
    class Config {
        +MainView: Component
        +init(context): void
        +afterHook(): void
    }
    
    class Context {
        +register(object): void
        +build(): void
    }
    
    class MainView {
        +create(): MainView
    }
    
    Config --> MainView: defines
    Config --> Context: initializes
```

Sources: [js/bootstrap.js:29-51](), [test/acceptance/setup.js:5-15]()

## Dependency Injection

The Bootstrap System uses Protoplast's Context for dependency injection. This allows components to declare their dependencies and have them automatically resolved and injected.

1. The context is created during bootstrap initialization
2. The Config object initializes the context with required dependencies
3. The Bootstrap registers itself with the context
4. The context is built, which resolves all dependencies
5. Components can declare dependencies using Protoplast's injection annotations

```mermaid
graph TD
    subgraph "Bootstrap System"
        BS["Bootstrap"]
        Context["Protoplast Context"]
    end
    
    subgraph "Dependencies"
        Component1["Component 1"]
        Component2["Component 2"]
        Service1["Service 1"]
        Service2["Service 2"]
    end
    
    BS --> Context
    Context --> Component1
    Context --> Component2
    Context --> Service1
    Context --> Service2
    Component1 --> Service1
    Component2 --> Service1
    Component2 --> Service2
```

Sources: [js/bootstrap.js:31-35]()

## Main View Creation

When bootstrapping a browser-based application, the Bootstrap System creates and attaches the main view to the DOM:

1. It creates a Protoplast Component Root attached to the document body
2. It creates an instance of the MainView specified in the Config
3. It adds the MainView to the Root component

The AppView is typically used as the MainView for browser-based applications. It sets up the theme and removes the loading indicator.

Sources: [js/bootstrap.js:40-45](), [js/view/app-view.js:12-52]()

## Event Publication

Once initialization is complete, the Bootstrap System publishes an application initialization event:

```
pub('app/init')
```

This event signals to other parts of the application that initialization is complete and they can begin their operations.

Sources: [js/bootstrap.js:47]()

## Cleanup and Destruction

The Bootstrap System also handles proper cleanup when the application is shutting down:

1. It removes the main view from the root component
2. It destroys the root component
3. It destroys the context, which in turn cleans up all registered components

This ensures that all resources are properly released when the application is closed.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant BS as "Bootstrap"
    participant Root as "Root Component"
    participant Context as "Protoplast Context"
    
    App->>BS: destroy()
    BS->>Root: remove(mainView)
    BS->>Root: destroy()
    BS->>Context: destroy()
    Note over Context: Cleans up all registered components
```

Sources: [js/bootstrap.js:23-27](), [js/view/app-view.js:28-48]()

## Example Usage

Here's how the Bootstrap System is typically used:

1. Create a configuration object
2. Initialize a Bootstrap instance with the configuration
3. The Bootstrap takes care of the rest of the initialization process

For acceptance tests, additional setup is done such as stubbing timeouts and storing reference data:

```javascript
// Create a Bootstrap instance with a configuration
var bootstrap = Bootstrap.create(Config);

// The bootstrap will initialize the application

// To clean up
bootstrap.destroy();
```

Sources: [test/acceptance/setup.js:5-25]()

## Related Systems

The Bootstrap System interacts closely with several other systems:

1. [Plugin Architecture](#2.2) - The plugins are registered and initialized through the context that Bootstrap sets up
2. [Model-View-Presenter Pattern](#2.3) - The Bootstrap creates the root view that hosts MVP components
3. [Layout and Styling](#4.1) - The theme system is initialized as part of the main view

The Bootstrap System provides the foundation that enables all other systems to function correctly within the application.

---

# Page: Plugin Architecture

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- js/dependencies.js
- js/fonts/font-loaders.js
- js/plugin/editor/controller/editor-controller.js
- js/plugin/editor/editor-plugin.js
- js/plugin/editor/view/editor-view-presenter.js
- js/plugin/io/io-plugin.js
- js/plugin/preview/preview-plugin.js
- js/plugin/settings/controller/settings-controller.js
- js/plugin/settings/settings-plugin.js
- js/plugin/stats/stats-plugin.js
- test/client/pdf/client.pdf
- test/client/pdf/cyrillic.pdf
- test/client/pdf/jp.pdf
- test/client/pdf/sc.pdf
- test/data/screenplays/jp.fountain

</details>



## Purpose and Overview

The plugin architecture is a core design pattern in afterwriting-labs that enables modular organization of the application's features. This system allows the application to be extended with new functionality through isolated, loosely-coupled components. Each plugin encapsulates a specific application feature, such as the editor, statistics, preview, and file I/O operations.

This page documents the architecture of the plugin system, how plugins are registered, and how they interact with each other. For information about the overall application bootstrap system, see [Bootstrap System](#2.1).

Sources: [js/plugin/editor/editor-plugin.js:1-19](), [js/plugin/stats/stats-plugin.js:1-16](), [js/plugin/preview/preview-plugin.js:1-17](), [js/plugin/io/io-plugin.js:1-27](), [js/plugin/settings/settings-plugin.js:1-23]()

## Core Plugin Framework

The plugin system is built on top of Protoplast, a dependency injection framework that provides context management and object creation capabilities. At the core of the plugin architecture is the `Plugin` base class that all plugins extend.

### Plugin Architecture Overview

```mermaid
graph TD
    subgraph "Core Framework"
        PluginSystem["Plugin System"]
        Context["Protoplast Context"]
    end

    subgraph "Plugins"
        EditorPlugin["Editor Plugin"]
        StatsPlugin["Stats Plugin"]
        PreviewPlugin["Preview Plugin"]
        IoPlugin["IO Plugin"]
        SettingsPlugin["Settings Plugin"]
    end

    subgraph "Plugin Components"
        Controllers["Controllers"]
        Models["Models"]
        Views["Views"]
        Presenters["Presenters"]
    end

    PluginSystem --> EditorPlugin
    PluginSystem --> StatsPlugin
    PluginSystem --> PreviewPlugin
    PluginSystem --> IoPlugin
    PluginSystem --> SettingsPlugin
    
    EditorPlugin --> |"registers"| Controllers
    EditorPlugin --> |"registers"| Models
    StatsPlugin --> |"registers"| Controllers
    PreviewPlugin --> |"registers"| Controllers
    IoPlugin --> |"registers"| Controllers
    IoPlugin --> |"registers"| Models
    SettingsPlugin --> |"registers"| Controllers
    SettingsPlugin --> |"registers"| Models
    
    Context --> PluginSystem
    Context --> Controllers
    Context --> Models
    Context --> Views
    Context --> Presenters
```

Sources: [js/plugin/editor/editor-plugin.js:1-19](), [js/plugin/stats/stats-plugin.js:1-16](), [js/plugin/preview/preview-plugin.js:1-17](), [js/plugin/io/io-plugin.js:1-27](), [js/plugin/settings/settings-plugin.js:1-23]()

## Plugin Registration and Initialization

Plugins are registered with the application context during the bootstrap process. Each plugin is responsible for registering its own components (controllers, models, views, presenters) with the context.

### Plugin Registration Process

```mermaid
sequenceDiagram
    participant Bootstrap as "Bootstrap System"
    participant Context as "Protoplast Context"
    participant Plugin as "Plugin Base Class"
    participant ConcretePlugin as "Concrete Plugin"
    participant Components as "Plugin Components"
    
    Bootstrap->>Context: create()
    Bootstrap->>Plugin: create plugin instance
    Bootstrap->>ConcretePlugin: $create(context)
    ConcretePlugin->>Components: create component instances
    ConcretePlugin->>Context: register(component)
    Context->>Components: inject dependencies
```

The registration process follows these steps:

1. The bootstrap system creates a Protoplast context
2. Plugins are instantiated
3. Each plugin's `$create` method is called with the context
4. Plugins create their components and register them with the context
5. Dependencies are injected into the components by the context

Sources: [js/plugin/editor/editor-plugin.js:9-18](), [js/plugin/stats/stats-plugin.js:7-14](), [js/plugin/preview/preview-plugin.js:8-15](), [js/plugin/io/io-plugin.js:12-24](), [js/plugin/settings/settings-plugin.js:10-19]()

## Plugin Implementation

Each plugin is implemented as a JavaScript module that extends the `Plugin` base class. The plugin is responsible for creating and registering its components with the application context.

### Plugin Base Structure

```mermaid
classDiagram
    class Plugin {
        +$create(context)
    }
    
    class EditorPlugin {
        +$create(context)
    }
    
    class StatsPlugin {
        +$create(context)
    }
    
    class PreviewPlugin {
        +$create(context)
    }
    
    class IoPlugin {
        +$create(context)
    }
    
    class SettingsPlugin {
        +$create(context)
    }
    
    Plugin <|-- EditorPlugin
    Plugin <|-- StatsPlugin
    Plugin <|-- PreviewPlugin
    Plugin <|-- IoPlugin
    Plugin <|-- SettingsPlugin
```

The key method in each plugin is `$create`, which is responsible for:

1. Creating instances of the plugin's components
2. Registering these components with the application context

Here's a comparison of how different plugins implement the `$create` method:

| Plugin | Components Registered |
|--------|------------------------|
| Editor Plugin | InitEditorController, EditorModel, EditorController |
| Stats Plugin | InitStatsController, StatsController |
| Preview Plugin | InitPreviewController, PreviewController |
| IO Plugin | InitIoController, OpenController, SaveController, SaveMobileController, MobileScriptModel, MobileScriptSettings, IoModel |
| Settings Plugin | InitSettingsController, SettingsWidgetModel, SettingsLoaderModel, SettingsController, SettingsWidgetsController |

Sources: [js/plugin/editor/editor-plugin.js:9-18](), [js/plugin/stats/stats-plugin.js:7-14](), [js/plugin/preview/preview-plugin.js:8-15](), [js/plugin/io/io-plugin.js:12-24](), [js/plugin/settings/settings-plugin.js:10-19]()

## Plugin Components

Plugins typically consist of the following types of components:

### Controllers

Controllers are responsible for implementing the business logic of the plugin. They handle user interactions, manipulate models, and coordinate the plugin's activities.

For example, the `EditorController` in the Editor plugin is responsible for:
- Managing the editor's auto-save functionality
- Handling file sync operations
- Navigating to specific lines in the document

```mermaid
graph TD
    subgraph "Editor Plugin"
        EditorController["EditorController"]
        EditorModel["EditorModel"]
        ScriptModel["Script Model (injected)"]
        IoModel["IO Model (injected)"]
        ThemeController["Theme Controller (injected)"]
    end

    EditorController --> |"uses"| EditorModel
    EditorController --> |"modifies"| ScriptModel
    EditorController --> |"references"| IoModel
    EditorController --> |"interacts with"| ThemeController

    subgraph "Methods"
        ToggleAutoSave["toggleAutoSave()"]
        ToggleSync["toggleSync()"]
        SaveScript["saveCurrentScript()"]
        Goto["goto(line)"]
    end

    EditorController --> ToggleAutoSave
    EditorController --> ToggleSync
    EditorController --> SaveScript
    EditorController --> Goto
```

Sources: [js/plugin/editor/controller/editor-controller.js:1-176]()

### Models

Models store the plugin's data and state. They are typically injected into controllers and views.

For example, the `EditorModel` in the Editor plugin holds the state of the editor, including:
- Whether auto-save is enabled
- Whether sync is enabled
- The cursor position
- Scroll information

### Views and Presenters

The application follows a Model-View-Presenter (MVP) pattern, where views are responsible for rendering the UI and presenters handle the logic between the views and models. For more details on this pattern, see [Model-View-Presenter Pattern](#2.3).

For example, the Editor plugin's view and presenter work together to:
- Display the editor content
- Handle user input
- Update the view based on model changes
- Notify controllers of user actions

```mermaid
graph TD
    subgraph "Editor Plugin View Components"
        EditorView["EditorView"]
        EditorViewPresenter["EditorViewPresenter"]
        EditorModel["EditorModel (injected)"]
        ScriptModel["ScriptModel (injected)"]
    end

    EditorViewPresenter --> |"uses"| EditorView
    EditorViewPresenter --> |"observes"| EditorModel
    EditorViewPresenter --> |"observes"| ScriptModel
    EditorView --> |"notifies"| EditorViewPresenter

    subgraph "Data Flow"
        ModelChange["Model Changes"]
        ViewUpdate["View Updates"]
        UserAction["User Actions"]
        StateUpdate["State Update"]
    end

    ModelChange --> EditorViewPresenter
    EditorViewPresenter --> ViewUpdate
    ViewUpdate --> EditorView
    EditorView --> UserAction
    UserAction --> EditorViewPresenter
    EditorViewPresenter --> StateUpdate
    StateUpdate --> EditorModel
```

Sources: [js/plugin/editor/view/editor-view-presenter.js:1-73]()

## Plugin Communication and Dependency Injection

Plugins communicate through shared models and dependency injection. The Protoplast context handles injecting dependencies into plugin components.

### Dependency Injection

Dependencies are declared in component properties and automatically injected by the Protoplast context. For example:

```mermaid
graph TD
    subgraph "EditorController Dependencies"
        ScriptModel["scriptModel: {inject: 'script'}"]
        IoModel["ioModel: {inject: IoModel}"]
        EditorModel["editorModel: {inject: EditorModel}"]
        ThemeController["themeController: {inject: ThemeController}"]
        PubSub["pub: {inject: 'pub'}"]
    end

    ScriptModel --> EditorController
    IoModel --> EditorController
    EditorModel --> EditorController
    ThemeController --> EditorController
    PubSub --> EditorController
```

Components can be injected either by type (e.g., `{inject: EditorModel}`) or by name (e.g., `{inject: 'script'}`).

Sources: [js/plugin/editor/controller/editor-controller.js:12-33](), [js/plugin/editor/view/editor-view-presenter.js:10-25]()

### Publish-Subscribe Communication

Plugins can also communicate using a publish-subscribe (pub/sub) pattern. This allows components to publish events that other components can subscribe to, without direct coupling.

For example, the `EditorController` publishes events when auto-save or auto-reload is enabled:

```javascript
this.pub('plugin/editor/auto-save/enabled', this._fileSource());
this.pub('plugin/editor/auto-reload/enabled', this._fileSource());
```

Other components can subscribe to these events to be notified when these state changes occur.

Sources: [js/plugin/editor/controller/editor-controller.js:97-98](), [js/plugin/editor/controller/editor-controller.js:66-67]()

## Existing Plugins

The application includes several core plugins, each responsible for a specific feature:

### Editor Plugin

Provides the screenplay editor functionality, including syntax highlighting, auto-save, and sync capabilities.

Components:
- `InitEditorController`: Initializes the editor
- `EditorModel`: Stores editor state
- `EditorController`: Implements editor business logic

Sources: [js/plugin/editor/editor-plugin.js:1-19]()

### Stats Plugin

Analyzes screenplays and provides statistics such as scene count, dialogue distribution, and character analysis.

Components:
- `InitStatsController`: Initializes the stats functionality
- `StatsController`: Implements statistics calculation and display

Sources: [js/plugin/stats/stats-plugin.js:1-16]()

### Preview Plugin

Generates and displays PDF previews of screenplays.

Components:
- `InitPreviewController`: Initializes the preview functionality
- `PreviewController`: Handles PDF generation and display

Sources: [js/plugin/preview/preview-plugin.js:1-17]()

### IO Plugin

Manages file operations, including opening, saving, and synchronizing screenplay files.

Components:
- `InitIoController`: Initializes IO functionality
- `OpenController`: Handles file opening
- `SaveController`: Handles file saving
- `SaveMobileController`: Handles mobile-specific saving
- `MobileScriptModel`: Mobile-specific script model
- `MobileScriptSettings`: Mobile-specific settings
- `IoModel`: Stores file metadata

Sources: [js/plugin/io/io-plugin.js:1-27]()

### Settings Plugin

Manages application settings and preferences.

Components:
- `InitSettingsController`: Initializes settings
- `SettingsWidgetModel`: Manages settings widgets
- `SettingsLoaderModel`: Handles settings loading
- `SettingsController`: Manages settings values
- `SettingsWidgetsController`: Controls settings UI widgets

Sources: [js/plugin/settings/settings-plugin.js:1-23]()

## Creating New Plugins

To create a new plugin for afterwriting-labs, you need to:

1. Create a new plugin class that extends the `Plugin` base class
2. Implement the `$create` method to register the plugin's components
3. Create the necessary controllers, models, views, and presenters
4. Register the plugin with the application bootstrap system

Here's a simplified example of a plugin structure:

```mermaid
graph TD
    subgraph "New Plugin"
        PluginClass["MyPlugin"]
        Controller["MyController"]
        Model["MyModel"]
    end

    Plugin["Plugin Base Class"] --> |"extends"| PluginClass
    PluginClass --> |"creates & registers"| Controller
    PluginClass --> |"creates & registers"| Model
```

### Sample Plugin Implementation Template

A new plugin would typically follow this pattern:

1. Define the plugin class that extends `Plugin`
2. Implement the `$create` method to register components
3. Implement the components (controllers, models, etc.)
4. Register the plugin with the application bootstrap system

## Conclusion

The plugin architecture in afterwriting-labs provides a flexible and modular way to organize the application's features. Each plugin encapsulates a specific feature and its related components, making the codebase more maintainable and extensible.

The architecture supports dependency injection through the Protoplast context, allowing components to be loosely coupled and easily testable. Communication between plugins is achieved through shared models and the publish-subscribe pattern.

Understanding this architecture is essential for maintaining the existing codebase and extending the application with new features.

---

# Page: Model-View-Presenter Pattern

# Model-View-Presenter Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- js/plugin/editor/controller/editor-controller.js
- js/plugin/editor/editor-plugin.js
- js/plugin/editor/view/editor-view-presenter.js
- js/plugin/io/io-plugin.js
- js/plugin/preview/preview-plugin.js
- js/plugin/settings/controller/settings-controller.js
- js/plugin/settings/settings-plugin.js
- js/plugin/stats/model/queries.js
- js/plugin/stats/stats-plugin.js
- js/plugin/stats/view/facts-view-presenter.js
- js/plugin/stats/view/stats-view-presenter.js
- js/plugin/stats/view/stats-view.js
- js/plugin/stats/view/stats.hbs
- js/theme/aw-bubble/presenter/base-section-view-presenter.js

</details>



This page documents the Model-View-Presenter (MVP) pattern implementation in the afterwriting-labs application. The MVP pattern is a key architectural pattern used throughout the codebase to structure the user interface components and their interactions with the data layer. For information about the overall plugin architecture, see [Plugin Architecture](#2.2).

## Overview of MVP Pattern

The Model-View-Presenter pattern is a UI architectural pattern that divides an application into three distinct components:

- **Model**: Contains data and business logic
- **View**: Handles the UI and user interaction
- **Presenter**: Acts as an intermediary between Model and View, handling presentation logic

In afterwriting-labs, MVP is used to create maintainable and testable UI components within the plugin-based architecture.

```mermaid
graph TD
    subgraph "Presentation Layer"
        View["View Component"]
        Presenter["Presenter"]
    end
    
    subgraph "Data Layer"
        Model["Model"]
        Controller["Controller"]
    end
    
    View -- "Dispatches events" --> Presenter
    Presenter -- "Updates UI" --> View
    Presenter -- "Calls methods" --> Controller
    Presenter -- "Observes changes" --> Model
    Controller -- "Updates" --> Model
```

Sources:
- [js/plugin/stats/view/stats-view-presenter.js:1-60]()
- [js/plugin/stats/view/stats-view.js:1-298]()
- [js/plugin/editor/view/editor-view-presenter.js:1-73]()

## Implementation in afterwriting-labs

In afterwriting-labs, the MVP pattern is implemented with a clear separation between components:

1. **Models** are injected into presenters using dependency injection
2. **Views** specify their corresponding presenter using a `$meta` tag
3. **Presenters** observe model changes and update views accordingly
4. **Controllers** handle business logic and are injected into presenters

The implementation uses Protoplast, a custom framework that provides:
- Dependency injection
- Data binding
- Event handling

```mermaid
classDiagram
    class "BaseComponent" {
        +init()
        +addBindings()
        +addInteractions()
    }
    
    class "SectionViewMixin" {
        +section
        +show()
        +hide()
    }
    
    class "BaseSectionViewPresenter" {
        +view
        +init()
        +activate()
        +deactivate()
        #_scriptChanged()
    }
    
    class "ConcreteView" {
        +$meta: {presenter: Presenter}
        +dispatch(eventName, data)
    }
    
    class "ConcretePresenter" {
        +view
        +model
        +controller
        +init()
        +_handleViewEvent()
    }
    
    BaseComponent <|-- ConcreteView
    ConcreteView o-- SectionViewMixin
    BaseSectionViewPresenter <|-- ConcretePresenter
    ConcreteView "1" -- "1" ConcretePresenter : references >
```

Sources:
- [js/theme/aw-bubble/presenter/base-section-view-presenter.js:1-75]()
- [js/plugin/stats/view/stats-view.js:20-24]()
- [js/plugin/editor/view/editor-view-presenter.js:8-38]()

## Base Presenter

The `BaseSectionViewPresenter` class serves as the foundation for all presenters in the application. It provides common functionality for handling section activation, deactivation, and script changes.

```mermaid
graph TD
    subgraph "Base Presenter"
        BSP["BaseSectionViewPresenter"]
        BSP --> |"provides"| Init["init()"]
        BSP --> |"provides"| Activate["activate()"]
        BSP --> |"provides"| Deactivate["deactivate()"]
        BSP --> |"provides"| ScriptChanged["_scriptChanged()"]
    end
    
    subgraph "Concrete Presenters"
        StatsVP["StatsViewPresenter"]
        EditorVP["EditorViewPresenter"]
        FactsVP["FactsViewPresenter"]
    end
    
    BSP <|-- StatsVP
    BSP <|-- EditorVP
    BSP <|-- FactsVP
    
    StatsVP --> |"overrides"| ScriptChanged
    EditorVP --> |"overrides"| Activate
    FactsVP --> |"overrides"| ScriptChanged
```

Key features of `BaseSectionViewPresenter`:

1. **Lifecycle Management**:
   - `activate()`: Called when a section is shown
   - `deactivate()`: Called when a section is hidden

2. **Script Change Handling**:
   - `_scriptChanged()`: Override this method to handle script changes

3. **View Management**:
   - Automatically shows/hides the view based on section activation

Sources:
- [js/theme/aw-bubble/presenter/base-section-view-presenter.js:13-74]()
- [js/plugin/stats/view/stats-view-presenter.js:9-57]()
- [js/plugin/editor/view/editor-view-presenter.js:8-70]()
- [js/plugin/stats/view/facts-view-presenter.js:7-48]()

## View Implementation

Views in afterwriting-labs are implemented as components that use handlebars templates for rendering and dispatch events that are handled by presenters.

Key characteristics of views:

1. **Presenter Binding**:
   ```javascript
   $meta: {
       presenter: StatsViewPresenter
   }
   ```

2. **Template Integration**:
   ```javascript
   hbs: template
   ```

3. **Event Dispatching**:
   ```javascript
   _goto: function(position) {
       this.dispatch('goto', position);
   }
   ```

4. **Component Injection**:
   ```javascript
   whoWithWhoHeader: {
       component: Header
   }
   ```

Here's an example of the View-Presenter relationship in the Stats plugin:

```mermaid
graph TD
    subgraph "Stats View Implementation"
        SV["StatsView"]
        SVP["StatsViewPresenter"]
        
        ChartComponents["Chart Components (Spider, Bar, Pie, etc.)"]
        HeaderComponents["Header Components"]
        
        SV --> |"uses"| ChartComponents
        SV --> |"uses"| HeaderComponents
        SV --> |"dispatches 'goto' event"| SVP
        SVP --> |"calls refresh()"| SV
        SVP --> |"sets data property"| SV
    end
    
    subgraph "Models and Controllers"
        SM["ScriptModel"]
        TC["ThemeController"]
        SC["StatsController"]
        TM["ThemeModel"]
    end
    
    SVP --> |"observes"| SM
    SVP --> |"uses"| SC
    SV --> |"uses"| TC
    SVP --> |"observes"| TM
```

Sources:
- [js/plugin/stats/view/stats-view.js:20-296]()
- [js/plugin/stats/view/stats-view-presenter.js:9-58]()
- [js/plugin/stats/view/stats.hbs:1-32]()

## Presenter Implementation

Presenters in afterwriting-labs serve as the glue between views and models. They:

1. **Observe model changes** and update the view accordingly
2. **Listen to view events** and update models or call controllers
3. **Inject dependencies** (models, controllers, services)

Key features of a typical presenter:

### Dependency Injection

```javascript
scriptModel: {
    inject: 'script'
},

statsController: {
    inject: StatsController
},

themeModel: {
    inject: ThemeModel
}
```

### Event Handling

```javascript
init: function() {
    BaseSectionViewPresenter.init.call(this);
    Protoplast.utils.observe(this, 'themeModel.expanded', this.view.refresh.bind(this.view));
    this.view.on('goto', this._goto);
}
```

### Model-to-View Data Flow

```javascript
_scriptChanged: function() {
    var statsData = {};
    statsData.days_and_nights = queries.days_and_nights.run(...);
    // ... more data processing
    this.view.data = statsData;
}
```

### View-to-Controller Command Flow

```javascript
_goto: function(line) {
    this.statsController.goto(line);
    this.pub('stats/scene-length/go-to-editor');
}
```

Sources:
- [js/plugin/stats/view/stats-view-presenter.js:11-55]()
- [js/plugin/editor/view/editor-view-presenter.js:10-69]()
- [js/plugin/stats/view/facts-view-presenter.js:8-45]()

## Example: Stats Plugin MVP Implementation

Let's examine the Stats plugin as a concrete example of the MVP pattern:

### Components

1. **Models**:
   - `ScriptModel`: Contains the script data and parsed statistics
   - `ThemeModel`: Contains information about the UI theme

2. **Views**:
   - `StatsView`: Renders charts and statistics
   - Uses chart components for visualization

3. **Presenters**:
   - `StatsViewPresenter`: Connects ScriptModel to StatsView
   - `FactsViewPresenter`: Connects ScriptModel to FactsView

4. **Controllers**:
   - `StatsController`: Handles navigation and statistics processing

### Data Flow

```mermaid
sequenceDiagram
    participant SM as ScriptModel
    participant SVP as StatsViewPresenter
    participant SV as StatsView
    participant SC as StatsController
    participant User

    Note over SM, SV: Initial Setup
    SVP->>SV: Set up event listeners
    
    Note over SM, SV: Script Changes
    SM->>SM: Script is modified
    SM->>SVP: Notify script changed
    SVP->>SVP: Process statistics data
    SVP->>SV: Update data property
    SV->>SV: Render charts
    
    Note over SM, SV: User Interaction
    User->>SV: Click on scene bar
    SV->>SVP: Dispatch "goto" event
    SVP->>SC: Call goto(line)
    SC->>SM: Update cursorPosition
    SC->>SC: Navigate to editor
```

### Code Flow Example

When a user interacts with a chart in the Stats view:

1. The view dispatches an event:
   ```javascript
   // In StatsView
   _goto: function(position) {
       this.dispatch('goto', position);
   }
   ```

2. The presenter handles the event:
   ```javascript
   // In StatsViewPresenter
   _goto: function(line) {
       this.statsController.goto(line);
       this.pub('stats/scene-length/go-to-editor');
   }
   ```

3. The controller updates the model and performs navigation:
   ```javascript
   // In EditorController (similar to StatsController.goto)
   goto: function(line) {
       this.editorModel.cursorPosition = {
           ch: 0,
           line: line,
           xRel: 0
       };
       this.themeController.selectSectionByName('editor');
   }
   ```

Sources:
- [js/plugin/stats/view/stats-view.js:292-294]()
- [js/plugin/stats/view/stats-view-presenter.js:52-55]()
- [js/plugin/editor/controller/editor-controller.js:152-161]()

## Integration with Plugin Architecture

The MVP pattern integrates with the plugin architecture in afterwriting-labs:

1. Each plugin registers its models, controllers, and presenters
2. Views and presenters are connected through the plugin system
3. MVP components communicate through events and direct method calls

```mermaid
graph TD
    subgraph "Plugin System"
        PS["Plugin System"]
        PC["Plugin Context"]
    end
    
    subgraph "Stats Plugin"
        SP["StatsPlugin"]
        SM["Script Model"]
        SC["StatsController"]
        SV["StatsView"]
        SVP["StatsViewPresenter"]
    end
    
    subgraph "Editor Plugin"
        EP["EditorPlugin"]
        EM["EditorModel"]
        EC["EditorController"]
        EV["EditorView"]
        EVP["EditorViewPresenter"]
    end
    
    PS --> |"loads"| SP
    PS --> |"loads"| EP
    
    SP --> |"registers"| SC
    SP --> |"registers"| SM
    
    EP --> |"registers"| EC
    EP --> |"registers"| EM
    
    SVP --> |"uses"| SM
    SVP --> |"uses"| SC
    EVP --> |"uses"| EM
    EVP --> |"uses"| EC
    
    PC --> |"provides DI"| SVP
    PC --> |"provides DI"| EVP
```

Sources:
- [js/plugin/stats/stats-plugin.js:1-16]()
- [js/plugin/editor/editor-plugin.js:1-19]()
- [js/plugin/settings/settings-plugin.js:1-23]()
- [js/plugin/io/io-plugin.js:1-27]()

## Summary

The Model-View-Presenter pattern provides several benefits in afterwriting-labs:

1. **Separation of Concerns**: Each component has a specific responsibility
2. **Testability**: Views and models can be tested independently
3. **Maintainability**: Changes to one component don't affect others
4. **Reusability**: Components can be reused across the application

The implementation leverages the Protoplast framework for dependency injection, event handling, and data binding, making the code more concise and maintainable. The `BaseSectionViewPresenter` provides a solid foundation for all presenters, handling common tasks like lifecycle management and script change notifications.

---

# Page: Features

# Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- afterwriting.zip
- bundle/js/afterwriting.js
- html/afterwriting.html
- html/index.html
- index.html
- js/utils/common.js
- js/utils/pdfmaker.js
- package-lock.json
- package.json

</details>



This document provides an overview of the core features available in afterwriting-labs, an open-source tool for processing and converting Fountain screenplays into industry-standard PDF documents. It covers the main components and capabilities of the application, including screenplay editing, PDF generation, text analysis, and storage options. For information about the architectural design, see [Core Architecture](#2).

## Core Features Overview

Afterwriting-labs offers a comprehensive set of features designed for screenwriters, providing tools to write, format, and analyze screenplays.

```mermaid
graph TD
    subgraph "Feature Groups"
        A["PDF Generation"] --> A1["Standard Screenplay Format"]
        A --> A2["Custom Formatting Options"]
        A --> A3["Title Page Generation"]
        A --> A4["Page Numbering"]
        A --> A5["Scene Numbering"]
        A --> A6["Watermarks"]
        
        B["Fountain Processing"] --> B1["Syntax Highlighting"]
        B --> B2["Screenplay Elements Recognition"]
        B --> B3["Text Formatting"]
        
        C["Statistics & Analysis"] --> C1["Scene Length"]
        C --> C2["Page Count"]
        C --> C3["Dialogue Distribution"]
        C --> C4["Character Analysis"]
        
        D["Storage Options"] --> D1["Local Files"]
        D --> D2["Dropbox Integration"]
        D --> D3["Google Drive Integration"]
        
        E["User Interface"] --> E1["Editor"]
        E --> E2["PDF Preview"]
        E --> E3["Settings Management"]
        E --> E4["Statistics View"]
    end
```

Sources: 
- [package.json:1-87]()
- [html/index.html:1-21]()
- [js/utils/pdfmaker.js:1-506]()

## Fountain Format Processing

Afterwriting-labs provides comprehensive support for the Fountain screenplay markup syntax, enabling writers to focus on content rather than formatting.

### Fountain Syntax Support

The application recognizes and processes all standard Fountain syntax elements:

| Element Type | Fountain Syntax | Description |
|--------------|-----------------|-------------|
| Scene Heading | INT. LOCATION - TIME | Automatically recognized when starting with INT., EXT., etc. |
| Action | Regular text | Default paragraph type |
| Character | NAME (centered, uppercase) | Automatically recognized when centered and in uppercase |
| Dialogue | Text following character | Automatically formatted with proper indentation |
| Parenthetical | (text in parentheses) | Direction for actors, formatted appropriately |
| Transitions | > FADE OUT | Moves to right margin |
| Notes | [[note text]] | Can be formatted differently in output |
| Sections | #, ##, ### Section text | Hierarchical organization |
| Dual Dialogue | Character^ | Creates side-by-side dialogue |

Sources:
- [js/utils/pdfmaker.js:99-154]()
- [js/utils/pdfmaker.js:391-483]()

## PDF Generation

One of the most powerful features of afterwriting-labs is its PDF generation capability, which transforms Fountain text into professionally formatted screenplay documents.

```mermaid
graph LR
    subgraph "PDF Generation Pipeline"
        FountainText["Fountain Text"]
        PDFMakerInit["PDF Initialization"]
        TextProcessing["Text Processing"]
        FormatApply["Format Application"]
        PDFOutput["Final PDF"]
        
        FountainText --> PDFMakerInit
        PDFMakerInit --> TextProcessing
        TextProcessing --> FormatApply
        FormatApply --> PDFOutput
    end
    
    subgraph "PDF Features"
        TitlePage["Title Page"]
        PageNumbering["Page Numbering"]
        SceneHeaders["Scene Headers"]
        DialogueFormat["Dialogue Formatting"]
        TextEmphasis["Text Emphasis"]
        HeaderFooter["Headers & Footers"]
        Watermarks["Watermarks"]
        SceneContinuations["Scene Continuations"]
    end
    
    PDFOutput --> TitlePage
    PDFOutput --> PageNumbering
    PDFOutput --> SceneHeaders
    PDFOutput --> DialogueFormat
    PDFOutput --> TextEmphasis
    PDFOutput --> HeaderFooter
    PDFOutput --> Watermarks
    PDFOutput --> SceneContinuations
```

Sources:
- [js/utils/pdfmaker.js:48-175]()
- [js/utils/pdfmaker.js:189-496]()

### Title Page Generation

The PDF generator creates professional title pages with customizable elements:

- Title (automatically capitalized)
- Author information
- Contact details
- Copyright information
- Registration numbers
- Positioning of information on left and right sides

```javascript
// Title page element positioning
title_page_main(parsed, 'title', {
    capitalize: true
});
title_page_main();
title_page_main();
title_page_main(parsed, 'credit');
title_page_main();
title_page_main(parsed, 'author');
```

Sources:
- [js/utils/pdfmaker.js:177-276]()

### Screenplay Formatting

The PDF generator applies industry-standard formatting rules:

- Scene headings (optionally emboldened or underlined)
- Action paragraphs
- Character names (automatically capitalized)
- Dialogue with proper indentation
- Parentheticals
- Transitions
- Centered text
- Notes (with optional styling)

Sources:
- [js/utils/pdfmaker.js:395-483]()

### Text Formatting

The generator supports text emphasis within the script:

- **Bold text** (using `**text**` in Fountain)
- *Italic text* (using `*text*` in Fountain)
- _Underlined text_ (using `_text_` in Fountain)
- Combinations of formatting (e.g., ***bold italic***)
- Colored notes (using `[[note text]]`)

Sources:
- [js/utils/pdfmaker.js:99-154]()

### Page Features

The PDF generator includes professional page management features:

- Automatic page breaks
- Page numbering
- Custom headers and footers
- Scene continuations ("CONTINUED" text at page breaks)
- Watermarks
- Scene numbers (left, right, or both margins)
- Section numbering and hierarchical indentation

Sources:
- [js/utils/pdfmaker.js:283-493]()

## Storage Integration

Afterwriting-labs provides multiple options for saving and loading screenplays.

```mermaid
graph TD
    subgraph "Storage System"
        Editor["Editor Component"]
        StorageController["Storage Controller"]
        
        StorageController --> LocalStorage["Local Storage"]
        StorageController --> DropboxAPI["Dropbox API"]
        StorageController --> GoogleDriveAPI["Google Drive API"]
        
        Editor --> StorageController
    end
    
    subgraph "File Operations"
        SaveOperation["Save Operation"]
        LoadOperation["Load Operation"]
        AutoSave["Auto Save"]
        
        SaveOperation --> StorageController
        LoadOperation --> StorageController
        AutoSave --> SaveOperation
    end
```

Sources:
- [package.json:74-85]()

### Local Storage

The application can save and load files from:
- Browser's localStorage (for web application)
- Local filesystem (for CLI and offline use)
- Downloaded files (for web application)

### Cloud Storage

Afterwriting-labs integrates with popular cloud storage services:

- **Dropbox Integration**: Allows direct saving and loading from Dropbox accounts
- **Google Drive Integration**: Enables seamless integration with Google Drive

Sources:
- [package.json:74-85]()

## User Interface Components

The application provides a comprehensive user interface for all aspects of screenplay creation and processing.

```mermaid
graph TD
    subgraph "User Interface Components"
        MainInterface["Main Interface"]
        
        MainInterface --> Editor["Editor"]
        MainInterface --> Preview["PDF Preview"]
        MainInterface --> Stats["Statistics View"]
        MainInterface --> Settings["Settings Panel"]
        MainInterface --> FileIO["File Operations Panel"]
        
        Editor --> EditorFeatures["Syntax Highlighting<br/>Auto-completion<br/>Format Recognition"]
        Preview --> PreviewFeatures["Real-time PDF Preview<br/>Page Navigation<br/>Zoom Controls"]
        Stats --> StatsFeatures["Page Count<br/>Scene Statistics<br/>Character Analysis<br/>Dialogue Distribution"]
        Settings --> SettingsFeatures["PDF Options<br/>Editor Preferences<br/>Theme Selection"]
        FileIO --> FileOperations["Open<br/>Save<br/>Export<br/>Cloud Integration"]
    end
```

Sources:
- [html/index.html:1-21]()
- [html/afterwriting.html:1-19]()

### Editor

The screenplay editor provides a distraction-free writing environment with:

- Fountain syntax highlighting
- Auto-recognition of screenplay elements
- Real-time formatting
- Auto-save capability
- Keyboard shortcuts

### PDF Preview

The application offers immediate PDF preview functionality:

- Real-time rendering of screenplay as formatted PDF
- Page navigation
- Zoom controls
- Page display options

### Statistics and Analysis

The statistics feature provides valuable insights into the screenplay:

- Page count and scene count
- Dialogue distribution by character
- Scene length analysis
- Character interactions
- Location usage

## Deployment Options

Afterwriting-labs can be used in multiple ways to fit various workflows.

### Web Application

The web application offers a full-featured interface accessible from any modern browser:

- No installation required
- Cross-platform compatibility
- Cloud storage integration
- Real-time preview

Sources:
- [html/index.html:1-21]()
- [html/afterwriting.html:1-19]()

### Command Line Interface

The application also provides a command-line interface for automation and integration:

- Direct PDF generation from Fountain files
- Batch processing capability
- Integration with other tools and scripts
- Silent mode for automation

```
afterwriting [options] [fountain-file]
```

Sources:
- [package.json:16-19]()

## Configuration Options

Afterwriting-labs offers extensive configuration options to customize the behavior and output.

### PDF Settings

- Paper size (Letter/A4)
- Font selection and size
- Margin control
- Page number placement
- Scene number options (none/left/right/both)
- Custom headers and footers
- Watermark text

### Editor Settings

- Theme selection (light/dark)
- Font preferences
- Auto-save interval
- Syntax highlighting options
- Keyboard shortcuts

Sources:
- [js/utils/pdfmaker.js:48-74]()
- [js/utils/common.js:1-8]()

## Conclusion

Afterwriting-labs provides a comprehensive set of features for screenwriters, from writing and editing to formatting and analysis. Its flexible deployment options and extensive configuration capabilities make it suitable for a wide range of users and workflows.

---

# Page: Fountain Parser

# Fountain Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- css/codemirror.css
- js/utils/converters/finaldraft.js
- js/utils/converters/scriptconverter.js
- js/utils/fountain/cmmode.js
- js/utils/fountain/helpers.js
- js/utils/fountain/query.js

</details>



## Purpose and Scope

The Fountain Parser is a core component of the afterwriting-labs system responsible for parsing Fountain-formatted screenplay text into a structured object model. Fountain is a plain text markup syntax for screenwriting, allowing writers to create properly formatted screenplays using simple, human-readable text conventions.

This document covers:
- The parser's architecture and key components
- The token model used to represent parsed screenplay elements
- The query system for analyzing screenplay content
- Format conversion utilities for handling different screenplay formats
- Integration with other system components

For information about how the parsed content is transformed into PDF format, see [PDF Generation](#3.2).

## Fountain Format Overview

Fountain uses simple text conventions to denote different elements of a screenplay:
- Scene headings typically start with INT., EXT., or similar prefixes
- Character names are written in ALL CAPS
- Dialogue follows character names
- Actions are written as plain text
- Transitions are often in ALL CAPS and/or preceded by ">"

The parser's job is to recognize these patterns and convert them into structured tokens.

## Parser Architecture

### System Components

```mermaid
graph TD
    subgraph "FountainParserSystem"
        ParserCore["Parser Core"]
        TokenHelpers["Token Helpers"]
        QuerySystem["Query System"]
        CodeMirrorMode["CodeMirror Mode"]
        ConversionSystem["Format Converters"]
    end
    
    FountainText["Fountain Text"] --> ParserCore
    FinalDraftXML["FinalDraft XML"] --> ConversionSystem
    ConversionSystem --> ParserCore
    
    ParserCore --> TokenHelpers
    ParserCore --> QuerySystem
    
    TokenHelpers --> TokenModel["Token Model"]
    QuerySystem --> QueryAPI["Query API"]
    
    ParserCore --> CodeMirrorMode
    
    TokenModel --> OtherComponents["Other Application Components"]
    QueryAPI --> OtherComponents
```

Sources: [js/utils/fountain/helpers.js](), [js/utils/fountain/query.js](), [js/utils/converters/finaldraft.js](), [js/utils/fountain/cmmode.js]()

## Token Model

The parser generates a structured representation of the screenplay consisting of tokens and lines. This model is the core output of the parsing process.

### Token and Line Structure

```mermaid
graph TD
    subgraph "TokenModel"
        Token["Token"] --> TokenProperties["Properties:
        - text
        - type
        - start
        - end
        - lines"]
        
        Token --> TokenMethods["Methods:
        - is()
        - is_dialogue()
        - name()
        - location()
        - location_type()
        - has_scene_time()"]
    end
    
    subgraph "LineModel"
        Line["Line"] --> LineProperties["Properties:
        - text
        - type
        - start
        - end"]
        
        Line --> LineToken["Token Reference"]
    end
    
    Line -- "references" --> Token
    Token -- "contains" --> Line
```

### Token Types

The parser recognizes various types of screenplay elements:

| Token Type | Description | Example |
|------------|-------------|---------|
| `scene_heading` | Scene locations | INT. HOUSE - DAY |
| `character` | Character names | JOHN |
| `dialogue` | Character dialogue | Hello, world! |
| `parenthetical` | Actor directions | (angry) |
| `action` | Action descriptions | John walks into the room. |
| `transition` | Scene transitions | CUT TO: |
| `separator` | Page breaks | ===== |

### Helper Methods

Tokens are enriched with various helper methods to make it easier to work with them:

```javascript
// Check if a token is of a specific type
token.is('scene_heading');

// Check if a token is part of dialogue 
token.is_dialogue();

// Get a character's name from a character token
token.name();

// Get a location from a scene heading
token.location();

// Get location type (int, ext, mixed)
token.location_type();
```

Sources: [js/utils/fountain/helpers.js:9-55]()

### Token and Line Creation

The helpers module provides functions for creating and enriching tokens and lines:

```javascript
// Create a token
var token = helpers.create_token({
    text: "INT. HOUSE - DAY",
    type: "scene_heading",
    start: 0,
    end: 17
});

// Create a line
var line = helpers.create_line({
    text: "INT. HOUSE - DAY",
    type: "scene_heading",
    start: 0,
    end: 17
});
```

Sources: [js/utils/fountain/helpers.js:100-119]()

## Query System

The parser includes a query system that allows for filtering and analyzing tokens based on various criteria.

### Query Builder

The query builder provides a fluent interface for building queries against the parsed screenplay elements:

```mermaid
graph LR
    FQueryBuilder["fquerybuilder()"] --> |"Creates"| FQuery["Query Object"]
    FQuery --> |"Methods"| QueryMethods["enter()
    count()
    run()
    select()
    prepare()
    exit()
    end()"]
    TokenArray["Token Array"] --> |"Input to"| QueryRun["query.run()"]
    QueryRun --> |"Produces"| Results["Results"]
```

Example usage:

```javascript
// Count scenes by location type
var result = fquerybuilder("location")
    .count("scenes", function(token) { 
        return token.is("scene_heading"); 
    }, function(token) {
        return token.location_type();
    })
    .run(tokens);
```

Sources: [js/utils/fountain/query.js:1-127]()

## Format Conversion

The system can convert screenplays from other formats into Fountain format, which can then be parsed by the Fountain Parser.

### FinalDraft to Fountain

The FinalDraft converter can transform FinalDraft XML files to Fountain format. It handles elements including:

- Title page information
- Scene headings
- Character names and dialogue
- Dual dialogue
- Parentheticals
- Transitions
- Scene notes

The conversion process:

```mermaid
graph LR
    FDX["FinalDraft XML"] --> ParseXML["Parse XML"]
    ParseXML --> ExtractTitlePage["Extract Title Page"]
    ParseXML --> ProcessContent["Process Content"]
    ProcessContent --> HandleParagraphs["Handle Paragraphs"]
    HandleParagraphs --> ParseParagraphs["Parse Paragraphs"]
    ParseParagraphs --> GenerateFountain["Generate Fountain Text"]
```

Sources: [js/utils/converters/finaldraft.js:8-71]()

### Script Converter

The Script Converter is a higher-level component that can detect the format of a screenplay and convert it to Fountain if necessary:

```javascript
// Detect format and convert to Fountain
var result = scriptconverter.to_fountain(inputText);
// result contains: { value: fountainText, format: detectedFormat }
```

Sources: [js/utils/converters/scriptconverter.js:10-33]()

## CodeMirror Integration

The parser integrates with the CodeMirror editor to provide syntax highlighting for Fountain documents.

### Syntax Highlighting

The CodeMirror mode defines how different Fountain elements should be highlighted:

```mermaid
graph TD
    subgraph "FountainSyntaxHighlighting"
        CMMode["CodeMirror Mode"] --> TokenTypes["Token Types:
        - scene-header
        - synopsis
        - section
        - force-blank-line"]
        
        TokenTypes --> Styling["CSS Styling"]
    end
```

The implementation performs pattern matching using regular expressions to identify elements:

```javascript
// Identify scene headers
if (stream.match(/^(?!\!)(\.[^\.]{1}.*|(?:INT|EXT|EST|INT\.?\/EXT\.?|I\/E)(\.| ))(.*)$/, true, true)) {
    return 'scene-header';
}
```

Sources: [js/utils/fountain/cmmode.js:1-33](), [css/codemirror.css:384-396]()

## Integration with Other Components

The Fountain Parser is a core component that integrates with several other parts of the afterwriting-labs system.

### Data Flow

```mermaid
graph TD
    FountainText["Fountain Text"] --> FountainParser["Fountain Parser"]
    FountainParser --> ParsedScript["Parsed Script (Tokens)"]
    
    ParsedScript --> ScriptModel["Script Model"]
    ParsedScript --> FountainLiner["Fountain Liner"]
    
    ScriptModel --> Editor["Editor Plugin"]
    ScriptModel --> Stats["Stats Plugin"]
    
    FountainLiner --> PdfMaker["PDF Maker"]
    PdfMaker --> PDF["PDF Document"]
```

The primary integration points are:

1. **Script Model**: Uses the parsed tokens to represent the screenplay in memory
2. **Fountain Liner**: Takes the parsed tokens and arranges them for PDF generation
3. **Editor Plugin**: Uses the parser's CodeMirror mode for syntax highlighting
4. **Stats Plugin**: Analyzes the parsed tokens to generate screenplay statistics

The Parser serves as a foundation for the application's core features by providing a structured representation of the screenplay that other components can easily work with.

Sources: Core System Architecture diagram, PDF Generation Pipeline diagram

## Summary

The Fountain Parser is a critical component in the afterwriting-labs system. It transforms plain text Fountain format into a structured token model with helper methods that facilitate screenplay analysis, editing, and PDF generation. Its integration with CodeMirror provides syntax highlighting for the editor, while its format converters allow importing from other screenplay formats like FinalDraft.

---

# Page: PDF Generation

# PDF Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/clients.md
- js/client/client-controller.js
- js/client/config-loader.js
- js/client/options.js
- js/core/controller/pdf-controller.js
- js/utils/courier-prime-font.js
- js/utils/font-utils.js
- js/utils/pdfmaker.js

</details>



This page documents the PDF generation functionality in the afterwriting-labs project, which transforms Fountain screenplay files into properly formatted PDF documents according to industry standards. The PDF generation system provides a flexible and customizable way to generate professional-looking screenplays through both the command-line interface and the web application.

## PDF Generation Process

The PDF generation system follows a pipeline architecture where the Fountain script passes through several processing stages before becoming a formatted PDF document.

### Overview

```mermaid
graph LR
    subgraph "Input"
        FountainScript["Fountain Script"]
        Settings["PDF Settings"]
    end

    subgraph "Processing"
        Parser["Fountain Parser"] 
        PdfController["PDF Controller"]
        PdfMaker["PDF Maker"]
        Liner["Fountain Liner"]
    end

    subgraph "Output"
        PDF["PDF Document"]
    end

    FountainScript --> Parser
    Parser --> Liner
    Liner --> PdfMaker
    Settings --> PdfMaker
    PdfController --> PdfMaker
    PdfMaker --> PDF

    subgraph "PDF Features"
        TitlePage["Title Page"]
        SceneHeadings["Scene Headings"]
        DialogueFormatting["Dialogue Formatting"]
        PageNumbering["Page Numbering"]
        Watermarks["Watermarks"]
        Headers["Headers/Footers"]
        FontStyles["Font Styles"]
    end

    PdfMaker --> TitlePage
    PdfMaker --> SceneHeadings
    PdfMaker --> DialogueFormatting
    PdfMaker --> PageNumbering
    PdfMaker --> Watermarks
    PdfMaker --> Headers
    PdfMaker --> FontStyles
```

Sources:
- [js/utils/pdfmaker.js:189-495]()
- [js/utils/pdfmaker.js:498-502]()
- [js/core/controller/pdf-controller.js:9-71]()

### Components

- **Fountain Parser**: Parses the Fountain script into a structured format that can be processed by the PDF generator.
- **Fountain Liner**: Arranges the parsed content into lines according to screenplay formatting rules.
- **PDF Controller**: Manages the PDF generation process, handling settings and font loading.
- **PDF Maker**: The core component that creates the PDF document and populates it with properly formatted content.

Each component in the pipeline plays a specific role in transforming the raw Fountain script into a professionally formatted PDF screenplay.

Sources:
- [js/utils/pdfmaker.js:189-495]()
- [js/core/controller/pdf-controller.js:9-71]()

## Core Implementation

### PDF Maker Module

The `pdfmaker.js` module is the heart of the PDF generation system. It leverages the PDFKit library and extends it with screenplay-specific functionality.

```mermaid
classDiagram
    class pdfmaker {
        +create_simplestream(filepath)
        +initDoc(opts)
        +finishDoc(doc, callback, filepath)
        +generate(doc, opts)
        +get_pdf(opts)
    }

    class PDFDocument {
        +text(text, x, y, options)
        +format_text(text, x, y, options)
        +simple_text(text, x, y)
        +reset_format()
    }

    pdfmaker --> PDFDocument: creates and configures

    class PdfController {
        -settings
        -scriptModel
        -fontFixEnabled
        +getPdf(callback, filePath, customFonts)
        -_fontFix(doc)
    }

    PdfController --> pdfmaker: uses
```

Key functions in the `pdfmaker.js` module:

- `initDoc` (lines 48-158): Initializes a new PDF document with the specified options, including paper size, margins, and fonts.
- `generate` (lines 189-495): Populates the PDF with content, handling title pages, scene headings, dialogue, action blocks, and various formatting features.
- `finishDoc` (lines 170-174): Finalizes the PDF document and triggers the callback.
- `get_pdf` (lines 498-502): The main entry point that orchestrates the entire PDF generation process.

Sources:
- [js/utils/pdfmaker.js:48-158]()
- [js/utils/pdfmaker.js:170-174]()
- [js/utils/pdfmaker.js:189-495]()
- [js/utils/pdfmaker.js:498-502]()

### PdfController Class

The `PdfController` class serves as a higher-level interface to the PDF generation functionality. It handles:

- Loading and applying settings from the application's settings model
- Loading appropriate fonts
- Managing the script model that contains the parsed Fountain content
- Calling the PDF maker with the correct parameters

The main method is `getPdf`, which takes:

- `callback`: Function to call when PDF generation is complete
- `filePath`: Path to save the PDF (optional for CLI use)
- `customFonts`: Custom fonts to use (optional)

Sources:
- [js/core/controller/pdf-controller.js:21-57]()
- [js/core/controller/pdf-controller.js:59-66]()

## Configuration Options

The PDF generation system provides a wide range of configuration options to customize the output PDF according to user preferences and industry standards.

### Basic Options

| Option | Description | Default |
|--------|-------------|---------|
| `print_profile` | Paper size ("a4" or "usletter") | "a4" |
| `print_title_page` | Whether to include a title page | true |
| `show_page_numbers` | Whether to show page numbers | true |
| `print_header` | Text to include in the header | "" |
| `print_footer` | Text to include in the footer | "" |
| `print_watermark` | Text to display as a watermark | "" |
| `font_family` | Font to use (Courier, CourierPrime, etc.) | "Courier" |

### Formatting Options

| Option | Description | Default |
|--------|-------------|---------|
| `embolden_scene_headers` | Make scene headers bold | false |
| `underline_scene_headers` | Underline scene headers | false |
| `scenes_numbers` | Show scene numbers (none, left, right, both) | "none" |
| `split_dialogue` | Split dialogue between pages | true |
| `double_space_between_scenes` | Add extra line between scenes | false |
| `print_sections` | Include section headings | false |
| `print_synopsis` | Include synopsis | false |
| `number_sections` | Auto-number sections | false |
| `use_dual_dialogue` | Format dual dialogue in two columns | true |
| `print_notes` | Include notes in the output | false |
| `scene_continuation_top` | Add "CONTINUED" at the top of split scenes | false |
| `scene_continuation_bottom` | Add "CONTINUED" at the bottom of split scenes | false |
| `text_scene_continued` | Custom text for scene continuation | "CONTINUED" |

Sources:
- [docs/clients.md:82-103]()
- [js/core/controller/pdf-controller.js:32-53]()
- [js/utils/pdfmaker.js:296-317]()
- [js/utils/pdfmaker.js:352-393]()

## Text Formatting

The PDF generator supports rich text formatting using Fountain markup:

- `*italic text*` - renders as italic
- `**bold text**` - renders as bold
- `***bold italic text***` - renders as both bold and italic
- `_underlined text_` - renders as underlined
- `[[note text]]` - renders as a note (if enabled)

These formatting options can be combined to create properly styled screenplay elements like scene headings, character names, dialogue, and action paragraphs.

Sources:
- [js/utils/pdfmaker.js:107-153]()

## Font Support

The PDF generation system supports several font families:

- Courier (default)
- Courier Prime
- Courier Prime Cyrillic
- Kosugi

Custom fonts can also be provided through a JavaScript file generated using the `afterwriting-fonts` tool:

```
afterwriting-fonts --regular MyFontRegular.ttf --output my-font.js
node awc.js --source screenplay.fountain --pdf --fonts ./my-font.js
```

The font loading is handled by the `PdfController` class, which selects the appropriate font loader based on the configuration.

Sources:
- [docs/clients.md:205-222]()
- [js/core/controller/pdf-controller.js:24-32]()
- [js/utils/pdfmaker.js:63-77]()

## Command-Line Usage

The PDF generation functionality is available through the command-line interface (CLI), making it easy to integrate into scripts and automation workflows.

Basic usage:

```
node awc.js --source screenplay.fountain --pdf screenplay.pdf
```

Using a configuration file:

```
node awc.js --source screenplay.fountain --pdf --config config.json
```

Overriding specific settings:

```
node awc.js --source screenplay.fountain --pdf --setting print_title_page=false --setting scenes_numbers=both
```

Using custom fonts:

```
node awc.js --source screenplay.fountain --pdf --fonts my-font.js
```

Sources:
- [docs/clients.md:27-41]()
- [docs/clients.md:47-52]()
- [docs/clients.md:105-111]()
- [docs/clients.md:210-221]()
- [js/client/client-controller.js:44-66]()
- [js/client/options.js:8-42]()

## Integration with Other Components

The PDF generation system integrates with several other components of the afterwriting-labs project:

### Script Model Integration

The PDF generator uses the parsed Fountain script from the script model, which contains the structured representation of the screenplay.

```mermaid
graph TD
    subgraph "Script Processing"
        ScriptModel["scriptModel"]
        FountainParser["Fountain Parser"]
        FountainLiner["Fountain Liner"]
    end

    subgraph "PDF Generation"
        PdfController["pdfController"]
        PdfMaker["pdfmaker.js"]
        FontLoaders["fontLoaders"]
    end

    ScriptModel -- "parsed" --> PdfController
    PdfController -- "settings" --> PdfMaker
    PdfController -- "customFonts" --> PdfMaker
    FontLoaders -- "font" --> PdfController
    PdfMaker -- "get_pdf()" --> PDF["PDF output"]
```

### Settings Model Integration

The PDF generator uses the settings model to apply user preferences for formatting and styling the PDF output.

### Command-Line and Web Interfaces

Both the command-line interface and the web application provide ways for users to configure and generate PDFs:

- The command-line interface uses the `client-controller.js` to handle PDF generation requests
- The web interface provides a user-friendly way to configure settings and preview the PDF before generating it

Sources:
- [js/core/controller/pdf-controller.js:11-16]()
- [js/client/client-controller.js:8-22]()
- [js/client/client-controller.js:44-66]()

## Technical Details

### PDF Document Creation

The PDF is created using the PDFKit library, with custom extensions to handle screenplay-specific formatting:

- The `text` method is overridden to handle rich text formatting (bold, italic, underline)
- Custom methods like `format_text` and `simple_text` provide additional formatting capabilities
- Special handling for screenplay elements like scene headings, dialogue, and action paragraphs

### PDF Generation Process

The PDF generation process follows these steps:

1. **Initialization**: Create a new PDFKit document with appropriate settings
2. **Title Page**: Add a title page if enabled, with elements like title, author, and contact information
3. **Content Generation**: Add the screenplay content page by page, handling proper formatting and layout
4. **Finalization**: Finalize the document and either save it to a file or return it as a blob

Sources:
- [js/utils/pdfmaker.js:48-158]()
- [js/utils/pdfmaker.js:189-495]()
- [js/utils/pdfmaker.js:236-274]()
- [js/utils/pdfmaker.js:283-494]()

This documentation provides an overview of the PDF generation system in afterwriting-labs. For information about the Fountain parser that prepares the screenplay for PDF generation, see [Fountain Parser](#3.1).

---

# Page: File Storage

# File Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- js/core/view/base-component.js
- js/plugin/io/controller/open-controller.js
- js/plugin/io/view/open-view-presenter.js
- js/plugin/io/view/open-view.js
- js/plugin/io/view/open.hbs
- js/plugin/io/view/save-view-presenter.js
- js/plugin/io/view/save-view.js

</details>



## Purpose and Scope

This document describes the file storage system used in afterwriting-labs. The storage system enables users to load and save screenplay files from/to multiple locations: local storage, Dropbox, and Google Drive. For detailed information about implementation specifics of each storage option, see [Local Storage](#3.3.1), [Dropbox Integration](#3.3.2), or [Google Drive Integration](#3.3.3).

## Storage Architecture

The file storage system in afterwriting-labs follows the Model-View-Presenter architecture pattern, separating file operations from the UI. It supports multiple storage backends with a consistent interface.

```mermaid
graph TD
    subgraph "User Interface"
        OpenView["OpenView"]
        SaveView["SaveView"]
    end

    subgraph "Presenters"
        OpenViewPresenter["OpenViewPresenter"]
        SaveViewPresenter["SaveViewPresenter"]
    end

    subgraph "Controllers"
        OpenController["OpenController"]
        SaveController["SaveController"]
        SaveMobileController["SaveMobileController"]
    end

    subgraph "Model"
        IoModel["IoModel"]
        ScriptModel["ScriptModel"]
    end

    subgraph "Storage Utilities"
        local["Local"]
        db["Dropbox"]
        gd["GoogleDrive"]
    end

    OpenView --> OpenViewPresenter
    SaveView --> SaveViewPresenter
    
    OpenViewPresenter --> OpenController
    SaveViewPresenter --> SaveController
    SaveViewPresenter --> SaveMobileController
    
    OpenController --> IoModel
    SaveController --> IoModel
    
    OpenController --> local
    OpenController --> db
    OpenController --> gd
    
    SaveController --> local
    SaveController --> db
    SaveController --> gd
    
    OpenController --> ScriptModel
    SaveController --> ScriptModel
```

Sources: [js/plugin/io/controller/open-controller.js:1-229](), [js/plugin/io/view/open-view.js:1-117](), [js/plugin/io/view/save-view.js:1-77](), [js/plugin/io/view/open-view-presenter.js:1-80](), [js/plugin/io/view/save-view-presenter.js:1-84]()

### Key Components

| Component | Description | File |
|-----------|-------------|------|
| OpenController | Manages loading files from various sources | [js/plugin/io/controller/open-controller.js]() |
| SaveController | Manages saving files to various destinations | (not shown in provided files) |
| SaveMobileController | Handles mobile PDF saving | (not shown in provided files) |
| IoModel | Stores metadata about files (paths, links, IDs) | (referenced in controllers) |
| OpenView | UI for file opening operations | [js/plugin/io/view/open-view.js]() |
| SaveView | UI for file saving operations | [js/plugin/io/view/save-view.js]() |

## File Operations Workflow

The file storage system facilitates two primary operations: opening files and saving files. Each operation supports multiple sources/destinations.

```mermaid
flowchart LR
    subgraph "File Sources"
        New["New File"]
        Local["Local File"]
        Dropbox["Dropbox"]
        GDrive["Google Drive"]
        Samples["Sample Files"]
        LastUsed["Last Used File"]
    end

    subgraph "Processing"
        Open["OpenController"]
        Script["ScriptModel"]
        Save["SaveController"]
    end

    subgraph "File Destinations"
        LocalSave["Local Download"]
        DropboxSave["Dropbox"]
        GDriveSave["Google Drive"]
    end

    New --> Open
    Local --> Open
    Dropbox --> Open
    GDrive --> Open
    Samples --> Open
    LastUsed --> Open
    
    Open --> Script
    Script --> Save
    
    Save --> LocalSave
    Save --> DropboxSave
    Save --> GDriveSave
```

Sources: [js/plugin/io/controller/open-controller.js:98-146](), [js/plugin/io/view/save-view-presenter.js:47-80]()

## Opening Files

The system provides multiple sources for loading script files:

1. **Create New** - Creates a new empty script
2. **Load File** - Opens a file from local storage
3. **Open from Dropbox** - Loads a file from Dropbox
4. **Open from Google Drive** - Loads a file from Google Drive
5. **Last editor's content** - Reopens the last edited script
6. **Samples** - Provides built-in sample scripts

The UI for these options is defined in the `open.hbs` template and handled by the `OpenView` component.

```mermaid
sequenceDiagram
    participant User
    participant OpenView
    participant OpenViewPresenter
    participant OpenController
    participant StorageBackend as "Storage Backend (local/db/gd)"
    participant ScriptModel
    
    User->>OpenView: Selects file source
    OpenView->>OpenViewPresenter: Dispatches event
    OpenViewPresenter->>OpenController: Calls appropriate method
    
    alt Create New
        OpenController->>ScriptModel: Sets empty script
    else Open Sample
        OpenController->>OpenController: Loads sample content
        OpenController->>ScriptModel: Sets script content
    else Open Local File
        User->>OpenView: Selects file
        OpenView->>OpenViewPresenter: open-file event
        OpenViewPresenter->>OpenController: openFile(selectedFile)
        OpenController->>ScriptModel: Sets script content
    else Open from Dropbox/Google Drive
        OpenController->>StorageBackend: Requests file list
        StorageBackend->>OpenController: Returns file list
        User->>OpenController: Selects file
        OpenController->>StorageBackend: load_file()
        StorageBackend->>OpenController: Returns file content
        OpenController->>ScriptModel: Sets script content
    else Open Last Used
        OpenController->>ScriptModel: Sets last used script
    end
    
    OpenController->>ScriptModel: Updates metadata
```

Sources: [js/plugin/io/controller/open-controller.js:98-146](), [js/plugin/io/view/open-view.js:42-86](), [js/plugin/io/view/open-view-presenter.js:46-75]()

### File Opening Implementation

When a file is opened, the `OpenController` handles loading the content from the selected source and updating the `ScriptModel`. It also updates the `IoModel` with metadata about the opened file such as file paths and IDs.

Key methods in `OpenController`:
- `createNew()` - Creates a new empty script
- `openSample(name)` - Opens a sample script
- `openLastUsed()` - Opens the last used script
- `openFile(selectedFile)` - Opens a file from local storage
- `openFromDropbox()` - Opens a file from Dropbox
- `openFromGoogleDrive()` - Opens a file from Google Drive

These methods all ultimately call `_setScript()`, which updates the script model and clears previous file metadata:

```javascript
_setScript: function(value) {
    this._clearLastOpened();
    this.editorController.cleanUp();
    this.scriptModel.script = value;
    this.themeController.clearSelectedSection();
}
```

Sources: [js/plugin/io/controller/open-controller.js:203-212]()

## Saving Files

The system provides multiple destinations for saving script files:

1. **Save locally** - Downloads the file to the user's computer
2. **Save to Dropbox** - Saves the file to Dropbox
3. **Save to Google Drive** - Saves the file to Google Drive

Each destination is available for both Fountain format scripts and PDF exports.

```mermaid
sequenceDiagram
    participant User
    participant SaveView
    participant SaveViewPresenter
    participant SaveController
    participant StorageBackend as "Storage Backend (local/db/gd)"
    
    User->>SaveView: Selects save destination
    SaveView->>SaveViewPresenter: Dispatches event
    SaveViewPresenter->>SaveController: Calls appropriate method
    
    alt Save Fountain Locally
        SaveController->>StorageBackend: saveFountainLocally()
        StorageBackend->>User: File download
    else Save Fountain to Dropbox
        SaveController->>StorageBackend: saveFountainToDropbox()
        StorageBackend->>SaveController: Returns file path
        SaveController->>SaveController: Updates IoModel
    else Save Fountain to Google Drive
        SaveController->>StorageBackend: saveFountainToGoogleDrive()
        StorageBackend->>SaveController: Returns file metadata
        SaveController->>SaveController: Updates IoModel
    else Save PDF Locally/To Dropbox/To Google Drive
        SaveController->>SaveController: Generates PDF
        SaveController->>StorageBackend: Save PDF
    end
```

Sources: [js/plugin/io/view/save-view.js:42-52](), [js/plugin/io/view/save-view-presenter.js:47-80]()

## UI Integration

The file storage functionality is exposed through two primary UI sections:

1. **Open View** - For opening files from various sources
2. **Save View** - For saving files to various destinations

Both views are implemented using the SectionViewMixin, which allows them to be displayed as sections in the application's main interface.

### Open View

The Open View provides options for creating a new script, loading a file from local storage, Dropbox, or Google Drive, and opening sample scripts or the last used script.

The view is defined by:
- `OpenView` component - Handles UI rendering and events
- `OpenViewPresenter` - Connects the view to the OpenController
- `open.hbs` template - Defines the HTML structure

The availability of cloud storage options is controlled by the `displayOpenFromDropbox` and `displayOpenFromGoogleDrive` properties, which are set based on the availability of these services.

Sources: [js/plugin/io/view/open-view.js:17-102](), [js/plugin/io/view/open.hbs:1-36]()

### Save View

The Save View provides options for saving scripts in Fountain format or PDF to local storage, Dropbox, or Google Drive.

The view is defined by:
- `SaveView` component - Handles UI rendering and events
- `SaveViewPresenter` - Connects the view to the SaveController
- `save.hbs` template (not provided in the files)

Similar to the Open View, the availability of cloud storage options is controlled by the `displayOpenFromDropbox` and `displayOpenFromGoogleDrive` properties.

Sources: [js/plugin/io/view/save-view.js:17-73](), [js/plugin/io/view/save-view-presenter.js:47-80]()

## Last Used Tracking

The system tracks the last used script to allow users to quickly resume their work. This is implemented in the `OpenController`, which:

1. Saves the current script content to local storage when it changes
2. Extracts and saves the script title from the content
3. Records the date when the script was last modified
4. Provides the `openLastUsed()` method to reload the last used script

The last used script information is displayed in the Open View, showing the title and date when it was last modified.

Sources: [js/plugin/io/controller/open-controller.js:62-93](), [js/plugin/io/controller/open-controller.js:108-112]()

## Cloud Storage Integration

The system integrates with two cloud storage services: Dropbox and Google Drive. These integrations are implemented through utility modules:

- `db` - Handles Dropbox API interactions
- `gd` - Handles Google Drive API interactions

Both services provide similar functionality:
- Listing files with a tree-based browser interface
- Loading file content
- Saving file content

The `OpenController` initializes these services in its `init()` method and handles callbacks from them when files are loaded or saved.

Sources: [js/plugin/io/controller/open-controller.js:54-57](), [js/plugin/io/controller/open-controller.js:126-146]()

## Conclusion

The File Storage system in afterwriting-labs provides a flexible and user-friendly way to manage screenplay files. It supports multiple storage backends, tracks last used files, and integrates with popular cloud storage services. The implementation follows the MVP pattern, separating concerns between models, views, and presenters, which results in a maintainable and extensible system.

For more detailed information about specific storage implementations, refer to the dedicated pages for [Local Storage](#3.3.1), [Dropbox Integration](#3.3.2), and [Google Drive Integration](#3.3.3).

---

# Page: Local Storage

# Local Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- js/core/view/base-component.js
- js/plugin/io/controller/open-controller.js
- js/plugin/io/view/open-view-presenter.js
- js/plugin/io/view/open-view.js
- js/plugin/io/view/open.hbs
- js/plugin/io/view/save-view-presenter.js
- js/plugin/io/view/save-view.js

</details>



## Purpose and Scope

This document describes the local storage system in the 'afterwriting-labs' application, which provides functionality for storing and retrieving screenplay data within the browser's local storage. This allows users to automatically save their work and restore it between sessions without requiring external services. For information about cloud storage options, see [Dropbox Integration](#3.3.2) and [Google Drive Integration](#3.3.3).

## Overview of Local Storage System

The local storage system is part of the larger I/O subsystem that provides file management capabilities for the application. It uses the browser's localStorage API to persist screenplay data, which ensures that users don't lose their work if they close the browser.

```mermaid
flowchart TB
    subgraph "User Actions"
        createNew["Create New Script"]
        openLastUsed["Open Last Used"]
        editScript["Edit Script"]
    end

    subgraph "Controllers"
        openController["OpenController"]
        saveController["SaveController"]
        editorController["EditorController"]
    end

    subgraph "Models"
        scriptModel["ScriptModel"]
        ioModel["IoModel"]
        lastUsedInfo["LastUsedInfo"]
    end

    subgraph "Browser Storage"
        localStorage["Browser localStorage API"]
    end

    createNew --> openController
    openLastUsed --> openController
    editScript --> editorController
    
    openController --> scriptModel
    saveController --> scriptModel
    editorController --> scriptModel
    
    openController -- "store/retrieve" --> localStorage
    openController -- "populates" --> lastUsedInfo
    lastUsedInfo -- "referenced by" --> ioModel

    scriptModel -- "script content changes" --> localStorage
```

Sources: [js/plugin/io/controller/open-controller.js:54-93](), [js/plugin/io/controller/open-controller.js:148-153]()

## Key Components and Responsibilities

The Local Storage system consists of several key components that work together to provide a seamless experience for the user.

### Storage Interface

The application interacts with the browser's localStorage API through a `storage` object injected into the OpenController. This object provides methods for storing and retrieving data.

```mermaid
classDiagram
    class "OpenController" {
        +storage: Storage
        +scriptModel: ScriptModel
        +ioModel: IoModel
        +init()
        +createNew()
        +openLastUsed()
        +openFile()
    }
    
    class "Storage" {
        +setItem(key, value)
        +getItem(key)
    }
    
    class "LastUsedInfo" {
        +script: String
        +date: String
        +title: String
    }
    
    class "IoModel" {
        +lastUsedInfo: LastUsedInfo
        +fileName: String
    }
    
    "OpenController" --> "Storage" : uses
    "OpenController" --> "IoModel" : updates
    "OpenController" --> "LastUsedInfo" : creates
    "IoModel" --> "LastUsedInfo" : contains
```

Sources: [js/plugin/io/controller/open-controller.js:26-28](), [js/plugin/io/controller/open-controller.js:64-83](), [js/plugin/io/controller/open-controller.js:85-93]()

### OpenController

The `OpenController` is responsible for loading content from various sources, including local storage. It handles:

1. Initializing the storage system
2. Saving the current script to local storage when it changes
3. Loading the last used script from local storage
4. Creating a `LastUsedInfo` object with metadata about the last used script

Key methods include:
- `init()`: Sets up event listeners and loads last used script information
- `openLastUsed()`: Loads the last used script from local storage
- `_setScript()`: Updates the script model and clears previous file information
- `_openLastUsedOnStartup()`: Automatically loads the last used script if the setting is enabled

Sources: [js/plugin/io/controller/open-controller.js:54-93](), [js/plugin/io/controller/open-controller.js:108-112](), [js/plugin/io/controller/open-controller.js:148-153](), [js/plugin/io/controller/open-controller.js:203-211]()

### SaveController

While not fully provided in the sources, the `SaveController` is referenced and handles saving content to various destinations. For local storage, the automatic saving happens in the `OpenController` when the script content changes.

### User Interface Components

The UI components related to local storage include:

1. **OpenView**: Provides UI elements for opening the last used script
   - Includes a "Last editor's content" link showing the title and date
   - Handles click events to trigger opening the last used script

2. **OpenViewPresenter**: Connects the OpenView to the underlying controllers
   - Binds the lastUsedInfo from IoModel to the view
   - Handles events from the view and delegates to the appropriate controller methods

Sources: [js/plugin/io/view/open-view.js:10-115](), [js/plugin/io/view/open-view-presenter.js:11-79](), [js/plugin/io/view/open.hbs:18-20]()

## Storage Operations

### Saving to Local Storage

The application automatically saves the current script to local storage whenever the script content changes. This is implemented through a property binding in the `OpenController`:

```mermaid
sequenceDiagram
    participant User
    participant EditorController
    participant ScriptModel
    participant OpenController
    participant LocalStorage

    User->>EditorController: Edit script
    EditorController->>ScriptModel: Update script content
    ScriptModel-->>OpenController: script property changed (binding)
    OpenController->>OpenController: Extract title from script
    OpenController->>LocalStorage: setItem('last-used-script', script)
    OpenController->>LocalStorage: setItem('last-used-date', current date)
    OpenController->>LocalStorage: setItem('last-used-title', extracted title)
```

The OpenController binds to the `script` property of the ScriptModel and stores the following information:
- `last-used-script`: The actual script content
- `last-used-date`: The date when the script was last modified
- `last-used-title`: The title extracted from the script content

Sources: [js/plugin/io/controller/open-controller.js:62-83]()

### Loading from Local Storage

Loading from local storage happens in two ways:

1. **Manual loading**: When the user clicks on the "Last editor's content" link
2. **Automatic loading**: When the application starts (if enabled in settings)

The loading process:

```mermaid
sequenceDiagram
    participant User
    participant OpenView
    participant OpenViewPresenter
    participant OpenController
    participant LocalStorage
    participant ScriptModel

    alt Manual Loading
        User->>OpenView: Click "Last editor's content"
        OpenView->>OpenViewPresenter: open-last-used event
        OpenViewPresenter->>OpenController: openLastUsed()
    else Automatic Loading
        OpenController->>OpenController: _openLastUsedOnStartup()
        Note over OpenController: Checks settings.load_last_opened
    end
    
    OpenController->>ScriptModel: script = localStorage.getItem('last-used-script')
    ScriptModel-->>User: Display loaded script
```

When the application initializes, it checks if there is a last used script in local storage and creates a `LastUsedInfo` object with the script content, date, and title. This information is then displayed in the UI.

Sources: [js/plugin/io/controller/open-controller.js:85-93](), [js/plugin/io/controller/open-controller.js:108-112](), [js/plugin/io/controller/open-controller.js:148-153]()

### Auto-loading Last Used Script

The application includes a setting to automatically load the last used script when starting up. This is implemented in the `_openLastUsedOnStartup` method of the `OpenController`:

```javascript
if (this.settings.load_last_opened) {
    this.openLastUsed();
    this.pub('plugin/io/startup/opened-last-used');
}
```

This method is called when the user settings are loaded, ensuring that the script is loaded only after all settings are applied.

Sources: [js/plugin/io/controller/open-controller.js:148-153]()

## Integration with Other Systems

The local storage system integrates with other parts of the application:

1. **Script Model**: The script content is stored in and retrieved from the ScriptModel
2. **Settings**: The auto-load behavior is controlled by user settings
3. **Editor Controller**: Used to clean up the editor when loading a new script
4. **Theme Controller**: Used to clear the selected section when loading a new script
5. **Other Storage Systems**: Local storage is one of several storage options, alongside Dropbox and Google Drive

When a user switches between different storage sources (e.g., from Dropbox to local storage), the `_clearLastOpened` method ensures that all file references are properly reset.

```mermaid
graph TD
    subgraph "Storage Options"
        localStorage["Local Storage"]
        dropbox["Dropbox"]
        googleDrive["Google Drive"]
    end

    subgraph "Controllers"
        openController["OpenController"]
        saveController["SaveController"]
    end

    subgraph "User Interface"
        openView["OpenView"]
        saveView["SaveView"]
    end

    subgraph "Core Models"
        scriptModel["ScriptModel"]
        settings["Settings"]
    end

    openView --> openController
    saveView --> saveController
    
    openController --> localStorage
    openController --> dropbox
    openController --> googleDrive
    saveController --> localStorage
    saveController --> dropbox
    saveController --> googleDrive
    
    openController --> scriptModel
    saveController --> scriptModel
    settings --> openController
```

Sources: [js/plugin/io/controller/open-controller.js:214-224](), [js/plugin/io/controller/open-controller.js:203-211]()

## Summary

The Local Storage system in afterwriting-labs provides a reliable way to automatically save and restore user content between browser sessions. It works by:

1. Automatically saving the script content to localStorage whenever it changes
2. Extracting and storing metadata like the title and last modified date
3. Providing a user interface to view and load the last used script
4. Supporting automatic loading of the last used script at startup (configurable)

This functionality ensures that users don't lose their work unexpectedly and can easily continue from where they left off, even if they didn't explicitly save their screenplay to a file.

---

# Page: Dropbox Integration

# Dropbox Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- js/utils/dropbox.js
- test/acceptance/spec/app.js
- test/acceptance/spec/open.js
- test/acceptance/spec/preview.js
- test/acceptance/spec/save.js
- test/acceptance/spec/settings.js
- test/acceptance/spec/smoke.js

</details>



This document details the Dropbox integration within the afterwriting-labs application, explaining how users can load from and save files to their Dropbox accounts. For information about other storage options, see [Local Storage](#3.3.1) and [Google Drive Integration](#3.3.3).

## Overview

The Dropbox integration enables users to:
- Authenticate with their Dropbox account
- Browse and open Fountain screenplay files from Dropbox
- Save Fountain screenplay files to Dropbox
- Save generated PDF files to Dropbox

The integration is implemented using the Dropbox JavaScript SDK and operates entirely client-side.

Sources: [js/utils/dropbox.js:1-276]()

## Authentication Flow

The application uses the Dropbox OAuth 2.0 flow to authorize access to user files.

```mermaid
sequenceDiagram
    participant "User" as U
    participant "AfterWriting App" as A
    participant "Auth Popup" as P
    participant "Dropbox API" as D
    
    U->>A: "Click Open/Save to Dropbox"
    A->>A: "Check if already authenticated"
    alt Not authenticated
        A->>P: "Open popup with Dropbox auth URL"
        P->>D: "Request authorization"
        D->>P: "Authorization page"
        U->>P: "Authorize app"
        D->>P: "Redirect with access token"
        P->>A: "Post message with token"
        A->>A: "Store token in cookie"
    end
    A->>D: "Make API request with token"
    D->>A: "Return requested data"
    A->>U: "Display files/confirmation"
```

The authentication process is triggered when a user attempts to open or save a file to Dropbox. If not already authenticated, the application creates a popup window where the user can authorize access. Upon successful authorization, the token is stored in a cookie for future use.

Sources: [js/utils/dropbox.js:23-67]()

## Core Components

```mermaid
graph TD
    subgraph "Dropbox Integration"
        DropboxUtil["dropbox.js Utility Module"]
        DropboxSDK["Dropbox JavaScript SDK"]
        AuthModule["Authentication Handler"]
        FileOperations["File Operations"]
    end
    
    subgraph "App Components"
        IoModel["IO Model"]
        OpenController["Open Controller"]
        SaveController["Save Controller"]
        UIComponents["UI Components"]
    end
    
    IoModel --> DropboxUtil
    OpenController --> DropboxUtil
    SaveController --> DropboxUtil
    
    DropboxUtil --> AuthModule
    DropboxUtil --> FileOperations
    DropboxUtil --> DropboxSDK
    
    DropboxSDK --> "filesListFolder()"
    DropboxSDK --> "filesListFolderContinue()"
    DropboxSDK --> "filesDownload()"
    DropboxSDK --> "filesUpload()"
    
    UIComponents --> "Tree View"
    UIComponents --> "File Browser"
```

The Dropbox integration is primarily implemented in the `dropbox.js` utility module, which interfaces with the Dropbox JavaScript SDK. This module provides authentication, file listing, file loading, and file saving functionality to the application's Open and Save controllers.

Sources: [js/utils/dropbox.js:1-276]()

## Key Functions

### Initialization and Availability Check

The Dropbox module must be initialized before use, and it checks if it's available (not being used from a local file system).

```javascript
module.init = function() {
    this.initialised = true;
};

module.is_available = function() {
    return this.initialised && window.location.protocol !== 'file:';
};
```

Sources: [js/utils/dropbox.js:15-21]()

### File Operations

The module provides three main file operations:

1. **Listing files** - Retrieves a list of files and folders from Dropbox
2. **Loading files** - Downloads a file from Dropbox and loads its content into the editor
3. **Saving files** - Uploads a file to Dropbox, either a Fountain screenplay or a PDF

All operations are wrapped in an authentication method that ensures the user is authenticated before proceeding.

Sources: [js/utils/dropbox.js:90-269]()

## File Listing Process

```mermaid
flowchart TD
    start["list() Function Call"] --> auth["Authenticate with Dropbox"]
    auth --> isLazy{"Lazy Loading Enabled?"}
    
    isLazy -- "Yes" --> lazyList["Return a callback function\nfor on-demand loading"]
    isLazy -- "No" --> listAll["List all files recursively"]
    
    listAll --> pagination["Handle Pagination with conflate()"]
    pagination --> processResults["Process API Response"]
    processResults --> buildTree["Build File/Folder Tree"]
    buildTree --> returnTree["Return Tree to Callback"]
    
    lazyList --> callback["Return to Callback"]
```

The file listing process supports both eager loading (loading all files at once) and lazy loading (loading folders only when expanded). The implementation uses the Dropbox API's pagination support to handle large directories.

Sources: [js/utils/dropbox.js:90-192](), [js/utils/dropbox.js:194-206]()

## Loading and Saving Files

### Loading Files

```javascript
var load_file = function(path, callback) {
    client.filesDownload({
        path: path
    }).then(function(data) {
        var fileReader = new FileReader();
        fileReader.onload = function() {
            callback(this.result);
        };
        fileReader.readAsText(data.fileBlob);
    }).catch(function() {
        $.prompt('Cannot open the file');
        callback(undefined);
    });
};
```

When loading a file, the module:
1. Calls the Dropbox SDK's `filesDownload` method
2. Uses a `FileReader` to read the file content as text
3. Passes the content to the callback function

Sources: [js/utils/dropbox.js:208-222]()

### Saving Files

```javascript
var save = function(path, data, callback) {
    client.filesUpload({
        path: path,
        contents: data,
        mode: {
            '.tag': 'overwrite'
        }
    }).then(function(response) {
        callback();
    }).catch(function(error) {
        callback(error);
    });
};
```

When saving a file, the module:
1. Calls the Dropbox SDK's `filesUpload` method with the file path and content
2. Uses the 'overwrite' mode to replace existing files
3. Calls the callback function with the result

Sources: [js/utils/dropbox.js:256-269]()

## User Interface Integration

The Dropbox integration appears in two main areas of the application:

1. **Open Plugin** - Allows users to browse and open files from Dropbox
2. **Save Plugin** - Allows users to save Fountain or PDF files to Dropbox
3. **Preview Plugin** - Provides an option to save the generated PDF directly to Dropbox

```mermaid
graph TD
    subgraph "User Interface"
        OpenPlugin["Open Plugin"]
        SavePlugin["Save Plugin"]
        PreviewPlugin["Preview Plugin"]
        FileBrowser["File Browser Dialog"]
    end
    
    subgraph "Dropbox Integration"
        DropboxModule["dropbox.js Module"]
        Authentication["Authentication"]
        ListFiles["List Files"]
        LoadFile["Load File"]
        SaveFile["Save File"]
    end
    
    OpenPlugin -- "Open from Dropbox" --> Authentication
    OpenPlugin -- "Browse Files" --> ListFiles
    OpenPlugin -- "Select File" --> LoadFile
    
    SavePlugin -- "Save to Dropbox" --> Authentication
    SavePlugin -- "Browse Save Location" --> ListFiles
    SavePlugin -- "Save File" --> SaveFile
    
    PreviewPlugin -- "Save PDF to Dropbox" --> Authentication
    PreviewPlugin -- "Browse Save Location" --> ListFiles
    PreviewPlugin -- "Save PDF" --> SaveFile
    
    ListFiles --> FileBrowser
    FileBrowser -- "Selected File/Location" --> LoadFile
    FileBrowser -- "Selected File/Location" --> SaveFile
```

Sources: [test/acceptance/spec/open.js:66-89](), [test/acceptance/spec/save.js:37-116](), [test/acceptance/spec/preview.js:65-81]()

## Feature Availability

The Dropbox integration is conditionally available based on:

1. Whether the module has been initialized
2. Whether the application is running from a file:// URL (integration is disabled in this case)

The UI dynamically adjusts to show or hide Dropbox-related options based on availability.

Sources: [js/utils/dropbox.js:19-21](), [test/acceptance/spec/open.js:132-149](), [test/acceptance/spec/save.js:118-131](), [test/acceptance/spec/preview.js:108-119]()

## Implementation Details

### Configuration

The Dropbox integration uses:
- A client ID (`p5kky1t8t9c5pqy`)
- A redirect URI that differs between production and development environments

Sources: [js/utils/dropbox.js:3-11]()

### File Representation

Files and folders from Dropbox are represented with a consistent data structure:

```javascript
{
    isFolder: true/false,
    content: [], // For folders
    folder: "/parent/path",
    name: "filename.ext",
    path: "/full/path/to/file",
    entry: {} // Original Dropbox API entry
}
```

This structure is used throughout the application to represent Dropbox files and folders.

Sources: [js/utils/dropbox.js:79-88]()

### JSTree Conversion

For display in the file browser UI, the Dropbox files are converted to a format compatible with JSTree:

```javascript
module.convert_to_jstree = function(item) {
    var children = item.content.map(module.convert_to_jstree);
    var result = {
        text: item.name,
        id: item.path,
        data: item,
        type: item.isFolder ? 'default' : 'file',
        state: {
            opened: item.isRoot
        }
    };
    if (children.length) {
        result.children = children;
    }
    else if (is_lazy) {
        result.children = item.isFolder;
    }
    return result;
};
```

Sources: [js/utils/dropbox.js:236-254]()

## Error Handling

The Dropbox integration includes error handling for:

1. Authentication failures - Displaying appropriate messages if the user denies access
2. File operation failures - Notifying the user if a file cannot be opened or saved
3. Network issues - Gracefully handling connection problems

For example, when a file cannot be opened:

```javascript
.catch(function() {
    $.prompt('Cannot open the file');
    callback(undefined);
});
```

Sources: [js/utils/dropbox.js:217-220](), [test/acceptance/spec/save.js:98-114]()

## File Synchronization

The Dropbox module includes a sync mechanism that can periodically check for file updates:

```javascript
module.sync = function(path, timeout, sync_callback) {
    module.sync_timeout = setInterval(function() {
        module.load_file(path, function(content) {
            sync_callback(content);
        });
    }, timeout);
};

module.unsync = function() {
    clearInterval(module.sync_timeout);
};
```

This allows the application to keep its local content in sync with changes made to the Dropbox file.

Sources: [js/utils/dropbox.js:224-234]()

---

# Page: Google Drive Integration

# Google Drive Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- js/utils/googledrive.js

</details>



This document describes the Google Drive integration functionality in afterwriting-labs, which enables users to save, open, and synchronize screenplay files with Google Drive. For information about other file storage systems, see [File Storage](#3.3) or specific implementations like [Local Storage](#3.3.1) and [Dropbox Integration](#3.3.2).

## Overview

The Google Drive integration module provides a client-side JavaScript API for interacting with Google Drive, allowing users to:

- Authenticate with Google Drive
- List files and folders
- Load files from Google Drive
- Upload files to Google Drive
- Synchronize with files stored on Google Drive

Sources: [js/utils/googledrive.js:1-365]()

## Architecture

The Google Drive module follows a similar architecture to other storage systems in afterwriting-labs. It provides a standardized interface for the application to interact with Google Drive, abstracting away the complexities of the Google Drive API.

```mermaid
graph TD
    subgraph "User Interface"
        OpenView["Open View"]
        SaveView["Save View"]
    end

    subgraph "Controllers"
        OpenController["OpenController"]
        SaveController["SaveController"]
    end

    subgraph "Google Drive Module"
        Auth["auth()"]
        LoadFile["load_file()"]
        Upload["upload()"]
        List["list()"]
        Sync["sync()"]
    end

    subgraph "Google Services"
        GAPI["Google API Client"]
        GDrive["Google Drive API"]
    end

    OpenView --> OpenController
    SaveView --> SaveController
    
    OpenController --> LoadFile
    OpenController --> List
    SaveController --> Upload
    
    Auth --> GAPI
    LoadFile --> Auth
    Upload --> Auth
    List --> Auth
    Sync --> LoadFile
    
    GAPI --> GDrive
```

Sources: [js/utils/googledrive.js:9-365]()

## Authentication Flow

The Google Drive module uses OAuth 2.0 for authentication. The module handles the authentication flow and stores the access token for subsequent API calls.

```mermaid
sequenceDiagram
    participant App as "afterwriting-labs"
    participant Module as "googledrive.js"
    participant GAPI as "gapi.auth"
    participant GDrive as "Google Drive API"
    
    App->>Module: call method (load_file, upload, list)
    Module->>Module: auth_method wrapper
    Module->>Module: auth(callback)
    Module->>GAPI: authorize(true, handle_auth)
    
    alt Immediate auth successful
        GAPI->>Module: result with access_token
        Module->>Module: store access_token
        Module->>Module: execute original callback
    else Immediate auth failed
        GAPI->>Module: error result
        Module->>GAPI: authorize(false, handle_auth_fallback)
        
        alt Interactive auth successful
            GAPI->>Module: result with access_token
            Module->>Module: store access_token
            Module->>Module: execute original callback
        else Interactive auth failed
            GAPI->>Module: error result
            Module->>App: Display "Google Drive authorization failed"
        end
    end
    
    App->>GDrive: API calls with access_token
```

Sources: [js/utils/googledrive.js:26-78]()

## Key Components and Functions

### Initialization

The module initializes by loading the Google API client library and the auth module when the application starts.

```javascript
module.init = function() {
    if (window.location.protocol !== 'file:') {
        var tag = document.createElement('script'),
            script_tag = document.getElementsByTagName('script')[0];
        tag.async = 1;
        tag.src = 'https://apis.google.com/js/client.js';
        tag.onload = function() {
            gapi.load('auth');
        };
        script_tag.parentNode.insertBefore(tag, script_tag);
    }
};
```

Sources: [js/utils/googledrive.js:9-20]()

### Authentication Handler

The `auth_method` decorator function ensures that all API methods are authenticated before execution:

```javascript
var auth_method = function(method) {
    return function() {
        var method_args = arguments;
        module.auth(function() {
            method.apply(null, method_args);
        });
    };
};
```

Sources: [js/utils/googledrive.js:38-45]()

### File Operations

#### Loading Files

The module provides a `load_file` function to download content from Google Drive by file ID:

```mermaid
flowchart TD
    A["load_file(id, content_callback)"] --> B{"Authenticate"}
    B --> C["gapi.client.request\n(/drive/v2/files/id)"]
    C --> D{"Request successful?"}
    
    D -->|Yes| E["Get download URL"]
    D -->|No| F["Display error"]
    
    E --> G["download(url, callback)"]
    F --> H["Callback(undefined)"]
    
    G --> I["Process content"]
    I --> J["content_callback(content, link, id)"]
```

Sources: [js/utils/googledrive.js:101-122](), [js/utils/googledrive.js:127-136]()

#### Uploading Files

The `upload` function handles both creating new files and updating existing ones:

```mermaid
flowchart TD
    A["upload(options)"] --> B{"Authenticate"}
    B --> C["Read file as binary"]
    C --> D["Prepare multipart request"]
    
    D --> E{"Is update?"}
    E -->|Yes| F["PUT /upload/drive/v2/files/fileid"]
    E -->|No| G["POST /upload/drive/v2/files/"]
    
    F --> H{"Success?"}
    G --> H
    
    H -->|Yes| I["callback(response.result)"]
    H -->|No| J["Display error message"]
```

Sources: [js/utils/googledrive.js:141-209]()

#### Listing Files and Folders

The `list` function retrieves files and folders from Google Drive and organizes them into a tree structure:

```mermaid
flowchart TD
    A["list(callback, options)"] --> B{"Authenticate"}
    B --> C{"options.lazy?"}
    
    C -->|Yes| D["Return lazy loading function"]
    C -->|No| E["options.before?"]
    
    E -->|Yes| F["Execute options.before()"]
    E -->|No| G["Start listing files"]
    F --> G
    
    G --> H["conflate API calls\nto list all pages"]
    H --> I["Process items"]
    I --> J["Build file tree"]
    J --> K["options.after?"]
    
    K -->|Yes| L["Execute options.after()"]
    K -->|No| M["callback(root)"]
    L --> M
```

Sources: [js/utils/googledrive.js:214-319]()

#### File Synchronization

The module provides `sync` and `unsync` functions to periodically poll for file changes:

```javascript
module.sync = function(fileid, timeout, sync_callback) {
    module.sync_timeout = setInterval(function() {
        module.load_file(fileid, function(content) {
            sync_callback(content);
        });
    }, timeout);
};

module.unsync = function() {
    clearInterval(module.sync_timeout);
};
```

Sources: [js/utils/googledrive.js:83-96]()

## Integration with UI Components

The Google Drive module is used by the Open and Save controllers to provide Google Drive functionality in the user interface:

```mermaid
graph TD
    subgraph "User Interface"
        OpenDialog["Open Dialog"]
        SaveDialog["Save Dialog"]
    end
    
    subgraph "Controllers"
        OpenCtrl["Open Controller"]
        SaveCtrl["Save Controller"]
    end
    
    subgraph "Google Drive Module"
        GDrive["googledrive.js"]
        Auth["auth()"]
        LoadFile["load_file()"]
        Upload["upload()"]
        List["list()"]
        ConvertToJSTree["convert_to_jstree()"]
    end
    
    OpenDialog --> OpenCtrl
    SaveDialog --> SaveCtrl
    
    OpenCtrl --> List
    OpenCtrl --> LoadFile
    SaveCtrl --> Upload
    
    List --> Auth
    LoadFile --> Auth
    Upload --> Auth
    
    List --> ConvertToJSTree
```

Sources: [js/utils/googledrive.js:214-361]()

## JSTree Integration

The Google Drive module includes functionality to convert Google Drive files and folders into a format compatible with the JSTree library, which is used for displaying folder trees in the UI:

```javascript
module.convert_to_jstree = function(item) {
    var children = item.children.map(module.convert_to_jstree);
    var result = {
        text: item.title + (item.disabled ? ' (no permissions)' : ''),
        id: item.id,
        data: item,
        type: item.isFolder ? 'default' : (item.shared ? 'shared-file' : 'file'),
        state: {
            opened: item.isRoot,
            disabled: item.disabled
        }
    };
    if (children.length) {
        result.children = children;
    }
    else {
        result.children = item.isFolder;
    }
    return result;
};
```

Sources: [js/utils/googledrive.js:342-361]()

## Limitations and Considerations

- The Google Drive integration is only available when running the application in a browser (not in the file:// protocol)
- It requires internet connectivity
- Authentication may require user interaction
- The module handles Google Docs (.gdoc) files specially, performing additional content formatting

Sources: [js/utils/googledrive.js:22-24](), [js/utils/googledrive.js:111-113]()

## File Types and Special Handling

The module provides special handling for different file types:

| File Type | MIME Type | Special Handling |
|-----------|-----------|------------------|
| Regular files | application/octet-stream | Standard download |
| Google Docs | application/vnd.google-apps.document | Content formatting to fix line breaks |
| Folders | application/vnd.google-apps.folder | Special treatment in file listings |

Sources: [js/utils/googledrive.js:107-113](), [js/utils/googledrive.js:285-286]()

---

# Page: Editor

# Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- js/plugin/editor/controller/editor-controller.js
- js/plugin/editor/editor-plugin.js
- js/plugin/editor/view/editor-view-presenter.js
- js/plugin/io/io-plugin.js
- js/plugin/preview/preview-plugin.js
- js/plugin/settings/controller/settings-controller.js
- js/plugin/settings/settings-plugin.js
- js/plugin/stats/stats-plugin.js
- test/acceptance/helper/assert.js
- test/acceptance/helper/browser.js
- test/acceptance/helper/dom.js
- test/acceptance/helper/server/fake-dropbox.js
- test/acceptance/helper/user.js
- test/acceptance/spec/editor.js
- test/acceptance/tests.js

</details>



The Editor is a core component of afterwriting-labs that enables users to create and edit screenplay content in the Fountain format. This document describes the architecture, functionality, and implementation of the Editor system, focusing on its integration with various storage options, auto-save capabilities, and synchronization features. For information about the Fountain parser that processes the content, see [Fountain Parser](#3.1).

## Architecture Overview

The Editor is implemented as a plugin within the application's plugin architecture. It follows the Model-View-Presenter pattern and consists of several key components:

```mermaid
graph TD
    subgraph "Editor Plugin"
        editorPlugin["EditorPlugin"]
        editorModel["EditorModel"]
        editorController["EditorController"]
        initController["InitEditorController"]
        editorView["EditorView"]
        editorPresenter["EditorViewPresenter"]
    end
    
    subgraph "Core System"
        scriptModel["ScriptModel"]
        ioModel["IoModel"]
        themeController["ThemeController"]
    end
    
    subgraph "Storage Providers"
        dropbox["Dropbox API"]
        googleDrive["Google Drive API"]
        localStorage["Local Storage"]
    end

    editorPlugin --> editorModel
    editorPlugin --> editorController
    editorPlugin --> initController
    
    editorController --> editorModel
    editorController --> scriptModel
    editorController --> ioModel
    editorController --> themeController
    
    editorPresenter --> editorView
    editorPresenter --> editorModel
    editorPresenter --> scriptModel
    
    editorController --> dropbox
    editorController --> googleDrive
    editorController --> localStorage
```

Sources: [js/plugin/editor/editor-plugin.js:1-19](), [js/plugin/editor/controller/editor-controller.js:1-176](), [js/plugin/editor/view/editor-view-presenter.js:1-73]()

## Key Components

### EditorPlugin

The EditorPlugin initializes the Editor system by registering the necessary components with the application context.

Sources: [js/plugin/editor/editor-plugin.js:1-19]()

### EditorModel

The EditorModel maintains the state of the editor, including:
- Whether auto-save is enabled
- Whether synchronization is enabled
- Cursor position information
- Scroll position
- Content state tracking (pending changes, last sync content)

### EditorController

The EditorController handles the core logic of the Editor, including:

- **Auto-save functionality**: Periodically saves content to the selected storage provider
- **Synchronization**: Monitors and synchronizes content with remote storage
- **Content management**: Updates the script model with editor changes
- **Navigation**: Allows jumping to specific lines in the script

```mermaid
sequenceDiagram
    participant User
    participant EC as "EditorController"
    participant EM as "EditorModel"
    participant SM as "ScriptModel"
    participant SP as "Storage Provider"
    
    User->>EC: toggleAutoSave()
    EC->>EM: isAutoSaveEnabled = true
    EC->>EC: autoSaveSyncTimer = setInterval()
    EC->>EC: saveCurrentScript()
    EC->>EM: pendingChanges = false
    EC->>EM: saveInProgress = true
    EC->>SP: save(scriptModel.script)
    SP-->>EC: callback(success)
    EC->>EM: saveInProgress = false
    
    Note over EC,SP: Auto-save cycle repeats every 3 seconds
    
    User->>EC: toggleSync()
    EC->>EM: isSyncEnabled = true
    EC->>EM: contentBeforeSync = scriptModel.script
    EC->>SP: sync(path, 3000, handleSync)
    
    Note over EC,SP: Every 3 seconds, check for changes
    
    SP-->>EC: handleSync(newContent)
    EC->>EM: lastSyncContent = newContent
    EC->>SM: script = newContent
```

Sources: [js/plugin/editor/controller/editor-controller.js:1-176]()

### EditorViewPresenter

The EditorViewPresenter connects the editor view to the underlying model:
- Updates the view when the model changes
- Updates the model when the user modifies content
- Manages cursor position and scroll information

Sources: [js/plugin/editor/view/editor-view-presenter.js:1-73]()

## Key Features

### Storage Integration

The Editor integrates with multiple storage options, and its functionality adapts based on the currently selected storage provider:

| Storage Provider | Auto-Save | Sync | Description |
|-----------------|-----------|------|-------------|
| Dropbox         | ✓         | ✓    | Full support for auto-save and synchronization |
| Google Drive    | ✓         | ✓    | Full support for auto-save and synchronization |
| Local File      | ✗         | ✓    | Supports synchronization but not auto-save |
| Sample/New      | ✗         | ✗    | Neither auto-save nor sync are available |

Sources: [test/acceptance/spec/editor.js:61-146]()

### Auto-Save Functionality

The auto-save feature automatically saves content changes to the connected storage provider (Dropbox or Google Drive) every 3 seconds. Key behaviors:

1. Auto-save is only available when a file is loaded from a cloud storage provider
2. When enabled, content is saved immediately and then periodically
3. Changes are only saved when the content has actually changed
4. Auto-save and sync are mutually exclusive - enabling one disables the other

```mermaid
stateDiagram-v2
    [*] --> NoStorage: New/Sample Script
    [*] --> LocalStorage: Local File Loaded
    [*] --> CloudStorage: Dropbox/Google Drive File Loaded
    
    NoStorage --> CloudStorage: Save to Cloud
    LocalStorage --> CloudStorage: Save to Cloud
    
    state CloudStorage {
        [*] --> AutoSaveOff
        AutoSaveOff --> AutoSaveOn: Toggle Auto-Save
        AutoSaveOn --> AutoSaveOff: Toggle Auto-Save
        
        AutoSaveOff --> SyncOn: Toggle Sync
        SyncOn --> AutoSaveOff: Toggle Sync
        
        state AutoSaveOn {
            [*] --> Idle
            Idle --> Saving: Content Changed
            Saving --> Idle: Save Complete
        }
        
        state SyncOn {
            [*] --> Monitoring
            Monitoring --> Updating: Remote Change Detected
            Updating --> Monitoring: Update Complete
        }
    }
```

Sources: [js/plugin/editor/controller/editor-controller.js:35-105](), [test/acceptance/spec/editor.js:177-229]()

### Synchronization

The synchronization feature monitors the source file for changes and updates the editor content when changes are detected:

1. Content is checked for changes every 3 seconds
2. When changes are detected, the editor content is updated
3. Users can disable sync and choose to keep current content or revert to the content before sync was enabled
4. Sync and auto-save are mutually exclusive

Sources: [js/plugin/editor/controller/editor-controller.js:53-88](), [test/acceptance/spec/editor.js:230-282]()

## User Interface Elements

The Editor UI includes:

1. Text editing area with Fountain syntax support
2. Auto-save toggle button (visible only with cloud storage files)
3. Sync toggle button (visible only with files that support syncing)
4. Save buttons for different storage providers:
   - Save to Dropbox
   - Save to Google Drive
   - Save locally

The visibility of these buttons depends on the availability of the corresponding storage providers and the current file source.

Sources: [test/acceptance/spec/editor.js:17-129]()

## Integration with Other Systems

The Editor integrates with several other components of the application:

```mermaid
graph TD
    subgraph "Editor System"
        editorController["EditorController"]
        editorModel["EditorModel"]
    end
    
    subgraph "Script Processing"
        scriptModel["ScriptModel"]
        fountainParser["Fountain Parser"]
    end
    
    subgraph "Storage System"
        ioModel["IoModel"]
        dropboxUtil["Dropbox Utility"]
        gdriveUtil["Google Drive Utility"]
        localUtil["Local Storage Utility"]
    end
    
    subgraph "UI System"
        themeController["ThemeController"]
    end
    
    editorController --> scriptModel
    scriptModel --> fountainParser
    
    editorController --> ioModel
    editorController --> dropboxUtil
    editorController --> gdriveUtil
    editorController --> localUtil
    
    editorController --> themeController
    
    editorModel <--> editorController
```

Sources: [js/plugin/editor/controller/editor-controller.js:1-176](), [js/plugin/editor/view/editor-view-presenter.js:1-73]()

## Navigation and Positioning

The Editor supports programmatic navigation to specific lines in the script, which is used by other components (like the Statistics plugin) to enable jumping to particular elements in the screenplay. When navigating:

1. The cursor is positioned at the beginning of the specified line
2. The editor view is adjusted to make the line visible
3. The editor section is activated in the UI

Sources: [js/plugin/editor/controller/editor-controller.js:152-161]()

---

# Page: Statistics

# Statistics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- js/plugin/stats/model/queries.js
- js/plugin/stats/view/facts-view-presenter.js
- js/plugin/stats/view/stats-view-presenter.js
- js/plugin/stats/view/stats-view.js
- js/plugin/stats/view/stats.hbs
- js/theme/aw-bubble/presenter/base-section-view-presenter.js

</details>



This document describes the screenplay statistics and analysis features in afterwriting-labs. The Statistics system provides various analytical insights about a screenplay, including scene distribution, character interactions, script tempo, and more through visual charts and graphs. For information about the screenplay Preview functionality, see [Preview](#3.6).

## Overview

The Statistics system analyzes parsed screenplay tokens to generate insightful visualizations through a collection of specialized queries and chart renderers. These statistics help screenplay writers understand their script's structure, pacing, and character usage patterns.

Sources: [js/plugin/stats/view/stats-view.js:1-298](), [js/plugin/stats/view/stats-view-presenter.js:1-60]()

## System Architecture

The Statistics feature follows the application's Model-View-Presenter (MVP) pattern, with specific components responsible for querying data and rendering visualizations.

```mermaid
flowchart TD
    subgraph "Data Sources"
        ScriptModel["ScriptModel"]
        Settings["Settings"]
    end

    subgraph "Statistics System"
        StatsViewPresenter["StatsViewPresenter"]
        StatsView["StatsView"]
        Queries["Queries (queries.js)"]
        
        subgraph "Chart Components"
            Spider["SpiderChart"]
            Bar["BarChart"]
            Pie["PieChart"]
            Page["PageBalanceChart"]
            Line["LineChart"]
            Locations["LocationsBreakdown"]
        end
    end

    ScriptModel -->|"parsed_stats.tokens"| StatsViewPresenter
    ScriptModel -->|"parsed_stats.lines"| StatsViewPresenter
    Settings -->|"configuration"| StatsViewPresenter
    StatsViewPresenter -->|"runs queries"| Queries
    Queries -->|"returns statistics data"| StatsViewPresenter
    StatsViewPresenter -->|"provides data"| StatsView
    StatsView -->|"renders"| Chart_Components
    Chart_Components -->|"display in"| StatsView
```

Sources: [js/plugin/stats/view/stats-view-presenter.js:1-60](), [js/plugin/stats/view/stats-view.js:1-298]()

## Data Flow Process

The following diagram illustrates how screenplay data is transformed into statistical visualizations:

```mermaid
flowchart LR
    ScriptContent["Screenplay Content"]
    ParsedTokens["Parsed Tokens"]
    StatsQueries["Statistics Queries"]
    StatsData["Statistics Data"]
    Charts["Chart Visualizations"]
    
    ScriptContent -->|"parsing"| ParsedTokens
    ParsedTokens -->|"analysis"| StatsQueries
    StatsQueries -->|"calculation"| StatsData
    StatsData -->|"rendering"| Charts
    
    subgraph "Query Types"
        DaysNights["days_and_nights"]
        IntExt["int_and_ext"]
        SceneLength["scene_length"]
        Characters["characters"]
        Dialogue["dialogue_breakdown"]
        PageBalance["page_balance"]
        Tempo["tempo"]
        LocationsBreakdown["locationsBreakdown"]
    end
    
    StatsQueries --- Query_Types
```

Sources: [js/plugin/stats/view/stats-view-presenter.js:37-50](), [js/plugin/stats/model/queries.js:1-388]()

## Statistics Components

The Statistics system provides the following analytical components:

### Character Interaction Analysis ("Who talks with whom")

Visualizes which characters interact with each other in scenes, represented by a spider/force-directed graph where characters are nodes and interactions are links. The thickness of links indicates the frequency of interactions.

Sources: [js/plugin/stats/view/stats-view.js:95-97](), [js/plugin/stats/view/stats-view.js:158-160]()

### Script Pulse Analysis

Monitors the screenplay's pacing/tempo throughout the script. Short scenes and brief action/dialogue blocks increase the tempo, while longer elements decrease it.

Sources: [js/plugin/stats/view/stats-view.js:99-101](), [js/plugin/stats/view/stats-view.js:264-281](), [js/plugin/stats/model/queries.js:284-374]()

### Scene Length Analysis

Displays each scene's length as bars, with different colors representing day/night scenes or interior/exterior settings. Users can click on bars to navigate to the corresponding scene in the editor.

Sources: [js/plugin/stats/view/stats-view.js:103-105](), [js/plugin/stats/view/stats-view.js:162-197](), [js/plugin/stats/model/queries.js:59-89]()

### Locations Breakdown

Provides analysis of location usage throughout the screenplay, including a strip showing time spent in each location and a pie chart displaying distribution.

Sources: [js/plugin/stats/view/stats-view.js:107-109](), [js/plugin/stats/view/stats-view.js:283-288](), [js/plugin/stats/model/queries.js:164-196]()

### Page Balance

Shows the balance between action and dialogue times on each page of the screenplay.

Sources: [js/plugin/stats/view/stats-view.js:111-113](), [js/plugin/stats/view/stats-view.js:252-262](), [js/plugin/stats/model/queries.js:247-281]()

### Days and Nights Distribution

Visualizes the distribution of day, night, dawn, and dusk scenes in a pie chart.

Sources: [js/plugin/stats/view/stats-view.js:115-117](), [js/plugin/stats/view/stats-view.js:199-221](), [js/plugin/stats/model/queries.js:10-45]()

### Interior vs Exterior Distribution

Displays the distribution of interior (INT), exterior (EXT), and mixed (INT/EXT) scenes in a pie chart.

Sources: [js/plugin/stats/view/stats-view.js:119-121](), [js/plugin/stats/view/stats-view.js:230-250](), [js/plugin/stats/model/queries.js:47-57]()

## Technical Implementation

### Chart Components

The Statistics system utilizes several chart components to visualize data:

| Chart Type | Purpose | Source |
|------------|---------|--------|
| SpiderChart | Visualizes character interactions | [js/utils/charts/spider] |
| BarChart | Shows scene length distribution | [js/utils/charts/bar] |
| PieChart | Displays categorical distributions | [js/utils/charts/pie] |
| PageBalanceChart | Shows action vs dialogue balance | [js/utils/charts/page_balance] |
| LineChart | Visualizes script tempo over time | [js/utils/charts/line] |
| LocationsBreakdown | Shows location usage patterns | [js/utils/charts/locations_breakdown] |

Sources: [js/plugin/stats/view/stats-view.js:8-13](), [js/plugin/stats/view/stats-view.js:85-93]()

### Query System

The Statistics system uses a query-based approach to analyze screenplay data. The query system is defined in `queries.js` and contains specialized query functions for different analyses:

```mermaid
classDiagram
    class Queries {
        +days_and_nights
        +int_and_ext
        +scene_length
        +characters
        +locations
        +dialogue_breakdown
        +page_balance
        +tempo
        +locationsBreakdown
    }
    
    class QueryRunner {
        +run(tokens, config)
    }
    
    Queries --> QueryRunner : contains
    
    class StatsViewPresenter {
        -_scriptChanged()
    }
    
    StatsViewPresenter --> Queries : uses
```

Each query function analyzes the script tokens and returns a specific data structure that can be consumed by the corresponding chart component.

Sources: [js/plugin/stats/model/queries.js:1-388](), [js/plugin/stats/view/stats-view-presenter.js:37-50]()

### Presenter-View Communication

The Statistics system follows the MVP pattern, where:

1. The `StatsViewPresenter` processes the script data through queries
2. The processed data is passed to the view through the `data` property
3. The view renders the data using chart components

```mermaid
sequenceDiagram
    participant ScriptModel
    participant StatsViewPresenter
    participant Queries
    participant StatsView
    participant Charts
    
    ScriptModel->>StatsViewPresenter: script changed
    StatsViewPresenter->>Queries: run queries
    Queries-->>StatsViewPresenter: return statistics data
    StatsViewPresenter->>StatsView: set data property
    StatsView->>Charts: render with data
    Charts-->>StatsView: visual representation
```

Sources: [js/plugin/stats/view/stats-view-presenter.js:37-50](), [js/plugin/stats/view/stats-view.js:124-147]()

## Integration with Script Model

The Statistics system observes changes to the script model and recalculates statistics when the script content changes. It uses the `BaseSectionViewPresenter` as a base class, which provides hooks for script change events.

Sources: [js/theme/aw-bubble/presenter/base-section-view-presenter.js:1-75](), [js/plugin/stats/view/stats-view-presenter.js:31-50]()

## Interactive Features

The Statistics view provides several interactive features:

1. **Navigation to editor**: Users can click on specific elements (like scene bars) to navigate to the corresponding position in the screenplay editor
2. **Chart type switching**: Users can switch between different representation types (e.g., day/night vs. INT/EXT for scene length chart)
3. **Tooltips**: Hovering over chart elements displays additional information

Sources: [js/plugin/stats/view/stats-view.js:131-137](), [js/plugin/stats/view/stats-view.js:291-294](), [js/plugin/stats/view/stats-view-presenter.js:51-55]()

## Facts View

In addition to visual charts, the Statistics system includes a Facts View that presents textual statistics about the screenplay, including:

- Basic script information
- Character analysis (primary and secondary characters)
- Location information

Sources: [js/plugin/stats/view/facts-view-presenter.js:1-49]()

---

# Page: Preview

# Preview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- js/utils/helper.js

</details>



The Preview feature in afterwriting-labs provides screenplay writers with a real-time visual representation of how their screenplay will appear in PDF format. It allows users to see how formatting changes affect their document before exporting the final PDF file. This page describes the architecture, implementation, and usage of the Preview system.

For information about PDF generation itself, see [PDF Generation](#3.2). For the editor functionality that works alongside the Preview feature, see [Editor](#3.4).

## Overview

The Preview system is implemented as a core plugin in the application's plugin architecture. It creates a browser-based visualization of the screenplay by leveraging the same PDF generation pipeline used for exporting final documents, but renders the output directly in the user interface rather than creating a downloadable file.

```mermaid
graph TD
    subgraph "User Interface"
        editor["Editor"]
        preview["Preview Panel"]
        settings["Preview Settings"]
    end
    
    subgraph "Preview System"
        previewController["PreviewController"]
        previewView["PreviewView"]
        previewPresenter["PreviewPresenter"]
    end
    
    subgraph "PDF Generation"
        pdfController["PDFController"]
        pdfMaker["PDFMaker"]
        fountainParser["FountainParser"]
    end
    
    editor -- "content changes" --> previewController
    settings -- "configuration" --> previewController
    previewController -- "update request" --> pdfController
    pdfController -- "generates PDF data" --> pdfMaker
    pdfMaker -- "parses script" --> fountainParser
    pdfMaker -- "PDF rendering data" --> previewView
    previewPresenter -- "coordinates" --> previewView
    previewController -- "manages" --> previewPresenter
    previewView -- "displays" --> preview
```

Sources: System Architecture Overview diagrams

## Preview Architecture

The Preview feature follows the Model-View-Presenter (MVP) pattern like other plugins in the system. It consists of three main components:

1. **PreviewController**: Orchestrates the preview functionality, responding to user interactions and script changes
2. **PreviewPresenter**: Mediates between the model (PDF data) and the view
3. **PreviewView**: Renders the PDF preview in the browser

```mermaid
classDiagram
    class PreviewPlugin {
        +initialize()
        +afterInitialize()
    }
    
    class PreviewController {
        -scriptModel
        -pdfController
        -settings
        +initialize()
        +refreshPreview()
        +handleScriptChange()
    }
    
    class PreviewPresenter {
        -view
        -model
        +attachView(view)
        +updatePreview(pdfData)
    }
    
    class PreviewView {
        -previewElement
        +render(pdfData)
        +scrollTo(page)
        +zoom(level)
    }
    
    PreviewPlugin --> PreviewController : creates
    PreviewController --> PreviewPresenter : manages
    PreviewPresenter --> PreviewView : updates
    PreviewController --> "PDFController" : requests PDF data
```

Sources: System Architecture Overview diagrams, Plugin Architecture diagram

## Preview Data Flow

The data flow in the Preview system starts from the script content and settings, and ends with a visual representation of the formatted screenplay:

```mermaid
flowchart LR
    subgraph "Input"
        script["Fountain Script"]
        settings["PDF Settings"]
    end
    
    subgraph "Processing"
        parser["Fountain Parser"]
        liner["Fountain Liner"]
        pdfMaker["PDF Maker"]
    end
    
    subgraph "Output"
        previewRenderer["Preview Renderer"]
        display["Browser Display"]
    end
    
    script --> parser
    parser --> liner
    liner --> pdfMaker
    settings --> pdfMaker
    pdfMaker --> previewRenderer
    previewRenderer --> display
```

Sources: System Architecture Overview diagrams, PDF Generation Pipeline diagram

## User Interaction with Preview

The Preview feature provides several user interaction points:

1. **Auto-refresh**: Preview updates automatically when script content changes
2. **Manual refresh**: Users can force a preview update
3. **Navigation**: Users can navigate between pages of the preview
4. **Zoom**: Adjust the zoom level of the preview for better readability
5. **Settings**: Modify PDF settings to see how they affect the formatted output

```mermaid
sequenceDiagram
    participant User
    participant Editor
    participant PreviewController
    participant PDFController
    participant PreviewView
    
    User->>Editor: Edits script
    Editor->>PreviewController: Notifies of content change
    PreviewController->>PDFController: Requests PDF generation
    PDFController->>PreviewController: Returns PDF data
    PreviewController->>PreviewView: Updates preview
    PreviewView->>User: Displays formatted screenplay
    
    User->>PreviewView: Adjusts zoom/scrolls
    PreviewView->>User: Updates display
    
    User->>PreviewController: Changes PDF settings
    PreviewController->>PDFController: Requests new PDF with settings
    PDFController->>PreviewController: Returns updated PDF data
    PreviewController->>PreviewView: Updates preview
    PreviewView->>User: Displays reformatted screenplay
```

Sources: System Architecture Overview diagrams

## Integration with Other Components

The Preview system interacts with several other components of the application:

| Component | Interaction |
|-----------|-------------|
| Editor | Receives script content updates to refresh preview |
| PDF Controller | Requests PDF generation with current script and settings |
| Settings | Applies formatting and layout settings to the preview |
| Script Model | Accesses the current screenplay content |
| Theme System | Applies visual theming to the preview interface |

Sources: System Architecture Overview diagrams, Core System Architecture diagram

## Preview UI Components

The Preview interface consists of several UI components that enable users to interact with the preview:

```mermaid
graph TD
    subgraph "Preview Panel"
        previewDisplay["Preview Display"]
        toolbar["Preview Toolbar"]
        pageNav["Page Navigation"]
        zoomControls["Zoom Controls"]
        refreshButton["Refresh Button"]
    end
    
    subgraph "Settings Integration"
        pdfSettings["PDF Settings"]
        themeSettings["Theme Settings"]
    end
    
    toolbar --> refreshButton
    toolbar --> pageNav
    toolbar --> zoomControls
    
    previewDisplay --> "PDF Content"
    pdfSettings --> previewDisplay
    themeSettings --> previewDisplay
    
    refreshButton --> "Refresh Action"
    pageNav --> "Navigation Action"
    zoomControls --> "Zoom Action"
```

Sources: System Architecture Overview diagrams, User Interface diagram

## Implementation Details

The Preview system is implemented as part of the plugin architecture of afterwriting-labs. It leverages the PDF generation capabilities to create a visual representation of the screenplay in the browser.

Key implementation aspects include:

1. **PDF Rendering**: Uses PDF generation logic to create a visual representation
2. **DOM Manipulation**: Updates the browser display with the formatted screenplay
3. **Event Handling**: Responds to user interactions and script changes
4. **Optimization**: Efficiently updates only when necessary to maintain performance

Sources: System Architecture Overview diagrams, Plugin Architecture diagram

## Use Cases

The Preview feature supports several common use cases:

1. **Real-time formatting feedback**: Writers can see how their screenplay will look as they write
2. **Format verification**: Ensure proper screenplay formatting before sharing or submission
3. **Layout testing**: Test how different settings affect page breaks and layout
4. **Page count estimation**: See accurate page count for time estimation
5. **Visual review**: Identify formatting issues that might not be obvious in the editor

Sources: System Architecture Overview diagrams, PDF Generation Pipeline diagram

## Technical Limitations and Considerations

The Preview system has some technical considerations to be aware of:

1. **Browser compatibility**: Rendering may vary slightly between browsers
2. **Performance impact**: Complex or very long screenplays may affect rendering performance
3. **Synchronization**: There may be a slight delay between edits and preview updates
4. **Differences from final PDF**: There might be subtle differences between the preview and the exported PDF due to rendering differences

Sources: System Architecture Overview diagrams

## Future Enhancements

Potential improvements to the Preview system could include:

1. Enhanced navigation between editor and preview
2. Side-by-side editing and preview mode
3. Highlighting of the currently edited section in the preview
4. More detailed page statistics integrated into the preview
5. Print functionality directly from the preview

Sources: System Architecture Overview diagrams

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- css/layout.css
- css/reset.css
- css/widgets.css
- gfx/icons/up.svg

</details>



This document provides a comprehensive overview of the user interface system in AfterWriting Labs. It covers the UI architecture, layout structure, component hierarchy, theming capabilities, and responsive design features. For information about specific UI components used in plugins, see [Components and Widgets](#4.2).

## UI Architecture Overview

AfterWriting Labs implements a modular UI architecture organized around a central content area with a circular navigation menu. The UI is designed to be responsive and plugin-friendly, allowing different features to be accessed through a consistent interface.

```mermaid
graph TD
    subgraph "UI Hierarchy"
        app["App Container (.app)"]
        main["Main Container (.main)"]
        logo["Logo (.logo)"]
        menu["Menu (.menu)"]
        content["Content Area (.content)"]
        footer["Footer (.main-footer)"]
        
        app --> main
        main --> logo
        main --> menu
        main --> content
        main --> footer
        
        menu --> menuItems["Menu Items (.menu-item)"]
        
        content --> topBar["Top Bar (.top-bar)"]
        content --> pluginContents["Plugin Contents (.plugin-contents)"]
        
        topBar --> quickMenu["Quick Menu Items (.quick-menu-item)"]
        topBar --> contentActions["Content Actions (.content-action)"]
        
        pluginContents --> pluginContent["Plugin Content (.plugin-content)"]
    end
```

Sources: [css/layout.css:60-71](), [css/layout.css:72-91](), [css/layout.css:102-106](), [css/layout.css:160-170](), [css/layout.css:172-181](), [css/layout.css:184-188](), [css/layout.css:233-242]()

## Layout Structure

The UI layout is built using a structured CSS system that defines consistent positioning and styling across the application.

### Main Containers

- **App Container (`.app`)**: Root container for the entire application
- **Main Container (`.main`)**: Contains all visible UI elements
- **Content Area (`.content`)**: The main white area that displays plugin content
  - Has a default width of 800px but can be expanded to full width
  - Contains the top menu bar and plugin content

### Navigation Elements

- **Logo (`.logo`)**: The "afterwriting" logo displayed at the top
  - Uses a custom 'Day Roman' font
- **Menu (`.menu`)**: Contains circular menu items for main navigation
  - Menu items show text labels on hover
- **Top Bar (`.top-bar`)**: Contains quick menu items and content actions
  - **Quick Menu Items**: Small colored squares for quick navigation
  - **Content Actions**: Controls for expanding or closing the content area

### Plugin Content

- **Plugin Contents (`.plugin-contents`)**: Container for all plugin UI
- **Plugin Content (`.plugin-content`)**: Individual plugin UI containers

```mermaid
graph TD
    subgraph "Content Structure"
        content["Content Area (.content)"]
        topBar["Top Bar (.top-bar)"]
        plugins["Plugin Contents (.plugin-contents)"]
        
        content --> topBar
        content --> plugins
        
        topBar --> quickItems["Quick Menu Items"]
        topBar --> actions["Content Actions"]
        
        plugins --> editor["Editor Plugin UI"]
        plugins --> stats["Stats Plugin UI"]
        plugins --> preview["PDF Preview Plugin UI"]
        plugins --> io["IO Plugin UI"]
        plugins --> settings["Settings Plugin UI"]
    end
```

Sources: [css/layout.css:160-170](), [css/layout.css:172-181](), [css/layout.css:184-188](), [css/layout.css:189-213](), [css/layout.css:216-230]()

## Theme System

AfterWriting Labs implements a theme system with two main themes:

1. **Light Theme (Default)**: Light background with dark text
2. **Night Mode**: Dark background with light gray text

The theme implementation uses CSS classes to modify the appearance of UI elements:

```mermaid
graph TD
    subgraph "Theme System"
        themeToggle["Theme Toggle"]
        lightTheme["Light Theme (Default)"]
        nightMode["Night Mode (.night-mode)"]
        
        themeToggle -->|"Toggle"| lightTheme
        themeToggle -->|"Toggle"| nightMode
        
        lightTheme --> lightBg["White Background"]
        lightTheme --> darkText["Dark Text"]
        lightTheme --> lightControls["Light Form Controls"]
        
        nightMode --> darkBg["Black Background (.content)"]
        nightMode --> grayText["Gray Text (#7f7f7f)"]
        nightMode --> darkControls["Dark Form Controls"]
    end
```

Sources: [css/layout.css:335-342](), [css/widgets.css:256-267]()

## Responsive Design

The UI is designed to be responsive, with specialized styles for small screens (device width ≤ 800px):

```mermaid
graph TD
    subgraph "Responsive Design"
        viewport["Viewport Size"]
        desktop["Desktop Layout (>800px)"]
        mobile["Mobile Layout (≤800px)"]
        
        viewport -->|">800px"| desktop
        viewport -->|"≤800px"| mobile
        
        desktop --> desktopFeatures["- 800px content width
- Visible logo
- Full menu
- Standard typography"]
        
        mobile --> mobileFeatures["- Full width content
- Hidden logo
- Simplified menu
- Larger typography
- Hidden quick menu
- Simplified content actions"]
    end
```

Key responsive features:
- Content area expands to full width on small screens
- Logo is hidden on small screens
- Menu behavior is simplified on small screens
- Typography is scaled up for better readability
- Quick menu items are hidden
- Content action buttons are repositioned

Sources: [css/layout.css:245-316](), [css/widgets.css:176-190]()

## UI Components

The UI system includes various reusable components and styling conventions:

### Typography

- Defined font styles for headings, paragraphs, emphasis, and links
- Base font: Georgia, serif at 16px size with 1.5em line height
- Custom 'Day Roman' font for the logo and specific elements

### Interactive Elements

- **Menu Items**: Circular buttons with hover effects
- **Content Actions**: Small circular buttons for expanding/closing content
- **Quick Menu Items**: Small colored squares for navigation
- **Info Icons**: Clickable information icons that reveal additional details
- **Tooltips**: Small popup elements with contextual information

### Visual Indicators

- **Loading Animation**: Rotation animation for indicating background processes
- **Error Messages**: Styled error messages with red dashed borders
- **In-Progress State**: Reduced opacity for elements in a loading state

Sources: [css/widgets.css:1-49](), [css/layout.css:11-17](), [css/widgets.css:84-92](), [css/widgets.css:94-118](), [css/widgets.css:213-254]()

## Integration with Plugin System

The UI closely integrates with the plugin architecture, where each plugin provides its own UI components that are rendered within the main content area:

```mermaid
graph TD
    subgraph "UI-Plugin Integration"
        pluginSystem["Plugin System"]
        uiContainer["Plugin Contents Container"]
        
        pluginSystem --> editorPlugin["Editor Plugin"]
        pluginSystem --> statsPlugin["Stats Plugin"]
        pluginSystem --> previewPlugin["Preview Plugin"]
        pluginSystem --> ioPlugin["IO Plugin"]
        pluginSystem --> settingsPlugin["Settings Plugin"]
        
        editorPlugin --> uiContainer
        statsPlugin --> uiContainer
        previewPlugin --> uiContainer
        ioPlugin --> uiContainer
        settingsPlugin --> uiContainer
    end
```

When users navigate between plugins:
1. The UI system shows/hides the appropriate plugin content
2. Each plugin maintains its own state and UI elements
3. The content area adapts to the specific needs of each plugin

Sources: [css/layout.css:172-181]()

## CSS Architecture

The CSS is organized into three main files:

1. **reset.css**: Normalizes browser defaults for consistent rendering
2. **layout.css**: Defines the structure, positioning, and responsive behavior
3. **widgets.css**: Defines reusable UI components and typography

This separation allows for better maintainability and clearer organization of styling concerns.

Sources: [css/reset.css:1-32](), [css/layout.css:1-343](), [css/widgets.css:1-267]()

## CSS Implementation Details

### Scrollbar Styling

Custom scrollbar styling is implemented for WebKit-based browsers:
- 12px width
- Light gray track
- Dark gray thumb that darkens on hover

### Media Queries

Media queries are used to adjust the layout for different screen sizes:
```css
@media (max-device-width: 800px) {
    /* Mobile-specific styles */
}
```

### Animation

CSS animations are used for interactive elements and loading indicators:
- Defined using @keyframes rules
- Applied with vendor prefixes for cross-browser compatibility

Sources: [css/layout.css:318-333](), [css/layout.css:245-316](), [css/widgets.css:213-254]()

---

# Page: Layout and Styling

# Layout and Styling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- css/layout.css
- css/reset.css
- css/widgets.css
- gfx/icons/up.svg

</details>



This document explains the CSS layout and styling system used in afterwriting-labs. It covers the organization of CSS files, the main layout components, styling of UI elements, theme system, responsiveness, and custom elements. For information about UI components and widgets, see [Components and Widgets](#4.2).

## CSS Architecture Overview

The afterwriting-labs application uses a three-tier CSS architecture to organize its styling code:

```mermaid
flowchart TD
    subgraph "CSS Structure"
        reset["reset.css\n(Browser Normalization)"]
        layout["layout.css\n(Page Structure)"]
        widgets["widgets.css\n(UI Elements)"]
    end

    subgraph "HTML Document"
        html["HTML"]
    end
    
    reset --> html
    layout --> html
    widgets --> html
```

### CSS File Organization

1. **Reset CSS** - Normalizes browser defaults to ensure consistent rendering across different browsers
2. **Layout CSS** - Defines the overall structure, positioning, and arrangement of the application
3. **Widgets CSS** - Styles individual UI components and elements

Sources: [css/reset.css](), [css/layout.css](), [css/widgets.css]()

## Main Layout Components

The application layout is built around several key structural components:

```mermaid
flowchart TD
    subgraph "Main Layout Structure"
        app["app (.app)"]
        main["main (.main)"]
        content["content (.content)"]
        topBar["top-bar (.top-bar)"]
        pluginContents["plugin-contents (.plugin-contents)"]
        pluginContent["plugin-content (.plugin-content)"]
        mainFooter["main-footer (.main-footer)"]
    end

    app --> main
    main --> content
    main --> mainFooter
    content --> topBar
    content --> pluginContents
    pluginContents --> pluginContent
```

### App Container
The `.app` class serves as the main wrapper for the entire application, taking up 100% of width and height. It contains the main content area and footer.

```
.app {
    width: 100%;
    height: 100%;
}
```

### Content Area
The `.content` class defines the main white area that contains the top menu and plugin content. It has a default width of 800px but can be expanded to full width using the `.content--expanded` modifier class.

```
.content {
    background-color: #ffffff;
    width: 800px;
    position: fixed;
    padding: 0 10px 0 10px;
    top: 0;
}

.content--expanded {
    width: 100%;
}
```

### Plugin Content
The plugin system's content is organized using the `.plugin-contents` container which holds individual `.plugin-content` elements.

```
.plugin-contents {
    padding: 0 30px 0 30px;
    clear: both;
}

.plugin-content {
    overflow: auto;
}
```

Sources: [css/layout.css:60-181]()

## Navigation and Menu System

The application features two types of navigation menus:

1. **Main Menu** - A circular icon-based menu for primary navigation
2. **Quick Menu** - A top bar with smaller icons for quick access to features

```mermaid
flowchart TD
    subgraph "Navigation System"
        menu["menu (.menu)"]
        selector["selector (.selector)"]
        menuItem["menu-item (.menu-item)"]
        menuItemHover["menu-item--hover (.menu-item--hover)"]
        
        topBar["top-bar (.top-bar)"]
        quickMenuItem["quick-menu-item (.quick-menu-item)"]
        contentAction["content-action (.content-action)"]
    end
    
    menu --> selector
    selector --> menuItem
    menuItem --> menuItemHover
    
    topBar --> quickMenuItem
    topBar --> contentAction
```

### Main Menu
The main menu uses circular buttons with hover effects to provide an intuitive navigation experience:

```
.menu-item {
    position: fixed;
    cursor: pointer;
    float: left;
    margin: 10px;
    border-radius: 50%;
    border: 5px solid #eee;
    opacity: 0.8;
}

.menu-item--hover {
    opacity: 1.0;
    border: 5px solid #aaaaaa;
    background-color: rgba(238, 238, 238, 0.5);
    /* Transition properties */
}
```

### Quick Menu
The quick menu appears in the top bar and provides small, square buttons for frequently used actions:

```
.quick-menu-item {
    background-color: #333333;
    border-radius: 25%;
    padding: 5px;
    width: 15px;
    height: 15px;
    margin: 0 10px 0 0;
    float: left;
    opacity: 0.6;
    cursor: pointer;
    /* Transition properties */
}
```

Sources: [css/layout.css:102-230]()

## Typography and Base Elements

The application uses a consistent typography system with Georgia as the primary font family and a custom "Day Roman" font for special elements.

```mermaid
flowchart TD
    subgraph "Typography System"
        fontBase["Base Font\n(Georgia, serif)"]
        dayRoman["Custom Font\n(Day Roman)"]
        
        subgraph "Text Elements"
            headings["h1, h2"]
            paragraphs["p"]
            emphasis["em, strong"]
            links["a"]
        end
    end
    
    fontBase --> headings
    fontBase --> paragraphs
    fontBase --> emphasis
    fontBase --> links
    dayRoman --> logo
```

### Font Settings

```
body {
    font-family: Georgia, serif;
    font-size: 16px;
    line-height: 1.5em;
}

@font-face {
    font-family: 'Day Roman';
    src: url('../fonts/dayroman.ttf');
}
```

### Text Styling

```
h1 {
    font-size: 19px;
    font-weight: bold;
    margin: 20px 10px 10px 10px;
}

h2 {
    font-size: 16px;
    font-weight: bold;
    margin: 10px;
}

p {
    text-align: justify;
    margin: 10px;
}
```

Sources: [css/layout.css:11-17](), [css/layout.css:23-26](), [css/widgets.css:1-31]()

## Theme System

The application includes a night mode theme that changes the color scheme for better readability in dark environments.

```mermaid
flowchart TD
    subgraph "Theme System"
        regularMode["Default Light Theme"]
        nightMode["Night Mode"]
        
        subgraph "Themed Elements"
            contentBg["Content Background"]
            text["Text Color"]
            tables["Table Styling"]
            formElements["Form Elements"]
            svgElements["SVG Elements"]
        end
    end
    
    regularMode --> contentBg
    regularMode --> text
    regularMode --> tables
    regularMode --> formElements
    regularMode --> svgElements
    
    nightMode -.-> contentBg
    nightMode -.-> text
    nightMode -.-> tables
    nightMode -.-> formElements
    nightMode -.-> svgElements
```

### Night Mode Implementation

The night mode is implemented using the `.night-mode` class which is applied to elements that should change their appearance:

```
.night-mode .content {
    background-color: black;
}

.night-mode {
    color: #7f7f7f;
}

.night-mode th {
    background-color: #111111;
}

.night-mode input, .night-mode select {
    background-color: #111111;
    color: #7f7f7f;
}

.night-mode svg text {
    fill: #7f7f7f;
}
```

Sources: [css/layout.css:335-342](), [css/widgets.css:256-267]()

## Responsive Design

The application uses media queries to adapt the layout and styling for small screens (mobile devices).

```mermaid
flowchart TD
    subgraph "Responsive System"
        mediaQuery["@media (max-device-width: 800px)"]
        
        subgraph "Modified Elements"
            contentElem["Content Element"]
            logoElem["Logo Element"]
            menuItemElem["Menu Item Element"]
            topBarElem["Top Bar Element"]
            typographyElem["Typography"]
        end
    end
    
    mediaQuery --> contentElem
    mediaQuery --> logoElem
    mediaQuery --> menuItemElem
    mediaQuery --> topBarElem
    mediaQuery --> typographyElem
```

### Mobile Adaptations

On small screens (width ≤ 800px), the application applies the following changes:

1. **Content width** - Expands to 100% with simplified padding
2. **Logo** - Hidden to save vertical space
3. **Menu items** - Simplified hover effects
4. **Typography** - Larger font sizes for better readability
5. **Footer** - Increased opacity and z-index adjustments

```
@media (max-device-width: 800px) {
    .content {
        width: 100%;
        padding: 0px;
    }
    
    .logo {
        visibility: hidden;
    }
    
    h1 {
        font-size: 38px;
    }
    
    h2 {
        font-size: 32px;
    }
    
    body {
        font-size: 32px;
    }
}
```

Sources: [css/layout.css:244-316](), [css/widgets.css:176-190]()

## Custom UI Elements

The application includes a variety of custom UI elements and visual effects to enhance the user experience.

### Icons and SVG Elements

Icons are used throughout the application for navigation and actions. They have consistent styling and hover effects:

```
.icon {
    position: relative;
    top: 5px;
    width: 25px;
    height: 25px;
    margin: 0px 10px 0 0;
    opacity: 0.8;
}

a .icon:hover {
    opacity: 1.0;
}

.small-icon {
    width: 20px;
    height: 20px;
    margin-right: 2px;
}
```

### Animation Effects

The application includes CSS animations, such as a rotation effect:

```
@keyframes rotation1 {
    from {
        transform: rotate(360deg);
    }
    to {
        transform: rotate(0deg);
    }
}

.rotate {
    -moz-animation: rotation1 2s linear infinite;
    -o-animation: rotation1 2s linear infinite;
    -webkit-animation: rotation1 2s linear infinite;
    animation: rotation1 2s linear infinite
}
```

Sources: [css/widgets.css:126-143](), [css/widgets.css:213-254](), [gfx/icons/up.svg]()

## Scrollbar Styling

The application includes custom scrollbar styling for WebKit browsers (Chrome, Safari):

```
::-webkit-scrollbar {
    width: 12px;
}

::-webkit-scrollbar-track {
    background-color: rgba(127, 127, 127, 0.2);
    border: 0px;
}

::-webkit-scrollbar-thumb {
    background-color: #7f7f7f;
}

::-webkit-scrollbar-thumb:hover {
    background-color: #333333;
}
```

Sources: [css/layout.css:318-333]()

## Tables and Data Visualization

Tables are consistently styled for data presentation, with special handling for settings panels:

```
table {
    margin: 10px;
    border: 1px solid #999;
}

th {
    padding: 5px;
    border: 1px solid #999;
    background-color: #eee;
    font-weight: bold;
}

td {
    border: 1px solid #999;
    padding: 10px;
}

.settings-panel table {
    width: 100%;
}

.settings-panel table td {
    width: 50%;
    border: 0;
    padding-left: 15px;
    padding-right: 15px;
}
```

Sources: [css/widgets.css:33-52](), [css/widgets.css:196-210]()

## CSS Reset Implementation

The application uses Eric Meyer's Reset CSS to normalize browser defaults and ensure consistent rendering across different browsers:

```
/* Eric Meyer's Reset CSS v2.0 - http://cssreset.com */
html, body, div, span, ... {
    border: 0;
    vertical-align: baseline;
    margin: 0;
    padding: 0
}

article, aside, details, ... {
    display: block
}

body {
    line-height: 1
}

ol, ul {
    list-style: none
}

/* Additional reset rules */
```

The reset CSS is foundational, applied before the layout and widget CSS files to ensure a consistent baseline.

Sources: [css/reset.css]()

---

# Page: Components and Widgets

# Components and Widgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- css/jstree.css
- css/layout.css
- css/reset.css
- css/widgets.css
- gfx/icons/up.svg
- js/libs/jstree.min.js
- js/utils/tree.js

</details>



## Purpose and Scope

This document describes the reusable UI components and widgets used throughout the AfterWriting Labs application. It covers the visual and interactive UI elements that make up the application interface, their implementation, and how they relate to each other. For information about the overall layout structure and CSS organization, see [Layout and Styling](#4.1).

## UI Component Overview

AfterWriting Labs uses a set of custom UI components and third-party libraries to create a consistent user experience. The application's components can be categorized into basic UI elements, interactive components, and specialized widgets.

### Component Hierarchy

```mermaid
graph TD
    subgraph "Basic UI Elements"
        Typography["Typography Elements"]
        Tables["Tables"]
        Icons["Icons System"]
        BasicStyles["Basic Style Elements"]
    end

    subgraph "Interactive Components"
        Tooltip["Tooltip"]
        InfoIcon["Info Icon/Content"]
        ContentExpander["Content Expander"]
        Rotate["Rotate Animation"]
    end

    subgraph "Specialized Widgets"
        TreeView["Tree View (jstree)"]
        PDFViewer["PDF.js Viewer"]
        SettingsPanel["Settings Panel"]
        BackgroundClick["Background Click Handler"]
    end

    BasicStyles --> Tooltip
    BasicStyles --> InfoIcon
    Icons --> InfoIcon
    Icons --> TreeView
    BasicStyles --> ContentExpander
    BasicStyles --> Rotate
    BasicStyles --> TreeView
    BasicStyles --> PDFViewer
    BasicStyles --> SettingsPanel
```

Sources: [css/widgets.css](), [css/layout.css](), [js/utils/tree.js]()

## Basic UI Elements

### Typography

The system defines consistent typography styles for headings, paragraphs, links, and other text elements. The typography elements follow a hierarchical structure with standardized margins and sizing.

| Element | Description | CSS Class |
|---------|-------------|-----------|
| Heading 1 | Primary section heading | `h1` |
| Heading 2 | Secondary section heading | `h2` |
| Paragraph | Regular text content | `p` |
| Emphasis | Italicized text | `em` |
| Strong | Bold text | `strong` |
| Link | Hyperlink | `a` |
| Error | Error message | `p.error` |

Sources: [css/widgets.css:1-61]()

### Tables

Tables are styled with consistent borders and spacing. They include specialized styling for headers, rows, and cells.

```mermaid
graph TD
    Table["table"]
    TableHeader["th (Table Header)"]
    TableRow["tr (Table Row)"]
    TableCell["td (Table Cell)"]

    Table --> TableRow
    TableRow --> TableHeader
    TableRow --> TableCell
```

Sources: [css/widgets.css:33-48]()

### Icons

The application uses both SVG icons and icon fonts throughout the interface. Icons can be regular or small-sized and are often combined with other UI elements.

```mermaid
graph TD
    Icons["Icon System"]
    RegularIcon["Regular Icon (.icon)"]
    SmallIcon["Small Icon (.small-icon)"]
    SVGIcons["SVG Icons (.svg)"]
    TreeIcons["Tree Icons"]

    Icons --> RegularIcon
    Icons --> SmallIcon
    Icons --> SVGIcons
    Icons --> TreeIcons

    RegularIcon --> |"Properties"|IconProperties["Size: 25x25px\nOpacity: 0.8"]
    SmallIcon --> |"Properties"|SmallIconProperties["Size: 20x20px"]
```

Sources: [css/widgets.css:126-143](), [gfx/icons/up.svg](), [css/jstree.css:5-21]()

## Interactive Components

### Tooltips

Tooltips provide contextual information or help text when hovering over elements. They are rendered as small black boxes with white text.

```mermaid
graph LR
    TooltipElement["Tooltip Element (.tooltip)"]
    Position["Absolute Positioning"]
    Style["Dark Background, Light Text"]
    ZIndex["z-index: 100"]

    TooltipElement --> Position
    TooltipElement --> Style
    TooltipElement --> ZIndex
```

Sources: [css/widgets.css:83-92]()

### Info Icons and Content

The info icon component provides expandable help text. When clicked, it reveals additional explanatory content.

```mermaid
graph TD
    InfoIcon["Info Icon (.info-icon)"]
    InfoContent["Info Content (.info-content)"]
    Click["Click Event"]

    InfoIcon -->|"Triggers"| Click
    Click -->|"Toggles"| InfoContent
    InfoIcon -->|"Displays as"| IconDisplay["[?]"]
    InfoContent -->|"Styled as"| ContentStyle["Gray Italicized Text\nDotted Border"]
```

Sources: [css/widgets.css:94-118]()

### Content Expander

Content expanders allow sections of content to be shown or hidden dynamically, enabling better space management in the interface.

Sources: [css/widgets.css:94-100]()

### Rotate Animation

The application includes a rotation animation utility class that can be applied to elements (often icons) to indicate loading or processing.

```mermaid
graph TD
    RotateClass["Rotate Class (.rotate)"]
    KeyframesDefinition["@keyframes rotation1"]
    Animation["Animation Properties"]

    RotateClass -->|"Uses"| KeyframesDefinition
    RotateClass -->|"Applies"| Animation
    Animation -->|"Specifies"| Properties["Duration: 2s\nTiming: linear\nIteration: infinite"]
```

Sources: [css/widgets.css:213-254]()

## Specialized Widgets

### Tree View (JsTree)

The tree view component is built on the JsTree library and provides a hierarchical file/folder browser. It's used extensively in the file open/save dialogs.

```mermaid
graph TD
    subgraph "Tree Component Architecture"
        JsTree["JsTree Library"]
        TreeUtils["tree.js Utilities"]
        TreeCSS["JsTree CSS Styling"]
        
        CustomIcons["Custom Icons"]
        TreeTypes["Node Types (file/folder)"]
        TreeEvents["Tree Events"]
        
        JsTree -->|"Extended by"| TreeUtils
        JsTree -->|"Styled by"| TreeCSS
        TreeCSS -->|"Includes"| CustomIcons
        TreeUtils -->|"Defines"| TreeTypes
        TreeUtils -->|"Handles"| TreeEvents
    end
    
    subgraph "Tree Integration"
        ShowTree["show() Function"]
        JsTreeInit["JsTree Initialization"]
        NodeSelection["Node Selection"]
        TreeSearch["Tree Search"]
        
        ShowTree -->|"Calls"| JsTreeInit
        JsTreeInit -->|"Enables"| NodeSelection
        JsTreeInit -->|"Provides"| TreeSearch
    end
```

The tree component is highly customized with specific icons for files, folders, and shared files. The implementation in `tree.js` wraps the JsTree library with additional functionality like file browsing and selection.

Key features:
- File and folder display with custom icons
- Search functionality
- Node selection and navigation
- Parent/child relationship visualization

Sources: [js/utils/tree.js](), [css/jstree.css](), [js/libs/jstree.min.js]()

### Tree Component Integration

```mermaid
graph TD
    subgraph "Code Entity References"
        show["tree.show()"]
        jstree["$('#jstree')"]
        search_input["search_input"]
        select_and_scroll["select_and_scroll()"]
    end

    show -->|"Creates UI with"| jsprompt["$.prompt()"]
    show -->|"Configures"| jstree
    jstree -->|"Has plugins"| plugins[".jstree({plugins:...})"]
    plugins -->|"Includes"| types["types plugin"]
    plugins -->|"Includes"| search["search plugin"]
    
    show -->|"Can enable"| search_feature["Search Feature"]
    search_feature -->|"Adds"| search_input
    search_input -->|"Triggers"| search_function[".jstree(true).search()"]
    
    show -->|"Handles selection with"| select_and_scroll
```

The tree widget implementation provides a wrapper around the JsTree library to create file browser dialogs. It handles node selection, navigation, and search functionality through a unified API.

Sources: [js/utils/tree.js:20-127]()

### PDF.js Viewer

The application includes a PDF viewer widget built on PDF.js that displays the generated screenplay PDF files.

```mermaid
graph TD
    PDFJSViewer["PDF.js Viewer (.pdfjs-viewer)"]
    Styling["Styling (Background, Scrolling)"]
    Container["Container Element"]
    
    PDFJSViewer -->|"Has"| Styling
    PDFJSViewer -->|"Acts as"| Container
```

Sources: [css/widgets.css:169-173]()

### Settings Panel

The settings panel widget provides a consistent layout for configuring application options, organized in a two-column layout.

```mermaid
graph TD
    SettingsPanel["Settings Panel (.settings-panel)"]
    Table["Table Layout"]
    Label["Label Column (.label)"]
    Value["Value Column"]
    
    SettingsPanel -->|"Contains"| Table
    Table -->|"Has"| Label
    Table -->|"Has"| Value
```

Sources: [css/widgets.css:196-209]()

## CSS Class to Visual Component Mapping

The following diagram illustrates how CSS classes in the codebase map to visual components in the user interface:

```mermaid
graph TD
    subgraph "CSS Classes"
        tooltip[".tooltip"]
        info_icon[".info-icon"]
        info_content[".info-content"]
        icon[".icon"]
        small_icon[".small-icon"]
        rotate[".rotate"]
        pdfjs_viewer[".pdfjs-viewer"]
        settings_panel[".settings-panel"]
        jstree_classes[".jstree-*"]
    end
    
    subgraph "Visual Components"
        tooltip_component["Hovering Help Box"]
        help_icon["[?] Help Icon"]
        help_text["Explanatory Text"]
        ui_icon["25x25px Interface Icon"]
        small_ui_icon["20x20px Interface Icon"]
        spinner["Rotating Loading Indicator"]
        pdf_view["PDF Document Viewer"]
        config_panel["Configuration Form"]
        tree_view["Hierarchical File Browser"]
    end
    
    tooltip -->|"Renders as"| tooltip_component
    info_icon -->|"Renders as"| help_icon
    info_content -->|"Renders as"| help_text
    icon -->|"Renders as"| ui_icon
    small_icon -->|"Renders as"| small_ui_icon
    rotate -->|"Enables"| spinner
    pdfjs_viewer -->|"Creates"| pdf_view
    settings_panel -->|"Creates"| config_panel
    jstree_classes -->|"Style"| tree_view
```

Sources: [css/widgets.css](), [css/jstree.css](), [css/layout.css]()

## Night Mode Adaptations

The application includes night mode support for all UI components. When the night mode class is applied to the container, child components adapt their color schemes.

```mermaid
graph TD
    NightMode[".night-mode"]
    Content[".content"]
    Tables["tables (th)"]
    Inputs["inputs & selects"]
    SVGText["svg text elements"]
    
    NightMode -->|"Changes background of"| Content
    NightMode -->|"Changes background of"| Tables
    NightMode -->|"Changes colors of"| Inputs
    NightMode -->|"Changes fill of"| SVGText
```

Sources: [css/widgets.css:256-267](), [css/layout.css:335-343]()

## Responsive Adaptations

The components include responsive design adaptations for small screens. These modifications ensure that the UI remains usable on mobile devices.

| Component | Small Screen Adaptation |
|-----------|-------------------------|
| Headings | Increased font size |
| Body text | Increased font size |
| Content actions | Modified positioning |
| Quick menu | Hidden |
| Margins/padding | Reduced |

Sources: [css/widgets.css:176-189](), [css/layout.css:244-316]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .travis.yml
- Gruntfile.js
- dev.html
- docs/adr/003-release-process.md
- docs/process.md
- js/main.js
- tools/changelog.js
- tools/release.sh
- tools/version.sh

</details>



This page provides a comprehensive guide for developers who want to contribute to or modify the afterwriting-labs project. It covers the development environment setup, build system, testing framework, continuous integration, and the release process. For information about the core architecture of the application, see [Core Architecture](#2).

## Development Environment Setup

To set up the development environment for afterwriting-labs:

1. Clone the repository: `git clone https://github.com/ifrost/afterwriting-labs.git`
2. Install dependencies: `npm install`
3. Start the development server: `npm start`

The development environment uses RequireJS for module loading. The main configuration is in [js/main.js](), which defines paths to libraries and other resources.

The development version of the application can be accessed through `dev.html`, which loads the application in development mode with non-minified files:

```mermaid
graph TD
    subgraph "Development Entry Point"
        DEV["dev.html"]
    end
    
    subgraph "Configuration"
        MAIN["main.js"]
        BOOTSTRAP["bootstrap/dev.js"]
    end
    
    subgraph "Resources"
        CSS["CSS Files"]
        LIBS["Libraries"]
    end
    
    DEV --> MAIN
    DEV --> BOOTSTRAP
    DEV --> CSS
    DEV --> LIBS
    MAIN --> LIBS
```

Sources: [dev.html](), [js/main.js]()

## Build System

The build system for afterwriting-labs is built on Grunt, a JavaScript task runner. It automates common tasks like minification, compilation, unit testing, and linting.

### Grunt Tasks

The main Grunt tasks defined in Gruntfile.js include:

| Task | Description |
|------|-------------|
| `build` | Builds the production version of the application |
| `utest` | Runs unit tests |
| `itest` | Runs integration tests |
| `atest` | Runs acceptance tests |
| `test` | Runs all tests (unit, integration, acceptance) |
| `coverage` | Generates code coverage reports |
| `doc` | Generates JSDoc documentation |

### Build Process

The build process for the application follows these steps:

```mermaid
graph TD
    subgraph "Preparation"
        CLEAN["clean:prebuild"]
    end
    
    subgraph "Compilation"
        HANDLEBARS["handlebars:compile"]
        REPLACE["replace"]
        BOOTSTRAP["concat:bootstrap"]
        REQUIREJS["requirejs"]
    end
    
    subgraph "Optimization"
        UGLIFY["shell:uglify"]
        CODEMIRROR["concat:codemirror"]
        CSSMIN["cssmin"]
    end
    
    subgraph "Packaging"
        COPY["copy"]
        COMPRESS["compress"]
        DOC["doc"]
    end
    
    CLEAN --> HANDLEBARS
    HANDLEBARS --> REPLACE
    REPLACE --> BOOTSTRAP
    BOOTSTRAP --> REQUIREJS
    REQUIREJS --> UGLIFY
    UGLIFY --> CODEMIRROR
    CODEMIRROR --> CSSMIN
    CSSMIN --> COPY
    COPY --> COMPRESS
    COMPRESS --> DOC
    DOC --> CLEANUP["clean:bootstrap"]
```

Sources: [Gruntfile.js:347-350]()

## Testing Framework

The project has a comprehensive testing framework that includes unit, integration, and acceptance tests. Tests are run using Mocha and are configured in Gruntfile.js.

### Test Types

```mermaid
graph TD
    subgraph "Test Hierarchy"
        TEST["test"]
        UNIT["utest - Unit Tests"]
        INTEGRATION["itest - Integration Tests"]
        ACCEPTANCE["atest - Acceptance Tests"]
        COVERAGE["coverage - Coverage Analysis"]
    end
    
    subgraph "Test Configuration"
        TEMPLATE_TEST["template:test"]
        TEMPLATE_INTEGRATION["template:integration"]
        TEMPLATE_ACCEPTANCE["template:acceptance"]
        TEMPLATE_COVERAGE["template:coverage"]
        HANDLEBARS["handlebars:test"]
    end
    
    subgraph "Test Execution"
        SHELL_UNIT["shell:unit"]
        SHELL_INTEGRATION["shell:integration"]
        SHELL_ACCEPTANCE["shell:acceptance"]
        SHELL_COVERAGE["shell:coverage"]
    end
    
    TEST --> UNIT
    TEST --> INTEGRATION
    TEST --> ACCEPTANCE
    
    UNIT --> TEMPLATE_TEST
    UNIT --> HANDLEBARS
    UNIT --> SHELL_UNIT
    
    INTEGRATION --> TEMPLATE_INTEGRATION
    INTEGRATION --> HANDLEBARS
    INTEGRATION --> SHELL_INTEGRATION
    
    ACCEPTANCE --> TEMPLATE_ACCEPTANCE
    ACCEPTANCE --> HANDLEBARS
    ACCEPTANCE --> SHELL_ACCEPTANCE
    
    COVERAGE --> TEMPLATE_COVERAGE
    COVERAGE --> SHELL_COVERAGE
```

Sources: [Gruntfile.js:336-346]()

### Running Tests

- **Unit Tests**: `grunt utest` or `grunt utest:debug` for debugging
- **Integration Tests**: `grunt itest` or `grunt itest:debug` for debugging
- **Acceptance Tests**: `grunt atest` or `grunt atest:debug` for debugging
- **All Tests**: `grunt test`
- **Code Coverage**: `grunt coverage`

The tests are executed using a Node.js test runner that loads the test specifications in a browser environment.

Sources: [Gruntfile.js:275-308]()

## CI/CD Pipeline

The project uses Travis CI for continuous integration and deployment. The configuration is defined in [.travis.yml]().

### CI/CD Workflow

```mermaid
graph TD
    subgraph "Trigger"
        PUSH["Git Push"]
        PR["Pull Request"]
    end
    
    subgraph "CI Process"
        CHECKOUT["Git Checkout"]
        TEST["Run Tests"]
        DEPLOY_CHECK["Check Deployment Flags"]
    end
    
    subgraph "Deployment Targets"
        NPM["NPM Package"]
        PAGES["GitHub Pages"]
    end
    
    PUSH --> CHECKOUT
    PR --> CHECKOUT
    CHECKOUT --> TEST
    TEST --> DEPLOY_CHECK
    
    DEPLOY_CHECK -- "[patch]/[minor]/[major] flag" --> NPM
    DEPLOY_CHECK -- "[gh-pages] flag" --> PAGES
```

Sources: [.travis.yml](), [tools/release.sh]()

### Deployment Configuration

Travis CI is configured to deploy the application to:

1. **NPM**: When merging to the master branch with a version flag in the commit message
2. **GitHub Pages**: When merging to the master branch with a `[gh-pages]` flag in the commit message

The deployment process is managed by the [tools/release.sh]() script, which checks the commit message for specific flags and performs the corresponding release actions.

Sources: [.travis.yml:9-30]()

## Release Process

The project follows semantic versioning for releases and has a structured process for managing versions and publishing.

### Versioning

Releases are triggered by adding specific flags to commit messages when merging pull requests:

- `[patch]`: Increment patch version (e.g., 1.1.1 → 1.1.2)
- `[minor]`: Increment minor version (e.g., 1.1.1 → 1.2.0)
- `[major]`: Increment major version (e.g., 1.1.1 → 2.0.0)
- `[gh-pages]`: Deploy to GitHub Pages

Version updates are handled by npm's versioning system, with the version number stored in `package.json`.

```mermaid
graph TD
    subgraph "Versioning Process"
        COMMIT["Commit with Version Flag"]
        CHECK["Check Version Flag"]
        VERSION["Update Version (npm version)"]
        TAG["Create Git Tag"]
        PUSH["Push to GitHub"]
    end
    
    subgraph "Deployment"
        NPM["Publish to NPM"]
        PAGES["Deploy to GitHub Pages"]
    end
    
    COMMIT --> CHECK
    CHECK -- "[patch]/[minor]/[major]" --> VERSION
    VERSION --> TAG
    TAG --> PUSH
    PUSH --> NPM
    
    CHECK -- "[gh-pages]" --> PAGES
```

Sources: [docs/process.md](), [tools/release.sh]()

### Changelog Generation

The project includes a script for generating changelogs, which extracts commit messages between releases:

```bash
node tools/changelog.js <repository-url>
```

This creates a `changelog.txt` file with a list of all commits since the last tag, which can be used to update the release page on GitHub.

Sources: [tools/changelog.js]()

### Hotfix Process

For applying hotfixes to older versions:

1. Create a `hotfix/X.Y` branch (where X.Y is the major.minor version)
2. Apply the fix either directly or through a feature branch and pull request
3. Add the `[patch]` flag to the commit message when merging to the hotfix branch

This allows releasing bugfixes for older versions without affecting the current development version.

Sources: [docs/process.md:29-38]()

## Documentation

The project uses JSDoc for code documentation. Generate the documentation with:

```bash
grunt doc
```

This will create documentation based on the JSDoc comments in the code using the docdash template.

Sources: [Gruntfile.js:303-305](), [Gruntfile.js:347]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Gruntfile.js
- dev.html
- js/main.js

</details>



## Purpose and Scope

This document explains the build system used in afterwriting-labs, which is primarily based on Grunt. It covers the build process, available tasks, configuration, and how to use the build system for development, testing, and deployment. For information about the testing infrastructure specifically, see [Testing](#5.2).

## Overview

The afterwriting-labs project uses Grunt as its task runner to automate various aspects of the development workflow. The build system handles tasks such as compiling templates, bundling JavaScript files, minifying assets, running tests, and deploying the application.

```mermaid
flowchart TD
    subgraph "Build System Components"
        Grunt["Grunt Task Runner"]
        Tasks["Grunt Tasks"]
        Config["Build Configuration"]
    end
    
    subgraph "Source Files"
        JS["JavaScript Files"]
        CSS["CSS Files"]
        Templates["Handlebars Templates"]
        Fonts["Font Files"]
    end
    
    subgraph "Build Process"
        Clean["Clean Previous Builds"]
        Compile["Compile Templates"]
        Bundle["Bundle JS with RequireJS"]
        Minify["Minify JS/CSS"]
        Copy["Copy Assets"]
        Package["Create ZIP Package"]
    end
    
    subgraph "Output"
        BundleDir["bundle/ Directory"]
        AfterwritingJS["afterwriting.js"]
        AfterwritingCSS["afterwriting.css"]
        AfterwritingZIP["afterwriting.zip"]
    end
    
    Grunt --> Tasks
    Grunt --> Config
    Tasks --> Clean
    Clean --> Compile
    Compile --> Bundle
    Bundle --> Minify
    Minify --> Copy
    Copy --> Package
    
    JS --> Bundle
    CSS --> Minify
    Templates --> Compile
    Fonts --> Copy
    
    Bundle --> AfterwritingJS
    Minify --> AfterwritingCSS
    Package --> AfterwritingZIP
    AfterwritingJS --> BundleDir
    AfterwritingCSS --> BundleDir
```

Sources: [Gruntfile.js:27-320](), [Gruntfile.js:349]()

## Key Components

### Grunt Configuration

The build system is configured in the Gruntfile.js file, which defines all available tasks and their configurations. The file is structured as follows:

1. Test specification generation (for unit, integration, and acceptance tests)
2. Grunt task configuration
3. Loading of Grunt plugins
4. Definition of custom tasks

Sources: [Gruntfile.js:1-351]()

### RequireJS Configuration

The project uses RequireJS for module loading, which is critical to the build process. The main configuration is defined in `js/main.js` and is used during both development and the build process.

```mermaid
flowchart TD
    subgraph "RequireJS Configuration"
        MainJS["main.js"]
        Config["require.config()"]
        Paths["Module Paths"]
        Shims["Shim Configurations"]
    end
    
    subgraph "Module Types"
        CoreModules["Core Application Modules"]
        LibModules["Third-party Libraries"]
        Templates["Handlebars Templates"]
        TestModules["Test Modules"]
    end
    
    subgraph "Build Process Integration"
        Bootstrap["Bootstrap Process"]
        RequireJSTask["requirejs Task"]
        Bundle["Final Bundle"]
    end
    
    MainJS --> Config
    Config --> Paths
    Config --> Shims
    
    Paths --> CoreModules
    Paths --> LibModules
    Paths --> Templates
    Paths --> TestModules
    
    Config --> Bootstrap
    Bootstrap --> RequireJSTask
    RequireJSTask --> Bundle
```

Sources: [js/main.js:1-62](), [Gruntfile.js:47-65]()

## Core Build Tasks

### Build Task

The main build task combines several subtasks to create a complete build of the application:

```
grunt build
```

This task:

1. Cleans previous build files
2. Compiles Handlebars templates
3. Updates version information
4. Concatenates bootstrap files
5. Runs the RequireJS optimizer
6. Minifies JavaScript with UglifyJS
7. Concatenates CodeMirror
8. Minifies CSS
9. Copies assets (fonts, HTML, PDF.js)
10. Creates a ZIP archive
11. Generates documentation
12. Cleans up temporary files

Sources: [Gruntfile.js:349]()

### Individual Task Breakdown

| Task | Description | Configuration |
|------|-------------|--------------|
| `clean` | Removes previous build files | [Gruntfile.js:83-89]() |
| `handlebars` | Compiles Handlebars templates | [Gruntfile.js:29-46]() |
| `requirejs` | Optimizes and bundles JavaScript files | [Gruntfile.js:47-65]() |
| `concat` | Concatenates JavaScript files | [Gruntfile.js:66-82]() |
| `cssmin` | Minifies CSS files | [Gruntfile.js:90-96]() |
| `copy` | Copies static assets to bundle directory | [Gruntfile.js:97-121]() |
| `compress` | Creates a ZIP archive of the build | [Gruntfile.js:185-208]() |
| `replace` | Updates version and timestamp information | [Gruntfile.js:209-226]() |
| `shell:uglify` | Minifies JavaScript with UglifyJS | [Gruntfile.js:306-308]() |
| `shell:jsdoc` | Generates documentation | [Gruntfile.js:303-305]() |

Sources: [Gruntfile.js:83-308]()

## Testing Tasks

The build system includes several tasks for running different types of tests:

| Task | Description | Command |
|------|-------------|---------|
| `utest` | Runs unit tests | `grunt utest` |
| `utest:debug` | Runs unit tests in debug mode | `grunt utest:debug` |
| `itest` | Runs integration tests | `grunt itest` |
| `itest:debug` | Runs integration tests in debug mode | `grunt itest:debug` |
| `atest` | Runs acceptance tests | `grunt atest` |
| `atest:debug` | Runs acceptance tests in debug mode | `grunt atest:debug` |
| `test` | Runs all tests | `grunt test` |
| `coverage` | Generates test coverage report | `grunt coverage` |

Sources: [Gruntfile.js:336-346]()

## Development Environment

For development, the project includes a development HTML file (`dev.html`) that loads the unminified source files directly. This allows for easier debugging and faster development cycles.

```mermaid
flowchart LR
    subgraph "Development Environment"
        DevHTML["dev.html"]
        MainJS["main.js"]
        BootstrapDev["bootstrap/dev.js"]
    end
    
    subgraph "Source Files"
        JS["JavaScript Files"]
        CSS["CSS Files"]
        Libs["Third-party Libraries"]
    end
    
    subgraph "Runtime"
        RequireJS["RequireJS"]
        ModuleLoader["Module Loading"]
        Application["Application"]
    end
    
    DevHTML --> MainJS
    DevHTML --> BootstrapDev
    DevHTML --> RequireJS
    
    MainJS --> ModuleLoader
    BootstrapDev --> ModuleLoader
    
    ModuleLoader --> JS
    ModuleLoader --> Libs
    
    CSS --> DevHTML
    
    JS --> Application
    Libs --> Application
```

Sources: [dev.html:1-29](), [js/main.js:1-62]()

## Deployment Tasks

The build system includes tasks for deploying the application to GitHub Pages and managing Git repositories:

| Task | Description | Configuration |
|------|-------------|--------------|
| `gitcheckout` | Checks out specific Git branches | [Gruntfile.js:122-139]() |
| `gitmerge` | Merges branches | [Gruntfile.js:140-146]() |
| `gitpush` | Pushes to Git repositories | [Gruntfile.js:147-163]() |
| `gitadd` | Adds files to Git | [Gruntfile.js:164-170]() |
| `gitcommit` | Commits changes to Git | [Gruntfile.js:171-177]() |
| `gittag` | Creates Git tags | [Gruntfile.js:178-184]() |

Sources: [Gruntfile.js:122-184]()

## How to Use the Build System

### Prerequisites

Before using the build system, ensure you have Node.js and npm installed, then install the required dependencies:

```
npm install
```

### Common Tasks

Here are some common tasks you might want to run:

1. **Full Build**: Generate a complete build of the application
   ```
   grunt build
   ```

2. **Run All Tests**: Execute all unit, integration, and acceptance tests
   ```
   grunt test
   ```

3. **Generate Documentation**: Create API documentation
   ```
   grunt doc
   ```

4. **Development Mode**: For development, you can use the dev.html file directly in your browser
   ```
   # Start a local server, e.g.:
   npx http-server
   # Then open dev.html in your browser
   ```

Sources: [Gruntfile.js:336-349]()

## Build Output Structure

When the build process completes, it creates the following structure:

- `bundle/`: Directory containing all built files
  - `js/`: JavaScript files
    - `afterwriting.js`: Main bundled and minified JS file
    - `pdfjs/`: PDF.js files for PDF rendering
    - `fonts/`: Font definition files
  - `css/`: CSS files
    - `afterwriting.css`: Combined and minified CSS file
  - `fonts/`: Font files
- `afterwriting.zip`: ZIP archive containing the build
- Documentation files (generated by JSDoc)

Sources: [Gruntfile.js:97-121](), [Gruntfile.js:185-208]()

## Customizing the Build System

To customize the build process, you can modify the Gruntfile.js file. Here are some common customizations:

1. **Adding New Libraries**: Update the RequireJS configuration in `js/main.js` to include new libraries
2. **Modifying the Build Output**: Adjust the `copy`, `concat`, or `compress` task configurations
3. **Changing Version Formats**: Modify the `replace` task configuration for version information

Sources: [js/main.js:1-62](), [Gruntfile.js:209-226]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- test/acceptance/helper/assert.js
- test/acceptance/helper/browser.js
- test/acceptance/helper/dom.js
- test/acceptance/helper/server/fake-dropbox.js
- test/acceptance/helper/user.js
- test/acceptance/spec/editor.js
- test/acceptance/tests.js
- test/coverage.html
- test/integration-runner.html
- test/runner.html
- test/template/integration.test.template
- test/template/runner.template
- tools/test-runner.js

</details>



This wiki page documents the testing infrastructure in afterwriting-labs. It explains the test types (unit, integration, acceptance), test helpers, test runners, and how to execute tests. For information about continuous integration, see [CI/CD Pipeline](#5.3). For detailed information about specific test types, see [Unit Testing](#5.2.1), [Integration Testing](#5.2.2), and [Acceptance Testing](#5.2.3).

## Testing Architecture

The testing architecture in afterwriting-labs uses a three-layered approach that covers different aspects of the application.

### Test Types Diagram

```mermaid
graph TD
    subgraph "Test Types"
        UnitTests["Unit Tests"]
        IntegrationTests["Integration Tests"]
        AcceptanceTests["Acceptance Tests"]
    end
    
    subgraph "Application"
        AppCode["afterwriting-labs Codebase"]
    end
    
    UnitTests --> AppCode
    IntegrationTests --> AppCode
    AcceptanceTests --> AppCode
```

Sources: [test/runner.html](), [test/integration-runner.html](), [test/acceptance/tests.js]()

The project uses the following testing technologies:
- `Mocha` - Test framework
- `Chai` - Assertion library
- `Sinon` - Mocking and stubbing
- `RequireJS` - Module loading
- `Puppeteer` - Headless browser testing for automated test runs

Each type of test serves a specific purpose:
- **Unit tests**: Test individual components in isolation
- **Integration tests**: Test interactions between components
- **Acceptance tests**: Test end-to-end functionality from a user perspective

## Acceptance Testing Environment

Acceptance tests in afterwriting-labs are organized around a test environment (`env`) that provides helpers for simulating user actions, making assertions, and mocking external services.

### Environment Structure Diagram

```mermaid
graph TD
    subgraph "Acceptance Test Environment"
        Env["Env.create()"]
        User["env.user"]
        Assert["env.assert"]
        Browser["env.browser"]
        Servers["Fake Servers"]
        
        Env --> User
        Env --> Assert
        Env --> Browser
        Env --> Servers
        
        subgraph "User Helpers"
            User --> UserEditor["env.user.editor"]
            User --> UserOpen["env.user.open"]
            User --> UserSave["env.user.save"]
            User --> UserTheme["env.user.theme"]
            User --> UserPopup["env.user.popup"]
            User --> UserSettings["env.user.settings"]
            User --> UserStats["env.user.stats"]
            User --> UserPreview["env.user.preview"]
            User --> UserFacts["env.user.facts"]
            User --> UserInfo["env.user.info"]
        end
        
        subgraph "Assertion Helpers"
            Assert --> AssertEditor["env.assert.editor"]
            Assert --> AssertIO["env.assert.io"]
            Assert --> AssertPopup["env.assert.popup"]
            Assert --> AssertDropbox["env.assert.dropbox"]
            Assert --> AssertGDrive["env.assert.googleDrive"]
            Assert --> AssertMonitor["env.assert.monitor"]
            Assert --> AssertFacts["env.assert.facts"]
            Assert --> AssertStats["env.assert.stats"]
            Assert --> AssertPreview["env.assert.preview"]
            Assert --> AssertTheme["env.assert.theme"]
        end
        
        subgraph "External Service Mocks"
            Servers --> FakeDropbox["env.dropbox"]
            Servers --> FakeGDrive["env.google_drive"]
        end
    end
```

Sources: [test/acceptance/helper/user.js](), [test/acceptance/helper/assert.js](), [test/acceptance/helper/browser.js](), [test/acceptance/helper/server/fake-dropbox.js](), [test/acceptance/helper/dom.js]()

## Test Structure

Acceptance tests follow a Behavior-Driven Development (BDD) style with Given-When-Then steps for clarity.

### BDD Test Structure Diagram

```mermaid
graph TD
    subgraph "Test Structure"
        describe["describe('Feature')"]
        beforeEach["beforeEach(env = Env.create())"]
        afterEach["afterEach(env.destroy())"]
        it["it('WHEN... THEN...')"]
        given["// GIVEN (Setup)"]
        when["// WHEN (Action)"]
        then["// THEN (Assertion)"]
        
        describe --> beforeEach
        beforeEach --> afterEach
        afterEach --> it
        it --> given
        given --> when
        when --> then
    end
```

Sources: [test/acceptance/spec/editor.js:5-27]()

Example test structure:

```
describe('Editor', function() {
    var env;

    beforeEach(function() {
        env = Env.create();
    });

    afterEach(function() {
        env.destroy();
    });

    it('WHEN save fountain locally is clicked THEN save fountain dialog is displayed', function() {
        // GIVEN
        env.user.open.open_sample('brick_and_steel');
        env.user.theme.open_plugin('editor');

        // WHEN
        env.user.save.save_fountain_locally('editor');

        // THEN
        env.assert.popup.dialog_message_is('Select file name:');
    });
});
```

This pattern ensures:
1. Each test starts with a clean environment
2. Test steps are clearly defined
3. The environment is properly cleaned up after each test

## DOM Helpers

DOM helpers provide an abstraction layer for interacting with the application's UI elements. This makes tests more readable and maintainable.

### DOM Helper Structure Diagram

```mermaid
graph TD
    subgraph "DOM Interaction"
        DomHelper["DomHelper"]
        User["User Actions"]
        Assert["Assertions"]
        
        User --> DomHelper
        DomHelper --> Assert
        
        subgraph "DOM Helper Components"
            DomHelper --> EditorDom["EditorDomHelper"]
            DomHelper --> OpenDom["OpenDomHelper"]
            DomHelper --> SaveDom["SaveDomHelper"]
            DomHelper --> PopupDom["PopupDomHelper"]
            DomHelper --> ThemeDom["ThemeDomHelper"]
            DomHelper --> StatsDom["StatsDomHelper"]
            DomHelper --> FactsDom["FactsDomHelper"]
            DomHelper --> InfoDom["InfoDomHelper"]
            DomHelper --> PreviewDom["PreviewDomHelper"]
            DomHelper --> SettingsDom["SettingsDomHelper"]
        end
    end
```

Sources: [test/acceptance/helper/dom.js:1-65]()

The `DomHelper` class and its components translate DOM elements into meaningful UI descriptions, making tests more readable. For example, instead of selecting a DOM element directly with jQuery, tests can use semantic methods like `env.dom.editor.auto_save_button()`.

## External Service Mocking

To avoid real external dependencies and ensure consistent test behavior, the testing infrastructure includes mocks for external services like Dropbox and Google Drive.

### Fake Server Structure Diagram

```mermaid
graph TD
    subgraph "External Service Mocking"
        FakeServer["FakeServer"]
        FakeDropbox["DropboxApi"]
        
        FakeServer --> FakeDropbox
        
        subgraph "DropboxApi Methods"
            FakeDropbox --> Enable["enable()"]
            FakeDropbox --> Disable["disable()"]
            FakeDropbox --> Setup["setup()"]
            FakeDropbox --> Restore["restore()"]
            FakeDropbox --> HasFile["has_file()"]
            FakeDropbox --> AuthDropbox["auth_dropbox()"]
            FakeDropbox --> ContentChange["content_change()"]
        end
        
        subgraph "Dropbox API Endpoints"
            FakeDropbox --> ListFolder["list_folder"]
            FakeDropbox --> Download["download"]
            FakeDropbox --> SaveContent["save_content"]
        end
    end
```

Sources: [test/acceptance/helper/server/fake-dropbox.js:1-131]()

The `FakeDropbox` class mocks the Dropbox API to:
- Simulate file listings
- Handle file downloads and uploads
- Track API calls for assertions
- Simulate authentication flows
- Create test scenarios like file content changes

## Browser Simulation

The `BrowserHelper` class provides methods to simulate browser behavior for testing.

### Browser Helper Diagram

```mermaid
graph TD
    BrowserHelper["BrowserHelper"]
    
    subgraph "Browser Helper Methods"
        BrowserHelper --> Setup["setup()"]
        BrowserHelper --> HasLocalFile["has_local_file()"]
        BrowserHelper --> OpenLocalFile["open_local_file()"]
        BrowserHelper --> ReadFiles["read_files()"]
        BrowserHelper --> Wait["wait()"]
        BrowserHelper --> Tick["tick()"]
        BrowserHelper --> Trigger["trigger()"]
        BrowserHelper --> Click["click()"]
        BrowserHelper --> ClearCookies["clear_cookies()"]
        BrowserHelper --> ClearLocalStorage["clear_local_storage()"]
        BrowserHelper --> Restore["restore()"]
    end
    
    subgraph "Browser Simulation"
        Tick --> "Time Progression"
        OpenLocalFile --> "File Selection Dialog"
        Click --> "DOM Events"
        ClearCookies --> "Storage Reset"
        ClearLocalStorage --> "Storage Reset"
    end
```

Sources: [test/acceptance/helper/browser.js:1-98]()

The `BrowserHelper` provides capabilities like:
- Time manipulation using Sinon's clock
- Local file operations
- DOM event simulation
- Browser storage management

## Running Tests

Tests can be executed in several ways:

### Browser-based Testing

Open one of the HTML test runners in a browser:
- `test/runner.html` - Unit tests
- `test/integration-runner.html` - Integration tests
- `test/coverage.html` - Tests with code coverage reporting

### Automated Testing with Puppeteer

For CI environments or automated testing, use the Node.js-based test runner:

```
node tools/test-runner.js [PAGE=url] [DEBUG=true|false]
```

This script:
1. Launches a headless Chrome browser using Puppeteer
2. Loads the specified test page
3. Captures test results from Mocha's JSON reporter
4. Generates code coverage reports if applicable
5. Returns appropriate exit codes for CI pipelines

Sources: [tools/test-runner.js:1-80](), [test/runner.html](), [test/integration-runner.html](), [test/coverage.html]()

## Test Assertions

The testing framework includes a rich set of assertion helpers organized by functionality. These make tests more readable and maintainable by providing domain-specific assertion methods.

| Assertion Helper | Purpose | Example Methods |
|-----------------|---------|----------------|
| `assert.editor` | Editor state assertions | `editor_content()`, `auto_save_visible()` |
| `assert.popup` | Dialog assertions | `dialog_message_is()`, `tree_node_visible()` |
| `assert.dropbox` | Dropbox operations | `dropbox_saved()` |
| `assert.io` | I/O operations | `save_button_visible()` |
| `assert.theme` | Theme/UI assertions | `plugin_visible()` |
| `assert.stats` | Statistics assertions | `scene_length_is()` |

Sources: [test/acceptance/helper/assert.js:1-58](), [test/acceptance/spec/editor.js:17-281]()

---

# Page: Unit Testing

# Unit Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- test/coverage.html
- test/integration-runner.html
- test/runner.html
- test/template/integration.test.template
- test/template/runner.template
- tools/test-runner.js

</details>



This document provides an overview of the unit testing approach in the afterwriting-labs project. It explains how unit tests are structured, how to run them, and the tools used. For information about integration testing, see [Integration Testing](#5.2.2), and for acceptance testing, see [Acceptance Testing](#5.2.3).

## Testing Framework

The afterwriting-labs project uses a comprehensive unit testing approach built around several key frameworks:

- **Mocha** - The core testing framework that provides the test structure and runner
- **Chai** - The assertion library used for test validations
- **Sinon** - Used for creating test doubles (mocks, stubs, and spies)
- **RequireJS** - Handles module loading for tests

The project implements a BDD (Behavior-Driven Development) testing style with Mocha, using `describe` and `it` blocks to organize tests in a readable, hierarchical structure.

```mermaid
graph TD
    subgraph "Testing Framework Stack"
        Mocha["Mocha - Test Runner"] --> Chai["Chai - Assertions"]
        Mocha --> Sinon["Sinon - Mocks & Stubs"]
        Mocha --> RequireJS["RequireJS - Module Loading"]
    end
    subgraph "Test Execution Environment"
        Browser["Browser Runner"] --> Mocha
        Puppeteer["Headless (Puppeteer)"] --> Browser
    end
```

Sources: [test/runner.html:10-26](), [test/integration-runner.html:9-26](), [test/coverage.html:9-26]()

## Test Runners

The project includes three different HTML-based test runners, each generated from a common template:

| Runner | File | Purpose |
|--------|------|---------|
| Unit Tests | test/runner.html | Runs standard unit tests |
| Integration Tests | test/integration-runner.html | Runs integration tests |
| Coverage | test/coverage.html | Runs tests with code coverage |

Each runner loads the necessary testing libraries and sets up the appropriate test environment before loading and executing the test specs.

```mermaid
graph TD
    subgraph "Test Runner Generation"
        Template["runner.template"] --> Generator["Grunt Build Task"]
        Generator --> UnitRunner["runner.html"]
        Generator --> IntegrationRunner["integration-runner.html"]
        Generator --> CoverageRunner["coverage.html"]
    end
    subgraph "Test Execution"
        UnitRunner --> TestExecution["Test Execution"]
        IntegrationRunner --> TestExecution
        CoverageRunner --> TestExecution
        TestExecution --> Results["Test Results"]
        CoverageRunner --> CoverageReport["Coverage Report"]
    end
```

Sources: [test/runner.html:1-44](), [test/template/runner.template:1-44](), [test/coverage.html:1-44]()

## Test Organization

Unit tests in the project are organized in a directory structure that mirrors the application structure, making it easy to locate tests for specific components:

```
test/
├── unit/
│   ├── plugin/
│   │   ├── changelog/
│   │   │   └── controller/
│   │   │       └── init-changelog-controller.test.js
│   │   └── io/
│   │       └── controller/
│   │           └── open-controller-test.js
│   └── utils/
│       ├── converter/
│       │   └── finaldraftTest.js
│       ├── fnTest.js
│       ├── helperTest.js
│       ├── print-profile-util.test.js
│       └── textstatsTest.js
```

The test files follow one of these naming conventions:
- `*.test.js` - Most modern tests use this convention
- `*Test.js` - Some older tests use this convention

Sources: [test/runner.html:37]()

## Running Unit Tests

### Browser-Based Testing

Unit tests can be run directly in a browser by opening the `test/runner.html` file. This is useful for development and debugging, as it provides an interactive interface for viewing test results.

### Headless Testing

For automated testing, the project includes a headless test runner using Puppeteer. This allows tests to be run from the command line without launching a visible browser window.

```
node tools/test-runner.js [PAGE=url] [DEBUG=true|false]
```

The test runner:
1. Launches a headless Chrome browser using Puppeteer
2. Loads the specified test page (defaults to acceptance tests)
3. Captures test results from Mocha's JSON reporter
4. Extracts and saves code coverage data if available
5. Returns an appropriate exit code based on test success or failure

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Runner as "test-runner.js"
    participant Puppeteer as "Puppeteer"
    participant Browser as "Headless Browser"
    participant Mocha as "Mocha Tests"
    
    Dev->>Runner: Execute runner
    Runner->>Puppeteer: Launch headless browser
    Puppeteer->>Browser: Load test page
    Browser->>Mocha: Initialize and run tests
    Mocha-->>Browser: Return test results (JSON)
    Browser-->>Runner: Forward test results
    Runner-->>Dev: Display results & exit code
    
    Note over Runner,Browser: Optionally saves coverage data
```

Sources: [tools/test-runner.js:1-80]()

## Writing Unit Tests

Unit tests in the project follow the BDD style with Mocha. A typical test structure looks like:

```javascript
define(['chai', 'path/to/module/being/tested'], function(chai, moduleToTest) {
    var expect = chai.expect;
    
    describe('Module name or feature', function() {
        
        beforeEach(function() {
            // Setup code that runs before each test
        });
        
        afterEach(function() {
            // Teardown code that runs after each test
        });
        
        it('should do something specific', function() {
            // Test code
            expect(moduleToTest.someFunction()).to.equal(expectedValue);
        });
        
        // More test cases...
    });
});
```

Key aspects of test files:
1. Tests use RequireJS's `define` to load dependencies
2. Chai's `expect` style assertions are commonly used
3. Tests are organized in nested `describe` blocks
4. Test setup and teardown use `beforeEach` and `afterEach` hooks

Sources: [test/runner.html:15-19]()

## Code Coverage

The project includes support for code coverage reporting through a specialized test runner (`test/coverage.html`). When tests are run with this runner, coverage data is collected and can be saved to a JSON file for further processing.

The headless test runner automatically extracts and saves coverage data when it's available:

```javascript
var coverage = await page.evaluate(() => {
    return window.__coverage__;
});

if (coverage) {
    fs.writeFileSync('coverage.json', JSON.stringify(coverage));
}
```

This coverage data can then be processed by tools like Istanbul to generate human-readable reports showing which parts of the code are covered by tests.

Sources: [tools/test-runner.js:50-56](), [test/coverage.html:15-16]()

## Test Configuration Options

The test runners can be configured through URL parameters:

- `reporter`: Specifies the Mocha reporter to use (default is the HTML reporter in browser)
- `dev=true`: Enables development mode for certain tests

When running tests headlessly, additional options are available:
- `PAGE`: The URL of the test page to run
- `DEBUG`: When set to `true`, runs tests in a visible browser window

Sources: [tools/test-runner.js:12-13](), [test/runner.html:16-19]()

---

# Page: Integration Testing

# Integration Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- test/acceptance/helper/server/fake-gapi-auth.js
- test/acceptance/helper/server/fake-gapi-client.js
- test/acceptance/helper/server/fake-gapi.js
- test/acceptance/helper/server/fake-google-drive.js
- test/acceptance/spec/monitor/open.js
- test/integration/open.js
- test/phantomjs-polyfills.js

</details>



## Purpose and Scope

This document describes the integration testing approach used in the afterwriting-labs project. Integration testing in this context focuses on verifying that different components of the application work correctly together. Unlike unit tests which test individual components in isolation (see [Unit Testing](#5.2.1)), or acceptance tests which test the application from an end-user perspective (see [Acceptance Testing](#5.2.3)), integration tests focus on the interactions between related components within a controlled testing environment.

## Testing Architecture

Integration tests in the afterwriting-labs project are built around the Protoplast Context system, which allows for registering both real and mock components in a test environment. This approach enables testing of interactions between components while controlling their dependencies.

```mermaid
graph TD
    subgraph "Integration Test"
        TestFile["Test File"]
        ProtoplastContext["Protoplast.Context"]
        RealComponents["Real Components"]
        MockComponents["Mock Components"]
        TestAssertions["Test Assertions"]
    end

    TestFile --> ProtoplastContext
    ProtoplastContext --> RealComponents
    ProtoplastContext --> MockComponents
    RealComponents --> TestAssertions
    MockComponents --> TestAssertions
```

Sources: [test/integration/open.js:18-74]()

### Context Setup

The core of the integration testing approach is the Protoplast Context system. Tests create a context, register components (both real and mocked), and then build the context to initialize the system.

```mermaid
sequenceDiagram
    participant Test as "Test Case"
    participant Context as "Protoplast.Context"
    participant RealComponent as "Real Component"
    participant MockComponent as "Mock Component"
    
    Test->>Context: create()
    Test->>Context: register(key, component)
    Note over Test,Context: Register real and mock components
    Test->>Context: build()
    Context->>RealComponent: initialize
    Context->>MockComponent: initialize
    Test->>Context: _objects.pub.instance('app/init')
    Note over Test,Context: Trigger application events
    Test->>RealComponent: assert state/behavior
```

Sources: [test/integration/open.js:25-56]()

## Mock Objects

Integration tests use mock objects to isolate the system under test from external dependencies while focusing on the interaction between specific components. The project uses the `proto-mock` utility to create mock versions of components.

### Mock Creation

Mock objects are created using a mock utility which is imported from `test/proto-mock`. This utility wraps real component implementations and allows controlling their behavior in tests.

```mermaid
graph LR
    subgraph "Mock Creation"
        ProtoMock["proto-mock"] --> |"mock(RealComponent)"|MockComponent["Mock Component"]
        MockComponent --> |"withArgs().returns()"|StubMethod["Stubbed Method"]
    end
```

Sources: [test/integration/open.js:3-16]()

### Common Mocked Components

Integration tests typically mock external interfaces and services while using real implementations of the components under test. Common mocked components include:

| Component | Purpose | Common Mock Behaviors |
|-----------|---------|----------------------|
| IoModel | File I/O model | Mock file metadata and operations |
| Storage | Local storage | Mock stored values with `getItem`/`setItem` |
| EditorController | Editor interactions | Mock editor state and events |
| SaveController | Save operations | Mock save operations |
| ThemeController | UI theme | Mock UI interactions |

Sources: [test/integration/open.js:4-16](), [test/integration/open.js:25-47]()

## Integration Test Structure

Integration tests in afterwriting-labs follow a clear structure with setup and assertions.

### Example Test Structure

```javascript
describe('Feature', function () {
    // Setup variables
    var context, component1, component2;
    
    beforeEach(function() {
        // Create context and register components
        context = Protoplast.Context.create();
        context.register('component1', component1 = RealComponent.create());
        context.register('component2', component2 = MockComponent.create());
        // Setup mock behaviors
        component2.method.withArgs('input').returns('output');
        // Build the context
        context.build();
    });
    
    it('GIVEN condition WHEN action THEN expected result', function() {
        // Arrange (GIVEN)
        component1.setProperty('value');
        
        // Act (WHEN)
        context._objects.pub.instance('event/name');
        
        // Assert (THEN)
        chai.assert.strictEqual(component1.property, 'expected');
    });
});
```

Sources: [test/integration/open.js:18-73]()

### Test Naming Convention

Integration tests follow a GIVEN-WHEN-THEN naming convention that clearly describes the test scenario:

```
GIVEN [precondition] WHEN [action] THEN [expected result]
```

This provides a clear, readable description of what each test is verifying.

Sources: [test/integration/open.js:49-71]()

## Example: Open Feature Integration Testing

The open feature integration tests verify that the application correctly loads previously saved content based on user settings.

```mermaid
graph TD
    subgraph "Open Integration Test"
        OpenController["OpenController"]
        ScriptModel["ScriptModel"]
        Settings["Settings"]
        Storage["MockStorage"]
        
        OpenController -->|"loads content from"|Storage
        OpenController -->|"updates"|ScriptModel
        Settings -->|"controls behavior of"|OpenController
    end
```

The test verifies the interaction between these components by:

1. Setting up the context with real and mock components
2. Configuring the mock storage to return specific values
3. Building the context and triggering the application initialization
4. Verifying that the script model is updated correctly based on settings

Sources: [test/integration/open.js:49-71]()

## Distinction from Acceptance Testing

While integration tests focus on component interactions, acceptance tests take a more user-centric approach. Here's a comparison:

| Aspect | Integration Tests | Acceptance Tests |
|--------|------------------|------------------|
| Focus | Component interactions | User scenarios |
| Dependencies | Mixed real/mock components | Full system with fake services |
| Approach | White-box testing | Black-box testing |
| Abstractions | Direct component usage | User action abstractions |
| Example | `context._objects.pub.instance('app/init')` | `env.user.open.open_sample('brick_and_steel')` |

Sources: [test/integration/open.js:49-71](), [test/acceptance/spec/monitor/open.js:23-29]()

## Fake External Service Integration

For testing integrations with external services, the project uses fake server implementations that simulate the behavior of external APIs without making actual network calls.

```mermaid
graph TD
    subgraph "Testing External Services"
        IntegrationTest["Integration Test"]
        AcceptanceTest["Acceptance Test"]
        FakeServer["FakeServer"]
        FakeGoogleDrive["FakeGoogleDrive"]
        FakeGapi["FakeGapi"]
        
        IntegrationTest -->|"uses"|FakeServer
        AcceptanceTest -->|"uses"|FakeServer
        FakeServer -.->|"extended by"|FakeGoogleDrive
        FakeGoogleDrive -->|"uses"|FakeGapi
    end
```

Sources: [test/acceptance/helper/server/fake-google-drive.js:1-115](), [test/acceptance/helper/server/fake-gapi.js:1-20]()

## Running Integration Tests

Integration tests are typically run as part of the overall testing suite. The testing infrastructure includes:

1. The test runner (likely Mocha based on the test structure)
2. Assertion library (Chai is used for assertions)
3. Polyfills for PhantomJS (for older JavaScript features)

Sources: [test/phantomjs-polyfills.js:1-28]()

## Best Practices for Integration Testing

When writing integration tests for the afterwriting-labs project, consider the following best practices:

1. Focus on component interactions rather than individual component behavior
2. Mock external dependencies and services
3. Use the Protoplast Context for component wiring
4. Follow the GIVEN-WHEN-THEN pattern for test descriptions
5. Test both positive scenarios and error cases
6. Keep integration tests focused on specific feature interactions
7. Use real components for the system under test and mocks for dependencies

By following these practices, integration tests can effectively verify that components work together correctly while maintaining test isolation and reliability.

---

# Page: Acceptance Testing

# Acceptance Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- acceptance.html
- test/acceptance/helper/assert.js
- test/acceptance/helper/browser.js
- test/acceptance/helper/dom.js
- test/acceptance/helper/scenarios.js
- test/acceptance/helper/server/fake-dropbox.js
- test/acceptance/helper/user.js
- test/acceptance/spec/editor.js
- test/acceptance/tests.js
- test/data/test_screenplays.js

</details>



Acceptance testing in afterwriting-labs provides a way to validate the application from an end-user perspective. These tests simulate user interactions with the application to verify that key features work as expected. Unlike unit tests ([Unit Testing](#5.2.1)) or integration tests ([Integration Testing](#5.2.2)), acceptance tests in this project focus on complete user workflows and use a BDD-style (Behavior-Driven Development) approach with Given-When-Then syntax.

## Test Environment Overview

The acceptance testing framework in afterwriting-labs uses a custom environment that simulates user interactions, browser behaviors, and external services. Tests are run in a special mode where time can be controlled, and external dependencies like Dropbox and Google Drive are mocked.

```mermaid
flowchart TD
    subgraph "Test Entry Point"
        AcceptanceHTML["acceptance.html"]
        AcceptanceBootstrap["js/bootstrap/acceptance.js"]
        MochaRunner["Mocha Test Runner"]
    end

    subgraph "Test Environment"
        Env["Acceptance Env"]
        Scenarios["Test Scenarios"]
        
        subgraph "User Simulation"
            User["User Helper"]
            Browser["Browser Helper"]
            DOM["DOM Helper"]
        end
        
        subgraph "Verification"
            Assert["Assert Helper"]
        end
        
        subgraph "Mock Services"
            FakeDropbox["Fake Dropbox"]
            FakeGDrive["Fake Google Drive"]
        end
    end

    subgraph "Application Under Test"
        AppCore["Application Core"]
        Plugins["Plugin System"]
    end

    AcceptanceHTML --> AcceptanceBootstrap
    AcceptanceBootstrap --> MochaRunner
    MochaRunner --> Env
    
    Env --> User
    Env --> Browser
    Env --> DOM
    Env --> Assert
    Env --> Scenarios
    Env --> FakeDropbox
    Env --> FakeGDrive
    
    User --> DOM
    Assert --> DOM
    
    Env --> AppCore
    AppCore --> Plugins
```

Sources: [acceptance.html:1-47](), [test/acceptance/helper/dom.js:1-66](), [test/acceptance/helper/assert.js:1-59](), [test/acceptance/helper/browser.js:1-98](), [test/acceptance/helper/user.js:1-56](), [test/acceptance/helper/server/fake-dropbox.js:1-132]()

## Environment Setup

For acceptance tests, the application runs in a special mode with:

1. Disabled workers (for deterministic testing)
2. Simulated browser environment
3. Controlled time using Sinon's fake timers
4. Mocked external services (Dropbox, Google Drive)

The environment is created using the `Env` class that initializes all necessary components and provides them to test cases.

```mermaid
classDiagram
    class Env {
        +user
        +browser
        +dom
        +assert
        +dropbox
        +google_drive
        +scenarios
        +create()
        +destroy()
    }
    
    class User {
        +editor
        +facts
        +info
        +open
        +popup
        +preview
        +save
        +settings
        +stats
        +theme
    }
    
    class Assert {
        +dropbox
        +editor
        +googleDrive
        +io
        +monitor
        +popup
        +facts
        +stats
        +preview
        +theme
    }
    
    class Browser {
        +files
        +setup()
        +has_local_file()
        +open_local_file()
        +read_files()
        +wait()
        +restore()
        +clear_cookies()
        +clear_local_storage()
        +tick()
        +trigger()
        +click()
    }
    
    class Scenarios {
        +load_local_file()
        +list_dropbox_files()
        +dropbox_file_is_uploaded()
        +load_dropbox_file()
        +load_google_drive_file()
        +dropbox_file_changes()
        +create_new_script()
    }

    Env --> User
    Env --> Browser
    Env --> Assert
    Env --> Scenarios
```

Sources: [test/acceptance/helper/user.js:1-56](), [test/acceptance/helper/assert.js:1-59](), [test/acceptance/helper/browser.js:1-98](), [test/acceptance/helper/scenarios.js:1-151]()

## Test Components

### DomHelper

The `DomHelper` class provides methods to interact with DOM elements, abstracting away the direct DOM manipulation:

- Translates DOM elements into meaningful UI descriptions
- Provides helper methods for each plugin/module of the application
- Handles checking visibility, manipulating attributes, and other DOM operations

```mermaid
classDiagram
    class DomHelper {
        +editor
        +facts
        +info
        +open
        +popup
        +preview
        +save
        +settings
        +stats
        +theme
        +is_visible(selector)
        +clean_href(selector)
    }
    
    class EditorDomHelper {
        +get_editor_content()
        +is_sync_visible()
        +is_sync_on()
        +is_auto_save_visible()
        +is_auto_save_on()
    }
    
    class ThemeDomHelper {
        +open_plugin(name)
        +current_plugin()
    }
    
    class PopupDomHelper {
        +get_dialog_message()
        +select_file(name)
        +confirm_popup()
    }
    
    DomHelper --> EditorDomHelper
    DomHelper --> ThemeDomHelper
    DomHelper --> PopupDomHelper
```

Sources: [test/acceptance/helper/dom.js:1-66]()

### User Actions

The `User` class simulates user interactions with the application:

- Navigates between plugins
- Manipulates editor content
- Interacts with dialogs
- Performs file operations (open, save)

Each module of the application has its own user helper (e.g., `EditorUserHelper`, `ThemeUserHelper`).

### Assertions

The `Assert` class provides methods to verify the application state:

- Checks content and state of UI elements
- Verifies file operations
- Validates application behaviors

Like with the User class, each module has its own assertion helper.

### Mock Services

External services are mocked to provide deterministic test behavior:

- `FakeDropbox`: Mocks the Dropbox API for file storage operations
- `FakeGoogleDrive`: Mocks the Google Drive API

These mocks simulate both success and failure scenarios, allowing tests to verify how the application handles different conditions.

## Test Structure

Acceptance tests in afterwriting-labs follow a BDD-style structure using Mocha's `describe` and `it` functions. Tests are organized by feature/plugin and typically follow this pattern:

```javascript
describe('Feature', function() {
    var env;
    
    beforeEach(function() {
        env = Env.create();
    });
    
    afterEach(function() {
        env.destroy();
    });
    
    it('WHEN action THEN expected result', function() {
        // GIVEN
        env.user.something.setup_initial_state();
        
        // WHEN
        env.user.something.perform_action();
        
        // THEN
        env.assert.something.verify_result();
    });
});
```

This structure makes tests readable and clearly separates the setup, action, and verification phases.

### Example: Editor Test

The following table shows a simplified example of an acceptance test for the editor functionality:

| Phase | Code | Description |
|-------|------|-------------|
| Setup | `env = Env.create();` | Creates test environment |
| Given | `env.user.open.open_sample('brick_and_steel');`<br>`env.user.theme.open_plugin('editor');` | Opens a sample script and navigates to editor |
| When | `env.user.save.save_fountain_locally('editor');` | Performs the save action |
| Then | `env.assert.popup.dialog_message_is('Select file name:');` | Verifies the dialog appears |
| Cleanup | `env.destroy();` | Cleans up the test environment |

Sources: [test/acceptance/spec/editor.js:1-287]()

## Acceptance Test Scenarios

The `Scenarios` class provides reusable test scenarios to simplify test cases. These scenarios encapsulate common workflows that are used across multiple tests:

```mermaid
flowchart TD
    TestSpec["Test Specification"] --> Scenario["Scenario"]
    
    subgraph "Common Scenarios"
        LoadLocal["load_local_file()"]
        LoadDropbox["load_dropbox_file()"]
        LoadGDrive["load_google_drive_file()"]
        FileChanges["dropbox_file_changes()"]
        NewScript["create_new_script()"]
    end
    
    Scenario --> LoadLocal
    Scenario --> LoadDropbox
    Scenario --> LoadGDrive
    Scenario --> FileChanges
    Scenario --> NewScript
    
    LoadLocal --> UserActions["User Actions"]
    LoadDropbox --> UserActions
    LoadGDrive --> UserActions
    FileChanges --> UserActions
    NewScript --> UserActions
    
    UserActions --> Assertions["Assertions"]
```

Sources: [test/acceptance/helper/scenarios.js:1-151]()

### Key Scenarios

1. **File Loading Scenarios**:
   - `load_local_file`: Loads a file from local storage
   - `load_dropbox_file`: Loads a file from Dropbox
   - `load_google_drive_file`: Loads a file from Google Drive

2. **Content Change Scenarios**:
   - `dropbox_file_changes`: Simulates changes to a file in Dropbox
   - `create_new_script`: Creates a new script with specified content

3. **Saving Scenarios**:
   - `dropbox_file_is_uploaded`: Simulates the file upload process
   - `initialise_saving_to_dropbox`: Sets up the environment for saving to Dropbox

## Time Control in Tests

One crucial aspect of acceptance testing in afterwriting-labs is time control. The testing framework uses Sinon's fake timers to allow tests to manipulate time:

```javascript
// Advancing time by 3 seconds
env.browser.tick(3000);
```

This is particularly useful for testing features that depend on timing, such as auto-save functionality or synchronization with external services.

## Writing Effective Acceptance Tests

### Best Practices

1. **Use Given-When-Then Pattern**: Clearly separate the setup, action, and verification phases.

2. **Extract Complex Scenarios**: If a test setup requires more than 4 lines, consider creating a reusable scenario.

   ```javascript
   // Instead of:
   env.dropbox.has_file(file);
   env.user.theme.open_plugin('open');
   env.user.open.open_from_dropbox();
   env.dropbox.auth_dropbox();
   env.browser.tick(3000);
   
   // Use:
   env.scenarios.load_dropbox_file(file, callback);
   ```

3. **Test One Behavior per Test**: Each test should focus on a single behavior or feature.

4. **Use Descriptive Test Names**: Test names should describe the behavior being tested, not the implementation.

## Running Acceptance Tests

Acceptance tests run in a special HTML environment defined in `acceptance.html`. The test runner loads the application and executes the tests defined in the `test/acceptance/spec` directory.

To run the tests:

1. Start the development server
2. Open `acceptance.html` in a browser
3. Tests will execute and results will be displayed in the browser

## Conclusion

Acceptance testing in afterwriting-labs provides a powerful way to verify application functionality from an end-user perspective. By simulating user interactions and external services, these tests can catch issues that might not be apparent from unit or integration tests alone.

The framework's structure makes tests readable and maintainable, with clear separation between setup, action, and verification. The reusable scenarios help reduce duplication and keep tests focused on the behavior being tested.

For more information about the testing approach in general, see [Testing](#5.2), and for implementation details of unit tests, see [Unit Testing](#5.2.1).

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .travis.yml
- docs/adr/003-release-process.md
- docs/process.md
- tools/changelog.js
- tools/release.sh
- tools/version.sh

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline for afterwriting-labs. It covers the automated testing, versioning, and deployment mechanisms, focusing on the Travis CI configuration and release process. For information about the general development process, see [Development](#5), and for details about testing, see [Testing](#5.2).

## Overview

The afterwriting-labs project employs a CI/CD pipeline to automate testing, versioning, and deployment processes. The pipeline is primarily implemented using Travis CI and bash scripts to automate various stages of the development lifecycle.

```mermaid
flowchart TB
    subgraph "CI/CD Pipeline"
        direction TB
        CodeChange["Code Change"]
        TravisCI["Travis CI"]
        Tests["Automated Tests"]
        ReleaseScript["Release Script"]
        NPMDeploy["NPM Deployment"]
        GHPagesDeploy["GitHub Pages Deployment"]
        
        CodeChange --> TravisCI
        TravisCI --> Tests
        Tests --> ReleaseScript
        ReleaseScript --> |"[npm] flag"| NPMDeploy
        ReleaseScript --> |"[gh-pages] flag"| GHPagesDeploy
    end
```

Sources: [.travis.yml:1-30](), [tools/release.sh:1-44](), [docs/process.md:1-38]()

## Travis CI Configuration

Travis CI is configured to build the project, run automated tests, and handle deployments based on specific conditions. The configuration is defined in the `.travis.yml` file at the project root.

### Key Configuration Elements

| Configuration | Value | Purpose |
|---------------|-------|---------|
| Language | Node.js 11 | Specifies the runtime environment |
| Branch Exclusion | `/^v\d+\.\d+(\.\d+)?(-\S*)?$/` | Prevents builds on version tag branches |
| Test Script | `npm run test:ci` | Runs the automated test suite |
| Deployment Providers | Script, GitHub Pages, NPM | Handles different deployment targets |

Travis CI is triggered on every push to the repository and runs the following steps:

1. Set up the Node.js environment
2. Install dependencies
3. Run automated tests
4. If on the master branch, execute the release process
5. Deploy to GitHub Pages and/or NPM if the corresponding flags are set

Sources: [.travis.yml:1-30]()

## Release Process

The release process is driven by special tags in commit messages that indicate the type of release and deployment targets.

```mermaid
flowchart TB
    subgraph "Release Process"
        direction TB
        PR["Pull Request"]
        MergeCommit["Merge Commit with Tags"]
        ReleaseScript["release.sh Script"]
        VersionBump["npm version bump"]
        Flags["Deployment Flags"]
        
        PR --> |"Merge with [patch/minor/major] and/or [gh-pages] tags"| MergeCommit
        MergeCommit --> ReleaseScript
        ReleaseScript --> |"Parse commit message"| VersionBump
        ReleaseScript --> |"Create flag files"| Flags
    end
```

### Commit Message Tags

The release process is controlled by adding specific tags to commit messages when merging a pull request:

| Tag | Action |
|-----|--------|
| `[patch]` | Increment patch version (e.g., 1.1.1 → 1.1.2) and publish to NPM |
| `[minor]` | Increment minor version (e.g., 1.1.1 → 1.2.0) and publish to NPM |
| `[major]` | Increment major version (e.g., 1.1.1 → 2.0.0) and publish to NPM |
| `[gh-pages]` | Deploy to GitHub Pages |

These tags can be combined to perform multiple actions with a single merge. For example, to both increment the patch version and deploy to GitHub Pages, you would add `[patch] [gh-pages]` to the commit message.

Sources: [docs/process.md:16-24](), [tools/release.sh:13-44]()

## Release Script

The `release.sh` script handles the versioning and flagging for deployments based on commit message tags.

```mermaid
flowchart TB
    subgraph "release.sh Workflow"
        direction TB
        GitConfig["Configure Git"]
        CommitMsg["Get Last Commit Message"]
        CheckMajor["Check for [major]"]
        CheckMinor["Check for [minor]"]
        CheckPatch["Check for [patch]"]
        Version["npm version"]
        FlagNPM["Flag for NPM Deployment"]
        CheckGHPages["Check for [gh-pages]"]
        FlagGHPages["Flag for GitHub Pages Deployment"]
        
        GitConfig --> CommitMsg
        CommitMsg --> CheckMajor
        CommitMsg --> CheckMinor
        CommitMsg --> CheckPatch
        CheckMajor --> |"Tag found"| Version
        CheckMinor --> |"Tag found"| Version
        CheckPatch --> |"Tag found"| Version
        Version --> FlagNPM
        CommitMsg --> CheckGHPages
        CheckGHPages --> |"Tag found"| FlagGHPages
    end
```

The script performs the following actions:

1. Configures Git credentials for Travis CI
2. Examines the last commit message for version tags (`[major]`, `[minor]`, `[patch]`)
3. If a version tag is found, runs `npm version` to update the package version
4. Creates a flag file for NPM deployment
5. Checks for the `[gh-pages]` tag and creates a flag file for GitHub Pages deployment if found

Sources: [tools/release.sh:1-44]()

## Deployment Workflow

After the release script runs, Travis CI checks for flag files and executes the corresponding deployments:

```mermaid
flowchart TB
    subgraph "Deployment Process"
        direction TB
        TravisCI["Travis CI"]
        CheckNPMFlag["Check for NPM Flag"]
        CheckGHPagesFlag["Check for GitHub Pages Flag"]
        NPMDeploy["Deploy to NPM"]
        GHPagesDeploy["Deploy to GitHub Pages"]
        
        TravisCI --> CheckNPMFlag
        TravisCI --> CheckGHPagesFlag
        CheckNPMFlag --> |"Flag exists"| NPMDeploy
        CheckGHPagesFlag --> |"Flag exists"| GHPagesDeploy
    end
```

### NPM Deployment

When the NPM flag file exists, Travis deploys the package to NPM using the configured credentials.

### GitHub Pages Deployment

When the GitHub Pages flag file exists, Travis deploys the built application to GitHub Pages.

Sources: [.travis.yml:9-30](), [tools/release.sh:28-44]()

## Versioning and Changelog

The project follows Semantic Versioning (SemVer) principles for version numbering.

```mermaid
flowchart TB
    subgraph "Versioning System"
        direction TB
        Commit["Commit with Version Tag"]
        ReleaseScript["Release Script"]
        NPMVersion["npm version command"]
        GitTag["Git Tag"]
        ChangelogGenerator["Changelog Generator"]
        ChangelogFile["changelog.txt"]
        
        Commit --> ReleaseScript
        ReleaseScript --> NPMVersion
        NPMVersion --> GitTag
        GitTag --> ChangelogGenerator
        ChangelogGenerator --> ChangelogFile
    end
```

The `changelog.js` script is used to generate a changelog file that lists all commits since the last tag. This is useful for updating release notes on GitHub.

Sources: [tools/changelog.js:1-64](), [tools/version.sh:1-6]()

## Hotfix Process

The project supports a specific process for creating hotfixes for older versions:

1. Modify the Travis CI configuration to allow deployments on all branches
2. Create a hotfix branch (e.g., `hotfix/1.4`)
3. Develop the fix on a feature branch
4. Create a Pull Request to merge the feature branch into the hotfix branch
5. Merge the Pull Request with the `[patch]` tag in the commit message

This allows for creating patches for older versions without affecting the latest version on the master branch.

Sources: [docs/process.md:29-38]()

## Common Operations

### Triggering a Release

To release the current master version:

1. Create an empty commit with the appropriate tags:
   ```
   git commit --allow-empty -m "Release [patch] [gh-pages]"
   ```
2. Push the commit to trigger the CI/CD pipeline

### Adding Release Notes

After a release is completed:

1. Go to the GitHub repository tags page
2. Add release notes with the format:
   - Title: vX.X.X (DD/MM/YYYY)
   - Content: Brief description and list of changes from Travis logs

Sources: [docs/process.md:23-28]()

## Technical Implementation

The CI/CD pipeline is implemented using a combination of Travis CI configuration and custom scripts:

1. `.travis.yml` - Main Travis CI configuration file
2. `tools/release.sh` - Script for handling versioning and deployment flags
3. `tools/changelog.js` - Script for generating the changelog
4. `tools/version.sh` - Helper script for versioning

These components work together to provide a streamlined process for testing, versioning, and deploying the application.

Sources: [.travis.yml:1-30](), [tools/release.sh:1-44](), [tools/changelog.js:1-64](), [tools/version.sh:1-6]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .travis.yml
- docs/adr/003-release-process.md
- docs/process.md
- tools/changelog.js
- tools/release.sh
- tools/version.sh

</details>



## Purpose and Scope

This document describes the release process for afterwriting-labs, covering versioning, automated deployments, and the continuous delivery pipeline. It outlines how releases are versioned, tagged, and published to NPM and GitHub Pages. For information about the CI/CD pipeline infrastructure, see [CI/CD Pipeline](#5.3).

## Overview

afterwriting-labs uses semantic versioning for its releases, with automated deployment through Travis CI. Releases are controlled through commit message flags that trigger version increments and deployments to different platforms. This approach allows for a streamlined process where merging to the master branch with the appropriate flags automatically handles all release activities.

```mermaid
graph TD
    subgraph "Development"
        FB["Feature Branch"] --> PR["Pull Request"]
        PR --> MM["Merge to Master"]
    end
    
    subgraph "Release Flags"
        MM --> |"[patch]"| P["Patch Version"]
        MM --> |"[minor]"| MI["Minor Version"]
        MM --> |"[major]"| MA["Major Version"]
        MM --> |"[gh-pages]"| GH["GitHub Pages"]
    end
    
    subgraph "Travis CI"
        P --> TV["Travis Build"]
        MI --> TV
        MA --> TV
        GH --> TV
        TV --> RP["Release Process Script"]
    end
    
    subgraph "Deployment"
        RP --> |"version flag present"| NV["npm version"]
        NV --> GT["Git Tag"]
        NV --> NPM["NPM Publish"]
        RP --> |"[gh-pages] flag"| GHD["GitHub Pages Deploy"]
    end
```

Sources: [.travis.yml](), [tools/release.sh](), [docs/process.md]()

## Versioning Strategy

afterwriting-labs follows semantic versioning (SemVer), which uses three numbers in the format X.Y.Z:

- **X**: Major version - incremented for incompatible API changes
- **Y**: Minor version - incremented for backward-compatible new features
- **Z**: Patch version - incremented for backward-compatible bug fixes

The version is maintained in `package.json` and is automatically updated by the release script based on commit message flags.

```mermaid
graph LR
    subgraph "Semantic Versioning"
        CV["Current Version\n1.2.3"] --> |"[patch]"| PV["Patch Version\n1.2.4"]
        CV --> |"[minor]"| MIV["Minor Version\n1.3.0"]
        CV --> |"[major]"| MAV["Major Version\n2.0.0"]
    end
```

Sources: [docs/process.md:3-3](), [tools/version.sh]()

## Commit Message Flags

The release process is controlled through special flags added to commit messages. When merging a pull request to master, you can add one or more of these flags to trigger different aspects of the release process:

| Flag | Purpose |
|------|---------|
| `[patch]` | Increment patch version (1.2.3 → 1.2.4) and publish to NPM |
| `[minor]` | Increment minor version (1.2.3 → 1.3.0) and publish to NPM |
| `[major]` | Increment major version (1.2.3 → 2.0.0) and publish to NPM |
| `[gh-pages]` | Deploy current code to GitHub Pages |

Multiple flags can be combined in a single commit message to perform multiple actions. For example, `"Add new feature [minor] [gh-pages]"` will increment the minor version, publish to NPM, and deploy to GitHub Pages.

Sources: [docs/process.md:16-22](), [tools/release.sh:16-26]()

## Release Workflow

The release workflow consists of several interconnected steps that are automated through Travis CI:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant GitHub as "GitHub"
    participant Travis as "Travis CI"
    participant NPM as "NPM Registry"
    participant GHPages as "GitHub Pages"
    
    Dev->>GitHub: Merge PR with flags (e.g., [minor])
    GitHub->>Travis: Trigger build
    Travis->>Travis: Run tests
    Travis->>Travis: Execute release.sh
    Travis->>Travis: Check commit message for flags
    alt Version flag found
        Travis->>GitHub: Create version tag
        Travis->>NPM: Publish package
    end
    alt [gh-pages] flag found
        Travis->>GHPages: Deploy to GitHub Pages
    end
    Dev->>GitHub: Add release notes on GitHub tags page
```

Sources: [.travis.yml:9-30](), [tools/release.sh](), [docs/process.md:16-28]()

## Automated Release Script

The heart of the release process is the `release.sh` script, which is executed by Travis CI after a successful build on the master branch. This script:

1. Configures git with the Travis CI identity
2. Analyzes the commit message for release flags
3. Updates the version based on the flags found
4. Creates flags for NPM and/or GitHub Pages deployment

The release script is automatically triggered when a commit is merged to master, eliminating the need for manual release steps.

Here's a detailed flow of the release script:

```mermaid
flowchart TD
    Start["Start release.sh"] --> ConfigGit["Configure Git"]
    ConfigGit --> ReadMessage["Read last commit message"]
    ReadMessage --> CheckMajor{"Contains [major]?"}
    CheckMajor -->|Yes| SetMajor["Set version=major"]
    CheckMajor -->|No| CheckMinor{"Contains [minor]?"}
    CheckMinor -->|Yes| SetMinor["Set version=minor"]
    CheckMinor -->|No| CheckPatch{"Contains [patch]?"}
    CheckPatch -->|Yes| SetPatch["Set version=patch"]
    
    SetMajor --> VersionDefined{"Version defined?"}
    SetMinor --> VersionDefined
    SetPatch --> VersionDefined
    CheckPatch -->|No| CheckGHPages

    VersionDefined -->|Yes| RunVersioning["Run npm version"]
    RunVersioning --> FlagNPM["Flag for NPM deployment"]
    VersionDefined -->|No| CheckGHPages
    FlagNPM --> CheckGHPages

    CheckGHPages{"Contains [gh-pages]?"} -->|Yes| FlagGHPages["Flag for GitHub Pages deployment"]
    CheckGHPages -->|No| End
    FlagGHPages --> End["End release.sh"]
```

Sources: [tools/release.sh]()

## NPM Deployment

When a version flag (`[major]`, `[minor]`, or `[patch]`) is detected in the commit message, the release script:

1. Updates the version using `npm version`
2. Creates a git tag with the new version
3. Creates a flag file for NPM deployment

Travis CI then uses this flag to decide whether to publish to NPM, using the configured credentials.

Table of NPM deployment configuration:

| Configuration | Value | Description |
|---------------|-------|-------------|
| provider | npm | Specifies NPM as the deployment target |
| cleanup | false | Prevents cleaning up the build directory |
| email | $NPM_EMAIL | Email for NPM authentication |
| api_key | $NPM_API_KEY | API key for NPM authentication |
| condition | -e tmp/flags/npm | Only deploy if the NPM flag exists |

Sources: [.travis.yml:23-30](), [tools/release.sh:28-35]()

## GitHub Pages Deployment

When the `[gh-pages]` flag is detected in the commit message, the release script creates a flag file for GitHub Pages deployment. Travis CI then uses this flag to decide whether to deploy to GitHub Pages.

Table of GitHub Pages deployment configuration:

| Configuration | Value | Description |
|---------------|-------|-------------|
| provider | pages | Specifies GitHub Pages as the deployment target |
| cleanup | false | Prevents cleaning up the build directory |
| github_token | $GITHUB_API_KEY | Token for GitHub authentication |
| condition | -e tmp/flags/gh-pages | Only deploy if the GitHub Pages flag exists |

Sources: [.travis.yml:16-22](), [tools/release.sh:37-43]()

## Changelogs and Release Notes

After a new version is released, you should add release notes to the GitHub tags page. The `changelog.js` script can help generate a list of changes since the last tag:

1. Run the script with the repository URL: `node tools/changelog.js https://github.com/ifrost/afterwriting-labs`
2. A `changelog.txt` file will be generated with all commits since the last tag
3. Use this to update the release notes on GitHub

Format for release notes:
- Title: vX.X.X (DD/MM/YYYY)
- Short description of the release
- List of changes (from changelog.txt)

Sources: [tools/changelog.js](), [docs/process.md:25-28]()

## Hotfix Process

For hotfixes to previous versions when the current master is already ahead:

1. Change `.travis.yml` configuration to allow deployments on all branches
2. Create a hotfix branch, e.g., `hotfix/1.4`
3. Implement the fix on a feature branch or directly on the hotfix branch
4. If using a feature branch, create a PR to merge it to the hotfix branch
5. Merge with the `[patch]` tag in the commit message

This ensures the hotfix is properly versioned and released without affecting the main development line.

Sources: [docs/process.md:29-38]()

## Making an Empty Release

To release the current master version without any code changes, you can create an empty commit with the appropriate flags:

```bash
git commit --allow-empty -m "Release [patch] [gh-pages]"
```

This will trigger the release process based on the flags in the commit message.

Sources: [docs/process.md:23-24]()

---

# Page: CLI

# CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/clients.md
- js/client/client-controller.js
- js/client/config-loader.js
- js/client/options.js
- js/core/controller/pdf-controller.js
- js/utils/courier-prime-font.js
- js/utils/font-utils.js

</details>



This page documents the Command Line Interface (CLI) component of afterwriting-labs, which allows users to generate PDF files from Fountain screenplay files using Node.js. The CLI provides a non-graphical way to access the PDF generation capabilities of afterwriting-labs, making it suitable for automation, batch processing, and server-side use cases.

## Overview

The afterwriting CLI enables scriptwriters and developers to convert Fountain-formatted screenplay files to professionally formatted PDF documents without using the web interface. It supports customization of PDF output through configuration files and command-line options.

### CLI Architecture

```mermaid
graph TD
    subgraph "Entry Point"
        AWC["awc.js"]
    end

    subgraph "Core Components"
        CC["ClientController"]
        OPS["Options"]
        CL["ConfigLoader"]
    end

    subgraph "PDF Generation"
        PC["PDFController"]
        PM["PDFMaker"]
        FP["FountainParser"]
    end

    subgraph "Models"
        SM["ScriptModel"]
        SET["Settings"]
    end

    AWC --> OPS
    AWC --> CC
    CC --> CL
    CC --> PC
    CC --> SM
    CL --> SET
    PC --> PM
    PM --> FP
    FP --> SM
```

Sources: [js/client/client-controller.js](), [js/client/options.js](), [js/client/config-loader.js](), [js/core/controller/pdf-controller.js]()

### CLI Workflow

```mermaid
sequenceDiagram
    participant User
    participant awc as "awc.js"
    participant Options as "Options"
    participant ClientController as "ClientController"
    participant ConfigLoader as "ConfigLoader"
    participant ScriptModel as "ScriptModel"
    participant PDFController as "PDFController"
    participant PDFMaker as "PDFMaker"
    
    User->>awc: Execute with arguments
    awc->>Options: Parse command-line options
    Options->>awc: Return parsed options
    awc->>ClientController: Initialize with options
    ClientController->>ClientController: Read source file
    ClientController->>ConfigLoader: Load configuration
    ConfigLoader->>ClientController: Return configuration
    ClientController->>ScriptModel: Set script text
    ClientController->>PDFController: Generate PDF
    PDFController->>PDFMaker: Create PDF document
    PDFMaker->>ClientController: Return PDF data
    ClientController->>User: Save PDF file
```

Sources: [js/client/client-controller.js:31-68](), [js/client/options.js:8-49](), [js/core/controller/pdf-controller.js:21-56]()

## Installation

The CLI can be installed in two ways:

### Using npm

```
npm install afterwriting -g
```

After installing, you can verify the installation by running:

```
afterwriting --help
```

### From sources

```
git clone https://github.com/ifrost/afterwriting-labs.git
cd afterwriting-labs
npm install
node awc.js --help
```

Sources: [docs/clients.md:5-25]()

## Basic Usage

The most basic usage is to convert a Fountain file to PDF:

```
node awc.js --source screenplay.fountain --pdf screenplay.pdf
```

If you only want to specify the input file and use the same name (with .pdf extension) for output:

```
node awc.js --source screenplay.fountain --pdf
```

Sources: [docs/clients.md:30-40]()

## Command Line Options

The CLI supports the following command-line options:

| Option | Description | Required |
|--------|-------------|----------|
| `--source` | Fountain screenplay to load | Yes |
| `--pdf` | Output PDF filename | No |
| `--config` | Configuration file | No |
| `--overwrite` | Overwrite existing files | No |
| `--fonts` | Custom font JSON file | No |
| `--setting` | Override config setting (can be used multiple times) | No |

Sources: [js/client/options.js:8-43](), [docs/clients.md:30-55]()

### Option Handling Details

The CLI intelligently handles option values:

1. If `--pdf` is specified without a value, it uses the source filename with a .pdf extension
2. The `--overwrite` flag skips confirmation when overwriting existing files
3. Multiple `--setting` options can be specified to override individual configuration values

Sources: [js/client/options.js:46-54](), [js/client/client-controller.js:90-100]()

## Configuration

You can customize the PDF output using a configuration file specified with the `--config` option. The configuration file should be a JSON file with various formatting options.

### Example Configuration File

```json
{
    "embolden_scene_headers": false,
    "show_page_numbers": true,
    "split_dialogue": true,
    "print_title_page": true,
    "print_profile": "a4",
    "double_space_between_scenes": false,
    "print_sections": false,
    "print_synopsis": false,
    "print_actions": true,
    "print_headers": true,
    "print_dialogues": true,
    "number_sections": false,
    "use_dual_dialogue": true,
    "print_notes": false,
    "print_header": "",
    "print_footer": "",
    "print_watermark": "",
    "scenes_numbers": "none",
    "each_scene_on_new_page": false
}
```

Sources: [docs/clients.md:56-78]()

### Configuration Options

The configuration supports numerous options to control the PDF output format. Key options include:

| Option | Values | Description |
|--------|--------|-------------|
| embolden_scene_headers | true/false | Bold scene headers |
| show_page_numbers | true/false | Show page numbers |
| split_dialogue | true/false | Split dialogue between pages |
| print_title_page | true/false | Include title page |
| print_profile | "a4"/"usletter" | Paper size |
| print_header | string | Text to put at top of page |
| print_footer | string | Text to put at bottom of page |
| print_watermark | string | Watermark text |
| scenes_numbers | "none"/"left"/"right"/"both" | Scene number position |
| font_family | "Courier", "CourierPrime", etc. | Font to use |

Sources: [docs/clients.md:80-103](), [js/core/controller/pdf-controller.js:33-52]()

### Overriding Configuration Options

You can override individual configuration options using the `--setting` parameter:

```
node awc.js --source screenplay.fountain --pdf --config config.json --setting print_title_page=false --setting scenes_numbers=both
```

The format is `--setting NAME=VALUE`, and you can specify multiple settings.

Sources: [docs/clients.md:107-110](), [js/client/config-loader.js:6-29]()

## Advanced Features

### Snippets

Snippets allow you to define reusable text blocks in your configuration file. When you use a snippet in your script, it will be replaced with the specified text.

```json
{
    "snippets": {
        "protagonist": "$bond.last",
        "antagonist": "Dr. Julius No",
        "location": "room",
        "bond": {
            "first": "James",
            "last": "Bond",
            "name": "$bond.first $bond.last"
        }
    }
}
```

In your script, you can use snippets with:
- `$snippet` - snippet as defined
- `$SNIPPET` - uppercase
- `$Snippet` - capitalized

Sources: [docs/clients.md:114-202]()

### Custom Fonts

You can use custom fonts with the CLI:

1. Generate a font JS file:

```
afterwriting-fonts --regular MyFontRegular.ttf --italic MyFontItalic.ttf --bold MyFontBold.ttf --bolditalic MyFontBoldItalic.ttf --output my-font.js
```

2. Use the font file with the `--fonts` parameter:

```
node awc.js --source screenplay.fountain --pdf --fonts ./my-font.js
```

Sources: [docs/clients.md:205-222](), [js/client/client-controller.js:48-58]()

## Implementation Details

### Core Components

The CLI implementation consists of several key components:

1. **Options** - Parses command-line arguments using the `stdio` package
2. **ClientController** - Coordinates the overall process
3. **ConfigLoader** - Handles loading and merging configuration
4. **PDFController** - Manages PDF generation

Sources: [js/client/options.js](), [js/client/client-controller.js](), [js/client/config-loader.js](), [js/core/controller/pdf-controller.js]()

### File Processing Flow

When you run the CLI, the following steps take place:

1. The command-line arguments are parsed by the Options module
2. The ClientController reads the source script file
3. The ConfigLoader loads and processes configuration
4. The Settings model is updated with configuration values
5. The script text is set in the ScriptModel
6. The PDFController generates the PDF using the current settings and script
7. The resulting PDF is saved to the specified output file

Sources: [js/client/client-controller.js:31-68]()

### Configuration Loading Process

The ConfigLoader handles merging configuration from multiple sources:

1. Default values in the Settings model
2. Configuration file specified by `--config`
3. Individual overrides specified by `--setting` parameters

When processing overrides, it handles nested properties using dot notation (e.g., `parent.child.property=value`).

Sources: [js/client/config-loader.js:6-53]()

## Common Use Cases

### Basic PDF Generation

```
node awc.js --source screenplay.fountain --pdf screenplay.pdf
```

### PDF Generation with Custom Settings

```
node awc.js --source screenplay.fountain --pdf --setting print_profile=usletter --setting scenes_numbers=both
```

### Batch Processing Multiple Scripts

```bash
for script in *.fountain; do
  node awc.js --source "$script" --pdf --overwrite
done
```

## Troubleshooting

Common issues and solutions:

1. **File already exists**: Use the `--overwrite` flag to skip confirmation
2. **Cannot open script file**: Verify the file path and permissions
3. **Custom font issues**: Monospaced fonts are recommended for best results
4. **FDX files**: Direct conversion from FDX files does not work via CLI (use the web app instead)

Sources: [docs/clients.md:224-227]()

## Related Pages

For information about the PDF generation engine used by the CLI, see [PDF Generation](#3.2).

For details about the Fountain parser that processes screenplay files, see [Fountain Parser](#3.1).

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- awc.js
- docs/clients.md
- js/client/awrequire.js
- js/client/client-controller.js
- js/client/config-loader.js
- js/client/options.js
- js/core/controller/pdf-controller.js
- js/utils/courier-prime-font.js
- js/utils/font-utils.js
- js/utils/fountain/preprocessor.js

</details>



This document describes the Command Line Interface (CLI) functionality in the afterwriting-labs project, which allows users to convert Fountain screenplay files to properly formatted PDF documents from the command line.

For information about configuration options, see [Configuration](#6.2).

## Overview

The afterwriting CLI tool (`awc.js`) provides a streamlined way to generate industry-standard screenplay PDFs from Fountain-formatted text files. It's designed for users who prefer command-line tools or need to integrate screenplay generation into automated workflows.

```mermaid
graph TD
    subgraph "Command Flow"
        A["User input"] --> B["Parse CLI options"]
        B --> C["Load script from file"]
        C --> D["Load configuration"]
        D --> E["Generate PDF"]
    end
```

Sources: [awc.js:1-21](), [js/client/client-controller.js:31-68]()

## Installation

### Using npm

```
npm install afterwriting -g
afterwriting --help
```

### From source

```
cd afterwriting-labs
npm install
node awc.js --help
```

Sources: [docs/clients.md:11-25]()

## Basic Usage

The CLI's primary function is to convert a Fountain screenplay file to PDF:

```
node awc.js --source my_draft.fountain --pdf screenplay.pdf
```

If the only difference in file names is the extension, you can simply use:

```
node awc.js --source screenplay.fountain --pdf
```

This will create a file named `screenplay.pdf`.

### Force Overwriting

To automatically overwrite existing PDF files without confirmation:

```
node awc.js --source screenplay.fountain --pdf --overwrite
```

Sources: [docs/clients.md:27-46](), [js/client/client-controller.js:40-68]()

## Architecture

The CLI functionality is implemented through several key components that work together to process command-line arguments, load and parse screenplay files, and generate PDFs.

```mermaid
graph TD
    subgraph "Entry Points"
        CLI["awc.js (CLI Entry)"]
    end

    subgraph "Client Components"
        ClientController["ClientController"]
        Options["Options (CLI args parser)"]
        ConfigLoader["ConfigLoader"]
    end

    subgraph "Core Components"
        PdfController["PdfController"]
        ScriptModel["ScriptModel"]
        Settings["Settings"]
    end

    subgraph "PDF Generation"
        PdfMaker["pdfmaker.get_pdf()"]
        FountainParser["Fountain Parser"]
    end

    CLI --> ClientController
    ClientController --> Options
    ClientController --> ConfigLoader
    ClientController --> PdfController
    ClientController --> ScriptModel
    PdfController --> PdfMaker
    PdfController --> Settings
    ScriptModel --> FountainParser
```

### Component Roles

| Component | Description |
|-----------|-------------|
| `awc.js` | Entry point that bootstraps the CLI application |
| `ClientController` | Orchestrates the entire process, from reading files to generating PDFs |
| `Options` | Parses and validates command-line arguments |
| `ConfigLoader` | Loads and processes configuration from files or command-line overrides |
| `PdfController` | Handles the PDF generation process |
| `ScriptModel` | Manages the screenplay data and its parsed representation |

Sources: [awc.js:1-21](), [js/client/client-controller.js:1-103](), [js/client/options.js:1-57](), [js/client/config-loader.js:1-57](), [js/core/controller/pdf-controller.js:1-71]()

## Command Flow

The process flow for generating a PDF through the CLI follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "awc.js"
    participant Controller as "ClientController"
    participant Options
    participant ConfigLoader
    participant ScriptModel
    participant PdfController
    
    User->>CLI: Run with arguments
    CLI->>Controller: Bootstrap and initialize
    Controller->>Options: Parse arguments
    Controller->>ConfigLoader: Load configuration
    Controller->>Controller: Read source file
    Controller->>ScriptModel: Set screenplay text
    Controller->>Controller: Validate PDF output
    Controller->>PdfController: Generate PDF
    PdfController->>User: Save PDF file
```

1. The user runs the CLI with command-line arguments
2. The CLI bootstraps the application and initializes the ClientController
3. Options are parsed and validated
4. Configuration is loaded from file and/or command-line overrides
5. The source screenplay file is read
6. The screenplay text is set in the ScriptModel
7. PDF output is validated (checks if file exists, etc.)
8. The PdfController generates the PDF with the configured settings
9. The PDF is saved to the specified location

Sources: [js/client/client-controller.js:31-68](), [js/client/client-controller.js:71-101]()

## Command-Line Options

The CLI supports the following command-line options:

| Option | Description | Example |
|--------|-------------|---------|
| `--source` | Fountain screenplay to load | `--source screenplay.fountain` |
| `--pdf` | Output PDF filename | `--pdf output.pdf` |
| `--config` | Configuration file | `--config config.json` |
| `--overwrite` | Overwrite existing files | `--overwrite` |
| `--fonts` | Custom font file | `--fonts my-font.js` |
| `--setting` | Override individual config settings | `--setting print_title_page=false` |

Sources: [js/client/options.js:7-42](), [docs/clients.md:27-46]()

## Configuration

You can customize the PDF output using a configuration file:

```
node awc.js --source screenplay.fountain --pdf --config config.json
```

The configuration file should be in JSON format with various options that control the PDF generation. You can also override specific settings directly on the command line:

```
node awc.js --source screenplay.fountain --pdf --config config.json --setting print_title_page=false
```

Sources: [docs/clients.md:47-56](), [js/client/config-loader.js:1-57]()

## Advanced Features

### Snippets

Snippets allow you to define reusable text elements in your configuration that can be referenced in your screenplay with a `$` prefix:

```json
{
    "snippets": {
        "protagonist": "Bond",
        "antagonist": "Dr. Julius No"
    }
}
```

In your screenplay, you can reference these snippets:

```
INT. ROOM - DAY

$PROTAGONIST enters the room. $Antagonist attacks him.
```

This will render as:

```
INT. ROOM - DAY

BOND enters the room. Dr. Julius No attacks him.
```

You can also use nested snippets for more complex structures:

```json
{
    "snippets": {
        "bond": {
            "first": "James",
            "last": "Bond",
            "name": "$bond.first $bond.last"
        }
    }
}
```

Sources: [docs/clients.md:112-202](), [js/utils/fountain/preprocessor.js:1-54]()

### Custom Fonts

You can use custom fonts by generating a font file and passing it to the CLI:

1. Generate the font file:

```
afterwriting-fonts --regular MyFontRegular.ttf --output my-font.js
```

2. Use the font file:

```
node awc.js --source screenplay.fountain --pdf --fonts ./my-font.js
```

The CLI will load the custom font and use it for PDF generation.

Sources: [docs/clients.md:205-222](), [js/client/client-controller.js:47-59]()

## Implementation Details

The CLI implementation is built on a component architecture using dependency injection. The key components include:

1. **Entry Point (`awc.js`)**: Bootstraps the application
2. **Client Controller**: Manages the overall process flow
3. **Options Parser**: Handles command-line arguments
4. **Config Loader**: Processes configuration from files and overrides
5. **PDF Controller**: Generates PDFs using the script model and settings
6. **Script Model**: Represents the screenplay data

When generating a PDF, the CLI:

1. Reads the input file using Node.js `fs` module
2. Loads and processes the configuration
3. Validates the output location
4. Sets up custom fonts if specified
5. Invokes the PDF generation process
6. Saves the output to the specified location

Sources: [awc.js:1-21](), [js/client/client-controller.js:1-103](), [js/core/controller/pdf-controller.js:1-71]()

## Known Issues

* Converting directly from .fdx files doesn't work (use the web-based app to convert from FinalDraft)

Sources: [docs/clients.md:224-227]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/clients.md
- js/client/client-controller.js
- js/client/config-loader.js
- js/client/options.js
- js/core/controller/pdf-controller.js
- js/core/model/script-model.js
- js/core/model/settings.js
- js/plugin/io/controller/save-controller.js
- js/utils/courier-prime-font.js
- js/utils/font-utils.js

</details>



This page documents the configuration system in afterwriting-labs, explaining how screenplay settings are managed, stored, and applied throughout the application. Configuration options primarily affect PDF generation, screenplay parsing, and application behavior.

For information about using the command-line interface, see [Command Line Interface](#6.1).

## Configuration Overview

The configuration system allows customization of various aspects of the application through several methods:

```mermaid
graph TD
    subgraph "Configuration Sources"
        CF["Config File (.json)"]
        CO["Command Line Overrides<br>--setting NAME=VALUE"]
        D["Default Settings"]
    end
    
    subgraph "Configuration Processing"
        CL["Config Loader"]
        SM["Settings Model"]
    end
    
    subgraph "Feature Modules"
        PDF["PDF Generation"]
        SCRIPT["Script Processing"]
        UI["User Interface"]
        STORAGE["Storage Options"]
    end
    
    CF --> CL
    CO --> CL
    CL --> SM
    D --> SM
    SM --> PDF
    SM --> SCRIPT
    SM --> UI
    SM --> STORAGE
```

Sources:
- [js/client/config-loader.js]()
- [js/core/model/settings.js]()
- [js/client/client-controller.js]()

## Configuration File Format

Configuration is stored in a JSON file with various options for customizing PDF generation and application behavior. Here's an example of a typical configuration file:

```json
{
    "embolden_scene_headers": false,
    "show_page_numbers": true,
    "split_dialogue": true,
    "print_title_page": true,
    "print_profile": "a4",
    "double_space_between_scenes": false,
    "print_sections": false,
    "print_synopsis": false,
    "print_actions": true,
    "print_headers": true,
    "print_dialogues": true,
    "number_sections": false,
    "use_dual_dialogue": true,
    "print_notes": false,
    "print_header": "",
    "print_footer": "",
    "print_watermark": "",
    "scenes_numbers": "none",
    "each_scene_on_new_page": false
}
```

Sources:
- [docs/clients.md:55-78]()

## Configuration Categories

The configuration options are organized into several functional categories:

```mermaid
graph TD
    Config["Configuration Options"]
    Parser["Parser Settings"]
    Liner["Liner Settings"]
    PDF["PDF Settings"]
    App["App Settings"]
    Snippets["Snippets"]
    
    Config --> Parser
    Config --> Liner
    Config --> PDF
    Config --> App
    Config --> Snippets
    
    Parser --> ParserDetails["double_space_between_scenes<br>print_headers<br>print_actions<br>etc."]
    Liner --> LinerDetails["text_more<br>text_contd<br>split_dialogue"]
    PDF --> PDFDetails["font_family<br>print_profile<br>embolden_scene_headers<br>etc."]
    App --> AppDetails["show_background_image<br>load_last_opened<br>night_mode<br>etc."]
    Snippets --> SnippetsDetails["Custom text replacements<br>Hierarchical organization"]
```

Sources:
- [js/core/model/settings.js:19-198]()
- [docs/clients.md:80-103]()

### Parser Settings

These settings control how the application parses and interprets fountain screenplay files:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| double_space_between_scenes | boolean | false | Adds an extra line break between scenes |
| use_dual_dialogue | boolean | true | Enables/disables dual dialogue formatting |
| each_scene_on_new_page | boolean | false | Starts each scene on a new page |
| print_sections | boolean | false | Prints sections (marked with #) |
| print_synopsis | boolean | false | Prints synopsis (marked with =) |
| print_actions | boolean | true | Prints action blocks |
| print_headers | boolean | true | Prints scene headers |
| print_dialogues | boolean | true | Prints dialogues |
| print_notes | boolean | false | Prints notes |
| merge_empty_lines | boolean | true | Merges multiple empty lines into one |

Sources:
- [js/core/model/settings.js:19-63]()
- [js/core/model/settings.js:195-198]()
- [docs/clients.md:80-102]()

### Liner Settings

These settings control how the application formats dialogue and text:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| text_more | string | "(MORE)" | Text displayed when dialogue continues to the next page |
| text_contd | string | "(CONT'D)" | Text displayed when dialogue continues after an action |
| split_dialogue | boolean | true | Whether to split dialogue between pages or not |

Sources:
- [js/core/model/settings.js:66-79]()
- [docs/clients.md:86]()

### PDF Settings

These settings control PDF generation:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| font_family | string | "CourierPrime" | Font used in the PDF |
| print_profile | string | "a4" | Paper size ("a4" or "usletter") |
| embolden_scene_headers | boolean | false | Make scene headers bold |
| underline_scene_headers | boolean | false | Underline scene headers |
| show_page_numbers | boolean | true | Display page numbers |
| print_title_page | boolean | true | Include title page |
| text_scene_continued | string | "CONTINUED" | Text shown for continued scenes |
| number_sections | boolean | false | Auto-number sections |
| print_header | string | "" | Text to put on top of the page |
| print_footer | string | "" | Text to put on bottom of the page |
| print_watermark | string | "" | Watermark text |
| scenes_numbers | string | "none" | Side of auto-numbering scenes ("none", "left", "right", "both") |
| scene_continuation_top | boolean | false | Show scene continuation at the top of pages |
| scene_continuation_bottom | boolean | false | Show scene continuation at the bottom of pages |

Sources:
- [js/core/model/settings.js:82-151]()
- [docs/clients.md:84-102]()

### App Settings

These settings control the application's behavior:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| show_background_image | boolean | true | Display background image in the app |
| load_last_opened | boolean | false | Load the last opened file on startup |
| night_mode | boolean | false | Enable dark theme |
| use_print_settings_for_stats | boolean | true | Use print settings when calculating statistics |
| cloud_lazy_loading | boolean | false | Enable lazy loading for cloud storage |
| pdfjs_viewer | boolean | false | Use PDF.js for preview |
| stats_keep_last_scene_time | boolean | true | Include last scene in time statistics |
| stats_who_with_who_max | number | 10 | Maximum characters in character interaction chart |

Sources:
- [js/core/model/settings.js:154-198]()

## Configuration Methods

### Using a Configuration File

To apply a configuration file with the command-line interface:

```
node awc.js --source screenplay.fountain --pdf --config config.json
```

Sources:
- [docs/clients.md:49-51]()
- [js/client/client-controller.js:39-41]()

### Command-line Overrides

You can override specific settings without editing the configuration file by using the `--setting` parameter:

```
node awc.js --source screenplay.fountain --pdf --config config.json --setting print_title_page=false --setting scenes_numbers=both
```

This allows overriding individual settings or providing settings when not using a configuration file.

Sources:
- [docs/clients.md:108-110]()
- [js/client/options.js:36-40]()
- [js/client/config-loader.js:6-29]()

### Configuration Loading Process

The configuration loading process follows these steps:

```mermaid
sequenceDiagram
    participant CLI as "CLI/User"
    participant CL as "ConfigLoader"
    participant S as "Settings"
    participant CC as "ClientController"
    
    CLI->>CC: Run with options
    CC->>CL: loadFromFile(configFile, overrides)
    CL->>CL: Read config file (if provided)
    CL->>CL: Parse JSON
    CL->>CL: Apply overrides
    CL-->>CC: Return config object
    CC->>S: fromJSON(config)
    S->>S: Apply configuration
    CC->>CC: Continue processing
```

Sources:
- [js/client/config-loader.js:30-53]()
- [js/client/client-controller.js:39-42]()
- [js/core/model/settings.js:220-230]()

## Snippets

Snippets are a powerful feature that allow you to define reusable text tokens in your configuration. When these tokens appear in your screenplay prefixed with a `$` sign, they get replaced with their defined values.

### Basic Snippets

Basic snippets are simple key-value pairs:

```json
{
    "snippets": {
        "protagonist": "James Bond",
        "antagonist": "Dr. Julius No"
    }
}
```

In your screenplay, you can use them like this:

```
INT. ROOM - DAY

$protagonist enters the room. $antagonist attacks him.
```

This will be rendered as:

```
INT. ROOM - DAY

James Bond enters the room. Dr. Julius No attacks him.
```

### Text Formatting with Snippets

You can control the formatting of snippets:

- `$snippet` - snippet injected as defined in the config
- `$SNIPPET` - upper cased snippet
- `$Snippet` - capitalized snippet

For example:

```
$protagonist walks in. $PROTAGONIST shouts. $Protagonist sits down.
```

Will be rendered as:

```
James Bond walks in. JAMES BOND shouts. James bond sits down.
```

### Hierarchical Snippets

Snippets can be organized hierarchically and reference other snippets:

```json
{
    "snippets": {
        "bond": {
            "first": "James",
            "last": "Bond",
            "name": "$bond.first $bond.last"
        }
    }
}
```

This can be used as:

```
$bond.name introduces himself: "The name's $bond.last, $bond.name."
```

Which renders as:

```
James Bond introduces himself: "The name's Bond, James Bond."
```

Sources:
- [docs/clients.md:112-202]()
- [js/core/model/settings.js:12-14]()
- [js/core/model/script-model.js:92]()

## Custom Fonts

Custom fonts can be used in PDF generation:

1. First, generate a font configuration file:

```
afterwriting-fonts --regular MyFontRegular.ttf --italic MyFontItalic.ttf --bold MyFontBold.ttf --bolditalic MyFontBoldItalic.ttf --output my-font.js
```

2. Then use the font file with the CLI:

```
node awc.js --source screenplay.fountain --pdf --fonts ./my-font.js
```

Note: Monospaced fonts are recommended for proper screenplay formatting.

Sources:
- [docs/clients.md:205-222]()
- [js/client/client-controller.js:48-58]()
- [js/core/controller/pdf-controller.js:24-30]()

## Configuration Flow in PDF Generation

When generating PDFs, the configuration flows through several components:

```mermaid
graph TD
    subgraph "Configuration Input"
        CF["Config File (.json)"]
        CO["Command Line Overrides"]
        DS["Default Settings"]
    end
    
    subgraph "Configuration Processing"
        CL["ConfigLoader<br>js/client/config-loader.js"]
        SM["Settings<br>js/core/model/settings.js"]
    end
    
    subgraph "PDF Generation"
        PC["PdfController<br>js/core/controller/pdf-controller.js"]
        F["Font Loaders"]
        PM["PDF Maker<br>utils/pdfmaker.js"]
        SP["Script Parser"]
    end
    
    CF --> CL
    CO --> CL
    CL --> SM
    DS --> SM
    
    SM --"print settings"--> PC
    SM --"font settings"--> F
    F --> PC
    PC --> PM
    SM --"parser settings"--> SP
    SP --> PM
```

The PdfController receives the configuration from the Settings model and applies it to the PDF generation process, including selecting the appropriate font, page size, and formatting options.

Sources:
- [js/core/controller/pdf-controller.js:21-55]()
- [js/client/client-controller.js:60-63]()
- [js/core/model/settings.js:232-246]()

---

# Page: Privacy and Legal

# Privacy and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- js/core/controller/google-analytics-monitor.js
- js/plugin/info/view/info-view-presenter.js
- js/plugin/info/view/info.hbs
- privacy.html

</details>



This document outlines the privacy policy and legal aspects of the 'afterwriting-labs application, including how user data is handled, what information is collected, and the third-party services integrated with the application. For information about using the command-line interface, see [CLI](#6).

## Overview

'Afterwriting is designed with privacy in mind. It functions primarily as a client-side application, processing screenplay files directly in the browser without sending them to external servers. This section describes the privacy measures, data handling practices, and legal considerations of the application.

Sources: [privacy.html:1-62]()

## Data Collection and Usage

### Client-Side Processing

'Afterwriting is a front-end only application that processes screenplay files entirely in the browser. This architectural choice provides several privacy benefits:

```mermaid
flowchart TD
    subgraph "User Device"
        UserFiles["User's Screenplay Files"]
        Browser["Browser Runtime"]
        LocalStorage["Local Storage"]
    end
    
    subgraph "Third-Party Services (Optional)"
        Dropbox["Dropbox Storage"]
        GoogleDrive["Google Drive Storage"]
        Analytics["Google Analytics"]
    end
    
    UserFiles --> Browser
    Browser --> LocalStorage
    Browser -- "Optional User-Initiated Storage" --> Dropbox
    Browser -- "Optional User-Initiated Storage" --> GoogleDrive
    Browser -- "Anonymous Usage Data" --> Analytics
```

Key privacy features:
- Screenplay content never leaves the user's device unless explicitly saved to a third-party service
- No server-side processing of screenplay content
- No user account system or personal data collection
- No database storage of user content

Sources: [privacy.html:37-41]()

### Third-Party Integrations

While the core application processes data locally, users can choose to save their screenplays to third-party storage providers:

1. **Dropbox Integration**: Users can manually save to and load files from their Dropbox accounts
2. **Google Drive Integration**: Users can manually save to and load files from their Google Drive accounts

When using these services, users should be aware that their data handling is governed by the respective privacy policies of these providers.

```mermaid
flowchart LR
    subgraph "User Flow"
        Start["Start Writing"] --> Edit["Edit Screenplay"]
        Edit --> LocalSave["Save Locally"]
        Edit --> CloudSave["Save to Cloud"]
    end
    
    subgraph "Data Storage Options"
        LocalSave --> Browser["Browser Storage"]
        CloudSave --> DropboxStorage["Dropbox"]
        CloudSave --> GDriveStorage["Google Drive"]
    end
    
    Browser --> NoDataLeaves["No Data Leaves Device"]
    DropboxStorage --> ThirdPartyPolicy["Third-Party Privacy Policy Applies"]
    GDriveStorage --> ThirdPartyPolicy
```

Sources: [privacy.html:37-51]()

### Analytics Implementation

The application uses Google Analytics to collect anonymous usage data. The analytics tracking is implemented in the `GoogleAnalyticsMonitor` class, which is only activated when the application is running in a web browser (not in the offline mode or file protocol).

```mermaid
sequenceDiagram
    participant User as "User"
    participant App as "'afterwriting App"
    participant GAMonitor as "GoogleAnalyticsMonitor"
    participant GA as "Google Analytics"
    
    User->>App: Perform action
    App->>GAMonitor: track(category, action, label)
    Note over GAMonitor: Only active when not in file:// protocol
    alt Analytics Loaded
        GAMonitor->>GA: Send event data
    else Analytics Not Loaded
        GAMonitor-->>App: Event not sent
    end
```

The analytics implementation:
- Is disabled when using the offline version of the application
- Only tracks general usage patterns, not screenplay content
- Uses standard Google Analytics event tracking with category, action, and label parameters

Sources: [js/core/controller/google-analytics-monitor.js:1-44]()

## User Rights and Control

### Offline Usage

Users have the option to use 'afterwriting completely offline by:
1. Downloading the offline version (afterwriting.zip)
2. Unzipping the package
3. Opening the afterwriting.html file locally

When using the offline version, no internet connection is required, and no data is sent outside the user's device, including analytics tracking.

Sources: [js/plugin/info/view/info.hbs:4-10](), [js/core/controller/google-analytics-monitor.js:14-30]()

### Data Control

Users maintain complete control over their screenplay data:

1. **Local Storage**: Data is saved only in the browser's local storage by default
2. **Third-Party Storage**: Explicitly initiated by user actions
3. **No Server Storage**: The application does not maintain its own database of user scripts

```mermaid
flowchart TD
    subgraph "User Control"
        UserDecision["User Decision Points"]
        CreateContent["Create Content"]
        SaveOptions["Save Options"]
    end
    
    subgraph "Storage Options"
        LocalFilesystem["Local Filesystem"]
        BrowserStorage["Browser Storage"]
        ThirdParty["Third-Party Storage"]
    end
    
    UserDecision --> CreateContent
    CreateContent --> SaveOptions
    SaveOptions --> LocalFilesystem
    SaveOptions --> BrowserStorage
    SaveOptions --> ThirdParty
    
    ThirdParty --> UserConsent["Requires Explicit User Consent"]
```

Sources: [privacy.html:37-41]()

## Privacy Policy Details

### Policy Scope

The privacy policy of 'afterwriting covers:
1. How the application handles user data
2. What third-party services are used
3. What information might be collected during application usage

### Third-Party Privacy Policies

When using integrated third-party services, users are subject to their respective privacy policies:

| Service | Purpose | Privacy Policy Link |
|---------|---------|---------------------|
| Google Analytics | Usage tracking | https://policies.google.com/privacy |
| Google Drive | File storage (optional) | https://policies.google.com/privacy |
| Dropbox | File storage (optional) | https://www.dropbox.com/privacy |

Sources: [privacy.html:45-51]()

## Legal Information

### Licensing

'Afterwriting is provided as an Open Source application under the MIT license by Piotr Jamróz. The application is offered at no cost and with all the freedoms and limitations specified in the MIT license.

### Acknowledgments

The application uses various third-party libraries and resources, each with their own licensing terms:

- Font libraries (Day Roman, Courier Prime)
- JavaScript libraries (Fountain.js, FileSaver.js, PDFKit, etc.)
- Sample scripts for demonstration purposes

A comprehensive list of acknowledgments is available in the information section of the application.

Sources: [js/plugin/info/view/info.hbs:25-63](), [privacy.html:29-31]()

## Contact Information

For questions or concerns regarding privacy and legal matters:

- Email: contact@afterwriting.com or pm.jamroz@gmail.com
- Twitter: @afterwriting
- Blog: blog.afterwriting.com

Sources: [privacy.html:56-59](), [js/plugin/info/view/info.hbs:16-23]()

## Data Flow Architecture

The following diagram illustrates how data flows through the system, highlighting the privacy-focused design:

```mermaid
flowchart TD
    subgraph "User Interface"
        Editor["Editor Plugin"]
        Preview["Preview Plugin"]
        Stats["Stats Plugin"]
    end
    
    subgraph "Core Data Processing"
        ScriptModel["Script Model"]
        FountainParser["Fountain Parser"]
        PdfMaker["PDF Maker"]
    end
    
    subgraph "Storage Options"
        LocalIO["Local Storage"]
        DropboxIO["Dropbox Integration"]
        GDriveIO["Google Drive Integration"]
    end
    
    subgraph "Analytics"
        GAMonitor["GoogleAnalyticsMonitor"]
    end
    
    Editor -->|"Update script content"| ScriptModel
    ScriptModel -->|"Parse content"| FountainParser
    FountainParser -->|"Return parsed structure"| ScriptModel
    ScriptModel -->|"Generate PDF"| PdfMaker
    PdfMaker -->|"Show preview"| Preview
    ScriptModel -->|"Calculate statistics"| Stats
    
    ScriptModel -.->|"Save (user-initiated)"| LocalIO
    ScriptModel -.->|"Save (user-initiated)"| DropboxIO
    ScriptModel -.->|"Save (user-initiated)"| GDriveIO
    
    Editor -.->|"Track usage events"| GAMonitor
    Preview -.->|"Track usage events"| GAMonitor
    Stats -.->|"Track usage events"| GAMonitor
    
    classDef storageClass stroke-dasharray: 5 5;
    class DropboxIO,GDriveIO storageClass;
```

This diagram illustrates:
1. How script content stays within the client-side application
2. The optional nature of third-party storage integrations (shown with dashed lines)
3. The separation between content processing and analytics tracking

Sources: [privacy.html:37-41](), [js/core/controller/google-analytics-monitor.js:1-44]()