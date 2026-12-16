<!-- source: DeepWiki mcp.deepwiki.com · repo rtk-ai/rtk · page 5 Infrastructure and Shared Systems · fetched 2026-11-19 -->

# Infrastructure and Shared Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cmds/js/bun_cmd.rs](src/cmds/js/bun_cmd.rs)
- [src/cmds/js/deno_cmd.rs](src/cmds/js/deno_cmd.rs)
- [src/cmds/rust/runner.rs](src/cmds/rust/runner.rs)
- [src/cmds/system/summary.rs](src/cmds/system/summary.rs)
- [src/core/args_utils.rs](src/core/args_utils.rs)
- [src/core/mod.rs](src/core/mod.rs)
- [src/core/runner.rs](src/core/runner.rs)
- [src/core/stream.rs](src/core/stream.rs)
- [tests/common/mod.rs](tests/common/mod.rs)
- [tests/help_passthrough_fuzz_test.rs](tests/help_passthrough_fuzz_test.rs)

</details>



This page documents the shared infrastructure components used across all RTK command modules. These systems provide common functionality for text processing, output filtering, error handling, and command execution, ensuring a consistent execution lifecycle for every command [src/core/runner.rs:1-8]().

For command-specific implementations, see [Command Reference](#4). For token tracking and metrics, see [Analytics and Economics](#6).

---

## Overview

RTK's command modules share common infrastructure to ensure consistency and code reuse. The primary shared systems span process management, token guardrails, output parsing, syntax-aware stripping, content-addressed storage, and declarative filtering [src/core/mod.rs:1-44]().

### Architecture Overview: Natural Language to Code Entity Space

```mermaid
graph TB
    subgraph "Command_Modules"
        GitCmd["src/cmds/git/"]
        JsCmd["src/cmds/js/"]
        PythonCmd["src/cmds/python/"]
        SystemCmd["src/cmds/system/"]
    end

    subgraph "Shared_Infrastructure_Layer"
        Runner["src/core/runner.rs<br/>emit_guarded, run_filtered"]
        Stream["src/core/stream.rs<br/>StreamFilter, BlockHandler"]
        Shell["src/core/shell.rs<br/>command_from_args, spawn_failure"]
        Filter["src/core/filter.rs<br/>FilterLevel"]
        Retriever["src/core/retriever.rs<br/>RetrieverStore"]
        OutputParser["src/parser/<br/>ParserTier"]
        TomlFilter["src/core/toml_filter.rs<br/>TomlFilterEngine"]
    end

    subgraph "Core_Utilities"
        Utils["src/core/utils.rs<br/>truncate, strip_ansi"]
        ArgsUtils["src/core/args_utils.rs<br/>restore_double_dash"]
        Constants["src/core/constants.rs<br/>RTK_META_COMMANDS"]
        TestIsolation["src/core/test_isolation.rs<br/>isolate_rtk"]
    end

    JsCmd --> Runner
    SystemCmd --> Filter
    GitCmd --> Runner
    PythonCmd --> Runner

    Runner --> Stream
    Runner --> Shell
    Runner --> Utils
    Stream --> Filter
    Shell --> Utils
    Retriever --> Runner
    OutputParser --> Stream
    TomlFilter --> Filter
    Runner --> ArgsUtils
    Runner --> Constants
    Runner --> TestIsolation
```

Sources: [src/core/runner.rs:1-20](), [src/core/stream.rs:40-61](), [src/core/shell.rs:131-168](), [src/core/filter.rs:1-7](), [src/core/retriever.rs:1-7](), [src/parser/mod.rs:1-7](), [src/core/toml_filter.rs:1-10](), [src/core/utils.rs:29-57](), [src/core/args_utils.rs:9-12](), [src/core/constants.rs:1-38](), [src/core/test_isolation.rs:1-10]()

---

## Runner and Streaming Framework

The `src/core/runner.rs` module provides the core logic for executing external commands and processing their output. It orchestrates filtering, guarding against output bloat via `emit_guarded`, and recording telemetry [src/core/runner.rs:18-50](). The `src/core/stream.rs` module defines line and block processing primitives through `StreamFilter`, `BlockHandler`, and `LineHandler` traits [src/core/stream.rs:42-142](). The `src/core/shell.rs` module handles process launching, distinguishing between direct vector execution and shell invocation.

For details, see [Runner and Streaming Framework](#5.1).

**Key Components:**
*   `emit_guarded`: Weighs filtered text against raw output to prevent token bloat [src/core/runner.rs:18-28]().
*   `StreamFilter`: Trait implemented by `BlockStreamFilter` and `LineStreamFilter` for streaming transformations [src/core/stream.rs:42-48]().
*   `BlockHandler`: Trait for stateful block-oriented output parsing [src/core/stream.rs:50-61]().
*   `command_from_args`: Prepares process execution handles [src/core/shell.rs:131-168]().

Sources: [src/core/runner.rs:18-50](), [src/core/stream.rs:42-142](), [src/core/shell.rs:131-168]()

---

## OutputParser Framework

The `src/parser/` directory houses RTK's parsing system, designed to handle tool outputs across multiple fidelity tiers. This structure supports test runners and package managers like `vitest`, `pnpm`, and `playwright`.

For details, see [OutputParser Framework](#5.2).

**The 3-Tier Parsing Strategy:**
1.  **Full JSON/NDJSON**: Parses machine-readable structured streams for exact diagnostic extraction.
2.  **Degraded Regex**: Falls back to pattern matching when strict JSON validation fails or tool output is mixed.
3.  **Passthrough/Fallback**: Preserves raw output streams under truncation budgets when parsing fails entirely.

Sources: [src/parser/mod.rs:1-7](), [src/core/runner.rs:108-115]()

---

## Language-Aware Filtering

The `src/core/filter.rs` module provides syntax-aware filtering capabilities used by source inspection commands to reduce token consumption [src/core/filter.rs:1-10](). It defines the `FilterLevel` hierarchy to govern stripping intensity.

### Filter Levels and Resolution: Natural Language to Code Entity Space

```mermaid
graph TD
    FilterEnum["src/core/filter.rs::FilterLevel"]
    FilterEnum --> NoneLevel["FilterLevel::None<br/>(Retains original source bytes)"]
    FilterEnum --> MinimalLevel["FilterLevel::Minimal<br/>(Strips block and line comments)"]
    FilterEnum --> AggressiveLevel["FilterLevel::Aggressive<br/>(Strips comments and function bodies)"]
```

Sources: [src/core/filter.rs:1-25]()

For details, see [Language-Aware Filtering](#5.3).

---

## Shared Utilities and Constants

The `src/core/utils.rs` module provides general-purpose helpers for string truncation, ANSI escape code stripping, and process execution [src/core/utils.rs:29-170](). Argument parsing complexities—such as restoring double-dash separators consumed by `clap`—are managed in `src/core/args_utils.rs` [src/core/args_utils.rs:9-12](). Global configuration paths and meta-command lists reside in `src/core/constants.rs` [src/core/constants.rs:1-38]().

For details, see [Shared Utilities and Constants](#5.4).

**Key Utility Symbols:**
*   `truncate`: `src/core/utils.rs` string shortening helper [src/core/utils.rs:29-39]().
*   `strip_ansi`: `src/core/utils.rs` escape sequence removal [src/core/utils.rs:52-57]().
*   `restore_double_dash`: `src/core/args_utils.rs` argument re-injection utility [src/core/args_utils.rs:9-12]().

Sources: [src/core/utils.rs:29-170](), [src/core/args_utils.rs:9-12](), [src/core/constants.rs:1-38]()

---

## Recall, Tee and Retriever Store

The `src/core/retriever.rs` module manages the content-addressed recall store supporting SQLite, tee, and disabled operational modes [src/core/retriever.rs:1-15](). Spooled command outputs and hash generation utilities are implemented in `src/core/tee.rs` and `src/core/tee_file.rs` [src/core/tee.rs:1-10](), [src/core/tee_file.rs:1-10]().

For details, see [Recall, Tee and Retriever Store](#5.5).

Sources: [src/core/retriever.rs:1-15](), [src/core/tee.rs:1-10](), [src/core/tee_file.rs:1-10]()

---

## TOML Filter Engine

The `src/filters/` directory implements the declarative TOML filter system [src/filters/mod.rs:1-7](). It executes a hierarchical lookup chain (project-local → user-global → built-in), enforces trust boundaries, handles shadow warnings, and provides debugging hooks via environment variables.

For details, see [TOML Filter Engine](#5.6).

Sources: [src/filters/mod.rs:1-7]()

---

