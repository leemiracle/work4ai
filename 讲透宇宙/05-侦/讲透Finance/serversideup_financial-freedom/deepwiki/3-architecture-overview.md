<!-- source: DeepWiki mcp.deepwiki.com · repo serversideup/financial-freedom · page 3 Architecture Overview · fetched 2026-11-12 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/images/any-bank.png](.github/images/any-bank.png)
- [.github/images/cashflow.png](.github/images/cashflow.png)
- [.github/images/global.png](.github/images/global.png)
- [.github/images/header.png](.github/images/header.png)
- [.github/images/private-sync.png](.github/images/private-sync.png)
- [.github/images/self-host.png](.github/images/self-host.png)
- [.github/images/tagging.png](.github/images/tagging.png)
- [README.md](README.md)
- [app/Http/Middleware/TrustProxies.php](app/Http/Middleware/TrustProxies.php)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [docker-compose.ci.yml](docker-compose.ci.yml)
- [docker-compose.dev.yml](docker-compose.dev.yml)
- [docker-compose.gitpod.yml](docker-compose.gitpod.yml)
- [docker-compose.yml](docker-compose.yml)

</details>



This document provides a technical overview of the Financial Freedom application architecture, explaining the core components and their interactions. It covers the system's structure from a high-level perspective, including frontend, backend, infrastructure, and deployment aspects.

For detailed information about specific subsystems, refer to the following pages:
- For frontend architecture details, see [Frontend Architecture](#3.1)
- For backend architecture details, see [Backend Architecture](#3.2)
- For Docker infrastructure details, see [Docker Infrastructure](#3.3)

## System Overview

Financial Freedom is built as a modern web application following a client-server architecture pattern. It utilizes Laravel as the backend framework and Vue.js for the frontend, connected via Inertia.js to provide a seamless single-page application experience while leveraging Laravel's routing and controllers.

### High-Level Architecture Diagram

```mermaid
graph TD
    subgraph "Client Side"
        Browser["Web Browser"]
        Browser --> InertiaApp["Inertia.js Client"]
        InertiaApp --> VueComponents["Vue Components"]
    end

    subgraph "Server Side"
        TraefikProxy["Traefik Reverse Proxy"]
        Browser --> TraefikProxy
        
        subgraph "PHP Container"
            LaravelApp["Laravel Application"]
            TraefikProxy --> LaravelApp
            LaravelApp --> InertiaServer["Inertia.js Server"]
            LaravelApp --> Controllers["Controllers"]
            Controllers --> Models["Models"]
            Models --> Database[(Database)]
        end
        
        subgraph "Node Container (Dev)"
            ViteServer["Vite Dev Server"]
            VueComponents -.-> ViteServer
        end
    end
```

Sources:
- [docker-compose.yml]()
- [docker-compose.dev.yml]()
- [README.md]()
- [composer.json]()

## Core Components

The application is built on several key components that work together to provide a cohesive experience:

### Technology Stack

| Layer | Technology | Purpose |
|-------|------------|---------|
| Frontend Framework | Vue.js | Component-based UI architecture |
| Backend Framework | Laravel | Server-side logic, routing, models |
| Data Layer | Laravel Eloquent | ORM for database interactions |
| API Communication | Inertia.js | Connects Laravel and Vue without building an API |
| Build System | Vite | Frontend asset compilation and hot reloading |
| Authentication | Laravel Sanctum | User authentication system |
| Containerization | Docker | Consistent development and deployment environments |
| Reverse Proxy | Traefik | Request routing, SSL termination |
| CI/CD | GitHub Actions | Automated testing and deployment |

Sources:
- [composer.json]()
- [README.md]()
- [docker-compose.dev.yml]()

### Component Relationship Diagram

```mermaid
graph TD
    subgraph "Web Interface"
        Routes["Web Routes"] --> Controllers["Controllers"]
        Controllers --> Services["Application Services"]
        Controllers --> InertiaResponse["Inertia Response"]
        InertiaResponse --> VuePages["Vue Pages"]
        VuePages --> VueComponents["Vue Components"]
    end
    
    subgraph "Data Layer"
        Services --> Models["Eloquent Models"]
        Controllers --> Models
        Models --> Database[(Database)]
    end
    
    subgraph "Auth System"
        Auth["Authentication"] --> User["User Model"]
        Controllers -.-> Auth
    end
    
    subgraph "Domain Logic"
        TransactionSystem["Transaction System"]
        AccountSystem["Accounts System"]
        CategoriesSystem["Categories System"]
        
        Services -.-> TransactionSystem
        Services -.-> AccountSystem
        Services -.-> CategoriesSystem
        
        TransactionSystem --> Models
        AccountSystem --> Models
        CategoriesSystem --> Models
    end
```

Sources:
- [app/Http/Middleware/TrustProxies.php]()
- [composer.json]()

## Infrastructure Architecture

Financial Freedom is designed as a containerized application using Docker, which allows for consistent environments across development, testing, and production.

### Container Architecture

```mermaid
graph TB
    subgraph "Docker Environment"
        Traefik["Traefik Container"]
        PHP["PHP Application Container"]
        Node["Node Container (Dev)"]
        Mailpit["Mailpit Container (Dev)"]
        
        User[("User")] --> Traefik
        Traefik --> PHP
        Traefik --> Node
        PHP --> Node
        PHP --> Mailpit
    end
    
    subgraph "Persistent Storage"
        PHP --> Volumes[("Docker Volumes")]
        Database[(Database)]
        Volumes --> Database
    end
    
    subgraph "External Services"
        PHP -.-> ExternalAPIs["External APIs"]
    end
```

Sources:
- [docker-compose.yml]()
- [docker-compose.dev.yml]()
- [docker-compose.ci.yml]()

### Development Environments

Financial Freedom supports multiple development environments, each configured for different use cases:

1. **Local Development** - Using Docker Compose with hot-reloading
2. **Gitpod Cloud Development** - Full development environment in the cloud
3. **CI Testing Environment** - Used for automated testing in GitHub Actions
4. **Production Deployment** - Self-hosted Docker deployment

#### Environment Configuration Comparison

| Feature | Local Dev | Gitpod | CI | Production |
|---------|-----------|--------|-------|------------|
| Containers | PHP, Node, Traefik, Mailpit | PHP, Node, Traefik, Mailpit | PHP, Node, Mailpit | PHP, Traefik |
| Hot Reloading | Yes (Vite) | Yes (Vite) | No | No |
| SSL | Self-signed | Gitpod managed | Not used | User provided |
| Network | Local bridge | Gitpod proxy | Internal | User defined |
| Public Access | Local only | Gitpod URL | None | User provided |

Sources:
- [docker-compose.dev.yml]()
- [docker-compose.gitpod.yml]()
- [docker-compose.ci.yml]()
- [docker-compose.yml]()

## Data Flow Architecture

The application follows a standard MVC pattern with Inertia.js bridging the gap between server and client. Here's how a typical request flows through the system:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Browser as "Browser"
    participant Traefik as "Traefik Proxy"
    participant Laravel as "Laravel App"
    participant Controller as "Controller"
    participant Model as "Model"
    participant DB as "Database"
    participant Inertia as "Inertia.js"
    participant Vue as "Vue Components"

    User->>Browser: Interacts with UI
    Browser->>Traefik: HTTP Request
    Traefik->>Laravel: Route Request
    Laravel->>Controller: Handle Request
    Controller->>Model: Query/Update Data
    Model->>DB: Database Operations
    DB-->>Model: Return Results
    Model-->>Controller: Return Data
    Controller->>Inertia: Prepare Response
    Inertia-->>Vue: Send Page Props
    Vue-->>Browser: Render UI
    Browser-->>User: Display Result
```

Sources:
- [app/Http/Middleware/TrustProxies.php]()
- [docker-compose.dev.yml]()

## Application Modules and Features

Financial Freedom is organized around core financial management concepts:

```mermaid
graph LR
    subgraph "Core Features"
        Accounts["Accounts Management"]
        Transactions["Transactions System"]
        Categories["Categories & Rules"]
        Reports["Financial Reports"]
        Settings["System Settings"]
    end
    
    subgraph "Account Types"
        Accounts --> CashAccounts["Cash Accounts"]
        Accounts --> CreditCards["Credit Cards"]
        Accounts --> Loans["Loans"]
        Accounts --> Investments["Investments"]
    end
    
    subgraph "Transaction Features"
        Transactions --> Import["Import Transactions"]
        Transactions --> Categorize["Auto-Categorization"]
        Transactions --> Split["Split Transactions"]
        Transactions --> Tag["Tagging System"]
    end
    
    subgraph "Financial Analysis"
        Reports --> NetWorth["Net Worth Tracking"]
        Reports --> CashFlow["Cash Flow Analysis"]
        Reports --> Budgets["Budget Tracking"]
        Reports --> Trends["Spending Trends"]
    end
```

Sources:
- [README.md]()
- [.github/images/tagging.png]()
- [.github/images/self-host.png]()
- [.github/images/global.png]()
- [.github/images/cashflow.png]()

## Deployment Architecture

Financial Freedom is designed to be self-hosted on a variety of platforms, from cloud providers to home servers. The application is distributed as Docker images, allowing for flexible deployment options.

```mermaid
graph TB
    subgraph "CI/CD Pipeline"
        GitRepo["GitHub Repository"]
        GitRepo --> |"Push to main"| GHActions["GitHub Actions"]
        GitRepo --> |"Release tag"| ReleaseWorkflow["Release Workflow"]
        GHActions --> DockerHub["Docker Hub"]
        ReleaseWorkflow --> DockerHub
    end
    
    subgraph "Deployment Options"
        DockerHub --> CloudDeploy["Cloud Deployment"]
        DockerHub --> HomeLab["Home Server"]
        DockerHub --> NAS["Synology NAS"]
        
        CloudDeploy --> |"Docker Compose"| CloudInstance["Cloud Instance"]
        HomeLab --> |"Docker Compose"| HomeServer["Home Server"]
        NAS --> |"Container Manager"| SynologyApp["Financial Freedom App"]
    end
```

Sources:
- [docker-compose.yml]()
- [README.md]()
- [.github/ISSUE_TEMPLATE/config.yml]()

## Security Architecture

Financial Freedom is designed with security in mind, particularly for a self-hosted financial application:

1. **Authentication** - Laravel Sanctum for secure authentication
2. **Private Data** - All data remains on your self-hosted instance
3. **SSL/TLS** - Traefik handles SSL termination and secure connections
4. **Docker Isolation** - Application runs in isolated containers
5. **No External Dependencies** - Financial data doesn't leave your control

Sources:
- [app/Http/Middleware/TrustProxies.php]()
- [docker-compose.dev.yml]()
- [README.md]()

## Extension Points

Financial Freedom is designed to be extensible in several key areas:

1. **Modules System** - The application uses Laravel Modules to allow for modular extensions
2. **Custom Import Formats** - Support for custom financial data import formats
3. **Categorization Rules** - Customizable rules for transaction categorization
4. **UI Theming** - Frontend theming capabilities

Sources:
- [composer.json]()
- [README.md]()

## Conclusion

Financial Freedom's architecture is designed for flexibility, security, and ease of deployment. By leveraging modern web technologies and containerization, it provides a robust platform for personal financial management that can be self-hosted on various environments, from cloud servers to home NAS devices.

The separation of concerns between the frontend and backend components, combined with the use of Inertia.js, allows for a seamless user experience while maintaining the benefits of both Laravel and Vue.js. The containerized approach ensures consistency across development and production environments, making it easier to maintain and extend the application.

---

