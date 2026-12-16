<!-- source: DeepWiki mcp.deepwiki.com · repo ejfkdev/ddc · page 5 Testing, Benchmarks and Release · fetched 2026-11-16 -->

# Testing, Benchmarks and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ddc-cli/tests/subcommands.rs](crates/ddc-cli/tests/subcommands.rs)
- [docs/validation.md](docs/validation.md)
- [docs/zh-CN/validation.md](docs/zh-CN/validation.md)

</details>



## Purpose and Scope

This page provides an overview of the quality assurance, testing suites, performance benchmarking, corpus validation, and continuous delivery infrastructure for `ddc`. The project maintains strict validation gates combining automated CLI subcommand integration tests, DEX instruction fixtures, multi-megabyte real-world APK corpus parsing checks, and cross-platform release automation. 

For detailed technical breakdowns, see the child pages:
- [Integration and Fixture Tests](#5.1)
- [Validation Corpus, Benchmarks and Optimization History](#5.2)
- [CI/CD and Release Pipeline](#5.3)

---

## 5.1 Integration and Fixture Tests

The testing architecture of `ddc` centers around end-to-end integration tests that execute the compiled CLI binary against representative input files and static DEX fixtures. Subcommand integration tests verify fast-path progressive analysis features like manifest decoding, class listing, symbol searching, and method reference resolution (`[crates/ddc-cli/tests/subcommands.rs:1-14]()`).

Fixtures such as `hello.dex` located under `crates/ddc-dec/tests/fixtures/` provide baseline Dalvik instruction sequences for testing instruction decoding, code item parsing, and translation correctness (`[crates/ddc-cli/tests/subcommands.rs:16-20]()`). Additionally, binary XML manifests (`[crates/ddc-cli/tests/subcommands.rs:22-26]()`) validate Android resource parsing pipelines (`axml.rs`) against production app structures.

```mermaid
graph TD
    subgraph NaturalLanguage["Test Scenarios"]
        A["CLI Subcommand Tests"] --> B["Manifest Decodes"]
        A --> C["Class Filtering & Info"]
        A --> D["Findrefs Search Kinds"]
    end
    subgraph CodeSpace["Code Entities"]
        B --> E["crates/ddc-cli/tests/subcommands.rs::manifest_decodes_real_axml"]
        C --> F["crates/ddc-cli/tests/subcommands.rs::listclasses_filters"]
        D --> G["crates/ddc-cli/tests/subcommands.rs::findrefs_all_four_kinds"]
        E --> H["crates/ddc-cli/src/axml.rs"]
    end
    style NaturalLanguage fill:none,stroke:none
    style CodeSpace fill:none,stroke:none
```
Sources: `crates/ddc-cli/tests/subcommands.rs:1-217`

For detailed information on subcommand test suites, xapk/container extraction tests, and DEX fixtures, see [Integration and Fixture Tests](#5.1).

---

## 5.2 Validation Corpus, Benchmarks and Optimization History

To ensure robustness across arbitrary third-party compiled software, `ddc` is validated against a substantial corpus of real-world production Android applications (`[docs/validation.md:1-11]()`). The corpus validation framework processes multi-megabyte APK files containing millions of classes and verifies output syntax conformity by piping emitted `.java` files through `javac`'s parse phase (`-XDshould-stop.ifNoError/ifError=PARSE`) (`[docs/validation.md:5-10]()`).

Corpus runs track wall-clock execution time and peak Resident Set Size (RSS) metrics across diverse codebases, driving iterative optimizations for identifier sanitization, keyword collision handling, and memory-mapped file loading (`[docs/validation.md:12-26]()`, `[docs/validation.md:31-70]()`).

```mermaid
graph TD
    subgraph NaturalLanguage["Corpus Validation Space"]
        W1["Real-World APK Corpus"] --> W2["Decompilation Pipeline"]
        W2 --> W3["Javac Syntax Gate"]
        W3 --> W4["Optimization Fixes"]
    end
    subgraph CodeSpace["Code Entities"]
        W1 --> C1["docs/validation.md"]
        W2 --> C2["crates/ddc-dec/src/classdec.rs"]
        W3 --> C3["javac parse phase"]
        W4 --> C4["crates/ddc-dec/src/passes.rs"]
    end
    style NaturalLanguage fill:none,stroke:none
    style CodeSpace fill:none,stroke:none
```
Sources: `docs/validation.md:1-79`, `docs/zh-CN/validation.md:1-87`

For detailed benchmarking figures, error mitigation strategies, and APK performance tallies, see [Validation Corpus, Benchmarks and Optimization History](#5.2).

---

## 5.3 CI/CD and Release Pipeline

Delivery and distribution of `ddc` are automated via GitHub Actions workflows and build helper scripts. The release infrastructure handles cross-compilation target matrices, binary stripping, and optional UPX binary compression to minimize distribution footprint. Version numbering and tag synchronization are coordinated via utility release scripts (`scripts/release.sh`).

For details on the release configuration, workflow definitions, and cross-platform compilation matrices, see [CI/CD and Release Pipeline](#5.3).

---

