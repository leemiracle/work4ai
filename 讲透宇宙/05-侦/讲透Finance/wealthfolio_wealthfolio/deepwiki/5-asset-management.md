<!-- source: DeepWiki mcp.deepwiki.com · repo wealthfolio/wealthfolio · page 5 Asset Management · fetched 2026-11-12 -->

# Asset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/features/devices-sync/services/sync-service.pairing.test.ts](apps/frontend/src/features/devices-sync/services/sync-service.pairing.test.ts)
- [apps/frontend/src/pages/asset/asset-edit-sheet.tsx](apps/frontend/src/pages/asset/asset-edit-sheet.tsx)
- [crates/core/src/assets/asset_id.rs](crates/core/src/assets/asset_id.rs)
- [crates/core/src/assets/assets_model.rs](crates/core/src/assets/assets_model.rs)
- [crates/core/src/assets/assets_model_tests.rs](crates/core/src/assets/assets_model_tests.rs)
- [crates/core/src/assets/assets_service.rs](crates/core/src/assets/assets_service.rs)
- [crates/core/src/assets/auto_classification.rs](crates/core/src/assets/auto_classification.rs)
- [crates/core/src/assets/mod.rs](crates/core/src/assets/mod.rs)

</details>



The Asset Management system is responsible for the modeling, identity resolution, and classification of all financial instruments within Wealthfolio. It bridges the gap between raw data from external providers (like Yahoo Finance or CoinGecko) and the internal portfolio engine by ensuring every holding is mapped to a unique, canonical instrument.

The system distinguishes between **Market Instruments** (Investment kind), which are automatically priced and tracked via lots, and **Alternative Assets**, which represent physical or non-standard holdings like real estate or collectibles.

## System Overview

The core of the asset system is defined by the `Asset` model and its behavioral classifications.

### Core Entities
*   **AssetKind**: Defines the broad behavior of the asset. `INVESTMENT` and `PRIVATE_EQUITY` are treated as tradable securities, while `PROPERTY`, `VEHICLE`, and `LIABILITY` are treated as alternative assets [crates/core/src/assets/assets_model.rs:28-39]().
*   **InstrumentType**: A granular classification for market instruments (e.g., `EQUITY`, `CRYPTO`, `BOND`, `OPTION`) used primarily for routing to the correct market data provider [crates/core/src/assets/assets_model.rs:47-54]().
*   **QuoteMode**: Determines if an asset is priced via the `MARKET` data pipeline or updated `MANUAL`ly by the user [crates/core/src/assets/assets_model.rs:59-63]().

### Asset Resolution Pipeline
Wealthfolio uses a multi-stage pipeline to resolve ambiguous symbols (e.g., "AAPL" or "BTC-USD") into canonical database entities. This process involves stripping provider-specific suffixes (like Yahoo's `.TO`), identifying crypto pairs, and checking a local index before querying external providers [crates/core/src/assets/assets_service.rs:135-185]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User Input: 'AAPL' or 'BTC-USD'"]
    end

    subgraph "Code Entity Space (AssetService)"
        Resolver["AssetService::resolve_assets"]
        LocalIndex["AssetResolutionLocalIndex"]
        Identity["CanonicalMarketIdentity"]
        ProviderSearch["QuoteService::search_symbols"]
    end

    Input --> Resolver
    Resolver --> LocalIndex
    LocalIndex -- "1. Match by ISIN/InstrumentKey" --> Identity
    LocalIndex -- "2. Match by Symbol/Alias" --> Identity
    Identity -- "Not Found" --> ProviderSearch
    ProviderSearch -- "Found" --> NewAsset["NewAsset Struct"]
    NewAsset --> DB[("SQLite: assets table")]
```
Sources: [crates/core/src/assets/assets_service.rs:82-130](), [crates/core/src/assets/assets_service.rs:187-210](), [crates/core/src/assets/assets_model.rs:253-268]()

---

## Sub-Systems

### Asset Service & Identity Resolution
The `AssetService` handles the lifecycle of asset creation and identification. It manages the `InstrumentKey`, a unique string generated from a combination of symbol, exchange MIC, and instrument type to prevent duplicate securities across different exchanges. It also handles specialized logic for crypto pair splitting and CUSIP-to-ISIN normalization.

For details, see [Asset Service & Identity Resolution](#5.1).

### Auto-Classification & Taxonomies
When an asset is added, the `AutoClassificationService` attempts to map it to standard taxonomies. It uses provider metadata (like Yahoo's `quoteType` and `sector`) to automatically assign GICS sectors, regions, and asset classes. This ensures that new holdings immediately contribute to portfolio allocation views without manual tagging.

For details, see [Auto-Classification & Taxonomies](#5.2).

### Alternative Assets & Manual Valuations
Assets that lack a public ticker (e.g., a home or a car) are managed via the `AlternativeAssetService`. These assets bypass the market data pipeline and rely on `QuoteMode::Manual`. The system supports tracking liabilities (mortgages/loans) and linking them to specific assets to calculate net equity.

For details, see [Alternative Assets & Manual Valuations](#5.3).

---

## Technical Mapping

The following diagram illustrates how frontend UI components interact with the Rust backend services to manage assets.

```mermaid
sequenceDiagram
    participant UI as AssetEditSheet (React)
    participant Adapter as invoke('assets_update_profile')
    participant Service as AssetService (Rust)
    participant Classifier as AutoClassificationService
    participant DB as SQLite (assets table)

    UI->>Adapter: Submit Form Data
    Adapter->>Service: UpdateAssetProfile
    Service->>Classifier: ClassificationInput
    Classifier-->>Service: Taxonomy Assignments
    Service->>DB: UPDATE assets SET ...
    DB-->>UI: Success (via DomainEvent)
```
Sources: [apps/frontend/src/pages/asset/asset-edit-sheet.tsx:75-85](), [crates/core/src/assets/assets_service.rs:608-640](), [crates/core/src/assets/auto_classification.rs:172-195]()

### Key Data Structures

| Struct/Enum | Purpose | File |
|:---|:---|:---|
| `Asset` | The primary relational model for all instruments. | [crates/core/src/assets/assets_model.rs:205-240]() |
| `AssetSpec` | Template used for creating or ensuring an asset exists. | [crates/core/src/assets/assets_model.rs:325-340]() |
| `OptionSpec` | Specialized metadata for derivatives (strike, expiry, multiplier). | [crates/core/src/assets/assets_model.rs:121-128]() |
| `BondSpec` | Specialized metadata for fixed-income (maturity, coupon rate). | [crates/core/src/assets/assets_model.rs:133-139]() |

Sources: [crates/core/src/assets/assets_model.rs:1-150]()

---

