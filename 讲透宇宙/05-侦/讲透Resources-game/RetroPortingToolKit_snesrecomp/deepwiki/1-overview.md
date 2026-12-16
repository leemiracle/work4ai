<!-- source: DeepWiki mcp.deepwiki.com · repo RetroPortingToolKit/snesrecomp · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [THIRD_PARTY_ATTRIBUTION.md](THIRD_PARTY_ATTRIBUTION.md)
- [recompiler/snes65816.py](recompiler/snes65816.py)
- [recompiler/v2/cfg_loader.py](recompiler/v2/cfg_loader.py)
- [recompiler/v2/codegen.py](recompiler/v2/codegen.py)
- [recompiler/v2/decoder.py](recompiler/v2/decoder.py)
- [recompiler/v2/emit_bank.py](recompiler/v2/emit_bank.py)
- [recompiler/v2/emit_function.py](recompiler/v2/emit_function.py)
- [runner/src/common_cpu_infra.c](runner/src/common_cpu_infra.c)
- [runner/src/common_cpu_infra.h](runner/src/common_cpu_infra.h)
- [runner/src/common_rtl.c](runner/src/common_rtl.c)
- [runner/src/common_rtl.h](runner/src/common_rtl.h)
- [runner/src/snes/cart.c](runner/src/snes/cart.c)
- [runner/src/snes/cart.h](runner/src/snes/cart.h)
- [runner/src/snes/sdd1.c](runner/src/snes/sdd1.c)
- [runner/src/snes/sdd1.h](runner/src/snes/sdd1.h)
- [runner/src/snes/snes_other.c](runner/src/snes/snes_other.c)
- [tests/v2/run_tests.py](tests/v2/run_tests.py)
- [tools/v2_regen.py](tools/v2_regen.py)

</details>



## Purpose and Scope
`snesrecomp` is a general-purpose static recompiler for the Super Nintendo Entertainment System (Super Famicom) `[README.md:9-12]()`. It translates 65816 machine code into C source files, compiles them into a native executable, and links them against a shared runtime that emulates surrounding hardware like the PPU, APU, DSP, DMA, cartridge mappers, and enhancement chips `[README.md:9-18]()`. 

This page provides a high-level architectural view of the system. For hands-on instructions on starting a project, see [Getting Started: Creating a Game Project](#1.1). For details on compilation and distribution pipelines, see [CLI and SDK Tooling](#1.2).

Sources: `README.md:9-18`

---

## Architecture Overview

The system pipeline consists of a Python-based recompiler backend that ingests ROMs and generates C translation units, coupled with a C-based runtime environment (`runner/`) that executes the generated code alongside hardware emulation models.

Title: SNESRecomp System Pipeline Architecture
```mermaid
graph TD
    subgraph PythonRecompiler ["Python Recompiler (recompiler/v2/)"]
        ROM["ROM Image (.sfc/.smc)"] --> Dec[decoder.py]
        Dec --> CFG[cfg.py]
        CFG --> Low[lowering.py]
        Low --> CG[codegen.py]
        CG --> GenC["Generated C Files (bank*_v2.c)"]
    end

    subgraph CRuntime ["C Runtime (runner/src/)"]
        GenC --> CInfra[common_cpu_infra.c]
        CInfra --> RTL[common_rtl.c]
        RTL --> PPU[snes/ppu.c]
        RTL --> APU[snes/apu.c]
        RTL --> Cart[snes/cart.h]
    end

    GenC --> Reg[v2_regen.py]
    Reg --> GenC
```
Sources: `README.md:9-12`, `recompiler/v2/codegen.py:1-24`, `runner/src/common_rtl.c:1-54`, `tools/v2_regen.py:1-21`

---

## System Components and Code Mapping

To bridge natural language descriptions with the underlying codebase, the following diagram maps functional software layers to their concrete implementation modules and primary entry points.

Title: Component-to-Code Mapping Diagram
```mermaid
graph LR
    subgraph CLI ["CLI & Project Tools"]
        CLI_Py["snesrecomp_cli.py"]
        Regen["v2_regen.py"]
    end

    subgraph Compiler ["Recompiler Engine"]
        Dec["v2/decoder.py"]
        Gen["v2/codegen.py"]
        Emit["v2/emit_function.py"]
    end

    subgraph Runtime ["Execution Runtime"]
        RTLCore["common_rtl.c"]
        CpuInfra["common_cpu_infra.c"]
        State["CpuState Struct"]
    end

    CLI_Py --> Regen
    Regen --> Dec
    Dec --> Emit
    Emit --> Gen
    Gen --> RTLCore
    RTLCore --> CpuInfra
    CpuInfra --> State
```
Sources: `recompiler/v2/codegen.py:1-24`, `recompiler/v2/decoder.py:1-28`, `recompiler/v2/emit_function.py:1-18`, `runner/src/common_cpu_infra.c:1-50`, `runner/src/common_rtl.c:1-54`, `tools/v2_regen.py:1-21`

---

## Sub-Topics and Child Pages

### 1.1. Getting Started: Creating a Game Project
Setting up a new recompiled game project involves preparing project structures, verifying ROM hashes against known revisions, configuring bank splits, and establishing a CMake build lifecycle. The workflow utilizes project templates and automated setup scripts to bootstrap compilation targets.

For details, see [Getting Started: Creating a Game Project](#1.1).

Sources: `README.md:33-52`, `tests/v2/run_tests.py:21-76`

### 1.2. CLI and SDK Tooling
The `snesrecomp` ecosystem relies on command-line utilities (`snesrecomp_cli.py`, `build_cli.py`) to manage code generation, orchestrate local development hosts, package assets, and build release-ready distributions. It also handles SDK generation for downstream game repositories.

For details, see [CLI and SDK Tooling](#1.2).

Sources: `THIRD_PARTY_ATTRIBUTION.md:86-97`, `tests/v2/run_tests.py:21-76`

---

