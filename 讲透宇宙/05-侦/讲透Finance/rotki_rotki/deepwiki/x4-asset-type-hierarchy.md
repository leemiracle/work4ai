<!-- source: DeepWiki mcp.deepwiki.com · repo rotki/rotki · extra page Asset Type Hierarchy · fetched 2026-11-12 -->

# Asset Type Hierarchy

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



## Purpose and Scope

This document describes Rotki's asset class hierarchy, which provides a type-safe, progressively-enhanced representation of financial assets. The hierarchy uses inheritance to layer additional attributes onto a base identifier, ensuring that all asset types share common functionality while specialized types expose domain-specific fields.

For information about how these asset classes are resolved from identifiers, see [Asset Resolution and Caching](3.1.2). For exchange-specific asset symbol conversion, see [Exchange Asset Conversion](3.1.3).

---

## Class Hierarchy Overview

The asset system uses a progressive enhancement pattern where each inheritance level adds specific attributes while maintaining backward compatibility through shared base functionality.

### Asset Type Inheritance Chain

```mermaid
graph TB
    Asset["Asset<br/>identifier: str"]
    AssetWithNameAndType["AssetWithNameAndType<br/>+ asset_type: AssetType<br/>+ name: str"]
    AssetWithSymbol["AssetWithSymbol<br/>+ symbol: str"]
    AssetWithOracles["AssetWithOracles<br/>+ cryptocompare: str | None<br/>+ coingecko: str | None"]
    
    CryptoAsset["CryptoAsset<br/>+ started: Timestamp | None<br/>+ forked: CryptoAsset | None<br/>+ swapped_for: CryptoAsset | None"]
    FiatAsset["FiatAsset"]
    CustomAsset["CustomAsset<br/>+ custom_asset_type: str<br/>+ notes: str | None"]
    
    EvmToken["EvmToken<br/>+ evm_address: ChecksumEvmAddress<br/>+ chain_id: ChainID<br/>+ token_kind: TokenKind<br/>+ decimals: int | None<br/>+ protocol: str | None<br/>+ underlying_tokens: list"]
    SolanaToken["SolanaToken<br/>+ mint_address: SolanaAddress<br/>+ token_kind: TokenKind<br/>+ decimals: int | None<br/>+ protocol: str | None"]
    HyperliquidToken["HyperliquidToken<br/>+ address: HyperliquidTokenAddress<br/>+ decimals: int | None"]
    
    Nft["Nft<br/>ERC721-specific"]
    
    Asset --> AssetWithNameAndType
    AssetWithNameAndType --> AssetWithSymbol
    AssetWithNameAndType --> CustomAsset
    AssetWithSymbol --> AssetWithOracles
    AssetWithOracles --> FiatAsset
    AssetWithOracles --> CryptoAsset
    CryptoAsset --> EvmToken
    CryptoAsset --> SolanaToken
    CryptoAsset --> HyperliquidToken
    EvmToken --> Nft
```

**Sources:** [rotkehlchen/assets/asset.py:107-900]()

---

## Base Asset Class

The `Asset` class is the foundation of the hierarchy, providing only an identifier string and basic utility methods. All asset instances are immutable (frozen dataclasses) to ensure thread safety and enable caching.

### Core Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `identifier` | `str` | Unique canonical identifier (e.g., "BTC", "eip155:1/erc20:0x...") |

### Key Methods

| Method | Purpose |
|--------|---------|
| `check_existence()` | Validates asset exists in database, normalizes identifier |
| `resolve()` | Returns fully-resolved asset subclass instance |
| `is_nft()` | Checks if identifier starts with `_nft_` directive |
| `is_fiat()` | Checks if asset type is `AssetType.FIAT` |
| `is_evm_token()` | Checks if asset type is `AssetType.EVM_TOKEN` |
| `is_solana_token()` | Checks if asset type is `AssetType.SOLANA_TOKEN` |
| `is_crypto()` | Checks if asset is not fiat or custom |

### Equality and Hashing

Assets use identifier-based equality and hashing, enabling them to be used as dictionary keys and compared with strings. The comparison is case-sensitive at the object level to ensure normalization happens at boundaries.

```python
btc_asset = Asset('BTC')
btc_asset == 'BTC'  # True
mapping[btc_asset] == 100
mapping['BTC'] == 100 # True
```

**Sources:** [rotkehlchen/assets/asset.py:107-249](), [rotkehlchen/tests/unit/test_assets.py:123-166]()

---

## AssetWithNameAndType Layer

This abstract base class adds human-readable identification and type classification. It is the minimum required interface for assets stored in the global database.

### Added Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `asset_type` | `AssetType` | Enumeration classifying the asset (see Asset Types section) |
| `name` | `str` | Full display name (e.g., "Bitcoin", "Ethereum") |

### String Representation

The `__repr__` method includes both identifier and name for debugging: `<Asset identifier:BTC name:Bitcoin symbol:BTC>`

**Sources:** [rotkehlchen/assets/asset.py:251-274]()

---

## AssetWithSymbol Layer

Adds a trading symbol, which may differ from the identifier. For example, Wrapped Ether has identifier `eip155:1/erc20:0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2` but symbol `WETH`.

### Added Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `symbol` | `str` | Trading symbol used on exchanges (e.g., "BTC", "WETH") |

**Sources:** [rotkehlchen/assets/asset.py:276-284]()

---

## AssetWithOracles Layer

This layer adds price oracle integration, storing the asset's identifiers in external price data sources. A value of `None` means "use the symbol", while `""` means "not supported by this oracle".

### Added Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `cryptocompare` | `str \| None` | Cryptocompare symbol mapping (None = use symbol, "" = unsupported) |
| `coingecko` | `str \| None` | Coingecko ID mapping (None = use symbol, "" = unsupported) |

### Oracle Query Methods

| Method | Purpose | May Raise |
|--------|---------|-----------|
| `to_cryptocompare()` | Returns Cryptocompare query symbol (uppercased) | `UnsupportedAsset` if `cryptocompare == ""` |
| `to_coingecko()` | Returns Coingecko ID | `UnsupportedAsset` if `coingecko == ""` |
| `has_coingecko()` | Checks if Coingecko support exists | N/A |

### Special Cases

Cryptocompare requires specific mappings where identifiers are translated to supported symbols. These are handled by `CRYPTOCOMPARE_SPECIAL_CASES_MAPPING`.

**Sources:** [rotkehlchen/assets/asset.py:286-324](), [rotkehlchen/externalapis/cryptocompare.py:82-165]()

---

## Concrete Asset Types

### FiatAsset

Represents traditional currencies (USD, EUR, GBP, etc.). No additional fields beyond `AssetWithOracles`.

**Initialization Pattern:**
```python
FiatAsset.initialize(
    identifier='USD',
    name='United States Dollar',
    symbol='$',
    coingecko='usd',
    cryptocompare=None,  # Uses symbol
)
```

**Sources:** [rotkehlchen/assets/asset.py:326-362]()

---

### CryptoAsset

Base class for all cryptocurrency assets, adding lifecycle and relationship tracking.

### Added Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `started` | `Timestamp \| None` | Unix timestamp of asset launch |
| `forked` | `CryptoAsset \| None` | Parent asset if this was a hard fork |
| `swapped_for` | `CryptoAsset \| None` | Successor asset if this was deprecated via token swap |

### Use Cases

- **Fork tracking:** Bitcoin Cash (`forked = Bitcoin`)
- **Token swaps:** SAI → DAI migration
- **Launch dates:** Filter historical queries to post-launch periods

**Sources:** [rotkehlchen/assets/asset.py:364-434]()

---

### EvmToken

Represents tokens on EVM-compatible blockchains (Ethereum, Polygon, Arbitrum, etc.).

### Added Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `evm_address` | `ChecksumEvmAddress` | Checksummed contract address |
| `chain_id` | `ChainID` | EIP-155 chain identifier (1=Ethereum, 137=Polygon, etc.) |
| `token_kind` | `TokenKind` | Token standard (ERC20, ERC721, ERC1155) |
| `decimals` | `int \| None` | Decimal precision (default 18 if None) |
| `protocol` | `str \| None` | Associated DeFi protocol (e.g., "aave-v3", "uniswap-v3") |
| `underlying_tokens` | `list[UnderlyingToken]` | Composition for LP tokens, wrapped tokens, etc. |

### Identifier Format

EVM tokens use CAIP-19 identifiers: `eip155:{chain_id}/{token_kind}:{address}[#{collectible_id}]`

Example: `eip155:1/erc20:0x6B175474E89094C44Da98b954EedeAC495271d0F` (DAI on Ethereum)

### Underlying Tokens

Pool tokens track their composition via `UnderlyingToken` structures:

```python
class UnderlyingToken(NamedTuple):
    address: ChecksumEvmAddress
    token_kind: EVM_TOKEN_KINDS_TYPE
    weight: FVal  # Floating percentage from 0 to 1
```

**Sources:** [rotkehlchen/assets/asset.py:523-644](), [rotkehlchen/assets/asset.py:48-79]()

---

### Nft

Special subclass of `EvmToken` for ERC721 tokens. Uses the `_nft_` directive prefix for identifiers.

### Recognition

The base `Asset.is_nft()` method checks for the `NFT_DIRECTIVE` prefix (`_nft_`).

**Sources:** [rotkehlchen/assets/asset.py:646-707](), [rotkehlchen/constants/misc.py:38]()

---

### SolanaToken

Represents SPL tokens on the Solana blockchain.

### Added Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `mint_address` | `SolanaAddress` | SPL token mint address |
| `token_kind` | `TokenKind` | Token standard (SPL, SPL2022) |
| `decimals` | `int \| None` | Decimal precision |
| `protocol` | `str \| None` | Associated DeFi protocol |

**Sources:** [rotkehlchen/assets/asset.py:709-799]()

---

### HyperliquidToken

Represents tokens on the Hyperliquid L1.

### Added Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `address` | `HyperliquidTokenAddress` | Internal Hyperliquid address |
| `decimals` | `int \| None` | Decimal precision |

**Sources:** [rotkehlchen/assets/asset.py:801-859]()

---

### CustomAsset

User-defined assets that don't fit standard categories. Stored in the user's encrypted database.

### Added Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `custom_asset_type` | `str` | User-defined type classification |
| `notes` | `str \| None` | Freeform notes |

**Sources:** [rotkehlchen/assets/asset.py:436-491]()

---

## Asset Types Enumeration

The `AssetType` enum classifies all assets in the system.

```mermaid
graph LR
    AssetType["AssetType Enum"]
    
    AssetType --> FIAT["FIAT ('F')"]
    AssetType --> OWN_CHAIN["OWN_CHAIN ('A')"]
    AssetType --> EVM_TOKEN["EVM_TOKEN ('E')"]
    AssetType --> SOLANA_TOKEN["SOLANA_TOKEN ('S')"]
    AssetType --> HYPERLIQUID_TOKEN["HYPERLIQUID_TOKEN ('H')"]
    AssetType --> CUSTOM_ASSET["CUSTOM_ASSET ('C')"]
```

### Type Checking Constants

- `NON_CRYPTO_ASSETS`: `{AssetType.FIAT, AssetType.CUSTOM_ASSET}`
- `ASSETS_WITH_NO_CRYPTO_ORACLES`: `{AssetType.CUSTOM_ASSET}`

**Sources:** [rotkehlchen/assets/types.py:16-43](), [rotkehlchen/assets/asset.py:36]()

---

## Resolution and Type Checking

The `AssetResolver` singleton provides a caching layer for resolving identifiers into concrete class instances.

### Asset Mapping to Database

| Entity | Code Symbol | Database Table |
|---|---|---|
| Base Asset | `Asset` | `assets` |
| EVM Token | `EvmToken` | `evm_tokens` |
| Solana Token | `SolanaToken` | `solana_tokens` |
| Hyperliquid Token | `HyperliquidToken` | `hyperliquid_tokens` |
| Common Details | `AssetWithOracles` | `common_asset_details` |

### Data Flow for Resolution

```mermaid
sequenceDiagram
    participant App as "Code Entity"
    participant R as "AssetResolver"
    participant C as "LRU Cache"
    participant DB as "GlobalDBHandler"

    App->>R: resolve(identifier)
    R->>C: get(identifier)
    alt Cache Hit
        C-->>R: Asset Instance
    else Cache Miss
        R->>DB: query_asset_data(identifier)
        DB-->>R: DB Row Data
        R->>R: instantiate specialized class
        R->>C: add(identifier, instance)
    end
    R-->>App: Specialized Asset Instance
```

**Sources:** [rotkehlchen/assets/resolver.py:32-178](), [rotkehlchen/globaldb/handler.py:89-106]()

---

## Initialization Patterns

Asset classes use a two-phase initialization pattern to handle both direct construction and lazy loading:

### Direct Field Initialization

When `direct_field_initialization=True`, the `__post_init__` hook is skipped, allowing fields to be set manually via `_set_attributes()`. This is used during database deserialization.

```python
asset = EvmToken(identifier='eip155:1/erc20:0x...', direct_field_initialization=True)
asset._set_attributes(
    asset_type=AssetType.EVM_TOKEN,
    name='Example Token',
    symbol='EXT',
    evm_address='0x...',
    chain_id=ChainID.ETHEREUM,
    token_kind=TokenKind.ERC20,
    decimals=18,
)
```

### Lazy Loading

When `direct_field_initialization=False` (default), the `__post_init__` hook queries the `AssetResolver` to populate all fields from the database.

```python
# Triggers database lookup and field population
token = EvmToken('eip155:1/erc20:0x6B175474E89094C44Da98b954EedeAC495271d0F')
```

**Sources:** [rotkehlchen/assets/asset.py:117-122](), [rotkehlchen/assets/asset.py:532-549]()

---

