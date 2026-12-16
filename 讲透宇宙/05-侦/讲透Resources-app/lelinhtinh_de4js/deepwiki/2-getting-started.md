<!-- source: DeepWiki mcp.deepwiki.com · repo lelinhtinh/de4js · page 2 Getting Started · fetched 2026-11-16 -->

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

