<!-- source: DeepWiki mcp.deepwiki.com · repo vercel/commerce · page 2 Commerce Integration · fetched 2026-11-17 -->

# Commerce Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [app/layout.tsx](app/layout.tsx)
- [app/sitemap.ts](app/sitemap.ts)
- [components/cart/actions.ts](components/cart/actions.ts)
- [components/cart/add-to-cart.tsx](components/cart/add-to-cart.tsx)
- [components/cart/delete-item-button.tsx](components/cart/delete-item-button.tsx)
- [components/cart/edit-item-quantity-button.tsx](components/cart/edit-item-quantity-button.tsx)
- [components/icons/logo.tsx](components/icons/logo.tsx)
- [lib/shopify/index.ts](lib/shopify/index.ts)
- [lib/type-guards.ts](lib/type-guards.ts)
- [lib/utils.ts](lib/utils.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This document provides a technical overview of how Next.js Commerce integrates with e-commerce platforms, focusing primarily on the Shopify integration. It explains the architecture, data flows, and key components that enable product retrieval, cart management, and checkout functionality.

For information about specific Shopify API implementation details, see [Shopify API Integration](#2.1).

## 1. Integration Architecture

The commerce integration layer connects the Next.js application with Shopify's APIs, enabling product retrieval, cart management, and checkout functionality. The architecture follows a modular approach where the e-commerce provider can be swapped out while maintaining the same interface.

```mermaid
flowchart TB
    subgraph "Next.js Commerce Application"
        ServerComponents["Server Components"]
        ServerActions["Server Actions"]
        ClientComponents["Client Components"]
        
        subgraph "Commerce Provider Layer"
            direction LR
            ShopifyLib["lib/shopify/index.ts"]
            CartActions["components/cart/actions.ts"]
            DataFetching["Data Fetching Functions"]
            DataTransform["Data Transformation"]
            CartMutations["Cart Mutation Functions"]
        end
        
        subgraph "Cache System"
            NextCache["Next.js Cache"]
            RevalidationHandler["Revalidation Handler"]
        end
    end
    
    subgraph "External APIs"
        ShopifyAPI["Shopify Storefront API"]
        ShopifyWebhooks["Shopify Webhooks"]
    end
    
    ServerComponents --> ShopifyLib
    ServerActions --> CartActions
    ClientComponents --> ServerActions
    
    ShopifyLib --> DataFetching
    ShopifyLib --> CartMutations
    ShopifyLib --> DataTransform
    
    CartActions --> CartMutations
    DataFetching --> ShopifyAPI
    CartMutations --> ShopifyAPI
    
    ShopifyAPI -.-> NextCache
    ShopifyWebhooks --> RevalidationHandler
    RevalidationHandler --> NextCache
```

Sources: [lib/shopify/index.ts:1-502](), [components/cart/actions.ts:1-107]()

## 2. Key Components

### 2.1 Core Integration Client

The `shopifyFetch` function serves as the central API client for all Shopify communications, handling authentication, error management, and data transformation.

```mermaid
classDiagram
    class shopifyFetch {
        +headers: HeadersInit
        +query: string
        +variables: object
        +fetch(endpoint)
        +handleErrors()
        +returnResponse()
    }
    
    class DataFetchers {
        +getProducts()
        +getProduct(handle)
        +getCollection(handle)
        +getCollections()
        +getCart()
    }
    
    class CartOperations {
        +createCart()
        +addToCart(lines)
        +removeFromCart(lineIds)
        +updateCart(lines)
    }
    
    class DataTransformers {
        +reshapeProduct()
        +reshapeProducts()
        +reshapeCart()
        +reshapeCollection()
        +reshapeCollections()
    }
    
    class RevalidationHandler {
        +revalidate(req)
        +handleProductWebhooks()
        +handleCollectionWebhooks()
    }
    
    shopifyFetch <-- DataFetchers
    shopifyFetch <-- CartOperations
    DataFetchers --> DataTransformers
    CartOperations --> DataTransformers
    RevalidationHandler --> DataFetchers
```

Sources: [lib/shopify/index.ts:61-119]()

### 2.2 Data Transformation Layer

The application transforms Shopify's API responses into a more application-friendly structure through a series of reshaping functions.

| Original Shopify Data | Transformation Function | Application Data |
|-----------------------|-------------------------|------------------|
| ShopifyProduct        | reshapeProduct          | Product          |
| ShopifyCollection     | reshapeCollection       | Collection       |
| ShopifyCart           | reshapeCart             | Cart             |
| Connection\<T\>       | removeEdgesAndNodes     | T[]              |

Sources: [lib/shopify/index.ts:121-214]()

## 3. Data Flow Patterns

### 3.1 Product and Collection Data Flow

The application uses Next.js cache with tags for efficient data storage and revalidation.

```mermaid
sequenceDiagram
    participant SC as "Server Component"
    participant SL as "lib/shopify"
    participant Cache as "Next.js Cache"
    participant API as "Shopify API"
    
    SC->>SL: getProduct(handle)
    SL->>Cache: Check cache with TAGS.products
    
    alt Cache hit
        Cache-->>SL: Return cached data
    else Cache miss
        SL->>API: shopifyFetch(getProductQuery)
        API-->>SL: Return product data
        SL->>SL: reshapeProduct()
        SL->>Cache: Store with cache tag
    end
    
    SL-->>SC: Return formatted product
    
    note over API, Cache: Later: Product Update Event
    API->>SL: Webhook (product update)
    SL->>Cache: revalidateTag(TAGS.products)
    note right of Cache: Cache invalidated
```

Sources: [lib/shopify/index.ts:286-364](), [lib/shopify/index.ts:406-461]()

### 3.2 Cart Management Flow

The cart management system uses cookies to maintain state and server actions for operations.

```mermaid
sequenceDiagram
    participant Client as "Client Component"
    participant SA as "Server Actions"
    participant SL as "lib/shopify"
    participant API as "Shopify API"
    participant Cookies as "Cookies Storage"
    
    note over Client, API: Cart Creation Flow
    SA->>SL: createCart()
    SL->>API: shopifyFetch(createCartMutation)
    API-->>SL: Return new cart
    SL->>Cookies: Set cartId cookie
    
    note over Client, API: Add to Cart Flow
    Client->>SA: addItem(variantId)
    SA->>Cookies: Get cartId
    SA->>SL: addToCart(merchandiseId, quantity)
    SL->>API: shopifyFetch(addToCartMutation)
    API-->>SL: Return updated cart
    SL-->>SA: Return result
    SA->>SA: revalidateTag(TAGS.cart)
    SA-->>Client: Update UI
    
    note over Client, API: Checkout Flow
    Client->>SA: redirectToCheckout()
    SA->>SL: getCart()
    SL-->>SA: Return cart with checkoutUrl
    SA-->>Client: Redirect to Shopify checkout
```

Sources: [components/cart/actions.ts:1-107](), [lib/shopify/index.ts:216-284]()

## 4. Client-Side Integration

The application uses React Server Components with client islands for interactive elements like the cart.

```mermaid
flowchart TB
    subgraph "Client Components"
        AddToCart["AddToCart"]
        EditQuantity["EditItemQuantityButton"]
        DeleteItem["DeleteItemButton"]
        CartContext["CartProvider"]
    end
    
    subgraph "Server Actions"
        AddItemAction["addItem()"]
        RemoveItemAction["removeItem()"]
        UpdateItemAction["updateItemQuantity()"]
        CheckoutAction["redirectToCheckout()"]
    end
    
    subgraph "Shopify Integration"
        AddToCartFunc["addToCart()"]
        RemoveFromCartFunc["removeFromCart()"]
        UpdateCartFunc["updateCart()"]
        GetCartFunc["getCart()"]
    end
    
    CartContext -- "Context Provider" --> AddToCart
    CartContext -- "Context Provider" --> EditQuantity
    CartContext -- "Context Provider" --> DeleteItem
    
    AddToCart --> AddItemAction
    EditQuantity --> UpdateItemAction
    DeleteItem --> RemoveItemAction
    
    AddItemAction --> AddToCartFunc
    RemoveItemAction --> RemoveFromCartFunc
    UpdateItemAction --> UpdateCartFunc
    UpdateItemAction --> RemoveFromCartFunc
    CheckoutAction --> GetCartFunc
    
    AddToCartFunc --> "Shopify API"
    RemoveFromCartFunc --> "Shopify API"
    UpdateCartFunc --> "Shopify API"
    GetCartFunc --> "Shopify API"
```

Sources: [components/cart/add-to-cart.tsx:1-94](), [components/cart/edit-item-quantity-button.tsx:1-61](), [components/cart/delete-item-button.tsx:1-39](), [app/layout.tsx:1-47]()

## 5. Environment Configuration

The integration requires several environment variables for connection to Shopify:

| Variable | Purpose | Example |
|----------|---------|---------|
| SHOPIFY_STORE_DOMAIN | Your Shopify store domain | `your-store.myshopify.com` |
| SHOPIFY_STOREFRONT_ACCESS_TOKEN | Access token for Storefront API | `shpat_123...` |
| SHOPIFY_REVALIDATION_SECRET | Secret for validating webhooks | `random-string` |

The application validates these environment variables at runtime to ensure proper configuration.

```mermaid
flowchart LR
    subgraph "Environment Variables"
        StoreDomain["SHOPIFY_STORE_DOMAIN"]
        AccessToken["SHOPIFY_STOREFRONT_ACCESS_TOKEN"]
        RevalidationSecret["SHOPIFY_REVALIDATION_SECRET"]
    end
    
    subgraph "Integration Components"
        ShopifyFetch["shopifyFetch()"]
        RevalidateHandler["revalidate()"]
    end
    
    StoreDomain --> ShopifyFetch
    AccessToken --> ShopifyFetch
    RevalidationSecret --> RevalidateHandler
    
    subgraph "Validation"
        ValidateEnv["validateEnvironmentVariables()"]
    end
    
    ValidateEnv -- "Checks existence" --> StoreDomain
    ValidateEnv -- "Checks existence" --> AccessToken
    ValidateEnv -- "Validates format" --> StoreDomain
```

Sources: [lib/utils.ts:22-51](), [.env.example:1-6](), [lib/shopify/index.ts:61-65]()

## 6. Revalidation System

The application implements a webhook-based revalidation system to keep product and collection data fresh.

```mermaid
flowchart LR
    subgraph "Shopify"
        ProductUpdate["Product Update"]
        CollectionUpdate["Collection Update"]
    end
    
    subgraph "Next.js Commerce"
        WebhookEndpoint["Revalidation Endpoint"]
        RevalidateFunction["revalidate()"]
        CacheTags["Cache Tags"]
    end
    
    ProductUpdate -- "Triggers webhook" --> WebhookEndpoint
    CollectionUpdate -- "Triggers webhook" --> WebhookEndpoint
    
    WebhookEndpoint -- "Verifies secret" --> RevalidateFunction
    RevalidateFunction -- "Invalidates product tag" --> CacheTags
    RevalidateFunction -- "Invalidates collection tag" --> CacheTags
    
    CacheTags -- "Triggers refetch" --> "Data Fetching Functions"
```

Sources: [lib/shopify/index.ts:463-501]()

## 7. Integration with Site Generation

The commerce integration is used to generate dynamic routes and sitemaps based on product and collection data.

```mermaid
flowchart TB
    subgraph "Commerce Integration"
        GetProducts["getProducts()"]
        GetCollections["getCollections()"]
        GetPages["getPages()"]
    end
    
    subgraph "Site Generation"
        SitemapGenerator["sitemap.ts"]
        Routes["Dynamic Routes"]
    end
    
    GetProducts --> SitemapGenerator
    GetCollections --> SitemapGenerator
    GetPages --> SitemapGenerator
    
    SitemapGenerator -- "Generates URLs" --> "Sitemap XML"
    GetProducts -- "Provides slugs" --> Routes
    GetCollections -- "Provides paths" --> Routes
```

Sources: [app/sitemap.ts:1-52]()

## 8. Summary

The commerce integration layer in Next.js Commerce provides a robust, modular approach to connecting with e-commerce platforms. The current implementation focuses on Shopify, with well-defined interfaces that could be adapted for other providers.

The key strengths of this architecture include:

1. Clean separation between UI components and commerce functionality
2. Efficient data fetching with Next.js cache
3. Webhooks for keeping data fresh
4. Typesafe integration with comprehensive error handling
5. Support for both server components and client interactivity

By understanding this integration architecture, developers can efficiently maintain the existing Shopify implementation or create adaptations for other commerce platforms.

---

