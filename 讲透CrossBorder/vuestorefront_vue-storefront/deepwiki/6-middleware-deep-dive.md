<!-- source: DeepWiki mcp.deepwiki.com · repo vuestorefront/vue-storefront · page 6 Middleware Deep Dive · fetched 2026-11-17 -->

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

