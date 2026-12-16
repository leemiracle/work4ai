<!-- source: DeepWiki mcp.deepwiki.com · repo rtk-ai/rtk · page 4 Command Reference · fetched 2026-11-19 -->

# Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cmds/cloud/mod.rs](src/cmds/cloud/mod.rs)
- [src/cmds/dotnet/mod.rs](src/cmds/dotnet/mod.rs)
- [src/cmds/git/mod.rs](src/cmds/git/mod.rs)
- [src/cmds/go/mod.rs](src/cmds/go/mod.rs)
- [src/cmds/js/mod.rs](src/cmds/js/mod.rs)
- [src/cmds/python/mod.rs](src/cmds/python/mod.rs)
- [src/cmds/ruby/mod.rs](src/cmds/ruby/mod.rs)
- [src/cmds/rust/mod.rs](src/cmds/rust/mod.rs)
- [src/cmds/system/mod.rs](src/cmds/system/mod.rs)

</details>



## Purpose and Scope

This page provides a high-level architectural overview of RTK's command integration system, command dispatch flow, and ecosystem categorization. RTK integrates with over 100 commands across multiple language ecosystems to minimize LLM token consumption through intelligent filtering, failure extraction, and structured output parsing.

As a parent page, this section summarizes the command routing architecture and provides entry points to specialized child pages for each ecosystem. For detailed implementation mechanics, see the ecosystem-specific child pages:

*   **JVM and Scala Tools (#4.1)** — Gradle/gradlew, Maven/mvnd (`SurefireBlock` state machine, reactor), and sbt integrations in `src/cmds/jvm/` and `src/cmds/scala/`.
*   **JavaScript/TypeScript Tools (#4.2)** — Cover `src/cmds/js/`: `lint`, `tsc`, `vitest`, `playwright`, `next`, `ng`, `prettier`, `prisma`, `pnpm`, `npm`, `bun`, `deno`.
*   **Python Tools (#4.3)** — Document `ruff`, `mypy`, `pytest`, `pip`, `uv`, `sqlfluff` implementations in `src/cmds/python/`.
*   **Go Tools (#4.4)** — Explain `go test`/`build`/`vet` NDJSON streaming and `golangci-lint` v1/v2 JSON handling in `src/cmds/go/`.
*   **Rust Tools (#4.5)** — Detail `cargo build`/`test`/`clippy`/`check`/`nextest`/`install` handlers and JSON diagnostics grouping in `src/cmds/rust/`.
*   **.NET Tools (#4.6)** — Document `src/cmds/dotnet/`: build/test/restore/format wrappers, binlog parsing, TRX parsing, and test runner mode detection (MTP vs VSTest).
*   **PHP and Ruby Tools (#4.7)** — Cover `src/cmds/php/` (php, artisan, phpunit, phpstan, pest, paratest, phpt, ecs, pint) and `src/cmds/ruby/` (rake, rspec, rubocop).
*   **File and Search Operations (#4.8)** — Cover `ls`, `read`, `tree`, `find`, `grep`/`rg`, `ast-grep`, `wc`, `json`, `diff`, `summary`, `env`, `ctest` in `src/cmds/system/` and `NOISE_DIRS` filtering.
*   **Git and Forge Tools (#4.9)** — Document `rtk git` subcommands, `gt_cmd` routing, diff condensation, and `gh`/`glab` forge CLI filters.
*   **Cloud and Container Tools (#4.10)** — Document `src/cmds/cloud/`: `docker`/`kubectl`/`oc` containers, `aws` CLI service filters, `curl`, `wget`, `psql`, and `pulumi`/`terraform` TOML filters.

Sources: [src/cmds/js/mod.rs:1-12](), [src/cmds/system/mod.rs:1-17](), [src/cmds/cloud/mod.rs:1-5](), [src/cmds/go/mod.rs:1-2](), [src/cmds/python/mod.rs:1-6](), [src/cmds/dotnet/mod.rs:1-4](), [src/cmds/git/mod.rs:1-5](), [src/cmds/rust/mod.rs:1-2](), [src/cmds/ruby/mod.rs:1-3]()

---

## Command Dispatch System

### Architecture and Routing

RTK coordinates command execution via a central Clap-derived command router that maps user inputs to specialized ecosystem modules. Ecosystem subdirectories utilize module declaration structures (such as `automod::dir!` or explicit module declarations) to organize command handlers.

**Diagram: Natural Language to Code Entity Mapping (Command Dispatch)**

```mermaid
graph TB
    subgraph "Natural Language Space (User Intent)"
        U1[""List directory contents""]
        U2[""Run JavaScript unit tests""]
        U3[""Check Rust package diagnostics""]
        U4[""Execute Python linter""]
    end

    subgraph "Code Entity Space (RTK Internals)"
        CmdEnum[""Commands enum (main.rs)""]
        SysMod[""src/cmds/system/ls.rs""]
        JsMod[""src/cmds/js/vitest_cmd.rs""]
        RustMod[""src/cmds/rust/cargo_cmd.rs""]
        PyMod[""src/cmds/python/ruff_cmd.rs""]
    end

    U1 --> CmdEnum
    U2 --> CmdEnum
    U3 --> CmdEnum
    U4 --> CmdEnum

    CmdEnum -->|Ls variant| SysMod
    CmdEnum -->|Vitest variant| JsMod
    CmdEnum -->|Cargo variant| RustMod
    CmdEnum -->|Ruff variant| PyMod
```

Sources: [src/cmds/system/mod.rs:1-17](), [src/cmds/js/mod.rs:1-12](), [src/cmds/rust/mod.rs:1-2](), [src/cmds/python/mod.rs:1-6]()

---

### Command Execution Lifecycle

When an integrated command is invoked, RTK intercepts the execution stream, spawns the underlying child process, and processes stdout/stderr via specialized parsers or streaming filters before persisting token metrics.

**Diagram: Ecosystem Execution Lifecycle**

```mermaid
sequenceDiagram
    participant User as "User/Agent"
    participant Router as "main.rs"
    participant Runner as "src/core/runner.rs"
    participant Parser as "OutputParser Framework"
    participant Child as "Child Process (Tool)"

    User->>Router: "rtk <command> [args]"
    Router->>Runner: "dispatch(Commands)"
    Runner->>Child: "spawn(stdout=Piped)"
    Child-->>Runner: "Stream Raw Bytes"
    Runner->>Parser: "feed_line / filter stream"
    Parser-->>Runner: "Optimized Output"
    Runner->>User: "Print Filtered Output & Exit Code"
```

Sources: [src/cmds/system/mod.rs:1-17](), [src/cmds/js/mod.rs:1-12]()

---

## Ecosystem Categories and Child Pages

### 4.1 JVM and Scala Tools
JVM and Scala integrations handle build systems and test runners that typically emit verbose compiler output and build traces. Handlers parse reactor outcomes, task graphs, and Surefire test reports.
* For details, see JVM and Scala Tools (#4.1).

Sources: [src/cmds/jvm/](/)

### 4.2 JavaScript/TypeScript Tools
JavaScript and TypeScript integrations (`src/cmds/js/`) wrap linters, type checkers, and test frameworks such as `tsc`, `vitest`, `playwright`, `pnpm`, and `npm`. They leverage structured output parsers to reduce node_modules build noise.
* For details, see JavaScript/TypeScript Tools (#4.2).

Sources: [src/cmds/js/mod.rs:1-12]()

### 4.3 Python Tools
Python tool wrappers (`src/cmds/python/`) process output from code quality and dependency tools including `ruff`, `mypy`, `pytest`, `pip`, `uv`, and `sqlfluff`.
* For details, see Python Tools (#4.3).

Sources: [src/cmds/python/mod.rs:1-6]()

### 4.4 Go Tools
Go tool integrations (`src/cmds/go/`) parse NDJSON streams from `go test` and structured diagnostics from `golangci-lint` to isolate failing packages and test functions.
* For details, see Go Tools (#4.4).

Sources: [src/cmds/go/mod.rs:1-2]()

### 4.5 Rust Tools
Rust tool wrappers (`src/cmds/rust/`) handle `cargo` subcommands (`build`, `test`, `clippy`, `check`, `nextest`, `install`), grouping compiler errors and test failures.
* For details, see Rust Tools (#4.5).

Sources: [src/cmds/rust/mod.rs:1-2]()

### 4.6 .NET Tools
.NET command integrations (`src/cmds/dotnet/`) provide specialized parsing for binary logs (`binlog`), test result files (`trx`), and dotnet CLI wrappers (`build`, `test`, `restore`, `format`).
* For details, see .NET Tools (#4.6).

Sources: [src/cmds/dotnet/mod.rs:1-4]()

### 4.7 PHP and Ruby Tools
PHP and Ruby integrations (`src/cmds/php/`, `src/cmds/ruby/`) handle testing frameworks, static analysis tools, and task runners like `rake`, `rspec`, `rubocop`, `phpunit`, and `pest`.
* For details, see PHP and Ruby Tools (#4.7).

Sources: [src/cmds/ruby/mod.rs:1-3]()

### 4.8 File and Search Operations
System operations (`src/cmds/system/`) manage high-frequency utility commands like `ls`, `read`, `tree`, `find`, `grep`/`rg`, `ast-grep`, `json`, and `diff`, incorporating `NOISE_DIRS` exclusion filters.
* For details, see File and Search Operations (#4.8).

Sources: [src/cmds/system/mod.rs:1-17]()

### 4.9 Git and Forge Tools
Git and forge integrations (`src/cmds/git/`) condense diff output, route `rtk git` subcommands, and filter forge CLI payloads from `gh` and `glab`.
* For details, see Git and Forge Tools (#4.9).

Sources: [src/cmds/git/mod.rs:1-5]()

### 4.10 Cloud and Container Tools
Cloud and container command modules (`src/cmds/cloud/`) sanitize output for container engines (`docker`, `kubectl`), cloud CLIs (`aws`), network tools (`curl`, `wget`), databases (`psql`), and infrastructure-as-code utilities (`pulumi`, `terraform`).
* For details, see Cloud and Container Tools (#4.10).

Sources: [src/cmds/cloud/mod.rs:1-5]()

---

