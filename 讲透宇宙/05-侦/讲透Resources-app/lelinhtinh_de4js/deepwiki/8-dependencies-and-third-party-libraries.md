<!-- source: DeepWiki mcp.deepwiki.com · repo lelinhtinh/de4js · page 8 Dependencies and Third-Party Libraries · fetched 2026-11-16 -->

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