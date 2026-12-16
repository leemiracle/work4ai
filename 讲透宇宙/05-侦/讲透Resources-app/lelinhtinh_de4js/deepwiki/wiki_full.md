# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This document provides step-by-step instructions for installing, configuring, and running de4js in your local environment. It covers both Docker-based and native local development setups, and walks through basic usage to help you start deobfuscating JavaScript code.

For comprehensive usage instructions and advanced features, see [User Guide](#3). For development and contribution workflows, see [Development](#5).

## Prerequisites

Before installing de4js, ensure your system meets the following requirements:

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| **Node.js & npm** | Latest stable version | JavaScript package management and Workbox CLI |
| **Ruby** | 2.1.0 or higher | Jekyll static site generator |
| **Git** | Any recent version | Source code management |
| **Docker** (optional) | Latest stable | Containerized development environment |

### System-Specific Dependencies

For Ubuntu/Debian systems, install additional development libraries:
```bash
sudo apt install ruby-dev zlib1g-dev
```

Sources: [README.md:57-62]()

## Installation Methods

de4js supports two primary installation approaches: Docker-based (recommended for quick setup) and native local development (recommended for contributors).

### Installation Flow Overview

```mermaid
graph TB
    Start["Getting Started"] --> Choice{"Choose Installation Method"}
    
    Choice --> Docker["Docker Installation"]
    Choice --> Local["Local Development"]
    
    Docker --> DockerClone["git clone repository"]
    DockerClone --> DockerCompose["docker-compose up"]
    DockerCompose --> DockerReady["Access http://localhost:4000/de4js/"]
    
    Local --> LocalClone["git clone repository"]
    LocalClone --> RubyCheck{"Ruby 2.1+ installed?"}
    RubyCheck -->|No| InstallRuby["Install Ruby"]
    RubyCheck -->|Yes| BundlerInstall["gem install bundler"]
    InstallRuby --> BundlerInstall
    BundlerInstall --> BundleInstall["bundle install"]
    BundleInstall --> NPMInstall["npm install workbox-cli -g"]
    NPMInstall --> LocalReady["npm start"]
    LocalReady --> LocalAccess["Access http://localhost:4000/de4js/"]
    
    DockerReady --> Usage["Basic Usage"]
    LocalAccess --> Usage
```

Sources: [README.md:39-92](), [docker-compose.yml:1-14]()

### Docker Installation (Recommended)

Docker provides the fastest way to get de4js running with minimal system configuration.

#### Quick Start with Docker

```bash
git clone https://github.com/lelinhtinh/de4js.git
cd de4js
docker-compose up
```

The application will be available at `http://localhost:4000/de4js/`.

#### Docker Configuration

The Docker setup uses environment variables for port configuration:

| Variable | Default | Purpose |
|----------|---------|---------|
| `APP_PORT` | 4000 | Main application port |
| `WATCH_PORT` | 35729 | Live reload port |
| `CONFIG` | `_config.yml,_config_development.yml` | Jekyll configuration files |

Create a `.env` file based on [.env.example:1-3]() to customize these settings.

#### Docker Development Commands

```bash
# Attach to running container
docker exec -it de4js_app bash

# Build static site inside container
docker exec -it de4js_app bundle exec jekyll build
```

Sources: [docker-compose.yml:1-14](), [Dockerfile:1-13](), [.env.example:1-3]()

### Local Development Installation

For active development or when Docker is not available, install de4js natively.

#### Step-by-Step Local Setup

1. **Clone Repository**
   ```bash
   git clone https://github.com/lelinhtinh/de4js.git
   cd de4js
   ```

2. **Install Ruby Dependencies**
   ```bash
   gem install bundler
   bundle install
   ```

3. **Install Node.js Dependencies**
   ```bash
   npm install workbox-cli --global
   ```

4. **Handle Platform-Specific Issues**
   
   On Windows 10, fix EventMachine C extension:
   ```bash
   gem uninstall eventmachine
   gem install eventmachine --platform ruby
   ```

Sources: [README.md:50-78]()

## Starting the Application

### Development Server Startup

de4js provides multiple npm scripts for different development scenarios:

```mermaid
graph LR
    NPMScripts["package.json scripts"] --> Build["npm run build"]
    NPMScripts --> Start["npm start"] 
    NPMScripts --> Watch["npm run watch"]
    
    Build --> JekyllBuild["bundle exec jekyll build"]
    JekyllBuild --> WorkboxGenerate["workbox generateSW workbox-config.js"]
    
    Start --> JekyllServe["bundle exec jekyll serve --watch"]
    
    Watch --> JekyllLiveReload["bundle exec jekyll serve --watch --livereload"]
    JekyllLiveReload --> ConfigDev["_config.yml + _config_development.yml"]
    
    JekyllServe --> LocalServer["http://localhost:4000/de4js/"]
    JekyllLiveReload --> LocalServerLR["http://localhost:4000/de4js/ (with live reload)"]
```

#### Available Commands

| Command | Purpose | Configuration |
|---------|---------|---------------|
| `npm start` | Basic development server | Uses `_config.yml` |
| `npm run watch` | Development with live reload | Uses `_config.yml` + `_config_development.yml` |
| `npm run build` | Production build | Generates static site + service worker |

#### Verification

After starting the server, verify the installation by:

1. Navigate to `http://localhost:4000/de4js/`
2. Confirm the interface loads with syntax highlighting
3. Test basic functionality by pasting simple JavaScript code
4. Verify the "Format" feature works for code beautification

Sources: [package.json:6-11]()

## Basic Usage Workflow

### Application Architecture Overview

```mermaid
graph TB
    subgraph "User Interface"
        TextArea["Code Input Textarea"]
        MethodSelect["Deobfuscation Method Selector"]
        OptionsPanel["Options Panel"]
        OutputArea["Formatted Output Area"]
    end
    
    subgraph "Core Processing"
        MainJS["main.js - Application Controller"]
        AutoDetect["Automatic Method Detection"]
        WorkerDecode["worker/decode.js"]
        WorkerFormat["worker/format.js"]
    end
    
    subgraph "Deobfuscation Methods"
        ObfuscatorIO["lib/obfuscatorio.js"]
        ArrayDecode["lib/arraydecode.js"]
        CleanSource["lib/cleansource.js"]
        Utils["lib/utils.js"]
    end
    
    subgraph "External Libraries"
        JSBeautify["js-beautify"]
        HighlightJS["highlight.js"]
    end
    
    TextArea --> MainJS
    MethodSelect --> MainJS
    OptionsPanel --> MainJS
    
    MainJS --> AutoDetect
    MainJS --> WorkerDecode
    WorkerDecode --> ObfuscatorIO
    WorkerDecode --> ArrayDecode
    WorkerDecode --> CleanSource
    
    ObfuscatorIO --> Utils
    ArrayDecode --> Utils
    CleanSource --> Utils
    
    WorkerDecode --> WorkerFormat
    WorkerFormat --> JSBeautify
    WorkerFormat --> HighlightJS
    WorkerFormat --> OutputArea
```

### First Usage Steps

1. **Input JavaScript Code**
   - Paste obfuscated code into the main textarea
   - Upload a `.js` file using the file input
   - Drag and drop files onto the interface

2. **Select Deobfuscation Method**
   - Use "Auto" for automatic detection
   - Choose specific methods like "Obfuscator.io", "Array", or "Eval"
   - Configure additional options as needed

3. **Process and Review Output**
   - Click the appropriate action button
   - Review the deobfuscated code in the output area
   - Use syntax highlighting to verify code structure

4. **Export Results**
   - Copy formatted code to clipboard
   - Download results as a file

Sources: [main.js](), [worker/decode.js](), [worker/format.js]()

## Configuration Options

### Method Configuration

de4js loads deobfuscation methods and options from YAML configuration files:

- `_data/methods.yml` - Available deobfuscation algorithms
- `_data/options.yml` - UI options and settings

### Service Worker Configuration

The Progressive Web App features are configured through:

- `workbox-config.js` - Service worker generation settings
- `sw.js` - Runtime caching and offline functionality

### Jekyll Configuration

Static site generation is controlled by:

- `_config.yml` - Production configuration
- `_config_development.yml` - Development overrides

Sources: [package.json:7-8](), [_data/methods.yml](), [_data/options.yml]()

## Browser Extension Integration

For enhanced functionality with unreadable/minified code, install the de4js helper userscript:

- **OpenUserJS**: Available at OpenUserJS.org
- **GreasyFork**: Available at GreasyFork.org  
- **Direct Install**: Available at the GitHub repository

The userscript enables integration with JS Nice for variable name prediction and code readability improvements.

**Note**: The helper extension requires an active internet connection and does not work offline.

Sources: [README.md:7-17]()

## Next Steps

After successfully installing and verifying de4js:

- **For general usage**: Proceed to [User Guide](#3) for comprehensive feature documentation
- **For development**: See [Development](#5) for build system details and contribution guidelines
- **For advanced configuration**: Refer to [Configuration](#6) for detailed customization options
- **For browser extension setup**: See [Browser Extension](#7) for enhanced functionality

The application is now ready for JavaScript deobfuscation tasks across the supported formats including Obfuscator.io, JSFuck, Packer, and many other common obfuscation methods.

Sources: [README.md:19-38]()

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_data/methods.yml](_data/methods.yml)
- [_data/options.yml](_data/options.yml)
- [_layouts/default.html](_layouts/default.html)
- [worker/format.js](worker/format.js)

</details>



This document provides a comprehensive guide to using the de4js web interface for JavaScript deobfuscation. It covers all input methods, deobfuscation techniques, configuration options, and output features available through the browser-based application.

For information about setting up a development environment or contributing to the project, see [Development](#5). For technical details about the underlying deobfuscation algorithms, see [Deobfuscation Engine](#4.2).

## Input Methods

The de4js interface provides three distinct methods for inputting JavaScript code that needs to be deobfuscated, accessible through a tabbed interface.

### Direct Text Input

The primary input method allows direct pasting or typing of JavaScript code into a textarea element.

```mermaid
graph LR
    UserInput["User pastes/types code"] --> TextArea["#input textarea"]
    TextArea --> ContentString["#contentString tab-content"]
    ContentString --> ProcessingPipeline["Main processing pipeline"]
```

**UI Elements:**
- **Element ID**: `input` - Main textarea for code input
- **Container**: `contentString` - Tab content wrapper for string input
- **Placeholder**: "Paste code here..." to guide users

Sources: [_layouts/default.html:59-61]()

### Local File Upload

Users can upload JavaScript files from their local filesystem using a file input with drag-and-drop support.

```mermaid
graph TD
    FileInput["#file input[type=file]"] --> FileLabel["Custom file input label"]
    FileInput --> AcceptFilter["accept='text/javascript,text/plain'"]
    FileProcessing["File processing logic"] --> FileNameDisplay["#fileName span"]
    FileProcessing --> RenderLocal["#renderLocal pre element"]
    RenderLocal --> ProcessingPipeline["Main processing pipeline"]
```

**UI Elements:**
- **Element ID**: `file` - Hidden file input element
- **Label**: Custom styled label with "Choose a file…" text
- **Display**: `fileName` span shows selected filename
- **Preview**: `renderLocal` pre element displays file contents

Sources: [_layouts/default.html:62-71]()

### Remote File Fetching

The application can fetch JavaScript files from remote URLs, with CORS considerations clearly indicated to users.

```mermaid
graph LR
    URLForm["#formRemove form"] --> URLInput["#urlRemove input[type=url]"]
    URLInput --> SubmitButton["#submitRemove button"]
    SubmitButton --> CORSCheck["Access-Control-Allow-Origin validation"]
    CORSCheck --> RenderRemove["#renderRemove pre element"]
    RenderRemove --> ProcessingPipeline["Main processing pipeline"]
```

**UI Elements:**
- **Form ID**: `formRemove` - Form wrapper for URL submission
- **Input ID**: `urlRemove` - URL input field with validation
- **Submit ID**: `submitRemove` - Form submission button
- **Warning**: CORS header requirement notification

Sources: [_layouts/default.html:72-79]()

## Deobfuscation Methods

The application supports multiple deobfuscation techniques, each targeting specific obfuscation patterns commonly found in JavaScript code.

### Available Methods

The deobfuscation methods are configured through radio buttons, allowing selection of one method per operation:

| Method Key | Display Name | Purpose |
|------------|--------------|---------|
| `evalencode` | Eval | Handles eval-based obfuscation |
| `arrayencode` | Array | Decodes array-based encoding schemes |
| `obfuscatorio` | Obfuscator IO | Specifically targets Obfuscator.io output |
| `_numberencode` | _Number | Processes number-based encoding |
| `jsfuck` | JSFuck | Decodes JSFuck obfuscation |
| `jjencode` | JJencode | Handles JJencode format |
| `aaencode` | AAencode | Processes AAencode obfuscation |
| `urlencode` | URLencode | Decodes URL-encoded JavaScript |
| `p_a_c_k_e_r` | Packer | Unpacks Dean Edwards' Packer |
| `javascriptobfuscator` | JS Obfuscator | General JavaScript obfuscator handling |
| `myobfuscate` | My Obfuscate | Specific obfuscator pattern |
| `wiseeval` | Wise Eval | Wise-based eval patterns |
| `wisefunction` | Wise Function | Wise-based function patterns |
| `cleansource` | Clean Source | General code cleaning |

```mermaid
graph TB
    RadioButtons["Radio button group name='encode'"] --> NoneOption["#none - No processing"]
    RadioButtons --> MethodOptions["Method-specific radio buttons"]
    MethodOptions --> EvalEncode["#evalencode"]
    MethodOptions --> ArrayEncode["#arrayencode"]
    MethodOptions --> ObfuscatorIO["#obfuscatorio"]
    MethodOptions --> JSFuck["#jsfuck"]
    MethodOptions --> Packer["#p_a_c_k_e_r"]
    MethodOptions --> CleanSource["#cleansource"]
    MethodOptions --> Others["...other methods"]
    RadioButtons --> NicifyOption["#nicify - External integration"]
```

### Auto Detection

The application provides an automatic detection feature that attempts to identify the obfuscation method:

- **Button ID**: `auto` - Triggers automatic deobfuscation
- **Functionality**: Analyzes input patterns to select appropriate method

Sources: [_layouts/default.html:85-96](), [_data/methods.yml:1-29]()

## Configuration Options

Processing behavior can be customized through checkbox options that modify how the deobfuscation and formatting is performed.

### Available Options

| Option Key | Display Name | Default | Description |
|------------|--------------|---------|-------------|
| `lineNumbers` | Line numbers | false | Adds line numbers to output |
| `formatCode` | Format Code | true | Applies code beautification |
| `_unescape` | Unescape strings | false | Processes escaped string literals |
| `methodChain` | Recover object-path | true | Reconstructs object property chains |
| `calc` | Execute expression | false | Evaluates mathematical expressions |
| `strMerge` | Merge strings | true | Combines concatenated strings |
| `removeGrouping` | Remove grouping | false | Removes unnecessary parentheses |

```mermaid
graph LR
    OptionsForm["form[name='de4js']"] --> CheckboxGroup["Checkbox options"]
    CheckboxGroup --> LineNumbers["#lineNumbers checkbox"]
    CheckboxGroup --> FormatCode["#formatCode checkbox"]
    CheckboxGroup --> Unescape["#_unescape checkbox"]
    CheckboxGroup --> MethodChain["#methodChain checkbox"]
    CheckboxGroup --> Calc["#calc checkbox"]
    CheckboxGroup --> StrMerge["#strMerge checkbox"]
    CheckboxGroup --> RemoveGrouping["#removeGrouping checkbox"]
    
    FormatWorker["worker/format.js"] --> FormatCode
    FormatWorker --> LineNumbers
```

Sources: [_layouts/default.html:97-104](), [_data/options.yml:1-22]()

## Processing and Output

Once input is provided and options are configured, the application processes the code and displays results with multiple output options.

### Processing Controls

```mermaid
graph LR
    ClearButton["#clear button[type=reset]"] --> ClearAction["Reset all inputs and options"]
    AutoButton["#auto button[type=button]"] --> AutoDecode["Automatic method detection and processing"]
    AutoDecode --> WorkerProcessing["Background worker processing"]
    WorkerProcessing --> OutputDisplay["Result display"]
```

### Output Display and Controls

The processed results are displayed with syntax highlighting and multiple interaction options:

```mermaid
graph TB
    ViewWrap["div.view-wrap"] --> ViewControl["div.view-control"]
    ViewControl --> CopyButton["#copyjs - Copy to clipboard"]
    ViewControl --> DownloadLink["#download - Download as result.js"]
    ViewControl --> PreviewLink["#preview - Open in new tab"]
    
    ViewWrap --> ReadableTextarea["#readable textarea"]
    ViewWrap --> HighlightedView["#view pre.hljs"]
    
    FormatWorker["worker/format.js"] --> BeautifyProcess["js_beautify formatting"]
    FormatWorker --> HighlightProcess["highlight.js syntax highlighting"]
    BeautifyProcess --> ReadableTextarea
    HighlightProcess --> HighlightedView
```

**Output Elements:**
- **Textarea ID**: `readable` - Plain text output for editing
- **Highlighted View**: `view` - Syntax-highlighted display using highlight.js
- **Copy Button**: `copyjs` - Uses clipboard.js for copying
- **Download Link**: `download` - Downloads as "result.js" file
- **Preview Link**: `preview` - Opens result in new browser tab

Sources: [_layouts/default.html:116-132](), [worker/format.js:24-62]()

### Background Processing

Code formatting and syntax highlighting occur in a dedicated web worker to maintain UI responsiveness:

```mermaid
graph TD
    MainThread["Main UI thread"] --> FormatWorker["worker/format.js"]
    FormatWorker --> JSBeautify["third_party/js-beautify/beautify.min.js"]
    FormatWorker --> HighlightJS["third_party/highlight-js/highlight.min.js"]
    
    FormatWorker --> ConditionalFormatting["if options.formatCode"]
    ConditionalFormatting --> BeautifyConfig["js_beautify configuration"]
    BeautifyConfig --> UnescapeStrings["unescape_strings: true"]
    BeautifyConfig --> JSLintHappy["jslint_happy: true"]
    
    FormatWorker --> LineNumbering["if options.lineNumbers"]
    LineNumbering --> CodeWrapping["Wrap lines in <code> tags"]
```

The worker processes code in stages:
1. **Initial Response**: Raw formatted code without highlighting
2. **Final Response**: Syntax-highlighted code with optional line numbers

Sources: [worker/format.js:12-63]()

## Enhanced Features

### Progressive Web App Support

The application includes service worker functionality for offline usage and improved performance in production environments.

### Clipboard Integration

Copy functionality is implemented using the clipboard.js library, providing reliable cross-browser clipboard access.

### External Integration

The "Unreadable" option (`nicify`) provides integration with external deobfuscation services, requiring the helper userscript for full functionality.

Sources: [_layouts/default.html:152-182]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_layouts/default.html](_layouts/default.html)
- [lib/arraydecode.js](lib/arraydecode.js)
- [lib/cleansource.js](lib/cleansource.js)
- [lib/obfuscatorio.js](lib/obfuscatorio.js)
- [lib/utils.js](lib/utils.js)
- [main.js](main.js)
- [worker/decode.js](worker/decode.js)

</details>



This document provides a comprehensive overview of the de4js system architecture, detailing how the core components interact to provide JavaScript deobfuscation functionality. It covers the overall system design, key architectural patterns, and data flow through the application.

For specific implementation details of the web interface, see [Web Interface](#4.1). For detailed documentation of deobfuscation algorithms, see [Deobfuscation Engine](#4.2). For Progressive Web App features including service workers, see [Progressive Web App Features](#4.3).

## System Overview

The de4js architecture follows a layered design with clear separation between the user interface, application logic, and processing engines. The system is built as a client-side web application with background processing capabilities.

### System Layers

```mermaid
graph TB
    subgraph "Presentation Layer"
        HTML["default.html<br/>Main UI Template"]
        CSS["style.scss<br/>Styling System"]
        UI_Controls["UI Controls<br/>Tabs, Forms, Buttons"]
    end
    
    subgraph "Application Layer"
        MainJS["main.js<br/>Application Controller"]
        EventHandlers["Event Handlers<br/>Input Processing"]
        StateManager["State Management<br/>Options & Configuration"]
    end
    
    subgraph "Processing Layer"
        DecodeWorker["worker/decode.js<br/>Deobfuscation Worker"]
        FormatWorker["worker/format.js<br/>Formatting Worker"]
        AlgorithmRouter["Algorithm Router<br/>Method Selection"]
    end
    
    subgraph "Core Engine Layer"
        Utils["lib/utils.js<br/>Utility Functions"]
        ObfuscatorIO["lib/obfuscatorio.js<br/>Obfuscator.io Decoder"]
        ArrayDecode["lib/arraydecode.js<br/>Array Decoder"]
        CleanSource["lib/cleansource.js<br/>Code Cleaner"]
        ThirdParty["Third-party Decoders<br/>AAencode, JSFuck, etc."]
    end
    
    HTML --> MainJS
    CSS --> HTML
    UI_Controls --> MainJS
    MainJS --> EventHandlers
    MainJS --> StateManager
    MainJS --> DecodeWorker
    MainJS --> FormatWorker
    DecodeWorker --> AlgorithmRouter
    FormatWorker --> Utils
    AlgorithmRouter --> Utils
    AlgorithmRouter --> ObfuscatorIO
    AlgorithmRouter --> ArrayDecode
    AlgorithmRouter --> CleanSource
    AlgorithmRouter --> ThirdParty
```

**Sources:** [_layouts/default.html:1-185](), [main.js:1-473](), [worker/decode.js:1-93](), [lib/utils.js:1-61]()

### Core Application Controller

The `main.js` file serves as the central application controller, orchestrating all user interactions and system operations. Key controller functions include:

| Function | Purpose | Location |
|----------|---------|----------|
| `decode()` | Main deobfuscation orchestrator | [main.js:241-277]() |
| `format()` | Code formatting coordinator | [main.js:178-202]() |
| `detect()` | Automatic obfuscation detection | [main.js:203-240]() |
| `uploadFile()` | File input handler | [main.js:286-313]() |
| `startEffect()` / `stopEffect()` | UI state management | [main.js:109-129]() |

**Sources:** [main.js:14-473]()

## Data Flow Architecture

The system processes input through a well-defined pipeline that supports multiple input sources and produces formatted, highlighted output.

### Input to Output Flow

```mermaid
graph LR
    subgraph "Input Sources"
        TextInput["input.oninput<br/>Direct Text Entry"]
        FileUpload["file.onchange<br/>Local File Upload"]
        URLFetch["formRemove.onsubmit<br/>Remote URL Fetch"]
        DragDrop["document.ondrop<br/>Drag & Drop"]
    end
    
    subgraph "Processing Pipeline"
        MainController["main.js decode()<br/>Central Orchestrator"]
        AutoDetect["detect() function<br/>Pattern Recognition"]
        WorkerDispatch["Worker Dispatch<br/>Background Processing"]
    end
    
    subgraph "Worker Processing"
        DecodeWorker["worker/decode.js<br/>Algorithm Execution"]
        AlgorithmSelection["methods[packer]()<br/>Algorithm Router"]
        CoreAlgorithms["Core Deobfuscation<br/>ObfuscatorIO, ArrayDecode, etc."]
    end
    
    subgraph "Output Generation"
        FormatWorker["worker/format.js<br/>Code Formatting"]
        Highlighting["highlight.js<br/>Syntax Highlighting"]
        UIUpdate["DOM Updates<br/>view.innerHTML"]
    end
    
    TextInput --> MainController
    FileUpload --> MainController
    URLFetch --> MainController
    DragDrop --> MainController
    
    MainController --> AutoDetect
    MainController --> WorkerDispatch
    AutoDetect --> WorkerDispatch
    
    WorkerDispatch --> DecodeWorker
    DecodeWorker --> AlgorithmSelection
    AlgorithmSelection --> CoreAlgorithms
    
    CoreAlgorithms --> FormatWorker
    FormatWorker --> Highlighting
    Highlighting --> UIUpdate
```

**Sources:** [main.js:315-473](), [worker/decode.js:15-93](), [main.js:178-202]()

### Configuration and Options Flow

The system uses a configuration-driven approach for managing deobfuscation options and method selection:

```mermaid
graph TB
    subgraph "Configuration Sources"
        MethodsYML["_data/methods.yml<br/>Available Methods"]
        OptionsYML["_data/options.yml<br/>Processing Options"]
        FormInputs["HTML Form Inputs<br/>User Selections"]
    end
    
    subgraph "Configuration Processing"
        TemplateEngine["Jekyll Template Engine<br/>Static Generation"]
        OptionsArray["options Array<br/>Runtime Configuration"]
        MethodSelection["form.encode.value<br/>Method Selection"]
    end
    
    subgraph "Algorithm Application"
        WorkerMessage["postMessage()<br/>Worker Communication"]
        AlgorithmExecution["Algorithm Execution<br/>With Options"]
        ResultProcessing["Result Processing<br/>Applied Options"]
    end
    
    MethodsYML --> TemplateEngine
    OptionsYML --> TemplateEngine
    TemplateEngine --> FormInputs
    FormInputs --> OptionsArray
    FormInputs --> MethodSelection
    
    OptionsArray --> WorkerMessage
    MethodSelection --> WorkerMessage
    WorkerMessage --> AlgorithmExecution
    AlgorithmExecution --> ResultProcessing
```

**Sources:** [_layouts/default.html:87-103](), [main.js:116-119](), [worker/decode.js:20-22]()

## Core Component Interactions

### Web Worker Communication Pattern

The application uses Web Workers to prevent UI blocking during intensive deobfuscation operations:

```mermaid
graph LR
    subgraph "Main Thread"
        MainJS["main.js<br/>UI Controller"]
        UIState["UI State Management<br/>startEffect/stopEffect"]
        EventLoop["Event Loop<br/>User Interactions"]
    end
    
    subgraph "Decode Worker Thread"
        DecodeWorker["worker/decode.js<br/>Background Processing"]
        ImportScripts["importScripts()<br/>Dynamic Loading"]
        AlgorithmExec["Algorithm Execution<br/>CPU Intensive"]
    end
    
    subgraph "Format Worker Thread"
        FormatWorker["worker/format.js<br/>Background Formatting"]
        JSBeautify["js-beautify<br/>Code Formatting"]
        HighlightJS["highlight.js<br/>Syntax Highlighting"]
    end
    
    MainJS -->|"postMessage(source, packer, options)"| DecodeWorker
    DecodeWorker -->|"importScripts(libs)"| ImportScripts
    ImportScripts --> AlgorithmExec
    AlgorithmExec -->|"postMessage(result)"| MainJS
    
    MainJS -->|"postMessage(source, options)"| FormatWorker
    FormatWorker --> JSBeautify
    JSBeautify --> HighlightJS
    HighlightJS -->|"postMessage(formatted)"| MainJS
    
    MainJS --> UIState
    UIState --> EventLoop
```

**Sources:** [main.js:254-276](), [main.js:181-201](), [worker/decode.js:15-93]()

### Deobfuscation Algorithm Integration

The system integrates multiple deobfuscation algorithms through a unified interface:

```mermaid
graph TB
    subgraph "Algorithm Dispatcher"
        MethodsMap["methods Object<br/>Algorithm Registry"]
        DynamicImport["importScripts()<br/>On-demand Loading"]
        ErrorHandling["try/catch<br/>Error Management"]
    end
    
    subgraph "Core Algorithms"
        ObfuscatorIO["ObfuscatorIO()<br/>obfuscatorio.js"]
        ArrayDecode["ArrayDecode()<br/>arraydecode.js"]
        CleanSource["CleanSource()<br/>cleansource.js"]
        EvalDecode["EvalDecode()<br/>evaldecode.js"]
    end
    
    subgraph "Third-party Algorithms"
        AADecode["AADecode.decode()<br/>aadecode.js"]
        JJDecode["JJdecode.decode()<br/>jjdecode.js"]
        JSFuckDecode["JSFuckDecode()<br/>jsfuckdecode.js"]
        P_A_C_K_E_R["P_A_C_K_E_R.unpack()<br/>p_a_c_k_e_r_unpacker.js"]
    end
    
    subgraph "Utility Layer"
        Utils["utils Object<br/>Common Functions"]
        StringWrap["strWrap()<br/>Quote Selection"]
        EscapeRegExp["escapeRegExp()<br/>String Escaping"]
        CalcHex["calcHex()<br/>Hex Calculation"]
    end
    
    MethodsMap --> DynamicImport
    DynamicImport --> ObfuscatorIO
    DynamicImport --> ArrayDecode
    DynamicImport --> CleanSource
    DynamicImport --> EvalDecode
    DynamicImport --> AADecode
    DynamicImport --> JJDecode
    DynamicImport --> JSFuckDecode
    DynamicImport --> P_A_C_K_E_R
    
    ObfuscatorIO --> Utils
    ArrayDecode --> Utils
    CleanSource --> Utils
    Utils --> StringWrap
    Utils --> EscapeRegExp
    Utils --> CalcHex
    
    ErrorHandling --> MethodsMap
```

**Sources:** [worker/decode.js:23-84](), [lib/utils.js:3-60](), [lib/obfuscatorio.js:1-189](), [lib/arraydecode.js:1-30](), [lib/cleansource.js:1-23]()

## Key Architectural Patterns

### Event-Driven Architecture

The application uses an event-driven pattern for handling user interactions and system state changes:

| Event Type | Handler Location | Purpose |
|------------|------------------|---------|
| `input.oninput` | [main.js:315-318]() | Text input processing |
| `form.addEventListener('change')` | [main.js:320-321]() | Method selection |
| `file.onchange` | [main.js:384-386]() | File upload handling |
| `document.ondrop` | [main.js:396-403]() | Drag and drop processing |
| `worker.addEventListener('message')` | [main.js:183-193](), [main.js:256-267]() | Worker communication |

### Modular Algorithm Architecture

Each deobfuscation algorithm follows a consistent interface pattern:

```mermaid
graph LR
    subgraph "Algorithm Interface"
        FunctionSignature["Function(source, options)<br/>Standard Signature"]
        DetectionPattern["Detection Logic<br/>Pattern Matching"]
        ProcessingLogic["Core Processing<br/>Algorithm Implementation"]
        UtilityIntegration["Utils Integration<br/>Common Operations"]
    end
    
    subgraph "Algorithm Examples"
        ObfuscatorIOImpl["ObfuscatorIO(source, options)<br/>Function Definition"]
        ArrayDecodeImpl["ArrayDecode(source, options)<br/>Function Definition"]
        CleanSourceImpl["CleanSource(source, options)<br/>Function Definition"]
    end
    
    FunctionSignature --> ObfuscatorIOImpl
    FunctionSignature --> ArrayDecodeImpl
    FunctionSignature --> CleanSourceImpl
    
    DetectionPattern --> ProcessingLogic
    ProcessingLogic --> UtilityIntegration
```

**Sources:** [lib/obfuscatorio.js:3-28](), [lib/arraydecode.js:3-7](), [lib/cleansource.js:3-4]()

### Progressive Enhancement Pattern

The system is designed with progressive enhancement, where core functionality works in all environments with additional features available in supporting environments:

- **Base Functionality**: Direct text input and basic deobfuscation
- **Enhanced Features**: File upload, drag-and-drop, remote URL fetching
- **Offline Capabilities**: Service worker integration (covered in [Progressive Web App Features](#4.3))
- **Advanced Integration**: Browser extension support for jsnice.org

**Sources:** [main.js:62-72](), [_layouts/default.html:155-182]()

---

# Page: Web Interface

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_includes/highlight-js/styles/hljs-theme.css](_includes/highlight-js/styles/hljs-theme.css)
- [_layouts/default.html](_layouts/default.html)
- [assets/css/style.scss](assets/css/style.scss)
- [main.js](main.js)
- [worker/decode.js](worker/decode.js)

</details>



This document covers the frontend user interface of the de4js JavaScript deobfuscator, including the HTML structure, user interaction handling, input processing, and client-side application orchestration. The web interface serves as the primary point of interaction for users to input obfuscated JavaScript code and configure deobfuscation options.

For information about the underlying deobfuscation algorithms, see [Deobfuscation Engine](#4.2). For details about the Progressive Web App implementation including service workers and caching, see [Progressive Web App Features](#4.3).

## UI Architecture Overview

The web interface follows a single-page application architecture with tabbed input methods, real-time processing, and integrated output management. The interface is built using vanilla JavaScript without frameworks, emphasizing performance and minimal dependencies.

### Main UI Components

```mermaid
graph TB
    subgraph "HTML Template"
        DefaultLayout["default.html<br/>Main page template"]
        Header["header section<br/>Site title and navigation"]
        MainContent["main_content section<br/>Primary interface area"]
        Footer["footer section<br/>Credits and sponsors"]
    end
    
    subgraph "Input Interface"
        TabControl["Tab system<br/>String/Local/Remote"]
        StringInput["input textarea<br/>Direct text entry"]
        FileInput["file input<br/>Local file upload"]
        URLInput["urlRemove input<br/>Remote file fetch"]
    end
    
    subgraph "Configuration"
        MethodsWrap["methods-wrap<br/>Radio buttons for algorithms"]
        OptionsWrap["options-wrap<br/>Checkboxes for settings"]
        ConfigForm["de4js form<br/>Configuration container"]
    end
    
    subgraph "Control Interface"
        ClearBtn["clear button<br/>Reset interface"]
        AutoBtn["auto button<br/>Auto-detection trigger"]
        CopyBtn["copyjs button<br/>Copy to clipboard"]
        DownloadBtn["download link<br/>File download"]
        PreviewBtn["preview link<br/>External preview"]
    end
    
    subgraph "Output Display"
        ViewWrap["view-wrap<br/>Output container"]
        ViewElement["view pre<br/>Highlighted result"]
        ReadableElement["readable textarea<br/>Plain text result"]
    end
    
    DefaultLayout --> Header
    DefaultLayout --> MainContent
    DefaultLayout --> Footer
    
    MainContent --> TabControl
    MainContent --> ConfigForm
    MainContent --> ViewWrap
    
    TabControl --> StringInput
    TabControl --> FileInput
    TabControl --> URLInput
    
    ConfigForm --> MethodsWrap
    ConfigForm --> OptionsWrap
    
    ViewWrap --> ViewElement
    ViewWrap --> ReadableElement
    ViewWrap --> CopyBtn
    ViewWrap --> DownloadBtn
    ViewWrap --> PreviewBtn
```

Sources: [_layouts/default.html:50-133](), [assets/css/style.scss:25-451]()

### Application State Management

```mermaid
graph LR
    subgraph "Global Variables"
        TempVar["temp variable<br/>Current source code"]
        PackerVar["packer variable<br/>Selected algorithm"]
        IsAutoVar["isAuto variable<br/>Auto-detection flag"]
        OptionsVar["options object<br/>Configuration state"]
    end
    
    subgraph "DOM References"
        InputRef["input element<br/>Main textarea"]
        ViewRef["view element<br/>Output display"]
        FormRef["form reference<br/>Configuration form"]
        EncodeRef["encode elements<br/>Method radio buttons"]
    end
    
    subgraph "Worker Instances"
        WorkerFormat["workerFormat<br/>Formatting worker"]
        WorkerDecode["workerDecode<br/>Decoding worker"]
    end
    
    subgraph "State Functions"
        StartEffect["startEffect()<br/>Begin processing"]
        StopEffect["stopEffect()<br/>End processing"]
        UpdateStatus["updateOnlineStatus()<br/>Network state"]
        DisableAll["disableAll()<br/>UI state control"]
    end
    
    TempVar --> StartEffect
    PackerVar --> WorkerDecode
    IsAutoVar --> StartEffect
    OptionsVar --> WorkerFormat
    
    InputRef --> TempVar
    ViewRef --> StopEffect
    FormRef --> OptionsVar
    EncodeRef --> PackerVar
    
    StartEffect --> DisableAll
    StopEffect --> DisableAll
    UpdateStatus --> DisableAll
```

Sources: [main.js:74-129](), [main.js:92-129]()

## Input Handling System

The interface supports three primary input methods through a tabbed interface, each with specific handling logic and validation.

### Input Method Architecture

```mermaid
graph TB
    subgraph "Tab Control System"
        TabClick["tab click handler<br/>wrapper.addEventListener"]
        TabActive["active tab state<br/>.tab.active class"]
        ContentShow["content visibility<br/>.tab-content.show"]
    end
    
    subgraph "String Input"
        InputElement["input textarea<br/>id='input'"]
        InputHandler["input.oninput<br/>Real-time processing"]
        TempUpdate["temp variable<br/>Source code storage"]
    end
    
    subgraph "File Input"
        FileElement["file input<br/>id='file'"]
        FileHandler["file.onchange<br/>File selection"]
        ParseFile["parseFile()<br/>Chunked reading"]
        FileValidation["MIME type check<br/>JavaScript validation"]
        DragDrop["drag/drop handlers<br/>ondrop/ondragover"]
    end
    
    subgraph "Remote Input"
        URLElement["urlRemove input<br/>URL entry"]
        FormSubmit["formRemove.onsubmit<br/>Fetch handling"]
        FetchAPI["fetch() API<br/>Remote retrieval"]
        CORSValidation["CORS validation<br/>Header checks"]
    end
    
    TabClick --> TabActive
    TabActive --> ContentShow
    
    InputElement --> InputHandler
    InputHandler --> TempUpdate
    
    FileElement --> FileHandler
    FileHandler --> ParseFile
    ParseFile --> FileValidation
    DragDrop --> FileHandler
    
    URLElement --> FormSubmit
    FormSubmit --> FetchAPI
    FetchAPI --> CORSValidation
    
    TempUpdate --> DecodeFunction["decode()<br/>Processing trigger"]
    FileValidation --> DecodeFunction
    CORSValidation --> DecodeFunction
```

Sources: [main.js:371-382](), [main.js:315-318](), [main.js:384-387](), [main.js:435-467]()

### File Processing Pipeline

The file upload system uses chunked reading to handle large files efficiently while providing real-time feedback.

```mermaid
sequenceDiagram
    participant User
    participant FileInput["file input"]
    participant ParseFile["parseFile()"]
    participant FileReader["FileReader"]
    participant Fragment["DocumentFragment"]
    participant UI["renderLocal"]
    
    User->>FileInput: Select/drop file
    FileInput->>ParseFile: uploadFile(fileObj)
    ParseFile->>FileReader: Create reader instance
    
    loop Chunk processing
        ParseFile->>FileReader: readAsText(blob)
        FileReader->>ParseFile: onload event
        ParseFile->>Fragment: Append text node
        ParseFile->>UI: Update display
    end
    
    ParseFile->>ParseFile: Check if complete
    alt File complete
        ParseFile->>UI: Final display update
        ParseFile->>FileInput: Reset input value
    end
```

Sources: [main.js:33-60](), [main.js:286-313]()

## Configuration System

The configuration system provides method selection and option configuration through dynamically generated radio buttons and checkboxes based on Jekyll data files.

### Configuration Interface Structure

```mermaid
graph TB
    subgraph "Jekyll Data Integration"
        MethodsData["site.data.methods<br/>Algorithm definitions"]
        OptionsData["site.data.options<br/>Configuration options"]
        JekyllLoop["Jekyll for loops<br/>Template generation"]
    end
    
    subgraph "Method Selection"
        NoneRadio["none radio<br/>Default no processing"]
        MethodRadios["method radios<br/>Algorithm selection"]
        NicifyRadio["nicify radio<br/>External enhancement"]
        MagicRadio["magic-radio class<br/>Styled radio buttons"]
    end
    
    subgraph "Option Configuration"
        OptionCheckboxes["option checkboxes<br/>Feature toggles"]
        MagicCheckbox["magic-checkbox class<br/>Styled checkboxes"]
        OptionsObject["options object<br/>Runtime configuration"]
    end
    
    subgraph "Event Handling"
        ChangeEncode["changeEncode()<br/>Selection handler"]
        FormChange["form change events<br/>Configuration updates"]
        OptionsReduce["Array.reduce()<br/>Options collection"]
    end
    
    MethodsData --> JekyllLoop
    OptionsData --> JekyllLoop
    JekyllLoop --> MethodRadios
    JekyllLoop --> OptionCheckboxes
    
    MethodRadios --> MagicRadio
    OptionCheckboxes --> MagicCheckbox
    
    ChangeEncode --> FormChange
    FormChange --> OptionsReduce
    OptionsReduce --> OptionsObject
```

Sources: [_layouts/default.html:87-90](), [_layouts/default.html:98-102](), [main.js:278-282](), [main.js:116-119]()

### Auto-Detection Logic

The auto-detection system analyzes input code patterns to automatically select appropriate deobfuscation methods.

```mermaid
graph LR
    subgraph "Detection Patterns"
        NumberPattern["Number encode<br/>var _\\d{4} pattern"]
        AAPattern["AAencode<br/>Japanese characters"]
        JJPattern["JJencode<br/>$ object pattern"]
        JSFuckPattern["JSFuck<br/>Bracket/parentheses only"]
        URLPattern["URL encode<br/>%2 sequences"]
        ObfuscatorPattern["Obfuscator.io<br/>0x hex patterns"]
        ArrayPattern["Array encode<br/>var array = [] pattern"]
        WisePattern["WiseLoop<br/>Protected comment"]
        EvalPattern["Eval encode<br/>eval() calls"]
    end
    
    subgraph "Detection Function"
        DetectFunc["detect() function<br/>Pattern matching"]
        RegexTests["Regex testing<br/>Pattern validation"]
        TypeReturn["Type string<br/>Algorithm identifier"]
    end
    
    subgraph "UI Updates"
        RadioUncheck["Uncheck current<br/>Clear selection"]
        RadioSelect["Select detected<br/>Set new method"]
        DecodeCall["decode() call<br/>Process with method"]
    end
    
    NumberPattern --> DetectFunc
    AAPattern --> DetectFunc
    JJPattern --> DetectFunc
    JSFuckPattern --> DetectFunc
    URLPattern --> DetectFunc
    ObfuscatorPattern --> DetectFunc
    ArrayPattern --> DetectFunc
    WisePattern --> DetectFunc
    EvalPattern --> DetectFunc
    
    DetectFunc --> RegexTests
    RegexTests --> TypeReturn
    
    TypeReturn --> RadioUncheck
    RadioUncheck --> RadioSelect
    RadioSelect --> DecodeCall
```

Sources: [main.js:203-240](), [main.js:323-326]()

## Processing Orchestration

The main application controller orchestrates the deobfuscation process through debounced functions and Web Worker coordination.

### Processing Flow Control

```mermaid
sequenceDiagram
    participant Input["User Input"]
    participant MainJS["main.js"]
    participant DecodeWorker["decode worker"]
    participant FormatWorker["format worker"]
    participant UI["UI Display"]
    
    Input->>MainJS: Input change
    MainJS->>MainJS: debounce(250ms)
    MainJS->>MainJS: startEffect()
    MainJS->>DecodeWorker: postMessage({source, packer, options})
    
    alt Successful decode
        DecodeWorker->>MainJS: message(decodedSource)
        MainJS->>MainJS: Update temp variable
        
        alt Auto mode
            MainJS->>MainJS: detect() and decode() again
        else Manual mode
            MainJS->>FormatWorker: postMessage({source, options})
            FormatWorker->>MainJS: message({result, highlight})
            MainJS->>UI: Update view.innerHTML
            MainJS->>MainJS: stopEffect()
        end
    else Decode error
        DecodeWorker->>MainJS: error event
        MainJS->>UI: Display error message
        MainJS->>MainJS: stopEffect()
    end
```

Sources: [main.js:241-277](), [main.js:178-202](), [main.js:109-129]()

### Worker Management

```mermaid
graph TB
    subgraph "Worker Lifecycle"
        WorkerCreate["Worker creation<br/>new Worker() calls"]
        WorkerMessage["Message handling<br/>addEventListener('message')"]
        WorkerError["Error handling<br/>addEventListener('error')"]
        WorkerTerminate["Worker cleanup<br/>terminate() calls"]
    end
    
    subgraph "Decode Worker"
        DecodeInstance["workerDecode<br/>Global instance"]
        DecodeScript["worker/decode.js<br/>Worker script"]
        DecodeMessage["Decode response<br/>Processed source"]
    end
    
    subgraph "Format Worker"
        FormatInstance["workerFormat<br/>Global instance"]
        FormatScript["worker/format.js<br/>Worker script"]
        FormatMessage["Format response<br/>Highlighted HTML"]
    end
    
    subgraph "Clear Function"
        ClearHandler["clear.onclick<br/>Reset handler"]
        WorkerCleanup["Worker termination<br/>Cleanup instances"]
        StateReset["State reset<br/>Variable cleanup"]
    end
    
    WorkerCreate --> DecodeInstance
    WorkerCreate --> FormatInstance
    
    DecodeInstance --> DecodeScript
    FormatInstance --> FormatScript
    
    WorkerMessage --> DecodeMessage
    WorkerMessage --> FormatMessage
    
    ClearHandler --> WorkerCleanup
    WorkerCleanup --> WorkerTerminate
    WorkerTerminate --> StateReset
```

Sources: [main.js:172-173](), [main.js:254-255](), [main.js:354-361]()

## Output Management

The output system provides multiple ways to interact with deobfuscated results including copying, downloading, and external preview.

### Output Control Interface

```mermaid
graph TB
    subgraph "View Elements"
        ViewPre["view pre element<br/>Syntax highlighted display"]
        ReadableTextarea["readable textarea<br/>Plain text version"]
        ViewWrap["view-wrap<br/>Container with controls"]
    end
    
    subgraph "Control Buttons"
        CopyButton["copyjs button<br/>Clipboard integration"]
        DownloadLink["download link<br/>File download"]
        PreviewLink["preview link<br/>External window"]
    end
    
    subgraph "Clipboard Integration"
        ClipboardJS["ClipboardJS library<br/>Copy functionality"]
        CopySuccess["Success feedback<br/>.copied class"]
        CopyError["Error feedback<br/>.selected class"]
        TimeReset["Reset timer<br/>800ms timeout"]
    end
    
    subgraph "File Operations"
        DownloadURL["downloadUrl<br/>Blob URL creation"]
        ExternalURL["externalUrl<br/>Preview URL creation"]
        URLRevoke["URL.revokeObjectURL<br/>Memory cleanup"]
    end
    
    ViewPre --> ViewWrap
    ReadableTextarea --> ViewWrap
    ViewWrap --> CopyButton
    ViewWrap --> DownloadLink
    ViewWrap --> PreviewLink
    
    CopyButton --> ClipboardJS
    ClipboardJS --> CopySuccess
    ClipboardJS --> CopyError
    CopySuccess --> TimeReset
    CopyError --> TimeReset
    
    DownloadLink --> DownloadURL
    PreviewLink --> ExternalURL
    DownloadURL --> URLRevoke
    ExternalURL --> URLRevoke
```

Sources: [main.js:103-107](), [main.js:328-336](), [main.js:160-171](), [main.js:142-159]()

### External Preview Generation

The preview system creates standalone HTML documents with embedded styling for external viewing.

```mermaid
graph LR
    subgraph "Preview Components"
        ExternalStyle["externalStyle<br/>Embedded CSS"]
        SourceContent["Processed source<br/>Highlighted HTML"]
        HTMLTemplate["HTML template<br/>Complete document"]
    end
    
    subgraph "Preview Process"
        PreviewFunc["externalPreview()<br/>Generation function"]
        BlobCreate["Blob creation<br/>HTML document"]
        URLCreate["URL.createObjectURL<br/>Temporary URL"]
        LinkUpdate["preview.href<br/>Link assignment"]
    end
    
    subgraph "Style Integration"
        HLJSTheme["highlight.js theme<br/>Syntax highlighting"]
        LineNumbers["Line numbers<br/>hljs-line-numbers"]
        BaseStyles["Base styles<br/>Layout and colors"]
    end
    
    ExternalStyle --> PreviewFunc
    SourceContent --> PreviewFunc
    PreviewFunc --> HTMLTemplate
    HTMLTemplate --> BlobCreate
    BlobCreate --> URLCreate
    URLCreate --> LinkUpdate
    
    HLJSTheme --> ExternalStyle
    LineNumbers --> ExternalStyle
    BaseStyles --> ExternalStyle
```

Sources: [main.js:139-159](), [_includes/highlight-js/styles/hljs-theme.css:1]()

## User Interaction Patterns

The interface implements several user experience patterns including drag-and-drop, keyboard shortcuts, and responsive feedback.

### Drag and Drop Implementation

```mermaid
graph TB
    subgraph "Drag Events"
        DragOver["document.ondragover<br/>Prevent default"]
        DragEnd["document.ondragend<br/>Cleanup handler"]
        Drop["document.ondrop<br/>File processing"]
        DragEnter["contentLocal.ondragenter<br/>Visual feedback"]
        DragLeave["contentLocal.ondragleave<br/>Feedback removal"]
    end
    
    subgraph "Visual States"
        DropZone["drop-zone class<br/>Initial drop state"]
        DropEnter["drop-enter class<br/>Active drop state"]
        DropContent["Drop file here<br/>CSS content"]
        VisibilityHidden["visibility: hidden<br/>Content hiding"]
    end
    
    subgraph "File Validation"
        TargetCheck["e.target.id check<br/>contentLocal validation"]
        FileAccess["e.dataTransfer.files<br/>File object access"]
        UploadFile["uploadFile()<br/>Processing function"]
    end
    
    subgraph "Cleanup Functions"
        DragEndFunc["dragEnd()<br/>State cleanup"]
        ClassRemoval["classList.remove<br/>State reset"]
        KeyboardEscape["keyup ESC<br/>Cancel operation"]
    end
    
    DragOver --> DropZone
    DragEnter --> DropEnter
    DragLeave --> DropZone
    Drop --> TargetCheck
    
    DropZone --> DropContent
    DropEnter --> DropContent
    DropContent --> VisibilityHidden
    
    TargetCheck --> FileAccess
    FileAccess --> UploadFile
    
    DragEnd --> DragEndFunc
    KeyboardEscape --> DragEndFunc
    DragEndFunc --> ClassRemoval
```

Sources: [main.js:396-433](), [assets/css/style.scss:341-376]()

### Online/Offline State Management

```mermaid
graph LR
    subgraph "Network Events"
        OnlineEvent["window online event<br/>Connection restored"]
        OfflineEvent["window offline event<br/>Connection lost"]
        NavigatorOnline["navigator.onLine<br/>Current status"]
    end
    
    subgraph "UI Updates"
        TitleClass["title.offline class<br/>Visual indicator"]
        URLDisabled["urlRemove.disabled<br/>Input restriction"]
        SubmitDisabled["submitRemove.disabled<br/>Button restriction"]
    end
    
    subgraph "Status Function"
        UpdateStatus["updateOnlineStatus()<br/>State synchronization"]
        ClassToggle["classList operations<br/>Visual updates"]
        ElementDisable["disabled property<br/>Interaction control"]
    end
    
    OnlineEvent --> UpdateStatus
    OfflineEvent --> UpdateStatus
    NavigatorOnline --> UpdateStatus
    
    UpdateStatus --> TitleClass
    UpdateStatus --> URLDisabled
    UpdateStatus --> SubmitDisabled
    
    ClassToggle --> TitleClass
    ElementDisable --> URLDisabled
    ElementDisable --> SubmitDisabled
```

Sources: [main.js:62-72](), [main.js:366-368](), [assets/css/style.scss:428-430]()

---

# Page: Deobfuscation Engine

# Deobfuscation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_data/methods.yml](_data/methods.yml)
- [lib/arraydecode.js](lib/arraydecode.js)
- [lib/cleansource.js](lib/cleansource.js)
- [lib/evaldecode.js](lib/evaldecode.js)
- [lib/jsfuckdecode.js](lib/jsfuckdecode.js)
- [lib/numberdecode.js](lib/numberdecode.js)
- [lib/obfuscatorio.js](lib/obfuscatorio.js)
- [lib/utils.js](lib/utils.js)

</details>



The Deobfuscation Engine forms the core processing system of de4js, implementing a collection of specialized algorithms to reverse various JavaScript obfuscation techniques. This engine operates as a modular pipeline where different deobfuscation methods can be applied individually or in combination to transform obfuscated code back into readable JavaScript.

This documentation covers the engine's architecture, individual algorithms, utility functions, and processing pipeline. For information about how the engine integrates with the web interface, see [Web Interface](#4.1). For details about the Web Workers that execute these algorithms, see [Progressive Web App Features](#4.3).

## Engine Architecture

The deobfuscation engine is structured as a collection of independent algorithms, each targeting specific obfuscation patterns, supported by a comprehensive utility library for common transformations.

```mermaid
graph TB
    subgraph "Algorithm Layer"
        ObfuscatorIO["ObfuscatorIO()<br/>Obfuscator.io patterns"]
        ArrayDecode["ArrayDecode()<br/>Array-based obfuscation"]
        CleanSource["CleanSource()<br/>General code cleaning"]
        EvalDecode["EvalDecode()<br/>Eval-based patterns"]
        NumberDecode["_NumberDecode()<br/>_Number patterns"]
        JSFuckDecode["JSFuckDecode()<br/>JSFuck patterns"]
    end
    
    subgraph "Utility Layer"
        StrWrap["utils.strWrap()<br/>Quote selection"]
        EscapeRegExp["utils.escapeRegExp()<br/>String escaping"]
        CalcHex["utils.calcHex()<br/>Hex calculations"]
        CalcNumber["utils.calcNumber()<br/>Number calculations"]
        StrMerge["utils.strMerge()<br/>String merging"]
        MethodChain["utils.methodChain()<br/>Method call optimization"]
        ToBool["utils.toBool()<br/>Boolean simplification"]
        Unescape["utils._unescape()<br/>Character unescaping"]
    end
    
    subgraph "Configuration"
        MethodsYML["methods.yml<br/>Available algorithms"]
        OptionsConfig["Runtime options<br/>Processing flags"]
    end
    
    ObfuscatorIO --> StrWrap
    ObfuscatorIO --> EscapeRegExp
    ObfuscatorIO --> CalcHex
    ObfuscatorIO --> StrMerge
    
    ArrayDecode --> StrWrap
    ArrayDecode --> EscapeRegExp
    ArrayDecode --> MethodChain
    
    CleanSource --> CalcHex
    CleanSource --> CalcNumber
    CleanSource --> ToBool
    CleanSource --> Unescape
    
    MethodsYML --> ObfuscatorIO
    MethodsYML --> ArrayDecode
    MethodsYML --> CleanSource
    
    OptionsConfig --> ObfuscatorIO
    OptionsConfig --> CleanSource
```

**Sources:** [lib/obfuscatorio.js:1-190](), [lib/arraydecode.js:1-31](), [lib/cleansource.js:1-24](), [lib/utils.js:1-61](), [_data/methods.yml:1-29]()

## Core Processing Pipeline

The engine implements a multi-stage processing pipeline where source code flows through detection, parsing, transformation, and optimization phases.

```mermaid
flowchart TD
    subgraph "Detection Phase"
        DetectPattern["detectPattern RegExp<br/>Pattern matching"]
        SourceMatch["source.match()<br/>Initial detection"]
        PatternValidation["Pattern validation<br/>Confidence scoring"]
    end
    
    subgraph "Parsing Phase"
        FuncDefinerPattern["funcDefinerPattern()<br/>Function definition parsing"]
        GetHeadVar["getHeadVar()<br/>Header/main separation"]
        SplitMultiVar["splitMultiVar()<br/>Multi-variable handling"]
        GetVarDefiner["getVarDefiner()<br/>Variable extraction"]
        GetFuncDefiner["getFuncDefiner()<br/>Function extraction"]
    end
    
    subgraph "Transformation Phase"
        EvalExecution["eval(headCode)<br/>Context establishment"]
        KeyReplacement["detectPattern.replace()<br/>Key substitution"]
        UtilityChain["utils.*()<br/>Code transformations"]
    end
    
    subgraph "Optimization Phase"
        StringMerging["utils.strMerge()<br/>String concatenation"]
        NumberCalc["utils.calcNumber()<br/>Arithmetic evaluation"]
        MethodChaining["utils.methodChain()<br/>Call optimization"]
    end
    
    DetectPattern --> SourceMatch
    SourceMatch --> PatternValidation
    PatternValidation --> FuncDefinerPattern
    
    FuncDefinerPattern --> GetHeadVar
    FuncDefinerPattern --> SplitMultiVar
    SplitMultiVar --> GetVarDefiner
    SplitMultiVar --> GetFuncDefiner
    
    GetHeadVar --> EvalExecution
    EvalExecution --> KeyReplacement
    KeyReplacement --> UtilityChain
    
    UtilityChain --> StringMerging
    StringMerging --> NumberCalc
    NumberCalc --> MethodChaining
```

**Sources:** [lib/obfuscatorio.js:3-28](), [lib/obfuscatorio.js:31-57](), [lib/obfuscatorio.js:59-96](), [lib/obfuscatorio.js:98-122]()

## ObfuscatorIO Algorithm

The `ObfuscatorIO` function handles obfuscation patterns generated by the Obfuscator.io tool, which typically involves function-based string encoding with hexadecimal or escaped character patterns.

### Detection and Parsing

The algorithm uses a specific pattern to identify obfuscated function calls:

| Component | Pattern | Purpose |
|-----------|---------|---------|
| Function Call | `((?![^_a-zA-Z$])[\w$]*)\(-?` | Matches function name |
| String Literal | `('|")(0x[a-f\d]+\|\\x30\\x78[\\xa-f\d]+)\2` | Hex or escaped strings |
| Optional Parameter | `(\s*,\s*('|").+?\5)?` | Additional parameters |

The detection process at [lib/obfuscatorio.js:4-11]() identifies unique function names and validates the pattern consistency across the source code.

### Multi-Variable Handling

For complex obfuscations with multiple encoding functions, the algorithm implements a sophisticated parsing strategy:

```mermaid
graph LR
    subgraph "splitMultiVar() Process"
        DetectMatch["detectMatch[]<br/>Function names"]
        GetVarDefiner["getVarDefiner()<br/>Variable definitions"]
        GetFuncDefiner["getFuncDefiner()<br/>Function definitions"]
        KeyStore["keyStore[]<br/>Collected definitions"]
        HeadVarStore["headVarStore{}<br/>Position mapping"]
    end
    
    DetectMatch --> GetVarDefiner
    DetectMatch --> GetFuncDefiner
    GetVarDefiner --> KeyStore
    GetFuncDefiner --> KeyStore
    KeyStore --> HeadVarStore
```

**Sources:** [lib/obfuscatorio.js:63-96](), [lib/obfuscatorio.js:124-146](), [lib/obfuscatorio.js:148-189]()

### Decoding Process

The core decoding logic at [lib/obfuscatorio.js:31-57]() implements a two-phase execution model:

1. **Context Establishment**: Execute the header code containing function definitions using `eval(headCode)`
2. **Key Replacement**: Process the main code by replacing function calls with their evaluated string values
3. **Utility Transformations**: Apply optional transformations based on configuration options

## ArrayDecode Algorithm

The `ArrayDecode` function targets obfuscation patterns where strings are stored in arrays and accessed by index.

### Pattern Recognition

The algorithm detects array-based obfuscation using the pattern at [lib/arraydecode.js:4-8]():

```javascript
const detectPattern = /^(var|const|let)\s+((?![^_a-zA-Z$])[\w$]*)\s*=\s*\[.*?\];/
```

This matches variable declarations that initialize arrays at the beginning of the source code.

### Processing Pipeline

| Step | Function | Purpose |
|------|----------|---------|
| Array Extraction | `source.match(detectPattern)` | Extract array definition |
| Code Separation | `source.replace(detectPattern, '')` | Remove array from main code |
| Array Evaluation | `eval(_var)` | Parse array contents |
| Index Replacement | `keyPattern.replace()` | Replace array access with values |

**Sources:** [lib/arraydecode.js:3-30]()

## CleanSource Algorithm

The `CleanSource` function provides general code cleanup and optimization, applying multiple utility transformations in sequence.

### Transformation Pipeline

The algorithm processes code through multiple stages at [lib/cleansource.js:6-22]():

```mermaid
graph TD
    subgraph "Per-Statement Processing"
        CalcHex["utils.calcHex()<br/>Hex arithmetic"]
        Unescape["utils._unescape()<br/>Character unescaping"]
        ToBool["utils.toBool()<br/>Boolean simplification"]
        PropArr["utils.propArr()<br/>Property array cleanup"]
    end
    
    subgraph "Global Processing"
        StrMerge["utils.strMerge()<br/>String concatenation"]
        CalcNumber["utils.calcNumber()<br/>Number arithmetic"]
        MethodChain["utils.methodChain()<br/>Method optimization"]
        RemoveGrouping["utils.removeGrouping()<br/>Parentheses removal"]
    end
    
    CalcHex --> Unescape
    Unescape --> ToBool
    ToBool --> PropArr
    PropArr --> StrMerge
    StrMerge --> CalcNumber
    CalcNumber --> MethodChain
    MethodChain --> RemoveGrouping
```

**Sources:** [lib/cleansource.js:1-24]()

## Specialized Decoders

### EvalDecode

The `EvalDecode` function at [lib/evaldecode.js:2-11]() handles eval-based obfuscation by intercepting the `eval` function and returning the code string instead of executing it.

### _NumberDecode

The `_NumberDecode` function processes obfuscation patterns specific to `_Number` encoding, performing code transformations at [lib/numberdecode.js:8-12]() to extract the original source.

### JSFuckDecode

The `JSFuckDecode` function handles JSFuck obfuscation by evaluating the obfuscated expression and extracting the resulting function source at [lib/jsfuckdecode.js:8-15]().

**Sources:** [lib/evaldecode.js:1-12](), [lib/numberdecode.js:1-17](), [lib/jsfuckdecode.js:1-17]()

## Utility Functions

The engine relies on a comprehensive utility library providing common transformations used across multiple algorithms.

### String Processing Utilities

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `strWrap()` | Quote selection | Chooses optimal quote character based on content |
| `escapeRegExp()` | String escaping | Escapes special characters for regex safety |
| `_unescape()` | Character unescaping | Converts hex escape sequences to characters |
| `strMerge()` | String merging | Combines adjacent string literals |

### Code Transformation Utilities

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `methodChain()` | Method call optimization | Converts bracket notation to dot notation |
| `calcHex()` | Hex arithmetic | Evaluates hexadecimal mathematical expressions |
| `calcNumber()` | Number arithmetic | Evaluates numerical mathematical expressions |
| `toBool()` | Boolean simplification | Converts boolean expressions to literals |

**Sources:** [lib/utils.js:3-60]()

## Method Configuration

The available deobfuscation methods are configured in [_data/methods.yml:1-29](), which defines the mapping between method keys and display names:

| Method Key | Algorithm Function | Purpose |
|------------|-------------------|---------|
| `obfuscatorio` | `ObfuscatorIO()` | Obfuscator.io patterns |
| `arrayencode` | `ArrayDecode()` | Array-based obfuscation |
| `cleansource` | `CleanSource()` | General code cleaning |
| `evalencode` | `EvalDecode()` | Eval-based patterns |
| `_numberencode` | `_NumberDecode()` | _Number patterns |
| `jsfuck` | `JSFuckDecode()` | JSFuck patterns |

**Sources:** [_data/methods.yml:1-29]()

---

# Page: Progressive Web App Features

# Progressive Web App Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sw.js](sw.js)
- [sw.js.map](sw.js.map)
- [workbox-08e0b74e.js](workbox-08e0b74e.js)
- [workbox-08e0b74e.js.map](workbox-08e0b74e.js.map)
- [workbox-e1834b40.js](workbox-e1834b40.js)
- [workbox-e1834b40.js.map](workbox-e1834b40.js.map)

</details>



This document describes the Progressive Web App (PWA) implementation in de4js, covering service worker functionality, caching strategies, and offline capabilities. The PWA features enable de4js to work offline and provide a native app-like experience.

For information about the main web interface that the PWA enhances, see [Web Interface](#4.1). For details about the build process that generates these PWA assets, see [Build System](#5.1).

## Service Worker Implementation

The de4js application implements a service worker using Google's Workbox library to provide offline functionality and improved performance through strategic caching.

### Service Worker Structure

```mermaid
graph TB
    SW["sw.js<br/>Service Worker Entry Point"] --> Workbox["workbox-08e0b74e.js<br/>Workbox Runtime"]
    SW --> PrecacheManifest["Precache Manifest<br/>Static Asset List"]
    
    Workbox --> PrecacheStrategy["precacheAndRoute()<br/>Caching Strategy"]
    Workbox --> MessageHandler["Message Event Handler<br/>SKIP_WAITING support"]
    
    PrecacheManifest --> StaticAssets["Static Assets<br/>CSS, JS, Images, HTML"]
    PrecacheManifest --> LibraryFiles["Library Files<br/>lib/*, third_party/*"]
    PrecacheManifest --> WorkerFiles["Worker Files<br/>worker/decode.js, worker/format.js"]
    
    MessageHandler --> SkipWaiting["self.skipWaiting()<br/>Immediate Activation"]
```

The service worker is automatically generated and includes a comprehensive precache manifest listing all static assets with content-based revision hashes.

Sources: [sw.js:1-2](), [sw.js.map:1](), [workbox-08e0b74e.js:1-2]()

### Message Handling

The service worker implements a message event listener to support immediate activation when requested by the main application:

```mermaid
graph LR
    MainApp["Main Application"] -->|"postMessage({type: 'SKIP_WAITING'})"| SW["Service Worker"]
    SW --> SkipWaiting["self.skipWaiting()"]
    SkipWaiting --> Activation["Immediate SW Activation"]
```

This allows the application to force service worker updates without waiting for all tabs to close.

Sources: [sw.js.map:1]()

## Caching Strategy

### Precache Manifest

The service worker precaches a comprehensive set of static assets using Workbox's `precacheAndRoute()` function. The manifest includes:

| Asset Category | Examples | Purpose |
|----------------|----------|---------|
| Core Application | `index.html`, `main.js` | Primary application files |
| Styling | `assets/css/style.css` | UI styling |
| Deobfuscation Libraries | `lib/arraydecode.js`, `lib/cleansource.js`, `lib/obfuscatorio.js` | Core functionality |
| Third-party Libraries | `third_party/highlight-js/`, `third_party/js-beautify/` | External dependencies |
| Web Workers | `worker/decode.js`, `worker/format.js` | Background processing |
| Assets | `assets/images/icons/`, `favicon.ico` | UI resources |
| Userscript | `userscript/de4js_helper.user.js` | Browser extension |

### Revision-based Caching

```mermaid
graph TB
    BuildProcess["Build Process"] --> ManifestGeneration["Generate Precache Manifest"]
    ManifestGeneration --> HashCalculation["Calculate Content Hashes"]
    HashCalculation --> RevisionMapping["Map URLs to Revisions"]
    
    RevisionMapping --> CacheEntry1["`assets/css/style.css<br/>revision: a6289c37...`"]
    RevisionMapping --> CacheEntry2["`main.js<br/>revision: 1e2b839d...`"]
    RevisionMapping --> CacheEntry3["`lib/obfuscatorio.js<br/>revision: f8cfb122...`"]
    
    CacheEntry1 --> CacheStorage["Cache Storage"]
    CacheEntry2 --> CacheStorage
    CacheEntry3 --> CacheStorage
```

Each asset in the precache manifest includes a revision hash that ensures cache invalidation when files change during deployment.

Sources: [sw.js.map:1]()

## Workbox Integration

### Workbox Architecture

```mermaid
graph TB
    subgraph "Workbox Core"
        WorkboxCore["workbox-core<br/>Base functionality"]
        WorkboxRouting["workbox-routing<br/>Request routing"]
        WorkboxPrecaching["workbox-precaching<br/>Static asset caching"]
        WorkboxStrategies["workbox-strategies<br/>Caching strategies"]
    end
    
    subgraph "de4js Service Worker"
        ServiceWorker["sw.js"]
        PrecacheRoute["PrecacheRoute<br/>Static asset matching"]
        PrecacheStrategy["PrecacheStrategy<br/>Cache-first with fallback"]
    end
    
    WorkboxCore --> ServiceWorker
    WorkboxRouting --> PrecacheRoute
    WorkboxPrecaching --> ServiceWorker
    WorkboxStrategies --> PrecacheStrategy
    
    ServiceWorker --> CacheAPI["Cache API"]
    ServiceWorker --> NetworkRequests["Network Requests"]
```

The service worker leverages multiple Workbox modules to provide comprehensive caching functionality.

Sources: [workbox-08e0b74e.js:1-2](), [workbox-e1834b40.js:1-2]()

### Precaching Flow

```mermaid
sequenceDiagram
    participant Browser
    participant ServiceWorker as "Service Worker"
    participant WorkboxPrecaching as "Workbox Precaching"
    participant CacheStorage as "Cache Storage"
    participant Network
    
    Browser->>ServiceWorker: Install Event
    ServiceWorker->>WorkboxPrecaching: precacheAndRoute(manifest)
    
    loop For each manifest entry
        WorkboxPrecaching->>CacheStorage: Check if cached
        alt Not cached or revision changed
            WorkboxPrecaching->>Network: Fetch asset
            Network-->>WorkboxPrecaching: Response
            WorkboxPrecaching->>CacheStorage: Store with revision
        end
    end
    
    ServiceWorker-->>Browser: Installation complete
```

During service worker installation, Workbox automatically fetches and caches all assets listed in the precache manifest.

Sources: [sw.js.map:1](), [workbox-08e0b74e.js.map:1]()

## Web App Manifest

The application includes a web app manifest (`manifest.webmanifest`) that enables installation as a Progressive Web App:

```mermaid
graph LR
    ManifestFile["manifest.webmanifest"] --> InstallPrompt["Browser Install Prompt"]
    ManifestFile --> AppMetadata["App Name, Icons, Theme"]
    ManifestFile --> DisplayMode["Standalone Display Mode"]
    
    InstallPrompt --> HomeScreen["Add to Home Screen"]
    AppMetadata --> PWAExperience["Native App Experience"]
    DisplayMode --> FullscreenApp["Fullscreen Application"]
```

The manifest is precached by the service worker to ensure it's available for installation even when offline.

Sources: [sw.js.map:1]()

## Offline Functionality

### Offline Capability Matrix

| Feature | Offline Support | Implementation |
|---------|----------------|----------------|
| Core UI | ✅ Full | Precached HTML, CSS, JS |
| Deobfuscation Libraries | ✅ Full | All `lib/*` files precached |
| Third-party Tools | ✅ Full | All dependencies precached |
| Web Workers | ✅ Full | `worker/*` files precached |
| File Processing | ✅ Full | Client-side processing |
| External Services | ❌ Network Required | jsnice.org integration |

### Cache-First Strategy

```mermaid
graph TB
    Request["Request for Static Asset"] --> CacheCheck["Check Cache Storage"]
    CacheCheck -->|Found| CacheHit["Return Cached Response"]
    CacheCheck -->|Not Found| NetworkFetch["Fetch from Network"]
    NetworkFetch -->|Success| UpdateCache["Update Cache"]
    NetworkFetch -->|Failure| NetworkError["Network Error"]
    UpdateCache --> ReturnResponse["Return Response"]
```

The service worker implements a cache-first strategy for all precached assets, falling back to the network only when necessary.

Sources: [workbox-08e0b74e.js.map:1](), [workbox-e1834b40.js.map:1]()

## Runtime Caching

Beyond static asset precaching, the service worker can be extended to implement runtime caching strategies for dynamic content:

```mermaid
graph TB
    RuntimeRequest["Runtime Request"] --> RouteMatching["Route Matching"]
    RouteMatching --> CacheStrategy["Cache Strategy Selection"]
    
    CacheStrategy --> CacheFirst["Cache First<br/>Static Assets"]
    CacheStrategy --> NetworkFirst["Network First<br/>API Calls"]
    CacheStrategy --> StaleWhileRevalidate["Stale While Revalidate<br/>Frequent Updates"]
    
    CacheFirst --> CacheStorage["Cache Storage"]
    NetworkFirst --> NetworkAPI["Network API"]
    StaleWhileRevalidate --> BackgroundUpdate["Background Update"]
```

The Workbox infrastructure supports multiple caching strategies that can be configured for different types of requests.

Sources: [workbox-08e0b74e.js:1-2](), [workbox-e1834b40.js:1-2]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [Gemfile](Gemfile)
- [Gemfile.lock](Gemfile.lock)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This page provides guidance for developers who want to contribute to or modify the de4js JavaScript deobfuscator project. It covers development environment setup, build system architecture, development workflows, and code quality standards.

For information about the overall system architecture, see [Architecture](#4). For details about the build system implementation, see [Build System](#5.1). For development environment configuration, see [Development Environment](#5.2). For code quality tools and standards, see [Code Quality and Standards](#5.3).

## Development Environment Overview

The de4js project uses a hybrid development stack combining Node.js tools with Jekyll static site generation. The development environment supports both local development and containerized development workflows.

### Development Stack Architecture

```mermaid
graph TB
    subgraph "Development Tools"
        VSCode["VS Code IDE<br/>with extensions"]
        Docker["Docker<br/>docker-compose.yml"]
        Git["Git<br/>.gitignore"]
    end
    
    subgraph "Build Tools"
        NPM["npm<br/>package.json"]
        Jekyll["Jekyll<br/>Gemfile"]
        Workbox["Workbox CLI<br/>workbox-config.js"]
    end
    
    subgraph "Code Quality"
        ESLint["ESLint<br/>.eslintrc"]
        Prettier["Prettier<br/>.prettierrc"]
        EditorConfig["EditorConfig<br/>.editorconfig"]
    end
    
    subgraph "Development Scripts"
        BuildScript["npm run build"]
        StartScript["npm run start"]
        WatchScript["npm run watch"]
        DockerBuild["npm run d-build"]
    end
    
    VSCode --> ESLint
    VSCode --> Prettier
    VSCode --> EditorConfig
    
    NPM --> BuildScript
    NPM --> StartScript
    NPM --> WatchScript
    NPM --> DockerBuild
    
    BuildScript --> Jekyll
    BuildScript --> Workbox
    StartScript --> Jekyll
    WatchScript --> Jekyll
    DockerBuild --> Docker
    
    Docker --> Jekyll
```

**Development Environment Components**

| Component | File | Purpose |
|-----------|------|---------|
| VS Code Configuration | `.vscode/settings.json` | IDE settings and exclusions |
| VS Code Extensions | `.vscode/extensions.json` | Recommended development extensions |
| NPM Scripts | `package.json:6-11` | Build and development commands |
| Ruby Dependencies | `Gemfile`, `Gemfile.lock` | Jekyll and GitHub Pages gems |
| Node Dependencies | `package.json:37-40`, `package-lock.json` | Development tools and Workbox |
| Git Configuration | `.gitignore` | Version control exclusions |

Sources: [package.json:1-42](), [.vscode/settings.json:1-16](), [.vscode/extensions.json:1-8](), [Gemfile:1-8](), [.gitignore:1-217]()

## Development Workflow

The development workflow uses npm scripts as the primary interface for common development tasks, with Jekyll handling static site generation and live reloading.

### Development Commands Flow

```mermaid
graph LR
    subgraph "Local Development"
        DevStart["npm run start<br/>bundle exec jekyll serve --watch"]
        DevWatch["npm run watch<br/>+ livereload + dev config"]
    end
    
    subgraph "Docker Development"
        DockerBuild["npm run d-build<br/>docker exec jekyll build"]
        DockerCompose["docker-compose up<br/>containerized environment"]
    end
    
    subgraph "Production Build"
        Build["npm run build<br/>jekyll build + workbox generateSW"]
        WorkboxSW["workbox generateSW<br/>workbox-config.js"]
    end
    
    subgraph "Jekyll Processing"
        JekyllServe["bundle exec jekyll serve<br/>--config _config.yml"]
        JekyllBuild["bundle exec jekyll build<br/>static site generation"]
        LiveReload["--livereload<br/>auto-refresh browser"]
    end
    
    DevStart --> JekyllServe
    DevWatch --> JekyllServe
    DevWatch --> LiveReload
    
    DockerBuild --> JekyllBuild
    DockerCompose --> DockerBuild
    
    Build --> JekyllBuild
    Build --> WorkboxSW
```

**Core Development Scripts**

The development workflow centers around four main npm scripts defined in `package.json`:

- **`npm run start`** [package.json:9]() - Starts Jekyll development server with file watching
- **`npm run watch`** [package.json:10]() - Development server with live reload and development configuration
- **`npm run build`** [package.json:7]() - Production build with Jekyll and Workbox service worker generation
- **`npm run d-build`** [package.json:8]() - Docker-based build for containerized development

Sources: [package.json:6-11]()

### VS Code Development Configuration

The project includes VS Code configuration optimized for JavaScript development with Jekyll:

**Settings Configuration** [.vscode/settings.json:1-16]()
- JavaScript validation disabled (delegated to ESLint)
- File watchers exclude build outputs (`_site`, `third_partye`)
- Search exclusions for minified files and source maps
- Docker command shortcuts for compose operations

**Recommended Extensions** [.vscode/extensions.json:1-8]()
- `hookyqr.beautify` - Code formatting
- `editorconfig.editorconfig` - Consistent code style
- `dbaeumer.vscode-eslint` - JavaScript linting
- `ms-azuretools.vscode-docker` - Docker integration

Sources: [.vscode/settings.json:1-16](), [.vscode/extensions.json:1-8]()

## Dependency Management

The project uses a dual dependency management system with both Node.js and Ruby dependencies to support the Jekyll-based build system.

### Dependency Architecture

```mermaid
graph TB
    subgraph "Node.js Dependencies"
        PackageJSON["package.json<br/>devDependencies"]
        PackageLock["package-lock.json<br/>dependency tree lock"]
        ESLintPlugin["eslint-plugin-frontmatter<br/>Jekyll frontmatter linting"]
        WorkboxCLI["workbox-cli<br/>service worker generation"]
    end
    
    subgraph "Ruby Dependencies"
        Gemfile["Gemfile<br/>Jekyll dependencies"]
        GemfileLock["Gemfile.lock<br/>gem version lock"]
        GitHubPages["github-pages gem<br/>GitHub Pages compatibility"]
        JekyllGems["Jekyll plugins<br/>themes and functionality"]
    end
    
    subgraph "Development Tools"
        NPMInstall["npm install<br/>installs Node dependencies"]
        BundleInstall["bundle install<br/>installs Ruby gems"]
    end
    
    PackageJSON --> PackageLock
    PackageJSON --> ESLintPlugin
    PackageJSON --> WorkboxCLI
    
    Gemfile --> GemfileLock
    Gemfile --> GitHubPages
    GitHubPages --> JekyllGems
    
    NPMInstall --> PackageJSON
    BundleInstall --> Gemfile
```

**Node.js Dependencies** [package.json:37-40]()
- `eslint-plugin-frontmatter@0.0.8` - ESLint support for Jekyll frontmatter
- `workbox-cli@^6.0.2` - Service worker generation for PWA functionality

**Ruby Dependencies** [Gemfile:1-8]()
- `github-pages` - GitHub Pages compatible Jekyll environment
- `nokogiri >= 1.8.5` - XML/HTML parsing for Jekyll
- `ffi >= 1.9.24` - Foreign function interface for native extensions
- `jekyll >= 3.6.3` - Static site generator
- `kramdown >= 2.3.0` - Markdown processor

Sources: [package.json:37-40](), [Gemfile:1-8](), [Gemfile.lock:1-274]()

## Build System Integration

The build system integrates Jekyll static site generation with Workbox service worker generation for PWA functionality. The build process is orchestrated through npm scripts that coordinate both Node.js and Ruby toolchains.

**Production Build Pipeline** [package.json:7]()
```
npm run build → bundle exec jekyll build → workbox generateSW workbox-config.js
```

**Development Server** [package.json:9-10]()
```
npm run start → bundle exec jekyll serve --watch --config _config.yml
npm run watch → bundle exec jekyll serve --watch --config _config.yml,_config_development.yml --livereload
```

The watch command uses multiple Jekyll configuration files to enable development-specific settings and live reloading for efficient development iteration.

Sources: [package.json:7-11]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Gemfile](Gemfile)
- [Gemfile.lock](Gemfile.lock)
- [_config.yml](_config.yml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This document explains the build pipeline, toolchain, and configuration for de4js. The build system orchestrates Jekyll static site generation, service worker creation, and asset processing to produce the deployable JavaScript deobfuscator web application.

For information about development environment setup, see [Development Environment](#5.2). For details about code quality tooling, see [Code Quality and Standards](#5.3).

## Overview

The de4js build system combines Jekyll static site generation with modern web development tools to create a Progressive Web Application. The build pipeline transforms source files into optimized static assets suitable for GitHub Pages deployment while maintaining offline functionality through service worker generation.

## Build Pipeline Architecture

```mermaid
graph TB
    subgraph "Source Files"
        SRC_HTML["_layouts/default.html<br/>HTML templates"]
        SRC_SCSS["assets/css/style.scss<br/>SASS stylesheets"]
        SRC_JS["main.js, worker/*.js<br/>JavaScript modules"]
        SRC_DATA["_data/*.yml<br/>Configuration data"]
        SRC_CONFIG["_config.yml<br/>Jekyll configuration"]
    end
    
    subgraph "Build Tools"
        JEKYLL["Jekyll 3.9.0<br/>Static site generator"]
        BUNDLE["bundle<br/>Ruby dependency manager"]
        WORKBOX["workbox-cli<br/>Service worker generator"]
        SASS["SASS processor<br/>CSS compilation"]
    end
    
    subgraph "Build Outputs"
        OUT_HTML["Generated HTML<br/>Static pages"]
        OUT_CSS["Compiled CSS<br/>Compressed stylesheets"]
        OUT_SW["sw.js<br/>Service worker"]
        OUT_ASSETS["Static assets<br/>Images, fonts, etc."]
    end
    
    SRC_HTML --> JEKYLL
    SRC_SCSS --> SASS
    SRC_JS --> JEKYLL
    SRC_DATA --> JEKYLL
    SRC_CONFIG --> JEKYLL
    
    BUNDLE --> JEKYLL
    JEKYLL --> OUT_HTML
    SASS --> OUT_CSS
    JEKYLL --> OUT_ASSETS
    WORKBOX --> OUT_SW
    
    JEKYLL --> WORKBOX
```

**Sources:** [package.json:7-11](), [_config.yml:1-33](), [Gemfile:1-8]()

## Build Scripts and Commands

### Primary Build Commands

The build system provides several npm scripts for different development and deployment scenarios:

| Command | Purpose | Configuration |
|---------|---------|---------------|
| `npm run build` | Production build | Uses `_config.yml` only |
| `npm run start` | Development server | Uses `_config.yml` with watch mode |
| `npm run watch` | Development with live reload | Uses `_config.yml` + `_config_development.yml` |
| `npm run d-build` | Docker-based build | Executes build inside Docker container |

```mermaid
graph LR
    subgraph "Build Commands"
        BUILD["npm run build"]
        START["npm run start"]
        WATCH["npm run watch"]
        DBUILD["npm run d-build"]
    end
    
    subgraph "Jekyll Execution"
        JEKYLL_BUILD["bundle exec jekyll build"]
        JEKYLL_SERVE["bundle exec jekyll serve --watch"]
        JEKYLL_LIVERELOAD["bundle exec jekyll serve --watch --livereload"]
    end
    
    subgraph "Post-processing"
        WORKBOX_GEN["workbox generateSW workbox-config.js"]
        DOCKER_EXEC["docker exec -it de4js_app"]
    end
    
    BUILD --> JEKYLL_BUILD
    START --> JEKYLL_SERVE
    WATCH --> JEKYLL_LIVERELOAD
    DBUILD --> DOCKER_EXEC
    
    JEKYLL_BUILD --> WORKBOX_GEN
    DOCKER_EXEC --> JEKYLL_BUILD
```

**Sources:** [package.json:6-11]()

## Dependency Management

### Node.js Dependencies

The build system uses minimal Node.js dependencies focused on service worker generation and code quality:

- `workbox-cli`: Generates service worker for PWA functionality
- `eslint-plugin-frontmatter`: Linting support for Jekyll front matter

### Ruby Dependencies

Jekyll and GitHub Pages compatibility require specific Ruby gem versions:

- `github-pages`: GitHub Pages Jekyll environment compatibility
- `jekyll`: Static site generator (version 3.9.0)
- `jekyll-theme-hacker`: Base theme providing layout and styling
- `kramdown`: Markdown processor
- `nokogiri`: HTML/XML parser
- `sass`: CSS preprocessing

```mermaid
graph TB
    subgraph "Package Managers"
        NPM["npm<br/>Node.js packages"]
        BUNDLE["Bundler<br/>Ruby gems"]
    end
    
    subgraph "Node Dependencies"
        WORKBOX["workbox-cli@6.0.2<br/>Service worker generation"]
        ESLINT["eslint-plugin-frontmatter@0.0.8<br/>Jekyll front matter linting"]
    end
    
    subgraph "Ruby Dependencies"
        GHPAGES["github-pages<br/>GitHub Pages compatibility"]
        JEKYLL_GEM["jekyll@3.9.0<br/>Static site generator"]
        THEME["jekyll-theme-hacker<br/>Base theme"]
        KRAMDOWN["kramdown@2.3.0<br/>Markdown processing"]
    end
    
    NPM --> WORKBOX
    NPM --> ESLINT
    BUNDLE --> GHPAGES
    BUNDLE --> JEKYLL_GEM
    BUNDLE --> THEME
    BUNDLE --> KRAMDOWN
```

**Sources:** [package.json:37-40](), [Gemfile:1-8](), [Gemfile.lock:37-79]()

## Jekyll Configuration

### Site Configuration

The Jekyll configuration defines build behavior, exclusions, and optimization settings:

```yaml
# Site metadata and deployment
name: de4js
url: https://lelinhtinh.github.io
baseurl: /de4js
theme: jekyll-theme-hacker

# Build optimizations
sass:
  style: compressed
incremental: false
environment: production
```

### File Exclusions

The build process excludes development and deployment files from the final site:

- `node_modules/`: Node.js dependencies
- `package.json`, `package-lock.json`: npm configuration
- `Gemfile`, `Gemfile.lock`: Ruby configuration
- `Dockerfile`, `docker-compose.yml`: Container configuration
- `workbox-config.js`: Service worker configuration

**Sources:** [_config.yml:18-29]()

## Service Worker Generation

### Workbox Integration

The build pipeline integrates Workbox to generate a service worker for offline functionality:

1. Jekyll builds static assets
2. Workbox scans generated files
3. Service worker with caching strategies is created
4. PWA manifest and offline capabilities are enabled

```mermaid
sequenceDiagram
    participant B as "Build Script"
    participant J as "Jekyll"
    participant W as "Workbox CLI"
    participant F as "File System"
    
    B->>J: bundle exec jekyll build
    J->>F: Generate static site
    J->>B: Build complete
    B->>W: workbox generateSW workbox-config.js
    W->>F: Scan generated files
    W->>F: Generate sw.js
    W->>B: Service worker created
```

**Sources:** [package.json:7-8]()

## Development vs Production Builds

### Development Configuration

Development builds enable live reloading and use additional configuration:

- Watch mode for automatic rebuilds
- Live reload for instant browser updates
- Development-specific configuration overrides
- Uncompressed assets for debugging

### Production Configuration

Production builds optimize for deployment:

- SASS compression enabled
- Incremental builds disabled for consistency
- Service worker generation included
- Asset optimization and minification

```mermaid
graph LR
    subgraph "Development"
        DEV_CONFIG["_config.yml +<br/>_config_development.yml"]
        DEV_FEATURES["Live reload<br/>Watch mode<br/>Uncompressed assets"]
    end
    
    subgraph "Production"
        PROD_CONFIG["_config.yml only"]
        PROD_FEATURES["Compressed SASS<br/>Service worker<br/>Optimized assets"]
    end
    
    DEV_CONFIG --> DEV_FEATURES
    PROD_CONFIG --> PROD_FEATURES
```

**Sources:** [package.json:9-10](), [_config.yml:15-16,30,32]()

## Asset Processing

### SASS Compilation

Jekyll processes SCSS files through the SASS preprocessor with compression enabled for production builds. The main stylesheet entry point is `assets/css/style.scss`.

### Static Asset Handling

Jekyll copies and processes static assets including:

- Favicon and images
- JavaScript modules and workers
- Third-party libraries
- Data files and configurations

The build excludes development files while preserving all necessary runtime assets.

**Sources:** [_config.yml:15-16](), [assets/css/style.scss]()

## Build Validation

The build system ensures compatibility and correctness through:

- Version pinning for reproducible builds
- GitHub Pages environment matching
- Dependency security updates
- Cross-platform compatibility (Windows, macOS, Linux)

Locked dependency versions in `package-lock.json` and `Gemfile.lock` guarantee consistent builds across environments.

**Sources:** [package-lock.json:1-10](), [Gemfile.lock:1-10]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [Dockerfile](Dockerfile)
- [docker-compose.yml](docker-compose.yml)
- [docker-entrypoint.sh](docker-entrypoint.sh)

</details>



This page covers the setup and configuration of local development environments for de4js. It includes instructions for VS Code configuration, Docker-based development, environment variables, and development workflow setup. For information about the build system and npm scripts, see [Build System](#5.1). For details about linting and formatting configurations, see [Code Quality and Standards](#5.3).

## Prerequisites

Before setting up the development environment, ensure you have the following installed:

- **Node.js and npm** - Required for package management and build scripts
- **Ruby and Bundler** - Required for Jekyll static site generation
- **Docker and Docker Compose** (optional) - For containerized development
- **Git** - For version control and dependency management

## VS Code Development Setup

The de4js project includes comprehensive VS Code configuration to optimize the development experience.

### Workspace Configuration

The VS Code workspace is configured through [.vscode/settings.json:1-16]() with the following key settings:

| Setting | Purpose |
|---------|---------|
| `javascript.validate.enable: false` | Disables built-in JS validation to prevent conflicts with ESLint |
| `files.watcherExclude` | Excludes `_site` and `third_partye` directories from file watching |
| `search.exclude` | Excludes generated files, minified files, and third-party code from search |
| `docker.commands.*` | Configures Docker Compose shortcuts |

### Recommended Extensions

The project specifies recommended VS Code extensions in [.vscode/extensions.json:1-8]():

- **hookyqr.beautify** - Code formatting and beautification
- **editorconfig.editorconfig** - EditorConfig support for consistent coding styles
- **dbaeumer.vscode-eslint** - ESLint integration for code quality
- **ms-azuretools.vscode-docker** - Docker development support

### Development Environment Components

```mermaid
graph TB
    subgraph "VS Code Configuration"
        VSCodeSettings[".vscode/settings.json<br/>Workspace settings"]
        VSCodeExt[".vscode/extensions.json<br/>Recommended extensions"]
    end
    
    subgraph "File Watching & Search"
        FileWatcher["files.watcherExclude<br/>_site, third_partye"]
        SearchExclude["search.exclude<br/>*.min.*, *.map, workbox-*.js"]
    end
    
    subgraph "Extension Integration"
        Beautify["hookyqr.beautify<br/>Code formatting"]
        ESLint["dbaeumer.vscode-eslint<br/>Code quality"]
        EditorConfig["editorconfig.editorconfig<br/>Style consistency"]
        Docker["ms-azuretools.vscode-docker<br/>Container support"]
    end
    
    subgraph "Development Tools"
        JSValidation["javascript.validate.enable: false<br/>Disable built-in validation"]
        DockerCommands["docker.commands.*<br/>Compose shortcuts"]
    end
    
    VSCodeSettings --> FileWatcher
    VSCodeSettings --> SearchExclude
    VSCodeSettings --> JSValidation
    VSCodeSettings --> DockerCommands
    
    VSCodeExt --> Beautify
    VSCodeExt --> ESLint
    VSCodeExt --> EditorConfig
    VSCodeExt --> Docker
```

Sources: [.vscode/settings.json:1-16](), [.vscode/extensions.json:1-8]()

## Docker Development Environment

The project provides a complete Docker-based development environment for consistent cross-platform development.

### Docker Configuration

The Docker setup consists of three main components:

#### Docker Image Definition
The [Dockerfile:1-13]() defines the development container:
- **Base image**: `ruby:2.7-alpine` for Jekyll compatibility
- **Dependencies**: `build-base`, `gcc`, `bash`, `cmake`, `git`
- **Entry point**: Custom script for dependency installation

#### Docker Compose Service
The [docker-compose.yml:1-14]() configures the development service:

| Configuration | Value | Purpose |
|--------------|-------|---------|
| `container_name` | `de4js_app` | Container identification |
| `ports` | `${APP_PORT}:4000`, `${WATCH_PORT}:35729` | Port mapping for Jekyll and LiveReload |
| `volumes` | `.:/srv/jekyll` | Mount project directory for live editing |
| `command` | `bundle exec jekyll serve --force_polling --host 0.0.0.0...` | Jekyll development server with LiveReload |

#### Entry Point Script
The [docker-entrypoint.sh:1-6]() handles dependency installation:
- Runs `bundle install --retry 5 --jobs 20` for Ruby dependencies
- Executes the main Jekyll serve command

### Docker Development Workflow

```mermaid
graph LR
    subgraph "Host System"
        SourceCode["Source Code<br/>Local file system"]
        EnvFile[".env<br/>Environment variables"]
        DockerCompose["docker-compose.yml<br/>Service definition"]
    end
    
    subgraph "Docker Container"
        RubyAlpine["ruby:2.7-alpine<br/>Base image"]
        EntryPoint["docker-entrypoint.sh<br/>bundle install"]
        JekyllServer["jekyll serve<br/>--force_polling --livereload"]
    end
    
    subgraph "Development Ports"
        AppPort["${APP_PORT}:4000<br/>Jekyll application"]
        WatchPort["${WATCH_PORT}:35729<br/>LiveReload websocket"]
    end
    
    subgraph "File Synchronization"
        VolumeMount[".:/srv/jekyll<br/>Bidirectional sync"]
    end
    
    SourceCode --> VolumeMount
    EnvFile --> DockerCompose
    DockerCompose --> RubyAlpine
    RubyAlpine --> EntryPoint
    EntryPoint --> JekyllServer
    
    JekyllServer --> AppPort
    JekyllServer --> WatchPort
    VolumeMount --> JekyllServer
```

Sources: [Dockerfile:1-13](), [docker-compose.yml:1-14](), [docker-entrypoint.sh:1-6]()

## Environment Configuration

The development environment uses environment variables for configuration flexibility.

### Environment Variables

The [.env.example:1-4]() file provides the template for environment configuration:

| Variable | Default Value | Purpose |
|----------|---------------|---------|
| `APP_PORT` | `4000` | Port for Jekyll development server |
| `WATCH_PORT` | `35729` | Port for LiveReload websocket connection |
| `CONFIG` | `"_config.yml"` | Jekyll configuration file(s) to use |

### Configuration Setup

1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

2. Modify values in `.env` as needed for your development setup

3. The Docker Compose configuration automatically reads these variables for container setup

## Development Workflow

### Version Control Configuration

The [.gitignore:1-217]() file ensures proper version control hygiene by excluding:

- **Build artifacts**: `_site/`, `.sass-cache/`, `.jekyll-metadata`
- **Dependencies**: `node_modules/`, `/vendor/bundle`, `*.gem`
- **IDE files**: `.vscode/*` (except configuration files), `*.sublime-workspace`
- **System files**: `.DS_Store`, `Thumbs.db`, temporary files
- **Generated files**: `*.min.*`, `*.map`, logs, cache files

### Docker Development Commands

The VS Code configuration includes Docker shortcuts in [.vscode/settings.json:14-15]():

- **Start development**: `docker.commands.composeUp` → `docker-compose up`
- **Stop development**: `docker.commands.composeDown` → `docker-compose down`

### Local Development Setup

1. **Clone the repository** and navigate to the project directory
2. **Set up environment**: Copy `.env.example` to `.env` and configure as needed
3. **Choose development method**:
   - **Docker**: Run `docker-compose up` to start the containerized environment
   - **Local**: Install Ruby/Node dependencies locally and use npm scripts (see [Build System](#5.1))
4. **Open in VS Code**: The workspace will automatically suggest installing recommended extensions
5. **Access application**: Navigate to `http://localhost:${APP_PORT}` (default: 4000)
6. **Live reloading**: Changes to source files trigger automatic browser refresh via LiveReload

The development server runs with `--force_polling` to ensure file change detection works reliably across different operating systems and container environments.

Sources: [.gitignore:1-217](), [.env.example:1-4](), [.vscode/settings.json:14-15]()

---

# Page: Code Quality and Standards

# Code Quality and Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.eslintignore](.eslintignore)
- [.eslintrc.json](.eslintrc.json)
- [.prettierrc](.prettierrc)

</details>



This document covers the code quality tools, formatting standards, and linting configurations used in the de4js project to maintain consistent code style and catch potential issues. It includes detailed explanations of ESLint rules, EditorConfig settings, Prettier formatting options, and how these tools integrate into the development workflow.

For information about the build system and development scripts, see [Build System](#5.1). For development environment setup including VS Code configuration, see [Development Environment](#5.2).

## Code Quality Tools Overview

The de4js project uses a combination of static analysis and formatting tools to maintain code quality and consistency across the codebase.

```mermaid
graph TB
    subgraph "Code Quality System"
        ESLint[".eslintrc.json<br/>JavaScript Linting & Rules"]
        Prettier[".prettierrc<br/>Code Formatting"]
        EditorConfig[".editorconfig<br/>Editor Settings"]
        ESLintIgnore[".eslintignore<br/>Exclusion Rules"]
    end
    
    subgraph "Target Files"
        JSFiles["JavaScript Files<br/>main.js, lib/*.js, worker/*.js"]
        UserScript["userscript/*.js<br/>Browser Extension"]
        ConfigFiles["Configuration Files<br/>YAML, JSON"]
        MarkdownFiles["Documentation<br/>*.md files"]
    end
    
    subgraph "Excluded Files"
        ThirdParty["third_party/*<br/>External Libraries"]
        GeneratedFiles["_site/*<br/>Jekyll Generated"]
        ServiceWorker["sw.js, workbox-*.js<br/>Generated Service Workers"]
    end
    
    ESLint --> JSFiles
    ESLint --> UserScript
    Prettier --> JSFiles
    Prettier --> ConfigFiles
    EditorConfig --> JSFiles
    EditorConfig --> MarkdownFiles
    EditorConfig --> ConfigFiles
    
    ESLintIgnore -.-> ThirdParty
    ESLintIgnore -.-> GeneratedFiles
    ESLintIgnore -.-> ServiceWorker
```

**Sources:** [.eslintrc.json:1-37](), [.prettierrc:1-10](), [.editorconfig:1-15](), [.eslintignore:1-4]()

## ESLint Configuration

The project uses ESLint with the `eslint:recommended` ruleset as a foundation, with additional custom rules for code style enforcement.

### ESLint Plugins and Environment

| Configuration | Value | Purpose |
|---------------|-------|---------|
| **Plugins** | `frontmatter` | Supports Jekyll frontmatter in files |
| **Environment** | `browser: true` | Browser globals like `window`, `document` |
| **Environment** | `greasemonkey: true` | Userscript globals like `GM_*` functions |
| **Parser** | `ecmaVersion: 2018` | ES2018 syntax support |
| **Source Type** | `module` | ES6 module syntax |

**Sources:** [.eslintrc.json:2-13]()

### ESLint Rules Configuration

```mermaid
graph LR
    subgraph "Indentation Rules"
        IndentRule["indent: error<br/>2 spaces"]
        SwitchCase["SwitchCase: 1<br/>Switch statement indenting"]
    end
    
    subgraph "Style Rules"
        LineBreak["linebreak-style: unix<br/>LF line endings"]
        Quotes["quotes: single<br/>avoidEscape: true"]
        Semicolons["semi: error<br/>Required semicolons"]
    end
    
    subgraph "Base Rules"
        Recommended["eslint:recommended<br/>Base ruleset"]
    end
    
    Recommended --> IndentRule
    Recommended --> LineBreak
    Recommended --> Quotes
    Recommended --> Semicolons
    
    IndentRule --> SwitchCase
```

**Sources:** [.eslintrc.json:14-36]()

#### Detailed Rule Breakdown

| Rule | Configuration | Description |
|------|---------------|-------------|
| `indent` | `["error", 2, {"SwitchCase": 1}]` | 2-space indentation with switch case indenting |
| `linebreak-style` | `["error", "unix"]` | Unix-style LF line endings required |
| `quotes` | `["error", "single", {"avoidEscape": true}]` | Single quotes preferred, escape when needed |
| `semi` | `["error"]` | Semicolons required at statement end |

**Sources:** [.eslintrc.json:15-35]()

## EditorConfig Standards

EditorConfig provides consistent coding styles across different editors and IDEs for all team members.

### Global Settings

```mermaid
graph TB
    subgraph "Universal Settings [*]"
        Charset["charset = utf-8"]
        LineEnding["end_of_line = lf"]
        IndentSize["indent_size = 2"]
        IndentStyle["indent_style = space"]
        FinalNewline["insert_final_newline = true"]
        TrimWhitespace["trim_trailing_whitespace = true"]
    end
    
    subgraph "Markdown Exception [*.md]"
        MarkdownTrim["trim_trailing_whitespace = false<br/>Preserves meaningful whitespace"]
    end
    
    subgraph "Minified Files Exception"
        MinifiedNewline["insert_final_newline = false<br/>*.min.js, *.meta.js, *.css"]
    end
    
    Charset --> MarkdownTrim
    TrimWhitespace --> MarkdownTrim
    FinalNewline --> MinifiedNewline
```

**Sources:** [.editorconfig:1-15]()

### File-Specific Overrides

| File Pattern | Override | Reason |
|--------------|----------|---------|
| `*.md` | `trim_trailing_whitespace = false` | Markdown uses trailing spaces for line breaks |
| `*.{min.js,meta.js,css}` | `insert_final_newline = false` | Minified files should not have final newlines |

**Sources:** [.editorconfig:11-15]()

## Prettier Formatting Configuration

Prettier handles automatic code formatting with opinionated defaults and some customizations.

### Prettier Settings

```mermaid
graph LR
    subgraph "Spacing Configuration"
        TabWidth["tabWidth: 2<br/>2-space indentation"]
        UseTabs["useTabs: false<br/>Spaces over tabs"]
        BracketSpacing["bracketSpacing: true<br/>{ foo } not {foo}"]
    end
    
    subgraph "Line Configuration"
        PrintWidth["printWidth: 120<br/>Line length limit"]
        ProseWrap["proseWrap: never<br/>No text wrapping"]
    end
    
    subgraph "Syntax Configuration"
        SingleQuote["singleQuote: true<br/>Matches ESLint"]
        Semi["semi: true<br/>Matches ESLint"]
        TrailingComma["trailingComma: all<br/>ES5+ compatibility"]
    end
    
    TabWidth --> PrintWidth
    SingleQuote --> Semi
    Semi --> TrailingComma
```

**Sources:** [.prettierrc:1-10]()

### Prettier Rule Details

| Setting | Value | Purpose |
|---------|-------|---------|
| `tabWidth` | `2` | Consistent with ESLint indent rule |
| `singleQuote` | `true` | Matches ESLint quotes rule |
| `printWidth` | `120` | Reasonable line length for readability |
| `semi` | `true` | Matches ESLint semicolon requirement |
| `trailingComma` | `"all"` | Cleaner diffs and ES5+ support |
| `proseWrap` | `"never"` | Preserves manual line breaks in prose |

**Sources:** [.prettierrc:2-9]()

## Ignored Files and Exclusions

ESLint ignores certain files and directories to avoid linting external dependencies and generated code.

### ESLint Exclusions

```mermaid
graph TB
    subgraph "ESLint Ignored Paths"
        ThirdParty["third_party<br/>External libraries"]
        JekyllSite["_site<br/>Jekyll generated output"]
        ServiceWorker["sw.js<br/>Generated service worker"]
        WorkboxFiles["workbox-*.js<br/>Workbox library files"]
    end
    
    subgraph "Reason Categories"
        External["External Code<br/>Not project responsibility"]
        Generated["Generated Code<br/>Automatically created"]
        BuildArtifacts["Build Artifacts<br/>Temporary files"]
    end
    
    ThirdParty --> External
    JekyllSite --> BuildArtifacts
    ServiceWorker --> Generated
    WorkboxFiles --> Generated
```

**Sources:** [.eslintignore:1-4]()

| Ignored Path | Category | Justification |
|--------------|----------|---------------|
| `third_party` | External dependencies | Code not maintained by project |
| `_site` | Build artifacts | Jekyll-generated static site output |
| `sw.js` | Generated code | Service worker created by build process |
| `workbox-*.js` | Generated code | Workbox PWA library files |

**Sources:** [.eslintignore:1-4]()

## Tool Integration Workflow

The code quality tools work together in the development and build process to ensure consistent code standards.

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Editor as "Code Editor"
    participant ESLint as "ESLint"
    participant Prettier as "Prettier"
    participant Git as "Git Repository"
    
    Dev->>Editor: "Write/edit code"
    Editor->>Editor: "Apply .editorconfig settings"
    Editor->>Prettier: "Format on save (if configured)"
    Prettier->>Editor: "Apply .prettierrc formatting"
    
    Dev->>ESLint: "Run linting (manual/automatic)"
    ESLint->>ESLint: "Check .eslintignore exclusions"
    ESLint->>ESLint: "Apply .eslintrc.json rules"
    ESLint->>Dev: "Report errors and warnings"
    
    Dev->>Git: "Commit changes"
    Git->>ESLint: "Pre-commit hook (if configured)"
    ESLint->>Git: "Block commit if errors"
```

**Sources:** [.eslintrc.json:1-37](), [.prettierrc:1-10](), [.editorconfig:1-15](), [.eslintignore:1-4]()

### Configuration Coordination

The tools are configured to work harmoniously:

- **EditorConfig** and **Prettier** both enforce 2-space indentation and LF line endings
- **ESLint** and **Prettier** both require single quotes and semicolons
- **ESLint** ignores the same generated files that would cause formatting conflicts
- **Prettier's** 120-character line length accommodates ESLint's readability standards

**Sources:** [.eslintrc.json:15-33](), [.prettierrc:2-9](), [.editorconfig:6-7]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_config.yml](_config.yml)
- [_data/methods.yml](_data/methods.yml)
- [_data/options.yml](_data/options.yml)
- [worker/format.js](worker/format.js)

</details>



This document covers all configuration mechanisms in the de4js system, including Jekyll site configuration, deobfuscation method definitions, processing options, and how these configurations flow through the application. For information about the build system configuration, see [Build System](#5.1). For development environment configuration, see [Development Environment](#5.2).

## Configuration Architecture

The de4js system uses a multi-layered configuration approach with Jekyll data files for runtime options and YAML configuration for site-level settings.

### Configuration File Hierarchy

```mermaid
graph TD
    SiteConfig["_config.yml<br/>Site & Build Configuration"]
    MethodsData["_data/methods.yml<br/>Deobfuscation Methods"]
    OptionsData["_data/options.yml<br/>Processing Options"]
    
    subgraph "Runtime Usage"
        MainJS["main.js<br/>UI Controller"]
        FormatWorker["worker/format.js<br/>Format Worker"]
        DecodeWorker["worker/decode.js<br/>Decode Worker"]
    end
    
    SiteConfig --> MainJS
    MethodsData --> MainJS
    OptionsData --> MainJS
    OptionsData --> FormatWorker
    MethodsData --> DecodeWorker
```

Sources: [_config.yml:1-33](), [_data/methods.yml:1-29](), [_data/options.yml:1-22](), [worker/format.js:12-63]()

## Site Configuration

The primary site configuration is managed through Jekyll's `_config.yml`, which defines metadata, theme settings, and build parameters.

### Core Site Metadata

| Property | Value | Purpose |
|----------|-------|---------|
| `name` | de4js | Application identifier |
| `title` | de4js | Display title |
| `description` | JavaScript Deobfuscator and Unpacker | SEO description |
| `version` | 1.12.0 | Current version |
| `author` | Zzbaivong | Primary author |
| `baseurl` | /de4js | GitHub Pages path |

### Build Configuration

The Jekyll configuration includes several build-specific settings:

```yaml
# Theme and styling
theme: jekyll-theme-hacker
sass:
  style: compressed

# Analytics
google_analytics: UA-106940288-1

# Build exclusions
exclude: [
  "Gemfile", "Gemfile.lock", "node_modules",
  "package.json", "package-lock.json",
  "Dockerfile", "docker-compose.yml"
]
```

Sources: [_config.yml:1-33]()

## Deobfuscation Methods Configuration

The available deobfuscation methods are defined in `_data/methods.yml` as a list of key-value pairs that map internal method identifiers to user-facing display names.

### Method Registry

```mermaid
graph LR
    subgraph "Method Categories"
        BasicMethods["evalencode<br/>arrayencode<br/>obfuscatorio"]
        EncodingMethods["jsfuck<br/>jjencode<br/>aaencode<br/>urlencode"]
        PackerMethods["p_a_c_k_e_r<br/>javascriptobfuscator<br/>myobfuscate"]
        AdvancedMethods["wiseeval<br/>wisefunction<br/>cleansource"]
    end
    
    MethodsYML["_data/methods.yml"] --> BasicMethods
    MethodsYML --> EncodingMethods  
    MethodsYML --> PackerMethods
    MethodsYML --> AdvancedMethods
```

### Method Definitions

| Key | Display Name | Category |
|-----|--------------|----------|
| `evalencode` | Eval | Basic |
| `arrayencode` | Array | Basic |
| `obfuscatorio` | Obfuscator IO | Basic |
| `jsfuck` | JSFuck | Encoding |
| `jjencode` | JJencode | Encoding |
| `aaencode` | AAencode | Encoding |
| `urlencode` | URLencode | Encoding |
| `p_a_c_k_e_r` | Packer | Packer |
| `javascriptobfuscator` | JS Obfuscator | Packer |
| `wiseeval` | Wise Eval | Advanced |
| `cleansource` | Clean Source | Advanced |

Sources: [_data/methods.yml:1-29]()

## Processing Options Configuration

User interface options are defined in `_data/options.yml` with default states and display names.

### Option Definitions

| Key | Display Name | Default | Purpose |
|-----|--------------|---------|---------|
| `lineNumbers` | Line numbers | false | Show line numbers in output |
| `formatCode` | Format Code | true | Apply code beautification |
| `_unescape` | Unescape strings | false | Process escaped string literals |
| `methodChain` | Recover object-path | true | Reconstruct property access chains |
| `calc` | Execute expression | false | Evaluate mathematical expressions |
| `strMerge` | Merge strings | true | Combine string concatenations |
| `removeGrouping` | Remove grouping | false | Remove unnecessary parentheses |

### Option Usage Flow

```mermaid
graph TD
    OptionsYML["_data/options.yml<br/>Option Definitions"]
    UIControls["UI Checkboxes<br/>User Interface"]
    OptionsObject["options Object<br/>Runtime State"]
    
    subgraph "Worker Processing"
        FormatWorker["worker/format.js"]
        DecodeWorker["worker/decode.js"]
    end
    
    OptionsYML --> UIControls
    UIControls --> OptionsObject
    OptionsObject --> FormatWorker
    OptionsObject --> DecodeWorker
    
    subgraph "Format Worker Logic"
        FormatCodeCheck["options.formatCode<br/>Line 16"]
        LineNumbersCheck["options.lineNumbers<br/>Line 50"]
    end
    
    FormatWorker --> FormatCodeCheck
    FormatWorker --> LineNumbersCheck
```

Sources: [_data/options.yml:1-22](), [worker/format.js:16](), [worker/format.js:50]()

## Configuration Usage in Workers

The format worker demonstrates how configuration options control processing behavior.

### Format Code Option

The `formatCode` option controls whether code beautification is applied:

```javascript
if (!options.formatCode) {
  self.postMessage({
    result: source,
    highlight: true,
  });
  return;
}
```

When enabled, the worker imports and applies `js-beautify` with predefined settings [worker/format.js:28-33]().

### Line Numbers Option

The `lineNumbers` option controls output formatting in the syntax highlighting phase:

```javascript
if (options.lineNumbers) {
  source = source.split('\n');
  source = source.join('</code><code>');
  source = `<code>${source}</code>`;
}
```

Sources: [worker/format.js:16-22](), [worker/format.js:50-54]()

## Configuration Data Flow

```mermaid
graph TB
    subgraph "Configuration Sources"
        JekyllConfig["_config.yml<br/>Site Configuration"]
        MethodsConfig["_data/methods.yml<br/>Method Registry"]
        OptionsConfig["_data/options.yml<br/>Option Defaults"]
    end
    
    subgraph "Jekyll Processing"
        JekyllBuild["Jekyll Build Process"]
        DataAccess["{{ site.data }} Liquid Tags"]
    end
    
    subgraph "Client Runtime"
        UIGeneration["Dynamic UI Generation"]
        OptionState["Runtime Option State"]
        WorkerMessages["Worker Message Passing"]
    end
    
    subgraph "Processing Workers"
        FormatOptions["Format Worker Options"]
        DecodeOptions["Decode Worker Options"]
    end
    
    JekyllConfig --> JekyllBuild
    MethodsConfig --> DataAccess
    OptionsConfig --> DataAccess
    
    JekyllBuild --> UIGeneration
    DataAccess --> UIGeneration
    
    UIGeneration --> OptionState
    OptionState --> WorkerMessages
    
    WorkerMessages --> FormatOptions
    WorkerMessages --> DecodeOptions
```

Sources: [_config.yml:1-33](), [_data/methods.yml:1-29](), [_data/options.yml:1-22](), [worker/format.js:12-14]()

## Customization Guidelines

### Adding New Deobfuscation Methods

To add a new deobfuscation method:

1. Add an entry to `_data/methods.yml` with a unique key and display name
2. Implement the corresponding algorithm in the appropriate library file
3. Register the method in the decode worker's method dispatcher

### Modifying Processing Options

To add new processing options:

1. Define the option in `_data/options.yml` with key, name, and default state
2. Update the UI generation code to create corresponding form controls
3. Implement option handling in the relevant worker files
4. Update option passing between main thread and workers

### Site Configuration Changes

Site-level configuration changes in `_config.yml` require:

1. Updating the configuration file with new values
2. Rebuilding the Jekyll site to apply changes
3. Verifying that liquid template variables reference the correct configuration keys

Sources: [_data/methods.yml:1-29](), [_data/options.yml:1-22](), [_config.yml:1-33]()

---

# Page: Browser Extension

# Browser Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [userscript/de4js_helper.meta.js](userscript/de4js_helper.meta.js)
- [userscript/de4js_helper.user.js](userscript/de4js_helper.user.js)

</details>



## Purpose and Scope

This document covers the de4js browser extension (userscript) that enhances the core deobfuscation functionality by integrating with JSNice.org for advanced variable renaming and code beautification. The extension provides an additional "Unreadable" option in the de4js web interface that leverages external services for improved deobfuscation results.

For information about the core deobfuscation algorithms, see [Deobfuscation Engine](#4.2). For details about the main web interface, see [Web Interface](#4.1).

## Overview

The de4js helper is a Greasemonkey/Tampermonkey userscript that extends the functionality of the de4js web application. It enables cross-origin requests to JSNice.org, providing users with enhanced deobfuscation capabilities through variable renaming and advanced code analysis.

**Key Features:**
- Integration with JSNice.org API for variable renaming
- Automatic online/offline detection and UI adaptation  
- Real-time processing triggered by user interactions
- Seamless integration with existing de4js interface elements

## UserScript Architecture

```mermaid
graph TB
    subgraph "Browser Environment"
        TM["Tampermonkey/Greasemonkey<br/>Extension Manager"]
        DE4JS["de4js Web Application<br/>Main Interface"]
    end
    
    subgraph "UserScript Components"
        META["de4js_helper.meta.js<br/>Metadata & Version Info"]
        MAIN["de4js_helper.user.js<br/>Core Logic & Integration"]
    end
    
    subgraph "DOM Integration Points"
        NICIFY["nicify checkbox<br/>('#nicify')"]
        INPUT["input textarea<br/>('#input')"] 
        OUTPUT["output textarea<br/>('#readable')"]
        VIEW["view element<br/>('#view')"]
        NONE["none checkbox<br/>('#none')"]
    end
    
    subgraph "External Services"
        JSNICE["jsnice.org API<br/>/beautify endpoint"]
    end
    
    TM --> META
    TM --> MAIN
    MAIN --> DE4JS
    
    MAIN --> NICIFY
    MAIN --> INPUT
    MAIN --> OUTPUT  
    MAIN --> VIEW
    MAIN --> NONE
    
    MAIN --> JSNICE
```

Sources: [userscript/de4js_helper.user.js:1-89](), [userscript/de4js_helper.meta.js:1-7]()

## Installation and Configuration

### UserScript Metadata

The userscript is configured with specific metadata that defines its execution parameters:

| Property | Value | Purpose |
|----------|--------|---------|
| `@name` | de4js helper | Display name in extension managers |
| `@namespace` | https://baivong.github.io/de4js/ | Unique identifier namespace |
| `@match` | {{ site.url }}/de4js/ | Target URL pattern for execution |
| `@include` | localhost:4000/de4js/ | Local development environment |
| `@connect` | jsnice.org | Allowed cross-origin domain |
| `@grant` | GM_xmlhttpRequest | Required permissions for API calls |
| `@run-at` | document-idle | Execution timing |

Sources: [userscript/de4js_helper.user.js:3-21]()

### Required Permissions

The userscript requires specific browser permissions:
- `GM_xmlhttpRequest` / `GM.xmlHttpRequest` for cross-origin requests to JSNice.org
- Access to the de4js domain and localhost for development

## Core Functionality

### JSNice Integration Logic

```mermaid
flowchart TD
    START["User Input or Checkbox Change"]
    ONLINE{"isOnine() Check<br/>navigator.onLine"}
    GETTXT["Extract Text from<br/>view.textContent or input.value"]
    HASTXT{"Text Available?"}
    ADDWAIT["Add 'waiting' class<br/>to view element"]
    GMREQ["GM.xmlHttpRequest<br/>POST to jsnice.org/beautify"]
    RESPONSE{"Response Contains<br/>response.js?"}
    SUCCESS["Update output.value<br/>Trigger output.onchange()"]
    ERROR["Display 'Unknown error'<br/>in view.textContent"]
    RESET["Reset nicify.checked = false<br/>Set none.checked = true"]
    
    START --> ONLINE
    ONLINE -->|false| END["Exit - Offline"]
    ONLINE -->|true| GETTXT
    GETTXT --> HASTXT
    HASTXT -->|false| END
    HASTXT -->|true| ADDWAIT
    ADDWAIT --> GMREQ
    GMREQ --> RESPONSE
    RESPONSE -->|true| SUCCESS
    RESPONSE -->|false| ERROR
    SUCCESS --> RESET
    ERROR --> RESET
    RESET --> END
```

Sources: [userscript/de4js_helper.user.js:32-64]()

### DOM Element Integration

The userscript integrates with specific DOM elements in the de4js interface:

| Element | ID | Purpose | Usage |
|---------|----|---------| ------|
| `nicify` | #nicify | Checkbox to trigger JSNice | Event listener target |
| `input` | #input | Source code input area | Fallback text source |
| `output` | #readable | Processed output area | Result destination |
| `view` | #view | Display/preview area | Primary text source |
| `none` | #none | Default option checkbox | Reset state after processing |

Sources: [userscript/de4js_helper.user.js:25-30]()

## Event Handling System

### Event Listener Configuration

```mermaid
graph LR
    subgraph "Input Events"
        INPUTEV["input.addEventListener<br/>('input', jsnice)"]
    end
    
    subgraph "Checkbox Events"  
        CLICKEV["nicify.addEventListener<br/>('click', jsnice)"]
        CHANGEEV["nicify.addEventListener<br/>('onchange', jsnice)"]
    end
    
    subgraph "Network Events"
        ONLINEEV["window.addEventListener<br/>('online', isOnine)"]
        OFFLINEEV["window.addEventListener<br/>('offline', isOnine)"]
    end
    
    subgraph "Handler Functions"
        JSNICE["jsnice()<br/>Main processing function"]
        ISONLINE["isOnine()<br/>Status check & UI update"]
    end
    
    INPUTEV --> JSNICE
    CLICKEV --> JSNICE
    CHANGEEV --> JSNICE
    
    ONLINEEV --> ISONLINE
    OFFLINEEV --> ISONLINE
```

Sources: [userscript/de4js_helper.user.js:74-88]()

## API Integration

### JSNice.org Request Configuration

The userscript makes POST requests to the JSNice.org API with specific parameters:

```
URL: http://jsnice.org/beautify
Method: POST
Parameters:
  - pretty=0 (disable pretty printing)
  - rename=1 (enable variable renaming)  
  - types=0 (disable type inference)
  - packers=0 (disable packer detection)
  - transpile=0 (disable transpilation)
  - suggest=0 (disable suggestions)
Data: Raw JavaScript source code
```

The API response is expected in JSON format with the processed JavaScript in the `response.js` field.

Sources: [userscript/de4js_helper.user.js:38-48]()

### Online/Offline State Management

The `isOnine()` function manages the availability of JSNice integration based on network connectivity:

- Monitors `navigator.onLine` status
- Disables/enables the `nicify` checkbox based on connectivity
- Automatically updates UI state when network status changes
- Prevents API calls when offline

Sources: [userscript/de4js_helper.user.js:66-69](), [userscript/de4js_helper.user.js:86-88]()

## Error Handling

The userscript implements error handling at multiple levels:

1. **Network Connectivity**: Prevents execution when offline
2. **Input Validation**: Checks for empty or missing input text  
3. **API Response Validation**: Verifies JSNice response structure
4. **Error Display**: Shows "Unknown error" message for failed requests
5. **State Reset**: Ensures UI returns to consistent state after operations

Sources: [userscript/de4js_helper.user.js:32-64]()

---

# Page: Dependencies and Third-Party Libraries

# Dependencies and Third-Party Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [third_party/clipboard-js/clipboard.min.js](third_party/clipboard-js/clipboard.min.js)
- [third_party/highlight-js/highlight.min.js](third_party/highlight-js/highlight.min.js)
- [third_party/js-beautify/beautify.min.js](third_party/js-beautify/beautify.min.js)
- [third_party/mathjs/math.min.js](third_party/mathjs/math.min.js)

</details>



This document provides a comprehensive overview of all external dependencies and third-party libraries used in the de4js JavaScript deobfuscator project. It covers both runtime JavaScript libraries and build-time dependencies, explaining their roles, integration patterns, and management strategies.

For information about the build system configuration, see [Build System](#5.1). For details about development environment setup, see [Development Environment](#5.2).

## Overview

De4js integrates several categories of external dependencies to provide its full functionality:

- **Runtime JavaScript libraries** for core application features (syntax highlighting, code beautification, mathematical operations)
- **Build-time dependencies** for static site generation and PWA functionality  
- **Git submodules** for specialized deobfuscation algorithms
- **Development tooling** for code quality and build automation

## Runtime JavaScript Dependencies

The application includes four major third-party JavaScript libraries bundled in the `third_party/` directory, each serving specific functionality within the deobfuscation workflow.

### Core Libraries Integration

```mermaid
graph TB
    subgraph "Main Application"
        main["main.js"]
        workers["Web Workers"]
        ui["User Interface"]
    end
    
    subgraph "Third-party Libraries"
        hljs["highlight.js<br/>v10.4.0"]
        mathjs["math.js<br/>v8.0.1"] 
        clipjs["clipboard.js<br/>v2.0.6"]
        beautify["js-beautify<br/>v1.13.0"]
    end
    
    subgraph "Core Features"
        syntax["Syntax Highlighting"]
        math["Mathematical Operations"]
        copy["Copy to Clipboard"]
        format["Code Formatting"]
    end
    
    main --> hljs
    main --> clipjs
    workers --> mathjs
    workers --> beautify
    
    hljs --> syntax
    mathjs --> math
    clipjs --> copy
    beautify --> format
    
    syntax --> ui
    math --> workers
    copy --> ui
    format --> ui
```

Sources: [third_party/highlight-js/highlight.min.js:1-10](), [third_party/mathjs/math.min.js:1-26](), [third_party/clipboard-js/clipboard.min.js:1-7](), [third_party/js-beautify/beautify.min.js:1-2]()

### Highlight.js - Syntax Highlighting

**Version**: 10.4.0  
**License**: BSD-3-Clause  
**Purpose**: Provides syntax highlighting for JavaScript code display

The library supports multiple programming languages and is used to enhance the visual presentation of deobfuscated code. It includes built-in support for:

- JavaScript/ECMAScript
- Multiple other languages (Apache, Bash, C/C++, C#, CSS, CoffeeScript, etc.)

**Integration**: Loaded directly in the main application thread for immediate code highlighting after deobfuscation.

Sources: [third_party/highlight-js/highlight.min.js:1-6]()

### Math.js - Mathematical Computations

**Version**: 8.0.1  
**License**: Apache License 2.0  
**Purpose**: Handles complex mathematical operations during deobfuscation

This library provides:
- Complex number arithmetic
- Matrix operations  
- Advanced mathematical functions
- Expression parsing and evaluation

**Integration**: Primarily used within Web Workers for computationally intensive deobfuscation algorithms that require mathematical operations.

Sources: [third_party/mathjs/math.min.js:1-26]()

### Clipboard.js - Copy Functionality

**Version**: 2.0.6  
**License**: MIT  
**Purpose**: Enables copying deobfuscated code to system clipboard

Features:
- Cross-browser clipboard access
- Fallback mechanisms for older browsers
- Event-driven copy operations

**Integration**: Bound to UI copy buttons and keyboard shortcuts in the main application interface.

Sources: [third_party/clipboard-js/clipboard.min.js:1-7]()

### JS Beautify - Code Formatting

**Version**: 1.13.0  
**License**: MIT  
**Purpose**: Formats and beautifies JavaScript code output

Capabilities:
- JavaScript code formatting
- Configurable indentation and style options
- HTML and CSS formatting support

**Integration**: Used in Web Workers to format deobfuscated code before presentation to the user.

Sources: [third_party/js-beautify/beautify.min.js:1-2]()

## Git Submodules

De4js uses Git submodules to incorporate specialized deobfuscation algorithms maintained in separate repositories.

### NotSoWise Submodule

**Repository**: https://github.com/FAKE1007/NotSoWise.git  
**Purpose**: Provides deobfuscation capabilities for WiseLoop-obfuscated JavaScript

This submodule contains algorithms specifically designed to reverse WiseLoop obfuscation patterns, extending de4js's capabilities beyond its built-in deobfuscation methods.

**Integration**: Referenced as a Git submodule and integrated into the build process.

Sources: [.gitmodules:1-4]()

## Build-Time Dependencies

The project relies on several build-time dependencies for development and deployment workflows.

### Dependency Categories

```mermaid
graph TB
    subgraph "Build Environment"
        ruby["Ruby Environment"]
        node["Node.js Environment"]
        docker["Docker Environment"]
    end
    
    subgraph "Ruby Dependencies"
        jekyll["Jekyll<br/>Static Site Generator"]
        bundler["Bundler<br/>Gem Management"]
        gems["GitHub Pages Gems"]
    end
    
    subgraph "Node.js Dependencies"
        workbox["Workbox CLI<br/>Service Worker Generation"]
        npm["NPM Packages<br/>Build Tools"]
    end
    
    subgraph "Development Tools"
        eslint[".eslintrc<br/>Code Linting"]
        prettier[".prettierrc<br/>Code Formatting"]
        vscode["VS Code Config"]
    end
    
    ruby --> jekyll
    ruby --> bundler
    bundler --> gems
    
    node --> workbox
    node --> npm
    
    jekyll --> build["Static Site Build"]
    workbox --> pwa["PWA Generation"]
    
    eslint --> quality["Code Quality"]
    prettier --> quality
    vscode --> quality
```

Sources: [README.md:57-78](), [README.md:76-78]()

### Jekyll Static Site Generator

**Language**: Ruby  
**Purpose**: Builds the static website and handles templating

Jekyll transforms the source files into a deployable static website, processing:
- Markdown content
- Liquid templates
- SCSS stylesheets
- Configuration files

**Dependencies**: Requires Ruby 2.1.0+ and various Ruby gems specified in the Gemfile.

Sources: [README.md:57-69]()

### Workbox CLI

**Language**: JavaScript/Node.js  
**Purpose**: Generates service workers for PWA functionality

Workbox creates the service worker implementation that enables:
- Offline functionality
- Caching strategies
- Progressive Web App features

**Installation**: Installed globally via npm.

Sources: [README.md:76-78]()

## Dependency Integration Patterns

### File Organization Strategy

```mermaid
graph TB
    subgraph "Repository Structure"
        root["/"]
        tp["third_party/"]
        src["Source Files"]
        config["Config Files"]
    end
    
    subgraph "Third-party Directory"
        tpjs["JavaScript Libraries"]
        tpmin["Minified Versions"]
        tplic["License Files"]
    end
    
    subgraph "Integration Methods"
        direct["Direct Script Inclusion"]
        module["Module Loading"]
        worker["Web Worker Integration"]
    end
    
    root --> tp
    root --> src
    root --> config
    
    tp --> tpjs
    tp --> tpmin
    tp --> tplic
    
    tpjs --> direct
    tpjs --> module
    tpjs --> worker
    
    src --> direct
    src --> module
    src --> worker
```

Sources: [third_party/highlight-js/highlight.min.js](), [third_party/mathjs/math.min.js](), [third_party/clipboard-js/clipboard.min.js](), [third_party/js-beautify/beautify.min.js]()

### Loading and Initialization

The application employs different loading strategies based on where dependencies are used:

| Library | Loading Method | Context | Purpose |
|---------|---------------|---------|---------|
| `highlight.js` | Direct script inclusion | Main thread | Immediate syntax highlighting |
| `math.js` | Web Worker import | Worker thread | Mathematical computations |
| `clipboard.js` | Direct script inclusion | Main thread | UI interactions |
| `js-beautify` | Web Worker import | Worker thread | Code formatting |

## License Compliance

All third-party dependencies use permissive open-source licenses compatible with the project's MIT license:

| Dependency | License | Copyright |
|------------|---------|-----------|
| Highlight.js | BSD-3-Clause | Ivan Sagalaev (2006-2020) |
| Math.js | Apache 2.0 | Jos de Jong (2013-2020) |
| Clipboard.js | MIT | Zeno Rocha |
| JS Beautify | MIT | beautify-web contributors |
| NotSoWise | [Varies] | FAKE1007 |

Sources: [third_party/highlight-js/highlight.min.js:3-5](), [third_party/mathjs/math.min.js:12-25](), [third_party/clipboard-js/clipboard.min.js:5-6](), [third_party/js-beautify/beautify.min.js:1]()

## Dependency Management

### Version Control Strategy

The project uses different strategies for managing different types of dependencies:

- **JavaScript libraries**: Vendored in `third_party/` directory with minified versions
- **Build dependencies**: Managed through package managers (npm, bundler)
- **Git submodules**: Referenced with specific commit hashes
- **Development tools**: Configuration files in repository root

### Update and Maintenance

Dependency updates require:

1. **JavaScript libraries**: Manual download and replacement of minified files
2. **Build dependencies**: Package manager updates (`npm update`, `bundle update`)
3. **Git submodules**: Explicit commit hash updates
4. **Security scanning**: Regular review of known vulnerabilities

Sources: [README.md:50-96](), [.gitmodules:1-4]()