<!-- source: DeepWiki mcp.deepwiki.com · repo firerpa/lamda · page 5 Extension System · fetched 2026-11-16 -->

# Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/activity_jump.py](examples/activity_jump.py)
- [examples/search_in_taobao.py](examples/search_in_taobao.py)
- [extensions/README.md](extensions/README.md)
- [extensions/example_http_extension.py](extensions/example_http_extension.py)
- [extensions/example_mcp_extension.py](extensions/example_mcp_extension.py)
- [extensions/firerpa.py](extensions/firerpa.py)
- [tools/scp.sh](tools/scp.sh)
- [tools/ssh.sh](tools/ssh.sh)

</details>



The Extension System in LAMDA provides a flexible mechanism to add custom functionality to the LAMDA server. This document describes the architecture, types of extensions supported, and how to develop custom extensions for the LAMDA framework.

The extension system allows developers to extend LAMDA's capabilities without modifying the core codebase, enabling both HTTP-based and Model Context Protocol (MCP) extensions.

## Extension System Overview

LAMDA's extension system is designed to be modular and pluggable, supporting two primary types of extensions:

1. **HTTP Extensions** - For handling HTTP requests and implementing RESTful APIs
2. **MCP Extensions** - For implementing Model Context Protocol functionality, enabling AI-driven automation through tool definitions

### Extension System Architecture

```mermaid
flowchart TD
    Client["Client Applications"] --> |"Makes requests to"| LAMDAServer["LAMDA Server"]
    LAMDAServer --> |"Routes to"| ExtensionSystem["Extension System"]
    ExtensionSystem --> |"Processes via"| HttpExtensions["HTTP Extensions"]
    ExtensionSystem --> |"Processes via"| McpExtensions["MCP Extensions"]
    
    HttpExtensions --> |"Implements"| HttpEndpoint["HTTP API Endpoints"]
    McpExtensions --> |"Provides"| McpTools["AI Tools"]
    McpExtensions --> |"Provides"| McpResources["Resources"]
    
    subgraph "Extension Registry"
        BaseExtension["BaseExtension Class"]
        BaseHttpExtension["BaseHttpExtension Class"]
        BaseMcpExtension["BaseMcpExtension Class"]
    end
    
    BaseExtension --> BaseHttpExtension
    BaseExtension --> BaseMcpExtension
    BaseHttpExtension --> |"Extends"| HttpExtensions
    BaseMcpExtension --> |"Extends"| McpExtensions
```

Sources: [extensions/example_http_extension.py](), [extensions/example_mcp_extension.py](). [extensions/firerpa.py]()

## Extension Base Classes

The extension system is built on a hierarchy of base classes that provide the foundation for creating custom extensions.

```mermaid
classDiagram
    class BaseExtension {
        <<abstract>>
        +register()
        +initialize()
    }
    
    class BaseHttpExtension {
        +route: string
        +http_get()
        +http_post()
        +http_put()
        +http_delete()
        +http_patch()
        +write()
    }
    
    class BaseMcpExtension {
        +route: string
        +name: string
        +version: string
    }
    
    class ExampleHttpExtension {
        +route: "/api/v1/hello-world"
        +http_get()
        +http_post()
        +http_put()
        +http_delete()
        +http_patch()
    }
    
    class ExampleMcpExtension {
        +route: "/model-context-protocol/sse/"
        +name: "example-mcp-extension"
        +version: "1.0.0"
        +greeting()
        +getprop()
        +get_file()
    }
    
    class FireRpaMcpExtension {
        +route: "/firerpa/sse/"
        +name: "firerpa"
        +version: "1.0"
        +dump_window_hierarchy()
        +take_screenshot()
        +click()
        +many other methods...
    }
    
    BaseExtension <|-- BaseHttpExtension
    BaseExtension <|-- BaseMcpExtension
    BaseHttpExtension <|-- ExampleHttpExtension
    BaseMcpExtension <|-- ExampleMcpExtension
    BaseMcpExtension <|-- FireRpaMcpExtension
```

Sources: [extensions/example_http_extension.py](). [extensions/example_mcp_extension.py](). [extensions/firerpa.py]()

## HTTP Extensions

HTTP extensions enable developers to expose custom HTTP endpoints through the LAMDA server. These extensions handle HTTP requests and provide responses for various HTTP methods.

### Creating HTTP Extensions

To create an HTTP extension:

1. Create a new Python class that inherits from `BaseHttpExtension`
2. Define a `route` attribute to specify the API endpoint path
3. Implement handlers for the HTTP methods you want to support

Example HTTP extension implementation:

```mermaid
sequenceDiagram
    participant Client as "HTTP Client"
    participant Server as "LAMDA Server"
    participant Handler as "Extension Router"
    participant Extension as "ExampleHttpExtension"
    
    Client->>Server: GET /api/v1/hello-world
    Server->>Handler: Route request
    Handler->>Extension: Find matching extension by route
    Extension->>Extension: Call http_get()
    Extension->>Handler: Return "Hello World"
    Handler->>Server: Format response
    Server->>Client: HTTP 200 "Hello World"
```

Sources: [extensions/example_http_extension.py:8-24]()

### HTTP Extension Methods

HTTP extensions can implement any of the following methods to handle different HTTP requests:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `http_get` | Handle GET requests | Retrieve resources |
| `http_post` | Handle POST requests | Create resources |
| `http_put` | Handle PUT requests | Update resources |
| `http_delete` | Handle DELETE requests | Delete resources |
| `http_patch` | Handle PATCH requests | Partially update resources |

Each method receives request arguments and can use the `self.write()` method to send responses back to the client.

Sources: [extensions/example_http_extension.py:10-24]()

## MCP Extensions (Model Context Protocol)

MCP extensions provide a mechanism for AI models to interact with the LAMDA system through defined tools and resources. This is particularly useful for AI-driven automation, allowing AI models to control Android devices through well-defined interfaces.

### Creating MCP Extensions

To create an MCP extension:

1. Create a new Python class that inherits from `BaseMcpExtension`
2. Define the required attributes:
   - `route`: The endpoint path for the extension
   - `name`: A unique name for the extension
   - `version`: The extension version
3. Implement methods decorated with `@mcp` to define tools or resources

```mermaid
flowchart TD
    Client["AI Client"] -->|"Makes request to"| SSE["Server-Sent Events Endpoint"]
    SSE -->|"Routes to"| McpExtension["MCP Extension (/route)"]
    McpExtension -->|"Processes via"| Tools["@mcp('tool') Methods"]
    McpExtension -->|"Accesses"| Resources["@mcp('resource') Methods"]
    
    Tools -->|"Uses"| Device["LAMDA Device API"]
    Resources -->|"Accesses"| FileSystem["Device File System"]
    
    McpExtension --> Responses["TextContent/ImageContent/BlobResourceContents"]
    Responses --> SSE
    SSE --> Client
```

Sources: [extensions/example_mcp_extension.py:12-28](), [extensions/firerpa.py:56-206]()

### MCP Decorators and Content Types

MCP extensions use decorators to define tools and resources:

| Decorator | Purpose | Example |
|-----------|---------|---------|
| `@mcp("tool", description="...")` | Define a tool that performs an action | `greeting()` in ExampleMcpExtension |
| `@mcp("resource", uri="...")` | Define access to a resource | `get_file()` in ExampleMcpExtension |
| `@mcp("prompt")` | Define a prompt for the AI model | `agent()` in FireRpaMcpExtension |

MCP extensions can return different content types:

- `TextContent`: Plain text responses
- `ImageContent`: Image data responses
- `BlobResourceContents`: Binary data with metadata

Sources: [extensions/example_mcp_extension.py:16-28](), [extensions/firerpa.py:61-204]()

## FireRPA Extension

The FireRPA extension is a specialized MCP extension that enables AI-driven Android automation. It provides a comprehensive set of tools for manipulating Android devices, including UI interaction, application management, and system settings.

### FireRPA Architecture

```mermaid
flowchart TD
    Client["AI Agent"] -->|"Connects to"| SSEEndpoint["/firerpa/sse/ Endpoint"]
    SSEEndpoint -->|"Routes to"| FireRPA["FireRpaMcpExtension"]
    
    subgraph "FireRPA Tools"
        UITools["UI Interaction Tools"]
        AppTools["Application Management Tools"]
        SystemTools["System Tools"]
        ClipboardTools["Clipboard Tools"]
    end
    
    FireRPA --> UITools
    FireRPA --> AppTools
    FireRPA --> SystemTools
    FireRPA --> ClipboardTools
    
    UITools -->|"Functions"| UIFunctions["
        dump_window_hierarchy
        take_screenshot
        click
        swipe
        drag
        click_by_text
        click_by_resource_id
        ...
    "]
    
    AppTools -->|"Functions"| AppFunctions["
        list_installed_application_ids
        current_top_application_info
        start_application_by_id
        stop_application_by_id
        ...
    "]
    
    SystemTools -->|"Functions"| SysFunctions["
        wake_up
        sleep
        is_screen_on
        is_screen_locked
        getprop
        ...
    "]
    
    ClipboardTools -->|"Functions"| ClipFunctions["
        get_clipboard_text
        set_clipboard_text
    "]
    
    FireRPA -->|"Provides"| Prompt["AI Agent Prompt"]
```

Sources: [extensions/firerpa.py:56-206]()

### FireRPA Capabilities

FireRPA provides a wide range of tools for Android automation:

| Category | Functions | Purpose |
|----------|-----------|---------|
| UI Interaction | `dump_window_hierarchy`, `take_screenshot`, `click`, `swipe`, `drag` | Interact with UI elements |
| Element Selection | `click_by_text`, `click_by_description`, `click_by_resource_id` | Find and click specific elements |
| Text Input | `set_text_by_resource_id`, `set_text_by_class_name` | Enter text into input fields |
| Application Management | `list_installed_application_ids`, `start_application_by_id`, `stop_application_by_id` | Manage apps |
| System Control | `wake_up`, `sleep`, `is_screen_on`, `is_screen_locked` | Control device state |
| Clipboard | `get_clipboard_text`, `set_clipboard_text` | Manage clipboard contents |
| Permissions | `list_application_permissions`, `grant_application_permission`, `revoke_application_permission` | Manage app permissions |

Sources: [extensions/firerpa.py:56-203]()

### FireRPA AI Guidance

FireRPA includes a comprehensive prompt that guides AI models on how to effectively automate Android devices. This prompt defines:

1. Operation hierarchy for element interaction
2. Best practices for UI automation
3. Text input operation guidelines
4. Quality assurance recommendations
5. Handling of special scenarios like logins and CAPTCHAs

This guidance helps ensure that AI models using FireRPA follow best practices and handle edge cases appropriately.

Sources: [extensions/firerpa.py:17-53](), [extensions/firerpa.py:204-206]()

## Developing Custom Extensions

When developing custom extensions for LAMDA, follow these general guidelines:

1. Decide on the type of extension needed (HTTP or MCP)
2. Create a new class inheriting from the appropriate base class
3. Implement the required attributes and methods
4. Place the extension file in the `extensions` directory

### Extension Registration

Extensions are automatically discovered and registered by the LAMDA server when placed in the proper directory. The server scans for extension files, instantiates the extension classes, and registers their routes and handlers.

### Extension Examples

For detailed examples of extensions, refer to:

- [extensions/example_http_extension.py]() - Basic HTTP extension example
- [extensions/example_mcp_extension.py]() - Basic MCP extension example
- [extensions/firerpa.py]() - Advanced MCP extension for AI automation

## Related Pages

For more information about using the FireRPA extension specifically, see [FireRPA Extension](#5.1).

For details on the RPC interface that underlies the extension system, see [RPC Interface](#6).

Sources: [extensions/README.md]()

---

