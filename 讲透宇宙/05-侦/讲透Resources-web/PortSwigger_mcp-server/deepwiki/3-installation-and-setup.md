<!-- source: DeepWiki mcp.deepwiki.com · repo PortSwigger/mcp-server · page 3 Installation and Setup · fetched 2026-11-16 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BappDescription.html](BappDescription.html)
- [BappManifest.bmf](BappManifest.bmf)
- [README.md](README.md)
- [build.gradle.kts](build.gradle.kts)

</details>



This document covers installing the Burp MCP Server extension into Burp Suite and performing initial configuration. This includes obtaining the extension JAR file, loading it into Burp Suite, and configuring the basic server settings. For information about connecting AI clients like Claude Desktop, see [Provider System](#4). For details about available tools and their capabilities, see [MCP Tools](#5).

## Prerequisites

The Burp MCP Server extension requires:

| Requirement | Details |
|------------|---------|
| **Burp Suite Version** | Platform version 2 or later [BappManifest.bmf:7]() |
| **Supported Editions** | Both Pro and Community [BappManifest.bmf:13]() |
| **Java** | Java must be installed and available in system PATH [README.md:28]() |
| **jar Command** | Required for building from source [README.md:29]() |
| **JVM Target** | Runtime requires JVM 21 compatibility [build.gradle.kts:70]() |

The extension is distributed as a single JAR file named `burp-mcp-all.jar` that contains all dependencies and the embedded MCP proxy server.

**Sources:** [BappManifest.bmf:1-14](), [README.md:24-29](), [build.gradle.kts:56-75]()

## Obtaining the Extension

### Downloading Pre-Built JAR

The extension can be obtained from:
- BApp Store within Burp Suite (search for "MCP Server")
- GitHub Releases page for the repository

### Building from Source

To build the extension from source code:

```bash
# Clone the repository
git clone https://github.com/PortSwigger/mcp-server.git

# Navigate to project directory
cd mcp-server

# Build the extension JAR
./gradlew embedProxyJar
```

The build output is located at `build/libs/burp-mcp-all.jar` [README.md:48]().

**Build Process Overview**

```mermaid
flowchart TD
    subgraph "SourceCode"
        [src/main/kotlin/]
    end
    
    subgraph "GradleBuild"
        ["./gradlew embedProxyJar"]
        ["shadowJar Task"]
        ["EmbedProxyJarTask"]
    end
    
    subgraph "ExternalResources"
        ["libs/mcp-proxy-all.jar"]
    end
    
    subgraph "Output"
        ["build/libs/burp-mcp-all.jar"]
    end

    SourceCode --> ["shadowJar Task"]
    ["shadowJar Task"] --> |"Creates fat JAR"| ["EmbedProxyJarTask"]
    ExternalResources --> |"Embedded via jar uf"| ["EmbedProxyJarTask"]
    ["EmbedProxyJarTask"] --> Output
```

The `embedProxyJar` task performs two operations [build.gradle.kts:3-30]():

1. **shadowJar Phase**: Compiles Kotlin source and bundles runtime dependencies (Ktor server, MCP Kotlin SDK, kotlinx-serialization) into a fat JAR [build.gradle.kts:98-129](). The Burp Montoya API is marked as `compileOnly` as it is provided by Burp Suite at runtime [build.gradle.kts:44]().

2. **Embedding Phase**: The `EmbedProxyJarTask` uses the `jar` command with the `uf` (update file) flag to add `libs/mcp-proxy-all.jar` as an embedded resource within the shadow JAR [build.gradle.kts:23-26]().

**Sources:** [README.md:31-48](), [build.gradle.kts:3-30](), [build.gradle.kts:98-129](), [BappManifest.bmf:11-12]()

## Loading the Extension into Burp Suite

**Extension Loading Procedure**

```mermaid
sequenceDiagram
    participant User
    participant BurpUI["Burp Suite UI"]
    participant ExtLoader["Burp Extension Loader"]
    participant ExtBase["net.portswigger.mcp.ExtensionBase"]
    
    User->>BurpUI: "Navigate to Extensions tab"
    User->>BurpUI: "Click 'Add' button"
    User->>BurpUI: "Set type to 'Java'"
    User->>BurpUI: "Select burp-mcp-all.jar"
    
    BurpUI->>ExtLoader: "Load JAR file"
    ExtLoader->>ExtBase: "initialize(MontoyaApi)"
    Note over ExtBase: "Entry point defined in BappManifest.bmf"
    
    ExtBase-->>BurpUI: "Register MCP Tab"
    BurpUI->>User: "MCP tab appears"
```

**Steps:**

1. **Open Burp Suite**: Launch the application.
2. **Access the Extensions Tab**: Navigate to the `Extensions` tab [README.md:53]().
3. **Add the Extension**:
    - Click on `Add`.
    - Set `Extension Type` to `Java` [README.md:56]().
    - Click `Select file ...` and choose the `burp-mcp-all.jar` file [README.md:57]().
    - Click `Next` to load the extension.

Upon successful loading, the MCP Server Extension will be active within Burp Suite and a new **MCP** tab will appear [README.md:60-65]().

**Sources:** [README.md:50-60](), [BappManifest.bmf:11]()

## Initial Configuration

Configuration for the extension is managed through the Burp Suite UI in the `MCP` tab [README.md:65]().

### Server Control Section

| Component | Function | Default State |
|-----------|----------|---------------|
| **Enabled Checkbox** | Controls whether the Ktor-based MCP server is active [README.md:66]() | Unchecked |
| **Host Field** | Configures the bind address for the server [README.md:68]() | `127.0.0.1` |
| **Port Field** | Configures the listen port for the server [README.md:68]() | `9876` |

For more details on networking and server internals, see [Server Configuration](#3.3).

### Permission Controls Section

The extension includes security toggles to restrict what the AI client can do:

| Permission | Controls Access To |
|-----------|-------------------|
| **Enable tools that can edit your config** | Allows tools that modify Burp configuration files [README.md:67]() |
| **Security Settings** | Includes auto-approve targets and other sensitive tool access [BappDescription.html:33]() |

For a full breakdown of the UI layout and components, see [Configuration Interface](#3.2).

**Sources:** [README.md:62-69](), [BappDescription.html:30-38]()

## Verifying Installation

### Server Endpoint

When the server is enabled, it typically listens at `http://127.0.0.1:9876` [README.md:68](). It supports two connection modes:

1. **SSE Mode**: Direct connection via Server-Sent Events at the `/sse` path [README.md:112-121]().
2. **Stdio Mode**: Connection via the packaged `mcp-proxy-all.jar` which translates Stdio to SSE [README.md:123-133]().

### Verification Steps

1. **Check Output**: In Burp Suite, go to `Extensions` -> `Installed` -> `MCP Server` and check the `Output` tab for successful initialization messages.
2. **Confirm UI**: Ensure the `MCP` tab is visible in the main Burp Suite header.
3. **Test Connectivity**: If using Claude Desktop, use the built-in installer to automate configuration [README.md:84]().

**Sources:** [README.md:108-133](), [BappDescription.html:30-38]()

## Project Structure Reference

**Natural Language to Code Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        ["Extension Entry Point"]
        ["Build Logic"]
        ["Configuration Tab"]
        ["Embedded Proxy"]
    end

    subgraph "Code Entity Space"
        ["net.portswigger.mcp.ExtensionBase"]
        ["build.gradle.kts"]
        ["net.portswigger.mcp.ui.ConfigUi"]
        ["libs/mcp-proxy-all.jar"]
    end

    ["Extension Entry Point"] --- ["net.portswigger.mcp.ExtensionBase"]
    ["Build Logic"] --- ["build.gradle.kts"]
    ["Configuration Tab"] --- ["net.portswigger.mcp.ui.ConfigUi"]
    ["Embedded Proxy"] --- ["libs/mcp-proxy-all.jar"]
```

| Entity | File Path | Role |
|--------|-----------|------|
| **Main Class** | `src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt` | Implements `MontoyaApi` extension lifecycle [build.gradle.kts:78]() |
| **Manifest** | `BappManifest.bmf` | Defines extension metadata for Burp BApp Store [BappManifest.bmf:1-13]() |
| **Build Script** | `build.gradle.kts` | Manages dependencies and the `embedProxyJar` task [build.gradle.kts:1-152]() |

**Sources:** [BappManifest.bmf:1-13](), [build.gradle.kts:78](), [build.gradle.kts:131-138]()

---
For detailed guides on specific setup steps, see the child pages:
- [Loading the Extension](#3.1)
- [Configuration Interface](#3.2)
- [Server Configuration](#3.3)

---

