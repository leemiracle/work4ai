<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · extra page Price Models and Calculation Strategies · fetched 2026-11-17 -->

# Price Models and Calculation Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ent/client.go](ent/client.go)
- [ent/ent.go](ent/ent.go)
- [ent/hook/hook.go](ent/hook/hook.go)
- [ent/migrate/schema.go](ent/migrate/schema.go)
- [ent/mutation.go](ent/mutation.go)
- [ent/predicate/predicate.go](ent/predicate/predicate.go)
- [ent/price.go](ent/price.go)
- [ent/price/price.go](ent/price/price.go)
- [ent/price/where.go](ent/price/where.go)
- [ent/price_create.go](ent/price_create.go)
- [ent/price_query.go](ent/price_query.go)
- [ent/price_update.go](ent/price_update.go)
- [ent/priceunit_query.go](ent/priceunit_query.go)
- [ent/runtime.go](ent/runtime.go)
- [ent/schema/price.go](ent/schema/price.go)
- [ent/tx.go](ent/tx.go)
- [internal/api/dto/price.go](internal/api/dto/price.go)
- [internal/api/v1/price.go](internal/api/v1/price.go)
- [internal/domain/price/model.go](internal/domain/price/model.go)
- [internal/repository/ent/price.go](internal/repository/ent/price.go)
- [internal/types/price.go](internal/types/price.go)
- [internal/types/price_test.go](internal/types/price_test.go)

</details>



This document details the pricing models supported by FlexPrice and the calculation strategies used to compute charges. It covers the `FLAT_FEE`, `PACKAGE`, and `TIERED` billing models, tier modes (`VOLUME` vs `SLAB`), quantity transformations, bucketing, and core pricing logic implemented across the API, domain, and repository layers.

---

## 1. Billing Models Overview

FlexPrice supports three distinct billing models, each optimized for different pricing strategies. The billing model determines how the final charge is calculated from a usage quantity or fixed unit count.

| Billing Model | Description | Use Case | Transform Quantity | Tiers Required |
|--------------|-------------|----------|-------------------|----------------|
| `FLAT_FEE` | Fixed amount per unit | Per-seat pricing, flat subscriptions | No | No |
| `PACKAGE` | Fixed price for a block of units | Email packages (e.g., $10 per 1k emails) | Yes (required) | No |
| `TIERED` | Price varies by usage tier | Volume discounts, graduated pricing | No | Yes (required) |

Sources: [internal/types/price.go:170-177](), [internal/api/dto/price.go:26](), [internal/domain/price/model.go:76]()

---

## 2. Billing Model Validation and Decision Flow

The following diagram bridges natural language pricing definitions to concrete code entities, illustrating how `dto.CreatePriceRequest` validates requests according to the selected `types.BillingModel`.

**Diagram: Price Creation Validation Workflow (`CreatePriceRequest.Validate()`)**

```mermaid
flowchart TD
    Start["StartValidate"] --> CheckModel{"dto.CreatePriceRequest.BillingModel"}
    
    CheckModel -- "FLAT_FEE" --> ValidateFlat["Validate Flat Fee Price"]
    CheckModel -- "PACKAGE" --> ValidatePackage["Validate Package Price"]
    CheckModel -- "TIERED" --> ValidateTiered["Validate Tiered Price"]
    
    ValidateFlat --> FlatPriceCreated["Price (FLAT_FEE)"]
    ValidatePackage --> PackagePriceCreated["Price (PACKAGE)"]
    ValidateTiered --> TieredPriceCreated["Price (TIERED)"]
    
    FlatPriceCreated --> SavePrice["priceRepository.Create()"]
    PackagePriceCreated --> SavePrice
    TieredPriceCreated --> SavePrice
```

Sources: [internal/api/dto/price.go:17-60](), [internal/types/price.go:170-177](), [internal/repository/ent/price.go:38-130]()

---

## 3. Flat Fee, Package, and Tiered Pricing Models

### Flat Fee Pricing Model
`FLAT_FEE` is the standard billing model where the charge is calculated by multiplying a fixed unit price by the quantity. The `Price` entity stores the unit amount in the `Amount` field as a `decimal.Decimal` [internal/domain/price/model.go:42](). If a `MinQuantity` is defined, the system ensures the quantity billed does not fall below this floor [internal/domain/price/model.go:81-82]().

Sources: [internal/domain/price/model.go:42](), [internal/domain/price/model.go:81-82](), [internal/types/price.go:170]()

### Package Pricing Model
`PACKAGE` pricing charges a fixed amount for a block of units. The quantity is transformed using a divisor and a rounding strategy defined by `TransformQuantity`:

```go
type TransformQuantity struct {
    DivideBy int       `json:"divide_by,omitempty"`
    Round    RoundType `json:"round,omitempty"`
}
```
[internal/types/price.go:111-114]()

| Round Type | Behavior | Example (101 units, divide_by=100) |
|-----------|----------|----------------------------------|
| `ROUND_UP` | Ceiling | 101 ÷ 100 = 1.01 → 2 packages |
| `ROUND_DOWN` | Floor | 101 ÷ 100 = 1.01 → 1 package |

[internal/types/price.go:138-142]()

Sources: [internal/types/price.go:111-142](), [internal/api/dto/price.go:41](), [internal/domain/price/model.go:114]()

### Tiered Pricing Model and Tier Modes
`TIERED` pricing applies different unit prices based on usage thresholds through `PriceTier` objects. Each tier defines an inclusive upper boundary (`UpTo`), a `UnitAmount`, and an optional `FlatAmount` [internal/types/price.go:96-109]().

1.  **VOLUME Pricing**: All units are priced at the rate of the final tier reached [internal/types/price.go:192]().
2.  **SLAB Pricing**: Tiers apply progressively (graduated). Each slab of usage is billed at its respective tier rate [internal/types/price.go:196]().

Tier boundaries are **inclusive**: if `UpTo` is 1000, then a quantity of exactly 1000 belongs to that tier [internal/types/price.go:98-101]().

Sources: [internal/types/price.go:96-109](), [internal/types/price.go:190-196](), [internal/api/dto/price.go:68-81]()

---

## 4. Usage-Based Pricing, Bucketing, and Cost Calculation

### Meter Integration and Bucketing
Usage-based prices are linked to a `Meter` via `MeterID` [internal/domain/price/model.go:106](). Prices support a `BucketSize` which windows the meter's aggregation [internal/domain/price/model.go:94-98]():
- The meter aggregates within each window (e.g., hourly).
- Window results are summed to produce the total billable quantity.
- Valid only for `USAGE` prices whose meter aggregates `MAX` or `SUM` [internal/api/dto/price.go:35-39]().

Sources: [internal/domain/price/model.go:94-106](), [internal/api/dto/price.go:35-39]()

### Calculation Architecture Mapping

**Diagram: Pricing Domain Entity to Persistence Mapping**

```mermaid
classDiagram
    class PriceDomain {
        <<internal/domain/price.Price>>
        +string ID
        +decimal.Decimal Amount
        +types.BillingModel BillingModel
        +types.BillingTier TierMode
        +JSONBTiers Tiers
        +JSONBTransformQuantity TransformQuantity
        +CopyWith(ctx context.Context, overrides *PriceCloneOverrides) *Price
    }
    class PriceRepository {
        <<internal/repository/ent.priceRepository>>
        +Create(ctx context.Context, p *domainPrice.Price) error
        +Get(ctx context.Context, id string) (*domainPrice.Price, error)
        +List(ctx context.Context, filter *types.PriceFilter) ([]*domainPrice.Price, error)
    }
    class PriceSchema {
        <<ent/schema.Price>>
        +field.Other("amount", decimal.Decimal{})
        +field.String("billing_model")
        +field.JSON("tiers", []*types.PriceTier{})
        +field.JSON("transform_quantity", types.TransformQuantity{})
    }
    PriceDomain ..> PriceRepository : "persisted via"
    PriceRepository ..> PriceSchema : "queries"
```

Sources: [internal/domain/price/model.go:36-146](), [internal/repository/ent/price.go:38-222](), [ent/schema/price.go:30-229]()

---

## 5. Price Entity Schema, Versioning, and Multi-Currency Integration

### Multi-Currency and Units
FlexPrice supports both `FIAT` and `CUSTOM` price units [internal/types/price.go:66-72](). The `ConversionRate` field defines the relationship between a custom unit and the base fiat currency [internal/domain/price/model.go:67]().

### Lineage and Versioning
Prices maintain lineage via `ParentPriceID` [internal/domain/price/model.go:128](). State changes increment a monotonic `Sequence` field [internal/domain/price/model.go:139-143](), which allows subscription line items and synchronization routines to track price revisions cleanly.

Sources: [internal/domain/price/model.go:51-67](), [internal/domain/price/model.go:128-143](), [internal/repository/ent/price.go:106-108]()

---

