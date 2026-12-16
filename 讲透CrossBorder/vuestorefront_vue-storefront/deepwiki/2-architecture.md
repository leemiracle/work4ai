<!-- source: DeepWiki mcp.deepwiki.com · repo vuestorefront/vue-storefront · page 2 Architecture · fetched 2026-11-17 -->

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

