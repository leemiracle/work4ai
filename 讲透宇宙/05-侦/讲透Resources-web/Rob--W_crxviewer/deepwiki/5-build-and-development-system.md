<!-- source: DeepWiki mcp.deepwiki.com · repo Rob--W/crxviewer · page 5 Build and Development System · fetched 2026-11-16 -->

# Build and Development System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [external/builder.js](external/builder.js)
- [make.js](make.js)
- [package.json](package.json)

</details>



This document explains the build pipeline, development dependencies, and multi-platform distribution system that enables CRX Viewer to function as both a browser extension across multiple platforms and as a web-based demo application.

The build system handles conditional compilation, asset processing, and platform-specific packaging for Chrome, Firefox, Opera, and web deployment targets. For deep technical details on build orchestration and preprocessing, see [Build System and Packaging](#5.1). For information regarding test suites and browser compatibility shims, see [Testing and Browser Compatibility](#5.2).

## Build Architecture Overview

The CRX Viewer build system uses a custom preprocessor and build orchestration tool to generate platform-specific distributions from a shared codebase. The system consists of two primary components: a build orchestrator (`make.js`) and a preprocessing engine (`external/builder.js`).

```mermaid
graph TB
    subgraph "Source Code"
        SRC["src/"]
        MANIFESTS["Platform Manifests"]
        ASSETS["Assets & Icons"]
        LESS["crxviewer.less"]
    end
    
    subgraph "Build System"
        MAKE["make.js"]
        BUILDER["external/builder.js"]
        LESSC["LESS Compiler"]
    end
    
    subgraph "Build Targets"
        CHROME["Chrome Build<br/>dist/chrome/"]
        FIREFOX["Firefox Build<br/>dist/firefox/"]
        OPERA["Opera Build<br/>dist/opera/"]
        WEB["Web Build<br/>dist/web/"]
    end
    
    subgraph "Packages"
        CHROME_ZIP["crxviewer.zip"]
        FIREFOX_ZIP["crxviewer_firefox.zip"]
        OPERA_ZIP["crxviewer_opera.zip"]
        WEB_DEMO["Web Demo"]
    end
    
    SRC --> MAKE
    MANIFESTS --> MAKE
    ASSETS --> MAKE
    LESS --> LESSC
    
    MAKE --> BUILDER
    BUILDER --> CHROME
    BUILDER --> FIREFOX  
    BUILDER --> OPERA
    BUILDER --> WEB
    
    LESSC --> CHROME
    LESSC --> FIREFOX
    LESSC --> OPERA
    LESSC --> WEB
    
    CHROME --> CHROME_ZIP
    FIREFOX --> FIREFOX_ZIP
    OPERA --> OPERA_ZIP
    WEB --> WEB_DEMO
```

**Sources:** [make.js:1-222](), [external/builder.js:1-187](), [package.json:1-20]()

## Build System and Packaging

The build pipeline compiles platform-specific extensions (`dist/chrome/`, `dist/firefox/`, `dist/opera/`) and the standalone web demo (`dist/web/`) using `make.js` [make.js:20-23]() and `external/builder.js` [external/builder.js:38-186](). It incorporates conditional defines (`CHROME`, `FIREFOX`, `OPERA`, `WEB`) and packages the output into distributable `.zip` archives via 7-Zip [make.js:148]().

For detailed information on build targets, orchestration functions, preprocessing directives, and file linting, see [Build System and Packaging](#5.1).

**Sources:** [make.js:20-23](), [make.js:130-222](), [external/builder.js:38-186]()

## Testing and Browser Compatibility

The development system includes dedicated in-browser test suites (such as `test-search-tools.htm` and `test-asn1.html`) and prism highlighting validation tests [make.js:86-90]() to verify parser correctness and search logic independently of the main extension runtime. 

For detailed information on test pages, validation logic, and browser compatibility shims, see [Testing and Browser Compatibility](#5.2).

**Sources:** [make.js:85-90]()

## Development Dependencies and Environment

The development environment relies on Node.js and configuration packages defined in `package.json` [package.json:1-20]().

### Dependencies and Tools

| Dependency | Purpose | Source Reference |
|------------|---------|------------------|
| `shelljs` | Cross-platform shell execution for `make.js` | [package.json:18]() |
| `less` | LESS stylesheet compiler with strict math support | [package.json:17](), [make.js:79]() |
| `7-Zip` | External CLI tool for generating platform `.zip` packages | [make.js:148](), [make.js:168]() |
| `git` | Version hash generation for build metadata | [make.js:32-36]() |

### Version Management

Version strings injected during the build process are extracted dynamically from the local Git repository history using `git log` [make.js:32-36]().

```mermaid
graph LR
    GIT["git log --format=%H -n1"] --> HASH["Git Hash String"]
    HASH --> DEF["VERSION Build Define"]
```

**Sources:** [package.json:1-20](), [make.js:32-36]()

---

