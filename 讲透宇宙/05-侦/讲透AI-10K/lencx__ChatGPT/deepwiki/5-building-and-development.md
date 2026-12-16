<!-- source: DeepWiki mcp.deepwiki.com · repo lencx/ChatGPT · page 5 Building and Development · fetched 2026-11-19 -->

# Building and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)

</details>



This document outlines the steps and information needed to set up a development environment, build, and contribute to the ChatGPT desktop application. For information about the application's architecture, see [System Architecture](#2).

## Development Environment Setup

Before you begin development, ensure you have the following prerequisites installed:

### Prerequisites

- Node.js (>= 18.18)
- pnpm package manager
- Rust (>= 1.77.1)
- Platform-specific build tools:
  - **Windows**: Visual Studio C++ Build Tools
  - **macOS**: Xcode Command Line Tools
  - **Linux**: Various dependencies (specific to distribution)

### Initial Setup

1. Clone the repository
   ```bash
   git clone https://github.com/lencx/ChatGPT.git
   cd ChatGPT
   ```

2. Install dependencies
   ```bash
   pnpm install
   ```

Sources: [package.json:1-38](), [src-tauri/Cargo.toml:1-30]()

## Project Structure for Building

The ChatGPT application follows a Tauri structure with Rust code for the backend and React for the frontend.

### Key Configuration Files

| File | Purpose |
|------|---------|
| `package.json` | Defines Node dependencies, version, and build scripts |
| `src-tauri/tauri.conf.json` | Configures Tauri application behavior and build settings |
| `src-tauri/Cargo.toml` | Defines Rust dependencies and metadata for the backend |
| `tsconfig.json` | TypeScript configuration |

### Project Structure Diagram

```mermaid
flowchart LR
    subgraph "Frontend"
        PJ["package.json"] --> BD["Build Direction"]
        PJ --> TS["TypeScript Setup"]
    end
    
    subgraph "Backend"
        TC["tauri.conf.json"] --> CT["Cargo.toml"]
        CT --> RS["Rust Source"]
        RS --> MR["main.rs"]
    end
    
    BD --> TC
    TC --> BL["Build Logic"]
    
    BL --> FN["Final Output"]
```

Sources: [package.json:1-38](), [src-tauri/tauri.conf.json:1-30](), [src-tauri/Cargo.toml:1-30]()

## Development Workflow

### Available Scripts

The application uses the following npm scripts defined in `package.json`:

| Command | Description |
|---------|-------------|
| `pnpm dev` | Starts the Vite development server |
| `pnpm build` | Runs TypeScript compiler and builds the frontend with Vite |
| `pnpm preview` | Previews the built frontend |
| `pnpm tauri` | Runs Tauri CLI commands |

### Running in Development Mode

To start the development environment:

```bash
pnpm tauri dev
```

This command:
1. Starts the Vite development server at http://localhost:1420
2. Compiles the Rust code
3. Launches the application with hot reloading for the frontend

### Development Workflow Diagram

```mermaid
flowchart TD
    Start["Developer starts work"] --> Command["pnpm tauri dev"]
    
    Command --> ViteServer["Vite Development Server"]
    Command --> RustCompile["Rust Compilation"]
    
    ViteServer --> Frontend["React Frontend"]
    RustCompile --> Backend["Tauri Backend"]
    
    Frontend --> HMR["Hot Module Replacement"]
    Backend --> NativeFeatures["Native Features"]
    
    HMR --> ReactUpdate["Frontend Changes Applied"]
    
    subgraph "Development Loop"
        ReactUpdate -.-> MakeFrontendChanges["Make Frontend Changes"]
        MakeFrontendChanges -.-> HMR
        
        NativeFeatures -.-> MakeBackendChanges["Make Backend Changes"]
        MakeBackendChanges -.-> RestartApp["Restart Application"]
        RestartApp -.-> RustCompile
    end
```

Sources: [package.json:5-11](), [src-tauri/tauri.conf.json:5-10]()

## Build System

### Build Configuration

The build process is configured in `src-tauri/tauri.conf.json`:

```json
"build": {
  "beforeDevCommand": "pnpm dev",
  "devUrl": "http://localhost:1420",
  "beforeBuildCommand": "pnpm build",
  "frontendDist": "../dist"
}
```

This specifies:
- Commands to run before development and build
- Development server URL
- Location of frontend distribution files

### Script Workflow

```mermaid
flowchart TD
    subgraph "npm Scripts"
        dev["pnpm dev"] --> vite["Vite Dev Server"]
        build["pnpm build"] --> ts["TypeScript Compile"]
        ts --> vb["Vite Build"]
        tauriDev["pnpm tauri dev"] --> dev
        tauriDev --> rustDev["Tauri Development Mode"]
        tauriBuild["pnpm tauri build"] --> build
        tauriBuild --> rustBuild["Tauri Production Build"]
    end
    
    vite --> hmr["Hot Module Replacement"]
    rustDev --> runDev["Run App in Dev Mode"]
    
    vb --> dist["Frontend Dist Files"]
    rustBuild --> cargoBuild["Cargo Build --release"]
    
    dist --> bundle["Tauri Bundler"]
    cargoBuild --> bundle
    
    bundle --> installers["Platform Installers"]
```

Sources: [package.json:5-11](), [src-tauri/tauri.conf.json:5-10]()

### Building for Production

To create a production build:

```bash
pnpm tauri build
```

For a development build with debug symbols:

```bash
pnpm tauri build --debug
```

The build process flow:

```mermaid
flowchart TB
    Start["Start Build Process"] --> Frontend["Frontend Build"]
    Start --> Backend["Backend Build"]
    
    Frontend --> Vite["Vite"]
    Vite --> TypeScript["TypeScript Compile"]
    TypeScript --> Bundle["Bundle Assets"]
    Bundle --> DistDir["dist/ Directory"]
    
    Backend --> Cargo["Cargo Build"]
    Cargo --> RustCompile["Rust Compile"]
    RustCompile --> TauriOutput["Tauri Binary"]
    
    DistDir --> Bundler["Tauri Bundler"]
    TauriOutput --> Bundler
    
    Bundler --> Windows[".msi/.exe"]
    Bundler --> MacOS[".dmg/.app"]
    Bundler --> Linux[".AppImage/.deb"]
```

Sources: [src-tauri/tauri.conf.json:5-28](), [package.json:5-11]()

## Dependencies

### Frontend Dependencies

From `package.json`, the key dependencies are:

| Dependency | Version | Purpose |
|------------|---------|---------|
| @tauri-apps/api | 2.0.0-beta.15 | Tauri API for frontend |
| @tauri-apps/plugin-os | 2.0.0-beta.7 | OS information plugin |
| @tauri-apps/plugin-shell | 2.0.0-beta.8 | Shell command execution |
| react | ^18.3.1 | UI framework |
| react-dom | ^18.3.1 | DOM rendering for React |
| react-router-dom | ^6.23.0 | Routing library |

### Backend Dependencies

From `src-tauri/Cargo.toml`, the key dependencies are:

| Dependency | Version | Purpose |
|------------|---------|---------|
| tauri | 2.0.0-beta | Core Tauri framework |
| tauri-build | 2.0.0-beta | Build utilities for Tauri |
| tauri-plugin-shell | 2.0.0-beta | Shell integration |
| tauri-plugin-dialog | 2.0.0-beta | Native dialog support |
| tauri-plugin-os | 2.0.0-beta.4 | OS information access |
| tokio | 1.37.0 | Async runtime |
| serde | 1 | Serialization framework |

Sources: [package.json:12-22](), [src-tauri/Cargo.toml:13-29]()

## Cross-Platform Considerations

The application is configured to build for multiple platforms as specified in `tauri.conf.json`:

```json
"bundle": {
  "active": true,
  "targets": "all",
  "icon": [
    "icons/32x32.png",
    "icons/128x128.png",
    "icons/128x128@2x.png",
    "icons/icon.icns",
    "icons/icon.ico"
  ]
}
```

### Platform-Specific Setup

#### Windows
- Microsoft C++ Build Tools
- Visual Studio with "Desktop Development with C++" workload

#### macOS
- Xcode Command Line Tools (`xcode-select --install`)
- For Apple Silicon: Rust toolchain configured for `aarch64-apple-darwin`

#### Linux
- Common dependencies: `libwebkit2gtk-4.0-dev build-essential curl wget`
- Distribution-specific dependencies may vary

### Building for Specific Platforms

```bash
# Windows
pnpm tauri build --target windows

# macOS
pnpm tauri build --target macos

# Linux
pnpm tauri build --target linux
```

Sources: [src-tauri/tauri.conf.json:18-28](), [src-tauri/Cargo.toml:1-30]()

## Application Metadata

The application is configured with the following metadata:

- **Product Name**: ChatGPT
- **Identifier**: com.nofwl.chatgpt
- **Version**: 2.0.0 (defined in package.json)
- **Description**: ChatGPT Desktop Application (Unofficial)
- **Authors**: lencx <cxin1314@gmail.com>
- **License**: AGPL-3.0

Sources: [src-tauri/tauri.conf.json:1-4](), [package.json:1-5](), [src-tauri/Cargo.toml:1-9](), [README.md:1-24]()

---

