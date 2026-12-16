<!-- source: DeepWiki mcp.deepwiki.com · repo winfunc/opcode · page 8 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bun.lock](bun.lock)
- [package.json](package.json)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)

</details>



This document provides guidance for developers working on the opcode codebase itself, including development environment setup, build system architecture, and contributor workflows. For application configuration and user settings, see [Configuration and Settings](#7). For CI/CD and release processes, see [CI/CD and Release Process](#8.2).

## Development Environment Architecture

The opcode application uses a dual-language architecture with separate but coordinated build systems for the frontend and backend components.

### Development Stack Overview

```mermaid
graph TB
    subgraph "Development Environment"
        DevMachine["Developer Machine"]
        NodeJS["Node.js Runtime"]
        RustToolchain["Rust Toolchain"]
        TauriCLI["Tauri CLI"]
    end
    
    subgraph "Frontend Development"
        PackageJSON["package.json"]
        ViteConfig["Vite Config"]
        TSConfig["TypeScript Config"]
        TailwindConfig["Tailwind Config"]
        ReactApp["React Application"]
    end
    
    subgraph "Backend Development"
        CargoToml["Cargo.toml"]
        CargoLock["Cargo.lock"]
        RustSrc["Rust Source Code"]
        TauriBuild["tauri-build"]
    end
    
    subgraph "Build Outputs"
        WebBundle["Web Bundle"]
        NativeBinary["Native Binary"]
        DesktopApp["Desktop Application"]
    end
    
    DevMachine --> NodeJS
    DevMachine --> RustToolchain
    NodeJS --> TauriCLI
    
    NodeJS --> PackageJSON
    PackageJSON --> ViteConfig
    PackageJSON --> ReactApp
    
    RustToolchain --> CargoToml
    CargoToml --> RustSrc
    CargoToml --> TauriBuild
    
    ReactApp --> WebBundle
    RustSrc --> NativeBinary
    WebBundle --> DesktopApp
    NativeBinary --> DesktopApp
```

**Sources:** [package.json:1-74](), [src-tauri/Cargo.toml:1-73]()

### Key Development Commands

The development workflow is coordinated through npm scripts that manage both frontend and backend build processes:

| Command | Purpose | Implementation |
|---------|---------|----------------|
| `npm run dev` | Start development server | Runs `vite` dev server |
| `npm run build` | Production build | Runs `tsc && vite build` |
| `npm run tauri` | Tauri CLI commands | Delegates to `tauri` CLI |
| `npm run build:dmg` | macOS DMG build | Runs `tauri build --bundles dmg` |
| `npm run check` | Type checking | Runs `tsc --noEmit && cd src-tauri && cargo check` |

**Sources:** [package.json:7-13]()

## Build System Architecture

The build system coordinates TypeScript compilation, React bundling, and Rust compilation into a unified desktop application.

### Build Pipeline Flow

```mermaid
graph LR
    subgraph "Frontend Pipeline"
        TSSource["TypeScript Source"]
        TSCompiler["tsc"]
        ReactComponents["React Components"]
        ViteBundler["Vite Bundler"]
        WebAssets["Web Assets"]
    end
    
    subgraph "Backend Pipeline"
        RustSource["Rust Source"]
        CargoCheck["cargo check"]
        CargoBuild["cargo build"]
        TauriCore["Tauri Core"]
        NativeBinary["Native Binary"]
    end
    
    subgraph "Integration"
        TauriBuildSystem["tauri-build"]
        BundleProcess["Bundle Process"]
        DesktopApp["Desktop App"]
    end
    
    TSSource --> TSCompiler
    ReactComponents --> ViteBundler
    TSCompiler --> WebAssets
    ViteBundler --> WebAssets
    
    RustSource --> CargoCheck
    RustSource --> CargoBuild
    CargoBuild --> TauriCore
    TauriCore --> NativeBinary
    
    WebAssets --> TauriBuildSystem
    NativeBinary --> TauriBuildSystem
    TauriBuildSystem --> BundleProcess
    BundleProcess --> DesktopApp
```

**Sources:** [package.json:9-13](), [src-tauri/Cargo.toml:19-20]()

### Development Dependencies

The project uses distinct dependency management for frontend and backend components:

#### Frontend Dependencies

Key development frameworks and tools:

```mermaid
graph TB
    subgraph "Core Framework"
        React["react^18.3.1"]
        ReactDOM["react-dom^18.3.1"]
        TypeScript["typescript~5.6.2"]
    end
    
    subgraph "Build Tools"
        Vite["vite^6.0.3"]
        ViteReact["@vitejs/plugin-react^4.3.4"]
        TauriCLI["@tauri-apps/cli^2.7.1"]
    end
    
    subgraph "UI Framework"
        TailwindCSS["tailwindcss^4.1.8"]
        TailwindVite["@tailwindcss/vite^4.1.8"]
        RadixUI["@radix-ui/*"]
    end
    
    subgraph "Tauri Integration"
        TauriAPI["@tauri-apps/api^2.1.1"]
        TauriPlugins["@tauri-apps/plugin-*"]
    end
    
    React --> Vite
    TypeScript --> Vite
    TailwindCSS --> TailwindVite
    TauriAPI --> TauriPlugins
```

**Sources:** [package.json:15-58](), [package.json:59-69]()

#### Backend Dependencies

Core Rust dependencies for the Tauri backend:

```mermaid
graph TB
    subgraph "Tauri Framework"
        TauriCore["tauri^2"]
        TauriPluginShell["tauri-plugin-shell^2"]
        TauriPluginDialog["tauri-plugin-dialog^2"]
        TauriPluginFS["tauri-plugin-fs^2"]
    end
    
    subgraph "Data Management"
        Rusqlite["rusqlite^0.32"]
        Serde["serde^1"]
        SerdeJSON["serde_json^1"]
    end
    
    subgraph "System Integration"
        Tokio["tokio^1"]
        Reqwest["reqwest^0.12"]
        Dirs["dirs^5"]
    end
    
    subgraph "Utilities"
        Anyhow["anyhow^1"]
        Chrono["chrono^0.4"]
        Regex["regex^1"]
    end
    
    TauriCore --> TauriPluginShell
    TauriCore --> TauriPluginDialog
    Serde --> SerdeJSON
    Tokio --> Reqwest
```

**Sources:** [src-tauri/Cargo.toml:22-56]()

## Development Workflow

### Project Structure

The codebase follows Tauri's conventional project structure:

```
opcode/
├── package.json           # Frontend dependencies and scripts
├── src/                   # React/TypeScript frontend source
├── src-tauri/
│   ├── Cargo.toml         # Rust dependencies and metadata
│   ├── Cargo.lock         # Dependency lockfile
│   ├── src/               # Rust backend source
│   └── build.rs           # Build script
└── dist/                  # Build output directory
```

### Library Configuration

The Rust backend is configured as a hybrid library/binary:

```toml
[lib]
name = "opcode_lib"
crate-type = ["lib", "cdylib", "staticlib"]

[[bin]]
name = "opcode"
path = "src/main.rs"
```

This configuration enables both library usage and standalone binary compilation.

**Sources:** [src-tauri/Cargo.toml:15-17](), [src-tauri/Cargo.toml:11-13]()

### Platform-Specific Configuration

The build system includes platform-specific optimizations and dependencies:

#### macOS-Specific Features

```toml
[target.'cfg(target_os = "macos")'.dependencies]
tauri = { version = "2", features = ["macos-private-api"] }
window-vibrancy = "0.5"
cocoa = "0.26"
objc = "0.2"
```

#### Release Optimization

```toml
[profile.release]
strip = true
opt-level = "z"
lto = true
codegen-units = 1
```

**Sources:** [src-tauri/Cargo.toml:58-62](), [src-tauri/Cargo.toml:68-72]()

### Development Server

The development workflow uses Vite's development server with hot module replacement for the frontend, while the Tauri development server handles backend compilation and native app launching.

Development commands coordinate between the npm and cargo ecosystems:
- Frontend changes trigger Vite hot reload
- Backend changes trigger Rust recompilation
- The `check` script validates both TypeScript and Rust code without building

**Sources:** [package.json:8](), [package.json:13]()

---

