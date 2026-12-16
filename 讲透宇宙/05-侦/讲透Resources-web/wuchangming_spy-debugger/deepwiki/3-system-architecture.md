<!-- source: DeepWiki mcp.deepwiki.com · repo wuchangming/spy-debugger · page 3 System Architecture · fetched 2026-11-16 -->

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

