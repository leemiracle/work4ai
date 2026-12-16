<!-- source: DeepWiki mcp.deepwiki.com · repo vendurehq/vendure · extra page Order State Machine · fetched 2026-11-17 -->

# Order State Machine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/e2e/fixtures/test-payment-methods.ts](packages/core/e2e/fixtures/test-payment-methods.ts)
- [packages/core/e2e/graphql/shop-definitions.ts](packages/core/e2e/graphql/shop-definitions.ts)
- [packages/core/e2e/order-modification.e2e-spec.ts](packages/core/e2e/order-modification.e2e-spec.ts)
- [packages/core/e2e/order-promotion.e2e-spec.ts](packages/core/e2e/order-promotion.e2e-spec.ts)
- [packages/core/e2e/order.e2e-spec.ts](packages/core/e2e/order.e2e-spec.ts)
- [packages/core/e2e/shop-order.e2e-spec.ts](packages/core/e2e/shop-order.e2e-spec.ts)
- [packages/core/e2e/stock-control.e2e-spec.ts](packages/core/e2e/stock-control.e2e-spec.ts)
- [packages/core/src/api/resolvers/admin/channel.resolver.ts](packages/core/src/api/resolvers/admin/channel.resolver.ts)
- [packages/core/src/api/resolvers/admin/order.resolver.ts](packages/core/src/api/resolvers/admin/order.resolver.ts)
- [packages/core/src/api/resolvers/admin/promotion.resolver.ts](packages/core/src/api/resolvers/admin/promotion.resolver.ts)
- [packages/core/src/api/resolvers/admin/seller.resolver.ts](packages/core/src/api/resolvers/admin/seller.resolver.ts)
- [packages/core/src/api/resolvers/admin/shipping-method.resolver.ts](packages/core/src/api/resolvers/admin/shipping-method.resolver.ts)
- [packages/core/src/api/resolvers/entity/order-entity.resolver.ts](packages/core/src/api/resolvers/entity/order-entity.resolver.ts)
- [packages/core/src/api/resolvers/shop/shop-order.resolver.ts](packages/core/src/api/resolvers/shop/shop-order.resolver.ts)
- [packages/core/src/api/schema/admin-api/channel.api.graphql](packages/core/src/api/schema/admin-api/channel.api.graphql)
- [packages/core/src/api/schema/admin-api/order.api.graphql](packages/core/src/api/schema/admin-api/order.api.graphql)
- [packages/core/src/api/schema/admin-api/shipping-method.api.graphql](packages/core/src/api/schema/admin-api/shipping-method.api.graphql)
- [packages/core/src/api/schema/common/channel.type.graphql](packages/core/src/api/schema/common/channel.type.graphql)
- [packages/core/src/api/schema/common/order.type.graphql](packages/core/src/api/schema/common/order.type.graphql)
- [packages/core/src/config/payment/dummy-payment-method-handler.ts](packages/core/src/config/payment/dummy-payment-method-handler.ts)
- [packages/core/src/config/payment/example-payment-method-handler.ts](packages/core/src/config/payment/example-payment-method-handler.ts)
- [packages/core/src/config/payment/payment-method-eligibility-checker.ts](packages/core/src/config/payment/payment-method-eligibility-checker.ts)
- [packages/core/src/config/payment/payment-method-handler.ts](packages/core/src/config/payment/payment-method-handler.ts)
- [packages/core/src/entity/order-line/order-line.entity.ts](packages/core/src/entity/order-line/order-line.entity.ts)
- [packages/core/src/entity/order/order.entity.ts](packages/core/src/entity/order/order.entity.ts)
- [packages/core/src/service/helpers/order-calculator/order-calculator.spec.ts](packages/core/src/service/helpers/order-calculator/order-calculator.spec.ts)
- [packages/core/src/service/helpers/order-calculator/order-calculator.ts](packages/core/src/service/helpers/order-calculator/order-calculator.ts)
- [packages/core/src/service/helpers/order-modifier/order-modifier.ts](packages/core/src/service/helpers/order-modifier/order-modifier.ts)
- [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts](packages/core/src/service/helpers/order-state-machine/order-state-machine.ts)
- [packages/core/src/service/helpers/order-state-machine/order-state.ts](packages/core/src/service/helpers/order-state-machine/order-state.ts)
- [packages/core/src/service/helpers/utils/order-utils.spec.ts](packages/core/src/service/helpers/utils/order-utils.spec.ts)
- [packages/core/src/service/helpers/utils/order-utils.ts](packages/core/src/service/helpers/utils/order-utils.ts)
- [packages/core/src/service/services/fulfillment.service.ts](packages/core/src/service/services/fulfillment.service.ts)
- [packages/core/src/service/services/order-testing.service.ts](packages/core/src/service/services/order-testing.service.ts)
- [packages/core/src/service/services/order.service.ts](packages/core/src/service/services/order.service.ts)
- [packages/core/src/service/services/payment-method.service.ts](packages/core/src/service/services/payment-method.service.ts)
- [packages/core/src/service/services/payment.service.ts](packages/core/src/service/services/payment.service.ts)
- [packages/core/src/service/services/promotion.service.ts](packages/core/src/service/services/promotion.service.ts)
- [packages/core/src/service/services/shipping-method.service.ts](packages/core/src/service/services/shipping-method.service.ts)
- [packages/core/src/service/services/stock-movement.service.ts](packages/core/src/service/services/stock-movement.service.ts)

</details>



## Purpose and Scope

The Order State Machine manages the lifecycle of an `Order` entity through a series of well-defined states and transitions. It enforces valid state changes, prevents invalid transitions, and provides hooks for custom business logic at each transition point. This system ensures orders progress correctly from creation through payment, fulfillment, and delivery or cancellation.

This document covers the order-level state machine. For payment-specific states, see [Payment Processing](#4.1.2). For fulfillment states, see the fulfillment system documentation.

**Sources:** [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:1-99](), [packages/core/src/service/helpers/order-state-machine/order-state.ts:1-61]()

---

## Core Order States

The base `OrderState` type defines the fundamental states that every order can be in. The system defines three base states, with additional states added by the `defaultOrderProcess`:

| State | Description |
|-------|-------------|
| `Created` | Initial state when an order is first instantiated |
| `Draft` | Order created via Admin API without activating it |
| `AddingItems` | Customer is actively adding items to their cart |
| `Cancelled` | Order has been cancelled (terminal state) |

The `defaultOrderProcess` extends these with:

| State | Description |
|-------|-------------|
| `ArrangingPayment` | Customer has proceeded to checkout |
| `PaymentAuthorized` | Payment has been authorized but not yet settled |
| `PaymentSettled` | Payment has been captured/settled |
| `PartiallyShipped` | Some order items have been shipped |
| `Shipped` | All items have been shipped |
| `PartiallyDelivered` | Some items have been delivered |
| `Delivered` | All items have been delivered (terminal state) |
| `Modifying` | Order is being modified post-completion |
| `ArrangingAdditionalPayment` | Additional payment needed after modification |

**Sources:** [packages/core/src/service/helpers/order-state-machine/order-state.ts:42-48](), [packages/core/src/entity/order/order.entity.ts:72-72]()

---

## Typical Order State Flow

The following diagram illustrates the standard progression of an order through the state machine:

Standard Order State Transitions
```mermaid
stateDiagram-v2
    [*] --> Created
    Created --> AddingItems: "OrderService.create()"
    Created --> Draft: "OrderService.createDraft()"
    
    AddingItems --> AddingItems: "addItemToOrder()"
    AddingItems --> ArrangingPayment: "transitionToState('ArrangingPayment')"
    AddingItems --> Cancelled: "cancelOrder()"
    
    ArrangingPayment --> PaymentAuthorized: "addPaymentToOrder() (Authorized)"
    ArrangingPayment --> AddingItems: "transitionToState('AddingItems')"
    
    PaymentAuthorized --> PaymentSettled: "settlePayment()"
    PaymentAuthorized --> Cancelled: "cancelOrder()"
    
    PaymentSettled --> PartiallyShipped: "createFulfillment() (Partial)"
    PaymentSettled --> Shipped: "createFulfillment() (Full)"
    PaymentSettled --> Modifying: "modifyOrder()"
    
    PartiallyShipped --> Shipped: "Fulfillment transitions"
    
    Shipped --> PartiallyDelivered: "transitionFulfillmentToState()"
    Shipped --> Delivered: "transitionFulfillmentToState()"
    
    PartiallyDelivered --> Delivered: "Complete Delivery"
    
    Modifying --> ArrangingAdditionalPayment: "Price Increase"
    Modifying --> PaymentSettled: "Price Decrease/No Change"
    
    ArrangingAdditionalPayment --> PaymentSettled: "addPaymentToOrder()"
    
    Delivered --> [*]
    Cancelled --> [*]
    
    Draft --> AddingItems: "transitionToState('AddingItems')"
```

**Sources:** [packages/core/src/service/helpers/order-state-machine/order-state.ts:7-40](), [packages/core/src/service/services/order.service.ts:460-466]()

---

## OrderStateMachine Architecture

### Class Structure

Order State Machine Code Entities
```mermaid
graph TB
    subgraph "Configuration Space"
        VendureConfig["VendureConfig"]
        OrderOptions["OrderOptions.process"]
        OrderProcess["OrderProcess Interface"]
    end
    
    subgraph "Logic Space"
        OrderStateMachine["OrderStateMachine Class"]
        FSM["FSM Utility Class"]
        StateMachineConfig["StateMachineConfig Type"]
    end
    
    subgraph "Execution Space"
        OrderService["OrderService"]
        Order["Order Entity"]
        RequestContext["RequestContext"]
    end
    
    VendureConfig --> OrderOptions
    OrderOptions --> OrderProcess
    OrderProcess --> OrderStateMachine
    
    OrderStateMachine --> StateMachineConfig
    OrderStateMachine --> FSM
    
    OrderService --> OrderStateMachine
    OrderService -- "updates" --> Order
    
    FSM -- "validates" --> Order
```

The `OrderStateMachine` class is responsible for:
- Merging all configured `OrderProcess` transition definitions [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:48-52]().
- Validating the transition graph for consistency [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:54-58]().
- Delegating actual transitions to the `FSM` class [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:39-41]().
- Coordinating lifecycle hooks (`onTransitionStart`, `onTransitionEnd`) across all registered processes [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:64-82]().

**Sources:** [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:16-98]()

---

## OrderStateMachine Class Methods

The `OrderStateMachine` provides the following public interface:

### `getInitialState()`
Returns `'Created'`, the starting state for all new orders.

**Source:** [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:25-27]()

### `canTransition(currentState, newState)`
Returns a boolean indicating whether transitioning from `currentState` to `newState` is allowed by the configured transition rules using the `FSM` utility.

**Source:** [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:29-31]()

### `getNextStates(order)`
Returns an array of all states that the given order can transition to from its current state.

**Source:** [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:33-36]()

### `transition(ctx, order, state)`
Attempts to transition the order to the specified state. It executes all `onTransitionStart` hooks; if any returns `false` or a `string`, the transition is aborted. On success, it updates `order.state` and runs `onTransitionEnd` hooks.

**Source:** [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:38-43]()

---

## OrderProcess Configuration

The state machine is configured via one or more `OrderProcess` objects passed to `VendureConfig.orderOptions.process`. Each `OrderProcess` defines:

### Transition Definitions
A `Transitions` object mapping state names to arrays of target states. Multiple definitions are merged during the `OrderStateMachine` initialization.

```typescript
// Example merge logic in OrderStateMachine
const allTransitions = orderProcesses.reduce(
    (transitions, process) =>
        mergeTransitionDefinitions(transitions, process.transitions as Transitions<any>),
    {} as Transitions<OrderState>,
);
```

**Source:** [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:48-52]()

### Lifecycle Hooks

| Hook | When Called | Return Value |
|------|-------------|--------------|
| `onTransitionStart` | Before attempting transition | `false` or `string` blocks transition |
| `onTransitionEnd` | After successful transition | Return value ignored |
| `onTransitionError` | When transition fails | Used for logging/cleanup |

**Sources:** [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:64-91](), [packages/core/src/service/helpers/order-state-machine/order-state.ts:50-60]()

---

## State Transitions in Practice

### Triggering Transitions from OrderService

The `OrderService` is the primary consumer of the `OrderStateMachine`. It wraps transitions in the `transitionToState` method which also handles persistence and event publishing.

Service Transition Data Flow
```mermaid
graph LR
    subgraph "OrderService Methods"
        OS_AddPayment["addPaymentToOrder()"]
        OS_Settle["settlePayment()"]
        OS_Cancel["cancelOrder()"]
        OS_Fulfill["createFulfillment()"]
    end
    
    subgraph "State Machine Logic"
        OSM_Transition["OrderStateMachine.transition()"]
        FSM_Logic["FSM.transitionTo()"]
    end
    
    subgraph "Persistence & Events"
        DB_Save["TransactionalConnection.save()"]
        EventBus["EventBus.publish(OrderStateTransitionEvent)"]
    end
    
    OS_AddPayment --> OSM_Transition
    OS_Settle --> OSM_Transition
    OS_Cancel --> OSM_Transition
    OS_Fulfill --> OSM_Transition
    
    OSM_Transition --> FSM_Logic
    FSM_Logic --> DB_Save
    DB_Save --> EventBus
```

**Sources:** [packages/core/src/service/services/order.service.ts:449-466](), [packages/core/src/service/services/order.service.ts:1011-1022]()

---

## State Validation and Error Handling

### Validation on Initialization

When the `OrderStateMachine` initializes, it validates the merged transition definitions using `validateTransitionDefinition`. This ensures that the state graph is valid and that an initial state exists.

**Source:** [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:54-61]()

### Runtime Transition Errors

When a transition fails (either because it is disallowed by the graph or blocked by an `onTransitionStart` hook):

1. The `onError` handler in `OrderStateMachine` is called [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:83-90]().
2. It throws an `IllegalOperationError` [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:91-94]().
3. In the GraphQL API, this is often caught and returned as an `OrderStateTransitionError` [packages/core/src/common/error/generated-graphql-shop-errors.ts:73]().

---

## Order State History

Every state transition is recorded as a `HistoryEntry`. This is handled within the `OrderService.transitionToState` method, which calls the `HistoryService` to create an entry of type `ORDER_STATE_TRANSITION`.

**Sources:** [packages/core/src/service/services/order.service.ts:1019-1022](), [packages/core/src/entity/history-entry/history-entry.entity.ts:23-23]()

---

## Integration with Other Systems

### Order Calculator
The `OrderCalculator` is invoked during transitions that might affect pricing (like moving back to `AddingItems` from `ArrangingPayment`). It applies taxes, promotions, and shipping calculations.

**Source:** [packages/core/src/service/helpers/order-calculator/order-calculator.ts:53-110]()

### Stock Management
Transitions to states like `PaymentSettled` or `Cancelled` trigger stock movements (Allocations, Sales, or Releases) via the `StockMovementService`.

**Source:** [packages/core/src/service/helpers/order-modifier/order-modifier.ts:93-93]()

### Promotions
Promotions are re-validated and applied during the `AddingItems` and `ArrangingPayment` states. Once an order is no longer active (placed), the promotions are "locked" to the order.

**Source:** [packages/core/src/service/services/promotion.service.ts:164-175]()

---

## Summary

The Order State Machine is a centralized logic provider that ensures the integrity of the order lifecycle. By combining a rigid state graph with flexible `OrderProcess` hooks, Vendure allows for complex e-commerce workflows (like multi-stage approvals or external ERP integrations) while maintaining a consistent core state.

**Sources:** [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:1-99](), [packages/core/src/service/services/order.service.ts:141-168]()

---

