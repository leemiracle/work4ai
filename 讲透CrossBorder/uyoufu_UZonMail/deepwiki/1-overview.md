<!-- source: DeepWiki mcp.deepwiki.com · repo uyoufu/UZonMail · page 1 Overview · fetched 2026-11-17 -->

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

