<!-- source: DeepWiki mcp.deepwiki.com · repo woocommerce/woocommerce · page 9 Product and Order Domain · fetched 2026-11-17 -->

# Product and Order Domain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/woocommerce/changelog/63744-fix-adjust-non-base-location-prices-manual-orders](plugins/woocommerce/changelog/63744-fix-adjust-non-base-location-prices-manual-orders)
- [plugins/woocommerce/changelog/order-resume-item-loss-WOOPLUG-6382](plugins/woocommerce/changelog/order-resume-item-loss-WOOPLUG-6382)
- [plugins/woocommerce/changelog/performance-products-instance-caching-groundwork](plugins/woocommerce/changelog/performance-products-instance-caching-groundwork)
- [plugins/woocommerce/includes/abstracts/abstract-wc-order.php](plugins/woocommerce/includes/abstracts/abstract-wc-order.php)
- [plugins/woocommerce/includes/abstracts/abstract-wc-product.php](plugins/woocommerce/includes/abstracts/abstract-wc-product.php)
- [plugins/woocommerce/includes/admin/meta-boxes/class-wc-meta-box-order-downloads.php](plugins/woocommerce/includes/admin/meta-boxes/class-wc-meta-box-order-downloads.php)
- [plugins/woocommerce/includes/admin/meta-boxes/class-wc-meta-box-order-items.php](plugins/woocommerce/includes/admin/meta-boxes/class-wc-meta-box-order-items.php)
- [plugins/woocommerce/includes/admin/meta-boxes/views/html-order-fee.php](plugins/woocommerce/includes/admin/meta-boxes/views/html-order-fee.php)
- [plugins/woocommerce/includes/admin/meta-boxes/views/html-order-item.php](plugins/woocommerce/includes/admin/meta-boxes/views/html-order-item.php)
- [plugins/woocommerce/includes/admin/meta-boxes/views/html-order-items.php](plugins/woocommerce/includes/admin/meta-boxes/views/html-order-items.php)
- [plugins/woocommerce/includes/admin/meta-boxes/views/html-order-refund.php](plugins/woocommerce/includes/admin/meta-boxes/views/html-order-refund.php)
- [plugins/woocommerce/includes/admin/meta-boxes/views/html-order-shipping.php](plugins/woocommerce/includes/admin/meta-boxes/views/html-order-shipping.php)
- [plugins/woocommerce/includes/class-wc-checkout.php](plugins/woocommerce/includes/class-wc-checkout.php)
- [plugins/woocommerce/includes/class-wc-order-item-fee.php](plugins/woocommerce/includes/class-wc-order-item-fee.php)
- [plugins/woocommerce/includes/class-wc-order-item-product.php](plugins/woocommerce/includes/class-wc-order-item-product.php)
- [plugins/woocommerce/includes/class-wc-order-item.php](plugins/woocommerce/includes/class-wc-order-item.php)
- [plugins/woocommerce/includes/class-wc-post-data.php](plugins/woocommerce/includes/class-wc-post-data.php)
- [plugins/woocommerce/includes/class-wc-product-factory.php](plugins/woocommerce/includes/class-wc-product-factory.php)
- [plugins/woocommerce/includes/class-wc-product-variation.php](plugins/woocommerce/includes/class-wc-product-variation.php)
- [plugins/woocommerce/includes/data-stores/class-wc-data-store-wp.php](plugins/woocommerce/includes/data-stores/class-wc-data-store-wp.php)
- [plugins/woocommerce/includes/data-stores/class-wc-product-data-store-cpt.php](plugins/woocommerce/includes/data-stores/class-wc-product-data-store-cpt.php)
- [plugins/woocommerce/includes/data-stores/class-wc-product-variable-data-store-cpt.php](plugins/woocommerce/includes/data-stores/class-wc-product-variable-data-store-cpt.php)
- [plugins/woocommerce/includes/data-stores/class-wc-product-variation-data-store-cpt.php](plugins/woocommerce/includes/data-stores/class-wc-product-variation-data-store-cpt.php)
- [plugins/woocommerce/includes/wc-product-functions.php](plugins/woocommerce/includes/wc-product-functions.php)
- [plugins/woocommerce/includes/wc-stock-functions.php](plugins/woocommerce/includes/wc-stock-functions.php)
- [plugins/woocommerce/src/Internal/Caches/ProductCache.php](plugins/woocommerce/src/Internal/Caches/ProductCache.php)
- [plugins/woocommerce/src/Internal/Caches/ProductCacheController.php](plugins/woocommerce/src/Internal/Caches/ProductCacheController.php)
- [plugins/woocommerce/src/Internal/CostOfGoodsSold/CogsAwareRestControllerTrait.php](plugins/woocommerce/src/Internal/CostOfGoodsSold/CogsAwareRestControllerTrait.php)
- [plugins/woocommerce/tests/legacy/framework/helpers/class-wc-helper-order.php](plugins/woocommerce/tests/legacy/framework/helpers/class-wc-helper-order.php)
- [plugins/woocommerce/tests/legacy/unit-tests/checkout/checkout.php](plugins/woocommerce/tests/legacy/unit-tests/checkout/checkout.php)
- [plugins/woocommerce/tests/legacy/unit-tests/order-items/class-wc-tests-order-item-product.php](plugins/woocommerce/tests/legacy/unit-tests/order-items/class-wc-tests-order-item-product.php)
- [plugins/woocommerce/tests/legacy/unit-tests/product/data-store.php](plugins/woocommerce/tests/legacy/unit-tests/product/data-store.php)
- [plugins/woocommerce/tests/legacy/unit-tests/product/factory.php](plugins/woocommerce/tests/legacy/unit-tests/product/factory.php)
- [plugins/woocommerce/tests/legacy/unit-tests/product/functions.php](plugins/woocommerce/tests/legacy/unit-tests/product/functions.php)
- [plugins/woocommerce/tests/legacy/unit-tests/product/product-variable.php](plugins/woocommerce/tests/legacy/unit-tests/product/product-variable.php)
- [plugins/woocommerce/tests/php/includes/abstracts/class-wc-abstract-order-test.php](plugins/woocommerce/tests/php/includes/abstracts/class-wc-abstract-order-test.php)
- [plugins/woocommerce/tests/php/includes/class-wc-checkout-test.php](plugins/woocommerce/tests/php/includes/class-wc-checkout-test.php)
- [plugins/woocommerce/tests/php/includes/class-wc-order-item-fee-test.php](plugins/woocommerce/tests/php/includes/class-wc-order-item-fee-test.php)
- [plugins/woocommerce/tests/php/includes/class-wc-order-item-product-test.php](plugins/woocommerce/tests/php/includes/class-wc-order-item-product-test.php)
- [plugins/woocommerce/tests/php/includes/class-wc-order-item-shipping-test.php](plugins/woocommerce/tests/php/includes/class-wc-order-item-shipping-test.php)
- [plugins/woocommerce/tests/php/includes/class-wc-product-variation-test.php](plugins/woocommerce/tests/php/includes/class-wc-product-variation-test.php)
- [plugins/woocommerce/tests/php/includes/data-stores/class-wc-product-variable-data-store-cpt-test.php](plugins/woocommerce/tests/php/includes/data-stores/class-wc-product-variable-data-store-cpt-test.php)
- [plugins/woocommerce/tests/php/includes/data-stores/class-wc-product-variations-data-store-cpt-test.php](plugins/woocommerce/tests/php/includes/data-stores/class-wc-product-variations-data-store-cpt-test.php)
- [plugins/woocommerce/tests/php/includes/wc-product-functions-test.php](plugins/woocommerce/tests/php/includes/wc-product-functions-test.php)
- [plugins/woocommerce/tests/php/includes/wc-stock-functions-tests.php](plugins/woocommerce/tests/php/includes/wc-stock-functions-tests.php)
- [plugins/woocommerce/tests/php/src/Internal/Caches/ProductCacheControllerTest.php](plugins/woocommerce/tests/php/src/Internal/Caches/ProductCacheControllerTest.php)

</details>



This section provides a high-level overview of WooCommerce's core domain objects: **products**, **orders**, **cart**, **checkout**, and the related data stores. These form the backbone of WooCommerce's commerce functionality, managing catalog data, customer purchases, and the transactional lifecycle. The architecture carefully separates data models, business logic, and storage layers for extensibility and performance.

Each sub-topic covered here has a corresponding detailed child page linked for in-depth exploration.

---

## Overview

WooCommerce’s **product and order domain** encapsulates the representation of products and orders along with their lifecycle, business rules, and underlying storage. This domain also manages the cart session and the checkout process, supporting various product types, order statuses, discounts, and stock control.

The domain objects adhere to a data abstraction strategy: domain entities are manipulated via rich PHP classes, while data persistence abstractions (data stores) handle CRUD operations and synchronization across the legacy custom post types (CPT) system and newer High Performance Order Storage (HPOS) tables.

---

## Products

Products in WooCommerce represent the items that can be sold. They support multiple types, such as simple, variable, grouped, and external products. The core class `WC_Product` is the base for all product types, and a `WC_Product_Factory` handles constructing appropriate product objects from stored data.

Products contain properties like SKU, pricing, stock status, dimensions, attributes, and various metadata. Access to product instances is typically done via helper functions such as `wc_get_product()` and query APIs `wc_get_products()` which use the `WC_Product_Query` internally to fetch collections.

Product data persistence is abstracted in data stores such as `WC_Product_Data_Store_CPT` which handles data stored in WordPress CPT posts and meta. Variable products extend this to manage child variation products.

WooCommerce includes transient caching and hooks for invalidation when product data changes, ensuring data consistency and UI responsiveness.

To learn detailed information on the product data model, object hierarchy, types, factories, and APIs, please see [Product Data Model](#9.1).

### Relevant Core Classes and Functions for Products

```mermaid
graph LR
  WC_Product_Factory["WC_Product_Factory<br/>(product creation)"]
  WC_Product["WC_Product<br/>(abstract base class)"]
  WC_Product_Variable["WC_Product_Variable<br/>(variable product type)"]
  WC_Product_Variation["WC_Product_Variation<br/>(child variations)"]
  WC_Product_Data_Store_CPT["WC_Product_Data_Store_CPT<br/>(data persistence)"]
  WC_Product_Variable_Data_Store_CPT["WC_Product_Variable_Data_Store_CPT<br/>(variable product data store)"]
  WC_Product_Query["WC_Product_Query<br/>(product retrieval)"]
  wc_get_product["wc_get_product()<br/>(helper function)"]
  wc_get_products["wc_get_products()<br/>(query helper)"]

  wc_get_product --> WC_Product_Factory
  WC_Product_Factory --> WC_Product
  WC_Product --> WC_Product_Data_Store_CPT
  WC_Product_Variable --> WC_Product
  WC_Product_Variation --> WC_Product
  WC_Product_Variable_Data_Store_CPT --> WC_Product_Data_Store_CPT
  wc_get_products --> WC_Product_Query
  WC_Product_Query --> WC_Product_Factory
```

Sources: 
- `plugins/woocommerce/includes/wc-product-functions.php:24-55` (wc_get_products, wc_get_product)
- `plugins/woocommerce/includes/abstracts/abstract-wc-product.php:20-160` (WC_Product class)
- `plugins/woocommerce/includes/data-stores/class-wc-product-data-store-cpt.php:22-187` (CPT data store)
- `plugins/woocommerce/includes/data-stores/class-wc-product-variable-data-store-cpt.php:16-200` (Variable product data store)


---

## Orders

Orders represent customer purchases and encompass line items, fees, shipping, taxes, coupons, and payment information. The abstract class `WC_Abstract_Order` provides base functionality for order manipulation, extended by `WC_Order` (regular orders) and `WC_Order_Refund` (refund orders).

Orders hold all order data including line items (`WC_Order_Item` derivatives like `WC_Order_Item_Product`), order status, totals, and metadata. The lifecycle of orders supports statuses like pending, processing, completed, cancelled, refunded, etc.

WooCommerce uses data stores for order data persistence, supporting both CPT storage via `Abstract_WC_Order_Data_Store_CPT` and newer HPOS storage layers. The order data layer manages caching and implements updates and synchronization with the database.

The order domain also handles coupon application, tax calculation, item addition/removal, and status transitions.

Further technical details on order data modeling, factories, items, statuses, and the order API are available in [Order Data Model](#9.2).

### Relevant Core Classes and Concepts for Orders

```mermaid
graph LR
  WC_Abstract_Order["WC_Abstract_Order<br/>(abstract base for orders)"]
  WC_Order["WC_Order<br/>(standard order class)"]
  WC_Order_Item["WC_Order_Item<br/>(base order item)"]
  WC_Order_Item_Product["WC_Order_Item_Product<br/>(product line item)"]
  WC_Order_Factory["WC_Order_Factory<br/>(factory for orders)"]
  wc_get_order["wc_get_order()<br/>(order helper)"]

  WC_Order --> WC_Abstract_Order
  WC_Order_Item_Product --> WC_Order_Item
  WC_Order_Factory --> WC_Order
  wc_get_order --> WC_Order_Factory
  WC_Abstract_Order --> WC_Order_Item
```

Sources: 
- `plugins/woocommerce/includes/abstracts/abstract-wc-order.php:3-191` (WC_Abstract_Order, core order data)
- `plugins/woocommerce/includes/class-wc-order-item-product.php:1-251` (WC_Order_Item_Product)
- `plugins/woocommerce/includes/class-wc-order-item.php:1-217` (WC_Order_Item base)
- `plugins/woocommerce/includes/admin/meta-boxes/views/html-order-items.php:1-169` (order items in admin)


---

## Cart and Checkout

The **cart** represents the transient collection of items a customer intends to purchase during a session before order creation. The class `WC_Cart` manages cart item addition, removal, updating quantities, and persists cart data in the session (`WC_Cart_Session`).

The **checkout** process, managed by `WC_Checkout`, orchestrates the transition of a cart to a finalized order. It handles checkout fields, validation, customer data collection, payment processing, and final order placement.

The checkout flow includes stock reservation and interacts closely with cart and order data. The class `WC_Form_Handler` manages form submission during the checkout phase.

For an in-depth explanation of the cart and checkout classes, session management, and flow, see [Cart and Checkout](#9.3).

### Summary Diagram: Cart and Checkout Objects

```mermaid
graph LR
  WC_Cart["WC_Cart<br/>(cart manipulation)"]
  WC_Cart_Session["WC_Cart_Session<br/>(cart session data)"]
  WC_Checkout["WC_Checkout<br/>(checkout process)"]
  WC_Form_Handler["WC_Form_Handler<br/>(form submission handler)"]

  WC_Cart --> WC_Cart_Session
  WC_Checkout --> WC_Cart
  WC_Checkout --> WC_Form_Handler
```

Sources:
- `plugins/woocommerce/includes/class-wc-checkout.php:1-135` (WC_Checkout class)


---

## Stock Management

Stock levels are managed closely with product inventory and order status. Functions in `wc-stock-functions.php` handle stock reduction when orders are placed and stock restoration on order cancellation or refunds.

The domain supports mechanisms like **ReserveStock** to handle concurrent checkout sessions, preventing overselling by reserving stock temporarily.

Low-stock notifications and hooks facilitate alerts and integrations for inventory management.

For further details see the dedicated [Stock Management](#9.4) page.

Sources:
- `plugins/woocommerce/includes/wc-stock-functions.php` (not fully provided here; see as reference)


---

## Coupons and Discounts

Coupons enable discounts on products and orders. The domain manages coupon data with the `WC_Coupon` class, which stores coupon properties and restrictions.

The discount calculation pipeline integrates coupons and other discount mechanisms (`WC_Discounts`) which apply dynamically during cart and order calculations.

Coupon data stores manage persistence and usage tracking.

For comprehensive coverage, visit [Coupons and Discounts](#9.5).

Sources:
- General references in order item classes and discount-related tests, coupon classes (not explicitly included in provided files)


---

# Domain Interaction and Data Flow

This diagram connects the natural-language concepts (Products, Orders, Cart, Checkout) with the key code entities and their relationships in WooCommerce:

```mermaid
graph TD
  subgraph "Natural Language Concepts"
    Products["Products"]
    Orders["Orders"]
    Cart["Cart"]
    Checkout["Checkout"]
  end

  subgraph "Code Entities"
    WC_Product_Factory["WC_Product_Factory\n(creates WC_Product derivatives)"]
    WC_Product["WC_Product (base class)"]
    WC_Product_Data_Store["WC_Product_Data_Store_CPT"]
    WC_Abstract_Order["WC_Abstract_Order (base class)"]
    WC_Order["WC_Order (order instance)"]
    WC_Order_Item["WC_Order_Item"]
    WC_Order_Item_Product["WC_Order_Item_Product"]
    WC_Order_Factory["WC_Order_Factory"]
    WC_Cart["WC_Cart"]
    WC_Cart_Session["WC_Cart_Session"]
    WC_Checkout["WC_Checkout"]
    WC_Form_Handler["WC_Form_Handler"]
  end

  Products -->|heritage| WC_Product
  WC_Product_Factory -->|creates| WC_Product
  WC_Product -->|uses| WC_Product_Data_Store

  Orders -->|base class| WC_Abstract_Order
  WC_Abstract_Order -->|specializes| WC_Order
  WC_Order -->|has many| WC_Order_Item
  WC_Order_Item_Product -->|specializes| WC_Order_Item
  WC_Order_Factory -->|creates| WC_Order

  Cart -->|manages| WC_Cart
  WC_Cart -->|stores data in| WC_Cart_Session
  Checkout -->|flows through| WC_Checkout & WC_Form_Handler

  WC_Checkout -- Operates on --> WC_Cart
  WC_Checkout -- Creates --> WC_Order
```

---

# Summary

The Product and Order Domain provides foundational ecommerce business objects and processes:

- **Products** provide a rich model for different item types, built on `WC_Product` classes with industry-standard properties and methods, persisted in CPT or HPOS.
- **Orders** represent finalized purchases with line items, taxes, shipping, and fees, built from the abstract `WC_Abstract_Order`.
- **Cart and Checkout** handle moving a user’s selected products into an order with payment and validation.
- Supporting domains manage **stock** reliability and **coupons** for discounts.

Each sub-area has specialized classes, factories, data stores, and helpers ensuring a modular, extensible, and performant e-commerce platform.

For detailed technical information and APIs, consult the child pages:
- [Product Data Model](#9.1)
- [Order Data Model](#9.2)
- [Cart and Checkout](#9.3)
- [Stock Management](#9.4)
- [Coupons and Discounts](#9.5)

---

# References and Sources

- `plugins/woocommerce/includes/wc-product-functions.php:24-55, 69-94`
- `plugins/woocommerce/includes/abstracts/abstract-wc-product.php:20-160`
- `plugins/woocommerce/includes/data-stores/class-wc-product-data-store-cpt.php:22-187`
- `plugins/woocommerce/includes/data-stores/class-wc-product-variable-data-store-cpt.php:16-200`
- `plugins/woocommerce/includes/abstracts/abstract-wc-order.php:3-191`
- `plugins/woocommerce/includes/class-wc-order-item-product.php:1-251`
- `plugins/woocommerce/includes/class-wc-order-item.php:1-217`
- `plugins/woocommerce/includes/admin/meta-boxes/views/html-order-items.php:1-169`
- `plugins/woocommerce/includes/class-wc-checkout.php:1-135`

---

