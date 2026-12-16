<!-- source: DeepWiki mcp.deepwiki.com · repo bagisto/bagisto · page 8 Customer Experience · fetched 2026-11-17 -->

# Customer Experience

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Resources/assets/css/app.css](packages/Webkul/Admin/src/Resources/assets/css/app.css)
- [packages/Webkul/Admin/src/Resources/assets/fonts/bagisto-admin.woff](packages/Webkul/Admin/src/Resources/assets/fonts/bagisto-admin.woff)
- [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php](packages/Webkul/Shop/src/Http/Controllers/API/CartController.php)
- [packages/Webkul/Shop/src/Http/Controllers/API/CategoryController.php](packages/Webkul/Shop/src/Http/Controllers/API/CategoryController.php)
- [packages/Webkul/Shop/src/Http/Controllers/API/WishlistController.php](packages/Webkul/Shop/src/Http/Controllers/API/WishlistController.php)
- [packages/Webkul/Shop/src/Http/Resources/CartItemResource.php](packages/Webkul/Shop/src/Http/Resources/CartItemResource.php)
- [packages/Webkul/Shop/src/Http/Resources/CartResource.php](packages/Webkul/Shop/src/Http/Resources/CartResource.php)
- [packages/Webkul/Shop/src/Http/Resources/ProductResource.php](packages/Webkul/Shop/src/Http/Resources/ProductResource.php)
- [packages/Webkul/Shop/src/Http/Resources/WishlistResource.php](packages/Webkul/Shop/src/Http/Resources/WishlistResource.php)
- [packages/Webkul/Shop/src/Resources/views/checkout/cart/index.blade.php](packages/Webkul/Shop/src/Resources/views/checkout/cart/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/checkout/cart/mini-cart.blade.php](packages/Webkul/Shop/src/Resources/views/checkout/cart/mini-cart.blade.php)
- [packages/Webkul/Shop/src/Resources/views/compare/index.blade.php](packages/Webkul/Shop/src/Resources/views/compare/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/layouts/header/desktop/bottom.blade.php](packages/Webkul/Shop/src/Resources/views/components/layouts/header/desktop/bottom.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/layouts/header/desktop/top.blade.php](packages/Webkul/Shop/src/Resources/views/components/layouts/header/desktop/top.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/layouts/header/mobile/index.blade.php](packages/Webkul/Shop/src/Resources/views/components/layouts/header/mobile/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/media/index.blade.php](packages/Webkul/Shop/src/Resources/views/components/media/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/products/card.blade.php](packages/Webkul/Shop/src/Resources/views/components/products/card.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/shimmer/products/gallery.blade.php](packages/Webkul/Shop/src/Resources/views/components/shimmer/products/gallery.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/forgot-password.blade.php](packages/Webkul/Shop/src/Resources/views/customers/forgot-password.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/reset-password.blade.php](packages/Webkul/Shop/src/Resources/views/customers/reset-password.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/sign-in.blade.php](packages/Webkul/Shop/src/Resources/views/customers/sign-in.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/sign-up.blade.php](packages/Webkul/Shop/src/Resources/views/customers/sign-up.blade.php)
- [packages/Webkul/Shop/src/Resources/views/products/view.blade.php](packages/Webkul/Shop/src/Resources/views/products/view.blade.php)
- [packages/Webkul/Shop/src/Resources/views/products/view/gallery.blade.php](packages/Webkul/Shop/src/Resources/views/products/view/gallery.blade.php)
- [packages/Webkul/Shop/src/Resources/views/products/view/reviews.blade.php](packages/Webkul/Shop/src/Resources/views/products/view/reviews.blade.php)
- [packages/Webkul/Shop/src/Routes/api.php](packages/Webkul/Shop/src/Routes/api.php)
- [public/themes/admin/default/build/manifest.json](public/themes/admin/default/build/manifest.json)
- [public/themes/shop/default/build/manifest.json](public/themes/shop/default/build/manifest.json)

</details>



## Purpose and Scope

This document provides a high-level technical overview of the customer-facing systems in Bagisto. The customer experience is built on a hybrid architecture combining server-side Blade templates with a robust REST API that powers interactive Vue.js components. This design ensures SEO-friendliness while providing a modern, single-page application (SPA) feel for critical interactions like cart management and product filtering.

This page serves as the parent entry point for the following specialized topics:
- **[Shop API Endpoints](#8.1)**: Details on the REST API routes in `api.php` and the `JsonResource` transformers.
- **[Product Display and Interaction](#8.2)**: Technical details on the product view lifecycle, galleries, and type-specific interactions.
- **[Wishlist and Compare](#8.3)**: Implementation of saved items and comparison logic for both guest and authenticated users.
- **[Customer Account Management](#8.4)**: Deep dive into profile management, order history, and GDPR compliance flows.

## System Architecture

The customer experience system is structured into three primary layers: the Shop API (data provider), Vue.js components (interactivity), and Blade templates (layout and SEO).

**Customer Experience Logic Flow**
```mermaid
graph TD
    subgraph "Presentation_Layer"
        Blade["view.blade.php (Layout/SEO)"]
        VProduct["v-product (Vue Component)"]
        VMiniCart["v-mini-cart (Vue Component)"]
    end

    subgraph "Application_Layer"
        CartController["CartController (API)"]
        ProductController["ProductController (API)"]
        CartFacade["Cart Facade"]
    end

    subgraph "Persistence_Layer"
        CartModel["Cart Model"]
        ProductRepo["ProductRepository"]
        DB[("Database")]
    end

    Blade --> VProduct
    VProduct -->|"axios.post('/api/checkout/cart')"| CartController
    CartController --> CartFacade
    CartFacade --> CartModel
    CartModel --> DB
    VMiniCart -->|"axios.get('/api/checkout/cart')"| CartController
    ProductController --> ProductRepo
```

Sources:
- [packages/Webkul/Shop/src/Resources/views/products/view.blade.php:69-71]()
- [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php:16-44]()
- [packages/Webkul/Shop/src/Routes/api.php:15-122]()

## Core Subsystems

### Shop API Layer
The Shop API provides RESTful endpoints for all customer-facing operations, returning JSON responses via Laravel's `JsonResource` classes like `CartResource` and `ProductResource`. These endpoints handle the heavy lifting for the frontend Vue components. For details, see [Shop API Endpoints](#8.1).

Sources:
- [packages/Webkul/Shop/src/Http/Resources/CartResource.php:16-52]()
- [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php:49-88]()

### Product Display and Interaction
Product pages are rendered using a combination of Blade for SEO meta-tags and Vue for interactive elements like the gallery and review system. The `v-product-gallery` component handles complex media like zoomable images and videos. For details, see [Product Display and Interaction](#8.2).

Sources:
- [packages/Webkul/Shop/src/Resources/views/products/view.blade.php:15-47]()
- [packages/Webkul/Shop/src/Resources/views/products/view/gallery.blade.php:27-143]()
- [packages/Webkul/Shop/src/Resources/views/products/view/reviews.blade.php:13-145]()

### Wishlist and Compare
Bagisto supports product saving and comparison for both guests and logged-in customers. While authenticated users have their data synced to the database via `WishlistRepository`, guests utilize `localStorage` for comparison persistence. For details, see [Wishlist and Compare](#8.3).

Sources:
- [packages/Webkul/Shop/src/Http/Controllers/API/WishlistController.php:28-56]()
- [packages/Webkul/Shop/src/Resources/views/components/products/card.blade.php:87-114]()
- [packages/Webkul/Shop/src/Resources/views/compare/index.blade.php:1-20]()

### Customer Account Management
The account system covers the entire lifecycle of a customer, from registration and login to managing addresses, orders, and downloadable products. It also includes GDPR-compliant data request and deletion workflows. For details, see [Customer Account Management](#8.4).

Sources:
- [packages/Webkul/Shop/src/Resources/views/customers/sign-up.blade.php:56-158]()
- [packages/Webkul/Shop/src/Http/Controllers/API/APIController.php:1-12]()

## Frontend Integration

The shop uses a Vite-powered build system to compile assets. Vue components are often defined as `text/x-template` within Blade files to allow for easy localization using Laravel's `trans()` helper while maintaining Vue's reactive capabilities.

**Component Communication Diagram**
```mermaid
graph LR
    subgraph "Shop_Frontend"
        VCard["v-product-card"]
        VProduct["v-product"]
        VMiniCart["v-mini-cart"]
    end

    subgraph "Global_Event_Bus"
        Emitter["$emitter"]
    end

    VCard -->|"addToCart()"| Emitter
    VProduct -->|"addToCart()"| Emitter
    Emitter -->|"update-mini-cart"| VMiniCart
```

Sources:
- [packages/Webkul/Shop/src/Resources/views/components/products/card.blade.php:121-132]()
- [packages/Webkul/Shop/src/Resources/views/checkout/cart/mini-cart.blade.php:1-8]()
- [public/themes/shop/default/build/manifest.json:110-123]()

## Key Resource Transformers

| Resource | File Path | Role |
|----------|-----------|------|
| `CartResource` | [packages/Webkul/Shop/src/Http/Resources/CartResource.php]() | Aggregates cart items, totals, and tax info for the UI. |
| `ProductResource` | [packages/Webkul/Shop/src/Http/Resources/ProductResource.php]() | Transforms product models into standardized JSON for cards and carousels. |
| `CartItemResource` | [packages/Webkul/Shop/src/Http/Resources/CartItemResource.php]() | Handles individual item pricing, images, and configuration options. |

Sources:
- [packages/Webkul/Shop/src/Http/Resources/CartResource.php:1-52]()
- [packages/Webkul/Shop/src/Http/Resources/ProductResource.php:1-58]()

---

