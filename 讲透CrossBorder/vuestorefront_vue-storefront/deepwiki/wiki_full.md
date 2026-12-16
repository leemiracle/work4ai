# Page: Overview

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

# Page: Architecture

# Architecture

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



This document provides a comprehensive overview of the Vue Storefront (Alokai) architecture. It describes the high-level system components, their relationships, and how they work together to create a flexible, composable commerce solution. 

For detailed information about the SDK implementation, see [SDK Deep Dive](#5).
For information about middleware implementation details, see [Middleware Deep Dive](#6).

## High-Level System Architecture

The Alokai system follows a layered architecture that separates concerns and enables flexibility across the entire stack.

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
        SDK["@vue-storefront/sdk"] 
    end
    
    subgraph "Server Layer"
        Middleware["@vue-storefront/middleware"]
        Multistore["@vue-storefront/multistore"] --> Middleware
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

Sources:
- [README.md]()
- [packages/sdk/package.json]()
- [packages/middleware/package.json]()
- [packages/multistore/package.json]()

The architecture consists of:

1. **Frontend Layer**: Client-side application built with either Nuxt.js (Vue) or Next.js (React), using the Alokai Theme and Storefront UI components for UI presentation.

2. **Communication Layer (SDK)**: The `@vue-storefront/sdk` package that provides a type-safe API for frontend applications to communicate with the middleware.

3. **Server Layer (Middleware)**: The `@vue-storefront/middleware` package that routes requests to appropriate backend integrations and manages extension functionality.

4. **Integration Layer**: Adapters for various eCommerce platforms and APIs that translate between Alokai's standardized interfaces and specific backend APIs.

5. **Backend Systems**: External eCommerce platforms (like Commercetools, Magento, etc.) and other third-party APIs that provide actual data and business logic.

## Communication Flow

The following sequence diagram illustrates how a request flows through the system:

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant SDK as "@vue-storefront/sdk"
    participant Middleware as "@vue-storefront/middleware"
    participant Extensions as "Middleware Extensions"
    participant Integration as "Backend Integration"
    participant Backend as "Backend Service"
    
    Client->>SDK: Call API method (e.g., getProduct)
    SDK->>SDK: Apply request interceptors
    SDK->>Middleware: middlewareModule sends HTTP request
    Middleware->>Extensions: Apply extension hooks (beforeCreate)
    Note right of Extensions: Multistore extension modifies configuration based on domain
    Extensions->>Middleware: Return modified configuration
    Middleware->>Integration: ApiClientFactory forwards request to integration
    Integration->>Backend: Make API call
    Backend->>Integration: Return response
    Integration->>Middleware: Process response
    Middleware->>Extensions: Apply extension hooks (afterCall)
    Extensions->>Middleware: Return modified response
    Middleware->>SDK: Return HTTP response
    SDK->>SDK: Apply response interceptors
    SDK->>Client: Return data to client
```

Sources:
- [packages/sdk/CHANGELOG.md]()
- [packages/middleware/CHANGELOG.md]()
- [docs/content/3.middleware/4.reference/change-log.md]()
- [docs/content/4.sdk/5.reference/sdk-change-log.md]()

The request flow follows these steps:

1. The **Client Application** calls a method provided by the SDK (e.g., `sdk.commerce.getProduct()`).
2. The SDK's **request interceptors** can modify the request data or add headers.
3. The `middlewareModule` in the SDK sends an HTTP request to the Middleware.
4. The Middleware processes the request through registered **extensions** (like the Multistore extension).
5. Extensions can modify the request configuration (e.g., Multistore changes configuration based on domain).
6. The Middleware forwards the request to the appropriate integration via `ApiClientFactory`.
7. The Integration makes an API call to the Backend Service.
8. The response follows the reverse path back to the Client, being processed through:
   - Integration response processing
   - Middleware extension hooks (e.g., `afterCall`)
   - SDK response interceptors

## Core Components

### SDK (Communication Layer)

The SDK (`@vue-storefront/sdk`) serves as the communication layer between frontend applications and the middleware. It provides a structured, type-safe way to make API calls.

```mermaid
graph TD
    subgraph "SDK Core Components"
        initSDK["initSDK()"]
        buildModule["buildModule()"]
        middlewareModule["middlewareModule<Endpoints>"]
        EventManager["EventManager"]
        SdkHttpError["SdkHttpError"]
    end
    
    subgraph "SDK Functionality"
        Interceptors["Request/Response Interceptors"]
        Extensions["SDK Extensions"]
        HTTPClient["Default HTTP Client"]
    end
    
    initSDK --> buildModule
    buildModule --> middlewareModule
    middlewareModule --> HTTPClient
    
    Interceptors --- EventManager
    Extensions --> middlewareModule
    HTTPClient --- SdkHttpError
```

Sources:
- [packages/sdk/CHANGELOG.md]()
- [docs/content/4.sdk/5.reference/sdk-change-log.md]()
- [docs/content/4.sdk/4.api/sdk.api.json]()

Key SDK components:

| Component | Description |
|-----------|-------------|
| `initSDK()` | Initializes the SDK with configuration and creates the SDK instance |
| `buildModule()` | Creates a module with specific functionality that can be extended |
| `middlewareModule<Endpoints>` | Standard module for communicating with middleware with type safety |
| `EventManager` | Manages events and interceptors for request/response processing |
| `SdkHttpError` | Error class for handling HTTP errors from the middleware |

The SDK supports features like:
- File uploads via multipart/form-data
- Customizable logging
- Method-specific request configuration
- Interceptors for request/response modification
- Extension system for adding functionality to modules

### Middleware (Server Layer)

The middleware (`@vue-storefront/middleware`) acts as a bridge between the frontend SDK and backend integrations. It provides routing, authentication, extension processing, and more.

```mermaid
graph TD
    subgraph "Middleware Core Components"
        createServer["createServer()"]
        ApiClientFactory["ApiClientFactory"]
        defaultErrorHandler["defaultErrorHandler"]
        readyzEndpoint["/readyz endpoint"]
    end
    
    subgraph "Extension System"
        ExtensionHooks["Extension Hooks"]
        ExtensionAPI["Extension API Methods"]
        ApiClientExtension["ApiClientExtension interface"]
    end
    
    subgraph "Integration System"
        ApiClient["ApiClient interface"]
        IntegrationContext["Integration Context"]
        WithoutContext["WithoutContext type"]
    end
    
    createServer --> ApiClientFactory
    ApiClientFactory --> ApiClient
    ExtensionHooks --> ApiClientFactory
    
    createServer --> readyzEndpoint
    createServer --> defaultErrorHandler
    
    ExtensionAPI --> IntegrationContext
    ApiClientExtension --> ExtensionHooks
    WithoutContext --> ApiClient
```

Sources:
- [packages/middleware/CHANGELOG.md]()
- [docs/content/3.middleware/4.reference/change-log.md]()
- [docs/content/3.middleware/3.api/middleware.api.json]()

Key middleware components:

| Component | Description |
|-----------|-------------|
| `createServer()` | Creates an Express server with configured integrations and extensions |
| `ApiClientFactory` | Factory for creating API clients for backend integrations |
| `defaultErrorHandler` | Standard error handler for API errors |
| `ApiClient` | Interface defining the structure of an integration client |
| `ApiClientExtension` | Interface for creating middleware extensions |

The middleware provides features like:
- File upload handling
- Robust logging system
- Extension system for customizing behavior
- Health check endpoint (`/readyz`) for Kubernetes
- Configurable error handling
- Support for GET and POST methods

### Multistore Extension

The Multistore extension (`@vue-storefront/multistore`) is a key middleware extension that enables multi-store functionality by customizing configuration based on the domain.

```mermaid
graph TD
    subgraph "Multistore Components"
        createMultistoreExtension["createMultistoreExtension()"]
        MultistoreExtensionMethods["MultistoreExtensionMethods interface"]
        CacheManager["CacheManager interface"]
    end
    
    subgraph "Multistore Functionality"
        fetchConfiguration["fetchConfiguration()"]
        mergeConfigurations["mergeConfigurations()"]
        cacheManagerFactory["cacheManagerFactory()"]
    end
    
    createMultistoreExtension --> MultistoreExtensionMethods
    MultistoreExtensionMethods --> fetchConfiguration
    MultistoreExtensionMethods --> mergeConfigurations
    MultistoreExtensionMethods --> cacheManagerFactory
    
    cacheManagerFactory --> CacheManager
    CacheManager --> StoreConfig["StoreConfig type"]
```

Sources:
- [packages/multistore/CHANGELOG.md]()
- [docs/content/3.middleware/4.reference/multistore/change-log.md]()
- [docs/content/3.middleware/3.api/multistore.api.json]()

Key Multistore components:

| Component | Description |
|-----------|-------------|
| `createMultistoreExtension()` | Creates the extension with the provided configuration |
| `MultistoreExtensionMethods` | Interface defining required methods for the extension |
| `CacheManager` | Interface for caching store configurations |
| `fetchConfiguration()` | Retrieves store configuration based on domain |
| `mergeConfigurations()` | Combines base and store-specific configurations |

The Multistore extension supports:
- Asynchronous configuration fetching
- Customizable caching strategies
- Domain-based store identification
- Configuration merging strategies

## Integration Architecture

Alokai connects to backend systems through the integration layer, which follows a standardized pattern:

```mermaid
graph TD
    subgraph "Middleware"
        createServer["createServer()"]
        middleware["middleware.config.ts"]
    end
    
    subgraph "Integration API"
        apiClientFactory["apiClientFactory"]
        createApiClient["createApiClient()"]
        apiMethods["API Methods"]
    end
    
    subgraph "Integration Customization"
        onCreate["onCreate function"]
        extensions["Integration Extensions"]
        errorHandler["Custom Error Handler"]
    end
    
    subgraph "Backend Connection"
        client["Backend API Client"]
        backendAPI["Backend API"]
    end
    
    middleware --> createServer
    middleware --> apiClientFactory
    
    apiClientFactory --> createApiClient
    createApiClient --> apiMethods
    onCreate --> client
    
    extensions --> apiMethods
    errorHandler --> apiMethods
    
    apiMethods --> client
    client --> backendAPI
```

Sources:
- [packages/middleware/CHANGELOG.md]()
- [docs/content/3.middleware/4.reference/change-log.md]()
- [docs/content/3.middleware/3.api/middleware.api.json]()

Key integration components:

| Component | Description |
|-----------|-------------|
| `apiClientFactory` | Creates a factory for API clients with the specified methods |
| `createApiClient` | Creates an API client for a specific integration |
| `onCreate` | Function that initializes the backend client |
| API Methods | Methods for interacting with the backend API |
| Error Handler | Custom error handling for the integration |

Integrations can be customized with:
- Extensions for additional functionality
- Custom error handling
- Context-aware API methods
- Integration-specific configuration

## Configuration Structure

Alokai uses a hierarchical configuration structure that spans across the different layers:

```mermaid
graph TD
    subgraph "Frontend Configuration"
        sdkConfig["SDK Configuration"]
        moduleConfig["Module Configuration"]
        middlewareUrl["Middleware URL"]
    end
    
    subgraph "Middleware Configuration"
        middlewareConfig["middleware.config.ts"]
        integrationConfig["Integration Configuration"]
        extensionConfig["Extension Configuration"]
    end
    
    subgraph "Extension Configuration"
        multistoreConfig["Multistore Configuration"]
        otherExtConfig["Other Extension Configs"]
    end
    
    subgraph "Backend Configuration"
        backendConfig["Backend API Configuration"]
        authConfig["Authentication Configuration"]
    end
    
    sdkConfig --> moduleConfig
    moduleConfig --> middlewareUrl
    
    middlewareConfig --> integrationConfig
    middlewareConfig --> extensionConfig
    
    extensionConfig --> multistoreConfig
    extensionConfig --> otherExtConfig
    
    integrationConfig --> backendConfig
    integrationConfig --> authConfig
```

Sources:
- [packages/sdk/CHANGELOG.md]()
- [packages/middleware/CHANGELOG.md]()
- [packages/multistore/CHANGELOG.md]()
- [docs/content/4.sdk/5.reference/sdk-change-log.md]()
- [docs/content/3.middleware/4.reference/change-log.md]()

Key configuration examples:

1. SDK Configuration (Frontend):
```javascript
const sdk = initSDK({
  commerce: buildModule(middlewareModule<Endpoints>, {
    apiUrl: "http://localhost:8181/commerce",
    logger: true,
    methodsRequestConfig: {
      getProduct: {
        method: "GET",
        headers: { "X-Header-Name": "Value" }
      }
    }
  })
});
```

2. Middleware Configuration (Server):
```javascript
// middleware.config.ts
export default {
  integrations: {
    commerce: {
      location: "@vue-storefront/commerce-api/server",
      configuration: { /* integration-specific config */ },
      extensions: (predefinedExtensions) => [
        ...predefinedExtensions,
        createMultistoreExtension(multistoreConfig)
      ]
    }
  }
};
```

3. Multistore Extension Configuration:
```javascript
// multistore.config.ts
export const multistoreConfig = {
  fetchConfiguration: async ({ domain }) => {
    // Fetch configuration based on domain
    return { /* store-specific configuration */ };
  },
  mergeConfigurations: ({ baseConfig, storeConfig }) => {
    // Merge base and store configurations
    return { ...baseConfig, ...storeConfig };
  },
  cacheManagerFactory: () => ({
    async get(key) { /* get from cache */ },
    async set(key, value) { /* set in cache */ }
  })
};
```

## Extensibility Model

One of the core strengths of Alokai is its extensibility at every layer of the architecture:

```mermaid
graph TD
    subgraph "SDK Extensions"
        sdkExtensions["SDK Module Extensions"]
        interceptors["Request/Response Interceptors"]
    end
    
    subgraph "Middleware Extensions"
        middlewareExtensions["Middleware Extensions"]
        hooks["Extension Hooks"]
        extendApp["extendApp Function"]
        extendApiMethods["Extended API Methods"]
    end
    
    subgraph "Integration Extensions"
        integrationExtensions["Integration Extensions"]
        customApiMethods["Custom API Methods"]
        customErrorHandling["Custom Error Handling"]
    end
    
    sdkExtensions --> interceptors
    
    middlewareExtensions --> hooks
    middlewareExtensions --> extendApp
    middlewareExtensions --> extendApiMethods
    
    integrationExtensions --> customApiMethods
    integrationExtensions --> customErrorHandling
    
    hooks --> beforeCreate["beforeCreate Hook"]
    hooks --> afterCreate["afterCreate Hook"]
    hooks --> beforeCall["beforeCall Hook"]
    hooks --> afterCall["afterCall Hook"]
```

Sources:
- [packages/sdk/CHANGELOG.md]()
- [packages/middleware/CHANGELOG.md]()
- [docs/content/3.middleware/3.api/middleware.api.json]()
- [docs/content/4.sdk/4.api/sdk.api.json]()

The extensibility model allows for:

1. SDK Extensions:
   - Custom modules and module extensions
   - Request and response interceptors
   - Custom HTTP clients

2. Middleware Extensions:
   - Hooks for request/response processing
   - App extension for adding Express routes
   - Extended API methods

3. Integration Extensions:
   - Custom API methods
   - Custom error handling
   - Backend-specific functionality

This layered extensibility provides maximum flexibility while maintaining a clean architecture and separation of concerns.

## Summary

The Alokai architecture provides a flexible, modular system for building eCommerce storefronts with:

1. Clear separation of concerns across layers
2. Standardized communication patterns
3. Extensible components at every level
4. Backend-agnostic design through integrations
5. Multi-store support via the Multistore extension

This architecture enables developers to create custom eCommerce experiences while leveraging pre-built components and standardized patterns, significantly reducing development time and complexity.

Sources:
- [README.md]()
- [packages/sdk/package.json]()
- [packages/middleware/package.json]()
- [packages/multistore/package.json]()

---

# Page: Frontend Layer

# Frontend Layer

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



The Frontend Layer in Alokai (formerly Vue Storefront) is the client-facing portion of the architecture responsible for rendering the user interface and handling user interactions. It provides a framework-agnostic approach to building eCommerce storefronts, allowing developers to choose between Vue.js and React.js ecosystems while leveraging specialized eCommerce components and functionality.

For information about how the Frontend Layer communicates with backend systems, see [Communication Layer (SDK)](#2.2).

## Architecture Overview

```mermaid
graph TD
    subgraph "Frontend Layer"
        Frontend["Frontend Application"]
        
        subgraph "Framework Options"
            NuxtApp["Nuxt.js Application\n(Vue.js-based)"]
            NextApp["Next.js Application\n(React.js-based)"]
        end
        
        subgraph "UI Components"
            Theme["Alokai Theme"]
            SFUI["Storefront UI"]
        end
        
        NuxtApp -->|"Implements"| Frontend
        NextApp -->|"Implements"| Frontend
        Theme -->|"Provides eCommerce templates"| Frontend
        SFUI -->|"UI component library"| Theme
    end
    
    SDK["SDK Layer\n(middlewareModule)"] <-->|"API Communication"| Frontend
```

Sources: [README.md:69-74]()

The Frontend Layer comprises four key components:

1. **Frontend Application**: The client-side application that end users interact with
2. **Framework Options**: Support for both Nuxt.js (Vue.js) and Next.js (React.js)
3. **Alokai Theme**: A comprehensive eCommerce theme providing page templates
4. **Storefront UI**: A specialized UI component library optimized for eCommerce interfaces

## Framework Support

Alokai provides robust support for two major frontend frameworks:

| Framework | Based On | Key Features | Benefits |
|-----------|----------|-------------|----------|
| Nuxt.js | Vue.js | Server-side rendering, static site generation, file-based routing | Vue.js ecosystem, composition API |
| Next.js | React.js | Server-side rendering, static site generation, API routes | React.js ecosystem, React hooks |

This dual-framework approach gives development teams the flexibility to choose the technology stack they're most comfortable with while still benefiting from the Alokai ecosystem.

Sources: [README.md:69-70](), [README.md:77-80]()

## Alokai Theme

The Alokai Theme is a fully functional eCommerce theme built on top of Storefront UI, providing:

- Complete page templates for common eCommerce flows (home, product, category, cart, checkout)
- Responsive layouts optimized for all device sizes
- Integration with the SDK for data fetching
- Customizable design system for branding

As stated in the README:

> **Alokai Theme** - fully functional eCommerce theme based on the Storefront UI library

Sources: [README.md:71]()

## Storefront UI

Storefront UI is a specialized UI component library designed specifically for building eCommerce interfaces, offering:

- Atomic design principles with composable components
- eCommerce-specific components (product cards, filters, etc.)
- Accessibility compliance
- Mobile-first responsive design

The README describes it as:

> **Storefront UI** - the Vue.js UI components library used to build the frontend application

Storefront UI serves as the foundation for the Alokai Theme, providing the building blocks for creating consistent and optimized eCommerce interfaces.

Sources: [README.md:61-62](), [README.md:72]()

## SDK Integration

The Frontend Layer connects to backend services through the SDK's `middlewareModule`, which standardizes API communication:

```mermaid
sequenceDiagram
    participant Client as "Frontend Component"
    participant SDK as "SDK (middlewareModule)"
    participant Middleware as "Middleware Layer"
    participant Backend as "Backend Services"
    
    Client->>SDK: "sdk.commerce.getProduct({ id: '1' })"
    SDK->>SDK: "Apply request interceptors"
    SDK->>Middleware: "Send HTTP request"
    Middleware->>Backend: "Forward to appropriate service"
    Backend->>Middleware: "Return response data"
    Middleware->>SDK: "Process and return response"
    SDK->>SDK: "Apply response interceptors"
    SDK->>Client: "Return typed data to frontend"
```

Sources: [packages/sdk/CHANGELOG.md:179-180](), [packages/sdk/package.json:22-24]()

### Initializing the SDK

To connect the Frontend Layer to backend services, the SDK is initialized with the `middlewareModule`:

```javascript
import { initSDK, buildModule, middlewareModule } from "@vue-storefront/sdk";
import { Endpoints } from "integration-specific-api";

const sdk = initSDK({
  commerce: buildModule(middlewareModule<Endpoints>, {
    apiUrl: "http://localhost:8181/commerce",
    defaultRequestConfig: {
      headers: {
        // Default headers for all requests
      }
    }
  })
});
```

### Using the SDK in Components

The SDK provides type-safe methods for interacting with backend services:

```javascript
// Vue component example
const { data, loading, error } = await sdk.commerce.getProduct({ id: '1' });

// React component example
const [product, setProduct] = useState(null);
useEffect(() => {
  sdk.commerce.getProduct({ id: '1' })
    .then(result => setProduct(result))
    .catch(error => console.error(error));
}, []);
```

Sources: [packages/sdk/CHANGELOG.md:14-29]()

## Development Process

Building a storefront with Alokai involves:

```mermaid
graph TD
    A["Select Framework\n(Nuxt.js or Next.js)"]
    B["Install Alokai Theme\nand Dependencies"]
    C["Configure SDK with\nmiddlewareModule"]
    D["Customize Theme\nand Components"]
    E["Implement Business Logic"]
    F["Connect to Backend\nvia Middleware"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

1. **Framework Selection**: Choose between Nuxt.js (Vue) or Next.js (React)
2. **Installation**: Set up the Alokai Theme and dependencies
3. **SDK Configuration**: Configure the SDK to communicate with the Middleware
4. **Customization**: Customize the theme and components
5. **Business Logic**: Implement frontend business logic
6. **Backend Connection**: Connect to backend services via Middleware

Sources: [README.md:55-74]()

## File Upload Support

As of SDK version 3.4.0, the Frontend Layer supports file uploads with multipart/form-data:

```typescript
// Upload a file using multipart/form-data
await sdk.commerce.uploadFile(
  { file: new File(["content"], "test.txt", { type: "text/plain" }) },
  prepareConfig({
    headers: {
      "Content-Type": "multipart/form-data",
    },
  })
);
```

The SDK automatically handles File and Blob objects in request parameters, making it seamless to implement file upload functionality in the frontend.

Sources: [packages/sdk/CHANGELOG.md:14-29](), [packages/middleware/CHANGELOG.md:55-71]()

## Performance Optimizations

The Frontend Layer includes several performance optimizations:

- **Server-side rendering** (SSR) for improved SEO and initial load times
- **Static site generation** (SSG) for pre-rendering static content
- **Code splitting** for optimized bundle sizes
- **Lazy loading** of components and routes
- **Image optimization** for faster page loads
- **Client-side caching** to minimize redundant API calls

These optimizations ensure that storefronts built with Alokai provide a fast and responsive user experience, which is critical for eCommerce conversion rates.

## Customization Capabilities

Alokai provides several ways to customize the Frontend Layer:

| Customization Type | Description | Approach |
|--------------------|-------------|----------|
| Theme Customization | Override theme components and styles | Extend the Alokai Theme |
| Custom Components | Create new UI components | Build on top of Storefront UI |
| Layout Modifications | Change page structures | Override layout templates |
| Custom Routes | Add new pages and routes | Use framework routing system |
| API Integration | Extend API functionality | Configure SDK with custom methods |

This flexibility allows for building unique storefront experiences while leveraging the Alokai ecosystem.

## Integration with Multistore Extension

The Frontend Layer can work with multiple store configurations using the Multistore Extension. This extension allows for dynamic configuration based on the store context (e.g., domain, URL path):

```mermaid
sequenceDiagram
    participant Frontend as "Frontend Layer"
    participant SDK as "SDK"
    participant Middleware as "Middleware"
    participant Multistore as "Multistore Extension"
    participant Backend as "Backend Services"
    
    Frontend->>SDK: "Make API request"
    SDK->>Middleware: "HTTP request with store context"
    Middleware->>Multistore: "Apply multistore extension"
    Multistore->>Multistore: "Determine store configuration"
    Multistore->>Middleware: "Apply store-specific config"
    Middleware->>Backend: "Forward request with store context"
    Backend->>Middleware: "Return store-specific response"
    Middleware->>SDK: "Return processed response"
    SDK->>Frontend: "Update UI with store-specific data"
```

The Multistore Extension works by modifying the configuration based on the store context, allowing the same frontend codebase to serve multiple store configurations.

Sources: [packages/multistore/CHANGELOG.md:21-38](), [packages/multistore/package.json:22-25]()

---

# Page: Communication Layer (SDK)

# Communication Layer (SDK)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



The Communication Layer in Alokai is implemented through the SDK package, which serves as the bridge between the Frontend Layer and the Server Layer (Middleware). This document details the architecture, components, and functionality of the SDK, explaining how it facilitates communication between frontend applications and backend services.

For information about the Server Layer that the SDK communicates with, see [Server Layer (Middleware)](#2.3).

## Overview

The SDK provides a standardized way for frontend applications to communicate with backend services through the Alokai Middleware. It abstracts away the complexities of HTTP communication, error handling, and request/response processing, offering a clean and consistent API for frontend developers.

```mermaid
graph TD
    subgraph "Client Application"
        frontend["Frontend (Nuxt.js/Next.js)"]
    end
    
    subgraph "Communication Layer"
        sdk["SDK (@vue-storefront/sdk)"]
        subgraph "SDK Components"
            initSDK["initSDK()"]
            buildModule["buildModule()"]
            middlewareModule["middlewareModule"]
            interceptors["Interceptors"]
            httpClient["HTTP Client"]
        end
    end
    
    subgraph "Server Layer"
        middleware["Middleware (@vue-storefront/middleware)"]
    end
    
    subgraph "Backend Systems"
        integrations["Backend Integrations"]
        apis["External APIs"]
    end
    
    frontend --> sdk
    sdk --> middleware
    middleware --> integrations
    integrations --> apis
    
    initSDK --> buildModule
    buildModule --> middlewareModule
    middlewareModule --> interceptors
    interceptors --> httpClient
    httpClient --> middleware
```

Sources: 
- [packages/sdk/package.json]()
- [packages/middleware/package.json]()

## SDK Architecture

The SDK is built with a modular architecture that emphasizes flexibility and extensibility. The key components work together to create a seamless communication layer between frontend applications and the middleware.

### Core Components

```mermaid
graph TD
    subgraph "SDK Core Components"
        initSDK["initSDK()"]
        buildModule["buildModule()"]
        middlewareModule["middlewareModule<T>"]
        extend["extend()"]
        eventManager["EventManager"]
    end
    
    subgraph "HTTP Communication"
        httpClient["HTTP Client"]
        requestConfig["Request Configuration"]
        errorHandler["Error Handler"]
    end
    
    subgraph "Interception System"
        beforeInterceptors["Before Interceptors"]
        afterInterceptors["After Interceptors"]
        aroundInterceptors["Around Interceptors"]
    end
    
    initSDK --> buildModule
    buildModule --> middlewareModule
    extend --> middlewareModule
    
    middlewareModule --> httpClient
    middlewareModule --> requestConfig
    
    beforeInterceptors --> httpClient
    httpClient --> afterInterceptors
    aroundInterceptors --> httpClient --> aroundInterceptors
    
    errorHandler --> httpClient
    
    eventManager --> beforeInterceptors
    eventManager --> afterInterceptors
    eventManager --> aroundInterceptors
```

Sources:
- [packages/sdk/CHANGELOG.md]()
- [docs/content/4.sdk/4.api/sdk.api.json]()

1. **initSDK**: The entry point function that initializes the SDK with configurations for different modules.

2. **buildModule**: Assembles modules with their configurations and optional extensions.

3. **middlewareModule**: A specialized module designed to communicate with the Alokai Middleware, handling HTTP requests, responses, and error management.

4. **extend**: Allows extending existing modules with additional functionality or overridden methods.

5. **EventManager**: Manages the SDK's event system, facilitating the registration and execution of interceptors.

## Communication Flow

When a client application makes an API call through the SDK to access backend services, the request follows a specific flow:

```mermaid
sequenceDiagram
    participant Client as Client Application
    participant SDK as SDK (initSDK)
    participant Module as middlewareModule
    participant Interceptors as Interceptors
    participant HTTP as HTTP Client
    participant Middleware as Alokai Middleware
    participant Backend as Backend Service
    
    Client->>SDK: Call API method (e.g., getProduct)
    SDK->>Module: Forward method call
    
    Module->>Interceptors: Apply request interceptors
    Interceptors->>Module: Modified request
    
    Module->>HTTP: Make HTTP request
    
    HTTP->>Middleware: Send request
    Middleware->>Backend: Process request
    Backend->>Middleware: Send response
    Middleware->>HTTP: Return response
    
    HTTP->>Module: Raw response
    Module->>Interceptors: Apply response interceptors
    Interceptors->>Module: Modified response
    
    Module->>SDK: Process response
    SDK->>Client: Return final data
    
    Note over HTTP,Middleware: Error handling occurs at each step
```

Sources:
- [packages/sdk/CHANGELOG.md]()
- [docs/content/4.sdk/5.reference/sdk-change-log.md]()

## The middlewareModule

The `middlewareModule` is the core component that facilitates communication between the SDK and the Middleware. It's designed to be generic and can work with any API endpoint structure.

### Configuration Options

| Option | Type | Description |
|--------|------|-------------|
| `apiUrl` | string | The URL to the middleware integration endpoint |
| `cdnCacheBustingId` | string \| undefined | Optional identifier for CDN cache busting |
| `logger` | boolean \| object | Enables logging or provides a custom logger implementation |
| `defaultRequestConfig` | object | Default configuration for all requests |
| `methodsRequestConfig` | object | Method-specific request configurations |

Sources:
- [packages/sdk/CHANGELOG.md:89-117]()
- [docs/content/4.sdk/5.reference/sdk-change-log.md:99-117]()

### Using middlewareModule

```javascript
import { initSDK, buildModule, middlewareModule } from "@vue-storefront/sdk";
import { Endpoints } from "@vsf-enterprise/sapcc-api";

const sdk = initSDK({
  commerce: buildModule(middlewareModule<Endpoints>, {
    apiUrl: "http://localhost:8181/commerce",
    logger: true,
    methodsRequestConfig: {
      getProduct: {
        method: "GET",
        headers: {
          "X-Custom-Header": "value"
        }
      }
    },
    defaultRequestConfig: {
      headers: {
        "Authorization": "Bearer token"
      }
    }
  })
});

// Now you can use the SDK to make API calls
const product = await sdk.commerce.getProduct({ id: "123" });
```

Sources:
- [docs/content/4.sdk/5.reference/sdk-change-log.md:62-73]()
- [docs/content/4.sdk/5.reference/sdk-change-log.md:132-147]()

## Key Features

### Interceptors

Interceptors allow modifying requests before they are sent and responses before they are returned to the application. They provide powerful hooks into the request/response lifecycle.

```javascript
import { initSDK, buildModule, middlewareModule } from "@vue-storefront/sdk";

const sdk = initSDK({
  commerce: buildModule(middlewareModule, {
    apiUrl: "http://localhost:8181/commerce"
  })
});

// Add a request interceptor
sdk.commerce.$interceptors.request.use(config => {
  config.headers["X-Custom-Header"] = "value";
  return config;
});

// Add a response interceptor
sdk.commerce.$interceptors.response.use(response => {
  console.log("Response received:", response);
  return response;
});
```

Sources:
- [docs/content/4.sdk/4.api/sdk.api.json]()

### Error Handling

The SDK provides robust error handling for HTTP requests, automatically detecting errors and providing meaningful information:

```javascript
try {
  const product = await sdk.commerce.getProduct({ id: "invalid-id" });
} catch (error) {
  if (error.cause?.statusCode === 404) {
    console.error("Product not found");
  } else {
    console.error("An error occurred:", error.message);
  }
}
```

Sources:
- [packages/sdk/CHANGELOG.md:173-174]()
- [docs/content/4.sdk/5.reference/sdk-change-log.md:173-174]()

### File Uploads

The SDK supports multipart/form-data requests for file uploads:

```javascript
await sdk.commerce.uploadFile(
  { 
    file: new File(["content"], "test.txt", { type: "text/plain" }),
    productId: "123"
  },
  {
    headers: {
      "Content-Type": "multipart/form-data"
    }
  }
);
```

Sources:
- [packages/sdk/CHANGELOG.md:14-29]()
- [docs/content/4.sdk/5.reference/sdk-change-log.md:14-29]()

### CDN Support

The middlewareModule includes CDN support through the `cdnCacheBustingId` property for cache busting:

```javascript
const sdk = initSDK({
  commerce: buildModule(middlewareModule, {
    apiUrl: "http://localhost:8181/commerce",
    cdnCacheBustingId: process.env.CDN_CACHE_BUSTING_ID
  })
});
```

Sources:
- [packages/sdk/CHANGELOG.md:99-117]()
- [docs/content/4.sdk/5.reference/sdk-change-log.md:99-117]()

### Logging

The SDK includes logging capabilities that can be enabled through configuration:

```javascript
const sdk = initSDK({
  commerce: buildModule(middlewareModule, {
    apiUrl: "http://localhost:8181/commerce",
    logger: true // or provide a custom logger implementation
  })
});
```

You can also enable logging by setting the `ALOKAI_SDK_DEBUG` environment variable to `true`.

Sources:
- [packages/sdk/CHANGELOG.md:61-75]()
- [docs/content/4.sdk/5.reference/sdk-change-log.md:61-75]()

## Extending and Customizing

### Extending Modules

The SDK allows extending existing modules with additional functionality:

```javascript
import { extend } from "@vue-storefront/sdk";

const extendedModule = extend(baseModule, {
  methods: {
    customMethod: async (param) => {
      // Custom implementation
      return result;
    }
  }
});
```

Sources:
- [packages/sdk/CHANGELOG.md:183-184]()
- [docs/content/4.sdk/5.reference/sdk-change-log.md:183-184]()

### Method-Specific Configuration

You can configure specific settings for individual API methods:

```javascript
const sdk = initSDK({
  commerce: buildModule(middlewareModule, {
    apiUrl: "http://localhost:8181/commerce",
    methodsRequestConfig: {
      getProduct: {
        method: "GET" // Use GET instead of default POST
      },
      searchProducts: {
        headers: {
          "Cache-Control": "max-age=3600"
        }
      }
    }
  })
});
```

Sources:
- [packages/sdk/CHANGELOG.md:127-148]()
- [docs/content/4.sdk/5.reference/sdk-change-log.md:127-148]()

## Integration with Middleware

The SDK is designed to work seamlessly with the Alokai Middleware. When you make an API call through the SDK, it communicates with the corresponding middleware integration endpoint.

```mermaid
graph TD
    subgraph "Frontend Application"
        sdk["SDK"]
        nuxtIntegration["Nuxt Integration"]
        nextIntegration["Next Integration"]
        
        nuxtIntegration --> sdk
        nextIntegration --> sdk
    end
    
    subgraph "Communication"
        sdk --> middlewareModule["middlewareModule"]
        middlewareModule --> httpClient["HTTP Client"]
        httpClient --> middlewareEndpoint["Middleware Endpoint"]
    end
    
    subgraph "Middleware"
        middlewareEndpoint --> integration["Integration (e.g., commerce)"]
        integration --> apiClient["API Client"]
        apiClient --> externalAPI["External API"]
        
        middleware["Middleware Server"] --> integration
        extensions["Extensions (e.g., Multistore)"] --> middleware
    end
```

Sources:
- [packages/middleware/package.json]()
- [packages/multistore/package.json]()

The middleware provides additional capabilities like:
- Multistore support via the multistore extension
- Readiness probes for Kubernetes
- File upload support
- Customizable error handling
- Logger access

## Conclusion

The Communication Layer, implemented through the SDK, is a critical component of the Alokai architecture that standardizes and simplifies how frontend applications communicate with backend services. By providing a clean and consistent API, interceptors, error handling, and other powerful features, it allows developers to focus on building great e-commerce experiences without worrying about the complexities of backend communication.

---

# Page: Server Layer (Middleware)

# Server Layer (Middleware)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



The Server Layer, also known as the Middleware, is a crucial component in the Alokai (formerly Vue Storefront) architecture that acts as a bridge between the frontend client applications and backend eCommerce systems. It provides a unified API gateway, handling request/response processing, integration with various backend services, error handling, and extensibility features.

For information about the Communication Layer that connects to this middleware, see [Communication Layer (SDK)](#2.2).

## Key Features and Architecture

The Middleware serves as an intermediary layer that:

- Abstracts backend complexities from the frontend
- Provides a unified API for multiple backend services
- Offers security features and error handling
- Enables centralized caching and request orchestration
- Supports extensions for customizing functionality

```mermaid
flowchart TB
    subgraph "Frontend"
        SDK["SDK Client"]
    end

    subgraph "Server Layer"
        direction TB
        Server["Express Server\ncreateServer()"]
        ApiClients["API Clients"]
        Extensions["Extensions"]
        ErrorHandlers["Error Handlers"]
        FileUpload["File Upload"]
        Logging["Logging"]
        
        Server --> ApiClients
        Server --> Extensions
        Server --> ErrorHandlers
        Server --> FileUpload
        Server --> Logging
    end

    subgraph "Backend"
        Integration1["eCommerce Integration"]
        Integration2["CMS Integration"]
        Integration3["Search Integration"]
    end

    SDK <--> Server
    ApiClients <--> Integration1
    ApiClients <--> Integration2
    ApiClients <--> Integration3
    Extensions --> ApiClients
```

Sources:
- [packages/sdk/package.json:22-24]()
- [packages/middleware/package.json:22-32]()
- [docs/content/3.middleware/4.reference/change-log.md:3-405]()

## Core Components

### Server Creation

The `createServer` function is the entry point for creating a middleware instance. It initializes an Express server with predefined middleware, security settings, and API routes.

```typescript
// Example of middleware initialization
import { createServer } from "@vue-storefront/middleware";
import config from "./middleware.config";

const app = await createServer(config, {
  cors: { /* CORS options */ },
  bodyParser: { limit: "50mb" },
  readinessProbes: []
});

app.listen(4000, () => {
  console.log('Middleware running on port 4000');
});
```

Starting from version 5.0.0, the `createServer` function returns a Node.js HTTP `Server` instance instead of an Express instance, though both have the `.listen()` method.

Sources:
- [docs/content/3.middleware/4.reference/change-log.md:102-115]()
- [docs/content/3.middleware/4.reference/change-log.md:251-268]()

### API Client Factory

The middleware uses the `apiClientFactory` to create API clients for different integrations. Each API client is responsible for communicating with a specific backend service.

```mermaid
classDiagram
    class ApiClientFactory {
        +createApiClient(config)
    }
    
    class ApiClient {
        +api
        +client
        +settings
    }
    
    class Integration {
        +location
        +configuration
        +extensions
        +errorHandler
    }
    
    ApiClientFactory --> ApiClient : creates
    Integration --> ApiClient : configured by
    ApiClient --> "Backend Services" : communicates with
```

The API Client provides:
- Methods for communicating with backend services
- Configuration for the integration
- Extensions for modifying behavior

Sources:
- [docs/content/3.middleware/3.api/middleware.api.json:553-707]()
- [docs/content/3.middleware/4.reference/change-log.md:217-231]()

### Extension System

The middleware provides an extension system that allows for customizing and extending its functionality. Extensions can:

- Add new API methods
- Modify requests and responses
- Extend the Express app with new routes
- Apply hooks at different points in the request lifecycle

Popular extensions include the Multistore extension, which enables multi-store configuration management.

```typescript
// Example of a middleware extension
const extension = {
  name: 'custom-extension',
  hooks: () => ({
    beforeCreate: ({ configuration }) => configuration,
    afterCreate: ({ configuration }) => configuration,
    beforeCall: ({ args }) => args,
    afterCall: ({ response }) => response
  }),
  extendApiMethods: {
    customMethod: (context) => {
      // Custom method implementation
      return Promise.resolve({ data: 'custom data' });
    }
  }
};
```

Starting from version 4.3.0, extensions can use a factory function pattern for creating API methods:

```typescript
const extension = {
  name: 'custom-extension',
  extendApiMethods: ({ config }) => {
    return {
      customMethod: (context) => {
        // Use config in method implementation
        return Promise.resolve({ data: config.someValue });
      }
    };
  }
};
```

Sources:
- [docs/content/3.middleware/4.reference/change-log.md:140-164]()
- [docs/content/3.middleware/4.reference/change-log.md:170-195]()
- [docs/content/3.middleware/4.reference/change-log.md:200-231]()

## Request Flow

The middleware handles requests from the SDK through a well-defined flow that includes several processing stages.

```mermaid
sequenceDiagram
    participant Client as "Frontend Client"
    participant SDK as "SDK"
    participant Middleware as "Middleware Server"
    participant Extensions as "Middleware Extensions"
    participant ApiClient as "API Client"
    participant Backend as "Backend Service"
    
    Client->>SDK: Call API method
    SDK->>Middleware: HTTP Request
    
    Middleware->>Extensions: Apply beforeCreate hooks
    Extensions->>Middleware: Modified configuration
    
    Middleware->>ApiClient: Create API client
    
    Middleware->>Extensions: Apply beforeCall hooks
    Extensions->>Middleware: Modified request args
    
    Middleware->>ApiClient: Execute API method
    ApiClient->>Backend: Backend Request
    Backend->>ApiClient: Backend Response
    
    Middleware->>Extensions: Apply afterCall hooks
    Extensions->>Middleware: Modified response
    
    Middleware->>SDK: HTTP Response
    SDK->>Client: Return data
```

The middleware processes requests through the following stages:

1. **Request Reception**: Receives HTTP requests from the SDK
2. **Extension Processing**: Applies extensions and hooks
3. **API Client Execution**: Uses the appropriate API client to make backend requests
4. **Response Processing**: Processes responses and applies hooks
5. **Error Handling**: Handles errors with proper status codes

Sources:
- [docs/content/3.middleware/4.reference/change-log.md:200-231]()

## Error Handling

The middleware includes robust error handling capabilities to process errors from various sources and return appropriate responses.

Starting from version 5.3.0, the middleware exports a `defaultErrorHandler` that can be used in custom error handlers:

```typescript
import { defaultErrorHandler } from "@vue-storefront/middleware";

export const config = {
  integrations: {
    commerce: {
      errorHandler: (error, req, res) => {
        // Custom logic before delegating to default handler
        defaultErrorHandler(error, req, res);
      },
    },
  },
};
```

Error handling is designed to:
- Return appropriate HTTP status codes for different error types
- Hide sensitive error details in production
- Provide detailed error messages for debugging

Sources:
- [docs/content/3.middleware/4.reference/change-log.md:30-49]()
- [docs/content/3.middleware/4.reference/change-log.md:236-239]()
- [docs/content/3.middleware/4.reference/change-log.md:291-292]()
- [docs/content/3.middleware/4.reference/change-log.md:311-312]()

## Multistore Extension

The Multistore extension is a powerful feature that allows for dynamically changing the configuration based on the store context. It's particularly useful for applications serving multiple stores or brands from a single codebase.

```mermaid
flowchart TB
    Request["HTTP Request\nwith domain information"]
    CacheCheck["Check Cache"]
    FetchConfig["Fetch Configuration"]
    MergeConfig["Merge Configurations"]
    Cache["Set Cache"]
    Integration["Apply to Integration"]
    
    Request --> CacheCheck
    CacheCheck -->|"Cache miss"| FetchConfig
    FetchConfig --> MergeConfig
    MergeConfig --> Cache
    Cache --> Integration
    CacheCheck -->|"Cache hit"| Integration
```

The Multistore extension:
1. Intercepts requests and extracts domain/store information
2. Fetches store-specific configuration using provided methods
3. Merges base configuration with store-specific settings
4. Caches configurations to improve performance
5. Applies the resulting configuration to the integration

To use the Multistore extension:

```typescript
import { createMultistoreExtension } from "@vue-storefront/multistore";

export const multistoreExtension = createMultistoreExtension({
  fetchConfiguration: async ({ domain }) => {
    // Fetch store configuration based on domain
    return { 
      "store1.example.com": { storeId: "store1", /* other config */ },
      "store2.example.com": { storeId: "store2", /* other config */ }
    };
  },
  mergeConfigurations: ({ baseConfig, storeConfig }) => {
    // Merge base configuration with store-specific configuration
    return { ...baseConfig, ...storeConfig };
  },
  cacheManagerFactory: () => ({
    get: async (key) => { /* Get from cache */ },
    set: async (key, value) => { /* Set to cache */ }
  })
});
```

Sources:
- [docs/content/3.middleware/4.reference/multistore/change-log.md:20-38]()
- [docs/content/3.middleware/3.api/multistore.api.json:510-658]()
- [packages/multistore/package.json:1-28]()

## Advanced Features

### File Upload Support

Starting from version 5.2.0, the middleware supports file uploads with `multipart/form-data` content type:

```typescript
// Example of an endpoint that handles file uploads
export const upload = (context) => {
  // Files are available in the req.files object
  const { files } = context.req;
  
  // Process files
  
  return Promise.resolve({
    status: 200,
    message: "Files uploaded successfully"
  });
};
```

Sources:
- [docs/content/3.middleware/4.reference/change-log.md:55-71]()

### Kubernetes Readiness Probes

Starting from version 5.0.0, the middleware provides a `/readyz` endpoint for Kubernetes readiness probes:

```typescript
import { createServer } from "@vue-storefront/middleware";

const app = await createServer(config, {
  readinessProbes: [] // Can be an empty array
});
```

This endpoint returns a 200 status code when the middleware is ready to serve requests.

Sources:
- [docs/content/3.middleware/4.reference/change-log.md:117-128]()

### Logging System

As of version 5.1.0, the middleware includes a robust logging system accessible across the application:

```typescript
// Using logger in an API method
export const getProduct = (context) => {
  const { logger } = context;
  
  logger.info('Fetching product', { productId: context.params.id });
  
  // API implementation
};
```

The logger provides different verbosity levels and can be configured to meet specific logging needs.

Sources:
- [docs/content/3.middleware/4.reference/change-log.md:91-91]()
- [docs/content/3.middleware/3.api/middleware.api.json:359-435]()

## Configuration Options

The middleware is configured through a `middleware.config.ts` file, which defines integrations, their configurations, and extensions.

```typescript
// Example middleware.config.ts
export default {
  integrations: {
    ecommerce: {
      location: '@vue-storefront/ecommerce-api/server',
      configuration: {
        api: {
          url: 'https://api.ecommerce.com',
          auth: {
            username: 'username',
            password: 'password'
          }
        }
      },
      extensions: (extensions) => [
        ...extensions,
        // Additional extensions
      ]
    }
  }
};
```

Starting from version 3.10.0, the `createServer` function accepts additional options for configuring Express middleware:

```typescript
createServer(config, {
  cors: {
    origin: "http://localhost:3000",
    credentials: true,
  },
  bodyParser: {
    limit: "50mb",
  },
  cookieParser: {
    secret: "secret",
  },
});
```

Sources:
- [docs/content/3.middleware/4.reference/change-log.md:251-268]()

## Integration with SDK

The middleware layer works closely with the SDK's `middlewareModule`, which is responsible for communicating with the middleware from the frontend.

```mermaid
sequenceDiagram
    participant FE as "Frontend Application"
    participant SDK as "SDK middlewareModule"
    participant MW as "Middleware Server"
    participant BE as "Backend Services"
    
    FE->>SDK: sdk.module.method(params)
    SDK->>SDK: Apply interceptors
    SDK->>MW: HTTP request to middleware
    MW->>MW: Process request with extensions
    MW->>BE: Request to backend service
    BE->>MW: Response from backend
    MW->>MW: Process response with extensions
    MW->>SDK: HTTP response
    SDK->>SDK: Apply response interceptors
    SDK->>FE: Return response data
```

To use the middleware from the frontend:

```typescript
import { initSDK, buildModule, middlewareModule } from "@vue-storefront/sdk";
import type { Endpoints } from "@vue-storefront/some-integration-api";

const sdk = initSDK({
  commerce: buildModule(middlewareModule<Endpoints>, {
    apiUrl: "http://localhost:4000/commerce",
    defaultRequestConfig: {
      headers: { /* Default headers */ }
    }
  })
});

// Using the SDK
const product = await sdk.commerce.getProduct({ id: "123" });
```

Sources:
- [packages/sdk/CHANGELOG.md:179-180]()
- [packages/sdk/CHANGELOG.md:63-72]()

## Security Features

The middleware includes several security features to protect applications:

1. **CORS Protection**: Configurable CORS settings to control which domains can access the middleware
2. **Helmet**: Uses the Helmet package to set various HTTP headers for security
3. **XSS Protection**: As of version 5.0.1, parameters are sanitized to prevent XSS attacks
4. **Cookie Parsing**: Secure cookie parsing with optional secret key

Sources:
- [packages/middleware/package.json:22-32]()
- [docs/content/3.middleware/4.reference/change-log.md:97-97]()

## Performance Considerations

The middleware is designed for high performance, with features that optimize response times:

1. **Caching**: Extensions like Multistore support caching to reduce fetch times
2. **Error Handling**: Proper error handling prevents cascading failures
3. **Efficient Request Processing**: Streamlined request flow for minimal overhead
4. **Connection Management**: Proper handling of connection issues with accurate HTTP status codes

Sources:
- [docs/content/3.middleware/4.reference/change-log.md:291-292]()
- [docs/content/3.middleware/4.reference/multistore/change-log.md:20-38]()

## Conclusion

The Server Layer (Middleware) is a critical component in the Alokai architecture that provides a flexible and extensible bridge between frontend applications and backend services. Its modular design, extension system, and robust feature set make it a powerful tool for building modern eCommerce applications.

For detailed information about how to integrate with backend services, see [Backend Integrations](#2.4).

---

# Page: Backend Integrations

# Backend Integrations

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



## Purpose and Scope

This document provides a detailed explanation of how Alokai (formerly Vue Storefront) connects to various eCommerce platforms and backend services through its integration layer. Backend integrations serve as the bridge between the Alokai middleware and external systems, allowing the frontend application to communicate with any backend that has an API.

For information about the middleware itself, see [Server Layer (Middleware)](#2.3). For details about how the SDK communicates with the middleware, see [Communication Layer (SDK)](#2.2).

## Integration Architecture

Backend integrations in Alokai follow a structured architecture that enables communication between the frontend application and various backend services.

```mermaid
flowchart TD
    subgraph "Frontend Application"
        client["Client Browser"]
        frontend["Frontend (Nuxt.js/Next.js)"]
        client --> frontend
    end

    subgraph "Communication Layer"
        sdk["SDK"]
        frontend <--> sdk
    end

    subgraph "Server Layer"
        middleware["Middleware"]
        sdk <--> middleware
    end

    subgraph "Integration Layer"
        integrations["Backend Integrations"]
        middleware <--> integrations
    end

    subgraph "Backend Systems"
        commerceTools["commerceTools"]
        sapcc["SAP Commerce Cloud"]
        shopify["Shopify"]
        magento["Adobe Commerce"]
        otherAPI["Other APIs"]
        
        integrations --> commerceTools
        integrations --> sapcc
        integrations --> shopify
        integrations --> magento
        integrations --> otherAPI
    end

    classDef layer fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class "Frontend Application" layer
    class "Communication Layer" layer
    class "Server Layer" layer
    class "Integration Layer" layer
    class "Backend Systems" layer
```

Sources: [README.md:57-57]()

### Key Components of Integration Architecture

1. **Middleware**: Serves as the server-side component that handles API requests from the frontend and routes them to the appropriate integration.
2. **Integration Packages**: Specific connectors for different eCommerce platforms like commerceTools, Shopify, etc.
3. **API Client Factory**: Creates API clients for each integration with the appropriate configuration.
4. **Extensions**: Optional components that can modify the behavior of integrations (e.g., multistore extension for handling multiple store configurations).

Sources: [packages/middleware/package.json](), [packages/sdk/package.json]()

## Integration Request Flow

The following sequence diagram illustrates the flow of a request from the frontend application through the integration layer to a backend service and back.

```mermaid
sequenceDiagram
    participant Client as "Frontend Client"
    participant SDK as "Alokai SDK"
    participant Middleware as "Alokai Middleware"
    participant Integration as "Backend Integration"
    participant Backend as "Backend Service API"
    
    Client->>SDK: Call API method (e.g., getProduct)
    SDK->>SDK: Apply request interceptors
    SDK->>Middleware: Send HTTP request to middleware endpoint
    Middleware->>Middleware: Process request through extensions
    Middleware->>Integration: Route request to appropriate integration
    Integration->>Integration: Transform request for backend format
    Integration->>Backend: Make API call to backend service
    Backend->>Integration: Return response data
    Integration->>Integration: Transform response to common format
    Integration->>Middleware: Return processed response
    Middleware->>Middleware: Apply response extensions
    Middleware->>SDK: Return HTTP response
    SDK->>SDK: Apply response interceptors
    SDK->>Client: Return data to client application
```

Sources: [packages/middleware/CHANGELOG.md](), [packages/sdk/CHANGELOG.md]()

## Configuring Backend Integrations

Backend integrations are configured in the middleware configuration file, typically named `middleware.config.js` or `middleware.config.ts`. Each integration is defined with its own configuration parameters.

### Basic Integration Configuration Structure

```mermaid
graph TD
    config["middleware.config.ts"] --> integrations["integrations object"]
    integrations --> integration1["integration1: {...}"]
    integrations --> integration2["integration2: {...}"]
    integrations --> integrationN["integrationN: {...}"]
    
    integration1 --> location1["location: path to integration package"]
    integration1 --> configuration1["configuration: integration specific settings"]
    integration1 --> extensions1["extensions: array of middleware extensions"]
    
    configuration1 --> apiUrl["apiUrl: backend API endpoint"]
    configuration1 --> apiKey["apiKey: authentication credentials"]
    configuration1 --> otherParams["Other integration-specific parameters"]
```

Sources: [packages/middleware/package.json](), [packages/middleware/CHANGELOG.md]()

### Integration Configuration Example

Below is an example of how an integration might be configured in the middleware configuration:

```javascript
// Example middleware.config.js
export default {
  integrations: {
    commerceTools: {
      location: '@vue-storefront/commercetools-api/server',
      configuration: {
        apiUrl: process.env.CT_API_URL,
        authHost: process.env.CT_AUTH_HOST,
        projectKey: process.env.CT_PROJECT_KEY,
        clientId: process.env.CT_CLIENT_ID,
        clientSecret: process.env.CT_CLIENT_SECRET,
        scopes: [process.env.CT_SCOPES]
      }
    },
    otherIntegration: {
      // Other integration configuration
    }
  }
}
```

## Integration API Client

Each backend integration creates an API client that handles communication with the backend service. The API client is created using the `apiClientFactory` provided by the middleware package.

```mermaid
classDiagram
    class ApiClient {
        +api: API methods
        +client: Backend client instance
        +settings: Configuration
    }
    
    class Integration {
        +createApiClient()
        +api: Object
        +client: Object
    }
    
    class apiClientFactory {
        +onCreate(config)
        +api: Object
    }
    
    apiClientFactory --> Integration: creates
    Integration --> ApiClient: returns
```

Sources: [packages/middleware/CHANGELOG.md:302-399]()

### Creating an Integration API Client

The API client for an integration is created using the `apiClientFactory` function, which takes an object with an `onCreate` method and an `api` object:

```javascript
// Example of creating an API client for an integration
import { apiClientFactory } from '@vue-storefront/middleware';

const { createApiClient } = apiClientFactory({
  // Called once when the client is created
  onCreate: async (config) => {
    // Initialize the backend client with the config
    const client = createBackendClient(config);
    
    return {
      config,
      client
    };
  },
  
  // API methods that will be exposed to the middleware
  api: {
    getProduct: (context, params) => {
      // Implementation of the getProduct method
      return context.client.products.get(params);
    },
    // Other API methods
  }
});

export { createApiClient };
```

Sources: [packages/middleware/CHANGELOG.md:200-231]()

## Integration Extensions

Integration extensions provide a way to enhance or modify the behavior of integrations. Extensions can add new API methods, modify requests and responses, or perform other operations during the integration lifecycle.

### Middleware Extension Flow

```mermaid
flowchart TD
    request["Incoming Request"]
    beforeCreate["beforeCreate Hook"]
    afterCreate["afterCreate Hook"]
    beforeCall["beforeCall Hook"]
    afterCall["afterCall Hook"]
    
    request --> beforeCreate
    beforeCreate --> |"Modify Configuration"| afterCreate
    afterCreate --> |"API Client Created"| beforeCall
    beforeCall --> |"Modify Request Args"| integration["Integration API Call"]
    integration --> |"API Response"| afterCall
    afterCall --> |"Modify Response"| response["Return Response"]
```

Sources: [packages/middleware/CHANGELOG.md:200-214](), [docs/content/3.middleware/4.reference/change-log.md:178-196]()

### Example: Multistore Extension

One important extension is the multistore extension, which allows handling multiple store configurations based on the request domain.

```mermaid
flowchart LR
    request["Request with Domain"]
    cache["Cache Manager"]
    fetch["fetchConfiguration"]
    merge["mergeConfigurations"]
    
    request --> |"Check domain"| cache
    cache --> |"Cache miss"| fetch
    fetch --> |"Store configurations"| merge
    merge --> |"Final configuration"| api["API Client with Store-specific Config"]
    cache --> |"Cache hit"| api
```

Sources: [packages/multistore/package.json](), [packages/multistore/CHANGELOG.md](), [docs/content/3.middleware/4.reference/multistore/change-log.md]()

### Creating a Multistore Extension

The multistore extension is created using the `createMultistoreExtension` function from the `@vue-storefront/multistore` package:

```javascript
// Example of creating a multistore extension
import { createMultistoreExtension } from '@vue-storefront/multistore';

const multistoreExtension = createMultistoreExtension({
  // Function to fetch store configurations based on domain
  fetchConfiguration: async ({ domain }) => {
    // Implementation to fetch store configs
    return storeConfigurations;
  },
  
  // Function to merge base config with store-specific config
  mergeConfigurations: ({ baseConfig, storeConfig }) => {
    // Implementation to merge configurations
    return mergedConfig;
  },
  
  // Factory to create cache manager for storing configurations
  cacheManagerFactory: () => ({
    get: async (key) => {
      // Implementation to get from cache
      return cachedValue;
    },
    set: async (key, value) => {
      // Implementation to set in cache
      return true;
    }
  })
});

// Use in middleware.config.js
export default {
  integrations: {
    commerceTools: {
      // Other configuration
      extensions: (extensions) => [
        ...extensions,
        multistoreExtension
      ]
    }
  }
}
```

Sources: [docs/content/3.middleware/3.api/multistore.api.json](), [packages/multistore/CHANGELOG.md:17-38]()

## Error Handling in Integrations

Integrations include mechanisms for handling errors that occur during API calls. The middleware provides a default error handler that can be customized for each integration.

### Default Error Handler

The middleware package exports a `defaultErrorHandler` that handles common error scenarios, such as network errors, timeouts, and API response errors.

```mermaid
flowchart TD
    error["Error in API Call"]
    detect["Detect Error Type"]
    axios["Axios Error"]
    network["Network Error"]
    timeout["Timeout Error"]
    other["Other Error"]
    response["Send Error Response"]
    
    error --> detect
    detect --> |"Axios Error"| axios
    detect --> |"Network Error"| network
    detect --> |"Timeout Error"| timeout
    detect --> |"Other Error"| other
    
    axios --> |"Get status code"| response
    network --> |"Status 500"| response
    timeout --> |"Status 408"| response
    other --> |"Status 500"| response
```

Sources: [docs/content/3.middleware/4.reference/change-log.md:30-49]()

### Custom Error Handler

Integrations can provide a custom error handler to handle specific error scenarios:

```javascript
// Example of custom error handler in integration config
import { defaultErrorHandler } from '@vue-storefront/middleware';

export default {
  integrations: {
    commerceTools: {
      // Other configuration
      errorHandler: (error, req, res) => {
        // Custom error handling logic
        console.error('Integration error:', error);
        
        // Fall back to default error handler
        defaultErrorHandler(error, req, res);
      }
    }
  }
}
```

Sources: [docs/content/3.middleware/4.reference/change-log.md:30-49]()

## Available Backend Integrations

Alokai provides integrations with several popular eCommerce platforms and can be extended to work with any backend that has an API.

| Integration | Package Name | Description |
|-------------|--------------|-------------|
| commerceTools | `@vue-storefront/commercetools-api` | Integration with commerceTools headless commerce platform |
| Shopify | `@vue-storefront/shopify-api` | Integration with Shopify eCommerce platform |
| Magento 2 | `@vue-storefront/magento-api` | Integration with Adobe Commerce (Magento) |
| SAPCC | `@vsf-enterprise/sapcc-api` | Integration with SAP Commerce Cloud |
| Salesforce | `@vsf-enterprise/salesforce-api` | Integration with Salesforce Commerce Cloud |
| BigCommerce | `@vue-storefront/bigcommerce-api` | Integration with BigCommerce platform |
| Custom API | Create your own | Integration with any API using the integration framework |

Sources: [README.md:57-57]()

## Creating Custom Integrations

To create a custom integration for a backend not yet supported by Alokai, you need to create a package that exports an API client using the `apiClientFactory`.

### Custom Integration Structure

```mermaid
graph TD
    package["Custom Integration Package"]
    server["server.ts - Integration Entry Point"]
    client["client.ts - Backend Client"]
    api["api.ts - API Methods"]
    types["types.ts - TypeScript Types"]
    
    package --> server
    server --> factory["apiClientFactory"]
    factory --> client
    factory --> api
    api --> types
```

### Integration Development Steps

1. **Create a package** with the necessary files (server.ts, api.ts, etc.)
2. **Define API methods** that will be exposed to the middleware
3. **Create a client** for communicating with the backend
4. **Configure the integration** in middleware.config.js
5. **Test the integration** with the application

Sources: [packages/middleware/CHANGELOG.md:370-399]()

## Conclusion

Backend integrations are a critical component of the Alokai architecture, providing a bridge between the frontend application and various eCommerce backends. They enable Alokai to be backend-agnostic while providing a consistent API for the frontend to work with.

The middleware and SDK packages provide the foundation for integrations, while extensions like multistore enhance their capabilities. Error handling mechanisms ensure robust operation even when backend services encounter issues.

By understanding how integrations work, developers can effectively use existing integrations or create custom ones to connect Alokai with any backend system that has an API.

---

# Page: Monorepo Structure

# Monorepo Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/3.middleware/3.api/middleware.api.json](docs/content/3.middleware/3.api/middleware.api.json)
- [docs/content/3.middleware/3.api/multistore.api.json](docs/content/3.middleware/3.api/multistore.api.json)
- [docs/content/3.middleware/3.api/multistore.md](docs/content/3.middleware/3.api/multistore.md)
- [docs/content/3.middleware/4.reference/change-log.md](docs/content/3.middleware/4.reference/change-log.md)
- [docs/content/3.middleware/4.reference/multistore/change-log.md](docs/content/3.middleware/4.reference/multistore/change-log.md)
- [docs/content/4.sdk/4.api/sdk.api.json](docs/content/4.sdk/4.api/sdk.api.json)
- [docs/content/4.sdk/5.reference/sdk-change-log.md](docs/content/4.sdk/5.reference/sdk-change-log.md)
- [docs/package.json](docs/package.json)
- [package.json](package.json)
- [packages/middleware/CHANGELOG.md](packages/middleware/CHANGELOG.md)
- [packages/middleware/package.json](packages/middleware/package.json)
- [packages/multistore/.eslintignore](packages/multistore/.eslintignore)
- [packages/multistore/CHANGELOG.md](packages/multistore/CHANGELOG.md)
- [packages/multistore/LICENSE.md](packages/multistore/LICENSE.md)
- [packages/multistore/package.json](packages/multistore/package.json)
- [packages/sdk/CHANGELOG.md](packages/sdk/CHANGELOG.md)
- [packages/sdk/package.json](packages/sdk/package.json)
- [yarn.lock](yarn.lock)

</details>



This document explains the architecture and organization of the Vue Storefront (Alokai) monorepo, including its build system, package management, and inter-package relationships. It provides a technical overview of how the codebase is structured and how the different components work together.

For information about individual architectural components, see [Architecture](#2).

## Overview

Vue Storefront (Alokai) uses a monorepo approach to manage its codebase, which brings several advantages:

- Centralized dependency management
- Consistent tooling across packages
- Simplified versioning and release process
- Easier cross-package changes and refactoring
- Shared configuration and build scripts

The monorepo is built using Yarn Workspaces for package management, Turbo for build orchestration, and Changesets for versioning and publishing.

```mermaid
graph TD
    subgraph "Monorepo Structure"
        Root["Root Package"]
        Workspaces["Yarn Workspaces"]
        Turbo["Turbo Build System"]
        Changesets["Changesets Versioning"]
        
        Root --> Workspaces
        Root --> Turbo
        Root --> Changesets
    end
    
    subgraph "Packages"
        Middleware["@vue-storefront/middleware"]
        SDK["@vue-storefront/sdk"]
        Multistore["@vue-storefront/multistore"]
        OtherPackages["Other Packages..."]
    end
    
    Workspaces --> Middleware
    Workspaces --> SDK
    Workspaces --> Multistore
    Workspaces --> OtherPackages
    
    subgraph "Documentation"
        APIExtractor["API Extractor"]
        Changelogs["Changelogs"]
        Docs["Documentation Site"]
        
        APIExtractor --> Docs
        Changelogs --> Docs
    end
```

Sources: [package.json:1-54](https://github.com/vuestorefront/vue-storefront/blob/main/package.json)

## Package Management with Yarn Workspaces

The monorepo uses Yarn Workspaces to manage multiple packages within a single repository. All packages are located in the `packages/` directory.

```mermaid
graph TD
    subgraph "Root"
        RootPackage["package.json"]
        Workspaces["workspaces: packages/*"]
    end
    
    subgraph "Packages Directory"
        Middleware["middleware/"]
        SDK["sdk/"]
        Multistore["multistore/"]
        OtherPackages["..."]
    end
    
    Workspaces --> Middleware
    Workspaces --> SDK
    Workspaces --> Multistore
    Workspaces --> OtherPackages
    
    subgraph "Package Structure"
        PackageJson["package.json"]
        SourceCode["src/"]
        Tests["__tests__/"]
        BuildOutput["lib/"]
        Config["Configuration files"]
    end
    
    Middleware --> PackageJson
    Middleware --> SourceCode
    Middleware --> Tests
    Middleware --> BuildOutput
    Middleware --> Config
```

### Key Packages

1. **Middleware (`@vue-storefront/middleware`)**
   - The server-side component that acts as a bridge between frontend applications and backend services
   - Version: 5.3.2
   - Provides API routing, error handling, and integration management

2. **SDK (`@vue-storefront/sdk`)**
   - The client-side SDK for communicating with the middleware
   - Version: 3.4.1
   - Provides a standardized way for frontend applications to interact with backend services

3. **Multistore (`@vue-storefront/multistore`)**
   - An extension for the middleware enabling multi-store configurations
   - Version: 4.1.2
   - Allows for store-specific configurations and routing

### Package Interdependencies

```mermaid
graph TD
    subgraph "Dependencies"
        SDK["@vue-storefront/sdk"] --> Logger["@vue-storefront/logger"]
        SDK -.-> |"dev dependency"| Middleware["@vue-storefront/middleware"]
        
        Middleware --> Logger
        Middleware --> Express["express"]
        Middleware --> Other1["Other dependencies..."]
        
        Multistore["@vue-storefront/multistore"] --> Middleware
        Multistore --> Express
    end
```

Sources: [packages/middleware/package.json:1-46](https://github.com/vuestorefront/vue-storefront/blob/main/packages/middleware/package.json), [packages/sdk/package.json:1-40](https://github.com/vuestorefront/vue-storefront/blob/main/packages/sdk/package.json), [packages/multistore/package.json:1-29](https://github.com/vuestorefront/vue-storefront/blob/main/packages/multistore/package.json)

## Build System with Turbo

The monorepo uses Turbo to manage the build process across all packages. Turbo enables fast, incremental builds by caching build outputs and running tasks in parallel.

```mermaid
graph TD
    subgraph "Turbo Build System"
        Root["yarn build (root)"] --> Turbo["turbo run build"]
        Turbo --> ParallelBuilds["Parallel package builds"]
        
        ParallelBuilds --> MiddlewareBuild["middleware build"]
        ParallelBuilds --> SDKBuild["sdk build"]
        ParallelBuilds --> MultistoreBuild["multistore build"]
        ParallelBuilds --> OtherBuilds["other packages build"]
        
        subgraph "Build Process (per package)"
            CleanLib["rimraf lib"] --> RollupBuild["rollup -c"]
            RollupBuild --> OutputLib["Generate lib/"]
            OutputLib --> ESModule["index.es.js"]
            OutputLib --> CommonJS["index.cjs.js"]
            OutputLib --> TypeDefs["index.d.ts"]
        end
    end
    
    subgraph "Other Pipelines"
        TestPipeline["yarn test"]
        LintPipeline["yarn lint"]
        CIPipeline["yarn ci"]
    end
```

### Key Build Commands

- `yarn build` - Builds all packages in parallel
- `yarn test` - Runs tests for all packages
- `yarn lint` - Runs linting for all packages
- `yarn ci` - Runs build, tests, and linting for continuous integration

Each package defines its own build configuration using Rollup, typically outputting:
- CommonJS format (`lib/index.cjs.js`)
- ES Module format (`lib/index.es.js`)
- TypeScript definitions (`lib/index.d.ts`)

Sources: [package.json:4-15](https://github.com/vuestorefront/vue-storefront/blob/main/package.json), [packages/middleware/package.json:12-14](https://github.com/vuestorefront/vue-storefront/blob/main/packages/middleware/package.json), [packages/sdk/package.json:11-13](https://github.com/vuestorefront/vue-storefront/blob/main/packages/sdk/package.json)

## Versioning and Publishing with Changesets

Changesets is used to manage versioning and publishing of packages. It provides a way to:
- Document changes for each package
- Calculate version bumps based on changes
- Update changelogs automatically
- Publish packages to npm

```mermaid
graph TD
    subgraph "Changesets Workflow"
        CreateChangeset["Developer creates changeset file"] --> CommitChangeset["Commit changeset"]
        CommitChangeset --> MergePR["Merge PR with changeset"]
        MergePR --> VersionCommand["yarn changesets:version"]
        VersionCommand --> UpdateVersions["Update package versions"]
        UpdateVersions --> GenerateChangelogs["Generate CHANGELOG.md updates"]
        GenerateChangelogs --> PublishCommand["yarn changesets:publish"]
        PublishCommand --> BuildPackages["Build all packages"]
        BuildPackages --> PublishNPM["Publish to npm registry"]
    end
```

### Changesets Commands

- `yarn changesets:version` - Updates package versions and changelogs based on changeset files
- `yarn changesets:publish` - Builds and publishes packages to npm

The changelogs generated by changesets are also automatically copied to the documentation site.

Sources: [package.json:12-13](https://github.com/vuestorefront/vue-storefront/blob/main/package.json)

## Documentation System

The documentation system uses API Extractor to generate API documentation from TypeScript source code and automatically integrates changelogs from each package.

```mermaid
graph TD
    subgraph "Documentation Generation"
        PrepareDocsCommand["yarn prepare:docs"] --> APIExtractCommand["yarn api-extract"]
        APIExtractCommand --> ExtractMiddleware["middleware-ref"]
        APIExtractCommand --> ExtractMultistore["multistore-ref"]
        APIExtractCommand --> ExtractSDK["sdk-ref"]
        
        PrepareDocsCommand --> AddChangelogsCommand["yarn add-changelogs"]
        AddChangelogsCommand --> CopyMiddlewareChangelog["Copy middleware CHANGELOG.md"]
        AddChangelogsCommand --> CopyMultistoreChangelog["Copy multistore CHANGELOG.md"]
        AddChangelogsCommand --> CopySDKChangelog["Copy sdk CHANGELOG.md"]
        
        ExtractMiddleware --> APIJsonFiles["API JSON files"]
        ExtractMultistore --> APIJsonFiles
        ExtractSDK --> APIJsonFiles
        
        CopyMiddlewareChangelog --> ContentFiles["Documentation content files"]
        CopyMultistoreChangelog --> ContentFiles
        CopySDKChangelog --> ContentFiles
        
        APIJsonFiles --> NuxtSite["Nuxt.js documentation site"]
        ContentFiles --> NuxtSite
    end
```

### Documentation Process

1. API Extractor extracts API information from TypeScript source files
2. Changelogs are copied from package CHANGELOG.md files
3. Documentation is built using Nuxt.js

Sources: [package.json:14](https://github.com/vuestorefront/vue-storefront/blob/main/package.json), [docs/package.json:10-17](https://github.com/vuestorefront/vue-storefront/blob/main/docs/package.json)

## File Structure

The monorepo follows a consistent file structure pattern:

```
vue-storefront/
├── docs/                 # Documentation site
├── packages/             # All packages in the monorepo
│   ├── middleware/       # Server middleware package
│   │   ├── src/          # Source code
│   │   ├── lib/          # Build output (generated)
│   │   ├── package.json  # Package metadata
│   │   └── CHANGELOG.md  # Package changelog
│   ├── sdk/              # Client SDK package
│   │   ├── src/
│   │   ├── lib/
│   │   ├── package.json
│   │   └── CHANGELOG.md
│   ├── multistore/       # Multistore extension package
│   │   ├── src/
│   │   ├── lib/
│   │   ├── package.json
│   │   └── CHANGELOG.md
│   └── ...               # Other packages
├── package.json          # Root package.json
└── yarn.lock             # Yarn lock file
```

Each package typically includes:
- Source code in the `src/` directory
- Build output in the `lib/` directory
- Package metadata in `package.json`
- Changelog in `CHANGELOG.md`
- Configuration files for building, testing, and linting

## Package Versions and Compatibility

The Vue Storefront (Alokai) monorepo maintains different version numbers for each package, following semantic versioning. Current versions:

| Package | Version | Dependencies |
|---------|---------|-------------|
| @vue-storefront/middleware | 5.3.2 | @vue-storefront/logger, express, etc. |
| @vue-storefront/sdk | 3.4.1 | @vue-storefront/logger |
| @vue-storefront/multistore | 4.1.2 | @vue-storefront/middleware |

Packages maintain compatibility with specific versions of other packages. For example, the multistore package depends on middleware version ^5.1.0.

Sources: [packages/middleware/package.json:3](https://github.com/vuestorefront/vue-storefront/blob/main/packages/middleware/package.json), [packages/sdk/package.json:4](https://github.com/vuestorefront/vue-storefront/blob/main/packages/sdk/package.json), [packages/multistore/package.json:3](https://github.com/vuestorefront/vue-storefront/blob/main/packages/multistore/package.json)

## Development Workflow

```mermaid
graph LR
    subgraph "Developer Workflow"
        Clone["Clone repository"] --> InstallDeps["yarn install"]
        InstallDeps --> DevMode["yarn dev (in package)"]
        DevMode --> MakeChanges["Make changes"]
        MakeChanges --> Test["yarn test (in package)"]
        Test --> CreateChangeset["Create changeset"]
        CreateChangeset --> CommitChanges["Commit changes"]
        CommitChanges --> PullRequest["Create pull request"]
    end
    
    subgraph "Maintainer Workflow"
        ReviewPR["Review pull request"] --> MergePR["Merge pull request"]
        MergePR --> VersionBump["yarn changesets:version"]
        VersionBump --> Publish["yarn changesets:publish"]
    end
```

When developing in the monorepo:
1. Each package can be developed independently using its own dev mode
2. Changes that affect multiple packages can be coordinated through the monorepo structure
3. Changesets track changes across packages for versioning
4. Turbo ensures efficient builds even for large changes

Sources: [package.json:4-15](https://github.com/vuestorefront/vue-storefront/blob/main/package.json), [packages/middleware/package.json:11-20](https://github.com/vuestorefront/vue-storefront/blob/main/packages/middleware/package.json), [packages/sdk/package.json:11-20](https://github.com/vuestorefront/vue-storefront/blob/main/packages/sdk/package.json)

## Conclusion

The Vue Storefront (Alokai) monorepo provides a structured, efficient way to manage multiple related packages. By using modern tools like Yarn Workspaces, Turbo, and Changesets, it streamlines development, testing, and release processes while maintaining consistency across the codebase.

The monorepo structure makes it easier to implement cross-cutting changes, ensures compatibility between packages, and provides a unified development experience. It also simplifies documentation generation and changelog management, ensuring that users have access to up-to-date information about each package.

Sources: [package.json:1-54](https://github.com/vuestorefront/vue-storefront/blob/main/package.json)

---

# Page: Package Management

# Package Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/package.json](docs/package.json)
- [package.json](package.json)
- [yarn.lock](yarn.lock)

</details>



## Purpose and Scope

This document describes how dependencies are managed in the Vue Storefront (Alokai) codebase using Yarn workspaces, explaining the monorepo structure, dependency management patterns, versioning with Changesets, and build orchestration with Turbo.

## Monorepo Structure with Yarn Workspaces

Vue Storefront is structured as a monorepo using Yarn workspaces, which allows multiple packages to coexist in a single repository while maintaining their independence.

```mermaid
graph TD
    Root["Root Package.json"]
    Workspaces["Yarn Workspaces Configuration"]
    Packages["packages/*"]
    
    Root --> Workspaces
    Workspaces --> Packages
    
    subgraph "Core Packages"
        SDK["packages/sdk"]
        Middleware["packages/middleware"]
        Multistore["packages/multistore"]
    end
    
    subgraph "Integration Packages"
        Integrations["packages/integrations/*"]
    end
    
    Packages --> SDK
    Packages --> Middleware
    Packages --> Multistore
    Packages --> Integrations
    
    SDK --> Middleware
    Multistore --> Middleware
```

The workspace configuration in the root package.json specifies that all folders under the `packages/` directory are individual packages:

```json
"workspaces": {
  "packages": [
    "packages/*"
  ]
}
```

Each package has its own package.json file with specific dependencies and scripts, while sharing common tooling from the root.

Sources: [package.json:39-43]()

## Package Manager and Node Requirements

Vue Storefront explicitly defines its package manager and Node.js version requirements in the root package.json:

```json
"engines": {
  "node": ">=18"
},
"packageManager": "yarn@1.22.22"
```

This ensures consistent development environments across the team and proper dependency resolution.

Sources: [package.json:50-53]()

## Dependency Types and Management

The repository manages three types of dependencies:

1. **Root-level dependencies**: Common development tools and build infrastructure shared across all packages
2. **Workspace-level dependencies**: Package-specific dependencies
3. **Internal dependencies**: References between packages within the monorepo

### Root-level Dependencies

The root package.json contains development dependencies used throughout the monorepo:

```mermaid
graph TD
    RootDeps["Root devDependencies"]
    
    subgraph "Build Tools"
        Turbo["turbo"]
        Rollup["rollup"]
        TS["typescript"]
    end
    
    subgraph "Version Control"
        Changesets["@changesets/cli"]
    end
    
    subgraph "Testing"
        Jest["jest"]
        TSJest["ts-jest"]
    end
    
    subgraph "Linting"
        ESLint["eslint (resolution)"]
        Prettier["prettier (resolution)"]
    end
    
    RootDeps --> Turbo
    RootDeps --> Rollup
    RootDeps --> TS
    RootDeps --> Changesets
    RootDeps --> Jest
    RootDeps --> TSJest
    RootDeps --> ESLint
    RootDeps --> Prettier
```

The monorepo defines tool configurations at the root level and extends/inherits them in individual packages. This approach ensures consistency across all packages.

Sources: [package.json:17-38](), [package.json:44-49]()

### Resolution Management

The root package.json includes a `resolutions` field to enforce consistent versions of certain packages across the entire monorepo:

```json
"resolutions": {
  "eslint": "^8.55.0",
  "eslint-config-prettier": "^8.8.0",
  "eslint-plugin-prettier": "^4.2.1",
  "prettier": "^2.8.8"
}
```

This prevents version conflicts or inconsistent behavior by ensuring all packages use the same version of these dependencies regardless of what their direct dependencies might specify.

Sources: [package.json:44-49]()

## Build System with Turbo

Vue Storefront uses Turbo for managing the build pipeline across all packages in the monorepo. Turbo analyzes dependencies between packages and parallelizes tasks efficiently.

```mermaid
graph TD
    subgraph "Root Scripts"
        Build["yarn build"]
        Test["yarn test"]
        TestUnit["yarn test:unit"]
        TestIntegration["yarn test:integration"]
        Lint["yarn lint"]
        CI["yarn ci"]
    end
    
    subgraph "Turbo Pipeline"
        TurboBuild["turbo run build"]
        TurboTest["turbo run test"]
        TurboTestUnit["turbo run test:unit"]
        TurboTestIntegration["turbo run test:integration"]
        TurboLint["turbo run lint"]
    end
    
    Build --> TurboBuild
    Test --> TurboTest
    TestUnit --> TurboTestUnit
    TestIntegration --> TurboTestIntegration
    Lint --> TurboLint
    CI --> TurboBuild
    CI --> TurboTestUnit
    CI --> TurboTestIntegration
    CI --> TurboLint
```

The root package.json defines these scripts, which trigger Turbo to execute the corresponding scripts in each package according to the dependency graph:

```json
"scripts": {
  "build": "turbo run build",
  "test": "turbo run test",
  "test:unit": "turbo run test:unit",
  "test:integration": "turbo run test:integration",
  "lint": "turbo run lint",
  "ci": "turbo run build test:unit test:integration lint"
}
```

Turbo is configured in the monorepo to understand the dependencies between packages, so when building, it builds packages in the correct order.

Sources: [package.json:4-15]()

## Versioning and Publishing with Changesets

Vue Storefront uses Changesets for versioning and publishing packages. This tool provides a structured approach to track changes and automate version bumps.

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Repo as "Repository"
    participant CS as "Changesets"
    participant Docs as "Documentation"
    participant Registry as "NPM Registry"
    
    Dev->>Repo: Make code changes
    Dev->>CS: Create changeset describing changes
    Repo->>CS: Store changeset files
    Note over CS: Changesets stored in .changeset directory
    
    Dev->>CS: Run "yarn changesets:version"
    CS->>Repo: Update package versions
    CS->>Repo: Update CHANGELOG.md files
    CS->>Docs: Update documentation
    Note over Docs: Runs prepare:docs script
    
    Dev->>CS: Run "yarn changesets:publish"
    CS->>Repo: Build packages
    CS->>Registry: Publish to registry
```

The changesets workflow is managed through two main scripts:

```json
"changesets:version": "yarn changeset version && YARN_ENABLE_IMMUTABLE_INSTALLS=false yarn install && yarn prepare:docs",
"changesets:publish": "yarn build && yarn changeset publish"
```

When `changesets:version` is run, it:
1. Updates package versions based on changesets
2. Updates changelogs
3. Reinstalls dependencies with the new versions
4. Updates documentation

When `changesets:publish` is run, it:
1. Builds all packages
2. Publishes the updated packages to the registry

Sources: [package.json:12-15]()

## Documentation Integration

The package management system integrates with the documentation pipeline. When versions are updated, the documentation is automatically prepared with the latest API references and changelogs.

```mermaid
graph TD
    ChangesetsVersion["yarn changesets:version"]
    PrepareDocs["yarn prepare:docs"]
    DocsInstall["cd docs && yarn install"]
    ApiExtract["yarn api-extract"]
    AddChangelogs["yarn add-changelogs"]
    
    ChangesetsVersion --> PrepareDocs
    PrepareDocs --> DocsInstall
    DocsInstall --> ApiExtract
    ApiExtract --> AddChangelogs
    
    subgraph "API Documentation Generation"
        MiddlewareRef["yarn middleware-ref"]
        MultistoreRef["yarn multistore-ref"]
        SdkRef["yarn sdk-ref"]
        
        ApiExtract --> MiddlewareRef
        ApiExtract --> MultistoreRef
        ApiExtract --> SdkRef
    end
    
    subgraph "Changelog Generation"
        MiddlewareChangelog["yarn add-changelogs:middleware"]
        MultistoreChangelog["yarn add-changelogs:multistore"]
        SdkChangelog["yarn add-changelogs:sdk"]
        
        AddChangelogs --> MiddlewareChangelog
        AddChangelogs --> MultistoreChangelog
        AddChangelogs --> SdkChangelog
    end
```

The documentation package has its own scripts for API extraction and changelog management:

```json
"api-extract": "cd ../ && yarn build && cd docs/ && yarn middleware-ref && yarn multistore-ref && yarn sdk-ref",
"middleware-ref": "cd ../packages/middleware && api-extractor run --local",
"multistore-ref": "cd ../packages/multistore && api-extractor run --local",
"sdk-ref": "cd ../packages/sdk && api-extractor run --local",
"add-changelogs": "yarn add-changelogs:middleware && yarn add-changelogs:multistore && yarn add-changelogs:sdk"
```

These scripts extract API information and copy changelogs to the appropriate documentation files.

Sources: [package.json:14](), [docs/package.json:6-17]()

## Installation and Setup

To set up the development environment for Vue Storefront:

1. Ensure Node.js 18 or later is installed
2. Install Yarn 1.22.22 (the exact version specified in packageManager)
3. Clone the repository
4. Run `yarn install` to install all dependencies
5. Run `yarn build` to build all packages

The repository also includes a post-install hook that ensures the Changesets package is built:

```json
"postinstall": "cd packages/changesets && yarn build"
```

This ensures that custom Changesets functionality is properly set up when the dependencies are installed.

Sources: [package.json:15](), [package.json:50-53]()

## Package Dependency Table

Below is a table showing the relationship between key packages in the monorepo:

| Package | Description | Dependencies | Dependents |
|---------|-------------|--------------|------------|
| sdk | Client-side API for communicating with middleware | - | Frontend applications |
| middleware | Server middleware connecting frontends to backends | - | multistore |
| multistore | Extension for middleware supporting multiple stores | middleware | - |
| integrations | Backend integrations for e-commerce platforms | middleware | - |

Each package maintains its independence while being able to reference other packages within the monorepo.

## Summary

Vue Storefront's package management system leverages Yarn workspaces to maintain a monorepo structure, using Turbo for efficient build orchestration and Changesets for versioning. This approach enables efficient development workflows where changes to one package can immediately affect dependent packages, streamlining the development and testing process.

---

# Page: Core Packages

# Core Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/3.middleware/3.api/middleware.api.json](docs/content/3.middleware/3.api/middleware.api.json)
- [docs/content/3.middleware/3.api/multistore.api.json](docs/content/3.middleware/3.api/multistore.api.json)
- [docs/content/3.middleware/3.api/multistore.md](docs/content/3.middleware/3.api/multistore.md)
- [docs/content/3.middleware/4.reference/change-log.md](docs/content/3.middleware/4.reference/change-log.md)
- [docs/content/3.middleware/4.reference/multistore/change-log.md](docs/content/3.middleware/4.reference/multistore/change-log.md)
- [docs/content/4.sdk/4.api/sdk.api.json](docs/content/4.sdk/4.api/sdk.api.json)
- [docs/content/4.sdk/5.reference/sdk-change-log.md](docs/content/4.sdk/5.reference/sdk-change-log.md)
- [docs/package.json](docs/package.json)
- [package.json](package.json)
- [packages/middleware/CHANGELOG.md](packages/middleware/CHANGELOG.md)
- [packages/middleware/package.json](packages/middleware/package.json)
- [packages/multistore/.eslintignore](packages/multistore/.eslintignore)
- [packages/multistore/CHANGELOG.md](packages/multistore/CHANGELOG.md)
- [packages/multistore/LICENSE.md](packages/multistore/LICENSE.md)
- [packages/multistore/package.json](packages/multistore/package.json)
- [packages/sdk/CHANGELOG.md](packages/sdk/CHANGELOG.md)
- [packages/sdk/package.json](packages/sdk/package.json)
- [yarn.lock](yarn.lock)

</details>



This page documents the main core packages in the Vue Storefront (Alokai) system, which form the foundation of the architecture. These packages provide essential infrastructure for communication between frontend applications and backend services, enabling the composable commerce approach that Alokai is built on.

For information about the frontend framework components, see [Frontend Layer](#2.1). For details on integrations with backend systems, see [Backend Integrations](#2.4).

## Core Packages Overview

Alokai includes three primary core packages that work together to create a unified commerce experience:

| Package | Current Version | Description | Key Dependencies |
|---------|----------------|-------------|------------------|
| SDK | 3.4.1 | Client-side library for frontend-middleware communication | `@vue-storefront/logger` |
| Middleware | 5.3.2 | Server-side component bridging frontend and backend | `express`, `cookie-parser`, `cors`, `helmet` |
| Multistore | 4.1.2 | Middleware extension for multi-store functionality | `@vue-storefront/middleware` |

Sources: [packages/sdk/package.json:1-40](), [packages/middleware/package.json:1-46](), [packages/multistore/package.json:1-29]()

## Package Architecture

The following diagram illustrates the architecture of the core packages and their relationships:

```mermaid
graph TD
    subgraph "Client Side"
        Client["Client Application"]
        SDK["@vue-storefront/sdk"]
    end
    
    subgraph "Server Side"
        Middleware["@vue-storefront/middleware"]
        Multistore["@vue-storefront/multistore"]
    end
    
    subgraph "Backend Layer"
        Integrations["Integration Packages"]
        ApiClient["Backend API Clients"]
    end
    
    Client --> |"Imports"| SDK
    SDK --> |"HTTP Requests"| Middleware
    Multistore --> |"Extends"| Middleware
    Middleware --> |"Routes to"| Integrations
    Integrations --> |"Communicates with"| ApiClient
```

Sources: [packages/sdk/package.json:1-40](), [packages/middleware/package.json:1-46](), [packages/multistore/package.json:1-29]()

## SDK Package

The SDK package (`@vue-storefront/sdk`) provides a standardized client-side interface for frontend applications to communicate with the Middleware server. It abstracts the complexity of API communication and offers utility functions to enhance frontend development.

### Key Components

```mermaid
graph TD
    subgraph "@vue-storefront/sdk"
        initSDK["initSDK()"]
        buildModule["buildModule()"]
        middlewareModule["middlewareModule<T>()"]
        extend["extend()"]
        
        subgraph "Internal Components"
            prepareConfig["prepareConfig()"]
            EventManager["EventManager"]
            HttpClient["HttpClient"]
            Interceptors["Interceptor System"]
        end
    end
    
    initSDK --> |"Creates instance with"| buildModule
    buildModule --> |"Configures"| middlewareModule
    middlewareModule --> |"Uses"| HttpClient
    middlewareModule --> |"Uses"| EventManager
    EventManager --> |"Manages"| Interceptors
    extend --> |"Extends"| middlewareModule
    prepareConfig --> |"Configures"| HttpClient
```

Sources: [packages/sdk/package.json:1-40](), [packages/sdk/CHANGELOG.md:1-249]()

### Main Features

1. **Module System**: The `buildModule` function creates configurable modules for specific backend services.
2. **Middleware Communication**: The `middlewareModule` function provides a type-safe interface for making HTTP requests to the Middleware.
3. **Interceptors**: Allows modifying requests and responses at various points in the request lifecycle.
4. **Extensions**: The `extend` function enables extending module functionality.
5. **File Upload Support**: Handles multipart/form-data requests for file uploads.

### Usage Example

```typescript
import { initSDK, buildModule, middlewareModule } from "@vue-storefront/sdk";

// Initialize SDK with commerce module
const sdk = initSDK({
  commerce: buildModule(middlewareModule<CommerceEndpoints>, {
    apiUrl: "http://localhost:4000/commerce",
    defaultRequestConfig: {
      headers: {
        'Content-Type': 'application/json'
      }
    }
  })
});

// Use SDK to call middleware endpoints
const product = await sdk.commerce.getProduct({ id: "1" });
```

Sources: [packages/sdk/CHANGELOG.md:1-249]()

## Middleware Package

The Middleware package (`@vue-storefront/middleware`) is a server-side component that processes requests from the SDK, routes them to the appropriate backend integration, and handles responses. It provides a unified API layer for all backend services.

### Key Components

```mermaid
graph TD
    subgraph "@vue-storefront/middleware"
        createServer["createServer()"]
        apiClientFactory["apiClientFactory()"]
        defaultErrorHandler["defaultErrorHandler()"]
        
        subgraph "Core Components"
            ApiClient["ApiClient Interface"]
            IntegrationContext["IntegrationContext"]
            WithoutContext["WithoutContext<T>"]
            ReadinessProbe["/readyz Endpoint"]
        end
        
        subgraph "Extension System"
            ApiClientExtension["ApiClientExtension"]
            ExtensionHooks["Extension Hooks"]
            extendApp["extendApp()"]
        end
    end
    
    createServer --> |"Configures"| ReadinessProbe
    createServer --> |"Processes"| ApiClientExtension
    apiClientFactory --> |"Creates"| ApiClient
    ApiClient --> |"Uses"| IntegrationContext
    ApiClientExtension --> |"Implements"| ExtensionHooks
    ApiClientExtension --> |"Can call"| extendApp
    defaultErrorHandler --> |"Handles errors for"| ApiClient
```

Sources: [packages/middleware/package.json:1-46](), [packages/middleware/CHANGELOG.md:1-406]()

### Main Features

1. **Express Server**: The `createServer` function creates and configures an Express server for handling requests.
2. **API Client Factory**: The `apiClientFactory` function creates API clients for backend integrations.
3. **Extension System**: Enables extending middleware functionality with custom business logic.
4. **Error Handling**: The `defaultErrorHandler` function provides standardized error handling.
5. **File Upload Support**: Handles multipart/form-data requests with file uploads.
6. **Logging**: Integrated logging system accessible throughout the application.

### Usage Example

```typescript
import { createServer } from "@vue-storefront/middleware";
import config from "./middleware.config";

async function startServer() {
  const app = await createServer(config, {
    cors: {
      origin: "http://localhost:3000",
      credentials: true
    },
    readinessProbes: []
  });
  
  app.listen(4000, () => {
    console.log('Middleware running on port 4000');
  });
}

startServer();
```

Sources: [packages/middleware/CHANGELOG.md:1-406]()

## Multistore Package

The Multistore package (`@vue-storefront/multistore`) is an extension for the Middleware that enables handling multiple store configurations based on request context. It's particularly useful for multi-region or multi-brand commerce scenarios.

### Key Components

```mermaid
graph TD
    subgraph "@vue-storefront/multistore"
        createMultistoreExtension["createMultistoreExtension()"]
        
        subgraph "Core Components"
            CacheManager["CacheManager Interface"]
            fetchConfiguration["fetchConfiguration()"]
            mergeConfigurations["mergeConfigurations()"]
            StoreConfig["StoreConfig Type"]
        end
        
        subgraph "Extension Integration"
            beforeCreate["beforeCreate Hook"]
            MultistoreHook["Multistore Extension Hook"]
        end
    end
    
    createMultistoreExtension --> |"Creates"| MultistoreHook
    MultistoreHook --> |"Implements"| beforeCreate
    beforeCreate --> |"Calls"| fetchConfiguration
    fetchConfiguration --> |"Uses"| CacheManager
    fetchConfiguration --> |"Returns"| StoreConfig
    mergeConfigurations --> |"Merges"| StoreConfig
```

Sources: [packages/multistore/package.json:1-29](), [packages/multistore/CHANGELOG.md:1-112]()

### Main Features

1. **Store Configuration**: Fetches store-specific configurations based on request context (domain, headers, etc.).
2. **Configuration Merging**: Merges store-specific configurations with base configurations.
3. **Caching**: Provides caching mechanisms for store configurations to improve performance.
4. **Asynchronous Support**: Supports asynchronous configuration fetching and caching operations.

### Usage Example

```typescript
import { createMultistoreExtension } from "@vue-storefront/multistore";

// Create multistore extension with custom configuration
const multistoreExtension = createMultistoreExtension({
  fetchConfiguration: async (req) => {
    // Determine store based on domain
    const domain = req.headers.host;
    if (domain.includes('us.')) {
      return { region: 'us', currency: 'USD' };
    } else if (domain.includes('eu.')) {
      return { region: 'eu', currency: 'EUR' };
    }
    return { region: 'default', currency: 'USD' };
  },
  mergeConfigurations: (baseConfig, storeConfig) => {
    return {
      ...baseConfig,
      ...storeConfig
    };
  },
  cacheManagerFactory: () => ({
    async get(key) { /* Cache implementation */ },
    async set(key, value) { /* Cache implementation */ }
  })
});

// Add to middleware.config.ts
export default {
  integrations: {
    commerce: {
      location: '@vue-storefront/commerce-api/server',
      extensions: (extensions) => [
        ...extensions,
        multistoreExtension
      ]
    }
  }
};
```

Sources: [packages/multistore/CHANGELOG.md:1-112]()

## Request Flow Through Core Packages

The following sequence diagram illustrates the complete flow of a request through the core packages:

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant SDK as "@vue-storefront/sdk"
    participant Middleware as "@vue-storefront/middleware"
    participant Multistore as "@vue-storefront/multistore"
    participant Integration as "Backend Integration"
    participant Backend as "Backend Service"
    
    Client->>SDK: sdk.commerce.getProduct(id)
    
    Note over SDK: Request Preparation
    SDK->>SDK: Apply request interceptors
    SDK->>SDK: Format request payload
    
    SDK->>Middleware: POST /api/commerce/getProduct
    
    Note over Middleware,Multistore: Middleware Processing
    Middleware->>Multistore: beforeCreate hook
    Multistore->>Multistore: fetchConfiguration()
    Multistore->>Multistore: Cache lookup/store
    Multistore->>Middleware: Return modified configuration
    
    Middleware->>Integration: Call integration method
    
    Note over Integration,Backend: Backend Communication
    Integration->>Backend: API request to backend
    Backend->>Integration: Return data
    
    Integration->>Middleware: Process response
    Middleware->>SDK: HTTP response
    
    Note over SDK,Client: Response Processing
    SDK->>SDK: Apply response interceptors
    SDK->>Client: Return processed data
```

Sources: [packages/sdk/CHANGELOG.md:1-249](), [packages/middleware/CHANGELOG.md:1-406](), [packages/multistore/CHANGELOG.md:1-112]()

## Core Packages in the Overall Architecture

This diagram shows how the core packages integrate with other components in the Alokai architecture:

```mermaid
graph TD
    subgraph "Frontend Layer"
        NuxtApp["Nuxt.js Application"]
        NextApp["Next.js Application"] 
        Theme["Alokai Theme"]
        SFUI["Storefront UI"]
    end
    
    subgraph "Core Packages"
        SDK["@vue-storefront/sdk"]
        Middleware["@vue-storefront/middleware"]
        Multistore["@vue-storefront/multistore"]
    end
    
    subgraph "Integration Layer"
        CommerceTools["commercetools Integration"]
        SAPCC["SAP CC Integration"]
        CustomInt["Custom Integration"]
    end
    
    subgraph "Backend Systems"
        CTBackend["commercetools API"]
        SAPBackend["SAP Commerce Cloud"]
        CustomAPI["Custom APIs"]
    end
    
    Theme --> |"Uses"| SFUI
    NuxtApp --> |"Uses"| Theme
    NextApp --> |"Uses"| Theme
    
    NuxtApp --> |"Imports"| SDK
    NextApp --> |"Imports"| SDK
    
    SDK --> |"Requests"| Middleware
    Multistore --> |"Extends"| Middleware
    
    Middleware --> |"Routes to"| CommerceTools
    Middleware --> |"Routes to"| SAPCC
    Middleware --> |"Routes to"| CustomInt
    
    CommerceTools --> |"Calls"| CTBackend
    SAPCC --> |"Calls"| SAPBackend
    CustomInt --> |"Calls"| CustomAPI
```

Sources: [packages/sdk/package.json:1-40](), [packages/middleware/package.json:1-46](), [packages/multistore/package.json:1-29]()

## Recent Updates to Core Packages

### SDK Package
- **v3.4.1**: Fixed type inference for function-based configurations in `extend` method
- **v3.4.0**: Added support for multipart/form-data requests and file uploads
- **v3.3.0**: Replaced console logger with `@vue-storefront/logger` package
- **v3.2.0**: Added logger configuration options

### Middleware Package
- **v5.3.2**: Fixed /readyz endpoint returning 503 when readinessProbes not configured
- **v5.3.0**: Added `defaultErrorHandler` export for custom error handling
- **v5.2.0**: Added support for file uploads with multipart/form-data
- **v5.1.0**: Added robust logger instance accessible across various components

### Multistore Package
- **v4.1.2**: Updated middleware dependency to v5.1.0
- **v4.1.0**: Added support for asynchronous `fetchConfiguration()` and cache methods
- **v4.0.0**: Updated minimum Node.js version to 18

Sources: [packages/sdk/CHANGELOG.md:1-249](), [packages/middleware/CHANGELOG.md:1-406](), [packages/multistore/CHANGELOG.md:1-112]()

## Summary

The core packages form the backbone of the Alokai system, providing essential infrastructure for creating flexible, performant eCommerce solutions:

- **SDK**: Provides an abstracted client interface with type safety and interceptors
- **Middleware**: Serves as a unified API gateway for all backend services
- **Multistore**: Extends the middleware to support multi-store/multi-region scenarios

Together, these packages enable the composable architecture approach that makes Alokai flexible and adaptable to various eCommerce scenarios.

Sources: [packages/sdk/package.json:1-40](), [packages/middleware/package.json:1-46](), [packages/multistore/package.json:1-29]()

---

# Page: Integration Packages

# Integration Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/package.json](docs/package.json)
- [package.json](package.json)
- [yarn.lock](yarn.lock)

</details>



## Purpose and Scope

Integration packages connect the Alokai Middleware to specific eCommerce platforms and other backend services. They translate between Alokai's standardized API and platform-specific APIs, enabling the frontend application to communicate with various backends without knowing their implementation details. For information about the middleware itself, see [Server Layer (Middleware)](#2.3).

Sources: [README.md:56-58]()

## Architecture Overview

Integration packages form a critical layer in the Alokai architecture, bridging the middleware with backend eCommerce systems and other services.

```mermaid
flowchart TB
    subgraph "Client Side"
        Frontend["Frontend Application"]
        SDK["Alokai SDK"]
    end

    subgraph "Server Side"
        Middleware["Alokai Middleware"]
        
        subgraph "Integration Layer"
            IntegrationFactory["ApiClientFactory"]
            
            subgraph "Integration Packages"
                CommerceTools["commercetools"]
                Magento["magento"]
                BigCommerce["bigcommerce"]
                SFCC["sfcc"]
                OtherIntegrations["...other integrations"]
            end
        end
    end

    subgraph "Backend Systems"
        CTBackend["commercetools API"]
        MagentoBackend["Magento API"]
        BigCommerceBackend["BigCommerce API"]
        SFCCBackend["Salesforce Commerce Cloud API"]
        OtherBackends["Other APIs"]
    end

    Frontend --> SDK
    SDK --> Middleware
    Middleware --> IntegrationFactory
    IntegrationFactory --> CommerceTools & Magento & BigCommerce & SFCC & OtherIntegrations
    CommerceTools --> CTBackend
    Magento --> MagentoBackend
    BigCommerce --> BigCommerceBackend
    SFCC --> SFCCBackend
    OtherIntegrations --> OtherBackends
```

Sources: [README.md:56-58](), [README.md:75-74]()

## Integration Packages in the Monorepo

Integration packages are organized as separate packages within the Alokai monorepo structure, managed by Yarn Workspaces.

```mermaid
graph TD
    Root["Root Package"]
    
    subgraph "Packages"
        Core["Core Packages"]
        Middleware["middleware"]
        SDK["sdk"]
        Multistore["multistore"]
        
        subgraph "Integration Packages"
            CT["commercetools"]
            SAP["sap-commerce-cloud"]
            Magento["magento"]
            Shopify["shopify"]
            Others["...other integrations"]
        end
    end
    
    Root --> Packages
    Packages --> Core
    Packages --> Middleware
    Packages --> SDK
    Packages --> Multistore
    Packages --> CT
    Packages --> SAP
    Packages --> Magento
    Packages --> Shopify
    Packages --> Others
```

Sources: [package.json:39-43]()

## Communication Flow

Integration packages facilitate the communication between the frontend application and backend systems by providing a standardized API for the middleware.

```mermaid
sequenceDiagram
    participant Frontend as "Frontend Application"
    participant SDK as "Alokai SDK"
    participant Middleware as "Alokai Middleware"
    participant Integration as "Integration Package"
    participant Backend as "Backend Service API"

    Frontend->>SDK: Make API request
    SDK->>Middleware: Forward request
    Middleware->>Integration: Pass request to appropriate integration
    Integration->>Backend: Translate and send request to backend
    Backend->>Integration: Send response
    Integration->>Middleware: Normalize response
    Middleware->>SDK: Return normalized response
    SDK->>Frontend: Provide data to application
```

Sources: [README.md:56-58](), [README.md:75-74]()

## Integration Package Structure

Each integration package follows a standardized structure to ensure consistency across different backends.

```mermaid
graph TD
    subgraph "Integration Package"
        ApiClient["apiClient"]
        APIs["API Modules"]
        Types["TypeScript Types"]
        Config["Configuration"]
        Utils["Utility Functions"]
    end
    
    ApiClient --> APIs
    ApiClient --> Types
    ApiClient --> Config
    APIs --> Utils
    
    subgraph "API Modules"
        Cart["cart"]
        Product["product"]
        User["user"]
        Checkout["checkout"]
        OtherAPIs["...other modules"]
    end
    
    APIs --> Cart
    APIs --> Product
    APIs --> User
    APIs --> Checkout
    APIs --> OtherAPIs
```

Each integration package typically includes:

1. **API Client**: The main entry point that the middleware uses to interact with the integration
2. **API Modules**: Specialized modules for different resources (products, cart, user, etc.)
3. **TypeScript Types**: Type definitions for the integration
4. **Configuration**: Settings specific to the backend platform
5. **Utility Functions**: Helper functions for data transformation, etc.

Sources: [README.md:56-58]()

## Key Components

### API Client Factory

The API Client Factory in the middleware creates instances of integration API clients based on configuration.

```mermaid
graph TD
    subgraph "Middleware"
        Factory["ApiClientFactory"]
        Config["Integration Config"]
    end
    
    subgraph "Integration Packages"
        CTClient["commercetools Client"]
        ShopifyClient["shopify Client"]
        MagentoClient["magento Client"]
        OtherClients["Other Clients"]
    end
    
    Factory --> Config
    Factory --> CTClient
    Factory --> ShopifyClient
    Factory --> MagentoClient
    Factory --> OtherClients
```

The API Client Factory selects and initializes the appropriate integration client based on the configuration provided to the middleware.

Sources: [README.md:75-74]()

## Available Integration Packages

Alokai provides integration packages for various eCommerce platforms:

| Integration Package | Backend Platform |
|---------------------|------------------|
| commercetools | commercetools |
| magento | Adobe Commerce (Magento) |
| shopify | Shopify |
| sfcc | Salesforce Commerce Cloud |
| sap-commerce-cloud | SAP Commerce Cloud |
| bigcommerce | BigCommerce |
| spryker | Spryker |
| odoo | Odoo |
| woocommerce | WooCommerce |
| prestashop | PrestaShop |

Sources: [README.md:56-58]()

## Creating Custom Integration Packages

Custom integration packages can be created to connect Alokai to any backend system with an API. Integration packages should:

1. Implement the core API interfaces expected by the middleware
2. Transform data between Alokai's standardized format and the backend's format
3. Handle authentication with the backend system
4. Provide error handling and logging specific to the backend

Sources: [README.md:56-58]()

## Integration Configuration

Integration packages are configured through the middleware configuration. Configuration typically includes:

```javascript
// Example configuration for a commercetools integration
{
  "integrations": {
    "commercetools": {
      "location": "@vue-storefront/commercetools-api",
      "configuration": {
        "project": "your-project-key",
        "clientId": "your-client-id",
        "clientSecret": "your-client-secret",
        "apiUrl": "https://api.commercetools.com",
        "scopes": ["manage_project:your-project-key"]
      }
    }
  }
}
```

Sources: [README.md:75-74]()

## Development Workflow

When developing integration packages, the workflow typically involves:

1. **Creating the Integration**: Setting up the package structure with appropriate modules
2. **Implementing API Methods**: Developing the methods required by the middleware
3. **Testing**: Ensuring the integration works with the target backend
4. **Publishing**: Making the integration available as an npm package

The integration is then imported and used by the middleware to connect to the backend system.

Sources: [package.json:11-14]()

## Relationship with Other Components

```mermaid
graph TD
    subgraph "System Components"
        Frontend["Frontend (Nuxt.js/Next.js)"]
        Theme["Alokai Theme"]
        SDK["Alokai SDK"]
        Middleware["Alokai Middleware"]
        Integrations["Integration Packages"]
        Backend["Backend Systems"]
    end
    
    Frontend --> Theme
    Theme --> SDK
    SDK --> Middleware
    Middleware --> Integrations
    Integrations --> Backend
    
    style Integrations fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Integration packages are a key component that enables the middleware to communicate with various backend systems. They abstract away the complexity of different backend APIs, providing a consistent interface for the middleware.

Sources: [README.md:56-58](), [README.md:75-74]()

## Conclusion

Integration packages are a vital part of the Alokai ecosystem, enabling the platform to connect with virtually any backend system. They provide a standardized way to interact with different eCommerce platforms while abstracting away their specific implementation details. This approach makes Alokai truly backend-agnostic and highly flexible for various eCommerce scenarios.

---

# Page: Build and Development System

# Build and Development System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/package.json](docs/package.json)
- [package.json](package.json)
- [yarn.lock](yarn.lock)

</details>



This document explains the build and development infrastructure for Vue Storefront (Alokai). It covers how the codebase is built, tested, and published, including the monorepo structure, build tools, testing framework, and versioning system.

For information about the overall architecture, see [Architecture](#2) and for monorepo package organization details, see [Monorepo Structure](#3).

## Overview

Alokai uses a modern build system centered around Yarn Workspaces for package management and Turborepo for optimized builds. The system is designed to efficiently handle a monorepo structure with multiple packages while maintaining consistent development practices across the codebase.

```mermaid
flowchart TD
    subgraph "Build System Components"
        YarnWS["Yarn Workspaces"]
        Turbo["Turborepo"]
        CS["Changesets"]
        Jest["Jest"]
        ESLint["ESLint"]
        APIExt["API Extractor"]
    end

    subgraph "Core Functions"
        Build["build"]
        Test["test"]
        Lint["lint"]
        Publish["publish"]
        Docs["documentation"]
    end

    YarnWS --> |"manages dependencies"| Build
    Turbo --> |"orchestrates"| Build
    Turbo --> |"orchestrates"| Test
    Turbo --> |"orchestrates"| Lint
    CS --> |"handles"| Publish
    Jest --> |"runs"| Test
    ESLint --> |"performs"| Lint
    APIExt --> |"generates"| Docs
```

Sources: [package.json:4-16](), [docs/package.json:5-17]()

## Monorepo Package Management

Alokai is structured as a monorepo using Yarn Workspaces, which allows for:

1. Sharing dependencies across packages
2. Simplifying cross-package development
3. Running commands across all packages
4. Optimizing node_modules storage

All packages are located in the `packages` directory, as defined in the root `package.json`.

```mermaid
flowchart TD
    Root["Root package.json"] --> YarnWS["Yarn Workspaces"]
    YarnWS --> Packages["packages/*"]
    
    Packages --> SDK["sdk"]
    Packages --> Middleware["middleware"]
    Packages --> Multistore["multistore"]
    Packages --> Core["core"]
    Packages --> Others["Other packages"]
    
    Root --> |"defines scripts"| Scripts
    
    subgraph "Scripts"
        Build["build"]
        Test["test"]
        Lint["lint"]
        CI["ci"]
    end
```

Sources: [package.json:39-43]()

### Node and Package Requirements

The project requires Node.js version 18 or higher and uses Yarn as the package manager.

```
Node.js >= 18
Yarn 1.x (1.22.22)
```

Sources: [package.json:50-53]()

## Build System with Turborepo

Turborepo is used to optimize and parallelize build processes across packages in the monorepo.

### Build Scripts and Process

The main build process is initiated by running `yarn build` which invokes Turborepo to build all packages in the correct dependency order.

```mermaid
flowchart TD
    YarnBuild["yarn build"] --> Turbo["turbo run build"]
    
    Turbo --> |"determines build order"| DependencyGraph
    DependencyGraph --> |"builds in parallel"| Packages
    
    subgraph "DependencyGraph"
        Core["core"]
        SDK["sdk depends on core"]
        Middleware["middleware depends on core"]
        Multistore["multistore depends on middleware"]
    end
    
    subgraph "Packages"
        BuildCore["Build core"]
        BuildSDK["Build sdk"]
        BuildMiddleware["Build middleware"]
        BuildMultistore["Build multistore"]
    end
    
    Core --> BuildCore
    SDK --> BuildSDK
    Middleware --> BuildMiddleware
    Multistore --> BuildMultistore
```

Sources: [package.json:6]()

### Using Turbo

Turborepo caches build outputs to speed up subsequent builds. The `turbo.json` file (not shown in the provided files but inferred from the scripts) configures the build pipeline and specifies which packages depend on others, ensuring correct build order.

Key scripts managed by Turbo include:

- `build`: Compiles all packages
- `test`: Runs tests across packages
- `lint`: Runs linting across packages
- `ci`: Runs the full CI pipeline (build, test, lint)

Sources: [package.json:6-11]()

## Testing Framework

Alokai uses Jest for testing, with configuration provided by the `@vue-storefront/jest-config` package.

### Test Types

The testing framework is organized into different test types:

- **Unit tests**: `yarn test:unit` - Tests individual functions and components
- **Integration tests**: `yarn test:integration` - Tests interactions between packages
- **End-to-end tests**: Not explicitly defined in the provided scripts but may exist in individual packages

The main `test` script runs all the test types.

```mermaid
flowchart LR
    YarnTest["yarn test"] --> Turbo["turbo run test"]
    
    Turbo --> UnitTests["Unit Tests"]
    Turbo --> IntegrationTests["Integration Tests"]
    
    subgraph "Testing Tools"
        Jest["Jest"]
        TSJest["ts-jest"]
    end
    
    Jest -.-> UnitTests
    Jest -.-> IntegrationTests
    TSJest -.-> UnitTests
    TSJest -.-> IntegrationTests
```

Sources: [package.json:7-9](), [package.json:29-34]()

## Versioning and Publishing

Alokai uses Changesets for versioning and publishing packages.

### Changesets Workflow

The workflow for releasing new versions of packages follows these steps:

1. Developers create changeset files describing changes
2. The changesets are versioned during the release process
3. Packages are published with the appropriate version bumps

```mermaid
flowchart TD
    CreateChangeset["Create Changeset"] --> Version["yarn changesets:version"]
    Version --> UpdateDocs["Update Documentation"]
    UpdateDocs --> Publish["yarn changesets:publish"]
    
    subgraph "Changesets Process"
        CreateChangeset
        Version
        UpdateDocs
        Publish
    end
    
    subgraph "Documentation Update"
        APIExtract["API Extraction"]
        AddChangelogs["Add Changelogs"]
    end
    
    UpdateDocs --> APIExtract
    UpdateDocs --> AddChangelogs
```

Sources: [package.json:12-15](), [docs/package.json:10-17]()

### Version Command

The `changesets:version` command:
1. Updates package versions based on changesets
2. Installs dependencies with the updated versions
3. Prepares documentation

```
yarn changeset version && YARN_ENABLE_IMMUTABLE_INSTALLS=false yarn install && yarn prepare:docs
```

Sources: [package.json:12]()

### Publish Command

The `changesets:publish` command:
1. Builds all packages
2. Publishes packages to the npm registry

```
yarn build && yarn changeset publish
```

Sources: [package.json:13]()

## Documentation Generation

The documentation system uses Microsoft's API Extractor and API Documenter to generate API documentation.

### API Documentation Workflow

```mermaid
flowchart TD
    PrepDocs["yarn prepare:docs"] --> ApiExtract["yarn api-extract"]
    ApiExtract --> ExtractMiddleware["Extract Middleware API"]
    ApiExtract --> ExtractMultistore["Extract Multistore API"]
    ApiExtract --> ExtractSDK["Extract SDK API"]
    
    ExtractMiddleware --> AddChangelogs["yarn add-changelogs"]
    ExtractMultistore --> AddChangelogs
    ExtractSDK --> AddChangelogs
    
    subgraph "API Extraction Tools"
        ApiExtractor["Microsoft API Extractor"]
        ApiDocumenter["Microsoft API Documenter"]
    end
    
    ApiExtractor -.-> ExtractMiddleware
    ApiExtractor -.-> ExtractMultistore
    ApiExtractor -.-> ExtractSDK
    ApiDocumenter -.-> AddChangelogs
```

Sources: [package.json:14-15](), [docs/package.json:10-17](), [docs/package.json:20-21]()

The documentation generation process includes:

1. Extracting API information from TypeScript source files
2. Generating API documentation
3. Copying changelogs to documentation directories

## Linting and Code Style

Alokai uses ESLint for linting and enforcing code style guidelines.

### ESLint Configuration

The project uses the following ESLint-related packages:

- `@vue-storefront/eslint-config-integrations`: ESLint configuration for integration packages
- ESLint configurations specified in resolutions

```mermaid
flowchart TD
    YarnLint["yarn lint"] --> Turbo["turbo run lint"]
    Turbo --> |"executes linting"| Packages
    
    subgraph "Linting Configuration"
        ESLintConfig["ESLint Configuration"]
        Prettier["Prettier"]
        Husky["Husky Git Hooks"]
        LintStaged["Lint-Staged"]
    end
    
    ESLintConfig -.-> Packages
    Prettier -.-> Packages
    Husky -.-> |"pre-commit"| LintStaged
    LintStaged -.-> |"runs on staged files"| ESLintConfig
```

Sources: [package.json:10](), [package.json:23-24](), [package.json:44-48](), [package.json:28-30]()

### Code Style Guidelines

The project enforces code style using:

- ESLint for code quality rules
- Prettier for formatting
- Husky for Git hooks
- Lint-staged for running linters on staged files

Configuration for these tools is specified in the root package.json resolutions.

Sources: [package.json:44-48](), [package.json:28-30]()

## Continuous Integration

The CI pipeline is configured to run a series of checks on the codebase.

### CI Pipeline

The `ci` script runs the full pipeline:

```
yarn ci
```

This executes:
1. `turbo run build` - Build all packages
2. `turbo run test:unit` - Run unit tests
3. `turbo run test:integration` - Run integration tests
4. `turbo run lint` - Run linting

```mermaid
flowchart TD
    YarnCI["yarn ci"] --> Turbo["turbo run ci"]
    
    Turbo --> Build["build"]
    Turbo --> TestUnit["test:unit"]
    Turbo --> TestIntegration["test:integration"]
    Turbo --> Lint["lint"]
    
    subgraph "CI Steps"
        Build
        TestUnit
        TestIntegration
        Lint
    end
```

Sources: [package.json:11]()

## Development Workflow

A typical development workflow in the Alokai system includes:

1. **Setup**: Clone the repository and run `yarn install` to install dependencies
2. **Development**: Make changes to the codebase
3. **Testing**: Run `yarn test` to ensure changes don't break existing functionality
4. **Linting**: Run `yarn lint` to ensure code quality
5. **Building**: Run `yarn build` to verify that the changes can be built
6. **Creating a changeset**: Document changes using Changesets
7. **Committing**: Commit changes and push to GitHub

The Husky pre-commit hooks ensure that linting and tests pass before commits are made.

Sources: [package.json:5](), [package.json:28]()

## Summary

The Alokai build and development system is designed to efficiently handle a complex monorepo structure with multiple packages. It uses Yarn Workspaces for package management, Turborepo for optimized builds, Jest for testing, Changesets for versioning and publishing, and ESLint for linting and code style.

This infrastructure enables a streamlined development process that ensures code quality, documentation, and proper versioning across the entire codebase.

---

# Page: Build Process

# Build Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/package.json](docs/package.json)
- [package.json](package.json)
- [yarn.lock](yarn.lock)

</details>



This page documents the build system used in Vue Storefront (Alokai), explaining how the monorepo is built, tested, and prepared for release. For information about the documentation generation system, see [Documentation System](#7).

## Overview

Vue Storefront uses a modern monorepo build architecture powered by Yarn Workspaces for dependency management and Turborepo for task orchestration. This system enables efficient parallel execution of build tasks across multiple packages, intelligent caching, and consistent development workflows.

Sources: [package.json:4-15](), [yarn.lock:1-4]()

## Build System Architecture

```mermaid
flowchart TB
    subgraph "Monorepo Infrastructure"
        YarnWorkspaces["Yarn Workspaces"]
        Turborepo["Turborepo"]
        Changesets["Changesets"]
    end

    subgraph "Package Management"
        WorkspaceConfig["workspace configuration\nin root package.json"]
        Dependencies["Dependencies resolution"]
        PackageDefs["Individual package.json files"]
    end

    subgraph "Build Pipeline"
        TurboConfig["turbo.json configuration"]
        CacheSystem["Cache system"]
        ParallelExecution["Parallel task execution"]
        TaskDependencies["Task dependencies"]
    end

    subgraph "Versioning & Publishing"
        ChangesetsConfig["Changesets configuration"]
        VersionBumping["Version bumping"]
        ChangelogGeneration["Changelog generation"]
        Publishing["Package publishing"]
    end

    YarnWorkspaces --> WorkspaceConfig
    YarnWorkspaces --> Dependencies
    YarnWorkspaces --> PackageDefs
    
    Turborepo --> TurboConfig
    Turborepo --> CacheSystem
    Turborepo --> ParallelExecution
    Turborepo --> TaskDependencies
    
    Changesets --> ChangesetsConfig
    Changesets --> VersionBumping
    Changesets --> ChangelogGeneration
    Changesets --> Publishing
```

The architecture leverages three key technologies:

1. **Yarn Workspaces**: Manages dependencies across multiple packages, allowing cross-package linking and optimized dependency installation
2. **Turborepo**: Orchestrates build tasks with intelligent caching for faster builds and parallel execution
3. **Changesets**: Handles versioning, changelog generation, and publishing

Sources: [package.json:39-43](), [package.json:18-37]()

## Core Build Commands

Vue Storefront provides several predefined build commands in the root `package.json`:

| Command | Description | Implementation |
|---------|-------------|----------------|
| `yarn build` | Builds all packages | `turbo run build` |
| `yarn test` | Runs all tests | `turbo run test` |
| `yarn test:unit` | Runs unit tests only | `turbo run test:unit` |
| `yarn test:integration` | Runs integration tests only | `turbo run test:integration` |
| `yarn lint` | Runs linting on all packages | `turbo run lint` |
| `yarn ci` | CI pipeline combining build, tests and lint | `turbo run build test:unit test:integration lint` |
| `yarn changesets:version` | Updates package versions | `yarn changeset version && YARN_ENABLE_IMMUTABLE_INSTALLS=false yarn install && yarn prepare:docs` |
| `yarn changesets:publish` | Publishes packages | `yarn build && yarn changeset publish` |

Sources: [package.json:4-15]()

## Workspace and Package Structure

```mermaid
flowchart TD
    subgraph "Root"
        RootPackageJson["root package.json"]
        TurboJson["turbo.json"]
        WorkspaceConfig["workspaces config"]
    end

    subgraph "Packages"
        SDK["sdk package"]
        Middleware["middleware package"]
        Multistore["multistore package"]
        OtherPackages["other packages..."]
    end

    subgraph "Configuration"
        TypescriptConfig["TypeScript configs"]
        ESLintConfig["ESLint configs"]
        JestConfig["Jest configs"]
        RollupConfig["Rollup configs"]
    end

    RootPackageJson --> WorkspaceConfig
    RootPackageJson --> |"defines scripts"| TurboJson
    WorkspaceConfig --> |"includes"| Packages
    
    SDK --> |"depends on"| TypescriptConfig
    SDK --> |"depends on"| ESLintConfig
    SDK --> |"depends on"| JestConfig
    SDK --> |"depends on"| RollupConfig
    
    Middleware --> |"depends on"| TypescriptConfig
    Middleware --> |"depends on"| ESLintConfig
    Middleware --> |"depends on"| JestConfig
    Middleware --> |"depends on"| RollupConfig
    
    Multistore --> |"depends on"| TypescriptConfig
    Multistore --> |"depends on"| ESLintConfig
    Multistore --> |"depends on"| JestConfig
    Multistore --> |"depends on"| RollupConfig
```

The monorepo uses a flat workspace structure where:

1. All packages reside in the `packages/` directory
2. Each package has its own `package.json`, `tsconfig.json`, and build configuration
3. Shared configurations for TypeScript, ESLint, Jest, and Rollup are maintained in dedicated packages

Sources: [package.json:39-43](), [package.json:21-25]()

## Build Process Flow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Yarn as Yarn CLI
    participant Turbo as Turborepo
    participant Pkg as Individual Packages
    participant Cache as Turbo Cache

    Dev->>Yarn: yarn build
    Yarn->>Turbo: turbo run build
    Turbo->>Cache: Check cache for unchanged packages
    Cache-->>Turbo: Return cached results if available
    Turbo->>Turbo: Analyze dependency graph
    Turbo->>Pkg: Execute build tasks in parallel
    Pkg->>Pkg: Compile TypeScript
    Pkg->>Pkg: Bundle with Rollup
    Pkg-->>Turbo: Return build results
    Turbo->>Cache: Store results in cache
    Turbo-->>Yarn: Build completed
    Yarn-->>Dev: Process complete
```

The build process involves these key steps:

1. Developer initiates build with `yarn build`
2. Yarn delegates to Turborepo (`turbo run build`)
3. Turborepo analyzes package dependencies to determine build order
4. Turborepo checks its cache for unchanged packages
5. Build tasks execute in parallel for packages that can be built concurrently
6. Each package is compiled from TypeScript and bundled with Rollup
7. Build results are cached for future incremental builds
8. Results are reported back to the developer

Sources: [package.json:6]()

## Caching and Optimization

Turborepo implements an intelligent caching system that significantly speeds up builds:

1. **Local Cache**: Build artifacts are stored in a local cache, typically in `.turbo` directories
2. **Input Hashing**: Turborepo hashes the inputs to each task to determine if rebuilding is necessary
3. **Remote Caching**: Optional remote caching allows teams to share build artifacts
4. **Pruned Subsets**: Only affected packages are rebuilt when code changes

This caching system is particularly effective in a monorepo environment where many packages remain unchanged between builds.

Sources: [package.json:36]()

## Versioning and Publishing

```mermaid
flowchart LR
    subgraph "Versioning Process"
        direction TB
        PR["Pull Request Merged"]
        VersionCommand["yarn changesets:version"]
        VersionBump["Update package versions"]
        UpdateChangelogs["Update CHANGELOGs"]
        PRChanges["Create version PR"]
    end

    subgraph "Publishing Process"
        direction TB
        MergeVersionPR["Merge version PR"]
        PublishCommand["yarn changesets:publish"]
        Build["Build all packages"]
        Publish["Publish to npm"]
        Tag["Create git tag"]
    end

    PR --> VersionCommand
    VersionCommand --> VersionBump
    VersionBump --> UpdateChangelogs
    UpdateChangelogs --> PRChanges
    
    PRChanges --> MergeVersionPR
    MergeVersionPR --> PublishCommand
    PublishCommand --> Build
    Build --> Publish
    Publish --> Tag
```

The versioning and publishing workflow uses Changesets to manage package versions:

1. Developers create `.changeset` files describing changes when submitting PRs
2. When PRs are merged, the `changesets:version` command:
   - Updates package versions according to changeset specifications
   - Updates CHANGELOG.md files
   - Prepares documentation with new API references and changelogs
3. After version changes are approved, `changesets:publish`:
   - Rebuilds all packages with updated versions
   - Publishes packages to npm
   - Creates appropriate git tags

Sources: [package.json:12-13](), [docs/package.json:10-17]()

## Documentation Build Integration

The build process includes documentation generation:

1. The `prepare:docs` script runs after version updates to ensure documentation reflects the latest changes
2. API Extractor extracts TypeScript API information from built packages
3. Changelogs are copied from package directories to documentation content directories
4. Documentation is built using Nuxt

This integration ensures that API documentation and changelogs are always up-to-date with the latest package versions.

Sources: [package.json:14](), [docs/package.json:10-17]()

## CI/CD Integration

```mermaid
flowchart TD
    subgraph "Continuous Integration"
        PROpen["PR Opened/Updated"]
        CIBuild["Run CI build with yarn ci"]
        BuildStep["Build all packages"]
        TestStep["Run all tests"]
        LintStep["Run linters"]
    end

    subgraph "Continuous Deployment"
        MergePR["Merge PR"]
        VersionWorkflow["Run version workflow"]
        PublishWorkflow["Run publish workflow"]
        Docs["Update documentation"]
    end

    PROpen --> CIBuild
    CIBuild --> BuildStep
    CIBuild --> TestStep
    CIBuild --> LintStep
    
    BuildStep --> |"if successful"| MergePR
    TestStep --> |"if successful"| MergePR
    LintStep --> |"if successful"| MergePR
    
    MergePR --> VersionWorkflow
    VersionWorkflow --> PublishWorkflow
    PublishWorkflow --> Docs
```

The CI/CD pipeline integrates the build process as follows:

1. **Continuous Integration**:
   - `yarn ci` runs on pull requests, executing build, tests, and linting
   - All packages must build successfully and pass tests
   
2. **Continuous Deployment**:
   - After merging, changesets version workflow creates version update PRs
   - Once version PRs are approved and merged, publish workflow runs
   - Documentation is automatically updated with new API references and changelogs

The CI command combines multiple Turborepo tasks: `turbo run build test:unit test:integration lint`

Sources: [package.json:11]()

## Package-specific Build Configurations

Each package in the monorepo can have specific build configurations, typically defined in:

1. **package.json**: Package-specific build scripts and dependencies
2. **tsconfig.json**: TypeScript compilation settings
3. **rollup.config.js**: Bundle configuration for different output formats (ESM, CJS)

The root-level configuration in `@vue-storefront/rollup-config` provides standard build settings that individual packages can extend or override as needed.

Sources: [package.json:26]()

## Build Tools and Dependencies

The build system relies on these core technologies and dependencies:

| Tool | Purpose | Version |
|------|---------|---------|
| Node.js | Runtime environment | >=18 |
| Yarn | Package manager | 1.22.22 |
| TypeScript | Static typing | ^5 |
| Turborepo | Task orchestration | ^2.3.0 |
| Rollup | Bundling | ^2.59.0 |
| Jest | Testing | ^29.0.2 |
| ESLint | Linting | ^8.55.0 |
| Changesets | Versioning | ^2.26.1 |
| API Extractor | API documentation | ^7.18.1 |

Sources: [package.json:17-38](), [package.json:50-53]()

## Troubleshooting Common Build Issues

Common issues with the build process:

1. **Cache-related issues**: Clear the Turborepo cache with `rm -rf ./node_modules/.cache/turbo` if experiencing unexpected build behavior

2. **Dependency conflicts**: Use the `resolutions` field in root package.json to force specific versions of problematic dependencies

3. **Cross-package dependencies**: Ensure packages with dependencies on other workspace packages have proper build order defined in Turborepo configuration

4. **Documentation failures**: The documentation build requires successful package builds; ensure all packages build properly before running documentation scripts

Sources: [package.json:44-48]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/package.json](docs/package.json)
- [package.json](package.json)
- [yarn.lock](yarn.lock)

</details>



This document outlines the testing approach, tooling, and methodologies used throughout the Vue Storefront (Alokai) codebase. It focuses on how tests are structured, executed, and integrated into the development workflow. For information about the overall build process, see [Build Process](#4.1), and for details on continuous integration, see [Versioning and Publishing](#4.3).

## Overview

Vue Storefront implements a comprehensive testing strategy that ensures code quality and reliability across its modular architecture. The testing framework is built around Jest, with TypeScript integration via ts-jest, and is executed through the Turbo build system to enable parallel test runs across packages.

Sources: [package.json:5-11]()</code>, [package.json:17-37]()

## Testing Architecture

The testing framework is designed to support both unit and integration tests across the entire monorepo structure. Tests are organized by package and type, enabling focused testing of specific components.

### Testing Architecture Diagram

```mermaid
flowchart TD
    subgraph "Test Command Structure"
        rootTest["yarn test"]
        unitTest["yarn test:unit"]
        integrationTest["yarn test:integration"]
    end

    subgraph "Test Execution Layer"
        turbo["Turbo"]
        jest["Jest"]
        tsJest["ts-jest"]
    end

    subgraph "Test Types"
        unit["Unit Tests"]
        integration["Integration Tests"]
    end

    subgraph "Codebase Components"
        sdk["SDK Package"]
        middleware["Middleware Package"]
        multistore["Multistore Package"]
        integrations["Integration Packages"]
    end

    rootTest --> turbo
    unitTest --> turbo
    integrationTest --> turbo
    
    turbo --> jest
    jest --> tsJest
    
    tsJest --> unit
    tsJest --> integration
    
    unit --> sdk
    unit --> middleware
    unit --> multistore
    unit --> integrations
    
    integration --> sdk
    integration --> middleware
    integration --> integrations
```

Sources: [package.json:5-11](), [package.json:17-37]()

## Test Configuration

Vue Storefront uses a centralized Jest configuration package (`@vue-storefront/jest-config`) that provides consistent test setup across all packages in the monorepo.

### Test Configuration Flow

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        jestConfig["@vue-storefront/jest-config"]
        tsConfig["@vue-storefront/integrations-tsconfig"]
    end

    subgraph "Test Setup"
        packageJson["Package jest config"]
        setupFiles["Test setup files"]
        mocks["Global mocks"]
        transforms["TypeScript transforms"]
    end

    subgraph "Test Execution"
        unitTests["Unit Tests (.spec.ts files)"]
        integrationTests["Integration Tests (.e2e.spec.ts files)"]
        coverage["Code coverage reporting"]
    end

    jestConfig --> packageJson
    tsConfig --> transforms
    
    packageJson --> setupFiles
    packageJson --> mocks
    packageJson --> transforms
    
    setupFiles --> unitTests
    mocks --> unitTests
    transforms --> unitTests
    
    setupFiles --> integrationTests
    mocks --> integrationTests
    transforms --> integrationTests
    
    unitTests --> coverage
    integrationTests --> coverage
```

Sources: [package.json:17-37]()

## Test Types

Vue Storefront's testing strategy includes multiple testing layers to ensure code quality throughout the development process.

### Unit Tests

Unit tests focus on testing individual functions, classes, and components in isolation. They are typically fast and help catch issues during the development process.

- **File Pattern**: `*.spec.ts` or `*.spec.js`
- **Command**: `yarn test:unit`
- **Scope**: Individual functions, utilities, and components

### Integration Tests

Integration tests verify that different modules work together correctly. These tests ensure that components interact properly when combined.

- **File Pattern**: `*.e2e.spec.ts` or `*.integration.spec.ts`
- **Command**: `yarn test:integration`
- **Scope**: Communication between packages, API interactions, middleware functionality

### Test Execution

Tests are run using Turbo, which enables parallel execution across packages, improving performance in both development and CI environments.

```mermaid
sequenceDiagram
    participant Developer
    participant CI as "CI System"
    participant TurboRepo as "Turbo"
    participant Jest as "Jest Test Runner"
    participant Package as "Package Tests"
    participant TestCoverage as "Test Coverage"

    Developer->>TurboRepo: yarn test
    CI->>TurboRepo: yarn ci
    
    TurboRepo->>Jest: Run tests in parallel for each package
    
    Jest->>Package: Execute unit tests
    Jest->>Package: Execute integration tests
    
    Package-->>Jest: Return test results
    Jest-->>TestCoverage: Generate coverage reports
    
    Jest-->>TurboRepo: Aggregate test results
    TurboRepo-->>Developer: Display test summary
    TurboRepo-->>CI: Return pass/fail status
```

Sources: [package.json:5-11](), [package.json:17-37]()

## Test Directory Structure

Each package in the monorepo follows a consistent directory structure for tests:

```
package/
├── src/
│   └── ...
├── tests/
│   ├── unit/
│   │   └── *.spec.ts
│   └── integration/
│       └── *.e2e.spec.ts
├── jest.config.js
└── package.json
```

This structure ensures test files are organized by type and kept separate from the source code while maintaining proximity for easy location.

## Jest Configuration

Vue Storefront extends the base Jest configuration through the `@vue-storefront/jest-config` package. Each package can further customize its Jest configuration in its own `jest.config.js` file.

A typical Jest configuration for a package looks like:

```javascript
// Example jest.config.js in a package
const baseConfig = require('@vue-storefront/jest-config');

module.exports = {
  ...baseConfig,
  displayName: 'package-name',
  moduleNameMapper: {
    // Package-specific module name mapping
  },
  setupFilesAfterEnv: [
    // Package-specific setup files
  ]
};
```

Sources: [package.json:23-26]()

## Testing Utilities and Mocks

The testing framework provides utilities for common testing tasks:

1. **Mocking HTTP Requests**: Utilities to simulate API responses and network interactions
2. **Test Fixtures**: Standardized test data to ensure consistency across tests
3. **Test Helpers**: Functions to simplify repetitive test setup and assertions

### Common Testing Patterns

#### Component Testing

```typescript
// Example component test pattern
describe('ComponentName', () => {
  it('should render correctly', () => {
    // Setup and assertions
  });
  
  it('should handle specific interactions', () => {
    // Interaction testing
  });
});
```

#### API Testing

```typescript
// Example API test pattern
describe('ApiFunction', () => {
  it('should make the correct API call', async () => {
    // Mock setup and request verification
  });
  
  it('should handle errors correctly', async () => {
    // Error case testing
  });
});
```

## Continuous Integration Integration

The testing framework is fully integrated with the CI/CD pipeline through the root-level command `yarn ci`, which executes builds, unit tests, integration tests, and linting.

```mermaid
flowchart LR
    subgraph "CI Pipeline"
        ci["yarn ci"]
        build["yarn build"]
        testUnit["yarn test:unit"]
        testIntegration["yarn test:integration"]
        lint["yarn lint"]
    end

    subgraph "Results"
        buildArtifacts["Build Artifacts"]
        testResults["Test Results"]
        coverageReport["Coverage Report"]
        lintResults["Lint Results"]
    end

    ci --> build
    ci --> testUnit
    ci --> testIntegration
    ci --> lint
    
    build --> buildArtifacts
    testUnit --> testResults
    testIntegration --> testResults
    testUnit --> coverageReport
    testIntegration --> coverageReport
    lint --> lintResults
```

Sources: [package.json:11]()

## Testing Best Practices

The Vue Storefront codebase follows these testing best practices:

1. **Test Isolation**: Each test should run independently without relying on state from other tests
2. **Mock External Dependencies**: External services and APIs should be mocked to ensure tests are reliable
3. **Test Coverage**: Aim for high test coverage, particularly for critical paths and core functionality
4. **Clear Test Names**: Test descriptions should clearly indicate what functionality is being tested
5. **Arrange-Act-Assert Pattern**: Structure tests with clear setup, execution, and verification phases

## Coverage Reporting

Jest is configured to generate coverage reports during test execution. Coverage thresholds are defined to maintain code quality:

```javascript
// Example coverage configuration
{
  collectCoverage: true,
  coverageDirectory: 'coverage',
  coverageReporters: ['text', 'lcov'],
  coverageThreshold: {
    global: {
      branches: 80,
      functions: 80,
      lines: 80,
      statements: 80
    }
  }
}
```

## Summary

The Vue Storefront testing framework provides a robust foundation for ensuring code quality across the monorepo. By combining Jest with TypeScript support and Turbo for parallel execution, the framework enables efficient testing at multiple levels. 

The clear separation between unit and integration tests, along with consistent directory structures and configuration patterns, ensures that developers can easily write, run, and maintain tests throughout the development lifecycle.

Sources: [package.json:5-11](), [package.json:17-37]()

---

# Page: Versioning and Publishing

# Versioning and Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/package.json](docs/package.json)
- [package.json](package.json)
- [yarn.lock](yarn.lock)

</details>



This document explains how the Vue Storefront (Alokai) project manages versioning and publishing of packages in its monorepo structure. It describes the Changesets-based workflow for version management, changelog generation, and the automation behind the publication process.

## Overview

Vue Storefront uses the Changesets tool to manage versioning and publishing of packages across the monorepo. This system provides a standardized workflow for:

1. Recording changes that need version bumps
2. Automating version increments across dependent packages
3. Generating changelogs
4. Publishing updated packages to npm
5. Integrating changelog information into the documentation

Sources:
- [package.json:12-14]()
- [yarn.lock:547-750]()

## Changesets System

Changesets is a versioning tool designed specifically for monorepos that helps manage package versioning in a structured way. It automates the process of determining which packages need version bumps based on their dependencies and the type of changes made.

### Changesets Workflow

```mermaid
flowchart TD
    A["Developer Makes Changes"] --> B["Create Changeset"]
    B --> C["Commit Changeset File"]
    C --> D["PR Merged to Main Branch"]
    D --> E["Version Command Run"]
    E --> F["Update Package Versions"]
    F --> G["Generate/Update CHANGELOG.md"]
    G --> H["Commit Version Changes"]
    H --> I["Publish Command Run"]
    I --> J["Build Packages"]
    J --> K["Publish to npm"]
    
    subgraph "Local Development"
        A
        B
    end
    
    subgraph "Continuous Integration"
        C
        D
    end
    
    subgraph "Version Bump Process"
        E
        F
        G
        H
    end
    
    subgraph "Publication Process"
        I
        J
        K
    end
```

Sources:
- [package.json:12-14]()
- [yarn.lock:585-621]()

### Core Components in the Changesets System

```mermaid
flowchart LR
    A["@changesets/cli"] --> B["@changesets/config"]
    A --> C["@changesets/read"]
    A --> D["@changesets/apply-release-plan"]
    A --> E["@changesets/write"]
    A --> F["@changesets/assemble-release-plan"]
    
    C --> G["@changesets/parse"]
    C --> H["@changesets/git"]
    
    F --> I["@changesets/get-dependents-graph"]
    D --> I
    D --> J["@changesets/get-version-range-type"]
    
    K["Changesets Files"] --> C
    D --> L["Package.json Files"]
    D --> M["CHANGELOG.md Files"]
```

Sources:
- [yarn.lock:547-750]()

## Versioning Process

### Creating a Changeset

When making changes to the codebase that require a version update, developers create a changeset file using the Changesets CLI. This file records:

1. Which packages are affected by the changes
2. The type of version bump required (major, minor, patch)
3. A description of the changes (which becomes part of the changelog)

### Version Command

The version command is executed to process all changeset files and update package versions accordingly:

```mermaid
flowchart TD
    A["yarn changesets:version Command"] --> B["Read All Changeset Files"]
    B --> C["Determine Version Bumps"]
    C --> D["Update package.json Versions"]
    D --> E["Generate CHANGELOG.md Updates"]
    E --> F["Remove Processed Changeset Files"]
    F --> G["Run Documentation Preparation"]
    
    subgraph "Documentation Integration"
        G --> H["Install Docs Dependencies"]
        H --> I["Extract API Reference"]
        I --> J["Copy CHANGELOGs to Docs"]
    end
```

Sources:
- [package.json:12]()
- [docs/package.json:10-17]()

## Publishing Process

After versioning is complete, the publishing process releases the updated packages to npm:

```mermaid
flowchart TD
    A["yarn changesets:publish Command"] --> B["Build All Packages"]
    B --> C["Publish Updated Packages to npm"]
    C --> D["Push Git Tags"]
    
    subgraph "Build Process"
        B --> E["Turbo Build Pipeline"]
        E --> F["Generate Distribution Files"]
    end
```

Sources:
- [package.json:13]()

## Command Details

### Versioning Command

The `changesets:version` command performs several tasks:

```
yarn changeset version && YARN_ENABLE_IMMUTABLE_INSTALLS=false yarn install && yarn prepare:docs
```

1. Runs `changeset version` to update package versions based on changesets
2. Reinstalls dependencies with updated version numbers
3. Prepares documentation with updated information

Sources:
- [package.json:12]()

### Documentation Integration

The `prepare:docs` script performs three key operations:

```
cd docs && yarn install && yarn api-extract && yarn add-changelogs
```

1. Installs docs dependencies
2. Extracts API references from the built packages
3. Copies generated CHANGELOG.md files to the appropriate docs locations

This integration ensures that version changes and release notes are properly documented.

Sources:
- [package.json:14]()
- [docs/package.json:10-17]()

### Publishing Command

The `changesets:publish` command builds all packages and publishes them:

```
yarn build && yarn changeset publish
```

1. Builds all packages using the Turbo build system
2. Publishes updated packages to npm

Sources:
- [package.json:13]()

## Changelog Generation and Management

The Changesets system automatically generates and updates CHANGELOG.md files for each package. These changelogs are then copied to the documentation site:

| Package | Docs Location |
|---------|--------------|
| middleware | `./content/3.middleware/4.reference/change-log.md` |
| multistore | `./content/3.middleware/4.reference/multistore/change-log.md` |
| sdk | `./content/4.sdk/5.reference/sdk-change-log.md` |

Sources:
- [docs/package.json:14-17]()

## Version Determination

Changesets automatically determines version bumps based on semantic versioning rules:

| Change Type | Version Increment | Use Case |
|-------------|-------------------|----------|
| major | x.0.0 | Breaking changes |
| minor | 0.x.0 | New features (backward compatible) |
| patch | 0.0.x | Bug fixes and minor changes |

When multiple packages depend on each other, Changesets ensures that dependent packages are also bumped appropriately.

Sources:
- [yarn.lock:547-750]()

## Practical Workflow Example

Here's a typical workflow for a developer contributing to Vue Storefront:

1. Make code changes to one or more packages
2. Run `yarn changeset` to create a changeset file
3. Describe the changes and select affected packages
4. Commit the changeset file along with code changes
5. Create a pull request
6. After PR is merged, maintainers run `yarn changesets:version`
7. The version changes and updated changelogs are committed
8. Maintainers run `yarn changesets:publish` to release the new versions

Sources:
- [package.json:12-14]()

## Package Dependencies and Version Relationships

The monorepo structure means that packages have interdependencies, which affects versioning:

```mermaid
graph TD
    A["Root package.json"]
    B["Changesets Configuration"]
    C["Workspace Packages"]
    
    A --> B
    A --> C
    
    subgraph "Core Packages"
        D["middleware"]
        E["sdk"]
        F["multistore"]
    end
    
    C --> D
    C --> E
    C --> F
    
    E --> D
    F --> D
    
    subgraph "Version Propagation"
        G["Change in middleware"]
        G --> H["Version bump in middleware"]
        H --> I["Version bump in sdk (dependency)"]
        H --> J["Version bump in multistore (dependency)"]
    end
```

When a package is updated, dependent packages also need their versions updated in accordance with semantic versioning rules.

Sources:
- [package.json:39-42]()
- [yarn.lock:547-750]()

## Integration with CI/CD

The versioning and publishing workflow is designed to work with Continuous Integration systems:

1. Changeset files are committed with code changes
2. PR review ensures appropriate changesets are included
3. When merged to main, version updates can be triggered manually or automatically
4. Published packages update the documentation automatically

Sources:
- [package.json:10-11]()

---

# Page: Linting and Code Style

# Linting and Code Style

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintignore](.eslintignore)
- [.eslintrc.js](.eslintrc.js)

</details>



This document describes the linting configuration and code style guidelines used throughout the Vue Storefront (Alokai) repository. It explains how code quality and consistency are maintained across the monorepo structure through standardized linting rules.

## Purpose and Scope

The linting and code style configuration in this repository serves to:
- Enforce consistent code formatting and style conventions
- Catch potential errors and code quality issues early in development
- Standardize code patterns across all packages in the monorepo
- Improve code maintainability and readability

For information about the overall build process, see [Build Process](#4.1). For details on testing practices, see [Testing Framework](#4.2).

## ESLint Configuration

The repository uses ESLint as the primary tool for enforcing code quality and style standards. The root configuration extends a base configuration package and applies specific rule customizations.

### ESLint Configuration Structure

```mermaid
graph TD
    A["@vue-storefront/eslint-config-integrations"] --> B[".eslintrc.js (Root Configuration)"]
    B --> C["Package-specific ESLint overrides (if any)"]
```

Sources: [.eslintrc.js:1-8]()

The root ESLint configuration extends the `@vue-storefront/eslint-config-integrations` shared configuration package and disables specific rules that aren't appropriate for this codebase:

```javascript
module.exports = {
  extends: "@vue-storefront/eslint-config-integrations",
  rules: {
    "class-methods-use-this": "off",
    "@typescript-eslint/no-restricted-types": "off",
    "@typescript-eslint/ban-types": "off",
  },
};
```

The configuration specifically overrides the following rules:
- `class-methods-use-this`: Turned off to allow class methods that don't use `this`
- `@typescript-eslint/no-restricted-types`: Turned off to allow usage of certain TypeScript types
- `@typescript-eslint/ban-types`: Turned off to allow usage of native JavaScript types

Sources: [.eslintrc.js:1-8]()

## ESLint Ignore Patterns

The repository includes an `.eslintignore` file that specifies which files and directories should be excluded from linting.

### ESLint Processing Flow

```mermaid
flowchart TD
    A["ESLint Process"] --> B["Check .eslintignore"]
    B --> C{"File matches ignore pattern?"}
    C -->|"Yes"| D["Skip linting this file"]
    C -->|"No"| E["Apply ESLint rules"]
```

Sources: [.eslintignore:1-9]()

### Ignored Patterns

The following patterns are excluded from linting:

| Pattern | Description |
|---------|-------------|
| `**/node_modules/**/*` | All node_modules directories |
| `**/lib/*` | Files in lib directories |
| `**/dist/**/*` | Files in dist directories (build output) |
| `!**/.vuepress/**/*` | Exception to include .vuepress directories |
| Specific files | Several individual files like `packages/cache/nuxt/plugin.js` |

The exclusion of build outputs and generated code is standard practice, as these files shouldn't be manually edited and therefore don't need linting.

Sources: [.eslintignore:1-9]()

## Linting in the Development Workflow

Linting is integrated into the development workflow through several mechanisms:

```mermaid
flowchart TD
    A["Developer writes code"] --> B["IDE provides real-time linting feedback"]
    B --> C["Developer runs 'yarn lint'"]
    C --> D{"Linting passes?"}
    D -->|"No"| E["Fix linting issues"]
    E --> C
    D -->|"Yes"| F["Commit changes"]
    F --> G["CI pipeline runs linting check"]
```

Sources: [.eslintrc.js:1-8]()

### Linting Commands

The repository uses Turbo to manage the build pipeline, including linting tasks. The primary command for running linting is:

```
yarn lint
```

This command leverages Turbo to parallelize linting across all packages in the monorepo, making it efficient even for large codebases.

## TypeScript Integration

The ESLint configuration includes TypeScript-specific rules through the `@typescript-eslint` plugin, which helps ensure type safety and proper TypeScript usage throughout the codebase.

Some key TypeScript-related rules that have been disabled in the root configuration:

1. `@typescript-eslint/no-restricted-types`: This rule typically prevents using certain TypeScript types. Disabling it allows for more flexibility in type definitions.

2. `@typescript-eslint/ban-types`: This rule normally prevents using certain primitive types like `Object`, `Function`, etc. Disabling it allows using these types when needed.

These customizations indicate that the project requires some flexibility beyond standard TypeScript linting rules.

Sources: [.eslintrc.js:3-7]()

## Best Practices for Contributing Code

When contributing to the Vue Storefront (Alokai) codebase, the following practices are recommended to ensure your code passes linting:

1. **Configure your IDE**: Set up ESLint integration in your editor to get real-time feedback
2. **Run linting locally**: Always run `yarn lint` before submitting pull requests
3. **Follow TypeScript guidelines**: Use appropriate TypeScript types for variables, parameters, and return values
4. **Respect existing patterns**: Follow the coding conventions established in the file you're editing

## Linting in the CI Pipeline

Linting is an integral part of the continuous integration process, ensuring that all code contributions maintain consistent quality standards:

```mermaid
graph TD
    A["Pull Request Submitted"] --> B["CI Pipeline Triggered"]
    B --> C["Install Dependencies"]
    C --> D["Run Lint Check"]
    D --> E{"Linting Passed?"}
    E -->|"No"| F["CI Fails - Dev Fixes Issues"]
    E -->|"Yes"| G["Proceed with Tests and Build"]
```

This integration prevents code that doesn't meet the established standards from being merged into the main branches.

## Conclusion

The linting and code style configuration in the Vue Storefront (Alokai) repository ensures consistent code quality across all packages in the monorepo. By extending a shared ESLint configuration with project-specific customizations, the codebase maintains a balance between standardization and flexibility needed for its specific requirements.

Understanding these linting rules and practices is essential for contributors to ensure their code meets the project's quality standards.

---

# Page: SDK Deep Dive

# SDK Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



## Purpose and Scope

The SDK (Software Development Kit) serves as the critical communication layer in the Vue Storefront (Alokai) architecture, providing a structured way for frontend applications to interact with backend services through the middleware. It abstracts the complexity of API communication while offering powerful customization capabilities.

This document provides a comprehensive technical overview of the SDK's architecture, components, and usage patterns for developers who need to understand, implement, or extend the SDK functionality.

For information about the middleware implementation that the SDK communicates with, see [Middleware Deep Dive](#6).

## Core Architecture

The SDK follows a modular architecture that supports composition, extension, and interceptors for maximum flexibility.

```mermaid
flowchart TD
    subgraph "Frontend Application"
        App["Application Code"]
    end
    
    subgraph "SDK Layer"
        Init["initSDK()"]
        SDK["SDK Instance"]
        
        subgraph "Module System"
            BM["buildModule()"]
            M1["Module (e.g., commerce)"]
            M2["Module (e.g., cms)"]
        end
        
        subgraph "Middleware Communication"
            MM["middlewareModule&lt;T&gt;"]
            HTTP["HTTP Client"]
        end
        
        subgraph "Extension System"
            Ext["Extensions"]
            IM["Interceptor Manager"]
            BeforeInt["Before Interceptors"]
            AfterInt["After Interceptors"]
            AroundInt["Around Interceptors"]
        end
        
        subgraph "Event Management"
            EM["Event Manager"]
        end
    end
    
    subgraph "Server Side"
        MW["Middleware"]
        BE["Backend Services"]
    end
    
    App --> Init
    Init --> SDK
    SDK --> M1
    SDK --> M2
    SDK --> EM
    M1 --> MM
    M2 --> MM
    MM --> HTTP
    MM --> IM
    IM --> BeforeInt
    IM --> AfterInt
    IM --> AroundInt
    Ext --> M1
    HTTP --> MW
    MW --> BE
```

Sources:
- [packages/sdk/package.json]()
- [packages/sdk/CHANGELOG.md]()

## Key Components

### initSDK

The `initSDK` function is the entry point for creating an SDK instance. It initializes modules based on the provided configuration object:

```typescript
import { initSDK, buildModule, middlewareModule } from "@vue-storefront/sdk";
import type { CommerceEndpoints } from "@my-store/api";

const sdk = initSDK({
  commerce: buildModule(middlewareModule<CommerceEndpoints>, {
    apiUrl: "http://localhost:8181/commerce"
  })
});

// Using the SDK
const product = await sdk.commerce.getProduct({ id: "123" });
```

Sources:
- [docs/content/4.sdk/4.api/sdk.api.json]()

### buildModule

The `buildModule` function creates and configures individual modules. It supports two main signatures:

1. For modules with mandatory options:
   ```typescript
   buildModule<Module, Options>(
     moduleInitializer, 
     moduleOptions, 
     extension?, 
     extensionOptions?
   )
   ```

2. For modules with optional options:
   ```typescript
   buildModule<Module, Options>(
     moduleInitializer, 
     moduleOptions?, 
     extension?, 
     extensionOptions?
   )
   ```

The function allows for flexible module configuration and optional extension.

Sources:
- [docs/content/4.sdk/4.api/sdk.api.json:238-440]()
- [docs/content/4.sdk/4.api/sdk.api.json:443-653]()

### middlewareModule

The `middlewareModule` is a specialized module that handles communication with the middleware server. It requires a generic type parameter that defines the API endpoints:

```typescript
const commerceModule = buildModule(
  middlewareModule<CommerceEndpoints>,
  {
    apiUrl: "http://localhost:8181/commerce",
    defaultRequestConfig: {
      headers: {
        "Content-Type": "application/json"
      }
    }
  }
);
```

The `middlewareModule` transforms method calls into HTTP requests to the middleware server and processes the responses.

Sources:
- [docs/content/4.sdk/5.reference/sdk-change-log.md:179-180]()

The request/response flow is illustrated below:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant SDK as "SDK Instance"
    participant MM as "middlewareModule"
    participant Int as "Interceptors"
    participant HTTP as "HTTP Client"
    participant MW as "Middleware"
    
    App->>SDK: sdk.commerce.getProduct({ id: "123" })
    SDK->>MM: Forward method call
    MM->>Int: Apply before interceptors
    Int-->>MM: Modified request
    MM->>HTTP: createRequest(...)
    HTTP->>MW: HTTP POST /commerce/getProduct
    MW-->>HTTP: HTTP Response
    HTTP-->>MM: Parse response
    MM->>Int: Apply after interceptors
    Int-->>MM: Modified response
    MM-->>SDK: Return processed data
    SDK-->>App: Return result
```

Sources:
- [docs/content/4.sdk/5.reference/sdk-change-log.md]()

## Configuration Options

The SDK and its modules support various configuration options, with the middleware module offering the following:

| Option | Type | Required | Description |
|--------|------|----------|-------------|
| `apiUrl` | string | Yes | Base URL for API requests |
| `defaultRequestConfig` | object | No | Default configuration for all requests |
| `methodsRequestConfig` | object | No | Method-specific configurations |
| `cdnCacheBustingId` | string | No | ID for CDN cache busting |
| `logger` | boolean\|function | No | Logging configuration |
| `httpClient` | function | No | Custom HTTP client implementation |

Example configuration:

```typescript
const commerceOptions = {
  apiUrl: "http://localhost:8181/commerce",
  defaultRequestConfig: {
    headers: {
      "Content-Type": "application/json"
    }
  },
  methodsRequestConfig: {
    getProduct: {
      method: "GET"
    }
  },
  cdnCacheBustingId: "v1",
  logger: true
};
```

Sources:
- [docs/content/4.sdk/5.reference/sdk-change-log.md:61-73]()
- [docs/content/4.sdk/5.reference/sdk-change-log.md:99-117]()
- [docs/content/4.sdk/5.reference/sdk-change-log.md:127-148]()

## Interceptor System

The interceptor system allows modification of requests and responses at various points in the request lifecycle.

### Types of Interceptors

1. **Before Interceptors**: Modify requests before they are sent
   ```typescript
   sdk.commerce.interceptors.before.use((request) => {
     request.headers['X-Custom-Header'] = 'value';
     return request;
   });
   ```

2. **After Interceptors**: Modify responses after they are received
   ```typescript
   sdk.commerce.interceptors.after.use((response) => {
     // Transform response data
     return response;
   });
   ```

3. **Around Interceptors**: Wrap the entire request process
   ```typescript
   sdk.commerce.interceptors.around.use(async (context, next) => {
     // Before request logic
     const result = await next(context);
     // After request logic
     return result;
   });
   ```

Sources:
- [docs/content/4.sdk/5.reference/sdk-change-log.md:234-236]()

## Extension System

The SDK's extension system allows adding new methods or overriding existing functionality in modules:

```typescript
const myExtension = {
  // Add new methods
  methods: {
    customMethod: (param1, param2) => {
      // Implementation
      return { result: 'data' };
    },
  },
  
  // Extend existing methods
  extend: {
    existingMethod: (originalMethod, ...args) => {
      // Custom logic before original method
      console.log('Before original method');
      
      // Call the original method
      const result = originalMethod(...args);
      
      // Custom logic after original method
      console.log('After original method');
      
      return result;
    }
  }
};

// Use the extension when building a module
const sdk = initSDK({
  commerce: buildModule(
    middlewareModule<CommerceEndpoints>,
    { apiUrl: "http://localhost:8181/commerce" },
    myExtension
  )
});
```

Sources:
- [docs/content/4.sdk/5.reference/sdk-change-log.md:183-184]()
- [docs/content/4.sdk/5.reference/sdk-change-log.md:216-217]()

## Advanced Features

### File Uploads

SDK version 3.4.0 added support for file uploads using `multipart/form-data`:

```typescript
// Upload a file using multipart/form-data
await sdk.commerce.uploadFile(
  { file: new File(["content"], "test.txt", { type: "text/plain" }) },
  {
    headers: {
      "Content-Type": "multipart/form-data"
    }
  }
);
```

The SDK automatically:
- Detects File and Blob objects in the request parameters
- Formats the request body as FormData
- Sets the appropriate Content-Type header

Sources:
- [docs/content/4.sdk/5.reference/sdk-change-log.md:14-29]()
- [packages/sdk/CHANGELOG.md:7-8]()

### CDN Support

The SDK provides CDN support through the `cdnCacheBustingId` property:

```typescript
const sdk = initSDK({
  commerce: buildModule(middlewareModule<Endpoints>, {
    apiUrl: "http://localhost:8181/commerce",
    cdnCacheBustingId: process.env.CDN_CACHE_BUSTING_ID
  })
});
```

This allows for proper cache invalidation when using CDN services.

Sources:
- [docs/content/4.sdk/5.reference/sdk-change-log.md:99-117]()
- [packages/sdk/CHANGELOG.md:87-88]()

### Logging

The SDK supports configurable logging, added in version 3.2.0:

```typescript
const sdk = initSDK({
  commerce: buildModule(middlewareModule<Endpoints>, {
    apiUrl: "http://localhost:8181/commerce",
    logger: true // Enable default logging
  })
});
```

You can also use the environment variable `ALOKAI_SDK_DEBUG=true` to enable logging globally.

Sources:
- [docs/content/4.sdk/5.reference/sdk-change-log.md:61-75]()
- [packages/sdk/CHANGELOG.md:35-36]()

### Method-Specific Request Configuration

Configure different HTTP methods or headers for specific API endpoints:

```typescript
const sdk = initSDK({
  commerce: buildModule(middlewareModule<Endpoints>, {
    apiUrl: "http://localhost:8181/commerce",
    methodsRequestConfig: {
      getProduct: {
        method: "GET", // Use GET for this specific method
        headers: {
          "X-Custom-Header": "value" // Add custom header for this method
        }
      }
    }
  })
});
```

Sources:
- [docs/content/4.sdk/5.reference/sdk-change-log.md:127-148]()

## Error Handling

The SDK provides robust error handling mechanisms through the `SdkHttpError` class:

```typescript
try {
  const result = await sdk.commerce.getProduct({ id: "123" });
} catch (error) {
  if (error.cause instanceof SdkHttpError) {
    // Handle specific SDK errors
    console.error(`Status: ${error.cause.status}`);
    console.error(`Message: ${error.cause.message}`);
  } else {
    // Handle other errors
    console.error(error);
  }
}
```

Sources:
- [docs/content/4.sdk/4.api/sdk.api.json:772-807]()

## Integration with Middleware

The SDK communicates with the middleware server through HTTP requests, forming a bridge between frontend applications and backend services:

```mermaid
sequenceDiagram
    participant App as "Frontend App"
    participant SDK as "SDK"
    participant MM as "middlewareModule"
    participant Int as "Interceptors"
    participant MW as "Middleware"
    participant BE as "Backend"
    
    App->>SDK: Call method (sdk.commerce.getProduct)
    SDK->>MM: Process method call
    MM->>Int: Apply before interceptors
    Int-->>MM: Modified request
    MM->>MW: Send HTTP request
    MW->>BE: Forward to backend service
    BE-->>MW: Return response
    MW-->>MM: Return HTTP response
    MM->>Int: Apply after interceptors
    Int-->>MM: Modified response
    MM-->>SDK: Return processed data
    SDK-->>App: Return result to application
```

Sources:
- [packages/middleware/package.json]()
- [docs/content/3.middleware/4.reference/change-log.md]()

## Recent Features and Changes

Recent additions to the SDK include:

1. **Fixed Type Inference and Multiple File Uploads** (v3.4.1): Fixed type inference for function-based configurations when using the `extend` method and improved multiple file upload handling.

2. **File Upload Support** (v3.4.0): Added support for multipart/form-data content type and automatic handling of File and Blob objects.

3. **Logger Integration** (v3.3.0): Replaced the default console logger with the `@vue-storefront/logger` package.

4. **Header Handling Improvements** (v3.2.3): Enhanced merging of headers with the same name using the semicolon delimiter.

5. **HTTP Client Flexibility** (v3.2.2): Changed response type of HTTPClient to `Promise<any>` for better compatibility with custom HTTP clients.

6. **CDN Support** (v2.0.0): Added CDN support through the `cdnCacheBustingId` property.

7. **Method-Specific Configuration** (v1.5.0): Added support for method-specific request configurations.

Sources:
- [packages/sdk/CHANGELOG.md:3-148]()
- [docs/content/4.sdk/5.reference/sdk-change-log.md:3-148]()

## Integration Example

A complete integration example showing module configuration, interceptors, and method calls:

```typescript
import { initSDK, buildModule, middlewareModule } from "@vue-storefront/sdk";
import type { CommerceEndpoints } from "@my-store/api";
import myExtension from "./myExtension";

// Initialize the SDK
const sdk = initSDK({
  commerce: buildModule(
    middlewareModule<CommerceEndpoints>,
    {
      apiUrl: "http://localhost:8181/commerce",
      defaultRequestConfig: {
        headers: {
          "Content-Type": "application/json"
        }
      },
      methodsRequestConfig: {
        getProduct: {
          method: "GET"
        }
      },
      logger: true
    },
    myExtension
  )
});

// Add interceptors
sdk.commerce.interceptors.before.use((request) => {
  request.headers['Authorization'] = `Bearer ${getToken()}`;
  return request;
});

sdk.commerce.interceptors.after.use((response) => {
  console.log('Response received:', response);
  return response;
});

// Use the SDK
async function fetchProduct(id) {
  try {
    return await sdk.commerce.getProduct({ id });
  } catch (error) {
    console.error('Error fetching product:', error);
    throw error;
  }
}
```

Sources:
- [docs/content/4.sdk/5.reference/sdk-change-log.md]()
- [packages/sdk/CHANGELOG.md]()

This deep dive provides a comprehensive overview of the SDK's architecture, components, configuration options, and advanced features. The SDK serves as a powerful and flexible communication layer between frontend applications and backend services in the Vue Storefront (Alokai) ecosystem.

---

# Page: SDK Core Components

# SDK Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



The SDK Core Components form the foundation of Alokai's communication layer, providing a structured interface for frontend applications to communicate with the middleware server. This document details the key components that make up the SDK, their purpose, and how they interact with each other.

For information about extending SDK modules, see [SDK Extension System](#5.2).

## Architecture Overview

The SDK serves as a communication bridge between frontend applications and the middleware server, which in turn connects to various backend services through integrations.

```mermaid
graph TD
    subgraph "Frontend Layer"
        Frontend["Frontend Application"]
    end
    
    subgraph "SDK Layer"
        SDK["Alokai SDK"]
        SDK --> InitSDK["initSDK()"]
        SDK --> BuildModule["buildModule()"]
        SDK --> MwModule["middlewareModule"]
        SDK --> EventMgr["EventManager"]
        SDK --> Interceptors["Interceptors"]
    end
    
    subgraph "Server Layer" 
        Middleware["Alokai Middleware"]
    end
    
    subgraph "Backend Layer"
        Services["Backend Services"]
    end
    
    Frontend --> SDK
    SDK --> Middleware
    Middleware --> Services
```

Sources:
- packages/sdk/package.json
- packages/middleware/package.json

## Core Components

### initSDK

The `initSDK` function initializes the SDK with a configuration object that defines the modules to be used by the application. It creates the entry point that frontend applications use to communicate with backend services.

Example usage:

```typescript
import { initSDK, buildModule, middlewareModule } from "@vue-storefront/sdk";
import { Endpoints } from "@some-integration/api";

const sdk = initSDK({
  commerce: buildModule(middlewareModule<Endpoints>, {
    apiUrl: "http://localhost:8181/commerce",
  }),
});
```

Sources:
- docs/content/4.sdk/4.api/sdk.api.json

### buildModule

The `buildModule` function constructs modules with specific functionality. It takes a module initializer and options, returning an initialized module that can be extended with additional capabilities.

```mermaid
graph TD
    ModuleInit["Module Initializer"] --> BuildModule["buildModule()"]
    Options["Module Options"] --> BuildModule
    Extension["Extension (optional)"] --> BuildModule
    ExtOpts["Extension Options (optional)"] --> BuildModule
    
    BuildModule --> InitializedModule["Initialized Module"]
    InitializedModule --> ModuleMethods["Module Methods"]
    InitializedModule --> ExtendedMethods["Extended Methods"]
```

The function supports two primary signatures:

1. With mandatory options:
```typescript
buildModule<Module, Options>(
  module: ModuleInitializerWithMandatoryOptions<Module, Options>,
  moduleOptions: Options,
  extension?: ExtensionInitializer | Extension,
  extensionOptions?: ExtensionOptions
): Module & Extension;
```

2. With optional options:
```typescript
buildModule<Module, Options>(
  module: ModuleInitializer<Module, Options>,
  moduleOptions?: Options,
  extension?: ExtensionInitializer | Extension,
  extensionOptions?: ExtensionOptions
): Module & Extension;
```

Sources:
- docs/content/4.sdk/4.api/sdk.api.json

### middlewareModule

The `middlewareModule` is a specialized module that facilitates communication with the Alokai middleware. It handles HTTP requests and responses, error handling, and provides logging capabilities.

```mermaid
graph TD
    MwModule["middlewareModule<T>"] --> HTTPClient["HTTP Client"]
    MwModule --> ErrorHandler["Error Handler"]
    MwModule --> Logger["Logger"]
    
    HTTPClient --> Methods["HTTP Methods"]
    Methods --> GET["GET"]
    Methods --> POST["POST"]
    
    HTTPClient --> Features["Features"]
    Features --> Headers["Headers Management"]
    Features --> RequestBody["Request Body"]
    Features --> MultipartForm["Multipart/form-data"]
    
    ErrorHandler --> ProcessErrors["Process Errors"]
    ErrorHandler --> FormatErrors["Format Errors"]
    
    Logger --> LogRequests["Log Requests"]
    Logger --> LogResponses["Log Responses"]
    Logger --> LogErrors["Log Errors"]
```

#### Configuration Options

| Option | Type | Description |
|--------|------|-------------|
| apiUrl | string | URL of the middleware API endpoint |
| cdnCacheBustingId | string \| undefined | Identifier for CDN cache busting |
| defaultRequestConfig | RequestConfig \| undefined | Default configuration for all requests |
| methodsRequestConfig | Record<string, RequestConfig> \| undefined | Configuration for specific methods |
| logger | boolean \| LoggerOptions \| Logger \| undefined | Logger configuration |

Example configuration:

```typescript
const sdk = initSDK({
  commerce: buildModule(middlewareModule<CommerceEndpoints>, {
    apiUrl: "http://localhost:8181/commerce",
    cdnCacheBustingId: process.env.CDN_CACHE_BUSTING_ID,
    defaultRequestConfig: {
      headers: {
        "Cache-Control": "no-cache"
      }
    },
    methodsRequestConfig: {
      getProduct: {
        method: "GET",
        headers: {
          "Cache-Control": "max-age=3600"
        }
      }
    },
    logger: true
  }),
});
```

Sources:
- docs/content/4.sdk/5.reference/sdk-change-log.md (versions 1.4.0, 1.5.0, 2.0.0, 3.2.0)

### EventManager

The `EventManager` class provides event handling functionality within the SDK. It enables components to register event listeners, emit events, and remove listeners when they are no longer needed.

```mermaid
graph TD
    EventMgr["EventManager"] --> Register["register()"]
    EventMgr --> Emit["emit()"]
    EventMgr --> Remove["remove()"]
    
    Register --> EventListeners["Event Listeners"]
    Emit --> TriggerEvents["Trigger Events"]
    Remove --> CleanupListeners["Remove Listeners"]
```

The EventManager facilitates loose coupling between components and enables additional functionality like logging and debugging.

Sources:
- docs/content/4.sdk/4.api/sdk.api.json

## Request Flow

The following diagram illustrates how a request flows through the SDK components:

```mermaid
sequenceDiagram
    participant App as Frontend Application
    participant SDK as SDK Module
    participant Intercept as Interceptors
    participant HTTP as HTTP Client
    participant MW as Middleware
    participant Backend as Backend Service
    
    App->>SDK: call method(params)
    SDK->>Intercept: apply request interceptors
    Intercept->>SDK: modified request
    SDK->>HTTP: send HTTP request
    HTTP->>MW: forward to middleware
    MW->>Backend: call backend service
    Backend->>MW: return data
    MW->>HTTP: return response
    HTTP->>SDK: process response
    SDK->>Intercept: apply response interceptors
    Intercept->>SDK: modified response
    SDK->>App: return data
```

Sources:
- docs/content/4.sdk/5.reference/sdk-change-log.md

## HTTP Client and Request Handling

The SDK's HTTP client manages requests to the middleware layer. It supports:

- GET and POST methods
- Custom headers
- Request and response interceptors
- Method-specific configurations
- File uploads (via multipart/form-data)

### Request Configuration

Requests can be configured using the `RequestConfig` interface:

```typescript
interface RequestConfig {
  method?: "GET" | "POST";
  headers?: Record<string, string | string[]>;
  [key: string]: any;
}
```

### File Upload Support

Since version 3.4.0, the SDK supports multipart/form-data requests and automatically handles File and Blob objects in request parameters:

```typescript
await sdk.commerce.uploadFile(
  { file: new File(["content"], "test.txt", { type: "text/plain" }) },
  prepareConfig({
    headers: {
      "Content-Type": "multipart/form-data",
    },
  })
);
```

Sources:
- docs/content/4.sdk/5.reference/sdk-change-log.md (version 3.4.0)

## Error Handling

The SDK implements a structured error handling system using the `SdkHttpError` class and related utilities. Errors are caught, processed, and propagated so they can be handled appropriately by application code.

```mermaid
graph TD
    SDKError["SDK Error"] --> HTTPError["HTTP Errors"]
    SDKError --> JSONError["JSON Parsing Errors"]
    SDKError --> ConfigError["Configuration Errors"]
    
    HTTPError --> ClientErrors["4xx Client Errors"]
    HTTPError --> ServerErrors["5xx Server Errors"]
```

Sources:
- docs/content/4.sdk/4.api/sdk.api.json

## Logger Integration

In version 3.3.0, the SDK replaced the default console logger with the `@vue-storefront/logger` package. The logger can be configured in several ways:

1. Using a boolean flag:
```typescript
logger: true // Enable default logger
```

2. Using logger options:
```typescript
logger: {
  level: "debug",
  customLogger: myCustomLogger
}
```

3. Using an environment variable:
```
ALOKAI_SDK_DEBUG=true
```

Sources:
- docs/content/4.sdk/5.reference/sdk-change-log.md (versions 3.2.0, 3.3.0)

## Interceptors System

The SDK includes an interceptor system that allows modifying requests before they are sent and responses before they are returned to the application. Interceptors can be used for tasks such as:

- Adding authentication headers to requests
- Transforming request or response data
- Logging request and response details
- Implementing caching strategies

```mermaid
graph TD
    SDK["SDK Module"] --> BeforeRequest["Before Request Interceptors"]
    SDK --> AfterResponse["After Response Interceptors"]
    SDK --> AroundMethod["Around Method Interceptors"]
    
    BeforeRequest --> TransformRequest["Transform Request"]
    AfterResponse --> TransformResponse["Transform Response"]
    AroundMethod --> WrapMethod["Wrap Method Execution"]
```

Sources:
- docs/content/4.sdk/5.reference/sdk-change-log.md (version 1.2.0)

## Common Usage Patterns

### Basic SDK Initialization and Method Call

```typescript
import { initSDK, buildModule, middlewareModule } from "@vue-storefront/sdk";

const sdk = initSDK({
  commerce: buildModule(middlewareModule<CommerceEndpoints>, {
    apiUrl: "http://localhost:8181/commerce",
  }),
});

// Using the SDK
const product = await sdk.commerce.getProduct({ id: "1" });
```

### Using Method-Specific Configuration

```typescript
import { initSDK, buildModule, middlewareModule } from "@vue-storefront/sdk";

const sdk = initSDK({
  commerce: buildModule(middlewareModule<CommerceEndpoints>, {
    apiUrl: "http://localhost:8181/commerce",
    methodsRequestConfig: {
      getProduct: {
        method: "GET",
        headers: {
          "Cache-Control": "max-age=3600"
        }
      }
    }
  }),
});

// Using method with specific configuration
const product = await sdk.commerce.getProduct({ id: "1" });
```

### Adding Interceptors

```typescript
import { initSDK, buildModule, middlewareModule } from "@vue-storefront/sdk";

const sdk = initSDK({
  commerce: buildModule(middlewareModule<CommerceEndpoints>, {
    apiUrl: "http://localhost:8181/commerce",
  }),
});

// Add request interceptor
sdk.commerce.interceptors.beforeRequest.use((config) => {
  console.log('Request:', config);
  return config;
});

// Add response interceptor
sdk.commerce.interceptors.afterResponse.use((response) => {
  console.log('Response:', response);
  return response;
});
```

Sources:
- docs/content/4.sdk/5.reference/sdk-change-log.md

---

# Page: SDK Extension System

# SDK Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



The SDK Extension System provides a flexible way to extend and customize the functionality of SDK modules in the Vue Storefront (Alokai) framework without modifying their core code. This page documents how to create, use, and combine extensions to enhance SDK modules with additional capabilities.

## Overview of the Extension System

The SDK Extension System allows developers to add new methods, modify existing functionality, and access module configuration through a structured extension mechanism. Extensions can be created separately and then applied to modules during initialization, enabling a modular and maintainable approach to customization.

```mermaid
flowchart TD
    subgraph "SDK Architecture"
        SDK["SDK Initialization"]
        Module["SDK Module"]
        Extension["SDK Extension"]
        InterceptorSystem["Interceptor System"]
        
        SDK --> |"initSDK()"| Module
        Module --> |"buildModule()"| ExtendedModule["Extended Module"]
        Extension --> |"extends"| ExtendedModule
        InterceptorSystem --> |"augments"| ExtendedModule
    end
    
    User["Client Code"] --> |"uses"| ExtendedModule
```

Sources: [packages/sdk/CHANGELOG.md:183-187](), [packages/sdk/CHANGELOG.md:216-217]()

## Extension System Architecture

The SDK Extension System is built around a few key components that work together to provide a structured way to extend SDK modules.

```mermaid
classDiagram
    class Module {
        methods
        configuration
    }
    
    class Extension {
        extend()
        methods
    }
    
    class ExtensionInitializer {
        initialize(options)
    }
    
    class BuildModule {
        buildModule(module, moduleOptions, extension?, extensionOptions?)
    }
    
    BuildModule --> Module : initializes
    BuildModule --> Extension : applies
    Extension --> Module : extends
    ExtensionInitializer --> Extension : creates
```

The extension system integrates with the SDK's module system through the `buildModule` function, which accepts an optional extension parameter. When an extension is provided, it is applied to the module, resulting in an extended module that combines the original module's functionality with the extension's additions or modifications.

Sources: [packages/sdk/package.json:1-40](), [packages/sdk/CHANGELOG.md:214-217]()

## Creating Extensions

Extensions are objects that implement the `Extension` interface. To create an extension, you define an object with methods and possibly an `extend` property that specifies how to override existing module methods.

### Extension Structure

An extension typically consists of:
1. New methods to add to the module
2. An `extend` property to override existing module methods
3. (Optionally) Configuration needs for the extension

### Example Extension

Here's how you might structure a basic extension:

```typescript
// Basic extension structure
const myExtension = {
  // New methods to add to the module
  newMethod1: (param) => {
    // Implementation
  },
  newMethod2: () => {
    // Implementation
  },
  
  // Override existing module methods
  extend: {
    existingMethod: (originalMethod, ...args) => {
      // Custom logic before
      const result = originalMethod(...args);
      // Custom logic after
      return result;
    }
  }
};
```

You can also create extensions using an initializer function that accepts options:

```typescript
// Extension with initializer
const createMyExtension = (options) => ({
  newMethod: () => {
    // Use options
  },
  extend: {
    // Method overrides
  }
});
```

Sources: [packages/sdk/CHANGELOG.md:179-184](), [packages/sdk/CHANGELOG.md:216-217]()

## Using Extensions

Extensions are applied to modules using the `buildModule` function, which can accept a module, module options, an extension, and extension options.

### Basic Usage

```typescript
import { initSDK, buildModule } from '@vue-storefront/sdk';
import { myModule } from './my-module';
import { myExtension } from './my-extension';

const sdk = initSDK({
  module: buildModule(myModule, moduleOptions, myExtension, extensionOptions)
});
```

### Extension Options

Extensions can have their own configuration options, which are passed as the fourth argument to `buildModule`:

```typescript
const sdk = initSDK({
  module: buildModule(
    myModule, 
    { moduleOption1: 'value' }, 
    myExtension, 
    { extensionOption1: 'value' }
  )
});
```

Sources: [packages/sdk/CHANGELOG.md:188-193]()

## Extension Capabilities

The SDK Extension System provides several capabilities for extending and customizing modules.

### Adding New Methods

Extensions can add new methods to a module, which will be available on the extended module:

```typescript
const loggingExtension = {
  logEvent: (eventName, data) => {
    console.log(`Event: ${eventName}`, data);
  }
};

// After applying the extension, module.logEvent() will be available
```

### Overriding Existing Methods

Extensions can override existing module methods using the `extend` property:

```typescript
const cacheExtension = {
  extend: {
    // Override the getProduct method to add caching
    getProduct: (originalMethod, id, options) => {
      const cachedProduct = checkCache(id);
      if (cachedProduct) return cachedProduct;
      
      const product = originalMethod(id, options);
      addToCache(id, product);
      return product;
    }
  }
};
```

### Accessing Module Configuration

Extensions can access the module's configuration, allowing them to adapt their behavior based on how the module is configured:

```typescript
const analyticsExtension = {
  extend: {
    trackEvent: (originalMethod, event, data) => {
      // Access module configuration
      const { analyticsEnabled, analyticsEndpoint } = moduleContext.config;
      
      if (analyticsEnabled) {
        // Send to analytics service
        fetch(analyticsEndpoint, {
          method: 'POST',
          body: JSON.stringify({ event, data })
        });
      }
      
      return originalMethod(event, data);
    }
  }
};
```

Sources: [packages/sdk/CHANGELOG.md:216-217]()

## Extension and Interceptor System

The SDK Extension System works alongside the Interceptor System, but they serve different purposes:

```mermaid
flowchart TD
    subgraph "SDK Customization"
        direction LR
        Extensions["Extensions"]
        Interceptors["Interceptors"]
        Module["SDK Module"]
        
        Extensions --> |"Add/override methods"| Module
        Interceptors --> |"Pre/post processing"| Module
    end
    
    subgraph "Differences"
        ExtScope["Extensions: Permanent method augmentation"]
        IntScope["Interceptors: Runtime request/response modification"]
    end
```

- **Extensions** permanently modify the module's API by adding or overriding methods
- **Interceptors** provide hooks for pre/post-processing of method calls without changing the module's API

You can use both systems together for comprehensive customization:
- Use extensions to add new capabilities or override existing ones
- Use interceptors to add cross-cutting concerns like logging, caching, or error handling

Sources: [packages/sdk/CHANGELOG.md:234-237]()

## Advanced Extension Patterns

### Chaining Extensions

Multiple extensions can be applied to a module by chaining them:

```typescript
// First create the module with one extension
const moduleWithExtension1 = buildModule(myModule, moduleOptions, extension1);

// Then apply another extension to the already extended module
const fullyExtendedModule = buildModule(moduleWithExtension1, {}, extension2);
```

### Composition of Extensions

You can compose extensions to create more complex extensions:

```typescript
// Compose multiple extensions into one
const composedExtension = {
  ...loggingExtension,
  ...cacheExtension,
  extend: {
    ...loggingExtension.extend,
    ...cacheExtension.extend,
    // Additional overrides specific to the composed extension
  }
};
```

### Extension Factories

For more flexibility, you can create extension factories that generate extensions based on options:

```typescript
// Extension factory
const createAuthExtension = (options = {}) => ({
  getCurrentUser: () => {
    // Implementation using options
  },
  extend: {
    makeRequest: (originalMethod, ...args) => {
      // Add authentication headers based on options
      const headers = { Authorization: `Bearer ${options.token}` };
      return originalMethod(...args, { headers });
    }
  }
});

// Create extension with specific options
const authExtension = createAuthExtension({ token: 'user-token' });
```

Sources: [packages/sdk/CHANGELOG.md:188-192]()

## Best Practices

### When to Use Extensions

- **Use extensions** when you need to:
  - Add new functionality to an existing module
  - Override or modify how existing methods work
  - Share common functionality across multiple SDK instances

- **Consider alternatives** when:
  - You only need to modify specific requests (use interceptors instead)
  - Your changes are temporary or conditional (use interceptors)
  - You need to create completely new functionality (create a new module)

### Extension Design Guidelines

1. **Keep extensions focused** - Each extension should have a single responsibility
2. **Make extensions composable** - Extensions should work well with other extensions
3. **Preserve method signatures** - When overriding methods, maintain the same parameters and return types
4. **Document extension points** - Clearly document what your extension modifies
5. **Handle errors gracefully** - Extensions should not break the underlying module functionality

### Testing Extensions

Test extensions both in isolation and when applied to modules:

```typescript
// Test extension in isolation
test('analyticExtension tracks events', () => {
  const mockTrackMethod = jest.fn();
  const result = analyticsExtension.extend.trackEvent(mockTrackMethod, 'click', { button: 'submit' });
  // Assertions
});

// Test extended module
test('module with extension works correctly', () => {
  const extendedModule = buildModule(myModule, moduleOptions, analyticsExtension);
  const result = extendedModule.someMethod();
  // Assertions
});
```

Sources: [packages/sdk/CHANGELOG.md:222-224]()

## Use Cases

### Middleware Integration Extensions

One common use case is extending the `middlewareModule` to customize how it interacts with the middleware:

```typescript
// Extend the middleware module with custom error handling
const errorHandlingExtension = {
  extend: {
    request: (originalRequest, endpoint, data, config) => {
      try {
        return originalRequest(endpoint, data, config);
      } catch (error) {
        // Custom error handling
        console.error('Request failed:', error);
        notifyUser('An error occurred');
        throw error;
      }
    }
  }
};

// Apply the extension
const commerceModule = buildModule(
  middlewareModule<CommerceEndpoints>,
  { apiUrl: '/api/commerce' },
  errorHandlingExtension
);
```

### Feature Flag Extensions

Extensions can be used to implement feature flags by conditionally enabling or disabling functionality:

```typescript
// Feature flag extension
const createFeatureFlagExtension = (flags) => ({
  isFeatureEnabled: (featureName) => !!flags[featureName],
  extend: {
    // Conditionally enable methods based on feature flags
    newExperimentalMethod: (originalMethod, ...args) => {
      if (flags.experimentalFeatures) {
        return originalMethod(...args);
      }
      throw new Error('Experimental feature not enabled');
    }
  }
});
```

Sources: [packages/sdk/CHANGELOG.md:61-73]()

## Relationship with Middleware Extensions

It's important to distinguish between SDK Extensions and Middleware Extensions, which are separate systems:

```mermaid
flowchart TD
    subgraph "Client Side"
        SDK["SDK"]
        SDKModule["SDK Module"]
        SDKExtension["SDK Extension"]
        
        SDK --> SDKModule
        SDKExtension --> SDKModule
    end
    
    subgraph "Server Side"
        Middleware["Middleware"]
        MiddlewareIntegration["Middleware Integration"]
        MiddlewareExtension["Middleware Extension"]
        
        Middleware --> MiddlewareIntegration
        MiddlewareExtension --> MiddlewareIntegration
    end
    
    SDKModule --> |"communicates with"| Middleware
```

- **SDK Extensions** extend client-side SDK modules
- **Middleware Extensions** extend server-side middleware integrations
- They work at different levels of the architecture but can complement each other

For information about Middleware Extensions, see [Middleware Extension System](#6.2).

Sources: [packages/middleware/CHANGELOG.md:142-164](), [packages/middleware/CHANGELOG.md:175-196]()

## Summary

The SDK Extension System provides a powerful way to customize and extend SDK modules without modifying their core code. By creating extensions, you can add new methods, override existing ones, and modify behavior to suit your specific requirements. 

When combined with the Interceptor System, extensions offer a comprehensive approach to customizing the SDK while maintaining code organization and separation of concerns.

Sources: [packages/sdk/CHANGELOG.md:216-217](), [packages/sdk/CHANGELOG.md:234-237](), [packages/sdk/package.json:1-40]()

---

# Page: Middleware Deep Dive

# Middleware Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



The Middleware is a core component in the Alokai (formerly Vue Storefront) architecture, serving as the bridge between client-side applications and backend services. It handles request routing, error management, request/response transformation, and integration with various e-commerce platforms and other APIs.

This document provides a detailed exploration of the Middleware's architecture, features, extension system, and best practices. For information about the SDK that communicates with the Middleware, see [SDK Deep Dive](#5).

## 1. Architecture Overview

At its core, the Middleware is a server-side application that mediates between frontend applications and backend systems, providing a standardized way to access various backend services.

```mermaid
graph TD
    Client["Client Browser"] --> |"API Request"| SDK["SDK middlewareModule"]
    SDK --> |"HTTP Request"| Middleware["Middleware Server (createServer)"]
    
    subgraph "Middleware Components"
        Middleware --> Router["Request Router"]
        Router --> Extensions["Extension System"]
        Router --> ApiClients["API Clients"]
        
        Extensions --> Hooks["Middleware Hooks"]
        Extensions --> ExtendedApi["Extended API Methods"]
        
        ApiClients --> Integration1["Integration 1"]
        ApiClients --> Integration2["Integration 2"]
        ApiClients --> IntegrationN["Integration N"]
    end
    
    Integration1 --> |"API Calls"| Backend1["Backend Service 1"]
    Integration2 --> |"API Calls"| Backend2["Backend Service 2"]
    IntegrationN --> |"API Calls"| BackendN["Backend Service N"]
```

Sources: [packages/middleware/package.json](), [docs/content/3.middleware/4.reference/change-log.md]()

### 1.1 Request Flow

The request flow through the Middleware involves several stages, with extension hooks at strategic points to allow for customization:

```mermaid
sequenceDiagram
    participant Client as Client
    participant SDK as SDK middlewareModule
    participant Middleware as Middleware Server
    participant Extensions as Extension System
    participant ApiClient as API Client
    participant Backend as Backend Service
    
    Client->>SDK: Method call (e.g., getProduct)
    SDK->>Middleware: HTTP Request to integration endpoint
    Note over Middleware,Extensions: Configuration Phase
    Middleware->>Extensions: beforeCreate hook
    Extensions->>Middleware: Modified configuration
    Middleware->>ApiClient: Create API client
    Middleware->>Extensions: afterCreate hook
    Extensions->>Middleware: Modified configuration
    
    Note over Middleware,Extensions: Request Phase
    Middleware->>Extensions: beforeCall hook
    Extensions->>Middleware: Modified request args
    Middleware->>ApiClient: Call API method
    ApiClient->>Backend: Backend API request
    Backend->>ApiClient: Backend response
    
    Note over Middleware,Extensions: Response Phase
    ApiClient->>Middleware: Process response
    Middleware->>Extensions: afterCall hook
    Extensions->>Middleware: Modified response
    Middleware->>SDK: HTTP Response
    SDK->>Client: Return result
```

Sources: [docs/content/3.middleware/4.reference/change-log.md]()

## 2. Core Components

### 2.1 Server Creation

The Middleware server is created using the `createServer` function, which initializes an Express server with various middleware configurations:

```typescript
import { createServer } from '@vue-storefront/middleware';
import config from './middleware.config';

async function runApp() {
  const app = await createServer(config, {
    cors: {
      origin: ['http://localhost:3000', 'http://localhost:4000'],
      credentials: true
    },
    bodyParser: {
      limit: '50mb'
    },
    cookieParser: {
      secret: 'your-secret'
    },
    readinessProbes: [] // For Kubernetes readiness checks
  });
  
  app.listen(4000, () => {
    console.log('Middleware running on port 4000');
  });
}

runApp();
```

The `createServer` function returns a Node.js HTTP `Server` instance that can be started with the `listen` method.

Sources: [docs/content/3.middleware/4.reference/change-log.md:100-130]()

### 2.2 API Client Factory

The `apiClientFactory` creates API clients for integrations, which handle the actual communication with backend services:

```typescript
import { apiClientFactory } from '@vue-storefront/middleware';

const { createApiClient } = apiClientFactory({
  // Initialize the client
  onCreate: async (config) => {
    const client = createBackendClient(config);
    return {
      config,
      client
    };
  },
  
  // Define API methods
  api: {
    getProduct: (context, params) => {
      return context.client.products.get(params.id);
    },
    createOrder: (context, params) => {
      return context.client.orders.create(params.order);
    }
  }
});

export { createApiClient };
```

The API methods defined here will be exposed as endpoints by the Middleware.

Sources: [docs/content/3.middleware/4.reference/change-log.md:200-231]()

### 2.3 Error Handling

The Middleware provides a default error handler that can be customized for each integration:

```typescript
import { defaultErrorHandler } from '@vue-storefront/middleware';
import type { Integration } from '@vue-storefront/middleware';

export const config = {
  integrations: {
    commerce: {
      location: '@my/commerce-api/server',
      configuration: {
        // Integration config
      },
      errorHandler: (error, req, res) => {
        // Custom error handling logic
        console.error('Commerce integration error:', error);
        
        // Then delegate to the default handler
        defaultErrorHandler(error, req, res);
      }
    } satisfies Integration
  }
};
```

The error handler processes exceptions thrown by API methods and returns appropriate HTTP responses.

Sources: [docs/content/3.middleware/4.reference/change-log.md:30-49]()

### 2.4 Logging

The Middleware includes a comprehensive logging system accessible throughout the application:

```typescript
// In API methods
export const getProduct = (context) => {
  const { logger, req } = context;
  
  logger.info('Fetching product', {
    productId: req.params.id
  });
  
  // Method implementation...
};

// In extensions
const myExtension = {
  // ...
  extendApp: async ({ app, logger }) => {
    logger.info('Initializing extension');
    // Extension implementation...
  }
};
```

The logger provides different verbosity levels and structured logging capabilities.

Sources: [docs/content/3.middleware/4.reference/change-log.md:91-92]()

## 3. Extension System

The Middleware extension system allows adding functionality without modifying core code.

### 3.1 Extension Architecture

```mermaid
graph TD
    Extension["Middleware Extension"] --> |"Contains"| Hooks["Hooks"]
    Extension --> |"May contain"| ExtendApiMethods["extendApiMethods"]
    Extension --> |"May contain"| ExtendApp["extendApp"]
    
    Hooks --> BeforeCreate["beforeCreate"]
    Hooks --> AfterCreate["afterCreate"]
    Hooks --> BeforeCall["beforeCall"]
    Hooks --> AfterCall["afterCall"]
    
    ExtendApiMethods --> |"Type"| ObjectMethods["Object with methods"]
    ExtendApiMethods --> |"Or"| FactoryFunction["Factory function"]
    
    ExtendApp --> |"Modifies"| ExpressApp["Express Application"]
    
    Extension --> |"Has"| Name["name property"]
    Extension --> |"Optional"| IsNamespaced["isNamespaced property"]
```

Sources: [docs/content/3.middleware/4.reference/change-log.md:140-164]()

### 3.2 Extension Hooks

Extensions can implement hooks to intercept and modify requests at various stages:

| Hook | Called | Purpose | Parameters |
|------|--------|---------|------------|
| `beforeCreate` | Before creating API client | Modify configuration | `{ configuration }` |
| `afterCreate` | After creating API client | Additional setup | `{ configuration }` |
| `beforeCall` | Before calling API method | Modify request arguments | `{ args }` |
| `afterCall` | After calling API method | Modify response | `{ response, args }` |

All hooks can be asynchronous, allowing for complex operations like fetching external data.

Sources: [docs/content/3.middleware/4.reference/change-log.md:200-215]()

### 3.3 Creating Extensions

A complete extension example:

```typescript
const myExtension = {
  // Extension name
  name: 'my-extension',
  
  // Whether endpoints should be namespaced
  isNamespaced: true, // Creates /integration/my-extension/method instead of /integration/method
  
  // Extension hooks
  hooks: (req) => ({
    beforeCreate: async ({ configuration }) => {
      // Modify configuration before API client creation
      return {
        ...configuration,
        customHeader: req.headers['x-custom-header']
      };
    },
    
    afterCreate: async ({ configuration }) => {
      // Actions after API client creation
      return configuration;
    },
    
    beforeCall: async ({ args }) => {
      // Modify arguments before API method call
      return {
        ...args,
        timestamp: Date.now()
      };
    },
    
    afterCall: async ({ response }) => {
      // Modify response before returning to client
      return {
        ...response,
        processed: true
      };
    }
  }),
  
  // Add new API methods
  extendApiMethods: {
    // Simple method
    myMethod: async (context, params) => {
      return { result: 'Success', params };
    },
    
    // Method accessing other API methods
    complexMethod: async (context, params) => {
      // Call base API method
      const baseResult = await context.api.getProduct(params);
      
      // Call method from another extension
      const extResult = await context.extendedApi.otherExtension.someMethod(params);
      
      return { baseResult, extResult };
    }
  },
  
  // Or use a factory function for methods
  extendApiMethods: ({ config }) => ({
    configAwareMethod: async (context, params) => {
      return { 
        result: 'Success', 
        usingConfig: config.someValue 
      };
    }
  }),
  
  // Extend Express app
  extendApp: async ({ app, configuration, logger }) => {
    // Add custom routes or middleware
    app.get('/my-extension/status', (req, res) => {
      logger.info('Status endpoint called');
      res.json({ status: 'active' });
    });
  }
};
```

Sources: [docs/content/3.middleware/4.reference/change-log.md:140-196]()

### 3.4 Using Extensions

Extensions are registered in the middleware configuration:

```typescript
// middleware.config.js
import myExtension from './extensions/my-extension';

export default {
  integrations: {
    commerce: {
      location: '@my/commerce-api/server',
      configuration: {
        // Integration config
      },
      extensions: (predefinedExtensions) => [
        ...predefinedExtensions,
        myExtension
      ]
    }
  }
};
```

Sources: [docs/content/3.middleware/4.reference/change-log.md:297-300]()

## 4. Multistore Extension

The Multistore extension is a powerful built-in extension that enables handling multiple store configurations based on request domains.

### 4.1 Architecture

```mermaid
graph TD
    Request["Incoming Request"] --> |"Contains domain"| MultistoreExtension["Multistore Extension"]
    MultistoreExtension --> |"Uses"| BeforeCreateHook["beforeCreate Hook"]
    
    BeforeCreateHook --> |"Extracts domain from"| Request
    BeforeCreateHook --> |"Checks cache using"| CacheManager["Cache Manager"]
    
    CacheManager --> |"If not in cache"| FetchConfig["fetchConfiguration()"]
    FetchConfig --> |"Gets config from"| ExternalSource["External Source"]
    
    CacheManager --> |"If in cache"| CachedConfig["Cached Configuration"]
    
    FetchConfig --> |"Provides"| StoreConfig["Store Configuration"]
    CachedConfig --> |"Provides"| StoreConfig
    
    StoreConfig --> |"Merged with"| BaseConfig["Base Configuration"]
    
    MergeConfig["mergeConfigurations()"] --> |"Combines"| BaseConfig
    MergeConfig --> |"With"| StoreConfig
    
    MergeConfig --> |"Produces"| FinalConfig["Final Configuration"]
    FinalConfig --> |"Used by"| Integration["Integration API Client"]
```

Sources: [docs/content/3.middleware/4.reference/multistore/change-log.md:1-112](), [docs/content/3.middleware/3.api/multistore.api.json:1-696]()

### 4.2 Creating a Multistore Extension

```typescript
import { createMultistoreExtension } from '@vue-storefront/multistore';

const multistoreExtension = createMultistoreExtension({
  // Fetch store configurations based on domain
  fetchConfiguration: async ({ domain }) => {
    // Example: Fetch from API or database
    const configs = await fetchConfigurationsFromApi(domain);
    return configs; // Returns Record<string, StoreConfig>
  },
  
  // Merge base configuration with store-specific configuration
  mergeConfigurations: ({ baseConfig, storeConfig }) => {
    return {
      ...baseConfig,
      ...storeConfig,
      // Custom merging logic for nested objects if needed
    };
  },
  
  // Create cache manager for configurations
  cacheManagerFactory: () => ({
    get: async (key) => {
      // Get from cache storage
      return cacheStorage.get(key);
    },
    set: async (key, value) => {
      // Store in cache storage
      return cacheStorage.set(key, value, { ttl: 3600 });
    }
  })
});

// Use in middleware.config.js
export default {
  integrations: {
    commerce: {
      // ...
      extensions: (predefinedExtensions) => [
        ...predefinedExtensions,
        multistoreExtension
      ]
    }
  }
};
```

Sources: [docs/content/3.middleware/4.reference/multistore/change-log.md:17-38](), [packages/multistore/package.json:1-29]()

## 5. Advanced Features

### 5.1 File Uploads

The Middleware supports file uploads with the `multipart/form-data` content type:

```typescript
// Middleware endpoint that handles file uploads
export const uploadFile = (context) => {
  const { files } = context.req;
  
  // Access uploaded files
  const uploadedImage = files.image[0];
  
  // Process the file...
  
  return Promise.resolve({
    status: 200,
    message: 'File uploaded successfully',
    filename: uploadedImage.originalname
  });
};
```

The files are available in the `req.files` object, with each field containing an array of files.

Sources: [docs/content/3.middleware/4.reference/change-log.md:55-70]()

### 5.2 Readiness Probes for Kubernetes

The Middleware provides a `/readyz` endpoint for Kubernetes readiness probes:

```typescript
import { createServer } from '@vue-storefront/middleware';
import config from './middleware.config';

async function runApp() {
  const app = await createServer(config, {
    // Array of async functions that should resolve to true when ready
    readinessProbes: [
      async () => {
        // Check database connection
        return await isDatabaseConnected();
      },
      async () => {
        // Check external service availability
        return await isExternalServiceAvailable();
      }
    ]
  });
  
  app.listen(4000);
}
```

The `/readyz` endpoint returns HTTP 200 when all probes pass, or HTTP 503 if any fail.

Sources: [docs/content/3.middleware/4.reference/change-log.md:117-129]()

### 5.3 Cross-Integration Orchestration

The Middleware allows accessing other integrations from within an API method:

```typescript
export const orchestratedMethod = async (context) => {
  const { getApiClient } = context;
  
  // Get other integration client
  const paymentClient = getApiClient('payment');
  const catalogClient = getApiClient('catalog');
  
  // Use multiple integrations together
  const product = await catalogClient.api.getProduct({ id: '123' });
  const paymentMethods = await paymentClient.api.getAvailableMethods({ 
    country: product.country 
  });
  
  return {
    product,
    paymentMethods
  };
};
```

This enables building complex endpoints that orchestrate multiple backend services.

Sources: [docs/content/3.middleware/4.reference/change-log.md:336-343]()

## 6. Best Practices

### 6.1 Error Handling

Implement proper error handling to ensure robust middleware operation:

```typescript
// Example of proper error handling in an API method
export const getProduct = async (context) => {
  const { client, req, logger } = context;
  
  try {
    const productId = req.params.id;
    logger.info('Fetching product', { productId });
    
    const product = await client.products.get(productId);
    
    if (!product) {
      return {
        status: 404,
        message: `Product with ID ${productId} not found`
      };
    }
    
    return {
      status: 200,
      data: product
    };
  } catch (error) {
    logger.error('Error fetching product', { 
      error: error.message,
      stack: error.stack
    });
    
    // Let the error handler handle it
    throw error;
  }
};
```

Use custom error handlers for specialized error processing in different integrations.

Sources: [docs/content/3.middleware/4.reference/change-log.md:30-49](), [docs/content/3.middleware/4.reference/change-log.md:237-240]()

### 6.2 Performance Optimization

Optimize middleware performance with these techniques:

1. **Use caching** for frequently accessed data:
   ```typescript
   // Example cache implementation for the multistore extension
   cacheManagerFactory: () => {
     const cache = new Map();
     return {
       get: async (key) => cache.get(key),
       set: async (key, value) => {
         cache.set(key, value);
         return true;
       }
     };
   }
   ```

2. **Implement efficient error handling** to avoid performance bottlenecks.

3. **Use asynchronous hooks and API methods** for non-blocking operations.

4. **Leverage the extension system** for cross-cutting concerns like caching and logging.

Sources: [docs/content/3.middleware/4.reference/multistore/change-log.md:17-38]()

### 6.3 Extension Design

Follow these guidelines when designing extensions:

1. **Use namespaced extensions** to prevent endpoint conflicts:
   ```typescript
   const myExtension = {
     name: 'my-extension',
     isNamespaced: true, // Recommended
     // ...
   };
   ```

2. **Keep extensions focused** on specific functionality:
   ```typescript
   // Good: Focused extension
   const cacheExtension = {
     name: 'cache',
     hooks: () => ({
       beforeCall: async ({ args }) => {
         // Check cache before making API call
         return args;
       },
       afterCall: async ({ response }) => {
         // Cache response for future requests
         return response;
       }
     })
   };
   
   // Avoid: Overly complex extensions with multiple responsibilities
   ```

3. **Use the logger** for debugging and monitoring:
   ```typescript
   hooks: () => ({
     beforeCall: async ({ args }) => {
       logger.debug('Before call hook', { args });
       return args;
     }
   })
   ```

Sources: [docs/content/3.middleware/4.reference/change-log.md:297-300]()

## 7. Conclusion

The Middleware is a powerful component in the Alokai architecture, providing a flexible and extensible bridge between frontend applications and backend services. Its extension system, hook-based architecture, and integration capabilities make it highly adaptable to various e-commerce scenarios.

Key features include:
- A flexible extension system for customizing behavior
- Support for multiple backend integrations
- Multistore capabilities for handling multiple store configurations
- File upload handling
- Comprehensive error handling and logging
- Kubernetes readiness probes

By understanding and leveraging these capabilities, developers can create robust and scalable e-commerce applications with Alokai.

Sources: [packages/middleware/package.json:1-46](), [docs/content/3.middleware/4.reference/change-log.md:1-406]()

---

# Page: Middleware Core Components

# Middleware Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



The Middleware layer in Vue Storefront (Alokai) provides a server-side bridge between the frontend SDK and backend integrations. It creates a unified API gateway that processes requests from the frontend, applies extensions, and communicates with various eCommerce platforms and services through integration adapters.

This page documents the essential building blocks that make up the middleware architecture. For information about extending these components, see [Middleware Extension System](#6.2).

## Core Components Architecture

The following diagram illustrates the primary components of the Middleware and their relationships:

```mermaid
graph TD
    subgraph "Middleware Core Components"
        createServer["createServer()"] --> Server["HTTP Server"]
        Server --> Express["Express Application"]
        Express --> ApiRoutes["/{integration}/{method} Routes"]
        Express --> ReadyzRoute["/readyz Endpoint"]
        Express --> Middlewares["Express Middlewares"]
        
        Middlewares --> BodyParser["Body Parser"]
        Middlewares --> CookieParser["Cookie Parser"]
        Middlewares --> CORS["CORS Handler"]
        Middlewares --> FileUpload["File Upload Handler"]
        
        ApiRoutes --> ApiClientFactory["ApiClientFactory"]
        ApiClientFactory --> ApiClient["ApiClient Interface"]
        
        ApiClient --> ErrorHandler["defaultErrorHandler()"]
        ApiClient --> ApiMethods["API Methods"]
        ApiClient --> HooksSystem["Hooks System"]
    end
```

Sources:
- [packages/middleware/package.json:22-32]()
- [docs/content/3.middleware/4.reference/change-log.md:250-269]()

## createServer Function

The `createServer` function is the entry point for initializing the middleware server. It sets up an Express application with necessary middleware and routes.

### Signature and Configuration

```typescript
function createServer(
  config: MiddlewareConfig,
  options?: CreateServerOptions
): Promise<Server>
```

Since version 5.0.0, `createServer` returns a Node.js HTTP `Server` object rather than an Express application directly.

### Configuration Options

| Option | Type | Description |
|--------|------|-------------|
| `cors` | CorsOptions | CORS middleware configuration |
| `bodyParser` | BodyParserOptions | Body parser middleware configuration |
| `cookieParser` | CookieParserOptions | Cookie parser middleware configuration |
| `readinessProbes` | ReadinessProbe[] | Functions that check if the service is ready |

Sources:
- [docs/content/3.middleware/4.reference/change-log.md:99-129]()
- [docs/content/3.middleware/4.reference/change-log.md:250-269]()

## ApiClientFactory

The `ApiClientFactory` creates API clients that handle communication with backend services. It provides a standardized way to define API methods and process requests.

### Structure and Operation

```mermaid
classDiagram
    class ApiClientFactoryParams {
        +onCreate(config): Promise~{client, config}~
        +api: Record~string, Function~
    }
    
    class ApiClientFactoryReturn {
        +createApiClient(config): ApiClient
    }
    
    class ApiClient {
        +api: Record~string, Function~
        +client: any
        +settings: {integrationName: string, ...}
    }
    
    ApiClientFactoryParams --> ApiClientFactoryReturn: apiClientFactory()
    ApiClientFactoryReturn --> ApiClient: createApiClient()
```

### API Method Structure

API methods follow a standard signature:

```typescript
function apiMethod(context, ...args) {
  // context contains client, config, req, res, and logger
  return Promise.resolve(result);
}
```

Since version 3.3.0, API methods can be provided as a factory function:

```typescript
const api = ({ config }) => ({
  getProduct: (context, id) => {
    // Implementation using config
    return Promise.resolve(product);
  }
});
```

Sources:
- [docs/content/3.middleware/3.api/middleware.api.json:552-708]()
- [docs/content/3.middleware/4.reference/change-log.md:372-373]()

## Default Error Handler

The `defaultErrorHandler` function standardizes error handling for API method calls. It extracts status codes from errors and formats responses appropriately.

### Error Handling Flow

```mermaid
flowchart TD
    Error["Error Occurs"] --> IsAxios{"Is Axios Error?"}
    
    IsAxios -- "Yes" --> GetStatus["Get Status from Axios Error"]
    IsAxios -- "No" --> CheckStatus{"Has status property?"}
    
    CheckStatus -- "Yes" --> UseStatus["Use Error.status"]
    CheckStatus -- "No" --> Default["Use 500 Status"]
    
    GetStatus --> Format["Format Error Response"]
    UseStatus --> Format
    Default --> Format
    
    Format --> Send["Send Response"]
```

Since version 5.3.0, the `defaultErrorHandler` is exported from the package, enabling integrations to use it in custom error handlers:

```typescript
import { defaultErrorHandler } from "@vue-storefront/middleware";

export const config = {
  integrations: {
    commerce: {
      errorHandler: (error, req, res) => {
        // Custom pre-processing
        defaultErrorHandler(error, req, res);
      }
    }
  }
};
```

Sources:
- [docs/content/3.middleware/4.reference/change-log.md:30-49]()
- [docs/content/3.middleware/4.reference/change-log.md:235-240]()

## Readiness Probe System

The `/readyz` endpoint provides health checking for Kubernetes readiness probes. When called, it runs all configured readiness probes and returns a combined status.

### Probe Structure

```mermaid
classDiagram
    class ReadinessProbe {
        <<function>>
        +execute(): Promise~ProbeResult~
    }
    
    class ProbeResult {
        +name: string
        +status: "ok" | "error"
        +message?: string
    }
    
    class ReadyzResponse {
        +status: "ok" | "error"
        +probes: ProbeResult[]
    }
    
    ReadinessProbe --> ProbeResult: returns
    ProbeResult --> ReadyzResponse: collected in
```

The endpoint returns HTTP 200 if all probes pass, or HTTP 503 if any probe fails.

Sources:
- [docs/content/3.middleware/4.reference/change-log.md:117-129]()

## File Upload Handler

Added in version 5.2.0, this component processes `multipart/form-data` requests and makes uploaded files available in the `req.files` object.

### Upload Processing Flow

```mermaid
flowchart TD
    Request["HTTP Request"] --> CheckContentType{"Content-Type: multipart/form-data?"}
    
    CheckContentType -- "Yes" --> ParseMultipart["Parse Multipart Data"]
    CheckContentType -- "No" --> SkipParsing["Skip Parsing"]
    
    ParseMultipart --> StoreFiles["Store Files in req.files"]
    StoreFiles --> ApiMethod["Call API Method"]
    SkipParsing --> ApiMethod
    
    ApiMethod --> Response["HTTP Response"]
```

Example API method handling file uploads:

```typescript
export const upload = (context) => {
  const { files } = context.req;
  // Process files
  return Promise.resolve({
    status: 200,
    message: "ok"
  });
};
```

Sources:
- [docs/content/3.middleware/4.reference/change-log.md:53-73]()
- [docs/content/3.middleware/3.api/middleware.api.json:436-484]()

## Logger System

The middleware provides a centralized logger instance that's accessible throughout the application. Added in version 5.1.0, it enables consistent logging across extensions, integrations, and API methods.

### Logger Interface

```mermaid
classDiagram
    class LoggerInterface {
        +debug(message: string, ...args: any[]): void
        +info(message: string, ...args: any[]): void
        +warn(message: string, ...args: any[]): void
        +error(message: string, ...args: any[]): void
    }
    
    class AlokaiContainer {
        +logger: LoggerInterface
    }
    
    class ApiMethod {
        <<function>>
        +execute(context): Promise~any~
    }
    
    AlokaiContainer --> LoggerInterface: contains
    ApiMethod --> LoggerInterface: "context.logger"
```

Sources:
- [docs/content/3.middleware/4.reference/change-log.md:91]()
- [docs/content/3.middleware/3.api/middleware.api.json:359-391]()
- [docs/content/3.middleware/3.api/middleware.api.json:487-524]()

## Request Processing Flow

This sequence diagram illustrates the complete flow of a request through the middleware core components:

```mermaid
sequenceDiagram
    participant Client as "SDK Client"
    participant Server as "HTTP Server"
    participant Express as "Express App"
    participant ApiRoute as "API Route Handler"
    participant Factory as "ApiClientFactory"
    participant ApiClient as "API Client"
    participant ErrorHandler as "Error Handler"
    participant Integration as "Backend Integration"
    
    Client->>Server: HTTP Request
    Server->>Express: Process Request
    Express->>ApiRoute: Route to /{integration}/{method}
    
    ApiRoute->>Factory: Get API Client for Integration
    Factory->>ApiClient: Create API Client
    
    ApiRoute->>ApiClient: Call API Method
    
    alt Successful API Call
        ApiClient->>Integration: Forward to Backend
        Integration->>ApiClient: Backend Response
        ApiClient->>ApiRoute: Method Response
        ApiRoute->>Express: Format Response
        Express->>Server: Process Response
        Server->>Client: HTTP Response
    else Error in API Call
        ApiClient->>ErrorHandler: Handle Error
        ErrorHandler->>ApiRoute: Error Response
        ApiRoute->>Express: Format Error Response
        Express->>Server: Process Response
        Server->>Client: HTTP Error Response
    end
```

Sources:
- [docs/content/3.middleware/4.reference/change-log.md:180-231]()

## Middleware in System Architecture

The following diagram shows how middleware core components connect to the larger Vue Storefront (Alokai) architecture:

```mermaid
graph TD
    subgraph "Frontend Layer"
        Browser["Browser"] --> SDK["SDK Client"]
        SDK --> middlewareModule["middlewareModule"]
    end
    
    subgraph "Middleware Layer"
        middlewareModule --> Server["HTTP Server (createServer)"]
        
        Server --> Express["Express Application"]
        Express --> ApiRoutes["API Routes"]
        Express --> ReadyzRoute["/readyz"]
        
        ApiRoutes --> ApiClientFactory["ApiClientFactory"]
        ApiClientFactory --> ApiClient["ApiClient"]
        
        ApiClient --> ErrorHandler["defaultErrorHandler"]
        
        Express --> Extensions["Extensions System"]
        Extensions --> Multistore["Multistore Extension"]
    end
    
    subgraph "Backend Layer"
        ApiClient --> Integrations["Backend Integrations"]
        Integrations --> eCommerce["eCommerce Platform APIs"]
        Integrations --> OtherAPIs["Other External APIs"]
    end
```

Sources:
- [packages/sdk/package.json:22-24]()
- [packages/middleware/package.json:22-32]()
- [packages/multistore/package.json:22-24]()

## Core Component Interactions

When working together, these components create a robust server-side application that:

1. Receives requests from the SDK via the `middlewareModule`
2. Routes the requests to the appropriate integration and method
3. Creates or retrieves an API client for the integration
4. Applies any extensions and hooks
5. Calls the appropriate API method
6. Handles errors and formats responses
7. Returns the result to the SDK client

This standardized approach ensures consistent behavior across different integrations while allowing for customization through the extension system.

Sources:
- [docs/content/3.middleware/4.reference/change-log.md]()
- [docs/content/3.middleware/3.api/middleware.api.json]()

---

# Page: Middleware Extension System

# Middleware Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



## Introduction

The Middleware Extension System in Alokai (Vue Storefront) provides a powerful way to enhance, modify, or extend the middleware functionality without changing its core code. This system allows developers to intercept requests and responses, add new API methods, and extend the Express application with additional routes or middleware components.

For information about multistore-specific extensions, see [Multistore Extension](#6.3).

Sources: packages/middleware/package.json, packages/middleware/CHANGELOG.md

## Extension System Architecture

The middleware extension system is designed to integrate seamlessly into the middleware's request processing flow. Extensions can be registered with specific integrations and hook into various lifecycle points to modify behavior.

```mermaid
graph TD
    Client["Client Browser"] --> SDK["Alokai SDK"]
    SDK --> Middleware["Alokai Middleware"]
    
    subgraph "Middleware Extension System"
        Middleware --> ExtRegistry["ApiClientExtension Registry"]
        ExtRegistry --> HookSystem["Hook System"]
        ExtRegistry --> ApiMethodExt["API Method Extensions"]
        ExtRegistry --> AppExt["Express App Extensions"]
        
        HookSystem --> BeforeCreate["beforeCreate"]
        HookSystem --> AfterCreate["afterCreate"]
        HookSystem --> BeforeCall["beforeCall"]
        HookSystem --> AfterCall["afterCall"]
    end
    
    Middleware --> Integrations["Backend Integrations"]
    Integrations --> BackendServices["Backend Services"]
```

The extension system consists of three main components:
1. **Hook System**: Provides lifecycle hooks for intercepting and modifying requests/responses
2. **API Method Extensions**: Allows adding new API methods to integrations
3. **Express App Extensions**: Enables extending the Express application with new routes and middleware

Sources: docs/content/3.middleware/3.api/middleware.api.json, packages/middleware/CHANGELOG.md

## Request Flow with Extensions

The following diagram illustrates how a request flows through the middleware with extensions:

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant SDK as "SDK"
    participant Middleware as "Middleware"
    participant Extensions as "Extensions"
    participant Integration as "Integration"
    participant Backend as "Backend Service"
    
    Client->>SDK: Call API method
    SDK->>Middleware: Send HTTP request
    
    Middleware->>Extensions: Invoke beforeCreate hook
    Extensions->>Middleware: Return modified configuration
    
    Middleware->>Integration: Create API client
    Middleware->>Extensions: Invoke afterCreate hook
    
    Middleware->>Extensions: Invoke beforeCall hook
    Extensions->>Middleware: Return modified arguments
    
    Middleware->>Integration: Call API method
    Integration->>Backend: Make request
    Backend->>Integration: Return response
    Integration->>Middleware: Process response
    
    Middleware->>Extensions: Invoke afterCall hook
    Extensions->>Middleware: Return modified response
    
    Middleware->>SDK: Return HTTP response
    SDK->>Client: Return data
```

This sequence shows how extensions can modify both the request and response at different stages of processing.

Sources: packages/middleware/CHANGELOG.md, docs/content/3.middleware/3.api/middleware.api.json

## Creating and Registering Extensions

### Extension Interface

At the core of the extension system is the `ApiClientExtension` interface, which defines the structure that all extensions must implement:

```typescript
interface ApiClientExtension<API = any, CONTEXT = any, CONFIG = any> {
  name: string;
  isNamespaced?: boolean;
  extendApiMethods?: ExtendApiMethod<API, CONTEXT> | ApiMethodsFactory<ExtendApiMethod<API, CONTEXT>, CONFIG>;
  extendApp?: ({ app, configuration, logger }: {
    app: Express;
    configuration: any;
    logger: LoggerInterface;
  }) => Promise<void> | void;
  hooks?: (req: Request) => {
    beforeCreate?: (params: HookParams) => Promise<any> | any;
    afterCreate?: (params: HookParams) => Promise<any> | any;
    beforeCall?: (params: CallHookParams) => Promise<any> | any;
    afterCall?: (params: AfterCallParams) => Promise<any> | any;
  };
}
```

This interface contains several key properties:

- `name`: The unique identifier for the extension
- `isNamespaced`: Determines how the extension's API endpoints are registered
- `extendApiMethods`: Methods to add to the API
- `extendApp`: Function to extend the Express application
- `hooks`: Lifecycle hooks for request processing

Sources: docs/content/3.middleware/3.api/middleware.api.json

### Basic Extension Structure

Here's a basic template for creating a middleware extension:

```typescript
const myExtension = {
  // Name of the extension (required)
  name: 'my-extension',
  
  // Whether to namespace the extension under its own path (optional, default: false)
  isNamespaced: true,
  
  // Methods to add to the API (optional)
  extendApiMethods: {
    newMethod: (context, arg1, arg2) => {
      // Method implementation
      return Promise.resolve({ result: 'success' });
    }
  },
  
  // Function to extend the Express app (optional)
  extendApp: async ({ app, configuration, logger }) => {
    // Add a new route
    app.get('/my-extension/health', (req, res) => {
      logger.info('Health check requested');
      res.json({ status: 'OK' });
    });
  },
  
  // Lifecycle hooks (optional)
  hooks: (req) => ({
    beforeCreate: ({ configuration }) => {
      // Modify configuration before client creation
      return { ...configuration, additionalSetting: 'value' };
    },
    afterCreate: ({ configuration }) => {
      // Post-creation operations
      return configuration;
    },
    beforeCall: ({ args }) => {
      // Modify arguments before API call
      return args;
    },
    afterCall: ({ response }) => {
      // Modify response after API call
      return response;
    }
  })
};
```

Sources: packages/middleware/CHANGELOG.md, docs/content/3.middleware/3.api/middleware.api.json

### Registering an Extension

Extensions are registered in the `middleware.config.js` file under the specific integration they should extend:

```javascript
// middleware.config.js
import myExtension from './extensions/my-extension';

export default {
  integrations: {
    commerce: {
      location: '@vue-storefront/commerce-api/server',
      configuration: {
        // Integration-specific configuration
      },
      extensions: (predefinedExtensions) => [
        ...predefinedExtensions,
        myExtension
      ]
    }
  }
};
```

The `extensions` property takes a function that receives any predefined extensions and should return an array of all extensions to be applied.

Sources: packages/middleware/CHANGELOG.md

## Key Extension Features

### Extension Hooks

Extensions can define hooks that are called at different points in the middleware lifecycle:

1. `beforeCreate` - Called before creating the API client, allowing configuration modification
2. `afterCreate` - Called after creating the API client
3. `beforeCall` - Called before calling an API method, allowing argument modification
4. `afterCall` - Called after calling an API method, allowing response modification

As of version 4.1.0, all hooks can be asynchronous, which is useful for operations that require async processing:

```typescript
hooks: (req) => ({
  beforeCreate: async ({ configuration }) => {
    // Perform async operations
    const result = await fetchExternalConfiguration();
    return { ...configuration, externalConfig: result };
  }
})
```

Sources: packages/middleware/CHANGELOG.md

### Extending API Methods

Extensions can add new API methods to integrations in two ways:

1. As an object with methods (original approach):

```typescript
extendApiMethods: {
  getCustomData: (context, userId) => {
    // Implementation
    return Promise.resolve({ userId, customData: { /* ... */ } });
  }
}
```

2. As a factory function (added in version 4.3.0), which receives the configuration:

```typescript
extendApiMethods: ({ config }) => {
  return {
    getCustomData: (context, userId) => {
      // Implementation using config
      const apiKey = config.apiKey;
      return Promise.resolve({ userId, apiKey, customData: { /* ... */ } });
    }
  };
}
```

The factory function approach allows for better configuration access and initialization.

Sources: packages/middleware/CHANGELOG.md

### Extending the Express App

Extensions can extend the Express application used by the middleware to add custom routes, middleware, or other Express features:

```typescript
extendApp: async ({ app, logger }) => {
  // Add a new route
  app.get('/custom/endpoint', (req, res) => {
    logger.info('Custom endpoint called');
    res.json({ message: 'Hello from custom endpoint' });
  });
  
  // Add a middleware for a specific path
  app.use('/custom', (req, res, next) => {
    logger.info(`Request to ${req.path}`);
    next();
  });
}
```

Since version 3.4.0, the `extendApp` function can be asynchronous, allowing for operations that need to be awaited during app initialization.

Sources: packages/middleware/CHANGELOG.md, docs/content/3.middleware/3.api/middleware.api.json

## Extension Namespacing

Since version 3.8.0, extensions can be namespaced to prevent potential conflicts with existing endpoints:

- **Namespaced extensions** are registered under `/{integration-name}/{extension-name}/` 
- **Non-namespaced extensions** are registered under `/{integration-name}/`

Namespacing is controlled via the `isNamespaced` property:

```typescript
const namespacedExtension = {
  name: 'product-recommender',
  isNamespaced: true,
  extendApiMethods: {
    getRecommendations: (context, productId) => {
      // Implementation
      return Promise.resolve([/* recommended products */]);
    }
  }
};
```

With this configuration, the `getRecommendations` method would be available at:
`/commerce/product-recommender/getRecommendations`

Non-namespaced extensions can potentially override existing endpoints, so namespaced extensions are recommended whenever possible.

Sources: packages/middleware/CHANGELOG.md

## Extension Method Orchestration

Since version 4.2.0, extensions can access methods from other extensions via the `context.extendedApi` property. This allows for better orchestration and reuse of functionality across extensions:

```typescript
// Extension A provides a basic method
const extensionA = {
  name: 'extensionA',
  extendApiMethods: {
    methodA: async (context, param) => {
      return { processed: param };
    }
  }
};

// Extension B provides another method
const extensionB = {
  name: 'extensionB',
  extendApiMethods: {
    methodB: async (context, param) => {
      return { enhanced: param };
    }
  }
};

// Extension C uses methods from both A and B
const extensionC = {
  name: 'extensionC',
  extendApiMethods: {
    methodC: async (context, param) => {
      // Call method from extensionA (direct access)
      const resultA = await context.extendedApi.methodA(param);
      
      // Call method from extensionB (namespaced access)
      const resultB = await context.extendedApi.extensionB.methodB(param);
      
      return { resultA, resultB };
    }
  }
};
```

This allows for building complex extension ecosystems where extensions can collaborate without tight coupling.

Sources: packages/middleware/CHANGELOG.md

## Example: Multistore Extension

The Multistore extension is an excellent practical example of how to use the extension system to add complex functionality:

```mermaid
graph TD
    Request["HTTP Request with Domain"] --> Middleware["Middleware"]
    Middleware --> MultistoreExtension["Multistore Extension"]
    MultistoreExtension --> CacheCheck["Check Cache for Configuration"]
    
    CacheCheck -- "Cache miss" --> FetchConfig["fetchConfiguration()"]
    FetchConfig --> ExternalService["External Config Service"]
    ExternalService --> StoreConfigs["Store Configurations"]
    StoreConfigs --> MergeConfig["mergeConfigurations()"]
    
    CacheCheck -- "Cache hit" --> CachedConfig["Cached Store Config"]
    CachedConfig --> MergeConfig
    
    MergeConfig --> UpdatedConfig["Updated Configuration"]
    UpdatedConfig --> CacheUpdate["Update Cache"]
    UpdatedConfig --> Middleware
    Middleware --> Integration["Integration with Updated Config"]
```

The Multistore extension uses the extension system to dynamically modify configuration based on the incoming request's domain. It demonstrates the use of the `beforeCreate` hook to fetch and apply store-specific configuration:

```typescript
import { createMultistoreExtension } from '@vue-storefront/multistore';

const multistoreExtension = createMultistoreExtension({
  // Fetch store configuration based on domain
  fetchConfiguration: async ({ domain }) => {
    // This could call an API or read from a database
    return {
      'example.com': { locale: 'en_US', currency: 'USD' },
      'example.fr': { locale: 'fr_FR', currency: 'EUR' }
    };
  },
  
  // Merge base config with store-specific config
  mergeConfigurations: ({ baseConfig, storeConfig }) => {
    return { ...baseConfig, ...storeConfig };
  },
  
  // Factory for creating a cache manager
  cacheManagerFactory: () => ({
    async get(key) {
      // Implementation to get from cache
      return cachedConfig;
    },
    async set(key, value) {
      // Implementation to save to cache
      return result;
    }
  })
});
```

The Multistore extension showcases how the extension system can be used to implement complex business requirements like store-specific configuration management.

Sources: packages/multistore/package.json, docs/content/3.middleware/3.api/multistore.api.json, docs/content/3.middleware/4.reference/multistore/change-log.md

## Best Practices for Extensions

When creating middleware extensions, consider these best practices:

1. **Use namespaced extensions** to avoid conflicts with existing endpoints.

2. **Make hooks asynchronous** when they need to perform I/O operations.

3. **Use factory functions for `extendApiMethods`** when you need access to configuration.

4. **Keep extensions focused** on a single responsibility.

5. **Leverage `context.extendedApi`** for orchestrating functionality across extensions.

6. **Include proper error handling** in extension methods.

7. **Use the logger provided in context** instead of console.log for better integration with the middleware's logging system.

8. **Consider performance impact**, especially in hooks that run on every request.

Sources: packages/middleware/CHANGELOG.md, docs/content/3.middleware/3.api/middleware.api.json

## Conclusion

The Middleware Extension System provides a powerful, flexible way to customize and extend the Alokai Middleware's functionality. By leveraging hooks, API method extensions, and Express app extensions, developers can add complex functionality without modifying the core middleware code.

This extension system is a key component of Alokai's composable architecture, allowing for modular, maintainable, and reusable extensions that can be shared across projects.

Sources: packages/middleware/package.json, packages/middleware/CHANGELOG.md

---

# Page: Multistore Extension

# Multistore Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



## Purpose and Overview

The Multistore Extension is a middleware extension for the Vue Storefront (Alokai) platform that enables a single middleware instance to serve multiple store configurations based on request context (typically the domain name). This allows developers to implement multi-tenant applications where different stores or domains can have different configurations while sharing the same middleware instance.

For information about the middleware system that this extension augments, see [Server Layer (Middleware)](#2.3).

Sources: `packages/multistore/package.json`, `docs/content/3.middleware/4.reference/multistore/change-log.md`

## Architecture and Position in Alokai

The Multistore Extension integrates with the middleware layer to dynamically modify API integration configurations based on the store context.

```mermaid
graph TD
    subgraph "Client Layer"
        Browser["Client Browser"]
        Frontend["Frontend Application"]
        Browser --> Frontend
    end
    
    subgraph "Communication Layer"
        SDK["SDK Module"]
        Frontend <--> SDK
    end
    
    subgraph "Server Layer"
        Middleware["Middleware (createServer)"]
        BeforeCreateHook["beforeCreate Hook"]
        MultistoreExt["Multistore Extension"]
        MultistoreExt --> BeforeCreateHook
        BeforeCreateHook --> Middleware
        SDK <--> Middleware
    end
    
    subgraph "Integration Layer"
        ApiClient["API Client"]
        Middleware <--> ApiClient
    end
    
    subgraph "Backend Systems"
        Commerce["eCommerce API"]
        ApiClient <--> Commerce
    end
```

Sources: `packages/middleware/package.json`, `packages/multistore/package.json`

## Core Components and Flow

The Multistore Extension consists of several core components that work together to provide store-specific configurations:

```mermaid
graph TD
    subgraph "Extension Creation"
        createMultistoreExt["createMultistoreExtension()"]
        config["MultistoreExtensionMethods"]
        createMultistoreExt --- config
    end
    
    subgraph "Configuration Methods"
        fetchConfig["fetchConfiguration()"]
        mergeConfig["mergeConfigurations()"]
        cacheFactory["cacheManagerFactory()"]
        
        config --> fetchConfig
        config --> mergeConfig
        config --> cacheFactory
    end
    
    subgraph "Cache Management"
        CacheManager["CacheManager Interface"]
        GetCache["get(domain)"]
        SetCache["set(domain, config)"]
        
        cacheFactory --> CacheManager
        CacheManager --> GetCache
        CacheManager --> SetCache
    end
    
    subgraph "Middleware Hook"
        BeforeCreateHook["beforeCreate Hook"]
        createMultistoreExt --> BeforeCreateHook
    end
    
    BeforeCreateHook --> fetchConfig
    BeforeCreateHook --> mergeConfig
    GetCache --> BeforeCreateHook
    BeforeCreateHook --> SetCache
```

Sources: `docs/content/3.middleware/3.api/multistore.api.json`

## Request Processing Flow

When a request is received by the middleware, the Multistore Extension processes it as follows:

```mermaid
sequenceDiagram
    participant Request as "HTTP Request"
    participant Middleware as "Middleware"
    participant BeforeCreate as "beforeCreate Hook"
    participant Cache as "CacheManager"
    participant ConfigFetcher as "fetchConfiguration()"
    participant ConfigMerger as "mergeConfigurations()"
    
    Request->>Middleware: Request with domain
    Middleware->>BeforeCreate: Invoke hook with configuration
    
    BeforeCreate->>BeforeCreate: Extract domain from request
    
    BeforeCreate->>Cache: get(domain)
    
    alt Configuration in cache
        Cache-->>BeforeCreate: Return cached storeConfig
    else Configuration not in cache
        BeforeCreate->>ConfigFetcher: fetchConfiguration({domain})
        ConfigFetcher-->>BeforeCreate: Domain-specific storeConfig
        BeforeCreate->>Cache: set(domain, storeConfig)
    end
    
    BeforeCreate->>ConfigMerger: mergeConfigurations({baseConfig, storeConfig})
    ConfigMerger-->>BeforeCreate: Merged configuration
    
    BeforeCreate-->>Middleware: Return updated configuration
    Middleware->>Request: Process with store-specific configuration
```

Sources: `docs/content/3.middleware/3.api/multistore.api.json`

## Key Interfaces and Types

The extension is built around several key interfaces:

| Interface | Description |
|-----------|-------------|
| `MultistoreExtensionMethods` | The main configuration interface containing the required implementation methods |
| `CacheManager` | Interface for caching and retrieving store configurations |
| `StoreConfig` | Type alias for generic store configuration (`Record<string, any>`) |
| `createMultistoreExtension` | Factory function that creates the extension instance |

Sources: `docs/content/3.middleware/3.api/multistore.api.json`

## Implementation Details

### MultistoreExtensionMethods Interface

```typescript
interface MultistoreExtensionMethods {
  // Fetches configurations for different domains
  fetchConfiguration: (params: { domain: string }) => 
    MaybePromise<Record<string, StoreConfig>>;
    
  // Merges base configuration with store-specific configuration
  mergeConfigurations: (params: { 
    baseConfig: StoreConfig; 
    storeConfig: StoreConfig 
  }) => StoreConfig;
  
  // Creates a cache manager instance
  cacheManagerFactory: () => CacheManager;
}
```

### CacheManager Interface

```typescript
interface CacheManager {
  // Retrieves store configuration from cache
  get(key: string): MaybePromise<StoreConfig | undefined>;
  
  // Stores configuration in cache
  set(key: string, value: StoreConfig): MaybePromise<unknown>;
}
```

Sources: `docs/content/3.middleware/3.api/multistore.api.json`

## Usage Guide

### Basic Setup

To use the Multistore Extension, create an instance with the `createMultistoreExtension` function and add it to your middleware configuration:

```javascript
// middleware.config.ts
import { createMultistoreExtension } from "@vue-storefront/multistore";

export default {
  integrations: {
    commerce: {
      location: "@vue-storefront/commerce-api/server",
      configuration: {
        // Base configuration 
        apiUrl: "https://default-api.example.com"
      },
      extensions: (predefinedExtensions) => [
        ...predefinedExtensions,
        createMultistoreExtension({
          // Fetch configurations based on domain
          fetchConfiguration: async ({ domain }) => {
            // Example implementation - in production, this might 
            // fetch from a database or API
            const storeConfigs = {
              'store-a.com': { apiUrl: 'https://api-a.example.com' },
              'store-b.com': { apiUrl: 'https://api-b.example.com' }
            };
            
            return storeConfigs;
          },
          
          // Merge base config with store-specific config
          mergeConfigurations: ({ baseConfig, storeConfig }) => {
            return {
              ...baseConfig,
              ...storeConfig
            };
          },
          
          // Create a cache manager
          cacheManagerFactory: () => {
            // Simple in-memory cache implementation
            const cache = new Map();
            
            return {
              async get(key) {
                return cache.get(key);
              },
              async set(key, value) {
                cache.set(key, value);
              }
            };
          }
        }),
      ],
    },
  },
};
```

Sources: `packages/multistore/CHANGELOG.md`, `docs/content/3.middleware/3.api/multistore.api.json`

### Implementation Examples

#### Custom Configuration Fetching

You can implement `fetchConfiguration` to retrieve configurations from any source:

```javascript
fetchConfiguration: async ({ domain }) => {
  // Example: Fetch from database
  const storeConfigs = await db.collection('stores').findOne({ domain });
  
  // Return in expected format
  return { [domain]: storeConfigs.configuration };
}
```

#### Advanced Configuration Merging

For deep merging of configurations:

```javascript
mergeConfigurations: ({ baseConfig, storeConfig }) => {
  // Helper function for deep merging (not included in package)
  function deepMerge(target, source) {
    const output = { ...target };
    
    for (const key in source) {
      if (isObject(source[key]) && isObject(target[key])) {
        output[key] = deepMerge(target[key], source[key]);
      } else {
        output[key] = source[key];
      }
    }
    
    return output;
  }
  
  return deepMerge(baseConfig, storeConfig);
}
```

#### Persistent Caching

For production environments, consider using persistent caching:

```javascript
cacheManagerFactory: () => {
  // Example using Redis (client implementation not shown)
  return {
    async get(key) {
      const value = await redisClient.get(`store:${key}`);
      return value ? JSON.parse(value) : undefined;
    },
    async set(key, value) {
      await redisClient.set(`store:${key}`, JSON.stringify(value), 'EX', 3600); // 1hr expiry
    }
  };
}
```

Sources: `docs/content/3.middleware/3.api/multistore.api.json`

## Version History and Migration

### Version 4.1.0: Asynchronous Support

Version 4.1.0 added support for asynchronous methods, allowing more flexibility when interacting with external services:

```diff
import { createMultistoreExtension } from "@vue-storefront/multistore";

export const multistoreExtension = createMultistoreExtension({
- fetchConfiguration: () => ({
+ fetchConfiguration: async () => ({ ... }),
  mergeConfigurations: () => ({ ... }),
  cacheManagerFactory: () => ({
-   get(key) { ... },
+   async get(key) { ... },
-   set(key, value) { ... },
+   async set(key, value) { ... },
  }),
});
```

### Version 2.0.0: API Redesign

Version 2.0.0 standardized the way of creating and configuring the extension:

```diff
- import { multistoreExtension } from "@vue-storefront/multistore";
+ import { createMultistoreExtension } from "@vue-storefront/multistore";
import { multistoreConfig } from "./multistore.config";

export default {
  integrations: {
    integration: {
      configuration: {
        // ...
-       multistore: multistoreConfig,
      },
      extensions: (predefinedExtensions) => [
        ...predefinedExtensions,
-       multistoreExtension,
+       createMultistoreExtension(multistoreConfig),
      ],
    },
  },
};
```

This change also fixed a singleton cache issue, where the cache was previously shared across all instances of the extension.

Sources: `packages/multistore/CHANGELOG.md`

## Summary

The Multistore Extension enhances the Alokai Middleware by providing store-specific configuration capabilities. It uses a simple yet powerful approach to identify stores by domain, fetch their specific configurations, and merge them with the base configuration. The extension supports both synchronous and asynchronous operations, and offers flexible caching options for optimizing performance in production environments.

Sources: `packages/multistore/package.json`, `docs/content/3.middleware/3.api/multistore.api.json`, `docs/content/3.middleware/4.reference/multistore/change-log.md`

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/package.json](docs/package.json)
- [package.json](package.json)
- [yarn.lock](yarn.lock)

</details>



This document describes the automated documentation generation system used in Vue Storefront (Alokai). It explains how API reference documentation is extracted from TypeScript code and how changelogs are integrated into the documentation site. For information about writing documentation content manually, see [Content Management System](#7.3).

## Overview

The Vue Storefront documentation system automates the creation of technical API reference documentation directly from TypeScript source code and ensures that changelogs are consistently incorporated into the documentation. This approach guarantees that API documentation remains accurate and up-to-date with the codebase.

The documentation system consists of two main components:
1. **API Extraction** - Using Microsoft's API Extractor to generate detailed API documentation
2. **Changelog Management** - Automatically incorporating package changelogs into the documentation site

### Documentation System Architecture

```mermaid
flowchart TD
    subgraph "Documentation Pipeline"
        TS["TypeScript Source Files"]
        Build["Build Process"]
        API_Extract["API Extractor"]
        API_Model["API Model (.api.json)"]
        API_Doc["API Documenter"]
        Ref_Docs["API Reference Documentation"]
        Changelogs["Package CHANGELOGs"]
        Copy_CL["Copy Changelogs Scripts"]
        CL_Docs["Changelog Documentation"]
        Nuxt["Nuxt Documentation Site"]
    end

    TS --> Build
    Build --> API_Extract
    API_Extract --> API_Model
    API_Model --> API_Doc
    API_Doc --> Ref_Docs
    Changelogs --> Copy_CL
    Copy_CL --> CL_Docs
    Ref_Docs --> Nuxt
    CL_Docs --> Nuxt
```

Sources: [package.json:12-15](), [docs/package.json:10-17]()

## API Extraction Process

The API extraction process uses Microsoft's API Extractor and API Documenter tools to generate comprehensive API reference documentation from TypeScript source code.

### API Extraction Workflow

```mermaid
sequenceDiagram
    participant TS as TypeScript Files
    participant Build as Build Process
    participant Extractor as API Extractor
    participant Model as API Model
    participant Documenter as API Documenter
    participant Docs as Documentation Site
    
    TS->>Build: TypeScript compilation
    Build->>Build: Generate .d.ts files
    Build->>Extractor: Run API Extractor
    Extractor->>Model: Generate .api.json
    Note over Model: API model describes types, functions, classes
    Model->>Documenter: Process API model
    Documenter->>Docs: Generate markdown documentation
    Note over Docs: API reference docs incorporated into documentation site
```

Sources: [docs/package.json:10-13]()

### Components and Tools

The API extraction process involves several key components:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| API Extractor | Analyzes TypeScript declarations and generates API model | Configured by api-extractor.json in each package |
| API Documenter | Generates markdown documentation from API model | Used to create reference documentation pages |
| Nuxt Documentation Site | Displays the generated documentation | Uses the sf-docs-base dependency for styling and layout |

Sources: [docs/package.json:10-13](), [docs/package.json:20-21](), [docs/package.json:27-28]()

### Extraction Command Execution

The API extraction process is initiated by running the `api-extract` script, which executes API Extractor for each core package:

```mermaid
flowchart LR
    API_Extract["api-extract script"]
    Middleware["middleware-ref script"]
    Multistore["multistore-ref script"]
    SDK["sdk-ref script"]
    
    API_Extract --> Middleware
    API_Extract --> Multistore
    API_Extract --> SDK
    
    Middleware --> MiddlewareJSON["middleware.api.json"]
    Multistore --> MultistoreJSON["multistore.api.json"]
    SDK --> SDKJSON["sdk.api.json"]
```

Sources: [docs/package.json:10-13]()

## Changelog Management

The documentation system automatically incorporates changelogs from each package into the documentation site, ensuring that users have access to up-to-date information about changes in each release.

### Changelog Integration Process

```mermaid
flowchart TD
    subgraph "Changelog Automation"
        Changes["Code Changes"]
        Changesets["Changesets"]
        Package_CL["Package CHANGELOG.md"]
        Copy_Scripts["Changelog Copy Scripts"]
        Docs_CL["Documentation Changelogs"]
    end
    
    Changes --> Changesets
    Changesets --> Package_CL
    Package_CL --> Copy_Scripts
    Copy_Scripts --> Docs_CL
```

Sources: [package.json:12-15](), [docs/package.json:14-17]()

### Changelog Location Mapping

The changelogs are copied from their source packages to specific locations in the documentation site:

| Source Package | Destination in Documentation |
|----------------|------------------------------|
| packages/middleware/CHANGELOG.md | content/3.middleware/4.reference/change-log.md |
| packages/multistore/CHANGELOG.md | content/3.middleware/4.reference/multistore/change-log.md |
| packages/sdk/CHANGELOG.md | content/4.sdk/5.reference/sdk-change-log.md |

Sources: [docs/package.json:14-17]()

## Documentation Build Pipeline

The documentation system is integrated into the project's build pipeline to ensure that documentation is always up-to-date with the codebase.

### Documentation Build Flow

```mermaid
flowchart TD
    subgraph "Build Process"
        Project_Build["Project Build"]
        Doc_Prepare["prepare:docs"]
        API_Extract["api-extract"]
        Add_CL["add-changelogs"]
        Doc_Build["Documentation Build"]
        Doc_Deploy["Documentation Deployment"]
    end
    
    Project_Build --> Doc_Prepare
    Doc_Prepare --> API_Extract
    Doc_Prepare --> Add_CL
    API_Extract --> Doc_Build
    Add_CL --> Doc_Build
    Doc_Build --> Doc_Deploy
```

Sources: [package.json:12-15](), [docs/package.json:6-9]()

### Integration with Version Control and CI/CD

The documentation generation is integrated with the repository's version control and CI/CD processes:

```mermaid
flowchart LR
    Changesets["Changesets:Version"]
    Install["Package Install"]
    Prepare_Docs["Prepare Docs"]
    Publish["Changesets:Publish"]
    Build["Project Build"]
    
    Changesets --> Install
    Install --> Prepare_Docs
    Prepare_Docs --> Publish
    Build --> Publish
```

Sources: [package.json:12-15]()

## Configuration Files

The API Extractor process is configured using specific configuration files for each package. These configuration files define how the API information should be extracted and documented.

### API Extractor Configuration

The API Extractor tool is configured per-package using `api-extractor.json` files. These files define:

- Which declarations should be included in the public API documentation
- The output format and location for the API model file
- The reporting level for various messages

The project uses a shared configuration package, `@vue-storefront/api-extractor-config`, which provides base configuration settings that can be extended by individual packages.

Sources: [package.json:22]()

## Usage Examples

### Generating Documentation Locally

To generate the API reference documentation locally:

1. Build the project: `yarn build`
2. Run the API extraction: `yarn prepare:docs`

This will extract API information from the TypeScript source code and generate reference documentation for the middleware, multistore, and SDK packages.

Sources: [package.json:12-15](), [docs/package.json:10-17]()

## Best Practices

When working with the Vue Storefront documentation system, follow these best practices:

1. **JSDoc Comments**: Use comprehensive JSDoc comments in your TypeScript code to ensure that API documentation is informative and complete.

2. **Changesets**: When making changes that should be documented in changelogs, create a changeset using the Changesets CLI.

3. **API Surface**: Be mindful of which APIs are exposed publicly, as these will appear in the generated documentation.

4. **Documentation Testing**: After generating documentation, review it to ensure that all APIs are correctly documented and that the information is clear and accurate.

## Troubleshooting

Common issues with the documentation system and their solutions:

| Issue | Solution |
|-------|----------|
| Missing API documentation | Ensure that the TypeScript source files have proper JSDoc comments and that the APIs are properly exported |
| Failed API extraction | Check that the project has been built correctly before running API extraction |
| Outdated changelogs | Run the `changesets:version` script to update changelogs before generating documentation |
| API extraction warnings | Review the warnings to determine if they indicate actual issues with the API design or documentation |

Sources: [package.json:12-15](), [docs/package.json:10-17]()

---

# Page: API Extraction

# API Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/package.json](docs/package.json)
- [package.json](package.json)
- [yarn.lock](yarn.lock)

</details>



## Purpose and Scope

This document explains the API extraction process in the Vue Storefront (Alokai) codebase. API extraction is the automated process of generating accurate and up-to-date API reference documentation from TypeScript code comments and declarations. This page covers the tools, configuration, and workflow used for extracting API documentation in the Vue Storefront monorepo.

For information about how changelogs are generated and incorporated into documentation, see [Changelog Management](#7.2).

## Overview of API Extraction

Vue Storefront uses Microsoft's API Extractor and API Documenter tools to generate consistent and comprehensive API reference documentation for its core packages. This process ensures that developers have access to accurate, up-to-date documentation of the APIs exposed by the middleware, multistore, and SDK packages.

### What is API Extraction?

API extraction is the process of analyzing TypeScript declaration files (`.d.ts`) to generate structured API documentation. In Vue Storefront, this happens as part of the documentation build process and involves several steps:

1. Building TypeScript packages to generate declaration files
2. Extracting API information using Microsoft's API Extractor
3. Generating documentation from the extracted API information
4. Incorporating the documentation into the documentation website

Sources: [package.json:12-15](), [docs/package.json:10-13]()

## API Extraction Workflow

### Workflow Diagram

```mermaid
flowchart TD
    A["Build TypeScript Packages"]
    B["Run API Extractor"]
    C["Generate API Documentation"]
    D["Copy Documentation to Docs Site"]
    E["Copy Changelogs"]
    F["Complete Documentation Site"]
    
    A -->|"yarn build"| B
    B -->|"api-extractor run"| C
    C -->|"API Reference Markdown"| D
    E -->|"yarn add-changelogs"| F
    D --> F
    
    subgraph "Per Package"
      B
      C
    end
    
    subgraph "Final Steps"
      D
      E
      F
    end
```

Sources: [package.json:12-15](), [docs/package.json:10-17]()

### Steps in Detail

1. **Build TypeScript Packages**: All packages in the monorepo are built using the TurboRepo build system
2. **Run API Extractor**: Microsoft API Extractor is run on each core package (middleware, multistore, SDK)
3. **Generate API Documentation**: The extracted API information is converted to documentation format
4. **Copy Documentation**: The generated documentation is copied into the documentation site structure
5. **Copy Changelogs**: Changelogs are also copied to relevant documentation sections

This process is triggered as part of the `prepare:docs` script in the root package.json, which is run during version updates when executing `changesets:version`.

Sources: [package.json:12-15](), [docs/package.json:10-17]()

## Tools Used for API Extraction

Vue Storefront uses the following tools for API extraction:

| Tool | Purpose | 
|------|---------|
| Microsoft API Extractor | Extracts API information from TypeScript declaration files |
| Microsoft API Documenter | Converts extracted API information into documentation format |
| Custom configuration | `@vue-storefront/api-extractor-config` provides shared configuration |

Sources: [package.json:22](), [docs/package.json:20-21]()

## System Architecture

```mermaid
graph TD
    subgraph "Source Code"
        TS["TypeScript Source Files"]
        JSDoc["JSDoc Comments"]
    end
    
    subgraph "Build Process"
        Build["TurboRepo Build"]
        DTS["Generated .d.ts Files"]
    end
    
    subgraph "API Extraction"
        APIExtractor["API Extractor"]
        APIModel["API Model (.api.json)"]
        APIDocumenter["API Documenter"]
        Markdown["Markdown Documentation"]
    end
    
    subgraph "Documentation Site"
        NuxtDocs["Nuxt-based Documentation Site"]
        APIRef["API Reference Pages"]
        Changelogs["Changelogs"]
    end
    
    TS --> Build
    JSDoc --> TS
    Build --> DTS
    DTS --> APIExtractor
    APIExtractor --> APIModel
    APIModel --> APIDocumenter
    APIDocumenter --> Markdown
    Markdown --> APIRef
    Changelogs --> NuxtDocs
    APIRef --> NuxtDocs
```

Sources: [package.json:12-15](), [docs/package.json:10-17]()

## Package-specific API Extraction

Vue Storefront runs API extraction on the following core packages:

1. Middleware package
2. Multistore package
3. SDK package

### Extraction Commands

```mermaid
graph LR
    Root["Root Command: yarn prepare:docs"]
    API["yarn api-extract"]
    Middle["yarn middleware-ref"]
    Multi["yarn multistore-ref"]
    SDK["yarn sdk-ref"]
    
    Root --> API
    API --> Middle
    API --> Multi
    API --> SDK
    
    Middle -->|"cd ../packages/middleware && api-extractor run --local"| M_Extract["Middleware API Extraction"]
    Multi -->|"cd ../packages/multistore && api-extractor run --local"| MS_Extract["Multistore API Extraction"]
    SDK -->|"cd ../packages/sdk && api-extractor run --local"| SDK_Extract["SDK API Extraction"]
```

Sources: [docs/package.json:10-13]()

## Configuration

API Extractor uses configuration files in each package to determine what to extract and how to format the output. Vue Storefront uses a shared configuration package (`@vue-storefront/api-extractor-config`) to maintain consistency across packages.

Typical configuration includes:

1. Entry points to analyze
2. Policies for handling API warnings/errors
3. Output file paths
4. Documentation formatting options

The `--local` flag used in the extraction commands indicates that API Extractor is running in local mode, which is less strict about errors and warnings to facilitate development.

Sources: [package.json:22](), [docs/package.json:11-13]()

## Output Files

The API extraction process generates several types of output files:

1. **API Report files** (`.api.md`): Markdown files containing a concise representation of the package's API
2. **API JSON files** (`.api.json`): JSON files containing the extracted API model
3. **Documentation files**: Markdown files suitable for inclusion in the documentation website

These files are used as part of the documentation generation process to create the API reference sections of the Vue Storefront documentation.

## Integration with Documentation

After API extraction, the generated documentation is incorporated into the Vue Storefront documentation site, which is built with Nuxt. The documentation site also includes the changelogs for each package, which are copied from the package directories.

```mermaid
graph TD
    APIFiles["API Extracted Files"]
    DocSite["Documentation Site Structure"]
    MiddlewareDoc["Middleware API Reference"]
    MultistoreDoc["Multistore API Reference"]
    SDKDoc["SDK API Reference"]
    MiddlewareChangeLog["Middleware Changelog"]
    MultistoreChangeLog["Multistore Changelog"]
    SDKChangeLog["SDK Changelog"]
    
    APIFiles --> MiddlewareDoc
    APIFiles --> MultistoreDoc
    APIFiles --> SDKDoc
    
    MiddlewareChangeLog -->|"yarn add-changelogs:middleware"| DocSite
    MultistoreChangeLog -->|"yarn add-changelogs:multistore"| DocSite
    SDKChangeLog -->|"yarn add-changelogs:sdk"| DocSite
    
    MiddlewareDoc --> DocSite
    MultistoreDoc --> DocSite
    SDKDoc --> DocSite
```

Sources: [docs/package.json:14-17]()

## Triggering API Extraction

API extraction is part of the documentation preparation process and is triggered in several ways:

1. As part of the version update process when running `yarn changesets:version`
2. Manually by running `yarn prepare:docs`
3. Directly in the docs folder with `yarn api-extract`

The extraction process requires that the packages are built first, so it typically runs after a successful build.

Sources: [package.json:12-14](), [docs/package.json:10]()

## Best Practices for Developers

When developing new features or making changes to existing APIs, it's important to consider the API extraction process:

1. **Document your code**: Use JSDoc comments to document classes, interfaces, methods, and properties
2. **Mark private members**: Use private modifiers or JSDoc `@internal` tags to exclude internal APIs from documentation
3. **Check API reports**: Review the generated API reports to ensure they accurately represent your intended public API
4. **Test extraction locally**: Run API extraction locally before committing to ensure documentation can be generated correctly

Following these practices ensures that the API documentation remains accurate and useful for developers consuming Vue Storefront packages.

## Conclusion

API extraction is a crucial part of Vue Storefront's documentation process, enabling the generation of accurate and comprehensive API reference documentation directly from code. By automating this process, Vue Storefront ensures that its documentation stays in sync with its codebase, making it easier for developers to understand and use the various packages and components of the system.

---

# Page: Changelog Management

# Changelog Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/3.middleware/3.api/middleware.api.json](docs/content/3.middleware/3.api/middleware.api.json)
- [docs/content/3.middleware/3.api/multistore.api.json](docs/content/3.middleware/3.api/multistore.api.json)
- [docs/content/3.middleware/3.api/multistore.md](docs/content/3.middleware/3.api/multistore.md)
- [docs/content/3.middleware/4.reference/change-log.md](docs/content/3.middleware/4.reference/change-log.md)
- [docs/content/3.middleware/4.reference/multistore/change-log.md](docs/content/3.middleware/4.reference/multistore/change-log.md)
- [docs/content/4.sdk/4.api/sdk.api.json](docs/content/4.sdk/4.api/sdk.api.json)
- [docs/content/4.sdk/5.reference/sdk-change-log.md](docs/content/4.sdk/5.reference/sdk-change-log.md)
- [docs/package.json](docs/package.json)
- [package.json](package.json)
- [packages/middleware/CHANGELOG.md](packages/middleware/CHANGELOG.md)
- [packages/middleware/package.json](packages/middleware/package.json)
- [packages/multistore/.eslintignore](packages/multistore/.eslintignore)
- [packages/multistore/CHANGELOG.md](packages/multistore/CHANGELOG.md)
- [packages/multistore/LICENSE.md](packages/multistore/LICENSE.md)
- [packages/multistore/package.json](packages/multistore/package.json)
- [packages/sdk/CHANGELOG.md](packages/sdk/CHANGELOG.md)
- [packages/sdk/package.json](packages/sdk/package.json)
- [yarn.lock](yarn.lock)

</details>



## Purpose and Scope

This document explains how changelogs are generated, managed, and integrated into the documentation system for the Vue Storefront (Alokai) codebase. The changelog management system ensures that all changes to the codebase are properly documented and accessible to users and developers.

For information about the API documentation extraction process, see [API Extraction](#7.1).

## Overview of Changelog Management

Vue Storefront uses the Changesets library to manage versioning and generate changelogs across its monorepo structure. This system automates the process of incrementing version numbers and documenting changes, ensuring consistency across packages.

```mermaid
flowchart TD
    subgraph "Changelog Generation Process"
        A["Developer creates changeset files"] --> B["Run changesets:version command"]
        B --> C["Update package versions"]
        B --> D["Generate/update CHANGELOG.md files"]
        B --> E["Prepare documentation"]
        C --> F["Run changesets:publish command"]
        D --> F
        F --> G["Publish packages"]
        E --> H["Copy changelogs to documentation"]
    end
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
```

Sources: [package.json:12-15](), [docs/package.json:14-17]()

## Key Components

The changelog management system consists of the following key components:

```mermaid
graph TD
    A["@changesets/cli"] --> B["yarn changesets:version"]
    A --> C["yarn changesets:publish"]
    
    B --> D["CHANGELOG.md files"]
    D --> E["Documentation site changelogs"]
    
    subgraph "Packages"
        F["middleware"]
        G["sdk"]
        H["multistore"]
        I["other packages..."]
    end
    
    D --> F
    D --> G
    D --> H
    D --> I
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
```

Sources: [package.json:12-15](), [docs/package.json:14-17]()

### 1. Changesets Package

The `@changesets/cli` package is a key dependency that powers the versioning and changelog generation process. It's installed as a dev dependency in the root package.json.

```
"@changesets/cli": "^2.26.1"
```

Sources: [package.json:18-19]()

### 2. Root Package Scripts

The root package.json defines key scripts for managing changelogs:

| Script | Description |
|--------|-------------|
| `changesets:version` | Updates versions in package.json files, generates changelog entries, and updates documentation |
| `changesets:publish` | Builds and publishes updated packages |
| `prepare:docs` | Prepares documentation, including copying changelog files to the docs site |

Sources: [package.json:12-15]()

### 3. Documentation Integration Scripts

The docs package.json contains scripts to copy CHANGELOG.md files from each package to appropriate locations in the documentation:

```
"add-changelogs:middleware": "cp ../packages/middleware/CHANGELOG.md ./content/3.middleware/4.reference/change-log.md",
"add-changelogs:multistore": "cp ../packages/multistore/CHANGELOG.md ./content/3.middleware/4.reference/multistore/change-log.md",
"add-changelogs:sdk": "cp ../packages/sdk/CHANGELOG.md ./content/4.sdk/5.reference/sdk-change-log.md",
"add-changelogs": "yarn add-changelogs:middleware && yarn add-changelogs:multistore && yarn add-changelogs:sdk"
```

Sources: [docs/package.json:14-17]()

## Workflow and File Structure

The following diagram shows how files flow through the system during the changelog management process:

```mermaid
graph TD
    A[".changeset/*.md files"] --> B["@changesets/cli"]
    B --> C["packages/*/CHANGELOG.md files"]
    C --> D["docs integration scripts"]
    D --> E["docs/content/**/change-log.md files"]
    
    subgraph "Package Changelog Files"
        F["packages/middleware/CHANGELOG.md"]
        G["packages/sdk/CHANGELOG.md"]
        H["packages/multistore/CHANGELOG.md"]
    end
    
    subgraph "Documentation Changelog Files"
        I["docs/content/3.middleware/4.reference/change-log.md"]
        J["docs/content/4.sdk/5.reference/sdk-change-log.md"]
        K["docs/content/3.middleware/4.reference/multistore/change-log.md"]
    end
    
    F --> I
    G --> J
    H --> K
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
    style J fill:white,stroke:black
    style K fill:white,stroke:black
```

Sources: [docs/package.json:14-17](), [package.json:12-15]()

## Creating Changesets

Changesets are created using the `changeset` command from the Changesets CLI. Each changeset file contains information about:

1. Which packages are being changed
2. The type of change (major, minor, patch)
3. A description of the changes

When properly configured, the Changesets tool can be integrated with pull request workflows to ensure that each PR includes appropriate changeset files.

## Versioning Process

The versioning process consists of two main steps, executed through npm scripts:

### 1. `changesets:version`

This script runs the following commands:

```bash
yarn changeset version && YARN_ENABLE_IMMUTABLE_INSTALLS=false yarn install && yarn prepare:docs
```

This command:
- Updates version numbers in package.json files based on changesets
- Generates or updates CHANGELOG.md files
- Reinstalls dependencies with updated versions
- Prepares documentation by running API extraction and copying changelog files

Sources: [package.json:12]()

### 2. `changesets:publish`

This script runs:

```bash
yarn build && yarn changeset publish
```

This command:
- Builds the packages
- Publishes the new versions to the npm registry

Sources: [package.json:13]()

## Changelog Format

The generated CHANGELOG.md files follow a consistent format:

```
# Change log

## [Version]

### [Change Type] (Major/Minor/Patch) Changes

- **[TAG]** Description of the change
```

For example:

```
## 3.4.1

### Patch Changes

- **[FIX]** Fixed type inference for function-based configurations when using the [extend](https://docs.alokai.com/sdk/advanced/extending-module#extend) method. Now the `methods` object is correctly typed.
- **[FIXED]** Fixed multiple files upload, now it works as expected.
```

Sources: [packages/sdk/CHANGELOG.md:1-9](), [packages/middleware/CHANGELOG.md:1-9]()

## Documentation Integration

The changelogs are automatically integrated into the documentation site as part of the versioning process. The following diagram illustrates this integration:

```mermaid
flowchart TD
    A["packages/middleware/CHANGELOG.md"] --> B["copy via add-changelogs:middleware script"]
    B --> C["docs/content/3.middleware/4.reference/change-log.md"]
    
    D["packages/sdk/CHANGELOG.md"] --> E["copy via add-changelogs:sdk script"]
    E --> F["docs/content/4.sdk/5.reference/sdk-change-log.md"]
    
    G["packages/multistore/CHANGELOG.md"] --> H["copy via add-changelogs:multistore script"]
    H --> I["docs/content/3.middleware/4.reference/multistore/change-log.md"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
```

Sources: [docs/package.json:14-17]()

The `prepare:docs` script, which is called as part of the `changesets:version` command, runs the following:

```bash
cd docs && yarn install && yarn api-extract && yarn add-changelogs
```

The `add-changelogs` script then calls individual scripts to copy each package's CHANGELOG.md file to the appropriate location in the documentation site.

Sources: [package.json:14](), [docs/package.json:17]()

## Package-Specific Changelog Management

Individual packages in the monorepo can also have their own changelog management scripts, which are used for package-specific operations. For example, the SDK package defines:

```json
"changesets:version": "yarn changeset version && YARN_ENABLE_IMMUTABLE_INSTALLS=false yarn install",
"changesets:publish": "yarn run build && yarn changeset publish"
```

These scripts are generally used for independent package releases, while the root scripts manage coordinated releases across multiple packages.

Sources: [packages/sdk/package.json:19-20](), [packages/middleware/package.json:19-20]()

## Best Practices

When working with the changelog management system:

1. **Always create changesets**: For any feature, bugfix, or refactoring, create appropriate changeset files.
2. **Use consistent tags**: Use consistent tags like `[ADDED]`, `[CHANGED]`, `[FIXED]`, etc. at the beginning of change descriptions.
3. **Include code examples**: For API changes, include code examples to show how to use new features or adapt to breaking changes.
4. **Describe breaking changes clearly**: For major version bumps, clearly describe what has changed and how to migrate.
5. **Review generated changelogs**: After running `changesets:version`, review the generated changelog entries to ensure they accurately describe the changes.

## Troubleshooting

If you encounter issues with the changelog management system:

1. **Missing changelog entries**: Ensure you've created changesets using the `changeset` command.
2. **Incorrect version bumps**: Review your changeset type classifications (major/minor/patch).
3. **Changelog not updating in docs**: Check that the `prepare:docs` script is running correctly and the file paths are correct.