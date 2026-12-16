<!-- source: DeepWiki mcp.deepwiki.com · repo vendurehq/vendure · extra page Order Modification · fetched 2026-11-17 -->

# Order Modification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/e2e/fixtures/test-payment-methods.ts](packages/core/e2e/fixtures/test-payment-methods.ts)
- [packages/core/e2e/graphql/shop-definitions.ts](packages/core/e2e/graphql/shop-definitions.ts)
- [packages/core/e2e/order-modification.e2e-spec.ts](packages/core/e2e/order-modification.e2e-spec.ts)
- [packages/core/e2e/order.e2e-spec.ts](packages/core/e2e/order.e2e-spec.ts)
- [packages/core/e2e/shop-order.e2e-spec.ts](packages/core/e2e/shop-order.e2e-spec.ts)
- [packages/core/e2e/stock-control.e2e-spec.ts](packages/core/e2e/stock-control.e2e-spec.ts)
- [packages/core/src/api/resolvers/admin/order.resolver.ts](packages/core/src/api/resolvers/admin/order.resolver.ts)
- [packages/core/src/api/resolvers/shop/shop-order.resolver.ts](packages/core/src/api/resolvers/shop/shop-order.resolver.ts)
- [packages/core/src/api/schema/admin-api/order.api.graphql](packages/core/src/api/schema/admin-api/order.api.graphql)
- [packages/core/src/config/payment/dummy-payment-method-handler.ts](packages/core/src/config/payment/dummy-payment-method-handler.ts)
- [packages/core/src/config/payment/example-payment-method-handler.ts](packages/core/src/config/payment/example-payment-method-handler.ts)
- [packages/core/src/config/payment/payment-method-eligibility-checker.ts](packages/core/src/config/payment/payment-method-eligibility-checker.ts)
- [packages/core/src/config/payment/payment-method-handler.ts](packages/core/src/config/payment/payment-method-handler.ts)
- [packages/core/src/service/helpers/order-modifier/order-modifier.ts](packages/core/src/service/helpers/order-modifier/order-modifier.ts)
- [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts](packages/core/src/service/helpers/order-state-machine/order-state-machine.ts)
- [packages/core/src/service/helpers/order-state-machine/order-state.ts](packages/core/src/service/helpers/order-state-machine/order-state.ts)
- [packages/core/src/service/helpers/utils/order-utils.spec.ts](packages/core/src/service/helpers/utils/order-utils.spec.ts)
- [packages/core/src/service/helpers/utils/order-utils.ts](packages/core/src/service/helpers/utils/order-utils.ts)
- [packages/core/src/service/services/fulfillment.service.ts](packages/core/src/service/services/fulfillment.service.ts)
- [packages/core/src/service/services/order.service.ts](packages/core/src/service/services/order.service.ts)
- [packages/core/src/service/services/payment.service.ts](packages/core/src/service/services/payment.service.ts)
- [packages/core/src/service/services/stock-movement.service.ts](packages/core/src/service/services/stock-movement.service.ts)

</details>



This document describes the order modification system in Vendure, which allows administrators to make changes to orders after they have been completed by customers. Order modification enables adding items, adjusting quantities, applying surcharges, updating addresses, and recalculating prices while maintaining an audit trail of all changes.

For information about the initial order placement flow, see [Order Management](#4.1). For payment processing details, see [Payment Processing](#4.1.2). For the order state machine that controls valid transitions, see [Order State Machine](#4.1.1).

## Purpose and Scope

Order modification provides a structured way to alter completed orders in response to customer requests, inventory adjustments, pricing corrections, or other business needs. The system:

- Transitions orders to a special `Modifying` state during modification [packages/core/src/service/services/order.service.ts:1425-1425]()
- Tracks all changes via `OrderModification` entities [packages/core/src/entity/order-modification/order-modification.entity:1-100]()
- Automatically handles price recalculation, promotions, and tax adjustments [packages/core/src/service/helpers/order-modifier/order-modifier.ts:610-647]()
- Creates refunds when order totals decrease [packages/core/src/service/helpers/order-modifier/order-modifier.ts:653-688]()
- Supports dry-run mode to preview changes before committing [packages/core/src/service/helpers/order-modifier/order-modifier.ts:648-650]()
- Maintains order history and audit trails [packages/core/src/service/helpers/order-modifier/order-modifier.ts:588-605]()

## System Architecture

The order modification flow is orchestrated by the `OrderService`, which utilizes the `OrderModifier` helper to perform the heavy lifting of business logic.

```mermaid
graph TB
    subgraph "Admin API"
        ModifyOrderMutation["modifyOrder mutation<br/>(admin-api/order.api.graphql:30)"]
    end
    
    subgraph "Order Service Layer"
        OrderService["OrderService<br/>modifyOrder()<br/>(order.service.ts:1417-1439)"]
        OrderStateMachine["OrderStateMachine<br/>transition()<br/>(order-state-machine.ts:38)"]
    end
    
    subgraph "Order Modifier"
        OrderModifier["OrderModifier<br/>modifyOrder()<br/>(order-modifier.ts:376-698)"]
        ValidateInput["Validate Input<br/>noChangesSpecified()"]
        ProcessItems["Process Items<br/>addItems, adjustOrderLines"]
        ProcessSurcharges["Process Surcharges"]
        ProcessAddresses["Update Addresses"]
        ProcessCoupons["Apply Coupon Codes"]
        ProcessShipping["Set Shipping Methods"]
    end
    
    subgraph "Supporting Services"
        OrderCalculator["OrderCalculator<br/>applyPriceAdjustments()"]
        PromotionService["PromotionService<br/>runPromotionSideEffects()"]
        PaymentService["PaymentService<br/>createRefund()"]
        StockMovementService["StockMovementService<br/>createAllocations/Releases()"]
    end
    
    subgraph "Database Entities"
        Order["Order entity<br/>(order.entity.ts)"]
        OrderModification["OrderModification entity<br/>(order-modification.entity.ts)"]
        OrderModificationLine["OrderModificationLine entity<br/>(order-modification-line.entity.ts)"]
        Refund["Refund entity<br/>(refund.entity.ts)"]
        Payment["Payment entity<br/>(payment.entity.ts)"]
    end
    
    ModifyOrderMutation --> OrderService
    OrderService -->|"1. Transition to 'Modifying'"| OrderStateMachine
    OrderService -->|"2. Execute modification"| OrderModifier
    OrderService -->|"3. Transition back"| OrderStateMachine
    
    OrderModifier --> ValidateInput
    OrderModifier --> ProcessItems
    OrderModifier --> ProcessSurcharges
    OrderModifier --> ProcessAddresses
    OrderModifier --> ProcessCoupons
    OrderModifier --> ProcessShipping
    
    ProcessItems --> OrderCalculator
    ProcessItems --> StockMovementService
    OrderModifier --> PromotionService
    OrderModifier --> PaymentService
    
    OrderModifier --> OrderModification
    OrderModification --> OrderModificationLine
    PaymentService --> Refund
    Refund --> Payment
    OrderModifier --> Order
```

**Sources:** [packages/core/src/service/services/order.service.ts:1417-1439](), [packages/core/src/service/helpers/order-modifier/order-modifier.ts:376-698](), [packages/core/src/api/schema/admin-api/order.api.graphql:28-30]()

## Modification Workflow

The order modification process follows a strict sequence to ensure data consistency and financial integrity.

```mermaid
sequenceDiagram
    participant Admin
    participant OrderService
    participant OrderStateMachine
    participant OrderModifier
    participant OrderCalculator
    participant PaymentService
    participant Database

    Admin->>OrderService: modifyOrder(input)
    OrderService->>OrderStateMachine: transition to 'Modifying'
    OrderStateMachine-->>OrderService: state changed
    
    OrderService->>OrderModifier: modifyOrder(ctx, input, order)
    
    alt dryRun = false
        OrderModifier->>OrderModifier: validate input
        OrderModifier->>OrderModifier: process addItems
        OrderModifier->>OrderModifier: process adjustOrderLines
        OrderModifier->>OrderModifier: process surcharges
        OrderModifier->>OrderModifier: update addresses
        OrderModifier->>OrderModifier: apply coupon codes
        OrderModifier->>OrderModifier: set shipping methods
        
        OrderModifier->>OrderCalculator: applyPriceAdjustments()
        OrderCalculator-->>OrderModifier: recalculated order
        
        alt total decreased
            OrderModifier->>PaymentService: createRefund()
            PaymentService-->>OrderModifier: refund created
        end
        
        OrderModifier->>Database: save OrderModification
        OrderModifier->>Database: save Order
        OrderModifier-->>OrderService: {order, modification}
    else dryRun = true
        OrderModifier->>OrderModifier: calculate changes in memory
        OrderModifier-->>OrderService: {order, modification} (not saved)
    end
    
    OrderService->>OrderStateMachine: transition back to previous state
    OrderStateMachine-->>OrderService: state restored
    OrderService-->>Admin: modified order
```

**Sources:** [packages/core/src/service/services/order.service.ts:1417-1439](), [packages/core/src/service/helpers/order-modifier/order-modifier.ts:376-698]()

## Order Modification Entity

The `OrderModification` entity creates an audit trail of all changes made to an order. It tracks the net price change and references specific changes to lines and surcharges.

| Field | Type | Description |
|-------|------|-------------|
| `id` | ID | Unique identifier |
| `order` | Order | The order being modified |
| `lines` | OrderModificationLine[] | Line item changes (quantity/price) |
| `surcharges` | Surcharge[] | Added surcharges |
| `payment` | Payment | Associated payment for additional charges |
| `refund` | Refund | Associated refund for price decreases |
| `priceChange` | number | Net change in order total |
| `note` | string | Administrator's note about the change |
| `shippingAddressChange` | UpdateOrderAddressInput | Changed shipping address details |
| `billingAddressChange` | UpdateOrderAddressInput | Changed billing address details |
| `isSettled` | boolean | Whether financial changes (refunds/payments) are settled |

**Sources:** [packages/core/src/entity/order-modification/order-modification.entity:1-100](), [packages/core/src/service/helpers/order-modifier/order-modifier.ts:90]()

## Modification Input

The `ModifyOrderInput` type defines the set of operations that can be performed in a single modification request.

```mermaid
graph LR
    ModifyOrderInput["ModifyOrderInput<br/>(order.api.graphql:185)"]
    
    ModifyOrderInput --> dryRun["dryRun: Boolean<br/>preview changes"]
    ModifyOrderInput --> orderId["orderId: ID<br/>target order"]
    ModifyOrderInput --> addItems["addItems: AddItemInput[]<br/>new items to add"]
    ModifyOrderInput --> adjustOrderLines["adjustOrderLines: OrderLineInput[]<br/>quantity adjustments"]
    ModifyOrderInput --> surcharges["surcharges: SurchargeInput[]<br/>additional charges"]
    ModifyOrderInput --> updateShippingAddress["updateShippingAddress<br/>new shipping address"]
    ModifyOrderInput --> updateBillingAddress["updateBillingAddress<br/>new billing address"]
    ModifyOrderInput --> couponCodes["couponCodes: String[]<br/>apply/remove coupons"]
    ModifyOrderInput --> shippingMethodIds["shippingMethodIds: ID[]<br/>change shipping"]
    ModifyOrderInput --> refunds["refunds: AdministratorRefundInput[]<br/>refund specifications"]
    ModifyOrderInput --> note["note: String<br/>modification reason"]
    ModifyOrderInput --> options["options: ModifyOrderOptions<br/>freeze promotions, recalc shipping"]
```

**Sources:** [packages/core/src/api/schema/admin-api/order.api.graphql:185-206]()

## State Machine Integration

Order modification requires specific state transitions to protect the integrity of the order. The order must typically be in the `PaymentSettled` state before it can be modified.

The `OrderService.modifyOrder` method [packages/core/src/service/services/order.service.ts:1417-1439]() manages these transitions:

1.  **Transition to `Modifying`**: Locks the order for changes.
2.  **Execute Modification**: The `OrderModifier` performs business logic.
3.  **Transition Back**: Returns the order to its previous state (or `ArrangingPayment` if a balance is owed).

**Sources:** [packages/core/src/service/services/order.service.ts:1417-1439](), [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:38-43]()

## Adding Items

The `addItems` operation allows adding new product variants to a completed order.

The process in `OrderModifier.modifyOrder` [packages/core/src/service/helpers/order-modifier/order-modifier.ts:413-442]():
1.  **Get/Create Line**: Uses `getOrCreateOrderLine` [packages/core/src/service/helpers/order-modifier/order-modifier.ts:160-206]() to find existing or create new lines.
2.  **Stock Check**: Calls `constrainQuantityToSaleable` [packages/core/src/service/helpers/order-modifier/order-modifier.ts:116-132]() to ensure availability.
3.  **Update Quantity**: Calls `updateOrderLineQuantity` [packages/core/src/service/helpers/order-modifier/order-modifier.ts:214-249]().
4.  **Allocations**: Creates stock allocations if the order is already placed via `StockMovementService.createAllocationsForOrderLines` [packages/core/src/service/services/stock-movement.service.ts:153-174]().
5.  **Tracking**: Creates an `OrderModificationLine` [packages/core/src/service/helpers/order-modifier/order-modifier.ts:438-441]() to record the addition.

**Sources:** [packages/core/src/service/helpers/order-modifier/order-modifier.ts:413-442](), [packages/core/src/service/services/stock-movement.service.ts:153-174]()

## Adjusting Order Lines

The `adjustOrderLines` operation changes quantities of existing items.

The adjustment process [packages/core/src/service/helpers/order-modifier/order-modifier.ts:444-505]():
1.  **Find Line**: Locates the `OrderLine` by ID.
2.  **Quantity Increase**: Validates stock and creates new allocations [packages/core/src/service/helpers/order-modifier/order-modifier.ts:472-475]().
3.  **Quantity Decrease**: Performs a partial cancellation via `cancelOrderByOrderLines` [packages/core/src/service/helpers/order-modifier/order-modifier.ts:251-374](), which creates stock releases [packages/core/src/service/helpers/order-modifier/order-modifier.ts:348]().
4.  **Tracking**: Creates an `OrderModificationLine` [packages/core/src/service/helpers/order-modifier/order-modifier.ts:488-491]().

**Sources:** [packages/core/src/service/helpers/order-modifier/order-modifier.ts:444-505](), [packages/core/src/service/helpers/order-modifier/order-modifier.ts:251-374]()

## Surcharges and Adjustments

Surcharges allow adding arbitrary costs or discounts (negative surcharges) to an order.

The `OrderModifier` processes surcharges by creating `Surcharge` entities [packages/core/src/service/helpers/order-modifier/order-modifier.ts:507-536](). If a surcharge is negative, it is treated as a discount and factored into refund calculations [packages/core/src/service/helpers/order-modifier/order-modifier.ts:528-531]().

**Sources:** [packages/core/src/service/helpers/order-modifier/order-modifier.ts:507-536]()

## Address and Coupon Updates

-   **Addresses**: Updates `shippingAddress` or `billingAddress` on the `Order` entity, resolving country codes via `CountryService` [packages/core/src/service/helpers/order-modifier/order-modifier.ts:541-571]().
-   **Coupons**: Updates the `couponCodes` array on the order. New codes are validated via `PromotionService.validateCouponCode` [packages/core/src/service/helpers/order-modifier/order-modifier.ts:573-608]().

**Sources:** [packages/core/src/service/helpers/order-modifier/order-modifier.ts:541-608]()

## Price Recalculation and Refunds

### Recalculation
After all structural changes are applied, the system recalculates the order totals:
1.  Calls `OrderCalculator.applyPriceAdjustments` [packages/core/src/service/helpers/order-modifier/order-modifier.ts:637-639]().
2.  Optionally recalculates shipping costs if requested [packages/core/src/service/helpers/order-modifier/order-modifier.ts:641-643]().

### Refunds
If the new total is less than the initial total, a refund must be processed:
1.  **Validation**: Ensures `refunds` input is provided [packages/core/src/service/helpers/order-modifier/order-modifier.ts:653-657]().
2.  **Execution**: Calls `PaymentService.createRefund` [packages/core/src/service/helpers/order-modifier/order-modifier.ts:678]() for each payment being refunded.
3.  **Linkage**: Associates the refund with the `OrderModification` entity [packages/core/src/service/helpers/order-modifier/order-modifier.ts:684]().

**Sources:** [packages/core/src/service/helpers/order-modifier/order-modifier.ts:610-688]()

## Dry Run Mode

The `dryRun` flag [packages/core/src/service/helpers/order-modifier/order-modifier.ts:648-650]() is a critical feature for Admin UIs to provide immediate feedback. When enabled, the `OrderModifier` applies all changes to the entities in memory and calculates the resulting prices, but does not commit any changes to the database. This allows the administrator to see the exact financial impact (price change, required refund) before finalizing.

**Sources:** [packages/core/src/service/helpers/order-modifier/order-modifier.ts:648-650]()

## Error Handling

The modification process returns a union of error types defined in the GraphQL schema [packages/core/src/api/schema/admin-api/order.api.graphql:367-424](). Common errors include:

-   `OrderModificationStateError`: Order not in the correct state for modification.
-   `NoChangesSpecifiedError`: The input contained no modifications.
-   `RefundPaymentIdMissingError`: Total decreased but no payment ID was provided for the refund.
-   `InsufficientStockError`: A quantity increase could not be fulfilled.

**Sources:** [packages/core/src/service/helpers/order-modifier/order-modifier.ts:390-395](), [packages/core/src/api/schema/admin-api/order.api.graphql:367-424]()

---

