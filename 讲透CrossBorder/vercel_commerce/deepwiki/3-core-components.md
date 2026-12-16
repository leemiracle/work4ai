<!-- source: DeepWiki mcp.deepwiki.com · repo vercel/commerce · page 3 Core Components · fetched 2026-11-17 -->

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

