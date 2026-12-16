<!-- source: DeepWiki mcp.deepwiki.com · repo Sylius/Sylius · page 4 E-commerce Features · fetched 2026-11-17 -->

# E-commerce Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONFLICTS.md](CONFLICTS.md)
- [composer.json](composer.json)
- [src/Sylius/Bundle/AddressingBundle/composer.json](src/Sylius/Bundle/AddressingBundle/composer.json)
- [src/Sylius/Bundle/AdminBundle/composer.json](src/Sylius/Bundle/AdminBundle/composer.json)
- [src/Sylius/Bundle/ApiBundle/composer.json](src/Sylius/Bundle/ApiBundle/composer.json)
- [src/Sylius/Bundle/AttributeBundle/composer.json](src/Sylius/Bundle/AttributeBundle/composer.json)
- [src/Sylius/Bundle/ChannelBundle/composer.json](src/Sylius/Bundle/ChannelBundle/composer.json)
- [src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/Order.orm.xml](src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/Order.orm.xml)
- [src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/OrderItem.orm.xml](src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/OrderItem.orm.xml)
- [src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php](src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php)
- [src/Sylius/Bundle/CoreBundle/composer.json](src/Sylius/Bundle/CoreBundle/composer.json)
- [src/Sylius/Bundle/CurrencyBundle/composer.json](src/Sylius/Bundle/CurrencyBundle/composer.json)
- [src/Sylius/Bundle/InventoryBundle/composer.json](src/Sylius/Bundle/InventoryBundle/composer.json)
- [src/Sylius/Bundle/LocaleBundle/composer.json](src/Sylius/Bundle/LocaleBundle/composer.json)
- [src/Sylius/Bundle/MoneyBundle/composer.json](src/Sylius/Bundle/MoneyBundle/composer.json)
- [src/Sylius/Bundle/OrderBundle/Resources/config/doctrine/model/Adjustment.orm.xml](src/Sylius/Bundle/OrderBundle/Resources/config/doctrine/model/Adjustment.orm.xml)
- [src/Sylius/Bundle/OrderBundle/Resources/config/doctrine/model/Order.orm.xml](src/Sylius/Bundle/OrderBundle/Resources/config/doctrine/model/Order.orm.xml)
- [src/Sylius/Bundle/OrderBundle/Resources/config/doctrine/model/OrderItem.orm.xml](src/Sylius/Bundle/OrderBundle/Resources/config/doctrine/model/OrderItem.orm.xml)
- [src/Sylius/Bundle/OrderBundle/Resources/config/doctrine/model/OrderItemUnit.orm.xml](src/Sylius/Bundle/OrderBundle/Resources/config/doctrine/model/OrderItemUnit.orm.xml)
- [src/Sylius/Bundle/OrderBundle/composer.json](src/Sylius/Bundle/OrderBundle/composer.json)
- [src/Sylius/Bundle/PaymentBundle/composer.json](src/Sylius/Bundle/PaymentBundle/composer.json)
- [src/Sylius/Bundle/PayumBundle/composer.json](src/Sylius/Bundle/PayumBundle/composer.json)
- [src/Sylius/Bundle/ProductBundle/composer.json](src/Sylius/Bundle/ProductBundle/composer.json)
- [src/Sylius/Bundle/PromotionBundle/composer.json](src/Sylius/Bundle/PromotionBundle/composer.json)
- [src/Sylius/Bundle/ReviewBundle/composer.json](src/Sylius/Bundle/ReviewBundle/composer.json)
- [src/Sylius/Bundle/ShippingBundle/composer.json](src/Sylius/Bundle/ShippingBundle/composer.json)
- [src/Sylius/Bundle/ShopBundle/composer.json](src/Sylius/Bundle/ShopBundle/composer.json)
- [src/Sylius/Bundle/TaxationBundle/composer.json](src/Sylius/Bundle/TaxationBundle/composer.json)
- [src/Sylius/Bundle/TaxonomyBundle/composer.json](src/Sylius/Bundle/TaxonomyBundle/composer.json)
- [src/Sylius/Bundle/UiBundle/composer.json](src/Sylius/Bundle/UiBundle/composer.json)
- [src/Sylius/Bundle/UserBundle/composer.json](src/Sylius/Bundle/UserBundle/composer.json)
- [src/Sylius/Component/Addressing/composer.json](src/Sylius/Component/Addressing/composer.json)
- [src/Sylius/Component/Attribute/composer.json](src/Sylius/Component/Attribute/composer.json)
- [src/Sylius/Component/Channel/composer.json](src/Sylius/Component/Channel/composer.json)
- [src/Sylius/Component/Core/Cart/Context/ShopBasedCartContext.php](src/Sylius/Component/Core/Cart/Context/ShopBasedCartContext.php)
- [src/Sylius/Component/Core/Model/Order.php](src/Sylius/Component/Core/Model/Order.php)
- [src/Sylius/Component/Core/Model/OrderInterface.php](src/Sylius/Component/Core/Model/OrderInterface.php)
- [src/Sylius/Component/Core/Model/OrderItem.php](src/Sylius/Component/Core/Model/OrderItem.php)
- [src/Sylius/Component/Core/Model/OrderItemInterface.php](src/Sylius/Component/Core/Model/OrderItemInterface.php)
- [src/Sylius/Component/Core/composer.json](src/Sylius/Component/Core/composer.json)
- [src/Sylius/Component/Currency/composer.json](src/Sylius/Component/Currency/composer.json)
- [src/Sylius/Component/Inventory/composer.json](src/Sylius/Component/Inventory/composer.json)
- [src/Sylius/Component/Locale/composer.json](src/Sylius/Component/Locale/composer.json)
- [src/Sylius/Component/Order/Model/AdjustableInterface.php](src/Sylius/Component/Order/Model/AdjustableInterface.php)
- [src/Sylius/Component/Order/Model/Adjustment.php](src/Sylius/Component/Order/Model/Adjustment.php)
- [src/Sylius/Component/Order/Model/AdjustmentInterface.php](src/Sylius/Component/Order/Model/AdjustmentInterface.php)
- [src/Sylius/Component/Order/Model/Order.php](src/Sylius/Component/Order/Model/Order.php)
- [src/Sylius/Component/Order/Model/OrderInterface.php](src/Sylius/Component/Order/Model/OrderInterface.php)
- [src/Sylius/Component/Order/Model/OrderItem.php](src/Sylius/Component/Order/Model/OrderItem.php)
- [src/Sylius/Component/Order/Model/OrderItemInterface.php](src/Sylius/Component/Order/Model/OrderItemInterface.php)
- [src/Sylius/Component/Order/Model/OrderItemUnit.php](src/Sylius/Component/Order/Model/OrderItemUnit.php)
- [src/Sylius/Component/Order/Model/OrderItemUnitInterface.php](src/Sylius/Component/Order/Model/OrderItemUnitInterface.php)
- [src/Sylius/Component/Order/composer.json](src/Sylius/Component/Order/composer.json)
- [src/Sylius/Component/Payment/composer.json](src/Sylius/Component/Payment/composer.json)
- [src/Sylius/Component/Product/composer.json](src/Sylius/Component/Product/composer.json)
- [src/Sylius/Component/Promotion/composer.json](src/Sylius/Component/Promotion/composer.json)
- [src/Sylius/Component/Shipping/composer.json](src/Sylius/Component/Shipping/composer.json)
- [src/Sylius/Component/Taxation/composer.json](src/Sylius/Component/Taxation/composer.json)
- [src/Sylius/Component/Taxonomy/composer.json](src/Sylius/Component/Taxonomy/composer.json)
- [src/Sylius/Component/User/composer.json](src/Sylius/Component/User/composer.json)

</details>



This document provides an overview of the domain-specific e-commerce functionalities that Sylius provides. It covers the major business capabilities organized by domain area, including product management, order processing, payments, promotions, shipping, and taxonomy. Each capability is implemented through a dedicated Bundle (Symfony integration) and Component (business logic) pair.

For API-specific implementations of these features, see [API System](#3). For UI-specific implementations, see [User Interfaces](#5). For the integration layer that orchestrates these features, see [Core System](#2).

## E-commerce Domain Architecture

Sylius organizes e-commerce functionality into distinct domain areas, each encapsulated in its own Bundle and Component. The CoreBundle and Core component integrate these domains into a cohesive e-commerce platform.

### Domain Bundle Organization

```mermaid
graph TB
    subgraph "Core Integration"
        CoreBundle["CoreBundle<br/>sylius/core-bundle"]
        CoreComponent["Core Component<br/>sylius/core"]
    end
    
    subgraph "Catalog & Inventory"
        ProductBundle["ProductBundle<br/>sylius/product-bundle"]
        ProductComponent["Product Component<br/>sylius/product"]
        
        AttributeBundle["AttributeBundle<br/>sylius/attribute-bundle"]
        AttributeComponent["Attribute Component<br/>sylius/attribute"]
        
        TaxonomyBundle["TaxonomyBundle<br/>sylius/taxonomy-bundle"]
        TaxonomyComponent["Taxonomy Component<br/>sylius/taxonomy"]
        
        InventoryBundle["InventoryBundle<br/>sylius/inventory-bundle"]
        InventoryComponent["Inventory Component<br/>sylius/inventory"]
        
        ReviewBundle["ReviewBundle<br/>sylius/review-bundle"]
        ReviewComponent["Review Component<br/>sylius/review"]
    end
    
    subgraph "Sales & Orders"
        OrderBundle["OrderBundle<br/>sylius/order-bundle"]
        OrderComponent["Order Component<br/>sylius/order"]
        
        PromotionBundle["PromotionBundle<br/>sylius/promotion-bundle"]
        PromotionComponent["Promotion Component<br/>sylius/promotion"]
        
        PaymentBundle["PaymentBundle<br/>sylius/payment-bundle"]
        PaymentComponent["Payment Component<br/>sylius/payment"]
        
        ShippingBundle["ShippingBundle<br/>sylius/shipping-bundle"]
        ShippingComponent["Shipping Component<br/>sylius/shipping"]
        
        TaxationBundle["TaxationBundle<br/>sylius/taxation-bundle"]
        TaxationComponent["Taxation Component<br/>sylius/taxation"]
    end
    
    subgraph "Infrastructure"
        ChannelBundle["ChannelBundle<br/>sylius/channel-bundle"]
        ChannelComponent["Channel Component<br/>sylius/channel"]
        
        CurrencyBundle["CurrencyBundle<br/>sylius/currency-bundle"]
        CurrencyComponent["Currency Component<br/>sylius/currency"]
        
        LocaleBundle["LocaleBundle<br/>sylius/locale-bundle"]
        LocaleComponent["Locale Component<br/>sylius/locale"]
        
        AddressingBundle["AddressingBundle<br/>sylius/addressing-bundle"]
        AddressingComponent["Addressing Component<br/>sylius/addressing"]
        
        CustomerBundle["CustomerBundle<br/>sylius/customer-bundle"]
        CustomerComponent["Customer Component<br/>sylius/customer"]
        
        UserBundle["UserBundle<br/>sylius/user-bundle"]
        UserComponent["User Component<br/>sylius/user"]
    end
    
    CoreBundle --> ProductBundle
    CoreBundle --> OrderBundle
    CoreBundle --> PaymentBundle
    CoreBundle --> PromotionBundle
    CoreBundle --> ShippingBundle
    CoreBundle --> TaxationBundle
    CoreBundle --> AttributeBundle
    CoreBundle --> TaxonomyBundle
    CoreBundle --> InventoryBundle
    CoreBundle --> ReviewBundle
    CoreBundle --> ChannelBundle
    CoreBundle --> CurrencyBundle
    CoreBundle --> LocaleBundle
    CoreBundle --> AddressingBundle
    CoreBundle --> CustomerBundle
    CoreBundle --> UserBundle
    
    ProductBundle --> ProductComponent
    OrderBundle --> OrderComponent
    PaymentBundle --> PaymentComponent
    PromotionBundle --> PromotionComponent
    ShippingBundle --> ShippingComponent
    TaxationBundle --> TaxationComponent
    AttributeBundle --> AttributeComponent
    TaxonomyBundle --> TaxonomyComponent
    InventoryBundle --> InventoryComponent
    ReviewBundle --> ReviewComponent
    ChannelBundle --> ChannelComponent
    CurrencyBundle --> CurrencyComponent
    LocaleBundle --> LocaleComponent
    AddressingBundle --> AddressingComponent
    CustomerBundle --> CustomerComponent
    UserBundle --> UserComponent
    
    CoreComponent --> ProductComponent
    CoreComponent --> OrderComponent
    CoreComponent --> PaymentComponent
    CoreComponent --> PromotionComponent
    CoreComponent --> ShippingComponent
    CoreComponent --> TaxationComponent
```

**Sources:**
- [src/Sylius/Bundle/CoreBundle/composer.json:1-119]()
- [src/Sylius/Component/Core/composer.json:1-99]()
- [src/Sylius/Bundle/ProductBundle/composer.json:1-82]()
- [src/Sylius/Bundle/OrderBundle/composer.json:1-81]()
- [src/Sylius/Bundle/PaymentBundle/composer.json:1-80]()
- [src/Sylius/Bundle/PromotionBundle/composer.json:1-87]()
- [src/Sylius/Bundle/ShippingBundle/composer.json:1-83]()
- [src/Sylius/Bundle/TaxationBundle/composer.json:1-81]()

## E-commerce Domain Capabilities

Sylius provides comprehensive e-commerce functionality organized into three primary categories: Catalog & Inventory, Sales & Orders, and Infrastructure.

### Catalog & Inventory Domain

This domain manages the product catalog, including products, variants, options, attributes, categories, and stock levels.

| Bundle | Component | Description |
|--------|-----------|-------------|
| `sylius/product-bundle` | `sylius/product` | Product catalog with support for variants, options, and associations |
| `sylius/attribute-bundle` | `sylius/attribute` | Flexible attribute system for product specifications |
| `sylius/taxonomy-bundle` | `sylius/taxonomy` | Hierarchical categorization system (taxons) |
| `sylius/inventory-bundle` | `sylius/inventory` | Stock management and inventory tracking |
| `sylius/review-bundle` | `sylius/review` | Product review and rating system |

**Key Entities:**
- `Sylius\Component\Product\Model\ProductInterface` - Main product entity
- `Sylius\Component\Product\Model\ProductVariantInterface` - Product variant with SKU and pricing
- `Sylius\Component\Product\Model\ProductOptionInterface` - Product options (e.g., size, color)
- `Sylius\Component\Attribute\Model\AttributeInterface` - Product attributes (e.g., weight, material)
- `Sylius\Component\Taxonomy\Model\TaxonInterface` - Category/taxonomy nodes
- `Sylius\Component\Inventory\Model\StockableInterface` - Inventory-tracked items

**Sources:**
- [src/Sylius/Bundle/ProductBundle/composer.json:1-82]()
- [src/Sylius/Component/Product/composer.json:1-75]()
- [src/Sylius/Bundle/AttributeBundle/composer.json:1-83]()
- [src/Sylius/Component/Attribute/composer.json:1-68]()
- [src/Sylius/Bundle/TaxonomyBundle/composer.json:1-80]()
- [src/Sylius/Component/Taxonomy/composer.json:1-68]()
- [src/Sylius/Bundle/InventoryBundle/composer.json:1-80]()
- [src/Sylius/Component/Inventory/composer.json:1-67]()
- [src/Sylius/Bundle/ReviewBundle/composer.json:1-93]()

### Sales & Orders Domain

This domain handles the complete order lifecycle, from cart creation through payment and fulfillment, including promotions and taxation.

| Bundle | Component | Description |
|--------|-----------|-------------|
| `sylius/order-bundle` | `sylius/order` | Order management and shopping cart |
| `sylius/promotion-bundle` | `sylius/promotion` | Order and catalog promotions with rules and actions |
| `sylius/payment-bundle` | `sylius/payment` | Payment processing with state machine workflow |
| `sylius/shipping-bundle` | `sylius/shipping` | Shipping method management and calculation |
| `sylius/taxation-bundle` | `sylius/taxation` | Tax calculation and management |

**Key Entities:**
- `Sylius\Component\Order\Model\OrderInterface` - Order/cart entity
- `Sylius\Component\Order\Model\OrderItemInterface` - Line items in order
- `Sylius\Component\Promotion\Model\PromotionInterface` - Promotion entity
- `Sylius\Component\Promotion\Model\CatalogPromotionInterface` - Catalog-level promotions
- `Sylius\Component\Payment\Model\PaymentInterface` - Payment entity with state machine
- `Sylius\Component\Shipping\Model\ShipmentInterface` - Shipment entity
- `Sylius\Component\Taxation\Model\TaxRateInterface` - Tax rate definition

**Sources:**
- [src/Sylius/Bundle/OrderBundle/composer.json:1-81]()
- [src/Sylius/Component/Order/composer.json:1-68]()
- [src/Sylius/Bundle/PromotionBundle/composer.json:1-87]()
- [src/Sylius/Component/Promotion/composer.json:1-68]()
- [src/Sylius/Bundle/PaymentBundle/composer.json:1-80]()
- [src/Sylius/Component/Payment/composer.json:1-70]()
- [src/Sylius/Bundle/ShippingBundle/composer.json:1-83]()
- [src/Sylius/Component/Shipping/composer.json:1-71]()
- [src/Sylius/Bundle/TaxationBundle/composer.json:1-81]()
- [src/Sylius/Component/Taxation/composer.json:1-70]()

### Infrastructure Domain

This domain provides cross-cutting infrastructure capabilities that support all e-commerce operations, including multi-channel support, internationalization, and customer management.

| Bundle | Component | Description |
|--------|-----------|-------------|
| `sylius/channel-bundle` | `sylius/channel` | Multi-channel support for different storefronts |
| `sylius/currency-bundle` | `sylius/currency` | Multi-currency support and exchange rates |
| `sylius/locale-bundle` | `sylius/locale` | Multi-language localization |
| `sylius/addressing-bundle` | `sylius/addressing` | Address management and zones |
| `sylius/customer-bundle` | `sylius/customer` | Customer data management |
| `sylius/user-bundle` | `sylius/user` | User authentication and authorization |

**Key Entities:**
- `Sylius\Component\Channel\Model\ChannelInterface` - Sales channel (e.g., web store, mobile app)
- `Sylius\Component\Currency\Model\CurrencyInterface` - Currency definition
- `Sylius\Component\Locale\Model\LocaleInterface` - Locale/language definition
- `Sylius\Component\Addressing\Model\AddressInterface` - Customer address
- `Sylius\Component\Addressing\Model\ZoneInterface` - Geographic zone for shipping/tax
- `Sylius\Component\Customer\Model\CustomerInterface` - Customer entity
- `Sylius\Component\User\Model\UserInterface` - User account entity

**Sources:**
- [src/Sylius/Bundle/ChannelBundle/composer.json:1-77]()
- [src/Sylius/Component/Channel/composer.json:1-70]()
- [src/Sylius/Bundle/CurrencyBundle/composer.json:1-78]()
- [src/Sylius/Component/Currency/composer.json:1-67]()
- [src/Sylius/Bundle/LocaleBundle/composer.json:1-79]()
- [src/Sylius/Component/Locale/composer.json:1-69]()
- [src/Sylius/Bundle/AddressingBundle/composer.json:1-86]()
- [src/Sylius/Component/Addressing/composer.json:1-69]()
- [src/Sylius/Bundle/UserBundle/composer.json:1-99]()
- [src/Sylius/Component/User/composer.json:1-80]()

## Domain Relationships and Interactions

The e-commerce domains interact extensively to fulfill business operations. The following diagram shows key relationships between core entities.

### Core Entity Relationships

```mermaid
graph TB
    subgraph "Channel Context"
        Channel["Channel<br/>ChannelInterface"]
        Currency["Currency<br/>CurrencyInterface"]
        Locale["Locale<br/>LocaleInterface"]
        
        Channel -->|"has base currency"| Currency
        Channel -->|"supports locales"| Locale
    end
    
    subgraph "Product Catalog"
        Product["Product<br/>ProductInterface"]
        ProductVariant["Product Variant<br/>ProductVariantInterface"]
        ProductOption["Product Option<br/>ProductOptionInterface"]
        ProductAttribute["Product Attribute<br/>AttributeValueInterface"]
        Taxon["Taxon<br/>TaxonInterface"]
        
        Product -->|"has variants"| ProductVariant
        Product -->|"has options"| ProductOption
        Product -->|"has attributes"| ProductAttribute
        Product -->|"belongs to"| Taxon
        ProductVariant -->|"has option values"| ProductOption
    end
    
    subgraph "Order Processing"
        Order["Order<br/>OrderInterface"]
        OrderItem["Order Item<br/>OrderItemInterface"]
        Customer["Customer<br/>CustomerInterface"]
        Address["Address<br/>AddressInterface"]
        
        Order -->|"has items"| OrderItem
        Order -->|"belongs to"| Customer
        Order -->|"has shipping address"| Address
        Order -->|"has billing address"| Address
        Order -->|"in channel"| Channel
        OrderItem -->|"contains variant"| ProductVariant
    end
    
    subgraph "Promotions"
        Promotion["Promotion<br/>PromotionInterface"]
        CatalogPromotion["Catalog Promotion<br/>CatalogPromotionInterface"]
        
        Order -->|"has promotions"| Promotion
        ProductVariant -->|"affected by"| CatalogPromotion
    end
    
    subgraph "Fulfillment"
        Payment["Payment<br/>PaymentInterface"]
        PaymentMethod["Payment Method<br/>PaymentMethodInterface"]
        Shipment["Shipment<br/>ShipmentInterface"]
        ShippingMethod["Shipping Method<br/>ShippingMethodInterface"]
        
        Order -->|"has payments"| Payment
        Order -->|"has shipments"| Shipment
        Payment -->|"uses method"| PaymentMethod
        Shipment -->|"uses method"| ShippingMethod
        Shipment -->|"contains items"| OrderItem
    end
    
    subgraph "Taxation"
        TaxRate["Tax Rate<br/>TaxRateInterface"]
        Zone["Zone<br/>ZoneInterface"]
        
        Order -->|"calculated for zone"| Zone
        ProductVariant -->|"has tax category"| TaxRate
        ShippingMethod -->|"has tax category"| TaxRate
    end
    
    Channel -->|"defines pricing context"| ProductVariant
    PaymentMethod -->|"available in"| Channel
    ShippingMethod -->|"available in"| Channel
    Promotion -->|"applicable to"| Channel
    CatalogPromotion -->|"applicable to"| Channel
```

**Sources:**
- [src/Sylius/Component/Core/composer.json:28-61]()
- [src/Sylius/Bundle/CoreBundle/composer.json:28-69]()

## Payment Gateway Integration

Sylius integrates with external payment gateways through the Payum library, providing a unified interface for multiple payment providers.

### Payment Integration Architecture

```mermaid
graph LR
    subgraph "Sylius Payment System"
        PaymentBundle["PaymentBundle<br/>sylius/payment-bundle"]
        PaymentComponent["Payment Component<br/>sylius/payment"]
        PaymentStateMachine["Payment State Machine<br/>StateMachineInterface"]
    end
    
    subgraph "Payum Integration"
        PayumBundle["PayumBundle<br/>sylius/payum-bundle"]
        PayumCore["Payum Core<br/>payum/payum-bundle"]
        OfflineGateway["Offline Gateway<br/>payum/offline"]
    end
    
    subgraph "External Gateways"
        Stripe["Stripe"]
        PayPal["PayPal"]
        Other["Other Providers"]
    end
    
    PaymentBundle --> PaymentComponent
    PaymentBundle --> PaymentStateMachine
    
    PayumBundle --> PaymentBundle
    PayumBundle --> PayumCore
    PayumCore --> OfflineGateway
    
    PayumCore -.supports.-> Stripe
    PayumCore -.supports.-> PayPal
    PayumCore -.supports.-> Other
    
    PaymentStateMachine -->|"transitions"| PaymentComponent
```

**Key Components:**
- `sylius/payum-bundle` - Integrates Payum with Sylius payment system
- `payum/payum-bundle` - Core Payum library for payment abstraction
- `payum/offline` - Default offline payment gateway for testing

**Sources:**
- [src/Sylius/Bundle/PayumBundle/composer.json:1-78]()
- [src/Sylius/Bundle/PaymentBundle/composer.json:1-80]()
- [src/Sylius/Component/Payment/composer.json:1-70]()

## Feature Summary by Domain

### Product Management (Section 4.1)

The product management system supports complex product catalogs with variants, options, and attributes. Products can be simple (single SKU) or configurable (multiple variants based on options like size and color). Each variant has independent pricing, inventory, and images. For details, see [Product Management](#4.1).

**Core Capabilities:**
- Product variants with SKU, pricing, and inventory
- Product options (e.g., size, color) with multiple values
- Product attributes (e.g., weight, material, dimensions)
- Product images with multiple types (main, thumbnail, gallery)
- Product associations (related products, upsells, cross-sells)
- Translatable product descriptions and attributes

### Order Management (Section 4.2)

The order management system handles the complete order lifecycle from cart creation through fulfillment and invoicing. Orders progress through state machine transitions that enforce business rules. The core `Order` entity [src/Sylius/Component/Core/Model/Order.php:31]() extends `Sylius\Component\Order\Model\Order` [src/Sylius/Component/Order/Model/Order.php:24]() and includes properties for `customer`, `channel`, `shippingAddress`, `billingAddress`, `payments`, `shipments`, `currencyCode`, `localeCode`, `promotionCoupon`, `checkoutState`, `paymentState`, `shippingState`, `promotions`, `tokenValue`, and `customerIp`. For details, see [Order Management](#4.2).

**Core Capabilities:**
- Shopping cart as mutable order
- Order items with quantity, unit price, and totals
- Order-level adjustments (promotions, shipping, tax)
- Order state machine (cart → new → fulfilled → completed)
- Order recalculation on changes
- Order notes and history tracking

**Sources:**
- [src/Sylius/Component/Core/Model/Order.php:31]()
- [src/Sylius/Component/Order/Model/Order.php:24]()

### Cart and Checkout Flow (Section 4.3)

The checkout process guides customers through a multi-step flow from cart to completed order. Each step validates and captures required information before allowing progression. The `checkoutState` property on the `Order` entity [src/Sylius/Component/Core/Model/Order.php:61]() tracks the progress through states like `OrderCheckoutStates::STATE_CART` [src/Sylius/Component/Core/Model/Order.php:61](). For details, see [Cart and Checkout Flow](#4.3).

**Core Capabilities:**
- Multi-step checkout (addressing → shipping → payment → review)
- Guest checkout or authenticated user checkout
- Address validation and management
- Shipping method selection with calculated costs
- Payment method selection
- Order review and confirmation

**Sources:**
- [src/Sylius/Component/Core/Model/Order.php:61]()

### Promotion System (Section 4.4)

Sylius supports two types of promotions: order-level promotions (applied during checkout) and catalog promotions (applied to product prices). Both use a rule-action architecture for flexibility. The `promotions` collection on the `Order` entity [src/Sylius/Component/Core/Model/Order.php:70]() stores applied promotions. For details, see [Promotion System](#4.4).

**Core Capabilities:**
- Order promotions with coupon codes
- Automatic promotions based on rules
- Promotion rules (cart total, item quantity, product category)
- Promotion actions (fixed discount, percentage discount, free shipping)
- Catalog promotions affecting product pricing
- Promotion priority and exclusivity

**Sources:**
- [src/Sylius/Component/Core/Model/Order.php:70]()

### Channel System (Section 4.5)

Channels represent different sales contexts (e.g., US web store, EU web store, mobile app). Each channel can have independent pricing, locale, currency, and available products. The `channel` property on the `Order` entity [src/Sylius/Component/Core/Model/Order.php:37]() links an order to its specific sales channel. For details, see [Channel System](#4.5).

**Core Capabilities:**
- Multi-channel support for different storefronts
- Channel-specific base currency
- Channel-specific enabled locales
- Channel-specific pricing on product variants
- Channel context resolution from request

**Sources:**
- [src/Sylius/Component/Core/Model/Order.php:37]()

### Payment and Shipping (Section 4.6)

The payment and shipping systems manage fulfillment workflows with state machines. Payment processing integrates with external gateways via Payum. Shipping methods calculate costs based on configurable calculators. The `payments` [src/Sylius/Component/Core/Model/Order.php:46]() and `shipments` [src/Sylius/Component/Core/Model/Order.php:49]() collections on the `Order` entity manage these aspects. The `paymentState` [src/Sylius/Component/Core/Model/Order.php:64]() and `shippingState` [src/Sylius/Component/Core/Model/Order.php:67]() properties track their respective state machine progress. For details, see [Payment and Shipping](#4.6).

**Core Capabilities:**
- Payment state machine (new → processing → completed/failed)
- Multiple payment methods per order
- Shipping method selection and cost calculation
- Shipment tracking
- Tax calculation based on zones and categories
- Integration with Payum for payment gateways

**Sources:**
- [src/Sylius/Component/Core/Model/Order.php:46-49]()
- [src/Sylius/Component/Core/Model/Order.php:64-67]()

### Taxonomy and Categorization (Section 4.7)

The taxonomy system provides hierarchical categorization of products through taxons (taxonomy nodes). Taxons form trees that can represent categories, brands, collections, or any other classification scheme. For details, see [Taxonomy and Categorization](#4.7).

**Core Capabilities:**
- Hierarchical taxon trees
- Multiple taxonomy roots (categories, brands, etc.)
- Product-taxon associations (many-to-many)
- Taxon slug generation for URLs
- Taxon translations for multi-language support
- Nested set for efficient tree queries

**Sources:**
- [src/Sylius/Component/Core/composer.json:28-61]()
- [src/Sylius/Bundle/CoreBundle/composer.json:28-69]()

## Cross-Cutting Infrastructure Features

Several infrastructure features span all e-commerce domains, providing essential capabilities for internationalization, multi-channel support, and money handling.

### Currency and Money Handling

The currency system supports multiple currencies with exchange rates. Money values are stored as integers (minor units) to avoid floating-point precision issues. The `sylius/money-bundle` provides Twig filters and form types for formatting and input. The `currencyCode` property on the `Order` entity [src/Sylius/Component/Core/Model/Order.php:52]() specifies the currency for an order.

**Key Services:**
- `Sylius\Component\Currency\Context\CurrencyContextInterface` - Resolves current currency
- `Sylius\Component\Currency\Converter\CurrencyConverterInterface` - Converts between currencies

**Sources:**
- [src/Sylius/Bundle/MoneyBundle/composer.json:1-78]()
- [src/Sylius/Component/Currency/composer.json:1-67]()
- [src/Sylius/Component/Core/Model/Order.php:52]()

### Locale and Internationalization

The locale system manages available languages and translations. Entities implement `TranslatableInterface` to support multi-language content. The `sylius/locale-bundle` provides locale context resolution and fallback logic. The `localeCode` property on the `Order` entity [src/Sylius/Component/Core/Model/Order.php:55]() indicates the locale of the order.

**Key Services:**
- `Sylius\Component\Locale\Context\LocaleContextInterface` - Resolves current locale
- `Sylius\Component\Resource\Translation\Provider\TranslationLocaleProviderInterface` - Provides available locales

**Sources:**
- [src/Sylius/Bundle/LocaleBundle/composer.json:1-79]()
- [src/Sylius/Component/Locale/composer.json:1-69]()
- [src/Sylius/Component/Core/Model/Order.php:55]()

### Addressing and Zones

The addressing system manages customer addresses and geographic zones. Zones group countries, provinces, or postal codes for shipping and tax calculations. The `shippingAddress` [src/Sylius/Component/Core/Model/Order.php:40]() and `billingAddress` [src/Sylius/Component/Core/Model/Order.php:43]() properties on the `Order` entity store customer address information.

**Key Entities:**
- `Sylius\Component\Addressing\Model\AddressInterface` - Customer address with country, province, postal code
- `Sylius\Component\Addressing\Model\ZoneInterface` - Geographic zone for shipping/tax rules
- `Sylius\Component\Addressing\Model\ZoneMemberInterface` - Zone member (country, province, postal code)

**Sources:**
- [src/Sylius/Bundle/AddressingBundle/composer.json:1-86]()
- [src/Sylius/Component/Addressing/composer.json:1-69]()
- [src/Sylius/Component/Core/Model/Order.php:40-43]()

---

