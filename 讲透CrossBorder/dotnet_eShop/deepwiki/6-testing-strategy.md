<!-- source: DeepWiki mcp.deepwiki.com · repo dotnet/eShop · page 6 Testing Strategy · fetched 2026-11-17 -->

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/Directory.Build.props](tests/Directory.Build.props)
- [tests/README.md](tests/README.md)

</details>



## Purpose and Scope

This document provides an overview of the comprehensive testing strategy implemented in the eShop reference application. The testing approach consists of three distinct layers: unit tests for isolated domain logic validation, functional tests for API integration testing using .NET Aspire orchestration, and end-to-end tests using Playwright for complete user flow validation.

The testing strategy ensures system reliability through:
- **Unit Testing** - Isolated testing of domain aggregates, business rules, and service logic (see [Unit Testing](#6.1))
- **Functional Testing** - API endpoint validation with real infrastructure dependencies orchestrated by .NET Aspire (see [Functional Testing](#6.2))
- **End-to-End Testing** - Browser-based testing of complete user workflows using Playwright (see [End-to-End Testing](#6.3))

For information about the overall application architecture, see [Architecture Overview](#1.1). For details about specific microservices being tested, see [Backend Services](#3).

## Testing Architecture Overview

The eShop application implements a three-tier testing strategy that validates the system at different levels of granularity. Each tier uses specialized testing infrastructure appropriate to its scope, from isolated unit tests to full end-to-end browser automation.

### Multi-Tier Testing Architecture

```mermaid
graph TB
    subgraph "TestExecution"
        DevLocal["Local Development<br/>dotnet test"]
        GHCI["GitHub Actions CI<br/>ubuntu-latest / windows-latest"]
    end
    
    subgraph "TestLayers"
        UnitTests["Unit Tests<br/>MSTest Framework<br/>NSubstitute Mocking"]
        FunctionalTests["Functional Tests<br/>Aspire.AppHost.Sdk<br/>WebApplicationFactory"]
        E2ETests["End-to-End Tests<br/>Playwright<br/>Chromium Browser"]
    end
    
    subgraph "TestInfrastructure"
        MSTestRunner["Microsoft.Testing.Platform<br/>MSTest.Sdk"]
        AspireTestHost["Aspire Test Orchestration<br/>PostgreSQL Resources<br/>Identity.API Dependencies"]
        PlaywrightInfra["Playwright Infrastructure<br/>HTTPS Dev Certificates<br/>eShop.AppHost"]
    end
    
    subgraph "TargetSystems"
        DomainLogic["Domain Aggregates<br/>OrderAggregate<br/>BuyerAggregate"]
        APIs["API Endpoints<br/>Ordering.API<br/>Catalog.API<br/>Basket.API"]
        FullApp["Complete Application<br/>WebApp<br/>User Workflows"]
    end
    
    DevLocal --> UnitTests
    DevLocal --> FunctionalTests
    DevLocal --> E2ETests
    GHCI --> UnitTests
    GHCI --> FunctionalTests
    GHCI --> E2ETests
    
    UnitTests --> MSTestRunner
    FunctionalTests --> AspireTestHost
    E2ETests --> PlaywrightInfra
    
    UnitTests --> DomainLogic
    FunctionalTests --> APIs
    E2ETests --> FullApp
```

**Testing Philosophy**
- **Fast Feedback**: Unit tests execute in milliseconds without external dependencies.
- **Integration Validation**: Functional tests validate APIs with real infrastructure instances (PostgreSQL, Redis) orchestrated by Aspire.
- **User Experience**: End-to-end tests verify complete workflows from the user's perspective.

Sources: [tests/README.md:1-5](), [tests/Directory.Build.props:1-13]()

## Test Project Organization

The eShop solution includes dedicated test projects for each testing tier, organized under the `tests/` directory. The project configuration is standardized via `Directory.Build.props`.

### Test Framework Configuration

The solution utilizes the modern `Microsoft.Testing.Platform` runner for both MSTest and xUnit based tests.

```mermaid
graph TD
    subgraph "tests/Directory.Build.props"
        MSTestSettings["MSTestAnalysisMode: Recommended"]
        XUnitSettings["UseMicrosoftTestingPlatformRunner: true"]
    end

    subgraph "UnitTests"
        OrderingUnit["Ordering.UnitTests"]
        BasketUnit["Basket.UnitTests"]
    end

    subgraph "FunctionalTests"
        OrderingFunc["Ordering.FunctionalTests"]
        CatalogFunc["Catalog.FunctionalTests"]
    end

    MSTestSettings --> UnitTests
    XUnitSettings --> FunctionalTests
```

**Key Infrastructure Differences**
- **Unit Tests**: Focus on isolated logic validation.
- **Functional Tests**: Leverage the Aspire host to spin up test containers; require Docker as a pre-requisite [tests/README.md:5-5]().
- **Runner**: Uses `Microsoft.Testing.Platform` for a unified execution experience [tests/Directory.Build.props:10-10]().

Sources: [tests/Directory.Build.props:1-13](), [tests/README.md:1-5]()

## Unit Testing Overview

Unit tests validate isolated domain logic, business rules, and service behavior without external dependencies. Tests use the MSTest framework with `MSTestAnalysisMode` set to `Recommended` for high code quality [tests/Directory.Build.props:5-5]().

**Key Unit Test Focus Areas**
- **Domain Logic**: Validating aggregates like `Order` and `Buyer`.
- **Mocking**: Using NSubstitute to isolate components from their dependencies.
- **Performance**: Tests execute in-memory and provide immediate feedback.

For detailed information about unit testing patterns and specific test implementations, see [Unit Testing](#6.1).

Sources: [tests/Directory.Build.props:3-6]()

## Functional Testing Overview

Functional tests validate API endpoints and service integrations using real infrastructure components. These tests leverage the Aspire host to provision required resources such as databases.

**Key Functional Test Characteristics**
- **Container Orchestration**: Uses .NET Aspire to spin up real instances of PostgreSQL, Redis, or RabbitMQ.
- **Infrastructure Requirements**: Requires Docker to be running on the host machine [tests/README.md:5-5]().
- **Runner**: Configured to use the Microsoft Testing Platform runner [tests/Directory.Build.props:10-10]().

Functional tests provide confidence that APIs work correctly with real infrastructure, bridging the gap between unit tests and full end-to-end testing.

For detailed information about functional testing infrastructure and the `WebApplicationFactory` pattern, see [Functional Testing](#6.2).

Sources: [tests/README.md:1-5](), [tests/Directory.Build.props:8-11]()

## End-to-End Testing Overview

End-to-end tests validate complete user workflows using Playwright browser automation. These tests run against the full eShop application, testing the system from the user's perspective through a real browser.

**E2E Test Workflow**
- **Browser Automation**: Uses Playwright to simulate user interactions in Chromium.
- **Environment**: Requires a fully orchestrated environment, typically including the `eShop.AppHost`.
- **Validation**: Verifies that frontend components (Blazor/MAUI) correctly communicate with backend microservices.

For detailed information about Playwright test setup and test scenarios, see [End-to-End Testing](#6.3).

Sources: [tests/README.md:3-3]()

---

