<!-- source: DeepWiki mcp.deepwiki.com · repo mgechev/ngrev · page 6 Build and Distribution · fetched 2026-11-16 -->

# Build and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [auto-update.ts](auto-update.ts)
- [dev-app-update.yml](dev-app-update.yml)
- [electron-builder.json](electron-builder.json)
- [package.json](package.json)
- [src/app/home/home.component.html](src/app/home/home.component.html)
- [src/app/home/home.component.scss](src/app/home/home.component.scss)
- [src/app/model/configuration.ts](src/app/model/configuration.ts)
- [utils.ts](utils.ts)
- [yarn.lock](yarn.lock)

</details>



This document covers the build pipeline, packaging, and distribution mechanisms for ngrev. It explains how the Angular frontend and Electron main process are compiled, bundled, and packaged into distributable executables for Windows, macOS, and Linux platforms.

For information about the development workflow and testing, see [Development Guide](#7). For details about configuration management during builds, see [Configuration Management](#2.2).

## Build Pipeline Overview

The ngrev build system consists of multiple coordinated stages that transform TypeScript source code into platform-specific distributable applications.

### Build Architecture

```mermaid
graph TD
    subgraph "Source Code"
        TS["TypeScript Files<br/>main.ts, auto-update.ts"]
        Angular["Angular App<br/>src/app/"]
        Shared["Shared Code<br/>src/shared/"]
    end
    
    subgraph "Compilation Stage"
        TSC["electron:serve-tsc<br/>tsc -p tsconfig.serve.json"]
        NgBuild["ng build<br/>--base-href ./"]
    end
    
    subgraph "Packaging Stage"
        ElectronBuilder["electron-builder<br/>build -mwl"]
        Config["electron-builder.json<br/>Configuration"]
    end
    
    subgraph "Distribution"
        Windows["Windows<br/>portable, zip"]
        Mac["macOS<br/>dmg, zip"]
        Linux["Linux<br/>AppImage, zip"]
    end
    
    TS --> TSC
    Angular --> NgBuild
    Shared --> TSC
    Shared --> NgBuild
    
    TSC --> ElectronBuilder
    NgBuild --> ElectronBuilder
    Config --> ElectronBuilder
    
    ElectronBuilder --> Windows
    ElectronBuilder --> Mac
    ElectronBuilder --> Linux
```

Sources: [package.json:29-36](), [electron-builder.json:1-39]()

### Build Script Architecture

The build system is orchestrated through npm scripts that handle different build scenarios:

| Script | Purpose | Command |
|--------|---------|---------|
| `build` | Production build | `npm run build:app -- -c production` |
| `build:app` | Main build process | `npm run electron:serve-tsc && ng build --base-href ./` |
| `build:dev` | Development build | `npm run build:app -- -c dev` |
| `electron:build` | Full packaging | `CSC_IDENTITY_AUTO_DISCOVERY=false npm run build && electron-builder build -mwl` |
| `electron:serve-tsc` | Main process compilation | `tsc -p tsconfig.serve.json` |

Sources: [package.json:29-36]()

## Development Build Process

The development build process supports hot reloading and rapid iteration during development.

### Development Workflow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant NPM as npm Scripts
    participant TSC as TypeScript Compiler
    participant NG as Angular CLI
    participant Electron as Electron Process
    
    Dev->>NPM: npm start
    NPM->>NPM: npm-run-all -p electron:serve ng:serve
    
    par Parallel Execution
        NPM->>NG: ng serve -c web -o
        NG-->>NPM: Dev server on port 4200
    and
        NPM->>NPM: wait-on tcp:4200
        NPM->>TSC: electron:serve-tsc
        TSC-->>NPM: main.js, auto-update.js compiled
        NPM->>Electron: npx electron . --serve
    end
    
    Electron-->>Dev: Application running with hot reload
```

The development build uses the `--serve` flag to enable hot reloading and connects to the Angular development server.

Sources: [package.json:28,32-34](), [utils.ts:1-2]()

## Production Build Process

Production builds optimize the application for distribution and remove development dependencies.

### Production Build Steps

```mermaid
graph LR
    subgraph "Pre-build"
        A["electron:serve-tsc<br/>Compile main process"]
        B["ng build<br/>--base-href ./"]
    end
    
    subgraph "Build Optimization"
        C["Production mode<br/>-c production"]
        D["Asset optimization<br/>Minification, bundling"]
    end
    
    subgraph "File Preparation"
        E["File filtering<br/>electron-builder.json"]
        F["Asset copying<br/>dist/assets/icons"]
    end
    
    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
```

The production build process includes:

1. **TypeScript Compilation**: Main process files compiled via `tsc -p tsconfig.serve.json`
2. **Angular Build**: Frontend compiled with production optimizations
3. **File Filtering**: Only necessary files included based on `electron-builder.json` patterns
4. **Asset Processing**: Icons and assets copied to distribution directories

Sources: [package.json:29-30,33](), [electron-builder.json:7-26]()

## Packaging and Distribution

The packaging system uses `electron-builder` to create platform-specific distributables.

### Platform-Specific Packaging

```mermaid
graph TD
    subgraph "Build Output"
        Dist["dist/<br/>Compiled Angular app"]
        MainJS["main.js<br/>Electron main process"]
        Assets["src/assets/<br/>Icons and resources"]
    end
    
    subgraph "electron-builder Configuration"
        Files["files array<br/>Include/exclude patterns"]
        Win["win config<br/>portable, zip targets"]
        Mac["mac config<br/>dmg, zip targets"]
        Linux["linux config<br/>AppImage, zip targets"]
    end
    
    subgraph "Distribution Output"
        WinOut["release/<br/>ngrev-setup.exe<br/>ngrev-win.zip"]
        MacOut["release/<br/>ngrev.dmg<br/>ngrev-mac.zip"]
        LinuxOut["release/<br/>ngrev.AppImage<br/>ngrev-linux.zip"]
    end
    
    Dist --> Files
    MainJS --> Files
    Assets --> Files
    
    Files --> Win
    Files --> Mac  
    Files --> Linux
    
    Win --> WinOut
    Mac --> MacOut
    Linux --> LinuxOut
```

### File Inclusion Patterns

The `electron-builder.json` configuration defines which files are included in the final package:

**Included Files**:
- All files by default (`"**/*"`)
- Compiled JavaScript from main process (`src/electron/**/*.js`)
- Shared code (`src/shared/**/*.js`) 
- Assets directory (`src/assets/`)

**Excluded Files**:
- TypeScript source files (`"!**/*.ts"`)
- Development configuration (`"!angular.json"`, `"!karma.conf.js"`)
- Source directories (`"!src/"` with specific exceptions)
- Test and build files (`"!e2e/"`, `"!hooks/"`)

Sources: [electron-builder.json:7-26]()

### Platform Distribution Targets

| Platform | Formats | Configuration |
|----------|---------|---------------|
| Windows | `portable`, `zip` | Uses `dist/assets/icons` for icons |
| macOS | `dmg`, `zip` | Uses `dist/assets/icons` for icons |
| Linux | `AppImage`, `zip` | Uses `dist/assets/icons` for icons |

Sources: [electron-builder.json:27-38]()

## Auto-Update System

The auto-update system uses `electron-updater` to provide seamless application updates.

### Update Flow Architecture

```mermaid
sequenceDiagram
    participant App as ngrev Application
    participant Updater as autoUpdater
    participant GitHub as GitHub Releases
    participant User as User
    
    App->>Updater: checkForUpdates()
    Updater->>GitHub: Check for new releases
    
    alt Update Available
        GitHub-->>Updater: New version found
        Updater->>User: Show update dialog
        User->>Updater: Confirm update
        Updater->>GitHub: downloadUpdate()
        GitHub-->>Updater: Download complete
        Updater->>User: Show install dialog
        User->>Updater: Confirm install
        Updater->>App: quitAndInstall()
    else No Update
        GitHub-->>Updater: Current version is latest
        Updater->>App: Log "up to date"
    end
```

### Update Configuration

The auto-updater handles different environments:

- **Production**: Uses GitHub releases for update distribution
- **Development**: Uses local `dev-app-update.yml` configuration
- **Error Handling**: Shows error dialogs for failed updates
- **User Interaction**: Prompts user before downloading and installing

Key configuration points:
- `autoUpdater.autoDownload = false` - Requires user confirmation
- Development mode detected via `isDev` flag from `utils.ts`
- Update configuration path set via `updateConfigPath` in development

Sources: [auto-update.ts:1-48](), [dev-app-update.yml:1-42]()

## CI/CD Pipeline

The GitHub Actions workflow automates building and releasing across multiple platforms.

### CI/CD Workflow

```mermaid
graph TD
    subgraph "Trigger Events"
        Push["git push<br/>Any branch"]
        Tag["git tag<br/>v1.0.0 format"]
    end
    
    subgraph "Build Matrix"
        Mac["macos-latest<br/>Node.js 12"]
        Ubuntu["ubuntu-latest<br/>Node.js 12"]
        Windows["windows-latest<br/>Node.js 12"]
    end
    
    subgraph "Build Steps"
        Checkout["actions/checkout@v1"]
        Setup["actions/setup-node@v1"]
        Install["yarn && cd fixtures/ng-11 && yarn"]
        Test["xvfb-action + yarn e2e"]
        Build["samuelmeuli/action-electron-builder"]
    end
    
    subgraph "Output"
        Artifacts["Build artifacts"]
        Release["GitHub Release<br/>(if tagged)"]
    end
    
    Push --> Mac
    Push --> Ubuntu
    Push --> Windows
    Tag --> Mac
    Tag --> Ubuntu
    Tag --> Windows
    
    Mac --> Checkout
    Ubuntu --> Checkout
    Windows --> Checkout
    
    Checkout --> Setup
    Setup --> Install
    Install --> Test
    Test --> Build
    
    Build --> Artifacts
    Build --> Release
```

### Automated Release Process

The CI/CD pipeline includes:

1. **Multi-Platform Builds**: Simultaneous builds on macOS, Ubuntu, and Windows
2. **Dependency Installation**: Installs both main and fixture dependencies
3. **End-to-End Testing**: Runs `yarn e2e` with xvfb for headless testing
4. **Conditional Releases**: Automatically creates GitHub releases for version tags
5. **Artifact Generation**: Produces platform-specific distributables

The release condition `${{ startsWith(github.ref, 'refs/tags/v') }}` ensures that only tagged commits trigger releases.

Sources: [.github/workflows/build.yml:1-37]()

### Build Environment Requirements

- **Node.js Version**: 12.x (specified in workflow)
- **Platform Support**: macOS, Ubuntu, Windows
- **Testing Requirements**: xvfb for headless testing on Linux
- **Token Authentication**: Uses `github_token` for release publishing

Sources: [.github/workflows/build.yml:16,32](), [package.json:110-112]()

---

