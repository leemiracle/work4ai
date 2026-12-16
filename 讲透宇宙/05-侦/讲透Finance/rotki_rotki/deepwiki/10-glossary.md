<!-- source: DeepWiki mcp.deepwiki.com · repo rotki/rotki · page 10 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [_typos.toml](_typos.toml)
- [colibri/Cargo.toml](colibri/Cargo.toml)
- [colibri/src/api.rs](colibri/src/api.rs)
- [colibri/src/api/assets.rs](colibri/src/api/assets.rs)
- [colibri/src/api/database.rs](colibri/src/api/database.rs)
- [colibri/src/api/globaldb_endpoints/assets_collections.rs](colibri/src/api/globaldb_endpoints/assets_collections.rs)
- [colibri/src/api/globaldb_endpoints/mod.rs](colibri/src/api/globaldb_endpoints/mod.rs)
- [colibri/src/api/icons.rs](colibri/src/api/icons.rs)
- [colibri/src/api/prices.rs](colibri/src/api/prices.rs)
- [colibri/src/api/schemas/assets.rs](colibri/src/api/schemas/assets.rs)
- [colibri/src/api/schemas/mod.rs](colibri/src/api/schemas/mod.rs)
- [colibri/src/api/schemas/prices.rs](colibri/src/api/schemas/prices.rs)
- [colibri/src/args.rs](colibri/src/args.rs)
- [colibri/src/blockchain/mod.rs](colibri/src/blockchain/mod.rs)
- [colibri/src/blockchain/node_inquirer.rs](colibri/src/blockchain/node_inquirer.rs)
- [colibri/src/blockchain/types.rs](colibri/src/blockchain/types.rs)
- [colibri/src/blockchain/utils.rs](colibri/src/blockchain/utils.rs)
- [colibri/src/coingecko.rs](colibri/src/coingecko.rs)
- [colibri/src/database/mod.rs](colibri/src/database/mod.rs)
- [colibri/src/database/sql_utils.rs](colibri/src/database/sql_utils.rs)
- [colibri/src/database/user_db.rs](colibri/src/database/user_db.rs)
- [colibri/src/globaldb/assets.rs](colibri/src/globaldb/assets.rs)
- [colibri/src/globaldb/handler.rs](colibri/src/globaldb/handler.rs)
- [colibri/src/globaldb/mod.rs](colibri/src/globaldb/mod.rs)
- [colibri/src/icons.rs](colibri/src/icons.rs)
- [colibri/src/main.rs](colibri/src/main.rs)
- [colibri/src/session.rs](colibri/src/session.rs)
- [colibri/src/types.rs](colibri/src/types.rs)
- [crates/starling-core/src/config.rs](crates/starling-core/src/config.rs)
- [crates/starling-core/src/control/controller.rs](crates/starling-core/src/control/controller.rs)
- [crates/starling-core/src/control/mod.rs](crates/starling-core/src/control/mod.rs)
- [crates/starling-core/src/control/protocol.rs](crates/starling-core/src/control/protocol.rs)
- [crates/starling-core/src/error.rs](crates/starling-core/src/error.rs)
- [crates/starling-core/src/lib.rs](crates/starling-core/src/lib.rs)
- [crates/starling-core/src/lifecycle.rs](crates/starling-core/src/lifecycle.rs)
- [crates/starling-core/src/process.rs](crates/starling-core/src/process.rs)
- [crates/starling-core/tests/posix_lifecycle.rs](crates/starling-core/tests/posix_lifecycle.rs)
- [crates/starling-proxy/src/control.rs](crates/starling-proxy/src/control.rs)
- [crates/starling-proxy/src/lib.rs](crates/starling-proxy/src/lib.rs)
- [crates/starling/src/app_config.rs](crates/starling/src/app_config.rs)
- [crates/starling/src/control/jsonrpc.rs](crates/starling/src/control/jsonrpc.rs)
- [crates/starling/src/control/uds.rs](crates/starling/src/control/uds.rs)
- [crates/starling/src/main.rs](crates/starling/src/main.rs)
- [crates/starling/src/privsep.rs](crates/starling/src/privsep.rs)
- [docs/api.rst](docs/api.rst)
- [docs/changelog.rst](docs/changelog.rst)
- [frontend/app/scripts/get-protocols.ts](frontend/app/scripts/get-protocols.ts)
- [frontend/app/src/locales/cn.json](frontend/app/src/locales/cn.json)
- [frontend/app/src/locales/de.json](frontend/app/src/locales/de.json)
- [frontend/app/src/locales/en.json](frontend/app/src/locales/en.json)
- [frontend/app/src/locales/es.json](frontend/app/src/locales/es.json)
- [frontend/app/src/locales/fr.json](frontend/app/src/locales/fr.json)
- [frontend/app/src/locales/gr.json](frontend/app/src/locales/gr.json)
- [frontend/app/src/locales/ru.json](frontend/app/src/locales/ru.json)
- [frontend/app/src/modules/wallet/send/TradeRecipientAddress.vue](frontend/app/src/modules/wallet/send/TradeRecipientAddress.vue)
- [frontend/app/src/modules/wallet/send/use-trade-recipient-address.ts](frontend/app/src/modules/wallet/send/use-trade-recipient-address.ts)
- [frontend/app/src/plugins/rui/index.ts](frontend/app/src/plugins/rui/index.ts)
- [packaging/docker/README.md](packaging/docker/README.md)
- [rotkehlchen/accounting/constants.py](rotkehlchen/accounting/constants.py)
- [rotkehlchen/api/rest.py](rotkehlchen/api/rest.py)
- [rotkehlchen/api/server.py](rotkehlchen/api/server.py)
- [rotkehlchen/api/session_store.py](rotkehlchen/api/session_store.py)
- [rotkehlchen/api/session_token.py](rotkehlchen/api/session_token.py)
- [rotkehlchen/api/v1/resources.py](rotkehlchen/api/v1/resources.py)
- [rotkehlchen/api/v1/schemas.py](rotkehlchen/api/v1/schemas.py)
- [rotkehlchen/assets/asset.py](rotkehlchen/assets/asset.py)
- [rotkehlchen/assets/converters.py](rotkehlchen/assets/converters.py)
- [rotkehlchen/assets/resolver.py](rotkehlchen/assets/resolver.py)
- [rotkehlchen/assets/spam_assets.py](rotkehlchen/assets/spam_assets.py)
- [rotkehlchen/assets/utils.py](rotkehlchen/assets/utils.py)
- [rotkehlchen/chain/ethereum/constants.py](rotkehlchen/chain/ethereum/constants.py)
- [rotkehlchen/chain/ethereum/oracles/uniswap.py](rotkehlchen/chain/ethereum/oracles/uniswap.py)
- [rotkehlchen/chain/ethereum/types.py](rotkehlchen/chain/ethereum/types.py)
- [rotkehlchen/chain/evm/node_inquirer.py](rotkehlchen/chain/evm/node_inquirer.py)
- [rotkehlchen/chain/evm/transactions.py](rotkehlchen/chain/evm/transactions.py)
- [rotkehlchen/chain/manager.py](rotkehlchen/chain/manager.py)
- [rotkehlchen/constants/misc.py](rotkehlchen/constants/misc.py)
- [rotkehlchen/data/global.db](rotkehlchen/data/global.db)
- [rotkehlchen/data/globaldb_v2_v3_assets.sql](rotkehlchen/data/globaldb_v2_v3_assets.sql)
- [rotkehlchen/data_migrations/migrations/migration_3.py](rotkehlchen/data_migrations/migrations/migration_3.py)
- [rotkehlchen/db/constants.py](rotkehlchen/db/constants.py)
- [rotkehlchen/db/dbhandler.py](rotkehlchen/db/dbhandler.py)
- [rotkehlchen/db/evmtx.py](rotkehlchen/db/evmtx.py)
- [rotkehlchen/db/filtering.py](rotkehlchen/db/filtering.py)
- [rotkehlchen/db/history_events.py](rotkehlchen/db/history_events.py)
- [rotkehlchen/db/minimized_schema.py](rotkehlchen/db/minimized_schema.py)
- [rotkehlchen/db/schema.py](rotkehlchen/db/schema.py)
- [rotkehlchen/db/settings.py](rotkehlchen/db/settings.py)
- [rotkehlchen/db/updates.py](rotkehlchen/db/updates.py)
- [rotkehlchen/db/upgrade_manager.py](rotkehlchen/db/upgrade_manager.py)
- [rotkehlchen/db/upgrades/v52_v53.py](rotkehlchen/db/upgrades/v52_v53.py)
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
- [rotkehlchen/externalapis/blockscout.py](rotkehlchen/externalapis/blockscout.py)
- [rotkehlchen/externalapis/coingecko.py](rotkehlchen/externalapis/coingecko.py)
- [rotkehlchen/externalapis/cryptocompare.py](rotkehlchen/externalapis/cryptocompare.py)
- [rotkehlchen/externalapis/defillama.py](rotkehlchen/externalapis/defillama.py)
- [rotkehlchen/externalapis/etherscan.py](rotkehlchen/externalapis/etherscan.py)
- [rotkehlchen/externalapis/etherscan_like.py](rotkehlchen/externalapis/etherscan_like.py)
- [rotkehlchen/externalapis/routescan.py](rotkehlchen/externalapis/routescan.py)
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
- [rotkehlchen/history/events/structures/types.py](rotkehlchen/history/events/structures/types.py)
- [rotkehlchen/icons.py](rotkehlchen/icons.py)
- [rotkehlchen/inquirer.py](rotkehlchen/inquirer.py)
- [rotkehlchen/interfaces.py](rotkehlchen/interfaces.py)
- [rotkehlchen/mcp/auth.py](rotkehlchen/mcp/auth.py)
- [rotkehlchen/rotkehlchen.py](rotkehlchen/rotkehlchen.py)
- [rotkehlchen/serialization/deserialize.py](rotkehlchen/serialization/deserialize.py)
- [rotkehlchen/serialization/serialize.py](rotkehlchen/serialization/serialize.py)
- [rotkehlchen/tests/api/test_assets.py](rotkehlchen/tests/api/test_assets.py)
- [rotkehlchen/tests/api/test_assets_updates.py](rotkehlchen/tests/api/test_assets_updates.py)
- [rotkehlchen/tests/api/test_counterparty_asset_mappings.py](rotkehlchen/tests/api/test_counterparty_asset_mappings.py)
- [rotkehlchen/tests/api/test_current_assets_price.py](rotkehlchen/tests/api/test_current_assets_price.py)
- [rotkehlchen/tests/api/test_database.py](rotkehlchen/tests/api/test_database.py)
- [rotkehlchen/tests/api/test_ethereum_transactions.py](rotkehlchen/tests/api/test_ethereum_transactions.py)
- [rotkehlchen/tests/api/test_exchanges.py](rotkehlchen/tests/api/test_exchanges.py)
- [rotkehlchen/tests/api/test_history.py](rotkehlchen/tests/api/test_history.py)
- [rotkehlchen/tests/api/test_history_base_entry.py](rotkehlchen/tests/api/test_history_base_entry.py)
- [rotkehlchen/tests/api/test_icons.py](rotkehlchen/tests/api/test_icons.py)
- [rotkehlchen/tests/api/test_location_asset_mappings.py](rotkehlchen/tests/api/test_location_asset_mappings.py)
- [rotkehlchen/tests/api/test_misc.py](rotkehlchen/tests/api/test_misc.py)
- [rotkehlchen/tests/api/test_settings.py](rotkehlchen/tests/api/test_settings.py)
- [rotkehlchen/tests/api/test_user_authenticate.py](rotkehlchen/tests/api/test_user_authenticate.py)
- [rotkehlchen/tests/data/pnl_debug.json](rotkehlchen/tests/data/pnl_debug.json)
- [rotkehlchen/tests/db/test_db.py](rotkehlchen/tests/db/test_db.py)
- [rotkehlchen/tests/db/test_db_upgrades.py](rotkehlchen/tests/db/test_db_upgrades.py)
- [rotkehlchen/tests/db/test_history_events.py](rotkehlchen/tests/db/test_history_events.py)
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
- [rotkehlchen/tests/external_apis/test_blockscout.py](rotkehlchen/tests/external_apis/test_blockscout.py)
- [rotkehlchen/tests/external_apis/test_coingecko.py](rotkehlchen/tests/external_apis/test_coingecko.py)
- [rotkehlchen/tests/external_apis/test_cryptocompare.py](rotkehlchen/tests/external_apis/test_cryptocompare.py)
- [rotkehlchen/tests/external_apis/test_defillama.py](rotkehlchen/tests/external_apis/test_defillama.py)
- [rotkehlchen/tests/external_apis/test_etherscan.py](rotkehlchen/tests/external_apis/test_etherscan.py)
- [rotkehlchen/tests/external_apis/test_routescan.py](rotkehlchen/tests/external_apis/test_routescan.py)
- [rotkehlchen/tests/fixtures/__init__.py](rotkehlchen/tests/fixtures/__init__.py)
- [rotkehlchen/tests/fixtures/assets.py](rotkehlchen/tests/fixtures/assets.py)
- [rotkehlchen/tests/fixtures/exchanges/kucoin.py](rotkehlchen/tests/fixtures/exchanges/kucoin.py)
- [rotkehlchen/tests/fixtures/globaldb.py](rotkehlchen/tests/fixtures/globaldb.py)
- [rotkehlchen/tests/integration/test_transactions.py](rotkehlchen/tests/integration/test_transactions.py)
- [rotkehlchen/tests/mcp/test_auth.py](rotkehlchen/tests/mcp/test_auth.py)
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
- [rotkehlchen/tests/unit/test_ethereum_inquirer.py](rotkehlchen/tests/unit/test_ethereum_inquirer.py)
- [rotkehlchen/tests/unit/test_evm_transactions.py](rotkehlchen/tests/unit/test_evm_transactions.py)
- [rotkehlchen/tests/unit/test_inquirer.py](rotkehlchen/tests/unit/test_inquirer.py)
- [rotkehlchen/tests/unit/test_session_store.py](rotkehlchen/tests/unit/test_session_store.py)
- [rotkehlchen/tests/utils/constants.py](rotkehlchen/tests/utils/constants.py)
- [rotkehlchen/tests/utils/ethereum.py](rotkehlchen/tests/utils/ethereum.py)
- [rotkehlchen/tests/utils/exchanges.py](rotkehlchen/tests/utils/exchanges.py)
- [rotkehlchen/tests/utils/globaldb.py](rotkehlchen/tests/utils/globaldb.py)
- [rotkehlchen/tests/utils/history.py](rotkehlchen/tests/utils/history.py)
- [rotkehlchen/types.py](rotkehlchen/types.py)
- [rotkehlchen/utils/misc.py](rotkehlchen/utils/misc.py)

</details>



This page provides comprehensive definitions of key codebase-specific terms, domain concepts, and jargon encountered in the Rotki codebase. It is designed to help onboarding engineers rapidly understand core concepts and their underlying implementations. Each term includes references to relevant classes, functions, or files where the concept is implemented or important, enabling deep dives into the code. Diagrams illustrate natural language terms linked to code entities, as well as data flow of critical pieces.

---

## 1. Asset

**Definition:**  
An asset is a digital or fiat currency or token tracked by Rotki. Assets have unique identifiers and can belong to different types like fiat, cryptocurrency, NFTs, or tokens on specific chains.

**Key Implementations & Concepts:**  
- **Base class:** `Asset` (defined in `rotkehlchen/assets/asset.py`)  
- **Subclasses:**  
  - `FiatAsset` for fiat currencies (lines 70-120)  
  - `CryptoAsset` for main cryptocurrencies like BTC or ETH  
  - `EvmToken` for Ethereum-compatible tokens, identified by contract address (e.g., ERC20)  
  - `Nft` for non-fungible tokens with unique token IDs  
  - `SolanaToken` for tokens on the Solana blockchain  
- **Methods:**  
  - Asset equality and hashing enables `Asset` instances to be used in dicts/sets by identifier string (`rotkehlchen/assets/asset.py:111-160`)  
  - Factory/converter functions for assets exist in `rotkehlchen/assets/converters.py`

**Data Flow:**  
Assets are usually resolved from user input, exchange symbols, or blockchain data via the `AssetResolver` singleton ([rotkehlchen/assets/resolver.py:40-130]()). The resolver utilizes multiple caches and fallback lookups to convert symbols or addresses into `Asset` instances.

---

## 2. AssetResolver

**Definition:**  
A singleton class responsible for resolving asset identifiers (symbols, contract addresses) to full `Asset` objects with metadata.

**Key Implementation:**  
- Class name: `AssetResolver`  
- File: `rotkehlchen/assets/resolver.py`  
- Uses multi-tier caching for performance: in-memory, global DB, and packaged asset DB ([rotkehlchen/assets/resolver.py:30-120]())  
- Provides API for conversion of exchange-specific asset symbols into unified internal asset representation  
- Handles spam token detection and caching  

**Data Flow:**  
User input, blockchain queries, and exchange trades are mapped through `AssetResolver` to guarantee consistent asset handling everywhere.

---

## 3. Exchange

**Definition:**  
Centralized cryptocurrency exchanges supported by Rotki for balance and trade history integration.

**Key Concepts:**  
- An exchange integration provides automated querying for account balances, trade history, and deposits/withdrawals  
- Supported exchanges are enumerated in `rotkehlchen/exchanges/constants.py` as `SUPPORTED_EXCHANGES`  
- Abstract base class: `ExchangeInterface` defines common methods (found in `rotkehlchen/exchanges/exchange.py`)  
- `ExchangeManager` orchestrates exchanges for API calls and data aggregation  

**Relevant code:**  
- Exchange API clients implemented for each exchange under `rotkehlchen/exchanges/`  
- Balance and history queries occur asynchronously through ExchangeManager ([rotkehlchen/exchanges/manager.py:20-100]())  
- API key handling and rate-limiting implemented per exchange  

---

## 4. Blockchain Chain Manager

**Definition:**  
Rotki supports multiple blockchains (chains) including EVM-based chains, Bitcoin, Solana, and Substrate networks. Each supported chain has a manager responsible for handling its specific querying, account management, and transaction decoding.

**Key Classes:**  
- `BaseManager` abstract base in `chain/base/manager.py`  
- Chain-specific managers (e.g. `EthereumManager`, `BitcoinManager`, `SolanaManager`) in `rotkehlchen/chain/<chain_name>/manager.py`  
- Each chain manager uses node inquirer classes to query blockchain nodes or APIs (e.g., Etherscan, Blockscout)  

**Implementation Highlights:**  
- Chain managers aggregate balances, detect tokens, fetch transactions, and decode events  
- Node inquirers abstract RPC or API node querying ([rotkehlchen/chain/evm/node_inquirer.py])  
- ChainsAggregator unifies multiple chain managers for global balance and history ([rotkehlchen/chain/aggregator.py])  

---

## 5. Historical Price Oracle

**Definition:**  
Services or data sources used to fetch historical and current asset prices to evaluate portfolio values and generate tax reports.

**Key Classes and Files:**  
- `PriceHistorian` class (in `rotkehlchen/history/price.py`) manages price queries with caching and fallback  
- Oracles implemented include Cryptocompare, Coingecko, Defillama, and manual inputs ([rotkehlchen/externalapis/])  
- The oracle mechanism supports fallback chains and penalty-based rate limiting for reliability ([rotkehlchen/oracles/structures.py])  

**Data Flow:**  
When prices are requested, the system queries configured oracles in priority order, caches results, and applies special pricing logic for LP tokens, Curve pools, Yearn vaults, etc.

---

## 6. History Events

**Definition:**  
Normalized data records representing various account and blockchain activities such as trades, deposits, withdrawals, swaps, and rewards.

**Implementation Details:**  
- Stored in normalized database tables (`history_events` and related) for efficient querying  
- Support for multiple event types and subtypes ([rotkehlchen/history/events/structures/])  
- Decoding raw blockchain and exchange events into `HistoryEvent` subclasses  
- The `HistoryProcessingCoordinator` manages event processing pipelines ([rotkehlchen/history/processing.py])  

---

## 7. Tasks and TaskManager

**Definition:**  
Rotki utilizes asynchronous background tasks to fetch balances, update assets, query prices, and process blockchain events.

**Details:**  
- `TaskManager` class (defined in `rotkehlchen/tasks/manager.py`) implements a greenlet-based concurrency model  
- Supports periodic and on-demand tasks with cancellation support  
- TaskSupervisor manages task lifecycle, queue, and concurrency limits ([rotkehlchen/tasks/supervisor.py])  

---

## 8. GlobalDBHandler

**Definition:**  
Handler for the read-only global database that stores shared asset data, collections, price history, and location mappings.

**Technical Details:**  
- A singleton class managing the SQLite global DB connection ([rotkehlchen/globaldb/handler.py])  
- Provides optimized queries for all assets and asset collections  
- Updates the global DB from packaged data and GitHub updates using the AssetsUpdater ([rotkehlchen/globaldb/asset_updates/manager.py])  
- Supports multi-asset collections and multi-chain asset groupings  

---

## 9. Premium Features

**Definition:**  
Subscription-enabled features that provide capabilities like encrypted database sync, AI-powered queries, and advanced analytics.

**Components:**  
- `Premium` main class manages user subscription state ([rotkehlchen/premium/premium.py])  
- Devices and credentials management for sync across clients ([rotkehlchen/premium/sync.py])  
- Model Context Protocol (MCP) server exposes portfolio data to external AI assistants ([rotkehlchen/api/rest.py], MCP token auth)  
- Gating and capability checks based on subscription level  

---

## 10. Data Import System

**Definition:**  
Supports importing CSV or file exports from various third-party services such as Binance, Crypto.com, Nexo, and CoinTracking.

**Implementation:**  
- `CSVDataImporter` handles reading and parsing CSV files ([rotkehlchen/data_import/manager.py])  
- Converter functions transform imported data lines into internal events or balances  
- Supports multiple import source formats with detection and mapping  

---

## 11. Asset Collections

**Definition:**  
Logical groupings of assets that represent cross-chain variants or LP token sets.

**Use and Handling:**  
- Stored and queried from `asset_collections` and `multiasset_mappings` tables in global DB ([rotkehlchen/globaldb/handler.py:100-110]())  
- Used in cost basis calculations and price resolution to unify pricing of cross-chain tokens (e.g. WETH on multiple chains priced as ETH)  
- Asset collections facilitate consistent portfolio value aggregation  

---

## 12. Bridge Transactions

**Definition:**  
Transactions that transfer assets across blockchains or layers, e.g., cross-chain token transfers or bridge deposits/withdrawals.

**Implementation & Matching:**  
- Bridge transactions are detected and matched by specialized logic in `tasks.bridges` module ([rotkehlchen/tasks/bridges.py])  
- Events excluded from matching labeled to optimize performance  
- Matching uses asset collections and timestamps to identify counterpart events  
- Provides infrastructure to mark unmatched bridge events and flag them for manual review  

---

## 13. REST API Server

**Definition:**  
Provides HTTP JSON REST API endpoints for frontend interaction and integration.

**Details:**  
- Implemented on Flask, exposing `/api/1/` versioned endpoints ([rotkehlchen/api/rest.py])  
- Implements endpoints for assets, prices, exchanges, blockchain accounts, events, reports, and user management  
- Supports synchronous and asynchronous queries (returns task IDs)  
- Includes authentication, session management, and premium gating  
- WebSocket support for progress notifications

---

## 14. History Event Types and Subtypes

**Definition:**  
History events are categorized into types (e.g., trade, transfer, staking) and subtypes to capture specific semantics.

**Implementation:**  
- Defined as enums `HistoryEventType` and `HistoryEventSubType` in `rotkehlchen/history/events/structures/types.py`  
- Used extensively in filtering, UI display, and tax reporting  
- Events are normalized and linked for counterparties and conflicts  

---

## 15. NFT (Non-Fungible Tokens)

**Definition:**  
Special category of assets representing unique digital collectibles or tokens with distinct identifiers.

**Details:**  
- Class `Nft` extends base `Asset` but differs in that it includes token ID and contract address  
- NFT events tracked separately in history, with links to collections and metadata ([rotkehlchen/assets/asset.py], `NFT_DIRECTIVE` constant)  
- NFT management includes special UI and blockchain support for Solana and EVM chains  

---

## Diagrams

### Diagram 1: Natural Language to Code Entity Mapping - Asset Handling

```mermaid
graph TD
    NL_Asset["Natural Language: Asset"] -->|represented by| Asset_class[Asset Class (rotkehlchen/assets/asset.py)]
    Asset_class --> FiatAsset_class[FiatAsset]
    Asset_class --> CryptoAsset_class[CryptoAsset]
    Asset_class --> EvmToken_class[EvmToken]
    Asset_class --> Nft_class[Nft]
    Asset_class --> SolanaToken_class[SolanaToken]
    AssetResolver["AssetResolver Singleton (rotkehlchen/assets/resolver.py)"] -->|resolves identifiers to| Asset_class
    ExchangeSymbols["Exchange Symbols"] -->|lookup| AssetResolver
    BlockchainTokens["Blockchain Tokens (Contract Addresses)"] -->|lookup| AssetResolver
```
**Sources:** rotkehlchen/assets/asset.py, rotkehlchen/assets/resolver.py, rotkehlchen/assets/converters.py

---

### Diagram 2: Asset Price Query Flow and Oracle Resolution

```mermaid
graph LR
    UserRequest["User requests price"] --> PriceHistorian["PriceHistorian (rotkehlchen/history/price.py)"]
    PriceHistorian -->|query| OracleChain["Oracle Interface and Fallback Chain"]
    OracleChain --> CoingeckoAPI[Coingecko Oracle (rotkehlchen/externalapis/coingecko.py)]
    OracleChain --> CryptocompareAPI[Cryptocompare Oracle (rotkehlchen/externalapis/cryptocompare.py)]
    OracleChain --> DefillamaAPI[Defillama Oracle (rotkehlchen/externalapis/defillama.py)]
    OracleChain --> ManualOracle[Manual Price Oracle]
    PriceHistorian -->|cache| GlobalDB["GlobalDBHandler Price History (rotkehlchen/globaldb/handler.py)"]
    GlobalDB -->|returns cached price| PriceHistorian
    PriceHistorian -->|returns price| UserRequest
```
**Sources:** rotkehlchen/history/price.py, rotkehlchen/externalapis/coingecko.py, rotkehlchen/externalapis/cryptocompare.py, rotkehlchen/globaldb/handler.py

---

### Diagram 3: Frontend to Backend Communication via REST API

```mermaid
graph TB
    Frontend["Vue 3 + Electron Frontend"] -->|HTTP JSON API Calls| RestAPI["Rotki REST API (rotkehlchen/api/rest.py)"]
    RestAPI -->|calls services| AssetsService["AssetsService (rotkehlchen/api/services/assets.py)"]
    RestAPI --> ExchangesService["ExchangesService (rotkehlchen/api/services/exchanges.py)"]
    RestAPI --> BlockchainService["BlockchainAccountsService"]
    RestAPI --> HistoryService["HistoryService (rotkehlchen/api/services/history.py)"]
    TaskManager["TaskManager (rotkehlchen/tasks/manager.py)"] --> RestAPI
    TaskManager -->|asynchronous updates| Database["Encrypted User Database (rotkehlchen/db/)"]
```

**Sources:** rotkehlchen/api/rest.py, rotkehlchen/api/services/assets.py, rotkehlchen/tasks/manager.py, rotkehlchen/db/dbhandler.py

---

## Summary Table: Core Terms and Corresponding Files/Classes

| Term                     | Description                                         | Main Code Entities / Files                           |
|--------------------------|-----------------------------------------------------|-----------------------------------------------------|
| Asset                    | Digital or fiat asset representation                | `Asset` class (`rotkehlchen/assets/asset.py`)       |
| AssetResolver            | Singleton resolving assets from IDs                 | `AssetResolver` (`rotkehlchen/assets/resolver.py`)  |
| Exchange                 | Centralized exchange integration                     | `ExchangeInterface` and `ExchangeManager` (`rotkehlchen/exchanges/`) |
| Chain Manager            | Multi-blockchain support managers                     | `EthereumManager`, `BitcoinManager`, etc. (`rotkehlchen/chain/`) |
| Oracle                   | Historical/current price data sources                 | `PriceHistorian` (`rotkehlchen/history/price.py`), external API clients |
| History Events           | Normalized event records for activities              | `HistoryEvent` subclasses (`rotkehlchen/history/events/`) |
| TaskManager              | Async periodic and on-demand tasks execution          | `TaskManager` (`rotkehlchen/tasks/manager.py`)      |
| GlobalDBHandler          | Shared global read-only DB handler                     | `GlobalDBHandler` (`rotkehlchen/globaldb/handler.py`) |
| Premium Features         | Subscription-based advanced capabilities              | `Premium` API (`rotkehlchen/premium/premium.py`)    |
| Data Import              | CSV and file import subsystem                          | `CSVDataImporter` (`rotkehlchen/data_import/manager.py`) |
| Asset Collections        | Grouped assets for multi-chain or LP tokens           | Global DB `asset_collections` tables                 |
| Bridge Transactions      | Cross-chain asset transfer events                      | Bridge matching in `tasks.bridges` module            |
| REST API Server          | Backend HTTP JSON API                                  | Flask app in `rotkehlchen/api/rest.py`               |
| NFT                      | Unique collectible tokens                              | `Nft` class (`rotkehlchen/assets/asset.py`)          |
| History Event Types      | Typed taxonomy of history events                       | Enums in `rotkehlchen/history/events/structures/types.py` |

---

This glossary serves as a foundation for understanding the main abstractions in Rotki’s codebase. For detailed exploration, refer to the cited files and classes.

# End of Glossary

---

**Sources:**  
- rotkehlchen/assets/asset.py  
- rotkehlchen/assets/resolver.py  
- rotkehlchen/exchanges/exchange.py  
- rotkehlchen/exchanges/manager.py  
- rotkehlchen/chain/manager.py and chain-specific manager files  
- rotkehlchen/history/price.py  
- rotkehlchen/globaldb/handler.py  
- rotkehlchen/api/rest.py  
- rotkehlchen/tasks/manager.py  
- rotkehlchen/premium/premium.py  
- rotkehlchen/data_import/manager.py  
- rotkehlchen/tasks/bridges.py  
- rotkehlchen/history/events/structures/types.py