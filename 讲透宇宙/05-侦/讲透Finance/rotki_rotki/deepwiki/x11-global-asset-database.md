<!-- source: DeepWiki mcp.deepwiki.com · repo rotki/rotki · extra page Global Asset Database · fetched 2026-11-12 -->

# Global Asset Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rotkehlchen/chain/base/modules/aerodrome/decoder.py](rotkehlchen/chain/base/modules/aerodrome/decoder.py)
- [rotkehlchen/chain/ethereum/constants.py](rotkehlchen/chain/ethereum/constants.py)
- [rotkehlchen/chain/ethereum/modules/convex/convex_cache.py](rotkehlchen/chain/ethereum/modules/convex/convex_cache.py)
- [rotkehlchen/chain/ethereum/types.py](rotkehlchen/chain/ethereum/types.py)
- [rotkehlchen/chain/evm/decoding/curve/curve_cache.py](rotkehlchen/chain/evm/decoding/curve/curve_cache.py)
- [rotkehlchen/chain/evm/decoding/gearbox/gearbox_cache.py](rotkehlchen/chain/evm/decoding/gearbox/gearbox_cache.py)
- [rotkehlchen/chain/evm/decoding/velodrome/constants.py](rotkehlchen/chain/evm/decoding/velodrome/constants.py)
- [rotkehlchen/chain/evm/decoding/velodrome/decoder.py](rotkehlchen/chain/evm/decoding/velodrome/decoder.py)
- [rotkehlchen/chain/evm/decoding/velodrome/velodrome_cache.py](rotkehlchen/chain/evm/decoding/velodrome/velodrome_cache.py)
- [rotkehlchen/chain/optimism/modules/velodrome/constants.py](rotkehlchen/chain/optimism/modules/velodrome/constants.py)
- [rotkehlchen/chain/optimism/modules/velodrome/decoder.py](rotkehlchen/chain/optimism/modules/velodrome/decoder.py)
- [rotkehlchen/data/global.db](rotkehlchen/data/global.db)
- [rotkehlchen/data/globaldb_v2_v3_assets.sql](rotkehlchen/data/globaldb_v2_v3_assets.sql)
- [rotkehlchen/db/constants.py](rotkehlchen/db/constants.py)
- [rotkehlchen/db/updates.py](rotkehlchen/db/updates.py)
- [rotkehlchen/globaldb/asset_updates/__init__.py](rotkehlchen/globaldb/asset_updates/__init__.py)
- [rotkehlchen/globaldb/asset_updates/manager.py](rotkehlchen/globaldb/asset_updates/manager.py)
- [rotkehlchen/globaldb/asset_updates/parsers.py](rotkehlchen/globaldb/asset_updates/parsers.py)
- [rotkehlchen/globaldb/asset_updates/types.py](rotkehlchen/globaldb/asset_updates/types.py)
- [rotkehlchen/globaldb/minimized_schema.py](rotkehlchen/globaldb/minimized_schema.py)
- [rotkehlchen/globaldb/schema.py](rotkehlchen/globaldb/schema.py)
- [rotkehlchen/globaldb/upgrades/manager.py](rotkehlchen/globaldb/upgrades/manager.py)
- [rotkehlchen/globaldb/upgrades/v16_v17.py](rotkehlchen/globaldb/upgrades/v16_v17.py)
- [rotkehlchen/globaldb/upgrades/v2_v3.py](rotkehlchen/globaldb/upgrades/v2_v3.py)
- [rotkehlchen/globaldb/utils.py](rotkehlchen/globaldb/utils.py)
- [rotkehlchen/tests/api/test_counterparty_asset_mappings.py](rotkehlchen/tests/api/test_counterparty_asset_mappings.py)
- [rotkehlchen/tests/api/test_database.py](rotkehlchen/tests/api/test_database.py)
- [rotkehlchen/tests/api/test_location_asset_mappings.py](rotkehlchen/tests/api/test_location_asset_mappings.py)
- [rotkehlchen/tests/api/test_misc.py](rotkehlchen/tests/api/test_misc.py)
- [rotkehlchen/tests/fixtures/assets.py](rotkehlchen/tests/fixtures/assets.py)
- [rotkehlchen/tests/fixtures/globaldb.py](rotkehlchen/tests/fixtures/globaldb.py)
- [rotkehlchen/tests/unit/decoders/test_aerodrome.py](rotkehlchen/tests/unit/decoders/test_aerodrome.py)
- [rotkehlchen/tests/unit/decoders/test_velodrome.py](rotkehlchen/tests/unit/decoders/test_velodrome.py)
- [rotkehlchen/tests/unit/globaldb/test_asset_updates.py](rotkehlchen/tests/unit/globaldb/test_asset_updates.py)
- [rotkehlchen/tests/unit/globaldb/test_globaldb_cache.py](rotkehlchen/tests/unit/globaldb/test_globaldb_cache.py)
- [rotkehlchen/tests/unit/globaldb/test_globaldb_consistency.py](rotkehlchen/tests/unit/globaldb/test_globaldb_consistency.py)
- [rotkehlchen/tests/unit/globaldb/test_upgrades.py](rotkehlchen/tests/unit/globaldb/test_upgrades.py)
- [rotkehlchen/tests/unit/test_data_updates.py](rotkehlchen/tests/unit/test_data_updates.py)
- [rotkehlchen/tests/utils/globaldb.py](rotkehlchen/tests/utils/globaldb.py)

</details>



## Purpose and Scope

The Global Asset Database is a shared, application-wide SQLite database that stores metadata for all cryptocurrency assets supported by Rotki. It contains asset identifiers, names, symbols, oracle mappings (Coingecko, Cryptocompare), price history, and exchange-specific symbol mappings. Unlike the User Database (see [3.3.1]()), the Global DB is not encrypted and is shared across all user accounts.

This document covers the GlobalDB's architecture, schema structure, upgrade mechanisms, and how it integrates with the asset resolution system. For information about how assets are resolved and cached in memory, see [3.1]().

## Database File Architecture

The Global Database uses a dual-database architecture with a packaged read-only version shipped with the application and a user-writable copy that receives upgrades and updates.

**Dual Database Architecture**

```mermaid
graph TB
    subgraph Package["Application Package"]
        PackagedDB["rotkehlchen/data/global.db<br/>Packaged Database<br/>Read-Only"]
    end
    
    subgraph UserDir["User Data Directory (~/.local/share/rotki/global/)"]
        UserGlobalDB["global.db<br/>User Database<br/>Read-Write"]
        Backup["global.db.backup<br/>Backup Copy"]
    end
    
    subgraph Handler["GlobalDBHandler Singleton"]
        MainConn["conn: DBConnection<br/>DBConnectionType.GLOBAL"]
        PackagedConn["_packaged_db_conn: DBConnection<br/>DBConnectionType.GLOBAL"]
        Lock["packaged_db_lock: Semaphore"]
    end
    
    PackagedDB -->|"Copied on first run"| UserGlobalDB
    UserGlobalDB -.->|"Backup before upgrade"| Backup
    
    MainConn -->|"Write operations"| UserGlobalDB
    PackagedConn -->|"Fallback queries"| PackagedDB
    
    Handler --> MainConn
    Handler --> PackagedConn
    Handler --> Lock
```

**Sources:** [rotkehlchen/globaldb/handler.py:108-172](), [rotkehlchen/globaldb/handler.py:184-197]()

### Database File Lifecycle

The `GlobalDBHandler` singleton manages both database connections:

**Initialization Process** ([rotkehlchen/globaldb/handler.py:118-172]()):
1. Check if `~/.local/share/rotki/global/global.db` exists.
2. If not, copy from `rotkehlchen/data/global.db` (packaged version).
3. Open write connection to user copy via `DBConnection`.
4. Lazily initialize packaged DB connection via `packaged_db_conn()` when needed.
5. Initialize `AssetResolver` singleton with reference to `GlobalDBHandler`.

**Connection Types:**
- `conn`: Primary read-write connection to user's `global.db`.
- `_packaged_db_conn`: Read-only connection to packaged `global.db`, used when resolving constant assets not yet in user DB.

**Sources:** [rotkehlchen/globaldb/handler.py:118-172](), [rotkehlchen/globaldb/handler.py:184-197]()

## Database Schema Structure

The Global DB schema organizes asset data into multiple interconnected tables. The identifiers are generally case-insensitive using `COLLATE NOCASE` [rotkehlchen/data/global.db:34]().

```mermaid
erDiagram
    "assets" ||--o| "common_asset_details" : "has"
    "assets" ||--o| "evm_tokens" : "implements"
    "assets" ||--o| "solana_tokens" : "implements"
    "assets" ||--o| "custom_assets" : "implements"
    "evm_tokens" ||--o{ "underlying_tokens_list" : "has"
    "assets" }o--o{ "multiasset_mappings" : "belongs to"
    "multiasset_mappings" }o--|| "asset_collections" : "grouped by"
    "assets" ||--o{ "user_owned_assets" : "tracked"
    "assets" }o--|| "price_history" : "has prices"
    "assets" }o--|| "location_asset_mappings" : "mapped at"
    
    "assets" {
        TEXT identifier PK "Case-insensitive"
        TEXT name
        CHAR type FK "Asset type enum"
    }
    
    "common_asset_details" {
        TEXT identifier PK
        TEXT symbol
        TEXT coingecko
        TEXT cryptocompare
        TEXT forked FK
        INTEGER started
        TEXT swapped_for FK
    }
    
    "evm_tokens" {
        TEXT identifier PK
        CHAR token_kind FK "ERC20/ERC721"
        INTEGER chain "ChainID"
        VARCHAR address "0x..."
        INTEGER decimals
        TEXT protocol
    }
    
    "underlying_tokens_list" {
        TEXT identifier FK
        TEXT weight
        TEXT parent_token_entry FK
    }
    
    "asset_collections" {
        INTEGER id PK
        TEXT name
        TEXT symbol
        TEXT main_asset FK
    }
```

**Sources:** [rotkehlchen/globaldb/schema.py:126-132](), [rotkehlchen/globaldb/schema.py:106-119](), [rotkehlchen/globaldb/schema.py:149-159](), [rotkehlchen/globaldb/schema.py:1-11](), [rotkehlchen/globaldb/schema.py:177-202]()

### Core Tables

#### `assets` Table
The primary table for all assets. Uses case-insensitive collation for identifier lookups [rotkehlchen/globaldb/schema.py:130]().

```sql
CREATE TABLE assets (
    identifier TEXT PRIMARY KEY NOT NULL COLLATE NOCASE,
    name TEXT,
    type CHAR(1) NOT NULL DEFAULT('A') REFERENCES asset_types(type)
);
```
**Sources:** [rotkehlchen/globaldb/schema.py:126-132]()

#### `common_asset_details` Table
Contains oracle mappings (Coingecko, Cryptocompare) and historical links for crypto-assets [rotkehlchen/globaldb/schema.py:109-121]().

```sql
CREATE TABLE common_asset_details(
    identifier TEXT PRIMARY KEY NOT NULL COLLATE NOCASE,
    symbol TEXT,
    coingecko TEXT,
    cryptocompare TEXT,
    forked TEXT,
    started INTEGER,
    swapped_for TEXT,
    FOREIGN KEY(forked) REFERENCES assets(identifier) ON UPDATE CASCADE ON DELETE SET NULL,
    FOREIGN KEY(identifier) REFERENCES assets(identifier) ON UPDATE CASCADE ON DELETE CASCADE,
    FOREIGN KEY(swapped_for) REFERENCES assets(identifier) ON UPDATE CASCADE ON DELETE SET NULL
);
```
**Sources:** [rotkehlchen/globaldb/schema.py:106-119]()

#### `evm_tokens` Table
Stores contract-specific data for tokens on EVM chains. The `protocol` field allows grouping (e.g., `curve`, `uniswap-v2`) [rotkehlchen/globaldb/schema.py:151-160]().

```sql
CREATE TABLE evm_tokens (
    identifier TEXT PRIMARY KEY NOT NULL COLLATE NOCASE,
    token_kind CHAR(1) NOT NULL DEFAULT('A') REFERENCES token_kinds(token_kind),
    chain INTEGER NOT NULL,
    address VARCHAR[42] NOT NULL,
    decimals INTEGER,
    protocol TEXT,
    FOREIGN KEY(identifier) REFERENCES assets(identifier) ON UPDATE CASCADE ON DELETE CASCADE
);
```
**Sources:** [rotkehlchen/globaldb/schema.py:149-159]()

### Underlying Tokens
For DeFi assets like LP tokens, the `underlying_tokens_list` table maps the composition and weights of the component assets [rotkehlchen/globaldb/schema.py:1-10]().

```sql
CREATE TABLE underlying_tokens_list (
    identifier TEXT NOT NULL,
    weight TEXT NOT NULL,
    parent_token_entry TEXT NOT NULL,
    FOREIGN KEY(parent_token_entry) REFERENCES evm_tokens(identifier) ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY(identifier) REFERENCES evm_tokens(identifier) ON UPDATE CASCADE ON DELETE CASCADE,
    PRIMARY KEY(identifier, parent_token_entry)
);
```
**Sources:** [rotkehlchen/globaldb/schema.py:1-11]()

## Asset Resolution and Identity
Assets are identified by a unique string. The `AssetResolver` uses `GlobalDBHandler` to fetch this data if not in the in-memory cache [rotkehlchen/globaldb/handler.py:597-681]().

| Asset Category | Identifier Example |
| :--- | :--- |
| Fiat | `USD`, `EUR` |
| Crypto (Native) | `BTC`, `ETH` |
| EVM Token | `eip155:1/erc20:0x6B175474E89094C44Da98b954EedeAC495271d0F` |
| Solana Token | `solana:EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v` |

**Sources:** [rotkehlchen/globaldb/handler.py:597-681](), [rotkehlchen/globaldb/upgrades/v2_v3.py:22-114]()

## Price History System
The `price_history` table caches historical prices from various oracles [rotkehlchen/globaldb/schema.py:211-217]().

```sql
CREATE TABLE price_history (
    from_asset TEXT NOT NULL COLLATE NOCASE,
    to_asset TEXT NOT NULL COLLATE NOCASE,
    source_type CHAR(1) NOT NULL REFERENCES price_history_source_types(type),
    timestamp INTEGER NOT NULL,
    price TEXT NOT NULL,
    FOREIGN KEY(from_asset) REFERENCES assets(identifier) ON UPDATE CASCADE,
    FOREIGN KEY(to_asset) REFERENCES assets(identifier) ON UPDATE CASCADE,
    PRIMARY KEY(from_asset, to_asset, source_type, timestamp)
);
```
**Oracle Priority:** The system prioritizes manual price entries (`source_type = 'A'`) over automated oracle data [rotkehlchen/globaldb/handler.py:98-105]().

**Sources:** [rotkehlchen/globaldb/schema.py:211-241](), [rotkehlchen/globaldb/handler.py:1310-1369]()

## Location Asset Mappings
Exchanges often use non-standard symbols (e.g., Kraken's `XXBT` for `BTC`). The `location_asset_mappings` table provides the translation layer [rotkehlchen/globaldb/schema.py:271-279]().

```sql
CREATE TABLE location_asset_mappings (
    location CHAR(1),
    exchange_symbol TEXT NOT NULL,
    asset TEXT NOT NULL REFERENCES assets(identifier) ON UPDATE CASCADE,
    PRIMARY KEY(location, exchange_symbol)
);
```
**Sources:** [rotkehlchen/globaldb/schema.py:271-279](), [rotkehlchen/assets/converters.py:45-83]()

## Schema and Data Upgrades

Rotki handles two types of Global DB updates:

1.  **Schema Migrations:** Changes to table structures, managed by `maybe_upgrade_globaldb` [rotkehlchen/globaldb/upgrades/manager.py:34]().
2.  **Asset Updates:** Dynamic updates to the asset list (new tokens, spam detection), fetched from GitHub and applied via `AssetsUpdater` [rotkehlchen/globaldb/asset_updates/manager.py:24]().

### Breaking Versions
Certain schema versions are marked as "breaking" for asset updates (e.g., versions 8, 9, 12). If a breaking schema change occurs, asset updates must be synchronized to ensure data integrity [rotkehlchen/globaldb/utils.py:26-28]().

**Sources:** [rotkehlchen/globaldb/upgrades/manager.py:34-60](), [rotkehlchen/globaldb/asset_updates/manager.py:24-50](), [rotkehlchen/globaldb/utils.py:26-28]()

## Data Flow: Asset Update

```mermaid
sequenceDiagram
    participant GH as GitHub rotki/data
    participant RDU as RotkiDataUpdater
    participant GDB as GlobalDBHandler
    participant DB as global.db
    
    RDU->>GH: query_file(updates/location_asset_mappings/vX.json)
    GH-->>RDU: JSON Update Data
    RDU->>GDB: update_location_asset_mappings(updated_data)
    GDB->>DB: INSERT/DELETE location_asset_mappings
    GDB->>DB: UPDATE settings SET value=X WHERE name='location_asset_mappings_version'
```

**Sources:** [rotkehlchen/db/updates.py:76-150](), [rotkehlchen/db/constants.py:79-86]()

---

