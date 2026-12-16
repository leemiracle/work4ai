<!-- source: DeepWiki mcp.deepwiki.com · repo uyoufu/UZonMail · page 3 Backend Services · fetched 2026-11-17 -->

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

