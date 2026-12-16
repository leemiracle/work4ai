<!-- source: DeepWiki mcp.deepwiki.com · repo wuchangming/spy-debugger · page 7 Configuration · fetched 2026-11-16 -->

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

