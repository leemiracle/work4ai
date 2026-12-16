<!-- source: DeepWiki mcp.deepwiki.com · repo rotki/rotki · extra page Asset Collections and Updates · fetched 2026-11-12 -->

# Asset Collections and Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/changelog.rst](docs/changelog.rst)
- [rotkehlchen/assets/asset.py](rotkehlchen/assets/asset.py)
- [rotkehlchen/assets/converters.py](rotkehlchen/assets/converters.py)
- [rotkehlchen/assets/resolver.py](rotkehlchen/assets/resolver.py)
- [rotkehlchen/assets/spam_assets.py](rotkehlchen/assets/spam_assets.py)
- [rotkehlchen/assets/utils.py](rotkehlchen/assets/utils.py)
- [rotkehlchen/chain/ethereum/airdrops.py](rotkehlchen/chain/ethereum/airdrops.py)
- [rotkehlchen/chain/ethereum/constants.py](rotkehlchen/chain/ethereum/constants.py)
- [rotkehlchen/chain/ethereum/modules/yearn/vesting/__init__.py](rotkehlchen/chain/ethereum/modules/yearn/vesting/__init__.py)
- [rotkehlchen/chain/ethereum/modules/yearn/vesting/balances.py](rotkehlchen/chain/ethereum/modules/yearn/vesting/balances.py)
- [rotkehlchen/chain/ethereum/modules/yearn/vesting/constants.py](rotkehlchen/chain/ethereum/modules/yearn/vesting/constants.py)
- [rotkehlchen/chain/ethereum/modules/yearn/vesting/decoder.py](rotkehlchen/chain/ethereum/modules/yearn/vesting/decoder.py)
- [rotkehlchen/chain/ethereum/oracles/uniswap.py](rotkehlchen/chain/ethereum/oracles/uniswap.py)
- [rotkehlchen/chain/ethereum/types.py](rotkehlchen/chain/ethereum/types.py)
- [rotkehlchen/constants/misc.py](rotkehlchen/constants/misc.py)
- [rotkehlchen/constants/timing.py](rotkehlchen/constants/timing.py)
- [rotkehlchen/data/global.db](rotkehlchen/data/global.db)
- [rotkehlchen/data/globaldb_v2_v3_assets.sql](rotkehlchen/data/globaldb_v2_v3_assets.sql)
- [rotkehlchen/data_migrations/migrations/migration_3.py](rotkehlchen/data_migrations/migrations/migration_3.py)
- [rotkehlchen/db/cache.py](rotkehlchen/db/cache.py)
- [rotkehlchen/db/calendar.py](rotkehlchen/db/calendar.py)
- [rotkehlchen/db/constants.py](rotkehlchen/db/constants.py)
- [rotkehlchen/db/updates.py](rotkehlchen/db/updates.py)
- [rotkehlchen/externalapis/coingecko.py](rotkehlchen/externalapis/coingecko.py)
- [rotkehlchen/externalapis/cryptocompare.py](rotkehlchen/externalapis/cryptocompare.py)
- [rotkehlchen/externalapis/defillama.py](rotkehlchen/externalapis/defillama.py)
- [rotkehlchen/globaldb/asset_updates/__init__.py](rotkehlchen/globaldb/asset_updates/__init__.py)
- [rotkehlchen/globaldb/asset_updates/manager.py](rotkehlchen/globaldb/asset_updates/manager.py)
- [rotkehlchen/globaldb/asset_updates/parsers.py](rotkehlchen/globaldb/asset_updates/parsers.py)
- [rotkehlchen/globaldb/asset_updates/types.py](rotkehlchen/globaldb/asset_updates/types.py)
- [rotkehlchen/globaldb/handler.py](rotkehlchen/globaldb/handler.py)
- [rotkehlchen/globaldb/manual_price_oracles.py](rotkehlchen/globaldb/manual_price_oracles.py)
- [rotkehlchen/globaldb/minimized_schema.py](rotkehlchen/globaldb/minimized_schema.py)
- [rotkehlchen/globaldb/schema.py](rotkehlchen/globaldb/schema.py)
- [rotkehlchen/globaldb/upgrades/manager.py](rotkehlchen/globaldb/upgrades/manager.py)
- [rotkehlchen/globaldb/upgrades/v16_v17.py](rotkehlchen/globaldb/upgrades/v16_v17.py)
- [rotkehlchen/globaldb/upgrades/v2_v3.py](rotkehlchen/globaldb/upgrades/v2_v3.py)
- [rotkehlchen/globaldb/utils.py](rotkehlchen/globaldb/utils.py)
- [rotkehlchen/icons.py](rotkehlchen/icons.py)
- [rotkehlchen/inquirer.py](rotkehlchen/inquirer.py)
- [rotkehlchen/interfaces.py](rotkehlchen/interfaces.py)
- [rotkehlchen/tasks/assets.py](rotkehlchen/tasks/assets.py)
- [rotkehlchen/tasks/calendar.py](rotkehlchen/tasks/calendar.py)
- [rotkehlchen/tasks/manager.py](rotkehlchen/tasks/manager.py)
- [rotkehlchen/tasks/utils.py](rotkehlchen/tasks/utils.py)
- [rotkehlchen/tests/api/test_assets.py](rotkehlchen/tests/api/test_assets.py)
- [rotkehlchen/tests/api/test_assets_updates.py](rotkehlchen/tests/api/test_assets_updates.py)
- [rotkehlchen/tests/api/test_calendar.py](rotkehlchen/tests/api/test_calendar.py)
- [rotkehlchen/tests/api/test_counterparty_asset_mappings.py](rotkehlchen/tests/api/test_counterparty_asset_mappings.py)
- [rotkehlchen/tests/api/test_current_assets_price.py](rotkehlchen/tests/api/test_current_assets_price.py)
- [rotkehlchen/tests/api/test_database.py](rotkehlchen/tests/api/test_database.py)
- [rotkehlchen/tests/api/test_icons.py](rotkehlchen/tests/api/test_icons.py)
- [rotkehlchen/tests/api/test_location_asset_mappings.py](rotkehlchen/tests/api/test_location_asset_mappings.py)
- [rotkehlchen/tests/api/test_metadata.py](rotkehlchen/tests/api/test_metadata.py)
- [rotkehlchen/tests/api/test_misc.py](rotkehlchen/tests/api/test_misc.py)
- [rotkehlchen/tests/db/test_calendar.py](rotkehlchen/tests/db/test_calendar.py)
- [rotkehlchen/tests/external_apis/test_coingecko.py](rotkehlchen/tests/external_apis/test_coingecko.py)
- [rotkehlchen/tests/external_apis/test_cryptocompare.py](rotkehlchen/tests/external_apis/test_cryptocompare.py)
- [rotkehlchen/tests/external_apis/test_defillama.py](rotkehlchen/tests/external_apis/test_defillama.py)
- [rotkehlchen/tests/fixtures/assets.py](rotkehlchen/tests/fixtures/assets.py)
- [rotkehlchen/tests/fixtures/globaldb.py](rotkehlchen/tests/fixtures/globaldb.py)
- [rotkehlchen/tests/unit/decoders/test_spam.py](rotkehlchen/tests/unit/decoders/test_spam.py)
- [rotkehlchen/tests/unit/decoders/test_yearn_vesting.py](rotkehlchen/tests/unit/decoders/test_yearn_vesting.py)
- [rotkehlchen/tests/unit/globaldb/test_asset_updates.py](rotkehlchen/tests/unit/globaldb/test_asset_updates.py)
- [rotkehlchen/tests/unit/globaldb/test_globaldb.py](rotkehlchen/tests/unit/globaldb/test_globaldb.py)
- [rotkehlchen/tests/unit/globaldb/test_globaldb_consistency.py](rotkehlchen/tests/unit/globaldb/test_globaldb_consistency.py)
- [rotkehlchen/tests/unit/globaldb/test_upgrades.py](rotkehlchen/tests/unit/globaldb/test_upgrades.py)
- [rotkehlchen/tests/unit/test_assets.py](rotkehlchen/tests/unit/test_assets.py)
- [rotkehlchen/tests/unit/test_calendar_reminders.py](rotkehlchen/tests/unit/test_calendar_reminders.py)
- [rotkehlchen/tests/unit/test_data_updates.py](rotkehlchen/tests/unit/test_data_updates.py)
- [rotkehlchen/tests/unit/test_defi_oracles.py](rotkehlchen/tests/unit/test_defi_oracles.py)
- [rotkehlchen/tests/unit/test_ethereum_airdrops.py](rotkehlchen/tests/unit/test_ethereum_airdrops.py)
- [rotkehlchen/tests/unit/test_inquirer.py](rotkehlchen/tests/unit/test_inquirer.py)
- [rotkehlchen/tests/unit/test_tasks_manager.py](rotkehlchen/tests/unit/test_tasks_manager.py)
- [rotkehlchen/tests/utils/globaldb.py](rotkehlchen/tests/utils/globaldb.py)

</details>



This document describes how Rotki manages asset collections for multi-chain tokens, updates asset data from external sources, and automatically detects spam assets. For information about the asset type hierarchy and resolution, see [Asset Type Hierarchy](3.1.1) and [Asset Resolution and Caching](3.1.2).

## Overview

Asset collections group the same asset across multiple blockchains (e.g., USDC on Ethereum, Polygon, Arbitrum), enabling unified tracking and display. Asset updates synchronize the global database with the latest asset definitions from GitHub releases. Spam detection automatically identifies and marks spam tokens based on protocol patterns and heuristics.

## Asset Collections

### Purpose and Structure

Asset collections solve the problem of representing the same logical asset across multiple EVM chains and exchanges. When a token exists on multiple chains (e.g., bridged versions), Rotki groups them under a single collection with a main representative asset. This grouping ensures that historical prices for a token existing on several chains come from the main asset it is grouped with (e.g., WETH on Arbitrum/Optimism is priced as ETH) [docs/changelog.rst:7-7]().

**Database Schema:**

```mermaid
erDiagram
    "asset_collections" ||--o{ "multiasset_mappings" : "has"
    "assets" ||--o{ "multiasset_mappings" : "belongs to"
    
    "asset_collections" {
        INTEGER id PK
        TEXT name
        TEXT symbol
        TEXT main_asset FK
    }
    
    "multiasset_mappings" {
        INTEGER collection_id FK
        TEXT asset FK
    }
    
    "assets" {
        TEXT identifier PK
        TEXT name
        CHAR type
    }
```

Sources: [rotkehlchen/globaldb/handler.py:102-106](), [rotkehlchen/data/global.db:33-36]()

### Collection Management

The `GlobalDBHandler.get_assets_mappings()` method retrieves asset information including collection membership by joining the `multiasset_mappings` and `asset_collections` tables [rotkehlchen/globaldb/handler.py:102-106]().

**Natural Language to Code Entity Space: Collection Querying**

```mermaid
graph TD
    UserRequest["User requests assets with collections"]
    Handler["GlobalDBHandler.get_assets_mappings()"]
    QueryStr["ALL_ASSETS_TABLES_QUERY_WITH_COLLECTIONS"]
    DB["Global Database (global.db)"]
    ResultDict["Asset mapping result dict"]
    
    UserRequest --> Handler
    Handler --> QueryStr
    QueryStr --> DB
    DB --> ResultDict
    
    subgraph "SQL Joins"
        Table1["assets"]
        Table2["multiasset_mappings"]
        Table3["asset_collections"]
    end
    
    QueryStr -.-> Table1
    Table1 --- Table2
    Table2 --- Table3
```

Sources: [rotkehlchen/globaldb/handler.py:102-106](), [rotkehlchen/globaldb/handler.py:420-459]()

The query `ALL_ASSETS_TABLES_QUERY_WITH_COLLECTIONS` joins multiple tables to retrieve comprehensive asset information:

| Table | Purpose |
|-------|---------|
| `assets` | Base asset identifier and type [rotkehlchen/globaldb/handler.py:89-95]() |
| `common_asset_details` | Symbol, name, oracle mappings [rotkehlchen/globaldb/handler.py:103-103]() |
| `evm_tokens` / `solana_tokens` | Chain-specific details and protocols [rotkehlchen/globaldb/handler.py:91-93]() |
| `multiasset_mappings` | Links assets to collections [rotkehlchen/globaldb/handler.py:105-105]() |
| `asset_collections` | Collection metadata (name, symbol, main_asset) [rotkehlchen/globaldb/handler.py:105-105]() |

Sources: [rotkehlchen/globaldb/handler.py:89-106]()

## Asset Update Mechanism

### Update Architecture

Asset updates synchronize the global database with canonical asset definitions. The `RotkiDataUpdater` (referred to as `data_updater` in the `TaskManager`) handles the lifecycle of checking and applying updates [rotkehlchen/tasks/manager.py:141-141]().

```mermaid
graph TB
    CheckUpdate["TaskManager periodic check"]
    Updater["RotkiDataUpdater.check_for_updates()"]
    GitHub["External Asset Data Source"]
    Apply["GlobalDBHandler schema/data updates"]
    
    CheckUpdate --> Updater
    Updater --> GitHub
    GitHub -- "info.json" --> Updater
    Updater -- "SQL scripts" --> Apply
    Apply --> ResetCache["AssetResolver.clean_memory_cache()"]
```

Sources: [rotkehlchen/tasks/manager.py:172-172](), [rotkehlchen/assets/resolver.py:58-66]()

### Version Tracking

The global database tracks the current asset version in the `settings` table [rotkehlchen/data/global.db:48-51](). The `GlobalDBHandler` manages the `assets_version` setting, which is checked against the latest available version from the update server [rotkehlchen/globaldb/handler.py:200-203]().

Sources: [rotkehlchen/globaldb/handler.py:70-71](), [rotkehlchen/data/global.db:48-51]()

## Spam Asset Detection

### Detection System

Rotki automatically detects spam tokens using pattern matching and protocol analysis. The `autodetect_spam_assets_in_db()` function runs as a periodic task [rotkehlchen/tasks/manager.py:45-45]().

**Natural Language to Code Entity Space: Spam Detection Flow**

```mermaid
graph TD
    Task["TaskManager._maybe_autodetect_spam_assets()"]
    Logic["autodetect_spam_assets_in_db()"]
    Criteria["Spam Criteria (Regex/Keywords)"]
    DBUpdate["GlobalDBHandler.set_token_spam_protocol()"]
    Constant["SPAM_PROTOCOL = 'spam'"]
    
    Task --> Logic
    Logic --> Criteria
    Logic --> DBUpdate
    DBUpdate --> Constant
```

Sources: [rotkehlchen/tasks/manager.py:45-45](), [rotkehlchen/globaldb/handler.py:50-50](), [rotkehlchen/tasks/assets.py:37-37]()

### Protocol-Based Marking

Assets are marked as spam by setting their `protocol` field in the `evm_tokens` or `solana_tokens` table to the `SPAM_PROTOCOL` constant [rotkehlchen/globaldb/handler.py:50-50]().

When retrieving asset mappings via `GlobalDBHandler.get_assets_mappings()`, the system checks the protocol field:
- If the protocol matches `SPAM_PROTOCOL`, the asset is flagged with `'is_spam': True` in the result dictionary [rotkehlchen/globaldb/handler.py:453-454]().

Sources: [rotkehlchen/globaldb/handler.py:453-454](), [rotkehlchen/types.py:41-41]()

### Cache and Timing

Spam detection is a periodic task controlled by `SPAM_ASSETS_DETECTION_REFRESH` [rotkehlchen/constants/timing.py:28-28](). The `TaskManager` ensures these tasks do not run more frequently than defined [rotkehlchen/tasks/manager.py:21-21]().

Sources: [rotkehlchen/tasks/manager.py:21-21](), [rotkehlchen/constants/timing.py:28-28]()

### Ignored Assets

Users can also manually ignore assets, which is handled separately from the automated spam detection but serves a similar purpose in filtering. The `IgnoredAssetsHandling` class and `ignoredassetsresource` API endpoint manage these user-defined exclusions [rotkehlchen/assets/ignored_assets_handling.py:23-23](), [rotkehlchen/tests/api/test_assets.py:172-182]().

Sources: [rotkehlchen/assets/ignored_assets_handling.py:23-23](), [rotkehlchen/tests/api/test_assets.py:172-182]()

## Integration with External Converters

When assets are imported from exchanges, the `rotkehlchen/assets/converters.py` module maps exchange-specific symbols to the canonical Rotki identifiers. This process often interacts with the `GlobalDBHandler` to resolve location-specific mappings [rotkehlchen/assets/converters.py:82-86]().

| Exchange | Function | Mapping Source |
|----------|----------|----------------|
| Kraken | `asset_from_kraken` | `Location.KRAKEN` mappings [rotkehlchen/assets/converters.py:82-86]() |
| Binance | `asset_from_binance` | `RENAMED_BINANCE_ASSETS` & `Location.BINANCE` [rotkehlchen/assets/converters.py:179-186]() |
| Bitfinex | `asset_from_bitfinex` | `Location.BITFINEX` mappings [rotkehlchen/assets/converters.py:116-120]() |

Sources: [rotkehlchen/assets/converters.py:49-186]()

---

