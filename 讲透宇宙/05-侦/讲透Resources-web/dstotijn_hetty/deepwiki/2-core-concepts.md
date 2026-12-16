<!-- source: DeepWiki mcp.deepwiki.com · repo dstotijn/hetty · page 2 Core Concepts · fetched 2026-11-16 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/api/resolvers.go](pkg/api/resolvers.go)
- [pkg/proj/proj.go](pkg/proj/proj.go)
- [pkg/reqlog/reqlog.go](pkg/reqlog/reqlog.go)
- [pkg/sender/sender.go](pkg/sender/sender.go)
- [tools.go](tools.go)

</details>



This document explains the fundamental concepts and architectural components that form the foundation of Hetty HTTP toolkit. It provides a technical overview of the core systems that enable Hetty's HTTP interception, analysis, and modification capabilities. For a higher-level overview, see [Overview](#1), and for detailed implementation information, see [System Architecture](#3).

## Projects

Projects are the central organizational unit in Hetty. All work, including HTTP request logs, interception settings, scope rules, and sender requests, is organized within projects.

```mermaid
classDiagram
    class Project {
        ulid ID
        string Name
        Settings settings
        bool isActive
    }
    
    class Settings {
        bool ReqLogBypassOutOfScope
        bool ReqLogOnlyFindInScope
        Expression ReqLogSearchExpr
        bool InterceptRequests
        bool InterceptResponses
        Expression InterceptRequestFilter
        Expression InterceptResponseFilter
        bool SenderOnlyFindInScope
        Expression SenderSearchExpr
        Rule[] ScopeRules
    }
    
    Project "1" -- "1" Settings : contains
```

Projects have the following key characteristics:

- Each project has a unique identifier (ULID)
- Only one project can be active at any time
- Project settings control the behavior of all subsystems
- Settings are persisted between sessions

The project service manages project lifecycle and coordinates other services:

```mermaid
sequenceDiagram
    participant Client
    participant ProjService as "ProjectService"
    participant ReqLogSvc as "RequestLogService"
    participant InterceptSvc as "InterceptService"
    participant SenderSvc as "SenderService"
    participant ScopeObj as "Scope"
    
    Client->>ProjService: OpenProject(id)
    ProjService->>ProjService: Load project settings
    ProjService->>ReqLogSvc: Configure with project settings
    ProjService->>InterceptSvc: Update settings
    ProjService->>SenderSvc: Configure with project settings
    ProjService->>ScopeObj: Set scope rules
    ProjService-->>Client: Project
```

The `ProjectService` is responsible for:

- Creating, opening, and closing projects
- Storing and retrieving project settings
- Coordinating configuration across all services when a project is opened
- Managing the active project state

Sources: [pkg/proj/proj.go:20-36](), [pkg/proj/proj.go:34-40](), [pkg/proj/proj.go:42-60](), [pkg/proj/proj.go:147-187]()

## HTTP Request Logs

The request logging system captures and stores HTTP traffic that passes through Hetty's proxy. It allows for later analysis and review of the captured requests and responses.

```mermaid
classDiagram
    class RequestLog {
        ulid ID
        ulid ProjectID
        url URL
        string Method
        string Proto
        Header Header
        byte[] Body
        ResponseLog Response
    }
    
    class ResponseLog {
        string Proto
        int StatusCode
        string Status
        Header Header
        byte[] Body
    }
    
    RequestLog "1" -- "0..1" ResponseLog : has
```

The request logging process:

```mermaid
sequenceDiagram
    participant Browser
    participant Proxy
    participant ReqLogSvc as "RequestLogService"
    participant Repository
    participant Target as "Target Server"
    
    Browser->>Proxy: HTTP Request
    Proxy->>ReqLogSvc: RequestModifier
    
    alt Project active and in scope
        ReqLogSvc->>Repository: StoreRequestLog
    else No active project or out of scope
        ReqLogSvc->>ReqLogSvc: Mark request as bypassed
    end
    
    Proxy->>Target: Forward Request
    Target->>Proxy: HTTP Response
    
    alt Request not bypassed
        Proxy->>ReqLogSvc: ResponseModifier
        ReqLogSvc->>Repository: StoreResponseLog
    end
    
    Proxy->>Browser: Return Response
```

Key components of the request logging system:

- **RequestLog** - Stores information about HTTP requests
- **ResponseLog** - Stores information about HTTP responses
- **RequestLogService** - Manages request logging, filtering, and retrieval
- **Repository** - Persists logs to storage

The Request Log Service provides middleware for the proxy that:
1. Captures incoming requests and stores them
2. Captures responses and associates them with the corresponding request
3. Applies scope rules to determine which requests to log
4. Provides filtering capabilities for retrieving stored requests

Sources: [pkg/reqlog/reqlog.go:33-52](), [pkg/reqlog/reqlog.go:54-61](), [pkg/reqlog/reqlog.go:112-187](), [pkg/reqlog/reqlog.go:190-230]()

## Scope and Filtering

Scope defines which HTTP requests are within the current project's area of interest. It allows users to focus on specific targets and reduce noise.

```mermaid
classDiagram
    class Scope {
        Rule[] rules
        Match(request, body) bool
    }
    
    class Rule {
        Regexp URL
        Header header
        Regexp Body
    }
    
    class Header {
        Regexp Key
        Regexp Value
    }
    
    Scope "1" -- "*" Rule : contains
    Rule "1" -- "1" Header : has
```

Scope rules can match on:
- URL patterns using regular expressions
- HTTP header patterns (both keys and values)
- Request body content

Scope affects multiple systems:
1. **Request Logging** - Can bypass logging for out-of-scope requests
2. **Request Display** - Can filter displayed requests to show only in-scope items
3. **Sender** - Can filter displayed sender requests to show only in-scope items

The filtering system allows for complex expressions to search and filter request logs:

```mermaid
flowchart TD
    subgraph "Filtering System"
        Filter["Filter Expression"] --> Parser["Expression Parser"]
        Parser --> Evaluator["Expression Evaluator"]
        Evaluator --> Results["Filtered Results"]
    end
    
    subgraph "Filter Types"
        SearchExpr["Search Expression"]
        ScopeFilter["Scope Filter"]
        InterceptFilter["Intercept Filter"]
    end
    
    SearchExpr --> Filter
    ScopeFilter --> Filter
    InterceptFilter --> Filter
    
    User["User Interface"] --> SearchExpr
    User --> ScopeFilter
    User --> InterceptFilter
    Results --> User
```

The scope and filtering system is used across multiple services to provide consistent functionality:

| Service | Scope Usage | Filtering Capability |
|---------|-------------|---------------------|
| Request Log | Can bypass out-of-scope requests | Filter by scope, search expression |
| Intercept | Can selectively intercept based on filters | Filter by request/response patterns |
| Sender | N/A | Filter by scope, search expression |

Sources: [pkg/proj/proj.go:214-235](), [pkg/reqlog/reqlog.go:63-67](), [pkg/sender/sender.go:42-46](), [pkg/api/resolvers.go:897-917]()

## Request Interception

The request interception system allows examining and modifying HTTP requests and responses before they continue through the proxy.

```mermaid
classDiagram
    class InterceptService {
        Settings settings
        Item[] items
        ModifyRequest(id, request, modifyResponse)
        ModifyResponse(requestID, response)
        CancelRequest(id)
        CancelResponse(requestID)
    }
    
    class Settings {
        bool RequestsEnabled
        bool ResponsesEnabled
        Expression RequestFilter
        Expression ResponseFilter
    }
    
    class Item {
        Request request
        Response response
    }
    
    InterceptService "1" -- "1" Settings : has
    InterceptService "1" -- "*" Item : manages
```

Interception process flow:

```mermaid
sequenceDiagram
    participant Browser
    participant Proxy
    participant InterceptSvc as "InterceptService"
    participant UI
    participant Target as "Target Server"
    
    Browser->>Proxy: HTTP Request
    
    alt Requests Interception Enabled and Filter Matches
        Proxy->>InterceptSvc: Intercept Request
        InterceptSvc-->>UI: Show Request for Editing
        UI->>InterceptSvc: Modified Request
        InterceptSvc->>Proxy: Continue with Modified Request
    end
    
    Proxy->>Target: Forward Request
    Target->>Proxy: HTTP Response
    
    alt Response Interception Enabled and Filter Matches
        Proxy->>InterceptSvc: Intercept Response
        InterceptSvc-->>UI: Show Response for Editing
        UI->>InterceptSvc: Modified Response
        InterceptSvc->>Proxy: Continue with Modified Response
    end
    
    Proxy->>Browser: Return Response
```

Key aspects of the interception system:

- Interception can be enabled separately for requests and responses
- Filters can be applied to selectively intercept traffic
- Intercepted requests/responses can be:
  - Modified and continued
  - Cancelled
- Project settings control the interception behavior
- The active project's settings determine which requests are intercepted

Sources: [pkg/proj/proj.go:282-302](), [pkg/api/resolvers.go:632-682](), [pkg/api/resolvers.go:554-586]()

## Request Sender

The sender system allows creating and sending custom HTTP requests, separate from the proxy functionality.

```mermaid
classDiagram
    class SenderService {
        findReqsFilter FindRequestsFilter
        CreateOrUpdateRequest(request)
        CloneFromRequestLog(reqLogID)
        SendRequest(id)
        FindRequests()
    }
    
    class Request {
        ulid ID
        ulid ProjectID
        ulid SourceRequestLogID
        url URL
        string Method
        string Proto
        Header Header
        byte[] Body
        ResponseLog Response
    }
    
    class ResponseLog {
        string Proto
        int StatusCode
        string Status
        Header Header
        byte[] Body
    }
    
    SenderService "1" -- "*" Request : manages
    Request "1" -- "0..1" ResponseLog : has
```

The request sender provides functionality to:

1. Create new custom HTTP requests
2. Clone requests from the request log
3. Edit and re-send requests
4. Store sent requests and their responses
5. Filter and search sender requests

Request sending process:

```mermaid
sequenceDiagram
    participant UI
    participant SenderSvc as "SenderService"
    participant Repository
    participant HTTPClient
    participant Target as "Target Server"
    
    UI->>SenderSvc: SendRequest(id)
    SenderSvc->>Repository: FindSenderRequestByID
    SenderSvc->>SenderSvc: Parse to HTTP Request
    SenderSvc->>HTTPClient: Do(request)
    HTTPClient->>Target: HTTP Request
    Target->>HTTPClient: HTTP Response
    HTTPClient->>SenderSvc: Response
    SenderSvc->>SenderSvc: Parse Response
    SenderSvc->>Repository: Store Response
    SenderSvc-->>UI: Updated Request with Response
```

The sender system is project-aware:
- Requests are associated with the active project
- Filtering can be applied based on scope rules
- Search expressions can be used to find specific requests

Sources: [pkg/sender/sender.go:74-86](), [pkg/sender/sender.go:96-195](), [pkg/api/resolvers.go:412-507]()

## Service Relationships

The core services in Hetty form an interconnected system, with the Project Service acting as the central coordinator.

```mermaid
flowchart TD
    subgraph "Core Services"
        ProjectService["ProjectService"]
        RequestLogService["RequestLogService"]
        InterceptService["InterceptService"]
        SenderService["SenderService"]
        Scope["Scope"]
    end
    
    subgraph "Data Storage"
        Repository["Repository Interface"]
    end
    
    subgraph "HTTP Components"
        Proxy["HTTP Proxy"]
        HTTPClient["HTTP Client"]
    end
    
    ProjectService --> RequestLogService: configures
    ProjectService --> InterceptService: configures
    ProjectService --> SenderService: configures
    ProjectService --> Scope: configures
    
    RequestLogService --> Repository: stores data
    SenderService --> Repository: stores data
    ProjectService --> Repository: stores data
    
    Proxy --> RequestLogService: uses middleware
    Proxy --> InterceptService: uses middleware
    SenderService --> HTTPClient: sends requests
    
    RequestLogService --> Scope: checks rules
    SenderService --> Scope: checks rules
    
    SenderService --> RequestLogService: clones requests
```

Key service dependencies:

| Service | Dependencies | Purpose |
|---------|--------------|---------|
| ProjectService | Repository, all other services | Central coordination of project state |
| RequestLogService | Repository, Scope | Logging HTTP traffic |
| InterceptService | None | Intercepting and modifying traffic |
| SenderService | Repository, RequestLogService, HTTPClient | Sending custom requests |
| Scope | None | Defining target scope |

The service initialization and configuration follows a clear pattern:
1. The Project Service is initialized with references to all other services
2. When a project is opened, Project Service configures all other services with project-specific settings
3. Each service maintains its own state but is coordinated through the Project Service

Sources: [pkg/api/resolvers.go:42-47](), [pkg/proj/proj.go:76-88](), [pkg/proj/proj.go:147-187]()

---

