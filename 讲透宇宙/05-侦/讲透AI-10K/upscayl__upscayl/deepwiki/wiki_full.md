# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [README.md](README.md)
- [electron/utils/show-notification.ts](electron/utils/show-notification.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [renderer/components/sidebar/settings-tab/auto-update-toggle.tsx](renderer/components/sidebar/settings-tab/auto-update-toggle.tsx)
- [renderer/components/sidebar/settings-tab/enable-contributions-toggle.tsx](renderer/components/sidebar/settings-tab/enable-contributions-toggle.tsx)
- [upscayl.mp4](upscayl.mp4)

</details>



This document provides a high-level introduction to Upscayl, a free and open-source AI image upscaler application. It covers the application's core purpose, technology stack, architectural design, and key features. For detailed information about specific subsystems, see [Project Structure](#1.1), [Application Architecture](#2), and [Core Functionality](#3).

## What is Upscayl

Upscayl is a cross-platform desktop application that uses advanced AI algorithms to enlarge and enhance low-resolution images without losing quality. The application leverages Real-ESRGAN models and Vulkan GPU acceleration to perform high-quality image upscaling.

**Core Purpose**: Enable users to upscale images using AI models through an intuitive desktop interface, supporting single image processing, batch operations, and custom model integration.

**Target Platforms**: Windows 10+, macOS 12+, and Linux distributions with Vulkan-compatible GPUs.

Sources: [README.md:52-57](), [package.json:26-27]()

## Technology Stack

Upscayl is built using a modern Electron-based architecture that separates concerns between the user interface and AI processing systems.

### Application Framework

```mermaid
graph TB
    subgraph "Frontend_Layer"
        NextJS["Next.js Renderer Process<br/>React + TypeScript"]
        Jotai["Jotai State Management<br/>Reactive Atoms"]
        TailwindCSS["Tailwind CSS + DaisyUI<br/>Styling System"]
    end
    
    subgraph "Desktop_Framework"
        ElectronMain["Electron Main Process<br/>electron/index.ts"]
        IPC["IPC Communication<br/>electron/commands/"]
    end
    
    subgraph "AI_Processing"
        NCNN["upscayl-ncnn Binary<br/>resources/*/bin/upscayl-bin"]
        Vulkan["Vulkan GPU API<br/>Hardware Acceleration"]
    end
    
    NextJS --> ElectronMain
    Jotai --> NextJS
    TailwindCSS --> NextJS
    ElectronMain --> IPC
    IPC --> NCNN
    NCNN --> Vulkan
```

**Frontend Technologies**:
- **Next.js 15.x**: React-based renderer process for UI components
- **TypeScript**: Type-safe development across the codebase
- **Jotai**: Atomic state management for reactive UI updates
- **Tailwind CSS + DaisyUI**: Utility-first styling with component library

**Desktop Framework**:
- **Electron 33.x**: Cross-platform desktop application framework
- **electron-builder**: Packaging and distribution system

**AI Processing**:
- **upscayl-ncnn**: Custom NCNN-based CLI tool for AI model execution
- **Vulkan API**: GPU acceleration for AI inference

Sources: [package.json:214-223](), [package.json:225-256]()

## High-Level Architecture

The application follows a clear separation between the user interface layer and the AI processing backend, communicating through Electron's IPC system.

### Core System Components

```mermaid
graph TB
    subgraph "renderer_process" ["Renderer Process (Next.js)"]
        pages_index["pages/index.tsx<br/>Main Application Entry"]
        sidebar_components["components/sidebar/<br/>User Controls"]
        atoms["atoms/*-atom.ts<br/>Jotai State Atoms"]
    end
    
    subgraph "main_process" ["Main Process (Electron)"]
        electron_index["electron/index.ts<br/>Window Management"]
        electron_commands["electron/commands/<br/>IPC Handlers"]
        spawn_upscayl["electron/utils/spawn-upscayl.ts<br/>Process Spawning"]
    end
    
    subgraph "external_binaries" ["External Binaries"]
        upscayl_bin["resources/*/bin/upscayl-bin<br/>AI Processing CLI"]
        models["resources/models/<br/>Real-ESRGAN Models"]
    end
    
    pages_index --> electron_commands
    sidebar_components --> atoms
    atoms --> pages_index
    electron_index --> electron_commands
    electron_commands --> spawn_upscayl
    spawn_upscayl --> upscayl_bin
    upscayl_bin --> models
```

### Process Communication Flow

```mermaid
sequenceDiagram
    participant User
    participant renderer as "Renderer Process"
    participant main as "Main Process"
    participant cli as "upscayl-ncnn CLI"
    
    User->>renderer: "Select image & settings"
    renderer->>renderer: "Update Jotai atoms"
    renderer->>main: "ELECTRON_COMMANDS.UPSCAYL"
    main->>main: "spawn-upscayl.ts process"
    main->>cli: "Execute with arguments"
    
    loop "Progress Updates"
        cli-->>main: "stderr progress data"
        main-->>renderer: "UPSCAYL_PROGRESS event"
        renderer->>renderer: "Update progress UI"
    end
    
    cli-->>main: "Process complete"
    main-->>renderer: "UPSCAYL_DONE event"
    renderer->>User: "Display result"
```

Sources: [electron/index.ts:37](), [electron/commands/](), [electron/utils/spawn-upscayl.ts](), [package.json:82-105]()

## Key Features

### Image Processing Capabilities

| Feature | Description | Implementation |
|---------|-------------|----------------|
| **Single Image Upscaling** | Process individual images with AI models | `imageUpscayl` command handler |
| **Batch Processing** | Upscale multiple images in a directory | `batchUpscayl` command handler |
| **Double Upscaling** | Two-pass upscaling for extreme enhancement | `doubleUpscayl` command handler |
| **Custom Models** | Support for user-imported AI models | Model validation and loading system |

### Built-in AI Models

The application includes several pre-trained Real-ESRGAN models optimized for different image types:

- **upscayl-standard-4x**: General-purpose upscaling model
- **remacri-4x**: Foolhardy's model optimized for various content
- **high-fidelity-4x**: HFA2k model for high-quality results
- **ultrasharp-4x**: Kim2091's model for sharp detail enhancement

Sources: [common/models-list.ts](), [README.md:230-232]()

### Platform Integration

**Cross-Platform Distribution**:
- **Linux**: Flatpak, AppImage, DEB/RPM packages, Snap
- **macOS**: DMG installer, Mac App Store, Homebrew Cask
- **Windows**: NSIS installer, portable ZIP

**Hardware Requirements**:
- Vulkan-compatible GPU (dedicated GPU recommended)
- Sufficient VRAM for model loading and processing

Sources: [package.json:169-195](), [README.md:81-141]()

## Development Workflow

The application uses a standard Node.js development workflow with TypeScript compilation and Electron packaging.

**Key Commands**:
- `npm run start`: Development server with hot reload
- `npm run build`: Production build compilation
- `npm run dist`: Cross-platform packaging with electron-builder

**Build Configuration**:
- TypeScript compilation to `export/` directory
- Next.js static export to `renderer/out/`
- Platform-specific binary bundling in `resources/*/bin/`

Sources: [package.json:38-71]()

## Project Scope

This overview covers the fundamental architecture and purpose of Upscayl. For implementation details, refer to:

- **Code Organization**: [Project Structure](#1.1)
- **Electron Architecture**: [Application Architecture](#2)
- **AI Processing**: [Core Functionality](#3)
- **User Interface**: [User Interface](#4)
- **Platform Support**: [Platform Support](#5)
- **Build System**: [Build and Deployment](#6)

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [next.config.js](next.config.js)
- [notarize.js](notarize.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [renderer/components/sidebar/settings-tab/auto-update-toggle.tsx](renderer/components/sidebar/settings-tab/auto-update-toggle.tsx)
- [renderer/components/sidebar/settings-tab/enable-contributions-toggle.tsx](renderer/components/sidebar/settings-tab/enable-contributions-toggle.tsx)
- [renderer/components/sidebar/upscayl-tab/upscayl-steps.tsx](renderer/components/sidebar/upscayl-tab/upscayl-steps.tsx)
- [renderer/tsconfig.json](renderer/tsconfig.json)
- [scripts/generate-schema.js](scripts/generate-schema.js)
- [scripts/validate-schema.js](scripts/validate-schema.js)
- [tsconfig.json](tsconfig.json)

</details>



This document provides an overview of the Upscayl repository structure, explaining how the codebase is organized, the main directories, and how components relate to each other. The focus is on helping developers understand the physical arrangement of files and folders in the project, not the runtime architecture (for information about the application architecture, see [Application Architecture](#2)).

## Overview of Repository Structure

Upscayl is built as an Electron application with a Next.js/React-based frontend. The codebase follows a clear separation between the frontend (renderer process) and backend (main process) components, with additional resources for various platforms.

### High-Level Repository Structure

```mermaid
graph TD
    subgraph ROOT["Repository Root"]
        MAIN["package.json<br/>(main: export/electron/index.js)"]
        TS["tsconfig.json"]
        NEXT["next.config.js"]
        IGNORE[".gitignore"]
        NOTARIZE["notarize.js"]
    end

    subgraph ELECTRON["electron/"]
        EL_INDEX["index.ts"]
        EL_COMMANDS["commands/"]
        EL_UTILS["utils/"]
    end

    subgraph RENDERER["renderer/"]
        R_PAGES["pages/"]
        R_COMPONENTS["components/"]
        R_ATOMS["atoms/"]
        R_LOCALES["locales/"]
        R_TSCONFIG["tsconfig.json"]
    end

    subgraph RESOURCES["resources/"]
        RES_MODELS["models/"]
        RES_BIN["${os}/bin/upscayl-bin"]
        RES_ICONS["icons/"]
        RES_ENTITLEMENTS["entitlements.*.plist"]
    end

    subgraph COMMON["common/"]
        COM_FEATURE["feature-flags.ts"]
        COM_ELECTRON["electron-commands.ts"]
        COM_MODELS["models-list.ts"]
    end

    subgraph SCRIPTS["scripts/"]
        SCR_VALIDATE["validate-schema.js"]
        SCR_GENERATE["generate-schema.js"]
    end

    subgraph OUTPUT["Output (Generated)"]
        EXPORT["export/"]
        R_OUT["renderer/out/"]
        NODE["node_modules/"]
    end

    ROOT --> ELECTRON
    ROOT --> RENDERER
    ROOT --> RESOURCES
    ROOT --> COMMON
    ROOT --> SCRIPTS
    ROOT --> OUTPUT
```

Sources: [package.json:37](), [tsconfig.json:18-25](), [next.config.js:5-16](), [notarize.js:1-19]()
</thinking>

<old_str>
## Backend Organization (Electron)

The `electron/` directory contains the main process code for the Electron application. This is the backend layer that interacts with the operating system, manages windows, and handles file operations.

### Electron Main Process Structure

```mermaid
graph TD
    subgraph ELECTRON["electron/"]
        INDEX["index.ts"]
        COMMANDS["commands/"]
        UTILS["utils/"]
    end

    INDEX --> |"Registers IPC handlers from"| COMMANDS
    INDEX --> |"Uses utilities from"| UTILS

    subgraph COMMAND_MODULES["IPC Command Handlers"]
        COMMANDS --> FILE_CMD["file-commands.ts"]
        COMMANDS --> UPSCAYL_CMD["upscayl-commands.ts"] 
        COMMANDS --> SETTINGS_CMD["settings-commands.ts"]
        COMMANDS --> MODEL_CMD["model-commands.ts"]
    end

    subgraph UTIL_MODULES["Utility Modules"]
        UTILS --> CONFIG["config-variables.ts"]
        UTILS --> PATHS["path-constants.ts"]
        UTILS --> NOTIFY["show-notification.ts"]
        UTILS --> SPAWN["spawn-upscayl.ts"]
        UTILS --> ARGS["get-arguments.ts"]
    end

    subgraph COMPILED_OUTPUT["Compiled Output"]
        EXPORT_ELECTRON["export/electron/"]
        INDEX --> |"Compiles to"| EXPORT_ELECTRON
        COMMANDS --> |"Compiles to"| EXPORT_ELECTRON
        UTILS --> |"Compiles to"| EXPORT_ELECTRON
    end
```

### Main Process Responsibilities

The main process (`electron/index.ts`) is responsible for:
- Managing application lifecycle and window creation
- Registering IPC command handlers from `commands/` directory
- Spawning `upscayl-bin` processes for AI image processing
- Handling file system operations and path management
- Managing electron-settings for user preferences
- System notifications and auto-updates via `electron-updater`

### IPC Communication Flow

```mermaid
sequenceDiagram
    participant R as "renderer/components"
    participant W as "window.electron.invoke"
    participant M as "electron/index.ts"
    participant H as "commands/*.ts"
    participant B as "upscayl-bin"

    R->>W: "ELECTRON_COMMANDS.SELECT_FILE"
    W->>M: "IPC Call"
    M->>H: "Route to file-commands.ts"
    H-->>M: "File path result"
    M-->>W: "IPC Response"
    W-->>R: "File path"

    R->>W: "ELECTRON_COMMANDS.UPSCAYL"
    W->>M: "IPC Call with payload"
    M->>H: "Route to upscayl-commands.ts"
    H->>B: "spawn upscayl-bin process"
    B-->>H: "Progress events"
    H-->>M: "UPSCAYL_PROGRESS"
    M-->>R: "Progress updates"
```

Sources: [package.json:37](), [tsconfig.json:13](), [tsconfig.json:19]()
</old_str>
<new_str>
## Main Directories

The repository is organized into the following main directories:

| Directory | Purpose | Key Files | Output Location |
|-----------|---------|-----------|-----------------|
| `electron/` | Electron main process code, IPC handlers, system utilities | `index.ts`, `commands/`, `utils/` | `export/electron/` |
| `renderer/` | Next.js/React UI, components, state management, localization | `pages/`, `components/`, `atoms/`, `locales/` | `renderer/out/` |
| `resources/` | AI models, platform binaries, icons, entitlements | `models/`, `{os}/bin/`, `icons/`, `*.plist` | Packaged with app |
| `common/` | Shared code between processes | `feature-flags.ts`, `electron-commands.ts`, `models-list.ts` | `export/common/` |
| `scripts/` | Build utilities and validation | `validate-schema.js`, `generate-schema.js` | N/A (dev only) |
| `export/` | Compiled TypeScript output | Generated `.js` files | Used by `electron-builder` |

### Configuration Files

| File | Purpose |
|------|---------|
| `package.json` | Main project config, dependencies, build scripts, electron-builder config |
| `tsconfig.json` | Root TypeScript configuration with path mappings |
| `renderer/tsconfig.json` | Renderer-specific TypeScript configuration |
| `next.config.js` | Next.js configuration for static export |
| `notarize.js` | macOS notarization script for App Store builds |
| `.gitignore` | Git ignore patterns for build outputs and dependencies |

Sources: [package.json:37](), [package.json:196-198](), [tsconfig.json:6](), [tsconfig.json:12-16](), [renderer/tsconfig.json:17-22](), [next.config.js:5-16](), [notarize.js:4-19]()

## Main Directories

The repository is organized into the following main directories:

| Directory | Purpose |
|-----------|---------|
| `electron/` | Contains the Electron main process code, including IPC communication handlers and utility functions |
| `renderer/` | Contains the Next.js/React-based UI, including pages, components, styling, and localization files |
| `resources/` | Contains assets like AI models, platform-specific binaries, icons, and entitlements |
| `common/` | Contains shared code between renderer and main processes, like types, constants, and feature flags |
| `scripts/` | Contains build and utility scripts, including schema validation for localization |
| `build/` | Contains build configuration and assets |
| `export/` | Output directory for compiled TypeScript files |

Sources: [package.json:197-198](), [package.json:82-104](), [tsconfig.json:6-7]()

## Frontend Organization (Renderer)

The `renderer/` directory contains the Next.js/React-based frontend of the application. This is structured following Next.js conventions but adapted for Electron static export.

### Renderer Process Structure

```mermaid
graph TD
    subgraph RENDERER["renderer/"]
        PAGES["pages/"]
        COMPONENTS["components/"]
        ATOMS["atoms/"]
        LOCALES["locales/"]
        LIB["lib/"]
        STYLES["styles/"]
        R_CONFIG["tsconfig.json"]
    end

    PAGES --> |"Imports from"| COMPONENTS
    COMPONENTS --> |"Uses state from"| ATOMS
    COMPONENTS --> |"Uses translations from"| LOCALES
    COMPONENTS --> |"Uses utilities from"| LIB

    subgraph COMPONENT_STRUCTURE["components/"]
        SIDEBAR["sidebar/"]
        HOOKS["hooks/"]
        UI["ui/"]
        MAIN_CONTENT["main-content/"]
    end

    subgraph SIDEBAR_COMPONENTS["sidebar/"]
        UPSCAYL_TAB["upscayl-tab/"]
        SETTINGS_TAB["settings-tab/"]
        UPSCAYL_TAB --> UPSCAYL_STEPS["upscayl-steps.tsx"]
        UPSCAYL_TAB --> SELECT_MODEL["select-model-dialog.tsx"]
        SETTINGS_TAB --> AUTO_UPDATE["auto-update-toggle.tsx"]
        SETTINGS_TAB --> CONTRIBUTIONS["enable-contributions-toggle.tsx"]
    end

    subgraph JOTAI_ATOMS["atoms/"]
        USER_SETTINGS["user-settings-atom.ts"]
        TRANSLATIONS["translations-atom.ts"]
        IMAGE_PATH["image-path-atom.ts"]
        MODEL["model-atom.ts"]
    end

    subgraph LOCALIZATION["locales/"]
        EN_JSON["en.json (base)"]
        OTHER_LOCALES["*.json (other languages)"]
    end

    subgraph BUILD_OUTPUT["Built Output"]
        RENDERER_OUT["renderer/out/"]
        PAGES --> |"Next.js export"| RENDERER_OUT
        COMPONENTS --> |"Bundled into"| RENDERER_OUT
    end
```

### Component Organization Examples

Key component files and their structure:

```mermaid
graph LR
    subgraph UPSCAYL_STEPS["upscayl-steps.tsx"]
        US_IMPORTS["useAtom, useAtomValue"]
        US_ATOMS["scaleAtom, progressAtom, savedOutputPathAtom"]
        US_ELECTRON["window.electron.invoke"]
        US_COMMANDS["ELECTRON_COMMANDS.SELECT_FOLDER"]
    end

    subgraph TOGGLES["settings toggles"]
        AUTO_TOGGLE["auto-update-toggle.tsx"]
        CONTRIB_TOGGLE["enable-contributions-toggle.tsx"]
        AT_ATOM["autoUpdateAtom"]
        CT_ATOM["enableContributionAtom"]
    end

    US_IMPORTS --> US_ATOMS
    US_ELECTRON --> US_COMMANDS
    AUTO_TOGGLE --> AT_ATOM
    CONTRIB_TOGGLE --> CT_ATOM
```

### Frontend Technology Stack

- **Next.js**: Configured for static export with `output: "export"` in `next.config.js`
- **React**: UI framework with functional components and hooks
- **Jotai**: State management with atomic state updates
- **Tailwind CSS + DaisyUI**: Utility-first CSS framework with component library
- **TypeScript**: Type safety with renderer-specific `tsconfig.json` configuration
- **Internationalization**: JSON-based locale files with schema validation

Sources: [renderer/components/sidebar/upscayl-tab/upscayl-steps.tsx:1-17](), [renderer/components/sidebar/settings-tab/auto-update-toggle.tsx:1-27](), [renderer/components/sidebar/settings-tab/enable-contributions-toggle.tsx:1-31](), [renderer/tsconfig.json:17-22](), [next.config.js:5-16]()

## Build Configuration

Upscayl uses Electron Builder for packaging and distribution. The build configuration is defined in `package.json` under the `build` key, with additional configuration files for specific platforms.

### Build System Architecture

```mermaid
graph TD
    subgraph BUILD_CONFIG["Build Configuration"]
        PKG_BUILD["package.json build"]
        MAS_JSON["mas.json"]
        MAS_DEV["mas-dev.json"]
        MAC_DEV["mac-dev.json"]
        NOTARIZE_JS["notarize.js"]
    end

    subgraph BUILD_SCRIPTS["package.json scripts"]
        TSC["tsc (TypeScript compilation)"]
        VALIDATE["validate-schema"]
        NEXT_BUILD["next build renderer"]
        ELECTRON_BUILDER["electron-builder"]
    end

    subgraph PLATFORM_BUILDS["Platform-Specific Scripts"]
        DIST_MAC["dist:mac, dist:mac-arm64"]
        DIST_WIN["dist:win, dist:msi"]
        DIST_LINUX["dist:appimage, dist:flatpak, dist:deb, dist:rpm"]
        DIST_MAS["dist:mas, dist:mas-dev"]
    end

    TSC --> |"Compiles to"| EXPORT_DIR["export/"]
    NEXT_BUILD --> |"Builds to"| RENDERER_OUT["renderer/out/"]
    VALIDATE --> |"Validates"| LOCALES["renderer/locales/*.json"]

    ELECTRON_BUILDER --> |"Uses config from"| PKG_BUILD
    DIST_MAS --> |"Uses config from"| MAS_JSON
    DIST_MAC --> |"Triggers"| NOTARIZE_JS

    subgraph DISTRIBUTION_OUTPUTS["Distribution Outputs"]
        MAC_DMG["macOS DMG"]
        MAC_ZIP["macOS ZIP (Universal)"]
        WIN_NSIS["Windows NSIS Installer"]
        LINUX_APPIMAGE["Linux AppImage"]
        FLATPAK["Flatpak Package"]
        MAS_PKG["Mac App Store Package"]
    end

    DIST_MAC --> MAC_DMG
    DIST_MAC --> MAC_ZIP
    DIST_WIN --> WIN_NSIS
    DIST_LINUX --> LINUX_APPIMAGE
    DIST_LINUX --> FLATPAK
    DIST_MAS --> MAS_PKG
```

### Resource Packaging Configuration

```mermaid
graph TD
    subgraph EXTRA_FILES["extraFiles Configuration"]
        PLATFORM_BINS["resources/${os}/bin → resources/bin"]
        AI_MODELS["resources/models → resources/models"]
        ICONS["resources/icons/*.png → resources/*.png"]
    end

    subgraph ASAR_CONFIG["ASAR Packaging"]
        ASAR_TRUE["asar: true"]
        ASAR_UNPACK["asarUnpack: **/node_modules/sharp/**/*"]
    end

    subgraph PLATFORM_SPECIFIC["Platform-Specific Configs"]
        MAC_CONFIG["mac: hardenedRuntime, entitlements, minimumSystemVersion"]
        WIN_CONFIG["win: publisherName, NSIS installer"]
        LINUX_CONFIG["linux: category, maintainer, multiple targets"]
        MAS_CONFIG["mas: category, entitlements, provisioningProfile"]
    end

    EXTRA_FILES --> |"Packaged with app"| PLATFORM_BINS
    ASAR_CONFIG --> |"Excludes from ASAR"| ASAR_UNPACK
    MAC_CONFIG --> |"Requires"| NOTARIZE["notarize.js"]
```

### Schema Validation System

The build process includes validation for internationalization files:

```mermaid
graph LR
    subgraph VALIDATION["Schema Validation"]
        GEN_SCHEMA["generate-schema.js"]
        VALIDATE_SCHEMA["validate-schema.js"]
        EN_JSON["renderer/locales/en.json"]
        OTHER_LOCALES["Other *.json files"]
    end

    EN_JSON --> |"Generates schema from"| GEN_SCHEMA
    GEN_SCHEMA --> |"Creates schema for"| VALIDATE_SCHEMA
    VALIDATE_SCHEMA --> |"Validates structure of"| OTHER_LOCALES
    VALIDATE_SCHEMA --> |"Called by"| BUILD_SCRIPT["npm run build"]
```

### Build Script Flow

The complete build process follows this sequence:
1. `tsc` - Compile TypeScript files to `export/` directory
2. `validate-schema` - Validate all locale files against base schema
3. `next build renderer` - Build Next.js app to `renderer/out/`
4. `electron-builder` - Package application with platform-specific configuration

Sources: [package.json:73-202](), [package.json:38-71](), [notarize.js:4-19](), [scripts/validate-schema.js:8-36](), [scripts/generate-schema.js:1-36]()

## Resources and Assets

The `resources/` directory contains various assets and platform-specific files needed for the application:

```mermaid
graph TD
    subgraph "resources/"
        M["models/"]
        OS["{os}/bin/"]
        I["icons/"]
        E["entitlements.*.plist"]
    end

    subgraph "Models"
        M --> M1["Real-ESRGAN Models"]
        M --> M2["Custom Models"]
    end

    subgraph "Platform Binaries (upscayl-bin)"
        OS --> Win["win/bin/"]
        OS --> Mac["mac/bin/"]
        OS --> Linux["linux/bin/"]
    end

    subgraph "Binary Contents"
        Win --> W1["upscayl.exe"]
        Mac --> Ma1["upscayl"]
        Linux --> L1["upscayl"]
    end

    subgraph "Icons and Graphics"
        I --> I1["128x128.png"]
        I --> I2["512x512.png"]
    end
```

The resources directory contains:
- **AI Models**: Pre-trained models for image upscaling (Real-ESRGAN)
- **Platform-specific Binaries**: Compiled binaries for different operating systems (upscayl-bin)
- **Icons**: Application icons in various formats and resolutions
- **Entitlements**: macOS-specific entitlement files for App Store compliance and notarization

Sources: [package.json:82-104](), [package.json:106-127](), [package.json:97-104]()

## Development and Build Workflow

The development and build workflow is orchestrated through `package.json` scripts that handle TypeScript compilation, validation, and packaging.

### Development Workflow

```mermaid
flowchart TD
    subgraph DEV_CYCLE["Development Cycle"]
        EDIT["Edit Source Files"]
        TSC_DEV["npm run tsc"]
        START["npm run start/dev"]
        ELECTRON_DEV["Electron Development"]
    end

    EDIT --> TSC_DEV
    TSC_DEV --> |"Compiles electron/, common/ → export/"| START
    START --> |"Launches"| ELECTRON_DEV
    ELECTRON_DEV --> |"Hot reload changes"| EDIT

    subgraph SOURCE_DIRS["Source Directories"]
        ELECTRON_SRC["electron/*.ts"]
        COMMON_SRC["common/*.ts"]
        RENDERER_SRC["renderer/**/*"]
    end

    subgraph OUTPUT_DIRS["Compiled Output"]
        EXPORT_OUT["export/electron/"]
        EXPORT_COMMON["export/common/"]
        RENDERER_OUT["renderer/.next/"]
    end

    SOURCE_DIRS --> |"tsc compiles"| OUTPUT_DIRS
```

### Production Build Pipeline

```mermaid
flowchart TD
    subgraph BUILD_PIPELINE["Build Pipeline"]
        BUILD_START["npm run build"]
        TSC_COMPILE["tsc"]
        VALIDATE_STEP["validate-schema"]
        NEXT_BUILD["next build renderer"]
        BUILD_COMPLETE["Build Complete"]
    end

    BUILD_START --> TSC_COMPILE
    TSC_COMPILE --> VALIDATE_STEP
    VALIDATE_STEP --> NEXT_BUILD
    NEXT_BUILD --> BUILD_COMPLETE

    subgraph VALIDATION_DETAIL["Schema Validation Detail"]
        EN_BASE["en.json (base schema)"]
        OTHER_LANGS["All *.json locale files"]
        GEN_SCRIPT["generate-schema.js"]
        VAL_SCRIPT["validate-schema.js"]
    end

    VALIDATE_STEP --> GEN_SCRIPT
    GEN_SCRIPT --> |"Reads"| EN_BASE
    VAL_SCRIPT --> |"Validates"| OTHER_LANGS

    subgraph DISTRIBUTION["Distribution Packaging"]
        DIST_COMMAND["npm run dist"]
        ELECTRON_BUILDER["electron-builder"]
        PLATFORM_PACKAGES["Platform-specific packages"]
    end

    BUILD_COMPLETE --> DIST_COMMAND
    DIST_COMMAND --> ELECTRON_BUILDER
    ELECTRON_BUILDER --> PLATFORM_PACKAGES
```

### Platform-Specific Build Commands

```mermaid
graph LR
    subgraph PLATFORM_SCRIPTS["Platform Build Scripts"]
        DIST_MAC["dist:mac<br/>Universal macOS"]
        DIST_MAC_ARM["dist:mac-arm64<br/>ARM64 macOS"]
        DIST_WIN["dist:win<br/>Windows NSIS"]
        DIST_LINUX["dist:linux<br/>All Linux formats"]
        DIST_MAS["dist:mas<br/>Mac App Store"]
    end

    subgraph SPECIFIC_FORMATS["Specific Format Scripts"]
        DIST_DMG["dist:dmg"]
        DIST_APPIMAGE["dist:appimage"] 
        DIST_FLATPAK["dist:flatpak"]
        DIST_DEB["dist:deb"]
        DIST_RPM["dist:rpm"]
    end

    PLATFORM_SCRIPTS --> |"Can also use"| SPECIFIC_FORMATS

    subgraph SPECIAL_SCRIPTS["Special Build Scripts"]
        ENABLE_STORE["enable-store<br/>(modifies feature-flags.ts)"]
        DISABLE_STORE["disable-store<br/>(reverts feature-flags.ts)"]
        NOTARIZE_FLOW["macOS notarization<br/>(notarize.js)"]
    end

    DIST_MAS --> |"Uses"| ENABLE_STORE
    DIST_MAS --> |"Triggers"| NOTARIZE_FLOW
```

### Key Script Commands

| Command | Purpose | Steps |
|---------|---------|-------|
| `npm run dev` | Development | `tsc` → launch Electron |
| `npm run build` | Production build | `tsc` → `validate-schema` → `next build renderer` |
| `npm run dist` | Package for distribution | `build` → `electron-builder` |
| `npm run validate-schema` | Validate i18n files | Check all locale files against `en.json` schema |

The workflow separates concerns clearly: TypeScript compilation handles the backend, Next.js handles the frontend build, schema validation ensures i18n consistency, and electron-builder handles final packaging with platform-specific configurations.

Sources: [package.json:38-71](), [scripts/validate-schema.js:8-36](), [scripts/generate-schema.js:1-36](), [package.json:69-70]()

## Platform-Specific Components

Upscayl supports multiple platforms, with specific adaptations for each:

| Platform | Specific Components | Build Scripts |
|----------|---------------------|---------------|
| Windows | Windows-specific binaries and NSIS installer | `dist:win`, `dist:msi` |
| macOS | Universal and ARM64 builds, App Store (MAS) packaging, entitlements, notarization | `dist:mac`, `dist:mac-arm64`, `dist:mas` |
| Linux | Multiple distribution formats (AppImage, Flatpak, DEB, RPM) | `dist:appimage`, `dist:flatpak`, `dist:deb`, `dist:rpm` |

Each platform has:
- Custom binary executables for the AI upscaling engine (`upscayl-bin`)
- Platform-specific packaging configurations
- File path handling adaptations
- OS-specific UI adjustments
- Feature flags for platform-specific behavior (e.g., `APP_STORE_BUILD`)

Sources: [package.json:128-195](), [package.json:45-67](), [renderer/components/sidebar/upscayl-tab/upscayl-steps.tsx:204-214]()

## Directory Relationships

This diagram shows how code in different directories interacts with each other:

```mermaid
flowchart TD
    subgraph "Application Structure"
        direction TB
        Main["Main Process (electron/)"]
        Renderer["Renderer Process (renderer/)"]
        Common["Common Code (common/)"]
        Resources["Resources (resources/)"]
    end

    Main <--> |"IPC Communication"| Renderer
    Main --> |"Uses"| Common
    Renderer --> |"Uses"| Common
    Main --> |"Loads"| Resources
    Renderer --> |"References"| Resources

    subgraph "Runtime Flow"
        User["User Interface"] --> |"Triggers Action"| Renderer
        Renderer --> |"Sends Command via window.electron.invoke"| Main
        Main --> |"Spawns Process"| AI["upscayl-bin Process"]
        AI --> |"Returns Result"| Main
        Main --> |"Updates UI via IPC Events"| Renderer
    end
```

Sources: [package.json:37-38](), [renderer/components/sidebar/upscayl-tab/upscayl-steps.tsx:62]()

## Development and Build Workflow

The development and build workflow is defined in the package.json scripts:

- **Development**: `npm run start` or `npm run dev` compiles TypeScript and runs Electron
- **Building**: `npm run build` compiles TypeScript, validates schemas, and builds the Next.js renderer
- **Packaging**: `npm run dist` builds and packages the application for distribution
- **Platform-specific builds**: Separate scripts for each platform and distribution format
- **Schema Validation**: `npm run validate-schema` validates localization files against the schema

```mermaid
flowchart LR
    subgraph "Development Workflow"
        TS["TypeScript Files"] --> TSC["tsc (TypeScript Compiler)"]
        TSC --> OUT["export/ Directory"]
        NEXT["Next.js Build"] --> ROUT["renderer/out Directory"]
        SCHEMA["Schema Validation"] --> NEXT
        
        DEV["npm run dev"] --> TSC
        DEV --> ELECTRON["Electron Process"]
        
        BUILD["npm run build"] --> TSC
        BUILD --> SCHEMA
        BUILD --> NEXT
        
        DIST["npm run dist"] --> BUILD
        DIST --> EB["electron-builder"]
        EB --> PKG["Platform Packages"]
    end
```

The development workflow involves editing files in the source directories, running the development server to test changes, and using the build scripts to create distributable packages.

Sources: [package.json:38-72](), [package.json:42-43](), [scripts/validate-schema.js:8-36]()

## Conclusion

This overview of the Upscayl project structure provides a foundation for understanding how the codebase is organized. The clear separation between main process (backend) and renderer process (frontend) is a standard Electron pattern, while the organization of resources and platform-specific code highlights the cross-platform nature of the application.

For more detailed information about how these components interact at runtime, see [Application Architecture](#2) and the subsequent pages on specific subsystems.

---

# Page: Application Architecture

# Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/commands/custom-models-select.ts](electron/commands/custom-models-select.ts)
- [electron/commands/get-models-list.ts](electron/commands/get-models-list.ts)
- [electron/commands/select-file.ts](electron/commands/select-file.ts)
- [electron/commands/select-folder.ts](electron/commands/select-folder.ts)
- [electron/commands/stop.ts](electron/commands/stop.ts)
- [electron/index.ts](electron/index.ts)
- [electron/main-window.ts](electron/main-window.ts)
- [electron/utils/config-variables.ts](electron/utils/config-variables.ts)
- [electron/utils/get-models.ts](electron/utils/get-models.ts)
- [electron/utils/logit.ts](electron/utils/logit.ts)
- [renderer/pages/index.tsx](renderer/pages/index.tsx)

</details>



This page provides an overview of Upscayl's core architecture, explaining the high-level organization of the application and how its major components interact. For detailed information about specific subsystems, see [Main Process](#2.1), [Renderer Process](#2.2), and [State Management](#2.3).

## System Overview

Upscayl is built as an Electron application with a Next.js React frontend. It follows the standard Electron architecture with a main process that handles system-level operations and a renderer process that manages the user interface. The application's core functionality revolves around AI-powered image upscaling, which is performed by platform-specific `upscayl-bin` executables.

```mermaid
graph TB
    subgraph "Main Process (electron/)"
        ElectronIndex["index.ts"]
        MainWindow["main-window.ts"]
        Commands["commands/"]
        ConfigVars["utils/config-variables.ts"]
    end

    subgraph "Renderer Process (renderer/)"
        NextApp["Next.js Application"]
        HomePage["pages/index.tsx"]
        JotaiAtoms["atoms/"]
        Components["components/"]
    end

    subgraph "External Systems"
        UpscaylBin["upscayl-bin executables"]
        AIModels["AI Models (.param/.bin)"]
        FileSystem["File System"]
    end

    ElectronIndex --> MainWindow
    ElectronIndex --> Commands
    MainWindow --> NextApp
    HomePage --> JotaiAtoms
    HomePage --> Components
    Commands --> ConfigVars
    Commands --> UpscaylBin
    Commands --> AIModels
    Commands --> FileSystem
    
    NextApp <--> ElectronIndex
```

Sources: [electron/index.ts:1-125](), [electron/main-window.ts:1-82](), [renderer/pages/index.tsx:1-360](), [electron/utils/config-variables.ts:1-126]()

## Process Architecture

Upscayl follows Electron's process model with two main types of processes:

1. **Main Process**: A single Node.js process that controls the application lifecycle, manages windows, and handles system-level operations
2. **Renderer Process**: A Chromium-based process that renders the user interface using Next.js and React

```mermaid
flowchart TB
    subgraph "Electron Application"
        subgraph "Main Process (Node.js)"
            IndexTS["index.ts"]
            MainWindowTS["main-window.ts"]
            SelectFile["commands/select-file.ts"]
            SelectFolder["commands/select-folder.ts"]
            ImageUpscayl["commands/image-upscayl.ts"]
            BatchUpscayl["commands/batch-upscayl.ts"]
            ConfigVars["utils/config-variables.ts"]
            LogitUtil["utils/logit.ts"]
        end

        subgraph "Renderer Process (Chromium + Next.js)"
            HomeComponent["pages/index.tsx"]
            SidebarComponent["components/sidebar"]
            MainContentComponent["components/main-content"]
            UserSettingsAtom["atoms/user-settings-atom"]
            ModelsListAtom["atoms/models-list-atom"]
            TranslationsAtom["atoms/translations-atom"]
        end
        
        subgraph "IPC Communication"
            ElectronCommands["ELECTRON_COMMANDS"]
            IPCMain["ipcMain handlers"]
            WindowElectron["window.electron API"]
        end
    end

    IndexTS --> MainWindowTS
    IndexTS --> IPCMain
    IPCMain --> SelectFile
    IPCMain --> SelectFolder
    IPCMain --> ImageUpscayl
    IPCMain --> BatchUpscayl
    SelectFile --> ConfigVars
    SelectFolder --> ConfigVars
    
    HomeComponent --> UserSettingsAtom
    HomeComponent --> ModelsListAtom
    HomeComponent --> TranslationsAtom
    HomeComponent --> SidebarComponent
    HomeComponent --> MainContentComponent
    
    HomeComponent <--> WindowElectron
    WindowElectron <--> ElectronCommands
    ElectronCommands <--> IPCMain
    
    LogitUtil --> WindowElectron
```

Sources: [electron/index.ts:1-125](), [electron/main-window.ts:1-82](), [renderer/pages/index.tsx:1-360](), [electron/commands/select-file.ts:1-87](), [electron/commands/select-folder.ts:1-50](), [electron/utils/config-variables.ts:1-126]()

## Initialization Flow

When Upscayl starts, it follows this initialization sequence:

```mermaid
sequenceDiagram
    participant ElectronApp as "app (Electron)"
    participant IndexTS as "electron/index.ts"
    participant MainWindowTS as "electron/main-window.ts"
    participant HomeComponent as "renderer/pages/index.tsx"
    participant JotaiAtoms as "Jotai Atoms"
    
    ElectronApp->>IndexTS: "ready" event
    IndexTS->>IndexTS: prepareNext("./renderer")
    IndexTS->>IndexTS: Register file/public protocols
    IndexTS->>IndexTS: Register ipcMain handlers
    IndexTS->>MainWindowTS: createMainWindow()
    MainWindowTS->>MainWindowTS: new BrowserWindow()
    MainWindowTS->>MainWindowTS: loadURL(renderer path)
    MainWindowTS->>MainWindowTS: fetchLocalStorage()
    MainWindowTS->>IndexTS: Check autoUpdater.checkForUpdates()
    
    HomeComponent->>HomeComponent: useState for local state
    HomeComponent->>JotaiAtoms: useAtomValue/useSetAtom hooks
    HomeComponent->>HomeComponent: initCustomModels()
    HomeComponent->>HomeComponent: Set up IPC event listeners
    HomeComponent->>IndexTS: Listen for ELECTRON_COMMANDS events
    
    Note over IndexTS,HomeComponent: IPC bridge established
    IndexTS->>HomeComponent: Send OS platform info
    IndexTS->>HomeComponent: Send custom model files list
```

Sources: [electron/index.ts:28-71](), [electron/main-window.ts:12-75](), [renderer/pages/index.tsx:27-295](), [electron/utils/config-variables.ts:82-125]()

## Command-based Architecture

Upscayl uses a command-based architecture for communication between the main and renderer processes. Commands are defined in a shared constants file and handled by dedicated handler functions in the main process.

### Command Registration

The main process registers IPC handlers using `ipcMain.handle()` for request-response patterns and `ipcMain.on()` for fire-and-forget commands:

```mermaid
graph TB
    subgraph "IPC Registration in electron/index.ts"
        IPCMain["ipcMain"]
        
        subgraph "Handle Commands (Request-Response)"
            SelectFileCmd["ELECTRON_COMMANDS.SELECT_FILE"]
            SelectFolderCmd["ELECTRON_COMMANDS.SELECT_FOLDER"]
            CustomModelsCmd["ELECTRON_COMMANDS.SELECT_CUSTOM_MODEL_FOLDER"]
            GetGPUInfo["get-gpu-info"]
            GetAppVersion["get-app-version"]
        end
        
        subgraph "On Commands (Fire-and-Forget)"
            StopCmd["ELECTRON_COMMANDS.STOP"]
            OpenFolderCmd["ELECTRON_COMMANDS.OPEN_FOLDER"]
            GetModelsCmd["ELECTRON_COMMANDS.GET_MODELS_LIST"]
            UpscaylCmd["ELECTRON_COMMANDS.UPSCAYL"]
            FolderUpscaylCmd["ELECTRON_COMMANDS.FOLDER_UPSCAYL"]
            DoubleUpscaylCmd["ELECTRON_COMMANDS.DOUBLE_UPSCAYL"]
            PasteImageCmd["ELECTRON_COMMANDS.PASTE_IMAGE"]
        end
    end
    
    subgraph "Command Handlers"
        SelectFileHandler["commands/select-file.ts"]
        SelectFolderHandler["commands/select-folder.ts"]
        CustomModelsHandler["commands/custom-models-select.ts"]
        StopHandler["commands/stop.ts"]
        ImageUpscaylHandler["commands/image-upscayl.ts"]
        BatchUpscaylHandler["commands/batch-upscayl.ts"]
        DoubleUpscaylHandler["commands/double-upscayl.ts"]
        PasteImageHandler["commands/paste-image.ts"]
    end
    
    SelectFileCmd --> SelectFileHandler
    SelectFolderCmd --> SelectFolderHandler
    CustomModelsCmd --> CustomModelsHandler
    StopCmd --> StopHandler
    UpscaylCmd --> ImageUpscaylHandler
    FolderUpscaylCmd --> BatchUpscaylHandler
    DoubleUpscaylCmd --> DoubleUpscaylHandler
    PasteImageCmd --> PasteImageHandler
```

Sources: [electron/index.ts:84-124](), [electron/commands/select-file.ts:8-86](), [electron/commands/select-folder.ts:10-49](), [electron/commands/stop.ts:5-16](), [electron/commands/custom-models-select.ts:14-68]()

### Configuration Management

The application uses a hybrid configuration approach with three storage layers:

```mermaid
graph TB
    subgraph "Configuration Storage Layers"
        subgraph "Main Process Variables"
            SavedImagePath["savedImagePath"]
            SavedBatchPath["savedBatchUpscaylFolderPath"]
            SavedCustomModels["savedCustomModelsPath"]
            ChildProcesses["childProcesses[]"]
            TurnOffNotifications["turnOffNotifications"]
        end
        
        subgraph "Persistent Storage"
            ElectronSettings["electron-settings"]
            LocalStorage["localStorage (renderer)"]
        end
        
        subgraph "Runtime State"
            JotaiAtoms["Jotai Atoms"]
        end
    end
    
    subgraph "Synchronization Flow"
        FetchLocalStorage["fetchLocalStorage()"]
        SetConfigVars["setSaved...() functions"]
        MainWindowTS["main-window.ts"]
    end
    
    LocalStorage --> FetchLocalStorage
    FetchLocalStorage --> SetConfigVars
    SetConfigVars --> SavedImagePath
    SetConfigVars --> SavedBatchPath
    SetConfigVars --> SavedCustomModels
    SetConfigVars --> TurnOffNotifications
    
    ElectronSettings --> SavedCustomModels
    MainWindowTS --> FetchLocalStorage
    
    JotaiAtoms <--> LocalStorage
```

**Configuration Variables:**

| Variable | Storage | Purpose |
|----------|---------|---------|
| `savedImagePath` | Main process memory | Last selected image path for file dialogs |
| `savedBatchUpscaylFolderPath` | Main process memory | Last selected folder path for batch operations |
| `savedCustomModelsPath` | Main process memory | Custom models folder location |
| `childProcesses` | Main process memory | Active upscaling processes for cancellation |
| `turnOffNotifications` | Main process memory | Notification preferences |

Sources: [electron/utils/config-variables.ts:1-126](), [electron/main-window.ts:53-70](), [electron/commands/select-file.ts:36-39](), [electron/commands/select-folder.ts:11-22]()

## Resource Management

Upscayl manages platform-specific resources, particularly the AI upscaling binaries and model files:

```mermaid
graph TB
    subgraph "Resources"
        Binaries["Platform-specific Binaries"]
        Models["AI Models"]
        Icons["Application Icons"]
    end
    
    subgraph "Package Structure"
        Resources["resources folder"]
        PlatformRes["resources/{os}/bin"]
        ModelsRes["resources/models"]
        IconsRes["resources/icons"]
    end
    
    Resources --> PlatformRes
    Resources --> ModelsRes
    Resources --> IconsRes
    
    PlatformRes --> Binaries
    ModelsRes --> Models
    IconsRes --> Icons
```

Sources: [package.json:82-104]()

## Build System

Upscayl supports multiple platforms with specialized build configurations for each:

| Platform | Build Targets | Special Handling |
|----------|---------------|------------------|
| Windows  | NSIS installer, ZIP | - |
| macOS    | DMG, ZIP, Universal binary | Notarization, hardened runtime |
| Linux    | AppImage, Flatpak, DEB, RPM | - |
| Mac App Store | MAS package | Special entitlements, in-process GPU |

Sources: [package.json:38-71](), [package.json:127-195](), [electron/index.ts:78-82]()

## Platform-specific Considerations

Upscayl includes platform-specific code paths to handle differences between operating systems:

```mermaid
flowchart TB
    subgraph "Platform Detection"
        getPlatform["getPlatform()"]
    end
    
    subgraph "Platform-specific Features"
        TitleBar["titleBarStyle setting"]
        AppStore["App Store Build"]
        SecurityScoped["Security-scoped Bookmarks"]
    end
    
    getPlatform -- "mac" --> TitleBar
    FeatureFlags["FEATURE_FLAGS.APP_STORE_BUILD"] -- "true" --> AppStore
    AppStore --> SecurityScoped
    AppStore -- "enables" --> InProcessGPU["in-process-gpu"]
```

Sources: [electron/main-window.ts:30](), [electron/index.ts:78-82](), [electron/commands/select-file.ts:36-39]()

## IPC Communication Pattern

The application uses a bidirectional IPC (Inter-Process Communication) pattern with two primary communication methods:

**Request-Response Pattern (invoke/handle):**
```mermaid
sequenceDiagram
    participant HomeComponent as "pages/index.tsx"
    participant WindowElectron as "window.electron"
    participant IPCMain as "ipcMain"
    participant SelectFileCmd as "select-file.ts"
    
    HomeComponent->>WindowElectron: invoke(ELECTRON_COMMANDS.SELECT_FILE)
    WindowElectron->>IPCMain: handle(SELECT_FILE)
    IPCMain->>SelectFileCmd: selectFile()
    SelectFileCmd->>SelectFileCmd: dialog.showOpenDialog()
    SelectFileCmd->>IPCMain: return filePath
    IPCMain->>WindowElectron: return result
    WindowElectron->>HomeComponent: resolve promise
```

**Event Broadcasting Pattern (on/send):**
```mermaid
sequenceDiagram
    participant ImageUpscaylCmd as "image-upscayl.ts"
    participant MainWindow as "mainWindow"
    participant HomeComponent as "pages/index.tsx"
    participant HandleErrors as "handleErrors()"
    
    ImageUpscaylCmd->>MainWindow: webContents.send(UPSCAYL_PROGRESS)
    MainWindow->>HomeComponent: Event: UPSCAYL_PROGRESS
    HomeComponent->>HomeComponent: setProgress(data)
    HomeComponent->>HandleErrors: handleErrors(data)
    HandleErrors->>HomeComponent: toast error or resetImagePaths()
```

**IPC Event Listeners in Renderer:**
The `Home` component sets up listeners for these events:
- `ELECTRON_COMMANDS.LOG` - Backend logging
- `ELECTRON_COMMANDS.SCALING_AND_CONVERTING` - Processing status
- `ELECTRON_COMMANDS.UPSCAYL_PROGRESS` - Single image progress
- `ELECTRON_COMMANDS.FOLDER_UPSCAYL_PROGRESS` - Batch progress
- `ELECTRON_COMMANDS.DOUBLE_UPSCAYL_PROGRESS` - Double upscaling progress
- `ELECTRON_COMMANDS.UPSCAYL_DONE` - Single image completion
- `ELECTRON_COMMANDS.FOLDER_UPSCAYL_DONE` - Batch completion
- `ELECTRON_COMMANDS.DOUBLE_UPSCAYL_DONE` - Double upscaling completion
- `ELECTRON_COMMANDS.CUSTOM_MODEL_FILES_LIST` - Custom models list update

Sources: [renderer/pages/index.tsx:52-64](), [renderer/pages/index.tsx:168-294](), [electron/index.ts:88-90](), [electron/commands/select-file.ts:8-84](), [electron/utils/logit.ts:5-15]()

## Error Handling

Upscayl implements a centralized error handling mechanism that categorizes different error types:

```mermaid
flowchart TD
    subgraph "Error Sources"
        MainProcessError["Main Process Errors"]
        UpscaylBinaryError["upscayl-bin Process Errors"]
        ValidationError["File Validation Errors"]
    end
    
    subgraph "Error Detection in handleErrors()"
        GPUError["data.includes('Invalid GPU')"]
        ReadWriteError["data.includes('write' || 'read')"]
        TileSizeError["data.includes('tile size')"]
        ExceptionError["data.includes('uncaughtException')"]
    end
    
    subgraph "Error Responses"
        GPUToast["GPU Error Toast + Copy Error + Open Docs"]
        ReadWriteToast["Read/Write Error Toast + Copy Error"]
        TileSizeToast["Tile Size Error Toast"]
        ExceptionToast["Exception Error Toast"]
        ResetPaths["resetImagePaths()"]
    end
    
    MainProcessError --> UpscaylBinaryError
    UpscaylBinaryError --> GPUError
    UpscaylBinaryError --> ReadWriteError
    UpscaylBinaryError --> TileSizeError
    UpscaylBinaryError --> ExceptionError
    
    GPUError --> GPUToast
    ReadWriteError --> ReadWriteToast
    TileSizeError --> TileSizeToast
    ExceptionError --> ExceptionToast
    
    GPUToast --> ResetPaths
    ReadWriteToast --> ResetPaths
    TileSizeToast --> ResetPaths
    ExceptionToast --> ResetPaths
```

**Error Handling Flow:**
1. Errors are detected in progress updates or explicit error events
2. The `handleErrors()` function categorizes errors by content matching
3. Appropriate toast notifications are shown with actionable buttons
4. Application state is reset via `resetImagePaths()`
5. Some errors include "Copy Error" and "Open Docs" actions

**Error Event Types:**
- `ELECTRON_COMMANDS.UPSCAYL_ERROR` - Explicit error events
- `ELECTRON_COMMANDS.UPSCAYL_WARNING` - Warning notifications
- Progress events containing error text (GPU, read/write, tile size, exceptions)

Sources: [renderer/pages/index.tsx:105-166](), [renderer/pages/index.tsx:179-191](), [renderer/pages/index.tsx:308-319]()

## Application Structure Overview

The following table summarizes the key directories and their purposes in the Upscayl codebase:

| Directory | Purpose |
|-----------|---------|
| `electron/` | Contains the main process code |
| `electron/commands/` | Command handlers for IPC messages |
| `electron/utils/` | Utility functions used by the main process |
| `renderer/` | Contains the renderer process code (React application) |
| `renderer/pages/` | React page components |
| `renderer/components/` | Reusable React components |
| `renderer/atoms/` | Jotai atoms for state management |
| `common/` | Shared code between main and renderer processes |
| `resources/` | Application resources including binaries and models |

Sources: [package.json:37](), [package.json:82-104](), [electron/index.ts:3-22]()

## Summary

Upscayl follows a clean separation of concerns with the Electron main process handling system-level operations and the React renderer process providing the user interface. Communication between these processes occurs through a well-defined IPC mechanism using a command pattern. The application is designed to be cross-platform, with specialized handling for platform-specific requirements, particularly for the Mac App Store build.

For more detailed information about specific subsystems, see [Main Process](#2.1), [Renderer Process](#2.2), and [State Management](#2.3).

---

# Page: Main Process

# Main Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/types/types.d.ts](common/types/types.d.ts)
- [electron/commands/batch-upscayl.ts](electron/commands/batch-upscayl.ts)
- [electron/commands/custom-models-select.ts](electron/commands/custom-models-select.ts)
- [electron/commands/double-upscayl.ts](electron/commands/double-upscayl.ts)
- [electron/commands/get-models-list.ts](electron/commands/get-models-list.ts)
- [electron/commands/image-upscayl.ts](electron/commands/image-upscayl.ts)
- [electron/commands/select-file.ts](electron/commands/select-file.ts)
- [electron/commands/select-folder.ts](electron/commands/select-folder.ts)
- [electron/commands/stop.ts](electron/commands/stop.ts)
- [electron/main-window.ts](electron/main-window.ts)
- [electron/utils/config-variables.ts](electron/utils/config-variables.ts)
- [electron/utils/get-arguments.ts](electron/utils/get-arguments.ts)
- [electron/utils/get-models.ts](electron/utils/get-models.ts)
- [electron/utils/logit.ts](electron/utils/logit.ts)

</details>



The Electron main process serves as the backend orchestrator for Upscayl's desktop application. It manages system resources, coordinates AI upscaling operations, and provides secure IPC communication with the renderer process. The main process architecture is built around command handlers that execute file operations, process management, and model selection.

## Overview

The main process implements a modular command-based architecture with the following core responsibilities:

| Component | Primary Files | Purpose |
|-----------|---------------|---------|
| Window Management | `electron/main-window.ts` | `createMainWindow()`, `getMainWindow()` functions |
| IPC Command Handlers | `electron/commands/*.ts` | File operations, upscaling commands, model management |
| Process Management | `electron/utils/spawn-upscayl.ts` | `spawnUpscayl()` function for AI binary execution |
| Configuration | `electron/utils/config-variables.ts` | State management and localStorage persistence |
| Utilities | `electron/utils/*.ts` | Logging, device specs, path handling |

### Main Process Code Architecture
```mermaid
flowchart TD
    subgraph "electron/index.ts"
        electronApp["app.on('ready')"]
        prepareNext["prepareNext('./renderer')"]
        createMainWindow["createMainWindow()"]
        registerIPC["ipcMain.handle()"]
    end
    
    subgraph "electron/main-window.ts"
        BrowserWindow["new BrowserWindow()"]
        getMainWindow["getMainWindow()"]
        fetchLocalStorage["fetchLocalStorage()"]
    end
    
    subgraph "electron/commands/"
        imageUpscayl["imageUpscayl()"]
        batchUpscayl["batchUpscayl()"]
        doubleUpscayl["doubleUpscayl()"]
        selectFile["selectFile()"]
        selectFolder["selectFolder()"]
        customModelsSelect["customModelsSelect()"]
        stop["stop()"]
    end
    
    subgraph "electron/utils/"
        spawnUpscayl["spawnUpscayl()"]
        configVariables["config-variables.ts"]
        logit["logit()"]
        getArguments["get-arguments.ts"]
    end
    
    electronApp --> prepareNext
    electronApp --> createMainWindow
    electronApp --> registerIPC
    createMainWindow --> BrowserWindow
    createMainWindow --> fetchLocalStorage
    registerIPC --> imageUpscayl
    registerIPC --> batchUpscayl
    registerIPC --> doubleUpscayl
    registerIPC --> selectFile
    registerIPC --> selectFolder
    registerIPC --> customModelsSelect
    registerIPC --> stop
    imageUpscayl --> spawnUpscayl
    batchUpscayl --> spawnUpscayl
    doubleUpscayl --> spawnUpscayl
    spawnUpscayl --> getArguments
    spawnUpscayl --> configVariables
```

Sources: [electron/main-window.ts:1-82](), [electron/commands/image-upscayl.ts:1-186](), [electron/commands/batch-upscayl.ts:1-159](), [electron/commands/double-upscayl.ts:1-230](), [electron/utils/spawn-upscayl.ts:1-26](), [electron/utils/config-variables.ts:1-126]()

## Initialization Process

Application startup begins in `electron/index.ts` with a sequence of initialization steps that prepare the main process, establish IPC communication, and create the application window.

### Startup Sequence
```mermaid
sequenceDiagram
    participant electronApp as "app.on('ready')"
    participant prepareNext as "prepareNext('./renderer')"
    participant createMainWindow as "createMainWindow()"
    participant fetchLocalStorage as "fetchLocalStorage()"
    participant ipcHandlers as "ipcMain.handle()"
    participant autoUpdater as "autoUpdater.checkForUpdates()"
    
    electronApp->>prepareNext: "Initialize Next.js renderer"
    electronApp->>createMainWindow: "new BrowserWindow()"
    createMainWindow->>fetchLocalStorage: "Load saved paths from localStorage"
    electronApp->>ipcHandlers: "Register command handlers"
    electronApp->>autoUpdater: "Check for app updates"
    
    Note over ipcHandlers: "ELECTRON_COMMANDS.SELECT_FILE"<br/>"ELECTRON_COMMANDS.UPSCAYL"<br/>"ELECTRON_COMMANDS.FOLDER_UPSCAYL"<br/>"ELECTRON_COMMANDS.DOUBLE_UPSCAYL"
```

The initialization process registers IPC handlers for all major commands defined in `common/electron-commands.ts`. Each handler corresponds to a specific operation module in `electron/commands/`.

### IPC Handler Registration
The main process registers handlers for the following command types:

| Command | Handler Function | Purpose |
|---------|------------------|---------|
| `SELECT_FILE` | `selectFile()` | Image file selection dialog |
| `SELECT_FOLDER` | `selectFolder()` | Batch processing folder selection |
| `UPSCAYL` | `imageUpscayl()` | Single image upscaling |
| `FOLDER_UPSCAYL` | `batchUpscayl()` | Batch folder upscaling |
| `DOUBLE_UPSCAYL` | `doubleUpscayl()` | Two-pass upscaling process |
| `STOP` | `stop()` | Process termination |
| `SELECT_CUSTOM_MODEL_FOLDER` | `customModelsSelect()` | Custom AI model selection |

Sources: [electron/main-window.ts:12-75](), [electron/commands/select-file.ts:8-84](), [electron/commands/batch-upscayl.ts:20-156](), [electron/commands/image-upscayl.ts:26-183]()

### Main Entry Point

The application's main entry point is in `electron/index.ts`, which performs the following steps:

1. Initialize logging
2. Prepare the Next.js renderer process
3. Register file protocols for handling file paths
4. Create the main application window
5. Register IPC handlers for communication with the renderer
6. Set up platform-specific configurations
7. Configure auto-updates (for non-App Store builds)

The initializing code snippet registers file protocols to handle file access:

```typescript
protocol.registerFileProtocol("file", (request, callback) => {
  const pathname = decodeURI(request.url.replace("file:///", ""));
  callback(pathname);
});
```

Sources: [electron/main-window.ts:33-41]()

## Window Management

The `electron/main-window.ts` module manages the primary application window through two main functions: `createMainWindow()` and `getMainWindow()`. The window configuration includes platform-specific adaptations and security settings.

### BrowserWindow Configuration
```mermaid
classDiagram
    class createMainWindow {
        +icon: "build/icon.png"
        +width: 1300
        +height: 940
        +minHeight: 500
        +minWidth: 600
        +backgroundColor: "#171717"
        +webPreferences: WebPreferences
        +titleBarStyle: Platform
    }
    
    class WebPreferences {
        +nodeIntegration: true
        +nodeIntegrationInWorker: true
        +webSecurity: false
        +preload: "preload.js"
    }
    
    class getMainWindow {
        +returns: BrowserWindow | undefined
        +purpose: "Access window from other modules"
    }
    
    createMainWindow --> WebPreferences : configures
    createMainWindow --> getMainWindow : creates instance for
```

The window management system includes:

1. **Window Creation**: `new BrowserWindow()` with specified dimensions [electron/main-window.ts:16-31]()
2. **Platform Adaptation**: `titleBarStyle: getPlatform() === "mac" ? "hiddenInset" : "default"` [electron/main-window.ts:30]()
3. **Security Configuration**: Preload script at `join(__dirname, "preload.js")` [electron/main-window.ts:28]()
4. **URL Loading**: Conditional loading for development vs production builds [electron/main-window.ts:33-41]()
5. **External Link Handling**: `webContents.setWindowOpenHandler()` for security [electron/main-window.ts:43-46]()
6. **LocalStorage Initialization**: `fetchLocalStorage()` call after window creation [electron/main-window.ts:53]()

### Window Lifecycle Management
The window follows a specific initialization sequence:

1. Create `BrowserWindow` instance with configuration
2. Load renderer URL (development or production)
3. Set up external link handler for security
4. Show window on `ready-to-show` event
5. Fetch configuration from localStorage
6. Initialize auto-updater (production only)
7. Send platform information to renderer

Sources: [electron/main-window.ts:12-75](), [electron/utils/get-device-specs.ts:1-20]()

## IPC Communication

The main process communicates with the renderer process through Inter-Process Communication (IPC) channels. Communication is facilitated through the preload script which exposes secure IPC methods to the renderer.

### IPC Communication Flow
```mermaid
flowchart LR
    subgraph "Main Process"
        ipcMain["ipcMain"]
        selectFile["selectFile()"]
        selectFolder["selectFolder()"]
        customModelsSelect["customModelsSelect()"]
        stop["stop()"]
    end
    
    subgraph "Preload Bridge"
        contextBridge["contextBridge"]
        electronAPI["window.electron"]
    end
    
    subgraph "Renderer Process"
        UI["React UI"]
        electronSend["electron.send()"]
        electronInvoke["electron.invoke()"]
    end
    
    UI --> electronSend
    UI --> electronInvoke
    electronSend --> contextBridge
    electronInvoke --> contextBridge
    contextBridge --> ipcMain
    ipcMain --> selectFile
    ipcMain --> selectFolder
    ipcMain --> customModelsSelect
    ipcMain --> stop
```

### Preload Script

The preload script in `electron/preload.ts` creates a secure bridge between the main and renderer processes:

```mermaid
classDiagram
    class PreloadAPI {
        +send(command, payload)
        +on(command, func)
        +invoke(command, payload)
        +platform
        +getSystemInfo()
        +getAppVersion()
    }
    
    class ContextBridge {
        +exposeInMainWorld()
    }
    
    class IPCRenderer {
        +send()
        +on()
        +invoke()
    }
    
    PreloadAPI --> ContextBridge : exposes via
    PreloadAPI --> IPCRenderer : wraps
```

The preload script exposes the following API to the renderer:

1. **send()**: One-way communication to main process
2. **on()**: Listen for events from main process  
3. **invoke()**: Two-way communication with return values
4. **Platform detection**: `getPlatform()` for OS-specific behavior
5. **System information**: Device specs and app version

The main process registers handlers for various commands that can be invoked by the renderer:

1. File/folder selection dialogs
2. Image upscaling operations
3. Model selection and management
4. Process control (start/stop)
5. System information retrieval

Sources: [electron/preload.ts:1-21]()

### IPC Command System

The main process implements a command-based architecture where each command is handled by a dedicated module in `electron/commands/`. Commands are defined in `common/electron-commands.ts` and registered via `ipcMain.handle()`.

### Core Command Handlers Architecture
```mermaid
flowchart TD
    subgraph "ELECTRON_COMMANDS"
        SELECT_FILE["SELECT_FILE"]
        SELECT_FOLDER["SELECT_FOLDER"] 
        UPSCAYL["UPSCAYL"]
        FOLDER_UPSCAYL["FOLDER_UPSCAYL"]
        DOUBLE_UPSCAYL["DOUBLE_UPSCAYL"]
        STOP["STOP"]
        SELECT_CUSTOM_MODEL_FOLDER["SELECT_CUSTOM_MODEL_FOLDER"]
        GET_MODELS_LIST["GET_MODELS_LIST"]
    end
    
    subgraph "electron/commands/"
        selectFile["selectFile(event, payload)"]
        selectFolder["selectFolder(event, message)"]
        imageUpscayl["imageUpscayl(event, payload)"]
        batchUpscayl["batchUpscayl(event, payload)"]
        doubleUpscayl["doubleUpscayl(event, payload)"]
        stop["stop(event, payload)"]
        customModelsSelect["customModelsSelect(event, message)"]
        getModelsList["getModelsList(event, payload)"]
    end
    
    SELECT_FILE --> selectFile
    SELECT_FOLDER --> selectFolder
    UPSCAYL --> imageUpscayl
    FOLDER_UPSCAYL --> batchUpscayl
    DOUBLE_UPSCAYL --> doubleUpscayl
    STOP --> stop
    SELECT_CUSTOM_MODEL_FOLDER --> customModelsSelect
    GET_MODELS_LIST --> getModelsList
```

### Command Handler Patterns

Each command handler follows a consistent pattern:

1. **Input Validation**: Extract and validate payload parameters
2. **Main Window Access**: Use `getMainWindow()` to access the renderer
3. **Operation Execution**: Perform file system or process operations
4. **Response Handling**: Send results via `mainWindow.webContents.send()`

Example from `imageUpscayl()`:
```typescript
const imageUpscayl = async (event, payload: ImageUpscaylPayload) => {
  const mainWindow = getMainWindow();
  if (!mainWindow) return;
  
  // Extract payload parameters
  const { imagePath, outputPath, model, scale, gpuId } = payload;
  
  // Execute upscaling operation
  const upscayl = spawnUpscayl(getSingleImageArguments({...}), logit);
  
  // Handle process events and send responses
  upscayl.process.on("close", () => {
    mainWindow.webContents.send(ELECTRON_COMMANDS.UPSCAYL_DONE, outFile);
  });
};
```

Sources: [electron/commands/image-upscayl.ts:26-183](), [electron/commands/batch-upscayl.ts:20-156](), [electron/commands/double-upscayl.ts:27-227](), [electron/commands/select-file.ts:8-84](), [electron/commands/stop.ts:5-14]()

## File System Operations

The main process provides secure file system access through Electron's dialog API and path management utilities. All file operations are handled through dedicated command modules that implement validation and platform-specific security features.

### File System Command Architecture
```mermaid
flowchart TD
    subgraph "dialog.showOpenDialog()"
        properties["properties: ['openFile'|'openDirectory']"]
        filters["filters: Image extensions"]
        defaultPath["defaultPath: savedPaths"]
        securityScopedBookmarks["securityScopedBookmarks: true"]
    end
    
    subgraph "electron/commands/"
        selectFile["selectFile()"]
        selectFolder["selectFolder()"]
        customModelsSelect["customModelsSelect()"]
    end
    
    subgraph "electron/utils/"
        configVariables["config-variables.ts"]
        getModels["getModels()"]
    end
    
    subgraph "Saved State"
        savedImagePath["savedImagePath"]
        savedBatchUpscaylFolderPath["savedBatchUpscaylFolderPath"]
        savedCustomModelsPath["savedCustomModelsPath"]
    end
    
    selectFile --> properties
    selectFile --> filters
    selectFile --> defaultPath
    selectFolder --> properties
    selectFolder --> defaultPath
    customModelsSelect --> properties
    customModelsSelect --> getModels
    
    defaultPath --> savedImagePath
    defaultPath --> savedBatchUpscaylFolderPath
    defaultPath --> savedCustomModelsPath
    
    configVariables --> savedImagePath
    configVariables --> savedBatchUpscaylFolderPath
    configVariables --> savedCustomModelsPath
```

### File Selection Implementation

The `selectFile()` function implements image file selection with validation:

1. **Dialog Configuration**: Uses `dialog.showOpenDialog()` with image file filters [electron/commands/select-file.ts:11-34]()
2. **File Validation**: Checks file extensions against allowed formats [electron/commands/select-file.ts:47-65]()
3. **Path Persistence**: Updates `savedImagePath` via `setSavedImagePath()` [electron/commands/select-file.ts:45]()
4. **Security Bookmarks**: Handles App Store sandboxing requirements [electron/commands/select-file.ts:36-39]()

### Folder Operations

The `selectFolder()` function manages directory selection for batch operations:

1. **Directory Selection**: `properties: ["openDirectory"]` configuration [electron/commands/select-folder.ts:28-32]()
2. **Bookmark Management**: Security scoped bookmarks for App Store builds [electron/commands/select-folder.ts:12-22]()
3. **Path Storage**: Updates `savedBatchUpscaylFolderPath` state [electron/commands/select-folder.ts:43]()

### Custom Model Management

The `customModelsSelect()` function handles AI model folder selection:

1. **Folder Validation**: Ensures selected folder is named "models" [electron/commands/custom-models-select.ts:42-55]()
2. **Model Discovery**: Uses `getModels()` to scan for `.param` and `.bin` files [electron/commands/custom-models-select.ts:57-61]()
3. **Model List Response**: Sends `CUSTOM_MODEL_FILES_LIST` to renderer [electron/commands/custom-models-select.ts:58-61]()

Sources: [electron/commands/select-file.ts:8-84](), [electron/commands/select-folder.ts:10-47](), [electron/commands/custom-models-select.ts:14-66](), [electron/utils/get-models.ts:7-73]()

## Configuration Management

The `electron/utils/config-variables.ts` module provides centralized state management for the main process. It maintains application state that persists across operations and provides synchronization with renderer localStorage.

### Configuration Variables Architecture
```mermaid
classDiagram
    class ConfigVariables {
        +savedImagePath: string | undefined
        +savedBatchUpscaylFolderPath: string | undefined
        +savedCustomModelsPath: string | undefined
        +stopped: boolean
        +childProcesses: Array
        +turnOffNotifications: boolean
        +setSavedImagePath(value)
        +setSavedBatchUpscaylFolderPath(value)
        +setSavedCustomModelsPath(value)
        +setStopped(value)
        +setChildProcesses(value)
        +setTurnOffNotifications(value)
        +fetchLocalStorage()
    }
    
    class ChildProcess {
        +process: ChildProcessWithoutNullStreams
        +kill(): boolean
    }
    
    ConfigVariables --> ChildProcess : manages array of
```

### State Variables

The configuration system manages the following state categories:

| Category | Variables | Purpose |
|----------|-----------|---------|
| File Paths | `savedImagePath`, `savedBatchUpscaylFolderPath`, `savedCustomModelsPath` | Dialog default paths |
| Process Control | `stopped`, `childProcesses[]` | Upscaling process management |
| User Preferences | `turnOffNotifications` | Application behavior settings |

### LocalStorage Synchronization

The `fetchLocalStorage()` function bridges main process state with renderer localStorage:

```typescript
// GET LAST IMAGE PATH FROM LOCAL STORAGE
mainWindow.webContents
  .executeJavaScript('localStorage.getItem("lastImagePath");', true)
  .then((lastImagePath: string | null) => {
    if (lastImagePath && lastImagePath.length > 0) {
      setSavedImagePath(lastImagePath);
    }
  });
```

### Process State Management

Child process tracking is implemented through the `childProcesses` array:

1. **Process Registration**: `setChildProcesses()` adds spawned processes [electron/utils/config-variables.ts:67-79]()
2. **Process Termination**: `stop()` command iterates and kills all processes [electron/commands/stop.ts:10-13]()
3. **State Flags**: `stopped` boolean controls process lifecycle [electron/utils/config-variables.ts:42-65]()

The configuration system provides logging for all state changes via the `logit()` utility, ensuring traceability of state modifications.

Sources: [electron/utils/config-variables.ts:10-125](), [electron/commands/stop.ts:5-14](), [electron/utils/logit.ts:5-13]()

## Platform-Specific Adaptations

The main process includes special handling for different platforms, particularly for macOS App Store compliance.

### Platform Detection and Adaptation
```mermaid
flowchart TD
    subgraph "Platform Detection"
        getPlatform["getPlatform()"]
        osplatform["os.platform()"]
        getArch["getArch()"]
    end
    
    subgraph "Feature Flags"
        FEATURE_FLAGS["FEATURE_FLAGS"]
        APP_STORE_BUILD["APP_STORE_BUILD"]
    end
    
    subgraph "Platform-Specific Behaviors"
        macOSHandling["macOS: titleBarStyle hiddenInset"]
        windowsHandling["Windows: titleBarStyle default"]
        linuxHandling["Linux: titleBarStyle default"]
        securityBookmarks["Security Scoped Bookmarks"]
        pathSeparators["Platform-specific path separators"]
    end
    
    getPlatform --> osplatform
    getPlatform --> macOSHandling
    getPlatform --> windowsHandling
    getPlatform --> linuxHandling
    APP_STORE_BUILD --> securityBookmarks
    getPlatform --> pathSeparators
```

Key platform adaptations include:

1. **macOS App Store Build**: Special configurations for sandboxing compliance
   - Security scoped bookmarks for file access using `app.startAccessingSecurityScopedResource()`
   - Bookmark storage in `electron-settings`

2. **Window Management**: Different title bar styles based on platform
   - `titleBarStyle: "hiddenInset"` for macOS
   - `titleBarStyle: "default"` for Windows and Linux

3. **File Path Handling**: Platform-specific path separators
   - Windows uses `\\` backslash
   - Unix-like systems use `/` forward slash

Sources: [electron/main-window.ts:30-31](), [electron/commands/select-file.ts:36-39](), [electron/utils/get-device-specs.ts:6-20](), [electron/utils/slash.ts:1-4]()

## Logging and Error Handling

The main process implements a unified logging system that captures logs from both main and renderer processes.

### Logging Architecture
```mermaid
flowchart LR
    subgraph "Main Process"
        electronLog["electron-log"]
        logitFunction["logit()"]
        getMainWindow["getMainWindow()"]
        webContentsSend["webContents.send()"]
    end
    
    subgraph "Renderer Process"
        UI["React UI"]
        ELECTRON_COMMANDS_LOG["ELECTRON_COMMANDS.LOG"]
    end
    
    logitFunction --> electronLog
    logitFunction --> getMainWindow
    getMainWindow --> webContentsSend
    webContentsSend -- "ELECTRON_COMMANDS.LOG" --> ELECTRON_COMMANDS_LOG
    ELECTRON_COMMANDS_LOG --> UI
```

The logging system:

1. Uses `electron-log` for persistent file logging
2. Forwards logs to the renderer process for display via `webContents.send()`
3. Provides structured error handling for user-friendly error messages
4. Centralizes logging through the `logit()` utility function

The `logit()` function serves as a centralized logging mechanism that:
- Writes to electron-log for file persistence
- Sends log messages to the renderer via IPC for real-time display
- Takes variable arguments for flexible message formatting

Sources: [electron/utils/logit.ts:5-13]()

## Upscaling Process Management

The main process orchestrates AI upscaling operations through three primary command handlers: `imageUpscayl()`, `batchUpscayl()`, and `doubleUpscayl()`. Each handler manages child process spawning, progress monitoring, and result delivery via the `spawnUpscayl()` utility.

### Upscaling Command Flow
```mermaid
sequenceDiagram
    participant Renderer as "Renderer Process"
    participant imageUpscayl as "imageUpscayl(event, payload)"
    participant getSingleImageArguments as "getSingleImageArguments()"
    participant spawnUpscayl as "spawnUpscayl(args, logit)"
    participant setChildProcesses as "setChildProcesses(upscayl)"
    participant upscaylBinary as "upscayl-bin process"
    
    Renderer->>imageUpscayl: "ELECTRON_COMMANDS.UPSCAYL"
    imageUpscayl->>getSingleImageArguments: "Build CLI arguments"
    getSingleImageArguments->>imageUpscayl: "Return args array"
    imageUpscayl->>spawnUpscayl: "spawn(execPath, args)"
    spawnUpscayl->>setChildProcesses: "Register process"
    spawnUpscayl->>upscaylBinary: "Start upscaling"
    
    loop Progress Updates
        upscaylBinary->>imageUpscayl: "stderr progress data"
        imageUpscayl->>Renderer: "UPSCAYL_PROGRESS"
    end
    
    upscaylBinary->>imageUpscayl: "Process complete"
    imageUpscayl->>Renderer: "UPSCAYL_DONE"
```

### Process Management Implementation

The upscaling system implements three distinct operation modes:

| Command Handler | File | Purpose | Key Functions |
|----------------|------|---------|---------------|
| `imageUpscayl()` | `electron/commands/image-upscayl.ts` | Single image processing | `getSingleImageArguments()`, `spawnUpscayl()` |
| `batchUpscayl()` | `electron/commands/batch-upscayl.ts` | Folder batch processing | `getBatchArguments()`, `spawnUpscayl()` |
| `doubleUpscayl()` | `electron/commands/double-upscayl.ts` | Two-pass upscaling | `getDoubleUpscaleArguments()`, dual process spawning |

### Argument Generation System
```mermaid
flowchart TD
    subgraph "electron/utils/get-arguments.ts"
        getSingleImageArguments["getSingleImageArguments()"]
        getBatchArguments["getBatchArguments()"]
        getDoubleUpscaleArguments["getDoubleUpscaleArguments()"]
        getDoubleUpscaleSecondPassArguments["getDoubleUpscaleSecondPassArguments()"]
    end
    
    subgraph "CLI Arguments"
        inputFlag["-i inputPath"]
        outputFlag["-o outputPath"]
        modelFlag["-m modelsPath"]
        nameFlag["-n modelName"]
        gpuFlag["-g gpuId"]
        scaleFlag["-s scale"]
        formatFlag["-f saveImageAs"]
        customWidthFlag["-w customWidth"]
        compressionFlag["-c compression"]
        tileSizeFlag["-t tileSize"]
        ttaModeFlag["-x ttaMode"]
    end
    
    getSingleImageArguments --> inputFlag
    getSingleImageArguments --> outputFlag
    getSingleImageArguments --> modelFlag
    getBatchArguments --> inputFlag
    getBatchArguments --> outputFlag
    getDoubleUpscaleArguments --> inputFlag
    getDoubleUpscaleArguments --> outputFlag
```

### Process Event Handling

Each upscaling command handler implements a consistent event handling pattern:

1. **Data Events**: `upscayl.process.stderr.on("data", onData)` for progress monitoring [electron/commands/image-upscayl.ts:128-143]()
2. **Error Events**: `upscayl.process.on("error", onError)` for failure handling [electron/commands/image-upscayl.ts:144-154]()
3. **Close Events**: `upscayl.process.on("close", onClose)` for completion processing [electron/commands/image-upscayl.ts:155-177]()

### Process Control and Termination

The `stop()` command provides centralized process termination:

```typescript
const stop = async (event, payload) => {
  setStopped(true);
  mainWindow && mainWindow.setProgressBar(-1);
  childProcesses.forEach((child) => {
    logit("🛑 Stopping Upscaling Process", child.process.pid);
    child.kill();
  });
};
```

This ensures all active upscaling processes are properly terminated when the user cancels operations.

Sources: [electron/commands/image-upscayl.ts:26-183](), [electron/commands/batch-upscayl.ts:20-156](), [electron/commands/double-upscayl.ts:27-227](), [electron/utils/get-arguments.ts:6-247](), [electron/commands/stop.ts:5-14]()

## Summary

The Main Process in Upscayl serves as the backbone of the application, managing system resources, handling file operations, and coordinating upscaling activities. It follows a command-based architecture for communication with the renderer process, with clear separation of concerns for maintainability and extensibility.

---

# Page: Renderer Process

# Renderer Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/index.ts](electron/index.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [renderer/components/sidebar/settings-tab/auto-update-toggle.tsx](renderer/components/sidebar/settings-tab/auto-update-toggle.tsx)
- [renderer/components/sidebar/settings-tab/enable-contributions-toggle.tsx](renderer/components/sidebar/settings-tab/enable-contributions-toggle.tsx)
- [renderer/pages/index.tsx](renderer/pages/index.tsx)

</details>



The renderer process is the frontend user interface layer of Upscayl, built as a Next.js React application with TypeScript. It runs in a separate process from the main Electron process and handles UI rendering, state management, and IPC communication. For information about the main process backend functionality, see [Main Process](#2.1).

## Overview

The renderer process is a Next.js application configured for static export that provides the complete user interface for Upscayl. It uses React components with Jotai state management and communicates with the main Electron process through IPC commands to execute upscaling operations.

**Next.js Configuration**

The renderer uses Next.js in static export mode with specific optimizations for Electron:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `output` | `"export"` | Static HTML/CSS/JS generation |
| `images.unoptimized` | `true` | Disable Next.js image optimization |
| `experimental.externalDir` | `true` | Allow imports from outside renderer directory |

Sources: [next.config.js:5-12]()

**Renderer Process Architecture**

```mermaid
graph TD
    subgraph RendererProcess["Renderer Process (Next.js)"]
        HomeComponent["Home Component (index.tsx)"]
        SidebarComponent["Sidebar Component"]
        MainContentComponent["MainContent Component"]
        StateAtoms["Jotai Atoms"]
        IPCBridge["window.electron IPC Bridge"]
    end
    
    subgraph MainProcess["Main Process"]
        ipcMainHandlers["ipcMain.handle() / ipcMain.on()"]
        ElectronCommands["ELECTRON_COMMANDS"]
    end
    
    User(("User")) --> HomeComponent
    HomeComponent --> SidebarComponent
    HomeComponent --> MainContentComponent
    HomeComponent --> StateAtoms
    HomeComponent --> IPCBridge
    IPCBridge <--> ipcMainHandlers
    ipcMainHandlers --> ElectronCommands
```

Sources: [renderer/pages/index.tsx:1-360](), [electron/index.ts:84-124]()

## Component Structure

The renderer follows a React component architecture with the `Home` component as the root. The application is structured as a single-page application with the main layout divided into `Sidebar` and `MainContent` sections.

**Component Hierarchy**

```mermaid
graph TD
    HomeComponent["Home Component (index.tsx)"]
    SidebarComp["Sidebar Component"]
    MainContentComp["MainContent Component"] 
    OnboardingDialogComp["OnboardingDialog Component"]
    UpscaylStepsComp["UpscaylSteps Component"]
    SelectModelDialogComp["SelectModelDialog Component"]
    ToastComponent["Toast Notifications"]
    
    HomeComponent --> SidebarComp
    HomeComponent --> MainContentComp
    HomeComponent --> OnboardingDialogComp
    SidebarComp --> UpscaylStepsComp
    UpscaylStepsComp --> SelectModelDialogComp
    HomeComponent --> ToastComponent
```

**Key Component Responsibilities**

| Component | File Location | Primary Functions |
|-----------|---------------|-------------------|
| `Home` | `renderer/pages/index.tsx` | Root state management, IPC event handling, layout |
| `Sidebar` | Imported at line 18 | Model selection, settings, upscaling controls |
| `MainContent` | Imported at line 19 | Image display, comparison view, drag-drop |
| `OnboardingDialog` | Imported at line 24 | First-time user guidance |
| `UpscaylSteps` | `renderer/components/sidebar/upscayl-tab/upscayl-steps.tsx` | Step-by-step upscaling workflow |

Sources: [renderer/pages/index.tsx:18-19](), [renderer/pages/index.tsx:327-355](), [renderer/components/sidebar/upscayl-tab/upscayl-steps.tsx:22-37]()

## State Management

The renderer uses Jotai for atomic state management, with each atom handling a specific piece of application state. State is managed through `useAtom`, `useAtomValue`, and `useSetAtom` hooks.

**Jotai Atom Architecture**

```mermaid
graph TD
    subgraph UserSettingsAtoms["User Settings Atoms"]
        batchModeAtom["batchModeAtom"]
        savedOutputPathAtom["savedOutputPathAtom"]
        progressAtom["progressAtom"]
        rememberOutputFolderAtom["rememberOutputFolderAtom"]
        userStatsAtom["userStatsAtom"]
        scaleAtom["scaleAtom"]
        customWidthAtom["customWidthAtom"]
        useCustomWidthAtom["useCustomWidthAtom"]
    end
    
    subgraph ModelAtoms["Model Management Atoms"]
        customModelIdsAtom["customModelIdsAtom"]
    end
    
    subgraph TranslationAtoms["Translation Atoms"]
        translationAtom["translationAtom"]
    end
    
    HomeComponent["Home Component"] --> batchModeAtom
    HomeComponent --> savedOutputPathAtom
    HomeComponent --> progressAtom
    HomeComponent --> userStatsAtom
    HomeComponent --> customModelIdsAtom
    HomeComponent --> translationAtom
    
    UpscaylStepsComponent["UpscaylSteps Component"] --> scaleAtom
    UpscaylStepsComponent --> customWidthAtom
    UpscaylStepsComponent --> useCustomWidthAtom
```

**State Usage Patterns**

| Hook Pattern | Example Usage | Purpose |
|--------------|---------------|---------|
| `useAtomValue` | `useAtomValue(translationAtom)` | Read-only access to atom state |
| `useSetAtom` | `useSetAtom(progressAtom)` | Write-only access to update state |
| `useAtom` | `useAtom(scaleAtom)` | Read and write access to atom |

Sources: [renderer/pages/index.tsx:4-12](), [renderer/pages/index.tsx:42-50](), [renderer/components/sidebar/upscayl-tab/upscayl-steps.tsx:50-55]()

## Component State and Props Flow

The Home component maintains the main application state and passes it down to child components (Sidebar and MainContent) as props. This creates a unidirectional data flow where state changes in the Home component propagate to the child components.

```mermaid
flowchart TD
    subgraph "Home Component State"
        homeState["Local State:
        - imagePath
        - upscaledImagePath
        - dimensions
        - batchFolderPath
        - progress"]
    end
    
    subgraph "Props Flow"
        sidebar["Sidebar Props:
        - imagePath
        - dimensions
        - batchFolderPath
        - handlers"]
        
        mainContent["MainContent Props:
        - imagePath
        - upscaledImagePath
        - batchFolderPath
        - handlers"]
    end
    
    homeState --> sidebar
    homeState --> mainContent
```

Sources: [renderer/pages/index.tsx:35-50](), [renderer/pages/index.tsx:325-345]()

## IPC Communication Pattern

The renderer communicates with the main process through `window.electron` bridge methods. The `Home` component establishes event listeners and invokes commands using the `ELECTRON_COMMANDS` constants.

**IPC Communication Flow**

```mermaid
sequenceDiagram
    participant HomeComp as "Home Component"
    participant WindowElectron as "window.electron"
    participant ipcMain as "ipcMain Handlers"
    participant Commands as "Command Functions"
    
    HomeComp->>WindowElectron: invoke(ELECTRON_COMMANDS.SELECT_FILE)
    WindowElectron->>ipcMain: ipcMain.handle(SELECT_FILE)
    ipcMain->>Commands: selectFile()
    Commands-->>ipcMain: Return file path
    ipcMain-->>WindowElectron: Return result
    WindowElectron-->>HomeComp: File path string
    
    Note over HomeComp,WindowElectron: Event Listeners Setup
    Commands->>ipcMain: Send progress event
    ipcMain->>WindowElectron: emit(UPSCAYL_PROGRESS)
    WindowElectron->>HomeComp: on(ELECTRON_COMMANDS.UPSCAYL_PROGRESS)
    HomeComp->>HomeComp: setProgress(data)
```

**IPC Command Invocation Examples**

| Action | IPC Call | Handler Location |
|--------|----------|------------------|
| Select File | `window.electron.invoke(ELECTRON_COMMANDS.SELECT_FILE)` | [electron/index.ts:90]() |
| Select Folder | `window.electron.invoke(ELECTRON_COMMANDS.SELECT_FOLDER)` | [electron/index.ts:88]() |
| Start Upscaling | `window.electron.on(ELECTRON_COMMANDS.UPSCAYL, ...)` | [electron/index.ts:99]() |
| Batch Processing | `window.electron.on(ELECTRON_COMMANDS.FOLDER_UPSCAYL, ...)` | [electron/index.ts:101]() |

Sources: [renderer/pages/index.tsx:54](), [renderer/pages/index.tsx:168-294](), [electron/index.ts:84-105]()

## Key Components

### Home Component

The Home component (`index.tsx`) serves as the main entry point for the renderer process. It:

1. Manages application state
2. Sets up IPC communication with the main process
3. Handles image selection and validation
4. Coordinates the upscaling process
5. Renders the main UI layout

Sources: [renderer/pages/index.tsx:27-352]()

### Sidebar Component

The Sidebar component handles:

1. Model selection
2. Scale settings
3. Processing options
4. Trigger upscaling actions

Sources: [renderer/pages/index.tsx:325-333]()

### MainContent Component

The MainContent component is responsible for:

1. Displaying selected and upscaled images
2. Image comparison interface
3. Drag-and-drop functionality
4. Image dimension display

Sources: [renderer/pages/index.tsx:334-345]()

## Event Handling

The `Home` component establishes event listeners in `useEffect` to handle IPC events from the main process. Each listener manages specific stages of the upscaling workflow and updates the UI accordingly.

**IPC Event Listeners**

| Event Command | Handler Location | State Updates |
|---------------|------------------|---------------|
| `ELECTRON_COMMANDS.LOG` | [renderer/pages/index.tsx:168-170]() | Console logging only |
| `ELECTRON_COMMANDS.SCALING_AND_CONVERTING` | [renderer/pages/index.tsx:172-177]() | `setProgress("PROCESSING")` |
| `ELECTRON_COMMANDS.UPSCAYL_WARNING` | [renderer/pages/index.tsx:179-184]() | Toast notification |
| `ELECTRON_COMMANDS.UPSCAYL_ERROR` | [renderer/pages/index.tsx:186-192]() | Toast + `resetImagePaths()` |
| `ELECTRON_COMMANDS.UPSCAYL_PROGRESS` | [renderer/pages/index.tsx:194-207]() | `setProgress(data)` + error handling |
| `ELECTRON_COMMANDS.FOLDER_UPSCAYL_PROGRESS` | [renderer/pages/index.tsx:209-221]() | Batch progress updates |
| `ELECTRON_COMMANDS.DOUBLE_UPSCAYL_PROGRESS` | [renderer/pages/index.tsx:223-235]() | Double upscaling progress |
| `ELECTRON_COMMANDS.UPSCAYL_DONE` | [renderer/pages/index.tsx:237-250]() | `setUpscaledImagePath()` + stats |
| `ELECTRON_COMMANDS.FOLDER_UPSCAYL_DONE` | [renderer/pages/index.tsx:252-267]() | `setUpscaledBatchFolderPath()` |
| `ELECTRON_COMMANDS.DOUBLE_UPSCAYL_DONE` | [renderer/pages/index.tsx:269-285]() | Final image path + reset counter |
| `ELECTRON_COMMANDS.CUSTOM_MODEL_FILES_LIST` | [renderer/pages/index.tsx:287-294]() | `setModelIds(data)` |

**Error Handling Pattern**

```mermaid
flowchart TD
    ErrorEvent["IPC Error Event"] --> handleErrors["handleErrors(data)"]
    
    handleErrors --> GPUCheck{{"data.includes('Invalid GPU')"}}
    handleErrors --> ReadWriteCheck{{"data.includes('write|read')"}}
    handleErrors --> TileSizeCheck{{"data.includes('tile size')"}}
    handleErrors --> ExceptionCheck{{"data.includes('uncaughtException')"}}
    
    GPUCheck -->|true| GPUToast["GPU Error Toast + resetImagePaths()"]
    ReadWriteCheck -->|true| FileToast["Read/Write Error Toast + resetImagePaths()"]
    TileSizeCheck -->|true| TileToast["Tile Size Error Toast + resetImagePaths()"]
    ExceptionCheck -->|true| ExceptionToast["Exception Error Toast + resetImagePaths()"]
```

Sources: [renderer/pages/index.tsx:104-295](), [renderer/pages/index.tsx:105-166]()

## Error Handling

The renderer process implements a comprehensive error handling system that:

1. Captures specific error types from the main process
2. Displays appropriate error messages using a toast notification system
3. Provides contextual information about the error
4. Offers actions like copying error details or opening documentation
5. Resets the application state when needed

```mermaid
flowchart TD
    Error["Error from Main Process"] --> Detection["Error Detection"]
    
    Detection --> GPU["GPU Error"]
    Detection --> FileSystem["Read/Write Error"]
    Detection --> TileSize["Tile Size Error"]
    Detection --> Exception["Uncaught Exception"]
    
    GPU --> Toast["Toast Notification with:
    - Error title
    - Error description
    - Copy error action
    - Open docs action"]
    FileSystem --> Toast
    TileSize --> Toast
    Exception --> Toast
    
    Toast --> Reset["Reset Application State"]
```

Sources: [renderer/pages/index.tsx:105-166]()

## Image Processing Workflow

The renderer process manages the image processing workflow through a series of state updates and IPC communications:

1. User selects an image or folder
2. Renderer validates the selection
3. User configures upscaling settings
4. User initiates upscaling
5. Renderer communicates with main process
6. Main process performs upscaling
7. Renderer receives progress updates
8. Renderer displays the upscaled result

Sources: [renderer/pages/index.tsx:52-101](), [renderer/pages/index.tsx:172-277]()

## Initialization and Setup

The renderer initialization follows a specific sequence coordinated between the main process and the renderer process.

**Main Process Setup**

1. **Next.js Preparation**: `prepareNext("./renderer")` configures Next.js for Electron
2. **Protocol Registration**: File and public protocols are registered for asset loading
3. **Main Window Creation**: `createMainWindow()` spawns the renderer process

**Renderer Process Initialization**

```mermaid
flowchart TD
    AppReady["app.on('ready')"] --> prepareNext["prepareNext('./renderer')"]
    prepareNext --> protocolReg["Protocol Registration"]
    protocolReg --> createWindow["createMainWindow()"]
    
    createWindow --> loadHome["Load Home Component"]
    loadHome --> initCustomModels["initCustomModels()"]
    loadHome --> setupListeners["Setup IPC Event Listeners"]
    loadHome --> setIsLoading["setIsLoading(false)"]
    
    subgraph ProtocolHandlers["Protocol Handlers"]
        fileProtocol["file:/// protocol"]
        publicProtocol["public:/// protocol"]
    end
    
    protocolReg --> fileProtocol
    protocolReg --> publicProtocol
```

**Home Component Initialization Sequence**

| Step | Code Location | Purpose |
|------|---------------|---------|
| Custom Models Init | [renderer/pages/index.tsx:33]() | Load available AI models |
| State Initialization | [renderer/pages/index.tsx:35-50]() | Set up local component state |
| IPC Listeners Setup | [renderer/pages/index.tsx:104-295]() | Register event handlers |
| Loading State Update | [renderer/pages/index.tsx:298-300]() | Hide loading spinner |
| System Info Logging | [renderer/pages/index.tsx:302-305]() | Log system information |

Sources: [electron/index.ts:28-50](), [renderer/pages/index.tsx:27-305]()

## Conclusion

The renderer process in Upscayl serves as the user-facing layer of the application, providing an interface for image upscaling while communicating with the main process to execute resource-intensive tasks. It utilizes React for UI rendering, Jotai for state management, and Electron's IPC system for communication with the main process.

---

# Page: Inter-Process Communication

# Inter-Process Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/types/types.d.ts](common/types/types.d.ts)
- [electron/commands/batch-upscayl.ts](electron/commands/batch-upscayl.ts)
- [electron/commands/double-upscayl.ts](electron/commands/double-upscayl.ts)
- [electron/commands/image-upscayl.ts](electron/commands/image-upscayl.ts)
- [electron/index.ts](electron/index.ts)
- [electron/utils/get-arguments.ts](electron/utils/get-arguments.ts)
- [renderer/pages/index.tsx](renderer/pages/index.tsx)

</details>



This document covers the Inter-Process Communication (IPC) system in Upscayl, detailing how the Electron main process and Next.js renderer process exchange commands, events, and data. The IPC layer serves as the bridge between the user interface and the core upscaling functionality.

For information about the main process architecture, see [Main Process](#2.1). For renderer process details, see [Renderer Process](#2.2).

## IPC Architecture Overview

Upscayl uses Electron's built-in IPC system to enable communication between the main process (Node.js backend) and renderer process (Next.js frontend). The communication follows a command-response pattern with asynchronous event handling for long-running operations.

```mermaid
graph TB
    subgraph "Renderer Process (Next.js)"
        UI["Home Component"]
        INVOKE["window.electron.invoke()"]
        LISTEN["window.electron.on()"]
        HANDLERS["Event Handlers"]
    end
    
    subgraph "IPC Bridge"
        COMMANDS["ELECTRON_COMMANDS"]
        PRELOAD["Preload Script"]
    end
    
    subgraph "Main Process (Node.js)"
        MAIN_HANDLERS["ipcMain Handlers"]
        CMD_MODULES["Command Modules"]
        SPAWN["spawnUpscayl()"]
        SEND["webContents.send()"]
    end
    
    subgraph "External Process"
        NCNN["upscayl-ncnn binary"]
    end
    
    UI --> INVOKE
    INVOKE --> PRELOAD
    PRELOAD --> MAIN_HANDLERS
    MAIN_HANDLERS --> CMD_MODULES
    
    CMD_MODULES --> SPAWN
    SPAWN --> NCNN
    
    CMD_MODULES --> SEND
    SEND --> PRELOAD
    PRELOAD --> LISTEN
    LISTEN --> HANDLERS
    HANDLERS --> UI
    
    COMMANDS -.-> INVOKE
    COMMANDS -.-> LISTEN
    COMMANDS -.-> MAIN_HANDLERS
    COMMANDS -.-> SEND
```

Sources: [electron/index.ts:84-124](), [renderer/pages/index.tsx:52-84](), [renderer/pages/index.tsx:104-302]()

## Command Registration System

The main process registers IPC handlers using both synchronous (`ipcMain.on`) and asynchronous (`ipcMain.handle`) patterns depending on the operation type.

### Synchronous Command Handlers

These handlers process fire-and-forget commands that don't require a return value:

| Command | Handler Function | Purpose |
|---------|------------------|---------|
| `STOP` | `stop` | Terminate running upscaling processes |
| `OPEN_FOLDER` | `openFolder` | Open file system folder |
| `GET_MODELS_LIST` | `getModelsList` | Retrieve available AI models |
| `UPSCAYL` | `imageUpscayl` | Start single image upscaling |
| `FOLDER_UPSCAYL` | `batchUpscayl` | Start batch folder upscaling |
| `DOUBLE_UPSCAYL` | `doubleUpscayl` | Start double-pass upscaling |
| `PASTE_IMAGE` | `pasteImage` | Handle clipboard image paste |

### Asynchronous Command Handlers

These handlers return values and use `ipcMain.handle`:

| Command | Handler Function | Return Type |
|---------|------------------|-------------|
| `SELECT_FOLDER` | `selectFolder` | Folder path string |
| `SELECT_FILE` | `selectFile` | File path string |
| `SELECT_CUSTOM_MODEL_FOLDER` | `customModelsSelect` | Custom model path |
| `get-gpu-info` | Inline handler | GPU information object |
| `get-app-version` | Inline handler | Version string |

Sources: [electron/index.ts:84-124]()

## Command Invocation Pattern

The renderer process uses a consistent pattern for invoking commands and handling responses:

```mermaid
sequenceDiagram
    participant UI as "React Component"
    participant Invoke as "window.electron.invoke()"
    participant Handler as "ipcMain Handler"
    participant Module as "Command Module"
    
    UI->>Invoke: SELECT_FILE command
    Invoke->>Handler: IPC message
    Handler->>Module: selectFile()
    Module-->>Handler: File path or null
    Handler-->>Invoke: Response
    Invoke-->>UI: Resolved promise
    
    Note over UI: Handle success/failure
    UI->>UI: setImagePath(path)
    UI->>UI: validateImagePath(path)
```

Sources: [renderer/pages/index.tsx:52-66]()

## Event-Based Progress Communication

Long-running operations like image upscaling use event-based communication to provide real-time progress updates:

```mermaid
graph LR
    subgraph "Main Process"
        CMD["imageUpscayl()"]
        SPAWN["spawnUpscayl()"]
        STDERR["stderr.on('data')"]
        SEND["webContents.send()"]
    end
    
    subgraph "Renderer Process"
        LISTEN["window.electron.on()"]
        PROGRESS["Progress Handler"]
        UI_UPDATE["setProgress()"]
    end
    
    CMD --> SPAWN
    SPAWN --> STDERR
    STDERR --> SEND
    SEND --> LISTEN
    LISTEN --> PROGRESS
    PROGRESS --> UI_UPDATE
    
    SEND -.->|"UPSCAYL_PROGRESS"| LISTEN
    SEND -.->|"UPSCAYL_DONE"| LISTEN
    SEND -.->|"UPSCAYL_ERROR"| LISTEN
```

### Progress Event Types

The renderer process listens to multiple event types for comprehensive feedback:

| Event | Purpose | Data Format |
|-------|---------|-------------|
| `UPSCAYL_PROGRESS` | Progress percentage | String (e.g., "45.67%") |
| `UPSCAYL_DONE` | Completion with output path | String (file path) |
| `UPSCAYL_ERROR` | Error information | String (error message) |
| `UPSCAYL_WARNING` | Non-fatal warnings | String (warning message) |
| `SCALING_AND_CONVERTING` | Processing status | Empty |
| `METADATA_ERROR` | Metadata copy failures | String (error details) |

Sources: [renderer/pages/index.tsx:168-301]()

## Single Image Upscaling Data Flow

This example demonstrates the complete IPC flow for single image upscaling:

```mermaid
sequenceDiagram
    participant User
    participant Home as "Home Component"
    participant IPC as "IPC Bridge"
    participant ImageCmd as "imageUpscayl"
    participant Spawn as "spawnUpscayl"
    participant Binary as "upscayl-ncnn"
    
    User->>Home: Click upscale button
    Home->>IPC: invoke UPSCAYL with payload
    IPC->>ImageCmd: imageUpscayl(event, payload)
    
    ImageCmd->>ImageCmd: Parse arguments
    ImageCmd->>Spawn: spawnUpscayl(arguments)
    Spawn->>Binary: Start subprocess
    
    loop Progress Updates
        Binary-->>Spawn: stderr data
        Spawn-->>ImageCmd: onData(progress)
        ImageCmd-->>IPC: send UPSCAYL_PROGRESS
        IPC-->>Home: Progress event
        Home->>Home: Update UI progress
    end
    
    Binary-->>Spawn: Process complete
    Spawn-->>ImageCmd: onClose()
    ImageCmd-->>IPC: send UPSCAYL_DONE
    IPC-->>Home: Done event
    Home->>Home: Display result
```

### Payload Structure

The `ImageUpscaylPayload` contains all parameters needed for upscaling:

```typescript
// From common/types/types.d.ts
export type ImageUpscaylPayload = {
  imagePath: string;
  outputPath: string;
  scale: string;
  model: string;
  gpuId: string;
  saveImageAs: ImageFormat;
  overwrite: boolean;
  compression: string;
  customWidth: string;
  useCustomWidth: boolean;
  tileSize: number;
  ttaMode: boolean;
  copyMetadata: boolean;
};
```

Sources: [common/types/types.d.ts:3-18](), [electron/commands/image-upscayl.ts:26-183]()

## Error Handling and Recovery

The IPC system includes comprehensive error handling with pattern matching for different error types:

```mermaid
graph TD
    ERROR["Error Data"] --> PARSE["handleErrors()"]
    
    PARSE --> GPU_CHECK{"Contains 'Invalid GPU'?"}
    PARSE --> RW_CHECK{"Contains 'write/read'?"}
    PARSE --> TILE_CHECK{"Contains 'tile size'?"}
    PARSE --> EXCEPTION_CHECK{"Contains 'uncaughtException'?"}
    
    GPU_CHECK -->|Yes| GPU_TOAST["GPU Error Toast"]
    RW_CHECK -->|Yes| RW_TOAST["Read/Write Error Toast"]
    TILE_CHECK -->|Yes| TILE_TOAST["Tile Size Error Toast"]
    EXCEPTION_CHECK -->|Yes| EXC_TOAST["Exception Error Toast"]
    
    GPU_TOAST --> RESET["resetImagePaths()"]
    RW_TOAST --> RESET
    TILE_TOAST --> RESET
    EXC_TOAST --> RESET
```

The error handling system in the renderer provides user-friendly error messages with actionable options like copying error details or opening documentation.

Sources: [renderer/pages/index.tsx:105-166]()

## Batch and Double Upscaling IPC Patterns

Both batch and double upscaling follow similar IPC patterns but with different event channels:

### Batch Upscaling Events
- `FOLDER_UPSCAYL_PROGRESS` - Progress updates for batch processing
- `FOLDER_UPSCAYL_DONE` - Completion with output folder path

### Double Upscaling Events  
- `DOUBLE_UPSCAYL_PROGRESS` - Progress for two-pass upscaling
- `DOUBLE_UPSCAYL_DONE` - Completion after both passes

Each command module (`batchUpscayl`, `doubleUpscayl`) implements the same event-driven pattern with process spawning and progress reporting.

Sources: [electron/commands/batch-upscayl.ts:20-156](), [electron/commands/double-upscayl.ts:27-227]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renderer/atoms/user-settings-atom.ts](renderer/atoms/user-settings-atom.ts)
- [renderer/components/sidebar/index.tsx](renderer/components/sidebar/index.tsx)
- [renderer/components/sidebar/settings-tab/index.tsx](renderer/components/sidebar/settings-tab/index.tsx)
- [renderer/locales/en.json](renderer/locales/en.json)
- [renderer/locales/es.json](renderer/locales/es.json)
- [renderer/locales/fr.json](renderer/locales/fr.json)
- [renderer/locales/ja.json](renderer/locales/ja.json)
- [renderer/locales/ru.json](renderer/locales/ru.json)
- [renderer/locales/vi.json](renderer/locales/vi.json)
- [renderer/locales/zh.json](renderer/locales/zh.json)

</details>



## Purpose and Scope

This document details the state management approach in Upscayl, focusing on how application state is organized, accessed, and updated throughout the application. The page primarily covers the use of Jotai atoms for global state management, along with local component state where appropriate.

## Overview of State Management

Upscayl uses two primary mechanisms for state management:

1. **Local Component State**: Using React's `useState` hook for component-specific state
2. **Global Application State**: Using Jotai atoms for state that needs to be accessed across multiple components

The application maintains state for various aspects including:
- Image processing (paths, dimensions, progress)
- User settings (batch mode, output paths, compression settings)
- Model selection and configuration
- Internationalization (locale and translations)

### State Management Architecture

#### State Management Architecture

```mermaid
graph TD
    AppState["Application State"] --> LocalState["Local Component State"]
    AppState --> GlobalState["Global Jotai Atoms"]
    
    LocalState --> imagePath["imagePath (useState)"]
    LocalState --> upscaledImagePath["upscaledImagePath (useState)"]
    LocalState --> dimensions["dimensions (useState)"]
    LocalState --> selectedTab["selectedTab (useState)"]
    LocalState --> isCopied["isCopied (useState)"]
    
    GlobalState --> UserSettings["User Settings"]
    GlobalState --> ProcessingControl["Processing Control"]
    GlobalState --> PathManagement["Path Management"]
    GlobalState --> UIState["UI State"]
    GlobalState --> AdvancedSettings["Advanced Settings"]
    GlobalState --> AppSettings["Application Settings"]
    
    UserSettings --> selectedModelIdAtom["selectedModelIdAtom"]
    UserSettings --> scaleAtom["scaleAtom"]
    UserSettings --> saveImageAsAtom["saveImageAsAtom"]
    UserSettings --> compressionAtom["compressionAtom"]
    UserSettings --> gpuIdAtom["gpuIdAtom"]
    
    ProcessingControl --> batchModeAtom["batchModeAtom"]
    ProcessingControl --> doubleUpscaylAtom["doubleUpscaylAtom"]
    ProcessingControl --> progressAtom["progressAtom"]
    ProcessingControl --> overwriteAtom["overwriteAtom"]
    ProcessingControl --> ttaModeAtom["ttaModeAtom"]
    
    PathManagement --> savedOutputPathAtom["savedOutputPathAtom"]
    PathManagement --> customModelsPathAtom["customModelsPathAtom"]
    PathManagement --> rememberOutputFolderAtom["rememberOutputFolderAtom"]
    
    UIState --> showSidebarAtom["showSidebarAtom"]
    UIState --> viewTypeAtom["viewTypeAtom"]
    UIState --> lensSizeAtom["lensSizeAtom"]
    
    AdvancedSettings --> customWidthAtom["customWidthAtom"]
    AdvancedSettings --> useCustomWidthAtom["useCustomWidthAtom"]
    AdvancedSettings --> tileSizeAtom["tileSizeAtom"]
    AdvancedSettings --> copyMetadataAtom["copyMetadataAtom"]
    
    AppSettings --> autoUpdateAtom["autoUpdateAtom"]
    AppSettings --> turnOffNotificationsAtom["turnOffNotificationsAtom"]
    AppSettings --> enableContributionAtom["enableContributionAtom"]
    AppSettings --> userStatsAtom["userStatsAtom"]
```

Sources: [renderer/pages/index.tsx:4-18](), [renderer/atoms/translations-atom.ts:69-87]()

## Jotai Atoms

Upscayl uses Jotai, a minimalistic state management library for React, to manage global application state. Jotai is based on the concept of atoms, which are small, independent pieces of state that can be used directly by components.

### Key Atoms

The primary atoms in Upscayl are organized into several categories based on their purpose:

#### User Settings Atoms

| Atom | Type | Purpose |
|------|------|---------|
| `selectedModelIdAtom` | `atomWithStorage<ModelId \| string>` | Currently selected AI model for upscaling |
| `scaleAtom` | `atomWithStorage<string>` | Image scaling factor (default: "4") |
| `saveImageAsAtom` | `atomWithStorage<ImageFormat>` | Output image format (PNG, JPG, WEBP) |
| `compressionAtom` | `atomWithStorage<number>` | Image compression level |
| `gpuIdAtom` | `atomWithStorage<string>` | GPU ID for processing |

#### Processing Control Atoms

| Atom | Type | Purpose |
|------|------|---------|
| `batchModeAtom` | `atom<boolean>` | Controls batch processing mode |
| `doubleUpscaylAtom` | `atomWithStorage<boolean>` | Enable double upscaling |
| `progressAtom` | `atom<string>` | Current upscaling progress status |
| `overwriteAtom` | `atomWithStorage<boolean>` | Overwrite existing output files |
| `ttaModeAtom` | `atomWithStorage<boolean>` | Test Time Augmentation mode |

#### Path and File Management Atoms

| Atom | Type | Purpose |
|------|------|---------|
| `savedOutputPathAtom` | `atomWithStorage<string \| null>` | Last used output directory path |
| `customModelsPathAtom` | `atomWithStorage<string \| null>` | Path to custom AI models folder |
| `rememberOutputFolderAtom` | `atomWithStorage<boolean>` | Remember output folder between sessions |

#### UI State Atoms

| Atom | Type | Purpose |
|------|------|---------|
| `showSidebarAtom` | `atomWithStorage<boolean>` | Sidebar visibility state |
| `viewTypeAtom` | `atomWithStorage<"slider" \| "lens">` | Image comparison view mode |
| `lensSizeAtom` | `atomWithStorage<number>` | Size of lens view (default: 100) |

#### Advanced Settings Atoms

| Atom | Type | Purpose |
|------|------|---------|
| `customWidthAtom` | `atomWithStorage<number>` | Custom output image width |
| `useCustomWidthAtom` | `atomWithStorage<boolean>` | Enable custom width instead of scale |
| `tileSizeAtom` | `atomWithStorage<number \| null>` | Custom tile size for processing |
| `copyMetadataAtom` | `atomWithStorage<boolean>` | Copy EXIF metadata to output |

#### Application Settings Atoms

| Atom | Type | Purpose |
|------|------|---------|
| `autoUpdateAtom` | `atomWithStorage<boolean>` | Automatic update checking |
| `turnOffNotificationsAtom` | `atomWithStorage<boolean>` | Disable system notifications |
| `enableContributionAtom` | `atomWithStorage<boolean>` | Enable anonymous usage tracking |
| `userStatsAtom` | `atomWithStorage<object>` | User statistics and usage tracking |

### Atom Definition Patterns

Atoms in Upscayl follow several common patterns based on their persistence and complexity requirements:

#### Persistent Storage Atoms

Most user settings use `atomWithStorage` for persistence across sessions:

```typescript
// Basic persistent atoms with default values
export const selectedModelIdAtom = atomWithStorage<ModelId | string>(
  "selectedModelId",
  "upscayl-standard-4x",
);

export const scaleAtom = atomWithStorage<string>("scale", "4");

export const saveImageAsAtom = atomWithStorage<ImageFormat>(
  "saveImageAs", 
  "png",
);

// Boolean toggles with defaults
export const doubleUpscaylAtom = atomWithStorage("doubleUpscayl", false);
export const overwriteAtom = atomWithStorage("overwrite", false);
export const ttaModeAtom = atomWithStorage("ttaMode", false);
```

#### Transient State Atoms

Some atoms use basic `atom` for temporary state that doesn't need persistence:

```typescript
// UI state that resets on app restart
export const batchModeAtom = atom<boolean>(false);
export const progressAtom = atom<string>("");
```

#### Complex Object Atoms

The `userStatsAtom` demonstrates storing complex objects:

```typescript
export const userStatsAtom = atomWithStorage("userStats", {
  totalUpscayls: 0,
  doubleUpscayls: 0,
  batchUpscayls: 0,
  imageUpscayls: 0,
  averageUpscaylTime: 0,
  lastUpscaylDuration: 0,
  lastUsedAt: 0,
});
```

#### Nullable Value Atoms

Some atoms handle optional values with proper typing:

```typescript
export const savedOutputPathAtom = atomWithStorage<string | null>(
  "savedOutputPath",
  null,
);

export const tileSizeAtom = atomWithStorage<number | null>("tileSize", null);
```

Sources: [renderer/atoms/user-settings-atom.ts:11-103]()

## Component Interaction with State

Components in Upscayl interact with atoms using hooks provided by Jotai:

- `useAtom`: For reading and writing to an atom
- `useAtomValue`: For read-only access to an atom
- `useSetAtom`: For write-only access to an atom

### Example Usage Patterns

#### Atom Usage in Sidebar Component

```mermaid
graph TD
    Sidebar["Sidebar Component"] --> ReadOnly["Read-Only Access (useAtomValue)"]
    Sidebar --> WriteOnly["Write-Only Access (useSetAtom)"]
    Sidebar --> ReadWrite["Read-Write Access (useAtom)"]
    
    ReadOnly --> overwrite["overwriteAtom"]
    ReadOnly --> outputPath["savedOutputPathAtom"]
    ReadOnly --> logData["logAtom"]
    ReadOnly --> noImageProcessing["noImageProcessingAtom"]
    ReadOnly --> customWidth["customWidthAtom"]
    ReadOnly --> useCustomWidth["useCustomWidthAtom"]
    ReadOnly --> tileSize["tileSizeAtom"]
    ReadOnly --> ttaMode["ttaModeAtom"]
    
    WriteOnly --> setProgress["progressAtom"]
    WriteOnly --> setDontShowCloudModal["dontShowCloudModalAtom"]
    WriteOnly --> setUserStats["userStatsAtom"]
    
    ReadWrite --> selectedModelId["selectedModelIdAtom"]
    ReadWrite --> doubleUpscayl["doubleUpscaylAtom"]
    ReadWrite --> gpuId["gpuIdAtom"]
    ReadWrite --> saveImageAs["saveImageAsAtom"]
    ReadWrite --> compression["compressionAtom"]
    ReadWrite --> batchMode["batchModeAtom"]
    ReadWrite --> scale["scaleAtom"]
    ReadWrite --> showSidebar["showSidebarAtom"]
    ReadWrite --> copyMetadata["copyMetadataAtom"]
```

The Sidebar component demonstrates comprehensive atom usage patterns:

**Read-only access** for state that the component only needs to observe:
```typescript
// Lines 82-97 in sidebar/index.tsx
const overwrite = useAtomValue(overwriteAtom);
const outputPath = useAtomValue(savedOutputPathAtom);
const noImageProcessing = useAtomValue(noImageProcessingAtom);
const customWidth = useAtomValue(customWidthAtom);
const ttaMode = useAtomValue(ttaModeAtom);
```

**Write-only access** for state that the component only needs to update:
```typescript
// Lines 85, 89, 95 in sidebar/index.tsx  
const setProgress = useSetAtom(progressAtom);
const setDontShowCloudModal = useSetAtom(dontShowCloudModalAtom);
const setUserStats = useSetAtom(userStatsAtom);
```

**Read-write access** for state that the component both reads and updates:
```typescript
// Lines 73-97 in sidebar/index.tsx
const [selectedModelId, setSelectedModelId] = useAtom(selectedModelIdAtom);
const [doubleUpscayl, setDoubleUpscayl] = useAtom(doubleUpscaylAtom);
const [compression, setCompression] = useAtom(compressionAtom);
const [batchMode, setBatchMode] = useAtom(batchModeAtom);
const [showSidebar, setShowSidebar] = useAtom(showSidebarAtom);
```

Sources: [renderer/components/sidebar/index.tsx:73-97]()

## Data Flow

The data flow in Upscayl follows a reactive pattern, where state changes trigger component re-renders:

```mermaid
sequenceDiagram
    participant User
    participant HomePage
    participant JotaiState as "Global Jotai State"
    participant LocalState as "Local Component State"
    participant Electron
    
    User->>HomePage: Interact with UI
    
    HomePage->>Electron: Invoke command (e.g., SELECT_FILE)
    Electron-->>HomePage: Return data
    
    HomePage->>LocalState: Update local state
    HomePage->>JotaiState: Update global state
    
    JotaiState-->>HomePage: Re-render with new state
    LocalState-->>HomePage: Re-render with new state
    
    HomePage-->>User: Updated UI
```

Sources: [renderer/pages/index.tsx:52-101](), [electron/index.ts:84-120]()

### Example: Image Upscaling Flow

When a user selects an image for upscaling:

1. The UI component invokes the Electron command to select a file
2. The Electron main process returns the file path
3. The component updates local state (`imagePath`) and possibly global state
4. When upscaling starts, progress updates are received from Electron
5. These updates are stored in the `progressAtom`
6. Components subscribed to `progressAtom` re-render with the new progress information

### Real-world Example: Upscaling Process State Flow

The upscaling process demonstrates comprehensive state management across multiple atoms:

#### Upscaling Handler State Usage

```mermaid
graph TD
    upscaylHandler["upscaylHandler()"] --> StateReads["Read Atom Values"]
    upscaylHandler --> StateWrites["Update Atom Values"] 
    
    StateReads --> imagePath["imagePath (local state)"]
    StateReads --> batchFolderPath["batchFolderPath (local state)"]
    StateReads --> outputPath["outputPath (savedOutputPathAtom)"]
    StateReads --> selectedModelId["selectedModelId (selectedModelIdAtom)"]
    StateReads --> gpuId["gpuId (gpuIdAtom)"]
    StateReads --> saveImageAs["saveImageAs (saveImageAsAtom)"]
    StateReads --> scale["scale (scaleAtom)"]
    StateReads --> doubleUpscayl["doubleUpscayl (doubleUpscaylAtom)"]
    StateReads --> batchMode["batchMode (batchModeAtom)"]
    StateReads --> compression["compression (compressionAtom)"]
    StateReads --> customWidth["customWidth (customWidthAtom)"]
    StateReads --> useCustomWidth["useCustomWidth (useCustomWidthAtom)"]
    StateReads --> tileSize["tileSize (tileSizeAtom)"]
    StateReads --> ttaMode["ttaMode (ttaModeAtom)"]
    StateReads --> copyMetadata["copyMetadata (copyMetadataAtom)"]
    
    StateWrites --> setProgress["setProgress (progressAtom)"]
    StateWrites --> setUserStats["setUserStats (userStatsAtom)"]
    StateWrites --> setUpscaledImagePath["setUpscaledImagePath (local)"]
    StateWrites --> setUpscaledBatchFolderPath["setUpscaledBatchFolderPath (local)"]
```

The `upscaylHandler` function in the Sidebar component demonstrates how multiple atoms coordinate during the upscaling process:

**State reading** for configuration (lines 99-177):
```typescript
// Read processing mode
if (doubleUpscayl) { /* Double upscaling logic */ }
else if (batchMode) { /* Batch processing logic */ } 
else { /* Single image logic */ }

// Read all configuration from atoms
model: selectedModelId,
gpuId: gpuId.length === 0 ? null : gpuId,
saveImageAs,
scale,
compression: compression.toString(),
customWidth: customWidth > 0 ? customWidth.toString() : null,
useCustomWidth,
tileSize,
ttaMode,
copyMetadata,
```

**State updating** for progress and statistics (lines 125-131, 154-159, 179-185):
```typescript
// Update user statistics
setUserStats((prev) => ({
  ...prev,
  totalUpscayls: prev.totalUpscayls + 1,
  lastUsedAt: new Date().getTime(),
  doubleUpscayls: prev.doubleUpscayls + 1,
  imageUpscayls: prev.imageUpscayls + 1,
}));

// Update progress status
setProgress(t("APP.PROGRESS.WAIT_TITLE"));
```

Sources: [renderer/components/sidebar/index.tsx:99-194]()

## Persistent State

Upscayl uses `atomWithStorage` from Jotai to persist certain state values between sessions. This stores the atom's value in localStorage or another storage mechanism.

```mermaid
graph TD
    localeAtom["localeAtom (language)"] -- "Stored in localStorage" --> BrowserStorage["Browser Storage"]
    localeAtom --> translationAtom["translationAtom"]
    TranslationFiles["Translation JSON Files"] --> translationAtom
    
    translationAtom -- "t('KEY')" --> Components["Application Components"]
    Components -- "setLocale()" --> localeAtom
```

For example, the `localeAtom` is defined using `atomWithStorage` to persist the user's language preference:

```typescript
export const localeAtom = atomWithStorage<Locales>("language", "en");
```

This ensures that the user's language preference is remembered across browser sessions, providing a consistent experience.

Sources: [renderer/atoms/translations-atom.ts:69]()

## Internationalization System

Upscayl implements internationalization through a comprehensive system of JSON translation files and Jotai-based state management for language selection.

### Translation File Structure

The application supports multiple languages with dedicated JSON files for each locale:

#### Available Locales

| Language | File | Importance Score |
|----------|------|------------------|
| Chinese | `zh.json` | 18.74 |
| English | `en.json` | 18.48 |
| Russian | `ru.json` | 16.06 |
| French | `fr.json` | 15.09 |
| Spanish | `es.json` | 14.22 |
| Japanese | `ja.json` | 13.25 |
| Vietnamese | `vi.json` | 6.54 |

#### Translation Key Structure

Each locale file follows a hierarchical structure for organizing translations:

```mermaid
graph TD
    TranslationFile["Translation JSON File"] --> TITLE["TITLE"]
    TranslationFile --> HEADER["HEADER"]
    TranslationFile --> SETTINGS["SETTINGS"]
    TranslationFile --> APP["APP"]
    TranslationFile --> ERRORS["ERRORS"]
    TranslationFile --> WARNING["WARNING"]
    TranslationFile --> UPSCAYL_CLOUD["UPSCAYL_CLOUD"]
    
    SETTINGS --> SettingsSubkeys["TITLE, CUSTOM_MODELS, GPU_ID_INPUT, etc."]
    APP --> AppSubkeys["BATCH_MODE, MODEL_SELECTION, PROGRESS, etc."]
    ERRORS --> ErrorSubkeys["GPU_ERROR, READ_WRITE_ERROR, etc."]
    
    SettingsSubkeys --> DeepNesting["CUSTOM_MODELS.TITLE, CUSTOM_MODELS.DESCRIPTION"]
```

### Language Switcher Implementation

The LanguageSwitcher component in the settings tab allows users to change the application language:

```mermaid
graph TD
    LanguageSwitcher["LanguageSwitcher Component"] --> localeAtom["localeAtom"]
    LanguageSwitcher --> translationAtom["translationAtom"]
    
    localeAtom --> setLocale["setLocale(newLanguage)"]
    translationAtom --> t["t(translationKey)"]
    
    setLocale --> LocalStorage["localStorage persistence"]
    LocalStorage --> AppRerender["Application re-renders with new language"]
```

The component uses both read and write access to language state:

```typescript
// Read current locale and get setter function
const [locale, setLocale] = useAtom(localeAtom);
// Get translation function
const t = useAtomValue(translationAtom);
```

### Translation Usage Patterns

Components throughout the application access translations using a consistent pattern:

```typescript
// In SettingsTab component (lines 63)
const t = useAtomValue(translationAtom);

// Usage in JSX
<p>{t("SETTINGS.SUPPORT.TITLE")}</p>
<button>{t("SETTINGS.SUPPORT.DOCS_BUTTON_TITLE")}</button>
```

The translation system supports parameter substitution for dynamic content:

```typescript
// From locale files - dynamic parameter example
"KEEP_CURRENT_FORMAT": "Keep {format}"
"SUGGEST_JPG_DESCRIPTION": "For better metadata compatibility across different systems, we recommend using JPG format. Would you like to change?"
```

Sources: [renderer/locales/en.json:1-314](), [renderer/locales/zh.json:1-314](), [renderer/locales/ru.json:1-314](), [renderer/locales/fr.json:1-314](), [renderer/locales/es.json:1-315](), [renderer/locales/ja.json:1-314](), [renderer/locales/vi.json:1-314](), [renderer/components/sidebar/settings-tab/index.tsx:63]()

## User Statistics and Analytics

Upscayl tracks comprehensive user statistics through the `userStatsAtom` to provide insights into usage patterns and application performance.

### Statistics Schema

The `userStatsAtom` stores the following metrics:

```typescript
export const userStatsAtom = atomWithStorage("userStats", {
  totalUpscayls: 0,        // Total number of upscaling operations
  doubleUpscayls: 0,       // Count of double upscaling operations  
  batchUpscayls: 0,        // Count of batch processing operations
  imageUpscayls: 0,        // Count of single image operations
  averageUpscaylTime: 0,   // Average processing time per operation
  lastUpscaylDuration: 0,  // Duration of the most recent operation
  lastUsedAt: 0,          // Timestamp of last application usage
});
```

### Statistics Updates During Processing

The Sidebar component updates statistics for different operation types:

#### Double Upscaling Statistics
```typescript
// Lines 125-131 in sidebar/index.tsx
setUserStats((prev) => ({
  ...prev,
  totalUpscayls: prev.totalUpscayls + 1,
  lastUsedAt: new Date().getTime(),
  doubleUpscayls: prev.doubleUpscayls + 1,
  imageUpscayls: prev.imageUpscayls + 1,
}));
```

#### Batch Processing Statistics  
```typescript
// Lines 154-159 in sidebar/index.tsx
setUserStats((prev) => ({
  ...prev,
  totalUpscayls: prev.totalUpscayls + 1,
  lastUsedAt: new Date().getTime(),
  batchUpscayls: prev.doubleUpscayls + 1, // Note: This appears to be a bug - should be prev.batchUpscayls + 1
}));
```

#### Single Image Statistics
```typescript  
// Lines 179-184 in sidebar/index.tsx
setUserStats((prev) => ({
  ...prev,
  totalUpscayls: prev.totalUpscayls + 1,
  lastUsedAt: new Date().getTime(),
  imageUpscayls: prev.imageUpscayls + 1,
}));
```

### Statistics Display

Statistics are exposed to users through the MoreOptionsDrawer component, which displays:

- Total Upscayls (`TOTAL_UPSCAYLS`)
- Total Batch Upscayls (`TOTAL_BATCH_UPSCAYLS`)  
- Total Image Upscayls (`TOTAL_IMAGE_UPSCAYLS`)
- Total Double Upscayls (`TOTAL_DOUBLE_UPSCAYLS`)
- Average Upscayl Time (`AVERAGE_UPSCAYL_TIME`)
- Last Upscayl Duration (`LAST_UPSCAYL_DURATION`)
- Last Used At (`LAST_USED_AT`)

Sources: [renderer/atoms/user-settings-atom.ts:89-97](), [renderer/components/sidebar/index.tsx:125-131](), [renderer/components/sidebar/index.tsx:154-159](), [renderer/components/sidebar/index.tsx:179-184]()

## Conclusion

The state management approach in Upscayl combines local component state with global Jotai atoms to create a flexible and maintainable system. This approach allows for:

- Component-specific state when appropriate
- Shared state across components when needed
- Persistent state for user preferences
- Derived state for complex transformations like translations

This system enables the complex UI interactions required for image upscaling while maintaining code readability and performance.

---

# Page: Core Functionality

# Core Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [README.md](README.md)
- [common/types/types.d.ts](common/types/types.d.ts)
- [electron/commands/batch-upscayl.ts](electron/commands/batch-upscayl.ts)
- [electron/commands/double-upscayl.ts](electron/commands/double-upscayl.ts)
- [electron/commands/image-upscayl.ts](electron/commands/image-upscayl.ts)
- [electron/utils/get-arguments.ts](electron/utils/get-arguments.ts)
- [electron/utils/show-notification.ts](electron/utils/show-notification.ts)
- [upscayl.mp4](upscayl.mp4)

</details>



This document covers the main image upscaling capabilities that Upscayl provides to users, including the three primary upscaling modes, the underlying processing architecture, and how these features integrate with the application's technical components. 

For detailed information about the user interface components that expose these features, see [User Interface](#4). For platform-specific implementation details, see [Platform Support](#5).

## Overview

Upscayl provides three primary upscaling modes, each designed for different use cases:

| Mode | Purpose | Implementation |
|------|---------|----------------|
| **Single Image** | Upscale individual images with full control | `imageUpscayl` command |
| **Batch Processing** | Upscale entire folders of images | `batchUpscayl` command |
| **Double Upscaling** | Two-pass upscaling for maximum quality | `doubleUpscayl` command |

All modes utilize the same underlying `upscayl-ncnn` binary but with different argument configurations and processing workflows.

## Upscaling Modes Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        SingleBtn["Single Image Button"]
        BatchBtn["Batch Folder Button"]
        DoubleBtn["Double Upscale Button"]
    end
    
    subgraph "IPC Command Layer"
        SingleCmd["ELECTRON_COMMANDS.UPSCAYL"]
        BatchCmd["ELECTRON_COMMANDS.FOLDER_UPSCAYL"]
        DoubleCmd["ELECTRON_COMMANDS.DOUBLE_UPSCAYL"]
    end
    
    subgraph "Command Handlers"
        ImageUpscayl["imageUpscayl()"]
        BatchUpscayl["batchUpscayl()"]
        DoubleUpscayl["doubleUpscayl()"]
    end
    
    subgraph "Argument Builders"
        GetSingleArgs["getSingleImageArguments()"]
        GetBatchArgs["getBatchArguments()"]
        GetDoubleArgs["getDoubleUpscaleArguments()"]
        GetSecondPass["getDoubleUpscaleSecondPassArguments()"]
    end
    
    subgraph "Process Management"
        SpawnUpscayl["spawnUpscayl()"]
        UpscaylBin["upscayl-ncnn binary"]
    end
    
    SingleBtn --> SingleCmd
    BatchBtn --> BatchCmd
    DoubleBtn --> DoubleCmd
    
    SingleCmd --> ImageUpscayl
    BatchCmd --> BatchUpscayl
    DoubleCmd --> DoubleUpscayl
    
    ImageUpscayl --> GetSingleArgs
    BatchUpscayl --> GetBatchArgs
    DoubleUpscayl --> GetDoubleArgs
    DoubleUpscayl --> GetSecondPass
    
    GetSingleArgs --> SpawnUpscayl
    GetBatchArgs --> SpawnUpscayl
    GetDoubleArgs --> SpawnUpscayl
    GetSecondPass --> SpawnUpscayl
    
    SpawnUpscayl --> UpscaylBin
```

Sources: [electron/commands/image-upscayl.ts:26](), [electron/commands/batch-upscayl.ts:20](), [electron/commands/double-upscayl.ts:27](), [electron/utils/get-arguments.ts:6-247]()

## Core Processing Pipeline

All upscaling operations follow a common processing pipeline with mode-specific variations:

```mermaid
sequenceDiagram
    participant UI as "React UI"
    participant Main as "Electron Main"
    participant Args as "get-arguments.ts"
    participant Spawn as "spawn-upscayl.ts"
    participant Binary as "upscayl-ncnn"
    participant FS as "File System"
    
    UI->>Main: "UPSCAYL command with payload"
    Main->>Main: "Validate payload parameters"
    Main->>Args: "Build CLI arguments"
    Args-->>Main: "Argument array"
    Main->>Spawn: "spawnUpscayl(arguments)"
    Spawn->>Binary: "Execute with arguments"
    
    loop "Processing Loop"
        Binary-->>Main: "Progress data via stderr"
        Main-->>UI: "UPSCAYL_PROGRESS event"
        UI->>UI: "Update progress bar"
    end
    
    Binary-->>Main: "Process completion"
    Main->>FS: "Verify output file"
    Main->>Main: "Optional metadata copy"
    Main-->>UI: "UPSCAYL_DONE event"
    UI->>UI: "Display result"
```

Sources: [electron/commands/image-upscayl.ts:103-182](), [electron/utils/spawn-upscayl.ts](), [common/types/types.d.ts:3-53]()

## Payload Type System

Each upscaling mode uses a specific payload type that defines the required parameters:

```mermaid
classDiagram
    class ImageUpscaylPayload {
        +string imagePath
        +string outputPath
        +string scale
        +string model
        +string gpuId
        +ImageFormat saveImageAs
        +boolean overwrite
        +string compression
        +string customWidth
        +boolean useCustomWidth
        +number tileSize
        +boolean ttaMode
        +boolean copyMetadata
    }
    
    class BatchUpscaylPayload {
        +string batchFolderPath
        +string outputPath
        +string model
        +string gpuId
        +ImageFormat saveImageAs
        +string scale
        +string compression
        +string customWidth
        +boolean useCustomWidth
        +number tileSize
        +boolean ttaMode
        +boolean copyMetadata
    }
    
    class DoubleUpscaylPayload {
        +string imagePath
        +string outputPath
        +string scale
        +string model
        +string gpuId
        +ImageFormat saveImageAs
        +string compression
        +string customWidth
        +boolean useCustomWidth
        +number tileSize
        +boolean ttaMode
        +boolean copyMetadata
    }
    
    ImageUpscaylPayload --> imageUpscayl
    BatchUpscaylPayload --> batchUpscayl
    DoubleUpscaylPayload --> doubleUpscayl
```

Sources: [common/types/types.d.ts:3-53]()

## Common Processing Features

### Argument Construction
All modes use consistent argument building patterns through the `get-arguments.ts` module, which constructs CLI arguments for the `upscayl-ncnn` binary:

- **Model Selection**: `-m` for models path, `-n` for model name
- **Input/Output**: `-i` for input, `-o` for output
- **Scaling**: `-s` for scale factor, `-w` for custom width
- **Hardware**: `-g` for GPU ID selection
- **Format**: `-f` for output format, `-c` for compression
- **Advanced**: `-t` for tile size, `-x` for TTA mode

Sources: [electron/utils/get-arguments.ts:6-69]()

### Progress Monitoring
Each command handler implements consistent progress monitoring through stderr parsing:

- **Data Events**: Parse progress percentages and status messages
- **Error Detection**: Identify "Error" or "failed" keywords in output
- **Progress Bar**: Update Electron's progress bar via `mainWindow.setProgressBar()`
- **IPC Communication**: Send progress updates to renderer via specific event channels

Sources: [electron/commands/image-upscayl.ts:128-143](), [electron/commands/batch-upscayl.ts:74-91]()

### Error Handling
All processing modes implement standardized error handling:

- **Process Termination**: Kill child processes on error detection
- **User Notification**: Send error messages via IPC to renderer
- **System Notifications**: Show desktop notifications via `showNotification()`
- **Cleanup**: Reset progress bars and process states

Sources: [electron/commands/image-upscayl.ts:144-154](), [electron/utils/show-notification.ts:5-31]()

### File Management
Common file operations across all modes include:

- **Path Validation**: Check file existence before processing
- **Output Directory Creation**: Ensure output paths exist
- **Filename Generation**: Construct output names with model and scale suffixes
- **Metadata Preservation**: Optional EXIF data copying via `copyMetadata()`

Sources: [electron/commands/image-upscayl.ts:51-77](), [electron/commands/batch-upscayl.ts:37-44]()

This core functionality provides the foundation for all image upscaling operations in Upscayl, with each mode building upon these common patterns while implementing mode-specific logic for single images, batch processing, or multi-pass upscaling.

---

# Page: Image Upscaling Process

# Image Upscaling Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [README.md](README.md)
- [common/types/types.d.ts](common/types/types.d.ts)
- [electron/commands/batch-upscayl.ts](electron/commands/batch-upscayl.ts)
- [electron/commands/double-upscayl.ts](electron/commands/double-upscayl.ts)
- [electron/commands/image-upscayl.ts](electron/commands/image-upscayl.ts)
- [electron/utils/get-arguments.ts](electron/utils/get-arguments.ts)
- [electron/utils/show-notification.ts](electron/utils/show-notification.ts)
- [upscayl.mp4](upscayl.mp4)

</details>



This document covers the core image upscaling functionality in Upscayl, detailing how images are processed from user input through AI enhancement to final output. This includes the three main upscaling modes (single, batch, and double upscaling), the underlying binary execution process, and progress monitoring.

For information about AI model management and selection, see [AI Models](#3.2). For details about the platform-specific upscayl-ncnn binaries that perform the actual processing, see [Platform-Specific Binaries](#3.3).

## Overview

Upscayl's image upscaling process operates through a command-and-control architecture where the Electron main process orchestrates external `upscayl-ncnn` binary execution. The process involves payload construction, argument generation, process spawning, progress monitoring, and post-processing steps.

### High-Level Upscaling Workflow

```mermaid
sequenceDiagram
    participant R as "Renderer Process"
    participant M as "Main Process"
    participant C as "Command Handler"
    participant S as "spawn-upscayl"
    participant B as "upscayl-ncnn Binary"
    participant FS as "File System"
    
    R->>M: "IPC Command with Payload"
    M->>C: "Route to Command Handler"
    C->>C: "Extract and validate payload"
    C->>C: "Construct output filename"
    C->>C: "Check if output exists"
    
    alt "Output already exists and overwrite=false"
        C->>R: "UPSCAYL_DONE with existing file"
    else "Need to process"
        C->>S: "getSingleImageArguments()"
        S->>B: "spawn upscayl-ncnn process"
        
        loop "Progress Updates"
            B-->>C: "stderr progress data"
            C-->>R: "UPSCAYL_PROGRESS event"
        end
        
        B-->>C: "Process completion"
        C->>C: "copyMetadata() if enabled"
        C->>FS: "Write metadata to output"
        C->>R: "UPSCAYL_DONE event"
        C->>C: "showNotification()"
    end
```

**Sources:** [electron/commands/image-upscayl.ts:26-183](), [electron/commands/batch-upscayl.ts:20-156](), [electron/commands/double-upscayl.ts:27-229]()

## Upscaling Modes

Upscayl supports three distinct upscaling modes, each handled by dedicated command handlers in the main process.

### Single Image Upscaling

The `imageUpscayl` function handles individual image processing through the `ImageUpscaylPayload` type.

| Parameter | Type | Purpose |
|-----------|------|---------|
| `imagePath` | string | Path to source image |
| `outputPath` | string | Directory for output |
| `scale` | string | Upscaling factor |
| `model` | string | AI model identifier |
| `gpuId` | string | GPU device selection |
| `saveImageAs` | ImageFormat | Output format (png, jpg, webp) |
| `overwrite` | boolean | Replace existing files |
| `compression` | string | Compression level |
| `customWidth` | string | Custom width override |
| `useCustomWidth` | boolean | Enable custom width mode |
| `tileSize` | number | Processing tile size |
| `ttaMode` | boolean | Test-time augmentation |
| `copyMetadata` | boolean | Preserve EXIF data |

The process constructs output filenames using the pattern:
```
{fileName}_upscayl_{scale}x_{model}.{saveImageAs}
```

**Sources:** [electron/commands/image-upscayl.ts:26-59](), [common/types/types.d.ts:3-18]()

### Batch Upscaling

The `batchUpscayl` function processes entire directories using the `BatchUpscaylPayload` type. It creates a dedicated output subdirectory with the naming pattern:
```
upscayl_{saveImageAs}_{model}_{scale}x
```

The batch processor iterates through all supported image files in the input directory and processes them sequentially through a single `upscayl-ncnn` invocation.

**Sources:** [electron/commands/batch-upscayl.ts:20-44](), [common/types/types.d.ts:39-53]()

### Double Upscaling

The `doubleUpscayl` function performs two-pass upscaling using the `DoubleUpscaylPayload` type. This mode runs the upscaling process twice on the same image to achieve higher quality results.

```mermaid
flowchart TD
    A["doubleUpscayl() called"] --> B["First Pass: getDoubleUpscaleArguments()"]
    B --> C["spawnUpscayl() - Pass 1"]
    C --> D["Monitor stderr for progress"]
    D --> E{"First pass complete?"}
    E -->|"Success"| F["Second Pass: getDoubleUpscaleSecondPassArguments()"]
    E -->|"Error"| G["onError() handler"]
    F --> H["spawnUpscayl() - Pass 2"]
    H --> I["Monitor stderr for progress"]
    I --> J{"Second pass complete?"}
    J -->|"Success"| K["copyMetadata() if enabled"]
    J -->|"Error"| L["onError2() handler"]
    K --> M["Send DOUBLE_UPSCAYL_DONE"]
    G --> N["Send UPSCAYL_ERROR"]
    L --> N
```

**Sources:** [electron/commands/double-upscayl.ts:61-227](), [common/types/types.d.ts:20-37]()

## Command Argument Construction

The `get-arguments.ts` module constructs command-line arguments for the `upscayl-ncnn` binary. Each upscaling mode uses a specific argument builder function.

### Argument Builder Functions

| Function | Purpose | Key Arguments |
|----------|---------|---------------|
| `getSingleImageArguments` | Single image processing | `-i`, `-o`, `-s`, `-m`, `-n`, `-g`, `-f` |
| `getBatchArguments` | Batch directory processing | Input/output directories instead of files |
| `getDoubleUpscaleArguments` | First pass of double upscaling | Standard single image args |
| `getDoubleUpscaleSecondPassArguments` | Second pass using first pass output | Input and output both point to same file |

### Common CLI Arguments

```mermaid
graph LR
    subgraph "Required Arguments"
        A["-i input"]
        B["-o output"] 
        C["-m models_path"]
        D["-n model_name"]
        E["-f format"]
    end
    
    subgraph "Optional Arguments"
        F["-s scale"]
        G["-g gpu_id"]
        H["-w custom_width"]
        I["-c compression"]
        J["-t tile_size"]
        K["-x tta_mode"]
    end
    
    A --> CLI["upscayl-ncnn CLI"]
    B --> CLI
    C --> CLI
    D --> CLI
    E --> CLI
    F --> CLI
    G --> CLI
    H --> CLI
    I --> CLI
    J --> CLI
    K --> CLI
```

The argument construction logic includes conditional scaling: if the model's native scale matches the requested scale and no custom width is specified, the `-s` scale argument is omitted.

**Sources:** [electron/utils/get-arguments.ts:6-247]()

## Process Spawning and Monitoring

The `spawnUpscayl` function from the spawn utility creates and manages the `upscayl-ncnn` child process. Each command handler sets up three critical event listeners.

### Event Handler Architecture

```mermaid
graph TD
    A["spawnUpscayl()"] --> B["ChildProcess"]
    B --> C["stderr.on('data', onData)"]
    B --> D["on('error', onError)"]
    B --> E["on('close', onClose)"]
    
    C --> F["Parse progress percentage"]
    C --> G["Send UPSCAYL_PROGRESS to renderer"]
    C --> H["Check for error keywords"]
    H -->|"Error detected"| I["Kill process and call onError"]
    
    D --> J["Set failed flag"]
    D --> K["Send UPSCAYL_ERROR to renderer"]
    D --> L["Kill child process"]
    
    E --> M{"Process successful?"}
    M -->|"Yes"| N["copyMetadata() if enabled"]
    M -->|"No"| O["Clean up resources"]
    N --> P["Send completion event"]
    N --> Q["showNotification()"]
```

### Progress Monitoring

Progress data flows through `stderr` from the `upscayl-ncnn` binary. The handlers parse percentage values and relay them to the renderer via IPC events:

- Single upscaling: `ELECTRON_COMMANDS.UPSCAYL_PROGRESS`
- Batch upscaling: `ELECTRON_COMMANDS.FOLDER_UPSCAYL_PROGRESS`  
- Double upscaling: `ELECTRON_COMMANDS.DOUBLE_UPSCAYL_PROGRESS`

**Sources:** [electron/commands/image-upscayl.ts:128-143](), [electron/commands/batch-upscayl.ts:74-91](), [electron/commands/double-upscayl.ts:108-125]()

## Error Handling and Edge Cases

### File System Validation

The upscaling process includes several validation steps:

1. **Output file existence check**: If the target file exists and `overwrite` is false, the process returns the existing file immediately
2. **Filename length validation**: Windows systems have a 255-character path limit that triggers warnings or errors
3. **Model path resolution**: Default models use `modelsPath`, while custom models use `savedCustomModelsPath`

### Process Failure Detection

Error detection occurs through stderr monitoring. The handlers search for specific keywords ("Error", "failed") in the output stream and immediately terminate the process if detected.

```mermaid
flowchart TD
    A["stderr data received"] --> B["Convert to string"]
    B --> C{"Contains 'Error' or 'failed'?"}
    C -->|"Yes"| D["Set failed flag"]
    C -->|"No"| E["Parse as progress data"]
    D --> F["Kill upscayl process"]
    F --> G["Send UPSCAYL_ERROR event"]
    E --> H["Update progress bar"]
    H --> I["Send progress event to renderer"]
```

**Sources:** [electron/commands/image-upscayl.ts:136-142](), [electron/commands/batch-upscayl.ts:82-87](), [electron/commands/double-upscayl.ts:118-121]()

## Post-Processing Operations

### Metadata Copying

When `copyMetadata` is enabled in the payload, the process uses the `copyMetadata` utility to transfer EXIF data from the source image to the upscaled output. This occurs after successful completion but before sending the completion event.

For batch operations, metadata copying iterates through all output files and attempts to match them with corresponding input files by filename.

### Completion Notifications

The `showNotification` function displays system notifications upon successful completion. It automatically selects appropriate icon paths based on the installation method (Flatpak, AppImage, DEB, RPM, Windows, macOS).

**Sources:** [electron/commands/image-upscayl.ts:161-176](), [electron/commands/batch-upscayl.ts:113-136](), [electron/utils/show-notification.ts:5-31]()

---

# Page: AI Models

# AI Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/feature-flags.ts](common/feature-flags.ts)
- [common/models-list.ts](common/models-list.ts)
- [electron/commands/auto-update.ts](electron/commands/auto-update.ts)
- [electron/preload.ts](electron/preload.ts)
- [electron/utils/get-device-specs.ts](electron/utils/get-device-specs.ts)
- [electron/utils/get-resource-paths.ts](electron/utils/get-resource-paths.ts)
- [electron/utils/slash.ts](electron/utils/slash.ts)
- [electron/utils/spawn-upscayl.ts](electron/utils/spawn-upscayl.ts)
- [mas.json](mas.json)
- [renderer/components/main-content/onboarding-dialog.tsx](renderer/components/main-content/onboarding-dialog.tsx)
- [renderer/components/sidebar/upscayl-tab/select-model-dialog.tsx](renderer/components/sidebar/upscayl-tab/select-model-dialog.tsx)
- [renderer/pages/_app.tsx](renderer/pages/_app.tsx)
- [resources/models/high-fidelity-4x.bin](resources/models/high-fidelity-4x.bin)
- [resources/models/high-fidelity-4x.param](resources/models/high-fidelity-4x.param)

</details>



This document covers the AI upscaling models available in Upscayl, including built-in Real-ESRGAN variants, the model management system, custom model support, and the user interface for model selection. For information about the actual image upscaling process that uses these models, see [Image Upscaling Process](#3.1). For details about the platform-specific binaries that execute these models, see [Platform-Specific Binaries](#3.3).

## Built-in AI Models

Upscayl includes seven built-in AI models, all variants of Real-ESRGAN optimized for different use cases. These models are defined in the central model registry and provide 4x upscaling capabilities.

### Model Registry

The available models are centrally managed through a TypeScript registry that maps model identifiers to their configuration:

| Model ID | Purpose | Description |
|----------|---------|-------------|
| `upscayl-standard-4x` | General purpose | Default balanced model for most images |
| `upscayl-lite-4x` | Lightweight | Faster processing with reduced quality |
| `high-fidelity-4x` | High quality | Best quality output for detailed images |
| `remacri-4x` | Foolhardy model | Community-created variant |
| `ultramix-balanced-4x` | Balanced processing | Optimized for mixed content |
| `ultrasharp-4x` | Sharp details | Kim2091 model for enhanced sharpness |
| `digital-art-4x` | Digital artwork | Specialized for digital art and graphics |

```mermaid
graph TB
    subgraph "Model Registry"
        MODELS_LIST["MODELS object<br/>common/models-list.ts"]
        MODEL_ID["ModelId type"]
    end
    
    subgraph "Built-in Models"
        STANDARD["upscayl-standard-4x"]
        LITE["upscayl-lite-4x"]
        HIFI["high-fidelity-4x"]
        REMACRI["remacri-4x"]
        ULTRAMIX["ultramix-balanced-4x"]
        ULTRASHARP["ultrasharp-4x"]
        DIGITAL["digital-art-4x"]
    end
    
    subgraph "Model Files"
        PARAM_FILES["*.param files<br/>resources/models/"]
        BIN_FILES["*.bin files<br/>resources/models/"]
    end
    
    MODELS_LIST --> STANDARD
    MODELS_LIST --> LITE
    MODELS_LIST --> HIFI
    MODELS_LIST --> REMACRI
    MODELS_LIST --> ULTRAMIX
    MODELS_LIST --> ULTRASHARP
    MODELS_LIST --> DIGITAL
    
    MODEL_ID --> MODELS_LIST
    
    STANDARD --> PARAM_FILES
    HIFI --> PARAM_FILES
    PARAM_FILES --> BIN_FILES
```

Sources: [common/models-list.ts:1-26]()

## Model Management System

The model management system handles model storage, path resolution, and integration with the application's resource distribution system.

### Resource Path Management

Model files are stored in platform-specific locations that change between development and production builds:

```mermaid
graph LR
    subgraph "Development"
        DEV_PATH["appRootDir/resources/models"]
    end
    
    subgraph "Production"
        PROD_PATH["dirname(appRootDir)/models"]
    end
    
    subgraph "Path Resolution"
        GET_PATHS["get-resource-paths.ts"]
        MODELS_PATH["modelsPath variable"]
    end
    
    subgraph "Build System"
        MAS_CONFIG["mas.json extraFiles"]
        BUILD_COPY["resources/models → resources/models"]
    end
    
    GET_PATHS --> MODELS_PATH
    MODELS_PATH --> DEV_PATH
    MODELS_PATH --> PROD_PATH
    
    BUILD_COPY --> PROD_PATH
    MAS_CONFIG --> BUILD_COPY
```

Sources: [electron/utils/get-resource-paths.ts:20-24](), [mas.json:14-19]()

### Model File Structure

Each AI model consists of two files in NCNN format - a parameter file (`.param`) and a binary weights file (`.bin`). The parameter files define the neural network architecture using a text-based format.

Sources: [resources/models/high-fidelity-4x.param:1-1000]()

## Model Selection Interface

The user interface for model selection provides visual comparison capabilities and supports both built-in and custom models through a sophisticated dialog system.

### Selection Dialog Component

The model selection is handled by a dedicated React component that integrates with the application's state management:

```mermaid
graph TB
    subgraph "UI Components"
        SELECT_DIALOG["SelectModelDialog<br/>select-model-dialog.tsx"]
        DIALOG_TRIGGER["DialogTrigger button"]
        SCROLL_AREA["ScrollArea with models"]
    end
    
    subgraph "State Management"
        SELECTED_ATOM["selectedModelIdAtom"]
        CUSTOM_ATOM["customModelIdsAtom"]
    end
    
    subgraph "Model Display"
        MODEL_CARDS["Model comparison cards"]
        BEFORE_IMG["before.webp images"]
        AFTER_IMG["after.webp images"]
        ZOOM_MODAL["Full-screen zoom modal"]
    end
    
    subgraph "Translations"
        USE_TRANSLATION["useTranslation hook"]
        MODEL_NAMES["Translated model names"]
        MODEL_DESC["Translated descriptions"]
    end
    
    SELECT_DIALOG --> DIALOG_TRIGGER
    SELECT_DIALOG --> SCROLL_AREA
    SCROLL_AREA --> MODEL_CARDS
    
    MODEL_CARDS --> BEFORE_IMG
    MODEL_CARDS --> AFTER_IMG
    MODEL_CARDS --> ZOOM_MODAL
    
    SELECTED_ATOM --> SELECT_DIALOG
    CUSTOM_ATOM --> SELECT_DIALOG
    
    USE_TRANSLATION --> MODEL_NAMES
    USE_TRANSLATION --> MODEL_DESC
    MODEL_NAMES --> MODEL_CARDS
    MODEL_DESC --> MODEL_CARDS
```

Sources: [renderer/components/sidebar/upscayl-tab/select-model-dialog.tsx:21-182]()

### Visual Model Comparison

Each model is presented with before/after comparison images to help users understand the visual differences:

```mermaid
graph LR
    subgraph "Comparison Images"
        BEFORE["before.webp<br/>Original image"]
        AFTER["after.webp<br/>Upscaled result"]
    end
    
    subgraph "Image Sources"
        PUBLIC_PROTOCOL["public:/// protocol"]
        COMPARISON_PATH["model-comparison/{model.id}/"]
    end
    
    subgraph "User Interactions"
        ZOOM_BUTTON["Maximize2 icon button"]
        FULLSCREEN["Full-screen modal"]
        SELECT_BUTTON["Model selection"]
    end
    
    PUBLIC_PROTOCOL --> COMPARISON_PATH
    COMPARISON_PATH --> BEFORE
    COMPARISON_PATH --> AFTER
    
    ZOOM_BUTTON --> FULLSCREEN
    SELECT_BUTTON --> FULLSCREEN
    
    BEFORE --> ZOOM_BUTTON
    AFTER --> ZOOM_BUTTON
```

Sources: [renderer/components/sidebar/upscayl-tab/select-model-dialog.tsx:82-91](), [renderer/components/sidebar/upscayl-tab/select-model-dialog.tsx:149-166]()

## Custom Model Support

The system supports user-imported custom models alongside the built-in models, managed through a separate atom in the state management system.

### Custom Model Integration

Custom models are stored separately from built-in models and integrated into the selection interface:

```mermaid
graph TB
    subgraph "Custom Models"
        CUSTOM_IDS["customModelIdsAtom"]
        CUSTOM_LIST["User-imported model list"]
    end
    
    subgraph "Selection Interface"
        BUILT_IN_SECTION["Built-in models section"]
        CUSTOM_SECTION["Custom models section"]
        SEPARATOR["Section separator"]
    end
    
    subgraph "Model Handling"
        HANDLE_SELECT["handleModelSelect function"]
        SET_SELECTED["setSelectedModelId"]
        POSTHOG["Analytics tracking"]
    end
    
    CUSTOM_IDS --> CUSTOM_LIST
    CUSTOM_LIST --> CUSTOM_SECTION
    
    BUILT_IN_SECTION --> SEPARATOR
    SEPARATOR --> CUSTOM_SECTION
    
    CUSTOM_SECTION --> HANDLE_SELECT
    BUILT_IN_SECTION --> HANDLE_SELECT
    HANDLE_SELECT --> SET_SELECTED
    HANDLE_SELECT --> POSTHOG
```

Sources: [renderer/components/sidebar/upscayl-tab/select-model-dialog.tsx:25](), [renderer/components/sidebar/upscayl-tab/select-model-dialog.tsx:116-131]()

## Integration with Processing Pipeline

The selected AI model integrates with the image processing pipeline through the state management system and command argument generation.

### Model to Processing Flow

```mermaid
sequenceDiagram
    participant UI as "SelectModelDialog"
    participant State as "selectedModelIdAtom"
    participant Args as "get-arguments.ts"
    participant Spawn as "spawn-upscayl.ts"
    participant CLI as "upscayl-bin"
    
    UI->>State: "User selects model"
    State->>Args: "Model ID for command generation"
    Args->>Spawn: "CLI arguments with model"
    Spawn->>CLI: "Execute with model parameter"
    CLI-->>UI: "Processing complete"
```

The model selection directly influences the command line arguments passed to the `upscayl-bin` executable, determining which neural network weights are loaded for the upscaling operation.

Sources: [renderer/components/sidebar/upscayl-tab/select-model-dialog.tsx:29-38]()

---

# Page: Platform-Specific Binaries

# Platform-Specific Binaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [README.md](README.md)
- [electron/utils/show-notification.ts](electron/utils/show-notification.ts)
- [resources/linux/bin/upscayl-bin](resources/linux/bin/upscayl-bin)
- [resources/mac/bin/upscayl-bin](resources/mac/bin/upscayl-bin)
- [resources/win/bin/upscayl-bin.exe](resources/win/bin/upscayl-bin.exe)
- [resources/win/bin/vcomp140.dll](resources/win/bin/vcomp140.dll)
- [resources/win/bin/vcomp140d.dll](resources/win/bin/vcomp140d.dll)
- [update_upscayl_ncnn_binaries.sh](update_upscayl_ncnn_binaries.sh)
- [upscayl.mp4](upscayl.mp4)

</details>



## Purpose and Overview

This page documents the platform-specific binary executables that perform the core image upscaling operations in Upscayl. These native executables contain the neural network processing engine that handles the computationally intensive task of applying AI models to upscale images. Each binary is compiled specifically for Windows, macOS, or Linux to ensure optimal performance across different operating systems.

For information about the AI models used with these binaries, see [AI Models](#3.2).

## Binary Locations and Structure

The platform-specific binaries are organized in dedicated directories within the resources folder:

| Platform | Binary Location | Additional Files |
|----------|----------------|------------------|
| Linux    | `resources/linux/bin/upscayl-bin` | None |
| macOS    | `resources/mac/bin/upscayl-bin` | None |
| Windows  | `resources/win/bin/upscayl-bin.exe` | `vcomp140.dll` (Visual C++ runtime dependency) |

Sources: [update_upscayl_ncnn_binaries.sh:26-33]()

## Integration Architecture

The diagram below illustrates how the platform-specific binaries integrate with the Electron application:

```mermaid
graph TD
    subgraph "Main Electron Process"
        ImageUpscayl["imageUpscayl()"]
        BatchUpscayl["batchUpscayl()"]
        DoubleUpscayl["doubleUpscayl()"]
        ArgumentGenerator["get-arguments.ts utilities"]
        SpawnUpscayl["spawnUpscayl()"]
    end
    
    subgraph "React UI (Renderer Process)"
        UI["React Components"]
        StateManagement["Jotai Atoms (ttaModeAtom, etc)"]
        UI <--> StateManagement
    end
    
    subgraph "Platform-Specific Resources"
        Binary["upscayl-bin / upscayl-bin.exe"]
        Models["AI Model Files"]
        Binary -->|"Uses"| Models
    end
    
    UI -->|"ELECTRON_COMMANDS.UPSCAYL"| ImageUpscayl
    UI -->|"ELECTRON_COMMANDS.FOLDER_UPSCAYL"| BatchUpscayl
    UI -->|"ELECTRON_COMMANDS.DOUBLE_UPSCAYL"| DoubleUpscayl
    
    ImageUpscayl -->|"Get arguments"| ArgumentGenerator
    BatchUpscayl -->|"Get arguments"| ArgumentGenerator
    DoubleUpscayl -->|"Get arguments"| ArgumentGenerator
    
    ArgumentGenerator -->|"Return CLI args"| SpawnUpscayl
    
    SpawnUpscayl -->|"Execute"| Binary
    
    Binary -->|"Progress stderr"| ImageUpscayl
    Binary -->|"Progress stderr"| BatchUpscayl
    Binary -->|"Progress stderr"| DoubleUpscayl
    
    ImageUpscayl -->|"UPSCAYL_PROGRESS"| UI
    BatchUpscayl -->|"FOLDER_UPSCAYL_PROGRESS"| UI
    DoubleUpscayl -->|"DOUBLE_UPSCAYL_PROGRESS"| UI
    
    ImageUpscayl -->|"UPSCAYL_DONE"| UI
    BatchUpscayl -->|"FOLDER_UPSCAYL_DONE"| UI
    DoubleUpscayl -->|"DOUBLE_UPSCAYL_DONE"| UI
```

Sources: [electron/commands/image-upscayl.ts:94-111](), [electron/commands/batch-upscayl.ts:48-65](), [electron/commands/double-upscayl.ts:60-78]()

## Upscaling Process Flow

The following sequence diagram shows the detailed process flow when upscaling an image using the platform-specific binary:

```mermaid
sequenceDiagram
    participant UI as "React UI"
    participant Main as "Electron Main Process"
    participant Args as "ArgumentGenerator"
    participant Binary as "Platform Binary"
    participant FS as "File System"
    
    UI->>Main: Send upscaling command with payload
    Note over Main: imageUpscayl, batchUpscayl or doubleUpscayl
    
    Main->>Main: Extract settings from payload
    Note over Main: model, scale, gpuId, compression, etc.
    
    Main->>Args: Request appropriate arguments
    Note over Args: getSingleImageArguments(), getBatchArguments(), etc.
    
    Args->>Main: Return formatted CLI arguments array
    
    Main->>Binary: spawnUpscayl(arguments)
    activate Binary
    
    Binary->>Binary: Process image with AI model
    
    loop Progress Updates
        Binary-->>Main: Stream progress via stderr
        Main-->>UI: Forward progress updates
        UI-->>UI: Update progress bar
    end
    
    alt Error Occurs
        Binary-->>Main: Error in stderr
        Main-->>UI: UPSCAYL_ERROR
        Main->>Binary: Kill process
    else Success
        Binary->>FS: Save upscaled image
        Binary-->>Main: Process close event
        Main-->>UI: UPSCAYL_DONE with output path
        Main-->>UI: Show notification
    end
    
    deactivate Binary
```

Sources: [electron/commands/image-upscayl.ts:119-159](), [electron/commands/batch-upscayl.ts:72-126](), [electron/commands/double-upscayl.ts:141-207]()

## Binary Command Arguments

The platform-specific binaries accept various command-line arguments to control the upscaling process. These arguments are generated by utility functions in the codebase:

| Argument | Description | Example Usage |
|----------|-------------|---------------|
| `-i`     | Input image or directory path | `-i /path/to/image.jpg` |
| `-o`     | Output image or directory path | `-o /path/to/output.png` |
| `-s`     | Scale factor (when different from model default) | `-s 4` |
| `-m`     | Path to AI models directory | `-m /path/to/models` |
| `-n`     | Model name | `-n realesrgan-x4plus` |
| `-g`     | GPU ID (for multi-GPU systems) | `-g 0` |
| `-f`     | Output format (png, jpg, etc.) | `-f png` |
| `-w`     | Custom width (alternative to scale) | `-w 1920` |
| `-c`     | Compression level | `-c 95` |
| `-t`     | Tile size (for memory management) | `-t 512` |
| `-x`     | Enable TTA mode (flag with no value) | `-x` |

The argument generation logic includes conditional checks to only include relevant options:
- Scale argument is only included if different from the model's default scale
- GPU ID is only included if specified
- Custom width is only included if the user chooses this mode over scale
- TTA mode flag is only included if enabled

Sources: [electron/utils/get-arguments.ts:6-69](), [electron/utils/get-arguments.ts:71-122](), [electron/utils/get-arguments.ts:124-183](), [electron/utils/get-arguments.ts:185-247]()

## Upscaling Modes

The platform-specific binaries support three distinct upscaling modes, each with its own implementation and use case:

### 1. Single Image Upscaling

Managed by `imageUpscayl` in `electron/commands/image-upscayl.ts`:
- Upscales one image at a time
- Checks if the output file already exists before processing
- Constructs output filename based on input, model, and scale settings
- Streams progress updates to the UI
- Handles path encoding/decoding for special characters

Key implementation details:
- Calculates output file path with format: `[filename]_upscayl_[scale]x_[model].[format]`
- Sets the main window progress bar based on binary output
- Shows a notification upon successful completion

Sources: [electron/commands/image-upscayl.ts:24-161]()

### 2. Batch Upscaling

Managed by `batchUpscayl` in `electron/commands/batch-upscayl.ts`:
- Processes all images in a specified folder
- Creates a dedicated output folder with naming format: `upscayl_[format]_[model]_[scale]x`
- Continues processing even if some images fail
- Provides continuous progress feedback for the batch process

Key implementation details:
- Creates output directory if it doesn't exist
- Uses same binary but with different argument structure
- Shows notification with different messages based on whether any errors occurred

Sources: [electron/commands/batch-upscayl.ts:19-133]()

### 3. Double Upscaling

Managed by `doubleUpscayl` in `electron/commands/double-upscayl.ts`:
- Performs two sequential upscaling passes for enhanced results
- First pass produces an intermediate result
- Second pass processes the intermediate result to produce final output
- Uses the same output path for both passes

Key implementation details:
- Separate event handlers for each upscaling pass
- Second pass is only initiated if the first pass completes successfully
- Additional arguments like compression and TTA mode are applied in the second pass

Sources: [electron/commands/double-upscayl.ts:26-215]()

## Binary Update Process

The platform-specific binaries are updated using the `update_upscayl_ncnn_binaries.sh` script. This script:

```mermaid
graph TD
    FetchRelease["Fetch Latest Release Info"] -->|"GET GitHub API"| ExtractAssets["Extract Assets URL"]
    ExtractAssets -->|"GET Assets"| DownloadFiles["Download Binary Packages"]
    DownloadFiles -->|"*.zip"| ExtractFiles["Extract ZIP Files"]
    
    ExtractFiles -->|"Extracted content"| DetectPlatform["Detect Platform from Folder Name"]
    
    DetectPlatform -->|"linux"| CopyLinux["Copy to resources/linux/bin/"]
    DetectPlatform -->|"macos"| CopyMac["Copy to resources/mac/bin/"]
    DetectPlatform -->|"windows"| CopyWindows["Copy to resources/win/bin/"]
    
    CopyWindows -->|"Also copy DLLs"| CopyDLLs["Copy vcomp140.dll files"]
    
    CopyLinux --> Cleanup["Remove temporary files"]
    CopyMac --> Cleanup
    CopyDLLs --> Cleanup
```

This update process allows the core upscaling functionality to evolve independently of the main application, enabling performance improvements and bug fixes to the upscaling engine without requiring a full application update.

Sources: [update_upscayl_ncnn_binaries.sh:3-42]()

## Configuration Options

Users can configure how the binaries operate through several UI settings that ultimately affect the command-line arguments passed to the binaries:

1. **TTA Mode**: Test Time Augmentation improves quality at the cost of processing speed
   - Managed by `ttaModeAtom` in the React UI
   - Added as `-x` flag to the binary arguments when enabled
   - Toggleable through the settings interface

2. **Custom Width vs. Scale**: Users can choose between:
   - Scale factor (e.g., 2x, 4x) - using the `-s` argument
   - Custom width (specific pixel width) - using the `-w` argument

3. **Output Format**: Controls the output file format via the `-f` argument
   - Options typically include PNG, JPG, and other common formats

4. **Compression Level**: Controls output quality/size via the `-c` argument
   - Higher values produce larger files with better quality

5. **Tile Size**: Controls memory usage via the `-t` argument
   - Larger tiles can be faster but require more GPU memory
   - Smaller tiles work better on systems with limited resources

Sources: [common/types/types.d.ts:3-50](), [renderer/components/sidebar/settings-tab/tta-mode-toggle.tsx:5-27]()

## Technical Considerations

When working with the platform-specific binaries, several technical aspects should be considered:

1. **Binary Dependencies**:
   - Windows binary requires Visual C++ Redistributable libraries (included as DLLs)
   - All platforms utilize GPU acceleration when available

2. **Error Handling**:
   - The binaries communicate errors via stderr
   - The Electron process monitors output for keywords like "Error" or "failed"
   - Proper error reporting is passed back to the UI

3. **Resource Management**:
   - Binary processes are tracked in `childProcesses` array for potential termination
   - A `stopped` flag manages graceful termination when the user cancels an operation

4. **Cross-Platform Compatibility**:
   - File path handling accounts for platform differences (backslash vs. forward slash)
   - Path length limitations are checked (particularly for Windows)
   - Special characters in paths are properly encoded/decoded

The binaries represent the core computational engine of Upscayl, handling the actual AI processing while the Electron application provides the user interface and process management.

Sources: [electron/commands/image-upscayl.ts:62-67](), [electron/commands/image-upscayl.ts:114-145](), [electron/commands/batch-upscayl.ts:67-99](), [electron/commands/double-upscayl.ts:82-207]()

---

# Page: Upscayl Cloud API

# Upscayl Cloud API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/complete-a-multipart-upload.mdx](docs/complete-a-multipart-upload.mdx)
- [docs/get-task-status.mdx](docs/get-task-status.mdx)
- [docs/get-upload-url.mdx](docs/get-upload-url.mdx)
- [docs/get-upscayl-history.mdx](docs/get-upscayl-history.mdx)
- [docs/history/get-image-processing-history.mdx](docs/history/get-image-processing-history.mdx)
- [docs/mint.json](docs/mint.json)
- [docs/openapi.yaml](docs/openapi.yaml)
- [docs/start-a-new-task.mdx](docs/start-a-new-task.mdx)
- [docs/tasks/check-task-status.mdx](docs/tasks/check-task-status.mdx)
- [docs/tasks/start-upscaling-task.mdx](docs/tasks/start-upscaling-task.mdx)
- [docs/upload/complete-multipart-upload.mdx](docs/upload/complete-multipart-upload.mdx)
- [docs/upload/generate-pre-signed-upload-url.mdx](docs/upload/generate-pre-signed-upload-url.mdx)

</details>



The Upscayl Cloud API provides cloud-based AI image upscaling services through a RESTful interface. This system complements the desktop application by offering server-side processing capabilities, enabling users to upscale images without requiring local GPU resources or AI model installations.

This document covers the cloud API architecture, endpoints, authentication, and integration patterns. For information about the desktop application's core image processing workflow, see [Image Upscaling Process](#3.1). For details about the AI models used in both desktop and cloud processing, see [AI Models](#3.2).

## API Architecture Overview

The Upscayl Cloud API follows a task-based processing model where users upload images, initiate processing tasks, and poll for results. The system supports both single image and batch processing workflows.

### Core Workflow

```mermaid
sequenceDiagram
    participant Client
    participant API["Upscayl Cloud API"]
    participant Storage["Cloud Storage"]
    participant Processor["AI Processing Engine"]
    
    Client->>API: "POST /get-upload-url"
    API-->>Client: "Pre-signed upload URL"
    
    Client->>Storage: "Upload image via pre-signed URL"
    Storage-->>Client: "Upload confirmation"
    
    Client->>API: "POST /start-task"
    API->>Processor: "Queue processing task"
    API-->>Client: "Task ID"
    
    loop Status Polling
        Client->>API: "POST /get-task-status"
        API-->>Client: "Progress update"
    end
    
    Processor->>Storage: "Store processed image"
    API-->>Client: "Download links in status response"
```

Sources: [docs/openapi.yaml:271-751]()

### API Endpoint Architecture

```mermaid
graph TB
    subgraph "Upload Management"
        GetUploadURL["/get-upload-url<br/>Generate pre-signed URLs"]
        CompleteUpload["/complete-multipart-upload<br/>Finalize large uploads"]
    end
    
    subgraph "Task Management"
        StartTask["/start-task<br/>Initiate processing"]
        GetStatus["/get-task-status<br/>Monitor progress"]
    end
    
    subgraph "History Management"
        GetHistory["/get-upscayl-history<br/>Retrieve task history"]
    end
    
    subgraph "Core Components"
        Auth["X-API-Key Authentication"]
        RateLimit["Rate Limiting System"]
        Storage["Cloud Storage (S3)"]
        AIEngine["AI Processing Engine"]
    end
    
    GetUploadURL --> Storage
    CompleteUpload --> Storage
    StartTask --> AIEngine
    GetStatus --> AIEngine
    GetHistory --> Storage
    
    Auth --> GetUploadURL
    Auth --> StartTask
    Auth --> GetStatus
    Auth --> GetHistory
    Auth --> CompleteUpload
    
    RateLimit --> GetUploadURL
    RateLimit --> StartTask
    RateLimit --> GetStatus
    RateLimit --> GetHistory
    RateLimit --> CompleteUpload
```

Sources: [docs/openapi.yaml:271-751](), [docs/mint.json:66-74]()

## Authentication System

The API uses API key authentication through the `X-API-Key` header. All endpoints require valid authentication credentials.

### Authentication Configuration

| Component | Implementation |
|-----------|----------------|
| **Scheme Type** | `apiKey` |
| **Header Name** | `X-API-Key` |
| **Location** | HTTP Header |
| **Security Scope** | All endpoints |

### Rate Limiting

The API implements per-endpoint rate limiting to ensure service stability:

| Endpoint | Limit | Period |
|----------|-------|--------|
| `/get-upload-url` | 100 requests | 1 hour |
| `/start-task` | 50 requests | 1 hour |
| `/get-task-status` | 100 requests | 1 hour |
| `/get-upscayl-history` | 100 requests | 1 hour |
| `/complete-multipart-upload` | 50 requests | 1 hour |

Sources: [docs/openapi.yaml:66-70](), [docs/openapi.yaml:285-287](), [docs/openapi.yaml:407-409](), [docs/openapi.yaml:495-497](), [docs/openapi.yaml:550-552](), [docs/openapi.yaml:663-665]()

## API Endpoints

### Upload Management

#### Generate Pre-signed Upload URL
The `/get-upload-url` endpoint creates secure, time-limited URLs for direct file uploads to cloud storage.

**Request Schema:**
```json
{
  "originalFileName": "vacation-photo.jpeg",
  "fileType": "image/jpeg", 
  "fileSize": 1048576
}
```

**Supported File Types:**
- `image/jpeg`
- `image/png` 
- `image/webp`

**File Size Limits:**
- Maximum: 100MB (104,857,600 bytes)
- Minimum: 1 byte

**Response Schema:**
```json
{
  "status": "success",
  "data": {
    "uploadURL": "https://storage.upscayl.com/upload/abc123",
    "fileName": "f7d9a2b4-vacation-photo.jpeg",
    "fileType": "image/jpeg",
    "fileSize": 1048576,
    "originalFileName": "vacation-photo.jpeg",
    "createdAt": 1633024800000,
    "expiresAt": 1633028400000
  }
}
```

Sources: [docs/openapi.yaml:272-395]()

#### Complete Multipart Upload
The `/complete-multipart-upload` endpoint finalizes large file uploads by combining uploaded parts.

**Request Schema:**
```json
{
  "data": {
    "uploadId": "abc123def456",
    "key": "uploads/image.jpg",
    "parts": [
      {
        "PartNumber": 1,
        "ETag": "a1b2c3d4"
      }
    ]
  }
}
```

Sources: [docs/openapi.yaml:652-751]()

### Task Management

#### Start Processing Task
The `/start-task` endpoint initiates image upscaling with specified parameters.

**Supported AI Models:**
- `upscayl-standard-4x`
- `upscayl-lite-4x`
- `clear-boost-4x`
- `crystal-plus-4x`
- `digital-art-4x`
- `digital-art-plus-4x`
- `natural-max-4x`
- `natural-plus-4x`
- `nature-boost-4x`
- `pure-boost-4x`
- `quick-clear-4x`
- `texture-boost-4x`

**Processing Options:**
- **Scale factors:** `"2"`, `"4"`, `"8"`
- **Output formats:** `png`, `jpg`, `webp`
- **Face enhancement:** Boolean flag
- **Batch mode:** Multiple file processing

Sources: [docs/openapi.yaml:539-651](), [docs/openapi.yaml:576-590]()

#### Check Task Status
The `/get-task-status` endpoint monitors processing progress and retrieves results.

**Status Values:**
- `pending` - Task queued for processing
- `processing` - Currently being processed
- `completed` - Processing finished successfully
- `failed` - Processing encountered an error

**Response includes:**
- Processing progress percentage
- Applied model and scale factor
- Processed file metadata
- Download and thumbnail links
- Credit deduction information

Sources: [docs/openapi.yaml:484-538]()

### History Management

#### Get Processing History
The `/get-upscayl-history` endpoint retrieves paginated processing history with filtering options.

**Filter Parameters:**
- `timestampOffset` - Start timestamp for pagination
- `batch` - Filter by batch processing status
- `failed` - Filter by failure status
- `limit` - Results per page (1-100, default 20)
- `processed` - Filter by processing status

**Pagination Response:**
```json
{
  "status": "success",
  "pagination": {
    "total": 150,
    "hasMore": true,
    "nextOffset": 1633024800000
  },
  "data": [...]
}
```

Sources: [docs/openapi.yaml:396-483]()

## Data Models

### Core Schemas

The API defines several key data structures for managing files and tasks:

#### ProcessedFile Schema
```typescript
interface ProcessedFile {
  fileName: string;
  fileType: string;
  path: string;
  createdAt: number; // Unix timestamp
  expiresAt: number; // Unix timestamp
  originalFileName: string;
  fileSize: number;
  downloadLink: string; // URI
  thumbnailLink: string; // URI
  finalFileSize: number;
  processedFileName: string;
  dimensions: {
    width: number;
    height: number;
  };
}
```

#### TaskStatus Schema
```typescript
interface TaskStatus {
  status: "success";
  data: {
    batchMode: boolean;
    enhanceFace: boolean;
    error?: string;
    files: ProcessedFile[];
    model: string; // AI model identifier
    progress: string; // Percentage
    scale: string; // Scale factor
    status: "pending" | "processing" | "completed" | "failed";
    saveImageAs: "png" | "jpg" | "webp";
    creditsDeducted: boolean;
    deductedCredits?: number;
  };
}
```

Sources: [docs/openapi.yaml:218-255](), [docs/openapi.yaml:72-135]()

## Error Handling

### Standard Error Response
```json
{
  "error": "ERROR_CODE",
  "message": "Human-readable error description"
}
```

### Common Error Codes

| HTTP Status | Error Code | Description |
|-------------|------------|-------------|
| 400 | `BAD_REQUEST` | Invalid request parameters |
| 400 | `INVALID_FILE_TYPE` | Unsupported file format |
| 400 | `FILE_SIZE_EXCEEDED` | File exceeds 100MB limit |
| 401 | `UNAUTHORIZED` | Invalid or missing API key |
| 402 | `INSUFFICIENT_CREDITS` | Not enough credits for processing |
| 404 | `NOT_FOUND` | Resource not found |
| 429 | `RATE_LIMIT_EXCEEDED` | Too many requests |
| 500 | `INTERNAL_SERVER_ERROR` | Unexpected server error |

Sources: [docs/openapi.yaml:18-65](), [docs/openapi.yaml:371-395](), [docs/openapi.yaml:639-648]()

## Integration Patterns

### Credit-Based Processing

The API operates on a credit system where processing tasks consume credits based on:
- Image dimensions and file size
- Selected AI model complexity
- Processing scale factor
- Additional features (face enhancement)

The `TaskStatus` response includes credit deduction information:
- `creditsDeducted` - Boolean indicating if credits were charged
- `deductedCredits` - Number of credits consumed

### Asynchronous Processing

All image processing is asynchronous, requiring clients to:
1. Start tasks via `/start-task`
2. Poll status via `/get-task-status`
3. Download results when status becomes `completed`

This pattern allows the API to handle long-running AI processing operations without blocking client connections.

Sources: [docs/openapi.yaml:131-135](), [docs/openapi.yaml:215-217]()

---

# Page: Image Handling

# Image Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/decode-path.ts](common/decode-path.ts)
- [common/get-file-name.ts](common/get-file-name.ts)
- [common/image-formats.ts](common/image-formats.ts)
- [common/sanitize-path.ts](common/sanitize-path.ts)
- [electron/commands/paste-image.ts](electron/commands/paste-image.ts)
- [electron/types/types.d.ts](electron/types/types.d.ts)
- [electron/utils/remove-file-extension.ts](electron/utils/remove-file-extension.ts)
- [renderer/public/logo.svg](renderer/public/logo.svg)

</details>



This document covers Upscayl's image file handling system, including supported formats, file operations, clipboard integration, and path utilities. This system manages image input/output operations that feed into the AI upscaling workflow.

For information about the AI upscaling process itself, see [Image Upscaling Process](#3.1). For UI components that display images, see [Main UI Components](#4.1).

## Supported Image Formats

Upscayl supports a specific set of image formats defined in the shared configuration. The application validates all input and output against these supported formats.

```mermaid
graph TB
    subgraph "Format Definition"
        FORMATS["imageFormats\n['png', 'jpg', 'jpeg', 'webp']"]
        TYPE_DEF["ImageFormat type\n(typeof imageFormats)[number]"]
    end
    
    subgraph "Validation Functions"
        IS_VALID["isImageFormatValid()\nformat validation"]
        CLIPBOARD_CHECK["IClipboardFileParameters\nclipboard format validation"]
    end
    
    subgraph "Usage Contexts"
        PASTE_CMD["paste-image.ts\nclipboard operations"]
        FILE_OPS["File operations\ninput/output validation"]
        AI_PROCESSING["AI Processing\nformat compatibility"]
    end
    
    FORMATS --> TYPE_DEF
    TYPE_DEF --> IS_VALID
    TYPE_DEF --> CLIPBOARD_CHECK
    
    IS_VALID --> PASTE_CMD
    CLIPBOARD_CHECK --> PASTE_CMD
    
    PASTE_CMD --> FILE_OPS
    FILE_OPS --> AI_PROCESSING
```

**Sources:** [common/image-formats.ts:1](), [electron/types/types.d.ts:1-3](), [electron/commands/paste-image.ts:18-20]()

The `imageFormats` array defines the four supported formats: PNG, JPG, JPEG, and WebP. The `ImageFormat` type provides compile-time type safety across the application, ensuring only valid formats are processed.

| Format | Extension | Usage |
|--------|-----------|-------|
| PNG | `.png` | Lossless format, supports transparency |
| JPEG | `.jpg`, `.jpeg` | Lossy format, smaller file sizes |
| WebP | `.webp` | Modern format, good compression |

## Clipboard Integration

The clipboard integration system allows users to paste images directly from their system clipboard into Upscayl for processing.

```mermaid
sequenceDiagram
    participant Renderer as "Renderer Process"
    participant Main as "Main Process"
    participant FS as "File System"
    participant Clipboard as "System Clipboard"
    
    Renderer->>Main: "ELECTRON_COMMANDS.PASTE_IMAGE"
    Main->>Main: "pasteImage(event, file)"
    Main->>Main: "isImageFormatValid(file.extension)"
    
    alt Valid Format
        Main->>Main: "createTempFileFromClipboard(inputFileParams)"
        Main->>FS: "Buffer.from(encodedBuffer, 'base64')"
        Main->>FS: "fs.promises.writeFile(tempFilePath, buffer)"
        FS-->>Main: "File written successfully"
        Main->>Renderer: "PASTE_IMAGE_SAVE_SUCCESS + filePath"
    else Invalid Format
        Main->>Renderer: "PASTE_IMAGE_SAVE_ERROR + 'Unsupported Image Format'"
    end
    
    alt File Operation Error
        FS-->>Main: "Error writing file"
        Main->>Renderer: "PASTE_IMAGE_SAVE_ERROR + error.message"
    end
```

**Sources:** [electron/commands/paste-image.ts:32-61]()

### Clipboard File Parameters

The `IClipboardFileParameters` interface defines the structure for clipboard image data:

```typescript
interface IClipboardFileParameters {
  name: string;           // Original filename
  path: string;           // Destination path
  extension: ImageFormat; // Validated format
  size: number;          // File size in bytes
  type: string;          // MIME type
  encodedBuffer: string; // Base64 encoded image data
}
```

**Sources:** [electron/commands/paste-image.ts:9-16]()

### Clipboard Processing Flow

1. **Format Validation**: The `isImageFormatValid()` function checks against the supported formats array
2. **Temporary File Creation**: `createTempFileFromClipboard()` converts base64 data to a file buffer
3. **File System Write**: The buffer is written to a temporary file location
4. **Success/Error Handling**: IPC events communicate the result back to the renderer

**Sources:** [electron/commands/paste-image.ts:22-30](), [electron/commands/paste-image.ts:39-58]()

## Path Handling Utilities

Upscayl includes several utilities for managing file paths across different operating systems and contexts.

```mermaid
graph TB
    subgraph "Path Utilities"
        GET_FILENAME["getFilenameFromPath()\nextract filename from full path"]
        SANITIZE["sanitizePath()\nURL encoding for file paths"]
        DECODE["decodePath()\ndecode URL-encoded paths"]
        REMOVE_EXT["removeFileExtension()\nstrip file extensions"]
    end
    
    subgraph "Path Processing Steps"
        NORMALIZE["path.normalize()\nstandardize separators"]
        ENCODE_SEGMENTS["encodeURIComponent()\nper-segment encoding"]
        SPLIT_PATH["path.split(separator)\nhandle / and \\ separators"]
        REGEX_EXT["regex: /\\.[^/.]+$/\nremove last extension"]
    end
    
    subgraph "Use Cases"
        DISPLAY["UI Display\nshorten paths for user"]
        FILE_URLS["File URLs\nsafe path encoding"]
        TEMP_FILES["Temporary Files\ngenerate clean names"]
        CROSS_PLATFORM["Cross-Platform\nWindows/macOS/Linux compatibility"]
    end
    
    GET_FILENAME --> SPLIT_PATH
    SANITIZE --> NORMALIZE
    SANITIZE --> ENCODE_SEGMENTS
    DECODE --> NORMALIZE
    REMOVE_EXT --> REGEX_EXT
    
    GET_FILENAME --> DISPLAY
    SANITIZE --> FILE_URLS
    DECODE --> FILE_URLS
    REMOVE_EXT --> TEMP_FILES
    
    NORMALIZE --> CROSS_PLATFORM
```

**Sources:** [common/get-file-name.ts:1-5](), [common/sanitize-path.ts:1-23](), [common/decode-path.ts:1-5](), [electron/utils/remove-file-extension.ts:1-8]()

### Filename Extraction

The `getFilenameFromPath()` function handles cross-platform path separators:

- Detects whether the path uses forward slashes (`/`) or backslashes (`\`)
- Splits the path and returns the last segment (filename)
- Returns empty string for invalid paths

**Sources:** [common/get-file-name.ts:1-5]()

### Path Sanitization

The `sanitizePath()` function prepares file paths for safe URL usage:

1. **Normalization**: Converts backslashes to forward slashes for Windows compatibility
2. **Segmentation**: Splits path into individual components
3. **Encoding**: Applies `encodeURIComponent()` to each segment separately
4. **Reconstruction**: Joins encoded segments back with forward slashes

**Sources:** [common/sanitize-path.ts:4-22]()

### Extension Handling

The `removeFileExtension()` function uses a regex pattern to strip file extensions while preserving the base filename. This is useful for generating output filenames and temporary file names.

**Sources:** [electron/utils/remove-file-extension.ts:6-8]()

## File Operation Integration

Image handling utilities integrate with the broader Upscayl workflow through several key touch points.

```mermaid
flowchart TB
    subgraph "Input Sources"
        FILE_SELECT["File Selection Dialog\nELECTRON_COMMANDS.SELECT_FILE"]
        CLIPBOARD_PASTE["Clipboard Paste\nELECTRON_COMMANDS.PASTE_IMAGE"]
        DRAG_DROP["Drag & Drop\n(UI level)"]
    end
    
    subgraph "Image Validation"
        FORMAT_CHECK["Format Validation\nisImageFormatValid()"]
        PATH_CLEAN["Path Sanitization\nsanitizePath()"]
        NAME_EXTRACT["Name Extraction\ngetFilenameFromPath()"]
    end
    
    subgraph "File Processing"
        TEMP_CREATE["Temporary File Creation\ncreateTempFileFromClipboard()"]
        METADATA_COPY["Metadata Preservation\n(upscaling process)"]
        OUTPUT_SAVE["Output File Save\n(post-processing)"]
    end
    
    subgraph "AI Workflow Integration"
        SINGLE_UPSCALE["Single Image Upscaling\nimageUpscayl command"]
        BATCH_UPSCALE["Batch Processing\nbatchUpscayl command"]
        DOUBLE_UPSCALE["Double Upscaling\ndoubleUpscayl command"]
    end
    
    FILE_SELECT --> FORMAT_CHECK
    CLIPBOARD_PASTE --> FORMAT_CHECK
    DRAG_DROP --> FORMAT_CHECK
    
    FORMAT_CHECK --> PATH_CLEAN
    PATH_CLEAN --> NAME_EXTRACT
    NAME_EXTRACT --> TEMP_CREATE
    
    TEMP_CREATE --> SINGLE_UPSCALE
    TEMP_CREATE --> BATCH_UPSCALE
    TEMP_CREATE --> DOUBLE_UPSCALE
    
    SINGLE_UPSCALE --> OUTPUT_SAVE
    BATCH_UPSCALE --> OUTPUT_SAVE
    DOUBLE_UPSCALE --> OUTPUT_SAVE
    
    OUTPUT_SAVE --> METADATA_COPY
```

**Sources:** [electron/commands/paste-image.ts:32-61]()

### Error Handling

The image handling system implements comprehensive error handling:

- **Format Validation Errors**: Invalid formats trigger `PASTE_IMAGE_SAVE_ERROR` with "Unsupported Image Format"
- **File System Errors**: I/O failures are logged and communicated to the renderer process
- **Missing Data Errors**: Incomplete clipboard data is validated before processing

**Sources:** [electron/commands/paste-image.ts:46-58]()

### Metadata Preservation

While not directly handled by the core image utilities, the system preserves image metadata through the upscaling process when the "Copy EXIF metadata" option is enabled in user settings. This integration occurs after the image handling phase during AI processing.

## Integration Points

The image handling system connects to several other Upscayl subsystems:

| System | Integration Point | Purpose |
|--------|------------------|---------|
| **IPC Commands** | `ELECTRON_COMMANDS.PASTE_IMAGE*` | Clipboard operations |
| **State Management** | Input path atoms | File selection state |
| **AI Processing** | `upscayl-ncnn` binary | Format validation before processing |
| **UI Components** | Image viewers and dialogs | Display and interaction |
| **Settings System** | Format preferences | Output format selection |

**Sources:** [electron/commands/paste-image.ts:5](), [electron/commands/paste-image.ts:42-50]()

The image handling system serves as the foundation for all file operations in Upscayl, ensuring consistent format support, cross-platform compatibility, and reliable file processing before images enter the AI upscaling pipeline.

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/index.ts](electron/index.ts)
- [renderer/components/main-content/index.tsx](renderer/components/main-content/index.tsx)
- [renderer/components/main-content/instructions-card.tsx](renderer/components/main-content/instructions-card.tsx)
- [renderer/components/main-content/lens-view.tsx](renderer/components/main-content/lens-view.tsx)
- [renderer/pages/index.tsx](renderer/pages/index.tsx)

</details>



## Purpose and Scope

This document provides a technical overview of Upscayl's user interface system. It covers the UI architecture, component structure, styling approach, and interaction patterns. For information about the underlying application architecture, see [Application Architecture](#2), and for details on image upscaling functionality, see [Core Functionality](#3).

## UI Architecture Overview

Upscayl's user interface is built using React within an Electron framework. The UI is implemented as a Next.js application running in the Electron renderer process, providing an intuitive interface for image upscaling while offering advanced configuration options.

### UI Component Hierarchy

```mermaid
graph TD
    subgraph "Main UI Components"
        Home["Home Component (index.tsx)"]
        Sidebar["Sidebar Component"]
        MainContent["MainContent Component"]
        OnboardingDialog["OnboardingDialog Component"]
    end

    subgraph "UI Supporting Systems"
        StateManagement["Jotai Atoms (user-settings-atom, models-list-atom)"]
        Styling["Tailwind + DaisyUI"]
        ToastSystem["Toast Notification System"]
        Internationalization["translationAtom"]
    end

    subgraph "Communication Layer"
        IPCBridge["Electron IPC Bridge (ELECTRON_COMMANDS)"]
    end
    
    Home --> Sidebar
    Home --> MainContent
    Home --> OnboardingDialog
    
    Sidebar <--> StateManagement
    MainContent <--> StateManagement
    OnboardingDialog <--> StateManagement
    
    Home <--> ToastSystem
    Home <--> Internationalization
    
    Home <--> IPCBridge
    
    Styling --> Home
    Styling --> Sidebar
    Styling --> MainContent
```

Sources: [renderer/pages/index.tsx:18-26](), [renderer/pages/index.tsx:327-354](), [electron/index.ts:4-7]()

## Main UI Structure

The Upscayl UI consists of a main layout with a sidebar and content area. This structure allows users to configure settings in the sidebar while viewing and comparing images in the main content area.

### Component Relationships and Props

```mermaid
classDiagram
    class "Home Component" {
        -useState() localState
        -useAtomValue() jotaiAtoms
        -useSetAtom() setters
        +selectImageHandler()
        +selectFolderHandler()
        +resetImagePaths()
        +validateImagePath()
    }
    
    class "Sidebar Component" {
        +imagePath: string
        +dimensions: {width, height}
        +batchFolderPath: string
        +setUpscaledImagePath()
        +setUpscaledBatchFolderPath()
        +selectImageHandler()
        +selectFolderHandler()
    }
    
    class "MainContent Component" {
        +imagePath: string
        +upscaledImagePath: string
        +batchFolderPath: string
        +upscaledBatchFolderPath: string
        +resetImagePaths()
        +validateImagePath()
        +setImagePath()
        +setDimensions()
        +doubleUpscaylCounter: number
    }
    
    class "OnboardingDialog" {
        +First-time tutorial dialog
    }
    
    "Home Component" --> "Sidebar Component" : renders with props
    "Home Component" --> "MainContent Component" : renders with props
    "Home Component" --> "OnboardingDialog" : renders
```

The main UI layout is defined in the `Home` component (`index.tsx`), which serves as the root component and orchestrates interactions between all UI elements. The component structure follows a parent-child relationship where the `Home` component manages state and passes it down to child components as props.

Sources: [renderer/pages/index.tsx:27-357](), [renderer/pages/index.tsx:332-354]()

## Component Breakdown

### Home Component

The `Home` component (`index.tsx`) is the main container that:
- Initializes application state using React's `useState` and Jotai atoms
- Sets up event listeners for Electron IPC commands
- Handles image/folder selection via `selectImageHandler` and `selectFolderHandler`
- Manages upscaling process state and error handling
- Renders the sidebar, main content, and onboarding dialog

The root layout structure is defined as:

```
<div className="flex h-screen w-screen flex-row overflow-hidden bg-base-300">
  <Sidebar {...sidebarProps} />
  <MainContent {...mainContentProps} />
  <OnboardingDialog />
</div>
```

Key state elements managed by the Home component include:
- `imagePath` and `upscaledImagePath` - Paths to original and processed images
- `batchFolderPath` and `upscaledBatchFolderPath` - Paths for batch processing
- `dimensions` - Image dimensions for display
- `progress` - Current processing progress (via `progressAtom`)
- `doubleUpscaylCounter` - Counter for double upscaling process

Sources: [renderer/pages/index.tsx:27-357](), [renderer/pages/index.tsx:35-50](), [renderer/pages/index.tsx:327-354]()

### Sidebar Component

The `Sidebar` component contains:
- Model selection controls
- Processing settings (scale, format options)
- Batch mode toggle
- Action buttons for starting the upscaling process
- Configuration options for output paths

The Sidebar receives props from the Home component including:
- `imagePath` - Path to the selected image
- `dimensions` - Image dimensions
- `batchFolderPath` - Path for batch processing
- Handler functions for image/folder selection

Sources: [renderer/pages/index.tsx:332-340]()

### Main Content Area

The `MainContent` component displays:
- Original image preview
- Upscaled image preview
- Comparison tools (slider or lens view)
- Drag and drop area for files
- Progress indicators during processing
- Instructions card when no image is selected

The component receives props including image paths, folder paths, and handler functions for image manipulation.

Sources: [renderer/pages/index.tsx:341-353]()

## User Interaction Flow

### Image Processing Workflow

```mermaid
sequenceDiagram
    participant User
    participant UI as "React UI (Home Component)"
    participant Electron as "Electron Main Process"
    participant Backend as "upscayl-bin Process"
    
    User->>UI: Select image or folder
    UI->>Electron: window.electron.invoke(ELECTRON_COMMANDS.SELECT_FILE/FOLDER)
    Electron-->>UI: Return selected path
    UI->>UI: setImagePath(path) or setBatchFolderPath(path)
    UI->>UI: validateImagePath(path)
    UI->>UI: Display image preview
    
    User->>UI: Configure upscaling settings
    User->>UI: Click "Upscayl" button
    
    UI->>Electron: window.electron.invoke(ELECTRON_COMMANDS.UPSCAYL)
    Electron->>Backend: Spawn upscayl-bin process
    
    Backend-->>Electron: Progress updates
    Electron-->>UI: ELECTRON_COMMANDS.UPSCAYL_PROGRESS events
    UI->>UI: setProgress(data)
    UI->>UI: Update progress display
    
    Backend-->>Electron: Processing complete
    Electron-->>UI: ELECTRON_COMMANDS.UPSCAYL_DONE event with result path
    UI->>UI: setUpscaledImagePath(data)
    UI->>UI: Display upscaled image
```

The diagram shows the complete flow from user interaction to image processing and result display. The Home component orchestrates this flow by handling user input, communicating with the Electron main process, and updating the UI based on processing events.

Sources: [renderer/pages/index.tsx:52-101](), [renderer/pages/index.tsx:172-207](), [renderer/pages/index.tsx:236-250]()

## State Management

Upscayl uses Jotai for state management. The UI components interact with various atoms to maintain and synchronize state across the application.

### State Architecture

```mermaid
graph TD
    subgraph "UI Components"
        Home["Home Component (index.tsx)"]
        Sidebar["Sidebar Component"]
        MainContent["MainContent Component"]
    end
    
    subgraph "Local Component State"
        LocalState["React useState"]
        ImagePath["imagePath"]
        UpscaledPath["upscaledImagePath"]
        BatchFolder["batchFolderPath"]
        UpscaledBatch["upscaledBatchFolderPath"]
        Dimensions["dimensions"]
        DoubleCounter["doubleUpscaylCounter"]
    end
    
    subgraph "Jotai Atoms"
        BatchMode["batchModeAtom"]
        Progress["progressAtom"]
        Models["customModelIdsAtom"]
        OutputPath["savedOutputPathAtom"]
        RememberOutput["rememberOutputFolderAtom"]
        UserStats["userStatsAtom"]
        Translation["translationAtom"]
    end
    
    Home --> LocalState
    LocalState --> ImagePath
    LocalState --> UpscaledPath
    LocalState --> BatchFolder
    LocalState --> UpscaledBatch
    LocalState --> Dimensions
    LocalState --> DoubleCounter
    
    Home --> BatchMode
    Home --> Progress
    Home --> Models
    Home --> OutputPath
    Home --> RememberOutput
    Home --> UserStats
    Home --> Translation
    
    Sidebar --> BatchMode
    Sidebar --> Models
    Sidebar --> OutputPath
    Sidebar --> Translation
    
    MainContent --> ImagePath
    MainContent --> UpscaledPath
    MainContent --> BatchFolder
    MainContent --> UpscaledBatch
    MainContent --> Progress
    MainContent --> Translation
```

The state management system combines React's local component state (using `useState`) for UI-specific state and Jotai atoms for application-wide state that needs to be shared across components.

Key Jotai atoms include:
- `batchModeAtom` - Controls whether batch processing is enabled
- `progressAtom` - Tracks current processing progress
- `customModelIdsAtom` - Stores available AI models
- `savedOutputPathAtom` - Remembers the output directory
- `rememberOutputFolderAtom` - Toggle for remembering output folder
- `translationAtom` - Handles internationalization
- `userStatsAtom` - Tracks usage statistics

Sources: [renderer/pages/index.tsx:4-17](), [renderer/pages/index.tsx:35-50](), [renderer/pages/index.tsx:236-284]()

## Error Handling and Notifications

The UI uses a toast notification system to display errors and important messages to users. Error handling is implemented through event listeners that catch errors from the backend processing and display appropriate messages.

### Error Handling Flow

```mermaid
flowchart TD
    subgraph "Error Sources"
        Backend["Backend Process Errors"]
        Validation["Image Validation Errors"]
        System["System Compatibility Errors"]
    end
    
    subgraph "Error Handlers"
        EventListeners["IPC Event Listeners"]
        ValidateFunc["validateImagePath() Function"]
        HandleErrors["handleErrors() Function"]
    end
    
    subgraph "UI Feedback"
        Toast["Toast Notification System"]
        ResetUI["resetImagePaths() Function"]
    end
    
    Backend --> EventListeners
    Validation --> ValidateFunc
    System --> EventListeners
    
    EventListeners --> HandleErrors
    HandleErrors --> Toast
    HandleErrors --> ResetUI
    ValidateFunc --> Toast
    ValidateFunc --> ResetUI
```

Error categories handled by the UI include:
- GPU compatibility errors (`Invalid GPU` messages)
- File read/write errors (permissions issues)
- Image format validation errors (unsupported formats)
- Tile size errors (image processing limitations)
- Uncaught exceptions from the processing engine

The error handling system uses the `useToast` hook from the UI component library to display user-friendly error messages with appropriate actions, such as copying error details or opening documentation.

Sources: [renderer/pages/index.tsx:86-101](), [renderer/pages/index.tsx:104-166](), [renderer/pages/index.tsx:186-192]()

## Styling System

### Tailwind CSS and DaisyUI Integration

Upscayl uses Tailwind CSS with the DaisyUI plugin for component styling. This provides a consistent design system across the application with utility-first CSS classes.

```mermaid
graph TD
    subgraph "Styling Architecture"
        TailwindConfig["tailwind.config.js"]
        GlobalsCSS["globals.css"]
        DaisyUI["DaisyUI Component Library"]
        TailwindClasses["Tailwind Utility Classes"]
    end
    
    subgraph "UI Components"
        HomeComponent["Home Component"]
        SidebarComponent["Sidebar Component"]
        MainContentComponent["MainContent Component"]
        LensView["LensViewer Component"]
        InstructionsCard["InstructionsCard Component"]
    end
    
    TailwindConfig --> TailwindClasses
    GlobalsCSS --> TailwindClasses
    DaisyUI --> TailwindClasses
    
    TailwindClasses --> HomeComponent
    TailwindClasses --> SidebarComponent
    TailwindClasses --> MainContentComponent
    TailwindClasses --> LensView
    TailwindClasses --> InstructionsCard
```

The application uses a custom theme called "upscayl" with a dark color scheme based on slate colors. The styling is applied directly in component JSX using Tailwind's utility classes.

### Component Styling Examples

The Home component uses Tailwind classes for layout:
```
<div className="flex h-screen w-screen flex-row overflow-hidden bg-base-300">
  <Sidebar {...sidebarProps} />
  <MainContent {...mainContentProps} />
  <OnboardingDialog />
</div>
```

The LensViewer component uses Tailwind for positioning and styling the comparison lens:
```
<div
  className="pointer-events-none absolute hidden cursor-cell border border-primary bg-black/10 group-hover:block"
  style={{
    left: `${hoverPosition.relativeMouseX}px`,
    top: `${hoverPosition.mouseY}px`,
    transform: "translate(-50%, -50%)",
    height: `48px`,
    width: `48px`,
  }}
/>
```

The InstructionsCard component uses DaisyUI components with Tailwind classes:
```
<div className="flex flex-col items-center gap-4 rounded-btn bg-base-200 p-4">
  <p className="text-lg font-semibold">
    {batchMode
      ? t("APP.RIGHT_PANE_INFO.SELECT_FOLDER")
      : t("APP.RIGHT_PANE_INFO.SELECT_IMAGE")}
  </p>
  {/* Additional content */}
  <p className="badge badge-primary text-sm">Upscayl v{version}</p>
</div>
```

Sources: [renderer/pages/index.tsx:327-354](), [renderer/components/main-content/lens-view.tsx:102-166](), [renderer/components/main-content/instructions-card.tsx:8-27]()

## Specialized UI Components

### Image Comparison Tools

Upscayl provides specialized UI components for comparing original and upscaled images:

#### LensViewer Component

The `LensViewer` component implements a magnifying lens that shows both the original and upscaled versions of the image side by side as the user hovers over the image. This allows for detailed comparison of the upscaling results.

```mermaid
flowchart TD
    subgraph "LensViewer Component"
        OriginalImage["Original Image Container"]
        LensElement["Lens Element"]
        ComparisonViews["Side-by-Side Comparison Views"]
        MouseTracking["Mouse Position Tracking"]
    end
    
    subgraph "State and Calculations"
        HoverPosition["hoverPosition State"]
        MouseMove["handleMouseMove() Function"]
        RelativePosition["Position Calculations"]
        ZoomLevel["zoomLevel Constant"]
    end
    
    MouseTracking --> MouseMove
    MouseMove --> RelativePosition
    RelativePosition --> HoverPosition
    
    HoverPosition --> LensElement
    HoverPosition --> ComparisonViews
    ZoomLevel --> ComparisonViews
    
    OriginalImage --> MouseTracking
```

The LensViewer component:
- Tracks mouse position over the original image
- Calculates relative positions for the lens display
- Renders a lens element that follows the cursor
- Shows magnified views of both original and upscaled images
- Applies zoom level to the comparison views

Sources: [renderer/components/main-content/lens-view.tsx:3-170]()

### Instructional UI Elements

The `InstructionsCard` component provides contextual guidance to users based on the current application state:

```
<div className="flex flex-col items-center gap-4 rounded-btn bg-base-200 p-4">
  <p className="text-lg font-semibold">
    {batchMode
      ? t("APP.RIGHT_PANE_INFO.SELECT_FOLDER")
      : t("APP.RIGHT_PANE_INFO.SELECT_IMAGE")}
  </p>
  {/* Conditional instructions based on mode */}
  <p className="badge badge-primary text-sm">Upscayl v{version}</p>
</div>
```

This component adapts its content based on whether the user is in batch mode or single image mode, providing appropriate instructions for each workflow.

Sources: [renderer/components/main-content/instructions-card.tsx:5-30]()

## UI-Electron Communication

The UI communicates with the Electron backend through an IPC (Inter-Process Communication) bridge. This allows the UI to trigger file operations, start processing, and receive updates from the main process.

### IPC Communication Architecture

```mermaid
sequenceDiagram
    participant UI as "React UI (Home Component)"
    participant IPC as "window.electron Interface"
    participant Main as "Electron Main Process"
    participant Commands as "ELECTRON_COMMANDS"
    
    Note over Commands: Shared constants between<br/>renderer and main process
    
    UI->>IPC: window.electron.invoke(ELECTRON_COMMANDS.SELECT_FILE)
    IPC->>Main: ipcMain.handle(ELECTRON_COMMANDS.SELECT_FILE, selectFile)
    Main->>Main: Execute selectFile handler
    Main-->>IPC: Return selected file path
    IPC-->>UI: Path returned to component
    UI->>UI: setImagePath(path)
    
    UI->>IPC: window.electron.invoke(ELECTRON_COMMANDS.UPSCAYL, args)
    IPC->>Main: ipcMain.on(ELECTRON_COMMANDS.UPSCAYL, imageUpscayl)
    Main->>Main: Execute imageUpscayl handler
    
    Main-->>IPC: emit(ELECTRON_COMMANDS.UPSCAYL_PROGRESS, data)
    IPC-->>UI: window.electron.on(ELECTRON_COMMANDS.UPSCAYL_PROGRESS, callback)
    UI->>UI: setProgress(data)
    
    Main-->>IPC: emit(ELECTRON_COMMANDS.UPSCAYL_DONE, resultPath)
    IPC-->>UI: window.electron.on(ELECTRON_COMMANDS.UPSCAYL_DONE, callback)
    UI->>UI: setUpscaledImagePath(resultPath)
```

### Key IPC Commands

The communication between the UI and Electron main process is structured around a set of predefined commands defined in the `ELECTRON_COMMANDS` constant:

| Command | Direction | Purpose |
|---------|-----------|---------|
| `SELECT_FILE` | UI → Main | Open file selection dialog |
| `SELECT_FOLDER` | UI → Main | Open folder selection dialog |
| `UPSCAYL` | UI → Main | Process single image |
| `FOLDER_UPSCAYL` | UI → Main | Process batch of images |
| `DOUBLE_UPSCAYL` | UI → Main | Process image twice |
| `UPSCAYL_PROGRESS` | Main → UI | Send processing progress updates |
| `UPSCAYL_DONE` | Main → UI | Notify when processing is complete |
| `UPSCAYL_ERROR` | Main → UI | Send error notifications |
| `UPSCAYL_WARNING` | Main → UI | Send warning notifications |
| `PASTE_IMAGE` | UI → Main | Handle pasted image data |
| `LOG` | Main → UI | Send log messages to UI |

The Home component sets up event listeners for these commands in a `useEffect` hook, ensuring that the UI can respond to events from the main process throughout the application lifecycle.

Sources: [renderer/pages/index.tsx:104-295](), [electron/index.ts:84-105](), [common/electron-commands.ts]()

## Conclusion

Upscayl's user interface is designed to provide an intuitive yet powerful interface for AI image upscaling. The UI is built with React and styled with Tailwind CSS, communicating with the Electron backend through IPC. This architecture allows for a responsive and native-feeling experience across different platforms while maintaining a consistent design language.

---

# Page: Main UI Components

# Main UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renderer/components/main-content/index.tsx](renderer/components/main-content/index.tsx)
- [renderer/components/main-content/instructions-card.tsx](renderer/components/main-content/instructions-card.tsx)
- [renderer/components/main-content/lens-view.tsx](renderer/components/main-content/lens-view.tsx)
- [renderer/components/sidebar/index.tsx](renderer/components/sidebar/index.tsx)
- [renderer/locales/en.json](renderer/locales/en.json)
- [renderer/locales/es.json](renderer/locales/es.json)
- [renderer/locales/fr.json](renderer/locales/fr.json)
- [renderer/locales/ja.json](renderer/locales/ja.json)
- [renderer/locales/ru.json](renderer/locales/ru.json)
- [renderer/locales/vi.json](renderer/locales/vi.json)
- [renderer/locales/zh.json](renderer/locales/zh.json)

</details>



This document covers the main user interface components that make up Upscayl's desktop application interface. It focuses on the React component structure, layout organization, and component interactions within the renderer process.

For information about the overall application architecture and process separation, see [Application Architecture](#2). For details about state management patterns, see [State Management](#2.4). For styling and theming information, see [Styling and Theming](#4.2).

## UI Architecture Overview

Upscayl's user interface is built using React components within the Electron renderer process. The main layout consists of a collapsible sidebar for controls and a main content area for image display and interaction.

### Main Layout Structure

```mermaid
graph TB
    App["App Component"]
    Sidebar["Sidebar Component"]
    MainContent["MainContent Component"]
    
    App --> Sidebar
    App --> MainContent
    
    Sidebar --> Header["Header"]
    Sidebar --> Tabs["Tabs"]
    Sidebar --> UpscaylSteps["UpscaylSteps"]
    Sidebar --> SettingsTab["SettingsTab"]
    Sidebar --> Footer["Footer"]
    
    MainContent --> InstructionsCard["InstructionsCard"]
    MainContent --> ProgressBar["ProgressBar"]
    MainContent --> ImageViewer["ImageViewer"]
    MainContent --> LensViewer["LensViewer"]
    MainContent --> SliderView["SliderView"]
    MainContent --> MoreOptionsDrawer["MoreOptionsDrawer"]
```

Sources: [renderer/components/sidebar/index.tsx:46-261](), [renderer/components/main-content/index.tsx:48-355]()

### Component State Management Integration

```mermaid
graph LR
    subgraph "Jotai Atoms"
        batchModeAtom["batchModeAtom"]
        viewTypeAtom["viewTypeAtom"]
        progressAtom["progressAtom"]
        showSidebarAtom["showSidebarAtom"]
        selectedModelIdAtom["selectedModelIdAtom"]
    end
    
    subgraph "UI Components"
        Sidebar["Sidebar"]
        MainContent["MainContent"]
        UpscaylSteps["UpscaylSteps"]
        LensViewer["LensViewer"]
        SliderView["SliderView"]
    end
    
    batchModeAtom --> Sidebar
    batchModeAtom --> MainContent
    viewTypeAtom --> MainContent
    progressAtom --> ProgressBar
    showSidebarAtom --> Sidebar
    selectedModelIdAtom --> UpscaylSteps
    
    Sidebar --> upscaylHandler["upscaylHandler()"]
    MainContent --> "handleDrop()"]
    MainContent --> "handlePaste()"]
```

Sources: [renderer/components/sidebar/index.tsx:4-24](), [renderer/components/main-content/index.tsx:5-13]()

## Sidebar Component

The `Sidebar` component serves as the primary control interface, containing all user settings and workflow steps. It supports collapsible functionality and adapts to different operating system requirements.

### Core Structure

The sidebar contains two main tabs accessible through the `Tabs` component:
- **Upscayl Tab** (`selectedTab === 0`): Contains the main workflow steps
- **Settings Tab** (`selectedTab === 1`): Contains application configuration options

```mermaid
graph TB
    SidebarToggleButton["SidebarToggleButton"]
    UpscaylLogo["UpscaylLogo"]
    
    subgraph SidebarContent["Sidebar (when visible)"]
        MacTitlebar["Mac Titlebar (macOS only)"]
        Header["Header"]
        NewsModal["NewsModal"]
        Tabs["Tabs"]
        TabContent["Tab Content"]
        Footer["Footer"]
    end
    
    SidebarToggleButton --> SidebarContent
    TabContent --> UpscaylSteps
    TabContent --> SettingsTab
```

The sidebar's visibility is controlled by the `showSidebarAtom` state and includes responsive behavior with a toggle button positioned outside the sidebar container.

Sources: [renderer/components/sidebar/index.tsx:196-260](), [renderer/components/sidebar/sidebar-button.tsx]()

### UpscaylSteps Component

The `UpscaylSteps` component implements the main workflow interface with a four-step process:

| Step | Component | Purpose |
|------|-----------|---------|
| 1 | File Selection | Choose single image or batch folder |
| 2 | Model Selection | Select AI upscaling model |
| 3 | Output Path | Set destination folder |
| 4 | Scale & Execute | Configure scale and start processing |

The component handles mode switching between single image and batch processing through the `batchMode` atom, dynamically updating the interface and available options.

Sources: [renderer/components/sidebar/upscayl-tab/upscayl-steps.tsx](), [renderer/locales/en.json:119-181]()

### SettingsTab Component

The `SettingsTab` provides access to advanced configuration options including:
- GPU settings and custom models
- Image format and compression options
- Advanced processing parameters (TTA mode, tile size)
- Application preferences (notifications, themes, language)

Sources: [renderer/components/sidebar/settings-tab/index.tsx](), [renderer/locales/en.json:14-111]()

## MainContent Component

The `MainContent` component manages the central display area and handles primary user interactions including drag-and-drop, clipboard operations, and image viewing.

### Content Display Logic

The main content dynamically renders different components based on application state:

```mermaid
flowchart TD
    MainContent["MainContent"]
    
    showInformationCard{"showInformationCard()"}
    progressLength{"progress.length > 0"}
    batchMode{"batchMode"}
    upscaledPath{"upscaledImagePath.length > 0"}
    viewType{"viewType"}
    
    MainContent --> showInformationCard
    MainContent --> progressLength
    MainContent --> batchMode
    
    showInformationCard -->|true| InstructionsCard
    progressLength -->|true| ProgressBar
    
    batchMode -->|false + no upscaled| ImageViewer
    batchMode -->|true + completed| BatchResults["Batch Results UI"]
    
    upscaledPath -->|true + not batch| viewType
    viewType -->|"lens"| LensViewer
    viewType -->|"slider"| SliderView
```

Sources: [renderer/components/main-content/index.tsx:80-94](), [renderer/components/main-content/index.tsx:291-350]()

### Drag and Drop Implementation

The component implements comprehensive drag-and-drop functionality:

- **Event Handlers**: `handleDragEnter`, `handleDragLeave`, `handleDragOver`, `handleDrop`
- **File Validation**: Checks file types against `VALID_IMAGE_FORMATS`
- **Path Management**: Automatically sets output paths and validates image paths

Sources: [renderer/components/main-content/index.tsx:97-163]()

### Clipboard Integration

Clipboard functionality supports pasting images directly into the application:

- **Paste Handler**: `handlePaste()` processes clipboard data
- **File Processing**: Converts clipboard images to base64 and sends to main process
- **Temporary File Management**: Creates temporary files with timestamp-based naming

Sources: [renderer/components/main-content/index.tsx:165-239]()

## Image Viewing Components

### ImageViewer Component

The basic image viewer displays selected images before processing and handles dimension detection for the application.

Sources: [renderer/components/main-content/image-viewer.tsx]()

### LensViewer Component

The `LensViewer` provides an interactive comparison tool with hover-based magnification:

```mermaid
graph TB
    LensViewer["LensViewer"]
    
    subgraph Mouse["Mouse Tracking"]
        handleMouseMove["handleMouseMove()"]
        hoverPosition["hoverPosition state"]
        boundaryCheck["Image boundary detection"]
    end
    
    subgraph Display["Display Elements"]
        originalContainer["Original image container"]
        lens["Hover lens overlay"]
        enlargedViews["Enlarged comparison views"]
    end
    
    LensViewer --> Mouse
    LensViewer --> Display
    
    handleMouseMove --> hoverPosition
    hoverPosition --> lens
    hoverPosition --> enlargedViews
```

Key features:
- **4x Zoom Level**: Configurable magnification for detailed comparison
- **Real-time Positioning**: Calculates mouse position relative to image boundaries
- **Dual View Display**: Shows both original and upscaled versions simultaneously

Sources: [renderer/components/main-content/lens-view.tsx:1-171]()

### SliderView Component

The `SliderView` provides a side-by-side comparison with an adjustable divider for comparing original and upscaled images.

Sources: [renderer/components/main-content/slider-view.tsx]()

## Interactive Elements

### MoreOptionsDrawer Component

Provides additional viewing controls and statistics:
- **View Mode Toggle**: Switch between lens and slider views
- **Zoom Controls**: Adjust zoom levels for image viewing
- **Usage Statistics**: Display user statistics from `userStatsAtom`
- **Reset Functionality**: Clear current image selections

Sources: [renderer/components/main-content/more-options-drawer.tsx]()

### ProgressBar Component

Displays processing progress with different modes:
- **Single Image Progress**: Shows individual image processing status
- **Batch Progress**: Displays batch processing with file counts
- **Stop Functionality**: Allows users to cancel ongoing operations

The component adapts its display based on the `batchMode` state and `doubleUpscaylCounter` for multi-pass processing.

Sources: [renderer/components/main-content/progress-bar.tsx]()

### InstructionsCard Component

Provides contextual guidance to users when no images are loaded:
- **Mode-Specific Instructions**: Different messages for single vs batch mode
- **Internationalization**: Uses translation keys for multi-language support
- **Version Display**: Shows current application version

Sources: [renderer/components/main-content/instructions-card.tsx:1-31]()

## Platform-Specific Elements

### MacTitlebarDragRegion Component

Handles macOS-specific window management requirements, providing a draggable region for the application window when the sidebar is collapsed.

Sources: [renderer/components/main-content/mac-titlebar-drag-region.tsx]()

### Responsive Behavior

The UI adapts to different screen sizes and platform requirements:
- **Sidebar Collapsing**: Maintains functionality on smaller screens
- **Touch Support**: Responsive design for touch-capable devices  
- **Platform Detection**: Conditional rendering based on `window.electron.platform`

Sources: [renderer/components/sidebar/index.tsx:216-218]()

---

# Page: Styling and Theming

# Styling and Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renderer/components/ui/toast.tsx](renderer/components/ui/toast.tsx)
- [renderer/components/ui/toaster.tsx](renderer/components/ui/toaster.tsx)
- [renderer/components/ui/use-toast.ts](renderer/components/ui/use-toast.ts)
- [renderer/public/Upscayl New Page.png](renderer/public/Upscayl New Page.png)
- [renderer/public/down-arrow.svg](renderer/public/down-arrow.svg)
- [renderer/styles/globals.css](renderer/styles/globals.css)
- [tailwind.config.js](tailwind.config.js)

</details>



This document covers Upscayl's styling and theming system, which is built on Tailwind CSS and DaisyUI. The system provides a cohesive visual design with support for multiple themes, custom typography, and specialized component styling. For information about UI components and their behavior, see [Main UI Components](#4.1).

## Styling Architecture

Upscayl uses a layered styling approach that combines Tailwind CSS as the foundation, DaisyUI for component styling, and custom CSS for application-specific needs.

```mermaid
graph TB
    subgraph "Styling Stack"
        CSS["globals.css<br/>Custom Styles"]
        TAILWIND["Tailwind CSS<br/>Utility Framework"]
        DAISYUI["DaisyUI<br/>Component Library"]
        THEMES["Theme System<br/>CSS Variables"]
    end
    
    subgraph "Configuration"
        CONFIG["tailwind.config.js"]
        FONTS["Poppins Font Family"]
        VARIABLES["CSS Custom Properties"]
    end
    
    subgraph "Components"
        TOAST["Toast Components"]
        SELECT["React Select Styling"]
        SCROLLBAR["Scrollbar Styling"]
        UTILITIES["Custom Utilities"]
    end
    
    CONFIG --> TAILWIND
    CONFIG --> DAISYUI
    FONTS --> CSS
    VARIABLES --> THEMES
    
    CSS --> TOAST
    CSS --> SELECT
    CSS --> SCROLLBAR
    CSS --> UTILITIES
    
    TAILWIND --> DAISYUI
    THEMES --> DAISYUI
```

Sources: [tailwind.config.js:1-159](), [renderer/styles/globals.css:38-40]()

## Theme System

The application implements a comprehensive theming system using CSS custom properties and DaisyUI's theme configuration. The primary theme is a custom "upscayl" theme with specific color schemes for both light and dark modes.

### Theme Configuration

```mermaid
graph TB
    subgraph "DaisyUI Themes"
        UPSCAYL["upscayl (Custom)"]
        LIGHT["light"]
        DARK["dark"]
        OTHER["29+ Built-in Themes"]
    end
    
    subgraph "upscayl Theme Colors"
        PRIMARY["primary: #334155"]
        SECONDARY["secondary: #4f46e5"] 
        ACCENT["accent: #6d28d9"]
        NEUTRAL["neutral: #475569"]
        BASE100["base-100: #1e293b"]
        BASE200["base-200: #0f172a"]
        BASE300["base-300: #020617"]
    end
    
    subgraph "CSS Variables"
        ROOT[":root (Light Mode)"]
        DARKMODE[".dark (Dark Mode)"]
    end
    
    UPSCAYL --> PRIMARY
    UPSCAYL --> SECONDARY
    UPSCAYL --> ACCENT
    UPSCAYL --> NEUTRAL
    UPSCAYL --> BASE100
    UPSCAYL --> BASE200
    UPSCAYL --> BASE300
    
    ROOT --> DARKMODE
```

The theme system supports dynamic switching between light and dark modes through CSS class toggling on the root element.

Sources: [tailwind.config.js:105-127](), [renderer/styles/globals.css:50-110]()

### Color System Integration

The Tailwind configuration maps DaisyUI color tokens to semantic color names, creating a bridge between the utility framework and the component library:

| Semantic Name | DaisyUI Token | Purpose |
|---------------|---------------|---------|
| `background` | `base-100` | Main background color |
| `foreground` | `base-content` | Primary text color |
| `border` | `primary` | Border elements |
| `destructive` | `error` | Error states |
| `muted` | `base-300` | Subdued elements |

Sources: [tailwind.config.js:43-77]()

## Typography

The application uses the Poppins font family with multiple weight variants loaded through custom `@font-face` declarations.

### Font Loading Configuration

```mermaid
graph LR
    subgraph "Poppins Font Weights"
        REGULAR["Regular (400)"]
        MEDIUM["Medium (500)"]
        SEMIBOLD["SemiBold (600)"]
        BOLD["Bold (700)"]
        EXTRABOLD["ExtraBold (800)"]
        BLACK["Black (900)"]
    end
    
    subgraph "Font Files"
        REG_FILE["Poppins-Regular.ttf"]
        MED_FILE["Poppins-Medium.ttf"]
        SEMI_FILE["Poppins-SemiBold.ttf"]
        BOLD_FILE["Poppins-Bold.ttf"]
        EXTRA_FILE["Poppins-ExtraBold.ttf"]
        BLACK_FILE["Poppins-Black.ttf"]
    end
    
    REGULAR --> REG_FILE
    MEDIUM --> MED_FILE
    SEMIBOLD --> SEMI_FILE
    BOLD --> BOLD_FILE
    EXTRABOLD --> EXTRA_FILE
    BLACK --> BLACK_FILE
```

All elements receive the Poppins font family by default through the base layer styling: `font-family: "Poppins", sans-serif`.

Sources: [renderer/styles/globals.css:1-36](), [renderer/styles/globals.css:42-46]()

## Component Styling

### React Select Components

The application includes comprehensive styling for `react-select` components to match the overall theme:

```mermaid
graph TB
    subgraph "React Select Styling"
        CONTAINER[".react-select-container"]
        CONTROL[".react-select__control"]
        VALUE[".react-select__single-value"]
        MENU[".react-select__menu"]
        OPTION[".react-select__option"]
    end
    
    subgraph "Theme Overrides"
        UPSCAYL_BTN["[data-theme='upscayl'] .btn"]
        UPSCAYL_RANGE["[data-theme='upscayl'] input[type='range']"]
        UPSCAYL_SELECT["[data-theme='upscayl'] .react-select-container"]
    end
    
    CONTAINER --> CONTROL
    CONTAINER --> VALUE
    CONTAINER --> MENU
    CONTAINER --> OPTION
    
    UPSCAYL_SELECT --> CONTAINER
```

The styling ensures consistent appearance across different theme contexts with specific overrides for the custom "upscayl" theme.

Sources: [renderer/styles/globals.css:144-177](), [renderer/styles/globals.css:208-230]()

### Toast Notification Styling

The toast system uses Radix UI primitives with custom styling through class variance authority (CVA):

```mermaid
graph LR
    subgraph "Toast Components"
        PROVIDER["ToastProvider"]
        VIEWPORT["ToastViewport"]
        TOAST["Toast"]
        TITLE["ToastTitle"]
        DESC["ToastDescription"]
        CLOSE["ToastClose"]
        ACTION["ToastAction"]
    end
    
    subgraph "Styling Variants"
        DEFAULT["default"]
        DESTRUCTIVE["destructive"]
    end
    
    TOAST --> DEFAULT
    TOAST --> DESTRUCTIVE
```

Sources: [renderer/components/ui/toast.tsx:25-39](), [renderer/components/ui/toaster.tsx:11-33]()

## Custom Utilities and Animations

### Utility Classes

The application defines several custom utility classes for common patterns:

| Class | Purpose | Implementation |
|-------|---------|----------------|
| `.animate` | Standard transition | `transition-all duration-300 ease-in-out` |
| `.step-heading` | Section headings | `mb-2 font-semibold` |
| `.full-width` | Full width elements | `w-full` |
| `.hide-scrollbar` | Hide scrollbar | Webkit scrollbar styling |

### Zoom Transformations

Custom zoom classes provide precise scaling control:

```mermaid
graph LR
    subgraph "Zoom Classes"
        Z100[".zoom-100<br/>scale(1)"]
        Z125[".zoom-125<br/>scale(1.25)"]
        Z150[".zoom-150<br/>scale(1.5)"]
        Z175[".zoom-175<br/>scale(1.75)"]
        Z200[".zoom-200<br/>scale(2)"]
    end
```

Sources: [renderer/styles/globals.css:136-186](), [renderer/styles/globals.css:188-202]()

### Animation Keyframes

The system includes custom animations for enhanced user experience:

- **animate-step-in**: Fade and slide animation for step transitions
- **sk-rotateplane**: 3D rotation animation for loading spinners
- **marquee/marquee2**: Scrolling text animations

Sources: [renderer/styles/globals.css:204-306](), [tailwind.config.js:19-32]()

## Scrollbar Customization

Custom scrollbar styling provides a consistent look across the application:

```mermaid
graph TB
    subgraph "Scrollbar Components"
        TRACK["::-webkit-scrollbar-track<br/>bg-base-300/30 rounded-full"]
        THUMB["::-webkit-scrollbar-thumb<br/>bg-base-content/20 rounded-full"]
        HOVER["::-webkit-scrollbar-thumb:hover<br/>bg-base-content/50"]
        WIDTH["::-webkit-scrollbar<br/>w-3"]
    end
    
    subgraph "Hide Scrollbar"
        HIDE_TRACK[".hide-scrollbar::-webkit-scrollbar-track"]
        HIDE_THUMB[".hide-scrollbar::-webkit-scrollbar-thumb"]
    end
    
    TRACK --> THUMB
    THUMB --> HOVER
    HIDE_TRACK --> HIDE_THUMB
```

Sources: [renderer/styles/globals.css:111-134]()

## Platform-Specific Styling

### macOS Integration

The application includes platform-specific styling for macOS integration:

- **mac-titlebar**: Enables window dragging with `-webkit-app-region: drag`
- **checkerboard**: Transparency pattern background for image viewing

Sources: [renderer/styles/globals.css:236-260]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renderer/atoms/translations-atom.ts](renderer/atoms/translations-atom.ts)
- [renderer/components/sidebar/index.tsx](renderer/components/sidebar/index.tsx)
- [renderer/components/sidebar/settings-tab/language-switcher.tsx](renderer/components/sidebar/settings-tab/language-switcher.tsx)
- [renderer/locales/ar.json](renderer/locales/ar.json)
- [renderer/locales/ca-val.json](renderer/locales/ca-val.json)
- [renderer/locales/de.json](renderer/locales/de.json)
- [renderer/locales/en.json](renderer/locales/en.json)
- [renderer/locales/es.json](renderer/locales/es.json)
- [renderer/locales/fr.json](renderer/locales/fr.json)
- [renderer/locales/id.json](renderer/locales/id.json)
- [renderer/locales/it.json](renderer/locales/it.json)
- [renderer/locales/ja.json](renderer/locales/ja.json)
- [renderer/locales/pt-br.json](renderer/locales/pt-br.json)
- [renderer/locales/ru.json](renderer/locales/ru.json)
- [renderer/locales/tr.json](renderer/locales/tr.json)
- [renderer/locales/uk.json](renderer/locales/uk.json)
- [renderer/locales/vi.json](renderer/locales/vi.json)
- [renderer/locales/zh.json](renderer/locales/zh.json)

</details>



This page documents the internationalization (i18n) system in Upscayl, which allows the application to present its user interface in multiple languages. The system provides mechanisms for storing translations, selecting languages, and accessing translated strings throughout the application.

## Overview

Upscayl uses a JSON-based translation system with Jotai atoms for state management. The internationalization system is designed to be type-safe and easy to use within React components. Translations are organized in a hierarchical structure, allowing for logical grouping of strings by feature area.

**Internationalization System Architecture**

```mermaid
graph TD
    subgraph "Translation Files (renderer/locales/)"
        enJSON["en.json"]
        zhJSON["zh.json"] 
        frJSON["fr.json"]
        otherJSON["...other language files"]
    end
    
    subgraph "State Management (atoms)"
        localeAtom["localeAtom<br>(atomWithStorage)"]
        translationAtom["translationAtom<br>(derived atom)"]
        getNestedTranslation["getNestedTranslation()<br>(utility function)"]
    end
    
    subgraph "UI Components"
        LanguageSwitcher["LanguageSwitcher<br>(language-switcher.tsx)"]
        Sidebar["Sidebar<br>(sidebar/index.tsx)"]
        MainContent["MainContent"]
        SettingsTab["SettingsTab"]
    end
    
    enJSON -->|"imported into"| translationAtom
    zhJSON -->|"imported into"| translationAtom
    frJSON -->|"imported into"| translationAtom
    otherJSON -->|"imported into"| translationAtom
    
    localeAtom -->|"current locale"| translationAtom
    translationAtom -->|"uses"| getNestedTranslation
    translationAtom -->|"useAtomValue(translationAtom)"| Sidebar
    translationAtom -->|"useAtomValue(translationAtom)"| MainContent
    translationAtom -->|"useAtomValue(translationAtom)"| SettingsTab
    
    localeAtom <-->|"useAtom(localeAtom)"| LanguageSwitcher
    localStorage["localStorage<br>(key: 'language')"] <-->|"atomWithStorage"| localeAtom
```

Sources:
- [renderer/atoms/translations-atom.ts]()
- [renderer/components/sidebar/settings-tab/language-switcher.tsx]()

## Supported Languages

Upscayl currently supports the following languages:

| Locale Code | Language Name | Translation File |
|-------------|---------------|------------------|
| ar | العربية | ar.json |
| en | English | en.json |
| tr | Türkçe | tr.json |
| ru | Русский | ru.json |
| uk | Українська | uk.json |
| ja | 日本語 | ja.json |
| zh | 简体中文 | zh.json |
| es | Español | es.json |
| fr | Français | fr.json |
| de | Deutsch | de.json |
| vi | Tiếng Việt | vi.json |
| pt | Português (Portugal) | pt.json |
| ptBR | Português (Brasil) | pt-br.json |
| id | Bahasa Indonesia | id.json |
| caVAL | Català (Valencià) | ca-val.json |

These languages are defined in the `locales` object in `LanguageSwitcher` and as the `Locales` type in `translations-atom.ts`. Each language has a corresponding JSON file in the `renderer/locales/` directory.

Sources:
- [renderer/components/sidebar/settings-tab/language-switcher.tsx:4-20]()
- [renderer/atoms/translations-atom.ts:21]()
- [renderer/atoms/translations-atom.ts:2-16]()

## Translation State Management

The internationalization system is built around two key Jotai atoms:

1. `localeAtom`: Stores the currently selected locale code (e.g., "en", "fr")
2. `translationAtom`: Provides a function that returns translated strings based on the current locale

**Translation State Flow**

```mermaid
flowchart TD
    localeAtom["localeAtom<br>atomWithStorage('language', 'en')"] -->|"get(localeAtom)"| translationAtom["translationAtom<br>(derived atom)"]
    
    subgraph "Translation Files Import"
        enImport["import en from 'en.json'"]
        zhImport["import zh from 'zh.json'"]
        otherImports["...other imports"]
    end
    
    enImport -->|"builds"| translationsObject["translations: Record<Locales, Translations>"]
    zhImport -->|"builds"| translationsObject
    otherImports -->|"builds"| translationsObject
    
    translationsObject -->|"accessed by"| translationAtom
    translationAtom -->|"returns t(key, params) function"| UIComponents["UI Components<br>(Sidebar, SettingsTab, etc.)"]
    localStorage["localStorage<br>key: 'language'"] <-->|"persists selection"| localeAtom
```

The `localeAtom` uses Jotai's `atomWithStorage` to persist the user's language preference in localStorage, ensuring that the selected language is remembered between sessions. The `translationAtom` is a derived atom that uses the current locale to provide a translation function.

Sources:
- [renderer/atoms/translations-atom.ts:69-87]()

### Translation Files Structure

Each language is defined in a JSON file in the `renderer/locales/` directory, with a hierarchical structure of keys and translated values. The structure includes major sections for different parts of the application:

```json
{
  "TITLE": "Upscayl",
  "INTRO": "Introducing Upscayl Cloud!",
  "HEADER": {
    "GITHUB_BUTTON_TITLE": "Star us on GitHub 😁",
    "DESCRIPTION": "AI Image Upscaler"
  },
  "SETTINGS": {
    "TITLE": "Settings",
    "LANGUAGE": {
      "TITLE": "UPSCAYL LANGUAGE"
    },
    "THEME": {
      "TITLE": "UPSCAYL THEME"
    }
  },
  "APP": {
    "TITLE": "Upscayl",
    "PROGRESS": {
      "WAIT_TITLE": "Hold on...",
      "SUCCESS_TITLE": "Upscayl Successful!"
    }
  },
  "ERRORS": {
    "NO_IMAGE_ERROR": {
      "TITLE": "No image selected",
      "DESCRIPTION": "Please select an image to upscale"
    }
  }
}
```

The English translation file (`en.json`) serves as the reference model for all other languages. Each language file follows the same structure but with translated values for each key. The `translations` object in `translations-atom.ts` imports all language files and provides type safety through the `Translations` type.

Sources:
- [renderer/locales/en.json:1-313]()
- [renderer/locales/zh.json:1-313]()
- [renderer/locales/fr.json:1-313]()
- [renderer/atoms/translations-atom.ts:20-39]()

### Translation Resolution

The system uses dot notation to access nested translations. For example, `"SETTINGS.LANGUAGE.TITLE"` would retrieve the translation at `translations[locale].SETTINGS.LANGUAGE.TITLE`.

The `getNestedTranslation` function handles this resolution:

```mermaid
flowchart TD
    A["Translation key:<br>'SETTINGS.LANGUAGE.TITLE'"] -->|"Split by '.'"| B["Key parts:<br>['SETTINGS', 'LANGUAGE', 'TITLE']"]
    B -->|"Traverse object"| C["getNestedTranslation()"]
    D["Translation object<br>(from JSON file)"] -->|"Input"| C
    C -->|"Output"| E["Translated string or original key if not found"]
```

The function splits the key by dots, then traverses the translation object using the resulting parts. If the key is not found, it returns the original key as a fallback.

Sources:
- [renderer/atoms/translations-atom.ts:51-66]()

## Language Switcher Component

The `LanguageSwitcher` component provides a user interface for changing the application language:

```mermaid
flowchart TD
    A["LanguageSwitcher Component"] -->|"Reads"| B["localeAtom"]
    A -->|"Renders"| C["Select dropdown"]
    C -->|"Options from"| D["locales object<br>(maps codes to language names)"]
    E["User selection"] -->|"onChange"| F["setLocale()"]
    F -->|"Updates"| B
    B -->|"Triggers UI update"| G["Application UI"]
    A -->|"Uses"| H["translationAtom"]
    H -->|"Provides"| I["t() function"]
    I -->|"Translates"| J["Component labels"]
```

The component sorts languages alphabetically by their display name and updates the locale atom when a user selects a new language. It also uses the translation function to display the label for the language selector in the current language.

Sources:
- [renderer/components/sidebar/settings-tab/language-switcher.tsx:22-52]()

## Using Translations in Components

Components access translations by using `useAtomValue(translationAtom)` to get the translation function. The translation function returns translated strings based on the current locale:

```typescript
// Example usage in a component
const t = useAtomValue(translationAtom);

// Basic translation
<p>{t("APP.PROGRESS.WAIT_TITLE")}</p>  // "Hold on..."

// Translation with parameters
t("UPSCAYL_CLOUD.ALREADY_REGISTERED_ALERT", { name: userName })
// Replaces {name} in "Thank you {name}! It seems..." with userName value
```

**Component Translation Usage Pattern**

```mermaid
flowchart TD
    subgraph "Component Implementation"
        SidebarComponent["Sidebar Component"] 
        useAtomValue1["useAtomValue(translationAtom)"]
        tFunction1["t('ERRORS.NO_IMAGE_ERROR.TITLE')"]
    end
    
    subgraph "Translation Resolution"
        translationAtom["translationAtom"]
        getNestedTranslation["getNestedTranslation()"]
        translations["translations[locale]"]
    end
    
    subgraph "Result"
        translatedText["'No image selected'"]
    end
    
    SidebarComponent -->|"calls"| useAtomValue1
    useAtomValue1 -->|"returns t() function from"| translationAtom
    SidebarComponent -->|"calls"| tFunction1
    tFunction1 -->|"key resolution via"| getNestedTranslation
    getNestedTranslation -->|"accesses"| translations
    translations -->|"returns"| translatedText
```

Real examples from the codebase include error messages in `Sidebar` component and toast notifications throughout the application. The translation function supports parameter substitution by replacing `{paramName}` placeholders with values from the provided parameters object.

Sources:
- [renderer/components/sidebar/index.tsx:66]()
- [renderer/components/sidebar/index.tsx:188-192]()
- [renderer/atoms/translations-atom.ts:72-87]()
- [renderer/atoms/translations-atom.ts:82-85]()

## Type Safety

The system ensures type safety for translation keys through TypeScript:

1. Translation files are imported and typed as `Translations`
2. A `NestedKeyOf<Translations>` type creates all possible valid key paths
3. The translation function requires keys to match this type

```mermaid
flowchart TD
    A["Translations type<br>(based on en.json)"] -->|"Used to define"| B["NestedKeyOf<Translations> type"]
    B -->|"Constrains"| C["t() function parameter"]
    D["Component code"] -->|"Uses"| C
    C -->|"Type checking at<br>compile time"| E["Valid translation keys only"]
```

This type system prevents errors from using invalid translation keys by providing compile-time checking. The `NestedKeyOf` type recursively generates all possible dot-notation paths through the translation object.

Sources:
- [renderer/atoms/translations-atom.ts:20-48]()
- [renderer/atoms/translations-atom.ts:42-48]()

## Translation Flow

When a component needs to display translated text, the following process occurs:

```mermaid
sequenceDiagram
    participant Component
    participant useTranslation as "useTranslation Hook"
    participant t as "t() function"
    participant translationAtom
    participant getNestedTranslation
    participant translations as "translations[locale]"
    
    Component->>useTranslation: Call hook
    useTranslation->>translationAtom: Get translation function
    translationAtom-->>useTranslation: Return t() function
    useTranslation-->>Component: Return t() function
    Component->>t: t("SETTINGS.LANGUAGE.TITLE")
    t->>translationAtom: Get current locale
    translationAtom->>translations: Access translations for locale
    t->>getNestedTranslation: Resolve nested key
    getNestedTranslation->>translations: Navigate object structure
    translations-->>getNestedTranslation: Return value
    getNestedTranslation-->>t: Return translated string
    t-->>Component: Display translated text
```

The translation function also supports parameter substitution, replacing placeholders like `{name}` with values from the provided parameters object.

Sources:
- [renderer/atoms/translations-atom.ts:72-87]()
- [renderer/atoms/translations-atom.ts:51-66]()
- [renderer/atoms/translations-atom.ts:82-85]()

## Adding a New Language

To add support for a new language (e.g., Italian):

1. **Create translation file**: `renderer/locales/it.json` following the structure of `en.json`
2. **Update translations-atom.ts**:
   - Add import: `import it from "../locales/it.json";`
   - Add to `Locales` type: `"ar" | "en" | ... | "it"`
   - Add to `translations` object: `{ ar, en, ..., it }`
3. **Update language-switcher.tsx**:
   - Add to `locales` object: `it: "Italiano"`

**New Language Integration Steps**

```mermaid
flowchart TD
    subgraph "Step 1: Create Translation File"
        createFile["renderer/locales/it.json"]
        copyStructure["Copy structure from en.json"]
        translateValues["Translate all values to Italian"]
    end
    
    subgraph "Step 2: Update translations-atom.ts"
        addImport["Add: import it from '../locales/it.json'"]
        updateType["Update Locales type: 'ar' | 'en' | ... | 'it'"]
        updateObject["Add to translations object: { ar, en, ..., it }"]
    end
    
    subgraph "Step 3: Update language-switcher.tsx"
        addToLocales["Add to locales: it: 'Italiano'"]
    end
    
    subgraph "Result"
        available["Language available in UI"]
        selectable["Appears in language dropdown"]
        persistent["Selection persisted in localStorage"]
    end
    
    createFile --> copyStructure
    copyStructure --> translateValues
    translateValues --> addImport
    
    addImport --> updateType
    updateType --> updateObject
    updateObject --> addToLocales
    
    addToLocales --> available
    available --> selectable
    selectable --> persistent
```

The new language will automatically be available in the `LanguageSwitcher` dropdown and properly typed throughout the application.

Sources:
- [renderer/atoms/translations-atom.ts:2-16]()
- [renderer/atoms/translations-atom.ts:21]()
- [renderer/atoms/translations-atom.ts:23-39]()
- [renderer/components/sidebar/settings-tab/language-switcher.tsx:4-20]()

## Language Persistence

The system uses `atomWithStorage` from Jotai to persist the user's language preference in localStorage, ensuring that the selected language is remembered between sessions:

```typescript
export const localeAtom = atomWithStorage<Locales>("language", "en");
```

This creates an atom that reads its initial value from localStorage (using the key "language") and defaults to "en" if no value is found. Any updates to this atom are automatically persisted to localStorage.

Sources:
- [renderer/atoms/translations-atom.ts:69]()
- [renderer/atoms/translations-atom.ts:17]()

## Example: Language Switching Flow

When a user changes the application language, the following sequence occurs:

```mermaid
sequenceDiagram
    participant User
    participant LanguageSwitcher
    participant localeAtom
    participant localStorage
    participant translationAtom
    participant UI
    
    User->>LanguageSwitcher: Selects new language
    LanguageSwitcher->>localeAtom: setLocale(newLanguage)
    localeAtom->>localStorage: Save preference
    localeAtom-->>translationAtom: Trigger recomputation
    translationAtom-->>UI: Update with new translations
    UI-->>User: Display UI in new language
```

Sources:
- [renderer/components/sidebar/settings-tab/language-switcher.tsx:36]()
- [renderer/atoms/translations-atom.ts:69]()

By using this internationalization system, Upscayl provides a consistent user experience across multiple languages while maintaining type safety and performance.

---

# Page: Notifications and Feedback

# Notifications and Feedback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [renderer/components/ui/toast.tsx](renderer/components/ui/toast.tsx)
- [renderer/components/ui/toaster.tsx](renderer/components/ui/toaster.tsx)
- [renderer/components/ui/use-toast.ts](renderer/components/ui/use-toast.ts)
- [renderer/public/Upscayl New Page.png](renderer/public/Upscayl New Page.png)

</details>



This document covers the user feedback mechanisms in Upscayl, including the toast notification system, progress indicators, and error handling. These systems provide immediate visual feedback to users during image processing operations and general application interactions.

For information about styling and theming of these UI components, see [Styling and Theming](#4.2). For details about the main UI components that display this feedback, see [Main UI Components](#4.1).

## Toast Notification System

Upscayl implements a sophisticated toast notification system using Radix UI primitives with custom state management. The system is designed to provide non-intrusive feedback to users about application status, errors, and operation results.

### Core Components Architecture

```mermaid
graph TB
    subgraph "Toast System Components"
        ToastProvider["ToastProvider<br/>@radix-ui/react-toast"]
        ToastViewport["ToastViewport<br/>Fixed positioning container"]
        Toast["Toast<br/>Individual notification"]
        ToastTitle["ToastTitle<br/>Notification heading"]
        ToastDescription["ToastDescription<br/>Notification content"]
        ToastClose["ToastClose<br/>Dismiss button"]
        ToastAction["ToastAction<br/>Action button"]
    end
    
    subgraph "State Management"
        useToast["useToast()<br/>Custom hook"]
        toastState["Toast State<br/>Reducer pattern"]
        memoryState["memoryState<br/>Global state"]
        listeners["listeners[]<br/>State subscribers"]
    end
    
    subgraph "Application Integration"
        Toaster["Toaster<br/>Main component"]
        AppRoot["App Root<br/>Provider wrapper"]
    end
    
    ToastProvider --> Toast
    Toast --> ToastTitle
    Toast --> ToastDescription
    Toast --> ToastClose
    Toast --> ToastAction
    
    useToast --> toastState
    toastState --> memoryState
    memoryState --> listeners
    
    Toaster --> ToastProvider
    Toaster --> useToast
    AppRoot --> Toaster
    
    ToastViewport --> Toast
```

Sources: [renderer/components/ui/toast.tsx:1-127](), [renderer/components/ui/toaster.tsx:1-33](), [renderer/components/ui/use-toast.ts:1-192]()

### Toast State Management

The toast system uses a custom reducer-based state management approach with the following key characteristics:

| Feature | Implementation | Value |
|---------|---------------|-------|
| **Toast Limit** | `TOAST_LIMIT` | 1 notification at a time |
| **Removal Delay** | `TOAST_REMOVE_DELAY` | 1,000,000ms (persistent) |
| **State Pattern** | Reducer with actions | ADD, UPDATE, DISMISS, REMOVE |
| **ID Generation** | Incremental counter | Thread-safe counting |

The state management follows this flow:

```mermaid
stateDiagram-v2
    [*] --> EmptyState: "Initial state"
    EmptyState --> ToastAdded: "toast() called"
    ToastAdded --> ToastUpdated: "update() called"
    ToastAdded --> ToastDismissed: "dismiss() called"
    ToastUpdated --> ToastDismissed: "dismiss() called"
    ToastDismissed --> ToastRemoved: "After TOAST_REMOVE_DELAY"
    ToastRemoved --> EmptyState: "State cleanup"
    
    note right of ToastAdded: "open: true, id generated"
    note right of ToastDismissed: "open: false, queued for removal"
    note right of ToastRemoved: "Removed from state.toasts[]"
```

Sources: [renderer/components/ui/use-toast.ts:75-128](), [renderer/components/ui/use-toast.ts:9-10]()

### Toast Variants and Styling

The toast system supports multiple visual variants through the `toastVariants` configuration:

```mermaid
graph LR
    subgraph "Toast Variants"
        Default["default<br/>border bg-background text-foreground"]
        Destructive["destructive<br/>border-destructive bg-destructive"]
    end
    
    subgraph "Animation States"
        StateOpen["data-state=open<br/>slide-in animation"]
        StateClosed["data-state=closed<br/>slide-out animation"]
        SwipeMove["data-swipe=move<br/>gesture handling"]
        SwipeEnd["data-swipe=end<br/>dismiss gesture"]
    end
    
    Default --> StateOpen
    Destructive --> StateOpen
    StateOpen --> StateClosed
    StateClosed --> SwipeMove
    SwipeMove --> SwipeEnd
```

Sources: [renderer/components/ui/toast.tsx:25-39]()

## Progress Feedback Integration

While the specific progress indicator implementations are handled by other UI components, the toast system provides a foundation for progress-related notifications during image upscaling operations.

### Progress Update Flow

```mermaid
sequenceDiagram
    participant MainProcess as "Main Process<br/>Electron"
    participant IPC as "IPC Channel<br/>UPSCAYL_PROGRESS"
    participant Renderer as "Renderer Process<br/>React"
    participant ToastSystem as "Toast System<br/>useToast()"
    participant UI as "UI Components<br/>Progress Display"
    
    MainProcess->>IPC: "Progress data from upscayl-bin"
    IPC->>Renderer: "Progress event"
    Renderer->>UI: "Update progress atoms"
    
    Note over Renderer,ToastSystem: "Error conditions"
    Renderer->>ToastSystem: "toast({ variant: 'destructive' })"
    ToastSystem->>UI: "Error notification display"
    
    Note over Renderer,ToastSystem: "Completion feedback"
    Renderer->>ToastSystem: "toast({ title: 'Processing Complete' })"
    ToastSystem->>UI: "Success notification display"
```

Sources: [renderer/components/ui/use-toast.ts:143-170]()

## Error Handling and User Feedback

The notification system provides standardized error reporting mechanisms that integrate with the application's error handling patterns.

### Error Feedback Patterns

| Error Type | Toast Configuration | User Action |
|------------|-------------------|-------------|
| **Processing Errors** | `variant: "destructive"` | Retry operation |
| **File System Errors** | `variant: "destructive"` | Check permissions |
| **GPU/Hardware Errors** | `variant: "destructive"` | Check hardware |
| **Network Errors** | `variant: "default"` | Retry connection |

### Bug Report Integration

The application's feedback system is designed to work with the structured bug reporting template:

```mermaid
graph TB
    subgraph "User Error Experience"
        ErrorOccurs["Error Occurs<br/>Processing failure"]
        ToastShown["Toast Notification<br/>Error details displayed"]
        UserAction["User Decision<br/>Retry or report"]
    end
    
    subgraph "Bug Report Template"
        BugTemplate["bug_report.yml<br/>Structured template"]
        RequiredFields["Required Fields<br/>Version, Platform, GPU, Logs"]
        Validation["Form Validation<br/>Checklist completion"]
    end
    
    subgraph "Feedback Loop"
        LogCollection["Log Collection<br/>Error context"]
        IssueCreation["GitHub Issue<br/>Automatic template"]
        DeveloperTriage["Developer Response<br/>Issue resolution"]
    end
    
    ErrorOccurs --> ToastShown
    ToastShown --> UserAction
    UserAction --> BugTemplate
    BugTemplate --> RequiredFields
    RequiredFields --> Validation
    Validation --> LogCollection
    LogCollection --> IssueCreation
    IssueCreation --> DeveloperTriage
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-78]()

## Implementation Details

### Toast Hook Usage Pattern

The `useToast` hook provides a React-friendly interface for triggering notifications:

```typescript
// Basic usage pattern from the codebase
const { toast } = useToast();

// Success notification
toast({
  title: "Processing Complete",
  description: "Image upscaled successfully"
});

// Error notification  
toast({
  variant: "destructive",
  title: "Processing Failed",
  description: "Check logs for details"
});
```

### Component Integration

The toast system integrates with the application through the `Toaster` component:

```mermaid
graph TB
    subgraph "Application Root"
        App["App Component<br/>_app.tsx"]
        ToasterComponent["Toaster<br/>Global notification container"]
    end
    
    subgraph "Toast Infrastructure"
        ToastProvider2["ToastProvider<br/>Context provider"]
        ToastViewport2["ToastViewport<br/>Positioned container"]
        ToastMap["toasts.map()<br/>Render active toasts"]
    end
    
    subgraph "Individual Toast"
        ToastElement["Toast Element<br/>Individual notification"]
        ToastContent["Toast Content<br/>Title + Description"]
        ToastControls["Toast Controls<br/>Action + Close"]
    end
    
    App --> ToasterComponent
    ToasterComponent --> ToastProvider2
    ToastProvider2 --> ToastViewport2
    ToastViewport2 --> ToastMap
    ToastMap --> ToastElement
    ToastElement --> ToastContent
    ToastElement --> ToastControls
```

Sources: [renderer/components/ui/toaster.tsx:11-32]()

### Configuration Constants

The toast system behavior is controlled by key constants:

- **TOAST_LIMIT**: Set to `1` to prevent notification overflow
- **TOAST_REMOVE_DELAY**: Set to `1000000` (1000 seconds) for persistent notifications
- **Positioning**: Fixed viewport at top on mobile, bottom-right on desktop

Sources: [renderer/components/ui/use-toast.ts:9-10](), [renderer/components/ui/toast.tsx:16-21]()

This notification system provides a robust foundation for user feedback throughout the Upscayl application, ensuring users receive appropriate visual feedback for all application states and operations.

---

# Page: Platform Support

# Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [download.jpg](download.jpg)
- [resources/linux/bin/upscayl-bin](resources/linux/bin/upscayl-bin)
- [resources/mac/bin/upscayl-bin](resources/mac/bin/upscayl-bin)
- [resources/win/bin/upscayl-bin.exe](resources/win/bin/upscayl-bin.exe)
- [resources/win/bin/vcomp140.dll](resources/win/bin/vcomp140.dll)
- [resources/win/bin/vcomp140d.dll](resources/win/bin/vcomp140d.dll)
- [screen1.png](screen1.png)
- [update_upscayl_ncnn_binaries.sh](update_upscayl_ncnn_binaries.sh)

</details>



This document covers Upscayl's cross-platform architecture, build system, and platform-specific implementations. It details how the application supports Windows, macOS, and Linux through automated builds, platform-specific binary distribution, and multiple packaging formats.

For information about the overall application architecture, see [Application Architecture](#2). For details about the build and deployment processes, see [Build and Deployment](#6).

## Supported Platforms Overview

Upscayl provides native support for three major desktop platforms through a combination of Electron's cross-platform capabilities and platform-specific AI processing binaries.

```mermaid
graph TB
    subgraph "Platform Support Architecture"
        ELECTRON["Electron App<br/>Cross-platform UI"]
        
        subgraph "Platform Binaries"
            LINUX_BIN["upscayl-bin<br/>Linux x64"]
            MAC_BIN["upscayl-bin<br/>macOS Universal"]
            WIN_BIN["upscayl-bin.exe<br/>Windows x64"]
            WIN_DEPS["vcomp140.dll<br/>vcomp140d.dll"]
        end
        
        subgraph "Distribution Formats"
            LINUX_DIST["AppImage<br/>Flatpak<br/>deb/rpm"]
            MAC_DIST["dmg<br/>Mac App Store"]
            WIN_DIST["exe Installer<br/>Portable"]
        end
        
        ELECTRON --> LINUX_BIN
        ELECTRON --> MAC_BIN
        ELECTRON --> WIN_BIN
        WIN_BIN --> WIN_DEPS
        
        LINUX_BIN --> LINUX_DIST
        MAC_BIN --> MAC_DIST
        WIN_BIN --> WIN_DIST
    end
```

**Sources:** [.github/workflows/main.yml:11-69](), [resources/linux/bin/upscayl-bin](), [resources/mac/bin/upscayl-bin](), [resources/win/bin/upscayl-bin.exe]()

## Build System Architecture

The platform support is orchestrated through GitHub Actions workflows that handle cross-platform builds, dependency management, and distribution packaging.

```mermaid
graph LR
    subgraph "GitHub Actions Workflow"
        TRIGGER["Git Tag v*<br/>workflow_dispatch"]
        
        subgraph "Parallel Build Jobs"
            UBUNTU["ubuntu-20.04<br/>Linux Build"]
            MACOS["macos-13<br/>macOS Build"]  
            WINDOWS["windows-latest<br/>Windows Build"]
        end
        
        subgraph "Platform Dependencies"
            SHARP_LINUX["Sharp x64 glibc<br/>SHARP_IGNORE_GLOBAL_LIBVIPS=1"]
            SHARP_MAC["Sharp darwin x64/arm64<br/>Universal Binary"]
            SHARP_WIN["Sharp Windows<br/>Standard Build"]
        end
        
        subgraph "Build Outputs"
            LINUX_ARTIFACTS["Linux AppImage<br/>deb/rpm packages"]
            MAC_ARTIFACTS["macOS dmg<br/>Mac App Store build"]
            WIN_ARTIFACTS["Windows exe<br/>Portable build"]
        end
    end
    
    TRIGGER --> UBUNTU
    TRIGGER --> MACOS
    TRIGGER --> WINDOWS
    
    UBUNTU --> SHARP_LINUX
    MACOS --> SHARP_MAC
    WINDOWS --> SHARP_WIN
    
    SHARP_LINUX --> LINUX_ARTIFACTS
    SHARP_MAC --> MAC_ARTIFACTS
    SHARP_WIN --> WIN_ARTIFACTS
```

**Sources:** [.github/workflows/main.yml:4-8](), [.github/workflows/main.yml:11-28](), [.github/workflows/main.yml:30-52](), [.github/workflows/main.yml:54-68]()

### Platform-Specific Build Configuration

Each platform requires specific build configurations and dependencies:

| Platform | Runner | Node Version | Special Dependencies | Build Command |
|----------|---------|--------------|---------------------|---------------|
| Linux | `ubuntu-20.04` | 18 | `elfutils`, `rpm`, `node-gyp` | `npm run publish-linux-app` |
| macOS | `macos-13` | 18 | Code signing certificates, provisioning profile | `npm run publish-mac-universal-app` |
| Windows | `windows-latest` | 18 | None | `npm run publish-win-app` |

**Sources:** [.github/workflows/main.yml:12-13](), [.github/workflows/main.yml:31-32](), [.github/workflows/main.yml:55-56]()

## Platform-Specific Binary Management

The core AI processing functionality relies on platform-specific `upscayl-ncnn` binaries that are distributed through the `upscayl-ncnn` repository and integrated into the main application.

```mermaid
graph TB
    subgraph "Binary Distribution System"
        NCNN_REPO["upscayl-ncnn Repository<br/>GitHub Releases"]
        
        subgraph "Update Script Process"
            FETCH_API["curl GitHub API<br/>releases/latest"]
            DOWNLOAD["Download ZIP assets<br/>browser_download_url"]
            EXTRACT["Extract to extracted_files/"]
            ORGANIZE["Move to platform folders"]
        end
        
        subgraph "Platform Binaries"
            LINUX_PATH["resources/linux/bin/<br/>upscayl-bin"]
            MAC_PATH["resources/mac/bin/<br/>upscayl-bin"]  
            WIN_PATH["resources/win/bin/<br/>upscayl-bin.exe<br/>vcomp140.dll<br/>vcomp140d.dll"]
        end
        
        subgraph "Application Integration"
            SPAWN_PROCESS["spawn-upscayl.ts<br/>Process Spawning"]
            BINARY_SELECTION["Platform Detection<br/>Binary Selection"]
        end
    end
    
    NCNN_REPO --> FETCH_API
    FETCH_API --> DOWNLOAD
    DOWNLOAD --> EXTRACT
    EXTRACT --> ORGANIZE
    
    ORGANIZE --> LINUX_PATH
    ORGANIZE --> MAC_PATH
    ORGANIZE --> WIN_PATH
    
    LINUX_PATH --> BINARY_SELECTION
    MAC_PATH --> BINARY_SELECTION
    WIN_PATH --> BINARY_SELECTION
    
    BINARY_SELECTION --> SPAWN_PROCESS
```

**Sources:** [update_upscayl_ncnn_binaries.sh:3-11](), [update_upscayl_ncnn_binaries.sh:20-35]()

### Binary Update Automation

The `update_upscayl_ncnn_binaries.sh` script automates the process of fetching and organizing platform-specific binaries:

```bash
# Fetch latest release assets
assets_url=$(curl -s https://api.github.com/repos/upscayl/upscayl-ncnn/releases/latest | jq -r '.assets_url')

# Download and extract platform-specific binaries
curl -s $assets_url | jq -r '.[] | .browser_download_url' | while read -r download_url; do
    filename=$(basename $download_url)
    curl -LO $download_url
done
```

**Sources:** [update_upscayl_ncnn_binaries.sh:4](), [update_upscayl_ncnn_binaries.sh:7-11]()

## Windows-Specific Dependencies

Windows builds require additional Visual C++ runtime libraries for the `upscayl-ncnn` binary to function properly:

| File | Purpose | Location |
|------|---------|----------|
| `vcomp140.dll` | Visual C++ OpenMP Runtime (Release) | `resources/win/bin/` |
| `vcomp140d.dll` | Visual C++ OpenMP Runtime (Debug) | `resources/win/bin/` |
| `upscayl-bin.exe` | Main AI processing binary | `resources/win/bin/` |

These dependencies are automatically included during the binary update process and packaged with Windows distributions.

**Sources:** [update_upscayl_ncnn_binaries.sh:31-32](), [resources/win/bin/vcomp140.dll](), [resources/win/bin/vcomp140d.dll]()

## Build Environment Configuration

### Linux Build Environment

The Linux build process includes specific configurations for Sharp image processing library and package generation:

```bash
sudo apt-get install elfutils -y
sudo apt install rpm
npm install -g node-gyp
SHARP_IGNORE_GLOBAL_LIBVIPS=1 npm install --arch=x64 --platform=linux --libc=glibc --build-from-source sharp
```

**Sources:** [.github/workflows/main.yml:22-27]()

### macOS Build Environment

macOS builds require code signing and notarization with specific environment variables:

- `CSC_KEY_PASSWORD`: Code signing certificate password
- `CSC_LINK`: Code signing certificate
- `APPLEID`: Apple Developer ID
- `APPLEIDPASS`: App-specific password
- `TEAMID`: Apple Developer Team ID
- `PROVISION_PROFILE`: Provisioning profile for Mac App Store

**Sources:** [.github/workflows/main.yml:32-39](), [.github/workflows/main.yml:49]()

### Windows Build Environment

Windows builds use the standard Node.js environment without additional system dependencies, relying on the bundled Visual C++ runtime libraries.

**Sources:** [.github/workflows/main.yml:64-68]()

## Distribution Integration

The platform support system integrates with various distribution mechanisms to deliver the application across different platforms and package managers. Each platform supports multiple distribution formats to accommodate different user preferences and system requirements.

**Sources:** [.github/workflows/main.yml:28](), [.github/workflows/main.yml:52](), [.github/workflows/main.yml:68]()

---

# Page: Windows Support

# Windows Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [download.jpg](download.jpg)
- [resources/linux/bin/upscayl-bin](resources/linux/bin/upscayl-bin)
- [resources/mac/bin/upscayl-bin](resources/mac/bin/upscayl-bin)
- [resources/win/bin/upscayl-bin.exe](resources/win/bin/upscayl-bin.exe)
- [resources/win/bin/vcomp140.dll](resources/win/bin/vcomp140.dll)
- [resources/win/bin/vcomp140d.dll](resources/win/bin/vcomp140d.dll)
- [screen1.png](screen1.png)
- [update_upscayl_ncnn_binaries.sh](update_upscayl_ncnn_binaries.sh)

</details>



This document covers Windows-specific implementation details for Upscayl, including the build process, binary distribution, and platform-specific dependencies. For general platform support information, see [Platform Support](#5). For build and deployment processes across all platforms, see [Build and Deployment](#6).

## Overview

Upscayl provides native Windows support through a dedicated build pipeline that produces Windows executables and manages platform-specific dependencies. The Windows implementation includes the main `upscayl-bin.exe` executable and required Visual C++ runtime libraries for optimal performance on Windows systems.

## Windows Build Pipeline

The Windows build process is automated through GitHub Actions and produces platform-specific binaries that are distributed through multiple channels.

### CI/CD Build Process

```mermaid
flowchart TD
    A["GitHub Tag Push"] --> B["windows-latest Runner"]
    B --> C["Setup Node.js 18"]
    C --> D["npm install"]
    D --> E["npm run publish-win-app"]
    E --> F["Electron Builder"]
    F --> G["Windows Executable"]
    G --> H["GitHub Release"]
    
    E --> I["Package Resources"]
    I --> J["resources/win/bin/"]
    J --> K["upscayl-bin.exe"]
    J --> L["vcomp140.dll"]
    J --> M["vcomp140d.dll"]
```

**Windows Build Workflow**

The Windows build is triggered when tags matching `v*` are pushed to the repository. The process runs on `windows-latest` GitHub runners and uses the `GH_TOKEN` environment variable for authentication during publishing.

Sources: [.github/workflows/main.yml:54-68]()

### Build Configuration

The Windows build process uses Electron Builder to package the application with Windows-specific configurations:

| Component | Description | Location |
|-----------|-------------|----------|
| `upscayl-bin.exe` | Main Windows executable for AI processing | `resources/win/bin/upscayl-bin.exe` |
| `vcomp140.dll` | Visual C++ OpenMP runtime library | `resources/win/bin/vcomp140.dll` |
| `vcomp140d.dll` | Debug version of OpenMP runtime | `resources/win/bin/vcomp140d.dll` |

Sources: [.github/workflows/main.yml:54-68](), [update_upscayl_ncnn_binaries.sh:29-33]()

## Windows Binary Management

Upscayl uses a sophisticated binary distribution system that automatically downloads and manages platform-specific executables from the `upscayl-ncnn` repository.

### Binary Update Process

```mermaid
flowchart LR
    A["GitHub API"] --> B["upscayl-ncnn/releases/latest"]
    B --> C["assets_url"]
    C --> D["Download ZIP Files"]
    D --> E["Extract Archives"]
    E --> F["Platform Detection"]
    F --> G["Windows Files"]
    G --> H["upscayl-bin.exe"]
    G --> I["vcomp140.dll"]
    G --> J["vcomp140d.dll"]
    H --> K["resources/win/bin/"]
    I --> K
    J --> K
```

**Binary Distribution System**

The `update_upscayl_ncnn_binaries.sh` script automatically fetches the latest Windows binaries and their dependencies, ensuring the Windows build always uses the most recent AI processing engine.

Sources: [update_upscayl_ncnn_binaries.sh:1-43]()

### Platform-Specific Dependencies

Windows builds require additional runtime libraries that are not needed on other platforms:

```mermaid
graph TB
    A["upscayl-bin.exe"] --> B["Main AI Processing Engine"]
    A --> C["vcomp140.dll"]
    A --> D["vcomp140d.dll"]
    
    C --> E["Visual C++ OpenMP Runtime"]
    D --> F["Debug OpenMP Runtime"]
    
    E --> G["Parallel Processing Support"]
    F --> H["Development/Debug Support"]
```

**Windows Dependency Structure**

The Windows implementation includes OpenMP runtime libraries (`vcomp140.dll` and `vcomp140d.dll`) to support parallel processing capabilities of the AI upscaling engine. These libraries are automatically included in the Windows distribution but not required for other platforms.

Sources: [update_upscayl_ncnn_binaries.sh:31-32]()

## Binary Architecture

The Windows executable is a compiled binary that interfaces with the Electron main process to provide AI image upscaling functionality.

### File Structure

| File | Size | Purpose |
|------|------|---------|
| `upscayl-bin.exe` | ~6.6MB | Main processing executable |
| `vcomp140.dll` | ~195KB | OpenMP runtime library |
| `vcomp140d.dll` | ~220KB | Debug OpenMP runtime |

The Windows executable uses the PE (Portable Executable) format and includes embedded dependencies for AI processing operations.

Sources: [resources/win/bin/upscayl-bin.exe:1-3](), [resources/win/bin/vcomp140.dll:1-3](), [resources/win/bin/vcomp140d.dll:1-3]()

## Integration with Main Application

The Windows binaries are integrated into the main Electron application through the same cross-platform interface used for Linux and macOS builds, ensuring consistent behavior across all supported platforms.

### Process Communication

```mermaid
sequenceDiagram
    participant E as "Electron Main Process"
    participant W as "upscayl-bin.exe"
    participant D as "vcomp140.dll"
    
    E->>W: "Spawn Process with Arguments"
    W->>D: "Load OpenMP Runtime"
    D->>W: "Initialize Parallel Processing"
    W->>E: "Progress Updates via stderr"
    W->>E: "Completion Signal"
    E->>W: "Process Termination"
```

**Windows Process Communication Flow**

The Windows executable communicates with the main Electron process using the same IPC mechanisms as other platforms, ensuring platform-agnostic operation from the application's perspective.

Sources: [.github/workflows/main.yml:54-68](), [update_upscayl_ncnn_binaries.sh:29-33]()

---

# Page: macOS Support

# macOS Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.prettierignore](.prettierignore)
- [common/feature-flags.ts](common/feature-flags.ts)
- [mas.json](mas.json)
- [renderer/components/main-content/onboarding-dialog.tsx](renderer/components/main-content/onboarding-dialog.tsx)
- [resources/entitlements.mac.plist](resources/entitlements.mac.plist)
- [resources/entitlements.mas.inherit.plist](resources/entitlements.mas.inherit.plist)
- [resources/entitlements.mas.plist](resources/entitlements.mas.plist)
- [resources/icons/128x128.png](resources/icons/128x128.png)
- [resources/icons/512x512.png](resources/icons/512x512.png)
- [resources/models/high-fidelity-4x.bin](resources/models/high-fidelity-4x.bin)
- [resources/models/high-fidelity-4x.param](resources/models/high-fidelity-4x.param)

</details>



This document covers Upscayl's macOS platform implementation, including build configurations, entitlements, code signing, and distribution through both direct download and the Mac App Store. For Windows-specific features, see [Windows Support](#5.1). For Linux distribution methods, see [Linux Support](#5.3).

## Build Configuration

Upscayl supports two distinct macOS build targets: standard macOS distribution and Mac App Store (MAS) builds, each with different configurations and requirements.

### Mac App Store Configuration

The primary MAS configuration is defined in `mas.json`, which specifies build parameters, entitlements, and packaging requirements for App Store distribution.

```mermaid
graph TB
    subgraph "Build Configuration"
        MAS_JSON["mas.json"]
        ENTITLEMENTS_MAS["entitlements.mas.plist"]
        ENTITLEMENTS_INHERIT["entitlements.mas.inherit.plist"]
        FEATURE_FLAGS["feature-flags.ts"]
    end
    
    subgraph "Build Targets"
        MAS_BUILD["Mac App Store Build"]
        MAC_BUILD["Standard macOS Build"]
    end
    
    subgraph "Configuration Properties"
        APP_ID["org.upscayl.Upscayl"]
        BUILD_VERSION["buildVersion"]
        HARDENED_RUNTIME["hardenedRuntime"]
        GATEKEEPER["gatekeeperAssess"]
    end
    
    MAS_JSON --> MAS_BUILD
    MAS_JSON --> MAC_BUILD
    MAS_JSON --> APP_ID
    MAS_JSON --> BUILD_VERSION
    
    ENTITLEMENTS_MAS --> MAS_BUILD
    ENTITLEMENTS_INHERIT --> MAS_BUILD
    FEATURE_FLAGS --> MAS_BUILD
    
    MAC_BUILD --> HARDENED_RUNTIME
    MAC_BUILD --> GATEKEEPER
```

**Sources:** [mas.json:1-52](), [common/feature-flags.ts:1-10]()

### Build Properties and Requirements

| Property | MAS Value | Standard macOS Value | Purpose |
|----------|-----------|---------------------|---------|
| `hardenedRuntime` | `false` | `true` | Runtime security enforcement |
| `gatekeeperAssess` | `false` | `false` | Gatekeeper validation bypass |
| `minimumSystemVersion` | Not set | `"12.0.0"` | Minimum macOS version requirement |
| `type` | `"distribution"` | `"distribution"` | Certificate type for signing |
| `category` | `"public.app-category.photography"` | `"public.app-category.photography"` | App Store category |

**Sources:** [mas.json:20-50]()

## Entitlements System

macOS builds require specific entitlements to access system resources and maintain sandboxing compliance, particularly for Mac App Store distribution.

### Mac App Store Entitlements

```mermaid
graph TB
    subgraph "App Sandbox Entitlements"
        SANDBOX["com.apple.security.app-sandbox"]
        INHERIT["com.apple.security.inherit"]
        USER_FILES["com.apple.security.files.user-selected.read-write"]
        BOOKMARKS_DOC["com.apple.security.files.bookmarks.document-scope"]
        BOOKMARKS_APP["com.apple.security.files.bookmarks.app-scope"]
    end
    
    subgraph "Runtime Entitlements"
        JIT["com.apple.security.cs.allow-jit"]
        UNSIGNED_MEM["com.apple.security.cs.allow-unsigned-executable-memory"]
        DISABLE_LIB["com.apple.security.cs.disable-library-validation"]
        DYLD_ENV["com.apple.security.cs.allow-dyld-environment-variables"]
    end
    
    subgraph "Network & Team"
        NETWORK["com.apple.security.network.client"]
        APP_GROUPS["com.apple.security.application-groups"]
        TEAM_ID["com.apple.developer.team-identifier"]
        APP_IDENTIFIER["com.apple.application-identifier"]
    end
    
    SANDBOX --> USER_FILES
    SANDBOX --> BOOKMARKS_DOC
    SANDBOX --> BOOKMARKS_APP
    
    JIT --> UNSIGNED_MEM
    JIT --> DISABLE_LIB
    
    TEAM_ID --> APP_IDENTIFIER
    APP_GROUPS --> TEAM_ID
```

**Sources:** [resources/entitlements.mas.plist:1-34](), [resources/entitlements.mas.inherit.plist:1-11]()

### Standard macOS Entitlements

For non-App Store distributions, the entitlement set is more permissive and includes additional development capabilities:

- `com.apple.security.automation.apple-events` - AppleScript automation
- `com.apple.security.cs.debugger` - Debugging capabilities  
- `com.apple.security.network.server` - Network server functionality

**Sources:** [resources/entitlements.mac.plist:1-26]()

## Code Signing and Notarization

The macOS build process incorporates automatic code signing and notarization for distribution outside the App Store.

```mermaid
sequenceDiagram
    participant BUILD as "Build Process"
    participant SIGN as "Code Signing"
    participant NOTARIZE as "Notarization Script"
    participant APPLE as "Apple Services"
    
    BUILD->>SIGN: "Execute afterSign hook"
    SIGN->>NOTARIZE: "notarize.js"
    NOTARIZE->>APPLE: "Submit for notarization"
    APPLE->>NOTARIZE: "Notarization ticket"
    NOTARIZE->>SIGN: "Staple ticket to app"
    SIGN->>BUILD: "Signed & notarized app"
```

**Sources:** [mas.json:4]()

## Feature Flags and Platform Detection

macOS-specific functionality is controlled through feature flags that enable or disable certain capabilities based on the build target.

```mermaid
graph LR
    subgraph "Feature Flags"
        APP_STORE_BUILD["APP_STORE_BUILD: false"]
        SHOW_CLOUD_INFO["SHOW_UPSCAYL_CLOUD_INFO: false"]
    end
    
    subgraph "Platform Detection"
        ONBOARDING["OnboardingDialog"]
        AUTO_UPDATE["autoUpdateAtom"]
        CONTRIBUTION["enableContributionAtom"]
    end
    
    APP_STORE_BUILD --> ONBOARDING
    APP_STORE_BUILD --> AUTO_UPDATE
    SHOW_CLOUD_INFO --> CONTRIBUTION
```

**Sources:** [common/feature-flags.ts:1-10](), [renderer/components/main-content/onboarding-dialog.tsx:66-74]()

## Resource Bundling and Distribution

macOS builds include platform-specific binaries and models that are bundled as extra files during the build process.

### Resource Structure

| Resource Type | Source Path | Target Path | Purpose |
|---------------|-------------|-------------|---------|
| Platform Binaries | `resources/${os}/bin` | `resources/bin` | upscayl-ncnn executables |
| AI Models | `resources/models` | `resources/models` | Real-ESRGAN model files |
| Sharp Dependencies | `node_modules/sharp/**/*` | Unpacked | Image processing library |
| IMG Dependencies | `node_modules/@img/**/*` | Unpacked | Additional image utilities |

**Sources:** [mas.json:7-19]()

## App Store Compliance

Mac App Store builds require specific configurations to pass App Store review and maintain compliance with Apple's guidelines.

```mermaid
graph TB
    subgraph "Compliance Requirements"
        SANDBOX_ENABLE["App Sandbox Enabled"]
        FILE_ACCESS["User-Selected File Access Only"]
        NETWORK_CLIENT["Network Client Access"]
        NO_PRIVILEGED["No Privileged Operations"]
    end
    
    subgraph "Technical Implementation"
        ENTITLEMENTS["entitlements.mas.plist"]
        TEAM_CERT["Team Certificate"]
        PROVISION_PROFILE["Provisioning Profile"]
        APP_GROUPS["Application Groups"]
    end
    
    SANDBOX_ENABLE --> FILE_ACCESS
    FILE_ACCESS --> ENTITLEMENTS
    NETWORK_CLIENT --> ENTITLEMENTS
    
    TEAM_CERT --> PROVISION_PROFILE
    PROVISION_PROFILE --> APP_GROUPS
    APP_GROUPS --> ENTITLEMENTS
```

**Sources:** [resources/entitlements.mas.plist:5-33]()

## Universal Binary Support

The macOS build configuration supports universal binaries for both Intel and Apple Silicon Macs through the build target specification.

```mermaid
graph LR
    subgraph "Architecture Support"
        UNIVERSAL["Universal Binary"]
        INTEL["x64 Architecture"]
        APPLE_SILICON["arm64 Architecture"]
    end
    
    subgraph "Build Configuration"
        TARGET_MAS["mas target"]
        ARCH_UNIVERSAL["arch: ['universal']"]
        X64_FILES["x64ArchFiles: '*'"]
    end
    
    TARGET_MAS --> ARCH_UNIVERSAL
    ARCH_UNIVERSAL --> UNIVERSAL
    UNIVERSAL --> INTEL
    UNIVERSAL --> APPLE_SILICON
    X64_FILES --> INTEL
```

**Sources:** [mas.json:30-35](), [mas.json:43]()

## Platform-Specific UI Considerations

While most UI components are platform-agnostic, certain elements like the onboarding dialog include platform-aware features such as auto-update settings that may be disabled for App Store builds.

**Sources:** [renderer/components/main-content/onboarding-dialog.tsx:66-68]()

---

# Page: Linux Support

# Linux Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [1080p_banner.jpg](1080p_banner.jpg)
- [1080p_explainer.jpg](1080p_explainer.jpg)
- [flatpak/org.upscayl.Upscayl.json](flatpak/org.upscayl.Upscayl.json)
- [flatpak/org.upscayl.Upscayl.metainfo.xml](flatpak/org.upscayl.Upscayl.metainfo.xml)
- [resources/linux/bin/upscayl-bin](resources/linux/bin/upscayl-bin)
- [resources/mac/bin/upscayl-bin](resources/mac/bin/upscayl-bin)
- [resources/win/bin/upscayl-bin.exe](resources/win/bin/upscayl-bin.exe)
- [resources/win/bin/vcomp140.dll](resources/win/bin/vcomp140.dll)
- [resources/win/bin/vcomp140d.dll](resources/win/bin/vcomp140d.dll)
- [update_upscayl_ncnn_binaries.sh](update_upscayl_ncnn_binaries.sh)

</details>



This document explains the Linux-specific implementations and distribution methods for Upscayl, detailing how the application is built, packaged, and distributed for Linux platforms. It covers the different package formats, binary integration, and considerations specific to Linux environments.

## Supported Package Formats

Upscayl provides multiple distribution formats to ensure compatibility across the Linux ecosystem:

```mermaid
flowchart TD
    A["Upscayl Source"] --> B["electron-builder"]
    B --> C1["AppImage (.AppImage)"]
    B --> C2["Flatpak (.flatpak)"]
    B --> C3["Debian Package (.deb)"]
    B --> C4["RPM Package (.rpm)"]
    B --> C5["ZIP Archive (.zip)"]
    
    C1 --> D1["Portable Usage<br>No Installation Required"]
    C2 --> D2["Flatpak Stores<br>Sandboxed Environment"]
    C3 --> D3["apt/apt-get<br>Debian-based Systems"]
    C4 --> D4["dnf/yum<br>Red Hat-based Systems"]
    C5 --> D5["Manual Extraction<br>Direct Usage"]
```

| Format | Purpose | Benefits | Installation Method |
|--------|---------|----------|---------------------|
| AppImage | Single-file portable application | No installation required, runs on most distributions | Make executable and run directly |
| Flatpak | Sandboxed application package | Consistent runtime, improved security | Via Flatpak command or app stores |
| DEB | Native Debian package | Integration with apt package manager | `sudo apt install ./upscayl.deb` |
| RPM | Native Red Hat package | Integration with dnf/yum package managers | `sudo dnf install ./upscayl.rpm` |
| ZIP | Simple archive | Manual installation, useful for custom setups | Extract and run manually |

Sources: [package.json:169-180](), [package.json:46-50]()

## Linux Build Configuration

Upscayl uses Electron Builder to create Linux packages with the following configuration from `package.json`:

```javascript
"linux": {
  "target": [
    "AppImage",
    "zip",
    "deb",
    "rpm"
  ],
  "maintainer": "Nayam Amarshe <simplelogin-newsletter.j1zez@aleeas.com>",
  "category": "Graphics;2DGraphics;RasterGraphics;ImageProcessing;",
  "synopsis": "AI Image Upscaler",
  "description": "Free and Open Source AI Image Upscaler",
  "icon": "resources/icons/"
}
```

The build process for Linux is triggered using these npm scripts:

```mermaid
flowchart TD
    A["package.json npm Scripts"] --> B1["dist:appimage"]
    A --> B2["dist:flatpak"]
    A --> B3["dist:deb"]
    A --> B4["dist:rpm"]
    A --> B5["dist:zip"]
    A --> B6["dist:linux"]
    
    B1 --> C1["electron-builder -l AppImage"]
    B2 --> C2["electron-builder -l flatpak"]
    B3 --> C3["electron-builder -l deb"]
    B4 --> C4["electron-builder -l rpm"]
    B5 --> C5["electron-builder -l zip"]
    B6 --> C6["electron-builder --linux"]
    
    H["resources/linux/bin/upscayl-bin"] --> C1
    H --> C2
    H --> C3
    H --> C4
    H --> C5
    H --> C6
```

Sources: [package.json:169-180](), [package.json:46-50]()

## Linux Binary Management

Upscayl relies on a platform-specific binary (`upscayl-bin`) to perform the AI image upscaling. This binary is an ELF 64-bit executable stored at `resources/linux/bin/upscayl-bin` and leverages Vulkan API for GPU acceleration.

### upscayl-ncnn Binary Architecture

```mermaid
flowchart TD
    A["resources/linux/bin/upscayl-bin"] --> B["ELF 64-bit LSB executable"]
    B --> C1["Vulkan API Functions"]
    B --> C2["OpenMP Runtime"]
    B --> C3["Mathematical Libraries"]
    B --> C4["System Libraries"]
    
    C1 --> D1["vkCreateInstance<br/>vkEnumeratePhysicalDevices<br/>vkCreateDevice<br/>vkCreateCommandPool"]
    C2 --> D2["GOMP_parallel<br/>omp_get_thread_num<br/>omp_get_num_threads"]
    C3 --> D3["exp, round, log10<br/>acos, atan, pow<br/>tanhf, erfcf"]
    C4 --> D4["pthread_create<br/>malloc, free<br/>file I/O operations"]
```

### Binary Update Process

The `update_upscayl_ncnn_binaries.sh` script handles fetching and updating the platform-specific binaries:

```mermaid
flowchart LR
    A["update_upscayl_ncnn_binaries.sh"] --> B["curl api.github.com/repos/upscayl/upscayl-ncnn/releases/latest"]
    B --> C["jq -r '.assets_url'"]
    C --> D["Download *.zip files"]
    D --> E["unzip -q $file -d extracted_files"]
    E --> F["Platform Detection"]
    
    F --> G1["linux: cp upscayl-bin resources/linux/bin/"]
    F --> G2["macos: cp upscayl-bin resources/mac/bin/"]
    F --> G3["windows: cp upscayl-bin.exe + DLLs resources/win/bin/"]
    
    G1 --> H["rm -rf extracted_files && rm -f *.zip"]
    G2 --> H
    G3 --> H
```

The script performs these key actions:
1. Fetches the latest release from `api.github.com/repos/upscayl/upscayl-ncnn/releases/latest`
2. Downloads platform-specific ZIP packages using `curl -LO $download_url`
3. Extracts packages to `extracted_files/` directory using `unzip -q`
4. Identifies Linux binaries and copies to `resources/linux/bin/upscayl-bin`
5. Cleans up with `rm -rf extracted_files && rm -f *.zip`

Sources: [update_upscayl_ncnn_binaries.sh:1-43](), [resources/linux/bin/upscayl-bin:1-28]()

## Upscaling Process Integration

The integration between the Electron application and the Linux binary follows this process:

```mermaid
sequenceDiagram
    participant UI as "React UI"
    participant Main as "Electron Main Process"
    participant Bin as "upscayl-bin (Linux)"
    participant GPU as "Vulkan/GPU"
    
    UI->>Main: ELECTRON_COMMANDS.UPSCAYL
    Main->>Bin: spawn child process
    
    Note over Bin: Arguments:<br/>input path, output path,<br/>model, scale, format, etc.
    
    Bin->>GPU: Initialize Vulkan
    GPU-->>Bin: GPU resources ready
    Bin->>GPU: Process image
    GPU-->>Bin: Processing complete
    Bin-->>Main: Exit with status code
    Main->>UI: ELECTRON_COMMANDS.UPSCAYL_DONE
    UI->>UI: Display upscaled image
```

When a user initiates an upscaling operation:
1. The React UI sends a request to the Electron main process
2. The main process spawns the Linux binary as a child process
3. The binary leverages the GPU through Vulkan to process the image
4. Results are passed back to the main process and displayed in the UI

Sources: [resources/linux/bin/upscayl-bin]()

## Linux-Specific Considerations

### Binary Dependencies

The analysis of the `upscayl-bin` binary shows it requires these external dependencies:

| Dependency | Description | Purpose |
|------------|-------------|---------|
| libvulkan.so.1 | Vulkan loader library | GPU acceleration for image processing |
| libgomp.so.1 | GNU OpenMP runtime | Parallel processing support |
| libpthread.so.0 | POSIX threads library | Multithreading support |

These libraries must be available on the user's system for Upscayl to function properly. Different Linux package formats handle dependencies differently:

- **AppImage**: Bundles some dependencies, but Vulkan must be installed on the system
- **Flatpak**: Contains all dependencies in the runtime
- **DEB/RPM**: Specifies dependencies that will be installed by the package manager

### File Permissions

When installing from certain package formats like AppImage or ZIP, users may need to manually set execution permissions:

```bash
chmod +x resources/linux/bin/upscayl-bin
```

Package formats like DEB, RPM, and Flatpak handle permissions automatically during installation.

### System Integration

The different package formats provide different levels of system integration:

- **DEB/RPM**: Creates desktop entries and file associations automatically
- **AppImage**: Can be integrated using tools like AppImageLauncher
- **Flatpak**: Integrates through the Flatpak runtime and portal system

Sources: [resources/linux/bin/upscayl-bin]()

## Building from Source for Linux

To build Upscayl from source for Linux:

1. Clone the repository
2. Install dependencies: `npm install`
3. Update binaries: `./update_upscayl_ncnn_binaries.sh`
4. Build for your preferred format:
   - All formats: `npm run dist:linux`
   - AppImage only: `npm run dist:appimage`
   - Flatpak only: `npm run dist:flatpak`
   - DEB only: `npm run dist:deb`
   - RPM only: `npm run dist:rpm`
   - ZIP only: `npm run dist:zip`

The built packages will be placed in the `dist` directory.

Sources: [package.json:46-50](), [package.json:61](), [update_upscayl_ncnn_binaries.sh:1-43]()

---

# Page: Build and Deployment

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [common/feature-flags.ts](common/feature-flags.ts)
- [download.jpg](download.jpg)
- [mas.json](mas.json)
- [renderer/components/main-content/onboarding-dialog.tsx](renderer/components/main-content/onboarding-dialog.tsx)
- [resources/models/high-fidelity-4x.bin](resources/models/high-fidelity-4x.bin)
- [resources/models/high-fidelity-4x.param](resources/models/high-fidelity-4x.param)
- [screen1.png](screen1.png)

</details>



This document covers Upscayl's build system, packaging configuration, CI/CD pipeline, and deployment process across multiple platforms. It details how the Electron application is compiled, packaged, and distributed through various channels including GitHub Releases, Mac App Store, Flathub, and other package managers.

For information about platform-specific features and runtime considerations, see [Platform Support](#5). For development setup and local building, see [Setup Development Environment](#7.1).

## Build System Overview

Upscayl uses a multi-platform build system centered around Electron Builder with GitHub Actions for automated CI/CD. The build process handles cross-platform compilation, code signing, and distribution to multiple channels simultaneously.

### Build Architecture

```mermaid
graph TB
    subgraph "Source Control"
        SRC["Source Code"]
        TAG["Git Tag v*"]
    end
    
    subgraph "GitHub Actions"
        TRIGGER["main.yml workflow"]
        LINUX["linux job"]
        MACOS["macos job"] 
        WINDOWS["windows job"]
    end
    
    subgraph "Build Tools"
        ELECTRON["electron-builder"]
        NODE["Node.js 18"]
        SHARP["Sharp rebuild"]
    end
    
    subgraph "Packaging Configs"
        PACKAGE["package.json"]
        MAS["mas.json"]
        FLATPAK["flatpak config"]
    end
    
    subgraph "Artifacts"
        GITHUB_REL["GitHub Releases"]
        APP_STORE["Mac App Store"]
        FLATHUB["Flathub"]
        DEB["DEB packages"]
        RPM["RPM packages"]
        APPIMAGE["AppImage"]
    end
    
    TAG --> TRIGGER
    TRIGGER --> LINUX
    TRIGGER --> MACOS  
    TRIGGER --> WINDOWS
    
    LINUX --> ELECTRON
    MACOS --> ELECTRON
    WINDOWS --> ELECTRON
    
    ELECTRON --> PACKAGE
    MACOS --> MAS
    LINUX --> FLATPAK
    
    ELECTRON --> GITHUB_REL
    MAS --> APP_STORE
    FLATPAK --> FLATHUB
    LINUX --> DEB
    LINUX --> RPM
    LINUX --> APPIMAGE
```

Sources: [.github/workflows/main.yml:1-69](), [mas.json:1-52]()

### Key Build Components

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `electron-builder` | Main packaging tool | `package.json` scripts |
| `mas.json` | Mac App Store builds | Code signing, entitlements |
| `main.yml` | CI/CD automation | Platform matrix, secrets |
| `Sharp` | Image processing library | Platform-specific rebuilds |
| Resource binaries | AI processing executables | `resources/*/bin/` |

Sources: [.github/workflows/main.yml:20-28](), [mas.json:4-51]()

## Build Configuration

### Electron Builder Setup

The build system uses npm scripts to orchestrate different build targets:

- `publish-linux-app` - Linux builds with multiple formats
- `publish-mac-universal-app` - Universal macOS builds  
- `publish-win-app` - Windows builds
- `publish-mas-app` - Mac App Store specific builds

```mermaid
graph LR
    subgraph "NPM Scripts"
        LINUX_SCRIPT["publish-linux-app"]
        MAC_SCRIPT["publish-mac-universal-app"] 
        WIN_SCRIPT["publish-win-app"]
        MAS_SCRIPT["publish-mas-app"]
    end
    
    subgraph "Electron Builder"
        BUILDER["electron-builder"]
        CONFIGS["Build configs"]
    end
    
    subgraph "Platform Outputs"
        LINUX_OUT["AppImage, DEB, RPM"]
        MAC_OUT["DMG, ZIP"]
        WIN_OUT["EXE, NSIS"]
        MAS_OUT["PKG for App Store"]
    end
    
    LINUX_SCRIPT --> BUILDER
    MAC_SCRIPT --> BUILDER
    WIN_SCRIPT --> BUILDER
    MAS_SCRIPT --> BUILDER
    
    BUILDER --> CONFIGS
    CONFIGS --> LINUX_OUT
    CONFIGS --> MAC_OUT  
    CONFIGS --> WIN_OUT
    CONFIGS --> MAS_OUT
```

Sources: [.github/workflows/main.yml:28](), [.github/workflows/main.yml:52](), [.github/workflows/main.yml:68]()

### Resource Management

The build process includes platform-specific resources:

```mermaid
graph TB
    subgraph "Resource Structure"
        RESOURCES["resources/"]
        MODELS["models/"]
        LINUX_BIN["linux/bin/"]
        MAC_BIN["darwin/bin/"]
        WIN_BIN["win32/bin/"]
    end
    
    subgraph "AI Models"
        STANDARD["upscayl-standard-4x"]
        REMACRI["remacri-4x"] 
        HFA2K["high-fidelity-4x"]
        ULTRASHARP["ultrasharp-4x"]
    end
    
    subgraph "Platform Binaries"
        UPSCAYL_BIN["upscayl-bin"]
        VULKAN["Vulkan dependencies"]
    end
    
    RESOURCES --> MODELS
    RESOURCES --> LINUX_BIN
    RESOURCES --> MAC_BIN
    RESOURCES --> WIN_BIN
    
    MODELS --> STANDARD
    MODELS --> REMACRI
    MODELS --> HFA2K
    MODELS --> ULTRASHARP
    
    LINUX_BIN --> UPSCAYL_BIN
    MAC_BIN --> UPSCAYL_BIN
    WIN_BIN --> UPSCAYL_BIN
```

Sources: [mas.json:8-19](), [resources/models/high-fidelity-4x.param:1-10]()

## CI/CD Pipeline

### GitHub Actions Workflow

The main deployment workflow is triggered by version tags and handles parallel builds across platforms:

```mermaid
graph TB
    subgraph "Triggers"
        TAG_PUSH["push: tags: v*"]
        MANUAL["workflow_dispatch"]
    end
    
    subgraph "Build Matrix"
        UBUNTU["ubuntu-20.04"]
        MACOS13["macos-13"]
        WINDOWS["windows-latest"]
    end
    
    subgraph "Build Steps"
        CHECKOUT["actions/checkout@v3"]
        NODE_SETUP["actions/setup-node@v3.5.0"]
        DEPS["Install dependencies"]
        SHARP_REBUILD["Platform-specific Sharp"]
        BUILD["Electron build"]
        PUBLISH["GitHub release"]
    end
    
    subgraph "Secrets & Environment"
        GH_TOKEN["GITHUB_TOKEN"]
        CSC_KEY["CSC_KEY_PASSWORD"]
        APPLE_ID["APPLEID, APPLEIDPASS"]
        TEAM_ID["TEAMID"]
        PROVISION["PROVISION_PROFILE"]
    end
    
    TAG_PUSH --> UBUNTU
    TAG_PUSH --> MACOS13
    TAG_PUSH --> WINDOWS
    MANUAL --> UBUNTU
    MANUAL --> MACOS13
    MANUAL --> WINDOWS
    
    UBUNTU --> CHECKOUT
    MACOS13 --> CHECKOUT
    WINDOWS --> CHECKOUT
    
    CHECKOUT --> NODE_SETUP
    NODE_SETUP --> DEPS
    DEPS --> SHARP_REBUILD
    SHARP_REBUILD --> BUILD
    BUILD --> PUBLISH
    
    MACOS13 --> CSC_KEY
    MACOS13 --> APPLE_ID
    MACOS13 --> TEAM_ID
    MACOS13 --> PROVISION
    
    UBUNTU --> GH_TOKEN
    MACOS13 --> GH_TOKEN
    WINDOWS --> GH_TOKEN
```

Sources: [.github/workflows/main.yml:4-8](), [.github/workflows/main.yml:32-39](), [.github/workflows/main.yml:11-69]()

### Platform-Specific Build Steps

Each platform requires specific handling:

**Linux Build Process:**
- Install system dependencies (`elfutils`, `rpm`)
- Global `node-gyp` installation
- Sharp rebuild for `x64/linux/glibc`
- Multiple output formats (AppImage, DEB, RPM)

**macOS Build Process:**
- Code signing certificate setup (`CSC_LINK`, `CSC_KEY_PASSWORD`)
- Provisioning profile deployment
- Universal binary creation (x64 + arm64)
- Notarization with Apple ID credentials

**Windows Build Process:**
- Standard npm dependencies installation
- Windows-specific electron-builder configuration
- NSIS installer generation

Sources: [.github/workflows/main.yml:20-28](), [.github/workflows/main.yml:45-52](), [.github/workflows/main.yml:63-68]()

## Platform-Specific Builds

### macOS Configuration

The Mac App Store build uses specialized configuration in `mas.json`:

```mermaid
graph TB
    subgraph "Mac Build Types"
        MAS_BUILD["mas (App Store)"]
        MAC_BUILD["mac (Direct)"]
    end
    
    subgraph "Code Signing"
        CERT["CSC_LINK certificate"]
        PASSWORD["CSC_KEY_PASSWORD"]
        PROVISION_PROF["embedded.provisionprofile"]
    end
    
    subgraph "Entitlements"
        MAS_ENTITLE["entitlements.mas.plist"]
        MAS_INHERIT["entitlements.mas.inherit.plist"]
        MAC_ENTITLE["entitlements.mac.plist"]
    end
    
    subgraph "App Properties"
        APP_ID["org.upscayl.Upscayl"]
        CATEGORY["public.app-category.photography"]
        MIN_VERSION["macOS 12.0.0"]
        UNIVERSAL["Universal (x64 + arm64)"]
    end
    
    MAS_BUILD --> CERT
    MAC_BUILD --> CERT
    CERT --> PASSWORD
    MAS_BUILD --> PROVISION_PROF
    
    MAS_BUILD --> MAS_ENTITLE
    MAS_BUILD --> MAS_INHERIT
    MAC_BUILD --> MAC_ENTITLE
    
    MAS_BUILD --> APP_ID
    MAC_BUILD --> APP_ID
    APP_ID --> CATEGORY
    APP_ID --> MIN_VERSION
    APP_ID --> UNIVERSAL
```

Sources: [mas.json:20-50](), [.github/workflows/main.yml:49-50]()

### Linux Distribution

Linux builds support multiple distribution formats and package managers:

| Format | Use Case | Generated By |
|--------|----------|--------------|
| AppImage | Universal Linux binary | electron-builder |
| DEB | Debian/Ubuntu packages | electron-builder |
| RPM | RedHat/Fedora packages | electron-builder |
| Flatpak | Sandboxed distribution | Separate workflow |

The build process installs distribution-specific tools like `rpm` package manager support.

Sources: [.github/workflows/main.yml:22-23]()

### Feature Flags in Builds

Build-time feature flags control certain functionality:

```mermaid
graph LR
    subgraph "Feature Flags"
        APP_STORE["APP_STORE_BUILD: false"]
        CLOUD_INFO["SHOW_UPSCAYL_CLOUD_INFO: false"]
    end
    
    subgraph "Build Impact"
        BEHAVIOR["Runtime behavior"]
        UI_ELEMENTS["UI components"]
        API_ACCESS["API endpoints"]
    end
    
    APP_STORE --> BEHAVIOR
    CLOUD_INFO --> UI_ELEMENTS
    CLOUD_INFO --> API_ACCESS
```

Sources: [common/feature-flags.ts:1-9]()

## Distribution Channels

### Automated Publishing

The build system automatically publishes to multiple channels upon successful builds:

```mermaid
graph TB
    subgraph "Source Builds"
        LINUX_BUILD["Linux build"]
        MAC_BUILD["macOS build"]
        WIN_BUILD["Windows build"]
    end
    
    subgraph "Primary Distribution"
        GITHUB_RELEASES["GitHub Releases"]
    end
    
    subgraph "Platform Stores"
        MAC_STORE["Mac App Store"]
        FLATHUB_STORE["Flathub"]
    end
    
    subgraph "Package Managers"
        HOMEBREW["Homebrew"]
        AUR["Arch AUR"]
        CHOCOLATEY["Chocolatey"]
    end
    
    LINUX_BUILD --> GITHUB_RELEASES
    MAC_BUILD --> GITHUB_RELEASES
    WIN_BUILD --> GITHUB_RELEASES
    
    MAC_BUILD --> MAC_STORE
    LINUX_BUILD --> FLATHUB_STORE
    
    GITHUB_RELEASES --> HOMEBREW
    GITHUB_RELEASES --> AUR
    GITHUB_RELEASES --> CHOCOLATEY
```

Sources: [.github/workflows/main.yml:28](), [.github/workflows/main.yml:38](), [.github/workflows/main.yml:65]()

### Release Asset Management

Each platform build generates specific assets:

- **Linux**: `.AppImage`, `.deb`, `.rpm` files
- **macOS**: `.dmg`, `.zip` for direct distribution; `.pkg` for App Store
- **Windows**: `.exe` installer, portable builds

The GitHub token (`GH_TOKEN`) enables automatic release creation and asset uploads to the repository's releases page.

Sources: [.github/workflows/main.yml:28](), [.github/workflows/main.yml:38](), [.github/workflows/main.yml:65]()

---

# Page: Build Configuration

# Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [common/feature-flags.ts](common/feature-flags.ts)
- [mas.json](mas.json)
- [next.config.js](next.config.js)
- [notarize.js](notarize.js)
- [renderer/components/main-content/onboarding-dialog.tsx](renderer/components/main-content/onboarding-dialog.tsx)
- [renderer/components/sidebar/upscayl-tab/upscayl-steps.tsx](renderer/components/sidebar/upscayl-tab/upscayl-steps.tsx)
- [renderer/tsconfig.json](renderer/tsconfig.json)
- [resources/models/high-fidelity-4x.bin](resources/models/high-fidelity-4x.bin)
- [resources/models/high-fidelity-4x.param](resources/models/high-fidelity-4x.param)
- [scripts/generate-schema.js](scripts/generate-schema.js)
- [scripts/validate-schema.js](scripts/validate-schema.js)
- [tsconfig.json](tsconfig.json)

</details>



This document details the build configurations, environment setup, dependencies, and platform-specific build requirements for Upscayl. It covers the core build system architecture, configuration files, and the process for creating distributable packages across Windows, macOS, and Linux platforms.

For information about the CI/CD pipeline and automated builds, see [CI/CD Pipeline](#6.2). For details about the release and distribution process, see [Release Process](#6.3).

## Build System Architecture

Upscayl uses a multi-layered build system combining Electron Builder, Next.js, and TypeScript compilation. The build process handles both the main Electron process and the Next.js-based renderer, along with platform-specific native dependencies and AI model resources.

### Core Build Configuration Flow

```mermaid
graph TB
    subgraph "Configuration Files"
        PKG["package.json<br/>Main build config"]
        TS["tsconfig.json<br/>TypeScript settings"]
        NEXT["next.config.js<br/>Next.js build"]
        MAS["mas.json<br/>macOS specific"]
    end
    
    subgraph "Build Targets"
        ELECTRON["Electron Builder<br/>Cross-platform packaging"]
        NEXTBUILD["Next.js Export<br/>Static renderer build"]
        TSBUILD["TypeScript Compilation<br/>Main process build"]
    end
    
    subgraph "Platform Outputs"
        WIN["Windows<br/>.exe, .msi"]
        MAC["macOS<br/>.dmg, .app"]
        LINUX["Linux<br/>.AppImage, .deb"]
        STORE["App Stores<br/>MAS, Flatpak"]
    end
    
    PKG --> ELECTRON
    TS --> TSBUILD
    NEXT --> NEXTBUILD
    MAS --> ELECTRON
    
    ELECTRON --> WIN
    ELECTRON --> MAC
    ELECTRON --> LINUX
    ELECTRON --> STORE
    
    TSBUILD --> ELECTRON
    NEXTBUILD --> ELECTRON
```

Sources: [package.json](), [tsconfig.json:1-26](), [next.config.js:1-18](), [mas.json:1-51]()

### TypeScript Configuration

The build system uses multiple TypeScript configurations for different parts of the application:

```mermaid
graph LR
    subgraph "TypeScript Configs"
        ROOT["tsconfig.json<br/>Root configuration"]
        RENDERER["renderer/tsconfig.json<br/>Renderer specific"]
    end
    
    subgraph "Path Mappings"
        ELECTRON_PATH["@electron/*<br/>./electron/*"]
        COMMON_PATH["@common/*<br/>./common/*"]
        RENDERER_PATH["@/*<br/>./renderer/*"]
    end
    
    subgraph "Compilation Targets"
        MAIN["Main Process<br/>CommonJS ES2016"]
        REND["Renderer Process<br/>ESNext JSX"]
    end
    
    ROOT --> ELECTRON_PATH
    ROOT --> COMMON_PATH
    RENDERER --> RENDERER_PATH
    
    ROOT --> MAIN
    RENDERER --> REND
```

The root TypeScript configuration targets ES2016 with CommonJS modules for the main process, while the renderer uses ESNext with JSX preservation for Next.js processing.

Sources: [tsconfig.json:2-16](), [renderer/tsconfig.json:17-22]()

## Platform-Specific Build Configurations

### macOS Configuration

The macOS build process includes both standard distribution and Mac App Store variants, each with specific entitlements and signing requirements.

```mermaid
graph TB
    subgraph "macOS Build Types"
        STANDARD["Standard macOS<br/>Direct distribution"]
        MAS_BUILD["Mac App Store<br/>Sandboxed build"]
    end
    
    subgraph "Configuration Elements"
        ENTITLE["Entitlements<br/>entitlements.mac.plist"]
        MAS_ENTITLE["MAS Entitlements<br/>entitlements.mas.plist"]
        PROVISION["Provisioning Profile<br/>embedded.provisionprofile"]
        NOTARIZE["Notarization<br/>notarize.js"]
    end
    
    subgraph "Build Features"
        UNIVERSAL["Universal Binary<br/>x64 + arm64"]
        HARDENED["Hardened Runtime<br/>Security features"]
        ASAR["ASAR Packaging<br/>Code protection"]
    end
    
    STANDARD --> ENTITLE
    STANDARD --> NOTARIZE
    MAS_BUILD --> MAS_ENTITLE
    MAS_BUILD --> PROVISION
    
    STANDARD --> UNIVERSAL
    MAS_BUILD --> UNIVERSAL
    STANDARD --> HARDENED
    STANDARD --> ASAR
```

The macOS configuration in `mas.json` defines key build parameters including minimum system version, architecture support, and security settings:

- **Universal Architecture**: Targets both x64 and ARM64 architectures using the `universal` target
- **Hardened Runtime**: Enabled for standard builds but disabled for MAS builds
- **ASAR Unpacking**: Excludes Sharp and @img modules from ASAR packaging for native module compatibility
- **Resource Extraction**: Copies platform-specific binaries and AI models to the app bundle

Sources: [mas.json:20-35](), [mas.json:37-49](), [mas.json:7-18]()

### Windows and Linux Configuration

While the provided files don't show Windows and Linux specific configurations, the build system supports these platforms through Electron Builder's default configurations and the cross-platform binary management system.

Sources: [mas.json:29-34]()

## Environment Setup and Dependencies

### Build Environment Requirements

The build process requires specific environment configurations for different platforms and distribution channels.

```mermaid
graph LR
    subgraph "Environment Variables"
        APPLE["Apple Credentials<br/>APPLEID, APPLEIDPASS, TEAMID"]
        NODE["Node.js Environment<br/>NODE_ENV"]
    end
    
    subgraph "Development Dependencies"
        ELECTRON_BUILD["@electron/notarize<br/>macOS notarization"]
        SHARP["Sharp<br/>Image processing"]
        TYPESCRIPT["TypeScript<br/>Compilation"]
    end
    
    subgraph "Runtime Dependencies"
        UPSCAYL_BIN["upscayl-ncnn<br/>AI processing binary"]
        MODELS["AI Models<br/>Real-ESRGAN variants"]
    end
    
    APPLE --> ELECTRON_BUILD
    NODE --> TYPESCRIPT
    
    ELECTRON_BUILD --> UPSCAYL_BIN
    SHARP --> MODELS
```

The notarization process for macOS requires Apple Developer credentials stored in environment variables:

Sources: [notarize.js:1-19]()

### Next.js Build Configuration

The renderer process uses Next.js with specific export settings for Electron integration:

- **Static Export**: Configured with `output: "export"` for file-based serving
- **Unoptimized Images**: Disables Next.js image optimization for Electron compatibility  
- **External Directory**: Enables imports from parent directories
- **Console Removal**: Strips console logs in production builds

Sources: [next.config.js:5-15]()

## Asset and Resource Management

### Binary and Model Distribution

The build system manages platform-specific binaries and AI models through a structured resource extraction process.

```mermaid
graph TB
    subgraph "Source Resources"
        BIN_SRC["resources/${os}/bin<br/>Platform binaries"]
        MODEL_SRC["resources/models<br/>AI model files"]
    end
    
    subgraph "Build Process"
        EXTRACT["Resource Extraction<br/>extraFiles configuration"]
        ASAR_UNPACK["ASAR Unpacking<br/>Native modules"]
    end
    
    subgraph "Target Structure"
        BIN_DEST["resources/bin<br/>Extracted binaries"]
        MODEL_DEST["resources/models<br/>Extracted models"]
        SHARP_UNPACK["Sharp modules<br/>Unpacked for native access"]
    end
    
    BIN_SRC --> EXTRACT
    MODEL_SRC --> EXTRACT
    
    EXTRACT --> BIN_DEST
    EXTRACT --> MODEL_DEST
    ASAR_UNPACK --> SHARP_UNPACK
```

The build configuration handles several critical resource management tasks:

- **Platform-Specific Binaries**: The `upscayl-ncnn` executable is copied from `resources/${os}/bin` to maintain platform compatibility
- **AI Model Files**: Model files like `high-fidelity-4x.param` and `high-fidelity-4x.bin` are extracted to the application bundle
- **Native Module Handling**: Sharp and @img modules are excluded from ASAR packaging to preserve native functionality

Sources: [mas.json:8-18](), [mas.json:7](), [resources/models/high-fidelity-4x.param:1-10]()

## Feature Flags and Build Variants

The build system supports different application variants through compile-time feature flags:

```mermaid
graph LR
    subgraph "Feature Flags"
        APP_STORE["APP_STORE_BUILD<br/>false by default"]
        CLOUD_INFO["SHOW_UPSCAYL_CLOUD_INFO<br/>false by default"]
    end
    
    subgraph "Build Impact"
        UI_CHANGES["UI Modifications<br/>Conditional features"]
        STORE_COMPLIANCE["Store Compliance<br/>Sandbox restrictions"]
    end
    
    APP_STORE --> STORE_COMPLIANCE
    CLOUD_INFO --> UI_CHANGES
```

These flags control application behavior and feature availability in different distribution channels, particularly for app store compliance requirements.

Sources: [common/feature-flags.ts:1-9]()

## Build Validation and Quality Assurance

### Schema Validation System

The build process includes validation scripts to ensure consistency across internationalization files:

```mermaid
graph LR
    subgraph "Validation Scripts"
        GEN_SCHEMA["generate-schema.js<br/>Schema generation"]
        VALIDATE["validate-schema.js<br/>File validation"]
    end
    
    subgraph "Validation Process"
        EN_BASE["en.json<br/>Base language file"]
        SCHEMA["Generated Schema<br/>Structure definition"]
        OTHER_LANG["Other Languages<br/>Validation targets"]
    end
    
    EN_BASE --> GEN_SCHEMA
    GEN_SCHEMA --> SCHEMA
    SCHEMA --> VALIDATE
    OTHER_LANG --> VALIDATE
```

The validation system ensures all localization files maintain consistent structure with the base English locale, preventing runtime errors from missing translation keys.

Sources: [scripts/generate-schema.js:1-36](), [scripts/validate-schema.js:8-36]()

### Build Artifact Management

The `.gitignore` configuration excludes build artifacts and sensitive files from version control:

- **Compiled Output**: `/main/*.js`, `/dist/`, `/export/` directories
- **Next.js Build**: `/renderer/.next/`, `/renderer/out/` directories  
- **Platform Packages**: `.flatpak/`, `build-dir/` directories
- **Sensitive Files**: `*.provisionprofile`, `*.p12` certificates

Sources: [.gitignore:8-9](), [.gitignore:15-21](), [.gitignore:41-56]()

---

# Page: CI/CD Pipeline

## CI/CD Pipeline and Development Workflow

The CI/CD pipeline integrates with the overall development workflow as follows:

```mermaid
flowchart TD
    A["Developer Creates Feature Branch"] --> B["Implement Feature/Fix"]
    B --> C["Create Pull Request"]
    C --> D["Code Review & Testing"]
    D --> E["Merge to Main Branch"]
    E --> F["Create Release Tag (v*)"]
    F --> G["CI/CD Pipeline Triggered"]
    G --> H["Automated Builds for All Platforms"]
    H --> I["GitHub Release Published"]
    I --> J["Auto-Update Available to Users"]
    
    K["Manual Workflow Dispatch"] -->|"For testing or special builds"| G
```

This workflow ensures that every official release goes through proper review and testing before being automatically built and distributed to users.

Sources: [.github/workflows/main.yml:4-8]()

## Build Artifacts and Distribution Channels

The following diagram shows how build artifacts from the CI/CD pipeline are distributed through various channels:

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        A["GitHub Actions"]
    end
    
    subgraph "Distribution Channels"
        B["GitHub Releases"]
        C["Direct Downloads"]
        D["Auto-Update System"]
    end
    
    subgraph "Platform-Specific Packages"
        E["Windows (NSIS, ZIP)"]
        F["macOS (DMG, ZIP)"]
        G["Linux (AppImage, DEB, RPM, ZIP)"]
    end
    
    A --> E
    A --> F
    A --> G
    
    E --> B
    F --> B
    G --> B
    
    B --> C
    B --> D
    
    D -->|"Updates"| H["Installed Applications"]
```

This multi-channel distribution approach ensures that users can access Upscayl through their preferred method, whether that's downloading directly from GitHub or receiving automatic updates to an existing installation.

Sources: [package.json:128-195](), [package.json:200-202]()
# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.prettierignore](.prettierignore)
- [download.jpg](download.jpg)
- [resources/entitlements.mac.plist](resources/entitlements.mac.plist)
- [resources/entitlements.mas.inherit.plist](resources/entitlements.mas.inherit.plist)
- [resources/entitlements.mas.plist](resources/entitlements.mas.plist)
- [resources/icons/128x128.png](resources/icons/128x128.png)
- [resources/icons/512x512.png](resources/icons/512x512.png)
- [screen1.png](screen1.png)

</details>



This page documents the Continuous Integration and Continuous Deployment (CI/CD) pipeline used for automating the build and release process of Upscayl across multiple platforms (Windows, macOS, and Linux). For information about the build configuration itself, see [Build Configuration](#6.1).

## Overview

Upscayl's CI/CD pipeline is implemented using GitHub Actions and is configured to automatically build and publish application releases when a version tag is pushed or when manually triggered.

### Workflow Trigger Mechanism

The pipeline is triggered in two ways:

1. Automatically when a tag starting with "v" is pushed to the repository
2. Manually through GitHub's workflow dispatch feature

```mermaid
graph TD
    A["Push Tag (v*)"] -->|"Triggers"| C["GitHub Actions Workflow"]
    B["Manual Workflow Dispatch"] -->|"Triggers"| C
    C --> D["Parallel Platform Builds"]
    D --> E["Linux Build"]
    D --> F["macOS Build"] 
    D --> G["Windows Build"]
    E --> H["Publish Linux Artifacts"]
    F --> I["Publish macOS Artifacts"]
    G --> J["Publish Windows Artifacts"]
    H --> K["GitHub Release"]
    I --> K
    J --> K
```

Sources: [.github/workflows/main.yml:4-8]()

## Workflow Structure

The pipeline consists of three parallel jobs, each responsible for building and publishing artifacts for a specific platform.

```mermaid
flowchart TD
    subgraph "CI/CD Workflow"
        subgraph "Linux Job (Ubuntu 20.04)"
            L1["Checkout Code"] --> L2["Setup Node.js 18"]
            L2 --> L3["Install System Packages"]
            L3 --> L4["Install NPM Dependencies"]
            L4 --> L5["Configure Sharp for Linux"]
            L5 --> L6["Publish Linux Artifacts"]
        end

        subgraph "macOS Job (macOS 13)"
            M1["Checkout Code"] --> M2["Setup Node.js 18"]
            M2 --> M3["Install NPM Dependencies"]
            M3 --> M4["Decode Provisioning Profile"]
            M4 --> M5["Configure Sharp for macOS"]
            M5 --> M6["Publish Universal macOS Build"]
        end

        subgraph "Windows Job (Windows latest)"
            W1["Checkout Code"] --> W2["Setup Node.js 18"]
            W2 --> W3["Install NPM Dependencies"]
            W3 --> W4["Publish Windows Build"]
        end
    end
```

Sources: [.github/workflows/main.yml:11-68]()

## Platform-Specific Builds

### Linux Build

The Linux build runs on Ubuntu 20.04 and performs the following steps:

1. Sets up the environment with Node.js 18
2. Installs required system packages (elfutils, rpm)
3. Installs npm dependencies
4. Configures the Sharp module specifically for Linux
5. Publishes Linux artifacts (AppImage, deb, rpm, zip) using the `publish-linux-app` script

```mermaid
flowchart LR
    A["publish-linux-app"] -->|"Runs"| B["TypeScript Compile (tsc)"]
    B --> C["Build Next.js Frontend"]
    C --> D["electron-builder -l --publish always"]
    D --> E["Generate Linux Artifacts"]
    E --> F["GitHub Release"]
```

Sources: [.github/workflows/main.yml:11-28](), [package.json:63-64]()

### macOS Build

The macOS build runs on macOS 13 and handles:

1. Environment configuration with required secrets for code signing
2. Provisioning profile setup for App Store compliance
3. Special handling of the Sharp module for universal builds (Intel + ARM)
4. Building and publishing a universal macOS application

```mermaid
flowchart LR
    A["publish-mac-universal-app"] -->|"Runs"| B["TypeScript Compile (tsc)"]
    B --> C["Build Next.js Frontend"]
    C --> D["electron-builder --mac --universal --publish always"]
    D --> E["Sign & Notarize macOS App"]
    E --> F["Generate DMG & ZIP"]
    F --> G["GitHub Release"]
```

Sources: [.github/workflows/main.yml:30-52](), [package.json:65-66]()

### Windows Build

The Windows build job:

1. Sets up Node.js 18 environment
2. Installs dependencies
3. Builds and publishes Windows artifacts (NSIS installer and ZIP)

```mermaid
flowchart LR
    A["publish-win-app"] -->|"Runs"| B["TypeScript Compile (tsc)"]
    B --> C["Build Next.js Frontend"]
    C --> D["electron-builder -w --publish always"]
    D --> E["Generate NSIS Installer & ZIP"]
    E --> F["GitHub Release"]
```

Sources: [.github/workflows/main.yml:54-68](), [package.json:64-65]()

## Build Configuration Integration

The CI/CD pipeline leverages configuration defined in the `package.json` file under the `build` section, which specifies how Electron Builder should package the application for each platform.

```mermaid
flowchart TD
    subgraph "GitHub Actions Workflow"
        A[".github/workflows/main.yml"]
        A -->|"Invokes"| B["NPM Scripts"]
    end
    
    subgraph "NPM Scripts in package.json"
        B -->|"Linux"| C["publish-linux-app"]
        B -->|"macOS"| D["publish-mac-universal-app"]
        B -->|"Windows"| E["publish-win-app"]
    end
    
    subgraph "Electron Builder Configuration"
        F["build section in package.json"]
        F -->|"Linux config"| G["AppImage, deb, rpm, zip"]
        F -->|"macOS config"| H["DMG, ZIP (Universal)"]
        F -->|"Windows config"| I["NSIS installer, ZIP"]
    end
    
    C -->|"Uses"| F
    D -->|"Uses"| F
    E -->|"Uses"| F
```

Sources: [package.json:73-202]()

## Platform-Specific Configuration Details

### Linux Configuration

The Linux build generates multiple distribution formats:

- AppImage (universal Linux package)
- DEB (Debian/Ubuntu packages)
- RPM (Red Hat/Fedora packages)
- ZIP archive

```
"linux": {
  "target": ["AppImage", "zip", "deb", "rpm"],
  "category": "Graphics;2DGraphics;RasterGraphics;ImageProcessing;"
}
```

Sources: [package.json:169-181]()

### macOS Configuration

macOS builds include special handling for:

- Code signing with Apple Developer certificates
- App notarization process
- Universal binary support (Intel + ARM)
- Mac App Store compliance (when needed)

```
"mac": {
  "hardenedRuntime": true,
  "minimumSystemVersion": "12.0.0",
  "target": [
    { "target": "dmg", "arch": ["universal"] },
    { "target": "zip", "arch": ["universal"] }
  ]
}
```

Sources: [package.json:128-152]()

### Windows Configuration

Windows builds generate:

- NSIS installer (with customization options)
- ZIP archive

```
"win": {
  "target": ["nsis", "zip"]
},
"nsis": {
  "allowToChangeInstallationDirectory": true,
  "oneClick": false,
  "perMachine": true
}
```

Sources: [package.json:182-195]()

## Environment Variables and Secrets

The CI/CD pipeline uses several GitHub secrets to handle sensitive information:

### macOS Secrets

- `CSC_KEY_PASSWORD`: Password for code signing certificate
- `CSC_LINK`: Base64-encoded signing certificate
- `APPLEID`: Apple Developer ID
- `APPLEIDPASS`: Apple Developer account password
- `TEAMID`: Apple Developer Team ID
- `PROVISION_PROFILE`: Base64-encoded provisioning profile

### Common Secrets

- `GITHUB_TOKEN`: GitHub token for publishing releases

Sources: [.github/workflows/main.yml:32-39](), [.github/workflows/main.yml:65]()

## Native Dependencies Handling

The Sharp image processing library requires special handling due to its native dependencies:

### Linux Build

```bash
rm -rf node_modules/sharp
SHARP_IGNORE_GLOBAL_LIBVIPS=1 npm install --arch=x64 --platform=linux --libc=glibc --build-from-source sharp
```

### macOS Build

```bash
rm -rf node_modules/sharp
npm install --platform=darwin --arch=x64 sharp
npm rebuild --platform=darwin --arch=arm64 sharp
```

This ensures that Sharp is compiled correctly for each target platform architecture. The special handling is necessary because Sharp contains native code that must be compiled specifically for each target platform and architecture to ensure optimal performance.

Sources: [.github/workflows/main.yml:25-27](), [.github/workflows/main.yml:47-51]()

## Publishing Configuration

Upscayl uses GitHub as its release provider, automatically publishing artifacts to GitHub Releases:

```
"publish": {
  "provider": "github"
}
```

This configuration enables Electron's auto-update feature, allowing users to receive updates automatically when new releases are published. The GitHub token provided in the workflow environment variables (`GH_TOKEN`) is used to authenticate with GitHub's API for publishing releases.

Sources: [package.json:200-202](), [.github/workflows/main.yml:28](), [.github/workflows/main.yml:38](), [.github/workflows/main.yml:65]()

## Relationship to Auto-Update Mechanism

The CI/CD pipeline directly supports Upscayl's auto-update functionality:

```mermaid
sequenceDiagram
    participant GA as "GitHub Actions"
    participant GR as "GitHub Releases"
    participant AU as "electron-updater"
    participant App as "Upscayl App"
    
    GA->>GR: Publish artifacts & release notes
    App->>AU: checkForUpdatesAndNotify()
    AU->>GR: Request latest release info
    GR->>AU: Return release metadata
    AU->>App: Notify of available update
    App->>GR: Download new version
    App->>App: Install update on restart
```

The auto-update mechanism uses the artifacts generated by the CI/CD process to deliver seamless updates to users. Upscayl implements this using the `electron-updater` module, which checks GitHub releases for new versions and handles the download and installation process.

Sources: [package.json:200-202](), [main/index.ts]()

## Asset Management

The CI/CD process handles inclusion of all required assets in the final application packages:

```
"extraFiles": [
  {
    "from": "resources/${os}/bin",
    "to": "resources/bin",
    "filter": ["**/*"]
  },
  {
    "from": "resources/models",
    "to": "resources/models",
    "filter": ["**/*"]
  }
]
```

This ensures that platform-specific binaries and AI models are properly included in the final application packages. The `${os}` variable is automatically replaced with the target platform name during the build process, allowing for platform-specific binaries to be included correctly.

The AI models included are the Real-ESRGAN models used for image upscaling, which are essential for the application's core functionality.

Sources: [package.json:82-104]()

## Artifact Naming Convention

Artifacts built by the CI/CD pipeline follow a consistent naming convention:

```
"artifactName": "${name}-${version}-${os}.${ext}"
```

For example: `upscayl-2.15.0-win.exe` or `upscayl-2.15.0-mac.dmg`

Sources: [package.json:76]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [1080p_banner.jpg](1080p_banner.jpg)
- [1080p_explainer.jpg](1080p_explainer.jpg)
- [download.jpg](download.jpg)
- [flatpak/org.upscayl.Upscayl.json](flatpak/org.upscayl.Upscayl.json)
- [flatpak/org.upscayl.Upscayl.metainfo.xml](flatpak/org.upscayl.Upscayl.metainfo.xml)
- [screen1.png](screen1.png)

</details>



This document covers the release workflow for Upscayl, including version management, automated builds, code signing, and distribution across multiple platforms and channels. The release process is primarily driven by GitHub Actions and supports Windows, macOS, and Linux distributions.

For information about build configuration and environment setup, see [Build Configuration](#6.1). For details about the CI/CD pipeline implementation, see [CI/CD Pipeline](#6.2).

## Release Trigger and Version Management

The release process is triggered by pushing Git tags that follow the pattern `v*` (e.g., `v2.9.1`). This automated approach ensures consistent versioning and eliminates manual release initiation.

### Release Workflow Overview

```mermaid
flowchart TD
    Developer["Developer"] --> Tag["git tag v*.*.*"]
    Tag --> Push["git push --tags"]
    Push --> Trigger["GitHub Actions Trigger"]
    Trigger --> Build["Parallel Platform Builds"]
    Build --> Sign["Code Signing & Notarization"]
    Sign --> Package["Package Creation"]
    Package --> Distribute["Multi-Channel Distribution"]
    
    Distribute --> GitHub["GitHub Releases"]
    Distribute --> Flatpak["Flathub"]
    Distribute --> MAS["Mac App Store"]
    Distribute --> Homebrew["Homebrew Cask"]
    Distribute --> AUR["Arch User Repository"]
```

**Sources:** [.github/workflows/main.yml:1-10]()

## CI/CD Pipeline Architecture

The GitHub Actions workflow consists of three parallel jobs that build platform-specific distributions. Each job runs on its respective platform to ensure native compilation and proper binary generation.

### Pipeline Job Structure

```mermaid
flowchart LR
    Trigger["Tag Push v*"] --> Parallel["Parallel Execution"]
    
    Parallel --> Linux["linux Job<br/>ubuntu-20.04"]
    Parallel --> macOS["macos Job<br/>macos-13"]
    Parallel --> Windows["windows Job<br/>windows-latest"]
    
    Linux --> LinuxSteps["• Install elfutils & rpm<br/>• Compile Sharp library<br/>• npm run publish-linux-app"]
    macOS --> macOSSteps["• Decode provision profile<br/>• Install Sharp (x64 & arm64)<br/>• npm run publish-mac-universal-app"]
    Windows --> WindowsSteps["• npm install<br/>• npm run publish-win-app"]
    
    LinuxSteps --> LinuxOut["Linux .deb, .rpm, .AppImage"]
    macOSSteps --> macOSOut["Universal macOS .dmg<br/>Code signed & notarized"]
    WindowsSteps --> WindowsOut["Windows .exe installer"]
```

**Sources:** [.github/workflows/main.yml:10-69]()

## Platform-Specific Build Processes

### Linux Build Process

The Linux build job performs several specialized tasks including system package installation and Sharp library compilation:

- Installs `elfutils` and `rpm` system packages for build tools
- Removes existing Sharp module and rebuilds it with specific architecture flags
- Uses `SHARP_IGNORE_GLOBAL_LIBVIPS=1` to ensure proper compilation
- Executes `publish-linux-app` script for final packaging

### macOS Build Process

The macOS build includes universal binary creation and code signing:

- Decodes provision profile from base64 encoded secret
- Compiles Sharp library for both x64 and ARM64 architectures
- Creates universal macOS application bundle
- Performs code signing and notarization using Apple Developer certificates

Environment variables required:
- `CSC_KEY_PASSWORD`: Certificate password
- `CSC_LINK`: Certificate file
- `APPLEID`: Apple ID for notarization
- `APPLEIDPASS`: App-specific password
- `TEAMID`: Apple Developer Team ID
- `PROVISION_PROFILE`: Base64 encoded provisioning profile

### Windows Build Process

The Windows build is the most straightforward, requiring only standard npm operations without additional system dependencies or signing requirements.

**Sources:** [.github/workflows/main.yml:11-68]()

## Distribution Channels

### GitHub Releases

The primary distribution method uses GitHub Releases, automatically created by the CI/CD pipeline. Each platform job publishes its artifacts using the `GH_TOKEN` secret.

### Flatpak Distribution

Flatpak packages are distributed through Flathub and defined by the manifest configuration:

```mermaid
flowchart TD
    Manifest["org.upscayl.Upscayl.json"] --> Runtime["freedesktop.Platform 22.08"]
    Manifest --> Base["Electron2.BaseApp"]
    Manifest --> Modules["Build Modules"]
    
    Modules --> Zypak["zypak<br/>Electron sandbox wrapper"]
    Modules --> Upscayl["upscayl binary<br/>Downloaded from GitHub Release"]
    
    Upscayl --> Extract["Extract & Install"]
    Extract --> Desktop["Desktop file creation"]
    Extract --> Icons["Icon installation"]
    Extract --> Metadata["Metadata installation"]
```

The Flatpak build references specific release versions and SHA256 checksums to ensure integrity.

### Additional Distribution Channels

- **Mac App Store**: Uses separate MAS build configuration with App Store specific entitlements
- **Homebrew**: Community-maintained cask formula
- **AUR (Arch User Repository)**: Community-maintained package for Arch Linux users

**Sources:** [flatpak/org.upscayl.Upscayl.json:1-62](), [flatpak/org.upscayl.Upscayl.metainfo.xml:1-130]()

## Release Metadata Management

### Version History Tracking

Release information is maintained in the Flatpak metadata file, which includes:

- Version numbers and release dates
- Changelog entries with feature descriptions
- Platform compatibility information
- License and project metadata

### Metadata Structure

| Field | Purpose | Example |
|-------|---------|---------|
| `version` | Release version tag | `v2.9.1` |
| `date` | Release date | `2023-10-28` |
| `description` | Changelog entries | Feature lists and bug fixes |

The metadata follows the AppStream specification and includes screenshots, project URLs, and content ratings.

**Sources:** [flatpak/org.upscayl.Upscayl.metainfo.xml:51-129]()

## Automated Release Checklist

When initiating a release, the following automated processes occur:

1. **Tag Validation**: Ensures tag follows `v*` pattern
2. **Dependency Installation**: Platform-specific build tools and libraries
3. **Sharp Library Compilation**: Platform-specific image processing library builds
4. **Code Signing**: macOS binaries are signed and notarized
5. **Package Creation**: Native installers for each platform
6. **GitHub Release**: Automated release creation with artifacts
7. **Distribution Updates**: Flatpak and other channels receive new version information

The entire process is designed to be fully automated, requiring only the initial tag push to trigger a complete multi-platform release cycle.

**Sources:** [.github/workflows/main.yml:1-69]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [renderer/components/sidebar/settings-tab/auto-update-toggle.tsx](renderer/components/sidebar/settings-tab/auto-update-toggle.tsx)
- [renderer/components/sidebar/settings-tab/enable-contributions-toggle.tsx](renderer/components/sidebar/settings-tab/enable-contributions-toggle.tsx)

</details>



This guide provides essential information for developers who want to contribute to Upscayl, focusing on setting up the development environment and understanding the contribution process. For information about the application architecture and core systems, see [Application Architecture](#2).

## Development Environment Setup

### Prerequisites

Before you begin development, ensure you have:

- Git for version control
- Node.js (preferably managed with Volta)
- A Vulkan-compatible GPU for testing upscaling functionality
- Platform-specific build tools (if building for distribution)

### Installation Steps

1. **Install Volta (recommended):**
   ```bash
   curl https://get.volta.sh | bash
   # Or follow instructions at https://volta.sh
   ```

   Upscayl uses Volta to manage Node.js versions (specified in `package.json`).

2. **Install Node.js using Volta:**
   ```bash
   volta install node@18.20.5
   ```

3. **Clone the repository:**
   ```bash
   git clone https://github.com/upscayl/upscayl
   cd upscayl
   ```

4. **Install dependencies:**
   ```bash
   npm install
   ```

5. **Start the development server:**
   ```bash
   npm run start
   # or
   npm run dev
   ```

This will compile TypeScript files and launch the application. Your logs will appear in the terminal.

Sources: [package.json:38-41](), [package.json:257-259]()

## Development Workflow

### Project Structure Diagram

```mermaid
graph TD
    subgraph "Core Application Structure"
        MainProcess["Electron Main Process"]
        Renderer["React Renderer Process"]
        Resources["Application Resources"]
        Common["Common Modules"]
    end
    
    subgraph "Main Process (main/)"
        MainIndex["index.ts - Entry point"]
        Commands["commands/ - IPC handlers"]
        Utils["utils/ - Utility functions"]
        UpscaylSpawner["spawnUpscayl.ts - Core upscaling process"]
    end
    
    subgraph "Renderer Process (renderer/)"
        Pages["pages/ - Next.js pages"]
        Components["components/ - UI components"]
        StateAtoms["atoms/ - Jotai state atoms"]
        Styles["styles/ - Tailwind CSS"]
        Lib["lib/ - Utility functions"]
    end
    
    subgraph "Common (common/)"
        Types["types.ts - Shared type definitions"]
        Constants["constants.ts - Shared constants"]
        FeatureFlags["feature-flags.ts - Feature toggles"]
    end
    
    subgraph "Resources (resources/)"
        Models["models/ - AI models"]
        Binaries["bin/ - Platform binaries"]
        Icons["icons/ - Application icons"]
        Entitlements["entitlements.*.plist - macOS entitlements"]
    end
    
    MainProcess --> MainIndex
    MainIndex --> Commands
    MainIndex --> Utils
    Utils --> UpscaylSpawner
    
    Renderer --> Pages
    Renderer --> Components
    Renderer --> StateAtoms
    Renderer --> Styles
    Renderer --> Lib
    
    Common --> Types
    Common --> Constants
    Common --> FeatureFlags
    
    Resources --> Models
    Resources --> Binaries
    Resources --> Icons
    Resources --> Entitlements
    
    MainProcess <--> Renderer
    MainProcess --> Resources
    MainProcess --> Common
    Renderer --> Resources
    Renderer --> Common
```

Sources: [package.json:37](), [package.json:196-199](), [renderer/tsconfig.json:17-22](), [resources/entitlements.mas.plist]()

### Development Process Flow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Git as "Git Repository"
    participant NPM as "NPM Scripts"
    participant TSC as "TypeScript Compiler"
    participant Electron as "Electron Process"
    participant Next as "Next.js Renderer"
    
    Dev->>Git: git clone repository
    Dev->>NPM: npm install
    NPM-->>Dev: Dependencies installed
    Dev->>NPM: npm run start
    NPM->>TSC: tsc (TypeScript compile)
    Note over TSC: Compiles main process code
    TSC->>Electron: Compiled JavaScript
    Electron->>Next: Start renderer process
    Next-->>Dev: Development environment running
    
    loop Development Cycle
        Dev->>Next: Make renderer changes
        Next-->>Dev: Hot reload UI changes
        Dev->>TSC: Make main process changes
        Dev->>NPM: npm run start (restart for main process changes)
        NPM->>TSC: Recompile TypeScript
        TSC->>Electron: Restart with new code
        Dev->>NPM: npm run build (to test production build)
        NPM->>TSC: tsc
        NPM->>Next: next build renderer
        NPM->>NPM: validate-schema
        NPM-->>Dev: Build verification
    end
    
    Dev->>Git: Commit and push changes
    Dev->>Git: Create pull request
```

Sources: [package.json:38-42](), [package.json:71]()

## Building and Packaging

Upscayl supports multiple build targets and platforms. The build process is handled by Electron Builder, which packages the application with all necessary resources.

### Available Build Commands

| Command | Description |
|---------|-------------|
| `npm run dist` | Build for all platforms |
| `npm run dist:win` | Build for Windows (exe) |
| `npm run dist:mac` | Build for macOS (universal) |
| `npm run dist:mac-arm64` | Build for macOS (Apple Silicon) |
| `npm run dist:linux` | Build for Linux (all formats) |
| `npm run dist:appimage` | Build Linux AppImage |
| `npm run dist:flatpak` | Build Linux Flatpak |
| `npm run dist:deb` | Build Debian package |
| `npm run dist:rpm` | Build RPM package |
| `npm run dist:zip` | Build Linux zip package |
| `npm run dist:mac-zip` | Build macOS zip package |
| `npm run dist:dmg` | Build macOS DMG |
| `npm run dist:mas` | Build for Mac App Store |
| `npm run dist:mas-dev` | Build for Mac App Store (development) |

For publishing to distribution channels:

| Command | Description |
|---------|-------------|
| `npm run publish-app` | Publish for all platforms |
| `npm run publish-linux-app` | Publish Linux builds |
| `npm run publish-win-app` | Publish Windows builds |
| `npm run publish-mac-universal-app` | Publish macOS universal builds |
| `npm run publish-mac-app` | Publish macOS x64 builds |
| `npm run publish-mac-arm-app` | Publish macOS arm64 builds |

Sources: [package.json:45-67](), [package.json:62-67]()

### Build Process Diagram

```mermaid
graph TD
    subgraph "Build Process"
        Start["npm run dist"]
        TSC["TypeScript Compilation (tsc)"]
        ValidateSchema["Schema Validation"]
        Next["Next.js Build (renderer)"]
        ElectronBuilder["Electron Builder"]
        Packaging["Package Application"]
        Result["Distribution Files"]
    end
    
    Start --> TSC
    TSC --> ValidateSchema
    ValidateSchema --> Next
    Next --> ElectronBuilder
    ElectronBuilder --> Packaging
    
    subgraph "Resources Bundled"
        Models["AI Models\n(resources/models/)"]
        Binaries["Platform-specific Binaries\n(resources/${os}/bin/)"]
        Icons["Application Icons\n(resources/icons/)"]
        Entitlements["Platform Entitlements\n(resources/entitlements.*.plist)"]
    end
    
    Packaging --> Models
    Packaging --> Binaries
    Packaging --> Icons
    Packaging --> Entitlements
    
    subgraph "Platform-Specific Steps"
        Notarize["macOS: Notarize App\n(notarize.js)"]
        CodeSign["macOS: Code Signing"]
        Entitlement["macOS: Apply Entitlements"]
    end
    
    ElectronBuilder --> Notarize
    ElectronBuilder --> CodeSign
    ElectronBuilder --> Entitlement
    
    Models --> Result
    Binaries --> Result
    Icons --> Result
    Notarize --> Result
    CodeSign --> Result
    Entitlement --> Result
    
    subgraph "Output Formats"
        Windows["Windows: .exe, .msi, .zip"]
        MacOS["macOS: .dmg, .zip, .pkg, App Store"]
        Linux["Linux: AppImage, Flatpak, .deb, .rpm, .zip"]
    end
    
    Result --> Windows
    Result --> MacOS
    Result --> Linux
```

Sources: [package.json:42-70](), [package.json:73-202](), [notarize.js:1-19](), [resources/entitlements.mas.plist]()

## Contributing Guidelines

### Pull Request Process

1. Fork the repository and create a feature branch
2. Make your changes, following the code style guidelines
3. Test your changes thoroughly
4. Submit a pull request with a clear description

### Contribution Workflow Diagram

```mermaid
graph TD
    subgraph "Contribution Process"
        Issue["Find/Create Issue"]
        Fork["Fork Repository"]
        Branch["Create Feature Branch"]
        Develop["Develop Solution"]
        Test["Test Changes"]
        Validate["Validate Schema"]
        PR["Submit Pull Request"]
        Review["Maintainer Review"]
        Merge["Merge into Main"]
    end
    
    Issue --> Fork
    Fork --> Branch
    Branch --> Develop
    Develop --> Test
    Test --> Validate
    Validate --> PR
    PR --> Review
    Review --> Merge
    
    subgraph "Issue Lifecycle"
        Open["Open Issue"]
        Discussion["Discussion"]
        InProgress["In Progress"]
        Stale["Stale (30 days inactive)"]
        Closed["Closed"]
    end
    
    Open --> Discussion
    Discussion --> InProgress
    InProgress --> Closed
    Open --> Stale
    Stale --> Closed
    
    subgraph "Testing Requirements"
        UnitTests["Unit Tests"]
        UITests["UI Testing"]
        PlatformTests["Platform-Specific Testing"]
        SchemaValidation["Schema Validation\n(npm run validate-schema)"]
    end
    
    Test --> UnitTests
    Test --> UITests
    Test --> PlatformTests
    Test --> SchemaValidation
```

Sources: [package.json:71](), [.gitignore:1-57]()

### Code Style Guidelines

- Use TypeScript for type safety
- Follow existing code patterns in the repository
- Keep components small and focused
- Use Tailwind CSS and DaisyUI for styling
- Use Jotai for state management
- Format code with Prettier (configured in the project)
- Comment complex logic to explain your approach

### Schema Validation

Before submitting a PR, run the schema validation to ensure all localization files and other schema-based resources are valid:

```bash
npm run validate-schema
```

This validation is also part of the build process and will fail the build if schemas are invalid.

Sources: [package.json:71]()

## Debugging Tips

### Electron Process Debugging

The Electron main process logs can be viewed in the terminal where you run `npm run start`. These logs are crucial for debugging issues related to file system operations, upscaling processes, and IPC communication.

For more detailed debugging, you can use the `DEBUG` environment variable:

```bash
cross-env DEBUG=* npm run start
```

This is especially useful when debugging build issues:

```bash
cross-env DEBUG=* npm run dist
```

Sources: [package.json:45]()

### Renderer Process Debugging

For the React renderer process:

1. Use Chrome DevTools by pressing `Ctrl+Shift+I` (or `Cmd+Option+I` on macOS) in the running application
2. Check the Console tab for errors and warnings
3. Use the Elements tab to inspect the UI components
4. Use the Network tab to debug network requests (for Upscayl Cloud API)
5. Use the React DevTools extension for component debugging

### Logging System

Upscayl uses `electron-log` for logging. This provides consistent logging across platforms and persists logs to disk for debugging production builds:

```mermaid
graph TD
    subgraph "Logging System"
        AppCode["Application Code"]
        ElectronLog["electron-log"]
        Console["Console Output"]
        FileSystem["Log Files on Disk"]
    end
    
    AppCode -->|"log.info()"| ElectronLog
    AppCode -->|"log.error()"| ElectronLog
    AppCode -->|"log.warn()"| ElectronLog
    AppCode -->|"log.debug()"| ElectronLog
    
    ElectronLog --> Console
    ElectronLog --> FileSystem
    
    subgraph "Log File Locations"
        Windows["Windows:\n%USERPROFILE%\\AppData\\Roaming\\Upscayl\\logs"]
        MacOS["macOS:\n~/Library/Logs/Upscayl"]
        Linux["Linux:\n~/.config/Upscayl/logs"]
    end
    
    FileSystem --> Windows
    FileSystem --> MacOS
    FileSystem --> Linux
```

Sources: [package.json:236]()

## Platform-Specific Development

### macOS Development

For macOS App Store development:
- Use `npm run dist:mas-dev` to create a development build for Mac App Store
- Note that App Store builds have special entitlements and restrictions

### Linux Development

When developing for Linux:
- Test on the specific distribution you're targeting if possible
- Use `npm run dist:appimage` for the most portable format during testing

### Windows Development

For Windows development:
- Ensure you have Administrator privileges when installing dependencies
- Use `npm run dist:win` to test Windows-specific packaging

## Additional Resources

- For model conversion and custom models, see the [Wiki](https://github.com/upscayl/upscayl/wiki)
- For troubleshooting during development, refer to the [Troubleshooting](https://github.com/upscayl/upscayl/wiki/Troubleshooting) page

Remember that Upscayl requires a Vulkan-compatible GPU to function correctly. Most integrated GPUs do not support the required features for the upscaling process.

---

# Page: Setup Development Environment

# Setup Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [next.config.js](next.config.js)
- [notarize.js](notarize.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [renderer/components/sidebar/settings-tab/auto-update-toggle.tsx](renderer/components/sidebar/settings-tab/auto-update-toggle.tsx)
- [renderer/components/sidebar/settings-tab/enable-contributions-toggle.tsx](renderer/components/sidebar/settings-tab/enable-contributions-toggle.tsx)
- [renderer/components/sidebar/upscayl-tab/upscayl-steps.tsx](renderer/components/sidebar/upscayl-tab/upscayl-steps.tsx)
- [renderer/tsconfig.json](renderer/tsconfig.json)
- [scripts/generate-schema.js](scripts/generate-schema.js)
- [scripts/validate-schema.js](scripts/validate-schema.js)
- [tsconfig.json](tsconfig.json)

</details>



This document provides a comprehensive guide for setting up a local development environment for Upscayl. It covers prerequisite installations, project setup, and development workflows needed to contribute to the codebase.

For information about the overall project structure, see [Project Structure](#1.1). For details about building and distributing the application, see [Build Configuration](#6.1).

## Prerequisites

Upscayl requires specific software versions and system dependencies to run properly in development mode.

### Node.js and Package Manager

The project uses Node.js version `18.20.5` as specified in [package.json:258-260](). Install the exact version using your preferred Node.js version manager:

| Tool | Installation Command |
|------|---------------------|
| Volta (Recommended) | `volta install node@18.20.5` |
| nvm | `nvm install 18.20.5 && nvm use 18.20.5` |
| Direct Download | Download from [Node.js official website](https://nodejs.org/) |

### System Dependencies

Upscayl requires platform-specific dependencies for AI processing:

| Platform | Requirements |
|----------|-------------|
| **All Platforms** | Vulkan-compatible GPU and drivers |
| **Linux** | `vulkan-tools`, `vulkan-utils`, build essentials |
| **macOS** | Xcode Command Line Tools, MoltenVK (included) |
| **Windows** | Visual Studio Build Tools, Vulkan SDK |

### Development Tools

Install these optional but recommended development tools:

- **TypeScript**: Global installation via `npm install -g typescript`
- **Git**: For version control and contribution workflow
- **Code Editor**: VS Code with TypeScript and React extensions

Sources: [package.json:258-260](), [package.json:204-224]()

## Development Environment Setup

### Clone and Install Dependencies

```mermaid
flowchart TD
    A["git clone repository"] --> B["cd upscayl"]
    B --> C["npm install"]
    C --> D["npm run tsc"]
    D --> E["npm run dev"]
    E --> F["Application Running"]
    
    C --> G["Dependencies Installed"]
    G --> H["Node Modules Structure"]
    H --> I["electron: ^33.2.1"]
    H --> J["next: ^15.2.4"]
    H --> K["react: ^18.3.1"]
    H --> L["typescript: ^4.8.4"]
```

**Installation Process:**

1. **Clone Repository**
   ```bash
   git clone https://github.com/upscayl/upscayl.git
   cd upscayl
   ```

2. **Install Dependencies**
   ```bash
   npm install
   ```
   This installs all dependencies from [package.json:225-257]() and [package.json:204-224]().

3. **Initial TypeScript Compilation**
   ```bash
   npm run tsc
   ```
   Compiles TypeScript files according to [tsconfig.json:1-26]().

Sources: [package.json:38-71](), [tsconfig.json:1-26]()

### Project Configuration Overview

The development environment uses multiple TypeScript configurations and build tools:

```mermaid
graph TB
    subgraph "Configuration Files"
        A["tsconfig.json<br/>Root TypeScript Config"]
        B["renderer/tsconfig.json<br/>Next.js TypeScript Config"]
        C["next.config.js<br/>Next.js Build Config"]
        D["package.json<br/>Project Dependencies & Scripts"]
    end
    
    subgraph "Path Mappings"
        E["@electron/* → ./electron/*"]
        F["@/* → ./renderer/*"]
        G["@common/* → ./common/*"]
        H["@components/* → ./renderer/components/*"]
    end
    
    A --> E
    A --> F
    A --> G
    B --> F
    B --> G
    B --> H
    
    subgraph "Build Outputs"
        I["./export/<br/>Compiled Electron Main"]
        J["renderer/.next/<br/>Next.js Build"]
        K["renderer/out/<br/>Static Export"]
    end
    
    A --> I
    C --> J
    C --> K
```

**Key Configuration Details:**

- **Root TypeScript Config** [tsconfig.json:12-16](): Maps `@electron/*`, `@/*`, and `@common/*` paths
- **Renderer TypeScript Config** [renderer/tsconfig.json:17-22](): Additional mappings for React components
- **Next.js Config** [next.config.js:5-16](): Static export mode with unoptimized images
- **Output Directories**: `./export` for main process, `renderer/out` for static files

Sources: [tsconfig.json:12-16](), [renderer/tsconfig.json:17-22](), [next.config.js:5-16]()

## Development Workflow

### Available Development Scripts

The project provides several npm scripts for different development tasks:

| Script | Command | Purpose |
|--------|---------|---------|
| **Development** | `npm run dev` | Start development server |
| **Alternative Start** | `npm start` | Same as `npm run dev` |
| **TypeScript Compilation** | `npm run tsc` | Compile TypeScript only |
| **Full Build** | `npm run build` | Build renderer + compile TypeScript |
| **Clean** | `npm run clean` | Remove build artifacts |

### Development Server Startup

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant NPM as "npm run dev"
    participant TSC as "TypeScript Compiler"
    participant Electron as "Electron Main Process"
    participant Next as "Next.js Dev Server"
    participant Browser as "Electron Renderer"
    
    Dev->>NPM: npm run dev
    NPM->>TSC: tsc compile
    TSC->>NPM: Compilation complete
    NPM->>Electron: electron . (start main)
    Electron->>Next: Initialize renderer process
    Next->>Browser: Load React application
    Browser->>Dev: Application ready for development
    
    Note over TSC,Electron: Files output to ./export/
    Note over Next,Browser: Hot reload enabled
```

**Startup Process Details:**

1. **TypeScript Compilation** [package.json:40-41](): Compiles files from `/electron` and `/common` to `/export`
2. **Electron Main Process**: Starts from [package.json:37]() entry point `export/electron/index.js`
3. **Renderer Process**: Next.js development server serves React application
4. **Hot Reload**: Changes to renderer files trigger automatic recompilation

Sources: [package.json:40-41](), [package.json:37]()

### File Watching and Hot Reload

The development environment supports different levels of file watching:

| Component | File Types | Reload Behavior |
|-----------|------------|-----------------|
| **Electron Main** | `*.ts` in `/electron`, `/common` | Manual restart required |
| **Next.js Renderer** | `*.tsx`, `*.ts` in `/renderer` | Automatic hot reload |
| **Shared Common** | `*.ts` in `/common` | Restart main, reload renderer |

## Project Structure for Development

### Source Directory Organization

```mermaid
graph TD
    subgraph "Source Directories"
        A["./electron/<br/>Main Process Code"]
        B["./renderer/<br/>Next.js React App"]
        C["./common/<br/>Shared Types & Utils"]
        D["./resources/<br/>Platform Binaries"]
    end
    
    subgraph "Build Outputs"
        E["./export/electron/<br/>Compiled Main Process"]
        F["./export/common/<br/>Compiled Shared Code"]
        G["./renderer/.next/<br/>Next.js Build Cache"]
        H["./renderer/out/<br/>Static Export"]
    end
    
    subgraph "Configuration"
        I["./package.json<br/>Dependencies & Scripts"]
        J["./tsconfig.json<br/>Root TS Config"]
        K["./renderer/tsconfig.json<br/>Renderer TS Config"]
        L["./next.config.js<br/>Next.js Config"]
    end
    
    A --> E
    B --> G
    B --> H
    C --> F
    
    I --> A
    I --> B
    J --> A
    J --> C
    K --> B
    L --> B
```

**Key Development Directories:**

- **`/electron`**: Contains Electron main process TypeScript files, IPC handlers, and system integrations
- **`/renderer`**: Next.js React application with components, pages, and UI logic
- **`/common`**: Shared TypeScript definitions, constants, and utilities used by both processes
- **`/resources`**: Platform-specific binaries (`upscayl-ncnn`) and AI models

Sources: [tsconfig.json:18-25](), [.gitignore:8-22]()

### Import Path Resolution

The TypeScript path mapping system allows clean imports across the codebase:

| Import Pattern | Resolves To | Usage Context |
|----------------|-------------|---------------|
| `@electron/*` | `./electron/*` | Main process imports |
| `@/*` | `./renderer/*` | Renderer process imports |
| `@common/*` | `./common/*` | Cross-process shared code |
| `@components/*` | `./renderer/components/*` | React component imports |

**Example Import Usage:**
```typescript
// In main process
import { ELECTRON_COMMANDS } from '@common/electron-commands';

// In renderer process  
import { useAtom } from '@/atoms/user-settings-atom';
import Button from '@components/ui/button';
```

Sources: [tsconfig.json:12-16](), [renderer/tsconfig.json:17-22]()

## Common Development Tasks

### Building for Testing

For testing the complete application without development tools:

```bash
# Full production build
npm run build

# Package application (without distribution)
npm run pack-app
```

The build process follows this sequence defined in [package.json:42-45]():

1. **TypeScript Compilation**: `tsc` compiles main process code
2. **Schema Validation**: `npm run validate-schema` validates translation files
3. **Next.js Build**: `next build renderer` creates optimized React bundle
4. **Electron Builder**: `electron-builder --dir` packages the application

### Schema Validation

The project includes automatic validation for translation files using [scripts/validate-schema.js:1-37]():

```bash
npm run validate-schema
```

This ensures all locale files in `renderer/locales/` match the structure of the base English translation file.

### Debugging and Logging

During development, utilize these debugging approaches:

| Component | Debug Method | Output Location |
|-----------|-------------|-----------------|
| **Electron Main** | `console.log()` | Terminal running `npm run dev` |
| **Renderer Process** | `console.log()` | Electron DevTools Console |
| **IPC Communication** | Electron IPC debugging | Both main and renderer logs |

Access renderer DevTools via `Ctrl+Shift+I` (Windows/Linux) or `Cmd+Option+I` (macOS) in the Electron window.

Sources: [scripts/validate-schema.js:1-37](), [package.json:42-45]()

## Environment Variables and Configuration

### Development Environment Files

Create these optional environment files for development configuration:

| File | Purpose | Gitignored |
|------|---------|------------|
| `.env` | General environment variables | Yes |
| `.env.local` | Local development overrides | Yes |
| `.env.development.local` | Development-specific variables | Yes |

### Platform-Specific Development

Different platforms may require additional setup for the AI processing binaries:

**Linux Development:**
- Ensure Vulkan drivers are installed: `sudo apt install vulkan-tools vulkan-utils`
- Verify GPU compatibility: `vulkaninfo`

**macOS Development:**
- Install Xcode Command Line Tools: `xcode-select --install`
- Enable developer tools if needed for notarization testing

**Windows Development:**
- Install Visual Studio Build Tools with C++ support
- Install Vulkan SDK from LunarG

Sources: [.gitignore:32-37](), [package.json:106-127]()

## Troubleshooting Common Issues

### TypeScript Compilation Errors

If TypeScript compilation fails:

1. **Clean and reinstall dependencies:**
   ```bash
   npm run clean
   rm -rf node_modules package-lock.json
   npm install
   ```

2. **Check path mappings** in [tsconfig.json:12-16]() and [renderer/tsconfig.json:17-22]()

3. **Verify Node.js version** matches [package.json:258-260]()

### Electron Application Won't Start

Common startup issues and solutions:

| Problem | Solution |
|---------|----------|
| **"Module not found"** | Run `npm run tsc` to compile TypeScript |
| **"Permission denied"** | Check file permissions on `/resources` binaries |
| **"Vulkan not available"** | Install GPU drivers and Vulkan support |

### Next.js Build Failures

If the renderer build fails:

1. **Check Next.js configuration** in [next.config.js:5-16]()
2. **Verify React/TypeScript compatibility** in dependencies
3. **Clear Next.js cache**: `rm -rf renderer/.next`

Sources: [package.json:39](), [next.config.js:5-16](), [.gitignore:15-22]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [README.md](README.md)
- [electron/utils/show-notification.ts](electron/utils/show-notification.ts)
- [upscayl.mp4](upscayl.mp4)

</details>



This document outlines the processes, standards, and guidelines for contributing to the Upscayl project. It covers everything from reporting bugs and suggesting features to submitting code changes and participating in the development community.

For information about setting up the development environment, see [Setup Development Environment](#7.1). For details about the overall project architecture that contributors should understand, see [Application Architecture](#2).

## Types of Contributions

Upscayl welcomes various types of contributions from the community:

| Contribution Type | Description | Entry Point |
|------------------|-------------|-------------|
| Bug Reports | Report issues with the application | [GitHub Issues](https://github.com/upscayl/upscayl/issues) |
| Feature Requests | Suggest new functionality | GitHub Issues |
| Code Contributions | Submit bug fixes or new features | Pull Requests |
| Documentation | Improve documentation and guides | Pull Requests |
| Translations | Add or improve i18n support | Pull Requests |
| Model Contributions | Contribute AI models | [Custom Models Repository](https://github.com/upscayl/custom-models) |

## Contribution Workflow

### Overall Contribution Process

```mermaid
flowchart TD
    IDEA["Contributor Idea"]
    ISSUE["GitHub Issue Creation"]
    DISCUSSION["Community Discussion"]
    FORK["Fork Repository"]
    BRANCH["Create Feature Branch"]
    CODE["Write Code"]
    TEST["Local Testing"]
    PR["Create Pull Request"]
    REVIEW["Code Review Process"]
    CI["GitHub Actions CI"]
    MERGE["Merge to Main"]
    RELEASE["Release Process"]
    
    IDEA --> ISSUE
    ISSUE --> DISCUSSION
    DISCUSSION --> FORK
    FORK --> BRANCH
    BRANCH --> CODE
    CODE --> TEST
    TEST --> PR
    PR --> REVIEW
    PR --> CI
    REVIEW --> MERGE
    CI --> MERGE
    MERGE --> RELEASE
    
    REVIEW --> CODE
    CI --> CODE
```

Sources: [README.md:162-181](), [.github/workflows/](), [.github/ISSUE_TEMPLATE/bug_report.yml]()

### Issue Lifecycle Management

```mermaid
stateDiagram-v2
    [*] --> Open
    Open --> Triaged: "Label Assignment"
    Triaged --> InProgress: "Assignee Added"
    Triaged --> Stale: "30 days inactive"
    InProgress --> PullRequest: "PR Created"
    PullRequest --> Merged: "Review Approved"
    PullRequest --> Closed: "PR Declined"
    Stale --> Closed: "5 days after stale"
    Stale --> Open: "Activity Detected"
    Merged --> [*]
    Closed --> [*]
    
    note right of Stale
        Automated by stale.yml
        workflow every 24 hours
    end note
```

Sources: [.github/workflows/stale.yml:1-27](), [.github/ISSUE_TEMPLATE/bug_report.yml]()

## Bug Reporting Process

### Required Information

Before submitting a bug report, contributors must complete the structured checklist defined in the issue template:

| Field | Description | Required |
|-------|-------------|----------|
| Troubleshooting Verification | Confirm all troubleshooting steps attempted | Yes |
| Issue Search | Verify issue hasn't been reported | Yes |
| Bug Description | Clear description of the problem | Yes |
| Reproduction Steps | Step-by-step reproduction guide | Yes |
| Version Information | Upscayl version or commit hash | Yes |
| Platform | Operating system and distribution method | Yes |
| OS Version | Specific OS version details | Yes |
| GPU Information | Graphics card specifications | Yes |
| Expected Behavior | What should have happened | No |
| Screenshots | Visual evidence of the issue | No |
| Logs | Application logs from the issue | Yes |

### Bug Report Template Structure

The bug reporting process is automated through GitHub's issue template system:

```mermaid
flowchart LR
    USER["User Reports Bug"]
    TEMPLATE["bug_report.yml Template"]
    VALIDATION["Required Field Validation"]
    TRIAGE["Maintainer Triage"]
    LABELS["Label Assignment"]
    
    subgraph "Required Checks"
        TROUBLESHOOT["Troubleshooting Guide Completed"]
        SEARCH["Existing Issues Searched"]
        LOGS["Application Logs Provided"]
    end
    
    USER --> TEMPLATE
    TEMPLATE --> TROUBLESHOOT
    TEMPLATE --> SEARCH
    TEMPLATE --> LOGS
    VALIDATION --> TRIAGE
    TRIAGE --> LABELS
    
    TROUBLESHOOT --> VALIDATION
    SEARCH --> VALIDATION
    LOGS --> VALIDATION
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-78]()

## Code Standards and Practices

### Project Structure Understanding

Contributors should familiarize themselves with the codebase organization:

```mermaid
graph TB
    subgraph "Main Process (Electron)"
        MAIN_INDEX["electron/index.ts"]
        COMMANDS["electron/commands/"]
        UTILS["electron/utils/"]
        CONFIG["electron/utils/config-variables.ts"]
    end
    
    subgraph "Renderer Process (Next.js)"
        PAGES["renderer/pages/"]
        COMPONENTS["renderer/components/"]
        ATOMS["renderer/atoms/"]
        LOCALES["renderer/locales/"]
    end
    
    subgraph "Build Configuration"
        PACKAGE["package.json"]
        ELECTRON_BUILDER["electron-builder config"]
        WORKFLOWS[".github/workflows/"]
    end
    
    subgraph "Platform Packages"
        FLATPAK["flatpak/org.upscayl.Upscayl.json"]
        MAS["mas.json"]
    end
    
    MAIN_INDEX --> COMMANDS
    MAIN_INDEX --> UTILS
    COMMANDS --> CONFIG
    
    PAGES --> COMPONENTS
    COMPONENTS --> ATOMS
    ATOMS --> LOCALES
    
    PACKAGE --> ELECTRON_BUILDER
    WORKFLOWS --> FLATPAK
    WORKFLOWS --> MAS
```

Sources: [Project Structure](#1.1), [renderer/](), [electron/](), [.github/workflows/]()

### Development Commands

| Command | Purpose | Usage |
|---------|---------|-------|
| `npm install` | Install dependencies | Required before development |
| `npm run start` | Start development server | Local development and testing |
| `npm run dist` | Build production packages | Package verification |
| `npm run publish-app` | Publish release | Maintainers only |

Sources: [README.md:175-195]()

### Code Quality Requirements

1. **Type Safety**: The project uses TypeScript throughout both main and renderer processes
2. **Linting**: Code must pass ESLint checks configured for the project
3. **Testing**: Changes should include appropriate tests where applicable
4. **Documentation**: New features require documentation updates

## Pull Request Process

### PR Submission Guidelines

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant FORK as "Forked Repo"
    participant MAIN as "Main Repository"
    participant CI as "GitHub Actions"
    participant REV as "Maintainers"
    
    DEV->>FORK: "git clone fork"
    DEV->>FORK: "git checkout -b feature-branch"
    DEV->>FORK: "Implement changes"
    DEV->>FORK: "git push origin feature-branch"
    DEV->>MAIN: "Create Pull Request"
    
    MAIN->>CI: "Trigger automated builds"
    CI-->>MAIN: "Build status report"
    
    MAIN->>REV: "Request review"
    REV-->>MAIN: "Review feedback"
    
    alt "Changes needed"
        REV->>DEV: "Request modifications"
        DEV->>FORK: "Implement feedback"
        DEV->>MAIN: "Update PR"
    else "Approved"
        REV->>MAIN: "Approve and merge"
    end
```

Sources: [README.md:162-195](), [.github/workflows/]()

### Review Criteria

Maintainers evaluate pull requests based on:

1. **Functionality**: Does the change work as intended?
2. **Code Quality**: Is the code well-structured and maintainable?
3. **Performance**: Does it impact application performance?
4. **Compatibility**: Works across supported platforms?
5. **Documentation**: Are changes properly documented?
6. **Tests**: Are tests included and passing?

## Automated Issue Management

The project uses automated workflows to maintain issue hygiene:

### Stale Issue Handling

```mermaid
flowchart TD
    CRON["Daily Cron Job (0 0 * * *)"]
    SCAN["Scan All Issues/PRs"]
    CHECK_AGE["Check Last Activity"]
    
    subgraph "Issue Processing"
        ISSUE_STALE["Mark stale after 30 days"]
        ISSUE_CLOSE["Close after 5 more days"]
        ISSUE_EXEMPT["Exempt if labeled HIGH PRIORITY or help-wanted"]
    end
    
    subgraph "PR Processing"
        PR_STALE["Mark stale after 45 days"]
        PR_CLOSE["Close after 10 more days"]
        PR_EXEMPT["Exempt if assigned to maintainers"]
    end
    
    CRON --> SCAN
    SCAN --> CHECK_AGE
    CHECK_AGE --> ISSUE_STALE
    CHECK_AGE --> PR_STALE
    
    ISSUE_STALE --> ISSUE_CLOSE
    ISSUE_STALE --> ISSUE_EXEMPT
    
    PR_STALE --> PR_CLOSE
    PR_STALE --> PR_EXEMPT
```

Sources: [.github/workflows/stale.yml:1-27]()

### Exempt Categories

The automated system respects certain categories:

| Type | Exemption Rules | Reason |
|------|----------------|---------|
| High Priority Issues | `HIGH PRIORITY` label | Critical bugs or features |
| Help Wanted | `help-wanted` label | Community contribution opportunities |
| Assigned Issues | Assigned to `aaronliu0130`, `NayamAmarshe`, or `TGS963` | Active maintainer work |

Sources: [.github/workflows/stale.yml:25-26]()

## Communication Channels

### Official Channels

| Platform | Purpose | Link |
|----------|---------|------|
| GitHub Issues | Bug reports and feature requests | Repository issues tab |
| GitHub Discussions | General discussion and questions | Repository discussions |
| Telegram | Community chat | @iamnayam |
| X (Twitter) | Project updates | @upscayl |

Sources: [README.md:44-50]()

### Maintainer Contact

The project is maintained by:
- **NayamAmarshe** - Core maintainer
- **TGS963** - Core maintainer  
- **aaronliu0130** - Community support

Sources: [README.md:229](), [.github/workflows/stale.yml:26]()

## Special Contribution Areas

### Custom AI Models

Contributors can extend Upscayl's capabilities by:
1. Converting new AI models using the conversion guide
2. Contributing to the [custom-models repository](https://github.com/upscayl/custom-models)
3. Testing model compatibility across platforms

### Internationalization

The project supports multiple languages through the i18n system located in [`renderer/locales/`](). Contributors can:
1. Add new language files
2. Improve existing translations
3. Test language switching functionality

### Platform-Specific Features

Platform maintainers can contribute to:
- **Flatpak**: [`flatpak/org.upscayl.Upscayl.json`]()
- **macOS App Store**: [`mas.json`]()
- **Windows**: Platform-specific notification handling
- **Linux**: Distribution-specific packaging

Sources: [README.md:146-149](), [flatpak/](), [mas.json](), [electron/utils/show-notification.ts:8-24]()