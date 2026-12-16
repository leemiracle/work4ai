<!-- source: DeepWiki mcp.deepwiki.com · repo onlook-dev/onlook · page 8 Deployment & Self-Hosting · fetched 2026-11-19 -->

# Deployment & Self-Hosting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [docs/content/docs/self-hosting/admin-dashboard.mdx](docs/content/docs/self-hosting/admin-dashboard.mdx)
- [docs/content/docs/self-hosting/index.mdx](docs/content/docs/self-hosting/index.mdx)
- [docs/content/docs/self-hosting/meta.json](docs/content/docs/self-hosting/meta.json)
- [packages/ui/src/components/command.tsx](packages/ui/src/components/command.tsx)
- [packages/ui/src/components/form.tsx](packages/ui/src/components/form.tsx)
- [packages/ui/src/components/sidebar.tsx](packages/ui/src/components/sidebar.tsx)

</details>



This document describes the deployment architecture, self-hosting options, and configuration requirements for running Onlook in production or development environments. It covers the available deployment methods, external service dependencies, and the optional admin dashboard for managing self-hosted instances.

For information about setting up a local development environment, see [Development Setup & Configuration](#9). For details about the monorepo structure and build pipeline, see [Workspace Structure & Build Scripts](#2.1).

---

## Purpose and Scope

This page documents:
- Deployment architecture and service dependencies
- Three deployment options (single machine, Docker Compose, cloud)
- External service integrations (Supabase, OpenRouter, CodeSandbox, Freestyle)
- Admin dashboard for instance management
- Configuration requirements and environment variables

---

## System Deployment Architecture

```mermaid
graph TB
    subgraph "Client Application"
        WebClient["Web Client<br/>(Next.js App)<br/>apps/web/client"]
    end
    
    subgraph "External Services"
        Supabase["Supabase<br/>Auth + DB + Storage"]
        OpenRouter["OpenRouter<br/>LLM Provider"]
        CodeSandbox["CodeSandbox<br/>Remote Sandbox<br/>Code Execution"]
        Freestyle["Freestyle<br/>Deployment Hosting<br/>User Project Deployments"]
    end
    
    subgraph "Optional Components"
        AdminDash["Admin Dashboard<br/>apps/admin<br/>(Git Submodule)"]
        Backend["Backend API<br/>apps/backend"]
    end
    
    WebClient -->|"Auth, Users, Projects"| Supabase
    WebClient -->|"AI Chat Requests"| OpenRouter
    WebClient -->|"Sandbox Sessions<br/>File Operations"| CodeSandbox
    WebClient -->|"Project Deployments<br/>Live Previews"| Freestyle
    
    AdminDash -->|"User Management<br/>Subscription Control"| Supabase
    Backend -->|"API Operations"| Supabase
    
    style WebClient fill:#f0f0f0
    style Supabase fill:#f0f0f0
    style OpenRouter fill:#f0f0f0
    style CodeSandbox fill:#f0f0f0
    style Freestyle fill:#f0f0f0
```

**Deployment Architecture Overview**

The Onlook system consists of a Next.js web client that integrates with multiple external services. The web client is the primary deployment artifact and handles all user interactions, code editing, and AI chat functionality. It communicates with Supabase for authentication, database, and storage; OpenRouter for LLM inference; CodeSandbox for isolated code execution environments; and Freestyle for deploying user projects to shareable URLs.

Sources: [README.md:172-195](), [docs/content/docs/self-hosting/index.mdx:45-51]()

---

## Deployment Options

### Single Machine Deployment

The single machine deployment runs the Next.js web client directly on a server or VM without containerization. This is the simplest and most resource-efficient deployment method.

**Best For:**
- Small to medium teams (5-50 users)
- Simple production deployments
- Cost-conscious organizations
- Teams wanting direct control without container overhead

**Requirements:**
- Bun runtime installed
- Node.js environment
- Access to external service credentials (Supabase, OpenRouter, etc.)

Sources: [docs/content/docs/self-hosting/index.mdx:12-21]()

### Docker Compose Deployment

Docker Compose deployment packages the application into containers for isolated execution. This approach provides better environment consistency and easier dependency management.

**Best For:**
- Organizations already using Docker infrastructure
- Development and staging environments
- Teams requiring container isolation
- Multi-service deployments with orchestration

**Requirements:**
- Docker Engine
- Docker Compose
- Container registry access (for custom builds)

Sources: [docs/content/docs/self-hosting/index.mdx:23-33](), [README.md:200]()

### Cloud Deployment (Enterprise)

Cloud deployment scales the application across multiple instances with load balancing, monitoring, and enterprise-grade features.

**Best For:**
- Large teams and enterprise deployments
- Organizations requiring high availability
- Teams needing advanced monitoring and compliance
- Multi-region deployments

**Features:**
- Horizontal scaling
- Load balancing
- Health monitoring
- Metrics and logging
- Multi-region support

Sources: [docs/content/docs/self-hosting/index.mdx:35-43]()

---

## External Service Dependencies

```mermaid
graph TB
    subgraph "Service Integration Points"
        WebClient["Web Client<br/>apps/web/client"]
        
        subgraph "Supabase Integration"
            SupabaseDB["@onlook/db<br/>packages/db<br/>Drizzle ORM"]
            AuthProvider["Auth Provider<br/>Supabase Auth"]
            Storage["File Storage<br/>Supabase Storage"]
        end
        
        subgraph "AI Integration"
            AIPackage["@onlook/ai<br/>packages/ai"]
            ChatAPI["Chat API<br/>apps/web/client/src/app/api/chat"]
        end
        
        subgraph "Sandbox Integration"
            CodeProvider["@onlook/code-provider<br/>packages/code-provider<br/>CodeSandbox SDK Wrapper"]
            FileSystem["@onlook/file-system<br/>packages/file-system"]
        end
    end
    
    subgraph "External Services"
        SupabaseService["Supabase Service<br/>Project URL + Keys"]
        OpenRouterService["OpenRouter API<br/>API Key"]
        CodeSandboxService["CodeSandbox API<br/>API Token"]
        FreestyleService["Freestyle Hosting<br/>API Credentials"]
    end
    
    WebClient --> SupabaseDB
    WebClient --> AuthProvider
    SupabaseDB --> SupabaseService
    AuthProvider --> SupabaseService
    Storage --> SupabaseService
    
    WebClient --> ChatAPI
    ChatAPI --> AIPackage
    AIPackage --> OpenRouterService
    
    WebClient --> CodeProvider
    CodeProvider --> CodeSandboxService
    FileSystem --> CodeProvider
    
    WebClient --> FreestyleService
    
    style SupabaseService fill:#f0f0f0
    style OpenRouterService fill:#f0f0f0
    style CodeSandboxService fill:#f0f0f0
    style FreestyleService fill:#f0f0f0
```

**External Service Integration Architecture**

Sources: [README.md:180-196]()

### Supabase Configuration

Supabase provides authentication, PostgreSQL database, and file storage services. The `@onlook/db` package uses Drizzle ORM to interact with the Supabase PostgreSQL instance.

**Required Environment Variables:**
- `NEXT_PUBLIC_SUPABASE_URL` - Supabase project URL
- `NEXT_PUBLIC_SUPABASE_ANON_KEY` - Public anonymous key
- `SUPABASE_SERVICE_ROLE_KEY` - Service role key for backend operations

**Components:**
- Authentication: Supabase Auth for user management and OAuth
- Database: PostgreSQL with Drizzle ORM schema definitions
- Storage: File uploads and project assets

Sources: [README.md:180-183]()

### OpenRouter (LLM Provider)

OpenRouter provides access to multiple LLM models for AI chat functionality. The `@onlook/ai` package and `/api/chat` endpoint route requests through OpenRouter.

**Required Environment Variables:**
- `OPENROUTER_API_KEY` - API key for OpenRouter service

**Usage:**
- AI chat conversations in the editor
- Code generation and modification tools
- Natural language to code transformation

Sources: [README.md:185-191]()

### CodeSandbox (Sandbox Environment)

CodeSandbox provides isolated browser-based development environments for running user code. The `@onlook/code-provider` package wraps the CodeSandbox SDK.

**Required Environment Variables:**
- `CODESANDBOX_API_TOKEN` - API token for sandbox access

**Components:**
- `Provider` interface: Core CodeSandbox SDK wrapper
- `SessionManager`: Manages sandbox lifecycle and connections
- `CLISessionImpl`: Handles terminal and task execution
- `CodeProviderSync`: Bidirectional file synchronization

**Usage:**
- Running Next.js dev servers in isolated environments
- Terminal access for CLI commands
- File system operations with change detection

Sources: [README.md:192-195]()

### Freestyle (Project Hosting)

Freestyle provides deployment hosting for user-created projects, generating shareable URLs and managing custom domains.

**Required Environment Variables:**
- Freestyle API credentials (specific variables depend on setup)

**Features:**
- Automatic project deployments
- Shareable preview URLs
- Custom domain management
- SSL certificate provisioning

Sources: [README.md:192-195]()

---

## Admin Dashboard

```mermaid
graph TB
    subgraph "Admin Dashboard"
        AdminApp["Admin Dashboard<br/>apps/admin<br/>(Git Submodule)"]
        
        subgraph "Admin Features"
            UserMgmt["User Management"]
            SubMgmt["Subscription Management"]
            RateLimits["Rate Limit Management"]
            DeployTracking["Deployment Tracking"]
            DomainMgmt["Domain Management"]
            ProductPricing["Product & Pricing Config"]
        end
    end
    
    subgraph "Data Layer"
        SupabaseDB["Supabase Database<br/>@onlook/db"]
        
        subgraph "Database Tables"
            UsersTable["users"]
            ProjectsTable["projects"]
            SubscriptionsTable["subscriptions"]
            DeploymentsTable["deployments"]
            DomainsTable["domains"]
        end
    end
    
    AdminApp --> UserMgmt
    AdminApp --> SubMgmt
    AdminApp --> RateLimits
    AdminApp --> DeployTracking
    AdminApp --> DomainMgmt
    AdminApp --> ProductPricing
    
    UserMgmt --> SupabaseDB
    SubMgmt --> SupabaseDB
    RateLimits --> SupabaseDB
    DeployTracking --> SupabaseDB
    DomainMgmt --> SupabaseDB
    
    SupabaseDB --> UsersTable
    SupabaseDB --> ProjectsTable
    SupabaseDB --> SubscriptionsTable
    SupabaseDB --> DeploymentsTable
    SupabaseDB --> DomainsTable
    
    style AdminApp fill:#f0f0f0
    style SupabaseDB fill:#f0f0f0
```

**Admin Dashboard Architecture**

The admin dashboard is an optional management tool for self-hosted Onlook deployments. It is maintained as a separate Git submodule at [apps/admin]() and provides administrative controls over user accounts, subscriptions, and deployments.

### Features

| Feature | Description |
|---------|-------------|
| **User Management** | View and manage user accounts, projects, and access permissions |
| **Subscription Management** | Handle user subscriptions, pricing tiers, and billing |
| **Rate Limit Management** | Monitor and adjust API rate limits per user or organization |
| **Deployment Tracking** | View and manage user project deployments and hosting status |
| **Domain Management** | Manage custom domains, verification status, and SSL certificates |
| **Product & Pricing** | Configure available products, features, and pricing tiers |

### Setup

The admin dashboard is included as a Git submodule and can be initialized with:

```bash
git submodule update --init --recursive
```

Access to the admin dashboard source code and deployment guidance is available by contacting the Onlook team at contact@onlook.com.

Sources: [docs/content/docs/self-hosting/admin-dashboard.mdx:1-24](), [.gitmodules:1-4]()

---

## Configuration Requirements

### Environment Variables by Service

| Variable | Service | Purpose | Required |
|----------|---------|---------|----------|
| `NEXT_PUBLIC_SUPABASE_URL` | Supabase | Project URL | Yes |
| `NEXT_PUBLIC_SUPABASE_ANON_KEY` | Supabase | Public anonymous key | Yes |
| `SUPABASE_SERVICE_ROLE_KEY` | Supabase | Backend service operations | Yes |
| `OPENROUTER_API_KEY` | OpenRouter | LLM API access | Yes |
| `CODESANDBOX_API_TOKEN` | CodeSandbox | Sandbox environment access | Yes |
| `FREESTYLE_API_*` | Freestyle | Project deployment hosting | Yes |

### Runtime Requirements

**Bun Runtime:**
- Bun 1.0 or higher
- Manages monorepo, serves as runtime and bundler
- Required for both development and production builds

**Node.js Compatibility:**
- Node.js 18+ (for tools that require Node.js runtime)
- npm/yarn for legacy dependency management

**System Resources:**
- Minimum 2GB RAM (4GB+ recommended)
- 10GB disk space for application and dependencies
- Network access to external service APIs

Sources: [README.md:197-200]()

---

## Deployment Workflow

```mermaid
graph LR
    subgraph "Build Phase"
        Source["Source Code<br/>Git Repository"]
        BunInstall["bun install<br/>Dependency Resolution"]
        BunBuild["bun run build<br/>Next.js Build"]
        BuildArtifact["Build Artifact<br/>.next/ directory"]
    end
    
    subgraph "Configuration Phase"
        EnvSetup["Environment Variables<br/>Service Credentials"]
        ServiceConfig["External Service Setup<br/>Supabase, OpenRouter, etc."]
    end
    
    subgraph "Deployment Phase"
        Deploy["Deployment Target"]
        SingleMachine["Single Machine<br/>Direct Bun Execution"]
        DockerDeploy["Docker Compose<br/>Container Orchestration"]
        CloudDeploy["Cloud Platform<br/>Scaled Deployment"]
    end
    
    subgraph "Runtime Phase"
        Runtime["Next.js Server<br/>Port 3000"]
        Services["External Services<br/>API Integration"]
        Monitoring["Health Checks<br/>Logs & Metrics"]
    end
    
    Source --> BunInstall
    BunInstall --> BunBuild
    BunBuild --> BuildArtifact
    
    BuildArtifact --> Deploy
    EnvSetup --> Deploy
    ServiceConfig --> Deploy
    
    Deploy --> SingleMachine
    Deploy --> DockerDeploy
    Deploy --> CloudDeploy
    
    SingleMachine --> Runtime
    DockerDeploy --> Runtime
    CloudDeploy --> Runtime
    
    Runtime --> Services
    Runtime --> Monitoring
    
    style BuildArtifact fill:#f0f0f0
    style Runtime fill:#f0f0f0
```

**Deployment Workflow Process**

### Build Process

1. **Dependency Installation:** Run `bun install` to resolve and install all monorepo dependencies
2. **Build Generation:** Execute `bun run build` to compile the Next.js application and packages
3. **Artifact Creation:** The build process generates a `.next/` directory containing the production application

### Configuration Process

1. **Environment Variable Setup:** Configure all required service credentials and API keys
2. **External Service Setup:** 
   - Create Supabase project and configure auth providers
   - Obtain OpenRouter API key
   - Set up CodeSandbox API access
   - Configure Freestyle hosting credentials

### Deployment Process

Depending on the chosen deployment method:

**Single Machine:**
- Copy build artifacts to server
- Set environment variables
- Run `bun run start` to launch the production server

**Docker Compose:**
- Build Docker images with `docker-compose build`
- Configure environment files
- Deploy with `docker-compose up -d`

**Cloud Platform:**
- Push to container registry or deploy via CI/CD
- Configure load balancer and health checks
- Scale horizontally based on traffic

Sources: [README.md:197-200](), [docs/content/docs/self-hosting/index.mdx:1-57]()

---

## Package Dependencies for Deployment

```mermaid
graph TB
    subgraph "Deployable Applications"
        WebClient["apps/web/client<br/>Primary Deployment Artifact"]
        Admin["apps/admin<br/>Optional Admin Dashboard"]
        Backend["apps/backend<br/>Optional Backend API"]
    end
    
    subgraph "Required Packages"
        DB["@onlook/db<br/>Supabase + Drizzle"]
        AI["@onlook/ai<br/>LLM Integration"]
        CodeProvider["@onlook/code-provider<br/>Sandbox SDK"]
        FileSystem["@onlook/file-system<br/>Virtual FS"]
        Models["@onlook/models<br/>Type Definitions"]
        UI["@onlook/ui<br/>Shared Components"]
    end
    
    WebClient --> DB
    WebClient --> AI
    WebClient --> CodeProvider
    WebClient --> FileSystem
    WebClient --> Models
    WebClient --> UI
    
    Admin --> DB
    Admin --> Models
    
    Backend --> DB
    Backend --> Models
    
    style WebClient fill:#f0f0f0
    style DB fill:#f0f0f0
```

**Package Dependency Graph for Deployment**

The web client (`apps/web/client`) is the primary deployment artifact and depends on all core packages. These packages are built as part of the monorepo build process and bundled with the Next.js application. The admin dashboard and backend API are optional components with lighter dependency footprints.

Sources: [README.md:172-195]()

---

## Support Resources

For deployment assistance and self-hosting support:

- **Documentation:** [docs.onlook.com](https://docs.onlook.com)
- **GitHub Repository:** [github.com/onlook-dev/onlook](https://github.com/onlook-dev/onlook)
- **Discord Community:** [discord.gg/onlook](https://discord.gg/hERDfFZCsH)
- **Development Setup:** See [Development Setup & Configuration](#9) for local development
- **Admin Dashboard Access:** Contact contact@onlook.com for enterprise admin dashboard access

Sources: [README.md:218-228](), [docs/content/docs/self-hosting/index.mdx:52-57]()

---

