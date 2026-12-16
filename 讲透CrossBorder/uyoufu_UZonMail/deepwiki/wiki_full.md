# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/.vuepress/config.ts](docs/docs/.vuepress/config.ts)
- [docs/docs/.vuepress/navbar.ts](docs/docs/.vuepress/navbar.ts)
- [docs/docs/.vuepress/public/assets/image/stacked-peaks-haikei.svg](docs/docs/.vuepress/public/assets/image/stacked-peaks-haikei.svg)
- [docs/docs/.vuepress/theme.ts](docs/docs/.vuepress/theme.ts)
- [docs/docs/guide/README.md](docs/docs/guide/README.md)
- [docs/docs/guide/features/README.md](docs/docs/guide/features/README.md)
- [docs/docs/guide/features/detail.md](docs/docs/guide/features/detail.md)
- [docs/docs/guide/features/outlook.md](docs/docs/guide/features/outlook.md)
- [docs/docs/guide/features/proxy.md](docs/docs/guide/features/proxy.md)
- [docs/docs/guide/features/variable.md](docs/docs/guide/features/variable.md)
- [docs/docs/guide/installation/manual-upgrade.md](docs/docs/guide/installation/manual-upgrade.md)
- [docs/docs/guide/setup/nginx.md](docs/docs/guide/setup/nginx.md)
- [docs/docs/index.md](docs/docs/index.md)
- [readme.md](readme.md)
- [ui-src/src/pages/dashboard/useVersionChecker.ts](ui-src/src/pages/dashboard/useVersionChecker.ts)
- [ui-src/src/pages/help/StartGuide.vue](ui-src/src/pages/help/StartGuide.vue)

</details>



This document provides a comprehensive overview of UZonMail, an open-source email mass-sending system that combines enterprise-grade performance with modern web technologies. UZonMail supports both desktop and web-based interfaces, multi-user environments, and advanced email processing capabilities including template systems, variable substitution, and proxy management.

For detailed information about the backend service architecture, see [Backend Services](#3). For frontend implementation details, see [Frontend Application](#4). For email processing specifics, see [Email Processing Engine](#5).

Sources: [docs/docs/index.md:1-62](), [readme.md:1-107](), [docs/docs/guide/README.md:1-102]()

## System Architecture

UZonMail follows a modern web-based architecture with clear separation between frontend, backend, and data layers. The system supports multiple deployment models and provides both desktop and web-based user interfaces.

```mermaid
graph TB
    subgraph "Client Applications"
        WPF["UzonMailDesktop<br/>WPF Application<br/>WebView2 Integration"]
        VueApp["Web Frontend<br/>Vue.js + Quasar<br/>TypeScript"]
    end
    
    subgraph "API Layer"
        Controllers["ASP.NET Core Controllers<br/>REST API Endpoints"]
        SignalRHubs["SignalR Hubs<br/>Real-time Updates"]
        JWTAuth["JWT Authentication<br/>Token Management"]
    end
    
    subgraph "Backend Services"
        UZonMailService["UZonMailService<br/>Main Backend Service<br/>ASP.NET Core"]
        UZonMailCorePlugin["UZonMailCorePlugin<br/>Core Email Functionality"]
        UZonMailProPlugin["UZonMailProPlugin<br/>Professional Features"]
    end
    
    subgraph "Data Layer"
        MySQL["MySQL Database<br/>Production Environment"]
        SQLite["SQLite Database<br/>Development/Desktop"]
        Redis["Redis Cache<br/>SMTP Connection Pool"]
        QuartzDB["Quartz SQLite<br/>Job Scheduling"]
    end
    
    subgraph "External Services"
        SMTP["SMTP Servers<br/>Email Delivery"]
        MSGraph["Microsoft Graph API<br/>Outlook Integration"]
        ProxyServices["Dynamic Proxy Services<br/>IP Rotation"]
    end
    
    WPF --> Controllers
    VueApp --> Controllers
    VueApp --> SignalRHubs
    
    Controllers --> JWTAuth
    Controllers --> UZonMailService
    SignalRHubs --> UZonMailService
    
    UZonMailService --> UZonMailCorePlugin
    UZonMailService --> UZonMailProPlugin
    
    UZonMailCorePlugin --> MySQL
    UZonMailCorePlugin --> SQLite
    UZonMailCorePlugin --> Redis
    UZonMailCorePlugin --> QuartzDB
    
    UZonMailCorePlugin --> SMTP
    UZonMailCorePlugin --> MSGraph
    UZonMailCorePlugin --> ProxyServices
```

Sources: [docs/docs/guide/README.md:9-17](), [docs/docs/.vuepress/config.ts:5-18]()

## Core Components

### Frontend Applications

UZonMail provides two distinct frontend applications sharing the same Vue.js codebase:

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Desktop Client** | WPF + WebView2 | Windows desktop application with system tray integration |
| **Web Frontend** | Vue.js 3 + Quasar | Browser-based interface for multi-user environments |
| **State Management** | Pinia | Centralized application state |
| **Routing** | Vue Router | Single-page application navigation |

The desktop client embeds the web frontend using WebView2, providing seamless integration between native Windows functionality and the web-based user interface.

Sources: [ui-src/src/pages/help/StartGuide.vue:1-16](), [docs/docs/.vuepress/navbar.ts:1-85]()

### Backend Service Architecture

```mermaid
graph TB
    subgraph "UZonMailService"
        Startup["Startup.cs<br/>Service Configuration"]
        Controllers["Controllers<br/>API Endpoints"]
        Middleware["Middleware Pipeline<br/>Authentication/CORS"]
    end
    
    subgraph "Plugin System"
        IPlugin["IPlugin Interface<br/>Plugin Contract"]
        CorePlugin["UZonMailCorePlugin<br/>Core Email Services"]
        ProPlugin["UZonMailProPlugin<br/>Advanced Features"]
    end
    
    subgraph "Data Access"
        DbContext["EmailDbContext<br/>Entity Framework"]
        Repositories["Repository Pattern<br/>Data Abstraction"]
        Migrations["Database Migrations<br/>Schema Management"]
    end
    
    subgraph "Background Services"
        QuartzScheduler["Quartz.NET Scheduler<br/>Job Management"]
        SendingEngine["Email Sending Engine<br/>Multi-threaded Processing"]
        ProxyManager["Proxy Management<br/>IP Rotation Logic"]
    end
    
    Startup --> Controllers
    Controllers --> IPlugin
    IPlugin --> CorePlugin
    IPlugin --> ProPlugin
    
    CorePlugin --> DbContext
    CorePlugin --> Repositories
    CorePlugin --> QuartzScheduler
    CorePlugin --> SendingEngine
    CorePlugin --> ProxyManager
    
    DbContext --> Migrations
    Repositories --> DbContext
```

Sources: [docs/docs/guide/README.md:80-83](), [docs/docs/guide/features/README.md:16-55]()

## Technology Stack

### Backend Technologies

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Runtime** | .NET Core / ASP.NET Core | Cross-platform web API framework |
| **Database** | MySQL (production), SQLite (development) | Primary data storage |
| **Caching** | Redis | SMTP connection pooling and session management |
| **Job Scheduling** | Quartz.NET | Background task management |
| **Logging** | log4net | Application logging and monitoring |
| **Email Processing** | SMTP, Microsoft Graph API | Email delivery mechanisms |

### Frontend Technologies

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Framework** | Vue.js 3 | Reactive frontend framework |
| **UI Library** | Quasar Framework | Material Design components |
| **Language** | TypeScript | Type-safe JavaScript development |
| **Build Tool** | Yarn | Package management and build process |
| **Desktop Integration** | WPF + WebView2 | Windows desktop application shell |

Sources: [docs/docs/guide/README.md:88-94](), [ui-src/src/pages/dashboard/useVersionChecker.ts:1-41]()

## Key Features

### Email Processing Capabilities

UZonMail provides comprehensive email processing features designed for enterprise-scale operations:

**Multi-Sender Concurrent Processing**
- Support for unlimited SMTP accounts
- Multi-threaded concurrent sending
- Daily sending limits per account
- Automatic failover between senders

**Template and Variable System**
- HTML template support with visual editor
- Unlimited variable substitution
- Data-driven personalization
- JavaScript function variables

**Advanced Delivery Features**
- Proxy management with IP rotation
- Microsoft Graph API integration for Outlook
- Email tracking and analytics
- Subscription management

Sources: [readme.md:22-83](), [docs/docs/guide/README.md:27-84]()

### User Management and Security

| Feature | Description |
|---------|-------------|
| **Multi-User Support** | Role-based access control with admin and user roles |
| **JWT Authentication** | Token-based authentication for API access |
| **Password Security** | Encrypted SMTP password storage |
| **Permission Management** | Granular permissions for different user types |

Sources: [docs/docs/guide/features/detail.md:25-51]()

## Deployment Models

### Desktop Deployment
- Self-contained Windows executable
- Embedded SQLite database
- Local file storage
- Single-user operation

### Server Deployment
- Docker Compose configuration
- MySQL database backend
- Redis caching layer
- Multi-user web interface
- Nginx reverse proxy support

### Supported Platforms
- Windows (desktop and server)
- Linux (server deployment)
- macOS (development)
- Docker containers

Sources: [readme.md:95-102](), [docs/docs/guide/setup/nginx.md:1-56]()

## Version Management

UZonMail includes automatic version checking capabilities that notify administrators of available updates. The system checks against the official release repository and provides in-application update notifications.

```mermaid
graph LR
    ClientApp["Client Application<br/>useVersionChecker"]
    VersionAPI["Version API<br/>getServerVersion"]
    ReleaseRepo["Release Repository<br/>mail.uzoncloud.com"]
    
    ClientApp --> VersionAPI
    ClientApp --> ReleaseRepo
    VersionAPI --> ClientApp
```

Sources: [ui-src/src/pages/dashboard/useVersionChecker.ts:16-40](), [docs/docs/guide/installation/manual-upgrade.md:1-36]()

---

# Page: System Architecture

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

# Page: Backend Services

# Backend Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend-src/Plugins/UZonMailCorePlugin/Config/SubConfigs/MicrosoftEntraAppConfig.cs](backend-src/Plugins/UZonMailCorePlugin/Config/SubConfigs/MicrosoftEntraAppConfig.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Controllers/Emails/EmailBoxController.cs](backend-src/Plugins/UZonMailCorePlugin/Controllers/Emails/EmailBoxController.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Controllers/Emails/EmailGroupController.cs](backend-src/Plugins/UZonMailCorePlugin/Controllers/Emails/EmailGroupController.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Controllers/Emails/OutlookAuthorizationController.cs](backend-src/Plugins/UZonMailCorePlugin/Controllers/Emails/OutlookAuthorizationController.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Controllers/Emails/Requests/OutlookAuthorizationRequest.cs](backend-src/Plugins/UZonMailCorePlugin/Controllers/Emails/Requests/OutlookAuthorizationRequest.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Controllers/Emails/Requests/OutlookRefreshokenRequest.cs](backend-src/Plugins/UZonMailCorePlugin/Controllers/Emails/Requests/OutlookRefreshokenRequest.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Database/Validators/OutboxValidator.cs](backend-src/Plugins/UZonMailCorePlugin/Database/Validators/OutboxValidator.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/Emails/OutboxValidateService.cs](backend-src/Plugins/UZonMailCorePlugin/Services/Emails/OutboxValidateService.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/HostedServices/SetupBaseUrlWhenStartp.cs](backend-src/Plugins/UZonMailCorePlugin/Services/HostedServices/SetupBaseUrlWhenStartp.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Outboxes/OutboxEmailAddress.cs](backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Outboxes/OutboxEmailAddress.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/MsGraph/MsGraphClient.cs](backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/MsGraph/MsGraphClient.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/MsGraph/MsGraphParamsResolver.cs](backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/MsGraph/MsGraphParamsResolver.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/MsGraph/MsGraphSendMailRequest.cs](backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/MsGraph/MsGraphSendMailRequest.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/MsGraph/MsGraphSender.cs](backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/MsGraph/MsGraphSender.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/Smtp/SmtpClientFactory.cs](backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/Smtp/SmtpClientFactory.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/Smtp/SmtpSender.cs](backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/Smtp/SmtpSender.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/SendingGroupService.cs](backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/SendingGroupService.cs)
- [backend-src/Plugins/UZonMailCorePlugin/UZonMailCorePlugin.csproj](backend-src/Plugins/UZonMailCorePlugin/UZonMailCorePlugin.csproj)
- [backend-src/Plugins/UZonMailCorePlugin/data/init/outlookAuthorizeCallback.html](backend-src/Plugins/UZonMailCorePlugin/data/init/outlookAuthorizeCallback.html)
- [backend-src/UZonMailService/Program.cs](backend-src/UZonMailService/Program.cs)
- [backend-src/UZonMailService/appsettings.json](backend-src/UZonMailService/appsettings.json)

</details>



This document covers the backend services architecture of UZonMail, including the main ASP.NET Core service, plugin system, API controllers, core business services, and database layer. The backend provides REST APIs for email management, sending services, and system administration.

For information about the frontend application, see [Frontend Application](#4). For details about the email processing pipeline, see [Email Processing Engine](#5).

## Service Architecture Overview

The UZonMail backend follows a modular plugin-based architecture built on ASP.NET Core. The main service acts as a host for plugins that provide specific functionality.

### Core Service Components

```mermaid
graph TB
    subgraph "UZonMailService"
        Program["Program.cs<br/>Main Entry Point"]
        Startup["Service Configuration<br/>DI Container Setup"]
        Middleware["Custom Middleware<br/>Request Pipeline"]
    end
    
    subgraph "Plugin System"
        PluginLoader["PluginLoader<br/>Plugin Discovery"]
        CorePlugin["UZonMailCorePlugin<br/>Core Email Functionality"]
        ProPlugin["UZonMailProPlugin<br/>Professional Features"]
    end
    
    subgraph "API Layer"
        Controllers["REST Controllers<br/>API Endpoints"]
        SignalR["SignalR Hubs<br/>Real-time Updates"]
        Swagger["Swagger/OpenAPI<br/>API Documentation"]
    end
    
    subgraph "Business Services"
        SendingService["SendingGroupService<br/>Email Campaign Management"]
        ValidationService["OutboxValidateService<br/>Email Account Validation"]
        AuthService["TokenService<br/>Authentication"]
    end
    
    subgraph "Data Layer"
        SqlContext["SqlContext<br/>Entity Framework"]
        Repositories["Repository Pattern<br/>Data Access"]
        Migrations["Database Migrations<br/>Schema Updates"]
    end
    
    Program --> Startup
    Startup --> PluginLoader
    PluginLoader --> CorePlugin
    PluginLoader --> ProPlugin
    CorePlugin --> Controllers
    CorePlugin --> SignalR
    Controllers --> SendingService
    Controllers --> ValidationService
    Controllers --> AuthService
    SendingService --> SqlContext
    ValidationService --> SqlContext
    AuthService --> SqlContext
    SqlContext --> Repositories
    Repositories --> Migrations
```

**Main Service Entry Point**

The service initialization occurs in `Program.cs` which configures the web application, dependency injection, middleware pipeline, and plugin loading system.

Sources: [backend-src/UZonMailService/Program.cs:1-259]()

### Configuration System

The backend uses a hierarchical configuration system supporting multiple environments and sources:

| Configuration Area | Purpose | Key Settings |
|-------------------|---------|--------------|
| `TokenParams` | JWT authentication | Secret, Issuer, Audience, Expiration |
| `Database` | Multi-database support | SQLite, MySQL, Redis configurations |
| `Http` | Web server settings | Port, CORS, file upload limits |
| `Quartz` | Job scheduling | Database connection, thread pool |
| `MicrosoftEntraApp` | Outlook integration | ClientId, TenantId, ClientSecret |

Sources: [backend-src/UZonMailService/appsettings.json:1-162]()

## Plugin Architecture

UZonMail uses a plugin-based architecture where core functionality is provided by plugins loaded at runtime. This allows for modular development and feature extensibility.

### Plugin Loading Flow

```mermaid
graph TB
    ServiceStart["Service Startup"]
    PluginLoader["PluginLoader<br/>Plugin Discovery"]
    LoadPlugins["Load Plugin Assemblies"]
    RegisterServices["Register Plugin Services"]
    ConfigureApp["Configure Application"]
    
    ServiceStart --> PluginLoader
    PluginLoader --> LoadPlugins
    LoadPlugins --> RegisterServices
    RegisterServices --> ConfigureApp
    
    subgraph "Plugin Types"
        CorePlugin["UZonMailCorePlugin<br/>Core Email Features"]
        ProPlugin["UZonMailProPlugin<br/>Professional Features"]
    end
    
    LoadPlugins --> CorePlugin
    LoadPlugins --> ProPlugin
```

**Plugin Service Registration**

The plugin system automatically discovers and registers services, controllers, and other components from plugin assemblies.

Sources: [backend-src/UZonMailService/Program.cs:94-97](), [backend-src/UZonMailService/Program.cs:207-208](), [backend-src/UZonMailService/Program.cs:255-256]()

### Core Plugin Structure

The `UZonMailCorePlugin` provides the essential email functionality:

```mermaid
graph TB
    subgraph "UZonMailCorePlugin"
        Controllers["API Controllers<br/>REST Endpoints"]
        Services["Business Services<br/>Core Logic"]
        Database["Database Models<br/>Entity Framework"]
        Validators["Data Validators<br/>FluentValidation"]
    end
    
    subgraph "Controller Categories"
        EmailControllers["Email Management<br/>EmailBoxController, EmailGroupController"]
        SendingControllers["Email Sending<br/>SendingGroupController"]
        AuthControllers["Authentication<br/>OutlookAuthorizationController"]
    end
    
    subgraph "Service Categories"
        SendingServices["Sending Pipeline<br/>SendingGroupService"]
        ValidationServices["Account Validation<br/>OutboxValidateService"]
        ProxyServices["Network Proxy<br/>ProxyManager"]
    end
    
    Controllers --> EmailControllers
    Controllers --> SendingControllers
    Controllers --> AuthControllers
    
    Services --> SendingServices
    Services --> ValidationServices
    Services --> ProxyServices
```

Sources: [backend-src/Plugins/UZonMailCorePlugin/UZonMailCorePlugin.csproj:1-75]()

## API Layer

The backend exposes REST APIs through ASP.NET Core controllers with automatic OpenAPI documentation generation.

### API Structure

```mermaid
graph TB
    subgraph "API Endpoints"
        EmailAPI["Email Management APIs<br/>/api/v1/email-*"]
        SendingAPI["Sending Management APIs<br/>/api/v1/sending-*"]
        AuthAPI["Authentication APIs<br/>/api/v1/auth-*"]
        OutlookAPI["Outlook Integration APIs<br/>/api/v1/outlook-*"]
    end
    
    subgraph "Controllers"
        EmailBoxController["EmailBoxController<br/>Outbox/Inbox CRUD"]
        EmailGroupController["EmailGroupController<br/>Email Group Management"]
        SendingGroupController["SendingGroupController<br/>Campaign Management"]
        OutlookAuthController["OutlookAuthorizationController<br/>OAuth2 Flow"]
    end
    
    subgraph "Real-time Updates"
        SignalRHub["UzonMailHub<br/>Progress Updates"]
        ClientNotifications["Client Notifications<br/>Sending Status"]
    end
    
    EmailAPI --> EmailBoxController
    EmailAPI --> EmailGroupController
    SendingAPI --> SendingGroupController
    AuthAPI --> OutlookAuthController
    OutlookAPI --> OutlookAuthController
    
    SendingGroupController --> SignalRHub
    SignalRHub --> ClientNotifications
```

**Email Management APIs**

The `EmailBoxController` provides CRUD operations for email accounts (outboxes and inboxes) with validation and testing capabilities.

Sources: [backend-src/Plugins/UZonMailCorePlugin/Controllers/Emails/EmailBoxController.cs:1-497]()

**Outlook Integration APIs**

The `OutlookAuthorizationController` handles OAuth2 authentication flow for Microsoft Outlook accounts.

Sources: [backend-src/Plugins/UZonMailCorePlugin/Controllers/Emails/OutlookAuthorizationController.cs:1-120]()

### Authentication and Authorization

The backend implements JWT-based authentication with role-based authorization:

```mermaid
graph LR
    Client["Client Request"]
    JWTMiddleware["JWT Authentication<br/>Middleware"]
    AuthFilter["Authorization Filter<br/>Role Validation"]
    Controller["Controller Action"]
    
    Client --> JWTMiddleware
    JWTMiddleware --> AuthFilter
    AuthFilter --> Controller
    
    subgraph "Authentication Flow"
        TokenValidation["Token Validation<br/>JWT Signature Check"]
        UserContext["User Context<br/>Claims Extraction"]
        RoleCheck["Role Authorization<br/>Admin/User Permissions"]
    end
    
    JWTMiddleware --> TokenValidation
    TokenValidation --> UserContext
    AuthFilter --> RoleCheck
```

Sources: [backend-src/UZonMailService/Program.cs:148-158]()

## Core Services

The backend implements a service-oriented architecture with dependency injection for business logic components.

### Email Sending Services

```mermaid
graph TB
    subgraph "Sending Pipeline"
        SendingGroupService["SendingGroupService<br/>Campaign Management"]
        SendingEngine["SendingEngine<br/>Email Processing"]
        QueueManager["GroupTasksList<br/>Send Queue Management"]
    end
    
    subgraph "Email Senders"
        SmtpSender["SmtpSender<br/>SMTP Protocol"]
        MsGraphSender["MsGraphSender<br/>Microsoft Graph API"]
        SenderFactory["EmailSendersManager<br/>Sender Selection"]
    end
    
    subgraph "Support Services"
        OutboxValidation["OutboxValidateService<br/>Account Validation"]
        ProxyManager["ProxyManager<br/>IP Rotation"]
        EncryptService["EncryptService<br/>Password Security"]
    end
    
    SendingGroupService --> SendingEngine
    SendingEngine --> QueueManager
    QueueManager --> SenderFactory
    SenderFactory --> SmtpSender
    SenderFactory --> MsGraphSender
    
    SendingGroupService --> OutboxValidation
    SmtpSender --> ProxyManager
    SmtpSender --> EncryptService
    MsGraphSender --> EncryptService
```

**SendingGroupService**

The core service for managing email campaigns, handling validation, scheduling, and execution coordination.

Sources: [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/SendingGroupService.cs:1-404]()

**Email Account Validation**

The `OutboxValidateService` validates email account configurations by testing SMTP connections and authentication.

Sources: [backend-src/Plugins/UZonMailCorePlugin/Services/Emails/OutboxValidateService.cs:1-64]()

### Email Sender Implementations

```mermaid
graph TB
    subgraph "IEmailSender Interface"
        SenderInterface["IEmailSender<br/>Common Interface"]
        IsMatch["IsMatch()<br/>Sender Selection"]
        SendAsync["SendAsync()<br/>Email Delivery"]
        TestOutbox["TestOutbox()<br/>Account Validation"]
    end
    
    subgraph "SMTP Implementation"
        SmtpSender["SmtpSender<br/>Traditional SMTP"]
        SmtpClient["SmtpClient<br/>MailKit Library"]
        SmtpFactory["SmtpClientFactory<br/>Connection Pool"]
    end
    
    subgraph "Microsoft Graph Implementation"
        MsGraphSender["MsGraphSender<br/>Graph API"]
        MsGraphClient["MsGraphClient<br/>HTTP Client"]
        OAuth2Flow["OAuth2 Authentication<br/>Access Token Management"]
    end
    
    SenderInterface --> SmtpSender
    SenderInterface --> MsGraphSender
    
    SmtpSender --> SmtpClient
    SmtpSender --> SmtpFactory
    
    MsGraphSender --> MsGraphClient
    MsGraphClient --> OAuth2Flow
```

Sources: [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/Smtp/SmtpSender.cs:1-204](), [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/MsGraph/MsGraphSender.cs:1-95]()

## Database Layer

The backend supports multiple database systems through Entity Framework Core with automatic migrations.

### Database Architecture

```mermaid
graph TB
    subgraph "Database Support"
        SqlContext["SqlContext<br/>Base Context"]
        MySqlContext["MySqlContext<br/>MySQL Implementation"]
        SqLiteContext["SqLiteContext<br/>SQLite Implementation"]
    end
    
    subgraph "Entity Categories"
        EmailEntities["Email Management<br/>Outbox, Inbox, EmailGroup"]
        SendingEntities["Sending Pipeline<br/>SendingGroup, SendingItem"]
        UserEntities["User Management<br/>User, UserRole"]
        SystemEntities["System Data<br/>FileObject, Proxy"]
    end
    
    subgraph "External Databases"
        Redis["Redis<br/>Caching & Sessions"]
        QuartzSQLite["Quartz SQLite<br/>Job Scheduling"]
    end
    
    SqlContext --> MySqlContext
    SqlContext --> SqLiteContext
    
    SqlContext --> EmailEntities
    SqlContext --> SendingEntities
    SqlContext --> UserEntities
    SqlContext --> SystemEntities
    
    SqlContext -.-> Redis
    SqlContext -.-> QuartzSQLite
```

**Database Configuration**

The service supports multiple database providers with automatic provider selection based on configuration.

Sources: [backend-src/UZonMailService/Program.cs:128-130](), [backend-src/UZonMailService/appsettings.json:63-92]()

**Job Scheduling Database**

Quartz.NET uses a separate SQLite database for job persistence and scheduling.

Sources: [backend-src/UZonMailService/Program.cs:30-36](), [backend-src/UZonMailService/appsettings.json:147-160]()

## External Integrations

The backend integrates with external services for email delivery and network proxy management.

### Microsoft Graph Integration

```mermaid
graph TB
    subgraph "OAuth2 Flow"
        AuthRequest["Authorization Request<br/>OutlookAuthorizationRequest"]
        CallbackHandler["Authorization Callback<br/>OutlookAuthorizationController"]
        TokenRefresh["Token Refresh<br/>OutlookRefreshTokenRequest"]
    end
    
    subgraph "Graph API Client"
        MsGraphClient["MsGraphClient<br/>API Client"]
        ParamsResolver["MsGraphParamsResolver<br/>Configuration Parser"]
        SendMailRequest["MsGraphSendMailRequest<br/>Email Sending"]
    end
    
    subgraph "Authentication Flow"
        ClientCredentials["Client Credentials<br/>App-only Access"]
        RefreshToken["Refresh Token<br/>User Delegated Access"]
        AccessToken["Access Token<br/>API Authorization"]
    end
    
    AuthRequest --> CallbackHandler
    CallbackHandler --> TokenRefresh
    TokenRefresh --> MsGraphClient
    
    MsGraphClient --> ParamsResolver
    MsGraphClient --> SendMailRequest
    
    ParamsResolver --> ClientCredentials
    ParamsResolver --> RefreshToken
    ClientCredentials --> AccessToken
    RefreshToken --> AccessToken
```

Sources: [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/MsGraph/MsGraphClient.cs:1-234](), [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/MsGraph/MsGraphParamsResolver.cs:1-172](), [backend-src/Plugins/UZonMailCorePlugin/Controllers/Emails/OutlookAuthorizationController.cs:1-120]()

### Proxy Management System

The backend includes a sophisticated proxy management system for IP rotation and network routing.

```mermaid
graph TB
    subgraph "Proxy Management"
        ProxyManager["ProxyManager<br/>Proxy Selection"]
        ProxyHandler["ProxyHandler<br/>Provider Interface"]
        ProxyClient["ProxyClientAdapter<br/>Connection Wrapper"]
    end
    
    subgraph "Outbox Integration"
        OutboxAddress["OutboxEmailAddress<br/>Sending Account"]
        ProxySelection["Dynamic Proxy Selection<br/>IP Rotation Logic"]
        ConnectionPool["SMTP Connection Pool<br/>Proxy-aware Connections"]
    end
    
    subgraph "Health Monitoring"
        HealthCheck["Proxy Health Check<br/>Connection Validation"]
        ErrorHandling["Error Recovery<br/>Proxy Switching"]
        LoadBalancing["Load Balancing<br/>Distribution Logic"]
    end
    
    ProxyManager --> ProxyHandler
    ProxyHandler --> ProxyClient
    
    OutboxAddress --> ProxySelection
    ProxySelection --> ProxyManager
    ProxyManager --> ConnectionPool
    
    ProxyClient --> HealthCheck
    HealthCheck --> ErrorHandling
    ErrorHandling --> LoadBalancing
```

Sources: [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Outboxes/OutboxEmailAddress.cs:1-351](), [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/Smtp/SmtpClientFactory.cs:1-355]()

---

# Page: Main Service Configuration

# Main Service Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend-src/Plugins/UZonMailCorePlugin/Config/SubConfigs/MicrosoftEntraAppConfig.cs](backend-src/Plugins/UZonMailCorePlugin/Config/SubConfigs/MicrosoftEntraAppConfig.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Controllers/Emails/Requests/OutlookRefreshokenRequest.cs](backend-src/Plugins/UZonMailCorePlugin/Controllers/Emails/Requests/OutlookRefreshokenRequest.cs)
- [backend-src/Plugins/UZonMailCorePlugin/UZonMailCorePlugin.csproj](backend-src/Plugins/UZonMailCorePlugin/UZonMailCorePlugin.csproj)
- [backend-src/Plugins/UZonMailCorePlugin/data/init/outlookAuthorizeCallback.html](backend-src/Plugins/UZonMailCorePlugin/data/init/outlookAuthorizeCallback.html)
- [backend-src/UZonMailService/Program.cs](backend-src/UZonMailService/Program.cs)
- [backend-src/UZonMailService/appsettings.json](backend-src/UZonMailService/appsettings.json)

</details>



This document covers the main service configuration for UZonMail's backend service, including the startup process, dependency injection setup, middleware pipeline, and core service registration. The configuration system orchestrates the initialization of all backend components including databases, authentication, plugins, and external integrations.

For information about the plugin architecture and modular feature loading, see [Plugin Architecture](#3.2). For database schema and Entity Framework configuration, see [Database Layer](#3.3). For job scheduling configuration, see [Job Scheduling and Logging](#3.4).

## Configuration Architecture Overview

The UZonMail service configuration follows a layered architecture where configuration files drive the dependency injection container setup, which then initializes the middleware pipeline and plugin system.

```mermaid
graph TD
    subgraph "Configuration Sources"
        appsettings["appsettings.json"]
        appsettingsProd["appsettings.Production.json"]
        envVars["Environment Variables"]
    end
    
    subgraph "Configuration Binding"
        configBuilder["WebApplicationBuilder"]
        configSections["Configuration Sections"]
        configObjects["Configuration Objects"]
    end
    
    subgraph "Service Registration"
        serviceCollection["IServiceCollection"]
        pluginLoader["PluginLoader"]
        serviceExtensions["AddServices()"]
    end
    
    subgraph "Application Pipeline"
        webApp["WebApplication"]
        middlewarePipeline["Middleware Pipeline"]
        endpoints["Controller Endpoints"]
    end
    
    appsettings --> configBuilder
    appsettingsProd --> configBuilder
    envVars --> configBuilder
    
    configBuilder --> configSections
    configSections --> configObjects
    
    configObjects --> serviceCollection
    serviceCollection --> pluginLoader
    pluginLoader --> serviceExtensions
    
    serviceCollection --> webApp
    webApp --> middlewarePipeline
    middlewarePipeline --> endpoints
```

**Sources:** [backend-src/UZonMailService/Program.cs:38-45](), [backend-src/UZonMailService/appsettings.json:1-161]()

## Service Startup Process

The service startup follows a specific initialization sequence that sets up the application environment, loads configuration, registers services, and builds the middleware pipeline.

```mermaid
graph TD
    subgraph "Environment Setup"
        setWorkingDir["Directory.SetCurrentDirectory()"]
        createProductionConfig["Create appsettings.Production.json"]
        initQuartzDb["Initialize Quartz SQLite Database"]
    end
    
    subgraph "Application Builder"
        webAppOptions["WebApplicationOptions"]
        webAppBuilder["WebApplication.CreateBuilder()"]
        envCheck["Environment Check"]
    end
    
    subgraph "Service Registration Phase"
        loggingConfig["Logging Configuration"]
        httpClientConfig["HttpClient Registration"]
        mvcConfig["MVC + Controllers"]
        pluginRegistration["Plugin Loading"]
        swaggerConfig["Swagger/OpenAPI"]
        signalRConfig["SignalR"]
        dbConfig["Database Context"]
        authConfig["JWT Authentication"]
        corsConfig["CORS Configuration"]
        quartzConfig["Quartz Scheduler"]
    end
    
    subgraph "Application Build Phase"
        appBuild["app = builder.Build()"]
        staticFiles["Static File Middleware"]
        middleware["Middleware Pipeline"]
        endpoints["Endpoint Mapping"]
        pluginUse["Plugin Activation"]
        appRun["app.Run()"]
    end
    
    setWorkingDir --> createProductionConfig
    createProductionConfig --> initQuartzDb
    initQuartzDb --> webAppOptions
    
    webAppOptions --> webAppBuilder
    webAppBuilder --> envCheck
    envCheck --> loggingConfig
    
    loggingConfig --> httpClientConfig
    httpClientConfig --> mvcConfig
    mvcConfig --> pluginRegistration
    pluginRegistration --> swaggerConfig
    swaggerConfig --> signalRConfig
    signalRConfig --> dbConfig
    dbConfig --> authConfig
    authConfig --> corsConfig
    corsConfig --> quartzConfig
    
    quartzConfig --> appBuild
    appBuild --> staticFiles
    staticFiles --> middleware
    middleware --> endpoints
    endpoints --> pluginUse
    pluginUse --> appRun
```

**Sources:** [backend-src/UZonMailService/Program.cs:20-36](), [backend-src/UZonMailService/Program.cs:38-50](), [backend-src/UZonMailService/Program.cs:209-257]()

## Configuration Sections

The configuration system organizes settings into logical sections that correspond to different system components and features.

| Section | Purpose | Key Components |
|---------|---------|----------------|
| `TokenParams` | JWT authentication configuration | Secret, Issuer, Audience, Expiration |
| `System` | Application metadata | Name, Welcome message, Copyright, ICP info |
| `Database` | Data persistence configuration | SQLite, MySQL, Redis connection strings |
| `Http` | Web server configuration | Port, Base route, Listen settings |
| `Cors` | Cross-origin resource sharing | Allowed origins array |
| `User` | User management defaults | Admin credentials, Default password |
| `Quartz` | Job scheduling configuration | Connection string, Thread pool settings |
| `MicrosoftEntraApp` | Outlook integration | ClientId, TenantId, ClientSecret |
| `FileStorage` | File management | Root directory for uploads |
| `Logger` | Logging configuration | Log file paths, Output levels |

**Sources:** [backend-src/UZonMailService/appsettings.json:17-22](), [backend-src/UZonMailService/appsettings.json:66-92](), [backend-src/UZonMailService/appsettings.json:147-160]()

## Dependency Injection Container Setup

The service registration process configures the dependency injection container with all required services, following a specific order to handle dependencies correctly.

```mermaid
graph TD
    subgraph "Infrastructure Services"
        logging["services.AddLogging()"]
        httpClient["services.AddHttpClient()"]
        httpContext["services.AddHttpContextAccessor()"]
    end
    
    subgraph "Web Framework Services"
        controllers["services.AddControllers()"]
        signalR["services.AddSignalR()"]
        swagger["services.AddSwaggerGen()"]
        routing["services.SetupSlugifyCaseRoute()"]
    end
    
    subgraph "Data Services"
        sqlContext["services.AddSqlContext<>()"]
        redis["RedisConnectionConfig"]
        quartz["services.AddQuartz()"]
        quartzHosted["services.AddQuartzHostedService()"]
    end
    
    subgraph "Security Services"
        jwtAuth["services.AddJWTAuthentication()"]
        authBuilder["services.AddAuthorizationBuilder()"]
        corsServices["services.AddCors()"]
    end
    
    subgraph "Application Services"
        customServices["services.AddServices()"]
        pluginServices["pluginLoader.UseServices()"]
    end
    
    logging --> httpClient
    httpClient --> httpContext
    httpContext --> controllers
    
    controllers --> signalR
    signalR --> swagger
    swagger --> routing
    
    routing --> sqlContext
    sqlContext --> redis
    redis --> quartz
    quartz --> quartzHosted
    
    quartzHosted --> jwtAuth
    jwtAuth --> authBuilder
    authBuilder --> corsServices
    
    corsServices --> customServices
    customServices --> pluginServices
```

**Sources:** [backend-src/UZonMailService/Program.cs:57-61](), [backend-src/UZonMailService/Program.cs:83-96](), [backend-src/UZonMailService/Program.cs:129-153](), [backend-src/UZonMailService/Program.cs:204-207]()

## Middleware Pipeline Configuration

The middleware pipeline defines the request processing order, with each middleware component handling specific cross-cutting concerns.

```mermaid
graph TD
    subgraph "Request Processing Pipeline"
        incoming["Incoming HTTP Request"]
        defaultFiles["app.UseDefaultFiles()"]
        staticFiles["app.UseStaticFiles()"]
        publicFiles["Public Directory Static Files"]
        cors["app.UseCors()"]
        devMiddleware["Development Middleware"]
        auth["app.UseAuthentication()"]
        authz["app.UseAuthorization()"]
        vueMiddleware["app.UseVueASP()"]
        controllers["app.MapControllers()"]
        plugins["pluginLoader.UseApp()"]
        response["HTTP Response"]
    end
    
    incoming --> defaultFiles
    defaultFiles --> staticFiles
    staticFiles --> publicFiles
    publicFiles --> cors
    cors --> devMiddleware
    devMiddleware --> auth
    auth --> authz
    authz --> vueMiddleware
    vueMiddleware --> controllers
    controllers --> plugins
    plugins --> response
```

**Sources:** [backend-src/UZonMailService/Program.cs:211-257]()

## Database Configuration System

The database configuration supports multiple database providers with automatic selection based on configuration settings.

```mermaid
graph TD
    subgraph "Database Configuration"
        configSection["Database Configuration Section"]
        sqliteConfig["SQLite Configuration"]
        mysqlConfig["MySQL Configuration"]
        redisConfig["Redis Configuration"]
    end
    
    subgraph "Context Registration"
        addSqlContext["AddSqlContext<SqlContext, MySqlContext, SqLiteContext>()"]
        contextSelection["Database Provider Selection"]
        connectionString["Connection String Resolution"]
    end
    
    subgraph "Specialized Databases"
        quartzDb["Quartz SQLite Database"]
        quartzInit["Quartz Database Initialization"]
        quartzConfig["Quartz Configuration"]
    end
    
    configSection --> sqliteConfig
    configSection --> mysqlConfig
    configSection --> redisConfig
    
    sqliteConfig --> addSqlContext
    mysqlConfig --> addSqlContext
    redisConfig --> addSqlContext
    
    addSqlContext --> contextSelection
    contextSelection --> connectionString
    
    quartzDb --> quartzInit
    quartzInit --> quartzConfig
```

**Sources:** [backend-src/UZonMailService/Program.cs:129](), [backend-src/UZonMailService/Program.cs:30-36](), [backend-src/UZonMailService/appsettings.json:66-92]()

## Authentication and Authorization Setup

The authentication system configures JWT token validation and role-based authorization policies.

```mermaid
graph TD
    subgraph "JWT Configuration"
        tokenParams["TokenParams Configuration"]
        tokenSecret["UniqueSecret"]
        tokenIssuer["Issuer"]
        tokenAudience["Audience"]
        tokenExpire["Expiration Time"]
    end
    
    subgraph "Redis Integration"
        redisConfig["RedisConnectionConfig"]
        redisBinding["Configuration Binding"]
        redisConnection["Redis Connection"]
    end
    
    subgraph "Authentication Services"
        jwtAuth["AddJWTAuthentication()"]
        authMiddleware["UseAuthentication()"]
        authzMiddleware["UseAuthorization()"]
    end
    
    subgraph "Authorization Policies"
        authzBuilder["AddAuthorizationBuilder()"]
        adminPolicy["RequireAdmin Policy"]
        roleClaimCheck["ClaimTypes.Role = admin"]
    end
    
    tokenParams --> tokenSecret
    tokenParams --> tokenIssuer
    tokenParams --> tokenAudience
    tokenParams --> tokenExpire
    
    redisConfig --> redisBinding
    redisBinding --> redisConnection
    
    tokenSecret --> jwtAuth
    redisConnection --> jwtAuth
    jwtAuth --> authMiddleware
    authMiddleware --> authzMiddleware
    
    authzBuilder --> adminPolicy
    adminPolicy --> roleClaimCheck
```

**Sources:** [backend-src/UZonMailService/Program.cs:148-158](), [backend-src/UZonMailService/Program.cs:246-247](), [backend-src/UZonMailService/appsettings.json:17-22]()

## Plugin System Integration

The plugin system integrates with the main service configuration to enable modular feature loading and controller registration.

```mermaid
graph TD
    subgraph "Plugin Discovery"
        pluginLoader["PluginLoader('Plugins')"]
        pluginDirectory["Plugins Directory Scan"]
        pluginAssemblies["Plugin Assembly Loading"]
    end
    
    subgraph "MVC Integration"
        mvcBuilder["services.AddControllers()"]
        applicationParts["AddApplicationPart()"]
        controllerRegistration["Plugin Controller Registration"]
    end
    
    subgraph "Service Registration"
        pluginServices["pluginLoader.UseServices(builder)"]
        pluginServiceRegistration["Plugin Service Registration"]
        serviceCollection["IServiceCollection"]
    end
    
    subgraph "Application Integration"
        webApp["WebApplication"]
        pluginApp["pluginLoader.UseApp(app)"]
        pluginMiddleware["Plugin Middleware Registration"]
        pluginEndpoints["Plugin Endpoint Registration"]
    end
    
    pluginLoader --> pluginDirectory
    pluginDirectory --> pluginAssemblies
    
    mvcBuilder --> applicationParts
    pluginAssemblies --> applicationParts
    applicationParts --> controllerRegistration
    
    pluginServices --> pluginServiceRegistration
    pluginServiceRegistration --> serviceCollection
    
    webApp --> pluginApp
    pluginApp --> pluginMiddleware
    pluginMiddleware --> pluginEndpoints
```

**Sources:** [backend-src/UZonMailService/Program.cs:94-96](), [backend-src/UZonMailService/Program.cs:207](), [backend-src/UZonMailService/Program.cs:255]()

## Kestrel Server Configuration

The Kestrel web server configuration handles HTTP binding, request limits, and performance settings.

| Configuration | Setting | Purpose |
|---------------|---------|---------|
| `ListenAnyIP` | Boolean | Determines if server binds to all IPs or localhost only |
| `Port` | Integer | HTTP port for web server |
| `MaxRequestBodySize` | `int.MaxValue` | Maximum request body size for file uploads |
| `ValueLengthLimit` | `int.MaxValue` | Maximum form value length |
| `MultipartBodyLengthLimit` | `int.MaxValue` | Maximum multipart body length |

**Sources:** [backend-src/UZonMailService/Program.cs:189-201](), [backend-src/UZonMailService/Program.cs:183-187](), [backend-src/UZonMailService/appsettings.json:51-56]()

---

# Page: Plugin Architecture

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend-src/Plugins/UZonMailCorePlugin/Controllers/Emails/EmailBoxController.cs](backend-src/Plugins/UZonMailCorePlugin/Controllers/Emails/EmailBoxController.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Controllers/Emails/EmailGroupController.cs](backend-src/Plugins/UZonMailCorePlugin/Controllers/Emails/EmailGroupController.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Controllers/Emails/OutlookAuthorizationController.cs](backend-src/Plugins/UZonMailCorePlugin/Controllers/Emails/OutlookAuthorizationController.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Controllers/Emails/Requests/OutlookAuthorizationRequest.cs](backend-src/Plugins/UZonMailCorePlugin/Controllers/Emails/Requests/OutlookAuthorizationRequest.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Database/Validators/OutboxValidator.cs](backend-src/Plugins/UZonMailCorePlugin/Database/Validators/OutboxValidator.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/Emails/OutboxValidateService.cs](backend-src/Plugins/UZonMailCorePlugin/Services/Emails/OutboxValidateService.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/HostedServices/SetupBaseUrlWhenStartp.cs](backend-src/Plugins/UZonMailCorePlugin/Services/HostedServices/SetupBaseUrlWhenStartp.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Outboxes/OutboxEmailAddress.cs](backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Outboxes/OutboxEmailAddress.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/MsGraph/MsGraphClient.cs](backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/MsGraph/MsGraphClient.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/MsGraph/MsGraphParamsResolver.cs](backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/MsGraph/MsGraphParamsResolver.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/MsGraph/MsGraphSendMailRequest.cs](backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/MsGraph/MsGraphSendMailRequest.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/MsGraph/MsGraphSender.cs](backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/MsGraph/MsGraphSender.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/Smtp/SmtpClientFactory.cs](backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/Smtp/SmtpClientFactory.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/Smtp/SmtpSender.cs](backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/Smtp/SmtpSender.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/SendingGroupService.cs](backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/SendingGroupService.cs)

</details>



This document explains the plugin system architecture in UZonMail, focusing on the modular design that enables extensible email functionality through the `UZonMailCorePlugin` and related plugin mechanisms. The plugin architecture provides a framework for organizing services, controllers, and business logic into cohesive, reusable modules.

For information about the main service configuration and startup process, see [Main Service Configuration](#3.1). For database layer implementation details, see [Database Layer](#3.3).

## Overview

The UZonMail plugin architecture is built around a modular service-oriented design where functionality is organized into plugins that can be loaded and configured independently. The primary plugin is `UZonMailCorePlugin`, which contains the core email processing functionality, while additional plugins like `UZonMailProPlugin` provide extended features.

```mermaid
graph TB
    subgraph "Plugin Architecture"
        PluginHost["UZonMailService Host"]
        CorePlugin["UZonMailCorePlugin"]
        ProPlugin["UZonMailProPlugin"]
        
        subgraph "Core Plugin Components"
            Controllers["Controllers<br/>API Endpoints"]
            Services["Business Services<br/>Email Processing"]
            Validators["Data Validators<br/>Input Validation"]
            Senders["Email Senders<br/>SMTP/Graph"]
            HostedServices["Hosted Services<br/>Background Tasks"]
        end
        
        subgraph "Service Lifetimes"
            Singleton["ISingletonService<br/>Application-wide"]
            Scoped["IScopedService<br/>Request-scoped"]
            Transient["ITransientService<br/>Per-instance"]
        end
        
        subgraph "Extension Points"
            IEmailSender["IEmailSender Interface"]
            IHostedServiceStart["IHostedServiceStart Interface"]
            IWeight["IWeight Interface"]
        end
    end
    
    PluginHost --> CorePlugin
    PluginHost --> ProPlugin
    CorePlugin --> Controllers
    CorePlugin --> Services
    CorePlugin --> Validators
    CorePlugin --> Senders
    CorePlugin --> HostedServices
    
    Services --> Singleton
    Services --> Scoped
    Services --> Transient
    
    Senders --> IEmailSender
    HostedServices --> IHostedServiceStart
    Services --> IWeight
```

**Plugin Architecture Overview**

Sources: [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/SendingGroupService.cs:1-404](), [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/MsGraph/MsGraphSender.cs:1-94](), [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/Smtp/SmtpSender.cs:1-203]()

## Core Plugin Structure

The `UZonMailCorePlugin` is organized into several key functional areas that provide the foundational email processing capabilities:

| Component Type | Purpose | Examples |
|---|---|---|
| **Controllers** | HTTP API endpoints for client interactions | `EmailBoxController`, `EmailGroupController`, `OutlookAuthorizationController` |
| **Services** | Business logic and core functionality | `SendingGroupService`, `OutboxValidateService`, `EmailGroupService` |
| **Senders** | Email delivery implementations | `SmtpSender`, `MsGraphSender` |
| **Validators** | Data validation and business rules | `OutboxValidator`, `SendingGroupValidator` |
| **Factories** | Object creation and management | `SmtpClientFactory`, `MsGraphClientFactory` |
| **Hosted Services** | Background tasks and startup operations | `SetupBaseUrlWhenStartp` |

```mermaid
graph TB
    subgraph "UZonMailCorePlugin Structure"
        subgraph "API Layer"
            EmailBoxController["EmailBoxController<br/>Outbox/Inbox Management"]
            EmailGroupController["EmailGroupController<br/>Email Group Operations"]
            OutlookAuthController["OutlookAuthorizationController<br/>OAuth2 Integration"]
        end
        
        subgraph "Service Layer"
            SendingGroupService["SendingGroupService<br/>Campaign Management"]
            OutboxValidateService["OutboxValidateService<br/>Account Validation"]
            EmailGroupService["EmailGroupService<br/>Group Operations"]
        end
        
        subgraph "Sender Layer"
            SmtpSender["SmtpSender<br/>SMTP Protocol"]
            MsGraphSender["MsGraphSender<br/>Microsoft Graph API"]
            EmailSendersManager["EmailSendersManager<br/>Sender Selection"]
        end
        
        subgraph "Infrastructure"
            SmtpClientFactory["SmtpClientFactory<br/>SMTP Client Pool"]
            MsGraphClientFactory["MsGraphClientFactory<br/>Graph Client Pool"]
            MsGraphParamsResolver["MsGraphParamsResolver<br/>OAuth Parameter Resolution"]
        end
    end
    
    EmailBoxController --> OutboxValidateService
    EmailBoxController --> EmailGroupService
    EmailGroupController --> EmailGroupService
    OutlookAuthController --> MsGraphParamsResolver
    
    SendingGroupService --> EmailSendersManager
    OutboxValidateService --> EmailSendersManager
    EmailSendersManager --> SmtpSender
    EmailSendersManager --> MsGraphSender
    
    SmtpSender --> SmtpClientFactory
    MsGraphSender --> MsGraphClientFactory
    MsGraphSender --> MsGraphParamsResolver
```

**Core Plugin Component Structure**

Sources: [backend-src/Plugins/UZonMailCorePlugin/Controllers/Emails/EmailBoxController.cs:1-496](), [backend-src/Plugins/UZonMailCorePlugin/Controllers/Emails/EmailGroupController.cs:1-162](), [backend-src/Plugins/UZonMailCorePlugin/Controllers/Emails/OutlookAuthorizationController.cs:1-119](), [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/SendingGroupService.cs:1-404]()

## Service Registration and Dependency Injection

The plugin system uses a service lifetime management approach with three distinct scopes that determine how services are instantiated and managed:

```mermaid
graph TB
    subgraph "Service Lifetime Management"
        subgraph "ISingletonService"
            SmtpClientFactory["SmtpClientFactory<br/>SMTP Connection Pool"]
            SingletonNote["Created once per application<br/>Shared across all requests"]
        end
        
        subgraph "IScopedService"
            SendingGroupService["SendingGroupService<br/>Campaign Operations"]
            OutboxValidateService["OutboxValidateService<br/>Account Validation"]
            ScopedNote["Created once per request<br/>Disposed after request"]
        end
        
        subgraph "ITransientService"
            MsGraphParamsResolver["MsGraphParamsResolver<br/>OAuth Parameter Resolution"]
            OutlookAuthRequest["OutlookAuthorizationRequest<br/>OAuth Request Builder"]
            TransientNote["Created each time requested<br/>Short-lived instances"]
        end
    end
    
    SmtpClientFactory -.-> SingletonNote
    SendingGroupService -.-> ScopedNote
    OutboxValidateService -.-> ScopedNote
    MsGraphParamsResolver -.-> TransientNote
    OutlookAuthRequest -.-> TransientNote
```

**Service Lifetime Management**

The service registration follows these patterns:

- **Singleton Services** (`ISingletonService`): Long-lived services that maintain state across the application lifetime, such as connection pools and factories
- **Scoped Services** (`IScopedService`): Request-scoped services that are created per HTTP request or operation context
- **Transient Services** (`ITransientService`): Lightweight services created each time they are requested, typically for stateless operations

Sources: [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/Smtp/SmtpClientFactory.cs:25-354](), [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/SendingGroupService.cs:31-41](), [backend-src/Plugins/UZonMailCorePlugin/Services/Emails/OutboxValidateService.cs:21-21](), [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/MsGraph/MsGraphParamsResolver.cs:18-18]()

## Email Sending Pipeline Plugins

The email sending functionality is implemented through a plugin-based sender system that supports multiple delivery protocols. Each sender implements the `IEmailSender` interface and provides protocol-specific implementation:

```mermaid
graph TB
    subgraph "Email Sender Plugin System"
        IEmailSender["IEmailSender Interface"]
        EmailSendersManager["EmailSendersManager<br/>Sender Selection & Routing"]
        
        subgraph "Sender Implementations"
            SmtpSender["SmtpSender<br/>Order: MaxValue<br/>Default SMTP Protocol"]
            MsGraphSender["MsGraphSender<br/>Order: 0<br/>Microsoft Graph API"]
        end
        
        subgraph "Client Management"
            SmtpClientFactory["SmtpClientFactory<br/>SMTP Connection Pool"]
            MsGraphClientFactory["MsGraphClientFactory<br/>Graph Client Pool"]
            ThrottlingSmtpClient["ThrottlingSmtpClient<br/>Rate Limited SMTP"]
            MsGraphClient["MsGraphClient<br/>OAuth2 Graph Client"]
        end
        
        subgraph "Protocol Support"
            SmtpProtocol["SMTP Protocol<br/>Traditional Email"]
            GraphProtocol["Microsoft Graph API<br/>OAuth2 Email"]
            ProxySupport["Proxy Support<br/>IP Rotation"]
        end
    end
    
    EmailSendersManager --> IEmailSender
    SmtpSender --> IEmailSender
    MsGraphSender --> IEmailSender
    
    SmtpSender --> SmtpClientFactory
    MsGraphSender --> MsGraphClientFactory
    SmtpClientFactory --> ThrottlingSmtpClient
    MsGraphClientFactory --> MsGraphClient
    
    ThrottlingSmtpClient --> SmtpProtocol
    MsGraphClient --> GraphProtocol
    SmtpSender --> ProxySupport
```

**Email Sender Plugin Architecture**

The sender selection logic uses an `Order` property to determine priority:

- **MsGraphSender**: `Order = 0`, handles Outlook.com addresses using Microsoft Graph API
- **SmtpSender**: `Order = int.MaxValue`, serves as the default fallback for all other addresses

Each sender implements the `IsMatch()` method to determine if it can handle a specific outbox address, and the `SendAsync()` method to perform the actual email delivery.

Sources: [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/MsGraph/MsGraphSender.cs:13-94](), [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/Smtp/SmtpSender.cs:21-203](), [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/Smtp/SmtpClientFactory.cs:25-354]()

## Controller and API Plugins

The plugin system organizes API endpoints into functional controllers that handle specific domains of email management functionality:

```mermaid
graph TB
    subgraph "Controller Plugin Organization"
        subgraph "Email Management APIs"
            EmailBoxController["EmailBoxController<br/>/api/v1/email-box/*"]
            EmailGroupController["EmailGroupController<br/>/api/v1/email-group/*"]
        end
        
        subgraph "Authentication APIs"
            OutlookAuthController["OutlookAuthorizationController<br/>/api/v1/outlook-authorization/*"]
        end
        
        subgraph "Controller Features"
            CRUDOperations["CRUD Operations<br/>Create, Read, Update, Delete"]
            ValidationEndpoints["Validation Endpoints<br/>Account Testing"]
            AuthFlows["OAuth2 Flows<br/>Microsoft Graph Integration"]
            BulkOperations["Bulk Operations<br/>Batch Processing"]
        end
        
        subgraph "Data Flow"
            RequestValidation["Request Validation<br/>FluentValidation"]
            ServiceIntegration["Service Integration<br/>Business Logic"]
            ResponseFormatting["Response Formatting<br/>ResponseResult<T>"]
        end
    end
    
    EmailBoxController --> CRUDOperations
    EmailBoxController --> ValidationEndpoints
    EmailBoxController --> BulkOperations
    EmailGroupController --> CRUDOperations
    OutlookAuthController --> AuthFlows
    
    EmailBoxController --> RequestValidation
    EmailGroupController --> RequestValidation
    OutlookAuthController --> RequestValidation
    
    RequestValidation --> ServiceIntegration
    ServiceIntegration --> ResponseFormatting
```

**Controller Plugin Architecture**

Key controller endpoints include:

- **EmailBoxController**: Manages outbox/inbox CRUD operations, validation, and bulk operations
- **EmailGroupController**: Handles email group management and organization
- **OutlookAuthorizationController**: Manages OAuth2 authorization flows for Microsoft Graph integration

Sources: [backend-src/Plugins/UZonMailCorePlugin/Controllers/Emails/EmailBoxController.cs:18-496](), [backend-src/Plugins/UZonMailCorePlugin/Controllers/Emails/EmailGroupController.cs:15-162](), [backend-src/Plugins/UZonMailCorePlugin/Controllers/Emails/OutlookAuthorizationController.cs:17-119]()

## Validation and Business Logic Plugins

The plugin system includes comprehensive validation and business logic components that ensure data integrity and enforce business rules:

```mermaid
graph TB
    subgraph "Validation Plugin System"
        subgraph "Data Validators"
            OutboxValidator["OutboxValidator<br/>Outbox Entity Validation"]
            SendingGroupValidator["SendingGroupValidator<br/>Campaign Validation"]
            InboxValidator["InboxValidator<br/>Inbox Entity Validation"]
        end
        
        subgraph "Business Logic Services"
            OutboxValidateService["OutboxValidateService<br/>Account Connectivity Testing"]
            SendingGroupService["SendingGroupService<br/>Campaign Management Logic"]
            EmailGroupService["EmailGroupService<br/>Group Management Logic"]
        end
        
        subgraph "Validation Rules"
            EmailValidation["Email Address Validation<br/>Format & Domain Checks"]
            PasswordValidation["Password Validation<br/>OAuth2 & SMTP Credentials"]
            PortValidation["Port Validation<br/>SMTP Port Range Checks"]
            HostValidation["Host Validation<br/>SMTP Server Validation"]
        end
        
        subgraph "Business Rules"
            AccountLimits["Account Limits<br/>Daily Send Limits"]
            CooldownLogic["Cooldown Logic<br/>Rate Limiting"]
            ProxyRotation["Proxy Rotation<br/>IP Management"]
        end
    end
    
    OutboxValidator --> EmailValidation
    OutboxValidator --> PasswordValidation
    OutboxValidator --> PortValidation
    OutboxValidator --> HostValidation
    
    OutboxValidateService --> AccountLimits
    SendingGroupService --> CooldownLogic
    SendingGroupService --> ProxyRotation
    
    OutboxValidateService --> OutboxValidator
    SendingGroupService --> SendingGroupValidator
```

**Validation and Business Logic Architecture**

The validation system uses FluentValidation for data validation rules, with specific logic for different email providers:

- **Outlook.com addresses**: Special validation rules for OAuth2 credentials and Microsoft Graph integration
- **SMTP addresses**: Traditional validation for SMTP host, port, and authentication credentials
- **Business rules**: Account limits, cooldown periods, and proxy rotation logic

Sources: [backend-src/Plugins/UZonMailCorePlugin/Database/Validators/OutboxValidator.cs:4-31](), [backend-src/Plugins/UZonMailCorePlugin/Services/Emails/OutboxValidateService.cs:14-63](), [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/SendingGroupService.cs:26-404]()

## Plugin Loading and Configuration

The plugin system includes hosted services and configuration management components that handle application startup and runtime configuration:

```mermaid
graph TB
    subgraph "Plugin Loading System"
        subgraph "Hosted Services"
            IHostedServiceStart["IHostedServiceStart Interface"]
            SetupBaseUrlService["SetupBaseUrlWhenStartp<br/>Order: 0<br/>Frontend Configuration"]
        end
        
        subgraph "Configuration Management"
            AppConfig["Application Configuration<br/>appsettings.json"]
            FrontendConfig["Frontend Configuration<br/>wwwroot/app.config.json"]
            MsEntraConfig["Microsoft Entra App Config<br/>OAuth2 Settings"]
        end
        
        subgraph "Initialization Flow"
            ServiceRegistration["Service Registration<br/>Dependency Injection"]
            ConfigurationBinding["Configuration Binding<br/>IConfiguration"]
            StartupTasks["Startup Tasks<br/>Background Initialization"]
        end
        
        subgraph "Runtime Configuration"
            BaseUrlSetup["Base URL Setup<br/>Dynamic Configuration"]
            OAuth2Setup["OAuth2 Setup<br/>Microsoft Graph Integration"]
            ProxyConfiguration["Proxy Configuration<br/>Dynamic Proxy Management"]
        end
    end
    
    SetupBaseUrlService --> IHostedServiceStart
    SetupBaseUrlService --> FrontendConfig
    SetupBaseUrlService --> AppConfig
    
    ServiceRegistration --> ConfigurationBinding
    ConfigurationBinding --> StartupTasks
    StartupTasks --> BaseUrlSetup
    StartupTasks --> OAuth2Setup
    StartupTasks --> ProxyConfiguration
    
    MsEntraConfig --> OAuth2Setup
```

**Plugin Loading and Configuration Architecture**

The plugin loading process follows these steps:

1. **Service Registration**: Services are registered with the DI container based on their interface implementations
2. **Configuration Binding**: Configuration values are bound from `appsettings.json` and other sources
3. **Hosted Service Execution**: Services implementing `IHostedServiceStart` execute in order during startup
4. **Runtime Configuration**: Dynamic configuration updates are applied as needed

The `SetupBaseUrlWhenStartp` service demonstrates this pattern by updating the frontend configuration file with the correct base URL during application startup.

Sources: [backend-src/Plugins/UZonMailCorePlugin/Services/HostedServices/SetupBaseUrlWhenStartp.cs:6-35](), [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/Sender/MsGraph/MsGraphParamsResolver.cs:18-171]()

---

# Page: Database Layer

# Database Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend-src/Plugins/UZonMailCorePlugin/Controllers/Settings/NotificationSettingController.cs](backend-src/Plugins/UZonMailCorePlugin/Controllers/Settings/NotificationSettingController.cs)
- [backend-src/UZonMailDB/Migrations/MySql/20250607054001_addSendingGroupSorceType.Designer.cs](backend-src/UZonMailDB/Migrations/MySql/20250607054001_addSendingGroupSorceType.Designer.cs)
- [backend-src/UZonMailDB/Migrations/MySql/20250607054001_addSendingGroupSorceType.cs](backend-src/UZonMailDB/Migrations/MySql/20250607054001_addSendingGroupSorceType.cs)
- [backend-src/UZonMailDB/Migrations/MySql/MySqlContextModelSnapshot.cs](backend-src/UZonMailDB/Migrations/MySql/MySqlContextModelSnapshot.cs)
- [backend-src/UZonMailDB/Migrations/SqLite/SqLiteContextModelSnapshot.cs](backend-src/UZonMailDB/Migrations/SqLite/SqLiteContextModelSnapshot.cs)
- [backend-src/UZonMailDB/readme.md](backend-src/UZonMailDB/readme.md)

</details>



The Database Layer provides the data persistence foundation for UZonMail, supporting both MySQL and SQLite databases through Entity Framework Core. This layer manages email sending campaigns, user authentication, file storage, and system configuration data with a comprehensive schema designed for scalability and multi-tenancy.

For information about the main service configuration that initializes the database contexts, see [Main Service Configuration](#3.1). For details about plugin architecture that extends database functionality, see [Plugin Architecture](#3.2).

## Database Architecture Overview

UZonMail implements a dual-database architecture supporting both production MySQL deployments and development SQLite instances. The system uses Entity Framework Core with separate database contexts and migration paths.

```mermaid
graph TB
    subgraph "Database Contexts"
        MySqlContext["MySqlContext<br/>Production Database"]
        SqLiteContext["SqLiteContext<br/>Development Database"]
    end
    
    subgraph "Entity Framework Core"
        DbContext["DbContext<br/>Base Context"]
        Migrations["Migration System<br/>Schema Versioning"]
        ModelBuilder["ModelBuilder<br/>Entity Configuration"]
    end
    
    subgraph "Database Providers"
        MySQL["MySQL Database<br/>Production Environment"]
        SQLite["SQLite Database<br/>Development Environment"]
    end
    
    subgraph "Schema Management"
        MySqlMigrations["MySQL Migrations<br/>Migrations/MySql/"]
        SqLiteMigrations["SQLite Migrations<br/>Migrations/SqLite/"]
    end
    
    MySqlContext --> DbContext
    SqLiteContext --> DbContext
    
    DbContext --> Migrations
    DbContext --> ModelBuilder
    
    MySqlContext --> MySQL
    SqLiteContext --> SQLite
    
    Migrations --> MySqlMigrations
    Migrations --> SqLiteMigrations
    
    MySqlMigrations --> MySQL
    SqLiteMigrations --> SQLite
```

**Sources**: [backend-src/UZonMailDB/Migrations/MySql/MySqlContextModelSnapshot.cs:1-23](), [backend-src/UZonMailDB/Migrations/SqLite/SqLiteContextModelSnapshot.cs:1-18](), [backend-src/UZonMailDB/readme.md:1-25]()

## Core Entity Categories

The database schema is organized into several functional domains, each supporting specific aspects of the email mass-sending system.

### Email Sending Entities

```mermaid
erDiagram
    SendingGroup {
        long Id PK
        string ObjectId
        string Subjects
        string Body
        string Inboxes
        int InboxesCount
        int OutboxesCount
        int Status
        int SendingType
        int SourceType
        DateTime ScheduleDate
        DateTime SendStartDate
        DateTime SendEndDate
        int TotalCount
        int SentCount
        int SuccessCount
        long UserId
        string ProxyIds
        string Data
        bool IsDistributed
    }
    
    SendingItem {
        long Id PK
        string ObjectId
        string Subject
        string Content
        string Inboxes
        string ToEmails
        string FromEmail
        string CC
        string BCC
        int Status
        DateTime SendDate
        DateTime ReadDate
        string SendResult
        int TriedCount
        long SendingGroupId FK
        long OutBoxId
        long ProxyId
        long UserId
        bool EnableEmailTracker
        string ReceiptId
    }
    
    SendingItemInbox {
        long Id PK
        string ObjectId
        long SendingItemId
        long InboxId
        string ToEmail
        string FromEmail
        DateTime SendDate
        int Role
        long OrganizationId
    }
    
    EmailAddress {
        long Id PK
        string ObjectId
        string Email
        string Name
        DateTime CreateDate
    }
    
    SendingGroup ||--o{ SendingItem : "contains"
    SendingItem ||--o{ SendingItemInbox : "delivers to"
```

**Sources**: [backend-src/UZonMailDB/Migrations/MySql/MySqlContextModelSnapshot.cs:213-405](), [backend-src/UZonMailDB/Migrations/SqLite/SqLiteContextModelSnapshot.cs:204-438]()

### Email Management Entities

```mermaid
erDiagram
    EmailGroup {
        long Id PK
        string ObjectId
        string Name
        string Description
        string Icon
        int Type
        int ParentId
        long Order
        bool IsDefault
        long UserId FK
    }
    
    Inbox {
        long Id PK
        string ObjectId
        string Email
        string Name
        string Domain
        string Description
        long EmailGroupId FK
        long UserId
        long OrganizationId
        int Status
        DateTime LastBeDeliveredDate
        DateTime LastSuccessDeliveryDate
        long MinInboxCooldownHours
        string ValidFailReason
        string Remark
        int LinkCount
    }
    
    Outbox {
        long Id PK
        string ObjectId
        string Email
        string Name
        string UserName
        string Password
        string SmtpHost
        int SmtpPort
        bool EnableSSL
        string Domain
        long EmailGroupId FK
        long UserId
        long ProxyId
        bool IsValid
        int Status
        int MaxSendCountPerDay
        int SentTotalToday
        string ReplyToEmails
        string ValidFailReason
        string Remark
        int LinkCount
        int Weight
    }
    
    SmtpInfo {
        long Id PK
        string ObjectId
        string Domain
        string Host
        int Port
        bool EnableSSL
        int SecurityProtocol
    }
    
    EmailGroup ||--o{ Inbox : "organizes"
    EmailGroup ||--o{ Outbox : "groups"
```

**Sources**: [backend-src/UZonMailDB/Migrations/MySql/MySqlContextModelSnapshot.cs:455-722](), [backend-src/UZonMailDB/Migrations/SqLite/SqLiteContextModelSnapshot.cs:440-698]()

## Database Configuration and Migrations

The system uses Entity Framework Core migrations to manage schema changes across both database providers. Migration commands are documented for both MySQL and SQLite contexts.

### Migration Management

| Operation | MySQL Command | SQLite Command |
|-----------|---------------|----------------|
| Add Migration | `dotnet ef migrations add <name> --context MysqlContext --output-dir Migrations/Mysql` | `dotnet ef migrations add <name> --context SqLiteContext --output-dir Migrations/SqLite` |
| Remove Migration | `dotnet ef migrations remove --context MysqlContext` | `dotnet ef migrations remove --context SqLiteContext` |

### Database Context Features

Both `MySqlContext` and `SqLiteContext` implement:

- **Soft Deletion**: All entities inherit base properties including `IsDeleted` and `IsHidden` flags
- **Audit Trail**: Common fields include `CreateDate`, `ObjectId`, and organizational tracking
- **Multi-tenancy**: Support for `UserId` and `OrganizationId` across entities
- **Unique Constraints**: Email uniqueness per user, role name uniqueness, etc.
- **Foreign Key Relationships**: Comprehensive referential integrity with cascade behaviors

**Sources**: [backend-src/UZonMailDB/readme.md:8-25](), [backend-src/UZonMailDB/Migrations/MySql/MySqlContextModelSnapshot.cs:19-26](), [backend-src/UZonMailDB/Migrations/SqLite/SqLiteContextModelSnapshot.cs:17-18]()

## File Storage and Template System

The database includes sophisticated file management and template systems supporting email attachments and reusable content.

```mermaid
erDiagram
    FileBucket {
        long Id PK
        string ObjectId
        string BucketName
        string RootDir
        string Description
        bool IsDefault
    }
    
    FileObject {
        long Id PK
        string ObjectId
        string Path
        string Sha256
        long Size
        long FileBucketId FK
        DateTime LastModifyDate
        int LinkCount
    }
    
    FileUsage {
        long Id PK
        string ObjectId
        string FileName
        string DisplayName
        string UniqueName
        long FileObjectId FK
        long OwnerUserId FK
        bool IsPublic
    }
    
    FileReader {
        long Id PK
        string ObjectId
        string FileName
        long FileObjectId FK
        long UserId
        DateTime ExpireDate
        DateTime FirstDate
        DateTime LastDate
        int MaxVisitCount
        int VisitedCount
    }
    
    EmailTemplate {
        long Id PK
        string ObjectId
        string Name
        string Content
        string Description
        string Thumbnail
        long UserId
    }
    
    FileBucket ||--o{ FileObject : "contains"
    FileObject ||--o{ FileUsage : "references"
    FileObject ||--o{ FileReader : "accessed by"
```

**Sources**: [backend-src/UZonMailDB/Migrations/MySql/MySqlContextModelSnapshot.cs:724-917](), [backend-src/UZonMailDB/Migrations/MySql/MySqlContextModelSnapshot.cs:1274-1316]()

## User Management and Permissions

The system implements role-based access control with hierarchical organization support.

```mermaid
erDiagram
    User {
        long Id PK
        string ObjectId
        string UserId
        string UserName
        string Password
        string Avatar
        string ConnectionId
        long DepartmentId
        long OrganizationId
        long CreateBy
        bool IsSuperAdmin
        bool IsSystsemUser
        int Status
        int Type
        int Weight
    }
    
    Department {
        long Id PK
        string ObjectId
        string Name
        string FullPath
        string Description
        long ParentId
        int Type
        bool IsSystem
    }
    
    Role {
        long Id PK
        string ObjectId
        string Name
        string Description
        string Icon
        long OrganizationId
        int PermissionCodesCount
    }
    
    PermissionCode {
        long Id PK
        string ObjectId
        string Code
        string Description
        bool IsNegative
    }
    
    UserRoles {
        long Id PK
        string ObjectId
        long UserId FK
        long OrganizationId
    }
    
    User ||--o| UserRoles : "has"
    Role }o--o{ PermissionCode : "grants"
    Role }o--o{ UserRoles : "assigned to"
```

**Sources**: [backend-src/UZonMailDB/Migrations/MySql/MySqlContextModelSnapshot.cs:919-1158](), [backend-src/UZonMailDB/Migrations/MySql/MySqlContextModelSnapshot.cs:1034-1122]()

## Application Settings and Proxy Configuration

The system maintains flexible configuration through a generic settings table and proxy management for IP rotation.

### AppSetting Entity Structure

The `AppSetting` entity provides a flexible key-value store supporting multiple data types:

- **BoolValue**: Boolean configuration flags
- **IntValue**: Integer settings
- **LongValue**: Long integer values
- **StringValue**: String configurations
- **Json**: Complex object serialization
- **DateTime**: Timestamp settings

### Proxy Management

The `Proxy` entity supports dynamic IP rotation for email sending:

```mermaid
erDiagram
    AppSetting {
        long Id PK
        string ObjectId
        string Key
        string StringValue
        int IntValue
        long LongValue
        bool BoolValue
        string Json
        DateTime DateTime
        int Type
        long UserId
        long OrganizationId
    }
    
    Proxy {
        long Id PK
        string ObjectId
        string Name
        string Url
        string Description
        string MatchRegex
        bool IsActive
        bool IsShared
        int Priority
        long UserId
        long OrganizationId
    }
```

**Sources**: [backend-src/UZonMailDB/Migrations/MySql/MySqlContextModelSnapshot.cs:1160-1273](), [backend-src/Plugins/UZonMailCorePlugin/Controllers/Settings/NotificationSettingController.cs:18-77]()

## Recent Schema Changes

The database schema includes recent enhancements to support improved email campaign management:

### SendingGroup SourceType Addition

A recent migration added the `SourceType` field to the `SendingGroups` table to track the origin of email campaigns:

```sql
ALTER TABLE SendingGroups ADD COLUMN SourceType INT NOT NULL DEFAULT 0;
```

This enhancement allows the system to distinguish between different campaign creation methods and provides better categorization for reporting and analytics.

**Sources**: [backend-src/UZonMailDB/Migrations/MySql/20250607054001_addSendingGroupSorceType.cs:10-18](), [backend-src/UZonMailDB/Migrations/MySql/20250607054001_addSendingGroupSorceType.Designer.cs:287-291]()

---

# Page: Job Scheduling and Logging

# Job Scheduling and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend-src/UZonMailService/Quartz/quartz-sqlite.sqlite3](backend-src/UZonMailService/Quartz/quartz-sqlite.sqlite3)
- [backend-src/UZonMailService/log4net.config](backend-src/UZonMailService/log4net.config)

</details>



## Purpose and Scope

This document covers the job scheduling and logging infrastructure within UZonMail's backend services. The job scheduling system uses Quartz.NET to manage background tasks, particularly for email sending operations, while the logging system uses log4net to provide comprehensive application monitoring and debugging capabilities.

For information about the email sending pipeline that these jobs execute, see [Email Processing Engine](#5). For details about the main service configuration that bootstraps these systems, see [Main Service Configuration](#3.1).

## Job Scheduling Architecture

UZonMail implements a robust job scheduling system using Quartz.NET to manage background tasks, primarily focused on email sending operations. The system uses SQLite as the job store to persist job definitions and execution state.

### Quartz.NET Job Management System

```mermaid
graph TB
    subgraph "Quartz Scheduler Infrastructure"
        QuartzScheduler["IScheduler"]
        QuartzSQLite[("QuartzSQLite.db")]
        JobStore["SQLiteJobStore"]
    end
    
    subgraph "Job Types"
        SendingJobs["Email Sending Jobs"]
        MaintenanceJobs["Maintenance Jobs"]
        ProxyJobs["Proxy Health Check Jobs"]
    end
    
    subgraph "Job Execution Context"
        JobExecutionContext["IJobExecutionContext"]
        JobDataMap["JobDataMap"]
        TriggerInfo["Trigger Information"]
    end
    
    subgraph "Integration Points"
        PluginServices["Plugin Services"]
        SendingEngine["Email Sending Engine"]
        ProxyManager["Proxy Manager"]
    end
    
    QuartzScheduler --> JobStore
    JobStore --> QuartzSQLite
    QuartzScheduler --> SendingJobs
    QuartzScheduler --> MaintenanceJobs
    QuartzScheduler --> ProxyJobs
    
    SendingJobs --> JobExecutionContext
    MaintenanceJobs --> JobExecutionContext
    ProxyJobs --> JobExecutionContext
    
    JobExecutionContext --> JobDataMap
    JobExecutionContext --> TriggerInfo
    
    SendingJobs --> SendingEngine
    MaintenanceJobs --> PluginServices
    ProxyJobs --> ProxyManager
```

### Job Lifecycle Management

The scheduling system manages various types of background jobs with different execution patterns:

| Job Type | Purpose | Trigger Pattern | Persistence |
|----------|---------|-----------------|-------------|
| Email Sending Jobs | Execute email campaigns | Time-based, Immediate | SQLite JobStore |
| Maintenance Jobs | System cleanup tasks | Periodic (Cron) | SQLite JobStore |
| Proxy Health Checks | Monitor proxy availability | Interval-based | SQLite JobStore |

```mermaid
stateDiagram-v2
    [*] --> Scheduled
    Scheduled --> Triggered : "Trigger Fires"
    Triggered --> Executing : "Job Starts"
    Executing --> Completed : "Success"
    Executing --> Failed : "Exception"
    Executing --> Vetoed : "Listener Veto"
    Completed --> [*]
    Failed --> [*]
    Vetoed --> Scheduled : "Reschedule"
    Failed --> Scheduled : "Retry Policy"
```

Sources: System architecture diagrams, Quartz.NET integration patterns

## Logging System Configuration

UZonMail uses log4net for comprehensive logging across all system components. The logging configuration provides multiple output targets with consistent formatting and appropriate log levels.

### Log4net Appender Configuration

```mermaid
graph TB
    subgraph "Log4net Configuration"
        LoggerRoot["Root Logger"]
        LogLevel["TRACE Level"]
    end
    
    subgraph "Appenders"
        ConsoleAppender["ManagedColoredConsoleAppender"]
        RollingFileAppender["RollingFileAppender"]
        TraceAppender["TraceAppender"]
    end
    
    subgraph "Output Targets"
        ConsoleOutput["Console Output"]
        LogFiles["./logs/uzon-mail.log"]
        TraceOutput["Debug Trace"]
    end
    
    subgraph "Formatting"
        PatternLayout["PatternLayout"]
        ConversionPattern["Date Level Logger.Method [Line] - Message"]
    end
    
    LoggerRoot --> LogLevel
    LoggerRoot --> ConsoleAppender
    LoggerRoot --> RollingFileAppender
    LoggerRoot --> TraceAppender
    
    ConsoleAppender --> ConsoleOutput
    RollingFileAppender --> LogFiles
    TraceAppender --> TraceOutput
    
    ConsoleAppender --> PatternLayout
    RollingFileAppender --> PatternLayout
    TraceAppender --> PatternLayout
    
    PatternLayout --> ConversionPattern
```

### Logging Configuration Details

The log4net configuration defines comprehensive logging with multiple appenders:

**Console Appender Configuration:**
- **Type:** `ManagedColoredConsoleAppender`
- **Color Mapping:** ERROR (Red), WARN (Yellow), INFO (White), DEBUG (Green)
- **Pattern:** `%date %5level %logger.%method [%line] - message: %message %newline %exception`

**Rolling File Appender Configuration:**
- **File Path:** `./logs/uzon-mail.log`
- **Maximum File Size:** 100KB
- **Max Backup Files:** 2
- **Append Mode:** Enabled

**Trace Appender Configuration:**
- **Type:** `TraceAppender`
- **Integration:** System.Diagnostics.Trace

Sources: [backend-src/UZonMailService/log4net.config:1-49]()

### Log Pattern Format

The logging system uses a consistent pattern across all appenders:

```
%date %5level %logger.%method [%line] - message: %message %newline %exception
```

This pattern provides:
- **Date/Time:** Full timestamp of log entry
- **Level:** 5-character padded log level (TRACE, DEBUG, INFO, WARN, ERROR)
- **Logger:** Class name generating the log
- **Method:** Method name where log was generated
- **Line Number:** Source code line number
- **Message:** Actual log message content
- **Exception:** Exception details if present

Sources: [backend-src/UZonMailService/log4net.config:5-5](), [backend-src/UZonMailService/log4net.config:14-14](), [backend-src/UZonMailService/log4net.config:19-19](), [backend-src/UZonMailService/log4net.config:40-40]()

## Job Scheduling and Logging Integration

The job scheduling system integrates with the logging infrastructure to provide comprehensive monitoring and debugging capabilities for background tasks.

### Integrated Monitoring Architecture

```mermaid
graph TB
    subgraph "Job Execution Flow"
        JobTrigger["Job Trigger"]
        JobExecution["Job Execution"]
        JobCompletion["Job Completion"]
    end
    
    subgraph "Logging Integration"
        JobLogger["Job-specific Logger"]
        ExecutionLogger["Execution Context Logger"]
        ExceptionLogger["Exception Logger"]
    end
    
    subgraph "Log Outputs"
        ConsoleLog["Console Output"]
        FileLog["Rolling Log File"]
        TraceLog["Debug Trace"]
    end
    
    subgraph "Monitoring Data"
        JobMetrics["Job Execution Metrics"]
        ErrorTracking["Error Tracking"]
        PerformanceData["Performance Data"]
    end
    
    JobTrigger --> JobLogger
    JobExecution --> ExecutionLogger
    JobCompletion --> ExceptionLogger
    
    JobLogger --> ConsoleLog
    ExecutionLogger --> FileLog
    ExceptionLogger --> TraceLog
    
    JobLogger --> JobMetrics
    ExecutionLogger --> ErrorTracking
    ExceptionLogger --> PerformanceData
```

### Background Task Management

The system manages background tasks through a combination of Quartz.NET scheduling and log4net monitoring:

**Task Scheduling Flow:**
1. **Job Registration:** Jobs are registered with the Quartz scheduler
2. **Trigger Configuration:** Time-based or event-based triggers are configured
3. **Execution Monitoring:** Jobs are monitored through logging infrastructure
4. **State Persistence:** Job state is persisted in SQLite database
5. **Error Handling:** Exceptions are logged and job retry policies are applied

**Logging Integration Points:**
- **Job Start:** Logs job initiation with context information
- **Progress Updates:** Logs progress for long-running tasks
- **Error Conditions:** Logs exceptions with full stack traces
- **Completion Status:** Logs job completion with execution metrics

Sources: System architecture analysis, Quartz.NET and log4net integration patterns

## Configuration Management

The job scheduling and logging systems are configured through multiple configuration sources that integrate with the main service configuration.

### Configuration Integration

```mermaid
graph LR
    subgraph "Configuration Sources"
        AppSettings["appsettings.json"]
        Log4netConfig["log4net.config"]
        QuartzConfig["Quartz Configuration"]
    end
    
    subgraph "Service Registration"
        DependencyInjection["DI Container"]
        ServiceConfiguration["Service Configuration"]
        PluginRegistration["Plugin Registration"]
    end
    
    subgraph "Runtime Components"
        SchedulerInstance["IScheduler Instance"]
        LoggerInstance["ILogger Instance"]
        JobFactory["Job Factory"]
    end
    
    AppSettings --> DependencyInjection
    Log4netConfig --> DependencyInjection
    QuartzConfig --> DependencyInjection
    
    DependencyInjection --> ServiceConfiguration
    ServiceConfiguration --> PluginRegistration
    
    PluginRegistration --> SchedulerInstance
    PluginRegistration --> LoggerInstance
    PluginRegistration --> JobFactory
```

The configuration system ensures that both job scheduling and logging are properly initialized and integrated with the plugin architecture, providing a cohesive background task management system.

Sources: [backend-src/UZonMailService/log4net.config:1-49](), Service configuration patterns

---

# Page: Frontend Application

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui-src/.vscode/vue3.code-snippets](ui-src/.vscode/vue3.code-snippets)
- [ui-src/components.d.ts](ui-src/components.d.ts)
- [ui-src/src/api/pro/license.ts](ui-src/src/api/pro/license.ts)
- [ui-src/src/api/user.ts](ui-src/src/api/user.ts)
- [ui-src/src/components/asyncTooltip/AsyncTooltip.vue](ui-src/src/components/asyncTooltip/AsyncTooltip.vue)
- [ui-src/src/config/app.config.ts](ui-src/src/config/app.config.ts)
- [ui-src/src/css/custom.scss](ui-src/src/css/custom.scss)
- [ui-src/src/layouts/components/tags/tagsView.vue](ui-src/src/layouts/components/tags/tagsView.vue)
- [ui-src/src/layouts/components/userInfo/userInfo.vue](ui-src/src/layouts/components/userInfo/userInfo.vue)
- [ui-src/src/layouts/normalLayout/normalLayout.vue](ui-src/src/layouts/normalLayout/normalLayout.vue)
- [ui-src/src/pages/login/loginIndex.vue](ui-src/src/pages/login/loginIndex.vue)
- [ui-src/src/pages/sendingManager/sendingTask/components/SelectEmailBox.vue](ui-src/src/pages/sendingManager/sendingTask/components/SelectEmailBox.vue)
- [ui-src/src/pages/sendingManager/sendingTask/components/SelectEmailData.vue](ui-src/src/pages/sendingManager/sendingTask/components/SelectEmailData.vue)
- [ui-src/src/pages/sendingManager/sendingTask/components/SelectEmailTemplate.vue](ui-src/src/pages/sendingManager/sendingTask/components/SelectEmailTemplate.vue)
- [ui-src/src/pages/sendingManager/sendingTask/components/SelectEmailTemplateDialog.vue](ui-src/src/pages/sendingManager/sendingTask/components/SelectEmailTemplateDialog.vue)
- [ui-src/src/pages/sendingManager/sendingTask/sendingTask.vue](ui-src/src/pages/sendingManager/sendingTask/sendingTask.vue)
- [ui-src/src/pages/systemSetting/license/LicenseManager.vue](ui-src/src/pages/systemSetting/license/LicenseManager.vue)
- [ui-src/src/pages/systemSetting/userManager/useContextMenu.ts](ui-src/src/pages/systemSetting/userManager/useContextMenu.ts)
- [ui-src/src/router/routes.ts](ui-src/src/router/routes.ts)
- [ui-src/src/stores/routes.ts](ui-src/src/stores/routes.ts)
- [ui-src/src/stores/types.ts](ui-src/src/stores/types.ts)
- [ui-src/src/stores/user.ts](ui-src/src/stores/user.ts)

</details>



This document covers the Vue.js-based frontend application that provides both web and desktop interfaces for UZonMail. The frontend serves as the primary user interface for email management, campaign creation, system configuration, and user administration.

For backend API integration details, see [Backend Services](#3). For email processing workflows, see [Email Processing Engine](#5).

## Architecture Overview

The frontend application is built using Vue.js 3 with the Composition API, Quasar framework for UI components, and TypeScript for type safety. The architecture supports both web browser deployment and desktop application integration through WPF with WebView2.

```mermaid
graph TB
    subgraph "Frontend Architecture"
        Vue["Vue.js 3<br/>Composition API"]
        Quasar["Quasar Framework<br/>UI Components"]
        Router["Vue Router<br/>Dynamic Routing"]
        Pinia["Pinia Store<br/>State Management"]
        I18n["Vue I18n<br/>Internationalization"]
    end
    
    subgraph "Application Layers"
        Config["Configuration System<br/>app.config.ts"]
        Auth["Authentication<br/>JWT + Permissions"]
        API["HTTP Client<br/>Axios Integration"]
        Components["UI Components<br/>Reusable Elements"]
    end
    
    subgraph "Core Features"
        EmailMgmt["Email Management<br/>Outbox/Inbox/Templates"]
        SendMgmt["Campaign Management<br/>Sending Tasks"]
        UserMgmt["User Management<br/>Permissions/Roles"]
        SysMgmt["System Settings<br/>Configuration"]
    end
    
    subgraph "Deployment Targets"
        WebBrowser["Web Browser<br/>Responsive UI"]
        Desktop["Desktop App<br/>WPF + WebView2"]
    end
    
    Vue --> Quasar
    Vue --> Router
    Vue --> Pinia
    Vue --> I18n
    
    Config --> Auth
    Auth --> API
    API --> Components
    
    Components --> EmailMgmt
    Components --> SendMgmt
    Components --> UserMgmt
    Components --> SysMgmt
    
    EmailMgmt --> WebBrowser
    EmailMgmt --> Desktop
    SendMgmt --> WebBrowser
    SendMgmt --> Desktop
```

**Sources:** [ui-src/src/config/app.config.ts](), [ui-src/src/router/routes.ts](), [ui-src/src/stores/user.ts](), [ui-src/src/stores/routes.ts]()

## Configuration System

The application uses a tiered configuration system supporting development, production, and default environments. Configuration is managed through compile-time settings and runtime overrides.

| Configuration | Default | Production | Development |
|---------------|---------|------------|-------------|
| Base URL | `http://localhost:9000` | `http://localhost:22345` | `http://localhost:9000` |
| API Path | `/api/v1` | `/api/v1` | `/api/v1` |
| SignalR Hub | `/hubs/uzonMailHub` | `/hubs/uzonMailHub` | `/hubs/uzonMailHub` |
| Log Level | `info` | `info` | `debug` |

The configuration system in `app.config.ts` defines three environments with specific settings for API endpoints, logging levels, and SignalR connections.

**Sources:** [ui-src/src/config/app.config.ts:1-45]()

## Routing and Navigation

The application implements a sophisticated routing system with dynamic route loading based on user permissions and installed plugins. Routes are categorized into constant routes (always available) and dynamic routes (permission-based).

```mermaid
graph TB
    subgraph "Route Categories"
        ConstantRoutes["constantRoutes<br/>Login, Error Pages"]
        DynamicRoutes["dynamicRoutes<br/>Permission-based Features"]
        ExceptionRoutes["exceptionRoutes<br/>404 Handler"]
    end
    
    subgraph "Dynamic Route Structure"
        Dashboard["IndexHome<br/>Dashboard"]
        EmailMgmt["EmailManagement<br/>outboxManager, inboxManager"]
        Templates["TemplateManagement<br/>emailTemplates, variableManager"]
        SendMgmt["SendManage<br/>sendingTask, SendHistory"]
        Statistics["SendingStatistics<br/>AnchorReport, UnsubscribeReport"]
        Crawler["EmailCrawler<br/>TickTokDevice, CrawlerTask"]
        System["System<br/>BasicSetting, ProxyManager, UserManager"]
        Sponsor["Sponsor<br/>SponsorAuthor"]
        Help["Help<br/>StartGuide"]
    end
    
    subgraph "Permission System"
        AccessControl["access: ['professional']<br/>['enterprise']<br/>['admin']"]
        DeniesControl["denies: ['professional']<br/>['noProPlugin']"]
    end
    
    ConstantRoutes --> Router["Vue Router"]
    DynamicRoutes --> FilterByPermission["filterDynamicRoutesByAccess"]
    FilterByPermission --> Router
    ExceptionRoutes --> Router
    
    Dashboard --> Router
    EmailMgmt --> Router
    Templates --> Router
    SendMgmt --> Router
    Statistics --> AccessControl
    Crawler --> AccessControl
    System --> AccessControl
    Sponsor --> DeniesControl
    Help --> Router
```

**Dynamic Route Loading Process:**

1. **Permission Filtering**: The `filterDynamicRoutesByAccess` function in `routes.ts` evaluates each route's `access` and `denies` properties against the user's permissions
2. **Route Registration**: Filtered routes are dynamically added to the Vue Router instance
3. **Menu Generation**: The layout system generates navigation menus based on available routes

**Sources:** [ui-src/src/router/routes.ts:1-461](), [ui-src/src/stores/routes.ts:1-79]()

## State Management

The application uses Pinia for centralized state management with two primary stores: user information and route management. State is persisted using session storage for user sessions.

```mermaid
graph TB
    subgraph "User Store (useUserInfoStore)"
        UserState["State<br/>token, access, userInfo<br/>secretKey, installedPlugins"]
        UserGetters["Getters<br/>userSqlId, userId, userName<br/>isAdmin, hasProPlugin"]
        UserActions["Actions<br/>setToken, setUserInfo<br/>hasPermission, logout"]
    end
    
    subgraph "Routes Store (useRoutesStore)"
        RouteState["State<br/>isAddedDynamicRoutes<br/>loadedRoutes"]
        RouteActions["Actions<br/>addDynamicRoutes<br/>resetDynamicRoutes"]
    end
    
    subgraph "Session Storage"
        SessionData["token, access, userInfo<br/>secretKey, installedPlugins<br/>locale"]
    end
    
    UserState --> SessionData
    UserGetters --> PermissionCheck["Permission Checking<br/>hasPermission, hasPermissionOr<br/>hasDenies"]
    UserActions --> AuthFlow["Authentication Flow<br/>Login/Logout"]
    
    RouteState --> DynamicRouting["Dynamic Route Loading"]
    RouteActions --> RouteFiltering["Route Filtering by Access"]
    
    PermissionCheck --> ComponentVisibility["Component Visibility<br/>Route Access Control"]
    AuthFlow --> LoginRedirect["Login Redirect<br/>Token Management"]
```

**Key State Management Features:**

- **User Authentication**: JWT token storage and validation
- **Permission System**: Role-based access control with `hasPermission` methods
- **Plugin Detection**: Tracks installed plugins (`UZonMailProPlugin`)
- **Encryption Keys**: Manages user-specific encryption keys for SMTP passwords
- **Locale Management**: User language preferences

**Sources:** [ui-src/src/stores/user.ts:1-184](), [ui-src/src/stores/routes.ts:1-79]()

## Authentication System

The authentication system implements JWT-based authentication with role-based access control and encrypted password storage. The login process integrates with the backend API and manages user sessions.

```mermaid
graph TB
    subgraph "Login Flow"
        LoginForm["loginIndex.vue<br/>User Input Form"]
        Validation["Input Validation<br/>userId, password"]
        APICall["userLogin API<br/>SHA256 Password Hash"]
        Response["Login Response<br/>userInfo, token, access<br/>installedPlugins"]
    end
    
    subgraph "Authentication State"
        UserStore["useUserInfoStore<br/>Token Storage"]
        EncryptKeys["User Encrypt Keys<br/>MD5 Password Hash"]
        RouteReset["Route Reset<br/>Dynamic Menu Update"]
    end
    
    subgraph "Session Management"
        TokenStorage["Session Storage<br/>JWT Token"]
        PermissionCheck["Permission Validation<br/>Access Control"]
        AutoLogout["Token Expiration<br/>Automatic Logout"]
    end
    
    LoginForm --> Validation
    Validation --> APICall
    APICall --> Response
    Response --> UserStore
    UserStore --> EncryptKeys
    EncryptKeys --> RouteReset
    
    TokenStorage --> PermissionCheck
    PermissionCheck --> AutoLogout
    AutoLogout --> LoginForm
```

**Authentication Components:**

- **Login Interface**: `loginIndex.vue` provides the login form with username/password inputs
- **Password Encryption**: Passwords are hashed using SHA256 for API calls and MD5 for local encryption keys
- **Session Persistence**: User information is stored in session storage for persistence across page refreshes
- **Permission Integration**: Authentication state directly affects route availability and component visibility

**Sources:** [ui-src/src/pages/login/loginIndex.vue:1-151](), [ui-src/src/api/user.ts:1-210]()

## User Interface Components

The frontend implements a comprehensive component system using Quasar framework with custom wrapper components and reusable UI elements. The layout system provides responsive design for both web and desktop environments.

```mermaid
graph TB
    subgraph "Layout System"
        NormalLayout["normalLayout.vue<br/>Main Application Layout"]
        SinglePageLayout["singlePageLayout<br/>Standalone Pages"]
        MenuTree["menuTree<br/>Navigation Sidebar"]
        TagsView["tagsView<br/>Tab Management"]
        UserInfo["userInfo<br/>User Menu"]
    end
    
    subgraph "Core Components"
        AsyncTooltip["AsyncTooltip<br/>Dynamic Tooltip System"]
        ButtonsGroup["ButtonsGroup<br/>Action Button Sets"]
        QTableWrapper["QTableWrapper<br/>Data Table Component"]
        SearchInput["SearchInput<br/>Search Interface"]
        ContextMenu["ContextMenu<br/>Right-click Menus"]
    end
    
    subgraph "Specialized Components"
        EmailMgmtUI["Email Management<br/>outboxManager, inboxManager"]
        SendingTaskUI["Sending Task<br/>sendingTask Interface"]
        TemplateEditor["Template Editor<br/>WYSIWYG Editor"]
        LicenseManager["License Manager<br/>Feature Activation"]
    end
    
    subgraph "Form Components"
        SelectEmailBox["SelectEmailBox<br/>Email Selection"]
        SelectEmailTemplate["SelectEmailTemplate<br/>Template Selection"]
        SelectEmailData["SelectEmailData<br/>Data Import"]
        ObjectUploader["ObjectUploader<br/>File Upload"]
    end
    
    NormalLayout --> MenuTree
    NormalLayout --> TagsView
    NormalLayout --> UserInfo
    
    AsyncTooltip --> EmailMgmtUI
    ButtonsGroup --> SendingTaskUI
    QTableWrapper --> EmailMgmtUI
    SearchInput --> EmailMgmtUI
    ContextMenu --> EmailMgmtUI
    
    SelectEmailBox --> SendingTaskUI
    SelectEmailTemplate --> SendingTaskUI
    SelectEmailData --> SendingTaskUI
    ObjectUploader --> SendingTaskUI
    
    TemplateEditor --> Templates
    LicenseManager --> System
```

**Component Architecture Features:**

- **Reusable Components**: Standardized UI elements with consistent styling and behavior
- **Responsive Design**: Quasar framework provides mobile-responsive layouts
- **Context Menus**: Right-click functionality for table rows and list items
- **Async Tooltips**: Dynamic tooltip content loading for enhanced user experience
- **File Upload**: Drag-and-drop file upload with preview and validation

**Sources:** [ui-src/src/layouts/normalLayout/normalLayout.vue:1-118](), [ui-src/components.d.ts:1-43](), [ui-src/src/components/asyncTooltip/AsyncTooltip.vue:1-155]()

## Email Management Interface

The email management interface provides comprehensive tools for managing outboxes, inboxes, templates, and sending campaigns. The interface supports bulk operations, data import/export, and real-time status updates.

```mermaid
graph TB
    subgraph "Email Management Pages"
        OutboxManager["outboxManager<br/>SMTP Account Management"]
        InboxManager["inboxManager<br/>Recipient Management"]
        TemplateManager["emailTemplates<br/>Template CRUD"]
        VariableManager["variableManager<br/>Variable System"]
    end
    
    subgraph "Sending Interface"
        SendingTask["sendingTask<br/>Campaign Creation"]
        SendHistory["sendHistory<br/>Campaign History"]
        AttachmentManager["AttachmentManager<br/>File Management"]
        SendDetailTable["SendDetailTable<br/>Detailed Results"]
    end
    
    subgraph "Selection Components"
        SelectEmailBox["SelectEmailBox<br/>Email Picker"]
        SelectEmailData["SelectEmailData<br/>Data Import"]
        SelectEmailTemplate["SelectEmailTemplate<br/>Template Picker"]
        SelectEmailBoxDialog["SelectEmailBoxDialog<br/>Selection Dialog"]
    end
    
    subgraph "Advanced Features"
        ProxyManager["Proxy Management<br/>IP Rotation"]
        Statistics["Statistics Reports<br/>Analytics"]
        EmailCrawler["Email Crawler<br/>Data Collection"]
        LicenseFeatures["License Features<br/>Professional/Enterprise"]
    end
    
    OutboxManager --> SendingTask
    InboxManager --> SendingTask
    TemplateManager --> SendingTask
    VariableManager --> TemplateManager
    
    SelectEmailBox --> SendingTask
    SelectEmailData --> SendingTask
    SelectEmailTemplate --> SendingTask
    SelectEmailBoxDialog --> SelectEmailBox
    
    SendingTask --> SendHistory
    SendHistory --> SendDetailTable
    SendingTask --> AttachmentManager
    
    ProxyManager --> SendingTask
    Statistics --> LicenseFeatures
    EmailCrawler --> LicenseFeatures
```

**Email Interface Features:**

- **Campaign Creation**: `sendingTask.vue` provides a comprehensive form for creating email campaigns with subject, template, data, and recipient selection
- **Data Import**: Excel file import with validation and template download functionality
- **Template System**: WYSIWYG editor with variable substitution and preview capabilities
- **Bulk Operations**: Mass email selection and group management
- **Real-time Updates**: SignalR integration for live campaign status updates

**Sources:** [ui-src/src/pages/sendingManager/sendingTask/sendingTask.vue:1-133](), [ui-src/src/pages/sendingManager/sendingTask/components/SelectEmailBox.vue:1-132](), [ui-src/src/pages/sendingManager/sendingTask/components/SelectEmailData.vue:1-177]()

## Desktop Integration

The frontend supports desktop deployment through WPF application hosting with WebView2 integration. This allows the Vue.js application to run as a native Windows desktop application while maintaining web technologies.

```mermaid
graph TB
    subgraph "Desktop Application Stack"
        WPF["WPF Host Application<br/>Windows Desktop"]
        WebView2["WebView2 Control<br/>Chromium Engine"]
        VueApp["Vue.js Application<br/>Web Frontend"]
    end
    
    subgraph "Integration Features"
        SystemTray["System Tray<br/>Background Operation"]
        FileSystem["File System Access<br/>Local File Operations"]
        WindowManagement["Window Management<br/>Minimize/Restore"]
        Notifications["Desktop Notifications<br/>System Integration"]
    end
    
    subgraph "Shared Configuration"
        AppConfig["app.config.ts<br/>Environment Settings"]
        APIClient["HTTP Client<br/>Backend Communication"]
        LocalStorage["Browser Storage<br/>Session Persistence"]
    end
    
    WPF --> WebView2
    WebView2 --> VueApp
    
    WPF --> SystemTray
    WPF --> FileSystem
    WPF --> WindowManagement
    WPF --> Notifications
    
    VueApp --> AppConfig
    VueApp --> APIClient
    VueApp --> LocalStorage
    
    AppConfig --> APIClient
    APIClient --> Backend["Backend API<br/>HTTP/SignalR"]
```

**Desktop Integration Benefits:**

- **Native Experience**: Full Windows desktop application with taskbar integration
- **System Integration**: File system access, system tray, and desktop notifications
- **Offline Capability**: Local storage and caching for improved performance
- **Single Codebase**: Shared Vue.js application for both web and desktop deployment

**Sources:** [ui-src/src/config/app.config.ts:1-45]()

## Permission and Licensing System

The frontend implements a sophisticated permission system that integrates with the backend licensing system to control feature availability. The system supports multiple license tiers and role-based access control.

```mermaid
graph TB
    subgraph "Permission System"
        UserPermissions["User Permissions<br/>access: string[]"]
        RoutePermissions["Route Access Control<br/>access, denies properties"]
        ComponentPermissions["Component Visibility<br/>v-if permissions"]
        FeatureGates["Feature Gates<br/>License-based Access"]
    end
    
    subgraph "License Management"
        LicenseManager["LicenseManager.vue<br/>License Activation"]
        LicenseTypes["License Types<br/>Community, Professional, Enterprise"]
        PluginDetection["Plugin Detection<br/>installedPlugins array"]
        FeatureUnlocking["Feature Unlocking<br/>Dynamic Access Control"]
    end
    
    subgraph "Access Control Flow"
        LoginCheck["Login Authentication<br/>JWT Token Validation"]
        PermissionLoad["Permission Loading<br/>User Access Array"]
        RouteFilter["Route Filtering<br/>filterDynamicRoutesByAccess"]
        ComponentShow["Component Rendering<br/>Conditional Display"]
    end
    
    UserPermissions --> RoutePermissions
    RoutePermissions --> ComponentPermissions
    ComponentPermissions --> FeatureGates
    
    LicenseManager --> LicenseTypes
    LicenseTypes --> PluginDetection
    PluginDetection --> FeatureUnlocking
    
    LoginCheck --> PermissionLoad
    PermissionLoad --> RouteFilter
    RouteFilter --> ComponentShow
    
    FeatureUnlocking --> RouteFilter
    FeatureGates --> ComponentShow
```

**Permission System Features:**

- **Role-based Access**: Users have assigned roles that determine feature availability
- **License Integration**: Features are unlocked based on installed plugins and license type
- **Dynamic Menu**: Navigation menus adapt based on user permissions
- **Component Guards**: UI components check permissions before rendering
- **Route Protection**: Pages are accessible only to authorized users

**License Tiers:**

| License Type | Features | Route Access |
|--------------|----------|--------------|
| Community | Basic email sending | Core features only |
| Professional | Advanced templates, variables | `['professional']` routes |
| Enterprise | Statistics, crawling, user management | `['enterprise']` routes |

**Sources:** [ui-src/src/pages/systemSetting/license/LicenseManager.vue:1-176](), [ui-src/src/stores/user.ts:126-155](), [ui-src/src/api/pro/license.ts:1-86]()

---

# Page: Application Structure and Configuration

# Application Structure and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui-src/.eslintrc-auto-import.json](ui-src/.eslintrc-auto-import.json)
- [ui-src/.gitignore](ui-src/.gitignore)
- [ui-src/.vscode/extensions.json](ui-src/.vscode/extensions.json)
- [ui-src/.vscode/settings.json](ui-src/.vscode/settings.json)
- [ui-src/eslint.config.js](ui-src/eslint.config.js)
- [ui-src/package.json](ui-src/package.json)
- [ui-src/public/app.config.json](ui-src/public/app.config.json)
- [ui-src/quasar.config.ts](ui-src/quasar.config.ts)
- [ui-src/src/boot/axios.ts](ui-src/src/boot/axios.ts)
- [ui-src/src/boot/config.ts](ui-src/src/boot/config.ts)
- [ui-src/src/boot/i18n.ts](ui-src/src/boot/i18n.ts)
- [ui-src/src/boot/logger.ts](ui-src/src/boot/logger.ts)
- [ui-src/src/boot/quasar-lang-pack.ts](ui-src/src/boot/quasar-lang-pack.ts)
- [ui-src/src/config/index.ts](ui-src/src/config/index.ts)
- [ui-src/src/layouts/components/i18nSetting/I18nSetting.vue](ui-src/src/layouts/components/i18nSetting/I18nSetting.vue)
- [ui-src/tsconfig.json](ui-src/tsconfig.json)
- [ui-src/yarn.lock](ui-src/yarn.lock)

</details>



This page documents the frontend application structure, configuration management, and build setup for UZonMail's Vue.js web interface. It covers the project organization, configuration loading system, development environment setup, and key dependencies that form the foundation of the user interface.

For information about the specific UI components and user interactions, see [User Interface Components](#4.2). For details about the WPF desktop client integration, see [Frontend Application](#4) overview.

## Application Structure Overview

UZonMail's frontend is built as a Vue.js 3 application using the Quasar framework. The application follows a modular architecture with clear separation of concerns across configuration, routing, state management, and UI components.

### Project Directory Structure

```mermaid
graph TB
    subgraph "Frontend Application Structure"
        Root["`ui-src/`"]
        Root --> SrcDir["`src/`"]
        Root --> PublicDir["`public/`"]
        Root --> ConfigFiles["`Configuration Files`"]
        
        SrcDir --> BootDir["`boot/`<br/>Application Bootstrap"]
        SrcDir --> ConfigDir["`config/`<br/>Configuration Management"]
        SrcDir --> I18nDir["`i18n/`<br/>Internationalization"]
        SrcDir --> ComponentsDir["`components/`<br/>Reusable Components"]
        SrcDir --> PagesDir["`pages/`<br/>Route Pages"]
        SrcDir --> LayoutsDir["`layouts/`<br/>Layout Components"]
        SrcDir --> StoresDir["`stores/`<br/>Pinia State Management"]
        
        ConfigFiles --> QuasarConfig["`quasar.config.ts`<br/>Build Configuration"]
        ConfigFiles --> PackageJson["`package.json`<br/>Dependencies"]
        ConfigFiles --> TsConfig["`tsconfig.json`<br/>TypeScript Config"]
        
        PublicDir --> AppConfig["`app.config.json`<br/>Runtime Configuration"]
    end
```

Sources: [ui-src/tsconfig.json:20-45](), [ui-src/quasar.config.ts:39](), [ui-src/package.json:1-80]()

### Boot System Architecture

The application uses Quasar's boot system to initialize core functionality before the Vue app starts. Each boot file handles a specific aspect of application initialization.

```mermaid
graph LR
    subgraph "Boot Process Flow"
        QuasarBoot["`Quasar Boot System`"]
        QuasarBoot --> ConfigBoot["`config.ts`<br/>Configuration Loading"]
        QuasarBoot --> I18nBoot["`i18n.ts`<br/>Internationalization"]
        QuasarBoot --> LoggerBoot["`logger.ts`<br/>Logging Setup"]
        QuasarBoot --> AxiosBoot["`axios.ts`<br/>HTTP Client"]
        QuasarBoot --> QuasarLang["`quasar-lang-pack.ts`<br/>Quasar Language"]
        
        ConfigBoot --> useConfig["`useConfig()`"]
        ConfigBoot --> changeConfig["`changeConfig()`"]
        
        I18nBoot --> createI18n["`createI18n()`"]
        I18nBoot --> getDefaultLocale["`getDefaultLocale()`"]
        
        LoggerBoot --> setLogLevel["`log.setLevel()`"]
        LoggerBoot --> windowSetLogLevel["`window.setLogLevel()`"]
    end
```

Sources: [ui-src/quasar.config.ts:39](), [ui-src/src/boot/config.ts:1-30](), [ui-src/src/boot/i18n.ts:1-51](), [ui-src/src/boot/logger.ts:1-29]()

## Configuration Management System

The application implements a sophisticated configuration management system that supports both development and production environments with runtime configuration loading.

### Configuration Loading Flow

```mermaid
graph TD
    subgraph "Configuration Loading Process"
        AppStart["`Application Start`"]
        AppStart --> ConfigBoot["`src/boot/config.ts`"]
        ConfigBoot --> FetchConfig["`fetch('/app.config.json')`"]
        FetchConfig --> ConfigSuccess{"`Config Loaded?`"}
        ConfigSuccess -->|Yes| MergeConfig["`changeConfig(configResult)`"]
        ConfigSuccess -->|No| DefaultConfig["`Use Default Config`"]
        
        MergeConfig --> UpdateConfig["`_.merge(config, newConfig)`"]
        DefaultConfig --> UpdateConfig
        
        UpdateConfig --> QuasarConfig["`quasar.config.ts`"]
        QuasarConfig --> BuildEnv["`process.env.BASE_URL`"]
        QuasarConfig --> LogLevel["`process.env.LOG_LEVEL`"]
        
        subgraph "Configuration Sources"
            AppConfigs["`src/config/app.config`"]
            AppConfigs --> DefaultConf["`appConfigs.default`"]
            AppConfigs --> DevConf["`appConfigs.dev`"]
            AppConfigs --> ProdConf["`appConfigs.prod`"]
        end
        
        subgraph "Runtime Config"
            PublicConfig["`public/app.config.json`"]
            PublicConfig --> BaseUrl["`baseUrl`"]
            PublicConfig --> ApiPath["`api`"]
            PublicConfig --> SignalRHub["`signalRHub`"]
            PublicConfig --> LoggerLevel["`logger.level`"]
        end
    end
```

Sources: [ui-src/src/boot/config.ts:8-30](), [ui-src/src/config/index.ts:19-31](), [ui-src/public/app.config.json:1-8](), [ui-src/quasar.config.ts:64-66]()

### Configuration Interface Structure

The configuration system is strongly typed using TypeScript interfaces to ensure type safety across the application.

| Configuration Key | Type | Purpose | Default Source |
|------------------|------|---------|----------------|
| `baseUrl` | string | API base URL | Runtime config |
| `api` | string | API path prefix | Runtime config |
| `signalRHub` | string | SignalR hub path | Runtime config |
| `logger.level` | string | Logging level | Runtime config |

Sources: [ui-src/src/config/index.ts:3](), [ui-src/public/app.config.json:1-8]()

## Build Process and Development Setup

The application uses Vite as the build tool through Quasar's app-vite package, with extensive plugin integration for modern development workflows.

### Build Configuration Architecture

```mermaid
graph TB
    subgraph "Build System Components"
        QuasarConfig["`quasar.config.ts`"]
        QuasarConfig --> ViteConfig["`Vite Configuration`"]
        QuasarConfig --> BuildEnv["`Build Environment`"]
        QuasarConfig --> DevServer["`Development Server`"]
        
        ViteConfig --> VitePlugins["`Vite Plugins`"]
        VitePlugins --> I18nPlugin["`@intlify/unplugin-vue-i18n`"]
        VitePlugins --> AutoImport["`unplugin-auto-import`"]
        VitePlugins --> VueComponents["`unplugin-vue-components`"]
        VitePlugins --> TypeChecker["`vite-plugin-checker`"]
        
        BuildEnv --> TypeScript["`TypeScript Config`"]
        BuildEnv --> ESLint["`ESLint Config`"]
        BuildEnv --> VueRouter["`Vue Router Mode`"]
        
        DevServer --> HotReload["`Hot Reload`"]
        DevServer --> DevProxy["`Development Proxy`"]
    end
```

Sources: [ui-src/quasar.config.ts:100-144](), [ui-src/quasar.config.ts:58-95](), [ui-src/quasar.config.ts:147-151]()

### Development Scripts and Commands

| Command | Purpose | Configuration |
|---------|---------|---------------|
| `yarn dev` | Development server | `quasar dev` |
| `yarn build` | Production build | `quasar build` |
| `yarn lint` | ESLint checking | `eslint --ext .js,.ts,.vue ./` |
| `yarn test:unit` | Unit testing | `vitest` |

Sources: [ui-src/package.json:9-16]()

## Key Dependencies and Frameworks

The application leverages a comprehensive set of modern frontend technologies and libraries to provide a rich user experience.

### Core Framework Dependencies

```mermaid
graph LR
    subgraph "Frontend Technology Stack"
        Vue["`Vue 3.5.13`<br/>Reactive Framework"]
        Quasar["`Quasar 2.18.1`<br/>UI Component Library"]
        Pinia["`Pinia 3.0.1`<br/>State Management"]
        VueRouter["`Vue Router 4.5.0`<br/>Client-side Routing"]
        
        Vue --> Quasar
        Vue --> Pinia
        Vue --> VueRouter
        
        subgraph "Additional UI Libraries"
            ElementPlus["`Element Plus 2.9.5`<br/>Component Library"]
            PrimeVue["`PrimeVue 4.3.1`<br/>UI Components"]
            ECharts["`ECharts 5.6.0`<br/>Data Visualization"]
        end
        
        subgraph "Utility Libraries"
            VueUse["`@vueuse/core 12.8.2`<br/>Composition Utilities"]
            Lodash["`Lodash 4.17.21`<br/>Utility Functions"]
            Axios["`Axios 1.8.1`<br/>HTTP Client"]
            Dayjs["`Day.js 1.11.13`<br/>Date Manipulation"]
        end
        
        subgraph "Microsoft Integration"
            SignalR["`@microsoft/signalr 8.0.7`<br/>Real-time Communication"]
        end
    end
```

Sources: [ui-src/package.json:17-42]()

### Development and Build Dependencies

The application uses a modern TypeScript-based development environment with comprehensive tooling for code quality and testing.

| Category | Dependencies | Purpose |
|----------|-------------|---------|
| **TypeScript** | `typescript@5.8.2`, `vue-tsc@2.2.8` | Type checking and compilation |
| **Code Quality** | `eslint@9.21.0`, `prettier@3.5.3` | Code linting and formatting |
| **Testing** | `vitest@3.0.8`, `@vue/test-utils@2.4.6` | Unit testing framework |
| **Build Tools** | `@quasar/app-vite@2.1.4`, `vite@6.1.0` | Build system and bundling |
| **Auto-import** | `unplugin-auto-import@19.1.1`, `unplugin-vue-components@28.4.1` | Automatic import resolution |

Sources: [ui-src/package.json:43-73]()

### Internationalization Configuration

The application supports multiple languages through Vue I18n with automatic loading of Quasar language packs.

```mermaid
graph TB
    subgraph "Internationalization System"
        I18nBoot["`src/boot/i18n.ts`"]
        I18nBoot --> CreateI18n["`createI18n()`"]
        I18nBoot --> GetDefaultLocale["`getDefaultLocale()`"]
        
        CreateI18n --> I18nConfig["`I18n Configuration`"]
        I18nConfig --> Locale["`locale: 'zh-CN'`"]
        I18nConfig --> FallbackLocale["`fallbackLocale: 'zh-CN'`"]
        I18nConfig --> Messages["`messages`"]
        
        QuasarLangBoot["`src/boot/quasar-lang-pack.ts`"]
        QuasarLangBoot --> LangList["`import.meta.glob()`"]
        QuasarLangBoot --> LangSet["`Lang.set()`"]
        
        GetDefaultLocale --> SessionStorage["`useSessionStorage('locale')`"]
        SessionStorage --> LocaleSwitch["`I18nSetting.vue`"]
        LocaleSwitch --> OnSwitchLocale["`onSwitchLocale()`"]
    end
```

Sources: [ui-src/src/boot/i18n.ts:39-46](), [ui-src/src/boot/quasar-lang-pack.ts:12-27](), [ui-src/src/layouts/components/i18nSetting/I18nSetting.vue:36-46]()

## TypeScript Configuration

The application uses a comprehensive TypeScript configuration that supports modern ES features and provides strong typing for Vue components.

### Path Mapping and Module Resolution

The TypeScript configuration includes extensive path mapping to simplify imports and maintain clean code organization.

| Path Alias | Target Directory | Purpose |
|------------|------------------|---------|
| `src/*` | `./src/*` | Source code root |
| `components/*` | `./src/components/*` | Reusable components |
| `pages/*` | `./src/pages/*` | Route pages |
| `stores/*` | `./src/stores/*` | Pinia stores |
| `boot/*` | `./src/boot/*` | Boot files |
| `#q-app/*` | `./node_modules/@quasar/app-vite/types/*` | Quasar types |

Sources: [ui-src/tsconfig.json:20-45]()

This configuration ensures type safety across the entire application while maintaining developer productivity through simplified import paths and comprehensive IDE support.

---

# Page: User Interface Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui-src/.vscode/vue3.code-snippets](ui-src/.vscode/vue3.code-snippets)
- [ui-src/components.d.ts](ui-src/components.d.ts)
- [ui-src/src/components/popupDialog/HtmlDialog.vue](ui-src/src/components/popupDialog/HtmlDialog.vue)
- [ui-src/src/components/popupDialog/PopupDialog.ts](ui-src/src/components/popupDialog/PopupDialog.ts)
- [ui-src/src/components/quasarWrapper/buttons/CancelBtn.vue](ui-src/src/components/quasarWrapper/buttons/CancelBtn.vue)
- [ui-src/src/css/custom.scss](ui-src/src/css/custom.scss)
- [ui-src/src/css/quasar.variables.scss](ui-src/src/css/quasar.variables.scss)
- [ui-src/src/layouts/components/tags/tagsView.vue](ui-src/src/layouts/components/tags/tagsView.vue)
- [ui-src/src/pages/dashboard/DashboardIndex.vue](ui-src/src/pages/dashboard/DashboardIndex.vue)
- [ui-src/src/pages/sendingManager/sendHistory/SendDetailTable.vue](ui-src/src/pages/sendingManager/sendHistory/SendDetailTable.vue)
- [ui-src/src/pages/sendingManager/sendHistory/sendDetailContext.ts](ui-src/src/pages/sendingManager/sendHistory/sendDetailContext.ts)
- [ui-src/src/pages/sendingManager/sendHistory/sendingHistoryContext.ts](ui-src/src/pages/sendingManager/sendHistory/sendingHistoryContext.ts)
- [ui-src/src/pages/sendingManager/sendingProgress/SendingProgress.vue](ui-src/src/pages/sendingManager/sendingProgress/SendingProgress.vue)
- [ui-src/src/pages/sendingManager/sendingTask/bottomFunctions.ts](ui-src/src/pages/sendingManager/sendingTask/bottomFunctions.ts)
- [ui-src/src/pages/sendingManager/sendingTask/components/SelectEmailBox.vue](ui-src/src/pages/sendingManager/sendingTask/components/SelectEmailBox.vue)
- [ui-src/src/pages/sendingManager/sendingTask/components/SelectEmailData.vue](ui-src/src/pages/sendingManager/sendingTask/components/SelectEmailData.vue)
- [ui-src/src/pages/sendingManager/sendingTask/components/SelectEmailTemplate.vue](ui-src/src/pages/sendingManager/sendingTask/components/SelectEmailTemplate.vue)
- [ui-src/src/pages/sendingManager/sendingTask/components/SelectEmailTemplateDialog.vue](ui-src/src/pages/sendingManager/sendingTask/components/SelectEmailTemplateDialog.vue)
- [ui-src/src/pages/sendingManager/sendingTask/components/SelectScheduleDate.vue](ui-src/src/pages/sendingManager/sendingTask/components/SelectScheduleDate.vue)
- [ui-src/src/pages/sendingManager/sendingTask/sendingTask.vue](ui-src/src/pages/sendingManager/sendingTask/sendingTask.vue)
- [ui-src/src/utils/dialog.ts](ui-src/src/utils/dialog.ts)

</details>



This document covers the Vue.js user interface components that make up the UZonMail frontend application. It focuses on the component architecture, global component registration, dialog systems, and specialized UI components for email management functionality.

For information about the overall frontend application structure and routing, see [Application Structure and Configuration](#4.1). For details about specific email management workflows, see [Email Management Interface](#4.3).

## Component Architecture Overview

The UZonMail frontend is built using Vue.js 3 with the Quasar framework, providing a comprehensive component-based architecture. The system uses a combination of global components, specialized business logic components, and Quasar wrapper components to create a consistent user interface.

```mermaid
graph TB
    subgraph "Frontend Framework"
        Vue3["Vue.js 3<br/>Reactive Framework"]
        Quasar["Quasar Framework<br/>UI Component Library"]
        Components["Global Components<br/>Auto-registered"]
    end
    
    subgraph "Component Categories"
        Buttons["Button Components<br/>CancelBtn, OkBtn, CommonBtn"]
        Dialogs["Dialog Components<br/>PopupDialog, HtmlDialog"]
        Inputs["Input Components<br/>SearchInput, PasswordInput"]
        Specialized["Email Components<br/>SelectEmailBox, SelectEmailTemplate"]
        Wrappers["Quasar Wrappers<br/>QTableWrapper, UTabs"]
        Feedback["Feedback Components<br/>StatusChip, LinearProgress"]
    end
    
    subgraph "Business Logic"
        SendingTask["SendingTask<br/>Email Composition"]
        Dashboard["Dashboard<br/>Statistics Display"]
        EmailManagement["Email Management<br/>CRUD Operations"]
    end
    
    Vue3 --> Quasar
    Quasar --> Components
    Components --> Buttons
    Components --> Dialogs
    Components --> Inputs
    Components --> Specialized
    Components --> Wrappers
    Components --> Feedback
    
    Buttons --> SendingTask
    Dialogs --> SendingTask
    Specialized --> SendingTask
    Feedback --> Dashboard
    Wrappers --> EmailManagement
```

Sources: [ui-src/components.d.ts:1-43](), [ui-src/src/pages/sendingManager/sendingTask/sendingTask.vue:1-133](), [ui-src/src/pages/dashboard/DashboardIndex.vue:1-252]()

## Global Component Registration

The system uses automatic component registration through `unplugin-vue-components`, making components available globally without explicit imports. The component definitions are automatically generated and stored in the components declaration file.

| Component Category | Examples | Purpose |
|-------------------|----------|---------|
| Buttons | `CancelBtn`, `OkBtn`, `CommonBtn`, `CreateBtn`, `DeleteBtn` | Standardized button components with consistent styling |
| Dialogs | `HtmlDialog`, `LowCodeForm`, `PopupDialogExample` | Modal dialogs for user interactions |
| Inputs | `SearchInput`, `PasswordInput` | Form input components |
| Specialized | `SelectEmailBox`, `SelectEmailTemplate`, `SelectEmailData` | Email-specific selection components |
| Utilities | `AsyncTooltip`, `StatusChip`, `LinearProgress` | UI helper components |
| Wrappers | `QTableWrapper`, `UTabs` | Quasar component wrappers |

```mermaid
graph LR
    AutoRegistration["unplugin-vue-components<br/>Auto Registration"]
    ComponentsFile["components.d.ts<br/>Type Definitions"]
    GlobalComponents["Global Components<br/>Available Everywhere"]
    
    AutoRegistration --> ComponentsFile
    ComponentsFile --> GlobalComponents
    
    subgraph "Component Categories"
        ButtonComponents["Button Components<br/>CancelBtn, OkBtn, etc."]
        DialogComponents["Dialog Components<br/>HtmlDialog, LowCodeForm"]
        InputComponents["Input Components<br/>SearchInput, PasswordInput"]
        SpecializedComponents["Email Components<br/>SelectEmailBox, etc."]
    end
    
    GlobalComponents --> ButtonComponents
    GlobalComponents --> DialogComponents
    GlobalComponents --> InputComponents
    GlobalComponents --> SpecializedComponents
```

Sources: [ui-src/components.d.ts:1-43]()

## Dialog and Notification System

The application provides a comprehensive dialog and notification system built on top of Quasar's dialog and notification components. This system handles user feedback, confirmations, and complex dialog interactions.

### Notification Types

The notification system supports multiple notification types with consistent styling:

```mermaid
graph TD
    DialogUtils["src/utils/dialog.ts<br/>Dialog Utilities"]
    
    subgraph "Notification Functions"
        NotifyError["notifyError()<br/>Error Messages"]
        NotifySuccess["notifySuccess()<br/>Success Messages"] 
        NotifyWarning["notifyWarning()<br/>Warning Messages"]
        NotifyAny["notifyAny()<br/>Smart Type Detection"]
    end
    
    subgraph "Dialog Functions"
        ConfirmOperation["confirmOperation()<br/>Confirmation Dialogs"]
        ShowHtmlDialog["showHtmlDialog()<br/>HTML Content Display"]
        ShowComponentDialog["showComponentDialog()<br/>Component Dialogs"]
    end
    
    subgraph "Progress Functions"
        UseProgressNotify["useIndeterminateProgressNotify()<br/>Progress Notifications"]
        NotifyUntil["notifyUntil()<br/>Process Tracking"]
    end
    
    DialogUtils --> NotifyError
    DialogUtils --> NotifySuccess
    DialogUtils --> NotifyWarning
    DialogUtils --> NotifyAny
    DialogUtils --> ConfirmOperation
    DialogUtils --> ShowHtmlDialog
    DialogUtils --> ShowComponentDialog
    DialogUtils --> UseProgressNotify
    DialogUtils --> NotifyUntil
```

### Dialog Components

The system includes specialized dialog components for different use cases:

- **`LowCodeForm`** - Dynamic form generation for popup dialogs
- **`HtmlDialog`** - Display HTML content in modal dialogs
- **`PopupDialog`** - Generic dialog wrapper with customizable fields

Sources: [ui-src/src/utils/dialog.ts:1-230](), [ui-src/src/components/popupDialog/PopupDialog.ts:1-66](), [ui-src/src/components/popupDialog/HtmlDialog.vue:1-40]()

## Button Components

The system provides a set of standardized button components that wrap Quasar's `q-btn` component with consistent styling and behavior patterns.

### Button Component Hierarchy

```mermaid
graph TB
    QBtn["q-btn<br/>Quasar Base Button"]
    
    subgraph "Button Wrappers"
        CommonBtn["CommonBtn<br/>Generic Button"]
        OkBtn["OkBtn<br/>Confirmation Button"]
        CancelBtn["CancelBtn<br/>Cancel Actions"]
        CreateBtn["CreateBtn<br/>Create Actions"]
        DeleteBtn["DeleteBtn<br/>Delete Actions"]
        ExportBtn["ExportBtn<br/>Export Actions"]
        ImportBtn["ImportBtn<br/>Import Actions"]
    end
    
    subgraph "Common Features"
        AsyncTooltip["AsyncTooltip<br/>Tooltip Support"]
        IconSupport["Icon Support<br/>Material Icons"]
        LoadingState["Loading State<br/>Progress Indicators"]
        ColorTheming["Color Theming<br/>Consistent Styling"]
    end
    
    QBtn --> CommonBtn
    QBtn --> OkBtn
    QBtn --> CancelBtn
    QBtn --> CreateBtn
    QBtn --> DeleteBtn
    QBtn --> ExportBtn
    QBtn --> ImportBtn
    
    CommonBtn --> AsyncTooltip
    CommonBtn --> IconSupport
    CommonBtn --> LoadingState
    CommonBtn --> ColorTheming
```

### Button Properties

Each button component includes standard properties for consistent behavior:

| Property | Type | Default | Purpose |
|----------|------|---------|---------|
| `color` | String | Component-specific | Button color theme |
| `icon` | String | Component-specific | Material icon name |
| `label` | String | Component-specific | Button text label |
| `tooltip` | String | Component-specific | Tooltip text |
| `size` | String | 'md' | Button size |
| `dense` | Boolean | true | Compact styling |
| `loading` | Boolean | false | Loading state |

Sources: [ui-src/src/components/quasarWrapper/buttons/CancelBtn.vue:1-44]()

## Specialized Email Management Components

The system includes specialized components for email management workflows, providing complex functionality for email composition, template selection, and data management.

### Email Selection Components

```mermaid
graph TB
    subgraph "Email Selection Components"
        SelectEmailBox["SelectEmailBox<br/>Email Account Selection"]
        SelectEmailTemplate["SelectEmailTemplate<br/>Template Selection"]
        SelectEmailData["SelectEmailData<br/>Excel Data Import"]
    end
    
    subgraph "Dialog Components"
        SelectEmailBoxDialog["SelectEmailBoxDialog<br/>Email Account Picker"]
        SelectEmailTemplateDialog["SelectEmailTemplateDialog<br/>Template Gallery"]
        SelectScheduleDate["SelectScheduleDate<br/>Date/Time Picker"]
    end
    
    subgraph "Supporting Components"
        ObjectUploader["ObjectUploader<br/>File Upload"]
        AsyncTooltip["AsyncTooltip<br/>Dynamic Tooltips"]
        ContextMenu["ContextMenu<br/>Right-click Actions"]
    end
    
    SelectEmailBox --> SelectEmailBoxDialog
    SelectEmailTemplate --> SelectEmailTemplateDialog
    SelectEmailData --> ObjectUploader
    
    SelectEmailBox --> AsyncTooltip
    SelectEmailTemplate --> ContextMenu
```

### Email Composition Workflow

The main email composition component (`SendingTask`) orchestrates multiple specialized components:

```mermaid
graph TD
    SendingTask["sendingTask.vue<br/>Email Composition"]
    
    subgraph "Input Components"
        SubjectInput["q-input<br/>Email Subject"]
        BodyEditor["q-editor<br/>Email Body"]
        SelectTemplate["SelectEmailTemplate<br/>Template Selection"]
        SelectData["SelectEmailData<br/>Data Import"]
    end
    
    subgraph "Recipient Selection"
        SelectOutbox["SelectEmailBox<br/>Sender Selection"]
        SelectInbox["SelectEmailBox<br/>Recipient Selection"]
        SelectCC["SelectEmailBox<br/>CC Selection"]
    end
    
    subgraph "Additional Features"
        AttachmentUpload["ObjectUploader<br/>Attachments"]
        ProxyConfig["Proxy Configuration<br/>IP Management"]
        SendingOptions["Sending Options<br/>Batch/Schedule"]
    end
    
    subgraph "Action Buttons"
        PreviewBtn["Preview Button<br/>Email Preview"]
        ScheduleBtn["Schedule Button<br/>Delayed Send"]
        SendBtn["Send Button<br/>Immediate Send"]
    end
    
    SendingTask --> SubjectInput
    SendingTask --> BodyEditor
    SendingTask --> SelectTemplate
    SendingTask --> SelectData
    SendingTask --> SelectOutbox
    SendingTask --> SelectInbox
    SendingTask --> SelectCC
    SendingTask --> AttachmentUpload
    SendingTask --> ProxyConfig
    SendingTask --> SendingOptions
    SendingTask --> PreviewBtn
    SendingTask --> ScheduleBtn
    SendingTask --> SendBtn
```

Sources: [ui-src/src/pages/sendingManager/sendingTask/sendingTask.vue:1-133](), [ui-src/src/pages/sendingManager/sendingTask/components/SelectEmailBox.vue:1-132](), [ui-src/src/pages/sendingManager/sendingTask/components/SelectEmailTemplate.vue:1-57]()

## Data Input and Selection Components

The system provides specialized components for data input and selection, particularly for Excel data import and email template selection.

### Data Selection Components

| Component | Purpose | File Upload | Validation |
|-----------|---------|-------------|------------|
| `SelectEmailData` | Excel data import | ✓ | Inbox validation |
| `SelectEmailTemplate` | Template selection | ✗ | Template existence |
| `SelectEmailBox` | Email account selection | ✗ | Account validation |
| `ObjectUploader` | File attachments | ✓ | File type validation |

### Excel Data Processing

The `SelectEmailData` component handles Excel file import with validation:

```mermaid
graph LR
    ExcelUpload["Excel File Upload<br/>readExcelCore()"]
    DataValidation["Data Validation<br/>Inbox Check"]
    DataStorage["Data Storage<br/>Component State"]
    TemplateDownload["Template Download<br/>Excel Template"]
    
    ExcelUpload --> DataValidation
    DataValidation --> DataStorage
    DataStorage --> TemplateDownload
    
    subgraph "Validation Rules"
        InboxRequired["Inbox Field Required<br/>@ Symbol Check"]
        EmailFormat["Email Format<br/>Basic Validation"]
        DataIntegrity["Data Integrity<br/>Non-empty Check"]
    end
    
    DataValidation --> InboxRequired
    DataValidation --> EmailFormat
    DataValidation --> DataIntegrity
```

Sources: [ui-src/src/pages/sendingManager/sendingTask/components/SelectEmailData.vue:1-177](), [ui-src/src/pages/sendingManager/sendingTask/components/SelectEmailTemplate.vue:1-57]()

## Progress and Feedback Components

The system includes comprehensive progress tracking and user feedback components for long-running operations like email sending.

### Progress Components

```mermaid
graph TB
    subgraph "Progress Components"
        LinearProgress["LinearProgress<br/>Progress Bar"]
        StatusChip["StatusChip<br/>Status Display"]
        SendingProgress["SendingProgress<br/>Email Sending Progress"]
    end
    
    subgraph "Feedback Systems"
        NotificationSystem["Notification System<br/>Toast Messages"]
        ProgressTracking["Progress Tracking<br/>Real-time Updates"]
        StatusIndicators["Status Indicators<br/>Visual Feedback"]
    end
    
    subgraph "SignalR Integration"
        ProgressUpdates["Progress Updates<br/>Real-time Data"]
        StatusChanges["Status Changes<br/>Live Updates"]
    end
    
    LinearProgress --> ProgressTracking
    StatusChip --> StatusIndicators
    SendingProgress --> ProgressUpdates
    SendingProgress --> StatusChanges
    
    NotificationSystem --> ProgressTracking
    ProgressTracking --> ProgressUpdates
    StatusIndicators --> StatusChanges
```

### Sending Progress Dialog

The `SendingProgress` component provides real-time feedback during email sending operations:

- **Progress tracking** - Visual progress bar with percentage completion
- **Status controls** - Pause, resume, and cancel operations
- **Background mode** - Option to continue sending in background
- **Real-time updates** - SignalR integration for live progress updates

Sources: [ui-src/src/pages/sendingManager/sendingProgress/SendingProgress.vue:1-192](), [ui-src/src/components/Progress/LinearProgress.vue:1-50]()

## Context Menu System

The application includes a flexible context menu system that provides right-click functionality throughout the interface.

### Context Menu Components

```mermaid
graph TB
    ContextMenu["ContextMenu<br/>Right-click Menu"]
    
    subgraph "Context Menu Items"
        SendingHistoryContext["sendingHistoryContext<br/>History Actions"]
        SendDetailContext["sendDetailContext<br/>Detail Actions"]
        TagsContext["tagsView Context<br/>Tab Management"]
    end
    
    subgraph "Menu Actions"
        ViewDetails["View Details<br/>Navigation"]
        PauseSending["Pause Sending<br/>Control"]
        RestartSending["Restart Sending<br/>Control"]
        CancelSending["Cancel Sending<br/>Control"]
        ResendFailed["Resend Failed<br/>Retry"]
        CopyTemplate["Copy Template<br/>Duplication"]
    end
    
    ContextMenu --> SendingHistoryContext
    ContextMenu --> SendDetailContext
    ContextMenu --> TagsContext
    
    SendingHistoryContext --> ViewDetails
    SendingHistoryContext --> PauseSending
    SendingHistoryContext --> RestartSending
    SendingHistoryContext --> CancelSending
    SendingHistoryContext --> ResendFailed
    SendingHistoryContext --> CopyTemplate
```

The context menu system uses conditional visibility (`vif` functions) to show relevant actions based on the current state of the selected item.

Sources: [ui-src/src/pages/sendingManager/sendHistory/sendingHistoryContext.ts:1-151](), [ui-src/src/pages/sendingManager/sendHistory/sendDetailContext.ts:1-62](), [ui-src/src/layouts/components/tags/tagsView.vue:1-106]()

## Visual Styling and Theming

The system uses consistent visual styling through SCSS variables and custom CSS classes to maintain a cohesive user experience.

### Color Scheme

| Color | Usage | Hex Value |
|-------|--------|-----------|
| Primary | Main actions, active states | #7367f0 |
| Secondary | Secondary actions, highlights | #42b883 |
| Accent | Accent elements | #3f3d56 |
| Positive | Success states | #42b883 |
| Negative | Error states, destructive actions | #ff7a7a |
| Warning | Warning states | #f5d000 |

### Custom CSS Classes

The system includes custom CSS classes for enhanced user experience:

- **`.card-like`** - Consistent card styling
- **`.hoverable-container`** - Hover effects with overlay
- **`.table-row__keep-hover`** - Persistent hover state for table rows
- **`.q-tooltip--style`** - Enhanced tooltips with arrows

Sources: [ui-src/src/css/quasar.variables.scss:1-36](), [ui-src/src/css/custom.scss:1-100]()

---

# Page: Email Management Interface

# Email Management Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui-src/src/api/smtpInfo.ts](ui-src/src/api/smtpInfo.ts)
- [ui-src/src/components/collapseLeft/CollapseLeft.vue](ui-src/src/components/collapseLeft/CollapseLeft.vue)
- [ui-src/src/components/collapseLeft/useCollapseLeft.ts](ui-src/src/components/collapseLeft/useCollapseLeft.ts)
- [ui-src/src/components/contextMenu/types.ts](ui-src/src/components/contextMenu/types.ts)
- [ui-src/src/components/quasarWrapper/buttons/ExportBtn.vue](ui-src/src/components/quasarWrapper/buttons/ExportBtn.vue)
- [ui-src/src/compositions/useProgress.ts](ui-src/src/compositions/useProgress.ts)
- [ui-src/src/i18n/index.ts](ui-src/src/i18n/index.ts)
- [ui-src/src/layouts/components/tags/routeHistories.ts](ui-src/src/layouts/components/tags/routeHistories.ts)
- [ui-src/src/pages/emailManager/inbox/inboxManager.vue](ui-src/src/pages/emailManager/inbox/inboxManager.vue)
- [ui-src/src/pages/emailManager/inbox/useInboxImporter.ts](ui-src/src/pages/emailManager/inbox/useInboxImporter.ts)
- [ui-src/src/pages/emailManager/outbox/useOutboxImporter.ts](ui-src/src/pages/emailManager/outbox/useOutboxImporter.ts)
- [ui-src/src/pages/sendingManager/fileManager/AttachmentManager.vue](ui-src/src/pages/sendingManager/fileManager/AttachmentManager.vue)
- [ui-src/src/utils/stringHelper.ts](ui-src/src/utils/stringHelper.ts)
- [ui-src/src/utils/tsUtils.ts](ui-src/src/utils/tsUtils.ts)

</details>



This document covers the frontend email management interface components that allow users to manage email accounts, import/export email data, and configure outbox and inbox settings within the UZonMail system. The interface provides CRUD operations for email accounts and supports bulk import/export functionality.

For information about the backend email processing engine, see [Email Processing Engine](#5). For details about the overall frontend application structure, see [User Interface Components](#4.2).

## Overview

The email management interface consists of two primary management modules: outbox management for sender email accounts and inbox management for recipient email lists. Both interfaces support manual entry, bulk import from text files, and Excel-based import/export operations.

## Email Management Architecture

The email management interface follows a modular Vue.js architecture with separate components for outbox and inbox management:

```mermaid
graph TB
    subgraph "Email Management Pages"
        OutboxManager["outboxManager.vue<br/>Outbox Management Page"]
        InboxManager["inboxManager.vue<br/>Inbox Management Page"]
    end
    
    subgraph "Import/Export Composables"
        OutboxImporter["useOutboxImporter.ts<br/>Text Import Logic"]
        InboxImporter["useInboxImporter.ts<br/>Text Import Logic"]
        HeaderFunctions["headerFunctions.ts<br/>Excel Import/Export"]
    end
    
    subgraph "UI Components"
        EmailGroupList["EmailGroupList.vue<br/>Group Management"]
        QTable["QTable<br/>Data Display"]
        ContextMenu["ContextMenu.vue<br/>Right-click Actions"]
        PopupDialog["PopupDialog<br/>Import Forms"]
    end
    
    subgraph "API Services"
        EmailBoxAPI["emailBox API<br/>CRUD Operations"]
        SmtpInfoAPI["smtpInfo API<br/>SMTP Configuration"]
        FileAPI["file API<br/>Excel Processing"]
    end
    
    OutboxManager --> OutboxImporter
    InboxManager --> InboxImporter
    OutboxManager --> HeaderFunctions
    InboxManager --> HeaderFunctions
    
    OutboxManager --> EmailGroupList
    InboxManager --> EmailGroupList
    OutboxManager --> QTable
    InboxManager --> QTable
    OutboxManager --> ContextMenu
    InboxManager --> ContextMenu
    
    OutboxImporter --> PopupDialog
    InboxImporter --> PopupDialog
    
    OutboxImporter --> EmailBoxAPI
    InboxImporter --> EmailBoxAPI
    OutboxImporter --> SmtpInfoAPI
    HeaderFunctions --> FileAPI
```

**Sources:** [ui-src/src/pages/emailManager/outbox/useOutboxImporter.ts:1-158](), [ui-src/src/pages/emailManager/inbox/useInboxImporter.ts:1-113](), [ui-src/src/pages/emailManager/inbox/inboxManager.vue:1-225]()

## Outbox Management Interface

The outbox management interface handles sender email account configuration, including SMTP settings and authentication details. The interface supports multiple import methods and automatic SMTP configuration detection.

### Outbox Data Structure

| Field | Type | Description |
|-------|------|-------------|
| `emailGroupId` | number | Group association ID |
| `email` | string | Email address |
| `smtpHost` | string | SMTP server hostname |
| `smtpPort` | number | SMTP server port |
| `userName` | string | SMTP username |
| `password` | string | Encrypted password |
| `enableSSL` | boolean | SSL/TLS encryption flag |

### Text Import Process

The outbox importer provides intelligent parsing of text-based email account data:

```mermaid
graph TB
    subgraph "Text Import Process"
        TextInput["onImportOutboxFromTxt()<br/>Text Input Dialog"]
        TextParser["splitString()<br/>Parse Lines"]
        EmailExtractor["Extract Email Addresses"]
        SMTPGuesser["GuessSmtpInfoPost()<br/>SMTP Auto-detection"]
        DataBuilder["__buildOutboxData()<br/>Account Creation"]
        APICall["createOutboxes()<br/>Server Creation"]
    end
    
    subgraph "Data Processing"
        EmailRegex["Email Pattern Matching<br/>@ symbol detection"]
        PortExtraction["Port Number Extraction<br/>0-65535 range"]
        HostExtraction["Domain Pattern Matching<br/>SMTP host detection"]
        PasswordEncryption["aes()<br/>Password Encryption"]
    end
    
    TextInput --> TextParser
    TextParser --> EmailExtractor
    EmailExtractor --> SMTPGuesser
    SMTPGuesser --> DataBuilder
    DataBuilder --> EmailRegex
    DataBuilder --> PortExtraction
    DataBuilder --> HostExtraction
    DataBuilder --> PasswordEncryption
    DataBuilder --> APICall
```

**Sources:** [ui-src/src/pages/emailManager/outbox/useOutboxImporter.ts:26-85](), [ui-src/src/pages/emailManager/outbox/useOutboxImporter.ts:94-146]()

## Inbox Management Interface

The inbox management interface handles recipient email lists with support for delivery cooldown periods and contact information management.

### Inbox Management Components

The inbox manager provides comprehensive recipient management functionality:

```mermaid
graph TB
    subgraph "Inbox Manager Layout"
        EmailGroupList["EmailGroupList<br/>Left Panel<br/>Group Selection"]
        InboxTable["QTable<br/>Main Panel<br/>Recipient List"]
        CollapseLeft["CollapseLeft<br/>Panel Toggle"]
        SearchInput["SearchInput<br/>Filter Control"]
    end
    
    subgraph "Table Operations"
        CreateBtn["CreateBtn<br/>New Recipient"]
        ImportBtn["ImportBtn<br/>Excel Import"]
        ExportBtn["ExportBtn<br/>Template Export"]
        ImportFromTxt["ImportBtn<br/>Text Import"]
    end
    
    subgraph "Context Actions"
        InboxContextMenu["inboxContextMenuItems<br/>Row Actions"]
        GroupContextMenu["groupCtxMenuItems<br/>Group Actions"]
    end
    
    subgraph "Data Management"
        UseQTable["useQTable<br/>Pagination & Filtering"]
        UseInboxImporter["useInboxImporter<br/>Text Import Logic"]
        HeaderFunctions["useHeaderFunction<br/>Excel Operations"]
    end
    
    EmailGroupList --> InboxTable
    InboxTable --> CreateBtn
    InboxTable --> ImportBtn
    InboxTable --> ExportBtn
    InboxTable --> ImportFromTxt
    InboxTable --> SearchInput
    
    InboxTable --> InboxContextMenu
    EmailGroupList --> GroupContextMenu
    
    InboxTable --> UseQTable
    ImportFromTxt --> UseInboxImporter
    ImportBtn --> HeaderFunctions
    ExportBtn --> HeaderFunctions
```

**Sources:** [ui-src/src/pages/emailManager/inbox/inboxManager.vue:1-225](), [ui-src/src/pages/emailManager/inbox/useInboxImporter.ts:1-113]()

## Import/Export Functionality

The email management interface supports multiple import/export methods for both outbox and inbox data.

### Text Import Implementation

Both outbox and inbox importers follow similar patterns for text-based data import:

```mermaid
graph TB
    subgraph "Import Dialog Flow"
        ShowDialog["showDialog()<br/>PopupDialogParams"]
        TextArea["textarea<br/>PopupDialogFieldType"]
        UserInput["Multi-line Text Input<br/>One entry per line"]
        DialogResult["result.ok<br/>User Confirmation"]
    end
    
    subgraph "Data Processing"
        SplitLines["split('\\n')<br/>Line Separation"]
        TrimFilter["trim() & filter()<br/>Clean Empty Lines"]
        SplitString["splitString()<br/>Parse Separators"]
        DataValidation["Filter Valid Entries<br/>Email & Data Validation"]
    end
    
    subgraph "Server Integration"
        APICall["createOutboxes()<br/>or createInboxes()"]
        UIUpdate["addNewRow()<br/>Update Table"]
        Notification["notifySuccess()<br/>User Feedback"]
    end
    
    ShowDialog --> TextArea
    TextArea --> UserInput
    UserInput --> DialogResult
    DialogResult --> SplitLines
    SplitLines --> TrimFilter
    TrimFilter --> SplitString
    SplitString --> DataValidation
    DataValidation --> APICall
    APICall --> UIUpdate
    UIUpdate --> Notification
```

### Text Processing Logic

The text import system uses intelligent parsing to extract structured data:

| Input Format | Extraction Logic | Example |
|-------------|------------------|---------|
| Email Detection | `x.includes('@')` | `user@domain.com` |
| Port Detection | `Number(x) < 65536 && Number(x) > 0` | `587`, `465` |
| Host Detection | Domain regex pattern | `smtp.gmail.com` |
| Password | Non-email, non-domain, non-numeric | `password123` |

**Sources:** [ui-src/src/pages/emailManager/outbox/useOutboxImporter.ts:50-73](), [ui-src/src/pages/emailManager/inbox/useInboxImporter.ts:44-77](), [ui-src/src/utils/stringHelper.ts:8-16]()

## User Interface Components

The email management interface utilizes several reusable UI components for consistent functionality.

### Table Layout and Controls

The interface uses Quasar's QTable component with extensive customization:

```mermaid
graph TB
    subgraph "Table Header Controls"
        TopLeft["v-slot:top-left<br/>Action Buttons"]
        TopRight["v-slot:top-right<br/>Search Input"]
        CreateBtn["CreateBtn<br/>New Entry"]
        ImportBtn["ImportBtn<br/>Excel Import"]
        ExportBtn["ExportBtn<br/>Template Export"]
        ImportTxtBtn["ImportBtn<br/>Text Import"]
    end
    
    subgraph "Table Body"
        IndexColumn["QTableIndex<br/>Row Numbers"]
        DataColumns["Email, Name, etc.<br/>Sortable Columns"]
        ContextMenu["ContextMenu<br/>Right-click Actions"]
    end
    
    subgraph "Table Features"
        VirtualScroll["virtual-scroll<br/>Performance"]
        Pagination["v-model:pagination<br/>Server-side"]
        Filtering["filter<br/>Search Integration"]
        Loading["loading<br/>Request State"]
    end
    
    TopLeft --> CreateBtn
    TopLeft --> ImportBtn
    TopLeft --> ExportBtn
    TopLeft --> ImportTxtBtn
    TopRight --> SearchInput
    
    DataColumns --> IndexColumn
    DataColumns --> ContextMenu
    
    VirtualScroll --> Pagination
    Pagination --> Filtering
    Filtering --> Loading
```

### Responsive Layout Management

The interface includes collapsible panels for better screen space utilization:

```mermaid
graph TB
    subgraph "Layout Components"
        MainContainer["full-height full-width row"]
        GroupPanel["EmailGroupList<br/>v-show='!isCollapseGroupList'"]
        TablePanel["QTable<br/>class='col full-height'"]
        CollapseButton["CollapseLeft<br/>Toggle Control"]
    end
    
    subgraph "Collapse Logic"
        CollapseState["isCollapseGroupList<br/>Ref<boolean>"]
        StyleComputation["collapseStyleRef<br/>Position Calculation"]
        PlatformDetection["Platform.is.desktop<br/>Auto-collapse Logic"]
    end
    
    MainContainer --> GroupPanel
    MainContainer --> TablePanel
    MainContainer --> CollapseButton
    
    CollapseButton --> CollapseState
    CollapseState --> StyleComputation
    StyleComputation --> PlatformDetection
```

**Sources:** [ui-src/src/pages/emailManager/inbox/inboxManager.vue:1-71](), [ui-src/src/components/collapseLeft/useCollapseLeft.ts:13-46](), [ui-src/src/components/collapseLeft/CollapseLeft.vue:1-109]()

## Data Flow and Integration

The email management interface integrates with backend APIs and provides real-time updates through various state management patterns.

### API Integration Pattern

The interface follows a consistent pattern for server communication:

```mermaid
graph TB
    subgraph "Frontend Layer"
        VueComponent["Vue Component<br/>inboxManager.vue"]
        Composables["Composables<br/>useQTable, useInboxImporter"]
        UIState["Reactive State<br/>rows, pagination, filter"]
    end
    
    subgraph "API Layer"
        APIFunctions["API Functions<br/>getInboxesData, createInboxes"]
        HTTPClient["httpClient<br/>Axios Instance"]
        RequestHandling["Request/Response<br/>Error Handling"]
    end
    
    subgraph "Backend Services"
        EmailBoxController["EmailBox Controller<br/>REST Endpoints"]
        DatabaseLayer["Database Layer<br/>Entity Framework"]
        BusinessLogic["Business Logic<br/>Validation & Processing"]
    end
    
    VueComponent --> Composables
    Composables --> UIState
    Composables --> APIFunctions
    APIFunctions --> HTTPClient
    HTTPClient --> RequestHandling
    RequestHandling --> EmailBoxController
    EmailBoxController --> DatabaseLayer
    DatabaseLayer --> BusinessLogic
```

### State Management Flow

The interface manages state through reactive patterns and event-driven updates:

| State Type | Management Pattern | Update Trigger |
|------------|-------------------|----------------|
| Table Data | `useQTable` composable | API responses, pagination |
| Group Selection | `emailGroupRef` reactive | User interaction |
| Import Progress | `useNotifyProgress` | File processing |
| UI State | Component refs | User actions |

**Sources:** [ui-src/src/pages/emailManager/inbox/inboxManager.vue:154-162](), [ui-src/src/compositions/useProgress.ts:42-209](), [ui-src/src/api/emailBox.ts]()

---

# Page: Email Processing Engine

# Email Processing Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend-src/Plugins/UZonMailCorePlugin/Controllers/Emails/Models/SendingItemPreview.cs](backend-src/Plugins/UZonMailCorePlugin/Controllers/Emails/Models/SendingItemPreview.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/EmailContentDecorateService.cs](backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/EmailContentDecorateService.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/EmailVariableHelper.cs](backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/EmailVariableHelper.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/FieldsDecorator.cs](backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/FieldsDecorator.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/Interfaces/IVariableResolver.cs](backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/Interfaces/IVariableResolver.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/WaitList/GroupTask.cs](backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/WaitList/GroupTask.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/WaitList/SendItemMeta.cs](backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/WaitList/SendItemMeta.cs)
- [ui-src/src/api/emailBox.ts](ui-src/src/api/emailBox.ts)
- [ui-src/src/api/emailGroup.ts](ui-src/src/api/emailGroup.ts)
- [ui-src/src/api/pro/emailVerify.ts](ui-src/src/api/pro/emailVerify.ts)
- [ui-src/src/components/popupDialog/LowCodeForm.vue](ui-src/src/components/popupDialog/LowCodeForm.vue)
- [ui-src/src/components/popupDialog/types.ts](ui-src/src/components/popupDialog/types.ts)
- [ui-src/src/components/statusChip/StatusChip.vue](ui-src/src/components/statusChip/StatusChip.vue)
- [ui-src/src/i18n/locales/en-US.ts](ui-src/src/i18n/locales/en-US.ts)
- [ui-src/src/i18n/locales/zh-CN.ts](ui-src/src/i18n/locales/zh-CN.ts)
- [ui-src/src/pages/emailCrawler/crawlerTask/compositions/useHeaderFunctions.ts](ui-src/src/pages/emailCrawler/crawlerTask/compositions/useHeaderFunctions.ts)
- [ui-src/src/pages/emailManager/inbox/headerFunctions.ts](ui-src/src/pages/emailManager/inbox/headerFunctions.ts)
- [ui-src/src/pages/emailManager/outbox/contextMenu.ts](ui-src/src/pages/emailManager/outbox/contextMenu.ts)
- [ui-src/src/pages/emailManager/outbox/headerFunctions.ts](ui-src/src/pages/emailManager/outbox/headerFunctions.ts)
- [ui-src/src/pages/emailManager/outbox/outboxManager.vue](ui-src/src/pages/emailManager/outbox/outboxManager.vue)
- [ui-src/src/signalR/signalR.ts](ui-src/src/signalR/signalR.ts)
- [ui-src/src/utils/encrypt.ts](ui-src/src/utils/encrypt.ts)

</details>



## Purpose and Scope

The Email Processing Engine is the core system responsible for managing email sending operations in UZonMail. It handles the complete email lifecycle from account management and content preparation to delivery and tracking. The engine processes both individual emails and batch sending campaigns through a sophisticated pipeline that includes template processing, variable resolution, and multi-threaded delivery mechanisms.

This document covers the email processing pipeline, account management, template systems, and delivery mechanisms. For information about the broader system architecture, see [System Architecture](#2). For details about the user interface components, see [Frontend Application](#4).

## Email Processing Architecture

The email processing engine follows a multi-layered architecture with clear separation between management interfaces, processing logic, and delivery mechanisms:

```mermaid
graph TB
    subgraph "Management Layer"
        OutboxManager["OutboxManager<br/>headerFunctions.ts<br/>contextMenu.ts"]
        InboxManager["InboxManager<br/>headerFunctions.ts"]
        TemplateManager["TemplateManager<br/>Content Templates"]
    end
    
    subgraph "API Layer"
        EmailBoxAPI["EmailBoxAPI<br/>/email-box/*<br/>emailBox.ts"]
        EmailGroupAPI["EmailGroupAPI<br/>/email-group/*<br/>emailGroup.ts"]
        ValidationAPI["ValidationAPI<br/>/outlook-authorization/*"]
    end
    
    subgraph "Processing Core"
        SendItemMeta["SendItemMeta<br/>SendCore/WaitList/<br/>SendItemMeta.cs"]
        GroupTask["GroupTask<br/>SendCore/WaitList/<br/>GroupTask.cs"]
        EmailDecorator["EmailContentDecorateService<br/>EmailDecorator/<br/>EmailContentDecorateService.cs"]
    end
    
    subgraph "Delivery Layer"
        SMTPSender["SMTP Sender<br/>Traditional Email"]
        GraphSender["Microsoft Graph<br/>OAuth2 Integration"]
        ProxyManager["ProxyManager<br/>Dynamic Proxy System"]
    end
    
    subgraph "Storage Layer"
        SqlContext["SqlContext<br/>Entity Framework"]
        RedisCache["Redis Cache<br/>SMTP Connections"]
        FileStorage["File Storage<br/>Attachments"]
    end
    
    OutboxManager --> EmailBoxAPI
    InboxManager --> EmailBoxAPI
    TemplateManager --> EmailBoxAPI
    
    EmailBoxAPI --> SendItemMeta
    EmailGroupAPI --> GroupTask
    ValidationAPI --> SMTPSender
    
    SendItemMeta --> EmailDecorator
    GroupTask --> SendItemMeta
    EmailDecorator --> SMTPSender
    EmailDecorator --> GraphSender
    
    SMTPSender --> ProxyManager
    GraphSender --> ProxyManager
    
    SendItemMeta --> SqlContext
    GroupTask --> SqlContext
    ProxyManager --> RedisCache
    SendItemMeta --> FileStorage
```

Sources: [ui-src/src/pages/emailManager/outbox/headerFunctions.ts:1-403](), [ui-src/src/pages/emailManager/outbox/contextMenu.ts:1-241](), [ui-src/src/api/emailBox.ts:1-255](), [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/WaitList/SendItemMeta.cs:1-365](), [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/WaitList/GroupTask.cs:1-555]()

## Email Processing Pipeline

The email processing pipeline transforms raw email data through multiple stages before delivery:

```mermaid
graph LR
    subgraph "Input Stage"
        EmailData["Email Data<br/>SendingItem"]
        Template["Template<br/>Content + Variables"]
        Outbox["Outbox<br/>SMTP Configuration"]
        Inbox["Inbox<br/>Recipients"]
    end
    
    subgraph "Processing Stage"
        SendItemMeta["SendItemMeta<br/>Metadata Container"]
        VariableResolver["FieldsDecorator<br/>Variable Resolution"]
        ContentDecorator["EmailContentDecorateService<br/>Content Processing"]
        AttachmentResolver["ResolveAttachments<br/>File Processing"]
    end
    
    subgraph "Validation Stage"
        DataValidator["Validate()<br/>Data Validation"]
        OutboxValidator["validateOutbox()<br/>SMTP Validation"]
        ProxyValidator["ProxyManager<br/>Proxy Validation"]
    end
    
    subgraph "Delivery Stage"
        SendingEngine["Multi-threaded<br/>Sending Engine"]
        DeliveryMethods["SMTP/Graph<br/>Delivery Methods"]
        StatusTracking["SignalR<br/>Status Updates"]
    end
    
    EmailData --> SendItemMeta
    Template --> SendItemMeta
    Outbox --> SendItemMeta
    Inbox --> SendItemMeta
    
    SendItemMeta --> VariableResolver
    VariableResolver --> ContentDecorator
    ContentDecorator --> AttachmentResolver
    
    AttachmentResolver --> DataValidator
    DataValidator --> OutboxValidator
    OutboxValidator --> ProxyValidator
    
    ProxyValidator --> SendingEngine
    SendingEngine --> DeliveryMethods
    DeliveryMethods --> StatusTracking
```

Sources: [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/WaitList/SendItemMeta.cs:180-196](), [backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/EmailContentDecorateService.cs:1-48](), [backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/FieldsDecorator.cs:1-42]()

## Key Components

### SendItemMeta Class

The `SendItemMeta` class serves as the central metadata container for email processing operations:

| Property | Type | Description |
|----------|------|-------------|
| `SendingItemId` | `long` | Unique identifier for the sending item |
| `OutboxId` | `long` | Associated outbox identifier |
| `TriedCount` | `int` | Number of delivery attempts |
| `Status` | `SendItemMetaStatus` | Current processing status |
| `HtmlBody` | `string` | Processed HTML content |
| `Subject` | `string` | Email subject with variables resolved |
| `Attachments` | `List<FileInfo>` | File attachments |
| `AvailableProxyIds` | `List<long>` | Available proxy configurations |

The class implements comprehensive validation through the `Validate()` method that checks outbox configuration, recipient data, and content validity.

Sources: [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/WaitList/SendItemMeta.cs:22-365]()

### GroupTask Processing

The `GroupTask` class manages batch email sending operations:

```mermaid
graph TD
    subgraph "GroupTask Lifecycle"
        Create["Create(SendingContext)<br/>Static Factory Method"]
        InitSendingGroup["InitSendingGroup()<br/>Load Configuration"]
        InitSendingItems["InitSendingItems()<br/>Load Email Data"]
        GetEmailItem["GetEmailItem()<br/>Process Individual Items"]
        MatchEmailItem["MatchEmailItem()<br/>Route to Outbox"]
    end
    
    subgraph "Dependencies"
        SendingGroup["SendingGroup<br/>Configuration Data"]
        OutboxesPoolList["OutboxesPoolList<br/>Available Outboxes"]
        UsableTemplateList["UsableTemplateList<br/>Template Repository"]
        SendingItemMetaList["SendingItemMetaList<br/>Item Queue"]
    end
    
    Create --> InitSendingGroup
    InitSendingGroup --> InitSendingItems
    InitSendingItems --> GetEmailItem
    GetEmailItem --> MatchEmailItem
    
    InitSendingGroup --> SendingGroup
    InitSendingGroup --> OutboxesPoolList
    InitSendingGroup --> UsableTemplateList
    InitSendingItems --> SendingItemMetaList
```

Sources: [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/WaitList/GroupTask.cs:48-57](), [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/WaitList/GroupTask.cs:116-166]()

### Email Content Decoration

The email content decoration system processes templates and variables:

| Component | Purpose | Order |
|-----------|---------|--------|
| `FieldsDecorator` | Variable substitution using `{{variable}}` syntax | -1 |
| `EmailContentDecorateService` | Orchestrates decoration pipeline | N/A |
| `IVariableResolver` | Interface for variable resolution | Configurable |
| `IContentDecroator` | Interface for content processing | Configurable |

The decoration process follows these steps:
1. Extract variables using `EmailVariableHelper.GetAllVariableNames()`
2. Replace variables with values from `SendingItemExcelData`
3. Apply content decorators in order
4. Return processed content

Sources: [backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/FieldsDecorator.cs:1-42](), [backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/EmailContentDecorateService.cs:1-48]()

## Outbox Management Interface

The outbox management system provides comprehensive CRUD operations for email sending accounts:

### Core Functions

| Function | File | Purpose |
|----------|------|---------|
| `onNewOutboxClick()` | headerFunctions.ts:261-303 | Create new outbox with SMTP configuration |
| `onExportOutboxTemplateClick()` | headerFunctions.ts:306-339 | Export Excel template for bulk import |
| `onImportOutboxFromExcelClicked()` | headerFunctions.ts:342-395 | Import outboxes from Excel file |
| `onUpdateOutbox()` | contextMenu.ts:115-178 | Update existing outbox configuration |
| `onValidateOutbox()` | contextMenu.ts:180-207 | Validate SMTP connection |

### Outbox Configuration Fields

The outbox configuration includes these required fields:

```typescript
interface IOutbox {
  email: string;           // SMTP email address
  smtpHost: string;        // SMTP server address
  smtpPort: number;        // SMTP server port
  userName?: string;       // SMTP username
  password: string;        // Encrypted SMTP password
  enableSSL: boolean;      // SSL/TLS encryption
  proxyId?: number;        // Associated proxy ID
  replyToEmails?: string;  // Reply-to addresses
}
```

Sources: [ui-src/src/pages/emailManager/outbox/headerFunctions.ts:34-130](), [ui-src/src/api/emailBox.ts:37-53]()

### Outlook Integration

The system provides specialized handling for Outlook accounts through OAuth2 delegation:

```mermaid
graph LR
    subgraph "Outlook Authorization Flow"
        DetectOutlook["Detect @outlook.com<br/>Email Address"]
        CheckPassword["Check Password Length<br/>< 80 characters"]
        StartAuth["startOutlookDelegateAuthorization<br/>API Call"]
        PopupWindow["Authorization Popup<br/>OAuth2 Flow"]
        TokenExchange["Token Exchange<br/>RefreshToken Storage"]
    end
    
    DetectOutlook --> CheckPassword
    CheckPassword --> StartAuth
    StartAuth --> PopupWindow
    PopupWindow --> TokenExchange
```

Sources: [ui-src/src/pages/emailManager/outbox/headerFunctions.ts:198-248](), [ui-src/src/api/emailBox.ts:90-93]()

## Inbox Management

The inbox management system handles recipient lists and email targeting:

### Inbox Configuration

| Field | Type | Description |
|-------|------|-------------|
| `email` | `string` | Recipient email address |
| `name` | `string` | Recipient display name |
| `minInboxCooldownHours` | `number` | Minimum hours between emails |
| `description` | `string` | Optional description |

### Management Operations

The inbox management provides these operations:
- `onNewInboxClick()` - Create individual inbox entries
- `onExportInboxTemplateClick()` - Export Excel template
- `onImportInboxClick()` - Bulk import from Excel with validation

Sources: [ui-src/src/pages/emailManager/inbox/headerFunctions.ts:17-42](), [ui-src/src/pages/emailManager/inbox/headerFunctions.ts:83-186]()

## Status Tracking and Validation

The system provides comprehensive status tracking through multiple mechanisms:

### Status Types

| Status | Component | Color | Description |
|--------|-----------|--------|-------------|
| `Unverified` | OutboxStatus | negative | Not tested |
| `Valid` | OutboxStatus | positive | SMTP connection verified |
| `Invalid` | OutboxStatus | negative | SMTP connection failed |
| `Sending` | SendingItemStatus | secondary | Currently processing |
| `Success` | SendingItemStatus | positive | Successfully delivered |
| `Failed` | SendingItemStatus | negative | Delivery failed |

### Real-time Updates

The system uses SignalR for real-time status updates:
- `SendingItemStatusChanged` - Individual email status
- `SendingGroupProgressChanged` - Batch progress updates
- `OutboxValidationResult` - SMTP validation results

Sources: [ui-src/src/components/statusChip/StatusChip.vue:15-45](), [ui-src/src/signalR/signalR.ts:20-74](), [ui-src/src/api/emailBox.ts:17-32]()

## Security and Encryption

The email processing engine implements multiple security measures:

### Password Encryption

SMTP passwords are encrypted using AES encryption:
- Key derivation from user password using MD5
- 16-byte IV generation for encryption
- Storage of encrypted passwords in database
- Decryption only during sending operations

### User Encryption Keys

The system maintains user-specific encryption keys:
- `smtpPasswordSecretKeys` - Array of encryption keys
- `userEncryptKeys` - User-specific key/IV pairs
- Key synchronization through SignalR connections

Sources: [ui-src/src/utils/encrypt.ts:10-32](), [ui-src/src/utils/encrypt.ts:41-60](), [ui-src/src/pages/emailManager/outbox/headerFunctions.ts:25-27]()

---

# Page: Email Account Management

# Email Account Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui-src/src/api/emailBox.ts](ui-src/src/api/emailBox.ts)
- [ui-src/src/api/emailGroup.ts](ui-src/src/api/emailGroup.ts)
- [ui-src/src/api/pro/emailVerify.ts](ui-src/src/api/pro/emailVerify.ts)
- [ui-src/src/components/popupDialog/LowCodeForm.vue](ui-src/src/components/popupDialog/LowCodeForm.vue)
- [ui-src/src/components/popupDialog/types.ts](ui-src/src/components/popupDialog/types.ts)
- [ui-src/src/components/statusChip/StatusChip.vue](ui-src/src/components/statusChip/StatusChip.vue)
- [ui-src/src/i18n/locales/en-US.ts](ui-src/src/i18n/locales/en-US.ts)
- [ui-src/src/i18n/locales/zh-CN.ts](ui-src/src/i18n/locales/zh-CN.ts)
- [ui-src/src/pages/emailCrawler/crawlerTask/compositions/useHeaderFunctions.ts](ui-src/src/pages/emailCrawler/crawlerTask/compositions/useHeaderFunctions.ts)
- [ui-src/src/pages/emailManager/inbox/headerFunctions.ts](ui-src/src/pages/emailManager/inbox/headerFunctions.ts)
- [ui-src/src/pages/emailManager/outbox/contextMenu.ts](ui-src/src/pages/emailManager/outbox/contextMenu.ts)
- [ui-src/src/pages/emailManager/outbox/headerFunctions.ts](ui-src/src/pages/emailManager/outbox/headerFunctions.ts)
- [ui-src/src/pages/emailManager/outbox/outboxManager.vue](ui-src/src/pages/emailManager/outbox/outboxManager.vue)
- [ui-src/src/signalR/signalR.ts](ui-src/src/signalR/signalR.ts)
- [ui-src/src/utils/encrypt.ts](ui-src/src/utils/encrypt.ts)

</details>



## Purpose and Scope

This document details the email account management system in UZonMail, covering the management of outboxes (sending accounts) and inboxes (receiving accounts), SMTP configuration, Outlook OAuth2 integration, and account validation functionality. This system provides the foundation for email sending operations by managing the credentials and settings for email accounts.

For information about the email sending pipeline that uses these accounts, see [Sending Pipeline and Processing](#5.2). For proxy configuration used by email accounts, see [Proxy Management System](#5.3).

## System Overview

The email account management system consists of two primary components: outbox management for sending email accounts and inbox management for recipient email addresses. Both systems are organized within email groups and support bulk operations, validation, and import/export functionality.

### Email Account Management Architecture

```mermaid
graph TB
    subgraph "Frontend UI Components"
        OutboxManager["outboxManager.vue<br/>Main Outbox Interface"]
        InboxManager["inboxManager.vue<br/>Main Inbox Interface"] 
        EmailGroupList["EmailGroupList.vue<br/>Group Organization"]
        PopupDialog["LowCodeForm.vue<br/>Account Creation Dialog"]
    end
    
    subgraph "Frontend Logic"
        HeaderFunctions["headerFunctions.ts<br/>CRUD Operations"]
        ContextMenu["contextMenu.ts<br/>Right-click Actions"]
        OutboxImporter["useOutboxImporter.ts<br/>Import Functionality"]
        SignalRHook["useSignalR.ts<br/>Real-time Updates"]
    end
    
    subgraph "API Layer"
        EmailBoxAPI["emailBox.ts<br/>Account API Endpoints"]
        EmailGroupAPI["emailGroup.ts<br/>Group API Endpoints"]
        OutlookAuth["outlook-authorization<br/>OAuth2 Endpoints"]
        SmtpInfo["smtpInfo<br/>SMTP Discovery"]
    end
    
    subgraph "Data Models"
        IOutbox["IOutbox Interface<br/>Sending Account Model"]
        IInbox["IInbox Interface<br/>Receiving Account Model"]
        IEmailGroup["IEmailGroup Interface<br/>Group Model"]
        OutboxStatus["OutboxStatus Enum<br/>Validation States"]
    end
    
    OutboxManager --> HeaderFunctions
    OutboxManager --> ContextMenu
    OutboxManager --> EmailGroupList
    HeaderFunctions --> PopupDialog
    HeaderFunctions --> OutboxImporter
    
    HeaderFunctions --> EmailBoxAPI
    ContextMenu --> EmailBoxAPI
    ContextMenu --> EmailGroupAPI
    
    EmailBoxAPI --> IOutbox
    EmailBoxAPI --> IInbox
    EmailGroupAPI --> IEmailGroup
    IOutbox --> OutboxStatus
    
    OutboxManager --> SignalRHook
    SignalRHook --> EmailBoxAPI
    
    EmailBoxAPI --> OutlookAuth
    HeaderFunctions --> SmtpInfo
```

Sources: [ui-src/src/pages/emailManager/outbox/outboxManager.vue:1-303](), [ui-src/src/pages/emailManager/outbox/headerFunctions.ts:1-402](), [ui-src/src/pages/emailManager/outbox/contextMenu.ts:1-241](), [ui-src/src/api/emailBox.ts:1-255]()

## Data Structures

### Core Email Account Interfaces

The system defines two primary interfaces for email accounts:

| Interface | Purpose | Key Properties |
|-----------|---------|----------------|
| `IOutbox` | Sending email accounts | `smtpHost`, `smtpPort`, `userName`, `password`, `enableSSL`, `proxyId` |
| `IInbox` | Receiving email addresses | `email`, `name`, `minInboxCooldownHours` |
| `IEmailGroup` | Account organization | `name`, `type`, `order` |

### Outbox Status Management

```mermaid
stateDiagram-v2
    [*] --> Unverified: "New Account Created"
    Unverified --> Valid: "validateOutbox() Success"
    Unverified --> Invalid: "validateOutbox() Failure"
    Valid --> Invalid: "Re-validation Failure"
    Invalid --> Valid: "Re-validation Success"
    
    Valid --> [*]: "Account Ready for Sending"
    Invalid --> [*]: "Account Disabled"
```

The `OutboxStatus` enum defines three states:
- `Unverified` (0): No validation performed
- `Valid` (1): Account verified and ready for use
- `Invalid` (2): Account failed validation

Sources: [ui-src/src/api/emailBox.ts:17-32](), [ui-src/src/api/emailBox.ts:34-53]()

## Outbox Management

### Account Creation and Configuration

Outbox accounts are created through the `getOutboxFields` function which defines the form structure for SMTP configuration:

```mermaid
graph LR
    UserInput["User Input Form"] --> Validation["Field Validation"]
    Validation --> Encryption["Password Encryption"]
    Encryption --> ProxySelection["Proxy Assignment"]
    ProxySelection --> SmtpGuess["SMTP Auto-discovery"]
    SmtpGuess --> CreateOutbox["createOutbox() API"]
    CreateOutbox --> OutlookAuth["tryOutlookDelegateAuthorization()"]
```

Key configuration fields include:
- **Email Address**: Primary identifier and sender address
- **SMTP Host/Port**: Mail server configuration
- **Username/Password**: Authentication credentials (encrypted)
- **SSL Configuration**: Security settings
- **Proxy Assignment**: Optional proxy for connections
- **Reply-To Addresses**: Custom reply routing

Sources: [ui-src/src/pages/emailManager/outbox/headerFunctions.ts:34-130](), [ui-src/src/pages/emailManager/outbox/headerFunctions.ts:261-303]()

### Bulk Operations

The system supports bulk operations through several mechanisms:

| Operation | Function | Description |
|-----------|----------|-------------|
| Import Excel | `onImportOutboxFromExcelClicked()` | Bulk import from Excel templates |
| Import Text | `onImportOutboxFromTxt()` | Text-based import with format detection |
| Export Template | `onExportOutboxTemplateClick()` | Generate Excel templates |
| Batch Validation | `validateAllInvalidOutboxes()` | Validate multiple accounts |
| Batch Deletion | `deleteAllInvalidoutboxesInGroup()` | Remove invalid accounts |

Sources: [ui-src/src/pages/emailManager/outbox/headerFunctions.ts:341-395](), [ui-src/src/pages/emailManager/outbox/contextMenu.ts:209-237]()

### Context Menu Operations

The outbox management interface provides right-click context menu operations:

```mermaid
graph TB
    ContextMenu["Context Menu"] --> Edit["Edit Account"]
    ContextMenu --> Delete["Delete Account(s)"]
    ContextMenu --> Validate["Validate Account"]
    ContextMenu --> BatchValidate["Batch Validate Group"]
    ContextMenu --> DeleteInvalid["Delete Invalid Accounts"]
    ContextMenu --> OutlookAuth["Outlook OAuth2 Authorization"]
    
    Edit --> UpdateOutbox["updateOutbox() API"]
    Delete --> DeleteOutboxByIds["deleteOutboxByIds() API"]
    Validate --> ValidateOutbox["validateOutbox() API"]
    BatchValidate --> ValidateAllInvalidOutboxes["validateAllInvalidOutboxes() API"]
    DeleteInvalid --> DeleteAllInvalidOutboxes["deleteAllInvalidoutboxesInGroup() API"]
    OutlookAuth --> StartOutlookDelegateAuthorization["startOutlookDelegateAuthorization() API"]
```

Sources: [ui-src/src/pages/emailManager/outbox/contextMenu.ts:34-74](), [ui-src/src/pages/emailManager/outbox/contextMenu.ts:78-237]()

## Inbox Management

### Recipient Account Management

Inbox management handles recipient email addresses through a simplified interface compared to outboxes:

```mermaid
graph LR
    InboxCreation["showNewInboxDialog()"] --> InboxFields["getInboxFields()"]
    InboxFields --> CreateInbox["createInbox() API"]
    CreateInbox --> GroupAssignment["emailGroupId Assignment"]
    
    BulkImport["onImportInboxClick()"] --> ExcelMapping["getInboxExcelDataMapper()"]
    ExcelMapping --> BatchCreate["createInboxes() API"]
    BatchCreate --> ValidationCheck["isEmail() Validation"]
```

Inbox configuration includes:
- **Email Address**: Recipient email address
- **Name**: Display name for recipient
- **Minimum Cooldown**: Hours between emails to same recipient
- **Description**: Optional notes

Sources: [ui-src/src/pages/emailManager/inbox/headerFunctions.ts:17-42](), [ui-src/src/pages/emailManager/inbox/headerFunctions.ts:83-179]()

### Excel Import/Export Mapping

The system uses `IExcelColumnMapper` for structured data exchange:

| Field | Excel Column | Validation |
|-------|-------------|------------|
| `email` | "邮箱" | Required, `isEmail()` |
| `name` | "收件人名称" | Optional |
| `minInboxCooldownHours` | "最小收件间隔(小时)" | Optional |
| `description` | "描述" | Optional |

Sources: [ui-src/src/pages/emailManager/inbox/headerFunctions.ts:44-64](), [ui-src/src/pages/emailManager/inbox/headerFunctions.ts:124-179]()

## SMTP Configuration

### Automatic SMTP Discovery

The system provides automatic SMTP configuration discovery through `GuessSmtpInfoGet`:

```mermaid
graph LR
    EmailInput["Email Address Input"] --> DomainExtraction["Extract Domain"]
    DomainExtraction --> SmtpLookup["GuessSmtpInfoGet() API"]
    SmtpLookup --> SmtpConfig["Auto-fill SMTP Settings"]
    SmtpConfig --> UserReview["User Review/Modify"]
```

The discovery process automatically populates:
- **SMTP Host**: Mail server hostname
- **SMTP Port**: Server port (typically 465, 587, or 25)
- **SSL Settings**: Security configuration

Sources: [ui-src/src/pages/emailManager/outbox/headerFunctions.ts:262-286]()

### Password Encryption

All SMTP passwords are encrypted before storage using the `encryptPassword` function:

```mermaid
graph LR
    PlainPassword["Plain Text Password"] --> AESEncryption["aes() Encryption"]
    AESEncryption --> SecretKeys["smtpPasswordSecretKeys"]
    SecretKeys --> EncryptedPassword["Encrypted Password Storage"]
    
    EncryptedPassword --> AESDecryption["deAes() Decryption"]
    AESDecryption --> PlainPassword2["Plain Text for Use"]
```

The encryption process uses:
- **AES Encryption**: Symmetric encryption algorithm
- **Secret Keys**: User-specific encryption keys
- **Decryption**: On-demand decryption for password display

Sources: [ui-src/src/pages/emailManager/outbox/headerFunctions.ts:25-27](), [ui-src/src/pages/emailManager/outbox/contextMenu.ts:26-29]()

## Outlook OAuth2 Integration

### Delegate Authorization Flow

The system provides special handling for Outlook.com accounts through OAuth2 delegation:

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant Backend
    participant Microsoft
    
    User->>Frontend: Create Outlook Account
    Frontend->>Frontend: tryOutlookDelegateAuthorization()
    Frontend->>Backend: startOutlookDelegateAuthorization()
    Backend->>Microsoft: OAuth2 Authorization Request
    Microsoft->>User: Authorization Window
    User->>Microsoft: Grant Permission
    Microsoft->>Backend: Authorization Code
    Backend->>Microsoft: Exchange for Refresh Token
    Backend->>Backend: Store Refresh Token
    Backend->>Frontend: Update Account Password
    Frontend->>User: Authorization Complete
```

The OAuth2 flow includes:
- **Detection**: Automatic detection of @outlook.com domains
- **Authorization URL**: Generation of Microsoft authorization URL
- **Token Exchange**: Conversion of authorization code to refresh token
- **Token Storage**: Replacement of password with refresh token

Sources: [ui-src/src/pages/emailManager/outbox/headerFunctions.ts:198-248](), [ui-src/src/pages/emailManager/outbox/contextMenu.ts:106-112]()

### Refresh Token Management

For Outlook accounts, the system:
1. Detects password length > 80 characters (indicating refresh token)
2. Skips re-authorization if token already exists
3. Provides manual re-authorization through context menu
4. Updates account with new refresh token automatically

Sources: [ui-src/src/pages/emailManager/outbox/headerFunctions.ts:205-210](), [ui-src/src/api/emailBox.ts:90-93]()

## Account Validation

### Individual Account Validation

Account validation ensures SMTP credentials are working before use:

```mermaid
graph TB
    ValidateRequest["validateOutbox() API Call"] --> TestConnection["SMTP Connection Test"]
    TestConnection --> SendTest["Send Test Email"]
    SendTest --> Success["Update Status to Valid"]
    SendTest --> Failure["Update Status to Invalid"]
    Success --> StatusUpdate["Update UI Status"]
    Failure --> ErrorMessage["Display Error Reason"]
    Failure --> StatusUpdate
```

Validation process:
- **Connection Test**: Verify SMTP server connectivity
- **Authentication**: Test username/password credentials
- **Send Test**: Attempt to send test email
- **Status Update**: Update `OutboxStatus` and `validFailReason`

Sources: [ui-src/src/pages/emailManager/outbox/contextMenu.ts:180-207](), [ui-src/src/api/emailBox.ts:101-108]()

### Batch Validation

The system supports batch validation for efficiency:

```mermaid
graph LR
    BatchValidate["validateAllInvalidOutboxes()"] --> SignalRProgress["SignalR Progress Updates"]
    SignalRProgress --> ParallelValidation["Parallel SMTP Tests"]
    ParallelValidation --> StatusUpdates["Real-time Status Updates"]
    StatusUpdates --> CompletionNotification["Batch Complete Notification"]
```

Batch validation features:
- **Parallel Processing**: Multiple accounts validated simultaneously
- **Progress Updates**: Real-time progress via SignalR
- **Selective Validation**: Only validates unverified/invalid accounts
- **Group-based**: Validates all accounts in email group

Sources: [ui-src/src/pages/emailManager/outbox/contextMenu.ts:209-222](), [ui-src/src/api/emailGroup.ts:75-82]()

## Import/Export Functionality

### Excel Template System

The system provides structured import/export through Excel templates:

```mermaid
graph TB
    subgraph "Export Process"
        ExportTemplate["onExportOutboxTemplateClick()"] --> GenerateTemplate["Generate Excel Template"]
        GenerateTemplate --> SampleData["Include Sample Data"]
        SampleData --> DownloadFile["Download .xlsx File"]
    end
    
    subgraph "Import Process"
        ImportExcel["onImportOutboxFromExcelClicked()"] --> ReadExcel["readExcel() with Mappers"]
        ReadExcel --> ValidateData["Validate Email Addresses"]
        ValidateData --> EncryptPasswords["Encrypt SMTP Passwords"]
        EncryptPasswords --> BatchCreate["createOutboxes() API"]
        BatchCreate --> UIUpdate["Update Table Display"]
    end
```

Template structure includes:
- **Field Mapping**: Column headers to object properties
- **Data Validation**: Email format checking
- **Sample Data**: Example configurations
- **Error Handling**: Partial import with error reporting

Sources: [ui-src/src/pages/emailManager/outbox/headerFunctions.ts:305-395](), [ui-src/src/pages/emailManager/outbox/headerFunctions.ts:132-189]()

### Text Import Support

Additional text-based import supports flexible formats:
- **Format 1**: `email, password`
- **Format 2**: `email, password, smtp_host, smtp_port`
- **Auto-detection**: Automatic format recognition
- **Validation**: Email format and required field checking

Sources: [ui-src/src/i18n/locales/zh-CN.ts:28-30](), [ui-src/src/i18n/locales/zh-CN.ts:63-65]()

---

# Page: Sending Pipeline and Processing

# Sending Pipeline and Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend-src/Plugins/UZonMailCorePlugin/Controllers/Emails/Models/SendingItemPreview.cs](backend-src/Plugins/UZonMailCorePlugin/Controllers/Emails/Models/SendingItemPreview.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/EmailContentDecorateService.cs](backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/EmailContentDecorateService.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/EmailVariableHelper.cs](backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/EmailVariableHelper.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/FieldsDecorator.cs](backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/FieldsDecorator.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/Interfaces/IVariableResolver.cs](backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/Interfaces/IVariableResolver.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/WaitList/GroupTask.cs](backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/WaitList/GroupTask.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/WaitList/SendItemMeta.cs](backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/WaitList/SendItemMeta.cs)

</details>



## Purpose and Scope

This document covers the email sending pipeline and processing system within UZonMail, including the core components responsible for orchestrating email delivery, processing templates, resolving variables, and managing sending states. The pipeline handles both batch and individual email sending scenarios, with support for multi-threading, retry logic, and real-time progress tracking.

For information about email account management and SMTP configuration, see [Email Account Management](#5.1). For proxy management and IP rotation, see [Proxy Management System](#5.3).

## Pipeline Architecture Overview

The sending pipeline consists of several key components that work together to process and deliver emails:

```mermaid
graph TB
    subgraph "Pipeline Entry Points"
        GroupTask["GroupTask"]
        SendingContext["SendingContext"]
    end
    
    subgraph "Core Processing Components"
        SendItemMeta["SendItemMeta"]
        SendingItemMetaList["SendingItemMetaList"]
        UsableTemplateList["UsableTemplateList"]
    end
    
    subgraph "Content Processing"
        EmailContentDecorateService["EmailContentDecorateService"]
        FieldsDecorator["FieldsDecorator"]
        EmailVariableHelper["EmailVariableHelper"]
        SendingItemExcelData["SendingItemExcelData"]
    end
    
    subgraph "Status Management"
        SendItemMetaStatus["SendItemMetaStatus"]
        SendingItemStatus["SendingItemStatus"]
        ProgressType["ProgressType"]
    end
    
    subgraph "External Components"
        OutboxesPoolList["OutboxesPoolList"]
        ProxyManager["ProxyManager"]
        SignalRHubs["SignalR Hubs"]
    end
    
    GroupTask --> SendItemMeta
    GroupTask --> SendingItemMetaList
    SendingContext --> GroupTask
    
    SendItemMeta --> EmailContentDecorateService
    SendItemMeta --> SendingItemExcelData
    
    EmailContentDecorateService --> FieldsDecorator
    FieldsDecorator --> EmailVariableHelper
    
    SendItemMeta --> SendItemMetaStatus
    GroupTask --> SendingItemStatus
    
    GroupTask --> OutboxesPoolList
    GroupTask --> ProxyManager
    GroupTask --> SignalRHubs
    
    SendingItemMetaList --> SendItemMeta
    UsableTemplateList --> SendItemMeta
```

Sources: [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/WaitList/GroupTask.cs:1-554](), [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/WaitList/SendItemMeta.cs:1-364]()

## Core Pipeline Components

### GroupTask - Task Orchestration

The `GroupTask` class serves as the primary orchestrator for email sending operations, managing the lifecycle of sending groups and coordinating the processing pipeline.

| Property | Type | Description |
|----------|------|-------------|
| `SendingGroupId` | `long` | Unique identifier for the sending group |
| `SmtpPasswordSecretKeys` | `List<string>` | Encryption keys for SMTP credentials |
| `UserId` | `long` | Owner of the sending task |
| `ProxyIds` | `List<long>` | Available proxy configurations |
| `ShouldDispose` | `bool` | Indicates if task should be cleaned up |

Key methods include:
- `Create()` - Factory method for task initialization
- `InitSendingGroup()` - Sets up group configuration and templates
- `InitSendingItems()` - Loads and validates sending items
- `GetEmailItem()` - Retrieves next item for processing

Sources: [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/WaitList/GroupTask.cs:30-107]()

### SendItemMeta - Individual Item Processing

The `SendItemMeta` class represents metadata and processing state for individual email items within the sending pipeline.

| Property | Type | Description |
|----------|------|-------------|
| `SendingItemId` | `long` | Unique identifier for the sending item |
| `OutboxId` | `long` | Associated outbox configuration |
| `TriedCount` | `int` | Number of send attempts |
| `Status` | `SendItemMetaStatus` | Current processing status |
| `HtmlBody` | `string` | Processed email content |
| `Subject` | `string` | Processed email subject |
| `Attachments` | `List<FileInfo>` | File attachments |

Sources: [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/WaitList/SendItemMeta.cs:22-63]()

## Content Processing and Variable Resolution

The content processing system handles template resolution and variable substitution through a decorator pattern:

```mermaid
graph LR
    subgraph "Content Flow"
        OriginContent["Original Content"]
        TemplateResolution["Template Resolution"]
        VariableResolution["Variable Resolution"]
        DecoratedContent["Decorated Content"]
    end
    
    subgraph "Processing Services"
        EmailContentDecorateService["EmailContentDecorateService"]
        FieldsDecorator["FieldsDecorator"]
        EmailVariableHelper["EmailVariableHelper"]
    end
    
    subgraph "Data Sources"
        SendingItemExcelData["SendingItemExcelData"]
        UsableTemplateList["UsableTemplateList"]
        SendingSetting["SendingSetting"]
    end
    
    OriginContent --> TemplateResolution
    TemplateResolution --> VariableResolution
    VariableResolution --> DecoratedContent
    
    EmailContentDecorateService --> FieldsDecorator
    FieldsDecorator --> EmailVariableHelper
    
    SendingItemExcelData --> FieldsDecorator
    UsableTemplateList --> TemplateResolution
    SendingSetting --> VariableResolution
```

Sources: [backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/EmailContentDecorateService.cs:1-47](), [backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/FieldsDecorator.cs:1-41]()

### Variable Resolution Process

The `FieldsDecorator` class handles basic variable substitution using the following process:

1. **Variable Detection**: Uses `EmailVariableHelper.GetAllVariableNames()` to extract variable names from content using regex pattern `\{\{\s*(.*?)\s*\}\}`
2. **Data Lookup**: Searches for variable values in `SendingItemExcelData` 
3. **Substitution**: Replaces variables with actual values using regex replacement
4. **Fallback Handling**: Skips variables without corresponding data

Sources: [backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/FieldsDecorator.cs:14-38](), [backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/EmailVariableHelper.cs:13-21]()

### Content Decoration Pipeline

The `EmailContentDecorateService` orchestrates multiple decorators in sequence:

```mermaid
graph TB
    subgraph "Decorator Chain"
        Input["Input Content"]
        IContentDecroator1["IContentDecroator (Order: -1)"]
        IContentDecroator2["IContentDecroator (Order: 0)"]
        IContentDecroatorN["IContentDecroator (Order: N)"]
        Output["Decorated Content"]
    end
    
    subgraph "Decorator Types"
        FieldsDecorator["FieldsDecorator"]
        IVariableResolver["IVariableResolver"]
        CustomDecorators["Custom Decorators"]
    end
    
    Input --> IContentDecroator1
    IContentDecroator1 --> IContentDecroator2
    IContentDecroator2 --> IContentDecroatorN
    IContentDecroatorN --> Output
    
    FieldsDecorator --> IContentDecroator1
    IVariableResolver --> IContentDecroator2
    CustomDecorators --> IContentDecroatorN
```

Sources: [backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/EmailContentDecorateService.cs:19-27](), [backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/Interfaces/IVariableResolver.cs:1-12]()

## Processing Workflow

The complete processing workflow from task creation to email delivery:

```mermaid
graph TB
    subgraph "Initialization Phase"
        CreateGroupTask["GroupTask.Create()"]
        InitSendingGroup["InitSendingGroup()"]
        InitSendingItems["InitSendingItems()"]
        LoadOutboxes["Load Outboxes"]
        LoadProxies["Load Proxies"]
    end
    
    subgraph "Item Processing Phase"
        GetEmailItem["GetEmailItem()"]
        FillSendingItem["FillSendingItem()"]
        ResolveAttachments["ResolveAttachments()"]
        ProcessContent["Process Content"]
        SetHtmlBody["SetHtmlBody()"]
        SetSubject["SetSubject()"]
        ValidateItem["Validate()"]
    end
    
    subgraph "Content Processing"
        GetOriginBody["GetSendingItemOriginBody()"]
        TemplateResolution["Template Resolution"]
        VariableSubstitution["Variable Substitution"]
        EmailDecorator["EmailContentDecorateService"]
    end
    
    subgraph "Status Management"
        SetStatus["SetStatus()"]
        UpdateProgress["Update Progress"]
        HandleRetry["Handle Retry"]
        SignalRUpdates["SignalR Updates"]
    end
    
    CreateGroupTask --> InitSendingGroup
    InitSendingGroup --> InitSendingItems
    InitSendingItems --> LoadOutboxes
    LoadOutboxes --> LoadProxies
    
    LoadProxies --> GetEmailItem
    GetEmailItem --> FillSendingItem
    FillSendingItem --> ResolveAttachments
    ResolveAttachments --> ProcessContent
    
    ProcessContent --> GetOriginBody
    GetOriginBody --> TemplateResolution
    TemplateResolution --> VariableSubstitution
    VariableSubstitution --> EmailDecorator
    
    EmailDecorator --> SetHtmlBody
    SetHtmlBody --> SetSubject
    SetSubject --> ValidateItem
    
    ValidateItem --> SetStatus
    SetStatus --> UpdateProgress
    UpdateProgress --> HandleRetry
    HandleRetry --> SignalRUpdates
```

Sources: [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/WaitList/GroupTask.cs:48-57](), [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/WaitList/GroupTask.cs:403-452]()

## Status Management and Retry Logic

### Status Tracking

The system uses enum-based status tracking at multiple levels:

| Status Level | Enum | Key Values |
|-------------|------|------------|
| Item Meta Status | `SendItemMetaStatus` | `Success`, `Error`, retry states |
| Sending Item Status | `SendingItemStatus` | `Created`, `Pending`, `Sending`, `Success`, `Failed` |
| Group Status | `SendingGroupStatus` | `Created`, `Sending`, `Completed` |

### Retry Mechanism

The `SendItemMeta` class implements sophisticated retry logic:

```mermaid
graph TB
    subgraph "Retry Flow"
        ProcessItem["Process Item"]
        CheckStatus["Check Status"]
        IsSuccess["Is Success?"]
        IsError["Is Error?"]
        CheckRetryCount["Check Retry Count"]
        IncrementTried["Increment TriedCount"]
        MoveToRecycle["Move to Recycle Bin"]
        MoveToWaitList["Move to Wait List"]
        ClearRecycle["Clear Recycle Bin"]
    end
    
    ProcessItem --> CheckStatus
    CheckStatus --> IsSuccess
    IsSuccess -->|Yes| ClearRecycle
    IsSuccess -->|No| IsError
    IsError -->|Yes| ClearRecycle
    IsError -->|No| CheckRetryCount
    CheckRetryCount -->|Can Retry| IncrementTried
    CheckRetryCount -->|Max Reached| MoveToRecycle
    IncrementTried --> MoveToWaitList
    MoveToWaitList --> ProcessItem
```

Sources: [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/WaitList/SendItemMeta.cs:73-100]()

### Progress Tracking

Real-time progress updates are handled through SignalR integration:

- **Task Start**: Notifies when sending begins
- **Item Progress**: Updates individual item status changes  
- **Group Progress**: Tracks overall group completion
- **Error Handling**: Reports failures and retry attempts

Sources: [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/WaitList/GroupTask.cs:310-315](), [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/WaitList/GroupTask.cs:388-394]()

## Template and Content Resolution

### Template Priority System

The system resolves email content using a priority-based approach:

1. **Individual Data Body**: Direct HTML content in `SendingItemExcelData.Body`
2. **Individual Template ID**: Specific template referenced by `SendingItemExcelData.TemplateId`
3. **Individual Template Name**: Template referenced by `SendingItemExcelData.TemplateName`
4. **Group Body**: Common content defined at `SendingGroup.Body` level
5. **Random Template**: Fallback to available templates

### Subject Resolution

Subject lines follow a similar priority system:
1. Individual data subject (`SendingItemExcelData.Subject`)
2. Random subject from group configuration (`SendingGroup.GetRandSubject()`)

Sources: [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/WaitList/GroupTask.cs:463-502](), [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/WaitList/GroupTask.cs:509-517]()

## Validation and Error Handling

### Multi-Level Validation

The `SendItemMeta.Validate()` method performs comprehensive validation:

| Validation Level | Status Code | Description |
|------------------|-------------|-------------|
| Success | 1 | All validations passed |
| Outbox Error | 2 | Invalid or missing outbox configuration |
| Inbox Error | 3 | No recipient addresses specified |
| Content Error | 4 | Missing or empty email content |

### Error Recovery

The system implements multiple error recovery strategies:
- **Automatic Retry**: Based on `MaxRetryCount` setting
- **Status Tracking**: Detailed error messages and status codes
- **Graceful Degradation**: Continues processing valid items when others fail
- **Resource Cleanup**: Proper disposal of failed items and associated resources

Sources: [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/WaitList/SendItemMeta.cs:314-341]()

---

# Page: Proxy Management System

# Proxy Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend-src/Plugins/UZonMailCorePlugin/Controllers/Users/Model/SmtpPasswordSecretKeys.cs](backend-src/Plugins/UZonMailCorePlugin/Controllers/Users/Model/SmtpPasswordSecretKeys.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/DynamicProxy/Clients/IProxyHandler.cs](backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/DynamicProxy/Clients/IProxyHandler.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/DynamicProxy/Clients/ProxyHandler.cs](backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/DynamicProxy/Clients/ProxyHandler.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/DynamicProxy/Clients/ProxyHandlerCluster.cs](backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/DynamicProxy/Clients/ProxyHandlerCluster.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/DynamicProxy/ProxyManager.cs](backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/DynamicProxy/ProxyManager.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/DynamicProxy/UserProxyManager.cs](backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/DynamicProxy/UserProxyManager.cs)
- [backend-src/UZonMailUtils/Http/Request/FluentHttpRequest.cs](backend-src/UZonMailUtils/Http/Request/FluentHttpRequest.cs)

</details>



## Purpose and Scope

The Proxy Management System provides dynamic IP rotation capabilities for email sending operations in UZonMail. This system manages proxy servers, performs health checks, implements load balancing, and provides seamless integration with the email sending pipeline to avoid IP-based rate limiting and improve delivery success rates.

For information about email sending configuration and SMTP account management, see [Email Account Management](#5.1). For details about the sending pipeline integration, see [Sending Pipeline and Processing](#5.2).

## System Architecture

The proxy management system follows a hierarchical architecture with multiple layers of abstraction:

```mermaid
graph TB
    subgraph "Proxy Management Hierarchy"
        PM[ProxyManager] --> UPM[UserProxyManager]
        UPM --> IPH[IProxyHandler]
        IPH --> PH[ProxyHandler]
        IPH --> PHC[ProxyHandlerCluster]
    end
    
    subgraph "External Dependencies"
        DB[(Database)] --> PG[ProxyGetter]
        PF[IProxyFactory] --> IPH
        PT[IProxyTester] --> PH
        SS[SettingsService] --> PM
    end
    
    subgraph "Client Integration"
        SC[SendingContext] --> PM
        MC[MailKit.ProxyClient] --> PCA[ProxyClientAdapter]
        PCA --> IPH
    end
    
    PM --> DB
    PM --> SS
    UPM --> PG
    PH --> PT
    PH --> MC
    PHC --> PH
```

**Sources:** [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/DynamicProxy/ProxyManager.cs:1-136](), [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/DynamicProxy/UserProxyManager.cs:1-132](), [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/DynamicProxy/Clients/IProxyHandler.cs:1-51]()

## Core Components

### ProxyManager

The `ProxyManager` is the top-level singleton service that coordinates proxy management across all users:

| Method | Purpose |
|--------|---------|
| `UpdateUserProxies()` | Refreshes proxy configurations for a specific user |
| `GetProxyHandler()` | Returns appropriate proxy handler based on sending context |
| `DisposeHandlerAuto()` | Automatic cleanup of inactive proxy handlers |

```mermaid
graph LR
    subgraph "ProxyManager Core Methods"
        UUP[UpdateUserProxies] --> UPM[UserProxyManager]
        GPH[GetProxyHandler] --> SC[SendingContext]
        DHA[DisposeHandlerAuto] --> Timer[Timer]
    end
    
    subgraph "User Management"
        UPM --> Cache[ConcurrentDictionary]
        Cache --> UPM1[UserProxyManager_1]
        Cache --> UPM2[UserProxyManager_2]
        Cache --> UPMn[UserProxyManager_n]
    end
    
    GPH --> UPM1
    Timer --> UPM1
    Timer --> UPM2
    Timer --> UPMn
```

**Sources:** [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/DynamicProxy/ProxyManager.cs:15-136]()

### UserProxyManager

The `UserProxyManager` handles proxy operations for individual users:

| Property/Method | Description |
|-----------------|-------------|
| `_proxyHandlers` | `ConcurrentDictionary<string, IProxyHandler>` storing active handlers |
| `UpdateProxies()` | Synchronizes proxy handlers with database |
| `RandomProxyHandler()` | Selects random proxy based on matching criteria |
| `GetProxyHandler()` | Returns specific proxy handler by ID |

```mermaid
graph TB
    subgraph "UserProxyManager Operations"
        UP[UpdateProxies] --> PG[ProxyGetter]
        UP --> PF[ProxyFactory]
        UP --> Cache[Handler_Cache]
        
        RPH[RandomProxyHandler] --> Filter[Filter_Available]
        Filter --> Match[Match_Regex]
        Match --> Limit[Check_Limits]
        Limit --> Random[Random_Selection]
        
        GPH[GetProxyHandler] --> Cache
    end
    
    PG --> Database[(Database)]
    PF --> IProxyHandler[IProxyHandler]
    Cache --> IProxyHandler
    Random --> IProxyHandler
```

**Sources:** [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/DynamicProxy/UserProxyManager.cs:16-132]()

### Proxy Handler Interface

The `IProxyHandler` interface defines the contract for all proxy implementations:

```mermaid
graph LR
    subgraph "IProxyHandler Interface"
        Props[Properties] --> ID[Id]
        Props --> PE[ProxyInfo]
        
        Methods[Methods] --> IE[IsEnable]
        Methods --> MH[MarkHealthless]
        Methods --> IM[IsMatch]
        Methods --> GPC[GetProxyClientAsync]
        Methods --> Update[Update]
    end
    
    subgraph "Implementations"
        PH[ProxyHandler] --> IProxyHandler
        PHC[ProxyHandlerCluster] --> IProxyHandler
    end
    
    IProxyHandler --> PH
    IProxyHandler --> PHC
```

**Sources:** [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/DynamicProxy/Clients/IProxyHandler.cs:8-51]()

## Proxy Handler Implementation

### Basic Proxy Handler

The `ProxyHandler` class provides core proxy functionality:

#### Health Checking System

```mermaid
graph TB
    subgraph "Health Check Process"
        AHC[AutoHealthCheck] --> Timer[Timer_30s]
        Timer --> HC[HealthCheck]
        HC --> VIQ[ValidIpQueries]
        VIQ --> Loop[Test_Each_Query]
        Loop --> Result[Update_isHealthy]
    end
    
    subgraph "Health Check Logic"
        Dynamic[IsDynamic] --> Count[healthCheckCount]
        Count --> Stop[Stop_If_Failed]
        Result --> Dynamic
    end
    
    subgraph "Proxy Testers"
        PT1[ProxyTester_1] --> Loop
        PT2[ProxyTester_2] --> Loop
        PTn[ProxyTester_n] --> Loop
    end
```

**Sources:** [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/DynamicProxy/Clients/ProxyHandler.cs:108-164]()

#### Protocol Support

The proxy handler supports multiple protocols through MailKit integration:

| Protocol | MailKit Client Class |
|----------|---------------------|
| `socks5` | `Socks5Client` |
| `http` | `HttpProxyClient` |
| `https` | `HttpsProxyClient` |
| `socks4` | `Socks4Client` |
| `socks4a` | `Socks4aClient` |

```mermaid
graph LR
    subgraph "Protocol Resolution"
        Schema[Schema] --> Switch[Switch_Statement]
        Switch --> S5[Socks5Client]
        Switch --> HTTP[HttpProxyClient]
        Switch --> HTTPS[HttpsProxyClient]
        Switch --> S4[Socks4Client]
        Switch --> S4A[Socks4aClient]
    end
    
    subgraph "Client Creation"
        S5 --> NC[NetworkCredential]
        HTTP --> NC
        HTTPS --> NC
        S4 --> NC
        S4A --> NC
        NC --> PCA[ProxyClientAdapter]
    end
```

**Sources:** [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/DynamicProxy/Clients/ProxyHandler.cs:230-255]()

### Dynamic Proxy Clusters

The `ProxyHandlerCluster` extends `ProxyHandler` for managing dynamic proxy pools:

```mermaid
graph TB
    subgraph "ProxyHandlerCluster Behavior"
        GPC[GetProxyClientAsync] --> DH[DisposeHandler]
        DH --> Count[Check_Handler_Count]
        Count --> Update[UpdateProxyHandlers]
        Update --> GPS[GetProxyHandlersAsync]
        GPS --> Random[Random_Selection]
        Random --> Delegate[Delegate_To_Handler]
    end
    
    subgraph "Handler Management"
        UPH[UpdateProxyHandlers] --> Handlers[ConcurrentDictionary]
        Handlers --> Exist[Check_Existing]
        Exist --> UpdateInfo[Update_Info]
        Exist --> AddNew[Add_New]
    end
    
    subgraph "Overrides"
        IE[IsEnable] --> True[Always_True]
        HC[HealthCheck] --> True2[Always_True]
        AHC[AutoHealthCheck] --> NoOp[No_Operation]
    end
```

**Sources:** [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/DynamicProxy/Clients/ProxyHandlerCluster.cs:15-126]()

## Usage and Integration

### Email Sending Integration

The proxy system integrates with the email sending pipeline through the `SendingContext`:

```mermaid
graph LR
    subgraph "Sending Pipeline Integration"
        SC[SendingContext] --> PM[ProxyManager]
        PM --> GPH[GetProxyHandler]
        GPH --> EI[EmailItem]
        EI --> OutboxEmail[Outbox.Email]
        EI --> ProxyId[ProxyId]
        EI --> AvailableIds[AvailableProxyIds]
    end
    
    subgraph "Selection Logic"
        ProxyId --> Specific[Specific_Proxy]
        AvailableIds --> Random[Random_Selection]
        OutboxEmail --> MatchStr[Match_String]
        Settings[SendingSetting] --> Limits[Usage_Limits]
    end
    
    Specific --> ProxyHandler[ProxyHandler]
    Random --> ProxyHandler
    MatchStr --> ProxyHandler
    Limits --> ProxyHandler
```

**Sources:** [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/DynamicProxy/ProxyManager.cs:48-91]()

### Proxy Selection Algorithm

The system uses a sophisticated selection algorithm:

1. **Availability Check**: `IsEnable()` validates proxy health and database status
2. **Pattern Matching**: `IsMatch()` applies regex patterns to match outbox email addresses
3. **Usage Limiting**: Tracks usage count per match string to enforce rotation
4. **Random Selection**: Selects from available candidates to distribute load

```mermaid
graph TB
    subgraph "Selection Process"
        Start[Start_Selection] --> Available[Filter_Available]
        Available --> Ranges[Apply_Ranges]
        Ranges --> Enabled[Filter_Enabled]
        Enabled --> Match[Apply_Match_Regex]
        Match --> Count[Check_Usage_Count]
        Count --> Random[Random_Selection]
        Random --> Handler[Return_Handler]
    end
    
    subgraph "Filtering Criteria"
        IsEnable[IsEnable] --> Health[Health_Check]
        IsEnable --> Active[ProxyInfo.IsActive]
        IsMatch[IsMatch] --> Regex[Match_Regex]
        IsMatch --> Limit[Usage_Limit]
    end
    
    Available --> IsEnable
    Match --> IsMatch
```

**Sources:** [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/DynamicProxy/UserProxyManager.cs:83-111](), [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/DynamicProxy/Clients/ProxyHandler.cs:199-214]()

## Configuration and Settings

### Proxy Configuration

Proxy configuration is managed through the database `Proxy` entity and user settings:

| Setting | Purpose |
|---------|---------|
| `Url` | Full proxy URL with credentials |
| `IsActive` | Enable/disable proxy |
| `MatchRegex` | Pattern for matching usage scenarios |
| `ChangeIpAfterEmailCount` | Usage limit before IP rotation |

### Dynamic Proxy Management

The system supports dynamic proxies that automatically expire:

```mermaid
graph LR
    subgraph "Dynamic Proxy Logic"
        ED[ExpireDate] --> Check[Check_Expiration]
        Check --> Dynamic[IsDynamic]
        Dynamic --> Health[Health_Check_Limit]
        Health --> Stop[Auto_Stop_Testing]
    end
    
    subgraph "Expiration Behavior"
        Minutes[30_Minutes] --> Threshold[Expiration_Threshold]
        Threshold --> Dynamic
        Failed[Failed_Health_Check] --> Counter[healthCheckCount]
        Counter --> Stop
    end
```

**Sources:** [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/DynamicProxy/Clients/ProxyHandler.cs:87-164]()

## Error Handling and Monitoring

### Health Monitoring

The system implements comprehensive health monitoring:

- **Automatic Testing**: 30-second intervals for health checks
- **Proxy Testers**: Multiple IP detection services for validation
- **Dynamic Disabling**: Automatic disabling of failed proxies
- **Usage Tracking**: Concurrent dictionary for thread-safe usage counting

### Logging and Diagnostics

Key logging points include:

- Proxy health check results
- Handler creation and disposal events
- Selection algorithm decisions
- Protocol resolution failures

**Sources:** [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/DynamicProxy/Clients/ProxyHandler.cs:31-138](), [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/DynamicProxy/ProxyManager.cs:17-134]()

---

# Page: File and Attachment Management

# File and Attachment Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui-src/src/api/pro/objectReader.ts](ui-src/src/api/pro/objectReader.ts)
- [ui-src/src/api/sendingItem.ts](ui-src/src/api/sendingItem.ts)
- [ui-src/src/components/searchInput/SearchInput.vue](ui-src/src/components/searchInput/SearchInput.vue)
- [ui-src/src/utils/file.ts](ui-src/src/utils/file.ts)

</details>



This document covers UZonMail's file and attachment management system, including file selection, Excel processing, upload functionality, hash calculation, and file storage mechanisms. The system provides comprehensive file handling capabilities for both basic operations and email-specific attachment management.

For email template management and variable processing, see [5.2](#5.2). For email account configuration and SMTP settings, see [5.1](#5.1).

## System Overview

UZonMail's file management system is built around a centralized utility module that handles file operations across the application. The system supports various file types, with specialized processing for Excel files used in email list management, and provides both basic and professional-level file handling capabilities.

## File Selection and Reading Architecture

```mermaid
graph TD
    UserAction[User File Selection] --> selectFile["selectFile()"]
    selectFile --> FileInput["HTML Input Element"]
    FileInput --> FileReader["FileReader API"]
    FileReader --> BufferOutput["ArrayBuffer Result"]
    
    BufferOutput --> openFileSelector["openFileSelector()"]
    BufferOutput --> readExcelCore["readExcelCore()"]
    BufferOutput --> fileSha256["fileSha256()"]
    
    openFileSelector --> GenericFileHandler["Generic File Processing"]
    readExcelCore --> ExcelProcessor["Excel Workbook Processing"]
    fileSha256 --> HashCalculation["SHA256 Hash Calculation"]
    
    GenericFileHandler --> bufferToBlob["bufferToBlob()"]
    GenericFileHandler --> bufferToBase64Png["bufferToBase64Png()"]
    
    ExcelProcessor --> XLSX["XLSX Library"]
    HashCalculation --> CryptoJS["CryptoJS Library"]
```

The file selection system provides a promise-based interface for file operations. The `selectFile` function creates a temporary HTML input element and uses the FileReader API to convert selected files into ArrayBuffer format for processing.

**Sources:** [ui-src/src/utils/file.ts:23-84]()

## Excel Processing Pipeline

```mermaid
graph LR
    subgraph "Reading Pipeline"
        ExcelFile["Excel File"] --> readExcelCore["readExcelCore()"]
        readExcelCore --> SheetSelection["Sheet Selection Dialog"]
        SheetSelection --> XLSXRead["XLSX.read()"]
        XLSXRead --> DataExtraction["sheet_to_json()"]
    end
    
    subgraph "Data Processing"
        DataExtraction --> NumberFormat["Number Formatting"]
        NumberFormat --> ColumnMapping["Column Mapping"]
        ColumnMapping --> DataValidation["Data Validation"]
        DataValidation --> RowFiltering["Row Filtering"]
    end
    
    subgraph "Writing Pipeline"
        ProcessedData["Processed Data"] --> writeExcel["writeExcel()"]
        writeExcel --> MapperValidation["Mapper Validation"]
        MapperValidation --> WorkbookCreation["XLSX.utils.book_new()"]
        WorkbookCreation --> SheetCreation["json_to_sheet()"]
        SheetCreation --> FileSave["saveFileSmart()"]
    end
    
    RowFiltering --> ProcessedData
```

The Excel processing system uses the XLSX library for reading and writing spreadsheet files. The `IExcelColumnMapper` interface defines field mappings between Excel columns and data objects, supporting format functions, validation, and filtering.

**Sources:** [ui-src/src/utils/file.ts:167-277](), [ui-src/src/utils/file.ts:285-370]()

## File Upload and Hash Calculation System

```mermaid
graph TD
    subgraph "Upload Preparation"
        FileSelection["File Selection"] --> fileSha256["fileSha256()"]
        fileSha256 --> CryptoJS["CryptoJS.algo.SHA256"]
        CryptoJS --> ChunkedReading["Chunked File Reading"]
        ChunkedReading --> ProgressCallback["Progress Callback"]
    end
    
    subgraph "Hash Calculation"
        ProgressCallback --> HashUpdate["hashObject.update()"]
        HashUpdate --> BatchProcessing["5MB Batch Processing"]
        BatchProcessing --> FinalHash["hashObject.finalize()"]
    end
    
    subgraph "Upload Metadata"
        FinalHash --> IObsUploadedResult["IObsUploadedResult"]
        IObsUploadedResult --> FileMetadata["File Metadata Storage"]
        FileMetadata --> IFileObject["IFileObject Interface"]
    end
    
    subgraph "Professional Features"
        IFileObject --> createObjectPersistentReader["createObjectPersistentReader()"]
        createObjectPersistentReader --> getObjectStream["getObjectStream()"]
    end
```

The hash calculation system processes files in 5MB chunks to handle large files efficiently. The `fileSha256` function provides progress callbacks and integrates with the upload metadata system for file tracking and deduplication.

**Sources:** [ui-src/src/utils/file.ts:429-495](), [ui-src/src/api/pro/objectReader.ts:8-23]()

## File Storage and Saving Architecture

```mermaid
graph LR
    subgraph "Save Interface"
        saveFileSmart["saveFileSmart()"] --> URLValidation["URL Validation"]
        URLValidation --> APISupport["Browser API Support Check"]
    end
    
    subgraph "Modern Browser Path"
        APISupport -->|"Has showSaveFilePicker"| saveByFileSystemAccess["saveByFileSystemAccess()"]
        saveByFileSystemAccess --> FileSystemAPI["File System Access API"]
        FileSystemAPI --> StreamingDownload["Streaming Download"]
        StreamingDownload --> ProgressTracking["Progress Tracking"]
    end
    
    subgraph "Legacy Browser Path"
        APISupport -->|"No showSaveFilePicker"| saveByUrl["saveByUrl()"]
        saveByUrl --> AnchorElement["HTML Anchor Element"]
        AnchorElement --> DirectDownload["Direct Download"]
    end
    
    subgraph "File Conversion"
        ContentInput["Content Input"] --> BlobCreation["Blob Creation"]
        BlobCreation --> ObjectURL["URL.createObjectURL()"]
        ObjectURL --> saveFileSmart
    end
```

The file saving system provides a unified interface that automatically selects the appropriate saving method based on browser capabilities. Modern browsers use the File System Access API for better user experience, while legacy browsers fall back to anchor-based downloads.

**Sources:** [ui-src/src/utils/file.ts:499-647]()

## Email Attachment Integration

| Component | Purpose | Key Interfaces |
|-----------|---------|----------------|
| `IObsUploadedFile` | Attachment file object | Extends `File` with upload metadata |
| `IFileObject` | Server-side file reference | Database file entity representation |
| `createObjectPersistentReader` | Persistent file access | Professional feature for file streaming |
| `getObjectStream` | File content retrieval | ArrayBuffer streaming interface |

The attachment system integrates with the email sending pipeline through the `IObsUploadedResult` interface, which tracks file metadata including SHA256 hashes for deduplication and file usage tracking.

**Sources:** [ui-src/src/utils/file.ts:375-406](), [ui-src/src/api/pro/objectReader.ts:8-23]()

## File Type Support and Conversion

```mermaid
graph TD
    subgraph "Input Types"
        FileInput["File Object"] --> FileReader["FileReader API"]
        ArrayBufferInput["ArrayBuffer"] --> DirectProcessing["Direct Processing"]
        StringInput["String Content"] --> BlobConversion["Blob Conversion"]
    end
    
    subgraph "Conversion Functions"
        FileReader --> bufferToBlob["bufferToBlob()"]
        FileReader --> bufferToBase64Png["bufferToBase64Png()"]
        DirectProcessing --> ExcelProcessing["Excel Processing"]
        BlobConversion --> ObjectURL["URL.createObjectURL()"]
    end
    
    subgraph "Output Formats"
        bufferToBlob --> BlobOutput["Blob Object"]
        bufferToBase64Png --> Base64Output["Base64 Image Data"]
        ExcelProcessing --> JSONOutput["JSON Data"]
        ObjectURL --> DownloadURL["Download URL"]
    end
    
    subgraph "Specialized Processing"
        ExcelProcessing --> IExcelColumnMapper["Column Mapping"]
        IExcelColumnMapper --> ValidationLogic["Data Validation"]
        ValidationLogic --> FilterLogic["Row Filtering"]
    end
```

The system supports multiple file type conversions and provides specialized processing for Excel files with configurable column mapping, data validation, and filtering capabilities.

**Sources:** [ui-src/src/utils/file.ts:102-119](), [ui-src/src/utils/file.ts:127-146]()

## Professional File Management Features

The professional version extends the basic file management with additional capabilities for enterprise use:

| Feature | Function | Purpose |
|---------|----------|---------|
| Persistent Readers | `createObjectPersistentReader` | Long-term file access tokens |
| Streaming Access | `getObjectStream` | Efficient large file handling |
| Usage Tracking | `fileUsageId` parameter | File reference counting |
| Advanced Metadata | `IFileObject` interface | Comprehensive file information |

These features enable advanced scenarios like file sharing, large attachment handling, and usage analytics in professional deployments.

**Sources:** [ui-src/src/api/pro/objectReader.ts:8-23]()

## Error Handling and Validation

The file management system includes comprehensive error handling for common scenarios:

- File selection cancellation detection
- Invalid file format handling
- Network interruption during upload/download
- Browser compatibility fallbacks
- Data validation failures in Excel processing

The system uses promise-based error handling with user-friendly error messages and automatic cleanup of temporary resources.

**Sources:** [ui-src/src/utils/file.ts:36-43](), [ui-src/src/utils/file.ts:637-646]()

---

# Page: System Configuration

# System Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui-src/src/api/appSetting.ts](ui-src/src/api/appSetting.ts)
- [ui-src/src/api/notificationSetting.ts](ui-src/src/api/notificationSetting.ts)
- [ui-src/src/api/pro/departmentSetting.ts](ui-src/src/api/pro/departmentSetting.ts)
- [ui-src/src/api/pro/emailTracker.ts](ui-src/src/api/pro/emailTracker.ts)
- [ui-src/src/compositions/permission.ts](ui-src/src/compositions/permission.ts)
- [ui-src/src/pages/systemSetting/basicSetting/BasicSettings.vue](ui-src/src/pages/systemSetting/basicSetting/BasicSettings.vue)
- [ui-src/src/pages/systemSetting/basicSetting/expansionItems/EmailTrackingSetting.vue](ui-src/src/pages/systemSetting/basicSetting/expansionItems/EmailTrackingSetting.vue)
- [ui-src/src/pages/systemSetting/basicSetting/expansionItems/NotifySetting.vue](ui-src/src/pages/systemSetting/basicSetting/expansionItems/NotifySetting.vue)
- [ui-src/src/pages/systemSetting/basicSetting/expansionItems/SendSetting.vue](ui-src/src/pages/systemSetting/basicSetting/expansionItems/SendSetting.vue)
- [ui-src/src/pages/systemSetting/basicSetting/expansionItems/UnsubscribeSetting.vue](ui-src/src/pages/systemSetting/basicSetting/expansionItems/UnsubscribeSetting.vue)

</details>



This document covers the system configuration management in UZonMail, including the hierarchical settings system, configuration UI components, and permission-based access control. The system supports three levels of configuration (System, Organization, User) with override capabilities, and includes settings for email sending, notifications, tracking, and administrative functions.

For information about email account management and SMTP configuration, see [Email Account Management](#5.1). For build and deployment configuration, see [Build and Deployment](#7).

## Configuration Hierarchy

UZonMail implements a three-tier configuration system where settings can be defined at different levels with inheritance and override capabilities:

```mermaid
graph TB
    subgraph "Configuration Levels"
        System["System Level<br/>(AppSettingType.System = 1)"]
        Organization["Organization Level<br/>(AppSettingType.Organization = 2)"]
        User["User Level<br/>(AppSettingType.User = 4)"]
    end
    
    subgraph "Permission Requirements"
        SuperAdmin["Super Admin<br/>hasPermission('*')"]
        OrgAdmin["Organization Admin<br/>hasPermission('organizationAdmin')"]
        RegularUser["Regular User<br/>Default Access"]
    end
    
    subgraph "Override Hierarchy"
        SystemSettings["System Settings<br/>Base Configuration"]
        OrgSettings["Organization Settings<br/>Override System"]
        UserSettings["User Settings<br/>Override Organization"]
    end
    
    SuperAdmin --> System
    OrgAdmin --> Organization
    RegularUser --> User
    
    System --> SystemSettings
    Organization --> OrgSettings
    User --> UserSettings
    
    SystemSettings --> OrgSettings
    OrgSettings --> UserSettings
```

The configuration system follows a hierarchical override pattern where user settings take precedence over organization settings, which in turn override system settings.

**Sources:** [ui-src/src/pages/systemSetting/basicSetting/BasicSettings.vue:27-48](), [ui-src/src/compositions/permission.ts:6-47](), [ui-src/src/api/appSetting.ts:7-11]()

## Setting Types and Components

The system configuration is organized into several functional areas, each managed by dedicated UI components:

### Core Setting Components

```mermaid
graph TB
    subgraph "BasicSettings.vue"
        MainContainer["BasicSettings<br/>Main Container"]
        SettingTabs["UTabs<br/>System/Organization/User"]
    end
    
    subgraph "Configuration Components"
        SendSetting["SendSetting.vue<br/>ISendingSetting"]
        NotifySetting["NotifySetting.vue<br/>INotificationSettings"]
        EmailTrackingSetting["EmailTrackingSetting.vue<br/>IEmailTrackingSetting"]
        UnsubscribeSetting["UnsubscribeSetting.vue<br/>IUnsubscribeSettings"]
    end
    
    subgraph "Setting Properties"
        SendProps["maxSendCountPerEmailDay<br/>maxSendingBatchSize<br/>minOutboxCooldownSecond<br/>maxOutboxCooldownSecond<br/>minInboxCooldownHours<br/>replyToEmails<br/>changeIpAfterEmailCount"]
        NotifyProps["email<br/>smtpHost<br/>smtpPort<br/>password<br/>isValid"]
        TrackingProps["enableEmailTracker"]
        UnsubscribeProps["enable<br/>type<br/>externalUrl"]
    end
    
    MainContainer --> SettingTabs
    MainContainer --> SendSetting
    MainContainer --> NotifySetting
    MainContainer --> EmailTrackingSetting
    MainContainer --> UnsubscribeSetting
    
    SendSetting --> SendProps
    NotifySetting --> NotifyProps
    EmailTrackingSetting --> TrackingProps
    UnsubscribeSetting --> UnsubscribeProps
```

**Sources:** [ui-src/src/pages/systemSetting/basicSetting/BasicSettings.vue:5-11](), [ui-src/src/pages/systemSetting/basicSetting/expansionItems/SendSetting.vue:79-88](), [ui-src/src/api/notificationSetting.ts:4-10]()

### Send Settings Configuration

The `SendSetting` component manages email sending parameters and rate limiting:

| Setting | Type | Description | Default |
|---------|------|-------------|---------|
| `maxSendCountPerEmailDay` | number | Maximum emails per outbox per day | 0 (unlimited) |
| `maxSendingBatchSize` | number | Maximum recipients per batch | 20 |
| `minOutboxCooldownSecond` | number | Minimum interval between sends | 5 |
| `maxOutboxCooldownSecond` | number | Maximum interval between sends | 10 |
| `minInboxCooldownHours` | number | Minimum interval between inbox receives | 0 |
| `replyToEmails` | string | Reply-to email addresses | "" |
| `changeIpAfterEmailCount` | number | Emails per proxy per outbox | 0 |

The component implements automatic saving using reactive `watch` with debouncing for real-time configuration updates.

**Sources:** [ui-src/src/pages/systemSetting/basicSetting/expansionItems/SendSetting.vue:5-41](), [ui-src/src/api/appSetting.ts:104-113]()

### Notification Settings

The `NotifySetting` component handles SMTP configuration for system notifications:

```mermaid
graph TB
    subgraph "NotifySetting Component"
        AdminSection["Super Admin Section<br/>SMTP Configuration"]
        UserSection["User Section<br/>Notification Recipients"]
        ValidationBtn["Validation Button<br/>onValidateNotificationEmail"]
    end
    
    subgraph "SMTP Configuration"
        EmailField["settings.email"]
        SmtpHost["settings.smtpHost"]
        SmtpPort["settings.smtpPort"]
        Password["settings.password"]
        IsValid["settings.isValid"]
    end
    
    subgraph "API Calls"
        GetSettings["getSmtpNotificationSetting"]
        UpdateSettings["updateSmtpNotificationSetting"]
        UserSettings["getUserSetting/updateUserSettingString"]
    end
    
    AdminSection --> EmailField
    AdminSection --> SmtpHost
    AdminSection --> SmtpPort
    AdminSection --> Password
    AdminSection --> IsValid
    
    ValidationBtn --> UpdateSettings
    UserSection --> UserSettings
    GetSettings --> AdminSection
```

**Sources:** [ui-src/src/pages/systemSetting/basicSetting/expansionItems/NotifySetting.vue:74-80](), [ui-src/src/api/notificationSetting.ts:4-39]()

## API Structure and Configuration Management

The configuration system uses a layered API structure with different endpoints for various setting types:

### Core Configuration API

```mermaid
graph TB
    subgraph "appSetting.ts API"
        AppSettingType["AppSettingType enum<br/>System=1, Organization=2, User=4"]
        GenericAPIs["updateSystemSettingString<br/>updateSystemSettingBoolean<br/>updateSystemSettingJson<br/>getSystemSetting"]
        SendingAPIs["getSendingSetting<br/>updateSendingSetting"]
    end
    
    subgraph "Specialized APIs"
        NotificationAPI["notificationSetting.ts<br/>getSmtpNotificationSetting<br/>updateSmtpNotificationSetting"]
        EmailTrackerAPI["emailTracker.ts<br/>getEmailTrackingSetting<br/>updateEmailTrackingSetting"]
        UnsubscribeAPI["unsubscribe.ts<br/>getUnsubscribeSettings<br/>updateUnsubscribeSettings"]
    end
    
    subgraph "Pro Plugin APIs"
        DepartmentAPI["departmentSetting.ts<br/>getCurrentDepartmentSetting<br/>updateDepartmentSetting"]
    end
    
    AppSettingType --> GenericAPIs
    AppSettingType --> SendingAPIs
    AppSettingType --> NotificationAPI
    AppSettingType --> EmailTrackerAPI
    AppSettingType --> UnsubscribeAPI
    
    DepartmentAPI --> SendingAPIs
```

**Sources:** [ui-src/src/api/appSetting.ts:7-140](), [ui-src/src/api/notificationSetting.ts:17-39](), [ui-src/src/api/pro/departmentSetting.ts:9-22]()

### Configuration Data Flow

The configuration system implements a reactive data flow with automatic saving and validation:

```mermaid
graph TB
    subgraph "UI Components"
        ExpansionItem["q-expansion-item<br/>@before-show=onBeforeShow"]
        InputFields["q-input fields<br/>:debounce=500"]
        Watchers["Vue watch<br/>deep: true"]
    end
    
    subgraph "State Management"
        ReactiveRefs["Reactive refs<br/>settings objects"]
        UpdateSignal["updateSettingSignal<br/>prevent loops"]
    end
    
    subgraph "API Layer"
        GetAPI["GET /api/setting<br/>Load current values"]
        UpdateAPI["PUT /api/setting<br/>Save changes"]
        ValidationAPI["Validation endpoints<br/>Test configuration"]
    end
    
    subgraph "Backend Processing"
        SettingStorage["Database storage<br/>Setting hierarchy"]
        SettingApplication["Runtime application<br/>Active configuration"]
    end
    
    ExpansionItem --> GetAPI
    GetAPI --> ReactiveRefs
    ReactiveRefs --> InputFields
    InputFields --> Watchers
    Watchers --> UpdateSignal
    UpdateSignal --> UpdateAPI
    UpdateAPI --> SettingStorage
    SettingStorage --> SettingApplication
```

**Sources:** [ui-src/src/pages/systemSetting/basicSetting/expansionItems/SendSetting.vue:89-121](), [ui-src/src/pages/systemSetting/basicSetting/expansionItems/NotifySetting.vue:96-112]()

## Permission System and Access Control

The configuration system implements role-based access control with different permission levels:

### Permission Hierarchy

| Role | Permission | Access Level |
|------|------------|-------------|
| Super Admin | `hasPermission('*')` | All setting types |
| Organization Admin | `hasPermission('organizationAdmin')` | Organization + User |
| Regular User | Default | User only |
| Enterprise User | `hasPermission('enterprise')` | Enhanced features |

### Permission Implementation

```mermaid
graph TB
    subgraph "Permission Composition"
        usePermission["usePermission()<br/>composable"]
        UserInfoStore["useUserInfoStore<br/>permission state"]
    end
    
    subgraph "Permission Checks"
        IsSuperAdmin["isSuperAdmin<br/>hasPermission('*')"]
        IsOrgAdmin["isOrganizationAdmin<br/>hasPermission('organizationAdmin')"]
        HasEnterprise["hasEnterpriseAccess<br/>hasPermission('enterprise')"]
    end
    
    subgraph "UI Conditionals"
        SettingTabs["showSettingTabs<br/>v-if conditions"]
        FeatureAccess["Component visibility<br/>v-if=isEnterpriseUser"]
    end
    
    subgraph "Setting Type Access"
        SystemAccess["System settings<br/>isSuperAdmin only"]
        OrgAccess["Organization settings<br/>isOrganizationAdmin"]
        UserAccess["User settings<br/>all users"]
    end
    
    usePermission --> IsSuperAdmin
    usePermission --> IsOrgAdmin
    usePermission --> HasEnterprise
    UserInfoStore --> usePermission
    
    IsSuperAdmin --> SystemAccess
    IsOrgAdmin --> OrgAccess
    HasEnterprise --> FeatureAccess
    
    SystemAccess --> SettingTabs
    OrgAccess --> SettingTabs
    UserAccess --> SettingTabs
```

**Sources:** [ui-src/src/compositions/permission.ts:6-47](), [ui-src/src/pages/systemSetting/basicSetting/BasicSettings.vue:23-68]()

## Configuration Storage and Data Models

The system uses TypeScript interfaces to define configuration data structures:

### Primary Configuration Interfaces

```typescript
// Core sending configuration
interface ISendingSetting {
  userId: string,
  maxSendCountPerEmailDay: number,
  minOutboxCooldownSecond: number,
  maxOutboxCooldownSecond: number,
  maxSendingBatchSize: number,
  minInboxCooldownHours: number,
  replyToEmails?: string,
  changeIpAfterEmailCount: number
}

// Notification configuration
interface INotificationSettings {
  email: string,
  smtpHost: string,
  smtpPort: number,
  password: string,
  isValid: boolean
}

// Email tracking configuration
interface IEmailTrackingSetting {
  enableEmailTracker: boolean
}
```

### Configuration Persistence

The system implements automatic configuration persistence with the following patterns:

- **Debounced Updates**: UI changes are debounced (500ms) to prevent excessive API calls
- **Reactive Watching**: Vue `watch` with `deep: true` for nested object changes
- **Update Signals**: Prevent infinite loops during data loading with `updateSettingSignal` flags
- **Validation**: Settings validation before persistence (e.g., SMTP credentials)

**Sources:** [ui-src/src/api/appSetting.ts:104-139](), [ui-src/src/api/notificationSetting.ts:4-39](), [ui-src/src/pages/systemSetting/basicSetting/expansionItems/SendSetting.vue:106-121]()

## Enterprise Features and Extensions

The system includes enterprise-specific configuration options available to users with appropriate permissions:

### Enterprise Configuration Components

- **Email Tracking Settings**: `EmailTrackingSetting.vue` for tracking email open rates
- **Unsubscribe Management**: `UnsubscribeSetting.vue` for managing unsubscribe workflows
- **Department Settings**: `departmentSetting.ts` for department-level configuration overrides

These components are conditionally rendered based on user permissions and plugin availability.

**Sources:** [ui-src/src/pages/systemSetting/basicSetting/BasicSettings.vue:8-9](), [ui-src/src/pages/systemSetting/basicSetting/expansionItems/EmailTrackingSetting.vue:1-94](), [ui-src/src/api/pro/departmentSetting.ts:1-23]()

---

# Page: Build and Deployment

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/.vuepress/public/assets/docker/app.config.json](docs/docs/.vuepress/public/assets/docker/app.config.json)
- [docs/docs/.vuepress/public/assets/docker/appsettings.Production.json](docs/docs/.vuepress/public/assets/docker/appsettings.Production.json)
- [docs/docs/guide/installation/docker.md](docs/docs/guide/installation/docker.md)
- [docs/docs/guide/setup/README.md](docs/docs/guide/setup/README.md)
- [scripts/build-all.ps1](scripts/build-all.ps1)
- [scripts/build-core.ps1](scripts/build-core.ps1)
- [scripts/docker-compose.yml](scripts/docker-compose.yml)

</details>



This document describes the build process and deployment methods for the UZonMail system. It covers the PowerShell build scripts, Docker containerization, and production deployment configurations.

For information about system configuration after deployment, see [System Configuration](#6). For details about the backend service architecture, see [Backend Services](#3).

## Build Process Overview

The UZonMail build system uses PowerShell scripts to compile multiple platform targets and create deployable packages. The primary build script handles frontend compilation, backend service compilation, plugin building, and optional desktop application packaging.

### Build Architecture

```mermaid
graph TD
    BuildCore["build-core.ps1<br/>Main Build Script"]
    BuildAll["build-all.ps1<br/>Multi-Platform Builder"]
    
    subgraph "Environment Check"
        CheckYarn["yarn command check"]
        CheckNode["node command check"] 
        CheckDotnet["dotnet command check"]
        Check7z["7z.exe command check"]
    end
    
    subgraph "Frontend Build"
        UISource["ui-src/<br/>Vue.js Application"]
        YarnInstall["yarn install"]
        YarnBuild["yarn build"]
        DistSPA["dist/spa/<br/>Built Frontend"]
    end
    
    subgraph "Backend Build"
        ServiceSrc["backend-src/UZonMailService"]
        DotnetPublish["dotnet publish"]
        ServiceDest["build/service-{platform}"]
        
        CorePlugin["UZonMailCorePlugin"]
        ProPlugin["UZonMailProPlugin"]
        PluginsDest["Plugins/ directory"]
    end
    
    subgraph "Desktop Build"
        DesktopSrc["backend-src/UzonMailDesktop"]
        DesktopDest["build/desktop/"]
        ServiceIntegration["Embedded Service"]
    end
    
    subgraph "Packaging"
        SevenZip["7z archive creation"]
        ZipOutput["uzonmail-{type}-{platform}-{version}.zip"]
        DockerImage["gmxgalens/uzon-mail:latest"]
    end
    
    BuildCore --> CheckYarn
    BuildCore --> CheckNode
    BuildCore --> CheckDotnet
    BuildCore --> Check7z
    
    BuildCore --> UISource
    UISource --> YarnInstall
    YarnInstall --> YarnBuild
    YarnBuild --> DistSPA
    
    BuildCore --> ServiceSrc
    ServiceSrc --> DotnetPublish
    DotnetPublish --> ServiceDest
    
    BuildCore --> CorePlugin
    BuildCore --> ProPlugin
    CorePlugin --> PluginsDest
    ProPlugin --> PluginsDest
    
    BuildCore --> DesktopSrc
    DesktopSrc --> DesktopDest
    ServiceDest --> ServiceIntegration
    ServiceIntegration --> DesktopDest
    
    ServiceDest --> SevenZip
    DesktopDest --> SevenZip
    SevenZip --> ZipOutput
    
    ServiceDest --> DockerImage
```

**Sources:** [scripts/build-core.ps1:1-394]()

### Build Script Parameters

The main build script accepts several parameters to control the build process:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `platform` | string | "win" | Target platform (win/linux) |
| `desktop` | bool | false | Include desktop application |
| `rebuildFrontend` | bool | true | Rebuild frontend assets |
| `docker` | bool | false | Build Docker images |

**Sources:** [scripts/build-core.ps1:4-9]()

## Build Environment Requirements

### Required Tools

The build process requires the following tools to be available in the system PATH:

```mermaid
graph LR
    subgraph "Development Tools"
        Yarn["yarn<br/>Package Manager"]
        Node["node<br/>JavaScript Runtime"]
        Dotnet["dotnet<br/>.NET CLI"]
        SevenZip["7z.exe<br/>Archive Tool"]
        Git["git<br/>Version Control"]
    end
    
    subgraph "Build Process"
        EnvCheck["Environment Check<br/>Lines 27-60"]
        FrontendBuild["Frontend Build<br/>Lines 98-119"]
        BackendBuild["Backend Build<br/>Lines 122-149"]
        Packaging["Archive Creation<br/>Lines 337-355"]
    end
    
    Yarn --> FrontendBuild
    Node --> FrontendBuild
    Dotnet --> BackendBuild
    SevenZip --> Packaging
    Git --> EnvCheck
```

**Sources:** [scripts/build-core.ps1:27-60]()

### Environment Validation

The build script performs comprehensive environment validation before proceeding:

- **Yarn Check:** Verifies `yarn` command availability for frontend package management
- **Node.js Check:** Ensures Node.js runtime is installed for frontend compilation
- **.NET CLI Check:** Validates `dotnet` command for backend compilation
- **7-Zip Check:** Confirms 7z.exe availability for archive creation
- **Git Repository Check:** Validates script execution within the UZonMail repository

**Sources:** [scripts/build-core.ps1:27-87]()

## Frontend Build Process

The frontend build process handles Vue.js application compilation and asset preparation:

### Frontend Build Steps

```mermaid
graph TD
    RebuildCheck["rebuildFrontend parameter check"]
    NodeModules["Check node_modules existence"]
    YarnInstall["yarn install<br/>Dependency installation"]
    YarnBuild["yarn build<br/>Production build"]
    DistOutput["dist/spa/ output"]
    WwwrootCopy["Copy to wwwroot/<br/>Lines 276-281"]
    
    RebuildCheck -->|true| NodeModules
    NodeModules -->|missing| YarnInstall
    NodeModules -->|exists| YarnBuild
    YarnInstall --> YarnBuild
    YarnBuild --> DistOutput
    DistOutput --> WwwrootCopy
```

**Sources:** [scripts/build-core.ps1:98-119](), [scripts/build-core.ps1:276-281]()

The frontend build process:
1. Checks if `rebuildFrontend` parameter is enabled
2. Navigates to `ui-src` directory
3. Installs dependencies if `node_modules` doesn't exist
4. Executes `yarn build` to create production assets
5. Copies built assets to the service `wwwroot` directory

## Backend Build Process

The backend compilation involves multiple components built in sequence:

### Backend Build Architecture

```mermaid
graph TD
    subgraph "Main Service"
        ServiceSrc["UZonMailService<br/>backend-src/UZonMailService"]
        ServiceBuild["dotnet publish<br/>Lines 127-136"]
        ServiceDest["build/service-{platform}"]
        
        DirectorySetup["Directory Creation<br/>public, wwwroot, Plugins, Assembly"]
        QuartzCopy["Quartz DB Copy<br/>Lines 147-148"]
    end
    
    subgraph "Core Plugin"
        CorePluginSrc["UZonMailCorePlugin<br/>backend-src/Plugins/UZonMailCorePlugin"]
        CorePluginBuild["dotnet publish<br/>Lines 215-216"]
        CorePluginDest["Plugins/UZonMailCorePlugin/"]
        
        CoreAssembly["Assembly Management<br/>Copy-Assembly function"]
        CoreAssets["Assets Copy<br/>data directory"]
    end
    
    subgraph "Pro Plugin"
        ProPluginSrc["UZonMailProPlugin<br/>../UZonMailProPlugins/UZonMailProPlugin"]
        ProPluginBuild["dotnet publish<br/>Lines 254-255"]
        ProPluginDest["Plugins/UZonMailProPlugin/"]
        
        ProAssembly["Assembly Management"]
        ProAssets["Assets Copy<br/>Scripts directory"]
    end
    
    ServiceSrc --> ServiceBuild
    ServiceBuild --> ServiceDest
    ServiceDest --> DirectorySetup
    DirectorySetup --> QuartzCopy
    
    CorePluginSrc --> CorePluginBuild
    CorePluginBuild --> CorePluginDest
    CorePluginDest --> CoreAssembly
    CoreAssembly --> CoreAssets
    
    ProPluginSrc --> ProPluginBuild
    ProPluginBuild --> ProPluginDest
    ProPluginDest --> ProAssembly
    ProAssembly --> ProAssets
```

**Sources:** [scripts/build-core.ps1:122-273]()

### Assembly Management

The build process includes sophisticated assembly management through the `Copy-Assembly` function:

```mermaid
graph LR
    MainDlls["Main Service DLLs<br/>build/service-{platform}/*.dll"]
    PluginDlls["Plugin DLLs<br/>Plugin output/*.dll"]
    Compare["Compare-Object<br/>Lines 183-184"]
    FilterDups["Filter Duplicates<br/>Exclude Plugin.* files"]
    AssemblyDir["Assembly/ directory<br/>Lines 185-191"]
    
    MainDlls --> Compare
    PluginDlls --> Compare
    Compare --> FilterDups
    FilterDups --> AssemblyDir
```

**Sources:** [scripts/build-core.ps1:171-192]()

The assembly management process:
1. Compares DLL files between main service and plugin outputs
2. Identifies unique dependencies not present in main service
3. Excludes plugin-specific DLLs (files matching "Plugin.*" pattern)
4. Copies unique assemblies to the `Assembly/` directory

## Desktop Application Build

The desktop build process creates a WPF application that embeds the web service:

### Desktop Build Process

```mermaid
graph TD
    DesktopCheck["desktop parameter check"]
    DesktopSrc["UzonMailDesktop<br/>backend-src/UzonMailDesktop"]
    DesktopPublish["dotnet publish<br/>Lines 308-309"]
    DesktopDest["build/desktop/"]
    
    ServiceIntegration["Service Integration<br/>Lines 316-318"]
    ServiceCopy["Copy service files<br/>to desktop/service/"]
    
    VersionRead["Read Desktop Version<br/>Lines 323-324"]
    ZipCreate["Create Desktop Package<br/>Lines 326-327"]
    
    DesktopCheck -->|true| DesktopSrc
    DesktopSrc --> DesktopPublish
    DesktopPublish --> DesktopDest
    DesktopDest --> ServiceIntegration
    ServiceIntegration --> ServiceCopy
    ServiceCopy --> VersionRead
    VersionRead --> ZipCreate
```

**Sources:** [scripts/build-core.ps1:293-329]()

The desktop build:
1. Compiles the WPF desktop application (`UzonMailDesktop`)
2. Creates a `service` subdirectory within the desktop output
3. Copies the entire compiled service into the desktop package
4. Reads the desktop executable version for package naming
5. Creates a self-contained desktop package with embedded service

## Docker Build and Deployment

### Docker Image Creation

The build script can optionally create Docker images for the service:

```mermaid
graph TD
    DockerCheck["docker parameter check"]
    LinuxPlatform["Platform: linux check"]
    
    ImageVersion["Extract Service Version<br/>Lines 367-368"]
    DockerBuild["docker build<br/>Lines 370-371"]
    
    subgraph "Docker Images"
        VersionedImage["gmxgalens/uzon-mail:{version}"]
        LatestImage["gmxgalens/uzon-mail:latest"]
    end
    
    DockerLogin["docker login<br/>Line 376"]
    DockerPush["docker push<br/>Lines 379-381"]
    
    DockerCheck -->|true| LinuxPlatform
    LinuxPlatform -->|linux| ImageVersion
    ImageVersion --> DockerBuild
    DockerBuild --> VersionedImage
    DockerBuild --> LatestImage
    
    VersionedImage --> DockerLogin
    LatestImage --> DockerLogin
    DockerLogin --> DockerPush
```

**Sources:** [scripts/build-core.ps1:358-387]()

### Docker Compose Configuration

The Docker deployment uses a multi-service architecture defined in `docker-compose.yml`:

```mermaid
graph TD
    subgraph "Docker Services"
        MySQL["uzon-mysql<br/>mysql:8.4.0"]
        Redis["uzon-redis<br/>redis:latest"]
        UzonMail["uzon-mail<br/>gmxgalens/uzon-mail:latest"]
    end
    
    subgraph "Networks"
        MySQLNet["uzon_mysql_network"]
        RedisNet["uzon_redis_network"]
        MainNet["uzonmail_network"]
    end
    
    subgraph "Volume Mounts"
        MySQLData["./data/mysql/data:/var/lib/mysql"]
        RedisData["./data/redis/data:/data"]
        AppSettings["./data/appsettings.Production.json:/app/appsettings.Production.json"]
        AppData["./data/data:/app/data"]
        AppConfig["./data/app.config.json:/app/wwwroot/app.config.json"]
    end
    
    MySQL --> MySQLNet
    Redis --> RedisNet
    UzonMail --> MainNet
    UzonMail --> MySQLNet
    UzonMail --> RedisNet
    
    MySQL --> MySQLData
    Redis --> RedisData
    UzonMail --> AppSettings
    UzonMail --> AppData
    UzonMail --> AppConfig
```

**Sources:** [scripts/docker-compose.yml:1-66]()

### Docker Service Configuration

| Service | Image | Port | Key Configuration |
|---------|-------|------|-------------------|
| `uzon-mysql` | mysql:8.4.0 | 3306 | UTF-8 charset, persistent data |
| `uzon-redis` | redis:latest | 6379 | Persistent data storage |
| `uzon-mail` | gmxgalens/uzon-mail:latest | 22345 | Main application service |

**Sources:** [scripts/docker-compose.yml:8-61]()

## Production Configuration

### Backend Configuration Files

Production deployment requires configuration through `appsettings.Production.json`:

```mermaid
graph TD
    subgraph "Security Configuration"
        TokenParams["TokenParams<br/>JWT Secret, Issuer, Audience"]
        UserConfig["User Configuration<br/>Admin credentials"]
    end
    
    subgraph "Database Configuration"
        SQLite["SQLite Configuration<br/>Enable: false"]
        MySQL["MySQL Configuration<br/>Enable: true, Host: uzon-mysql"]
        Redis["Redis Configuration<br/>Enable: true, Host: uzon-redis"]
    end
    
    subgraph "Runtime Configuration"
        Logging["Logging Configuration"]
        CORS["CORS Settings"]
        FileStorage["File Storage Settings"]
        Quartz["Quartz Job Store"]
    end
    
    TokenParams --> UserConfig
    MySQL --> Redis
    SQLite --> MySQL
```

**Sources:** [docs/docs/.vuepress/public/assets/docker/appsettings.Production.json:1-51]()

### Frontend Configuration

Frontend configuration is managed through `app.config.json`:

```json
{
  "baseUrl": "http://localhost:22345",
  "api": "/api/v1", 
  "signalRHub": "/hubs/uzonMailHub",
  "logger": {
    "level": "info"
  }
}
```

**Sources:** [docs/docs/.vuepress/public/assets/docker/app.config.json:1-8]()

### Critical Security Settings

Production deployments must modify these security-critical settings:

| Setting | Location | Purpose | Default Value |
|---------|----------|---------|---------------|
| `TokenParams.Secret` | appsettings.Production.json | JWT token signing | Must be changed |
| `User.AdminUser.Password` | appsettings.Production.json | Admin login | "admin1234" |
| `baseUrl` | app.config.json | Frontend API endpoint | "http://localhost:22345" |

**Sources:** [docs/docs/guide/setup/README.md:183-243]()

## Build Output and Packaging

### Package Structure

The build process creates versioned packages with the following structure:

```mermaid
graph TD
    subgraph "Service Package"
        ServiceExe["UZonMailService.exe/.dll"]
        ServiceWwwroot["wwwroot/<br/>Frontend assets"]
        ServicePlugins["Plugins/<br/>UZonMailCorePlugin, UZonMailProPlugin"]
        ServiceAssembly["Assembly/<br/>Shared dependencies"]
        ServiceData["data/<br/>Database files"]
        ServicePublic["public/<br/>Static files"]
    end
    
    subgraph "Desktop Package"
        DesktopExe["UzonMailDesktop.exe"]
        DesktopService["service/<br/>Embedded service files"]
    end
    
    subgraph "Docker Files"
        DockerFile["Dockerfile"]
        DockerCompose["docker-compose.yml"]
        DeployScript["docker-deploy.sh"]
    end
    
    subgraph "Linux Files"
        InstallScript["install.sh"]
        SystemService["uzon-mail.service"]
    end
```

**Sources:** [scripts/build-core.ps1:137-155](), [scripts/build-core.ps1:342-355]()

### Package Naming Convention

Packages are named using the following pattern:
- Service: `uzonmail-service-{platform}-{version}.zip`
- Desktop: `uzonmail-desktop-{platform}-{version}.zip`
- Platform values: `win-x64`, `linux-x64`

**Sources:** [scripts/build-core.ps1:288-290](), [scripts/build-core.ps1:324-327]()

### Multi-Platform Build

The `build-all.ps1` script orchestrates building all platform targets:

```mermaid
graph LR
    BuildAll["build-all.ps1"]
    WinDesktop["Windows Desktop<br/>build-core.ps1 -platform win -desktop true"]
    WinServer["Windows Server<br/>build-core.ps1 -platform win"]
    LinuxServer["Linux Server<br/>build-core.ps1 -platform linux -docker true"]
    Upload["Network Upload<br/>od minio soft"]
    
    BuildAll --> WinDesktop
    WinDesktop --> WinServer
    WinServer --> LinuxServer
    LinuxServer --> Upload
```

**Sources:** [scripts/build-all.ps1:1-41]()

This comprehensive build and deployment system provides flexible options for development, testing, and production deployment across Windows and Linux platforms, with both desktop and server deployment modes supported.

---

# Page: Documentation and Support

# Documentation and Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.gitignore](docs/.gitignore)
- [docs/docs/.vuepress/styles/index.scss](docs/docs/.vuepress/styles/index.scss)
- [docs/docs/.vuepress/styles/palette.scss](docs/docs/.vuepress/styles/palette.scss)
- [docs/docs/price.md](docs/docs/price.md)
- [docs/docs/sponsor.md](docs/docs/sponsor.md)
- [docs/docs/thanks-list.md](docs/docs/thanks-list.md)
- [docs/package-lock.json](docs/package-lock.json)
- [docs/package.json](docs/package.json)
- [ui-src/src/router/types.ts](ui-src/src/router/types.ts)

</details>



This document covers the documentation system architecture, version management, pricing structure, and support channels for the UZonMail project. It provides technical details about the documentation build process, version differentiation, and community support mechanisms.

For information about the overall system architecture, see [System Architecture](#2). For details about build and deployment processes, see [Build and Deployment](#7).

## Documentation System Architecture

The UZonMail documentation system is built using VuePress 2.0 with the Hope theme, providing a modern, responsive documentation experience with advanced features.

### Documentation Build Pipeline

```mermaid
graph TB
    subgraph "Source Content"
        MarkdownFiles["Markdown Files<br/>docs/docs/**/*.md"]
        ConfigFiles["Configuration Files<br/>.vuepress/config.ts"]
        StyleFiles["Style Files<br/>.vuepress/styles/"]
        AssetFiles["Asset Files<br/>Images, QR Codes"]
    end
    
    subgraph "Build Process"
        VuePress["VuePress 2.0.0-rc.19<br/>Static Site Generator"]
        HopeTheme["vuepress-theme-hope<br/>2.0.0-rc.66"]
        ViteBundler["@vuepress/bundler-vite<br/>Asset Processing"]
        SassProcessor["sass-embedded<br/>Style Processing"]
    end
    
    subgraph "Generated Output"
        StaticSite["Static Website<br/>dist/ Directory"]
        SearchIndex["Search Index<br/>Client-side Search"]
        OptimizedAssets["Optimized Assets<br/>CSS, JS, Images"]
    end
    
    subgraph "Deployment"
        DevServer["Development Server<br/>vuepress dev"]
        ProductionBuild["Production Build<br/>vuepress build"]
        StaticHosting["Static Hosting<br/>CDN/Web Server"]
    end
    
    MarkdownFiles --> VuePress
    ConfigFiles --> VuePress
    StyleFiles --> SassProcessor
    AssetFiles --> ViteBundler
    
    VuePress --> HopeTheme
    HopeTheme --> ViteBundler
    SassProcessor --> ViteBundler
    
    ViteBundler --> StaticSite
    ViteBundler --> SearchIndex
    ViteBundler --> OptimizedAssets
    
    StaticSite --> DevServer
    StaticSite --> ProductionBuild
    ProductionBuild --> StaticHosting
```

**Sources:** [docs/package.json:1-21](), [docs/package-lock.json:1-50](), [docs/docs/.vuepress/styles/index.scss:1-108]()

### Documentation Structure and Features

The documentation system includes several key components and features:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| **Content Management** | Markdown-based content authoring | VuePress markdown processing |
| **Theme System** | Consistent visual design | Hope theme with custom styling |
| **Navigation** | Hierarchical content organization | Auto-generated sidebar and navbar |
| **Search** | Client-side content search | Built-in search indexing |
| **Internationalization** | Multi-language support | VuePress i18n capabilities |
| **Custom Styling** | Brand-specific appearance | SCSS customization files |

The documentation includes automatic heading numbering and custom styling for enhanced readability:

```mermaid
graph LR
    subgraph "Custom Styling Features"
        HeadingNumbers["Heading Numbering<br/>h2-h6 Auto-numbering"]
        HoverEffects["Hover Effects<br/>.hover-card Class"]
        FlexLayout["Flex Layout<br/>.row, .column Classes"]
        CustomColors["Custom Colors<br/>.text-primary"]
    end
    
    subgraph "SCSS Processing"
        IndexSCSS["index.scss<br/>Main Styles"]
        PaletteSCSS["palette.scss<br/>Color Variables"]
        SassEmbedded["sass-embedded<br/>SCSS Compiler"]
    end
    
    HeadingNumbers --> IndexSCSS
    HoverEffects --> IndexSCSS
    FlexLayout --> IndexSCSS
    CustomColors --> IndexSCSS
    
    IndexSCSS --> SassEmbedded
    PaletteSCSS --> SassEmbedded
    
    SassEmbedded --> ProductionCSS["Production CSS<br/>Compiled Styles"]
```

**Sources:** [docs/docs/.vuepress/styles/index.scss:60-108](), [docs/docs/.vuepress/styles/palette.scss:1-2]()

## Version Management and Pricing Structure

UZonMail operates on a three-tier version system with different feature sets and pricing models.

### Version Comparison Matrix

| Feature | Open Source | Professional | Enterprise |
|---------|-------------|-------------|------------|
| **Core Email Features** | | | |
| Outbox Management | ✅ | ✅ | ✅ |
| Inbox Management | ✅ | ✅ | ✅ |
| Custom Templates | ✅ | ✅ | ✅ |
| Variable Support | ✅ | ✅ | ✅ |
| Dynamic Proxy | ✅ | ✅ | ✅ |
| File Attachments | ✅ | ✅ | ✅ |
| **Professional Features** | | | |
| API Dynamic Proxy | ❌ | ✅ | ✅ |
| Advanced JavaScript Variables | ❌ | ✅ | ✅ |
| **Enterprise Features** | | | |
| Multi-user Support | ❌ | ❌ | ✅ |
| Permission Management | ❌ | ❌ | ✅ |
| Unsubscribe Management | ❌ | ❌ | ✅ |
| Read Statistics | ❌ | ❌ | ✅ |
| TikTok Email Crawler | ❌ | ❌ | ✅ |
| API Integration | ❌ | ❌ | ✅ |

### Pricing Structure

```mermaid
graph TB
    subgraph "Version Tiers"
        OpenSource["Open Source Version<br/>开源版<br/>Free"]
        Professional["Professional Version<br/>专业版<br/>¥99/year or ¥299/lifetime"]
        Enterprise["Enterprise Version<br/>企业版<br/>¥999/year or ¥2999/lifetime"]
    end
    
    subgraph "Deployment Requirements"
        SelfHosted["Self-hosted<br/>All Versions"]
        DomainProxy["Domain Proxy<br/>Enterprise Features"]
        ServerDeployment["Server Deployment<br/>Enterprise Required"]
    end
    
    OpenSource --> SelfHosted
    Professional --> SelfHosted
    Enterprise --> SelfHosted
    Enterprise --> DomainProxy
    Enterprise --> ServerDeployment
```

**Sources:** [docs/docs/price.md:1-41]()

## Support Channels and Community

The UZonMail project maintains several support channels and community engagement mechanisms.

### Community Support Structure

```mermaid
graph TB
    subgraph "Official Support"
        Documentation["Documentation Site<br/>VuePress-powered"]
        QQGroup["QQ Group<br/>Community Chat"]
        GitHub["GitHub Repository<br/>Issue Tracking"]
    end
    
    subgraph "Community Management"
        Moderators["QQ Group Moderators<br/>Sea, 来了来了, Me"]
        Contributors["Contributors<br/>Code & Documentation"]
        Sponsors["Sponsors<br/>Financial Support"]
    end
    
    subgraph "Support Channels"
        TechnicalSupport["Technical Support<br/>GitHub Issues"]
        UserSupport["User Support<br/>QQ Group Chat"]
        FeatureRequests["Feature Requests<br/>GitHub Discussions"]
    end
    
    Documentation --> TechnicalSupport
    QQGroup --> UserSupport
    QQGroup --> Moderators
    GitHub --> TechnicalSupport
    GitHub --> FeatureRequests
    
    Contributors --> GitHub
    Sponsors --> UserSupport
    Moderators --> UserSupport
```

**Sources:** [docs/docs/thanks-list.md:1-37]()

### Sponsorship and Financial Support

The project accepts financial support through multiple payment channels:

| Payment Method | QR Code | Purpose |
|---------------|---------|---------|
| **Alipay Red Envelope** | Available | User acquisition incentive |
| **Alipay Direct** | Available | Direct sponsorship |
| **WeChat Pay** | Available | Direct sponsorship |

### Contributor Recognition System

```mermaid
graph LR
    subgraph "Recognition Categories"
        Sponsors["Financial Sponsors<br/>致谢名单"]
        Moderators["Community Moderators<br/>QQ Group Management"]
        Contributors["Code Contributors<br/>GitHub Contributions"]
    end
    
    subgraph "Recognition Methods"
        ThanksList["Thanks List<br/>docs/thanks-list.md"]
        Documentation["Documentation Credits<br/>Contributor Mentions"]
        CommunityStatus["Community Status<br/>Special Privileges"]
    end
    
    Sponsors --> ThanksList
    Moderators --> ThanksList
    Contributors --> Documentation
    Moderators --> CommunityStatus
```

The current sponsor list includes individuals and organizations who have provided financial support, with recognition in the official documentation.

**Sources:** [docs/docs/sponsor.md:1-31](), [docs/docs/thanks-list.md:9-37]()

## Documentation Build and Deployment

### Build System Configuration

The documentation system uses a modern JavaScript build pipeline with specific version dependencies:

```mermaid
graph TB
    subgraph "Build Dependencies"
        VuePress["vuepress<br/>2.0.0-rc.19"]
        ViteBundler["@vuepress/bundler-vite<br/>2.0.0-rc.19"]
        HopeTheme["vuepress-theme-hope<br/>2.0.0-rc.66"]
        SassEmbedded["sass-embedded<br/>^1.83.0"]
        Vue["vue<br/>^3.5.13"]
    end
    
    subgraph "Build Scripts"
        DevScript["docs:dev<br/>Development Server"]
        BuildScript["docs:build<br/>Production Build"]
        CleanScript["docs:clean-dev<br/>Clean Cache"]
        UpdateScript["docs:update-package<br/>Update Dependencies"]
    end
    
    subgraph "Output Structure"
        TempFiles[".vuepress/.temp/<br/>Temporary Files"]
        CacheFiles[".vuepress/.cache/<br/>Build Cache"]
        DistFiles[".vuepress/dist/<br/>Production Output"]
    end
    
    VuePress --> DevScript
    ViteBundler --> BuildScript
    HopeTheme --> DevScript
    SassEmbedded --> BuildScript
    Vue --> DevScript
    
    DevScript --> TempFiles
    BuildScript --> DistFiles
    CleanScript --> CacheFiles
```

### Development Workflow

The documentation follows a structured development and deployment workflow:

1. **Local Development**: Use `npm run docs:dev` for live preview
2. **Clean Development**: Use `npm run docs:clean-dev` to clear cache
3. **Production Build**: Use `npm run docs:build` for static site generation
4. **Dependency Updates**: Use `npm run docs:update-package` for maintenance

**Sources:** [docs/package.json:7-11](), [docs/.gitignore:1-7]()

## Getting Help and Contributing

### For Users Seeking Support

1. **Documentation**: Start with the official documentation for comprehensive guides
2. **QQ Group**: Join the community QQ group for real-time user support
3. **GitHub Issues**: Report bugs or technical issues on the GitHub repository

### For Contributors

1. **Code Contributions**: Submit pull requests via GitHub
2. **Documentation**: Improve documentation by editing markdown files
3. **Community Support**: Help other users in the QQ group
4. **Financial Support**: Contribute via Alipay or WeChat Pay

### Version-Specific Support

- **Open Source**: Community support via QQ group and GitHub
- **Professional**: Enhanced documentation and priority community support
- **Enterprise**: Requires server deployment expertise and domain configuration

The documentation system provides a scalable foundation for supporting UZonMail's growing user base while maintaining clear version differentiation and community engagement.