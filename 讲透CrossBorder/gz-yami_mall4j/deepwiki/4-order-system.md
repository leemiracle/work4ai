<!-- source: DeepWiki mcp.deepwiki.com · repo gz-yami/mall4j · page 4 Order System · fetched 2026-11-17 -->

# Order System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/AdminLoginController.java](yami-shop-admin/src/main/java/com/yami/shop/admin/controller/AdminLoginController.java)
- [yami-shop-admin/src/main/java/com/yami/shop/admin/task/OrderTask.java](yami-shop-admin/src/main/java/com/yami/shop/admin/task/OrderTask.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/CategoryController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/CategoryController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/IndexImgController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/IndexImgController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/NoticeController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/NoticeController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/ShopCartController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/ShopCartController.java)
- [yami-shop-bean/src/main/java/com/yami/shop/bean/app/dto/NoticeDto.java](yami-shop-bean/src/main/java/com/yami/shop/bean/app/dto/NoticeDto.java)
- [yami-shop-common/src/main/java/com/yami/shop/common/util/PageAdapter.java](yami-shop-common/src/main/java/com/yami/shop/common/util/PageAdapter.java)
- [yami-shop-service/src/main/java/com/yami/shop/dao/OrderMapper.java](yami-shop-service/src/main/java/com/yami/shop/dao/OrderMapper.java)
- [yami-shop-service/src/main/java/com/yami/shop/dao/ProdPropMapper.java](yami-shop-service/src/main/java/com/yami/shop/dao/ProdPropMapper.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/CategoryServiceImpl.java](yami-shop-service/src/main/java/com/yami/shop/service/impl/CategoryServiceImpl.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/ProductServiceImpl.java](yami-shop-service/src/main/java/com/yami/shop/service/impl/ProductServiceImpl.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/ShopDetailServiceImpl.java](yami-shop-service/src/main/java/com/yami/shop/service/impl/ShopDetailServiceImpl.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/TransportServiceImpl.java](yami-shop-service/src/main/java/com/yami/shop/service/impl/TransportServiceImpl.java)
- [yami-shop-service/src/main/resources/mapper/OrderMapper.xml](yami-shop-service/src/main/resources/mapper/OrderMapper.xml)
- [yami-shop-service/src/main/resources/mapper/ProdPropMapper.xml](yami-shop-service/src/main/resources/mapper/ProdPropMapper.xml)

</details>



## Purpose and Scope

This document describes the Order System of the Mall4j e-commerce platform, which manages the complete order lifecycle from shopping cart to fulfillment. The Order System handles shopping cart operations, order creation, payment processing, order status management, shipping, and order completion. For information about payment processing specifically, see [Payment System](#6).

## Overview

The Order System is a core component of the Mall4j platform that manages the entire customer purchasing workflow. It tracks items added to shopping carts, handles checkout processes, maintains order statuses, and supports order management for both customers and administrators.

```mermaid
flowchart TD
    subgraph "Order System Components"
        SC["Shopping Cart"]
        OP["Order Processing"]
        OS["Order Status Management"]
        OM["Order Management"]
        ST["Scheduled Tasks"]
    end
    
    SC -->|"Checkout"| OP
    OP -->|"Create Order"| OS
    OS -->|"Status Updates"| OM
    ST -->|"Auto Cancel/Confirm"| OS
    
    subgraph "Related Systems"
        PS["Product System"]
        US["User System"]
        PS["Payment System"]
        SS["Shipping System"]
    end
    
    SC -.->|"Product Info"| PS
    OP -.->|"User Info"| US
    OP -.->|"Payment Processing"| PS
    OS -.->|"Shipping Calculation"| SS
```

Sources: 
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/ShopCartController.java]()
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java]()
- [yami-shop-admin/src/main/java/com/yami/shop/admin/task/OrderTask.java]()

## Order Lifecycle

The Order System manages orders through a defined status flow that tracks the progression from cart to fulfillment.

### Order Status Flow Diagram

```mermaid
stateDiagram-v2
    [*] --> "Shopping Cart": Add Products
    
    "Shopping Cart" --> "1: UNPAY": Checkout
    
    "1: UNPAY" --> "2: PAYED": Payment Confirmed
    "1: UNPAY" --> "6: CLOSE": Cancel Order/Auto-cancel (30min)
    
    "2: PAYED" --> "3: CONSIGNMENT": Order Shipped
    
    "3: CONSIGNMENT" --> "4: CONFIRM/5: SUCCESS": Customer Confirms/Auto-confirm (15 days)
    
    "4: CONFIRM/5: SUCCESS" --> [*]
    "6: CLOSE" --> [*]
```

Sources:
- [yami-shop-service/src/main/resources/mapper/OrderMapper.xml:169-336]()
- [yami-shop-admin/src/main/java/com/yami/shop/admin/task/OrderTask.java:49-88]()
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:130-152]()

### Order Status Definition

| Status Code | Status Name | Description |
|-------------|-------------|-------------|
| 1 | UNPAY | Order created but not yet paid |
| 2 | PAYED | Order paid, awaiting shipment |
| 3 | CONSIGNMENT | Order shipped, awaiting receipt |
| 4 | CONFIRM | Order received, awaiting evaluation |
| 5 | SUCCESS | Order completed successfully |
| 6 | CLOSE | Order cancelled or closed |

Sources:
- [yami-shop-service/src/main/resources/mapper/OrderMapper.xml:323-331]()
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:119]()

## Shopping Cart System

The Shopping Cart (Basket) is the entry point to the Order System, allowing users to collect products before checkout.

### Shopping Cart Architecture

```mermaid
classDiagram
    class ShopCartController {
        +info(basketIdShopCartParamMap)
        +deleteItem(basketIds)
        +deleteAll()
        +changeItem(param)
        +prodCount()
        +expiryProdList()
        +cleanExpiryProdList()
        +getTotalPay(basketIds)
    }
    
    class BasketService {
        +getShopCartItems(userId)
        +updateBasketByShopCartParam(userId, params)
        +deleteShopCartItemsByBasketIds(userId, basketIds)
        +deleteAllShopCartItems(userId)
        +addShopCartItem(param, userId)
        +getShopCarts(shopCartItems)
    }
    
    class Basket {
        +basketId: Long
        +userId: String
        +prodId: Long
        +skuId: Long
        +shopId: Long
        +basketCount: Integer
        +createTime: Date
    }
    
    ShopCartController --> BasketService: uses
    BasketService --> Basket: manages
```

Sources:
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/ShopCartController.java:45-250]()

### Shopping Cart Operations

The Shopping Cart system supports the following operations:

1. **Add/Update Items**: Add new products or modify quantities of existing products in the cart
2. **Remove Items**: Delete specific items or clear the entire cart
3. **View Cart**: Retrieve cart contents and calculated totals
4. **Calculate Totals**: Compute cart totals including discounts
5. **Handle Expiry**: Manage expired or invalid items in the cart

Key validations performed during cart operations:
- Product existence and active status checks
- SKU stock availability validation
- Prevention of negative quantities

Sources:
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/ShopCartController.java:98-148]()
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/ShopCartController.java:196-248]()

## Order Processing

### Order Creation and Management

When a user proceeds to checkout, the system converts cart items to order items, calculates shipping costs, applies discounts, and creates an order record.

### Order Data Model

```mermaid
erDiagram
    ORDER {
        bigint order_id PK
        bigint shop_id FK
        string user_id FK
        string order_number
        decimal total
        decimal actual_total
        int status
        decimal freight_amount
        bigint addr_order_id FK
        timestamp create_time
        timestamp pay_time
        timestamp dvy_time
        timestamp finally_time
        timestamp cancel_time
        int is_payed
    }
    
    ORDER_ITEM {
        bigint order_item_id PK
        string order_number FK
        bigint prod_id FK
        bigint sku_id FK
        int prod_count
        decimal price
        decimal product_total_amount
    }
    
    USER_ADDR_ORDER {
        bigint addr_order_id PK
        string province
        string city
        string area
        string addr
        string mobile
        string receiver
    }
    
    BASKET {
        bigint basket_id PK
        string user_id FK
        bigint prod_id FK
        bigint sku_id FK
        int basket_count
    }
    
    ORDER ||--o{ ORDER_ITEM : contains
    ORDER ||--|| USER_ADDR_ORDER : uses
    BASKET }o--|| ORDER : becomes
```

Sources:
- [yami-shop-service/src/main/resources/mapper/OrderMapper.xml:4-167]()

### Order Management Operations

The Order System provides several operations for customers to manage their orders:

1. **View Orders**: List and filter orders by status
2. **Order Details**: View detailed information about a specific order
3. **Cancel Order**: Cancel an unpaid order
4. **Confirm Receipt**: Mark an order as received
5. **Delete Order**: Remove a completed or closed order from history

Sources:
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:66-206]()

## Automatic Order Processing

The Order System includes scheduled tasks that automatically process orders based on time thresholds:

1. **Auto-Cancel Orders**: Cancels unpaid orders after 30 minutes
2. **Auto-Confirm Receipt**: Confirms delivery of shipped orders after 15 days

```mermaid
sequenceDiagram
    participant S as Scheduler
    participant OT as OrderTask
    participant OS as OrderService
    participant PS as ProductService
    participant SS as SkuService
    
    S->>OT: Execute scheduled task
    
    alt Cancel Unpaid Orders
        OT->>OS: listOrderAndOrderItems(UNPAY, -30min)
        OS-->>OT: Return unpaid orders
        OT->>OS: cancelOrders(orders)
        OT->>PS: removeProductCache
        OT->>SS: removeSkuCache
    else Auto-Confirm Orders
        OT->>OS: listOrderAndOrderItems(CONSIGNMENT, -15days)
        OS-->>OT: Return shipped orders
        OT->>OS: confirmOrder(orders)
        OT->>PS: removeProductCache
        OT->>SS: removeSkuCache
    end
```

Sources:
- [yami-shop-admin/src/main/java/com/yami/shop/admin/task/OrderTask.java:49-88]()

## Shipping and Transport

The Order System integrates with the Transport Service to calculate shipping costs and manage delivery information.

### Shipping Fee Calculation

The TransportService handles complex shipping fee calculations based on:

1. **Shipping Templates**: Configured by merchants
2. **Destination Areas**: Different regions can have different shipping costs
3. **Free Shipping Rules**: Conditions where shipping fees are waived

Sources:
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/TransportServiceImpl.java:11-189]()

## API Endpoints

The Order System exposes the following main API endpoints:

### Shopping Cart APIs

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/p/shopCart/info` | POST | Get shopping cart information |
| `/p/shopCart/deleteItem` | DELETE | Delete cart items |
| `/p/shopCart/deleteAll` | DELETE | Clear entire cart |
| `/p/shopCart/changeItem` | POST | Add/update cart item |
| `/p/shopCart/prodCount` | GET | Get total product count in cart |
| `/p/shopCart/totalPay` | POST | Calculate cart totals |

### Order Management APIs

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/p/myOrder/orderDetail` | GET | Get order details |
| `/p/myOrder/myOrder` | GET | List user's orders |
| `/p/myOrder/cancel/{orderNumber}` | PUT | Cancel an order |
| `/p/myOrder/receipt/{orderNumber}` | PUT | Confirm order receipt |
| `/p/myOrder/{orderNumber}` | DELETE | Delete an order |
| `/p/myOrder/orderCount` | GET | Get order counts by status |

Sources:
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/ShopCartController.java:45-250]()
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:45-217]()

## Integration with Other Systems

The Order System integrates with several other components of the Mall4j platform:

```mermaid
flowchart TD
    subgraph "Order System"
        OC["Order Controller"]
        SC["Shop Cart Controller"]
        OS["Order Service"]
        BS["Basket Service"]
    end
    
    subgraph "Product System"
        PS["Product Service"]
        SS["Sku Service"]
    end
    
    subgraph "User System"
        US["User Service"]
        UAS["User Address Service"]
    end
    
    subgraph "Shop System"
        SDS["Shop Detail Service"]
    end
    
    subgraph "Payment System"
        PY["Payment Service"]
    end
    
    subgraph "Shipping System"
        TS["Transport Service"]
    end
    
    SC --> BS
    SC --> PS
    SC --> SS
    
    OC --> OS
    OC --> BS
    OC --> PS
    OC --> SS
    OC --> SDS
    
    OS --> TS
    OS --> PY
    OS --> UAS
```

Sources:
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:45-59]()
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/ShopCartController.java:51-57]()
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/TransportServiceImpl.java:37-43]()

## Cache Management

The Order System integrates with caching mechanisms to improve performance:

1. **Product Caching**: Order operations clear product cache when needed
2. **SKU Caching**: Updates to orders trigger SKU cache invalidation

This ensures that inventory and product information remain up-to-date after order operations.

Sources:
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:147-151]()
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:175-178]()
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/ProductServiceImpl.java:151-155]()

## Summary

The Order System is a comprehensive component that handles the entire order lifecycle in the Mall4j e-commerce platform. It provides robust shopping cart functionality, order processing, status management, and integrates with other system components to create a complete purchasing workflow. The system includes both user-facing operations and automated background processes to handle time-sensitive order state transitions.

---

