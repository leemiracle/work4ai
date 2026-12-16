<!-- source: DeepWiki mcp.deepwiki.com · repo vendurehq/vendure · extra page Tax Zone Strategies · fetched 2026-11-17 -->

# Tax Zone Strategies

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



This page documents the `TaxZoneStrategy` interface and its implementations, which determine which tax `Zone` applies when calculating taxes on products and orders. For broader information about the tax system, see [Tax System](#4.4). For information about how tax rates are calculated once the zone is determined, see the tax line calculation strategies.

**Sources:** [packages/core/src/config/tax/tax-zone-strategy.ts:1-36]()

---

## Purpose of Tax Zone Strategies

The `TaxZoneStrategy` determines which `Zone` to use when calculating tax rates. This is critical because tax rates are defined per `Zone` and `TaxCategory` combination. The strategy is invoked in two distinct scenarios:

1. **Product Display**: When showing `ProductVariant` prices to customers, the strategy determines the applicable tax zone without reference to a specific `Order` (the `order` parameter is `undefined`). [packages/core/src/config/tax/tax-zone-strategy.ts:11-12]()

2. **Order Processing**: When calculating taxes for items in a specific `Order`, the strategy can use order information such as shipping or billing addresses to determine the applicable zone. [packages/core/src/config/tax/tax-zone-strategy.ts:13-14]()

The strategy is called frequently during typical user sessions, so implementations must be designed for minimal performance impact. [packages/core/src/config/tax/tax-zone-strategy.ts:16-17]()

**Sources:** [packages/core/src/config/tax/tax-zone-strategy.ts:5-27]()

---

## TaxZoneStrategy Interface

```mermaid
classDiagram
    class TaxZoneStrategy {
        <<interface>>
        +determineTaxZone(ctx: RequestContext, zones: Zone[], channel: Channel, order?: Order) Zone|Promise~Zone~|undefined
    }
    
    class InjectableStrategy {
        <<interface>>
        +init(injector: Injector) void|Promise~void~
        +destroy() void|Promise~void~
    }
    
    class DefaultTaxZoneStrategy {
        +determineTaxZone(ctx, zones, channel, order?) Zone
    }
    
    class AddressBasedTaxZoneStrategy {
        +determineTaxZone(ctx, zones, channel, order?) Zone
    }
    
    TaxZoneStrategy --|> InjectableStrategy
    DefaultTaxZoneStrategy ..|> TaxZoneStrategy
    AddressBasedTaxZoneStrategy ..|> TaxZoneStrategy
```

**Diagram: TaxZoneStrategy interface hierarchy**

The `TaxZoneStrategy` interface extends `InjectableStrategy` and defines a single method:

| Method | Parameters | Return Type | Description |
|--------|-----------|-------------|-------------|
| `determineTaxZone` | `ctx: RequestContext`<br/>`zones: Zone[]`<br/>`channel: Channel`<br/>`order?: Order` | `Zone \| Promise<Zone> \| undefined` | Returns the applicable tax zone for the current context |

**Sources:** [packages/core/src/config/tax/tax-zone-strategy.ts:28-35]()

---

## Strategy Execution Flow

```mermaid
flowchart TD
    Start["Tax Calculation Required"]
    CheckOrder{"Order Context<br/>Available?"}
    CallStrategy["Call strategy.determineTaxZone()"]
    HasOrder["Pass order to strategy"]
    NoOrder["Pass undefined for order"]
    GetZones["Retrieve all Zones"]
    GetChannel["Get current Channel"]
    
    Strategy["TaxZoneStrategy<br/>Implementation"]
    ReturnZone["Return applicable Zone"]
    FetchRate["Fetch TaxRate for Zone<br/>and TaxCategory"]
    Calculate["Calculate tax amount"]
    
    Start --> CheckOrder
    CheckOrder -->|Yes| HasOrder
    CheckOrder -->|No| NoOrder
    HasOrder --> GetZones
    NoOrder --> GetZones
    GetZones --> GetChannel
    GetChannel --> CallStrategy
    CallStrategy --> Strategy
    Strategy --> ReturnZone
    ReturnZone --> FetchRate
    FetchRate --> Calculate
```

**Diagram: Tax zone determination flow in tax calculation pipeline**

**Sources:** [packages/core/src/config/tax/tax-zone-strategy.ts:9-17](), [docs/docs/guides/core-concepts/taxes/index.mdx:40-48]()

---

## DefaultTaxZoneStrategy

The `DefaultTaxZoneStrategy` is the simplest implementation, always returning the `Channel`'s configured default tax zone. This strategy ignores the `order` parameter entirely. [packages/core/src/config/tax/default-tax-zone-strategy.ts:16-18]()

### Implementation

```mermaid
flowchart LR
    Input["determineTaxZone() called"]
    GetDefault["Access channel.defaultTaxZone"]
    Return["Return default Zone"]
    
    Input --> GetDefault
    GetDefault --> Return
```

**Diagram: DefaultTaxZoneStrategy logic flow**

The implementation is straightforward:

```typescript
// From packages/core/src/config/tax/default-tax-zone-strategy.ts:16-18
determineTaxZone(ctx: RequestContext, zones: Zone[], channel: Channel, order?: Order): Zone {
    return channel.defaultTaxZone;
}
```

### Use Cases

This strategy is appropriate when:
- Operating in a single tax jurisdiction.
- Tax rates don't vary based on customer location.
- All customers are charged the same tax regardless of shipping destination.

**Sources:** [packages/core/src/config/tax/default-tax-zone-strategy.ts:1-20]()

---

## AddressBasedTaxZoneStrategy

The `AddressBasedTaxZoneStrategy` determines the tax zone based on the shipping address of the `Order`. This is essential for cross-border e-commerce and scenarios like the EU's One-Stop-Shop (OSS) VAT scheme. [packages/core/src/config/tax/address-based-tax-zone-strategy.ts:12-13]()

### Decision Logic

```mermaid
flowchart TD
    Start["determineTaxZone() called"]
    HasOrder{"order parameter<br/>provided?"}
    HasAddress{"order.shippingAddress<br/>exists?"}
    GetCountry["Extract countryCode from<br/>order.shippingAddress"]
    
    FindZone["Search zones array for Zone<br/>containing countryCode"]
    ZoneFound{"Matching Zone<br/>found?"}
    
    LogWarning["Logger.debug:<br/>No tax zone found for country"]
    ReturnDefault["Return channel.defaultTaxZone"]
    ReturnMatched["Return matched Zone"]
    
    Start --> HasOrder
    HasOrder -->|No| ReturnDefault
    HasOrder -->|Yes| HasAddress
    HasAddress -->|No| ReturnDefault
    HasAddress -->|Yes| GetCountry
    GetCountry --> FindZone
    FindZone --> ZoneFound
    ZoneFound -->|No| LogWarning
    ZoneFound -->|Yes| ReturnMatched
    LogWarning --> ReturnDefault
```

**Diagram: AddressBasedTaxZoneStrategy decision tree**

### Implementation Details

The strategy implementation:

1. Checks if an `order` is provided and has a `shippingAddress.countryCode`. [packages/core/src/config/tax/address-based-tax-zone-strategy.ts:41-42]()
2. Searches through the `zones` array to find a zone whose members include the country code. [packages/core/src/config/tax/address-based-tax-zone-strategy.ts:43]()
3. Returns the matched zone if found. [packages/core/src/config/tax/address-based-tax-zone-strategy.ts:45]()
4. Logs a debug message and returns `channel.defaultTaxZone` as fallback. [packages/core/src/config/tax/address-based-tax-zone-strategy.ts:47-52]()

**Sources:** [packages/core/src/config/tax/address-based-tax-zone-strategy.ts:40-55]()

### Test Scenarios

The strategy's behavior is verified through several test cases in `address-based-tax-zone-strategy.spec.ts`:

| Test Case | Order State | Expected Result |
|-----------|-------------|-----------------|
| Matching country | `shippingAddress.countryCode = 'DE'` | Returns "DE Zone" [packages/core/src/config/tax/address-based-tax-zone-strategy.spec.ts:20-27]() |
| Non-matching country | `billingAddress.countryCode = 'FR'` | Returns "Default Zone" [packages/core/src/config/tax/address-based-tax-zone-strategy.spec.ts:29-33]() |
| No order provided | `order = undefined` | Returns "Default Zone" [packages/core/src/config/tax/address-based-tax-zone-strategy.spec.ts:35-38]() |
| Empty order | No addresses set | Returns "Default Zone" [packages/core/src/config/tax/address-based-tax-zone-strategy.spec.ts:40-44]() |

Note that the strategy specifically checks the **shipping address** country, not the billing address. [packages/core/src/config/tax/address-based-tax-zone-strategy.ts:41]()

**Sources:** [packages/core/src/config/tax/address-based-tax-zone-strategy.spec.ts:7-45]()

---

## Configuration

### Setting the Strategy

Tax zone strategies are configured in `VendureConfig` under the `taxOptions` property:

```typescript
// Default configuration (DefaultTaxZoneStrategy)
import { VendureConfig, DefaultTaxZoneStrategy } from '@vendure/core';

export const config: VendureConfig = {
  taxOptions: {
    taxZoneStrategy: new DefaultTaxZoneStrategy(),
  },
};
```

```typescript
// Address-based configuration
import { VendureConfig, AddressBasedTaxZoneStrategy } from '@vendure/core';

export const config: VendureConfig = {
  taxOptions: {
    taxZoneStrategy: new AddressBasedTaxZoneStrategy(),
  },
};
```

**Sources:** [docs/docs/guides/core-concepts/taxes/index.mdx:61-78](), [packages/core/src/config/tax/address-based-tax-zone-strategy.ts:25-34]()

### Zone and TaxRate Setup

For the strategies to work correctly, you must configure:

| Entity | Configuration Required |
|--------|----------------------|
| **Zone** | Define zones with member countries. [docs/docs/guides/core-concepts/taxes/index.mdx:10]() |
| **TaxCategory** | Create categories for different product types. [docs/docs/guides/core-concepts/taxes/index.mdx:9]() |
| **TaxRate** | Define rates for each Zone + TaxCategory combination. [docs/docs/guides/core-concepts/taxes/index.mdx:10]() |
| **Channel** | Set `defaultTaxZone` for fallback behavior. [docs/docs/guides/core-concepts/taxes/index.mdx:11]() |

**Sources:** [docs/docs/guides/core-concepts/taxes/index.mdx:7-14]()

---

## Integration Context

```mermaid
flowchart TB
    subgraph "Product Display"
        ProdVariant["ProductVariant<br/>price calculation"]
        NoOrder["No Order context"]
    end
    
    subgraph "Order Processing"
        AddToOrder["Add item to Order"]
        OrderContext["Order with addresses"]
    end
    
    subgraph "Tax Calculation Pipeline"
        TaxZoneStrat["TaxZoneStrategy<br/>determineTaxZone()"]
        FetchRate["Fetch TaxRate<br/>for Zone + TaxCategory"]
        TaxLineCalc["TaxLineCalculationStrategy<br/>calculate()"]
    end
    
    subgraph "Data Sources"
        Zones[("All Zones<br/>from database")]
        Channel[("Current Channel<br/>from RequestContext")]
        Order[("Order entity<br/>(optional)")]
    end
    
    ProdVariant --> TaxZoneStrat
    NoOrder -.->|order = undefined| TaxZoneStrat
    
    AddToOrder --> TaxZoneStrat
    OrderContext -.->|order provided| TaxZoneStrat
    
    Zones --> TaxZoneStrat
    Channel --> TaxZoneStrat
    Order -.-> TaxZoneStrat
    
    TaxZoneStrat --> FetchRate
    FetchRate --> TaxLineCalc
```

**Diagram: TaxZoneStrategy integration in the tax calculation system**

The strategy is invoked during both product display and order processing, receiving different contexts in each case. The returned `Zone` is then used to fetch the appropriate `TaxRate`, which feeds into the `TaxLineCalculationStrategy` for final tax calculation. [docs/docs/guides/core-concepts/taxes/index.mdx:42-49]()

**Sources:** [packages/core/src/config/tax/tax-zone-strategy.ts:5-27](), [docs/docs/guides/core-concepts/taxes/index.mdx:40-49]()

---

## Implementation Notes

### Performance Considerations

Since `determineTaxZone()` is called very frequently (on every product view and order calculation), implementations should:

- Avoid expensive database queries within the method. [packages/core/src/config/tax/tax-zone-strategy.ts:16-17]()
- Use simple logic that executes quickly.
- Leverage the provided `zones` array rather than querying the database.

The `AddressBasedTaxZoneStrategy` iterates through the in-memory `zones` array, avoiding database queries during execution. [packages/core/src/config/tax/address-based-tax-zone-strategy.ts:43]()

**Sources:** [packages/core/src/config/tax/tax-zone-strategy.ts:16-17](), [packages/core/src/config/tax/address-based-tax-zone-strategy.ts:40-55]()

### Logging

The `AddressBasedTaxZoneStrategy` logs debug messages when no matching zone is found, helping with troubleshooting configuration issues. The log includes the country code, order code, and the fallback zone being used. [packages/core/src/config/tax/address-based-tax-zone-strategy.ts:47-51]()

**Sources:** [packages/core/src/config/tax/address-based-tax-zone-strategy.ts:47-51]()

### Custom Implementations

To create a custom strategy:

1. Implement the `TaxZoneStrategy` interface. [packages/core/src/config/tax/tax-zone-strategy.ts:28]()
2. Optionally override the `init()` method from `InjectableStrategy` if you need access to services. [packages/core/src/config/tax/tax-zone-strategy.ts:28]()
3. Implement `determineTaxZone()` with your custom logic. [packages/core/src/config/tax/tax-zone-strategy.ts:29-34]()
4. Configure it in `VendureConfig.taxOptions.taxZoneStrategy`. [packages/core/src/config/tax/tax-zone-strategy.ts:21-24]()

**Sources:** [packages/core/src/config/tax/tax-zone-strategy.ts:28-35]()

---

