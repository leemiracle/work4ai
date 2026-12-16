<!-- source: DeepWiki mcp.deepwiki.com · repo mayswind/ezbookkeeping · page 10 API Reference · fetched 2026-11-12 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/api/base.go](pkg/api/base.go)
- [pkg/api/transaction_pictures.go](pkg/api/transaction_pictures.go)
- [pkg/duplicatechecker/duplicate_checker.go](pkg/duplicatechecker/duplicate_checker.go)
- [pkg/duplicatechecker/duplicate_checker_container.go](pkg/duplicatechecker/duplicate_checker_container.go)
- [pkg/duplicatechecker/in_memory_duplicate_checker.go](pkg/duplicatechecker/in_memory_duplicate_checker.go)
- [pkg/models/transaction_picture_info.go](pkg/models/transaction_picture_info.go)
- [src/lib/services.ts](src/lib/services.ts)

</details>



This document provides a high-level overview of the ezBookkeeping REST API structure, authentication requirements, and common patterns. The API follows RESTful conventions and uses JSON for all data exchange. 

As a parent page, this section introduces the core API architecture and subsystems. For detailed documentation of specific API endpoint groups, refer to the child pages:
- [Transaction API](#10.1) — Document all transaction API endpoints including list, create, modify, delete, statistics, batch updates, pictures, and import/export
- [Account API](#10.2) — Document account management API endpoints including CRUD operations, reconciliation statements, and balance queries
- [Category and Tag API](#10.3) — Document category and tag management endpoints including hierarchical operations and tag groups
- [User API](#10.4) — Document user registration, authentication, profile management, external auths, and password reset endpoints
- [Statistics API](#10.5) — Document statistics endpoints for categorical analysis, trends, and asset tracking
- [Data Management API](#10.6) — Document data export, user data statistics, and data clearing endpoints
- [Template and Scheduled Transaction API](#10.7) — Document transaction template and scheduled transaction endpoints
- [System and Utility APIs](#10.8) — Document system endpoints including server settings, exchange rates, map/AMap proxies, QR codes, custom icons, and health checks

Sources: `[pkg/core/handler.go:18-34]()`

---

## API Architecture Overview

The ezBookkeeping API is built on top of web handlers utilizing structured request and response pipelines (`[pkg/core/handler.go:18-34]()`). Handlers process incoming HTTP requests, utilize configuration and duplication checks via `ApiUsingConfig` and `ApiUsingDuplicateChecker` (`[pkg/api/base.go:21-34](), [pkg/api/base.go:107-115]()`), and return uniform success or error structures (`[pkg/utils/api.go:31-69]()`).

Title: "ApiLayeredArchitecture"
```mermaid
graph TB
    subgraph "ClientSpace" ["Natural Language Space"]
        Client["HTTPClient"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        subgraph HandlerLayer ["Handler Layer (pkg/core/handler.go)"]
            ApiHandler["core.ApiHandlerFunc"]
            DataHandler["core.DataHandlerFunc"]
            ProxyHandler["core.ProxyHandlerFunc"]
        end
        
        subgraph ApiLayer ["API Implementations (pkg/api/*)"]
            PicApi["api.TransactionPicturesApi"]
            AmapApi["api.AmapApiProxy"]
            BaseApi["api.ApiUsingConfig"]
        end
        
        subgraph UtilityLayer ["Utility & Errs Layer (pkg/utils/*, pkg/errs/*)"]
            JsonErr["utils.GetJsonErrorResult"]
            JsonSuccess["utils.PrintJsonSuccessResult"]
            GlobalErrs["errs.ErrParameterInvalid"]
        end
    end
    
    Client --> ApiHandler
    ApiHandler --> PicApi
    DataHandler --> PicApi
    ProxyHandler --> AmapApi
    PicApi --> BaseApi
    PicApi --> JsonErr
    PicApi --> JsonSuccess
    JsonErr --> GlobalErrs
```

Sources: `[pkg/core/handler.go:18-34](), [pkg/api/base.go:21-34](), [pkg/utils/api.go:31-69]()`

---

## API Route Structure and Subsystems

The routing and execution flow ties together core handler definitions (`[pkg/core/handler.go:18-34]()`), base configurations (`[pkg/api/base.go:21-28]()`), and specialized proxies such as AMap services (`[pkg/api/amap_api_proxies.go:34-66]()`). 

Title: "ApiRouteHierarchy"
```mermaid
graph TB
    subgraph "ClientSpace" ["Natural Language Space"]
        RESTClient["RESTClient"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        subgraph Handlers ["Core Handlers (pkg/core/handler.go)"]
            HandlerDef["core.ApiHandlerFunc"]
            ProxyDef["core.ProxyHandlerFunc"]
        end

        subgraph Apis ["API Modules"]
            PicApiMod["api.TransactionPicturesApi"]
            AmapApiMod["api.AmapApiProxy"]
        end

        subgraph Proxies ["Proxy Endpoints"]
            AmapHandler["AmapApiProxyHandler"]
        end
    end

    RESTClient --> HandlerDef
    HandlerDef --> PicApiMod
    RESTClient --> ProxyDef
    ProxyDef --> AmapApiMod
    AmapApiMod --> AmapHandler
```

Sources: `[pkg/core/handler.go:18-34](), [pkg/api/base.go:21-28](), [pkg/api/amap_api_proxies.go:34-66]()`

---

## Authentication and Common Patterns

The API uses standard response rendering functions to handle JSON outputs, file downloads, error responses, and event streams (`[pkg/utils/api.go:31-155]()`). Request validation errors are automatically translated using helper functions like `GetDisplayErrorMessage` and `getValidationErrorText` (`[pkg/utils/api.go:16-29](), [pkg/utils/api.go:157-196]()`). General error codes and parameter validation messages are centralized in `pkg/errs` (`[pkg/errs/global.go:10-33](), [pkg/errs/global.go:35-108]()`).

Duplicate submission detection is supported via duplicate checkers (`[pkg/duplicatechecker/duplicate_checker.go:6-16](), [pkg/duplicatechecker/in_memory_duplicate_checker.go:14-27]()`), preventing repeated operations on sensitive endpoints like picture uploads and transactions.

Sources: `[pkg/utils/api.go:16-155](), [pkg/utils/api.go:157-196](), [pkg/errs/global.go:10-108](), [pkg/duplicatechecker/duplicate_checker.go:6-16](), [pkg/duplicatechecker/in_memory_duplicate_checker.go:14-27]()`

---

## API Sub-Categories Overview

ezBookkeeping's REST API is broken down into eight functional child pages:

1. **Transaction API**: For details, see [Transaction API](#10.1). Manages list retrieval, creation, modification, deletion, statistics, batch updates, attachments, and import/export pipelines.
2. **Account API**: For details, see [Account API](#10.2). Handles account CRUD operations, hierarchy management, reconciliation statements, and real-time balance queries.
3. **Category and Tag API**: For details, see [Category and Tag API](#10.3). Administer hierarchical transaction categories and tag group arrangements.
4. **User API**: For details, see [User API](#10.4). Implements user onboarding, authentication flows, profile settings, external auths, and password recovery.
5. **Statistics API**: For details, see [Statistics API](#10.5). Supplies analytical datasets for categorical analysis, trend calculation, and asset tracking.
6. **Data Management API**: For details, see [Data Management API](#10.6). Controls full data exports, aggregate storage metrics, and secure data clearing operations.
7. **Template and Scheduled Transaction API**: For details, see [Template and Scheduled Transaction API](#10.7). Automates transaction templates and scheduled background execution rules.
8. **System and Utility APIs**: For details, see [System and Utility APIs](#10.8). Exposes system settings, exchange rate sources, map image proxies, QR code generation, and health checks.

Sources: `[pkg/core/handler.go:18-34]()`

---

