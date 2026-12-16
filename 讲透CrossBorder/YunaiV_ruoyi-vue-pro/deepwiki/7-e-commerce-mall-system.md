<!-- source: DeepWiki mcp.deepwiki.com · repo YunaiV/ruoyi-vue-pro · page 7 E-commerce Mall System · fetched 2026-11-17 -->

# E-commerce Mall System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yudao-module-mall/yudao-module-trade-api/src/main/java/cn/iocoder/yudao/module/trade/enums/ErrorCodeConstants.java](yudao-module-mall/yudao-module-trade-api/src/main/java/cn/iocoder/yudao/module/trade/enums/ErrorCodeConstants.java)
- [yudao-module-mall/yudao-module-trade-api/src/main/java/cn/iocoder/yudao/module/trade/enums/order/TradeOrderOperateTypeEnum.java](yudao-module-mall/yudao-module-trade-api/src/main/java/cn/iocoder/yudao/module/trade/enums/order/TradeOrderOperateTypeEnum.java)

</details>



## Purpose and Scope

This document describes the E-commerce Mall System within the ruoyi-vue-pro platform, which provides a complete online shopping solution including product catalogs, shopping cart, order processing, payment integration, delivery logistics, and after-sales service. The system is designed as a modular B2C/B2B2C e-commerce platform with support for multiple terminals (H5, WeChat Mini Program, App) and complex promotional mechanisms.

The E-commerce System consists of five interconnected modules located under `yudao-module-mall/`:

- **Member Module** (`yudao-module-member`) - User profiles, levels, points, and balances.
- **Product Module** (`yudao-module-product`) - SPU/SKU management, inventory, categories, and product reviews.
- **Promotion Module** (`yudao-module-promotion`) - Coupons, seckill, bargain, combination deals, and lottery.
- **Trade Module** (`yudao-module-trade`) - Shopping cart, orders, delivery, and after-sales processing.
- **Payment Module** (`yudao-module-pay`) - Payment order processing, wallet integration, and reconciliation.

This page provides a high-level architectural overview. For detailed information on specific subsystems, refer to the following child pages:

- [Order Management and Lifecycle](#7.1) — Order creation, state transitions, and cancellation flows.
- [After-Sales and Refund Processing](#7.2) — Refund-only and return-refund workflows with item-level tracking.
- [Delivery and Logistics](#7.3) — Express delivery handling, tracking, and self-pickup verification.
- [Payment Integration](#7.4) — Payment gateway abstraction (WeChat/Alipay) and wallet management.
- [Product and Promotion Management](#7.5) — Catalog structure (SPU/SKU) and promotional activities.
- [Member Management](#7.6) — User profiles, loyalty levels, points, and address management.

## E-commerce Domain Architecture

The e-commerce domain follows a layered architecture where the Member module forms the foundation, Product and Promotion modules provide catalog and marketing capabilities, the Trade module orchestrates the order lifecycle, and the Payment module handles financial transactions.

### System Components and Code Entities

The following diagram maps high-level system functions to specific service classes and entities within the codebase.

```mermaid
graph TB
    subgraph MemberModule["yudao-module-member"]
        MemberUser["MemberUserService<br/>User Profiles"]
        MemberLevel["MemberLevelService<br/>Levels & Growth"]
        MemberPoint["MemberPointRecordService<br/>Points System"]
    end
    
    subgraph ProductModule["yudao-module-product"]
        ProductSpu["ProductSpuService<br/>SPU Management"]
        ProductSku["ProductSkuService<br/>SKU & Inventory"]
        ProductCategory["ProductCategoryService<br/>Category Tree"]
    end
    
    subgraph PromotionModule["yudao-module-promotion"]
        CouponService["CouponService<br/>Coupon Logic"]
        SeckillActivity["SeckillActivityService<br/>Flash Sales"]
        PriceCalculator["TradePriceCalculateReqBO<br/>Price Engine"]
    end
    
    subgraph TradeModule["yudao-module-trade"]
        CartService["CartService<br/>Shopping Cart"]
        OrderService["TradeOrderService<br/>Order Management"]
        AfterSaleService["TradeAfterSaleService<br/>After-sales"]
        DeliveryExpress["DeliveryExpressService<br/>Logistics"]
    end
    
    subgraph PayModule["yudao-module-pay"]
        PayOrderService["PayOrderService<br/>Payment Orders"]
        PayRefundService["PayRefundService<br/>Refund Logic"]
        WalletService["PayWalletService<br/>Wallets"]
    end
    
    MemberUser --> CartService
    ProductSku --> CartService
    PriceCalculator --> OrderService
    OrderService --> PayOrderService
    AfterSaleService --> PayRefundService
    OrderService --> DeliveryExpress
```

**Sources:** [yudao-module-mall/yudao-module-trade-api/src/main/java/cn/iocoder/yudao/module/trade/enums/ErrorCodeConstants.java:14-117]()

## Trade Module Structure

The Trade module (`yudao-module-trade`) is the core orchestrator of the e-commerce transaction lifecycle. It is organized into several functional areas:

| Area | Purpose | Key Error Code Range |
|---------|---------|--------------|
| **Order** | Order CRUD and state transitions | `1-011-000-000` |
| **After Sale** | After-sales and refund processing | `1-011-000-100` |
| **Cart** | Shopping cart management | `1-011-002-000` |
| **Price** | Price calculation engine | `1-011-003-000` |
| **Express** | Logistics and delivery templates | `1-011-004-000` |
| **Pick Up** | Self-pickup store management | `1-011-006-000` |

The module follows a strict API/BIZ separation:
- `yudao-module-trade-api`: Contains enums, error codes (defined in `ErrorCodeConstants`), and API interfaces.
- `yudao-module-trade-biz`: Contains service implementations and data access logic.

**Sources:** [yudao-module-mall/yudao-module-trade-api/src/main/java/cn/iocoder/yudao/module/trade/enums/ErrorCodeConstants.java:1-12]()

## Order Lifecycle and Operations

Orders follow a state machine implemented via `TradeOrderStatusEnum`. Every transition is tracked by `TradeOrderOperateTypeEnum`, providing a full audit trail of user and system actions.

### Order Operation Mapping

This diagram bridges the natural language "Order Actions" to the specific `TradeOrderOperateTypeEnum` constants used in the code.

```mermaid
graph LR
    subgraph Actions["User/System Actions"]
        Create["Place Order"]
        Pay["Pay for Order"]
        Ship["Ship Items"]
        Receive["Confirm Receipt"]
        Cancel["Cancel Order"]
    end

    subgraph CodeEntities["TradeOrderOperateTypeEnum"]
        MEMBER_CREATE["MEMBER_CREATE (1)"]
        MEMBER_PAY["MEMBER_PAY (10)"]
        ADMIN_DELIVERY["ADMIN_DELIVERY (20)"]
        MEMBER_RECEIVE["MEMBER_RECEIVE (30)"]
        SYSTEM_CANCEL["SYSTEM_CANCEL (41)"]
    end

    Create --> MEMBER_CREATE
    Pay --> MEMBER_PAY
    Ship --> ADMIN_DELIVERY
    Receive --> MEMBER_RECEIVE
    Cancel --> SYSTEM_CANCEL
```

**Key Lifecycle Rules:**
- **State Validation**: Actions are restricted by current state. For example, an order cannot be shipped unless it is in the "Undelivered" state [yudao-module-mall/yudao-module-trade-api/src/main/java/cn/iocoder/yudao/module/trade/enums/ErrorCodeConstants.java:22-22]().
- **Automatic Transitions**: The system supports automatic receipt [yudao-module-mall/yudao-module-trade-api/src/main/java/cn/iocoder/yudao/module/trade/enums/order/TradeOrderOperateTypeEnum.java:22-22]() and automatic cancellation for unpaid timeouts [yudao-module-mall/yudao-module-trade-api/src/main/java/cn/iocoder/yudao/module/trade/enums/order/TradeOrderOperateTypeEnum.java:27-27]().

For details, see [Order Management and Lifecycle](#7.1).

**Sources:** 
- [yudao-module-mall/yudao-module-trade-api/src/main/java/cn/iocoder/yudao/module/trade/enums/order/TradeOrderOperateTypeEnum.java:14-31]()
- [yudao-module-mall/yudao-module-trade-api/src/main/java/cn/iocoder/yudao/module/trade/enums/ErrorCodeConstants.java:14-44]()

## After-Sales and Refunds

The system supports item-level after-sales, allowing users to refund specific items within a multi-item order.

- **Validation**: After-sales cannot be initiated if the order is already canceled [yudao-module-mall/yudao-module-trade-api/src/main/java/cn/iocoder/yudao/module/trade/enums/ErrorCodeConstants.java:49-49]() or if the item already has an active after-sale request [yudao-module-mall/yudao-module-trade-api/src/main/java/cn/iocoder/yudao/module/trade/enums/ErrorCodeConstants.java:52-52]().
- **Integration**: Successful after-sales trigger updates to the order's refund status via `ADMIN_CANCEL_AFTER_SALE` if the entire order is refunded [yudao-module-mall/yudao-module-trade-api/src/main/java/cn/iocoder/yudao/module/trade/enums/order/TradeOrderOperateTypeEnum.java:29-29]().

For details, see [After-Sales and Refund Processing](#7.2).

**Sources:** [yudao-module-mall/yudao-module-trade-api/src/main/java/cn/iocoder/yudao/module/trade/enums/ErrorCodeConstants.java:46-64]()

## Logistics and Delivery

The system distinguishes between `EXPRESS` (courier) and `PICK_UP` (self-service) delivery types.

- **Express**: Requires a valid express company and logistics number [yudao-module-mall/yudao-module-trade-api/src/main/java/cn/iocoder/yudao/module/trade/enums/order/TradeOrderOperateTypeEnum.java:20-20]().
- **Self-Pickup**: Managed through `PICK_UP_STORE` entities. Verification is required before an order is marked as received by an admin [yudao-module-mall/yudao-module-trade-api/src/main/java/cn/iocoder/yudao/module/trade/enums/order/TradeOrderOperateTypeEnum.java:23-23]().
- **Freight**: Calculated using templates. If a template is missing, the system throws `PRICE_CALCULATE_DELIVERY_PRICE_TEMPLATE_NOT_FOUND` [yudao-module-mall/yudao-module-trade-api/src/main/java/cn/iocoder/yudao/module/trade/enums/ErrorCodeConstants.java:71-71]().

For details, see [Delivery and Logistics](#7.3).

**Sources:** [yudao-module-mall/yudao-module-trade-api/src/main/java/cn/iocoder/yudao/module/trade/enums/ErrorCodeConstants.java:78-93]()

## Multi-Terminal Support

The mall system is designed to operate across multiple client types, identified by the `TerminalEnum` (e.g., `WECHAT_MINI_PROGRAM`, `H5`, `APP`). This allows for:
- Terminal-specific payment channel selection.
- Source tracking for orders.
- Platform-specific promotional rules.

**Sources:** [yudao-framework/yudao-common/src/main/java/cn/iocoder/yudao/framework/common/enums/TerminalEnum.java:1-41]()

## Payment Integration

Trade operations are tightly coupled with the `yudao-module-pay` module. 

- **Payment Verification**: When updating an order to "Paid", the system verifies that the payment order ID matches [yudao-module-mall/yudao-module-trade-api/src/main/java/cn/iocoder/yudao/module/trade/enums/ErrorCodeConstants.java:19-19](), the status is successful [yudao-module-mall/yudao-module-trade-api/src/main/java/cn/iocoder/yudao/module/trade/enums/ErrorCodeConstants.java:20-20](), and the price matches the order amount [yudao-module-mall/yudao-module-trade-api/src/main/java/cn/iocoder/yudao/module/trade/enums/ErrorCodeConstants.java:21-21]().
- **Price Adjustment**: Admins can adjust order prices before payment, which is logged as `ADMIN_UPDATE_PRICE` [yudao-module-mall/yudao-module-trade-api/src/main/java/cn/iocoder/yudao/module/trade/enums/order/TradeOrderOperateTypeEnum.java:17-17]().

For details, see [Payment Integration](#7.4).

**Sources:** [yudao-module-mall/yudao-module-trade-api/src/main/java/cn/iocoder/yudao/module/trade/enums/ErrorCodeConstants.java:18-33]()

---

