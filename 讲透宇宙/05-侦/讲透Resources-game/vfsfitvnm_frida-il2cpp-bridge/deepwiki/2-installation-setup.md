<!-- source: DeepWiki mcp.deepwiki.com · repo vfsfitvnm/frida-il2cpp-bridge · page 2 Installation & Setup · fetched 2026-11-16 -->

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)

</details>



This document covers the installation and initial setup of frida-il2cpp-bridge, including both the JavaScript module for programmatic use and the Python CLI for command-line operations. For detailed API usage, see [API Reference](#5). For build system and testing setup, see [Building & Testing](#7).

## Installation Overview

The frida-il2cpp-bridge package provides two primary interfaces: a JavaScript/TypeScript module for programmatic Frida script development and a Python CLI wrapper for command-line operations. The installation process differs depending on your intended usage.

```mermaid
graph TD
    subgraph "Installation Methods"
        NPM_INSTALL["npm install frida-il2cpp-bridge"]
        NPX_USAGE["npx frida-il2cpp-bridge"]
        DEV_INSTALL["git clone + make"]
    end
    
    subgraph "JavaScript Module Usage"
        JS_IMPORT["import Il2Cpp from 'frida-il2cpp-bridge'"]
        FRIDA_SCRIPT["Frida Script Development"]
        IL2CPP_API["Il2Cpp.perform(() => {...})"]
    end
    
    subgraph "CLI Usage"
        CLI_DUMP["frida-il2cpp-bridge dump"]
        CLI_HELP["frida-il2cpp-bridge --help"]
        PYTHON_WRAPPER["cli/main.py"]
    end
    
    subgraph "Development Setup"
        BUILD_SYSTEM["make dist, make test"]
        UNITY_VERSIONS["Unity Version Testing"]
        TEST_FRAMEWORK["test/agent/"]
    end
    
    NPM_INSTALL --> JS_IMPORT
    NPM_INSTALL --> NPX_USAGE
    JS_IMPORT --> FRIDA_SCRIPT
    FRIDA_SCRIPT --> IL2CPP_API
    NPX_USAGE --> CLI_DUMP
    NPX_USAGE --> CLI_HELP
    CLI_DUMP --> PYTHON_WRAPPER
    DEV_INSTALL --> BUILD_SYSTEM
    BUILD_SYSTEM --> UNITY_VERSIONS
    BUILD_SYSTEM --> TEST_FRAMEWORK
```

Sources: [package.json:1-53](), [README.md:28-41]()

## NPM Installation

### Basic Installation

Install frida-il2cpp-bridge as a dependency for your Frida project:

```bash
npm install frida-il2cpp-bridge
```

This installs the compiled JavaScript module and TypeScript definitions, making the package available for import in Frida scripts.

### Package Structure

The installed package includes the following key components:

| Component | Path | Purpose |
|-----------|------|---------|
| Main Module | `dist/index.js` | Compiled JavaScript entry point |
| Type Definitions | `dist/index.d.ts` | TypeScript declarations |
| CLI Wrapper | `cli/main.py` | Python command-line interface |
| CLI Source | `cli/src/` | Python application framework |

```mermaid
graph TB
    subgraph "NPM Package Contents"
        PACKAGE_JSON["package.json"]
        DIST_DIR["dist/"]
        CLI_DIR["cli/"]
    end
    
    subgraph "Compiled Output"
        INDEX_JS["dist/index.js"]
        INDEX_DTS["dist/index.d.ts"]
    end
    
    subgraph "CLI Components"
        MAIN_PY["cli/main.py"]
        CLI_SRC["cli/src/"]
    end
    
    subgraph "Package Configuration"
        EXPORTS["exports: ./dist/index.js"]
        MAIN["main: dist/index.js"]
        TYPES["types: dist/index.d.ts"]
        BIN["bin: cli/main.py"]
    end
    
    PACKAGE_JSON --> EXPORTS
    PACKAGE_JSON --> MAIN
    PACKAGE_JSON --> TYPES
    PACKAGE_JSON --> BIN
    DIST_DIR --> INDEX_JS
    DIST_DIR --> INDEX_DTS
    CLI_DIR --> MAIN_PY
    CLI_DIR --> CLI_SRC
```

Sources: [package.json:20-26](), [package.json:33-35]()

## CLI Setup and Usage

### CLI Installation Verification

The Python CLI is automatically available after npm installation. Verify the installation:

```bash
npx frida-il2cpp-bridge --help
```

or

```bash
npm exec frida-il2cpp-bridge -- --help
```

### CLI Command Structure

The CLI provides several subcommands for IL2CPP application analysis:

| Command | Purpose | Example |
|---------|---------|---------|
| `dump` | Extract IL2CPP metadata and generate C# code | `npx frida-il2cpp-bridge -f app dump` |
| `--help` | Show usage information | `npx frida-il2cpp-bridge --help` |

### Dump Command Options

The `dump` subcommand supports extensive customization for C# code generation:

```bash
npx frida-il2cpp-bridge dump --help
```

Key options include:

- `--out-dir OUT_DIR`: Output directory for dumps
- `--cs-output {none,stdout,flat,tree}`: C# output format
- `--no-namespaces`: Flatten namespace structure
- `--flatten-nested-classes`: Flatten class hierarchy
- `--indentation-size`: Code formatting control

Sources: [README.md:30-41](), [README.md:44-78](), [package.json:33-35]()

## Development Installation

### Prerequisites

For development and testing setup:

1. **Platform**: Linux is primarily supported for development
2. **Build Tools**: `clang` and `make` required
3. **Node.js**: For TypeScript compilation and npm scripts

### Development Setup

Clone and build the project:

```bash
git clone https://github.com/vfsfitvnm/frida-il2cpp-bridge.git
cd frida-il2cpp-bridge
make dist
```

### Build System Integration

The build system integrates several components:

```mermaid
graph TD
    subgraph "Development Workflow"
        GIT_CLONE["git clone"]
        MAKE_DIST["make dist"]
        NPM_SCRIPTS["npm scripts"]
    end
    
    subgraph "TypeScript Build"
        TS_SRC["lib/, src/"]
        TSPC["tspc compiler"]
        DIST_OUTPUT["dist/index.js, dist/index.d.ts"]
    end
    
    subgraph "NPM Script Integration"
        NPM_PREPARE["npm run prepare"]
        NPM_WATCH["npm run watch"]
        NPM_TEST["npm run test"]
    end
    
    subgraph "Build Outputs"
        JS_MODULE["JavaScript Module"]
        TYPE_DEFS["TypeScript Definitions"]
        CLI_READY["CLI Ready"]
    end
    
    GIT_CLONE --> MAKE_DIST
    MAKE_DIST --> TS_SRC
    TS_SRC --> TSPC
    TSPC --> DIST_OUTPUT
    NPM_PREPARE --> MAKE_DIST
    NPM_WATCH --> TSPC
    NPM_TEST --> MAKE_DIST
    DIST_OUTPUT --> JS_MODULE
    DIST_OUTPUT --> TYPE_DEFS
    DIST_OUTPUT --> CLI_READY
```

Sources: [package.json:28-32](), [README.md:102-128]()

## Platform Requirements

### Supported Platforms

frida-il2cpp-bridge supports multiple platforms with varying levels of testing:

| Platform | Support Level | Notes |
|----------|---------------|-------|
| Android | Fully Tested | Primary development platform |
| Linux | Fully Tested | Primary development platform |
| Windows | Supported | Limited testing |
| iOS | Supported | Limited testing |
| macOS | Supported | Limited testing |

### Unity Version Compatibility

The library supports Unity IL2CPP versions from **5.3.0** to **6000.1.x**, with automated testing across multiple versions.

Sources: [README.md:17-27]()

## Installation Verification

### JavaScript Module Verification

Create a test Frida script to verify the module installation:

```javascript
import Il2Cpp from "frida-il2cpp-bridge";

Il2Cpp.perform(() => {
    console.log("frida-il2cpp-bridge loaded successfully");
    console.log(`Unity version: ${Il2Cpp.unityVersion}`);
});
```

### CLI Verification

Test the CLI functionality:

```bash
# Show help to verify CLI installation
npx frida-il2cpp-bridge --help

# Test dump command help
npx frida-il2cpp-bridge dump --help
```

### Development Verification

For development installations, run the test suite:

```bash
make test
```

This command builds test assemblies and runs the complete test framework against available Unity versions.

Sources: [package.json:31](), [README.md:122-127]()

---

