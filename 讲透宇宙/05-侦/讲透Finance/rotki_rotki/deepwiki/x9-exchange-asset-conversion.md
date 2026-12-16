<!-- source: DeepWiki mcp.deepwiki.com · repo rotki/rotki · extra page Exchange Asset Conversion · fetched 2026-11-12 -->

# Exchange Asset Conversion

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
- [rotkehlchen/exchanges/binance.py](rotkehlchen/exchanges/binance.py)
- [rotkehlchen/exchanges/bitcoinde.py](rotkehlchen/exchanges/bitcoinde.py)
- [rotkehlchen/exchanges/bitfinex.py](rotkehlchen/exchanges/bitfinex.py)
- [rotkehlchen/exchanges/bitmex.py](rotkehlchen/exchanges/bitmex.py)
- [rotkehlchen/exchanges/bitpanda.py](rotkehlchen/exchanges/bitpanda.py)
- [rotkehlchen/exchanges/bitstamp.py](rotkehlchen/exchanges/bitstamp.py)
- [rotkehlchen/exchanges/bybit.py](rotkehlchen/exchanges/bybit.py)
- [rotkehlchen/exchanges/coinbase.py](rotkehlchen/exchanges/coinbase.py)
- [rotkehlchen/exchanges/exchange.py](rotkehlchen/exchanges/exchange.py)
- [rotkehlchen/exchanges/gemini.py](rotkehlchen/exchanges/gemini.py)
- [rotkehlchen/exchanges/iconomi.py](rotkehlchen/exchanges/iconomi.py)
- [rotkehlchen/exchanges/independentreserve.py](rotkehlchen/exchanges/independentreserve.py)
- [rotkehlchen/exchanges/kraken.py](rotkehlchen/exchanges/kraken.py)
- [rotkehlchen/exchanges/kucoin.py](rotkehlchen/exchanges/kucoin.py)
- [rotkehlchen/exchanges/manager.py](rotkehlchen/exchanges/manager.py)
- [rotkehlchen/exchanges/okx.py](rotkehlchen/exchanges/okx.py)
- [rotkehlchen/exchanges/poloniex.py](rotkehlchen/exchanges/poloniex.py)
- [rotkehlchen/exchanges/woo.py](rotkehlchen/exchanges/woo.py)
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
- [rotkehlchen/tests/api/test_exchanges.py](rotkehlchen/tests/api/test_exchanges.py)
- [rotkehlchen/tests/api/test_history.py](rotkehlchen/tests/api/test_history.py)
- [rotkehlchen/tests/api/test_icons.py](rotkehlchen/tests/api/test_icons.py)
- [rotkehlchen/tests/api/test_location_asset_mappings.py](rotkehlchen/tests/api/test_location_asset_mappings.py)
- [rotkehlchen/tests/api/test_misc.py](rotkehlchen/tests/api/test_misc.py)
- [rotkehlchen/tests/exchanges/test_binance.py](rotkehlchen/tests/exchanges/test_binance.py)
- [rotkehlchen/tests/exchanges/test_binance_us.py](rotkehlchen/tests/exchanges/test_binance_us.py)
- [rotkehlchen/tests/exchanges/test_bitcoinde.py](rotkehlchen/tests/exchanges/test_bitcoinde.py)
- [rotkehlchen/tests/exchanges/test_bitfinex.py](rotkehlchen/tests/exchanges/test_bitfinex.py)
- [rotkehlchen/tests/exchanges/test_bitmex.py](rotkehlchen/tests/exchanges/test_bitmex.py)
- [rotkehlchen/tests/exchanges/test_bitstamp.py](rotkehlchen/tests/exchanges/test_bitstamp.py)
- [rotkehlchen/tests/exchanges/test_bybit.py](rotkehlchen/tests/exchanges/test_bybit.py)
- [rotkehlchen/tests/exchanges/test_coinbase.py](rotkehlchen/tests/exchanges/test_coinbase.py)
- [rotkehlchen/tests/exchanges/test_gemini.py](rotkehlchen/tests/exchanges/test_gemini.py)
- [rotkehlchen/tests/exchanges/test_iconomi.py](rotkehlchen/tests/exchanges/test_iconomi.py)
- [rotkehlchen/tests/exchanges/test_independentreserve.py](rotkehlchen/tests/exchanges/test_independentreserve.py)
- [rotkehlchen/tests/exchanges/test_kraken.py](rotkehlchen/tests/exchanges/test_kraken.py)
- [rotkehlchen/tests/exchanges/test_kucoin.py](rotkehlchen/tests/exchanges/test_kucoin.py)
- [rotkehlchen/tests/exchanges/test_okx.py](rotkehlchen/tests/exchanges/test_okx.py)
- [rotkehlchen/tests/exchanges/test_poloniex.py](rotkehlchen/tests/exchanges/test_poloniex.py)
- [rotkehlchen/tests/exchanges/test_woo.py](rotkehlchen/tests/exchanges/test_woo.py)
- [rotkehlchen/tests/external_apis/test_coingecko.py](rotkehlchen/tests/external_apis/test_coingecko.py)
- [rotkehlchen/tests/external_apis/test_cryptocompare.py](rotkehlchen/tests/external_apis/test_cryptocompare.py)
- [rotkehlchen/tests/external_apis/test_defillama.py](rotkehlchen/tests/external_apis/test_defillama.py)
- [rotkehlchen/tests/fixtures/__init__.py](rotkehlchen/tests/fixtures/__init__.py)
- [rotkehlchen/tests/fixtures/assets.py](rotkehlchen/tests/fixtures/assets.py)
- [rotkehlchen/tests/fixtures/exchanges/kucoin.py](rotkehlchen/tests/fixtures/exchanges/kucoin.py)
- [rotkehlchen/tests/fixtures/globaldb.py](rotkehlchen/tests/fixtures/globaldb.py)
- [rotkehlchen/tests/pylint/conftest.py](rotkehlchen/tests/pylint/conftest.py)
- [rotkehlchen/tests/unit/accounting/test_exchanges.py](rotkehlchen/tests/unit/accounting/test_exchanges.py)
- [rotkehlchen/tests/unit/decoders/test_spam.py](rotkehlchen/tests/unit/decoders/test_spam.py)
- [rotkehlchen/tests/unit/globaldb/test_asset_updates.py](rotkehlchen/tests/unit/globaldb/test_asset_updates.py)
- [rotkehlchen/tests/unit/globaldb/test_globaldb.py](rotkehlchen/tests/unit/globaldb/test_globaldb.py)
- [rotkehlchen/tests/unit/globaldb/test_globaldb_consistency.py](rotkehlchen/tests/unit/globaldb/test_globaldb_consistency.py)
- [rotkehlchen/tests/unit/globaldb/test_upgrades.py](rotkehlchen/tests/unit/globaldb/test_upgrades.py)
- [rotkehlchen/tests/unit/test_assets.py](rotkehlchen/tests/unit/test_assets.py)
- [rotkehlchen/tests/unit/test_data_updates.py](rotkehlchen/tests/unit/test_data_updates.py)
- [rotkehlchen/tests/unit/test_defi_oracles.py](rotkehlchen/tests/unit/test_defi_oracles.py)
- [rotkehlchen/tests/unit/test_inquirer.py](rotkehlchen/tests/unit/test_inquirer.py)
- [rotkehlchen/tests/utils/constants.py](rotkehlchen/tests/utils/constants.py)
- [rotkehlchen/tests/utils/exchanges.py](rotkehlchen/tests/utils/exchanges.py)
- [rotkehlchen/tests/utils/globaldb.py](rotkehlchen/tests/utils/globaldb.py)
- [rotkehlchen/tests/utils/history.py](rotkehlchen/tests/utils/history.py)

</details>



## Purpose and Scope

This document describes the **Exchange Asset Conversion** system, which normalizes exchange-specific asset symbols into Rotki's canonical asset identifiers. Each centralized exchange uses its own naming conventions for assets (e.g., Kraken uses `XBT` for Bitcoin while most use `BTC`), and this system provides per-exchange conversion logic to map these symbols to unified `Asset` instances.

For information about the underlying asset representation classes, see [Asset Type Hierarchy](#3.1.1). For the general asset resolution mechanism, see [Asset Resolution and Caching](#3.1.2).

## System Overview

When Rotki queries balance or trade data from exchanges, the exchange API returns asset identifiers specific to that exchange. The conversion system provides a standardized interface to translate these exchange-specific symbols into Rotki's canonical asset identifiers stored in the global database.

### Conversion Flow

```mermaid
graph LR
    "ExchangeAPI"["Exchange API Response<br/>(e.g., 'XBT' from Kraken)"]
    "Converter"["Exchange Converter Function<br/>asset_from_kraken()"]
    "GlobalDB"["GlobalDBHandler<br/>location_asset_mappings table"]
    "Symbol"["symbol_to_asset_or_token()"]
    "Asset"["AssetWithOracles instance<br/>(canonical 'BTC')"]
    
    "ExchangeAPI" --> "Converter"
    "Converter" --> "GlobalDB"
    "GlobalDB" --> "Symbol"
    "Symbol" --> "Asset"
```

**Sources:** [rotkehlchen/assets/converters.py:1-220](), [rotkehlchen/globaldb/handler.py:150-170]()

### Key Components

| Component | Location | Purpose |
|-----------|----------|---------|
| Converter Functions | `rotkehlchen/assets/converters.py` | Per-exchange conversion logic |
| Location Mapping | `GlobalDBHandler.get_assetid_from_exchange_name()` | Database query for mappings |
| Location Enum | `rotkehlchen.types.Location` | Exchange identifier constants |
| Symbol Resolution | `rotkehlchen/assets/utils.py` | Final asset instantiation |

**Sources:** [rotkehlchen/assets/converters.py:1-220](), [rotkehlchen/globaldb/handler.py:82-86]()

## Converter Function Architecture

Each exchange has a dedicated converter function following a consistent pattern. All functions:
- Accept an exchange-specific symbol string.
- Return an `AssetWithOracles` instance.
- Raise `DeserializationError` if the input is not a string [rotkehlchen/assets/converters.py:54-55]().
- Raise `UnknownAsset` if the asset cannot be resolved [rotkehlchen/assets/converters.py:52]().
- Raise `UnsupportedAsset` if the asset is explicitly unsupported.

### Exchange Converter Functions

```mermaid
graph TB
    subgraph "Converter_Function_Pattern"
        "Input"["Exchange Symbol<br/>(str)"]
        "Validate"["Type Validation"]
        "Special"["Special Case Handling<br/>(optional)"]
        "Query"["GlobalDBHandler.get_assetid_from_exchange_name()"]
        "Resolve"["symbol_to_asset_or_token()"]
        "Output"["AssetWithOracles"]
        
        "Input" --> "Validate"
        "Validate" --> "Special"
        "Special" --> "Query"
        "Query" --> "Resolve"
        "Resolve" --> "Output"
    end
    
    subgraph "Entity_Space"
        "Kraken"["asset_from_kraken()<br/>rotkehlchen/assets/converters.py:49"]
        "Binance"["asset_from_binance()<br/>rotkehlchen/assets/converters.py:171"]
        "Coinbase"["asset_from_coinbase()<br/>rotkehlchen/assets/converters.py:189"]
    end
```

**Sources:** [rotkehlchen/assets/converters.py:49-217]()

### Example: Kraken Converter

The Kraken converter strips staking suffixes and handles legacy naming conventions before querying the database.

```python
def asset_from_kraken(kraken_name: str) -> AssetWithOracles:
    # 1. Validate input type
    if not isinstance(kraken_name, str):
        raise DeserializationError(f'Got non-string type {type(kraken_name)} for kraken asset')
    
    # 2. Handle special suffixes (.S, .M, .P, .F, .B for staked/allocated assets)
    if kraken_name.endswith(('.S', '.M', '.P', '.F', '.B')):
        kraken_name = kraken_name[:-2]
        if kraken_name != 'ETH2':
            while kraken_name[-1].isdigit():  # get rid of bonded number days assets
                kraken_name = kraken_name[:-1]

    # 3. Map known legacy/special cases
    if kraken_name == 'SETH':
        name = 'ETH2'
    elif kraken_name == 'XBT':
        name = 'BTC'
    elif kraken_name == 'XDG':
        name = 'DOGE'
    else:
        # 4. Query database mapping
        name = GlobalDBHandler.get_assetid_from_exchange_name(
            exchange=Location.KRAKEN,
            symbol=kraken_name,
            default=kraken_name,
        )
    
    # 5. Resolve to full asset instance
    return symbol_to_asset_or_token(name)
```

**Sources:** [rotkehlchen/assets/converters.py:49-87]()

## Location Asset Mapping Database

The `location_asset_mappings` table in the global database stores exchange-specific symbol mappings. This allows new mappings to be added via database updates without requiring code changes for every new asset listing.

### Database Schema

The `global.db` schema includes tables for asset metadata and mappings.

```mermaid
erDiagram
    "LOCATION_ASSET_MAPPINGS" {
        string exchange_symbol
        string location
        string local_id
    }
    "ASSETS" {
        string identifier PK
        string name
        string type
    }
    "COMMON_ASSET_DETAILS" {
        string identifier PK
        string symbol
        string coingecko
        string cryptocompare
    }
    "LOCATION_ASSET_MAPPINGS" ||--|| "ASSETS" : "maps to"
    "ASSETS" ||--|| "COMMON_ASSET_DETAILS" : "has metadata"
```

**Sources:** [rotkehlchen/data/global.db:22-37](), [rotkehlchen/globaldb/handler.py:89-106]()

### Query Interface

The `GlobalDBHandler.get_assetid_from_exchange_name()` method is the primary entry point for looking up these mappings.

```python
# Usage in converters.py
name = GlobalDBHandler.get_assetid_from_exchange_name(
    exchange=Location.POLONIEX,
    symbol=poloniex_name,
    default=poloniex_name,
)
```

**Sources:** [rotkehlchen/assets/converters.py:98-102]()

## Special Case Handling

Converter functions implement logic for asset migrations, forks, and exchange-specific formatting.

### Asset Renaming

Binance often renames assets following forks or mainnet swaps. The `RENAMED_BINANCE_ASSETS` mapping handles these legacy symbols.

```python
RENAMED_BINANCE_ASSETS = {
    'BCC': 'BCH',  # The old BCC in binance forked into BCHABC and BCHSV
    'HSR': 'HC',   # HCash (HSR) got swapped for Hyperchash (HC)
    'RPX': 'PHX',  # Red pulse got swapped for Phoenix
}
```

**Sources:** [rotkehlchen/assets/converters.py:36-46]()

### Staked Asset Variants

Kraken appends suffixes to represent staked or allocated assets. Rotki strips these to map back to the underlying asset (except for `ETH2`).

| Suffix | Meaning | Example |
|--------|---------|---------|
| `.S` | Staked | `ETH.S` → `ETH` |
| `.M` | Allocated | `DOT.M` → `DOT` |
| `.P` | Parachain | `DOT.P` → `DOT` |
| `.F` | Flexible | `MATIC.F` → `MATIC` |
| `.B` | Bonded | `ATOM.B` → `ATOM` |

**Sources:** [rotkehlchen/assets/converters.py:57-65]()

### Time-Dependent Mappings

Coinbase's DAI/SAI transition requires checking the transaction timestamp to determine which version of DAI is being referenced.

```python
def asset_from_coinbase(cb_name: str, time: Timestamp | None = None) -> AssetWithOracles:
    if cb_name == 'MCDAI':
        return A_DAI.resolve_to_asset_with_oracles()
    if cb_name == 'DAI':
        # Logic to distinguish between SAI (old) and DAI (new) based on COINBASE_DAI_UPGRADE_END_TS
        # ...
```

**Sources:** [rotkehlchen/assets/converters.py:189-202]()

### Case Normalization

Bitstamp returns symbols in lowercase via their API, but Rotki's internal database uses uppercase identifiers.

```python
def asset_from_bitstamp(bitstamp_name: str) -> AssetWithOracles:
    # bitstamp assets are read as lowercase from the exchange
    return symbol_to_asset_or_token(GlobalDBHandler.get_assetid_from_exchange_name(
        exchange=Location.BITSTAMP,
        symbol=bitstamp_name.upper(),
        default=bitstamp_name,
    ))
```

**Sources:** [rotkehlchen/assets/converters.py:123-136]()

### Test Asset Filtering

Bitfinex includes test assets in their currency maps which must be identified to prevent erroneous balance tracking.

```python
BITFINEX_EXCHANGE_TEST_ASSETS = (
    'AAA',
    'BBB',
    'TESTBTC',
    # ...
)
```

**Sources:** [rotkehlchen/assets/converters.py:21-34]()

## Integration with Asset Resolution

The conversion process is the first step in the data acquisition pipeline for exchanges. Once a symbol is converted to a canonical identifier, it is passed to the `AssetResolver` to retrieve the full `Asset` object.

```mermaid
graph TB
    "ExchangeCode"["Exchange Integration<br/>rotkehlchen/exchanges/kraken.py"]
    "ConverterCall"["asset_from_kraken('XBT')"]
    "Resolver"["AssetResolver.check_existence()"]
    "LRUCache"["LRU Cache<br/>(Asset instances)"]
    "GlobalDB"["Global Database Query"]
    "FinalAsset"["CryptoAsset('BTC')"]

    "ExchangeCode" --> "ConverterCall"
    "ConverterCall" --> "Resolver"
    "Resolver" --> "LRUCache"
    "LRUCache" -- "Miss" --> "GlobalDB"
    "GlobalDB" --> "FinalAsset"
    "LRUCache" -- "Hit" --> "FinalAsset"
```

**Sources:** [rotkehlchen/assets/asset.py:158-160](), [rotkehlchen/assets/resolver.py:10-20](), [rotkehlchen/exchanges/kraken.py:19]()

## Error Handling

The conversion system uses specific exception types to signal different failure modes:

| Exception | Meaning |
|-----------|---------|
| `DeserializationError` | The input symbol is not a string or is in an invalid format. |
| `UnknownAsset` | The symbol could not be found in the global database or special case maps. |
| `UnsupportedAsset` | The asset is recognized but cannot be tracked (e.g., specific test assets). |

**Sources:** [rotkehlchen/assets/converters.py:50-53](), [rotkehlchen/assets/asset.py:22]()

## Adding New Exchange Support

To add support for a new exchange, a developer must:

1.  **Define the Converter**: Implement a function in `rotkehlchen/assets/converters.py` following the standard pattern.
2.  **Add Location**: Ensure the exchange is defined in `rotkehlchen.types.Location`.
3.  **Update Global DB**: Add initial mappings to `location_asset_mappings` in the global database initialization scripts.
4.  **Register Mapping**: Add the new converter to the `LOCATION_TO_ASSET_MAPPING` registry (used by `ExchangeManager`).

**Sources:** [rotkehlchen/assets/converters.py:1-220](), [rotkehlchen/globaldb/handler.py:56-58]()

---

