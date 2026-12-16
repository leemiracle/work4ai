<!-- source: DeepWiki mcp.deepwiki.com · repo bagisto/bagisto · page 6 Cart and Checkout System · fetched 2026-11-17 -->

# Cart and Checkout System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Checkout/src/Cart.php](packages/Webkul/Checkout/src/Cart.php)
- [packages/Webkul/Checkout/src/Database/Factories/CartShippingRateFactory.php](packages/Webkul/Checkout/src/Database/Factories/CartShippingRateFactory.php)
- [packages/Webkul/Checkout/src/Models/CartShippingRate.php](packages/Webkul/Checkout/src/Models/CartShippingRate.php)
- [packages/Webkul/Shop/src/Http/Controllers/CartController.php](packages/Webkul/Shop/src/Http/Controllers/CartController.php)
- [packages/Webkul/Shop/src/Http/Controllers/OnepageController.php](packages/Webkul/Shop/src/Http/Controllers/OnepageController.php)

</details>



The Cart and Checkout System manages the shopping cart lifecycle and the transition from selection to order placement. It handles product preparation, session-to-database persistence, complex tax calculations, shipping/payment method orchestration, and the final order creation through a one-page checkout flow.

For product-specific cart logic, see [Product System](#5). For post-checkout document generation (Invoices, Shipments), see [Sales Management](#7).

## System Overview

The system is centered around the `Cart` facade which acts as a singleton service layer, orchestrating repositories for items, addresses, and payments while interacting with the Tax and Shipping engines.

```mermaid
graph TB
    subgraph "Cart Service Layer"
        CartFacade["Cart Facade<br/>Webkul\Checkout\Cart"]
        CartRepo["CartRepository"]
        ItemRepo["CartItemRepository"]
    end
    
    subgraph "Checkout Orchestration"
        Onepage["OnepageController<br/>Webkul\Shop\Http\Controllers\OnepageController"]
        MagicAI["MagicAI Facade<br/>Checkout Message Generation"]
    end
    
    subgraph "Calculation Engines"
        Tax["Tax Facade<br/>Tax Calculation Logic"]
        Shipping["Shipping Facade<br/>Rate Management"]
    end

    subgraph "Data Persistence"
        CartModel["Cart Model"]
        CartItem["CartItem Model"]
        CartAddress["CartAddress Model"]
        CartShipping["CartShippingRate Model<br/>Webkul\Checkout\Models\CartShippingRate"]
    end

    CartFacade --> CartRepo
    CartFacade --> ItemRepo
    CartFacade --> Tax
    CartFacade --> Shipping
    
    Onepage --> CartFacade
    Onepage --> MagicAI
    
    CartRepo --> CartModel
    ItemRepo --> CartItem
    CartModel --> CartAddress
    CartAddress --> CartShipping
```

**Sources:** [packages/Webkul/Checkout/src/Cart.php:23-62](), [packages/Webkul/Shop/src/Http/Controllers/OnepageController.php:12-15](), [packages/Webkul/Checkout/src/Models/CartShippingRate.php:11-36]()

## Component Deep Dives

The system is divided into four specialized areas, detailed in the following child pages:

### [Cart Implementation](#6.1)
This section covers the core `Cart` service logic. It explains how `initCart()` resolves the active cart from session or database [packages/Webkul/Checkout/src/Cart.php:67-81](), the `mergeCart()` logic used when a guest logs in [packages/Webkul/Checkout/src/Cart.php:208-251](), and the `collectTotals()` pipeline that synchronizes sub-totals, taxes, and discounts [packages/Webkul/Checkout/src/Cart.php:824-918]().

### [Discount System](#6.2)
Bagisto supports both Catalog Rules (applied at the product level) and Cart Rules (applied at checkout). This system manages coupon validation, fixed vs. percentage discounts, and complex "Buy X Get Y" actions. It integrates directly into the `collectTotals()` process via the `CartCoupons` trait.

### [Checkout Process](#6.3)
The `OnepageController` manages the multi-step checkout flow. It includes guards to prevent suspended accounts from checking out [packages/Webkul/Shop/src/Http/Controllers/OnepageController.php:40-44]() and ensures guest checkout permissions are respected [packages/Webkul/Shop/src/Http/Controllers/OnepageController.php:30-35](). It also leverages `MagicAI` to generate personalized post-purchase messages on the success page [packages/Webkul/Shop/src/Http/Controllers/OnepageController.php:83-91]().

### [Tax Calculation](#6.4)
The tax engine supports calculation based on three primary origins: `shipping_origin`, `billing_address`, or `shipping_address` [packages/Webkul/Checkout/src/Cart.php:33-45](). It handles both inclusive and exclusive tax display and calculates rates per-item based on the assigned `TaxCategory` [packages/Webkul/Checkout/src/Cart.php:986-1010]().

## Key Code Entities

| Entity | Role | File Path |
|--------|------|-----------|
| `Cart` Service | Primary API for cart manipulation (add, remove, total) | [packages/Webkul/Checkout/src/Cart.php]() |
| `OnepageController` | Orchestrates the checkout UI and order submission | [packages/Webkul/Shop/src/Http/Controllers/OnepageController.php]() |
| `CartShippingRate` | Stores calculated rates for selected shipping methods | [packages/Webkul/Checkout/src/Models/CartShippingRate.php]() |
| `CartRepository` | Handles database persistence for the `checkout_carts` table | [packages/Webkul/Checkout/src/Repositories/CartRepository.php]() |

## Data Relationships

The `Cart` model acts as the root for all checkout-related data. A single cart can have multiple items, two addresses (billing/shipping), and associated shipping rates.

```mermaid
classDiagram
    class Cart {
        +int id
        +bool is_active
        +string cart_currency_code
        +initCart()
        +collectTotals()
    }
    class CartItem {
        +int cart_id
        +int product_id
        +decimal price
        +int quantity
    }
    class CartAddress {
        +int cart_id
        +string address_type
        +string first_name
    }
    class CartShippingRate {
        +int cart_address_id
        +string carrier
        +decimal price
    }
    
    Cart "1" -- "*" CartItem : contains
    Cart "1" -- "1..2" CartAddress : has
    CartAddress "1" -- "*" CartShippingRate : provides
```

**Sources:** [packages/Webkul/Checkout/src/Cart.php:52-62](), [packages/Webkul/Checkout/src/Models/CartShippingRate.php:41-45](), [packages/Webkul/Checkout/src/Database/Factories/CartShippingRateFactory.php:20-29]()

---

