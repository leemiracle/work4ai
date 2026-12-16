<!-- source: DeepWiki mcp.deepwiki.com · repo aimeos/aimeos-laravel · page 4 Frontend Shop · fetched 2026-11-17 -->

# Frontend Shop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/Controller/AccountControllerTest.php](tests/Controller/AccountControllerTest.php)
- [tests/Controller/AdminControllerTest.php](tests/Controller/AdminControllerTest.php)
- [tests/Controller/BasketControllerTest.php](tests/Controller/BasketControllerTest.php)
- [tests/Controller/CatalogControllerTest.php](tests/Controller/CatalogControllerTest.php)
- [tests/Controller/CheckoutControllerTest.php](tests/Controller/CheckoutControllerTest.php)
- [tests/Controller/PageControllerTest.php](tests/Controller/PageControllerTest.php)
- [views/account/index.blade.php](views/account/index.blade.php)
- [views/base.blade.php](views/base.blade.php)
- [views/basket/index.blade.php](views/basket/index.blade.php)
- [views/catalog/detail.blade.php](views/catalog/detail.blade.php)
- [views/catalog/home.blade.php](views/catalog/home.blade.php)
- [views/catalog/list.blade.php](views/catalog/list.blade.php)
- [views/catalog/session.blade.php](views/catalog/session.blade.php)
- [views/catalog/tree.blade.php](views/catalog/tree.blade.php)
- [views/checkout/confirm.blade.php](views/checkout/confirm.blade.php)
- [views/checkout/index.blade.php](views/checkout/index.blade.php)
- [views/page/index.blade.php](views/page/index.blade.php)

</details>



The Frontend Shop is the customer-facing portion of the Aimeos Laravel e-commerce framework that manages all shopper interactions with the store. This system provides the essential functionality for browsing products, searching, managing shopping carts, checking out, and handling user accounts.

For information about the administrative backend interface, see [Admin Interface](#5).

## Overview

The Frontend Shop consists of five main controllers that handle different aspects of the shopping experience, each with associated views and components:

1. **Catalog Controller** - Product browsing, searching, and display
2. **Basket Controller** - Shopping cart management
3. **Checkout Controller** - Order processing
4. **Account Controller** - User profile and order history
5. **Page Controller** - CMS content pages

These controllers work with Blade templates and specialized Aimeos components to create a complete shopping experience.

Sources: [tests/Controller/CatalogControllerTest.php:1-87](), [tests/Controller/BasketControllerTest.php:1-15](), [tests/Controller/CheckoutControllerTest.php:1-35](), [tests/Controller/AccountControllerTest.php:1-24](), [tests/Controller/PageControllerTest.php:1-13]()

## Frontend Shop Architecture

### Controller-View Structure

The Frontend Shop follows a consistent structure where controllers provide actions that render specific views, which in turn include various components.

```mermaid
graph TD
    subgraph "Frontend Shop"
        subgraph "Controllers"
            CatalogCtrl["CatalogController"]
            BasketCtrl["BasketController"]
            CheckoutCtrl["CheckoutController"]
            AccountCtrl["AccountController"]
            PageCtrl["PageController"]
        end

        subgraph "Blade Views"
            CatalogDetail["catalog/detail.blade.php"]
            CatalogList["catalog/list.blade.php"]
            CatalogTree["catalog/tree.blade.php"]
            CatalogHome["catalog/home.blade.php"]
            CatalogSession["catalog/session.blade.php"]
            BasketView["basket/index.blade.php"]
            CheckoutView["checkout/index.blade.php"]
            ConfirmView["checkout/confirm.blade.php"]
            AccountView["account/index.blade.php"]
            PageView["page/index.blade.php"]
        end

        subgraph "Aimeos Components"
            CatalogSearch["catalog/search"]
            CatalogFilter["catalog/filter"]
            CatalogStage["catalog/stage"]
            CatalogLists["catalog/lists"]
            CatalogDetailComp["catalog/detail"]
            BasketMini["basket/mini"]
            BasketStandard["basket/standard"]
            CheckoutStandard["checkout/standard"]
            AccountProfile["account/profile"]
            AccountHistory["account/history"]
        end

        CatalogCtrl --> CatalogDetail
        CatalogCtrl --> CatalogList
        CatalogCtrl --> CatalogTree
        CatalogCtrl --> CatalogHome
        CatalogCtrl --> CatalogSession
        BasketCtrl --> BasketView
        CheckoutCtrl --> CheckoutView
        CheckoutCtrl --> ConfirmView
        AccountCtrl --> AccountView
        PageCtrl --> PageView

        BasketView --> BasketStandard
        BasketView --> BasketMini
        CheckoutView --> CheckoutStandard
        AccountView --> AccountProfile
        AccountView --> AccountHistory
    end
```

Sources: [views/catalog/detail.blade.php:1-41](), [views/catalog/list.blade.php:1-44](), [views/catalog/tree.blade.php:1-48](), [views/catalog/home.blade.php:1-32](), [views/basket/index.blade.php:1-34](), [views/checkout/index.blade.php:1-22](), [views/checkout/confirm.blade.php:1-23](), [views/account/index.blade.php:1-50](), [views/page/index.blade.php:1-22]()

### Typical User Shopping Flow

The following sequence diagram illustrates the typical user journey through the Frontend Shop system:

```mermaid
sequenceDiagram
    participant User
    participant CatalogController as "CatalogController"
    participant BasketController as "BasketController"
    participant CheckoutController as "CheckoutController"
    participant AccountController as "AccountController"
    
    User->>CatalogController: Browse products<br/>(listAction/treeAction)
    CatalogController-->>User: Product listings
    
    User->>CatalogController: View product details<br/>(detailAction)
    CatalogController-->>User: Product detail page
    
    User->>BasketController: Add to cart
    BasketController-->>User: Updated mini basket
    
    User->>BasketController: View cart<br/>(indexAction)
    BasketController-->>User: Cart contents & related items
    
    User->>CheckoutController: Begin checkout<br/>(indexAction)
    CheckoutController-->>User: Checkout form<br/>(address, payment, etc.)
    
    User->>CheckoutController: Submit order
    CheckoutController-->>User: Order confirmation<br/>(confirmAction)
    
    User->>AccountController: View account<br/>(indexAction)
    AccountController-->>User: Account information<br/>and order history
```

Sources: [tests/Controller/CatalogControllerTest.php:16-26](), [tests/Controller/CatalogControllerTest.php:28-37](), [tests/Controller/BasketControllerTest.php:5-14](), [tests/Controller/CheckoutControllerTest.php:15-23](), [tests/Controller/CheckoutControllerTest.php:5-12](), [tests/Controller/AccountControllerTest.php:5-13]()

## Controllers in Detail

### Catalog Controller

The Catalog Controller is the central entry point for product browsing and searching. It manages product views, category navigation, and search functionality.

Key actions:

| Action | Purpose | Route Parameter(s) |
|--------|---------|-------------------|
| `detailAction` | Displays detailed product information | `d_name` (product URL name) |
| `listAction` | Shows product lists based on search or filters | - |
| `countAction` | Returns counts for product lists as JSON | - |
| `stockAction` | Provides product stock information | - |
| `suggestAction` | Returns search suggestions as JSON | `f_search` (search term) |
| `treeAction` | Shows products in a specific category | `f_catid` (category ID) |
| `sessionAction` | Displays recently viewed and saved products | - |

Sources: [tests/Controller/CatalogControllerTest.php:5-72]()

### Basket Controller

The Basket Controller manages the shopping cart, allowing users to view and modify the products they intend to purchase.

Key actions:

| Action | Purpose |
|--------|---------|
| `indexAction` | Displays the cart contents and related products |

Sources: [tests/Controller/BasketControllerTest.php:5-14](), [views/basket/index.blade.php:1-34]()

### Checkout Controller

The Checkout Controller processes orders, handling the steps necessary to complete a purchase.

Key actions:

| Action | Purpose |
|--------|---------|
| `indexAction` | Displays the checkout process (address, delivery, payment) |
| `confirmAction` | Shows order confirmation after successful checkout |
| `updateAction` | Processes payment provider updates |

Sources: [tests/Controller/CheckoutControllerTest.php:5-34](), [views/checkout/index.blade.php:1-22](), [views/checkout/confirm.blade.php:1-23]()

### Account Controller

The Account Controller manages user profile information, order history, and other account-related functions.

Key actions:

| Action | Purpose | Parameters |
|--------|---------|------------|
| `indexAction` | Displays account dashboard including profile and orders | - |
| `downloadAction` | Handles secure file downloads (requires authentication) | `dl_id` (download ID) |

Sources: [tests/Controller/AccountControllerTest.php:5-23](), [views/account/index.blade.php:1-50]()

### Page Controller

The Page Controller handles CMS content pages for static information like "About Us", "Terms & Conditions", etc.

Key actions:

| Action | Purpose | Parameters |
|--------|---------|------------|
| `indexAction` | Displays CMS pages | `path` (page identifier) |

Sources: [tests/Controller/PageControllerTest.php:5-12](), [views/page/index.blade.php:1-22]()

## View Templates and Components

The Frontend Shop uses Laravel Blade templates that integrate with Aimeos components through a structured system of sections and component inclusion.

### Template Structure

All frontend templates extend the base template (`views/base.blade.php`), which defines the page structure and common sections. Each specific view then populates these sections with relevant content.

```mermaid
graph TD
    subgraph "Template Inheritance"
        BaseTemplate["base.blade.php"]
        
        CatalogDetailTemplate["catalog/detail.blade.php"]
        CatalogListTemplate["catalog/list.blade.php"]
        CatalogTreeTemplate["catalog/tree.blade.php"]
        BasketTemplate["basket/index.blade.php"]
        CheckoutTemplate["checkout/index.blade.php"]
        AccountTemplate["account/index.blade.php"]
        
        BaseTemplate --> CatalogDetailTemplate
        BaseTemplate --> CatalogListTemplate
        BaseTemplate --> CatalogTreeTemplate
        BaseTemplate --> BasketTemplate
        BaseTemplate --> CheckoutTemplate
        BaseTemplate --> AccountTemplate
    end
    
    subgraph "Template Sections"
        HS1["aimeos_header"]
        HS2["aimeos_head_nav"]
        HS3["aimeos_head_locale"]
        HS4["aimeos_head_search"]
        HS5["aimeos_head_basket"]
        HS6["aimeos_stage"]
        HS7["aimeos_body"]
        HS8["aimeos_aside"]
    end
```

Sources: [views/base.blade.php:1-131](), [views/catalog/detail.blade.php:1-41](), [views/catalog/list.blade.php:1-44](), [views/catalog/tree.blade.php:1-48](), [views/basket/index.blade.php:1-34](), [views/checkout/index.blade.php:1-22](), [views/account/index.blade.php:1-50]()

### Component Integration

Templates include Aimeos components using two variables:
- `$aiheader` - Contains component headers (CSS, JS)
- `$aibody` - Contains the component's rendered HTML

Example from the detail template:

```php
@section('aimeos_header')
    <?= $aiheader['locale/select'] ?? '' ?>
    <?= $aiheader['basket/mini'] ?? '' ?>
    <?= $aiheader['catalog/tree'] ?? '' ?>
    <?= $aiheader['catalog/search'] ?? '' ?>
    <?= $aiheader['catalog/stage'] ?? '' ?>
    <?= $aiheader['catalog/detail'] ?? '' ?>
    <?= $aiheader['catalog/session'] ?? '' ?>
@stop

@section('aimeos_body')
    <?= $aibody['catalog/detail'] ?? '' ?>
    <?= $aibody['cms/page'] ?? '' ?>
@stop
```

Sources: [views/catalog/detail.blade.php:3-11](), [views/catalog/detail.blade.php:33-36]()

## Key Components and Their Functions

The Frontend Shop integrates various specialized components that handle specific aspects of the shopping experience:

| Component | Purpose | Used In |
|-----------|---------|---------|
| `catalog/search` | Product search form | Header section |
| `catalog/filter` | Filter options for product lists | Catalog list/tree views |
| `catalog/lists` | Product listings | Catalog list/tree views |
| `catalog/detail` | Product detail information | Catalog detail view |
| `catalog/stage` | Category header/banner | Catalog list/detail views |
| `catalog/session` | Recently viewed products | Various views |
| `catalog/tree` | Category navigation | Header section |
| `basket/mini` | Mini basket in header | Header section |
| `basket/standard` | Main basket contents | Basket view |
| `basket/related` | Related products in basket | Basket view |
| `checkout/standard` | Checkout process | Checkout view |
| `checkout/confirm` | Order confirmation | Confirmation view |
| `account/profile` | User profile management | Account view |
| `account/history` | Order history | Account view |
| `account/subscription` | Subscription management | Account view |
| `account/favorite` | Favorite products | Account view |
| `account/watch` | Watched products | Account view |

Sources: [views/catalog/detail.blade.php:1-41](), [views/catalog/list.blade.php:1-44](), [views/catalog/tree.blade.php:1-48](), [views/basket/index.blade.php:1-34](), [views/checkout/index.blade.php:1-22](), [views/account/index.blade.php:1-50]()

## Integration with Base Layout

The Frontend Shop components are integrated into the base layout template through specific sections:

```mermaid
graph TD
    subgraph "Base Layout"
        Header["Page Header"]
        NavBar["Navigation Bar"]
        Content["Main Content Area"]
        Footer["Page Footer"]
    end
    
    subgraph "Template Sections"
        HeadNav["aimeos_head_nav"]
        HeadSearch["aimeos_head_search"]
        HeadLocale["aimeos_head_locale"]
        HeadBasket["aimeos_head_basket"]
        Stage["aimeos_stage"]
        Body["aimeos_body"]
        Aside["aimeos_aside"]
    end
    
    subgraph "Components"
        Tree["catalog/tree"]
        Search["catalog/search"]
        LocaleSelect["locale/select"]
        BasketMini["basket/mini"]
        StageComp["catalog/stage"]
        MainContent["Main content component"]
        SidebarContent["Sidebar component"]
    end
    
    Header --> NavBar
    NavBar --> HeadNav
    NavBar --> HeadSearch
    NavBar --> HeadLocale
    NavBar --> HeadBasket
    
    HeadNav --> Tree
    HeadSearch --> Search
    HeadLocale --> LocaleSelect
    HeadBasket --> BasketMini
    
    Content --> Stage
    Content --> Body
    Content --> Aside
    
    Stage --> StageComp
    Body --> MainContent
    Aside --> SidebarContent
```

Sources: [views/base.blade.php:36-77]()

## Common Frontend Shop Flows

### Product Browsing Flow

1. User enters the shop through the home page or category page
2. The `CatalogController` renders the appropriate view (home, list, or tree)
3. User can navigate through categories via the `catalog/tree` component
4. User can use the `catalog/filter` component to filter products
5. Product listings are displayed via the `catalog/lists` component
6. User can click on a product to view details via the `detailAction`

Sources: [tests/Controller/CatalogControllerTest.php:16-37]()

### Shopping Cart Flow

1. User adds products to cart from detail or list views
2. The mini basket (`basket/mini`) updates to show the current cart status
3. User can view the full cart via the `BasketController::indexAction`
4. The `basket/standard` component displays the full cart contents
5. The `basket/related` component shows related products

Sources: [tests/Controller/BasketControllerTest.php:5-14](), [views/basket/index.blade.php:1-34]()

### Checkout Flow

1. User proceeds to checkout from the basket view
2. The `CheckoutController::indexAction` renders the checkout process
3. The `checkout/standard` component handles:
   - Address collection
   - Delivery method selection
   - Payment method selection
   - Order review
4. After successful order placement, the `confirmAction` shows the confirmation

Sources: [tests/Controller/CheckoutControllerTest.php:5-34](), [views/checkout/index.blade.php:1-22](), [views/checkout/confirm.blade.php:1-23]()

## Security Considerations

The Frontend Shop implements several security measures:

1. **CSRF Protection**: All forms use Laravel's CSRF token protection
2. **Content Security Policy**: Restricts resource loading to prevent XSS attacks
3. **Authentication**: Protected routes (like account pages) require user authentication
4. **Download Protection**: Sensitive downloads are authenticated and authorized

Sources: [views/base.blade.php:7-11](), [tests/Controller/AccountControllerTest.php:16-23]()

## Integration with Other Systems

The Frontend Shop integrates with other Aimeos systems:

1. **Context System** ([Context System](#3.1)): Provides access to configuration, locale, and resources
2. **View System** ([View System](#3.2)): Renders templates and components
3. **Configuration System** ([Configuration System](#3.3)): Manages shop settings
4. **Internationalization** ([Internationalization](#3.4)): Handles translations

## Summary

The Frontend Shop provides all the customer-facing functionality of the Aimeos Laravel e-commerce framework through a structured system of controllers, templates, and components. It follows a consistent pattern where controllers handle specific shopping functions, templates integrate components, and components render the actual user interface elements. This modular design allows for easy customization and extension while maintaining a consistent user experience.

---

