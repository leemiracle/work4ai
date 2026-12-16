<!-- source: DeepWiki mcp.deepwiki.com · repo snare/voltron · page 8 Web Interface · fetched 2026-11-16 -->

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/angularview/angularview.py](examples/angularview/angularview.py)
- [examples/angularview/static/js/services.js](examples/angularview/static/js/services.js)

</details>



## Purpose and Overview

The Web Interface component of Voltron provides a browser-based alternative to terminal views for interacting with debuggers. This module allows developers to visualize debugging information through web technologies like HTML, CSS, and JavaScript, offering richer visualization possibilities compared to terminal-based views. 

For information about terminal-based views, see [Views](#6).

Sources: [examples/angularview/angularview.py:12-13]()

## Architecture

The Web Interface functionality is implemented through Voltron's plugin system as a specialized plugin type called WebPlugin. These plugins expose web applications that can be accessed through a browser, providing an HTTP-based interface to the debugging data provided by Voltron.

```mermaid
graph TD
    subgraph "Voltron Core"
        Server["Server"]
        PluginMgr["PluginManager"]
    end
    
    subgraph "Plugin System"
        WebPlugins["WebPlugins"]
        APIPlugins["APIPlugins"]
    end
    
    subgraph "Web Interface Layer"
        Flask["Flask Server"]
        AngularView["AngularView Plugin"]
        OtherWebApps["Other Web Applications"]
    end
    
    subgraph "Client Side"
        Browser["Web Browser"]
        AngularJS["AngularJS Frontend"]
    end
    
    PluginMgr --> WebPlugins
    PluginMgr --> APIPlugins
    WebPlugins --> Flask
    Flask --> AngularView
    Flask --> OtherWebApps
    AngularView --> AngularJS
    AngularJS --> Browser
    Browser --> |"HTTP Requests"| Flask
    Flask --> |"API Requests"| Server
    Server --> |"API Responses"| Flask
    APIPlugins --> Server
```

Diagram: Web Interface Architecture

Sources: [examples/angularview/angularview.py:12-13](), [examples/angularview/static/js/services.js:1-4]()

## WebPlugin System

WebPlugins in Voltron are specialized plugins that extend the base WebPlugin class. Each web plugin typically provides a complete web application that can be accessed through a specific URL endpoint.

### WebPlugin Base Class

The WebPlugin class serves as the base for all web interface plugins. It has the following key attributes:

- `name`: A unique identifier for the web plugin
- `app`: A Flask application instance or Blueprint that defines the web interface routes

When Voltron initializes, it registers all WebPlugins with the plugin manager, making them available through the web server.

```mermaid
classDiagram
    class VoltronPlugin {
        +initialise()
    }
    
    class WebPlugin {
        +name: string
        +app: Flask_Application
    }
    
    class AngularViewPlugin {
        +name: "angularview"
    }
    
    VoltronPlugin <|-- WebPlugin
    WebPlugin <|-- AngularViewPlugin
```

Diagram: WebPlugin Class Hierarchy

Sources: [examples/angularview/angularview.py:12-13]()

## API Integration

The web interface communicates with Voltron's API through HTTP requests. Typically, this involves:

1. The frontend JavaScript code sending HTTP POST requests to the `/api/request` endpoint
2. The request payload containing the request type and associated data
3. The server processing the request and returning the response data
4. The frontend rendering the received data

### API Communication Flow

```mermaid
sequenceDiagram
    participant Browser as "Web Browser"
    participant AngularJS as "AngularJS Frontend"
    participant Flask as "Flask Server"
    participant VoltronAPI as "Voltron API"
    participant Debugger as "Debugger (via adaptor)"
    
    Browser->>AngularJS: User Action
    AngularJS->>Flask: HTTP POST /api/request
    Note over AngularJS,Flask: JSON payload with request type
    Flask->>VoltronAPI: API Request
    VoltronAPI->>Debugger: Debugger-specific API calls
    Debugger->>VoltronAPI: Results
    VoltronAPI->>Flask: API Response
    Flask->>AngularJS: HTTP Response
    AngularJS->>Browser: Update UI
```

Diagram: Web Interface API Communication Flow

Sources: [examples/angularview/static/js/services.js:10-15]()

## Available API Services

The web interface can access various Voltron API endpoints through the client-side services. The following API services are typically available:

| API Service | Description | Parameters |
|-------------|-------------|------------|
| disassemble | Get disassembled code | address, count |
| command | Execute a debugger command | command |
| targets | Get available targets | - |
| memory | Get memory dump | address, length |
| registers | Get register values | - |
| stack | Get stack memory | length |
| state | Get debugger state | - |
| version | Get Voltron version | - |

Sources: [examples/angularview/static/js/services.js:27-57]()

## AngularView Example

Voltron includes an example web interface called AngularView, which is built using AngularJS. This example demonstrates how to create a web interface for Voltron.

### AngularView Architecture

The AngularView plugin consists of:

1. A Python-side plugin definition that registers the web application
2. Angular services that communicate with Voltron's API
3. Angular controllers and views that render the debugging information

#### API Service Implementation

The AngularView example implements a JavaScript service (`voltronAPIservice`) that handles communication with Voltron's API endpoints. This service provides methods for accessing all available API functionality.

```mermaid
graph TD
    subgraph "AngularJS Frontend"
        AngularApp["VoltronApp"]
        APIService["voltronAPIservice"]
        Controllers["Controllers"]
        Views["Views"]
    end
    
    subgraph "Backend"
        Flask["Flask Server"]
        WebPlugin["AngularViewPlugin"]
        FormatPlugin["FormatDisassemblyPlugin"]
        VoltronAPI["Voltron API"]
    end
    
    AngularApp --> APIService
    APIService --> |"HTTP Requests"| Flask
    Controllers --> APIService
    Controllers --> Views
    Flask --> WebPlugin
    Flask --> FormatPlugin
    WebPlugin --> VoltronAPI
    FormatPlugin --> VoltronAPI
```

Diagram: AngularView Component Architecture

Sources: [examples/angularview/static/js/services.js:1-60](), [examples/angularview/angularview.py:12-38]()

### Custom API Extensions

The AngularView example also demonstrates how to extend the Voltron API with custom functionality. For instance, it adds a `format_disasm` API that provides syntax-highlighted HTML for disassembly listings:

- `FormatDisassemblyRequest`: Processes requests to format disassembly output
- `FormatDisassemblyResponse`: Contains formatted disassembly HTML
- `FormatDisassemblyPlugin`: Registers the formatter with Voltron's API system

Sources: [examples/angularview/angularview.py:16-38]()

## Creating Custom Web Interfaces

To create a custom web interface for Voltron, you need to:

1. Create a class that inherits from `WebPlugin`
2. Set a unique `name` attribute for your plugin
3. Create a Flask application or Blueprint for your web interface
4. Implement the client-side code (HTML, CSS, JavaScript) to communicate with Voltron's API

### Basic Web Plugin Structure

```
my_web_plugin/
├── __init__.py          # Plugin initialization
├── my_web_plugin.py     # WebPlugin definition
├── static/              # Static assets
│   ├── css/             # Stylesheets
│   ├── js/              # JavaScript files
│   └── images/          # Image assets
└── templates/           # HTML templates
```

## Integration with Voltron's API

The web interface primarily interacts with Voltron through its API system. The JavaScript code sends API requests to the Voltron server, which processes them and returns the results. This is facilitated through a standard HTTP request/response pattern, typically using JSON for data exchange.

### API Request Format

API requests from the web interface follow this structure:

```javascript
{
    type: "request",
    request: "requestType",
    data: {
        // Request-specific parameters
    }
}
```

For example, a request to get memory contents would include the address and length parameters in the data object.

Sources: [examples/angularview/static/js/services.js:6-8](), [examples/angularview/static/js/services.js:27-53]()

## Conclusion

The Web Interface component of Voltron provides a flexible and extensible way to create rich, browser-based debugging interfaces. By leveraging modern web technologies, it enables more sophisticated visualization and interaction capabilities compared to terminal-based interfaces. The plugin architecture makes it easy to extend with custom functionality while maintaining integration with Voltron's core systems.

---

