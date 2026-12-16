<!-- source: DeepWiki mcp.deepwiki.com · repo dstotijn/hetty · page 1 Overview · fetched 2026-11-16 -->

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

