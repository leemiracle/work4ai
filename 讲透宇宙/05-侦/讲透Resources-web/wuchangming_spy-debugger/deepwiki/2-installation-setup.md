<!-- source: DeepWiki mcp.deepwiki.com · repo wuchangming/spy-debugger · page 2 Installation & Setup · fetched 2026-11-16 -->

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [lib/scripts/postinstall.js](lib/scripts/postinstall.js)
- [package.json](package.json)

</details>



This document provides detailed instructions for installing spy-debugger and configuring the system for debugging mobile web pages. It covers all steps from prerequisites to advanced configuration options. For information about the certificate setup process specifically, see [Certificate Setup](#2.1).

## Prerequisites

Before installing spy-debugger, ensure your system meets the following requirements:

- Node.js version 6 or higher
- npm package manager
- A PC and mobile device on the same network
- Administrative privileges (for Mac installation)

Sources: [package.json:59-61](), [README.md:52-54](), [README_EN.md:41-43]()

## Installation Process

The installation process varies slightly depending on your operating system:

### Windows Installation

```
npm install spy-debugger -g
```

### Mac Installation

```
sudo npm install spy-debugger -g
```

This installs the `spy-debugger` command globally, making it available from any terminal.

Sources: [README.md:42-50](), [README_EN.md:31-39](), [package.json:12-14]()

## Basic Setup Process

```mermaid
flowchart TD
    subgraph "Setup Process"
        A["Install spy-debugger"] --> B["Start spy-debugger"]
        B --> C["Configure mobile proxy"]
        C --> D["Install certificate on mobile"]
        D --> E["Debug target web page"]
    end
    
    subgraph "PC Side"
        F["Run command: spy-debugger"]
        G["Note PC's IP address"]
    end
    
    subgraph "Mobile Side"
        H["Set HTTP proxy to PC's IP:9888"]
        I["Visit http://spydebugger.com/cert"]
        J["Install & trust certificate"]
        K["Browse target web page"]
    end
    
    B --> F
    B --> G
    C --> H
    D --> I
    D --> J
    E --> K
```

Follow these steps to set up spy-debugger:

1. **Network Setup**: Ensure your PC and mobile device are connected to the same network (e.g., same Wi-Fi).

2. **Start the Service**: From your command line, run:
   ```
   spy-debugger
   ```
   Note the IP address and port displayed in the terminal.

3. **Configure Mobile Proxy**:
   - **Android**: Go to Settings → WLAN → Long press on your network → Modify network → Advanced → Proxy settings → Manual
   - **iOS**: Go to Settings → Wi-Fi → Select your network → HTTP Proxy → Manual
   
   Enter your PC's IP address and spy-debugger's port (default: 9888)

4. **Install Certificate**:
   - After setting the proxy, use your mobile browser (not WeChat) to visit: `http://spydebugger.com/cert`
   - Follow the prompts to install the certificate
   - For iOS: After installation, go to Settings → General → About → Certificate Trust Settings to enable trust for the installed certificate

5. **Start Debugging**: Navigate to your target webpage using your mobile browser. The page will appear in the debugging interface on your PC.

Sources: [README.md:52-64](), [README_EN.md:41-51]()

## Connection Architecture

```mermaid
graph TD
    subgraph "PC"
        A["spy-debugger CLI"]
        B["Proxy Server (port 9888)"]
        C["Weinre Debug Server"]
        D["Debug UI (browser)"]
    end

    subgraph "Mobile Device"
        E["Mobile Browser"]
        F["Target Web Page"]
        G["Injected Debug Script"]
    end

    A -->|"starts"| B
    A -->|"starts"| C
    E -->|"HTTP/HTTPS requests via proxy"| B
    B -->|"injects debug script"| F
    F -->|"executes"| G
    G -->|"connects to"| C
    C -->|"sends debug data"| D
    D -->|"sends commands"| C
    C -->|"controls"| G
```

The diagram above illustrates how spy-debugger creates a connection between your PC and mobile device for debugging. The proxy server intercepts all web traffic from the mobile browser, injects the necessary debugging scripts, and enables communication with the Weinre debugging server.

Sources: [README.md:14-17](), [README_EN.md:13-18]()

## Configuration Options

spy-debugger provides several command-line options to customize its behavior:

| Option | Flag | Default | Description |
|--------|------|---------|-------------|
| Port | `-p <port>` | 9888 | Sets the proxy port number |
| External Proxy | `-e <url>` | AnyProxy | Configures an external proxy (e.g., Charles, Fiddler) |
| Editable Mode | `-w <boolean>` | false | Makes page content editable for direct manipulation |
| Monitor iframes | `-i <boolean>` | false | Allows weinre to monitor iframe-loaded pages |
| Browser-only HTTPS | `-b <boolean>` | false | Only intercepts HTTPS requests from browsers (not native apps) |
| HTTP Cache | `-c <boolean>` | false | Enables HTTP caching |

### Examples

**Change the default port**:
```
spy-debugger -p 8888
```

**Use with Charles as external proxy**:
```
spy-debugger -e http://127.0.0.1:8888
```

**Enable page content editing**:
```
spy-debugger -w true
```

Sources: [README.md:66-111](), [README_EN.md:53-85]()

## Initialization Process

```mermaid
sequenceDiagram
    actor User as "Developer"
    participant CLI as "spy-debugger CLI"
    participant Proxy as "Proxy Server"
    participant Weinre as "Weinre Server"
    participant Mobile as "Mobile Device"
    participant Browser as "Debug Browser UI"
    
    User->>CLI: Run spy-debugger command
    CLI->>CLI: Parse command arguments
    CLI->>Weinre: Start Weinre debug server
    CLI->>Proxy: Configure and start proxy
    CLI->>Browser: Open debugging UI
    
    Note over User,Mobile: Setup mobile device
    User->>Mobile: Configure HTTP proxy
    User->>Mobile: Install SSL certificate
    Mobile->>Proxy: HTTP/HTTPS Requests
    Proxy->>Proxy: Inject debugging scripts
    Proxy->>Mobile: Modified responses
    Mobile->>Weinre: Establish debug connection
    
    User->>Browser: View and interact with debug UI
```

This sequence diagram illustrates the initialization process when starting spy-debugger and the subsequent connection flow between components.

Sources: [package.json:31-47](), [README.md:16-17]()

## Security Notes

1. **SSL Certificate**: The SSL certificate installed on your mobile device is used solely for HTTPS interception and debugging purposes.

2. **Native App Protection**: spy-debugger is designed to automatically ignore HTTPS requests from native apps that use SSL pinning, focusing only on webview requests. This prevents certificate errors in native apps. However, this feature no longer works on iOS 15+ due to proxy protocol changes.

3. **Production Use**: The tool is intended for development and debugging only, not for production environments.

Sources: [README.md:18](), [README_EN.md:17-18](), [README.md:98-104]()

## Troubleshooting

### Certificate Issues
- If you encounter certificate errors, ensure you've installed the certificate correctly and trusted it in your mobile device settings.
- For iOS devices, you must explicitly trust the certificate in Settings → General → About → Certificate Trust Settings.

### Connection Problems
- Verify that both devices are on the same network.
- Check if your firewall is blocking the connections.
- Ensure the correct IP address and port are configured in the mobile proxy settings.

### Browser-Specific Issues
- Some browsers like UC Browser may have issues with the browser-only HTTPS interception. Try setting `-b false` if you encounter problems.

Sources: [README.md:98-104](), [README_EN.md:73-78]()

---

