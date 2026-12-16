<!-- source: DeepWiki mcp.deepwiki.com · repo mattcurrie/mgbdis · page 3 Testing and CI · fetched 2026-11-16 -->

# Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [test/Makefile](test/Makefile)

</details>



## Purpose and Scope

The testing and continuous integration infrastructure of `mgbdis` verifies the correctness of the disassembler through an end-to-end round-trip pipeline. This pipeline ensures that assembling a reference source file produces a Game Boy ROM (`.gb`), disassembling that ROM reconstructs identical source code and assets, and rebuilding the disassembly yields a binary with exact byte-for-byte parity against the original ROM. 

This page provides a high-level overview of the test harnesses, test source files, expected baselines, and CI workflows. For deeper technical details, refer to the child pages linked below:
- Test Harness: [Test Harness (test/Makefile)](#3.1)
- Test ROM Source: [Test ROM Source](#3.2)
- Expected Output Baselines: [Expected Output Baselines](#3.3)
- CI Pipeline: [GitHub Actions Workflow](#3.4)

Sources: `[test/Makefile:1-42]()`, `[.github/workflows/test.yml:1-45]()`

---

## End-to-End Verification Pipeline

The verification process follows a multi-stage flow starting from test source compilation and ending with binary comparison. 

### Pipeline Flow Diagram

```mermaid
graph TD
    subgraph "NaturalLanguageSpace: Build and Test Pipeline"
      A["TestAssemblySource"] -->|"rgbasm/rgblink"| B["TestRomBinary"]
      B -->|"mgbdis.py"| C["DisassembledOutput"]
      C -->|"diff"| D["ExpectedBaselines"]
      C -->|"make -C disassembly"| E["RebuiltRomBinary"]
      B -->|"xxd diff"| E
    end

    subgraph "CodeEntitySpace: Repository Files"
      F["test/src/test.asm"] -->|"test/Makefile:14-22"| G["test/gb"]
      G -->|"test/Makefile:25-31"| H["disassembly/"]
      H -->|"test/Makefile:29-30"| I["test/expected/"]
      H -->|"test/Makefile:33-38"| J["disassembly/game.gb"]
      G -->|"test/Makefile:36-38"| J
    end

    A -.-> F
    B -.-> G
    C -.-> H
    D -.-> I
    E -.-> J
```
*Figure 1: High-level mapping of the end-to-end verification pipeline from natural language concepts to concrete code entities.*

Sources: `[test/Makefile:14-38]()`

---

## Test Harness Summary

The test harness is managed via a dedicated `Makefile` located in the `test/` directory. It coordinates cleaning artifacts, building the test ROM, running the disassembler, diffing text output against expectations, and rebuilding the disassembled project to verify binary equivalence.

For details on individual `make` targets (`all`, `clean`, `test-disasm`, `test-built`, `update-expected`) and the byte-parity check, see [Test Harness (test/Makefile)](#3.1).

Sources: `[test/Makefile:1-42]()`

---

## Test ROM Source Summary

The test ROM sources (`src/test.asm`, `src/charmap.asm`, and `src/font.asm`) alongside `test.sym` exercise specific features of `mgbdis`, including instruction decoding, custom character maps, text blocks, padding, and graphics extraction.

For details on how these source assets trigger specific disassembler paths, see [Test ROM Source](#3.2).

Sources: `[test/Makefile:14-17](), [test/Makefile:28]()`

---

## Expected Output Baselines Summary

The `test/expected/` directory houses the golden master files (`bank_000-003.asm`, `game.asm`, `hardware.inc`, graphics assets) used to validate disassembler regression behavior.

For a walkthrough of these baselines and instructions on updating them via `make update-expected`, see [Expected Output Baselines](#3.3).

Sources: `[test/Makefile:29](), [test/Makefile:40-42]()`

---

## GitHub Actions Workflow Summary

Continuous integration is automated via GitHub Actions in `.github/workflows/test.yml`. The workflow triggers on pushes and pull requests to the `master` branch, bootstraps the RGBDS toolchain from official releases, and executes the test suite.

For details on workflow triggers, toolchain setup, and job execution, see [GitHub Actions Workflow](#3.4).

Sources: `[.github/workflows/test.yml:1-45]()`

---

