# Page: NopCommerce Overview

# NopCommerce Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [global.json](global.json)
- [mysql-docker-compose.yml](mysql-docker-compose.yml)
- [postgresql-docker-compose.yml](postgresql-docker-compose.yml)
- [src/LICENSE.md](src/LICENSE.md)
- [src/Libraries/Nop.Core/Nop.Core.csproj](src/Libraries/Nop.Core/Nop.Core.csproj)
- [src/Libraries/Nop.Core/NopVersion.cs](src/Libraries/Nop.Core/NopVersion.cs)
- [src/Libraries/Nop.Data/Nop.Data.csproj](src/Libraries/Nop.Data/Nop.Data.csproj)
- [src/Libraries/Nop.Services/Nop.Services.csproj](src/Libraries/Nop.Services/Nop.Services.csproj)
- [src/NopCommerce.sln](src/NopCommerce.sln)
- [src/Plugins/Nop.Plugin.ExternalAuth.Facebook/Nop.Plugin.ExternalAuth.Facebook.csproj](src/Plugins/Nop.Plugin.ExternalAuth.Facebook/Nop.Plugin.ExternalAuth.Facebook.csproj)
- [src/Plugins/Nop.Plugin.ExternalAuth.Facebook/plugin.json](src/Plugins/Nop.Plugin.ExternalAuth.Facebook/plugin.json)
- [src/Presentation/Nop.Web.Framework/Nop.Web.Framework.csproj](src/Presentation/Nop.Web.Framework/Nop.Web.Framework.csproj)
- [src/Presentation/Nop.Web/Nop.Web.csproj](src/Presentation/Nop.Web/Nop.Web.csproj)
- [src/Tests/Nop.Tests/Nop.Tests.csproj](src/Tests/Nop.Tests/Nop.Tests.csproj)

</details>



## Purpose and Scope

This document provides a technical introduction to nopCommerce, an open-source e-commerce platform built on ASP.NET Core. It covers the high-level system architecture, core project structure, and key technical components that form the foundation of the platform.

For detailed information about specific subsystems, see:
- Detailed architecture and dependency flow: [System Architecture](#1.1)
- Installation, database setup, and migrations: [Installation System](#1.2)
- Application startup and service registration: [Application Bootstrap Process](#2.1) 
- Business logic implementation: [Business Services](#3)
- Customer-facing interface: [Public Store Frontend](#4)
- Administrative interface: [Admin Panel](#5)
- Extensibility mechanisms: [Extension and Plugin System](#6)

## Platform Overview

nopCommerce is a comprehensive e-commerce platform that implements a multi-layered architecture with clear separation of concerns. The platform is designed around modularity, extensibility, and maintainability principles.

| Component | Version | Purpose |
|-----------|---------|---------|
| Platform | 5.00 | Core e-commerce functionality [src/Libraries/Nop.Core/NopVersion.cs:11-11]() |
| Framework | .NET 9.0 | Cross-platform web framework [README.md:13-14]() |
| ORM | linq2db | High-performance data access [src/Libraries/Nop.Data/Nop.Data.csproj:17-17]() |
| DI Container | Autofac | Dependency injection and IoC [src/Libraries/Nop.Core/Nop.Core.csproj:15-15]() |
| Cache | Redis/Memory | Performance optimization [src/Libraries/Nop.Core/Nop.Core.csproj:21-22]() |

The platform supports multiple database engines including SQL Server, MySQL, and PostgreSQL [README.md:13-16](). It is cross-platform, supporting Windows, Linux, and Mac, and includes Docker support out of the box [README.md:14-15]().

**Sources**: [src/Presentation/Nop.Web/Nop.Web.csproj:3-11](), [src/Libraries/Nop.Core/Nop.Core.csproj:3-11](), [src/Libraries/Nop.Core/NopVersion.cs:6-22](), [README.md:1-20]()

## Project Structure and Dependencies

The solution is organized into several logical folders: `Libraries`, `Presentation`, `Plugins`, and `Tests` [src/NopCommerce.sln:6-55]().

```mermaid
graph TB
    subgraph "Presentation Layer"
        NopWeb["Nop.Web<br/>Main Web Application"]
        NopWebFramework["Nop.Web.Framework<br/>Common Presentation Components"]
    end
    
    subgraph "Business Layer" 
        NopServices["Nop.Services<br/>Business Logic Services"]
    end
    
    subgraph "Core Layer"
        NopCore["Nop.Core<br/>Domain Entities & Infrastructure"]
    end
    
    subgraph "Data Layer"
        NopData["Nop.Data<br/>Data Access Layer"]
    end

    subgraph "Extensions"
        Plugins["Nop.Plugin.*<br/>Pluggable Modules"]
    end
    
    NopWeb --> NopWebFramework
    NopWeb --> NopServices
    NopWeb --> NopData
    NopWeb --> NopCore
    
    NopWebFramework --> NopServices
    NopWebFramework --> NopData
    NopWebFramework --> NopCore
    
    NopServices --> NopData
    NopServices --> NopCore
    
    NopData --> NopCore

    Plugins --> NopWebFramework
```

The project follows a strict layered dependency model:

- **`Nop.Web`**: The main MVC web application project, serving as the presentation layer for both the public store and admin area [src/Presentation/Nop.Web/Nop.Web.csproj:8-8]().
- **`Nop.Web.Framework`**: A class library containing common presentation logic, filters, and UI components used by `Nop.Web` [src/Presentation/Nop.Web.Framework/Nop.Web.Framework.csproj:8-8]().
- **`Nop.Services`**: Often referred to as the Business Access Layer (BAL), this project contains core services, business logic, and validations [src/Libraries/Nop.Services/Nop.Services.csproj:8-8]().
- **`Nop.Core`**: Contains the central classes, such as caching, events, and domain entities like `Order` and `Customer` [src/Libraries/Nop.Core/Nop.Core.csproj:8-8]().
- **`Nop.Data`**: The Data Access Layer (DAL) that separates data-access logic from business objects using the repository pattern [src/Libraries/Nop.Data/Nop.Data.csproj:8-8]().

**Sources**: [src/Presentation/Nop.Web/Nop.Web.csproj:21-26](), [src/Presentation/Nop.Web.Framework/Nop.Web.Framework.csproj:24-28](), [src/Libraries/Nop.Services/Nop.Services.csproj:31-34](), [src/Libraries/Nop.Data/Nop.Data.csproj:24-26](), [src/NopCommerce.sln:6-23]()

## Core Technology Stack

The platform leverages modern NuGet packages to handle infrastructure and specialized e-commerce tasks:

| Layer | Key Dependencies | Purpose |
|-------|------------------|---------|
| **Presentation** | `FluentValidation`, `LigerShark.WebOptimizer` | Validation and asset bundling [src/Presentation/Nop.Web.Framework/Nop.Web.Framework.csproj:16-19]() |
| **Services** | `MailKit`, `SkiaSharp`, `PdfRpt.Core` | Email, image processing, and PDF generation [src/Libraries/Nop.Services/Nop.Services.csproj:20-25]() |
| **Core** | `Autofac`, `AutoMapper`, `StackExchangeRedis` | DI, object mapping, and caching [src/Libraries/Nop.Core/Nop.Core.csproj:15-21]() |
| **Data** | `linq2db`, `FluentMigrator`, `Npgsql` | ORM, migrations, and PostgreSQL support [src/Libraries/Nop.Data/Nop.Data.csproj:15-20]() |

For details on how these layers interact, see [System Architecture](#1.1).

**Sources**: [src/Presentation/Nop.Web.Framework/Nop.Web.Framework.csproj:14-22](), [src/Libraries/Nop.Services/Nop.Services.csproj:14-29](), [src/Libraries/Nop.Core/Nop.Core.csproj:14-25](), [src/Libraries/Nop.Data/Nop.Data.csproj:14-22]()

## Plugin and Theme System

NopCommerce features a sophisticated plugin architecture that allows for dynamic extension of functionality. Plugins are treated as separate projects that output to the `Presentation/Nop.Web/Plugins/` directory [src/Plugins/Nop.Plugin.ExternalAuth.Facebook/Nop.Plugin.ExternalAuth.Facebook.csproj:12-13]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        PJson["plugin.json"]
        CSProj["*.csproj"]
        NopTarget["NopTarget (MSBuild)"]
    end

    subgraph "System Names"
        SysName["SystemName (e.g. ExternalAuth.Facebook)"]
        FriendlyName["FriendlyName"]
    end

    PJson -- "defines" --> SysName
    PJson -- "defines" --> FriendlyName
    CSProj -- "uses" --> NopTarget
    NopTarget -- "cleans" --> OutDir["/Plugins/SystemName/"]
```

Key aspects include:
- **`plugin.json`**: Metadata file defining the plugin's `SystemName`, `FriendlyName`, and `Version` [src/Plugins/Nop.Plugin.ExternalAuth.Facebook/plugin.json:1-11]().
- **Dynamic Loading**: Plugins are excluded from standard compilation in `Nop.Web` and are instead copied to the output directory [src/Presentation/Nop.Web/Nop.Web.csproj:36-40]().
- **Build Cleanup**: A custom MSBuild target `NopTarget` runs after build to remove redundant DLLs from plugin folders to save space [src/Presentation/Nop.Web/Nop.Web.csproj:68-87]().

For details, see [Extension and Plugin System](#6).

**Sources**: [src/Presentation/Nop.Web/Nop.Web.csproj:68-87](), [src/Plugins/Nop.Plugin.ExternalAuth.Facebook/Nop.Plugin.ExternalAuth.Facebook.csproj:65-68](), [src/Plugins/Nop.Plugin.ExternalAuth.Facebook/plugin.json:1-11]()

## Installation and Deployment

The platform includes a dedicated installation system for initial setup and an automated deployment pipeline via Docker.

- **Installation**: Handles database configuration and seeding of sample data [src/Presentation/Nop.Web/Nop.Web.csproj:29-34](). For details, see [Installation System](#1.2).
- **Docker**: A multi-stage `Dockerfile` is provided that builds the solution and configures the runtime environment on Alpine Linux, including globalization and image library support [Dockerfile:1-54]().

**Sources**: [Dockerfile:1-54](), [src/Presentation/Nop.Web/Nop.Web.csproj:29-34]()

## Performance Optimizations

The platform is optimized for high-traffic e-commerce environments:
- **Garbage Collection**: Specifically configured for workstation vs server workloads [src/Presentation/Nop.Web/Nop.Web.csproj:89-113]().
- **Caching**: Integrated support for Redis and SQL Server-based distributed caching [src/Libraries/Nop.Core/Nop.Core.csproj:21-22]().
- **Async**: All methods in the platform are designed to be asynchronous [README.md:18-18]().

**Sources**: [src/Presentation/Nop.Web/Nop.Web.csproj:89-113](), [src/Libraries/Nop.Core/Nop.Core.csproj:21-22](), [README.md:18-18]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [global.json](global.json)
- [src/Build/ClearPluginAssemblies.dll](src/Build/ClearPluginAssemblies.dll)
- [src/Build/ClearPluginAssemblies.proj](src/Build/ClearPluginAssemblies.proj)
- [src/Build/ClearPluginAssemblies.runtimeconfig.json](src/Build/ClearPluginAssemblies.runtimeconfig.json)
- [src/Build/Note.txt](src/Build/Note.txt)
- [src/Build/src/ClearPluginAssemblies.sln](src/Build/src/ClearPluginAssemblies.sln)
- [src/Build/src/ClearPluginAssemblies/ClearPluginAssemblies.csproj](src/Build/src/ClearPluginAssemblies/ClearPluginAssemblies.csproj)
- [src/Build/src/ClearPluginAssemblies/Program.cs](src/Build/src/ClearPluginAssemblies/Program.cs)
- [src/Libraries/Nop.Core/Configuration/HostingConfig.cs](src/Libraries/Nop.Core/Configuration/HostingConfig.cs)
- [src/Libraries/Nop.Core/Http/NopHttpDefaults.cs](src/Libraries/Nop.Core/Http/NopHttpDefaults.cs)
- [src/Libraries/Nop.Core/Infrastructure/EngineContext.cs](src/Libraries/Nop.Core/Infrastructure/EngineContext.cs)
- [src/Libraries/Nop.Core/Infrastructure/IEngine.cs](src/Libraries/Nop.Core/Infrastructure/IEngine.cs)
- [src/Libraries/Nop.Core/Infrastructure/INopStartup.cs](src/Libraries/Nop.Core/Infrastructure/INopStartup.cs)
- [src/Libraries/Nop.Core/Infrastructure/NopEngine.cs](src/Libraries/Nop.Core/Infrastructure/NopEngine.cs)
- [src/Libraries/Nop.Core/Infrastructure/WebAppTypeFinder.cs](src/Libraries/Nop.Core/Infrastructure/WebAppTypeFinder.cs)
- [src/Libraries/Nop.Core/Nop.Core.csproj](src/Libraries/Nop.Core/Nop.Core.csproj)
- [src/Libraries/Nop.Data/DataProviderManager.cs](src/Libraries/Nop.Data/DataProviderManager.cs)
- [src/Libraries/Nop.Data/DataProviderType.cs](src/Libraries/Nop.Data/DataProviderType.cs)
- [src/Libraries/Nop.Data/Extensions/MigrationRunnerBuilderExtensions.cs](src/Libraries/Nop.Data/Extensions/MigrationRunnerBuilderExtensions.cs)
- [src/Libraries/Nop.Data/Migrations/IMigrationManager.cs](src/Libraries/Nop.Data/Migrations/IMigrationManager.cs)
- [src/Libraries/Nop.Data/Migrations/MigrationManager.cs](src/Libraries/Nop.Data/Migrations/MigrationManager.cs)
- [src/Libraries/Nop.Data/Migrations/MigrationVersionInfo.cs](src/Libraries/Nop.Data/Migrations/MigrationVersionInfo.cs)
- [src/Libraries/Nop.Data/Nop.Data.csproj](src/Libraries/Nop.Data/Nop.Data.csproj)
- [src/Libraries/Nop.Data/NopDbStartup.cs](src/Libraries/Nop.Data/NopDbStartup.cs)
- [src/Libraries/Nop.Services/Authentication/CookieAuthenticationService.cs](src/Libraries/Nop.Services/Authentication/CookieAuthenticationService.cs)
- [src/Libraries/Nop.Services/Installation/NopInstallationDefaults.cs](src/Libraries/Nop.Services/Installation/NopInstallationDefaults.cs)
- [src/Libraries/Nop.Services/Nop.Services.csproj](src/Libraries/Nop.Services/Nop.Services.csproj)
- [src/Libraries/Nop.Services/Plugins/BasePlugin.cs](src/Libraries/Nop.Services/Plugins/BasePlugin.cs)
- [src/Libraries/Nop.Services/Plugins/IPlugin.cs](src/Libraries/Nop.Services/Plugins/IPlugin.cs)
- [src/Libraries/Nop.Services/Plugins/IPluginService.cs](src/Libraries/Nop.Services/Plugins/IPluginService.cs)
- [src/Libraries/Nop.Services/Plugins/IPluginsInfo.cs](src/Libraries/Nop.Services/Plugins/IPluginsInfo.cs)
- [src/Libraries/Nop.Services/Plugins/PluginDescriptor.cs](src/Libraries/Nop.Services/Plugins/PluginDescriptor.cs)
- [src/Libraries/Nop.Services/Plugins/PluginDescriptorBaseInfo.cs](src/Libraries/Nop.Services/Plugins/PluginDescriptorBaseInfo.cs)
- [src/Libraries/Nop.Services/Plugins/PluginIncompatibleType.cs](src/Libraries/Nop.Services/Plugins/PluginIncompatibleType.cs)
- [src/Libraries/Nop.Services/Plugins/PluginLoadedAssemblyInfo.cs](src/Libraries/Nop.Services/Plugins/PluginLoadedAssemblyInfo.cs)
- [src/Libraries/Nop.Services/Plugins/PluginService.cs](src/Libraries/Nop.Services/Plugins/PluginService.cs)
- [src/Libraries/Nop.Services/Plugins/PluginsInfo.cs](src/Libraries/Nop.Services/Plugins/PluginsInfo.cs)
- [src/Plugins/Nop.Plugin.ExternalAuth.Facebook/Nop.Plugin.ExternalAuth.Facebook.csproj](src/Plugins/Nop.Plugin.ExternalAuth.Facebook/Nop.Plugin.ExternalAuth.Facebook.csproj)
- [src/Plugins/Nop.Plugin.ExternalAuth.Facebook/plugin.json](src/Plugins/Nop.Plugin.ExternalAuth.Facebook/plugin.json)
- [src/Plugins/Nop.Plugin.Misc.Brevo/Services/MarketingAutomationManager.cs](src/Plugins/Nop.Plugin.Misc.Brevo/Services/MarketingAutomationManager.cs)
- [src/Plugins/Nop.Plugin.Misc.Omnisend/Services/OmnisendHelper.cs](src/Plugins/Nop.Plugin.Misc.Omnisend/Services/OmnisendHelper.cs)
- [src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Controllers/PayPalCommerceController.cs](src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Controllers/PayPalCommerceController.cs)
- [src/Presentation/Nop.Web.Framework/Events/GenericRoutingEvent.cs](src/Presentation/Nop.Web.Framework/Events/GenericRoutingEvent.cs)
- [src/Presentation/Nop.Web.Framework/Events/RouteUrlEvent.cs](src/Presentation/Nop.Web.Framework/Events/RouteUrlEvent.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/AuthenticationStartup.cs](src/Presentation/Nop.Web.Framework/Infrastructure/AuthenticationStartup.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/ErrorHandlerStartup.cs](src/Presentation/Nop.Web.Framework/Infrastructure/ErrorHandlerStartup.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ApplicationBuilderExtensions.cs](src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ApplicationBuilderExtensions.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ApplicationPartManagerExtensions.cs](src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ApplicationPartManagerExtensions.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ServiceCollectionExtensions.cs](src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ServiceCollectionExtensions.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/NopCommonStartup.cs](src/Presentation/Nop.Web.Framework/Infrastructure/NopCommonStartup.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/NopEndpoints.cs](src/Presentation/Nop.Web.Framework/Infrastructure/NopEndpoints.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/NopMvcStartup.cs](src/Presentation/Nop.Web.Framework/Infrastructure/NopMvcStartup.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/NopRoutingStartup.cs](src/Presentation/Nop.Web.Framework/Infrastructure/NopRoutingStartup.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/NopWebMarkupMinStartup.cs](src/Presentation/Nop.Web.Framework/Infrastructure/NopWebMarkupMinStartup.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Filters/SignOutFromExternalAuthenticationAttribute.cs](src/Presentation/Nop.Web.Framework/Mvc/Filters/SignOutFromExternalAuthenticationAttribute.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Routing/INopUrlHelper.cs](src/Presentation/Nop.Web.Framework/Mvc/Routing/INopUrlHelper.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Routing/LanguageParameterTransformer.cs](src/Presentation/Nop.Web.Framework/Mvc/Routing/LanguageParameterTransformer.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Routing/NopRedirectResultExecutor.cs](src/Presentation/Nop.Web.Framework/Mvc/Routing/NopRedirectResultExecutor.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Routing/NopRoutingDefaults.cs](src/Presentation/Nop.Web.Framework/Mvc/Routing/NopRoutingDefaults.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Routing/NopUrlHelper.cs](src/Presentation/Nop.Web.Framework/Mvc/Routing/NopUrlHelper.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Routing/SlugRouteTransformer.cs](src/Presentation/Nop.Web.Framework/Mvc/Routing/SlugRouteTransformer.cs)
- [src/Presentation/Nop.Web.Framework/Nop.Web.Framework.csproj](src/Presentation/Nop.Web.Framework/Nop.Web.Framework.csproj)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Settings/HostingConfigModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Settings/HostingConfigModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Setting/_AppSettings.Hosting.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Setting/_AppSettings.Hosting.cshtml)
- [src/Presentation/Nop.Web/Controllers/BasePublicController.cs](src/Presentation/Nop.Web/Controllers/BasePublicController.cs)
- [src/Presentation/Nop.Web/Infrastructure/BaseRouteProvider.cs](src/Presentation/Nop.Web/Infrastructure/BaseRouteProvider.cs)
- [src/Presentation/Nop.Web/Infrastructure/GenericUrlRouteProvider.cs](src/Presentation/Nop.Web/Infrastructure/GenericUrlRouteProvider.cs)
- [src/Presentation/Nop.Web/Infrastructure/RouteProvider.cs](src/Presentation/Nop.Web/Infrastructure/RouteProvider.cs)
- [src/Presentation/Nop.Web/Nop.Web.csproj](src/Presentation/Nop.Web/Nop.Web.csproj)
- [src/Tests/Nop.Tests/Nop.Tests.csproj](src/Tests/Nop.Tests/Nop.Tests.csproj)

</details>



This document outlines the architecture of nopCommerce, describing its layered design, project structure, and core components. Understanding the system architecture is essential for developers working with nopCommerce to customize, extend, or troubleshoot the platform.

## Layered Architecture

nopCommerce follows a clean, layered architecture pattern that promotes separation of concerns, maintainability, and testability. The platform is structured into distinct layers, each with a specific responsibility.

```mermaid
flowchart TD
    subgraph "Presentation Layer"
        NW["Nop.Web (MVC Application)"]
        WF["Nop.Web.Framework (Presentation Logic)"]
    end
    
    subgraph "Service Layer"
        NS["Nop.Services (Business Logic)"]
    end
    
    subgraph "Data Access Layer"
        ND["Nop.Data (ORM & Migrations)"]
    end
    
    subgraph "Core Layer"
        NC["Nop.Core (Entities & Infrastructure)"]
    end
    
    subgraph "Plugin Layer"
        PL["Plugins (External Extensions)"]
    end
    
    NW --> WF
    WF --> NS
    NS --> ND
    ND --> NC
    PL --> NW
    PL --> NS
    WF --> NC
    NS --> NC
```

Sources:
- [src/Presentation/Nop.Web/Nop.Web.csproj:21-26]()
- [src/Libraries/Nop.Services/Nop.Services.csproj:31-34]()
- [src/Libraries/Nop.Data/Nop.Data.csproj:24-26]()
- [src/Presentation/Nop.Web.Framework/Nop.Web.Framework.csproj:24-28]()

### Core Layer (Nop.Core)

The Core layer serves as the foundation of nopCommerce. It contains business entities, domain models, and essential infrastructure components like caching and event handling.

> "The Nop.Core project contains a set of core classes for nopCommerce, such as caching, events, helpers, and business objects (for example, Order and Customer entities)." [src/Libraries/Nop.Core/Nop.Core.csproj:8-8]()

### Data Access Layer (Nop.Data)

The Data layer handles all data access operations using the `linq2db` ORM [src/Libraries/Nop.Data/Nop.Data.csproj:17-17](). It abstracts database operations via the Repository pattern (`IRepository<T>`) [src/Libraries/Nop.Data/NopDbStartup.cs:63-63]().

> "The Nop.Data project contains a set of classes and functions for reading from and writing to a database or other data store. It helps separate data-access logic from your business objects." [src/Libraries/Nop.Data/Nop.Data.csproj:8-8]()

### Service Layer (Nop.Services)

The Service layer implements the business logic (Business Access Layer). It coordinates between the Data layer and the Presentation layer, enforcing business rules and validations.

> "This project contains a set of core services, business logic, validations or calculations related with the data... Some people call it Business Access Layer (BAL)." [src/Libraries/Nop.Services/Nop.Services.csproj:8-8]()

### Presentation Layer

The Presentation layer is divided into two main projects:

1.  **Nop.Web.Framework**: A class library containing common presentation logic, such as routing extensions, model binders, and UI validators [src/Presentation/Nop.Web.Framework/Nop.Web.Framework.csproj:8-8]().
2.  **Nop.Web**: The main ASP.NET Core MVC application. It serves as the entry point for both the public store and the administration area [src/Presentation/Nop.Web/Nop.Web.csproj:8-8]().

## Core Components and Infrastructure

### Engine System

The Engine system manages the application lifecycle and dependency resolution. The `NopEngine` class implements `IEngine` and is responsible for service registration and pipeline configuration.

```mermaid
classDiagram
    class IEngine {
        <<interface>>
        +ConfigureServices(services, configuration)
        +ConfigureRequestPipeline(application)
        +Resolve<T>(scope)
        +Resolve(type, scope)
    }
    
    class NopEngine {
        -IServiceProvider ServiceProvider
        +ConfigureServices(services, configuration)
        +ConfigureRequestPipeline(application)
        -RunStartupTasks()
        -AddAutoMapper()
    }
    
    class EngineContext {
        <<static>>
        +Current: IEngine
        +Create()
    }
    
    NopEngine ..|> IEngine
    EngineContext o-- IEngine : Manages
```

- **EngineContext**: Provides a static entry point to access the current engine instance [src/Libraries/Nop.Core/Infrastructure/EngineContext.cs:1-1]().
- **NopEngine**: Implements `ConfigureServices` to iterate through all `INopStartup` implementations [src/Libraries/Nop.Core/Infrastructure/NopEngine.cs:105-134]().

Sources:
- [src/Libraries/Nop.Core/Infrastructure/IEngine.cs:1-1]()
- [src/Libraries/Nop.Core/Infrastructure/NopEngine.cs:14-14]()
- [src/Libraries/Nop.Core/Infrastructure/EngineContext.cs:1-1]()

### Startup Configuration

nopCommerce uses a modular startup approach. Any class implementing `INopStartup` is automatically discovered and executed during the bootstrap process.

| Startup Class | Order | Responsibility |
| :--- | :--- | :--- |
| `NopDbStartup` | 10 | Configures FluentMigrator and Repository services [src/Libraries/Nop.Data/NopDbStartup.cs:88-88]() |
| `NopCommonStartup` | 100 | Configures Session, Anti-forgery, and Themes [src/Presentation/Nop.Web.Framework/Infrastructure/NopCommonStartup.cs:76-76]() |

Sources:
- [src/Libraries/Nop.Data/NopDbStartup.cs:22-22]()
- [src/Presentation/Nop.Web.Framework/Infrastructure/NopCommonStartup.cs:13-13]()

## Routing System

The routing system in nopCommerce is extensible and supports SEO-friendly URLs and multi-language patterns.

- **BaseRouteProvider**: A base class for registering standard MVC routes [src/Presentation/Nop.Web/Infrastructure/BaseRouteProvider.cs:1-1]().
- **RouteProvider**: Registers core routes like Login, Register, and Cart [src/Presentation/Nop.Web/Infrastructure/RouteProvider.cs:10-11]().
- **LanguageParameterTransformer**: Handles the `{lang}` prefix in URLs for multi-language support [src/Presentation/Nop.Web.Framework/Mvc/Routing/LanguageParameterTransformer.cs:1-1]().

```mermaid
flowchart TD
    subgraph "Routing Engine"
        RP["RouteProvider.RegisterRoutes"]
        LPT["LanguageParameterTransformer"]
    end
    
    subgraph "Routes"
        HR["Home: /"]
        LR["Login: /{lang}/login/"]
        CR["Cart: /{lang}/cart/"]
    end
    
    RP --> HR
    RP --> LPT
    LPT --> LR
    LPT --> CR
```

Sources:
- [src/Presentation/Nop.Web/Infrastructure/RouteProvider.cs:18-38]()
- [src/Presentation/Nop.Web.Framework/Infrastructure/NopCommonStartup.cs:41-45]()

## Plugin Architecture and Isolation

Plugins are isolated from the core application to allow for modular updates. They are located in the `src/Plugins` directory and are loaded dynamically at runtime.

### Plugin Loading Process
1.  **Discovery**: The `ApplicationPartManager` scans for `plugin.json` files [src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ServiceCollectionExtensions.cs:111-111]().
2.  **Initialization**: Plugins are initialized via `InitializePlugins` [src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ServiceCollectionExtensions.cs:111-111]().
3.  **Cleanup**: During build, the `ClearPluginAssemblies` task removes redundant DLLs from plugin folders to prevent version conflicts [src/Presentation/Nop.Web/Nop.Web.csproj:68-87]().

### Plugin Metadata (`plugin.json`)
Every plugin must include a `plugin.json` file defining its system name, version, and entry point [src/Plugins/Nop.Plugin.ExternalAuth.Facebook/plugin.json:1-1]().

Sources:
- [src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ServiceCollectionExtensions.cs:108-112]()
- [src/Presentation/Nop.Web/Nop.Web.csproj:68-87]()
- [src/Build/ClearPluginAssemblies.proj:1-1]()

## Request Pipeline

The HTTP request pipeline is configured in `NopEngine.ConfigureRequestPipeline`. It uses custom middleware for tasks like database installation checks and localization.

```mermaid
flowchart LR
    REQ["HTTP Request"] --> EH["Exception Handler"]
    EH --> IU["InstallUrl Middleware"]
    IU --> SES["Session Middleware"]
    SES --> LOC["Localization Middleware"]
    LOC --> AUTH["Authentication"]
    AUTH --> END["Endpoints / MVC"]
```

Sources:
- [src/Presentation/Nop.Web.Framework/Infrastructure/NopCommonStartup.cs:52-71]()
- [src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ApplicationBuilderExtensions.cs:73-88]()

---

# Page: Installation System

# Installation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Libraries/Nop.Core/Domain/Catalog/CatalogSettings.cs](src/Libraries/Nop.Core/Domain/Catalog/CatalogSettings.cs)
- [src/Libraries/Nop.Core/Domain/Catalog/ProductAttributeCombination.cs](src/Libraries/Nop.Core/Domain/Catalog/ProductAttributeCombination.cs)
- [src/Libraries/Nop.Core/Domain/Catalog/ProductAttributeValue.cs](src/Libraries/Nop.Core/Domain/Catalog/ProductAttributeValue.cs)
- [src/Libraries/Nop.Core/Domain/Messages/EmailAccount.cs](src/Libraries/Nop.Core/Domain/Messages/EmailAccount.cs)
- [src/Libraries/Nop.Core/Domain/Messages/MessageTemplate.cs](src/Libraries/Nop.Core/Domain/Messages/MessageTemplate.cs)
- [src/Libraries/Nop.Core/Domain/Security/SecuritySettings.cs](src/Libraries/Nop.Core/Domain/Security/SecuritySettings.cs)
- [src/Libraries/Nop.Core/Http/NopCookieDefaults.cs](src/Libraries/Nop.Core/Http/NopCookieDefaults.cs)
- [src/Libraries/Nop.Data/Extensions/FluentMigratorExtensions.cs](src/Libraries/Nop.Data/Extensions/FluentMigratorExtensions.cs)
- [src/Libraries/Nop.Data/Migrations/Installation/SchemaMigration.cs](src/Libraries/Nop.Data/Migrations/Installation/SchemaMigration.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo440/DataMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo440/DataMigration.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo440/SpecificationAttributeGroupingMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo440/SpecificationAttributeGroupingMigration.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo450/DataMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo450/DataMigration.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo460/DataMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo460/DataMigration.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo460/MySqlDateTimeWithPrecisionMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo460/MySqlDateTimeWithPrecisionMigration.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo460/SchemaMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo460/SchemaMigration.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo460/StoreMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo460/StoreMigration.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo460/VideoMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo460/VideoMigration.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo470/DataMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo470/DataMigration.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo470/SchemaMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo470/SchemaMigration.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo480/DataMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo480/DataMigration.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo480/SchemaMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo480/SchemaMigration.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo490/DataMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo490/DataMigration.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo490/FilterLevelMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo490/FilterLevelMigration.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo490/MultipleWishlistMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo490/MultipleWishlistMigration.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo490/NewsLetterSubscriptionMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo490/NewsLetterSubscriptionMigration.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo490/SchemaMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo490/SchemaMigration.cs)
- [src/Libraries/Nop.Services/Authentication/NopAuthenticationDefaults.cs](src/Libraries/Nop.Services/Authentication/NopAuthenticationDefaults.cs)
- [src/Libraries/Nop.Services/Catalog/CompareProductsService.cs](src/Libraries/Nop.Services/Catalog/CompareProductsService.cs)
- [src/Libraries/Nop.Services/Catalog/RecentlyViewedProductsService.cs](src/Libraries/Nop.Services/Catalog/RecentlyViewedProductsService.cs)
- [src/Libraries/Nop.Services/Installation/InstallationService.cs](src/Libraries/Nop.Services/Installation/InstallationService.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo440/LocalizationMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo440/LocalizationMigration.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo440/SettingMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo440/SettingMigration.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo450/LocalizationMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo450/LocalizationMigration.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo450/SettingMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo450/SettingMigration.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo460/LocalizationMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo460/LocalizationMigration.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo460/SettingMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo460/SettingMigration.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo470/LocalizationMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo470/LocalizationMigration.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo470/SettingMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo470/SettingMigration.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo480/LocalizationMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo480/LocalizationMigration.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo480/SettingMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo480/SettingMigration.cs)
- [src/Presentation/Nop.Web.Framework/WebWorkContext.cs](src/Presentation/Nop.Web.Framework/WebWorkContext.cs)
- [src/Presentation/Nop.Web/App_Data/Localization/defaultResources.nopres.xml](src/Presentation/Nop.Web/App_Data/Localization/defaultResources.nopres.xml)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/SettingController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/SettingController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/SettingModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/SettingModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Infrastructure/Mapper/AdminMapperConfiguration.cs](src/Presentation/Nop.Web/Areas/Admin/Infrastructure/Mapper/AdminMapperConfiguration.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Catalog/ProductAttributeCombinationModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Catalog/ProductAttributeCombinationModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Messages/EmailAccountModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Messages/EmailAccountModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Settings/CatalogSettingsModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Settings/CatalogSettingsModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdateProductAttributeCombination.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdateProductAttributeCombination.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Setting/Catalog.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Setting/Catalog.cshtml)
- [src/Presentation/Nop.Web/Controllers/InstallController.cs](src/Presentation/Nop.Web/Controllers/InstallController.cs)
- [src/Presentation/Nop.Web/Infrastructure/Installation/IInstallationLocalizationService.cs](src/Presentation/Nop.Web/Infrastructure/Installation/IInstallationLocalizationService.cs)
- [src/Presentation/Nop.Web/Infrastructure/Installation/InstallationLocalizationService.cs](src/Presentation/Nop.Web/Infrastructure/Installation/InstallationLocalizationService.cs)
- [src/Presentation/Nop.Web/Models/Customer/ChangePasswordModel.cs](src/Presentation/Nop.Web/Models/Customer/ChangePasswordModel.cs)
- [src/Presentation/Nop.Web/Models/Customer/LoginModel.cs](src/Presentation/Nop.Web/Models/Customer/LoginModel.cs)
- [src/Presentation/Nop.Web/Models/Customer/PasswordRecoveryConfirmModel.cs](src/Presentation/Nop.Web/Models/Customer/PasswordRecoveryConfirmModel.cs)
- [src/Presentation/Nop.Web/Models/Customer/PaswordRecoveryModel.cs](src/Presentation/Nop.Web/Models/Customer/PaswordRecoveryModel.cs)
- [src/Presentation/Nop.Web/Models/Install/InstallModel.cs](src/Presentation/Nop.Web/Models/Install/InstallModel.cs)
- [src/Presentation/Nop.Web/Validators/Install/InstallValidator.cs](src/Presentation/Nop.Web/Validators/Install/InstallValidator.cs)
- [src/Presentation/Nop.Web/Views/Install/Index.cshtml](src/Presentation/Nop.Web/Views/Install/Index.cshtml)
- [src/Presentation/Nop.Web/Views/Install/_Install.ConnectionString.cshtml](src/Presentation/Nop.Web/Views/Install/_Install.ConnectionString.cshtml)
- [src/Presentation/Nop.Web/Views/Install/_ViewImports.cshtml](src/Presentation/Nop.Web/Views/Install/_ViewImports.cshtml)
- [upgradescripts/1.90-2.00/Readme.txt](upgradescripts/1.90-2.00/Readme.txt)
- [upgradescripts/1.90-2.00/upgrade.sql](upgradescripts/1.90-2.00/upgrade.sql)

</details>



This document covers the complete installation system for nopCommerce, including the installation process workflow, database setup, configuration validation, and the upgrade path using migration scripts. The installation system handles the initial setup of a fresh nopCommerce instance, including database creation, default data population, and plugin initialization.

## Installation Process Overview

The installation system follows a multi-phase approach, progressing from user input validation through database setup to final configuration. The process is orchestrated by the `InstallController` and executed by the `InstallationService`.

```mermaid
flowchart TD
    User["User"] --> InstallIndex["InstallController.Index()"]
    InstallIndex --> PrepareModel["PrepareAvailableDataProviders()"]
    PrepareModel --> RenderForm["Installation Form (Views/Install/Index.cshtml)"]
    RenderForm --> UserSubmit["User Submits Form"]
    UserSubmit --> ValidateInput["Validate Input & Permissions"]
    ValidateInput --> CheckDb["Check Database Existence"]
    CheckDb --> CreateDb["Create Database if Needed"]
    CreateDb --> InitDb["InitializeDatabase()"]
    InitDb --> InstallService["InstallationService.InstallAsync()"]
    InstallService --> InstallStores["InstallStoresAsync()"]
    InstallStores --> InstallMeasures["InstallMeasuresAsync()"]
    InstallMeasures --> InstallLanguages["InstallLanguagesAsync()"]
    InstallLanguages --> InstallSettings["InstallSettingsAsync()"]
    InstallSettings --> InstallSampleData["Install Sample Data (Optional)"]
    InstallSampleData --> PreparePlugins["Prepare Plugins for Installation"]
    PreparePlugins --> Restart["Restart Application"]
```

**Installation Workflow**

Sources: [src/Presentation/Nop.Web/Controllers/InstallController.cs:128-150](), [src/Presentation/Nop.Web/Controllers/InstallController.cs:153-334](), [src/Libraries/Nop.Services/Installation/InstallationService.cs:175-239]()

## Core Installation Components

The installation system is built around several key components that handle different aspects of the setup process.

```mermaid
classDiagram
    class InstallController {
        +Index() IActionResult
        +Index(InstallModel) Task~IActionResult~
        +ChangeLanguage(string) IActionResult
        +RestartApplication() IActionResult
        -PrepareCountryList(InstallModel)
        -PrepareLanguageList(InstallModel)
        -PrepareAvailableDataProviders(InstallModel)
    }
    
    class InstallationService {
        +InstallAsync(InstallationSettings) Task
        -InstallStoresAsync() Task
        -InstallMeasuresAsync() Task
        -InstallLanguagesAsync() Task
        -InstallSettingsAsync() Task
        -InstallCustomersAndUsersAsync() Task
    }
    
    class InstallModel {
        +AdminEmail string
        +AdminPassword string
        +DataProvider DataProviderType
        +ConnectionString string
        +InstallSampleData bool
        +InstallRegionalResources bool
    }
    
    class IInstallationLocalizationService {
        <<interface>>
        +GetResource(string) string
        +GetCurrentLanguage() InstallationLanguage
        +SaveCurrentLanguage(string) void
        +GetAvailableLanguages() IList~InstallationLanguage~
    }
    
    class INopDataProvider {
        <<interface>>
        +CreateDatabaseAsync(string, bool) Task
        +InitializeDatabaseAsync() Task
    }
    
    InstallController --> InstallModel
    InstallController --> InstallationService
    InstallController --> IInstallationLocalizationService
    InstallationService --> INopDataProvider
```

**Core Installation Architecture**

Sources: [src/Presentation/Nop.Web/Controllers/InstallController.cs:23-63](), [src/Libraries/Nop.Services/Installation/InstallationService.cs:18-42](), [src/Presentation/Nop.Web/Infrastructure/Installation/IInstallationLocalizationService.cs:9-40]()

## Database Configuration and Setup

The installation system supports multiple database providers through the `INopDataProvider` interface. Configuration involves connection string validation, database creation, and schema initialization.

### Connection String Management
The system allows users to enter raw connection strings or build them through the UI. In `InstallController.Index`, the `ConnectionStringRaw` property determines which input method is used [src/Presentation/Nop.Web/Controllers/InstallController.cs:141]().

### Initialization Sequence
1. **Permission Check**: Before DB operations, `InstallController` checks write permissions for directories like `App_Data` [src/Presentation/Nop.Web/Controllers/InstallController.cs:173-178]().
2. **Provider Selection**: `PrepareAvailableDataProviders` populates the list of supported engines (SQL Server, MySQL, PostgreSQL) [src/Presentation/Nop.Web/Controllers/InstallController.cs:110-122]().
3. **Execution**: The `InstallationService.InstallAsync` method iterates through various internal setup methods to populate the database [src/Libraries/Nop.Services/Installation/InstallationService.cs:182-238]().

Sources: [src/Presentation/Nop.Web/Controllers/InstallController.cs:110-122](), [src/Libraries/Nop.Services/Installation/InstallationService.cs:175-239]()

## Upgrade Path and Migrations

nopCommerce uses a migration-based system for version upgrades, utilizing `FluentMigrator`. These scripts handle schema changes, data transformations, and localization updates.

### Migration Types
Migrations are categorized by `UpdateMigrationType` [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo440/LocalizationMigration.cs:8]():
- **Schema**: Changes to tables, columns, and indexes.
- **Data**: Updates to existing records or insertion of new required data.
- **Localization**: Updates to the `LocaleStringResource` table for new or changed UI strings.

### Migration Implementation
Migrations are decorated with the `NopUpdateMigration` attribute, specifying the execution date and target version.

```csharp
[NopUpdateMigration("2020-06-10 00:00:00", "4.40", UpdateMigrationType.Localization)]
public class LocalizationMigration : MigrationBase
{
    public override void Up()
    {
        if (!DataSettingsManager.IsDatabaseInstalled())
            return;
        // Logic to add/update/delete resources
    }
}
```
Sources: [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo440/LocalizationMigration.cs:8-15](), [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo460/LocalizationMigration.cs:8-15]()

### Legacy Upgrade Scripts
For older versions (e.g., 1.90 to 2.00), nopCommerce maintained SQL scripts in the `upgradescripts` directory. These scripts manually handle table deletions, identity inserts, and data migration into the new schema [upgradescripts/1.90-2.00/upgrade.sql:1-26]().

## Installation Phases

The `InstallationService` executes the following sequential tasks to prepare the environment:

| Phase | Method | Implementation Detail |
|-------|--------|-----------------------|
| **Stores** | `InstallStoresAsync` | Creates the initial `Store` record [src/Libraries/Nop.Services/Installation/InstallationService.cs:182](). |
| **Localization** | `InstallLanguagesAsync` | Sets up default languages and imports resources from `defaultResources.nopres.xml` [src/Libraries/Nop.Services/Installation/InstallationService.cs:185](). |
| **Settings** | `InstallSettingsAsync` | Persists default configurations for all `ISettings` implementations [src/Libraries/Nop.Services/Installation/InstallationService.cs:195](). |
| **Security** | `InstallCustomersAndUsersAsync` | Creates the Administrator account and roles [src/Libraries/Nop.Services/Installation/InstallationService.cs:196](). |
| **Infrastructure** | `InstallScheduleTasksAsync` | Initializes background jobs like "Clear Cache" or "Send Emails" [src/Libraries/Nop.Services/Installation/InstallationService.cs:202](). |

Sources: [src/Libraries/Nop.Services/Installation/InstallationService.cs:182-205]()

## Validation and Localization

### Installation Localization
The installation UI itself requires localization before the database is available. This is handled by `IInstallationLocalizationService`, which reads from XML files in `App_Data/Localization/Installation/` [src/Presentation/Nop.Web/Controllers/InstallController.cs:43]().

### Input Validation
The system validates:
- **Admin Credentials**: Ensures the email is valid and passwords match [src/Presentation/Nop.Web/Controllers/InstallController.cs:135-136]().
- **File Permissions**: Verifies the application can write to configuration files [src/Presentation/Nop.Web/Controllers/InstallController.cs:180-186]().
- **DB Connection**: Validates the provided connection string can reach the server [src/Presentation/Nop.Web/Controllers/InstallController.cs:199-226]().

Sources: [src/Presentation/Nop.Web/Controllers/InstallController.cs:173-188](), [src/Presentation/Nop.Web/Infrastructure/Installation/IInstallationLocalizationService.cs:9-40]()

---

# Page: Core Infrastructure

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

# Page: Application Bootstrap Process

# Application Bootstrap Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Libraries/Nop.Core/Configuration/AppSettings.cs](src/Libraries/Nop.Core/Configuration/AppSettings.cs)
- [src/Libraries/Nop.Core/Configuration/AppSettingsHelper.cs](src/Libraries/Nop.Core/Configuration/AppSettingsHelper.cs)
- [src/Libraries/Nop.Core/Configuration/HostingConfig.cs](src/Libraries/Nop.Core/Configuration/HostingConfig.cs)
- [src/Libraries/Nop.Core/Configuration/IConfig.cs](src/Libraries/Nop.Core/Configuration/IConfig.cs)
- [src/Libraries/Nop.Core/Configuration/NopConfigurationDefaults.cs](src/Libraries/Nop.Core/Configuration/NopConfigurationDefaults.cs)
- [src/Libraries/Nop.Core/Domain/Customers/ExternalAuthenticationSettings.cs](src/Libraries/Nop.Core/Domain/Customers/ExternalAuthenticationSettings.cs)
- [src/Libraries/Nop.Core/Infrastructure/EngineContext.cs](src/Libraries/Nop.Core/Infrastructure/EngineContext.cs)
- [src/Libraries/Nop.Core/Infrastructure/IEngine.cs](src/Libraries/Nop.Core/Infrastructure/IEngine.cs)
- [src/Libraries/Nop.Core/Infrastructure/INopStartup.cs](src/Libraries/Nop.Core/Infrastructure/INopStartup.cs)
- [src/Libraries/Nop.Core/Infrastructure/NopEngine.cs](src/Libraries/Nop.Core/Infrastructure/NopEngine.cs)
- [src/Libraries/Nop.Core/Infrastructure/WebAppTypeFinder.cs](src/Libraries/Nop.Core/Infrastructure/WebAppTypeFinder.cs)
- [src/Libraries/Nop.Services/Authentication/AuthenticationMiddleware.cs](src/Libraries/Nop.Services/Authentication/AuthenticationMiddleware.cs)
- [src/Libraries/Nop.Services/Authentication/CookieAuthenticationService.cs](src/Libraries/Nop.Services/Authentication/CookieAuthenticationService.cs)
- [src/Libraries/Nop.Services/Configuration/NopSettingsDefaults.cs](src/Libraries/Nop.Services/Configuration/NopSettingsDefaults.cs)
- [src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Controllers/PayPalCommerceController.cs](src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Controllers/PayPalCommerceController.cs)
- [src/Presentation/Nop.Web.Framework/Components/NopViewComponent.cs](src/Presentation/Nop.Web.Framework/Components/NopViewComponent.cs)
- [src/Presentation/Nop.Web.Framework/Controllers/BaseController.cs](src/Presentation/Nop.Web.Framework/Controllers/BaseController.cs)
- [src/Presentation/Nop.Web.Framework/Controllers/FormValueRequiredAttribute.cs](src/Presentation/Nop.Web.Framework/Controllers/FormValueRequiredAttribute.cs)
- [src/Presentation/Nop.Web.Framework/Events/EventPublisherExtensions.cs](src/Presentation/Nop.Web.Framework/Events/EventPublisherExtensions.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/AuthenticationStartup.cs](src/Presentation/Nop.Web.Framework/Infrastructure/AuthenticationStartup.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/ErrorHandlerStartup.cs](src/Presentation/Nop.Web.Framework/Infrastructure/ErrorHandlerStartup.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ApplicationBuilderExtensions.cs](src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ApplicationBuilderExtensions.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ServiceCollectionExtensions.cs](src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ServiceCollectionExtensions.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/NopCommonStartup.cs](src/Presentation/Nop.Web.Framework/Infrastructure/NopCommonStartup.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/NopEndpoints.cs](src/Presentation/Nop.Web.Framework/Infrastructure/NopEndpoints.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/NopMvcStartup.cs](src/Presentation/Nop.Web.Framework/Infrastructure/NopMvcStartup.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/NopRoutingStartup.cs](src/Presentation/Nop.Web.Framework/Infrastructure/NopRoutingStartup.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/NopWebMarkupMinStartup.cs](src/Presentation/Nop.Web.Framework/Infrastructure/NopWebMarkupMinStartup.cs)
- [src/Presentation/Nop.Web.Framework/Models/BasePagedListModel.cs](src/Presentation/Nop.Web.Framework/Models/BasePagedListModel.cs)
- [src/Presentation/Nop.Web.Framework/Models/IPagedModel.cs](src/Presentation/Nop.Web.Framework/Models/IPagedModel.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Filters/AuthorizeAdminAttribute.cs](src/Presentation/Nop.Web.Framework/Mvc/Filters/AuthorizeAdminAttribute.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Filters/CheckAccessClosedStoreAttribute.cs](src/Presentation/Nop.Web.Framework/Mvc/Filters/CheckAccessClosedStoreAttribute.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Filters/CheckAccessPublicStoreAttribute.cs](src/Presentation/Nop.Web.Framework/Mvc/Filters/CheckAccessPublicStoreAttribute.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Filters/CheckAffiliateAttribute.cs](src/Presentation/Nop.Web.Framework/Mvc/Filters/CheckAffiliateAttribute.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Filters/CheckLanguageSeoCodeAttribute.cs](src/Presentation/Nop.Web.Framework/Mvc/Filters/CheckLanguageSeoCodeAttribute.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Filters/HttpsRequirementAttribute.cs](src/Presentation/Nop.Web.Framework/Mvc/Filters/HttpsRequirementAttribute.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Filters/PublishModelEventsAttribute.cs](src/Presentation/Nop.Web.Framework/Mvc/Filters/PublishModelEventsAttribute.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Filters/SaveIpAddressAttribute.cs](src/Presentation/Nop.Web.Framework/Mvc/Filters/SaveIpAddressAttribute.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Filters/SaveLastActivityAttribute.cs](src/Presentation/Nop.Web.Framework/Mvc/Filters/SaveLastActivityAttribute.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Filters/SaveLastVisitedPageAttribute.cs](src/Presentation/Nop.Web.Framework/Mvc/Filters/SaveLastVisitedPageAttribute.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Filters/SignOutFromExternalAuthenticationAttribute.cs](src/Presentation/Nop.Web.Framework/Mvc/Filters/SignOutFromExternalAuthenticationAttribute.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Filters/ValidateIpAddressAttribute.cs](src/Presentation/Nop.Web.Framework/Mvc/Filters/ValidateIpAddressAttribute.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Filters/ValidatePasswordAttribute.cs](src/Presentation/Nop.Web.Framework/Mvc/Filters/ValidatePasswordAttribute.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Filters/ValidateVendorAttribute.cs](src/Presentation/Nop.Web.Framework/Mvc/Filters/ValidateVendorAttribute.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Filters/WwwRequirementAttribute.cs](src/Presentation/Nop.Web.Framework/Mvc/Filters/WwwRequirementAttribute.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Routing/NopRedirectResultExecutor.cs](src/Presentation/Nop.Web.Framework/Mvc/Routing/NopRedirectResultExecutor.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Settings/HostingConfigModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Settings/HostingConfigModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Setting/_AppSettings.Hosting.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Setting/_AppSettings.Hosting.cshtml)
- [src/Presentation/Nop.Web/Program.cs](src/Presentation/Nop.Web/Program.cs)
- [src/Presentation/Nop.Web/web.config](src/Presentation/Nop.Web/web.config)

</details>



The Application Bootstrap Process encompasses the initialization sequence that occurs when the nopCommerce application starts up, including dependency injection container configuration, service registration, middleware pipeline setup, and startup task execution. This process transforms the application from initial startup to a fully operational e-commerce platform ready to handle requests.

For information about configuration management and settings, see [Settings and Localization Management](). For details about the core business services that are registered during bootstrap, see [Business Services]().

## Bootstrap Sequence Overview

The nopCommerce bootstrap process follows a structured sequence that ensures all components are initialized in the correct order. The process begins in `Program.Main()` and cascades through multiple configuration phases.

### Natural Language to Code Entity Mapping: Startup Flow

The following diagram bridges the high-level startup phases to the specific code entities responsible for execution.

```mermaid
sequenceDiagram
    participant Main as "Program.Main()"
    participant Builder as "WebApplicationBuilder"
    participant Services as "ServiceCollectionExtensions"
    participant Engine as "NopEngine"
    participant Startup as "INopStartup implementations"
    participant App as "WebApplication"
    participant Pipeline as "ApplicationBuilderExtensions"
    
    Main->>Builder: "CreateBuilder(args)"
    Main->>Services: "ConfigureApplicationSettings(builder)"
    Services->>Services: "BindApplicationSettings(builder)"
    Main->>Services: "ConfigureApplicationServices(builder)"
    Services->>Engine: "EngineContext.Create()"
    Engine->>Startup: "FindClassesOfType<INopStartup>()"
    Engine->>Startup: "ConfigureServices(services, config)"
    Engine->>Engine: "RunStartupTasks()"
    Main->>App: "builder.Build()"
    Main->>Pipeline: "ConfigureRequestPipeline()"
    Pipeline->>Engine: "ConfigureRequestPipeline(app)"
    Engine->>Startup: "Configure(application)"
    Main->>App: "PublishAppStartedEventAsync()"
    Main->>App: "RunAsync()"
```

**Sources:** [src/Presentation/Nop.Web/Program.cs:10-51](), [src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ServiceCollectionExtensions.cs:48-61](), [src/Libraries/Nop.Core/Infrastructure/NopEngine.cs:105-134]()

## Application Settings Configuration

The bootstrap process begins with loading and binding application configuration settings. This phase establishes the foundational configuration that all subsequent initialization steps depend on.

### Configuration Loading Process

The configuration loading process utilizes the `ITypeFinder` (specifically `WebAppTypeFinder`) to discover all `IConfig` implementations and bind them to their corresponding configuration sections.

```mermaid
flowchart TD
    Start["Program.Main()"] --> LoadConfig["AddJsonFile(appsettings.json)"]
    LoadConfig --> CreateTypeFinder["new WebAppTypeFinder()"]
    CreateTypeFinder --> ConfigSettings["ConfigureApplicationSettings()"]
    ConfigSettings --> FindConfigs["FindClassesOfType<IConfig>()"]
    FindConfigs --> BindConfigs["Bind configurations from JSON"]
    BindConfigs --> CreateAppSettings["Singleton<AppSettings>.Instance"]
    CreateAppSettings --> SaveAppSettings["AppSettingsHelper.SaveAppSettings()"]
    SaveAppSettings --> Complete["Settings Ready"]
```

| Configuration Method | Purpose | Key Classes |
|---------------------|---------|-------------|
| `ConfigureApplicationSettings` | Initial setup of file provider and type finder | `NopFileProvider`, `WebAppTypeFinder` |
| `BindApplicationSettings` | Discovers and binds all `IConfig` types | `AppSettingsHelper`, `IConfig` |
| `AddJsonFile` | Loads physical JSON files into the configuration builder | `NopConfigurationDefaults` |

**Sources:** [src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ServiceCollectionExtensions.cs:49-62](), [src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ServiceCollectionExtensions.cs:69-94](), [src/Presentation/Nop.Web/Program.cs:14-20](), [src/Libraries/Nop.Core/Infrastructure/WebAppTypeFinder.cs:11-36]()

## Service Registration and Engine Initialization

The service registration phase involves creating the `NopEngine` and executing all discovered `INopStartup` implementations to register services with the dependency injection container.

### Engine and Startup Discovery

The `NopEngine` serves as the central orchestrator, discovering and executing startup configurations in a specific order defined by the `Order` property of each implementation.

```mermaid
graph TD
    ConfigServices["ConfigureApplicationServices()"] --> InitPlugins["PartManager.InitializePlugins()"]
    InitPlugins --> CreateEngine["EngineContext.Create()"]
    CreateEngine --> FindStartups["FindClassesOfType<INopStartup>()"]
    FindStartups --> SortStartups["OrderBy(startup => startup.Order)"]
    SortStartups --> ExecuteStartups["Execute ConfigureServices()"]
    ExecuteStartups --> RegisterEngine["services.AddSingleton<IEngine>(this)"]
    RegisterEngine --> AddAutoMapper["NopEngine.AddAutoMapper()"]
    AddAutoMapper --> RunTasks["NopEngine.RunStartupTasks()"]
    RunTasks --> Complete["Services Registered"]
    
    subgraph "Startup Classes"
        CommonStartup["NopCommonStartup (Order: 100)"]
    end
    
    ExecuteStartups --> CommonStartup
```

**Sources:** [src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ServiceCollectionExtensions.cs:101-138](), [src/Libraries/Nop.Core/Infrastructure/NopEngine.cs:105-134](), [src/Libraries/Nop.Core/Infrastructure/EngineContext.cs:16-21]()

### Key Startup Implementations

The modular startup system allows different aspects of the application to be configured independently.

| Startup Class | Order | Responsibilities |
|---------------|--------|------------------|
| `NopCommonStartup` | 100 | Common services (caching, sessions, HTTP clients, themes) |
| `NopEngine` | N/A | Core service orchestration and `IStartupTask` execution |

**Sources:** [src/Presentation/Nop.Web.Framework/Infrastructure/NopCommonStartup.cs:13-77](), [src/Libraries/Nop.Core/Infrastructure/NopEngine.cs:14-15]()

## Request Pipeline Configuration

After service registration, the application configures the HTTP request pipeline through the `ConfigureRequestPipeline()` extension method, which applies middleware via the `NopEngine`.

### Pipeline Middleware Order

The middleware pipeline is constructed by executing the `Configure()` method of each `INopStartup` implementation.

```mermaid
flowchart TD
    ConfigPipeline["app.ConfigureRequestPipeline()"] --> EnginePipeline["Engine.ConfigureRequestPipeline(application)"]
    EnginePipeline --> GetStartups["FindClassesOfType<INopStartup>()"]
    GetStartups --> SortByOrder["Sort by Order property"]
    SortByOrder --> CommonMiddleware["NopCommonStartup.Configure()"]
    CommonMiddleware --> KeepAlive["UseKeepAlive()"]
    KeepAlive --> InstallCheck["UseInstallUrl()"]
    InstallCheck --> Session["UseSession()"]
    Session --> Localization["UseNopRequestLocalization()"]
    Localization --> Complete["Pipeline Ready"]
```

**Sources:** [src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ApplicationBuilderExtensions.cs:52-55](), [src/Libraries/Nop.Core/Infrastructure/NopEngine.cs:140-157](), [src/Presentation/Nop.Web.Framework/Infrastructure/NopCommonStartup.cs:52-71]()

## Startup Tasks Execution

Startup tasks (`IStartupTask` implementations) execute during the service configuration phase and perform initialization work that requires the dependency injection container to be available.

The `RunStartupTasks()` method in `NopEngine` discovers all `IStartupTask` implementations and executes them in order.

**Sources:** [src/Libraries/Nop.Core/Infrastructure/NopEngine.cs:36-53]()

## Application Started Event

Once the application is fully initialized and the pipeline is configured, the bootstrap process publishes an `AppStartedEvent` to notify all interested components.

```mermaid
sequenceDiagram
    participant Main as "Program.Main()"
    participant Pipeline as "ApplicationBuilderExtensions"
    participant Publisher as "IEventPublisher"
    
    Main->>Pipeline: "PublishAppStartedEventAsync()"
    Pipeline->>Publisher: "PublishAsync(new AppStartedEvent())"
```

**Sources:** [src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ApplicationBuilderExtensions.cs:62-67](), [src/Presentation/Nop.Web/Program.cs:48]()

## Rate Limiting and Security Configuration

During the service configuration phase, the bootstrap process sets up rate limiting features that protect the application. The rate limiting configuration uses a partitioned rate limiter that applies limits based on the user's identity or the request host.

**Configuration Parameters:**
* `PermitLimit`: The maximum number of requests allowed in the window.
* `QueueCount`: The maximum number of requests that can be queued.
* `RejectionStatusCode`: The HTTP status code returned when a request is rejected.

**Sources:** [src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ServiceCollectionExtensions.cs:119-135]()

## Dependency Resolution Pattern

The `NopEngine` implements the `IEngine` interface to provide service resolution capabilities throughout the application lifecycle.

```mermaid
classDiagram
    class IEngine {
        <<interface>>
        +Resolve<T>()
        +ResolveAll<T>()
        +ConfigureServices()
        +ConfigureRequestPipeline()
    }
    class NopEngine {
        +Resolve<T>()
        +ResolveAll<T>()
        +GetServiceProvider()
    }
    class EngineContext {
        +Current : IEngine
        +Create() : IEngine
    }
    
    IEngine <|.. NopEngine
    EngineContext o-- IEngine
```

**Sources:** [src/Libraries/Nop.Core/Infrastructure/IEngine.cs:11-55](), [src/Libraries/Nop.Core/Infrastructure/NopEngine.cs:14-31](), [src/Libraries/Nop.Core/Infrastructure/EngineContext.cs:11-41]()

---

# Page: Settings and Localization Management

# Settings and Localization Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Libraries/Nop.Core/Domain/Catalog/CatalogSettings.cs](src/Libraries/Nop.Core/Domain/Catalog/CatalogSettings.cs)
- [src/Libraries/Nop.Core/Domain/Configuration/Setting.cs](src/Libraries/Nop.Core/Domain/Configuration/Setting.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo460/DataMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo460/DataMigration.cs)
- [src/Libraries/Nop.Services/Common/GenericAttributeService.cs](src/Libraries/Nop.Services/Common/GenericAttributeService.cs)
- [src/Libraries/Nop.Services/Common/IGenericAttributeService.cs](src/Libraries/Nop.Services/Common/IGenericAttributeService.cs)
- [src/Libraries/Nop.Services/Configuration/ISettingService.cs](src/Libraries/Nop.Services/Configuration/ISettingService.cs)
- [src/Libraries/Nop.Services/Configuration/SettingService.cs](src/Libraries/Nop.Services/Configuration/SettingService.cs)
- [src/Libraries/Nop.Services/Installation/InstallationService.cs](src/Libraries/Nop.Services/Installation/InstallationService.cs)
- [src/Libraries/Nop.Services/Localization/ILocalizationService.cs](src/Libraries/Nop.Services/Localization/ILocalizationService.cs)
- [src/Libraries/Nop.Services/Localization/ILocalizedEntityService.cs](src/Libraries/Nop.Services/Localization/ILocalizedEntityService.cs)
- [src/Libraries/Nop.Services/Localization/LocalizationService.cs](src/Libraries/Nop.Services/Localization/LocalizationService.cs)
- [src/Libraries/Nop.Services/Localization/LocalizedEntityService.cs](src/Libraries/Nop.Services/Localization/LocalizedEntityService.cs)
- [src/Libraries/Nop.Services/Security/AclService.cs](src/Libraries/Nop.Services/Security/AclService.cs)
- [src/Libraries/Nop.Services/Security/IAclService.cs](src/Libraries/Nop.Services/Security/IAclService.cs)
- [src/Libraries/Nop.Services/Seo/IUrlRecordService.cs](src/Libraries/Nop.Services/Seo/IUrlRecordService.cs)
- [src/Libraries/Nop.Services/Seo/UrlRecordService.cs](src/Libraries/Nop.Services/Seo/UrlRecordService.cs)
- [src/Libraries/Nop.Services/Stores/IStoreMappingService.cs](src/Libraries/Nop.Services/Stores/IStoreMappingService.cs)
- [src/Libraries/Nop.Services/Stores/StoreMappingService.cs](src/Libraries/Nop.Services/Stores/StoreMappingService.cs)
- [src/Plugins/Nop.Plugin.ExchangeRate.EcbExchange/Data/ExchangeMigration.cs](src/Plugins/Nop.Plugin.ExchangeRate.EcbExchange/Data/ExchangeMigration.cs)
- [src/Plugins/Nop.Plugin.ExchangeRate.EcbExchange/EcbExchangeRateProvider.cs](src/Plugins/Nop.Plugin.ExchangeRate.EcbExchange/EcbExchangeRateProvider.cs)
- [src/Plugins/Nop.Plugin.ExchangeRate.EcbExchange/EcbExchangeRateSettings.cs](src/Plugins/Nop.Plugin.ExchangeRate.EcbExchange/EcbExchangeRateSettings.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo460/LocalizationMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo460/LocalizationMigration.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo460/SettingMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo460/SettingMigration.cs)
- [src/Presentation/Nop.Web/App_Data/Localization/defaultResources.nopres.xml](src/Presentation/Nop.Web/App_Data/Localization/defaultResources.nopres.xml)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/SettingController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/SettingController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/SettingModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/SettingModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Infrastructure/Mapper/AdminMapperConfiguration.cs](src/Presentation/Nop.Web/Areas/Admin/Infrastructure/Mapper/AdminMapperConfiguration.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Settings/CatalogSettingsModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Settings/CatalogSettingsModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Setting/Catalog.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Setting/Catalog.cshtml)

</details>



This document covers nopCommerce's configuration system and multi-language support infrastructure. It explains how application settings are structured, managed, and persisted, as well as how the platform handles multiple languages and localization resources throughout the system.

## Settings Architecture

nopCommerce uses a strongly-typed settings system where configuration values are represented as domain classes implementing the `ISettings` interface. Settings can be scoped per store, allowing multi-store installations to have different configurations.

### Settings Domain Model

```mermaid
classDiagram
    class ISettings {
        <<interface>>
    }
    
    class CatalogSettings {
        +bool AllowViewUnpublishedProductPage
        +bool ShowSkuOnProductDetailsPage
        +bool AllowProductSorting
        +string DefaultViewMode
        +bool ShowShortDescriptionOnCatalogPages
        +int ProductUrlStructureTypeId
    }
    
    class LocalizationSettings {
        +int DefaultAdminLanguageId
        +bool UseImagesForLanguageSelection
        +bool SeoFriendlyUrlsForLanguagesEnabled
        +bool AutomaticallyDetectLanguage
        +bool LoadAllLocaleRecordsOnStartup
    }
    
    class CatalogSettingsModel {
        +int ActiveStoreScopeConfiguration
        +bool AllowViewUnpublishedProductPage_OverrideForStore
        +bool ShowSkuOnProductDetailsPage_OverrideForStore
    }
    
    ISettings <|-- CatalogSettings
    ISettings <|-- LocalizationSettings  
    CatalogSettingsModel ..> CatalogSettings : "Maps to"
```

Sources: [src/Libraries/Nop.Core/Domain/Catalog/CatalogSettings.cs:8-9](), [src/Presentation/Nop.Web/Areas/Admin/Models/Settings/CatalogSettingsModel.cs:11-12](), [src/Libraries/Nop.Services/Localization/LocalizationService.cs:32-32]()

### Settings Management Flow

The `SettingService` handles the persistence and retrieval of settings. It interacts with `IRepository<Setting>` and uses `IStaticCacheManager` to minimize database hits.

```mermaid
sequenceDiagram
    participant "AdminController" as SettingController
    participant "ModelFactory" as SettingModelFactory
    participant "Service" as SettingService
    participant "Cache" as StaticCacheManager
    participant "DB" as SettingRepository
    
    SettingController->>ModelFactory: "PrepareCatalogSettingsModelAsync()"
    ModelFactory->>Service: "LoadSettingAsync<CatalogSettings>(storeId)"
    Service->>Cache: "GetAsync(SettingsAllAsDictionaryCacheKey)"
    Note over Cache: If cache miss
    Cache->>DB: "GetAllAsync()"
    DB-->>Cache: "List<Setting>"
    Cache-->>Service: "IDictionary<string, IList<Setting>>"
    Service-->>ModelFactory: "CatalogSettings instance"
    ModelFactory-->>SettingController: "CatalogSettingsModel"
```

Sources: [src/Libraries/Nop.Services/Configuration/SettingService.cs:44-77](), [src/Presentation/Nop.Web/Areas/Admin/Factories/SettingModelFactory.cs:128-134](), [src/Presentation/Nop.Web/Areas/Admin/Controllers/SettingController.cs:126-126]()

## Localization Architecture

The localization system manages multi-language support through `LocaleStringResource` entities. Resources are identified by a `ResourceName` (e.g., `Account.Login`) and mapped to a specific `LanguageId`.

### Localization Data Flow

Resources are initially loaded from XML files (like `defaultResources.nopres.xml`) during installation and updated via migrations or the admin panel.

```mermaid
graph TD
    XML["defaultResources.nopres.xml"] -->|Load| InstallSvc["InstallationService"]
    InstallSvc -->|Insert| LSR_Table["LocaleStringResource Table"]
    
    LSR_Table -->|Query| LocSvc["LocalizationService"]
    LocSvc -->|Cache| StaticCache["StaticCacheManager"]
    
    Migrate["LocalizationMigration"] -->|Update| LocSvc
    AdminCtrl["SettingController"] -->|Update Enums| LocSvc
    
    subgraph "Key Classes"
        LocSvc
        LSR_Table
    end
```

Sources: [src/Libraries/Nop.Services/Localization/LocalizationService.cs:21-34](), [src/Presentation/Nop.Web/App_Data/Localization/defaultResources.nopres.xml:1-11](), [src/Libraries/Nop.Services/Installation/InstallationService.cs:185-185]()

### Core Localization Functions

| Class | Method | Description |
|-------|--------|-------------|
| `LocalizationService` | `GetResourceAsync` | Retrieves a translated string by key and language ID. |
| `LocalizationService` | `AddOrUpdateLocaleResourceAsync` | Batch updates resources; used extensively in migrations. |
| `UrlRecordService` | `ValidateSeNameAsync` | Ensures SEO-friendly slugs are valid and unique across languages. |
| `LocalizedEntityService` | `SaveLocalizedValueAsync` | Saves localized properties for entities (e.g., Product Name in French). |

Sources: [src/Libraries/Nop.Services/Localization/LocalizationService.cs:182-185](), [src/Libraries/Nop.Services/Localization/LocalizationService.cs:125-125](), [src/Libraries/Nop.Services/Seo/UrlRecordService.cs:15-27](), [src/Presentation/Nop.Web/Areas/Admin/Controllers/SettingController.cs:155-169]()

## Store Scope and Overrides

nopCommerce supports multi-store configuration via the `StoreId` property in the `Setting` table.

1.  **Global Level**: Settings with `StoreId = 0`.
2.  **Store Level**: Settings with `StoreId > 0` override the global value for that specific store.

In the Admin UI, this is managed via `ISettingsModel` which includes an `ActiveStoreScopeConfiguration`. The `SettingController` uses `ChangeStoreScopeConfiguration` to switch context.

Sources: [src/Libraries/Nop.Services/Configuration/SettingService.cs:202-210](), [src/Presentation/Nop.Web/Areas/Admin/Controllers/SettingController.cs:175-182](), [src/Presentation/Nop.Web/Areas/Admin/Infrastructure/Mapper/AdminMapperConfiguration.cs:122-123]()

## Migration and Updates

Localization and settings are updated during version upgrades using FluentMigrator-based classes decorated with `NopUpdateMigration`.

### Migration Example (4.60)
The system provides extension methods like `AddOrUpdateLocaleResource` and `SetSettingIfNotExists` to safely modify configuration during upgrades.

```csharp
// Example from SettingMigration.cs
this.SetSettingIfNotExists<CatalogSettings, bool>(settings => settings.DisplayFromPrices, false);

// Example from LocalizationMigration.cs
this.AddOrUpdateLocaleResource(new Dictionary<string, string>
{
    ["Admin.Configuration.Settings.Catalog.AllowCustomersToSearchWithCategoryName"] = "Allow customers to search with category name"
});
```

Sources: [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo460/SettingMigration.cs:21-22](), [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo460/SettingMigration.cs:59-59](), [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo460/LocalizationMigration.cs:8-9](), [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo460/LocalizationMigration.cs:87-91]()

## Implementation Details

### Data Persistence
Settings are stored in the `Setting` entity, which maps to the database table.

```mermaid
classDiagram
    class Setting {
        +int Id
        +string Name
        +string Value
        +int StoreId
    }
    class LocaleStringResource {
        +int Id
        +int LanguageId
        +string ResourceName
        +string ResourceValue
    }
```

Sources: [src/Libraries/Nop.Core/Domain/Configuration/Setting.cs:9-12](), [src/Libraries/Nop.Services/Localization/LocalizationService.cs:28-28]()

### Key Implementation Files
- **Service**: `src/Libraries/Nop.Services/Configuration/SettingService.cs` manages the CRUD operations for settings and cache invalidation via `ClearCacheAsync`.
- **Controller**: `src/Presentation/Nop.Web/Areas/Admin/Controllers/SettingController.cs` handles administrative requests for modifying settings.
- **Model Mapping**: `src/Presentation/Nop.Web/Areas/Admin/Infrastructure/Mapper/AdminMapperConfiguration.cs` configures AutoMapper to handle `ISettingsModel` and ignore specific properties like `ActiveStoreScopeConfiguration` during standard entity mapping.

Sources: [src/Libraries/Nop.Services/Configuration/SettingService.cs:15-33](), [src/Presentation/Nop.Web/Areas/Admin/Controllers/SettingController.cs:54-81](), [src/Presentation/Nop.Web/Areas/Admin/Infrastructure/Mapper/AdminMapperConfiguration.cs:122-124]()

---

# Page: Core Utilities and File Management

# Core Utilities and File Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/Libraries/Nop.Core/Caching/CacheKey.cs](src/Libraries/Nop.Core/Caching/CacheKey.cs)
- [src/Libraries/Nop.Core/Caching/CacheKeyManager.cs](src/Libraries/Nop.Core/Caching/CacheKeyManager.cs)
- [src/Libraries/Nop.Core/Caching/DistributedCacheLocker.cs](src/Libraries/Nop.Core/Caching/DistributedCacheLocker.cs)
- [src/Libraries/Nop.Core/Caching/DistributedCacheManager.cs](src/Libraries/Nop.Core/Caching/DistributedCacheManager.cs)
- [src/Libraries/Nop.Core/Caching/IStaticCacheManager.cs](src/Libraries/Nop.Core/Caching/IStaticCacheManager.cs)
- [src/Libraries/Nop.Core/Caching/MemoryCacheLocker.cs](src/Libraries/Nop.Core/Caching/MemoryCacheLocker.cs)
- [src/Libraries/Nop.Core/Caching/MemoryCacheManager.cs](src/Libraries/Nop.Core/Caching/MemoryCacheManager.cs)
- [src/Libraries/Nop.Core/Caching/PerRequestCacheManager.cs](src/Libraries/Nop.Core/Caching/PerRequestCacheManager.cs)
- [src/Libraries/Nop.Core/CommonHelper.cs](src/Libraries/Nop.Core/CommonHelper.cs)
- [src/Libraries/Nop.Core/ComponentModel/ReaderWriteLockDisposable.cs](src/Libraries/Nop.Core/ComponentModel/ReaderWriteLockDisposable.cs)
- [src/Libraries/Nop.Core/Configuration/AppSettingsSavingEvent.cs](src/Libraries/Nop.Core/Configuration/AppSettingsSavingEvent.cs)
- [src/Libraries/Nop.Core/Configuration/CommonConfig.cs](src/Libraries/Nop.Core/Configuration/CommonConfig.cs)
- [src/Libraries/Nop.Core/Infrastructure/INopFileProvider.cs](src/Libraries/Nop.Core/Infrastructure/INopFileProvider.cs)
- [src/Libraries/Nop.Core/Infrastructure/ITypeFinder.cs](src/Libraries/Nop.Core/Infrastructure/ITypeFinder.cs)
- [src/Libraries/Nop.Core/Infrastructure/NopFileProvider.cs](src/Libraries/Nop.Core/Infrastructure/NopFileProvider.cs)
- [src/Libraries/Nop.Services/Caching/MemoryDistributedCacheManager.cs](src/Libraries/Nop.Services/Caching/MemoryDistributedCacheManager.cs)
- [src/Libraries/Nop.Services/Caching/MsSqlServerCacheManager.cs](src/Libraries/Nop.Services/Caching/MsSqlServerCacheManager.cs)
- [src/Libraries/Nop.Services/Caching/RedisCacheManager.cs](src/Libraries/Nop.Services/Caching/RedisCacheManager.cs)
- [src/Libraries/Nop.Services/Caching/RedisConnectionWrapper.cs](src/Libraries/Nop.Services/Caching/RedisConnectionWrapper.cs)
- [src/Libraries/Nop.Services/Caching/RedisSynchronizedMemoryCache.cs](src/Libraries/Nop.Services/Caching/RedisSynchronizedMemoryCache.cs)
- [src/Libraries/Nop.Services/Catalog/Caching/CategoryCacheEventConsumer.cs](src/Libraries/Nop.Services/Catalog/Caching/CategoryCacheEventConsumer.cs)
- [src/Libraries/Nop.Services/Catalog/Caching/ManufacturerCacheEventConsumer.cs](src/Libraries/Nop.Services/Catalog/Caching/ManufacturerCacheEventConsumer.cs)
- [src/Libraries/Nop.Services/Catalog/Caching/ProductAttributeCombinationCacheEventConsumer.cs](src/Libraries/Nop.Services/Catalog/Caching/ProductAttributeCombinationCacheEventConsumer.cs)
- [src/Libraries/Nop.Services/Catalog/Caching/ProductAttributeMappingCacheEventConsumer.cs](src/Libraries/Nop.Services/Catalog/Caching/ProductAttributeMappingCacheEventConsumer.cs)
- [src/Libraries/Nop.Services/Catalog/Caching/ProductCacheEventConsumer.cs](src/Libraries/Nop.Services/Catalog/Caching/ProductCacheEventConsumer.cs)
- [src/Libraries/Nop.Services/Catalog/Caching/ProductCategoryCacheEventConsumer.cs](src/Libraries/Nop.Services/Catalog/Caching/ProductCategoryCacheEventConsumer.cs)
- [src/Libraries/Nop.Services/Catalog/Caching/ProductManufacturerCacheEventConsumer.cs](src/Libraries/Nop.Services/Catalog/Caching/ProductManufacturerCacheEventConsumer.cs)
- [src/Libraries/Nop.Services/Catalog/Caching/TierPriceCacheEventConsumer.cs](src/Libraries/Nop.Services/Catalog/Caching/TierPriceCacheEventConsumer.cs)
- [src/Libraries/Nop.Services/Catalog/NopCatalogDefaults.cs](src/Libraries/Nop.Services/Catalog/NopCatalogDefaults.cs)
- [src/Libraries/Nop.Services/Discounts/Caching/DiscountCategoryMappingCacheEventConsumer.cs](src/Libraries/Nop.Services/Discounts/Caching/DiscountCategoryMappingCacheEventConsumer.cs)
- [src/Libraries/Nop.Services/Discounts/Caching/DiscountManufacturerMappingCacheEventConsumer.cs](src/Libraries/Nop.Services/Discounts/Caching/DiscountManufacturerMappingCacheEventConsumer.cs)
- [src/Libraries/Nop.Services/Discounts/Caching/DiscountProductMappingCacheEventConsumer.cs](src/Libraries/Nop.Services/Discounts/Caching/DiscountProductMappingCacheEventConsumer.cs)
- [src/Libraries/Nop.Services/Helpers/BrowscapXmlParser.cs](src/Libraries/Nop.Services/Helpers/BrowscapXmlParser.cs)
- [src/Libraries/Nop.Services/Helpers/IUserAgentHelper.cs](src/Libraries/Nop.Services/Helpers/IUserAgentHelper.cs)
- [src/Libraries/Nop.Services/Helpers/UserAgentHelper.cs](src/Libraries/Nop.Services/Helpers/UserAgentHelper.cs)
- [src/Libraries/Nop.Services/Stores/Caching/StoreMappingCacheEventConsumer.cs](src/Libraries/Nop.Services/Stores/Caching/StoreMappingCacheEventConsumer.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/NopStartup.cs](src/Presentation/Nop.Web.Framework/Infrastructure/NopStartup.cs)
- [src/Presentation/Nop.Web.Framework/Security/CurrentOSUser.cs](src/Presentation/Nop.Web.Framework/Security/CurrentOSUser.cs)
- [src/Presentation/Nop.Web.Framework/Security/FilePermissionHelper.cs](src/Presentation/Nop.Web.Framework/Security/FilePermissionHelper.cs)
- [src/Presentation/Nop.Web.Framework/TagHelpers/Admin/NopEditorTagHelper.cs](src/Presentation/Nop.Web.Framework/TagHelpers/Admin/NopEditorTagHelper.cs)
- [src/Presentation/Nop.Web/App_Data/browscap.crawlersonly.xml](src/Presentation/Nop.Web/App_Data/browscap.crawlersonly.xml)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Customers/CustomerModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Customers/CustomerModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Settings/CommonConfigModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Settings/CommonConfigModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Customer/Edit.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Customer/Edit.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Customer/_CreateOrUpdate.Info.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Customer/_CreateOrUpdate.Info.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Customer/_CreateOrUpdate.RewardPoints.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Customer/_CreateOrUpdate.RewardPoints.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Customer/_CreateOrUpdateAddress.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Customer/_CreateOrUpdateAddress.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/MessageTemplate/Edit.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/MessageTemplate/Edit.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/MessageTemplate/TestTemplate.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/MessageTemplate/TestTemplate.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Setting/_AppSettings.Common.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Setting/_AppSettings.Common.cshtml)
- [src/Presentation/Nop.Web/Infrastructure/Cache/NopModelCacheDefaults.cs](src/Presentation/Nop.Web/Infrastructure/Cache/NopModelCacheDefaults.cs)
- [src/Presentation/Nop.Web/Plugins/Uploaded/placeholder.txt](src/Presentation/Nop.Web/Plugins/Uploaded/placeholder.txt)
- [src/Tests/Nop.Tests/BaseNopTest.cs](src/Tests/Nop.Tests/BaseNopTest.cs)
- [src/Tests/Nop.Tests/Nop.Core.Tests/Caching/DistributedCacheManagerTests.cs](src/Tests/Nop.Tests/Nop.Core.Tests/Caching/DistributedCacheManagerTests.cs)
- [src/Tests/Nop.Tests/Nop.Core.Tests/Caching/MemoryCacheManagerTests.cs](src/Tests/Nop.Tests/Nop.Core.Tests/Caching/MemoryCacheManagerTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/ScheduleTasks/ScheduleTaskTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/ScheduleTasks/ScheduleTaskTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Themes/ThemeProviderTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Themes/ThemeProviderTests.cs)

</details>



This page details the foundational utility classes, file management infrastructure, and caching systems that support nopCommerce's core operations. These components provide cross-cutting services including web request handling, cross-platform file system abstraction, type discovery, user agent detection, and a robust caching layer.

## Overview

The core utilities and file management system consists of several key architectural blocks:

- **Web Utilities** (`WebHelper`) for HTTP request processing and URL manipulation.
- **Common Utilities** (`CommonHelper`) for general-purpose operations like secure random generation and string manipulation.
- **File System Abstraction** (`INopFileProvider`) providing a unified interface for file operations across Windows and Unix.
- **Caching Infrastructure** providing a multi-layered approach using Memory, Distributed (SQL Server/Redis), and Per-Request caches.
- **Type Discovery** (`ITypeFinder`) for scanning assemblies and identifying classes during application startup.
- **User Agent Detection** (`UserAgentHelper`) for identifying crawlers and mobile devices.

## Core Utility Architecture

```mermaid
graph TD
    subgraph "Infrastructure Layer"
        Engine["NopEngine"]
        TypeFinder["AppTypeFinder<br/>ITypeFinder"]
    end
    
    subgraph "Core Utilities"
        WebHelper["WebHelper<br/>IWebHelper"]
        CommonHelper["CommonHelper<br/>Static Utilities"]
        FileProvider["NopFileProvider<br/>INopFileProvider"]
        UAHelper["UserAgentHelper<br/>IUserAgentHelper"]
    end
    
    subgraph "Caching Layer"
        StaticCache["IStaticCacheManager<br/>Memory/Distributed"]
        ShortTermCache["IShortTermCacheManager<br/>PerRequestCache"]
        KeyManager["CacheKeyManager<br/>ICacheKeyManager"]
    end
    
    Engine --> TypeFinder
    WebHelper --> CommonHelper
    FileProvider --> CommonHelper
    UAHelper --> FileProvider
    StaticCache --> KeyManager
```
Sources: [src/Libraries/Nop.Core/CommonHelper.cs:12-13](), [src/Libraries/Nop.Core/Infrastructure/INopFileProvider.cs:10-11](), [src/Libraries/Nop.Core/Caching/IStaticCacheManager.cs:10-11](), [src/Libraries/Nop.Services/Helpers/UserAgentHelper.cs:13-14]()

## Web and Common Helpers

### Web Helper (`WebHelper`)
The `WebHelper` class manages web-specific logic. It handles URL modification, IP address extraction, and request validation.

**Key Methods:**
- `GetCurrentIpAddress()`: Extracts the client's IP, accounting for proxy headers.
- `GetThisPageUrl()`: Constructs the current URL.
- `ModifyQueryString()`: Adds or updates parameters in a URL [src/Libraries/Nop.Core/WebHelper.cs:231-270]().
- `IsStaticResource()`: Checks if the request is for a file (e.g., .jpg, .css) [src/Libraries/Nop.Core/WebHelper.cs:426-434]().

### Common Helper (`CommonHelper`)
Provides static utility methods used across the entire solution.

| Method | Description |
|--------|-------------|
| `IsValidEmail` | Validates email using RFC 5322 regex [src/Libraries/Nop.Core/CommonHelper.cs:52-60](). |
| `GenerateRandomDigitCode` | Uses `SecureRandomNumberGenerator` for cryptographically strong codes [src/Libraries/Nop.Core/CommonHelper.cs:77-84](). |
| `To<T>` | Generic type converter that handles `TypeConverter` and `IConvertible` [src/Libraries/Nop.Core/CommonHelper.cs:208-242](). |
| `EnsureMaximumLength` | Truncates strings and optionally adds a postfix [src/Libraries/Nop.Core/CommonHelper.cs:105-120](). |

Sources: [src/Libraries/Nop.Core/CommonHelper.cs:12-182](), [src/Libraries/Nop.Core/WebHelper.cs:15-434]()

## File System Abstraction

The `INopFileProvider` interface abstracts physical file operations, allowing the application to run seamlessly on Windows and Linux.

### Implementation: NopFileProvider
`NopFileProvider` wraps standard `System.IO` operations but adds logic for path normalization and cross-platform permission checks.

```mermaid
graph LR
    subgraph "File Management"
        NFP["NopFileProvider"]
        FPH["FilePermissionHelper"]
    end

    NFP -- "Checks Permissions" --> FPH
    FPH -- "Windows" --> WindowsACL["FileSystemAccessRule"]
    FPH -- "Unix/OSX" --> UnixStat["stat -c %a %u %g"]
```

**Cross-Platform Permission Logic:**
- **Windows:** Uses `GetAccessControl()` and evaluates `FileSystemAccessRule` for the current `WindowsIdentity` [src/Presentation/Nop.Web.Framework/Security/FilePermissionHelper.cs:93-154]().
- **Unix/macOS:** Executes the `stat` command via a system process to parse numeric permissions and ownership [src/Presentation/Nop.Web.Framework/Security/FilePermissionHelper.cs:165-212]().

Sources: [src/Libraries/Nop.Core/Infrastructure/INopFileProvider.cs:10-348](), [src/Presentation/Nop.Web.Framework/Security/FilePermissionHelper.cs:15-165]()

## Caching Infrastructure

nopCommerce uses a sophisticated caching system to reduce database load and improve performance.

### 1. Static Cache (`IStaticCacheManager`)
Used for data that persists across requests. Implementations include:
- `MemoryCacheManager`: Local in-memory cache using `IMemoryCache` [src/Libraries/Nop.Core/Caching/MemoryCacheManager.cs:13-14]().
- `DistributedCacheManager`: Base for Redis or SQL Server providers.
- `RedisCacheManager`: Uses a Redis back-end for multi-node synchronization [src/Libraries/Nop.Services/Caching/RedisCacheManager.cs]().

### 2. Short-Term Cache (`IShortTermCacheManager`)
Implemented by `PerRequestCacheManager`. It uses a `ConcurrentTrie` to store data only for the duration of a single HTTP request [src/Libraries/Nop.Core/Caching/PerRequestCacheManager.cs:9-21]().

### 3. Cache Key Management
The `CacheKey` record defines the structure of a cache entry, including its `Key` and `CacheTime`. `CacheKeyManager` tracks all keys to allow for efficient "Remove by Prefix" operations [src/Libraries/Nop.Core/Caching/CacheKey.cs:8-10](), [src/Libraries/Nop.Core/Caching/CacheKeyManager.cs:10-11]().

```mermaid
sequenceDiagram
    participant S as Service
    participant M as MemoryCacheManager
    participant K as CacheKeyManager
    
    S->>M: GetAsync(cacheKey, acquireFunc)
    M->>K: AddKey(cacheKey.Key)
    alt is in cache
        M-->>S: Return data
    else is not in cache
        M->>S: Execute acquireFunc()
        S-->>M: Data
        M->>M: Store in IMemoryCache
        M-->>S: Return data
    end
```
Sources: [src/Libraries/Nop.Core/Caching/MemoryCacheManager.cs:132-165](), [src/Libraries/Nop.Core/Caching/DistributedCacheManager.cs:161-196](), [src/Libraries/Nop.Core/Caching/PerRequestCacheManager.cs:39-52]()

## User Agent Detection

The `UserAgentHelper` identifies the type of client making the request.

- **Mobile Detection:** Uses a two-stage regex approach (detecting mobile browser names and short prefixes) to identify mobile devices [src/Libraries/Nop.Services/Helpers/UserAgentHelper.cs:31-32](), [src/Libraries/Nop.Services/Helpers/UserAgentHelper.cs:120-142]().
- **Crawler Detection:** Utilizes `BrowscapXmlHelper` to parse `browscap.xml` files and identify search engine crawlers [src/Libraries/Nop.Services/Helpers/UserAgentHelper.cs:90-114]().

Sources: [src/Libraries/Nop.Services/Helpers/UserAgentHelper.cs:13-42](), [src/Libraries/Nop.Services/Helpers/BrowscapXmlParser.cs]()

## Type Discovery System

The `ITypeFinder` system is critical for the plugin architecture and dependency injection.

- **Role:** It scans assemblies in the application's bin directory and plugin folders to find classes that implement specific interfaces (e.g., `IDependencyRegistrar`, `IMigration`).
- **Implementation:** `AppTypeFinder` uses `INopFileProvider` to locate assemblies and uses reflection to filter types based on inheritance or interface implementation.

Sources: [src/Libraries/Nop.Core/Infrastructure/ITypeFinder.cs:10-40](), [src/Presentation/Nop.Web.Framework/Infrastructure/NopStartup.cs]()

## Summary of Key Entities

| Entity | Role | Source |
|--------|------|--------|
| `INopFileProvider` | Primary interface for file and directory manipulation. | [src/Libraries/Nop.Core/Infrastructure/INopFileProvider.cs]() |
| `MemoryCacheManager` | Handles L1 (Local) caching. | [src/Libraries/Nop.Core/Caching/MemoryCacheManager.cs]() |
| `DistributedCacheManager` | Base class for L2 (Distributed) caching. | [src/Libraries/Nop.Core/Caching/DistributedCacheManager.cs]() |
| `WebHelper` | Handles IP detection, URL building, and request context. | [src/Libraries/Nop.Core/WebHelper.cs]() |
| `CommonHelper` | Generic utility methods for strings, numbers, and types. | [src/Libraries/Nop.Core/CommonHelper.cs]() |
| `UserAgentHelper` | Detects bots and mobile clients. | [src/Libraries/Nop.Services/Helpers/UserAgentHelper.cs]() |

Sources: [src/Libraries/Nop.Core/Infrastructure/INopFileProvider.cs](), [src/Libraries/Nop.Core/Caching/MemoryCacheManager.cs](), [src/Libraries/Nop.Core/Caching/DistributedCacheManager.cs](), [src/Libraries/Nop.Core/WebHelper.cs](), [src/Libraries/Nop.Core/CommonHelper.cs](), [src/Libraries/Nop.Services/Helpers/UserAgentHelper.cs]()

---

# Page: Business Services

# Business Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Libraries/Nop.Core/Domain/Blogs/BlogPost.cs](src/Libraries/Nop.Core/Domain/Blogs/BlogPost.cs)
- [src/Libraries/Nop.Core/Domain/Customers/Customer.cs](src/Libraries/Nop.Core/Domain/Customers/Customer.cs)
- [src/Libraries/Nop.Core/Domain/Messages/AdditionalTokensAddedEvent.cs](src/Libraries/Nop.Core/Domain/Messages/AdditionalTokensAddedEvent.cs)
- [src/Libraries/Nop.Core/Domain/Messages/Campaign.cs](src/Libraries/Nop.Core/Domain/Messages/Campaign.cs)
- [src/Libraries/Nop.Core/Domain/Messages/CampaignAdditionalTokensAddedEvent.cs](src/Libraries/Nop.Core/Domain/Messages/CampaignAdditionalTokensAddedEvent.cs)
- [src/Libraries/Nop.Core/Domain/Messages/MessageTemplateSystemNames.cs](src/Libraries/Nop.Core/Domain/Messages/MessageTemplateSystemNames.cs)
- [src/Libraries/Nop.Core/Domain/Topics/Topic.cs](src/Libraries/Nop.Core/Domain/Topics/Topic.cs)
- [src/Libraries/Nop.Services/Blogs/BlogService.cs](src/Libraries/Nop.Services/Blogs/BlogService.cs)
- [src/Libraries/Nop.Services/Blogs/IBlogService.cs](src/Libraries/Nop.Services/Blogs/IBlogService.cs)
- [src/Libraries/Nop.Services/Catalog/CategoryService.cs](src/Libraries/Nop.Services/Catalog/CategoryService.cs)
- [src/Libraries/Nop.Services/Catalog/ICategoryService.cs](src/Libraries/Nop.Services/Catalog/ICategoryService.cs)
- [src/Libraries/Nop.Services/Catalog/IManufacturerService.cs](src/Libraries/Nop.Services/Catalog/IManufacturerService.cs)
- [src/Libraries/Nop.Services/Catalog/IProductService.cs](src/Libraries/Nop.Services/Catalog/IProductService.cs)
- [src/Libraries/Nop.Services/Catalog/ManufacturerService.cs](src/Libraries/Nop.Services/Catalog/ManufacturerService.cs)
- [src/Libraries/Nop.Services/Catalog/ProductService.cs](src/Libraries/Nop.Services/Catalog/ProductService.cs)
- [src/Libraries/Nop.Services/Common/IPdfService.cs](src/Libraries/Nop.Services/Common/IPdfService.cs)
- [src/Libraries/Nop.Services/Common/PdfService.cs](src/Libraries/Nop.Services/Common/PdfService.cs)
- [src/Libraries/Nop.Services/Customers/CustomerService.cs](src/Libraries/Nop.Services/Customers/CustomerService.cs)
- [src/Libraries/Nop.Services/Customers/ICustomerService.cs](src/Libraries/Nop.Services/Customers/ICustomerService.cs)
- [src/Libraries/Nop.Services/Directory/CountryService.cs](src/Libraries/Nop.Services/Directory/CountryService.cs)
- [src/Libraries/Nop.Services/Directory/IStateProvinceService.cs](src/Libraries/Nop.Services/Directory/IStateProvinceService.cs)
- [src/Libraries/Nop.Services/Directory/NopDirectoryDefaults.cs](src/Libraries/Nop.Services/Directory/NopDirectoryDefaults.cs)
- [src/Libraries/Nop.Services/Directory/StateProvinceService.cs](src/Libraries/Nop.Services/Directory/StateProvinceService.cs)
- [src/Libraries/Nop.Services/Messages/CampaignService.cs](src/Libraries/Nop.Services/Messages/CampaignService.cs)
- [src/Libraries/Nop.Services/Messages/ICampaignService.cs](src/Libraries/Nop.Services/Messages/ICampaignService.cs)
- [src/Libraries/Nop.Services/Messages/IMessageTemplateService.cs](src/Libraries/Nop.Services/Messages/IMessageTemplateService.cs)
- [src/Libraries/Nop.Services/Messages/IMessageTokenProvider.cs](src/Libraries/Nop.Services/Messages/IMessageTokenProvider.cs)
- [src/Libraries/Nop.Services/Messages/IWorkflowMessageService.cs](src/Libraries/Nop.Services/Messages/IWorkflowMessageService.cs)
- [src/Libraries/Nop.Services/Messages/MessageTemplateService.cs](src/Libraries/Nop.Services/Messages/MessageTemplateService.cs)
- [src/Libraries/Nop.Services/Messages/MessageTokenProvider.cs](src/Libraries/Nop.Services/Messages/MessageTokenProvider.cs)
- [src/Libraries/Nop.Services/Messages/NopMessageDefaults.cs](src/Libraries/Nop.Services/Messages/NopMessageDefaults.cs)
- [src/Libraries/Nop.Services/Messages/WorkflowMessageService.cs](src/Libraries/Nop.Services/Messages/WorkflowMessageService.cs)
- [src/Libraries/Nop.Services/Orders/IOrderReportService.cs](src/Libraries/Nop.Services/Orders/IOrderReportService.cs)
- [src/Libraries/Nop.Services/Orders/IOrderService.cs](src/Libraries/Nop.Services/Orders/IOrderService.cs)
- [src/Libraries/Nop.Services/Orders/OrderReportService.cs](src/Libraries/Nop.Services/Orders/OrderReportService.cs)
- [src/Libraries/Nop.Services/Orders/OrderService.cs](src/Libraries/Nop.Services/Orders/OrderService.cs)
- [src/Libraries/Nop.Services/Shipping/NopShippingDefaults.cs](src/Libraries/Nop.Services/Shipping/NopShippingDefaults.cs)
- [src/Libraries/Nop.Services/Topics/ITopicService.cs](src/Libraries/Nop.Services/Topics/ITopicService.cs)
- [src/Libraries/Nop.Services/Topics/NopTopicDefaults.cs](src/Libraries/Nop.Services/Topics/NopTopicDefaults.cs)
- [src/Libraries/Nop.Services/Topics/TopicService.cs](src/Libraries/Nop.Services/Topics/TopicService.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/MessageTemplateModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/MessageTemplateModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Messages/MessageTemplateSearchModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Messages/MessageTemplateSearchModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Views/MessageTemplate/List.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/MessageTemplate/List.cshtml)
- [src/Presentation/Nop.Web/Controllers/OrderController.cs](src/Presentation/Nop.Web/Controllers/OrderController.cs)
- [src/Presentation/Nop.Web/Controllers/PrivateMessagesController.cs](src/Presentation/Nop.Web/Controllers/PrivateMessagesController.cs)
- [src/Presentation/Nop.Web/Controllers/ProfileController.cs](src/Presentation/Nop.Web/Controllers/ProfileController.cs)
- [src/Presentation/Nop.Web/Controllers/ReturnRequestController.cs](src/Presentation/Nop.Web/Controllers/ReturnRequestController.cs)
- [src/Presentation/Nop.Web/Controllers/VendorController.cs](src/Presentation/Nop.Web/Controllers/VendorController.cs)

</details>



The Business Services layer contains the core business logic and domain operations that power the nopCommerce e-commerce platform. This layer sits between the presentation layer and the data access layer, implementing the business rules, workflows, and complex operations that define how the e-commerce system functions.

This document covers the service layer architecture, key service patterns, and the major service categories including catalog management, customer operations, order processing, and communication systems. For information about the underlying data access patterns, see [Data Layer and Migrations](#7). For details about how these services are consumed by the user interface, see [Public Store Frontend](#4) and [Admin Panel](#5).

## Service Layer Architecture

The business services follow a consistent architectural pattern built around dependency injection, interface segregation, and repository pattern integration. Each service is registered in the IoC container and implements specific business domain functionality.

```mermaid
graph TB
    subgraph "Presentation Layer"
        Controllers["Controllers<br/>(Nop.Web.Controllers)"]
        ModelFactories["Model Factories<br/>(Nop.Web.Factories)"]
    end
    
    subgraph "Business Services Layer"
        IProductService["IProductService"]
        ProductService["ProductService"]
        ICustomerService["ICustomerService"] 
        CustomerService["CustomerService"]
        IOrderService["IOrderService"]
        OrderService["OrderService"]
        IWorkflowMessageService["IWorkflowMessageService"]
        WorkflowMessageService["WorkflowMessageService"]
    end
    
    subgraph "Infrastructure & Data"
        IStaticCacheManager["IStaticCacheManager"]
        IEventPublisher["IEventPublisher"]
        IWorkContext["IWorkContext"]
        IRepository["IRepository&lt;T&gt;"]
    end
    
    Controllers --> IProductService
    ModelFactories --> ICustomerService
    Controllers --> IOrderService
    
    IProductService --> ProductService
    ICustomerService --> CustomerService 
    IOrderService --> OrderService
    IWorkflowMessageService --> WorkflowMessageService
    
    ProductService --> IStaticCacheManager
    ProductService --> IEventPublisher
    CustomerService --> IWorkContext
    ProductService --> IRepository
```

**Service Registration and Dependency Injection**
All business services are registered during application startup. Services are typically injected via constructors, as seen in `ProductService` [src/Libraries/Nop.Services/Catalog/ProductService.cs:70-103]() and `CustomerService` [src/Libraries/Nop.Services/Customers/CustomerService.cs:55-102]().

**Interface-Based Design**
Every major service implements a corresponding interface (e.g., `IProductService` [src/Libraries/Nop.Services/Catalog/IProductService.cs:14](), `ICustomerService` [src/Libraries/Nop.Services/Customers/ICustomerService.cs:12]()), enabling testability and clean architectural boundaries.

Sources: [src/Libraries/Nop.Services/Catalog/ProductService.cs:26-103](), [src/Libraries/Nop.Services/Customers/CustomerService.cs:23-102](), [src/Libraries/Nop.Services/Catalog/IProductService.cs:14-15](), [src/Libraries/Nop.Services/Customers/ICustomerService.cs:12-13]()

## Core Service Patterns

Business services in nopCommerce follow several consistent patterns that provide reliability, performance, and maintainability.

### Repository Pattern Integration
Services interact with data through `IRepository<T>` interfaces, abstracting database operations. For example, `ProductService` utilizes repositories for products, categories, and manufacturers [src/Libraries/Nop.Services/Catalog/ProductService.cs:38-57]().

### Caching Strategy
Services implement caching using `IStaticCacheManager` for long-lived data and `IShortTermCacheManager` for request-scoped data. `CustomerService` uses these to cache customer roles [src/Libraries/Nop.Services/Customers/CustomerService.cs:114-119]().

### Event Publishing
Business operations trigger domain events through the `IEventPublisher`, enabling decoupled workflows. `CustomerService` uses this to notify the system of customer changes [src/Libraries/Nop.Services/Customers/CustomerService.cs:28]().

| Pattern | Purpose | Implementation |
|---------|---------|----------------|
| Repository Integration | Data access abstraction | `IRepository<T>` dependencies [src/Libraries/Nop.Services/Catalog/ProductService.cs:43]() |
| Caching | Performance optimization | `IStaticCacheManager` [src/Libraries/Nop.Services/Catalog/ProductService.cs:59]() |
| Event Publishing | Decoupled notifications | `IEventPublisher` [src/Libraries/Nop.Services/Customers/CustomerService.cs:28]() |
| Work Context | Current user/store context | `IWorkContext` [src/Libraries/Nop.Services/Catalog/ProductService.cs:62]() |

Sources: [src/Libraries/Nop.Services/Catalog/ProductService.cs:28-66](), [src/Libraries/Nop.Services/Customers/CustomerService.cs:25-50]()

## Product and Catalog Services

The product and catalog services form the foundation of the catalog management system, handling CRUD operations, category hierarchies, and search functionality.

For details, see [Product and Catalog Services](#3.1).

### Core Catalog Operations
- **Product Management**: `ProductService` handles core product logic, including deletion [src/Libraries/Nop.Services/Catalog/IProductService.cs:23]() and retrieval by IDs [src/Libraries/Nop.Services/Catalog/IProductService.cs:93]().
- **Category Hierarchies**: `CategoryService` manages the tree structure of product categories [src/Libraries/Nop.Services/Catalog/CategoryService.cs:119-156]().
- **Manufacturer Associations**: `ManufacturerService` handles brand management and mapping to products [src/Libraries/Nop.Services/Catalog/ManufacturerService.cs:17-33]().

Sources: [src/Libraries/Nop.Services/Catalog/ProductService.cs:26](), [src/Libraries/Nop.Services/Catalog/CategoryService.cs:18](), [src/Libraries/Nop.Services/Catalog/ManufacturerService.cs:17]()

## Order Management Services

Order management services handle the complete lifecycle from shopping cart through fulfillment and reporting.

For details, see [Order Management Services](#3.2).

### Order Lifecycle
- **Order Operations**: `OrderService` provides methods to retrieve orders by ID [src/Libraries/Nop.Services/Orders/OrderService.cs:120-123]() or custom order numbers [src/Libraries/Nop.Services/Orders/OrderService.cs:133-140]().
- **Reporting**: `OrderReportService` generates statistics such as "order by country" [src/Libraries/Nop.Services/Orders/OrderReportService.cs:165]() and filters order items by status [src/Libraries/Nop.Services/Orders/OrderReportService.cs:94-158]().
- **Recurring Payments**: Handled via `OrderController` which coordinates cancellation [src/Presentation/Nop.Web/Controllers/OrderController.cs:97-128]() and retries [src/Presentation/Nop.Web/Controllers/OrderController.cs:131-157]().

Sources: [src/Libraries/Nop.Services/Orders/OrderService.cs:19](), [src/Libraries/Nop.Services/Orders/OrderReportService.cs:20](), [src/Presentation/Nop.Web/Controllers/OrderController.cs:21]()

## Pricing and Tax Calculation

Pricing services implement logic for tier pricing, discounts, and tax calculations across different stores.

For details, see [Pricing and Tax Calculation](#3.3).

- **Price Calculation**: Orchestrates the application of discounts and taxes to determine the final product price.
- **Tax Computation**: Integrates with tax providers to calculate rates based on billing or shipping addresses.

Sources: [src/Libraries/Nop.Services/Catalog/ProductService.cs:57](), [src/Libraries/Nop.Services/Customers/CustomerService.cs:49]()

## Messaging and Notification System

The messaging system handles all outbound communication, including transactional emails and PDF generation.

For details, see [Messaging and Notification System](#3.4).

### Communication Workflow
```mermaid
graph LR
    WS["WorkflowMessageService"] --> TP["MessageTokenProvider"]
    WS --> QE["QueuedEmailService"]
    TP --> MT["MessageTemplateService"]
    WS --> PDF["PdfService"]
```

- **Workflow Messages**: `WorkflowMessageService` orchestrates high-level notifications like failed login attempts [src/Libraries/Nop.Services/Messages/WorkflowMessageService.cs:106-137]() or new customer registrations [src/Libraries/Nop.Services/Messages/WorkflowMessageService.cs:148-172]().
- **Token Replacement**: `MessageTokenProvider` replaces placeholders in templates with real data from customers, orders, or stores [src/Libraries/Nop.Services/Messages/MessageTokenProvider.cs:46-85]().
- **PDF Generation**: `PdfService` generates documents like invoices or packing slips [src/Libraries/Nop.Services/Common/PdfService.cs:36-72]().

Sources: [src/Libraries/Nop.Services/Messages/WorkflowMessageService.cs:25](), [src/Libraries/Nop.Services/Messages/MessageTokenProvider.cs:46](), [src/Libraries/Nop.Services/Common/PdfService.cs:36]()

---

# Page: Product and Catalog Services

# Product and Catalog Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Libraries/Nop.Core/Domain/Blogs/BlogPost.cs](src/Libraries/Nop.Core/Domain/Blogs/BlogPost.cs)
- [src/Libraries/Nop.Core/Domain/Catalog/Product.cs](src/Libraries/Nop.Core/Domain/Catalog/Product.cs)
- [src/Libraries/Nop.Core/Domain/Topics/Topic.cs](src/Libraries/Nop.Core/Domain/Topics/Topic.cs)
- [src/Libraries/Nop.Core/Domain/Vendors/Vendor.cs](src/Libraries/Nop.Core/Domain/Vendors/Vendor.cs)
- [src/Libraries/Nop.Core/Domain/Vendors/VendorAttribute.cs](src/Libraries/Nop.Core/Domain/Vendors/VendorAttribute.cs)
- [src/Libraries/Nop.Core/Domain/Vendors/VendorAttributeValue.cs](src/Libraries/Nop.Core/Domain/Vendors/VendorAttributeValue.cs)
- [src/Libraries/Nop.Core/Domain/Vendors/VendorNote.cs](src/Libraries/Nop.Core/Domain/Vendors/VendorNote.cs)
- [src/Libraries/Nop.Data/Mapping/Builders/Vendors/VendorBuilder.cs](src/Libraries/Nop.Data/Mapping/Builders/Vendors/VendorBuilder.cs)
- [src/Libraries/Nop.Services/Blogs/BlogService.cs](src/Libraries/Nop.Services/Blogs/BlogService.cs)
- [src/Libraries/Nop.Services/Blogs/IBlogService.cs](src/Libraries/Nop.Services/Blogs/IBlogService.cs)
- [src/Libraries/Nop.Services/Catalog/CategoryService.cs](src/Libraries/Nop.Services/Catalog/CategoryService.cs)
- [src/Libraries/Nop.Services/Catalog/CopyProductService.cs](src/Libraries/Nop.Services/Catalog/CopyProductService.cs)
- [src/Libraries/Nop.Services/Catalog/ICategoryService.cs](src/Libraries/Nop.Services/Catalog/ICategoryService.cs)
- [src/Libraries/Nop.Services/Catalog/IManufacturerService.cs](src/Libraries/Nop.Services/Catalog/IManufacturerService.cs)
- [src/Libraries/Nop.Services/Catalog/IProductAttributeService.cs](src/Libraries/Nop.Services/Catalog/IProductAttributeService.cs)
- [src/Libraries/Nop.Services/Catalog/IProductService.cs](src/Libraries/Nop.Services/Catalog/IProductService.cs)
- [src/Libraries/Nop.Services/Catalog/IProductTagService.cs](src/Libraries/Nop.Services/Catalog/IProductTagService.cs)
- [src/Libraries/Nop.Services/Catalog/ISpecificationAttributeService.cs](src/Libraries/Nop.Services/Catalog/ISpecificationAttributeService.cs)
- [src/Libraries/Nop.Services/Catalog/ManufacturerService.cs](src/Libraries/Nop.Services/Catalog/ManufacturerService.cs)
- [src/Libraries/Nop.Services/Catalog/ProductAttributeFormatter.cs](src/Libraries/Nop.Services/Catalog/ProductAttributeFormatter.cs)
- [src/Libraries/Nop.Services/Catalog/ProductAttributeService.cs](src/Libraries/Nop.Services/Catalog/ProductAttributeService.cs)
- [src/Libraries/Nop.Services/Catalog/ProductExtensions.cs](src/Libraries/Nop.Services/Catalog/ProductExtensions.cs)
- [src/Libraries/Nop.Services/Catalog/ProductService.cs](src/Libraries/Nop.Services/Catalog/ProductService.cs)
- [src/Libraries/Nop.Services/Catalog/ProductTagService.cs](src/Libraries/Nop.Services/Catalog/ProductTagService.cs)
- [src/Libraries/Nop.Services/Catalog/SpecificationAttributeService.cs](src/Libraries/Nop.Services/Catalog/SpecificationAttributeService.cs)
- [src/Libraries/Nop.Services/Directory/CountryService.cs](src/Libraries/Nop.Services/Directory/CountryService.cs)
- [src/Libraries/Nop.Services/Directory/IStateProvinceService.cs](src/Libraries/Nop.Services/Directory/IStateProvinceService.cs)
- [src/Libraries/Nop.Services/Directory/NopDirectoryDefaults.cs](src/Libraries/Nop.Services/Directory/NopDirectoryDefaults.cs)
- [src/Libraries/Nop.Services/Directory/StateProvinceService.cs](src/Libraries/Nop.Services/Directory/StateProvinceService.cs)
- [src/Libraries/Nop.Services/ExportImport/ExportManager.cs](src/Libraries/Nop.Services/ExportImport/ExportManager.cs)
- [src/Libraries/Nop.Services/ExportImport/ExportProductAttribute.cs](src/Libraries/Nop.Services/ExportImport/ExportProductAttribute.cs)
- [src/Libraries/Nop.Services/ExportImport/ExportSpecificationAttribute.cs](src/Libraries/Nop.Services/ExportImport/ExportSpecificationAttribute.cs)
- [src/Libraries/Nop.Services/ExportImport/Help/PropertyByName.cs](src/Libraries/Nop.Services/ExportImport/Help/PropertyByName.cs)
- [src/Libraries/Nop.Services/ExportImport/Help/PropertyManager.cs](src/Libraries/Nop.Services/ExportImport/Help/PropertyManager.cs)
- [src/Libraries/Nop.Services/ExportImport/IExportManager.cs](src/Libraries/Nop.Services/ExportImport/IExportManager.cs)
- [src/Libraries/Nop.Services/ExportImport/IImportManager.cs](src/Libraries/Nop.Services/ExportImport/IImportManager.cs)
- [src/Libraries/Nop.Services/ExportImport/ImportManager.cs](src/Libraries/Nop.Services/ExportImport/ImportManager.cs)
- [src/Libraries/Nop.Services/ExportImport/ImportOrderMetadata.cs](src/Libraries/Nop.Services/ExportImport/ImportOrderMetadata.cs)
- [src/Libraries/Nop.Services/ExportImport/ImportProductMetadata.cs](src/Libraries/Nop.Services/ExportImport/ImportProductMetadata.cs)
- [src/Libraries/Nop.Services/ExportImport/WorkbookMetadata.cs](src/Libraries/Nop.Services/ExportImport/WorkbookMetadata.cs)
- [src/Libraries/Nop.Services/Orders/CheckoutAttributeFormatter.cs](src/Libraries/Nop.Services/Orders/CheckoutAttributeFormatter.cs)
- [src/Libraries/Nop.Services/Shipping/NopShippingDefaults.cs](src/Libraries/Nop.Services/Shipping/NopShippingDefaults.cs)
- [src/Libraries/Nop.Services/Topics/ITopicService.cs](src/Libraries/Nop.Services/Topics/ITopicService.cs)
- [src/Libraries/Nop.Services/Topics/NopTopicDefaults.cs](src/Libraries/Nop.Services/Topics/NopTopicDefaults.cs)
- [src/Libraries/Nop.Services/Topics/TopicService.cs](src/Libraries/Nop.Services/Topics/TopicService.cs)
- [src/Libraries/Nop.Services/Vendors/IVendorService.cs](src/Libraries/Nop.Services/Vendors/IVendorService.cs)
- [src/Libraries/Nop.Services/Vendors/VendorService.cs](src/Libraries/Nop.Services/Vendors/VendorService.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/BlogController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/BlogController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/CategoryController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/CategoryController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/CheckoutAttributeController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/CheckoutAttributeController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/CountryController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/CountryController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/LanguageController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/LanguageController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/ManufacturerController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/ManufacturerController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/ProductAttributeController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/ProductAttributeController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/SpecificationAttributeController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/SpecificationAttributeController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/IVendorModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/IVendorModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/ProductAttributeModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/ProductAttributeModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/SpecificationAttributeModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/SpecificationAttributeModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Catalog/AddAssociatedProductSearchModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Catalog/AddAssociatedProductSearchModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Catalog/ProductAttributeSearchModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Catalog/ProductAttributeSearchModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Catalog/TierPriceModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Catalog/TierPriceModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Vendors/AddCustomerToVendorModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Vendors/AddCustomerToVendorModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Vendors/VendorCustomerListModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Vendors/VendorCustomerListModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Vendors/VendorModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Vendors/VendorModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/AssociateProductToAttributeValuePopup.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/AssociateProductToAttributeValuePopup.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/AssociatedProductAddPopup.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/AssociatedProductAddPopup.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/CrossSellProductAddPopup.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/CrossSellProductAddPopup.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/ProductAttributeMappingCreate.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/ProductAttributeMappingCreate.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/ProductAttributeMappingEdit.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/ProductAttributeMappingEdit.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/ProductTags.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/ProductTags.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/RelatedProductAddPopup.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/RelatedProductAddPopup.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/RequiredProductAddPopup.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/RequiredProductAddPopup.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.CrossSellsProducts.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.CrossSellsProducts.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.Prices.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.Prices.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.ProductAttributes.Combinations.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.ProductAttributes.Combinations.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.ProductAttributes.Info.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.ProductAttributes.Info.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.ProductAttributes.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.ProductAttributes.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.RelatedProducts.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.RelatedProducts.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.SpecificationAttributes.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.SpecificationAttributes.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.StockQuantityHistory.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.StockQuantityHistory.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdateProductAttributeMapping.Values.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdateProductAttributeMapping.Values.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdateProductAttributeMapping.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdateProductAttributeMapping.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdateTierPrice.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdateTierPrice.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/ProductAttribute/List.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/ProductAttribute/List.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/ProductAttribute/_CreateOrUpdate.PredefinedValues.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/ProductAttribute/_CreateOrUpdate.PredefinedValues.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/ProductAttribute/_CreateOrUpdate.UsedByProducts.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/ProductAttribute/_CreateOrUpdate.UsedByProducts.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/SpecificationAttribute/List.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/SpecificationAttribute/List.cshtml)
- [src/Presentation/Nop.Web/Models/Catalog/VendorModel.cs](src/Presentation/Nop.Web/Models/Catalog/VendorModel.cs)
- [src/Presentation/Nop.Web/Models/Common/PagerModel.cs](src/Presentation/Nop.Web/Models/Common/PagerModel.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Localization/LocalizedEntityServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Localization/LocalizedEntityServiceTests.cs)

</details>



This document covers the core business logic services that power nopCommerce's product catalog functionality. These services handle all product management, category hierarchies, manufacturer relationships, inventory tracking, and catalog-related operations.

For information about pricing and tax calculation services, see [Pricing and Tax Calculation](3.3). For order management services, see [Order Management Services](3.2).

## Core Catalog Services Architecture

The catalog services form the backbone of nopCommerce's e-commerce functionality, providing a comprehensive set of business logic operations for managing products, categories, and manufacturers.

```mermaid
graph TB
    subgraph "Catalog_Services"
        ProductService["ProductService"]
        CategoryService["CategoryService"] 
        ManufacturerService["ManufacturerService"]
        ProductAttributeService["ProductAttributeService"]
        SpecificationAttributeService["SpecificationAttributeService"]
    end
    
    subgraph "Core_Dependencies"
        IRepository["IRepository&lt;T&gt;"]
        IStaticCacheManager["IStaticCacheManager"]
        IAclService["IAclService"]
        IStoreMappingService["IStoreMappingService"]
        ICustomerService["ICustomerService"]
        IWorkContext["IWorkContext"]
    end
    
    subgraph "Domain_Entities"
        Product["Product"]
        Category["Category"] 
        Manufacturer["Manufacturer"]
        ProductCategory["ProductCategory"]
        ProductManufacturer["ProductManufacturer"]
        ProductAttribute["ProductAttribute"]
        SpecificationAttribute["SpecificationAttribute"]
    end
    
    ProductService --> IRepository
    ProductService --> IStaticCacheManager
    ProductService --> IAclService
    
    CategoryService --> IRepository
    CategoryService --> IAclService
    
    ManufacturerService --> IRepository
    ManufacturerService --> IStoreMappingService
    
    ProductService --> Product
    CategoryService --> Category
    CategoryService --> ProductCategory
    ManufacturerService --> Manufacturer
    ManufacturerService --> ProductManufacturer
```

**Sources:** [src/Libraries/Nop.Services/Catalog/ProductService.cs:26-66](), [src/Libraries/Nop.Services/Catalog/CategoryService.cs:18-33](), [src/Libraries/Nop.Services/Catalog/ManufacturerService.cs:17-34](), [src/Libraries/Nop.Services/Catalog/ProductAttributeService.cs:15-30]()

## ProductService - Core Product Management

The `ProductService` class is the central service for all product-related operations, providing comprehensive functionality for product CRUD operations, inventory management, search capabilities, and related product handling.

### Key ProductService Operations

```mermaid
graph TD
    ProductService["ProductService"]
    
    subgraph "CRUD_Operations"
        GetProductByIdAsync["GetProductByIdAsync"]
        GetProductsByIdsAsync["GetProductsByIdsAsync"] 
        InsertProductAsync["InsertProductAsync"]
        UpdateProductAsync["UpdateProductAsync"]
        DeleteProductAsync["DeleteProductAsync"]
    end
    
    subgraph "Search_Filtering"
        SearchProductsAsync["SearchProductsAsync"]
        GetAllProductsDisplayedOnHomepageAsync["GetAllProductsDisplayedOnHomepageAsync"]
        GetProductsMarkedAsNewAsync["GetProductsMarkedAsNewAsync"]
        GetCategoryFeaturedProductsAsync["GetCategoryFeaturedProductsAsync"]
    end
    
    subgraph "Inventory_Management"
        AdjustInventoryAsync["AdjustInventoryAsync"]
        UpdateStockQuantityAsync["UpdateStockQuantityAsync"]
        GetTotalStockQuantityAsync["GetTotalStockQuantityAsync"]
    end
    
    subgraph "Product_Relationships"
        GetRelatedProductsByProductId1Async["GetRelatedProductsByProductId1Async"]
        GetCrossSellProductsByProductId1Async["GetCrossSellProductsByProductId1Async"]
        GetAssociatedProductsAsync["GetAssociatedProductsAsync"]
    end
    
    ProductService --> GetProductByIdAsync
    ProductService --> InsertProductAsync
    ProductService --> SearchProductsAsync
    ProductService --> AdjustInventoryAsync
    ProductService --> GetRelatedProductsByProductId1Async
```

**Sources:** [src/Libraries/Nop.Services/Catalog/IProductService.cs:14-160](), [src/Libraries/Nop.Services/Catalog/ProductService.cs:140-200]()

### Advanced Product Search Capabilities

The `SearchProductsAsync` method provides sophisticated product filtering with support for multiple criteria:

| Parameter | Purpose | Code Reference |
|-----------|---------|----------------|
| `categoryIds` | Filter by category hierarchy | [src/Libraries/Nop.Services/Catalog/IProductService.cs:139-139]() |
| `manufacturerIds` | Filter by manufacturer | [src/Libraries/Nop.Services/Catalog/IProductService.cs:140-140]() |
| `keywords` | Full-text search across multiple fields | [src/Libraries/Nop.Services/Catalog/IProductService.cs:150-150]() |
| `priceMin/priceMax` | Price range filtering | [src/Libraries/Nop.Services/Catalog/IProductService.cs:147-148]() |
| `filteredSpecOptions` | Specification attribute filtering | [src/Libraries/Nop.Services/Catalog/IProductService.cs:156-156]() |
| `orderBy` | Sort by criteria (position, price, name, date) | [src/Libraries/Nop.Services/Catalog/IProductService.cs:157-157]() |

**Sources:** [src/Libraries/Nop.Services/Catalog/IProductService.cs:135-158]()

## CategoryService - Hierarchical Category Management  

The `CategoryService` handles category operations including hierarchical structures, product-category mappings, and category-specific business rules.

### Category Hierarchy Management

```mermaid
graph TD
    CategoryService["CategoryService"]
    
    subgraph "Hierarchy_Operations"
        GetAllCategoriesAsync["GetAllCategoriesAsync"]
        GetAllCategoriesByParentCategoryIdAsync["GetAllCategoriesByParentCategoryIdAsync"]
        GetChildCategoryIdsAsync["GetChildCategoryIdsAsync"]
        SortCategoriesForTree["SortCategoriesForTree"]
    end
    
    subgraph "Category_Product_Mapping"
        GetProductCategoriesByProductIdAsync["GetProductCategoriesByProductIdAsync"]
        InsertProductCategoryAsync["InsertProductCategoryAsync"]
        DeleteProductCategoryAsync["DeleteProductCategoryAsync"]
    end
    
    subgraph "Access_Control"
        CanVendorAddProductsAsync["CanVendorAddProductsAsync"]
        ApplyStoreMapping["ApplyStoreMapping"]
        ApplyAcl["ApplyAcl"]
    end
    
    CategoryService --> GetAllCategoriesAsync
    CategoryService --> SortCategoriesForTree
    CategoryService --> GetProductCategoriesByProductIdAsync
    CategoryService --> CanVendorAddProductsAsync
```

**Sources:** [src/Libraries/Nop.Services/Catalog/CategoryService.cs:119-156](), [src/Libraries/Nop.Services/Catalog/ICategoryService.cs:11-160]()

### Category Tree Sorting Algorithm

The category service implements a tree sorting algorithm in the `SortCategoriesForTree` method that maintains hierarchical relationships using an `ILookup<int, Category>` to group by parent ID while handling orphaned categories.

**Sources:** [src/Libraries/Nop.Services/Catalog/CategoryService.cs:119-156]()

## ManufacturerService - Brand and Manufacturer Management

The `ManufacturerService` manages manufacturer entities and their relationships with products, including discount applications and access control.

| Operation | Method | Purpose |
|-----------|--------|---------|
| **CRUD Operations** | `GetManufacturerByIdAsync`, `InsertManufacturerAsync`, `DeleteManufacturerAsync` | Basic manufacturer management |
| **Product Relationships** | `GetProductManufacturersByProductIdAsync` | Manage product-manufacturer mappings |
| **Discount Management** | `GetAppliedManufacturerIdsAsync`, `ClearDiscountManufacturerMappingAsync` | Handle manufacturer-specific discounts |

**Sources:** [src/Libraries/Nop.Services/Catalog/ManufacturerService.cs:77-168](), [src/Libraries/Nop.Services/Catalog/IManufacturerService.cs:15-100]()

## Product Attributes and Specifications

Attributes allow for product variations (size, color) and technical details (RAM, CPU).

### Attributes Data Flow

```mermaid
sequenceDiagram
    participant Admin as "Admin/Public Store"
    participant PAS as "ProductAttributeService"
    participant SAS as "SpecificationAttributeService"
    participant Repo as "IRepository"

    Admin->>PAS: GetProductAttributeMappingsByProductIdAsync(id)
    PAS->>Repo: query ProductAttributeMapping table
    Repo-->>PAS: List of mappings
    PAS-->>Admin: Mappings with attributes

    Admin->>SAS: GetProductSpecificationAttributesAsync(productId)
    SAS->>Repo: join SpecificationAttribute + Option + ProductSpec
    Repo-->>SAS: List of specs
    SAS-->>Admin: Product specifications
```

**Sources:** [src/Libraries/Nop.Services/Catalog/ProductAttributeService.cs:250-270](), [src/Libraries/Nop.Services/Catalog/SpecificationAttributeService.cs:146-161]()

## Import and Export Management

Catalog data can be moved in and out of the system via `ExportManager` and `ImportManager`, which handle complex mappings for Excel and XML formats.

- **ExportManager**: Uses `ClosedXML` to generate Excel files. It iterates through products and uses `PropertyManager` to map entity properties to spreadsheet columns.
- **ImportManager**: Parses uploaded files, identifies products by SKU or ID, and handles related data like images, categories, and attributes.

**Sources:** [src/Libraries/Nop.Services/ExportImport/ExportManager.cs:49-141](), [src/Libraries/Nop.Services/ExportImport/ImportManager.cs:46-141]()

## Caching and Performance Optimization

All catalog services implement extensive caching strategies using `IStaticCacheManager` to optimize database queries:

- **Product caching**: Uses keys like `NopCatalogDefaults.ProductsByIdCacheKey`.
- **Category caching**: Hierarchies and trees are cached to avoid recursive DB calls.
- **Cache Invalidation**: Modified entities trigger cache clearing via the `EntityRepository` and event consumers.

**Sources:** [src/Libraries/Nop.Services/Catalog/ProductService.cs:59](), [src/Libraries/Nop.Services/Catalog/CategoryService.cs:29](), [src/Libraries/Nop.Services/Catalog/ManufacturerService.cs:30]()

## Access Control and Multi-Store Support

The catalog services implement comprehensive security and multi-store functionality:

- **ACL (Access Control Lists)**: Customer role-based access to products and categories via `IAclService.ApplyAcl`.
- **Store Mapping**: Multi-store support allowing entities to be restricted to specific stores via `IStoreMappingService.ApplyStoreMapping`.
- **Vendor Restrictions**: `CategoryService.CanVendorAddProductsAsync` ensures vendors only interact with authorized categories.

**Sources:** [src/Libraries/Nop.Services/Catalog/CategoryService.cs:168-180](), [src/Libraries/Nop.Services/Catalog/ProductService.cs:31](), [src/Libraries/Nop.Services/Catalog/ManufacturerService.cs:22]()

---

# Page: Order Management Services

# Order Management Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Libraries/Nop.Core/Domain/Customers/Customer.cs](src/Libraries/Nop.Core/Domain/Customers/Customer.cs)
- [src/Libraries/Nop.Core/Domain/Orders/GiftCard.cs](src/Libraries/Nop.Core/Domain/Orders/GiftCard.cs)
- [src/Libraries/Nop.Services/Customers/CustomerReportService.cs](src/Libraries/Nop.Services/Customers/CustomerReportService.cs)
- [src/Libraries/Nop.Services/Customers/CustomerService.cs](src/Libraries/Nop.Services/Customers/CustomerService.cs)
- [src/Libraries/Nop.Services/Customers/ICustomerReportService.cs](src/Libraries/Nop.Services/Customers/ICustomerReportService.cs)
- [src/Libraries/Nop.Services/Customers/ICustomerService.cs](src/Libraries/Nop.Services/Customers/ICustomerService.cs)
- [src/Libraries/Nop.Services/Orders/GiftCardService.cs](src/Libraries/Nop.Services/Orders/GiftCardService.cs)
- [src/Libraries/Nop.Services/Orders/IGiftCardService.cs](src/Libraries/Nop.Services/Orders/IGiftCardService.cs)
- [src/Libraries/Nop.Services/Orders/IOrderReportService.cs](src/Libraries/Nop.Services/Orders/IOrderReportService.cs)
- [src/Libraries/Nop.Services/Orders/IOrderService.cs](src/Libraries/Nop.Services/Orders/IOrderService.cs)
- [src/Libraries/Nop.Services/Orders/OrderReportService.cs](src/Libraries/Nop.Services/Orders/OrderReportService.cs)
- [src/Libraries/Nop.Services/Orders/OrderService.cs](src/Libraries/Nop.Services/Orders/OrderService.cs)
- [src/Libraries/Nop.Services/Shipping/IShipmentService.cs](src/Libraries/Nop.Services/Shipping/IShipmentService.cs)
- [src/Libraries/Nop.Services/Shipping/ShipmentService.cs](src/Libraries/Nop.Services/Shipping/ShipmentService.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/ReportController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/ReportController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/ReportModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/ReportModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Reports/SalesSummarySearchModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Reports/SalesSummarySearchModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Report/BestCustomersByNumberOfOrders.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Report/BestCustomersByNumberOfOrders.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Report/BestCustomersByOrderTotal.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Report/BestCustomersByOrderTotal.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Report/Bestsellers.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Report/Bestsellers.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Report/CountrySales.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Report/CountrySales.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Report/LowStock.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Report/LowStock.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Report/NeverSold.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Report/NeverSold.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Report/RegisteredCustomers.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Report/RegisteredCustomers.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Report/SalesSummary.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Report/SalesSummary.cshtml)

</details>



This page provides a technical deep dive into the services powering order processing, shopping carts, shipments, and reporting in nopCommerce. These services manage the complete lifecycle of a transaction, from initial item selection to final delivery and reporting.

## Core Services Architecture

The order management system is built around several specialized services that interact with the data layer via repositories and coordinate with other business domains like Catalog and Customers.

### Service Coordination Diagram
The following diagram illustrates how the primary order services interact with core domain entities and supporting infrastructure.

```mermaid
graph TB
    subgraph "Order Core Services"
        OS["OrderService<br/>IOrderService"]
        ORS["OrderReportService<br/>IOrderReportService"]
        GCS["GiftCardService<br/>IGiftCardService"]
    end
    
    subgraph "Fulfillment Services"
        SS["ShipmentService<br/>IShipmentService"]
    end

    subgraph "Data Layer (Code Entities)"
        R_Order["IRepository<Order>"]
        R_OI["IRepository<OrderItem>"]
        R_Ship["IRepository<Shipment>"]
        R_GC["IRepository<GiftCard>"]
    end

    subgraph "External Dependencies"
        CS["CustomerService"]
        PS["ProductService"]
    end

    OS --> R_Order
    OS --> R_OI
    ORS --> R_Order
    ORS --> R_OI
    ORS --> PS
    GCS --> R_GC
    GCS --> CS
    SS --> R_Ship
    SS --> R_Order
    
    OS -.-> SS
```

**Sources:** [src/Libraries/Nop.Services/Orders/OrderService.cs:19-66](), [src/Libraries/Nop.Services/Orders/OrderReportService.cs:20-73](), [src/Libraries/Nop.Services/Orders/GiftCardService.cs:13-37](), [src/Libraries/Nop.Services/Shipping/ShipmentService.cs:15-49]()

## Order Lifecycle Management

The `OrderService` handles the retrieval, persistence, and status management of orders. It serves as the primary interface for any operation involving the `Order` entity.

### Key Order Operations

| Method | Description | Implementation Detail |
| :--- | :--- | :--- |
| `GetOrderByIdAsync` | Retrieves a single order. | Uses `shortTermCache` for performance optimization. [src/Libraries/Nop.Services/Orders/OrderService.cs:120-123]() |
| `SearchOrdersAsync` | Complex filtering of orders. | Supports filtering by Store, Vendor, Customer, Product, Status, and Date. [src/Libraries/Nop.Services/Orders/OrderService.cs:108-115]() |
| `GetOrderItemsAsync` | Gets items for a specific order. | Can filter by shipment enablement and vendor. [src/Libraries/Nop.Services/Orders/OrderService.cs:220-224]() |
| `DeleteOrderAsync` | Soft-deletes an order. | Marks the `Deleted` flag and triggers event publishing. [src/Libraries/Nop.Services/Orders/OrderService.cs:79]() |

### Order Search Logic
The `SearchOrdersAsync` method builds a dynamic query against the `Order` table, joining with `OrderItem` and `Address` when specific filters (like Product ID or Billing Country) are provided.

**Sources:** [src/Libraries/Nop.Services/Orders/OrderService.cs:186-218](), [src/Libraries/Nop.Services/Orders/IOrderService.cs:108-115]()

## Shipment and Fulfillment

Shipment management is decoupled from the main order service to handle partial shipping and multi-warehouse scenarios via `ShipmentService`.

### Shipment Processing Flow

```mermaid
sequenceDiagram
    participant OS as "OrderService"
    participant SS as "ShipmentService"
    participant R_Ship as "IRepository<Shipment>"
    
    OS->>OS: "HasItemsToAddToShipmentAsync(order)"
    Note over OS: "Checks if order items quantity > shipped quantity"
    OS->>SS: "InsertShipmentAsync(shipment)"
    SS->>R_Ship: "InsertAsync(shipment)"
    SS-->>OS: "Shipment Created"
    
    rect rgb(240, 240, 240)
    Note right of SS: "Tracking and Status Updates"
    SS->>SS: "GetShipmentTrackerAsync(shipment)"
    end
```

**Sources:** [src/Libraries/Nop.Services/Orders/OrderService.cs:78-104](), [src/Libraries/Nop.Services/Shipping/ShipmentService.cs:87-163]()

### Shipment Capabilities
- **Partial Shipping**: Orders can have multiple shipments. The system tracks `Quantity` in `ShipmentItem` relative to the `OrderItem`. [src/Libraries/Nop.Services/Shipping/IShipmentService.cs:144-155]()
- **Tracking**: Integration with shipping providers via `IShipmentTracker`. [src/Libraries/Nop.Services/Shipping/ShipmentService.cs:158-165]()
- **Warehouse Integration**: Shipments can be filtered by `WarehouseId`. [src/Libraries/Nop.Services/Shipping/ShipmentService.cs:69]()

## Order Reporting and Analytics

The `OrderReportService` provides aggregated data for the admin dashboard and specialized reports. It uses optimized LINQ queries to join orders, products, and categories.

### Report Types and Data Flow

| Report Method | Code Entity Association | Purpose |
| :--- | :--- | :--- |
| `BestSellersReportAsync` | `OrderItem` + `Product` | Identifies top-selling products by quantity or total amount. [src/Libraries/Nop.Services/Orders/OrderReportService.cs:127-138]() |
| `SalesSummaryReportAsync` | `Order` + `OrderItem` | Aggregates sales by Day, Week, or Month. [src/Libraries/Nop.Services/Orders/OrderReportService.cs:91-104]() |
| `GetCountryReportAsync` | `Order` + `Address` | Sales distribution by billing country. [src/Libraries/Nop.Services/Orders/OrderReportService.cs:27-29]() |

### Admin Integration
The `ReportController` in the Admin area uses the `ReportModelFactory` to bridge these services to the UI.

```mermaid
graph LR
    RC["ReportController<br/>(Admin)"] --> RMF["ReportModelFactory"]
    RMF --> ORS["OrderReportService"]
    ORS --> DB[("Database<br/>(linq2db)")]
```

**Sources:** [src/Presentation/Nop.Web/Areas/Admin/Controllers/ReportController.cs:131-143](), [src/Presentation/Nop.Web/Areas/Admin/Factories/ReportModelFactory.cs:74-103]()

## Gift Cards and Recurring Payments

### Gift Cards
The `GiftCardService` manages the lifecycle of virtual and physical gift cards.
- **Activation**: Gift cards are usually activated when the parent order is paid.
- **Usage History**: Tracked via `GiftCardUsageHistory`.
- **Validation**: `GetActiveGiftCardsAppliedByCustomerAsync` ensures only valid, non-exhausted cards are used during checkout.

**Sources:** [src/Libraries/Nop.Services/Orders/GiftCardService.cs:82-122](), [src/Libraries/Nop.Services/Orders/GiftCardService.cs:174-180]()

### Recurring Payments
Managed within `OrderService`, recurring payments allow for automated billing cycles.
- **History**: `RecurringPaymentHistory` stores the results of each cycle attempt.
- **Status**: Tracked via `IsActive` on the `RecurringPayment` entity.

**Sources:** [src/Libraries/Nop.Services/Orders/OrderService.cs:32-33](), [src/Libraries/Nop.Services/Orders/OrderService.cs:50-51]()

## Customer Integration

Order management relies heavily on `CustomerService` for identity and address management.

- **Guest vs Registered**: Orders are associated with a `CustomerId`. [src/Libraries/Nop.Core/Domain/Customers/Customer.cs:229-234]()
- **Shopping Cart Persistence**: The `Customer` entity has a `HasShoppingCartItems` flag to optimize performance by avoiding unnecessary joins when a cart is empty. [src/Libraries/Nop.Core/Domain/Customers/Customer.cs:169]()
- **Address Book**: Orders reference `BillingAddressId` and `ShippingAddressId` which are mapped to the customer. [src/Libraries/Nop.Core/Domain/Customers/Customer.cs:234]()

**Sources:** [src/Libraries/Nop.Services/Customers/CustomerService.cs:34-44](), [src/Libraries/Nop.Core/Domain/Customers/Customer.cs:162-170]()

---

# Page: Pricing and Tax Calculation

# Pricing and Tax Calculation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Libraries/Nop.Core/Domain/Customers/CustomerNameFormat.cs](src/Libraries/Nop.Core/Domain/Customers/CustomerNameFormat.cs)
- [src/Libraries/Nop.Core/Domain/Customers/PasswordFormat.cs](src/Libraries/Nop.Core/Domain/Customers/PasswordFormat.cs)
- [src/Libraries/Nop.Core/Domain/Customers/UserRegistrationType.cs](src/Libraries/Nop.Core/Domain/Customers/UserRegistrationType.cs)
- [src/Libraries/Nop.Core/Domain/Directory/Currency.cs](src/Libraries/Nop.Core/Domain/Directory/Currency.cs)
- [src/Libraries/Nop.Core/Domain/Directory/ExchangeRate.cs](src/Libraries/Nop.Core/Domain/Directory/ExchangeRate.cs)
- [src/Libraries/Nop.Core/Domain/Localization/Language.cs](src/Libraries/Nop.Core/Domain/Localization/Language.cs)
- [src/Libraries/Nop.Core/Domain/Media/Download.cs](src/Libraries/Nop.Core/Domain/Media/Download.cs)
- [src/Libraries/Nop.Core/Domain/Media/PictureType.cs](src/Libraries/Nop.Core/Domain/Media/PictureType.cs)
- [src/Libraries/Nop.Core/Domain/Orders/OrderStatus.cs](src/Libraries/Nop.Core/Domain/Orders/OrderStatus.cs)
- [src/Libraries/Nop.Core/Domain/Orders/ReturnRequestStatus.cs](src/Libraries/Nop.Core/Domain/Orders/ReturnRequestStatus.cs)
- [src/Libraries/Nop.Core/Domain/Payments/PaymentStatus.cs](src/Libraries/Nop.Core/Domain/Payments/PaymentStatus.cs)
- [src/Libraries/Nop.Core/Domain/Shipping/ShippingStatus.cs](src/Libraries/Nop.Core/Domain/Shipping/ShippingStatus.cs)
- [src/Libraries/Nop.Core/Domain/Tax/TaxSettings.cs](src/Libraries/Nop.Core/Domain/Tax/TaxSettings.cs)
- [src/Libraries/Nop.Services/Catalog/IPriceCalculationService.cs](src/Libraries/Nop.Services/Catalog/IPriceCalculationService.cs)
- [src/Libraries/Nop.Services/Catalog/IPriceFormatter.cs](src/Libraries/Nop.Services/Catalog/IPriceFormatter.cs)
- [src/Libraries/Nop.Services/Catalog/PriceCalculationService.cs](src/Libraries/Nop.Services/Catalog/PriceCalculationService.cs)
- [src/Libraries/Nop.Services/Catalog/PriceFormatter.cs](src/Libraries/Nop.Services/Catalog/PriceFormatter.cs)
- [src/Libraries/Nop.Services/Directory/CurrencyService.cs](src/Libraries/Nop.Services/Directory/CurrencyService.cs)
- [src/Libraries/Nop.Services/Directory/ICurrencyService.cs](src/Libraries/Nop.Services/Directory/ICurrencyService.cs)
- [src/Libraries/Nop.Services/Directory/IExchangeRateProvider.cs](src/Libraries/Nop.Services/Directory/IExchangeRateProvider.cs)
- [src/Libraries/Nop.Services/Directory/IMeasureService.cs](src/Libraries/Nop.Services/Directory/IMeasureService.cs)
- [src/Libraries/Nop.Services/Directory/MeasureService.cs](src/Libraries/Nop.Services/Directory/MeasureService.cs)
- [src/Libraries/Nop.Services/Discounts/DiscountService.cs](src/Libraries/Nop.Services/Discounts/DiscountService.cs)
- [src/Libraries/Nop.Services/Discounts/IDiscountService.cs](src/Libraries/Nop.Services/Discounts/IDiscountService.cs)
- [src/Libraries/Nop.Services/Localization/LanguageService.cs](src/Libraries/Nop.Services/Localization/LanguageService.cs)
- [src/Libraries/Nop.Services/Media/DownloadService.cs](src/Libraries/Nop.Services/Media/DownloadService.cs)
- [src/Libraries/Nop.Services/Media/IDownloadService.cs](src/Libraries/Nop.Services/Media/IDownloadService.cs)
- [src/Libraries/Nop.Services/Payments/IPaymentService.cs](src/Libraries/Nop.Services/Payments/IPaymentService.cs)
- [src/Libraries/Nop.Services/Payments/PaymentMethodType.cs](src/Libraries/Nop.Services/Payments/PaymentMethodType.cs)
- [src/Libraries/Nop.Services/Payments/PaymentService.cs](src/Libraries/Nop.Services/Payments/PaymentService.cs)
- [src/Libraries/Nop.Services/Payments/RecurringPaymentType.cs](src/Libraries/Nop.Services/Payments/RecurringPaymentType.cs)
- [src/Libraries/Nop.Services/Shipping/IShippingRateComputationMethod.cs](src/Libraries/Nop.Services/Shipping/IShippingRateComputationMethod.cs)
- [src/Libraries/Nop.Services/Shipping/IShippingService.cs](src/Libraries/Nop.Services/Shipping/IShippingService.cs)
- [src/Libraries/Nop.Services/Shipping/ShippingService.cs](src/Libraries/Nop.Services/Shipping/ShippingService.cs)
- [src/Libraries/Nop.Services/Tax/ITaxProvider.cs](src/Libraries/Nop.Services/Tax/ITaxProvider.cs)
- [src/Libraries/Nop.Services/Tax/ITaxService.cs](src/Libraries/Nop.Services/Tax/ITaxService.cs)
- [src/Libraries/Nop.Services/Tax/TaxCategoryService.cs](src/Libraries/Nop.Services/Tax/TaxCategoryService.cs)
- [src/Libraries/Nop.Services/Tax/TaxService.cs](src/Libraries/Nop.Services/Tax/TaxService.cs)
- [src/Plugins/Nop.Plugin.Payments.Manual/TransactMode.cs](src/Plugins/Nop.Plugin.Payments.Manual/TransactMode.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Settings/TaxSettingsModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Settings/TaxSettingsModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Setting/_Tax.VAT.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Setting/_Tax.VAT.cshtml)

</details>



## Purpose and Scope

This document details the pricing and tax calculation system in nopCommerce, which is responsible for determining product prices, applying discounts, calculating taxes, and computing shipping costs. It explains the core services that handle these calculations and how they interact with each other to provide accurate pricing information throughout the application.

## System Overview

The pricing and tax calculation system consists of several interdependent services that work together to compute final prices. The main components are:

```mermaid
flowchart TD
    A["PriceCalculationService"] --> B["DiscountService"]
    A --> C["CurrencyService"]
    D["TaxService"] --> A
    D --> E["TaxSettings"]
    F["ShippingService"] --> A
    F --> D
    B --> G["DiscountRequirement"]
```

Sources:
- [src/Libraries/Nop.Services/Catalog/PriceCalculationService.cs:16-56]()
- [src/Libraries/Nop.Services/Discounts/DiscountService.cs:18-61]()
- [src/Libraries/Nop.Services/Tax/TaxService.cs:22-83]()
- [src/Libraries/Nop.Services/Shipping/ShippingService.cs:21-82]()

## Price Calculation

### Price Calculation Flow

The `PriceCalculationService` is the central component for calculating product prices. It considers various factors including base price, tier pricing, discounts, and additional charges.

```mermaid
sequenceDiagram
    participant Client
    participant PriceCalculation as "PriceCalculationService"
    participant Discount as "DiscountService"
    participant Product as "ProductService"
    
    Client->>PriceCalculation: GetFinalPriceAsync(product, customer, store)
    Note over PriceCalculation: Check cache
    PriceCalculation->>Product: GetPreferredTierPriceAsync()
    Product-->>PriceCalculation: TierPrice (if applicable)
    Note over PriceCalculation: Apply additional charges
    Note over PriceCalculation: Handle rental pricing (if applicable)
    PriceCalculation->>Discount: GetDiscountAmount()
    Discount-->>PriceCalculation: Applied discount amount
    Note over PriceCalculation: Calculate final price
    PriceCalculation-->>Client: FinalPrice result
```

Sources:
- [src/Libraries/Nop.Services/Catalog/PriceCalculationService.cs:268-403]()
- [src/Libraries/Nop.Services/Catalog/IPriceCalculationService.cs:12-82]()

### Getting Final Product Price

The `GetFinalPriceAsync` method is the primary entry point for calculating a product's final price. The implementation follows these steps:

1.  **Input Handling**: Accepts `Product`, `Customer`, `Store`, and optional parameters like `overriddenProductPrice`, `additionalCharge`, and `quantity` [src/Libraries/Nop.Services/Catalog/PriceCalculationService.cs:268-275]().
2.  **Initial Price**: Starts with the base product price or the overridden price if provided [src/Libraries/Nop.Services/Catalog/PriceCalculationService.cs:302-303]().
3.  **Tier Pricing**: Evaluates `TierPrice` records associated with the product based on the customer's role and requested quantity [src/Libraries/Nop.Services/Catalog/PriceCalculationService.cs:321-325]().
4.  **Attribute Adjustments**: Adds `additionalCharge` which typically includes price adjustments from selected product attributes [src/Libraries/Nop.Services/Catalog/PriceCalculationService.cs:342]().
5.  **Discount Application**: If `includeDiscounts` is true, it calls `GetDiscountAmount` to find the best applicable discount among those assigned to the product, its categories, or manufacturers [src/Libraries/Nop.Services/Catalog/PriceCalculationService.cs:365-375]().
6.  **Rounding**: Finalizes the value using `RoundPriceAsync` based on currency settings [src/Libraries/Nop.Services/Catalog/PriceCalculationService.cs:398]().

Sources:
- [src/Libraries/Nop.Services/Catalog/PriceCalculationService.cs:268-403]()
- [src/Libraries/Nop.Services/Catalog/IPriceCalculationService.cs:74-82]()

### Product Attribute Price Adjustments

The system calculates price adjustments for product attributes via `GetProductAttributeValuePriceAdjustmentAsync`. It supports:
- **Fixed Adjustments**: A static decimal value added to the price.
- **Percentage Adjustments**: A percentage of the base price added to the total.
- **Associated Products**: If an attribute is of type `AssociatedToProduct`, the price of the linked product (multiplied by its quantity) is used as the adjustment [src/Libraries/Nop.Services/Catalog/PriceCalculationService.cs:445-494]().

Sources:
- [src/Libraries/Nop.Services/Catalog/PriceCalculationService.cs:445-494]()

### Price Rounding and Currency Handling

Currency handling is managed by `CurrencyService`, which supports conversions between the primary store currency and target currencies [src/Libraries/Nop.Services/Directory/CurrencyService.cs:179-210](). Rounding is performed by `PriceCalculationService` using the `RoundingType` enumeration:

| Rounding Type | Implementation Detail |
| :--- | :--- |
| `Rounding001` | Standard `Math.Round(value, 2)` [src/Libraries/Nop.Services/Catalog/PriceCalculationService.cs:557](). |
| `Rounding005Up/Down` | Rounds to the nearest 0.05 interval [src/Libraries/Nop.Services/Catalog/PriceCalculationService.cs:560-561](). |
| `Rounding1` | Rounds to the nearest whole integer [src/Libraries/Nop.Services/Catalog/PriceCalculationService.cs:581](). |

Sources:
- [src/Libraries/Nop.Services/Catalog/PriceCalculationService.cs:505-586]()
- [src/Libraries/Nop.Services/Directory/CurrencyService.cs:157-210]()

## Discount System

### Discount Validation and Application

Discounts are managed by `DiscountService`. Before a discount is applied, it must pass several validation layers:

```mermaid
flowchart TD
    A["ValidateDiscountAsync"] --> B{"Is Active?"}
    B -->|No| K["Invalid"]
    B -->|Yes| C{"Requires Coupon?"}
    C -->|No| D{"Check Date Range"}
    C -->|Yes| E{"Valid Coupon?"}
    E -->|No| K
    E -->|Yes| D
    D -->|Outside Range| K
    D -->|In Range| F{"Check Limitations"}
    F -->|Exceeded| K
    F -->|Not Exceeded| G{"GetValidationResultAsync"}
    G --> H{"Check Plugin Rules"}
    H -->|Not Met| K
    H -->|Met| I["Valid Discount"]
```

The `GetValidationResultAsync` method iterates through `DiscountRequirement` entities. These can be grouped using `RequirementGroupInteractionType` (AND/OR) and are processed by specific requirement rule plugins [src/Libraries/Nop.Services/Discounts/DiscountService.cs:79-137]().

Sources:
- [src/Libraries/Nop.Services/Discounts/DiscountService.cs:79-137]()
- [src/Libraries/Nop.Services/Discounts/DiscountService.cs:472-607]()

### Preferred Discount Selection

When multiple discounts are valid, `GetPreferredDiscount` determines the optimal combination or single discount that provides the maximum benefit to the customer [src/Libraries/Nop.Services/Discounts/DiscountService.cs:229-278]().

Sources:
- [src/Libraries/Nop.Services/Discounts/DiscountService.cs:229-278]()

## Tax Calculation

### Tax Calculation Process

The `TaxService` orchestrates tax logic by interacting with `ITaxProvider` plugins. The process starts by preparing a `TaxRateRequest`:

1.  **Address Selection**: Determines the address for calculation based on `TaxSettings.TaxBasedOn` (Shipping, Billing, or Default) [src/Libraries/Nop.Services/Tax/TaxService.cs:154-175]().
2.  **Pickup Points**: If enabled, the address of the selected pickup point overrides standard address logic [src/Libraries/Nop.Services/Tax/TaxService.cs:157-166]().
3.  **Tax Provider**: Loads the active tax provider plugin (e.g., Fixed Rate, Avalara) via `ITaxPluginManager` [src/Libraries/Nop.Services/Tax/TaxService.cs:38-42]().
4.  **Exemptions**: Checks if the customer, product, or category is marked as tax-exempt [src/Libraries/Nop.Services/Tax/TaxService.cs:389-425]().

Sources:
- [src/Libraries/Nop.Services/Tax/TaxService.cs:140-280]()
- [src/Libraries/Nop.Services/Tax/TaxService.cs:389-425]()

### VAT and International Tax

The service includes dedicated logic for **VAT (Value Added Tax)**:
- **VAT Number Validation**: Validates VAT numbers via `ICheckVatService` [src/Libraries/Nop.Services/Tax/TaxService.cs:291-325]().
- **EU VAT Rules**: Handles zero-rated tax for B2B transactions within the EU if the customer provides a valid VAT number [src/Libraries/Nop.Services/Tax/TaxService.cs:330-372]().

Sources:
- [src/Libraries/Nop.Services/Tax/TaxService.cs:291-372]()

## Shipping and Payment Fees

### Shipping Cost Computation

`ShippingService` calculates costs by creating `GetShippingOptionRequest` objects from the shopping cart. It aggregates weight and dimensions across all items, accounting for:
- **Associated Products**: Dimensions of bundled items [src/Libraries/Nop.Services/Shipping/ShippingService.cs:135-168]().
- **Free Shipping**: Items marked as free shipping are excluded from weight totals if configured [src/Libraries/Nop.Services/Shipping/ShippingService.cs:186-200]().
- **Multiple Locations**: Handles shipping from different warehouses [src/Libraries/Nop.Services/Shipping/ShippingService.cs:521-530]().

Sources:
- [src/Libraries/Nop.Services/Shipping/ShippingService.cs:135-168]()
- [src/Libraries/Nop.Services/Shipping/ShippingService.cs:646-784]()

### Payment Handling Fees

`PaymentService` calculates additional handling fees using `GetAdditionalHandlingFeeAsync`. This fee is retrieved from the payment plugin and then passed through `PriceCalculationService.RoundPriceAsync` if rounding is enabled [src/Libraries/Nop.Services/Payments/PaymentService.cs:140-160]().

Sources:
- [src/Libraries/Nop.Services/Payments/PaymentService.cs:140-160]()

## Price Formatting

The `PriceFormatter` service converts decimal values into localized strings. It uses the `Currency` entity's `CustomFormatting` or `DisplayLocale` to apply the correct currency symbol and decimal separators [src/Libraries/Nop.Services/Catalog/PriceFormatter.cs:58-85](). It also appends tax suffixes (e.g., "incl tax") based on the `TaxDisplayType` [src/Libraries/Nop.Services/Catalog/PriceFormatter.cs:155-173]().

Sources:
- [src/Libraries/Nop.Services/Catalog/PriceFormatter.cs:58-85]()
- [src/Libraries/Nop.Services/Catalog/PriceFormatter.cs:138-173]()

---

# Page: Messaging and Notification System

# Messaging and Notification System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Libraries/Nop.Core/Domain/Logging/ActivityLog.cs](src/Libraries/Nop.Core/Domain/Logging/ActivityLog.cs)
- [src/Libraries/Nop.Core/Domain/Logging/ActivityLogType.cs](src/Libraries/Nop.Core/Domain/Logging/ActivityLogType.cs)
- [src/Libraries/Nop.Core/Domain/Messages/AdditionalTokensAddedEvent.cs](src/Libraries/Nop.Core/Domain/Messages/AdditionalTokensAddedEvent.cs)
- [src/Libraries/Nop.Core/Domain/Messages/Campaign.cs](src/Libraries/Nop.Core/Domain/Messages/Campaign.cs)
- [src/Libraries/Nop.Core/Domain/Messages/CampaignAdditionalTokensAddedEvent.cs](src/Libraries/Nop.Core/Domain/Messages/CampaignAdditionalTokensAddedEvent.cs)
- [src/Libraries/Nop.Core/Domain/Messages/MessageTemplateSystemNames.cs](src/Libraries/Nop.Core/Domain/Messages/MessageTemplateSystemNames.cs)
- [src/Libraries/Nop.Core/Domain/Messages/QueuedEmail.cs](src/Libraries/Nop.Core/Domain/Messages/QueuedEmail.cs)
- [src/Libraries/Nop.Services/Common/IPdfService.cs](src/Libraries/Nop.Services/Common/IPdfService.cs)
- [src/Libraries/Nop.Services/Common/KeepAliveMiddleware.cs](src/Libraries/Nop.Services/Common/KeepAliveMiddleware.cs)
- [src/Libraries/Nop.Services/Common/KeepAliveTask.cs](src/Libraries/Nop.Services/Common/KeepAliveTask.cs)
- [src/Libraries/Nop.Services/Common/PdfService.cs](src/Libraries/Nop.Services/Common/PdfService.cs)
- [src/Libraries/Nop.Services/Customers/DeleteGuestsTask.cs](src/Libraries/Nop.Services/Customers/DeleteGuestsTask.cs)
- [src/Libraries/Nop.Services/Directory/UpdateExchangeRateTask.cs](src/Libraries/Nop.Services/Directory/UpdateExchangeRateTask.cs)
- [src/Libraries/Nop.Services/Installation/InstallUrlMiddleware.cs](src/Libraries/Nop.Services/Installation/InstallUrlMiddleware.cs)
- [src/Libraries/Nop.Services/Logging/CustomerActivityService.cs](src/Libraries/Nop.Services/Logging/CustomerActivityService.cs)
- [src/Libraries/Nop.Services/Logging/DefaultLogger.cs](src/Libraries/Nop.Services/Logging/DefaultLogger.cs)
- [src/Libraries/Nop.Services/Logging/ICustomerActivityService.cs](src/Libraries/Nop.Services/Logging/ICustomerActivityService.cs)
- [src/Libraries/Nop.Services/Logging/ILogger.cs](src/Libraries/Nop.Services/Logging/ILogger.cs)
- [src/Libraries/Nop.Services/Messages/CampaignService.cs](src/Libraries/Nop.Services/Messages/CampaignService.cs)
- [src/Libraries/Nop.Services/Messages/EmailAccountService.cs](src/Libraries/Nop.Services/Messages/EmailAccountService.cs)
- [src/Libraries/Nop.Services/Messages/EmailSender.cs](src/Libraries/Nop.Services/Messages/EmailSender.cs)
- [src/Libraries/Nop.Services/Messages/ICampaignService.cs](src/Libraries/Nop.Services/Messages/ICampaignService.cs)
- [src/Libraries/Nop.Services/Messages/IEmailAccountService.cs](src/Libraries/Nop.Services/Messages/IEmailAccountService.cs)
- [src/Libraries/Nop.Services/Messages/IEmailSender.cs](src/Libraries/Nop.Services/Messages/IEmailSender.cs)
- [src/Libraries/Nop.Services/Messages/IMessageTemplateService.cs](src/Libraries/Nop.Services/Messages/IMessageTemplateService.cs)
- [src/Libraries/Nop.Services/Messages/IMessageTokenProvider.cs](src/Libraries/Nop.Services/Messages/IMessageTokenProvider.cs)
- [src/Libraries/Nop.Services/Messages/IQueuedEmailService.cs](src/Libraries/Nop.Services/Messages/IQueuedEmailService.cs)
- [src/Libraries/Nop.Services/Messages/IWorkflowMessageService.cs](src/Libraries/Nop.Services/Messages/IWorkflowMessageService.cs)
- [src/Libraries/Nop.Services/Messages/MessageTemplateService.cs](src/Libraries/Nop.Services/Messages/MessageTemplateService.cs)
- [src/Libraries/Nop.Services/Messages/MessageTokenProvider.cs](src/Libraries/Nop.Services/Messages/MessageTokenProvider.cs)
- [src/Libraries/Nop.Services/Messages/NopMessageDefaults.cs](src/Libraries/Nop.Services/Messages/NopMessageDefaults.cs)
- [src/Libraries/Nop.Services/Messages/QueuedEmailService.cs](src/Libraries/Nop.Services/Messages/QueuedEmailService.cs)
- [src/Libraries/Nop.Services/Messages/QueuedMessagesSendTask.cs](src/Libraries/Nop.Services/Messages/QueuedMessagesSendTask.cs)
- [src/Libraries/Nop.Services/Messages/WorkflowMessageService.cs](src/Libraries/Nop.Services/Messages/WorkflowMessageService.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/MessageTemplateModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/MessageTemplateModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Messages/MessageTemplateSearchModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Messages/MessageTemplateSearchModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Views/MessageTemplate/List.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/MessageTemplate/List.cshtml)
- [src/Presentation/Nop.Web/Controllers/OrderController.cs](src/Presentation/Nop.Web/Controllers/OrderController.cs)
- [src/Presentation/Nop.Web/Controllers/PrivateMessagesController.cs](src/Presentation/Nop.Web/Controllers/PrivateMessagesController.cs)
- [src/Presentation/Nop.Web/Controllers/ProfileController.cs](src/Presentation/Nop.Web/Controllers/ProfileController.cs)
- [src/Presentation/Nop.Web/Controllers/ReturnRequestController.cs](src/Presentation/Nop.Web/Controllers/ReturnRequestController.cs)
- [src/Presentation/Nop.Web/Controllers/VendorController.cs](src/Presentation/Nop.Web/Controllers/VendorController.cs)

</details>



The Messaging and Notification System in nopCommerce provides a comprehensive infrastructure for sending emails, generating PDF documents, and handling notifications throughout the application. This system enables communication with customers, store owners, vendors, and affiliates through templated messages that can be triggered by various events in the application lifecycle.

## Overview

The messaging system consists of several interconnected components:

1.  **Message Templates**: Predefined email templates that can be customized.
2.  **Message Tokens**: Placeholders in templates that get replaced with dynamic content.
3.  **Workflow Messages**: Services that send emails for specific business processes.
4.  **PDF Generation**: Creation of invoices, packaging slips, and other documents.
5.  **Queued Email Delivery**: A background process for reliable asynchronous email sending.
6.  **Campaign Management**: Tools for mass mailing and newsletter management.

The following diagram illustrates the high-level architecture and data flow of the messaging system:

```mermaid
flowchart TD
    A["Business Logic (e.g., OrderProcessingService)"] --> B["WorkflowMessageService"]
    B --> C["MessageTemplateService"]
    C --> D[("MessageTemplate Table")]
    B --> E["MessageTokenProvider"]
    E --> F["Tokenizer"]
    F --> G["QueuedEmailService"]
    G --> H[("QueuedEmail Table")]
    
    subgraph BackgroundTask ["Background Task Scheduling"]
        I["QueuedMessagesSendTask"] --> J["EmailSender"]
        J --> K["SMTP Server"]
    end
    
    H -.-> I
    
    L["Admin/Public Controllers"] --> M["PdfService"]
    M --> N["PDF Generation Engine"]
    N --> O["PDF Document"]
```

Sources:
- [src/Libraries/Nop.Services/Messages/WorkflowMessageService.cs:25-89]()
- [src/Libraries/Nop.Services/Messages/MessageTokenProvider.cs:46-166]()
- [src/Libraries/Nop.Services/Common/PdfService.cs:36-142]()
- [src/Libraries/Nop.Services/Messages/QueuedMessagesSendTask.cs:1-20]()

## Message Templates and Tokens

Message templates form the foundation of the notification system. Each template contains the email subject, body, and metadata, supporting localization and multi-store mapping.

### Template System
Templates are uniquely identified by system names defined in `MessageTemplateSystemNames`.
- **System Names**: Constants like `CUSTOMER_WELCOME_MESSAGE` or `ORDER_PLACED_CUSTOMER_NOTIFICATION` [src/Libraries/Nop.Core/Domain/Messages/MessageTemplateSystemNames.cs:10-25]().
- **Service Layer**: `MessageTemplateService` handles CRUD operations and caching of templates [src/Libraries/Nop.Services/Messages/MessageTemplateService.cs:12-41]().

### Token Provider
The `MessageTokenProvider` is responsible for populating a list of `Token` objects that represent dynamic data.
- **Entity Tokens**: Methods like `AddOrderTokensAsync`, `AddCustomerTokensAsync`, and `AddStoreTokensAsync` extract properties from domain entities and format them for display [src/Libraries/Nop.Services/Messages/IMessageTokenProvider.cs:15-165]().
- **Formatting**: Uses services like `IPriceFormatter` and `IDateTimeHelper` to ensure tokens are localized correctly [src/Libraries/Nop.Services/Messages/MessageTokenProvider.cs:48-85]().

### Token Replacement Flow
1.  `WorkflowMessageService` retrieves the active template for a store.
2.  `MessageTokenProvider` generates a list of tokens based on the context (e.g., Order, Customer).
3.  `ITokenizer` parses the template body and replaces strings like `%Store.Name%` with their values [src/Libraries/Nop.Services/Messages/WorkflowMessageService.cs:118-135]().

Sources:
- [src/Libraries/Nop.Services/Messages/MessageTokenProvider.cs:46-166]()
- [src/Libraries/Nop.Services/Messages/MessageTemplateService.cs:12-155]()
- [src/Libraries/Nop.Core/Domain/Messages/MessageTemplateSystemNames.cs:1-100]()

## Workflow Message Service

The `WorkflowMessageService` coordinates the notification process. It acts as the primary entry point for other services to trigger emails.

### Key Implementation Details
- **Language Handling**: Automatically ensures the correct language is used based on customer preference or store defaults [src/Libraries/Nop.Services/Messages/WorkflowMessageService.cs:106-111]().
- **Event Integration**: Publishes `MessageTokensAddedEvent` to allow plugins to add custom tokens to any message [src/Libraries/Nop.Services/Messages/WorkflowMessageService.cs:130-130]().
- **Asynchronous Queuing**: Instead of sending emails immediately, it creates a `QueuedEmail` record via `IQueuedEmailService` [src/Libraries/Nop.Services/Messages/WorkflowMessageService.cs:135-135]().

### Core Entities Association

```mermaid
classDiagram
    class WorkflowMessageService {
        +SendOrderPlacedStoreOwnerNotificationAsync()
        +SendCustomerWelcomeMessageAsync()
        +SendOrderPaidCustomerNotificationAsync()
    }
    class MessageTemplate {
        +int Id
        +string Name
        +string Subject
        +string Body
        +bool IsActive
    }
    class QueuedEmail {
        +int Id
        +string From
        +string To
        +string Subject
        +string Body
        +DateTime CreatedOnUtc
        +DateTime? SentOnUtc
    }
    class EmailAccount {
        +string Email
        +string DisplayName
        +string Host
        +int Port
    }

    WorkflowMessageService --> MessageTemplate : "uses"
    WorkflowMessageService --> QueuedEmail : "creates"
    QueuedEmail --> EmailAccount : "uses"
```

Sources:
- [src/Libraries/Nop.Services/Messages/WorkflowMessageService.cs:25-137]()
- [src/Libraries/Nop.Core/Domain/Messages/QueuedEmail.cs:1-20]()
- [src/Libraries/Nop.Services/Messages/IWorkflowMessageService.cs:14-160]()

## Email Delivery and Background Tasks

nopCommerce uses a "Queue-then-Send" pattern to prevent slow SMTP servers from affecting user experience.

### Queued Email Service
The `QueuedEmailService` provides methods to search, insert, and update emails in the queue. It handles priority and send-tries tracking [src/Libraries/Nop.Services/Messages/QueuedEmailService.cs:10-148]().

### Queued Messages Send Task
A scheduled background task (`QueuedMessagesSendTask`) runs periodically to process the queue:
1.  Retrieves a batch of unsent emails using `SearchEmailsAsync` [src/Libraries/Nop.Services/Messages/QueuedEmailService.cs:145-176]().
2.  Iterates through them and calls `IEmailSender.SendEmailAsync` [src/Libraries/Nop.Services/Messages/EmailSender.cs:15-30]().
3.  Updates the `SentOnUtc` timestamp or increments `SentTries` upon failure [src/Libraries/Nop.Services/Messages/QueuedEmailService.cs:42-47]().

### Email Sender
The `EmailSender` implementation uses standard SMTP protocols (via MailKit or similar) to communicate with the mail server defined in `EmailAccount` [src/Libraries/Nop.Services/Messages/EmailSender.cs:1-40]().

Sources:
- [src/Libraries/Nop.Services/Messages/QueuedEmailService.cs:10-176]()
- [src/Libraries/Nop.Services/Messages/EmailSender.cs:1-40]()
- [src/Libraries/Nop.Services/Messages/QueuedMessagesSendTask.cs:1-20]()

## PDF Generation

The `PdfService` provides functionality to generate documents like invoices, packaging slips, and return requests.

### Implementation
- **Libraries**: Utilizes `PdfRpt.Core` and underlying PDF engines to render HTML/content to PDF [src/Libraries/Nop.Services/Common/PdfService.cs:29-36]().
- **Localization**: Documents are generated in the language of the order or customer [src/Libraries/Nop.Services/Common/PdfService.cs:155-160]().
- **Integration**:
    - `OrderController`: Generates PDF invoices for download by customers or admins [src/Presentation/Nop.Web/Controllers/OrderController.cs:186-201]().
    - `ReturnRequestController`: Generates documents related to product returns [src/Presentation/Nop.Web/Controllers/ReturnRequestController.cs:35-69]().

### Data Flow for PDF Invoice

```mermaid
sequenceDiagram
    participant User as Public Store / Admin
    participant Ctrl as OrderController
    participant PDF as PdfService
    participant Store as IStoreService
    participant Loc as ILocalizationService

    User->>Ctrl: Request PDF Invoice
    Ctrl->>PDF: PrintOrderToPdfAsync(stream, order, lang)
    PDF->>Store: Get Store Info
    PDF->>Loc: Get Localized Resources
    PDF->>PDF: Format Address (IAddressService)
    PDF->>PDF: Format Prices (IPriceFormatter)
    PDF->>PDF: Render Table Rows
    PDF-->>Ctrl: Byte Stream
    Ctrl-->>User: FileResult (PDF)
```

Sources:
- [src/Libraries/Nop.Services/Common/PdfService.cs:36-142]()
- [src/Presentation/Nop.Web/Controllers/OrderController.cs:32-64]()
- [src/Libraries/Nop.Services/Common/IPdfService.cs:10-74]()

## Campaign Management

Campaigns allow store owners to send mass emails to newsletter subscribers.

- **Campaign Entity**: Stores the subject, body, and targeting criteria [src/Libraries/Nop.Core/Domain/Messages/Campaign.cs:1-15]().
- **Campaign Service**: Handles sending logic, including token replacement specifically for campaigns (e.g., unsubscribe links) [src/Libraries/Nop.Services/Messages/CampaignService.cs:1-50]().
- **Newsletter Subscriptions**: The system tracks `NewsLetterSubscription` status and provides tokens for subscription management [src/Libraries/Nop.Services/Messages/MessageTokenProvider.cs:514-530]().

Sources:
- [src/Libraries/Nop.Core/Domain/Messages/Campaign.cs:1-15]()
- [src/Libraries/Nop.Services/Messages/CampaignService.cs:1-50]()
- [src/Libraries/Nop.Services/Messages/MessageTokenProvider.cs:514-530]()

## Logging and Activity Tracking

The system logs significant events and messaging failures.
- **Logger**: `ILogger` (Default implementation `DefaultLogger`) records system-level errors, including SMTP failures [src/Libraries/Nop.Services/Logging/DefaultLogger.cs:13-36]().
- **Customer Activity**: `ICustomerActivityService` tracks specific user actions, such as "Failed login attempt" which can trigger a notification [src/Libraries/Nop.Services/Logging/CustomerActivityService.cs:12-37]().

Sources:
- [src/Libraries/Nop.Services/Logging/DefaultLogger.cs:13-36]()
- [src/Libraries/Nop.Services/Logging/CustomerActivityService.cs:12-37]()
- [src/Libraries/Nop.Services/Messages/WorkflowMessageService.cs:106-137]()

---

# Page: Public Store Frontend

# Public Store Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Libraries/Nop.Core/Domain/Common/AdminAreaSettings.cs](src/Libraries/Nop.Core/Domain/Common/AdminAreaSettings.cs)
- [src/Libraries/Nop.Data/NopDataSettingsDefaults.cs](src/Libraries/Nop.Data/NopDataSettingsDefaults.cs)
- [src/Libraries/Nop.Services/Installation/InstallRequiredData.cs](src/Libraries/Nop.Services/Installation/InstallRequiredData.cs)
- [src/Libraries/Nop.Services/Orders/IOrderTotalCalculationService.cs](src/Libraries/Nop.Services/Orders/IOrderTotalCalculationService.cs)
- [src/Libraries/Nop.Services/Orders/IShoppingCartService.cs](src/Libraries/Nop.Services/Orders/IShoppingCartService.cs)
- [src/Libraries/Nop.Services/Orders/OrderProcessingService.cs](src/Libraries/Nop.Services/Orders/OrderProcessingService.cs)
- [src/Libraries/Nop.Services/Orders/OrderTotalCalculationService.cs](src/Libraries/Nop.Services/Orders/OrderTotalCalculationService.cs)
- [src/Libraries/Nop.Services/Orders/ShoppingCartService.cs](src/Libraries/Nop.Services/Orders/ShoppingCartService.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo490/LocalizationMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo490/LocalizationMigration.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo490/SettingMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo490/SettingMigration.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo500/LocalizationMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo500/LocalizationMigration.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo500/SettingMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo500/SettingMigration.cs)
- [src/Presentation/Nop.Web.Framework/TagHelpers/Admin/NopNestedSettingTagHelper.cs](src/Presentation/Nop.Web.Framework/TagHelpers/Admin/NopNestedSettingTagHelper.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Settings/AppSettingsModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Settings/AppSettingsModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Setting/AppSettings.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Setting/AppSettings.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Setting/_GeneralCommon.Sitemap.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Setting/_GeneralCommon.Sitemap.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/EditorTemplates/RichEditor.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/EditorTemplates/RichEditor.cshtml)
- [src/Presentation/Nop.Web/Controllers/BlogController.cs](src/Presentation/Nop.Web/Controllers/BlogController.cs)
- [src/Presentation/Nop.Web/Controllers/CatalogController.cs](src/Presentation/Nop.Web/Controllers/CatalogController.cs)
- [src/Presentation/Nop.Web/Controllers/CheckoutController.cs](src/Presentation/Nop.Web/Controllers/CheckoutController.cs)
- [src/Presentation/Nop.Web/Controllers/CommonController.cs](src/Presentation/Nop.Web/Controllers/CommonController.cs)
- [src/Presentation/Nop.Web/Controllers/CustomerController.cs](src/Presentation/Nop.Web/Controllers/CustomerController.cs)
- [src/Presentation/Nop.Web/Controllers/ProductController.cs](src/Presentation/Nop.Web/Controllers/ProductController.cs)
- [src/Presentation/Nop.Web/Controllers/ShoppingCartController.cs](src/Presentation/Nop.Web/Controllers/ShoppingCartController.cs)
- [src/Presentation/Nop.Web/Controllers/TopicController.cs](src/Presentation/Nop.Web/Controllers/TopicController.cs)
- [src/Presentation/Nop.Web/Factories/CatalogModelFactory.cs](src/Presentation/Nop.Web/Factories/CatalogModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/CheckoutModelFactory.cs](src/Presentation/Nop.Web/Factories/CheckoutModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/ICheckoutModelFactory.cs](src/Presentation/Nop.Web/Factories/ICheckoutModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/ProductModelFactory.cs](src/Presentation/Nop.Web/Factories/ProductModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/ShoppingCartModelFactory.cs](src/Presentation/Nop.Web/Factories/ShoppingCartModelFactory.cs)
- [src/Presentation/Nop.Web/Infrastructure/Cache/ModelCacheEventConsumer.cs](src/Presentation/Nop.Web/Infrastructure/Cache/ModelCacheEventConsumer.cs)
- [src/Presentation/Nop.Web/Models/Checkout/OnePageCheckoutModel.cs](src/Presentation/Nop.Web/Models/Checkout/OnePageCheckoutModel.cs)
- [src/Presentation/Nop.Web/Themes/DefaultClean/Content/css/styles.css](src/Presentation/Nop.Web/Themes/DefaultClean/Content/css/styles.css)
- [src/Presentation/Nop.Web/Themes/DefaultClean/Content/css/styles.rtl.css](src/Presentation/Nop.Web/Themes/DefaultClean/Content/css/styles.rtl.css)
- [src/Presentation/Nop.Web/Views/Product/_ProductAttributes.cshtml](src/Presentation/Nop.Web/Views/Product/_ProductAttributes.cshtml)

</details>



The Public Store Frontend represents the customer-facing interface of the nopCommerce e-commerce platform. This system handles all public website functionality including product browsing, catalog navigation, search capabilities, content management (blog/news), and user interactions. It implements a Model-View-Controller (MVC) architecture with sophisticated model factories for data preparation and a flexible theme system for content presentation.

For catalog-specific functionality like product and category management, see [Catalog and Product Display](#4.1). For shopping cart and checkout functionality, see [Shopping Cart and Checkout Process](#4.2). For customer registration and account management, see [Customer Account Management](#4.3).

## Architecture Overview

The Public Store Frontend follows a layered architecture where controllers handle HTTP requests, model factories prepare data for presentation, and Razor views render the final HTML output. The system heavily utilizes caching, localization, and a plugin-based widget system for extensibility.

### Frontend System Architecture

```mermaid
graph TB
    subgraph "HTTP Request Processing"
        Request[/"HTTP Request"/]
        Controller["BasePublicController<br/>CatalogController, ProductController"]
    end
    
    subgraph "Model Preparation Layer"
        ProductModelFactory["ProductModelFactory<br/>Product Data Preparation"]
        CatalogModelFactory["CatalogModelFactory<br/>Category & Search Preparation"] 
        ShoppingCartModelFactory["ShoppingCartModelFactory<br/>Cart & Wishlist Preparation"]
        CommonModelFactory["CommonModelFactory<br/>Shared Components"]
    end
    
    subgraph "Business Services Integration"
        ProductService["IProductService<br/>Product Data"]
        CategoryService["ICategoryService<br/>Category Hierarchy"]
        PriceCalculationService["IPriceCalculationService<br/>Pricing Logic"]
        LocalizationService["ILocalizationService<br/>Multi-language Support"]
    end
    
    subgraph "View Rendering System"
        DefaultClean["DefaultClean Theme<br/>CSS & Assets"]
        RazorViews["Razor Views<br/>.cshtml Templates"]
        PartialViews["Partial Views<br/>_ProductBox, _CheckoutAttributes"]
    end
    
    subgraph "Caching & Optimization"
        StaticCacheManager["IStaticCacheManager<br/>Performance Caching"]
        ModelCache["ModelCacheEventConsumer<br/>Cache Invalidation"]
    end
    
    Request --> Controller
    Controller --> ProductModelFactory
    Controller --> CatalogModelFactory
    Controller --> ShoppingCartModelFactory
    
    ProductModelFactory --> ProductService
    ProductModelFactory --> PriceCalculationService
    CatalogModelFactory --> CategoryService
    ProductModelFactory --> LocalizationService
    
    ProductModelFactory --> StaticCacheManager
    ModelCache --> StaticCacheManager
    
    Controller --> RazorViews
    RazorViews --> DefaultClean
    RazorViews --> PartialViews
    
    classDef request fill:#e3f2fd
    classDef model fill:#f3e5f5
    classDef business fill:#e8f5e8
    classDef view fill:#fff3e0
    classDef cache fill:#fce4ec
    
    class Request,Controller request
    class ProductModelFactory,CatalogModelFactory,ShoppingCartModelFactory,CommonModelFactory model
    class ProductService,CategoryService,PriceCalculationService,LocalizationService business
    class DefaultClean,RazorViews,PartialViews view
    class StaticCacheManager,ModelCache cache
```

**Sources:** [src/Presentation/Nop.Web/Controllers/CatalogController.cs:28-56](), [src/Presentation/Nop.Web/Factories/ProductModelFactory.cs:42-90](), [src/Presentation/Nop.Web/Infrastructure/Cache/ModelCacheEventConsumer.cs:22-88]()

### Request Processing Flow

The frontend controllers utilize `IWorkContext` and `IStoreContext` to ensure the correct language, currency, and store-specific data are served to the customer.

```mermaid
sequenceDiagram
    participant Browser as "Browser"
    participant Controller as "ProductController"
    participant ModelFactory as "ProductModelFactory"
    participant Service as "ProductService"
    participant Cache as "IStaticCacheManager"
    participant View as "Razor View"
    
    Browser->>Controller: "GET /product-url"
    Controller->>Service: "GetProductByIdAsync(id)"
    Service-->>Controller: "Product Entity"
    
    Controller->>ModelFactory: "PrepareProductDetailsModelAsync(product)"
    ModelFactory->>Cache: "GetOrDefaultAsync(cacheKey)"
    alt Cache Miss
        ModelFactory->>ModelFactory: "Map Entity to ProductDetailsModel"
        ModelFactory->>Cache: "SetAsync(cacheKey, model)"
    end
    ModelFactory-->>Controller: "ProductDetailsModel"
    
    Controller->>View: "Return View(template, model)"
    View-->>Browser: "HTML Response"
```

**Sources:** [src/Presentation/Nop.Web/Controllers/ProductController.cs:129-170](), [src/Presentation/Nop.Web/Factories/ProductModelFactory.cs:371-450]()

## Core Frontend Controllers

The public interface is driven by several key controllers that inherit from `BasePublicController`. These controllers coordinate between the service layer and the view models.

| Controller | Responsibility | Key Actions |
|------------|----------------|-------------|
| `CatalogController` | Catalog navigation and search | `Category`, `Manufacturer`, `Search`, `GetCategoryProducts` |
| `ProductController` | Product details and reviews | `ProductDetails`, `ProductReviews`, `EstimateShipping` |
| `ShoppingCartController` | Cart and Wishlist management | `Cart`, `Wishlist`, `AddProductToCart_Details` |
| `CheckoutController` | Order placement workflow | `OnePageCheckout`, `BillingAddress`, `ConfirmOrder` |
| `CustomerController` | Account and profile management | `Login`, `Register`, `Info`, `Addresses` |
| `CommonController` | Shared site features | `SetLanguage`, `SetCurrency`, `ContactUs`, `Sitemap` |

**Sources:** [src/Presentation/Nop.Web/Controllers/CatalogController.cs:117-151](), [src/Presentation/Nop.Web/Controllers/ProductController.cs:129-160](), [src/Presentation/Nop.Web/Controllers/ShoppingCartController.cs:46-86](), [src/Presentation/Nop.Web/Controllers/CommonController.cs:112-177]()

## Theme and Styling: DefaultClean

The default frontend appearance is defined by the `DefaultClean` theme. It utilizes a CSS architecture that supports both Left-to-Right (LTR) and Right-to-Left (RTL) layouts.

*   **Global Styles:** Defined in `styles.css`, providing a reset and core variables for colors like `--accent-blue-color` and `--gray-color`. [src/Presentation/Nop.Web/Themes/DefaultClean/Content/css/styles.css:2-9]()
*   **Responsive Design:** The layout uses a `master-wrapper-content` container with a fluid width (90%). [src/Presentation/Nop.Web/Themes/DefaultClean/Content/css/styles.css:162-167]()
*   **RTL Support:** `styles.rtl.css` overrides specific properties (e.g., `direction: rtl`) to support languages like Arabic or Hebrew. [src/Presentation/Nop.Web/Themes/DefaultClean/Content/css/styles.rtl.css:115-116]()

## Performance and Caching

Frontend performance is heavily optimized through the `IStaticCacheManager`. Presentation models are cached to reduce database load and CPU cycles spent on model mapping.

*   **Model Caching:** Models for manufacturers, categories, and products are cached with specific keys. [src/Presentation/Nop.Web/Infrastructure/Cache/ModelCacheEventConsumer.cs:145-155]()
*   **Cache Invalidation:** The `ModelCacheEventConsumer` listens for entity changes (Inserted, Updated, Deleted) to clear relevant cache prefixes, ensuring customers see up-to-date information. [src/Presentation/Nop.Web/Infrastructure/Cache/ModelCacheEventConsumer.cs:22-86]()

**Sources:** [src/Presentation/Nop.Web/Infrastructure/Cache/ModelCacheEventConsumer.cs:142-155]()

## Child Pages

The following pages provide deeper technical dives into specific frontend subsystems:

*   **[Catalog and Product Display](#4.1)**: Details on `CatalogModelFactory`, `ProductModelFactory`, product attributes, and the product box component.
*   **[Shopping Cart and Checkout Process](#4.2)**: Covers the `ShoppingCartService` logic, the `OnePageCheckout` workflow, and `OrderProcessingService`.
*   **[Customer Account Management](#4.3)**: Details on `CustomerController`, registration workflows, and profile management.

**Sources:** [src/Presentation/Nop.Web/Controllers/CatalogController.cs:28-34](), [src/Presentation/Nop.Web/Controllers/CheckoutController.cs:33-64](), [src/Presentation/Nop.Web/Controllers/CustomerController.cs:46-94]()

---

# Page: Catalog and Product Display

# Catalog and Product Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Libraries/Nop.Core/Domain/Common/AdminAreaSettings.cs](src/Libraries/Nop.Core/Domain/Common/AdminAreaSettings.cs)
- [src/Libraries/Nop.Core/Domain/StoreInformationSettings.cs](src/Libraries/Nop.Core/Domain/StoreInformationSettings.cs)
- [src/Libraries/Nop.Data/NopDataSettingsDefaults.cs](src/Libraries/Nop.Data/NopDataSettingsDefaults.cs)
- [src/Libraries/Nop.Services/Catalog/IProductAttributeParser.cs](src/Libraries/Nop.Services/Catalog/IProductAttributeParser.cs)
- [src/Libraries/Nop.Services/Catalog/ProductAttributeParser.cs](src/Libraries/Nop.Services/Catalog/ProductAttributeParser.cs)
- [src/Libraries/Nop.Services/Installation/InstallRequiredData.cs](src/Libraries/Nop.Services/Installation/InstallRequiredData.cs)
- [src/Libraries/Nop.Services/Orders/IOrderTotalCalculationService.cs](src/Libraries/Nop.Services/Orders/IOrderTotalCalculationService.cs)
- [src/Libraries/Nop.Services/Orders/IShoppingCartService.cs](src/Libraries/Nop.Services/Orders/IShoppingCartService.cs)
- [src/Libraries/Nop.Services/Orders/OrderProcessingService.cs](src/Libraries/Nop.Services/Orders/OrderProcessingService.cs)
- [src/Libraries/Nop.Services/Orders/OrderTotalCalculationService.cs](src/Libraries/Nop.Services/Orders/OrderTotalCalculationService.cs)
- [src/Libraries/Nop.Services/Orders/ShoppingCartService.cs](src/Libraries/Nop.Services/Orders/ShoppingCartService.cs)
- [src/Presentation/Nop.Web.Framework/Extensions/HtmlExtensions.cs](src/Presentation/Nop.Web.Framework/Extensions/HtmlExtensions.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo490/LocalizationMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo490/LocalizationMigration.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo490/SettingMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo490/SettingMigration.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo500/LocalizationMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo500/LocalizationMigration.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo500/SettingMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo500/SettingMigration.cs)
- [src/Presentation/Nop.Web.Framework/TagHelpers/Admin/NopNestedSettingTagHelper.cs](src/Presentation/Nop.Web.Framework/TagHelpers/Admin/NopNestedSettingTagHelper.cs)
- [src/Presentation/Nop.Web.Framework/UI/Paging/Pager.cs](src/Presentation/Nop.Web.Framework/UI/Paging/Pager.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/BaseAdminController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/BaseAdminController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Settings/AppSettingsModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Settings/AppSettingsModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Settings/StoreInformationSettingsModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Settings/StoreInformationSettingsModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Setting/AppSettings.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Setting/AppSettings.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Setting/_GeneralCommon.Sitemap.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Setting/_GeneralCommon.Sitemap.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Setting/_GeneralCommon.SocialMedia.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Setting/_GeneralCommon.SocialMedia.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/EditorTemplates/RichEditor.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/EditorTemplates/RichEditor.cshtml)
- [src/Presentation/Nop.Web/Controllers/BlogController.cs](src/Presentation/Nop.Web/Controllers/BlogController.cs)
- [src/Presentation/Nop.Web/Controllers/CatalogController.cs](src/Presentation/Nop.Web/Controllers/CatalogController.cs)
- [src/Presentation/Nop.Web/Controllers/CheckoutController.cs](src/Presentation/Nop.Web/Controllers/CheckoutController.cs)
- [src/Presentation/Nop.Web/Controllers/CommonController.cs](src/Presentation/Nop.Web/Controllers/CommonController.cs)
- [src/Presentation/Nop.Web/Controllers/CustomerController.cs](src/Presentation/Nop.Web/Controllers/CustomerController.cs)
- [src/Presentation/Nop.Web/Controllers/ProductController.cs](src/Presentation/Nop.Web/Controllers/ProductController.cs)
- [src/Presentation/Nop.Web/Controllers/ShoppingCartController.cs](src/Presentation/Nop.Web/Controllers/ShoppingCartController.cs)
- [src/Presentation/Nop.Web/Controllers/TopicController.cs](src/Presentation/Nop.Web/Controllers/TopicController.cs)
- [src/Presentation/Nop.Web/Extensions/HtmlExtensions.cs](src/Presentation/Nop.Web/Extensions/HtmlExtensions.cs)
- [src/Presentation/Nop.Web/Factories/CatalogModelFactory.cs](src/Presentation/Nop.Web/Factories/CatalogModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/CheckoutModelFactory.cs](src/Presentation/Nop.Web/Factories/CheckoutModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/CommonModelFactory.cs](src/Presentation/Nop.Web/Factories/CommonModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/ICheckoutModelFactory.cs](src/Presentation/Nop.Web/Factories/ICheckoutModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/ProductModelFactory.cs](src/Presentation/Nop.Web/Factories/ProductModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/ShoppingCartModelFactory.cs](src/Presentation/Nop.Web/Factories/ShoppingCartModelFactory.cs)
- [src/Presentation/Nop.Web/Infrastructure/Cache/ModelCacheEventConsumer.cs](src/Presentation/Nop.Web/Infrastructure/Cache/ModelCacheEventConsumer.cs)
- [src/Presentation/Nop.Web/Models/Catalog/CategoryModel.cs](src/Presentation/Nop.Web/Models/Catalog/CategoryModel.cs)
- [src/Presentation/Nop.Web/Models/Catalog/ManufacturerModel.cs](src/Presentation/Nop.Web/Models/Catalog/ManufacturerModel.cs)
- [src/Presentation/Nop.Web/Models/Catalog/ProductDetailsModel.cs](src/Presentation/Nop.Web/Models/Catalog/ProductDetailsModel.cs)
- [src/Presentation/Nop.Web/Models/Catalog/ProductOverviewModel.cs](src/Presentation/Nop.Web/Models/Catalog/ProductOverviewModel.cs)
- [src/Presentation/Nop.Web/Models/Catalog/ProductsByTagModel.cs](src/Presentation/Nop.Web/Models/Catalog/ProductsByTagModel.cs)
- [src/Presentation/Nop.Web/Models/Catalog/SearchModel.cs](src/Presentation/Nop.Web/Models/Catalog/SearchModel.cs)
- [src/Presentation/Nop.Web/Models/Checkout/OnePageCheckoutModel.cs](src/Presentation/Nop.Web/Models/Checkout/OnePageCheckoutModel.cs)
- [src/Presentation/Nop.Web/Models/Common/FooterModel.cs](src/Presentation/Nop.Web/Models/Common/FooterModel.cs)
- [src/Presentation/Nop.Web/Models/Common/SocialModel.cs](src/Presentation/Nop.Web/Models/Common/SocialModel.cs)
- [src/Presentation/Nop.Web/Themes/DefaultClean/Content/css/styles.css](src/Presentation/Nop.Web/Themes/DefaultClean/Content/css/styles.css)
- [src/Presentation/Nop.Web/Themes/DefaultClean/Content/css/styles.rtl.css](src/Presentation/Nop.Web/Themes/DefaultClean/Content/css/styles.rtl.css)
- [src/Presentation/Nop.Web/Views/Catalog/CategoryTemplate.ProductsInGridOrLines.cshtml](src/Presentation/Nop.Web/Views/Catalog/CategoryTemplate.ProductsInGridOrLines.cshtml)
- [src/Presentation/Nop.Web/Views/Catalog/ManufacturerTemplate.ProductsInGridOrLines.cshtml](src/Presentation/Nop.Web/Views/Catalog/ManufacturerTemplate.ProductsInGridOrLines.cshtml)
- [src/Presentation/Nop.Web/Views/Catalog/ProductsByTag.cshtml](src/Presentation/Nop.Web/Views/Catalog/ProductsByTag.cshtml)
- [src/Presentation/Nop.Web/Views/Catalog/Search.cshtml](src/Presentation/Nop.Web/Views/Catalog/Search.cshtml)
- [src/Presentation/Nop.Web/Views/Catalog/Vendor.cshtml](src/Presentation/Nop.Web/Views/Catalog/Vendor.cshtml)
- [src/Presentation/Nop.Web/Views/Catalog/_ProductsInGridOrLines.cshtml](src/Presentation/Nop.Web/Views/Catalog/_ProductsInGridOrLines.cshtml)
- [src/Presentation/Nop.Web/Views/Customer/UserAgreement.cshtml](src/Presentation/Nop.Web/Views/Customer/UserAgreement.cshtml)
- [src/Presentation/Nop.Web/Views/Home/Index.cshtml](src/Presentation/Nop.Web/Views/Home/Index.cshtml)
- [src/Presentation/Nop.Web/Views/Product/ProductTemplate.Grouped.cshtml](src/Presentation/Nop.Web/Views/Product/ProductTemplate.Grouped.cshtml)
- [src/Presentation/Nop.Web/Views/Product/ProductTemplate.Simple.cshtml](src/Presentation/Nop.Web/Views/Product/ProductTemplate.Simple.cshtml)
- [src/Presentation/Nop.Web/Views/Product/_AddToCart.cshtml](src/Presentation/Nop.Web/Views/Product/_AddToCart.cshtml)
- [src/Presentation/Nop.Web/Views/Product/_ProductAttributes.cshtml](src/Presentation/Nop.Web/Views/Product/_ProductAttributes.cshtml)
- [src/Presentation/Nop.Web/Views/Product/_ProductPrice.cshtml](src/Presentation/Nop.Web/Views/Product/_ProductPrice.cshtml)
- [src/Presentation/Nop.Web/Views/Product/_RentalInfo.cshtml](src/Presentation/Nop.Web/Views/Product/_RentalInfo.cshtml)
- [src/Presentation/Nop.Web/Views/Shared/Components/Footer/Default.cshtml](src/Presentation/Nop.Web/Views/Shared/Components/Footer/Default.cshtml)
- [src/Presentation/Nop.Web/Views/Shared/Components/HomepageBestSellers/Default.cshtml](src/Presentation/Nop.Web/Views/Shared/Components/HomepageBestSellers/Default.cshtml)
- [src/Presentation/Nop.Web/Views/Shared/Components/PrivateMessagesInbox/Default.cshtml](src/Presentation/Nop.Web/Views/Shared/Components/PrivateMessagesInbox/Default.cshtml)
- [src/Presentation/Nop.Web/Views/Shared/Components/PrivateMessagesSentItems/Default.cshtml](src/Presentation/Nop.Web/Views/Shared/Components/PrivateMessagesSentItems/Default.cshtml)
- [src/Presentation/Nop.Web/Views/Shared/Components/SocialButtons/Default.cshtml](src/Presentation/Nop.Web/Views/Shared/Components/SocialButtons/Default.cshtml)
- [src/Presentation/Nop.Web/Views/Shared/Components/TopicBlock/Default.cshtml](src/Presentation/Nop.Web/Views/Shared/Components/TopicBlock/Default.cshtml)
- [src/Presentation/Nop.Web/Views/Shared/_ProductBox.cshtml](src/Presentation/Nop.Web/Views/Shared/_ProductBox.cshtml)
- [src/Presentation/Nop.Web/Views/Topic/TopicDetails.cshtml](src/Presentation/Nop.Web/Views/Topic/TopicDetails.cshtml)
- [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CommonModelFactoryTests.cs](src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CommonModelFactoryTests.cs)

</details>



This document covers the frontend catalog and product display system in nopCommerce, which handles how products, categories, and search results are presented to customers in the public store. This includes the model factories that transform domain entities into view models, the Razor templates that render the HTML, and the styling systems that control visual presentation.

For information about the underlying product and catalog business logic, see [Product and Catalog Services](#3.1). For details about the shopping cart and purchase workflow, see [Shopping Cart and Checkout Process](#4.2).

## System Architecture Overview

The catalog display system follows a layered architecture where controllers use model factories to prepare view models, which are then rendered by Razor templates with CSS styling.

### Request Flow for Product Display

```mermaid
graph TB
    subgraph "Controllers"
        ProductController["ProductController"]
        CatalogController["CatalogController"] 
    end
    
    subgraph "Model Factories"
        ProductModelFactory["ProductModelFactory"]
        CatalogModelFactory["CatalogModelFactory"]
    end
    
    subgraph "View Models"
        ProductDetailsModel["ProductDetailsModel"]
        CategoryModel["CategoryModel"]
        SearchModel["SearchModel"]
        CatalogProductsCommand["CatalogProductsCommand"]
    end
    
    subgraph "Razor Views"
        ProductTemplate["ProductTemplate.Simple.cshtml"]
        GroupedTemplate["ProductTemplate.Grouped.cshtml"]
        CategoryTemplate["CategoryTemplate.ProductsInGridOrLines.cshtml"]
        SearchView["Search.cshtml"]
    end
    
    subgraph "Business Services"
        ProductService["IProductService"]
        CategoryService["ICategoryService"]
        PictureService["IPictureService"]
        PriceCalculationService["IPriceCalculationService"]
    end
    
    ProductController --> ProductModelFactory
    CatalogController --> CatalogModelFactory
    
    ProductModelFactory --> ProductDetailsModel
    CatalogModelFactory --> CategoryModel
    CatalogModelFactory --> SearchModel
    
    ProductDetailsModel --> ProductTemplate
    ProductDetailsModel --> GroupedTemplate
    CategoryModel --> CategoryTemplate
    SearchModel --> SearchView
    
    ProductModelFactory --> ProductService
    ProductModelFactory --> PictureService
    ProductModelFactory --> PriceCalculationService
    ProductModelFactory --> CategoryService
```

**Sources:** [src/Presentation/Nop.Web/Controllers/ProductController.cs:29-123](), [src/Presentation/Nop.Web/Controllers/CatalogController.cs:28-110](), [src/Presentation/Nop.Web/Factories/ProductModelFactory.cs:42-137](), [src/Presentation/Nop.Web/Views/Product/ProductTemplate.Simple.cshtml:1-173]()

## Product Model Factory System

The `ProductModelFactory` is the central component responsible for transforming product domain entities into display-ready view models. It aggregates data from multiple services to create comprehensive product presentations.

### Core Factory Methods

The factory uses a modular approach to build complex models, often invoking sub-methods for specific sections like pricing or attributes.

```mermaid
graph LR
    subgraph "ProductModelFactory Core Methods"
        PrepareProductDetailsModelAsync["PrepareProductDetailsModelAsync"]
        PrepareProductOverviewModelsAsync["PrepareProductOverviewModelsAsync"]  
        PrepareProductPriceModelAsync["PrepareProductPriceModelAsync"]
        PrepareProductAttributeModelsAsync["PrepareProductAttributeModelsAsync"]
    end
    
    subgraph "Supporting Methods"
        PrepareGroupedProductPriceModelAsync["PrepareGroupedProductPriceModelAsync"]
        GetFromPriceAsync["GetFromPriceAsync"]
        PrepareProductSpecificationModelAsync["PrepareProductSpecificationModelAsync"]
    end
    
    subgraph "Dependencies"
        IPictureService["IPictureService"]
        IPriceCalculationService["IPriceCalculationService"] 
        IProductAttributeService["IProductAttributeService"]
        IProductService["IProductService"]
        ILocalizationService["ILocalizationService"]
    end
    
    PrepareProductDetailsModelAsync --> PrepareProductPriceModelAsync
    PrepareProductDetailsModelAsync --> PrepareProductAttributeModelsAsync
    PrepareProductPriceModelAsync --> PrepareGroupedProductPriceModelAsync
    
    PrepareProductDetailsModelAsync --> IPictureService
    PrepareProductPriceModelAsync --> IPriceCalculationService
    PrepareProductAttributeModelsAsync --> IProductAttributeService
```

**Sources:** [src/Presentation/Nop.Web/Factories/ProductModelFactory.cs:42-137](), [src/Presentation/Nop.Web/Factories/ProductModelFactory.cs:155-168]()

### Model Caching Logic

Presentation models are heavily cached to improve performance. The `ModelCacheEventConsumer` monitors entity changes to invalidate specific cache keys.

| Cache Key / Prefix | Entity Dependency | Description |
|--------------------|-------------------|-------------|
| `CategoryAllPrefixCacheKey` | `Category` | Caches category navigation and breadcrumbs |
| `ManufacturerNavigationPrefixCacheKey` | `Manufacturer` | Caches manufacturer navigation blocks |
| `ProductPriceCacheKey` | `Product` | Caches calculated prices for product boxes |

**Sources:** [src/Presentation/Nop.Web/Infrastructure/Cache/ModelCacheEventConsumer.cs:37-47](), [src/Presentation/Nop.Web/Infrastructure/Cache/ModelCacheEventConsumer.cs:142-155]()

## View Models and Data Structures

### ProductDetailsModel Structure

The `ProductDetailsModel` serves as the primary view model for individual product pages, containing comprehensive product information and UI state.

```mermaid
graph TB
    ProductDetailsModel["ProductDetailsModel"] --> DefaultPictureModel["DefaultPictureModel: PictureModel"]
    ProductDetailsModel --> PictureModels["PictureModels: List&lt;PictureModel&gt;"]
    ProductDetailsModel --> VideoModels["VideoModels: List&lt;VideoModel&gt;"]
    ProductDetailsModel --> ProductPrice["ProductPrice: ProductPriceModel"] 
    ProductDetailsModel --> AddToCart["AddToCart: AddToCartModel"]
    ProductDetailsModel --> ProductAttributes["ProductAttributes: List&lt;ProductAttributeModel&gt;"]
    ProductDetailsModel --> AssociatedProducts["AssociatedProducts: List&lt;ProductDetailsModel&gt;"]
    ProductDetailsModel --> Breadcrumb["Breadcrumb: ProductBreadcrumbModel"]
    ProductDetailsModel --> ProductTags["ProductTags: List&lt;ProductTagModel&gt;"]
    ProductDetailsModel --> ProductSpecificationModel["ProductSpecificationModel: ProductSpecificationModel"]
    
    AddToCart --> ProductToWishlist["ProductToWishlist: ProductToWishlistModel"]
    ProductAttributes --> ProductAttributeValueModel["Values: List&lt;ProductAttributeValueModel&gt;"]
```

**Sources:** [src/Presentation/Nop.Web/Models/Catalog/ProductDetailsModel.cs:15-183]()

## Product Templates and Rendering

### Simple vs Grouped Templates

nopCommerce uses different Razor templates based on the `ProductType`. 

*   **Simple Products:** Rendered via `ProductTemplate.Simple.cshtml`. Includes the standard "Add to cart" panel and single price display.
*   **Grouped Products:** Rendered via `ProductTemplate.Grouped.cshtml`. This template iterates through `AssociatedProducts` and renders a list of variants, each with its own purchase controls.

**Sources:** [src/Presentation/Nop.Web/Controllers/ProductController.cs:129-158](), [src/Presentation/Nop.Web/Views/Product/ProductTemplate.Simple.cshtml:66-156](), [src/Presentation/Nop.Web/Views/Product/ProductTemplate.Grouped.cshtml:112-197]()

### Product Attributes Display

The attributes system (`_ProductAttributes.cshtml`) supports multiple control types and dynamic price updates via JavaScript when attributes are selected.

| Control Type | Implementation |
|--------------|----------------|
| `DropdownList` | Standard `<select>` element |
| `ColorSquares` | List of `<li>` with background colors and selection logic |
| `FileUpload` | Integration with `FineUploader` or modern file inputs |
| `ImageSquares` | Visual selection using product images |

**Sources:** [src/Presentation/Nop.Web/Views/Product/_ProductAttributes.cshtml:37-62](), [src/Presentation/Nop.Web/Views/Product/_ProductAttributes.cshtml:147-280]()

## Catalog Pages and Search

### Category and Manufacturer Pages

The `CatalogController` handles routing for categories and manufacturers. It uses `CatalogProductsCommand` to manage paging, sorting, and filtering state.

```mermaid
graph LR
    CatalogController["CatalogController"] --> GetCategoryProducts["GetCategoryProducts (POST)"]
    CatalogController --> Category["Category (GET)"]
    GetCategoryProducts --> PartialView["_ProductsInGridOrLines"]
    Category --> PrepareCategoryModelAsync["PrepareCategoryModelAsync"]
```

**Sources:** [src/Presentation/Nop.Web/Controllers/CatalogController.cs:117-151](), [src/Presentation/Nop.Web/Controllers/CatalogController.cs:158-180]()

### Search Architecture

The search functionality supports basic keyword search and advanced filtering (Category, Manufacturer, Price Range).

**Sources:** [src/Presentation/Nop.Web/Views/Catalog/Search.cshtml:36-92]()

## Styling and Theme System (DefaultClean)

### CSS Architecture

The `DefaultClean` theme uses a standard CSS structure with support for Right-to-Left (RTL) languages. Key variables are defined in the `:root` for consistent coloring.

```css
:root {
  --accent-blue-color: #4ab2f1;
  --accent-blue-active-color: #248ece;
  --gray-color: #6B6B6B;
  --error-red-color: #d51f28;
}
```

**Sources:** [src/Presentation/Nop.Web/Themes/DefaultClean/Content/css/styles.css:2-9](), [src/Presentation/Nop.Web/Themes/DefaultClean/Content/css/styles.rtl.css:2-9]()

### Product Box Component

The `_ProductBox.cshtml` is a reusable component used in grids (Category, Manufacturer, Search, Homepage). It encapsulates:
*   Product Title and Slug
*   Thumbnail Picture
*   Price display (including "from" price for grouped products)
*   Action buttons (Add to cart, Wishlist, Compare)

**Sources:** [src/Presentation/Nop.Web/Views/Shared/_ProductBox.cshtml:1-120]() (inferred from `ProductOverviewModel` usage)

### Responsive Breakpoints

The theme employs media queries to adjust product grids. On smaller screens, the `.item-grid` transitions from 3-4 columns to 1-2 columns to maintain usability.

**Sources:** [src/Presentation/Nop.Web/Themes/DefaultClean/Content/css/styles.css:1864-1870](), [src/Presentation/Nop.Web/Themes/DefaultClean/Content/css/styles.css:1907-1909]()

---

# Page: Shopping Cart and Checkout Process

# Shopping Cart and Checkout Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Libraries/Nop.Core/Domain/Common/AddressSettings.cs](src/Libraries/Nop.Core/Domain/Common/AddressSettings.cs)
- [src/Libraries/Nop.Services/Orders/IOrderTotalCalculationService.cs](src/Libraries/Nop.Services/Orders/IOrderTotalCalculationService.cs)
- [src/Libraries/Nop.Services/Orders/IShoppingCartService.cs](src/Libraries/Nop.Services/Orders/IShoppingCartService.cs)
- [src/Libraries/Nop.Services/Orders/OrderProcessingService.cs](src/Libraries/Nop.Services/Orders/OrderProcessingService.cs)
- [src/Libraries/Nop.Services/Orders/OrderTotalCalculationService.cs](src/Libraries/Nop.Services/Orders/OrderTotalCalculationService.cs)
- [src/Libraries/Nop.Services/Orders/ShoppingCartService.cs](src/Libraries/Nop.Services/Orders/ShoppingCartService.cs)
- [src/Presentation/Nop.Web/Controllers/BlogController.cs](src/Presentation/Nop.Web/Controllers/BlogController.cs)
- [src/Presentation/Nop.Web/Controllers/CatalogController.cs](src/Presentation/Nop.Web/Controllers/CatalogController.cs)
- [src/Presentation/Nop.Web/Controllers/CheckoutController.cs](src/Presentation/Nop.Web/Controllers/CheckoutController.cs)
- [src/Presentation/Nop.Web/Controllers/CommonController.cs](src/Presentation/Nop.Web/Controllers/CommonController.cs)
- [src/Presentation/Nop.Web/Controllers/CustomerController.cs](src/Presentation/Nop.Web/Controllers/CustomerController.cs)
- [src/Presentation/Nop.Web/Controllers/ProductController.cs](src/Presentation/Nop.Web/Controllers/ProductController.cs)
- [src/Presentation/Nop.Web/Controllers/ShoppingCartController.cs](src/Presentation/Nop.Web/Controllers/ShoppingCartController.cs)
- [src/Presentation/Nop.Web/Controllers/TopicController.cs](src/Presentation/Nop.Web/Controllers/TopicController.cs)
- [src/Presentation/Nop.Web/Factories/AddressModelFactory.cs](src/Presentation/Nop.Web/Factories/AddressModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/CatalogModelFactory.cs](src/Presentation/Nop.Web/Factories/CatalogModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/CheckoutModelFactory.cs](src/Presentation/Nop.Web/Factories/CheckoutModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/ICheckoutModelFactory.cs](src/Presentation/Nop.Web/Factories/ICheckoutModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/OrderModelFactory.cs](src/Presentation/Nop.Web/Factories/OrderModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/ProductModelFactory.cs](src/Presentation/Nop.Web/Factories/ProductModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/ShoppingCartModelFactory.cs](src/Presentation/Nop.Web/Factories/ShoppingCartModelFactory.cs)
- [src/Presentation/Nop.Web/Infrastructure/Cache/ModelCacheEventConsumer.cs](src/Presentation/Nop.Web/Infrastructure/Cache/ModelCacheEventConsumer.cs)
- [src/Presentation/Nop.Web/Models/Checkout/CheckoutCompletedModel.cs](src/Presentation/Nop.Web/Models/Checkout/CheckoutCompletedModel.cs)
- [src/Presentation/Nop.Web/Models/Checkout/CheckoutPaymentInfoModel.cs](src/Presentation/Nop.Web/Models/Checkout/CheckoutPaymentInfoModel.cs)
- [src/Presentation/Nop.Web/Models/Checkout/CheckoutPaymentMethodModel.cs](src/Presentation/Nop.Web/Models/Checkout/CheckoutPaymentMethodModel.cs)
- [src/Presentation/Nop.Web/Models/Checkout/CheckoutShippingMethodModel.cs](src/Presentation/Nop.Web/Models/Checkout/CheckoutShippingMethodModel.cs)
- [src/Presentation/Nop.Web/Models/Checkout/OnePageCheckoutModel.cs](src/Presentation/Nop.Web/Models/Checkout/OnePageCheckoutModel.cs)
- [src/Presentation/Nop.Web/Models/Common/AddressAttributeModel.cs](src/Presentation/Nop.Web/Models/Common/AddressAttributeModel.cs)
- [src/Presentation/Nop.Web/Models/Common/AddressModel.cs](src/Presentation/Nop.Web/Models/Common/AddressModel.cs)
- [src/Presentation/Nop.Web/Models/Order/OrderDetailsModel.cs](src/Presentation/Nop.Web/Models/Order/OrderDetailsModel.cs)
- [src/Presentation/Nop.Web/Models/ShoppingCart/ShoppingCartModel.cs](src/Presentation/Nop.Web/Models/ShoppingCart/ShoppingCartModel.cs)
- [src/Presentation/Nop.Web/Models/ShoppingCart/WishlistModel.cs](src/Presentation/Nop.Web/Models/ShoppingCart/WishlistModel.cs)
- [src/Presentation/Nop.Web/Views/Checkout/BillingAddress.cshtml](src/Presentation/Nop.Web/Views/Checkout/BillingAddress.cshtml)
- [src/Presentation/Nop.Web/Views/Checkout/Completed.cshtml](src/Presentation/Nop.Web/Views/Checkout/Completed.cshtml)
- [src/Presentation/Nop.Web/Views/Checkout/Confirm.cshtml](src/Presentation/Nop.Web/Views/Checkout/Confirm.cshtml)
- [src/Presentation/Nop.Web/Views/Checkout/OnePageCheckout.cshtml](src/Presentation/Nop.Web/Views/Checkout/OnePageCheckout.cshtml)
- [src/Presentation/Nop.Web/Views/Checkout/OpcBillingAddress.cshtml](src/Presentation/Nop.Web/Views/Checkout/OpcBillingAddress.cshtml)
- [src/Presentation/Nop.Web/Views/Checkout/OpcConfirmOrder.cshtml](src/Presentation/Nop.Web/Views/Checkout/OpcConfirmOrder.cshtml)
- [src/Presentation/Nop.Web/Views/Checkout/OpcPaymentInfo.cshtml](src/Presentation/Nop.Web/Views/Checkout/OpcPaymentInfo.cshtml)
- [src/Presentation/Nop.Web/Views/Checkout/OpcPaymentMethods.cshtml](src/Presentation/Nop.Web/Views/Checkout/OpcPaymentMethods.cshtml)
- [src/Presentation/Nop.Web/Views/Checkout/OpcShippingAddress.cshtml](src/Presentation/Nop.Web/Views/Checkout/OpcShippingAddress.cshtml)
- [src/Presentation/Nop.Web/Views/Checkout/OpcShippingMethods.cshtml](src/Presentation/Nop.Web/Views/Checkout/OpcShippingMethods.cshtml)
- [src/Presentation/Nop.Web/Views/Checkout/PaymentInfo.cshtml](src/Presentation/Nop.Web/Views/Checkout/PaymentInfo.cshtml)
- [src/Presentation/Nop.Web/Views/Checkout/PaymentMethod.cshtml](src/Presentation/Nop.Web/Views/Checkout/PaymentMethod.cshtml)
- [src/Presentation/Nop.Web/Views/Checkout/ShippingAddress.cshtml](src/Presentation/Nop.Web/Views/Checkout/ShippingAddress.cshtml)
- [src/Presentation/Nop.Web/Views/Checkout/ShippingMethod.cshtml](src/Presentation/Nop.Web/Views/Checkout/ShippingMethod.cshtml)
- [src/Presentation/Nop.Web/Views/Customer/AddressAdd.cshtml](src/Presentation/Nop.Web/Views/Customer/AddressAdd.cshtml)
- [src/Presentation/Nop.Web/Views/Customer/AddressEdit.cshtml](src/Presentation/Nop.Web/Views/Customer/AddressEdit.cshtml)
- [src/Presentation/Nop.Web/Views/Customer/Addresses.cshtml](src/Presentation/Nop.Web/Views/Customer/Addresses.cshtml)
- [src/Presentation/Nop.Web/Views/Customer/Avatar.cshtml](src/Presentation/Nop.Web/Views/Customer/Avatar.cshtml)
- [src/Presentation/Nop.Web/Views/Customer/ChangePassword.cshtml](src/Presentation/Nop.Web/Views/Customer/ChangePassword.cshtml)
- [src/Presentation/Nop.Web/Views/Customer/DownloadableProducts.cshtml](src/Presentation/Nop.Web/Views/Customer/DownloadableProducts.cshtml)
- [src/Presentation/Nop.Web/Views/Customer/PasswordRecovery.cshtml](src/Presentation/Nop.Web/Views/Customer/PasswordRecovery.cshtml)
- [src/Presentation/Nop.Web/Views/Customer/PasswordRecoveryConfirm.cshtml](src/Presentation/Nop.Web/Views/Customer/PasswordRecoveryConfirm.cshtml)
- [src/Presentation/Nop.Web/Views/Customer/_CheckUsernameAvailability.cshtml](src/Presentation/Nop.Web/Views/Customer/_CheckUsernameAvailability.cshtml)
- [src/Presentation/Nop.Web/Views/Order/Details.cshtml](src/Presentation/Nop.Web/Views/Order/Details.cshtml)
- [src/Presentation/Nop.Web/Views/Order/ShipmentDetails.cshtml](src/Presentation/Nop.Web/Views/Order/ShipmentDetails.cshtml)
- [src/Presentation/Nop.Web/Views/ReturnRequest/ReturnRequest.cshtml](src/Presentation/Nop.Web/Views/ReturnRequest/ReturnRequest.cshtml)
- [src/Presentation/Nop.Web/Views/Shared/Components/OrderSummary/Default.cshtml](src/Presentation/Nop.Web/Views/Shared/Components/OrderSummary/Default.cshtml)
- [src/Presentation/Nop.Web/Views/Shared/_CreateOrUpdateAddress.cshtml](src/Presentation/Nop.Web/Views/Shared/_CreateOrUpdateAddress.cshtml)
- [src/Presentation/Nop.Web/Views/ShoppingCart/Cart.cshtml](src/Presentation/Nop.Web/Views/ShoppingCart/Cart.cshtml)
- [src/Presentation/Nop.Web/Views/ShoppingCart/Wishlist.cshtml](src/Presentation/Nop.Web/Views/ShoppingCart/Wishlist.cshtml)
- [src/Presentation/Nop.Web/wwwroot/js/public.billingaddress.js](src/Presentation/Nop.Web/wwwroot/js/public.billingaddress.js)
- [src/Presentation/Nop.Web/wwwroot/js/public.countryselect.js](src/Presentation/Nop.Web/wwwroot/js/public.countryselect.js)
- [src/Presentation/Nop.Web/wwwroot/js/public.onepagecheckout.js](src/Presentation/Nop.Web/wwwroot/js/public.onepagecheckout.js)

</details>



This page documents the shopping cart and checkout functionality in nopCommerce, explaining how products are added to the shopping cart, how the checkout process works, and how orders are created. For information about order management after an order has been placed, see [Order Management Services]().

## Overview

The shopping cart and checkout process in nopCommerce involves several interconnected components that manage the customer's product selection, price calculation, shipping and payment options, and finally order creation.

Title: Checkout and Order Workflow
```mermaid
flowchart TD
    A["CatalogController / ProductController"] -->|"Add to cart"| B["ShoppingCartController"]
    B -->|"Proceed to checkout"| C["CheckoutController"]
    C -->|"Place order"| D["OrderProcessingService"]
    
    subgraph "Shopping Cart Process"
        B1["ShoppingCartService.AddToCartAsync"]
        B2["ShoppingCartModelFactory.PrepareShoppingCartModelAsync"]
        B --- B1
        B --- B2
    end
    
    subgraph "Checkout Steps (OPC)"
        C1["OpcSaveBilling"]
        C2["OpcSaveShipping"]
        C3["OpcSaveShippingMethod"]
        C4["OpcSavePaymentMethod"]
        C5["OpcConfirmOrder"]
        
        C1 --> C2
        C2 --> C3
        C3 --> C4
        C4 --> C5
    end
    
    subgraph "Order Processing"
        D1["PlaceOrderAsync"]
        D2["ProcessPaymentAsync"]
        D3["ClearShoppingCartItemAsync"]
        
        D1 --> D2
        D2 --> D3
    end
```

Sources:
- [src/Presentation/Nop.Web/Controllers/ShoppingCartController.cs:46-47]()
- [src/Presentation/Nop.Web/Controllers/CheckoutController.cs:33-34]()
- [src/Libraries/Nop.Services/Orders/OrderProcessingService.cs:40-41]()

## Shopping Cart System

### Core Components

The shopping cart system manages `ShoppingCartItem` entities and transforms them into view models for the public store.

Title: Shopping Cart Class Associations
```mermaid
classDiagram
    class ShoppingCartController {
        +AddProductToCart_Catalog()
        +AddProductToCart_Details()
        +UpdateCart()
        +ApplyDiscountCoupon()
    }
    
    class IShoppingCartService {
        +AddToCartAsync()
        +UpdateShoppingCartItemAsync()
        +DeleteShoppingCartItemAsync()
        +GetShoppingCartAsync()
    }
    
    class ShoppingCartItem {
        +int ProductId
        +int CustomerId
        +int Quantity
        +string AttributesXml
        +decimal CustomerEnteredPrice
    }
    
    class IShoppingCartModelFactory {
        +PrepareShoppingCartModelAsync()
        +PrepareMiniShoppingCartModelAsync()
        +PrepareOrderTotalsModelAsync()
    }
    
    ShoppingCartController --> IShoppingCartService : "delegates logic"
    IShoppingCartService --> ShoppingCartItem : "manages entities"
    ShoppingCartController --> IShoppingCartModelFactory : "prepares UI"
```

Sources:
- [src/Presentation/Nop.Web/Controllers/ShoppingCartController.cs:74-75]()
- [src/Libraries/Nop.Services/Orders/ShoppingCartService.cs:31-32]()
- [src/Presentation/Nop.Web/Factories/ShoppingCartModelFactory.cs:31-32]()

### Adding Products to Cart

Products are added via `ShoppingCartController`. The `AddProductToCart_Catalog` method handles simple additions from category pages [src/Presentation/Nop.Web/Controllers/ShoppingCartController.cs:534-535](), while `AddProductToCart_Details` handles complex products with attributes from the product details page [src/Presentation/Nop.Web/Controllers/ShoppingCartController.cs:712-713]().

The `ShoppingCartService` performs validation during addition, checking for:
- Product availability and ACL [src/Libraries/Nop.Services/Orders/ShoppingCartService.cs:238-255]()
- Minimum/Maximum quantities [src/Libraries/Nop.Services/Orders/ShoppingCartService.cs:321-340]()
- Selected attributes and required products [src/Libraries/Nop.Services/Orders/ShoppingCartService.cs:360-400]()

### Cart and Wishlist Storage

Items are stored in the `ShoppingCartItem` table. The `ShoppingCartType` enum distinguishes between a standard cart and a wishlist [src/Libraries/Nop.Services/Orders/ShoppingCartService.cs:140-143](). Guests use a temporary customer record that persists cart items via browser cookies or session until registration/checkout.

## Checkout Process

### One-Page Checkout (OPC) Workflow

The default checkout is a single-page AJAX-driven workflow managed by `public.onepagecheckout.js` and `CheckoutController`.

1.  **Billing Address**: `OpcSaveBilling` saves the billing address and returns the next step [src/Presentation/Nop.Web/Controllers/CheckoutController.cs:458-459]().
2.  **Shipping Address**: `OpcSaveShipping` handles the shipping address if the items require shipping [src/Presentation/Nop.Web/Controllers/CheckoutController.cs:535-536]().
3.  **Shipping Method**: `OpcSaveShippingMethod` validates and saves the selected carrier option [src/Presentation/Nop.Web/Controllers/CheckoutController.cs:869-870]().
4.  **Payment Method**: `OpcSavePaymentMethod` prepares the payment info step [src/Presentation/Nop.Web/Controllers/CheckoutController.cs:936-937]().
5.  **Confirm Order**: `OpcConfirmOrder` initiates the final order placement [src/Presentation/Nop.Web/Controllers/CheckoutController.cs:1079-1080]().

Sources:
- [src/Presentation/Nop.Web/Controllers/CheckoutController.cs:43-44]()
- [src/Presentation/Nop.Web/wwwroot/js/public.onepagecheckout.js]()

### Address and Shipping Handling

Addresses are managed using `IAddressModelFactory` and `IAddressService`. During checkout, the system checks if a shipping address is required based on the cart contents using `IShoppingCartService.ShoppingCartRequiresShippingAsync` [src/Presentation/Nop.Web/Controllers/CheckoutController.cs:187-188]().

Shipping options are retrieved from active plugins via `IShippingService.GetShippingOptionsAsync` [src/Presentation/Nop.Web/Controllers/CheckoutController.cs:894-895]().

## Order Creation and Processing

### PlaceOrderAsync Flow

When the user confirms the order, `OrderProcessingService.PlaceOrderAsync` is invoked. This is the most critical method in the order lifecycle.

Title: PlaceOrderAsync Logic Flow
```mermaid
sequenceDiagram
    participant C as CheckoutController
    participant OPS as OrderProcessingService
    participant PTS as PaymentService
    participant SCS as ShoppingCartService
    
    C->>OPS: PlaceOrderAsync(processPaymentRequest)
    OPS->>OPS: ValidateOrderAsync()
    OPS->>OPS: PreparePlaceOrderDetailsAsync()
    Note right of OPS: Calculates Totals, Taxes, Discounts
    OPS->>PTS: ProcessPaymentAsync()
    Note right of PTS: Calls Plugin (PayPal, Manual, etc.)
    PTS-->>OPS: ProcessPaymentResult
    OPS->>OPS: InsertOrderAsync()
    OPS->>SCS: ClearShoppingCartItemAsync()
    OPS-->>C: PlaceOrderResult
```

Sources:
- [src/Libraries/Nop.Services/Orders/OrderProcessingService.cs:282-283]()
- [src/Libraries/Nop.Services/Orders/OrderProcessingService.cs:330-340]()

### Order Total Calculation

The `OrderTotalCalculationService` handles the complex logic of summing the order. It accounts for:
- **Subtotal**: Product prices multiplied by quantity [src/Libraries/Nop.Services/Orders/OrderTotalCalculationService.cs:115-120]().
- **Discounts**: Applied to subtotal, shipping, or total [src/Libraries/Nop.Services/Orders/OrderTotalCalculationService.cs:122-135]().
- **Shipping**: Calculated based on the selected method [src/Libraries/Nop.Services/Orders/OrderTotalCalculationService.cs:154-160]().
- **Tax**: Calculated via `ITaxService` [src/Libraries/Nop.Services/Orders/OrderTotalCalculationService.cs:94-95]().
- **Gift Cards & Reward Points**: Subtracted from the final total [src/Libraries/Nop.Services/Orders/OrderTotalCalculationService.cs:84-89]().

Sources:
- [src/Libraries/Nop.Services/Orders/OrderTotalCalculationService.cs:24-25]()
- [src/Libraries/Nop.Services/Orders/IOrderTotalCalculationService.cs]()

## Payment Integration

nopCommerce uses a plugin-based architecture for payments. The `IPaymentService` and `IPaymentPluginManager` orchestrate which methods are available to the customer.

1.  **Selection**: `CheckoutController.OpcSavePaymentMethod` saves the `PaymentMethodSystemName` to the customer's generic attributes [src/Presentation/Nop.Web/Controllers/CheckoutController.cs:985-986]().
2.  **Execution**: During `PlaceOrderAsync`, the system loads the plugin and calls `ProcessPaymentAsync` [src/Libraries/Nop.Services/Orders/OrderProcessingService.cs:365-370]().
3.  **Redirection**: If the payment method is "Redirection" (e.g., PayPal Standard), the user is sent to the provider after the order is created in a "Pending" state [src/Presentation/Nop.Web/Controllers/CheckoutController.cs:1150-1160]().

Sources:
- [src/Presentation/Nop.Web/Controllers/CheckoutController.cs:51-52]()
- [src/Libraries/Nop.Services/Orders/OrderProcessingService.cs:63-64]()

## Technical Summary Table

| Component | Responsibility | Key File |
| :--- | :--- | :--- |
| **Cart Logic** | CRUD for cart items and validation | `ShoppingCartService.cs` |
| **OPC UI** | JavaScript state machine for checkout | `public.onepagecheckout.js` |
| **Address Factory** | Prepares billing/shipping models | `AddressModelFactory.cs` |
| **Order Engine** | Core workflow for creating orders | `OrderProcessingService.cs` |
| **Price Engine** | Complex total and tax calculations | `OrderTotalCalculationService.cs` |

Sources:
- [src/Libraries/Nop.Services/Orders/ShoppingCartService.cs]()
- [src/Presentation/Nop.Web/wwwroot/js/public.onepagecheckout.js]()
- [src/Presentation/Nop.Web/Factories/AddressModelFactory.cs]()
- [src/Libraries/Nop.Services/Orders/OrderProcessingService.cs]()
- [src/Libraries/Nop.Services/Orders/OrderTotalCalculationService.cs]()

---

# Page: Customer Account Management

# Customer Account Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Libraries/Nop.Core/Domain/Customers/CustomerSettings.cs](src/Libraries/Nop.Core/Domain/Customers/CustomerSettings.cs)
- [src/Libraries/Nop.Core/Domain/Customers/MultiFactorAuthenticationSettings.cs](src/Libraries/Nop.Core/Domain/Customers/MultiFactorAuthenticationSettings.cs)
- [src/Libraries/Nop.Core/Domain/Orders/GetShoppingCartItemUnitPriceEvent.cs](src/Libraries/Nop.Core/Domain/Orders/GetShoppingCartItemUnitPriceEvent.cs)
- [src/Libraries/Nop.Core/Domain/Orders/ShoppingCartItemMovedToOrderItemEvent.cs](src/Libraries/Nop.Core/Domain/Orders/ShoppingCartItemMovedToOrderItemEvent.cs)
- [src/Libraries/Nop.Services/Authentication/External/ExternalAuthenticationService.cs](src/Libraries/Nop.Services/Authentication/External/ExternalAuthenticationService.cs)
- [src/Libraries/Nop.Services/Authentication/External/IExternalAuthenticationService.cs](src/Libraries/Nop.Services/Authentication/External/IExternalAuthenticationService.cs)
- [src/Libraries/Nop.Services/Customers/CustomerRegistrationService.cs](src/Libraries/Nop.Services/Customers/CustomerRegistrationService.cs)
- [src/Plugins/Nop.Plugin.Misc.RFQ/Content/styles.css](src/Plugins/Nop.Plugin.Misc.RFQ/Content/styles.css)
- [src/Plugins/Nop.Plugin.Misc.RFQ/Data/Mapping/Builders/QuoteBuilder.cs](src/Plugins/Nop.Plugin.Misc.RFQ/Data/Mapping/Builders/QuoteBuilder.cs)
- [src/Plugins/Nop.Plugin.Misc.RFQ/Views/CustomerQuote.cshtml](src/Plugins/Nop.Plugin.Misc.RFQ/Views/CustomerQuote.cshtml)
- [src/Plugins/Nop.Plugin.Misc.RFQ/Views/CustomerQuotes.cshtml](src/Plugins/Nop.Plugin.Misc.RFQ/Views/CustomerQuotes.cshtml)
- [src/Plugins/Nop.Plugin.Misc.RFQ/Views/CustomerRequest.cshtml](src/Plugins/Nop.Plugin.Misc.RFQ/Views/CustomerRequest.cshtml)
- [src/Plugins/Nop.Plugin.Misc.RFQ/Views/CustomerRequests.cshtml](src/Plugins/Nop.Plugin.Misc.RFQ/Views/CustomerRequests.cshtml)
- [src/Plugins/Nop.Plugin.Payments.Manual/Validators/PaymentInfoValidator.cs](src/Plugins/Nop.Plugin.Payments.Manual/Validators/PaymentInfoValidator.cs)
- [src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Views/Public/PaymentTokens.cshtml](src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Views/Public/PaymentTokens.cshtml)
- [src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Views/Public/PluginPaymentInfo.cshtml](src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Views/Public/PluginPaymentInfo.cshtml)
- [src/Plugins/Nop.Plugin.Tax.Avalara/Views/Checkout/AppliedCertificate.cshtml](src/Plugins/Nop.Plugin.Tax.Avalara/Views/Checkout/AppliedCertificate.cshtml)
- [src/Presentation/Nop.Web.Framework/Validators/RuleBuilderOptionsExtension.cs](src/Presentation/Nop.Web.Framework/Validators/RuleBuilderOptionsExtension.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/ExternalAuthenticationModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/ExternalAuthenticationModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/IExternalAuthenticationModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/IExternalAuthenticationModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/ExternalAuthentication/ExternalAuthenticationMethodListModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/ExternalAuthentication/ExternalAuthenticationMethodListModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/ExternalAuthentication/ExternalAuthenticationMethodSearchModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/ExternalAuthentication/ExternalAuthenticationMethodSearchModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Settings/CustomerSettingsModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Settings/CustomerSettingsModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Validators/Catalog/CategoryValidator.cs](src/Presentation/Nop.Web/Areas/Admin/Validators/Catalog/CategoryValidator.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Validators/Catalog/ManufacturerValidator.cs](src/Presentation/Nop.Web/Areas/Admin/Validators/Catalog/ManufacturerValidator.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Validators/Customers/CustomerValidator.cs](src/Presentation/Nop.Web/Areas/Admin/Validators/Customers/CustomerValidator.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Validators/Orders/ReturnRequestValidator.cs](src/Presentation/Nop.Web/Areas/Admin/Validators/Orders/ReturnRequestValidator.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Validators/Settings/CatalogSettingsValidator.cs](src/Presentation/Nop.Web/Areas/Admin/Validators/Settings/CatalogSettingsValidator.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Validators/Settings/CustomerUserSettingValidator.cs](src/Presentation/Nop.Web/Areas/Admin/Validators/Settings/CustomerUserSettingValidator.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Validators/Vendors/VendorValidator.cs](src/Presentation/Nop.Web/Areas/Admin/Validators/Vendors/VendorValidator.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Setting/_CustomerUser.Security.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Setting/_CustomerUser.Security.cshtml)
- [src/Presentation/Nop.Web/Factories/CustomerModelFactory.cs](src/Presentation/Nop.Web/Factories/CustomerModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/ICustomerModelFactory.cs](src/Presentation/Nop.Web/Factories/ICustomerModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/IShoppingCartModelFactory.cs](src/Presentation/Nop.Web/Factories/IShoppingCartModelFactory.cs)
- [src/Presentation/Nop.Web/Models/Customer/CustomerInfoModel.cs](src/Presentation/Nop.Web/Models/Customer/CustomerInfoModel.cs)
- [src/Presentation/Nop.Web/Models/Customer/MultiFactorAuthenticationModel.cs](src/Presentation/Nop.Web/Models/Customer/MultiFactorAuthenticationModel.cs)
- [src/Presentation/Nop.Web/Models/Customer/RegisterModel.cs](src/Presentation/Nop.Web/Models/Customer/RegisterModel.cs)
- [src/Presentation/Nop.Web/Validators/Common/AddressValidator.cs](src/Presentation/Nop.Web/Validators/Common/AddressValidator.cs)
- [src/Presentation/Nop.Web/Validators/Customer/CustomerInfoValidator.cs](src/Presentation/Nop.Web/Validators/Customer/CustomerInfoValidator.cs)
- [src/Presentation/Nop.Web/Validators/Customer/RegisterValidator.cs](src/Presentation/Nop.Web/Validators/Customer/RegisterValidator.cs)
- [src/Presentation/Nop.Web/Views/Catalog/_VendorProductReviews.cshtml](src/Presentation/Nop.Web/Views/Catalog/_VendorProductReviews.cshtml)
- [src/Presentation/Nop.Web/Views/Common/ContactUs.cshtml](src/Presentation/Nop.Web/Views/Common/ContactUs.cshtml)
- [src/Presentation/Nop.Web/Views/Common/ContactVendor.cshtml](src/Presentation/Nop.Web/Views/Common/ContactVendor.cshtml)
- [src/Presentation/Nop.Web/Views/Customer/CheckGiftCardBalance.cshtml](src/Presentation/Nop.Web/Views/Customer/CheckGiftCardBalance.cshtml)
- [src/Presentation/Nop.Web/Views/Customer/GdprTools.cshtml](src/Presentation/Nop.Web/Views/Customer/GdprTools.cshtml)
- [src/Presentation/Nop.Web/Views/Customer/Info.cshtml](src/Presentation/Nop.Web/Views/Customer/Info.cshtml)
- [src/Presentation/Nop.Web/Views/Customer/Login.cshtml](src/Presentation/Nop.Web/Views/Customer/Login.cshtml)
- [src/Presentation/Nop.Web/Views/Customer/MultiFactorAuthentication.cshtml](src/Presentation/Nop.Web/Views/Customer/MultiFactorAuthentication.cshtml)
- [src/Presentation/Nop.Web/Views/Customer/Register.cshtml](src/Presentation/Nop.Web/Views/Customer/Register.cshtml)
- [src/Presentation/Nop.Web/Views/Product/CustomerProductReviews.cshtml](src/Presentation/Nop.Web/Views/Product/CustomerProductReviews.cshtml)
- [src/Presentation/Nop.Web/Views/Product/ProductEmailAFriend.cshtml](src/Presentation/Nop.Web/Views/Product/ProductEmailAFriend.cshtml)
- [src/Presentation/Nop.Web/Views/ReturnRequest/CustomerReturnRequests.cshtml](src/Presentation/Nop.Web/Views/ReturnRequest/CustomerReturnRequests.cshtml)
- [src/Presentation/Nop.Web/Views/Shared/Components/SelectedCheckoutAttributes/Default.cshtml](src/Presentation/Nop.Web/Views/Shared/Components/SelectedCheckoutAttributes/Default.cshtml)
- [src/Presentation/Nop.Web/Views/ShoppingCart/EmailWishlist.cshtml](src/Presentation/Nop.Web/Views/ShoppingCart/EmailWishlist.cshtml)
- [src/Presentation/Nop.Web/Views/Vendor/ApplyVendor.cshtml](src/Presentation/Nop.Web/Views/Vendor/ApplyVendor.cshtml)
- [src/Presentation/Nop.Web/Views/Vendor/Info.cshtml](src/Presentation/Nop.Web/Views/Vendor/Info.cshtml)

</details>



This document covers the customer account management system in nopCommerce, including registration, authentication, profile management, external authentication, reward points, and customer-facing account views. It focuses on the implementation within the `Nop.Web` presentation layer and supporting services.

## Authentication and Registration

The authentication system handles login, logout, and registration through the `CustomerController` and `CustomerRegistrationService`. It supports multiple registration types (Standard, Email Validation, Admin Approval) and complex password policies.

### Registration Flow

```mermaid
sequenceDiagram
    participant Browser
    participant Register.cshtml
    participant CustomerController
    participant RegisterValidator
    participant CustomerRegistrationService
    participant CustomerService
    participant Database

    Browser->>CustomerController: "GET /register"
    CustomerController->>CustomerController: "Register()"
    CustomerController-->>Register.cshtml: "RegisterModel"
    
    Browser->>CustomerController: "POST /register"
    CustomerController->>RegisterValidator: "Validate(model)"
    RegisterValidator-->>CustomerController: "ValidationResult"
    
    CustomerController->>CustomerRegistrationService: "RegisterCustomerAsync(request)"
    CustomerRegistrationService->>CustomerService: "InsertCustomerAsync(customer)"
    CustomerService->>Database: "Save Customer & Password"
    
    CustomerRegistrationService->>CustomerRegistrationService: "Send notifications/activation"
    CustomerRegistrationService-->>CustomerController: "RegistrationResult"
    CustomerController-->>Browser: "Redirect to Result/Home"
```

The registration process is heavily influenced by `CustomerSettings`, which toggles features like usernames, gender, date of birth, and newsletter subscriptions.

Sources: [src/Presentation/Nop.Web/Views/Customer/Register.cshtml:18-122](), [src/Presentation/Nop.Web/Validators/Customer/RegisterValidator.cs:12-121](), [src/Libraries/Nop.Services/Customers/CustomerRegistrationService.cs:129-190]()

### Authentication Implementation

Authentication is handled via `ValidateCustomerAsync`, which checks credentials, account status (active/deleted), and lockout status.

| Method | File Path | Role |
| :--- | :--- | :--- |
| `ValidateCustomerAsync` | `CustomerRegistrationService.cs` | Validates credentials and handles login failure increments/lockouts. |
| `PasswordsMatch` | `CustomerRegistrationService.cs` | Compares entered password with stored hash/encrypted value. |
| `Login` | `Login.cshtml` | View for returning customers and guest checkout options. |

Sources: [src/Libraries/Nop.Services/Customers/CustomerRegistrationService.cs:138-175](), [src/Presentation/Nop.Web/Views/Customer/Login.cshtml:66-113]()

## External Authentication

nopCommerce allows users to log in using external providers (e.g., Facebook, Google). This is managed by the `ExternalAuthenticationService` and plugin-based providers.

### External Auth Logic Space to Code Entity Space

```mermaid
graph TD
    subgraph "Logic Space"
        ExternalLogin["User clicks External Login"]
        Callback["Provider redirects back"]
        Association["Link External ID to Nop Customer"]
        AutoReg["Auto-register if new user"]
    end

    subgraph "Code Entity Space"
        LoginView["Login.cshtml"]
        ExtSvc["ExternalAuthenticationService.cs"]
        ExtRecord["ExternalAuthenticationRecord"]
        RegSvc["CustomerRegistrationService.cs"]
    end

    ExternalLogin -.-> LoginView
    LoginView -- "InvokeAsync" --> ExtSvc
    Callback -- "Process" --> ExtSvc
    ExtSvc -- "CRUD" --> ExtRecord
    ExtSvc -- "SignIn/Register" --> RegSvc
```

Sources: [src/Libraries/Nop.Services/Authentication/External/ExternalAuthenticationService.cs:92-147](), [src/Presentation/Nop.Web/Views/Customer/Login.cshtml:114-116]()

## Customer Account Views

The "My Account" area is a collection of views allowing customers to manage their data. Most of these models are prepared by the `CustomerModelFactory`.

### Key Account Sections

*   **Customer Info**: Managed via `Info.cshtml`. Allows editing personal details, email, and custom attributes.
*   **Addresses**: Management of billing and shipping addresses.
*   **Orders**: View history and order details.
*   **Downloadable Products**: Access to digital goods purchased.
*   **Return Requests**: Submission and tracking of returns.
*   **Product Reviews**: Listing of reviews written by the customer.

Sources: [src/Presentation/Nop.Web/Views/Customer/Info.cshtml:20-140](), [src/Presentation/Nop.Web/Views/Product/CustomerProductReviews.cshtml:20-103](), [src/Presentation/Nop.Web/Factories/CustomerModelFactory.cs:38-152]()

### Model Factory and Data Flow

The `CustomerModelFactory` bridges the gap between domain entities and complex view models like `CustomerInfoModel` or `RegisterModel`.

```mermaid
graph LR
    subgraph "Services"
        CS["ICustomerService"]
        GAS["IGenericAttributeService"]
        LS["ILocalizationService"]
    end

    subgraph "Factory"
        CMF["CustomerModelFactory"]
    end

    subgraph "Models"
        CIM["CustomerInfoModel"]
        RM["RegisterModel"]
    end

    CS --> CMF
    GAS --> CMF
    LS --> CMF
    CMF -- "PrepareCustomerInfoModelAsync" --> CIM
    CMF -- "PrepareRegisterModelAsync" --> RM
```

Sources: [src/Presentation/Nop.Web/Factories/CustomerModelFactory.cs:38-152](), [src/Presentation/Nop.Web/Models/Customer/RegisterModel.cs:10-155]()

## Settings and Configuration

The behavior of the account management system is controlled by `CustomerSettings`.

| Setting | Purpose |
| :--- | :--- |
| `UsernamesEnabled` | Determines if users log in with Email or Username. |
| `UserRegistrationType` | Options: Standard, Email Validation, Admin Approval, Disabled. |
| `PasswordMinLength` | Enforces password complexity. |
| `FailedPasswordAllowedAttempts` | Number of attempts before `CannotLoginUntilDateUtc` is set. |
| `NewsletterEnabled` | Toggles the newsletter subscription checkbox during registration. |

Sources: [src/Libraries/Nop.Core/Domain/Customers/CustomerSettings.cs:13-188]()

## Multi-Factor Authentication (MFA)

MFA adds a layer of security by requiring a second verification step during login.

*   **View**: `MultiFactorAuthentication.cshtml` displays the configuration (e.g., enabling/disabling MFA or selecting a provider).
*   **Plugin System**: MFA providers are plugins managed by `IMultiFactorAuthenticationPluginManager`.
*   **Data Storage**: MFA settings are often stored as generic attributes against the customer record.

Sources: [src/Presentation/Nop.Web/Views/Customer/MultiFactorAuthentication.cshtml:1-50](), [src/Libraries/Nop.Services/Customers/CustomerRegistrationService.cs:33-33]()

## Additional Customer Actions

*   **Vendor Application**: Customers can apply to become vendors via `ApplyVendor.cshtml`. This involves uploading a logo and providing a description, which creates a `Vendor` record pending admin approval.
*   **GDPR Tools**: The `GdprTools.cshtml` view provides options for data export and account deletion requests as required by regulations.
*   **Contact Us/Vendor**: Public forms for general inquiries or contacting specific vendors.

Sources: [src/Presentation/Nop.Web/Views/Vendor/ApplyVendor.cshtml:11-103](), [src/Presentation/Nop.Web/Views/Common/ContactUs.cshtml:10-69](), [src/Presentation/Nop.Web/Views/Customer/GdprTools.cshtml:1-20]()

---

# Page: Admin Panel

# Admin Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Presentation/Nop.Web.Framework/Infrastructure/AdminWidgetZones.cs](src/Presentation/Nop.Web.Framework/Infrastructure/AdminWidgetZones.cs)
- [src/Presentation/Nop.Web.Framework/Models/BaseSearchModel.cs](src/Presentation/Nop.Web.Framework/Models/BaseSearchModel.cs)
- [src/Presentation/Nop.Web.Framework/Models/DataTables/ColumnProperty.cs](src/Presentation/Nop.Web.Framework/Models/DataTables/ColumnProperty.cs)
- [src/Presentation/Nop.Web.Framework/Models/DataTables/DataTablesModel.cs](src/Presentation/Nop.Web.Framework/Models/DataTables/DataTablesModel.cs)
- [src/Presentation/Nop.Web.Framework/Models/DataTables/FilterParameter.cs](src/Presentation/Nop.Web.Framework/Models/DataTables/FilterParameter.cs)
- [src/Presentation/Nop.Web.Framework/Models/IPagingRequestModel.cs](src/Presentation/Nop.Web.Framework/Models/IPagingRequestModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/ActivityLogModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/ActivityLogModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/CustomerModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/CustomerModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/OrderModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/OrderModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/ProductModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/ProductModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Payment/MethodRestrictions.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Payment/MethodRestrictions.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Security/AccessDenied.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Security/AccessDenied.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Security/Permissions.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Security/Permissions.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/Table.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/Table.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_AdminLayout.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_AdminLayout.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_AdminPopupLayout.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_AdminPopupLayout.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_GridLocalization.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_GridLocalization.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_Table.Definition.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_Table.Definition.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shipping/Restrictions.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shipping/Restrictions.cshtml)
- [src/Presentation/Nop.Web/Themes/DefaultClean/Content/css/print.css](src/Presentation/Nop.Web/Themes/DefaultClean/Content/css/print.css)
- [src/Presentation/Nop.Web/Views/Shared/_Print.cshtml](src/Presentation/Nop.Web/Views/Shared/_Print.cshtml)
- [src/Presentation/Nop.Web/Views/Shared/_Root.Head.cshtml](src/Presentation/Nop.Web/Views/Shared/_Root.Head.cshtml)
- [src/Presentation/Nop.Web/wwwroot/css/admin/styles.css](src/Presentation/Nop.Web/wwwroot/css/admin/styles.css)
- [src/Presentation/Nop.Web/wwwroot/css/admin/styles.rtl.css](src/Presentation/Nop.Web/wwwroot/css/admin/styles.rtl.css)
- [src/Presentation/Nop.Web/wwwroot/js/admin.common.js](src/Presentation/Nop.Web/wwwroot/js/admin.common.js)
- [src/Presentation/Nop.Web/wwwroot/js/admin.table.js](src/Presentation/Nop.Web/wwwroot/js/admin.table.js)

</details>



The Admin Panel provides the administrative interface for managing the nopCommerce e-commerce platform. It enables store administrators to manage products, orders, customers, settings, and other business operations through a web-based interface. This document covers the admin panel's architecture, layout system, UI components, and integration with the broader nopCommerce system.

For information about specific administrative functions like product management, see [Product Management](#5.2). For order and customer administration, see [Order and Customer Management](#5.3).

## Admin Panel Architecture

The admin panel operates as part of the presentation layer within the nopCommerce Areas structure. It follows ASP.NET Core's Area pattern to organize administrative functionality separately from the public store.

```mermaid
graph TB
    subgraph "Admin Area Structure"
        AdminArea["`AdminArea
        /Areas/Admin/`"]
        AdminControllers["`Admin Controllers
        ProductController
        OrderController
        CustomerController`"]
        AdminViews["`Admin Views
        _AdminLayout.cshtml
        _AdminPopupLayout.cshtml`"]
        AdminFactories["`Admin Model Factories
        ProductModelFactory
        OrderModelFactory
        CustomerModelFactory`"]
    end
    
    subgraph "Admin Infrastructure"
        AdminStyles["`Admin Styles
        styles.css
        styles.rtl.css`"]
        AdminJS["`Admin JavaScript
        admin.common.js
        admin.table.js`"]
        AdminComponents["`Admin Components
        DataTables
        Modal Windows`"]
    end
    
    AdminArea --> AdminControllers
    AdminArea --> AdminViews
    AdminArea --> AdminFactories
    
    AdminViews --> AdminStyles
    AdminViews --> AdminJS
    AdminViews --> AdminComponents
    
    AdminControllers --> AdminFactories
    AdminFactories --> AdminViews
```

Sources: [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_AdminLayout.cshtml:1-34](), [src/Presentation/Nop.Web/Areas/Admin/Factories/ProductModelFactory.cs:41-86](), [src/Presentation/Nop.Web/Areas/Admin/Factories/OrderModelFactory.cs:44-92]()

## Layout System

The admin panel uses two primary layout templates that provide the structural foundation for all administrative pages.

### Main Admin Layout

The `_AdminLayout.cshtml` serves as the master layout for standard admin pages, providing navigation, header, and content structure. It injects several services to handle localization, customer context, and events.

```mermaid
graph TB
    AdminLayout["`_AdminLayout.cshtml`"]
    
    subgraph "Layout Structure"
        Header["`Header Navigation
        navbar-dark bg-dark`"]
        Sidebar["`Sidebar Navigation
        main-sidebar`"]
        ContentWrapper["`Content Wrapper
        content-wrapper`"]
        Footer["`Footer
        main-footer`"]
    end
    
    subgraph "Header Components"
        SidebarToggle["`Sidebar Toggle
        #nopSideBarPusher`"]
        LanguageSelector["`Language Selector
        AdminLanguageSelectorViewComponent`"]
        MaintenanceMenu["`Maintenance Menu
        ClearCache / RestartApplication`"]
    end
    
    AdminLayout --> Header
    AdminLayout --> Sidebar
    AdminLayout --> ContentWrapper
    AdminLayout --> Footer
    
    Header --> SidebarToggle
    Header --> LanguageSelector
    Header --> MaintenanceMenu
```

Sources: [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_AdminLayout.cshtml:76-130](), [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_AdminLayout.cshtml:17-34]()

### Popup Layout

The `_AdminPopupLayout.cshtml` provides a simplified layout for modal windows and popup dialogs, omitting the main navigation sidebar.

| Component | Purpose | Implementation |
|-----------|---------|-------------|
| Modal Wrapper | Structural container | `wrapper`, `content-wrapper` |
| Notifications | Display system alerts | `Notifications.cshtml` |
| Security | CSRF protection | `nop-antiforgery-token` |
| Resources | Admin scripts | `_AdminScripts.cshtml` |

Sources: [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_AdminPopupLayout.cshtml:14-48]()

## Styling and UI Framework

The admin panel's visual design is built on the AdminLTE framework with extensive customizations. It supports both Left-to-Right (LTR) and Right-to-Left (RTL) layouts.

### Core Styling Architecture

The system dynamically switches between `styles.css` and `styles.rtl.css` based on the active language's direction property.

| Feature | CSS Class / Property | File Reference |
|---------|----------------------|----------------|
| Sticky Header | `.sticky-header-layout .content-header` | [src/Presentation/Nop.Web/wwwroot/css/admin/styles.css:202-208]() |
| Collapsible Cards | `.card.card-secondary` | [src/Presentation/Nop.Web/wwwroot/css/admin/styles.css:252-259]() |
| Search Blocks | `.card-search .search-body` | [src/Presentation/Nop.Web/wwwroot/css/admin/styles.css:318-326]() |
| Validation | `.field-validation-error` | [src/Presentation/Nop.Web/wwwroot/css/admin/styles.css:94-96]() |

Sources: [src/Presentation/Nop.Web/wwwroot/css/admin/styles.css:1-208](), [src/Presentation/Nop.Web/wwwroot/css/admin/styles.rtl.css:1-208]()

## JavaScript Framework

The admin panel JavaScript provides utilities for AJAX operations, UI state management, and grid interactions.

### Core JavaScript Utilities

```mermaid
graph TB
    subgraph "admin.common.js"
        CSRF["`addAntiForgeryToken(data)`"]
        UI["`showElement() / hideElement()`"]
        Store["`checkOverriddenStoreValue()`"]
        Errors["`display_nop_error(e)`"]
    end
    
    subgraph "admin.table.js"
        Grid["`DataTables Integration`"]
        MasterCB["`updateMasterCheckbox()`"]
    end
    
    CSRF --> Grid
    UI --> Grid
```

| Function | Purpose |
|----------|---------|
| `addAntiForgeryToken` | Appends `__RequestVerificationToken` to data objects for secure POST requests. |
| `display_nop_error` | Parses and alerts error messages returned from server-side JSON responses. |
| `initNestedSetting` | Manages visibility of dependent settings in configuration forms. |
| `showThrobber` | Displays a "Please Wait" loading overlay during long-running operations. |

Sources: [src/Presentation/Nop.Web/wwwroot/js/admin.common.js:111-122](), [src/Presentation/Nop.Web/wwwroot/js/admin.common.js:85-108](), [src/Presentation/Nop.Web/wwwroot/js/admin.common.js:191-206](), [src/Presentation/Nop.Web/wwwroot/js/admin.common.js:26-31]()

## Data Tables and Grid System

The admin panel uses a standardized grid system based on the `DataTables` library, configured via the `DataTablesModel`.

### Grid Implementation Flow

1.  **Model Definition**: The `DataTablesModel` class defines columns, AJAX URLs, and paging options.
2.  **View Rendering**: `Table.cshtml` renders the HTML table and initializes the jQuery plugin.
3.  **Definition Mapping**: `_Table.Definition.cshtml` maps C# properties to JavaScript configuration options.

```mermaid
graph LR
    subgraph "Code Entity Space"
        DTM["`DataTablesModel.cs`"]
        TC["`Table.cshtml`"]
        TD["`_Table.Definition.cshtml`"]
        AT["`admin.table.js`"]
    end
    
    subgraph "System Logic"
        Read["`UrlRead (AJAX POST)`"]
        Delete["`UrlDelete`"]
        Update["`UrlUpdate`"]
    end
    
    DTM --> TD
    TD --> TC
    TC --> AT
    AT --> Read
    TC --> Delete
```

Sources: [src/Presentation/Nop.Web.Framework/Models/DataTables/DataTablesModel.cs:6-181](), [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/Table.cshtml:31-59](), [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_Table.Definition.cshtml:152-226]()

### Key Grid Features
*   **Server-side Processing**: Enabled by default via `ServerSide = true`.
*   **Master Checkbox**: Handles bulk selection of rows across pages.
*   **Inline Editing**: Supports editable columns via `UrlUpdate` and `Editable` properties.
*   **Localization**: Integrated via `_GridLocalization.cshtml`.

Sources: [src/Presentation/Nop.Web.Framework/Models/DataTables/DataTablesModel.cs:19-32](), [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/Table.cshtml:72-94](), [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_Table.Definition.cshtml:231]()

---

# Page: Admin UI Framework and Styling

# Admin UI Framework and Styling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Libraries/Nop.Core/Domain/Common/CommonSettings.cs](src/Libraries/Nop.Core/Domain/Common/CommonSettings.cs)
- [src/Presentation/Nop.Web.Framework/Events/AdminTabStripCreated.cs](src/Presentation/Nop.Web.Framework/Events/AdminTabStripCreated.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/AdminWidgetZones.cs](src/Presentation/Nop.Web.Framework/Infrastructure/AdminWidgetZones.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/NopStaticFilesStartup.cs](src/Presentation/Nop.Web.Framework/Infrastructure/NopStaticFilesStartup.cs)
- [src/Presentation/Nop.Web.Framework/Menu/IAdminMenuPlugin.cs](src/Presentation/Nop.Web.Framework/Menu/IAdminMenuPlugin.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo450/AppSettingsMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo450/AppSettingsMigration.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo470/AppSettingsMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo470/AppSettingsMigration.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo490/AppSettingsMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo490/AppSettingsMigration.cs)
- [src/Presentation/Nop.Web.Framework/Models/BaseSearchModel.cs](src/Presentation/Nop.Web.Framework/Models/BaseSearchModel.cs)
- [src/Presentation/Nop.Web.Framework/Models/DataTables/ColumnProperty.cs](src/Presentation/Nop.Web.Framework/Models/DataTables/ColumnProperty.cs)
- [src/Presentation/Nop.Web.Framework/Models/DataTables/DataTablesModel.cs](src/Presentation/Nop.Web.Framework/Models/DataTables/DataTablesModel.cs)
- [src/Presentation/Nop.Web.Framework/Models/DataTables/FilterParameter.cs](src/Presentation/Nop.Web.Framework/Models/DataTables/FilterParameter.cs)
- [src/Presentation/Nop.Web.Framework/Models/IPagingRequestModel.cs](src/Presentation/Nop.Web.Framework/Models/IPagingRequestModel.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Filters/NotNullValidationMessageAttribute.cs](src/Presentation/Nop.Web.Framework/Mvc/Filters/NotNullValidationMessageAttribute.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/ModelBinding/NopResourceDisplayNameAttribute.cs](src/Presentation/Nop.Web.Framework/Mvc/ModelBinding/NopResourceDisplayNameAttribute.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Razor/NopRazorPage.cs](src/Presentation/Nop.Web.Framework/Mvc/Razor/NopRazorPage.cs)
- [src/Presentation/Nop.Web.Framework/TagHelpers/Admin/NopLabelTagHelper.cs](src/Presentation/Nop.Web.Framework/TagHelpers/Admin/NopLabelTagHelper.cs)
- [src/Presentation/Nop.Web.Framework/TagHelpers/Admin/NopOverrideStoreCheckboxHelper.cs](src/Presentation/Nop.Web.Framework/TagHelpers/Admin/NopOverrideStoreCheckboxHelper.cs)
- [src/Presentation/Nop.Web.Framework/TagHelpers/Admin/NopSelectTagHelper.cs](src/Presentation/Nop.Web.Framework/TagHelpers/Admin/NopSelectTagHelper.cs)
- [src/Presentation/Nop.Web.Framework/TagHelpers/Admin/NopTextAreaTagHelper.cs](src/Presentation/Nop.Web.Framework/TagHelpers/Admin/NopTextAreaTagHelper.cs)
- [src/Presentation/Nop.Web.Framework/TagHelpers/Public/InputTagHelper.cs](src/Presentation/Nop.Web.Framework/TagHelpers/Public/InputTagHelper.cs)
- [src/Presentation/Nop.Web.Framework/TagHelpers/Public/LabelTagHelper.cs](src/Presentation/Nop.Web.Framework/TagHelpers/Public/LabelTagHelper.cs)
- [src/Presentation/Nop.Web.Framework/TagHelpers/Public/TextAreaTagHelper.cs](src/Presentation/Nop.Web.Framework/TagHelpers/Public/TextAreaTagHelper.cs)
- [src/Presentation/Nop.Web.Framework/TagHelpers/Shared/NopAntiForgeryTokenTagHelper.cs](src/Presentation/Nop.Web.Framework/TagHelpers/Shared/NopAntiForgeryTokenTagHelper.cs)
- [src/Presentation/Nop.Web.Framework/TagHelpers/Shared/NopLinkTagHelper.cs](src/Presentation/Nop.Web.Framework/TagHelpers/Shared/NopLinkTagHelper.cs)
- [src/Presentation/Nop.Web.Framework/TagHelpers/Shared/NopRequiredTagHelper.cs](src/Presentation/Nop.Web.Framework/TagHelpers/Shared/NopRequiredTagHelper.cs)
- [src/Presentation/Nop.Web.Framework/TagHelpers/Shared/NopScriptTagHelper.cs](src/Presentation/Nop.Web.Framework/TagHelpers/Shared/NopScriptTagHelper.cs)
- [src/Presentation/Nop.Web.Framework/Themes/ThemeContext.cs](src/Presentation/Nop.Web.Framework/Themes/ThemeContext.cs)
- [src/Presentation/Nop.Web.Framework/UI/INopHtmlHelper.cs](src/Presentation/Nop.Web.Framework/UI/INopHtmlHelper.cs)
- [src/Presentation/Nop.Web.Framework/UI/NopHtmlHelper.cs](src/Presentation/Nop.Web.Framework/UI/NopHtmlHelper.cs)
- [src/Presentation/Nop.Web.Framework/WebOptimizer/DefaultAsset.cs](src/Presentation/Nop.Web.Framework/WebOptimizer/DefaultAsset.cs)
- [src/Presentation/Nop.Web.Framework/WebOptimizer/INopAssetHelper.cs](src/Presentation/Nop.Web.Framework/WebOptimizer/INopAssetHelper.cs)
- [src/Presentation/Nop.Web.Framework/WebOptimizer/NopAssetHelper.cs](src/Presentation/Nop.Web.Framework/WebOptimizer/NopAssetHelper.cs)
- [src/Presentation/Nop.Web.Framework/WebOptimizer/NopDefaultAssetHelper.cs](src/Presentation/Nop.Web.Framework/WebOptimizer/NopDefaultAssetHelper.cs)
- [src/Presentation/Nop.Web.Framework/WebOptimizer/Processors/NopCssMinifier.cs](src/Presentation/Nop.Web.Framework/WebOptimizer/Processors/NopCssMinifier.cs)
- [src/Presentation/Nop.Web.Framework/WebOptimizer/Processors/NopJsMinifier.cs](src/Presentation/Nop.Web.Framework/WebOptimizer/Processors/NopJsMinifier.cs)
- [src/Presentation/Nop.Web.Framework/WebOptimizer/WebOptimizerConfig.cs](src/Presentation/Nop.Web.Framework/WebOptimizer/WebOptimizerConfig.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/ActivityLogModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/ActivityLogModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/CustomerModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/CustomerModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/OrderModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/OrderModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/ProductModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/ProductModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Settings/GeneralCommonSettingsModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Settings/GeneralCommonSettingsModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Language/Create.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Language/Create.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Language/Edit.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Language/Edit.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Language/_CreateOrUpdate.Info.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Language/_CreateOrUpdate.Info.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Payment/MethodRestrictions.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Payment/MethodRestrictions.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Security/AccessDenied.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Security/AccessDenied.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Security/Permissions.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Security/Permissions.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Setting/GeneralCommon.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Setting/GeneralCommon.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/Delete.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/Delete.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/EditorTemplates/Date.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/EditorTemplates/Date.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/EditorTemplates/DateNullable.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/EditorTemplates/DateNullable.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/EditorTemplates/DateTime.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/EditorTemplates/DateTime.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/EditorTemplates/DateTimeNullable.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/EditorTemplates/DateTimeNullable.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/EditorTemplates/Decimal.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/EditorTemplates/Decimal.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/EditorTemplates/DecimalNullable.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/EditorTemplates/DecimalNullable.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/EditorTemplates/Double.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/EditorTemplates/Double.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/EditorTemplates/Int32.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/EditorTemplates/Int32.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/EditorTemplates/Int32Nullable.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/EditorTemplates/Int32Nullable.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/EditorTemplates/MultiSelect.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/EditorTemplates/MultiSelect.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/EditorTemplates/MultiSelectString.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/EditorTemplates/MultiSelectString.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/EditorTemplates/Select.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/EditorTemplates/Select.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/EditorTemplates/SelectString.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/EditorTemplates/SelectString.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/Menu.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/Menu.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/Table.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/Table.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_AddressAttributes.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_AddressAttributes.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_AdminLayout.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_AdminLayout.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_AdminPopupLayout.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_AdminPopupLayout.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_AdminScripts.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_AdminScripts.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_GridLocalization.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_GridLocalization.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_Table.Definition.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_Table.Definition.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shipping/Restrictions.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shipping/Restrictions.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/_ViewImports.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/_ViewImports.cshtml)
- [src/Presentation/Nop.Web/Models/Common/AdminHeaderLinksModel.cs](src/Presentation/Nop.Web/Models/Common/AdminHeaderLinksModel.cs)
- [src/Presentation/Nop.Web/Models/Common/HeaderLinksModel.cs](src/Presentation/Nop.Web/Models/Common/HeaderLinksModel.cs)
- [src/Presentation/Nop.Web/Themes/DefaultClean/Content/css/print.css](src/Presentation/Nop.Web/Themes/DefaultClean/Content/css/print.css)
- [src/Presentation/Nop.Web/Themes/DefaultClean/Views/Shared/Head.cshtml](src/Presentation/Nop.Web/Themes/DefaultClean/Views/Shared/Head.cshtml)
- [src/Presentation/Nop.Web/Themes/DefaultClean/Views/_ViewImports.cshtml](src/Presentation/Nop.Web/Themes/DefaultClean/Views/_ViewImports.cshtml)
- [src/Presentation/Nop.Web/Views/Shared/Components/HeaderLinks/Default.cshtml](src/Presentation/Nop.Web/Views/Shared/Components/HeaderLinks/Default.cshtml)
- [src/Presentation/Nop.Web/Views/Shared/_Print.cshtml](src/Presentation/Nop.Web/Views/Shared/_Print.cshtml)
- [src/Presentation/Nop.Web/Views/Shared/_Root.Head.cshtml](src/Presentation/Nop.Web/Views/Shared/_Root.Head.cshtml)
- [src/Presentation/Nop.Web/Views/_ViewImports.cshtml](src/Presentation/Nop.Web/Views/_ViewImports.cshtml)
- [src/Presentation/Nop.Web/gulp/tasks/copyDependencies.js](src/Presentation/Nop.Web/gulp/tasks/copyDependencies.js)
- [src/Presentation/Nop.Web/package-lock.json](src/Presentation/Nop.Web/package-lock.json)
- [src/Presentation/Nop.Web/package.json](src/Presentation/Nop.Web/package.json)
- [src/Presentation/Nop.Web/wwwroot/css/admin/styles.css](src/Presentation/Nop.Web/wwwroot/css/admin/styles.css)
- [src/Presentation/Nop.Web/wwwroot/css/admin/styles.rtl.css](src/Presentation/Nop.Web/wwwroot/css/admin/styles.rtl.css)
- [src/Presentation/Nop.Web/wwwroot/js/admin.common.js](src/Presentation/Nop.Web/wwwroot/js/admin.common.js)
- [src/Presentation/Nop.Web/wwwroot/js/admin.table.js](src/Presentation/Nop.Web/wwwroot/js/admin.table.js)
- [src/Presentation/Nop.Web/wwwroot/lib_npm/chart.js/chart.umd.js.min.map](src/Presentation/Nop.Web/wwwroot/lib_npm/chart.js/chart.umd.js.min.map)
- [src/Presentation/Nop.Web/wwwroot/lib_npm/chart.js/chart.umd.min.js](src/Presentation/Nop.Web/wwwroot/lib_npm/chart.js/chart.umd.min.js)
- [src/Presentation/Nop.Web/wwwroot/lib_npm/chart.js/chart.umd.min.js.map](src/Presentation/Nop.Web/wwwroot/lib_npm/chart.js/chart.umd.min.js.map)
- [src/Presentation/Nop.Web/wwwroot/lib_npm/driver.js/driver.js.iife.min.js](src/Presentation/Nop.Web/wwwroot/lib_npm/driver.js/driver.js.iife.min.js)
- [src/Presentation/Nop.Web/wwwroot/lib_npm/jquery-migrate/jquery-migrate.js](src/Presentation/Nop.Web/wwwroot/lib_npm/jquery-migrate/jquery-migrate.js)
- [src/Presentation/Nop.Web/wwwroot/lib_npm/jquery-ui-touch-punch/jquery.ui.touch-punch.min.js](src/Presentation/Nop.Web/wwwroot/lib_npm/jquery-ui-touch-punch/jquery.ui.touch-punch.min.js)
- [src/Presentation/Nop.Web/wwwroot/lib_npm/jsrender/jsrender.min.js](src/Presentation/Nop.Web/wwwroot/lib_npm/jsrender/jsrender.min.js)
- [src/Presentation/Nop.Web/wwwroot/lib_npm/jsrender/jsrender.min.js.map](src/Presentation/Nop.Web/wwwroot/lib_npm/jsrender/jsrender.min.js.map)
- [src/Presentation/Nop.Web/wwwroot/lib_npm/magnific-popup/jquery.magnific-popup.min.js](src/Presentation/Nop.Web/wwwroot/lib_npm/magnific-popup/jquery.magnific-popup.min.js)
- [src/Presentation/Nop.Web/wwwroot/lib_npm/magnific-popup/magnific-popup.css](src/Presentation/Nop.Web/wwwroot/lib_npm/magnific-popup/magnific-popup.css)
- [src/Presentation/Nop.Web/wwwroot/lib_npm/overlayscrollbars/browser/overlayscrollbars.browser.es5.min.js](src/Presentation/Nop.Web/wwwroot/lib_npm/overlayscrollbars/browser/overlayscrollbars.browser.es5.min.js)
- [src/Presentation/Nop.Web/wwwroot/lib_npm/overlayscrollbars/browser/overlayscrollbars.browser.es6.min.js](src/Presentation/Nop.Web/wwwroot/lib_npm/overlayscrollbars/browser/overlayscrollbars.browser.es6.min.js)
- [src/Presentation/Nop.Web/wwwroot/lib_npm/overlayscrollbars/styles/overlayscrollbars.min.css](src/Presentation/Nop.Web/wwwroot/lib_npm/overlayscrollbars/styles/overlayscrollbars.min.css)

</details>



## Purpose and Scope

This document details the administrative interface architecture, styling system, and UI components of the nopCommerce admin panel. It covers the layout system, CSS framework, JavaScript utilities, and data presentation components that power the backend management interface.

## Overview

The nopCommerce admin UI framework is built on AdminLTE 3 (Bootstrap 4 based) with custom styling and JavaScript utilities. The architecture centers around reusable layout templates, a comprehensive CSS framework, and interactive components for data management.

**Admin UI Framework Architecture**
```mermaid
graph TD
    A["AdminUIFramework"] --> B["LayoutSystem"]
    A --> C["StylesCSS"]  
    A --> D["AdminCommonJS"]
    A --> E["DataComponents"]
    
    B --> B1["_AdminLayout.cshtml"]
    B --> B2["_AdminPopupLayout.cshtml"]
    B --> B3["BaseAdminController"]
    
    C --> C1["styles.css"]
    C --> C2["styles.rtl.css"]
    C --> C3["CardComponents"]
    
    D --> D1["admin.common.js"]
    D --> D2["admin.table.js"]
    D --> D3["AjaxOperations"]
    
    E --> E1["DataTablesModel"]
    E --> E2["ProductModelFactory"] 
    E --> E3["OrderModelFactory"]
    E --> E4["CustomerModelFactory"]
```

The framework provides consistent UI patterns across all admin controllers. Data preparation is handled by dedicated model factories such as `ProductModelFactory`, `OrderModelFactory`, and `CustomerModelFactory`, which transform domain entities into view models suitable for the AdminLTE-based interface.

Sources: 
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_AdminLayout.cshtml:1-200]()
- [src/Presentation/Nop.Web/wwwroot/css/admin/styles.css:1-300]()
- [src/Presentation/Nop.Web/wwwroot/js/admin.common.js:1-150]()
- [src/Presentation/Nop.Web/Areas/Admin/Factories/ProductModelFactory.cs:41-131]()
- [src/Presentation/Nop.Web/Areas/Admin/Factories/OrderModelFactory.cs:44-141]()
- [src/Presentation/Nop.Web/Areas/Admin/Factories/CustomerModelFactory.cs:37-123]()

## Layout System

The admin layout system is implemented through Razor layout templates that provide consistent structure across all admin pages.

### _AdminLayout.cshtml Structure

The main admin layout template defines the core structure used by standard admin pages. It utilizes `AdminWidgetZones` to allow plugins to inject content into specific areas of the interface.

**_AdminLayout.cshtml Component Structure**
```mermaid
graph TD
    A["_AdminLayout.cshtml"] --> B["MainHeader"]
    A --> C["MainSidebar"]  
    A --> D["ContentWrapper"]
    
    B --> B1["NavbarToggle"]
    B --> B2["BrandLink"]
    B --> B3["AdminLanguageSelector"]
    B --> B4["MaintenanceMenu"]
    
    C --> C1["SidebarForm"]
    C --> C2["AdminWidgetZones"]
    C --> C3["MenuComponent"]
    
    D --> D1["ContentHeader"]
    D --> D2["NotificationsPartial"]
    D3["PageContent"] --> D2
    
    B4 --> B4A["ClearCache"]
    B4 --> B4B["RestartApplication"]
```

The layout integrates several key components:
- `AdminLanguageSelectorViewComponent` for language switching [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_AdminLayout.cshtml:93-93]().
- `AdminWidgetViewComponent` for extensible widget zones such as `AdminWidgetZones.HeaderBefore` [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_AdminLayout.cshtml:75-75]().
- Maintenance operations through `CommonController` actions like `ClearCache` and `RestartApplication` [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_AdminLayout.cshtml:118-132]().
- A throbber/loader overlay for long-running operations [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_AdminLayout.cshtml:53-64]().

### Layout Templates

| Template | Purpose | Key File |
|----------|---------|-------------|
| `_AdminLayout.cshtml` | Standard admin pages | [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_AdminLayout.cshtml]() |
| `_AdminPopupLayout.cshtml` | Modal dialogs and popups | [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_AdminPopupLayout.cshtml]() |

Sources:
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_AdminLayout.cshtml:1-200]()
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_AdminPopupLayout.cshtml:1-48]()

## CSS Framework

The admin styling system is implemented through two main stylesheets providing comprehensive UI component styling.

### CSS Architecture

**CSS Module Organization**
```mermaid
graph TD
    A["AdminCSS"] --> B["CommonStyles"]
    A --> C["LayoutStyles"]
    A --> D["ComponentStyles"]
    A --> E["DataTableStyles"]
    
    B --> B1["content-wrapper"]
    B --> B2["content-header"] 
    B --> B3["form-control"]
    B --> B4["btn-primary"]
    
    C --> C1["main-header"]
    C --> C2["main-sidebar"]
    C --> C3["nav-sidebar"]
    C --> C4["sticky-header-layout"]
    
    D --> D1["card-secondary"]
    D --> D2["card-search"]
    D --> D3["onoffswitch"]
    
    E --> E1["dataTable"]
    E --> E2["dt-scroll"]
    E --> E3["checkboxGroups"]
```

### Key CSS Classes and Components

**Core Layout Classes:**
- `.content-wrapper`: Main content container with background `#ecf0f5` [src/Presentation/Nop.Web/wwwroot/css/admin/styles.css:10-12]().
- `.content-header`: Page header with sticky positioning support [src/Presentation/Nop.Web/wwwroot/css/admin/styles.css:202-208]().
- `.card.card-secondary`: Primary content cards with blue top border `#00c0ef` [src/Presentation/Nop.Web/wwwroot/css/admin/styles.css:252-259]().

**Status and Notifications:**
- `.true-icon`: Blue icon for boolean true values [src/Presentation/Nop.Web/wwwroot/css/admin/styles.css:115-118]().
- `.false-icon`: Red icon for boolean false values [src/Presentation/Nop.Web/wwwroot/css/admin/styles.css:120-123]().
- `.new-item-notification`: Animated red badge for new items [src/Presentation/Nop.Web/wwwroot/css/admin/styles.css:129-147]().

### RTL Support

The admin UI provides comprehensive support for right-to-left languages through `styles.rtl.css`. This file reverses directions (e.g., `float: right` becomes `float: left`) and adjusts paddings/margins for RTL reading order [src/Presentation/Nop.Web/wwwroot/css/admin/styles.rtl.css:58-64]().

Sources:
- [src/Presentation/Nop.Web/wwwroot/css/admin/styles.css:1-350]()
- [src/Presentation/Nop.Web/wwwroot/css/admin/styles.rtl.css:1-350]()

## JavaScript Framework

The admin JavaScript framework provides interactive functionality through custom utilities and third-party library integrations.

### Core JavaScript Utilities (`admin.common.js`)

**UI Helpers:**
- `showThrobber(message)`: Displays a "Please wait" overlay with a custom message [src/Presentation/Nop.Web/wwwroot/js/admin.common.js:26-31]().
- `OpenWindow(query, w, h, scroll)`: Opens a centered popup window [src/Presentation/Nop.Web/wwwroot/js/admin.common.js:17-24]().

**Form and Settings Management:**
- `checkOverriddenStoreValue(obj, selector)`: Handles multi-store setting overrides by enabling/disabling inputs based on checkbox state [src/Presentation/Nop.Web/wwwroot/js/admin.common.js:61-76]().
- `toggleNestedSetting(parentSettingName, parentFormGroupId)`: Manages visibility of child settings based on a parent checkbox [src/Presentation/Nop.Web/wwwroot/js/admin.common.js:179-185]().
- `addAntiForgeryToken(data)`: Appends the CSRF `__RequestVerificationToken` to AJAX data objects [src/Presentation/Nop.Web/wwwroot/js/admin.common.js:111-122]().

Sources:
- [src/Presentation/Nop.Web/wwwroot/js/admin.common.js:1-210]()

## DataTables Grid System

The admin UI uses a specialized implementation of DataTables for all data grids, controlled via the `DataTablesModel`.

### Grid Implementation Architecture

**DataTables Component Architecture**
```mermaid
graph TD
    A["DataTablesModel"] --> B["TableDefinition"]
    A --> C["TableRendering"]
    A --> D["TableOperations"]
    
    B --> B1["_Table.Definition.cshtml"]
    B --> B2["ColumnProperty"]
    B --> B3["FilterParameter"]
    
    C --> C1["Table.cshtml"]
    C2["DataUrl"] --> C1
    
    D --> D1["UrlRead"]
    D --> D2["UrlUpdate"] 
    D --> D3["UrlDelete"]
    D --> D4["MasterCheckBox"]
```

### Key Grid Features

1.  **Server-Side Processing**: Enabled via `Model.ServerSide`, allowing for efficient handling of large datasets [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_Table.Definition.cshtml:120-125]().
2.  **Filtering**: Grids automatically collect values from filter inputs (strings, booleans, ints) and include them in the AJAX request [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_Table.Definition.cshtml:166-220]().
3.  **Master Checkbox**: Provides bulk selection functionality. Selection state is maintained in a `selectedIds` array [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/Table.cshtml:72-94]().
4.  **Inline Deletion**: `table_deletedata_[TableName]` functions handle AJAX DELETE requests with anti-forgery tokens and standard confirmation dialogs [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/Table.cshtml:107-151]().

Sources:
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/Table.cshtml:1-151]()
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_Table.Definition.cshtml:1-240]()

## Admin UI Components

### Card and Search Panels

Admin pages use collapsible cards for content organization and search filters.

-   **Search Panels**: Wrapped in `.card-search`, these panels often default to a closed state and are toggled via `.icon-collapse` [src/Presentation/Nop.Web/wwwroot/css/admin/styles.css:311-350]().
-   **Collapsible Cards**: Implemented using `.card.card-secondary`. When collapsed, the border color changes to `#d2d6de` [src/Presentation/Nop.Web/wwwroot/css/admin/styles.css:252-263]().

### Multi-Store Overrides

The admin panel supports per-store configuration overrides.
-   **UI**: Represented by checkboxes with the `.multi-store-override-option` class [src/Presentation/Nop.Web/wwwroot/js/admin.common.js:34-36]().
-   **Logic**: `checkOverriddenStoreValue` ensures that when an override is not checked, the associated input is disabled to prevent accidental modifications to the global value [src/Presentation/Nop.Web/wwwroot/js/admin.common.js:61-76]().

Sources:
- [src/Presentation/Nop.Web/wwwroot/css/admin/styles.css:248-350]()
- [src/Presentation/Nop.Web/wwwroot/js/admin.common.js:34-76]()
- [src/Presentation/Nop.Web/Areas/Admin/Views/Setting/GeneralCommon.cshtml:76-85]()

---

# Page: Product Management

# Product Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Libraries/Nop.Core/Domain/Catalog/Product.cs](src/Libraries/Nop.Core/Domain/Catalog/Product.cs)
- [src/Libraries/Nop.Core/Domain/Catalog/ProductEditorSettings.cs](src/Libraries/Nop.Core/Domain/Catalog/ProductEditorSettings.cs)
- [src/Libraries/Nop.Services/Catalog/CopyProductService.cs](src/Libraries/Nop.Services/Catalog/CopyProductService.cs)
- [src/Libraries/Nop.Services/Catalog/IProductTagService.cs](src/Libraries/Nop.Services/Catalog/IProductTagService.cs)
- [src/Libraries/Nop.Services/Catalog/ProductTagService.cs](src/Libraries/Nop.Services/Catalog/ProductTagService.cs)
- [src/Libraries/Nop.Services/ExportImport/ExportManager.cs](src/Libraries/Nop.Services/ExportImport/ExportManager.cs)
- [src/Libraries/Nop.Services/ExportImport/ExportProductAttribute.cs](src/Libraries/Nop.Services/ExportImport/ExportProductAttribute.cs)
- [src/Libraries/Nop.Services/ExportImport/ExportSpecificationAttribute.cs](src/Libraries/Nop.Services/ExportImport/ExportSpecificationAttribute.cs)
- [src/Libraries/Nop.Services/ExportImport/Help/PropertyByName.cs](src/Libraries/Nop.Services/ExportImport/Help/PropertyByName.cs)
- [src/Libraries/Nop.Services/ExportImport/Help/PropertyManager.cs](src/Libraries/Nop.Services/ExportImport/Help/PropertyManager.cs)
- [src/Libraries/Nop.Services/ExportImport/IExportManager.cs](src/Libraries/Nop.Services/ExportImport/IExportManager.cs)
- [src/Libraries/Nop.Services/ExportImport/IImportManager.cs](src/Libraries/Nop.Services/ExportImport/IImportManager.cs)
- [src/Libraries/Nop.Services/ExportImport/ImportManager.cs](src/Libraries/Nop.Services/ExportImport/ImportManager.cs)
- [src/Libraries/Nop.Services/ExportImport/ImportOrderMetadata.cs](src/Libraries/Nop.Services/ExportImport/ImportOrderMetadata.cs)
- [src/Libraries/Nop.Services/ExportImport/ImportProductMetadata.cs](src/Libraries/Nop.Services/ExportImport/ImportProductMetadata.cs)
- [src/Libraries/Nop.Services/ExportImport/WorkbookMetadata.cs](src/Libraries/Nop.Services/ExportImport/WorkbookMetadata.cs)
- [src/Plugins/Nop.Plugin.Misc.RFQ/Views/Admin/AdminQuotes.cshtml](src/Plugins/Nop.Plugin.Misc.RFQ/Views/Admin/AdminQuotes.cshtml)
- [src/Plugins/Nop.Plugin.Misc.RFQ/Views/Admin/AdminRequests.cshtml](src/Plugins/Nop.Plugin.Misc.RFQ/Views/Admin/AdminRequests.cshtml)
- [src/Presentation/Nop.Web.Framework/Models/ActionConfirmationModel.cs](src/Presentation/Nop.Web.Framework/Models/ActionConfirmationModel.cs)
- [src/Presentation/Nop.Web.Framework/Models/DeleteConfirmationModel.cs](src/Presentation/Nop.Web.Framework/Models/DeleteConfirmationModel.cs)
- [src/Presentation/Nop.Web.Framework/TagHelpers/Admin/NopActionConfirmationTagHelper.cs](src/Presentation/Nop.Web.Framework/TagHelpers/Admin/NopActionConfirmationTagHelper.cs)
- [src/Presentation/Nop.Web.Framework/TagHelpers/Admin/NopDeleteConfirmationTagHelper.cs](src/Presentation/Nop.Web.Framework/TagHelpers/Admin/NopDeleteConfirmationTagHelper.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/CurrencyController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/CurrencyController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/CustomerController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/CustomerController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/MessageTemplateController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/MessageTemplateController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/OrderController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/OrderController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/PaymentController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/PaymentController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/ProductController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/ProductController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/SecurityController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/SecurityController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/ShippingController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/ShippingController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/VendorController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/VendorController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Catalog/AddAssociatedProductSearchModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Catalog/AddAssociatedProductSearchModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Catalog/ProductModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Catalog/ProductModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Catalog/TierPriceModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Catalog/TierPriceModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Settings/ProductEditorSettingsModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Settings/ProductEditorSettingsModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Order/AddShipment.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Order/AddShipment.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Order/ShipmentDetails.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Order/ShipmentDetails.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Order/_OrderDetails.BillingShipping.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Order/_OrderDetails.BillingShipping.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Order/_OrderDetails.Info.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Order/_OrderDetails.Info.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Order/_OrderDetails.Products.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Order/_OrderDetails.Products.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/AssociateProductToAttributeValuePopup.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/AssociateProductToAttributeValuePopup.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/AssociatedProductAddPopup.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/AssociatedProductAddPopup.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/BulkEdit.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/BulkEdit.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/CrossSellProductAddPopup.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/CrossSellProductAddPopup.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/ProductAttributeMappingCreate.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/ProductAttributeMappingCreate.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/ProductAttributeMappingEdit.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/ProductAttributeMappingEdit.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/ProductTags.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/ProductTags.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/RelatedProductAddPopup.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/RelatedProductAddPopup.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/RequiredProductAddPopup.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/RequiredProductAddPopup.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.CrossSellsProducts.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.CrossSellsProducts.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.Info.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.Info.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.Prices.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.Prices.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.ProductAttributes.Combinations.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.ProductAttributes.Combinations.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.ProductAttributes.Info.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.ProductAttributes.Info.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.ProductAttributes.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.ProductAttributes.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.RelatedProducts.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.RelatedProducts.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.SpecificationAttributes.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.SpecificationAttributes.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.StockQuantityHistory.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.StockQuantityHistory.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdateProductAttributeMapping.Values.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdateProductAttributeMapping.Values.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdateProductAttributeMapping.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdateProductAttributeMapping.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdateTierPrice.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdateTierPrice.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/_ProductEditorSettingsModal.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/_ProductEditorSettingsModal.cshtml)
- [src/Presentation/Nop.Web/Models/Common/PagerModel.cs](src/Presentation/Nop.Web/Models/Common/PagerModel.cs)
- [src/Presentation/Nop.Web/Views/Shared/Components/RecentlyViewedProductsBlock/Default.cshtml](src/Presentation/Nop.Web/Views/Shared/Components/RecentlyViewedProductsBlock/Default.cshtml)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Localization/LocalizedEntityServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Localization/LocalizedEntityServiceTests.cs)

</details>



This document details the product management features in the nopCommerce Admin Panel. It covers the creation, editing, and management of products, including handling product attributes, specifications, categories, manufacturers, import/export functionality, and bulk operations.

For information about product display on the public store front, see [Catalog and Product Display](). For details about the product service functionality, see [Product and Catalog Services]().

## Overview

The Product Management system in nopCommerce provides a comprehensive interface for administrators to create and manage the entire product catalog. The system allows for detailed product configuration, attribute management, inventory tracking, and relationships with other entities such as categories and manufacturers.

```mermaid
flowchart TD
    AdminUser["Admin User"] --> ProductAdminUI["Product Management UI"]
    ProductAdminUI --> |"Create/Edit/Delete"| ProductController["ProductController"]
    ProductController --> ProductModelFactory["IProductModelFactory"]
    ProductModelFactory --> ProductService["IProductService"]
    ProductController --> |"Save Product"| ProductService
    ProductController --> |"Import/Export"| ImportExportManager["IImportManager / IExportManager"]
    ImportExportManager --> ProductService
    ProductController --> |"Copy Product"| CopyProductService["ICopyProductService"]
    ProductService --> ProductEntities["Product Entities"]
    ProductController --> |"Manage Categories"| CategoryService["ICategoryService"]
    ProductController --> |"Manage Attributes"| ProductAttributeService["IProductAttributeService"]
    ProductController --> |"Manage Specifications"| SpecificationAttributeService["ISpecificationAttributeService"]
```

Sources: 
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/ProductController.cs:51-104]()
- [src/Libraries/Nop.Services/Catalog/CopyProductService.cs:15-73]()
- [src/Libraries/Nop.Services/ExportImport/ExportManager.cs:49-142]()
- [src/Libraries/Nop.Services/ExportImport/ImportManager.cs:46-142]()

## Product Information Architecture

The `Product` entity is the core of the catalog system. It implements several infrastructure interfaces to support multi-store environments, access control lists (ACL), and SEO (Slugs).

```mermaid
classDiagram
    class Product {
        +int ProductTypeId
        +int ParentGroupedProductId
        +bool VisibleIndividually
        +string Name
        +string Sku
        +bool ShowOnHomepage
        +bool IsDownload
        +bool ManageInventoryMethodId
        +int StockQuantity
        +decimal Price
        +decimal OldPrice
    }
    Product --|> BaseEntity
    Product --|> ILocalizedEntity
    Product --|> ISlugSupported
    Product --|> IAclSupported
    Product --|> IStoreMappingSupported
    Product --|> ISoftDeletedEntity
```

The system supports different `ProductType` values, primarily `SimpleProduct` and `GroupedProduct`. Grouped products act as containers for associated products, which are linked via the `ParentGroupedProductId` property.

Sources:
- [src/Libraries/Nop.Core/Domain/Catalog/Product.cs:13-211]()
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.Info.cshtml:40-41]()

## Product Creation and Editing

The admin interface for products is driven by the `ProductController` and uses a tabbed layout. The UI logic frequently toggles visibility of fields based on the selected `ProductTypeId`. For example, price and shipping panels are hidden for grouped products as they are determined by their associated simple products.

### Technical Implementation of UI Toggles
The `_CreateOrUpdate.Info.cshtml` view contains JavaScript logic to handle dynamic UI changes:
- `toggleProductType()`: Adjusts the visibility of cards like `product-price`, `product-shipping`, and `product-inventory` based on whether the product is Simple or Grouped. [src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.Info.cshtml:39-77]()
- `loadRequiredProductFriendlyNames()`: An AJAX call to `LoadProductFriendlyNames` that retrieves human-readable names for products listed in the `RequiredProductIds` field. [src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.Info.cshtml:124-154]()

Sources:
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/ProductController.cs:139-156]()
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdate.Info.cshtml:1-164]()

## Product Attributes and Specifications

### Product Attributes
Attributes are used for customer selections (e.g., Size, Color). The `CopyProductService` handles the complex duplication of attribute mappings, including condition attributes (where one attribute visibility depends on another).
- `CopyAttributesMappingAsync`: Iterates through existing mappings and creates new `ProductAttributeMapping` and `ProductAttributeValue` records. [src/Libraries/Nop.Services/Catalog/CopyProductService.cs:146-159]()

### Specification Attributes
Specifications are used for technical details and filtering.
- `CopySpecificationsAsync`: Duplicates `ProductSpecificationAttribute` records to the new product instance. [src/Libraries/Nop.Services/Catalog/CopyProductService.cs:383-409]()

Sources:
- [src/Libraries/Nop.Services/Catalog/CopyProductService.cs:146-409]()
- [src/Libraries/Nop.Services/Catalog/ProductTagService.cs:15-53]()

## Import and Export Functionality

The `ExportManager` and `ImportManager` handle bulk data operations using the `ClosedXML` library for Excel (XLSX) processing.

### Property Management System
A generic `PropertyManager<T>` system is used to map object properties to Excel columns.
- `PropertyByName<T>`: A wrapper that defines how to retrieve a value from an entity (via a `Func`) and how to handle it during export/import (e.g., as a dropdown). [src/Libraries/Nop.Services/ExportImport/Help/PropertyByName.cs:10-44]()
- `ExportToXlsxAsync`: Generates a workbook with a main data sheet and optional localized sheets if multiple languages are active. [src/Libraries/Nop.Services/ExportImport/Help/PropertyManager.cs:107-156]()

### Export Data Flow
```mermaid
sequenceDiagram
    participant PC as ProductController
    participant EM as ExportManager
    participant PM as PropertyManager
    participant CX as ClosedXML
    
    PC->>EM: ExportProductsToXlsxAsync(products)
    EM->>PM: new PropertyManager(properties, catalogSettings)
    EM->>PM: ExportToXlsxAsync(items)
    PM->>PM: WriteDefaultCaption(worksheet)
    loop For Each Product
        PM->>PM: WriteDefaultToXlsxAsync(worksheet, row)
        PM->>CX: Set Cell Value
    end
    PM-->>EM: byte[] stream
    EM-->>PC: File Content
```

Sources:
- [src/Libraries/Nop.Services/ExportImport/ExportManager.cs:49-142]()
- [src/Libraries/Nop.Services/ExportImport/ImportManager.cs:46-142]()
- [src/Libraries/Nop.Services/ExportImport/Help/PropertyManager.cs:13-70]()
- [src/Libraries/Nop.Services/ExportImport/Help/PropertyByName.cs:10-60]()

## Product Copy Service

The `CopyProductService` is responsible for creating a deep copy of a product. This includes:
- **Tier Prices**: `CopyTierPricesAsync` duplicates volume-based pricing. [src/Libraries/Nop.Services/Catalog/CopyProductService.cs:122-137]()
- **Multimedia**: `CopyMultimediaAsync` handles the duplication of `ProductPicture` and `ProductVideo` mappings. [src/Libraries/Nop.Services/Catalog/CopyProductService.cs:526-552]()
- **Associated Products**: For grouped products, it can recursively copy associated simple products. [src/Libraries/Nop.Services/Catalog/CopyProductService.cs:100-114]()

Sources:
- [src/Libraries/Nop.Services/Catalog/CopyProductService.cs:15-137]()
- [src/Libraries/Nop.Services/Catalog/CopyProductService.cs:526-552]()

## Order Management Integration

Product management intersects with order management in the `OrderController`. Admins can view which products are in an order and manage their attributes at the order-item level.
- `HasAccessToProductAsync`: Checks if a vendor has permission to view a specific product within an order. [src/Presentation/Nop.Web/Areas/Admin/Controllers/OrderController.cs:161-174]()

Sources:
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/OrderController.cs:33-134]()
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/OrderController.cs:161-174]()

---

# Page: Order and Customer Management

# Order and Customer Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Libraries/Nop.Core/Domain/Discounts/Discount.cs](src/Libraries/Nop.Core/Domain/Discounts/Discount.cs)
- [src/Libraries/Nop.Core/Rss/RssFeed.cs](src/Libraries/Nop.Core/Rss/RssFeed.cs)
- [src/Libraries/Nop.Core/Rss/RssItem.cs](src/Libraries/Nop.Core/Rss/RssItem.cs)
- [src/Libraries/Nop.Services/Customers/CustomerReportService.cs](src/Libraries/Nop.Services/Customers/CustomerReportService.cs)
- [src/Libraries/Nop.Services/Customers/ICustomerReportService.cs](src/Libraries/Nop.Services/Customers/ICustomerReportService.cs)
- [src/Libraries/Nop.Services/Orders/IReturnRequestService.cs](src/Libraries/Nop.Services/Orders/IReturnRequestService.cs)
- [src/Libraries/Nop.Services/Orders/ReturnRequestService.cs](src/Libraries/Nop.Services/Orders/ReturnRequestService.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/AddressAttributeController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/AddressAttributeController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/AffiliateController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/AffiliateController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/CurrencyController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/CurrencyController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/CustomerAttributeController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/CustomerAttributeController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/CustomerController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/CustomerController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/DiscountController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/DiscountController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/HomeController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/HomeController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/LogController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/LogController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/MessageTemplateController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/MessageTemplateController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/OrderController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/OrderController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/PaymentController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/PaymentController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/ProductController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/ProductController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/QueuedEmailController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/QueuedEmailController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/ReportController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/ReportController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/ReturnRequestController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/ReturnRequestController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/SecurityController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/SecurityController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/ShippingController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/ShippingController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/ShoppingCartController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/ShoppingCartController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/VendorAttributeController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/VendorAttributeController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/VendorController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/VendorController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/AffiliateModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/AffiliateModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/HomeModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/HomeModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/IAffiliateModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/IAffiliateModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/IHomeModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/IHomeModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/IShoppingCartModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/IShoppingCartModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/QueuedEmailModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/QueuedEmailModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/ReportModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/ReportModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/ReturnRequestModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/ReturnRequestModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/ShoppingCartModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/ShoppingCartModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/TaxModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/TaxModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Affiliates/AffiliateListModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Affiliates/AffiliateListModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Affiliates/AffiliateSearchModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Affiliates/AffiliateSearchModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Affiliates/AffiliatedCustomerListModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Affiliates/AffiliatedCustomerListModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Affiliates/AffiliatedCustomerModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Affiliates/AffiliatedCustomerModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Affiliates/AffiliatedCustomerSearchModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Affiliates/AffiliatedCustomerSearchModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Affiliates/AffiliatedOrderListModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Affiliates/AffiliatedOrderListModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Affiliates/AffiliatedOrderModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Affiliates/AffiliatedOrderModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Affiliates/AffiliatedOrderSearchModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Affiliates/AffiliatedOrderSearchModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Discounts/DiscountModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Discounts/DiscountModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Discounts/DiscountSearchModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Discounts/DiscountSearchModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Home/DashboardModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Home/DashboardModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Reports/SalesSummarySearchModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Reports/SalesSummarySearchModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/ShoppingCart/ShoppingCartItemListModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/ShoppingCart/ShoppingCartItemListModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/ShoppingCart/ShoppingCartItemModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/ShoppingCart/ShoppingCartItemModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/ShoppingCart/ShoppingCartListModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/ShoppingCart/ShoppingCartListModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/ShoppingCart/ShoppingCartModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/ShoppingCart/ShoppingCartModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/ShoppingCart/ShoppingCartSearchModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/ShoppingCart/ShoppingCartSearchModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Blog/BlogComments.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Blog/BlogComments.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Common/SeNames.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Common/SeNames.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Common/Warnings.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Common/Warnings.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Country/List.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Country/List.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Customer/List.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Customer/List.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Discount/CategoryAddPopup.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Discount/CategoryAddPopup.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Discount/List.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Discount/List.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Discount/ManufacturerAddPopup.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Discount/ManufacturerAddPopup.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Discount/ProductAddPopup.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Discount/ProductAddPopup.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Discount/_CreateOrUpdate.AppliedToCategories.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Discount/_CreateOrUpdate.AppliedToCategories.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Discount/_CreateOrUpdate.AppliedToManufacturers.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Discount/_CreateOrUpdate.AppliedToManufacturers.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Discount/_CreateOrUpdate.AppliedToProducts.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Discount/_CreateOrUpdate.AppliedToProducts.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Discount/_CreateOrUpdate.History.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Discount/_CreateOrUpdate.History.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Discount/_CreateOrUpdate.Info.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Discount/_CreateOrUpdate.Info.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Discount/_CreateOrUpdate.Requirements.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Discount/_CreateOrUpdate.Requirements.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Discount/_CreateOrUpdate.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Discount/_CreateOrUpdate.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Home/Index.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Home/Index.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Home/_BestsellersBriefReportByAmount.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Home/_BestsellersBriefReportByAmount.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Home/_BestsellersBriefReportByQuantity.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Home/_BestsellersBriefReportByQuantity.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Home/_CustomerStatistics.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Home/_CustomerStatistics.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Home/_LatestOrders.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Home/_LatestOrders.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Home/_OrderAverageReport.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Home/_OrderAverageReport.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Home/_OrderIncompleteReport.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Home/_OrderIncompleteReport.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Home/_OrderStatistics.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Home/_OrderStatistics.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Home/_PopularSearchTermsReport.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Home/_PopularSearchTermsReport.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Log/List.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Log/List.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Log/View.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Log/View.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Order/List.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Order/List.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Order/ShipmentList.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Order/ShipmentList.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/List.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/List.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/ProductReview/List.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/ProductReview/List.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/QueuedEmail/List.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/QueuedEmail/List.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Report/BestCustomersByNumberOfOrders.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Report/BestCustomersByNumberOfOrders.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Report/BestCustomersByOrderTotal.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Report/BestCustomersByOrderTotal.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Report/Bestsellers.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Report/Bestsellers.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Report/CountrySales.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Report/CountrySales.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Report/LowStock.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Report/LowStock.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Report/NeverSold.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Report/NeverSold.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Report/RegisteredCustomers.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Report/RegisteredCustomers.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Report/SalesSummary.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Report/SalesSummary.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/ReturnRequest/Edit.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/ReturnRequest/Edit.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/ReturnRequest/List.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/ReturnRequest/List.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/ReturnRequest/_CreateOrUpdate.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/ReturnRequest/_CreateOrUpdate.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/ReturnRequest/_ReturnRequestActions.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/ReturnRequest/_ReturnRequestActions.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/ReturnRequest/_ReturnRequestReasons.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/ReturnRequest/_ReturnRequestReasons.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/Confirm.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/Confirm.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/ShoppingCart/CurrentCarts.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/ShoppingCart/CurrentCarts.cshtml)

</details>



## Purpose and Scope

This document describes the administrative tools for managing orders, customers, and related commercial entities (shipments, return requests, reward points, affiliates, and discounts) within the nopCommerce admin panel. It details the controllers, model factories, and services that enable administrators to manage the lifecycle of a sale and the relationship with the consumer.

## Admin Panel Architecture

The order and customer management subsystems follow the standard nopCommerce admin pattern: a `Controller` handles requests and permissions, a `ModelFactory` prepares data for the view (often as a `DataTablesModel`), and specialized `Services` handle business logic and data persistence.

### Management Infrastructure Overview

```mermaid
flowchart TB
    subgraph "Admin Controllers"
        OrderController["OrderController"]
        CustomerController["CustomerController"]
        AffiliateController["AffiliateController"]
        ReturnRequestController["ReturnRequestController"]
    end
    
    subgraph "Model Factories"
        OrderModelFactory["OrderModelFactory"]
        CustomerModelFactory["CustomerModelFactory"]
        AffiliateModelFactory["AffiliateModelFactory"]
        ReturnRequestModelFactory["ReturnRequestModelFactory"]
    end
    
    subgraph "Core Services"
        IOrderService["IOrderService"]
        ICustomerService["ICustomerService"]
        IShipmentService["IShipmentService"]
        IRewardPointService["IRewardPointService"]
    end
    
    OrderController --> OrderModelFactory
    CustomerController --> CustomerModelFactory
    AffiliateController --> AffiliateModelFactory
    
    OrderModelFactory --> IOrderService
    OrderModelFactory --> IShipmentService
    CustomerModelFactory --> ICustomerService
    CustomerModelFactory --> IRewardPointService
```

Sources:
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/OrderController.cs:33-66]()
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/CustomerController.cs:34-70]()
- [src/Presentation/Nop.Web/Areas/Admin/Factories/AffiliateModelFactory.cs:20-36]()

## Order and Shipment Management

### OrderController Actions
The `OrderController` is the central hub for order lifecycle management, including payment capture, shipping status updates, and document generation.

| Action | Purpose | Source |
| :--- | :--- | :--- |
| `List` | Main entry point for order search and grid view. | [OrderController.cs:199]() |
| `OrderList` | AJAX endpoint providing paginated data for the order grid. | [OrderController.cs:228]() |
| `Edit` | Detailed view of a single order, items, and history. | [OrderController.cs:354]() |
| `PdfInvoice` | Generates PDF invoices for selected orders using `IPdfService`. | [OrderController.cs:646]() |
| `ShipmentList` | Dedicated view for managing shipments across multiple orders. | [OrderController.cs:1133]() |

### Shipment Logic
Shipments are managed via `IShipmentService`. The admin panel allows creating multiple shipments per order, tracking numbers, and printing packaging slips.

Sources:
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/OrderController.cs:1133-1160]()
- [src/Presentation/Nop.Web/Areas/Admin/Views/Order/ShipmentList.cshtml:1-20]()

## Customer and Affiliate Management

### Customer Lifecycle
The `CustomerController` manages identity, roles, and historical data. It integrates with `IGdprService` for compliance and `IRewardPointService` for loyalty management.

**Key Components:**
- **Customer Roles:** Managed via `ValidateCustomerRolesAsync` to ensure standard roles (like "Registered") aren't improperly removed. [src/Presentation/Nop.Web/Areas/Admin/Controllers/CustomerController.cs:144-165]()
- **Reward Points:** The `RewardPointsHistoryAdd` action allows manual adjustments to a customer's balance. [src/Presentation/Nop.Web/Areas/Admin/Controllers/CustomerController.cs:1225-1248]()
- **Shopping Carts:** The `ShoppingCartController` and its `CurrentCarts` view allow admins to see what customers currently have in their baskets. [src/Presentation/Nop.Web/Areas/Admin/Views/ShoppingCart/CurrentCarts.cshtml:1-20]()

### Affiliate System
Affiliates are customers with a unique tracking ID. The `AffiliateModelFactory` prepares models that link affiliates to the orders and customers they have referred.

```mermaid
flowchart LR
    subgraph "Affiliate Tracking"
        AffiliateEntity["Affiliate (Domain Entity)"]
        AffiliateModel["AffiliateModel"]
        AffiliateService["IAffiliateService"]
    end

    subgraph "Referral Data"
        AffiliatedOrders["AffiliatedOrderSearchModel"]
        AffiliatedCustomers["AffiliatedCustomerSearchModel"]
    end

    AffiliateService --"GetAllAffiliatesAsync"--> AffiliateEntity
    AffiliateEntity --"ToModel"--> AffiliateModel
    AffiliateModel --"Prepare"--> AffiliatedOrders
    AffiliateModel --"Prepare"--> AffiliatedCustomers
```

Sources:
- [src/Presentation/Nop.Web/Areas/Admin/Factories/AffiliateModelFactory.cs:78-115]()
- [src/Presentation/Nop.Web/Areas/Admin/Factories/AffiliateModelFactory.cs:147-178]()

## Returns and Discounts

### Return Request Management
Return requests (`ReturnRequest`) are handled by `ReturnRequestController`. The `ReturnRequestModelFactory` transforms these requests into a manageable grid format, allowing status updates (Received, Return Authorized, etc.).

Sources:
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/ReturnRequestController.cs:1-30]()
- [src/Presentation/Nop.Web/Areas/Admin/Factories/ReturnRequestModelFactory.cs:1-40]()

### Discount Administration
The `DiscountController` manages `Discount` entities. This includes complex rule configuration (Discount Requirements) and usage history.

**Discount Logic Flow:**
1. **Info Tab:** Basic data (Name, Type, Use Percentage). [src/Presentation/Nop.Web/Areas/Admin/Views/Discount/_CreateOrUpdate.Info.cshtml:1-50]()
2. **Requirements:** Dynamic rules (e.g., "Customer has role").
3. **Usage History:** Tracks which orders consumed a specific discount.

Sources:
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/DiscountController.cs:1-50]()
- [src/Libraries/Nop.Core/Domain/Discounts/Discount.cs:1-25]()

## Reporting and Logging

### Sales and Customer Reports
The `ReportModelFactory` aggregates data from `IOrderReportService` and `ICustomerReportService` to generate business intelligence views.

| Report Type | Method | Source |
| :--- | :--- | :--- |
| **Sales Summary** | `GetSalesSummaryReportAsync` | [ReportModelFactory.cs:74]() |
| **Bestsellers** | `GetBestsellersReportAsync` | [ReportModelFactory.cs:106]() |
| **Best Customers** | `PrepareBestCustomersReportSearchModelAsync` | [ReportModelFactory.cs:310]() |

### System Logs and Emails
Admins monitor system health and communication via:
- **LogController:** Displays `Log` entries for debugging and audit trails. [src/Presentation/Nop.Web/Areas/Admin/Controllers/LogController.cs:1-40]()
- **QueuedEmailController:** Manages the mail queue (`QueuedEmail`), allowing re-sending or deletion of failed communications. [src/Presentation/Nop.Web/Areas/Admin/Controllers/QueuedEmailController.cs:1-40]()

Sources:
- [src/Presentation/Nop.Web/Areas/Admin/Factories/ReportModelFactory.cs:74-134]()
- [src/Presentation/Nop.Web/Areas/Admin/Views/Log/List.cshtml:1-20]()
- [src/Presentation/Nop.Web/Areas/Admin/Views/QueuedEmail/List.cshtml:1-25]()

## Data Grid and Export/Import

The admin panel utilizes a standardized `DataTables` grid for all management pages.

### Export and Import Logic
Exporting is handled by the `IExportManager`, which generates XML or XLSX files. Importing is handled by `IImportManager`.

```mermaid
sequenceDiagram
    participant Admin as Admin Panel (UI)
    participant Ctrl as OrderController
    participant Export as IExportManager
    participant Service as IOrderService

    Admin->>Ctrl: POST /ExportExcel (Selected IDs)
    Ctrl->>Service: GetOrdersByIdsAsync(ids)
    Service-->>Ctrl: List<Order>
    Ctrl->>Export: ExportOrdersToXlsxAsync(orders)
    Export-->>Ctrl: byte[] (Excel File)
    Ctrl-->>Admin: File Result (Download)
```

Sources:
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/OrderController.cs:255-322]()
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/CustomerController.cs:531-575]()
- [src/Presentation/Nop.Web/Areas/Admin/Views/Order/List.cshtml:25-60]()

---

# Page: Newsletter Management

# Newsletter Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Libraries/Nop.Core/Domain/Messages/AdditionalTokensAddedEvent.cs](src/Libraries/Nop.Core/Domain/Messages/AdditionalTokensAddedEvent.cs)
- [src/Libraries/Nop.Core/Domain/Messages/Campaign.cs](src/Libraries/Nop.Core/Domain/Messages/Campaign.cs)
- [src/Libraries/Nop.Core/Domain/Messages/CampaignAdditionalTokensAddedEvent.cs](src/Libraries/Nop.Core/Domain/Messages/CampaignAdditionalTokensAddedEvent.cs)
- [src/Libraries/Nop.Core/Domain/Messages/MessageTemplateSystemNames.cs](src/Libraries/Nop.Core/Domain/Messages/MessageTemplateSystemNames.cs)
- [src/Libraries/Nop.Data/Configuration/DataConfig.cs](src/Libraries/Nop.Data/Configuration/DataConfig.cs)
- [src/Libraries/Nop.Data/DataProviders/BaseDataProvider.cs](src/Libraries/Nop.Data/DataProviders/BaseDataProvider.cs)
- [src/Libraries/Nop.Data/DataProviders/MsSqlDataProvider.cs](src/Libraries/Nop.Data/DataProviders/MsSqlDataProvider.cs)
- [src/Libraries/Nop.Data/DataProviders/MySqlDataProvider.cs](src/Libraries/Nop.Data/DataProviders/MySqlDataProvider.cs)
- [src/Libraries/Nop.Data/DataProviders/PostgreSqlDataProvider.cs](src/Libraries/Nop.Data/DataProviders/PostgreSqlDataProvider.cs)
- [src/Libraries/Nop.Data/DataSettingsManager.cs](src/Libraries/Nop.Data/DataSettingsManager.cs)
- [src/Libraries/Nop.Data/INopDataProvider.cs](src/Libraries/Nop.Data/INopDataProvider.cs)
- [src/Libraries/Nop.Services/Common/IPdfService.cs](src/Libraries/Nop.Services/Common/IPdfService.cs)
- [src/Libraries/Nop.Services/Common/PdfService.cs](src/Libraries/Nop.Services/Common/PdfService.cs)
- [src/Libraries/Nop.Services/Messages/CampaignService.cs](src/Libraries/Nop.Services/Messages/CampaignService.cs)
- [src/Libraries/Nop.Services/Messages/ICampaignService.cs](src/Libraries/Nop.Services/Messages/ICampaignService.cs)
- [src/Libraries/Nop.Services/Messages/IMessageTemplateService.cs](src/Libraries/Nop.Services/Messages/IMessageTemplateService.cs)
- [src/Libraries/Nop.Services/Messages/IMessageTokenProvider.cs](src/Libraries/Nop.Services/Messages/IMessageTokenProvider.cs)
- [src/Libraries/Nop.Services/Messages/IWorkflowMessageService.cs](src/Libraries/Nop.Services/Messages/IWorkflowMessageService.cs)
- [src/Libraries/Nop.Services/Messages/MessageTemplateService.cs](src/Libraries/Nop.Services/Messages/MessageTemplateService.cs)
- [src/Libraries/Nop.Services/Messages/MessageTokenProvider.cs](src/Libraries/Nop.Services/Messages/MessageTokenProvider.cs)
- [src/Libraries/Nop.Services/Messages/NopMessageDefaults.cs](src/Libraries/Nop.Services/Messages/NopMessageDefaults.cs)
- [src/Libraries/Nop.Services/Messages/WorkflowMessageService.cs](src/Libraries/Nop.Services/Messages/WorkflowMessageService.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo500/AppSettingsMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo500/AppSettingsMigration.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/CampaignController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/CampaignController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/CommonController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/CommonController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/EmailAccountController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/EmailAccountController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/GiftCardController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/GiftCardController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/RecurringPaymentController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/RecurringPaymentController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/CampaignModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/CampaignModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/ICampaignModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/ICampaignModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/MessageTemplateModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/MessageTemplateModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Common/MaintenanceModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Common/MaintenanceModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Messages/CampaignListModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Messages/CampaignListModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Messages/CampaignModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Messages/CampaignModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Messages/CampaignSearchModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Messages/CampaignSearchModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Messages/CopyCampaignModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Messages/CopyCampaignModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Messages/MessageTemplateSearchModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Messages/MessageTemplateSearchModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Settings/DataConfigModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Settings/DataConfigModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Campaign/Create.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Campaign/Create.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Campaign/Edit.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Campaign/Edit.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Campaign/List.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Campaign/List.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Campaign/_CreateOrUpdate.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Campaign/_CreateOrUpdate.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Category/Create.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Category/Create.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Common/Maintenance.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Common/Maintenance.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Common/_Maintenance.DBBackups.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Common/_Maintenance.DBBackups.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Common/_Maintenance.ReindexDatabaseTables.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Common/_Maintenance.ReindexDatabaseTables.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Common/_Maintenance.ShrinkDatabase.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Common/_Maintenance.ShrinkDatabase.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/MessageTemplate/List.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/MessageTemplate/List.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Setting/_AppSettings.Data.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Setting/_AppSettings.Data.cshtml)
- [src/Presentation/Nop.Web/Controllers/OrderController.cs](src/Presentation/Nop.Web/Controllers/OrderController.cs)
- [src/Presentation/Nop.Web/Controllers/PrivateMessagesController.cs](src/Presentation/Nop.Web/Controllers/PrivateMessagesController.cs)
- [src/Presentation/Nop.Web/Controllers/ProfileController.cs](src/Presentation/Nop.Web/Controllers/ProfileController.cs)
- [src/Presentation/Nop.Web/Controllers/ReturnRequestController.cs](src/Presentation/Nop.Web/Controllers/ReturnRequestController.cs)
- [src/Presentation/Nop.Web/Controllers/VendorController.cs](src/Presentation/Nop.Web/Controllers/VendorController.cs)
- [src/Tests/Nop.Tests/SqLiteNopDataProvider.cs](src/Tests/Nop.Tests/SqLiteNopDataProvider.cs)

</details>



## Purpose and Scope

The Newsletter Management system in nopCommerce provides comprehensive email marketing capabilities through subscription management, automated workflow notifications, and campaign tools. This system handles the lifecycle of newsletter subscriptions, manages sophisticated email templates with dynamic tokens, and provides an administrative interface for manual marketing campaigns and queued email monitoring.

## Core Architecture and Messaging Services

The newsletter and messaging infrastructure is built on several specialized services that handle template management, token replacement, and email queuing.

```mermaid
graph TD
    subgraph "Messaging & Newsletter Core"
        WMS["WorkflowMessageService"]
        MTP["MessageTokenProvider"]
        MTS["MessageTemplateService"]
        CS["CampaignService"]
        QES["QueuedEmailService"]
    end
    
    subgraph "Data Layer"
        MTR["Repository<MessageTemplate>"]
        CR["Repository<Campaign>"]
        QER["Repository<QueuedEmail>"]
    end
    
    subgraph "Operations"
        SEND["SendNotificationAsync"]
        TOKEN["AddTokensAsync"]
        QUEUE["InsertQueuedEmailAsync"]
    end
    
    WMS --> MTS
    WMS --> MTP
    WMS --> QES
    CS --> QES
    MTS --> MTR
    CS --> CR
    QES --> QER
    
    WMS --> SEND
    MTP --> TOKEN
    QES --> QUEUE
```

**Messaging Service Architecture**

The `WorkflowMessageService` acts as the orchestrator, using `MessageTemplateService` to fetch templates and `MessageTokenProvider` to populate them with contextual data before passing them to `QueuedEmailService` for delivery.

Sources: [src/Libraries/Nop.Services/Messages/WorkflowMessageService.cs:25-47](), [src/Libraries/Nop.Services/Messages/MessageTemplateService.cs:12-22](), [src/Libraries/Nop.Services/Messages/MessageTokenProvider.cs:46-87]()

## Message Template Management

Message templates define the structure and content of automated emails. They support multi-store overrides and localized content.

### Template Operations
The `MessageTemplateService` manages the persistence and retrieval of `MessageTemplate` entities. It supports filtering by store, activity status, and keywords.

- **Retrieval**: `GetMessageTemplatesByNameAsync` uses the static cache to efficiently load templates by their system name [src/Libraries/Nop.Services/Messages/MessageTemplateService.cs:99-118]().
- **Multi-store**: Templates are filtered through `IStoreMappingService` to ensure store-specific notifications are respected [src/Libraries/Nop.Services/Messages/MessageTemplateService.cs:112-113]().

### Dynamic Token System
The `MessageTokenProvider` is responsible for generating "tokens" (key-value pairs) that are replaced in templates during the sending process.

| Token Group | Method | Example Tokens |
|-------------|--------|----------------|
| Store | `AddStoreTokensAsync` | `%Store.Name%`, `%Store.URL%` |
| Customer | `AddCustomerTokensAsync` | `%Customer.Email%`, `%Customer.FullName%` |
| Order | `AddOrderTokensAsync` | `%Order.OrderNumber%`, `%Order.OrderTotal%` |
| Newsletter | `AddNewsLetterSubscriptionTokensAsync` | `%NewsLetterSubscription.Email%` |

Sources: [src/Libraries/Nop.Services/Messages/MessageTokenProvider.cs:46-166](), [src/Libraries/Nop.Services/Messages/WorkflowMessageService.cs:118-120]()

## Workflow Message Execution

The `WorkflowMessageService` handles standard system events (e.g., new registration, order placed) by converting them into queued emails.

```mermaid
sequenceDiagram
    participant Trigger as "System Event"
    participant WMS as "WorkflowMessageService"
    participant MTS as "MessageTemplateService"
    participant MTP as "MessageTokenProvider"
    participant QES as "QueuedEmailService"
    
    Trigger->>WMS: SendCustomerWelcomeMessageAsync(customer, langId)
    WMS->>MTS: GetActiveMessageTemplatesAsync(SystemNames.Welcome)
    MTS-->>WMS: List<MessageTemplate>
    WMS->>MTP: AddCustomerTokensAsync(tokens, customer)
    WMS->>MTP: AddStoreTokensAsync(tokens, store, emailAccount)
    WMS->>WMS: SendNotificationAsync(template, tokens, ...)
    WMS->>QES: InsertQueuedEmailAsync(queuedEmail)
    QES-->>WMS: QueuedEmailId
```

**Workflow Notification Flow**

The flow demonstrates how a system trigger results in a localized, tokenized email being placed in the delivery queue.

Sources: [src/Libraries/Nop.Services/Messages/WorkflowMessageService.cs:49-137](), [src/Libraries/Nop.Services/Messages/IWorkflowMessageService.cs:14-95]()

## Marketing Campaigns

Campaigns allow administrators to send manual mass emails to specific segments (e.g., newsletter subscribers or specific customer roles).

### Campaign Lifecycle
1. **Creation**: Admin creates a `Campaign` record via `CampaignController` [src/Presentation/Nop.Web/Areas/Admin/Controllers/CampaignController.cs:25-30]().
2. **Targeting**: The `CampaignService` retrieves target subscribers based on store and role filters.
3. **Execution**: The `SendCampaignAsync` method iterates through subscribers, replaces tokens, and creates `QueuedEmail` records [src/Libraries/Nop.Services/Messages/CampaignService.cs:15-40]().

### Email Queue Management
All outgoing mail is routed through the `QueuedEmail` table. This allows the system to:
- Retry failed deliveries.
- Throttle outgoing mail to prevent SPAM flagging.
- Priority-based sending (e.g., password recoveries higher than newsletters).

Sources: [src/Libraries/Nop.Web/Areas/Admin/Controllers/CommonController.cs:85-92](), [src/Libraries/Nop.Services/Messages/WorkflowMessageService.cs:42-45]()

## Admin Panel Integration

The Admin Panel provides interfaces for managing the entire messaging lifecycle:

- **Message Templates**: Located at `/Admin/MessageTemplate/List`. Allows editing HTML bodies and subject lines [src/Presentation/Nop.Web/Areas/Admin/Views/MessageTemplate/List.cshtml]().
- **Campaigns**: Located at `/Admin/Campaign/List`. Provides tools to create, preview, and send mass mailings [src/Presentation/Nop.Web/Areas/Admin/Views/Campaign/List.cshtml]().
- **Maintenance**: The `CommonController` provides tools to delete old exported files or clean up system logs related to messaging [src/Presentation/Nop.Web/Areas/Admin/Controllers/CommonController.cs:117-123]().

## Technical Data Flow: From Template to SMTP

```mermaid
graph LR
    subgraph "Input Space"
        MT["MessageTemplate Entity"]
        TKS["List<Token>"]
    end
    
    subgraph "Processing Space"
        TKZ["ITokenizer.Replace"]
        PDF["PdfService (Optional)"]
    end
    
    subgraph "Persistence Space"
        QE["QueuedEmail Entity"]
        DB[("Database")]
    end
    
    MT --> TKZ
    TKS --> TKZ
    TKZ --> QE
    PDF -.->|Attachment| QE
    QE --> DB
```

**Token Replacement and Queuing Data Flow**

This diagram illustrates how code entities like `MessageTemplate` and `Token` are processed by the `ITokenizer` to produce a persistent `QueuedEmail` entity.

Sources: [src/Libraries/Nop.Services/Messages/WorkflowMessageService.cs:45-46](), [src/Libraries/Nop.Services/Common/PdfService.cs:36-72](), [src/Libraries/Nop.Services/Messages/MessageTokenProvider.cs:87-88]()

---

# Page: Extension and Plugin System

# Extension and Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Libraries/Nop.Data/DataProviderManager.cs](src/Libraries/Nop.Data/DataProviderManager.cs)
- [src/Libraries/Nop.Data/DataProviderType.cs](src/Libraries/Nop.Data/DataProviderType.cs)
- [src/Libraries/Nop.Data/Extensions/MigrationRunnerBuilderExtensions.cs](src/Libraries/Nop.Data/Extensions/MigrationRunnerBuilderExtensions.cs)
- [src/Libraries/Nop.Data/Migrations/IMigrationManager.cs](src/Libraries/Nop.Data/Migrations/IMigrationManager.cs)
- [src/Libraries/Nop.Data/Migrations/MigrationManager.cs](src/Libraries/Nop.Data/Migrations/MigrationManager.cs)
- [src/Libraries/Nop.Data/Migrations/MigrationVersionInfo.cs](src/Libraries/Nop.Data/Migrations/MigrationVersionInfo.cs)
- [src/Libraries/Nop.Data/NopDbStartup.cs](src/Libraries/Nop.Data/NopDbStartup.cs)
- [src/Libraries/Nop.Services/Installation/NopInstallationDefaults.cs](src/Libraries/Nop.Services/Installation/NopInstallationDefaults.cs)
- [src/Libraries/Nop.Services/Plugins/BasePlugin.cs](src/Libraries/Nop.Services/Plugins/BasePlugin.cs)
- [src/Libraries/Nop.Services/Plugins/IPlugin.cs](src/Libraries/Nop.Services/Plugins/IPlugin.cs)
- [src/Libraries/Nop.Services/Plugins/IPluginService.cs](src/Libraries/Nop.Services/Plugins/IPluginService.cs)
- [src/Libraries/Nop.Services/Plugins/IPluginsInfo.cs](src/Libraries/Nop.Services/Plugins/IPluginsInfo.cs)
- [src/Libraries/Nop.Services/Plugins/PluginDescriptor.cs](src/Libraries/Nop.Services/Plugins/PluginDescriptor.cs)
- [src/Libraries/Nop.Services/Plugins/PluginDescriptorBaseInfo.cs](src/Libraries/Nop.Services/Plugins/PluginDescriptorBaseInfo.cs)
- [src/Libraries/Nop.Services/Plugins/PluginIncompatibleType.cs](src/Libraries/Nop.Services/Plugins/PluginIncompatibleType.cs)
- [src/Libraries/Nop.Services/Plugins/PluginLoadedAssemblyInfo.cs](src/Libraries/Nop.Services/Plugins/PluginLoadedAssemblyInfo.cs)
- [src/Libraries/Nop.Services/Plugins/PluginService.cs](src/Libraries/Nop.Services/Plugins/PluginService.cs)
- [src/Libraries/Nop.Services/Plugins/PluginsInfo.cs](src/Libraries/Nop.Services/Plugins/PluginsInfo.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ApplicationPartManagerExtensions.cs](src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ApplicationPartManagerExtensions.cs)
- [src/Presentation/Nop.Web.Framework/Models/DataTables/RenderPicture.cs](src/Presentation/Nop.Web.Framework/Models/DataTables/RenderPicture.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/PluginController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/PluginController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/IPaymentModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/IPaymentModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/PaymentModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/PaymentModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/PluginModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/PluginModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/ShippingModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/ShippingModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Payments/PaymentMethodsModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Payments/PaymentMethodsModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Plugin/List.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Plugin/List.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Plugin/OfficialFeed.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Plugin/OfficialFeed.cshtml)

</details>



This document provides an overview of the nopCommerce plugin architecture and extensibility mechanisms. The system allows developers to extend the platform's core functionality without modifying the source code, supporting a wide range of extensions from payment gateways to UI widgets.

For deep technical details on implementation, see [Plugin Architecture](#6.1). For a guide to the plugins included with the platform, see [Bundled Plugins Reference](#6.2).

## Plugin Architecture Overview

The nopCommerce plugin system is built on a modular architecture that utilizes the ASP.NET Core `ApplicationPartManager` to dynamically load assemblies at runtime. Plugins are self-contained modules located in the `/Plugins` directory, each defined by a `plugin.json` descriptor file.

```mermaid
graph TB
    subgraph "Plugin Loading & Discovery"
        APM["ApplicationPartManager<br/>(Assembly Loading)"]
        PluginService["PluginService<br/>(Lifecycle & Filtering)"]
        PluginsInfo["PluginsInfo<br/>(Installed State)"]
        TypeFinder["AppTypeFinder<br/>(Interface Discovery)"]
    end
    
    subgraph "Core Interfaces"
        IPlugin["IPlugin<br/>(Base Interface)"]
        BasePlugin["BasePlugin<br/>(Default Implementation)"]
    end
    
    subgraph "Specialized Extensions"
        IPaymentMethod["IPaymentMethod"]
        IShipping["IShippingRateComputationMethod"]
        ITaxProvider["ITaxProvider"] 
        IWidgetPlugin["IWidgetPlugin"]
        IMiscPlugin["IMiscPlugin"]
    end
    
    APM --> PluginsInfo
    PluginsInfo --> PluginService
    PluginService --> TypeFinder
    TypeFinder --> IPlugin
    IPlugin --> BasePlugin
    BasePlugin -.-> IPaymentMethod
    BasePlugin -.-> IShipping
    BasePlugin -.-> ITaxProvider
    BasePlugin -.-> IWidgetPlugin
    BasePlugin -.-> IMiscPlugin
```

**Sources:** [src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ApplicationPartManagerExtensions.cs:15-144](), [src/Libraries/Nop.Services/Plugins/IPluginService.cs:15-200](), [src/Libraries/Nop.Services/Plugins/BasePlugin.cs:1-120]()

## Plugin Lifecycle and Management

Plugins follow a strict lifecycle managed by the `PluginService` and the administrative `PluginController`. This lifecycle includes discovery, installation (which may involve database migrations), activation, and uninstallation.

| Stage | Code Entity | Description |
|:---|:---|:---|
| **Discovery** | `PluginDescriptor` | The system parses `plugin.json` to identify metadata and dependencies [src/Libraries/Nop.Services/Plugins/PluginDescriptor.cs:14-150](). |
| **Installation** | `IPlugin.InstallAsync` | Executes logic to set up settings, locale resources, and database schemas via `MigrationManager` [src/Libraries/Nop.Data/Migrations/MigrationManager.cs:99-118](). |
| **Activation** | `ISettingService` | Plugins are enabled/disabled by updating active system names in settings (e.g., `PaymentSettings.ActivePaymentMethodSystemNames`) [src/Presentation/Nop.Web/Areas/Admin/Factories/PluginModelFactory.cs:107-149](). |
| **Persistence** | `IPluginsInfo` | Tracks the "installed" status and pending actions in `plugins.json` [src/Libraries/Nop.Services/Plugins/PluginsInfo.cs:15-100](). |

**Sources:** [src/Libraries/Nop.Services/Plugins/PluginService.cs:21-190](), [src/Presentation/Nop.Web/Areas/Admin/Controllers/PluginController.cs:170-247](), [src/Libraries/Nop.Data/Migrations/MigrationManager.cs:12-160]()

## Database Migrations in Plugins

Plugins often require their own database tables or schema changes. nopCommerce uses a `FluentMigrator` based system where the `MigrationManager` scans plugin assemblies for classes inheriting from `MigrationBase`.

```mermaid
sequenceDiagram
    participant PS as PluginService
    participant MM as MigrationManager
    participant MR as MigrationRunner
    participant DB as Database (VersionInfo)
    
    PS->>MM: ApplyUpMigrations(pluginAssembly)
    MM->>MM: GetMigrations(assembly)
    loop For each Migration
        MM->>MR: Up(migration)
        MR->>DB: Execute SQL
        MM->>DB: Update VersionInfo table
    end
```

**Sources:** [src/Libraries/Nop.Data/Migrations/MigrationManager.cs:51-105](), [src/Libraries/Nop.Data/NopDbStartup.cs:31-52]()

## Administrative Management

The Admin Panel provides a UI for managing local plugins and discovering new ones via the Official Marketplace feed.

*   **Local Management**: Handled by `PluginController.List`, allowing administrators to upload ZIP archives, install/uninstall, and configure individual plugins [src/Presentation/Nop.Web/Areas/Admin/Controllers/PluginController.cs:125-150]().
*   **Official Feed**: Integrated via `OfficialFeedManager`, which fetches available extensions from the nopCommerce marketplace API [src/Presentation/Nop.Web/Areas/Admin/Factories/PluginModelFactory.cs:277-376]().
*   **Security**: Access is controlled via the `StandardPermission.Configuration.MANAGE_PLUGINS` permission [src/Presentation/Nop.Web/Areas/Admin/Controllers/PluginController.cs:125-125]().

**Sources:** [src/Presentation/Nop.Web/Areas/Admin/Views/Plugin/List.cshtml:16-120](), [src/Presentation/Nop.Web/Areas/Admin/Views/Plugin/OfficialFeed.cshtml:15-120]()

## Extension Points

The system provides several specialized managers to handle different types of extensibility:

*   **Payment**: `IPaymentPluginManager` handles payment method availability and restrictions [src/Presentation/Nop.Web/Areas/Admin/Factories/PaymentModelFactory.cs:69-96]().
*   **Shipping**: `IShippingPluginManager` and `IPickupPluginManager` manage delivery computation methods [src/Presentation/Nop.Web/Areas/Admin/Factories/ShippingModelFactory.cs:128-154]().
*   **UI/Widgets**: `IWidgetPluginManager` allows plugins to inject content into "Widget Zones" defined in the frontend views [src/Presentation/Nop.Web/Areas/Admin/Factories/PluginModelFactory.cs:141-143]().

For more details on how to build these components, see [Plugin Architecture](#6.1).

---

# Page: Plugin Architecture

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [global.json](global.json)
- [src/Build/ClearPluginAssemblies.dll](src/Build/ClearPluginAssemblies.dll)
- [src/Build/ClearPluginAssemblies.proj](src/Build/ClearPluginAssemblies.proj)
- [src/Build/ClearPluginAssemblies.runtimeconfig.json](src/Build/ClearPluginAssemblies.runtimeconfig.json)
- [src/Build/Note.txt](src/Build/Note.txt)
- [src/Build/src/ClearPluginAssemblies.sln](src/Build/src/ClearPluginAssemblies.sln)
- [src/Build/src/ClearPluginAssemblies/ClearPluginAssemblies.csproj](src/Build/src/ClearPluginAssemblies/ClearPluginAssemblies.csproj)
- [src/Build/src/ClearPluginAssemblies/Program.cs](src/Build/src/ClearPluginAssemblies/Program.cs)
- [src/Libraries/Nop.Core/Nop.Core.csproj](src/Libraries/Nop.Core/Nop.Core.csproj)
- [src/Libraries/Nop.Data/DataProviderManager.cs](src/Libraries/Nop.Data/DataProviderManager.cs)
- [src/Libraries/Nop.Data/DataProviderType.cs](src/Libraries/Nop.Data/DataProviderType.cs)
- [src/Libraries/Nop.Data/Extensions/MigrationRunnerBuilderExtensions.cs](src/Libraries/Nop.Data/Extensions/MigrationRunnerBuilderExtensions.cs)
- [src/Libraries/Nop.Data/Migrations/IMigrationManager.cs](src/Libraries/Nop.Data/Migrations/IMigrationManager.cs)
- [src/Libraries/Nop.Data/Migrations/MigrationManager.cs](src/Libraries/Nop.Data/Migrations/MigrationManager.cs)
- [src/Libraries/Nop.Data/Migrations/MigrationVersionInfo.cs](src/Libraries/Nop.Data/Migrations/MigrationVersionInfo.cs)
- [src/Libraries/Nop.Data/Nop.Data.csproj](src/Libraries/Nop.Data/Nop.Data.csproj)
- [src/Libraries/Nop.Data/NopDbStartup.cs](src/Libraries/Nop.Data/NopDbStartup.cs)
- [src/Libraries/Nop.Services/Installation/NopInstallationDefaults.cs](src/Libraries/Nop.Services/Installation/NopInstallationDefaults.cs)
- [src/Libraries/Nop.Services/Nop.Services.csproj](src/Libraries/Nop.Services/Nop.Services.csproj)
- [src/Libraries/Nop.Services/Plugins/BasePlugin.cs](src/Libraries/Nop.Services/Plugins/BasePlugin.cs)
- [src/Libraries/Nop.Services/Plugins/IPlugin.cs](src/Libraries/Nop.Services/Plugins/IPlugin.cs)
- [src/Libraries/Nop.Services/Plugins/IPluginService.cs](src/Libraries/Nop.Services/Plugins/IPluginService.cs)
- [src/Libraries/Nop.Services/Plugins/IPluginsInfo.cs](src/Libraries/Nop.Services/Plugins/IPluginsInfo.cs)
- [src/Libraries/Nop.Services/Plugins/IUploadService.cs](src/Libraries/Nop.Services/Plugins/IUploadService.cs)
- [src/Libraries/Nop.Services/Plugins/NopPluginDefaults.cs](src/Libraries/Nop.Services/Plugins/NopPluginDefaults.cs)
- [src/Libraries/Nop.Services/Plugins/PluginDescriptor.cs](src/Libraries/Nop.Services/Plugins/PluginDescriptor.cs)
- [src/Libraries/Nop.Services/Plugins/PluginDescriptorBaseInfo.cs](src/Libraries/Nop.Services/Plugins/PluginDescriptorBaseInfo.cs)
- [src/Libraries/Nop.Services/Plugins/PluginIncompatibleType.cs](src/Libraries/Nop.Services/Plugins/PluginIncompatibleType.cs)
- [src/Libraries/Nop.Services/Plugins/PluginLoadedAssemblyInfo.cs](src/Libraries/Nop.Services/Plugins/PluginLoadedAssemblyInfo.cs)
- [src/Libraries/Nop.Services/Plugins/PluginService.cs](src/Libraries/Nop.Services/Plugins/PluginService.cs)
- [src/Libraries/Nop.Services/Plugins/PluginsInfo.cs](src/Libraries/Nop.Services/Plugins/PluginsInfo.cs)
- [src/Libraries/Nop.Services/Plugins/UploadService.cs](src/Libraries/Nop.Services/Plugins/UploadService.cs)
- [src/Libraries/Nop.Services/Themes/IThemeContext.cs](src/Libraries/Nop.Services/Themes/IThemeContext.cs)
- [src/Libraries/Nop.Services/Themes/NopThemeDefaults.cs](src/Libraries/Nop.Services/Themes/NopThemeDefaults.cs)
- [src/Libraries/Nop.Services/Themes/ThemeProvider.cs](src/Libraries/Nop.Services/Themes/ThemeProvider.cs)
- [src/Libraries/Nop.Services/Themes/ThemesMiddleware.cs](src/Libraries/Nop.Services/Themes/ThemesMiddleware.cs)
- [src/Plugins/Nop.Plugin.ExternalAuth.Facebook/Nop.Plugin.ExternalAuth.Facebook.csproj](src/Plugins/Nop.Plugin.ExternalAuth.Facebook/Nop.Plugin.ExternalAuth.Facebook.csproj)
- [src/Plugins/Nop.Plugin.ExternalAuth.Facebook/plugin.json](src/Plugins/Nop.Plugin.ExternalAuth.Facebook/plugin.json)
- [src/Presentation/Nop.Web.Framework/Factories/WidgetModelFactory.cs](src/Presentation/Nop.Web.Framework/Factories/WidgetModelFactory.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ApplicationPartManagerExtensions.cs](src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ApplicationPartManagerExtensions.cs)
- [src/Presentation/Nop.Web.Framework/Models/DataTables/RenderPicture.cs](src/Presentation/Nop.Web.Framework/Models/DataTables/RenderPicture.cs)
- [src/Presentation/Nop.Web.Framework/Nop.Web.Framework.csproj](src/Presentation/Nop.Web.Framework/Nop.Web.Framework.csproj)
- [src/Presentation/Nop.Web.Framework/Themes/ThemeableViewLocationExpander.cs](src/Presentation/Nop.Web.Framework/Themes/ThemeableViewLocationExpander.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/PluginController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/PluginController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/IPaymentModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/IPaymentModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/PaymentModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/PaymentModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/PluginModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/PluginModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/ShippingModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/ShippingModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Payments/PaymentMethodsModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Payments/PaymentMethodsModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Plugin/List.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Plugin/List.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Plugin/OfficialFeed.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Plugin/OfficialFeed.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Setting/_GeneralCommon.Favicon.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Setting/_GeneralCommon.Favicon.cshtml)
- [src/Presentation/Nop.Web/Nop.Web.csproj](src/Presentation/Nop.Web/Nop.Web.csproj)
- [src/Tests/Nop.Tests/Nop.Tests.csproj](src/Tests/Nop.Tests/Nop.Tests.csproj)

</details>



This document covers the plugin architecture system in nopCommerce, including plugin discovery, loading, management, and the admin interface for plugin operations. The plugin system enables extensibility through modular components that can be dynamically installed, configured, and managed.

## Core Plugin Architecture

The plugin system is built around a hierarchical interface structure with `IPlugin` as the base interface and specialized plugin types inheriting from it. Each plugin is described by a `plugin.json` file, which is mapped to a `PluginDescriptor` containing metadata.

```mermaid
graph TB
    subgraph "Plugin Interfaces"
        IPlugin["IPlugin<br/>(Base Interface)"]
        IPaymentMethod["IPaymentMethod<br/>(Payment Processing)"]
        IShippingRate["IShippingRateComputationMethod<br/>(Shipping Calculation)"]
        IPickupPoint["IPickupPointProvider<br/>(Pickup Locations)"]
        ITaxProvider["ITaxProvider<br/>(Tax Calculation)"]
        IExternalAuth["IExternalAuthenticationMethod<br/>(OAuth, Social Login)"]
        IMultiFactor["IMultiFactorAuthenticationMethod<br/>(2FA, MFA)"]
        IWidgetPlugin["IWidgetPlugin<br/>(UI Components)"]
        ISearchProvider["ISearchProvider<br/>(Search Engine)"]
        IMiscPlugin["IMiscPlugin<br/>(General Purpose)"]
    end
    
    subgraph "Plugin Management"
        PluginDescriptor["PluginDescriptor<br/>(Metadata, Configuration)"]
        IPluginService["IPluginService<br/>(Core Plugin Operations)"]
        PluginController["PluginController<br/>(Admin Management)"]
    end
    
    subgraph "Specialized Managers"
        IPaymentPluginManager["IPaymentPluginManager"]
        IShippingPluginManager["IShippingPluginManager"]
        IPickupPluginManager["IPickupPluginManager"]
        ITaxPluginManager["ITaxPluginManager"]
        IAuthenticationPluginManager["IAuthenticationPluginManager"]
        IMultiFactorAuthenticationPluginManager["IMultiFactorAuthenticationPluginManager"]
        IWidgetPluginManager["IWidgetPluginManager"]
        ISearchPluginManager["ISearchPluginManager"]
    end
    
    IPlugin --> IPaymentMethod
    IPlugin --> IShippingRate
    IPlugin --> IPickupPoint
    IPlugin --> ITaxProvider
    IPlugin --> IExternalAuth
    IPlugin --> IMultiFactor
    IPlugin --> IWidgetPlugin
    IPlugin --> ISearchProvider
    IPlugin --> IMiscPlugin
    
    IPluginService --> PluginDescriptor
    PluginController --> IPluginService
    
    IPaymentPluginManager --> IPaymentMethod
    IShippingPluginManager --> IShippingRate
    IPickupPluginManager --> IPickupPoint
    ITaxPluginManager --> ITaxProvider
    IAuthenticationPluginManager --> IExternalAuth
    IMultiFactorAuthenticationPluginManager --> IMultiFactor
    IWidgetPluginManager --> IWidgetPlugin
    ISearchPluginManager --> ISearchProvider
```

**Sources:** [src/Libraries/Nop.Services/Plugins/IPlugin.cs:9-45](), [src/Libraries/Nop.Services/Plugins/BasePlugin.cs:11-105](), [src/Libraries/Nop.Services/Plugins/PluginDescriptor.cs:14-160](), [src/Presentation/Nop.Web/Areas/Admin/Controllers/PluginController.cs:34-120]()

## Plugin Descriptor (plugin.json)

Every plugin must include a `plugin.json` file in its root directory. This file defines the identity and requirements of the plugin. At build time, the `NopTarget` in the project file ensures these files are copied to the output directory [src/Presentation/Nop.Web/Nop.Web.csproj:68-87]().

| Property | Type | Description |
| :--- | :--- | :--- |
| `Group` | string | The logical group (e.g., "Payment methods") [src/Plugins/Nop.Plugin.ExternalAuth.Facebook/plugin.json:2]() |
| `FriendlyName` | string | The display name in the admin panel [src/Plugins/Nop.Plugin.ExternalAuth.Facebook/plugin.json:3]() |
| `SystemName` | string | Unique internal identifier [src/Plugins/Nop.Plugin.ExternalAuth.Facebook/plugin.json:4]() |
| `Version` | string | Plugin version [src/Plugins/Nop.Plugin.ExternalAuth.Facebook/plugin.json:5]() |
| `SupportedVersions` | string[] | Compatible nopCommerce versions [src/Plugins/Nop.Plugin.ExternalAuth.Facebook/plugin.json:6]() |
| `FileName` | string | The main assembly DLL name [src/Plugins/Nop.Plugin.ExternalAuth.Facebook/plugin.json:9]() |

**Sources:** [src/Plugins/Nop.Plugin.ExternalAuth.Facebook/plugin.json:1-11](), [src/Libraries/Nop.Services/Plugins/PluginDescriptor.cs:14-100]()

## Plugin Loading and Application Parts

Plugins are loaded into the application using ASP.NET Core's `ApplicationPartManager`. During startup, the system scans the `Plugins` folder, reads descriptors, and loads assemblies into the current `AppDomain`.

```mermaid
graph TD
    subgraph "Startup & Loading"
        NopEngine["NopEngine"]
        APM["ApplicationPartManager"]
        PluginsInfo["PluginsInfo<br/>(InstalledPlugins.json)"]
        PluginFileProvider["INopFileProvider"]
    end

    subgraph "Entity Mapping"
        Assembly["Plugin Assembly<br/>(e.g. Nop.Plugin.ExternalAuth.Facebook.dll)"]
        Descriptor["PluginDescriptor<br/>(from plugin.json)"]
        IPluginInstance["IPlugin Instance"]
    end

    NopEngine --> APM
    APM --> PluginsInfo
    PluginsInfo --> PluginFileProvider
    PluginFileProvider -- "Scans" --> Assembly
    Assembly -- "Provides" --> Descriptor
    Descriptor -- "Instantiates" --> IPluginInstance
```

**Sources:** [src/Libraries/Nop.Services/Plugins/PluginsInfo.cs:15-100](), [src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ApplicationPartManagerExtensions.cs:15-60](), [src/Libraries/Nop.Services/Plugins/PluginDescriptor.cs:140-160]()

## Plugin Management System

The `PluginService` handles the lifecycle of plugins, including filtering based on store context, customer roles, and installation status.

```mermaid
sequenceDiagram
    participant Admin as "Admin User"
    participant PC as "PluginController"
    participant US as "UploadService" 
    participant PS as "PluginService"
    participant MM as "MigrationManager"
    
    Admin->>PC: Upload Plugin (.zip)
    PC->>US: UploadPluginsAndThemesAsync()
    US->>US: Extract to /Plugins/Uploaded
    US-->>PC: Return Descriptors
    
    Admin->>PC: Install Plugin
    PC->>PS: PreparePluginToInstallAsync()
    PS->>PS: Update InstalledPlugins.json
    
    Admin->>PC: Apply Changes (Restart)
    PC->>PS: InstallPluginsAsync()
    PS->>MM: ApplyUpSchemaMigrations(assembly)
    MM-->>PS: DB Schema Updated
    PS->>PS: Invoke plugin.InstallAsync()
```

### Key Functions
- `GetPluginDescriptorsAsync`: Retrieves plugins based on `LoadPluginsMode` (All, InstalledOnly, NotInstalledOnly) [src/Libraries/Nop.Services/Plugins/PluginService.cs:228-280]().
- `PreparePluginToInstallAsync`: Marks a plugin for installation in the next system restart [src/Libraries/Nop.Services/Plugins/PluginService.cs:340-360]().
- `UninstallPluginsAsync`: Executes the `UninstallAsync` method of the plugin and cleans up metadata [src/Libraries/Nop.Services/Plugins/PluginService.cs:450-480]().

**Sources:** [src/Libraries/Nop.Services/Plugins/PluginService.cs:21-60](), [src/Libraries/Nop.Services/Plugins/UploadService.cs:50-100](), [src/Libraries/Nop.Data/Migrations/MigrationManager.cs:20-50]()

## Database Migrations in Plugins

Plugins can manage their own database schema using FluentMigrator. The `NopDbStartup` class ensures that migrations within plugin assemblies are discovered and executed during the application's data layer initialization [src/Libraries/Nop.Data/NopDbStartup.cs:31-52]().

```mermaid
graph LR
    subgraph "Data Initialization"
        Startup["NopDbStartup.ConfigureServices"]
        TypeFinder["ITypeFinder"]
        MigManager["IMigrationManager"]
    end

    subgraph "Plugin Migration"
        BaseMig["MigrationBase"]
        PluginAssembly["Plugin Assembly"]
    end

    Startup --> TypeFinder
    TypeFinder -- "Finds" --> BaseMig
    BaseMig -- "Located in" --> PluginAssembly
    Startup --> MigManager
    MigManager -- "Executes" --> PluginAssembly
```

**Sources:** [src/Libraries/Nop.Data/NopDbStartup.cs:22-72](), [src/Libraries/Nop.Data/Migrations/MigrationManager.cs:55-80]()

## Theme System and Widget Zones

While plugins provide logic, the theme system manages the visual presentation. Themes are also discovered via a descriptor file (`theme.json`) and can be uploaded via the same `UploadService` [src/Libraries/Nop.Services/Plugins/UploadService.cs:173-200]().

### Widget Zones
Plugins (specifically those implementing `IWidgetPlugin`) can inject content into predefined "Widget Zones" throughout the UI.
- `IWidgetPluginManager` filters active widgets for a specific zone [src/Presentation/Nop.Web/Areas/Admin/Controllers/PluginController.cs:56-62]().
- The `AdminWidgetViewComponent` is used in Razor views to render these plugins [src/Presentation/Nop.Web/Areas/Admin/Views/Plugin/List.cshtml:52]().

**Sources:** [src/Libraries/Nop.Services/Themes/ThemeProvider.cs:15-50](), [src/Presentation/Nop.Web.Framework/Factories/WidgetModelFactory.cs:20-45](), [src/Presentation/Nop.Web/Areas/Admin/Views/Plugin/List.cshtml:48-53]()

## Assembly Cleaning
To prevent DLL version conflicts and bloat, nopCommerce uses a custom MSBuild task `ClearPluginAssemblies`. This task runs after the build and removes redundant library files from plugin directories that are already present in the main application bin [src/Presentation/Nop.Web/Nop.Web.csproj:82-87]().

**Sources:** [src/Presentation/Nop.Web/Nop.Web.csproj:66-87](), [src/Build/src/ClearPluginAssemblies/Program.cs:10-40]()

---

# Page: Bundled Plugins Reference

# Bundled Plugins Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Libraries/Nop.Core/Domain/Shipping/PickupPoint.cs](src/Libraries/Nop.Core/Domain/Shipping/PickupPoint.cs)
- [src/Libraries/Nop.Services/Messages/EntityTokensAddedEvent.cs](src/Libraries/Nop.Services/Messages/EntityTokensAddedEvent.cs)
- [src/Libraries/Nop.Services/Messages/EventPublisherExtensions.cs](src/Libraries/Nop.Services/Messages/EventPublisherExtensions.cs)
- [src/Libraries/Nop.Services/Messages/MessageTokensAddedEvent.cs](src/Libraries/Nop.Services/Messages/MessageTokensAddedEvent.cs)
- [src/Libraries/Nop.Services/Orders/IOrderProcessingService.cs](src/Libraries/Nop.Services/Orders/IOrderProcessingService.cs)
- [src/Libraries/Nop.Services/Shipping/Pickup/IPickupPointProvider.cs](src/Libraries/Nop.Services/Shipping/Pickup/IPickupPointProvider.cs)
- [src/Plugins/Nop.Plugin.DiscountRules.CustomerRoles/Nop.Plugin.DiscountRules.CustomerRoles.csproj](src/Plugins/Nop.Plugin.DiscountRules.CustomerRoles/Nop.Plugin.DiscountRules.CustomerRoles.csproj)
- [src/Plugins/Nop.Plugin.DiscountRules.CustomerRoles/plugin.json](src/Plugins/Nop.Plugin.DiscountRules.CustomerRoles/plugin.json)
- [src/Plugins/Nop.Plugin.ExchangeRate.EcbExchange/Nop.Plugin.ExchangeRate.EcbExchange.csproj](src/Plugins/Nop.Plugin.ExchangeRate.EcbExchange/Nop.Plugin.ExchangeRate.EcbExchange.csproj)
- [src/Plugins/Nop.Plugin.ExchangeRate.EcbExchange/plugin.json](src/Plugins/Nop.Plugin.ExchangeRate.EcbExchange/plugin.json)
- [src/Plugins/Nop.Plugin.Misc.Brevo/BrevoDefaults.cs](src/Plugins/Nop.Plugin.Misc.Brevo/BrevoDefaults.cs)
- [src/Plugins/Nop.Plugin.Misc.Brevo/BrevoPlugin.cs](src/Plugins/Nop.Plugin.Misc.Brevo/BrevoPlugin.cs)
- [src/Plugins/Nop.Plugin.Misc.Brevo/BrevoSettings.cs](src/Plugins/Nop.Plugin.Misc.Brevo/BrevoSettings.cs)
- [src/Plugins/Nop.Plugin.Misc.Brevo/Content/styles.css](src/Plugins/Nop.Plugin.Misc.Brevo/Content/styles.css)
- [src/Plugins/Nop.Plugin.Misc.Brevo/Controllers/BrevoController.cs](src/Plugins/Nop.Plugin.Misc.Brevo/Controllers/BrevoController.cs)
- [src/Plugins/Nop.Plugin.Misc.Brevo/Controllers/BrevoWebhookController.cs](src/Plugins/Nop.Plugin.Misc.Brevo/Controllers/BrevoWebhookController.cs)
- [src/Plugins/Nop.Plugin.Misc.Brevo/Data/BrevoMigration.cs](src/Plugins/Nop.Plugin.Misc.Brevo/Data/BrevoMigration.cs)
- [src/Plugins/Nop.Plugin.Misc.Brevo/Domain/BrevoAccountLanguage.cs](src/Plugins/Nop.Plugin.Misc.Brevo/Domain/BrevoAccountLanguage.cs)
- [src/Plugins/Nop.Plugin.Misc.Brevo/Infrastructure/NopStartup.cs](src/Plugins/Nop.Plugin.Misc.Brevo/Infrastructure/NopStartup.cs)
- [src/Plugins/Nop.Plugin.Misc.Brevo/Infrastructure/RouteProvider.cs](src/Plugins/Nop.Plugin.Misc.Brevo/Infrastructure/RouteProvider.cs)
- [src/Plugins/Nop.Plugin.Misc.Brevo/Nop.Plugin.Misc.Brevo.csproj](src/Plugins/Nop.Plugin.Misc.Brevo/Nop.Plugin.Misc.Brevo.csproj)
- [src/Plugins/Nop.Plugin.Misc.Brevo/Notes.txt](src/Plugins/Nop.Plugin.Misc.Brevo/Notes.txt)
- [src/Plugins/Nop.Plugin.Misc.Brevo/Services/BrevoManager.cs](src/Plugins/Nop.Plugin.Misc.Brevo/Services/BrevoManager.cs)
- [src/Plugins/Nop.Plugin.Misc.Brevo/Services/EventConsumer.cs](src/Plugins/Nop.Plugin.Misc.Brevo/Services/EventConsumer.cs)
- [src/Plugins/Nop.Plugin.Misc.Brevo/Views/Configure.cshtml](src/Plugins/Nop.Plugin.Misc.Brevo/Views/Configure.cshtml)
- [src/Plugins/Nop.Plugin.Misc.Brevo/Views/_ViewImports.cshtml](src/Plugins/Nop.Plugin.Misc.Brevo/Views/_ViewImports.cshtml)
- [src/Plugins/Nop.Plugin.Misc.Brevo/plugin.json](src/Plugins/Nop.Plugin.Misc.Brevo/plugin.json)
- [src/Plugins/Nop.Plugin.Misc.RFQ/Components/AddRfqComponent.cs](src/Plugins/Nop.Plugin.Misc.RFQ/Components/AddRfqComponent.cs)
- [src/Plugins/Nop.Plugin.Misc.RFQ/Controllers/RfqAdminController.cs](src/Plugins/Nop.Plugin.Misc.RFQ/Controllers/RfqAdminController.cs)
- [src/Plugins/Nop.Plugin.Misc.RFQ/Controllers/RfqCustomerController.cs](src/Plugins/Nop.Plugin.Misc.RFQ/Controllers/RfqCustomerController.cs)
- [src/Plugins/Nop.Plugin.Misc.RFQ/Factories/CustomerModelFactory.cs](src/Plugins/Nop.Plugin.Misc.RFQ/Factories/CustomerModelFactory.cs)
- [src/Plugins/Nop.Plugin.Misc.RFQ/Models/Admin/ConfigurationModel.cs](src/Plugins/Nop.Plugin.Misc.RFQ/Models/Admin/ConfigurationModel.cs)
- [src/Plugins/Nop.Plugin.Misc.RFQ/Models/Customer/RequestQuoteModel.cs](src/Plugins/Nop.Plugin.Misc.RFQ/Models/Customer/RequestQuoteModel.cs)
- [src/Plugins/Nop.Plugin.Misc.RFQ/RfqPlugin.cs](src/Plugins/Nop.Plugin.Misc.RFQ/RfqPlugin.cs)
- [src/Plugins/Nop.Plugin.Misc.RFQ/RfqSettings.cs](src/Plugins/Nop.Plugin.Misc.RFQ/RfqSettings.cs)
- [src/Plugins/Nop.Plugin.Misc.RFQ/Views/Admin/AdminQuote.cshtml](src/Plugins/Nop.Plugin.Misc.RFQ/Views/Admin/AdminQuote.cshtml)
- [src/Plugins/Nop.Plugin.Misc.RFQ/Views/Admin/AdminRequest.cshtml](src/Plugins/Nop.Plugin.Misc.RFQ/Views/Admin/AdminRequest.cshtml)
- [src/Plugins/Nop.Plugin.Misc.RFQ/Views/Admin/Configure.cshtml](src/Plugins/Nop.Plugin.Misc.RFQ/Views/Admin/Configure.cshtml)
- [src/Plugins/Nop.Plugin.Misc.RFQ/Views/Admin/_SelectProductToAdd.cshtml](src/Plugins/Nop.Plugin.Misc.RFQ/Views/Admin/_SelectProductToAdd.cshtml)
- [src/Plugins/Nop.Plugin.Misc.RFQ/Views/_CustomerRequest.buttons.cshtml](src/Plugins/Nop.Plugin.Misc.RFQ/Views/_CustomerRequest.buttons.cshtml)
- [src/Plugins/Nop.Plugin.Misc.RFQ/plugin.json](src/Plugins/Nop.Plugin.Misc.RFQ/plugin.json)
- [src/Plugins/Nop.Plugin.MultiFactorAuth.GoogleAuthenticator/Views/Configure.cshtml](src/Plugins/Nop.Plugin.MultiFactorAuth.GoogleAuthenticator/Views/Configure.cshtml)
- [src/Plugins/Nop.Plugin.MultiFactorAuth.GoogleAuthenticator/plugin.json](src/Plugins/Nop.Plugin.MultiFactorAuth.GoogleAuthenticator/plugin.json)
- [src/Plugins/Nop.Plugin.Payments.CheckMoneyOrder/Components/CheckMoneyOrderPaymentInfoViewComponent.cs](src/Plugins/Nop.Plugin.Payments.CheckMoneyOrder/Components/CheckMoneyOrderPaymentInfoViewComponent.cs)
- [src/Plugins/Nop.Plugin.Payments.CheckMoneyOrder/Nop.Plugin.Payments.CheckMoneyOrder.csproj](src/Plugins/Nop.Plugin.Payments.CheckMoneyOrder/Nop.Plugin.Payments.CheckMoneyOrder.csproj)
- [src/Plugins/Nop.Plugin.Payments.CheckMoneyOrder/plugin.json](src/Plugins/Nop.Plugin.Payments.CheckMoneyOrder/plugin.json)
- [src/Plugins/Nop.Plugin.Payments.Manual/Nop.Plugin.Payments.Manual.csproj](src/Plugins/Nop.Plugin.Payments.Manual/Nop.Plugin.Payments.Manual.csproj)
- [src/Plugins/Nop.Plugin.Payments.Manual/plugin.json](src/Plugins/Nop.Plugin.Payments.Manual/plugin.json)
- [src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Components/Public/ButtonsViewComponent.cs](src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Components/Public/ButtonsViewComponent.cs)
- [src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Controllers/PayPalCommercePublicController.cs](src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Controllers/PayPalCommercePublicController.cs)
- [src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Data/AdvancedCardsMigration.cs](src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Data/AdvancedCardsMigration.cs)
- [src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Factories/PayPalCommerceModelFactory.cs](src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Factories/PayPalCommerceModelFactory.cs)
- [src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Infrastructure/RouteProvider.cs](src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Infrastructure/RouteProvider.cs)
- [src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Models/Public/PaymentInfoModel.cs](src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Models/Public/PaymentInfoModel.cs)
- [src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Models/Public/RecurringOrderModel.cs](src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Models/Public/RecurringOrderModel.cs)
- [src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Models/Public/SetupTokenModel.cs](src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Models/Public/SetupTokenModel.cs)
- [src/Plugins/Nop.Plugin.Payments.PayPalCommerce/PayPalCommerceDefaults.cs](src/Plugins/Nop.Plugin.Payments.PayPalCommerce/PayPalCommerceDefaults.cs)
- [src/Plugins/Nop.Plugin.Payments.PayPalCommerce/PayPalCommercePaymentMethod.cs](src/Plugins/Nop.Plugin.Payments.PayPalCommerce/PayPalCommercePaymentMethod.cs)
- [src/Plugins/Nop.Plugin.Payments.PayPalCommerce/PayPalCommerceSettings.cs](src/Plugins/Nop.Plugin.Payments.PayPalCommerce/PayPalCommerceSettings.cs)
- [src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Services/Api/Models/BillingCycle.cs](src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Services/Api/Models/BillingCycle.cs)
- [src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Services/Api/Models/BillingCycleFrequency.cs](src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Services/Api/Models/BillingCycleFrequency.cs)
- [src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Services/PayPalCommerceServiceManager.cs](src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Services/PayPalCommerceServiceManager.cs)
- [src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Services/PayPalTokenService.cs](src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Services/PayPalTokenService.cs)
- [src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Views/Public/_Buttons.cshtml](src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Views/Public/_Buttons.cshtml)
- [src/Plugins/Nop.Plugin.Payments.PayPalCommerce/plugin.json](src/Plugins/Nop.Plugin.Payments.PayPalCommerce/plugin.json)
- [src/Plugins/Nop.Plugin.Pickup.PickupInStore/Controllers/PickupInStoreController.cs](src/Plugins/Nop.Plugin.Pickup.PickupInStore/Controllers/PickupInStoreController.cs)
- [src/Plugins/Nop.Plugin.Pickup.PickupInStore/Domain/StorePickupPoint.cs](src/Plugins/Nop.Plugin.Pickup.PickupInStore/Domain/StorePickupPoint.cs)
- [src/Plugins/Nop.Plugin.Pickup.PickupInStore/Factories/IStorePickupPointModelFactory.cs](src/Plugins/Nop.Plugin.Pickup.PickupInStore/Factories/IStorePickupPointModelFactory.cs)
- [src/Plugins/Nop.Plugin.Pickup.PickupInStore/Factories/StorePickupPointModelFactory.cs](src/Plugins/Nop.Plugin.Pickup.PickupInStore/Factories/StorePickupPointModelFactory.cs)
- [src/Plugins/Nop.Plugin.Pickup.PickupInStore/Models/StorePickupPointListModel.cs](src/Plugins/Nop.Plugin.Pickup.PickupInStore/Models/StorePickupPointListModel.cs)
- [src/Plugins/Nop.Plugin.Pickup.PickupInStore/Models/StorePickupPointModel.cs](src/Plugins/Nop.Plugin.Pickup.PickupInStore/Models/StorePickupPointModel.cs)
- [src/Plugins/Nop.Plugin.Pickup.PickupInStore/Models/StorePickupPointSearchModel.cs](src/Plugins/Nop.Plugin.Pickup.PickupInStore/Models/StorePickupPointSearchModel.cs)
- [src/Plugins/Nop.Plugin.Pickup.PickupInStore/Nop.Plugin.Pickup.PickupInStore.csproj](src/Plugins/Nop.Plugin.Pickup.PickupInStore/Nop.Plugin.Pickup.PickupInStore.csproj)
- [src/Plugins/Nop.Plugin.Pickup.PickupInStore/PickupInStoreProvider.cs](src/Plugins/Nop.Plugin.Pickup.PickupInStore/PickupInStoreProvider.cs)
- [src/Plugins/Nop.Plugin.Pickup.PickupInStore/Services/StorePickupPointService.cs](src/Plugins/Nop.Plugin.Pickup.PickupInStore/Services/StorePickupPointService.cs)
- [src/Plugins/Nop.Plugin.Pickup.PickupInStore/Views/Configure.cshtml](src/Plugins/Nop.Plugin.Pickup.PickupInStore/Views/Configure.cshtml)
- [src/Plugins/Nop.Plugin.Pickup.PickupInStore/Views/Create.cshtml](src/Plugins/Nop.Plugin.Pickup.PickupInStore/Views/Create.cshtml)
- [src/Plugins/Nop.Plugin.Pickup.PickupInStore/Views/Edit.cshtml](src/Plugins/Nop.Plugin.Pickup.PickupInStore/Views/Edit.cshtml)
- [src/Plugins/Nop.Plugin.Pickup.PickupInStore/Views/_CreateOrUpdate.cshtml](src/Plugins/Nop.Plugin.Pickup.PickupInStore/Views/_CreateOrUpdate.cshtml)
- [src/Plugins/Nop.Plugin.Pickup.PickupInStore/plugin.json](src/Plugins/Nop.Plugin.Pickup.PickupInStore/plugin.json)
- [src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/Controllers/FixedByWeightByTotalController.cs](src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/Controllers/FixedByWeightByTotalController.cs)
- [src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/Domain/ShippingByWeightByTotalRecord.cs](src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/Domain/ShippingByWeightByTotalRecord.cs)
- [src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/FixedByWeightByTotalComputationMethod.cs](src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/FixedByWeightByTotalComputationMethod.cs)
- [src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/FixedByWeightByTotalDefaults.cs](src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/FixedByWeightByTotalDefaults.cs)
- [src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/Infrastructure/Cache/FixedByWeightByTotalEventConsumer.cs](src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/Infrastructure/Cache/FixedByWeightByTotalEventConsumer.cs)
- [src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/Models/ConfigurationModel.cs](src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/Models/ConfigurationModel.cs)
- [src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/Models/FixedRateListModel.cs](src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/Models/FixedRateListModel.cs)
- [src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/Models/FixedRateModel.cs](src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/Models/FixedRateModel.cs)
- [src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/Models/ShippingByWeightByTotalListModel.cs](src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/Models/ShippingByWeightByTotalListModel.cs)
- [src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/Models/ShippingByWeightByTotalModel.cs](src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/Models/ShippingByWeightByTotalModel.cs)
- [src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/Services/IShippingByWeightByTotalService.cs](src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/Services/IShippingByWeightByTotalService.cs)
- [src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/Services/ShippingByWeightByTotalService.cs](src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/Services/ShippingByWeightByTotalService.cs)
- [src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/Views/Configure.cshtml](src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/Views/Configure.cshtml)
- [src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/Views/_ByWeightByTotal.cshtml](src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/Views/_ByWeightByTotal.cshtml)
- [src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/Views/_FixedRate.cshtml](src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/Views/_FixedRate.cshtml)
- [src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/Views/_ViewImports.cshtml](src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/Views/_ViewImports.cshtml)
- [src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/plugin.json](src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/plugin.json)
- [src/Plugins/Nop.Plugin.Shipping.UPS/Controllers/UPSShippingController.cs](src/Plugins/Nop.Plugin.Shipping.UPS/Controllers/UPSShippingController.cs)
- [src/Plugins/Nop.Plugin.Shipping.UPS/Models/UPSShippingModel.cs](src/Plugins/Nop.Plugin.Shipping.UPS/Models/UPSShippingModel.cs)
- [src/Plugins/Nop.Plugin.Shipping.UPS/Nop.Plugin.Shipping.UPS.csproj](src/Plugins/Nop.Plugin.Shipping.UPS/Nop.Plugin.Shipping.UPS.csproj)
- [src/Plugins/Nop.Plugin.Shipping.UPS/Services/UPSService.cs](src/Plugins/Nop.Plugin.Shipping.UPS/Services/UPSService.cs)
- [src/Plugins/Nop.Plugin.Shipping.UPS/UPSComputationMethod.cs](src/Plugins/Nop.Plugin.Shipping.UPS/UPSComputationMethod.cs)
- [src/Plugins/Nop.Plugin.Shipping.UPS/UPSSettings.cs](src/Plugins/Nop.Plugin.Shipping.UPS/UPSSettings.cs)
- [src/Plugins/Nop.Plugin.Shipping.UPS/Views/Configure.cshtml](src/Plugins/Nop.Plugin.Shipping.UPS/Views/Configure.cshtml)
- [src/Plugins/Nop.Plugin.Shipping.UPS/plugin.json](src/Plugins/Nop.Plugin.Shipping.UPS/plugin.json)
- [src/Plugins/Nop.Plugin.Tax.Avalara/AvalaraTaxDefaults.cs](src/Plugins/Nop.Plugin.Tax.Avalara/AvalaraTaxDefaults.cs)
- [src/Plugins/Nop.Plugin.Tax.Avalara/AvalaraTaxProvider.cs](src/Plugins/Nop.Plugin.Tax.Avalara/AvalaraTaxProvider.cs)
- [src/Plugins/Nop.Plugin.Tax.Avalara/AvalaraTaxSettings.cs](src/Plugins/Nop.Plugin.Tax.Avalara/AvalaraTaxSettings.cs)
- [src/Plugins/Nop.Plugin.Tax.Avalara/Components/AddressValidationViewComponent.cs](src/Plugins/Nop.Plugin.Tax.Avalara/Components/AddressValidationViewComponent.cs)
- [src/Plugins/Nop.Plugin.Tax.Avalara/Components/EntityUseCodeViewComponent.cs](src/Plugins/Nop.Plugin.Tax.Avalara/Components/EntityUseCodeViewComponent.cs)
- [src/Plugins/Nop.Plugin.Tax.Avalara/Components/ExportItemsViewComponent.cs](src/Plugins/Nop.Plugin.Tax.Avalara/Components/ExportItemsViewComponent.cs)
- [src/Plugins/Nop.Plugin.Tax.Avalara/Controllers/AvalaraController.cs](src/Plugins/Nop.Plugin.Tax.Avalara/Controllers/AvalaraController.cs)
- [src/Plugins/Nop.Plugin.Tax.Avalara/Controllers/AvalaraTaxController.cs](src/Plugins/Nop.Plugin.Tax.Avalara/Controllers/AvalaraTaxController.cs)
- [src/Plugins/Nop.Plugin.Tax.Avalara/Data/ItemClassificationMigration.cs](src/Plugins/Nop.Plugin.Tax.Avalara/Data/ItemClassificationMigration.cs)
- [src/Plugins/Nop.Plugin.Tax.Avalara/Models/Configuration/ConfigurationModel.cs](src/Plugins/Nop.Plugin.Tax.Avalara/Models/Configuration/ConfigurationModel.cs)
- [src/Plugins/Nop.Plugin.Tax.Avalara/Nop.Plugin.Tax.Avalara.csproj](src/Plugins/Nop.Plugin.Tax.Avalara/Nop.Plugin.Tax.Avalara.csproj)
- [src/Plugins/Nop.Plugin.Tax.Avalara/Services/AvalaraTaxManager.cs](src/Plugins/Nop.Plugin.Tax.Avalara/Services/AvalaraTaxManager.cs)
- [src/Plugins/Nop.Plugin.Tax.Avalara/Services/Caching/CustomerCacheEventConsumer.cs](src/Plugins/Nop.Plugin.Tax.Avalara/Services/Caching/CustomerCacheEventConsumer.cs)
- [src/Plugins/Nop.Plugin.Tax.Avalara/Services/EventConsumer.cs](src/Plugins/Nop.Plugin.Tax.Avalara/Services/EventConsumer.cs)
- [src/Plugins/Nop.Plugin.Tax.Avalara/Views/Configuration/_Configuration.cshtml](src/Plugins/Nop.Plugin.Tax.Avalara/Views/Configuration/_Configuration.cshtml)
- [src/Plugins/Nop.Plugin.Tax.Avalara/Views/Customer/ExemptionCertificates.cshtml](src/Plugins/Nop.Plugin.Tax.Avalara/Views/Customer/ExemptionCertificates.cshtml)
- [src/Plugins/Nop.Plugin.Tax.Avalara/plugin.json](src/Plugins/Nop.Plugin.Tax.Avalara/plugin.json)
- [src/Plugins/Nop.Plugin.Tax.FixedOrByCountryStateZip/Controllers/FixedOrByCountryStateZipController.cs](src/Plugins/Nop.Plugin.Tax.FixedOrByCountryStateZip/Controllers/FixedOrByCountryStateZipController.cs)
- [src/Plugins/Nop.Plugin.Tax.FixedOrByCountryStateZip/FixedOrByCountryStateZipTaxProvider.cs](src/Plugins/Nop.Plugin.Tax.FixedOrByCountryStateZip/FixedOrByCountryStateZipTaxProvider.cs)
- [src/Plugins/Nop.Plugin.Tax.FixedOrByCountryStateZip/Infrastructure/Cache/ModelCacheEventConsumer.cs](src/Plugins/Nop.Plugin.Tax.FixedOrByCountryStateZip/Infrastructure/Cache/ModelCacheEventConsumer.cs)
- [src/Plugins/Nop.Plugin.Tax.FixedOrByCountryStateZip/Migrations/UpgradeTo470/LocalizationMigration.cs](src/Plugins/Nop.Plugin.Tax.FixedOrByCountryStateZip/Migrations/UpgradeTo470/LocalizationMigration.cs)
- [src/Plugins/Nop.Plugin.Tax.FixedOrByCountryStateZip/Models/ConfigurationModel.cs](src/Plugins/Nop.Plugin.Tax.FixedOrByCountryStateZip/Models/ConfigurationModel.cs)
- [src/Plugins/Nop.Plugin.Tax.FixedOrByCountryStateZip/Models/CountryStateZipModel.cs](src/Plugins/Nop.Plugin.Tax.FixedOrByCountryStateZip/Models/CountryStateZipModel.cs)
- [src/Plugins/Nop.Plugin.Tax.FixedOrByCountryStateZip/Models/FixedTaxRateModel.cs](src/Plugins/Nop.Plugin.Tax.FixedOrByCountryStateZip/Models/FixedTaxRateModel.cs)
- [src/Plugins/Nop.Plugin.Tax.FixedOrByCountryStateZip/Nop.Plugin.Tax.FixedOrByCountryStateZip.csproj](src/Plugins/Nop.Plugin.Tax.FixedOrByCountryStateZip/Nop.Plugin.Tax.FixedOrByCountryStateZip.csproj)
- [src/Plugins/Nop.Plugin.Tax.FixedOrByCountryStateZip/Services/CountryStateZipService.cs](src/Plugins/Nop.Plugin.Tax.FixedOrByCountryStateZip/Services/CountryStateZipService.cs)
- [src/Plugins/Nop.Plugin.Tax.FixedOrByCountryStateZip/Views/Configure.cshtml](src/Plugins/Nop.Plugin.Tax.FixedOrByCountryStateZip/Views/Configure.cshtml)
- [src/Plugins/Nop.Plugin.Tax.FixedOrByCountryStateZip/Views/_CountryStateZip.cshtml](src/Plugins/Nop.Plugin.Tax.FixedOrByCountryStateZip/Views/_CountryStateZip.cshtml)
- [src/Plugins/Nop.Plugin.Tax.FixedOrByCountryStateZip/Views/_FixedRate.cshtml](src/Plugins/Nop.Plugin.Tax.FixedOrByCountryStateZip/Views/_FixedRate.cshtml)
- [src/Plugins/Nop.Plugin.Tax.FixedOrByCountryStateZip/Views/_ViewImports.cshtml](src/Plugins/Nop.Plugin.Tax.FixedOrByCountryStateZip/Views/_ViewImports.cshtml)
- [src/Plugins/Nop.Plugin.Tax.FixedOrByCountryStateZip/plugin.json](src/Plugins/Nop.Plugin.Tax.FixedOrByCountryStateZip/plugin.json)
- [src/Plugins/Nop.Plugin.Widgets.FacebookPixel/Controllers/FacebookPixelController.cs](src/Plugins/Nop.Plugin.Widgets.FacebookPixel/Controllers/FacebookPixelController.cs)
- [src/Plugins/Nop.Plugin.Widgets.FacebookPixel/Domain/ApiError.cs](src/Plugins/Nop.Plugin.Widgets.FacebookPixel/Domain/ApiError.cs)
- [src/Plugins/Nop.Plugin.Widgets.FacebookPixel/Domain/FacebookPixelConfiguration.cs](src/Plugins/Nop.Plugin.Widgets.FacebookPixel/Domain/FacebookPixelConfiguration.cs)
- [src/Plugins/Nop.Plugin.Widgets.FacebookPixel/FacebookPixelDefaults.cs](src/Plugins/Nop.Plugin.Widgets.FacebookPixel/FacebookPixelDefaults.cs)
- [src/Plugins/Nop.Plugin.Widgets.FacebookPixel/FacebookPixelPlugin.cs](src/Plugins/Nop.Plugin.Widgets.FacebookPixel/FacebookPixelPlugin.cs)
- [src/Plugins/Nop.Plugin.Widgets.FacebookPixel/Models/FacebookPixelModel.cs](src/Plugins/Nop.Plugin.Widgets.FacebookPixel/Models/FacebookPixelModel.cs)
- [src/Plugins/Nop.Plugin.Widgets.FacebookPixel/Services/EventConsumer.cs](src/Plugins/Nop.Plugin.Widgets.FacebookPixel/Services/EventConsumer.cs)
- [src/Plugins/Nop.Plugin.Widgets.FacebookPixel/Services/FacebookConversionsHttpClient.cs](src/Plugins/Nop.Plugin.Widgets.FacebookPixel/Services/FacebookConversionsHttpClient.cs)
- [src/Plugins/Nop.Plugin.Widgets.FacebookPixel/Services/FacebookPixelService.cs](src/Plugins/Nop.Plugin.Widgets.FacebookPixel/Services/FacebookPixelService.cs)
- [src/Plugins/Nop.Plugin.Widgets.FacebookPixel/Validators/ConfigurationValidator.cs](src/Plugins/Nop.Plugin.Widgets.FacebookPixel/Validators/ConfigurationValidator.cs)
- [src/Plugins/Nop.Plugin.Widgets.FacebookPixel/Views/Configuration/Configure.cshtml](src/Plugins/Nop.Plugin.Widgets.FacebookPixel/Views/Configuration/Configure.cshtml)
- [src/Plugins/Nop.Plugin.Widgets.FacebookPixel/Views/Configuration/_CreateOrUpdate.cshtml](src/Plugins/Nop.Plugin.Widgets.FacebookPixel/Views/Configuration/_CreateOrUpdate.cshtml)
- [src/Plugins/Nop.Plugin.Widgets.FacebookPixel/plugin.json](src/Plugins/Nop.Plugin.Widgets.FacebookPixel/plugin.json)
- [src/Plugins/Nop.Plugin.Widgets.GoogleAnalytics/Components/WidgetsGoogleAnalyticsViewComponent.cs](src/Plugins/Nop.Plugin.Widgets.GoogleAnalytics/Components/WidgetsGoogleAnalyticsViewComponent.cs)
- [src/Plugins/Nop.Plugin.Widgets.GoogleAnalytics/Controllers/WidgetsGoogleAnalyticsController.cs](src/Plugins/Nop.Plugin.Widgets.GoogleAnalytics/Controllers/WidgetsGoogleAnalyticsController.cs)
- [src/Plugins/Nop.Plugin.Widgets.GoogleAnalytics/Events.cs](src/Plugins/Nop.Plugin.Widgets.GoogleAnalytics/Events.cs)
- [src/Plugins/Nop.Plugin.Widgets.GoogleAnalytics/GoogleAnalyticsPlugin.cs](src/Plugins/Nop.Plugin.Widgets.GoogleAnalytics/GoogleAnalyticsPlugin.cs)
- [src/Plugins/Nop.Plugin.Widgets.GoogleAnalytics/GoogleAnalyticsSettings.cs](src/Plugins/Nop.Plugin.Widgets.GoogleAnalytics/GoogleAnalyticsSettings.cs)
- [src/Plugins/Nop.Plugin.Widgets.GoogleAnalytics/Models/ConfigurationModel.cs](src/Plugins/Nop.Plugin.Widgets.GoogleAnalytics/Models/ConfigurationModel.cs)
- [src/Plugins/Nop.Plugin.Widgets.GoogleAnalytics/Nop.Plugin.Widgets.GoogleAnalytics.csproj](src/Plugins/Nop.Plugin.Widgets.GoogleAnalytics/Nop.Plugin.Widgets.GoogleAnalytics.csproj)
- [src/Plugins/Nop.Plugin.Widgets.GoogleAnalytics/Views/Configure.cshtml](src/Plugins/Nop.Plugin.Widgets.GoogleAnalytics/Views/Configure.cshtml)
- [src/Plugins/Nop.Plugin.Widgets.GoogleAnalytics/plugin.json](src/Plugins/Nop.Plugin.Widgets.GoogleAnalytics/plugin.json)
- [src/Presentation/Nop.Web/Areas/Admin/Components/NopCommerceNewsViewComponent.cs](src/Presentation/Nop.Web/Areas/Admin/Components/NopCommerceNewsViewComponent.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/Components/AclDisabledWarning/Default.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/Components/AclDisabledWarning/Default.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/Components/MultistoreDisabledWarning/Default.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/Components/MultistoreDisabledWarning/Default.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/Components/SettingMode/Default.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/Components/SettingMode/Default.cshtml)
- [src/Presentation/Nop.Web/Models/Catalog/CatalogProductsModel.cs](src/Presentation/Nop.Web/Models/Catalog/CatalogProductsModel.cs)

</details>



This page provides a technical reference for the core plugins shipped with nopCommerce. These plugins extend the base functionality across key domains including payments, shipping, taxation, and marketing.

## Payment Plugins

Payment plugins implement the `IPaymentMethod` interface to handle transaction lifecycles, including authorization, capture, and refunds.

### PayPal Commerce
The `Payments.PayPalCommerce` plugin is the primary full-stack payment solution [src/Plugins/Nop.Plugin.Payments.PayPalCommerce/plugin.json:4-10](). It utilizes a manager class, `PayPalCommerceServiceManager`, to orchestrate interactions between nopCommerce services and the PayPal API [src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Services/PayPalCommerceServiceManager.cs:56-95]().

**Key Implementation Details:**
*   **API Integration:** Uses `PayPalCommerceHttpClient` for RESTful communication [src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Services/PayPalCommerceServiceManager.cs:91]().
*   **Checkout Flow:** Supports standard checkout and smart payment buttons.
*   **Order Mapping:** Maps nopCommerce `Order` entities to PayPal API `Order` models [src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Services/PayPalCommerceServiceManager.cs:46-48]().

### Manual and Check/Money Order
*   **Manual (Credit Card):** Allows store owners to collect credit card information for offline processing.
*   **Check / Money Order:** A simple payment method that provides instructions to the customer for offline payment.

### Payment Logic Flow
The following diagram illustrates how the `PayPalCommerceServiceManager` interacts with core services to process a payment.

**Diagram: PayPal Commerce Service Interaction**
```mermaid
graph TD
    subgraph "Nop.Plugin.Payments.PayPalCommerce"
        PCM["PayPalCommercePaymentMethod"]
        PSM["PayPalCommerceServiceManager"]
        PHC["PayPalCommerceHttpClient"]
    end

    subgraph "Nop.Services"
        OPS["IOrderProcessingService"]
        OTS["IOrderTotalCalculationService"]
        PCS["IPriceCalculationService"]
    end

    PCM --> PSM
    PSM --> PHC
    PSM --> OPS
    PSM --> OTS
    PSM --> PCS
    PHC -- "REST API Call" --> PayPal["PayPal API Endpoint"]
```
**Sources:** [src/Plugins/Nop.Plugin.Payments.PayPalCommerce/PayPalCommercePaymentMethod.cs](), [src/Plugins/Nop.Plugin.Payments.PayPalCommerce/Services/PayPalCommerceServiceManager.cs:100-135]()

---

## Shipping Plugins

Shipping plugins implement `IShippingRateComputationMethod` to calculate costs and provide tracking.

### UPS (United Parcel Service)
The `Shipping.UPS` plugin calculates real-time rates based on package dimensions and weight [src/Plugins/Nop.Plugin.Shipping.UPS/plugin.json:4-10]().

*   **Rate Calculation:** The `UPSComputationMethod.GetShippingOptionsAsync` method delegates the request to `UPSService.GetRatesAsync` [src/Plugins/Nop.Plugin.Shipping.UPS/UPSComputationMethod.cs:51-62]().
*   **Tracking:** Implements `GetShipmentTrackerAsync` which returns a `UPSShipmentTracker` [src/Plugins/Nop.Plugin.Shipping.UPS/UPSComputationMethod.cs:84-87]().
*   **Configuration:** Includes settings for `PackingType` (Dimensions, Volume, or One Item Per Package) and `CustomerClassification` [src/Plugins/Nop.Plugin.Shipping.UPS/UPSComputationMethod.cs:104-116]().

### Manual (Fixed or By Weight)
The `Shipping.FixedByWeightByTotal` plugin provides a flexible manual calculation engine [src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/plugin.json:4-10](). It allows store owners to define rates based on:
1.  Fixed fees per shipping method.
2.  Weight ranges and order totals [src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/Services/ShippingByWeightByTotalService.cs]().

**Sources:** [src/Plugins/Nop.Plugin.Shipping.UPS/UPSComputationMethod.cs:15-37](), [src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/plugin.json:1-11]()

---

## Tax Plugins

Tax providers implement `ITaxProvider` to determine the tax rate applicable to an order.

### Avalara
The `Tax.Avalara` plugin integrates with the AvaTax cloud-based service [src/Plugins/Nop.Plugin.Tax.Avalara/plugin.json:4-10]().
*   **Implementation:** The `AvalaraTaxProvider` class manages the connection to Avalara's API via `AvalaraTaxManager`.
*   **Data Flow:** When a tax calculation is required, the provider sends the address and line items to Avalara and receives a calculated tax total.

### Fixed or By Country/State
The `Tax.FixedOrByCountryStateZip` plugin allows manual configuration of tax rates in the administration panel [src/Plugins/Nop.Plugin.Tax.FixedOrByCountryStateZip/FixedOrByCountryStateZipTaxProvider.cs](). It matches the customer's shipping address against defined rules to apply the correct percentage.

**Sources:** [src/Plugins/Nop.Plugin.Tax.Avalara/plugin.json:1-11](), [src/Plugins/Nop.Plugin.Tax.FixedOrByCountryStateZip/plugin.json:1-11]()

---

## Widget Plugins

Widgets inject HTML or scripts into predefined "Widget Zones" in the public store.

### Google Analytics
The `Widgets.GoogleAnalytics` plugin tracks visitor behavior and e-commerce conversions [src/Plugins/Nop.Plugin.Widgets.GoogleAnalytics/plugin.json:4-10]().
*   **Controller:** `WidgetsGoogleAnalyticsController` handles administrative settings like `GoogleId` and `TrackingScript` [src/Plugins/Nop.Plugin.Widgets.GoogleAnalytics/Controllers/WidgetsGoogleAnalyticsController.cs:50-80]().
*   **View Component:** `WidgetsGoogleAnalyticsViewComponent` renders the JavaScript snippet into the `head` or `body` zones.

### Facebook Pixel
The `Widgets.FacebookPixel` plugin tracks visitor activity for Facebook advertising [src/Plugins/Nop.Plugin.Widgets.FacebookPixel/plugin.json:4-10]().
*   **Service Logic:** `FacebookPixelService` prepares tracking scripts by checking if the plugin is active for the current store and customer [src/Plugins/Nop.Plugin.Widgets.FacebookPixel/Services/FacebookPixelService.cs:165-170]().
*   **Event Tracking:** It constructs scripts for `PageView`, `TrackedEvents`, and `UserProperties` [src/Plugins/Nop.Plugin.Widgets.FacebookPixel/Services/FacebookPixelService.cs:180-186]().

**Diagram: Widget Execution Lifecycle**
```mermaid
sequenceDiagram
    participant P as Public Store View
    participant WPM as IWidgetPluginManager
    participant FPW as FacebookPixelService
    participant C as Controller/ViewComponent

    P->>WPM: GetActiveWidgetsAsync(WidgetZone)
    WPM->>FPW: PluginActiveAsync()
    FPW-->>WPM: True
    WPM->>C: Invoke ViewComponent
    C->>FPW: PrepareScriptsAsync(configurations)
    FPW-->>C: JS Script String
    C-->>P: Render Script to HTML
```
**Sources:** [src/Plugins/Nop.Plugin.Widgets.FacebookPixel/Services/FacebookPixelService.cs:130-156](), [src/Plugins/Nop.Plugin.Widgets.GoogleAnalytics/Controllers/WidgetsGoogleAnalyticsController.cs:17-45]()

---

## Miscellaneous Plugins

### Request for Quote (RFQ)
The `Misc.RFQ` plugin allows customers to request price quotes for products instead of direct purchase [src/Plugins/Nop.Plugin.Misc.RFQ/plugin.json:3-4]().
*   **Customer Interaction:** Handled by `RfqCustomerController` [src/Plugins/Nop.Plugin.Misc.RFQ/Controllers/RfqCustomerController.cs]().
*   **System Integration:** `RfqPlugin` manages the lifecycle and widget zone injections for the "Add to Quote" buttons [src/Plugins/Nop.Plugin.Misc.RFQ/RfqPlugin.cs]().

### Marketing and Automation
*   **Brevo (formerly Sendinblue):** Handles email marketing synchronization and transactional emails [src/Plugins/Nop.Plugin.Misc.Brevo/plugin.json:4-5](). Uses `BrevoManager` for API communication [src/Plugins/Nop.Plugin.Misc.Brevo/Services/BrevoManager.cs]().
*   **Omnisend:** Provides marketing automation and email/SMS integration.
*   **Zettle:** Integrates with PayPal Zettle for Point of Sale (POS) synchronization.

### Pickup in Store
The `Pickup.PickupInStore` plugin allows customers to select a physical location for order retrieval [src/Plugins/Nop.Plugin.Pickup.PickupInStore/plugin.json:3-4]().
*   **Configuration:** Managed via `PickupInStoreController`, allowing the creation of `StorePickupPointModel` entries [src/Plugins/Nop.Plugin.Pickup.PickupInStore/Controllers/PickupInStoreController.cs](), [src/Plugins/Nop.Plugin.Pickup.PickupInStore/Models/StorePickupPointModel.cs]().
*   **Provider:** `PickupInStoreProvider` implements `IPickupPointProvider` to return available locations during checkout [src/Plugins/Nop.Plugin.Pickup.PickupInStore/PickupInStoreProvider.cs]().

**Sources:** [src/Plugins/Nop.Plugin.Misc.RFQ/plugin.json:1-11](), [src/Plugins/Nop.Plugin.Pickup.PickupInStore/plugin.json:1-11](), [src/Plugins/Nop.Plugin.Misc.Brevo/plugin.json:1-11]()

---

# Page: Data Layer and Migrations

# Data Layer and Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Libraries/Nop.Data/Configuration/DataConfig.cs](src/Libraries/Nop.Data/Configuration/DataConfig.cs)
- [src/Libraries/Nop.Data/DataProviderManager.cs](src/Libraries/Nop.Data/DataProviderManager.cs)
- [src/Libraries/Nop.Data/DataProviderType.cs](src/Libraries/Nop.Data/DataProviderType.cs)
- [src/Libraries/Nop.Data/DataProviders/BaseDataProvider.cs](src/Libraries/Nop.Data/DataProviders/BaseDataProvider.cs)
- [src/Libraries/Nop.Data/DataProviders/MsSqlDataProvider.cs](src/Libraries/Nop.Data/DataProviders/MsSqlDataProvider.cs)
- [src/Libraries/Nop.Data/DataProviders/MySqlDataProvider.cs](src/Libraries/Nop.Data/DataProviders/MySqlDataProvider.cs)
- [src/Libraries/Nop.Data/DataProviders/PostgreSqlDataProvider.cs](src/Libraries/Nop.Data/DataProviders/PostgreSqlDataProvider.cs)
- [src/Libraries/Nop.Data/DataSettingsManager.cs](src/Libraries/Nop.Data/DataSettingsManager.cs)
- [src/Libraries/Nop.Data/EntityRepository.cs](src/Libraries/Nop.Data/EntityRepository.cs)
- [src/Libraries/Nop.Data/Extensions/MigrationRunnerBuilderExtensions.cs](src/Libraries/Nop.Data/Extensions/MigrationRunnerBuilderExtensions.cs)
- [src/Libraries/Nop.Data/INopDataProvider.cs](src/Libraries/Nop.Data/INopDataProvider.cs)
- [src/Libraries/Nop.Data/IRepository.cs](src/Libraries/Nop.Data/IRepository.cs)
- [src/Libraries/Nop.Data/Migrations/IMigrationManager.cs](src/Libraries/Nop.Data/Migrations/IMigrationManager.cs)
- [src/Libraries/Nop.Data/Migrations/MigrationManager.cs](src/Libraries/Nop.Data/Migrations/MigrationManager.cs)
- [src/Libraries/Nop.Data/Migrations/MigrationVersionInfo.cs](src/Libraries/Nop.Data/Migrations/MigrationVersionInfo.cs)
- [src/Libraries/Nop.Data/NopDbStartup.cs](src/Libraries/Nop.Data/NopDbStartup.cs)
- [src/Libraries/Nop.Services/Installation/NopInstallationDefaults.cs](src/Libraries/Nop.Services/Installation/NopInstallationDefaults.cs)
- [src/Libraries/Nop.Services/Plugins/BasePlugin.cs](src/Libraries/Nop.Services/Plugins/BasePlugin.cs)
- [src/Libraries/Nop.Services/Plugins/IPlugin.cs](src/Libraries/Nop.Services/Plugins/IPlugin.cs)
- [src/Libraries/Nop.Services/Plugins/IPluginService.cs](src/Libraries/Nop.Services/Plugins/IPluginService.cs)
- [src/Libraries/Nop.Services/Plugins/IPluginsInfo.cs](src/Libraries/Nop.Services/Plugins/IPluginsInfo.cs)
- [src/Libraries/Nop.Services/Plugins/PluginDescriptor.cs](src/Libraries/Nop.Services/Plugins/PluginDescriptor.cs)
- [src/Libraries/Nop.Services/Plugins/PluginDescriptorBaseInfo.cs](src/Libraries/Nop.Services/Plugins/PluginDescriptorBaseInfo.cs)
- [src/Libraries/Nop.Services/Plugins/PluginIncompatibleType.cs](src/Libraries/Nop.Services/Plugins/PluginIncompatibleType.cs)
- [src/Libraries/Nop.Services/Plugins/PluginLoadedAssemblyInfo.cs](src/Libraries/Nop.Services/Plugins/PluginLoadedAssemblyInfo.cs)
- [src/Libraries/Nop.Services/Plugins/PluginService.cs](src/Libraries/Nop.Services/Plugins/PluginService.cs)
- [src/Libraries/Nop.Services/Plugins/PluginsInfo.cs](src/Libraries/Nop.Services/Plugins/PluginsInfo.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ApplicationPartManagerExtensions.cs](src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ApplicationPartManagerExtensions.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo500/AppSettingsMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo500/AppSettingsMigration.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/CommonController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/CommonController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Common/MaintenanceModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Common/MaintenanceModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Settings/DataConfigModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Settings/DataConfigModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Common/Maintenance.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Common/Maintenance.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Common/_Maintenance.DBBackups.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Common/_Maintenance.DBBackups.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Common/_Maintenance.ReindexDatabaseTables.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Common/_Maintenance.ReindexDatabaseTables.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Common/_Maintenance.ShrinkDatabase.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Common/_Maintenance.ShrinkDatabase.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Setting/_AppSettings.Data.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Setting/_AppSettings.Data.cshtml)
- [src/Tests/Nop.Tests/SqLiteNopDataProvider.cs](src/Tests/Nop.Tests/SqLiteNopDataProvider.cs)

</details>



The nopCommerce data layer provides a database-agnostic abstraction for data persistence, leveraging the **linq2db** ORM and the **FluentMigrator** framework for schema versioning. It is designed to support multiple relational database engines while maintaining a consistent interface for business logic services.

## Architecture Overview

The data layer is centered around the `INopDataProvider` interface and the generic `IRepository<T>` pattern. By decoupling the business logic from specific SQL dialects, nopCommerce supports **MS SQL Server**, **MySQL**, and **PostgreSQL** out of the box.

### Data Layer Components

| Component | Responsibility | File Reference |
| :--- | :--- | :--- |
| `INopDataProvider` | Abstract interface for database-specific operations (CRUD, backups, schema checks). | [src/Libraries/Nop.Data/INopDataProvider.cs:10-11]() |
| `BaseDataProvider` | Common logic for bulk operations and connection management. | [src/Libraries/Nop.Data/DataProviders/BaseDataProvider.cs:17-18]() |
| `EntityRepository<T>` | The primary implementation of the Repository pattern used by services. | [src/Libraries/Nop.Data/EntityRepository.cs:15-16]() |
| `DataSettingsManager` | Manages database connection strings and configuration settings. | [src/Libraries/Nop.Data/DataSettingsManager.cs]() |
| `NopDbStartup` | Configures FluentMigrator and data services during application bootstrap. | [src/Libraries/Nop.Data/NopDbStartup.cs:22-23]() |

### Data Flow and Abstraction

The following diagram illustrates how the application bridges high-level service requests to database-specific executions.

**Data Access Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Srv["Business Services"]
        Repo["Data Repository"]
        Prov["Database Provider"]
    end

    subgraph "Code Entity Space"
        Srv -->|"calls"| IRepo["IRepository&lt;TEntity&gt;"]
        IRepo -->|"implemented by"| EntRepo["EntityRepository&lt;T&gt;"]
        EntRepo -->|"uses"| INopDP["INopDataProvider"]
        
        INopDP -->|"implemented by"| MSSQL["MsSqlNopDataProvider"]
        INopDP -->|"implemented by"| MySQL["MySqlNopDataProvider"]
        INopDP -->|"implemented by"| PSQL["PostgreSqlNopDataProvider"]
        
        EntRepo -.->|"LINQ queries"| L2DB["linq2db ORM"]
    end
```
Sources: [src/Libraries/Nop.Data/IRepository.cs:12-13](), [src/Libraries/Nop.Data/EntityRepository.cs:20-23](), [src/Libraries/Nop.Data/INopDataProvider.cs:10-11](), [src/Libraries/Nop.Data/DataProviders/MsSqlDataProvider.cs:16-17]()

## Repository Pattern and Data Providers

The repository pattern serves as the standard gateway for all data operations within `Nop.Services`. It handles entity lifecycle events (inserting, updating, deleting) and provides an `IQueryable` interface for complex data retrieval. 

The `INopDataProvider` implementation for each database engine handles low-level details such as identity management (e.g., `IDENT_CURRENT` in SQL Server vs `AUTO_INCREMENT` in MySQL) and database-specific features like "NoLock" hints.

For details, see [Repository Pattern and Data Providers](#7.1).

Sources: [src/Libraries/Nop.Data/EntityRepository.cs:123-146](), [src/Libraries/Nop.Data/DataProviders/MsSqlDataProvider.cs:145-152](), [src/Libraries/Nop.Data/DataProviders/MySqlDataProvider.cs:170-173]()

## Migration System

nopCommerce uses a versioned migration system powered by **FluentMigrator**. This allows the application to automatically create the database schema during installation and update it during version upgrades without requiring manual SQL scripts.

The `MigrationManager` is responsible for discovering migrations across different assemblies (including plugins) and applying them in the correct order. Migrations are categorized into schema migrations (tables, indexes) and data migrations (initial records, settings).

**Migration Pipeline**
```mermaid
graph LR
    subgraph "Discovery"
        Start["NopDbStartup"] -->|"resolves"| MM["IMigrationManager"]
        MM -->|"scans"| Assm["Assemblies"]
    end

    subgraph "Execution"
        Assm -->|"finds"| Mig["MigrationBase Classes"]
        Mig -->|"filters by"| Attr["NopMigrationAttribute"]
        Attr -->|"executes"| FM["FluentMigrator Runner"]
        FM -->|"updates"| DB["Target Database"]
    end
```
Sources: [src/Libraries/Nop.Data/NopDbStartup.cs:32-52](), [src/Libraries/Nop.Data/Migrations/MigrationManager.cs:99-105](), [src/Libraries/Nop.Data/Migrations/MigrationManager.cs:61-84]()

### Maintenance and Operations
Beyond standard CRUD, the data layer provides maintenance capabilities via `IMaintenanceService` and the `CommonController` in the Admin panel. These operations include:
*   **Database Backups:** Provider-specific implementations (e.g., `BACKUP DATABASE` for SQL Server).
*   **Index Reindexing:** Optimizing database performance.
*   **Shrinking:** Reclaiming unused space.
*   **Data Cleanup:** Deleting guest customers or abandoned carts.

For details, see [Migration System](#7.2).

Sources: [src/Presentation/Nop.Web/Areas/Admin/Controllers/CommonController.cs:117-123](), [src/Libraries/Nop.Data/DataProviders/MsSqlDataProvider.cs:195-201](), [src/Presentation/Nop.Web/Areas/Admin/Views/Common/Maintenance.cshtml:60-82]()

---

# Page: Repository Pattern and Data Providers

# Repository Pattern and Data Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Libraries/Nop.Data/Configuration/DataConfig.cs](src/Libraries/Nop.Data/Configuration/DataConfig.cs)
- [src/Libraries/Nop.Data/DataProviders/BaseDataProvider.cs](src/Libraries/Nop.Data/DataProviders/BaseDataProvider.cs)
- [src/Libraries/Nop.Data/DataProviders/LinqToDb/LinqToDBPostgreSQLDataProvider.cs](src/Libraries/Nop.Data/DataProviders/LinqToDb/LinqToDBPostgreSQLDataProvider.cs)
- [src/Libraries/Nop.Data/DataProviders/MsSqlDataProvider.cs](src/Libraries/Nop.Data/DataProviders/MsSqlDataProvider.cs)
- [src/Libraries/Nop.Data/DataProviders/MySqlDataProvider.cs](src/Libraries/Nop.Data/DataProviders/MySqlDataProvider.cs)
- [src/Libraries/Nop.Data/DataProviders/PostgreSqlDataProvider.cs](src/Libraries/Nop.Data/DataProviders/PostgreSqlDataProvider.cs)
- [src/Libraries/Nop.Data/DataSettingsManager.cs](src/Libraries/Nop.Data/DataSettingsManager.cs)
- [src/Libraries/Nop.Data/EntityRepository.cs](src/Libraries/Nop.Data/EntityRepository.cs)
- [src/Libraries/Nop.Data/Extensions/IndexOptionsSyntaxExtensions.cs](src/Libraries/Nop.Data/Extensions/IndexOptionsSyntaxExtensions.cs)
- [src/Libraries/Nop.Data/INopDataProvider.cs](src/Libraries/Nop.Data/INopDataProvider.cs)
- [src/Libraries/Nop.Data/IRepository.cs](src/Libraries/Nop.Data/IRepository.cs)
- [src/Libraries/Nop.Data/Mapping/Builders/Topics/TopicBuilder.cs](src/Libraries/Nop.Data/Mapping/Builders/Topics/TopicBuilder.cs)
- [src/Libraries/Nop.Data/Mapping/FluentMigratorMetadataReader.cs](src/Libraries/Nop.Data/Mapping/FluentMigratorMetadataReader.cs)
- [src/Libraries/Nop.Data/Migrations/Installation/Indexes.cs](src/Libraries/Nop.Data/Migrations/Installation/Indexes.cs)
- [src/Libraries/Nop.Data/Migrations/NopColumnsConvention.cs](src/Libraries/Nop.Data/Migrations/NopColumnsConvention.cs)
- [src/Libraries/Nop.Data/Migrations/NopGeneratorAccessor.cs](src/Libraries/Nop.Data/Migrations/NopGeneratorAccessor.cs)
- [src/Libraries/Nop.Data/Migrations/NopProcessorAccessor.cs](src/Libraries/Nop.Data/Migrations/NopProcessorAccessor.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo470/AddIndexesMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo470/AddIndexesMigration.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo480/AddIndexesMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo480/AddIndexesMigration.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo490/AddIndexesMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo490/AddIndexesMigration.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo500/AppSettingsMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo500/AppSettingsMigration.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/CommonController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/CommonController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Common/MaintenanceModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Common/MaintenanceModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Settings/DataConfigModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Settings/DataConfigModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Common/Maintenance.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Common/Maintenance.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Common/_Maintenance.DBBackups.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Common/_Maintenance.DBBackups.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Common/_Maintenance.ReindexDatabaseTables.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Common/_Maintenance.ReindexDatabaseTables.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Common/_Maintenance.ShrinkDatabase.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Common/_Maintenance.ShrinkDatabase.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Setting/_AppSettings.Data.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Setting/_AppSettings.Data.cshtml)
- [src/Tests/Nop.Tests/SqLiteNopDataProvider.cs](src/Tests/Nop.Tests/SqLiteNopDataProvider.cs)

</details>



This page describes the data access layer in nopCommerce, which utilizes the **Repository Pattern** to abstract data operations and **Data Providers** to support multiple database engines. The system leverages **linq2db** as the primary ORM for high-performance data access and **FluentMigrator** for schema management.

## Data Access Architecture

The architecture separates business logic from data storage through the `IRepository<T>` interface. Implementation details for specific database engines (SQL Server, MySQL, PostgreSQL) are encapsulated within `INopDataProvider` implementations.

### Component Relationship
The following diagram illustrates how services interact with the repository and how the repository utilizes data providers to communicate with various database engines.

**Data Flow: Service to Database**
```mermaid
graph TD
    subgraph "Service Layer"
        [ProductService] --> IRepository["IRepository&lt;Product&gt;"]
    end

    subgraph "Data Layer"
        IRepository -- "uses" --> EntityRepository["EntityRepository&lt;T&gt;"]
        EntityRepository -- "requests data" --> INopDataProvider
        
        subgraph "Providers"
            INopDataProvider -- "implements" --> MsSqlNopDataProvider["MsSqlNopDataProvider"]
            INopDataProvider -- "implements" --> MySqlNopDataProvider["MySqlNopDataProvider"]
            INopDataProvider -- "implements" --> PostgreSqlDataProvider["PostgreSqlDataProvider"]
        end
    end

    subgraph "ORM & DB"
        MsSqlNopDataProvider -- "linq2db" --> MSSQL["SQL Server"]
        MySqlNopDataProvider -- "linq2db" --> MySQL["MySQL"]
        PostgreSqlDataProvider -- "linq2db" --> PostgreSQL["PostgreSQL"]
    end
```
**Sources:** [src/Libraries/Nop.Data/IRepository.cs:1-10](), [src/Libraries/Nop.Data/EntityRepository.cs:15-25](), [src/Libraries/Nop.Data/INopDataProvider.cs:10-15]()

---

## Repository Pattern Implementation

The `IRepository<T>` interface defines the standard CRUD operations. The default implementation, `EntityRepository<T>`, handles caching and event publishing.

### Key Features of EntityRepository
- **Asynchronous Operations**: Nearly all methods are asynchronous (e.g., `GetByIdAsync`, `InsertAsync`).
- **Integrated Caching**: Methods like `GetByIdAsync` accept a cache key selector to automatically handle result caching using `IStaticCacheManager` [src/Libraries/Nop.Data/EntityRepository.cs:123-146]().
- **Soft Delete Support**: The repository automatically filters out entities implementing `ISoftDeletedEntity` where `Deleted` is true, unless explicitly requested otherwise [src/Libraries/Nop.Data/EntityRepository.cs:97-106]().
- **Event Publishing**: CRUD operations trigger events (e.g., `EntityInsertedEvent<T>`) via `IEventPublisher` to allow other modules to react to data changes [src/Libraries/Nop.Data/EntityRepository.cs:19-20]().

### Repository Data Flow
This diagram maps the code entities involved when a service requests an entity by ID.

**Logic Flow: Entity Retrieval**
```mermaid
sequenceDiagram
    participant S as ProductService
    participant R as EntityRepository&lt;Product&gt;
    participant C as IStaticCacheManager
    participant P as INopDataProvider

    S->>R: GetByIdAsync(id)
    R->>C: GetAsync(cacheKey)
    alt Cache Miss
        C->>R: (callback)
        R->>P: GetTable&lt;Product&gt;()
        P->>R: IQueryable&lt;Product&gt;
        R->>R: FirstOrDefaultAsync(p => p.Id == id)
        R-->>C: Return Entity
    end
    C->>S: Return Entity
```
**Sources:** [src/Libraries/Nop.Data/EntityRepository.cs:123-146](), [src/Libraries/Nop.Data/INopDataProvider.cs:180-185]()

---

## Data Providers and linq2db

The `INopDataProvider` interface abstracts database-specific logic. The base implementation, `BaseDataProvider`, provides shared utilities for linq2db configuration and connection management.

### Supported Databases
| Provider | Implementation Class | Database Engine |
| :--- | :--- | :--- |
| **SQL Server** | `MsSqlNopDataProvider` | Microsoft SQL Server |
| **MySQL** | `MySqlNopDataProvider` | MySQL / MariaDB |
| **PostgreSQL** | `PostgreSqlDataProvider` | PostgreSQL |
| **SQLite** | `SqLiteNopDataProvider` | SQLite (Primarily for Testing) |

### Key Functions in Providers
- **`GetTable<T>()`**: Returns a linq2db `ITable<T>` which is the entry point for LINQ queries [src/Libraries/Nop.Data/DataProviders/BaseDataProvider.cs:208-211]().
- **`InsertEntity<T>()`**: Handles identity generation and record insertion [src/Libraries/Nop.Data/INopDataProvider.cs:55]().
- **`BulkInsertEntities<T>()`**: High-performance insertion for large datasets using linq2db's `BulkCopy` [src/Libraries/Nop.Data/DataProviders/PostgreSqlDataProvider.cs:103-107]().
- **`CreateDatabase()`**: Executed during installation to provision the schema [src/Libraries/Nop.Data/INopDataProvider.cs:18]().

**Sources:** [src/Libraries/Nop.Data/DataProviders/BaseDataProvider.cs:17-18](), [src/Libraries/Nop.Data/DataProviders/MsSqlDataProvider.cs:16-17](), [src/Libraries/Nop.Data/DataProviders/MySqlDataProvider.cs:15-16](), [src/Libraries/Nop.Data/DataProviders/PostgreSqlDataProvider.cs:15-16](), [src/Tests/Nop.Tests/SqLiteNopDataProvider.cs:19-20]()

---

## Data Settings Management

The `DataSettingsManager` is responsible for loading and saving database connection configurations. These settings are stored in `appsettings.json` under the `DataConfig` section.

### DataConfig Structure
The `DataConfig` class contains critical connectivity parameters:
- `ConnectionString`: The full connection string.
- `DataProvider`: Enum indicating the provider type (SqlServer, MySql, PostgreSql).
- `SQLCommandTimeout`: Timeout for database commands.

### Loading Logic
The `LoadSettings` method handles backward compatibility by checking for old `Settings.txt` or `dataSettings.json` files, migrating them to the modern `appsettings.json` format if found [src/Libraries/Nop.Data/DataSettingsManager.cs:100-128]().

**Sources:** [src/Libraries/Nop.Data/DataSettingsManager.cs:13-20](), [src/Libraries/Nop.Data/Configuration/DataConfig.cs:1-10]()

---

## Database Maintenance Operations

Administrative maintenance tasks are exposed via the `IMaintenanceService` and managed in the `CommonController` of the Admin area.

### Common Maintenance Tasks
- **Re-indexing**: Rebuilds database indexes to improve performance. Supported specifically in `MsSqlNopDataProvider` [src/Libraries/Nop.Data/DataProviders/MsSqlDataProvider.cs:228-232]().
- **Shrinking**: Reduces the physical size of the database file [src/Presentation/Nop.Web/Areas/Admin/Controllers/CommonController.cs:117-123]().
- **Backups**: Providers like `MsSqlNopDataProvider` implement `BackupDatabaseAsync` to generate `.bak` files [src/Libraries/Nop.Data/DataProviders/MsSqlDataProvider.cs:195-201]().
- **Cleanup**: Deleting guest customers, abandoned carts, and expired exported files [src/Presentation/Nop.Web/Areas/Admin/Controllers/CommonController.cs:128-173]().

### Maintenance Execution Flow
```mermaid
graph LR
    subgraph "Admin UI"
        UI["Maintenance.cshtml"] -- "POST" --> Ctrl["CommonController"]
    end
    
    subgraph "Logic"
        Ctrl -- "calls" --> MaintSvc["IMaintenanceService"]
        Ctrl -- "calls" --> DataProv["INopDataProvider"]
    end
    
    subgraph "Database"
        DataProv -- "SQL Command" --> DB["Target Database"]
    end
```
**Sources:** [src/Presentation/Nop.Web/Areas/Admin/Controllers/CommonController.cs:117-123](), [src/Presentation/Nop.Web/Areas/Admin/Views/Common/Maintenance.cshtml:53-60](), [src/Libraries/Nop.Data/DataProviders/MsSqlDataProvider.cs:195-201]()

---

## Schema Mapping via FluentMigrator

nopCommerce uses a hybrid approach where **linq2db** handles DML (Data Manipulation Language) and **FluentMigrator** handles DDL (Data Definition Language). 

The `FluentMigratorMetadataReader` bridges these two by allowing linq2db to understand the schema defined by FluentMigrator migrations. It maps `BaseEntity` properties to table columns using the `NopMappingSchema` [src/Libraries/Nop.Data/Mapping/FluentMigratorMetadataReader.cs:62-78]().

**Sources:** [src/Libraries/Nop.Data/Mapping/FluentMigratorMetadataReader.cs:14-15](), [src/Libraries/Nop.Data/Mapping/NopMappingSchema.cs:1-10]()

---

# Page: Migration System

# Migration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Libraries/Nop.Core/Domain/Catalog/CatalogSettings.cs](src/Libraries/Nop.Core/Domain/Catalog/CatalogSettings.cs)
- [src/Libraries/Nop.Core/Domain/Catalog/ProductAttributeCombination.cs](src/Libraries/Nop.Core/Domain/Catalog/ProductAttributeCombination.cs)
- [src/Libraries/Nop.Core/Domain/Catalog/ProductAttributeValue.cs](src/Libraries/Nop.Core/Domain/Catalog/ProductAttributeValue.cs)
- [src/Libraries/Nop.Core/Domain/Messages/EmailAccount.cs](src/Libraries/Nop.Core/Domain/Messages/EmailAccount.cs)
- [src/Libraries/Nop.Core/Domain/Messages/MessageTemplate.cs](src/Libraries/Nop.Core/Domain/Messages/MessageTemplate.cs)
- [src/Libraries/Nop.Core/Domain/Security/SecuritySettings.cs](src/Libraries/Nop.Core/Domain/Security/SecuritySettings.cs)
- [src/Libraries/Nop.Data/DataProviderManager.cs](src/Libraries/Nop.Data/DataProviderManager.cs)
- [src/Libraries/Nop.Data/DataProviderType.cs](src/Libraries/Nop.Data/DataProviderType.cs)
- [src/Libraries/Nop.Data/Extensions/FluentMigratorExtensions.cs](src/Libraries/Nop.Data/Extensions/FluentMigratorExtensions.cs)
- [src/Libraries/Nop.Data/Extensions/MigrationRunnerBuilderExtensions.cs](src/Libraries/Nop.Data/Extensions/MigrationRunnerBuilderExtensions.cs)
- [src/Libraries/Nop.Data/Migrations/IMigrationManager.cs](src/Libraries/Nop.Data/Migrations/IMigrationManager.cs)
- [src/Libraries/Nop.Data/Migrations/Installation/SchemaMigration.cs](src/Libraries/Nop.Data/Migrations/Installation/SchemaMigration.cs)
- [src/Libraries/Nop.Data/Migrations/MigrationManager.cs](src/Libraries/Nop.Data/Migrations/MigrationManager.cs)
- [src/Libraries/Nop.Data/Migrations/MigrationVersionInfo.cs](src/Libraries/Nop.Data/Migrations/MigrationVersionInfo.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo440/DataMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo440/DataMigration.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo440/SpecificationAttributeGroupingMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo440/SpecificationAttributeGroupingMigration.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo450/DataMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo450/DataMigration.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo460/DataMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo460/DataMigration.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo460/MySqlDateTimeWithPrecisionMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo460/MySqlDateTimeWithPrecisionMigration.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo460/SchemaMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo460/SchemaMigration.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo460/StoreMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo460/StoreMigration.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo460/VideoMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo460/VideoMigration.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo470/DataMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo470/DataMigration.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo470/SchemaMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo470/SchemaMigration.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo480/DataMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo480/DataMigration.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo480/SchemaMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo480/SchemaMigration.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo490/DataMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo490/DataMigration.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo490/FilterLevelMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo490/FilterLevelMigration.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo490/MultipleWishlistMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo490/MultipleWishlistMigration.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo490/NewsLetterSubscriptionMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo490/NewsLetterSubscriptionMigration.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo490/SchemaMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo490/SchemaMigration.cs)
- [src/Libraries/Nop.Data/NopDbStartup.cs](src/Libraries/Nop.Data/NopDbStartup.cs)
- [src/Libraries/Nop.Services/Installation/InstallationService.cs](src/Libraries/Nop.Services/Installation/InstallationService.cs)
- [src/Libraries/Nop.Services/Installation/NopInstallationDefaults.cs](src/Libraries/Nop.Services/Installation/NopInstallationDefaults.cs)
- [src/Libraries/Nop.Services/Plugins/BasePlugin.cs](src/Libraries/Nop.Services/Plugins/BasePlugin.cs)
- [src/Libraries/Nop.Services/Plugins/IPlugin.cs](src/Libraries/Nop.Services/Plugins/IPlugin.cs)
- [src/Libraries/Nop.Services/Plugins/IPluginService.cs](src/Libraries/Nop.Services/Plugins/IPluginService.cs)
- [src/Libraries/Nop.Services/Plugins/IPluginsInfo.cs](src/Libraries/Nop.Services/Plugins/IPluginsInfo.cs)
- [src/Libraries/Nop.Services/Plugins/PluginDescriptor.cs](src/Libraries/Nop.Services/Plugins/PluginDescriptor.cs)
- [src/Libraries/Nop.Services/Plugins/PluginDescriptorBaseInfo.cs](src/Libraries/Nop.Services/Plugins/PluginDescriptorBaseInfo.cs)
- [src/Libraries/Nop.Services/Plugins/PluginIncompatibleType.cs](src/Libraries/Nop.Services/Plugins/PluginIncompatibleType.cs)
- [src/Libraries/Nop.Services/Plugins/PluginLoadedAssemblyInfo.cs](src/Libraries/Nop.Services/Plugins/PluginLoadedAssemblyInfo.cs)
- [src/Libraries/Nop.Services/Plugins/PluginService.cs](src/Libraries/Nop.Services/Plugins/PluginService.cs)
- [src/Libraries/Nop.Services/Plugins/PluginsInfo.cs](src/Libraries/Nop.Services/Plugins/PluginsInfo.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ApplicationPartManagerExtensions.cs](src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ApplicationPartManagerExtensions.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo440/LocalizationMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo440/LocalizationMigration.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo440/SettingMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo440/SettingMigration.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo450/LocalizationMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo450/LocalizationMigration.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo450/SettingMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo450/SettingMigration.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo460/LocalizationMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo460/LocalizationMigration.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo460/SettingMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo460/SettingMigration.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo470/LocalizationMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo470/LocalizationMigration.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo470/SettingMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo470/SettingMigration.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo480/LocalizationMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo480/LocalizationMigration.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo480/SettingMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo480/SettingMigration.cs)
- [src/Presentation/Nop.Web/App_Data/Localization/defaultResources.nopres.xml](src/Presentation/Nop.Web/App_Data/Localization/defaultResources.nopres.xml)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/SettingController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/SettingController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/SettingModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/SettingModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Infrastructure/Mapper/AdminMapperConfiguration.cs](src/Presentation/Nop.Web/Areas/Admin/Infrastructure/Mapper/AdminMapperConfiguration.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Catalog/ProductAttributeCombinationModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Catalog/ProductAttributeCombinationModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Settings/CatalogSettingsModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Settings/CatalogSettingsModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdateProductAttributeCombination.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Product/_CreateOrUpdateProductAttributeCombination.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Setting/Catalog.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Setting/Catalog.cshtml)
- [upgradescripts/1.90-2.00/Readme.txt](upgradescripts/1.90-2.00/Readme.txt)
- [upgradescripts/1.90-2.00/upgrade.sql](upgradescripts/1.90-2.00/upgrade.sql)

</details>



The nopCommerce migration system is a robust, version-controlled pipeline used to manage database schema changes, data seeding, and localization updates. Built upon the **FluentMigrator** framework, it provides a provider-agnostic way to handle database transitions across different versions of the software and across different database engines (SQL Server, MySQL, PostgreSQL).

## Architecture Overview

The system is centered around the `MigrationManager`, which orchestrates the discovery and execution of migrations. Migrations are categorized by their purpose (Schema, Data, Localization, or Settings) and targeted version.

### Key Components

*   **MigrationManager**: The primary service responsible for applying migrations in the correct order [src/Libraries/Nop.Data/Migrations/MigrationManager.cs:17-19]().
*   **NopUpdateMigrationAttribute**: A custom attribute used to decorate migration classes with metadata such as the version and migration type [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo440/LocalizationMigration.cs:8-8]().
*   **NopDbStartup**: Configures FluentMigrator during the application bootstrap process and triggers initial schema migrations [src/Libraries/Nop.Data/NopDbStartup.cs:22-23]().
*   **MigrationBase**: The base class for all migrations in nopCommerce, providing access to nopCommerce-specific extensions [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo440/LocalizationMigration.cs:9-10]().

### Data Flow: Migration Execution
This diagram illustrates how `NopDbStartup` initializes the migration runner and how `MigrationManager` processes migrations.

```mermaid
graph TD
    subgraph "Startup Phase"
        A["NopDbStartup.ConfigureServices"] --> B["AddFluentMigratorCore"]
        B --> C["Scan Assemblies for MigrationBase"]
        C --> D["ApplyUpSchemaMigrations"]
    end

    subgraph "Migration Processing"
        D --> E["MigrationManager.ApplyUpSchemaMigrations"]
        E --> F["Filter by Assembly"]
        F --> G["Execute FluentMigrator Runner"]
        G --> H["Update VersionInfo Table"]
    end

    subgraph "Code Entities"
        C1["NopDbStartup"]
        C2["MigrationManager"]
        C3["VersionTableMetaData"]
    end
```
**Sources:** [src/Libraries/Nop.Data/NopDbStartup.cs:29-72](), [src/Libraries/Nop.Data/Migrations/MigrationManager.cs:56-65]()

## Migration Types

nopCommerce utilizes specific migration types to ensure data integrity and proper execution order during upgrades. These are defined in the `UpdateMigrationType` enum.

| Type | Purpose | Example File |
| :--- | :--- | :--- |
| **Schema** | Structural changes (Tables, Columns, Indexes) | `src/Libraries/Nop.Data/Migrations/UpgradeTo470/SchemaMigration.cs` |
| **Data** | Content updates or complex data transformations | `src/Libraries/Nop.Data/Migrations/UpgradeTo470/DataMigration.cs` |
| **Localization** | Adding, updating, or deleting locale string resources | `src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo470/LocalizationMigration.cs` |
| **Settings** | Configuration changes and new setting properties | `src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo470/SettingMigration.cs` |

### The NopUpdateMigration Attribute
Every migration class must be decorated with this attribute. It requires a timestamp (used for ordering), the target version string, and the `UpdateMigrationType`.

```csharp
[NopUpdateMigration("2023-01-01 00:00:03", "4.70", UpdateMigrationType.Localization)]
public class LocalizationMigration : MigrationBase { ... }
```
**Sources:** [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo470/LocalizationMigration.cs:8-9]()

## Migration Manager Implementation

The `MigrationManager` implements `IMigrationManager` and handles the logic for filtering migrations by assembly and type. It ensures that schema migrations are applied before data or localization migrations to prevent foreign key or missing table errors.

### Discovery Logic
The system uses an `ITypeFinder` to locate all classes inheriting from `MigrationBase` across the application's assemblies [src/Libraries/Nop.Data/NopDbStartup.cs:32-36]().

### Execution Logic
The manager provides methods like `ApplyUpSchemaMigrations` and `ApplyDownMigrations`. It uses the `IMigrationRunner` from FluentMigrator to perform the actual database operations [src/Libraries/Nop.Data/Migrations/MigrationManager.cs:56-80]().

```mermaid
classDiagram
    class IMigrationManager {
        <<interface>>
        +ApplyUpSchemaMigrations(Assembly assembly)
        +ApplyUpDataMigrations(Assembly assembly)
    }
    class MigrationManager {
        -IMigrationRunner _migrationRunner
        -IFilteringMigrationSource _filteringMigrationSource
        +ApplyUpSchemaMigrations(Assembly assembly)
    }
    class MigrationBase {
        <<abstract>>
        +Up()*
        +Down()*
    }
    MigrationManager ..|> IMigrationManager
    MigrationBase <|-- SchemaMigration
    MigrationBase <|-- LocalizationMigration
```
**Sources:** [src/Libraries/Nop.Data/Migrations/IMigrationManager.cs:9-15](), [src/Libraries/Nop.Data/Migrations/MigrationManager.cs:17-40]()

## Localization and Data Migrations

Localization migrations frequently use extension methods to manage `LocaleStringResource` entries without writing raw SQL.

### Localization Helpers
Classes like `LocalizationMigration` use `this.AddOrUpdateLocaleResource` and `this.DeleteLocaleResources` to manage the language strings stored in the database [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo460/LocalizationMigration.cs:19-87](). This ensures that when a user upgrades from 4.50 to 4.60, the new admin labels and public store strings are automatically injected.

### Data Migrations
Data migrations often involve complex logic, such as migrating newsletter subscriptions or handling multiple wishlists. These classes interact directly with the database using FluentMigrator's expression builders [src/Libraries/Nop.Data/Migrations/UpgradeTo490/MultipleWishlistMigration.cs:1-20]().

## Installation and Upgrade Path

### Fresh Installation
During a fresh installation, the `InstallationService` handles the initial setup. While it uses some migrations for the base schema, it primarily populates the database using internal methods like `InstallLanguagesAsync`, `InstallSettingsAsync`, and `InstallCustomersAndUsersAsync` [src/Libraries/Nop.Services/Installation/InstallationService.cs:182-196]().

### Upgrading Older Versions
For very old versions (e.g., 1.90 to 2.00), nopCommerce provides legacy SQL scripts located in the `upgradescripts/` directory [upgradescripts/1.90-2.00/upgrade.sql:1-10](). 

For modern versions (4.40+), the upgrade path is strictly handled by the FluentMigrator-based pipeline. When the application starts, `NopDbStartup` detects the current assembly version and applies any pending migrations found in the `Nop.Data` and `Nop.Web.Framework` projects [src/Libraries/Nop.Data/NopDbStartup.cs:68-71]().

**Sources:** [src/Libraries/Nop.Services/Installation/InstallationService.cs:175-203](), [src/Libraries/Nop.Data/NopDbStartup.cs:65-72](), [upgradescripts/1.90-2.00/upgrade.sql:1-25]()

---

# Page: Security and Multi-tenancy

# Security and Multi-tenancy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Libraries/Nop.Core/Domain/Catalog/SpecificationAttribute.cs](src/Libraries/Nop.Core/Domain/Catalog/SpecificationAttribute.cs)
- [src/Libraries/Nop.Core/Domain/Common/Address.cs](src/Libraries/Nop.Core/Domain/Common/Address.cs)
- [src/Libraries/Nop.Core/Domain/Common/SearchTerm.cs](src/Libraries/Nop.Core/Domain/Common/SearchTerm.cs)
- [src/Libraries/Nop.Core/Domain/Customers/CustomerRole.cs](src/Libraries/Nop.Core/Domain/Customers/CustomerRole.cs)
- [src/Libraries/Nop.Core/Domain/Security/AclRecord.cs](src/Libraries/Nop.Core/Domain/Security/AclRecord.cs)
- [src/Libraries/Nop.Core/Domain/Security/PermissionRecord.cs](src/Libraries/Nop.Core/Domain/Security/PermissionRecord.cs)
- [src/Libraries/Nop.Core/Domain/Stores/Store.cs](src/Libraries/Nop.Core/Domain/Stores/Store.cs)
- [src/Libraries/Nop.Core/Domain/Stores/StoreMapping.cs](src/Libraries/Nop.Core/Domain/Stores/StoreMapping.cs)
- [src/Libraries/Nop.Core/IStoreContext.cs](src/Libraries/Nop.Core/IStoreContext.cs)
- [src/Libraries/Nop.Core/IWorkContext.cs](src/Libraries/Nop.Core/IWorkContext.cs)
- [src/Libraries/Nop.Core/Infrastructure/IStartupTask.cs](src/Libraries/Nop.Core/Infrastructure/IStartupTask.cs)
- [src/Libraries/Nop.Core/TypeConverterRegistrationStartUpTask.cs](src/Libraries/Nop.Core/TypeConverterRegistrationStartUpTask.cs)
- [src/Libraries/Nop.Data/Mapping/Builders/Common/SearchTermBuilder.cs](src/Libraries/Nop.Data/Mapping/Builders/Common/SearchTermBuilder.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo500/SearchTermMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo500/SearchTermMigration.cs)
- [src/Libraries/Nop.Services/Common/Caching/SearchTermCacheEventConsumer.cs](src/Libraries/Nop.Services/Common/Caching/SearchTermCacheEventConsumer.cs)
- [src/Libraries/Nop.Services/Common/ISearchTermService.cs](src/Libraries/Nop.Services/Common/ISearchTermService.cs)
- [src/Libraries/Nop.Services/Common/SearchTermService.cs](src/Libraries/Nop.Services/Common/SearchTermService.cs)
- [src/Libraries/Nop.Services/Security/IPermissionService.cs](src/Libraries/Nop.Services/Security/IPermissionService.cs)
- [src/Libraries/Nop.Services/Security/PermissionService.cs](src/Libraries/Nop.Services/Security/PermissionService.cs)
- [src/Libraries/Nop.Services/Stores/IStoreService.cs](src/Libraries/Nop.Services/Stores/IStoreService.cs)
- [src/Libraries/Nop.Services/Stores/StoreService.cs](src/Libraries/Nop.Services/Stores/StoreService.cs)
- [src/Presentation/Nop.Web.Framework/WebStoreContext.cs](src/Presentation/Nop.Web.Framework/WebStoreContext.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/SecurityModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/SecurityModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Security/PermissionEditPopup.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Security/PermissionEditPopup.cshtml)

</details>



This section provides a high-level overview of the security framework and multi-store architecture in nopCommerce. The system is designed to handle complex authorization requirements through a granular Permission/ACL system and supports multiple front-end stores running from a single installation through sophisticated context resolution.

## Security and Authorization Overview

Security in nopCommerce is primarily governed by the **Access Control List (ACL)** system. This system bridges `Customer` entities with `PermissionRecord` entities via `CustomerRole`. 

The core of this logic resides in the `PermissionService` [src/Libraries/Nop.Services/Security/PermissionService.cs:15-16](), which provides methods to authorize actions based on the current user's roles. Permissions are often grouped by categories (e.g., "Catalog", "Orders") to simplify administration in the management console.

### Key Security Components

| Component | Description | Code Entity |
| :--- | :--- | :--- |
| **Permission Record** | Defines a specific securable action (e.g., "Access Admin Area"). | `PermissionRecord` [src/Libraries/Nop.Core/Domain/Security/PermissionRecord.cs]() |
| **Customer Role** | A grouping of users that can be assigned permissions. | `CustomerRole` [src/Libraries/Nop.Core/Domain/Customers/CustomerRole.cs:6-7]() |
| **Authorization Engine** | The service responsible for checking if a customer has a specific permission. | `IPermissionService.AuthorizeAsync` [src/Libraries/Nop.Services/Security/IPermissionService.cs:59-98]() |
| **Admin UI Factory** | Prepares the security matrix for the administration panel. | `SecurityModelFactory` [src/Presentation/Nop.Web/Areas/Admin/Factories/SecurityModelFactory.cs:17-18]() |

For a deep dive into how these entities interact and how to implement custom permissions, see **[Permissions and Access Control](#8.1)**.

**Sources:** [src/Libraries/Nop.Services/Security/PermissionService.cs:15-49](), [src/Libraries/Nop.Services/Security/IPermissionService.cs:59-109](), [src/Libraries/Nop.Core/Domain/Customers/CustomerRole.cs:6-36]().

---

## Multi-tenancy and Store Infrastructure

nopCommerce supports multi-tenancy through its **Multi-Store** feature. This allows a single database and application instance to host multiple distinct websites, each with its own domain, theme, catalog visibility, and configuration settings.

### Store Resolution Logic
The system identifies the "Current Store" during the request lifecycle by inspecting the incoming HTTP `Host` header. The `WebStoreContext` [src/Presentation/Nop.Web.Framework/WebStoreContext.cs:16-17]() compares this header against the configured `Hosts` field in the `Store` entity [src/Core/Nop.Core/Domain/Stores/Store.cs:54]().

### Security and Store Relationship
Multi-tenancy is also a security boundary. Many entities (Products, Categories, Manufacturers) support **Store Mapping**. This ensures that data is isolated so that a customer browsing Store A cannot see or access entities restricted to Store B. This is managed via the `AclService` and `StoreMappingService`.

### Code-to-System Mapping: Store Context

The following diagram illustrates how the system resolves the environment context for a multi-tenant request.

**Store Resolution Workflow**
```mermaid
graph TD
    Request["HTTP Request"] --> H["HeaderNames.Host"]
    H --> WSC["WebStoreContext.GetCurrentStoreAsync()"]
    WSC --> SS["IStoreService.GetAllStoresAsync()"]
    SS --> DB[("Store Table")]
    WSC --> Match{"Host Match?"}
    Match -- "Yes" --> S["Specific Store Entity"]
    Match -- "No" --> D["Default Store (First)"]
    S --> WC["IWorkContext"]
    D --> WC["IWorkContext"]
    WC --> BusinessLogic["Business Logic / Services"]
```

**Sources:** [src/Presentation/Nop.Web.Framework/WebStoreContext.cs:58-72](), [src/Libraries/Nop.Services/Stores/StoreService.cs:128-138](), [src/Libraries/Nop.Core/Domain/Stores/Store.cs:9-54]().

---

## Technical Infrastructure Summary

The interaction between security and multi-tenancy is facilitated by two primary context interfaces:

1.  **`IStoreContext`**: Responsible for determining which store is currently being accessed [src/Libraries/Nop.Core/IStoreContext.cs]().
2.  **`IWorkContext`**: Responsible for determining the state of the current user, including the `Customer` entity, current `Language`, and `Currency` [src/Libraries/Nop.Core/IWorkContext.cs:12-75]().

### Entity Security Relationship Diagram

This diagram shows how security entities relate to the organizational structure of the application.

**Security Entity Model**
```mermaid
classDiagram
    class Customer {
        +int Id
        +string Username
    }
    class CustomerRole {
        +int Id
        +string SystemName
        +bool IsSystemRole
    }
    class PermissionRecord {
        +int Id
        +string SystemName
        +string Category
    }
    class PermissionRecordCustomerRoleMapping {
        +int PermissionRecordId
        +int CustomerRoleId
    }
    class Store {
        +int Id
        +string Url
        +string Hosts
    }

    Customer "1" --> "*" CustomerRole : "Member of"
    CustomerRole "1" -- "*" PermissionRecordCustomerRoleMapping : "Mapped to"
    PermissionRecord "1" -- "*" PermissionRecordCustomerRoleMapping : "Mapped to"
    CustomerRole "*" -- "*" Store : "Can be Store-specific via ACL"
```

For more details on the infrastructure supporting SEO, URL slugs, and store-specific settings, see **[Multi-Store and SEO Infrastructure](#8.2)**.

**Sources:** [src/Libraries/Nop.Core/Domain/Customers/CustomerRole.cs:6-58](), [src/Libraries/Nop.Services/Security/PermissionService.cs:63-75](), [src/Libraries/Nop.Core/IWorkContext.cs:12-18](), [src/Libraries/Nop.Core/Domain/Stores/Store.cs:9-64]().

---

# Page: Permissions and Access Control

# Permissions and Access Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Libraries/Nop.Core/Domain/Catalog/SpecificationAttribute.cs](src/Libraries/Nop.Core/Domain/Catalog/SpecificationAttribute.cs)
- [src/Libraries/Nop.Core/Domain/Common/Address.cs](src/Libraries/Nop.Core/Domain/Common/Address.cs)
- [src/Libraries/Nop.Core/Domain/Common/SearchTerm.cs](src/Libraries/Nop.Core/Domain/Common/SearchTerm.cs)
- [src/Libraries/Nop.Core/Domain/Customers/CustomerRole.cs](src/Libraries/Nop.Core/Domain/Customers/CustomerRole.cs)
- [src/Libraries/Nop.Core/Domain/Security/AclRecord.cs](src/Libraries/Nop.Core/Domain/Security/AclRecord.cs)
- [src/Libraries/Nop.Core/Domain/Security/PermissionRecord.cs](src/Libraries/Nop.Core/Domain/Security/PermissionRecord.cs)
- [src/Libraries/Nop.Core/Domain/Stores/StoreMapping.cs](src/Libraries/Nop.Core/Domain/Stores/StoreMapping.cs)
- [src/Libraries/Nop.Data/Mapping/Builders/Common/SearchTermBuilder.cs](src/Libraries/Nop.Data/Mapping/Builders/Common/SearchTermBuilder.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo500/SearchTermMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo500/SearchTermMigration.cs)
- [src/Libraries/Nop.Services/Common/Caching/SearchTermCacheEventConsumer.cs](src/Libraries/Nop.Services/Common/Caching/SearchTermCacheEventConsumer.cs)
- [src/Libraries/Nop.Services/Common/GenericAttributeService.cs](src/Libraries/Nop.Services/Common/GenericAttributeService.cs)
- [src/Libraries/Nop.Services/Common/IGenericAttributeService.cs](src/Libraries/Nop.Services/Common/IGenericAttributeService.cs)
- [src/Libraries/Nop.Services/Common/ISearchTermService.cs](src/Libraries/Nop.Services/Common/ISearchTermService.cs)
- [src/Libraries/Nop.Services/Common/SearchTermService.cs](src/Libraries/Nop.Services/Common/SearchTermService.cs)
- [src/Libraries/Nop.Services/Localization/ILocalizedEntityService.cs](src/Libraries/Nop.Services/Localization/ILocalizedEntityService.cs)
- [src/Libraries/Nop.Services/Localization/LocalizedEntityService.cs](src/Libraries/Nop.Services/Localization/LocalizedEntityService.cs)
- [src/Libraries/Nop.Services/Security/AclService.cs](src/Libraries/Nop.Services/Security/AclService.cs)
- [src/Libraries/Nop.Services/Security/IAclService.cs](src/Libraries/Nop.Services/Security/IAclService.cs)
- [src/Libraries/Nop.Services/Security/IPermissionService.cs](src/Libraries/Nop.Services/Security/IPermissionService.cs)
- [src/Libraries/Nop.Services/Security/PermissionService.cs](src/Libraries/Nop.Services/Security/PermissionService.cs)
- [src/Libraries/Nop.Services/Seo/IUrlRecordService.cs](src/Libraries/Nop.Services/Seo/IUrlRecordService.cs)
- [src/Libraries/Nop.Services/Seo/UrlRecordService.cs](src/Libraries/Nop.Services/Seo/UrlRecordService.cs)
- [src/Libraries/Nop.Services/Stores/IStoreMappingService.cs](src/Libraries/Nop.Services/Stores/IStoreMappingService.cs)
- [src/Libraries/Nop.Services/Stores/StoreMappingService.cs](src/Libraries/Nop.Services/Stores/StoreMappingService.cs)
- [src/Presentation/Nop.Web.Framework/Controllers/FormValueRequiredAttribute.cs](src/Presentation/Nop.Web.Framework/Controllers/FormValueRequiredAttribute.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Filters/AuthorizeAdminAttribute.cs](src/Presentation/Nop.Web.Framework/Mvc/Filters/AuthorizeAdminAttribute.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Filters/CheckAccessClosedStoreAttribute.cs](src/Presentation/Nop.Web.Framework/Mvc/Filters/CheckAccessClosedStoreAttribute.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Filters/CheckAccessPublicStoreAttribute.cs](src/Presentation/Nop.Web.Framework/Mvc/Filters/CheckAccessPublicStoreAttribute.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Filters/CheckAffiliateAttribute.cs](src/Presentation/Nop.Web.Framework/Mvc/Filters/CheckAffiliateAttribute.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Filters/CheckLanguageSeoCodeAttribute.cs](src/Presentation/Nop.Web.Framework/Mvc/Filters/CheckLanguageSeoCodeAttribute.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Filters/HttpsRequirementAttribute.cs](src/Presentation/Nop.Web.Framework/Mvc/Filters/HttpsRequirementAttribute.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Filters/SaveIpAddressAttribute.cs](src/Presentation/Nop.Web.Framework/Mvc/Filters/SaveIpAddressAttribute.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Filters/SaveLastActivityAttribute.cs](src/Presentation/Nop.Web.Framework/Mvc/Filters/SaveLastActivityAttribute.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Filters/SaveLastVisitedPageAttribute.cs](src/Presentation/Nop.Web.Framework/Mvc/Filters/SaveLastVisitedPageAttribute.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Filters/ValidateIpAddressAttribute.cs](src/Presentation/Nop.Web.Framework/Mvc/Filters/ValidateIpAddressAttribute.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Filters/ValidatePasswordAttribute.cs](src/Presentation/Nop.Web.Framework/Mvc/Filters/ValidatePasswordAttribute.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Filters/ValidateVendorAttribute.cs](src/Presentation/Nop.Web.Framework/Mvc/Filters/ValidateVendorAttribute.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Filters/WwwRequirementAttribute.cs](src/Presentation/Nop.Web.Framework/Mvc/Filters/WwwRequirementAttribute.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/SecurityModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/SecurityModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Security/PermissionEditPopup.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Security/PermissionEditPopup.cshtml)

</details>



This page details the security infrastructure of nopCommerce, focusing on how the system manages functional permissions, entity-level Access Control Lists (ACL), and multi-store isolation. The security model is primarily built around `CustomerRole` associations.

## Permission System

The permission system manages access to specific functional areas (e.g., "Manage Products", "Access Admin Area"). These are defined as `PermissionRecord` entities and are mapped to `CustomerRole` entities.

### Key Entities and Services
*   **PermissionRecord**: Represents a functional permission with a unique `SystemName` and a `Category` [src/Libraries/Nop.Core/Domain/Security/PermissionRecord.cs]().
*   **PermissionService**: The core logic for installing, managing, and authorizing permissions. It utilizes `PermissionRecordCustomerRoleMapping` to link roles to permissions [src/Libraries/Nop.Services/Security/PermissionService.cs:15-16]().
*   **StandardPermission**: A static class containing system-defined permission constants used throughout the codebase for authorization checks.

### Authorization Flow
Authorization is typically performed via the `AuthorizeAsync` method. The service checks if the current customer belongs to any role that has the requested permission mapped to it.

#### Permission Authorization Logic
Title: Permission Authorization Data Flow
```mermaid
graph TD
    subgraph "Logic Space"
        A["IPermissionService.AuthorizeAsync(permission)"] --> B["Get Customer Roles"]
        B --> C{"Is Admin?"}
        C -- "Yes" --> D["Return True"]
        C -- "No" --> E["Check Cache/DB for Mappings"]
        E --> F{"Mapping Exists?"}
        F -- "Yes" --> G["Return True"]
        F -- "No" --> H["Return False"]
    end

    subgraph "Code Entity Space"
        B -- "Calls" --> CS["ICustomerService.GetCustomerRolesAsync"]
        E -- "Queries" --> PRCRM["PermissionRecordCustomerRoleMapping"]
        PRCRM -- "Joins" --> PR["PermissionRecord"]
    end
```
**Sources:** [src/Libraries/Nop.Services/Security/PermissionService.cs:211-248](), [src/Libraries/Nop.Services/Security/PermissionService.cs:63-75]()

## Access Control List (ACL)

While the Permission System handles *functions*, the ACL system handles *data access* for specific entities (e.g., "Can Role X see Category Y?").

### IAclSupported Entities
Entities that support ACL must implement the `IAclSupported` interface, which adds a `SubjectToAcl` boolean property [src/Libraries/Nop.Services/Security/AclService.cs:93](). Common examples include Products, Categories, and Manufacturers.

### AclService Implementation
The `AclService` provides methods to filter queries based on the current user's roles.
*   **ApplyAcl**: Extends an `IQueryable<T>` to include a `WHERE` clause that filters out entities the customer is not permitted to see [src/Libraries/Nop.Services/Security/AclService.cs:92-127]().
*   **AuthorizeAsync**: Checks if a specific entity is accessible to a customer [src/Libraries/Nop.Services/Security/AclService.cs:220-234]().

**Sources:** [src/Libraries/Nop.Services/Security/AclService.cs:14-15](), [src/Libraries/Nop.Core/Domain/Security/AclRecord.cs]()

## Multi-Store Isolation (Store Mapping)

Store Mapping is a specialized form of access control used for multi-store environments. It ensures that entities (like products) only appear in the stores they are assigned to.

### StoreMappingService
Similar to `AclService`, the `StoreMappingService` manages the relationship between entities and `Store` records.
*   **IStoreMappingSupported**: Interface for entities that can be restricted to specific stores [src/Libraries/Nop.Services/Stores/StoreMappingService.cs:91]().
*   **ApplyStoreMapping**: Filters queries based on the `_storeContext.GetCurrentStoreAsync()` [src/Libraries/Nop.Services/Stores/StoreMappingService.cs:90-102]().

Title: Multi-Store Data Isolation
```mermaid
graph LR
    subgraph "Natural Language"
        REQ["Request for Product List"]
        CONTEXT["Current Store Context"]
    end

    subgraph "Code Entities"
        SMS["StoreMappingService.ApplyStoreMapping"]
        SC["IStoreContext.GetCurrentStoreAsync"]
        DB["StoreMapping Table"]
    end

    REQ --> SMS
    CONTEXT --> SC
    SC --> SMS
    SMS -- "Filter Query" --> DB
```
**Sources:** [src/Libraries/Nop.Services/Stores/StoreMappingService.cs:12-13](), [src/Libraries/Nop.Core/Domain/Stores/StoreMapping.cs]()

## Security Filters (Attributes)

nopCommerce uses Action Filters to enforce security policies declaratively on controllers and actions.

| Attribute | Purpose | Implementation |
| :--- | :--- | :--- |
| `AuthorizeAdmin` | Restricts access to the administration area. | `AuthorizeAdminFilter` |
| `CheckAccessClosedStore` | Redirects users if the store is closed, unless they have `ACCESS_CLOSED_STORE` permission. | [src/Presentation/Nop.Web.Framework/Mvc/Filters/CheckAccessClosedStoreAttribute.cs:46-155]() |
| `ValidatePassword` | Forces users to the Change Password page if their password has expired or `MustChangePassword` is true. | [src/Presentation/Nop.Web.Framework/Mvc/Filters/ValidatePasswordAttribute.cs:33-131]() |
| `CheckLanguageSeoCode` | Ensures SEO-friendly URLs for multi-language setups by redirecting to the correct language prefix. | [src/Presentation/Nop.Web.Framework/Mvc/Filters/CheckLanguageSeoCodeAttribute.cs:45-135]() |

## Admin Security UI

The administration panel provides a matrix UI for managing permissions across all customer roles.

1.  **Permission Matrix**: Located in `Admin/Security/Permissions`. It allows administrators to toggle `PermissionRecord` associations for every `CustomerRole` in a grid format.
2.  **Entity Mapping**: On entity edit pages (e.g., Product Edit), "Access Control List" and "Limited to stores" tabs allow granular mapping of that specific entity to roles or stores.

**Sources:** [src/Presentation/Nop.Web/Areas/Admin/Factories/SecurityModelFactory.cs](), [src/Presentation/Nop.Web/Areas/Admin/Views/Security/PermissionEditPopup.cshtml]()

---

# Page: Multi-Store and SEO Infrastructure

# Multi-Store and SEO Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Libraries/Nop.Core/Domain/Stores/Store.cs](src/Libraries/Nop.Core/Domain/Stores/Store.cs)
- [src/Libraries/Nop.Core/Http/NopHttpDefaults.cs](src/Libraries/Nop.Core/Http/NopHttpDefaults.cs)
- [src/Libraries/Nop.Core/IStoreContext.cs](src/Libraries/Nop.Core/IStoreContext.cs)
- [src/Libraries/Nop.Core/IWorkContext.cs](src/Libraries/Nop.Core/IWorkContext.cs)
- [src/Libraries/Nop.Core/Infrastructure/IStartupTask.cs](src/Libraries/Nop.Core/Infrastructure/IStartupTask.cs)
- [src/Libraries/Nop.Core/TypeConverterRegistrationStartUpTask.cs](src/Libraries/Nop.Core/TypeConverterRegistrationStartUpTask.cs)
- [src/Libraries/Nop.Services/Common/GenericAttributeService.cs](src/Libraries/Nop.Services/Common/GenericAttributeService.cs)
- [src/Libraries/Nop.Services/Common/IGenericAttributeService.cs](src/Libraries/Nop.Services/Common/IGenericAttributeService.cs)
- [src/Libraries/Nop.Services/Localization/ILocalizedEntityService.cs](src/Libraries/Nop.Services/Localization/ILocalizedEntityService.cs)
- [src/Libraries/Nop.Services/Localization/LocalizedEntityService.cs](src/Libraries/Nop.Services/Localization/LocalizedEntityService.cs)
- [src/Libraries/Nop.Services/Security/AclService.cs](src/Libraries/Nop.Services/Security/AclService.cs)
- [src/Libraries/Nop.Services/Security/IAclService.cs](src/Libraries/Nop.Services/Security/IAclService.cs)
- [src/Libraries/Nop.Services/Seo/IUrlRecordService.cs](src/Libraries/Nop.Services/Seo/IUrlRecordService.cs)
- [src/Libraries/Nop.Services/Seo/UrlRecordService.cs](src/Libraries/Nop.Services/Seo/UrlRecordService.cs)
- [src/Libraries/Nop.Services/Stores/IStoreMappingService.cs](src/Libraries/Nop.Services/Stores/IStoreMappingService.cs)
- [src/Libraries/Nop.Services/Stores/IStoreService.cs](src/Libraries/Nop.Services/Stores/IStoreService.cs)
- [src/Libraries/Nop.Services/Stores/StoreMappingService.cs](src/Libraries/Nop.Services/Stores/StoreMappingService.cs)
- [src/Libraries/Nop.Services/Stores/StoreService.cs](src/Libraries/Nop.Services/Stores/StoreService.cs)
- [src/Plugins/Nop.Plugin.Misc.Brevo/Services/MarketingAutomationManager.cs](src/Plugins/Nop.Plugin.Misc.Brevo/Services/MarketingAutomationManager.cs)
- [src/Plugins/Nop.Plugin.Misc.Omnisend/Services/OmnisendHelper.cs](src/Plugins/Nop.Plugin.Misc.Omnisend/Services/OmnisendHelper.cs)
- [src/Presentation/Nop.Web.Framework/Events/GenericRoutingEvent.cs](src/Presentation/Nop.Web.Framework/Events/GenericRoutingEvent.cs)
- [src/Presentation/Nop.Web.Framework/Events/RouteUrlEvent.cs](src/Presentation/Nop.Web.Framework/Events/RouteUrlEvent.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Routing/INopUrlHelper.cs](src/Presentation/Nop.Web.Framework/Mvc/Routing/INopUrlHelper.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Routing/LanguageParameterTransformer.cs](src/Presentation/Nop.Web.Framework/Mvc/Routing/LanguageParameterTransformer.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Routing/NopRoutingDefaults.cs](src/Presentation/Nop.Web.Framework/Mvc/Routing/NopRoutingDefaults.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Routing/NopUrlHelper.cs](src/Presentation/Nop.Web.Framework/Mvc/Routing/NopUrlHelper.cs)
- [src/Presentation/Nop.Web.Framework/Mvc/Routing/SlugRouteTransformer.cs](src/Presentation/Nop.Web.Framework/Mvc/Routing/SlugRouteTransformer.cs)
- [src/Presentation/Nop.Web.Framework/WebStoreContext.cs](src/Presentation/Nop.Web.Framework/WebStoreContext.cs)
- [src/Presentation/Nop.Web/Controllers/BasePublicController.cs](src/Presentation/Nop.Web/Controllers/BasePublicController.cs)
- [src/Presentation/Nop.Web/Infrastructure/BaseRouteProvider.cs](src/Presentation/Nop.Web/Infrastructure/BaseRouteProvider.cs)
- [src/Presentation/Nop.Web/Infrastructure/GenericUrlRouteProvider.cs](src/Presentation/Nop.Web/Infrastructure/GenericUrlRouteProvider.cs)
- [src/Presentation/Nop.Web/Infrastructure/RouteProvider.cs](src/Presentation/Nop.Web/Infrastructure/RouteProvider.cs)

</details>



This page details the architectural components responsible for multi-store isolation and the SEO-friendly routing system in nopCommerce. It covers how the system identifies the current store context and how it transforms descriptive URL slugs into executable controller actions.

## Store Context and Multi-Store Management

nopCommerce supports multiple stores running on a single installation. The system identifies the current store primarily through the HTTP Host header.

### IStoreContext and WebStoreContext
The `IStoreContext` interface defines the contract for accessing store-related information. In a web environment, this is implemented by `WebStoreContext` [src/Presentation/Nop.Web.Framework/WebStoreContext.cs:16-17]().

Key responsibilities of `WebStoreContext`:
*   **Store Identification**: The `GetCurrentStoreAsync` method retrieves the current store by comparing the `Host` header from the current `HttpContext` against the configured hosts in the database [src/Presentation/Nop.Web.Framework/WebStoreContext.cs:58-72]().
*   **Admin Configuration Scope**: The `GetActiveStoreScopeConfigurationAsync` method determines which store's settings are currently being edited in the administration panel by checking a `GenericAttribute` assigned to the current customer [src/Presentation/Nop.Web.Framework/WebStoreContext.cs:78-99]().

### Store Mapping Service
The `StoreMappingService` manages the association between entities (like Products, Categories, or Manufacturers) and specific stores. 

*   **Filtering**: The `ApplyStoreMapping` method is used throughout the service layer to filter `IQueryable` results based on the current store ID, provided the entity supports `IStoreMappingSupported` [src/Libraries/Nop.Services/Stores/StoreMappingService.cs:90-102]().
*   **Persistence**: Mappings are stored in the `StoreMapping` table, which links an `EntityId` and `EntityName` to a `StoreId` [src/Libraries/Nop.Services/Stores/StoreMappingService.cs:159-164]().

### Work Context
While `IStoreContext` handles store data, `IWorkContext` provides the broader state of the current operation, including the current customer and the active language [src/Libraries/Nop.Core/IWorkContext.cs]().

**Store Identification Data Flow**
1.  Request arrives at `WebStoreContext`.
2.  `WebStoreContext` reads `HeaderNames.Host` [src/Presentation/Nop.Web.Framework/WebStoreContext.cs:64]().
3.  `StoreService.GetAllStoresAsync` provides the list of configured stores [src/Presentation/Nop.Web.Framework/WebStoreContext.cs:66]().
4.  `StoreService.ContainsHostValue` performs a case-insensitive match against the `Hosts` property (comma-separated list) [src/Libraries/Nop.Services/Stores/StoreService.cs:128-138]().

**Sources:** [src/Presentation/Nop.Web.Framework/WebStoreContext.cs](), [src/Libraries/Nop.Services/Stores/StoreService.cs](), [src/Libraries/Nop.Services/Stores/StoreMappingService.cs]().

## SEO and Slug Infrastructure

nopCommerce uses a "Slug" system to provide human-readable URLs (e.g., `/build-your-own-computer` instead of `/product/details/1`). These slugs are managed via the `UrlRecord` entity.

### UrlRecordService
The `UrlRecordService` handles the lifecycle of SEO slugs.
*   **Normalization**: It contains an extensive `_seoCharacterTable` used to convert non-ASCII characters into SEO-friendly Latin equivalents [src/Libraries/Nop.Services/Seo/UrlRecordService.cs:59-160]().
*   **Active Slugs**: It tracks active and inactive slugs, allowing for permanent redirects when a product's name (and thus its slug) changes [src/Libraries/Nop.Services/Seo/UrlRecordService.cs:15-16]().

### GenericUrlRouteProvider
This provider registers the most flexible routes in the system. It maps patterns that consist only of a slug (e.g., `/{SeName}`) to the `SlugRouteTransformer` [src/Presentation/Nop.Web/Infrastructure/GenericUrlRouteProvider.cs:37-41]().

| Route Name | Pattern | Target |
| :--- | :--- | :--- |
| `Product` | `{SeName}` | `ProductController.ProductDetails` |
| `Category` | `{SeName}` | `CatalogController.Category` |
| `GenericUrl` | `{SeName}` | `CommonController.GenericUrl` |

**Sources:** [src/Libraries/Nop.Services/Seo/UrlRecordService.cs](), [src/Presentation/Nop.Web/Infrastructure/GenericUrlRouteProvider.cs]().

## Slug Routing and Transformation

The conversion from a URL slug to a specific Controller/Action pair happens dynamically during the routing middleware execution using the `SlugRouteTransformer`.

### SlugRouteTransformer
This class inherits from `DynamicRouteValueTransformer` and is responsible for looking up the slug in the database and modifying the route values.

1.  **Lookup**: It extracts the `SeName` from the route values and queries the `IUrlRecordService` [src/Presentation/Nop.Web.Framework/Mvc/Routing/SlugRouteTransformer.cs:183-189]().
2.  **Validation**: It checks if the slug is active. If not, it attempts to find the current active slug for that entity and performs a permanent redirect [src/Presentation/Nop.Web.Framework/Mvc/Routing/SlugRouteTransformer.cs:74-85]().
3.  **Language Handling**: If `SeoFriendlyUrlsForLanguagesEnabled` is active, it ensures the slug matches the current language code in the URL [src/Presentation/Nop.Web.Framework/Mvc/Routing/SlugRouteTransformer.cs:89-104]().
4.  **Routing**: Based on the `EntityName` stored in the `UrlRecord` (e.g., "Product", "Category"), it calls `RouteToAction` to set the `controller`, `action`, and the specific entity ID (e.g., `productId`) [src/Presentation/Nop.Web.Framework/Mvc/Routing/SlugRouteTransformer.cs:107-136]().

### Route Resolution Diagram

Title: Slug to Controller Resolution Flow
```mermaid
graph TD
    Request["HTTP Request (e.g. /apple-macbook)"] --> GURP["GenericUrlRouteProvider"]
    GURP --> SRT["SlugRouteTransformer.TransformAsync"]
    SRT --> URS["UrlRecordService.GetBySlugAsync"]
    URS -- "Found EntityName='Product', EntityId=5" --> SRT
    SRT --> RTA["RouteToAction(values, 'Product', 'ProductDetails', ... )"]
    RTA --> Dispatch["Action: ProductController.ProductDetails(productId: 5)"]
    
    subgraph "Code Entities"
    SRT
    URS
    GURP
    end
```

**Sources:** [src/Presentation/Nop.Web.Framework/Mvc/Routing/SlugRouteTransformer.cs](), [src/Presentation/Nop.Web/Infrastructure/GenericUrlRouteProvider.cs]().

## Localization in URLs

nopCommerce supports localized URLs where the language code is part of the path (e.g., `/en/apple-macbook` vs `/fr/apple-macbook`).

### LanguageParameterTransformer
This component handles the `{lang}` parameter in route patterns. It implements `IOutboundParameterTransformer` to ensure that generated links include the correct language SEO code based on the `IWorkContext` [src/Presentation/Nop.Web.Framework/Mvc/Routing/LanguageParameterTransformer.cs:12-61]().

### BaseRouteProvider.GetLanguageRoutePattern
This utility method generates the regex-constrained route pattern for languages: `"{lang:maxlength(2):lang-transformer=}"` [src/Presentation/Nop.Web/Infrastructure/BaseRouteProvider.cs:17-31](). This pattern is then used by `RouteProvider` and `GenericUrlRouteProvider` to prefix standard routes [src/Presentation/Nop.Web/Infrastructure/RouteProvider.cs:23-31]().

Title: URL Localization Components
```mermaid
classDiagram
    class LanguageParameterTransformer {
        +TransformOutbound(value) string
    }
    class BaseRouteProvider {
        #GetLanguageRoutePattern() string
    }
    class RouteProvider {
        +RegisterRoutes(endpointRouteBuilder)
    }
    class SlugRouteTransformer {
        +TransformAsync(httpContext, values)
    }

    BaseRouteProvider <|-- RouteProvider
    RouteProvider ..> LanguageParameterTransformer : uses in pattern
    SlugRouteTransformer ..> IWorkContext : resolves language
```

**Sources:** [src/Presentation/Nop.Web.Framework/Mvc/Routing/LanguageParameterTransformer.cs](), [src/Presentation/Nop.Web/Infrastructure/BaseRouteProvider.cs](), [src/Presentation/Nop.Web/Infrastructure/RouteProvider.cs]().

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Libraries/Nop.Core/Caching/CacheKey.cs](src/Libraries/Nop.Core/Caching/CacheKey.cs)
- [src/Libraries/Nop.Core/Caching/CacheKeyManager.cs](src/Libraries/Nop.Core/Caching/CacheKeyManager.cs)
- [src/Libraries/Nop.Core/Caching/DistributedCacheLocker.cs](src/Libraries/Nop.Core/Caching/DistributedCacheLocker.cs)
- [src/Libraries/Nop.Core/Caching/DistributedCacheManager.cs](src/Libraries/Nop.Core/Caching/DistributedCacheManager.cs)
- [src/Libraries/Nop.Core/Caching/IStaticCacheManager.cs](src/Libraries/Nop.Core/Caching/IStaticCacheManager.cs)
- [src/Libraries/Nop.Core/Caching/MemoryCacheLocker.cs](src/Libraries/Nop.Core/Caching/MemoryCacheLocker.cs)
- [src/Libraries/Nop.Core/Caching/MemoryCacheManager.cs](src/Libraries/Nop.Core/Caching/MemoryCacheManager.cs)
- [src/Libraries/Nop.Core/Caching/PerRequestCacheManager.cs](src/Libraries/Nop.Core/Caching/PerRequestCacheManager.cs)
- [src/Libraries/Nop.Core/ComponentModel/ReaderWriteLockDisposable.cs](src/Libraries/Nop.Core/ComponentModel/ReaderWriteLockDisposable.cs)
- [src/Libraries/Nop.Core/Configuration/AppSettingsSavingEvent.cs](src/Libraries/Nop.Core/Configuration/AppSettingsSavingEvent.cs)
- [src/Libraries/Nop.Services/Caching/MemoryDistributedCacheManager.cs](src/Libraries/Nop.Services/Caching/MemoryDistributedCacheManager.cs)
- [src/Libraries/Nop.Services/Caching/MsSqlServerCacheManager.cs](src/Libraries/Nop.Services/Caching/MsSqlServerCacheManager.cs)
- [src/Libraries/Nop.Services/Caching/RedisCacheManager.cs](src/Libraries/Nop.Services/Caching/RedisCacheManager.cs)
- [src/Libraries/Nop.Services/Caching/RedisConnectionWrapper.cs](src/Libraries/Nop.Services/Caching/RedisConnectionWrapper.cs)
- [src/Libraries/Nop.Services/Caching/RedisSynchronizedMemoryCache.cs](src/Libraries/Nop.Services/Caching/RedisSynchronizedMemoryCache.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/NopStartup.cs](src/Presentation/Nop.Web.Framework/Infrastructure/NopStartup.cs)
- [src/Presentation/Nop.Web/Factories/CountryModelFactory.cs](src/Presentation/Nop.Web/Factories/CountryModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/ICatalogModelFactory.cs](src/Presentation/Nop.Web/Factories/ICatalogModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/ICountryModelFactory.cs](src/Presentation/Nop.Web/Factories/ICountryModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/IProductModelFactory.cs](src/Presentation/Nop.Web/Factories/IProductModelFactory.cs)
- [src/Presentation/Nop.Web/Models/Directory/StateProvinceModel.cs](src/Presentation/Nop.Web/Models/Directory/StateProvinceModel.cs)
- [src/Tests/Nop.Tests/BaseNopTest.cs](src/Tests/Nop.Tests/BaseNopTest.cs)
- [src/Tests/Nop.Tests/Nop.Core.Tests/Caching/DistributedCacheManagerTests.cs](src/Tests/Nop.Tests/Nop.Core.Tests/Caching/DistributedCacheManagerTests.cs)
- [src/Tests/Nop.Tests/Nop.Core.Tests/Caching/MemoryCacheManagerTests.cs](src/Tests/Nop.Tests/Nop.Core.Tests/Caching/MemoryCacheManagerTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Affiliates/AffiliateServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Affiliates/AffiliateServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Blogs/BlogServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Blogs/BlogServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Catalog/PriceCalculationServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Catalog/PriceCalculationServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Catalog/PriceFormatterTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Catalog/PriceFormatterTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Common/NopLinksDefaultsTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Common/NopLinksDefaultsTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Configuration/SettingServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Configuration/SettingServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Directory/CurrencyServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Directory/CurrencyServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Directory/MeasureServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Directory/MeasureServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Discounts/DiscountServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Discounts/DiscountServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Discounts/TestDiscountRequirementRule.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Discounts/TestDiscountRequirementRule.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/ExportImport/ExportManagerTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/ExportImport/ExportManagerTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Helpers/DateTimeHelperTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Helpers/DateTimeHelperTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Localization/LocalizationServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Localization/LocalizationServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Messages/CampaignServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Messages/CampaignServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Messages/EmailSenderTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Messages/EmailSenderTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Messages/MessageTemplateServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Messages/MessageTemplateServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Messages/NewsLetterSubscriptionServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Messages/NewsLetterSubscriptionServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Messages/QueuedEmailServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Messages/QueuedEmailServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Messages/WorkflowMessageServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Messages/WorkflowMessageServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Orders/OrderTotalCalculationServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Orders/OrderTotalCalculationServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/ScheduleTasks/ScheduleTaskTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/ScheduleTasks/ScheduleTaskTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/ScheduleTasks/TaskSchedulerTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/ScheduleTasks/TaskSchedulerTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Stores/StoreServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Stores/StoreServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Tax/TaxServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Tax/TaxServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Themes/ThemeProviderTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Themes/ThemeProviderTests.cs)
- [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/AddressModelFactoryTests.cs](src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/AddressModelFactoryTests.cs)
- [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/BlogModelFactoryTests.cs](src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/BlogModelFactoryTests.cs)
- [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CatalogModelFactoryBaseTests.cs](src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CatalogModelFactoryBaseTests.cs)
- [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CatalogModelFactorySpecialTests.cs](src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CatalogModelFactorySpecialTests.cs)
- [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CheckoutModelFactoryTests.cs](src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CheckoutModelFactoryTests.cs)
- [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CountryModelFactoryTests.cs](src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CountryModelFactoryTests.cs)
- [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CustomerModelFactoryTests.cs](src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CustomerModelFactoryTests.cs)
- [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/ProductModelFactoryTests.cs](src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/ProductModelFactoryTests.cs)
- [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/ShoppingCartModelFactoryTests.cs](src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/ShoppingCartModelFactoryTests.cs)

</details>



The nopCommerce testing infrastructure is designed to provide comprehensive coverage across the entire stack, from core logic to complex public-facing factories. It utilizes a robust base class system that handles dependency injection, database initialization, and state management, allowing developers to write tests that closely mimic real-world application execution environments.

### Test Architecture Overview

The testing framework is built upon `NUnit` and `Moq`, with `AwesomeAssertions` used for fluent verification. The infrastructure is categorized into three main levels:
1.  **Core Tests**: Validating fundamental utilities like caching, file systems, and configuration.
2.  **Service Tests**: Focused on business logic, data persistence, and service-layer interactions.
3.  **Web/Factory Tests**: High-level tests that verify the logic within model factories used by the public store and admin panel.

### Test Infrastructure & BaseNopTest

The `BaseNopTest` class serves as the foundational root for all tests in the system. It manages the lifecycle of the `ServiceProvider` and ensures that every test runs against a fresh, predictable environment.

For details, see [Test Setup and Base Infrastructure](#9.1).

*   **Service Registration**: The infrastructure mirrors the production `NopStartup` logic to register services, ensuring that dependency injection in tests behaves identically to the web application [src/Presentation/Nop.Web.Framework/Infrastructure/NopStartup.cs:72-128]().
*   **Database Isolation**: Tests utilize an in-memory SQLite provider via `SqLiteNopDataProvider`. This allows for rapid database creation and initialization without requiring a persistent SQL Server instance [src/Tests/Nop.Tests/BaseNopTest.cs:108-114]().
*   **Initialization**: The `Init()` method handles the installation of sample data, permission records, and theme providers to prepare the system state [src/Tests/Nop.Tests/BaseNopTest.cs:115-135]().

#### System Testing Flow
The following diagram illustrates how a test class interacts with the base infrastructure to resolve services and verify behavior.

**Test Execution Pipeline**
```mermaid
graph TD
    subgraph "Test Execution"
        A["Test Method"] --> B["GetService&lt;T&gt;"]
        B --> C["BaseNopTest._serviceProvider"]
    end

    subgraph "Infrastructure Setup"
        C --> D["SqLiteNopDataProvider"]
        D --> E["In-Memory SQLite DB"]
        C --> F["IInstallationService"]
        F --> G["Install Sample Data"]
    end

    subgraph "Verification"
        A --> H["PropertiesShouldEqual"]
        H --> I["AwesomeAssertions"]
    end
```
Sources: [src/Tests/Nop.Tests/BaseNopTest.cs:97-135](), [src/Presentation/Nop.Web.Framework/Infrastructure/NopStartup.cs:65-128]()

### Service and Factory Tests

Service tests validate the core business rules of the platform, while Factory tests ensure that the data transformation logic for the UI is correct.

For details, see [Service and Factory Tests](#9.2).

*   **Calculation Services**: Critical suites like `OrderTotalCalculationServiceTests` verify complex tax, discount, and shipping logic [src/Tests/Nop.Tests/Nop.Services.Tests/Orders/OrderTotalCalculationServiceTests.cs:24-30]().
*   **Catalog & Pricing**: `PriceFormatterTests` and `PriceCalculationServiceTests` ensure that currency formatting and product pricing (including rentals and tier prices) are handled accurately [src/Tests/Nop.Tests/Nop.Services.Tests/Catalog/PriceFormatterTests.cs:14-18]().
*   **Model Factories**: Tests like `ProductModelFactoryTests` verify that the public store models are correctly populated from domain entities, checking SEO slugs, price displays, and specification groups [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/ProductModelFactoryTests.cs:33-51]().
*   **Data Management**: `ExportManagerTests` validate the integrity of data when moving between the database and external formats like Excel [src/Tests/Nop.Tests/Nop.Services.Tests/ExportImport/ExportManagerTests.cs:30-51]().

#### Service to Code Entity Mapping
This diagram bridges the conceptual test suites to their specific implementation classes and the services they validate.

**Service Testing Relationships**
```mermaid
classDiagram
    class ServiceTest {
        <<Abstract>>
        +GetService()
    }
    class OrderTotalCalculationServiceTests {
        -IOrderTotalCalculationService _orderTotalCalcService
        +CanGetShoppingCartSubTotalExcludingTax()
    }
    class ProductModelFactoryTests {
        -IProductModelFactory _productModelFactory
        +CanPreparePriceModel()
    }
    class MemoryCacheManagerTests {
        -MemoryCacheManager _staticCacheManager
        +CanSetAndGetObjectFromCache()
    }

    ServiceTest <|-- OrderTotalCalculationServiceTests
    ServiceTest <|-- ProductModelFactoryTests
    BaseNopTest <|-- MemoryCacheManagerTests
    
    OrderTotalCalculationServiceTests ..> IOrderTotalCalculationService : "tests"
    ProductModelFactoryTests ..> IProductModelFactory : "tests"
    MemoryCacheManagerTests ..> IStaticCacheManager : "tests"
```
Sources: [src/Tests/Nop.Tests/Nop.Services.Tests/Orders/OrderTotalCalculationServiceTests.cs:24-30](), [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/ProductModelFactoryTests.cs:33-41](), [src/Tests/Nop.Tests/Nop.Core.Tests/Caching/MemoryCacheManagerTests.cs:8-16]()

### Caching Infrastructure Tests

Given the platform's heavy reliance on performance optimization, the caching system has dedicated test suites to ensure data consistency across different providers.

*   **Memory Cache**: `MemoryCacheManagerTests` verify standard in-memory operations, including key-case sensitivity and prefix-based removal [src/Tests/Nop.Tests/Nop.Core.Tests/Caching/MemoryCacheManagerTests.cs:24-97]().
*   **Distributed Cache**: `DistributedCacheManagerTests` validate that the `IDistributedCache` (used for Redis or SQL Server backends) correctly tracks removed items and handles concurrent updates [src/Tests/Nop.Tests/Nop.Core.Tests/Caching/DistributedCacheManagerTests.cs:12-40]().
*   **Consistency**: Tests ensure that if an item is removed from the manager, it is also purged from the underlying provider (e.g., `_distributedCache.RemoveAsync`) [src/Libraries/Nop.Core/Caching/DistributedCacheManager.cs:125-134]().

Sources: [src/Libraries/Nop.Core/Caching/MemoryCacheManager.cs:13-38](), [src/Libraries/Nop.Core/Caching/DistributedCacheManager.cs:12-41](), [src/Tests/Nop.Tests/Nop.Core.Tests/Caching/MemoryCacheManagerTests.cs:8-16]()

---

# Page: Test Setup and Base Infrastructure

# Test Setup and Base Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Libraries/Nop.Core/Caching/CacheKey.cs](src/Libraries/Nop.Core/Caching/CacheKey.cs)
- [src/Libraries/Nop.Core/Caching/CacheKeyManager.cs](src/Libraries/Nop.Core/Caching/CacheKeyManager.cs)
- [src/Libraries/Nop.Core/Caching/DistributedCacheLocker.cs](src/Libraries/Nop.Core/Caching/DistributedCacheLocker.cs)
- [src/Libraries/Nop.Core/Caching/DistributedCacheManager.cs](src/Libraries/Nop.Core/Caching/DistributedCacheManager.cs)
- [src/Libraries/Nop.Core/Caching/IStaticCacheManager.cs](src/Libraries/Nop.Core/Caching/IStaticCacheManager.cs)
- [src/Libraries/Nop.Core/Caching/MemoryCacheLocker.cs](src/Libraries/Nop.Core/Caching/MemoryCacheLocker.cs)
- [src/Libraries/Nop.Core/Caching/MemoryCacheManager.cs](src/Libraries/Nop.Core/Caching/MemoryCacheManager.cs)
- [src/Libraries/Nop.Core/Caching/PerRequestCacheManager.cs](src/Libraries/Nop.Core/Caching/PerRequestCacheManager.cs)
- [src/Libraries/Nop.Core/ComponentModel/ReaderWriteLockDisposable.cs](src/Libraries/Nop.Core/ComponentModel/ReaderWriteLockDisposable.cs)
- [src/Libraries/Nop.Core/Configuration/AppSettingsSavingEvent.cs](src/Libraries/Nop.Core/Configuration/AppSettingsSavingEvent.cs)
- [src/Libraries/Nop.Services/Caching/MemoryDistributedCacheManager.cs](src/Libraries/Nop.Services/Caching/MemoryDistributedCacheManager.cs)
- [src/Libraries/Nop.Services/Caching/MsSqlServerCacheManager.cs](src/Libraries/Nop.Services/Caching/MsSqlServerCacheManager.cs)
- [src/Libraries/Nop.Services/Caching/RedisCacheManager.cs](src/Libraries/Nop.Services/Caching/RedisCacheManager.cs)
- [src/Libraries/Nop.Services/Caching/RedisConnectionWrapper.cs](src/Libraries/Nop.Services/Caching/RedisConnectionWrapper.cs)
- [src/Libraries/Nop.Services/Caching/RedisSynchronizedMemoryCache.cs](src/Libraries/Nop.Services/Caching/RedisSynchronizedMemoryCache.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/NopStartup.cs](src/Presentation/Nop.Web.Framework/Infrastructure/NopStartup.cs)
- [src/Presentation/Nop.Web/Factories/CountryModelFactory.cs](src/Presentation/Nop.Web/Factories/CountryModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/ICatalogModelFactory.cs](src/Presentation/Nop.Web/Factories/ICatalogModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/ICountryModelFactory.cs](src/Presentation/Nop.Web/Factories/ICountryModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/IProductModelFactory.cs](src/Presentation/Nop.Web/Factories/IProductModelFactory.cs)
- [src/Presentation/Nop.Web/Models/Directory/StateProvinceModel.cs](src/Presentation/Nop.Web/Models/Directory/StateProvinceModel.cs)
- [src/Tests/Nop.Tests/BaseNopTest.cs](src/Tests/Nop.Tests/BaseNopTest.cs)
- [src/Tests/Nop.Tests/Nop.Core.Tests/Caching/DistributedCacheManagerTests.cs](src/Tests/Nop.Tests/Nop.Core.Tests/Caching/DistributedCacheManagerTests.cs)
- [src/Tests/Nop.Tests/Nop.Core.Tests/Caching/MemoryCacheManagerTests.cs](src/Tests/Nop.Tests/Nop.Core.Tests/Caching/MemoryCacheManagerTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Affiliates/AffiliateServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Affiliates/AffiliateServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Blogs/BlogServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Blogs/BlogServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Configuration/SettingServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Configuration/SettingServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Directory/CurrencyServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Directory/CurrencyServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Directory/MeasureServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Directory/MeasureServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Helpers/DateTimeHelperTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Helpers/DateTimeHelperTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Localization/LocalizationServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Localization/LocalizationServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Messages/CampaignServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Messages/CampaignServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Messages/EmailSenderTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Messages/EmailSenderTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Messages/MessageTemplateServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Messages/MessageTemplateServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Messages/NewsLetterSubscriptionServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Messages/NewsLetterSubscriptionServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Messages/QueuedEmailServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Messages/QueuedEmailServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Messages/WorkflowMessageServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Messages/WorkflowMessageServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/ScheduleTasks/ScheduleTaskTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/ScheduleTasks/ScheduleTaskTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/ScheduleTasks/TaskSchedulerTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/ScheduleTasks/TaskSchedulerTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Stores/StoreServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Stores/StoreServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Themes/ThemeProviderTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Themes/ThemeProviderTests.cs)
- [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/AddressModelFactoryTests.cs](src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/AddressModelFactoryTests.cs)
- [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/BlogModelFactoryTests.cs](src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/BlogModelFactoryTests.cs)
- [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CatalogModelFactoryBaseTests.cs](src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CatalogModelFactoryBaseTests.cs)
- [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CatalogModelFactorySpecialTests.cs](src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CatalogModelFactorySpecialTests.cs)
- [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CountryModelFactoryTests.cs](src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CountryModelFactoryTests.cs)
- [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CustomerModelFactoryTests.cs](src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CustomerModelFactoryTests.cs)
- [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/ProductModelFactoryTests.cs](src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/ProductModelFactoryTests.cs)
- [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/ShoppingCartModelFactoryTests.cs](src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/ShoppingCartModelFactoryTests.cs)

</details>



This section details the foundational infrastructure used for automated testing in nopCommerce. The system utilizes a specialized base class, in-memory data providers, and custom service registration to ensure tests are isolated, performant, and reproducible.

## BaseNopTest Infrastructure

The `BaseNopTest` class serves as the primary base for all integration tests. It manages the lifecycle of the service provider, database initialization, and core application settings.

### Initialization Flow
When a test suite inheriting from `BaseNopTest` is initialized, it performs a full bootstrap of the nopCommerce engine in a test-specific context.

1.  **Service Collection Setup**: It creates a new `ServiceCollection` and registers core ASP.NET Core abstractions like `IWebHostEnvironment` and `IHtmlHelper` using mocks [src/Tests/Nop.Tests/BaseNopTest.cs:170-188]().
2.  **Engine Bootstrapping**: It initializes the `NopEngine` and registers all services via `NopStartup` [src/Tests/Nop.Tests/BaseNopTest.cs:225-226]().
3.  **Database Provisioning**: It uses the `IDataProviderManager` to create and initialize the database schema [src/Tests/Nop.Tests/BaseNopTest.cs:110-113]().
4.  **Data Seeding**: The `IInstallationService` is invoked to install default settings, an admin user, and sample data [src/Tests/Nop.Tests/BaseNopTest.cs:115-127]().
5.  **Core Services Prep**: It ensures permissions and themes are initialized before tests run [src/Tests/Nop.Tests/BaseNopTest.cs:129-134]().

### Test Setup Logic
The following diagram illustrates the relationship between the test base and the underlying engine components.

**Test Engine Initialization**
```mermaid
graph TD
    subgraph "Test Execution Space"
        "BaseNopTest"["BaseNopTest (Static Constructor)"]
    end

    subgraph "Infrastructure Space"
        "NopEngine"["NopEngine.ConfigureServices()"]
        "NopStartup"["NopStartup.ConfigureServices()"]
        "IDataProvider"["IDataProvider.CreateDatabase()"]
    end

    subgraph "Data Space"
        "SQLite"["SQLite In-Memory / File"]
        "IInstallationService"["IInstallationService.InstallAsync()"]
    end

    "BaseNopTest" --> "NopEngine"
    "NopEngine" --> "NopStartup"
    "BaseNopTest" --> "IDataProvider"
    "IDataProvider" --> "SQLite"
    "BaseNopTest" --> "IInstallationService"
    "IInstallationService" --> "SQLite"
```
Sources: [src/Tests/Nop.Tests/BaseNopTest.cs:108-135](), [src/Presentation/Nop.Web.Framework/Infrastructure/NopStartup.cs:72-129]()

## In-Memory Data Access

For testing, nopCommerce typically utilizes the `SqLiteNopDataProvider` (configured via `DataProviderType.Sqlite`). This allows for high-speed database operations without the overhead of a full SQL Server instance.

*   **Database Lifecycle**: The database is created and migrations are run during the `Init()` phase of the test [src/Tests/Nop.Tests/BaseNopTest.cs:112-113]().
*   **Isolation**: Each test run can operate against a fresh SQLite instance, ensuring no data leakage between test sessions.

## Service Registration in Tests

The `NopStartup` class is responsible for the bulk of service registrations [src/Presentation/Nop.Web.Framework/Infrastructure/NopStartup.cs:65-66](). In a test environment, `BaseNopTest` overrides or supplements these registrations to handle test-specific requirements:

*   **File Provider**: A `NopFileProvider` is registered with a mocked `IWebHostEnvironment` pointing to the actual `Nop.Web` project directory to allow tests to access web assets [src/Tests/Nop.Tests/BaseNopTest.cs:173-191]().
*   **HTTP Clients**: Standard `HttpClient` instances are registered with proxy support for external service testing [src/Tests/Nop.Tests/BaseNopTest.cs:194]().
*   **Type Converters**: Custom `GenericListTypeConverter` attributes are added to the `TypeDescriptor` to support list-based settings during tests [src/Tests/Nop.Tests/BaseNopTest.cs:165-168]().

## Caching Test Infrastructure

Testing caching logic requires different managers depending on the scenario. NopCommerce provides several implementations of `IStaticCacheManager`.

### MemoryCacheManager
The default implementation for standard web scenarios. It uses `IMemoryCache` and tracks keys via an `ICacheKeyManager` [src/Libraries/Nop.Core/Caching/MemoryCacheManager.cs:13-25]().
*   **Key Features**: Supports eviction callbacks and cancellation tokens for clearing the entire cache [src/Libraries/Nop.Core/Caching/MemoryCacheManager.cs:49-63]().

### DistributedCacheManager
A base class for distributed scenarios (Redis, SQL Server). In tests, `MemoryDistributedCacheManager` is often used to simulate distributed behavior using local memory [src/Libraries/Nop.Core/Caching/DistributedCacheManager.cs:12-28]().
*   **Data Flow**: It manages a local `IConcurrentCollection` for performance while synchronizing with the `IDistributedCache` [src/Libraries/Nop.Core/Caching/DistributedCacheManager.cs:163-191]().

**Caching Logic Flow**
```mermaid
sequenceDiagram
    participant T as Test Case
    participant M as MemoryCacheManager
    participant K as ICacheKeyManager
    participant C as IMemoryCache

    T->>M: GetAsync(key, acquire)
    M->>C: TryGetValue(key)
    alt is not in cache
        M->>T: Invoke acquire()
        T-->>M: return data
        M->>K: AddKey(key)
        M->>C: Set(key, data, options)
    else is in cache
        C-->>M: return data
    end
    M-->>T: return data
```
Sources: [src/Libraries/Nop.Core/Caching/MemoryCacheManager.cs:132-165](), [src/Libraries/Nop.Core/Caching/CacheKeyManager.cs:1-10]()

## Test Conventions and Helpers

### Property Comparison
The `PropertiesShouldEqual` helper is extensively used to compare domain entities with their corresponding ViewModels or DTOs [src/Tests/Nop.Tests/BaseNopTest.cs:137-159](). It uses reflection to iterate through properties, allowing for a "filter" list of properties to ignore (such as IDs or dates that might differ).

### Service Retrieval
Tests access the DI container through the `GetService<T>` method (inherited from `BaseNopTest`), which resolves instances from the internal `_serviceProvider` [src/Tests/Nop.Tests/BaseNopTest.cs:106]().

| Feature | Class/Method | Description |
| :--- | :--- | :--- |
| **Service Resolution** | `GetService<T>()` | Resolves services from the test IoC container. |
| **Mocking** | `Moq` | Used for `IWebHostEnvironment`, `IHtmlHelper`, and `IHttpContextAccessor`. |
| **Assertions** | `AwesomeAssertions` | Fluent API for verifying test results. |
| **In-Memory DB** | `SqLiteNopDataProvider` | High-speed data provider for isolated tests. |

Sources: [src/Tests/Nop.Tests/BaseNopTest.cs:137-159](), [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/ProductModelFactoryTests.cs:44-51]()

---

# Page: Service and Factory Tests

# Service and Factory Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Presentation/Nop.Web/Factories/CountryModelFactory.cs](src/Presentation/Nop.Web/Factories/CountryModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/ICatalogModelFactory.cs](src/Presentation/Nop.Web/Factories/ICatalogModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/ICountryModelFactory.cs](src/Presentation/Nop.Web/Factories/ICountryModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/IProductModelFactory.cs](src/Presentation/Nop.Web/Factories/IProductModelFactory.cs)
- [src/Presentation/Nop.Web/Models/Directory/StateProvinceModel.cs](src/Presentation/Nop.Web/Models/Directory/StateProvinceModel.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Affiliates/AffiliateServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Affiliates/AffiliateServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Blogs/BlogServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Blogs/BlogServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Catalog/PriceCalculationServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Catalog/PriceCalculationServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Catalog/PriceFormatterTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Catalog/PriceFormatterTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Common/NopLinksDefaultsTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Common/NopLinksDefaultsTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Configuration/SettingServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Configuration/SettingServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Directory/CurrencyServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Directory/CurrencyServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Directory/MeasureServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Directory/MeasureServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Discounts/DiscountServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Discounts/DiscountServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Discounts/TestDiscountRequirementRule.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Discounts/TestDiscountRequirementRule.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/ExportImport/ExportManagerTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/ExportImport/ExportManagerTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Helpers/DateTimeHelperTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Helpers/DateTimeHelperTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Localization/LocalizationServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Localization/LocalizationServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Messages/CampaignServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Messages/CampaignServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Messages/EmailSenderTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Messages/EmailSenderTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Messages/MessageTemplateServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Messages/MessageTemplateServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Messages/NewsLetterSubscriptionServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Messages/NewsLetterSubscriptionServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Messages/QueuedEmailServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Messages/QueuedEmailServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Messages/WorkflowMessageServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Messages/WorkflowMessageServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Orders/OrderTotalCalculationServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Orders/OrderTotalCalculationServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/ScheduleTasks/TaskSchedulerTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/ScheduleTasks/TaskSchedulerTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Stores/StoreServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Stores/StoreServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Tax/TaxServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Tax/TaxServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/AddressModelFactoryTests.cs](src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/AddressModelFactoryTests.cs)
- [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/BlogModelFactoryTests.cs](src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/BlogModelFactoryTests.cs)
- [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CatalogModelFactoryBaseTests.cs](src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CatalogModelFactoryBaseTests.cs)
- [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CatalogModelFactorySpecialTests.cs](src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CatalogModelFactorySpecialTests.cs)
- [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CheckoutModelFactoryTests.cs](src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CheckoutModelFactoryTests.cs)
- [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CountryModelFactoryTests.cs](src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CountryModelFactoryTests.cs)
- [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CustomerModelFactoryTests.cs](src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CustomerModelFactoryTests.cs)
- [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/ProductModelFactoryTests.cs](src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/ProductModelFactoryTests.cs)
- [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/ShoppingCartModelFactoryTests.cs](src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/ShoppingCartModelFactoryTests.cs)

</details>



Service and Factory tests in nopCommerce validate the core business logic and the preparation of data models for the frontend. These tests ensure that critical operations—such as price calculations, tax application, order total summations, and data exports—function correctly across various configurations.

## Calculation and Financial Service Tests

The calculation services represent the most complex business logic in the system. These tests verify the interaction between products, discounts, taxes, and customer-specific settings.

### Order Total and Price Calculation
`OrderTotalCalculationServiceTests` and `PriceCalculationServiceTests` validate the final amounts charged to customers. These tests often involve setting up complex scenarios including checkout attributes, tiered pricing, and multiple discounts.

*   **Subtotal Validation**: Tests like `CanGetShoppingCartSubTotalExcludingTax` verify that the service correctly sums product prices while respecting tax-exempt statuses or "tax inclusive" settings [src/Tests/Nop.Tests/Nop.Services.Tests/Orders/OrderTotalCalculationServiceTests.cs:176-184]().
*   **Price Formatting**: `PriceFormatterTests` ensures that currency symbols, decimal places, and tax suffixes (e.g., "incl tax") are applied according to the `Currency` and `Language` settings [src/Tests/Nop.Tests/Nop.Services.Tests/Catalog/PriceFormatterTests.cs:63-69]().

### Tax Service
`TaxServiceTests` focus on the integration with tax providers and the logic for determining taxability.

*   **Provider Management**: Tests verify that the `TaxPluginManager` can load the primary tax provider and individual plugins by system name [src/Tests/Nop.Tests/Nop.Services.Tests/Tax/TaxServiceTests.cs:77-89]().
*   **VAT Validation**: The system tests VAT number status checks (Valid, Invalid, Unknown) against external-facing logic [src/Tests/Nop.Tests/Nop.Services.Tests/Tax/TaxServiceTests.cs:149-158]().

### Data Flow: Order Total Calculation
The following diagram illustrates how the `OrderTotalCalculationService` aggregates data during a test execution.

**Order Total Data Flow**
```mermaid
graph TD
    subgraph "Test Setup Space"
        "Product_Entity"["Product (Price: 207.00)"]
        "Customer_Entity"["Customer (Admin)"]
        "Discount_Entity"["Discount (OrderSubTotal)"]
    end

    subgraph "Code Entity Space"
        "IOrderTotalCalculationService"["OrderTotalCalculationService.GetShoppingCartSubTotalAsync"]
        "IShoppingCartService"["ShoppingCartService.GetShoppingCartAsync"]
        "ITaxService"["TaxService.GetProductPriceAsync"]
    end

    "Customer_Entity" --> "IShoppingCartService"
    "Product_Entity" --> "IShoppingCartService"
    "IShoppingCartService" -- "List<ShoppingCartItem>" --> "IOrderTotalCalculationService"
    "IOrderTotalCalculationService" --> "ITaxService"
    "Discount_Entity" -- "Applied to" --> "IOrderTotalCalculationService"
    "IOrderTotalCalculationService" -- "Returns" --> "Subtotal_Result"["Subtotal (Excl/Incl Tax)"]
```
Sources: [src/Tests/Nop.Tests/Nop.Services.Tests/Orders/OrderTotalCalculationServiceTests.cs:46-90](), [src/Tests/Nop.Tests/Nop.Services.Tests/Tax/TaxServiceTests.cs:102-115]()

---

## Messaging and Localization Tests

### Workflow Message Service
`WorkflowMessageServiceTests` ensure that system-triggered emails (e.g., "Order Placed", "Customer Registered") are correctly queued in the database.

*   **Queue Verification**: Tests use a `TruncateAsync` on the `QueuedEmail` repository before execution to ensure the service successfully inserts exactly the expected number of email records [src/Tests/Nop.Tests/Nop.Services.Tests/Messages/WorkflowMessageServiceTests.cs:124-140]().
*   **Template Activation**: The setup logic ensures that `MessageTemplate` records are set to `IsActive = true` so that the workflow logic doesn't skip them during the test [src/Tests/Nop.Tests/Nop.Services.Tests/Messages/WorkflowMessageServiceTests.cs:105-110]().

### Localization Service
`LocalizationServiceTests` validate the management of `LocaleStringResource` entities.

*   **Case Sensitivity**: Tests confirm that resource keys are case-insensitive (ignoring case when adding/updating) while resource values preserve their casing [src/Tests/Nop.Tests/Nop.Services.Tests/Localization/LocalizationServiceTests.cs:63-73]().
*   **Batch Operations**: Validates the ability to delete resources by prefix, which is a common operation during plugin uninstallation [src/Tests/Nop.Tests/Nop.Services.Tests/Localization/LocalizationServiceTests.cs:132-147]().

Sources: [src/Tests/Nop.Tests/Nop.Services.Tests/Messages/WorkflowMessageServiceTests.cs:46-51](), [src/Tests/Nop.Tests/Nop.Services.Tests/Localization/LocalizationServiceTests.cs:11-17]()

---

## Export and Import Tests

The `ExportManagerTests` verify the integrity of data exported to Excel/XML formats.

*   **Property Mapping**: A utility method `PropertiesShouldEqual` is used to compare entity properties (like `Product.Name`) against the values stored in the exported `XLWorkbook` [src/Tests/Nop.Tests/Nop.Services.Tests/ExportImport/ExportManagerTests.cs:107-167]().
*   **Advanced Mode**: Tests toggle "Advanced Mode" for categories and manufacturers via `IGenericAttributeService` to ensure all metadata columns are correctly included in the export [src/Tests/Nop.Tests/Nop.Services.Tests/ExportImport/ExportManagerTests.cs:76-84]().

Sources: [src/Tests/Nop.Tests/Nop.Services.Tests/ExportImport/ExportManagerTests.cs:29-51]()

---

## Public Factory Tests

Factories in the `Nop.Web` layer are responsible for transforming domain entities into ViewModels. Factory tests ensure that all UI-required properties are populated correctly.

### Catalog and Product Model Factories
`CatalogModelFactoryBaseTests` and `ProductModelFactoryTests` cover the preparation of category, manufacturer, and product details.

*   **Breadcrumbs**: Tests verify that `PrepareCategoryModelAsync` correctly generates the navigation path (e.g., "Computers > Notebooks") [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CatalogModelFactoryBaseTests.cs:77-91]().
*   **Template Paths**: Confirms that the factory returns the correct view path (e.g., `CategoryTemplate.ProductsInGridOrLines`) based on the template ID assigned to the entity [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CatalogModelFactoryBaseTests.cs:104-111]().
*   **Review Preparation**: `PrepareProductReviewsModelAsync` is tested to ensure it retrieves existing reviews and associates them with the correct product ID [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/ProductModelFactoryTests.cs:106-115]().

### Checkout and Country Factories
*   **Address Selection**: `CheckoutModelFactoryTests` verify that billing and shipping address models include existing customer addresses and respect settings like `ShipToSameAddress` [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CheckoutModelFactoryTests.cs:105-121]().
*   **State/Province Loading**: `CountryModelFactoryTests` ensure that calling `GetStatesByCountryIdAsync` returns the correct list of states for a country (e.g., Canada) and handles countries without states by returning an "Other" option [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CountryModelFactoryTests.cs:28-49]().

### Mapping: Domain Entity to Model Factory
This diagram shows how Domain Entities are passed into Factories to produce UI Models.

**Model Factory Mapping**
```mermaid
graph LR
    subgraph "Domain Layer"
        "Category_Ent"["Category (Entity)"]
        "Product_Ent"["Product (Entity)"]
        "Country_Ent"["Country (Entity)"]
    end

    subgraph "Factory Layer"
        "ICatalogModelFactory"["ICatalogModelFactory.PrepareCategoryModelAsync"]
        "IProductModelFactory"["IProductModelFactory.PrepareProductDetailsModelAsync"]
        "ICountryModelFactory"["ICountryModelFactory.GetStatesByCountryIdAsync"]
    end

    subgraph "Web Model Space"
        "CategoryModel"["CategoryModel (ViewModel)"]
        "ProductDetailsModel"["ProductDetailsModel (ViewModel)"]
        "StateProvinceModel"["StateProvinceModel (JSON/ViewModel)"]
    end

    "Category_Ent" --> "ICatalogModelFactory"
    "ICatalogModelFactory" --> "CategoryModel"
    
    "Product_Ent" --> "IProductModelFactory"
    "IProductModelFactory" --> "ProductDetailsModel"
    
    "Country_Ent" --> "ICountryModelFactory"
    "ICountryModelFactory" --> "StateProvinceModel"
```
Sources: [src/Presentation/Nop.Web/Factories/ICatalogModelFactory.cs:20-42](), [src/Presentation/Nop.Web/Factories/ICountryModelFactory.cs:18-20](), [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/ProductModelFactoryTests.cs:71-85]()

### Summary Table: Key Service Test Classes

| Test Class | Target Service | Key Functionality Tested |
| :--- | :--- | :--- |
| `OrderTotalCalculationServiceTests` | `IOrderTotalCalculationService` | Subtotals, Taxes, Shipping costs, Reward points. |
| `PriceFormatterTests` | `IPriceFormatter` | Currency formatting, Tax suffixes, Rental price strings. |
| `WorkflowMessageServiceTests` | `IWorkflowMessageService` | Email queuing for system events. |
| `LocalizationServiceTests` | `ILocalizationService` | Resource CRUD, case sensitivity, language overrides. |
| `CatalogModelFactoryBaseTests` | `ICatalogModelFactory` | Category navigation, search results, homepage categories. |
| `CheckoutModelFactoryTests` | `ICheckoutModelFactory` | Shipping/Payment method selection, Reward point application. |

Sources: [src/Tests/Nop.Tests/Nop.Services.Tests/Orders/OrderTotalCalculationServiceTests.cs:26-37](), [src/Tests/Nop.Tests/Nop.Services.Tests/Catalog/PriceFormatterTests.cs:17-18](), [src/Tests/Nop.Tests/Nop.Services.Tests/Messages/WorkflowMessageServiceTests.cs:48-51](), [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CatalogModelFactoryBaseTests.cs:16-31]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [global.json](global.json)
- [src/Libraries/Nop.Core/Domain/Blogs/BlogPost.cs](src/Libraries/Nop.Core/Domain/Blogs/BlogPost.cs)
- [src/Libraries/Nop.Core/Domain/Catalog/CatalogSettings.cs](src/Libraries/Nop.Core/Domain/Catalog/CatalogSettings.cs)
- [src/Libraries/Nop.Core/Domain/Catalog/Product.cs](src/Libraries/Nop.Core/Domain/Catalog/Product.cs)
- [src/Libraries/Nop.Core/Domain/Catalog/SpecificationAttribute.cs](src/Libraries/Nop.Core/Domain/Catalog/SpecificationAttribute.cs)
- [src/Libraries/Nop.Core/Domain/Common/Address.cs](src/Libraries/Nop.Core/Domain/Common/Address.cs)
- [src/Libraries/Nop.Core/Domain/Common/AdminAreaSettings.cs](src/Libraries/Nop.Core/Domain/Common/AdminAreaSettings.cs)
- [src/Libraries/Nop.Core/Domain/Common/SearchTerm.cs](src/Libraries/Nop.Core/Domain/Common/SearchTerm.cs)
- [src/Libraries/Nop.Core/Domain/Customers/Customer.cs](src/Libraries/Nop.Core/Domain/Customers/Customer.cs)
- [src/Libraries/Nop.Core/Domain/Customers/CustomerRole.cs](src/Libraries/Nop.Core/Domain/Customers/CustomerRole.cs)
- [src/Libraries/Nop.Core/Domain/Messages/AdditionalTokensAddedEvent.cs](src/Libraries/Nop.Core/Domain/Messages/AdditionalTokensAddedEvent.cs)
- [src/Libraries/Nop.Core/Domain/Messages/Campaign.cs](src/Libraries/Nop.Core/Domain/Messages/Campaign.cs)
- [src/Libraries/Nop.Core/Domain/Messages/CampaignAdditionalTokensAddedEvent.cs](src/Libraries/Nop.Core/Domain/Messages/CampaignAdditionalTokensAddedEvent.cs)
- [src/Libraries/Nop.Core/Domain/Messages/MessageTemplateSystemNames.cs](src/Libraries/Nop.Core/Domain/Messages/MessageTemplateSystemNames.cs)
- [src/Libraries/Nop.Core/Domain/Security/AclRecord.cs](src/Libraries/Nop.Core/Domain/Security/AclRecord.cs)
- [src/Libraries/Nop.Core/Domain/Security/PermissionRecord.cs](src/Libraries/Nop.Core/Domain/Security/PermissionRecord.cs)
- [src/Libraries/Nop.Core/Domain/Stores/StoreMapping.cs](src/Libraries/Nop.Core/Domain/Stores/StoreMapping.cs)
- [src/Libraries/Nop.Core/Domain/Topics/Topic.cs](src/Libraries/Nop.Core/Domain/Topics/Topic.cs)
- [src/Libraries/Nop.Core/Nop.Core.csproj](src/Libraries/Nop.Core/Nop.Core.csproj)
- [src/Libraries/Nop.Data/DataProviderManager.cs](src/Libraries/Nop.Data/DataProviderManager.cs)
- [src/Libraries/Nop.Data/DataProviderType.cs](src/Libraries/Nop.Data/DataProviderType.cs)
- [src/Libraries/Nop.Data/Extensions/MigrationRunnerBuilderExtensions.cs](src/Libraries/Nop.Data/Extensions/MigrationRunnerBuilderExtensions.cs)
- [src/Libraries/Nop.Data/Mapping/Builders/Common/SearchTermBuilder.cs](src/Libraries/Nop.Data/Mapping/Builders/Common/SearchTermBuilder.cs)
- [src/Libraries/Nop.Data/Migrations/IMigrationManager.cs](src/Libraries/Nop.Data/Migrations/IMigrationManager.cs)
- [src/Libraries/Nop.Data/Migrations/MigrationManager.cs](src/Libraries/Nop.Data/Migrations/MigrationManager.cs)
- [src/Libraries/Nop.Data/Migrations/MigrationVersionInfo.cs](src/Libraries/Nop.Data/Migrations/MigrationVersionInfo.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo460/DataMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo460/DataMigration.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo500/SearchTermMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo500/SearchTermMigration.cs)
- [src/Libraries/Nop.Data/Nop.Data.csproj](src/Libraries/Nop.Data/Nop.Data.csproj)
- [src/Libraries/Nop.Data/NopDataSettingsDefaults.cs](src/Libraries/Nop.Data/NopDataSettingsDefaults.cs)
- [src/Libraries/Nop.Data/NopDbStartup.cs](src/Libraries/Nop.Data/NopDbStartup.cs)
- [src/Libraries/Nop.Services/Blogs/BlogService.cs](src/Libraries/Nop.Services/Blogs/BlogService.cs)
- [src/Libraries/Nop.Services/Blogs/IBlogService.cs](src/Libraries/Nop.Services/Blogs/IBlogService.cs)
- [src/Libraries/Nop.Services/Catalog/CategoryService.cs](src/Libraries/Nop.Services/Catalog/CategoryService.cs)
- [src/Libraries/Nop.Services/Catalog/CopyProductService.cs](src/Libraries/Nop.Services/Catalog/CopyProductService.cs)
- [src/Libraries/Nop.Services/Catalog/ICategoryService.cs](src/Libraries/Nop.Services/Catalog/ICategoryService.cs)
- [src/Libraries/Nop.Services/Catalog/IManufacturerService.cs](src/Libraries/Nop.Services/Catalog/IManufacturerService.cs)
- [src/Libraries/Nop.Services/Catalog/IProductService.cs](src/Libraries/Nop.Services/Catalog/IProductService.cs)
- [src/Libraries/Nop.Services/Catalog/ManufacturerService.cs](src/Libraries/Nop.Services/Catalog/ManufacturerService.cs)
- [src/Libraries/Nop.Services/Catalog/ProductService.cs](src/Libraries/Nop.Services/Catalog/ProductService.cs)
- [src/Libraries/Nop.Services/Common/Caching/SearchTermCacheEventConsumer.cs](src/Libraries/Nop.Services/Common/Caching/SearchTermCacheEventConsumer.cs)
- [src/Libraries/Nop.Services/Common/IPdfService.cs](src/Libraries/Nop.Services/Common/IPdfService.cs)
- [src/Libraries/Nop.Services/Common/ISearchTermService.cs](src/Libraries/Nop.Services/Common/ISearchTermService.cs)
- [src/Libraries/Nop.Services/Common/PdfService.cs](src/Libraries/Nop.Services/Common/PdfService.cs)
- [src/Libraries/Nop.Services/Common/SearchTermService.cs](src/Libraries/Nop.Services/Common/SearchTermService.cs)
- [src/Libraries/Nop.Services/Customers/CustomerService.cs](src/Libraries/Nop.Services/Customers/CustomerService.cs)
- [src/Libraries/Nop.Services/Customers/ICustomerService.cs](src/Libraries/Nop.Services/Customers/ICustomerService.cs)
- [src/Libraries/Nop.Services/Directory/CountryService.cs](src/Libraries/Nop.Services/Directory/CountryService.cs)
- [src/Libraries/Nop.Services/Directory/IStateProvinceService.cs](src/Libraries/Nop.Services/Directory/IStateProvinceService.cs)
- [src/Libraries/Nop.Services/Directory/NopDirectoryDefaults.cs](src/Libraries/Nop.Services/Directory/NopDirectoryDefaults.cs)
- [src/Libraries/Nop.Services/Directory/StateProvinceService.cs](src/Libraries/Nop.Services/Directory/StateProvinceService.cs)
- [src/Libraries/Nop.Services/ExportImport/ExportManager.cs](src/Libraries/Nop.Services/ExportImport/ExportManager.cs)
- [src/Libraries/Nop.Services/ExportImport/ExportProductAttribute.cs](src/Libraries/Nop.Services/ExportImport/ExportProductAttribute.cs)
- [src/Libraries/Nop.Services/ExportImport/ExportSpecificationAttribute.cs](src/Libraries/Nop.Services/ExportImport/ExportSpecificationAttribute.cs)
- [src/Libraries/Nop.Services/ExportImport/Help/PropertyByName.cs](src/Libraries/Nop.Services/ExportImport/Help/PropertyByName.cs)
- [src/Libraries/Nop.Services/ExportImport/Help/PropertyManager.cs](src/Libraries/Nop.Services/ExportImport/Help/PropertyManager.cs)
- [src/Libraries/Nop.Services/ExportImport/IExportManager.cs](src/Libraries/Nop.Services/ExportImport/IExportManager.cs)
- [src/Libraries/Nop.Services/ExportImport/IImportManager.cs](src/Libraries/Nop.Services/ExportImport/IImportManager.cs)
- [src/Libraries/Nop.Services/ExportImport/ImportManager.cs](src/Libraries/Nop.Services/ExportImport/ImportManager.cs)
- [src/Libraries/Nop.Services/ExportImport/ImportOrderMetadata.cs](src/Libraries/Nop.Services/ExportImport/ImportOrderMetadata.cs)
- [src/Libraries/Nop.Services/ExportImport/ImportProductMetadata.cs](src/Libraries/Nop.Services/ExportImport/ImportProductMetadata.cs)
- [src/Libraries/Nop.Services/ExportImport/WorkbookMetadata.cs](src/Libraries/Nop.Services/ExportImport/WorkbookMetadata.cs)
- [src/Libraries/Nop.Services/Installation/InstallRequiredData.cs](src/Libraries/Nop.Services/Installation/InstallRequiredData.cs)
- [src/Libraries/Nop.Services/Installation/InstallationService.cs](src/Libraries/Nop.Services/Installation/InstallationService.cs)
- [src/Libraries/Nop.Services/Installation/NopInstallationDefaults.cs](src/Libraries/Nop.Services/Installation/NopInstallationDefaults.cs)
- [src/Libraries/Nop.Services/Messages/CampaignService.cs](src/Libraries/Nop.Services/Messages/CampaignService.cs)
- [src/Libraries/Nop.Services/Messages/ICampaignService.cs](src/Libraries/Nop.Services/Messages/ICampaignService.cs)
- [src/Libraries/Nop.Services/Messages/IMessageTemplateService.cs](src/Libraries/Nop.Services/Messages/IMessageTemplateService.cs)
- [src/Libraries/Nop.Services/Messages/IMessageTokenProvider.cs](src/Libraries/Nop.Services/Messages/IMessageTokenProvider.cs)
- [src/Libraries/Nop.Services/Messages/IWorkflowMessageService.cs](src/Libraries/Nop.Services/Messages/IWorkflowMessageService.cs)
- [src/Libraries/Nop.Services/Messages/MessageTemplateService.cs](src/Libraries/Nop.Services/Messages/MessageTemplateService.cs)
- [src/Libraries/Nop.Services/Messages/MessageTokenProvider.cs](src/Libraries/Nop.Services/Messages/MessageTokenProvider.cs)
- [src/Libraries/Nop.Services/Messages/NopMessageDefaults.cs](src/Libraries/Nop.Services/Messages/NopMessageDefaults.cs)
- [src/Libraries/Nop.Services/Messages/WorkflowMessageService.cs](src/Libraries/Nop.Services/Messages/WorkflowMessageService.cs)
- [src/Libraries/Nop.Services/Nop.Services.csproj](src/Libraries/Nop.Services/Nop.Services.csproj)
- [src/Libraries/Nop.Services/Orders/IOrderReportService.cs](src/Libraries/Nop.Services/Orders/IOrderReportService.cs)
- [src/Libraries/Nop.Services/Orders/IOrderService.cs](src/Libraries/Nop.Services/Orders/IOrderService.cs)
- [src/Libraries/Nop.Services/Orders/IOrderTotalCalculationService.cs](src/Libraries/Nop.Services/Orders/IOrderTotalCalculationService.cs)
- [src/Libraries/Nop.Services/Orders/IShoppingCartService.cs](src/Libraries/Nop.Services/Orders/IShoppingCartService.cs)
- [src/Libraries/Nop.Services/Orders/OrderProcessingService.cs](src/Libraries/Nop.Services/Orders/OrderProcessingService.cs)
- [src/Libraries/Nop.Services/Orders/OrderReportService.cs](src/Libraries/Nop.Services/Orders/OrderReportService.cs)
- [src/Libraries/Nop.Services/Orders/OrderService.cs](src/Libraries/Nop.Services/Orders/OrderService.cs)
- [src/Libraries/Nop.Services/Orders/OrderTotalCalculationService.cs](src/Libraries/Nop.Services/Orders/OrderTotalCalculationService.cs)
- [src/Libraries/Nop.Services/Orders/ShoppingCartService.cs](src/Libraries/Nop.Services/Orders/ShoppingCartService.cs)
- [src/Libraries/Nop.Services/Plugins/BasePlugin.cs](src/Libraries/Nop.Services/Plugins/BasePlugin.cs)
- [src/Libraries/Nop.Services/Plugins/IPlugin.cs](src/Libraries/Nop.Services/Plugins/IPlugin.cs)
- [src/Libraries/Nop.Services/Plugins/IPluginService.cs](src/Libraries/Nop.Services/Plugins/IPluginService.cs)
- [src/Libraries/Nop.Services/Plugins/IPluginsInfo.cs](src/Libraries/Nop.Services/Plugins/IPluginsInfo.cs)
- [src/Libraries/Nop.Services/Plugins/PluginDescriptor.cs](src/Libraries/Nop.Services/Plugins/PluginDescriptor.cs)
- [src/Libraries/Nop.Services/Plugins/PluginDescriptorBaseInfo.cs](src/Libraries/Nop.Services/Plugins/PluginDescriptorBaseInfo.cs)
- [src/Libraries/Nop.Services/Plugins/PluginIncompatibleType.cs](src/Libraries/Nop.Services/Plugins/PluginIncompatibleType.cs)
- [src/Libraries/Nop.Services/Plugins/PluginLoadedAssemblyInfo.cs](src/Libraries/Nop.Services/Plugins/PluginLoadedAssemblyInfo.cs)
- [src/Libraries/Nop.Services/Plugins/PluginService.cs](src/Libraries/Nop.Services/Plugins/PluginService.cs)
- [src/Libraries/Nop.Services/Plugins/PluginsInfo.cs](src/Libraries/Nop.Services/Plugins/PluginsInfo.cs)
- [src/Libraries/Nop.Services/Security/IPermissionService.cs](src/Libraries/Nop.Services/Security/IPermissionService.cs)
- [src/Libraries/Nop.Services/Security/PermissionService.cs](src/Libraries/Nop.Services/Security/PermissionService.cs)
- [src/Libraries/Nop.Services/Shipping/NopShippingDefaults.cs](src/Libraries/Nop.Services/Shipping/NopShippingDefaults.cs)
- [src/Libraries/Nop.Services/Topics/ITopicService.cs](src/Libraries/Nop.Services/Topics/ITopicService.cs)
- [src/Libraries/Nop.Services/Topics/NopTopicDefaults.cs](src/Libraries/Nop.Services/Topics/NopTopicDefaults.cs)
- [src/Libraries/Nop.Services/Topics/TopicService.cs](src/Libraries/Nop.Services/Topics/TopicService.cs)
- [src/Plugins/Nop.Plugin.ExternalAuth.Facebook/Nop.Plugin.ExternalAuth.Facebook.csproj](src/Plugins/Nop.Plugin.ExternalAuth.Facebook/Nop.Plugin.ExternalAuth.Facebook.csproj)
- [src/Plugins/Nop.Plugin.ExternalAuth.Facebook/plugin.json](src/Plugins/Nop.Plugin.ExternalAuth.Facebook/plugin.json)
- [src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ApplicationPartManagerExtensions.cs](src/Presentation/Nop.Web.Framework/Infrastructure/Extensions/ApplicationPartManagerExtensions.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo460/LocalizationMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo460/LocalizationMigration.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo460/SettingMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo460/SettingMigration.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo490/LocalizationMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo490/LocalizationMigration.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo490/SettingMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo490/SettingMigration.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo500/LocalizationMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo500/LocalizationMigration.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo500/SettingMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo500/SettingMigration.cs)
- [src/Presentation/Nop.Web.Framework/Nop.Web.Framework.csproj](src/Presentation/Nop.Web.Framework/Nop.Web.Framework.csproj)
- [src/Presentation/Nop.Web.Framework/TagHelpers/Admin/NopNestedSettingTagHelper.cs](src/Presentation/Nop.Web.Framework/TagHelpers/Admin/NopNestedSettingTagHelper.cs)
- [src/Presentation/Nop.Web/App_Data/Localization/defaultResources.nopres.xml](src/Presentation/Nop.Web/App_Data/Localization/defaultResources.nopres.xml)
- [src/Presentation/Nop.Web/Areas/Admin/Controllers/SettingController.cs](src/Presentation/Nop.Web/Areas/Admin/Controllers/SettingController.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/MessageTemplateModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/MessageTemplateModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/SecurityModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/SecurityModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/SettingModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/SettingModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Infrastructure/Mapper/AdminMapperConfiguration.cs](src/Presentation/Nop.Web/Areas/Admin/Infrastructure/Mapper/AdminMapperConfiguration.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Messages/MessageTemplateSearchModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Messages/MessageTemplateSearchModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Settings/AppSettingsModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Settings/AppSettingsModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Settings/CatalogSettingsModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Settings/CatalogSettingsModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Views/MessageTemplate/List.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/MessageTemplate/List.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Security/PermissionEditPopup.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Security/PermissionEditPopup.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Setting/AppSettings.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Setting/AppSettings.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Setting/Catalog.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Setting/Catalog.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Setting/_GeneralCommon.Sitemap.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Setting/_GeneralCommon.Sitemap.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/EditorTemplates/RichEditor.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/EditorTemplates/RichEditor.cshtml)
- [src/Presentation/Nop.Web/Controllers/BlogController.cs](src/Presentation/Nop.Web/Controllers/BlogController.cs)
- [src/Presentation/Nop.Web/Controllers/CatalogController.cs](src/Presentation/Nop.Web/Controllers/CatalogController.cs)
- [src/Presentation/Nop.Web/Controllers/CheckoutController.cs](src/Presentation/Nop.Web/Controllers/CheckoutController.cs)
- [src/Presentation/Nop.Web/Controllers/CommonController.cs](src/Presentation/Nop.Web/Controllers/CommonController.cs)
- [src/Presentation/Nop.Web/Controllers/CustomerController.cs](src/Presentation/Nop.Web/Controllers/CustomerController.cs)
- [src/Presentation/Nop.Web/Controllers/OrderController.cs](src/Presentation/Nop.Web/Controllers/OrderController.cs)
- [src/Presentation/Nop.Web/Controllers/PrivateMessagesController.cs](src/Presentation/Nop.Web/Controllers/PrivateMessagesController.cs)
- [src/Presentation/Nop.Web/Controllers/ProductController.cs](src/Presentation/Nop.Web/Controllers/ProductController.cs)
- [src/Presentation/Nop.Web/Controllers/ProfileController.cs](src/Presentation/Nop.Web/Controllers/ProfileController.cs)
- [src/Presentation/Nop.Web/Controllers/ReturnRequestController.cs](src/Presentation/Nop.Web/Controllers/ReturnRequestController.cs)
- [src/Presentation/Nop.Web/Controllers/ShoppingCartController.cs](src/Presentation/Nop.Web/Controllers/ShoppingCartController.cs)
- [src/Presentation/Nop.Web/Controllers/TopicController.cs](src/Presentation/Nop.Web/Controllers/TopicController.cs)
- [src/Presentation/Nop.Web/Controllers/VendorController.cs](src/Presentation/Nop.Web/Controllers/VendorController.cs)
- [src/Presentation/Nop.Web/Factories/CatalogModelFactory.cs](src/Presentation/Nop.Web/Factories/CatalogModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/CheckoutModelFactory.cs](src/Presentation/Nop.Web/Factories/CheckoutModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/ICheckoutModelFactory.cs](src/Presentation/Nop.Web/Factories/ICheckoutModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/ProductModelFactory.cs](src/Presentation/Nop.Web/Factories/ProductModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/ShoppingCartModelFactory.cs](src/Presentation/Nop.Web/Factories/ShoppingCartModelFactory.cs)
- [src/Presentation/Nop.Web/Infrastructure/Cache/ModelCacheEventConsumer.cs](src/Presentation/Nop.Web/Infrastructure/Cache/ModelCacheEventConsumer.cs)
- [src/Presentation/Nop.Web/Models/Checkout/OnePageCheckoutModel.cs](src/Presentation/Nop.Web/Models/Checkout/OnePageCheckoutModel.cs)
- [src/Presentation/Nop.Web/Models/Common/PagerModel.cs](src/Presentation/Nop.Web/Models/Common/PagerModel.cs)
- [src/Presentation/Nop.Web/Nop.Web.csproj](src/Presentation/Nop.Web/Nop.Web.csproj)
- [src/Presentation/Nop.Web/Themes/DefaultClean/Content/css/styles.css](src/Presentation/Nop.Web/Themes/DefaultClean/Content/css/styles.css)
- [src/Presentation/Nop.Web/Themes/DefaultClean/Content/css/styles.rtl.css](src/Presentation/Nop.Web/Themes/DefaultClean/Content/css/styles.rtl.css)
- [src/Presentation/Nop.Web/Views/Product/_ProductAttributes.cshtml](src/Presentation/Nop.Web/Views/Product/_ProductAttributes.cshtml)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Localization/LocalizedEntityServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Localization/LocalizedEntityServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Tests.csproj](src/Tests/Nop.Tests/Nop.Tests.csproj)

</details>



This glossary defines technical terms, domain concepts, and architectural patterns specific to the nopCommerce codebase. It is intended to assist onboarding engineers in navigating the multi-layered solution and understanding the relationships between business logic and implementation.

## Architectural Concepts

### Engine and EngineContext
The "Engine" is the heart of the nopCommerce application, responsible for managing dependency injection and application lifecycle. `NopEngine` implements `IEngine` and is accessed globally via the static `EngineContext`.

*   **Implementation:** `NopEngine` handles service discovery and container configuration using Autofac [src/Libraries/Nop.Core/Nop.Core.csproj:15-15]().
*   **Data Flow:** During startup, `NopEngine.ConfigureServices` is called to register all dependencies [src/Presentation/Nop.Web.Framework/Nop.Web.Framework.csproj:25-25]().

### Plugin System
nopCommerce uses a modular architecture where features (Payments, Shipping, Tax, Widgets) are implemented as plugins.
*   **Plugin Descriptor:** Every plugin must contain a `plugin.json` file defining its metadata [src/Presentation/Nop.Web/Nop.Web.csproj:71-71]().
*   **Base Classes:** Plugins typically inherit from `BasePlugin` and implement interfaces like `IPaymentMethod` or `IShippingRateComputationMethod`.
*   **Isolation:** During build, the system cleans up unnecessary assemblies from plugin folders to prevent version conflicts [src/Presentation/Nop.Web/Nop.Web.csproj:66-87]().

### Widget Zones
Predefined injection points in Razor views where plugins or core components can render HTML content without modifying the view file directly.
*   **Usage:** Often used for tracking scripts (Google Analytics) or UI enhancements (Swiper Slider).

---

## Core Domain Entities

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Customer** | Represents any user of the system (Guest, Registered, Administrator, Vendor). | [src/Libraries/Nop.Core/Domain/Customers/Customer.cs:1-10]() |
| **Store** | Supports multi-tenancy. Settings, products, and prices can be scoped to specific stores. | [src/Libraries/Nop.Core/Domain/Stores/Store.cs]() |
| **Product** | The central entity for the catalog, supporting attributes, tiers, and warehouse tracking. | [src/Libraries/Nop.Services/Catalog/ProductService.cs:26-26]() |
| **Topic** | Static content pages (e.g., "About Us", "Privacy Policy") managed via the Admin panel. | [src/Libraries/Nop.Services/Installation/InstallationService.cs:197-197]() |
| **Slug** | SEO-friendly URL part (e.g., `/build-your-own-computer`). Managed by `UrlRecordService`. | [src/Libraries/Nop.Services/Installation/InstallationService.cs:144-162]() |

---

## Service Layer Jargon

### Factory Pattern (Model Factories)
In nopCommerce, Controllers do not create Models directly. Instead, they use "Factories" to prepare view models. This keeps controllers thin and centralizes logic for populating complex models (like product details with attributes).
*   **Example:** `ProductModelFactory` prepares the `ProductDetailsModel` used by `ProductController` [src/Presentation/Nop.Web/Factories/ProductModelFactory.cs]().

### Generic Attributes
A mechanism to attach arbitrary data to any entity (Customer, Product, etc.) without modifying the database schema.
*   **Service:** `IGenericAttributeService` [src/Presentation/Nop.Web/Controllers/CatalogController.cs:39-39]().

### Localization (LocaleResource)
The system uses XML-based resource files for multi-language support. Resources are stored in the database but initialized from XML.
*   **Resource File:** `defaultResources.nopres.xml` [src/Presentation/Nop.Web/App_Data/Localization/defaultResources.nopres.xml:1-12]() contains keys like `Account.Login`.
*   **Service:** `ILocalizationService` [src/Libraries/Nop.Services/Catalog/ProductService.cs:35-35]().

---

## Data and State Management

### Repository Pattern
nopCommerce abstracts database access using the Repository pattern. It uses `linq2db` as the underlying data provider.
*   **Interface:** `IRepository<T>` [src/Libraries/Nop.Services/Catalog/ProductService.cs:43-43]().
*   **Data Providers:** Supports SQL Server, MySQL, and PostgreSQL [src/Libraries/Nop.Data/Nop.Data.csproj]().

### Contexts
Context objects provide access to the current state of the application for the current request.
*   **IWorkContext:** Provides access to the current Customer, Language, and Currency [src/Presentation/Nop.Web/Controllers/CatalogController.cs:52-52]().
*   **IStoreContext:** Provides access to the current Store being browsed [src/Presentation/Nop.Web/Controllers/CatalogController.cs:48-48]().

---

## Technical Mapping Diagrams

### Request to Business Logic Mapping
This diagram shows how a natural language request (e.g., "View Category") maps to specific code entities and data flows.

```mermaid
graph TD
    User["User Request: GET /computers"] --> Router["SlugRouteTransformer / GenericUrlRouteProvider"]
    Router --> Controller["CatalogController.Category(categoryId)"]
    Controller --> Service["CategoryService.GetCategoryByIdAsync(id)"]
    Controller --> Factory["CatalogModelFactory.PrepareCategoryModelAsync(...)"]
    Factory --> Cache["IStaticCacheManager (Check Cache)"]
    Service --> Repo["IRepository<Category>"]
    Repo --> DB[("Database Table: Category")]
    
    subgraph "Natural Language Space"
    User
    end
    
    subgraph "Code Entity Space"
    Controller
    Service
    Factory
    Repo
    end
```
**Sources:** [src/Presentation/Nop.Web/Controllers/CatalogController.cs:117-138](), [src/Libraries/Nop.Services/Catalog/CategoryService.cs](), [src/Presentation/Nop.Web/Factories/CatalogModelFactory.cs]().

### Order Placement Workflow
Associates the domain concept of "Checkout" with the internal services responsible for calculation and processing.

```mermaid
graph LR
    subgraph "Public Store UI"
    BTN["'Confirm Order' Button"]
    end

    subgraph "Order Processing Logic"
    OPS["OrderProcessingService.PlaceOrderAsync"]
    OTCS["OrderTotalCalculationService"]
    PCS["PriceCalculationService"]
    WMS["WorkflowMessageService"]
    end

    subgraph "External/Data"
    PM["IPaymentMethod (Plugin)"]
    DB_O[("Table: Order")]
    end

    BTN --> OPS
    OPS --> PCS
    OPS --> OTCS
    OPS --> PM
    OPS --> DB_O
    OPS --> WMS
```
**Sources:** [src/Libraries/Nop.Services/Orders/OrderProcessingService.cs:40-91](), [src/Libraries/Nop.Services/Orders/OrderTotalCalculationService.cs](), [src/Libraries/Nop.Services/Messages/WorkflowMessageService.cs]().

---

## Common Abbreviations

*   **ACL:** Access Control List. Managed via `IAclService` [src/Presentation/Nop.Web/Controllers/CatalogController.cs:33-33]().
*   **DTO:** Data Transfer Object. In nopCommerce, these are typically the `Models` found in the `Nop.Web.Models` namespace.
*   **ORM:** Object-Relational Mapping. Handled by `linq2db` within the `Nop.Data` project.
*   **RSS:** Rich Site Summary. nopCommerce generates RSS feeds for catalog items [src/Presentation/Nop.Web/Controllers/CatalogController.cs:8-8]().
*   **RTL:** Right-to-Left. Supported for languages like Arabic/Hebrew via specific CSS files [src/Presentation/Nop.Web/Themes/DefaultClean/Content/css/styles.rtl.css]().

---
**Sources:**
*   Core Project Structure: [src/Presentation/Nop.Web/Nop.Web.csproj:1-26]()
*   Service Definitions: [src/Libraries/Nop.Services/Nop.Services.csproj:1-12]()
*   Controller Logic: [src/Presentation/Nop.Web/Controllers/CatalogController.cs:25-56]()
*   Installation Flow: [src/Libraries/Nop.Services/Installation/InstallationService.cs:175-203]()
*   Localization Data: [src/Presentation/Nop.Web/App_Data/Localization/defaultResources.nopres.xml:1-50]()