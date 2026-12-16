<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · extra page Multi-Currency and Custom Price Units · fetched 2026-11-17 -->

# Multi-Currency and Custom Price Units

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/2026-08-27-FLE-1201-tenant-custom-currency.md](docs/design/2026-08-27-FLE-1201-tenant-custom-currency.md)
- [ent/priceunit.go](ent/priceunit.go)
- [ent/priceunit/priceunit.go](ent/priceunit/priceunit.go)
- [ent/priceunit/where.go](ent/priceunit/where.go)
- [ent/priceunit_create.go](ent/priceunit_create.go)
- [ent/priceunit_update.go](ent/priceunit_update.go)
- [ent/schema/priceunit.go](ent/schema/priceunit.go)
- [internal/api/dto/customer_entitlement.go](internal/api/dto/customer_entitlement.go)
- [internal/api/dto/entitlement.go](internal/api/dto/entitlement.go)
- [internal/api/dto/priceunit.go](internal/api/dto/priceunit.go)
- [internal/domain/priceunit/model.go](internal/domain/priceunit/model.go)
- [internal/domain/priceunit/repository.go](internal/domain/priceunit/repository.go)
- [internal/ee/service/entitlement.go](internal/ee/service/entitlement.go)
- [internal/ee/service/entitlement_test.go](internal/ee/service/entitlement_test.go)
- [internal/ee/service/price.go](internal/ee/service/price.go)
- [internal/ee/service/price_test.go](internal/ee/service/price_test.go)
- [internal/repository/ent/priceunit.go](internal/repository/ent/priceunit.go)
- [internal/testutil/inmemory_priceunit_store.go](internal/testutil/inmemory_priceunit_store.go)
- [internal/testutil/inmemory_priceunit_store_test.go](internal/testutil/inmemory_priceunit_store_test.go)
- [internal/types/custom_currency.go](internal/types/custom_currency.go)
- [internal/types/entitlement.go](internal/types/entitlement.go)
- [internal/types/priceunit.go](internal/types/priceunit.go)

</details>



FlexPrice implements a dual pricing system supporting both standard FIAT currencies and CUSTOM price units (such as API credits, compute units, or custom tokens), alongside a tenant custom currency configuration system. This allows businesses to operate their pricing and usage calculations in custom currencies or native tokens while maintaining a consistent downstream billing and invoicing layer in a default fiat currency.

Sources: [internal/domain/price/model.go:50-67](), [internal/domain/priceunit/model.go:14-24](), [ent/schema/priceunit.go:28-69](), [internal/types/custom_currency.go:13-30](), [docs/design/2026-08-27-FLE-1201-tenant-custom-currency.md:1-25]()

---

## Tenant Custom Currency Configuration

Tenants can define custom operating currencies (e.g., `MAC` for AI credits) via the `CustomCurrencyConfig` setting. The system operates entirely in the custom currency for pricing, subscriptions, wallets, and usage costs, projecting amounts into the tenant's `DefaultFiatCurrency` strictly at the invoice boundary.

### Core Data Structures
- **`CustomCurrencyConfig`**: Contains tenant-defined custom currencies and the default fiat currency [internal/types/custom_currency.go:58-63]().
- **`CustomCurrencyDefinition`**: Defines name, symbol, and fiat conversion factors [internal/types/custom_currency.go:65-70]().
- **`CustomCurrency`**: Represents an invoice's custom-currency denomination, carrying live rates frozen at finalization [internal/types/custom_currency.go:18-30]().

**Diagram: Custom Currency Configuration Mapping**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserReq["Define 'MAC' = $0.10 USD"]
        ConfigPayload["custom_currency_config JSON"]
    end

    subgraph "CodeEntitySpace"
        ConfigStruct["types.CustomCurrencyConfig"]
        DefStruct["types.CustomCurrencyDefinition"]
        ValidateFunc["CustomCurrencyConfig.Validate()"]
    end

    UserReq --> ConfigPayload
    ConfigPayload --> ConfigStruct
    ConfigStruct --> DefStruct
    ConfigStruct --> ValidateFunc
```

### Conversion Factor Mechanics
Conversion factors represent **fiat per 1 unit of custom currency** (`fiat = custom * factor`, `custom = fiat / factor`) [docs/design/2026-08-27-FLE-1201-tenant-custom-currency.md:65-72](). For instance, `"usd": "0.10"` means `1 MAC = $0.10`.

Validation rules enforced by `CustomCurrencyConfig.Validate()` require all conversion factors to be positive, the `default_fiat_currency` to be specified when custom currencies are active, and every custom currency to map a factor for the default fiat currency [internal/types/custom_currency.go:89-144]().

Sources: [internal/types/custom_currency.go:57-148](), [docs/design/2026-08-27-FLE-1201-tenant-custom-currency.md:27-100]()

---

## Currency Enforcement in Pricing

When prices, subscriptions, wallets, or coupons are created, the system checks whether the currency code is permitted using `CustomCurrencyConfig.EnforceCurrency` [docs/design/2026-08-27-FLE-1201-tenant-custom-currency.md:101-119](). 

If custom currencies are configured, the entity must use either a configured custom code or any fiat currency mapped in the conversion factors. Otherwise, it defaults to the standard currency registry (`CURRENCY_CONFIG`) [internal/types/currency.go:11](), [docs/design/2026-08-27-FLE-1201-tenant-custom-currency.md:107-111]().

Sources: [internal/ee/service/price.go:171-178](), [internal/types/custom_currency.go:73-86](), [docs/design/2026-08-27-FLE-1201-tenant-custom-currency.md:101-119]()

---

## The PriceUnit Entity and Data Flow

The `PriceUnit` entity serves as a persistence registry for custom pricing units within a specific environment, mapping custom unit codes to base fiat currencies and conversion rates [ent/schema/priceunit.go:28-69]().

**Diagram: Price Unit Data Flow and Entity Bridge**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["User defines 'Compute Credits'"]
        Rate["1 Credit = 0.05 USD"]
    end

    subgraph "CodeEntitySpace"
        Model["priceunit.PriceUnit"]
        Repo["ent.priceUnitRepository"]
        Schema["schema.PriceUnit"]
        DB[("PostgreSQL Table: price_units")]
    end

    User --> Model
    Rate --> Model
    Model -->|"Create()"| Repo
    Repo -->|"client.PriceUnit.Create()"| DB
    Schema -->|"Defines Fields"| DB
```

### Key Schema Fields
- `id`: Unique identifier [ent/schema/priceunit.go:30-35]().
- `code`: Unique 3-character unit code (e.g., `btc`, `crd`) [ent/schema/priceunit.go:43-49]().
- `symbol`: Display symbol [ent/schema/priceunit.go:50-55]().
- `base_currency`: Base fiat currency [ent/schema/priceunit.go:56-61]().
- `conversion_rate`: Multiplier where `fiat_amount = price_unit_amount * conversion_rate` [ent/schema/priceunit.go:63-68]().

Sources: [ent/schema/priceunit.go:28-69](), [internal/domain/priceunit/model.go:14-24](), [internal/repository/ent/priceunit.go:53-68]()

---

## Price Preparation and Conversion Functions

Conversion between custom units and fiat amounts is handled by core functions in the `priceunit` package. The `priceService` orchestrates this conversion during price creation.

**Diagram: Custom Price Unit Conversion Logic**

```mermaid
sequenceDiagram
    participant S as "priceService"
    participant D as "domain.priceunit"
    participant T as "types.CurrencyUtils"

    S->>S: "preparePriceForCreation(ctx, req)"
    S->>D: "applyPriceUnitConversionToPrice(ctx, p)"
    Note over D: This internal function handles the actual conversion logic.
    D->>D: "ConvertToFiatCurrencyAmount(ctx, unitAmount, rate)"
    Note over D: fiat = unitAmount * rate
    D-->>D: "decimal.Decimal (Fiat)"

    D->>D: "ConvertToPriceUnitAmount(ctx, fiatAmount, rate, baseCurrency)"
    Note over D: unitAmount = (fiatAmount / rate).Round(precision)
    D-->>D: "decimal.Decimal (Custom Unit)"
    D-->>S: "Updated price.Price object"
```

### Conversion Logic & Validation
- **Fiat Calculation**: `ConvertToFiatCurrencyAmount` computes `price_unit_amount * conversion_rate` [internal/domain/priceunit/model.go:80-88]().
- **Rounding Strategy**: `ConvertToPriceUnitAmount` divides fiat amount by the conversion rate and rounds to the precision of the base currency [internal/domain/priceunit/model.go:100-109]().
- **Validation**: `validateConversionRate` ensures conversion rates are strictly positive and non-zero, returning `ierr.ErrValidation` otherwise [internal/domain/priceunit/model.go:59-69]().
- **Price Service Integration**: The `priceService.preparePriceForCreation` function calls `applyPriceUnitConversionToPrice` if the price type is `types.PRICE_UNIT_TYPE_CUSTOM` to perform the necessary conversions on the price's amounts and tiers [internal/ee/service/price.go:165-169]().

Sources: [internal/domain/priceunit/model.go:57-109](), [internal/types/currency.go:69-140](), [internal/ee/service/price.go:165-169]()

---

## Repository and Service Implementation

The repository layer handles persistence with tenant and environment context propagation.

**Diagram: Price Unit Repository Operations**

```mermaid
sequenceDiagram
    participant R as "ent.priceUnitRepository"
    participant C as "cache.InMemoryCache"
    participant DB as "postgres.IClient"

    Note over R: Get(ctx, id)
    R->>C: "GetCache(ctx, id)"
    alt "Cache Hit"
        C-->>R: "PriceUnit Data"
    else "Cache Miss"
        R->>DB: "client.PriceUnit.Query()"
        DB-->>R: "ent.PriceUnit"
        R->>C: "SetCache(ctx, result)"
    end
```

### Persistence and Caching
- **`priceUnitRepository`**: Implements CRUD methods with caching (`cache.InMemoryCache`) to reduce database load [internal/repository/ent/priceunit.go:19-33]().
- **Multi-Tenancy**: All queries enforce tenant isolation via `types.GetTenantID(ctx)` and environment isolation via `types.GetEnvironmentID(ctx)` [internal/repository/ent/priceunit.go:113-121]().

Sources: [internal/repository/ent/priceunit.go:19-277](), [internal/domain/priceunit/repository.go:10-34]()

---

