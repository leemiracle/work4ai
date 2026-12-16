<!-- source: DeepWiki mcp.deepwiki.com · repo bagisto/bagisto · page 4 Frontend Architecture · fetched 2026-11-17 -->

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Resources/assets/css/app.css](packages/Webkul/Admin/src/Resources/assets/css/app.css)
- [packages/Webkul/Admin/src/Resources/assets/fonts/bagisto-admin.woff](packages/Webkul/Admin/src/Resources/assets/fonts/bagisto-admin.woff)
- [packages/Webkul/Admin/src/Resources/assets/js/app.js](packages/Webkul/Admin/src/Resources/assets/js/app.js)
- [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php](packages/Webkul/Shop/src/Http/Controllers/API/CartController.php)
- [packages/Webkul/Shop/src/Http/Controllers/API/CategoryController.php](packages/Webkul/Shop/src/Http/Controllers/API/CategoryController.php)
- [packages/Webkul/Shop/src/Http/Controllers/API/WishlistController.php](packages/Webkul/Shop/src/Http/Controllers/API/WishlistController.php)
- [packages/Webkul/Shop/src/Http/Resources/CartItemResource.php](packages/Webkul/Shop/src/Http/Resources/CartItemResource.php)
- [packages/Webkul/Shop/src/Http/Resources/CartResource.php](packages/Webkul/Shop/src/Http/Resources/CartResource.php)
- [packages/Webkul/Shop/src/Http/Resources/ProductResource.php](packages/Webkul/Shop/src/Http/Resources/ProductResource.php)
- [packages/Webkul/Shop/src/Http/Resources/WishlistResource.php](packages/Webkul/Shop/src/Http/Resources/WishlistResource.php)
- [packages/Webkul/Shop/src/Resources/assets/js/app.js](packages/Webkul/Shop/src/Resources/assets/js/app.js)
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



This document covers the frontend architecture of Bagisto, including the build system, Vue.js applications, component structure, and integration patterns. For information about the Vue.js build configuration and asset compilation, see [Vue.js Build System](#4.1). For details about individual admin and shop components, see [Admin Panel Vue Components](#4.2) and [Shop Frontend Vue Components](#4.3).

## Overview

Bagisto implements a modern hybrid frontend architecture that combines Vue.js single-page application patterns with Laravel Blade server-side rendering. The system provides two distinct frontend applications: an administrative interface and a customer-facing shop, both built using Vue.js components within Blade templates.

### High-Level Frontend Structure

```mermaid
graph TB
    subgraph "Frontend Applications"
        AdminApp["Admin Application<br/>packages/Webkul/Admin"]
        ShopApp["Shop Application<br/>packages/Webkul/Shop"]
    end
    
    subgraph "Build System"
        ViteAdmin["Admin Vite Config<br/>packages/Webkul/Admin/vite.config.js"]
        ViteShop["Shop Vite Config<br/>packages/Webkul/Shop/vite.config.js"]
        AdminBundle["Admin Build<br/>public/themes/admin/default/build/"]
        ShopBundle["Shop Build<br/>public/themes/shop/default/build/"]
    end
    
    subgraph "Runtime Architecture"
        BladeTemplates["Blade Templates<br/>Server-Side Rendering"]
        VueComponents["Vue.js Components<br/>Client-Side Interactivity"]
        APIs["REST APIs<br/>Backend Communication"]
    end
    
    AdminApp --> ViteAdmin
    ShopApp --> ViteShop
    ViteAdmin --> AdminBundle
    ViteShop --> ShopBundle
    
    AdminBundle --> BladeTemplates
    ShopBundle --> BladeTemplates
    BladeTemplates --> VueComponents
    VueComponents --> APIs
```

**Sources**: [packages/Webkul/Admin/src/Resources/assets/js/app.js:1-117](), [packages/Webkul/Shop/src/Resources/assets/js/app.js:1-77](), [public/themes/shop/default/build/manifest.json:110-123]()

## Dual Application Architecture

The frontend consists of two separate Vue.js applications with distinct purposes and user interfaces:

| Application | Path | Purpose | Build Output |
|-------------|------|---------|--------------|
| Admin Panel | `packages/Webkul/Admin` | Administrative interface for store management | `public/themes/admin/default/build/` |
| Shop Frontend | `packages/Webkul/Shop` | Customer-facing e-commerce interface | `public/themes/shop/default/build/` |

### Technology Stack

Both applications share a common technology foundation:

- **Vue 3**: Core reactive framework for component-based UI, typically using the ESM bundler version [packages/Webkul/Admin/src/Resources/assets/js/app.js:9-9]().
- **Vite**: Modern build tool for fast development and optimized production builds.
- **VeeValidate**: Form validation library used for handling complex store and checkout forms.
- **Axios**: HTTP client for API communication.
- **Tailwind CSS**: Utility-first CSS framework for styling.

**Sources**: [packages/Webkul/Admin/src/Resources/assets/js/app.js:122-142](), [public/themes/shop/default/build/manifest.json:2-16]()

## Component Integration Pattern

Bagisto implements a hybrid architecture where Vue.js components are embedded within Laravel Blade templates, providing server-side rendering (SSR) for SEO while maintaining client-side interactivity.

### Component Runtime Flow

```mermaid
graph LR
    subgraph "Server-Side"
        LaravelRoutes["Laravel Routes<br/>web.php"]
        BladeController["Blade Controllers<br/>ProductController::view()"]
        BladeTemplate["Blade Template<br/>products/view.blade.php"]
    end
    
    subgraph "Client-Side (Vue Instance)"
        VueApp["Vue App Instance<br/>window.app"]
        VueComponent["Vue Component<br/>v-product-gallery"]
        ComponentScript["Component Script<br/>app.component()"]
    end
    
    subgraph "API Layer"
        APIRoutes["API Routes<br/>api.php"]
        APIController["API Controller<br/>CartController::store()"]
        JSONResource["JSON Resource<br/>CartResource"]
    end
    
    LaravelRoutes --> BladeController
    BladeController --> BladeTemplate
    BladeTemplate --> ComponentScript
    ComponentScript --> VueApp
    VueApp --> VueComponent
    VueComponent --> APIController
    APIController --> JSONResource
    JSONResource --> VueComponent
```

**Sources**: [packages/Webkul/Shop/src/Resources/views/products/view.blade.php:69-71](), [packages/Webkul/Shop/src/Resources/views/products/view/gallery.blade.php:27-143](), [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php:49-88]()

### Component Registration Pattern

Components are often registered directly in Blade files using `@pushOnce('scripts')` to define the template and logic, which then attaches to the global `window.app` instance.

```javascript
// Global Vue app instance in Admin
window.app = createApp({
    // ... global data and methods
});

// Component registration in a Blade file (example: Gallery)
app.component('v-product-gallery', {
    template: '#v-product-gallery-template',
    data() {
        return { activeIndex: 0, media: { images: [], videos: [] } };
    },
    methods: { change(media, index) { ... } }
});
```

**Sources**: [packages/Webkul/Admin/src/Resources/assets/js/app.js:14-117](), [packages/Webkul/Shop/src/Resources/views/products/view/gallery.blade.php:27-143]()

## Key Frontend Components

### Product and Catalog Components

| Component | Template ID | Purpose | File Location |
|-----------|-------------|---------|---------------|
| `v-product` | N/A (Direct) | Main product view wrapper | [products/view.blade.php:69-71]() |
| `v-product-gallery` | `#v-product-gallery-template` | Handles product images/videos and zooming | [products/view/gallery.blade.php:8-24]() |
| `v-product-card` | `#v-product-card-template` | Reusable product grid/list card | [components/products/card.blade.php:10-132]() |
| `v-product-reviews` | `#v-product-reviews-template` | Customer review submission and display | [products/view/reviews.blade.php:15-141]() |

### Checkout and Cart Components

| Component | Template ID | Purpose | File Location |
|-----------|-------------|---------|---------------|
| `v-cart` | `#v-cart-template` | Main shopping cart management interface | [checkout/cart/index.blade.php:95-165]() |
| `v-mini-cart` | `#v-mini-cart-template` | Header-based cart drawer with quick actions | [checkout/cart/mini-cart.blade.php:13-142]() |

**Sources**: [packages/Webkul/Shop/src/Resources/views/components/products/card.blade.php:1-132](), [packages/Webkul/Shop/src/Resources/views/checkout/cart/mini-cart.blade.php:1-142]()

## API Integration Architecture

Frontend components communicate with the Laravel backend through a standardized REST API layer.

### API Communication Flow

```mermaid
graph TB
    subgraph "Shop API Endpoints"
        CartAPI["Cart API<br/>shop.api.checkout.cart.*"]
        WishlistAPI["Wishlist API<br/>shop.api.customers.account.wishlist.*"]
        CategoryAPI["Category API<br/>shop.api.categories.*"]
    end
    
    subgraph "API Controllers"
        CartController["CartController<br/>index(), store(), update()"]
        WishlistController["WishlistController<br/>index(), store()"]
        CategoryController["CategoryController<br/>index()"]
    end
    
    subgraph "Data Transformers"
        CartResource["CartResource<br/>Formats Cart & Items"]
        ProductResource["ProductResource<br/>Formats Product Data"]
    end
    
    CartAPI --> CartController
    WishlistAPI --> WishlistController
    CategoryAPI --> CategoryController
    
    CartController --> CartResource
    WishlistController --> ProductResource
    CategoryController --> ProductResource
```

**Sources**: [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php:31-44](), [packages/Webkul/Shop/src/Http/Resources/CartResource.php:1-14](), [packages/Webkul/Shop/src/Routes/api.php:15-122]()

### API Integration Pattern
Components use `this.$axios` (provided by a Vue plugin) to interact with controllers. Controllers return `JsonResource` objects which format the Eloquent models into a structured JSON response consumed by the Vue frontend.

**Sources**: [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php:74-77](), [packages/Webkul/Admin/src/Resources/assets/js/app.js:123-123]()

## Build System and Asset Pipeline

Bagisto uses Vite for asset compilation, generating a manifest that Laravel uses to resolve versioned file paths.

### Build Artifacts

| Application | Entry Points | Manifest File |
|-------------|--------------|---------------|
| Admin | `app.js`, `app.css` | [public/themes/admin/default/build/manifest.json:1-213]() |
| Shop | `app.js`, `app.css` | [public/themes/shop/default/build/manifest.json:1-124]() |

The manifest maps source files to their compiled, hashed counterparts (e.g., `src/Resources/assets/js/app.js` to `assets/app-DqehSggR.js`) [public/themes/shop/default/build/manifest.json:110-123]().

## Plugin and Event Architecture

Both Admin and Shop applications utilize a central event bus (`$emitter`) and global plugins to manage cross-component communication and shared functionality.

- **Event Bus**: Used for flash notifications and updating the mini-cart after actions like "Add to Cart" [packages/Webkul/Admin/src/Resources/assets/js/app.js:108-111]().
- **Global Plugins**: Includes `Axios` for networking, `VeeValidate` for forms, and UI components like `Draggable` or `VueCal` [packages/Webkul/Admin/src/Resources/assets/js/app.js:122-132]().
- **Form Handling**: The Admin application includes a global `onInvalidSubmit` handler that automatically scrolls to the first validation error, including support for TinyMCE editors [packages/Webkul/Admin/src/Resources/assets/js/app.js:22-115]().

**Sources**: [packages/Webkul/Admin/src/Resources/assets/js/app.js:122-142](), [packages/Webkul/Admin/src/Resources/assets/js/app.js:22-115]()

---

