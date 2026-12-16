<!-- source: DeepWiki mcp.deepwiki.com · repo apple/foundationdb · page 8 Command Line Interface · fetched 2026-11-19 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/sphinx/source/administration.rst](documentation/sphinx/source/administration.rst)
- [documentation/sphinx/source/backups.rst](documentation/sphinx/source/backups.rst)
- [documentation/sphinx/source/building-cluster.rst](documentation/sphinx/source/building-cluster.rst)
- [documentation/sphinx/source/command-line-interface.rst](documentation/sphinx/source/command-line-interface.rst)
- [documentation/sphinx/source/configuration.rst](documentation/sphinx/source/configuration.rst)
- [documentation/sphinx/source/disk-snapshot-backup.rst](documentation/sphinx/source/disk-snapshot-backup.rst)
- [documentation/sphinx/source/time-series.rst](documentation/sphinx/source/time-series.rst)
- [documentation/sphinx/source/tls.rst](documentation/sphinx/source/tls.rst)
- [fdbbackup/backup.cpp](fdbbackup/backup.cpp)
- [fdbcli/BulkDumpCommand.cpp](fdbcli/BulkDumpCommand.cpp)
- [fdbcli/BulkLoadCommand.cpp](fdbcli/BulkLoadCommand.cpp)
- [fdbcli/ConfigureCommand.cpp](fdbcli/ConfigureCommand.cpp)
- [fdbcli/FileConfigureCommand.cpp](fdbcli/FileConfigureCommand.cpp)
- [fdbcli/fdbcli.cpp](fdbcli/fdbcli.cpp)
- [fdbcli/include/fdbcli/fdbcli.h](fdbcli/include/fdbcli/fdbcli.h)
- [fdbcli/tests/fdbcli_tests.py](fdbcli/tests/fdbcli_tests.py)
- [fdbclient/FileBackupAgent.cpp](fdbclient/FileBackupAgent.cpp)
- [fdbclient/ManagementAPI.cpp](fdbclient/ManagementAPI.cpp)
- [fdbclient/include/fdbclient/BackupAgent.h](fdbclient/include/fdbclient/BackupAgent.h)
- [fdbclient/include/fdbclient/GenericManagementAPI.h](fdbclient/include/fdbclient/GenericManagementAPI.h)
- [fdbclient/include/fdbclient/ManagementAPI.h](fdbclient/include/fdbclient/ManagementAPI.h)
- [fdbrpc/Net2FileSystem.cpp](fdbrpc/Net2FileSystem.cpp)
- [fdbrpc/include/fdbrpc/Net2FileSystem.h](fdbrpc/include/fdbrpc/Net2FileSystem.h)
- [fdbserver/fdbserver.cpp](fdbserver/fdbserver.cpp)
- [fdbserver/kvstore/FDBExecHelper.cpp](fdbserver/kvstore/FDBExecHelper.cpp)
- [fdbserver/kvstore/include/fdbserver/kvstore/FDBExecHelper.h](fdbserver/kvstore/include/fdbserver/kvstore/FDBExecHelper.h)
- [fdbserver/worker/include/fdbserver/worker/Worker.h](fdbserver/worker/include/fdbserver/worker/Worker.h)
- [tests/argument_parsing/test_argument_parsing.py](tests/argument_parsing/test_argument_parsing.py)

</details>



The FoundationDB Command Line Interface (CLI), called `fdbcli`, is a tool for interacting with and administering FoundationDB clusters. It provides capabilities for monitoring cluster status, configuring database settings, reading and writing data, and performing various administrative tasks.

For detailed information on specific commands, see [CLI Commands](#8.1). For an in-depth look at how to retrieve and interpret status and metrics, see [Status and Metrics](#8.2).

## Architecture

The CLI is a client application that communicates with the FoundationDB cluster using the client API. It processes user commands, translates them into appropriate API calls, and displays results.

### CLI Interaction with FoundationDB Cluster

```mermaid
graph TD
    User(["User"]) -- "Commands" --> CLI["fdbcli"]
    CLI -- "API Calls" --> ClientAPI["MultiVersionApi"]
    ClientAPI -- "Network Requests" --> NativeAPI["NativeAPI/DatabaseContext"]
    NativeAPI -- "Transaction Operations" --> Transaction["Transaction"]
    Transaction -- "TxnGet/TxnCommit" --> CommitProxy["Commit Proxy"]
    Transaction -- "GetReadVersion" --> GRVProxy["GRV Proxy"]
    Transaction -- "TxnGet" --> StorageServer["Storage Server"]
    CommitProxy -- "Commits" --> TLog["Transaction Log"]
    CommitProxy -- "Resolve" --> Resolver["Resolver"]
    GRVProxy -- "GetReadVersion" --> Master["Master"]
    TLog -- "Durable" --> StorageServer
```

Sources: [fdbcli/fdbcli.cpp:76-80](), [fdbcli/fdbcli.cpp:766-779]()

### CLI Command Processing

```mermaid
graph TD
    Main["cli_main"] --> CommandParser["parseLine"]
    CommandParser --> CommandFactory["CommandFactory"]
    CommandFactory --> CommandHandlers["Command Handlers (Actors)"]
    CommandHandlers --> TransactionManagement["getTransaction"]
    CommandHandlers --> SpecialKeySpace["SpecialKeySpace Operations"]
    CommandHandlers --> NormalKeys["Normal Key Operations"]
    TransactionManagement --> FDBOptions["FdbOptions.apply"]
    FDBOptions --> FDBTransaction["ITransaction"]
    SpecialKeySpace --> FDBTransaction
    NormalKeys --> FDBTransaction
    FDBTransaction --> ResultDisplay["Result Display"]
```

Sources: [fdbcli/fdbcli.cpp:766-779](), [fdbcli/fdbcli.cpp:514-621](), [fdbcli/fdbcli.cpp:157-332]()

## Invocation

You can invoke the CLI by typing `fdbcli` at the command line:

```
$ fdbcli
Using cluster file '/etc/foundationdb/fdb.cluster'.

The database is available.

Welcome to the fdbcli. For help, type `help'.
fdb>
```

By default, `fdbcli` connects to the cluster specified in the default cluster file (typically `/etc/foundationdb/fdb.cluster` on Linux) [documentation/sphinx/source/administration.rst:86-90](). You can specify a different cluster file using the `-C` option [documentation/sphinx/source/administration.rst:99]().

## Command Line Options

The CLI supports various command-line options to control its behavior, such as specifying the cluster file, enabling tracing, or executing commands directly.

| Option | Description |
|--------|-------------|
| `-C CONNFILE, --cluster-file CONNFILE` | Path to the cluster file |
| `--log` | Enables trace file logging |
| `--log-dir PATH` | Output directory for trace files |
| `--log-group LOG_GROUP` | Sets the LogGroup field for traces |
| `--trace-format FORMAT` | Format of log files (xml or json) |
| `--exec CMDS` | Executes semicolon-separated commands and exits |
| `--no-status` | Disables initial status check |
| `--no-hints` | Disables CLI hints |
| `--api-version VERSION` | API version to use |
| `--memory LIMIT` | Resident memory limit (defaults to 8GiB) |
| `--use-future-protocol-version` | Use simulated future protocol version (testing only) |
| `--debug-tls` | Prints TLS configuration and certificate chain |
| `--knob-KNOBNAME KNOBVALUE` | Changes a knob option |
| `-v, --version` | Prints version information |
| `-h, --help` | Displays help information |

Sources: [fdbcli/fdbcli.cpp:82-134](), [fdbcli/fdbcli.cpp:471-507](), [fdbcli/fdbcli.cpp:937-966]()

## Transaction Modes

The CLI operates in two transaction modes:

1.  **Autocommit Mode** (default): Each command executes in its own transaction and automatically commits.
2.  **Transaction Mode**: Begin a transaction with `begin`, execute multiple operations, and commit with `commit`.

## Commands

The `fdbcli` tool provides a comprehensive set of commands for managing and interacting with a FoundationDB cluster. These commands cover data manipulation, configuration changes, cluster management, and status monitoring. For a complete list and detailed descriptions of each command, see [CLI Commands](#8.1).

## Escaping Keys and Values

When specifying keys or values in the CLI, special characters may need to be escaped:

-   **Spaces**: Either enclose in quotes (`"key with spaces"`), prefix with backslash (`key\ with\ spaces`), or use hex encoding (`\x20`)
-   **Quotation marks**: Precede with backslash (`\"`)
-   **Binary data**: Encode each byte as a two-digit hex value with `\x` prefix (e.g., `\x0A\x00\x00\x00` for a 32-bit integer 10)
-   **UTF-8 characters**: Can be encoded using `\uNNNN` format

The CLI displays keys and values with non-printable characters and spaces encoded as two-digit hex bytes.

Sources: [fdbcli/fdbcli.cpp:334-351](), [fdbcli/fdbcli.cpp:353-469](), [fdbcli/fdbcli.cpp:510-512]()

## Special Key Space

The CLI uses a special key space (keys prefixed with `\xff\xff`) for many operations. This keyspace is used to store and retrieve system metadata and configuration, providing an interface to cluster management functionality.

-   Status information: `\xff\xff/status/json`
-   Configuration: `\xff\xff/configuration/*`
-   Process exclusion: `\xff\xff/management/excluded/*`
-   Worker interfaces: `\xff\xff/worker_interfaces/*`
-   Maintenance zone: `\xff\xff/maintenance/*`
-   Process class: `\xff\xff/process_class/*`
-   Consistency check: `\xff\xff/consistency_check/*`

These special keys provide an interface to cluster management functionality and are used internally by many CLI commands.

Sources: [fdbcli/include/fdbcli/fdbcli.h:104-137]()

## Status and Metrics

The `status` command is a crucial tool for monitoring the health and performance of a FoundationDB cluster. It provides a snapshot of the cluster's operational state, including process information, replication status, data distribution, and performance metrics. For a detailed explanation of the `status` command and the various metrics it provides, see [Status and Metrics](#8.2).

```mermaid
graph TD
    StatusCommand["status command"] --> StatusClient["StatusClient"]
    StatusClient --> SpecialKeySpace["SpecialKeySpace"]
    SpecialKeySpace --> StatusKey["\xff\xff/status/json"]
    StatusKey --> StatusFetcher["statusFetcher"]
    StatusFetcher --> WorkerEvents["Worker Events"]
    StatusFetcher --> ProcessStatus["Process Status"]
    StatusFetcher --> CoordinatorStatus["Coordinator Status"]
    StatusFetcher --> RolesInfo["Roles Information"]
    StatusFetcher --> ClusterConfig["Cluster Configuration"]
    StatusFetcher --> JsonBuilder["JsonBuilder"]
    JsonBuilder --> StatusOutput["Status Output"]
```

Sources: [fdbclient/StatusClient.h](), [fdbclient/Schemas.cpp:20-573]()

## Examples

### Basic Data Operations

```
# Set a key
fdb> set "hello" "world"
Committed (1)

# Get a key
fdb> get "hello"
`hello' is `world'

# Transaction with multiple operations
fdb> begin
fdb> set "key1" "value1"
fdb> set "key2" "value2"
fdb> commit
Committed (3)
```

### Cluster Management

```
# Check cluster status
fdb> status
Using cluster file `/etc/foundationdb/fdb.cluster'.

The database is available.

Client:       db version: 7.1.0
Cluster:      FoundationDB processes: 5
              Zones: 1
              Machines: 1

# Exclude a server
fdb> exclude 10.0.0.1:4500
Waiting for state to be removed from all excluded servers...
Server successfully excluded.

# Change database configuration
fdb> configure triple ssd
Database configuration changed.
```

## Implementation Details

The CLI is implemented in C++ in [fdbcli/fdbcli.cpp](). Key components include:

1.  **Command Parser** (`parseLine` function): Tokenizes user input
2.  **Command Factory**: Maps commands to handler functions
3.  **Command Handlers**: Actor functions that implement each command
4.  **Transaction Management**: Handles database operations
5.  **Status Renderer**: Formats and displays cluster status

The CLI uses the LineNoise library for command history, tab completion, and line editing.

Sources: [fdbcli/fdbcli.cpp:353-469](), [fdbcli/fdbcli.cpp:766-779]()

## CLI in the System Architecture

```mermaid
graph TD
    subgraph "Client Layer"
        CLI["fdbcli Command Line Tool"]
        Applications["Applications"]
        
        CLI --> MultiVersionAPI["MultiVersionApi"]
        Applications --> MultiVersionAPI
    end
    
    subgraph "Database Layer"
        MultiVersionAPI --> NativeAPI["NativeAPI"]
        NativeAPI --> TLogs["Transaction Logs"]
        NativeAPI --> StorageServer["Storage Servers"]
        NativeAPI --> CommitProxies["Commit Proxies"]
        NativeAPI --> GRVProxies["GRV Proxies"]
        NativeAPI --> Resolver["Resolvers"]
        NativeAPI --> Master["Master"]
    end
    
    subgraph "Coordination Layer"
        Master --> CoordinationServers["Coordination Servers"]
        CLI --> CoordinationServers
    end
```

Sources: [fdbcli/fdbcli.cpp:20-82]()

---

