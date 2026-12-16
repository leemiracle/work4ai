<!-- source: DeepWiki mcp.deepwiki.com · repo willnode/deobfuscator · page 5 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This document provides a comprehensive guide for developers who want to contribute to or modify the JavaScript deobfuscator tool. It covers the development environment setup, build system, toolchain, and workflow processes needed to work with the codebase effectively.

For detailed information about specific aspects of development, see:
- Build system configuration and npm workflows: [Build Configuration](#5.1)
- Automated deployment and CI processes: [CI/CD Pipeline](#5.2)  
- Project configuration files and settings: [Project Configuration](#5.3)

## Development Environment Overview

The deobfuscator tool is built as a modern web application using a JavaScript-based development stack. The development environment is designed for rapid iteration and easy deployment to GitHub Pages.

**Development Environment Architecture**
```mermaid
graph TB
    subgraph "Development Tools"
        NodeJS["Node.js Runtime"]
        NPM["npm Package Manager"]
        Vite["vite ^4.3.9<br/>Development Server"]
    end
    
    subgraph "Source Code"
        PackageJSON["package.json<br/>Project Configuration"]
        SrcIndex["src/index.js<br/>Main Application"]
        SrcTools["src/tools.js<br/>Deobfuscation Logic"]
        IndexHTML["index.html<br/>Application Shell"]
    end
    
    subgraph "Dependencies"
        Monaco["monaco-editor ^0.39.0"]
        JSBeautify["js-beautify ^1.14.8"]
        TypesBeautify["@types/js-beautify ^1.13.3"]
    end
    
    subgraph "Build Output"
        DistFolder["dist/<br/>Production Build"]
        DevServer["http://localhost:*<br/>Development Server"]
    end
    
    NodeJS --> NPM
    NPM --> PackageJSON
    PackageJSON --> Monaco
    PackageJSON --> JSBeautify
    PackageJSON --> TypesBeautify
    PackageJSON --> Vite
    
    Vite --> SrcIndex
    Vite --> SrcTools
    Vite --> IndexHTML
    
    Vite --> DevServer
    Vite --> DistFolder
```

Sources: [package.json:1-17](), [.github/workflows/build.yml:1-21]()

## Development Workflow

The development workflow follows standard npm-based patterns with Vite providing fast development iteration and optimized production builds.

**Development Workflow Process**
```mermaid
flowchart TD
    subgraph "Development Phase"
        Clone["git clone repository"]
        Install["npm install"]
        Start["npm start<br/>(vite serve)"]
        DevServer["Development Server<br/>localhost:port"]
        CodeEdit["Edit src/ files"]
    end
    
    subgraph "Build Phase"
        Build["npm run build<br/>(vite build --base=./)"]
        DistGenerated["dist/ folder created"]
        Preview["npm run preview<br/>(vite preview)"]
    end
    
    subgraph "Deployment Phase"
        Push["git push to master"]
        CI["GitHub Actions Build CI"]
        Deploy["Deploy to gh-pages branch"]
        LiveSite["GitHub Pages Live Site"]
    end
    
    Clone --> Install
    Install --> Start
    Start --> DevServer
    DevServer --> CodeEdit
    CodeEdit --> DevServer
    
    CodeEdit --> Build
    Build --> DistGenerated
    DistGenerated --> Preview
    
    Build --> Push
    Push --> CI
    CI --> Deploy
    Deploy --> LiveSite
```

Sources: [package.json:3-6](), [.github/workflows/build.yml:8-20]()

## Technology Stack

The project uses a focused set of modern web development tools optimized for building and deploying client-side applications.

| Component | Package | Version | Purpose |
|-----------|---------|---------|---------|
| **Build System** | `vite` | ^4.3.9 | Development server and bundler |
| **Code Editor** | `monaco-editor` | ^0.39.0 | In-browser code editing interface |
| **Code Formatting** | `js-beautify` | ^1.14.8 | JavaScript code beautification |
| **Type Definitions** | `@types/js-beautify` | ^1.13.3 | TypeScript definitions for js-beautify |
| **Runtime** | Browser | N/A | Client-side execution environment |

**Technology Integration Map**
```mermaid
graph LR
    subgraph "Build Tools"
        ViteServe["vite serve"]
        ViteBuild["vite build --base=./"]
        VitePreview["vite preview"]
    end
    
    subgraph "Application Dependencies"
        MonacoEditor["monaco-editor"]
        JSBeautify["js-beautify"]
        BeautifyTypes["@types/js-beautify"]
    end
    
    subgraph "Source Files"
        SrcIndexJS["src/index.js"]
        SrcToolsJS["src/tools.js"]
        MainHTML["index.html"]
    end
    
    subgraph "Output Targets"
        DevLocalhost["Development: localhost"]
        ProdDist["Production: dist/"]
        GHPages["Deployment: GitHub Pages"]
    end
    
    ViteServe --> SrcIndexJS
    ViteServe --> SrcToolsJS
    ViteServe --> MainHTML
    ViteServe --> DevLocalhost
    
    ViteBuild --> SrcIndexJS
    ViteBuild --> SrcToolsJS
    ViteBuild --> MainHTML
    ViteBuild --> ProdDist
    
    SrcIndexJS --> MonacoEditor
    SrcToolsJS --> JSBeautify
    BeautifyTypes --> JSBeautify
    
    ProdDist --> GHPages
```

Sources: [package.json:8-16](), [package-lock.json:536-984]()

## Getting Started with Development

### Prerequisites

- **Node.js** (version 12 or higher based on engine requirements)
- **npm** (comes with Node.js)
- **Git** for version control

### Initial Setup

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd deobfuscator
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Start development server:**
   ```bash
   npm start
   ```

### Available npm Scripts

The project defines three main npm scripts in [package.json:3-7]():

| Script | Command | Purpose |
|--------|---------|---------|
| `npm start` | `vite serve` | Start development server with hot reloading |
| `npm run build` | `vite build --base=./` | Build for production with relative paths |
| `npm run preview` | `vite preview` | Preview production build locally |

### Development Server Features

When running `npm start`, Vite provides:
- **Hot Module Replacement (HMR)** for instant updates
- **TypeScript support** with type checking
- **Monaco Editor integration** with full language services
- **Fast bundling** using esbuild internally

### Project Structure for Development

```
deobfuscator/
├── src/
│   ├── index.js          # Main application entry point
│   └── tools.js          # Deobfuscation function implementations
├── index.html            # Application HTML shell
├── package.json          # Project configuration and dependencies
├── package-lock.json     # Locked dependency versions
└── .github/
    └── workflows/
        └── build.yml     # CI/CD automation
```

### Build Configuration

The build system uses Vite with specific configuration for GitHub Pages deployment. The `--base=./` flag in the build script ensures all asset paths are relative, which is required for GitHub Pages hosting.

Sources: [package.json:1-17](), [.github/workflows/build.yml:1-21](), [package-lock.json:652-698]()

---

