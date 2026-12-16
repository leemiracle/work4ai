<!-- source: DeepWiki mcp.deepwiki.com · repo upscayl/upscayl · page 1 Overview · fetched 2026-11-19 -->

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

