<!-- source: DeepWiki mcp.deepwiki.com · repo piersdeseilligny/betterfountain · page 11 Build and Development · fetched 2026-11-12 -->

# Build and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- package-lock.json
- package.json

</details>



This document provides a comprehensive guide for building, testing, and extending the BetterFountain extension. It covers the TypeScript compilation process, asset bundling, build scripts, testing infrastructure, and development workflows.

For specific build subsystems, see:
- [Build System](#11.1) - TypeScript compilation and webpack configuration
- [Dependencies](#11.2) - Runtime and development dependencies reference
- [Extension Packaging](#11.3) - VSIX packaging and dual-mode support

## Overview

BetterFountain uses a TypeScript-based build system with webpack for bundling webview assets. The extension supports both desktop and web modes (VS Code browser), requiring careful handling of platform-specific dependencies and build outputs.

**Sources:** [package.json:1-521]()

## Development Environment Setup

### Prerequisites

The extension requires the following development environment:

| Component | Version | Purpose |
|-----------|---------|---------|
| Node.js | 8+ | Runtime environment |
| TypeScript | ^4.9.5 | Language compiler |
| VS Code | ^1.62.0 | Target platform |
| npm | Latest | Package management |

### Installation

Clone the repository and install dependencies:

```bash
git clone https://github.com/piersdeseilligny/betterfountain
cd betterfountain
npm install
```

**Sources:** [package.json:36-38](), [package.json:481-520]()

## Build Process Overview

```mermaid
graph TB
    subgraph "Source Files"
        TS["TypeScript Files<br/>src/**/*.ts"]
        WebviewTS["Webview TypeScript<br/>webviews/src/*.ts"]
        WebviewHTML["Webview HTML/CSS<br/>webviews/src/*.html<br/>webviews/src/*.css"]
        PDFJS["PDF.js Library<br/>webviews/src/pdfjs/**"]
        Fonts["Courier Prime Fonts<br/>src/courierprime/*.ttf"]
        Texture["Noise Texture<br/>src/noisetexture.png"]
    end
    
    subgraph "Build Tools"
        TSC["tsc -p ./"]
        Webpack["webpack<br/>stats.webpack.config.js"]
        Copyfiles["copyfiles"]
    end
    
    subgraph "Intermediate Output"
        WebviewOut["webviews/out/*"]
    end
    
    subgraph "Final Output"
        OutJS["out/**/*.js<br/>Compiled Extension"]
        OutWebviews["out/webviews/*<br/>Bundled Webviews"]
        OutFonts["out/*.ttf<br/>Font Files"]
        OutTexture["out/noisetexture.png"]
        OutPDFJS["out/webviews/pdfjs/**"]
    end
    
    TS --> TSC
    TSC --> OutJS
    
    WebviewTS --> Webpack
    WebviewHTML --> Copyfiles
    WebviewHTML --> Webpack
    
    Webpack --> WebviewOut
    Copyfiles --> WebviewOut
    
    WebviewOut --> Copyfiles
    Copyfiles --> OutWebviews
    
    Fonts --> Copyfiles
    Copyfiles --> OutFonts
    
    Texture --> Copyfiles
    Copyfiles --> OutTexture
    
    PDFJS --> Copyfiles
    Copyfiles --> OutPDFJS
```

**Build Process Flow**

The build process consists of four parallel pipelines:

1. **TypeScript Compilation**: Main extension code (`src/**/*.ts`) compiles via `tsc` to `out/**/*.js`
2. **Webview Bundling**: Webview TypeScript and HTML/CSS bundle via webpack to `webviews/out`, then copy to `out/webviews`
3. **Font Pipeline**: Courier Prime fonts copy from `src/courierprime/*.ttf` to `out/*.ttf`
4. **Asset Pipeline**: Static assets (texture, PDF.js) copy to `out/` directory

**Sources:** [package.json:470-476]()

## Build Scripts Reference

### npm Scripts

The `package.json` defines the following build scripts:

| Script | Command | Purpose |
|--------|---------|---------|
| `vscode:prepublish` | `npm run compile` | Pre-publish hook, runs full build |
| `compile` | Multi-step compilation | Full build: TypeScript + webviews + assets |
| `compilewebviews` | Copyfiles + webpack | Build webview assets only |
| `watch` | `npm run compile` | Watch mode (currently just runs compile) |
| `test` | `node node_modules/jest/bin/jest.js` | Run Jest test suite |
| `open-in-browser` | `vscode-test-web --extensionDevelopmentPath=. .` | Launch extension in browser mode |

### Main Compile Script

The `compile` script executes a sequential build pipeline:

```bash
tsc -p ./ && 
npm run compilewebviews && 
copyfiles -u 2 webviews/out/* out/webviews && 
copyfiles -u 1 src/courierprime/*.ttf out && 
copyfiles -u 1 src/noisetexture.png out && 
copyfiles -u 2 "webviews/src/pdfjs/**" out/webviews
```

**Sources:** [package.json:470-476]()

## TypeScript Configuration

```mermaid
graph LR
    TSConfig["tsconfig.json<br/>TypeScript Config"]
    TSC["TypeScript Compiler<br/>tsc -p ./"]
    SrcFiles["src/**/*.ts"]
    OutFiles["out/**/*.js"]
    
    TSConfig -->|configures| TSC
    SrcFiles -->|input| TSC
    TSC -->|output| OutFiles
    
    TSConfig -.->|"target: ES2019<br/>module: commonjs<br/>outDir: out"| OutFiles
```

The TypeScript configuration controls:
- **Target**: ES2019 for modern JavaScript features
- **Module System**: CommonJS for Node.js compatibility
- **Output Directory**: `out/` for compiled JavaScript
- **Source Maps**: Enabled for debugging
- **Declaration Files**: Not generated (extension-only, not a library)

The compiler processes all TypeScript files under `src/` directory, preserving the directory structure in the output.

**Sources:** [package.json:471-473]()

## Webview Build Pipeline

```mermaid
graph TB
    subgraph "Source"
        StatsTS["webviews/src/stats.ts<br/>Statistics UI Logic"]
        StatsHTML["webviews/src/stats.html<br/>Statistics Template"]
        StatsCSS["webviews/src/stats.css<br/>Statistics Styles"]
        CheatHTML["webviews/src/cheatsheet.html"]
        CheatCSS["webviews/src/cheatsheet.css"]
    end
    
    subgraph "Webpack Configuration"
        WebpackConfig["webviews/stats.webpack.config.js<br/>Bundler Config"]
    end
    
    subgraph "Build Process"
        CopyHTML["copyfiles -u 2<br/>webviews/src/*.html<br/>webviews/src/*.css<br/>→ webviews/out"]
        WebpackBuild["webpack<br/>Bundle TypeScript + Dependencies"]
    end
    
    subgraph "Intermediate"
        OutHTML["webviews/out/*.html"]
        OutCSS["webviews/out/*.css"]
        OutJS["webviews/out/*.bundle.js<br/>Bundled JavaScript"]
    end
    
    subgraph "Final"
        FinalWebviews["out/webviews/*<br/>All Webview Assets"]
    end
    
    StatsTS --> WebpackConfig
    WebpackConfig --> WebpackBuild
    WebpackBuild --> OutJS
    
    StatsHTML --> CopyHTML
    StatsCSS --> CopyHTML
    CheatHTML --> CopyHTML
    CheatCSS --> CopyHTML
    CopyHTML --> OutHTML
    CopyHTML --> OutCSS
    
    OutHTML --> FinalWebviews
    OutCSS --> FinalWebviews
    OutJS --> FinalWebviews
```

### Webpack Configuration

The webpack build specifically targets `webviews/src/stats.ts`, bundling it with dependencies like D3.js, jQuery, and DataTables. The configuration:

- **Entry Point**: `webviews/src/stats.ts`
- **Output**: `webviews/out/stats.bundle.js`
- **Loaders**: `ts-loader` for TypeScript, `imports-loader` for jQuery globals, `style-loader` and `css-loader` for styles
- **Target**: Web browser environment

**Sources:** [package.json:472-473](), [package.json:494-506]()

## Asset Pipeline

### Font Handling

Courier Prime fonts are essential for PDF generation and must be available at runtime:

```mermaid
graph LR
    FontSrc["src/courierprime/<br/>CourierPrime-Regular.ttf<br/>CourierPrime-Bold.ttf<br/>CourierPrime-Italic.ttf<br/>CourierPrime-BoldItalic.ttf"]
    
    Copyfiles["copyfiles -u 1"]
    
    FontOut["out/<br/>*.ttf files"]
    
    FontSrc --> Copyfiles
    Copyfiles --> FontOut
```

The `-u 1` flag removes one directory level from the path, copying fonts directly to `out/` rather than `out/src/courierprime/`.

### Static Assets

Additional assets copied during build:

| Asset | Source | Destination | Purpose |
|-------|--------|-------------|---------|
| Noise Texture | `src/noisetexture.png` | `out/noisetexture.png` | Live preview paper texture |
| PDF.js Library | `webviews/src/pdfjs/**` | `out/webviews/pdfjs/**` | PDF preview rendering |

**Sources:** [package.json:473]()

## Extension Entry Points

```mermaid
graph TB
    subgraph "Package Configuration"
        Main["main: ./out/extension"]
        Browser["browser: ./out/extension"]
    end
    
    subgraph "Platform Selection"
        Desktop["VS Code Desktop"]
        Web["VS Code Web/Browser"]
    end
    
    subgraph "Compiled Output"
        ExtensionJS["out/extension.js<br/>Compiled from src/extension.ts"]
    end
    
    Desktop -->|loads| Main
    Web -->|loads| Browser
    Main --> ExtensionJS
    Browser --> ExtensionJS
    
    ExtensionJS -.->|"activate()<br/>deactivate()"| ExportFuncs["Exported Functions"]
```

### Dual-Mode Support

The extension supports both desktop and web environments through dual entry points:

- **`main`**: `./out/extension` - Used by VS Code desktop
- **`browser`**: `./out/extension` - Used by VS Code web

Both entry points reference the same compiled module (`out/extension.js`), which must handle platform-specific features conditionally at runtime. This is particularly important for features like file system access and Node.js-specific dependencies.

**Sources:** [package.json:50-51]()

## Activation Events

The extension activates on specific triggers defined in `activationEvents`:

```mermaid
graph LR
    subgraph "Activation Triggers"
        Lang["onLanguage:fountain"]
        Cmds["Command Triggers<br/>fountain.livepreview<br/>fountain.pdfpreview<br/>fountain.exportpdf<br/>fountain.exporthtml<br/>fountain.exportpdfdebug<br/>fountain.exportpdfcustom"]
        View["onView:fountain-cheatsheet"]
        Panel["onWebviewPanel:fountainPreview"]
    end
    
    subgraph "Extension Lifecycle"
        Activate["extension.ts<br/>activate() called"]
    end
    
    Lang --> Activate
    Cmds --> Activate
    View --> Activate
    Panel --> Activate
```

The extension activates when:
- A `.fountain` or `.spmd` file is opened
- Any Fountain command is invoked
- The cheatsheet view is opened
- A fountain preview panel is restored

**Sources:** [package.json:39-49]()

## Testing Infrastructure

```mermaid
graph TB
    subgraph "Test Configuration"
        Jest["Jest Test Runner"]
        TSJest["ts-jest<br/>TypeScript Preprocessor"]
    end
    
    subgraph "Test Execution"
        TestScript["npm run test"]
        JestBin["node node_modules/jest/bin/jest.js"]
    end
    
    subgraph "Test Files"
        TestSpecs["**/*.test.ts<br/>Test Specifications"]
    end
    
    TestScript --> JestBin
    JestBin --> Jest
    Jest --> TSJest
    TSJest --> TestSpecs
```

### Test Setup

The extension uses Jest with TypeScript support:

- **Test Runner**: Jest ^24.9.0
- **TypeScript Integration**: ts-jest ^24.3.0
- **Test Pattern**: `**/*.test.ts` files
- **Execution**: `npm run test` or `npm test`

Jest is configured to compile TypeScript tests on-the-fly using ts-jest, allowing tests to be written in TypeScript alongside the extension code.

**Sources:** [package.json:475](), [package.json:499-502]()

## Development Workflow

### Local Development

1. **Install Dependencies**
   ```bash
   npm install
   ```

2. **Build Extension**
   ```bash
   npm run compile
   ```

3. **Launch Extension Host**
   - Press F5 in VS Code
   - Or use "Run > Start Debugging"
   - Opens Extension Development Host window

4. **Iterative Development**
   - Make code changes
   - Run `npm run compile` (or use watch mode if configured)
   - Reload Extension Development Host (Ctrl+R / Cmd+R)

### Browser Development

For testing web compatibility:

```bash
npm run open-in-browser
```

This launches the extension in VS Code's web environment, useful for testing browser-mode compatibility and identifying Node.js-specific dependencies that need conditional handling.

**Sources:** [package.json:476]()

## Build Output Structure

```mermaid
graph TB
    subgraph "out/ Directory"
        ExtJS["extension.js<br/>Main Extension Entry"]
        ConfigJS["configloader.js"]
        UtilsJS["utils.js"]
        ParserJS["afterwriting-parser.js"]
        PDFJS["pdf/pdfmaker.js"]
        ProvidersDir["providers/**/*.js"]
        Fonts["*.ttf<br/>Courier Prime Fonts"]
        Texture["noisetexture.png"]
        
        subgraph "out/webviews/"
            StatsBundle["stats.bundle.js"]
            StatsHTML["stats.html"]
            StatsCSS["stats.css"]
            CheatHTML["cheatsheet.html"]
            CheatCSS["cheatsheet.css"]
            PDFJSLib["pdfjs/**<br/>PDF.js Library"]
        end
    end
```

The `out/` directory contains:

| Path | Content | Source |
|------|---------|--------|
| `out/*.js` | Compiled TypeScript extension code | `src/**/*.ts` |
| `out/webviews/*.bundle.js` | Bundled webview JavaScript | `webviews/src/*.ts` |
| `out/webviews/*.html` | Webview HTML templates | `webviews/src/*.html` |
| `out/webviews/*.css` | Webview stylesheets | `webviews/src/*.css` |
| `out/*.ttf` | Courier Prime fonts | `src/courierprime/*.ttf` |
| `out/noisetexture.png` | Paper texture image | `src/noisetexture.png` |
| `out/webviews/pdfjs/**` | PDF.js library files | `webviews/src/pdfjs/**` |

**Sources:** [package.json:473]()

## Dependencies Overview

### Production Dependencies

The extension requires these runtime dependencies:

| Package | Version | Purpose |
|---------|---------|---------|
| `pdfkit` | ^0.12.3 | PDF document generation |
| `textbox-for-pdfkit` | ^0.2.1 | Text layout for PDFKit |
| `font-finder` | ^1.1.0 | System font detection |
| `he` | ^1.2.0 | HTML entity encoding/decoding |
| `diff` | ^5.0.0 | Text difference calculation |
| `base64-stream` | ^1.0.0 | Base64 encoding streams |
| `username` | ^5.1.0 | Current user detection |
| `readability-scores` | ^1.0.8 | Text readability analysis |
| `vscode-extension-telemetry` | ^0.3.2 | Usage telemetry |
| `@vscode/codicons` | ^0.0.32 | VS Code icon library |

### Development Dependencies

Key development dependencies:

| Package | Version | Purpose |
|---------|---------|---------|
| `typescript` | ^4.9.5 | TypeScript compiler |
| `@types/vscode` | ^1.62.0 | VS Code API type definitions |
| `webpack` | ^5.54.0 | Module bundler |
| `webpack-cli` | ^5.0.1 | Webpack command-line interface |
| `copyfiles` | ^2.4.1 | Cross-platform file copying |
| `jest` | ^24.9.0 | Testing framework |
| `ts-jest` | ^24.3.0 | TypeScript preprocessor for Jest |
| `d3` | ^5.16.0 | Data visualization (webviews) |
| `jquery` | ^3.6.0 | DOM manipulation (webviews) |
| `datatables.net` | ^1.10.25 | Data tables (webviews) |

For detailed dependency information, see [Dependencies](#11.2).

**Sources:** [package.json:481-520]()

## Package Metadata

```mermaid
graph TB
    subgraph "Extension Identity"
        Name["name: betterfountain"]
        Display["displayName: Better Fountain"]
        Publisher["publisher: piersdeseilligny"]
        Version["version: 1.14.0"]
    end
    
    subgraph "Distribution"
        VSIX["VSIX Package"]
        Marketplace["VS Code Marketplace"]
    end
    
    subgraph "Repository"
        GitHub["github.com/piersdeseilligny/betterfountain"]
        Issues["GitHub Issues"]
        Sponsors["GitHub Sponsors"]
    end
    
    Name --> VSIX
    Display --> VSIX
    Publisher --> VSIX
    Version --> VSIX
    
    VSIX --> Marketplace
    
    GitHub -.->|source| VSIX
    Issues -.->|bug reports| GitHub
    Sponsors -.->|funding| Publisher
```

### Extension Metadata

Key package configuration fields:

- **Name**: `betterfountain` (unique identifier)
- **Display Name**: "Better Fountain" (user-facing name)
- **Publisher**: `piersdeseilligny`
- **Version**: `1.14.0` (semantic versioning)
- **License**: MIT
- **Categories**: Programming Languages, Other
- **Keywords**: screenwriting, fountain, screenplay, pdf

### Repository and Support

- **Repository**: https://github.com/piersdeseilligny/betterfountain
- **Issue Tracker**: https://github.com/piersdeseilligny/betterfountain/issues
- **Sponsorship**: https://github.com/sponsors/piersdeseilligny

**Sources:** [package.json:1-25]()

## Extension Capabilities

### Security Configuration

```json
{
  "capabilities": {
    "untrustedWorkspaces": {
      "supported": true
    }
  }
}
```

The extension declares support for untrusted workspaces, meaning it can run safely in restricted trust mode. This indicates the extension does not execute arbitrary code from workspace files or access sensitive system resources without user consent.

### Extension Dependencies

The extension declares a dependency on `vscode.git`, indicating it may integrate with Git functionality for features like change tracking or version control operations.

**Sources:** [package.json:10-13](), [package.json:478-480]()

## Pre-Publish Hook

The `vscode:prepublish` script runs automatically before publishing to the marketplace:

```bash
npm run compile
```

This ensures:
1. All TypeScript is compiled
2. All webviews are bundled
3. All assets are copied
4. The extension is in a ready-to-run state

The hook prevents incomplete or broken extensions from being published to the marketplace.

**Sources:** [package.json:471]()

---

