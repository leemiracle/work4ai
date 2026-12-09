<!-- source: DeepWiki mcp.deepwiki.com · repo pachyderm/pachyderm · page 7 Transactions · fetched 2026-11-28 -->

# Transactions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/enterprise/enterprise.pb.go](src/enterprise/enterprise.pb.go)
- [src/enterprise/enterprise.proto](src/enterprise/enterprise.proto)
- [src/internal/config/config.pb.go](src/internal/config/config.pb.go)
- [src/internal/config/config.proto](src/internal/config/config.proto)
- [src/internal/testutil/BUILD.bazel](src/internal/testutil/BUILD.bazel)
- [src/server/auth/server/testing/BUILD.bazel](src/server/auth/server/testing/BUILD.bazel)
- [src/server/auth/server/testing/config_test.go](src/server/auth/server/testing/config_test.go)
- [src/server/auth/server/testing/oidc_test.go](src/server/auth/server/testing/oidc_test.go)
- [src/server/config/cmds.go](src/server/config/cmds.go)
- [src/server/config/cmds_test.go](src/server/config/cmds_test.go)
- [src/server/enterprise/cmds/cmds.go](src/server/enterprise/cmds/cmds.go)
- [src/server/enterprise/server/api_server.go](src/server/enterprise/server/api_server.go)
- [src/server/license/cmds/cmds.go](src/server/license/cmds/cmds.go)
- [src/server/license/server/api_server.go](src/server/license/server/api_server.go)
- [src/server/transaction/cmds/cmds.go](src/server/transaction/cmds/cmds.go)
- [src/server/transaction/cmds/cmds_test.go](src/server/transaction/cmds/cmds_test.go)
- [src/server/transaction/server/api_server.go](src/server/transaction/server/api_server.go)

</details>



Pachyderm's transaction system enables users to group multiple operations into a single atomic unit. This ensures that a series of related operations either all succeed or all fail together, maintaining data consistency. Transactions are particularly useful when creating interdependent objects like repositories, branches, and pipelines.

## Purpose and Scope

This document explains Pachyderm's transaction system, including its architecture, commands, workflows, and usage patterns. It covers:

- Transaction concepts and capabilities
- Transaction lifecycle and state management
- Transaction CLI commands
- Transaction API architecture
- Best practices for using transactions

## Transaction Concepts

Transactions in Pachyderm allow you to batch together multiple operations and execute them atomically. This is particularly useful when you need to create dependent objects or make coordinated changes across multiple Pachyderm resources.

### Supported Operations

The following operations can be included in transactions:

- Repository operations: create repo, delete repo
- Commit operations: start commit, finish commit, delete commit
- Branch operations: create branch, delete branch
- Pipeline operations: create pipeline, update pipeline

When a transaction is active, any of these commands are stored in the transaction rather than being executed immediately. This allows you to build up a series of operations and then execute them together.

Sources: [src/server/transaction/cmds/cmds.go:30-44]()

### Transaction Architecture

```mermaid
graph TD
    Client["Client Application"]
    Pachctl["pachctl CLI"]
    TransactionService["Transaction Service"]
    ConfigStore["Client Config Store"]
    DB[(PostgreSQL Database)]
    
    Client -->|"Uses"| Pachctl
    Pachctl -->|"1. Start Transaction"| TransactionService
    Pachctl -->|"2. Store Transaction ID"| ConfigStore
    TransactionService -->|"Create Transaction Record"| DB
    
    Pachctl -->|"3. Issue Commands\n(while transaction active)"| TransactionService
    TransactionService -->|"Append to Transaction"| DB
    
    Pachctl -->|"4. Finish Transaction"| TransactionService
    TransactionService -->|"Execute Commands Atomically"| OtherServices
    
    subgraph "Other Services"
        OtherServices["PFS, PPS, etc."]
    end
```

Sources: [src/server/transaction/server/api_server.go:1-83](), [src/server/transaction/cmds/cmds.go:18-296]()

## Transaction Lifecycle

### Transaction States and Flow

```mermaid
stateDiagram-v2
    [*] --> NoTransaction
    NoTransaction --> Active: start transaction
    
    Active --> Stopped: stop transaction
    Stopped --> Active: resume transaction
    
    Active --> [*]: finish transaction
    Active --> [*]: delete transaction
    Stopped --> [*]: delete transaction
```

A transaction in Pachyderm moves through several states:

1. **No Transaction** - No active transaction is in progress
2. **Active** - A transaction has been started and is actively collecting operations
3. **Stopped** - A transaction has been stopped (paused) and operations are no longer collected

From any state with an existing transaction, you can either finish the transaction (executing all operations) or delete it (discarding all operations).

Sources: [src/server/transaction/cmds/cmds.go:83-176](), [src/server/transaction/cmds/cmds.go:268-295]()

### Transaction Storage

Transactions are stored in two places:

1. **Server-side**: Transaction information, including all pending operations, is stored in PostgreSQL. Each transaction has a unique ID.

2. **Client-side**: The active transaction ID is stored in the Pachyderm user's configuration. This allows the `pachctl` CLI to know which transaction to append operations to.

```mermaid
graph TD
    subgraph "Client Configuration"
        ClientConfig["Context"]
        ActiveTransaction["active_transaction field\n(stores transaction ID)"]
    end
    
    subgraph "Server Storage"
        DB[(PostgreSQL)]
        TransactionTable["Transaction Records\n(ID, operations, status)"]
    end
    
    ClientConfig --> ActiveTransaction
    ActiveTransaction -->|"References"| TransactionTable
    DB -->|"Contains"| TransactionTable
```

Sources: [src/internal/config/config.proto:70-73](), [src/internal/config/config.pb.go:410-428]()

## Transaction Commands

The primary interface for working with transactions is through the `pachctl` command-line tool.

### Basic Transaction Workflow

Here's the typical workflow for using transactions:

1. Start a transaction: `pachctl start transaction`
2. Issue Pachyderm commands that will be included in the transaction
3. Finish the transaction: `pachctl finish transaction`

### Transaction Command Reference

| Command | Description |
|---------|-------------|
| `pachctl start transaction` | Starts a new transaction |
| `pachctl stop transaction` | Stops collecting operations in the current transaction |
| `pachctl resume transaction <ID>` | Sets an existing transaction as active |
| `pachctl finish transaction [ID]` | Executes all operations in the transaction |
| `pachctl delete transaction [ID]` | Cancels and deletes the transaction |
| `pachctl inspect transaction [ID]` | Shows details about the transaction |
| `pachctl list transaction` | Lists all existing transactions |

Sources: [src/server/transaction/cmds/cmds.go:48-295]()

## Transaction API Architecture

The transaction system consists of client and server components:

```mermaid
graph TD
    subgraph "Client Components"
        PachctlCLI["pachctl CLI"]
        ConfigFile["~/.pachyderm/config.json"]
    end
    
    subgraph "Server Components"
        APIServer["Transaction API Server"]
        Driver["Transaction Driver"]
        PG[(PostgreSQL)]
    end
    
    subgraph "Other Pachyderm Services"
        PFS["PFS Service"]
        PPS["PPS Service"]
    end
    
    PachctlCLI -->|"1. Start Transaction"| APIServer
    APIServer -->|"2. Create Transaction"| Driver
    Driver -->|"3. Store Transaction"| PG
    
    PachctlCLI -->|"4. Store txn ID"| ConfigFile
    PachctlCLI -->|"5. Add Operations"| APIServer
    APIServer -->|"6. Append Operations"| Driver
    Driver -->|"7. Update Transaction"| PG
    
    PachctlCLI -->|"8. Finish Transaction"| APIServer
    APIServer -->|"9. Execute Operations"| Driver
    Driver -->|"10. Execute Operations"| PFS
    Driver -->|"11. Execute Operations"| PPS
```

### API Server Implementation

The transaction API server implements the following methods:

- `BatchTransaction`: Executes multiple operations in a single request
- `StartTransaction`: Creates a new transaction
- `InspectTransaction`: Retrieves information about a transaction
- `DeleteTransaction`: Deletes a transaction
- `ListTransaction`: Lists all transactions
- `FinishTransaction`: Executes all operations in a transaction
- `AppendRequest`: Adds an operation to an existing transaction

Sources: [src/server/transaction/server/api_server.go:18-83]()

## Transaction State Management

Transactions are tied to the client context configuration. Each Pachyderm context can have an active transaction, which is stored in the `active_transaction` field of the context configuration.

```mermaid
graph TD
    subgraph "Config File Structure"
        Config["Config"]
        ConfigV2["ConfigV2"]
        Contexts["Contexts Map"]
        ActiveContext["Active Context"]
        Context["Context"]
        ActiveTransaction["active_transaction field"]
    end
    
    Config -->|"Contains"| ConfigV2
    ConfigV2 -->|"Contains"| Contexts
    ConfigV2 -->|"References"| ActiveContext
    Contexts -->|"Contains"| Context
    Context -->|"Contains"| ActiveTransaction
```

When a transaction is started, the transaction ID is stored in the active context's `active_transaction` field. This allows commands to automatically add operations to the active transaction until it is finished or deleted.

Sources: [src/internal/config/config.proto:70-73](), [src/internal/config/config.pb.go:410-428]()

## Usage Examples

### Basic Transaction Example

```bash
# Start a transaction
pachctl start transaction

# Create a repo and branch (these operations are collected but not executed)
pachctl create repo myrepo
pachctl create branch myrepo@mybranch

# Finish the transaction (executing both operations atomically)
pachctl finish transaction
```

### Transaction with Stop and Resume

```bash
# Start a transaction
pachctl start transaction

# Add some operations
pachctl create repo repo1

# Stop the transaction (pause collecting operations)
pachctl stop transaction

# Operations here are executed immediately (not part of the transaction)
pachctl create repo temp-repo

# Resume the transaction
pachctl resume transaction <transaction-id>

# Add more operations to the transaction
pachctl create repo repo2

# Finish the transaction (only repo1 and repo2 are created atomically)
pachctl finish transaction
```

Sources: [src/server/transaction/cmds/cmds_test.go:16-49]()

## Best Practices

1. **Keep transactions focused** - Include only logically related operations that need to be executed atomically.

2. **Avoid long-running transactions** - Transactions tie up resources and can lead to conflicts if they remain open too long.

3. **Inspect before finishing** - Use `pachctl inspect transaction` to verify the operations that will be executed.

4. **Handle errors appropriately** - If a transaction fails, understand which operations succeeded and which failed.

5. **Clean up unused transactions** - Delete transactions that are no longer needed to avoid cluttering your environment.

## Conclusion

Pachyderm's transaction system provides a powerful way to ensure atomicity and consistency when performing multiple operations. By grouping related operations together, you can maintain a consistent state in your data pipelines and avoid partial updates that might lead to inconsistency.

---

