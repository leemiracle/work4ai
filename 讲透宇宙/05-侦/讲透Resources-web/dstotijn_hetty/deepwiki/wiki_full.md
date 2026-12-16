# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/workflows/build-test.yml](.github/workflows/build-test.yml)
- [.goreleaser.yml](.goreleaser.yml)
- [README.md](README.md)

</details>



This document provides an introduction to Hetty, an HTTP toolkit designed for security research. It outlines the purpose, key features, and high-level architecture of the system. For detailed installation instructions, see [Installation and Getting Started](#1.1), and for a more in-depth look at the architecture, refer to [Architecture Overview](#1.2).

## What is Hetty?

Hetty is an open-source HTTP toolkit developed for security research and penetration testing. It aims to provide an alternative to commercial tools like Burp Suite Pro, with powerful features tailored to the needs of the information security and bug bounty community.

```mermaid
graph TD
    User["User"] --- Browser["Web Browser"]
    Browser --- AdminInterface["Admin Interface"]
    Browser --"Proxy Setting"--> ProxyConfig["Browser Proxy Configuration"]
    
    subgraph "Hetty Application"
        ProxyConfig --> MITMProxy["MITM HTTP Proxy"]
        AdminInterface --> Server["HTTP Server"]
        Server --> GraphQL["GraphQL API"]
        Server --> AdminUI["Admin UI Assets"]
        
        GraphQL --- Services["Core Services"]
        MITMProxy --- Services
        
        subgraph "Services"
            ProjectMgr["Project Manager"]
            ReqLogger["Request Logger"]
            Interceptor["Request Interceptor"]
            ReqSender["Request Sender"]
            ScopeMgr["Scope Manager"]
        end
        
        Services --- DB["Database (BoltDB/SQLite)"]
    end
    
    MITMProxy --> Internet["External Websites"]
```

Sources: [README.md:10-14]()

## Key Features

Hetty provides a comprehensive set of tools for HTTP traffic analysis and manipulation:

| Feature | Description |
|---------|-------------|
| MITM HTTP Proxy | Intercepts HTTP/HTTPS traffic between browser and target websites |
| Request Logs | Records all traffic with advanced search capabilities |
| Request Interception | Allows viewing and modifying requests/responses before they reach their destination |
| HTTP Client | Manually create, edit, and send HTTP requests |
| Scope Support | Define rules to organize and filter traffic |
| Project-Based Storage | Keep work organized in separate projects |
| Web-Based Interface | Easy-to-use admin interface accessible via browser |

Sources: [README.md:16-23]()

## System Architecture

Hetty follows a service-oriented architecture with clearly defined components:

```mermaid
graph TD
    subgraph "Entry Point"
        Main["main.go (Application Entry)"]
    end
    
    subgraph "HTTP Components"
        Server["http.Server"]
        Proxy["proxy.MITM"]
        CertManager["cert.Manager"]
    end
    
    subgraph "Core Services"
        ProjectService["project.Service"]
        LogService["reqlog.Service"]
        InterceptService["intercept.Service"]
        SenderService["sender.Service"]
        ScopeService["scope.Service"]
    end
    
    subgraph "Storage"
        Repo["Repository Interface"]
        BoltDB["BoltDB Implementation"]
        SQLite["SQLite Implementation"]
    end
    
    subgraph "Admin Interface"
        API["GraphQL API"]
        AdminUI["Next.js/React UI"]
    end
    
    Main --> Server
    Main --> Proxy
    Main --> CertManager
    Main --> ProjectService
    
    ProjectService --> LogService
    ProjectService --> InterceptService
    ProjectService --> SenderService
    ProjectService --> ScopeService
    
    LogService --> Repo
    InterceptService --> Repo
    SenderService --> Repo
    ScopeService --> Repo
    ProjectService --> Repo
    
    Repo --> BoltDB
    Repo --> SQLite
    
    Server --> API
    Server --> AdminUI
    
    Proxy --> LogService
    Proxy --> InterceptService
    Proxy --> ScopeService
```

Sources: [README.md](), [.goreleaser.yml:47-52]()

## Request Flow

The following diagram illustrates how HTTP requests flow through Hetty:

```mermaid
sequenceDiagram
    participant Browser as "Browser/Client"
    participant Proxy as "MITM Proxy"
    participant Intercept as "Interceptor"
    participant Logger as "Request Logger"
    participant Target as "Target Server"
    participant DB as "Database"
    
    Browser->>Proxy: HTTP(S) Request
    
    alt Request in Scope
        Proxy->>Logger: Log Request
        Logger->>DB: Store Request
        
        alt Interception Enabled
            Proxy->>Intercept: Forward for Interception
            Intercept->>DB: Store for User Review
            Note over Browser, Intercept: User reviews/modifies request
            Intercept->>Proxy: Return (possibly modified) Request
        end
        
        Proxy->>Target: Forward Request
        Target->>Proxy: HTTP Response
        
        alt Response Interception Enabled
            Proxy->>Intercept: Forward for Interception
            Intercept->>DB: Store for User Review
            Note over Browser, Intercept: User reviews/modifies response
            Intercept->>Proxy: Return (possibly modified) Response
        end
        
        Proxy->>Logger: Log Response
        Logger->>DB: Store Response
    end
    
    Proxy->>Browser: Return Response
```

Sources: [README.md:18-20]()

## Core Concepts

Hetty organizes its functionality around several core concepts:

### Projects

All work in Hetty is organized into projects. Each project has its own settings, scope rules, and request logs. This allows users to keep different security testing tasks separate and organized.

For more details, see [Projects](#2.1).

### HTTP Request Logs

The request logging system captures all HTTP/HTTPS traffic passing through the proxy. Logs can be searched, filtered, and analyzed in the admin interface.

For more details, see [HTTP Request Logs](#2.2).

### Scope and Filtering

Scope rules define which traffic Hetty should process. This helps focus on relevant targets and reduces noise.

For more details, see [Scope and Filtering](#2.3).

### Request Interception

Hetty allows interception of both requests and responses, enabling manual review and modification before they reach their destination.

For more details, see [Request Interception](#2.4).

Sources: [README.md:18-23]()

## Data Model

The core data model revolves around projects and HTTP requests/responses:

```mermaid
erDiagram
    Project ||--o{ HTTPRequestLog : "contains"
    Project ||--o{ SenderRequest : "contains"
    Project ||--o{ ScopeRule : "configures"
    Project ||--|| ProjectSettings : "has"
    
    HTTPRequestLog ||--o| HTTPResponseLog : "has"
    SenderRequest ||--o| HTTPResponseLog : "has"
    
    ProjectSettings ||--|| InterceptSettings : "includes"
```

This diagram shows how Project is the central entity that contains request logs, sender requests, and scope rules, with each project having its own settings.

Sources: [README.md:22-23]()

## Getting Started

Hetty is available for most operating systems and can be installed in various ways:

- **macOS**: `brew install hettysoft/tap/hetty`
- **Linux**: `sudo snap install hetty`
- **Windows**: `scoop bucket add hettysoft https://github.com/hettysoft/scoop-bucket.git` followed by `scoop install hettysoft/hetty`
- **Docker**: `docker run -v $HOME/.hetty:/root/.hetty -p 8080:8080 ghcr.io/dstotijn/hetty:latest`

Once installed, start Hetty by running `hetty` in your terminal and navigate to `http://localhost:8080` in your web browser.

For more detailed installation and usage instructions, see [Installation and Getting Started](#1.1).

Sources: [README.md:33-89](), [.goreleaser.yml:31-59]()

## Development Status

Hetty is under active development. The project is open-source, licensed under MIT, and welcomes contributions from the community.

Sources: [README.md:25-27](), [.goreleaser.yml:38](), [.github/FUNDING.yml:1-3]()

---

# Page: Installation and Getting Started

# Installation and Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/workflows/build-test.yml](.github/workflows/build-test.yml)
- [.gitignore](.gitignore)
- [.goreleaser.yml](.goreleaser.yml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [cmd/hetty/main.go](cmd/hetty/main.go)

</details>



This page provides comprehensive instructions for installing Hetty on various platforms and getting started with the tool. For information about Hetty's architecture and high-level overview, see [Architecture Overview](#1.2).

## What is Hetty?

Hetty is an HTTP toolkit designed for security research. It aims to be an open source alternative to commercial tools like Burp Suite Pro, providing powerful features for the infosec and bug bounty community.

Key features include:
- MITM HTTP proxy with logging and search capabilities
- HTTP client for manual request creation and editing
- Request and response interception
- Scope management
- Project-based organization
- Web-based admin interface

Sources: [README.md:10-22]()

## System Requirements

Hetty is available for the following operating systems and architectures:

| Operating System | Architectures     |
|------------------|-------------------|
| macOS            | x86_64 (amd64), arm64 |
| Linux            | x86_64 (amd64), arm64 |
| Windows          | x86_64 (amd64), arm64 |

Sources: [.goreleaser.yml:13-19]()

## Installation Methods

### Package Managers (Recommended)

Using package managers is the recommended approach for installing and updating Hetty.

#### macOS

```bash
brew install hettysoft/tap/hetty
```

#### Linux

```bash
sudo snap install hetty
```

#### Windows

```bash
scoop bucket add hettysoft https://github.com/hettysoft/scoop-bucket.git
scoop install hettysoft/hetty
```

Sources: [README.md:40-59]()

### Direct Download

You can download pre-compiled binaries for your operating system from the [GitHub releases page](https://github.com/dstotijn/hetty/releases/latest) and place the binary in a directory included in your system's `PATH`.

Sources: [README.md:63-67]()

### Using Docker

Hetty is available as a Docker image from both GitHub Container Registry and Docker Hub.

To run Hetty with Docker:

```bash
docker run -v $HOME/.hetty:/root/.hetty -p 8080:8080 ghcr.io/dstotijn/hetty:latest
```

This command:
- Mounts a volume at `$HOME/.hetty` to persist your database and certificates
- Maps port 8080 from the container to your host machine
- Uses the latest Hetty image from GitHub Container Registry

Sources: [README.md:70-78](), [.goreleaser.yml:72-96](), [Dockerfile:1-30]()

### Building from Source

For developers who want to build Hetty from source, refer to the [Building from Source](#5.1) documentation.

## Docker Container Architecture

```mermaid
flowchart TB
    subgraph "Hetty Docker Container"
        direction TB
        hetty_binary["hetty binary"]
        hetty_binary --> |"listens on port 8080"| exposed_port[":8080"]
        hetty_binary --> |"stores data in"| volume["/root/.hetty"]
    end
    
    subgraph "Host Machine"
        direction TB
        host_port[":8080"]
        host_dir["$HOME/.hetty"]
    end
    
    exposed_port --> host_port
    volume <--> host_dir
```

Sources: [Dockerfile:1-30](), [README.md:70-78]()

## Basic Usage

### Starting Hetty

Once installed, you can start Hetty by simply running:

```bash
hetty
```

This will start Hetty with default settings:
- HTTP server listening on port 8080
- Certificate, key, and database files stored in `~/.hetty/`

Sources: [README.md:82-86]()

### Command Line Options

Hetty provides several command line options to customize its behavior:

```
Usage:
    hetty [flags] [subcommand] [flags]

Runs an HTTP server with (MITM) proxy, GraphQL service, and a web based admin interface.

Options:
    --cert         Path to root CA certificate. Creates file if it doesn't exist. (Default: "~/.hetty/hetty_cert.pem")
    --key          Path to root CA private key. Creates file if it doesn't exist. (Default: "~/.hetty/hetty_key.pem")
    --db           Database file path. Creates file if it doesn't exist. (Default: "~/.hetty/hetty.db")
    --addr         TCP address for HTTP server to listen on, in the form "host:port". (Default: ":8080")
    --chrome       Launch Chrome with proxy settings applied and certificate errors ignored. (Default: false)
    --verbose      Enable verbose logging.
    --json         Encode logs as JSON, instead of pretty/human readable output.
    --version, -v  Output version.
    --help, -h     Output this usage text.

Subcommands:
    - cert  Certificate management
```

For example, to start Hetty on a different port:

```bash
hetty --addr ":8081"
```

Or to use custom certificate and database paths:

```bash
hetty --cert /path/to/cert.pem --key /path/to/key.pem --db /path/to/database.db
```

Sources: [README.md:91-118](), [cmd/hetty/main.go:1-35]()

## Hetty Application Structure

```mermaid
flowchart TB
    subgraph "User Interaction"
        browser["Web Browser"]
        browser_proxy["Browser Proxy Settings"]
    end
    
    subgraph "Hetty Application"
        direction TB
        http_server["HTTP Server (:8080)"]
        mitm_proxy["MITM HTTP Proxy"]
        graphql["GraphQL API"]
        admin_ui["Admin UI"]
        cert_manager["Certificate Manager"]
        
        http_server --> mitm_proxy
        http_server --> graphql
        http_server --> admin_ui
        http_server --> cert_manager
    end
    
    subgraph "Filesystem"
        direction TB
        cert_file["~/.hetty/hetty_cert.pem"]
        key_file["~/.hetty/hetty_key.pem"]
        db_file["~/.hetty/hetty.db"]
    end
    
    browser --> admin_ui
    browser_proxy --> mitm_proxy
    cert_manager --> cert_file
    cert_manager --> key_file
    mitm_proxy --> db_file
    graphql --> db_file
```

Sources: [README.md:91-118](), [cmd/hetty/main.go:1-35]()

## Initial Setup

### 1. Accessing the Admin Interface

After starting Hetty, you can access the admin interface by opening a web browser and navigating to:

```
http://localhost:8080
```

### 2. Setting Up Your Browser

To use Hetty as a proxy for your browser traffic:

1. Configure your browser to use `localhost:8080` as an HTTP proxy
2. Install the Hetty CA certificate in your browser's certificate store

#### Automated Chrome Setup

Hetty provides an option to automatically launch Chrome with the correct proxy settings:

```bash
hetty --chrome
```

This will:
- Launch a new Chrome instance
- Configure it to use Hetty as a proxy
- Configure it to trust Hetty's certificate authority

#### Manual Browser Setup

For other browsers, you'll need to:

1. Configure your browser's proxy settings to use `localhost:8080`
2. Download the Hetty CA certificate (available at http://localhost:8080/api/download-cert)
3. Install the certificate in your browser's certificate store

### 3. Creating a Project

When you first access the Hetty admin interface, you'll need to create a project:

1. Click on the "Projects" tab
2. Click "Create New Project"
3. Enter a name for your project and click "Create"

Once your project is created, you can start using Hetty's features:

- View and search HTTP request logs
- Create and send custom HTTP requests
- Configure interception rules
- Define project scope

For detailed instructions on using these features, refer to the [Core Concepts](#2) documentation.

## Troubleshooting

### Certificate Issues

If you encounter certificate warnings or errors:
- Ensure the Hetty CA certificate is properly installed in your browser's certificate store
- Try using the `--chrome` flag to automatically configure Chrome
- Make sure you're accessing websites via HTTP(S) and not other protocols

### Connection Issues

If you're having trouble connecting to Hetty:
- Verify Hetty is running (you should see log output in the terminal)
- Check if another application is using port 8080, or use the `--addr` flag to specify a different port
- Ensure your browser is correctly configured to use Hetty as a proxy

## Next Steps

After setting up Hetty, you might want to explore:

- [Projects](#2.1) - Learn about organizing your work with projects
- [HTTP Request Logs](#2.2) - How to view and search your proxy traffic
- [Scope and Filtering](#2.3) - How to define and use scope rules
- [Request Interception](#2.4) - How to intercept and modify HTTP requests/responses

Sources: [README.md:1-156]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/workflows/build-test.yml](.github/workflows/build-test.yml)
- [.goreleaser.yml](.goreleaser.yml)
- [README.md](README.md)
- [cmd/hetty/hetty.go](cmd/hetty/hetty.go)
- [cmd/hetty/main.go](cmd/hetty/main.go)

</details>



This document provides a comprehensive overview of Hetty's system architecture, detailing the main components and their interactions. Hetty is built as a modular system with clear separation of concerns between different components, allowing for a scalable and maintainable codebase. For information about installation and getting started, see [Installation and Getting Started](#1.1).

## Overview

Hetty is an HTTP toolkit for security research that consists of several key components:
- A Machine-in-the-Middle (MITM) HTTP proxy
- A project-based storage system
- A request/response interception system
- A request sender/editor
- A web-based admin interface

Together, these components form a powerful toolkit for inspecting, modifying, and analyzing HTTP traffic.

Sources: [README.md:9-23]()

## High-Level Architecture

```mermaid
graph TB
    subgraph "Client Side"
        Browser["Browser"]
        User["User"]
    end

    subgraph "Hetty Server"
        MainApp["Main Application"]
        HTTPServer["HTTP Server"]
        
        subgraph "Core Services"
            ProjService["Project Service"]
            ReqLogService["Request Log Service"]
            InterceptService["Intercept Service"]
            SenderService["Sender Service"]
            ScopeModule["Scope"]
        end
        
        Proxy["MITM Proxy"]
        DB["BoltDB Database"]
        CA["Certificate Authority"]
    end

    subgraph "External"
        TargetServer["Target Web Servers"]
    end

    User --> Browser
    Browser --> HTTPServer
    
    MainApp --> HTTPServer
    MainApp --> Proxy
    MainApp --> DB
    MainApp --> CA
    
    HTTPServer --> AdminUI["Admin UI Handler"]
    HTTPServer --> GraphQLAPI["GraphQL API"]
    HTTPServer --> Proxy
    
    GraphQLAPI --> ProjService
    GraphQLAPI --> ReqLogService
    GraphQLAPI --> InterceptService
    GraphQLAPI --> SenderService
    
    ProjService --> DB
    ReqLogService --> DB
    SenderService --> DB
    InterceptService --> DB
    
    ProjService --> ScopeModule
    ReqLogService --> ScopeModule
    
    Proxy --> ReqLogService
    Proxy --> InterceptService
    Proxy --> TargetServer
    
    Browser --> Proxy
```

The diagram above shows the high-level architecture of Hetty. The application initializes with a main application entry point that sets up various components including an HTTP server, database connection, and proxy. The HTTP server handles three types of requests:
1. Admin UI requests (static files)
2. GraphQL API requests
3. Proxy requests (fallback handler)

Core services manage different aspects of the system, with the Project Service acting as a coordinator for other services. All services interact with the BoltDB database for persistent storage.

Sources: [cmd/hetty/hetty.go:146-252]()

## Core Components

### Main Application

The main application is responsible for initializing all components, parsing command-line arguments, and setting up signal handlers. It creates the root certificate authority, opens the database connection, and initializes all services.

Sources: [cmd/hetty/main.go:15-35](), [cmd/hetty/hetty.go:112-302]()

### HTTP Server

The HTTP server handles all incoming HTTP requests. It uses a router (Gorilla Mux) to direct requests to the appropriate handlers:

```mermaid
flowchart TB
    Request["HTTP Request"] --> Router["Router (mux.Router)"]
    
    Router --> AdminCheck["Admin Interface Check"]
    AdminCheck -- "Yes (hetty.proxy, localhost, etc.)" --> AdminRouter["Admin Router"]
    AdminCheck -- "No" --> ProxyHandler["Proxy Handler"]
    
    AdminRouter --> GraphQLCheck["GraphQL Path Check"]
    GraphQLCheck -- "/api/graphql/" --> GraphQLHandler["GraphQL Handler"]
    GraphQLCheck -- "Other paths" --> StaticFileHandler["Static File Handler"]
```

The server uses a matcher function to determine if a request should be handled by the admin interface. If the request is not for the admin interface, it's passed to the proxy handler.

Sources: [cmd/hetty/hetty.go:214-252]()

### Core Services

Hetty's functionality is organized into several core services:

| Service | Purpose | Source |
|---------|---------|--------|
| Project Service | Manages projects and coordinates other services | [cmd/hetty/hetty.go:183-192]() |
| Request Log Service | Logs HTTP requests and responses | [cmd/hetty/hetty.go:168-172]() |
| Intercept Service | Handles interception of requests and responses | [cmd/hetty/hetty.go:174-176]() |
| Sender Service | Handles sending custom HTTP requests | [cmd/hetty/hetty.go:178-181]() |
| Scope | Manages scope rules to filter requests | [cmd/hetty/hetty.go:166]() |

These services work together, with the Project Service acting as a central coordinator. Each service has specific responsibilities:

```mermaid
graph TD
    ProjService["Project Service"] --"Configures"--> ReqLogService["Request Log Service"]
    ProjService --"Configures"--> InterceptService["Intercept Service"]
    ProjService --"Configures"--> SenderService["Sender Service"]
    ProjService --"Configures"--> Scope["Scope"]
    
    ReqLogService --> DB[(BoltDB)]
    InterceptService --> DB
    SenderService --> DB
    ProjService --> DB
    
    Proxy["MITM Proxy"] --"Uses as RequestModifier"--> ReqLogService
    Proxy --"Uses as ResponseModifier"--> ReqLogService
    Proxy --"Uses as RequestModifier"--> InterceptService
    Proxy --"Uses as ResponseModifier"--> InterceptService
    
    ReqLogService --"Filters requests"--> Scope
    SenderService --"References"--> ReqLogService
```

Sources: [cmd/hetty/hetty.go:166-206]()

### MITM Proxy

The proxy component is responsible for intercepting HTTP traffic between clients and servers. It uses a certificate authority (CA) to generate certificates for HTTPS connections. The proxy implements a handler interface and can be configured with request and response modifiers.

```mermaid
sequenceDiagram
    participant Browser
    participant Proxy as "MITM Proxy"
    participant Modifiers as "Request/Response Modifiers"
    participant Target as "Target Server"
    
    Browser->>Proxy: HTTP Request
    Proxy->>Modifiers: Apply Request Modifiers
    Note over Modifiers: ReqLogService.RequestModifier<br>InterceptService.RequestModifier
    Modifiers->>Proxy: Modified Request
    Proxy->>Target: Forward Request
    Target->>Proxy: HTTP Response
    Proxy->>Modifiers: Apply Response Modifiers
    Note over Modifiers: ReqLogService.ResponseModifier<br>InterceptService.ResponseModifier
    Modifiers->>Proxy: Modified Response
    Proxy->>Browser: Return Response
```

Sources: [cmd/hetty/hetty.go:194-206]()

### Database

Hetty uses BoltDB as its storage backend. The database is accessed through repository interfaces that abstract the storage details from the services.

Sources: [cmd/hetty/hetty.go:156-164]()

### Admin Interface

The admin interface is a web application embedded in the binary using Go's embed feature. It's served as static files by the HTTP server and communicates with the backend through a GraphQL API.

```mermaid
graph TD
    HTTPServer["HTTP Server"] --> AdminHandler["Admin UI Handler"]
    HTTPServer --> GraphQLHandler["GraphQL Handler"]
    
    AdminHandler --> EmbeddedFS["Embedded File System (admin/)"]
    GraphQLHandler --> GQLResolver["GraphQL Resolver"]
    
    GQLResolver --> ProjService["Project Service"]
    GQLResolver --> ReqLogService["Request Log Service"]
    GQLResolver --> InterceptService["Intercept Service"]
    GQLResolver --> SenderService["Sender Service"]
    
    Browser["Browser Client"] --> AdminHandler
    Browser --> GraphQLHandler
```

Sources: [cmd/hetty/hetty.go:208-239]()

## Request Flow

This section describes how HTTP requests flow through Hetty's components.

```mermaid
sequenceDiagram
    participant Browser
    participant Router as "HTTP Router"
    participant Proxy as "MITM Proxy"
    participant ReqLog as "ReqLogService"
    participant Intercept as "InterceptService"
    participant Target as "Target Server"
    participant DB as "BoltDB"
    
    Browser->>Router: HTTP Request
    Router->>Proxy: Forward to Proxy
    
    Proxy->>ReqLog: RequestModifier
    ReqLog->>DB: Store Request
    
    alt If Interception Enabled
        Proxy->>Intercept: RequestModifier
        Intercept-->>Browser: Show in Admin UI
        Browser-->>Intercept: User Modifies Request
    end
    
    Proxy->>Target: Forward Request
    Target->>Proxy: HTTP Response
    
    alt If Interception Enabled
        Proxy->>Intercept: ResponseModifier
        Intercept-->>Browser: Show in Admin UI
        Browser-->>Intercept: User Modifies Response
    end
    
    Proxy->>ReqLog: ResponseModifier
    ReqLog->>DB: Store Response
    
    Proxy->>Browser: Return Response
```

When a browser makes a request through Hetty:
1. The request is received by the HTTP router
2. If it's not an admin UI or GraphQL request, it's forwarded to the proxy
3. The proxy applies request modifiers (logging, interception)
4. The request is forwarded to the target server
5. The response is received and response modifiers are applied
6. The response is returned to the browser

Sources: [cmd/hetty/hetty.go:203-206](), [cmd/hetty/hetty.go:245-246]()

## Admin Interface Architecture

The admin interface is a web application that interacts with the backend through a GraphQL API.

```mermaid
graph TD
    subgraph "Client Side (Browser)"
        ReactApp["React Application"]
        GraphQLClient["Apollo GraphQL Client"]
    end
    
    subgraph "Server Side"
        HTTPServer["HTTP Server"]
        GraphQLHandler["GraphQL Handler (/api/graphql/)"]
        StaticHandler["Static File Handler"]
        
        Resolver["GraphQL Resolver"]
        
        Services["Core Services"]
    end
    
    ReactApp --> GraphQLClient
    GraphQLClient --> HTTPServer
    
    HTTPServer --> GraphQLHandler
    HTTPServer --> StaticHandler
    
    GraphQLHandler --> Resolver
    Resolver --> Services
```

The admin interface allows users to:
- Manage projects
- View and search request logs
- Intercept and modify requests/responses
- Send custom HTTP requests
- Configure scope rules

Sources: [cmd/hetty/hetty.go:233-239]()

## Initialization Flow

The following sequence illustrates how Hetty initializes its components:

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Hetty as "HettyCommand.Exec()"
    participant CA as "Certificate Authority"
    participant DB as "BoltDB"
    participant Services as "Core Services"
    participant Proxy as "MITM Proxy"
    participant HTTP as "HTTP Server"
    
    Main->>Hetty: Parse flags and initialize
    Hetty->>CA: LoadOrCreateCA()
    CA-->>Hetty: Return CA cert and key
    
    Hetty->>DB: OpenDatabase()
    DB-->>Hetty: Return database connection
    
    Hetty->>Services: Create services (scope, reqlog, intercept, sender, project)
    
    Hetty->>Proxy: NewProxy()
    Hetty->>Proxy: Configure request/response modifiers
    
    Hetty->>HTTP: Create HTTP server with router
    Hetty->>HTTP: Configure admin UI and GraphQL routes
    
    Hetty->>HTTP: Start HTTP server (goroutine)
    
    alt If --chrome flag is set
        Hetty->>Browser: Launch Chrome with proxy settings
    end
    
    Hetty->>Main: Wait for interrupt signal
```

This sequence shows how the application initializes all its components, including loading or creating the certificate authority, opening the database, initializing services, and setting up the HTTP server.

Sources: [cmd/hetty/main.go:15-35](), [cmd/hetty/hetty.go:112-302]()

## Deployment Models

Hetty can be deployed in several ways:

| Deployment Method | Description |
|-------------------|-------------|
| Standalone Binary | Run the binary directly on the host system |
| Brew (macOS) | Install via Homebrew package manager |
| Snap (Linux) | Install via Snap package manager |
| Scoop (Windows) | Install via Scoop package manager |
| Docker | Run in a Docker container |

The Docker deployment includes mounting a volume for persistent storage:

```sh
docker run -v $HOME/.hetty:/root/.hetty -p 8080:8080 ghcr.io/dstotijn/hetty:latest
```

Sources: [README.md:33-78](), [.goreleaser.yml:72-96]()

## Key Files and Components

| Component | File Path | Description |
|-----------|-----------|-------------|
| Main Entry Point | `cmd/hetty/main.go` | Application entry point |
| Hetty Command | `cmd/hetty/hetty.go` | Main command implementation |
| MITM Proxy | `pkg/proxy/` | Proxy implementation |
| Project Service | `pkg/proj/` | Project management |
| Request Log Service | `pkg/reqlog/` | Request logging |
| Intercept Service | `pkg/proxy/intercept/` | Request/response interception |
| Sender Service | `pkg/sender/` | Custom request sending |
| Scope | `pkg/scope/` | Scope management |
| API | `pkg/api/` | GraphQL API |
| Database | `pkg/db/bolt/` | BoltDB implementation |

Sources: [cmd/hetty/hetty.go:24-33]()

## Conclusion

Hetty's architecture follows a modular design with clear separation of concerns between components. The core services are coordinated by the Project Service, with each service having specific responsibilities. The MITM proxy intercepts HTTP traffic and applies modifiers for logging and interception. The admin interface provides a user-friendly way to interact with the system through a GraphQL API.

This design allows Hetty to be flexible, maintainable, and extensible, making it a powerful tool for security research and testing.

For more detailed information about specific components, refer to:
- [Projects](#2.1) for project management details
- [HTTP Request Logs](#2.2) for the request logging system
- [HTTP Proxy and MITM](#3.2) for detailed proxy implementation
- [Service Relationships](#3.5) for more about service interactions

---

# Page: Core Concepts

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

# Page: Projects

# Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/api/resolvers.go](pkg/api/resolvers.go)
- [pkg/proj/proj.go](pkg/proj/proj.go)
- [pkg/reqlog/reqlog.go](pkg/reqlog/reqlog.go)
- [pkg/sender/sender.go](pkg/sender/sender.go)
- [tools.go](tools.go)

</details>



This document explains the project system in Hetty HTTP Toolkit. Projects provide an organizational structure that allows users to manage and separate their HTTP testing activities. Each project encapsulates its own settings, request logs, sender requests, and scope rules.

## Project Structure and Purpose

In Hetty, a project serves as a container for organizing related HTTP testing work. Projects allow users to:

- Maintain separate configurations for different testing activities
- Isolate request logs between different testing sessions
- Configure specific interception rules per project
- Define independent scope settings for different targets

A project is represented by the `Project` struct in the codebase:

```mermaid
classDiagram
    class Project {
        ID ulid.ULID
        Name string
        Settings Settings
        isActive bool
    }
    
    class Settings {
        ReqLogBypassOutOfScope bool
        ReqLogOnlyFindInScope bool
        ReqLogSearchExpr filter.Expression
        InterceptRequests bool
        InterceptResponses bool
        InterceptRequestFilter filter.Expression
        InterceptResponseFilter filter.Expression
        SenderOnlyFindInScope bool
        SenderSearchExpr filter.Expression
        ScopeRules []scope.Rule
    }
    
    Project "1" -- "1" Settings : has
```

Sources: [pkg/proj/proj.go:34-40](), [pkg/proj/proj.go:42-60]()

## Project Management

The `proj.Service` provides methods for managing projects:

| Operation | Description | Method |
|-----------|-------------|--------|
| Create Project | Creates a new project with the given name | `CreateProject()` |
| Open Project | Makes an existing project the active project | `OpenProject()` |
| Close Project | Closes the currently active project | `CloseProject()` |
| Delete Project | Permanently removes a project | `DeleteProject()` |

Only one project can be active at a time. When a project is opened, its settings are applied to all relevant services in the system.

```mermaid
stateDiagram-v2
    [*] --> "No Active Project": "Start Hetty"
    "No Active Project" --> "Project Created": "CreateProject()"
    "No Active Project" --> "Project Opened": "OpenProject()"
    "Project Created" --> "Project Opened": "Automatic"
    "Project Opened" --> "No Active Project": "CloseProject()"
    "Project Opened" --> "Project Settings Updated": "Update Settings"
    "Project Settings Updated" --> "Project Opened"
```

Sources: [pkg/proj/proj.go:90-146]()

## Project Settings

Projects in Hetty contain various settings that control system behavior:

### Request Log Settings
- `ReqLogBypassOutOfScope`: When enabled, requests that don't match scope rules are not logged
- `ReqLogOnlyFindInScope`: When enabled, only in-scope requests are shown in the request logs view
- `ReqLogSearchExpr`: Filter expression for searching request logs

### Interception Settings
- `InterceptRequests`: Enables/disables request interception
- `InterceptResponses`: Enables/disables response interception
- `InterceptRequestFilter`: Expression determining which requests to intercept
- `InterceptResponseFilter`: Expression determining which responses to intercept

### Sender Settings
- `SenderOnlyFindInScope`: When enabled, only shows in-scope requests in the sender view
- `SenderSearchExpr`: Filter expression for searching sender requests

### Scope Rules
Rules defining what URLs, headers, and body content is considered "in scope" for the project.

Sources: [pkg/proj/proj.go:42-60]()

## Service Integration

The project system integrates with multiple core services in Hetty:

```mermaid
graph TD
    ProjectService["proj.Service"] --> ReqLogService["reqlog.Service"]
    ProjectService --> InterceptService["intercept.Service"]
    ProjectService --> SenderService["sender.Service"]
    ProjectService --> ScopeService["scope.Scope"]
    ProjectService --> Repository[("Repository")]
    
    ReqLogService --> Repository
    SenderService --> Repository
    
    subgraph "Project Service Role"
        ProjectService -- "Configures settings" --> ReqLogService
        ProjectService -- "Configures settings" --> InterceptService
        ProjectService -- "Configures settings" --> SenderService
        ProjectService -- "Sets rules" --> ScopeService
    end
```

### Request Log Service
When a project is active, HTTP requests and responses that pass through the proxy are logged and associated with that project. The service respects the project's scope settings when determining which requests to log and display.

When a project is opened, the following request log settings are configured:
- The active project ID is set
- The bypass out-of-scope setting is applied
- The find filter is configured with the project's search expression and scope settings

Sources: [pkg/reqlog/reqlog.go:54-61](), [pkg/proj/proj.go:160-166]()

### Sender Service
The sender service allows creating and sending custom HTTP requests, which are associated with the active project. When a project is opened, the sender service is configured with:
- The active project ID
- The find filter with the project's search expression and scope settings

Sources: [pkg/sender/sender.go:33-40](), [pkg/proj/proj.go:177-182]()

### Interception Service
The interception service is configured according to the project's interception settings. When a project is opened, the following settings are applied:
- Request interception enabled/disabled
- Response interception enabled/disabled
- Request and response filter expressions

Sources: [pkg/proj/proj.go:169-174]()

### Scope Service
The scope service uses the project's scope rules to determine whether requests are "in scope." This affects request logging, display filtering, and potentially interception. When a project is opened, its scope rules are applied to the scope service.

Sources: [pkg/proj/proj.go:185]()

## Project Lifecycle

When a project is opened using `OpenProject()`, the following sequence occurs:

1. The project is retrieved from the repository
2. It's set as the active project
3. Request log service is configured with the project's settings
4. Interception service is configured with the project's settings
5. Sender service is configured with the project's settings
6. Scope rules are applied to the scope service

When a project is closed using `CloseProject()`, all services are reset to their default states:

1. The active project ID is cleared
2. Request log settings are reset
3. Interception is disabled
4. Sender settings are reset
5. Scope rules are cleared

Sources: [pkg/proj/proj.go:108-132](), [pkg/proj/proj.go:148-188]()

## GraphQL API Interface

The project system is exposed through a GraphQL API with the following operations:

| Operation | Description | Resolver |
|-----------|-------------|----------|
| `createProject` | Creates a new project | `CreateProject()` |
| `openProject` | Opens an existing project | `OpenProject()` |
| `closeProject` | Closes the active project | `CloseProject()` |
| `deleteProject` | Deletes a project | `DeleteProject()` |
| `activeProject` | Gets the currently active project | `ActiveProject()` |
| `projects` | Lists all projects | `Projects()` |

These resolvers interact with the project service to perform the corresponding operations.

Sources: [pkg/api/resolvers.go:185-236]()

## Project Repository

Projects are stored in a repository that implements the `Repository` interface. This provides persistence for project data and settings. The repository offers methods to:

- Create or update projects
- Retrieve projects by ID
- List all projects
- Delete projects

The specific implementation of the repository depends on the database backend configured for Hetty.

Sources: [pkg/proj/proj.go:100-102](), [pkg/proj/proj.go:140-142](), [pkg/proj/proj.go:152-154](), [pkg/proj/proj.go:196-202]()

---

# Page: HTTP Request Logs

# HTTP Request Logs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin/src/features/reqlog/components/Search.tsx](admin/src/features/reqlog/components/Search.tsx)
- [pkg/api/resolvers.go](pkg/api/resolvers.go)
- [pkg/proxy/intercept/filter.go](pkg/proxy/intercept/filter.go)
- [pkg/reqlog/reqlog.go](pkg/reqlog/reqlog.go)
- [pkg/reqlog/search.go](pkg/reqlog/search.go)
- [pkg/sender/search.go](pkg/sender/search.go)

</details>



HTTP Request Logs is a core component of Hetty that captures, stores, and allows users to search and analyze HTTP requests and responses that pass through the proxy. This system provides a detailed record of all traffic, which is essential for security testing and debugging.

For information about filtering logs based on scope rules, see [Scope and Filtering](#2.3).

For information about intercepting and modifying requests, see [Request Interception](#2.4).

## Overview

The HTTP Request Logging system automatically captures HTTP requests passing through Hetty's proxy, along with their corresponding responses. Each request-response pair is stored in a database and associated with a specific project. The system provides capabilities for:

- Automatic capture of all HTTP traffic
- Detailed recording of request and response data
- Filtering logs based on search criteria
- Project-based organization of request logs
- Scope-based filtering to focus on relevant traffic

```mermaid
flowchart TB
    subgraph "HTTP Request Logging Flow"
        Browser["Browser/Client"]
        Proxy["MITM Proxy"]
        ReqMod["RequestModifier"]
        ResMod["ResponseModifier"]
        Target["Target Server"]
        Repo["Repository"]
        
        Browser -->|"HTTP Request"| Proxy
        Proxy -->|"Apply Modifiers"| ReqMod
        ReqMod -->|"Store Request"| Repo
        ReqMod -->|"Forward Request"| Target
        Target -->|"HTTP Response"| ResMod
        ResMod -->|"Store Response"| Repo
        ResMod -->|"Return Response"| Browser
    end
```

Sources: [pkg/reqlog/reqlog.go:112-188](), [pkg/reqlog/reqlog.go:190-230]()

## Data Model

The request logging system uses two primary data structures: `RequestLog` and `ResponseLog`. These structures store all the relevant information about HTTP requests and responses.

```mermaid
classDiagram
    class RequestLog {
        ID: ulid.ULID
        ProjectID: ulid.ULID
        URL: *url.URL
        Method: string
        Proto: string
        Header: http.Header
        Body: []byte
        Response: *ResponseLog
    }
    
    class ResponseLog {
        Proto: string
        StatusCode: int
        Status: string
        Header: http.Header
        Body: []byte
    }
    
    RequestLog "1" --> "0..1" ResponseLog: has
```

Sources: [pkg/reqlog/reqlog.go:33-52]()

### RequestLog Fields

| Field | Type | Description |
|-------|------|-------------|
| ID | ulid.ULID | Unique identifier for the request log |
| ProjectID | ulid.ULID | Project identifier the log belongs to |
| URL | *url.URL | Requested URL |
| Method | string | HTTP method (GET, POST, etc.) |
| Proto | string | HTTP protocol version |
| Header | http.Header | Request headers |
| Body | []byte | Request body |
| Response | *ResponseLog | Pointer to response log (if available) |

### ResponseLog Fields

| Field | Type | Description |
|-------|------|-------------|
| Proto | string | HTTP protocol version |
| StatusCode | int | HTTP status code |
| Status | string | Status line text |
| Header | http.Header | Response headers |
| Body | []byte | Response body |

Sources: [pkg/reqlog/reqlog.go:33-52]()

## Request Logging Service

The central component of the request logging system is the `Service` struct, which provides methods for storing and retrieving HTTP request logs.

```mermaid
classDiagram
    class Service {
        bypassOutOfScopeRequests: bool
        findReqsFilter: FindRequestsFilter
        activeProjectID: ulid.ULID
        scope: *scope.Scope
        repo: Repository
        logger: log.Logger
        
        FindRequests(ctx): []RequestLog
        FindRequestLogByID(ctx, id): RequestLog
        ClearRequests(ctx, projectID): error
        RequestModifier(): RequestModifyFunc
        ResponseModifier(): ResponseModifyFunc
        SetActiveProjectID(id): void
        SetFindReqsFilter(filter): void
        SetBypassOutOfScopeRequests(bypass): void
    }
    
    class FindRequestsFilter {
        ProjectID: ulid.ULID
        OnlyInScope: bool
        SearchExpr: filter.Expression
    }
    
    class Repository {
        <<interface>>
        FindRequestLogs(ctx, filter, scope): []RequestLog
        FindRequestLogByID(ctx, projectID, id): RequestLog
        StoreRequestLog(ctx, reqLog): error
        StoreResponseLog(ctx, projectID, reqLogID, resLog): error
        ClearRequestLogs(ctx, projectID): error
    }
    
    Service --> FindRequestsFilter: uses
    Service --> Repository: uses
```

Sources: [pkg/reqlog/reqlog.go:54-74](), [pkg/reqlog/reqlog.go:76-245]()

### Key Components

1. **Service**: The main component that provides methods for storing and querying request logs
2. **FindRequestsFilter**: Defines filtering criteria for retrieving request logs
3. **Repository**: Interface for storage operations (implemented by database providers)

## Logging Process

### Request Logging Flow

The request logging process involves two key middleware functions:

1. **RequestModifier**: Captures and logs HTTP requests
2. **ResponseModifier**: Captures and logs HTTP responses

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Proxy as "MITM Proxy"
    participant ReqMod as "RequestModifier"
    participant Target as "Target Server"
    participant ResMod as "ResponseModifier"
    participant Repository as "Repository"
    
    Client->>Proxy: HTTP Request
    Proxy->>ReqMod: Apply Modifier
    
    alt No Active Project
        ReqMod-->>Proxy: Bypass Logging
    else Out of Scope Request (if bypass enabled)
        ReqMod-->>Proxy: Bypass Logging
    else Normal Case
        ReqMod->>Repository: Store Request Log
        ReqMod->>Proxy: Add Request ID to context
    end
    
    Proxy->>Target: Forward Request
    Target->>Proxy: HTTP Response
    Proxy->>ResMod: Apply Modifier
    
    alt Request Logging was Bypassed
        ResMod-->>Proxy: Skip Response Logging
    else Normal Case
        ResMod->>Repository: Store Response Log
    end
    
    Proxy->>Client: Return Response
```

Sources: [pkg/reqlog/reqlog.go:112-188](), [pkg/reqlog/reqlog.go:190-230]()

### RequestModifier Function

The `RequestModifier` function:

1. Makes a clone of the incoming request
2. Reads and preserves the request body
3. Checks if request logging should be bypassed (no active project or out-of-scope request)
4. Creates a `RequestLog` structure with request details
5. Stores the request log in the repository
6. Adds the request log ID to the request context for later reference

Sources: [pkg/reqlog/reqlog.go:112-188]()

### ResponseModifier Function

The `ResponseModifier` function:

1. Checks if request logging was bypassed for this request
2. Retrieves the request log ID from the request context
3. Makes a clone of the response
4. Reads and preserves the response body
5. Asynchronously stores the response log in the repository

Sources: [pkg/reqlog/reqlog.go:190-230]()

## Filtering and Searching

The request logging system provides comprehensive filtering and searching capabilities.

```mermaid
flowchart TB
    subgraph "Request Log Filtering System"
        Filter["FindRequestsFilter"]
        SearchExpr["filter.Expression"]
        Scope["scope.Scope"]
        Service["reqlog.Service"]
        Repo["Repository"]
        
        Filter -->|"contains"| SearchExpr
        Filter -->|"has flag"| OnlyInScope["OnlyInScope bool"]
        Service -->|"uses"| Filter
        Service -->|"uses"| Scope
        Service -->|"queries"| Repo
        Repo -->|"applies"| Filter
        Repo -->|"applies"| Scope
    end
```

Sources: [pkg/reqlog/reqlog.go:63-67](), [pkg/reqlog/search.go]()

### Search Expressions

The system supports complex search expressions through the `filter.Expression` interface. Search expressions can match against various aspects of requests and responses:

1. **Request fields**: URL, method, protocol, body, headers
2. **Response fields**: Status code, protocol, body, headers
3. **Metadata**: Request ID, timestamp

Search expressions support the following operators:

- Equality: `==`, `!=`, `>`, `<`, `>=`, `<=`
- Logical: `AND`, `OR`, `NOT`
- Regular expressions: `=~`, `!~`

Sources: [pkg/reqlog/search.go:15-27](), [pkg/reqlog/search.go:38-227]()

### Scope-based Filtering

Requests can be filtered based on scope rules, which define patterns that determine what traffic is relevant. The service supports:

1. **OnlyInScope**: Filter to show only requests matching scope rules
2. **BypassOutOfScopeRequests**: Option to not log requests that don't match scope rules

Sources: [pkg/reqlog/reqlog.go:63-67](), [pkg/reqlog/search.go:229-274]()

### UI Components

The frontend provides a search component that allows users to:

1. Enter search expressions
2. Toggle scope-based filtering
3. Submit search queries through GraphQL

```mermaid
flowchart TB
    subgraph "Search UI Flow"
        SearchBox["Search Input Box"]
        FilterToggle["Filter Options Toggle"]
        ScopeCheckbox["Only in-scope Checkbox"]
        GraphQL["GraphQL API"]
        Backend["Backend Services"]
        
        SearchBox -->|"submit search"| GraphQL
        FilterToggle -->|"toggle"| ScopeCheckbox
        ScopeCheckbox -->|"change"| GraphQL
        GraphQL -->|"setHttpRequestLogFilter"| Backend
        Backend -->|"apply filter"| Results["Filtered Results"]
    end
```

Sources: [admin/src/features/reqlog/components/Search.tsx]()

## Integration with Projects

Request logs are organized by projects, which allows users to separate logs for different testing sessions or applications.

```mermaid
flowchart TB
    subgraph "Project Integration"
        Project["Project"]
        Settings["Project Settings"]
        Scope["Scope Rules"]
        ReqLogs["HTTP Request Logs"]
        
        Project -->|"has"| Settings
        Project -->|"configures"| Scope
        Project -->|"contains"| ReqLogs
        Settings -->|"affects"| ReqLogs
        Scope -->|"filters"| ReqLogs
    end
```

Key aspects of project integration:

1. Each request log has a ProjectID field that links it to a specific project
2. The request logging service tracks the active project ID
3. Requests are only logged when there's an active project
4. Project settings can affect how requests are logged (e.g., scope rules)

Sources: [pkg/reqlog/reqlog.go:33-44](), [pkg/reqlog/reqlog.go:134-156]()

## API Integration

The request logging system is exposed through a GraphQL API, which provides methods for:

1. Querying request logs
2. Setting filters
3. Clearing logs

```mermaid
flowchart TB
    subgraph "GraphQL API Integration"
        Client["GraphQL Client"]
        Resolvers["API Resolvers"]
        Service["reqlog.Service"]
        
        Client -->|"httpRequestLogs query"| Resolvers
        Client -->|"httpRequestLog(id) query"| Resolvers
        Client -->|"setHttpRequestLogFilter mutation"| Resolvers
        Client -->|"clearHttpRequestLog mutation"| Resolvers
        
        Resolvers -->|"FindRequests"| Service
        Resolvers -->|"FindRequestLogByID"| Service
        Resolvers -->|"SetFindReqsFilter"| Service
        Resolvers -->|"ClearRequests"| Service
    end
```

Sources: [pkg/api/resolvers.go:57-183](), [pkg/api/resolvers.go:332-353](), [pkg/api/resolvers.go:270-284]()

### GraphQL Resolvers

The API provides the following GraphQL operations for request logs:

| Operation | Function | Description |
|-----------|----------|-------------|
| `httpRequestLogs` | Query | Retrieve a list of request logs |
| `httpRequestLog(id)` | Query | Retrieve a specific request log by ID |
| `httpRequestLogFilter` | Query | Get the current request log filter |
| `setHttpRequestLogFilter` | Mutation | Set a new request log filter |
| `clearHttpRequestLog` | Mutation | Clear all request logs for the active project |

Sources: [pkg/api/resolvers.go:57-183](), [pkg/api/resolvers.go:332-353](), [pkg/api/resolvers.go:270-284]()

## Summary

The HTTP Request Logs system in Hetty provides comprehensive functionality for capturing, storing, and analyzing HTTP traffic. Its key features include:

1. Automatic logging of requests and responses
2. Detailed recording of all aspects of HTTP communication
3. Flexible filtering and searching
4. Project-based organization
5. Integration with the GraphQL API and frontend

This system forms the foundation for many of Hetty's capabilities, providing the raw data needed for security testing and analysis.

---

# Page: Scope and Filtering

# Scope and Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin/src/features/reqlog/components/Search.tsx](admin/src/features/reqlog/components/Search.tsx)
- [pkg/api/resolvers.go](pkg/api/resolvers.go)
- [pkg/proxy/intercept/filter.go](pkg/proxy/intercept/filter.go)
- [pkg/reqlog/repo.go](pkg/reqlog/repo.go)
- [pkg/reqlog/reqlog.go](pkg/reqlog/reqlog.go)
- [pkg/reqlog/search.go](pkg/reqlog/search.go)
- [pkg/scope/scope.go](pkg/scope/scope.go)
- [pkg/sender/search.go](pkg/sender/search.go)

</details>



This document explains the scope and filtering systems in Hetty HTTP Toolkit. These features allow users to define which HTTP requests are relevant to their current project (scope) and provide powerful ways to search and filter HTTP traffic (filtering). For information about intercepting requests, see [Request Interception](#2.4).

## 1. Overview

Hetty provides two complementary mechanisms for controlling which HTTP requests are displayed, processed, or logged:

1. **Scope**: Defines rules to determine whether requests are considered "in-scope" for a project
2. **Filtering**: Allows searching and filtering of captured requests based on various criteria

These systems are crucial for focusing on relevant traffic when working with large volumes of HTTP requests, especially during security testing or API exploration.

```mermaid
graph LR
    subgraph "User Interface"
        UI["Search UI"]
        ScopeUI["Scope Rules UI"]
    end

    subgraph "Core Systems"
        ScopeSystem["Scope System"]
        FilterSystem["Filter System"]
        RequestLog["Request Logger"]
    end

    ScopeUI -->|"Sets Rules"| ScopeSystem
    ScopeSystem -->|"Defines In-Scope"| RequestLog
    UI -->|"Sets Filters"| FilterSystem
    FilterSystem -->|"Queries"| RequestLog

    RequestLog -->|"Apply Scope/Filters"| Results["Filtered Results"]
    Results --> UI
```

Sources: [pkg/scope/scope.go:11-40](), [pkg/reqlog/reqlog.go:63-68](), [admin/src/features/reqlog/components/Search.tsx:26-51]()

## 2. Scope System

### 2.1 Purpose and Components

The scope system determines which HTTP requests are considered relevant to the current project. It serves several important functions:

- Limits which requests are logged and displayed
- Can be used to filter request logs to only show in-scope requests
- Controls which requests are intercepted (when configured)

The core component is the `Scope` struct which maintains a set of rules and provides methods to match HTTP requests against these rules.

```mermaid
classDiagram
    class Scope {
        -rules []Rule
        -mu sync.RWMutex
        +Rules() []Rule
        +SetRules(rules []Rule)
        +Match(req *http.Request, body []byte) bool
    }
    
    class Rule {
        +URL *regexp.Regexp
        +Header Header
        +Body *regexp.Regexp
        +Match(req *http.Request, body []byte) bool
    }
    
    class Header {
        +Key *regexp.Regexp
        +Value *regexp.Regexp
    }
    
    Scope --> "0..*" Rule : contains
    Rule --> "1" Header : has
```

Sources: [pkg/scope/scope.go:11-25]()

### 2.2 Scope Rules

Each scope rule consists of:

1. **URL Pattern**: A regular expression to match against request URLs
2. **Header Pattern**: Regular expressions to match against header keys and values
3. **Body Pattern**: A regular expression to match against the request body

A request is considered in-scope if it matches any of the defined scope rules. Each rule component is optional - a rule can specify any combination of URL, header, and body patterns.

```mermaid
graph TD
    subgraph "HTTP Request"
        URL["URL: example.com/api/v1"]
        Headers["Headers: 
          Content-Type: application/json
          Authorization: Bearer xyz"]
        Body["Body: {\"key\":\"value\"}"]
    end

    subgraph "Scope Rule"
        URLPattern["URL Pattern: .*\\/api\\/.*"]
        HeaderPattern["Header Pattern:
          Key: Authorization
          Value: Bearer.*"]
        BodyPattern["Body Pattern: .*key.*"]
    end

    URL -->|"Match Against"| URLPattern
    Headers -->|"Match Against"| HeaderPattern
    Body -->|"Match Against"| BodyPattern
    
    URLPattern -->|"If Any Match"| InScope["Request is In-Scope"]
    HeaderPattern -->|"If Any Match"| InScope
    BodyPattern -->|"If Any Match"| InScope
```

Sources: [pkg/scope/scope.go:40-97]()

### 2.3 How Scope Matching Works

When determining if a request is in-scope, Hetty evaluates each rule against the request:

1. If the URL regexp matches the request URL, the request is in-scope
2. If the header key/value regexps match any request header, the request is in-scope
3. If the body regexp matches the request body, the request is in-scope

For header matching:
- If only a key pattern is specified, matching any header key is sufficient
- If only a value pattern is specified, matching any header value is sufficient
- If both key and value patterns are specified, both must match the same header

This implementation is found in the `Match` method of the `Rule` struct:

Sources: [pkg/scope/scope.go:54-97]()

## 3. Filtering System

### 3.1 Filter Expression Language

Hetty implements a powerful expression-based filter language for searching through request logs. This allows users to create complex queries to find specific requests.

The filter language supports:

| Expression Type | Example | Description |
|----------------|---------|-------------|
| String Literals | `"api"` | Simple text search |
| Key-Value Pairs | `req.method == "POST"` | Match specific fields |
| Logical Operators | `req.url =~ "api" && res.statusCode == "200"` | Combine expressions |
| Regular Expressions | `req.body =~ "password.*"` | Pattern matching |
| Negation | `!(req.method == "GET")` | Inverse matching |

Available search fields include:

| Field | Description |
|-------|-------------|
| `req.id` | Request ID |
| `req.proto` | HTTP protocol version |
| `req.url` | Request URL |
| `req.method` | HTTP method (GET, POST, etc.) |
| `req.body` | Request body content |
| `req.headers` | Request headers |
| `res.proto` | Response protocol version |
| `res.statusCode` | HTTP status code |
| `res.statusReason` | Status reason phrase |
| `res.body` | Response body content |
| `res.headers` | Response headers |

Sources: [pkg/reqlog/search.go:15-34](), [pkg/reqlog/search.go:39-227]()

### 3.2 Request Log Filtering

Request logs can be filtered by:

1. **Search Expression**: A query using the filter expression language
2. **Scope**: An option to show only in-scope requests

The `FindRequestsFilter` struct holds these filtering criteria:

```go
type FindRequestsFilter struct {
    ProjectID   ulid.ULID
    OnlyInScope bool
    SearchExpr  filter.Expression
}
```

When a filter is applied:
1. The repository layer filters requests based on these criteria
2. Only requests matching both the scope (if enabled) and search expression are returned

Sources: [pkg/reqlog/reqlog.go:63-68](), [pkg/reqlog/search.go:38-227]()

### 3.3 Filter Implementation

The filtering system is implemented as a matching process against expressions. The main components are:

```mermaid
flowchart TD
    subgraph "Filter System"
        Expression["filter.Expression"]
        PrefixExpr["PrefixExpression (NOT)"]
        InfixExpr["InfixExpression (AND, OR, ==, !=, etc.)"]
        StringLiteral["StringLiteral"]
        RegexpLiteral["RegexpLiteral"]
    end

    subgraph "Request Matching"
        MatchFunc["Matches() Method"]
        MatchPrefixFunc["matchPrefixExpr()"]
        MatchInfixFunc["matchInfixExpr()"]
        MatchStringFunc["matchStringLiteral()"]
    end

    Expression -->|"Type Switch"| MatchFunc
    MatchFunc -->|"NOT Expression"| MatchPrefixFunc
    MatchFunc -->|"Binary Expression"| MatchInfixFunc
    MatchFunc -->|"String Search"| MatchStringFunc
    
    PrefixExpr --- MatchPrefixFunc
    InfixExpr --- MatchInfixFunc
    StringLiteral --- MatchStringFunc
    RegexpLiteral -->|"Used in"| MatchInfixFunc
```

The matching process recursively evaluates complex expressions, ultimately comparing values from the request against the filter criteria.

Sources: [pkg/reqlog/search.go:38-227](), [pkg/sender/search.go:32-267]()

## 4. Integration with Other Components

### 4.1 Request Logging and Scope

The Request Logging service uses scope to determine which requests should be logged:

1. When a request passes through the proxy, the `RequestModifier` checks if the request is in-scope
2. If `bypassOutOfScopeRequests` is enabled and the request doesn't match any scope rules, logging is bypassed
3. Otherwise, the request is logged to the database

```mermaid
sequenceDiagram
    participant Proxy as "HTTP Proxy"
    participant ReqLog as "RequestLogService"
    participant Scope as "Scope System"
    participant DB as "Database"
    
    Proxy->>ReqLog: RequestModifier(req)
    
    alt No Active Project
        ReqLog-->>Proxy: Bypass Logging
    else Has Active Project
        alt bypassOutOfScopeRequests Enabled
            ReqLog->>Scope: Match(req, body)
            
            alt Not In Scope
                Scope-->>ReqLog: false
                ReqLog-->>Proxy: Bypass Logging
            else In Scope
                Scope-->>ReqLog: true
                ReqLog->>DB: StoreRequestLog(req)
                ReqLog-->>Proxy: Continue
            end
        else Bypass Disabled
            ReqLog->>DB: StoreRequestLog(req)
            ReqLog-->>Proxy: Continue
        end
    end
```

Sources: [pkg/reqlog/reqlog.go:112-188]()

### 4.2 Request Interception and Filtering

The Intercept service also uses filters to determine which requests and responses should be intercepted:

1. The `InterceptSettings` contains filter expressions for requests and responses
2. When a request or response passes through the proxy, it's checked against these filters
3. Only matching items are intercepted for inspection or modification

The filter criteria can be updated through the GraphQL API:

Sources: [pkg/proxy/intercept/filter.go:70-145](), [pkg/api/resolvers.go:633-682]()

## 5. User Interface for Filtering

The Hetty admin interface provides a search component that allows users to:

1. Enter search expressions
2. Toggle the "Only show in-scope requests" option
3. Apply filters to the request logs

```mermaid
sequenceDiagram
    participant UI as "Search UI"
    participant GraphQL as "GraphQL API"
    participant ReqLog as "RequestLogService"
    participant Scope as "Scope System"
    participant DB as "Database"
    
    UI->>GraphQL: HttpRequestLogFilter Query
    GraphQL->>ReqLog: FindReqsFilter()
    ReqLog-->>GraphQL: Current Filter
    GraphQL-->>UI: Current Filter
    
    UI->>GraphQL: SetHttpRequestLogFilter Mutation
    GraphQL->>ReqLog: SetFindReqsFilter(filter)
    ReqLog->>DB: Find Requests with Filter
    
    alt OnlyInScope Enabled
        ReqLog->>Scope: MatchScope(reqLog)
        Scope-->>ReqLog: Match Result
    end
    
    ReqLog-->>GraphQL: Filtered Results
    GraphQL-->>UI: Filtered Results
```

Sources: [admin/src/features/reqlog/components/Search.tsx:26-51](), [pkg/api/resolvers.go:332-353]()

## 6. Best Practices

When working with scope and filtering in Hetty:

1. **Define specific scope rules**: Use precise regular expressions to focus on relevant traffic
2. **Use the filter language effectively**: Combine operators to create powerful search queries
3. **Enable "Only in-scope" option**: When working with large amounts of traffic, limit to in-scope requests
4. **Use filtering for analysis**: Create filters to identify interesting patterns in traffic

By effectively using scope and filtering, you can focus on the most relevant HTTP traffic for your security testing or API analysis needs.

---

# Page: Request Interception

# Request Interception

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.golangci.yml](.golangci.yml)
- [cmd/hetty/cert.go](cmd/hetty/cert.go)
- [pkg/api/resolvers.go](pkg/api/resolvers.go)
- [pkg/chrome/chrome.go](pkg/chrome/chrome.go)
- [pkg/proxy/cert.go](pkg/proxy/cert.go)
- [pkg/proxy/proxy.go](pkg/proxy/proxy.go)
- [pkg/reqlog/reqlog.go](pkg/reqlog/reqlog.go)

</details>



Request interception is a core feature of Hetty that allows users to inspect, modify, or cancel HTTP requests and responses as they pass through the proxy. This functionality is essential for security testing, debugging, and analyzing web applications.

For information about viewing HTTP request logs without modification, see [HTTP Request Logs](#2.2). For information about sending custom HTTP requests, see [Request Sender](#4.3).

## How Request Interception Works

Hetty implements request interception using a Man-in-the-Middle (MITM) proxy approach. When interception is enabled, HTTP requests and responses are held in a queue, allowing the user to inspect and modify them through the admin interface before they continue to their destination.

```mermaid
flowchart TD
    subgraph "Client"
        browser["Browser"]
    end
    
    subgraph "Hetty Proxy"
        proxy["MITM Proxy"]
        intercept["Intercept Service"]
        reqlog["Request Logger"]
        db[(Database)]
    end
    
    subgraph "Target"
        server["Web Server"]
    end
    
    browser -- "1. HTTP Request" --> proxy
    proxy -- "2. Intercept if enabled" --> intercept
    intercept -- "3. Store" --> db
    proxy -- "6. Forward modified request" --> server
    server -- "7. HTTP Response" --> proxy
    proxy -- "8. Intercept if enabled" --> intercept
    intercept -- "9. Store" --> db
    proxy -- "12. Forward modified response" --> browser
    proxy -- "Log all traffic" --> reqlog
    reqlog -- "Store" --> db
    
    subgraph "Admin UI"
        ui["Web Interface"]
    end
    
    ui -- "4. View request" --> intercept
    ui -- "5. Modify & forward" --> intercept
    ui -- "10. View response" --> intercept
    ui -- "11. Modify & forward" --> intercept
```

Sources: [pkg/proxy/proxy.go:29-47](), [pkg/proxy/intercept/intercept.go]()

## Intercepting HTTP Traffic

### HTTPS Interception

To intercept HTTPS traffic, Hetty needs to break the TLS encryption between the client and the server. This is achieved by:

1. Generating a CA certificate for Hetty
2. Installing this certificate in the client's trust store
3. Dynamically generating certificates for HTTPS sites on-the-fly

When a client connects to an HTTPS site through Hetty, the proxy:
1. Receives the TLS connection via HTTP CONNECT method
2. Hijacks the connection
3. Creates a certificate for the requested domain signed by Hetty's CA
4. Establishes a TLS connection with the client using this certificate
5. Opens a separate connection to the actual server

```mermaid
sequenceDiagram
    participant Browser as "Browser"
    participant HettyProxy as "Hetty Proxy"
    participant Server as "Web Server"
    
    Browser->>HettyProxy: CONNECT example.com:443
    Note over HettyProxy: Connection hijacked
    HettyProxy->>Browser: HTTP 200 OK
    
    Note over HettyProxy: Generate certificate for example.com
    
    Browser->>HettyProxy: TLS ClientHello (SNI: example.com)
    HettyProxy->>Browser: TLS ServerHello (with generated cert)
    
    Note over Browser,HettyProxy: TLS handshake completes
    
    Browser->>HettyProxy: HTTPS Request (decrypted)
    
    Note over HettyProxy: Request interception happens here
    
    HettyProxy->>Server: New TLS connection
    HettyProxy->>Server: HTTPS Request (re-encrypted)
    Server->>HettyProxy: HTTPS Response
    
    Note over HettyProxy: Response interception happens here
    
    HettyProxy->>Browser: HTTPS Response (decrypted)
```

Sources: [pkg/proxy/cert.go:29-63](), [pkg/proxy/proxy.go:176-221]()

### Certificate Management

Hetty provides commands to easily install and uninstall its CA certificate into the system trust store:

```bash
# Install certificate
hetty cert install

# Install to Firefox and Java trust stores as well
hetty cert install --firefox --java
```

Sources: [cmd/hetty/cert.go:13-212]()

## Request Interception Settings

Users can configure interception settings in the project settings:

| Setting | Description |
| ------- | ----------- |
| Request interception | Toggle to enable/disable interception of requests |
| Response interception | Toggle to enable/disable interception of responses |
| Request filter | Filter expression to determine which requests should be intercepted |
| Response filter | Filter expression to determine which responses should be intercepted |

The filter expressions use a special syntax for matching attributes of HTTP requests/responses. For example:
- `method = "POST"` - intercept only POST requests
- `status >= 400` - intercept responses with status code ≥ 400
- `header["Content-Type"] contains "json"` - intercept requests/responses with JSON content

Sources: [pkg/api/resolvers.go:632-682]()

## Interception Workflow

### Request Interception Flow

When a request is intercepted, the following process occurs:

```mermaid
sequenceDiagram
    participant User as "User/Browser"
    participant Proxy as "MITM Proxy"
    participant Intercept as "Intercept Service"
    participant UI as "Admin UI"
    participant DB as "Database"
    participant Target as "Target Website"
    
    User->>Proxy: HTTP(S) Request
    
    alt Request Interception Enabled
        Proxy->>Intercept: Check if request matches filter
        
        alt Request matches filter
            Intercept->>DB: Store Intercepted Request
            Proxy->>Intercept: Suspend request processing
            
            Note over Intercept,UI: Request waiting for user action
            
            UI->>Intercept: Fetch intercepted requests
            UI->>User: Display intercepted request
            
            User->>UI: Modify request or forward as-is
            UI->>Intercept: ModifyRequest() or Forward()
            
            alt User modified request
                Intercept->>Proxy: Resume with modified request
            else User forwarded as-is
                Intercept->>Proxy: Resume with original request
            else User cancelled request
                Intercept->>Proxy: Cancel request
                Proxy->>User: Return error response
                Note over Proxy,Target: Request processing stops here
            end
        end
    end
    
    Proxy->>Target: Forward HTTP(S) Request
```

Sources: [pkg/api/resolvers.go:524-586](), [pkg/proxy/proxy.go:142-150]()

### Response Interception Flow

Similarly, when a response is intercepted:

```mermaid
sequenceDiagram
    participant Target as "Target Website"
    participant Proxy as "MITM Proxy"
    participant Intercept as "Intercept Service"
    participant UI as "Admin UI"
    participant DB as "Database"
    participant User as "User/Browser"
    
    Target->>Proxy: HTTP(S) Response
    
    alt Response Interception Enabled
        Proxy->>Intercept: Check if response matches filter
        
        alt Response matches filter
            Intercept->>DB: Store Intercepted Response
            Proxy->>Intercept: Suspend response processing
            
            Note over Intercept,UI: Response waiting for user action
            
            UI->>Intercept: Fetch intercepted responses
            UI->>User: Display intercepted response
            
            User->>UI: Modify response or forward as-is
            UI->>Intercept: ModifyResponse() or Forward()
            
            alt User modified response
                Intercept->>Proxy: Resume with modified response
            else User forwarded as-is
                Intercept->>Proxy: Resume with original response
            else User cancelled response
                Intercept->>Proxy: Cancel response
                Proxy->>User: Return error response
                Note over Proxy,User: Response processing stops here
            end
        end
    end
    
    Proxy->>User: Forward HTTP(S) Response
```

Sources: [pkg/api/resolvers.go:588-630](), [pkg/proxy/proxy.go:152-164]()

## Implementation Details

### System Components

```mermaid
classDiagram
    class Proxy {
        +ServeHTTP(w, r)
        +UseRequestModifier(fn...)
        +UseResponseModifier(fn...)
    }
    
    class CertConfig {
        +TLSConfig()
        +cert(hostname)
    }
    
    class InterceptService {
        +Items()
        +ItemByID(id)
        +ModifyRequest(id, req, modifyResponse)
        +CancelRequest(id)
        +ModifyResponse(requestID, res)
        +CancelResponse(requestID)
    }
    
    class RequestModifyMiddleware {
        <<function>>
        +RequestModifyFunc
    }
    
    class ResponseModifyMiddleware {
        <<function>>
        +ResponseModifyFunc
    }
    
    class ProjectService {
        +UpdateInterceptSettings(ctx, settings)
    }
    
    Proxy --> CertConfig: uses
    Proxy --> RequestModifyMiddleware: registers
    Proxy --> ResponseModifyMiddleware: registers
    InterceptService --> RequestModifyMiddleware: provides
    InterceptService --> ResponseModifyMiddleware: provides
    ProjectService --> InterceptService: configures
```

Sources: [pkg/proxy/proxy.go:31-39](), [pkg/proxy/cert.go:29-34](), [pkg/api/resolvers.go:42-47]()

### Request and Response Modification

The interception service integrates with the proxy through middleware functions:

1. The proxy uses middleware chains for both requests and responses
2. Middleware functions can modify, log, or intercept the traffic
3. The interception service provides middleware that:
   - Checks if interception is enabled for the current project
   - Evaluates filter expressions against requests/responses
   - Stores matching items for the user to view and modify
   - Suspends the processing until the user takes action

Sources: [pkg/proxy/proxy.go:105-164](), [pkg/reqlog/reqlog.go:112-230]()

### GraphQL API for Interception

The admin UI interacts with the interception service through GraphQL queries and mutations:

| Operation | Description |
| --------- | ----------- |
| `interceptedRequests` | Query to retrieve all currently intercepted requests |
| `interceptedRequest(id)` | Query to retrieve a specific intercepted request by ID |
| `modifyRequest` | Mutation to modify an intercepted request |
| `cancelRequest` | Mutation to cancel an intercepted request |
| `modifyResponse` | Mutation to modify an intercepted response |
| `cancelResponse` | Mutation to cancel an intercepted response |
| `updateInterceptSettings` | Mutation to update interception settings |

Sources: [pkg/api/resolvers.go:524-682]()

## Practical Usage

When request or response interception is enabled, Hetty's admin interface will show intercepted items in the "Intercepted" section. Users can:

1. View the details of the intercepted request/response
2. Edit the method, URL, headers, and body
3. Forward the request/response (with or without modifications)
4. Cancel the request/response
5. Use the interception to test applications for security vulnerabilities by modifying parameters, headers, or payloads

Remember that while interception is extremely useful for testing, it introduces latency in the communication. It's recommended to use specific filters to intercept only the traffic you need to analyze rather than intercepting all traffic.

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.golangci.yml](.golangci.yml)
- [cmd/hetty/cert.go](cmd/hetty/cert.go)
- [cmd/hetty/hetty.go](cmd/hetty/hetty.go)
- [cmd/hetty/main.go](cmd/hetty/main.go)
- [pkg/chrome/chrome.go](pkg/chrome/chrome.go)
- [pkg/proxy/cert.go](pkg/proxy/cert.go)
- [pkg/proxy/proxy.go](pkg/proxy/proxy.go)

</details>



This document provides a detailed explanation of the technical architecture that powers Hetty HTTP toolkit. It covers the core components, their interactions, and the underlying design principles. For an overview of Hetty's architecture at a higher level, see [Architecture Overview](#1.2). For information about specific components like the HTTP proxy implementation or database storage, see the respective sub-pages ([HTTP Proxy and MITM](#3.2), [Database and Storage](#3.3)).

## Core Architecture Overview

Hetty follows a service-oriented architecture with clear separation of concerns. The system is built around several key components that work together to provide HTTP interception, logging, and modification capabilities.

```mermaid
graph TD
    subgraph "Initialization"
        Main["Main (cmd/hetty)"] --> Config["Configuration Parsing"]
        Config --> CertConfig["Certificate Management"]
        Config --> DBSetup["Database Setup"]
        Config --> Services["Core Services Initialization"]
    end

    subgraph "Core Components"
        Services --> ProjectService["Project Service"]
        Services --> ReqLogService["Request Log Service"]
        Services --> InterceptService["Intercept Service"]
        Services --> SenderService["Sender Service"]
        Services --> ScopeService["Scope Service"]
    end

    subgraph "HTTP Components"
        Main --> Server["HTTP Server"]
        Server --> AdminUI["Admin UI Handler"]
        Server --> GraphQL["GraphQL API Handler"]
        Server --> Proxy["MITM Proxy Handler"]
    end

    subgraph "Storage"
        DBSetup --> BoltDB["BoltDB"]
        ProjectService --> BoltDB
        ReqLogService --> BoltDB
        SenderService --> BoltDB
    end

    Proxy --> ReqLogService
    Proxy --> InterceptService
    GraphQL --> ProjectService
    GraphQL --> ReqLogService
    GraphQL --> InterceptService
    GraphQL --> SenderService
```

Sources:
- [cmd/hetty/main.go:15-35]()
- [cmd/hetty/hetty.go:112-302]()

## Initialization Flow

The initialization process in Hetty follows a clear sequence to set up all necessary components before serving requests.

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Hetty as "HettyCommand.Exec()"
    participant CA as "Certificate Management"
    participant DB as "Database"
    participant Services as "Core Services"
    participant HTTP as "HTTP Server"
    participant Chrome as "Chrome Launch (optional)"

    Main->>Hetty: Parse command line arguments
    Main->>Hetty: Initialize logger
    Main->>Hetty: Run command

    Hetty->>CA: LoadOrCreateCA()
    CA-->>Hetty: CA certificate and key

    Hetty->>DB: OpenDatabase()
    DB-->>Hetty: Database connection

    Hetty->>Services: Initialize services (reqlog, intercept, sender, proj)
    
    Hetty->>HTTP: Setup routes (admin UI, GraphQL API, proxy)
    
    Hetty->>HTTP: Start HTTP server
    
    alt Chrome flag enabled
        Hetty->>Chrome: Launch Chrome with proxy settings
    end
    
    Hetty->>Hetty: Wait for interrupt signal
    Hetty->>HTTP: Shutdown HTTP server
```

Sources:
- [cmd/hetty/main.go:15-35]()
- [cmd/hetty/hetty.go:112-302]()
- [pkg/proxy/cert.go:65-138]()

## Component Architecture

### Command Structure

Hetty uses a command-line interface built with the `ffcli` package. The main command is structured as follows:

| Command | Subcommands | Purpose |
|---------|-------------|---------|
| `hetty` | `cert`      | Main application command that runs the HTTP server with MITM proxy |
| `cert`  | `install`, `uninstall` | Certificate management commands |

Sources:
- [cmd/hetty/hetty.go:80-110]()
- [cmd/hetty/cert.go:83-212]()

### HTTP Server and Routing

Hetty runs a single HTTP server that handles multiple functionalities based on the requested URL and host header.

```mermaid
graph TD
    subgraph "HTTP Server"
        Router["Mux Router"]
        
        Router --> AdminRouter["Admin Router<br>(Matcher: hetty.proxy, localhost:port)"]
        Router --> ProxyHandler["Proxy Handler<br>(Default/Fallback)"]
        
        AdminRouter --> GraphQLHandler["GraphQL API Handler<br>(/api/graphql/)"]
        AdminRouter --> AdminUIHandler["Admin UI Handler<br>(File Server)"]
    end

    subgraph "Request Flow"
        BrowserReq["Browser Request"]
        AdminReq["Admin Interface Request"]
        
        BrowserReq --> Router
        AdminReq --> Router
    end
```

The router uses a matcher function to determine whether to serve the admin interface or handle proxy requests:
1. The admin interface is served when:
   - Host matches `hetty.proxy`
   - Host matches `localhost:port` or the configured address
   - Request isn't a CONNECT method (for TLS proxying) and URI doesn't start with `http://`
2. All other requests fall back to the MITM proxy handler

Sources:
- [cmd/hetty/hetty.go:208-245]()

### Core Services

Hetty's functionality is implemented as a set of services that interact with each other and the database.

```mermaid
graph TD
    subgraph "Services"
        ProjectService["proj.Service<br>Project Management"]
        ReqLogService["reqlog.Service<br>Request Logging"]
        InterceptService["intercept.Service<br>Request/Response Interception"]
        SenderService["sender.Service<br>Custom Request Sending"]
        ScopeService["scope.Scope<br>Request Filtering"]
    end

    subgraph "Dependencies"
        ProjectService --> ReqLogService
        ProjectService --> InterceptService
        ProjectService --> SenderService
        ProjectService --> ScopeService
        SenderService --> ReqLogService
        ReqLogService --> ScopeService
    end

    subgraph "Database"
        BoltDB["BoltDB Repository"]
        ProjectService --> BoltDB
        ReqLogService --> BoltDB
        SenderService --> BoltDB
    end

    subgraph "Proxy Integration"
        MITMProxy["MITM Proxy"]
        MITMProxy -- "RequestModifier" --> ReqLogService
        MITMProxy -- "ResponseModifier" --> ReqLogService
        MITMProxy -- "RequestModifier" --> InterceptService
        MITMProxy -- "ResponseModifier" --> InterceptService
    end
```

Sources:
- [cmd/hetty/hetty.go:166-206]()

## MITM Proxy Architecture

The MITM (Man-in-the-Middle) proxy is a core component that allows Hetty to intercept, inspect, and modify HTTP(S) traffic.

```mermaid
graph TD
    subgraph "MITM Proxy"
        ProxyHandler["Proxy Handler"]
        ReverseProxy["httputil.ReverseProxy"]
        ModifyRequest["modifyRequest()"]
        ModifyResponse["modifyResponse()"]
        HandleConnect["handleConnect()"]
        
        ProxyHandler --> HandleConnect
        ProxyHandler --> ReverseProxy
        ReverseProxy --> ModifyRequest
        ReverseProxy --> ModifyResponse
    end
    
    subgraph "TLS Interception"
        HandleConnect --> TLSConfig["TLSConfig()"]
        TLSConfig --> ClientTLSConn["clientTLSConn()"]
        ClientTLSConn --> GenerateCert["cert()"]
    end
    
    subgraph "Request/Response Processing"
        ModifyRequest --> RequestModifiers["Request Modifiers"]
        ModifyResponse --> ResponseModifiers["Response Modifiers"]
        
        RequestModifiers --> ReqLogModifier["reqlog.RequestModifier"]
        RequestModifiers --> InterceptModifier["intercept.RequestModifier"]
        
        ResponseModifiers --> ResLogModifier["reqlog.ResponseModifier"]
        ResponseModifiers --> InterceptModifier["intercept.ResponseModifier"]
    end
    
    subgraph "Certificate Management"
        CertConfig["CertConfig"]
        LoadOrCreateCA["LoadOrCreateCA()"]
        NewCA["NewCA()"]
        
        LoadOrCreateCA --> NewCA
        CertConfig --> TLSConfig
    end
```

The MITM proxy works through the following mechanisms:

1. **HTTP CONNECT Tunneling**: For HTTPS requests, the client first sends a CONNECT request to establish a tunnel to the target server. Hetty intercepts this and sets up a TLS connection with the client using a dynamically generated certificate.

2. **Certificate Generation**: Certificates are generated on-the-fly for each hostname using a CA certificate that must be trusted by the client's browser.

3. **Request/Response Modification Pipeline**: Both requests and responses pass through a chain of modifiers that can inspect and modify them. These modifiers are registered by core services like the request logger and interceptor.

Sources:
- [pkg/proxy/proxy.go:30-245]()
- [pkg/proxy/cert.go:22-261]()

## Certificate Management

Hetty implements a comprehensive certificate management system to enable HTTPS interception.

```mermaid
flowchart TD
    subgraph "CA Certificate Management"
        LoadOrCreateCA["LoadOrCreateCA()"]
        ExistingCert{"CA Files Exist?"}
        LoadCert["Load Existing Cert/Key"]
        CreateCA["Generate New CA<br>NewCA()"]
        SaveCA["Save Cert/Key to Disk"]
        
        LoadOrCreateCA --> ExistingCert
        ExistingCert -- "Yes" --> LoadCert
        ExistingCert -- "No" --> CreateCA
        CreateCA --> SaveCA
    end
    
    subgraph "Certificate Generation for Sites"
        ProxyReq["HTTPS Request"]
        HandleConnect["handleConnect()"]
        TLSHandshake["TLS Handshake"]
        SNIExtract["Extract Server Name (SNI)"]
        GenerateCert["Generate Certificate<br>cert()"]
        
        ProxyReq --> HandleConnect
        HandleConnect --> TLSHandshake
        TLSHandshake --> SNIExtract
        SNIExtract --> GenerateCert
    end
    
    subgraph "Certificate Installation"
        CertCommand["cert Command"]
        InstallCommand["install Command"]
        UninstallCommand["uninstall Command"]
        TrustStore["System Trust Store"]
        
        CertCommand --> InstallCommand
        CertCommand --> UninstallCommand
        InstallCommand --> TrustStore
        UninstallCommand --> TrustStore
    end
```

Hetty provides commands to manage certificate installation in system trust stores:
- `hetty cert install`: Installs the CA certificate to system, Firefox, and/or Java trust stores
- `hetty cert uninstall`: Removes the CA certificate from trust stores

Sources:
- [pkg/proxy/cert.go:65-195]()
- [pkg/proxy/cert.go:199-261]()
- [cmd/hetty/cert.go:83-212]()

## Data Flow - HTTP Request Interception

The following diagram illustrates how an HTTP request flows through the Hetty system:

```mermaid
sequenceDiagram
    participant Browser as "Browser"
    participant Server as "HTTP Server"
    participant Proxy as "MITM Proxy"
    participant ReqMod as "Request Modifiers"
    participant Intercept as "Intercept Service"
    participant ReqLog as "Request Log Service"
    participant Target as "Target Website"
    participant ResMod as "Response Modifiers"
    
    Browser->>Server: HTTP(S) Request
    Server->>Proxy: Route to Proxy Handler
    
    alt HTTPS Request
        Browser->>Proxy: CONNECT Request
        Proxy->>Browser: 200 OK
        Note over Proxy,Browser: TLS Handshake with<br>Generated Certificate
        Browser->>Proxy: Encrypted Request
    end
    
    Proxy->>ReqMod: Process Request
    ReqMod->>ReqLog: Log Request
    
    alt Interception Enabled
        ReqMod->>Intercept: Intercept Request
        Note over Intercept: Pause Request Processing
        Note over Browser,Intercept: User Views/Modifies Request<br>in Admin UI
        Intercept->>ReqMod: Continue with Modified Request
    end
    
    Proxy->>Target: Forward Request
    Target->>Proxy: HTTP Response
    Proxy->>ResMod: Process Response
    ResMod->>ReqLog: Log Response
    
    alt Response Interception Enabled
        ResMod->>Intercept: Intercept Response
        Note over Intercept: Pause Response Processing
        Note over Browser,Intercept: User Views/Modifies Response<br>in Admin UI
        Intercept->>ResMod: Continue with Modified Response
    end
    
    Proxy->>Browser: Return Response
```

Sources:
- [pkg/proxy/proxy.go:92-103]()
- [pkg/proxy/proxy.go:142-164]()
- [cmd/hetty/hetty.go:203-206]()

## Chrome Integration

Hetty includes an optional feature to launch Chrome with the correct proxy settings:

```mermaid
graph TD
    subgraph "Chrome Launch"
        ChromeFlag["--chrome Flag"]
        ExecAllocator["chrome.NewExecAllocator()"]
        ChromeDP["chromedp.NewContext()"]
        Navigate["chromedp.Navigate()"]
        
        ChromeFlag --> ExecAllocator
        ExecAllocator --> ChromeDP
        ChromeDP --> Navigate
    end
    
    subgraph "Chrome Configuration"
        ProxySettings["Proxy Settings"]
        CertIgnore["Certificate Error Ignore"]
        
        ExecAllocator --> ProxySettings
        ExecAllocator --> CertIgnore
    end
```

When the `--chrome` flag is provided, Hetty launches Chrome with:
- Proxy server set to Hetty's address
- Certificate errors ignored
- Automatic navigation to Hetty's admin interface

Sources:
- [cmd/hetty/hetty.go:264-284]()
- [pkg/chrome/chrome.go:10-34]()

## Conclusion

Hetty employs a modular architecture with clean separation of concerns, allowing for flexibility and extensibility. The core components work together through well-defined interfaces, enabling the system to intercept, inspect, and modify HTTP traffic while providing a user-friendly web interface for interaction.

The architecture is built around several key design principles:
1. Service-oriented design with clear responsibilities
2. Request/response modification through middleware chains
3. Project-based organization of activities
4. Embedded web interface for easy access
5. Command-line configurability for various use cases

For more detailed information about specific components, refer to the specialized pages like [HTTP Proxy and MITM](#3.2), [Database and Storage](#3.3), and [Service Relationships](#3.5).

---

# Page: Command Structure and Initialization

# Command Structure and Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/hetty/hetty.go](cmd/hetty/hetty.go)
- [cmd/hetty/main.go](cmd/hetty/main.go)

</details>



This document explains how the Hetty application initializes and configures its components, from command-line parsing to server startup. It covers the command structure, initialization flow, service configuration, and application lifecycle. For details about HTTP proxy implementation, see [HTTP Proxy and MITM](#3.2), and for information about the database, see [Database and Storage](#3.3).

## Command-Line Interface Structure

Hetty uses a command-line interface with flags and subcommands. The main `hetty` command supports various flags for configuration and can be followed by subcommands for specific functionality.

```mermaid
graph TD
    RootCommand["hetty"] --> Flags["Flags:
    --cert: CA certificate path
    --key: CA private key path
    --db: Database file path
    --addr: TCP listen address
    --chrome: Launch Chrome
    --verbose: Enable verbose logging
    --json: JSON log format
    --version/-v: Output version
    --help/-h: Show usage"]
    
    RootCommand --> Subcommands["Subcommands"]
    Subcommands --> CertCommand["cert - Certificate management"]
```

Sources: [cmd/hetty/hetty.go:44-67](), [cmd/hetty/hetty.go:69-110]()

## Initialization Flow

The application initializes through a structured process, starting from command parsing and ending with server startup.

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant HettyCmd as "HettyCommand"
    participant Logger as "ZapLogger"
    participant CAManager as "Certificate Manager"
    participant Database as "BoltDB"
    participant Services as "Core Services"
    participant Proxy as "MITM Proxy"
    participant HTTP as "HTTP Server"
    participant Chrome as "Chrome Browser"
    
    Main->>HettyCmd: NewHettyCommand()
    Main->>HettyCmd: Parse(os.Args[1:])
    Main->>Logger: NewZapLogger()
    Main->>HettyCmd: Run(context)
    
    HettyCmd->>HettyCmd: Signal handling setup
    
    alt version flag set
        HettyCmd->>Main: Output version and exit
    end
    
    HettyCmd->>CAManager: LoadOrCreateCA()
    HettyCmd->>Database: OpenDatabase()
    
    HettyCmd->>Services: Initialize services (scope, reqlog, intercept, sender, project)
    HettyCmd->>Proxy: NewProxy()
    HettyCmd->>Proxy: Register request/response modifiers
    
    HettyCmd->>HTTP: Configure routes and handlers
    HettyCmd->>HTTP: Start server (goroutine)
    
    alt chrome flag set
        HettyCmd->>Chrome: Launch with proxy settings
    end
    
    HettyCmd->>HettyCmd: Wait for interrupt signal
    HettyCmd->>HTTP: Graceful shutdown
```

Sources: [cmd/hetty/main.go:15-35](), [cmd/hetty/hetty.go:112-302]()

## Command Creation and Parsing

The application starts with the creation of the Hetty command and parsing of command-line arguments.

### Main Function

The `main()` function in [cmd/hetty/main.go]() serves as the entry point of the application:

1. Creates a new Hetty command and configuration with `NewHettyCommand()`
2. Parses command-line arguments
3. Initializes a logger
4. Runs the command in a context that can be canceled by an interrupt signal

Sources: [cmd/hetty/main.go:15-35]()

### Command Creation

The `NewHettyCommand()` function in [cmd/hetty/hetty.go]() creates a new command with:

1. A set of flags for configuration
2. Subcommands (currently only the `cert` subcommand)
3. An `Exec` function that will be called when the command is run

```mermaid
classDiagram
    class HettyCommand {
        +Config *Config
        +cert string
        +key string
        +db string
        +addr string
        +chrome bool
        +version bool
        +Exec(ctx context.Context, args []string) error
    }
    
    class ffcliCommand {
        +Name string
        +FlagSet *flag.FlagSet
        +Subcommands []*ffcli.Command
        +Exec func(ctx context.Context, args []string) error
        +UsageFunc func(*ffcli.Command) string
    }
    
    HettyCommand -- ffcliCommand : creates >
```

Sources: [cmd/hetty/hetty.go:69-110]()

## Core Initialization Sequence

The `Exec` method of `HettyCommand` performs the main initialization of the application.

### Signal Handling

The command wraps the provided context with signal handling to gracefully shut down on interrupt:

```go
ctx, stop := signal.NotifyContext(ctx, os.Interrupt)
defer stop()
```

Sources: [cmd/hetty/hetty.go:113-114]()

### Configuration Processing

The command processes its configuration:

1. Checks if version flag is set, outputs version and exits if so
2. Parses listening address into host and port
3. Expands `~` in file paths for CA certificate, key, and database

Sources: [cmd/hetty/hetty.go:116-147]()

### Certificate Management

The command loads or creates CA certificates:

```go
caCert, caKey, err := proxy.LoadOrCreateCA(caKeyFile, caCertFile)
```

This function will:
- Try to load existing certificate and key from the specified paths
- If they don't exist, generate a new CA certificate and key pair
- Write the new certificate and key to the specified paths

Sources: [cmd/hetty/hetty.go:151-154]()

### Database Initialization

The command initializes the database:

1. Configures BoltDB options with logging
2. Opens the database at the specified path, creating it if it doesn't exist

```go
boltDB, err := bolt.OpenDatabase(dbPath, &boltOpts)
```

Sources: [cmd/hetty/hetty.go:156-164]()

## Service Initialization

The application initializes several core services that provide the main functionality.

```mermaid
graph TD
    subgraph "Service Initialization"
        Scope["scope.Scope"] --> ReqLogService["reqlog.Service"]
        BoltDB["bolt.DB"] --> ReqLogService
        InterceptService["intercept.Service"]
        BoltDB --> SenderService["sender.Service"]
        ReqLogService --> SenderService
        
        BoltDB --> ProjectService["proj.Service"]
        InterceptService --> ProjectService
        ReqLogService --> ProjectService
        SenderService --> ProjectService
        Scope --> ProjectService
    end
    
    subgraph "Proxy Setup"
        CACert["CA Certificate"] --> MITMProxy["proxy.Proxy"]
        CAKey["CA Private Key"] --> MITMProxy
        ReqLogService --> |"RequestModifier\nResponseModifier"| MITMProxy
        InterceptService --> |"RequestModifier\nResponseModifier"| MITMProxy
    end
```

Services are initialized in the following order:

1. **Scope Service**: Manages the project's scope rules
2. **Request Logging Service**: Logs HTTP requests and responses
3. **Interception Service**: Intercepts and modifies HTTP requests and responses
4. **Sender Service**: Sends custom HTTP requests
5. **Project Service**: Manages projects and coordinates other services

Sources: [cmd/hetty/hetty.go:166-192]()

## HTTP Proxy Initialization

The command initializes the MITM HTTP proxy with:

1. The CA certificate and key for TLS interception
2. Request and response modifiers from the request logging and interception services

```go
proxy, err := proxy.NewProxy(proxy.Config{
    CACert: caCert,
    CAKey:  caKey,
    Logger: cmd.config.logger.Named("proxy").Sugar(),
})

proxy.UseRequestModifier(reqLogService.RequestModifier)
proxy.UseResponseModifier(reqLogService.ResponseModifier)
proxy.UseRequestModifier(interceptService.RequestModifier)
proxy.UseResponseModifier(interceptService.ResponseModifier)
```

Sources: [cmd/hetty/hetty.go:194-206]()

## HTTP Server and Routing Setup

The command sets up the HTTP server with routing for:

1. Admin UI static assets
2. GraphQL API
3. Proxy handler (default)

```mermaid
graph TD
    HTTPServer["HTTP Server"] --> Router["mux.Router"]
    
    Router --> AdminRouter["Admin Router\n(hostname matching)"]
    Router --> ProxyHandler["Proxy Handler\n(fallback)"]
    
    AdminRouter --> GraphQLHandler["GraphQL API\n(/api/graphql/)"]
    AdminRouter --> AdminUIHandler["Admin UI\n(static assets)"]
```

The routing logic is particularly interesting:
- Admin routes are served based on hostname matching (e.g., `hetty.proxy`, `localhost`, or the specified listen address)
- All other requests are passed to the proxy handler

Sources: [cmd/hetty/hetty.go:208-251]()

## Server Startup and Lifecycle

The HTTP server is started in a goroutine:

```go
go func() {
    mainLogger.Info(fmt.Sprintf("Hetty (v%v) is running on %v ...", version, cmd.addr))
    mainLogger.Info(fmt.Sprintf("\x1b[%dm%s\x1b[0m", uint8(32), "Get started at "+url))

    err := httpServer.ListenAndServe()
    if err != http.ErrServerClosed {
        mainLogger.Fatal("HTTP server closed unexpected.", zap.Error(err))
    }
}()
```

If the `--chrome` flag is set, Chrome is launched with the proxy settings:

```go
if cmd.chrome {
    ctx, cancel := chrome.NewExecAllocator(ctx, chrome.Config{
        ProxyServer:      url,
        ProxyBypassHosts: []string{url},
    })
    defer cancel()
    // ...
}
```

The application then waits for an interrupt signal to gracefully shut down:

```go
<-ctx.Done()
// ...
err = httpServer.Shutdown(context.Background())
```

Sources: [cmd/hetty/hetty.go:254-301]()

## Application Structure and Relationships

The following diagram illustrates the overall structure of the application and the relationships between its components:

```mermaid
graph TD
    Main["main()"] --> HettyCommand["HettyCommand"]
    HettyCommand --> Logger["ZapLogger"]
    
    HettyCommand --> CACert["CA Certificate Manager"]
    HettyCommand --> BoltDB["BoltDB Database"]
    
    HettyCommand --> ScopeService["scope.Scope"]
    HettyCommand --> ReqLogService["reqlog.Service"]
    HettyCommand --> InterceptService["intercept.Service"]
    HettyCommand --> SenderService["sender.Service"]
    HettyCommand --> ProjectService["proj.Service"]
    
    CACert --> MITMProxy["proxy.Proxy"]
    ReqLogService --> MITMProxy
    InterceptService --> MITMProxy
    
    HettyCommand --> HTTPServer["HTTP Server"]
    MITMProxy --> HTTPServer
    
    HTTPServer --> AdminUI["Admin UI"]
    HTTPServer --> GraphQLAPI["GraphQL API"]
    
    GraphQLAPI --> ProjectService
    GraphQLAPI --> ReqLogService
    GraphQLAPI --> InterceptService
    GraphQLAPI --> SenderService
    
    BoltDB --> ReqLogService
    BoltDB --> SenderService
    BoltDB --> ProjectService
    
    ScopeService --> ReqLogService
    ScopeService --> ProjectService
    
    ReqLogService --> SenderService
    ReqLogService --> ProjectService
    
    InterceptService --> ProjectService
    SenderService --> ProjectService
```

Sources: [cmd/hetty/main.go:15-35](), [cmd/hetty/hetty.go:112-302]()

## Summary

Hetty's initialization process follows a clear structure:

1. Parse command-line arguments and flags
2. Set up logging
3. Load or create CA certificates for MITM
4. Initialize the database
5. Initialize core services (scope, request logging, interception, sender, projects)
6. Set up the MITM proxy with request/response modifiers
7. Configure the HTTP server with routing for admin interface, GraphQL API, and proxy
8. Start the HTTP server
9. Optionally launch Chrome with proxy settings
10. Wait for interrupt signal and gracefully shut down

This structured approach allows Hetty to provide a powerful HTTP toolkit with a web-based admin interface and MITM proxy capabilities.

Sources: [cmd/hetty/main.go:15-35](), [cmd/hetty/hetty.go:112-302]()

---

# Page: HTTP Proxy and MITM

# HTTP Proxy and MITM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.golangci.yml](.golangci.yml)
- [cmd/hetty/cert.go](cmd/hetty/cert.go)
- [pkg/chrome/chrome.go](pkg/chrome/chrome.go)
- [pkg/proxy/cert.go](pkg/proxy/cert.go)
- [pkg/proxy/proxy.go](pkg/proxy/proxy.go)

</details>



## Purpose and Scope

This document details the HTTP proxy and Man-in-the-Middle (MITM) capabilities of Hetty. The proxy intercepts HTTP and HTTPS traffic between clients and target servers, enabling inspection and modification of requests and responses. For information about request interception in the user interface, see [Request Interception](#2.4).

Sources: [pkg/proxy/proxy.go:29-40]()

## Proxy Architecture

Hetty's HTTP proxy is a core component that implements the `http.Handler` interface to intercept and process HTTP traffic.

```mermaid
graph TD
    subgraph "Proxy Components"
        P["Proxy"] --> CC["CertConfig"]
        P --> H["http.Handler"]
        P --> RM["RequestModifiers[]"]
        P --> SM["ResponseModifiers[]"]
    end

    subgraph "External Components"
        Client["Client Browser"] --"1. HTTP Request"--> P
        P --"2. Modified Request"--> Target["Target Server"]
        Target --"3. HTTP Response"--> P
        P --"4. Modified Response"--> Client
    end

    subgraph "Certificate Handling"
        CC --> CA["CA Certificate"]
        CC --> CAK["CA Private Key"]
        CC --> PK["Generated Private Key"]
    end
```

The `Proxy` struct is the central component, handling both HTTP and HTTPS traffic. For HTTPS, it uses a certificate configuration (`CertConfig`) to perform TLS interception. The proxy employs middleware chains for modifying requests and responses.

Sources: [pkg/proxy/proxy.go:31-39](), [pkg/proxy/proxy.go:47-90]()

## HTTP and HTTPS Request Flow

```mermaid
sequenceDiagram
    participant Client as "Client Browser"
    participant Proxy as "Hetty Proxy"
    participant Target as "Target Server"
    
    alt HTTP Request
        Client->>Proxy: Direct HTTP request
        Proxy->>Proxy: Apply request modifiers
        Proxy->>Target: Forward modified request
        Target->>Proxy: Return HTTP response
        Proxy->>Proxy: Apply response modifiers
        Proxy->>Client: Return modified response
    else HTTPS Request
        Client->>Proxy: HTTP CONNECT request
        Proxy->>Client: 200 OK
        Note over Client,Proxy: Connection hijacked
        Client->>Proxy: TLS ClientHello
        Proxy->>Proxy: Generate certificate for hostname
        Proxy->>Client: TLS ServerHello with generated cert
        Note over Client,Proxy: TLS tunnel established
        Client->>Proxy: HTTPS request over TLS
        Proxy->>Proxy: Apply request modifiers
        Proxy->>Target: Forward request (new TLS connection)
        Target->>Proxy: Return response
        Proxy->>Proxy: Apply response modifiers
        Proxy->>Client: Return modified response over TLS
    end
```

This diagram shows the different flows for HTTP and HTTPS requests through the proxy. For HTTPS, the proxy uses the HTTP CONNECT method to establish a tunnel, then performs a TLS handshake with a dynamically generated certificate.

Sources: [pkg/proxy/proxy.go:92-103](), [pkg/proxy/proxy.go:176-221]()

## Certificate Management

The `CertConfig` component manages TLS certificates for MITM capabilities. It creates certificates on-the-fly using a CA certificate and private key.

```mermaid
graph TD
    subgraph "Certificate Generation"
        CC["CertConfig"] --> GC["cert() method"]
        GC --> CT["CreateCertificate()"]
        CT --> TCert["tls.Certificate"]
    end

    subgraph "Certificate Components"
        CC --> CA["CA Certificate"]
        CC --> CAKey["CA Private Key"]
        CC --> PrivKey["RSA Private Key"]
        CC --> KeyID["Subject Key Identifier"]
    end

    subgraph "TLS Configuration"
        CC --> TLS["TLSConfig()"]
        TLS --> GCH["GetCertificate callback"]
        GCH --> GC
    end

    subgraph "Certificate Tools"
        CMD["cert command"] --> INST["Install certificate"]
        CMD --> UNINST["Uninstall certificate"]
    end
```

The certificate configuration (`CertConfig`) uses a Certificate Authority (CA) certificate and private key to sign dynamically generated certificates for each hostname accessed through the proxy. The `TLSConfig()` method creates a TLS configuration that uses the `GetCertificate` callback to generate certificates on-demand during TLS handshakes.

Hetty also provides command-line tools for installing and uninstalling the CA certificate to system and browser trust stores.

Sources: [pkg/proxy/cert.go:27-63](), [pkg/proxy/cert.go:197-261](), [cmd/hetty/cert.go:67-212]()

## Request and Response Modification

Hetty uses a middleware pattern for request and response modification:

```mermaid
graph LR
    subgraph "Request Path"
        Req["HTTP Request"] --> RM1["RequestModifier 1"]
        RM1 --> RM2["RequestModifier 2"]
        RM2 --> RMN["RequestModifier N"]
        RMN --> MReq["Modified Request"]
    end

    subgraph "Response Path"
        Res["HTTP Response"] --> SM1["ResponseModifier 1"]
        SM1 --> SM2["ResponseModifier 2"]
        SM2 --> SMN["ResponseModifier N"]
        SMN --> MRes["Modified Response"]
    end
```

The proxy maintains two chains of middleware:
- `reqModifiers`: For HTTP request modification
- `resModifiers`: For HTTP response modification

External components can register middleware functions using `UseRequestModifier()` and `UseResponseModifier()`. These are applied in reverse order, creating a stack-like execution pattern.

Sources: [pkg/proxy/proxy.go:105-111](), [pkg/proxy/proxy.go:113-150](), [pkg/proxy/proxy.go:152-165]()

## HTTPS Connection Handling

When a client needs to establish an HTTPS connection, the proxy intercepts the CONNECT request and performs the following steps:

1. Accept the CONNECT request and return a 200 OK status
2. Hijack the connection using the `http.Hijacker` interface
3. Establish a TLS connection with the client using a dynamically generated certificate
4. Serve HTTP requests over the secure connection

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Proxy as "Proxy.handleConnect()"
    participant Hijacker as "http.Hijacker"
    participant TLS as "TLS Server"
    participant HTTP as "HTTP Server"

    Client->>Proxy: HTTP CONNECT
    Proxy->>Hijacker: Hijack connection
    Hijacker->>Proxy: Return clientConn
    Proxy->>TLS: Establish TLS connection
    TLS->>Proxy: Return tlsConn
    Proxy->>HTTP: Serve HTTP over TLS
    HTTP->>Client: Handle requests
```

The `handleConnect` method manages this process, using the `clientTLSConn` method to establish the TLS connection with a dynamically generated certificate.

Sources: [pkg/proxy/proxy.go:176-233]()

## Certificate Generation

Certificates are generated dynamically for each hostname accessed through the proxy:

```mermaid
graph TD
    subgraph "Certificate Creation Flow"
        SNI["SNI from ClientHello"] --> HC["handleConnect()"]
        HC --> CTC["clientTLSConn()"]
        CTC --> TLSCFG["TLSConfig from CertConfig"]
        TLSCFG --> GC["GetCertificate callback"]
        GC --> CERT["cert(hostname)"]
        CERT --> GEN["x509.CreateCertificate()"]
        GEN --> TLSCERT["tls.Certificate"]
    end
```

The certificate generation process:
1. Extracts the hostname from the TLS ClientHello SNI extension
2. Creates a certificate template with the hostname as the Common Name
3. Signs the certificate using the CA certificate and private key
4. Returns a TLS certificate containing both the generated certificate and the CA certificate

Sources: [pkg/proxy/cert.go:213-261]()

## System Trust Store Integration

Hetty provides tools for installing and uninstalling the CA certificate to system and browser trust stores:

| Command | Description |
|---------|-------------|
| `hetty cert install` | Installs the CA certificate to system/browser trust stores |
| `hetty cert uninstall` | Removes the CA certificate from system/browser trust stores |

Options for certificate management:
- `--cert`: Path to the certificate file (default: `~/.hetty/hetty_cert.pem`)
- `--firefox`: Install/uninstall from Firefox trust store
- `--java`: Install/uninstall from Java trust store
- `--skip-system`: Skip system trust store operations

Sources: [cmd/hetty/cert.go:32-212]()

## Chrome Integration

Hetty includes utilities for configuring Chrome to use the proxy and bypass certificate errors:

```mermaid
graph TD
    subgraph "Chrome Configuration"
        Config["ChromeConfig"] --> Proxy["ProxyServer"]
        Config --> Bypass["ProxyBypassHosts"]
        Config --> Alloc["NewExecAllocator()"]
        Alloc --> Options["chromedp.ExecAllocatorOption"]
        Options --> Flags["Chrome Flags"]
    end

    subgraph "Chrome Flags"
        Flags --> IgnoreCert["IgnoreCertErrors"]
        Flags --> TestType["test-type flag"]
        Flags --> ProxyFlag["proxy-server flag"]
        Flags --> BypassFlag["proxy-bypass-list flag"]
    end
```

The `chrome` package provides configuration for Chrome to use the Hetty proxy, including options for:
- Setting the proxy server address
- Configuring hosts to bypass the proxy
- Ignoring certificate errors for MITM interception

Sources: [pkg/chrome/chrome.go:10-34]()

## Implementation Details

### Proxy Constructor

The `NewProxy` function initializes a new proxy with:
- Certificate configuration
- Request and response modifier chains
- HTTP transport settings
- Reverse proxy handler

Sources: [pkg/proxy/proxy.go:47-90]()

### Request Handling

The `ServeHTTP` method is the entry point for all HTTP traffic:
- For CONNECT requests, it calls `handleConnect`
- For other requests, it assigns a unique ID and passes to the handler

Sources: [pkg/proxy/proxy.go:92-103]()

### Request Modification

The `modifyRequest` method:
- Fixes URL scheme for HTTPS requests after CONNECT
- Removes `X-Forwarded-For` headers
- Strips unsupported encodings
- Applies all registered request modifiers

Sources: [pkg/proxy/proxy.go:113-150]()

### Response Modification

The `modifyResponse` method:
- Decompresses gzipped response bodies
- Applies all registered response modifiers

Sources: [pkg/proxy/proxy.go:152-165]()

---

# Page: Database and Storage

# Database and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/reqlog/repo.go](pkg/reqlog/repo.go)
- [pkg/reqlog/reqlog_test.go](pkg/reqlog/reqlog_test.go)
- [pkg/scope/scope.go](pkg/scope/scope.go)
- [pkg/sender/sender_test.go](pkg/sender/sender_test.go)

</details>



The Hetty HTTP toolkit employs a flexible storage system to persistently store HTTP requests, responses, project configurations, and other application data. This page details the storage backends supported by Hetty, the repository architecture, data model, and how storage integrates with other components of the system.

For information on how the database is initialized during application startup, see [Command Structure and Initialization](#3.1).

## Storage Backends

Hetty supports multiple storage backends to accommodate different deployment scenarios and performance requirements.

### BoltDB

BoltDB is the primary storage backend used in Hetty. It's an embedded key-value store that provides:

- Simple, single-file storage
- ACID transactions
- No external dependencies (embedded in the application)
- Bucket-based data organization
- High performance for read-heavy workloads

BoltDB operations in Hetty are typically initialized using:

```go
boltDB, err := bbolt.Open(path, 0o600, nil)
db, err := bolt.DatabaseFromBoltDB(boltDB)
```

### SQLite

While not explicitly shown in the provided code snippets, the architecture suggests SQLite as an alternative backend option. Hetty's repository pattern allows for swapping storage implementations without changing the application logic.

## Repository Architecture

Hetty employs the repository pattern to abstract database access. This provides a clean separation between the application logic and data storage mechanisms.

```mermaid
graph TD
    subgraph "Application Services"
        PS["ProjectService"]
        RLS["RequestLogService"]
        SS["SenderService"]
        IS["InterceptService"]
    end
    
    subgraph "Repository Interfaces"
        RI["Repository Interfaces"]
    end
    
    subgraph "Repository Implementations"
        BB["BoltDB Implementation"]
        SQ["SQLite Implementation"]
    end
    
    PS --> RI
    RLS --> RI
    SS --> RI
    IS --> RI
    
    RI --> BB
    RI --> SQ
```

Sources: [pkg/reqlog/repo.go:11-17](), [pkg/sender/sender_test.go:72-73]()

### Repository Interfaces

Each domain entity has a corresponding repository interface that defines methods for storing, retrieving, and manipulating that entity type. For example, the `reqlog.Repository` interface:

```go
type Repository interface {
    FindRequestLogs(ctx context.Context, filter FindRequestsFilter, scope *scope.Scope) ([]RequestLog, error)
    FindRequestLogByID(ctx context.Context, projectID, id ulid.ULID) (RequestLog, error)
    StoreRequestLog(ctx context.Context, reqLog RequestLog) error
    StoreResponseLog(ctx context.Context, projectID, reqLogID ulid.ULID, resLog ResponseLog) error
    ClearRequestLogs(ctx context.Context, projectID ulid.ULID) error
}
```

Sources: [pkg/reqlog/repo.go:11-17]()

### Repository Implementations

The actual implementations of these interfaces handle the details of:
- Creating and managing database buckets (for BoltDB)
- Serializing and deserializing data
- Transaction management
- Error handling

Each implementation is responsible for translating between the domain model objects and their persisted representations.

## Data Model

Hetty's data is organized around projects, with various entities associated with specific projects.

```mermaid
erDiagram
    Project ||--o{ HTTPRequestLog : contains
    Project ||--o{ SenderRequest : contains
    Project ||--o{ ScopeRule : configures
    Project ||--|| ProjectSettings : has
    
    HTTPRequestLog ||--o| HTTPResponseLog : has
    SenderRequest ||--o| HTTPResponseLog : has
    
    Project {
        ulid ID
        string Name
        boolean IsActive
        ProjectSettings Settings
    }
    
    HTTPRequestLog {
        ulid ID
        ulid ProjectID
        string URL
        string Method
        string Proto
        Header Header
        byte[] Body
        timestamp Timestamp
    }
    
    HTTPResponseLog {
        ulid ID
        string Proto
        int StatusCode
        string Status
        Header Header
        byte[] Body
    }
    
    SenderRequest {
        ulid ID
        ulid ProjectID
        ulid SourceRequestLogID
        string URL
        string Method
        string Proto
        Header Header
        byte[] Body
    }
    
    ScopeRule {
        regexp URL
        Header Header
        regexp Body
    }
```

Sources: [pkg/sender/sender_test.go:88-97](), [pkg/reqlog/reqlog_test.go:67-74](), [pkg/scope/scope.go:11-25]()

### Projects

Projects are the central organizing entity in Hetty. Each project:
- Has a unique ULID identifier
- Contains a collection of HTTP request logs
- Contains sender requests
- Has scope rules for filtering
- Contains project-specific settings

Projects allow users to organize their work into separate contexts, each with its own data and settings.

### HTTP Requests and Responses

There are two primary request types in Hetty:

1. **Request Logs**: Automatically captured HTTP requests that pass through the proxy
2. **Sender Requests**: User-created requests for manual testing

Both types are associated with a specific project and can have associated response logs. The request log data includes URL, method, headers, body, and other metadata.

### Scope Rules

Scope rules define patterns for determining which requests are within the current project's scope. Each rule can include:
- URL patterns (using regular expressions)
- Header patterns (key and/or value as regular expressions)
- Body patterns (using regular expressions)

Sources: [pkg/scope/scope.go:11-25]()

## Data Storage and Retrieval

### Unique Identifiers with ULID

Hetty uses ULIDs (Universally Unique Lexicographically Sortable Identifiers) for entity identification. ULIDs provide several advantages over traditional UUIDs:

- Time-ordered sorting capability
- Guaranteed uniqueness
- Efficient database keys
- Human-readable format (base32 encoded)

ULIDs are generated using:

```go
projectID := ulid.MustNew(ulid.Timestamp(time.Now()), ulidEntropy)
```

Each ULID consists of a 48-bit timestamp component and an 80-bit random component.

Sources: [pkg/sender/sender_test.go:75](), [pkg/reqlog/reqlog_test.go:42]()

### Serialization

Different entity types may use different serialization approaches:

#### Scope Rules

Scope rules are serialized using Go's Gob encoder, converting complex structures like regular expressions into a binary format for storage:

```go
func (r Rule) MarshalBinary() ([]byte, error) {
    dto := ruleDTO{
        URL:  regexpToString(r.URL),
        Body: regexpToString(r.Body),
    }
    dto.Header.Key = regexpToString(r.Header.Key)
    dto.Header.Value = regexpToString(r.Header.Value)

    buf := bytes.Buffer{}
    err := gob.NewEncoder(&buf).Encode(dto)
    // ...
}
```

Sources: [pkg/scope/scope.go:124-140]()

### Transactional Operations

BoltDB provides transactional support, ensuring data consistency. This is particularly important for operations that modify multiple related entities, such as storing a request and its response.

The transaction mechanism ensures that either all operations complete successfully or none do, preventing partial updates that could leave the database in an inconsistent state.

## Integration with Other Components

The storage system integrates with various Hetty components:

```mermaid
graph TD
    subgraph "Database"
        DB[("Database\n(BoltDB/SQLite)")]
    end
    
    subgraph "Core Services"
        PS["ProjectService"]
        RLS["RequestLogService"]
        SS["SenderService"] 
        IS["InterceptService"]
        SC["Scope"]
    end
    
    subgraph "HTTP Components"
        MITM["MITM Proxy"]
        REQ["RequestModifier"]
        RES["ResponseModifier"]
    end
    
    PS --> DB
    RLS --> DB
    SS --> DB
    IS --> DB
    
    MITM --> REQ
    MITM --> RES
    
    REQ --> RLS
    RES --> RLS
    
    PS --> RLS
    PS --> SS
    PS --> IS
    PS --> SC
    
    SC --> RLS
```

Sources: [pkg/reqlog/reqlog_test.go:50-54](), [pkg/sender/sender_test.go:189-195]()

### Request Logger Service

The request logger service (`pkg/reqlog`) logs HTTP requests and responses, storing them in the database. It provides middleware functions (`RequestModifier` and `ResponseModifier`) used by the MITM proxy.

```go
svc := reqlog.NewService(reqlog.Config{
    Repository: db,
    Scope:      &scope.Scope{},
})
reqModFn := svc.RequestModifier(next)
```

Sources: [pkg/reqlog/reqlog_test.go:50-59]()

### Sender Service

The sender service (`pkg/sender`) enables users to create and send HTTP requests manually. It stores these requests and their responses in the database.

```go
svc := sender.NewService(sender.Config{
    ReqLogService: reqlog.NewService(reqlog.Config{
        Repository: db,
    }),
    Repository: db,
})
```

Sources: [pkg/sender/sender_test.go:276-281]()

### Project Management

The project service manages project entities and their associated settings. It uses the repository to store and retrieve project data. Each other service is configured with an active project ID to associate its operations with a specific project context.

```go
svc.SetActiveProjectID(projectID)
```

Sources: [pkg/sender/sender_test.go:85](), [pkg/reqlog/reqlog_test.go:54]()

## Summary

Hetty's database and storage system provides a robust foundation for the application, with:

- Multiple storage backend options (primarily BoltDB)
- A clean repository pattern that abstracts storage details
- Project-based data organization
- Efficient entity identification using ULIDs
- Transactional operations for data consistency
- Tight integration with other application components

This architecture allows Hetty to maintain persistent state across sessions while remaining flexible and maintainable.

Sources: [pkg/reqlog/repo.go:11-17](), [pkg/sender/sender_test.go:65-69](), [pkg/reqlog/reqlog_test.go:29-34]()

---

# Page: GraphQL API

# GraphQL API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gqlgen.yml](gqlgen.yml)
- [pkg/api/generated.go](pkg/api/generated.go)
- [pkg/api/models_gen.go](pkg/api/models_gen.go)
- [pkg/api/resolvers.go](pkg/api/resolvers.go)
- [pkg/api/schema.graphql](pkg/api/schema.graphql)
- [pkg/reqlog/reqlog.go](pkg/reqlog/reqlog.go)

</details>



The GraphQL API is the central interface between Hetty's web-based admin interface and the backend services. It provides a flexible and efficient way to query and manipulate HTTP requests, responses, projects, and other data in the system.

This page documents the architecture, schema, and functionality of Hetty's GraphQL API. For information about how the GraphQL API is used within the admin interface, see [Admin Interface Overview](#4.1).

## GraphQL API Architecture

Hetty uses GraphQL as its primary API layer to enable the web-based admin interface to interact with backend services. The GraphQL API is built using the [99designs/gqlgen](https://github.com/99designs/gqlgen) library, which generates Go code from the GraphQL schema definition.

### Architecture Overview

Diagram: GraphQL API Component Architecture
```mermaid
graph TD
    AdminUI["Admin UI"]
    GraphQLServer["GraphQL Server"]
    Resolver["Resolver"]
    ProjectService["proj.Service"]
    RequestLogService["reqlog.Service"]
    InterceptService["intercept.Service"]
    SenderService["sender.Service"]
    Repository[("Repository Interface")]
    Database[("Database")]

    AdminUI -->|"GraphQL Queries/Mutations"| GraphQLServer
    GraphQLServer -->|"Executes"| Resolver
    Resolver -->|"Delegates to"| ProjectService
    Resolver -->|"Delegates to"| RequestLogService
    Resolver -->|"Delegates to"| InterceptService
    Resolver -->|"Delegates to"| SenderService
    ProjectService -->|"Uses"| Repository
    RequestLogService -->|"Uses"| Repository
    InterceptService -->|"Uses"| Repository
    SenderService -->|"Uses"| Repository
    Repository -->|"Stores/Retrieves Data"| Database
```

Sources: [pkg/api/resolvers.go:42-47](), [pkg/api/generated.go:25-42]()

The GraphQL API components in Hetty include:

1. **GraphQL Schema** - Defines the API structure including queries, mutations, and data types
2. **Resolver Implementation** - Implements the logic for resolving GraphQL operations 
3. **Generated Code** - Auto-generated server implementation and type definitions
4. **Services** - Business logic components that the resolvers delegate to

## GraphQL Schema

The GraphQL schema in Hetty is defined in `schema.graphql`. It specifies the API's structure, including all available operations and data types.

### Schema Components

Diagram: GraphQL Schema Structure
```mermaid
graph TD
    Query["Query"]
    Mutation["Mutation"]
    HttpRequestLog["HttpRequestLog"]
    HttpResponseLog["HttpResponseLog"]
    Project["Project"]
    ProjectSettings["ProjectSettings"]
    InterceptSettings["InterceptSettings"]
    ScopeRule["ScopeRule"]
    SenderRequest["SenderRequest"]
    HttpRequest["HttpRequest"]
    HttpResponse["HttpResponse"]

    Query -->|"httpRequestLog(id)"| HttpRequestLog
    Query -->|"httpRequestLogs"| HttpRequestLog
    Query -->|"activeProject"| Project
    Query -->|"projects"| Project
    Query -->|"scope"| ScopeRule
    Query -->|"senderRequest(id)"| SenderRequest
    Query -->|"senderRequests"| SenderRequest
    Query -->|"interceptedRequest(id)"| HttpRequest
    Query -->|"interceptedRequests"| HttpRequest
    
    Mutation -->|"createProject"| Project
    Mutation -->|"openProject"| Project
    Mutation -->|"modifyRequest"| HttpRequest
    Mutation -->|"sendRequest"| SenderRequest
    
    HttpRequestLog -->|"response"| HttpResponseLog
    Project -->|"settings"| ProjectSettings
    ProjectSettings -->|"intercept"| InterceptSettings
    SenderRequest -->|"response"| HttpResponseLog
    HttpRequest -->|"response"| HttpResponse
```

Sources: [pkg/api/schema.graphql:1-252]()

The schema defines:

- **Query type** - Read operations for accessing data
- **Mutation type** - Write operations for modifying data
- **Object types** - Data structures like `HttpRequestLog`, `Project`, etc.
- **Input types** - For passing structured data to mutations
- **Enums and Scalars** - For typed values and custom scalar types

## Resolver Implementation

The resolver is responsible for implementing the logic that fulfills GraphQL operations. It connects the GraphQL schema to the underlying services.

### Resolver Structure

Diagram: Resolver Implementation Structure
```mermaid
graph TD
    Resolver["Resolver struct
    - ProjectService
    - RequestLogService
    - InterceptService
    - SenderService"]
    
    QueryResolver["queryResolver struct
    (embeds Resolver)"]
    
    MutationResolver["mutationResolver struct
    (embeds Resolver)"]
    
    Services["Hetty Services"]
    
    Resolver -->|"Query()"| QueryResolver
    Resolver -->|"Mutation()"| MutationResolver
    
    QueryResolver -->|"implements"| QueryMethods["Query Methods:
    - HTTPRequestLogs()
    - ActiveProject() 
    - Scope()
    - etc."]
    
    MutationResolver -->|"implements"| MutationMethods["Mutation Methods:
    - CreateProject()
    - ModifyRequest()
    - SendRequest()
    - etc."]
    
    QueryMethods -->|"call"| Services
    MutationMethods -->|"call"| Services
```

Sources: [pkg/api/resolvers.go:42-55]()

The main `Resolver` struct serves as the foundation with service dependencies injected:

```go
type Resolver struct {
    ProjectService    *proj.Service
    RequestLogService *reqlog.Service
    InterceptService  *intercept.Service
    SenderService     *sender.Service
}
```

This structure provides:
- Clear separation of concerns
- Dependency injection for services
- Clean interfaces between GraphQL schema and business logic

## Query Operations

The GraphQL API provides a variety of query operations to retrieve data from Hetty. These operations are implemented in the `queryResolver` struct.

### Available Queries

| Query | Description | Implementation |
|-------|-------------|----------------|
| `httpRequestLog(id: ID!)` | Retrieve a specific HTTP request log by ID | [pkg/api/resolvers.go:79-93]() |
| `httpRequestLogs` | Retrieve all HTTP request logs for the active project | [pkg/api/resolvers.go:57-77]() |
| `httpRequestLogFilter` | Get the current filter for HTTP request logs | [pkg/api/resolvers.go:332-334]() |
| `activeProject` | Get the currently active project | [pkg/api/resolvers.go:211-221]() |
| `projects` | Get all projects | [pkg/api/resolvers.go:224-236]() |
| `scope` | Get the scope rules for the active project | [pkg/api/resolvers.go:238-241]() |
| `senderRequest(id: ID!)` | Get a specific sender request by ID | [pkg/api/resolvers.go:355-369]() |
| `senderRequests` | Get all sender requests for the active project | [pkg/api/resolvers.go:371-391]() |
| `interceptedRequests` | Get all currently intercepted requests | [pkg/api/resolvers.go:524-537]() |
| `interceptedRequest(id: ID!)` | Get a specific intercepted request by ID | [pkg/api/resolvers.go:539-552]() |

Sources: [pkg/api/schema.graphql:195-206]()

### Example Query

```graphql
query {
  httpRequestLogs {
    id
    url
    method
    timestamp
    response {
      statusCode
      statusReason
    }
  }
}
```

## Mutation Operations

Mutations allow for modifying data within Hetty. These operations are implemented in the `mutationResolver` struct.

### Available Mutations

The mutations can be grouped into several categories:

#### Project Management
- `createProject(name: String!)` - Create a new project
- `openProject(id: ID!)` - Open an existing project
- `closeProject` - Close the active project
- `deleteProject(id: ID!)` - Delete a project

#### HTTP Request Log Management
- `clearHTTPRequestLog` - Clear all request logs for the active project
- `setHttpRequestLogFilter(filter: HttpRequestLogFilterInput)` - Set filter for request logs

#### Scope Management
- `setScope(scope: [ScopeRuleInput!]!)` - Set the scope rules for the active project

#### Sender Request Management
- `createOrUpdateSenderRequest(request: SenderRequestInput!)` - Create or update a sender request
- `createSenderRequestFromHttpRequestLog(id: ID!)` - Create a sender request from a request log
- `sendRequest(id: ID!)` - Send a request
- `deleteSenderRequests` - Delete all sender requests
- `setSenderRequestFilter(filter: SenderRequestFilterInput)` - Set filter for sender requests

#### Request Interception
- `modifyRequest(request: ModifyRequestInput!)` - Modify an intercepted request
- `cancelRequest(id: ID!)` - Cancel an intercepted request
- `modifyResponse(response: ModifyResponseInput!)` - Modify an intercepted response
- `cancelResponse(requestID: ID!)` - Cancel an intercepted response
- `updateInterceptSettings(input: UpdateInterceptSettingsInput!)` - Update intercept settings

Sources: [pkg/api/schema.graphql:208-230](), [pkg/api/resolvers.go:185-682]()

### Example Mutation

```graphql
mutation {
  createProject(name: "Security Test") {
    id
    name
    isActive
  }
}
```

## Data Types

The GraphQL schema defines multiple data types to represent the various entities in Hetty.

### Key Data Types

Diagram: Core Data Type Relationships
```mermaid
graph TD
    HttpRequestLog["HttpRequestLog
    - id
    - url
    - method
    - proto
    - headers
    - body
    - timestamp"]
    
    HttpResponseLog["HttpResponseLog
    - id
    - proto
    - statusCode
    - statusReason
    - body
    - headers"]
    
    Project["Project
    - id
    - name
    - isActive
    - settings"]
    
    SenderRequest["SenderRequest
    - id
    - sourceRequestLogID
    - url
    - method
    - proto
    - headers
    - body
    - timestamp"]
    
    HttpRequestLog -->|"response"| HttpResponseLog
    SenderRequest -->|"response"| HttpResponseLog
    Project -->|"contains"| HttpRequestLog
    Project -->|"contains"| SenderRequest
```

Sources: [pkg/api/models_gen.go:15-301](), [pkg/api/schema.graphql:1-248]()

Some notable data types include:

| Type | Description | Model Definition |
|------|-------------|------------------|
| `HttpRequestLog` | A captured HTTP request | [pkg/api/models_gen.go:59-68]() |
| `HttpResponseLog` | A response to an HTTP request | [pkg/api/models_gen.go:90-98]() |
| `Project` | A project in Hetty | [pkg/api/models_gen.go:134-139]() |
| `ScopeRule` | A rule for determining if requests are in scope | [pkg/api/models_gen.go:155-159]() |
| `SenderRequest` | A request created to be sent via the sender | [pkg/api/models_gen.go:167-177]() |
| `HttpRequest` | An intercepted HTTP request | [pkg/api/models_gen.go:49-57]() |
| `InterceptSettings` | Settings for request interception | [pkg/api/models_gen.go:100-105]() |

## GraphQL Request Flow

Understanding how requests flow through the GraphQL API helps to grasp how the system functions as a whole.

Diagram: GraphQL Request Flow
```mermaid
sequenceDiagram
    participant AdminUI as "Admin UI"
    participant GraphQLServer as "GraphQL Server"
    participant Resolver as "Resolver"
    participant Service as "Service"
    participant Database as "Database"

    AdminUI->>GraphQLServer: "GraphQL Query/Mutation"
    GraphQLServer->>Resolver: "Call Resolver Method"
    Resolver->>Service: "Delegate to Service"
    Service->>Database: "Access Database"
    Database-->>Service: "Return Data"
    Service-->>Resolver: "Return Result"
    Resolver-->>GraphQLServer: "Return GraphQL Response"
    GraphQLServer-->>AdminUI: "Return GraphQL Response"
```

Sources: [pkg/api/resolvers.go:57-77](), [pkg/reqlog/reqlog.go:91-94]()

The request flow typically follows these steps:

1. The admin UI sends a GraphQL query/mutation to the server
2. The server identifies the appropriate resolver method to call
3. The resolver delegates to the relevant service
4. The service performs business logic and data access
5. The results are transformed into GraphQL response types
6. The response is returned to the admin UI

## Service Integration

The GraphQL resolvers depend on Hetty's core services to perform the actual business logic. This separation of concerns allows the GraphQL layer to focus on API concerns while delegating implementation details to the services.

### Key Services Used by Resolvers

The main `Resolver` struct depends on these services:

- **ProjectService** (`proj.Service`) - Manages projects and their settings
- **RequestLogService** (`reqlog.Service`) - Manages HTTP request logs
- **InterceptService** (`intercept.Service`) - Handles request/response interception
- **SenderService** (`sender.Service`) - Manages sending HTTP requests

Sources: [pkg/api/resolvers.go:42-47]()

### Example Service Integration

Let's examine how the resolver for `httpRequestLogs` integrates with the `RequestLogService`:

1. The resolver calls `r.RequestLogService.FindRequests(ctx)`
2. It checks for errors, particularly `proj.ErrNoProject`
3. It transforms the service results into GraphQL types using `parseRequestLog()`
4. It returns the results to the GraphQL server

```go
func (r *queryResolver) HTTPRequestLogs(ctx context.Context) ([]HTTPRequestLog, error) {
    reqs, err := r.RequestLogService.FindRequests(ctx)
    if errors.Is(err, proj.ErrNoProject) {
        return nil, noActiveProjectErr(ctx)
    } else if err != nil {
        return nil, fmt.Errorf("could not query repository for requests: %w", err)
    }

    logs := make([]HTTPRequestLog, len(reqs))
    for i, req := range reqs {
        req, err := parseRequestLog(req)
        if err != nil {
            return nil, err
        }
        logs[i] = req
    }

    return logs, nil
}
```

Sources: [pkg/api/resolvers.go:57-77]()

## Error Handling

The GraphQL API implements consistent error handling patterns to provide clear feedback to clients.

### Common Error Patterns

- **No Active Project** - Many operations require an active project and return a special error when none exists
- **Not Found** - When a requested resource isn't found, resolvers typically return `nil` 
- **Validation Errors** - Input validation failures return descriptive error messages
- **General Errors** - Other errors are wrapped with additional context

```go
func (r *queryResolver) HTTPRequestLog(ctx context.Context, id ulid.ULID) (*HTTPRequestLog, error) {
    log, err := r.RequestLogService.FindRequestLogByID(ctx, id)
    if errors.Is(err, reqlog.ErrRequestNotFound) {
        return nil, nil  // Return nil instead of error for not found
    } else if err != nil {
        return nil, fmt.Errorf("could not get request by ID: %w", err)
    }
    // ...
}
```

Sources: [pkg/api/resolvers.go:79-93](), [pkg/api/resolvers.go:997-1005]()

### Custom Error Function

The `noActiveProjectErr` function creates a consistent GraphQL error response when operations are attempted without an active project:

```go
func noActiveProjectErr(ctx context.Context) error {
    return &gqlerror.Error{
        Path:    graphql.GetPath(ctx),
        Message: "No active project.",
        Extensions: map[string]interface{}{
            "code": "no_active_project",
        },
    }
}
```

Sources: [pkg/api/resolvers.go:997-1005]()

## Code Generation

Hetty uses the `gqlgen` tool to generate boilerplate code from the GraphQL schema. This approach provides type safety and ensures that the implementation matches the schema.

The generation is configured in `gqlgen.yml`, which specifies:
- Schema location
- Output locations for generated files
- Package names
- Custom type mappings

Sources: [gqlgen.yml:1-57]()

The main generated files are:
- `pkg/api/generated.go` - Contains the GraphQL server implementation
- `pkg/api/models_gen.go` - Contains the generated model types

To regenerate the code after schema changes, the following command is used:
```
go run github.com/99designs/gqlgen
```

This is specified in [pkg/api/resolvers.go:3]()

## Summary

The GraphQL API in Hetty serves as a flexible and efficient interface between the admin UI and the backend services. Its key features include:

1. **Schema-Driven Design** - The API is based on a well-defined GraphQL schema
2. **Service-Oriented Architecture** - Resolvers delegate to service objects
3. **Type Safety** - Generated code ensures type consistency
4. **Comprehensive Operations** - Supports all aspects of Hetty functionality
5. **Error Handling** - Consistent error reporting patterns

This architecture makes the API maintainable, extensible, and well-suited for the complex requirements of a security testing tool like Hetty.

---

# Page: Service Relationships

# Service Relationships

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/api/resolvers.go](pkg/api/resolvers.go)
- [pkg/proj/proj.go](pkg/proj/proj.go)
- [pkg/reqlog/reqlog.go](pkg/reqlog/reqlog.go)
- [pkg/sender/sender.go](pkg/sender/sender.go)
- [tools.go](tools.go)

</details>



This document describes how the various services in Hetty interact with each other. We'll cover the main services, their responsibilities, and the communication patterns between them. For information about the HTTP proxy and MITM capabilities specifically, see [HTTP Proxy and MITM](#3.2).

## Core Services Overview

Hetty's architecture is built around several core services that work together to provide HTTP interception, logging, and manipulation capabilities:

```mermaid
graph TD
    subgraph "Core Services"
        ProjectService["proj.Service"]
        RequestLogService["reqlog.Service"]
        InterceptService["intercept.Service"]
        SenderService["sender.Service"]
        Scope["scope.Scope"]
    end
    
    subgraph "Storage"
        Repository["Repository Interface"]
    end
    
    subgraph "HTTP Components"
        Proxy["HTTP Proxy"]
        GraphQL["GraphQL API"]
    end
    
    ProjectService --> RequestLogService
    ProjectService --> InterceptService
    ProjectService --> SenderService
    ProjectService --> Scope
    
    RequestLogService --> Repository
    SenderService --> Repository
    ProjectService --> Repository
    
    Proxy --> RequestLogService
    Proxy --> InterceptService
    
    GraphQL --> ProjectService
    GraphQL --> RequestLogService
    GraphQL --> InterceptService
    GraphQL --> SenderService
    
    SenderService --> RequestLogService
```

The core services are:

1. **Project Service** (`proj.Service`): Central coordinator that manages projects and configures other services based on project settings.

2. **Request Log Service** (`reqlog.Service`): Logs HTTP requests and responses, providing request and response modifiers that act as middleware for the proxy.

3. **Intercept Service** (`intercept.Service`): Intercepts HTTP requests and responses for inspection and modification.

4. **Sender Service** (`sender.Service`): Creates and sends custom HTTP requests, with ability to clone requests from the request log.

5. **Scope** (`scope.Scope`): Defines rules for which requests are in scope for processing, used by other services to filter requests.

Sources: [pkg/proj/proj.go:24-32](), [pkg/reqlog/reqlog.go:54-60](), [pkg/sender/sender.go:33-40]()

## Project Service as Coordinator

The Project Service acts as the central coordinator for all other services, configuring them when projects are opened or settings are changed:

```mermaid
graph TD
    subgraph "Project Service"
        ProjService["proj.Service"]
        ProjOpenProject["OpenProject()"]
        ProjUpdateInterceptSettings["UpdateInterceptSettings()"]
        ProjSetScopeRules["SetScopeRules()"]
        ProjSetRequestLogFindFilter["SetRequestLogFindFilter()"]
        ProjSetSenderRequestFindFilter["SetSenderRequestFindFilter()"]
    end
    
    subgraph "Request Log Service"
        ReqLogService["reqlog.Service"]
        ReqLogSetActiveProjectID["SetActiveProjectID()"]
        ReqLogSetBypassOutOfScopeRequests["SetBypassOutOfScopeRequests()"]
        ReqLogSetFindReqsFilter["SetFindReqsFilter()"]
    end
    
    subgraph "Intercept Service"
        InterceptService["intercept.Service"]
        InterceptUpdateSettings["UpdateSettings()"]
    end
    
    subgraph "Sender Service"
        SenderService["sender.Service"]
        SenderSetActiveProjectID["SetActiveProjectID()"]
        SenderSetFindReqsFilter["SetFindReqsFilter()"]
    end
    
    subgraph "Scope"
        ScopeObj["scope.Scope"]
        ScopeSetRules["SetRules()"]
    end
    
    ProjOpenProject --> ReqLogSetActiveProjectID
    ProjOpenProject --> ReqLogSetBypassOutOfScopeRequests
    ProjOpenProject --> ReqLogSetFindReqsFilter
    ProjOpenProject --> InterceptUpdateSettings
    ProjOpenProject --> SenderSetActiveProjectID
    ProjOpenProject --> SenderSetFindReqsFilter
    ProjOpenProject --> ScopeSetRules
    
    ProjUpdateInterceptSettings --> InterceptUpdateSettings
    
    ProjSetScopeRules --> ScopeSetRules
    
    ProjSetRequestLogFindFilter --> ReqLogSetFindReqsFilter
    
    ProjSetSenderRequestFindFilter --> SenderSetFindReqsFilter
```

Key interactions:

- When a project is opened via `OpenProject()`, the Project Service configures all other services with the project's settings
- When intercept settings are updated via `UpdateInterceptSettings()`, the Project Service updates both the stored settings and the Intercept Service's runtime settings
- When scope rules are changed via `SetScopeRules()`, the Project Service updates both the stored rules and the Scope object's runtime state
- Similar patterns are followed for request log filters and sender request filters

Sources: [pkg/proj/proj.go:148-187](), [pkg/proj/proj.go:283-302](), [pkg/proj/proj.go:219-235]()

## Service Initialization

Services in Hetty are initialized in a specific order to ensure proper dependency management:

```mermaid
sequenceDiagram
    participant Main as "Main Application"
    participant Repository as "Repository"
    participant Scope as "scope.Scope"
    participant InterceptSvc as "intercept.Service"
    participant ReqLogSvc as "reqlog.Service"
    participant SenderSvc as "sender.Service"
    participant ProjectSvc as "proj.Service"
    
    Main->>Repository: Initialize
    Main->>Scope: Initialize
    Main->>InterceptSvc: Initialize
    
    Main->>ReqLogSvc: Initialize
    Note over ReqLogSvc: With Scope and Repository
    
    Main->>SenderSvc: Initialize
    Note over SenderSvc: With Scope, Repository, and ReqLogSvc
    
    Main->>ProjectSvc: Initialize
    Note over ProjectSvc: With Repository, InterceptSvc, ReqLogSvc, SenderSvc, and Scope
```

The Project Service is initialized last with references to all other services, allowing it to coordinate them. This initialization pattern ensures that services with dependencies are initialized after the services they depend on.

Sources: [pkg/proj/proj.go:79-88](), [pkg/reqlog/reqlog.go:76-89](), [pkg/sender/sender.go:59-72]()

## HTTP Request Flow Through Services

HTTP traffic flows through multiple services in Hetty. The following diagram illustrates how a typical request/response cycle moves through the system:

```mermaid
sequenceDiagram
    participant Browser as "Browser"
    participant Proxy as "HTTP Proxy"
    participant ReqLogSvc as "reqlog.Service"
    participant InterceptSvc as "intercept.Service"
    participant Target as "Target Server"
    participant Repository as "Repository"
    
    Browser->>Proxy: HTTP Request
    Proxy->>ReqLogSvc: RequestModifier
    
    alt Request in Scope
        ReqLogSvc->>Repository: Store Request Log
        Note over ReqLogSvc: Apply reqlog.ID to request context
    end
    
    ReqLogSvc->>Proxy: Modified Request
    
    alt Intercept Enabled & Matches Filter
        Proxy->>InterceptSvc: Intercept Request
        InterceptSvc-->>Browser: Show Request (via UI)
        Browser-->>InterceptSvc: Modify Request
        InterceptSvc->>Proxy: Modified Request
    end
    
    Proxy->>Target: Forward Request
    Target->>Proxy: HTTP Response
    
    alt Intercept Enabled & Matches Filter
        Proxy->>InterceptSvc: Intercept Response
        InterceptSvc-->>Browser: Show Response (via UI)
        Browser-->>InterceptSvc: Modify Response
        InterceptSvc->>Proxy: Modified Response
    end
    
    Proxy->>ReqLogSvc: ResponseModifier
    
    alt Request was Logged
        ReqLogSvc->>Repository: Store Response Log
    end
    
    ReqLogSvc->>Proxy: Modified Response
    Proxy->>Browser: HTTP Response
```

Key components of this flow:

1. The Request Log Service's `RequestModifier` and `ResponseModifier` functions act as middleware in the proxy chain
2. The Intercept Service can pause processing to allow user inspection and modification
3. Scoping rules determine which requests are logged or processed
4. Request context is used to track request IDs across the middleware chain

Sources: [pkg/reqlog/reqlog.go:112-188](), [pkg/reqlog/reqlog.go:190-230]()

## GraphQL API Integration

The GraphQL API serves as the interface between the frontend and the Hetty services:

```mermaid
graph TD
    subgraph "API Layer"
        Resolver["api.Resolver"]
        QueryResolver["queryResolver"]
        MutationResolver["mutationResolver"]
    end
    
    subgraph "Core Services"
        ProjectService["proj.Service"]
        RequestLogService["reqlog.Service"]
        InterceptService["intercept.Service"]
        SenderService["sender.Service"]
    end
    
    subgraph "Client Applications"
        AdminUI["Admin UI"]
    end
    
    AdminUI -- "GraphQL Queries" --> QueryResolver
    AdminUI -- "GraphQL Mutations" --> MutationResolver
    
    QueryResolver --> Resolver
    MutationResolver --> Resolver
    
    Resolver -- "Contains references to" --> ProjectService
    Resolver -- "Contains references to" --> RequestLogService
    Resolver -- "Contains references to" --> InterceptService
    Resolver -- "Contains references to" --> SenderService
    
    Resolver -- "HTTPRequestLogs()" --> RequestLogService
    Resolver -- "ActiveProject()" --> ProjectService
    Resolver -- "InterceptedRequests()" --> InterceptService
    Resolver -- "SenderRequests()" --> SenderService
    
    Resolver -- "CreateProject()" --> ProjectService
    Resolver -- "ModifyRequest()" --> InterceptService
    Resolver -- "SendRequest()" --> SenderService
```

The `Resolver` struct contains references to all core services:

```
type Resolver struct {
    ProjectService    *proj.Service
    RequestLogService *reqlog.Service
    InterceptService  *intercept.Service
    SenderService     *sender.Service
}
```

This structure allows the GraphQL resolvers to direct operations to the appropriate service. For example:
- The query resolver for HTTP request logs calls `RequestLogService.FindRequests()`
- The mutation resolver for modifying intercepted requests calls `InterceptService.ModifyRequest()`
- The mutation resolver for creating projects calls `ProjectService.CreateProject()`

Sources: [pkg/api/resolvers.go:42-47](), [pkg/api/resolvers.go:57-77](), [pkg/api/resolvers.go:555-577]()

## Configuration Flow 

When a project is opened or settings are changed, the configuration flows from the Project Service to the other services:

```mermaid
graph TD
    subgraph "User Actions"
        OpenProject["Open Project"]
        UpdateSettings["Update Settings"]
    end
    
    subgraph "Project Service"
        ProjectSvc["proj.Service"]
    end
    
    subgraph "Storage"
        Repository["Repository"]
    end
    
    subgraph "Service Configuration"
        ReqLogConfig["reqlog.Service Configuration"]
        InterceptConfig["intercept.Service Configuration"]
        SenderConfig["sender.Service Configuration"]
        ScopeConfig["scope.Scope Configuration"]
    end
    
    OpenProject --> ProjectSvc
    UpdateSettings --> ProjectSvc
    
    ProjectSvc -- "Read Project" --> Repository
    ProjectSvc -- "Update Project" --> Repository
    
    ProjectSvc -- "Configure" --> ReqLogConfig
    ProjectSvc -- "Configure" --> InterceptConfig
    ProjectSvc -- "Configure" --> SenderConfig
    ProjectSvc -- "Configure" --> ScopeConfig
```

When `OpenProject()` is called, the Project Service:

1. Loads the project from the repository
2. Sets active project ID on the Request Log Service and Sender Service
3. Configures the Intercept Service with the project's intercept settings
4. Sets scope rules on the Scope object
5. Sets the appropriate filters on both the Request Log Service and Sender Service

This centralized configuration management ensures consistent settings across services and persists these settings across application restarts.

Sources: [pkg/proj/proj.go:148-187](), [pkg/proj/proj.go:237-256](), [pkg/proj/proj.go:258-277]()

## Service Dependencies

The Hetty services have dependencies on each other that determine their initialization order and interaction patterns:

| Service | Dependencies | Dependent Services |
|---------|--------------|-------------------|
| Project Service | Repository, Intercept Service, Request Log Service, Sender Service, Scope | None (top-level coordinator) |
| Request Log Service | Repository, Scope | Sender Service, Project Service |
| Intercept Service | None | Project Service |
| Sender Service | Repository, Scope, Request Log Service | Project Service |
| Scope | None | Request Log Service, Sender Service, Project Service |

These dependencies create a hierarchical relationship where:
- The Project Service sits at the top as the coordinator
- The Request Log Service and Scope are fundamental services used by most other services
- The Sender Service depends on the Request Log Service for cloning requests

Sources: [pkg/proj/proj.go:24-32](), [pkg/reqlog/reqlog.go:54-60](), [pkg/sender/sender.go:33-40]()

## Summary

Hetty's service architecture follows a coordinator pattern where:

1. The Project Service acts as the central coordinator for all other services
2. Services maintain their own state but are configured by the Project Service
3. HTTP traffic flows through a chain of middleware provided by the services
4. The GraphQL API integrates with all services to provide a unified interface
5. Configuration changes flow from the Project Service to the other services

This design provides a clean separation of concerns while ensuring that services can work together effectively to handle HTTP traffic interception, modification, and analysis.

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin/.eslintrc.json](admin/.eslintrc.json)
- [admin/next.config.js](admin/next.config.js)
- [admin/package.json](admin/package.json)
- [admin/src/pages/_app.tsx](admin/src/pages/_app.tsx)
- [admin/src/pages/index.tsx](admin/src/pages/index.tsx)
- [admin/src/pages/proxy/index.tsx](admin/src/pages/proxy/index.tsx)
- [admin/src/pages/proxy/logs/index.tsx](admin/src/pages/proxy/logs/index.tsx)
- [admin/tsconfig.json](admin/tsconfig.json)
- [admin/yarn.lock](admin/yarn.lock)

</details>



This document provides a comprehensive overview of Hetty's web-based admin interface, focusing on its architecture, components, and key features. For information about the HTTP proxy implementation itself, see [HTTP Proxy and MITM](#3.2), and for storage mechanisms, see [Database and Storage](#3.3).

## UI Technologies

Hetty's admin interface is built as a modern single-page application (SPA) using the following technologies:

| Technology | Purpose |
|------------|---------|
| Next.js | React framework for the admin interface |
| Material UI | Component library for UI elements |
| Apollo Client | GraphQL client for data fetching |
| Emotion | CSS-in-JS styling solution |
| Monaco Editor | Code editor for HTTP requests |

Sources: [admin/package.json:13-32]()

## UI Architecture

### Overall Structure

The admin interface follows a standard Next.js application structure with centralized state management through React Context API and data fetching via GraphQL.

```mermaid
flowchart TD
    subgraph "Admin UI Architecture"
        Browser["Web Browser"] --> NextApp["Next.js App (_app.tsx)"]
        
        NextApp --> ApolloProvider["Apollo Provider"]
        NextApp --> ContextProviders["Context Providers"]
        NextApp --> ThemeProvider["MUI Theme Provider"]
        
        ApolloProvider --> GraphQLAPI["GraphQL API"]
        
        ContextProviders --> ActiveProjectContext["Active Project Context"]
        ContextProviders --> InterceptedRequestsContext["Intercepted Requests Context"]
        
        NextApp --> Pages["Pages (index, proxy, etc.)"]
        Pages --> Layout["Layout Component"]
        
        Layout --> MainContent["Main Content (Page-specific)"]
        Layout --> Navigation["Navigation"]
    end
```

Sources: [admin/src/pages/_app.tsx:1-46]()

### Page Structure

The admin interface is organized into several main pages, each serving a specific function:

```mermaid
flowchart LR
    subgraph "Page Structure"
        Home["Home (/)"] --> Projects["Projects (/projects)"]
        Home --> Proxy["Proxy Setup (/proxy)"]
        Proxy --> ProxyLogs["Proxy Logs (/proxy/logs)"]
        Proxy --> Intercept["Request Interception (/proxy/intercept)"]
        Projects --> ProjectDetails["Project Details (/projects/[id])"]
        Home --> Sender["Request Sender (/sender)"]
        Home --> Scope["Scope Configuration (/scope)"]
    end
```

Sources: [admin/src/pages/index.tsx:1-56](), [admin/src/pages/proxy/index.tsx:1-22](), [admin/src/pages/proxy/logs/index.tsx:1-13]()

### Component Structure

Hetty's UI uses a hierarchical component structure to organize functionality:

```mermaid
component
    subgraph "Component Hierarchy"
        App["App Component (_app.tsx)"] --> Layout["Layout Component"]
        Layout --> NavBar["Navigation Bar"]
        Layout --> PageContent["Page Content"]
        
        PageContent --> RequestLogs["Request Logs Component"]
        PageContent --> RequestInterceptor["Request Interceptor"]
        PageContent --> RequestSender["Request Sender"]
        PageContent --> ProjectManagement["Project Management"]
        PageContent --> ScopeSettings["Scope Settings"]
        
        RequestLogs --> RequestTable["Request Table"]
        RequestLogs --> RequestDetails["Request Details"]
        RequestLogs --> ResponseViewer["Response Viewer"]
        
        RequestInterceptor --> InterceptRules["Intercept Rules"]
        RequestInterceptor --> InterceptedList["Intercepted Requests List"]
        RequestInterceptor --> RequestEditor["Request Editor"]
        
        RequestSender --> HttpMethodSelector["HTTP Method Selector"]
        RequestSender --> UrlInput["URL Input"]
        RequestSender --> HeadersEditor["Headers Editor"]
        RequestSender --> BodyEditor["Body Editor"]
    end
```

Sources: [admin/src/pages/_app.tsx:24-46]()

## Key UI Features

### Layout System

All pages in the admin interface share a common layout that provides consistent navigation and structure. The Layout component accepts a `page` enum to indicate which section is active and renders the appropriate content.

```mermaid
flowchart TD
    subgraph "Layout System"
        LayoutComponent["Layout Component"] --> AppBar["App Bar"]
        LayoutComponent --> Drawer["Navigation Drawer"]
        LayoutComponent --> MainContent["Main Content Area"]
        LayoutComponent --> StatusBar["Status Bar"]
        
        AppBar --> ProjectSelector["Project Selector"]
        AppBar --> Title["Page Title"]
        AppBar --> ActionButtons["Action Buttons"]
        
        Drawer --> NavItems["Navigation Items"]
        NavItems --> HomeLink["Home"]
        NavItems --> ProjectsLink["Projects"]
        NavItems --> ProxyLink["Proxy"]
        NavItems --> LogsLink["Logs"]
        NavItems --> SenderLink["Sender"]
        NavItems --> ScopeLink["Scope"]
    end
```

Sources: [admin/src/pages/index.tsx:11-52](), [admin/src/pages/proxy/logs/index.tsx:6-8](), [admin/src/pages/proxy/index.tsx:10-17]()

### State Management

The admin interface uses React Context API for global state management:

| Context | Purpose |
|---------|---------|
| ActiveProjectContext | Manages the currently selected project |
| InterceptedRequestsContext | Manages intercepted HTTP requests |
| Apollo Client | Manages GraphQL query/mutation state |

Sources: [admin/src/pages/_app.tsx:9-11](), [admin/src/pages/_app.tsx:35-41]()

### GraphQL Integration

Hetty's admin interface uses Apollo Client to communicate with the backend GraphQL API:

```mermaid
sequenceDiagram
    participant UI as "Admin UI Components"
    participant Apollo as "Apollo Client"
    participant API as "GraphQL API"
    participant Backend as "Hetty Backend Services"
    
    UI->>Apollo: Execute query/mutation
    Apollo->>API: HTTP request
    API->>Backend: Process request
    Backend->>API: Return data
    API->>Apollo: Return response
    Apollo->>UI: Update UI with data
```

Sources: [admin/src/pages/_app.tsx:26](), [admin/src/pages/_app.tsx:34]()

## UI Workflow Examples

### HTTP Request Logs

The Request Logs page shows HTTP traffic captured by the proxy:

```mermaid
flowchart TD
    subgraph "Request Logs Workflow"
        User["User"] -->|"Views"| LogsPage["Proxy Logs Page"]
        LogsPage -->|"Displays"| RequestTable["Request Table"]
        RequestTable -->|"Lists"| RequestItems["Request Items"]
        RequestItems -->|"Click"| RequestDetails["Request/Response Details"]
        RequestDetails -->|"Shows"| RequestView["Request View"]
        RequestDetails -->|"Shows"| ResponseView["Response View"]
        RequestView -->|"Contains"| Headers["Headers"]
        RequestView -->|"Contains"| Body["Request Body"]
        ResponseView -->|"Contains"| StatusCode["Status Code"]
        ResponseView -->|"Contains"| ResponseHeaders["Response Headers"]
        ResponseView -->|"Contains"| ResponseBody["Response Body"]
    end
```

Sources: [admin/src/pages/proxy/logs/index.tsx:1-13]()

### Project Management

Projects provide a way to organize different testing sessions:

```mermaid
flowchart TD
    subgraph "Project Management Workflow"
        User["User"] -->|"Visits"| ProjectsPage["Projects Page"]
        ProjectsPage -->|"Shows"| ProjectList["Project List"]
        ProjectsPage -->|"Create"| NewProject["New Project Dialog"]
        NewProject -->|"Submit"| CreateProject["Create Project Mutation"]
        ProjectList -->|"Select"| ActiveProject["Set Active Project"]
        ProjectList -->|"Delete"| DeleteProject["Delete Project"]
    end
```

Sources: [admin/src/pages/_app.tsx:35]()

## UI Components Deep Dive

### Material UI Integration

Hetty uses Material UI (MUI) v5 for UI components, with a custom theme for consistent styling:

```mermaid
flowchart TD
    subgraph "Material UI Integration"
        ThemeProvider["ThemeProvider"] -->|"Applies"| Theme["Custom Theme"]
        Theme -->|"Defines"| ColorPalette["Color Palette"]
        Theme -->|"Defines"| Typography["Typography"]
        Theme -->|"Defines"| Spacing["Spacing"]
        Theme -->|"Defines"| ComponentStyles["Component Styles"]
        
        Components["MUI Components"] -->|"Use"| Theme
        Components -->|"Include"| Buttons["Buttons"]
        Components -->|"Include"| Tables["Tables"]
        Components -->|"Include"| Tabs["Tabs"]
        Components -->|"Include"| TextFields["Text Fields"]
        Components -->|"Include"| Dialogs["Dialogs"]
    end
```

Sources: [admin/src/pages/_app.tsx:3-4](), [admin/src/pages/_app.tsx:37-38]()

### Monaco Editor

The admin interface uses Monaco Editor (the same editor that powers VS Code) for editing request bodies and viewing response data with syntax highlighting:

| Feature | Description |
|---------|-------------|
| Syntax Highlighting | For JSON, HTML, XML, and other formats |
| Request Editing | Editing request bodies before sending |
| Response Viewing | Viewing formatted response data |
| Code Completion | Intelligent code suggestions |

Sources: [admin/package.json:18-19](), [admin/package.json:27]()

## Development Guidelines

### Project Structure

The admin UI follows a structured organization pattern:

```
admin/
├── src/
│   ├── pages/            # Next.js pages
│   ├── features/         # Feature components
│   ├── lib/              # Utility functions
│   │   ├── graphql/      # GraphQL queries/mutations
│   │   ├── mui/          # Material UI customization
│   │   └── contexts/     # React contexts
│   └── components/       # Reusable UI components
```

Sources: [admin/tsconfig.json:1-26]()

### Data Flow

Data flows through the UI in a predictable pattern:

```mermaid
flowchart LR
    subgraph "UI Data Flow"
        User["User Action"] -->|"Triggers"| Event["Event Handler"]
        Event -->|"Executes"| GraphQLOp["GraphQL Operation"]
        GraphQLOp -->|"Updates"| Cache["Apollo Cache"]
        Cache -->|"Updates"| ReactState["React State/Context"]
        ReactState -->|"Re-renders"| Components["UI Components"]
        Components -->|"Displays to"| UserView["User View"]
    end
```

Sources: [admin/package.json:14]()

## Conclusion

Hetty's admin interface provides a modern, feature-rich UI for interacting with the HTTP toolkit's capabilities. The Next.js and Material UI foundation offers a responsive and intuitive experience, while Apollo Client integration enables efficient data exchange with the backend GraphQL API.

For more details on specific UI features, refer to the corresponding feature documentation pages: [Request Logs UI](#4.2), [Request Sender](#4.3), [Request Interception](#4.4), and [Project Management](#4.5).

---

# Page: Admin Interface Overview

# Admin Interface Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin/.eslintrc.json](admin/.eslintrc.json)
- [admin/package.json](admin/package.json)
- [admin/src/pages/_app.tsx](admin/src/pages/_app.tsx)
- [admin/src/pages/index.tsx](admin/src/pages/index.tsx)
- [admin/src/pages/proxy/index.tsx](admin/src/pages/proxy/index.tsx)
- [admin/src/pages/proxy/logs/index.tsx](admin/src/pages/proxy/logs/index.tsx)
- [admin/tsconfig.json](admin/tsconfig.json)
- [admin/yarn.lock](admin/yarn.lock)

</details>



This document provides a comprehensive overview of Hetty's administrative web interface, which serves as the primary means for users to interact with the toolkit's features. The admin interface enables users to manage projects, view HTTP request logs, intercept and modify HTTP traffic, send custom HTTP requests, and configure scope settings. For information about the underlying HTTP proxy implementation, see [HTTP Proxy and MITM](#3.2).

## Technology Stack

Hetty's admin interface is built using modern web technologies:

| Component | Technology |
|-----------|------------|
| Framework | Next.js |
| UI Library | Material UI (MUI) |
| State Management | Apollo Client (GraphQL) |
| Styling | Emotion (CSS-in-JS) |
| Code Editing | Monaco Editor |
| Component Architecture | React |

Sources: [admin/package.json:13-32]()

## Admin Interface Architecture

The admin interface follows a modern React application architecture with a clear separation of concerns. It's built as a client-side application that communicates with Hetty's backend through a GraphQL API.

```mermaid
graph TD
    subgraph "Browser"
        User["User"] --> AdminUI["Admin UI (Next.js App)"]
    end
    
    subgraph "Admin UI Architecture"
        AdminUI --> Apollo["Apollo Client"]
        Apollo --> GraphQL["GraphQL API"]
        
        AdminUI --> Providers["Context Providers"]
        Providers --> ActiveProject["ActiveProjectProvider"]
        Providers --> InterceptedReqs["InterceptedRequestsProvider"]
        Providers --> ThemeProvider["MUI ThemeProvider"]
        
        AdminUI --> Pages["Next.js Pages"]
        Pages --> HomeP["Home (/)"]
        Pages --> ProjectsP["Projects (/projects)"]
        Pages --> ProxyLogsP["Proxy Logs (/proxy/logs)"]
        Pages --> ProxyP["Proxy Setup (/proxy)"]
        Pages --> SenderP["Request Sender (/sender)"]
        Pages --> InterceptP["Intercept (/intercept)"]
        
        AdminUI --> Components["UI Components"]
        Components --> Layout["Layout"]
        Components --> RequestLogComp["RequestLogs"]
        Components --> RequestEditor["RequestEditor"]
        Components --> ProjectManager["ProjectManager"]
    end
    
    GraphQL --> HettyBackend["Hetty Backend"]
```

Sources: [admin/src/pages/_app.tsx:1-46](), [admin/package.json:13-32]()

## Application Initialization

When the admin interface loads, it initializes several key providers that enable core functionality:

```mermaid
graph TD
    App["MyApp (_app.tsx)"] --> EmotionCache["Emotion CacheProvider"]
    EmotionCache --> Apollo["ApolloProvider"]
    Apollo --> ProjectCtx["ActiveProjectProvider"]
    ProjectCtx --> InterceptCtx["InterceptedRequestsProvider"]
    InterceptCtx --> MUITheme["ThemeProvider"]
    MUITheme --> CSSBaseline["CssBaseline"]
    MUITheme --> PageComponent["Page Component"]
```

This provider hierarchy ensures that:
- Apollo client is available for GraphQL operations
- Active project context is accessible throughout the application
- Intercepted requests can be managed
- MUI theming is consistently applied

Sources: [admin/src/pages/_app.tsx:24-46]()

## Page Structure

All pages in the admin interface follow a consistent structure implemented through the `Layout` component:

```mermaid
graph TD
    PageComponent["Page Component"] --> Layout["Layout Component"]
    Layout --> AppBar["App Bar"]
    Layout --> NavDrawer["Navigation Drawer"]
    Layout --> MainContent["Main Content Area"]
    
    AppBar --> Logo["Hetty Logo"]
    AppBar --> ProjectSelector["Project Selector"]
    
    NavDrawer --> NavItems["Navigation Items"]
    NavItems --> HomeNav["Home"]
    NavItems --> ProjectsNav["Projects"]
    NavItems --> ProxyLogsNav["Proxy Logs"]
    NavItems --> ProxySetupNav["Proxy Setup"]
    NavItems --> SenderNav["Request Sender"]
    NavItems --> InterceptNav["Intercept"]
    
    MainContent --> PageTitle["Page Title"]
    MainContent --> PageContent["Page-Specific Content"]
```

Each page component uses the Layout component, passing the current page identifier and title:

```typescript
<Layout page={Page.ProxyLogs} title="Proxy logs">
  <RequestLogs />
</Layout>
```

Sources: [admin/src/pages/index.tsx:10-53](), [admin/src/pages/proxy/logs/index.tsx:1-13](), [admin/src/pages/proxy/index.tsx:8-21]()

## Key Pages and Features

### Home Page

The home page provides a welcome message and quick access to the project management functionality.

Sources: [admin/src/pages/index.tsx:1-57]()

### Project Management

Projects in Hetty organize related HTTP requests, scope rules, and interceptor settings. The project management page allows users to create, switch between, and configure projects.

### Proxy Logs

The proxy logs page displays HTTP requests and responses captured by the proxy. It provides filtering, searching, and detailed viewing of request and response data.

```mermaid
graph TD
    ProxyLogsPage["Proxy Logs Page"] --> RequestLogs["RequestLogs Component"]
    RequestLogs --> Filters["Filtering Controls"]
    RequestLogs --> LogTable["Request Table"]
    RequestLogs --> DetailPane["Detail Pane"]
    
    LogTable --> LogEntries["Log Entry Rows"]
    LogEntries --> Method["HTTP Method"]
    LogEntries --> URL["URL"]
    LogEntries --> Status["Status"]
    LogEntries --> Time["Timestamp"]
    
    DetailPane --> RequestDetail["Request Details"]
    DetailPane --> ResponseDetail["Response Details"]
    
    RequestDetail --> ReqHeaders["Headers"]
    RequestDetail --> ReqBody["Body (Monaco Editor)"]
    
    ResponseDetail --> RespHeaders["Headers"]
    ResponseDetail --> RespBody["Body (Monaco Editor)"]
```

Sources: [admin/src/pages/proxy/logs/index.tsx:1-13]()

### Proxy Setup

The proxy setup page provides configuration options for the HTTP proxy, though as indicated in the code, some features are still under development.

Sources: [admin/src/pages/proxy/index.tsx:1-22]()

## GraphQL Integration

The admin interface uses Apollo Client to communicate with Hetty's GraphQL API:

```mermaid
graph TD
    Component["React Component"] --> UseQuery["useQuery Hook"]
    Component --> UseMutation["useMutation Hook"]
    
    UseQuery --> ApolloClient["Apollo Client"]
    UseMutation --> ApolloClient
    
    ApolloClient --> GraphQLRequest["GraphQL Request"]
    GraphQLRequest --> HettyAPI["Hetty GraphQL API"]
    
    HettyAPI --> CoreServices["Hetty Core Services"]
    CoreServices --> DB["Database"]
```

The Apollo client is initialized in the `useApollo` hook and provided to the entire application via the ApolloProvider.

Sources: [admin/src/pages/_app.tsx:26-34](), [admin/package.json:12-15]()

## Context System

Hetty's admin interface uses React Context for state management in several key areas:

1. **Active Project Context**: Maintains the currently selected project across the application
2. **Intercepted Requests Context**: Manages the state of requests being intercepted

This approach allows components throughout the application to access and update shared state without prop drilling.

Sources: [admin/src/pages/_app.tsx:35-42]()

## UI Component Architecture

The admin interface is built using Material UI components, customized with Emotion for styling:

```mermaid
graph TD
    subgraph "Component Architecture"
        Page["Page Component"] --> Layout["Layout (MUI Components)"]
        Layout --> MUIComponents["MUI Components"]
        MUIComponents --> Typography["Typography"]
        MUIComponents --> Buttons["Buttons"]
        MUIComponents --> Tables["Tables"]
        MUIComponents --> Tabs["Tabs"]
        MUIComponents --> Dialogs["Dialogs"]
        MUIComponents --> AppBar["AppBar"]
        MUIComponents --> Drawer["Drawer"]
        
        Layout --> EmotionStyling["Emotion CSS-in-JS"]
        EmotionStyling --> Theme["MUI Theme"]
    end
```

Sources: [admin/package.json:14-22](), [admin/src/pages/index.tsx:2-46]()

## Special Features

### Monaco Editor Integration

For editing HTTP request and response bodies, Hetty uses Monaco Editor, the same editor that powers VS Code:

```mermaid
graph TD
    RequestEditor["Request Editor Component"] --> Monaco["Monaco Editor"]
    Monaco --> Languages["Language Support"]
    Languages --> JSON["JSON"]
    Languages --> HTML["HTML"]
    Languages --> JavaScript["JavaScript"]
    Languages --> XML["XML"]
    Languages --> PlainText["Plain Text"]
    
    Monaco --> Features["Editor Features"]
    Features --> Syntax["Syntax Highlighting"]
    Features --> Formatting["Code Formatting"]
    Features --> IntelliSense["IntelliSense"]
```

Sources: [admin/package.json:18-27]()

## Development and Build Process

The admin interface includes several npm scripts for development, building, and code generation:

| Script | Purpose |
|--------|---------|
| `dev` | Start Next.js development server |
| `build` | Build the production application |
| `start` | Start the production server |
| `export` | Generate static HTML export |
| `generate` | Generate TypeScript types from GraphQL schema |
| `lint` | Run ESLint for code quality |

Sources: [admin/package.json:5-12]()

## Conclusion

Hetty's admin interface provides a modern, responsive web application for interacting with the HTTP toolkit's core functionality. Built with Next.js and Material UI, it offers a clean, intuitive interface for managing projects, viewing HTTP traffic, intercepting requests, and sending custom HTTP requests. The application architecture follows best practices for React development, with clear separation of concerns, context-based state management, and GraphQL for data fetching.

---

# Page: Request Logs UI

# Request Logs UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin/src/features/Layout.tsx](admin/src/features/Layout.tsx)
- [admin/src/features/reqlog/components/RequestLogs.tsx](admin/src/features/reqlog/components/RequestLogs.tsx)
- [admin/src/lib/ActiveProjectContext.tsx](admin/src/lib/ActiveProjectContext.tsx)
- [admin/src/lib/components/RequestsTable.tsx](admin/src/lib/components/RequestsTable.tsx)
- [admin/src/lib/components/ResponseTabs.tsx](admin/src/lib/components/ResponseTabs.tsx)

</details>



## Overview

The Request Logs UI is a core component of Hetty's web interface that displays HTTP requests captured by the proxy. It provides a real-time view of all intercepted traffic, allowing users to inspect request and response details, search through logs, and interact with captured requests. For information about sending custom HTTP requests, see [Request Sender](#4.3), and for details on intercepting and modifying requests in real-time, see [Request Interception](#4.4).

Sources: [admin/src/features/reqlog/components/RequestLogs.tsx:31-137]()

## UI Structure

The Request Logs UI follows a split-pane layout design to maximize usability and information density:

```mermaid
graph TD
    subgraph "RequestLogs Component"
        A["Search Bar"] --> B["Main Interface"]
        C["Actions Menu"] --> B
        
        subgraph "SplitPane"
            B --> D["RequestsTable"]
            B --> E["LogDetail"]
        end
    end
    
    F["useHttpRequestLogsQuery"] --> D
```

Sources: [admin/src/features/reqlog/components/RequestLogs.tsx:96-136]()

The interface is split horizontally, with the top portion showing a table of captured HTTP requests and the bottom portion displaying detailed information about the currently selected request. This split-pane layout allows users to browse through requests while maintaining context of the selected item's details.

## Request Table Component

The Request Table displays captured HTTP requests in a tabular format with the following columns:

| Column | Description |
|--------|-------------|
| Method | HTTP method (GET, POST, PUT, etc.) |
| Origin | Domain and protocol of the request URL |
| Path | URL path including query parameters and hash |
| Status | HTTP status code and reason (if response received) |
| Actions | Quick action buttons (e.g., "Copy to Sender") |

```mermaid
classDiagram
    class "RequestsTable" {
        +requests: HttpRequest[]
        +activeRowId?: string
        +actionsCell?: function
        +onRowClick?: function
        +onContextMenu?: function
    }
    
    class "HttpRequest" {
        +id: string
        +url: string
        +method: HttpMethod
        +response?: HttpResponse
    }
    
    class "HttpResponse" {
        +statusCode: number
        +statusReason: string
        +body?: string
    }
    
    "RequestsTable" --> "HttpRequest" : displays
    "HttpRequest" --> "HttpResponse" : may have
```

Sources: [admin/src/lib/components/RequestsTable.tsx:70-128]()

The table features:
- Sticky header for easy navigation when scrolling through many entries
- Row highlighting for the currently selected request
- Visual indicators for HTTP status codes
- Context menu for additional actions
- Real-time updates through polling (every 1000ms)

## Request Detail View

When a request is selected from the table, its details are displayed in the bottom panel using the `LogDetail` component. This view provides comprehensive information about both the request and its response.

```mermaid
graph TD
    subgraph "LogDetail Component"
        A["Request Details"] --> B["Headers Tab"]
        A --> C["Body Tab"]
        
        D["Response Details"] --> E["Headers Tab"]
        D --> F["Body Tab"]
    end
    
    G["ResponseTabs"] --> D
    H["Editor"] --> C
    H --> F
```

Sources: [admin/src/lib/components/ResponseTabs.tsx:29-76]()

The detail view displays:
- Request URL, method, and protocol
- Request headers in a key-value table format
- Request body with appropriate syntax highlighting based on content type
- Response status code and reason
- Response headers in a key-value table format
- Response body with syntax highlighting for common formats (JSON, HTML, etc.)

The body content is displayed in a Monaco editor component that provides:
- Syntax highlighting based on Content-Type
- Code folding for structured data
- Search functionality
- Readable formatting for common content types

## Key Features

### Real-time Updates

The Request Logs UI uses a polling mechanism to regularly fetch new request logs from the server, ensuring the display remains current with ongoing HTTP traffic:

```typescript
const { data } = useHttpRequestLogsQuery({
  pollInterval: 1000,
});
```

Sources: [admin/src/features/reqlog/components/RequestLogs.tsx:34-36]()

### Copy to Sender

Users can quickly copy any captured request to the Sender feature for modification and replay:

1. By clicking the copy icon in the actions column
2. By right-clicking a request and selecting "Copy request to Sender" from the context menu

This functionality creates a new Sender request based on the selected HTTP request log and notifies the user with a snackbar message containing a link to edit the request in the Sender.

Sources: [admin/src/features/reqlog/components/RequestLogs.tsx:38-65](), [admin/src/features/reqlog/components/RequestLogs.tsx:76-94]()

### Search Functionality

The Search component (not fully visible in the provided code) allows filtering the request logs to find specific entries based on criteria such as URL, method, or status code.

Sources: [admin/src/features/reqlog/components/RequestLogs.tsx:99-101]()

## Integration with Other Components

The Request Logs UI is integrated into the main application through the Layout component, which provides navigation and context for the current active project:

```mermaid
graph TD
    subgraph "Main Application"
        A["Layout"] --> B["Navigation Menu"]
        A --> C["Main Content Area"]
        
        B --> D["Logs Link"]
        B --> E["Other Navigation Items"]
        
        C --> F["RequestLogs Component"]
    end
    
    G["ActiveProjectContext"] --> F
    H["GraphQL Queries"] --> F
    
    F --> I["UserInteraction"]
    I --> J["Router Navigation"]
```

Sources: [admin/src/features/Layout.tsx:211-219]()

The Request Logs UI is only enabled when there is an active project, which is managed through the `ActiveProjectContext`. The navigation link to the logs page is disabled when no project is active.

## Technical Implementation Details

### Component Structure

The `RequestLogs` component is the main entry point for the Request Logs UI. It:
1. Queries for HTTP request logs using GraphQL
2. Maintains state for the selected request
3. Handles user interactions like row selection and context menu operations
4. Composes other components like Search, Actions, RequestsTable, and LogDetail

### Data Flow

1. HTTP requests are captured by the proxy
2. Request data is stored in the database
3. The UI polls for updates using GraphQL
4. When a user selects a request, the router updates to include the request ID in the query parameters
5. The LogDetail component uses this ID to fetch and display detailed information

### Key GraphQL Operations

The component uses these GraphQL operations:
- `useHttpRequestLogsQuery` - Fetches the list of HTTP request logs
- `useCreateSenderRequestFromHttpRequestLogMutation` - Creates a new Sender request from a selected HTTP request log

Sources: [admin/src/features/reqlog/components/RequestLogs.tsx:24](), [admin/src/features/reqlog/components/RequestLogs.tsx:38-44]()

## Usage Examples

### Viewing Request Details

1. Browse to the Logs page through the navigation menu
2. Click on any request in the table to select it
3. View request and response details in the bottom panel
4. Switch between body and headers tabs to explore different aspects of the request/response

### Copying a Request to Sender

1. Find a request of interest in the logs table
2. Click the copy icon in the actions column or right-click and select "Copy request to Sender"
3. A notification appears confirming the request was copied
4. Click the "Edit in Sender" link to navigate to the Sender page with the copied request

---

# Page: Request Sender

# Request Sender

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin/src/features/intercept/components/EditRequest.tsx](admin/src/features/intercept/components/EditRequest.tsx)
- [admin/src/features/sender/components/EditRequest.tsx](admin/src/features/sender/components/EditRequest.tsx)
- [admin/src/lib/components/Editor.tsx](admin/src/lib/components/Editor.tsx)
- [admin/src/lib/components/KeyValuePair.tsx](admin/src/lib/components/KeyValuePair.tsx)
- [admin/src/lib/components/Response.tsx](admin/src/lib/components/Response.tsx)
- [pkg/api/models.go](pkg/api/models.go)

</details>



The Request Sender is a core feature of the Hetty HTTP toolkit that allows users to create, edit, and send custom HTTP requests. Unlike the proxy functionality which intercepts existing traffic (see [Request Interception](#4.4)), the Request Sender provides a dedicated interface for crafting requests from scratch or based on previously captured requests. This component is particularly useful for API testing, exploring web services, and debugging HTTP interactions.

## Component Architecture

The Request Sender is built around the `EditRequest` component which serves as the main container and orchestrator for the feature.

```mermaid
graph TD
    subgraph "RequestSenderComponents"
        EditRequest["EditRequest Component"]
        UrlBar["UrlBar Component"]
        RequestTabs["RequestTabs Component"]
        ResponseViewer["Response Component"]
        SplitPane["SplitPane Component"]
        
        EditRequest --> UrlBar
        EditRequest --> SplitPane
        SplitPane --> RequestTabs
        SplitPane --> ResponseViewer
        
        RequestTabs --> QueryParams["Query Parameters Tab"]
        RequestTabs --> Headers["Headers Tab"]
        RequestTabs --> Body["Request Body Tab"]
        
        ResponseViewer --> ResponseStatus["Response Status"]
        ResponseViewer --> ResponseTabs["ResponseTabs Component"]
    end
    
    subgraph "GraphQLOperations"
        GetRequest["useGetSenderRequestQuery"]
        CreateRequest["useCreateOrUpdateSenderRequestMutation"]
        SendRequest["useSendRequestMutation"]
    end
    
    EditRequest <--> GetRequest
    EditRequest <--> CreateRequest
    EditRequest <--> SendRequest
```

Sources:
- [admin/src/features/sender/components/EditRequest.tsx:25-218]()
- [admin/src/lib/components/Response.tsx:1-38]()

## User Interface Layout

The Request Sender UI is organized into a form section at the top and a split pane below that divides the request editor and response viewer.

```mermaid
flowchart TD
    subgraph "RequestSenderLayout"
        direction TB
        FormSection["Form Section"]
        SplitPane["Split Pane Section"]
        
        FormSection --> UrlBar["URL Bar with Method Selector"]
        FormSection --> SendButton["Send Button"]
        FormSection --> NewRequestButton["New Request FAB"]
        
        SplitPane --> RequestSide["Left Side: Request Editor"]
        SplitPane --> ResponseSide["Right Side: Response Viewer"]
        
        RequestSide --> QueryParamsTable["Key-Value Pairs Table"]
        RequestSide --> HeadersTable["Key-Value Pairs Table"]
        RequestSide --> BodyEditor["Monaco Editor Component"]
        
        ResponseSide --> ResponseStatusDisplay["Status Code & Reason"]
        ResponseSide --> ResponseHeadersTable["Key-Value Pairs Table"]
        ResponseSide --> ResponseBodyDisplay["Monaco Editor Component"]
    end
```

Sources:
- [admin/src/features/sender/components/EditRequest.tsx:152-216]()
- [admin/src/lib/components/KeyValuePair.tsx:46-185]()

## Data Flow

When using the Request Sender, data flows through several components in a specific sequence:

```mermaid
sequenceDiagram
    participant User
    participant UI as "EditRequest Component"
    participant GraphQL as "GraphQL API"
    participant Backend as "Hetty Backend"
    participant Server as "Target Server"
    
    User->>UI: Configure request parameters
    User->>UI: Click "Send" button
    UI->>GraphQL: createOrUpdateSenderRequest mutation
    Note right of GraphQL: Stores request in database
    GraphQL->>Backend: Save request
    Backend-->>GraphQL: Return request ID
    GraphQL-->>UI: Return request details
    
    UI->>GraphQL: sendRequest mutation with ID
    GraphQL->>Backend: Execute stored request
    Backend->>Server: Forward HTTP request
    Server-->>Backend: Return HTTP response
    Backend-->>GraphQL: Store and return response
    GraphQL-->>UI: Return response data
    UI->>User: Display formatted response
```

Sources:
- [admin/src/features/sender/components/EditRequest.tsx:102-139]()

## Key Component Details

### EditRequest Component

The main container component that manages:
- State for all request parameters (method, URL, headers, body)
- Form submission and request sending logic
- Response display
- New request creation

This component uses several React hooks to manage state:

```typescript
const [method, setMethod] = useState(defaultMethod);
const [url, setURL] = useState("");
const [proto, setProto] = useState(defaultProto);
const [queryParams, setQueryParams] = useState<KeyValuePair[]>(emptyKeyPair);
const [headers, setHeaders] = useState<KeyValuePair[]>(emptyKeyPair);
const [body, setBody] = useState("");
const [response, setResponse] = useState<...>(null);
```

Sources:
- [admin/src/features/sender/components/EditRequest.tsx:31-37]()
- [admin/src/features/sender/components/EditRequest.tsx:75]()

### Key-Value Pair Editing

The `KeyValuePair` component provides a consistent interface for editing HTTP headers and query parameters:

| Feature | Implementation |
|---------|---------------|
| Inline editing | Input fields for both keys and values |
| Add functionality | Automatically adds a new row when the last row is edited |
| Delete functionality | Provides delete buttons that appear on hover |
| Table layout | Organized in a clean tabular format |

Sources:
- [admin/src/lib/components/KeyValuePair.tsx:35-185]()
- [admin/src/features/sender/components/EditRequest.tsx:38-58]()

### URL Handling

When a URL is entered or modified:

1. The URL state is updated
2. Query parameters are automatically extracted using `queryParamsFromURL`
3. The query parameters table is populated with these parameters
4. When query parameters are edited in the table, the URL is updated to match

Sources:
- [admin/src/features/sender/components/EditRequest.tsx:60-73]()

## Request Workflow

The process of sending a request follows a two-step process:

1. **Create/Update Request**:
   - `createOrUpdateRequestAndSend` is called on form submission
   - This calls `createOrUpdateSenderRequestMutation` with the current form values
   - Request data is stored in the database

2. **Send Request**:
   - After successful creation/update, `sendRequestAndPushRoute` is called
   - This calls `sendRequestMutation` with the request ID
   - On success, it navigates to the sender page with the request ID

This two-step approach allows Hetty to maintain a history of sent requests.

Sources:
- [admin/src/features/sender/components/EditRequest.tsx:102-134]()
- [admin/src/features/sender/components/EditRequest.tsx:136-139]()

## Response Handling

The Response component displays:
- HTTP status code and reason phrase
- Response headers in a table format
- Response body with syntax highlighting based on content type

The Editor component automatically detects the language for syntax highlighting based on the Content-Type header (e.g., JSON, HTML, JavaScript).

Sources:
- [admin/src/lib/components/Response.tsx:12-36]()
- [admin/src/lib/components/Editor.tsx:13-46]()

## New Request Creation

Users can create a new request by clicking the floating action button (FAB) in the bottom right corner. This action:
- Resets all form fields to their default values
- Clears any existing response
- Navigates to a clean URL

```typescript
const handleNewRequest = () => {
  setURL("");
  setMethod(defaultMethod);
  setProto(defaultProto);
  setQueryParams(emptyKeyPair);
  setHeaders(emptyKeyPair);
  setBody("");
  setResponse(null);
  router.push(`/sender`);
};
```

Sources:
- [admin/src/features/sender/components/EditRequest.tsx:141-150]()
- [admin/src/features/sender/components/EditRequest.tsx:154-160]()

## Integration Points

The Request Sender integrates with other Hetty components in several ways:

1. **Project Context**:
   - Sender requests are stored in the context of the current project
   - This allows organization of different requests for different testing scenarios

2. **Request History**:
   - Previously sent requests can be loaded and edited
   - Uses the `useGetSenderRequestQuery` hook to fetch existing requests

3. **Request Logs**:
   - Supports using requests from the Request Logs as templates
   - Can load a request based on `sourceRequestLogID`

Sources:
- [admin/src/features/sender/components/EditRequest.tsx:76-97]()
- [admin/src/features/sender/components/EditRequest.tsx:104-115]()

The Request Sender provides a powerful interface for crafting and sending HTTP requests while maintaining a history of interactions. For related functionality, see [Request Logs UI](#4.2) for viewing captured HTTP traffic and [Request Interception](#4.4) for modifying requests in transit.

---

# Page: Request Interception

# Request Interception

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin/src/features/intercept/components/EditRequest.tsx](admin/src/features/intercept/components/EditRequest.tsx)
- [admin/src/features/reqlog/components/Search.tsx](admin/src/features/reqlog/components/Search.tsx)
- [admin/src/features/sender/components/EditRequest.tsx](admin/src/features/sender/components/EditRequest.tsx)
- [admin/src/lib/components/Editor.tsx](admin/src/lib/components/Editor.tsx)
- [admin/src/lib/components/KeyValuePair.tsx](admin/src/lib/components/KeyValuePair.tsx)
- [admin/src/lib/components/Response.tsx](admin/src/lib/components/Response.tsx)
- [pkg/api/models.go](pkg/api/models.go)
- [pkg/proxy/intercept/filter.go](pkg/proxy/intercept/filter.go)
- [pkg/reqlog/search.go](pkg/reqlog/search.go)
- [pkg/sender/search.go](pkg/sender/search.go)

</details>



Request Interception is a core feature of Hetty that allows users to view and modify HTTP requests and responses before they reach their destination. This functionality is essential for security testing, debugging, and analyzing web traffic. This page describes the request interception UI components and the underlying backend mechanisms that make this feature possible.

For information about the HTTP proxy implementation that enables interception, see [HTTP Proxy and MITM](#3.2). For details about the request logs interface where you can view past traffic, see [Request Logs UI](#4.2).

## Interception Workflow

When enabled, request interception creates a pause in the normal flow of HTTP traffic, allowing users to inspect and modify requests before they're sent to servers and responses before they're returned to clients.

```mermaid
sequenceDiagram
    participant Client as "Client (Browser)"
    participant Proxy as "MITM Proxy"
    participant Intercept as "Interceptor Service"
    participant UI as "Admin UI"
    participant Target as "Target Server"
    
    Client->>Proxy: HTTP(S) Request
    
    Proxy->>Intercept: Check against request filter
    
    alt Request matches filter
        Intercept->>Proxy: Hold request
        Intercept-->>UI: Display in intercept UI
        
        Note over UI: User edits request
        
        UI->>Intercept: Send modified request
        Intercept->>Proxy: Forward modified request
    else Request doesn't match filter
        Intercept->>Proxy: Pass through unchanged
    end
    
    Proxy->>Target: Forward request
    Target->>Proxy: HTTP(S) Response
    
    Proxy->>Intercept: Check against response filter
    
    alt Response matches filter
        Intercept->>Proxy: Hold response
        Intercept-->>UI: Display in intercept UI
        
        Note over UI: User edits response
        
        UI->>Intercept: Send modified response
        Intercept->>Proxy: Forward modified response
    else Response doesn't match filter
        Intercept->>Proxy: Pass through unchanged
    end
    
    Proxy->>Client: Return response
```

Sources:
- [pkg/proxy/intercept/filter.go:70-228]()
- [pkg/proxy/intercept/filter.go:281-435]()
- [admin/src/features/intercept/components/EditRequest.tsx:29-141]()

## Intercept UI Components

The request interception UI provides a comprehensive interface for viewing and modifying intercepted traffic.

```mermaid
graph TD
    subgraph "Intercept UI Architecture"
        EditRequest["EditRequest Component"]
        UrlBar["UrlBar"]
        ActionButtons["Action Buttons"]
        
        subgraph "Request Editing"
            RequestTabs["RequestTabs"]
            QueryParams["Query Parameters Editor"]
            ReqHeaders["Request Headers Editor"]
            ReqBody["Request Body Editor"]
        end
        
        subgraph "Response Editing"
            ResponseTabs["ResponseTabs"]
            ResHeaders["Response Headers Editor"]
            ResBody["Response Body Editor"]
            ResponseStatus["Status Information"]
        end
    end
    
    EditRequest -->|"Contains"| UrlBar
    EditRequest -->|"Contains"| ActionButtons
    EditRequest -->|"Contains"| RequestTabs
    EditRequest -->|"Contains"| ResponseTabs
    
    RequestTabs -->|"Contains"| QueryParams
    RequestTabs -->|"Contains"| ReqHeaders
    RequestTabs -->|"Contains"| ReqBody
    
    ResponseTabs -->|"Contains"| ResHeaders
    ResponseTabs -->|"Contains"| ResBody
    ResponseTabs -->|"Contains"| ResponseStatus
    
    subgraph "Data Flow"
        InterceptContext["InterceptedRequestsContext"]
        GraphQL["GraphQL Mutations"]
    end
    
    InterceptContext -->|"Provides data"| EditRequest
    EditRequest -->|"Modify/Cancel requests"| GraphQL
```

Sources:
- [admin/src/features/intercept/components/EditRequest.tsx:1-367]()
- [admin/src/lib/components/Response.tsx:1-39]()
- [admin/src/lib/components/KeyValuePair.tsx:1-188]()

### Main Interface Elements

The interception UI consists of the following key components:

1. **URL Bar**: Displays and allows editing of the request URL, HTTP method, and protocol
2. **Action Buttons**: Buttons to send modified requests/responses or cancel interception
3. **Request Tabs**: Interface for editing different parts of the request
4. **Response Tabs**: Interface for editing different parts of the response

When a request or response is intercepted, it appears in the EditRequest component, where users can modify it before forwarding.

#### Request Editing Features

Users can modify the following aspects of an intercepted request:

| Feature | Description | UI Component |
|---------|-------------|-------------|
| URL | Modify the request URL | UrlBar |
| Query Parameters | Add, edit, or remove query parameters | KeyValuePairTable |
| HTTP Method | Change the HTTP method (GET, POST, etc.) | UrlBar |
| Headers | Add, edit, or remove request headers | KeyValuePairTable |
| Body | Edit the request body content | Editor |

Sources:
- [admin/src/features/intercept/components/EditRequest.tsx:54-73]()
- [admin/src/features/intercept/components/EditRequest.tsx:241-335]()

#### Response Editing Features

For intercepted responses, users can modify:

| Feature | Description | UI Component |
|---------|-------------|-------------|
| Headers | Add, edit, or remove response headers | KeyValuePairTable |
| Body | Edit the response body content | Editor |
| Status | View status code and reason (editing planned) | ResponseStatus |

Sources:
- [admin/src/features/intercept/components/EditRequest.tsx:76-81]()
- [admin/src/features/intercept/components/EditRequest.tsx:335-360]()
- [admin/src/lib/components/Response.tsx:12-36]()

## Backend Interception Mechanism

The request interception backend is responsible for filtering, holding, and modifying HTTP traffic.

```mermaid
graph TB
    subgraph "Intercept Backend Architecture"
        MITMProxy["MITM HTTP Proxy"]
        InterceptService["Intercept Service"]
        Repository["Repository"]
        
        subgraph "Filter Engine"
            RequestFilter["Request Filter"]
            ResponseFilter["Response Filter"]
            FilterExpression["Filter Expression Parser"]
        end
    end
    
    MITMProxy -->|"Passes requests"| RequestFilter
    RequestFilter -->|"Match"| InterceptService
    InterceptService -->|"Store intercepted"| Repository
    
    MITMProxy -->|"Passes responses"| ResponseFilter
    ResponseFilter -->|"Match"| InterceptService
    
    FilterExpression -->|"Provides matching logic"| RequestFilter
    FilterExpression -->|"Provides matching logic"| ResponseFilter
    
    subgraph "External Components"
        ScopeManager["Scope Manager"]
        AdminUI["Admin UI"]
    end
    
    ScopeManager -->|"Influences"| RequestFilter
    AdminUI -->|"Configure filters"| InterceptService
    AdminUI -->|"Modify intercepted traffic"| InterceptService
```

Sources:
- [pkg/proxy/intercept/filter.go:17-40]()
- [pkg/proxy/intercept/filter.go:43-68]()

### Filtering Logic

The interception system uses sophisticated filtering to determine which requests and responses should be intercepted. The filtering mechanism supports:

1. **Property Matching**: Filter based on URL, method, headers, body, status code
2. **Pattern Matching**: Use regular expressions for flexible matching
3. **Logical Operations**: Combine conditions with AND, OR, NOT operators
4. **Scope Integration**: Only intercept requests within defined scope

The filter expression language allows complex matching criteria:

```
# Example filter expressions
method == "POST" AND headers["Content-Type"] =~ "application/json"
url =~ "admin" OR url =~ "login"
statusCode >= 400
```

#### Request Filtering

Request filtering evaluates HTTP requests against configured filter expressions. It can match on:

- HTTP Protocol (`proto`)
- URL (`url`)
- Method (`method`)
- Request body (`body`)
- Headers (`headers`)

Sources:
- [pkg/proxy/intercept/filter.go:70-224]()
- [pkg/proxy/intercept/filter.go:17-40]()

#### Response Filtering

Response filtering evaluates HTTP responses against filter expressions, matching on:

- HTTP Protocol (`proto`)
- Status code (`statusCode`)
- Status reason (`statusReason`)
- Response body (`body`)
- Headers (`headers`)

Sources:
- [pkg/proxy/intercept/filter.go:281-435]()
- [pkg/proxy/intercept/filter.go:43-68]()

## Using the Interception Feature

### Intercepted Request Flow

When a request is intercepted:

1. The request appears in the intercept UI
2. User can view and modify URL, method, headers, and body
3. User clicks "Send" to forward the modified request or "Cancel" to drop it
4. If sent, the request continues to the target server

### Intercepted Response Flow

When a response is intercepted:

1. The response appears in the intercept UI
2. User can view and modify headers and body
3. User clicks "Receive" to forward the modified response or "Cancel" to drop it
4. If received, the response continues to the client

Sources:
- [admin/src/features/intercept/components/EditRequest.tsx:142-193]()
- [admin/src/features/intercept/components/EditRequest.tsx:196-238]()

### Request Modification Actions

The EditRequest component provides several actions for handling intercepted requests and responses:

| Action | Description | Function |
|--------|-------------|----------|
| Send | Forward modified request to server | `modifyRequest` mutation |
| Cancel | Drop the intercepted request | `cancelRequest` mutation |
| Receive | Forward modified response to client | `modifyResponse` mutation |
| Cancel | Drop the intercepted response | `cancelResponse` mutation |

Sources:
- [admin/src/features/intercept/components/EditRequest.tsx:142-193]()
- [admin/src/features/intercept/components/EditRequest.tsx:196-238]()

## Integration with Other Systems

Request interception integrates with several other components of Hetty:

1. **MITM Proxy**: The proxy intercepts and forwards HTTP traffic
2. **Scope System**: Defines which requests are in scope for interception
3. **Project Settings**: Stores interception configuration for each project
4. **Request Logs**: Records all traffic, including intercepted and modified requests

This integration allows for a powerful workflow where users can:
- Define a scope for testing
- Configure specific interception rules
- Intercept and modify relevant traffic
- Review the full history of requests in the logs

Sources:
- [pkg/reqlog/search.go:1-275]()
- [pkg/sender/search.go:1-268]()

## Configuration Options

Interception settings can be accessed through the Settings page of the Hetty admin interface. The configuration includes:

1. Enable/disable request interception
2. Enable/disable response interception
3. Request filter expression
4. Response filter expression
5. Scope integration options

The filter expressions follow the same syntax used in the request logs search functionality, providing a consistent experience across Hetty's features.

Sources:
- [admin/src/features/reqlog/components/Search.tsx:1-175]()
- [admin/src/features/intercept/components/EditRequest.tsx:298-304]()

---

# Page: Project Management

# Project Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin/src/features/Layout.tsx](admin/src/features/Layout.tsx)
- [admin/src/features/reqlog/components/RequestLogs.tsx](admin/src/features/reqlog/components/RequestLogs.tsx)
- [admin/src/lib/ActiveProjectContext.tsx](admin/src/lib/ActiveProjectContext.tsx)
- [admin/src/lib/components/RequestsTable.tsx](admin/src/lib/components/RequestsTable.tsx)
- [admin/src/lib/components/ResponseTabs.tsx](admin/src/lib/components/ResponseTabs.tsx)

</details>



This document describes Hetty's project management functionality, which provides the organizational foundation for all testing activities within the application. It covers the project data model, user interface, and integration with other system components. For information about specific features that operate within the context of projects, see [Request Logs UI](#4.2), [Request Sender](#4.3), and [Request Interception](#4.4).

## Project Data Model

Projects in Hetty encapsulate all related HTTP testing data under a single entity, following this data structure:

```mermaid
classDiagram
    class Project {
        ulid ID
        string Name
        boolean IsActive
        ProjectSettings settings
    }
    
    class ProjectSettings {
        InterceptSettings interceptSettings
    }
    
    class InterceptSettings {
        boolean RequestsEnabled
        boolean ResponsesEnabled
        string RequestFilter
        string ResponseFilter
    }
    
    class HTTPRequestLog {
        ulid ID
        ulid ProjectID
        string URL
        string Method
        string Proto
        array Headers
        string Body
        timestamp Timestamp
    }
    
    class ScopeRule {
        regexp URL
        regexp Header
        regexp Body
    }
    
    Project "1" -- "1" ProjectSettings : has
    Project "1" -- "*" HTTPRequestLog : contains
    Project "1" -- "*" ScopeRule : configures
    ProjectSettings "1" -- "1" InterceptSettings : includes
```

Each project has a unique ULID identifier, name, and active status flag. Projects contain HTTP request logs and scope rules, with associated settings including interception configuration.

Sources:
- High-level data model from the architecture overview diagrams

## Project Management Interface

The project management interface allows users to create, select, and manage projects:

```mermaid
flowchart TD
    A["User"] --> B["Navigation Bar"]
    B --> C["Projects Page (/projects)"]
    C --> D["Projects List"]
    D --> E["Project Actions"]
    E --> F["Create Project"]
    E --> G["Switch Active Project"]
    E --> H["Delete Project"]
    G --> I["Active Project Context"]
    I --> J["Enable Feature UI"]
    
    subgraph "Features dependent on Active Project"
        J --> K["Request Logs"]
        J --> L["Request Interception"]
        J --> M["Request Sender"]
        J --> N["Scope Management"]
    end
```

The Projects page is accessed via the navigation sidebar in the Layout component, allowing users to create new projects, switch between existing projects, and delete projects that are no longer needed.

Sources:
- [admin/src/features/Layout.tsx:253-262]()

## Active Project Context

Hetty uses React's context API to track and provide access to the currently active project throughout the application:

```mermaid
flowchart TD
    A["ActiveProjectProvider"] --> B["useActiveProjectQuery"]
    B --> C["GraphQL API"]
    C --> D["Project Service (Backend)"]
    A --> E["ActiveProjectContext.Provider"]
    E --> F["Child Components"]
    F --> G["useActiveProject() Hook"]
    G --> H["activeProject: Project | null"]
```

The `ActiveProjectContext` module exports:

1. `ActiveProjectProvider` - A component that fetches the active project and provides it to child components
2. `useActiveProject()` - A hook that components can use to access the active project

This implementation allows any component in the application to access the currently active project.

Sources:
- [admin/src/lib/ActiveProjectContext.tsx:1-20]()
- [admin/src/features/Layout.tsx:142]()

## Feature Dependencies

Most features in Hetty depend on having an active project and are disabled until a project is selected:

```mermaid
flowchart LR
    A["Project Management"] --> B["Active Project Context"]
    B --> C["Layout Component"]
    C -->|"disabled={!activeProject}"| D["Request Logs"]
    C -->|"disabled={!activeProject}"| E["Intercept"]
    C -->|"disabled={!activeProject}"| F["Sender"]
    C -->|"disabled={!activeProject}"| G["Scope"]
```

This dependency is enforced in the Layout component, which disables navigation items when no project is active:

```tsx
<Link href="/proxy/logs" passHref>
  <ListItemButton key="proxyLogs" disabled={!activeProject} selected={page === Page.ProxyLogs}>
    <Tooltip title="Proxy logs">
      <ListItemIcon>
        <FormatListBulletedIcon />
      </ListItemIcon>
    </Tooltip>
    <ListItemText primary="Logs" />
  </ListItemButton>
</Link>
```

Sources:
- [admin/src/features/Layout.tsx:212-220]()
- [admin/src/features/Layout.tsx:222-232]()
- [admin/src/features/Layout.tsx:233-242]()
- [admin/src/features/Layout.tsx:243-252]()

## Project Service Architecture

The backend Project Service coordinates other services based on project settings:

```mermaid
flowchart TD
    A["Project Service"] --> B["HTTP Request Log Service"]
    A --> C["Interception Service"]
    A --> D["Sender Service"]
    A --> E["Scope Rules Service"]
    
    subgraph "Repository Layer"
        F["Repository Interface"]
        F --> G["BoltDB"]
        F --> H["SQLite"]
    end
    
    A --> F
    B --> F
    C --> F
    D --> F
    E --> F
```

Key responsibilities of the Project Service include:
- Creating and managing projects
- Setting the active project
- Configuring other services based on project settings
- Coordinating data persistence through the Repository interface

Sources:
- Architecture overview diagrams

## Database Schema

Projects and related data are stored in the database with the following relationships:

```mermaid
erDiagram
    Project ||--o{ HTTPRequestLog : contains
    Project ||--o{ SenderRequest : contains
    Project ||--o{ ScopeRule : configures
    Project ||--|| ProjectSettings : has
    
    HTTPRequestLog ||--o| HTTPResponseLog : has
    SenderRequest ||--o| HTTPResponseLog : has
```

This structure ensures that all data related to a project is properly associated and can be managed together. When a project is deleted, all its associated data is also removed from the database.

Sources:
- Overview diagrams provided

## Project Management Workflow

The typical workflow for working with projects in Hetty follows these steps:

1. Create a new project or select an existing one from the Projects page
2. The selected project becomes the active project in the `ActiveProjectContext`
3. Feature UI components become enabled once an active project exists
4. All actions performed in the application (requests, interception, etc.) are associated with the active project
5. Users can switch between projects to work on different testing scenarios

This project-centric approach allows users to maintain separate testing environments for different target applications or testing scenarios.

Sources:
- [admin/src/features/Layout.tsx]()
- [admin/src/lib/ActiveProjectContext.tsx]()

## Conclusion

The Project Management system in Hetty provides a fundamental organizational structure that:

1. Isolates testing activities into separate contexts
2. Associates related data (logs, requests, rules) with specific projects
3. Enables switching between different testing scenarios
4. Controls access to features based on project selection

Projects are a prerequisite for using most Hetty features, which remain disabled until a project is activated.

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [go.mod](go.mod)
- [go.sum](go.sum)

</details>



This guide provides comprehensive information for developers who want to build, modify, or contribute to the Hetty HTTP toolkit. It covers the development environment setup, project structure, architecture, and guidelines for extending the application. For information about using Hetty, please refer to the [Overview](#1) page. For technical architecture details, see the [System Architecture](#3) page.

## Development Environment Setup

### Prerequisites

To develop Hetty, you'll need the following tools installed:

- Go 1.23 or later
- Node.js 16.13 or later
- Yarn package manager
- Git

### Obtaining the Source Code

Clone the repository from GitHub:

```bash
git clone https://github.com/dstotijn/hetty
cd hetty
```

Sources: [go.mod:3-5]()

## Project Structure

Hetty follows a structured approach to organizing its codebase:

```
hetty/
├── admin/                # Next.js-based web UI
├── cmd/                  # Application entry points
│   └── hetty/            # Main binary
├── pkg/                  # Core packages
│   ├── api/              # GraphQL API implementation
│   ├── db/               # Database implementations
│   ├── proxy/            # MITM HTTP proxy
│   ├── log/              # Request logging
│   ├── project/          # Project management
│   ├── scope/            # Scope rule management
│   ├── intercept/        # Request/response interception
│   └── sender/           # Request sender
```

## Building from Source

### Building the Admin UI

The admin interface is a Next.js application that needs to be built and exported before building the Go binary:

```bash
# Build the admin UI
cd admin
yarn install --frozen-lockfile
yarn run export
mv dist ../cmd/hetty/admin
cd ..
```

### Building the Go Binary

After building the admin UI, you can build the Go binary:

```bash
# Build the Go binary
go build ./cmd/hetty
```

Alternatively, you can use the provided Makefile to build everything at once:

```bash
make build
```

To clean up build artifacts:

```bash
make clean
```

Sources: [Makefile:4-19](), [Dockerfile:5-22]()

## Development Architecture

### High-Level Architecture

Below is a diagram showing the key components of Hetty and their relationships:

```mermaid
graph TD
    subgraph "Application Structure"
        main["main.go (Entry Point)"]
        server["HTTP Server"]
        graphql["GraphQL API"]
        proxy["MITM Proxy"]
        db[(Database)]
    end

    subgraph "Core Services"
        project["project.Service"]
        reqlog["log.Service"]
        intercept["intercept.Service"]
        sender["sender.Service"]
        scope["scope.Service"]
    end

    main --> server
    main --> db
    server --> graphql
    server --> proxy
    
    graphql --> project
    graphql --> reqlog
    graphql --> intercept
    graphql --> sender
    graphql --> scope
    
    proxy --> reqlog
    proxy --> intercept
    
    project --> db
    reqlog --> db
    intercept --> db
    sender --> db
    scope --> db
```

Sources: [go.mod:7-19]()

### Request Flow

This diagram illustrates how HTTP requests flow through the system:

```mermaid
sequenceDiagram
    participant Browser as "Browser"
    participant Proxy as "proxy.MITMProxy"
    participant Logger as "log.Service"
    participant Interceptor as "intercept.Service"
    participant Target as "Target Website"
    participant DB as "BoltDB/SQLite"
    
    Browser->>Proxy: HTTP Request
    
    Proxy->>Logger: Process Request
    Logger->>DB: Store Request
    
    alt Interception Enabled
        Proxy->>Interceptor: Intercept Request
        Interceptor-->>DB: Store Pending Request
        note over Interceptor: Wait for user modification
        Interceptor->>Proxy: Modified Request
    end
    
    Proxy->>Target: Forward Request
    Target->>Proxy: HTTP Response
    
    alt Interception Enabled
        Proxy->>Interceptor: Intercept Response
        Interceptor-->>DB: Store Pending Response
        note over Interceptor: Wait for user modification
        Interceptor->>Proxy: Modified Response
    end
    
    Proxy->>Logger: Process Response
    Logger->>DB: Store Response
    
    Proxy->>Browser: Return Response
```

Sources: [go.mod:7-19]()

## Docker Deployment

### Building with Docker

Hetty provides a multi-stage Dockerfile that builds both the admin UI and the Go application:

```bash
# Build with a specific version tag
docker build -t hetty:latest --build-arg HETTY_VERSION=1.0.0 .
```

### Running with Docker

```bash
# Run Hetty in Docker, exposing port 8080
docker run -p 8080:8080 hetty:latest
```

The Dockerfile uses a multi-stage build process:
1. Node.js stage: Builds the admin UI
2. Go stage: Builds the Go binary
3. Final stage: Creates a minimal Alpine-based image with just the binary

Sources: [Dockerfile:1-30]()

## Key Dependencies

Hetty relies on several third-party libraries:

| Dependency | Purpose |
|------------|---------|
| `github.com/99designs/gqlgen` | GraphQL server implementation |
| `github.com/gorilla/mux` | HTTP router for the server |
| `github.com/oklog/ulid` | Unique ID generation |
| `go.etcd.io/bbolt` | Key-value store database |
| `github.com/smallstep/truststore` | Certificate management |
| `go.uber.org/zap` | Structured logging |

Sources: [go.mod:7-19]()

## Database Schema

Hetty uses BoltDB (or SQLite) as its storage backend. The database organizes data in buckets with the following structure:

```mermaid
erDiagram
    Project {
        string ID
        string Name
        bool IsActive
    }
    
    Project ||--o{ RequestLog : contains
    Project ||--o{ SenderRequest : contains
    Project ||--o{ ScopeRule : configures
    
    RequestLog {
        string ID
        string ProjectID
        string URL
        string Method
        string Proto
        array Headers
        string Body
        timestamp Timestamp
    }
    
    RequestLog ||--o| ResponseLog : has
    
    ResponseLog {
        string ID
        string Proto
        int StatusCode
        string StatusReason
        array Headers
        string Body
    }
    
    SenderRequest {
        string ID
        string ProjectID
        string URL
        string Method
        string Body
    }
    
    ScopeRule {
        string Type
        string Value
        string ProjectID
    }
```

## Extending Hetty

### Adding a New Service

To add a new service to Hetty:

1. Create a new package in the `pkg/` directory
2. Implement your service with a clear interface
3. Register your service in the main application
4. Add GraphQL resolvers for any API endpoints

### Integration Points

Key integration points for extending Hetty:

1. **Proxy Middleware**: The MITM proxy supports middleware for request/response modification
2. **GraphQL Schema**: Extend the GraphQL schema to expose new functionality
3. **Admin UI Components**: Add new components to the React-based admin UI
4. **Project Settings**: Extend project settings to configure your new functionality

### Admin UI Development

For admin UI development:

```bash
cd admin
yarn install
yarn dev
```

This starts a development server with hot reloading for the admin interface.

## Testing

Run tests with the Go test command:

```bash
go test ./...
```

For specific packages:

```bash
go test ./pkg/proxy/...
```

## Troubleshooting Common Issues

1. **Admin UI not found**: Ensure you've built the admin UI and moved it to `cmd/hetty/admin`
2. **Certificate errors**: Check certificate generation and installation
3. **Database errors**: Verify file permissions for the database location

## Conclusion

This guide covered the essential aspects of developing and extending Hetty. For more detailed information about specific components, refer to the [System Architecture](#3) section of the wiki.

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [go.mod](go.mod)
- [go.sum](go.sum)

</details>



This document provides detailed instructions for building Hetty HTTP toolkit from source code. For information about deploying Hetty using Docker, see [Docker Deployment](#5.2).

## Prerequisites

Before building Hetty from source, ensure you have the following dependencies installed:

| Dependency | Minimum Version | Description |
|------------|-----------------|-------------|
| Go         | 1.17+           | Required to build the backend |
| Node.js    | 16.13+          | Required to build the admin UI |
| Yarn       | Latest          | Package manager for JavaScript dependencies |
| Make       | Latest          | Optional, simplifies the build process |

Sources: [Dockerfile:1-3](), [go.mod:3-5]()

## Build Architecture

Hetty consists of two main components that need to be built:

1. **Admin UI**: A web-based interface built with Next.js and React
2. **Backend**: A Go application that provides the core functionality

The following diagram illustrates how these components are structured and built:

```mermaid
flowchart TD
    subgraph "Source Code"
        GoSource["Go Source Files\n/cmd and /pkg directories"]
        JSSource["Admin UI Source Files\n/admin directory"]
    end

    subgraph "Build Process"
        YarnBuild["Build Admin UI\nyarn install && yarn run export"]
        GoBuild["Build Go Backend\ngo build ./cmd/hetty"]
    end

    subgraph "Build Artifacts"
        AdminDist["Admin UI Build\n/cmd/hetty/admin"]
        HettyBinary["Hetty Binary\n./hetty"]
    end

    JSSource --> YarnBuild
    YarnBuild --> AdminDist
    AdminDist --> GoBuild
    GoSource --> GoBuild
    GoBuild --> HettyBinary
```

Sources: [Makefile:4-13](), [Dockerfile:5-22]()

## Building Using Make

The simplest way to build Hetty is using the provided Makefile:

1. Clone the repository:
   ```
   git clone https://github.com/dstotijn/hetty.git
   cd hetty
   ```

2. Run the build command:
   ```
   make build
   ```

This will:
- Build the admin UI using Yarn
- Move the built admin files to the correct location
- Build the Go binary

The resulting binary will be created as `./hetty` in the root directory.

Sources: [Makefile:4-13]()

## Building Manually

If you prefer not to use Make, you can follow these steps manually:

1. Clone the repository:
   ```
   git clone https://github.com/dstotijn/hetty.git
   cd hetty
   ```

2. Build the admin UI:
   ```
   cd admin
   yarn install --frozen-lockfile
   yarn run export
   mkdir -p ../cmd/hetty/admin
   mv dist ../cmd/hetty/admin
   cd ..
   ```

3. Build the Go binary:
   ```
   go build ./cmd/hetty
   ```

Sources: [Makefile:8-13](), [Makefile:5-6]()

## Building with Docker

Hetty can also be built using Docker:

1. Clone the repository:
   ```
   git clone https://github.com/dstotijn/hetty.git
   cd hetty
   ```

2. Build using Docker:
   ```
   docker build -t hetty .
   ```

The Docker build process uses a multi-stage build to:
1. Build the admin UI in a Node.js container
2. Build the Go binary in a Go container
3. Create a minimal Alpine-based final image

```mermaid
flowchart TD
    subgraph "Docker Build Process"
        direction TB
        checkout["Clone Repository"]
        
        subgraph "Node.js Stage"
            npmInstall["Install Node Dependencies"]
            buildUI["Build Admin UI"]
        end
        
        subgraph "Go Stage"
            goMod["Download Go Dependencies"]
            copyUI["Copy Admin UI Build"]
            goBuild["Build Go Binary"]
        end
        
        subgraph "Final Stage"
            copyBinary["Copy Binary to Alpine Image"]
            finalImage["Final Docker Image"]
        end
    end
    
    checkout --> npmInstall
    npmInstall --> buildUI
    buildUI --> copyUI
    checkout --> goMod
    goMod --> goBuild
    copyUI --> goBuild
    goBuild --> copyBinary
    copyBinary --> finalImage
```

Sources: [Dockerfile:5-29]()

## Build Configuration

Hetty's build can be customized with several environment variables:

| Variable | Description | Default |
|----------|-------------|---------|
| `CGO_ENABLED` | Enable/disable cgo | 0 (disabled) |
| `NEXT_TELEMETRY_DISABLED` | Disable Next.js telemetry | 1 (disabled) |
| `HETTY_VERSION` | Version string to embed in binary | 0.0.0 |

You can set these variables before running the build commands, for example:

```
export HETTY_VERSION=1.0.0
make build
```

Sources: [Makefile:1-2](), [Dockerfile:14-15]()

## Project Structure

Understanding the project structure helps when building from source:

```mermaid
graph TD
    subgraph "Project Structure"
        root["Repository Root"]
        cmd["cmd/ - Command line applications"]
        pkg["pkg/ - Core packages"]
        admin["admin/ - Admin UI source code"]
        
        root --> cmd
        root --> pkg
        root --> admin
        
        cmd --> hettyCmd["cmd/hetty/ - Main application"]
        hettyCmd --> adminBuild["cmd/hetty/admin/ - Built admin UI files"]
        
        pkg --> proxy["pkg/proxy/ - HTTP proxy implementation"]
        pkg --> logger["pkg/reqlog/ - Request logging"]
        pkg --> project["pkg/project/ - Project management"]
        pkg --> api["pkg/api/ - GraphQL API"]
    end
```

When building, all admin UI files are compiled and placed in `cmd/hetty/admin` directory, which is then embedded in the final binary.

Sources: [Dockerfile:17-21](), [Makefile:12-13](), [.gitignore:1-6]()

## Cleaning Build Artifacts

To clean all build artifacts and start fresh:

```
make clean
```

This removes:
- The Hetty binary
- The built admin UI files
- Temporary build directories

Sources: [Makefile:15-19]()

## Troubleshooting

### Common Issues

1. **Missing admin UI files**:
   If you get errors about missing admin files, make sure the admin UI was built correctly and files were moved to `cmd/hetty/admin`.

2. **Go module issues**:
   If you encounter dependency issues, try:
   ```
   go mod tidy
   go mod download
   ```

3. **Node.js/Yarn issues**:
   Ensure you're using compatible Node.js and Yarn versions. The project is tested with Node.js 16.13+.

### Build Verification

To verify that your build was successful, run:

```
./hetty --help
```

You should see command-line help output showing available options.

Sources: [Dockerfile:13-22](), [go.mod:3-48]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)

</details>



This page provides detailed documentation on deploying the Hetty HTTP toolkit using Docker. The documentation covers building custom Docker images, running pre-built images, and configuring Hetty in containerized environments. For information on building Hetty from source without Docker, see [Building from Source](#5.1).

## Overview of Docker Deployment

Hetty provides Docker support through a multi-stage build process defined in its Dockerfile. This approach ensures a minimal final image while maintaining a clean build process.

```mermaid
flowchart TD
    subgraph "Docker Deployment Process"
        A["Node.js Alpine Image"] -->|"Build Admin UI"| B["UI Build Artifacts"]
        C["Golang Alpine Image"] -->|"Build Hetty Binary"| D["Hetty Binary"]
        B -->|"Copy UI artifacts"| C
        D -->|"Copy binary"| E["Final Alpine Image"]
    end
```

Sources: [Dockerfile:1-30]()

## Docker Image Architecture

The Hetty Docker image is constructed using a multi-stage build approach to minimize the final image size while ensuring a clean build environment.

```mermaid
flowchart TD
    subgraph "Multi-Stage Build Architecture"
        A["node-builder\n(Node.js Alpine)"] -->|"Builds admin UI"| B["Admin UI Artifacts"]
        C["go-builder\n(Golang Alpine)"] -->|"Builds Hetty binary"| D["Hetty Binary"]
        B -->|"Copy to go-builder"| C
        D -->|"Copy to final image"| E["Final Alpine Image\n(Production Image)"]
    end
    
    subgraph "Key Build Arguments"
        F["GO_VERSION=1.17"]
        G["NODE_VERSION=16.13"]
        H["ALPINE_VERSION=3.15"]
        I["HETTY_VERSION=0.0.0"]
    end
```

The Docker build process consists of three main stages:

1. **node-builder stage**: Builds the admin UI frontend
2. **go-builder stage**: Compiles the Hetty binary with embedded admin UI
3. **Final stage**: Creates a minimal production image

Sources: [Dockerfile:1-30](), [.dockerignore:1-8]()

## Building a Docker Image

To build a custom Hetty Docker image, you need to clone the repository and run the Docker build command.

```bash
# Clone the repository
git clone https://github.com/dstotijn/hetty.git
cd hetty

# Build the Docker image
docker build -t hetty:latest .

# Optionally specify a version
docker build --build-arg HETTY_VERSION=1.0.0 -t hetty:1.0.0 .
```

Build arguments that can be customized:

| Argument | Default Value | Description |
|----------|---------------|-------------|
| GO_VERSION | 1.17 | Golang version for building the binary |
| NODE_VERSION | 16.13 | Node.js version for building the admin UI |
| ALPINE_VERSION | 3.15 | Alpine Linux version for the final image |
| HETTY_VERSION | 0.0.0 | Version tag for the Hetty binary |

Sources: [Dockerfile:1-30]()

## Running Hetty with Docker

Once you have built or pulled a Hetty Docker image, you can run it with various configuration options.

### Basic Usage

```bash
# Run Hetty with default settings
docker run -p 8080:8080 hetty:latest

# Access the admin interface at http://localhost:8080
```

### With Persistent Storage

```bash
# Mount a volume for the database
docker run -p 8080:8080 -v hetty-data:/app/data hetty:latest --db-path /app/data/hetty.db
```

### With Custom Configuration

```bash
# Specify custom configuration flags
docker run -p 8080:8080 -p 8443:8443 hetty:latest --addr :8080 --proxy-addr :8443
```

Sources: [Dockerfile:27-30]()

## Docker Compose Example

Below is an example `docker-compose.yml` file for deploying Hetty:

```yaml
version: '3'

services:
  hetty:
    image: hetty:latest
    ports:
      - "8080:8080"  # Admin interface
      - "8443:8443"  # Proxy port
    volumes:
      - hetty-data:/app/data
      - ./certs:/app/certs  # For custom certificates
    command: --db-path /app/data/hetty.db --cert-path /app/certs/cert.pem --key-path /app/certs/key.pem

volumes:
  hetty-data:
```

## Configuration Options for Docker Deployment

When running Hetty in Docker, you can pass command-line arguments to configure various aspects of the application.

```mermaid
flowchart LR
    subgraph "Docker Container"
        A["Hetty Binary"] -->|"Reads"| B["Command-line Arguments"]
        A -->|"Uses"| C["Mounted Volumes"]
        A -->|"Exposes"| D["Network Ports"]
    end
    
    subgraph "Exposed Ports"
        D --> E["8080 (Admin UI)"]
        D --> F["8443 (HTTPS Proxy)"]
    end
    
    subgraph "Volume Mounts"
        C --> G["Database"]
        C --> H["CA Certificates"]
    end
```

Common configuration options:

| Option | Description | Example |
|--------|-------------|---------|
| --addr | Admin interface address | --addr :8080 |
| --proxy-addr | HTTP proxy address | --proxy-addr :8443 |
| --db-path | Database file path | --db-path /app/data/hetty.db |
| --db-type | Database type (sqlite or bolt) | --db-type sqlite |
| --cert-path | CA certificate path | --cert-path /app/certs/cert.pem |
| --key-path | CA private key path | --key-path /app/certs/key.pem |

Sources: [Dockerfile:27-30]()

## Production Deployment Considerations

When deploying Hetty with Docker in a production environment, consider the following:

1. **Persistent Storage**: Mount a volume for the database to ensure data persistence across container restarts
2. **Custom Certificates**: Use custom CA certificates for MITM proxy by mounting them as volumes
3. **Network Configuration**: Configure appropriate network settings, especially if running behind a reverse proxy
4. **Security Considerations**: Restrict access to the admin interface in untrusted networks
5. **Resource Limits**: Set appropriate CPU and memory limits for the container

Example production deployment:

```bash
docker run -d \
  --name hetty \
  --restart unless-stopped \
  --cpus 1 \
  --memory 512M \
  -p 127.0.0.1:8080:8080 \
  -p 8443:8443 \
  -v hetty-data:/app/data \
  -v ./certs:/app/certs \
  hetty:latest \
  --db-path /app/data/hetty.db \
  --cert-path /app/certs/cert.pem \
  --key-path /app/certs/key.pem
```

In this configuration, the admin interface is only accessible locally, while the proxy is exposed externally.

Sources: [Dockerfile:27-30]()

## Troubleshooting Docker Deployments

Common issues when running Hetty in Docker:

1. **Permission Issues**: Ensure proper permissions for mounted volumes
2. **Certificate Errors**: Verify that certificate files are correctly mounted and accessible
3. **Port Conflicts**: Check for port conflicts if Hetty fails to start
4. **Network Connectivity**: Ensure proper network configuration for proxy functionality

To troubleshoot, check the container logs:

```bash
docker logs hetty
```

## Summary

Deploying Hetty with Docker provides a convenient and isolated environment for running the HTTP toolkit. The multi-stage build process ensures a minimal and efficient container image, while various configuration options allow for flexibility in deployment scenarios.

For more details on extending Hetty's functionality, see [Extending Hetty](#5.4).

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin/.eslintrc.json](admin/.eslintrc.json)
- [admin/package.json](admin/package.json)
- [admin/src/pages/_app.tsx](admin/src/pages/_app.tsx)
- [admin/tsconfig.json](admin/tsconfig.json)
- [admin/yarn.lock](admin/yarn.lock)
- [go.mod](go.mod)
- [go.sum](go.sum)

</details>



This page provides a comprehensive overview of the external libraries and frameworks that Hetty relies on. Understanding these dependencies is essential for developers who want to contribute to Hetty, extend its functionality, or understand its architecture.

For information about how to build Hetty from source, see [Building from Source](#5.1).

## Backend Dependencies

Hetty's backend is built in Go and relies on several key libraries to provide its core functionality.

### Go Module Dependencies

The following table outlines the primary Go dependencies that Hetty uses:

| Dependency | Purpose | Version |
| ---------- | ------- | ------- |
| [github.com/99designs/gqlgen](https://github.com/99designs/gqlgen) | GraphQL server implementation | v0.14.0 |
| [github.com/chromedp/chromedp](https://github.com/chromedp/chromedp) | Browser automation via Chrome DevTools Protocol | v0.7.8 |
| [github.com/gorilla/mux](https://github.com/gorilla/mux) | HTTP router for API endpoints | v1.7.4 |
| [github.com/mitchellh/go-homedir](https://github.com/mitchellh/go-homedir) | Locate user's home directory for configuration | v1.1.0 |
| [github.com/oklog/ulid](https://github.com/oklog/ulid) | Universally Unique Lexicographically Sortable Identifier generation | v1.3.1 |
| [github.com/peterbourgon/ff/v3](https://github.com/peterbourgon/ff/v3) | Flag and configuration parsing | v3.1.2 |
| [github.com/smallstep/truststore](https://github.com/smallstep/truststore) | Certificate management for MITM proxy | v0.11.0 |
| [github.com/vektah/gqlparser/v2](https://github.com/vektah/gqlparser/v2) | GraphQL query parsing and validation | v2.2.0 |
| [go.etcd.io/bbolt](https://github.com/etcd-io/bbolt) | Key-value database for persistent storage | v1.4.0-beta.0 |
| [go.uber.org/zap](https://github.com/uber-go/zap) | Structured logging | v1.21.0 |

Sources: [go.mod:7-19]()

### Dependency Architecture

```mermaid
graph LR
    subgraph "API Layer"
        API["HTTP API"]
        GraphQL["GraphQL API"]
        Router["gorilla/mux"]
    end
    
    subgraph "Core"
        Proxy["MITM Proxy"]
        CertManager["Certificate Manager"]
        ProjectManager["Project Manager"]
        ReqLogger["Request Logger"]
        Interceptor["Interceptor"]
    end
    
    subgraph "Storage"
        BoltDB["BBolt DB"]
    end
    
    subgraph "External Libraries"
        GQLGen["99designs/gqlgen"]
        GQLParser["vektah/gqlparser/v2"]
        ChromeDP["chromedp/chromedp"]
        Homedir["mitchellh/go-homedir"]
        ULID["oklog/ulid"]
        FF["peterbourgon/ff/v3"]
        Truststore["smallstep/truststore"]
        Zap["uber-go/zap"]
    end
    
    API --> Router
    GraphQL --> GQLGen
    GQLGen --> GQLParser
    
    Proxy --> Truststore
    CertManager --> Truststore
    
    ProjectManager --> BoltDB
    ReqLogger --> BoltDB
    Interceptor --> BoltDB
    
    ProjectManager --> ULID
    ReqLogger --> ULID
    
    CertManager --> Homedir
    
    API --> Zap
    GraphQL --> Zap
    Proxy --> Zap
    
    API --> FF
```

Sources: [go.mod:7-19]()

## Frontend Dependencies

Hetty's admin interface is built as a modern web application using React and Next.js, with several key frontend libraries.

### NPM Package Dependencies

The following table outlines the primary frontend dependencies:

| Dependency | Purpose | Version |
| ---------- | ------- | ------- |
| [@apollo/client](https://www.apollographql.com/docs/react/) | GraphQL client for React | ^3.2.0 |
| [@emotion/react](https://emotion.sh/docs/introduction) | CSS-in-JS library | ^11.7.1 |
| [@emotion/styled](https://emotion.sh/docs/styled) | Styled components with Emotion | ^11.6.0 |
| [@monaco-editor/react](https://github.com/suren-atoyan/monaco-react) | Code editor component | ^4.3.1 |
| [@mui/material](https://mui.com/) | React UI framework | ^5.3.1 |
| [next](https://nextjs.org/) | React framework for production | ^12.0.8 |
| [react](https://reactjs.org/) | UI library | ^17.0.2 |
| [graphql](https://graphql.org/) | GraphQL JavaScript implementation | ^16.2.0 |
| [allotment](https://github.com/johnwalley/allotment) | React split-pane layout component | ^1.9.0 |

Sources: [admin/package.json:13-33]()

### Development Dependencies

| Dependency | Purpose | Version |
| ---------- | ------- | ------- |
| [@graphql-codegen/cli](https://www.graphql-code-generator.com/) | Code generation from GraphQL schema | 2.6.1 |
| [typescript](https://www.typescriptlang.org/) | Typed JavaScript | ^4.0.3 |
| [eslint](https://eslint.org/) | Code linting | ^8.7.0 |
| [prettier](https://prettier.io/) | Code formatting | ^2.1.2 |
| [webpack](https://webpack.js.org/) | Module bundler | ^5.67.0 |

Sources: [admin/package.json:34-55]()

### Frontend Architecture

```mermaid
graph TD
    subgraph "UI Components"
        React["React Components"]
        MUI["Material UI"]
        Monaco["Monaco Editor"]
        Allotment["Split Panes"]
    end
    
    subgraph "State Management"
        Apollo["Apollo Client"]
        Context["React Context"]
    end
    
    subgraph "Build System"
        Next["Next.js"]
        TypeScript["TypeScript"]
        ESLint["ESLint"]
        Prettier["Prettier"]
        Webpack["Webpack"]
    end
    
    subgraph "GraphQL"
        GQLClient["GraphQL Client"]
        CodeGen["GraphQL Code Generator"]
    end
    
    React --> MUI
    React --> Monaco
    React --> Allotment
    
    React --> Context
    Context --> Apollo
    Apollo --> GQLClient
    
    Next --> React
    Next --> Webpack
    TypeScript --> React
    ESLint --> TypeScript
    Prettier --> TypeScript
    
    GQLClient --> CodeGen
```

Sources: [admin/package.json:13-55](), [admin/src/pages/_app.tsx:1-46]()

## Dependency Integration Flow

The following diagram illustrates how the different dependencies integrate into the overall architecture of Hetty:

```mermaid
graph TB
    User["User"]
    
    subgraph "Frontend"
        NextJS["Next.js Framework"]
        ReactApp["React Application"]
        ApolloClient["Apollo Client"]
        MaterialUI["Material UI Components"]
        MonacoEditor["Monaco Editor"]
    end
    
    subgraph "Backend API"
        GraphQLAPI["GraphQL API (gqlgen)"]
        HTTPRouter["HTTP Router (gorilla/mux)"]
    end
    
    subgraph "Core Services"
        ProxyService["MITM Proxy"]
        CertService["Certificate Manager (truststore)"]
        ProjectService["Project Manager"]
        LogService["Request Logger"]
        InterceptService["Request Interceptor"]
    end
    
    subgraph "Storage"
        BoltDB["BoltDB (bbolt)"]
    end
    
    subgraph "Logging"
        ZapLogger["Structured Logging (zap)"]
    end
    
    User --> NextJS
    NextJS --> ReactApp
    ReactApp --> ApolloClient
    ReactApp --> MaterialUI
    ReactApp --> MonacoEditor
    
    ApolloClient --> GraphQLAPI
    
    GraphQLAPI --> HTTPRouter
    GraphQLAPI --> ProxyService
    GraphQLAPI --> ProjectService
    GraphQLAPI --> LogService
    GraphQLAPI --> InterceptService
    
    ProxyService --> CertService
    
    ProjectService --> BoltDB
    LogService --> BoltDB
    InterceptService --> BoltDB
    
    GraphQLAPI --> ZapLogger
    ProxyService --> ZapLogger
    ProjectService --> ZapLogger
```

Sources: [go.mod:7-19](), [admin/package.json:13-33](), [admin/src/pages/_app.tsx:1-46]()

## Backend and Frontend Dependency Relationship

The following diagram shows how the backend and frontend dependencies relate to each other in the complete system:

```mermaid
graph TB
    subgraph "Frontend Dependencies"
        ReactNextJS["React & Next.js"]
        ApolloClient["Apollo Client"]
        MaterialUI["Material UI"]
        MonacoEditor["Monaco Editor"]
        TypeScript["TypeScript"]
    end
    
    subgraph "GraphQL Layer"
        FrontendGraphQL["graphql-js Client"]
        BackendGraphQL["gqlgen Server"]
        GQLParser["gqlparser"]
    end
    
    subgraph "Backend Dependencies"
        GorillaMux["gorilla/mux Router"]
        BoltDB["bbolt Database"]
        ZapLogger["zap Logger"]
        ChromeDP["chromedp Browser Automation"]
        Truststore["truststore Certificate Manager"]
        ULID["ULID Generator"]
    end
    
    ReactNextJS --> ApolloClient
    ApolloClient --> FrontendGraphQL
    ReactNextJS --> MaterialUI
    ReactNextJS --> MonacoEditor
    TypeScript --> ReactNextJS
    
    FrontendGraphQL <--> BackendGraphQL
    BackendGraphQL --> GQLParser
    
    BackendGraphQL --> GorillaMux
    GorillaMux --> BoltDB
    GorillaMux --> ZapLogger
    GorillaMux --> ChromeDP
    GorillaMux --> Truststore
    BoltDB --> ULID
```

Sources: [go.mod:7-19](), [admin/package.json:13-33]()

## Version Management

### Go Module Versioning

Hetty uses Go modules for dependency management, with the main module definition in `go.mod` specifying Go version 1.23. Dependencies are locked to specific versions to ensure reproducible builds.

Sources: [go.mod:1-5]()

### NPM Package Versioning

For the frontend (admin interface), Hetty uses npm/yarn for dependency management with versions specified in `package.json`. Most dependencies use caret ranges (^) allowing for compatible updates.

Sources: [admin/package.json:13-55]()

## Critical Dependencies

The following dependencies are particularly crucial to Hetty's functionality:

1. **go.etcd.io/bbolt** - Provides the persistent storage layer for all data in Hetty
2. **github.com/99designs/gqlgen** - Powers the GraphQL API that bridges the backend and frontend
3. **github.com/smallstep/truststore** - Essential for the MITM proxy to intercept and modify HTTPS traffic
4. **@apollo/client** - Connects the React frontend to the GraphQL API
5. **@monaco-editor/react** - Provides the code editing experience for HTTP requests and responses

Sources: [go.mod:7-19](), [admin/package.json:13-33]()

## Development Dependencies

In addition to runtime dependencies, Hetty relies on several development-time dependencies:

### Backend (Go)

- **go test framework** - For unit and integration testing
- **Go toolchain** - For building and packaging the application

### Frontend (JavaScript/TypeScript)

- **TypeScript** - For type-safe JavaScript development
- **ESLint** - For code quality and style enforcement
- **Prettier** - For code formatting
- **GraphQL Code Generator** - For generating TypeScript types from GraphQL schema

Sources: [admin/package.json:34-55](), [admin/.eslintrc.json:1-56]()

## Dependency Update Strategy

Hetty uses the following approach for managing dependency updates:

1. Backend dependencies are pinned to specific versions in `go.mod`
2. Frontend dependencies use caret ranges (^) to allow for compatible updates
3. Development dependencies are regularly updated to maintain security and access new features

Sources: [go.mod:7-47](), [admin/package.json:13-55]()

---

# Page: Extending Hetty

# Extending Hetty

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [pkg/api/resolvers.go](pkg/api/resolvers.go)
- [pkg/reqlog/reqlog.go](pkg/reqlog/reqlog.go)

</details>



This document provides guidelines for developers who want to extend Hetty with new functionality. It covers Hetty's extension architecture, how to create custom services, and how to integrate them with the core system. For information about building Hetty from source, refer to [Building from Source](#5.1).

## Extension Architecture Overview

Hetty is designed with extensibility in mind, using a service-oriented architecture where each functional component is implemented as a separate service with well-defined interfaces. This modular design allows developers to add new capabilities by implementing new services or extending existing ones.

```mermaid
graph TD
    subgraph "Core Services"
        ProjectSvc["Project Service"]
        ProxySvc["MITM Proxy Service"]
    end
    
    subgraph "Feature Services"
        ReqLogSvc["Request Logging Service"]
        InterceptSvc["Interceptor Service"]
        SenderSvc["Request Sender Service"]
        ScopeSvc["Scope Service"]
        CustomSvc["Custom Service"]
    end
    
    subgraph "Frontend Integration"
        GraphQL["GraphQL API"]
        Resolvers["API Resolvers"]
    end
    
    ProjectSvc --- ReqLogSvc
    ProjectSvc --- InterceptSvc
    ProjectSvc --- SenderSvc
    ProjectSvc --- ScopeSvc
    ProjectSvc --- CustomSvc
    
    ProxySvc --> ReqLogSvc
    ProxySvc --> InterceptSvc
    ProxySvc --> CustomSvc
    
    ReqLogSvc --> Resolvers
    InterceptSvc --> Resolvers
    SenderSvc --> Resolvers
    ScopeSvc --> Resolvers
    CustomSvc --> Resolvers
    
    Resolvers --> GraphQL
```

Sources: [pkg/api/resolvers.go:42-55]()

## Service Architecture

Hetty services follow a common pattern where each service encapsulates specific functionality and interacts with other services through well-defined interfaces. Most services interact with the `ProjectService`, which acts as a central coordinator.

```mermaid
classDiagram
    class Service {
        Repository
        Logger
        Configuration
        Methods()
    }
    
    class Repository {
        <<interface>>
        StoreX()
        FindX()
        DeleteX()
    }
    
    class ProjectService {
        ActiveProject()
        OpenProject()
        CloseProject()
        SetServiceSettings()
    }
    
    class CustomService {
        repo Repository
        logger Logger
        activeProjectID ULID
        NewService(Config)
        ServiceMethods()
    }
    
    Service <|-- CustomService
    Repository <.. CustomService : uses
    ProjectService --> CustomService : configures
```

Sources: [pkg/reqlog/reqlog.go:54-61](), [pkg/api/resolvers.go:42-47]()

## Creating Custom Services

When extending Hetty with a new service, you should follow the established patterns:

1. Create a new package for your service
2. Define service interfaces and data structures
3. Implement a repository interface for data persistence
4. Create a service struct with configuration options

### Service Structure Pattern

A typical Hetty service includes:

1. A main service struct with dependencies
2. A configuration struct for initialization
3. Repository interface for data access
4. Service methods implementing the core functionality

For example, looking at the request logging service:

```mermaid
graph TD
    subgraph "Service Pattern"
        ServiceStruct["Service Struct"]
        Config["Config Struct"]
        Repository["Repository Interface"]
        Methods["Service Methods"]
    end
    
    Config --> ServiceStruct
    Repository --> ServiceStruct
    ServiceStruct --> Methods
```

Sources: [pkg/reqlog/reqlog.go:54-61](), [pkg/reqlog/reqlog.go:69-74]()

### Implementing a Repository

Services in Hetty typically interact with a repository for data persistence. When creating a custom service, you should:

1. Define a repository interface with required methods
2. Implement the repository for the storage backend (like BoltDB)
3. Pass the repository implementation to your service during initialization

Table: Repository Pattern Components

| Component | Description | Example |
|-----------|-------------|---------|
| Interface | Defines data access methods | `Repository` interface in each service |
| Implementation | Concrete implementation for a storage backend | BoltDB or SQLite implementations |
| Connection | How the service connects to the repository | Passed during service initialization |

Sources: [pkg/reqlog/reqlog.go:76-89]()

## Integrating with Hetty Core

### Project Service Integration

The Project Service acts as a central coordinator for feature services. When creating a custom service, you'll need to:

1. Make your service configurable per project
2. Update service settings when project changes
3. Store service-specific settings in project configuration

Sample integration flow:

```mermaid
sequenceDiagram
    participant ProjectSvc as "Project Service"
    participant CustomSvc as "Custom Service"
    participant Repo as "Repository"
    
    ProjectSvc->>CustomSvc: SetActiveProjectID(projectID)
    ProjectSvc->>CustomSvc: UpdateServiceSettings(settings)
    CustomSvc->>CustomSvc: Apply settings
    
    Note over CustomSvc,Repo: During service operation
    CustomSvc->>Repo: Store data with projectID
    CustomSvc->>Repo: Query data for active project
```

Sources: [pkg/reqlog/reqlog.go:232-254](), [pkg/api/resolvers.go:867-892]()

### GraphQL API Integration

To expose your custom service functionality to the frontend, you'll need to:

1. Define GraphQL types, queries, and mutations
2. Add your service to the Resolver struct
3. Implement resolver methods for your service

```mermaid
graph TD
    subgraph "GraphQL Integration"
        Schema["GraphQL Schema"]
        Resolver["Resolver Struct"]
        ServiceMethod["Service Methods"]
        ResolverMethod["Resolver Methods"]
    end
    
    Schema --> ResolverMethod
    Resolver --> ResolverMethod
    ServiceMethod --> ResolverMethod
```

Sources: [pkg/api/resolvers.go:42-55](), [pkg/api/resolvers.go:54-55]()

### HTTP Proxy Integration

If your service needs to interact with HTTP traffic:

1. Implement request/response modifiers
2. Register your modifiers with the proxy
3. Use the proxy middleware chain to process requests

Example from the request logging service:

```mermaid
sequenceDiagram
    participant Client
    participant Proxy as "MITM Proxy"
    participant ReqMod as "RequestModifier"
    participant ResMod as "ResponseModifier"
    participant CustomSvc as "Custom Service"
    participant Repo as "Repository"
    
    Client->>Proxy: HTTP Request
    Proxy->>ReqMod: Modify Request
    ReqMod->>CustomSvc: Process Request
    CustomSvc->>Repo: Store Data
    
    Proxy->>Target: Forward Request
    Target->>Proxy: HTTP Response
    
    Proxy->>ResMod: Modify Response
    ResMod->>CustomSvc: Process Response
    CustomSvc->>Repo: Update Data
    
    Proxy->>Client: Return Response
```

Sources: [pkg/reqlog/reqlog.go:112-228]()

## Best Practices for Extensions

### Code Organization

1. Create a dedicated package for your service under `pkg/`
2. Follow Go conventions for package structure
3. Separate interface definitions from implementations
4. Use context for cancellation and timeouts

### Error Handling

1. Define custom errors for your service
2. Use error wrapping for context preservation
3. Return meaningful errors that can be handled appropriately

Example from request logging service:
```go
var (
    ErrRequestNotFound    = errors.New("reqlog: request not found")
    ErrProjectIDMustBeSet = errors.New("reqlog: project ID must be set")
)
```

Sources: [pkg/reqlog/reqlog.go:28-31]()

### Testing Extensions

1. Write unit tests for service logic
2. Create integration tests for repository implementations
3. Test GraphQL resolvers with mock services

### Logging

Use the provided logger interface for consistent logging:

```go
svc.logger.Debugw("Stored request log.",
    "reqLogID", reqLog.ID.String(),
    "url", reqLog.URL.String())
```

Sources: [pkg/reqlog/reqlog.go:181-183]()

## Contributing Extensions

If you've developed a valuable extension for Hetty, consider contributing it back to the project:

1. Follow the project's code style and conventions
2. Ensure your extension is well-tested
3. Submit a pull request with documentation
4. Make sure your code complies with the MIT license

Sources: [LICENSE:1-22]()

---

By following these guidelines, you can successfully extend Hetty with custom functionality while maintaining compatibility with the core system. The modular service architecture makes it straightforward to add new capabilities without modifying the existing codebase.