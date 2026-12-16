<!-- source: DeepWiki mcp.deepwiki.com · repo gz-yami/mall4j · page 6 Payment System · fetched 2026-11-17 -->

# Payment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/AdminLoginController.java](yami-shop-admin/src/main/java/com/yami/shop/admin/controller/AdminLoginController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/CategoryController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/CategoryController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/IndexImgController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/IndexImgController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/NoticeController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/NoticeController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/PayController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/PayController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/UserController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/UserController.java)
- [yami-shop-bean/src/main/java/com/yami/shop/bean/app/dto/NoticeDto.java](yami-shop-bean/src/main/java/com/yami/shop/bean/app/dto/NoticeDto.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/UserServiceImpl.java](yami-shop-service/src/main/java/com/yami/shop/service/impl/UserServiceImpl.java)

</details>



## Purpose and Scope

This document describes the payment processing system in Mall4j e-commerce platform. The Payment System is responsible for handling payment transactions, processing order payments, and managing payment status tracking. It serves as the bridge between the Order System and financial transactions.

For information about the complete order workflow, see [Order System](#4).

## System Overview

The Mall4j Payment System provides a simplified payment processing workflow. It's designed with a focus on the core payment flow while abstracting the actual payment gateway implementations. The current implementation simulates successful payments for testing and development purposes.

```mermaid
flowchart TD
    subgraph "Payment System Components"
        PayController["PayController"]
        PayService["PayService"]
        PayParam["PayParam (Request)"]
        PayInfoDto["PayInfoDto (Response)"]
    end

    subgraph "Order System"
        OrderService["OrderService"]
        OrderStatus["OrderStatus Enum"]
    end

    subgraph "User System"
        UserSecurity["Security Utils"]
    end

    PayController -->|"processes payment"| PayService
    PayService -->|"updates"| OrderService
    PayParam -->|"input to"| PayController
    PayService -->|"returns"| PayInfoDto
    UserSecurity -->|"authenticates"| PayController
    OrderStatus -->|"transitions via"| PayService
```

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/PayController.java:11-70](), [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:11-220]()

## Payment API Endpoints

The Payment System exposes two main API endpoints for processing payments:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/p/order/pay` | POST | Standard payment processing endpoint |
| `/p/order/normalPay` | POST | Alternative payment method with boolean return value |

Both endpoints accept a `PayParam` object containing payment details and require user authentication.

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/PayController.java:42-52](), [yami-shop-api/src/main/java/com/yami/shop/api/controller/PayController.java:57-69]()

## Payment Flow

The payment process follows this sequence:

```mermaid
sequenceDiagram
    participant Client
    participant PayController as "PayController"
    participant PayService as "PayService"
    participant OrderService as "OrderService"
    
    Client->>PayController: POST /p/order/pay (PayParam)
    PayController->>PayController: Extract userId from security context
    PayController->>PayService: pay(userId, payParam)
    PayService-->>PayController: Returns PayInfoDto
    PayController->>PayService: paySuccess(payNo, "")
    PayService->>OrderService: Update order status to PAID
    PayController-->>Client: Success response
```

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/PayController.java:42-52]()

## Payment Components

### PayController

The `PayController` handles payment requests through its API endpoints. It extracts the user ID from the security context, forwards payment processing to the `PayService`, and returns the response to the client.

Key responsibilities:
- Authenticate the user making the payment request
- Process payment requests via the service layer
- Return appropriate responses to the client

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/PayController.java:31-70]()

### PayService

The `PayService` contains the business logic for payment processing. Its key methods include:

1. `pay(userId, payParam)` - Processes a payment and returns payment information
2. `paySuccess(payNo, transactionId)` - Marks a payment as successful and updates order status

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/PayController.java:37-50]()

### Data Models

The Payment System uses these key data models:

```mermaid
classDiagram
    class PayParam {
        String orderNumbers
    }
    
    class PayInfoDto {
        String payNo
        String orderNumber
    }
    
    class OrderStatus {
        <<enumeration>>
        UNPAY
        PAID
        CONSIGNMENT
        SUCCESS
        CLOSE
    }
    
    PayParam -- PayInfoDto : processed into
    PayInfoDto -- OrderStatus : affects
```

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/PayController.java:13-14](), [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:16-17]()

## Integration with Order System

The Payment System is tightly integrated with the Order System. When a payment is successful, it triggers a state transition in the order lifecycle.

### Order Status Transitions

```mermaid
stateDiagram-v2
    [*] --> UNPAY : Order created
    UNPAY --> PAID : Payment successful
    UNPAY --> CLOSE : Order canceled
    PAID --> CONSIGNMENT : Order shipped
    CONSIGNMENT --> SUCCESS : Order received
    SUCCESS --> [*]
    CLOSE --> [*]
```

An order starts in the `UNPAY` status. After successful payment processing, the order transitions to the `PAID` status, allowing it to proceed to shipping (`CONSIGNMENT`).

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:139-145](), [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:198-199]()

## Order Cancellation and Payment Relationship

Users can cancel orders that are in the `UNPAY` status (before payment is completed). This is handled through the order system but is relevant to the payment flow:

```mermaid
sequenceDiagram
    participant User
    participant MyOrderController as "MyOrderController"
    participant OrderService as "OrderService"
    
    User->>MyOrderController: PUT /p/myOrder/cancel/{orderNumber}
    MyOrderController->>MyOrderController: Verify order belongs to user
    MyOrderController->>MyOrderController: Check order is in UNPAY status
    MyOrderController->>OrderService: cancelOrders([order])
    OrderService->>OrderService: Update order status to CLOSE
    MyOrderController-->>User: Success response
```

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:130-153]()

## Current Limitations

The current implementation has the following limitations:

1. Simplified payment flow - It automatically marks payments as successful without actual payment gateway integration
2. No support for payment failures or payment retries
3. No payment history tracking or detailed payment records

## Related Systems

- [Order System](#4) - The Order System integrates closely with the Payment System and tracks the entire order lifecycle
- [User System](#5) - Handles authentication and user information for payment processing

---

