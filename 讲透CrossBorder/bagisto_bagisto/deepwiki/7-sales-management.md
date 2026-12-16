<!-- source: DeepWiki mcp.deepwiki.com · repo bagisto/bagisto · page 7 Sales Management · fetched 2026-11-17 -->

# Sales Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Http/Controllers/Sales/InvoiceController.php](packages/Webkul/Admin/src/Http/Controllers/Sales/InvoiceController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Sales/OrderController.php](packages/Webkul/Admin/src/Http/Controllers/Sales/OrderController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Sales/RefundController.php](packages/Webkul/Admin/src/Http/Controllers/Sales/RefundController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Sales/ShipmentController.php](packages/Webkul/Admin/src/Http/Controllers/Sales/ShipmentController.php)
- [packages/Webkul/Attribute/src/Database/Migrations/2023_07_20_185324_add_column_column_in_attribute_groups_table.php](packages/Webkul/Attribute/src/Database/Migrations/2023_07_20_185324_add_column_column_in_attribute_groups_table.php)
- [packages/Webkul/Attribute/src/Database/Migrations/2023_09_20_102635_add_inventories_group_in_attribute_groups_table.php](packages/Webkul/Attribute/src/Database/Migrations/2023_09_20_102635_add_inventories_group_in_attribute_groups_table.php)
- [packages/Webkul/Payment/src/Listeners/GenerateInvoice.php](packages/Webkul/Payment/src/Listeners/GenerateInvoice.php)
- [packages/Webkul/Sales/src/Models/DownloadableLinkPurchased.php](packages/Webkul/Sales/src/Models/DownloadableLinkPurchased.php)
- [packages/Webkul/Sales/src/Models/InvoiceItem.php](packages/Webkul/Sales/src/Models/InvoiceItem.php)
- [packages/Webkul/Sales/src/Models/Order.php](packages/Webkul/Sales/src/Models/Order.php)
- [packages/Webkul/Sales/src/Models/OrderItem.php](packages/Webkul/Sales/src/Models/OrderItem.php)
- [packages/Webkul/Sales/src/Models/ShipmentItem.php](packages/Webkul/Sales/src/Models/ShipmentItem.php)
- [packages/Webkul/Sales/src/Repositories/DownloadableLinkPurchasedRepository.php](packages/Webkul/Sales/src/Repositories/DownloadableLinkPurchasedRepository.php)
- [packages/Webkul/Sales/src/Repositories/InvoiceItemRepository.php](packages/Webkul/Sales/src/Repositories/InvoiceItemRepository.php)
- [packages/Webkul/Sales/src/Repositories/InvoiceRepository.php](packages/Webkul/Sales/src/Repositories/InvoiceRepository.php)
- [packages/Webkul/Sales/src/Repositories/OrderItemRepository.php](packages/Webkul/Sales/src/Repositories/OrderItemRepository.php)
- [packages/Webkul/Sales/src/Repositories/OrderRepository.php](packages/Webkul/Sales/src/Repositories/OrderRepository.php)
- [packages/Webkul/Sales/src/Repositories/RefundItemRepository.php](packages/Webkul/Sales/src/Repositories/RefundItemRepository.php)
- [packages/Webkul/Sales/src/Repositories/RefundRepository.php](packages/Webkul/Sales/src/Repositories/RefundRepository.php)
- [packages/Webkul/Sales/src/Repositories/ShipmentItemRepository.php](packages/Webkul/Sales/src/Repositories/ShipmentItemRepository.php)
- [packages/Webkul/Sales/src/Repositories/ShipmentRepository.php](packages/Webkul/Sales/src/Repositories/ShipmentRepository.php)

</details>



This section covers the comprehensive sales management system in Bagisto, which handles order processing, sales document generation, and administrative sales operations. The sales management system encompasses order lifecycle management, invoice processing, shipment tracking, refund handling, and sales reporting through an integrated dashboard.

For information about the shopping cart and checkout process that leads to order creation, see [Cart and Checkout System](#6). For customer-facing order viewing functionality, see [Customer Account Management](#8.4).

## System Architecture

The sales management system is built around a repository pattern with specialized controllers handling different aspects of sales operations. The core components work together to manage the complete order lifecycle from creation to completion.

### Sales Management Component Architecture

```mermaid
graph TB
    subgraph "Admin Controllers"
        OC["OrderController"]
        IC["InvoiceController"]
        SC["ShipmentController"]
        RC["RefundController"]
    end
    
    subgraph "Repository Layer"
        OR["OrderRepository"]
        IR["InvoiceRepository"]
        ShR["ShipmentRepository"]
        RR["RefundRepository"]
        OIR["OrderItemRepository"]
        DLR["DownloadableLinkPurchasedRepository"]
    end
    
    subgraph "Model Layer"
        OM["Order"]
        OIM["OrderItem"]
        IM["Invoice"]
        IIM["InvoiceItem"]
        SM["Shipment"]
        SIM["ShipmentItem"]
        RM["Refund"]
        RIM["RefundItem"]
    end
    
    OC --> OR
    IC --> IR
    SC --> ShR
    RC --> RR
    
    OR --> OM
    OR --> OIR
    OR --> DLR
    IR --> IM
    ShR --> SM
    RR --> RM
    
    OIR --> OIM
    IR --> IIM
    ShR --> SIM
    RR --> RIM
```

Sources: [packages/Webkul/Sales/src/Repositories/OrderRepository.php:23-30](), [packages/Webkul/Admin/src/Http/Controllers/Sales/OrderController.php:22-34](), [packages/Webkul/Sales/src/Models/Order.php:16-115]()

## Order Lifecycle Management

Orders in Bagisto follow a defined lifecycle with specific states and transitions. The `OrderRepository` handles state management and business logic for order processing. For details, see [Order Lifecycle and Status Management](#7.1).

### Order State Constants
The order states are defined as constants in the `Order` model:

| State | Constant | File Reference |
|-------|----------|----------------|
| Pending | `STATUS_PENDING` | [packages/Webkul/Sales/src/Models/Order.php:37]() |
| Pending Payment | `STATUS_PENDING_PAYMENT` | [packages/Webkul/Sales/src/Models/Order.php:42]() |
| Processing | `STATUS_PROCESSING` | [packages/Webkul/Sales/src/Models/Order.php:47]() |
| Completed | `STATUS_COMPLETED` | [packages/Webkul/Sales/src/Models/Order.php:52]() |
| Canceled | `STATUS_CANCELED` | [packages/Webkul/Sales/src/Models/Order.php:57]() |
| Closed | `STATUS_CLOSED` | [packages/Webkul/Sales/src/Models/Order.php:62]() |
| Fraud | `STATUS_FRAUD` | [packages/Webkul/Sales/src/Models/Order.php:67]() |

### Order Creation Logic
Orders are created using `createOrderIfNotThenRetry` which handles database transactions, increment ID generation via `OrderSequencer`, and inventory management.

```mermaid
sequenceDiagram
    participant C as OrderController
    participant R as OrderRepository
    participant I as OrderItemRepository
    participant D as DB
    
    C->>R: create($data)
    R->>D: beginTransaction()
    R->>R: generateIncrementId()
    R->>I: manageInventory($orderItem)
    R->>I: manageCustomizableOptions($orderItem)
    R->>D: commit()
    R-->>C: $order
```

Sources: [packages/Webkul/Sales/src/Repositories/OrderRepository.php:45-118](), [packages/Webkul/Sales/src/Repositories/OrderItemRepository.php:79-128]()

## Invoices and Shipments

The system generates financial and fulfillment documents. Each document type has its own repository for handling complex state transitions. For details, see [Invoices and Shipments](#7.2).

### Invoice Processing
Invoices are handled by `InvoiceRepository`. They record the financial transaction and can trigger inventory updates for non-stockable items.
- **Validation**: Checks `haveProductToInvoice()` and `isValidQuantity()` before storage [packages/Webkul/Admin/src/Http/Controllers/Sales/InvoiceController.php:81-91]().
- **Totals**: The `collectTotals()` method calculates taxes, discounts, and grand totals for the invoice [packages/Webkul/Sales/src/Repositories/InvoiceRepository.php:169]().

### Shipment Processing
Shipments are managed via `ShipmentRepository`. They require an inventory source and decrement actual stock levels.
- **Inventory Logic**: `ShipmentItemRepository::updateProductInventory()` is called for each item to reduce stock from the selected `inventory_source_id` [packages/Webkul/Sales/src/Repositories/ShipmentRepository.php:104-120]().
- **Weight**: Total weight is calculated during shipment creation [packages/Webkul/Sales/src/Repositories/ShipmentRepository.php:76]().

Sources: [packages/Webkul/Sales/src/Repositories/InvoiceRepository.php:44-171](), [packages/Webkul/Sales/src/Repositories/ShipmentRepository.php:42-149]()

## Refunds and Transactions

Refunds handle returns and financial adjustments. For details, see [Refunds and Transactions](#7.3).

- **Inventory Restoration**: Unlike shipments, refunds can return quantity to product inventory using `returnQtyToProductInventory()` [packages/Webkul/Sales/src/Repositories/RefundRepository.php:134-145]().
- **Adjustments**: Supports `adjustment_refund` and `adjustment_fee` to modify the final refund amount [packages/Webkul/Sales/src/Repositories/RefundRepository.php:58-61]().
- **Validation**: `getOrderItemsRefundSummary()` ensures refund amounts do not exceed the original transaction [packages/Webkul/Admin/src/Http/Controllers/Sales/RefundController.php:81-108]().

Sources: [packages/Webkul/Sales/src/Repositories/RefundRepository.php:40-165](), [packages/Webkul/Admin/src/Http/Controllers/Sales/RefundController.php:59-115]()

## RMA (Return Merchandise Authorization)

The RMA system allows customers to request returns or exchanges based on configured rules. For details, see [RMA (Return Merchandise Authorization)](#7.5).

- **Status Management**: Tracks requests through various stages (Pending, Received, Resolved).
- **Resolution Types**: Supports Replacement or Refund resolutions.
- **Admin Control**: Admins can set return windows and manage pickup time slots.

## Dashboard and Analytics

The dashboard provides high-level sales metrics, top-performing products, and customer analytics. For details, see [Dashboard and Analytics](#7.4).

- **Sales Metrics**: Tracks total sales, average order value, and tax collected.
- **Product Analytics**: Identifies top-selling products and categories.
- **Customer Insights**: Lists top customers by order count and value.

## Event System Integration

The sales system dispatches several events for extensibility:

| Event Name | File Reference |
|------------|----------------|
| `checkout.order.save.before` | [packages/Webkul/Sales/src/Repositories/OrderRepository.php:52]() |
| `checkout.order.save.after` | [packages/Webkul/Sales/src/Repositories/OrderRepository.php:86]() |
| `sales.order.cancel.before` | [packages/Webkul/Sales/src/Repositories/OrderRepository.php:146]() |
| `sales.invoice.save.before` | [packages/Webkul/Sales/src/Repositories/InvoiceRepository.php:49]() |
| `sales.shipment.save.after` | [packages/Webkul/Sales/src/Repositories/ShipmentRepository.php:139]() |
| `sales.refund.save.after` | [packages/Webkul/Sales/src/Repositories/RefundRepository.php:162]() |

Sources: [packages/Webkul/Sales/src/Repositories/OrderRepository.php:1-191](), [packages/Webkul/Sales/src/Repositories/InvoiceRepository.php:1-171]()

---

