<!-- source: DeepWiki mcp.deepwiki.com · repo wuchangming/spy-debugger · page 4 Command Line Interface · fetched 2026-11-16 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lib/index.js](lib/index.js)
- [package.json](package.json)
- [src/index.js](src/index.js)

</details>



The Command Line Interface (CLI) in spy-debugger serves as the primary entry point for configuring and launching the mobile web debugging system. This document details the available commands, options, and the initialization process of spy-debugger through its CLI.

For information about installation and basic setup, please refer to [Installation & Setup](#2).

## Overview

The spy-debugger CLI provides a unified interface to control the proxy server and Weinre debugging server. Through command-line arguments, users can customize the behavior of the debugging environment, including port selection, caching options, and specialized debugging features.

```mermaid
flowchart LR
    subgraph "User Input"
        Command["Command Line Arguments"]
    end
    
    subgraph "CLI Processing"
        Parser["Command Parser"]
        Validator["Option Validator"]
        Initializer["System Initializer"]
    end
    
    subgraph "Core Services"
        WeinerDelegate["weinreDelegate"]
        Proxy["Proxy Server"]
        CA["Certificate Authority"]
    end
    
    Command --> Parser
    Parser --> Validator
    Validator --> Initializer
    Initializer --> CA
    Initializer --> WeinerDelegate
    WeinerDelegate --> Proxy
```

Sources: [src/index.js:8-15](), [lib/index.js:5-10]()

## Command Syntax

The basic command syntax for spy-debugger is:

```
spy-debugger [options]
```

When executed without options, spy-debugger will run with default settings, starting the proxy server on port 9888.

Sources: [src/index.js:19](), [lib/index.js:14]()

## Command Line Options

The following options are available to customize spy-debugger's behavior:

| Option | Format | Description | Default |
|--------|--------|-------------|---------|
| Port | `-p, --port [value]` | Specifies the port for the proxy server | 9888 |
| Show IFrame | `-i, --showIframe [value]` | Enables debugging of content within iframes | false |
| Auto Detect Browser | `-b, --autoDetectBrowser [value]` | Only intercepts requests from browsers, ignoring native app requests | false |
| External Proxy | `-e, --externalProxy [value]` | Sets an external proxy (e.g., Charles or Fiddler) | none |
| Cache | `-c, --cache [value]` | Enables HTTP caching | false |
| Content Editable | `-w, --contentEditable [value]` | Makes page content editable for visual debugging | false |

Sources: [src/index.js:8-15](), [lib/index.js:10](), [README.md:69-111]()

## Usage Examples

### Basic Usage

To start spy-debugger with default settings:

```
spy-debugger
```

### Custom Port

To run spy-debugger on a different port:

```
spy-debugger -p 8888
```

### Content Editing Mode

To enable direct editing of page content:

```
spy-debugger -w true
```

### External Proxy Integration

To use spy-debugger with an external proxy tool:

```
spy-debugger -e http://127.0.0.1:8888
```

### Multiple Options

Options can be combined as needed:

```
spy-debugger -p 8000 -i true -c true
```

Sources: [README.md:69-111]()

## Initialization Process

When spy-debugger is launched via CLI, it follows this initialization sequence:

```mermaid
flowchart TD
    Start["Start spy-debugger"] --> ParseArgs["Parse Command Arguments"]
    ParseArgs --> CreateCA["Create Certificate Authority"]
    CreateCA --> CheckPort["Check Port Availability"]
    
    CheckPort --> |"Port Available"| StartWeiner["Start Weinre Delegate"]
    CheckPort --> |"Port Unavailable"| DisplayError["Display Error Message"]
    
    StartWeiner --> ConfigProxy["Configure Proxy Server"]
    ConfigProxy --> StartServices["Start Debug Services"]
    StartServices --> Ready["Ready for Debugging"]
    
    DisplayError --> Exit["Exit Process"]
```

Sources: [src/index.js:41-76](), [lib/index.js:36-68]()

## Command Processing Flow

The following diagram illustrates how command line arguments are processed and transformed into runtime configuration:

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "Command Parser"
    participant PortCheck as "Port Validator"
    participant CA as "Certificate Authority"
    participant Weinre as "weinreDelegate"
    
    User->>CLI: Execute with arguments
    CLI->>CLI: Parse arguments with Commander
    CLI->>CA: Create Certificate Authority
    CLI->>PortCheck: Verify port availability
    
    alt Port available
        PortCheck->>Weinre: Initialize with configuration
        Weinre->>User: Display startup information
    else Port unavailable
        PortCheck->>User: Display error message
    end
```

Sources: [src/index.js:41-76](), [lib/index.js:36-68]()

## Parameter Handling

The CLI uses the Commander.js library to parse and validate command-line arguments. Input parameters are converted to configuration options that control the behavior of both the proxy server and the Weinre debugging server.

```mermaid
flowchart LR
    subgraph "Input Parameters"
        Port["--port"]
        ShowIframe["--showIframe"]
        AutoDetect["--autoDetectBrowser"]
        ExternalProxy["--externalProxy"]
        Cache["--cache"]
        ContentEditable["--contentEditable"]
    end
    
    subgraph "Configuration Object"
        Config["weinreDelegate Configuration"]
    end
    
    Port --> Config
    ShowIframe --> Config
    AutoDetect --> Config
    ExternalProxy --> Config
    Cache --> Config
    ContentEditable --> Config
    
    Config --> WeinreDelegate["weinreDelegate.run()"]
```

Sources: [src/index.js:19-39](), [lib/index.js:14-34](), [src/index.js:63-71](), [lib/index.js:58-65]()

## Integration with System Components

The CLI serves as the entry point that initializes and coordinates other components of the spy-debugger system:

```mermaid
flowchart TD
    CLI["Command Line Interface"] --> WeinreDelegate["weinreDelegate"]
    WeinreDelegate --> WeinreServer["Weinre Debug Server"]
    WeinreDelegate --> SpyProxy["Spy Proxy Server"]
    
    SpyProxy --> MITMProxy["node-mitmproxy"]
    SpyProxy --> AnyProxy["AnyProxy"]
    
    WeinreServer --> DebugUI["Debug UI"]
    SpyProxy --> NetworkTraffic["Network Traffic Interception"]
    
    subgraph "User Interfaces"
        DebugUI
        NetworkTraffic
    end
```

Sources: [src/index.js:4](), [lib/index.js:6](), [README.md:14-19]()

## Port Availability Checking

Before starting the proxy server, spy-debugger verifies that the specified port is available to prevent startup failures:

```mermaid
flowchart LR
    Start["Port Check"] --> CreateServer["Create Temporary HTTP Server"]
    CreateServer --> TryListen["Try to Listen on Port"]
    
    TryListen --> |"Success"| CloseServer["Close Server"]
    TryListen --> |"Error"| ShowError["Show Error Message"]
    
    CloseServer --> PortAvailable["Port Available - Continue Startup"]
    ShowError --> Exit["Exit Process"]
```

Sources: [src/index.js:43-58](), [lib/index.js:40-53]()

## Troubleshooting

Common CLI-related issues and their solutions:

### Port Already in Use

If you see the error message "检查端口 [port] 是否被占用，或尝试更换启动端口" (Check if port [port] is occupied, or try changing the startup port), another application is using the specified port. Try using a different port with the `-p` option.

```
spy-debugger -p 9889
```

### Certificate Installation Issues

If you encounter certificate-related errors, ensure you've properly installed the SSL certificate on your mobile device. The certificate must be installed after configuring the proxy but before accessing HTTPS sites.

For more information about certificate setup, see [Certificate Setup](#2.1).

Sources: [src/index.js:53-55](), [lib/index.js:48-50](), [README.md:62]()

## Summary

The spy-debugger Command Line Interface provides a flexible and powerful way to configure the mobile web debugging environment. By understanding the available options and their effects, users can tailor the debugging experience to their specific needs, whether they're troubleshooting layout issues, monitoring network traffic, or debugging JavaScript.

---

