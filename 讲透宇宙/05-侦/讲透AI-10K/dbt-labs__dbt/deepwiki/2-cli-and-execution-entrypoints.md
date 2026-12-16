<!-- source: DeepWiki mcp.deepwiki.com · repo dbt-labs/dbt · page 2 CLI and Execution Entrypoints · fetched 2026-11-19 -->

# CLI and Execution Entrypoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-clap-core/src/commands.rs](crates/dbt-clap-core/src/commands.rs)
- [crates/dbt-clap-core/src/lib.rs](crates/dbt-clap-core/src/lib.rs)
- [crates/dbt-common/src/io_args.rs](crates/dbt-common/src/io_args.rs)
- [crates/dbt-common/src/warn_error_options/legacy.rs](crates/dbt-common/src/warn_error_options/legacy.rs)
- [crates/dbt-common/src/warn_error_options/mod.rs](crates/dbt-common/src/warn_error_options/mod.rs)
- [crates/dbt-error/src/codes.rs](crates/dbt-error/src/codes.rs)
- [crates/dbt-features/Cargo.toml](crates/dbt-features/Cargo.toml)
- [crates/dbt-features/src/feature_stack.rs](crates/dbt-features/src/feature_stack.rs)
- [crates/dbt-features/src/feature_stack_builder.rs](crates/dbt-features/src/feature_stack_builder.rs)
- [crates/dbt-features/src/mod.rs](crates/dbt-features/src/mod.rs)
- [crates/dbt-main/Cargo.toml](crates/dbt-main/Cargo.toml)
- [crates/dbt-main/src/compilation.rs](crates/dbt-main/src/compilation.rs)
- [crates/dbt-main/src/dbt_lib.rs](crates/dbt-main/src/dbt_lib.rs)
- [crates/dbt-main/src/main_impl.rs](crates/dbt-main/src/main_impl.rs)
- [crates/dbt-tasks-sa/src/check.rs](crates/dbt-tasks-sa/src/check.rs)
- [crates/dbt-tasks-sa/src/check_adapter.rs](crates/dbt-tasks-sa/src/check_adapter.rs)
- [crates/dbt-tasks-sa/src/show_info.rs](crates/dbt-tasks-sa/src/show_info.rs)

</details>



This section covers the entrypoints and orchestration lifecycle for a dbt command invocation in dbt Fusion. This includes command-line argument parsing, feature flag setup, error management configuration, and phase coordination from project loading through execution dispatch. 

For deep technical details, refer to the child pages:
- [Argument Parsing and EvalArgs](#2.1)
- [Compilation Phase Orchestration](#2.2)
- [Distribution, Update and CI Release](#2.3)

---

## Big Picture: The Invocation Lifecycle

When a user executes a dbt command in the terminal, the process flows from raw arguments through CLI parsing (`dbt-clap-core`), feature stack initialization (`dbt-features`), and finally phase orchestration (`dbt-main` and `dbt-tasks-sa`). 

```mermaid
graph TD
    sub5["User Terminal"] -->|"Invocation"| sub1["CliParser [crates/dbt-clap-core/src/lib.rs:103-150]()"]
    sub1 -->|"Arguments"| sub2["FeatureStack [crates/dbt-features/src/feature_stack.rs:54-69]()"]
    sub2 -->|"Configured Environment"| sub3["CompilationPhasesExecutor [crates/dbt-main/src/compilation.rs:150-180]()"]
    sub3 -->|"Dispatched Tasks"| sub4["CoreCommand [crates/dbt-clap-core/src/commands.rs:16-105]()"]
```

Sources: `[crates/dbt-clap-core/src/lib.rs:103-150]()`, `[crates/dbt-clap-core/src/commands.rs:16-105]()`, `[crates/dbt-features/src/feature_stack.rs:54-69]()`, `[crates/dbt-main/src/compilation.rs:150-180]()`

---

## 2.1. Argument Parsing and EvalArgs

The argument parsing subsystem translates command-line flags, environment variables, and project files into strongly typed evaluation structures. The `CliParser` struct in `dbt-clap-core` handles CLI definitions, mapping inputs into `EvalArgs`, `IoArgs`, and `SystemArgs`. It also coordinates warning-to-error transformations via `WarnErrorOptions` and parses inline project variables (`vars`).

For detailed implementation notes, see [Argument Parsing and EvalArgs](#2.1).

Sources: `[crates/dbt-clap-core/src/lib.rs:103-195]()`, `[crates/dbt-common/src/warn_error_options/mod.rs:69-85]()`

---

## 2.2. Compilation Phase Orchestration

Once arguments are resolved, `CompilationPhasesExecutor` coordinates the compiler pipeline. This subsystem manages partial parsing, initializes the feature stack via `FeatureStackBuilder`, and dispatches execution targets for core commands like `run`, `build`, `compile`, and `check`.

```mermaid
graph TD
    sub1["CompilationPhasesExecutor [crates/dbt-main/src/compilation.rs:150-180]()"] -->|"Loads"| sub2["FeatureStack [crates/dbt-features/src/feature_stack.rs:54-69]()"]
    sub2 -->|"Builds"| sub3["FeatureStackBuilder [crates/dbt-features/src/feature_stack_builder.rs:79-183]()"]
    sub3 -->|"Executes"| sub4["CoreCommand [crates/dbt-clap-core/src/commands.rs:16-105]()"]
```

For detailed implementation notes, see [Compilation Phase Orchestration](#2.2).

Sources: `[crates/dbt-main/src/compilation.rs:150-180]()`, `[crates/dbt-features/src/feature_stack.rs:54-69]()`, `[crates/dbt-features/src/feature_stack_builder.rs:79-183]()`, `[crates/dbt-clap-core/src/commands.rs:16-105]()`

---

## 2.3. Distribution, Update and CI Release

The release and update components handle binary distribution checks, upgrade telemetry, Homebrew/PyPI packaging workflows, and CI release pipelines. These tasks ensure version compatibility across environments and manage automated build validations.

For detailed implementation notes, see [Distribution, Update and CI Release](#2.3).

Sources: `[crates/dbt-main/src/dbt_lib.rs:51-51]()`

---

