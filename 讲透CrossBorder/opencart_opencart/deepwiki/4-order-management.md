<!-- source: DeepWiki mcp.deepwiki.com · repo opencart/opencart · page 4 Order Management · fetched 2026-11-17 -->

# Order Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/mail/affiliate.php](upload/admin/controller/mail/affiliate.php)
- [upload/admin/controller/mail/customer.php](upload/admin/controller/mail/customer.php)
- [upload/admin/controller/mail/forgotten.php](upload/admin/controller/mail/forgotten.php)
- [upload/admin/controller/mail/returns.php](upload/admin/controller/mail/returns.php)
- [upload/admin/controller/mail/reward.php](upload/admin/controller/mail/reward.php)
- [upload/admin/controller/mail/transaction.php](upload/admin/controller/mail/transaction.php)
- [upload/admin/controller/sale/order.php](upload/admin/controller/sale/order.php)
- [upload/admin/controller/sale/subscription.php](upload/admin/controller/sale/subscription.php)
- [upload/admin/language/en-gb/sale/order.php](upload/admin/language/en-gb/sale/order.php)
- [upload/admin/language/en-gb/sale/subscription.php](upload/admin/language/en-gb/sale/subscription.php)
- [upload/admin/model/sale/order.php](upload/admin/model/sale/order.php)
- [upload/admin/model/sale/returns.php](upload/admin/model/sale/returns.php)
- [upload/admin/model/sale/subscription.php](upload/admin/model/sale/subscription.php)
- [upload/admin/view/template/sale/order_info.twig](upload/admin/view/template/sale/order_info.twig)
- [upload/admin/view/template/sale/order_invoice.twig](upload/admin/view/template/sale/order_invoice.twig)
- [upload/admin/view/template/sale/order_shipping.twig](upload/admin/view/template/sale/order_shipping.twig)
- [upload/admin/view/template/sale/subscription_info.twig](upload/admin/view/template/sale/subscription_info.twig)
- [upload/catalog/controller/account/download.php](upload/catalog/controller/account/download.php)
- [upload/catalog/controller/account/order.php](upload/catalog/controller/account/order.php)
- [upload/catalog/controller/account/returns.php](upload/catalog/controller/account/returns.php)
- [upload/catalog/controller/account/reward.php](upload/catalog/controller/account/reward.php)
- [upload/catalog/controller/account/subscription.php](upload/catalog/controller/account/subscription.php)
- [upload/catalog/controller/account/transaction.php](upload/catalog/controller/account/transaction.php)
- [upload/catalog/controller/api/cart.php](upload/catalog/controller/api/cart.php)
- [upload/catalog/controller/api/customer.php](upload/catalog/controller/api/customer.php)
- [upload/catalog/controller/api/order.php](upload/catalog/controller/api/order.php)
- [upload/catalog/controller/api/payment_address.php](upload/catalog/controller/api/payment_address.php)
- [upload/catalog/controller/api/payment_method.php](upload/catalog/controller/api/payment_method.php)
- [upload/catalog/controller/api/shipping_address.php](upload/catalog/controller/api/shipping_address.php)
- [upload/catalog/controller/api/shipping_method.php](upload/catalog/controller/api/shipping_method.php)
- [upload/catalog/controller/api/subscription.php](upload/catalog/controller/api/subscription.php)
- [upload/catalog/controller/mail/affiliate.php](upload/catalog/controller/mail/affiliate.php)
- [upload/catalog/controller/mail/forgotten.php](upload/catalog/controller/mail/forgotten.php)
- [upload/catalog/controller/mail/gdpr.php](upload/catalog/controller/mail/gdpr.php)
- [upload/catalog/controller/mail/order.php](upload/catalog/controller/mail/order.php)
- [upload/catalog/controller/mail/register.php](upload/catalog/controller/mail/register.php)
- [upload/catalog/controller/mail/review.php](upload/catalog/controller/mail/review.php)
- [upload/catalog/controller/mail/transaction.php](upload/catalog/controller/mail/transaction.php)
- [upload/catalog/language/en-gb/account/order.php](upload/catalog/language/en-gb/account/order.php)
- [upload/catalog/language/en-gb/account/subscription.php](upload/catalog/language/en-gb/account/subscription.php)
- [upload/catalog/language/en-gb/api/payment_method.php](upload/catalog/language/en-gb/api/payment_method.php)
- [upload/catalog/language/en-gb/api/shipping_method.php](upload/catalog/language/en-gb/api/shipping_method.php)
- [upload/catalog/model/account/subscription.php](upload/catalog/model/account/subscription.php)
- [upload/catalog/model/checkout/order.php](upload/catalog/model/checkout/order.php)
- [upload/catalog/model/checkout/subscription.php](upload/catalog/model/checkout/subscription.php)
- [upload/system/helper/db_schema.php](upload/system/helper/db_schema.php)

</details>



Order Management in OpenCart is a comprehensive system designed to handle the entire lifecycle of customer orders from creation to fulfillment. This document explains the architecture, components, and workflows of the Order Management system, focusing on the administrative interface, the data model, and the REST API integration used for order manipulation.

## System Overview

The Order Management system allows store administrators to manage the complete sales cycle. Key capabilities include filtering orders, processing status updates, managing customer data associated with sales, and generating documentation like invoices and shipping lists.

```mermaid
flowchart TD
    subgraph "Order Management System"
        AdminOrder["Opencart\Admin\Controller\Sale\Order"]
        OrderModel["Opencart\Admin\Model\Sale\Order"]
        OrderView["sale/order_info.twig"]
        OrderAPI["Opencart\Catalog\Controller\Api\Order"]
        History["Order History Table"]
    end

    subgraph "Related Systems"
        Cart["Opencart\System\Library\Cart"]
        Customer["Opencart\Admin\Model\Customer\Customer"]
        Subscription["Opencart\Admin\Model\Sale\Subscription"]
    end

    DB_Order[("DB: order")]
    DB_Product[("DB: order_product")]

    AdminOrder <--> OrderModel
    AdminOrder --> OrderView
    OrderAPI <--> OrderModel
    OrderModel <--> DB_Order
    OrderModel <--> DB_Product
    
    Cart --> OrderAPI
    Customer --> OrderAPI
    OrderModel --> Subscription
    OrderModel --> History
```

Sources: [upload/admin/controller/sale/order.php:8-14](), [upload/admin/model/sale/order.php:10-25](), [upload/catalog/controller/api/order.php:10-16](), [upload/catalog/model/checkout/order.php:10-20]().

## Architecture

The system utilizes a split model approach. `Opencart\Catalog\Model\Checkout\Order` handles the creation and initial history of orders during the storefront checkout process, while `Opencart\Admin\Model\Sale\Order` provides the administrative CRUD operations and reporting tools.

### Key Controller Methods

| Class | Method | Description |
|-------|--------|-------------|
| `Admin\Controller\Sale\Order` | `index()` | Loads the order list with filters. [upload/admin/controller/sale/order.php:14-159]() |
| `Admin\Controller\Sale\Order` | `list()` | Returns the rendered HTML list for AJAX updates. [upload/admin/controller/sale/order.php:166-170]() |
| `Admin\Controller\Sale\Order` | `info()` | Displays the detailed order view and editor. [upload/admin/controller/sale/order.php:548-550]() |
| `Catalog\Controller\Api\Order` | `index()` | Router for order-related API calls (confirm, history_add, etc). [upload/catalog/controller/api/order.php:16-73]() |

### Data Flow: Order Creation (API)

The OpenCart admin order editor actually uses the Catalog API to modify orders. This ensures that the same business logic (tax calculation, shipping validation) is applied whether the order comes from the frontend or the admin panel.

```mermaid
sequenceDiagram
    participant Admin as Admin UI
    participant API as Catalog\Controller\Api\Order
    participant Cart as Catalog\Controller\Api\Cart
    participant Model as Catalog\Model\Checkout\Order
    participant DB as MySQL

    Admin->>API: call=product_add (POST data)
    API->>Cart: addProduct()
    Cart->>API: Success Response
    Admin->>API: call=confirm
    API->>Model: addOrder($data)
    Model->>DB: INSERT INTO `order`
    Model->>DB: INSERT INTO `order_product`
    API-->>Admin: order_id
```

Sources: [upload/catalog/controller/api/order.php:33-35](), [upload/catalog/controller/api/order.php:60-62](), [upload/catalog/model/checkout/order.php:92-93](), [upload/catalog/controller/api/cart.php:150-200]().

## Data Structure

The database schema for orders is highly normalized to track snapshots of products, options, and totals at the time of purchase, preventing future catalog changes from altering historical records.

### Database Tables
- **order**: Primary record containing customer details, totals, and status. [upload/system/helper/db_schema.php:1152-1270]()
- **order_product**: Snapshot of products purchased, including calculated tax and reward points. [upload/system/helper/db_schema.php:1316-1345]()
- **order_option**: Specific product options (e.g., Color: Red) selected for the order. [upload/system/helper/db_schema.php:1296-1314]()
- **order_total**: Breakdown of the final price (Sub-Total, Shipping, Taxes, Total). [upload/system/helper/db_schema.php:1370-1389]()
- **order_history**: Audit log of status changes and comments. [upload/system/helper/db_schema.php:1280-1294]()

Sources: [upload/system/helper/db_schema.php:1152-1389]().

## Order API Implementation

The `Catalog\Controller\Api\Order` class acts as a facade for the complex checkout sequence. It orchestrates calls to various sub-APIs to build a valid order state in the session before final confirmation.

### API Entry Points (`index` method)
The API uses a `call` parameter to route requests:
- `customer`: Sets the customer ID or guest info. [upload/catalog/controller/api/order.php:27-29]()
- `payment_address` / `shipping_address`: Sets address data in the session. [upload/catalog/controller/api/order.php:36-41]()
- `shipping_method` / `payment_method`: Validates and selects methods. [upload/catalog/controller/api/order.php:42-53]()
- `confirm`: The final step that persists the order to the database. [upload/catalog/controller/api/order.php:60-62]()

### Order Confirmation Logic
The `confirm()` method in the API performs extensive validation:
1. Validates that the cart is not empty. [upload/catalog/controller/api/order.php:360-362]()
2. Checks stock levels if `config_stock_checkout` is disabled. [upload/catalog/controller/api/cart.php:110-112]()
3. Ensures all required addresses and methods are set. [upload/catalog/controller/api/order.php:385-420]()
4. Calls `Model\Checkout\Order::addOrder` to persist data. [upload/catalog/controller/api/order.php:436-440]()

Sources: [upload/catalog/controller/api/order.php:16-73](), [upload/catalog/controller/api/order.php:347-440](), [upload/catalog/controller/api/cart.php:16-141]().

## Order History and Notifications

Updating an order status triggers the history system, which can optionally notify the customer via email.

### History Process
1. `Admin\Controller\Sale\Order::addHistory` is called via AJAX. [upload/admin/controller/sale/order.php:1052-1064]()
2. This triggers the Catalog API `history_add`. [upload/catalog/controller/api/order.php:63-65]()
3. The system uses an event-based mailer. `Catalog\Controller\Mail\Order::index` is often hooked to the `addHistory` method. [upload/catalog/controller/mail/order.php:12-19]()
4. If `notify` is true, an email is dispatched using the template `mail/order_add.twig` or `mail/order_edit.twig`. [upload/catalog/controller/mail/order.php:123-130]()

Sources: [upload/admin/controller/sale/order.php:1052-1064](), [upload/catalog/controller/mail/order.php:1-58]().

## Returns and Vouchers

OpenCart includes integrated systems for handling post-purchase actions.

- **Returns**: Managed via `Admin\Model\Sale\Returns`. Administrators can track faulty products, link them to original orders, and issue replacements or refunds.
- **Vouchers**: Purchased as products but handled as "Order Totals" during checkout. When an order with a voucher is confirmed, the system generates a unique code for future use.

Sources: [upload/admin/model/sale/returns.php:1-50](), [upload/admin/controller/sale/order.php:118-120]().

## Subscriptions within Orders

Orders can contain subscription products. These are linked via the `subscription_id` in the `order` table.

- When an order with a subscription is confirmed, the `Catalog\Model\Checkout\Subscription::addSubscription` method is called. [upload/catalog/model/checkout/subscription.php:58-85]()
- The subscription record tracks `date_next` (the next billing date) and `trial_remaining` cycles. [upload/catalog/model/checkout/subscription.php:60-75]()
- Admin management is handled via `Admin\Controller\Sale\Subscription`. [upload/admin/controller/sale/subscription.php:8-14]()

Sources: [upload/catalog/model/checkout/subscription.php:10-85](), [upload/admin/controller/sale/subscription.php:1-105]().

---

