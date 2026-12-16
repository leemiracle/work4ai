<!-- source: DeepWiki mcp.deepwiki.com · repo rotki/rotki · extra page Transaction and Receipt Processing · fetched 2026-11-12 -->

# Transaction and Receipt Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rotkehlchen/api/services/transactions.py](rotkehlchen/api/services/transactions.py)
- [rotkehlchen/chain/arbitrum_one/modules/arbitrum_one_bridge/decoder.py](rotkehlchen/chain/arbitrum_one/modules/arbitrum_one_bridge/decoder.py)
- [rotkehlchen/chain/arbitrum_one/types.py](rotkehlchen/chain/arbitrum_one/types.py)
- [rotkehlchen/chain/ethereum/modules/arbitrum_one_bridge/decoder.py](rotkehlchen/chain/ethereum/modules/arbitrum_one_bridge/decoder.py)
- [rotkehlchen/chain/evm/node_inquirer.py](rotkehlchen/chain/evm/node_inquirer.py)
- [rotkehlchen/chain/evm/transactions.py](rotkehlchen/chain/evm/transactions.py)
- [rotkehlchen/data_migrations/migrations/migration_24.py](rotkehlchen/data_migrations/migrations/migration_24.py)
- [rotkehlchen/db/arbitrum_one_tx.py](rotkehlchen/db/arbitrum_one_tx.py)
- [rotkehlchen/db/evmtx.py](rotkehlchen/db/evmtx.py)
- [rotkehlchen/db/internal_tx_conflicts.py](rotkehlchen/db/internal_tx_conflicts.py)
- [rotkehlchen/externalapis/blockscout.py](rotkehlchen/externalapis/blockscout.py)
- [rotkehlchen/externalapis/etherscan.py](rotkehlchen/externalapis/etherscan.py)
- [rotkehlchen/externalapis/etherscan_like.py](rotkehlchen/externalapis/etherscan_like.py)
- [rotkehlchen/externalapis/routescan.py](rotkehlchen/externalapis/routescan.py)
- [rotkehlchen/serialization/deserialize.py](rotkehlchen/serialization/deserialize.py)
- [rotkehlchen/tasks/internal_tx_conflicts.py](rotkehlchen/tasks/internal_tx_conflicts.py)
- [rotkehlchen/tests/api/test_evm_transactions.py](rotkehlchen/tests/api/test_evm_transactions.py)
- [rotkehlchen/tests/api/test_internal_tx_conflicts.py](rotkehlchen/tests/api/test_internal_tx_conflicts.py)
- [rotkehlchen/tests/external_apis/test_blockscout.py](rotkehlchen/tests/external_apis/test_blockscout.py)
- [rotkehlchen/tests/external_apis/test_etherscan.py](rotkehlchen/tests/external_apis/test_etherscan.py)
- [rotkehlchen/tests/external_apis/test_routescan.py](rotkehlchen/tests/external_apis/test_routescan.py)
- [rotkehlchen/tests/integration/test_transactions.py](rotkehlchen/tests/integration/test_transactions.py)
- [rotkehlchen/tests/unit/decoders/test_arbitrum_one_bridge.py](rotkehlchen/tests/unit/decoders/test_arbitrum_one_bridge.py)
- [rotkehlchen/tests/unit/test_ethereum_inquirer.py](rotkehlchen/tests/unit/test_ethereum_inquirer.py)
- [rotkehlchen/tests/unit/test_evm_transactions.py](rotkehlchen/tests/unit/test_evm_transactions.py)
- [rotkehlchen/tests/unit/test_internal_tx_conflicts.py](rotkehlchen/tests/unit/test_internal_tx_conflicts.py)
- [rotkehlchen/tests/utils/ethereum.py](rotkehlchen/tests/utils/ethereum.py)
- [rotkehlchen/utils/misc.py](rotkehlchen/utils/misc.py)

</details>



This page documents the detailed mechanisms in Rotki for deserializing transactions, fetching transaction receipts, processing layer 2 (L2) fees related to their L1 origins, and storing all related data efficiently in the database. It focuses on EVM-compatible chains and their integration with external indexers and RPC nodes. The scope covers key classes and functions orchestrating the flow, error handling, caching strategies, and data storage.

---

## Overview

Rotki processes on-chain transaction data primarily by querying blockchain nodes (via JSON-RPC) and Etherscan-like indexer APIs. Transactions are fetched for given addresses over defined time or block ranges, deserialized into internal Python objects, receipts are fetched in batches, and L2-specific logic is applied to handle chain fee attributions. The processed transactions and receipts are stored in a dedicated database table, and subsequent decoding transforms them into meaningful history events.

Main components involved:

- **`EvmTransactions`**: Coordinates querying, fetching receipts, and database updates.
- **`EvmNodeInquirer`**: Queries blockchain nodes and indexers like Etherscan, Blockscout, Routescan.
- **`DBEvmTx`**: Handles storage of transactions, receipts, internal transactions, and indexing in the database.
- **Deserialization utils**: Transform raw JSON or RPC responses into typed Python objects.
- **L2 fee handling**: Processes L2 (optimistic or zk) fees along with their corresponding L1 transactions.
- **Locking and messaging**: Protects concurrent transaction queries per address and communicates progress.

Sources:  
[rotkehlchen/chain/evm/transactions.py:124-261]()  
[rotkehlchen/serialization/deserialize.py:8-99]()  
[rotkehlchen/db/evmtx.py:70-159]()  
[rotkehlchen/externalapis/etherscan.py:73-180]()  
[rotkehlchen/chain/evm/node_inquirer.py:120-180]()

---

## Transaction Deserialization

### Core deserialization function

Raw transaction JSON objects (from RPC nodes or APIs) are transformed into fully typed and validated Python objects of type `EvmTransaction` by the function `deserialize_evm_transaction`. This function validates fields such as addresses, block numbers, timestamps, gas values, and input data.

```python
def deserialize_evm_transaction(
        transaction_data: dict[str, Any],
        error_location: str,
        chain_id: ChainID,
) -> EvmTransaction:
    # Validates and extracts fields, casting and checks for correctness.
    # Calls helpers like deserialize_evm_address, deserialize_timestamp.
    ...
```

Key points:

- Timestamps are deserialized from block timestamps or provided directly.
- Addresses (`from_address` and `to_address`) are validated checksummed addresses.
- Numeric fields such as gas, gasPrice, and value are read as integers or converted from hex.
- Some fields like input data are decoded from hex to bytes.
- Nonce and block number are required and validated.
- The chain ID is embedded in the `EvmTransaction` object.

This deserialization ensures consistent typed transaction objects are created from raw inputs.

Sources: [rotkehlchen/serialization/deserialize.py:50-90]()

---

## Transaction Receipt Fetching and Processing

### Receipt Batching

Fetching transaction receipts individually is slow and inefficient. Rotki fetches receipts in batches. The constant `RECEIPTS_QUERY_BATCH_SIZE` (value 25) defines how many receipts to fetch in one batch JSON-RPC call to avoid overwhelming public nodes.

### Main Method: `_batch_ensure_evm_txns_in_db`

Within `EvmTransactions` the core method `_batch_ensure_evm_txns_in_db` ensures that for all given transaction hashes there exists both the transaction and receipt data in the database.

Process:

1. **Deduplicate tx hashes**, detect a special genesis transaction hash (`GENESIS_HASH`).
2. Query the database for existing transactions and receipts for given hashes.
3. For those missing in DB:
   - Fetch the raw transaction info via node or indexer.
   - Deserialize and add them to the DB table.
4. For missing receipts:
   - Fetch in batches from the node RPC.
   - Normalize the result, convert hex fields to integers.
   - Store the receipts in the DB.
5. Return a mapping of tx hashes to timestamps, and the list of newly inserted tx hashes.

The method handles concurrency locking per address and synchronization messages to the UI for progress updates.

```mermaid
flowchart TD
    A[Input: List of tx hashes] --> B[Check if GENESIS_HASH present]
    B --> C[Query DB for existing txs + receipts]
    C --> D[Identify missing tx hashes]
    D --> E[Fetch missing transactions from RPC/indexer]
    E --> F[Deserialize + store in DB]
    F --> G[Identify missing receipts]
    G --> H[Batch fetch receipts RPC calls]
    H --> I[Deserialize + store receipts]
    I --> J[Return timestamp map + new inserts]
```

Sources:  
[rotkehlchen/chain/evm/transactions.py:140-210]()  
[rotkehlchen/db/evmtx.py:70-150]()

### Receipt Deserialization and Storage

Receipts contain details such as:

- Transaction hash
- Block number and block hash
- Status (success or failure)
- Gas used and effective gas price
- Contract creation address (if any)
- Logs emitted by the transaction

Rotki converts raw receipt JSON into `EvmTxReceipt` Python objects (imported from `rotkehlchen.chain.evm.structures`), ensuring numerical fields are converted from hex strings to integers. Receipts are stored in the `evm_tx_receipts` database table with associated logs linked.

---

## L2 Fee Handling

Some L2 chains (e.g., Optimism, Arbitrum, Base) pay fees on the underlying L1 chain. Rotki tracks these fees to:

- Attribute L1 chain costs properly to L2 activity.
- Help produce accurate accounting and tax reporting.

### L2 Chains with Associated L1 Fees

The set `L2_CHAINIDS_WITH_L1_FEES` lists chain IDs of those L2 chains for which special fee handling applies.

Source example in deserialization:

```python
def deserialize_evm_transaction(
        ...
        if chain_id in L2_CHAINIDS_WITH_L1_FEES:
            l2_tx = L2WithL1FeesTransaction(...)
    ...
```

### Fee Retrieval

During receipt processing, Rotki fetches and associates any L1 corresponding fee transactions with the L2 transaction. This is implemented in methods inside `EvmTransactions` and related classes.

---

## Database Storage

### `DBEvmTx` Class

The `DBEvmTx` class encapsulates all database operations related to EVM transactions, receipts, internal transactions, and mappings.

Key methods:

- `add_transactions`: Adds new `EvmTransaction` objects to the `evm_transactions` table.
- `add_or_ignore_receipt_data`: Adds receipt data parsed into `EvmTxReceipt` objects.
- `add_internal_transactions`: Stores internal (trace) transactions associated with a parent tx hash.
- `delete_transactions`: Deletes transactions by address and chain.
- `get_transactions`: Queries stored transactions with various filters.

Transactions and their receipts are stored efficiently with unique constraints on transaction hash + chain. Address-to-transaction association is maintained to enable address-level querying.

```mermaid
classDiagram
    class DBEvmTx {
        +add_transactions(write_cursor, evm_transactions, relevant_address)
        +add_or_ignore_receipt_data(write_cursor, chain_id, receipt_data)
        +add_internal_transactions(write_cursor, chain_id, internal_transactions)
        +delete_transactions(write_cursor, address, chain)
        +get_transactions(cursor, filter_query)
    }
```

The database also stores flags for spam transactions and whether a transaction has been decoded.

Sources:  
[rotkehlchen/db/evmtx.py:65-155]()

---

## Concurrency and Messaging

To avoid race conditions in querying transactions and to provide UI feedback, the `EvmTransactions` class applies:

- **Per address locking** via dictionary of locks keyed by the address.
- **Scoped locking** when fetching or adding transactions and receipts.
- **Transaction status messages** sent via the `msg_aggregator` to inform the frontend of query progress.

This prevents duplicate queries and ensures transaction status reflects up-to-date progress, improving user experience.

Sources:  
[rotkehlchen/chain/evm/transactions.py:80-122]()

---

## Summary Flow of Transaction and Receipt Processing

```mermaid
flowchart TD
    A[Request transactions for address + range] --> B[EvmTransactions._query_and_save_transactions_for_range]
    B --> C[Check DB for existing txs and receipts]
    C --> D[Fetch missing transactions from EVM node/indexers]
    D --> E[Deserialize transactions]
    E --> F[Add transactions to DB]
    F --> G[Identify missing receipts]
    G --> H[Batch fetch receipts from RPC]
    H --> I[Deserialize receipts]
    I --> J[Add receipts to DB]
    J --> K[Notify UI, mark chains dirty]
    K --> L[Handle L2 fees transactions and link]
    L --> M[Return tx hashes and timestamps to caller]
```

---

## Representative Code Entities and Flow Mapping

```mermaid
flowchart TD
    UserAPI["API Calls or Background Tasks"] --> EvmTransactions[EvmTransactions Class]
    EvmTransactions --> _batch_ensure_evm_txns_in_db["_batch_ensure_evm_txns_in_db()"]
    _batch_ensure_evm_txns_in_db --> DBEvmTx_DB["DBEvmTx (DB Storage)"]
    _batch_ensure_evm_txns_in_db --> EvmNodeInquirer["EvmNodeInquirer (Node Queries)"]
    _batch_ensure_evm_txns_in_db --> Deserialize["deserialize_evm_transaction()"]
    _batch_ensure_evm_txns_in_db --> ReceiptFetch["RPC Batch Receipt Fetch"]
    ReceiptFetch --> DeserializeReceipt["deserialize raw receipt"]
    DBEvmTx_DB --> TransactionStorage["Stores tx + receipt data in DB"]

    subgraph External APIs
        EtherscanAPI["Etherscan API implementation"]
        BlockscoutAPI["Blockscout API implementation"]
    end

    EvmNodeInquirer --> EtherscanAPI
    EvmNodeInquirer --> BlockscoutAPI
```

---

## Integration with External Indexers and Nodes

Rotki queries multiple indexers (Etherscan, Blockscout, Routescan) and RPC nodes via the `EvmNodeInquirer` abstraction. This allows:

- Fallback if one indexer is unavailable or stale.
- Race conditions mitigated by cached date ranges.
- Rate limits honored per indexer.
- Efficient log queries and transaction retrieval.

Receipts are exclusively fetched from RPC nodes due to their detailed data requirements.

Sources:  
[rotkehlchen/chain/evm/node_inquirer.py:120-180], [rotkehlchen/chain/evm/transactions.py:140-210]()

---

## Error Handling and Rate Limit Management

- **Rate limits** for indexers are managed by `TokenBucket` rate limiters.
- Errors such as `RemoteError` and `RequestTooLargeError` are handled gracefully, marking queries as failed or retrying with smaller range splits.
- When the API key tier changes (e.g., for Etherscan), rate limits adapt dynamically.
- Receipts that fail RPC queries cause `RemoteError` and may be retried.

Sources:  
[rotkehlchen/externalapis/etherscan.py:129-178](), [rotkehlchen/chain/evm/node_inquirer.py:140-180]()

---

## Summary Table: Key Classes in Transaction & Receipt Processing

| Class / Function                        | Responsibility                                      | Location                                  |
|---------------------------------------|----------------------------------------------------|-------------------------------------------|
| `EvmTransactions`                     | High-level orchestration of tx querying/fetching  | `rotkehlchen/chain/evm/transactions.py`  |
| `_batch_ensure_evm_txns_in_db`        | Main method to ensure txs + receipts in DB         | `rotkehlchen/chain/evm/transactions.py`  |
| `deserialize_evm_transaction`          | Convert raw JSON->`EvmTransaction`                  | `rotkehlchen/serialization/deserialize.py` |
| `DBEvmTx`                             | DB storage/retrieval of transactions + receipts   | `rotkehlchen/db/evmtx.py`                 |
| `EvmNodeInquirer`                      | Queries to blockchain nodes/indexer APIs           | `rotkehlchen/chain/evm/node_inquirer.py` |
| `Etherscan` (and variants)            | External API interaction for tx data                | `rotkehlchen/externalapis/etherscan.py`  |

---

# End of Section 4.2.3 "Transaction and Receipt Processing"  

Sources:  
- rotkehlchen/chain/evm/transactions.py:69-210  
- rotkehlchen/db/evmtx.py:65-155  
- rotkehlchen/serialization/deserialize.py:8-99  
- rotkehlchen/externalapis/etherscan.py:73-180  
- rotkehlchen/chain/evm/node_inquirer.py:120-180

---

