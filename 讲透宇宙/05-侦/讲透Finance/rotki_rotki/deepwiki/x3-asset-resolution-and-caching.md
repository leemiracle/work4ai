<!-- source: DeepWiki mcp.deepwiki.com · repo rotki/rotki · extra page Asset Resolution and Caching · fetched 2026-11-12 -->

# Asset Resolution and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/changelog.rst](docs/changelog.rst)
- [rotkehlchen/assets/asset.py](rotkehlchen/assets/asset.py)
- [rotkehlchen/assets/converters.py](rotkehlchen/assets/converters.py)
- [rotkehlchen/assets/resolver.py](rotkehlchen/assets/resolver.py)
- [rotkehlchen/assets/spam_assets.py](rotkehlchen/assets/spam_assets.py)
- [rotkehlchen/assets/utils.py](rotkehlchen/assets/utils.py)
- [rotkehlchen/chain/ethereum/constants.py](rotkehlchen/chain/ethereum/constants.py)
- [rotkehlchen/chain/ethereum/oracles/uniswap.py](rotkehlchen/chain/ethereum/oracles/uniswap.py)
- [rotkehlchen/chain/ethereum/types.py](rotkehlchen/chain/ethereum/types.py)
- [rotkehlchen/constants/misc.py](rotkehlchen/constants/misc.py)
- [rotkehlchen/data/global.db](rotkehlchen/data/global.db)
- [rotkehlchen/data/globaldb_v2_v3_assets.sql](rotkehlchen/data/globaldb_v2_v3_assets.sql)
- [rotkehlchen/data_migrations/migrations/migration_3.py](rotkehlchen/data_migrations/migrations/migration_3.py)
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
- [rotkehlchen/tests/api/test_assets.py](rotkehlchen/tests/api/test_assets.py)
- [rotkehlchen/tests/api/test_assets_updates.py](rotkehlchen/tests/api/test_assets_updates.py)
- [rotkehlchen/tests/api/test_counterparty_asset_mappings.py](rotkehlchen/tests/api/test_counterparty_asset_mappings.py)
- [rotkehlchen/tests/api/test_current_assets_price.py](rotkehlchen/tests/api/test_current_assets_price.py)
- [rotkehlchen/tests/api/test_database.py](rotkehlchen/tests/api/test_database.py)
- [rotkehlchen/tests/api/test_icons.py](rotkehlchen/tests/api/test_icons.py)
- [rotkehlchen/tests/api/test_location_asset_mappings.py](rotkehlchen/tests/api/test_location_asset_mappings.py)
- [rotkehlchen/tests/api/test_misc.py](rotkehlchen/tests/api/test_misc.py)
- [rotkehlchen/tests/external_apis/test_coingecko.py](rotkehlchen/tests/external_apis/test_coingecko.py)
- [rotkehlchen/tests/external_apis/test_cryptocompare.py](rotkehlchen/tests/external_apis/test_cryptocompare.py)
- [rotkehlchen/tests/external_apis/test_defillama.py](rotkehlchen/tests/external_apis/test_defillama.py)
- [rotkehlchen/tests/fixtures/assets.py](rotkehlchen/tests/fixtures/assets.py)
- [rotkehlchen/tests/fixtures/globaldb.py](rotkehlchen/tests/fixtures/globaldb.py)
- [rotkehlchen/tests/unit/decoders/test_spam.py](rotkehlchen/tests/unit/decoders/test_spam.py)
- [rotkehlchen/tests/unit/globaldb/test_asset_updates.py](rotkehlchen/tests/unit/globaldb/test_asset_updates.py)
- [rotkehlchen/tests/unit/globaldb/test_globaldb.py](rotkehlchen/tests/unit/globaldb/test_globaldb.py)
- [rotkehlchen/tests/unit/globaldb/test_globaldb_consistency.py](rotkehlchen/tests/unit/globaldb/test_globaldb_consistency.py)
- [rotkehlchen/tests/unit/globaldb/test_upgrades.py](rotkehlchen/tests/unit/globaldb/test_upgrades.py)
- [rotkehlchen/tests/unit/test_assets.py](rotkehlchen/tests/unit/test_assets.py)
- [rotkehlchen/tests/unit/test_data_updates.py](rotkehlchen/tests/unit/test_data_updates.py)
- [rotkehlchen/tests/unit/test_defi_oracles.py](rotkehlchen/tests/unit/test_defi_oracles.py)
- [rotkehlchen/tests/unit/test_inquirer.py](rotkehlchen/tests/unit/test_inquirer.py)
- [rotkehlchen/tests/utils/globaldb.py](rotkehlchen/tests/utils/globaldb.py)

</details>



**Purpose**: This document explains the asset resolution and caching system in Rotki, which provides fast, reliable lookup of asset information through a multi-tier caching strategy. Asset resolution is the process of converting asset identifiers (like 'ETH', 'BTC', or EVM token addresses) into fully populated asset objects with metadata such as names, symbols, oracle mappings, and chain information.

**Scope**: This page covers the `AssetResolver` singleton, its LRU cache implementation, database fallback mechanisms, and integration with the Global Database. For information about the asset class hierarchy itself, see [3.1.1. Asset Type Hierarchy](). For exchange-specific asset symbol mapping, see [3.1.3. Exchange Asset Conversion]().

## Overview

The asset resolution system implements a performance-critical three-tier lookup strategy:

1.  **In-memory LRU cache** (4096 entries) - First check for recently accessed assets and metadata.
2.  **Global Database** - Query the local `global.db` if not cached.
3.  **Packaged Database** - Fallback to the bundled database for constant/standard assets if they are missing from the local database.

This architecture minimizes database queries for frequently accessed assets while ensuring all standard assets remain available even if not present in the user's local database.

Sources: [rotkehlchen/assets/resolver.py:32-52](), [rotkehlchen/assets/resolver.py:69-71]()

## AssetResolver Singleton

### Singleton Pattern Implementation

The `AssetResolver` uses Python's `__new__` method to implement a true singleton pattern. It manages multiple specialized caches to optimize different resolution paths.

**Natural Language to Code Entity Space: AssetResolver Structure**
```mermaid
graph TB
    subgraph "AssetResolver Initialization"
        Init["AssetResolver()"]
        CheckInstance{"__instance<br/>exists?"}
        ReturnExisting["Return existing<br/>__instance"]
        CreateNew["Create new instance<br/>Set _globaldb<br/>Set _constant_assets"]
        
        Init --> CheckInstance
        CheckInstance -->|Yes| ReturnExisting
        CheckInstance -->|No| CreateNew
    end
    
    subgraph "Code Entities: Cache Structures"
        GlobalDB["_globaldb:<br/>GlobalDBHandler"]
        ConstantAssets["_constant_assets:<br/>set[Asset]"]
        AssetsCache["assets_cache:<br/>LRUCacheLowerKey[AssetWithNameAndType]<br/>maxsize=4096"]
        TypesCache["types_cache:<br/>LRUCacheLowerKey[AssetType]<br/>maxsize=4096"]
        ExistenceCache["existence_cache:<br/>LRUCacheLowerKey[str]<br/>maxsize=4096"]
        CollectionCache["collection_main_asset_cache:<br/>LRUCacheLowerKey[str | None]<br/>maxsize=4096"]
    end
    
    CreateNew --> GlobalDB
    CreateNew --> ConstantAssets
    CreateNew --> AssetsCache
    CreateNew --> TypesCache
    CreateNew --> ExistenceCache
    CreateNew --> CollectionCache
```

The resolver maintains state through class-level attributes:
*   `_globaldb`: Reference to `GlobalDBHandler` for database queries [rotkehlchen/assets/resolver.py:34]().
*   `assets_cache`: Maps identifiers to `AssetWithNameAndType` instances [rotkehlchen/assets/resolver.py:38]().
*   `existence_cache`: Maps identifiers to their normalized strings, speeding up event deserialization [rotkehlchen/assets/resolver.py:45]().
*   `cache_clean_generation`: An integer incremented on every cache clear to prevent stale data from being re-cached by in-flight resolutions [rotkehlchen/assets/resolver.py:52]().

Sources: [rotkehlchen/assets/resolver.py:32-52](), [rotkehlchen/assets/resolver.py:54-71]()

## Resolution Flow

### Primary Resolution Method

The `resolve_asset()` method implements the core resolution logic, bridging the gap between a raw string identifier and a rich asset object.

**Natural Language to Code Entity Space: Resolution Data Flow**
```mermaid
graph TD
    Start["resolve_asset(identifier)"]
    CheckCache{"Check<br/>assets_cache"}
    ReturnCached["Return cached<br/>AssetWithNameAndType"]
    QueryGlobalDB["_globaldb.resolve_asset()"]
    CatchUnknown{"UnknownAsset<br/>exception?"}
    CheckConstant{"identifier in<br/>_constant_assets?"}
    RaiseError["Raise UnknownAsset"]
    QueryPackaged["resolve_asset_from_<br/>packaged_and_store()"]
    CheckGen["_may_cache(gen)?"]
    AddToCache["assets_cache.add()"]
    ReturnAsset["Return asset"]
    
    Start --> CheckCache
    CheckCache -->|Hit| ReturnCached
    CheckCache -->|Miss| QueryGlobalDB
    QueryGlobalDB --> CatchUnknown
    CatchUnknown -->|No exception| CheckGen
    CatchUnknown -->|Yes| CheckConstant
    CheckConstant -->|No| RaiseError
    CheckConstant -->|Yes| QueryPackaged
    QueryPackaged --> CheckGen
    CheckGen -->|True| AddToCache
    CheckGen -->|False| ReturnAsset
    AddToCache --> ReturnAsset
```

**Key Characteristics**:
*   **Case-insensitive lookups**: `LRUCacheLowerKey` normalizes identifiers to lowercase [rotkehlchen/assets/resolver.py:38]().
*   **Coherence Check**: The `_may_cache()` method ensures data isn't cached if a write transaction is open or if the cache was cleared during the DB query [rotkehlchen/assets/resolver.py:74-90]().
*   **Packaged DB fallback**: Standard assets (like ETH, BTC) missing from the user DB are restored from the packaged database via `resolve_asset_from_packaged_and_store()` [rotkehlchen/assets/resolver.py:227-235]().

Sources: [rotkehlchen/assets/resolver.py:74-90](), [rotkehlchen/assets/resolver.py:202-241]()

## Cache Architecture

### Cache Invalidation and Generations

To prevent race conditions where a resolution in flight re-caches data that was just deleted or edited, Rotki uses a generation counter.

| Component | Role |
| :--- | :--- |
| `cache_clean_generation` | Incremented on every `clean_memory_cache()` call [rotkehlchen/assets/resolver.py:96](). |
| `_may_cache()` | Compares the snapshot generation with the current one and checks if the DB connection is in a write state [rotkehlchen/assets/resolver.py:85-89](). |
| `clean_memory_cache()` | Can clear a specific identifier or the entire cache [rotkehlchen/assets/resolver.py:93-106](). |

Sources: [rotkehlchen/assets/resolver.py:52](), [rotkehlchen/assets/resolver.py:74-90](), [rotkehlchen/assets/resolver.py:93-106]()

## Resolution Methods Reference

### resolve_asset()
**Signature**: `resolve_asset(identifier: str) -> AssetWithNameAndType`
Resolves a string to the final asset representation (e.g., `EvmToken`, `CryptoAsset`). It handles case normalization and packaged DB fallback.
Sources: [rotkehlchen/assets/resolver.py:202-241]()

### resolve_asset_to_class()
**Signature**: `resolve_asset_to_class(identifier: str, expected_type: type[T]) -> T`
Resolves an asset and validates that it matches the expected subclass (e.g., ensuring a token address resolves to an `EvmToken`). If the local DB has a wrong type for a constant asset, it attempts to fix it from the packaged DB.
Sources: [rotkehlchen/assets/resolver.py:279-311]()

### get_collection_main_asset()
**Signature**: `get_collection_main_asset(identifier: str) -> str | None`
Determines if an asset belongs to a collection (e.g., WETH on different chains grouped under ETH). It uses `collection_main_asset_cache` to avoid repeated joins in the Global DB.
Sources: [rotkehlchen/assets/resolver.py:109-125]()

### check_existence()
**Signature**: `check_existence(identifier: str, query_packaged_db: bool = True) -> str`
A lightweight check that returns the normalized identifier if the asset exists, otherwise raises `UnknownAsset`. This is heavily used during transaction deserialization.
Sources: [rotkehlchen/assets/resolver.py:254-277]()

## Integration with Asset Class

The `Asset` class hierarchy delegates its resolution logic to the `AssetResolver` singleton.

**Implementation in Asset.py**
```python
# [rotkehlchen/assets/asset.py:148-160]
def check_existence(self, query_packaged_db: bool = True) -> Asset:
    normalized_id = AssetResolver.check_existence(self.identifier, query_packaged_db=query_packaged_db)
    object.__setattr__(self, 'identifier', normalized_id)
    return self

# [rotkehlchen/assets/asset.py:183-197]
def resolve(self) -> AssetWithNameAndType:
    if self.identifier.startswith(NFT_DIRECTIVE):
        # NFT resolution logic
        ...
    return AssetResolver.resolve_asset(identifier=self.identifier)
```

Sources: [rotkehlchen/assets/asset.py:148-160](), [rotkehlchen/assets/asset.py:183-197]()

## Global Database Fallback

The `GlobalDBHandler` manages the actual SQL queries and the connection to the `packaged_db`.

*   **Packaged DB**: A read-only SQLite database bundled with the application containing canonical asset data [rotkehlchen/globaldb/handler.py:154]().
*   **Resolution Query**: The `resolve_asset` method in the handler joins multiple tables (`assets`, `common_asset_details`, `evm_tokens`, etc.) to build the full asset metadata [rotkehlchen/globaldb/handler.py:89-106]().

Sources: [rotkehlchen/globaldb/handler.py:150-170](), [rotkehlchen/globaldb/handler.py:89-106]()

---

