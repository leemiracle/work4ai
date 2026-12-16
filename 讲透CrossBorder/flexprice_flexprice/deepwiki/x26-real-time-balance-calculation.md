<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · extra page Real-Time Balance Calculation · fetched 2026-11-17 -->

# Real-Time Balance Calculation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/api/dto/checkout_session.go](internal/api/dto/checkout_session.go)
- [internal/api/dto/wallet.go](internal/api/dto/wallet.go)
- [internal/api/v1/checkout_session.go](internal/api/v1/checkout_session.go)
- [internal/api/v1/wallet.go](internal/api/v1/wallet.go)
- [internal/domain/wallet/operation.go](internal/domain/wallet/operation.go)
- [internal/domain/wallet/repository.go](internal/domain/wallet/repository.go)
- [internal/ee/service/checkout_session.go](internal/ee/service/checkout_session.go)
- [internal/ee/service/checkout_session_actions.go](internal/ee/service/checkout_session_actions.go)
- [internal/ee/service/checkout_session_poll.go](internal/ee/service/checkout_session_poll.go)
- [internal/ee/service/checkout_session_poll_test.go](internal/ee/service/checkout_session_poll_test.go)
- [internal/ee/service/customer_portal_checkout.go](internal/ee/service/customer_portal_checkout.go)
- [internal/ee/service/customer_portal_wallet.go](internal/ee/service/customer_portal_wallet.go)
- [internal/ee/service/customer_portal_wallet_test.go](internal/ee/service/customer_portal_wallet_test.go)
- [internal/ee/service/wallet.go](internal/ee/service/wallet.go)
- [internal/ee/service/wallet_test.go](internal/ee/service/wallet_test.go)
- [internal/integration/razorpay/checkout_adapter.go](internal/integration/razorpay/checkout_adapter.go)
- [internal/integration/razorpay/mandate.go](internal/integration/razorpay/mandate.go)
- [internal/integration/razorpay/mandate_test.go](internal/integration/razorpay/mandate_test.go)
- [internal/interfaces/checkout_provider.go](internal/interfaces/checkout_provider.go)
- [internal/repository/ent/wallet.go](internal/repository/ent/wallet.go)
- [internal/testutil/inmemory_checkout_session_store.go](internal/testutil/inmemory_checkout_session_store.go)
- [internal/testutil/inmemory_wallet_store.go](internal/testutil/inmemory_wallet_store.go)
- [internal/types/checkout.go](internal/types/checkout.go)
- [internal/types/checkout_configuration.go](internal/types/checkout_configuration.go)
- [internal/types/checkout_configuration_test.go](internal/types/checkout_configuration_test.go)
- [internal/types/expand.go](internal/types/expand.go)
- [internal/types/triggering_actor.go](internal/types/triggering_actor.go)
- [internal/types/wallet.go](internal/types/wallet.go)

</details>



## Purpose and Scope

This document explains how FlexPrice calculates real-time wallet balances by combining stored balance data with estimated current period usage and unpaid financial obligations. Real-time balance reflects the customer's actual available credits after accounting for unbilled usage in the current billing period and unpaid invoices.

For information about wallet transaction processing (credits and debits), see [3.1.1 Credit and Debit Transaction Processing](). For information about how wallets are used to pay invoices, see [3.1.3 Wallet Payment Processing]().

Sources: [internal/ee/service/wallet.go:47-51](), [internal/repository/ent/wallet.go:104-149]()

---

## Balance Calculation Concepts

### Static Balance vs Real-Time Balance

FlexPrice maintains two distinct balance values for each wallet:

| Balance Type | Description | Storage | Update Frequency |
|-------------|-------------|---------|------------------|
| **Static Balance** | Wallet balance after completed transactions | `balance` and `credit_balance` in the `wallets` table | Updated on transaction commit |
| **Real-Time Balance** | Static balance minus estimated current period usage and unpaid invoices | Calculated on-demand | Calculated per API request |

The static balance represents the wallet's state after all completed credit and debit transactions. The real-time balance estimates how much of that balance remains available after accounting for unbilled usage in the current subscription billing period.

Sources: [internal/repository/ent/wallet.go:63-64](), [internal/api/dto/wallet.go:170-171]()

### Components of Balance Calculation

Real-time balance is calculated using the following components:

```
Real-Time Credit Balance = Static Credit Balance - (Current Period Usage Credits + Unpaid Invoice Credits)
Real-Time Currency Balance = Real-Time Credit Balance × Conversion Rate
```

**Current Period Usage** is estimated by:
1. Querying active subscriptions for the customer.
2. Filtering subscription line items by the wallet's `AllowedPriceTypes` configuration.
3. Fetching metered usage from ClickHouse for the current billing period.
4. Calculating estimated charges using the price model (tiered, flat, etc.).

Sources: [internal/ee/service/wallet.go:47-51](), [internal/ee/service/wallet.go:111-112]()

---

## Wallet Types and Logic

The system supports two primary wallet types which dictate the default balance logic and configuration.

| Wallet Type | Description | Default Allowed Price Types |
|-------------|-------------|-----------------------------|
| `PRE_PAID` | Stores credits that reduce invoice amounts during creation/finalization. | `["usage"]` |
| `POST_PAID` | Stores credits used to pay finalized invoices via payment processing. | `["all"]` |

Sources: [internal/types/wallet.go:23-33](), [internal/api/dto/wallet.go:137-142]()

### Conversion Rates

Wallets support a dual conversion rate system:
- `ConversionRate`: Used to convert between wallet credits and the base currency (e.g., 1 credit = $2.00). [internal/api/dto/wallet.go:37-38]()
- `TopupConversionRate`: Used specifically for top-up operations to calculate how many credits to issue for a given currency amount. [internal/api/dto/wallet.go:43-44]()

Sources: [internal/repository/ent/wallet.go:68-69](), [internal/api/dto/wallet.go:154-156]()

---

## System Architecture and Data Flow

The following diagrams bridge the natural language concepts to the specific code entities used in the balance calculation process.

Title: "Balance Calculation Code Entity Mapping"
```mermaid
graph TB
    subgraph "ServiceLayer [internal/ee/service/wallet.go]"
        WS["service.WalletService"]
        BS["service.BillingService"]
    end

    subgraph "DomainAndRepository [internal/repository/ent/wallet.go]"
        WR["ent.walletRepository"]
        WM["walletdomain.Wallet"]
    end

    subgraph "DataSources"
        PG[("PostgreSQL (Ent)")]
        CH[("ClickHouse (Events)")]
    end

    WS -->|"GetWalletBalance"| WS
    WS -->|"QueriesUsage"| BS
    WS -->|"FetchesStatic"| WR
    WR -->|"Reads"| PG
    BS -->|"QueriesUsage"| CH
    WM --- WR
```
Sources: [internal/ee/service/wallet.go:25-55](), [internal/repository/ent/wallet.go:24-37](), [internal/ee/service/wallet_test.go:80-117]()

Title: "Real-Time Balance Calculation Sequence"
```mermaid
sequenceDiagram
    participant API as "WalletHandler (internal/api/v1/wallet.go)"
    participant WS as "WalletService (internal/ee/service/wallet.go)"
    participant WR as "walletRepository (internal/repository/ent/wallet.go)"
    participant CS as "redisCache (internal/cache/)"

    API->>WS: "GetWalletBalanceV2(walletID)"
    WS->>WS: "GetWalletBalanceFromCache(walletID)"
    alt "Cache Hit"
        WS-->>API: "Return Cached Balance"
    else "Cache Miss"
        WS->>WR: "GetWalletByID(walletID)"
        WR-->>WS: "Static Balance (balance, credit_balance)"
        Note over WS: "Subtract pending usage & unpaid invoices"
        WS->>WS: "Calculate real-time breakdown"
        WS-->>API: "WalletBalanceResponse"
    end
```
Sources: [internal/ee/service/wallet.go:50-55](), [internal/repository/ent/wallet.go:104-149](), [internal/api/v1/wallet.go:135-188]()

---

## Implementation Details

### GetWalletBalanceV2 and Timeouts

The `GetWalletBalanceV2` method is the primary entry point for real-time calculation. It implements a timeout mechanism bounded by `walletBalanceComputeTimeout` set to 8 seconds. This ensures that expensive usage aggregations do not hang the request indefinitely.

Sources: [internal/ee/service/wallet.go:51]()

### Balance Calculation Logic

The service performs the following steps:
1. **Fetch Static Balance**: Retrieves the current `balance` and `credit_balance` from PostgreSQL via `GetWalletByID`. [internal/repository/ent/wallet.go:104-149]()
2. **Calculate Pending Usage**: Uses the billing engine to estimate unbilled charges for active subscriptions.
3. **Filter by Wallet Config**: Only usage charges that match the wallet's `AllowedPriceTypes` (e.g., `usage` for `PRE_PAID`) are considered. [internal/api/dto/wallet.go:137-142]()
4. **Subtract from Balance**: The pending amounts are converted to credits using the wallet's `ConversionRate` and subtracted from the static credit balance.

Sources: [internal/ee/service/wallet.go:47-51](), [internal/types/wallet.go:23-33]()

---

## API and Expansion Support

### GetCreditsAvailableBreakdown

The system can provide a granular breakdown of available credits, which is useful for customers with multiple credit sources (e.g., purchased credits vs. promotional grants).

- **Expand Field**: `credits_available_breakdown` [internal/types/expand.go:39]()
- **Logic**: The `GetCreditsAvailableBreakdown` method retrieves the breakdown of available credits by type (purchased, free, etc.) from the repository. [internal/ee/service/wallet.go:111-112]()

Sources: [internal/ee/service/wallet.go:111-112](), [internal/api/v1/wallet.go:86-116](), [internal/types/expand.go:39]()

---

## Performance and Caching

### Redis Integration

Real-time balance calculation can be expensive due to usage aggregation. The system utilizes Redis to cache these results:
- **Cache Lookup**: `GetWalletBalanceFromCache` is used to check for existing results before recomputing. [internal/ee/service/wallet.go:55]()
- **Staleness Control**: The method allows specifying `maxLiveSeconds` to bypass the cache if the data is older than the requested threshold. [internal/ee/service/wallet.go:55]()

Sources: [internal/ee/service/wallet.go:53-55](), [internal/api/v1/wallet.go:147-151]()

### Repository Caching

The `walletRepository` implements a local cache for the static wallet object to avoid redundant database hits for frequently accessed wallets.

Sources: [internal/repository/ent/wallet.go:112-115](), [internal/repository/ent/wallet.go:147-148]()

---

