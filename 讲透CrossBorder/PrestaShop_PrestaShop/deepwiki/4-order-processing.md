<!-- source: DeepWiki mcp.deepwiki.com · repo PrestaShop/PrestaShop · page 4 Order Processing · fetched 2026-11-17 -->

# Order Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [classes/Address.php](classes/Address.php)
- [classes/Cart.php](classes/Cart.php)
- [classes/CartRule.php](classes/CartRule.php)
- [classes/Category.php](classes/Category.php)
- [classes/Customer.php](classes/Customer.php)
- [classes/Employee.php](classes/Employee.php)
- [classes/Manufacturer.php](classes/Manufacturer.php)
- [classes/ObjectModel.php](classes/ObjectModel.php)
- [classes/Pack.php](classes/Pack.php)
- [classes/PaymentModule.php](classes/PaymentModule.php)
- [classes/Product.php](classes/Product.php)
- [classes/ProductSale.php](classes/ProductSale.php)
- [classes/ProductSupplier.php](classes/ProductSupplier.php)
- [classes/Search.php](classes/Search.php)
- [classes/Supplier.php](classes/Supplier.php)
- [classes/order/Order.php](classes/order/Order.php)
- [classes/order/OrderDetail.php](classes/order/OrderDetail.php)
- [classes/order/OrderHistory.php](classes/order/OrderHistory.php)
- [classes/order/OrderInvoice.php](classes/order/OrderInvoice.php)
- [classes/order/OrderPayment.php](classes/order/OrderPayment.php)
- [classes/shop/Shop.php](classes/shop/Shop.php)
- [classes/shop/ShopUrl.php](classes/shop/ShopUrl.php)
- [classes/stock/Stock.php](classes/stock/Stock.php)
- [classes/stock/StockAvailable.php](classes/stock/StockAvailable.php)
- [classes/stock/StockManager.php](classes/stock/StockManager.php)
- [classes/stock/StockManagerInterface.php](classes/stock/StockManagerInterface.php)
- [classes/stock/StockMvt.php](classes/stock/StockMvt.php)
- [classes/stock/StockMvtReason.php](classes/stock/StockMvtReason.php)
- [classes/stock/SupplyOrder.php](classes/stock/SupplyOrder.php)
- [classes/stock/SupplyOrderDetail.php](classes/stock/SupplyOrderDetail.php)
- [classes/stock/SupplyOrderHistory.php](classes/stock/SupplyOrderHistory.php)
- [classes/stock/SupplyOrderReceiptHistory.php](classes/stock/SupplyOrderReceiptHistory.php)
- [classes/stock/SupplyOrderState.php](classes/stock/SupplyOrderState.php)
- [classes/stock/Warehouse.php](classes/stock/Warehouse.php)
- [classes/stock/WarehouseProductLocation.php](classes/stock/WarehouseProductLocation.php)
- [classes/webservice/WebserviceKey.php](classes/webservice/WebserviceKey.php)
- [controllers/admin/AdminSearchConfController.php](controllers/admin/AdminSearchConfController.php)
- [controllers/admin/AdminShopController.php](controllers/admin/AdminShopController.php)
- [controllers/admin/AdminShopGroupController.php](controllers/admin/AdminShopGroupController.php)
- [controllers/admin/AdminShopUrlController.php](controllers/admin/AdminShopUrlController.php)
- [install-dev/data/db_structure.sql](install-dev/data/db_structure.sql)
- [src/Adapter/Cart/Comparator/CartProductUpdate.php](src/Adapter/Cart/Comparator/CartProductUpdate.php)
- [src/Adapter/Cart/Comparator/CartProductsComparator.php](src/Adapter/Cart/Comparator/CartProductsComparator.php)
- [src/Adapter/Order/AbstractOrderHandler.php](src/Adapter/Order/AbstractOrderHandler.php)
- [src/Adapter/Order/CommandHandler/AddCartRuleToOrderHandler.php](src/Adapter/Order/CommandHandler/AddCartRuleToOrderHandler.php)
- [src/Adapter/Order/CommandHandler/AddProductToOrderHandler.php](src/Adapter/Order/CommandHandler/AddProductToOrderHandler.php)
- [src/Adapter/Order/CommandHandler/BulkChangeOrderStatusHandler.php](src/Adapter/Order/CommandHandler/BulkChangeOrderStatusHandler.php)
- [src/Adapter/Order/CommandHandler/ChangeOrderDeliveryAddressHandler.php](src/Adapter/Order/CommandHandler/ChangeOrderDeliveryAddressHandler.php)
- [src/Adapter/Order/CommandHandler/ChangeOrderInvoiceAddressHandler.php](src/Adapter/Order/CommandHandler/ChangeOrderInvoiceAddressHandler.php)
- [src/Adapter/Order/CommandHandler/DeleteCartRuleFromOrderHandler.php](src/Adapter/Order/CommandHandler/DeleteCartRuleFromOrderHandler.php)
- [src/Adapter/Order/CommandHandler/DeleteProductFromOrderHandler.php](src/Adapter/Order/CommandHandler/DeleteProductFromOrderHandler.php)
- [src/Adapter/Order/CommandHandler/ResendOrderEmailHandler.php](src/Adapter/Order/CommandHandler/ResendOrderEmailHandler.php)
- [src/Adapter/Order/CommandHandler/UpdateOrderShippingDetailsHandler.php](src/Adapter/Order/CommandHandler/UpdateOrderShippingDetailsHandler.php)
- [src/Adapter/Order/CommandHandler/UpdateOrderStatusHandler.php](src/Adapter/Order/CommandHandler/UpdateOrderStatusHandler.php)
- [src/Adapter/Order/CommandHandler/UpdateProductInOrderHandler.php](src/Adapter/Order/CommandHandler/UpdateProductInOrderHandler.php)
- [src/Adapter/Order/OrderAmountUpdater.php](src/Adapter/Order/OrderAmountUpdater.php)
- [src/Adapter/Order/OrderDetailUpdater.php](src/Adapter/Order/OrderDetailUpdater.php)
- [src/Adapter/Order/OrderProductQuantityUpdater.php](src/Adapter/Order/OrderProductQuantityUpdater.php)
- [src/Adapter/Order/Refund/OrderProductRemover.php](src/Adapter/Order/Refund/OrderProductRemover.php)
- [src/Core/Domain/CartRule/Exception/InvalidCartRuleDiscountValueException.php](src/Core/Domain/CartRule/Exception/InvalidCartRuleDiscountValueException.php)
- [src/Core/Domain/CartRule/Exception/InvalidCartRuleValueException.php](src/Core/Domain/CartRule/Exception/InvalidCartRuleValueException.php)
- [src/Core/Domain/Order/Command/AddCartRuleToOrderCommand.php](src/Core/Domain/Order/Command/AddCartRuleToOrderCommand.php)
- [src/Core/Domain/Order/Command/DeleteCartRuleFromOrderCommand.php](src/Core/Domain/Order/Command/DeleteCartRuleFromOrderCommand.php)
- [src/Core/Domain/Order/CommandHandler/AddCartRuleToOrderHandlerInterface.php](src/Core/Domain/Order/CommandHandler/AddCartRuleToOrderHandlerInterface.php)
- [src/Core/Domain/Order/CommandHandler/DeleteCartRuleFromOrderHandlerInterface.php](src/Core/Domain/Order/CommandHandler/DeleteCartRuleFromOrderHandlerInterface.php)
- [src/Core/Domain/Order/Exception/DuplicateProductInOrderInvoiceException.php](src/Core/Domain/Order/Exception/DuplicateProductInOrderInvoiceException.php)
- [src/Core/Domain/Order/Product/Command/AddProductToOrderCommand.php](src/Core/Domain/Order/Product/Command/AddProductToOrderCommand.php)
- [src/Core/Domain/Order/Product/Command/DeleteProductFromOrderCommand.php](src/Core/Domain/Order/Product/Command/DeleteProductFromOrderCommand.php)
- [src/Core/Domain/Order/Product/CommandHandler/AddProductToOrderHandlerInterface.php](src/Core/Domain/Order/Product/CommandHandler/AddProductToOrderHandlerInterface.php)
- [src/Core/Domain/Order/Product/CommandHandler/DeleteProductFromOrderHandlerInterface.php](src/Core/Domain/Order/Product/CommandHandler/DeleteProductFromOrderHandlerInterface.php)
- [src/Core/Domain/Order/Product/CommandHandler/UpdateProductInOrderHandlerInterface.php](src/Core/Domain/Order/Product/CommandHandler/UpdateProductInOrderHandlerInterface.php)
- [src/Core/Domain/Order/Product/Exception/ProductException.php](src/Core/Domain/Order/Product/Exception/ProductException.php)
- [src/PrestaShopBundle/Resources/config/services/adapter/order.yml](src/PrestaShopBundle/Resources/config/services/adapter/order.yml)
- [tests/Integration/Behaviour/Features/Context/Domain/CartFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/CartFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/OrderCartFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/OrderCartFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/OrderFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/OrderFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/OrderPaymentFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/OrderPaymentFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/OrderShippingFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/OrderShippingFeatureContext.php)
- [tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/BackOffice/delete_cart_rule_from_cart.feature](tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/BackOffice/delete_cart_rule_from_cart.feature)
- [tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/BackOffice/delete_product_from_cart.feature](tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/BackOffice/delete_product_from_cart.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/add_cart_rule_to_order.feature](tests/Integration/Behaviour/Features/Scenario/Order/add_cart_rule_to_order.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/duplicate_products.feature](tests/Integration/Behaviour/Features/Scenario/Order/duplicate_products.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_ecotax.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_ecotax.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_ecotax_cartrule.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_ecotax_cartrule.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_ecotax_combination.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_ecotax_combination.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_ecotax_odd_tax.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_ecotax_odd_tax.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_ecotax_with_tax.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_ecotax_with_tax.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_french_tax.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_french_tax.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_from_bo.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_from_bo.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_gift_cart_rule.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_gift_cart_rule.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_multi_invoices.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_multi_invoices.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_multi_shop.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_multi_shop.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_odd_tax.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_odd_tax.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_shipping.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_shipping.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_specific_prices.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_specific_prices.feature)
- [tests/Integration/Classes/WebserviceKeyTest.php](tests/Integration/Classes/WebserviceKeyTest.php)
- [tests/Unit/Adapter/Cart/Comparator/CartProductsComparatorTest.php](tests/Unit/Adapter/Cart/Comparator/CartProductsComparatorTest.php)

</details>



This document describes the order processing flow in PrestaShop, covering the entire lifecycle from cart creation to order completion, including payment processing, order status management, and document generation.

For detailed technical implementations, see the following child pages:
- [Cart Management and Shopping Flow](#4.1) — Detail cart operations, product additions, cart rules, and checkout process.
- [Order Creation and Payment Validation](#4.2) — Explain order creation, `PaymentModule` validation, and order state management.
- [Order Management and Document Generation](#4.3) — Document order history, invoices, delivery slips, and administrative order management.
- [Shipment Management](#4.4) — Document the improved shipment system including split/merge shipments and multi-carrier handling.
- [Customer Accounts and Customer Service](#4.5) — Document customer and address models/admin, customer threads, merchandise returns, and transactional email sending.

## Overview

Order processing in PrestaShop involves converting a `Cart` into an `Order`, managing its lifecycle through various status changes, and generating documents like invoices and delivery slips. The system handles payment validation, stock management, and customer notifications throughout the process.

### Order Processing Lifecycle

```mermaid
flowchart TD
    subgraph "Cart Phase"
        Cart["Cart\nclasses/Cart.php"] --> |"Customer Checkout"| Checkout["Checkout Process"]
        Checkout --> |"Customer Chooses Payment"| Payment["Payment Selection"]
    end
    
    subgraph "Order Creation"
        Payment --> |"validateOrder()"| CreateOrder["Create Order\nclasses/PaymentModule.php"]
        CreateOrder --> |"addOrderPayment()"| RecordPayment["Record Payment\nclasses/order/OrderPayment.php"]
        CreateOrder --> |"addOrderDetail()"| ProductDetails["Order Products\nclasses/order/OrderDetail.php"]
        CreateOrder --> |"setInvoice()"| GenerateInvoice["Generate Invoice\nclasses/order/OrderInvoice.php"]
    end
    
    subgraph "Order Processing"
        RecordPayment --> |"changeIdOrderState()"| StatusChange["Status Change\nclasses/order/OrderHistory.php"]
        ProductDetails --> |"updateQuantity()"| StockUpdate["Stock Management\nclasses/stock/StockAvailable.php"]
        StatusChange --> |"Status Updates"| OrderStatus["Order Status Management"]
        OrderStatus --> |"Paid Status"| Paid["Payment Confirmed"]
        OrderStatus --> |"Shipped Status"| Shipped["Order Shipped"]
        OrderStatus --> |"Delivered Status"| Delivered["Order Delivered"]
        OrderStatus --> |"Canceled Status"| Canceled["Order Canceled"]
    end
    
    subgraph "Document Generation"
        OrderStatus --> |"Invoice Status"| InvoiceDoc["Invoice Generation\nHTMLTemplateInvoice.php"]
        OrderStatus --> |"Delivery Status"| DeliveryDoc["Delivery Slip\nHTMLTemplateDeliverySlip.php"]
        OrderStatus --> |"Refund Status"| CreditDoc["Credit Slip\nHTMLTemplateOrderSlip.php"]
        InvoiceDoc --> PDFGen["PDF Generator\nPDF.php"]
        DeliveryDoc --> PDFGen
        CreditDoc --> PDFGen
    end
    
    subgraph "Admin Management"
        AdminView["Admin Order View\nAdminOrdersController.php"] --> OrderStatus
        AdminView --> |"Add Products"| ProductDetails
        AdminView --> |"View Documents"| PDFGen
    end
```

Sources:
- [classes/PaymentModule.php:192-205]()
- [classes/order/Order.php:10-158]()
- [classes/order/OrderHistory.php:1-50]()
- [classes/order/OrderPayment.php]()
- [classes/order/OrderDetail.php]()
- [classes/stock/StockAvailable.php]()

## Core Order Components

### Main Classes and Their Relationships

```mermaid
classDiagram
    class CartCore {
        +int id
        +int id_customer
        +int id_currency
        +int id_carrier
        +getProducts()
        +getOrderTotal()
    }
    
    class CartRuleCore {
        +int id_cart_rule
        +string code
        +float reduction_percent
        +float reduction_amount
    }
    
    class PaymentModuleCore {
        +validateOrder()
        +currentOrder
    }
    
    class OrderCore {
        +int id
        +int id_cart
        +int current_state
        +float total_paid
        +string reference
        +setInvoice()
    }
    
    class OrderDetailCore {
        +int id_order
        +string product_name
        +int product_quantity
    }
    
    class OrderHistoryCore {
        +changeIdOrderState()
    }

    class CustomerCore {
        +int id
        +string email
        +string firstname
        +string lastname
    }

    class AddressCore {
        +int id
        +string alias
        +string address1
        +string postcode
    }
    
    CartCore <-- PaymentModuleCore : processes
    CartCore --> CartRuleCore : applies
    PaymentModuleCore --> OrderCore : creates
    OrderCore --> OrderDetailCore : contains
    OrderCore --> OrderHistoryCore : tracks
    CustomerCore --> CartCore : owns
    CustomerCore --> OrderCore : places
    AddressCore --> CartCore : uses_delivery/invoice
    AddressCore --> OrderCore : uses_delivery/invoice
```

Sources:
- [classes/Cart.php:26-140]()
- [classes/CartRule.php:18-157]()
- [classes/order/Order.php:10-172]()
- [classes/PaymentModule.php:14-191]()
- [classes/Customer.php:18-185]()
- [classes/Address.php]()

## Order Creation and Payment

The transition from a shopping cart to a finalized order is handled by the `PaymentModule::validateOrder()` method. This core function is responsible for:
1. Validating the cart contents and prices [classes/PaymentModule.php:192-205]().
2. Creating the `Order` entity and its associated `OrderDetail` lines [classes/order/Order.php:173-205]().
3. Recording the payment transaction via `OrderPayment` [classes/PaymentModule.php:17-18]().
4. Updating inventory levels through `StockAvailable` [classes/Product.php:67-72]().

For a deep dive into the validation logic and the creation of order references, see [Order Creation and Payment Validation](#4.2).

## Order Management and Documentation

Once created, an order's lifecycle is managed through status changes. The `OrderHistory` class records every state transition [classes/order/OrderHistory.php:1-50](). These transitions often trigger the generation of legal documents:
- **Invoices**: Generated when an order reaches a "Paid" status [classes/order/Order.php:118-125]().
- **Delivery Slips**: Generated when an order is "Shipped" [classes/order/Order.php:121-128]().

The administrative interface, managed by `AdminOrdersController`, allows merchants to modify orders, add private notes, and handle returns.

For details on the document rendering pipeline and administrative actions, see [Order Management and Document Generation](#4.3).

## Shipment and Fulfillment

Modern PrestaShop versions include an improved shipment system that supports complex fulfillment scenarios:
- **Split Shipments**: Dividing a single order into multiple packages [classes/Cart.php:87-89]().
- **Multi-Carrier Support**: Assigning different carriers to specific products within one order [classes/Cart.php:75-76]().
- **Tracking**: Management of tracking numbers via `OrderCarrier`.

For details on the shipment architecture and carrier selection logic, see [Shipment Management](#4.4).

## Customer Accounts and Service

The order processing flow is tightly integrated with customer accounts. `Customer` objects store essential information, and `Address` objects manage delivery and invoice details. Customer service interactions related to orders, such as returns and inquiries, are also managed within this ecosystem. Transactional emails are sent to customers at various stages of the order lifecycle to keep them informed.

For more information on customer data models and service features, see [Customer Accounts and Customer Service](#4.5).

## Data Structure

The order processing system relies on a set of core database tables:

| Table | Entity | Purpose |
|-------|--------|---------|
| `PREFIX_orders` | `Order` | Stores totals, current status, and references [install-dev/data/db_structure.sql:173-205]() |
| `PREFIX_order_detail` | `OrderDetail` | Stores product snapshots at the time of purchase |
| `PREFIX_cart` | `Cart` | The source data for order creation [install-dev/data/db_structure.sql:131-163]() |
| `PREFIX_order_history` | `OrderHistory` | Audit log of status changes |
| `PREFIX_order_invoice` | `OrderInvoice` | Financial records for generated invoices |
| `PREFIX_customer` | `Customer` | Stores customer account information [install-dev/data/db_structure.sql:207-239]() |
| `PREFIX_address` | `Address` | Stores customer addresses for delivery and invoicing [install-dev/data/db_structure.sql:12-45]() |

Sources:
- [install-dev/data/db_structure.sql:12-239]()
- [classes/order/Order.php:173-205]()
- [classes/Cart.php:117-140]()

---

