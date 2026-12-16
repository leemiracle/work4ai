<!-- source: DeepWiki mcp.deepwiki.com · repo PortSwigger/mcp-server · page 4 Provider System · fetched 2026-11-16 -->

# Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt](src/main/kotlin/net/portswigger/mcp/providers/Provider.kt)
- [src/main/kotlin/net/portswigger/mcp/providers/ProxyJarManager.kt](src/main/kotlin/net/portswigger/mcp/providers/ProxyJarManager.kt)

</details>



## Purpose and Scope

The Provider System enables automated installation and configuration of the MCP Server Extension with various AI clients. It defines an extensible architecture where different installation strategies are implemented as `Provider` implementations. This system manages the deployment of the `mcp-proxy-all.jar` and the configuration of client-side settings.

For details on specific implementations, see:
- [Claude Desktop Provider](#4.1) — Automatic configuration for the Claude Desktop client.
- [Manual Proxy Installation](#4.2) — Manual extraction of the proxy JAR for custom setups.
- [Creating Custom Providers](#4.3) — Developer guide for extending the provider system.

## Provider Architecture

The architecture separates the logic for finding the proxy JAR (`ProxyJarManager`) from the logic for configuring specific AI clients (`Provider` implementations).

### Class Structure

```mermaid
classDiagram
    class Provider {
        <<interface>>
        +String name
        +String installButtonText
        +String? confirmationText
        +install(McpConfig config) String?
    }

    class ClaudeDesktopProvider {
        -Logging logging
        -ProxyJarManager proxyJarManager
        +install(McpConfig config) String
        -configFilePath() Path?
        -createDefaultConfig(Path path) boolean
        -javaPath() String
    }

    class ManualProxyInstallerProvider {
        -Logging logging
        -ProxyJarManager proxyJarManager
        +install(McpConfig config) String?
    }

    class ProxyJarManager {
        -Logging logging
        +getProxyJar() Path
        -getBurpProxyJarPath() Path
    }

    Provider <|.. ClaudeDesktopProvider
    Provider <|.. ManualProxyInstallerProvider
    ClaudeDesktopProvider o-- ProxyJarManager
    ManualProxyInstallerProvider o-- ProxyJarManager
```

**Diagram: Provider System Class Hierarchy**
The `Provider` interface [net/portswigger/mcp/providers/Provider.kt:15-20]() defines the contract for all installation methods. `ClaudeDesktopProvider` [net/portswigger/mcp/providers/Provider.kt:22-118]() and `ManualProxyInstallerProvider` [net/portswigger/mcp/providers/Provider.kt:120-149]() use `ProxyJarManager` [net/portswigger/mcp/providers/ProxyJarManager.kt:12-75]() to locate or extract the required proxy executable.

**Sources:** [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:15-149](), [src/main/kotlin/net/portswigger/mcp/providers/ProxyJarManager.kt:12-75]()

## Proxy Jar Management

The `ProxyJarManager` is responsible for ensuring the `mcp-proxy-all.jar` is available on the local filesystem. This JAR acts as a bridge between the AI client (Stdio) and the Burp extension (SSE).

### Extraction Logic

```mermaid
graph TD
    Start["getProxyJar() called"] --> CheckPath["getBurpProxyJarPath()"]
    CheckPath --> Exists{"Does JAR & .version exist?"}
    Exists -- "Yes" --> HashCheck{"Does hash match resource?"}
    HashCheck -- "Yes" --> Return["Return Path"]
    Exists -- "No" --> Extract["Extract from Resources"]
    HashCheck -- "No" --> Extract
    Extract --> Write["Write JAR and .version file"]
    Write --> Perms["Set Executable (non-Windows)"]
    Perms --> Return
```

**Diagram: ProxyJarManager Extraction Flow**
The manager resolves an OS-specific path (e.g., `%APPDATA%\BurpSuite\mcp-proxy` on Windows) [net/portswigger/mcp/providers/ProxyJarManager.kt:62-74](), performs a SHA-256 hash check against the embedded resource [net/portswigger/mcp/providers/ProxyJarManager.kt:33-38](), and extracts the file if necessary [net/portswigger/mcp/providers/ProxyJarManager.kt:40-57]().

**Sources:** [src/main/kotlin/net/portswigger/mcp/providers/ProxyJarManager.kt:18-60]()

## Implementation Overviews

### Claude Desktop Provider
This provider automates the editing of the `claude_desktop_config.json` file. It detects the system's `java.home` to ensure the proxy runs with the correct JVM [net/portswigger/mcp/providers/Provider.kt:108-117](). It injects a configuration entry named `"burp"` into the `mcpServers` JSON object [net/portswigger/mcp/providers/Provider.kt:42-54]().

For details, see [Claude Desktop Provider](#4.1).

### Manual Proxy Installation
The `ManualProxyInstallerProvider` uses a `JFileChooser` to allow users to save the `mcp-proxy-all.jar` to a custom location [net/portswigger/mcp/providers/Provider.kt:129-138](). This is useful for users configuring alternative MCP clients like IDE plugins or command-line tools.

For details, see [Manual Proxy Installation](#4.2).

## Custom Providers
Developers can implement the `Provider` interface to support new AI clients. The system requires providing UI labels and an `install` function that consumes `McpConfig` (to get host/port settings) and returns a status message.

For a developer guide, see [Creating Custom Providers](#4.3).

**Sources:** [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:15-20](), [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:120-149]()

---

