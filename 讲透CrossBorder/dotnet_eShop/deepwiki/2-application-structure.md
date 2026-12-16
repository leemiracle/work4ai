<!-- source: DeepWiki mcp.deepwiki.com · repo dotnet/eShop · page 2 Application Structure · fetched 2026-11-17 -->

# Application Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [Directory.Build.props](Directory.Build.props)
- [Directory.Packages.props](Directory.Packages.props)
- [eShop.Web.slnf](eShop.Web.slnf)
- [eShop.slnx](eShop.slnx)
- [src/Catalog.API/Catalog.API.csproj](src/Catalog.API/Catalog.API.csproj)
- [src/Catalog.API/Extensions/Extensions.cs](src/Catalog.API/Extensions/Extensions.cs)
- [src/Catalog.API/Services/CatalogAI.cs](src/Catalog.API/Services/CatalogAI.cs)
- [src/ClientApp/ClientApp.csproj](src/ClientApp/ClientApp.csproj)
- [src/ClientApp/ViewModels/OrderDetailViewModel.cs](src/ClientApp/ViewModels/OrderDetailViewModel.cs)
- [src/HybridApp/Components/Routes.razor](src/HybridApp/Components/Routes.razor)
- [src/HybridApp/HybridApp.csproj](src/HybridApp/HybridApp.csproj)
- [src/WebApp/Extensions/Extensions.cs](src/WebApp/Extensions/Extensions.cs)
- [src/WebApp/WebApp.csproj](src/WebApp/WebApp.csproj)
- [src/eShop.AppHost/Extensions.cs](src/eShop.AppHost/Extensions.cs)
- [src/eShop.AppHost/Program.cs](src/eShop.AppHost/Program.cs)
- [tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj](tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj)

</details>



## Purpose and Scope

This page explains the overall organization of the eShop codebase, including the physical directory structure, project categories, dependency relationships, and common patterns used across projects. This document provides a structural overview of how the code is organized on disk and in the solution.

For detailed information about:
- Solution file structure and project groupings, see [Solution Organization](#2.1)
- Centralized package version management, see [Centralized Package Management](#2.2)
- The shared infrastructure library, see [Service Defaults Library](#2.3)
- The .NET Aspire orchestration configuration, see [Application Host & Orchestration](#3.1)

## High-Level Directory Structure

The eShop repository follows a standard .NET solution structure with clear separation between source code, tests, and configuration:

```
eShop/
├── src/                          # Source projects
│   ├── eShop.AppHost/           # Aspire orchestration host
│   ├── Catalog.API/             # Catalog microservice
│   ├── Basket.API/              # Basket microservice
│   ├── Ordering.API/            # Ordering microservice
│   ├── Identity.API/            # Identity microservice
│   ├── Webhooks.API/            # Webhooks microservice
│   ├── mobile-bff/              # Mobile Backend-for-Frontend
│   ├── OrderProcessor/          # Order processing worker
│   ├── PaymentProcessor/        # Payment processing worker
│   ├── WebApp/                  # Blazor Server web application
│   ├── ClientApp/               # .NET MAUI native mobile app
│   ├── HybridApp/               # MAUI + Blazor hybrid app
│   ├── WebAppComponents/        # Shared Blazor components
│   ├── eShop.ServiceDefaults/   # Shared infrastructure library
│   └── EventBusRabbitMQ/        # Event bus implementation
├── tests/                        # Test projects
│   ├── Basket.UnitTests/
│   ├── Ordering.UnitTests/
│   ├── Ordering.FunctionalTests/
│   ├── Catalog.FunctionalTests/
│   └── ClientApp.UnitTests/
├── Directory.Packages.props      # Central package management
├── Directory.Build.props         # Global MSBuild properties
├── eShop.Web.slnf               # Solution filter for web projects
└── eShop.slnx                    # Main solution file (XML format)
```

**Sources:** [eShop.slnx:1-100](), [Directory.Packages.props:1-97](), [Directory.Build.props:1-21]()

## Project Categories

The eShop codebase organizes projects into distinct functional categories:

```mermaid
graph TB
    subgraph Orchestration["Orchestration Layer"]
        AppHost["eShop.AppHost<br/>(Project Type: Aspire.AppHost.Sdk)"]
    end
    
    subgraph Backend["Backend Services"]
        CatalogAPI["Catalog.API<br/>(ASP.NET Core Web API)"]
        BasketAPI["Basket.API<br/>(ASP.NET Core Web API)"]
        OrderingAPI["Ordering.API<br/>(ASP.NET Core Web API)"]
        IdentityAPI["Identity.API<br/>(ASP.NET Core Web API)"]
        WebhooksAPI["Webhooks.API<br/>(ASP.NET Core Web API)"]
        MobileBFF["mobile-bff<br/>(YARP Proxy)"]
    end
    
    subgraph Workers["Background Workers"]
        OrderProc["OrderProcessor<br/>(Worker Service)"]
        PaymentProc["PaymentProcessor<br/>(Worker Service)"]
    end
    
    subgraph Frontend["Frontend Applications"]
        WebApp["WebApp<br/>(Blazor Server)"]
        ClientApp["ClientApp<br/>(MAUI Multi-Target)"]
        HybridApp["HybridApp<br/>(MAUI + Blazor Hybrid)"]
    end
    
    subgraph Shared["Shared Libraries"]
        ServiceDefaults["eShop.ServiceDefaults<br/>(Class Library)"]
        EventBus["EventBusRabbitMQ<br/>(Class Library)"]
        Components["WebAppComponents<br/>(Razor Class Library)"]
    end
    
    subgraph Tests["Test Projects"]
        UnitTests["*.UnitTests<br/>(MSTest Projects)"]
        FuncTests["*.FunctionalTests<br/>(MSTest + WebApplicationFactory)"]
    end
    
    AppHost -.->|"orchestrates"| Backend
    AppHost -.->|"orchestrates"| Workers
    AppHost -.->|"orchestrates"| Frontend
    
    Backend -->|"uses"| ServiceDefaults
    Backend -->|"uses"| EventBus
    Workers -->|"uses"| ServiceDefaults
    Workers -->|"uses"| EventBus
    WebApp -->|"uses"| ServiceDefaults
    WebApp -->|"uses"| Components
    HybridApp -->|"uses"| Components
    
    Tests -.->|"tests"| Backend
    Tests -.->|"tests"| Frontend
```

**Sources:** [src/eShop.AppHost/Program.cs:23-77](), [src/Catalog.API/Catalog.API.csproj:39-43](), [src/WebApp/WebApp.csproj:13-17]()

## Project Dependencies and Relationships

The following diagram illustrates how major projects reference each other and their shared dependencies as defined in their project files:

```mermaid
graph TB
    subgraph src["src/ Directory"]
        direction TB
        
        subgraph apis["Backend APIs"]
            CatalogAPI["Catalog.API"]
            BasketAPI["Basket.API"]
            OrderingAPI["Ordering.API"]
            IdentityAPI["Identity.API"]
            WebhooksAPI["Webhooks.API"]
        end
        
        subgraph clients["Client Applications"]
            WebApp["WebApp"]
            ClientApp["ClientApp"]
            HybridApp["HybridApp"]
        end
        
        subgraph shared["Shared Libraries"]
            ServiceDefaults["eShop.ServiceDefaults"]
            EventBusRabbitMQ["EventBusRabbitMQ"]
            WebAppComponents["WebAppComponents"]
        end
        
        AppHost["eShop.AppHost"]
    end
    
    CatalogAPI -->|"ProjectReference"| ServiceDefaults
    CatalogAPI -->|"ProjectReference"| EventBusRabbitMQ
    
    WebApp -->|"ProjectReference"| ServiceDefaults
    WebApp -->|"ProjectReference"| EventBusRabbitMQ
    WebApp -->|"ProjectReference"| WebAppComponents
    
    HybridApp -->|"ProjectReference"| WebAppComponents
    
    AppHost -->|"WithReference"| CatalogAPI
    AppHost -->|"WithReference"| BasketAPI
    AppHost -->|"WithReference"| OrderingAPI
    AppHost -->|"WithReference"| IdentityAPI
    AppHost -->|"WithReference"| WebApp
```

**Sources:** [src/Catalog.API/Catalog.API.csproj:39-43](), [src/WebApp/WebApp.csproj:13-17](), [src/HybridApp/HybridApp.csproj:73-75](), [src/eShop.AppHost/Program.cs:23-77]()

## Framework Targets and Multi-Targeting

The eShop solution targets .NET 10 across all projects, with multi-targeting used for cross-platform mobile applications:

### Standard Backend Projects

All backend services and shared libraries target a single framework:

| Project Type | Target Framework | Example Projects |
|-------------|------------------|------------------|
| ASP.NET Core APIs | `net10.0` | Catalog.API, Basket.API, Ordering.API, Identity.API, Webhooks.API |
| Worker Services | `net10.0` | OrderProcessor, PaymentProcessor |
| Class Libraries | `net10.0` | eShop.ServiceDefaults, EventBusRabbitMQ |
| Blazor Server | `net10.0` | WebApp |
| Razor Class Library | `net10.0` | WebAppComponents |

**Sources:** [src/Catalog.API/Catalog.API.csproj:4](), [src/WebApp/WebApp.csproj:4](), [Directory.Packages.props:5]()

### Multi-Targeted Mobile Projects

The mobile applications use multi-targeting to support multiple platforms from a single codebase:

```mermaid
graph LR
    subgraph ClientApp["ClientApp Project"]
        direction TB
        CA_Android["net10.0-android"]
        CA_iOS["net10.0-ios"]
        CA_MacCatalyst["net10.0-maccatalyst"]
        CA_Windows["net10.0-windows10.0.19041.0"]
        CA_Library["net10.0<br/>(Library Target)"]
    end
    
    subgraph HybridApp["HybridApp Project"]
        direction TB
        HA_Android["net10.0-android"]
        HA_iOS["net10.0-ios"]
        HA_MacCatalyst["net10.0-maccatalyst"]
        HA_Windows["net10.0-windows10.0.19041.0"]
    end
    
    ClientApp -->|"ManagePackageVersionsCentrally: false"| Note1["Independent package versions"]
    HybridApp -->|"ManagePackageVersionsCentrally: false"| Note1
```

The `ClientApp` project targets five frameworks:
- `net10.0-android` - Android applications
- `net10.0-ios` - iOS applications
- `net10.0-maccatalyst` - macOS via Mac Catalyst
- `net10.0-windows10.0.19041.0` - Windows applications
- `net10.0` - Class library target for unit testing

**Sources:** [src/ClientApp/ClientApp.csproj:4-5](), [src/HybridApp/HybridApp.csproj:4-5]()

## Package Management Patterns

The solution uses two distinct package management approaches:

### Centralized Package Management (Default)

Most projects in the solution use centralized package version management through `Directory.Packages.props`:

```xml
<PropertyGroup>
  <ManagePackageVersionsCentrally>true</ManagePackageVersionsCentrally>
  <CentralPackageTransitivePinningEnabled>true</CentralPackageTransitivePinningEnabled>
</PropertyGroup>
```

Version variables are defined at the top level, including:
- `DotnetPackagesVersion`: 10.0.5 [Directory.Packages.props:5]()
- `MicrosoftExtensionsVersion`: 10.4.0 [Directory.Packages.props:6]()
- `AspireVersion`: 13.2.0 [Directory.Packages.props:7]()
- `GrpcVersion`: 2.76.0 [Directory.Packages.props:9]()
- `DuendeVersion`: 7.3.1 [Directory.Packages.props:10]()

**Sources:** [Directory.Packages.props:1-12]()

### Independent Package Management (MAUI Projects)

The mobile MAUI projects opt out of centralized management:

```xml
<ManagePackageVersionsCentrally>false</ManagePackageVersionsCentrally>
```

This is specified in:
- [src/ClientApp/ClientApp.csproj:22]()
- [src/HybridApp/HybridApp.csproj:23]()
- [tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj:10]()

These projects manage their package versions independently because they require specific MAUI package versions (e.g., `9.0.30` or `9.0.40`) that may differ from the rest of the solution.

**Sources:** [src/ClientApp/ClientApp.csproj:71-73](), [src/HybridApp/HybridApp.csproj:66-68](), [tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj:15-18]()

## Project Type Categories

### SDK-Style Project Types

Each project uses an appropriate MSBuild SDK based on its purpose:

| SDK | Usage | Example Projects |
|-----|-------|------------------|
| `Microsoft.NET.Sdk` | Standard .NET class libraries | eShop.ServiceDefaults, EventBusRabbitMQ |
| `Microsoft.NET.Sdk.Web` | ASP.NET Core web applications and APIs | Catalog.API, WebApp |
| `Microsoft.NET.Sdk.Razor` | Razor component libraries and hybrid apps | WebAppComponents, HybridApp |
| `MSTest.Sdk` | MSTest test projects | ClientApp.UnitTests |
| `Aspire.AppHost.Sdk` | .NET Aspire orchestration | eShop.AppHost |

**Sources:** [src/Catalog.API/Catalog.API.csproj:1](), [src/HybridApp/HybridApp.csproj:1](), [tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj:1]()

### Common Project Properties

Global MSBuild properties are defined in `Directory.Build.props` to ensure consistency:

```xml
<PropertyGroup>
  <TreatWarningsAsErrors>true</TreatWarningsAsErrors>
  <ImplicitUsings>enable</ImplicitUsings>
  <UseArtifactsOutput>true</UseArtifactsOutput>
</PropertyGroup>
```

**Sources:** [Directory.Build.props:5-12]()

## Dependency Update Management

The solution uses Dependabot for automated dependency updates. Package groups are organized by technology stack to ensure related packages (like `OpenTelemetry.*` or `Microsoft.AspNetCore.*`) are updated together in a single pull request.

**Sources:** [.github/dependabot.yml:1-63]()

## Test Project Organization

Test projects are located in the `tests/` directory and use MSTest.

| Test Project | Project Under Test | Test Type |
|-------------|-------------------|-----------|
| `ClientApp.UnitTests` | ClientApp | MAUI application unit tests |
| `Catalog.FunctionalTests` | Catalog.API | Integration tests with WebApplicationFactory |
| `Ordering.FunctionalTests` | Ordering.API | Integration tests with WebApplicationFactory |

**Sources:** [tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj:22](), [src/Catalog.API/Catalog.API.csproj:50]()

## Solution Filters

The solution provides filtered views for different development scenarios, such as `eShop.Web.slnf`, which excludes MAUI native applications to allow developers to focus on the web and backend stack with a smaller project subset.

**Sources:** [eShop.Web.slnf:1-50]()

---

