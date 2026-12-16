<!-- source: DeepWiki mcp.deepwiki.com · repo PortSwigger/mcp-server · page 7 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.gradle.kts](build.gradle.kts)
- [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt](src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt)

</details>



This guide provides comprehensive information for developers who want to modify, extend, or contribute to the Burp MCP Server Extension. It covers project structure, build processes, and development workflows.

For information about the overall system architecture, see [Architecture](#2). For details about the tool registration system and creating new tools, see [Tool Registration System](#5.6). For testing the extension, see [Testing](#8).

## Overview

The Burp MCP Server Extension is a Kotlin-based Burp Suite extension that exposes Burp functionality through the Model Context Protocol. The codebase uses:

- **Language**: Kotlin 2.2 targeting JVM 21 [[build.gradle.kts:68-70]]()
- **Build System**: Gradle 9.2.0 with Kotlin DSL [[build.gradle.kts:149-150]]()
- **Server Framework**: Ktor [[build.gradle.kts:35-35]]()
- **Protocol SDK**: MCP Kotlin SDK [[build.gradle.kts:49-49]]()
- **Burp API**: Montoya API [[build.gradle.kts:44-44]]()

The project follows a standard Gradle project structure with custom build tasks for embedding the Stdio proxy JAR into the final artifact.

**Sources**: [build.gradle.kts:32-75](), [build.gradle.kts:149-152]()

## Project Structure

For a detailed breakdown of the directory layout and source files, see [Project Structure](#7.1).

### Package Organization

The codebase is organized into logical packages under `net.portswigger.mcp`:

| Package | Purpose | Key Classes |
|---------|---------|-------------|
| Root | Extension lifecycle and server management | `ExtensionBase`, `KtorServerManager`, `ProxyJarManager` [[src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:12-20]]() |
| `config` | Configuration UI and persistence | `ConfigUi`, `McpConfig` [[src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:5-6]]() |
| `providers` | Installation provider system | `ClaudeDesktopProvider`, `ManualProxyInstallerProvider` [[src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:7-8]]() |

### Extension Initialization Flow

The `ExtensionBase` class implements `BurpExtension` and serves as the entry point. It orchestrates the creation of the configuration layer, server manager, and UI components.

**Title**: Extension Initialization Flow

```mermaid
graph TD
    subgraph "Burp Suite Platform"
        B["Burp Montoya Runtime"]
    end

    subgraph "net.portswigger.mcp"
        EB["ExtensionBase.kt"]
        MC["McpConfig.kt"]
        KSM["KtorServerManager.kt"]
        PJM["ProxyJarManager.kt"]
        CUI["ConfigUi.kt"]
    end

    B -->|"initialize(api)"| EB
    EB -->|"creates"| MC
    EB -->|"creates"| KSM
    EB -->|"creates"| PJM
    EB -->|"creates"| CUI
    
    CUI -->|"onEnabledToggled"| KSM
    EB -->|"registerSuiteTab"| B
    EB -->|"registerUnloadingHandler"| B
```

**Sources**: [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:12-56]()

## Building from Source

The build process is managed by Gradle and includes a specialized task to bundle the Stdio proxy. For step-by-step instructions and dependency details, see [Building from Source](#7.2).

### Build Pipeline

The build uses the `shadowJar` plugin to create a fat JAR and a custom `EmbedProxyJarTask` to inject the proxy component.

**Title**: Gradle Build Pipeline

```mermaid
graph LR
    subgraph "Build Phase"
        S["Kotlin Source"] -->|"compileKotlin"| C["Classes"]
        C -->|"shadowJar"| SJ["burp-mcp-all.jar (Fat)"]
    end

    subgraph "Injection Phase"
        LP["libs/mcp-proxy-all.jar"] -->|"embedProxyJar"| SJ
        SJ -->|"jar uf"| F["Final Extension JAR"]
    end
```

**Sources**: [build.gradle.kts:3-30](), [build.gradle.kts:98-137]()

## UI Components and Design System

The extension's UI is built using Java Swing, following a structured design system to maintain consistency with Burp Suite's look and feel. For details on the `Design` object and UI component patterns, see [UI Components and Design System](#7.3).

### Configuration UI Structure

The `ConfigUi` class manages the "MCP" tab, acting as the bridge between user settings and the underlying `KtorServerManager`.

**Title**: UI and Server State Management

```mermaid
graph TD
    CUI["ConfigUi.kt"]
    MC["McpConfig.kt"]
    KSM["KtorServerManager.kt"]
    
    CUI -->|"updates"| MC
    CUI -->|"calls start/stop"| KSM
    KSM -->|"callback updates state"| CUI
```

**Sources**: [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:22-41]()

## Development Workflow

### Adding New Tools
To add a new MCP tool, define the tool logic in the `tools` package and ensure it is registered during server initialization. Tools typically interact with the `MontoyaApi` provided during extension startup.

### Lifecycle Management
The extension registers an unloading handler to ensure the server is stopped and resources are cleaned up when the extension is removed or Burp Suite closes.

```kotlin
api.extension().registerUnloadingHandler {
    serverManager.shutdown()
    configUi.cleanup()
    config.cleanup()
}
```

**Sources**: [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:45-49]()

---

