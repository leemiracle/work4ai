<!-- source: DeepWiki mcp.deepwiki.com · repo fcavallarin/wirebrowser · page 7 API Collection · fetched 2026-11-16 -->

# API Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/screenshots/wirebrowser-api-collection.png](docs/screenshots/wirebrowser-api-collection.png)

</details>



## Purpose and Scope

The API Collection module provides a structured interface for creating, organizing, and executing HTTP requests within Wirebrowser. It integrates Postman-style workflow capabilities into the debugging environment, allowing users to test API endpoints, iterate on backend logic, and interact with services directly alongside network interception and memory analysis tasks.

This document covers the API Collection's architecture, request management capabilities, and integration with other Wirebrowser modules. For network traffic interception and modification, see [Network Interceptor](#4). For variable substitution used in API requests, see [Variables and Utilities](#6.3) and [Variable Substitution System](#13.3).

Sources: [README.md:1-185]()

---

## Overview

The API Collection module enables users to:

- **Organize requests** into collections for structured API testing workflows
- **Create and edit requests** with full control over method, URL, headers, and body
- **Execute requests** directly from the UI with real-time response viewing
- **Use variable substitution** to parameterize requests with dynamic values
- **Store collections persistently** across Wirebrowser sessions
- **Import from Network module** by saving intercepted requests to collections

This functionality complements the Network Interceptor by providing a controlled environment for API testing separate from live traffic interception. Unlike the Network module which captures and modifies in-flight requests, API Collection focuses on manual request creation and repeatable execution.

Sources: [README.md:112-114](), [README.md:35-36]()

---

## Architecture

### Component Overview

The API Collection integrates into Wirebrowser's Electron-React architecture as a UI module in the renderer process, coordinating with the Settings Manager for persistence and the Network module for request execution.

**System Integration Diagram**

```mermaid
graph TB
    subgraph "Renderer Process"
        App["App.jsx<br/>Main UI Controller"]
        APICollUI["API Collection UI"]
        NetworkUI["Network UI"]
        SettingsModal["Settings Modal"]
    end
    
    subgraph "Main Process"
        UIEvents["UI Events Bus<br/>IPC Communication"]
        SettingsMgr["Settings Manager<br/>lowdb Storage"]
        Network["Network Module<br/>Request Executor"]
        Variables["Global Variables<br/>settings.global.variables"]
    end
    
    subgraph "External"
        HTTPTarget["HTTP Services<br/>API Endpoints"]
    end
    
    App --> APICollUI
    App --> NetworkUI
    App --> SettingsModal
    
    APICollUI --> UIEvents
    NetworkUI --> UIEvents
    SettingsModal --> UIEvents
    
    UIEvents --> SettingsMgr
    UIEvents --> Network
    UIEvents --> Variables
    
    SettingsMgr -.persists.-> APICollUI
    Variables -.substitutes.-> APICollUI
    Network --> HTTPTarget
    NetworkUI -.exports.-> APICollUI
    
    APICollUI -.executes via.-> Network
```

Sources: High-level architecture diagrams (Diagram 1, Diagram 2), [README.md:35-36]()

### Data Flow

API Collection follows Wirebrowser's event-driven architecture pattern. User actions in the UI trigger events through the `UIEvents` bus, which coordinates with the Settings Manager for storage and the Network module for execution.

**Request Execution Flow**

```mermaid
sequenceDiagram
    participant User
    participant APICollUI as "API Collection UI"
    participant UIEvents as "UI Events Bus"
    participant Variables as "Variables Manager"
    participant Network as "Network Module"
    participant HTTPTarget as "HTTP Service"
    
    User->>APICollUI: "Click Execute Request"
    APICollUI->>UIEvents: "apicoll.execute"
    UIEvents->>Variables: "Resolve {{variables}}"
    Variables-->>UIEvents: "Substituted values"
    UIEvents->>Network: "Execute HTTP request"
    Network->>HTTPTarget: "HTTP Request"
    HTTPTarget-->>Network: "HTTP Response"
    Network->>UIEvents: "network.response"
    UIEvents->>APICollUI: "Display response"
    APICollUI->>User: "Show result"
```

Sources: High-level architecture diagrams (Diagram 2, Diagram 4), [README.md:35-36]()

---

## Collections Structure

API Collection organizes requests into hierarchical collections, similar to Postman's folder structure. Each collection contains multiple requests with associated metadata.

### Data Model

Collections are stored in the Settings Manager's persistent storage (lowdb). The structure follows this pattern:

| Field | Type | Description |
|-------|------|-------------|
| `name` | String | Collection name |
| `id` | String | Unique collection identifier |
| `requests` | Array | Array of request objects |
| `variables` | Object | Collection-scoped variables (optional) |

Each request within a collection contains:

| Field | Type | Description |
|-------|------|-------------|
| `id` | String | Unique request identifier |
| `name` | String | Request display name |
| `method` | String | HTTP method (GET, POST, etc.) |
| `url` | String | Target URL (supports variable substitution) |
| `headers` | Object | Request headers |
| `body` | String | Request body content |
| `bodyType` | String | Content type (json, form, text) |

**Collection Storage Architecture**

```mermaid
graph TB
    SettingsMgr["Settings Manager<br/>lowdb"]
    APICollSettings["settings.apicollection<br/>collections array"]
    Collection1["Collection<br/>{name, id, requests}"]
    Collection2["Collection<br/>{name, id, requests}"]
    Request1["Request<br/>{method, url, headers, body}"]
    Request2["Request<br/>{method, url, headers, body}"]
    Request3["Request<br/>{method, url, headers, body}"]
    
    SettingsMgr --> APICollSettings
    APICollSettings --> Collection1
    APICollSettings --> Collection2
    Collection1 --> Request1
    Collection1 --> Request2
    Collection2 --> Request3
```

Sources: High-level architecture diagrams (Diagram 5), [README.md:112-114]()

---

## Request Management

### Creating Requests

Requests can be created in two ways:

1. **Manual creation** - Define request parameters directly in the UI
2. **Import from Network module** - Save intercepted requests from the Network UI to a collection

The manual creation flow allows specifying:
- HTTP method from standard verbs (GET, POST, PUT, PATCH, DELETE, etc.)
- URL with variable substitution support
- Headers as key-value pairs
- Body content with format selection (JSON, form-encoded, raw text)

### Editing Requests

The request editor provides a form-based interface for modifying request parameters. This editor is conceptually similar to the Request Editor used in the Network module (see [Request Editor](#4.3)), but operates on stored collection requests rather than live network traffic.

**Request Editor Components**

```mermaid
graph LR
    Editor["Request Editor"]
    Method["Method Selector<br/>GET/POST/PUT/etc"]
    URL["URL Input<br/>Variable support"]
    Headers["Headers Editor<br/>Key-Value pairs"]
    Body["Body Editor<br/>Format-aware"]
    Variables["Variable Substitution<br/>{{varName}}"]
    
    Editor --> Method
    Editor --> URL
    Editor --> Headers
    Editor --> Body
    
    URL -.uses.-> Variables
    Headers -.uses.-> Variables
    Body -.uses.-> Variables
```

Sources: [README.md:112-114](), [README.md:35-36]()

### Executing Requests

Request execution sends the configured HTTP request through the Network module's execution layer. This provides:

- **Variable resolution** - Substitutes `{{variableName}}` patterns with actual values
- **Response capture** - Full response including status, headers, and body
- **Error handling** - Network errors and timeouts
- **Response display** - Formatted output in the UI

The execution layer reuses the Network module's request infrastructure, ensuring consistency between intercepted and manually executed requests.

Sources: [README.md:112-114]()

---

## Variable Substitution

API Collection integrates with Wirebrowser's global variable system to enable parameterized requests. Variables defined in the Settings Manager can be referenced in:

- Request URLs
- Header values
- Request body content

**Variable Resolution Flow**

```mermaid
graph TB
    Request["Request Definition<br/>url: https://api.example.com/users/{{userId}}"]
    Variables["Global Variables<br/>settings.global.variables"]
    Resolver["Variable Resolver<br/>Utils.getVar"]
    Resolved["Resolved Request<br/>url: https://api.example.com/users/12345"]
    Executor["Network Executor"]
    
    Request --> Resolver
    Variables --> Resolver
    Resolver --> Resolved
    Resolved --> Executor
```

Variable substitution syntax:
- `{{variableName}}` - Replaced with the value of `variableName` from global variables
- Undefined variables remain as literal `{{variableName}}` strings
- Variables can be nested in URLs, headers, and JSON body content

For detailed information about the variable system, see [Variables and Utilities](#6.3) and [Variable Substitution System](#13.3).

Sources: [README.md:112-114](), High-level architecture diagrams (Diagram 6)

---

## Integration with Network Module

The API Collection and Network Interceptor modules are complementary but serve different purposes:

| Aspect | Network Interceptor | API Collection |
|--------|---------------------|----------------|
| **Purpose** | Capture and modify live traffic | Manual request testing |
| **Trigger** | Automatic (browser requests) | Manual (user-initiated) |
| **Scope** | All in-flight requests | Individual saved requests |
| **Modification** | Real-time interception | Pre-execution editing |
| **Persistence** | Transient (session-based) | Persistent (stored collections) |

### Importing from Network

The Network UI provides an "Add to Collection" action for intercepted requests. This workflow:

1. User selects an intercepted request in the Network UI
2. Clicks "Add to API Collection"
3. Request is converted to API Collection format
4. User selects target collection
5. Request is saved to the collection

This enables rapid capture of real API interactions for later testing and iteration.

**Import Workflow**

```mermaid
graph LR
    NetworkUI["Network UI<br/>Intercepted Request"]
    Convert["Request Converter"]
    SelectColl["Collection Selector"]
    APICollUI["API Collection UI"]
    Storage["Settings Manager"]
    
    NetworkUI -->|"Add to Collection"| Convert
    Convert --> SelectColl
    SelectColl --> APICollUI
    APICollUI --> Storage
```

Sources: [README.md:58-62](), [README.md:112-114]()

### Shared Request Model

Both modules use the same underlying Request model for representing HTTP requests. This ensures consistency when:
- Importing requests from Network to API Collection
- Executing collection requests through the Network module
- Displaying request details in the UI

For details on the Request model structure, see [Request and Response Models](#4.1).

Sources: High-level architecture diagrams (Diagram 4), [README.md:35-36]()

---

## Storage and Persistence

API Collection data is persisted through the Settings Manager, which uses lowdb for JSON-based storage. Collections are stored under the `settings.apicollection` namespace.

### Storage Location

Settings are stored in a JSON file managed by lowdb. The location follows Wirebrowser's data directory configuration (see [Global Browser Settings](#9.1)).

### Data Lifecycle

**Persistence Flow**

```mermaid
graph TB
    UI["API Collection UI<br/>User Actions"]
    Events["UI Events Bus"]
    SettingsMgr["Settings Manager"]
    LowDB["lowdb<br/>JSON Storage"]
    DiskFile["settings.json"]
    
    UI -->|"Create/Edit/Delete"| Events
    Events -->|"settings.update"| SettingsMgr
    SettingsMgr --> LowDB
    LowDB --> DiskFile
    
    DiskFile -.loads on startup.-> LowDB
    LowDB -.reads.-> SettingsMgr
    SettingsMgr -.initializes.-> UI
```

### Operations

Common storage operations include:

- **Create Collection** - Add new collection to `settings.apicollection.collections`
- **Update Collection** - Modify collection name, add/remove requests
- **Delete Collection** - Remove collection and all its requests
- **Add Request** - Append request to collection's `requests` array
- **Update Request** - Modify request parameters in place
- **Delete Request** - Remove request from collection's array

All modifications trigger a settings save operation through the Settings Manager, ensuring persistence across application restarts.

Sources: High-level architecture diagrams (Diagram 5), [README.md:112-114]()

---

## Use Cases

### API Development and Testing

API Collection supports iterative API development by:
- **Maintaining request libraries** for frequently accessed endpoints
- **Testing parameter variations** without modifying live traffic
- **Validating responses** against expected formats
- **Debugging authentication flows** with variable-substituted tokens

### Integration Testing

Collection-based organization enables:
- **Grouping related requests** (e.g., "User Management", "Authentication")
- **Executing request sequences** manually or via automation scripts
- **Comparing responses** across different environments using variables

### Documentation and Sharing

Collections serve as executable API documentation:
- **Capturing real request examples** from intercepted traffic
- **Demonstrating API usage patterns** with annotated requests
- **Sharing test cases** through exported collection files (if export feature available)

Sources: [README.md:112-114]()

---

## Settings Configuration

API Collection respects module-specific settings configured through the Settings UI (see [Settings UI](#9.3)). Relevant settings may include:

- **Default collection** - Auto-select collection for new requests
- **Variable scope** - Whether to use global or collection-local variables
- **Response formatting** - Pretty-print JSON responses
- **Timeout configuration** - Request timeout values

For comprehensive settings documentation, see [Module Settings](#9.2).

Sources: High-level architecture diagrams (Diagram 5)

---

## Integration with Automation

API Collection requests can be executed programmatically from automation scripts. The `Utils` object available in automation contexts (see [Variables and Utilities](#6.3)) provides access to:

- **Collection enumeration** - List available collections and requests
- **Request execution** - Trigger collection requests from scripts
- **Response handling** - Process responses in automation workflows

Example conceptual usage:
```javascript
// Automation script accessing API Collection
const response = await Utils.executeCollectionRequest("MyCollection", "GetUser");
console.log("User data:", response.body);
```

This enables complex testing workflows that combine browser automation with API testing.

Sources: [README.md:116-125](), High-level architecture diagrams (Diagram 6)

---

