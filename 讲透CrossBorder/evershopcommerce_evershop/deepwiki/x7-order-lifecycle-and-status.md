<!-- source: DeepWiki mcp.deepwiki.com · repo evershopcommerce/evershop · extra page Order Lifecycle and Status · fetched 2026-11-17 -->

# Order Lifecycle and Status

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evershop/src/modules/catalog/graphql/types/Attribute/Attribute.admin.graphql](packages/evershop/src/modules/catalog/graphql/types/Attribute/Attribute.admin.graphql)
- [packages/evershop/src/modules/customer/graphql/types/Customer/Customer.admin.resolvers.js](packages/evershop/src/modules/customer/graphql/types/Customer/Customer.admin.resolvers.js)
- [packages/evershop/src/modules/graphql/services/graphqlMiddleware.js](packages/evershop/src/modules/graphql/services/graphqlMiddleware.js)
- [packages/evershop/src/modules/oms/api/cancelOrder/[context]borderParser[auth].js](packages/evershop/src/modules/oms/api/cancelOrder/[context]borderParser[auth].js)
- [packages/evershop/src/modules/oms/api/cancelOrder/cancelOrder.js](packages/evershop/src/modules/oms/api/cancelOrder/cancelOrder.js)
- [packages/evershop/src/modules/oms/api/cancelOrder/payloadSchema.json](packages/evershop/src/modules/oms/api/cancelOrder/payloadSchema.json)
- [packages/evershop/src/modules/oms/api/cancelOrder/route.json](packages/evershop/src/modules/oms/api/cancelOrder/route.json)
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.graphql](packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.graphql)
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js](packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js)
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js](packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js)
- [packages/evershop/src/modules/oms/graphql/types/Status/Status.graphql](packages/evershop/src/modules/oms/graphql/types/Status/Status.graphql)
- [packages/evershop/src/modules/oms/graphql/types/Status/Status.resolvers.js](packages/evershop/src/modules/oms/graphql/types/Status/Status.resolvers.js)
- [packages/evershop/src/modules/oms/migration/Version-1.0.1.js](packages/evershop/src/modules/oms/migration/Version-1.0.1.js)
- [packages/evershop/src/modules/oms/pages/admin/orderEdit/Activities.jsx](packages/evershop/src/modules/oms/pages/admin/orderEdit/Activities.jsx)
- [packages/evershop/src/modules/oms/pages/admin/orderEdit/Items.jsx](packages/evershop/src/modules/oms/pages/admin/orderEdit/Items.jsx)
- [packages/evershop/src/modules/oms/pages/admin/orderEdit/Payment.jsx](packages/evershop/src/modules/oms/pages/admin/orderEdit/Payment.jsx)
- [packages/evershop/src/modules/oms/pages/admin/orderEdit/TrackingButton.jsx](packages/evershop/src/modules/oms/pages/admin/orderEdit/TrackingButton.jsx)
- [packages/evershop/src/modules/promotion/graphql/types/Coupon/Coupon.admin.resolvers.js](packages/evershop/src/modules/promotion/graphql/types/Coupon/Coupon.admin.resolvers.js)
- [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js](packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js)

</details>



## Purpose and Scope

This document explains the order lifecycle management system in Evershop's OMS (Order Management System) module. It covers the three-tier status tracking system (payment status, shipment status, and overall order status), status transitions triggered by payment webhooks and shipment updates, order activity logging, and order cancellation workflows.

For information about order creation from the checkout flow, see [Checkout Flow and GraphQL API](#4.2.3). For payment method integration details, see [Payment Method Registration](#5.1), [Stripe Integration](#5.2), and [PayPal Integration](#5.3).

---

## Order Status Architecture

Evershop implements a three-tier status system for comprehensive order tracking:

1. **Payment Status** - Tracks payment state (pending, authorized, paid, canceled)
2. **Shipment Status** - Tracks fulfillment state (unshipped, processing, shipped, delivered)
3. **Overall Order Status** - Derived status combining payment and shipment states

Each status type is configured in `oms.order` configuration with properties including display name, badge style, progress indicator, and operational flags.

### Status Configuration Structure

```mermaid
graph TB
    subgraph "Configuration System"
        CONFIG["oms.order config"]
        PAYMENT_CONF["paymentStatus config"]
        SHIPMENT_CONF["shipmentStatus config"]
        STATUS_CONF["status config"]
    end
    
    subgraph "Status Objects"
        PAYMENT_STATUS["PaymentStatus<br/>{name, code, badge,<br/>progress, isDefault,<br/>isCancelable}"]
        SHIPMENT_STATUS["ShipmentStatus<br/>{name, code, badge,<br/>progress, isDefault,<br/>isCancelable}"]
        ORDER_STATUS["Status<br/>{name, code, badge,<br/>progress}"]
    end
    
    subgraph "Database Tables"
        ORDER_TABLE["order table<br/>columns: payment_status,<br/>shipment_status, status"]
        SHIPMENT_TABLE["shipment table<br/>columns: tracking_number,<br/>carrier"]
        PAYMENT_TXN["payment_transaction table<br/>columns: transaction_id,<br/>amount, payment_action"]
    end
    
    CONFIG --> PAYMENT_CONF
    CONFIG --> SHIPMENT_CONF
    CONFIG --> STATUS_CONF
    
    PAYMENT_CONF --> PAYMENT_STATUS
    SHIPMENT_CONF --> SHIPMENT_STATUS
    STATUS_CONF --> ORDER_STATUS
    
    PAYMENT_STATUS --> ORDER_TABLE
    SHIPMENT_STATUS --> ORDER_TABLE
    SHIPMENT_STATUS --> SHIPMENT_TABLE
    PAYMENT_STATUS --> PAYMENT_TXN
    ORDER_STATUS --> ORDER_TABLE
```

**Sources:** [packages/evershop/src/modules/oms/graphql/types/Status/Status.graphql:1-40](), [packages/evershop/src/modules/oms/graphql/types/Status/Status.resolvers.js:1-28](), [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:58-99]()

---

## Payment Status Lifecycle

Payment status tracks the financial state of an order through its lifecycle. Status transitions are primarily driven by payment gateway webhooks.

### Payment Status States

| Status Code | Name | Description | Typical Trigger |
|-------------|------|-------------|-----------------|
| `pending` | Pending | Payment not yet processed | Order creation |
| `authorized` | Authorized | Payment authorized but not captured | Manual capture webhooks |
| `paid` | Paid | Payment completed | Payment success webhooks |
| `canceled` | Canceled | Payment canceled | Payment cancellation |
| `refunded` | Refunded | Payment refunded | Refund processing |

### Payment Status Transition Flow

```mermaid
stateDiagram-v2
    [*] --> pending: "Order created"
    pending --> authorized: "payment_intent.amount_capturable_updated<br/>(manual capture)"
    pending --> paid: "payment_intent.succeeded<br/>(auto capture)"
    pending --> canceled: "payment_intent.canceled"
    authorized --> paid: "Manual capture executed"
    authorized --> canceled: "Authorization expired"
    paid --> refunded: "Refund processed"
    canceled --> [*]
    refunded --> [*]
```

**Sources:** [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:59-139]()

### Payment Status Updates via Webhooks

Payment status updates are triggered by payment gateway webhooks. The Stripe webhook handler demonstrates the pattern:

```mermaid
sequenceDiagram
    participant Stripe as "Stripe Gateway"
    participant Webhook as "stripeWebHook endpoint"
    participant UpdateService as "updatePaymentStatus()"
    participant DB as "PostgreSQL"
    participant ActivityLog as "addOrderActivityLog()"
    participant EventEmitter as "emit('order_placed')"
    
    Stripe->>Webhook: "POST webhook event<br/>(payment_intent.succeeded)"
    Webhook->>Webhook: "Verify signature"
    Webhook->>DB: "startTransaction()"
    Webhook->>DB: "SELECT order WHERE uuid"
    Webhook->>DB: "insertOnUpdate payment_transaction"
    Webhook->>UpdateService: "updatePaymentStatus(order_id, 'paid')"
    UpdateService->>DB: "UPDATE order SET payment_status"
    Webhook->>ActivityLog: "addOrderActivityLog(transaction_id)"
    Webhook->>EventEmitter: "emit('order_placed', order)"
    Webhook->>DB: "commit()"
    Webhook->>Stripe: "200 OK {received: true}"
```

The webhook handler in [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:59-148]() processes three payment intent events:

1. **`payment_intent.succeeded`** - Sets status to `paid`, creates payment transaction, logs activity, emits `order_placed` event
2. **`payment_intent.amount_capturable_updated`** - Sets status to `authorized` for manual capture flows
3. **`payment_intent.canceled`** - Sets status to `canceled`

**Sources:** [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:19-148](), [packages/evershop/src/modules/oms/services/updatePaymentStatus.js]()

---

## Shipment Status Lifecycle

Shipment status tracks the physical fulfillment state of an order from warehouse to customer delivery.

### Shipment Status States

Typical shipment status codes include:

| Status Code | Name | Description | Typical Trigger |
|-------------|------|-------------|-----------------|
| `unshipped` | Not Shipped | Order not yet shipped | Order creation |
| `processing` | Processing | Order being prepared | Warehouse pickup |
| `shipped` | Shipped | Order dispatched | Shipment creation |
| `delivered` | Delivered | Order received by customer | Carrier confirmation |

### Shipment Data Model

```mermaid
erDiagram
    order ||--o| shipment : "has"
    
    order {
        int order_id PK
        varchar shipment_status
        varchar status
    }
    
    shipment {
        int shipment_id PK
        int shipment_order_id FK
        varchar carrier
        varchar tracking_number
        varchar uuid
    }
```

**Sources:** [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:51-57](), [packages/evershop/src/modules/oms/pages/admin/orderEdit/TrackingButton.jsx:5-47]()

### Shipment Creation and Tracking

The system provides APIs for creating and updating shipments:

- **`createShipmentApi`** - Creates a new shipment record with carrier and tracking number
- **`updateShipmentApi`** - Updates existing shipment details
- **Carrier Tracking URLs** - Dynamically generated tracking links based on carrier configuration

The `TrackingButton` component in [packages/evershop/src/modules/oms/pages/admin/orderEdit/TrackingButton.jsx:5-31]() demonstrates carrier integration, replacing `{trackingNumber}` placeholders in carrier tracking URLs.

**Sources:** [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js:17-30](), [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.graphql:1-11]()

---

## Overall Order Status

The overall order status is derived from the combination of payment status and shipment status, providing a high-level view of order state.

### Status Resolution Logic

The `resolveOrderStatus()` function in the migration script demonstrates the resolution pattern:

```mermaid
graph TD
    INPUT["Input: payment_status,<br/>shipment_status"]
    RESOLVE["resolveOrderStatus()"]
    OUTPUT["Output: status code"]
    
    PAID{"payment_status<br/>== 'paid'?"}
    SHIPPED{"shipment_status<br/>== 'shipped'?"}
    DELIVERED{"shipment_status<br/>== 'delivered'?"}
    
    INPUT --> RESOLVE
    RESOLVE --> PAID
    PAID -->|"Yes"| SHIPPED
    PAID -->|"No"| PENDING["'pending'"]
    SHIPPED -->|"Yes"| COMPLETE["'complete'"]
    SHIPPED -->|"No"| DELIVERED
    DELIVERED -->|"Yes"| COMPLETE
    DELIVERED -->|"No"| PROCESSING["'processing'"]
    
    COMPLETE --> OUTPUT
    PROCESSING --> OUTPUT
    PENDING --> OUTPUT
```

**Sources:** [packages/evershop/src/modules/oms/migration/Version-1.0.1.js:1-32]()

### Status Display in UI

The admin order edit page displays all three status types with visual indicators:

```mermaid
graph LR
    subgraph "Order Edit Page Components"
        ITEMS["Items.jsx<br/>Shows shipment status"]
        PAYMENT["Payment.jsx<br/>Shows payment status"]
        ACTIVITIES["Activities.jsx<br/>Shows status history"]
    end
    
    subgraph "Status Resolution"
        STATUS_RESOLVER["Order.resolvers.js"]
        GET_CONFIG["getConfig('oms.order.*')"]
    end
    
    subgraph "Status Objects"
        STATUS_OBJ["{name, code,<br/>badge, progress}"]
        CIRCLE["Circle component<br/>badge variant"]
    end
    
    ITEMS --> STATUS_RESOLVER
    PAYMENT --> STATUS_RESOLVER
    STATUS_RESOLVER --> GET_CONFIG
    GET_CONFIG --> STATUS_OBJ
    STATUS_OBJ --> CIRCLE
```

The `Payment.jsx` component in [packages/evershop/src/modules/oms/pages/admin/orderEdit/Payment.jsx:13-41]() displays payment status with a colored `Circle` badge component, using the `badge` property from the status object (e.g., "success", "warning", "danger").

The `Items.jsx` component in [packages/evershop/src/modules/oms/pages/admin/orderEdit/Items.jsx:11-22]() displays shipment status similarly.

**Sources:** [packages/evershop/src/modules/oms/pages/admin/orderEdit/Payment.jsx:13-41](), [packages/evershop/src/modules/oms/pages/admin/orderEdit/Items.jsx:11-22](), [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:58-99]()

---

## Order Activities and Audit Trail

The order activity system maintains a complete audit trail of all order status changes, payment events, and administrative actions.

### Activity Data Structure

```mermaid
erDiagram
    order ||--o{ order_activity : "has"
    
    order {
        int order_id PK
    }
    
    order_activity {
        int order_activity_id PK
        int order_activity_order_id FK
        text comment
        int customer_notified
        timestamp created_at
    }
```

### Activity Creation Pattern

Activities are created through the `addOrderActivityLog()` service function, which is called during:

- **Payment status changes** - e.g., "Customer paid by using Stripe. Transaction ID: pi_xxx"
- **Shipment creation** - e.g., "Shipment created with tracking number xxx"
- **Order cancellation** - e.g., "Order canceled: [reason]"
- **Manual admin actions** - Any administrative updates to the order

Example from Stripe webhook in [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:84-89]():

```
await addOrderActivityLog(
  order.order_id,
  `Customer paid by using Stripe. Transaction ID: ${paymentIntent.id}`,
  false,  // customer_notified flag
  connection
);
```

### Activity Display

The `Activities` component groups activities by date and displays them in reverse chronological order:

```mermaid
graph TD
    QUERY["GraphQL Query<br/>order.activities"]
    FETCH["Fetch activities<br/>ORDER BY order_activity_id DESC"]
    GROUP["Group by date<br/>DateTime.fromSQL().startOf('day')"]
    DISPLAY["Display grouped list<br/>with timestamps"]
    
    QUERY --> FETCH
    FETCH --> GROUP
    GROUP --> DISPLAY
```

**Sources:** [packages/evershop/src/modules/oms/pages/admin/orderEdit/Activities.jsx:7-73](), [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:42-50](), [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:84-89]()

---

## Order Cancellation

The order cancellation system provides an API for administratively canceling orders with reason tracking.

### Cancellation API Flow

```mermaid
sequenceDiagram
    participant Admin as "Admin User"
    participant API as "POST /orders/:id/cancel"
    participant Service as "cancelOrder()"
    participant DB as "PostgreSQL"
    participant ActivityLog as "addOrderActivityLog()"
    
    Admin->>API: "POST {reason: 'Customer request'}"
    API->>API: "Validate payload schema"
    API->>Service: "cancelOrder(orderId, reason)"
    Service->>DB: "UPDATE order SET status"
    Service->>DB: "UPDATE order SET payment_status"
    Service->>ActivityLog: "Log cancellation with reason"
    ActivityLog->>DB: "INSERT order_activity"
    Service->>API: "Success"
    API->>Admin: "200 OK {data: {}}"
```

### Cancellation Endpoint

The cancellation API is defined in [packages/evershop/src/modules/oms/api/cancelOrder/route.json:1-6]():

- **Method:** POST
- **Path:** `/orders/:id/cancel`
- **Access:** private (admin only)
- **Payload:** `{reason: string}` (required)

The handler in [packages/evershop/src/modules/oms/api/cancelOrder/cancelOrder.js:4-21]() validates the reason parameter and delegates to the `cancelOrder()` service function.

### Cancellation Status Transitions

When an order is canceled:

1. **Payment status** may transition to `canceled` (if payment was pending or authorized)
2. **Shipment status** remains unchanged (orders cannot be canceled after shipping)
3. **Overall order status** transitions to `canceled`
4. **Activity log** records the cancellation reason and timestamp

**Sources:** [packages/evershop/src/modules/oms/api/cancelOrder/cancelOrder.js:1-21](), [packages/evershop/src/modules/oms/api/cancelOrder/route.json:1-6](), [packages/evershop/src/modules/oms/api/cancelOrder/payloadSchema.json:1-15]()

---

## GraphQL Status Queries

The GraphQL API exposes status information through multiple query types:

### Status List Queries

```graphql
query StatusQueries {
  # Get all payment statuses
  paymentStatusList {
    name
    code
    badge
    progress
    isDefault
    isCancelable
  }
  
  # Get all shipment statuses
  shipmentStatusList {
    name
    code
    badge
    progress
    isDefault
    isCancelable
  }
  
  # Get all overall order statuses
  statusList {
    name
    code
    badge
    progress
  }
}
```

### Order Status Fields

```graphql
query OrderWithStatus($uuid: String!) {
  order(uuid: $uuid) {
    orderId
    uuid
    
    # Payment status object
    paymentStatus {
      name
      code
      badge
      progress
    }
    
    # Shipment status object
    shipmentStatus {
      name
      code
      badge
      progress
    }
    
    # Overall order status object
    status {
      name
      code
      badge
      progress
    }
    
    # Related entities
    shipment {
      carrier
      trackingNumber
    }
    
    activities {
      comment
      customerNotified
      createdAt {
        value
        date
        time
      }
    }
  }
}
```

The status resolvers in [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:58-99]() fetch status configuration using `getConfig('oms.order.*')` and merge it with the status code from the database.

**Sources:** [packages/evershop/src/modules/oms/graphql/types/Status/Status.graphql:1-40](), [packages/evershop/src/modules/oms/graphql/types/Status/Status.resolvers.js:1-28](), [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:58-99]()

---

## Integration with Payment Gateways

Payment gateway integrations must implement webhook handlers that update order payment status appropriately.

### Required Webhook Events

Payment integrations should handle:

| Event | Action | Status Transition |
|-------|--------|-------------------|
| Payment success | Create transaction, update status to `paid` | `pending` → `paid` |
| Authorization | Create transaction, update status to `authorized` | `pending` → `authorized` |
| Capture | Update status to `paid` | `authorized` → `paid` |
| Cancellation | Update status to `canceled` | `pending/authorized` → `canceled` |
| Refund | Create refund transaction, update status | `paid` → `refunded` |

### Webhook Implementation Pattern

```mermaid
graph TB
    WEBHOOK["Webhook Handler<br/>[bodyJson]webhook.js"]
    VERIFY["Verify webhook signature"]
    TRANSACTION["START TRANSACTION"]
    LOAD_ORDER["SELECT order WHERE uuid"]
    CHECK_TXN["SELECT payment_transaction<br/>WHERE transaction_id"]
    UPDATE_STATUS["updatePaymentStatus()"]
    INSERT_TXN["insertOnUpdate payment_transaction"]
    ADD_LOG["addOrderActivityLog()"]
    EMIT_EVENT["emit('order_placed')"]
    COMMIT["COMMIT TRANSACTION"]
    
    WEBHOOK --> VERIFY
    VERIFY --> TRANSACTION
    TRANSACTION --> LOAD_ORDER
    LOAD_ORDER --> CHECK_TXN
    CHECK_TXN -->|"New transaction"| INSERT_TXN
    CHECK_TXN -->|"Existing transaction"| COMMIT
    INSERT_TXN --> UPDATE_STATUS
    UPDATE_STATUS --> ADD_LOG
    ADD_LOG --> EMIT_EVENT
    EMIT_EVENT --> COMMIT
```

The Stripe webhook handler in [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:19-148]() demonstrates this pattern with proper transaction handling, duplicate detection, and event emission.

**Sources:** [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:19-148]()

---

## Summary

The Evershop order lifecycle system provides comprehensive tracking through three independent status dimensions:

1. **Payment Status** - Tracks financial state, updated primarily via payment gateway webhooks
2. **Shipment Status** - Tracks fulfillment state, updated via shipment creation/update APIs
3. **Overall Order Status** - Derived status combining payment and shipment information

All status changes are logged in the order activity table, creating a complete audit trail. The configuration-based status system allows customization of status definitions, display properties, and operational flags without code changes.

**Sources:** [packages/evershop/src/modules/oms/graphql/types/Status/Status.graphql:1-40](), [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:1-136](), [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:1-148]()

---

