<!-- source: DeepWiki mcp.deepwiki.com · repo vuestorefront/vue-storefront · page 5 SDK Deep Dive · fetched 2026-11-17 -->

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

