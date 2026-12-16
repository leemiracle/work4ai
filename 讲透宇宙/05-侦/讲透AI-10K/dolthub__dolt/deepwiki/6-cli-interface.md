<!-- source: DeepWiki mcp.deepwiki.com · repo dolthub/dolt · page 6 CLI Interface · fetched 2026-11-19 -->

# CLI Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go/cmd/dolt/cli/arg_parser_helpers.go](go/cmd/dolt/cli/arg_parser_helpers.go)
- [go/cmd/dolt/cli/command.go](go/cmd/dolt/cli/command.go)
- [go/cmd/dolt/cli/command_test.go](go/cmd/dolt/cli/command_test.go)
- [go/cmd/dolt/cli/documentation_helper.go](go/cmd/dolt/cli/documentation_helper.go)
- [go/cmd/dolt/cli/flags.go](go/cmd/dolt/cli/flags.go)
- [go/cmd/dolt/commands/admin/createchunk/createcommit.go](go/cmd/dolt/commands/admin/createchunk/createcommit.go)
- [go/cmd/dolt/commands/commands_test.go](go/cmd/dolt/commands/commands_test.go)
- [go/cmd/dolt/commands/dump_docs.go](go/cmd/dolt/commands/dump_docs.go)
- [go/cmd/dolt/commands/engine/sqlengine.go](go/cmd/dolt/commands/engine/sqlengine.go)
- [go/cmd/dolt/commands/gen_zsh_comp.go](go/cmd/dolt/commands/gen_zsh_comp.go)
- [go/cmd/dolt/commands/init.go](go/cmd/dolt/commands/init.go)
- [go/cmd/dolt/commands/init_test.go](go/cmd/dolt/commands/init_test.go)
- [go/cmd/dolt/commands/schcmds/copy-tags.go](go/cmd/dolt/commands/schcmds/copy-tags.go)
- [go/cmd/dolt/commands/schcmds/schema.go](go/cmd/dolt/commands/schcmds/schema.go)
- [go/cmd/dolt/commands/sql.go](go/cmd/dolt/commands/sql.go)
- [go/cmd/dolt/commands/sqlserver/server.go](go/cmd/dolt/commands/sqlserver/server.go)
- [go/cmd/dolt/commands/sqlserver/sqlserver.go](go/cmd/dolt/commands/sqlserver/sqlserver.go)
- [go/cmd/dolt/dolt.go](go/cmd/dolt/dolt.go)
- [go/libraries/doltcore/sqle/dprocedures/init.go](go/libraries/doltcore/sqle/dprocedures/init.go)
- [go/store/datas/commit_options.go](go/store/datas/commit_options.go)
- [integration-tests/bats/copy-tags.bats](integration-tests/bats/copy-tags.bats)

</details>



## Purpose and Scope

This document describes the architecture and implementation of Dolt's command-line interface (CLI). It covers the command structure, execution flow, argument parsing, environment initialization, and the interaction between CLI commands and the underlying SQL engine.

Dolt's CLI provides a Git-like interface for database operations while internally leveraging SQL stored procedures for many operations, ensuring consistency between CLI and SQL interfaces.

- For details on specific version control commands (`dolt commit`, `dolt merge`, etc.), see [Core Version Control Commands](#6.1).
- For SQL-related commands (`dolt sql`, `dolt sql-server`), see [SQL Commands](#6.2).
- For configuration management, see [Configuration and Profiles](#6.3).
- For data movement, see [Data Import, Export, and Table Commands](#6.4).

---

## Command Structure and Registration

### Command Interface

All Dolt CLI commands implement the `cli.Command` interface, defined in [go/cmd/dolt/cli/command.go:79-90](). This interface requires methods for name, description, documentation, argument parsing, and execution. Commands that manage their own signal handling (like `dolt sql`) implement `cli.SignalCommand` [go/cmd/dolt/cli/command.go:94-99]().

**Command Categories by Initialization Requirements**

```mermaid
graph TB
    AllCommands["cli.Command"]
    
    subgraph "Initialization Categories"
        WithCliCtx["Commands with CliContext<br/>(initCliContext returns true)"]
        WithoutCliCtx["commandsWithoutCliCtx<br/>clone, login, version, config, init"]
        
        WithGlobalArgs["supportsGlobalArgs<br/>(most subcommands)"]
        WithoutGlobalArgs["commandsWithoutGlobalArgSupport<br/>init, clone, sql-server, version"]
        
        WithDBLoad["needsDBLoad<br/>(most commands)"]
        WithoutDBLoad["commandsSkippingDBLoad<br/>fsck, init"]
        
        WithWriteAccess["needsWriteAccess<br/>(most commands)"]
        WithoutWriteAccess["commandsWithoutCurrentDirWrites<br/>version, config, profile"]
    end
    
    AllCommands --> WithCliCtx
    AllCommands --> WithoutCliCtx
    
    WithCliCtx --> WithGlobalArgs
    WithCliCtx --> WithoutGlobalArgs
    
    WithCliCtx --> WithDBLoad
    WithCliCtx --> WithoutDBLoad
    
    WithCliCtx --> WithWriteAccess
    WithCliCtx --> WithoutWriteAccess
```
Sources: [go/cmd/dolt/dolt.go:72-177](), [go/cmd/dolt/cli/command.go:79-90]()

### Command Registration and Metadata

Commands are registered in static lists in `go/cmd/dolt/dolt.go` to determine their lifecycle behavior:

- `commandsWithoutCliCtx`: [go/cmd/dolt/dolt.go:72-94]() - Commands that operate outside of a specific database context or initialize their own.
- `commandsWithoutGlobalArgSupport`: [go/cmd/dolt/dolt.go:96-109]() - Commands that do not support global flags like `--host` or `--user`.
- `commandsWithoutCurrentDirWrites`: [go/cmd/dolt/dolt.go:112-116]() - Read-only commands that do not require file system write locks.
- `commandsSkippingDBLoad`: [go/cmd/dolt/dolt.go:121-125]() - Commands like `init` and `fsck` that must run before or despite a database loading failure.
- `commandsSkippingIORedirect`: [go/cmd/dolt/dolt.go:129-131]() - Commands like `transfer` that communicate over stdio directly.

---

## Main Entry Point and Execution Flow

### Bootstrap and Execution Lifecycle

The `main()` function in [go/cmd/dolt/dolt.go:224-227]() triggers the command execution process. The flow involves parsing debug flags, resolving the data directory, and setting up the SQL engine.

**Command Execution Pipeline**

```mermaid
graph TD
    Start["main()"]
    ParseDebug["Parse Debug Flags<br/>--prof, --pprof-server, --chdir"]
    ResolveDir["resolveDataDirDeeply()<br/>Find .dolt directory"]
    LoadEnv["env.LoadWithoutDB()<br/>Initialize DoltEnv"]
    MREnv["env.MultiEnvForDirectory()<br/>Load all DBs in path"]
    LateBind["buildLateBinder()<br/>Setup QueryEngine factory"]
    CreateCtx["cli.NewCliContext()<br/>Bind Env and Engine"]
    ExecCmd["doltcmd.DoltCommand.Exec()<br/>Invoke subcommand"]
    
    Start --> ParseDebug
    ParseDebug --> ResolveDir
    ResolveDir --> LoadEnv
    LoadEnv --> MREnv
    MREnv --> LateBind
    LateBind --> CreateCtx
    CreateCtx --> ExecCmd
```
Sources: [go/cmd/dolt/dolt.go:224-227](), [go/cmd/dolt/cli/command.go:85]()

### Profiling and Debugging Flags

Dolt includes built-in support for Go's standard profiling tools directly via CLI flags:

| Flag | Description | Code Reference |
|------|-------------|----------------|
| `--prof` | Enables cpu, mem, blocking, or trace profiling | [go/cmd/dolt/dolt.go:208]() |
| `--pprof-server` | Starts a net/http/pprof server | [go/cmd/dolt/dolt.go:205]() |
| `--chdir` | Changes the working directory before execution | [go/cmd/dolt/dolt.go:206]() |
| `--jaeger` | Enables OpenTelemetry tracing with Jaeger | [go/cmd/dolt/dolt.go:207]() |

---

## Global Arguments and Environment

### Global Arg Parser

The `globalArgParser` [go/cmd/dolt/dolt.go:179]() handles arguments that precede subcommands. These primarily facilitate connecting to a running `dolt sql-server` rather than reading local files.

**Key Global Flags:**
- `--host`, `--port`, `--user`, `--password`: Used to route CLI commands over the MySQL wire protocol to a server [go/cmd/dolt/cli/flags.go:46,72,73,98]().
- `--use-db`: Manually specifies the database connection context [go/cmd/dolt/commands/sql.go:98]().

### Environment Initialization (`DoltEnv`)

The `env.DoltEnv` struct is the primary container for a database's state on disk. Commands like `init` check for existing data directories [go/cmd/dolt/commands/init.go:97-100]() or running servers [go/cmd/dolt/commands/init.go:102-106]() before proceeding.

---

## CLI to SQL Translation

A core design principle of Dolt is that CLI commands should behave identically to SQL operations. Many CLI commands are thin wrappers around SQL queries or stored procedures.

### The Queryist Interface

Commands interact with data via the `cli.Queryist` interface [go/cmd/dolt/cli/command.go:103-106](). This allows the same command code to run:
1. **Locally**: Using an in-process `SqlEngine` [go/cmd/dolt/commands/engine/sqlengine.go:59-66]().
2. **Remotely**: Connecting via a MySQL driver to a `dolt sql-server` [go/cmd/dolt/commands/sqlserver/server.go:106-123]().

### Stored Procedure Mapping

CLI subcommands often construct SQL strings to invoke Dolt's internal logic. These procedures are registered in the `dprocedures` package.

**Example: SQL Translation Diagram**

```mermaid
graph LR
    User["User: 'dolt add -A'"]
    AddCmd["commands.AddCmd.Exec()"]
    ProcCall["SQL: 'CALL DOLT_ADD('-A')'"]
    Engine["engine.SqlEngine"]
    DoltProc["dprocedures.doltAdd()"]
    
    User --> AddCmd
    AddCmd --> ProcCall
    ProcCall --> Engine
    Engine --> DoltProc
```
Sources: [go/libraries/doltcore/sqle/dprocedures/init.go:23](), [go/cmd/dolt/commands/engine/sqlengine.go:59-66]()

---

## Documentation and Help

Dolt uses a structured documentation system to ensure consistency between the CLI help output and online documentation.

- `CommandDocumentationContent`: Stores short/long descriptions and synopses [go/cmd/dolt/cli/command.go:116-120]().
- `CommandDocumentation`: A templated structure that handles format injection (Markdown vs. Terminal) [go/cmd/dolt/cli/documentation_helper.go:113-124]().
- `ArgParser`: Handles flag definition and automated help text generation for options [go/cmd/dolt/cli/arg_parser_helpers.go:55-72]().
- `DumpDocsCmd`: A hidden command used to generate the CLI reference documentation in Markdown format [go/cmd/dolt/commands/dump_docs.go:40-44]().

Sources: [go/cmd/dolt/cli/documentation_helper.go:43-55](), [go/cmd/dolt/commands/sql.go:56-73]()

---

