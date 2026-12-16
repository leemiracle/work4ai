<!-- source: DeepWiki mcp.deepwiki.com · repo PortSwigger/mcp-server · page 6 Integration with AI Clients · fetched 2026-11-16 -->

# Integration with AI Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt](src/main/kotlin/net/portswigger/mcp/providers/Provider.kt)

</details>



This document provides a comprehensive guide for integrating AI clients with the Burp MCP Server extension. It covers the two primary connection modes (SSE and Stdio proxy), the provider system that automates installation, and the general workflow for connecting MCP-compatible clients.

For details on configuring the Burp MCP server itself, see [Server Configuration](#3.3). For information about the specific MCP tools available to AI clients, see [MCP Tools](#5).

## Overview

The Burp MCP Server extension exposes Burp Suite functionality to AI clients via the Model Context Protocol. AI clients can connect through two transport mechanisms:

1.  **SSE (Server-Sent Events)**: Direct HTTP connection to the extension's SSE endpoint [README.md:112-121]().
2.  **Stdio Proxy**: A bridge process (`mcp-proxy-all.jar`) that converts Stdio MCP protocol to SSE for clients that only support Stdio [README.md:123-133]().

The extension includes a provider system that automates installation and configuration for supported AI clients, specifically Claude Desktop [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:22-118]().

## Connection Architecture

The following diagram illustrates how AI clients connect to Burp Suite through the MCP Server extension:

```mermaid
graph TB
    subgraph "AI Clients"
        ClaudeDesktop["Claude Desktop<br/>(Stdio only)"]
        CustomSSE["MCP Client<br/>(SSE support)"]
        CustomStdio["MCP Client<br/>(Stdio only)"]
    end
    
    subgraph "Connection Layer"
        ProxyProcess1["mcp-proxy-all.jar<br/>Process (Java)"]
        ProxyProcess2["mcp-proxy-all.jar<br/>Process (Java)"]
    end
    
    subgraph "Burp Suite Extension - burp-mcp-all.jar"
        SSEEndpoint["SSE MCP Server<br/>KtorServerManager<br/>http://127.0.0.1:9876"]
        MCPTools["MCP Tools<br/>Tools.kt"]
        BurpAPI["Montoya API<br/>Integration"]
    end
    
    ClaudeDesktop -->|"Stdio MCP"| ProxyProcess1
    CustomStdio -->|"Stdio MCP"| ProxyProcess2
    CustomSSE -->|"SSE MCP<br/>http://127.0.0.1:9876"| SSEEndpoint
    
    ProxyProcess1 -->|"SSE MCP<br/>--sse-url flag"| SSEEndpoint
    ProxyProcess2 -->|"SSE MCP<br/>--sse-url flag"| SSEEndpoint
    
    SSEEndpoint -->|"Invokes"| MCPTools
    MCPTools -->|"Calls"| BurpAPI
```

**Sources**: [README.md:1-144](), [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:1-149]()

## Provider System Architecture

The extension implements a provider abstraction layer to support multiple installation workflows. The following diagram maps the provider system from code entities to their roles:

```mermaid
graph TB
    subgraph "Provider Interface"
        ProviderInterface["Provider<br/>interface"]
        ProviderName["name: String"]
        ProviderInstallButton["installButtonText: String"]
        ProviderConfirm["confirmationText: String?"]
        ProviderInstall["install(config: McpConfig): String?"]
    end
    
    subgraph "Provider Implementations"
        ClaudeProvider["ClaudeDesktopProvider<br/>src/main/kotlin/.../Provider.kt:22-118"]
        ManualProvider["ManualProxyInstallerProvider<br/>src/main/kotlin/.../Provider.kt:120-149"]
    end
    
    subgraph "Supporting Components"
        ProxyJarMgr["ProxyJarManager<br/>Manages embedded JAR"]
        McpConfigClass["McpConfig<br/>Server host/port settings"]
        LoggingAPI["Logging<br/>Montoya API"]
    end
    
    subgraph "Output Artifacts"
        ClaudeConfig["claude_desktop_config.json<br/>Platform-specific location"]
        ExtractedJar["mcp-proxy.jar<br/>User-selected location"]
    end
    
    ProviderInterface -->|"implemented by"| ClaudeProvider
    ProviderInterface -->|"implemented by"| ManualProvider
    
    ClaudeProvider -->|"uses"| ProxyJarMgr
    ClaudeProvider -->|"uses"| LoggingAPI
    ClaudeProvider -->|"receives"| McpConfigClass
    ClaudeProvider -->|"writes"| ClaudeConfig
    
    ManualProvider -->|"uses"| ProxyJarMgr
    ManualProvider -->|"uses"| LoggingAPI
    ManualProvider -->|"extracts to"| ExtractedJar
```

**Sources**: [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:15-20](), [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:22-118](), [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:120-149]()

## Provider Interface

The `Provider` interface [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:15-20]() defines the contract for all installation providers:

| Property | Type | Description |
|----------|------|-------------|
| `name` | `String` | Display name of the target client |
| `installButtonText` | `String` | Text displayed on the installation button |
| `confirmationText` | `String?` | Optional confirmation message shown before installation |
| `install(config: McpConfig)` | `String?` | Executes installation, returns status message or null if cancelled |

Each provider implementation receives the current `McpConfig` [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:19]() during installation, which provides the server's host and port settings for generating client configurations.

**Sources**: [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:15-20]()

## Installation Flow

The following sequence diagram shows how a provider installation executes:

```mermaid
sequenceDiagram
    participant User
    participant ConfigUI["ConfigUi"]
    participant Provider["Provider<br/>(ClaudeDesktopProvider or<br/>ManualProxyInstallerProvider)"]
    participant ProxyJarMgr["ProxyJarManager"]
    participant FileSystem["File System"]
    participant Logging["Montoya Logging"]
    
    User->>ConfigUI: "Clicks install button"
    ConfigUI->>ConfigUI: "Show confirmation dialog<br/>(if confirmationText != null)"
    
    alt User confirms or no confirmation needed
        ConfigUI->>Provider: "install(mcpConfig)"
        Provider->>ProxyJarMgr: "getProxyJar()"
        ProxyJarMgr-->>Provider: "Path to mcp-proxy-all.jar"
        
        alt ClaudeDesktopProvider
            Provider->>Provider: "configFilePath()<br/>Locate claude_desktop_config.json"
            Provider->>FileSystem: "Read existing config"
            FileSystem-->>Provider: "JSON content"
            Provider->>Provider: "javaPath()<br/>Determine Java executable"
            Provider->>Provider: "Build JSON config<br/>with command & args"
            Provider->>FileSystem: "Write updated config"
            Provider->>Logging: "logToOutput(success message)"
        else ManualProxyInstallerProvider
            Provider->>User: "Show JFileChooser<br/>Default: mcp-proxy.jar"
            User-->>Provider: "Select destination"
            Provider->>FileSystem: "Copy JAR to destination"
            Provider->>Logging: "logToOutput(success message)"
        end
        
        Provider-->>ConfigUI: "Return status message"
        ConfigUI->>User: "Display success message"
    else User cancels
        ConfigUI->>User: "No action taken"
    end
```

**Sources**: [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:22-149]()

## Claude Desktop Provider Details

The `ClaudeDesktopProvider` class at [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:22-118]() automates installation for Claude Desktop by:

1.  **Locating Configuration File**: Determines the OS-specific path to `claude_desktop_config.json` [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:67-86]():
    *   Windows: `%APPDATA%\Claude\claude_desktop_config.json`
    *   macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
    *   Linux: `~/.config/Claude/claude_desktop_config.json`
2.  **Creating Default Configuration**: If the file doesn't exist, creates a minimal JSON structure with an empty `mcpServers` object [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:88-106]().
3.  **Detecting Java Path**: Uses `System.getProperty("java.home")` to find the Java executable bundled with Burp Suite [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:108-117]().
4.  **Writing Configuration**: Inserts or updates the `burp` server entry with the command and arguments pointing to the proxy JAR [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:42-54]().

The `--sse-url` argument points the proxy to the extension's SSE endpoint using the configured host and port from `McpConfig` [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:41-48]().

**Sources**: [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:22-118](), [README.md:70-107]()

## Manual Proxy Installer Details

The `ManualProxyInstallerProvider` class at [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:120-149]() provides a simple extraction workflow:

1.  **File Selection**: Displays a `JFileChooser` dialog with default filename `mcp-proxy.jar` [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:129-136]().
2.  **JAR Extraction**: Copies the embedded `mcp-proxy-all.jar` to the user-selected location using `Files.copy()` with `StandardCopyOption.REPLACE_EXISTING` [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:140]().
3.  **Logging**: Logs the operation result via Montoya API's `Logging` interface [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:141-144]().

This provider is intended for users who need to configure custom MCP clients or deploy the proxy on a different system.

**Sources**: [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:120-149](), [README.md:108-133]()

## Connection Modes Summary

The extension supports two connection modes to accommodate different AI client capabilities:

| Connection Mode | Client Type | Transport | Setup Method | Proxy Required |
| :--- | :--- | :--- | :--- | :--- |
| **Direct SSE** | MCP clients with SSE support | HTTP SSE | Manual URL configuration | No |
| **Stdio Proxy** | MCP clients with Stdio-only support (e.g., Claude Desktop) | Stdio → SSE bridge | Provider installation or manual extraction | Yes |

For detailed information about each connection mode, including protocol details and configuration examples, see [Connection Modes](#6.1).

## Integration Endpoints

When configuring AI clients, use the following endpoints based on the connection mode:

### SSE Endpoint

Direct SSE connections should target the URL configured in the extension settings [README.md:112-121]():
```
http://127.0.0.1:9876
```
Some clients may require the explicit SSE path:
```
http://127.0.0.1:9876/sse
```

### Stdio Proxy Configuration

For Stdio-based clients, configure them to launch the proxy JAR with the following command pattern [README.md:132-133]():
```
/path/to/java -jar /path/to/mcp-proxy-all.jar --sse-url http://127.0.0.1:9876
```

**Sources**: [README.md:112-133]()

## Security Considerations

All client connections to the Burp MCP Server are subject to the extension's security model, including local-only access restrictions and DNS rebinding protection [README.md:68](). Sensitive operations require explicit user consent via permission flags in the configuration UI [README.md:67]().

For detailed information about the security architecture, see [Security Model](#2.4).

**Sources**: [README.md:1-144]()

## Next Steps

To configure specific AI clients:
*   For Claude Desktop setup (both automatic and manual), see [Claude Desktop Setup](#6.2)
*   For other MCP-compatible clients, see [Custom MCP Clients](#6.3)
*   For understanding the differences between connection modes, see [Connection Modes](#6.1)

To explore what functionality is exposed to AI clients, see [MCP Tools](#5).

---

