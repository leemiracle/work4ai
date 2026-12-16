<!-- source: DeepWiki mcp.deepwiki.com · repo wuchangming/spy-debugger · page 1 Overview · fetched 2026-11-16 -->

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

