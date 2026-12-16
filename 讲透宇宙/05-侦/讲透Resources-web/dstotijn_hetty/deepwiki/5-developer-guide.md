<!-- source: DeepWiki mcp.deepwiki.com · repo dstotijn/hetty · page 5 Developer Guide · fetched 2026-11-16 -->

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

