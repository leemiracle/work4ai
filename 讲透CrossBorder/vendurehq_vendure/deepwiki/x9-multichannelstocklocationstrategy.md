<!-- source: DeepWiki mcp.deepwiki.com · repo vendurehq/vendure · extra page MultiChannelStockLocationStrategy · fetched 2026-11-17 -->

# MultiChannelStockLocationStrategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/guides/core-concepts/taxes/index.mdx](docs/docs/guides/core-concepts/taxes/index.mdx)
- [license/signatures/version1/cla.json](license/signatures/version1/cla.json)
- [packages/admin-ui/src/lib/core/src/shared/components/product-multi-selector-dialog/product-multi-selector-dialog.component.html](packages/admin-ui/src/lib/core/src/shared/components/product-multi-selector-dialog/product-multi-selector-dialog.component.html)
- [packages/admin-ui/src/lib/core/src/shared/components/product-multi-selector-dialog/product-multi-selector-dialog.component.scss](packages/admin-ui/src/lib/core/src/shared/components/product-multi-selector-dialog/product-multi-selector-dialog.component.scss)
- [packages/core/e2e/stock-control-multi-location.e2e-spec.ts](packages/core/e2e/stock-control-multi-location.e2e-spec.ts)
- [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts](packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts)
- [packages/core/src/config/tax/address-based-tax-zone-strategy.spec.ts](packages/core/src/config/tax/address-based-tax-zone-strategy.spec.ts)
- [packages/core/src/config/tax/address-based-tax-zone-strategy.ts](packages/core/src/config/tax/address-based-tax-zone-strategy.ts)
- [packages/core/src/config/tax/default-tax-zone-strategy.ts](packages/core/src/config/tax/default-tax-zone-strategy.ts)
- [packages/core/src/config/tax/tax-zone-strategy.ts](packages/core/src/config/tax/tax-zone-strategy.ts)

</details>



The `MultiChannelStockLocationStrategy` is the default implementation of the `StockLocationStrategy` interface that manages inventory across multiple stock locations while respecting channel assignments. It determines stock availability and allocates inventory based on which stock locations are associated with the active channel.

This strategy became the default in Vendure 3.1.0, replacing the `DefaultStockLocationStrategy` which does not consider channel assignments. For general stock management concepts, see [Stock Management](#4.3). For information about multi-channel architecture, see [Multi-Channel Architecture](#8.3).

## Overview

In a multi-channel e-commerce setup, different channels (e.g., B2B portal, retail storefront, wholesale platform) may have access to different stock locations. The `MultiChannelStockLocationStrategy` ensures that:

1. Stock availability calculations only include stock from locations assigned to the active channel [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:71-72]]().
2. Stock allocations are made only from locations accessible to the channel [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:92-95]]().
3. Channel-location relationships are cached for performance [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:140-142]]().
4. Inventory tracking settings (`trackInventory`, `outOfStockThreshold`) are respected per variant [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:93-95]]().

```mermaid
graph TB
    Request["RequestContext (ctx)"]
    Strategy["MultiChannelStockLocationStrategy"]
    CacheLayer["channelIdCache (Cache)"]
    
    Request -->|"ctx.channelId"| Strategy
    Strategy -->|"Check cache"| CacheLayer
    
    subgraph "Stock Locations"
        SL1["StockLocation 1<br/>Channels: A, B"]
        SL2["StockLocation 2<br/>Channels: B, C"]
        SL3["StockLocation 3<br/>Channels: A"]
    end
    
    subgraph "If Channel B Active"
        Result["Available from:<br/>StockLocation 1<br/>StockLocation 2"]
    end
    
    Strategy -->|"stockLevelAppliesToActiveChannel"| SL1
    Strategy -->|"stockLevelAppliesToActiveChannel"| SL2
    Strategy -->|"stockLevelAppliesToActiveChannel"| SL3
    
    SL1 -.->|"Match"| Result
    SL2 -.->|"Match"| Result
    SL3 -.->|"No match"| Result
```

Sources: [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:19-31](), [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:143-161]()

## Key Components

### Entity Relationships

The strategy operates on several core entities that define the relationship between products, stock, locations, and channels:

```mermaid
graph LR
    ProductVariant["ProductVariant"]
    StockLevel["StockLevel"]
    StockLocation["StockLocation"]
    Channel["Channel"]
    OrderLine["OrderLine"]
    
    ProductVariant -->|"has multiple"| StockLevel
    StockLevel -->|"belongs to"| StockLocation
    StockLocation -->|"assigned to multiple"| Channel
    OrderLine -->|"references"| ProductVariant
    OrderLine -->|"created in"| Channel
    
    StockLevel -->|"stockOnHand<br/>stockAllocated"| StockLevel
```

Sources: [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:10-13]()

### Class Structure

```mermaid
classDiagram
    class StockLocationStrategy {
        <<interface>>
        +getAvailableStock()
        +forAllocation()
    }
    
    class BaseStockLocationStrategy {
        #connection: TransactionalConnection
        +init(injector: Injector)
    }
    
    class MultiChannelStockLocationStrategy {
        -cacheService: CacheService
        -channelIdCache: Cache
        -eventBus: EventBus
        -globalSettingsService: GlobalSettingsService
        -requestContextCache: RequestContextCacheService
        +getAvailableStock(ctx, productVariantId, stockLevels)
        +forAllocation(ctx, stockLocations, orderLine, quantity)
        -stockLevelAppliesToActiveChannel(ctx, stockLevel)
        -getStockLevelsForVariant(ctx, productVariantId)
        -getVariantStockSettings(ctx, variant)
        -getCacheKey(stockLocationId)
    }
    
    StockLocationStrategy <|.. BaseStockLocationStrategy
    BaseStockLocationStrategy <|-- MultiChannelStockLocationStrategy
```

Sources: [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:32-196]()

## Core Methods

### getAvailableStock()

The `getAvailableStock()` method calculates the total available stock for a `ProductVariant` by summing stock levels only from locations assigned to the active channel.

```mermaid
sequenceDiagram
    participant Caller
    participant Strategy as MultiChannelStockLocationStrategy
    participant Cache as channelIdCache
    participant DB as TransactionalConnection
    
    Caller->>Strategy: getAvailableStock(ctx, variantId, stockLevels)
    
    loop For each StockLevel
        Strategy->>Cache: get(stockLocationId)
        alt Cache Hit
            Cache-->>Strategy: channelIds[]
        else Cache Miss
            Strategy->>DB: getEntityOrThrow(StockLocation)
            DB-->>Strategy: StockLocation with channels
            Strategy->>Cache: set(stockLocationId, channelIds[])
        end
        
        alt ctx.channelId in channelIds
            Strategy->>Strategy: stockOnHand += level.stockOnHand
            Strategy->>Strategy: stockAllocated += level.stockAllocated
        end
    end
    
    Strategy-->>Caller: {stockOnHand, stockAllocated}
```

**Implementation Details:**
- Iterates through all `StockLevel` records for the variant [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:80-86]]().
- For each level, checks if its location applies to the active channel using `stockLevelAppliesToActiveChannel()` [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:81]]().
- Aggregates `stockOnHand` and `stockAllocated` only from applicable locations [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:83-84]]().
- Returns an `AvailableStock` object with totals [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:87]]().

Sources: [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:69-88]()

### forAllocation()

The `forAllocation()` method determines which stock locations should be used when allocating inventory for an `OrderLine`, and how much should be allocated from each location.

```mermaid
graph TB
    Start["forAllocation called"]
    GetSettings["getVariantStockSettings:<br/>inventoryNotTracked<br/>effectiveOutOfStockThreshold"]
    GetLevels["getStockLevelsForVariant"]
    
    Start --> GetSettings
    GetSettings --> GetLevels
    
    subgraph "For Each StockLocation"
        CheckChannel{"stockLevelAppliesToActiveChannel?"}
        CheckQuantity{"quantityAvailable > 0?"}
        CalcAvailable["Calculate quantityAvailable:<br/>stockOnHand - stockAllocated - threshold"]
        AddToList["Add to LocationWithQuantity[]"]
        CheckTotal{"Total allocated >= quantity?"}
    end
    
    GetLevels --> CheckChannel
    CheckChannel -->|Yes| CheckQuantity
    CheckChannel -->|No| CheckTotal
    CheckQuantity -->|Yes| CalcAvailable
    CheckQuantity -->|No| CheckTotal
    CalcAvailable --> AddToList
    AddToList --> CheckTotal
    CheckTotal -->|Yes| Return["Return LocationWithQuantity[]"]
    CheckTotal -->|No| CheckChannel
```

**Key Logic:**
- Respects `trackInventory` setting: if `false`, treats quantity as unlimited [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:120]]().
- Applies `effectiveOutOfStockThreshold` to determine available quantity [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:121]]().
- Iterates through locations in order, allocating what's available [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:116-130]]().
- Stops when the requested quantity is fully allocated or locations are exhausted [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:131-133]]().

Sources: [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:90-136]()

### Algorithm Details

| Step | Action | Code Reference |
|------|--------|----------------|
| 1 | Fetch all `StockLevel` records for the variant | [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:103]]() |
| 2 | Get variant's inventory tracking settings | [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:112-115]]() |
| 3 | Iterate through `stockLocations` parameter | [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:116]]() |
| 4 | Find matching `StockLevel` for each location | [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:117]]() |
| 5 | Check if location applies to active channel | [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:118]]() |
| 6 | Calculate available quantity considering threshold | [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:119-121]]() |
| 7 | Allocate minimum of requested and available | [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:123]]() |
| 8 | Break if fully allocated | [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:131-133]]() |

Sources: [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:97-136]()

## Caching Mechanism

The strategy implements a sophisticated caching system to avoid repeated database queries for channel-location relationships.

```mermaid
graph TB
    subgraph "Cache Initialization"
        Init["init(injector)"]
        CreateCache["Create channelIdCache<br/>TTL: 7 days<br/>Tag: StockLocation"]
        Subscribe["Subscribe to StockLocationEvent"]
    end
    
    subgraph "Cache Usage"
        Request["stockLevelAppliesToActiveChannel"]
        CheckCache{"Cache.get(stockLocationId)?"}
        FetchDB["connection.getEntityOrThrow(StockLocation)<br/>with channels"]
        ExtractIds["Extract channel IDs"]
        StoreCache["Store in channelIdCache"]
        UseCache["Use cached channel IDs"]
    end
    
    subgraph "Cache Invalidation"
        LocationEvent["StockLocationEvent (updated/deleted)"]
        DeleteCache["channelIdCache.delete(cacheKey)"]
    end
    
    Init --> CreateCache
    CreateCache --> Subscribe
    
    Request --> CheckCache
    CheckCache -->|No| FetchDB
    FetchDB --> ExtractIds
    ExtractIds --> StoreCache
    StoreCache --> UseCache
    CheckCache -->|Yes| UseCache
    
    Subscribe --> LocationEvent
    LocationEvent --> DeleteCache
```

**Cache Configuration:**
- **Key Format:** `MultiChannelStockLocationStrategy:StockLocationChannelIds:{stockLocationId}` [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:164]]().
- **TTL:** 7 days [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:56]]().
- **Tag:** `StockLocation` for bulk invalidation [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:57]]().
- **Storage:** Array of channel IDs for each stock location [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:158]]().

Sources: [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:44-67](), [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:143-161](), [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:163-165]()

### Event-Driven Invalidation

The strategy subscribes to `StockLocationEvent` to invalidate cached data when locations are modified [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:63-66]]():

```mermaid
sequenceDiagram
    participant Admin as StockLocationService
    participant EventBus
    participant Strategy as MultiChannelStockLocationStrategy
    participant Cache as channelIdCache
    
    Admin->>EventBus: publish(StockLocationEvent)
    EventBus->>Strategy: .ofType(StockLocationEvent)
    
    alt Event type is NOT 'created'
        Strategy->>Cache: delete(getCacheKey(entity.id))
        Cache-->>Strategy: Entry invalidated
    end
```

Sources: [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:62-66]()

## Configuration

### Using MultiChannelStockLocationStrategy (Default)

Since version 3.1.0, this strategy is used by default. No configuration is required.

### Explicit Configuration

If you want to explicitly configure it or customize settings:

```typescript
import { VendureConfig, MultiChannelStockLocationStrategy } from '@vendure/core';

export const config: VendureConfig = {
  catalogOptions: {
    stockLocationStrategy: new MultiChannelStockLocationStrategy(),
  },
};
```

### Reverting to DefaultStockLocationStrategy

If you need the pre-3.1.0 behavior that ignores channel assignments:

```typescript
import { VendureConfig, DefaultStockLocationStrategy } from '@vendure/core';

export const config: VendureConfig = {
  catalogOptions: {
    stockLocationStrategy: new DefaultStockLocationStrategy(),
  },
};
```

Sources: [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:26-28]()

## Request Context Cache

The strategy also uses `RequestContextCacheService` to cache `StockLevel` queries within a single request [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:168-179]]():

```mermaid
graph LR
    subgraph "Single Request Scope"
        Request["RequestContext (ctx)"]
        
        subgraph "First Call"
            Call1["forAllocation"]
            Query1["Query StockLevels from DB"]
            Cache1["Store in requestContextCache"]
        end
        
        subgraph "Second Call"
            Call2["getAvailableStock"]
            CacheHit["Retrieve from requestContextCache"]
        end
    end
    
    Request --> Call1
    Call1 --> Query1
    Query1 --> Cache1
    
    Request --> Call2
    Call2 --> CacheHit
```

**Cache Key Format:** `MultiChannelStockLocationStrategy.stockLevels.{productVariantId}` [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:170]]().

This prevents redundant database queries when multiple operations need the same stock levels within a single request.

Sources: [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:167-179]()

## Variant Stock Settings

The strategy retrieves and applies variant-specific and global inventory settings via `getVariantStockSettings()` [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:181-195]]():

| Setting | Source | Effect |
|---------|--------|--------|
| `trackInventory` | `ProductVariant.trackInventory` or `GlobalSettings.trackInventory` | If false, treats quantity as unlimited |
| `outOfStockThreshold` | `ProductVariant.outOfStockThreshold` or `GlobalSettings.outOfStockThreshold` | Minimum stock level before considered out of stock |
| `useGlobalOutOfStockThreshold` | `ProductVariant.useGlobalOutOfStockThreshold` | Whether to use global or variant-specific threshold |

Sources: [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:181-195]()

## Comparison with DefaultStockLocationStrategy

| Feature | DefaultStockLocationStrategy | MultiChannelStockLocationStrategy |
|---------|----------------------------|----------------------------------|
| **Channel Awareness** | No - considers all stock locations | Yes - only considers locations assigned to active channel |
| **Caching** | Minimal | Extensive caching of channel-location mappings |
| **Default Since** | Pre-3.1.0 | 3.1.0+ |
| **Use Case** | Single-channel or simple multi-channel | True multi-channel with location segregation |
| **Performance** | Good for simple setups | Optimized for complex multi-location, multi-channel |
| **Event Handling** | None | Subscribes to `StockLocationEvent` for cache invalidation |

Sources: [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:19-31]()

## Integration Points

The `MultiChannelStockLocationStrategy` integrates with several core Vendure systems:

```mermaid
graph TB
    Strategy["MultiChannelStockLocationStrategy"]
    
    subgraph "Services"
        GlobalSettings["GlobalSettingsService"]
        StockMovement["StockMovementService"]
        OrderService["OrderService"]
    end
    
    subgraph "Infrastructure"
        EventBus["EventBus"]
        CacheService["CacheService"]
        RequestCache["RequestContextCacheService"]
        Connection["TransactionalConnection"]
    end
    
    subgraph "Entities"
        StockLocation["StockLocation"]
        StockLevel["StockLevel"]
        Channel["Channel"]
        ProductVariant["ProductVariant"]
        OrderLine["OrderLine"]
    end
    
    Strategy --> GlobalSettings
    Strategy --> EventBus
    Strategy --> CacheService
    Strategy --> RequestCache
    Strategy --> Connection
    
    StockMovement --> Strategy
    OrderService --> Strategy
    
    Strategy --> StockLocation
    Strategy --> StockLevel
    Strategy --> Channel
    Strategy --> ProductVariant
    Strategy --> OrderLine
```

Sources: [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:33-53](), [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:103-109]()

---

