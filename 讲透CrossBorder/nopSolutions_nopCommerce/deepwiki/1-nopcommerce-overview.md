<!-- source: DeepWiki mcp.deepwiki.com · repo nopSolutions/nopCommerce · page 1 NopCommerce Overview · fetched 2026-11-17 -->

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

