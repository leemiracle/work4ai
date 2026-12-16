<!-- source: DeepWiki mcp.deepwiki.com · repo rotki/rotki · extra page EVM Node Inquirer · fetched 2026-11-12 -->

# EVM Node Inquirer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rotkehlchen/chain/arbitrum_one/node_inquirer.py](rotkehlchen/chain/arbitrum_one/node_inquirer.py)
- [rotkehlchen/chain/base/node_inquirer.py](rotkehlchen/chain/base/node_inquirer.py)
- [rotkehlchen/chain/binance_sc/node_inquirer.py](rotkehlchen/chain/binance_sc/node_inquirer.py)
- [rotkehlchen/chain/ethereum/modules/curve/crvusd/__init__.py](rotkehlchen/chain/ethereum/modules/curve/crvusd/__init__.py)
- [rotkehlchen/chain/ethereum/modules/curve/crvusd/balances.py](rotkehlchen/chain/ethereum/modules/curve/crvusd/balances.py)
- [rotkehlchen/chain/ethereum/modules/curve/crvusd/constants.py](rotkehlchen/chain/ethereum/modules/curve/crvusd/constants.py)
- [rotkehlchen/chain/ethereum/modules/curve/crvusd/decoder.py](rotkehlchen/chain/ethereum/modules/curve/crvusd/decoder.py)
- [rotkehlchen/chain/ethereum/modules/curve/crvusd/utils.py](rotkehlchen/chain/ethereum/modules/curve/crvusd/utils.py)
- [rotkehlchen/chain/ethereum/modules/hedgey/balances.py](rotkehlchen/chain/ethereum/modules/hedgey/balances.py)
- [rotkehlchen/chain/ethereum/node_inquirer.py](rotkehlchen/chain/ethereum/node_inquirer.py)
- [rotkehlchen/chain/evm/contracts.py](rotkehlchen/chain/evm/contracts.py)
- [rotkehlchen/chain/evm/decoding/curve/lend/balances.py](rotkehlchen/chain/evm/decoding/curve/lend/balances.py)
- [rotkehlchen/chain/evm/decoding/curve/lend/common.py](rotkehlchen/chain/evm/decoding/curve/lend/common.py)
- [rotkehlchen/chain/evm/decoding/curve/lend/constants.py](rotkehlchen/chain/evm/decoding/curve/lend/constants.py)
- [rotkehlchen/chain/evm/decoding/curve/lend/decoder.py](rotkehlchen/chain/evm/decoding/curve/lend/decoder.py)
- [rotkehlchen/chain/evm/decoding/curve/lend/utils.py](rotkehlchen/chain/evm/decoding/curve/lend/utils.py)
- [rotkehlchen/chain/evm/decoding/extrafi/balances.py](rotkehlchen/chain/evm/decoding/extrafi/balances.py)
- [rotkehlchen/chain/evm/decoding/extrafi/cache.py](rotkehlchen/chain/evm/decoding/extrafi/cache.py)
- [rotkehlchen/chain/evm/decoding/extrafi/decoder.py](rotkehlchen/chain/evm/decoding/extrafi/decoder.py)
- [rotkehlchen/chain/evm/decoding/hop/balances.py](rotkehlchen/chain/evm/decoding/hop/balances.py)
- [rotkehlchen/chain/evm/decoding/woo_fi/balances.py](rotkehlchen/chain/evm/decoding/woo_fi/balances.py)
- [rotkehlchen/chain/evm/l2_with_l1_fees/node_inquirer.py](rotkehlchen/chain/evm/l2_with_l1_fees/node_inquirer.py)
- [rotkehlchen/chain/evm/node_inquirer.py](rotkehlchen/chain/evm/node_inquirer.py)
- [rotkehlchen/chain/evm/transactions.py](rotkehlchen/chain/evm/transactions.py)
- [rotkehlchen/chain/gnosis/node_inquirer.py](rotkehlchen/chain/gnosis/node_inquirer.py)
- [rotkehlchen/chain/optimism/modules/extrafi/__init__.py](rotkehlchen/chain/optimism/modules/extrafi/__init__.py)
- [rotkehlchen/chain/optimism/modules/extrafi/constants.py](rotkehlchen/chain/optimism/modules/extrafi/constants.py)
- [rotkehlchen/chain/optimism/modules/extrafi/decoder.py](rotkehlchen/chain/optimism/modules/extrafi/decoder.py)
- [rotkehlchen/chain/optimism/node_inquirer.py](rotkehlchen/chain/optimism/node_inquirer.py)
- [rotkehlchen/chain/polygon_pos/node_inquirer.py](rotkehlchen/chain/polygon_pos/node_inquirer.py)
- [rotkehlchen/chain/scroll/node_inquirer.py](rotkehlchen/chain/scroll/node_inquirer.py)
- [rotkehlchen/db/evmtx.py](rotkehlchen/db/evmtx.py)
- [rotkehlchen/externalapis/blockscout.py](rotkehlchen/externalapis/blockscout.py)
- [rotkehlchen/externalapis/etherscan.py](rotkehlchen/externalapis/etherscan.py)
- [rotkehlchen/externalapis/etherscan_like.py](rotkehlchen/externalapis/etherscan_like.py)
- [rotkehlchen/externalapis/routescan.py](rotkehlchen/externalapis/routescan.py)
- [rotkehlchen/globaldb/upgrades/v11_v12.py](rotkehlchen/globaldb/upgrades/v11_v12.py)
- [rotkehlchen/serialization/deserialize.py](rotkehlchen/serialization/deserialize.py)
- [rotkehlchen/tests/data/v11_global.db](rotkehlchen/tests/data/v11_global.db)
- [rotkehlchen/tests/external_apis/test_blockscout.py](rotkehlchen/tests/external_apis/test_blockscout.py)
- [rotkehlchen/tests/external_apis/test_curve_lend.py](rotkehlchen/tests/external_apis/test_curve_lend.py)
- [rotkehlchen/tests/external_apis/test_etherscan.py](rotkehlchen/tests/external_apis/test_etherscan.py)
- [rotkehlchen/tests/external_apis/test_routescan.py](rotkehlchen/tests/external_apis/test_routescan.py)
- [rotkehlchen/tests/integration/test_transactions.py](rotkehlchen/tests/integration/test_transactions.py)
- [rotkehlchen/tests/unit/decoders/test_curve_crvusd.py](rotkehlchen/tests/unit/decoders/test_curve_crvusd.py)
- [rotkehlchen/tests/unit/decoders/test_curve_lend.py](rotkehlchen/tests/unit/decoders/test_curve_lend.py)
- [rotkehlchen/tests/unit/decoders/test_extrafi.py](rotkehlchen/tests/unit/decoders/test_extrafi.py)
- [rotkehlchen/tests/unit/test_ethereum_inquirer.py](rotkehlchen/tests/unit/test_ethereum_inquirer.py)
- [rotkehlchen/tests/unit/test_evm_contracts.py](rotkehlchen/tests/unit/test_evm_contracts.py)
- [rotkehlchen/tests/unit/test_evm_transactions.py](rotkehlchen/tests/unit/test_evm_transactions.py)
- [rotkehlchen/tests/utils/ethereum.py](rotkehlchen/tests/utils/ethereum.py)
- [rotkehlchen/utils/misc.py](rotkehlchen/utils/misc.py)

</details>



## Purpose and Scope

The **EVM Node Inquirer** is the central abstraction layer within Rotki responsible for querying EVM-compatible blockchain nodes and external blockchain indexer services. It provides robust, fault-tolerant querying capabilities that adapt dynamically depending on whether a node is pruned or archive-enabled. The inquirer implements a multi-node and multi-indexer architecture where queries are routed intelligently based on node capabilities, query types (e.g., historical or latest data), and runtime availability.

This system underpins all blockchain data acquisition operations concerning transactions, balances, logs, and contract calls in Rotki's supported EVM chains. It ensures that even if certain nodes are unresponsive, pruned or rate-limited, backed-up indexers or alternate RPC nodes can satisfy the request.

For implementation details of transaction processing after data is fetched, see [Transaction and Receipt Processing](#4.2.3). For how chain-specific logic customizes node inquiry, see [Multi-Chain Support](#4.3).

**Sources:** [rotkehlchen/chain/evm/node_inquirer.py:1-262]()

---

## Architecture Overview

The EVM Node Inquirer architecture integrates several components to manage nodes, external indexers, and querying abilities:

```mermaid
graph TB
    subgraph "Client Components"
        EvmNodeInquirer["EvmNodeInquirer<br/>(node_inquirer.py)"]
        EvmTransactions["EvmTransactions<br/>(transactions.py)"]
    end
    
    subgraph "Node Management"
        WeightedNode["WeightedNode<br/>node_info, weight, active"]
        DefaultCallOrder["default_call_order()<br/>Returns prioritized node list"]
        RPCMapping["rpc_mapping<br/>NodeName → Web3 client"]
    end
    
    subgraph "External Indexers"
        Etherscan["Etherscan<br/>etherscan.py"]
        Blockscout["Blockscout<br/>blockscout.py"]
        Routescan["Routescan<br/>routescan.py"]
        AvailableIndexers["available_indexers<br/>Dict[EvmIndexer, Service]"]
    end
    
    subgraph "Query Routing"
        QueryMethod["_query()<br/>Tries nodes in call_order"]
        NodeCapabilityCheck["Node capability checks<br/>is_pruned, is_archive"]
        MethodFiltering["Method-based filtering<br/>methods_that_query_past_data"]
    end
    
    EvmTransactions --> EvmNodeInquirer
    EvmNodeInquirer --> WeightedNode
    EvmNodeInquirer --> DefaultCallOrder
    EvmNodeInquirer --> RPCMapping
    
    EvmNodeInquirer --> Etherscan
    EvmNodeInquirer --> Blockscout
    EvmNodeInquirer --> Routescan
    EvmNodeInquirer --> AvailableIndexers
    
    QueryMethod --> NodeCapabilityCheck
    QueryMethod --> MethodFiltering
    EvmNodeInquirer --> QueryMethod
```

This diagram illustrates how `EvmNodeInquirer` manages multiple nodes and indexers and how it is consumed by transaction processing components.

**Sources:** [rotkehlchen/chain/evm/node_inquirer.py:195-262](), [rotkehlchen/chain/evm/types.py:30-94]()

---

## Node Management System

### Node Representation

Nodes are encapsulated using two principal classes:

| Class       | Fields                                              | Purpose                                   |
|-------------|-----------------------------------------------------|-------------------------------------------|
| `NodeName`  | `name`, `endpoint`, `owned`, `blockchain`          | Represents identification data for RPC nodes |
| `WeightedNode` | `node_info: NodeName`, `active: bool`, `weight: FVal`, `identifier: int` | Wraps node metadata, connection status, and priority weight |

The `NodeName` class uniquely identifies an RPC node, including its blockchain and whether it is owned by the user. `WeightedNode` adds status like whether it's active and a numerical `weight` to prioritize node usage.

```mermaid
classDiagram
    class NodeName {
        +str name
        +str endpoint
        +bool owned
        +SUPPORTED_EVM_CHAINS_TYPE blockchain
        +serialize() dict
    }
    
    class WeightedNode {
        +NodeName node_info
        +bool active
        +FVal weight
        +int identifier
        +serialize() dict
        +serialize_for_db() tuple
        +deserialize() WeightedNode
    }
    
    class EvmNodeInquirer {
        +rpc_mapping dict
        +failed_to_connect_nodes set
        +default_call_order() Sequence
        +attempt_connect() tuple
    }
    
    WeightedNode --> NodeName
    EvmNodeInquirer --> WeightedNode
```

**Sources:** [rotkehlchen/chain/evm/types.py:30-94](), [rotkehlchen/chain/evm/node_inquirer.py:212-262]()

### Node Connection and Call Ordering

- `rpc_mapping`: Dictionary mapping `NodeName` to `Web3` client connections. Represents live node connections.
- `failed_to_connect_nodes`: A set tracking nodes that failed to connect, preventing retries.
- The method `default_call_order()` returns nodes sorted descending by weight (provided by the `EVMRPCMixin` base).
- When a node is not connected but required, `attempt_connect()` tries to establish a connection.
- If connection throws a timeout, the node is removed from `rpc_mapping` and added to `failed_to_connect_nodes`.
- This approach ensures lazy, prioritized node connectivity with dynamic fallback on failure.

**Sources:** [rotkehlchen/chain/evm/node_inquirer.py:334-411]()

---

## Node Capability Detection

Proper routing depends on knowing whether a node is **pruned** (does not retain full historical data) or **archive** (retains all historical data). 

### Capability Detection Methods

- `_is_pruned(web3)`: Checks if a node is pruned by requesting a known historical transaction receipt. A missing receipt indicates pruning.
- `_have_archive(web3)`: Tests if a node has archive access by querying a historical balance at a particular block and comparing to an expected known value.
- `_get_archive_check_data()`: Provides chain-specific parameters (address, block number, expected balance) used for archive detection.

```mermaid
graph LR
    subgraph "Capability Detection"
        HaveArchive["_have_archive(web3)<br/>Test historical balance"]
        IsPruned["_is_pruned(web3)<br/>Test tx receipt existence"]
        GetArchiveCheckData["_get_archive_check_data()<br/>Chain-specific test params"]
    end
    
    subgraph "Query Routing Logic"
        Query["_query(method, call_order)"]
        MethodCheck["method in methods_that_query_past_data?"]
        NodeCheck["rpc_node.is_pruned == True?"]
        BlockCheck["block_identifier != 'latest'?"]
        ArchiveCheck["rpc_node.is_archive == False?"]
    end
    
    HaveArchive --> GetArchiveCheckData
    IsPruned --> GetArchiveCheckData
    
    Query --> MethodCheck
    MethodCheck -->|Yes| NodeCheck
    NodeCheck -->|Yes| Skip["Skip this node"]
    Query --> BlockCheck
    BlockCheck -->|Yes| ArchiveCheck
    ArchiveCheck -->|Yes| Skip
```

### Methods That Query Past Data

These method names indicate calls that require historical data and thus must be skipped by pruned nodes:

```python
methods_that_query_past_data = (
    '_get_transaction_receipt',
    '_get_transaction_by_hash',
    '_get_logs',
)
```

**Sources:** [rotkehlchen/chain/evm/node_inquirer.py:206-210](), [rotkehlchen/chain/evm/node_inquirer.py:325-333](), [rotkehlchen/chain/evm/node_inquirer.py:356-365]()

---

## Query Strategy and Fallback Mechanism

### Core `_query()` Method

This method is the core query dispatcher that tries nodes sequentially according to the `call_order` parameter until one node successfully answers. It intelligently skips pruned nodes for historical queries and requires archive nodes when querying past blocks.

```mermaid
sequenceDiagram
    participant Caller
    participant Query as "_query()"
    participant Node1 as "Node 1 (Web3)"
    participant Node2 as "Node 2 (Etherscan Indexer)"
    participant Node3 as "Node 3 (Archive)"
    
    Caller->>Query: method, call_order, kwargs
    
    Query->>Query: Check if node connected
    Query->>Query: Check node capabilities (is_pruned / is_archive)
    
    alt Node unsuitable (pruned/archive mismatch)
        Query->>Query: Continue to next node
    else Node suitable
        Query->>Node1: Execute method(web3, **kwargs)
        Node1-->>Query: RemoteError
        
        Query->>Node2: Execute method(None, **kwargs) (Etherscan fallback)
        Node2-->>Query: Success
        
        Query-->>Caller: Result
    end
```

Key points:

- If the method requires historical data (see `methods_that_query_past_data`) and the node is pruned, skip it.
- If the block identifier is not `"latest"` but the node is not archive, skip it.
- If the RPC node is connected, call the method with the `web3` client.
- If the web3 client is `None`, fallback to indexer APIs (e.g., Etherscan) for queries.
- On `requests.Timeout`, remove the node from active mapping and mark as failed.
- On certain exceptions (`TransactionNotFound`, `RemoteError`), continue with other nodes.
- On critical errors like `InvalidAddress`, raise immediately as it indicates a client error.

**Sources:** [rotkehlchen/chain/evm/node_inquirer.py:334-411]()

### Exception Handling Summary

| Exception Type              | Handling                                                                                   |
|-----------------------------|--------------------------------------------------------------------------------------------|
| `TransactionNotFound`       | If `must_exist=False`, return `None`; else continue to next node                           |
| `InvalidAddress`             | Raise `RemoteError` immediately (caller error)                                            |
| `requests.Timeout`           | Mark node failed, remove it, continue                                                    |
| `RemoteError`, `RequestException`, `Web3Exception` | Log warning, try next node                                                         |
| `TypeError`, `ValueError`, `AttributeError`, `JSONDecodeError` | Log warning, try next node                                            |

---

## Multi-Indexer Architecture

### Available Indexers

The inquirer integrates external blockchain indexing services:

```python
self.available_indexers: dict[EvmIndexer, Blockscout | Etherscan | Routescan | None] = {
    EvmIndexer.ETHERSCAN: self.etherscan,
    EvmIndexer.BLOCKSCOUT: self.blockscout,
    EvmIndexer.ROUTESCAN: self.routescan,
}
```

Each indexer implements a similar interface for fetching transactions, receipts, latest blocks, and contract code.

### Indexer Query Patterns

```mermaid
graph TB
    subgraph "Indexer Interface"
        GetTxs["get_transactions()<br/>Iterator[list[EvmTransaction]]"]
        GetReceipt["get_transaction_receipt()"]
        GetCode["get_code()"]
        GetLatestBlock["get_latest_block_number()"]
    end
    
    subgraph "Etherscan Implementation"
        EtherscanQuery["_query(chain_id, module, action)"]
        EtherscanRate["Rate limit: 3-30 rps (tiered)"]
        EtherscanPagination["Page limit: 1000 entries"]
    end
    
    subgraph "Blockscout Implementation"
        BlockscoutQuery["_query_and_process(query_str)"]
        BlockscoutRate["Rate limit: 10 rps"]
        BlockscoutPagination["Page limit: 10000 entries"]
    end
    
    subgraph "Routescan Implementation"
        RoutescanQuery["_query(chain_id, module, action)"]
        RoutescanRate["Rate limit: managed backoff"]
        RoutescanPagination["Page limit: 10000 entries"]
    end
    
    GetTxs --> EtherscanQuery
    GetTxs --> BlockscoutQuery
    GetTxs --> RoutescanQuery
```

### Indexer Fallback

The EvmTransactions system iterates through the user-configured indexer order. It attempts each indexer until one returns results without errors like `RemoteError` or `NoAvailableIndexers`.

**Sources:** [rotkehlchen/externalapis/etherscan.py:46-139](), [rotkehlchen/externalapis/blockscout.py:46-150](), [rotkehlchen/externalapis/routescan.py:1-100](), [rotkehlchen/chain/evm/node_inquirer.py:232-236](), [rotkehlchen/chain/evm/transactions.py:445-500]()

---

## Core Query Operations

### Transaction and Receipt Queries

#### Get Transaction Receipt

- Special handling exists for the `GENESIS_HASH` (returns a fake receipt).
- If an RPC node (`web3`) is available, it uses `web3.eth.get_transaction_receipt(tx_hash)` to fetch.
- If querying via indexers (e.g., Etherscan), the raw JSON receipt is deserialized and integer fields are converted (like block number, gas used).
- For L2 chains with L1 fees, additional processing is done to incorporate L1 fee info.

```mermaid
flowchart TD
    Start["get_transaction_receipt(tx_hash)"]
    GenesisCheck{"tx_hash == GENESIS_HASH?"}
    Web3Check{"web3 is not None?"}
    EtherscanQuery["Query Etherscan API"]
    Web3Query["web3.eth.get_transaction_receipt()"]
    Deserialize["Deserialize hex strings to ints"]
    Return["Return receipt dict"]
    
    Start --> GenesisCheck
    GenesisCheck -->|Yes| FakeReceipt["Return FAKE_GENESIS_TX_RECEIPT"]
    GenesisCheck -->|No| Web3Check
    Web3Check -->|Yes| Web3Query
    Web3Check -->|No| EtherscanQuery
    
    EtherscanQuery --> Deserialize
    Web3Query --> Return
    Deserialize --> Return
```

**Sources:** [rotkehlchen/chain/evm/node_inquirer.py:575-639](), [rotkehlchen/chain/evm/constants.py:72]()

#### Get Transaction by Hash

The query fetches transaction data from an indexer or RPC node. If crucial information is missing (e.g., gas used), it calls `get_transaction_receipt` to retrieve that data. L2 chains with Layer 1 fee mechanics have additional steps to extract this information from receipts.

```mermaid
sequenceDiagram
    participant Caller
    participant GetTxByHash as "get_transaction_by_hash()"
    participant Etherscan as "Etherscan API"
    participant Deserializer as "deserialize_evm_transaction()"
    participant GetReceipt as "get_transaction_receipt()"
    
    Caller->>GetTxByHash: tx_hash, call_order
    GetTxByHash->>Etherscan: get_transaction_by_hash()
    Etherscan-->>GetTxByHash: tx_data dict
    
    GetTxByHash->>Deserializer: tx_data, chain_id, evm_inquirer
    
    alt gasUsed missing in data
        Deserializer->>GetReceipt: tx_hash
        GetReceipt-->>Deserializer: receipt_data
        Deserializer->>Deserializer: Extract gasUsed from receipt
    end
    
    alt L2 chain (L1 fees needed)
        Deserializer->>Deserializer: Check data for L1FeesPaid
        alt L1FeesPaid missing
            Deserializer->>GetReceipt: tx_hash
            GetReceipt-->>Deserializer: receipt_data
            Deserializer->>Deserializer: Extract l1Fee from receipt
        end
    end
    
    Deserializer-->>GetTxByHash: (EvmTransaction, receipt_data)
    GetTxByHash-->>Caller: (transaction, receipt)
```

**Sources:** [rotkehlchen/chain/evm/node_inquirer.py:673-706](), [rotkehlchen/serialization/deserialize.py:568-731]()

### Block Queries

The `get_block_by_number` method returns block information with consistent formatting despite different sources:

| Data Source | Processing                                   |
|-------------|----------------------------------------------|
| Etherscan    | Returns block JSON directly with int values for timestamp, number |
| Web3         | Converts `MutableAttributeDict` to dict and converts hash to string |

**Sources:** [rotkehlchen/chain/evm/node_inquirer.py:426-455]()

### Contract Interaction

#### Contract Calls

The `call_contract` method facilitates contract method calls with fallback across nodes and indexers:

Signature:

```python
def call_contract(
    contract_address: ChecksumEvmAddress,
    abi: ABI,
    method_name: str,
    arguments: list[Any] | None = None,
    call_order: Sequence[WeightedNode] | None = None,
    block_identifier: BlockIdentifier = 'latest',
) -> Any
```

If the `web3` client is `None` (usually when calling via indexers like Etherscan), a special `_call_contract_etherscan` method is used that:

1. Encodes the contract ABI call using `contract.encode_abi()`.
2. Calls `eth_call` on the Etherscan API with the encoded transaction input.
3. Decodes the hex result into usable values.

**Sources:** [rotkehlchen/chain/evm/node_inquirer.py:520-573]()

### Balance Queries

The `get_multi_balance` method queries balances for multiple accounts efficiently by calling a specialized `BalanceScanner` contract method `ether_balances`. It batches all balances in one call, returning a dict mapping addresses to `FVal` ETH amounts (converted from Wei).

**Sources:** [rotkehlchen/chain/evm/node_inquirer.py:263-291]()

---

## Integration with Transaction Processing

### Transaction Deserialization Workflow

The `deserialize_evm_transaction` function integrates tightly with the EVM Node Inquirer:

```mermaid
graph TD
    DeserializeTx["deserialize_evm_transaction()"]
    CheckTimestamp{"timeStamp in data?"}
    CheckGasUsed{"gasUsed in data?"}
    CheckL1Fee{"Chain has L1 fees?"}
    
    GetBlock["evm_inquirer.get_block_by_number()"]
    GetReceipt["evm_inquirer.get_transaction_receipt()"]
    ExtractGasUsed["Extract gasUsed from receipt"]
    ExtractL1Fee["Extract l1Fee from receipt"]
    CheckBedrockOptimism{"Optimism pre-Bedrock upgrade?"}
    SortCallOrder["Sort call_order for official node"]
    
    DeserializeTx --> CheckTimestamp
    CheckTimestamp -->|Missing| GetBlock
    CheckTimestamp -->|Present| CheckGasUsed
    GetBlock --> CheckGasUsed
    
    CheckGasUsed -->|Missing| GetReceipt
    CheckGasUsed -->|Present| CheckL1Fee
    GetReceipt --> ExtractGasUsed
    ExtractGasUsed --> CheckL1Fee
    
    CheckL1Fee -->|Yes| CheckBedrockOptimism
    CheckBedrockOptimism -->|Yes| SortCallOrder
    SortCallOrder --> GetReceipt
```

- Missing timestamps trigger a block query to fetch timestamp.
- Missing gasUsed triggers fetching of transaction receipt.
- For L2 chains with L1 fee mechanics, receipt is fetched if L1 fee info is missing.
- For pre-Bedrock Optimism chain states, the official node is prioritized when querying.

**Sources:** [rotkehlchen/serialization/deserialize.py:501-731]()

### L2 Fee Handling Details

For Layer 2 chains (Optimism, Base, Scroll, Arbitrum One) with Layer 1 fee payments:

- The deserializer checks for the presence of `L1FeesPaid` or its variants.
- If missing but `evm_inquirer` is provided, it queries the receipt and tries to extract the `l1Fee` field.
- If receipt fetching fails, the fallback is to use the indexer's `get_l1_fee` API call.
- If both attempts fail, logs an error and defaults to zero.

**Sources:** [rotkehlchen/serialization/deserialize.py:664-693](), [rotkehlchen/externalapis/etherscan.py:422-461]()

### Receipt Storage and Retrieval

After deserialization and enrichment, receipts and transactions are stored in the database via `DBEvmTx`.

```mermaid
sequenceDiagram
    participant Deserialize
    participant EvmInquirer
    participant DBEvmTx
    
    Deserialize->>EvmInquirer: get_transaction_receipt(tx_hash)
    EvmInquirer-->>Deserialize: raw_receipt_data
    
    Note over Deserialize: Transaction and receipt objects assembled
    
    Deserialize-->>Caller: (transaction, raw_receipt_data)
    
    Caller->>DBEvmTx: add_transactions(transactions)
    Caller->>DBEvmTx: add_or_ignore_receipt_data(receipt)
```

**Sources:** [rotkehlchen/serialization/deserialize.py:568-731](), [rotkehlchen/db/evmtx.py:305-399]()

---

## Chain-Specific Implementations

While `EvmNodeInquirer` provides a generic framework, each supported chain implements a subclass customizing chain-specific parameters like pruned node test transactions, archive node balance tests, or special querying logic:

| Chain         | Class               | Notable Overrides                                  |
|---------------|---------------------|---------------------------------------------------|
| Ethereum      | `EthereumInquirer`   | Standard logic, ENS resolution                     |
| Optimism      | `OptimismInquirer`   | L1 fee handling, Bedrock upgrade awareness         |
| Arbitrum One  | `ArbitrumOneInquirer`| Uses receipt `effectiveGasPrice` for gas price     |
| Base          | `BaseInquirer`       | L1 fee handling                                     |
| Gnosis        | `GnosisInquirer`     | Special queries for withdrawals                     |
| Polygon PoS   | `PolygonPOSInquirer` | Chain-specific block time                           |
| Scroll        | `ScrollInquirer`     | L1 fee handling                                     |
| Binance Smart Chain (BSC) | `BinanceSCInquirer` | Overrides pruned and archive node check data |

**Example: Binance Smart Chain**

```python
class BinanceSCInquirer(EvmNodeInquirer):
    def _get_pruned_check_tx_hash(self) -> EVMTxHash:
        return PRUNED_NODE_CHECK_TX_HASH
    
    def _get_archive_check_data(self) -> tuple[ChecksumEvmAddress, int, FVal]:
        return (
            ARCHIVE_NODE_CHECK_ADDRESS,
            ARCHIVE_NODE_CHECK_BLOCK,
            ARCHIVE_NODE_CHECK_EXPECTED_BALANCE,
        )
```

**Sources:** [rotkehlchen/chain/binance_sc/node_inquirer.py:31-66]()

---

## Testing and Reliability

### VCR Cassette-Based Testing

Tests rely extensively on VCR.py to record and replay HTTP API interactions, ensuring stable and repeatable tests for network-dependent queries.

Example of a receipt fetch test with recorded HTTP interaction:

```python
@pytest.mark.vcr(filter_query_parameters=['apikey'])
@pytest.mark.parametrize(*ETHEREUM_TEST_PARAMETERS)
def test_get_transaction_receipt(ethereum_inquirer, call_order):
    tx_hash = deserialize_evm_tx_hash('0x12d474b6...')
    result = ethereum_inquirer.get_transaction_receipt(tx_hash)
    assert result['blockHash'] == '0x6f3a7838...'
```

### Node Connection Testing

Tests include configurations to simulate multiple node setups including:

- Pruned and archive nodes together.
- Infura and Etherscan integration.
- Node connectivity with failover mechanisms.

These validate that pruned nodes are skipped when querying historical data and the fallback nodes succeed.

**Sources:** [rotkehlchen/tests/unit/test_ethereum_inquirer.py:49-75](), [rotkehlchen/tests/utils/ethereum.py:126-134](), [rotkehlchen/tests/utils/ethereum.py:159-182]()

---

# Summary

The `EvmNodeInquirer` class and supporting modules enable Rotki to interact robustly with the EVM blockchain ecosystem by managing:

- Multiple RPC nodes with metadata and connection priorities.
- Automatic detection of node pruning and archive capabilities.
- Query dispatching with fallback logic respecting node capabilities.
- Integration with well-known external indexers like Etherscan, Blockscout, and Routescan.
- Diverse query support for blocks, transactions, receipts, logs, balances, and contract calls.
- Seamless integration into transaction deserialization and storage pipelines.
- Extensibility to multiple EVM chains via subclassing and chain-specific overrides.

This design ensures reliable, performant, and extensible blockchain data acquisition in the face of heterogeneous data sources and node limitations.

**Sources:** Comprehensive coverage of
- [rotkehlchen/chain/evm/node_inquirer.py](rotkehlchen/chain/evm/node_inquirer.py:1-262)  
- [rotkehlchen/chain/evm/types.py](rotkehlchen/chain/evm/types.py:30-94)  
- [rotkehlchen/chain/evm/transactions.py](rotkehlchen/chain/evm/transactions.py:120-700)  
- [rotkehlchen/serialization/deserialize.py](rotkehlchen/serialization/deserialize.py:500-732)  
- [rotkehlchen/externalapis/etherscan.py](rotkehlchen/externalapis/etherscan.py:40-177)  
- [rotkehlchen/externalapis/blockscout.py](rotkehlchen/externalapis/blockscout.py:45-150)  
- [rotkehlchen/chain/binance_sc/node_inquirer.py:31-66]()  
- [rotkehlchen/tests/unit/test_ethereum_inquirer.py](rotkehlchen/tests/unit/test_ethereum_inquirer.py:4-96)  
- [rotkehlchen/tests/utils/ethereum.py](rotkehlchen/tests/utils/ethereum.py:70-140)

---

