<!-- source: DeepWiki mcp.deepwiki.com · repo vercel/commerce · page 1 Overview · fetched 2026-11-17 -->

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

