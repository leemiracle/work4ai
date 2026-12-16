<!-- source: DeepWiki mcp.deepwiki.com · repo vuestorefront/vue-storefront · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/content/3.middleware/3.api/middleware.api.json](docs/content/3.middleware/3.api/middleware.api.json)
- [docs/content/3.middleware/3.api/multistore.api.json](docs/content/3.middleware/3.api/multistore.api.json)
- [docs/content/3.middleware/3.api/multistore.md](docs/content/3.middleware/3.api/multistore.md)
- [docs/content/3.middleware/4.reference/change-log.md](docs/content/3.middleware/4.reference/change-log.md)
- [docs/content/3.middleware/4.reference/multistore/change-log.md](docs/content/3.middleware/4.reference/multistore/change-log.md)
- [docs/content/4.sdk/4.api/sdk.api.json](docs/content/4.sdk/4.api/sdk.api.json)
- [docs/content/4.sdk/5.reference/sdk-change-log.md](docs/content/4.sdk/5.reference/sdk-change-log.md)
- [packages/middleware/CHANGELOG.md](packages/middleware/CHANGELOG.md)
- [packages/middleware/package.json](packages/middleware/package.json)
- [packages/multistore/.eslintignore](packages/multistore/.eslintignore)
- [packages/multistore/CHANGELOG.md](packages/multistore/CHANGELOG.md)
- [packages/multistore/LICENSE.md](packages/multistore/LICENSE.md)
- [packages/multistore/package.json](packages/multistore/package.json)
- [packages/sdk/CHANGELOG.md](packages/sdk/CHANGELOG.md)
- [packages/sdk/package.json](packages/sdk/package.json)

</details>



Alokai (formerly Vue Storefront) is an ecosystem of developer tools designed to accelerate and simplify building eCommerce storefronts. It provides a composable architecture that is fully customizable and backend-agnostic, allowing developers to connect to any backend service that exposes an API.

## Purpose and Scope

Alokai serves as a comprehensive framework for composable commerce, simplifying the process of building, deploying, and monitoring ecommerce frontends. This document provides a high-level overview of the system architecture, key components, and how they interact. For specific implementation details about individual components, refer to their dedicated documentation pages.

Key features of Alokai include:

- **Backend Agnosticism**: Works with any backend that has an API, with pre-built integrations for many popular eCommerce platforms
- **Complete Storefront Solution**: Delivers a fully-working eCommerce storefront integrated with your chosen technology stack
- **Customizability**: Build applications with pre-installed Storefront UI components or create custom themes from scratch
- **Framework Flexibility**: Supports both Vue.js (via Nuxt.js) and React.js (via Next.js)

Sources: [README.md:55-62](), [README.md:65-74]()

## System Architecture

The following diagram illustrates the high-level architecture of the Alokai system:

```mermaid
graph TD
    Client["Client Browser"] --> Frontend
    
    subgraph "Frontend Layer"
        Frontend["Frontend App"]
        NuxtApp["Nuxt.js App"] --> Frontend
        NextApp["Next.js App"] --> Frontend
        Theme["Alokai Theme"] --> Frontend
        SFUI["Storefront UI"] --> Theme
    end
    
    subgraph "Communication Layer"
        SDK["Alokai SDK"] 
    end
    
    subgraph "Server Layer"
        Middleware["Alokai Middleware"]
        Multistore["Multistore Extension"] --> Middleware
    end
    
    subgraph "Integration Layer"
        Integrations["eCommerce Integrations"]
    end
    
    subgraph "Backend Systems"
        Commerce["eCommerce Platforms"]
        OtherAPIs["Other APIs"]
    end
    
    Frontend <--> SDK
    SDK <--> Middleware
    Middleware <--> Integrations
    Integrations <--> Commerce
    Integrations <--> OtherAPIs
```

The architecture follows a layered approach with clear separation of concerns:

1. **Frontend Layer**: The client-facing application built with either Nuxt.js (Vue) or Next.js (React), styled with the Alokai Theme and Storefront UI components.

2. **Communication Layer**: The SDK package facilitates communication between the frontend and middleware, providing a clean API for frontend developers.

3. **Server Layer**: The middleware acts as a bridge between the frontend and various backend services, handling API requests, data transformation, and caching.

4. **Integration Layer**: Connects the middleware to specific eCommerce platforms and other services through specialized integration packages.

5. **Backend Systems**: The actual eCommerce platforms (like Magento, Shopify, commercetools) and other third-party APIs that provide the business logic and data.

Sources: [README.md:65-67](), [packages/sdk/package.json:1-40](), [packages/middleware/package.json:1-46]()

## Key Components

### SDK (`@vue-storefront/sdk`)

The SDK is a client-side package that provides a standardized interface for frontend applications to communicate with the middleware. It's designed to work in both browser and server environments (for SSR).

```mermaid
graph TD
    subgraph "SDK Components"
        initSDK["initSDK: Initialize SDK instance"]
        buildModule["buildModule: Create module with configuration"]
        middlewareModule["middlewareModule: Connect to middleware"]
        extend["extend: Add functionality to modules"]
        EventManager["EventManager: Handle events"]
    end
    
    subgraph "Module Features"
        Interceptors["Request/Response Interceptors"]
        HTTPClient["Default HTTP Client"]
        ConfigMgmt["Configuration Management"]
        FileUpload["File Upload Support"]
    end
    
    initSDK --> buildModule
    buildModule --> middlewareModule
    middlewareModule --> Interceptors
    middlewareModule --> HTTPClient
    middlewareModule --> ConfigMgmt
    middlewareModule --> FileUpload
    buildModule --> extend
```

Key features of the SDK:

- **Module System**: Define and configure different modules to communicate with different parts of the backend
- **Middleware Module**: Pre-built module specifically designed for communicating with Alokai Middleware
- **Interceptors**: Request/response interceptors for modifying data or adding headers
- **File Upload Support**: Handles multipart/form-data requests for file uploads
- **Extensibility**: Extend modules with additional functionality through the extension system

Current version: 3.4.1

Sources: [packages/sdk/package.json:1-40](), [packages/sdk/CHANGELOG.md:1-31](), [docs/content/4.sdk/5.reference/sdk-change-log.md:1-25]()

### Middleware (`@vue-storefront/middleware`)

The middleware is an Express.js server that handles requests from the SDK and routes them to the appropriate backend services through integrations.

```mermaid
graph TD
    subgraph "Middleware Components"
        createServer["createServer: Initialize server"]
        apiClientFactory["ApiClientFactory: Create integration clients"]
        errorHandler["defaultErrorHandler: Handle errors"]
        readyz["readyz: Kubernetes health check endpoint"]
    end
    
    subgraph "Extension System"
        Extensions["Middleware Extensions"]
        Hooks["Lifecycle Hooks"]
        BeforeCreate["beforeCreate"]
        AfterCreate["afterCreate"]
        BeforeCall["beforeCall"]
        AfterCall["afterCall"]
        
        Hooks --> BeforeCreate
        Hooks --> AfterCreate
        Hooks --> BeforeCall
        Hooks --> AfterCall
        Extensions --> Hooks
    end
    
    createServer --> apiClientFactory
    createServer --> Extensions
    createServer --> errorHandler
    createServer --> readyz
```

Key features of the middleware:

- **API Client Factory**: Creates clients for different backend integrations
- **Extension System**: Extends middleware functionality through hooks at different stages
- **Error Handling**: Standardized error handling across integrations
- **Kubernetes Support**: Readiness probe endpoint for Kubernetes deployments
- **File Upload Support**: Handles multipart/form-data requests for file uploads
- **Logging**: Robust logging system for debugging and monitoring

Current version: 5.3.2

Sources: [packages/middleware/package.json:1-46](), [docs/content/3.middleware/4.reference/change-log.md:1-53]()

### Multistore Extension (`@vue-storefront/multistore`)

The Multistore extension enables the middleware to support multiple store configurations based on domains, providing a way to manage multi-tenant eCommerce applications.

```mermaid
graph TD
    subgraph "Multistore Components"
        createMultistoreExtension["createMultistoreExtension: Create extension"]
        fetchConfiguration["fetchConfiguration: Get store config"]
        mergeConfigurations["mergeConfigurations: Combine configs"]
        CacheManager["CacheManager: Cache store configurations"]
    end
    
    subgraph "Middleware Integration"
        beforeCreate["beforeCreate hook: Modify configuration"]
    end
    
    createMultistoreExtension --> fetchConfiguration
    createMultistoreExtension --> mergeConfigurations
    createMultistoreExtension --> CacheManager
    createMultistoreExtension --> beforeCreate
```

Key features of the Multistore extension:

- **Domain-based Configuration**: Fetch and apply different configurations based on the domain of the request
- **Configuration Merging**: Combine base configuration with store-specific configuration
- **Caching**: Cache store configurations to improve performance
- **Asynchronous Support**: Supports asynchronous configuration fetching and caching operations

Current version: 4.1.2

Sources: [packages/multistore/package.json:1-29](), [packages/multistore/CHANGELOG.md:1-21](), [docs/content/3.middleware/4.reference/multistore/change-log.md:1-38]()

## Request Flow and Communication

The following sequence diagram illustrates how a request flows through the Alokai system:

```mermaid
sequenceDiagram
    participant Client as "Frontend Application"
    participant SDK as "Alokai SDK"
    participant Middleware as "Alokai Middleware"
    participant Extensions as "Middleware Extensions"
    participant Integration as "Backend Integration"
    participant Backend as "Backend Service"
    
    Client->>SDK: Call API method
    SDK->>SDK: Apply request interceptors
    SDK->>Middleware: Send HTTP request
    Middleware->>Extensions: Apply beforeCall hooks
    note over Extensions: Multistore extension modifies configuration based on domain
    Extensions->>Middleware: Modified request
    Middleware->>Integration: Forward request to integration
    Integration->>Backend: Make API call
    Backend->>Integration: Return response
    Integration->>Middleware: Process response
    Middleware->>Extensions: Apply afterCall hooks
    Extensions->>Middleware: Modified response
    Middleware->>SDK: Return HTTP response
    SDK->>SDK: Apply response interceptors
    SDK->>Client: Return data to client
```

This flow demonstrates how the different components of the system interact:

1. The frontend application calls an API method exposed by the SDK
2. The SDK processes the request through interceptors and sends it to the middleware
3. The middleware applies extensions (like Multistore) and routes the request to the appropriate integration
4. The integration communicates with the backend service
5. The response follows the reverse path back to the client, with each layer processing it as needed

Sources: [docs/content/3.middleware/4.reference/change-log.md:170-235](), [packages/sdk/CHANGELOG.md:127-148]()

## Monorepo Structure

Alokai is organized as a monorepo using Yarn Workspaces, which enables efficient code sharing and dependency management across packages.

```mermaid
graph TD
    Root["Root Package"]
    
    subgraph "Build Infrastructure"
        Workspaces["Yarn Workspaces"]
        Turbo["Turbo: Build System"]
        Changesets["Changesets: Versioning"]
    end
    
    subgraph "Core Packages"
        SDK["@vue-storefront/sdk"]
        Middleware["@vue-storefront/middleware"]
        Multistore["@vue-storefront/multistore"]
        Logger["@vue-storefront/logger"]
    end
    
    subgraph "Integration Packages"
        Integrations["Commerce Platform Integrations"]
        Commercetools["commercetools"]
        Other["Other Platforms..."]
    end
    
    Root --> Workspaces
    Root --> Turbo
    Root --> Changesets
    
    Workspaces --> SDK
    Workspaces --> Middleware
    Workspaces --> Multistore
    Workspaces --> Logger
    Workspaces --> Integrations
    
    Integrations --> Commercetools
    Integrations --> Other
    
    SDK --> Logger
    Middleware --> Logger
```

Key aspects of the monorepo structure:

- **Yarn Workspaces**: Manages dependencies across packages and enables cross-package development
- **Turbo**: Provides fast, incremental builds by parallelizing tasks and caching results
- **Changesets**: Handles versioning and publishing of packages with proper changelogs
- **Package Structure**: Separates concerns into different packages (SDK, middleware, integrations)

Sources: [packages/sdk/package.json:1-40](), [packages/middleware/package.json:1-46](), [packages/multistore/package.json:1-29]()

## Technical Stack

Alokai leverages a modern technical stack to provide a robust foundation for eCommerce development:

| Component | Technologies |
|-----------|--------------|
| **Frontend Frameworks** | Vue.js, Nuxt.js, React.js, Next.js |
| **Languages** | TypeScript, JavaScript |
| **UI Components** | Storefront UI |
| **Server** | Express.js, Node.js (≥18) |
| **API Communication** | REST, GraphQL |
| **Package Management** | Yarn |
| **Build System** | Turbo, Rollup |
| **Versioning** | Changesets |
| **Testing** | Jest |
| **Containerization** | Docker |

Sources: [README.md:75-87]()

## Summary

Alokai provides a comprehensive ecosystem for building modern, high-performance eCommerce storefronts with the following key advantages:

1. **Composable Architecture**: Enables picking and choosing components as needed
2. **Frontend Framework Flexibility**: Supports both Vue.js and React.js
3. **Backend Agnosticism**: Works with any backend with an API
4. **Extensibility**: Each component can be extended to meet specific requirements
5. **Multi-Store Support**: Built-in support for multi-tenant applications

The key components (SDK, Middleware, and extensions like Multistore) work together to provide a smooth path from frontend to backend, enabling developers to create rich eCommerce experiences without being tied to specific technologies or platforms.

For detailed information about specific components, refer to their respective documentation pages:
- Architecture: [Architecture](#2)
- SDK: [SDK Deep Dive](#5)
- Middleware: [Middleware Deep Dive](#6)
- Multistore Extension: [Multistore Extension](#6.3)

Sources: [README.md:55-62](), [README.md:89-91]()

---

