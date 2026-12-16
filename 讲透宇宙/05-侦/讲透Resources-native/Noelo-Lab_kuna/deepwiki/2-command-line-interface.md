<!-- source: DeepWiki mcp.deepwiki.com · repo Noelo-Lab/kuna · page 2 Command Line Interface · fetched 2026-11-16 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [decompiler/crates/kuna-cli/tests/decompile_all_cli.rs](decompiler/crates/kuna-cli/tests/decompile_all_cli.rs)
- [decompiler/crates/kuna-cli/tests/decompile_cli.rs](decompiler/crates/kuna-cli/tests/decompile_cli.rs)
- [decompiler/crates/kuna-cli/tests/decompile_project_cli.rs](decompiler/crates/kuna-cli/tests/decompile_project_cli.rs)
- [decompiler/crates/kuna-cli/tests/integration.rs](decompiler/crates/kuna-cli/tests/integration.rs)
- [decompiler/crates/kuna-console/src/engine.rs](decompiler/crates/kuna-console/src/engine.rs)
- [decompiler/crates/kuna-console/src/kuna_console/tests.rs](decompiler/crates/kuna-console/src/kuna_console/tests.rs)
- [decompiler/crates/kuna-console/src/project.rs](decompiler/crates/kuna-console/src/project.rs)
- [docs/cli.md](docs/cli.md)
- [docs/spec/00-overview.md](docs/spec/00-overview.md)
- [docs/spec/01-program-prep.md](docs/spec/01-program-prep.md)

</details>



This section provides a high-level overview of the `kuna` command-line interface (CLI) binary, the main user-facing entrypoint for the kuna decompiler system. It explains the overall structure of the CLI commands and their families, outlines how the CLI drives the underlying engine, and links to child pages for detailed reference and usage information on each group of subcommands.

---

## Overview of the `kuna` CLI Binary

The primary CLI binary is a single Rust executable named `kuna`. This binary consolidates comprehensive decompilation and analysis functionalities under multiple subcommands, each targeting a specific aspect of binary reverse engineering workflows.

- The CLI serves as a front to the entire pipeline, from initial loading and analysis of executable files, through per-function decompilation, to inspection queries like cross-references and string extraction.
- It also manages compilation and verification of processor specs, integration with external agents, and testing and benchmarking suites.
- `kuna` dispatches subcommands internally via a command handler table that associates each subcommand string with the responsible function (see `decompiler/crates/kuna-cli/src/main.rs`, lines 40-63).

Invoking `kuna` with `--help` or without arguments prints usage instructions listing all available subcommands and accepts common flags like `--version`.

Subcommand help is available for each via standard `kuna <subcommand> --help`, providing command-line flag descriptions and JSON output schema details without requiring input files. This aids both interactive exploration and automation.

Error diagnostics, especially for early loading issues or invalid flags, are designed to be clear and robust, and there are graceful fallbacks for corrupted binaries or malformed headers (see `docs/cli.md`, lines 15-80).

---

## Major Subcommand Families

The `kuna` CLI surface can be logically grouped into families based on their roles and scope in the analysis/decompilation lifecycle.

```mermaid
graph TB
  CLI["kuna CLI binary"]
  CLI --> DecompileCmds["Decompile Commands"]
  CLI --> InspectCmds["Inspection Commands"]
  CLI --> OptionsCmds["Options, Modes, Catalog and Assertions"]
  CLI --> SpecsCmd["Specs and Compilation"]
  CLI --> TestCmd["Test and Baseline"]
  CLI --> IntegrationCmds["Integrations and Skills"]

  DecompileCmds --> Decompile["decompile"]
  DecompileCmds --> DecompileAll["decompile-all", "functions"]
  DecompileCmds --> DecompileProject["decompile-project"]
  DecompileCmds --> DecompileGraph["decompile-graph"]

  InspectCmds --> Xrefs["xrefs"]
  InspectCmds --> Strings["strings"]
  InspectCmds --> Disassemble["disassemble", "read"]
  InspectCmds --> Crypto["crypto"]
  InspectCmds --> Unpack["unpack"]

  OptionsCmds --> Catalog["catalog"]
  OptionsCmds --> Modes["modes"]
  OptionsCmds --> AssertDeclarations["install-skill", "assert", "option"]

  SpecsCmd --> Specs["specs"]

  TestCmd --> Test["test"]
```

**Explanation:**

- **Decompile Commands** — For driving whole-binary or single-function decompilation passes with fine control over parallelism, streaming, callee-first ordering, and result export.

- **Inspection Commands** — Query-oriented commands used for exploring cross-references, extracting strings, disassembly, crypto analysis, and unpacking.

- **Options, Modes, Catalog, and Assertions** — Configuration and metadata controls, including the curated catalog of settable P0 options, mode presets, CLI assertions, and skill installations that embed LLM agents and scripted reasoning.

Child pages cover these topics in full detail.

Sources: `decompiler/crates/kuna-cli/src/main.rs:44-63`()

---

## Decompile Commands

The bulk of functional activity is in "decompile" and its sibling commands:

- `decompile` — Single-function decompilation invoking the internal engine (`decomp_dbg`), capturing and printing C source or JSON.
- `decompile-all` / `functions` — Batch decompilation over all or filtered functions with options for concurrency, discovery oracles, and error handling.
- `decompile-project` — Export decompiled code as a project layout with streaming and batch processing.
- `decompile-graph` — Output function call graph-centric views, with labelling and structural options for interactive analysis.

These commands share core loader and architecture initialization code, support mode presets (e.g. `reliable`, `fast`), and employ complex options such as function bounds and assertions.

The decompilation pipeline reads whole-binary facts produced by `kuna-analysis` and uses P0–P9 phase processing in `kuna-decomp` to transform each function.

For details, see [Decompile Commands](#2.1).

Sources: 
- `decompiler/crates/kuna-cli/src/decompile_all.rs:1-131`()
- `decompiler/crates/kuna-cli/src/decompile.rs:1-162`()
- `decompiler/crates/kuna-cli/src/main.rs:44-63`()

---

## Inspection Commands

A suite of commands provide detailed querying and low-level code views:

- `xrefs` — Find cross-reference relationships by address or symbol name.
- `strings` — Extract string literals with encoding and filtering options, linked with data and code references.
- `disassemble` — Text or JSON disassembly for ranges or named functions.
- `read` — Hex dump views complementing disassembly.
- `crypto` — Analysis of embedded cryptographic constructs.
- `unpack` — Detection and unpacking of packed executables or compressed segments.

These commands rely on specialized analyzers in `kuna-analysis` that run during loading and preparation, and display results in structured JSON or text.

For details, see [Inspection Commands: xrefs, strings, disassemble, read, crypto, unpack](#2.2).

Sources:
- `decompiler/crates/kuna-cli/src/xrefs.rs` (not shown, implied)
- `decompiler/crates/kuna-cli/src/strings.rs` (not shown, implied)
- `decompiler/crates/kuna-cli/src/disassemble.rs`()
- `decompiler/crates/kuna-cli/src/crypto.rs` (not shown, implied)
- `decompiler/crates/kuna-cli/src/unpack.rs` (not shown, implied)
- `decompiler/crates/kuna-cli/src/main.rs:44-63`()

---

## Options, Modes, Catalog and Assertions

Configuration management subcommands provide:

- A catalog of P0 settable options, exposing toggles that enable/disable program-prep analysis passes and decompiler features.
- A set of named "modes" defining presets which balance reliable vs aggressive analysis or speed vs completeness.
- The `--option` flag machinery that dispatches configuration settings seamlessly into the engine's option database.
- The `--assert` directive plane to declare invariant or heuristic assertions checked at runtime to catch assumption violations.
- `install-skill` installs embedded intelligent-assistant skills for LLM agents to use, far more efficient than querying the CLI raw.

This layer sits at the P0 knowledge plane and orchestrates enabling/disabling passes and analysis heuristics which affect all other subcommands' behavior.

For details, see [Options, Modes, Catalog and Assertions](#2.3).

Sources:
- `docs/options.md` (not shown)
- `decompiler/crates/kuna-cli/src/skill.rs` (not shown)
- `decompiler/crates/kuna-cli/src/assertdecl.rs` (not shown)
- `decompiler/crates/kuna-cli/src/catalog.rs` (not shown)
- `decompiler/crates/kuna-cli/src/main.rs:44-63`()

---

## Other Commands and Integration Points

There are additional utility and integration commands accessible through `kuna` to round out the reverse engineering workflow:

- `specs` — Work with SLEIGH processor specifications: compile, verify, and sync upstream Ghidra specs.
- `test` — Run unit and datatest suites verifying behavior, baseline comparisons, regression tests.
- `catalog`, `modes` — Query or dump configuration catalogs and presets.
- Agent integration commands, e.g. `install-skill`, facilitate interaction with modern interactive Large Language Models embedding knowledge about the decompiler.

---

## Architectural Bridge: CLI to Core Crates

The CLI drives two principal crates:

- `kuna-analysis` — the program prep tier (P0–P1) responsible for loading object files, running entry discovery, symbol extraction, and annotation analysis passes. It emits additive "fact" outputs that seed the knowledge plane.
- `kuna-decomp` — the per-function decompilation tier (P2–P9), which reads knowledge from the database layer, constructs IRs, applies the phased analysis pipeline, and emits code or other representations.

```mermaid
flowchart TD
  CLI["kuna CLI Binary"]
  Analysis["kuna-analysis\n(P0–P1 Program Preparation)"]
  Knowledge["Knowledge Plane\n(Symbol DB, Facts)"]
  Decompiler["kuna-decomp\n(P2–P9 Decompilation Pipeline)"]
  Output["Text / JSON / Project / Graph Output"]

  CLI -->|Load Binaries, Run Passes| Analysis
  Analysis -->|Commit Facts| Knowledge
  CLI -->|Query / Configure| Knowledge
  CLI -->|Request Function Decomp| Decompiler
  Decompiler --> Output
```

Sources:  
- `decompiler/crates/kuna-cli/src/main.rs:60-63`  
- `docs/spec/00-overview.md:37-107`  
- `docs/spec/01-program-prep.md:9-105`  
- `decompiler/crates/kuna-analysis/src/passes.rs:1-110`  

---

## How These Subcommands Interrelate

- The initial loading and preparation of the binary (in `kuna-analysis`) is always done once and cached in a 'stash → flags → gated commit' manner via the internal `ConsoleProgram` engine. This tightly controls which analysis passes are run based on CLI flags and environment.
- Decompile commands rely on the committed knowledge plane facts to perform their syntax reconstruction in `kuna-decomp`.
- Inspection commands query the knowledge plane or run lightweight analyses on demand.
- Options and modes configure which analyses run and how aggressive they behave in both tiers.
- Project and graph commands build upon the decompile commands but add batch control, streaming, and call-graph ordering.
- Skill installation commands embed AI-assist knowledge unlocking external integrations.

This layered design enforces separation but allows rich configurability and reuse for different analysis purposes.

---

# Child Pages

For complete usage and technical detail on each command family and their internal workflow, see the linked child pages:

- [Decompile Commands](#2.1) — details on all decompilation-related commands including project streaming, job parallelism, and callee-first ordering.

- [Inspection Commands: xrefs, strings, disassemble, read, crypto, unpack](#2.2) — reference for query commands and supported analyzers.

- [Options, Modes, Catalog and Assertions](#2.3) — comprehensive catalog of options, mode presets, assertion directives, and skill installation.

---

This overview encapsulates the `kuna` CLI structure at a high level and provides the roadmap for effectively using the tool through its diverse command set.

# Summary Table of Key Commands and Categories

| Command Family                | Commands                                         | Description                                                    |
|------------------------------|-------------------------------------------------|----------------------------------------------------------------|
| Decompile Commands            | `decompile`, `decompile-all`, `decompile-project`, `decompile-graph`, `functions` | Whole-binary and per-function decompilation with concurrency, feedback, and project export support. |
| Inspection Commands           | `xrefs`, `strings`, `disassemble`, `read`, `crypto`, `unpack` | Various analysis and lookup queries on extracted binary information. |
| Options, Modes, and Assertion | `catalog`, `modes`, `install-skill`, plus `--option`, `--assert` flags | Configuration presets, option catalogs, declarative assertions, and AI skill installation. |
| Specs and Testing             | `specs`, `test`                                  | Processor spec compilation and verification, test suite execution. |
| Integrations and Agent Skills | `install-skill`                                  | Embedded skill installation for AI agent integrations.         |

Sources:  
- `decompiler/crates/kuna-cli/src/main.rs:1-132`  
- `docs/cli.md:1-130`  
- `decompiler/crates/kuna-cli/src/decompile_all.rs:1-131`  
- `decompiler/crates/kuna-cli/src/decompile.rs:1-162`  
- `docs/spec/00-overview.md:37-113`  
- `docs/spec/01-program-prep.md:1-105`  
- `decompiler/crates/kuna-analysis/src/passes.rs:1-107`  
- `decompiler/crates/kuna-console/src/engine.rs:1-155`

---

