<!-- source: DeepWiki mcp.deepwiki.com · repo wuchangming/spy-debugger · page 6 Advanced Features · fetched 2026-11-16 -->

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

