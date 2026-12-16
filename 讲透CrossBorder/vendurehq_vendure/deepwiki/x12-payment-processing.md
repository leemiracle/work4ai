<!-- source: DeepWiki mcp.deepwiki.com · repo vendurehq/vendure · extra page Payment Processing · fetched 2026-11-17 -->

# Payment Processing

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



## Purpose and Scope

This document covers the payment processing system in Vendure, including payment creation, authorization, settlement, cancellation, and refunds. It explains the payment lifecycle, the `PaymentMethodHandler` extension system, and how payments integrate with the order workflow via the `OrderService` and `PaymentService`.

For information about the overall order lifecycle and state management, see [Order State Machine (4.1.1)](). For order modification and adjustments after payment, see [Order Modification (4.1.3)]().

---

## Payment Lifecycle Overview

Payments in Vendure follow a finite state machine pattern. The system supports both single-stage (immediate settlement) and two-stage (authorize then settle) payment flows, managed by the `PaymentStateMachine`.

### Payment States

| State | Description | Transitions To |
|-------|-------------|----------------|
| `Created` | Initial state when payment entity is created. | `Authorized`, `Settled`, `Declined`, `Error` |
| `Authorized` | Payment amount has been authorized but not captured. | `Settled`, `Cancelled`, `Error` |
| `Settled` | Payment has been captured/settled successfully. | (final state) |
| `Cancelled` | Authorized payment was cancelled before settlement. | (final state) |
| `Declined` | Payment was declined by the payment provider. | (final state) |
| `Error` | An error occurred during payment processing. | (final state) |

**Sources:** [packages/core/src/service/helpers/payment-state-machine/payment-state.ts:1-17](), [packages/core/src/service/services/payment.service.ts:57-57]()

### Payment State Machine Diagram

```mermaid
stateDiagram-v2
    [*] --> Created: Payment initialized
    Created --> Authorized: createPayment returns "Authorized"
    Created --> Settled: createPayment returns "Settled"
    Created --> Declined: createPayment returns "Declined"
    Created --> Error: createPayment returns "Error"
    
    Authorized --> Settled: settlePayment() successful
    Authorized --> Cancelled: cancelPayment() called
    Authorized --> Error: settlement/cancellation failed
    
    Settled --> [*]
    Cancelled --> [*]
    Declined --> [*]
    Error --> [*]
```

**Sources:** [packages/core/src/service/helpers/payment-state-machine/payment-state.ts:1-17](), [packages/core/src/service/services/payment.service.ts:131-147]()

---

## Payment Creation Flow

The payment creation process involves coordination between the Shop API, `OrderService`, `PaymentService`, and the configured `PaymentMethodHandler`.

### Data Flow: Shop API to Handler

```mermaid
sequenceDiagram
    participant C as Shop Client
    participant R as ShopOrderResolver
    participant OS as OrderService
    participant PS as PaymentService
    participant H as PaymentMethodHandler
    participant DB as TransactionalConnection (DB)
    
    C->>R: addPaymentToOrder(input)
    R->>OS: addPaymentToOrder(ctx, orderId, input)
    OS->>PS: createPayment(ctx, order, amount, method, metadata)
    PS->>H: createPayment(ctx, order, amount, args, metadata)
    H-->>PS: CreatePaymentResult
    PS->>DB: save(new Payment)
    PS->>OS: return Payment
    OS->>OS: transitionOrderToState(ctx, orderId, 'PaymentSettled' | 'PaymentAuthorized')
    OS-->>R: return Order
    R-->>C: AddPaymentToOrderResult
```

**Sources:** [packages/core/src/api/resolvers/shop/shop-order.resolver.ts:421-440](), [packages/core/src/service/services/order.service.ts:1299-1367](), [packages/core/src/service/services/payment.service.ts:104-148]()

### Key Implementation Details

1.  **OrderService.addPaymentToOrder**: Validates that the order is in the `ArrangingPayment` state before proceeding. It calculates the required amount and calls the `PaymentService`. [packages/core/src/service/services/order.service.ts:1299-1315]()
2.  **PaymentService.createPayment**: Retrieves the `PaymentMethodHandler` and its associated `PaymentMethodEligibilityChecker`. If the checker passes, it executes the handler's `createPayment` method. [packages/core/src/service/services/payment.service.ts:111-130]()
3.  **Order Transition**: After a payment is created, the `OrderService` checks if the order is now fully covered by payments using `totalCoveredByPayments()`. If so, it transitions the order state. [packages/core/src/service/services/order.service.ts:1347-1364]()

---

## PaymentMethodHandler Integration

Vendure integrates with payment providers via the `PaymentMethodHandler` class. This class abstracts the provider-specific logic for authorization, settlement, and refunds.

### Code Entity Association

| Logic Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| **Handler Definition** | `PaymentMethodHandler` | [packages/core/src/config/payment/payment-method-handler.ts:89-89]() |
| **Creation Result** | `CreatePaymentResult` | [packages/core/src/config/payment/payment-method-handler.ts:14-34]() |
| **Settlement Logic** | `settlePayment()` | [packages/core/src/config/payment/payment-method-handler.ts:177-184]() |
| **Refund Logic** | `createRefund()` | [packages/core/src/config/payment/payment-method-handler.ts:272-280]() |

### Handler Interface Overview

A handler must implement `createPayment` and optionally `settlePayment`, `cancelPayment`, and `createRefund`.

```typescript
// Example Handler Implementation Structure
export const myPaymentHandler = new PaymentMethodHandler({
    code: 'my-payment-provider',
    args: { apiKey: { type: 'string' } },
    createPayment: async (ctx, order, amount, args, metadata) => {
        // Provider logic here
        return {
            amount,
            state: 'Authorized',
            transactionId: 'abc-123',
            metadata: { custom: 'data' }
        };
    },
    settlePayment: async (ctx, order, payment, args) => {
        // Capture logic here
        return { success: true };
    }
});
```

**Sources:** [packages/core/src/config/payment/payment-method-handler.ts:135-167](), [packages/core/src/config/payment/payment-method-handler.ts:177-204]()

---

## Settlement and Refunds

### Payment Settlement

Settlement is the process of capturing an "Authorized" payment. This is typically an administrative action performed via the Admin API.

*   **Mutation**: `settlePayment(id: ID!)` [packages/core/src/api/schema/admin-api/order.api.graphql:9-9]()
*   **Service Method**: `OrderService.settlePayment()` calls `PaymentService.settlePayment()`, which triggers the handler's `settlePayment` method. [packages/core/src/service/services/order.service.ts:1369-1422]()

### Refund Processing

Refunds are associated with a specific `Payment`. Vendure supports full and partial refunds.

```mermaid
graph TD
    A["Admin: refundOrder(input)"] --> B["OrderService: refundOrder()"]
    B --> C["Validate Amount <= (Payment - Refunds)"]
    C --> D["PaymentService: createRefund()"]
    D --> E["Handler: createRefund()"]
    E --> F["Refund Entity Created"]
    F --> G["Order Lines Adjusted"]
```

**Sources:** [packages/core/src/service/services/order.service.ts:1681-1834](), [packages/core/src/service/services/payment.service.ts:211-294]()

#### Refund State Machine
Refunds also use a state machine with states: `Pending`, `Settled`, `Failed`. If a handler does not implement `createRefund`, the refund is created in a `Pending` state and must be manually settled via `settleRefund`.

**Sources:** [packages/core/src/service/helpers/refund-state-machine/refund-state.ts:1-20](), [packages/core/src/service/services/order.service.ts:1836-1863]()

---

## Multiple Payments and Coverage

Vendure allows an order to be paid for using multiple payments (e.g., Gift Card + Credit Card).

### Coverage Calculation Logic
The system uses the `totalCoveredByPayments` utility to determine if an order is ready to transition to `PaymentSettled`.

```typescript
// Logic found in order-utils.ts
export function totalCoveredByPayments(order: Order, state?: PaymentState | PaymentState[]): number {
    // Sums all payments where state is not 'Error' or 'Declined'
    // Subtracts any 'Settled' refunds from the total
}
```

**Sources:** [packages/core/src/service/helpers/utils/order-utils.ts:18-43]()

### Manual Payments
Administrators can add manual payments to an order (e.g., for bank transfers or cash) using the `addManualPaymentToOrder` mutation. This bypasses external provider logic but still creates a `Payment` entity and updates the order's coverage.

**Sources:** [packages/core/src/api/schema/admin-api/order.api.graphql:32-40](), [packages/core/src/service/services/order.service.ts:1477-1532]()

---

