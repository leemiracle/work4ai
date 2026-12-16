<!-- source: DeepWiki mcp.deepwiki.com · repo evershopcommerce/evershop · extra page Order GraphQL API · fetched 2026-11-17 -->

# Order GraphQL API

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



This document describes the GraphQL API for order management in Evershop, including queries, resolvers, and admin-specific extensions. The Order GraphQL API provides read access to order data, including order details, items, addresses, shipment information, and activity logs.

## Overview

The Order GraphQL API is the primary interface for querying order data in Evershop. It exposes order information through a structured GraphQL schema with resolvers that fetch data from the PostgreSQL database. The API includes:

- Public queries for fetching individual orders
- Admin-only queries for order collections and management URLs
- Status queries for payment, shipment, and order statuses
- Field resolvers for nested data (items, addresses, activities, shipments)

The GraphQL API is read-only for orders. Order creation happens through the checkout flow (see page 4.2.3), and order modifications (cancellation, shipments) use REST endpoints (see page 4.3.1).

**GraphQL API Request Flow**

```mermaid
flowchart LR
    Client["Client (Browser/Admin)"] --> Middleware["graphqlMiddleware"]
    Middleware --> Parse["parse(query)"]
    Parse --> Validate["validateSchema"]
    Validate --> Execute["execute()"]
    Execute --> Resolvers["Query/Field Resolvers"]
    Resolvers --> QueryBuilder["@evershop/postgres-query-builder"]
    QueryBuilder --> Database[("PostgreSQL")]
    Database --> Resolvers
    Resolvers --> Response["JSON Response"]
    Response --> Client
```

Sources:
- [packages/evershop/src/modules/graphql/services/graphqlMiddleware.js:1-41]()
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:1-136]()

## GraphQL Schema Types

The Order GraphQL API defines several types that structure order data:

**Core Order Types**

```mermaid
graph TB
    subgraph "Query Root"
        QueryOrder["Query.order(uuid)"]
        QueryOrders["Query.orders(filters)"]
        QueryStatusList["Query.statusList()"]
        QueryPaymentStatusList["Query.paymentStatusList()"]
        QueryShipmentStatusList["Query.shipmentStatusList()"]
    end
    
    subgraph "Order Type"
        Order["Order"]
        OrderFields["orderId, uuid, orderNumber<br/>status, paymentStatus, shipmentStatus<br/>grandTotal, subTotal, currency<br/>customerEmail, customerFullName"]
    end
    
    subgraph "Related Types"
        OrderItem["OrderItem[]<br/>productName, qty, finalPrice"]
        OrderAddress["OrderAddress<br/>fullName, country, city"]
        Activity["Activity[]<br/>comment, customerNotified"]
        Shipment["Shipment<br/>carrier, trackingNumber"]
        Status["Status<br/>name, code, badge, progress"]
    end
    
    QueryOrder --> Order
    QueryOrders --> OrderCollection["OrderCollection"]
    OrderCollection --> Order
    QueryStatusList --> Status
    QueryPaymentStatusList --> Status
    QueryShipmentStatusList --> Status
    
    Order --> OrderFields
    Order --> OrderItem
    Order --> OrderAddress
    Order --> Activity
    Order --> Shipment
    Order --> Status
```

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.graphql]()
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.graphql:1-15]()
- [packages/evershop/src/modules/oms/graphql/types/Status/Status.graphql:1-39]()

### Order Type

The `Order` type extends the `ShoppingCart` interface and represents a placed order with all its details:

| Field | Type | Description |
|-------|------|-------------|
| `orderId` | `ID!` | Internal order ID |
| `uuid` | `String!` | Public order UUID |
| `orderNumber` | `String!` | Human-readable order number |
| `status` | `Status` | Overall order status |
| `paymentStatus` | `PaymentStatus` | Payment-specific status |
| `shipmentStatus` | `ShipmentStatus` | Shipment-specific status |
| `items` | `[OrderItem]` | Order line items |
| `shippingAddress` | `OrderAddress` | Shipping address |
| `billingAddress` | `OrderAddress` | Billing address |
| `activities` | `[Activity]` | Order activity logs |
| `shipment` | `Shipment` | Shipment information |
| `grandTotal` | `Price!` | Total order amount |
| `subTotal` | `Price!` | Subtotal before tax/shipping |
| `currency` | `String!` | Order currency code |

Admin-specific fields (see [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.graphql:1-7]()):

| Field | Type | Description |
|-------|------|-------------|
| `editUrl` | `String!` | URL to order edit page |
| `createShipmentApi` | `String!` | API endpoint for shipment creation |
| `cancelApi` | `String!` | API endpoint for order cancellation |
| `customerUrl` | `String` | URL to customer edit page |

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.graphql]()
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.graphql:1-11]()

### OrderItem Type

The `OrderItem` type represents a single line item in an order:

| Field | Type | Description |
|-------|------|-------------|
| `orderItemId` | `ID!` | Line item ID |
| `productId` | `ID!` | Product ID |
| `productSku` | `String!` | Product SKU |
| `productName` | `String` | Product name |
| `productUrl` | `String` | Link to product edit page (admin) |
| `qty` | `Int!` | Quantity ordered |
| `productPrice` | `Price!` | Unit price |
| `finalPrice` | `Price!` | Final unit price after discounts |
| `discountAmount` | `Price!` | Per-item discount |
| `lineTotal` | `Price!` | Line total excluding tax |
| `lineTotalInclTax` | `Price!` | Line total including tax |
| `variantOptions` | `[VariantOption]` | Product variant selections |

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.graphql]()
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:110-134]()

### Status Types

Three status types provide status information with display metadata:

**Status (Order Status)**
```graphql
type Status {
  name: String
  code: String
  badge: String      # Color badge: success, warning, danger, default
  progress: String   # Progress state: complete, incomplete
}
```

**PaymentStatus**
```graphql
type PaymentStatus {
  name: String
  code: String
  badge: String
  progress: String
  isDefault: Boolean
  isCancelable: Boolean
}
```

**ShipmentStatus**
```graphql
type ShipmentStatus {
  name: String
  code: String
  badge: String
  progress: String
  isDefault: Boolean
  isCancelable: Boolean
}
```

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Status/Status.graphql:1-33]()

## Queries

The Order GraphQL API provides several root queries for fetching order data:

### Query.order

Fetches a single order by UUID. Available to both public users (with order access) and admin users.

**Schema:**
```graphql
order(uuid: String!): Order
```

**Example Query:**
```graphql
query {
  order(uuid: "550e8400-e29b-41d4-a716-446655440000") {
    orderId
    orderNumber
    status {
      name
      code
      badge
    }
    paymentStatus {
      name
      code
    }
    grandTotal {
      value
      text
    }
    items {
      productName
      qty
      finalPrice {
        value
        text
      }
    }
  }
}
```

**Resolver Implementation:**

The `Query.order` resolver uses `getOrdersBaseQuery()` to build a base query and filters by UUID:

```
Query.order: async (_, { uuid }, { pool }) => {
  const query = getOrdersBaseQuery();
  query.where('uuid', '=', uuid);
  const order = await query.load(pool);
  return order ? camelCase(order) : null;
}
```

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:8-18]()
- [packages/evershop/src/modules/oms/services/getOrdersBaseQuery.js]()

### Query.orders (Admin Only)

Fetches a collection of orders with filtering. This query is admin-only and returns an `OrderCollection` with pagination.

**Schema:**
```graphql
orders(filters: [FilterInput]): OrderCollection
```

**Example Query:**
```graphql
query {
  orders(filters: [
    {key: "order_number", operation: "like", value: "%10001%"}
  ]) {
    items {
      orderId
      orderNumber
      customerEmail
      grandTotal {
        value
        text
      }
      status {
        name
        badge
      }
      editUrl
    }
    total
    currentPage
  }
}
```

**Resolver Implementation:**

The `Query.orders` resolver uses the `OrderCollection` service to handle filtering and pagination:

```
Query.orders: async (_, { filters = [] }) => {
  const query = getOrdersBaseQuery();
  const root = new OrderCollection(query);
  await root.init(filters);
  return root;
}
```

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js:7-13]()
- [packages/evershop/src/modules/oms/services/OrderCollection.js]()

### Status List Queries

Three queries provide lists of available statuses with their configurations:

**Query.statusList**
```graphql
statusList: [Status]
```

Returns all order status configurations (new, processing, completed, canceled, closed).

**Query.paymentStatusList**
```graphql
paymentStatusList: [PaymentStatus]
```

Returns all payment status configurations (pending, paid, canceled).

**Query.shipmentStatusList**
```graphql
shipmentStatusList: [ShipmentStatus]
```

Returns all shipment status configurations (pending, processing, shipped, delivered, canceled).

**Example Query:**
```graphql
query {
  statusList {
    code
    name
    badge
    progress
  }
  paymentStatusList {
    code
    name
    badge
    isDefault
    isCancelable
  }
  shipmentStatusList {
    code
    name
    badge
    isDefault
    isCancelable
  }
}
```

**Resolver Implementation:**

Status list resolvers fetch configurations from `getConfig()`:

```
Query.statusList: () => {
  const statusList = getConfig('oms.order.status', {});
  return Object.keys(statusList).map((key) => ({
    ...statusList[key],
    code: key
  }));
}
```

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Status/Status.graphql:35-39]()
- [packages/evershop/src/modules/oms/graphql/types/Status/Status.resolvers.js:3-27]()

## Field Resolvers

The Order API uses field resolvers to fetch nested data and compute derived fields. These resolvers are executed when specific fields are requested in a query.

**Order Field Resolver Flow**

```mermaid
flowchart LR
    OrderQuery["order(uuid)"] --> OrderResolver["Query.order"]
    OrderResolver --> OrderData["Order base data"]
    OrderData --> FieldResolvers["Field Resolvers"]
    
    subgraph "Field Resolution"
        FieldResolvers --> Items["Order.items"]
        FieldResolvers --> ShipAddr["Order.shippingAddress"]
        FieldResolvers --> BillAddr["Order.billingAddress"]
        FieldResolvers --> Activities["Order.activities"]
        FieldResolvers --> ShipmentField["Order.shipment"]
        FieldResolvers --> StatusFields["Order.status<br/>Order.paymentStatus<br/>Order.shipmentStatus"]
    end
    
    Items --> ItemQuery["SELECT * FROM order_item"]
    ShipAddr --> AddrQuery1["SELECT * FROM order_address"]
    BillAddr --> AddrQuery2["SELECT * FROM order_address"]
    Activities --> ActQuery["SELECT * FROM order_activity"]
    ShipmentField --> ShipQuery["SELECT * FROM shipment"]
    StatusFields --> ConfigLookup["getConfig('oms.order.status')"]
```

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:20-99]()

### Order.items

Fetches all order items for the order:

```
items: async ({ orderId }, _, { pool }) => {
  const items = await select()
    .from('order_item')
    .where('order_item_order_id', '=', orderId)
    .execute(pool);
  return items.map((item) => camelCase(item));
}
```

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:21-27]()

### Order.shippingAddress and Order.billingAddress

Fetch shipping and billing addresses from the `order_address` table:

```
shippingAddress: async ({ shippingAddressId }, _, { pool }) => {
  const address = await select()
    .from('order_address')
    .where('order_address_id', '=', shippingAddressId)
    .load(pool);
  return address ? camelCase(address) : null;
}
```

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:28-40]()

### Order.activities

Fetches order activity logs sorted by most recent first:

```
activities: async ({ orderId }, _, { pool }) => {
  const query = select().from('order_activity');
  query.where('order_activity_order_id', '=', orderId);
  query.orderBy('order_activity_id', 'DESC');
  const activities = await query.execute(pool);
  return activities
    ? activities.map((activity) => camelCase(activity))
    : null;
}
```

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:42-50]()

### Order.shipment

Fetches shipment data if it exists:

```
shipment: async ({ orderId, uuid }, _, { pool }) => {
  const shipment = await select()
    .from('shipment')
    .where('shipment_order_id', '=', orderId)
    .load(pool);
  return shipment ? { ...camelCase(shipment), orderUuid: uuid } : null;
}
```

The `orderUuid` is added to enable the admin resolver to build the `updateShipmentApi` URL.

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:51-57]()

### Order.shipmentStatus, Order.paymentStatus, Order.status

These resolvers transform status codes into status objects with display metadata:

```
shipmentStatus: ({ shipmentStatus }) => {
  const statusList = getConfig('oms.order.shipmentStatus', {});
  const status = statusList[shipmentStatus] || {
    name: 'Unknown',
    code: shipmentStatus,
    badge: 'default',
    progress: 'incomplete'
  };

  return {
    ...status,
    code: shipmentStatus
  };
}
```

The status configuration is loaded from `config/default.json` and includes:
- `name`: Display name
- `badge`: Color variant (success, warning, danger, default)
- `progress`: Progress state (complete, incomplete)
- `isDefault`: Whether this is the default status
- `isCancelable`: Whether orders with this status can be canceled

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:58-99]()

### OrderItem.productUrl

Admin resolver that generates a link to the product edit page:

```
productUrl: async ({ productId }, _, { pool }) => {
  const product = await select()
    .from('product')
    .where('product_id', '=', productId)
    .load(pool);
  return product ? buildUrl('productEdit', { id: product.uuid }) : null;
}
```

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:111-117]()

### OrderItem.variantOptions

Parses the JSON-encoded variant options:

```
variantOptions: ({ variantOptions }) => {
  try {
    return JSON.parse(variantOptions || '[]').map((option) => ({
      ...camelCase(option),
      attributeId: parseInt(option.attribute_id, 10),
      optionId: parseInt(option.option_id, 10)
    }));
  } catch (error) {
    return [];
  }
}
```

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:124-134]()

### Customer.orders

Resolver for fetching orders belonging to a customer:

```
Customer: {
  orders: async ({ customerId }, _, { pool }) => {
    const orders = await select()
      .from('order')
      .where('order.customer_id', '=', customerId)
      .execute(pool);
    return orders.map((row) => camelCase(row));
  }
}
```

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:101-109]()

## Admin Extensions

The admin module extends the Order GraphQL schema with additional fields and resolvers for administrative operations. These extensions provide URLs for editing, creating shipments, and canceling orders.

**Admin-Specific Resolvers**

```mermaid
graph TB
    AdminQuery["Admin Client"] --> OrderQuery["order(uuid)"]
    OrderQuery --> BaseResolver["Order.resolvers.js"]
    BaseResolver --> AdminResolver["Order.admin.resolvers.js"]
    
    subgraph "Admin Field Resolvers"
        AdminResolver --> EditUrl["Order.editUrl"]
        AdminResolver --> ShipmentApi["Order.createShipmentApi"]
        AdminResolver --> CancelApi["Order.cancelApi"]
        AdminResolver --> CustomerUrl["Order.customerUrl"]
        AdminResolver --> ProductUrl["OrderItem.productUrl"]
        AdminResolver --> UpdateShipmentApi["Shipment.updateShipmentApi"]
    end
    
    EditUrl --> BuildUrl1["buildUrl('orderEdit')"]
    ShipmentApi --> BuildUrl2["buildUrl('createShipment')"]
    CancelApi --> BuildUrl3["buildUrl('cancelOrder')"]
    CustomerUrl --> CustomerLookup["SELECT * FROM customer"]
    ProductUrl --> ProductLookup["SELECT * FROM product"]
    UpdateShipmentApi --> BuildUrl4["buildUrl('updateShipment')"]
```

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js:1-31]()

### Order.editUrl

Generates the URL for editing an order in the admin panel:

```
editUrl: ({ uuid }) => buildUrl('orderEdit', { id: uuid })
```

Returns a URL like `/admin/orders/550e8400-e29b-41d4-a716-446655440000`.

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js:16]()

### Order.createShipmentApi

Generates the API endpoint URL for creating a shipment:

```
createShipmentApi: ({ uuid }) => buildUrl('createShipment', { id: uuid })
```

Returns a URL like `/api/orders/550e8400-e29b-41d4-a716-446655440000/shipment`.

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js:17]()

### Order.cancelApi

Generates the API endpoint URL for canceling an order:

```
cancelApi: ({ uuid }) => buildUrl('cancelOrder', { id: uuid })
```

Returns a URL like `/api/orders/550e8400-e29b-41d4-a716-446655440000/cancel`.

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js:18]()

### Order.customerUrl

Generates the URL to the customer edit page if the order has an associated customer:

```
customerUrl: async ({ customerId }, _, { pool }) => {
  const customer = await select()
    .from('customer')
    .where('customer_id', '=', customerId)
    .load(pool);
  return customer ? buildUrl('customerEdit', { id: customer.uuid }) : null;
}
```

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js:19-25]()

### Shipment.updateShipmentApi

Generates the API endpoint URL for updating a shipment:

```
updateShipmentApi: ({ orderUuid, uuid }) =>
  buildUrl('updateShipment', { order_id: orderUuid, shipment_id: uuid })
```

Returns a URL like `/api/orders/550e8400.../shipment/660e8400...`.

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js:28-30]()

## Order Operations

### Order Creation

Orders are created from carts through the `createOrder` service:

```mermaid
flowchart TD
    Cart["Shopping Cart"] --> Validate["Validate Cart"]
    Validate --> SaveOrder["Save Order"]
    SaveOrder --> SaveItems["Save Order Items"]
    SaveItems --> SaveActivity["Create Activity Log"]
    SaveActivity --> DisableCart["Disable Cart"]
    
    subgraph "Order Creation Flow"
        Validate
        SaveOrder
        SaveItems
        SaveActivity
        DisableCart
    end
```

The service:
1. Validates the cart (items, shipping address, shipping method)
2. Creates the order record with initial payment and shipment statuses
3. Saves order items from cart items
4. Creates an initial activity log entry
5. Disables the cart to prevent further modifications

Sources:
- [packages/evershop/src/modules/checkout/services/orderCreator.js]()

### Order Cancellation

Order cancellation is handled by the `cancelOrder` service:

```mermaid
flowchart TD
    Request["Cancel Request"] --> Validate["Validate Cancellability"]
    Validate --> UpdatePayment["Update Payment Status"]
    UpdatePayment --> UpdateShipment["Update Shipment Status"]
    UpdateShipment --> ReStock["Restock Products"]
    ReStock --> LogActivity["Log Cancellation"]
    
    subgraph "Cancellation Flow"
        Validate
        UpdatePayment
        UpdateShipment
        ReStock
        LogActivity
    end
```

An order is cancelable only if both its payment status and shipment status are configured to allow cancellation.

Sources:
- [packages/evershop/src/modules/oms/services/cancelOrder.js]()
- [packages/evershop/src/modules/oms/pages/admin/orderEdit/CancelButton.jsx]()

### Status Management

The system provides three services for status management:

1. **updateOrderStatus**: Updates the overall order status based on payment and shipment statuses
2. **updatePaymentStatus**: Updates the payment status and triggers order status update
3. **updateShipmentStatus**: Updates the shipment status and triggers order status update

These services ensure that status changes are properly tracked and order status is always consistent with payment and shipment status.

Sources:
- [packages/evershop/src/modules/oms/services/updateOrderStatus.js]()
- [packages/evershop/src/modules/oms/services/updatePaymentStatus.js]()
- [packages/evershop/src/modules/oms/services/updateShipmentStatus.js]()
- [packages/evershop/src/modules/oms/bootstrap.js:361-387]()

## Order Activities

The system tracks all significant events in an order's lifecycle through the `order_activity` table. Each activity includes:

- A comment describing the action
- A flag indicating whether the customer was notified
- Timestamp information

Activities are displayed in the admin interface grouped by date:

```mermaid
flowchart TD
    subgraph "Activities Display"
        GroupByDate["Group by Date"]
        SortByTime["Sort by Time"]
        Display["Display with Notification Status"]
    end
    
    OrderEvent["Order Event"] --> CreateActivity["Create Activity Record"]
    CreateActivity --> ActivityTable["order_activity Table"]
    ActivityTable --> GroupByDate
    GroupByDate --> SortByTime
    SortByTime --> Display
```

Sources:
- [packages/evershop/src/modules/oms/pages/admin/orderEdit/Activities.jsx]()
- [packages/evershop/src/modules/checkout/migration/Version-1.0.0.js:154-171]()

## Configuration

The Order Management System is highly configurable through the `oms` configuration section:

### Status Configuration

```javascript
// Default order configuration example
const defaultOrderConfig = {
  order: {
    shipmentStatus: {
      pending: {
        name: 'Pending',
        badge: 'default',
        progress: 'incomplete',
        isDefault: true
      },
      // ... more statuses
    },
    paymentStatus: {
      pending: {
        name: 'Pending',
        badge: 'default',
        progress: 'incomplete',
        isDefault: true,
        isCancelable: true
      },
      // ... more statuses
    },
    status: {
      new: {
        name: 'New',
        badge: 'default',
        progress: 'incomplete',
        isDefault: true,
        next: ['processing', 'canceled']
      },
      // ... more statuses
    },
    psoMapping: {
      'pending:pending': 'new',
      // ... more mappings
    }
  }
};
```

Sources:
- [packages/evershop/src/modules/oms/bootstrap.js:14-348]()

## Conclusion

The Order API in EverShop provides a comprehensive set of tools for managing orders throughout their lifecycle. It offers both GraphQL and REST interfaces for different operations, a sophisticated status management system, and detailed activity tracking for audit purposes. The system is highly configurable and designed to handle the complexities of e-commerce order processing.

---

