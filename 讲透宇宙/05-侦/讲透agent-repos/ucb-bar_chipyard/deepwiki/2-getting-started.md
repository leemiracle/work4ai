<!-- source: DeepWiki mcp.deepwiki.com · repo ucb-bar/chipyard · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [build-setup.sh](build-setup.sh)
- [docs/Chipyard-Basics/Initial-Repo-Setup.rst](docs/Chipyard-Basics/Initial-Repo-Setup.rst)
- [docs/Simulation/FPGA-Accelerated-Simulation.rst](docs/Simulation/FPGA-Accelerated-Simulation.rst)
- [docs/Simulation/Software-RTL-Simulation.rst](docs/Simulation/Software-RTL-Simulation.rst)
- [docs/conf.py](docs/conf.py)
- [scripts/build-setup.sh](scripts/build-setup.sh)
- [scripts/fix-open-files.sh](scripts/fix-open-files.sh)
- [scripts/generate-conda-lockfiles.sh](scripts/generate-conda-lockfiles.sh)
- [scripts/init-submodules-no-riscv-tools-nolog.sh](scripts/init-submodules-no-riscv-tools-nolog.sh)

</details>



This document provides a high-level guide to setting up the Chipyard environment, managing dependencies, and initializing repositories. As a parent page, it introduces the core setup mechanisms and points to specialized child pages for deeper details on environment management, toolchain configuration, and repository utilities.

For comprehensive configuration of the build system, refer to [Build System](#3), and for execution instructions, see [Simulation](#4).

## Child Pages Overview

Chipyard's setup is partitioned into modular components managed by top-level scripts and configuration files. Refer to the respective child pages for detailed instructions:
- **Environment Setup ([Environment Setup](#2.1))**: Managing Conda environments, lockfiles (`conda-lock.yml`), dependency pinning, and step-by-step orchestration via `build-setup.sh`.
- **RISC-V Toolchain ([RISC-V Toolchain](#2.2))**: Installing and configuring compilers, Spike, proxy kernel (`pk`), `riscv-tests`, `libgloss`, OpenOCD, and CIRCT.
- **Submodule & Repo Scripts ([Submodule & Repo Scripts](#2.3))**: Utilizing `scripts/` utilities for selective submodule initialization, repository clean-up, ctags generation, and module namespace uniquification.

```mermaid
flowchart TD
    A["Getting Started (#2)"] --> B["Environment Setup (#2.1)"]
    A --> C["RISC-V Toolchain (#2.2)"]
    A --> D["Submodule & Repo Scripts (#2.3)"]

    class A,B,C,D primarySteps;
    classDef primarySteps stroke-width:2px;
```
Sources: [scripts/build-setup.sh:1-120](), [docs/Chipyard-Basics/Initial-Repo-Setup.rst:1-50]()

---

## 2.1. Environment Setup

The environment setup process relies on Conda package managers and lockfiles to ensure reproducible builds across Linux architectures (`linux-64` and `linux-aarch64`). The main orchestrator script `build-setup.sh` automates the setup sequence from environment creation to precompilation.

```mermaid
flowchart LR
    subgraph "build-setup.sh workflow"
        A["1. Conda Environment"] --> B["2. Submodules"]
        B --> C["3. Toolchain Collateral"]
        C --> D["4. Ctags & Precompilation"]
        D --> E["5. FireSim & FireMarshal"]
        E --> F["6. CIRCT & Cleanup"]
    end
```

For advanced configuration, lean environments, or manual lockfile generation, see [Environment Setup](#2.1).

Sources: [scripts/build-setup.sh:132-226](), [scripts/generate-conda-lockfiles.sh:31-56]()

---

## 2.2. RISC-V Toolchain

Chipyard integrates complete toolchain support encompassing compilers, architectural simulators, and runtime collateral. By default, `build-setup.sh` provisions precompiled or feed-stock toolchains into the active Conda environment (`$CONDA_PREFIX/riscv-tools`), alongside:
- **Spike**: The RISC-V ISA simulator.
- **Proxy Kernel (`pk`)**: Lightweight execution environment for user-space binaries.
- **`riscv-tests`**: Architectural compliance and instruction tests.
- **`libgloss`**: Minimal system call interface for bare-metal binaries (`libgloss-htif`).
- **CIRCT**: MLIR-based circuit engineering tools used to lower Chisel/FIRRTL.

For detailed compilation flags, source builds, and custom toolchain paths, see [RISC-V Toolchain](#2.2).

Sources: [scripts/build-setup.sh:60-120](), [docs/Chipyard-Basics/Initial-Repo-Setup.rst:96-108]()

---

## 2.3. Submodule & Repo Scripts

Chipyard relies heavily on Git submodules for individual cores (BOOM, CVA6, Ibex, etc.), accelerators (Gemmini, NVDLA), and simulation platforms (FireSim). The `scripts/` directory houses granular initialization utilities such as `init-submodules-no-riscv-tools-nolog.sh`, which allow selective activation of optional submodules via flags like `--gemmini`, `--cva6`, or `--full`.

```mermaid
flowchart TD
    subgraph "scripts/init-submodules-no-riscv-tools-nolog.sh"
        A["Parse Arguments"] --> B{"Flag Provided?"}
        B -->|"--full"| C["Enable All Submodules"]
        B -->|"--gemmini / --cva6 / etc."| D["Enable Specific Generator"]
        B -->|"Default"| E["Initialize Minimal Submodules Only"]
        C --> F["Update Git Submodules Recursively"]
        D --> F
        E --> F
    end
```

For details on clean-up utilities, ctags generation, and submodule scripts, see [Submodule & Repo Scripts](#2.3).

Sources: [scripts/init-submodules-no-riscv-tools-nolog.sh:29-144](), [scripts/init-submodules-no-riscv-tools-nolog.sh:176-222]()

---

## Setup Customization Summary

When executing `./build-setup.sh`, several options are available to skip or adapt specific steps:

| Option | Description | Source Reference |
|--------|-------------|------------------|
| `--skip-conda` | Skip Conda environment initialization (Step 1) | [scripts/build-setup.sh:97-98]() |
| `--skip-submodules` | Skip submodule initialization (Step 2) | [scripts/build-setup.sh:99-100]() |
| `--skip-toolchain` | Skip toolchain collateral build (Step 3) | [scripts/build-setup.sh:101-102]() |
| `--use-lean-conda` | Install a leaner version omitting FireSim and FireMarshal | [scripts/build-setup.sh:81-83]() |
| `--build-circt` | Build CIRCT from source instead of fetching binaries | [scripts/build-setup.sh:84-85]() |

Sources: [scripts/build-setup.sh:37-56]()

## Post-Setup Verification

Once setup concludes, initialize your environment variables by sourcing the generated `env.sh`:

```bash
source ./env.sh
```

Verify the core binaries are present:
```bash
riscv64-unknown-elf-gcc --version
spike --help
```

Sources: [docs/Chipyard-Basics/Initial-Repo-Setup.rst:118-132]()

---

