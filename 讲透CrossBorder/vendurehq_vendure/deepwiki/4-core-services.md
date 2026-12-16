<!-- source: DeepWiki mcp.deepwiki.com · repo vendurehq/vendure · page 4 Core Services · fetched 2026-11-17 -->

# Core Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/e2e/collection.e2e-spec.ts](packages/core/e2e/collection.e2e-spec.ts)
- [packages/core/e2e/fixtures/test-payment-methods.ts](packages/core/e2e/fixtures/test-payment-methods.ts)
- [packages/core/e2e/graphql/shop-definitions.ts](packages/core/e2e/graphql/shop-definitions.ts)
- [packages/core/e2e/order-modification.e2e-spec.ts](packages/core/e2e/order-modification.e2e-spec.ts)
- [packages/core/e2e/order.e2e-spec.ts](packages/core/e2e/order.e2e-spec.ts)
- [packages/core/e2e/product-channel.e2e-spec.ts](packages/core/e2e/product-channel.e2e-spec.ts)
- [packages/core/e2e/product-option.e2e-spec.ts](packages/core/e2e/product-option.e2e-spec.ts)
- [packages/core/e2e/product.e2e-spec.ts](packages/core/e2e/product.e2e-spec.ts)
- [packages/core/e2e/shop-order.e2e-spec.ts](packages/core/e2e/shop-order.e2e-spec.ts)
- [packages/core/e2e/stock-control.e2e-spec.ts](packages/core/e2e/stock-control.e2e-spec.ts)
- [packages/core/src/api/resolvers/admin/collection.resolver.ts](packages/core/src/api/resolvers/admin/collection.resolver.ts)
- [packages/core/src/api/resolvers/admin/order.resolver.ts](packages/core/src/api/resolvers/admin/order.resolver.ts)
- [packages/core/src/api/resolvers/admin/product-option.resolver.ts](packages/core/src/api/resolvers/admin/product-option.resolver.ts)
- [packages/core/src/api/resolvers/admin/product.resolver.ts](packages/core/src/api/resolvers/admin/product.resolver.ts)
- [packages/core/src/api/resolvers/entity/collection-entity.resolver.ts](packages/core/src/api/resolvers/entity/collection-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/country-entity.resolver.ts](packages/core/src/api/resolvers/entity/country-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/facet-entity.resolver.ts](packages/core/src/api/resolvers/entity/facet-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/facet-value-entity.resolver.ts](packages/core/src/api/resolvers/entity/facet-value-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/product-entity.resolver.ts](packages/core/src/api/resolvers/entity/product-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/product-option-entity.resolver.ts](packages/core/src/api/resolvers/entity/product-option-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/product-option-group-entity.resolver.ts](packages/core/src/api/resolvers/entity/product-option-group-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/product-variant-entity.resolver.ts](packages/core/src/api/resolvers/entity/product-variant-entity.resolver.ts)
- [packages/core/src/api/resolvers/shop/shop-order.resolver.ts](packages/core/src/api/resolvers/shop/shop-order.resolver.ts)
- [packages/core/src/api/resolvers/shop/shop-products.resolver.ts](packages/core/src/api/resolvers/shop/shop-products.resolver.ts)
- [packages/core/src/api/schema/admin-api/collection.api.graphql](packages/core/src/api/schema/admin-api/collection.api.graphql)
- [packages/core/src/api/schema/admin-api/order.api.graphql](packages/core/src/api/schema/admin-api/order.api.graphql)
- [packages/core/src/api/schema/admin-api/product-option-group.api.graphql](packages/core/src/api/schema/admin-api/product-option-group.api.graphql)
- [packages/core/src/api/schema/admin-api/product.api.graphql](packages/core/src/api/schema/admin-api/product.api.graphql)
- [packages/core/src/config/payment/dummy-payment-method-handler.ts](packages/core/src/config/payment/dummy-payment-method-handler.ts)
- [packages/core/src/config/payment/example-payment-method-handler.ts](packages/core/src/config/payment/example-payment-method-handler.ts)
- [packages/core/src/config/payment/payment-method-eligibility-checker.ts](packages/core/src/config/payment/payment-method-eligibility-checker.ts)
- [packages/core/src/config/payment/payment-method-handler.ts](packages/core/src/config/payment/payment-method-handler.ts)
- [packages/core/src/service/helpers/locale-string-hydrator/locale-string-hydrator.ts](packages/core/src/service/helpers/locale-string-hydrator/locale-string-hydrator.ts)
- [packages/core/src/service/helpers/order-modifier/order-modifier.ts](packages/core/src/service/helpers/order-modifier/order-modifier.ts)
- [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts](packages/core/src/service/helpers/order-state-machine/order-state-machine.ts)
- [packages/core/src/service/helpers/order-state-machine/order-state.ts](packages/core/src/service/helpers/order-state-machine/order-state.ts)
- [packages/core/src/service/helpers/utils/order-utils.spec.ts](packages/core/src/service/helpers/utils/order-utils.spec.ts)
- [packages/core/src/service/helpers/utils/order-utils.ts](packages/core/src/service/helpers/utils/order-utils.ts)
- [packages/core/src/service/services/collection.service.ts](packages/core/src/service/services/collection.service.ts)
- [packages/core/src/service/services/fulfillment.service.ts](packages/core/src/service/services/fulfillment.service.ts)
- [packages/core/src/service/services/order.service.ts](packages/core/src/service/services/order.service.ts)
- [packages/core/src/service/services/payment.service.ts](packages/core/src/service/services/payment.service.ts)
- [packages/core/src/service/services/product-option-group.service.ts](packages/core/src/service/services/product-option-group.service.ts)
- [packages/core/src/service/services/product-option.service.ts](packages/core/src/service/services/product-option.service.ts)
- [packages/core/src/service/services/product-variant.service.ts](packages/core/src/service/services/product-variant.service.ts)
- [packages/core/src/service/services/product.service.ts](packages/core/src/service/services/product.service.ts)
- [packages/core/src/service/services/stock-movement.service.ts](packages/core/src/service/services/stock-movement.service.ts)

</details>



Core Services are the primary business logic layer in Vendure, responsible for managing orders, products, payments, fulfillment, and inventory operations. These services are implemented as NestJS `@Injectable()` classes that encapsulate domain logic and coordinate between entities, state machines, and data access layers.

This page provides an overview of the core service architecture and the main service categories. For detailed information on specific domains, see:
- Order lifecycle and payment processing: [Order Management](#4.1)
- Product and collection management: [Catalog Management](#4.2)
- Inventory tracking and stock movements: [Stock Management](#4.3)
- Tax calculation and zone strategies: [Tax System](#4.4)

## Service Architecture

Core services are located in `packages/core/src/service/services/` and follow a consistent architectural pattern:

### Service Component Interaction
```mermaid
graph TB
    Resolver["GraphQL Resolver<br/>(admin-order.resolver.ts,<br/>shop-order.resolver.ts)"]
    Service["Core Service<br/>(order.service.ts)"]
    Helper["Helper Services<br/>(order-calculator.ts,<br/>order-modifier.ts,<br/>order-state-machine.ts)"]
    Connection["TransactionalConnection"]
    Repository["TypeORM Repository"]
    Entity["Entity<br/>(order.entity.ts)"]
    EventBus["EventBus"]
    ConfigService["ConfigService"]
    
    Resolver -->|"@Transaction()"| Service
    Service --> Helper
    Service --> Connection
    Service --> EventBus
    Service --> ConfigService
    Connection --> Repository
    Repository --> Entity
    Service -->|"publish events"| EventBus
    
    Helper --> Connection
    Helper --> ConfigService
```

**Service Characteristics:**
- Decorated with `@Injectable()` for NestJS dependency injection [packages/core/src/service/services/order.service.ts:141]()
- Decorated with `@Instrument()` for performance monitoring [packages/core/src/service/services/order.service.ts:142]()
- Use `TransactionalConnection` for database access [packages/core/src/service/services/order.service.ts:145]()
- Publish domain events via `EventBus` [packages/core/src/service/services/order.service.ts:100]()
- Coordinate with helper classes for complex operations [packages/core/src/service/services/order.service.ts:150-153]()

**Sources:** [packages/core/src/service/services/order.service.ts:141-168](), [packages/core/src/service/services/collection.service.ts:77-99]()

## Main Service Categories

### Order Services

### Order Service Dependencies
```mermaid
graph LR
    OrderService["OrderService"]
    OrderModifier["OrderModifier"]
    OrderCalculator["OrderCalculator"]
    OrderStateMachine["OrderStateMachine"]
    PaymentService["PaymentService"]
    FulfillmentService["FulfillmentService"]
    
    OrderService --> OrderModifier
    OrderService --> OrderCalculator
    OrderService --> OrderStateMachine
    OrderService --> PaymentService
    OrderService --> FulfillmentService
    
    OrderModifier --> OrderCalculator
    OrderModifier --> StockMovementService["StockMovementService"]
    
    PaymentService --> PaymentStateMachine["PaymentStateMachine"]
    FulfillmentService --> FulfillmentStateMachine["FulfillmentStateMachine"]
```

| Service | Purpose | Key Methods | Location |
|---------|---------|-------------|----------|
| `OrderService` | Order lifecycle management, CRUD operations | `create()`, `addItemToOrder()`, `transitionToState()` | [packages/core/src/service/services/order.service.ts:143]() |
| `OrderModifier` | Order content modification | `modifyOrder()`, `updateOrderLineQuantity()` | [packages/core/src/service/helpers/order-modifier/order-modifier.ts:86]() |
| `OrderCalculator` | Price and tax calculations | `calculateOrderTotals()`, `applyPriceAdjustments()` | [packages/core/src/service/helpers/order-calculator/order-calculator.ts]() |
| `OrderStateMachine` | State transition validation | `transition()`, `getNextStates()` | [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:17]() |
| `PaymentService` | Payment processing and refunds | `createPayment()`, `settlePayment()`, `createRefund()` | [packages/core/src/service/services/payment.service.ts]() |
| `FulfillmentService` | Order fulfillment operations | `create()`, `transitionToState()` | [packages/core/src/service/services/fulfillment.service.ts]() |

**Sources:** [packages/core/src/service/services/order.service.ts:143-168](), [packages/core/src/service/helpers/order-modifier/order-modifier.ts:84-101](), [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:16-23]()

### Catalog Services

### Catalog Management Flow
```mermaid
graph TB
    ProductService["ProductService"]
    ProductVariantService["ProductVariantService"]
    CollectionService["CollectionService"]
    FacetValueService["FacetValueService"]
    AssetService["AssetService"]
    
    ProductService -->|"manages variants"| ProductVariantService
    ProductService -->|"assigns facets"| FacetValueService
    ProductService -->|"updates assets"| AssetService
    
    CollectionService -->|"filters variants"| ProductVariantService
    CollectionService -->|"applies filters"| CollectionFilters["collectionFilters<br/>(ConfigService)"]
    CollectionService -->|"enqueues jobs"| ApplyFiltersQueue["apply-collection-filters<br/>JobQueue"]
    
    ProductVariantService -->|"manages prices"| PriceService["ProductVariantPrice"]
    ProductVariantService -->|"tracks stock"| StockLevelService["StockLevelService"]
```

| Service | Purpose | Key Methods | Location |
|---------|---------|-------------|----------|
| `ProductService` | Product CRUD and channel assignment | `create()`, `update()`, `assignProductsToChannel()` | [packages/core/src/service/services/product.service.ts:57]() |
| `ProductVariantService` | Variant management and pricing | `create()`, `update()`, `applyChannelPriceAndTax()` | [packages/core/src/service/services/product-variant.service.ts:72]() |
| `CollectionService` | Dynamic collections with filters | `create()`, `update()`, `triggerApplyFiltersJob()` | [packages/core/src/service/services/collection.service.ts:79]() |
| `FacetValueService` | Faceted search/filtering support | `findByIds()`, `findByFacetId()` | [packages/core/src/service/services/facet-value.service.ts]() |
| `AssetService` | Asset management for products | `create()`, `updateFeaturedAsset()`, `updateEntityAssets()` | [packages/core/src/service/services/asset.service.ts]() |

**Sources:** [packages/core/src/service/services/product.service.ts:57-73](), [packages/core/src/service/services/product-variant.service.ts:72-91](), [packages/core/src/service/services/collection.service.ts:79-99]()

### Stock Management Services

```mermaid
graph TB
    StockMovementService["StockMovementService"]
    StockLevelService["StockLevelService"]
    
    StockMovementService -->|"creates"| Allocation["Allocation"]
    StockMovementService -->|"creates"| Sale["Sale"]
    StockMovementService -->|"creates"| Cancellation["Cancellation"]
    StockMovementService -->|"creates"| Release["Release"]
    StockMovementService -->|"creates"| StockAdjustment["StockAdjustment"]
    
    StockMovementService -->|"updates"| StockLevelService
    StockLevelService -->|"queries"| StockLevel["StockLevel<br/>(per location)"]
    
    OrderService["OrderService"] -->|"allocates on checkout"| StockMovementService
    FulfillmentService["FulfillmentService"] -->|"creates sales"| StockMovementService
    OrderModifier["OrderModifier"] -->|"releases/cancels"| StockMovementService
```

**Stock Movement Types:**
- `Allocation`: Reserved for an order (not yet fulfilled) [packages/core/src/entity/stock-movement/allocation.entity.ts]()
- `Sale`: Fulfilled and removed from inventory [packages/core/src/entity/stock-movement/sale.entity.ts]()
- `Cancellation`: Returned to inventory from fulfilled items [packages/core/src/entity/stock-movement/cancellation.entity.ts]()
- `Release`: Returned to inventory from allocated items [packages/core/src/entity/stock-movement/release.entity.ts]()
- `StockAdjustment`: Manual inventory adjustments [packages/core/src/entity/stock-movement/stock-adjustment.entity.ts]()

**Sources:** [packages/core/src/service/services/stock-movement.service.ts](), [packages/core/e2e/stock-control.e2e-spec.ts:163-238]()

## Service Interaction Patterns

### Order Item Addition Flow

```mermaid
sequenceDiagram
    participant Resolver as shop-order.resolver.ts
    participant OrderService as OrderService
    participant OrderModifier as OrderModifier
    participant StockMovement as StockMovementService
    participant OrderCalc as OrderCalculator
    participant EventBus as EventBus
    
    Resolver->>OrderService: addItemToOrder(productVariantId, quantity)
    OrderService->>OrderModifier: getExistingOrderLine()
    OrderModifier-->>OrderService: orderLine
    OrderService->>OrderModifier: constrainQuantityToSaleable()
    OrderModifier->>ProductVariantService: getSaleableStockLevel()
    ProductVariantService-->>OrderModifier: availableQuantity
    OrderModifier-->>OrderService: correctedQuantity
    OrderService->>OrderModifier: updateOrderLineQuantity()
    OrderService->>OrderCalc: applyPriceAdjustments(order)
    OrderCalc-->>OrderService: updatedOrder
    OrderService->>EventBus: publish(OrderLineEvent)
    OrderService-->>Resolver: updatedOrder
```

**Sources:** [packages/core/src/service/services/order.service.ts:143-168](), [packages/core/src/service/helpers/order-modifier/order-modifier.ts:116-150]()

### Collection Filter Application

```mermaid
sequenceDiagram
    participant Event as ProductEvent/ProductVariantEvent
    participant CollectionService as CollectionService
    participant JobQueue as apply-collection-filters
    participant Filter as CollectionFilter
    participant DB as Database
    
    Event->>CollectionService: onModuleInit() subscription
    CollectionService->>CollectionService: debounceTime(50ms)
    CollectionService->>JobQueue: add(applyFiltersJob)
    
    Note over JobQueue: Background processing
    JobQueue->>CollectionService: process job
    CollectionService->>Filter: apply(queryBuilder, args)
    Filter->>DB: build filtered query
    DB-->>Filter: matching variant IDs
    CollectionService->>DB: update collection.productVariants
    CollectionService->>EventBus: publish(CollectionModificationEvent)
```

**Sources:** [packages/core/src/service/services/collection.service.ts:104-145](), [packages/core/src/service/services/collection.service.ts:127-160]()

## State Machines

State machines enforce valid transitions and execute lifecycle hooks for orders, payments, and fulfillments.

### State Machine Architecture

```mermaid
graph TB
    StateMachine["FSM<State, Data><br/>(finite-state-machine.ts)"]
    Config["StateMachineConfig<br/>transitions<br/>onTransitionStart<br/>onTransitionEnd<br/>onError"]
    
    OrderStateMachine["OrderStateMachine"] --> StateMachine
    PaymentStateMachine["PaymentStateMachine"] --> StateMachine
    FulfillmentStateMachine["FulfillmentStateMachine"] --> StateMachine
    RefundStateMachine["RefundStateMachine"] --> StateMachine
    
    OrderStateMachine --> OrderProcess["OrderProcess[]<br/>(from VendureConfig)"]
    Config --> OrderProcess
    
    OrderProcess --> CustomTransitions["Custom Transitions"]
    OrderProcess --> Hooks["onTransitionStart()<br/>onTransitionEnd()<br/>onTransitionError()"]
```

| State Machine | Entity | Location |
|---------------|--------|----------|
| `OrderStateMachine` | `Order` | [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:17]() |
| `PaymentStateMachine` | `Payment` | [packages/core/src/service/helpers/payment-state-machine/payment-state.ts]() |
| `FulfillmentStateMachine` | `Fulfillment` | [packages/core/src/service/helpers/fulfillment-state-machine/fulfillment-state.ts]() |
| `RefundStateMachine` | `Refund` | [packages/core/src/service/helpers/refund-state-machine/refund-state-machine.ts]() |

**Sources:** [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:16-98](), [packages/core/src/service/helpers/order-state-machine/order-state.ts:1-80]()

### Order State Transitions

```mermaid
stateDiagram-v2
    [*] --> Created
    Created --> AddingItems
    AddingItems --> ArrangingPayment
    AddingItems --> Cancelled
    ArrangingPayment --> PaymentAuthorized
    ArrangingPayment --> PaymentSettled
    ArrangingPayment --> AddingItems
    ArrangingPayment --> Cancelled
    PaymentAuthorized --> PaymentSettled
    PaymentAuthorized --> Cancelled
    PaymentSettled --> PartiallyShipped
    PaymentSettled --> Shipped
    PaymentSettled --> PartiallyDelivered
    PaymentSettled --> Delivered
    PaymentSettled --> Cancelled
    PaymentSettled --> Modifying
    PartiallyShipped --> Shipped
    PartiallyShipped --> PartiallyDelivered
    PartiallyShipped --> Cancelled
    Shipped --> PartiallyDelivered
    Shipped --> Delivered
    Shipped --> Cancelled
    PartiallyDelivered --> Delivered
    PartiallyDelivered --> Cancelled
    Modifying --> ArrangingAdditionalPayment
    ArrangingAdditionalPayment --> PaymentSettled
    ArrangingAdditionalPayment --> Modifying
```

**Transition Methods:**
- `OrderStateMachine.transition()`: Validates and executes transition [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:38-43]()
- `OrderStateMachine.canTransition()`: Checks if transition is valid [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:29-31]()
- `OrderStateMachine.getNextStates()`: Returns valid next states [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:33-36]()

**Sources:** [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:16-98](), [packages/core/e2e/order.e2e-spec.ts:201-216]()

## Helper Services and Utilities

Services leverage specialized helper classes for complex operations:

1. **Calculation Helpers**: Encapsulate complex pricing, tax, and shipping calculations
   - `OrderCalculator` [packages/core/src/service/helpers/order-calculator/order-calculator.ts]()
   - `ShippingCalculator` [packages/core/src/service/helpers/shipping-calculator/shipping-calculator.ts]()
   - `ProductPriceApplicator` [packages/core/src/service/helpers/product-price-applicator/product-price-applicator.ts]()

2. **Query Helpers**: Build type-safe, filtered database queries
   - `ListQueryBuilder` [packages/core/src/service/helpers/list-query-builder/list-query-builder.ts]()

3. **Translation Helpers**: Handle multi-language entities
   - `TranslatableSaver` [packages/core/src/service/helpers/translatable-saver/translatable-saver.ts]()
   - `TranslatorService` [packages/core/src/service/helpers/translator/translator.service.ts]()
   - `LocaleStringHydrator` [packages/core/src/service/helpers/locale-string-hydrator/locale-string-hydrator.ts]()

4. **Validation Helpers**: Enforce business rules
   - `SlugValidator` [packages/core/src/service/helpers/slug-validator/slug-validator.ts]()

**Sources:** [packages/core/src/service/services/order.service.ts:144-168](), [packages/core/src/service/services/product.service.ts:59-72](), [packages/core/src/service/helpers/order-calculator/order-calculator.ts]()

## Event-Driven Architecture

Services publish domain events via `EventBus` to enable reactive behaviors:

**Common Events:**
- `OrderEvent`: Order created, updated, deleted [packages/core/src/event-bus/events/order-event.ts]()
- `OrderStateTransitionEvent`: Order state changed [packages/core/src/event-bus/events/order-state-transition-event.ts]()
- `OrderLineEvent`: Order line created, updated, deleted [packages/core/src/event-bus/events/order-line-event.ts]()
- `ProductEvent`: Product created, updated, deleted [packages/core/src/event-bus/events/product-event.ts]()
- `ProductVariantEvent`: Variant created, updated [packages/core/src/event-bus/events/product-variant-event.ts]()
- `CollectionModificationEvent`: Collection contents changed [packages/core/src/event-bus/events/collection-modification-event.ts]()

**Sources:** [packages/core/src/service/services/order.service.ts:100-106](), [packages/core/src/service/services/collection.service.ts:104-125]()

---

