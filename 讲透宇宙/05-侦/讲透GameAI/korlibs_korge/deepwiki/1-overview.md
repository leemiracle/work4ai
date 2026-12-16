<!-- source: DeepWiki mcp.deepwiki.com · repo korlibs/korge · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- build.gradle.kts
- gradle.properties
- settings.gradle.kts

</details>



This document provides a comprehensive introduction to KorGE, a modern multiplatform game engine written entirely in Kotlin. It covers the engine's architecture, core features, and how various components work together to provide a cohesive game development environment. For detailed information about the build system, see [Build System](#2), and for specifics on multiplatform support, refer to [Multiplatform Support](#3).

## What is KorGE?

KorGE is a modern game engine that enables developers to create games in Kotlin and deploy them across multiple platforms from a single codebase. It's designed to be lightweight, easy to use, and fully integrated with the Kotlin ecosystem.

Key features include:
- **Hot Reloading**: See changes immediately without restarting the application
- **100% Kotlin**: Designed from the ground up to use modern Kotlin features
- **Multiplatform**: Targets JVM (desktop/Android), JavaScript, WebAssembly, iOS, and more
- **Small Footprint**: No external dependencies, using only platform-available libraries
- **Debugging Support**: Live debugging for games
- **KProject Support**: Share and reuse code and resources via GitHub

Sources: [README.md:20-41]()

## System Architecture

KorGE is structured as a collection of libraries and tools that work together to provide a complete game development environment.

### High-Level Architecture

```mermaid
flowchart TD
    A["KorGE Engine"] --> B["Core Libraries"]
    A --> C["Build System"]
    A --> D["Multiplatform Support"]
    
    B --> B1["korge-core"]
    B --> B2["korio (I/O)"]
    B --> B3["korim (Images)"]
    B --> B4["korau (Audio)"]
    B --> B5["korma (Math)"]
    B --> B6["kmem (Memory)"]
    
    C --> C1["Gradle Plugin"]
    C --> C2["Resource Processors"]
    
    D --> D1["JVM Target"]
    D --> D2["JavaScript Target"]
    D --> D3["WebAssembly Target"]
    D --> D4["iOS Target"]
    D --> D5["Android Target"]
```

The architecture is designed around a set of independent libraries that together form the KorGE ecosystem. The engine uses Kotlin Multiplatform to abstract platform-specific implementations while maintaining a consistent API across all targets.

Sources: [settings.gradle.kts:28-40](), [README.md:20-41]()

### Build System Components

KorGE employs a sophisticated build system based on Gradle, with custom plugins to streamline the development process.

```mermaid
flowchart LR
    A["Project"] --> B["settings.gradle.kts"]
    A --> C["build.gradle.kts"]
    A --> D["gradle.properties"]
    
    B --> E["Project Structure Definition"]
    C --> F["RootKorlibsPlugin Configuration"]
    D --> G["Build Properties"]
    
    F --> H["KorgeExtension"]
    H --> I["Target Configuration"]
    H --> J["Resource Processing"]
    H --> K["Dependency Management"]
    
    I --> I1["targetJvm()"]
    I --> I2["targetJs()"]
    I --> I3["targetWasmJs()"]
    I --> I4["targetAndroid()"]
    I --> I5["targetIos()"]
```

The build system handles platform-specific configurations, resource processing, and dependency management, making it easier for developers to target multiple platforms without dealing with the underlying complexity.

Sources: [build.gradle.kts:1-10](), [settings.gradle.kts:1-15](), [gradle.properties:1-80]()

## Core Libraries

KorGE is organized into several core libraries, each with a specific purpose:

| Library | Purpose |
|---------|---------|
| korge-core | Core game engine components and rendering |
| korio | Input/Output abstractions, asynchronous operations |
| korim | Image loading, processing, and rendering |
| korau | Audio loading and playback |
| korma | Mathematics utilities for 2D/3D operations |
| kmem | Memory management utilities |

These libraries are designed to be used together but can also be used independently in non-game projects that require specific functionality (e.g., using korim for image processing in a non-game application).

Sources: [settings.gradle.kts:28-40]()

## Multiplatform Support

KorGE leverages Kotlin Multiplatform to target multiple platforms from a single codebase. The build system configures each target platform with appropriate settings and dependencies.

```mermaid
flowchart TD
    A["Kotlin Source Code"] --> B["Kotlin Multiplatform Compiler"]
    
    B --> C["JVM Bytecode"]
    B --> D["JavaScript"]
    B --> E["WebAssembly"]
    B --> F["Native Binaries"]
    
    C --> C1["Desktop JVM"]
    C --> C2["Android"]
    
    D --> D1["Browser JS"]
    
    E --> E1["Browser WASM"]
    
    F --> F1["iOS"]
    F --> F2["macOS Native"]
    F --> F3["Windows Native"]
    F --> F4["Linux Native"]
```

The engine uses platform-specific implementations where necessary (e.g., rendering backends, audio systems) while maintaining a consistent API across all platforms. This allows developers to write most of their code once and have it work everywhere.

Sources: [gradle.properties:7-11](), [README.md:32-33]()

## Development Workflow

KorGE is designed to facilitate a productive development workflow:

1. **Setup**: Developers can use the KorGE IntelliJ Plugin or clone a template project to get started quickly
2. **Development**: Code is written once in Kotlin and can be tested immediately on the JVM
3. **Hot Reloading**: Changes are visible immediately without restarting the application
4. **Debugging**: Full debugging support is available, especially on JVM targets
5. **Deployment**: The build system handles packaging and deployment to various platforms

For local development and testing, KorGE provides a sandbox environment:

```mermaid
flowchart LR
    A["Developer"] -->|"Makes changes"| B["Source Code"]
    B --> C["Hot Reloading Agent"]
    C -->|"Updates running application"| D["Running Game"]
    D -->|"Visual feedback"| A
    
    B -->|"./gradlew :korge-sandbox:runJvm"| E["JVM Target"]
    B -->|"./gradlew :korge-sandbox:runJs"| F["JS Target"]
    B -->|"./gradlew :korge-sandbox:runAndroidRelease"| G["Android Target"]
    B -->|"./gradlew :korge-sandbox:runIosDeviceRelease"| H["iOS Target"]
```

This workflow allows developers to iterate quickly during development and then deploy to multiple platforms when ready.

Sources: [README.md:59-71]()

## Project Organization

KorGE and its related libraries are organized in a monorepo structure, making it easier to develop and maintain the ecosystem as a whole.

```mermaid
flowchart TD
    A["korge-root"] --> B["korge"]
    A --> C["korge-core"]
    A --> D["korge-gradle-plugin"]
    A --> E["korge-gradle-plugin-common"]
    A --> F["korge-gradle-plugin-settings"]
    A --> G["korge-reload-agent"]
    A --> H["korge-ipc"]
    A --> I["korge-sandbox"]
    A --> J["korge-benchmarks (optional)"]
```

The modular structure allows developers to use only the components they need, while also making it easier to contribute to specific parts of the ecosystem.

Sources: [settings.gradle.kts:28-40]()

## Extending KorGE

KorGE can be extended through KProjects - reusable components and plugins that can be shared via GitHub. The KorGE Store (https://store.korge.org/) provides a catalog of extensions created by the community.

For developers looking to create games with KorGE, refer to the [Development Guide](#5) for detailed information on setting up the development environment, using hot reloading, and processing resources.

Sources: [README.md:73-79]()

---

