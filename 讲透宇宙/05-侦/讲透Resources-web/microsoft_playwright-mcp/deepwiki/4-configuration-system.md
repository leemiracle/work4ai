<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/playwright-mcp · page 4 Configuration System · fetched 2026-11-16 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config.d.ts](config.d.ts)

</details>



The Configuration System provides flexible control over the Playwright MCP server through JSON configuration files, environment variables, and CLI arguments. This system manages browser behavior, server transport settings, tool capabilities, network filtering, and operational parameters like timeouts and output management.

As a parent page, this document provides a high-level overview of configuration sources, schemas, and categories. For deep technical details, see the child pages:
- [Configuration Schema](#4.1) — Full structure of the `Config` type, tool capabilities, snapshot modes, image responses, file paths, codegen, secrets redaction, and output management.
- [Browser, Server, and Network Options](#4.2) — Reference for browser launch/context options, CDP/remote endpoints, init scripts, server bindings, allowed/blocked origins, timeouts, and security controls.

---

## Overview and Configuration Sources

The Playwright MCP server can be configured through two complementary mechanisms:

1. **JSON Configuration Files**: Structured configuration via the `--config` flag pointing to a JSON file conforming to the schema.
2. **CLI Arguments**: Command-line flags that override or supplement file-based configuration.

Configuration is processed in a precedence order where CLI flags override file settings, which in turn override defaults.

**Configuration Loading Process**

```mermaid
graph TB
    Start["ServerStartup"]
    CheckConfig{"ConfigFlagProvided"}
    LoadFile["LoadJSONFromFile"]
    ParseJSON["ParseAsConfigType"]
    DefaultConfig["UseDefaultConfig"]
    MergeCLI["MergeCLIArguments"]
    FinalConfig["FinalConfigObject"]
    
    Start --> CheckConfig
    CheckConfig -->|"Yes"| LoadFile
    CheckConfig -->|"No"| DefaultConfig
    LoadFile --> ParseJSON
    ParseJSON --> MergeCLI
    DefaultConfig --> MergeCLI
    MergeCLI --> FinalConfig
```

Sources: [config.d.ts:33-286]()

---

## Configuration Schema

The configuration schema is defined by the `Config` TypeScript type in `config.d.ts` [config.d.ts:33-286](). It is organized into logical sections controlling browser settings, server binding, network restrictions, time bounds, and capability gating. 

For a complete reference on every schema property, see [Configuration Schema](#4.1).

**Config Type Structure**

```mermaid
graph TB
    Config["ConfigRoot"]
    Browser["BrowserSettings"]
    Server["ServerSettings"]
    Network["NetworkSettings"]
    Timeouts["TimeoutsSettings"]
    Console["ConsoleSettings"]
    Snapshot["SnapshotSettings"]
    
    BrowserName["browserName"]
    Isolated["isolated"]
    UserDataDir["userDataDir"]
    LaunchOpts["launchOptions"]
    ContextOpts["contextOptions"]
    CDPEndpoint["cdpEndpoint"]
    RemoteEndpoint["remoteEndpoint"]
    
    Port["port"]
    Host["host"]
    AllowedHosts["allowedHosts"]
    
    AllowedOrigins["allowedOrigins"]
    BlockedOrigins["blockedOrigins"]
    
    ActionTimeout["action"]
    NavTimeout["navigation"]
    
    ConsoleLevel["level"]
    SnapshotMode["mode"]
    
    Capabilities["capabilities"]
    SaveSession["saveSession"]
    Secrets["secrets"]
    OutputDir["outputDir"]
    ImageResp["imageResponses"]
    
    Config --> Browser
    Config --> Server
    Config --> Network
    Config --> Timeouts
    Config --> Console
    Config --> Snapshot
    Config --> Capabilities
    Config --> SaveSession
    Config --> Secrets
    Config --> OutputDir
    Config --> ImageResp
    
    Browser --> BrowserName
    Browser --> Isolated
    Browser --> UserDataDir
    Browser --> LaunchOpts
    Browser --> ContextOpts
    Browser --> CDPEndpoint
    Browser --> RemoteEndpoint
    
    Server --> Port
    Server --> Host
    Server --> AllowedHosts
    
    Network --> AllowedOrigins
    Network --> BlockedOrigins
    
    Timeouts --> ActionTimeout
    Timeouts --> NavTimeout
    
    Console --> ConsoleLevel
    
    Snapshot --> SnapshotMode
```

Sources: [config.d.ts:33-286]()

---

## CLI Argument to Config Mapping

CLI arguments provide a flat interface that maps directly into the nested `Config` structure. Detailed usage for each flag is available in [Browser, Server, and Network Options](#4.2).

**CLI Argument Mapping**

```mermaid
graph LR
    subgraph "CLI Flags"
        CLIBrowser["--browser"]
        CLIExecPath["--executable-path"]
        CLIHeadless["--headless"]
        CLIIsolated["--isolated"]
        CLIUserData["--user-data-dir"]
        CLICDPEndpoint["--cdp-endpoint"]
        CLIInitPage["--init-page"]
    end
    
    subgraph "Config Entity"
        BrowserName["browserName"]
        LaunchOptions["launchOptions"]
        Isolated["isolated"]
        UserDataDir["userDataDir"]
        CDPEndpoint["cdpEndpoint"]
        InitPage["initPage"]
    end
    
    CLIBrowser --> BrowserName
    CLIExecPath --> LaunchOptions
    CLIHeadless --> LaunchOptions
    CLIIsolated --> Isolated
    CLIUserData --> UserDataDir
    CLICDPEndpoint --> CDPEndpoint
    CLIInitPage --> InitPage
```

Sources: [config.d.ts:37-103]()

---

## Configuration Categories

For detailed technical guidance, refer to the dedicated child pages:

### 1. Configuration Schema
Covers the structural definition of the configuration file and options that govern how the server reports data, manages outputs, and secures information.
* For details, see [Configuration Schema](#4.1).

### 2. Browser, Server, and Network Options
Covers low-level settings for how Playwright launches or connects to browsers, how the MCP server binds to network interfaces, timeouts, and security controls.
* For details, see [Browser, Server, and Network Options](#4.2).

---

## Special Configuration Features

- **Tool Capabilities**: The `capabilities` property controls which tool groups are exposed to MCP clients [config.d.ts:131-137](). Available capabilities include `core`, `vision`, `pdf`, `devtools`, `network`, `storage`, and `testing` [config.d.ts:19-31]().
- **Secrets Redaction**: The `secrets` property maps sensitive strings to be automatically redacted in tool responses [config.d.ts:159-160]().
- **Image Responses**: The `imageResponses` option controls whether binary image data is returned to the client.
- **Timeouts**: Granular timeout settings govern actions, navigation, and execution thresholds [config.d.ts:198-218]().

Sources: [config.d.ts:19-31](), [config.d.ts:131-137](), [config.d.ts:159-160](), [config.d.ts:198-218]()

---

