<!-- source: DeepWiki mcp.deepwiki.com · repo rotki/rotki · page 4 Data Acquisition · fetched 2026-11-12 -->

# Data Acquisition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rotkehlchen/chain/aggregator.py](rotkehlchen/chain/aggregator.py)
- [rotkehlchen/chain/base/modules/aerodrome/balances.py](rotkehlchen/chain/base/modules/aerodrome/balances.py)
- [rotkehlchen/chain/ethereum/decoding/decoder.py](rotkehlchen/chain/ethereum/decoding/decoder.py)
- [rotkehlchen/chain/ethereum/interfaces/balances.py](rotkehlchen/chain/ethereum/interfaces/balances.py)
- [rotkehlchen/chain/ethereum/modules/convex/balances.py](rotkehlchen/chain/ethereum/modules/convex/balances.py)
- [rotkehlchen/chain/ethereum/modules/curve/balances.py](rotkehlchen/chain/ethereum/modules/curve/balances.py)
- [rotkehlchen/chain/ethereum/modules/eigenlayer/balances.py](rotkehlchen/chain/ethereum/modules/eigenlayer/balances.py)
- [rotkehlchen/chain/ethereum/modules/eigenlayer/constants.py](rotkehlchen/chain/ethereum/modules/eigenlayer/constants.py)
- [rotkehlchen/chain/ethereum/modules/eigenlayer/decoder.py](rotkehlchen/chain/ethereum/modules/eigenlayer/decoder.py)
- [rotkehlchen/chain/ethereum/modules/octant/balances.py](rotkehlchen/chain/ethereum/modules/octant/balances.py)
- [rotkehlchen/chain/evm/decoding/base.py](rotkehlchen/chain/evm/decoding/base.py)
- [rotkehlchen/chain/evm/decoding/decoder.py](rotkehlchen/chain/evm/decoding/decoder.py)
- [rotkehlchen/chain/evm/decoding/structures.py](rotkehlchen/chain/evm/decoding/structures.py)
- [rotkehlchen/chain/evm/decoding/velodrome/balances.py](rotkehlchen/chain/evm/decoding/velodrome/balances.py)
- [rotkehlchen/chain/evm/manager.py](rotkehlchen/chain/evm/manager.py)
- [rotkehlchen/chain/evm/node_inquirer.py](rotkehlchen/chain/evm/node_inquirer.py)
- [rotkehlchen/chain/evm/transactions.py](rotkehlchen/chain/evm/transactions.py)
- [rotkehlchen/chain/optimism/modules/velodrome/balances.py](rotkehlchen/chain/optimism/modules/velodrome/balances.py)
- [rotkehlchen/constants/assets.py](rotkehlchen/constants/assets.py)
- [rotkehlchen/data/eth_abi.json](rotkehlchen/data/eth_abi.json)
- [rotkehlchen/data/eth_contracts.json](rotkehlchen/data/eth_contracts.json)
- [rotkehlchen/db/evmtx.py](rotkehlchen/db/evmtx.py)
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
- [rotkehlchen/externalapis/etherscan.py](rotkehlchen/externalapis/etherscan.py)
- [rotkehlchen/externalapis/etherscan_like.py](rotkehlchen/externalapis/etherscan_like.py)
- [rotkehlchen/externalapis/routescan.py](rotkehlchen/externalapis/routescan.py)
- [rotkehlchen/serialization/deserialize.py](rotkehlchen/serialization/deserialize.py)
- [rotkehlchen/tests/api/blockchain/test_evm.py](rotkehlchen/tests/api/blockchain/test_evm.py)
- [rotkehlchen/tests/api/test_exchanges.py](rotkehlchen/tests/api/test_exchanges.py)
- [rotkehlchen/tests/api/test_history.py](rotkehlchen/tests/api/test_history.py)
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
- [rotkehlchen/tests/external_apis/test_etherscan.py](rotkehlchen/tests/external_apis/test_etherscan.py)
- [rotkehlchen/tests/external_apis/test_routescan.py](rotkehlchen/tests/external_apis/test_routescan.py)
- [rotkehlchen/tests/fixtures/__init__.py](rotkehlchen/tests/fixtures/__init__.py)
- [rotkehlchen/tests/fixtures/exchanges/kucoin.py](rotkehlchen/tests/fixtures/exchanges/kucoin.py)
- [rotkehlchen/tests/integration/test_transactions.py](rotkehlchen/tests/integration/test_transactions.py)
- [rotkehlchen/tests/pylint/conftest.py](rotkehlchen/tests/pylint/conftest.py)
- [rotkehlchen/tests/unit/accounting/test_exchanges.py](rotkehlchen/tests/unit/accounting/test_exchanges.py)
- [rotkehlchen/tests/unit/decoders/test_eigenlayer.py](rotkehlchen/tests/unit/decoders/test_eigenlayer.py)
- [rotkehlchen/tests/unit/decoders/test_main.py](rotkehlchen/tests/unit/decoders/test_main.py)
- [rotkehlchen/tests/unit/test_chains_aggregator.py](rotkehlchen/tests/unit/test_chains_aggregator.py)
- [rotkehlchen/tests/unit/test_ethereum_inquirer.py](rotkehlchen/tests/unit/test_ethereum_inquirer.py)
- [rotkehlchen/tests/unit/test_evm_transactions.py](rotkehlchen/tests/unit/test_evm_transactions.py)
- [rotkehlchen/tests/unit/test_evm_tx_decoding.py](rotkehlchen/tests/unit/test_evm_tx_decoding.py)
- [rotkehlchen/tests/unit/test_protocol_balances.py](rotkehlchen/tests/unit/test_protocol_balances.py)
- [rotkehlchen/tests/utils/constants.py](rotkehlchen/tests/utils/constants.py)
- [rotkehlchen/tests/utils/decoders.py](rotkehlchen/tests/utils/decoders.py)
- [rotkehlchen/tests/utils/ethereum.py](rotkehlchen/tests/utils/ethereum.py)
- [rotkehlchen/tests/utils/exchanges.py](rotkehlchen/tests/utils/exchanges.py)
- [rotkehlchen/tests/utils/history.py](rotkehlchen/tests/utils/history.py)
- [rotkehlchen/utils/misc.py](rotkehlchen/utils/misc.py)

</details>



This page provides a high-level overview of the systems within Rotki responsible for acquiring data from external sources such as cryptocurrency exchanges, blockchains, and third-party APIs. These acquisition subsystems form the foundations for Rotki's portfolio tracking and analysis functionalities. Detailed technical aspects and implementation specifics are delegated to the child pages linked here.

Data acquisition serves as the initial stage in Rotki’s data processing pipeline, bridging raw external data into normalized internal representations for subsequent decoding, bookkeeping, and reporting modules.

---

## Exchange Integration System

Rotki supports data acquisition from more than 20 centralized cryptocurrency exchanges. Each exchange integration handles the full lifecycle of authenticated API interaction including balance queries, trade and transaction history retrieval, and event deserialization. The system accommodates per-exchange peculiarities in authentication schemes, paging, request throttling, and API error handling.

At the core, all exchange client implementations derive from the abstract `ExchangeInterface` class and are managed uniformly by the `ExchangeManager`. This manager oversees connection state, orchestrates parallel queries, and handles API key and credential configuration.

```mermaid
classDiagram
    class ExchangeInterface {
        +name: str
        +location: Location
        +api_key: ApiKey
        +secret: ApiSecret
        +database: DBHandler
        +session: requests.Session
        +validate_api_key(): tuple[bool, str]
        +query_balances(): ExchangeQueryBalances
        +query_online_history_events(): tuple[Sequence, Timestamp]
        +first_connection(): void
    }

    class ExchangeManager {
        +connected_exchanges: dict[Location, list]
        +msg_aggregator: MessagesAggregator
        +setup_exchange(): ExchangeInterface
        +delete_exchange(): void
        +get_exchange(): ExchangeInterface
        +query_balances(): dict
    }

    class Kraken {
        +call_counter: int
        +last_query_ts: int
        +call_limit: int
        +api_query(): dict
        +query_until_finished(): tuple
        +_query_private(): dict
    }

    class Binance {
        +offset_ms: int
        +selected_pairs: list
        +api_query(): list|dict
        +api_query_dict(): dict
        +api_query_list(): list
        +_query_spot_balances(): dict
    }

    class Coinbase {
        +key_type: CoinbaseKeyType
        +apiversion: str
        +build_jwt(): str
        +_api_query(): list
    }

    ExchangeInterface <|-- Kraken
    ExchangeInterface <|-- Binance
    ExchangeInterface <|-- Coinbase
    ExchangeManager o-- ExchangeInterface
```

**Supported Exchanges:**  
Rotki implements integrations for key exchanges including Kraken, Binance, Coinbase, Poloniex, Bitstamp, Bitfinex, Gemini, Iconomi, Kucoin, and Bitmex among others.

For details on implementation and authentication methods for each supported exchange, see [Exchange Integration System](#4.1).

Sources:  
[rotkehlchen/exchanges/exchange.py:40-144](),  
[rotkehlchen/exchanges/manager.py:30-67](),  
[rotkehlchen/exchanges/kraken.py:172-196](),  
[rotkehlchen/exchanges/binance.py:180-228](),  
[rotkehlchen/exchanges/coinbase.py:140-180]()

---

## Blockchain Data Collection

Rotki collects blockchain data via direct queries to blockchain nodes (RPC) or through external indexer APIs. This bifurcated approach provides both real-time querying of blockchain state and historical transaction/event data.

The primary component in charge of direct node interactions for EVM-like chains is the `EvmNodeInquirer`. This class manages connections to multiple nodes, implements querying with failover and rate limiting, and determines node capabilities (pruned vs archive). The class also provides multicall batching for efficient balance queries across multiple addresses.

```mermaid
flowchart TD
    Client["Client Request"] --> EvmNodeInquirer["EvmNodeInquirer"]
    EvmNodeInquirer --> default_call_order["default_call_order()"]
    default_call_order --> WeightedNodes["List of WeightedNode objects"]

    WeightedNodes --> TryNode1["Try Node 1"]
    TryNode1 -->|Success| ReturnData["Return Data"]
    TryNode1 -->|Fail| TryNode2["Try Node 2"]
    TryNode2 -->|Success| ReturnData
    TryNode2 -->|Fail| TryNode3["Try Node 3"]
    TryNode3 -->|Success| ReturnData
    TryNode3 -->|Fail| RaiseError["Raise RemoteError"]

    EvmNodeInquirer --> ArchiveCheck{"Node has archive data?"}
    ArchiveCheck -->|Yes| AllowHistorical["Allow historical queries"]
    ArchiveCheck -->|No| RecentOnly["Restrict to recent data only"]
```

For transaction history, Rotki uses a multi-indexer strategy querying APIs such as Etherscan, Blockscout, and Routescan. The `EvmTransactions` module attempts queries across the configured indexers in priority order, falling back on failure or rate limiting.

```mermaid
flowchart TD
    EvmTransactions["EvmTransactions.query_chain()"] --> GetIndexers["Retrieve configured indexer order"]
    GetIndexers --> ForEachIndexer["For each indexer in order"]

    ForEachIndexer --> Etherscan["Etherscan.get_transactions()"]
    Etherscan -->|Success| ProcessTxs["Process transactions and receipts"]
    Etherscan -->|API Error| Blockscout["Blockscout.get_transactions()"]

    Blockscout -->|Success| ProcessTxs
    Blockscout -->|API Error| Routescan["Routescan.get_transactions()"]

    Routescan -->|Success| ProcessTxs
    Routescan -->|All failed| RaiseError["Raise NoAvailableIndexers Exception"]
```

Transaction acquisition involves deserializing transactions, fetching their receipts (if not already retrieved by the indexer), and storing them in the database for decoding and analysis.

For detailed mechanics of blockchain data acquisition, node querying, indexer fallback, and transaction deserialization, see [Blockchain Data Collection](#4.2).

Sources:  
[rotkehlchen/chain/evm/node_inquirer.py:190-394](),  
[rotkehlchen/externalapis/etherscan.py:30-180](),  
[rotkehlchen/serialization/deserialize.py:560-690]()

---

## Multi-Chain Support

Rotki supports multiple blockchains including multiple EVM-compatible chains, Bitcoin, Substrate-based, and Solana. This multi-chain capability is abstracted through a unified `ChainManager` interface, which orchestrates data acquisition, balance queries, and transaction decoding per chain type.

The `ChainManager` hides chain-specific implementations behind a common API, enabling consistent data acquisition workflows and history integration.

Support includes:  
- Ethereum and EVM-compatible chains (Optimism, Arbitrum, Base, Polygon, etc.)  
- Bitcoin and Bitcoin forks (Bitcoin Cash)  
- Substrate chains  
- Solana

For architecture and details on multi-chain data acquisition, see [Multi-Chain Support](#4.3).

Sources:  
[rotkehlchen/chain/aggregator.py:1-130]()

---

## Data Import System

In addition to live queries to exchanges and blockchains, Rotki supports importing data from files (CSV and other export formats) to ingest historical or offline data from third-party platforms.

Supported import formats include:  
- Binance transaction history exports  
- Crypto.com statements  
- Nexo statements  
- CoinTracking exports  
- Other common CSV formats

This import system parses file contents, maps them into Rotki's internal event model, and integrates them into the user history database.

For a detailed description of the import system architecture and supported formats, see [Data Import System](#4.4).

Sources: (Refer to external documentation and import modules - not in provided file contents.)

---

# Summary Diagram: Data Acquisition Systems and Code Entities

```mermaid
flowchart LR
    subgraph Exchanges
        ExchangeManager["ExchangeManager\n(rotkehlchen/exchanges/manager.py)"]
        Kraken["Kraken\n(rotkehlchen/exchanges/kraken.py)"]
        Binance["Binance\n(rotkehlchen/exchanges/binance.py)"]
        Coinbase["Coinbase\n(rotkehlchen/exchanges/coinbase.py)"]
    end

    subgraph Blockchain
        EvmNodeInquirer["EvmNodeInquirer\n(rotkehlchen/chain/evm/node_inquirer.py)"]
        EvmTransactions["EvmTransactions\n(rotkehlchen/chain/evm/transactions.py)"]
        Etherscan["Etherscan API\n(rotkehlchen/externalapis/etherscan.py)"]
        Blockscout["Blockscout API\n(rotkehlchen/externalapis/blockscout.py)"]
        Routescan["Routescan API\n(rotkehlchen/externalapis/routescan.py)"]
    end

    subgraph MultiChain
        ChainManager["ChainManager\n(rotkehlchen/chain/aggregator.py)"]
    end

    subgraph Import
        DataImport["Data Import System\n(rotki/internal modules)"]
    end

    ExchangeManager -->|manages| Kraken
    ExchangeManager -->|manages| Binance
    ExchangeManager -->|manages| Coinbase

    EvmTransactions -->|uses| Etherscan
    EvmTransactions -->|fallback to| Blockscout
    EvmTransactions -->|fallback to| Routescan
    EvmTransactions -->|uses| EvmNodeInquirer

    ChainManager -->|abstraction for| EvmNodeInquirer
    ChainManager -->|abstraction for| EvmTransactions

    DataImport -. file import .-> ExchangeManager
    DataImport -. file import .-> ChainManager
```

---

Rotki's data acquisition layer is designed for extensibility, reliability, and privacy, allowing consistent gathering of authenticated exchange data, robust blockchain event and balance queries across many chains, and seamless import of external data files to complement online queries.

For further technical details, visit the child pages:  
- [Exchange Integration System](#4.1)  
- [Blockchain Data Collection](#4.2)  
- [Multi-Chain Support](#4.3)  
- [Data Import System](#4.4)  

---

**Sources:**  
- [rotkehlchen/exchanges/exchange.py:40-144]()  
- [rotkehlchen/exchanges/manager.py:30-67]()  
- [rotkehlchen/exchanges/kraken.py:172-196]()  
- [rotkehlchen/exchanges/binance.py:180-228]()  
- [rotkehlchen/exchanges/coinbase.py:140-180]()  
- [rotkehlchen/chain/evm/node_inquirer.py:190-394]()  
- [rotkehlchen/externalapis/etherscan.py:30-180]()  
- [rotkehlchen/serialization/deserialize.py:560-690]()  
- [rotkehlchen/chain/aggregator.py:1-130]()

---

