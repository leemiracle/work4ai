<!-- source: DeepWiki mcp.deepwiki.com · repo rotki/rotki · extra page Multi-Indexer Architecture · fetched 2026-11-12 -->

# Multi-Indexer Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rotkehlchen/chain/evm/node_inquirer.py](rotkehlchen/chain/evm/node_inquirer.py)
- [rotkehlchen/chain/evm/transactions.py](rotkehlchen/chain/evm/transactions.py)
- [rotkehlchen/db/evmtx.py](rotkehlchen/db/evmtx.py)
- [rotkehlchen/externalapis/blockscout.py](rotkehlchen/externalapis/blockscout.py)
- [rotkehlchen/externalapis/etherscan.py](rotkehlchen/externalapis/etherscan.py)
- [rotkehlchen/externalapis/etherscan_like.py](rotkehlchen/externalapis/etherscan_like.py)
- [rotkehlchen/externalapis/routescan.py](rotkehlchen/externalapis/routescan.py)
- [rotkehlchen/serialization/deserialize.py](rotkehlchen/serialization/deserialize.py)
- [rotkehlchen/tests/external_apis/test_blockscout.py](rotkehlchen/tests/external_apis/test_blockscout.py)
- [rotkehlchen/tests/external_apis/test_etherscan.py](rotkehlchen/tests/external_apis/test_etherscan.py)
- [rotkehlchen/tests/external_apis/test_routescan.py](rotkehlchen/tests/external_apis/test_routescan.py)
- [rotkehlchen/tests/integration/test_transactions.py](rotkehlchen/tests/integration/test_transactions.py)
- [rotkehlchen/tests/unit/test_ethereum_inquirer.py](rotkehlchen/tests/unit/test_ethereum_inquirer.py)
- [rotkehlchen/tests/unit/test_evm_transactions.py](rotkehlchen/tests/unit/test_evm_transactions.py)
- [rotkehlchen/tests/utils/ethereum.py](rotkehlchen/tests/utils/ethereum.py)
- [rotkehlchen/utils/misc.py](rotkehlchen/utils/misc.py)

</details>



## Purpose and Scope

This document explains the multi-indexer architecture within Rotki that supports querying blockchain transaction data from multiple API providers, namely Etherscan, Blockscout, and Routescan. It describes the fallback mechanism that enables failover between these indexers based on availability, rate limits, and per-chain indices ordering configurable by the user. This page covers the implementation, data flow, key classes and functions, and configuration structures enabling this multi-indexer approach.

For complementary details on transaction processing after query retrieval, see [Transaction and Receipt Processing](#4.2.3). For node coordination details, see [EVM Node Inquirer](#4.2.1).

Sources: [rotkehlchen/chain/evm/node_inquirer.py:1-262](), [rotkehlchen/externalapis/etherscan_like.py:1-100]()

---

## Indexer Types and Availability

Rotki supports three major blockchain indexers providing EVM blockchain data:

| Indexer  | Enum Value                    | Base Class          | Pagination Limit | Supported Chains (examples)                      |
|----------|-------------------------------|---------------------|------------------|-------------------------------------------------|
| Etherscan  | `EvmIndexer.ETHERSCAN`        | `EtherscanLikeApi`  | 10,000           | All EVM chains via unified v2 API                |
| Blockscout | `EvmIndexer.BLOCKSCOUT`       | `EtherscanLikeApi`  | 10,000           | Ethereum, Optimism, Base, Arbitrum One, Gnosis, Polygon POS, Scroll |
| Routescan  | `EvmIndexer.ROUTESCAN`        | `EtherscanLikeApi`  | 10,000           | Ethereum, Optimism, Base, Gnosis, Polygon POS, Scroll |

Each indexer is instantiated per supported chain and registered in `EvmNodeInquirer.available_indexers`:

```python
self.available_indexers: dict[EvmIndexer, Blockscout | Etherscan | Routescan | None] = {
    EvmIndexer.ETHERSCAN: self.etherscan,
    EvmIndexer.BLOCKSCOUT: self.blockscout,
    EvmIndexer.ROUTESCAN: self.routescan,
}
```

This mapping enables dynamic selection and fallback across the indexers.

Sources: [rotkehlchen/chain/evm/node_inquirer.py:232-236](),  
[rotkehlchen/chain/evm/types.py:139-147](),  
[rotkehlchen/externalapis/etherscan.py:41-43](),  
[rotkehlchen/externalapis/blockscout.py:38-40](),  
[rotkehlchen/externalapis/routescan.py:31-33]()

---

## Architecture Overview

The multi-indexer architecture centralizes around the `EvmNodeInquirer` component coordinating transaction queries via multiple indexers with configurable priority.

```mermaid
graph TB
    subgraph "Transaction Query System"
        EvmTransactions["EvmTransactions<br/>_get_transactions_for_range()"]
        EvmNodeInquirer["EvmNodeInquirer<br/>get_transactions()"]
    end
    
    subgraph "Indexer Registry"
        available_indexers["available_indexers: dict<br/>{EvmIndexer → API instance}"]
    end
    
    subgraph "Configuration"
        SerializableChainIndexerOrder["SerializableChainIndexerOrder<br/>chain_id → indexer_order"]
        DBSettings["DB Settings<br/>evm_indexers_order"]
    end
    
    subgraph "Indexer Implementations"
        Etherscan["Etherscan<br/>ExtServiceWithRecommendedApiKey"]
        Blockscout["Blockscout<br/>EtherscanLikeApi"]
        Routescan["Routescan<br/>EtherscanLikeApi"]
    end
    
    subgraph "Base API Layer"
        EtherscanLikeApi["EtherscanLikeApi<br/>_query() with fallback<br/>get_transactions_by_address()"]
    end
    
    EvmTransactions --> EvmNodeInquirer
    EvmNodeInquirer --> available_indexers
    
    available_indexers --> Etherscan
    available_indexers --> Blockscout
    available_indexers --> Routescan
    
    Etherscan --> EtherscanLikeApi
    Blockscout --> EtherscanLikeApi
    Routescan --> EtherscanLikeApi
    
    EtherscanLikeApi -.configures.-> SerializableChainIndexerOrder
    SerializableChainIndexerOrder -.reads from.-> DBSettings
```

- `EvmNodeInquirer` acts as the orchestrator that invokes queries on the configured indexers.
- Each indexer class inherits from the `EtherscanLikeApi` base class which implements foundational API query logic, rate-limiting, pagination, and error handling.
- User or system configuration manages the per-chain indexer order via `SerializableChainIndexerOrder`, persisted in Rotki's database settings (`evm_indexers_order`).

Sources: [rotkehlchen/chain/evm/node_inquirer.py:212-262](),  
[rotkehlchen/chain/evm/types.py:139-166](),  
[rotkehlchen/externalapis/etherscan_like.py:100-144]()

---

## Indexer Fallback Mechanism

The core fallback mechanism is implemented in the `_query()` method of the `EtherscanLikeApi` class. This method tries to query each configured indexer in priority order until one succeeds or all fail, implementing exponential backoff on rate limits and proper exception handling.

### Query Method Flow

```mermaid
flowchart TD
    Start["_query(chain_id, module, action, options)"] --> GetOrder["indexer_order = get_chain_indexer_order(chain_id)"]
    GetOrder --> LoopStart["for indexer in indexer_order"]
    
    LoopStart --> CheckAvailable{"indexer in<br/>available_indexers?"}
    CheckAvailable -->|No| LoopStart
    CheckAvailable -->|Yes| GetInstance["api = available_indexers[indexer]"]
    
    GetInstance --> CheckInstance{"api is None?"}
    CheckInstance -->|Yes| LoopStart
    CheckInstance -->|No| BuildURL["url = api._get_url(chain_id)"]
    
    BuildURL --> BuildParams["params = _build_query_params()"]
    BuildParams --> TryRequest["Try: session.get(url, params)"]
    
    TryRequest --> CheckStatus{"status == 200?"}
    CheckStatus -->|No| HandleError["_additional_json_response_handling()"]
    CheckStatus -->|Yes| ParseJSON["json_ret = jsonloads_dict()"]
    
    HandleError --> CheckBackoff{"Returns backoff<br/>seconds?"}
    CheckBackoff -->|Yes| Sleep["gevent.sleep(backoff)"]
    Sleep --> TryRequest
    CheckBackoff -->|No| LoopStart
    
    ParseJSON --> Return["Return result"]
    
    LoopStart -->|All exhausted| RaiseError["Raise NoAvailableIndexers"]
```

- On calling `_query`, it retrieves the per-chain indexer ordering.
- For each indexer in the priority list:
  - If available and instantiated, attempts to send the API request.
  - If the request fails due to rate limiting, exponential backoff is triggered via `gevent.sleep`.
  - If the request succeeds, the JSON response is parsed and returned.
  - If all indexers are exhausted without success, `NoAvailableIndexers` is raised.

Sources: [rotkehlchen/externalapis/etherscan_like.py:145-290]()

### Error Handling Specifics

Each indexer overrides `_additional_json_response_handling()` to implement service-specific error and rate-limit handling:

**Etherscan Rate Limiting and Errors:**

On short-term rate limits (5 seconds) or high load, the response contains messages starting with `"Max calls per sec rate"` or `"Free API access is temporarily unavailable"`. These cause a logged backoff and retry with doubled wait times.

For daily rate limits (e.g., `"Max daily"`), a `RemoteError` is raised to abort calls to this indexer.

**Blockscout Rate Limiting:**

Blockscout uses HTTP status code 429 for rate limits. Upon 429, an incremental backoff and retry is implemented, decrementing retry count, waiting, and continuing:

```python
while times > 0:
    if response.status_code == 429:
        sleep_seconds = backoff_in_seconds * (retries_num - times + 1)
        times -= 1
        gevent.sleep(sleep_seconds)
        continue
```

Sources: [rotkehlchen/externalapis/etherscan.py:86-139](), [rotkehlchen/externalapis/blockscout.py:110-135]()

---

## Indexer Order Configuration

Rotki allows dynamic configuration of preferred indexer order per supported chain, with stored user preferences falling back on system default.

### Configuration Architecture

```mermaid
graph LR
    subgraph "User Configuration"
        UserSettings["User Settings<br/>evm_indexers_order"]
    end
    
    subgraph "Database Layer"
        DBSettings["DB settings table<br/>evm_indexers_order field"]
    end
    
    subgraph "Type System"
        ChainIndexerOrder["SerializableChainIndexerOrder<br/>dict[ChainID, list[EvmIndexer]]"]
    end
    
    subgraph "Default Order"
        DefaultOrder["DEFAULT_EVM_INDEXERS_ORDER<br/>{ETHERSCAN, BLOCKSCOUT, ROUTESCAN}"]
    end
    
    subgraph "Runtime Usage"
        GetOrder["get_chain_indexer_order(chain_id)<br/>Returns list[EvmIndexer]"]
    end
    
    UserSettings --> DBSettings
    DBSettings --> ChainIndexerOrder
    ChainIndexerOrder --> GetOrder
    DefaultOrder -.fallback.-> GetOrder
    
    style GetOrder fill:#f9f,stroke:#333,stroke-width:2px
```

- User configuration sets preferences into Rotki's database (settings table under `evm_indexers_order`).
- The serialized dictionary maps chain IDs to lists of indexers in preferred order.
- The method `get_chain_indexer_order()` fetches this config, defaulting to `DEFAULT_EVM_INDEXERS_ORDER` if absent.

### Type Definitions and Defaults

In code:

```python
SerializableChainIndexerOrder = dict[ChainID, list[EvmIndexer]]

DEFAULT_EVM_INDEXERS_ORDER: SerializableChainIndexerOrder = {
    ChainID.ETHEREUM: [EvmIndexer.ETHERSCAN, EvmIndexer.BLOCKSCOUT, EvmIndexer.ROUTESCAN],
    ChainID.OPTIMISM: [EvmIndexer.ETHERSCAN, EvmIndexer.BLOCKSCOUT, EvmIndexer.ROUTESCAN],
    # other chains omitted for brevity
}

def get_chain_indexer_order(self, chain_id: ChainID) -> list[EvmIndexer]:
    order = self.indexers_order.get(chain_id)
    if order is None:
        order = DEFAULT_EVM_INDEXERS_ORDER.get(chain_id, list(EvmIndexer))
    return order
```

Users can customize the ordering per chain to prioritize one indexer over another.

Sources: [rotkehlchen/chain/evm/types.py:139-166](), [rotkehlchen/externalapis/etherscan_like.py:126-132]()

---

## Transaction Query Flow with Fallback

The following sequence diagram summarizes the transaction query process via the multi-indexer system:

```mermaid
sequenceDiagram
    participant TXM as EvmTransactions
    participant NI as EvmNodeInquirer
    participant API as EtherscanLikeApi
    participant ES as Etherscan
    participant BS as Blockscout
    participant RS as Routescan
    
    TXM->>NI: get_transactions(account, action='txlist', period)
    NI->>API: get_transactions_by_address(account, period, action)
    
    API->>API: get_chain_indexer_order(chain_id)
    Note over API: Returns [ETHERSCAN, BLOCKSCOUT, ROUTESCAN]
    
    loop For each indexer in order
        API->>ES: _query(chain_id, 'account', 'txlist')
        ES->>ES: session.get(url, params)
        
        alt Rate Limited
            ES-->>API: status=0, "Max rate limit reached"
            API->>API: gevent.sleep(backoff_seconds)
            ES->>ES: Retry with exponential backoff
        else Daily Limit Exceeded
            ES-->>API: RemoteError("Max daily rate limit")
            Note over API: Try next indexer
            API->>BS: _query(chain_id, 'account', 'txlist')
        else Success
            ES-->>API: List[Transaction]
            API-->>NI: Iterator[List[EvmTransaction]]
        end
    end
    
    alt All Indexers Failed
        API-->>NI: NoAvailableIndexers exception
        NI-->>TXM: Error logged, query aborted
    else Success
        NI-->>TXM: Iterator[List[EvmTransaction]]
        TXM->>TXM: add_transactions(transactions)
    end
```

- `EvmTransactions` calls `EvmNodeInquirer` to get transactions for an account.
- `EvmNodeInquirer` uses `EtherscanLikeApi.get_transactions_by_address()`, which internally calls `_query()` across fallback indexers.
- If rate-limited or errors occur, it falls back to the next indexer in priority.
- Success returns transactions for further processing and caching.

### Query Parameters by Action

The API endpoints and parameters differ by the type of transaction data requested:

| Action             | Etherscan Module | Etherscan Action       | Purpose                        |
|--------------------|------------------|-----------------------|--------------------------------|
| `txlist`           | `account`        | `txlist`              | All regular transactions       |
| `txlistinternal`    | `account`        | `txlistinternal`      | Internal transactions (contract calls) |
| `tokentx`           | `account`        | `tokentx`             | ERC20 token transfer events    |
| `txsBeaconWithdrawal` | `account`       | `txsBeaconWithdrawal` | ETH 2.0 beacon chain withdrawals (Ethereum only) |

Sources: [rotkehlchen/chain/evm/transactions.py:196-230](),  
[rotkehlchen/externalapis/etherscan_like.py:145-290]()

---

## Indexer Implementation Details

### Etherscan

- Uses a single unified v2 API endpoint supporting all EVM chains, distinguishing by `chainid` in parameters.
- Requires an API key; a packaged default key is provided internally.
- Implements rate limiting according to known tiers with dynamic token bucket adjustment.
- Pagination limit is 10,000 transactions per page.

Example base URL and request params build:

```python
ETHERSCAN_BASE_URL = 'https://api.etherscan.io/v2/api'

def _build_query_params(module, action, api_key, chain_id):
    return {
        'module': module,
        'action': action,
        'apikey': api_key,
        'chainid': str(chain_id.serialize()),
    }
```

Sources: [rotkehlchen/externalapis/etherscan.py:42-84]()

### Blockscout

- Uses chain-specific base URLs.
- No API key required for public endpoints; paid PRO endpoints require keys.
- Handles rate limiting via HTTP 429 with incremental backoff.
- Supports fewer chains but includes Optimism, Base, Arbitrum One, Gnosis, Polygon POS, Scroll.

Example URL logic:

```python
@staticmethod
def _get_url(chain_id: ChainID) -> str:
    match chain_id:
        case ChainID.ETHEREUM:
            return 'https://eth.blockscout.com/api'
        case ChainID.OPTIMISM:
            return 'https://explorer.optimism.io/api'
        case ChainID.BASE:
            return 'https://base.blockscout.com/api'
        # other chain URLs...
```

Sources: [rotkehlchen/externalapis/blockscout.py:68-86]()

### Routescan

- Uses templated URLs incorporating chain IDs for mainnet EVM chains.
- No API keys required.
- Limited chain support, missing Binance Smart Chain and Arbitrum One for now.
- Matches pagination limits of 10,000 transactions.

Example base URL:

```python
ROUTESCAN_BASE_URL = 'https://api.routescan.io/v2/network/mainnet/evm/{chain_id}/etherscan/api'

@staticmethod
def _get_url(chain_id: ChainID) -> str:
    match chain_id:
        case ChainID.ETHEREUM:
            return ROUTESCAN_BASE_URL.format(chain_id=1)
        case ChainID.OPTIMISM:
            return ROUTESCAN_BASE_URL.format(chain_id=10)
        # other chain mappings...
```

Sources: [rotkehlchen/externalapis/routescan.py:32-62]()

---

## Pagination and Large Result Sets Handling

All indexers support paginated queries to handle accounts with potentially large transaction histories.

### Pagination Flow

```mermaid
flowchart TD
    Start["get_transactions_by_address(account, period)"] --> CheckAction{"action in<br/>PAGINATED_ACTIONS?"}
    
    CheckAction -->|Yes| InitPaging["offset = 0<br/>page = 1"]
    CheckAction -->|No| DirectQuery["_query() once"]
    
    InitPaging --> QueryPage["_query(offset=offset, page=page)"]
    QueryPage --> CheckResults{"len(result) ==<br/>pagination_limit?"}
    
    CheckResults -->|Yes| YieldChunk["yield result"]
    YieldChunk --> UpdateOffset["offset += pagination_limit<br/>page += 1"]
    UpdateOffset --> QueryPage
    
    CheckResults -->|No| YieldFinal["yield result"]
    YieldFinal --> Done["Complete"]
    
    DirectQuery --> Done
```

- For actions detected as paginated (`txlist`, `txlistinternal`, `tokentx`), queries iterate with offset and page parameters.
- Continue requesting additional pages until a page returns fewer results than the limit, indicating the final page.
- Otherwise, a single query suffices.

Sources: [rotkehlchen/externalapis/etherscan_like.py:291-347]()

---

## Testing and Configuration Highlights

Rotki's test suite includes mechanisms to run tests with multiple indexer orders while using the same VCR cassette files, preventing duplication of known responses.

In `tests/conftest.py`:

```python
@pytest.fixture
def vcr_cassette_name(request: pytest.FixtureRequest) -> str:
    """Drop db_settings from cassette name when testing indexer order"""
    callspec = getattr(request.node, 'callspec', None)
    db_settings = getattr(callspec, 'params', {}).get('evm_indexers_order', None)
    if isinstance(db_settings, dict):
        # Drop any [db_settings...] segment from cassette name for reusability
        return DB_SETTINGS_REGEX.sub('', request.node.name)
    return request.node.name
```

This fixture enables testing different fallback configurations without needing distinct HTTP replay recordings for each permutation.

Sources: [rotkehlchen/tests/conftest.py:194-210](), [rotkehlchen/tests/unit/test_evm_transactions.py:94-119]()

---

# Summary

Rotki's multi-indexer architecture employs a flexible fallback system that queries multiple EVM blockchain indexers (Etherscan, Blockscout, Routescan) sequentially based on a configurable order set per chain. The system handles rate limits dynamically using backoff and retries, paginates large result sets, and manages API differences in URL schemes, rate-limiting responses, and error handling.

This architecture ensures high availability and resilience in obtaining blockchain transaction data critical for portfolio tracking and tax reporting.

---

# References

- rotkehlchen/chain/evm/node_inquirer.py  
- rotkehlchen/externalapis/etherscan_like.py  
- rotkehlchen/externalapis/etherscan.py  
- rotkehlchen/externalapis/blockscout.py  
- rotkehlchen/externalapis/routescan.py  
- rotkehlchen/chain/evm/types.py  
- rotkehlchen/chain/e...

Sources: [rotkehlchen/chain/evm/node_inquirer.py](), [rotkehlchen/externalapis/etherscan_like.py](), [rotkehlchen/externalapis/etherscan.py](), [rotkehlchen/externalapis/blockscout.py](), [rotkehlchen/externalapis/routescan.py](), [rotkehlchen/chain/evm/types.py](), [rotkehlchen/tests/conftest.py](), [rotkehlchen/tests/unit/test_evm_transactions.py]()

---

