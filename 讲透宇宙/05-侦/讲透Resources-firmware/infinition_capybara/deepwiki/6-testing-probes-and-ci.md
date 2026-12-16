<!-- source: DeepWiki mcp.deepwiki.com · repo infinition/capybara · page 6 Testing, Probes and CI · fetched 2026-11-16 -->

# Testing, Probes and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/emulator_tests.rs](tests/emulator_tests.rs)

</details>



This page provides an overview of the verification harnesses, reverse-engineering probes, and release automation used in `capybara`. The verification ecosystem ensures correctness of the ARMv7-M CPU core, memory bus routing, peripheral emulation, and GUI rendering before building desktop or web targets.

For deep technical details, refer to the respective child pages:
- [Test Suites](#6.1) — Covers unit tests in `tests/emulator_tests.rs` [tests/emulator_tests.rs:1-185]() and simulation tests.
- [Reverse-Engineering Probes (examples/)](#6.2) — Covers the catalogue of over 50 probe binaries used for hardware reverse engineering.
- [Build, Packaging and Release](#6.3) — Covers `build.rs`, resource embedding, GitHub Actions workflows, and packaging.

---

## Architecture Overview: Verification & Release Pipeline

The following diagram bridges the natural language concepts of testing, probing, and release packaging to the actual code entities and files that implement them in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["CPU Unit Tests"]
        B["Hardware Probes"]
        C["Release Automation"]
    end

    subgraph "Code Entity Space"
        D["tests/emulator_tests.rs"] -->|"Thumb16::execute & Thumb32::execute"| E[Registers & Nvic]
        F["examples/"] -->|"Sonix SNC73410 Analysis"| G[Peripherals & MemoryBus]
        H["build.rs"] -->|"Winresource & Icons"| I[GitHub Actions Workflows]
    end

    A ==> D
    B ==> F
    C ==> H

    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px,color:#000000;
```
*Diagram 1: Mapping verification concepts to code modules.*

Sources: `tests/emulator_tests.rs:1-185`

---

## 6.1. Test Suites

The test suite validates individual instruction decoders, bus behavior, and simulation loops without requiring external proprietary firmware ROM dumps (which are omitted from version control) [tests/emulator_tests.rs:9-28](). When firmware dumps are absent, tests relying on `REAL_DUMP` remain neutral or exercise stubbed routines [tests/emulator_tests.rs:9-17]().

Unit tests thoroughly cover:
- Thumb-16 and Thumb-32 instructions (`test_thumb16_mov_and_add`, `test_thumb32_movw_movt`) [tests/emulator_tests.rs:31-65]().
- Memory store/load alignments and word sizing (`str_word_immediate_ecrit_32_bits_pas_un_octet`) [tests/emulator_tests.rs:68-85]().
- Bitfield operations, conditional branching (`cbz_et_cbnz_visent_la_bonne_adresse`), and table-indexed branching (`tbb_et_tbh_branchent_via_la_table`) [tests/emulator_tests.rs:88-169]().

For detailed test coverage, helper functions, and simulation assertions, see [Test Suites](#6.1).

Sources: `tests/emulator_tests.rs:1-185`

---

## 6.2. Reverse-Engineering Probes (`examples/`)

To reverse-engineer the Sonix SNC73410 microcontroller and Tamagotchi Paradise firmware behavior, `capybara` includes a directory of over 50 probe binaries [examples/](). These standalone utilities target specific hardware subsystems, allowing developers to isolate and analyze:
- Clock synchronization, scene graphs, and audio sound generation.
- UART telemetry streaming, replay tools, and performance benchmarking.
- Memory mapping anomalies and XIP flash decryption keys.

For a full catalogue of probe utilities and how they interact with the emulator runtime, see [Reverse-Engineering Probes (examples/)](#6.2).

Sources: `tests/emulator_tests.rs:9-17`

---

## 6.3. Build, Packaging and Release

The build and release pipeline automates compilation, asset embedding, and multi-platform packaging. Build scripts handle pre-flight checks, dependency resolution, and resource compilation (such as Windows icon embedding via `winresource`). GitHub Actions workflows orchestrate continuous integration testing across targets and build release artifacts.

```mermaid
graph TD
    subgraph "Pipeline Stages"
        J["Cargo Build"] --> K["build.rs Script"]
        K --> L["Resource Embedding"]
        L --> M["GitHub Actions CI"]
        M --> N["Debian & Binary Artifacts"]
    end

    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px,color:#000000;
```
*Diagram 2: Build and release pipeline components.*

For configuration flags, environment variables (`SONIX_DEVICE_KEY`, `SONIX_DUMPS`), and release script details, see [Build, Packaging and Release](#6.3).

Sources: `tests/emulator_tests.rs:9-18`

---

