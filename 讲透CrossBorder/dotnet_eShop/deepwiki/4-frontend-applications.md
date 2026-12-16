<!-- source: DeepWiki mcp.deepwiki.com · repo dotnet/eShop · page 4 Frontend Applications · fetched 2026-11-17 -->

# Frontend Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/playwright.yml](.github/workflows/playwright.yml)
- [.github/workflows/pr-validation-maui.yml](.github/workflows/pr-validation-maui.yml)
- [.github/workflows/pr-validation.yml](.github/workflows/pr-validation.yml)
- [Directory.Packages.props](Directory.Packages.props)
- [src/ClientApp/ClientApp.csproj](src/ClientApp/ClientApp.csproj)
- [src/ClientApp/ViewModels/OrderDetailViewModel.cs](src/ClientApp/ViewModels/OrderDetailViewModel.cs)
- [src/HybridApp/Components/Routes.razor](src/HybridApp/Components/Routes.razor)
- [src/HybridApp/HybridApp.csproj](src/HybridApp/HybridApp.csproj)
- [src/WebApp/GlobalUsings.cs](src/WebApp/GlobalUsings.cs)
- [src/WebApp/Program.cs](src/WebApp/Program.cs)
- [src/eShop.AppHost/Properties/launchSettings.json](src/eShop.AppHost/Properties/launchSettings.json)
- [tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj](tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj)

</details>



This document covers the client-side applications that provide user interfaces for the eShop reference application. The frontend applications include a Blazor Server web application, a .NET MAUI cross-platform mobile application, and a hybrid MAUI application that combines native controls with Razor components.

For information about the backend services that these applications consume, see [Backend Services](#3). For details about the API orchestration and service discovery, see [Application Host & Orchestration](#3.1).

## Frontend Application Architecture

The eShop reference application provides multiple frontend options to demonstrate different .NET UI technologies and deployment scenarios.

```mermaid
graph TB
    subgraph "Frontend Applications"
        WebApp["WebApp<br/>Blazor Server<br/>Interactive UI"]
        ClientApp["ClientApp<br/>.NET MAUI<br/>Cross-Platform Mobile"]
        HybridApp["HybridApp<br/>MAUI + Razor Components<br/>Hybrid Mobile"]
    end
    
    subgraph "Service Layer"
        MobileBFF["mobile-bff<br/>YARP Backend for Frontend"]
        CatalogAPI["catalog-api"]
        BasketAPI["basket-api"]
        OrderingAPI["ordering-api"]
        IdentityAPI["identity-api"]
    end
    
    subgraph "Infrastructure"
        AppHost["eShop.AppHost<br/>Aspire Orchestration"]
    end
    
    WebApp --> CatalogAPI
    WebApp --> BasketAPI
    WebApp --> OrderingAPI
    WebApp --> IdentityAPI
    
    ClientApp --> MobileBFF
    HybridApp --> MobileBFF
    
    MobileBFF --> CatalogAPI
    MobileBFF --> BasketAPI
    MobileBFF --> OrderingAPI
    MobileBFF --> IdentityAPI
    
    AppHost --> WebApp
    AppHost --> MobileBFF
    AppHost --> CatalogAPI
    AppHost --> BasketAPI
    AppHost --> OrderingAPI
    AppHost --> IdentityAPI
```

Sources: [src/WebApp/Program.cs:1-35](), [src/ClientApp/ClientApp.csproj:1-110](), [src/HybridApp/HybridApp.csproj:1-87](), [src/WebApp/Program.cs:32-32]()

## Technology Stack Overview

Each frontend application uses different .NET technologies optimized for their target platforms and scenarios, all managed via centralized package versions.

```mermaid
graph LR
    subgraph "WebApp Technology Stack"
        BlazorServer["Blazor Server"]
        RazorComponents["Razor Components"]
        AspNetCore["ASP.NET Core 10.0"]
    end
    
    subgraph "ClientApp Technology Stack"
        MAUI["MAUI net10.0"]
        CommunityToolkit["CommunityToolkit.Maui"]
        MVVM["CommunityToolkit.Mvvm"]
        GRPC["Grpc.Net.Client"]
        OIDC["IdentityModel.OidcClient"]
    end
    
    subgraph "HybridApp Technology Stack"
        MAUIHybrid["MAUI net10.0"]
        RazorSDK["Microsoft.NET.Sdk.Razor"]
        WebView["Microsoft.AspNetCore.Components.WebView.Maui"]
        WebAppComponents["WebAppComponents"]
    end
    
    subgraph "Shared Infrastructure"
        ServiceDefaults["eShop.ServiceDefaults"]
        CentralPkg["Directory.Packages.props"]
        Telemetry["OpenTelemetry"]
    end
    
    BlazorServer --> ServiceDefaults
    MAUI --> CentralPkg
    MAUIHybrid --> WebAppComponents
    WebAppComponents --> ServiceDefaults
```

Sources: [src/WebApp/Program.cs:1-35](), [src/ClientApp/ClientApp.csproj:63-78](), [src/HybridApp/HybridApp.csproj:65-71](), [Directory.Packages.props:1-12]()

## Web Application (Blazor Server)

The `WebApp` project provides the primary web interface using Blazor Server architecture with interactive server-side rendering. For details, see [Web Application](#4.1).

### Program Configuration

The web application startup is configured in [src/WebApp/Program.cs:1-35]():

| Configuration Step | Purpose |
|-------------------|---------|
| `builder.AddServiceDefaults()` | Adds shared service defaults including health checks and telemetry [src/WebApp/Program.cs:6-6]() |
| `AddRazorComponents().AddInteractiveServerComponents()` | Configures Blazor Server with interactive components [src/WebApp/Program.cs:8-8]() |
| `AddApplicationServices()` | Registers application-specific services [src/WebApp/Program.cs:10-10]() |
| `MapRazorComponents<App>().AddInteractiveServerRenderMode()` | Maps Razor components with server render mode [src/WebApp/Program.cs:30-30]() |
| `MapForwarder("/product-images/{id}", ...)` | Proxies product images from `catalog-api` [src/WebApp/Program.cs:32-32]() |

Sources: [src/WebApp/Program.cs:1-35](), [src/WebApp/GlobalUsings.cs:1-4]()

## Mobile Client Application (.NET MAUI)

The `ClientApp` project is a cross-platform mobile application built with .NET MAUI, targeting Android, iOS, macOS Catalyst, and Windows platforms. For details, see [Mobile Client Application (MAUI)](#4.2).

### Platform Support

The application targets multiple platforms as defined in [src/ClientApp/ClientApp.csproj:4-5]():

| Platform | Target Framework | Minimum Version |
|----------|------------------|-----------------|
| Android | `net10.0-android` | API 21.0 [src/ClientApp/ClientApp.csproj:37-37]() |
| iOS | `net10.0-ios` | 15.0 [src/ClientApp/ClientApp.csproj:35-35]() |
| macOS Catalyst | `net10.0-maccatalyst` | 15.0 [src/ClientApp/ClientApp.csproj:36-36]() |
| Windows | `net10.0-windows10.0.19041.0` | 10.0.17763.0 [src/ClientApp/ClientApp.csproj:38-38]() |

### Technology Dependencies

The mobile application uses several key packages for functionality:

- **MVVM**: `CommunityToolkit.Mvvm` [src/ClientApp/ClientApp.csproj:77-77]() for ViewModels like `OrderDetailViewModel`.
- **gRPC**: `Grpc.Net.Client` [src/ClientApp/ClientApp.csproj:65-65]() for communication with the Basket service.
- **Protobuf**: Generates gRPC clients from `basket.proto` [src/ClientApp/ClientApp.csproj:81-84]().

Sources: [src/ClientApp/ClientApp.csproj:1-110](), [src/ClientApp/ViewModels/OrderDetailViewModel.cs]()

## Hybrid Application (MAUI + Razor)

The `HybridApp` project combines .NET MAUI native capabilities with Razor components rendered in a WebView. For details, see [Hybrid Application (MAUI + Blazor)](#4.3).

### Hybrid Architecture

The hybrid application uses the Razor SDK and includes the `Microsoft.AspNetCore.Components.WebView.Maui` package [src/HybridApp/HybridApp.csproj:1-66](). It routes navigation through a Blazor `Router` that targets the `MauiProgram` assembly [src/HybridApp/Components/Routes.razor:1-12]().

### Component Sharing

The hybrid app references the shared `WebAppComponents` project [src/HybridApp/HybridApp.csproj:74-74](), allowing it to reuse UI logic and Razor components defined for the web application. For details, see [Shared UI Components](#4.4).

Sources: [src/HybridApp/HybridApp.csproj:1-87](), [src/HybridApp/Components/Routes.razor:1-12]()

## Testing Strategy

The frontend applications include comprehensive unit and end-to-end testing.

### Client Application Unit Tests

The `ClientApp.UnitTests` project [tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj:1-24]() provides:
- **Framework**: Uses `MSTest.Sdk` [tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj:1-1]().
- **MAUI Support**: Enabled via `<UseMaui>true</UseMaui>` [tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj:8-8]().
- **CI**: Validated on Windows runners via GitHub Actions [ .github/workflows/pr-validation-maui.yml:21-42]().

### End-to-End Testing

Playwright is used for E2E testing of the web interface [.github/workflows/playwright.yml:1-51]().
- **Browser**: Chromium [.github/workflows/playwright.yml:38-38]().
- **Security**: Installs .NET HTTPS Development Certificates for local trust [.github/workflows/playwright.yml:32-36]().

Sources: [tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj:1-24](), [.github/workflows/playwright.yml:1-51](), [.github/workflows/pr-validation-maui.yml:1-42]()

## Cross-Platform Considerations

### Dependency Management

The applications use `Directory.Packages.props` for centralized versioning of shared libraries like `Aspire` (13.2.0) and `Microsoft.Extensions` (10.4.0) [Directory.Packages.props:1-12](). Dependabot is configured to group these updates weekly [.github/dependabot.yml:1-62]().

### Resource Management

All frontend applications include platform-specific resources:
- **App Icons**: SVG-based with foreground overlays [src/ClientApp/ClientApp.csproj:47-47](), [src/HybridApp/HybridApp.csproj:49-49]().
- **Splash Screens**: Configured with specific background colors and base sizes [src/ClientApp/ClientApp.csproj:50-53](), [src/HybridApp/HybridApp.csproj:52-52]().

Sources: [Directory.Packages.props:1-98](), [.github/dependabot.yml:1-62](), [src/ClientApp/ClientApp.csproj:45-61](), [src/HybridApp/HybridApp.csproj:47-63]()

---

