<!-- source: DeepWiki mcp.deepwiki.com · repo nopSolutions/nopCommerce · page 2 Core Infrastructure · fetched 2026-11-17 -->

# Core Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Libraries/Nop.Core/CommonHelper.cs](src/Libraries/Nop.Core/CommonHelper.cs)
- [src/Libraries/Nop.Core/Configuration/HostingConfig.cs](src/Libraries/Nop.Core/Configuration/HostingConfig.cs)
- [src/Libraries/Nop.Core/Infrastructure/EngineContext.cs](src/Libraries/Nop.Core/Infrastructure/EngineContext.cs)
- [src/Libraries/Nop.Core/Infrastructure/IEngine.cs](src/Libraries/Nop.Core/Infrastructure/IEngine.cs)
- [src/Libraries/Nop.Core/Infrastructure/INopStartup.cs](src/Libraries/Nop.Core/Infrastructure/INopStartup.cs)
- [src/Libraries/Nop.Core/Infrastructure/NopEngine.cs](src/Libraries/Nop.Core/Infrastructure/NopEngine.cs)
- [src/Libraries/Nop.Core/Infrastructure/WebAppTypeFinder.cs](src/Libraries/Nop.Core/Infrastructure/WebAppTypeFinder.cs)
- [src/Libraries/Nop.Data/EntityRepository.cs](src/Libraries/Nop.Data/EntityRepository.cs)
- [src/Libraries/Nop.Data/IRepository.cs](src/Libraries/Nop.Data/IRepository.cs)
- [src/Libraries/Nop.Services/Authentication/CookieAuthenticationService.cs](src/Libraries/Nop.Services/Authentication/CookieAuthenticationService.cs)
- [src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Controllers/PayPalCommerceController.cs](src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Controllers/PayPalCommerceController.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/AuthenticationStartup.cs](src/Presentation/Nop.Web.Framework/Infrastructure/AuthenticationStartup.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/ErrorHandlerStartup.cs](src/Presentation/Nop.Web.Framework/Infrastructure/ErrorHandlerStartup.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ApplicationBuilderExtensions.cs](src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ApplicationBuilderExtensions.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ServiceCollectionExtensions.cs](src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ServiceCollectionExtensions.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/NopCommonStartup.cs](src/Presentation/Nop.Web.Framework/Infrastructure/NopCommonStartup.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/NopEndpoints.cs](src/Presentation/Nop.Web.Framework/Infrastructure/NopEndpoints.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/NopMvcStartup.cs](src/Presentation/Nop.Web.Framework/Infrastructure/NopMvcStartup.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/NopRoutingStartup.cs](src/Presentation/Nop.Web.Framework/Infrastructure/NopRoutingStartup.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/NopWebMarkupMinStartup.cs](src/Presentation/Nop.Web.Framework/Infrastructure/NopWebMarkupMinStartup.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Filters/SignOutFromExternalAuthenticationAttribute.cs](src/Presentation/Nop.Web.Framework/Mvc/Filters/SignOutFromExternalAuthenticationAttribute.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Routing/NopRedirectResultExecutor.cs](src/Presentation/Nop.Web.Framework/Mvc/Routing/NopRedirectResultExecutor.cs)
- [src/Presentation/Nop.Web.Framework/TagHelpers/Admin/NopEditorTagHelper.cs](src/Presentation/Nop.Web.Framework/TagHelpers/Admin/NopEditorTagHelper.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Customers/CustomerModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Customers/CustomerModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Settings/HostingConfigModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Settings/HostingConfigModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Customer/Edit.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Customer/Edit.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Customer/_CreateOrUpdate.Info.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Customer/_CreateOrUpdate.Info.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Customer/_CreateOrUpdate.RewardPoints.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Customer/_CreateOrUpdate.RewardPoints.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Customer/_CreateOrUpdateAddress.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Customer/_CreateOrUpdateAddress.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/MessageTemplate/Edit.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/MessageTemplate/Edit.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/MessageTemplate/TestTemplate.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/MessageTemplate/TestTemplate.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Setting/_AppSettings.Hosting.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Setting/_AppSettings.Hosting.cshtml)

</details>



The Core Infrastructure provides the foundational components that enable nopCommerce to function as a modular, extensible e-commerce platform. This infrastructure includes the application bootstrap process, configuration management, dependency injection, request pipeline setup, and core utilities that support all other system components.

## Infrastructure Architecture

nopCommerce's infrastructure follows a layered approach where core infrastructure components provide services to higher-level business logic and presentation layers.

```mermaid
flowchart TD
    subgraph "Application Bootstrap"
        Program["Program.cs"]
        NopEngine["NopEngine"]
        EngineContext["EngineContext"]
    end

    subgraph "Configuration Management"
        AppSettings["AppSettings"]
        IConfig["IConfig implementations"]
        AppSettingsHelper["AppSettingsHelper"]
    end

    subgraph "Service Registration"
        ServiceCollectionExtensions["ServiceCollectionExtensions"]
        StartupConfigurations["INopStartup implementations"]
        PluginManager["Plugin initialization"]
    end

    subgraph "Request Pipeline"
        ApplicationBuilderExtensions["ApplicationBuilderExtensions"]
        Middleware["Custom middleware"]
        RouteProvider["Route configuration"]
    end

    Program --> NopEngine
    NopEngine --> EngineContext
    NopEngine --> ServiceCollectionExtensions
    ServiceCollectionExtensions --> StartupConfigurations
    AppSettings --> IConfig
    AppSettingsHelper --> AppSettings
    ApplicationBuilderExtensions --> Middleware
```

Sources:
- [src/Presentation/Nop.Web/Program.cs]()
- [src/Libraries/Nop.Core/Infrastructure/NopEngine.cs:14-15]()
- [src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ServiceCollectionExtensions.cs:42-43]()
- [src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ApplicationBuilderExtensions.cs:46-47]()

## Engine Architecture

The `NopEngine` serves as the central orchestrator for the entire application infrastructure. It manages service registration, configuration, and the request pipeline setup through a discoverable startup system.

```mermaid
classDiagram
    class IEngine {
        <<interface>>
        +ConfigureServices(services, configuration)
        +ConfigureRequestPipeline(application)
        +Resolve~T~()
        +ResolveAll~T~()
        +ResolveUnregistered(type)
    }
    
    class NopEngine {
        +ServiceProvider
        +ConfigureServices(services, configuration)
        +ConfigureRequestPipeline(application)
        +RunStartupTasks()
        +AddAutoMapper()
        -CurrentDomain_AssemblyResolve()
    }
    
    class EngineContext {
        +Current: IEngine
        +Create(): IEngine
        +Replace(engine)
    }
    
    class INopStartup {
        <<interface>>
        +Order: int
        +ConfigureServices(services, configuration)
        +Configure(application)
    }
    
    IEngine <|.. NopEngine
    EngineContext --> IEngine
    NopEngine --> INopStartup
```

Sources:
- [src/Libraries/Nop.Core/Infrastructure/IEngine.cs:11-55]()
- [src/Libraries/Nop.Core/Infrastructure/NopEngine.cs:14-190]()
- [src/Libraries/Nop.Core/Infrastructure/EngineContext.cs]()
- [src/Libraries/Nop.Core/Infrastructure/INopStartup.cs]()

## Application Bootstrap Process

The application starts through `Program.cs` which orchestrates the entire bootstrap sequence using the `NopEngine` and various configuration steps. For a deep dive into dependency injection and the startup sequence, see [Application Bootstrap Process](#2.1).

**Bootstrap Sequence Flow**

```mermaid
sequenceDiagram
    participant Program as "Program.cs"
    participant Builder as "WebApplicationBuilder"
    participant ServiceCollection as "ServiceCollectionExtensions"
    participant Engine as "NopEngine"
    participant Startups as "INopStartup classes"
    participant App as "WebApplication"

    Program->>Builder: "Create WebApplication builder"
    Program->>Builder: "Add configuration sources"
    Program->>ServiceCollection: "ConfigureApplicationSettings()"
    ServiceCollection->>ServiceCollection: "Create NopFileProvider"
    ServiceCollection->>ServiceCollection: "Register ITypeFinder"
    ServiceCollection->>ServiceCollection: "Bind AppSettings"
    
    Program->>ServiceCollection: "ConfigureApplicationServices()"
    ServiceCollection->>Engine: "EngineContext.Create()"
    ServiceCollection->>Engine: "ConfigureServices()"
    Engine->>Startups: "Find INopStartup implementations"
    Engine->>Startups: "Execute ConfigureServices() by Order"
    
    Program->>App: "Build application"
    Program->>App: "ConfigureRequestPipeline()"
    App->>Engine: "ConfigureRequestPipeline()"
    Engine->>Startups: "Execute Configure() by Order"
```

Sources:
- [src/Presentation/Nop.Web/Program.cs]()
- [src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ServiceCollectionExtensions.cs:49-62]()
- [src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ServiceCollectionExtensions.cs:101-138]()
- [src/Libraries/Nop.Core/Infrastructure/NopEngine.cs:105-134]()

## Configuration and Localization

nopCommerce uses a hierarchical configuration system based on `IConfig` implementations that are automatically discovered and bound to `AppSettings`. Multi-language support and store-specific settings are managed via the `SettingService` and `LocalizationService`. For details, see [Settings and Localization Management](#2.2).

**Configuration Architecture**

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        JsonFiles["JSON configuration files"]
        EnvironmentVars["Environment variables"]
        CommandLine["Command line arguments"]
    end
    
    subgraph "Configuration Processing"
        IConfigImplementations["IConfig implementations"]
        TypeFinder["ITypeFinder"]
        AppSettingsHelper["AppSettingsHelper"]
        AppSettings["AppSettings singleton"]
    end
    
    subgraph "Configuration Usage"
        Services["Service constructors"]
        Controllers["Controller dependencies"]
        Middleware["Middleware configuration"]
    end
    
    JsonFiles --> IConfigImplementations
    EnvironmentVars --> IConfigImplementations
    CommandLine --> IConfigImplementations
    TypeFinder --> IConfigImplementations
    IConfigImplementations --> AppSettingsHelper
    AppSettingsHelper --> AppSettings
    AppSettings --> Services
    AppSettings --> Controllers
    AppSettings --> Middleware
```

Sources:
- [src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ServiceCollectionExtensions.cs:74-80]()
- [src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ServiceCollectionExtensions.cs:82-93]()

## Core Utilities and Caching

The platform includes a robust set of utilities for file management, web helpers, and a multi-level caching infrastructure supporting Memory, Distributed, and Redis providers. For details, see [Core Utilities and File Management](#2.3).

| Utility Component | Responsibility | Code Reference |
|-------------------|----------------|----------------|
| `CommonHelper` | Generic helper functions (Email, IP, etc.) | [src/Libraries/Nop.Core/CommonHelper.cs:12-13]() |
| `NopFileProvider` | File system abstraction | [src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ServiceCollectionExtensions.cs:53-53]() |
| `IStaticCacheManager` | Long-term caching (Redis/Memory) | [src/Libraries/Nop.Data/EntityRepository.cs:22-22]() |
| `IShortTermCacheManager` | Request-scoped or short-lived caching | [src/Libraries/Nop.Data/EntityRepository.cs:21-21]() |

Sources:
- [src/Libraries/Nop.Core/CommonHelper.cs:12-181]()
- [src/Libraries/Nop.Data/EntityRepository.cs:29-45]()

## Request Pipeline and Middleware

The request pipeline is configured through `ApplicationBuilderExtensions` and various `INopStartup` implementations that register middleware in the proper order.

| Startup Class | Order | Purpose |
|---------------|-------|---------|
| `ErrorHandlerStartup` | 0 | Exception handling and error pages |
| `NopCommonStartup` | 100 | Common features like routing, sessions, localization |
| `AuthenticationStartup` | 500 | Authentication and data protection |
| `NopMvcStartup` | 1000 | MVC framework and WebOptimizer setup |

Sources:
- [src/Presentation/Nop.Web.Framework/Infrastructure/NopCommonStartup.cs:13-77]()
- [src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ApplicationBuilderExtensions.cs:52-55]()
- [src/Libraries/Nop.Core/Infrastructure/NopEngine.cs:140-157]()

## Data Access Layer

nopCommerce uses the Repository Pattern for data access, abstracting the underlying database provider (SQL Server, MySQL, PostgreSQL) via `linq2db`.

```mermaid
flowchart LR
    Service["Business Service"] --> Repo["IRepository&lt;TEntity&gt;"]
    Repo --> EntityRepo["EntityRepository&lt;TEntity&gt;"]
    EntityRepo --> DataProvider["INopDataProvider"]
    DataProvider --> DB[("Database")]
```

Sources:
- [src/Libraries/Nop.Data/IRepository.cs]()
- [src/Libraries/Nop.Data/EntityRepository.cs:15-16]()
- [src/Libraries/Nop.Data/EntityRepository.cs:29-45]()

---

