<!-- source: DeepWiki mcp.deepwiki.com · repo dotnet/eShop · page 7 DevOps & Deployment · fetched 2026-11-17 -->

# DevOps & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/tsaoptions.json](.config/tsaoptions.json)
- [.github/workflows/playwright.yml](.github/workflows/playwright.yml)
- [.github/workflows/pr-validation-maui.yml](.github/workflows/pr-validation-maui.yml)
- [.github/workflows/pr-validation.yml](.github/workflows/pr-validation.yml)
- [ci.yml](ci.yml)
- [src/WebApp/GlobalUsings.cs](src/WebApp/GlobalUsings.cs)
- [src/WebApp/Program.cs](src/WebApp/Program.cs)
- [src/eShop.AppHost/Properties/launchSettings.json](src/eShop.AppHost/Properties/launchSettings.json)

</details>



This document provides an overview of the development workflows, continuous integration/continuous deployment (CI/CD) pipelines, and deployment strategies for the eShop reference application. It covers the local development experience orchestrated by .NET Aspire, the automated testing and validation performed through GitHub Actions, and the deployment of the application to Azure using Azure Developer CLI (`azd`).

For detailed setup instructions, see [Development Environment Setup](#7.1). For comprehensive CI/CD pipeline documentation, see [CI/CD Pipelines](#7.2). For Azure deployment procedures, see [Azure Deployment](#7.3).

---

## Overview

The eShop application follows a modern DevOps approach that emphasizes:

- **Local-first development** - .NET Aspire orchestrates all services and infrastructure locally with minimal configuration.
- **Automated validation** - Multiple GitHub Actions workflows validate code quality and end-to-end functionality on every pull request.
- **Cloud-native deployment** - Azure Developer CLI provides a streamlined deployment experience to Azure Container Apps.
- **Observability-first** - OpenTelemetry integration provides comprehensive monitoring from development through production.

The development-to-deployment pipeline is designed to maintain consistency across environments while minimizing friction for developers.

---

## Local Development Workflow

The eShop application uses .NET Aspire as the central orchestration platform for local development. This eliminates the need for complex Docker Compose configurations or manual service management.

### Starting the Application

The application can be started in multiple ways:

**Visual Studio (Windows):**
1. Open `eShop.Web.slnf` solution filter.
2. Ensure `eShop.AppHost.csproj` is the startup project.
3. Press F5 (debug) or Ctrl-F5 (run without debugging).

**Command Line (All Platforms):**
```bash
dotnet run --project src/eShop.AppHost/eShop.AppHost.csproj
```

The console output displays the Aspire Dashboard URL, which is configured in the launch settings [src/eShop.AppHost/Properties/launchSettings.json:8-13]().

### Launch Configuration

The `eShop.AppHost` project uses the following launch configuration:

| Setting | Value | Purpose |
|---------|-------|---------|
| `applicationUrl` | `https://localhost:19888` | Aspire Dashboard HTTPS endpoint [src/eShop.AppHost/Properties/launchSettings.json:8]() |
| `DOTNET_DASHBOARD_OTLP_ENDPOINT_URL` | `https://localhost:18076` | OpenTelemetry Protocol endpoint for telemetry ingestion [src/eShop.AppHost/Properties/launchSettings.json:12]() |
| `DOTNET_RESOURCE_SERVICE_ENDPOINT_URL` | `https://localhost:19076` | Resource management endpoint [src/eShop.AppHost/Properties/launchSettings.json:13]() |
| `ASPNETCORE_ENVIRONMENT` | `Development` | ASP.NET Core environment [src/eShop.AppHost/Properties/launchSettings.json:10]() |

**Sources:** [src/eShop.AppHost/Properties/launchSettings.json:1-17]()

---

## Continuous Integration & Validation

The eShop project uses GitHub Actions to automate validation on every pull request and push to the main branch. The CI system is split into specialized workflows to optimize build times.

### PR Validation Workflow

The primary validation workflow (`pr-validation.yml`) validates the core web services on `ubuntu-latest`. It builds the solution filter `eShop.Web.slnf` [.github/workflows/pr-validation.yml:27]() and runs the associated tests [.github/workflows/pr-validation.yml:29]().

**Sources:** [.github/workflows/pr-validation.yml:1-29]()

### Playwright E2E Tests Workflow

The end-to-end testing workflow (`playwright.yml`) validates complete user flows using browser automation.

**Key configuration:**
- **Runner:** `ubuntu-latest` [.github/workflows/playwright.yml:20]()
- **Browser:** Chromium [.github/workflows/playwright.yml:38]()
- **HTTPS Setup:** Installs and trusts .NET developer certificates [.github/workflows/playwright.yml:35-36]()
- **Environment:** Sets `ESHOP_USE_HTTP_ENDPOINTS: 1` for the test run [.github/workflows/playwright.yml:42]()

**Sources:** [.github/workflows/playwright.yml:1-50]()

### MAUI Validation Workflow

The MAUI-specific workflow (`pr-validation-maui.yml`) runs on `windows-latest` to validate the mobile client application [.github/workflows/pr-validation-maui.yml:21](). It installs necessary workloads for Android, iOS, and MacCatalyst [.github/workflows/pr-validation-maui.yml:33-36]() before building `src/ClientApp/ClientApp.csproj` [.github/workflows/pr-validation-maui.yml:39]().

**Sources:** [.github/workflows/pr-validation-maui.yml:1-42]()

### Workflow Traceability

The following diagram bridges the CI/CD pipeline logic to the specific project entities and workflows.

**CI/CD Pipeline to Project Mapping**
```mermaid
graph LR
    subgraph "GitHub Actions"
        W_PR["pr-validation.yml"]
        W_PW["playwright.yml"]
        W_MAUI["pr-validation-maui.yml"]
    end

    subgraph "Code Entities"
        SLNF["eShop.Web.slnf"]
        CSPROJ_MAUI["ClientApp.csproj"]
        CSPROJ_TESTS["ClientApp.UnitTests.csproj"]
    end

    W_PR -->|Builds| SLNF
    W_MAUI -->|Builds| CSPROJ_MAUI
    W_MAUI -->|Tests| CSPROJ_TESTS
    W_PW -->|Validates| SLNF
```
**Sources:** [.github/workflows/pr-validation.yml:27](), [.github/workflows/pr-validation-maui.yml:39-42](), [.github/workflows/playwright.yml:1-10]()

---

## Azure Deployment

The eShop application is designed for deployment to Azure using the Azure Developer CLI (`azd`), which integrates with .NET Aspire to provision infrastructure and deploy services.

### Azure Developer CLI Workflow

The deployment process typically involves:
1. `azd auth login`: Authenticate with Azure.
2. `azd init`: Initialize the project and detect the Aspire manifest.
3. `azd up`: Provision Azure resources (Container Apps, PostgreSQL, Redis) and deploy the application.

### Infrastructure Orchestration

The deployment maps local Aspire resources to Azure-native services:
- **Services** map to **Azure Container Apps**.
- **PostgreSQL** resources map to **Azure Database for PostgreSQL flexible server**.
- **Redis** resources map to **Azure Cache for Redis**.

**Deployment and Resource Mapping**
```mermaid
graph TD
    subgraph "Aspire AppHost"
        AH["eShop.AppHost"]
        SD["AddServiceDefaults()"]
    end

    subgraph "Azure Resources (azd up)"
        ACA["Azure Container Apps"]
        APG["Azure Database for PostgreSQL"]
        AR["Azure Cache for Redis"]
        AI["Application Insights"]
    end

    AH -->|Orchestrates| ACA
    SD -->|Configures| AI
    AH -->|Provisions| APG
    AH -->|Provisions| AR
```
**Sources:** [src/WebApp/Program.cs:6](), [src/eShop.AppHost/Properties/launchSettings.json:1-17]()

---

## Summary

The eShop DevOps & Deployment strategy emphasizes consistency from local development to cloud production.

1. **Local Setup:** Uses .NET Aspire and WinGet for automated environment configuration. For details, see [Development Environment Setup](#7.1).
2. **CI/CD:** Specialized GitHub Actions workflows for Web, E2E (Playwright), and MAUI. For details, see [CI/CD Pipelines](#7.2).
3. **Azure:** Native deployment to Azure Container Apps via `azd`. For details, see [Azure Deployment](#7.3).

**Sources:** [.github/workflows/pr-validation.yml:1-29](), [.github/workflows/playwright.yml:1-50](), [.github/workflows/pr-validation-maui.yml:1-42](), [src/eShop.AppHost/Properties/launchSettings.json:1-17]()

---

