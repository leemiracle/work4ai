<!-- source: DeepWiki mcp.deepwiki.com · repo wuchangming/spy-debugger · page 5 User Interface · fetched 2026-11-16 -->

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

