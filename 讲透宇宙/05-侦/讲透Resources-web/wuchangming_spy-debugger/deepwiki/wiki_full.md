# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [demo/img/AnyProxy.png](demo/img/AnyProxy.png)
- [demo/img/demo.png](demo/img/demo.png)
- [package.json](package.json)

</details>



spy-debugger is a one-stop web page inspection and debugging proxy tool designed for mobile web development. It enables remote debugging of any mobile browser or webview (such as in WeChat, Facebook, or HybridApps) without requiring USB connection. This document provides a comprehensive overview of the spy-debugger system, its architecture, and core components.

For detailed installation instructions, refer to [Installation & Setup](#2). For in-depth information about specific components, see [System Architecture](#3).

## Purpose and Scope

spy-debugger addresses the challenge of debugging web content on mobile devices by providing:

1. Remote debugging capabilities for mobile browsers and webviews
2. Network traffic inspection for both HTTP and HTTPS
3. Script injection for enabling debugging tools
4. Simple setup process requiring only Wi-Fi connection (no USB)

The tool integrates several key technologies to deliver these capabilities, including Weinre for remote debugging, node-mitmproxy for HTTPS interception, and AnyProxy for network traffic analysis.

Sources: [README.md:3-4](), [README.md:13-17](), [package.json:2-4]()

## System Context

```mermaid
flowchart LR
    subgraph "Developer Environment"
        Dev["Developer"]
        Browser["Desktop Browser"]
        SPY["spy-debugger Proxy"]
    end
    
    subgraph "Target Device"
        Mobile["Mobile Device"]
        WebView["WebView/Browser"]
        Web["Web Content"]
    end
    
    Dev -->|"starts"| SPY
    Mobile -->|"configures proxy"| SPY
    SPY -->|"intercepts traffic"| WebView
    SPY -->|"injects weinre script"| Web
    Browser -->|"connects to debug UI"| SPY
    Dev -->|"debugs using"| Browser
```

spy-debugger sits between the developer's environment and the target mobile device, intercepting web traffic, injecting debugging scripts, and providing a debugging interface through the desktop browser.

Sources: [README.md:52-64](), [README_EN.md:41-51]()

## Core Components Overview

```mermaid
graph TD
    subgraph "spy-debugger"
        CLI["Command Line Interface"]
        WD["weinreDelegate"]
        SPY["spyProxy"]
        
        subgraph "Integrated Tools"
            Weinre["Weinre Server"]
            MitmProxy["node-mitmproxy"]
            AnyP["AnyProxy"]
        end
        
        subgraph "Utilities"
            Html["htmlUtil"]
            Http["httpUtil"]
            Config["config.js"]
        end
    end
    
    CLI -->|"initializes"| WD
    WD -->|"starts"| Weinre
    WD -->|"configures"| SPY
    SPY -->|"uses"| MitmProxy
    SPY -->|"may use"| AnyP
    SPY -->|"injects scripts via"| Html
    SPY -->|"handles requests with"| Http
```

The system consists of several interconnected components:

1. **Command Line Interface (CLI)**: Entry point for starting and configuring the tool
2. **weinreDelegate**: Manages the Weinre server and configures the proxy system
3. **spyProxy**: Core proxy component that intercepts network traffic and injects scripts
4. **Integrated Tools**: Third-party tools integrated for specific functionality:
   - Weinre for remote debugging
   - node-mitmproxy for HTTPS interception
   - AnyProxy for network traffic analysis
5. **Utilities**: Helper modules for various functions

Sources: [package.json:31-47](), [README.md:17]()

## Key Features

1. **Page inspection and debugging**: Inspect and debug any mobile web page remotely
2. **HTTPS support**: Intercept and analyze HTTPS traffic
3. **Browser detection**: Ability to only intercept browser/webview traffic, ignoring native app requests
4. **Simple setup**: Three-minute setup process without USB connection
5. **Page content editing mode**: Direct modification of web page content for quick testing
6. **External proxy integration**: Can work with other proxy tools like Charles or Fiddler
7. **iframe monitoring**: Option to monitor content loaded in iframes
8. **HTTP cache control**: Option to enable/disable HTTP caching

Sources: [README.md:13-17](), [README.md:75-85](), [README.md:92-111]()

## Typical Workflow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant SPY as spy-debugger
    participant Mobile as Mobile Device
    participant Web as Web Page
    participant Debug as Debug UI
    
    Dev->>SPY: Start with options
    Note over SPY: Initializes proxy & weinre server
    Dev->>Mobile: Configure HTTP proxy settings
    Dev->>Mobile: Install certificate (first use only)
    Mobile->>SPY: Browse target website
    SPY->>Web: Intercept & inject weinre script
    Web->>SPY: Connect to weinre server
    Dev->>Debug: Open debug UI in browser
    Dev->>Web: Debug/inspect page remotely
```

The typical workflow involves:

1. Developer starts spy-debugger on their computer
2. Mobile device is configured to use spy-debugger as HTTP proxy
3. Certificate is installed on mobile device (only needed once)
4. Mobile device browses to target web page
5. spy-debugger intercepts traffic and injects weinre debugging script
6. Developer opens debug UI in desktop browser
7. Developer can now inspect and debug the mobile web page

Sources: [README.md:52-64](), [README_EN.md:41-51]()

## Technical Implementation Details

spy-debugger integrates several key technologies:

| Component | Role | Source |
|-----------|------|--------|
| **weinre** | Web Inspector Remote - provides remote debugging capabilities | Modified to fix bugs in Node.js v7 and enhance console logging |
| **node-mitmproxy** | Man-in-the-middle proxy - handles HTTPS interception | Used for intercepting and decrypting HTTPS traffic |
| **AnyProxy** | HTTP/HTTPS proxy - provides network traffic analysis | Default proxy for traffic inspection |
| **Express** | Web framework - serves debugging UI | Provides web interface for debugging |

The system works by intercepting all HTML page requests and injecting the necessary JavaScript code to enable weinre debugging. This approach simplifies the process compared to manually adding debugging code to each page.

Sources: [README.md:115-121](), [package.json:31-47]()

## Configuration Options

spy-debugger provides several command-line options to customize its behavior:

- `-p <port>`: Set custom port (default: 9888)
- `-e <url>`: Set external proxy
- `-w <true|false>`: Enable/disable page content editing mode
- `-i <true|false>`: Allow weinre to monitor iframe-loaded pages
- `-b <true|false>`: Intercept only browser HTTPS requests
- `-c <true|false>`: Allow HTTP caching

These options allow developers to tailor the tool to their specific debugging needs.

Sources: [README.md:68-111](), [README_EN.md:53-85]()

By providing a comprehensive set of debugging tools in a single package, spy-debugger significantly simplifies the process of debugging web content on mobile devices, making it an essential tool for mobile web developers.

---

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [package.json](package.json)

</details>



This page outlines the core capabilities of spy-debugger, a comprehensive mobile web debugging tool that enables remote inspection and debugging of web pages on mobile devices without requiring USB connections.

## Overview of Key Features

spy-debugger provides a complete solution for mobile web debugging with the following main features:

1. Remote debugging of any mobile browser or WebView
2. HTTP/HTTPS traffic interception and inspection
3. No USB connection required
4. Certificate management for HTTPS debugging
5. Integrated debugging tools
6. Content editing capabilities
7. Selective request interception

Sources: [README.md:11-21]()/[README_EN.md:11-18]()

## Remote Debugging Architecture

spy-debugger uses a proxy-based architecture to enable remote debugging of mobile web pages. By routing mobile device traffic through the proxy server, it can inject debugging scripts and establish a connection to the debugging interface.

```mermaid
flowchart LR
    subgraph "Mobile Device"
        Browser[/"Mobile Browser"/]
        WebView[/"WebView (WeChat, etc.)"/]
    end
    
    subgraph "spy-debugger (on Developer PC)"
        Proxy["spyProxy"]
        Weinre["Weinre Debug Server"]
    end
    
    subgraph "Developer Tools"
        DebugUI["Web-based Debug UI"]
    end
    
    Browser --> |"HTTP/HTTPS Requests"| Proxy
    WebView --> |"HTTP/HTTPS Requests"| Proxy
    Proxy --> |"Injects Debug Scripts"| Browser
    Proxy --> |"Injects Debug Scripts"| WebView
    Browser --> |"Connects via injected script"| Weinre
    WebView --> |"Connects via injected script"| Weinre
    Weinre --> |"Debugging Data"| DebugUI
    DebugUI --> |"Debug Commands"| Weinre
```

Sources: [README.md:13-14]()/[package.json:4]()/[README_EN.md:13-14]()

## HTTP/HTTPS Interception

One of the most powerful features of spy-debugger is its ability to intercept and inspect both HTTP and HTTPS traffic from mobile devices, which is essential for debugging modern web applications.

### HTTPS Interception

spy-debugger provides full HTTPS support through its certificate management system, allowing developers to inspect encrypted traffic:

```mermaid
sequenceDiagram
    participant Mobile as Mobile Device
    participant Proxy as spy-debugger Proxy
    participant Target as Target Website
    
    Mobile->>Proxy: HTTPS Request
    Note over Mobile,Proxy: Using installed certificate
    Proxy->>Target: HTTPS Request
    Target->>Proxy: HTTPS Response
    Note over Proxy,Mobile: Proxy decrypts, inspects,<br/>injects scripts, re-encrypts
    Proxy->>Mobile: Modified HTTPS Response
```

The system intelligently handles HTTPS traffic, with the ability to selectively intercept only WebView-generated HTTPS requests while ignoring native app requests that might use certificate pinning.

Sources: [README.md:16]()/[README.md:18]()/[README_EN.md:15]()

## Integrated Debugging Tools

spy-debugger integrates several powerful tools to provide a comprehensive debugging experience:

```mermaid
graph TD
    subgraph "spy-debugger"
        CLI["Command Line Interface"]
        spyProxy["spyProxy"]
        WD["weinreDelegate"]
    end
    
    subgraph "Integrated Components"
        Weinre["Weinre"]
        NodeMitm["node-mitmproxy"]
        AP["AnyProxy"]
    end
    
    CLI --> WD
    WD --> spyProxy
    WD --> Weinre
    spyProxy --> NodeMitm
    spyProxy --> AP
    
    Weinre -- "Element inspection<br/>Console logging<br/>Network tracking" --> Features1
    NodeMitm -- "HTTPS interception" --> Features2
    AP -- "Request/Response<br/>analysis" --> Features3
```

### Weinre Integration

spy-debugger integrates [weinre](http://people.apache.org/~pmuellr/weinre/docs/latest/) for remote debugging capabilities, allowing developers to:

- Inspect and modify the DOM
- View console logs
- Debug JavaScript
- Analyze network requests

spy-debugger enhances weinre with:
- Fixed console.log capturing before document ready
- Improved uncaught exception reporting
- Fixed crashes in Node.js v7

Sources: [README.md:17]()/[README.md:115-121]()/[README_EN.md:16]()

### node-mitmproxy Integration

The system uses [node-mitmproxy](https://github.com/wuchangming/node-mitmproxy) to provide HTTPS interception capabilities, which is essential for debugging modern web applications that use secure connections.

Sources: [README.md:17]()/[README_EN.md:16]()

### AnyProxy Integration

[AnyProxy](https://github.com/alibaba/anyproxy) provides comprehensive request/response analysis capabilities, allowing developers to inspect network traffic in detail.

Sources: [README.md:17]()/[README.md:33-35]()/[README_EN.md:16]()

## Script Injection Mechanism

spy-debugger's core functionality is built around its script injection mechanism, which automatically injects the necessary debugging scripts into web pages.

```mermaid
sequenceDiagram
    participant Mobile as Mobile Browser
    participant Proxy as spy-debugger Proxy
    participant Target as Target Website
    participant Weinre as Weinre Server
    
    Mobile->>Proxy: HTTP/HTTPS Request
    Proxy->>Target: Forward Request
    Target->>Proxy: HTTP/HTTPS Response (HTML)
    Note over Proxy: Read HTML content
    Note over Proxy: Inject Weinre script
    Proxy->>Mobile: Modified Response with injected script
    Mobile->>Weinre: Connect using injected script
```

Unlike traditional weinre usage which requires manual script injection, spy-debugger automatically injects the necessary scripts into all HTML responses, making the debugging process seamless and effortless.

Sources: [README.md:121]()/[README_EN.md:88-89]()

## Content Editing Mode

spy-debugger provides a special content editing mode that allows developers to directly modify web page content on the mobile device:

```mermaid
flowchart TD
    CLI["Command Line Interface"] -->|"-w true"| Proxy["spyProxy"]
    Proxy -->|"Injects contentEditable=true"| HTML["HTML Response"]
    HTML -->|"Rendered in"| Mobile["Mobile Browser"]
    Mobile -->|"Edit directly on device"| Content["Page Content"]
```

When enabled with the `-w true` flag, this feature injects `document.body.contentEditable=true` into the page, allowing direct editing of content on the device for more intuitive debugging and testing.

Sources: [README.md:24-27]()/[README.md:82-89]()

## Cross-Platform Support

spy-debugger works across multiple platforms and browsers:

- Supports any mobile browser (Chrome, Safari, etc.)
- Works with WebViews in applications (WeChat, Facebook, etc.)
- Compatible with HybridApps
- Runs on both Windows and Mac development environments

Sources: [README.md:3]()/[README.md:41-50]()/[README_EN.md:3]()

## Advanced Configuration Options

spy-debugger provides several configuration options to customize its behavior:

| Option | Description | Default | Command |
|--------|-------------|---------|---------|
| Port | Change the proxy port | 9888 | `-p 8888` |
| External Proxy | Use with other proxy tools | - | `-e http://127.0.0.1:8888` |
| Content Editing | Make page content editable | false | `-w true` |
| iframe Monitoring | Allow weinre to monitor iframes | false | `-i true` |
| Browser-only HTTPS | Only intercept browser HTTPS requests | false | `-b true` |
| HTTP Caching | Allow HTTP caching | false | `-c true` |

These configuration options provide flexibility for different debugging scenarios and can be combined to create a customized debugging environment.

Sources: [README.md:66-111]()/[README_EN.md:53-85]()

## Related Pages

- For installation and setup instructions, see [Installation & Setup](#2)
- For detailed information about certificate setup, see [Certificate Setup](#2.1)
- For more information about the proxy system, see [Proxy System](#3.1)
- For advanced usage with external proxies, see [External Proxy Integration](#6.1)

---

# Page: Installation & Setup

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

# Page: Certificate Setup

# Certificate Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo/img/QRCodeForCert.png](demo/img/QRCodeForCert.png)
- [lib/proxy/spyProxy.js](lib/proxy/spyProxy.js)

</details>



This page details the certificate installation process required for HTTPS traffic interception in spy-debugger. Certificate setup is a critical step that enables the tool to decrypt and inspect HTTPS traffic from mobile browsers and WebViews. For information about the overall installation and setup process, see [Installation & Setup](#2).

## Why Certificate Installation is Necessary

HTTPS connections are encrypted using TLS/SSL, which prevents intermediaries from viewing or modifying the traffic. For spy-debugger to inspect and modify HTTPS traffic (necessary for script injection and debugging), your mobile device must trust a custom certificate authority (CA) generated by spy-debugger.

```mermaid
flowchart LR
    subgraph "Without Certificate"
        M1["Mobile Browser"] <-->|"Encrypted HTTPS Traffic"| S1["Website"]
        P1["spy-debugger Proxy"] -.->|"Cannot Decrypt"| X1["❌"]
    end
    
    subgraph "With Certificate"
        M2["Mobile Browser"] <-->|"HTTPS"| P2["spy-debugger Proxy"]
        P2 <-->|"HTTPS"| S2["Website"]
        P2 -->|"Decrypts & Injects Scripts"| D["Debug Code"]
    end
```

Sources: [README.md:62-63]()

## Certificate Generation

The certificate is automatically generated when you first run spy-debugger. The system uses node-mitmproxy to create and manage the CA certificate.

```mermaid
flowchart TD
    Start["Start spy-debugger"] --> Check["Check for existing certificate"]
    Check -->|"Not Found"| Generate["Generate new CA certificate"]
    Generate --> Store["Store in user's home directory"]
    Check -->|"Found"| Use["Use existing certificate"]
    Store --> Ready["Ready for HTTPS interception"]
    Use --> Ready
```

Sources: [lib/proxy/spyProxy.js:67-77]()

The certificate is stored in your home directory at `~/node-mitmproxy/node-mitmproxy.ca.crt`.

## Certificate Installation on Mobile Devices

To install the certificate on your mobile device, follow these steps:

1. First, configure your mobile device to use spy-debugger as an HTTP proxy (as described in [Installation & Setup](#2))
2. Using your mobile browser (not within WeChat or other applications), visit:
   - `http://s.xxx` or scan the QR code provided by spy-debugger

```mermaid
sequenceDiagram
    participant User as "User"
    participant Mobile as "Mobile Device"
    participant Proxy as "spy-debugger Proxy"
    participant CA as "Certificate Authority File"
    
    User->>Mobile: Configure HTTP proxy settings
    Mobile->>Proxy: Request certificate page (http://s.xxx)
    Proxy->>CA: Retrieve certificate from ~/node-mitmproxy/node-mitmproxy.ca.crt
    CA->>Proxy: Return certificate file
    Proxy->>Mobile: Serve certificate as download
    Mobile->>User: Prompt to install certificate
    User->>Mobile: Confirm installation
```

Sources: [README.md:62-63](), [lib/proxy/spyProxy.js:66-80]()

### Certificate Access Mechanism

When a mobile device requests the certificate, spy-debugger serves it via one of two domains:

1. When requesting `/cert` path from the main domain (config.SPY_DEBUGGER_DOMAIN)
2. When accessing the short domain (config.SPY_DEBUGGER_SHORT_DOMAIN)

The certificate is served with the MIME type `application/x-x509-ca-cert` to ensure proper handling by the browser.

Sources: [lib/proxy/spyProxy.js:66-80]()

## Platform-Specific Instructions

### Android Certificate Installation

1. After visiting `http://s.xxx`, you'll be prompted to name and install the certificate
2. Name it anything recognizable (e.g., "spy-debugger")
3. Follow the on-screen instructions to complete installation
4. On newer Android versions (7.0+), you may need to go to Settings > Security > Encryption & Credentials > Install from storage to install the downloaded certificate

### iOS Certificate Installation

1. After visiting `http://s.xxx`, you'll be prompted to install the configuration profile
2. Tap "Allow" to download the profile
3. Go to Settings > General > Profile (or Profiles & Device Management)
4. Select the downloaded profile and tap "Install"
5. **Important**: For iOS, you need to manually trust the certificate:
   - Go to Settings > General > About > Certificate Trust Settings
   - Enable full trust for the "node-mitmproxy" root certificate

Sources: [README.md:62-63]()

## Certificate Usage in HTTPS Interception

Once installed, spy-debugger uses the certificate to:

1. Intercept HTTPS connections from the mobile browser
2. Decrypt the traffic
3. Inject debugging scripts into HTML content
4. Re-encrypt the modified content
5. Forward it to the mobile browser

```mermaid
flowchart TD
    subgraph "spy-debugger Proxy"
        Intercept["SSL Connection Interceptor"] --> Decrypt["Decrypt HTTPS Traffic"]
        Decrypt --> Modify["Inject Debug Scripts"]
        Modify --> Encrypt["Re-encrypt Traffic"]
    end
    
    Browser["Mobile Browser"] -->|"HTTPS Request"| Intercept
    Encrypt -->|"Modified Response"| Browser
    Intercept -->|"Original Request"| Server["Target Website"]
    Server -->|"Response"| Decrypt
```

Sources: [lib/proxy/spyProxy.js:48-58](), [lib/proxy/spyProxy.js:101-137]()

## Selective HTTPS Interception

By default, spy-debugger is configured to only intercept HTTPS requests from browsers, not native app requests. This is important because:

1. Native apps often use certificate pinning and would fail with a custom CA
2. Only browser traffic (WebViews) needs script injection for debugging

The detection is performed by checking the User-Agent header:

```javascript
// Only intercept browser HTTPS requests
if (!autoDetectBrowser || req.headers && req.headers['user-agent'] && 
   (/Mozilla/.test(req.headers['user-agent']) || 
    /com.apple.WebKit.Networking/i.test(req.headers['user-agent']))) {
    return true;
} else {
    return false;
}
```

Sources: [lib/proxy/spyProxy.js:48-58](), [README.md:18]()

## Troubleshooting Certificate Issues

### Common Problems

| Problem | Possible Solution |
|---------|------------------|
| Certificate not downloading | Make sure your device is using spy-debugger as its HTTP proxy |
| Certificate installation fails | Try accessing the certificate URL again, or check device storage permissions |
| "Not trusted" warnings | For iOS, verify you've enabled trust in Certificate Trust Settings |
| HTTPS sites not loading | Verify certificate installation, restart browser, or check proxy connection |
| WeChat browser issues | WeChat has additional security - use regular browser for installation |

### iOS 15+ Considerations

Starting with iOS 15, Apple changed its proxy protocol, making it more difficult to detect if requests are browser-originated. This affects the selective HTTPS interception feature.

Sources: [README.md:18](), [README.md:98-104]()

## Verifying Proper Certificate Setup

A properly configured certificate setup will allow you to:

1. Browse HTTPS websites on your mobile device
2. See the debug interface in spy-debugger showing your mobile browser's content
3. Capture HTTPS traffic in the integrated AnyProxy interface

If any of these functions are not working, double-check your certificate installation and trust settings.

Sources: [README.md:29-35]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/proxy/spyProxy.js](lib/proxy/spyProxy.js)
- [lib/weinre/weinreDelegate.js](lib/weinre/weinreDelegate.js)
- [src/proxy/spyProxy.js](src/proxy/spyProxy.js)
- [src/weinre/weinreDelegate.js](src/weinre/weinreDelegate.js)

</details>



## Purpose and Scope

This document describes the overall system architecture of spy-debugger, a tool designed for remote debugging of mobile web pages. It explains how the core components interact to provide the debugging capabilities, the data flow through the system, and the initialization process.

For specific details about the proxy implementation, see [Proxy System](#3.1). For information about the script injection process, see [Script Injection Mechanism](#3.2). For details about the Weinre integration, see [Weinre Integration](#3.3).

## High-Level Architecture

```mermaid
graph TD
    User["Developer"] -->|"starts"| CLI["Command Line Interface"]
    CLI -->|"initializes"| WD["weinreDelegate.js"]
    WD -->|"starts"| WS["Weinre Server"]
    WD -->|"configures & starts"| SP["spyProxy.js"]
    SP -->|"uses"| MP["node-mitmproxy"]
    SP -->|"may use"| AP["AnyProxy"]
    
    MP -->|"intercepts"| HTTPS["HTTPS Traffic"]
    AP -->|"intercepts"| HTTP["HTTP Traffic"]
    
    SP -->|"injects scripts via"| HU["htmlUtil.js"]
    
    Mobile["Mobile Device"] -->|"connects through"| MP
    Mobile -->|"connects through"| AP
    Mobile -->|"connects to"| WS
    
    User -->|"views"| DEBUG["Debug UI"]
    WS -->|"provides data to"| DEBUG
```

This diagram shows the high-level architecture of spy-debugger. The system begins with the developer starting the CLI, which initializes the weinreDelegate component. The weinreDelegate starts the Weinre debugging server and configures the spy proxy system. The proxy intercepts HTTP/HTTPS traffic between the mobile device and target websites, injecting debugging scripts that connect to the Weinre server.

Sources: [src/weinre/weinreDelegate.js](), [src/proxy/spyProxy.js]()

## Core Components

### weinreDelegate

The weinreDelegate component ([src/weinre/weinreDelegate.js]()) serves as the central coordinator of the system. Its responsibilities include:

1. Initializing configuration based on user input
2. Creating CA certificates for HTTPS interception
3. Starting the Weinre debug server
4. Configuring and starting the spy proxy
5. Opening the browser with the debug UI

```mermaid
flowchart TB
    run["weinreDelegate.run()"] -->|"initializes"| config["Set Configuration"]
    config -->|"gets"| port["Get Available Port"]
    port -->|"calls"| startWeinre["startWeinreServer()"]
    startWeinre -->|"calls"| weinreRun["weinre.run()"]
    weinreRun -->|"on listening"| readTemplate["Read Injection Template"]
    readTemplate -->|"creates"| injectTag["Create Script Tag"]
    injectTag -->|"configures"| createProxy["spyProxy.createProxy()"]
    createProxy -->|"on success"| startUI["Initialize Debug UI"]
    startUI -->|"calls"| openBrowser["Open Browser Interface"]
```

The diagram shows the initialization flow within the weinreDelegate component, from configuration setup to starting the Weinre server and the spy proxy, culminating in opening the debug UI in a browser.

Sources: [src/weinre/weinreDelegate.js:33-56](), [src/weinre/weinreDelegate.js:62-143]()

### spyProxy

The spyProxy component ([src/proxy/spyProxy.js]()) is responsible for intercepting HTTP/HTTPS traffic and injecting debugging scripts. Key functions include:

1. Creating and configuring a proxy server using node-mitmproxy
2. Intercepting HTTP/HTTPS requests and responses
3. Managing browser detection (optional)
4. Handling certificate management for HTTPS interception
5. Injecting the Weinre script into HTML responses

```mermaid
flowchart TB
    createProxy["spyProxy.createProxy()"] -->|"creates"| mitmProxy["createMitmProxy()"]
    mitmProxy -->|"configures"| sslInterceptor["sslConnectInterceptor()"]
    mitmProxy -->|"configures"| reqInterceptor["requestInterceptor()"]
    mitmProxy -->|"configures"| resInterceptor["responseInterceptor()"]
    
    sslInterceptor -->|"intercepts"| https["HTTPS Connection"]
    reqInterceptor -->|"modifies"| request["HTTP/HTTPS Request"]
    resInterceptor -->|"processes"| response["HTTP/HTTPS Response"]
    
    response -->|"for HTML content"| isHtml{"isHtml?"}
    isHtml -->|"yes"| chunkReplace["chunkReplace()"]
    isHtml -->|"no"| passThrough["Pass Through"]
    
    chunkReplace -->|"uses"| detectCharset["Detect Character Encoding"]
    detectCharset -->|"calls"| injectScript["htmlUtil.injectScriptIntoHtml()"]
    injectScript -->|"returns"| modifiedResponse["Modified Response"]
```

This diagram illustrates the flow of the proxy system, showing how it intercepts connections, processes requests and responses, and injects scripts into HTML content.

Sources: [src/proxy/spyProxy.js:22-189](), [src/proxy/spyProxy.js:191-225]()

### Weinre Server

The Weinre server is an instance of the Weinre debugging tool that provides the remote debugging capabilities. It's started by the weinreDelegate and listens on an available port. The debug UI connects to this server to provide the debugging interface.

### Debug UI

The Debug UI consists of two main components:

1. **Weinre Debug Interface**: Accessed through the `/client` endpoint, providing the debugging tools
2. **AnyProxy Web Interface**: When using the internal proxy system, provides detailed traffic inspection

When not using an external proxy, a wrapper UI combines both interfaces in a single page.

```mermaid
flowchart LR
    Browser["Browser"] -->|"navigates to"| DebugPage["Debug Page"]
    
    subgraph "No External Proxy"
        DebugPage -->|"loads"| WrapperUI["wrap.html Template"]
        WrapperUI -->|"iframe weinreUrl"| WeinreUI["Weinre UI at /client"]
        WrapperUI -->|"iframe anyProxyUrl"| AnyProxyUI["AnyProxy Web UI"]
    end
    
    subgraph "With External Proxy"
        DebugPage -->|"loads directly"| WeinreClient["Weinre Client"]
    end
    
    WeinreUI -->|"connects to"| WeinreServer["Weinre Server (weinre.run)"]
    AnyProxyUI -->|"connects to"| AnyProxy["AnyProxy Server"]
    WeinreClient -->|"connects to"| WeinreServer
```

This diagram shows how the debug UI is structured differently depending on whether an external proxy is used or not.

Sources: [src/weinre/weinreDelegate.js:93-134]()

## File Structure and Component Relationships

```mermaid
graph TD
    subgraph "Core Files"
        wenireDel["weinreDelegate.js"]
        spyProxyJS["spyProxy.js"]
        htmlUtilJS["htmlUtil.js"]
        httpUtilJS["httpUtil.js"]
        configJS["config.js"]
        extChildJS["externalChildProcess.js"]
    end
    
    subgraph "Template Files"
        injectTPL["inject.js.template.html"]
        wrapTPL["wrap.html"]
    end
    
    subgraph "External Dependencies"
        weinreMod["weinre"]
        mitmProxy["node-mitmproxy"]
        anyProxy["anyproxy"]
    end
    
    wenireDel -->|"main coordinator"| spyProxyJS
    wenireDel -->|"uses"| weinreMod
    wenireDel -->|"reads"| injectTPL
    wenireDel -->|"reads"| wrapTPL
    wenireDel -->|"spawns"| extChildJS
    
    spyProxyJS -->|"uses"| mitmProxy
    spyProxyJS -->|"uses"| htmlUtilJS
    spyProxyJS -->|"uses"| httpUtilJS
    spyProxyJS -->|"uses"| configJS
    
    extChildJS -->|"starts"| anyProxy
```

This diagram illustrates the relationships between source files and external dependencies in the spy-debugger system.

Sources: [src/weinre/weinreDelegate.js](), [src/proxy/spyProxy.js](), [src/proxy/externalChildProcess.js]()

## Data Flow During Debugging

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant CLI as "Command Line"
    participant WD as "weinreDelegate.js"
    participant SP as "spyProxy.js"
    participant MP as "node-mitmproxy"
    participant WS as "Weinre Server"
    participant Mobile as "Mobile Device"
    participant Target as "Target Website"
    participant UI as "Debug UI"
    
    Dev->>CLI: "Start spy-debugger with options"
    CLI->>WD: "Initialize weinreDelegate"
    WD->>WS: "Start Weinre server"
    WD->>SP: "Configure and start spyProxy"
    SP->>MP: "Set up MITM proxy"
    
    Note over Dev, Mobile: "Setup Phase"
    Dev->>Mobile: "Configure proxy settings"
    Dev->>Mobile: "Install security certificate"
    
    Note over Mobile, Target: "Debugging Session"
    Mobile->>MP: "HTTP/HTTPS Request"
    MP->>Target: "Forward Request"
    Target->>MP: "HTTP/HTTPS Response"
    MP->>SP: "Process Response"
    
    alt "HTML Response"
        SP->>SP: "Inject Weinre script via chunkReplace()"
    else "Non-HTML Response"
        SP->>SP: "Pass through unchanged"
    end
    
    SP->>Mobile: "Send Response"
    
    Note over Mobile, WS: "Debugging Connection"
    Mobile->>WS: "Connect via injected script"
    Dev->>UI: "Open Debug UI in browser"
    WS->>UI: "Send debugging data"
    Dev->>UI: "Interact with debugging tools"
    UI->>WS: "Send debugging commands"
    WS->>Mobile: "Execute debugging actions"
```

This sequence diagram illustrates the complete flow of a debugging session using spy-debugger, from initial setup to active debugging.

Sources: [src/weinre/weinreDelegate.js](), [src/proxy/spyProxy.js]()

## Initialization Process

```mermaid
flowchart TD
    Start(["Start spy-debugger"]) --> ParseArgs["Parse CLI Arguments"]
    ParseArgs --> CreateCA["weinreDelegate.createCA()"]
    CreateCA --> PortCheck{"Port Available?"}
    PortCheck -->|"No"| Error["Display Error"]
    PortCheck -->|"Yes"| FindWeinrePort["Get Available Port for Weinre"]
    FindWeinrePort --> StartWeinre["Start Weinre Server"]
    StartWeinre --> ReadInjectTemplate["Read inject.js.template.html"]
    ReadInjectTemplate --> CreateTag["Create Script Tag"]
    CreateTag --> StartProxy["Start spyProxy"]
    
    StartProxy --> ExternalProxy{"External Proxy Set?"}
    ExternalProxy -->|"Yes"| ConfigureExternal["Use External Proxy"]
    ExternalProxy -->|"No"| StartAnyProxy["Fork External Child Process"]
    
    ConfigureExternal --> OpenWeinreDirect["Open Weinre Direct UI"]
    StartAnyProxy --> CreateWrapperUI["Create Wrapper UI"]
    CreateWrapperUI --> OpenWrapperUI["Open Wrapper UI"]
    
    OpenWeinreDirect --> End(["Ready for Debugging"])
    OpenWrapperUI --> End
```

This flowchart shows the initialization process of spy-debugger, from starting the application to being ready for debugging.

Sources: [src/weinre/weinreDelegate.js:33-56](), [src/weinre/weinreDelegate.js:62-143]()

## Configuration Options

The behavior of spy-debugger can be customized through several configuration options:

| Option | Description | Default | Location |
|--------|-------------|---------|----------|
| `spyProxyPort` | Port for the proxy server | 9888 | weinreDelegate.js |
| `showIframe` | Display target page in an iframe within the debug UI | false | weinreDelegate.js |
| `autoDetectBrowser` | Only intercept traffic from browsers | true | weinreDelegate.js |
| `externalProxy` | URL of external proxy to use | undefined | weinreDelegate.js |
| `cache` | Enable caching of web resources | false | weinreDelegate.js |
| `contentEditable` | Make target page content editable | false | weinreDelegate.js |

These options are processed in [src/weinre/weinreDelegate.js:33-46]() and affect the behavior of various system components.

Sources: [src/weinre/weinreDelegate.js:24-31](), [src/weinre/weinreDelegate.js:33-56]()

## Summary

Spy-debugger's architecture follows a modular design with clear separation of concerns:

1. **weinreDelegate** serves as the central coordinator, managing system initialization and configuration
2. **spyProxy** handles traffic interception and script injection
3. **Weinre Server** provides the debugging capabilities
4. **Debug UI** offers an interface for the developer to interact with the mobile page

This design allows for flexibility in deployment (supporting both internal and external proxies) while maintaining a consistent debugging experience.

Sources: [src/weinre/weinreDelegate.js](), [src/proxy/spyProxy.js]()

---

# Page: Proxy System

# Proxy System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/proxy/spyProxy.js](lib/proxy/spyProxy.js)
- [lib/util/htmlUtil.js](lib/util/htmlUtil.js)
- [lib/util/httpUtil.js](lib/util/httpUtil.js)
- [src/proxy/spyProxy.js](src/proxy/spyProxy.js)
- [src/util/htmlUtil.js](src/util/htmlUtil.js)

</details>



The Proxy System is the core component of spy-debugger that enables remote debugging by intercepting and modifying HTTP/HTTPS traffic between mobile devices and web servers. This page explains the architecture and implementation of the proxy system, how it handles network traffic interception, and how it enables script injection for the debugging functionality.

For information about how the injected scripts work, see [Script Injection Mechanism](#3.2). For details on how spy-debugger integrates with Weinre, see [Weinre Integration](#3.3).

## Proxy System Architecture

The spy-debugger proxy system uses a Man-In-The-Middle (MITM) approach to intercept network traffic, allowing it to inspect and modify requests and responses. This is particularly important for injecting the debugging scripts into web pages.

```mermaid
graph TD
    subgraph "Client Side"
        mobileDevice["Mobile Device"]
    end
    
    subgraph "spy-debugger Proxy System"
        spyProxy["spyProxy.js"]
        mitmProxy["node-mitmproxy"]
        htmlUtil["htmlUtil.js"]
        httpUtil["httpUtil.js"]
        
        spyProxy -->|"uses"| mitmProxy
        spyProxy -->|"script injection"| htmlUtil
        spyProxy -->|"content detection"| httpUtil
    end
    
    subgraph "External Components"
        targetServer["Target Web Server"]
        weinreServer["Weinre Debug Server"]
        externalProxy["External Proxy (optional)"]
    end
    
    mobileDevice -->|"HTTP/HTTPS requests"| spyProxy
    spyProxy -->|"modified requests"| targetServer
    targetServer -->|"responses"| spyProxy
    spyProxy -->|"modified responses with injected scripts"| mobileDevice
    spyProxy -->|"redirect weinre requests"| weinreServer
    spyProxy -->|"optionally forwards through"| externalProxy
```

Sources: [src/proxy/spyProxy.js:21-189](), [lib/proxy/spyProxy.js:23-177]()

## Core Components

The proxy system consists of several key components that work together:

| Component | File | Purpose |
|-----------|------|---------|
| Proxy Creator | spyProxy.js | Creates and configures the MITM proxy instance |
| Request Interceptor | spyProxy.js | Modifies outgoing HTTP requests |
| Response Interceptor | spyProxy.js | Processes incoming HTTP responses and injects scripts |
| HTML Utility | htmlUtil.js | Provides functions for HTML manipulation and script injection |
| HTTP Utility | httpUtil.js | Contains helpers for HTTP content detection |
| External Proxy Process | externalChildProcess.js | Manages the optional external proxy functionality |

Sources: [src/proxy/spyProxy.js:21-189](), [src/util/htmlUtil.js:3-28](), [lib/util/httpUtil.js:3-19]()

## Request Flow Process

The following sequence diagram illustrates how network requests flow through the proxy system:

```mermaid
sequenceDiagram
    participant Mobile as "Mobile Device"
    participant Proxy as "spyProxy"
    participant Target as "Target Website"
    participant HTML as "htmlUtil"
    
    Mobile->>Proxy: "HTTP/HTTPS Request"
    
    Note right of Proxy: "requestInterceptor processes request"
    
    alt "Request to SPY_DEBUGGER_DOMAIN/cert"
        Proxy->>Mobile: "Return SSL Certificate"
    else "Request to SPY_WEINRE_DOMAIN"
        Proxy->>Proxy: "Redirect to local Weinre server"
    else "Normal request"
        Proxy->>Proxy: "Remove caching headers if cache=false"
        Proxy->>Proxy: "Remove accept-encoding header"
        Proxy->>Target: "Forward modified request"
        Target->>Proxy: "HTTP/HTTPS Response"
        
        Note right of Proxy: "responseInterceptor processes response"
        
        alt "Response is HTML"
            Proxy->>Proxy: "Collect response chunks"
            Proxy->>Proxy: "Detect character encoding"
            Proxy->>HTML: "Pass content for script injection"
            HTML->>HTML: "Inject debugging script tag"
            HTML->>Proxy: "Return modified HTML"
            Proxy->>Mobile: "Return modified response"
        else "Non-HTML response"
            Proxy->>Mobile: "Return unmodified response"
        end
    end
```

Sources: [src/proxy/spyProxy.js:44-150](), [lib/proxy/spyProxy.js:47-138]()

## HTTPS Interception

The proxy system selectively intercepts HTTPS connections using its own Certificate Authority (CA). This is crucial for inspecting and modifying secure traffic.

```mermaid
flowchart TD
    subgraph "SSL Interception Process"
        start["SSL Connection Request"]
        userAgent["Check User-Agent"]
        isBrowser{"Is Browser?"}
        intercept["Intercept Connection"]
        bypass["Bypass Connection"]
        
        start --> userAgent
        userAgent --> isBrowser
        isBrowser -->|"Yes"| intercept
        isBrowser -->|"No"| bypass
    end
```

The proxy uses the `sslConnectInterceptor` function to determine whether to intercept HTTPS connections. By default, it only intercepts traffic from web browsers, identified by their User-Agent headers containing either "Mozilla" or "com.apple.WebKit.Networking".

Sources: [src/proxy/spyProxy.js:44-58](), [lib/proxy/spyProxy.js:48-56]()

## Script Injection Process

When the proxy detects HTML content in responses, it injects the Weinre debugging script. This process involves:

1. Detecting if the response is HTML content
2. Identifying the character encoding of the content
3. Converting the content to a string using the detected encoding
4. Injecting the script tag into the HTML content
5. Converting the modified content back to the original encoding
6. Sending the modified response to the client

```mermaid
flowchart TD
    subgraph "Script Injection Flow"
        detect["Detect Content Type"]
        isHtml{"Is HTML?"}
        gatherChunks["Gather Response Chunks"]
        detectCharset["Detect Character Encoding"]
        decodeContent["Decode Content"]
        injectScript["Inject Script"]
        encodeContent["Encode Content"]
        sendResponse["Send Modified Response"]
        bypass["Send Original Response"]
        
        detect --> isHtml
        isHtml -->|"Yes"| gatherChunks
        isHtml -->|"No"| bypass
        gatherChunks --> detectCharset
        detectCharset --> decodeContent
        decodeContent --> injectScript
        injectScript --> encodeContent
        encodeContent --> sendResponse
    end
```

The script injection is handled by the `chunkReplace` function which manages the character encoding conversions, and the `injectScriptIntoHtml` function which inserts the script tag into the HTML.

Sources: [src/proxy/spyProxy.js:110-147](), [src/proxy/spyProxy.js:191-225](), [src/util/htmlUtil.js:7-15]()

## Integration with External Proxies

The spy-debugger proxy system can either operate standalone or integrate with an external proxy. This flexibility allows it to work alongside other debugging tools like Charles or Fiddler.

```mermaid
graph TD
    subgraph "Proxy Configuration Options"
        standalone["Standalone Mode"]
        external["External Proxy Mode"]
        
        config{"externalProxy parameter provided?"}
        createDirect["Create Direct MITM Proxy"]
        spawnChild["Spawn Child Process for AnyProxy"]
        setExternalProxy["Configure External Proxy"]
        
        config -->|"No"| spawnChild
        config -->|"Yes"| setExternalProxy
        spawnChild --> createDirect
        setExternalProxy --> createDirect
    end
```

When no external proxy is specified, spy-debugger spawns a child process that runs AnyProxy to provide additional capabilities. If an external proxy is provided, spy-debugger routes traffic through that proxy instead.

Sources: [src/proxy/spyProxy.js:154-188](), [lib/proxy/spyProxy.js:142-176]()

## Key Functions and Their Roles

The proxy system's functionality is distributed across several key functions:

| Function | Location | Purpose |
|----------|----------|---------|
| `createProxy()` | spyProxy.js | Main entry point to create and configure the proxy |
| `sslConnectInterceptor()` | spyProxy.js | Determines whether to intercept HTTPS connections |
| `requestInterceptor()` | spyProxy.js | Processes and modifies outgoing HTTP requests |
| `responseInterceptor()` | spyProxy.js | Processes and modifies incoming HTTP responses |
| `chunkReplace()` | spyProxy.js | Handles character encoding conversion and script injection |
| `injectScriptIntoHtml()` | htmlUtil.js | Inserts the debugging script into HTML content |
| `isHtml()` | httpUtil.js | Determines if a response contains HTML content |
| `isGzip()` | httpUtil.js | Checks if response content is gzip-encoded |

Sources: [src/proxy/spyProxy.js:22-189](), [src/proxy/spyProxy.js:191-225](), [src/util/htmlUtil.js:7-15](), [lib/util/httpUtil.js:9-16]()

## Configuration Options

The proxy system can be configured with various options when initialized:

| Option | Default | Description |
|--------|---------|-------------|
| port | 9888 | The port the proxy server listens on |
| weinrePort | (required) | The port of the Weinre debug server |
| injectScriptTag | (required) | The script tag to inject into HTML pages |
| autoDetectBrowser | true | Whether to only intercept browser traffic |
| externalProxy | null | URL of an external proxy to use |
| cache | (varies) | Whether to preserve caching headers |

Sources: [src/proxy/spyProxy.js:22-30](), [lib/proxy/spyProxy.js:24-33]()

## Character Encoding Handling

A key challenge in proxy-based script injection is handling different character encodings. The spy-debugger proxy uses a sophisticated approach:

```mermaid
flowchart TD
    start["Response with HTML Content"]
    detect["Detect Character Encoding"]
    isUTF8{"Is UTF-8?"}
    decodeSpecial["Decode with Detected Charset"]
    decodeUTF8["Decode as UTF-8"]
    inject["Inject Debugging Script"]
    reencodeSpecial["Re-encode with Original Charset"]
    reencodeUTF8["Re-encode as UTF-8"]
    send["Send Modified Response"]
    
    start --> detect
    detect --> isUTF8
    isUTF8 -->|"No"| decodeSpecial
    isUTF8 -->|"Yes"| decodeUTF8
    decodeSpecial --> inject
    decodeUTF8 --> inject
    inject --> reencodeSpecial
    inject --> reencodeUTF8
    reencodeSpecial --> send
    reencodeUTF8 --> send
```

This approach ensures that script injection works correctly regardless of the page's original encoding, preventing character corruption that could break the page.

Sources: [src/proxy/spyProxy.js:191-225](), [lib/proxy/spyProxy.js:179-213]()

## Security Considerations

The proxy system modifies the Content Security Policy (CSP) headers of web pages to allow the injection of debugging scripts. It does this by replacing all occurrences of "Content-Security-Policy" with "hacky" in the HTML response:

```javascript
html = html.replace(/Content-Security-Policy/ig, function (match) {
    return 'hacky';
});
```

This approach, while effective for debugging, should be noted as a security consideration since it disables an important security feature of web pages.

Sources: [src/util/htmlUtil.js:11-13](), [lib/util/htmlUtil.js:12-14]()

## System Integration

The proxy system is a central component in spy-debugger, connecting multiple parts of the system:

```mermaid
graph TD
    subgraph "spy-debugger System"
        cli["Command Line Interface"]
        weinreDel["weinreDelegate"]
        proxy["spyProxy"]
        weinreServer["Weinre Server"]
        
        cli -->|"initializes"| weinreDel
        weinreDel -->|"starts"| weinreServer
        weinreDel -->|"configures & starts"| proxy
        proxy -->|"redirects weinre requests to"| weinreServer
    end
    
    subgraph "External Systems"
        mobile["Mobile Device"]
        target["Target Websites"]
        browser["Developer's Browser"]
    end
    
    mobile -->|"configured to use"| proxy
    proxy -->|"forwards requests to"| target
    target -->|"responses intercepted by"| proxy
    proxy -->|"modified responses sent to"| mobile
    mobile -->|"connects via injected script to"| weinreServer
    browser -->|"connects to"| weinreServer
```

Sources: [src/proxy/spyProxy.js:21-30](), [lib/proxy/spyProxy.js:23-33]()

## Summary

The spy-debugger proxy system is a sophisticated component that enables remote debugging by intercepting network traffic, injecting debugging scripts, and managing encoding conversions. It serves as the bridge between mobile devices and the Weinre debugging server, making mobile web debugging possible without requiring native app modifications or browser plugins.

---

# Page: Script Injection Mechanism

# Script Injection Mechanism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/proxy/spyProxy.js](lib/proxy/spyProxy.js)
- [lib/util/htmlUtil.js](lib/util/htmlUtil.js)
- [src/util/htmlUtil.js](src/util/htmlUtil.js)
- [template/inject.js.template.html](template/inject.js.template.html)

</details>



This document details how spy-debugger injects debugging scripts into web pages to enable remote debugging capabilities. The script injection is a core part of the system that allows the Weinre debugger to connect to mobile web pages for remote inspection and debugging. For information about the overall proxy system, see [Proxy System](#3.1), and for details on Weinre integration, see [Weinre Integration](#3.3).

## Overview of Script Injection Process

The script injection mechanism enables remote debugging by intercepting HTTP/HTTPS responses, identifying HTML content, and injecting a debugging script before the content reaches the mobile browser.

```mermaid
flowchart LR
    subgraph "Request Flow"
        MobileDevice["Mobile Device"] -->|"HTTP/HTTPS Request"| SpyProxy["spyProxy"]
        SpyProxy -->|"Forward Request"| TargetServer["Target Server"]
        TargetServer -->|"HTML Response"| SpyProxy
        SpyProxy -->|"Modified HTML with Injected Script"| MobileDevice
    end
    
    subgraph "Injection Components"
        SpyProxy -.->|"Uses"| HtmlUtil["htmlUtil"]
        HtmlUtil -.->|"Applies"| ScriptTemplate["inject.js.template.html"]
    end
    
    MobileDevice -->|"Connects via Injected Script"| WeinreServer["Weinre Debug Server"]
```

Sources: [lib/proxy/spyProxy.js:101-138](), [lib/util/htmlUtil.js:7-16]()

## Script Injection Flow

### Request Interception

The spy-debugger proxy works by intercepting HTTP/HTTPS traffic. When a request is made from a mobile device, the proxy intercepts it before forwarding to the target server. For HTTPS traffic, the system uses certificate-based interception.

```mermaid
sequenceDiagram
    participant Mobile as "Mobile Browser"
    participant Proxy as "spyProxy"
    participant Target as "Target Server"
    
    Mobile->>Proxy: HTTP/HTTPS Request
    Note over Proxy: Request is processed
    Proxy->>Proxy: Remove accept-encoding header
    Proxy->>Proxy: Remove cache headers if cache=false
    Proxy->>Target: Forward modified request
    Target->>Proxy: Send HTML response
    Note over Proxy: Response is checked if HTML
    Proxy->>Proxy: If HTML, inject script
    Proxy->>Mobile: Return modified HTML response
```

Sources: [lib/proxy/spyProxy.js:58-100](), [lib/proxy/spyProxy.js:101-138]()

### Response Modification

The key to script injection happens in the `responseInterceptor` function of the proxy. When a response is received from the target server, the system:

1. Checks if the response is HTML content
2. Preserves most of the original headers (except content-length and content-security-policy)
3. Collects all response chunks
4. Modifies the HTML content by injecting the debugging script
5. Returns the modified content to the client

The actual transformation of the HTML content occurs in the `chunkReplace` function, which handles:

1. Character encoding detection and conversion
2. Script injection via `htmlUtil.injectScriptIntoHtml`
3. Converting back to the original encoding

Sources: [lib/proxy/spyProxy.js:101-138](), [lib/proxy/spyProxy.js:179-213]()

## HTML Manipulation

The HTML modification is handled by utility functions in the `htmlUtil.js` file:

```mermaid
flowchart TB
    subgraph "spyProxy.js"
        ResponseInterceptor["responseInterceptor()"]
        ChunkReplace["chunkReplace()"]
    end
    
    subgraph "htmlUtil.js"
        InjectScriptIntoHtml["injectScriptIntoHtml()"]
        CreateScriptTag["createScriptTag()"]
    end
    
    subgraph "Template"
        TemplateFile["inject.js.template.html"]
    end
    
    ResponseInterceptor -->|"Calls"| ChunkReplace
    ChunkReplace -->|"Calls"| InjectScriptIntoHtml
    CreateScriptTag -->|"Processes"| TemplateFile
    InjectScriptIntoHtml -->|"Inserts script tag into HTML"| ModifiedHTML["Modified HTML Response"]
```

The `injectScriptIntoHtml` function inserts a script tag after the opening `<head>` tag in the HTML document:

```javascript
html = html.replace(/<head>|<head\s[^<]*>/gi, function (match) {
    return match + script;
});
```

Additionally, it removes Content-Security-Policy headers that might block the injected script:

```javascript
html = html.replace(/Content-Security-Policy/ig, function (match) {
    return 'hacky';
});
```

Sources: [lib/util/htmlUtil.js:7-16](), [src/util/htmlUtil.js:7-15]()

## Script Generation

Before injection, the script template must be processed to create the actual script that will be injected. This is done by the `createScriptTag` function:

```mermaid
flowchart LR
    subgraph "weinreDelegate"
        WeinreConfig["Configuration"]
    end
    
    subgraph "htmlUtil.js"
        CreateScriptTag["createScriptTag()"]
    end
    
    subgraph "Template Processing"
        TemplateTpl["inject.js.template.html"]
        Lodash["Lodash Template Engine"]
        ScriptTag["Generated Script Tag"]
    end
    
    WeinreConfig -->|"Provides parameters"| CreateScriptTag
    TemplateTpl -->|"Template source"| CreateScriptTag
    CreateScriptTag -->|"Uses"| Lodash
    Lodash -->|"Renders"| ScriptTag
```

The `createScriptTag` function takes parameters:
- `tpl`: The template content from the inject.js.template.html file
- `showIframe`: Whether to show the iframe
- `contentEditable`: Whether to enable content editing
- `weinreDomain`: Domain to connect to Weinre service

These parameters are used to customize the injected script behavior.

Sources: [lib/util/htmlUtil.js:18-29](), [src/util/htmlUtil.js:17-28]()

## The Injected Script

The script that gets injected (`inject.js.template.html`) has several important components:

### 1. Console Log Capture

The injected script overrides the browser's console methods (log, error, debug, info, warn) to capture logs before Weinre is fully loaded:

```mermaid
flowchart TB
    subgraph "Injected Script"
        direction TB
        ConsoleOverride["Console methods override"]
        PreLogList["__spydebuggerPreLogList"]
        ExecuteConsole["executeConsole()"]
        WeinreLoad["Load Weinre script"]
        DOMEvents["DOM event listeners"]
    end
    
    ConsoleOverride -->|"Stores logs in"| PreLogList
    DOMEvents -->|"Triggers"| ExecuteConsole
    ExecuteConsole -->|"Replays logs to"| WeinreConsole["Weinre console"]
    WeinreLoad -->|"Provides"| WeinreConsole
```

This system ensures no console logs are lost during the initialization period of Weinre. Logs are stored in a temporary array and then replayed to the Weinre console once it's ready.

### 2. Weinre Connection

The script inserts the Weinre target script into the page:

```javascript
document.write('<script src="//<%= weinreDomain %>/target/target-script-min.js#anonymous"><\/script>');
```

This connects the page to the Weinre debugging service, enabling remote inspection.

### 3. Content Editing Feature (Optional)

If enabled, the script makes the document editable in the browser:

```javascript
if (<%= contentEditable %>) {
    // Make document editable...
}
```

This allows for direct manipulation of the page content for testing purposes.

### 4. Error Handling

The script adds a global error handler to capture and log JavaScript errors:

```javascript
window.onerror = function (message, url, lineNo, columnNo, errorObj) {
    console.error(message);
}
```

Sources: [template/inject.js.template.html:1-85]()

## Character Encoding Handling

A significant aspect of the script injection mechanism is handling different character encodings. The system:

1. Detects the original encoding of the HTML content
2. Decodes the content to a string using the detected encoding
3. Injects the script into the HTML string
4. Re-encodes the content using the original encoding

This ensures that the modified content maintains the same character encoding as the original, preventing display issues.

```mermaid
flowchart LR
    subgraph "Encoding Handling in chunkReplace()"
        Detect["Detect charset"]
        Decode["Decode from original charset"]
        Inject["Inject script"]
        Encode["Encode back to original charset"]
    end
    
    Buffer["Original response buffer"] --> Detect
    Detect --> Decode
    Decode -->|"Creates string"| Inject
    Inject -->|"Modified string"| Encode
    Encode --> ModifiedBuffer["Modified response buffer"]
```

Sources: [lib/proxy/spyProxy.js:179-213]()

## Integration with Proxy System

The script injection mechanism integrates with the proxy system through the `responseInterceptor` function. This function is called for every HTTP/HTTPS response passing through the proxy, and it determines whether script injection should occur.

Key integration points:

1. The proxy determines if the response is HTML using `httpUtil.isHtml(proxyRes)`
2. If it's HTML and has content, the proxy captures all response chunks
3. Once all chunks are received, it calls `chunkReplace` to perform the script injection
4. The modified content is then returned to the client

This integration ensures that script injection only occurs for HTML content and maintains the original response structure for all other content types.

Sources: [lib/proxy/spyProxy.js:101-138]()

## Summary

The script injection mechanism in spy-debugger is a critical component that enables remote debugging of mobile web pages. By intercepting HTML responses, injecting a specialized script, and handling character encodings properly, spy-debugger creates a seamless debugging experience that connects mobile browsers to the Weinre debugging service.

The process involves:
1. Intercepting HTTP/HTTPS responses via the proxy
2. Identifying HTML content
3. Injecting a customized script at the beginning of the HTML document
4. Preserving character encodings and content integrity
5. Establishing a connection to the Weinre server for remote debugging

This system allows developers to debug mobile web pages using familiar tools and interfaces without requiring special apps or configurations on the mobile device itself.

---

# Page: Weinre Integration

# Weinre Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [buildin_modules/weinre/lib/weinre.js](buildin_modules/weinre/lib/weinre.js)
- [lib/weinre/weinreDelegate.js](lib/weinre/weinreDelegate.js)
- [src/weinre/weinreDelegate.js](src/weinre/weinreDelegate.js)

</details>



Weinre (Web Inspector Remote) provides the core remote debugging functionality in spy-debugger. This page documents how spy-debugger integrates with Weinre to enable Chrome DevTools-like inspection and debugging capabilities for mobile web pages.

For information about the network traffic interception mechanism, see [Proxy System](#3.1). For details on how debugging scripts are injected into web pages, see [Script Injection Mechanism](#3.2).

## Weinre Architecture Overview

Weinre in spy-debugger follows a client-server architecture where three key components interact:

```mermaid
flowchart TD
    subgraph "Developer's Machine"
        WS["Weinre Server"]
        DUI["Debug UI"]
    end
    
    subgraph "Mobile Device"
        TP["Target Page"]
        IS["Injected Script"]
    end
    
    WS <--> |"WebSocket /ws/client"| DUI
    TP --> IS
    IS <--> |"WebSocket /ws/target"| WS
    
    style WS stroke-width:2px
    style IS stroke-width:2px
```

Sources: [lib/weinre/weinreDelegate.js](), [buildin_modules/weinre/lib/weinre.js:119-157]()

1. **Weinre Server**: Runs on the developer's machine, handles connections from both the debug UI and target pages
2. **Debug UI**: Chrome DevTools-like interface that runs in the developer's browser
3. **Target Client**: JavaScript code injected into the mobile web page being debugged

## Core Integration Components

The Weinre integration in spy-debugger is primarily managed by the `weinreDelegate.js` module, which serves as the coordinator between spy-debugger's components and the Weinre server.

```mermaid
flowchart TD
    subgraph "Integration Components"
        WD["weinreDelegate.js"]
        WJ["weinre.js (builtin)"]
        SP["spyProxy.js"]
        HU["htmlUtil.js"]
        TPL["inject.js.template.html"]
    end

    subgraph "Key Functions"
        WR["weinreDelegate.run()"]
        WS["startWeinreServer()"]
        WRUN["weinre.run()"]
        HTCH["HttpChannelHandler"]
        CST["createScriptTag()"]
        CPX["createProxy()"]
    end

    WD --> WR
    WD --> WS
    WR --> WS
    WS --> WRUN
    WJ --> WRUN
    WRUN --> HTCH
    WD --> HU
    HU --> CST
    WD --> SP
    SP --> CPX
    HU --> TPL
```

Sources: [lib/weinre/weinreDelegate.js](), [buildin_modules/weinre/lib/weinre.js]()

## Initialization Process

The Weinre server initialization follows this sequence:

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant WD as "weinreDelegate"
    participant Port as "Port Allocation"
    participant Weinre as "weinre.run()"
    participant HTML as "htmlUtil"
    participant Proxy as "spyProxy"
    participant Browser as "Browser"
    
    CLI->>WD: "run({options})"
    WD->>Port: "Create temporary server"
    Port->>WD: "Return available port"
    WD->>Weinre: "run({httpPort, boundHost, etc})"
    Weinre->>Weinre: "Initialize services"
    Weinre->>Weinre: "Start HTTP server"
    Weinre-->>WD: "'listening' event"
    WD->>HTML: "createScriptTag()"
    HTML->>WD: "Return injection script"
    WD->>Proxy: "createProxy(port, script, etc)"
    WD->>Browser: "Open debug UI"
```

Sources: [lib/weinre/weinreDelegate.js:32-55](), [lib/weinre/weinreDelegate.js:61-140]()

1. The CLI calls `weinreDelegate.run()` with configuration options
2. An available port is determined by creating and closing a temporary HTTP server
3. `startWeinreServer()` is called with the allocated port
4. The built-in Weinre server is started via `weinre.run()`
5. When the server is ready (listening), the script injection is configured
6. The proxy is set up to inject the Weinre script into web pages
7. The debug UI is automatically opened in a browser

## Weinre Server Configuration

The Weinre server is configured with these parameters in [lib/weinre/weinreDelegate.js:65-73]():

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `httpPort` | Dynamic | Port for the Weinre server |
| `boundHost` | '-all-' | Accept connections from any IP address |
| `verbose` | false | Disable verbose logging |
| `debug` | false | Disable debug mode |
| `readTimeout` | 5 | Connection read timeout in seconds |
| `deathTimeout` | 15 | Time before inactive connections are closed |

## Script Injection Integration

The Weinre script injection process integrates with spy-debugger's proxy system:

1. The template file is read from `inject.js.template.html`
2. `htmlUtil.createScriptTag()` generates the script tag with configuration:
   ```javascript
   var injectScriptTag = htmlUtil.createScriptTag({
       tpl: tpl,
       showIframe: showIframe,
       contentEditable: contentEditable,
       weinreDomain: config.SPY_WEINRE_DOMAIN
   });
   ```
3. The script tag is passed to `spyProxy.createProxy()` for injection
4. When a mobile browser requests a page through the proxy, the script is injected
5. The injected script connects back to the Weinre server on the `/ws/target` endpoint

Sources: [lib/weinre/weinreDelegate.js:75-85]()

## WebSocket Channels

The Weinre server sets up two critical WebSocket endpoints:

| Endpoint | Handler | Purpose |
|----------|---------|---------|
| `/ws/client` | `HttpChannelHandler` | For debug UI connections |
| `/ws/target` | `HttpChannelHandler` | For mobile target connections |

These channels enable bidirectional communication between:
- The developer's browser (debug client)
- The Weinre server
- The mobile browser (with injected script)

Sources: [buildin_modules/weinre/lib/weinre.js:119-157]()

## Debug UI Implementation

When spy-debugger starts, it automatically opens the appropriate debug UI:

### Default Mode
If no external proxy is configured, a combined UI is opened that includes:
- Weinre debugging interface (DOM inspection, console, etc.)
- AnyProxy interface (network inspection)

This UI is created by wrapping both interfaces in a template from `wrap.html`:

```javascript
var fileString = _.template(fileTemp)({
    weinreUrl: 'http://127.0.0.1:' + port + '/client',
    anyProxyUrl: 'http://127.0.0.1:' + webPort
});
```

### External Proxy Mode
When using an external proxy, only the Weinre interface is opened directly:
```javascript
child_process.exec('open http://127.0.0.1:' + port + '/client');
```

Sources: [lib/weinre/weinreDelegate.js:94-131]()

## Configuration Options

The Weinre integration can be configured through these options passed to `weinreDelegate.run()`:

| Option | Type | Purpose |
|--------|------|---------|
| `cusSpyProxyPort` | Number | Custom port for the spy proxy |
| `cusShowIframe` | Boolean | Show an iframe with debug information |
| `cusAutoDetectBrowser` | Boolean | Automatically detect browser for injection |
| `cusExternalProxy` | Object | External proxy configuration |
| `cusCache` | Boolean | Enable response caching |
| `cusContentEditable` | Boolean | Make content editable in the target |

Sources: [lib/weinre/weinreDelegate.js:32-45]()

## Error Handling

Weinre integration includes robust error handling:

1. Domain-based error catching using Node.js domains:
   ```javascript
   var d = domain.create();
   d.on('error', function (err) {
       console.log(err.message);
   });
   ```

2. Event listeners for server errors:
   ```javascript
   weinreServer.on('error', (e) => {
       console.error(e);
   });
   ```

3. Temporary server for port allocation to ensure availability before starting the Weinre server

Sources: [lib/weinre/weinreDelegate.js:18-21](), [lib/weinre/weinreDelegate.js:136-138]()

## Integration Flow Diagram

This diagram shows the complete flow from initialization to debugging:

```mermaid
flowchart TD
    CLI["CLI Command"] --> WR["weinreDelegate.run()"]
    WR --> AP["Allocate Port"]
    AP --> SW["startWeinreServer()"]
    SW --> WRun["weinre.run()"]
    WRun --> SS["Weinre Services Start"]
    SS --> WSrv["HTTP Server Starts"]
    WSrv --> Li["'listening' Event"]
    Li --> RT["Read Template"]
    RT --> CST["createScriptTag()"]
    CST --> CPX["createProxy()"]
    CPX --> PRS["Proxy Server Starts"]
    PRS --> BrO["Open Browser UI"]
    
    subgraph "User Debugging Flow"
        MB["Mobile Browses (via Proxy)"]
        SI["Script Injected"]
        TC["Target Connects to /ws/target"]
        DC["Debug UI Connects to /ws/client"]
        Int["User Interacts with Debug UI"]
    end
    
    PRS --> MB
    MB --> SI
    SI --> TC
    BrO --> DC
    DC --> Int
```

Sources: [lib/weinre/weinreDelegate.js](), [buildin_modules/weinre/lib/weinre.js]()

Through this integration of Weinre, spy-debugger provides a robust remote debugging capability for mobile web development.

---

# Page: Command Line Interface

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

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/weinre/weinreDelegate.js](lib/weinre/weinreDelegate.js)
- [template/anyproxy_index.html](template/anyproxy_index.html)
- [template/inject.js.template.html](template/inject.js.template.html)
- [template/wrap.html](template/wrap.html)

</details>



## Purpose and Scope

This document describes the web-based user interface of spy-debugger, which provides the visual control panel for mobile web debugging. The UI integrates both page inspection/debugging functionality (via Weinre) and network traffic monitoring (via AnyProxy) into a single interface. For information about the command line interface used to launch spy-debugger, see [Command Line Interface](#4).

## Overview of the UI System

The spy-debugger UI consists of a web-based interface that automatically launches in the user's browser when the tool starts. The interface provides a unified experience that combines two main debugging tools:

1. **Page Debugging** (Weinre) - For DOM inspection, JavaScript debugging, and console access
2. **Request Capture** (AnyProxy) - For monitoring and analyzing network requests

The UI is generated dynamically by the system when spy-debugger starts, with different behaviors depending on whether an external proxy is configured.

```mermaid
flowchart TD
    subgraph "User Interface System"
        CLI["Command Line Interface"] -->|starts| WeinreDelegate["weinreDelegate"]
        WeinreDelegate -->|creates| UIServer["GUI Server"]
        WeinreDelegate -->|reads| WrapTemplate["wrap.html template"]
        UIServer -->|serves| WebUI["Combined Web UI"]
        WebUI -->|embeds| WeinreUI["Weinre UI"]
        WebUI -->|embeds| AnyProxyUI["AnyProxy UI"]
        WeinreDelegate -->|auto-opens| Browser["Browser"]
        Browser -->|displays| WebUI
    end

    subgraph "Debugging Target"
        MobileDevice["Mobile Device"]
        WebPage["Web Page"]
    end
    
    WebUI -.->|controls debugging of| WebPage
    MobileDevice -->|displays| WebPage
```

Sources: [lib/weinre/weinreDelegate.js:85-134](), [template/wrap.html:1-146]()

## UI Generation Process

When spy-debugger starts, the following process creates and displays the UI:

1. The weinreDelegate component starts a Weinre server
2. If no external proxy is configured, a GUI server is created
3. The wrap.html template is read and populated with dynamic data
4. A browser window automatically opens pointing to the UI server

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "CLI"
    participant WD as "weinreDelegate"
    participant WS as "Weinre Server"
    participant GUI as "GUI Server"
    participant Browser as "Browser"

    User->>CLI: Launch spy-debugger
    CLI->>WD: Initialize with options
    WD->>WS: Start weinre server
    WD->>WD: Read wrap.html template
    
    alt No External Proxy
        WD->>GUI: Create GUI server
        WD->>GUI: Set up template with weinre and anyproxy URLs
        WD->>Browser: Auto-open http://127.0.0.1:[GUI Port]
    else External Proxy
        WD->>Browser: Auto-open http://127.0.0.1:[Weinre Port]/client
    end
    
    Browser->>User: Display debugging interface
```

Sources: [lib/weinre/weinreDelegate.js:61-139]()

## Main UI Components

The spy-debugger web interface consists of these main components:

1. **Control Bar** - Left sidebar with buttons to switch between debugging modes
2. **Monitor Area** - Main content area displaying either Weinre or AnyProxy in an iframe
3. **Page Debug Panel** - Weinre interface for inspecting and debugging web pages
4. **Request Capture Panel** - AnyProxy interface for monitoring network requests

### Control Bar

The control bar provides the primary navigation between the two main debugging modes:

| Button | Label | Function |
|--------|-------|----------|
| Page Debug | 页面调试 | Activates the Weinre debugging interface |
| Request Capture | 请求抓包 | Activates the AnyProxy network monitoring interface |

The currently active mode is highlighted by changing the button's appearance from outline to filled style.

Sources: [template/wrap.html:17-105]()

### UI Layout Structure

```mermaid
graph TD
    subgraph "spy-debugger UI"
        Container["Container"] --> ControlBar["Control Bar"]
        Container --> Monitor["Monitor Area"]
        
        ControlBar --> PageDebugBtn["Page Debug Button"]
        ControlBar --> RequestCaptureBtn["Request Capture Button"]
        ControlBar --> GithubLink["GitHub Link"]
        
        Monitor --> WeinreFrame["Weinre iframe"]
        Monitor --> AnyProxyFrame["AnyProxy iframe"]
    end
    
    PageDebugBtn -->|activates| WeinreFrame
    RequestCaptureBtn -->|activates| AnyProxyFrame
    
    WeinreFrame -->|displays| WeinreUI["Weinre Debug Interface"]
    AnyProxyFrame -->|displays| AnyProxyUI["AnyProxy Interface"]
```

Sources: [template/wrap.html:13-114]()

## Panel Switching Mechanism

The spy-debugger UI implements a simple tab switching mechanism using JavaScript to toggle the visibility of the two main panels. When a user clicks on either the Page Debug or Request Capture button:

1. The clicked button's style changes to "on"
2. The other button's style changes to "off"
3. The corresponding iframe is displayed
4. The other iframe is hidden

This provides a clean, focused interface where only one debugging tool is visible at a time.

Sources: [template/wrap.html:116-145]()

## Weinre Integration (Page Debugging)

The Weinre debugging interface provides standard web development tools similar to browser DevTools:

1. **DOM Inspector** - For viewing and modifying the HTML structure
2. **Element Styles** - For inspecting and changing CSS
3. **Console** - For viewing logs and executing JavaScript
4. **Resources** - For inspecting loaded resources
5. **Network** - For basic network inspection

The Weinre interface is loaded in an iframe pointing to `http://127.0.0.1:[weinrePort]/client`.

Sources: [lib/weinre/weinreDelegate.js:108-114](), [template/wrap.html:107-109]()

## AnyProxy Integration (Request Capture)

The AnyProxy panel provides detailed network traffic monitoring capabilities:

1. **Request List** - Shows all HTTP/HTTPS requests made by the mobile device
2. **Request Details** - Displays headers, parameters, and response data
3. **Controls** - For stopping/resuming traffic capture and clearing the list
4. **Certificate Management** - Tools for downloading and managing the root certificate

The AnyProxy UI is loaded in an iframe pointing to `http://127.0.0.1:[webPort]`.

Sources: [lib/weinre/weinreDelegate.js:113-115](), [template/wrap.html:110-112](), [template/anyproxy_index.html:1-58]()

## Script Injection for Remote Debugging

To enable remote debugging, spy-debugger injects a script into web pages loaded on the mobile device. This script:

1. Intercepts console messages
2. Establishes a connection to the Weinre server
3. Enables content editing mode if configured

The script injection is handled by the proxy server, which modifies HTML responses before they reach the mobile device.

```mermaid
flowchart LR
    subgraph "Script Injection Process"
        SpyProxy["spyProxy"] -->|uses| HtmlUtil["htmlUtil"]
        HtmlUtil -->|reads| InjectTemplate["inject.js.template.html"]
        InjectTemplate -->|gets processed with| TemplateVars["Template Variables"]
        TemplateVars -->|includes| WeinreDomain["Weinre Domain"]
        TemplateVars -->|includes| ShowIframe["showIframe setting"]
        TemplateVars -->|includes| ContentEditable["contentEditable setting"]
        HtmlUtil -->|generates| ScriptTag["Injection Script Tag"]
        SpyProxy -->|inserts into| WebPage["Web Page Response"]
    end
```

Sources: [lib/weinre/weinreDelegate.js:75-84](), [template/inject.js.template.html:1-85]()

## External Proxy Mode vs. Integrated UI

Spy-debugger provides two UI modes depending on whether an external proxy is configured:

1. **Integrated UI Mode** (default):
   - A single interface combining both Weinre and AnyProxy
   - Accessible at `http://127.0.0.1:[guiPort]`
   - Provides tab-based switching between debugging tools

2. **External Proxy Mode**:
   - Only the Weinre interface is provided directly
   - Accessible at `http://127.0.0.1:[weinrePort]/client`
   - Network inspection is handled by the external proxy tool

The mode is determined by the `cusExternalProxy` parameter when starting spy-debugger.

Sources: [lib/weinre/weinreDelegate.js:92-130]()

## Usage Scenarios

### Page Debugging Workflow

1. Start spy-debugger with the desired options
2. Configure the mobile device to use the proxy
3. Open the web page to debug on the mobile device
4. In the spy-debugger UI, click the "Page Debug" button (default)
5. Use the Weinre interface to inspect elements, view console logs, and debug JavaScript

### Network Monitoring Workflow

1. Start spy-debugger with the desired options
2. Configure the mobile device to use the proxy
3. Open the web page to monitor on the mobile device
4. In the spy-debugger UI, click the "Request Capture" button
5. Use the AnyProxy interface to monitor network requests and responses

The UI design allows easy switching between these workflows during a debugging session.

Sources: [template/wrap.html:92-97](), [template/wrap.html:116-145]()

## Technical Implementation Details

The UI implementation uses a combination of:

1. **HTML Templates** - Basic structure defined in wrap.html
2. **CSS Styling** - Responsive design with state-based styling
3. **JavaScript** - For panel switching and control
4. **Iframes** - To embed the Weinre and AnyProxy interfaces
5. **Template Substitution** - To inject dynamic values like ports and URLs

The UI server is a simple HTTP server created on-the-fly that serves the rendered template.

Sources: [lib/weinre/weinreDelegate.js:94-120](), [template/wrap.html:4-83]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.babelrc](.babelrc)
- [README.md](README.md)
- [lib/proxy/externalChildProcess.js](lib/proxy/externalChildProcess.js)
- [src/proxy/externalChildProcess.js](src/proxy/externalChildProcess.js)

</details>



This page covers the advanced capabilities of spy-debugger that extend beyond basic mobile web debugging. These features allow for more complex debugging scenarios, integration with other tools, and enhanced content manipulation. For basic installation and setup information, see [Installation & Setup](#2).

## Overview of Advanced Features

spy-debugger offers several powerful features that enhance the debugging experience beyond standard capabilities:

```mermaid
flowchart LR
    subgraph "Advanced Features"
        A["External Proxy Integration"]
        B["Content Editing Mode"]
        C["iframe Monitoring"]
        D["Browser-only HTTPS Interception"]
        E["HTTP Caching Control"]
    end
    
    User((Developer)) --> A & B & C & D & E
```

Sources: [README.md:75-111]()

## External Proxy Integration

spy-debugger can work with external proxy tools like Charles and Fiddler, extending its capabilities with advanced traffic analysis features provided by these specialized tools.

### How It Works

```mermaid
flowchart TB
    subgraph "spy-debugger System"
        CLI["Command Line Interface"]
        WDEL["weinreDelegate"]
        EXT["External Proxy Integration"]
    end
    
    subgraph "External Tools"
        direction LR
        CHARLES["Charles Proxy"]
        FIDDLER["Fiddler"]
        OTHER["Other Proxy Tools"]
    end
    
    CLI -->|"Starts with -e flag"| EXT
    EXT -->|"Routes traffic to"| CHARLES
    EXT -->|"Routes traffic to"| FIDDLER
    EXT -->|"Routes traffic to"| OTHER
    
    MOBILE["Mobile Device"] --> EXT
    EXT -->|"Processed traffic"| MOBILE
```

When using external proxy integration, spy-debugger forwards intercepted traffic to another proxy tool, allowing for more advanced traffic analysis and manipulation.

### Configuration

To use an external proxy, use the `-e` flag followed by the proxy URL:

```
spy-debugger -e http://127.0.0.1:8888
```

This will:
1. Disable spy-debugger's built-in AnyProxy interface
2. Forward all traffic through the specified external proxy
3. Still inject Weinre debugging scripts into HTML responses

Sources: [README.md:75-80](), [src/proxy/externalChildProcess.js:22-34]()

### Technical Implementation

spy-debugger uses a child process mechanism to handle external proxy integration through AnyProxy:

```mermaid
sequenceDiagram
    participant CLI as "Command Line Interface"
    participant Child as "External Child Process"
    participant AnyProxy as "AnyProxy Instance"
    participant External as "External Proxy Tool"
    
    CLI->>Child: Start message with options
    Child->>Child: Create temporary servers
    Child->>Child: Determine available ports
    Child->>AnyProxy: Configure and start
    Child->>CLI: Return assigned ports
    
    Note over AnyProxy, External: Traffic Flow
    AnyProxy->>External: Forward HTTP/HTTPS traffic
    External->>AnyProxy: Return processed responses
```

The implementation uses asynchronous port assignment to avoid conflicts with other services.

Sources: [src/proxy/externalChildProcess.js:10-34](), [lib/proxy/externalChildProcess.js:16-40]()

## Content Editing Mode

This feature enables direct in-browser editing of web page content, making it easier to test UI changes without modifying source code.

### How It Works

```mermaid
flowchart LR
    subgraph "spy-debugger"
        direction TB
        CMD["Command Line -w true"]
        PROXY["Proxy Server"]
        INJECTOR["Script Injector"]
    end
    
    subgraph "Mobile Browser"
        direction TB
        PAGE["Web Page"]
        DOM["DOM Elements"]
    end
    
    CMD -->|"Enables mode"| PROXY
    PROXY -->|"Intercepts HTML"| INJECTOR
    INJECTOR -->|"Injects content\neditable script"| PAGE
    PAGE -->|"Makes all content\neditable"| DOM
    USER["User"] -->|"Can directly edit"| DOM
```

The content editing mode injects JavaScript code into intercepted web pages that makes the entire document editable, allowing direct manipulation of text, styles, and layout.

### Enabling Content Editing Mode

To enable content editing mode, use the `-w` flag:

```
spy-debugger -w true
```

### Implementation Details

Content editing mode works by injecting the following code into the document:

```javascript
document.body.contentEditable = true
```

This simple injection allows for direct in-browser editing of any text content, making it easier to test UI changes without having to modify the source code.

**Limitations:**
- Does not work properly with pages using iScroll framework
- Changes are not persistent (lost on page refresh)
- Certain dynamic elements may resist editing

Sources: [README.md:82-89]()

## iframe Monitoring

spy-debugger can monitor and debug content loaded within iframes, which is especially useful for complex web applications that use frames for content separation.

### How It Works

```mermaid
flowchart TB
    subgraph "Main Page"
        PARENT["Parent Document"]
        IFRAME1["iframe 1"]
        IFRAME2["iframe 2"]
    end
    
    subgraph "spy-debugger"
        WEINRE["Weinre Debugger"]
        CMD["Command -i true"]
    end
    
    CMD -->|"Enables"| WEINRE
    WEINRE -->|"Monitors"| PARENT
    WEINRE -->|"Monitors when\nenabled"| IFRAME1
    WEINRE -->|"Monitors when\nenabled"| IFRAME2
```

By default, spy-debugger only monitors the main page. When iframe monitoring is enabled, the weinre debugger script is injected into all iframe content as well.

### Enabling iframe Monitoring

To enable iframe monitoring, use the `-i` flag:

```
spy-debugger -i true
```

This allows the Weinre debugger to access the DOM, console, and network activity of content within iframes.

Sources: [README.md:91-96]()

## Browser-only HTTPS Interception

This feature allows spy-debugger to selectively intercept only browser-initiated HTTPS requests, avoiding conflicts with native app requests that might use certificate pinning.

### How It Works

```mermaid
flowchart TD
    REQUESTS["Mobile Device Requests"]
    FILTER["User-Agent Filter"]
    PROXY["spy-debugger Proxy"]
    BROWSER["Browser Requests"]
    APP["Native App Requests"]
    
    REQUESTS --> FILTER
    FILTER -->|"When -b true"| BROWSER & APP
    BROWSER -->|"Intercepted"| PROXY
    APP -->|"Bypassed"| TARGET["Target Servers"]
```

This feature helps avoid issues with native apps that use SSL certificate pinning, which would otherwise fail when spy-debugger attempts to intercept their HTTPS traffic.

### Configuration

To enable browser-only HTTPS interception, use the `-b` flag:

```
spy-debugger -b true
```

**Note:** Due to changes in iOS 15's proxy protocol, this feature can no longer reliably detect whether requests are browser-initiated on iOS 15+ devices.

**Usage Recommendations:**
- Enable `-b true` (default) in most scenarios
- Set to `-b false` for browsers with incorrect user-agent information (e.g., UC Browser)

Sources: [README.md:98-104]()

## HTTP Caching Control

spy-debugger can enable or disable HTTP caching, which affects how responses are stored and reused by the browser.

### How It Works

```mermaid
flowchart LR
    subgraph "spy-debugger"
        CMD["Command -c true/false"]
        PROXY["Proxy Server"]
    end
    
    CMD -->|"Controls"| PROXY
    PROXY -->|"With caching disabled\n(default)"| NO_CACHE["Removes\nCache Headers"]
    PROXY -->|"With caching enabled\n(-c true)"| CACHE["Preserves\nCache Headers"]
    
    NO_CACHE -->|"Forces fresh content"| BROWSER["Mobile Browser"]
    CACHE -->|"Allows content\ncaching"| BROWSER
```

By default, spy-debugger disables HTTP caching to ensure you always see the most recent version of resources. This is useful during development when content changes frequently.

### Enabling HTTP Caching

To enable HTTP caching, use the `-c` flag:

```
spy-debugger -c true
```

When enabled, the proxy will preserve cache headers in responses, allowing the browser to cache resources according to normal HTTP caching rules.

Sources: [README.md:106-111]()

## Advanced Configuration Summary

The following table summarizes all available advanced configuration options:

| Flag | Default | Description | Example |
|------|---------|-------------|---------|
| `-e` | None | External proxy URL | `spy-debugger -e http://127.0.0.1:8888` |
| `-w` | `false` | Content editing mode | `spy-debugger -w true` |
| `-i` | `false` | iframe monitoring | `spy-debugger -i true` |
| `-b` | `false` | Browser-only HTTPS interception | `spy-debugger -b true` |
| `-c` | `false` | HTTP caching | `spy-debugger -c true` |
| `-p` | `9888` | Custom port | `spy-debugger -p 8888` |

These options can be combined to create a customized debugging environment suited to specific debugging scenarios.

Sources: [README.md:66-111]()

## Integration with Workflow

The following diagram illustrates how the advanced features integrate with the overall spy-debugger workflow:

```mermaid
flowchart TB
    START["Start spy-debugger\nwith advanced options"]
    CONFIG["Configure mobile\ndevice proxy"]
    CERT["Install certificate\non device"]
    DEBUG["Begin debugging session"]
    
    subgraph "Advanced Features Configuration"
        EXTERNAL["External Proxy\n-e http://proxy:port"]
        EDIT["Content Editing\n-w true"]
        IFRAME["iframe Monitoring\n-i true"]
        BROWSER["Browser-only HTTPS\n-b true"]
        CACHE["HTTP Caching\n-c true"]
    end
    
    START --> EXTERNAL & EDIT & IFRAME & BROWSER & CACHE
    EXTERNAL & EDIT & IFRAME & BROWSER & CACHE --> CONFIG
    CONFIG --> CERT
    CERT --> DEBUG
```

For more detailed information about specific advanced features, see [External Proxy Integration](#6.1) and [Content Editing Mode](#6.2).

Sources: [README.md:52-64](), [README.md:66-111]()

---

# Page: External Proxy Integration

# External Proxy Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.babelrc](.babelrc)
- [README.md](README.md)
- [lib/proxy/externalChildProcess.js](lib/proxy/externalChildProcess.js)

</details>



This document details how to integrate spy-debugger with external proxy tools like Charles or Fiddler. While spy-debugger includes a built-in proxy (AnyProxy) for packet capturing, you may prefer to use it with your existing proxy tools for more advanced traffic analysis, debugging, or manipulation capabilities.

For information about the core Proxy System architecture, see [Proxy System](#3.1).

## Overview of External Proxy Integration

spy-debugger allows you to delegate the proxy functionality to an external tool of your choice while still benefiting from spy-debugger's script injection and remote debugging capabilities. This provides you with the flexibility to use specialized tools for specific debugging tasks.

```mermaid
flowchart LR
    subgraph "spy-debugger"
        CLI["Command Line Interface"]
        WD["weinreDelegate"]
        Weinre["Weinre Server"]
    end
    
    subgraph "External Tools"
        ExtProxy["External Proxy\n(Charles/Fiddler)"]
    end
    
    Mobile["Mobile Browser"]
    Dev["Developer Browser"]
    
    CLI -->|"starts with -e flag"| WD
    WD -->|"configures"| Weinre
    Mobile -->|"HTTP/HTTPS requests"| ExtProxy
    ExtProxy -->|"forwards for script injection"| WD
    WD -->|"injects Weinre script"| Mobile
    Mobile -->|"connects via WebSocket"| Weinre
    Weinre -->|"debugging interface"| Dev
```

Sources: [README.md:75-80](), [lib/proxy/externalChildProcess.js:28-40]()

## How External Proxy Integration Works

When you start spy-debugger with an external proxy configuration, the tool bypasses its internal proxy setup and establishes a connection with your specified external proxy. The script injection mechanism remains active, allowing remote debugging while traffic analysis is handled by your external tool.

```mermaid
sequenceDiagram
    participant Developer
    participant CLI as spy-debugger CLI
    participant WeinreServer as Weinre Server
    participant ExternalProxy as External Proxy
    participant MobileDevice as Mobile Device
    participant TargetSite as Target Website
    
    Developer->>CLI: Start with -e flag
    CLI->>WeinreServer: Initialize and start
    Developer->>ExternalProxy: Configure and start
    
    Note over MobileDevice: Configure to use External Proxy
    
    MobileDevice->>ExternalProxy: HTTP/HTTPS Request
    ExternalProxy->>TargetSite: Forward Request
    TargetSite->>ExternalProxy: Return Response
    ExternalProxy->>MobileDevice: Modified Response with injected script
    
    MobileDevice->>WeinreServer: Connect via injected script
    Developer->>WeinreServer: Open debug interface
```

Sources: [README.md:75-80](), [lib/proxy/externalChildProcess.js:42-102]()

## Configuring External Proxy Integration

### Basic Configuration

To use spy-debugger with an external proxy, use the `-e` command line flag followed by the proxy URL:

```
spy-debugger -e http://127.0.0.1:8888
```

This tells spy-debugger to forward traffic to the specified proxy address (in this example, a local proxy running on port 8888).

### Configuration Workflow

1. Start your external proxy tool (Charles, Fiddler, etc.)
2. Note the proxy address and port (typically something like `http://127.0.0.1:8888`)
3. Start spy-debugger with the `-e` flag pointing to your proxy
4. Configure your mobile device to use the spy-debugger's proxy address (not the external proxy directly)
5. Install the spy-debugger certificate on your mobile device
6. Begin debugging your web pages

Sources: [README.md:75-80]()

## System Architecture with External Proxy

When using an external proxy, spy-debugger's architecture changes slightly compared to the default configuration.

```mermaid
graph TD
    subgraph "Default Setup"
        CLI1["CLI"]
        WD1["weinreDelegate"]
        W1["Weinre Server"]
        SP1["spyProxy"]
        AP["AnyProxy"]
    
        CLI1 -->|"initializes"| WD1
        WD1 -->|"starts"| W1
        WD1 -->|"configures"| SP1
        SP1 -->|"uses"| AP
    end
    
    subgraph "External Proxy Setup"
        CLI2["CLI"]
        WD2["weinreDelegate"]
        W2["Weinre Server"]
        EP["External Proxy\n(Charles/Fiddler)"]
    
        CLI2 -->|"initializes with -e flag"| WD2
        WD2 -->|"starts"| W2
        WD2 -.->|"bypasses internal proxy"| EP
    end
    
    subgraph "Client Devices"
        MB["Mobile Browser"]
        DB["Debug Browser"]
    end
    
    SP1 -->|"intercepts traffic"| MB
    EP -->|"intercepts traffic"| MB
    MB -->|"debugging connection"| W1
    MB -->|"debugging connection"| W2
    W1 -->|"debug interface"| DB
    W2 -->|"debug interface"| DB
```

Sources: [README.md:75-80](), [lib/proxy/externalChildProcess.js:1-40]()

## Compatible External Proxy Tools

spy-debugger can work with various external proxy tools, including:

| Proxy Tool | Description | Common Use Cases |
|------------|-------------|------------------|
| Charles    | HTTP proxy, HTTP monitor, and reverse proxy application | Detailed request/response analysis, throttling, mapping |
| Fiddler    | Web debugging proxy | Traffic capture, performance testing, security testing |
| mitmproxy  | SSL-capable intercepting proxy | Command-line HTTP analysis, scripting |
| Burp Suite | Security testing proxy | Security analysis, penetration testing |

When choosing an external proxy, consider:
- Feature requirements (visualization, manipulation, automation)
- Platform compatibility
- Performance characteristics
- Interface preferences (GUI vs CLI)

Sources: [README.md:75-80]()

## Technical Implementation Details

When you run spy-debugger with an external proxy, the system uses an efficient child process mechanism to handle the proxy setup while maintaining the Weinre debug server separately.

The `externalChildProcess.js` file manages dynamic port allocation and communication between the main spy-debugger process and the proxy:

1. It dynamically allocates available ports for proxy, web interface, and WebSocket connections
2. It sets up communication channels between processes
3. It handles certificate management for HTTPS interception

Sources: [lib/proxy/externalChildProcess.js:16-40](), [lib/proxy/externalChildProcess.js:42-102]()

## Typical Use Cases

The external proxy integration feature is particularly useful in scenarios such as:

1. **Advanced Traffic Analysis**: When you need more sophisticated traffic analysis tools than the built-in AnyProxy provides
2. **Existing Workflow Integration**: When you already have customized proxy configurations in tools like Charles or Fiddler
3. **Specialized Testing**: When you need to simulate network conditions, inject custom responses, or perform security testing
4. **Team Collaboration**: When multiple team members need to observe and analyze the same traffic

Sources: [README.md:75-80]()

## Troubleshooting External Proxy Integration

Common issues and their solutions:

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Connection refused | External proxy not running | Ensure your external proxy is started before spy-debugger |
| No traffic visible in external proxy | Incorrect proxy URL | Double-check the URL and port in your `-e` parameter |
| Certificate errors | Certificate not installed | Install both spy-debugger and external proxy certificates on your device |
| Mobile device can't connect | Network configuration | Ensure your mobile device and computer are on the same network |

Sources: [README.md:62-64]()

## Limitations

When using external proxy integration:

- You may need to install multiple certificates (both spy-debugger's and your external proxy's)
- Some proxy-specific features might require additional configuration
- Performance may vary depending on the external proxy tool being used

Sources: [README.md:75-80]()

---

# Page: Content Editing Mode

# Content Editing Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lib/weinre/weinreDelegate.js](lib/weinre/weinreDelegate.js)
- [template/inject.js.template.html](template/inject.js.template.html)

</details>



Content Editing Mode is an advanced feature in spy-debugger that allows developers to directly modify web page content in real-time during debugging sessions. This feature enables intuitive visual editing of DOM elements directly in the mobile browser, making it easier to experiment with layout changes, text modifications, and other content adjustments without having to modify the source code and reload the page.

For information about other advanced features like external proxy integration, see [External Proxy Integration](#6.1).

## Overview of Content Editing Mode

Content Editing Mode works by injecting JavaScript code into the target web page that makes the document body editable. When enabled, developers can tap on any element in the rendered page and edit its content directly, similar to how you would edit a document in a word processor.

```mermaid
flowchart TD
    A["spy-debugger CLI"] -->|"-w true flag"| B["weinreDelegate"]
    B -->|"Sets contentEditable=true"| C["Script Injection Process"]
    C -->|"Injects JavaScript"| D["Target Web Page"]
    D -->|"Makes DOM elements editable"| E["Interactive Editing"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
```

Sources: [README.md:82-89](), [lib/weinre/weinreDelegate.js:25](), [lib/weinre/weinreDelegate.js:38]()

## Enabling Content Editing Mode

Content Editing Mode is disabled by default. To enable it, start spy-debugger with the `-w true` flag:

```
spy-debugger -w true
```

When enabled, this flag sets the `contentEditable` variable to `true` in the weinreDelegate module, which then passes this value to the script injection process.

Sources: [README.md:87-88](), [lib/weinre/weinreDelegate.js:25](), [lib/weinre/weinreDelegate.js:38](), [lib/weinre/weinreDelegate.js:82]()

## Technical Implementation

The Content Editing Mode is implemented through a series of operations that modify the target web page's DOM properties. Let's examine how this works at the code level:

```mermaid
sequenceDiagram
    participant "CLI" as Command Line Interface
    participant "WD" as weinreDelegate.js
    participant "HTML" as htmlUtil.js
    participant "TPL" as inject.js.template.html
    participant "Browser" as Mobile Browser

    "CLI"->>+"WD": Start with -w true
    "WD"->>+"WD": Set contentEditable = true
    "WD"->>+"HTML": Create script tag with contentEditable
    "HTML"->>+"TPL": Read template
    "TPL"-->>-"HTML": Return template with contentEditable
    "HTML"-->>-"WD": Return customized inject script
    "WD"->>+"Browser": Inject script into HTML response
    "Browser"->>+"Browser": Execute injected script on DOM ready
    Note over "Browser": document.body.contentEditable = true<br>document.body.style.webkitUserSelect = "auto"<br>document.body.style.webkitTouchCallout = "default"
    "Browser"-->>-"Browser": Page becomes editable
```

Sources: [lib/weinre/weinreDelegate.js:38](), [lib/weinre/weinreDelegate.js:74-85](), [template/inject.js.template.html:52-70]()

### Script Injection Process

The script injection process follows these steps:

1. When spy-debugger starts with `-w true`, the `contentEditable` flag is set to `true` in weinreDelegate.js
2. weinreDelegate reads the injection template from inject.js.template.html
3. The template is customized with the contentEditable value
4. The proxy server injects this script into all intercepted HTML responses
5. When the script executes in the browser, it adds event listeners for "DOMContentLoaded" and "load" events
6. Once the DOM is ready, the script makes the page content editable

Sources: [lib/weinre/weinreDelegate.js:74-85](), [template/inject.js.template.html:52-70]()

### Injected Code Analysis

The actual code that makes the page editable is contained in the inject.js.template.html file. Here's a breakdown of what the injected code does:

1. Sets up a callback function that:
   - Makes text selectable with `document.body.style.webkitUserSelect="auto"`
   - Enables default touch behavior with `document.body.style.webkitTouchCallout="default"`
   - Makes the body editable with `document.body.contentEditable=true`

2. Executes the callback either:
   - Immediately if the document is already loaded
   - Or when the DOM content is fully loaded

This approach ensures that the editing functionality is available as soon as the page is ready for interaction.

Sources: [template/inject.js.template.html:52-70]()

## Using Content Editing Mode

Once Content Editing Mode is enabled and you've navigated to a web page on your mobile device, you can:

1. Tap on any text element to place the cursor
2. Edit the text directly on the device
3. Modify other content elements as needed

This is particularly useful for:

- Quick design prototyping
- Testing different copy or content variations
- Fixing layout or content issues during debugging
- Creating mockups to share with team members

```mermaid
graph TD
    subgraph "Content Editing Process"
        A["Enable spy-debugger with -w true"] --> B["Navigate to target page on mobile device"]
        B --> C["Tap on element you want to edit"]
        C --> D["Make desired changes"]
        D --> E["Continue editing other elements as needed"]
    end
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
```

Sources: [README.md:24-27](), [README.md:82-89]()

## Limitations and Considerations

There are a few important limitations to be aware of when using Content Editing Mode:

1. **Incompatibility with iScroll**: Content Editing Mode does not work properly with pages that use the iScroll framework. This is because iScroll implements custom scrolling behavior that conflicts with the editing functionality.

2. **Temporary Changes**: Any changes made using Content Editing Mode are temporary and exist only in the current session. When the page is reloaded, all changes will be lost.

3. **Limited to Content**: The editing is limited to content only; you cannot add new elements or modify the page structure beyond what's possible with the contentEditable property.

4. **Browser Compatibility**: The implementation uses webkit-specific properties (`webkitUserSelect` and `webkitTouchCallout`), which may have limited support in some browsers.

Sources: [README.md:89](), [template/inject.js.template.html:54-56]()

## Integration with Other spy-debugger Features

Content Editing Mode works alongside other spy-debugger features, allowing you to:

1. Use the Weinre debugging interface simultaneously
2. Track network requests with the built-in AnyProxy
3. Use external proxy tools while editing content

This integration provides a comprehensive debugging and prototyping environment that lets you modify content while monitoring the page's behavior and network activity.

```mermaid
graph TD
    subgraph "spy-debugger Feature Integration"
        A["spy-debugger"]
        A --> B["Weinre Debugging"]
        A --> C["Content Editing Mode"]
        A --> D["AnyProxy Network Monitoring"]
        A --> E["External Proxy Support"]
        
        C -.-> B
        C -.-> D
        C -.-> E
    end
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
```

Sources: [README.md:13-19](), [lib/weinre/weinreDelegate.js:85-134]()

## Under the Hood: Technical Implementation Details

The Content Editing Mode implementation involves several components working together:

1. **Command Line Interface**: Parses the `-w` flag and passes it to the weinreDelegate module
2. **weinreDelegate.js**: Sets the contentEditable flag and incorporates it into the script injection process
3. **inject.js.template.html**: Contains the template code that gets injected with the contentEditable value
4. **Proxy Interception**: Injects the modified script into all HTML responses
5. **Browser Execution**: Executes the injected code when the page loads

The key technical aspect is the script injection mechanism, which is a core feature of spy-debugger. The Content Editing Mode leverages this existing infrastructure to add editing capabilities to any intercepted web page.

```mermaid
graph TD
    subgraph "spy-debugger Components for Content Editing"
        A["CLI Command (-w true)"]
        B["weinreDelegate.js"]
        C["htmlUtil.js"]
        D["inject.js.template.html"]
        E["spyProxy.js"]
        F["Browser Rendering"]
        
        A --> B
        B --> C
        C --> D
        B --> E
        E --> F
        
        F1["document.body.<br>contentEditable = true"]
        F --> F1
    end
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
    style F1 stroke-width:2px
```

Sources: [lib/weinre/weinreDelegate.js:25-45](), [lib/weinre/weinreDelegate.js:74-85](), [template/inject.js.template.html:52-70]()

## Practical Use Cases

Content Editing Mode provides significant value in several practical scenarios:

| Use Case | Description |
|----------|-------------|
| Layout Debugging | Quickly adjust text content to see how it affects layouts and find overflow issues |
| Content Prototyping | Test different copy variations directly in the browser without code changes |
| Client Demonstrations | Make real-time adjustments during client presentations to demonstrate options |
| QA Testing | Allow QA testers to document issues by modifying the page to show expected behavior |
| Accessibility Testing | Modify content to test how different text lengths or formats affect accessibility |

Sources: [README.md:24-27](), [README.md:82-89]()

## Summary

Content Editing Mode is a powerful feature in spy-debugger that enables direct, visual editing of web page content during debugging sessions. By injecting a small script that sets `document.body.contentEditable=true` along with supporting properties, it allows developers to modify text and content on-the-fly without changing the source code or reloading the page.

While it has some limitations, such as incompatibility with the iScroll framework and the temporary nature of the changes, it provides significant value for debugging, prototyping, and demonstrating web content variations.

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lib/config/config.js](lib/config/config.js)
- [package.json](package.json)
- [src/config/config.js](src/config/config.js)

</details>



This page provides a comprehensive reference for the configuration options available in spy-debugger. These options allow you to customize how the proxy server behaves, which debugging features are enabled, and how the system interacts with mobile devices. For information about installation and general setup, see [Installation & Setup](#2).

## Command-Line Options

spy-debugger is primarily configured through command-line parameters when starting the tool. The following table outlines all available command-line options:

| Option | Description | Default | Example |
|--------|-------------|---------|---------|
| `-p, --port` | Specifies the port for the proxy server | 9888 | `spy-debugger -p 8888` |
| `-e, --externalProxy` | Sets an external proxy to forward requests | None | `spy-debugger -e http://127.0.0.1:8888` |
| `-w, --contentEditable` | Enables direct editing of page content | false | `spy-debugger -w true` |
| `-i, --monitorIframe` | Allows weinre to monitor iframe-loaded pages | false | `spy-debugger -i true` |
| `-b, --onlyBrowser` | Only intercepts browser-initiated HTTPS requests | false | `spy-debugger -b true` |
| `-c, --cache` | Allows HTTP caching | false | `spy-debugger -c true` |

Sources: [README.md:68-111]()

## Configuration Flow

The following diagram illustrates how configuration options flow through the spy-debugger system:

```mermaid
flowchart TD
    CLI["Command Line Interface"]
    WD["weinreDelegate"]
    SP["spyProxy"]
    WS["Weinre Server"]
    UI["Debug UI"]
    
    CLI -->|"port (-p)"|WD
    CLI -->|"externalProxy (-e)"|SP
    CLI -->|"contentEditable (-w)"|SP
    CLI -->|"monitorIframe (-i)"|SP
    CLI -->|"onlyBrowser (-b)"|SP
    CLI -->|"cache (-c)"|SP
    
    WD -->|"configures"|SP
    WD -->|"starts"|WS
    SP -->|"intercepts & modifies"|Traffic["HTTP/HTTPS Traffic"]
    WS -->|"provides debugging UI"|UI
```

Sources: [README.md:59-111]()

## Domain Configuration

spy-debugger uses several domain configurations internally for handling proxy and weinre server functionality:

| Domain | Purpose | Configuration File |
|--------|---------|-------------------|
| `spyweinrefortest.com` | Domain for weinre debugger | config.js |
| `spydebugger.com` | Main domain for spy-debugger | config.js |
| `s.xxx` | Short domain for certificate installation | config.js |

These domains are configured in the config.js file and are used for internal routing and certificate generation.

Sources: [src/config/config.js:1-8](), [lib/config/config.js:1-9]()

## Port Configuration

The port configuration is a critical aspect of spy-debugger setup as it determines:

1. The port the proxy server listens on (default: 9888)
2. The port used for the Weinre debugging server

During initialization, spy-debugger checks if the specified ports are available before starting the servers.

```mermaid
flowchart LR
    User["User"]
    Proxy["Proxy Server\n(Default: 9888)"]
    Weinre["Weinre Server\n(Dynamically Assigned)"]
    Mobile["Mobile Device"]
    
    User -->|"Configures with -p option"|Proxy
    Mobile -->|"Sets HTTP proxy to PC IP:port"|Proxy
    Proxy -->|"Injects weinre script\nwith correct port"|Mobile
    Mobile -->|"Connects to"|Weinre
    User -->|"Connects to debug UI"|Weinre
```

Sources: [README.md:68-73]()

## External Proxy Integration

spy-debugger can be configured to work with external proxy tools like Charles or Fiddler. When an external proxy is specified using the `-e` option, spy-debugger will:

1. Intercept HTTP/HTTPS requests from the mobile device
2. Inject the weinre debugging script
3. Forward the modified request to the specified external proxy

This allows you to combine spy-debugger's debugging capabilities with the advanced analysis features of other proxy tools.

```mermaid
flowchart LR
    Mobile["Mobile Device"]
    SpyProxy["spy-debugger Proxy"]
    ExternalProxy["External Proxy\n(Charles/Fiddler)"]
    Target["Target Website"]
    
    Mobile -->|"HTTP/HTTPS Request"|SpyProxy
    SpyProxy -->|"1. Inject weinre script"|SpyProxy
    SpyProxy -->|"2. Forward request"|ExternalProxy
    ExternalProxy -->|"Process & Forward"|Target
    Target -->|"Response"|ExternalProxy
    ExternalProxy -->|"Return"|SpyProxy
    SpyProxy -->|"Return Modified Response"|Mobile
```

Sources: [README.md:75-80]()

## Content Editing Mode

When enabled with the `-w true` option, content editing mode injects JavaScript into intercepted web pages to make them directly editable in the browser. This is implemented by injecting `document.body.contentEditable=true` into the page's HTML.

This feature allows developers to:
- Directly edit text content on the page
- Modify HTML elements in-place
- Test UI changes without modifying source code

Note that this feature has limitations with pages that use complex JavaScript frameworks, particularly those using iScroll.

Sources: [README.md:82-89]()

## iframe Monitoring

By default, spy-debugger does not monitor content loaded in iframes. When enabled with the `-i true` option, weinre will also monitor and provide debugging capabilities for content loaded within iframes on the page.

This is particularly useful when debugging complex web applications that utilize iframes for content separation or third-party integrations.

Sources: [README.md:91-96]()

## Browser-Only HTTPS Interception

spy-debugger can be configured to only intercept HTTPS requests that originate from the browser, ignoring those from native app components. This is controlled with the `-b` option.

**Important limitation**: As noted in the documentation, due to changes in iOS 15's proxy protocol, this feature no longer works reliably on iOS 15+ devices, as the system can no longer accurately detect whether requests are browser-initiated.

This option is particularly important when working with apps that implement SSL pinning, as intercepting their HTTPS traffic could cause them to fail.

Sources: [README.md:98-104]()

## HTTP Caching

By default, spy-debugger disables HTTP caching to ensure that the most current version of resources is always loaded. This behavior can be modified with the `-c true` option to allow standard HTTP caching mechanisms to function.

Enabling caching can improve performance when repeatedly loading the same resources, but may cause outdated content to be displayed if resources have changed.

Sources: [README.md:106-111]()

## Configuration Examples

### Basic Debugging Setup

The simplest configuration uses default settings:

```
spy-debugger
```

This will:
- Start the proxy on port 9888
- Disable content editing
- Disable iframe monitoring
- Intercept all HTTPS traffic (not just browser traffic)
- Disable HTTP caching

### Advanced Development Setup

For a more feature-rich debugging experience:

```
spy-debugger -p 8000 -w true -i true -c true
```

This configuration:
- Runs the proxy on port 8000
- Enables content editing for direct manipulation
- Monitors iframes for complete debugging coverage
- Enables HTTP caching for better performance

### Integration with External Tools

To use spy-debugger with Charles proxy:

```
spy-debugger -e http://127.0.0.1:8888
```

This setup:
- Continues to provide weinre debugging capabilities
- Forwards all traffic to Charles running on port 8888
- Allows traffic analysis using Charles' specialized tools

Sources: [README.md:68-111]()

## Configuration During System Initialization

The following flowchart details how configuration options are processed during system initialization:

```mermaid
flowchart TD
    Start["Start spy-debugger"] --> ParseArgs["Parse Command Arguments"]
    ParseArgs --> ConfigureProxy["Configure Proxy Settings"]
    ConfigureProxy --> SetupWeinre["Setup Weinre Server"]
    
    ConfigureProxy -->|"External Proxy (-e)"|UseExternal["Configure External Proxy"]
    ConfigureProxy -->|"Port (-p)"|SetPort["Set Proxy Port"]
    ConfigureProxy -->|"Browser Only (-b)"|SetFilter["Configure HTTPS Filtering"]
    ConfigureProxy -->|"Cache (-c)"|SetCaching["Configure HTTP Caching"]
    
    SetupWeinre -->|"Monitor iframe (-i)"|ConfigIframe["Configure iframe Monitoring"]
    
    ConfigureProxy -->|"Content Editable (-w)"|EnableEditing["Prepare Content Editing Scripts"]
    
    UseExternal --> StartSystem["Start System"]
    SetPort --> StartSystem
    SetFilter --> StartSystem
    SetCaching --> StartSystem
    ConfigIframe --> StartSystem
    EnableEditing --> StartSystem
```

Sources: [README.md:68-111]()

---

# Page: Development & Contributing

# Development & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [LICENSE](LICENSE)
- [package.json](package.json)
- [test/index.js](test/index.js)
- [yarn.lock](yarn.lock)

</details>



This page provides comprehensive information for developers who want to contribute to or extend the spy-debugger project. It covers the development environment setup, build process, testing approach, and contribution guidelines to help you get started as a contributor.

For information about using spy-debugger in your own projects, see [Installation & Setup](#2) and [Command Line Interface](#4).

## Prerequisites

Before you begin contributing to spy-debugger, ensure you have the following installed:

- Node.js (version 6 or higher)
- npm or yarn
- Git

Sources: [package.json:59-61](), [.travis.yml:4-7]()

## Project Structure

The spy-debugger repository is organized with the following structure:

```mermaid
graph TD
    subgraph "Main Directories"
        src["src/"]
        lib["lib/"]
        template["template/"]
        test["test/"]
        buildin_modules["buildin_modules/"]
    end
    
    subgraph "Development Files"
        packageJson["package.json"]
        travisYml[".travis.yml"]
        gitignore[".gitignore"]
        license["LICENSE"]
    end
    
    src -- "babel transpilation" --> lib
    lib -- "exports" --> npm["npm package"]
    template -- "included in" --> npm
    buildin_modules -- "included in" --> npm
    
    packageJson -- "defines" --> scripts["Build Scripts"]
    packageJson -- "defines" --> dependencies["Dependencies"]
    travisYml -- "defines" --> ci["CI Configuration"]
```

Key directories:
- `src/`: Source code written in ES6+
- `lib/`: Transpiled JavaScript (generated from src)
- `template/`: HTML templates for injection
- `buildin_modules/`: Built-in modules used by spy-debugger
- `test/`: Test files

Sources: [package.json:54-58](), [.gitignore:1-31]()

## Development Workflow

The following diagram illustrates the typical development workflow when contributing to spy-debugger:

```mermaid
flowchart TD
    subgraph "Local Development"
        fork["Fork Repository"]
        clone["Clone Locally"]
        branch["Create Feature Branch"]
        install["Install Dependencies"]
        develop["Make Changes"]
        build["Build (babel src to lib)"]
        test["Run Tests"]
    end
    
    subgraph "Contribution Process"
        push["Push to Fork"]
        pr["Create Pull Request"]
        review["Code Review"]
        merge["Merge to Main"]
    end
    
    fork --> clone
    clone --> branch
    branch --> install
    install --> develop
    develop --> build
    build --> test
    test -- "Pass" --> push
    test -- "Fail" --> develop
    push --> pr
    pr --> review
    review -- "Approved" --> merge
    review -- "Changes Requested" --> develop
```

Sources: [package.json:6-10](), [.travis.yml:1-8]()

## Setting Up Development Environment

1. Fork the repository on GitHub
2. Clone your fork locally:
   ```bash
   git clone https://github.com/your-username/spy-debugger.git
   cd spy-debugger
   ```
3. Install dependencies:
   ```bash
   npm install
   ```
   or with yarn:
   ```bash
   yarn install
   ```

Sources: [package.json:31-47](), [package.json:49-53]()

## Build Process

Spy-debugger uses Babel to transpile ES6+ code from the `src` directory into ES5-compatible code in the `lib` directory. This ensures compatibility with older Node.js versions.

```mermaid
flowchart LR
    subgraph "Build Process"
        src["Source Code (src/)"]
        babel["Babel Transpiler"]
        lib["Compiled Code (lib/)"]
        npm["npm Package"]
    end
    
    src -- "npm run build" --> babel
    babel -- "transforms ES6+ to ES5" --> lib
    lib -- "npm run prepublish" --> npm
    
    subgraph "Babel Configuration"
        preset["babel-preset-es2015"]
        plugin["babel-plugin-transform-async-to-generator"]
    end
    
    preset -- "configures" --> babel
    plugin -- "configures" --> babel
```

### Build Commands

The following build commands are available:

| Command | Description |
|---------|-------------|
| `npm run build` | Transpiles the source code from `src` to `lib` with watch mode enabled |
| `npm run prepublish` | Transpiles the source code without watch mode (used before publishing) |
| `npm run dev` | Runs the development server for testing |

Sources: [package.json:6-10](), [package.json:31-47](), [package.json:49-53]()

### Development Build

To start development with automatic transpilation on file changes:

```bash
npm run build
```

This command watches for changes in the `src` directory and automatically transpiles modified files to the `lib` directory.

Sources: [package.json:8]()

### Production Build

Before publishing a new version, the following command is run automatically:

```bash
npm run prepublish
```

This command transpiles all source files without watch mode.

Sources: [package.json:10]()

## Testing

Spy-debugger uses Mocha for testing. The tests verify that the built library can be executed correctly.

```mermaid
flowchart LR
    subgraph "Testing Process"
        test["Test Files"]
        mocha["Mocha Test Runner"]
        lib["Compiled Library"]
        result["Test Results"]
    end
    
    test -- "npm test" --> mocha
    lib -- "loaded by" --> mocha
    mocha -- "reports" --> result
```

### Running Tests

To run the tests:

```bash
npm test
```

This executes the test suite in the `test` directory using Mocha with the "landing" reporter.

Sources: [package.json:7](), [test/index.js:1-6]()

### Current Test Coverage

The current test suite is minimal, consisting of a basic check that verifies if the compiled library can be executed without errors. There's room for expanding the test suite with more comprehensive unit and integration tests.

Sources: [test/index.js:1-6]()

## Continuous Integration

Spy-debugger uses Travis CI for continuous integration. The CI process runs on Node.js versions 6, 8, and 10 to ensure compatibility.

```mermaid
flowchart TD
    subgraph "CI Pipeline"
        push["Push to GitHub"]
        install["Install Dependencies"]
        build["Build Project"]
        test["Run Tests"]
        result["Build Status"]
    end
    
    push --> install
    install --> build
    build --> test
    test -- "Success" --> result
    test -- "Failure" --> result
    
    subgraph "Node Versions"
        node6["Node.js 6"]
        node8["Node.js 8"]
        node10["Node.js 10"]
    end
    
    node6 -- "runs on" --> test
    node8 -- "runs on" --> test
    node10 -- "runs on" --> test
```

Sources: [.travis.yml:1-8]()

## Code Architecture for Contributors

Understanding the code architecture is essential for contributors. Here's how the key components interact:

```mermaid
graph TD
    subgraph "Core Components"
        cli["Command Line Interface"]
        weinreDelegate["weinreDelegate.js"]
        spyProxy["spyProxy.js"]
    end
    
    subgraph "External Tools"
        weinre["Weinre Server"]
        mitmproxy["node-mitmproxy"]
        anyproxy["AnyProxy"]
    end
    
    subgraph "Utilities"
        htmlUtil["htmlUtil.js"]
        config["config.js"]
    end
    
    cli -- "initializes" --> weinreDelegate
    weinreDelegate -- "starts" --> weinre
    weinreDelegate -- "configures" --> spyProxy
    spyProxy -- "uses" --> mitmproxy
    spyProxy -- "may use" --> anyproxy
    spyProxy -- "uses" --> htmlUtil
    htmlUtil -- "injects scripts" --> webpage["Web Pages"]
    config -- "configures" --> spyProxy
```

When contributing to spy-debugger, focus on the component you want to improve:

1. **CLI enhancements**: Look at the command-line interface code
2. **Proxy improvements**: Examine the spyProxy component
3. **Script injection**: Check the htmlUtil component
4. **Weinre integration**: Explore the weinreDelegate component

Sources: [package.json:12-14](), [package.json:31-47]()

## Contribution Guidelines

### Pull Request Process

1. Fork the repository and create your branch from `master`
2. Install dependencies and make your changes
3. Ensure your code builds and passes tests (`npm test`)
4. Submit a pull request with a clear description of the changes
5. Wait for code review and address any feedback

### Coding Style

Spy-debugger follows JavaScript ES6+ style with Babel transpilation. Keep these guidelines in mind:

- Use ES6 features where appropriate
- Document new functions and components
- Keep code modular and maintainable
- Follow existing patterns in the codebase

### Issue Reporting

When reporting issues, provide:

1. Description of the issue
2. Steps to reproduce
3. Expected behavior
4. Actual behavior
5. Environment details (OS, Node.js version, etc.)

## License

Spy-debugger is licensed under the MIT License, allowing for free use, modification, and distribution. When contributing, you agree to make your contributions available under the same license.

Sources: [LICENSE:1-21]()

## Releasing New Versions

When releasing a new version:

1. Update the version number in `package.json`
2. Run tests to ensure everything works
3. Document changes in the changelog
4. Tag the release in Git
5. Publish to npm using `npm publish`

Sources: [package.json:2-3]()

The `prepublish` script will automatically run before publishing to ensure the library is properly built.

Sources: [package.json:10]()

## Conclusion

Contributing to spy-debugger is a straightforward process. Start by understanding the codebase structure, setting up your development environment, and making changes. Then run tests and submit a pull request for review.

For any questions or support, open an issue on the GitHub repository.

---

# Page: Build Process

# Build Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.babelrc](.babelrc)
- [.travis.yml](.travis.yml)
- [package.json](package.json)
- [test/index.js](test/index.js)
- [yarn.lock](yarn.lock)

</details>



This page documents the build process for the spy-debugger project, covering how source code is transformed into distributable packages. For information about contributing to the project, see [Development & Contributing](#8).

## Overview

Spy-debugger uses Babel to transpile modern JavaScript (ES2015+) into backward-compatible code that runs on Node.js environments. The build system converts source files from the `src` directory into runnable JavaScript in the `lib` directory.

Sources: [package.json:5-10](), [.babelrc]()

## Build Configuration

### Babel Setup

The project uses Babel for transpilation with the following configuration:

```json
{
  "presets": ["es2015"],
  "plugins": ["transform-async-to-generator"]
}
```

This configuration enables:
- ES2015 syntax (arrow functions, classes, modules, etc.)
- Async/await syntax via the transform-async-to-generator plugin

Sources: [.babelrc](), [package.json:33-34]()

### Runtime Requirements

The project specifies Node.js version requirements in package.json:

```json
"engines": {
  "node": ">= 6"
}
```

Sources: [package.json:59-61]()

## Build Scripts

The following npm scripts are defined for building and testing:

| Script | Command | Purpose |
|--------|---------|---------|
| `build` | `babel -w src -d lib` | Transpiles source with watch mode enabled |
| `prepublish` | `babel src -d lib` | Automatically runs before publishing to ensure latest code is built |
| `test` | `mocha -R landing test/index --exit` | Runs test suite to verify the build |
| `dev` | `node-debug dev/testSpyProxy.js` | Development testing utility |

Sources: [package.json:6-10]()

## Build Artifacts

### Output Files

The build process generates these artifacts:

1. Transpiled JavaScript files in the `lib/` directory
2. The main entry point at `lib/index.js`

### Package Contents

The npm package includes only these directories as specified in package.json:

```json
"files": [
  "lib",
  "template",
  "buildin_modules"
]
```

Sources: [package.json:54-58](), [package.json:12-14]()

## Build Process Flow

This diagram illustrates the overall build process from source code to distribution:

```mermaid
flowchart TD
    subgraph "Source"
        SRC["src/"]
    end
    
    subgraph "Build Tools"
        BABEL["babel-cli"]
        BABELRC[".babelrc"]
        PRESETS["babel-preset-es2015"]
        PLUGINS["babel-plugin-transform-async-to-generator"]
    end
    
    subgraph "Distribution"
        LIB["lib/"]
        NPM["npm package"]
        BIN["bin: spy-debugger"]
    end
    
    SRC -->|"transpiles"| BABEL
    BABEL -->|"outputs to"| LIB
    BABELRC -->|"configures"| BABEL
    PRESETS -->|"used by"| BABELRC
    PLUGINS -->|"used by"| BABELRC
    LIB -->|"included in"| NPM
    LIB -->|"provides"| BIN
```

Sources: [package.json:6-10](), [package.json:12-14](), [.babelrc]()

## Development Build Workflow

This sequence diagram shows the typical workflow for development and publishing:

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant SRC as "src/"
    participant BABEL as "babel"
    participant LIB as "lib/"
    participant TEST as "mocha tests"
    participant NPM as "npm registry"
    
    DEV->>SRC: Edit source code
    DEV->>BABEL: Run "npm run build"
    BABEL->>LIB: Transpile with watch mode
    Note over BABEL,LIB: Automatically rebuilds on file changes
    DEV->>TEST: Run "npm test"
    TEST->>LIB: Verify transpiled code
    DEV->>NPM: Run "npm publish"
    NPM->>BABEL: Execute prepublish script
    BABEL->>LIB: Ensure latest build
    LIB->>NPM: Packaged and published
```

Sources: [package.json:6-10](), [test/index.js:1-6]()

## Continuous Integration

The project uses Travis CI for automated testing on multiple Node.js versions:

```yaml
language: node_js
node_js:
  - "6"
  - "8"
  - "10"
```

The CI process automatically installs build dependencies before running tests:

```yaml
before_install:
- npm install babel-cli babel-preset-es2015 mocha
```

Sources: [.travis.yml:1-7]()

## Direct Usage of Build Output

The spy-debugger CLI tool is made available through the bin field in package.json, which points to the transpiled output:

```json
"bin": {
  "spy-debugger": "lib/index.js"
}
```

This enables users to run spy-debugger directly from the command line after installation.

Sources: [package.json:12-14]()

## Development Guidelines

When developing new features:

1. Always add source code to the `src/` directory, never directly to `lib/`
2. Run `npm run build` during development to see changes reflected in real-time
3. Add tests to verify your changes work correctly
4. Run tests with `npm test` before submitting changes
5. Make sure Travis CI builds pass before merging code

Sources: [package.json:6-10](), [test/index.js:1-6]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [package.json](package.json)
- [test/index.js](test/index.js)
- [yarn.lock](yarn.lock)

</details>



This document outlines the testing approach used in the spy-debugger project, including how to run tests, the current testing architecture, and best practices for extending test coverage. The testing approach in spy-debugger is relatively minimal but focused on ensuring basic functionality.

## Overview

The spy-debugger project uses Mocha as its testing framework and integrates with Travis CI for continuous integration. The current test coverage is limited to basic verification that the application can execute without errors.

Sources: [package.json:7-7](), [.travis.yml:1-8](), [test/index.js:1-6]()

## Test Infrastructure

### Testing Framework

Spy-debugger uses the following testing technologies:

| Technology | Purpose |
|------------|---------|
| Mocha      | JavaScript test framework running on Node.js |
| Travis CI  | Continuous integration service that runs tests automatically |

The test configuration is specified in the `package.json` file, with Mocha configured to use the 'landing' reporter for improved readability of test results.

Sources: [package.json:7-7]()

## Test Execution Flow

Below is a diagram showing the test execution flow in spy-debugger:

```mermaid
flowchart TD
    Dev["Developer"] -->|"npm test"| Run["Run Mocha Tests"]
    Run --> Execution["Execute test/index.js"]
    Execution --> Verify["Verify lib/index.js can run"]
    Verify --> Results["Report Test Results"]
    
    CI["Travis CI"] -->|"Automated on push"| Run
    
    subgraph "Test Environment"
    Run
    Execution
    Verify
    Results
    end
```

Sources: [package.json:7-7](), [test/index.js:1-6](), [.travis.yml:3-7]()

## Current Test Coverage

Currently, spy-debugger has minimal test coverage consisting of a single test that verifies the main application entry point can be executed without throwing errors. The test simply attempts to run the application via `node ./lib/index.js` and passes if no exceptions are thrown.

```mermaid
graph TD
    subgraph "Test Files"
        TestIndex["test/index.js"]
    end
    
    subgraph "Source Files"
        MainIndex["lib/index.js"]
        SpyProxy["spyProxy.js"]
        WeinreDelegate["weinreDelegate.js"]
        HtmlUtil["htmlUtil.js"]
    end
    
    TestIndex -->|"tests existence"| MainIndex
    MainIndex -->|"uses"| SpyProxy
    MainIndex -->|"uses"| WeinreDelegate
    SpyProxy -->|"uses"| HtmlUtil
    
    classDef tested fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef untested fill:#f9f9f9,stroke:#333,stroke-width:1px,stroke-dasharray: 5 5;
    
    class MainIndex tested;
    class SpyProxy,WeinreDelegate,HtmlUtil untested;
```

Sources: [test/index.js:1-6]()

## Running Tests

To run the tests for spy-debugger, follow these steps:

1. Clone the repository
2. Install dependencies with `npm install` or `yarn install`
3. Run tests with `npm test` or `yarn test`

The command executes Mocha with the landing reporter, running the tests in the `test/index.js` file.

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant NPM as "npm/yarn"
    participant Mocha as "Mocha Test Runner"
    participant Tests as "test/index.js"
    participant App as "lib/index.js"
    
    Dev->>NPM: npm test
    NPM->>Mocha: mocha -R landing test/index --exit
    Mocha->>Tests: Load and execute tests
    Tests->>App: child_process.exec('node ./lib/index.js')
    App-->>Tests: Exit code (success/failure)
    Tests-->>Mocha: Test results
    Mocha-->>NPM: Test summary
    NPM-->>Dev: Test execution output
```

Sources: [package.json:7-7](), [test/index.js:3-5]()

## Continuous Integration

Spy-debugger uses Travis CI for continuous integration. The configuration is defined in the `.travis.yml` file and includes testing on multiple Node.js versions (6, 8, and 10).

```mermaid
flowchart TD
    Push["Push to GitHub"] --> Travis["Travis CI"]
    Travis --> Setup["Setup Environment"]
    Setup --> Install["Install Dependencies"]
    Install --> Test["Run Tests"]
    Test --> Success{Tests Pass?}
    Success -->|"Yes"| ReportSuccess["Report Success"]
    Success -->|"No"| ReportFailure["Report Failure"]
    
    subgraph "Travis CI Pipeline"
    Setup
    Install
    Test
    Success
    ReportSuccess
    ReportFailure
    end
```

The Travis CI configuration ensures that the project works across multiple Node.js environments, helping to catch compatibility issues early.

Sources: [.travis.yml:1-8]()

## Test Architecture

The test architecture in spy-debugger is straightforward:

```mermaid
graph TD
    subgraph "Test Structure"
        TestSuite["Main Test Suite"]
        TestCase["Basic Functionality Test"]
    end
    
    subgraph "Node Modules"
        ChildProcess["child_process module"]
    end
    
    subgraph "Application"
        MainModule["lib/index.js"]
    end
    
    TestSuite -->|"contains"| TestCase
    TestCase -->|"uses"| ChildProcess
    ChildProcess -->|"executes"| MainModule
```

The test structure uses Node.js's `child_process` module to execute the main application, verifying that it runs without errors.

Sources: [test/index.js:1-6]()

## Extending the Test Suite

To improve test coverage for spy-debugger, consider adding tests for:

1. **Component-level Testing**: Tests for individual modules like `spyProxy.js`, `weinreDelegate.js`, etc.
2. **Integration Testing**: Tests for how multiple components work together
3. **Feature Testing**: Tests for specific features like HTTPS interception or script injection

When adding new tests, follow these guidelines:

- Place new test files in the `test` directory
- Use descriptive test suite and test case names
- Verify both success and failure cases
- Mock external dependencies when appropriate

## Conclusion

The testing approach in spy-debugger is currently minimal, focusing on basic execution verification. There's significant opportunity to expand test coverage to ensure more robust functionality. For information about the build process, refer to the [Build Process](#8.1) page.