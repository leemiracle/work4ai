<!-- source: DeepWiki mcp.deepwiki.com · repo ccusage/ccusage · page 3 Rust Core Engine · fetched 2026-11-19 -->

# Rust Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/Cargo.lock](rust/Cargo.lock)
- [rust/Cargo.toml](rust/Cargo.toml)
- [rust/crates/ccusage-terminal/Cargo.toml](rust/crates/ccusage-terminal/Cargo.toml)
- [rust/crates/ccusage/Cargo.toml](rust/crates/ccusage/Cargo.toml)
- [rust/crates/ccusage/src/adapter/mod.rs](rust/crates/ccusage/src/adapter/mod.rs)
- [rust/crates/ccusage/src/main.rs](rust/crates/ccusage/src/main.rs)

</details>



The Rust core engine is the performance-critical heart of `ccusage`. It is responsible for discovering agent log files, parsing heterogeneous data formats, calculating costs using embedded pricing data, and aggregating usage into human-readable reports. The engine is designed for high-speed execution, frequently processing thousands of log entries in milliseconds to support "live" monitoring modes.

### Workspace Structure

The Rust implementation is organized as a Cargo workspace where `members` are split between `adapters/` (source-specific logic) and `crates/` (shared core logic) [rust/Cargo.toml:1-8]().

| Crate | Responsibility |
| :--- | :--- |
| `ccusage` | The main binary crate. Orchestrates command dispatch and links all adapters [rust/crates/ccusage/Cargo.toml:1-10](). |
| `ccusage-core` | The engine's kernel. Contains pricing logic, cost calculation, and shared usage types [rust/Cargo.toml:40](). |
| `ccusage-adapter-common` | Shared utilities for adapters, such as file loading and JSONL parsing helpers [rust/Cargo.toml:25](). |
| `ccusage-cli-parser` | Lower-level CLI parsing logic [rust/Cargo.toml:38](). |
| `ccusage-terminal` | Terminal UI primitives. Handles table rendering, ANSI styling, and responsive layout [rust/crates/ccusage-terminal/Cargo.toml:1-9](). |
| `ccusage-test-support` | Testing utilities. Provides filesystem fixtures for integration tests [rust/Cargo.toml:42](). |

Sources: [rust/Cargo.toml:1-42](), [rust/crates/ccusage/Cargo.toml:1-10](), [rust/crates/ccusage-terminal/Cargo.toml:1-9]()

### Build and Distribution

The engine is built with a focus on binary size and portability.
- **Optimization**: The workspace uses specialized profiles for release builds, including `lto = "fat"`, `opt-level = "z"` (optimize for size), and `strip = "symbols"` to minimize binary footprint [rust/Cargo.toml:65-70]().
- **Memory Allocation**: It leverages `mimalloc` on Linux `musl` targets to improve performance during allocation-heavy JSONL parsing [rust/crates/ccusage/Cargo.toml:50-53]().
- **Static Linking**: The binary utilizes the `bundled` feature for `sqlite` to ensure portability across systems without pre-installed database drivers [rust/Cargo.toml:60]().
- **Embedded Data**: Pricing data is managed via `build.rs` and the `fetch-litellm-pricing` feature, allowing the binary to function offline with embedded snapshots [rust/crates/ccusage/Cargo.toml:5-15]().

Sources: [rust/Cargo.toml:60-70](), [rust/crates/ccusage/Cargo.toml:5-53](), [rust/crates/ccusage/src/main.rs:21-23]()

### System Architecture

The following diagram illustrates how the various Rust modules interact to transform raw agent logs into a final report.

**Data Flow: From Logs to UI**
```mermaid
graph TD
    subgraph "CLI Layer [ccusage-cli-parser / ccusage-cli]"
        CLI["Cli Struct"] --> Dispatch["main.rs::main()"]
    end

    subgraph "Core Engine [ccusage / ccusage-core]"
        Dispatch --> Adapters["Agent Adapters\n(rust/adapters/*)"]
        Adapters --> Common["ccusage-adapter-common\n(loader.rs / parser.rs)"]
        Common --> Pricing["Pricing Engine\n(ccusage-core::pricing)"]
        Pricing --> Aggregator["Aggregation Logic\n(ccusage-core::summary)"]
        Aggregator --> Blocks["Billing Block Subsystem\n(ccusage::blocks)"]
    end

    subgraph "UI Layer [ccusage-terminal]"
        Aggregator --> Table["SimpleTable Rendering"]
        Blocks --> Live["Live Monitor / Watch Mode"]
    end

    Logs["Agent Logs\n(JSONL / SQLite / Protobuf)"] -.-> Adapters
```
Sources: [rust/crates/ccusage/src/main.rs:25-64](), [rust/crates/ccusage/src/adapter/mod.rs:1-17](), [rust/Cargo.toml:1-42]()

---

### Subsystems

The engine is divided into several specialized subsystems, each documented in detail on its own child page.

#### [CLI Parsing and Commands](#3.1)
The CLI is parsed using `ccusage-cli-parser` and `ccusage-cli`. The `main.rs` file acts as the entry point, dispatching commands to specific adapter modules or unified commands like `run_daily` [rust/crates/ccusage/src/main.rs:25-50]().

#### [Pricing Engine](#3.2)
Token costs are calculated using the pricing logic in `ccusage-core`. It supports complex scenarios like tiered costs where a threshold determines base vs. overflow rates [rust/crates/ccusage/src/main.rs:138-142](). It uses an internal `fetch_json` mechanism for updating pricing data [rust/crates/ccusage/src/main.rs:26]().

#### [Aggregation and Reporting](#3.3)
This subsystem handles the grouping of raw records into `UsageSummary` rows. It supports various `BucketKind` values (Daily, Weekly, Monthly, Session) to control aggregation granularity [rust/crates/ccusage/src/main.rs:31-33](). The engine utilizes `jiff` for high-performance timezone-aware date handling [rust/Cargo.toml:46-51]().

#### [Blocks and Live Monitoring](#3.4)
The "Blocks" subsystem identifies billing windows (e.g., 5-hour sessions for Claude Code) via `identify_session_blocks` [rust/crates/ccusage/src/main.rs:10-13](). It calculates "burn rates" to project future usage and identifies gaps between active blocks [rust/crates/ccusage/src/main.rs:34]().

#### [Terminal UI (ccusage-terminal)](#3.5)
A lightweight rendering library that provides `SimpleTable` for grid layouts and handles `unicode-width` for correct terminal alignment [rust/crates/ccusage-terminal/Cargo.toml:7-9](). It integrates with `terminal_size` to detect environment constraints at runtime [rust/Cargo.toml:61]().

**Code Entity Map**
| Concept | Code Entity | File |
| :--- | :--- | :--- |
| **Command Entry** | `fn main()` | [rust/crates/ccusage/src/main.rs:25]() |
| **Terminal Output** | `ccusage-terminal` | [rust/crates/ccusage-terminal/Cargo.toml:2]() |
| **Adapter Dispatch** | `mod adapter` | [rust/crates/ccusage/src/adapter/mod.rs:1]() |
| **Cost Logic** | `fn tiered_cost` | [rust/crates/ccusage/src/main.rs:76]() |
| **Billing Blocks** | `fn identify_session_blocks` | [rust/crates/ccusage/src/main.rs:10]() |
| **Memory Alloc** | `mimalloc::MiMalloc` | [rust/crates/ccusage/src/main.rs:23]() |
| **HTTP Client** | `ureq` | [rust/crates/ccusage/Cargo.toml:42]() |

Sources: [rust/crates/ccusage/Cargo.toml:1-53](), [rust/Cargo.toml:1-74](), [rust/crates/ccusage-terminal/Cargo.toml:1-12](), [rust/crates/ccusage/src/main.rs:1-108](), [rust/crates/ccusage/src/adapter/mod.rs:1-18]()

---

