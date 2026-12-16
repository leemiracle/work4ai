<!-- source: DeepWiki mcp.deepwiki.com · repo vendurehq/vendure · extra page Stock Locations and Levels · fetched 2026-11-17 -->

# Stock Locations and Levels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/guides/core-concepts/taxes/index.mdx](docs/docs/guides/core-concepts/taxes/index.mdx)
- [license/signatures/version1/cla.json](license/signatures/version1/cla.json)
- [packages/admin-ui/src/lib/core/src/shared/components/product-multi-selector-dialog/product-multi-selector-dialog.component.html](packages/admin-ui/src/lib/core/src/shared/components/product-multi-selector-dialog/product-multi-selector-dialog.component.html)
- [packages/admin-ui/src/lib/core/src/shared/components/product-multi-selector-dialog/product-multi-selector-dialog.component.scss](packages/admin-ui/src/lib/core/src/shared/components/product-multi-selector-dialog/product-multi-selector-dialog.component.scss)
- [packages/core/e2e/fixtures/test-payment-methods.ts](packages/core/e2e/fixtures/test-payment-methods.ts)
- [packages/core/e2e/graphql/shop-definitions.ts](packages/core/e2e/graphql/shop-definitions.ts)
- [packages/core/e2e/order-modification.e2e-spec.ts](packages/core/e2e/order-modification.e2e-spec.ts)
- [packages/core/e2e/order.e2e-spec.ts](packages/core/e2e/order.e2e-spec.ts)
- [packages/core/e2e/shop-order.e2e-spec.ts](packages/core/e2e/shop-order.e2e-spec.ts)
- [packages/core/e2e/stock-control-multi-location.e2e-spec.ts](packages/core/e2e/stock-control-multi-location.e2e-spec.ts)
- [packages/core/e2e/stock-control.e2e-spec.ts](packages/core/e2e/stock-control.e2e-spec.ts)
- [packages/core/src/api/resolvers/admin/order.resolver.ts](packages/core/src/api/resolvers/admin/order.resolver.ts)
- [packages/core/src/api/resolvers/shop/shop-order.resolver.ts](packages/core/src/api/resolvers/shop/shop-order.resolver.ts)
- [packages/core/src/api/schema/admin-api/order.api.graphql](packages/core/src/api/schema/admin-api/order.api.graphql)
- [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts](packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts)
- [packages/core/src/config/payment/dummy-payment-method-handler.ts](packages/core/src/config/payment/dummy-payment-method-handler.ts)
- [packages/core/src/config/payment/example-payment-method-handler.ts](packages/core/src/config/payment/example-payment-method-handler.ts)
- [packages/core/src/config/payment/payment-method-eligibility-checker.ts](packages/core/src/config/payment/payment-method-eligibility-checker.ts)
- [packages/core/src/config/payment/payment-method-handler.ts](packages/core/src/config/payment/payment-method-handler.ts)
- [packages/core/src/config/tax/address-based-tax-zone-strategy.spec.ts](packages/core/src/config/tax/address-based-tax-zone-strategy.spec.ts)
- [packages/core/src/config/tax/address-based-tax-zone-strategy.ts](packages/core/src/config/tax/address-based-tax-zone-strategy.ts)
- [packages/core/src/config/tax/default-tax-zone-strategy.ts](packages/core/src/config/tax/default-tax-zone-strategy.ts)
- [packages/core/src/config/tax/tax-zone-strategy.ts](packages/core/src/config/tax/tax-zone-strategy.ts)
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



This page documents the fundamental entities used for inventory tracking in Vendure: `StockLocation` and `StockLevel`. These entities enable single-location and multi-location inventory management by tracking stock quantities for each product variant at each physical or logical storage location.

For information about how stock is allocated and managed across multiple channels, see [MultiChannelStockLocationStrategy](4.3.2). For broader stock management concepts including stock movements, see [Stock Management](4.3).

---

## Entity Overview

Vendure's inventory system separates the concept of storage locations from the stock quantities themselves:

- **StockLocation**: Represents a physical warehouse, store, or logical inventory location.
- **StockLevel**: Tracks the actual stock quantities for a specific `ProductVariant` at a specific `StockLocation`.

This separation enables:
- Multiple storage locations per variant.
- Independent stock tracking at each location.
- Channel-specific stock location assignments.
- Flexible stock allocation strategies.

**Sources:** [packages/core/e2e/stock-control-multi-location.e2e-spec.ts:113-133]()

---

## StockLocation Entity

### Entity Definition

```mermaid
classDiagram
    class StockLocation {
        +ID id
        +string name
        +string description
        +Channel[] channels
        +DateTime createdAt
        +DateTime updatedAt
    }
    
    class Channel {
        +ID id
        +string code
    }
    
    StockLocation "1" --> "*" Channel : "channels"
```

**Diagram: StockLocation Entity Structure**

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `id` | `ID` | Unique identifier. |
| `name` | `string` | Human-readable name (e.g., "Main Warehouse", "London Store"). |
| `description` | `string` | Optional detailed description. |
| `channels` | `Channel[]` | Channels this location serves (many-to-many relation). |
| `createdAt` | `DateTime` | Creation timestamp. |
| `updatedAt` | `DateTime` | Last update timestamp. |

### Default Stock Location

Every Vendure installation includes a default stock location created during initialization, named "Default Stock Location". This location serves as the fallback for stock tracking when no other locations are configured.

**Sources:** [packages/core/e2e/stock-control-multi-location.e2e-spec.ts:113-119]()

### Creating and Updating Stock Locations

Stock locations are managed via the Admin API using `createStockLocation` and `updateStockLocation` mutations.

```graphql
mutation CreateStockLocation($input: CreateStockLocationInput!) {
    createStockLocation(input: $input) {
        id
        name
        description
    }
}
```

**Sources:** [packages/core/e2e/stock-control-multi-location.e2e-spec.ts:136-152](), [packages/core/e2e/stock-control-multi-location.e2e-spec.ts:154-171]()

---

## StockLevel Entity

### Entity Definition

```mermaid
erDiagram
    "ProductVariant" ||--o{ "StockLevel" : "has many"
    "StockLocation" ||--o{ "StockLevel" : "has many"
    
    "ProductVariant" {
        ID id
        string sku
    }
    
    "StockLocation" {
        ID id
        string name
    }
    
    "StockLevel" {
        ID productVariantId FK
        ID stockLocationId FK
        int stockOnHand
        int stockAllocated
    }
```

**Diagram: StockLevel Entity Relationships**

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `productVariantId` | `ID` | Foreign key to `ProductVariant`. |
| `stockLocationId` | `ID` | Foreign key to `StockLocation`. |
| `stockOnHand` | `int` | Physical inventory count at this location. |
| `stockAllocated` | `int` | Quantity reserved for pending orders. |

### Composite Key and Constraints

The combination of `productVariantId` and `stockLocationId` forms a unique constraint, ensuring each variant has at most one stock level record per location.

**Sources:** [packages/core/e2e/stock-control-multi-location.e2e-spec.ts:578-594](), [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:167-179]()

---

## Stock Quantities Explained

### Stock On Hand

`stockOnHand` represents the physical inventory count at a location. This value:
- Increases when stock is received (via stock adjustments or returns).
- Decreases when items are fulfilled and shipped.
- Is independent of order allocations.

### Stock Allocated

`stockAllocated` represents quantities reserved for orders that have been placed but not yet fulfilled:
- Increases when items are added to orders and the order reaches a state requiring stock allocation (determined by `OrderPlacedStrategy`).
- Decreases when orders are fulfilled (converted to a Sale) or cancelled (Release).
- Does not reduce physical inventory until fulfillment.

### Available Stock Calculation

The saleable/available stock at a location is calculated as:

`availableStock = stockOnHand - stockAllocated - outOfStockThreshold`

Where `outOfStockThreshold` is a safety buffer configured per variant or globally.

**Sources:** [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:112-134](), [packages/core/src/service/helpers/order-modifier/order-modifier.ts:116-132]()

---

## Creating and Managing Stock Levels

### Multi-Location Distribution

A single `ProductVariant` can have stock levels at multiple locations. When querying variants, the `stockLevels` field provides the breakdown per location, while top-level `stockOnHand` fields typically aggregate these values based on the active `StockLocationStrategy`.

**Sources:** [packages/core/e2e/stock-control-multi-location.e2e-spec.ts:173-204](), [packages/core/e2e/stock-control-multi-location.e2e-spec.ts:578-594]()

### Updating Stock Quantities

Stock quantities are modified through:

1.  **Manual Updates**: Via the `updateProductVariants` mutation in the Admin API.
2.  **Order Lifecycle Events**: Handled by `StockMovementService`, which creates `Allocation`, `Sale`, `Release`, and `Cancellation` entities.

```mermaid
stateDiagram-v2
    [*] --> "Created" : "Variant created"
    "Created" --> "StockAdded" : "Manual update (stockOnHand)"
    "StockAdded" --> "Allocated" : "Order Placed (stockAllocated++)"
    "Allocated" --> "Fulfilled" : "Fulfillment (stockOnHand--, stockAllocated--)"
    "Allocated" --> "Released" : "Cancellation (stockAllocated--)"
    "Fulfilled" --> "Cancelled" : "Refund/Return (stockOnHand++)"
```

**Diagram: StockLevel Lifecycle and State Transitions**

**Sources:** [packages/core/e2e/stock-control-multi-location.e2e-spec.ts:243-527](), [packages/core/src/service/helpers/order-modifier/order-modifier.ts:50-53]()

---

## Integration with Stock Location Strategy

The `StockLocationStrategy` (and specifically the `MultiChannelStockLocationStrategy`) determines how these entities are used during order processing:

1.  **Filtering by Channel**: It filters `StockLocation` entities based on the current `RequestContext` channel.
2.  **Allocation Selection**: It determines which location's `StockLevel` should be updated when an order is placed.
3.  **Availability Calculation**: It aggregates `StockLevel` data across permitted locations to return the `saleableStockLevel` for a variant.

**Sources:** [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:19-31](), [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:97-136](), [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:143-161]()

---

