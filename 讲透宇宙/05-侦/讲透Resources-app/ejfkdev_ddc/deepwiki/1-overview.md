<!-- source: DeepWiki mcp.deepwiki.com · repo ejfkdev/ddc · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/optimization.md](docs/optimization.md)
- [docs/zh-CN/architecture.md](docs/zh-CN/architecture.md)
- [docs/zh-CN/optimization.md](docs/zh-CN/optimization.md)

</details>



`ddc` is a high-performance Android DEX-to-Java decompiler and progressive query command-line interface written in Rust. It is designed to decompile real-world, large-scale APKs rapidly while guaranteeing that its output compiles cleanly under `javac` with zero syntax errors. Beyond full decompilation, `ddc` functions as a progressive analysis tool, enabling developers to inspect APK metadata, resources, manifests, and cross-references in milliseconds without running a full decompile pass.

For installation instructions, basic invocations, output modes, localization via `DDC_LANG`, and exit codes, see [Getting Started and Usage](#1.1). For details on Cargo workspace members, the internal dependency graph, release profiles, and native dependencies like `mimalloc`, see [Workspace and Build Configuration](#1.2).

Sources: [`README.md:1-12`](), [`README.md:40-43`]()

---

## Workspace Layout and Crate Architecture

The `ddc` codebase is structured as a Cargo workspace containing three primary crates, coupled with [`jdc-core`](https://crates.io/crates/jdc-core) as its machine-neutral back-end library. 

```mermaid
graph TD
    CLI["ddc-cli (crates/ddc-cli)"] -->|Loads APK/ZIP & Routes| DEX["ddc-dex (crates/ddc-dex)"]
    CLI -->|Invokes Decompiler| DEC["ddc-dec (crates/ddc-dec)"]
    DEX -->|Provides Parsed DexFile & insn| DEC
    DEC -->|Uses Machine-Neutral Core| CORE["jdc-core (external crate)"]
    
    subgraph "Code Entity Space"
      CLI_Ent["main.rs / browse.rs / inputs.rs"]
      DEX_Ent["file.rs / insn.rs / code.rs"]
      DEC_Ent["lift.rs / method.rs / passes.rs / classdec.rs"]
    end
```
*Figure 1: Workspace component layout bridging system-level crates to internal modules.*

Sources: [`docs/architecture.md:5-19`](), [`README.zh-CN.md:35-37`]()

---

## Decompilation and Processing Pipeline

The core decompilation flow processes raw DEX byte arrays through fault-tolerant parsing, instruction decoding, register-to-IR lifting, fixpoint control-flow structuring, and Java source emission.

```mermaid
graph LR
    Bytes["Raw DEX Bytes"] -->|Parsed via file.rs| DexFile["ddc-dex::DexFile"]
    DexFile -->|Decoded via insn.rs| CFG["Method CFG & insns"]
    CFG -->|Lifted via lift.rs| IR["Register IR / Pending Views"]
    IR -->|Refined via passes.rs| Struct["Structured Blocks (jdc-core)"]
    Struct -->|Emitted via classdec.rs| Java["Java Source Files"]
```
*Figure 2: Data pipeline mapping input bytecode bytes through file parsing, lifting, refinement, and final emission.*

Sources: [`docs/architecture.md:14-19`](), [`docs/architecture.md:36-66`]()

---

## Key Features

* **Real-World Speed & Scale:** Parallel multi-dex loading and dynamic work queues enable large APKs (such as the 226 MB `weibo` app containing 98,000 classes) to decompile in approximately 6 seconds. Pathological methods are isolated on monitored threads with strict deadlines.
* **`javac` Verified Output:** Full multi-APK verification corpora demonstrate that hundreds of thousands of emitted files compile under `javac` without syntax errors. Case-variant class name pairs (e.g., `X/Cua` vs `X/cua`) are safely preserved as distinct files.
* **Progressive Query Engine:** Over 20 subcommands allow quick inspection of strings, method references, hierarchies, manifests, and individual class/method bodies without full disk writes.
* **DEX Version Support:** Full parsing support for versions `035` through `041`, including `invoke-custom`, `LambdaMetafactory`, `StringConcatFactory` folding, and multi-dex container handling.
* **Bilingual Localization:** Automatic message resolution via `DDC_LANG=zh|en` with an English fallback.

Sources: [`README.md:13-43`](), [`docs/architecture.md:76-90`]()

---

## Documentation Map

| Documentation Section | Scope and Focus |
|---|---|
| [Architecture](docs/architecture.md) | Crates, lift/structure/emit pipeline, DEX versions, and `invoke-custom` handling. |
| [CLI Reference](docs/cli.md) | Comprehensive catalog of options, flags, and subcommand behaviors. |
| [Subcommands](docs/subcommands.md) | Progressive analysis operations and query performance notes. |
| [Validation & Benchmarks](docs/validation.md) | Real-world APK corpus metrics, `javac` parse gates, and historical performance optimizations. |

Sources: [`README.md:146-152`]()

---

