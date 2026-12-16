<!-- source: DeepWiki mcp.deepwiki.com · repo uyoufu/UZonMail · page 2 System Architecture · fetched 2026-11-17 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend-src/UZonMailService/UZonMailService.csproj](backend-src/UZonMailService/UZonMailService.csproj)
- [backend-src/UzonMailDesktop/UzonMailDesktop.csproj](backend-src/UzonMailDesktop/UzonMailDesktop.csproj)
- [docs/docs/versions.md](docs/docs/versions.md)
- [ui-src/src/api/pro/license.ts](ui-src/src/api/pro/license.ts)
- [ui-src/src/api/user.ts](ui-src/src/api/user.ts)
- [ui-src/src/components/asyncTooltip/AsyncTooltip.vue](ui-src/src/components/asyncTooltip/AsyncTooltip.vue)
- [ui-src/src/config/app.config.ts](ui-src/src/config/app.config.ts)
- [ui-src/src/layouts/components/userInfo/userInfo.vue](ui-src/src/layouts/components/userInfo/userInfo.vue)
- [ui-src/src/layouts/normalLayout/normalLayout.vue](ui-src/src/layouts/normalLayout/normalLayout.vue)
- [ui-src/src/pages/login/loginIndex.vue](ui-src/src/pages/login/loginIndex.vue)
- [ui-src/src/pages/systemSetting/license/LicenseManager.vue](ui-src/src/pages/systemSetting/license/LicenseManager.vue)
- [ui-src/src/pages/systemSetting/userManager/useContextMenu.ts](ui-src/src/pages/systemSetting/userManager/useContextMenu.ts)
- [ui-src/src/router/routes.ts](ui-src/src/router/routes.ts)
- [ui-src/src/stores/routes.ts](ui-src/src/stores/routes.ts)
- [ui-src/src/stores/types.ts](ui-src/src/stores/types.ts)
- [ui-src/src/stores/user.ts](ui-src/src/stores/user.ts)

</details>



This document provides a comprehensive overview of UZonMail's system architecture, covering the core components, their interactions, and the overall system design. UZonMail is a comprehensive email mass-sending system that supports both desktop and web interfaces with a plugin-based architecture.

For detailed information about specific backend services, see [Backend Services](#3). For frontend application details, see [Frontend Application](#4). For email processing engine specifics, see [Email Processing Engine](#5).

## Architecture Overview

UZonMail follows a multi-tier architecture pattern with separate client applications, a centralized backend service, and a plugin-based extension system. The system is designed for scalability and supports multiple deployment scenarios.

### High-Level System Components

```mermaid
graph TB
    subgraph "Client Applications"
        UzonMailDesktop["UzonMailDesktop<br/>WPF Application"]
        WebUI["Web Frontend<br/>Vue.js + Quasar"]
    end
    
    subgraph "Backend Services"
        UZonMailService["UZonMailService<br/>ASP.NET Core Web API"]
        UZonMailCorePlugin["UZonMailCorePlugin<br/>Core Functionality"]
        UZonMailProPlugin["UZonMailProPlugin<br/>Professional Features"]
    end
    
    subgraph "Data Layer"
        MySQL["MySQL Database<br/>Production Storage"]
        SQLite["SQLite Database<br/>Development/Local"]
        Redis["Redis Cache<br/>SMTP Connection Pool"]
        QuartzSQLite["Quartz SQLite<br/>Job Scheduling"]
    end
    
    subgraph "External Services"
        SMTP["SMTP Servers<br/>Email Delivery"]
        MSGraph["Microsoft Graph API<br/>OAuth2 Integration"]
        ProxyServices["Dynamic Proxy Services<br/>IP Rotation"]
    end
    
    UzonMailDesktop -->|"HTTP/WebView2"| UZonMailService
    WebUI -->|"HTTP/SignalR"| UZonMailService
    
    UZonMailService --> UZonMailCorePlugin
    UZonMailService --> UZonMailProPlugin
    
    UZonMailCorePlugin --> MySQL
    UZonMailCorePlugin --> SQLite
    UZonMailCorePlugin --> Redis
    UZonMailCorePlugin --> QuartzSQLite
    
    UZonMailCorePlugin --> SMTP
    UZonMailCorePlugin --> MSGraph
    UZonMailCorePlugin --> ProxyServices
```

Sources: [backend-src/UZonMailService/UZonMailService.csproj:1-67](), [backend-src/UzonMailDesktop/UzonMailDesktop.csproj:1-47](), [ui-src/src/config/app.config.ts:1-44]()

## Client Applications

### Desktop Client Architecture

The desktop client is built as a WPF application that hosts a WebView2 component to render the web interface locally.

```mermaid
graph TB
    subgraph "UzonMailDesktop Process"
        WPFHost["WPF Host Application<br/>Main Window"]
        WebView2["WebView2 Component<br/>Embedded Browser"]
        SystemTray["System Tray Integration<br/>Background Operation"]
    end
    
    subgraph "Embedded Web Content"
        VueApp["Vue.js Application<br/>Same as Web UI"]
        QuasarComponents["Quasar UI Components<br/>Responsive Design"]
    end
    
    subgraph "Local Backend"
        EmbeddedService["UZonMailService<br/>Self-hosted"]
        LocalDB["SQLite Database<br/>Local Storage"]
    end
    
    WPFHost --> WebView2
    WPFHost --> SystemTray
    WebView2 --> VueApp
    VueApp --> QuasarComponents
    
    WebView2 -->|"HTTP localhost:9000"| EmbeddedService
    EmbeddedService --> LocalDB
```

Sources: [backend-src/UzonMailDesktop/UzonMailDesktop.csproj:8-9](), [ui-src/src/config/app.config.ts:12-13]()

### Web Client Architecture

The web client is a Single Page Application (SPA) built with Vue.js 3 and Quasar framework.

```mermaid
graph TB
    subgraph "Vue.js Application"
        Router["Vue Router<br/>Navigation Management"]
        Store["Pinia Store<br/>State Management"]
        Components["Vue Components<br/>UI Layer"]
    end
    
    subgraph "Quasar Framework"
        UIComponents["Quasar Components<br/>Material Design"]
        Plugins["Quasar Plugins<br/>Dialog, Notify, Loading"]
        Platform["Platform Detection<br/>Mobile/Desktop"]
    end
    
    subgraph "Core Stores"
        UserStore["useUserInfoStore<br/>Authentication State"]
        RoutesStore["useRoutesStore<br/>Dynamic Routes"]
    end
    
    subgraph "API Layer"
        HttpClient["httpClient<br/>Axios Instance"]
        SignalR["SignalR Client<br/>Real-time Updates"]
    end
    
    Router --> Store
    Store --> Components
    Components --> UIComponents
    UIComponents --> Plugins
    
    Store --> UserStore
    Store --> RoutesStore
    
    Components --> HttpClient
    Components --> SignalR
    
    HttpClient -->|"HTTP /api/v1"| BackendAPI["Backend API"]
    SignalR -->|"WebSocket /hubs/uzonMailHub"| BackendAPI
```

Sources: [ui-src/src/router/routes.ts:1-461](), [ui-src/src/stores/user.ts:1-184](), [ui-src/src/stores/routes.ts:1-79](), [ui-src/src/config/app.config.ts:13-14]()

## Backend Service Architecture

The backend service is built with ASP.NET Core and follows a plugin-based architecture pattern.

```mermaid
graph TB
    subgraph "UZonMailService Core"
        Startup["Program.cs<br/>Application Startup"]
        Controllers["API Controllers<br/>REST Endpoints"]
        SignalRHubs["SignalR Hubs<br/>Real-time Communication"]
        Middleware["Middleware Pipeline<br/>Authentication, CORS"]
    end
    
    subgraph "Plugin System"
        PluginLoader["Plugin Loader<br/>Dynamic Assembly Loading"]
        CorePlugin["UZonMailCorePlugin<br/>Essential Features"]
        ProPlugin["UZonMailProPlugin<br/>Premium Features"]
    end
    
    subgraph "Data Access Layer"
        EntityFramework["Entity Framework<br/>ORM"]
        DbContext["Database Context<br/>Data Models"]
        Repositories["Repository Pattern<br/>Data Abstraction"]
    end
    
    subgraph "Background Services"
        QuartzScheduler["Quartz Scheduler<br/>Job Management"]
        BackgroundTasks["Background Tasks<br/>Email Processing"]
    end
    
    Startup --> Controllers
    Startup --> SignalRHubs
    Startup --> Middleware
    Startup --> PluginLoader
    
    PluginLoader --> CorePlugin
    PluginLoader --> ProPlugin
    
    Controllers --> EntityFramework
    EntityFramework --> DbContext
    DbContext --> Repositories
    
    BackgroundTasks --> QuartzScheduler
```

Sources: [backend-src/UZonMailService/UZonMailService.csproj:16-67](), [ui-src/src/config/app.config.ts:25-26]()

## Authentication and Authorization System

The system implements a comprehensive authentication and authorization model with role-based access control.

```mermaid
graph TB
    subgraph "Authentication Flow"
        LoginPage["loginIndex.vue<br/>Login Interface"]
        UserLogin["userLogin API<br/>JWT Token Generation"]
        UserStore["useUserInfoStore<br/>Token Storage"]
    end
    
    subgraph "Authorization Model"
        Permissions["Permission System<br/>Role-based Access"]
        DynamicRoutes["Dynamic Routes<br/>Access Control"]
        LicenseManager["License Manager<br/>Feature Gating"]
    end
    
    subgraph "User Management"
        UserTypes["User Types<br/>Independent, SubUser"]
        UserStatus["User Status<br/>Normal, Forbidden"]
        Organizations["Organizations<br/>Multi-tenant"]
    end
    
    LoginPage -->|"POST /user/sign-in"| UserLogin
    UserLogin --> UserStore
    UserStore --> Permissions
    
    Permissions --> DynamicRoutes
    Permissions --> LicenseManager
    
    UserStore --> UserTypes
    UserStore --> UserStatus
    UserStore --> Organizations
    
    DynamicRoutes -->|"filterDynamicRouesByAccess"| RoutesStore["useRoutesStore"]
```

Sources: [ui-src/src/pages/login/loginIndex.vue:41-93](), [ui-src/src/api/user.ts:18-27](), [ui-src/src/stores/user.ts:8-184](), [ui-src/src/stores/routes.ts:10-40]()

## Plugin Architecture

The system uses a plugin-based architecture to separate core functionality from premium features.

```mermaid
graph TB
    subgraph "Plugin Loading"
        PluginDiscovery["Plugin Discovery<br/>Assembly Scanning"]
        PluginRegistration["Plugin Registration<br/>Dependency Injection"]
        PluginActivation["Plugin Activation<br/>License Verification"]
    end
    
    subgraph "Core Plugin"
        EmailSending["Email Sending<br/>SMTP, Graph API"]
        UserManagement["User Management<br/>Authentication"]
        BasicTemplates["Basic Templates<br/>HTML Processing"]
        FileManagement["File Management<br/>Attachments"]
    end
    
    subgraph "Pro Plugin"
        ProxyManagement["Proxy Management<br/>IP Rotation"]
        AdvancedTemplates["Advanced Templates<br/>JS Functions"]
        EmailCrawling["Email Crawling<br/>Lead Generation"]
        Analytics["Analytics<br/>Tracking, Statistics"]
    end
    
    subgraph "License System"
        LicenseValidation["License Validation<br/>Feature Unlocking"]
        LicenseTypes["License Types<br/>Community, Professional, Enterprise"]
    end
    
    PluginDiscovery --> PluginRegistration
    PluginRegistration --> PluginActivation
    PluginActivation --> LicenseValidation
    
    LicenseValidation --> LicenseTypes
    LicenseTypes --> CorePlugin["Core Plugin Features"]
    LicenseTypes --> ProPlugin["Pro Plugin Features"]
    
    CorePlugin --> EmailSending
    CorePlugin --> UserManagement
    CorePlugin --> BasicTemplates
    CorePlugin --> FileManagement
    
    ProPlugin --> ProxyManagement
    ProPlugin --> AdvancedTemplates
    ProPlugin --> EmailCrawling
    ProPlugin --> Analytics
```

Sources: [ui-src/src/stores/user.ts:85-87](), [ui-src/src/pages/systemSetting/license/LicenseManager.vue:1-176](), [ui-src/src/api/pro/license.ts:4-84]()

## Data Flow Architecture

The system processes data through multiple layers with caching and persistence strategies.

```mermaid
graph LR
    subgraph "Client Layer"
        UserInterface["User Interface<br/>Vue Components"]
        StateManagement["State Management<br/>Pinia Stores"]
    end
    
    subgraph "API Layer"
        Controllers["API Controllers<br/>REST Endpoints"]
        SignalRHubs["SignalR Hubs<br/>uzonMailHub"]
        Authentication["JWT Authentication<br/>Token Validation"]
    end
    
    subgraph "Business Logic"
        Services["Application Services<br/>Business Rules"]
        Validators["Data Validators<br/>Input Validation"]
        EmailEngine["Email Processing<br/>Sending Logic"]
    end
    
    subgraph "Data Persistence"
        MySQL["MySQL Database<br/>Production Data"]
        SQLite["SQLite Database<br/>Development/Jobs"]
        Redis["Redis Cache<br/>Session Storage"]
    end
    
    UserInterface --> StateManagement
    StateManagement -->|"HTTP Requests"| Controllers
    StateManagement -->|"WebSocket"| SignalRHubs
    
    Controllers --> Authentication
    SignalRHubs --> Authentication
    Authentication --> Services
    
    Services --> Validators
    Services --> EmailEngine
    
    Services --> MySQL
    Services --> SQLite
    Services --> Redis
    
    SignalRHubs -.->|"Progress Updates"| StateManagement
```

Sources: [ui-src/src/config/app.config.ts:13-14](), [ui-src/src/stores/user.ts:1-184](), [backend-src/UZonMailService/UZonMailService.csproj:35-47]()

## Deployment Architecture

The system supports multiple deployment scenarios from single-user desktop to enterprise server deployments.

### Desktop Deployment

| Component | Technology | Purpose |
|-----------|------------|---------|
| UzonMailDesktop.exe | WPF + WebView2 | Self-contained application |
| Embedded Backend | ASP.NET Core | Local API server |
| SQLite Database | File-based DB | Local data storage |
| Local Files | File System | Attachments and templates |

### Server Deployment

| Component | Technology | Purpose |
|-----------|------------|---------|
| UZonMailService | ASP.NET Core | Web API service |
| Web Frontend | Vue.js SPA | Browser-based interface |
| MySQL Database | Relational DB | Production data storage |
| Redis Cache | In-memory store | Session and connection caching |
| Docker Support | Containerization | Scalable deployment |

```mermaid
graph TB
    subgraph "Desktop Deployment"
        DesktopApp["UzonMailDesktop.exe<br/>Self-contained"]
        LocalBackend["Embedded UZonMailService<br/>Port 9000"]
        LocalDB["SQLite Database<br/>Local Files"]
    end
    
    subgraph "Server Deployment"
        WebServer["UZonMailService<br/>IIS/Nginx"]
        WebApp["Vue.js Frontend<br/>Static Files"]
        ProductionDB["MySQL Database<br/>Shared Storage"]
        CacheLayer["Redis Cache<br/>Performance"]
    end
    
    subgraph "Docker Deployment"
        DockerCompose["docker-compose.yml<br/>Orchestration"]
        ServiceContainer["Service Container<br/>UZonMailService"]
        DatabaseContainer["Database Container<br/>MySQL"]
        RedisContainer["Redis Container<br/>Cache"]
    end
    
    DesktopApp --> LocalBackend
    LocalBackend --> LocalDB
    
    WebServer --> WebApp
    WebServer --> ProductionDB
    WebServer --> CacheLayer
    
    DockerCompose --> ServiceContainer
    DockerCompose --> DatabaseContainer
    DockerCompose --> RedisContainer
```

Sources: [backend-src/UZonMailService/UZonMailService.csproj:1-67](), [backend-src/UzonMailDesktop/UzonMailDesktop.csproj:1-47](), [ui-src/src/config/app.config.ts:22-31]()

## Version and Configuration Management

The system maintains version consistency across client and server components with centralized configuration management.

| Configuration File | Purpose | Location |
|-------------------|---------|----------|
| `app.config.ts` | Frontend build configuration | ui-src/src/config/ |
| `appsettings.json` | Backend service configuration | Backend service root |
| `appsettings.Production.json` | Production overrides | Backend service root |
| `UZonMailService.csproj` | Backend build configuration | backend-src/UZonMailService/ |
| `UzonMailDesktop.csproj` | Desktop build configuration | backend-src/UzonMailDesktop/ |

The system enforces version compatibility between client and server components through version checks during login and displays version information on the login page.

Sources: [ui-src/src/config/app.config.ts:19](), [ui-src/src/pages/login/loginIndex.vue:95-109](), [backend-src/UZonMailService/UZonMailService.csproj:12-13](), [backend-src/UzonMailDesktop/UzonMailDesktop.csproj:11-12]()

---

