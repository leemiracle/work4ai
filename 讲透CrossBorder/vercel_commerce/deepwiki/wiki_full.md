# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [app/sitemap.ts](app/sitemap.ts)
- [components/icons/logo.tsx](components/icons/logo.tsx)
- [lib/type-guards.ts](lib/type-guards.ts)
- [lib/utils.ts](lib/utils.ts)
- [package.json](package.json)

</details>



Next.js Commerce is a high-performance, server-rendered e-commerce template built with the Next.js App Router framework. This document provides a comprehensive introduction to the codebase, its architecture, and key functionality. For detailed information about specific subsystems, refer to their respective documentation pages.

## Purpose and Scope

Next.js Commerce serves as a reference implementation and starting point for building modern e-commerce applications. It demonstrates best practices for creating performant, server-rendered e-commerce experiences using Next.js and React server components. While designed to work with multiple commerce providers, Vercel actively maintains the Shopify integration as the primary reference implementation.

This document covers:
- The high-level architecture of the application
- Key technologies and patterns used
- Commerce provider integration approach
- Core functionality overview

For specific details on Shopify integration, see [Commerce Integration](#2) and [Shopify API Integration](#2.1).

## Key Features

- **Server-first architecture**: Leverages React Server Components and Server Actions for optimal performance
- **Modern React patterns**: Uses the latest React 19 features including Suspense and useOptimistic
- **Commerce provider integration**: Primarily designed for Shopify with an extensible architecture
- **Performance-optimized**: Implements efficient data fetching and caching strategies
- **Responsive design**: Mobile-friendly interface built with Tailwind CSS

Sources: [README.md:5-7](), [package.json:11-19]()

## System Architecture

### High-Level Architecture

```mermaid
flowchart TB
    subgraph "Client"
        Browser["Web Browser"]
    end

    subgraph "Next.js Commerce Application"
        NextJS["Next.js Framework"]
        ServerComponents["Server Components"]
        ClientComponents["Client Components"]
        ServerActions["Server Actions"]
        Cache["Next.js Cache"]
        
        NextJS --> ServerComponents
        NextJS --> ClientComponents
        NextJS --> ServerActions
        ServerComponents --> Cache
        ServerActions --> Cache
    end

    subgraph "Data Management"
        Products["Product Data"]
        Collections["Collections"]
        Cart["Cart System"]
        Search["Search"]
    end

    subgraph "Shopify Integration"
        ShopifyAPI["Shopify Storefront API"]
        Webhooks["Shopify Webhooks"]
    end

    Browser <--> NextJS
    ServerComponents --> Products
    ServerComponents --> Collections
    ServerActions --> Cart
    ServerComponents --> Search
    
    Products <--> ShopifyAPI
    Collections <--> ShopifyAPI
    Cart <--> ShopifyAPI
    Webhooks --> Cache
```

The architecture follows a server-first approach, where server components fetch data from the Shopify API and render content on the server. Client components handle interactive elements, while server actions manage operations like cart modifications. The Next.js cache system ensures data remains fresh through revalidation triggered by Shopify webhooks.

Sources: [app/sitemap.ts:1-2](), [lib/utils.ts:22-51](), [README.md:5-7]()

### Component Architecture

```mermaid
flowchart TB
    subgraph "Layout Structure"
        RootLayout["Root Layout"]
        NavBar["Navigation Bar"]
        Footer["Footer"]
        Cart["Cart Modal"]
    end

    subgraph "Page Components"
        HomePage["Home Page"]
        ProductPage["Product Page"]
        CollectionPage["Collection Page"]
        SearchPage["Search Page"]
    end

    subgraph "Core Features"
        ProductGrid["Product Grid"] 
        ProductDetails["Product Details"]
        CartSystem["Cart System"]
        SearchSystem["Search System"]
    end

    RootLayout --> NavBar
    RootLayout --> Footer
    RootLayout --> Cart
    
    HomePage --> ProductGrid
    ProductPage --> ProductDetails
    CollectionPage --> ProductGrid
    SearchPage --> ProductGrid
    SearchPage --> SearchSystem
    
    ProductDetails --> CartSystem
```

The application uses a hierarchical component structure with a root layout containing navigation and footer elements. Different page types share common components like the product grid, while specialized components handle product details and cart functionality.

Sources: [components/icons/logo.tsx:3-16](), [README.md:5-7]()

## Technology Stack

Next.js Commerce utilizes modern web technologies to deliver a performant e-commerce experience:

| Category | Technologies |
|----------|--------------|
| **Framework** | Next.js 15.3.0-canary.13 |
| **UI Library** | React 19.0.0 |
| **Styling** | Tailwind CSS 4.0.14 |
| **Language** | TypeScript 5.8.2 |
| **Development** | Turbopack |
| **UI Components** | Headless UI, Heroicons |
| **Notifications** | Sonner |

The application leverages cutting-edge features from both Next.js and React, including:

- React Server Components for server-rendered content
- Server Actions for data mutations
- Suspense for loading states
- App Router for file-based routing

Sources: [package.json:11-32](), [README.md:7]()

## Commerce Provider Integration

Next.js Commerce is designed to work with various e-commerce platforms, with Shopify being the primary supported provider. The architecture allows for swapping the commerce integration layer while maintaining the same frontend experience.

```mermaid
flowchart LR
    subgraph "Commerce Providers"
        Shopify["Shopify (primary)"]
        BigCommerce["BigCommerce"]
        OtherProviders["Other Providers"]
    end
    
    subgraph "Integration Layer"
        LibShopify["lib/shopify"]
        DataFetching["Data Fetching"]
        DataTransformation["Data Transformation"]
        CartOperations["Cart Operations"]
        Webhooks["Webhook Handling"]
    end
    
    subgraph "Application"
        ServerComponents["Server Components"]
        ServerActions["Server Actions"]
        UIComponents["UI Components"]
    end
    
    Shopify <--> LibShopify
    BigCommerce -.- IntegrationLayer["Alternative Integration"]
    OtherProviders -.- IntegrationLayer
    
    LibShopify --> DataFetching
    LibShopify --> DataTransformation
    LibShopify --> CartOperations
    LibShopify --> Webhooks
    
    DataFetching --> ServerComponents
    DataTransformation --> ServerComponents
    CartOperations --> ServerActions
    Webhooks --> ServerComponents
    
    ServerComponents --> UIComponents
    ServerActions --> UIComponents
```

The integration layer abstracts the commerce provider's API, providing standardized methods for fetching products, collections, and managing cart operations. This allows the frontend to remain consistent regardless of the underlying commerce platform.

Sources: [README.md:13-31](), [lib/utils.ts:22-51]()

## Environment Configuration

The application requires several environment variables to function correctly:

| Variable | Purpose |
|----------|---------|
| `SHOPIFY_STORE_DOMAIN` | Domain of your Shopify store |
| `SHOPIFY_STOREFRONT_ACCESS_TOKEN` | API token for Shopify Storefront API access |
| `SHOPIFY_REVALIDATION_SECRET` | Secret for secure webhook revalidation |
| `COMPANY_NAME` | Company name displayed in the application |
| `SITE_NAME` | Site name displayed in the application |

These variables are validated on startup to ensure the application can connect to Shopify properly.

Sources: [.env.example:1-6](), [lib/utils.ts:22-51]()

## Getting Started

To run Next.js Commerce locally:

1. Clone the repository
2. Configure environment variables (using Vercel CLI or a local `.env` file)
3. Install dependencies: `pnpm install`
4. Start the development server: `pnpm dev`

The application will be available at http://localhost:3000.

Sources: [package.json:3-10](), [README.md:46-61]()

## Core Functionality

The application provides essential e-commerce functionality:

- **Product browsing**: View products, collections, and search results
- **Product details**: Examine product information and select variants
- **Shopping cart**: Add, remove, and update quantities of items
- **Checkout**: Process orders through the Shopify checkout system

Each of these features is built using a combination of server components for data fetching and client components for interactivity, with server actions handling data mutations.

Sources: [app/sitemap.ts:1-52](), [README.md:5-7]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.vscode/settings.json](.vscode/settings.json)
- [README.md](README.md)
- [app/[page]/layout.tsx](app/[page]/layout.tsx)
- [app/api/revalidate/route.ts](app/api/revalidate/route.ts)
- [app/layout.tsx](app/layout.tsx)
- [app/page.tsx](app/page.tsx)
- [app/search/children-wrapper.tsx](app/search/children-wrapper.tsx)
- [app/search/layout.tsx](app/search/layout.tsx)
- [app/search/loading.tsx](app/search/loading.tsx)
- [app/sitemap.ts](app/sitemap.ts)
- [components/cart/actions.ts](components/cart/actions.ts)
- [components/cart/add-to-cart.tsx](components/cart/add-to-cart.tsx)
- [components/cart/delete-item-button.tsx](components/cart/delete-item-button.tsx)
- [components/cart/edit-item-quantity-button.tsx](components/cart/edit-item-quantity-button.tsx)
- [components/cart/modal.tsx](components/cart/modal.tsx)
- [components/icons/logo.tsx](components/icons/logo.tsx)
- [components/layout/footer.tsx](components/layout/footer.tsx)
- [components/layout/navbar/index.tsx](components/layout/navbar/index.tsx)
- [components/layout/navbar/mobile-menu.tsx](components/layout/navbar/mobile-menu.tsx)
- [components/layout/navbar/search.tsx](components/layout/navbar/search.tsx)
- [components/layout/search/filter/index.tsx](components/layout/search/filter/index.tsx)
- [components/layout/search/filter/item.tsx](components/layout/search/filter/item.tsx)
- [components/product/product-description.tsx](components/product/product-description.tsx)
- [lib/shopify/index.ts](lib/shopify/index.ts)
- [lib/type-guards.ts](lib/type-guards.ts)
- [lib/utils.ts](lib/utils.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This document provides a comprehensive overview of the Next.js Commerce architecture, explaining how the different components of the system interact with each other to create a high-performance e-commerce storefront. For information about specific technologies used, see [Technology Stack](#1.2).

## Core Architecture

Next.js Commerce follows a modern web application architecture built on Next.js 15, leveraging React Server Components, Client Components, and Server Actions to create a performant e-commerce experience.

```mermaid
flowchart TB
    subgraph "Client"
        Browser["Web Browser"]
    end
    
    subgraph "Next.js Application"
        NextJS["Next.js Framework"]
        ServerComponents["Server Components"]
        ClientComponents["Client Components"]
        ServerActions["Server Actions"]
        Cache["Next.js Cache"]
        
        NextJS --> ServerComponents
        NextJS --> ClientComponents
        NextJS --> ServerActions
        NextJS --- Cache
    end
    
    subgraph "Commerce Provider"
        ShopifyAPI["Shopify API Layer\n(lib/shopify/index.ts)"]
        StorefrontAPI["Shopify Storefront API"]
        WebhooksAPI["Shopify Webhooks"]
    end
    
    Browser <--> NextJS
    ServerComponents --> ShopifyAPI
    ServerActions --> ShopifyAPI
    ShopifyAPI <--> StorefrontAPI
    WebhooksAPI --> NextJS
```

Sources: [lib/shopify/index.ts](), [app/layout.tsx](), [components/cart/actions.ts]()

The architecture consists of three main layers:

1. **Frontend Layer**: Next.js application with server components for rendering and client components for interactivity
2. **Commerce Layer**: Integration with Shopify through the library in `lib/shopify`
3. **Data Layer**: Shopify Storefront API as the data backend

## Application Structure

The application follows the Next.js App Router convention with the following structure:

```
app/                    # App Router pages and layouts
  layout.tsx            # Root layout with CartProvider
  page.tsx              # Home page
  product/[handle]/     # Product detail pages
  search/               # Search and collection pages
  api/                  # API routes
    revalidate/         # Webhook endpoint for cache invalidation
components/             # Reusable React components
  cart/                 # Cart-related components
    actions.ts          # Server actions for cart operations
    modal.tsx           # Cart modal UI
    add-to-cart.tsx     # Add to cart button
  layout/               # Layout components (navbar, footer)
  product/              # Product-related components
lib/                    # Utility functions and shared code
  shopify/              # Shopify integration
    index.ts            # Main API functions
    types.ts            # TypeScript types
    queries/            # GraphQL queries
    mutations/          # GraphQL mutations
```

Sources: [app/layout.tsx](), [app/page.tsx](), [components/cart/modal.tsx](), [lib/shopify/index.ts]()

## Server vs. Client Components

The application strategically uses a mix of Server and Client Components:

```mermaid
flowchart TB
    subgraph "Server Components"
        direction LR
        RootLayout["RootLayout\n(app/layout.tsx)"]
        Navbar["Navbar\n(components/layout/navbar/index.tsx)"]
        Footer["Footer\n(components/layout/footer.tsx)"]
        Pages["Page Components\n(app/*.tsx)"]
    end
    
    subgraph "Client Components"
        direction LR
        CartModal["CartModal\n(components/cart/modal.tsx)"]
        AddToCart["AddToCart\n(components/cart/add-to-cart.tsx)"]
        Search["Search\n(components/layout/navbar/search.tsx)"]
        MobileMenu["MobileMenu\n(components/layout/navbar/mobile-menu.tsx)"]
        EditQuantity["EditItemQuantityButton\n(components/cart/edit-item-quantity-button.tsx)"]
        DeleteItem["DeleteItemButton\n(components/cart/delete-item-button.tsx)"]
    end
    
    RootLayout --> Navbar
    RootLayout --> Pages
    RootLayout --> Footer
    
    Navbar --> CartModal
    Navbar --> Search
    Navbar --> MobileMenu
    
    CartModal --> EditQuantity
    CartModal --> DeleteItem
    
    Pages --> AddToCart
```

Sources: [app/layout.tsx](), [components/layout/navbar/index.tsx](), [components/cart/modal.tsx](), [components/cart/add-to-cart.tsx]()

### Server Components
- Used for static content and data fetching
- Render on the server and stream HTML to the client
- Examples: `Navbar`, `Footer`, and all page components in the `app` directory

### Client Components
- Used for interactive elements that require client-side state
- Marked with the `'use client'` directive at the top of the file
- Examples: `CartModal`, `AddToCart`, and form components

## Shopify Integration Architecture

The Shopify integration is centralized in the `lib/shopify/index.ts` file, which provides a unified interface to the Shopify Storefront API:

```mermaid
flowchart TB
    subgraph "Application Components"
        ServerComponents["Server Components"]
        ServerActions["Server Actions\n(components/cart/actions.ts)"]
    end
    
    subgraph "Shopify Integration Layer (lib/shopify/index.ts)"
        ShopifyFetch["shopifyFetch()"]
        
        subgraph "Product Functions"
            GetProduct["getProduct()"]
            GetProducts["getProducts()"]
            GetProductRecommendations["getProductRecommendations()"]
        end
        
        subgraph "Collection Functions"
            GetCollection["getCollection()"]
            GetCollections["getCollections()"]
            GetCollectionProducts["getCollectionProducts()"]
        end
        
        subgraph "Cart Functions"
            CreateCart["createCart()"]
            GetCart["getCart()"]
            AddToCart["addToCart()"]
            RemoveFromCart["removeFromCart()"]
            UpdateCart["updateCart()"]
        end
        
        subgraph "Data Transformation"
            ReshapeProduct["reshapeProduct()"]
            ReshapeCart["reshapeCart()"]
            ReshapeCollection["reshapeCollection()"]
        end
        
        RevalidateFunction["revalidate()"]
    end
    
    StorefrontAPI["Shopify Storefront API"]
    WebhookEndpoint["Webhook Endpoint\n(app/api/revalidate/route.ts)"]
    
    ServerComponents --> GetProduct
    ServerComponents --> GetCollection
    ServerComponents --> GetProducts
    
    ServerActions --> CreateCart
    ServerActions --> AddToCart
    ServerActions --> RemoveFromCart
    ServerActions --> UpdateCart
    
    GetProduct --> ShopifyFetch
    GetCollection --> ShopifyFetch
    GetProducts --> ShopifyFetch
    CreateCart --> ShopifyFetch
    AddToCart --> ShopifyFetch
    RemoveFromCart --> ShopifyFetch
    UpdateCart --> ShopifyFetch
    
    ShopifyFetch --> StorefrontAPI
    
    GetProduct --> ReshapeProduct
    GetCart --> ReshapeCart
    GetCollection --> ReshapeCollection
    
    WebhookEndpoint --> RevalidateFunction
```

Sources: [lib/shopify/index.ts](), [app/api/revalidate/route.ts]()

The Shopify integration layer consists of:

1. **`shopifyFetch()`**: Core function that handles all GraphQL requests to the Shopify Storefront API
2. **Data fetching functions**: `getProduct()`, `getProducts()`, `getCollection()`, etc.
3. **Cart functions**: `createCart()`, `addToCart()`, `removeFromCart()`, etc.
4. **Data transformation functions**: `reshapeProduct()`, `reshapeCart()`, etc.
5. **Revalidation handler**: `revalidate()` function for handling Shopify webhooks

## Data Flow and Caching

Next.js Commerce uses a sophisticated data flow and caching strategy:

```mermaid
sequenceDiagram
    participant Browser as Browser
    participant SC as Server Component
    participant Cache as Next.js Cache
    participant Shopify as "shopifyFetch()"
    participant API as Shopify API
    
    Browser->>SC: Request page
    SC->>Cache: Check cache (cacheTag, cacheLife)
    
    alt Cache hit
        Cache-->>SC: Return cached data
    else Cache miss
        SC->>Shopify: getProduct(), getCollection(), etc.
        Shopify->>API: GraphQL request
        API-->>Shopify: Return data
        Shopify->>Shopify: reshapeProduct(), reshapeCart(), etc.
        Shopify-->>SC: Return transformed data
        SC->>Cache: Store with cache tag
    end
    
    SC-->>Browser: Render page with data
    
    Note over API,Cache: Later: Shopify webhook triggers revalidation
    API->>Cache: revalidateTag(TAGS.products)
    Cache->>Cache: Invalidate tagged data
```

Sources: [lib/shopify/index.ts:71-119](), [lib/shopify/index.ts:406-419](), [lib/shopify/index.ts:463-501]()

### Caching Strategy

The application leverages Next.js's caching capabilities:

```typescript
export async function getProduct(handle: string): Promise<Product | undefined> {
  'use cache';
  cacheTag(TAGS.products);
  cacheLife('days');
  
  // Fetch and return product
}
```

Key elements:
- `'use cache'` directive enables caching for the function
- `cacheTag()` applies tags to cached data for selective revalidation
- `cacheLife()` specifies how long data should be cached
- `revalidateTag()` invalidates cache when data changes

## Cart System Architecture

The cart system uses a combination of client-side context, server actions, and the Shopify API:

```mermaid
flowchart TB
    subgraph "Client Components"
        CartModal["CartModal\n(components/cart/modal.tsx)"]
        AddToCart["AddToCart\n(components/cart/add-to-cart.tsx)"]
        DeleteButton["DeleteItemButton\n(components/cart/delete-item-button.tsx)"]
        EditQuantity["EditItemQuantityButton\n(components/cart/edit-item-quantity-button.tsx)"]
    end
    
    subgraph "State Management"
        CartProvider["CartProvider\n(app/layout.tsx)"]
        CartContext["useCart() hook"]
        Cookies["Browser Cookies\n(cartId)"]
    end
    
    subgraph "Server Actions"
        AddItem["addItem()\n(components/cart/actions.ts)"]
        RemoveItem["removeItem()\n(components/cart/actions.ts)"]
        UpdateQuantity["updateItemQuantity()\n(components/cart/actions.ts)"]
        CreateCartAction["createCartAndSetCookie()\n(components/cart/actions.ts)"]
    end
    
    subgraph "Shopify API"
        ShopifyCart["Cart Functions\n(lib/shopify/index.ts)"]
        CreateCart["createCart()"]
        AddToCartAPI["addToCart()"]
        RemoveFromCartAPI["removeFromCart()"]
        UpdateCartAPI["updateCart()"]
    end
    
    CartProvider --> CartContext
    CartContext --> Cookies
    
    CartModal --> CartContext
    AddToCart --> CartContext
    DeleteButton --> CartContext
    EditQuantity --> CartContext
    
    CartContext --> AddItem
    CartContext --> RemoveItem
    CartContext --> UpdateQuantity
    CartContext --> CreateCartAction
    
    AddItem --> AddToCartAPI
    RemoveItem --> RemoveFromCartAPI
    UpdateQuantity --> UpdateCartAPI
    CreateCartAction --> CreateCart
    
    ShopifyCart --> CreateCart
    ShopifyCart --> AddToCartAPI
    ShopifyCart --> RemoveFromCartAPI
    ShopifyCart --> UpdateCartAPI
```

Sources: [app/layout.tsx:30-32](), [components/cart/actions.ts](), [components/cart/modal.tsx](), [components/cart/add-to-cart.tsx]()

### Key components:

1. **CartProvider**: Set up in the root layout to provide cart context to all components
2. **useCart hook**: Provides access to cart state and methods
3. **Server Actions**: Functions that run on the server to handle cart operations
4. **Optimistic Updates**: UI updates immediately while server request is in progress
5. **Cart ID Cookie**: Stores the cart ID for persistence between sessions

### Typical cart interaction flow:

1. User clicks "Add to Cart" button
2. UI updates optimistically to show item in cart
3. Server action calls Shopify API to add item to cart
4. Cart state is updated with the response from Shopify
5. Cart ID is stored in a cookie for persistent sessions

## UI Component Architecture

The UI is built with a modular component architecture:

```mermaid
flowchart TB
    subgraph "Layout Structure"
        RootLayout["RootLayout\n(app/layout.tsx)"]
        Navbar["Navbar\n(components/layout/navbar/index.tsx)"]
        Footer["Footer\n(components/layout/footer.tsx)"]
    end
    
    subgraph "Page Components"
        HomePage["HomePage\n(app/page.tsx)"]
        ProductPage["ProductPage\n(app/product/[handle]/page.tsx)"]
        SearchPage["SearchPage\n(app/search/page.tsx)"]
    end
    
    subgraph "Cart Components"
        CartModal["CartModal\n(components/cart/modal.tsx)"]
        AddToCart["AddToCart\n(components/cart/add-to-cart.tsx)"]
        DeleteButton["DeleteItemButton\n(components/cart/delete-item-button.tsx)"]
        EditQuantity["EditItemQuantityButton\n(components/cart/edit-item-quantity-button.tsx)"]
    end
    
    subgraph "Product Components"
        ProductDescription["ProductDescription\n(components/product/product-description.tsx)"]
        Gallery["Gallery"]
        VariantSelector["VariantSelector"]
        ProductGrid["ProductGrid"]
        ProductCard["ProductCard"]
    end
    
    RootLayout --> Navbar
    RootLayout --> HomePage
    RootLayout --> ProductPage
    RootLayout --> SearchPage
    RootLayout --> Footer
    
    Navbar --> CartModal
    
    ProductPage --> ProductDescription
    ProductPage --> Gallery
    ProductDescription --> VariantSelector
    ProductDescription --> AddToCart
    
    HomePage --> ProductGrid
    SearchPage --> ProductGrid
    ProductGrid --> ProductCard
```

Sources: [app/layout.tsx](), [components/layout/navbar/index.tsx](), [components/product/product-description.tsx](), [components/cart/modal.tsx]()

## Revalidation Mechanism

Next.js Commerce uses Shopify webhooks to revalidate cached data when it changes:

```mermaid
sequenceDiagram
    participant Shopify as Shopify Admin
    participant Webhook as Webhook Endpoint
    participant Revalidate as revalidate()
    participant Cache as Next.js Cache
    
    Shopify->>Webhook: POST /api/revalidate
    Note over Webhook: app/api/revalidate/route.ts
    
    Webhook->>Revalidate: Forward request
    Note over Revalidate: lib/shopify/index.ts
    
    Revalidate->>Revalidate: Check x-shopify-topic header
    
    alt Collections update
        Revalidate->>Cache: revalidateTag(TAGS.collections)
    else Products update
        Revalidate->>Cache: revalidateTag(TAGS.products)
    end
    
    Revalidate-->>Webhook: Return 200 status
    Webhook-->>Shopify: Return 200 status
```

Sources: [lib/shopify/index.ts:463-501](), [app/api/revalidate/route.ts]()

The revalidation flow:

1. When a product or collection is updated in Shopify, a webhook is triggered
2. The webhook sends a POST request to `/api/revalidate`
3. The request is forwarded to the `revalidate()` function in `lib/shopify/index.ts`
4. The function checks the webhook topic to determine what data needs revalidation
5. It calls `revalidateTag()` with the appropriate tag (`TAGS.products` or `TAGS.collections`)
6. Next.js invalidates the cached data with that tag, ensuring fresh data on the next request

## Environment Configuration

The application requires several environment variables for connecting to Shopify:

| Environment Variable | Purpose |
|----------------------|---------|
| `SHOPIFY_STORE_DOMAIN` | The domain of your Shopify store |
| `SHOPIFY_STOREFRONT_ACCESS_TOKEN` | Access token for the Storefront API |
| `SHOPIFY_REVALIDATION_SECRET` | Secret key for validating webhooks |
| `SITE_NAME` | Name of your store to display in the UI |
| `COMPANY_NAME` | Company name used in footer |

Sources: [.env.example](), [lib/utils.ts:22-51]()

These variables are validated by the `validateEnvironmentVariables()` function in `lib/utils.ts` to ensure the application has all required configuration.

## Conclusion

Next.js Commerce features a well-structured architecture that leverages Next.js 15's advanced features:

1. **Server Components** for efficient data fetching and rendering
2. **Client Components** for interactive UI elements
3. **Server Actions** for data mutations
4. **Smart Caching** with targeted revalidation
5. **Shopify Integration** through a clean, centralized API layer

This architecture provides a solid foundation for building high-performance e-commerce applications with excellent user and developer experiences.

Sources: [lib/shopify/index.ts](), [app/layout.tsx](), [components/cart/actions.ts](), [components/cart/modal.tsx]()

---

# Page: Technology Stack

# Technology Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [tsconfig.json](tsconfig.json)

</details>



This document details the core technologies used in the Next.js Commerce project. It provides an overview of the primary frameworks, libraries, and tools that power the application's functionality. For information about how these technologies integrate with e-commerce platforms, see [Commerce Integration](#2).

## Core Technology Framework

Next.js Commerce is built on a modern JavaScript/TypeScript stack, emphasizing performance, developer experience, and type safety.

```mermaid
flowchart TB
    subgraph "Technology Stack"
        direction TB
        
        subgraph "Core Framework"
            NextJS["Next.js 15"]
            React["React 19"]
            TypeScript["TypeScript 5.8"]
        end
        
        subgraph "Styling"
            TailwindCSS["Tailwind CSS 4.0"]
            PostCSS["PostCSS 8.5"]
        end
        
        subgraph "UI Components"
            HeadlessUI["Headless UI 2.2"]
            Heroicons["Heroicons 2.2"]
            Geist["Geist 1.3.1"]
            CLSX["clsx 2.1.1"]
            Sonner["Sonner 2.0.1"]
        end
        
        subgraph "Development Tools"
            Turbopack["Turbopack"]
            Prettier["Prettier 3.5"]
        end
        
        NextJS --> React
        TypeScript --> NextJS
        TailwindCSS --> PostCSS
        NextJS --> TailwindCSS
    end
```

Sources: [package.json:11-20](), [package.json:21-33]()

## Next.js Framework

The application is built on Next.js 15, a React framework that provides:

- **Server Components**: Core rendering architecture that enables components to run on the server
- **Server Actions**: Backend functionality directly integrated with components
- **App Router**: File-system based routing system
- **Edge Runtime**: High-performance, low-latency execution environment
- **Built-in Caching**: Sophisticated caching system for performance optimization

The project specifically uses a canary version (15.3.0-canary.13), indicating it leverages cutting-edge Next.js features.

Sources: [package.json:16]()

## React

The application uses React 19.0.0, the latest major version of React, which brings:

- **Improved Server Components**: Enhanced support for components that render on the server
- **React Compiler**: Automatic performance optimizations
- **Actions**: Integrated API for handling user interactions and form submissions
- **Concurrent Rendering**: For improved user interface responsiveness

Sources: [package.json:17-18]()

## TypeScript

TypeScript 5.8.2 provides type safety throughout the codebase with a configuration that emphasizes:

- **Strict Type Checking**: With `strict: true` for maximum type safety
- **Safe Array Access**: Using `noUncheckedIndexedAccess` to prevent undefined errors
- **Modern JavaScript Support**: Targeting ES2015 with modern DOM library support
- **Incremental Builds**: For faster development with `incremental: true`

Sources: [tsconfig.json:1-28]()

## Styling and UI Framework

```mermaid
flowchart LR
    subgraph "UI Component Hierarchy"
        direction TB
        App["Next.js Commerce Application"]
        TailwindCSS["Tailwind CSS Layer"]
        ComponentLibraries["Component Libraries"]
        CustomComponents["Custom UI Components"]
        
        App --> TailwindCSS
        TailwindCSS --> ComponentLibraries
        TailwindCSS --> CustomComponents
        
        subgraph "Tailwind Plugins"
            ContainerQueries["Container Queries"]
            Typography["Typography"]
        end
        
        subgraph "External UI Libraries"
            HeadlessUI["Headless UI"]
            Heroicons["Heroicons"]
            Sonner["Sonner Toasts"]
        end
        
        TailwindCSS --> ContainerQueries
        TailwindCSS --> Typography
        ComponentLibraries --> HeadlessUI
        ComponentLibraries --> Heroicons
        ComponentLibraries --> Sonner
    end
```

### Tailwind CSS

The project uses Tailwind CSS 4.0.14, a utility-first CSS framework, with several plugins:

- **@tailwindcss/container-queries**: For component-specific responsive design
- **@tailwindcss/typography**: For rich text styling
- **@tailwindcss/postcss**: For PostCSS integration

Tailwind is configured with PostCSS 8.5.3 for processing and transforming CSS.

### UI Component Libraries

Several UI libraries enhance the application's interface:

- **Headless UI**: Unstyled, accessible UI components
- **Heroicons**: SVG icon set designed to work with Tailwind
- **Geist**: Font and design system components
- **Sonner**: Toast notification system
- **clsx**: Utility for constructing conditional class names

Sources: [package.json:12-19](), [package.json:22-31]()

## Development Tooling

```mermaid
flowchart TB
    subgraph "Development Workflow"
        direction LR
        DevCommand["npm run dev"]
        BuildCommand["npm run build"]
        StartCommand["npm run start"]
        TestCommand["npm run test"]
        
        DevCommand --> Turbopack["Turbopack"]
        BuildCommand --> NextBuild["Next.js Build"]
        TestCommand --> Prettier["Prettier Check"]
        
        Turbopack --> DevServer["Development Server"]
        NextBuild --> ProductionAssets["Production Assets"]
        StartCommand --> ProductionServer["Production Server"]
    end
```

The project uses several tools to enhance the development experience:

- **Turbopack**: An incremental bundler for faster development builds
- **Prettier**: Code formatter with Tailwind plugin for consistent code style
- **Scripts**:
  - `dev`: Starts development server with Turbopack
  - `build`: Creates production build
  - `start`: Runs production server
  - `prettier`: Formats code
  - `test`: Runs code checks

Sources: [package.json:3-10]()

## Technology Version Summary

| Technology | Version | Purpose |
|------------|---------|---------|
| Next.js | 15.3.0-canary.13 | React framework with server components |
| React | 19.0.0 | UI library |
| TypeScript | 5.8.2 | Type-safe JavaScript |
| Tailwind CSS | 4.0.14 | Utility-first CSS framework |
| Headless UI | 2.2.0 | Accessible UI components |
| Heroicons | 2.2.0 | Icon set |
| Sonner | 2.0.1 | Toast notifications |
| clsx | 2.1.1 | Conditional class names |
| Geist | 1.3.1 | Font/design system |
| PostCSS | 8.5.3 | CSS processor |
| Prettier | 3.5.3 | Code formatter |

Sources: [package.json:11-33]()

## Technology Integration Architecture

```mermaid
flowchart TB
    subgraph "Client"
        Browser["Web Browser"]
    end
    
    subgraph "Next.js Application"
        direction TB
        
        subgraph "Framework Layer"
            NextJS["Next.js 15"]
            Turbopack["Turbopack"]
            TypeScript["TypeScript"]
        end
        
        subgraph "Component Layer"
            ServerComponents["Server Components"]
            ClientComponents["Client Components"]
            ServerActions["Server Actions"]
        end
        
        subgraph "UI Layer"
            TailwindCSS["Tailwind CSS"]
            HeadlessUI["Headless UI"]
            CustomComponents["Custom Components"]
        end
        
        subgraph "Data Fetching"
            ShopifyLib["lib/shopify/index.ts"]
            APIRequests["API Requests"]
            DataTransformation["Data Transformation"]
        end
        
        NextJS --> ServerComponents
        NextJS --> ClientComponents
        NextJS --> ServerActions
        TypeScript --> ServerComponents
        TypeScript --> ClientComponents
        TypeScript --> ServerActions
        Turbopack --> NextJS
        
        ServerComponents --> TailwindCSS
        ClientComponents --> TailwindCSS
        TailwindCSS --> HeadlessUI
        TailwindCSS --> CustomComponents
        
        ServerComponents --> ShopifyLib
        ServerActions --> ShopifyLib
        ShopifyLib --> APIRequests
        APIRequests --> DataTransformation
    end
    
    subgraph "External Services"
        ShopifyAPI["Shopify Storefront API"]
    end
    
    Browser <--> NextJS
    APIRequests <--> ShopifyAPI
```

Sources: [package.json:1-34](), [tsconfig.json:1-28]()

The diagram above illustrates how the various technologies integrate within the Next.js Commerce application. The framework layer provides the foundation, with components built on top that utilize the UI libraries. Server components and actions interface with the Shopify API through dedicated library modules.

---

# Page: Commerce Integration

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

# Page: Shopify API Integration

# Shopify API Integration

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



This document details how Next.js Commerce communicates with Shopify's APIs to fetch and manage e-commerce data. It covers the core integration mechanisms, data transformation patterns, and key operations that power the storefront functionality.

## Table of Contents

- [Architecture Overview](#architecture-overview)
- [Core API Communication](#core-api-communication)
- [Data Models and Transformations](#data-models-and-transformations)
- [API Operations](#api-operations)
- [Server Actions Integration](#server-actions-integration)
- [Cache Management and Revalidation](#cache-management-and-revalidation)
- [Environment Configuration](#environment-configuration)

## Architecture Overview

The Shopify integration acts as the commerce provider layer in Next.js Commerce, connecting the application with Shopify's Storefront API. This integration provides all the necessary functionality to display products, manage collections, handle shopping carts, and process checkout operations.

```mermaid
flowchart TB
    subgraph "Next.js Commerce Application"
        NextJS["Next.js App Router"]
        ServerComponents["Server Components"]
        ServerActions["Server Actions"]
        ClientComponents["Client Components"]
    end

    subgraph "Shopify Integration Layer"
        direction TB
        ShopifyLib["lib/shopify/index.ts"]
        CartActions["components/cart/actions.ts"]
        
        ShopifyFetch["shopifyFetch()"]
        DataTransformers["Data Transformers"]
        
        subgraph "API Operations"
            ProductOps["Product Operations"]
            CollectionOps["Collection Operations"]
            CartOps["Cart Operations"]
            MenuOps["Menu Operations"]
        end
    end
    
    subgraph "Shopify APIs"
        StorefrontAPI["Storefront API"]
        WebhooksAPI["Webhooks API"]
    end
    
    NextJS --> ServerComponents
    NextJS --> ServerActions
    NextJS --> ClientComponents
    
    ServerComponents --> ShopifyLib
    ServerActions --> CartActions
    
    CartActions --> ShopifyLib
    ShopifyLib --> ShopifyFetch
    
    ShopifyFetch --> StorefrontAPI
    WebhooksAPI --> ShopifyLib
    
    ShopifyFetch --> DataTransformers
    
    DataTransformers --> ProductOps
    DataTransformers --> CollectionOps
    DataTransformers --> CartOps
    DataTransformers --> MenuOps
```

Sources: [lib/shopify/index.ts](), [components/cart/actions.ts]()

## Core API Communication

### The shopifyFetch Function

The central function for all Shopify API communication is `shopifyFetch`, which handles GraphQL requests to Shopify's Storefront API. This function manages authentication, error handling, and response formatting.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant ShopifyFetch as "shopifyFetch()"
    participant StorefrontAPI as "Shopify Storefront API"
    
    App->>ShopifyFetch: Request with query and variables
    ShopifyFetch->>ShopifyFetch: Add authentication headers
    ShopifyFetch->>StorefrontAPI: Send GraphQL request
    StorefrontAPI->>ShopifyFetch: Return response
    
    alt Error in response
        ShopifyFetch->>ShopifyFetch: Process error
        ShopifyFetch->>App: Throw formatted error
    else Success
        ShopifyFetch->>ShopifyFetch: Validate response
        ShopifyFetch->>App: Return formatted data
    end
```

The `shopifyFetch` function is defined in [lib/shopify/index.ts:71-119]() and handles all aspects of API communication:

1. **Authentication**: Using the Shopify Storefront access token
2. **Request Formatting**: Properly formats GraphQL queries and variables
3. **Error Handling**: Catches and formats API errors
4. **Response Processing**: Returns a standardized response format

```typescript
// Key parameters:
// - query: GraphQL query string
// - variables: Query variables
// - headers: Optional additional headers
```

Sources: [lib/shopify/index.ts:71-119]()

### Authentication

Authentication with the Shopify Storefront API is handled via the `X-Shopify-Storefront-Access-Token` header, which is configured using environment variables:

- `SHOPIFY_STORE_DOMAIN`: The domain of your Shopify store
- `SHOPIFY_STOREFRONT_ACCESS_TOKEN`: Access token for the Storefront API

Sources: [lib/shopify/index.ts:61-65](), [.env.example]()

## Data Models and Transformations

The Shopify integration transforms data from the Shopify API format into application-specific formats using a series of "reshape" functions. These functions convert the complex, nested GraphQL responses into flattened structures that are easier to work with in the application.

### Data Transformation Flow

```mermaid
flowchart LR
    ShopifyAPI["Shopify API Response"]
    
    subgraph "Data Transformers"
        direction TB
        RemoveEdgesNodes["removeEdgesAndNodes()"]
        ReshapeProducts["reshapeProducts()"]
        ReshapeProduct["reshapeProduct()"]
        ReshapeCart["reshapeCart()"]
        ReshapeCollection["reshapeCollection()"]
        ReshapeCollections["reshapeCollections()"]
        ReshapeImages["reshapeImages()"]
    end
    
    AppData["Application Data"]
    
    ShopifyAPI --> RemoveEdgesNodes
    RemoveEdgesNodes --> ReshapeProducts
    RemoveEdgesNodes --> ReshapeCart
    RemoveEdgesNodes --> ReshapeCollections
    
    ReshapeProducts --> ReshapeProduct
    ReshapeProduct --> ReshapeImages
    ReshapeCollections --> ReshapeCollection
    
    ReshapeProduct --> AppData
    ReshapeCart --> AppData
    ReshapeCollection --> AppData
```

Key transformation functions:

1. **removeEdgesAndNodes**: Flattens Shopify's cursor-based pagination structure [lib/shopify/index.ts:121-123]()
2. **reshapeCart**: Transforms cart data [lib/shopify/index.ts:125-137]()
3. **reshapeCollection**: Transforms collection data [lib/shopify/index.ts:139-150]()
4. **reshapeProduct**: Transforms product data and handles hidden products [lib/shopify/index.ts:180-198]()
5. **reshapeImages**: Processes product images and generates alt text [lib/shopify/index.ts:168-178]()

Sources: [lib/shopify/index.ts:121-214]()

## API Operations

The Shopify integration provides various functions for interacting with different aspects of the Shopify store.

### Product Operations

```typescript
// Get a single product by handle
getProduct(handle: string): Promise<Product | undefined>

// Get multiple products with optional filtering
getProducts({
  query,
  reverse,
  sortKey
}): Promise<Product[]>

// Get product recommendations
getProductRecommendations(productId: string): Promise<Product[]>
```

Sources: [lib/shopify/index.ts:406-461]()

### Collection Operations

```typescript
// Get a single collection by handle
getCollection(handle: string): Promise<Collection | undefined>

// Get products in a collection
getCollectionProducts({
  collection,
  reverse,
  sortKey
}): Promise<Product[]>

// Get all collections
getCollections(): Promise<Collection[]>
```

Sources: [lib/shopify/index.ts:286-364]()

### Cart Operations

```typescript
// Create a new cart
createCart(): Promise<Cart>

// Add items to cart
addToCart(lines: { merchandiseId: string; quantity: number }[]): Promise<Cart>

// Remove items from cart
removeFromCart(lineIds: string[]): Promise<Cart>

// Update cart items
updateCart(lines: { id: string; merchandiseId: string; quantity: number }[]): Promise<Cart>

// Get cart data
getCart(): Promise<Cart | undefined>
```

Sources: [lib/shopify/index.ts:216-284]()

### Other Operations

```typescript
// Get menu data
getMenu(handle: string): Promise<Menu[]>

// Get page data
getPage(handle: string): Promise<Page>
getPages(): Promise<Page[]>
```

Sources: [lib/shopify/index.ts:366-404]()

## Server Actions Integration

The Shopify API is integrated with Next.js Server Actions to provide cart functionality in the UI. The server actions in `components/cart/actions.ts` use the Shopify API functions to implement cart operations.

```mermaid
sequenceDiagram
    participant UI as "UI Components"
    participant ServerAction as "Server Actions<br>(components/cart/actions.ts)"
    participant ShopifyLib as "Shopify Library<br>(lib/shopify/index.ts)"
    participant ShopifyAPI as "Shopify API"
    
    UI->>ServerAction: Call addItem()
    ServerAction->>ShopifyLib: Call addToCart()
    ShopifyLib->>ShopifyAPI: Send cart mutation
    ShopifyAPI-->>ShopifyLib: Return updated cart
    ShopifyLib-->>ServerAction: Return cart data
    ServerAction->>ServerAction: Revalidate cart cache
    ServerAction-->>UI: Return success/error
```

Key Server Actions:

1. **addItem**: Adds a product to the cart [components/cart/actions.ts:15-29]()
2. **removeItem**: Removes an item from the cart [components/cart/actions.ts:31-52]()
3. **updateItemQuantity**: Updates the quantity of an item [components/cart/actions.ts:54-96]()
4. **redirectToCheckout**: Redirects to the Shopify checkout page [components/cart/actions.ts:98-101]()
5. **createCartAndSetCookie**: Creates a new cart and sets the cart ID cookie [components/cart/actions.ts:103-106]()

These server actions are used by client components such as:
- **AddToCart**: [components/cart/add-to-cart.tsx]()
- **EditItemQuantityButton**: [components/cart/edit-item-quantity-button.tsx]()
- **DeleteItemButton**: [components/cart/delete-item-button.tsx]()

Sources: [components/cart/actions.ts](), [components/cart/add-to-cart.tsx](), [components/cart/edit-item-quantity-button.tsx](), [components/cart/delete-item-button.tsx]()

## Cache Management and Revalidation

The Shopify integration uses Next.js cache tagging and revalidation to efficiently manage data freshness.

```mermaid
flowchart TB
    subgraph "Next.js Application"
        ServerComponent["Server Component"]
        Cache["Next.js Cache"]
        Tags["Cache Tags (products, collections)"]
    end
    
    subgraph "Shopify Webhook Flow"
        ShopifyAdmin["Shopify Admin"]
        Webhook["Webhook Request"]
        RevalidateAPI["Revalidate API Route"]
        RevalidateFunction["revalidate() function"]
    end
    
    ServerComponent -->|"'use cache'" directive| Cache
    ServerComponent -->|Apply tags| Tags
    Cache --> Tags
    
    ShopifyAdmin -->|Product/Collection update| Webhook
    Webhook --> RevalidateAPI
    RevalidateAPI --> RevalidateFunction
    RevalidateFunction -->|Invalidate tag| Tags
    Tags -->|Trigger refetch| ServerComponent
```

### Caching Mechanism

1. **Cache Directives**: API functions use the `'use cache'` directive and `cacheTag` to enable caching
2. **Cache Tags**: Uses `TAGS.products` and `TAGS.collections` to categorize cached data
3. **Cache Lifetime**: Sets cache lifetime with `cacheLife('days')`

Example from [lib/shopify/index.ts:406-410]():
```typescript
export async function getProduct(handle: string): Promise<Product | undefined> {
  'use cache';
  cacheTag(TAGS.products);
  cacheLife('days');
  // ...
}
```

### Revalidation

Revalidation is triggered by Shopify webhooks when products or collections are updated:

1. **Webhook Handling**: The `revalidate` function [lib/shopify/index.ts:464-501]() processes webhooks
2. **Topic Detection**: Identifies the type of update (product or collection)
3. **Tag Invalidation**: Invalidates the appropriate cache tags using `revalidateTag`

The webhook handling supports these events:
- Products: create, delete, update
- Collections: create, delete, update

Sources: [lib/shopify/index.ts:286-461](), [lib/shopify/index.ts:464-501]()

## Environment Configuration

To use the Shopify integration, you need to configure these environment variables:

| Variable | Description | Required |
|----------|-------------|----------|
| `SHOPIFY_STORE_DOMAIN` | Your Shopify store domain (e.g., `your-store.myshopify.com`) | Yes |
| `SHOPIFY_STOREFRONT_ACCESS_TOKEN` | Access token for the Storefront API | Yes |
| `SHOPIFY_REVALIDATION_SECRET` | Secret for authenticating webhooks | Yes |
| `SITE_NAME` | Name of your site (used in UI) | No |
| `COMPANY_NAME` | Company name (used in UI) | No |

The application validates these variables at runtime using the `validateEnvironmentVariables` function [lib/utils.ts:22-51]().

### Setting Up Environment Variables

1. Copy `.env.example` to `.env.local`
2. Fill in the required variables from your Shopify admin
3. Set up Shopify webhooks to point to your revalidation endpoint

For local development:
```bash
pnpm install
pnpm dev
```

For deployment with Vercel:
1. Use the Vercel CLI: `vercel link`
2. Download environment variables: `vercel env pull`

Sources: [.env.example](), [lib/utils.ts:22-51](), [README.md:46-61]()

## Conclusion

The Shopify API integration in Next.js Commerce provides a complete solution for building a performant e-commerce storefront with Shopify as the backend. The integration leverages Next.js features like Server Components, Server Actions, and advanced caching to deliver a fast and responsive user experience while maintaining data freshness.

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.vscode/launch.json](.vscode/launch.json)
- [README.md](README.md)
- [app/sitemap.ts](app/sitemap.ts)
- [components/icons/logo.tsx](components/icons/logo.tsx)
- [lib/type-guards.ts](lib/type-guards.ts)
- [lib/utils.ts](lib/utils.ts)

</details>



This document details the required environment variables for the Next.js Commerce application and how to configure them properly. The environment configuration is essential for connecting the application to Shopify APIs and setting up site-specific details.

## Purpose and Scope

This page covers:
- Required environment variables for the application
- How to set up environment variables locally and in production
- Validation process for environment variables
- Common configuration issues and troubleshooting

## Required Environment Variables

Next.js Commerce requires several environment variables to function properly, particularly for Shopify integration.

| Variable | Purpose | Required | Example |
|----------|---------|:--------:|---------|
| `SHOPIFY_STORE_DOMAIN` | Your Shopify store domain | ✅ | `my-store.myshopify.com` |
| `SHOPIFY_STOREFRONT_ACCESS_TOKEN` | Access token for Shopify Storefront API | ✅ | `c5dc6b90a7b7d5e3a3c86549c0128829` |
| `SHOPIFY_REVALIDATION_SECRET` | Secret for secure cache revalidation | ✅ | `a89d83c989d83c98d3c98d3c89d3c98d` |
| `SITE_NAME` | Display name for your store | ✅ | `"Next.js Commerce"` |
| `COMPANY_NAME` | Your company name | ✅ | `"Vercel Inc."` |

Sources: [.env.example:1-6](), [lib/utils.ts:22-51]()

## Environment Configuration Flow

The following diagram illustrates how environment variables are used throughout the application:

```mermaid
flowchart TB
    subgraph "Environment Sources"
        EnvFile[".env File"]
        VercelEnv["Vercel Environment Variables"]
    end
    
    subgraph "Environment Variables"
        CompanyName["COMPANY_NAME"]
        SiteName["SITE_NAME"]
        ShopifyDomain["SHOPIFY_STORE_DOMAIN"]
        ShopifyToken["SHOPIFY_STOREFRONT_ACCESS_TOKEN"]
        ShopifySecret["SHOPIFY_REVALIDATION_SECRET"]
    end
    
    subgraph "Application Components"
        LogoComponent["Logo Component"]
        ShopifyClient["Shopify API Client"]
        WebhookHandler["Revalidation Handler"]
        BrandingElements["Branding Elements"]
    end
    
    EnvFile --> CompanyName & SiteName & ShopifyDomain & ShopifyToken & ShopifySecret
    VercelEnv --> CompanyName & SiteName & ShopifyDomain & ShopifyToken & ShopifySecret
    
    CompanyName --> BrandingElements
    SiteName --> LogoComponent
    ShopifyDomain & ShopifyToken --> ShopifyClient
    ShopifySecret --> WebhookHandler
```

Sources: [.env.example:1-6](), [components/icons/logo.tsx:4-16](), [lib/utils.ts:22-51]()

## Setting Up Environment Variables

### Local Development Setup

For local development, you can set up environment variables using Vercel CLI or by creating a local `.env` file.

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant CLI as "Vercel CLI"
    participant Env as "Local Environment"
    participant App as "Next.js Application"
    
    Dev->>CLI: Install Vercel CLI (npm i -g vercel)
    Dev->>CLI: Link project (vercel link)
    CLI->>Env: Create .vercel directory
    Dev->>CLI: Pull environment variables (vercel env pull)
    CLI->>Env: Generate .env file
    Dev->>App: Start application (pnpm dev)
    App->>App: Validate environment variables
    Note over App: Application starts if validation passes
```

To set up using Vercel CLI:

1. Install Vercel CLI: `npm i -g vercel`
2. Link the local instance with your Vercel and GitHub accounts: `vercel link`
3. Download your environment variables: `vercel env pull`
4. Start the development server: `pnpm dev`

Alternatively, you can manually create a `.env` file in the project root with the required variables.

> **Important**: Never commit your `.env` file to version control as it contains sensitive information that could allow unauthorized access to your Shopify store.

Sources: [README.md:46-61]()

### Production Deployment

For production deployment, configure environment variables in your Vercel project settings:

1. Go to your project in the Vercel dashboard
2. Navigate to Settings > Environment Variables
3. Add all required environment variables
4. Redeploy your application for the changes to take effect

## Environment Variable Validation

The application validates environment variables at runtime to ensure all required variables are present and correctly formatted. This validation is performed by the `validateEnvironmentVariables()` function in `lib/utils.ts`.

```mermaid
flowchart TB
    Start["Application Start"] --> Validate["validateEnvironmentVariables()"]
    
    Validate -->|"Missing Required Variables"| ErrorA["Error: Missing Environment Variables"]
    Validate -->|"SHOPIFY_STORE_DOMAIN contains brackets"| ErrorB["Error: Invalid Domain Format"]
    Validate -->|"All Variables Valid"| Success["Application Continues"]
    
    ErrorA --> Stop["Application Halts"]
    ErrorB --> Stop
    Success --> Run["Normal Execution"]
```

The validation process checks:
1. Presence of required variables (`SHOPIFY_STORE_DOMAIN` and `SHOPIFY_STOREFRONT_ACCESS_TOKEN`)
2. Format of `SHOPIFY_STORE_DOMAIN` (ensuring it doesn't contain brackets)

If validation fails, the application will throw an error and halt execution.

This validation is called in critical paths such as the sitemap generation to ensure the application doesn't run with missing configuration.

Sources: [lib/utils.ts:22-51](), [app/sitemap.ts:12-14]()

## Using Environment Variables in the Application

Environment variables are used throughout the application for various purposes:

### Site Branding

The `SITE_NAME` and `COMPANY_NAME` variables are used for branding elements:

```tsx
// Example from the Logo component
<svg
  xmlns="http://www.w3.org/2000/svg"
  aria-label={`${process.env.SITE_NAME} logo`}
  viewBox="0 0 32 28"
  {...props}
  className={clsx('h-4 w-4 fill-black dark:fill-white', props.className)}
>
```

Sources: [components/icons/logo.tsx:4-16]()

### Shopify API Integration

The Shopify-related environment variables are used to connect to the Shopify API for fetching product data, handling cart operations, and processing webhooks.

The baseUrl is also derived from environment variables, using `VERCEL_PROJECT_PRODUCTION_URL` if available:

```javascript
export const baseUrl = process.env.VERCEL_PROJECT_PRODUCTION_URL
  ? `https://${process.env.VERCEL_PROJECT_PRODUCTION_URL}`
  : 'http://localhost:3000';
```

Sources: [lib/utils.ts:3-5]()

## Troubleshooting

### Common Environment Configuration Issues

1. **Missing Environment Variables**:
   - Error message: Lists which required variables are missing
   - Solution: Add the missing variables to your `.env` file or Vercel project settings

2. **Incorrect Shopify Domain Format**:
   - Error message: "`SHOPIFY_STORE_DOMAIN` environment variable includes brackets"
   - Solution: Remove brackets from the domain. Use the format `your-store.myshopify.com`

3. **Invalid Shopify Credentials**:
   - Symptom: API calls fail with authentication errors
   - Solution: Verify your `SHOPIFY_STOREFRONT_ACCESS_TOKEN` is correct and has the necessary permissions

4. **Environment Variables Not Loading**:
   - Symptom: Application behaves as if environment variables are not set
   - Solution: 
     - For local development, ensure your `.env` file is in the project root
     - Restart the development server after changing environment variables
     - For Vercel deployments, redeploy after updating environment variables

Sources: [lib/utils.ts:22-51](), [README.md:46-61]()

## Related Documentation

For more information about the Shopify API integration that utilizes these environment variables, see [Shopify API Integration](#2.1).

For build and deployment configuration that also involves environment variables, see [Build and Deployment](#4.2).

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [app/[page]/layout.tsx](app/[page]/layout.tsx)
- [app/[page]/page.tsx](app/[page]/page.tsx)
- [app/api/revalidate/route.ts](app/api/revalidate/route.ts)
- [app/page.tsx](app/page.tsx)
- [app/product/[handle]/page.tsx](app/product/[handle]/page.tsx)
- [app/search/[collection]/page.tsx](app/search/[collection]/page.tsx)
- [app/search/children-wrapper.tsx](app/search/children-wrapper.tsx)
- [app/search/layout.tsx](app/search/layout.tsx)
- [app/search/loading.tsx](app/search/loading.tsx)
- [app/search/page.tsx](app/search/page.tsx)
- [components/cart/modal.tsx](components/cart/modal.tsx)
- [components/grid/three-items.tsx](components/grid/three-items.tsx)
- [components/layout/footer.tsx](components/layout/footer.tsx)
- [components/layout/navbar/index.tsx](components/layout/navbar/index.tsx)
- [components/layout/navbar/mobile-menu.tsx](components/layout/navbar/mobile-menu.tsx)
- [components/layout/navbar/search.tsx](components/layout/navbar/search.tsx)
- [components/layout/product-grid-items.tsx](components/layout/product-grid-items.tsx)
- [components/layout/search/filter/index.tsx](components/layout/search/filter/index.tsx)
- [components/layout/search/filter/item.tsx](components/layout/search/filter/item.tsx)
- [components/product/gallery.tsx](components/product/gallery.tsx)
- [components/product/product-description.tsx](components/product/product-description.tsx)
- [components/product/variant-selector.tsx](components/product/variant-selector.tsx)
- [components/prose.tsx](components/prose.tsx)

</details>



This document provides an overview of the main React components that make up the Next.js Commerce application. It describes the structure and purpose of key UI components used throughout the application, how they interact, and their roles in building the user experience.

For information about the Shopify API integration that these components use, see [Commerce Integration](#2).

## Component Architecture Overview

The Next.js Commerce application uses a combination of server and client components to create a responsive e-commerce interface. Components are organized by functionality, with clear separation of concerns.

```mermaid
flowchart TD
    RootLayout["RootLayout"] --> Navbar["Navbar"]
    RootLayout --> PageContent["Page Content"]
    RootLayout --> Footer["Footer"]
    
    Navbar --> MobileMenu["MobileMenu"]
    Navbar --> Logo["LogoSquare"]
    Navbar --> Search["Search"]
    Navbar --> CartModal["CartModal"]
    
    PageContent --> HomePage["HomePage"]
    PageContent --> ProductPage["ProductPage"]
    PageContent --> SearchPage["SearchPage"]
    PageContent --> CollectionPage["CategoryPage"]
    
    ProductPage --> Gallery["Gallery"]
    ProductPage --> ProductDescription["ProductDescription"]
    ProductPage --> RelatedProducts["RelatedProducts"]
    
    SearchPage --> ProductGridItems["ProductGridItems"]
    SearchPage --> FilterList["FilterList"]
    
    CartModal --> CartItemsList["CartItemsList"]
    CartItemsList --> EditItemQuantityButton["EditItemQuantityButton"]
    CartItemsList --> DeleteItemButton["DeleteItemButton"]
```

Sources: 
- [components/layout/navbar/index.tsx]()
- [components/layout/footer.tsx]()
- [app/product/[handle]/page.tsx]()
- [components/cart/modal.tsx]()

## Layout Components

Layout components create the structure for all pages within the application.

### Navbar

The `Navbar` is a server component that appears at the top of every page. It includes the site logo, navigation links, search functionality, and cart access.

```typescript
// Key features:
// - Fetches menu items from Shopify
// - Renders different layouts for mobile and desktop
// - Includes search and cart functionality
```

Sources:
- [components/layout/navbar/index.tsx]()

### Footer

The `Footer` is a server component that appears at the bottom of every page. It displays site information, menu links, and copyright details.

```typescript
// Key features:
// - Fetches footer menu items from Shopify
// - Displays copyright information
// - Includes deployment link and source code link
```

Sources:
- [components/layout/footer.tsx]()

### MobileMenu

The `MobileMenu` is a client component that provides navigation for mobile devices. It's triggered by a hamburger menu button in the navbar.

```typescript
// Key features:
// - Slide-in panel with backdrop blur
// - Responsive navigation links
// - Mobile-optimized search
// - Auto-closes on route changes or screen resize
```

Sources:
- [components/layout/navbar/mobile-menu.tsx]()

## Product Display Components

These components handle the display of product information and images.

### Product Gallery

The `Gallery` component is a client component that displays product images with navigation controls.

```mermaid
flowchart TD
    Gallery["Gallery Component"] --> MainImage["Main Image Display"]
    Gallery --> ImageNavigation["Navigation Controls"]
    Gallery --> ThumbnailGrid["Thumbnail Grid"]
    
    ImageNavigation --> PrevButton["Previous Button"] 
    ImageNavigation --> NextButton["Next Button"]
    
    ThumbnailGrid --> Thumbnails["Image Thumbnails"]
    
    Thumbnails -- "Updates" --> MainImage
    PrevButton -- "Updates" --> MainImage
    NextButton -- "Updates" --> MainImage
```

Sources:
- [components/product/gallery.tsx]()
- [app/product/[handle]/page.tsx:84-98]()

### Variant Selector

The `VariantSelector` is a client component that allows users to choose product options (e.g., size, color).

```typescript
// Key features:
// - Renders option buttons for each product variant
// - Maintains selected state
// - Disables unavailable combinations
// - Updates URL with selected options
```

Sources:
- [components/product/variant-selector.tsx]()

### Product Description

The `ProductDescription` component displays detailed product information including title, price, description, and variant options.

```typescript
// Key features:
// - Displays product title and price
// - Renders the VariantSelector component
// - Shows formatted product description
// - Includes AddToCart button
```

Sources:
- [components/product/product-description.tsx]()
- [app/product/[handle]/page.tsx:100-103]()

## Cart System Components

The cart system manages the shopping cart functionality throughout the application.

### Cart Modal

The `CartModal` is a client component that displays the user's shopping cart in a slide-in panel.

```mermaid
flowchart TD
    CartModal["CartModal Component"] --> CartIcon["Cart Icon with Count"]
    CartModal --> SlidePanel["Slide-in Panel"]
    
    SlidePanel --> CartHeader["Cart Header"]
    SlidePanel --> CartItemsList["Cart Items List"]
    SlidePanel --> CartSummary["Cart Summary"]
    SlidePanel --> CheckoutButton["Checkout Button"]
    
    CartItemsList --> CartLineItem["Cart Line Item"]
    CartLineItem --> ProductImage["Product Image"]
    CartLineItem --> ProductInfo["Product Info"]
    CartLineItem --> DeleteItemButton["DeleteItemButton"]
    CartLineItem --> EditItemQuantityButton["EditItemQuantityButton"]
    
    CheckoutButton -- "Triggers" --> RedirectToCheckout["redirectToCheckout Action"]
```

Sources:
- [components/cart/modal.tsx]()

Key features of the Cart Modal:
- Displays cart contents in a slide-in panel
- Shows product details, quantities, and prices
- Provides controls to edit and remove items
- Calculates cart totals and tax information
- Includes checkout button that redirects to Shopify checkout

### Cart Item Management Components

Two key components handle cart item modifications:

1. **EditItemQuantityButton**: Increases or decreases item quantity
2. **DeleteItemButton**: Removes an item from the cart

Both components use server actions to modify the cart and provide optimistic updates for a smooth user experience.

Sources:
- [components/cart/modal.tsx:126-129]()
- [components/cart/modal.tsx:174-188]()

## Grid and Display Components

These components handle the layout and display of products across the site.

### ThreeItemGrid

The `ThreeItemGrid` is a server component that displays three featured products on the homepage in a distinctive layout.

```typescript
// Key features:
// - One featured product (full size)
// - Two smaller products (half size)
// - Responsive design
// - Fetches products from a specific collection
```

Sources:
- [components/grid/three-items.tsx]()
- [app/page.tsx:16]()

### ProductGridItems

The `ProductGridItems` component renders a grid of products, used on search and collection pages.

```typescript
// Key features:
// - Consistent product card layout
// - Displays product image, title, and price
// - Links to individual product pages
// - Used across search and collection pages
```

Sources:
- [components/layout/product-grid-items.tsx]()
- [app/search/page.tsx:32-34]()
- [app/search/[collection]/page.tsx:39-41]()

### GridTileImage

The `GridTileImage` component provides a consistent way to display product images with labels.

```typescript
// Key features:
// - Optimized image loading with next/image
// - Product information label (title, price)
// - Active state for selected items
// - Responsive sizing
```

Sources:
- [components/grid/tile.tsx]() (referenced)
- [components/grid/three-items.tsx:24-38]()
- [components/product/gallery.tsx:77-83]()

## Search and Filter Components

These components enable product discovery and filtering.

### Search Component

The `Search` component is a client component that allows users to search for products.

```typescript
// Key features:
// - Search input field
// - Form submission to search page
// - Preserves query in URL parameters
// - Magnifying glass icon
```

Sources:
- [components/layout/navbar/search.tsx]()
- [components/layout/navbar/index.tsx:50-53]()

### Filter Components

The filtering system allows users to refine search results with components organized as follows:

```mermaid
flowchart TD
    SearchLayout["Search Layout"] --> Collections["Collections Navigation"]
    SearchLayout --> SearchResults["Search Results"]
    SearchLayout --> SortingFilter["Sorting Options"]
    
    Collections --> FilterItemList["FilterItemList"]
    SortingFilter --> FilterItemList
    
    FilterItemList --> FilterItem["FilterItem"]
    FilterItem --> PathFilterItem["PathFilterItem"]
    FilterItem --> SortFilterItem["SortFilterItem"]
    
    PathFilterItem -- "Navigates to" --> CollectionPage["Collection Page"]
    SortFilterItem -- "Updates" --> SortParams["URL Sort Parameters"]
```

Sources:
- [components/layout/search/filter/index.tsx]()
- [components/layout/search/filter/item.tsx]()
- [app/search/layout.tsx]()

## Example: Product Page Component Flow

To illustrate how these components work together, here's the component flow for a product page:

```mermaid
flowchart TD
    ProductPage["ProductPage"] --> FetchData["Fetch Product Data"]
    FetchData --> ProductMetadata["Generate SEO Metadata"]
    FetchData --> RenderProduct["Render Product Components"]
    
    RenderProduct --> ProductProvider["ProductProvider Context"]
    ProductProvider --> Gallery["Gallery"]
    ProductProvider --> ProductDescription["ProductDescription"]
    
    Gallery -- "Uses" --> ProductImages["Product Images"]
    ProductDescription -- "Uses" --> VariantSelector["VariantSelector"]
    ProductDescription -- "Uses" --> AddToCart["AddToCart"]
    
    ProductPage --> RelatedProducts["Fetch Related Products"]
    RelatedProducts --> ProductGrid["Product Grid"]
```

The product page components work in sequence:

1. Fetch product data from Shopify
2. Generate SEO metadata
3. Wrap the page in a ProductProvider context
4. Render the Gallery and ProductDescription components
5. Fetch and display related products

Sources:
- [app/product/[handle]/page.tsx:52-110]()

## Technical Considerations

### Server vs. Client Components

The application makes deliberate use of both server and client components:

- **Server Components**: Used for data fetching and initial rendering (e.g., Navbar, Footer, ProductPage)
- **Client Components**: Used for interactive elements (e.g., Gallery, VariantSelector, CartModal)

Server components are the default in Next.js, while client components are explicitly marked with the `'use client'` directive.

### Data Flow

Components typically receive data in one of three ways:

1. **Props**: Direct data passing (e.g., `ProductDescription` receives a product object)
2. **Context**: Shared state via React context (e.g., `ProductProvider` for product state)
3. **Server Actions**: For data mutations (e.g., cart modifications)

### Suspense and Loading States

The application uses React Suspense for loading states:

```typescript
// Example of Suspense usage in the Navbar
<Suspense fallback={<SearchSkeleton />}>
  <Search />
</Suspense>
```

This pattern ensures a smooth user experience during data loading and transitions.

Sources:
- [components/layout/navbar/index.tsx:51-53]()
- [app/product/[handle]/page.tsx:86-97]()

## Summary

The core components of Next.js Commerce are organized in a modular and reusable architecture that separates concerns between data fetching, UI rendering, and interactivity. This architecture leverages Next.js features like React Server Components and server actions to create a fast, responsive e-commerce experience.

For more detailed information on specific component subsystems, see:
- [Product Pages](#3.1)
- [Search Functionality](#3.2)
- [Cart System](#3.3)
- [Layout and Navigation](#3.4)

---

# Page: Product Pages

# Product Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/[page]/page.tsx](app/[page]/page.tsx)
- [app/product/[handle]/page.tsx](app/product/[handle]/page.tsx)
- [app/search/[collection]/page.tsx](app/search/[collection]/page.tsx)
- [app/search/page.tsx](app/search/page.tsx)
- [components/grid/three-items.tsx](components/grid/three-items.tsx)
- [components/layout/product-grid-items.tsx](components/layout/product-grid-items.tsx)
- [components/product/gallery.tsx](components/product/gallery.tsx)
- [components/product/variant-selector.tsx](components/product/variant-selector.tsx)
- [components/prose.tsx](components/prose.tsx)

</details>



## Purpose and Scope

This document details the structure, components, and functionality of product pages in the Next.js Commerce application. Product pages display detailed information about individual products, including images, descriptions, pricing, variant selection options, and related products. For information about the cart system that integrates with product pages, see [Cart System](#3.3).

## Product Page Architecture

Product pages in Next.js Commerce follow a component-based architecture organized around product display and interaction. The primary page component uses dynamic routing to fetch and render individual product data based on the product handle.

```mermaid
flowchart TD
    subgraph "Product Page Structure"
        ProductPage["ProductPage\n(Main Server Component)"]
        ProductProvider["ProductProvider\n(Client Context)"]
        Gallery["Gallery\n(Client Component)"]
        ProductDescription["ProductDescription\n(Client Component)"]
        RelatedProducts["RelatedProducts\n(Server Component)"]
        JsonLd["JSON-LD\n(Structured Data)"]

        ProductPage --> ProductProvider
        ProductProvider --> Gallery
        ProductProvider --> ProductDescription
        ProductPage --> RelatedProducts
        ProductPage --> JsonLd
    end

    subgraph "Data Sources"
        getProduct["getProduct()"]
        getProductRecommendations["getProductRecommendations()"]
    end

    ProductPage -- "Fetches data" --> getProduct
    RelatedProducts -- "Fetches data" --> getProductRecommendations
```

Sources: [app/product/[handle]/page.tsx:52-110]()

The product page implements the following key aspects:

1. **Dynamic Routing**: Uses `[handle]` parameter to fetch specific product data
2. **Server Components**: Main page component is a server component for SEO optimization
3. **Client Islands**: Interactive elements like the gallery and variant selector are client components
4. **Context Provider**: Wraps product components with `ProductProvider` for state management
5. **Structured Data**: Includes JSON-LD markup for improved SEO

## Data Flow

The product page data flow begins with server-side data fetching and ends with interactive client components.

```mermaid
sequenceDiagram
    participant User as "User"
    participant Browser as "Browser"
    participant NextServer as "Next.js Server"
    participant ShopifyAPI as "Shopify API"
    
    User->>Browser: Navigates to /product/[handle]
    Browser->>NextServer: Request product page
    NextServer->>ShopifyAPI: getProduct(handle)
    ShopifyAPI-->>NextServer: Product data
    
    alt Related products
        NextServer->>ShopifyAPI: getProductRecommendations(id)
        ShopifyAPI-->>NextServer: Related products data
    end
    
    NextServer-->>Browser: Rendered HTML + React components
    
    alt User selects variant
        User->>Browser: Clicks variant option
        Browser->>Browser: updateOption() updates context
        Browser->>Browser: updateURL() modifies URL parameters
    end
    
    alt User navigates images
        User->>Browser: Clicks image navigation
        Browser->>Browser: updateImage() changes active image
        Browser->>Browser: updateURL() modifies URL parameters
    end
```

Sources: [app/product/[handle]/page.tsx:52-110](), [components/product/gallery.tsx:7-92](), [components/product/variant-selector.tsx:13-93]()

## Core Components

### Product Page Component

The product page server component handles:

1. Data fetching via `getProduct` and `getProductRecommendations`
2. SEO metadata generation
3. Structured data (JSON-LD) for rich search results
4. Layout composition of product display components

```
Main Page Structure:
- ProductProvider (Context wrapper)
  - JSON-LD script (Structured data)
  - Gallery (Product images)
  - ProductDescription (Details and variant selection)
  - RelatedProducts (Product recommendations)
  - Footer
```

Sources: [app/product/[handle]/page.tsx:52-110]()

### Gallery Component

The Gallery component is a client-side component responsible for product image display and navigation.

Key features:
- Primary image display with next/previous navigation
- Thumbnail selection for all product images
- URL state synchronization for shareable product views
- Responsive image sizing with appropriate `sizes` attribute

Sources: [components/product/gallery.tsx:7-92]()

### Variant Selector Component

The VariantSelector handles product options such as size, color, or material.

Key features:
- Dynamically generates option buttons based on available product variants
- Validates option combinations to ensure selected options are available
- Visually indicates out-of-stock variants
- Maintains URL parameters for shareable product configurations
- Provides accessibility attributes for option buttons

Sources: [components/product/variant-selector.tsx:13-93]()

## State Management

The product page uses a context-based state management approach for handling user interactions.

```mermaid
flowchart TD
    subgraph "Product State Management"
        ProductProvider["ProductProvider\n(Context Provider)"]
        ProductState["state\n(Selected options, image)"]
        UpdateOption["updateOption()\n(Variant selection)"]
        UpdateImage["updateImage()\n(Image selection)"]
        UpdateURL["updateURL()\n(URL synchronization)"]
    end
    
    subgraph "UI Components"
        Gallery["Gallery Component"]
        VariantSelector["Variant Selector Component"]
    end
    
    ProductProvider --> ProductState
    ProductProvider --> UpdateOption
    ProductProvider --> UpdateImage
    ProductProvider --> UpdateURL
    
    Gallery -- "Reads state" --> ProductState
    Gallery -- "Updates image" --> UpdateImage
    Gallery -- "Updates URL" --> UpdateURL
    
    VariantSelector -- "Reads state" --> ProductState
    VariantSelector -- "Updates options" --> UpdateOption
    VariantSelector -- "Updates URL" --> UpdateURL
    
    subgraph "User Interactions"
        ImageClick["Image Navigation"]
        OptionClick["Option Selection"]
    end
    
    ImageClick --> Gallery
    OptionClick --> VariantSelector
```

Sources: [components/product/gallery.tsx:7-92](), [components/product/variant-selector.tsx:13-93]()

## Related Products

The product page includes a related products section that displays product recommendations based on the current product.

Implementation details:
- Server component that fetches recommendations directly from Shopify
- Horizontal scrollable list of product recommendations
- Each product card links to its respective product page
- Uses the same `GridTileImage` component as other product listings for consistency

Sources: [app/product/[handle]/page.tsx:113-149]()

## Product Navigation Pathways

Product pages can be accessed from multiple entry points within the application.

| Origin Page | Component | Navigation Mechanism |
|-------------|-----------|----------------------|
| Home Page | ThreeItemGrid | Featured products with prominent display |
| Collection Pages | ProductGridItems | Grid layout of products filtered by collection |
| Search Results | ProductGridItems | Grid layout of products matching search criteria |
| Related Products | RelatedProducts | Horizontal scrollable list at bottom of product page |

Sources: [components/grid/three-items.tsx:6-42](), [components/layout/product-grid-items.tsx:6-32](), [app/product/[handle]/page.tsx:113-149]()

## SEO Considerations

Product pages implement several SEO optimizations:

1. **Dynamic Metadata**: Generates page title and description based on product data
2. **Structured Data**: Includes JSON-LD markup for rich search results
3. **OpenGraph Tags**: Adds social sharing metadata with product image
4. **Hidden Products**: Respects `HIDDEN_PRODUCT_TAG` for excluding products from indexing
5. **Robot Directives**: Sets appropriate indexing directives based on product visibility

```javascript
// Metadata generation
export async function generateMetadata(props: {
  params: Promise<{ handle: string }>;
}): Promise<Metadata> {
  const params = await props.params;
  const product = await getProduct(params.handle);

  if (!product) return notFound();

  const { url, width, height, altText: alt } = product.featuredImage || {};
  const indexable = !product.tags.includes(HIDDEN_PRODUCT_TAG);

  return {
    title: product.seo.title || product.title,
    description: product.seo.description || product.description,
    robots: {
      index: indexable,
      follow: indexable,
      googleBot: {
        index: indexable,
        follow: indexable
      }
    },
    openGraph: url
      ? {
          images: [
            {
              url,
              width,
              height,
              alt
            }
          ]
        }
      : null
  };
}
```

Sources: [app/product/[handle]/page.tsx:15-50]()

## Integration with Other Systems

Product pages integrate with several other systems in the Next.js Commerce application:

1. **Cart System**: Product pages allow adding items to cart via the ProductDescription component
2. **Search System**: Products can be discovered through search results
3. **Collection Pages**: Products are organized and accessible through collection pages
4. **Shopify API**: All product data is sourced from the Shopify Storefront API

---

# Page: Search Functionality

# Search Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [app/[page]/layout.tsx](app/[page]/layout.tsx)
- [app/[page]/page.tsx](app/[page]/page.tsx)
- [app/api/revalidate/route.ts](app/api/revalidate/route.ts)
- [app/page.tsx](app/page.tsx)
- [app/product/[handle]/page.tsx](app/product/[handle]/page.tsx)
- [app/search/[collection]/page.tsx](app/search/[collection]/page.tsx)
- [app/search/children-wrapper.tsx](app/search/children-wrapper.tsx)
- [app/search/layout.tsx](app/search/layout.tsx)
- [app/search/loading.tsx](app/search/loading.tsx)
- [app/search/page.tsx](app/search/page.tsx)
- [components/cart/modal.tsx](components/cart/modal.tsx)
- [components/grid/three-items.tsx](components/grid/three-items.tsx)
- [components/layout/footer.tsx](components/layout/footer.tsx)
- [components/layout/navbar/index.tsx](components/layout/navbar/index.tsx)
- [components/layout/navbar/mobile-menu.tsx](components/layout/navbar/mobile-menu.tsx)
- [components/layout/navbar/search.tsx](components/layout/navbar/search.tsx)
- [components/layout/product-grid-items.tsx](components/layout/product-grid-items.tsx)
- [components/layout/search/filter/index.tsx](components/layout/search/filter/index.tsx)
- [components/layout/search/filter/item.tsx](components/layout/search/filter/item.tsx)
- [components/product/gallery.tsx](components/product/gallery.tsx)
- [components/product/product-description.tsx](components/product/product-description.tsx)
- [components/product/variant-selector.tsx](components/product/variant-selector.tsx)
- [components/prose.tsx](components/prose.tsx)

</details>



This document outlines the search functionality within the Next.js Commerce application. It covers the search input system, query processing, results display, and filtering mechanisms. For information about cart functionality, see [Cart System](#3.3).

## 1. Overview

The search system in Next.js Commerce allows users to find products by entering keywords in a search box located in the navigation bar. The functionality supports text-based product searches with additional capabilities for sorting and filtering results.

```mermaid
flowchart TD
    subgraph "User Interaction"
        SearchInput["Search Input"]
        Results["Search Results"]
        Filtering["Sorting & Filtering"]
    end

    subgraph "Core Components"
        SearchComponent["Search Component"]
        SearchPage["Search Results Page"]
        FilterComponents["Filter Components"]
    end

    subgraph "Data Layer"
        ShopifyAPI["Shopify API"]
        ProductData["Product Data"]
    end

    SearchInput -->|"Submit Query"| SearchComponent
    SearchComponent -->|"Form Action to /search"| SearchPage
    SearchPage -->|"getProducts() with query"| ShopifyAPI
    ShopifyAPI -->|"Return Matching Products"| ProductData
    ProductData -->|"Render Products"| Results
    FilterComponents -->|"Update Search Parameters"| SearchPage
    Filtering -->|"User Selection"| FilterComponents
```

Sources: [components/layout/navbar/search.tsx:1-26](), [app/search/page.tsx:1-38]()

## 2. Search Component Architecture

The search functionality is implemented through several interconnected components that handle different aspects of the search experience:

```mermaid
flowchart TB
    subgraph "Navigation"
        Navbar["Navbar"]
        MobileMenu["Mobile Menu"]
    end

    subgraph "Search Components"
        SearchInput["Search.tsx\n(Search Form)"]
        SearchPage["search/page.tsx\n(Results Page)"]
        SearchLayout["search/layout.tsx\n(Layout)"]
        ChildrenWrapper["ChildrenWrapper\n(Query-based Rerendering)"]
    end

    subgraph "Filter Components"
        FilterList["FilterList"]
        FilterItem["FilterItem"]
        Collections["Collections"]
    end

    subgraph "Product Display"
        ProductGrid["ProductGridItems"]
        GridItems["Grid.Item"]
    end

    Navbar -->|"Contains"| SearchInput
    MobileMenu -->|"Contains"| SearchInput
    
    SearchInput -->|"Form Action"| SearchPage
    SearchLayout -->|"Wraps"| ChildrenWrapper
    ChildrenWrapper -->|"Rerenders on Query Change"| SearchPage
    
    SearchLayout -->|"Includes"| FilterList
    SearchLayout -->|"Includes"| Collections
    
    FilterList -->|"Renders"| FilterItem
    
    SearchPage -->|"Passes Products"| ProductGrid
    ProductGrid -->|"Renders"| GridItems
```

Sources: [components/layout/navbar/search.tsx:1-40](), [app/search/page.tsx:1-38](), [app/search/layout.tsx:1-31](), [app/search/children-wrapper.tsx:1-10]()

## 3. Search Input Implementation

The search input component is a client-side component that renders a form with a text input and search icon. It's embedded in the navigation bar and also appears in the mobile menu.

### 3.1 Search Component

The search component is a simple form that:
1. Captures user input
2. Maintains the current search query using `useSearchParams`
3. Submits to the `/search` route when the user enters a query

```mermaid
sequenceDiagram
    participant User
    participant SearchComponent as "Search Component"
    participant Router as "Next.js Router"
    participant SearchPage as "Search Results Page"
    
    User->>SearchComponent: Enter search query
    SearchComponent->>Router: Submit form with query parameter
    Router->>SearchPage: Navigate to /search?q=[query]
    SearchPage->>User: Display search results
```

Key implementation details:
- Uses Next.js's `Form` component with action="/search"
- Maintains current search query via `useSearchParams` hook
- Includes a visual loading state via `SearchSkeleton`

Sources: [components/layout/navbar/search.tsx:1-40](), [components/layout/navbar/index.tsx:50-53](), [components/layout/navbar/mobile-menu.tsx:74-77]()

## 4. Search Results Page

The search page is responsible for fetching products that match the search query and displaying them in a grid layout.

### 4.1 Search Page Component

The search page:
1. Extracts the search query and sort preferences from URL parameters
2. Fetches products from Shopify based on these parameters
3. Displays the matching products in a grid
4. Shows appropriate messaging based on the search results

```mermaid
flowchart TD
    SearchParams["URL Search Parameters\n(q, sort)"]
    SortConfig["Sorting Configuration\n(sortKey, reverse)"]
    ProductFetch["getProducts()\nAPI Call"]
    ResultsDisplay["Results Display"]
    
    SearchParams -->|"Extract Parameters"| SortConfig
    SearchParams -->|"Extract Query"| ProductFetch
    SortConfig -->|"Apply Sorting"| ProductFetch
    ProductFetch -->|"Return Products"| ResultsDisplay
    
    subgraph "Results States"
        NoResults["No Results Message"]
        ProductGrid["Product Grid"]
    end
    
    ResultsDisplay -->|"If Empty"| NoResults
    ResultsDisplay -->|"If Products Found"| ProductGrid
```

Sources: [app/search/page.tsx:1-38](), [components/layout/product-grid-items.tsx:1-32]()

## 5. Search Results Layout

The search results page has a specialized layout that includes collections navigation and sorting options alongside the search results.

### 5.1 Layout Structure

The layout is divided into three main sections:
1. Left sidebar: Collections navigation
2. Main content: Search results
3. Right sidebar: Sorting options

```mermaid
flowchart TB
    SearchLayout["Search Layout"]
    
    subgraph "Left Sidebar"
        Collections["Collections Navigation"]
    end
    
    subgraph "Main Content"
        ChildrenWrapper["ChildrenWrapper\n(Query-sensitive)"]
        SearchResults["Search Results"]
    end
    
    subgraph "Right Sidebar"
        SortingFilter["Sorting Options"]
    end
    
    SearchLayout -->|"Order-first\nmd:max-w-[125px]"| Collections
    SearchLayout -->|"Order-last\nmin-h-screen\nw-full"| ChildrenWrapper
    ChildrenWrapper -->|"Key={searchParams.get('q')}"| SearchResults
    SearchLayout -->|"Order-none\nmd:order-last\nmd:w-[125px]"| SortingFilter
```

Sources: [app/search/layout.tsx:1-31](), [app/search/children-wrapper.tsx:1-10]()

## 6. Filtering and Sorting Mechanism

The search functionality includes a filtering system that allows users to sort results by different criteria.

### 6.1 Filter Components

The filtering system consists of several components:
1. `FilterList`: Renders a list of filter items
2. `FilterItem`: Handles both collection paths and sort options
3. `SortFilterItem`: Specifically handles sorting options

```mermaid
flowchart TD
    FilterList["FilterList\n(Renders filter options)"]
    FilterItem["FilterItem\n(Wrapper component)"]
    PathFilterItem["PathFilterItem\n(Collection filters)"]
    SortFilterItem["SortFilterItem\n(Sort options)"]
    URLManipulation["URL Parameter Manipulation"]
    
    FilterList -->|"Renders"| FilterItem
    FilterItem -->|"If path property exists"| PathFilterItem
    FilterItem -->|"If no path property"| SortFilterItem
    
    PathFilterItem -->|"Updates URL"| URLManipulation
    SortFilterItem -->|"Updates URL"| URLManipulation
```

Sources: [components/layout/search/filter/index.tsx:1-42](), [components/layout/search/filter/item.tsx:1-67](), [app/search/layout.tsx:23-26]()

## 7. Integration with Shopify API

The search functionality integrates with Shopify's API to fetch products based on the search query.

### 7.1 Product Fetching

Products are fetched using the `getProducts` function with:
- A search query parameter
- Sorting parameters
- Additional filtering options as needed

```mermaid
sequenceDiagram
    participant SearchPage as "Search Page Component"
    participant ShopifyClient as "Shopify API Client"
    participant ShopifyAPI as "Shopify Storefront API"
    
    SearchPage->>ShopifyClient: getProducts({ sortKey, reverse, query })
    ShopifyClient->>ShopifyAPI: Execute GraphQL Query
    
    Note over ShopifyClient,ShopifyAPI: Query includes product title, handle, price range,<br/>featured image, and other product data
    
    ShopifyAPI->>ShopifyClient: Return Matching Products
    ShopifyClient->>SearchPage: Transform and Return Products
    SearchPage->>SearchPage: Render Product Grid
```

Sources: [app/search/page.tsx:18](), [components/layout/product-grid-items.tsx:1-32]()

## 8. Handling Collection-Specific Searches

The application also supports searching within specific collections via the collection search page.

### 8.1 Collection Search Page

When browsing a specific collection, the search functionality is scoped to that collection through a dedicated route and component:

```mermaid
flowchart TD
    CollectionPage["[collection]/page.tsx"]
    CollectionProducts["getCollectionProducts()"]
    ProductGrid["ProductGridItems"]
    
    subgraph "URL Parameters"
        CollectionHandle["Collection Handle\n(from route params)"]
        SortParams["Sort Parameters\n(from search params)"]
    end
    
    CollectionHandle -->|"Specify Collection"| CollectionProducts
    SortParams -->|"Specify Sorting"| CollectionProducts
    
    CollectionProducts -->|"Fetch Products"| ProductGrid
```

Sources: [app/search/[collection]/page.tsx:1-45](), [components/layout/product-grid-items.tsx:1-32]()

## 9. Search-Related User Experience

The search functionality provides different states to enhance user experience:

### 9.1 Search States

| State | Description | Implementation |
|-------|-------------|----------------|
| Empty | Initial state with no search query | No results message is hidden |
| Loading | Search is being processed | Loading skeleton UI is shown |
| Results | Products matching query found | Products are displayed in a grid |
| No Results | No products match the query | "No results found" message is shown |

Sources: [app/search/page.tsx:22-36](), [app/search/loading.tsx:1-18](), [app/search/[collection]/page.tsx:36-42]()

### 9.2 Responsive Design

The search interface is responsive with different layouts for mobile and desktop:

| Screen Size | Search Input Location | Filter Display |
|-------------|----------------------|----------------|
| Mobile | Available in mobile menu | Dropdown format |
| Desktop | Visible in navbar | Sidebar list format |

Sources: [components/layout/navbar/index.tsx:50-53](), [components/layout/navbar/mobile-menu.tsx:74-77](), [components/layout/search/filter/index.tsx:28-36]()

## 10. Technical Implementation Details

### 10.1 Client-Side Components

Several key search components are client-side components that leverage React hooks:

- `Search`: Uses `useSearchParams` to maintain search state
- `FilterItem`: Uses `usePathname` and `useSearchParams` to handle routing
- `ChildrenWrapper`: Uses `useSearchParams` to trigger re-renders

### 10.2 Server-Side Components

The search results pages are server components that:
- Process search parameters
- Fetch data from Shopify
- Render the initial product grid

Sources: [components/layout/navbar/search.tsx:1-2](), [components/layout/search/filter/item.tsx:1-2](), [app/search/page.tsx:11-18](), [app/search/children-wrapper.tsx:1-9]()

## Summary

The search functionality in Next.js Commerce provides a seamless experience for users to find products through text-based queries. The system leverages Next.js app router, integrates with Shopify's API, and offers sorting capabilities to enhance the shopping experience. The interface is responsive and provides appropriate feedback based on search results.

---

# Page: Cart System

# Cart System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [app/[page]/layout.tsx](app/[page]/layout.tsx)
- [app/api/revalidate/route.ts](app/api/revalidate/route.ts)
- [app/layout.tsx](app/layout.tsx)
- [app/page.tsx](app/page.tsx)
- [app/search/children-wrapper.tsx](app/search/children-wrapper.tsx)
- [app/search/layout.tsx](app/search/layout.tsx)
- [app/search/loading.tsx](app/search/loading.tsx)
- [components/cart/actions.ts](components/cart/actions.ts)
- [components/cart/add-to-cart.tsx](components/cart/add-to-cart.tsx)
- [components/cart/delete-item-button.tsx](components/cart/delete-item-button.tsx)
- [components/cart/edit-item-quantity-button.tsx](components/cart/edit-item-quantity-button.tsx)
- [components/cart/modal.tsx](components/cart/modal.tsx)
- [components/layout/footer.tsx](components/layout/footer.tsx)
- [components/layout/navbar/index.tsx](components/layout/navbar/index.tsx)
- [components/layout/navbar/mobile-menu.tsx](components/layout/navbar/mobile-menu.tsx)
- [components/layout/navbar/search.tsx](components/layout/navbar/search.tsx)
- [components/layout/search/filter/index.tsx](components/layout/search/filter/index.tsx)
- [components/layout/search/filter/item.tsx](components/layout/search/filter/item.tsx)
- [components/product/product-description.tsx](components/product/product-description.tsx)
- [lib/shopify/index.ts](lib/shopify/index.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This document describes the cart system in Next.js Commerce, detailing how shopping cart functionality is implemented. The cart system allows users to add products, manage quantities, view their selections, and proceed to checkout. For information about product pages, see [Product Pages](#3.1), and for search functionality, see [Search Functionality](#3.2).

## Overview

The cart system in Next.js Commerce is built on a modern architecture that integrates with Shopify's Storefront API. It provides a seamless shopping experience with optimistic updates for responsive user interactions.

Key features include:
- Persistent cart storage using cookies
- Real-time cart updates with optimistic UI
- Cart management (add, remove, update quantities)
- Seamless checkout integration with Shopify

```mermaid
flowchart TB
    subgraph "Client Components"
        CartModal["CartModal"]
        AddToCart["AddToCart"]
        EditItemQuantity["EditItemQuantityButton"]
        DeleteItem["DeleteItemButton"]
        CartProvider["CartProvider Context"]
        
        CartModal --> CartProvider
        AddToCart --> CartProvider
        EditItemQuantity --> CartProvider
        DeleteItem --> CartProvider
    end
    
    subgraph "Server Actions"
        AddItem["addItem()"]
        RemoveItem["removeItem()"]
        UpdateQuantity["updateItemQuantity()"]
        CreateCart["createCartAndSetCookie()"]
        Checkout["redirectToCheckout()"]
    end
    
    subgraph "Shopify Integration"
        ShopifyFunctions["shopifyFetch()"]
        CartMutations["Cart Mutations"]
        CartQueries["Cart Queries"]
        ReshapeCart["reshapeCart()"]
    end
    
    CartProvider --> Server["Server Actions"]
    Server --> ShopifyFunctions
    ShopifyFunctions --> ReshapeCart
    ShopifyFunctions --> CartMutations
    ShopifyFunctions --> CartQueries
    CartMutations --> ShopifyAPI["Shopify Storefront API"]
    CartQueries --> ShopifyAPI
```

Sources: [components/cart/modal.tsx](), [components/cart/add-to-cart.tsx](), [components/cart/edit-item-quantity-button.tsx](), [components/cart/delete-item-button.tsx](), [lib/shopify/index.ts](), [components/cart/actions.ts](), [app/layout.tsx]()

## Cart Data Structure

The cart system uses a data model based on Shopify's Storefront API response, which is reshaped to fit the application's needs.

```mermaid
classDiagram
    class "Cart" {
        id: string
        checkoutUrl: string
        totalQuantity: number
        lines: CartItem[]
        cost: CartCost
    }
    
    class "CartItem" {
        id: string
        quantity: number
        merchandise: ProductVariant
        cost: ItemCost
    }
    
    class "ProductVariant" {
        id: string
        title: string
        product: Product
        selectedOptions: SelectedOption[]
    }
    
    class "CartCost" {
        totalAmount: Money
        subtotalAmount: Money
        totalTaxAmount: Money
    }
    
    class "Money" {
        amount: string
        currencyCode: string
    }
    
    "Cart" "1" --> "*" "CartItem": contains
    "CartItem" "1" --> "1" "ProductVariant": references
    "Cart" "1" --> "1" "CartCost": has
```

Sources: [lib/shopify/index.ts:125-137]()

## Cart State Management

### Cart Provider

The cart state is managed through a React Context Provider, which is initialized in the root layout. This context makes the cart data and operations available throughout the application.

```mermaid
flowchart LR
    subgraph "Root Layout"
        Layout["app/layout.tsx"] --> CartProvider["CartProvider"]
    end
    
    subgraph "Cart Context"
        CartProvider --> CartState["Cart State"]
        CartState --> GetCart["getCart() Promise"]
        CartState --> CartOperations["Cart Operations"]
    end
    
    subgraph "Cart Components"
        CartModal["CartModal"]
        AddToCart["AddToCart"]
        EditQuantity["EditItemQuantityButton"]
        DeleteItem["DeleteItemButton"]
    end
    
    CartContext --> CartComponents
    CartModal --> UseCart["useCart() Hook"]
    AddToCart --> UseCart
    EditQuantity --> UseCart
    DeleteItem --> UseCart
```

The `CartProvider` is implemented as a client component that:
1. Receives a Promise from `getCart()` during server rendering
2. Resolves this Promise on the client side
3. Provides the cart data and operations to child components
4. Handles optimistic updates for a responsive UI

Sources: [app/layout.tsx:31-36](), [components/cart/modal.tsx:25-29](), [components/cart/add-to-cart.tsx:62]()

## Cart Operations

### Cart Creation

A new cart is created automatically when:
- A user first visits the site
- No existing cart is found in cookies

```javascript
export async function createCartAndSetCookie() {
  let cart = await createCart();
  (await cookies()).set('cartId', cart.id!);
}
```

Sources: [components/cart/actions.ts:103-106](), [components/cart/modal.tsx:31-35]()

### Adding Items to Cart

Adding items to cart is implemented through a combination of client and server code:

1. The `AddToCart` component renders a button on product pages
2. When clicked, it calls the server action `addItem`
3. This action uses Shopify's `addToCart` function to update the cart on Shopify
4. The cart context is updated optimistically for a responsive UI

```mermaid
sequenceDiagram
    participant User
    participant AddToCart as AddToCart Component
    participant Context as Cart Context
    participant Action as addItem Server Action
    participant Shopify as Shopify API
    
    User->>AddToCart: Clicks "Add to Cart"
    AddToCart->>Context: Optimistic update (addCartItem)
    AddToCart->>Action: Call addItem server action
    Action->>Shopify: Add to cart mutation
    Shopify-->>Action: Updated cart data
    Action->>Context: Revalidate cart tag
    Context-->>AddToCart: Updated cart state
    AddToCart-->>User: Visual feedback
```

Sources: [components/cart/add-to-cart.tsx:60-94](), [components/cart/actions.ts:15-29](), [lib/shopify/index.ts:224-236]()

### Removing Items from Cart

The cart system allows users to remove items through the delete button in the cart modal:

1. User clicks the delete button for an item
2. The client optimistically updates the UI
3. A server action is called to remove the item from Shopify
4. The cart state is revalidated

Sources: [components/cart/delete-item-button.tsx](), [components/cart/actions.ts:31-52](), [lib/shopify/index.ts:238-249]()

### Updating Item Quantity

Users can adjust item quantities with plus and minus buttons:

1. User clicks a quantity adjustment button
2. The UI updates optimistically
3. A server action is called to update the quantity on Shopify
4. If the quantity is reduced to zero, the item is removed

Sources: [components/cart/edit-item-quantity-button.tsx](), [components/cart/actions.ts:54-96](), [lib/shopify/index.ts:251-264]()

### Checkout Process

The checkout workflow redirects users to Shopify's checkout:

1. User clicks "Proceed to Checkout" in the cart modal
2. The `redirectToCheckout` server action is called
3. This action retrieves the cart and redirects to the Shopify checkout URL

Sources: [components/cart/modal.tsx:218-220](), [components/cart/actions.ts:98-101]()

## UI Components

### Cart Modal

The cart modal is a client component that displays the current cart contents and provides interfaces for:
- Viewing cart items
- Seeing product details and variants
- Modifying item quantities
- Removing items
- Viewing cart subtotal, taxes, and total
- Proceeding to checkout

The modal is accessible through a cart icon in the site's navigation bar.

```mermaid
flowchart TD
    Modal["CartModal"] --> IsOpen["State: isOpen"]
    Modal --> CartData["Cart Data from useCart()"]
    
    Modal --> EmptyState["Empty Cart State"]
    Modal --> FilledState["Filled Cart State"]
    
    FilledState --> ItemList["Cart Items List"]
    FilledState --> Summary["Cart Summary"]
    FilledState --> CheckoutButton["Checkout Button"]
    
    ItemList --> ItemComponent["Cart Item Component"]
    ItemComponent --> DeleteButton["DeleteItemButton"]
    ItemComponent --> QuantityControls["EditItemQuantityButton"]
    
    CheckoutButton --> CheckoutAction["redirectToCheckout Action"]
```

Sources: [components/cart/modal.tsx](), [components/layout/navbar/index.tsx:56]()

### Add to Cart Button

The "Add to Cart" button appears on product pages and allows users to add items to their cart:

1. Renders a button with different states (disabled, loading, active)
2. When clicked, optimistically updates the cart state
3. Calls a server action to update the cart on Shopify

Sources: [components/cart/add-to-cart.tsx](), [components/product/product-description.tsx:26]()

### Quantity Controls

The quantity controls appear in the cart modal and allow users to increase or decrease the quantity of items:

1. Plus and minus buttons for each cart item
2. When clicked, optimistically update the item quantity
3. Call a server action to update the quantity on Shopify

Sources: [components/cart/edit-item-quantity-button.tsx](), [components/cart/modal.tsx:174-188]()

### Delete Item Button

The delete button appears for each item in the cart modal:

1. When clicked, optimistically removes the item from the cart UI
2. Calls a server action to remove the item from Shopify

Sources: [components/cart/delete-item-button.tsx](), [components/cart/modal.tsx:126-129]()

## Integration with Shopify

The cart system integrates with Shopify's Storefront API to perform cart operations.

### Cart Functions

The `lib/shopify/index.ts` file contains several functions that interact with Shopify:

| Function | Description |
|----------|-------------|
| `createCart()` | Creates a new cart in Shopify |
| `addToCart()` | Adds items to a Shopify cart |
| `removeFromCart()` | Removes items from a Shopify cart |
| `updateCart()` | Updates items in a Shopify cart |
| `getCart()` | Retrieves the current cart data |

Each function:
1. Makes a GraphQL request to Shopify's Storefront API
2. Processes the response
3. Transforms the data structure if needed

Sources: [lib/shopify/index.ts:216-284]()

### Cart Data Transformation

The cart data from Shopify is transformed using the `reshapeCart` function:

```javascript
const reshapeCart = (cart: ShopifyCart): Cart => {
  if (!cart.cost?.totalTaxAmount) {
    cart.cost.totalTaxAmount = {
      amount: '0.0',
      currencyCode: cart.cost.totalAmount.currencyCode
    };
  }

  return {
    ...cart,
    lines: removeEdgesAndNodes(cart.lines)
  };
};
```

This function:
1. Ensures the cart has default values for missing fields
2. Flattens the GraphQL edges and nodes structure
3. Returns a simplified cart structure for the application

Sources: [lib/shopify/index.ts:125-137]()

## Data Flow

The data flow in the cart system follows this pattern:

```mermaid
sequenceDiagram
    participant User
    participant UI as UI Components
    participant Context as Cart Context
    participant Server as Server Actions
    participant Shopify as Shopify API
    
    %% Initial cart creation
    User->>UI: Visit site
    UI->>Context: Check for cart
    Context->>Server: createCartAndSetCookie()
    Server->>Shopify: Create cart mutation
    Shopify-->>Server: New cart data
    Server->>Context: Store cart ID in cookie
    
    %% Add to cart flow
    User->>UI: Click "Add to Cart"
    UI->>Context: Optimistic update
    UI->>Server: addItem() server action
    Server->>Shopify: Add to cart mutation
    Shopify-->>Server: Updated cart data
    Server->>Context: Revalidate cart data
    Context-->>UI: Updated cart state
    UI-->>User: Visual feedback
    
    %% Checkout flow
    User->>UI: Click "Proceed to Checkout"
    UI->>Server: redirectToCheckout()
    Server->>Shopify: Get cart (checkout URL)
    Server->>User: Redirect to Shopify checkout
```

Sources: [components/cart/actions.ts](), [lib/shopify/index.ts](), [components/cart/modal.tsx](), [components/cart/add-to-cart.tsx]()

## Summary

The cart system in Next.js Commerce provides a complete shopping cart experience by integrating with Shopify's Storefront API. It uses a combination of client components and server actions to deliver a responsive and efficient user experience with features like:

1. Persistent cart storage
2. Real-time optimistic updates
3. Complete cart management
4. Seamless checkout integration

The architecture follows modern React patterns, using React Context for state management and server actions for backend operations, making it highly maintainable and extensible.

Sources: [app/layout.tsx](), [components/cart/modal.tsx](), [components/cart/actions.ts](), [lib/shopify/index.ts]()

---

# Page: Layout and Navigation

# Layout and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [app/[page]/layout.tsx](app/[page]/layout.tsx)
- [app/api/revalidate/route.ts](app/api/revalidate/route.ts)
- [app/page.tsx](app/page.tsx)
- [app/search/children-wrapper.tsx](app/search/children-wrapper.tsx)
- [app/search/layout.tsx](app/search/layout.tsx)
- [app/search/loading.tsx](app/search/loading.tsx)
- [components/cart/modal.tsx](components/cart/modal.tsx)
- [components/layout/footer.tsx](components/layout/footer.tsx)
- [components/layout/navbar/index.tsx](components/layout/navbar/index.tsx)
- [components/layout/navbar/mobile-menu.tsx](components/layout/navbar/mobile-menu.tsx)
- [components/layout/navbar/search.tsx](components/layout/navbar/search.tsx)
- [components/layout/search/filter/index.tsx](components/layout/search/filter/index.tsx)
- [components/layout/search/filter/item.tsx](components/layout/search/filter/item.tsx)
- [components/product/product-description.tsx](components/product/product-description.tsx)

</details>



This document details the layout and navigation components of the Next.js Commerce application. It covers the core structure of the site including the navbar, footer, mobile navigation, and how these components work together to create a cohesive user experience.

For information about product pages, see [Product Pages](#3.1). For details on the cart implementation, see [Cart System](#3.3).

## Core Layout Structure

The Next.js Commerce application uses a composition of layout components that provide consistent structure across all pages. The main layout components include:

- **Navbar** - The top navigation bar with menu items, search, and cart
- **Mobile Menu** - A responsive menu for mobile devices
- **Footer** - The site footer with links and copyright information
- **Cart Modal** - A slide-in cart interface

```mermaid
flowchart TD
    subgraph "Layout Structure"
        Root["Root Layout"]
        Navbar["Navbar Component"]
        Footer["Footer Component"]
        
        subgraph "Navbar Components"
            Logo["LogoSquare"]
            Menu["Menu Items"]
            SearchComp["Search Component"]
            CartModal["Cart Modal"]
            MobileMenu["Mobile Menu"]
        end
        
        Root --> Navbar
        Root --> Content["Page Content"]
        Root --> Footer
        
        Navbar --> Logo
        Navbar --> Menu
        Navbar --> SearchComp
        Navbar --> CartModal
        Navbar --> MobileMenu
    end
```

Sources: [components/layout/navbar/index.tsx:12-61](), [components/layout/footer.tsx:10-71](), [app/page.tsx:13-21]()

## Navbar Component

The Navbar is a server component that fetches menu items from Shopify and provides the main navigation interface. It's responsive, with different layouts for desktop and mobile screens.

```mermaid
flowchart TD
    subgraph "Navbar Structure"
        Navbar["Navbar Component"]
        
        subgraph "Mobile View Components"
            MobileMenu["MobileMenu"]
            MobileSearch["Search (in mobile menu)"]
        end
        
        subgraph "Desktop View Components"
            Logo["LogoSquare + SITE_NAME"]
            MenuItems["Menu Items from Shopify"]
            Search["Search Component"]
            Cart["CartModal"]
        end
        
        Navbar --> |"md:hidden"| MobileMenu
        Navbar --> |"flex w-full"| Logo
        Navbar --> |"hidden md:flex"| MenuItems
        Navbar --> |"hidden md:flex md:w-1/3"| Search
        Navbar --> |"flex justify-end md:w-1/3"| Cart
        
        MobileMenu --> MobileSearch
    end
```

The Navbar component:

1. Fetches menu items from Shopify using `getMenu('next-js-frontend-header-menu')`
2. Renders a responsive layout that adapts to screen size
3. Shows a hamburger menu on mobile and horizontal links on desktop
4. Integrates the search component and cart modal

Sources: [components/layout/navbar/index.tsx:12-61]()

## Mobile Navigation

The mobile navigation is a client component that provides a slide-in menu for smaller screens.

```mermaid
sequenceDiagram
    participant User as "User"
    participant MobileButton as "Hamburger Button"
    participant MobileMenu as "MobileMenu Component"
    participant Dialog as "Headless UI Dialog"
    participant SearchComp as "Search Component"
    participant Navigation as "Next.js Navigation"
    
    User->>MobileButton: Taps menu button
    MobileButton->>MobileMenu: openMobileMenu()
    MobileMenu->>Dialog: setIsOpen(true)
    Dialog-->>User: Displays slide-in menu
    
    alt User searches
        User->>SearchComp: Enters search query
        SearchComp->>Navigation: Submits search form
        Navigation-->>MobileMenu: Path/search params change
        MobileMenu->>Dialog: setIsOpen(false)
    else User selects menu item
        User->>MobileMenu: Taps menu item
        MobileMenu->>Navigation: Navigate to new page
        Navigation-->>MobileMenu: Path changes
        MobileMenu->>Dialog: setIsOpen(false)
    end
```

Key features of the mobile menu:

- Uses Headless UI's Dialog and Transition components for smooth animations
- Automatically closes when navigating to a new page or when the screen is resized to desktop width
- Includes the search component for product search on mobile
- Renders the same menu items as the desktop navbar

Sources: [components/layout/navbar/mobile-menu.tsx:12-100]()

## Search Component

The search functionality is integrated into both desktop and mobile navigation.

```mermaid
flowchart LR
    subgraph "Search Flow"
        SearchInput["Search Input"]
        SearchForm["Next.js Form"]
        SearchResults["Search Results Page"]
        
        SearchInput -->|"submits"| SearchForm
        SearchForm -->|"action='/search'"| SearchResults
    end
```

The Search component:

1. Uses Next.js Form component for form submission
2. Preserves current search query using `useSearchParams`
3. Includes a magnifying glass icon for visual clarity
4. Has a skeleton component for loading states

Sources: [components/layout/navbar/search.tsx:7-40]()

## Footer Component

The Footer is a server component that provides site-wide links and information.

```mermaid
flowchart TD
    subgraph "Footer Structure"
        Footer["Footer Component"]
        LogoSection["Logo + Site Name"]
        MenuSection["Footer Menu from Shopify"]
        DeploySection["Deploy on Vercel Button"]
        CopyrightSection["Copyright Info + Links"]
        
        Footer --> LogoSection
        Footer --> MenuSection
        Footer --> DeploySection
        Footer --> CopyrightSection
    end
```

Key features of the Footer:

- Fetches menu items from Shopify using `getMenu('next-js-frontend-footer-menu')`
- Displays the site logo and name
- Shows copyright information with dynamically calculated year
- Includes links to source code and Vercel deployment
- Uses Suspense for loading states

Sources: [components/layout/footer.tsx:10-71]()

## Cart Modal

The Cart Modal is a client component that provides a slide-in shopping cart interface.

```mermaid
flowchart TD
    subgraph "Cart Modal Flow"
        OpenCart["OpenCart Button"]
        CartModal["CartModal Component"]
        CartDialog["Headless UI Dialog"]
        CartContext["useCart Context"]
        
        subgraph "Empty Cart State"
            EmptyView["Empty Cart Message"]
        end
        
        subgraph "Cart With Items"
            ItemsList["Cart Items List"]
            ItemControls["Item Quantity Controls"]
            CartSummary["Price Summary"]
            CheckoutButton["Checkout Button"]
        end
        
        OpenCart -->|"openCart()"| CartModal
        CartModal -->|"isOpen state"| CartDialog
        CartModal -->|"reads cart"| CartContext
        
        CartDialog -->|"cart.lines.length === 0"| EmptyView
        CartDialog -->|"cart.lines.length > 0"| ItemsList
        ItemsList --> ItemControls
        ItemsList --> CartSummary
        CartSummary --> CheckoutButton
    end
```

Key features of the Cart Modal:

- Uses Headless UI's Dialog and Transition for smooth animations
- Connects to the cart context to access cart state
- Automatically opens when items are added to the cart
- Displays cart items with image, title, price, and quantity controls
- Shows subtotal, taxes, and total price
- Provides a checkout button that redirects to Shopify checkout

Sources: [components/cart/modal.tsx:24-256]()

## Page-Specific Layouts

The application uses different layouts for specific page types to provide appropriate context and functionality.

### Home Page Layout

The home page includes the ThreeItemGrid and Carousel components, followed by the Footer.

Sources: [app/page.tsx:13-21]()

### Search Page Layout

The search page has a specialized layout with collections navigation, filter sorting, and the main product grid.

```mermaid
flowchart LR
    subgraph "Search Page Layout"
        Layout["SearchLayout"]
        CollectionsNav["Collections (Left Sidebar)"]
        ContentArea["Search Results Content"]
        SortingFilter["Sort by Filter (Right Sidebar)"]
        FooterComp["Footer Component"]
        
        Layout --> CollectionsNav
        Layout --> ContentArea
        Layout --> SortingFilter
        Layout --> FooterComp
    end
```

Sources: [app/search/layout.tsx:8-31](), [app/search/loading.tsx:3-18]()

### Generic Page Layout

For generic pages (about, terms, etc.), the application uses a simple centered layout.

Sources: [app/[page]/layout.tsx:3-12]()

## Layout Component Hierarchy

The following diagram shows the complete hierarchy of layout components and how they're connected:

```mermaid
flowchart TD
    subgraph "App Root"
        RootLayout["Root Layout"]
    end
    
    subgraph "Primary Layouts"
        Navbar["Navbar Component"]
        PageContent["Page-specific Content"]
        Footer["Footer Component"]
    end
    
    subgraph "Navbar Components"
        MobileMenuButton["Mobile Menu Button (md:hidden)"]
        LogoLink["Logo + Site Name Link"]
        DesktopMenuItems["Desktop Menu Items (hidden md:flex)"]
        SearchComponent["Search Component (hidden md:flex)"]
        CartButton["Cart Button"]
    end
    
    subgraph "Mobile Menu Components"
        MobileDialog["Mobile Dialog"]
        CloseButton["Close Button"]
        MobileSearch["Mobile Search"]
        MobileMenuItems["Mobile Menu Items"]
    end
    
    subgraph "Cart Components"
        CartModal["Cart Modal"]
        CartList["Cart Items List"]
        CartSummary["Price Summary"]
        CheckoutButton["Checkout Button"]
    end
    
    RootLayout --> Navbar
    RootLayout --> PageContent
    RootLayout --> Footer
    
    Navbar --> MobileMenuButton
    Navbar --> LogoLink
    Navbar --> DesktopMenuItems
    Navbar --> SearchComponent
    Navbar --> CartButton
    
    MobileMenuButton --> MobileDialog
    MobileDialog --> CloseButton
    MobileDialog --> MobileSearch
    MobileDialog --> MobileMenuItems
    
    CartButton --> CartModal
    CartModal --> CartList
    CartModal --> CartSummary
    CartModal --> CheckoutButton
```

Sources: [components/layout/navbar/index.tsx:12-61](), [components/layout/navbar/mobile-menu.tsx:12-100](), [components/cart/modal.tsx:24-256](), [components/layout/footer.tsx:10-71]()

## Responsive Design Implementation

The layout system implements responsive design through:

1. **Media queries** - Using Tailwind's responsive prefixes (`md:`, `lg:`, etc.)
2. **Component visibility** - Showing/hiding components based on screen size
3. **Adaptive layouts** - Changing the layout structure for different viewports

For example, the navbar changes from a horizontal menu on desktop to a hamburger menu on mobile:

| Screen Size | Navigation Display |
|-------------|-------------------|
| Mobile (<768px) | Hamburger menu with slide-in panel |
| Desktop (≥768px) | Horizontal menu items with search |

The mobile menu also has logic to automatically close when the viewport is resized:

```typescript
useEffect(() => {
  const handleResize = () => {
    if (window.innerWidth > 768) {
      setIsOpen(false);
    }
  };
  window.addEventListener('resize', handleResize);
  return () => window.removeEventListener('resize', handleResize);
}, [isOpen]);
```

Sources: [components/layout/navbar/mobile-menu.tsx:19-27]()

## Dark Mode Support

The layout components support dark mode through Tailwind CSS classes. Key dark mode implementations include:

- Text colors: `text-black dark:text-white`
- Background colors: `bg-white/80 dark:bg-black/80`
- Border colors: `border-neutral-200 dark:border-neutral-700`

This ensures a consistent visual experience in both light and dark themes across the application.

Sources: [components/layout/navbar/index.tsx:40-42](), [components/layout/footer.tsx:18-66](), [components/cart/modal.tsx:77-254]()

## Menu Data Management

Menus are fetched from Shopify using the `getMenu` function:

```mermaid
flowchart LR
    subgraph "Menu Data Flow"
        Navbar["Navbar Component"]
        Footer["Footer Component"]
        GetMenu["getMenu() Function"]
        ShopifyAPI["Shopify API"]
        HeaderMenu["'next-js-frontend-header-menu'"]
        FooterMenu["'next-js-frontend-footer-menu'"]
        
        Navbar -->|"getMenu(HeaderMenu)"| GetMenu
        Footer -->|"getMenu(FooterMenu)"| GetMenu
        GetMenu --> ShopifyAPI
        ShopifyAPI -->|"return menu data"| GetMenu
        GetMenu -->|"return parsed menu"| Navbar
        GetMenu -->|"return parsed menu"| Footer
    end
```

Key aspects of menu management:

1. Navbar fetches the header menu with `getMenu('next-js-frontend-header-menu')`
2. Footer fetches the footer menu with `getMenu('next-js-frontend-footer-menu')`
3. Both menus are managed in Shopify, allowing content updates without code changes
4. Menu items include titles and paths for navigation

Sources: [components/layout/navbar/index.tsx:13](), [components/layout/footer.tsx:14]()

## Summary

The Layout and Navigation system provides a flexible, responsive structure for the Next.js Commerce application. It uses a combination of server and client components to create a seamless user experience across different devices and screen sizes. The system leverages Shopify for menu management, allowing content changes without code modifications, and implements responsive design patterns for optimal display on all devices.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/launch.json](.vscode/launch.json)
- [package.json](package.json)
- [tsconfig.json](tsconfig.json)

</details>



This guide provides essential information for developers working with the Next.js Commerce codebase. It covers development environment setup, workflow, key commands, debugging configurations, and best practices for contributing to or customizing the project.

For specific details about TypeScript configuration, see [TypeScript Configuration](#4.1). For information about building and deploying the application, refer to [Build and Deployment](#4.2). For in-depth debugging techniques, check [Debugging and Development](#4.3).

## Development Environment Overview

The Next.js Commerce project is built on modern web technologies, requiring a specific development environment setup for optimal workflow.

```mermaid
flowchart TB
    subgraph "Development Environment"
        Node["Node.js"]
        PNPM["Package Manager (pnpm)"]
        IDE["IDE/Code Editor (VS Code recommended)"]
        Git["Git"]
        
        Node --> PNPM
        PNPM --> DependencyInstall["Install Dependencies"]
        IDE --> Extensions["Extensions (TypeScript, Tailwind, Prettier)"]
        Git --> CodeBase["Clone Repository"]
        
        CodeBase --> DependencyInstall
        DependencyInstall --> DevServer["Development Server"]
    end
    
    subgraph "Development Workflow"
        DevServer --> LocalDevelopment["Local Development"]
        LocalDevelopment --> Testing["Testing"]
        Testing --> BuildProcess["Build Process"]
    end
    
    DevServer -- "pnpm dev" --> Turbopack["Turbopack (Fast Refresh)"]
    Turbopack --> LocalDevelopment
```

**Diagram Title: Development Environment and Workflow**

Sources: [package.json:3-10]()

## Setting Up Your Development Environment

### Prerequisites

- **Node.js**: Latest LTS version recommended
- **pnpm**: Used as the package manager for this project
- **IDE**: VS Code recommended with extensions for TypeScript, Tailwind CSS, and Prettier
- **Git**: For version control

### Initial Setup

1. Clone the repository
2. Install dependencies using pnpm:
   ```bash
   pnpm install
   ```
3. Set up environment variables (see [Environment Configuration](#2.2) for details)
4. Start the development server:
   ```bash
   pnpm dev
   ```

Sources: [package.json:3-10]()

## Development Tools and Configuration

The Next.js Commerce project relies on several key technologies and configuration files that developers should be familiar with.

```mermaid
flowchart TB
    subgraph "Core Technologies"
        NextJS["Next.js v15.3.0-canary.13"]
        React["React v19.0.0"]
        TypeScript["TypeScript v5.8.2"]
        TailwindCSS["Tailwind CSS v4.0.14"]
    end
    
    subgraph "Configuration Files"
        TSConfig["tsconfig.json"]
        PackageJSON["package.json"]
        VSCodeConfig[".vscode/launch.json"]
    end
    
    subgraph "Development Tools"
        Turbopack["Turbopack"]
        Prettier["Prettier"]
    end
    
    NextJS --- React
    NextJS --- TypeScript
    NextJS --- TailwindCSS
    
    TypeScript --> TSConfig
    NextJS --> PackageJSON
    Turbopack --> DevCommand["pnpm dev --turbopack"]
    Prettier --> PrettierCommand["pnpm prettier"]
    
    VSCodeConfig --> DebuggingConfigs["Debugging Configurations"]
```

**Diagram Title: Development Tools and Configuration**

Sources: [package.json:11-33](), [tsconfig.json:1-28](), [.vscode/launch.json:1-28]()

### Key Technologies

| Technology | Version | Purpose |
|------------|---------|---------|
| Next.js | 15.3.0-canary.13 | React framework with server and client components |
| React | 19.0.0 | UI library |
| TypeScript | 5.8.2 | Type-safe JavaScript |
| Tailwind CSS | 4.0.14 | Utility-first CSS framework |
| Turbopack | - | Next.js bundler for fast refresh |
| Prettier | 3.5.3 | Code formatter |

Sources: [package.json:11-33]()

### Configuration Files

- **package.json**: Defines dependencies, scripts, and project metadata
- **tsconfig.json**: TypeScript compiler options and configuration
- **.vscode/launch.json**: VS Code debugging configurations

Sources: [package.json:1-34](), [tsconfig.json:1-28](), [.vscode/launch.json:1-28]()

## Development Workflow

The Next.js Commerce codebase follows a structured development workflow from local development to testing.

### Development Commands

| Command | Description |
|---------|-------------|
| `pnpm dev` | Starts the development server with Turbopack for fast refresh |
| `pnpm build` | Builds the application for production |
| `pnpm start` | Starts the production server (after build) |
| `pnpm prettier` | Formats code with Prettier |
| `pnpm prettier:check` | Checks code formatting without modifying files |
| `pnpm test` | Runs the test suite (currently just formatting checks) |

Sources: [package.json:3-10]()

### TypeScript Configuration

The project uses TypeScript with strict type checking enabled. The configuration in `tsconfig.json` includes settings for:

- ES2015 target with modern DOM and ESNext libraries
- Strict type checking
- Module resolution for Next.js
- Base URL configuration for import paths
- Incremental builds for better performance

For detailed information on TypeScript configuration, see [TypeScript Configuration](#4.1).

Sources: [tsconfig.json:2-25]()

## Debugging

The project includes preconfigured debugging setups for VS Code, facilitating different debugging scenarios.

```mermaid
flowchart LR
    subgraph "VS Code Debugging Configurations"
        ServerSide["Next.js: debug server-side"]
        ClientSide["Next.js: debug client-side"]
        FullStack["Next.js: debug full stack"]
    end
    
    subgraph "Debugging Targets"
        ServerCode["Server Components & Actions"]
        ClientCode["Client Components & Browser Code"]
        BothLayers["Full Application Stack"]
    end
    
    ServerSide --> NodeTerminal["node-terminal"]
    ClientSide --> ChromeDebugger["Chrome debugger"]
    FullStack --> Combined["Combined approach"]
    
    NodeTerminal --> ServerCode
    ChromeDebugger --> ClientCode
    Combined --> BothLayers
    
    ServerSide -- "pnpm dev" --> DevServer["Development Server"]
    ClientSide -- "http://localhost:3000" --> Browser["Browser"]
    FullStack -- "Advanced configuration" --> ServerReadyAction["serverReadyAction pattern"]
```

**Diagram Title: Debugging Configuration Options**

Sources: [.vscode/launch.json:1-28]()

### Available Debugging Configurations

1. **Server-Side Debugging**
   - Type: Node Terminal
   - Command: `pnpm dev`
   - Use for debugging server components, server actions, and API routes

2. **Client-Side Debugging**
   - Type: Chrome
   - URL: http://localhost:3000
   - Use for debugging client components and browser-side code

3. **Full Stack Debugging**
   - Combines server and client debugging
   - Uses `serverReadyAction` to launch Chrome debugger automatically when server is ready

To use these configurations, open the Debug panel in VS Code and select the appropriate configuration from the dropdown menu.

Sources: [.vscode/launch.json:3-27]()

## Performance Considerations

When developing with Next.js Commerce, be mindful of these performance considerations:

1. **Turbopack Usage**: The development server uses Turbopack for faster refresh times compared to webpack. It's enabled by default with `pnpm dev`.

2. **Server Components**: Leverage React Server Components for data fetching operations to reduce client-side JavaScript.

3. **TypeScript Strict Mode**: The project uses strict TypeScript settings which help catch errors early but may require more precise typing.

4. **Code Formatting**: Run `pnpm prettier` before committing changes to ensure consistent code style.

Sources: [package.json:4](), [tsconfig.json:8]()

## Next Steps

The Next.js Commerce codebase is designed to be extensible and customizable. To continue your development journey:

1. Explore the TypeScript configuration details in [TypeScript Configuration](#4.1)
2. Learn about building and deploying in [Build and Deployment](#4.2)
3. Discover advanced debugging techniques in [Debugging and Development](#4.3)
4. Understand the commerce integration in [Commerce Integration](#2)

For component-level development, see [Core Components](#3) for details on the key React components that make up the application.

Sources: [package.json:1-34](), [tsconfig.json:1-28](), [.vscode/launch.json:1-28]()

---

# Page: TypeScript Configuration

# TypeScript Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tsconfig.json](tsconfig.json)

</details>



This document explains the TypeScript configuration in the Next.js Commerce application, detailing how TypeScript is set up and configured to provide type safety and enhanced developer experience. For information about building and deploying the application, see [Build and Deployment](#4.2).

## Overview

The Next.js Commerce application uses TypeScript to provide static type checking, improving code reliability and developer productivity. TypeScript is configured through the `tsconfig.json` file at the root of the project, which specifies compiler options and included files.

```mermaid
flowchart LR
    subgraph "TypeScript Integration"
        TSConfig["tsconfig.json"]
        TSCompiler["TypeScript Compiler"]
        NextTypes["Next.js Types\n(.next/types)"]
        AppTypes["Application Types\n(*.ts/*.tsx)"]
        ShopifyTypes["Commerce Types\n(lib/shopify/types)"]
    end

    TSConfig --> TSCompiler
    NextTypes --> TSCompiler
    AppTypes --> TSCompiler
    ShopifyTypes --> TSCompiler
    
    TSCompiler --> NextBuild["Next.js Build Process"]
```

Sources: [tsconfig.json:1-28]()

## Configuration File Structure

The TypeScript configuration for the project is defined in the `tsconfig.json` file, which contains three main sections:

1. **compilerOptions**: Settings that control the TypeScript compiler behavior
2. **include**: Patterns that specify which files to include in the compilation
3. **exclude**: Patterns that specify which files to exclude from compilation

```mermaid
flowchart TB
    subgraph "tsconfig.json"
        CO["compilerOptions"]
        INC["include"]
        EXC["exclude"]
    end
    
    subgraph "compilerOptions"
        TS["target, module"]
        Strict["strict mode settings"]
        NextIntegration["Next.js integration"]
        PathResolution["path resolution"]
    end
    
    CO --> TS
    CO --> Strict
    CO --> NextIntegration
    CO --> PathResolution
    
    INC --> Files["next-env.d.ts\n**/*.ts\n**/*.tsx\n.next/types/**/*.ts"]
    EXC --> Excluded["node_modules"]
```

Sources: [tsconfig.json:1-28]()

## Compiler Options

The `compilerOptions` in the `tsconfig.json` file control how TypeScript compiles code. Below is an explanation of key settings used in the project:

| Option | Value | Purpose |
|--------|-------|---------|
| `target` | `"es2015"` | Specifies ECMAScript target version for compiled JavaScript |
| `lib` | `["dom", "dom.iterable", "esnext"]` | Includes type definitions for DOM APIs and latest ECMAScript features |
| `strict` | `true` | Enables all strict type checking options |
| `noEmit` | `true` | Does not emit output files (Next.js handles transpilation) |
| `jsx` | `"preserve"` | Preserves JSX to be handled by Next.js |
| `baseUrl` | `"."` | Sets the base directory for resolving non-relative module names |
| `noUncheckedIndexedAccess` | `true` | Adds `undefined` to indexed access results for safety |
| `isolatedModules` | `true` | Ensures each file can be safely transpiled without relying on other imports |

These settings are optimized for a Next.js application with a focus on type safety and modern JavaScript features.

Sources: [tsconfig.json:2-24]()

## Integration with Next.js

The configuration includes specific settings to integrate with Next.js:

```mermaid
flowchart TB
    subgraph "TypeScript-Next.js Integration"
        TSConfig["tsconfig.json"]
        NextPlugin["Next.js Plugin"]
        NextEnvTypes["next-env.d.ts"]
        GeneratedTypes[".next/types"]
    end

    TSConfig --> NextPlugin
    NextPlugin --> AppDir["App Directory Type Support"]
    NextPlugin --> ServerComponents["Server Component Types"]
    NextPlugin --> ClientComponents["Client Component Types"]
    
    NextEnvTypes --> NextJSAPI["Next.js API Types"]
    GeneratedTypes --> Routes["Route Types"]
    GeneratedTypes --> Metadata["Metadata Types"]
```

Key Next.js integration points in the TypeScript configuration:

1. The `plugins` array includes the Next.js plugin, which enables special type checking for Next.js features
2. The `include` array includes `next-env.d.ts` and `.next/types/**/*.ts` to incorporate Next.js type definitions
3. The `jsx` setting is set to `"preserve"` to let Next.js handle JSX transformation
4. The `incremental` option is enabled to improve build performance for subsequent builds

Sources: [tsconfig.json:17-24](), [tsconfig.json:26]()

## Type Safety Features

The TypeScript configuration in this project emphasizes type safety through several key settings:

1. **Strict Mode**: The `strict` flag enables a suite of strict type checking options:
   - `strictNullChecks`: Ensures null and undefined are handled explicitly
   - `strictFunctionTypes`: Enforces stricter checking of function types
   - `strictBindCallApply`: Provides stronger typing for bind, call, and apply methods
   - `strictPropertyInitialization`: Ensures class properties are initialized

2. **Index Access Safety**: The `noUncheckedIndexedAccess` option adds `undefined` when accessing items using an index, preventing potential runtime errors from accessing undefined array elements or object properties.

3. **Consistent Casing**: The `forceConsistentCasingInFileNames` option ensures consistent file naming conventions across different operating systems.

These settings collectively create a strongly-typed environment that catches potential errors during development rather than at runtime.

Sources: [tsconfig.json:8-9](), [tsconfig.json:19]()

## File Inclusion and Exclusion

The configuration specifies which files should be processed by the TypeScript compiler:

| Section | Patterns | Description |
|---------|----------|-------------|
| `include` | `next-env.d.ts` | Next.js type declarations |
| | `**/*.ts` | All TypeScript files |
| | `**/*.tsx` | All TypeScript React files |
| | `.next/types/**/*.ts` | Generated type definitions from Next.js |
| `exclude` | `node_modules` | Excludes third-party dependencies |

This ensures that all application code is type-checked while ignoring the `node_modules` directory for performance.

Sources: [tsconfig.json:26-27]()

## Module Resolution

The configuration uses the following module resolution settings:

1. **module**: Set to `"esnext"` to support modern JavaScript module syntax
2. **moduleResolution**: Set to `"node"` to use Node.js-style module resolution
3. **esModuleInterop**: Enabled to improve compatibility between CommonJS and ES Modules
4. **resolveJsonModule**: Allows importing JSON files as modules

This configuration supports modern JavaScript patterns while maintaining compatibility with various module formats.

Sources: [tsconfig.json:12-14]()

## TypeScript in the Development Workflow

TypeScript is integrated into the development workflow as follows:

```mermaid
flowchart LR
    Dev["Developer writes\n.ts/.tsx code"]
    TSCheck["TypeScript\ntype-checking"]
    NextDev["next dev\ncommand"]
    BuildTime["Build-time\ntype checking"]
    RunTime["Runtime\napplication"]
    
    Dev --> TSCheck
    TSCheck -- "Pass" --> NextDev
    TSCheck -- "Fail" --> Dev
    NextDev --> BuildTime
    BuildTime -- "Pass" --> RunTime
    BuildTime -- "Fail" --> Dev
```

The type checking occurs at multiple stages:
1. In the editor/IDE through TypeScript language server
2. During development with the Next.js development server
3. During the build process

This multi-layered approach ensures type safety throughout the development lifecycle.

Sources: [tsconfig.json:1-28]()

## Best Practices for TypeScript in Next.js Commerce

When working with TypeScript in this codebase, follow these best practices:

1. **Maintain strict typing**: The project uses strict mode, so avoid using `any` types where possible
2. **Leverage path mapping**: Use the baseUrl setting to import from the project root
3. **Use Next.js type definitions**: For server components, client components, and server actions, leverage Next.js-specific types
4. **Respect component boundaries**: Ensure proper typing at component boundaries, especially between server and client components

The configuration is optimized for Next.js Commerce and should not require modifications for normal development work.

Sources: [tsconfig.json:8](), [tsconfig.json:18]()

---

# Page: Build and Deployment

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [app/sitemap.ts](app/sitemap.ts)
- [components/icons/logo.tsx](components/icons/logo.tsx)
- [lib/type-guards.ts](lib/type-guards.ts)
- [lib/utils.ts](lib/utils.ts)
- [package.json](package.json)

</details>



This document provides a comprehensive guide to the build and deployment processes for Next.js Commerce. It covers the build configuration, environment setup, development workflow, and production deployment options. For information about debugging during development, see [Debugging and Development](#4.3).

## Build Configuration

Next.js Commerce uses a standardized build process with specific scripts and environment configuration requirements.

### Build Scripts

The project defines several build and development scripts in its package.json:

```
dev: "next dev --turbopack"    # Run development server with Turbopack
build: "next build"            # Build for production
start: "next start"            # Run production server
prettier: "prettier --write --ignore-unknown ."   # Format code
prettier:check: "prettier --check --ignore-unknown ."  # Check code formatting
test: "pnpm prettier:check"    # Run tests (currently just formatting check)
```

Sources: [package.json:3-10]()

### Dependencies and Technologies

The application is built on modern web technologies:

| Technology | Version | Purpose |
|------------|---------|---------|
| Next.js | 15.3.0-canary.13 | React framework |
| React | 19.0.0 | UI library |
| TypeScript | 5.8.2 | Type checking |
| Tailwind CSS | 4.0.14 | Styling |
| Turbopack | (integrated with Next.js) | Fast bundling during development |

Sources: [package.json:11-33]()

## Environment Configuration

The application requires specific environment variables to function properly.

### Required Environment Variables

| Variable | Purpose | Required |
|----------|---------|----------|
| COMPANY_NAME | Company name displayed in UI components | Yes |
| SITE_NAME | Site name for UI and metadata | Yes |
| SHOPIFY_REVALIDATION_SECRET | Secret for Shopify webhook revalidation | Yes |
| SHOPIFY_STOREFRONT_ACCESS_TOKEN | Authentication for Shopify Storefront API | Yes |
| SHOPIFY_STORE_DOMAIN | Shopify domain (format: your-store.myshopify.com) | Yes |

Sources: [.env.example:1-5](), [lib/utils.ts:22-51]()

### Environment Validation

The application validates environment variables at runtime through the `validateEnvironmentVariables` function:

```mermaid
flowchart TD
    A["Application Start"] --> B["validateEnvironmentVariables()"]
    B --> C{"Check required<br>environment variables"}
    C -->|"Missing variables"| D["Throw detailed error<br>with missing variables"]
    C -->|"All present"| E{"Check<br>SHOPIFY_STORE_DOMAIN<br>format"}
    E -->|"Invalid format"| F["Throw format<br>error message"]
    E -->|"Valid format"| G["Continue<br>application startup"]
```

The validation ensures that:
1. All required environment variables are present
2. The Shopify domain is correctly formatted (no brackets)
3. Descriptive error messages are shown if validation fails

Sources: [lib/utils.ts:22-51]()

## Development Workflow

### Local Development Setup

To set up a local development environment:

```mermaid
flowchart LR
    A["Install Vercel CLI<br>npm i -g vercel"] --> B["Link with Vercel<br>vercel link"]
    B --> C["Pull environment variables<br>vercel env pull"]
    C --> D["Install dependencies<br>pnpm install"]
    D --> E["Start development server<br>pnpm dev"]
    E --> F["Access application<br>localhost:3000"]
```

The development server uses Turbopack for improved performance, providing fast refresh rates during development.

Sources: [README.md:46-61](), [package.json:4]()

### Development Build Process

The development build process leverages Next.js App Router and React Server Components:

```mermaid
flowchart TD
    A["Development Command<br>'pnpm dev --turbopack'"] --> B["Next.js Dev Server"]
    B --> C["Hot Module Replacement"]
    B --> D["Server Component<br>Rendering"]
    B --> E["Client Component<br>Hydration"]
    
    F["Environment Variables<br>.env"] --> B
    
    B --> G["Browser Preview<br>localhost:3000"]
    
    H["File Changes"] --> C
```

Sources: [package.json:4](), [README.md:5-7]()

## Production Deployment

### Build Process

The production build process compiles the application for optimal performance:

```mermaid
flowchart TD
    A["Build Command<br>'next build'"] --> B["Environment Validation"]
    B --> C["Next.js Build Process"]
    C --> D["Static HTML Generation<br>for Server Components"]
    C --> E["JavaScript Bundle<br>for Client Components"]
    C --> F["Asset Optimization"]
    
    G["Environment Variables"] --> B
    
    F --> H["Production-Ready<br>Build Output"]
    H --> I["Deployment Target<br>(Vercel)"]
```

Sources: [package.json:5](), [lib/utils.ts:22-51]()

### Vercel Deployment

The application is optimized for deployment on Vercel:

1. The README provides a "Deploy with Vercel" button for one-click deployment
2. The repository integrates with Vercel's build system
3. The application uses Vercel-specific environment variables like `VERCEL_PROJECT_PRODUCTION_URL` for URL generation

```mermaid
flowchart TD
    A["Deploy with Vercel Button"] --> B["GitHub Repository Clone"]
    B --> C["Environment Variable Setup"]
    C --> D["Automatic Build<br>and Deployment"]
    D --> E["Production URL Generated"]
    
    F["Manual Updates"] --> G["Git Push"]
    G --> H["Automatic CI/CD Pipeline"]
    H --> D
```

Sources: [README.md:1](), [lib/utils.ts:3-5]()

### Base URL Configuration

The application dynamically determines the base URL for links and SEO:

```typescript
export const baseUrl = process.env.VERCEL_PROJECT_PRODUCTION_URL
  ? `https://${process.env.VERCEL_PROJECT_PRODUCTION_URL}`
  : 'http://localhost:3000';
```

This ensures that URLs in the sitemap and other features are correctly formed in both development and production environments.

Sources: [lib/utils.ts:3-5](), [app/sitemap.ts:1-52]()

## Special Build Considerations

### Dynamic Sitemap Generation

The application generates a sitemap dynamically during build time:

```mermaid
flowchart LR
    A["sitemap.ts<br>export default"] --> B["validateEnvironmentVariables()"]
    B --> C["Define base routes"]
    C --> D["Fetch collections<br>from Shopify"]
    D --> E["Fetch products<br>from Shopify"]
    E --> F["Fetch pages<br>from Shopify"]
    F --> G["Combine all routes"]
    G --> H["Return sitemap<br>with URLs and timestamps"]
```

The sitemap includes:
- Base routes
- Collection pages with their paths
- Product pages with handles
- CMS pages with their handles

All URLs use the `baseUrl` utility to ensure correct absolute URLs.

Sources: [app/sitemap.ts:1-52](), [lib/utils.ts:3-5]()

### Environment Variables in Components

Some UI components directly access environment variables, such as the logo component:

```tsx
<svg
  xmlns="http://www.w3.org/2000/svg"
  aria-label={`${process.env.SITE_NAME} logo`}
  viewBox="0 0 32 28"
  {...props}
  className={clsx('h-4 w-4 fill-black dark:fill-white', props.className)}
>
```

This means that environment variables must be correctly set during build time for these components to render properly.

Sources: [components/icons/logo.tsx:3-16]()

## Troubleshooting Build Issues

Common issues during build and deployment:

1. **Missing Environment Variables**: Ensure all required variables from `.env.example` are set
2. **Shopify Configuration Errors**: Verify Shopify API access is correctly configured
3. **TypeScript Errors**: Check for type errors before building
4. **Build Failures**: Examine build logs for specific error messages

If the build fails with an environment variable error, check the error message for details about which variables are missing or incorrectly formatted.

Sources: [lib/utils.ts:22-51](), [.env.example:1-5]()

---

# Page: Debugging and Development

# Debugging and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/launch.json](.vscode/launch.json)
- [package.json](package.json)

</details>



This document explains the development workflows and debugging configurations available in the Next.js Commerce codebase. It provides guidance on setting up your development environment, running the application in development mode, and efficiently debugging both server-side and client-side code. For information about TypeScript configuration, see [TypeScript Configuration](#4.1). For details about the build process and deployment options, see [Build and Deployment](#4.2).

## Development Environment Setup

The Next.js Commerce project utilizes modern development tooling to provide an efficient workflow:

| Tool/Technology | Version | Purpose |
|-----------------|---------|---------|
| Next.js | 15.3.0-canary.13 | Framework for building React applications |
| React | 19.0.0 | UI library |
| TypeScript | 5.8.2 | Type checking |
| Tailwind CSS | 4.0.14 | Styling |
| Turbopack | Built into Next.js | Faster development experience |
| pnpm | - | Package management |

Sources: [package.json:11-33]()

## Development Workflow

### Development Command Structure

The following diagram illustrates the available development commands and their relationships:

```mermaid
flowchart TD
    subgraph "Development Commands"
        Dev["pnpm dev --turbopack"]
        Build["pnpm build"]
        Start["pnpm start"]
        Test["pnpm test"]
        Prettier["pnpm prettier"]
        PrettierCheck["pnpm prettier:check"]
    end
    
    Dev -->|"Development Mode"| NextDev["Next.js Dev Server"]
    Build -->|"Production Build"| NextBuild["Next.js Build"]
    Start -->|"Run Production Build"| NextStart["Next.js Server"]
    Test --> PrettierCheck
    Prettier -->|"Format Code"| Files["Project Files"]
    PrettierCheck -->|"Validate Format"| Files
    
    NextDev -->|"Hot Module Replacement"| Browser["Browser Preview"]
    NextBuild --> Artifacts["Build Artifacts"]
    Artifacts --> NextStart
    NextStart --> ProductionPreview["Production Preview"]
```

Sources: [package.json:3-10]()

### Running the Development Server

To start the development server with Turbopack for faster refresh times:

```bash
pnpm dev
```

This command runs Next.js in development mode with Turbopack enabled, providing significantly faster refresh times compared to the default webpack bundler. The application will be available at http://localhost:3000.

Sources: [package.json:4]()

### Code Formatting

The project enforces consistent code formatting using Prettier. Two commands are available:

- `pnpm prettier` - Automatically formats all files according to project style rules
- `pnpm prettier:check` - Verifies code formatting without making changes

The test script (`pnpm test`) runs the prettier check to ensure code formatting standards are maintained before commits.

Sources: [package.json:7-9]()

## Debugging Configurations

Next.js Commerce includes pre-configured debugging setups for Visual Studio Code that facilitate debugging both server-side and client-side code.

### VS Code Debugging Setup

```mermaid
flowchart TB
    subgraph "Debug Configurations"
        ServerSide["Next.js: debug server-side"]
        ClientSide["Next.js: debug client-side"]
        FullStack["Next.js: debug full stack"]
    end
    
    ServerSide -->|"node-terminal"| DevCommand["pnpm dev"]
    ClientSide -->|"chrome"| BrowserURL["http://localhost:3000"]
    FullStack -->|"node-terminal"| DevCommand
    FullStack -->|"serverReadyAction"| ChromeDebug["Chrome with DevTools"]
    
    DevCommand --> NextDevServer["Next.js Development Server"]
    NextDevServer --> ServerComponents["Server Components"]
    NextDevServer --> ServerActions["Server Actions"]
    NextDevServer --> ClientComponents["Client Components"]
    
    BrowserURL --> ClientComponents
    ChromeDebug --> ClientComponents
```

Sources: [.vscode/launch.json:1-28]()

### Server-Side Debugging

The "Next.js: debug server-side" configuration enables debugging of:
- Server Components
- Server Actions
- API routes
- Data fetching functions

To use this configuration:
1. Open VS Code
2. Select the Run and Debug panel
3. Choose "Next.js: debug server-side" from the dropdown
4. Start debugging (F5 or click the play button)

This configuration starts the Next.js development server in debug mode, allowing you to set breakpoints in server-side code and inspect variables during execution.

Sources: [.vscode/launch.json:4-9]()

### Client-Side Debugging

The "Next.js: debug client-side" configuration is designed for debugging:
- Client Components (those with `'use client'` directive)
- Browser-side JavaScript
- Event handlers and user interactions

To use this configuration:
1. Open VS Code
2. Select the Run and Debug panel
3. Choose "Next.js: debug client-side" from the dropdown
4. Start debugging

This launches Chrome and connects the VS Code debugger to it, allowing you to debug client-side code with breakpoints and variable inspection.

Sources: [.vscode/launch.json:10-15]()

### Full-Stack Debugging

The "Next.js: debug full stack" configuration provides comprehensive debugging capabilities for both server and client code simultaneously. This is particularly useful when debugging interactions between server and client components or server actions called from client components.

To use this configuration:
1. Open VS Code
2. Select the Run and Debug panel
3. Choose "Next.js: debug full stack" from the dropdown
4. Start debugging

This configuration:
- Starts the Next.js development server
- Waits for the server to be ready
- Automatically launches Chrome with debugging enabled
- Connects both server and client debuggers

Sources: [.vscode/launch.json:16-26]()

## Development Architecture

Understanding the development architecture helps identify where to look when debugging issues.

```mermaid
flowchart TD
    subgraph "Next.js Commerce Development Flow"
        Source["Source Files (.ts, .tsx)"]
        Turbopack["Turbopack Dev Server"]
        NextRuntime["Next.js Runtime"]
        
        subgraph "Code Execution"
            ServerExecution["Server Execution Environment"]
            ClientExecution["Client Execution Environment"]
        end
        
        Source --> Turbopack
        Turbopack --> NextRuntime
        NextRuntime --> ServerExecution
        NextRuntime --> ClientExecution
        
        ServerExecution --> ServerComponents["Server Components"]
        ServerExecution --> ServerActions["Server Actions"]
        ClientExecution --> ClientComponents["Client Components"]
        
        ServerComponents --> HTMLResponse["Initial HTML Response"]
        ServerActions --> JSONResponse["JSON Responses"]
        ClientComponents --> Interactive["Interactive UI Elements"]
        
        HTMLResponse --> Browser["Browser"]
        JSONResponse --> Browser
        Interactive --> Browser
    end
    
    subgraph "Debugging Points"
        ServerBreakpoints["Server Breakpoints"]
        ClientBreakpoints["Client Breakpoints"]
        NetworkInspection["Network Inspection"]
    end
    
    ServerExecution --- ServerBreakpoints
    ClientExecution --- ClientBreakpoints
    JSONResponse --- NetworkInspection
```

Sources: [package.json:4](), [.vscode/launch.json:1-28]()

## Troubleshooting Common Development Issues

### Module Resolution Issues

If you encounter module resolution errors:
1. Check that all dependencies are installed (`pnpm install`)
2. Verify import statements for correct paths
3. Restart the development server

### Debugging Breakpoints Not Hitting

If breakpoints aren't being hit:
1. Ensure you're using the correct debugging configuration for the code you're debugging
2. For server components, use server-side debugging
3. For client components, use client-side debugging
4. Check that source maps are properly generated

### Environment Variables

Environment variables must be properly configured for development:
1. Create a `.env.local` file at the project root
2. Add required variables (refer to [Environment Configuration](#2.2))
3. Restart the development server after changes
4. Remember that client-side variables must be prefixed with `NEXT_PUBLIC_`

### Turbopack Issues

If you encounter issues with Turbopack:
1. Try running without Turbopack by removing the `--turbopack` flag from the dev script
2. Check for Turbopack-specific warnings in the console
3. Ensure your Node.js version is compatible with Turbopack

## Development Best Practices

### Performance Optimization

- Use the React DevTools profiler to identify component rendering bottlenecks
- Minimize client-side JavaScript by using Server Components where possible
- Use React.memo for pure components that render frequently
- Implement proper data fetching patterns with caching strategies

### Code Quality

- Run `pnpm prettier:check` before committing changes
- Use VSCode's TypeScript integration for real-time type checking
- Follow the component architecture patterns established in the codebase
- Document complex logic with clear comments

### Efficient Server/Client Component Usage

- Keep data fetching and business logic in Server Components where possible
- Use Client Components only for interactive UI elements
- Be mindful of the "use client" directive placement to avoid unnecessary client JavaScript

## Conclusion

This document covers the essential aspects of debugging and development in the Next.js Commerce codebase. By utilizing the provided debugging configurations and understanding the development workflow, you can efficiently work with both server and client components.

For more information on TypeScript configuration, refer to [TypeScript Configuration](#4.1). For build and deployment details, see [Build and Deployment](#4.2).

Sources: [package.json:1-34](), [.vscode/launch.json:1-28]()