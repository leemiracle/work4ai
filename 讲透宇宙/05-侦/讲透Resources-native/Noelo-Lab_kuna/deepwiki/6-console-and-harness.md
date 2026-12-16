<!-- source: DeepWiki mcp.deepwiki.com · repo Noelo-Lab/kuna · page 6 Console and Harness · fetched 2026-11-16 -->

# Console and Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/crates/kuna-console/src/lib.rs](decompiler/crates/kuna-console/src/lib.rs)

</details>



This page provides a high-level overview of the `decomp_dbg` console, the engine bootstrap process, and the `datatest` harness used for testing. It serves as a parent page, linking to more detailed child pages for specific topics.

The `kuna-console` crate [decompiler/crates/kuna-console/src/lib.rs:1-18]() is central to these functionalities, porting the interactive and test command surfaces from the upstream Ghidra decompiler. This includes the `interface`, `ifaceterm`, and `ifacedecomp` modules, which handle command dispatch, terminal interaction, and all `decomp_dbg` console commands, respectively. It also incorporates the C-declaration parser and the `datatest` runner. The binaries `decomp_dbg` and `decomp_test_dbg` are direct ports, allowing the existing XML datatests and Python harness to drive the Rust engine without modification [decompiler/crates/kuna-console/src/lib.rs:12-15]().

## Console Engine and Commands

The `decomp_dbg` console provides an interactive environment for debugging and inspecting the decompiler's state. It is bootstrapped by the `ConsoleProgram` and utilizes a "stash → flags → gated commit" protocol for managing decompiler options and state. Commands are dispatched through the `ifacedecomp` module [decompiler/crates/kuna-console/src/lib.rs:7](), allowing users to interact with various aspects of the decompiler. The console also includes a C-declaration parser [decompiler/crates/kuna-console/src/lib.rs:9-10]() for defining types and structures, and supports entry selectors for targeting specific functions or code regions. A build stamp mechanism is also integrated.

For a detailed explanation of the console's architecture, command structure, and the bootstrap process, see [Console Engine and Commands](#6.1).

### Console Architecture

```mermaid
graph TD
    A[User Input] --> B("kuna-console::ifaceterm::read_line()")
    B --> C("kuna-console::interface::IfaceStatus::execute_command()")
    C --> D{Command Dispatch}
    D -- "ifacedecomp commands" --> E("kuna-console::ifacedecomp::*")
    D -- "Grammar/C-declaration Parser" --> F("kuna-console::grammar::*")
    E --> G[Decompiler Engine]
    F --> G
    G --> H[Output]

    subgraph "Console Engine"
        C
        D
        E
        F
    end
```
Sources: [decompiler/crates/kuna-console/src/lib.rs:5-10]()

## Testing: Datatests, Stages and Baselines

The `kuna` project employs a robust testing framework centered around `datatests` and `stages` XML cases. These tests are executed by the `decomp_test_dbg` harness [decompiler/crates/kuna-console/src/lib.rs:12](), which drives the Rust decompiler engine using the same command surface as the interactive console. Test results are compared against `baseline.json` and `baseline-stages.json` files to ensure correctness and prevent regressions. The `cargo verify_*` suites provide automated verification, and specialized tools exist for reproducing hangs (`hang-repro`) and testing CLI JSON outputs.

For an in-depth look at the testing methodology, including the structure of `datatests` and `stages` XML, baseline management, and the various verification suites, see [Testing: Datatests, Stages and Baselines](#6.2).

### Datatest Harness Overview

```mermaid
graph TD
    A[tests/datatests/*.xml] --> B("decomp_test_dbg")
    C[tests/stages/*.xml] --> B
    B --> D("kuna-console::ifacedecomp::*")
    D --> E[Decompiler Engine]
    E --> F[Output]
    F --> G("baseline.json")
    F --> H("baseline-stages.json")
    G -- "Comparison" --> I[Test Result]
    H -- "Comparison" --> I
    I --> J("cargo verify_* suites")

    subgraph "Datatest Harness"
        B
        D
        E
        F
        G
        H
        I
    end
```
Sources: [decompiler/crates/kuna-console/src/lib.rs:12-15]()

---

