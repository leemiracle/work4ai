<!-- source: DeepWiki mcp.deepwiki.com · repo Noelo-Lab/kuna · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [assets/kuna.png](assets/kuna.png)
- [decompiler/crates/kuna-analysis/src/pass.rs](decompiler/crates/kuna-analysis/src/pass.rs)
- [decompiler/crates/kuna-analysis/src/passes.rs](decompiler/crates/kuna-analysis/src/passes.rs)
- [decompiler/crates/kuna-analysis/tests/fixtures/README.md](decompiler/crates/kuna-analysis/tests/fixtures/README.md)
- [decompiler/crates/kuna-cli/src/decompile.rs](decompiler/crates/kuna-cli/src/decompile.rs)
- [decompiler/crates/kuna-cli/src/decompile/script.rs](decompiler/crates/kuna-cli/src/decompile/script.rs)
- [decompiler/crates/kuna-cli/src/decompile_all.rs](decompiler/crates/kuna-cli/src/decompile_all.rs)
- [decompiler/crates/kuna-cli/src/decompile_project.rs](decompiler/crates/kuna-cli/src/decompile_project.rs)
- [decompiler/crates/kuna-cli/src/interior.rs](decompiler/crates/kuna-cli/src/interior.rs)
- [decompiler/crates/kuna-cli/src/jobs.rs](decompiler/crates/kuna-cli/src/jobs.rs)
- [decompiler/crates/kuna-cli/src/main.rs](decompiler/crates/kuna-cli/src/main.rs)
- [decompiler/crates/kuna-cli/src/project_stream.rs](decompiler/crates/kuna-cli/src/project_stream.rs)
- [decompiler/crates/kuna-cli/src/skill.rs](decompiler/crates/kuna-cli/src/skill.rs)
- [decompiler/crates/kuna-cli/tests/decompile_all_cli.rs](decompiler/crates/kuna-cli/tests/decompile_all_cli.rs)
- [decompiler/crates/kuna-cli/tests/decompile_cli.rs](decompiler/crates/kuna-cli/tests/decompile_cli.rs)
- [decompiler/crates/kuna-cli/tests/decompile_project_cli.rs](decompiler/crates/kuna-cli/tests/decompile_project_cli.rs)
- [decompiler/crates/kuna-cli/tests/install_skill_cli.rs](decompiler/crates/kuna-cli/tests/install_skill_cli.rs)
- [decompiler/crates/kuna-console/src/engine.rs](decompiler/crates/kuna-console/src/engine.rs)
- [decompiler/crates/kuna-console/src/kuna_console/tests.rs](decompiler/crates/kuna-console/src/kuna_console/tests.rs)
- [decompiler/crates/kuna-console/src/project.rs](decompiler/crates/kuna-console/src/project.rs)
- [decompiler/crates/kuna-wasm/src/lib.rs](decompiler/crates/kuna-wasm/src/lib.rs)
- [decompiler/crates/kuna-wasm/src/study_tests.rs](decompiler/crates/kuna-wasm/src/study_tests.rs)
- [docs/agents.md](docs/agents.md)
- [docs/baseline.json](docs/baseline.json)
- [docs/cli.md](docs/cli.md)
- [docs/spec/00-overview.md](docs/spec/00-overview.md)
- [docs/spec/01-program-prep.md](docs/spec/01-program-prep.md)
- [docs/web-integration.md](docs/web-integration.md)
- [integrations/web/README.md](integrations/web/README.md)
- [integrations/web/build.sh](integrations/web/build.sh)
- [integrations/web/decompile/base64.js](integrations/web/decompile/base64.js)
- [integrations/web/decompile/index.html](integrations/web/decompile/index.html)
- [integrations/web/index.html](integrations/web/index.html)
- [integrations/web/kuna-web.js](integrations/web/kuna-web.js)
- [integrations/web/kuna-worker-client.js](integrations/web/kuna-worker-client.js)
- [integrations/web/kuna-worker.js](integrations/web/kuna-worker.js)
- [integrations/web/test/cdp-client-startup.mjs](integrations/web/test/cdp-client-startup.mjs)
- [integrations/web/test/cdp-client.mjs](integrations/web/test/cdp-client.mjs)
- [integrations/web/test/glue.mjs](integrations/web/test/glue.mjs)
- [integrations/web/test/parity.mjs](integrations/web/test/parity.mjs)
- [integrations/web/test/worker-errors.mjs](integrations/web/test/worker-errors.mjs)
- [integrations/web/test/worker.mjs](integrations/web/test/worker.mjs)
- [tests/stages/gh558-compareform.xml](tests/stages/gh558-compareform.xml)
- [tools/sync_upstream.py](tools/sync_upstream.py)

</details>



Kuna is an agent-first decompiler written in Rust, originally ported from Ghidra. Its primary goal is to facilitate autonomous refinement by LLM agents, prioritizing decompilation quality for agent consumption over traditional GUI-centric features. This page provides a high-level overview of Kuna, its repository structure, crate map, and the P0–P9 phase model. For detailed information on specific topics, refer to the linked child pages.

Sources:
- [README.md:7-9]()
- [docs/agents.md:9-13]()

## Repository Layout

The Kuna codebase is organized into several key directories, with the core decompiler engine residing in the `decompiler/` directory. This structure separates the engine from tests, specifications, scripts, and integrations.

| Path | Description |
|---|---|
| `decompiler/` | The core engine, a Cargo workspace containing all Rust crates. |
| `tests/datatests/` | Vendored XML regression corpus for `make test`. |
| `tests/stages/` | Kuna-owned issue test cases for `make test-stages`. |
| `tests/golden/` | Differential golden vectors for the workspace suite (`make rust-test`). |
| `specs/Ghidra/Processors/` | Vendored SLEIGH processor specifications. |
| `scripts/` + `tools/pipeline/` | Python helpers and drivers for the improvement pipeline and DecBench. |
| `scripts/repipe/` + `tools/repipe/` | Tools for the RE-friction loop and issue tracking. |
| `integrations/` | Front-ends embedding the engine, including Ghidra and web (WASM) integrations. |

Sources:
- [docs/agents.md:18-28]()

## Crate Map

The `decompiler/` directory is a Cargo workspace containing multiple crates, each responsible for a specific part of the decompiler's functionality.

```mermaid
graph TD
    subgraph "Kuna Workspace (decompiler/)"
        kuna_cli["kuna-cli (CLI Binary)"]
        kuna_console["kuna-console (Engine Bootstrap, decomp_dbg)"]
        kuna_analysis["kuna-analysis (Program Preparation Tier)"]
        kuna_decomp["kuna-decomp (Decompiler Tier, P0-P9)"]
        kuna_sleigh["kuna-sleigh (SLEIGH Runtime)"]
        kuna_slacomp["kuna-slacomp (SLEIGH Compiler)"]
        kuna_ghidra["kuna-ghidra (Ghidra Frontend)"]
        kuna_wasm["kuna-wasm (WebAssembly Frontend)"]
        kuna_base["kuna-base (Base Utilities)"]
        kuna_num["kuna-num (Numeric Utilities)"]
        kuna_harness["kuna-harness (Testing Harness)"]
        kuna_lift_diff["kuna-lift-diff (Lift Differential)"]
    end

    kuna_cli --> kuna_console
    kuna_console --> kuna_analysis
    kuna_console --> kuna_decomp
    kuna_console --> kuna_sleigh
    kuna_analysis --> kuna_base
    kuna_analysis --> kuna_num
    kuna_decomp --> kuna_base
    kuna_decomp --> kuna_num
    kuna_decomp --> kuna_sleigh
    kuna_sleigh --> kuna_base
    kuna_sleigh --> kuna_num
    kuna_slacomp --> kuna_sleigh
    kuna_ghidra --> kuna_decomp
    kuna_wasm --> kuna_decomp
    kuna_wasm --> kuna_console
```

Sources:
- [docs/agents.md:20-21]()

## The Two Tiers: Program Preparation and Decompiler

Kuna operates with two distinct tiers that interact at a well-defined boundary:

1.  **Program Preparation Tier (`kuna-analysis`)**: This tier performs whole-binary analysis once. It handles loader parsing, symbol and relocation markup, string extraction, DWARF processing, entry point discovery, and builds the Listing. This tier produces "facts" about the binary [docs/spec/00-overview.md:39-42]().
2.  **Decompiler Tier (`kuna-decomp`)**: This tier analyzes one function at a time. It relies entirely on the "knowledge plane" populated by the first tier and never scans the entire program itself [docs/spec/00-overview.md:42-44]().

The hand-off between these tiers follows a "stash → flags → gated commit" protocol [docs/spec/00-overview.md:48-50](). Analysis passes run at load time, their outputs are stashed, options are applied, and then facts from enabled passes are committed to the engine [docs/spec/00-overview.md:51-71]().

For details, see [Program Preparation Tier (kuna-analysis)](#3) and [Decompiler Pipeline (kuna-decomp)](#4).

Sources:
- [docs/spec/00-overview.md:37-44]()
- [docs/spec/00-overview.md:48-71]()
- [docs/spec/01-program-prep.md:9-12]()
- [decompiler/crates/kuna-console/src/engine.rs:51-55]()

## P0–P9 Phase Model

The decompiler engine is structured around an ordered sequence of phases, P1 through P9, complemented by an orthogonal P0 knowledge/configuration plane. Source code folders within `kuna-decomp` are named according to these phases (e.g., `p0_knowledge/`, `p9_emit/`).

```mermaid
graph TD
    P0["P0: Knowledge/Configuration Plane"]
    P1["P1: Partition"]
    P2["P2: Lift and Flow Recovery"]
    P3["P3: SSA Construction and Simplification"]
    P4["P4: Calls, Prototypes and ABIs"]
    P5["P5: Type System and Inference"]
    P6["P6: Variables, Merge and Stack Layout"]
    P7P8["P7-P8: Regions and Structure Recovery"]
    P9["P9: Emission and Output Languages"]

    P0 --> P1
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5
    P5 --> P6
    P6 --> P7P8
    P7P8 --> P9
```

The actual pass order is managed by `universal_sched` in [decompiler/crates/kuna-decomp/src/infra/universalaction.rs](). Decision points within these phases are exposed as settable options (`--option NAME VALUE`) [docs/agents.md:99-103]().

For details, see [Architecture and the Phase Model](#1.2) and [Decompiler Pipeline (kuna-decomp)](#4).

Sources:
- [docs/agents.md:98-103]()

## Getting Started

To build and test Kuna, you only need a Rust toolchain. The `Makefile` provides convenient targets for common development tasks.

For details, see [Getting Started: Build, Test, Make Targets](#1.1).

Sources:
- [README.md:98-99]()
- [docs/agents.md:30-31]()

## Architecture and the Phase Model

The `Architecture` object is central to Kuna, encapsulating the knowledge plane (P0) and orchestrating the P1–P9 decompilation phases. The `phases.toml` file defines the phase configuration, and the `docs/spec` chapters provide normative algorithms for each phase.

For details, see [Architecture and the Phase Model](#1.2).

Sources:
- [docs/agents.md:98-103]()

---

