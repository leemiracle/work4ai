# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/Chipyard-Basics/Chipyard-Components.rst](docs/Chipyard-Basics/Chipyard-Components.rst)
- [docs/Generators/Rocket-Chip-Generators.rst](docs/Generators/Rocket-Chip-Generators.rst)
- [docs/Generators/Rocket-Chip.rst](docs/Generators/Rocket-Chip.rst)
- [docs/Generators/Rocket.rst](docs/Generators/Rocket.rst)
- [docs/Generators/index.rst](docs/Generators/index.rst)
- [docs/_static/css/custom.css](docs/_static/css/custom.css)
- [docs/index.rst](docs/index.rst)
- [docs/public/favicon/apple-touch-icon.png](docs/public/favicon/apple-touch-icon.png)
- [docs/public/favicon/favicon-96x96.png](docs/public/favicon/favicon-96x96.png)
- [docs/public/favicon/favicon.ico](docs/public/favicon/favicon.ico)

</details>



## Purpose and Scope
Chipyard is an open-source framework designed for agile, full-system hardware development of Chisel-based systems-on-chip (SoCs) [README.md:17-17](), [docs/index.rst:11-12](). This overview page introduces the Chipyard framework, its overarching purpose, repository layout, and high-level architecture. It serves as a parent page linking to child pages for detailed technical information.

For information about specific framework components, see [Key Components](#1.1). For details regarding documentation generation, see [Documentation Site](#1.2).

## Framework Architecture & Repository Layout
Chipyard integrates various hardware generators, simulation environments, prototyping platforms, and software tools into a unified codebase hosted in `ucb-bar/chipyard` [README.md:3](), [README.md:17-21](). The repository layout maps submodules and code directories to specific hardware and software components.

Diagram: Architecture-to-Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        Core["Processor Cores"]
        Sim["Simulation Infrastructure"]
        VLSI["VLSI Implementation Flow"]
    end
    
    subgraph "Code Entity Space"
        Generators["generators/ (rocket-chip, riscv-boom, gemmini)"]
        SimsDir["sims/ (verilator, vcs, firesim)"]
        VlsiDir["vlsi/ (hammer)"]
    end
    
    Core --> Generators
    Sim --> SimsDir
    VLSI --> VlsiDir
```
Sources: [README.md:17-21](), [docs/index.rst:27-49]()

## 1.1. Key Components
For details on the main components (generators, tools, simulations, FPGA, VLSI, software) that make up the Chipyard framework and how submodules map to directories, see [Key Components](#1.1).

Chipyard bundles diverse submodules under directories like `generators/`, `sims/`, `tools/`, and `vlsi/` [README.md:17-21](), [docs/Chipyard-Basics/Chipyard-Components.rst:6-142](). These include processor generators such as `Rocket Core` (`generators/rocket-chip`), `BOOM` (`generators/riscv-boom`), and accelerators like `Gemmini` (`generators/gemmini`) [README.md:19](), [docs/Generators/index.rst:12-40]().

Sources: [README.md:17-21](), [docs/Chipyard-Basics/Chipyard-Components.rst:6-142]()

## 1.2. Documentation Site
For details on how the `docs/` directory is structured and built using Sphinx, Astro/Starlight conversion, readthedocs config, and documentation scripts, see [Documentation Site](#1.2).

The documentation infrastructure resides in the `docs/` directory, utilizing Sphinx along with configuration files like `docs/conf.py` and reStructuredText (`.rst`) files to produce user guides and API references.

Diagram: Documentation Build Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        DocSources["Documentation Source Files"]
        DocBuild["Documentation Build Engine"]
    end
    
    subgraph "Code Entity Space"
        RstFiles["docs/*.rst"]
        ConfPy["docs/conf.py"]
    end
    
    DocSources --> RstFiles
    DocSources --> ConfPy
    RstFiles --> DocBuild
    ConfPy --> DocBuild
```
Sources: [docs/index.rst:27-49]()

Sources: [README.md:17-21](), [docs/index.rst:11-49](), [docs/Chipyard-Basics/Chipyard-Components.rst:6-142]()

---

# Page: Key Components

# Key Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [build.sbt](build.sbt)
- [docs/Chipyard-Basics/Chipyard-Components.rst](docs/Chipyard-Basics/Chipyard-Components.rst)
- [docs/Generators/Rocket-Chip-Generators.rst](docs/Generators/Rocket-Chip-Generators.rst)
- [docs/Generators/Rocket-Chip.rst](docs/Generators/Rocket-Chip.rst)
- [docs/Generators/Rocket.rst](docs/Generators/Rocket.rst)
- [docs/Generators/index.rst](docs/Generators/index.rst)
- [docs/_static/css/custom.css](docs/_static/css/custom.css)
- [docs/index.rst](docs/index.rst)
- [docs/public/favicon/apple-touch-icon.png](docs/public/favicon/apple-touch-icon.png)
- [docs/public/favicon/favicon-96x96.png](docs/public/favicon/favicon-96x96.png)
- [docs/public/favicon/favicon.ico](docs/public/favicon/favicon.ico)
- [project/plugins.sbt](project/plugins.sbt)

</details>



This page provides an overview of the main components that make up the Chipyard framework, detailing how git submodules map to directory structures, core subsystems, development tools, and hardware generators that enable the design and verification of RISC-V-based systems-on-chip (SoCs). For information about setting up the environment, see [Environment Setup](#2.1).

## Framework Structure & Directory Mapping

Chipyard integrates multiple submodules and tools organized into distinct top-level directories. The framework structure maps git submodules to specific directories under `generators/`, `sims/`, `tools/`, `software/`, `toolchains/`, and `fpga/`.

```mermaid
graph TD
    Root["chipyardRoot"] --> Generators["generators/"]
    Root --> Sims["sims/"]
    Root --> Tools["tools/"]
    Root --> Software["software/"]
    Root --> Toolchains["toolchains/"]
    Root --> Fpga["fpga/"]

    Generators --> RocketChip["rocket-chip"]
    Generators --> Boom["boom"]
    Generators --> Gemmini["gemmini"]
    Generators --> Constellation["constellation"]
    Generators --> TestChipIP["testchipip"]

    Sims --> FireSim["firesim"]

    Tools --> Cde["cde"]
    Tools --> Circt["circt"]
    Tools --> Dsptools["dsptools"]

    Software --> FireMarshal["firemarshal"]
    Software --> BaremetalIde["baremetal-ide"]

    Toolchains --> Libgloss["libgloss"]
    Toolchains --> RiscvTools["riscv-tools"]

    Fpga --> FpgaShells["fpga-shells"]
```

Sources: [.gitmodules:1-171](), [build.sbt:12-187]()

## RTL Generators

Chipyard bundles a collection of hardware generators that produce synthesizable RTL designs. These generators are written in Chisel and are located in the `generators/` directory of the repository.

### Processor Cores

Chipyard includes multiple RISC-V processor core generators:

| Core | Description | Architecture | Submodule Path |
|------|-------------|--------------|----------------|
| Rocket | In-order scalar core | RV64GC | `generators/rocket-chip` |
| BOOM | Out-of-order superscalar core | RV64GC | `generators/boom` |
| Shuttle | Superscalar in-order core | RV64GC | `generators/shuttle` |
| CVA6 | In-order core (SystemVerilog) | RV64GC | `generators/cva6` |
| Ibex | In-order 32-bit core (SystemVerilog) | RV32IMC | `generators/ibex` |
| VexiiRiscv | Dual-issue in-order core (SpinalHDL) | RV64GC | `generators/vexiiriscv` |

The BOOM core pipeline structure is elaborated via Chisel parameters and integrated into the Rocket Chip diplomacy framework:

```mermaid
graph LR
    subgraph "BOOM Core Pipeline"
        Fetch["Fetch"]
        Decode["Decode/Rename"]
        Rename["Rename/Dispatch"]
        Issue["Issue/RegRead"]
        Execute["Execute"]
        Memory["Memory"]
        Writeback["Writeback"]
        Commit["Commit (Async)"]
    end
    
    Fetch --> Decode
    Decode --> Rename
    Rename --> Issue
    Issue --> Execute
    Execute --> Memory
    Memory --> Writeback
    Writeback -.-> Commit
```

Sources: [.gitmodules:7-63](), [docs/Generators/index.rst:1-40](), [docs/Generators/BOOM.rst:1-14]()

### Accelerators and System Components

Specialized accelerators and system components integrated into Chipyard include:

| Component | Type | Directory / Submodule | Description |
|-----------|------|-----------------------|-------------|
| Gemmini | Accelerator | `generators/gemmini` | Spatial matrix multiplication accelerator for neural networks |
| Saturn | Vector Unit | `generators/saturn` | RISC-V vector extension implementation |
| NVDLA | Accelerator | `generators/nvdla` | Deep learning accelerator wrapper |
| Constellation | System | `generators/constellation` | Network-on-Chip (NoC) interconnect generator |
| IceNet | System | `generators/icenet` | High-speed network interface controller (up to 200 Gbps) |
| TestChipIP | System | `generators/testchipip` | Serial link testing utilities, bootroms, and test harnesses |
| Rocket-Chip-Blocks | System | `generators/rocket-chip-blocks` | Peripheral blocks (UART, SPI, JTAG, I2C, PWM) |

Sources: [.gitmodules:4-150](), [docs/Chipyard-Components.rst:40-63]()

## Development Tools

Chipyard integrates several key development tools and intermediate representations that form the build and elaboration workflow.

```mermaid
graph TD
    subgraph "Design Flow"
        Source["Chisel/Scala Source"]
        FIRRTL["FIRRTL IR"]
        Verilog["Verilog / Firtool"]
        Implementation["Implementation Targets"]
    end
    
    Source -- "Chisel Compiler" --> FIRRTL
    FIRRTL -- "CIRCT / firtool" --> Verilog
    Verilog --> Implementation
    
    Implementation --> SW_Sim["Software Simulation"]
    Implementation --> HW_Sim["FPGA Simulation"]
    Implementation --> ASIC_Impl["ASIC Implementation"]
    
    subgraph "Tools Directory"
        CDE["tools/cde"]
        CIRCT["tools/circt"]
        DSPTools["tools/dsptools"]
        TapeoutTools["tools/firrtl2"]
    end
    
    CDE -.-> Source
    CIRCT -.-> Verilog
    DSPTools -.-> Source
    TapeoutTools -.-> FIRRTL
```

### Chisel, FIRRTL, and CIRCT

The core hardware description and lowering path relies on:
- **Chisel**: Embedded Scala hardware construction language [docs/Chipyard-Components.rst:69-73]().
- **FIRRTL**: Flexible Intermediate Representation for RTL [docs/Chipyard-Components.rst:75-79]().
- **CIRCT**: MLIR-based compiler infrastructure (`tools/circt`) that replaces legacy toolchains with high-performance Verilog lowering via `firtool` [.gitmodules:118-120]().

Sources: [docs/Chipyard-Components.rst:67-87](), [.gitmodules:115-123]()

## Simulation Infrastructure

Chipyard supports multiple simulation and emulation methodologies ranging from software RTL simulators to FPGA-accelerated clusters.

```mermaid
graph TD
    subgraph "Simulation Framework"
        RTL["Generated Verilog / Firtool Output"]
        TestHarness["Test Harness & FESVR"]
        SimEngine["Simulation Engine"]
    end
    
    RTL --> TestHarness
    TestHarness --> SimEngine
    
    SimEngine --> Verilator["Verilator (sims/verilator)"]
    SimEngine --> VCS["VCS (sims/vcs)"]
    SimEngine --> FireSim["FireSim (sims/firesim)"]
    
    subgraph "Co-simulation & Debug"
        Spike["Spike ISA Simulator"]
        FESVR["Frontend Server"]
    end
    
    FESVR --> TestHarness
    Spike -.-> FESVR
```

### Software RTL Simulation & FireSim
- **Verilator & VCS**: Open-source and commercial simulator wrappers located under `sims/` that build executable binaries linked with `testchipip` and `fesvr`.
- **FireSim**: FPGA-accelerated simulation framework located at `sims/firesim` that utilizes AWS F1 instances for scale-out deterministic cycle-accurate simulation [.gitmodules:67-69](), [docs/Chipyard-Components.rst:120-126]().

Sources: [.gitmodules:67-69](), [docs/Chipyard-Components.rst:107-126]()

## Prototyping and Implementation

Chipyard provides direct support for FPGA prototyping boards and ASIC physical design flows.

### FPGA Prototyping (`fpga/`)
Using SiFive's `fpga-shells` submodule (`fpga/fpga-shells`), Chipyard targets FPGA platforms such as the Xilinx VCU118, Arty, and ZCU104 boards [.gitmodules:1-3](), [docs/Chipyard-Components.rst:131-135]().

### VLSI Flow (`vlsi/`)
Chipyard integrates with the **Hammer** VLSI framework to bridge high-level SoC configurations with vendor-specific physical design tools (Synthesis, Place & Route, Signoff) [docs/Chipyard-Components.rst:140-142]().

Sources: [.gitmodules:1-3](), [docs/Chipyard-Components.rst:128-142]()

## Software Support

Software execution and workload generation utilities reside primarily in the `software/` and `toolchains/` directories.

- **FireMarshal**: Located at `software/firemarshal`, acts as the default workload generator for building Linux distributions and bare-metal disk images [.gitmodules:79-81](), [docs/Chipyard-Components.rst:100-102]().
- **RISC-V Toolchain**: Toolchain components and proxy kernel (`riscv-pk`, `riscv-isa-sim` / Spike) located under `toolchains/riscv-tools/` [.gitmodules:91-99](), [docs/Chipyard-Components.rst:91-95]().

Sources: [.gitmodules:79-108](), [docs/Chipyard-Components.rst:88-106]()

---

# Page: Documentation Site

# Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yml](.readthedocs.yml)
- [conda-reqs/docs.yaml](conda-reqs/docs.yaml)
- [docs/.gitignore](docs/.gitignore)
- [docs/.nvmrc](docs/.nvmrc)
- [docs/README.md](docs/README.md)
- [docs/_static/images/chipyard-logo-dark.svg](docs/_static/images/chipyard-logo-dark.svg)
- [docs/_static/images/chipyard-logo-full-dark.png](docs/_static/images/chipyard-logo-full-dark.png)
- [docs/astro.config.mjs](docs/astro.config.mjs)
- [docs/package-lock.json](docs/package-lock.json)
- [docs/package.json](docs/package.json)
- [docs/public/readthedocs-version-switcher.js](docs/public/readthedocs-version-switcher.js)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/scripts/dev.mjs](docs/scripts/dev.mjs)
- [docs/scripts/sphinx_to_starlight.py](docs/scripts/sphinx_to_starlight.py)
- [docs/src/styles/sphinx.css](docs/src/styles/sphinx.css)

</details>



## Purpose and Scope
This section details the architecture, build pipeline, and developer workflow for the Chipyard documentation site located in the `docs/` directory. Chipyard uses a hybrid documentation pipeline: **reStructuredText (RST)** files processed via **Sphinx** serve as the single source of truth, while **Astro** with the **Starlight** theme provides a modern, responsive frontend via an automated conversion bridge (`docs/scripts/sphinx_to_starlight.py`) [docs/README.md:1-6]. Production builds and versioning are managed through Read the Docs (`.readthedocs.yml`) [.readthedocs.yml:1-27].

---

## Documentation Architecture & Build Flow

The documentation build system decouples content authoring from frontend rendering. Authors write and maintain documentation in standard Sphinx RST format. When a build is triggered—either locally or on Read the Docs—Sphinx first compiles the RST files into intermediate HTML pages. The custom python script `docs/scripts/sphinx_to_starlight.py` then parses these intermediate HTML outputs, extracts the article bodies, rewrites links and code blocks, and emits Markdown files into Astro's content directory (`docs/src/content/docs`) [docs/README.md:1-6].

```mermaid
graph TD
    subgraph "Authoring Space"
        RST["RST Source Files (*.rst)"]
        Conf["Conf.py & Sidebar config"]
    end

    subgraph "Compilation Space"
        Sphinx["Sphinx Builder\n(build_sphinx)"]
        SphinxHTML["Intermediate HTML\n(_build/starlight-sphinx-html)"]
    end

    subgraph "Conversion & Rendering Space"
        Bridge["sphinx_to_starlight.py\n(convert_pages)"]
        StarlightMD["Starlight Markdown\n(src/content/docs/)"]
        AstroBuild["Astro Build Engine\n(astro.config.mjs)"]
    end

    RST --> Sphinx
    Conf --> Sphinx
    Sphinx --> SphinxHTML
    SphinxHTML --> Bridge
    Bridge --> StarlightMD
    StarlightMD --> AstroBuild
```
Sources: [docs/README.md:1-35](), [docs/scripts/sphinx_to_starlight.py:18-81]()

---

## Sphinx-to-Starlight Conversion Pipeline

The conversion pipeline is orchestrated by `docs/scripts/sphinx_to_starlight.py`. It executes several sequential steps during the pre-build phase:

1. **Sphinx HTML Compilation**: `build_sphinx()` invokes Sphinx programmatically via `subprocess.run()` to render the RST source tree into an intermediate HTML directory `_build/starlight-sphinx-html` [docs/scripts/sphinx_to_starlight.py:71-81].
2. **Asset Synchronization**: `copy_assets()` copies static assets (`_static`, `_images`) into Astro's public directory under `public/sphinx/current` [docs/scripts/sphinx_to_starlight.py:83-106].
3. **Clean Generated Files**: `clean_generated()` references `.sphinx-generated.json` to purge stale generated Markdown files before a fresh run [docs/scripts/sphinx_to_starlight.py:108-119].
4. **Page Conversion**: `convert_pages()` iterates through generated HTML files, strips navigation chrome, extracts the article body (`extract_article_body()`), translates code blocks and headings, and writes out Starlight-compatible Markdown files [docs/scripts/sphinx_to_starlight.py:121-145].
5. **Sidebar Ordering**: `collect_sidebar_orders()` analyzes Sphinx `toctree` elements in directory index files to preserve manual page ordering within Starlight's sidebar dropdowns [docs/scripts/sphinx_to_starlight.py:148-186].

```mermaid
graph TD
    subgraph "Conversion Script Space"
        Main["main()"]
        BuildSphinx["build_sphinx()"]
        CopyAssets["copy_assets()"]
        CleanGen["clean_generated()"]
        ConvPages["convert_pages()"]
        CollectOrder["collect_sidebar_orders()"]
        ExtractBody["extract_article_body()"]
    end

    Main --> BuildSphinx
    Main --> CopyAssets
    Main --> CleanGen
    Main --> CollectOrder
    Main --> ConvPages
    ConvPages --> ExtractBody
```
Sources: [docs/scripts/sphinx_to_starlight.py:45-186]()

---

## Local Development & Live Watcher

Local documentation development is managed using Node.js (`astro`) and Python (`sphinx-autobuild` or `sphinx_to_starlight.py`), configured through `docs/package.json` [docs/package.json:1-21] and `docs/scripts/dev.mjs` [docs/scripts/dev.mjs:1-185].

To launch the live-reloading development server locally, developers activate the Chipyard conda environment, install Python requirements (`docs/requirements.txt`), install Node dependencies (`npm ci`), and run the development watcher script [docs/README.md:8-21]:

```sh
source env.sh
python -m pip install -r docs/requirements.txt
cd docs
npm ci
npm run dev
```

The script `docs/scripts/dev.mjs` uses `chokidar` to monitor file modifications across watched extensions (`.rst`, `.py`, `.js`, `.css`, etc.) [docs/scripts/dev.mjs:7-11]. When a change is detected:
1. `schedule()` debounces rapid changes with a 750ms window [docs/scripts/dev.mjs:150-154].
2. `regenerateContent()` executes `sync()` (`sphinx_to_starlight.py`) [docs/scripts/dev.mjs:82-84, 129-148].
3. `restartAstro()` terminates and restarts the Astro dev process to ensure updated Markdown contents are loaded cleanly into Astro's content collection store [docs/scripts/dev.mjs:113-122, 142].

Sources: [docs/README.md:8-79](), [docs/scripts/dev.mjs:1-184](), [docs/package.json:1-21]()

---

## Read the Docs Integration & Configuration

Production documentation deployment is handled by Read the Docs using `.readthedocs.yml` [.readthedocs.yml:1-27]. 

### Build Job Execution
Read the Docs provisions an Ubuntu 24.04 container with Python 3.12 and Node.js 22 [.readthedocs.yml:7-11]. The build block performs the following steps:
1. Installs Node dependencies (`cd docs && npm ci`) [.readthedocs.yml:15].
2. Runs the conversion bridge (`cd docs && python scripts/sphinx_to_starlight.py`) [.readthedocs.yml:16].
3. Builds the static Astro site (`cd docs && npm run build:astro`) [.readthedocs.yml:17].
4. Copies the output files to the Read the Docs artifact location (`cp -r docs/dist/* $READTHEDOCS_OUTPUT/html/`) [.readthedocs.yml:18-19].

### Astro Integration and Routing (`astro.config.mjs`)
The Astro configuration (`docs/astro.config.mjs`) integrates Starlight, handles version-aware base paths via `getBasePath()` [docs/astro.config.mjs:62-69], and exposes middleware (`serveSphinxAssets()`) to serve auxiliary Sphinx assets correctly during local development [docs/astro.config.mjs:24-60]. It also loads legacy URL redirect mapping files generated during builds to preserve backward compatibility for old Sphinx case-sensitive links [docs/astro.config.mjs:73-78].

```mermaid
graph TD
    subgraph "Read the Docs Build Pipeline"
        RTDEnv["Ubuntu 24.04 Environment\nPython 3.12 + Node 22"]
        PipReq["pip install docs/requirements.txt"]
        NPMCI["npm ci"]
        SyncScript["python scripts/sphinx_to_starlight.py"]
        AstroBuild["astro build"]
        Output["$READTHEDOCS_OUTPUT/html"]
    end

    RTDEnv --> PipReq
    RTDEnv --> NPMCI
    NPMCI --> SyncScript
    SyncScript --> AstroBuild
    AstroBuild --> Output
```
Sources: [.readthedocs.yml:1-26](), [docs/astro.config.mjs:1-178]()

---

# Page: Getting Started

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

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conda-reqs/chipyard-base.yaml](conda-reqs/chipyard-base.yaml)
- [conda-reqs/chipyard-extended.yaml](conda-reqs/chipyard-extended.yaml)
- [conda-reqs/conda-lock-reqs/conda-requirements-riscv-tools-linux-64-lean.conda-lock.yml](conda-reqs/conda-lock-reqs/conda-requirements-riscv-tools-linux-64-lean.conda-lock.yml)
- [conda-reqs/conda-lock-reqs/conda-requirements-riscv-tools-linux-64.conda-lock.yml](conda-reqs/conda-lock-reqs/conda-requirements-riscv-tools-linux-64.conda-lock.yml)
- [conda-reqs/riscv-tools.yaml](conda-reqs/riscv-tools.yaml)
- [dockerfiles/Dockerfile](dockerfiles/Dockerfile)
- [dockerfiles/README.md](dockerfiles/README.md)
- [scripts/build-setup.sh](scripts/build-setup.sh)
- [scripts/generate-conda-lockfiles.sh](scripts/generate-conda-lockfiles.sh)
- [scripts/init-submodules-no-riscv-tools-nolog.sh](scripts/init-submodules-no-riscv-tools-nolog.sh)

</details>



This page documents the process of setting up the Chipyard development environment, which is required before you can start building and simulating designs. It focuses on creating the proper Conda environment with all dependencies installed correctly via lockfiles and `scripts/build-setup.sh` [scripts/build-setup.sh:1-58](). For information about installing the RISC-V toolchain specifically, see [RISC-V Toolchain](#2.2).

## Overview of Environment Setup

Chipyard uses a Conda-based environment system managed by `scripts/build-setup.sh` to handle dependencies [scripts/build-setup.sh:1-20](). This approach provides several advantages:

- Consistent, reproducible environments across different developer machines using pre-generated lockfiles [conda-reqs/conda-lock-reqs/conda-requirements-riscv-tools-linux-64.conda-lock.yml:1-13]()
- Isolated workspaces that don't interfere with system-weight packages
- Ability to specify exact versions of dependencies to ensure compatibility
- Support for standard and lean environment configurations via `--use-lean-conda` [scripts/build-setup.sh:40-40]()

The setup script steps through environment creation, submodule initialization, toolchain collateral setup, ctags generation, pre-compilation, and other deployment prerequisites [scripts/build-setup.sh:20-33]().

Diagram: Build Setup Workflow and Script Entities
```mermaid
flowchart TD
    start["User Entrypoint"] --> buildSetup["scripts/build-setup.sh"]
    buildSetup --> step1["Step 1: Conda Environment Setup\n(conda-lock)"]
    step1 --> step2["Step 2: Chipyard Submodules\n(scripts/init-submodules-no-riscv-tools-nolog.sh)"]
    step2 --> step3["Step 3: Toolchain Collateral\n(Spike, PK, tests, libgloss)"]
    step3 --> step4["Step 4: Ctags Generation"]
    step4 --> step5["Step 5: Pre-compile Sources"]
    step5 --> step6["Step 6-7: FireSim Setup"]
    step6 --> step8["Step 8-9: FireMarshal Setup"]
    step8 --> step10["Step 10: Install CIRCT"]
    step10 --> step11["Step 11: Repository Clean-up"]
    
    buildSetup -- "--use-lean-conda" --> leanPath["Lean Setup Path\n(Skips FireSim/Marshal)"]
    
    class buildSetup,step1,step10 emphasize;
    classDef emphasize stroke-width:3px;
```
Sources: [scripts/build-setup.sh:1-58](), [scripts/init-submodules-no-riscv-tools-nolog.sh:1-12]()

## Conda Environment Setup

The Conda environment setup is the foundation of the Chipyard development environment. There are two main configurations:

1. **Standard Environment**: Includes all tools needed for the complete Chipyard flow including FireSim and FireMarshal
2. **Lean Environment**: A minimal environment with only essential components needed for basic Chipyard functionality [scripts/build-setup.sh:40-40]()

### Conda Environment Configuration Files

The environment is defined through YAML configuration files under `conda-reqs/` that specify package dependencies [scripts/generate-conda-lockfiles.sh:31-43]():

| Configuration File | Purpose |
|-------------------|---------|
| `conda-reqs/chipyard-base.yaml` | Core build dependencies (GCC, OpenJDK, Verilator, etc.) [conda-reqs/chipyard-base.yaml:1-37]() |
| `conda-reqs/chipyard-extended.yaml` | Additional tools for FireSim, FireMarshal, Hammer VLSI [conda-reqs/chipyard-extended.yaml:1-130]() |
| `conda-reqs/riscv-tools.yaml` | RISC-V toolchain feedstock dependencies [conda-reqs/riscv-tools.yaml:1-18]() |
| `conda-reqs/docs.yaml` | Documentation-related dependencies [conda-reqs/conda-lock-reqs/conda-requirements-riscv-tools-linux-64.conda-lock.yml:29-30]() |

These configurations are resolved into lockfiles (`conda-requirements-*.conda-lock.yml`) via `scripts/generate-conda-lockfiles.sh` to guarantee reproducibility [conda-reqs/conda-lock-reqs/conda-requirements-riscv-tools-linux-64.conda-lock.yml:1-13](), [scripts/generate-conda-lockfiles.sh:31-56]().

Diagram: Conda Lockfile Generation Architecture
```mermaid
flowchart LR
    base["conda-reqs/chipyard-base.yaml"]
    extended["conda-reqs/chipyard-extended.yaml"]
    tools["conda-reqs/riscv-tools.yaml"]
    docs["conda-reqs/docs.yaml"]
    
    base --> genlock["scripts/generate-conda-lockfiles.sh"]
    extended --> genlock
    tools --> genlock
    docs --> genlock
    
    genlock --> lockfiles["conda-reqs/conda-lock-reqs/*.conda-lock.yml"]
    
    lockfiles --> buildsetup["scripts/build-setup.sh"]
    
    buildsetup --> condaenv[".conda-env / Global Env"]
```
Sources: [conda-reqs/chipyard-base.yaml:1-37](), [conda-reqs/chipyard-extended.yaml:1-130](), [conda-reqs/riscv-tools.yaml:1-18](), [scripts/generate-conda-lockfiles.sh:1-56]()

### Environment Setup Process

The environment setup is managed by `scripts/build-setup.sh`, which handles creating the Conda environment and installing all dependencies [scripts/build-setup.sh:154-194]():

1. The script checks the host architecture (`uname -m`) to assign the correct platform (e.g., `linux-64` or `linux-aarch64`) [scripts/build-setup.sh:161-172]().
2. It selects either the standard lockfile or the lean lockfile based on the `--use-lean-conda` flag [scripts/build-setup.sh:175-179]().
3. It initializes a temporary environment path `.conda-lock-env` to run `conda-lock` and install concrete package versions [scripts/build-setup.sh:183-194]().

Sources: [scripts/build-setup.sh:154-194]()

## Key Dependencies

The Chipyard environment includes several key components defined across base and extended specifications:

### Core Development Tools
- GCC/G++ (`>=15,<16`) and binutils [conda-reqs/chipyard-base.yaml:17-21]()
- SBT and OpenJDK 20 for Scala/Chisel development [conda-reqs/chipyard-base.yaml:34-35]()
- Verilator (`==5.022`) for RTL simulation [conda-reqs/chipyard-base.yaml:37-37]()
- Git, Make, Autoconf, and core utilities [conda-reqs/chipyard-base.yaml:24-29]()

### RISC-V Toolchain & Additional Components
- `riscv-tools==1.0.9` from the `ucb-bar` channel [conda-reqs/riscv-tools.yaml:18-18]()
- FireSim and FireMarshal dependencies (QEMU, dtc, python packages, boto3, etc.) [conda-reqs/chipyard-extended.yaml:21-130]()
- Hammer VLSI plugins (`hammer-vlsi[asap7]==1.2.0`) [conda-reqs/chipyard-extended.yaml:83-83]()

Sources: [conda-reqs/chipyard-base.yaml:17-37](), [conda-reqs/chipyard-extended.yaml:10-130](), [conda-reqs/riscv-tools.yaml:1-18]()

## Standard vs. Lean Environment

Chipyard offers two environment configurations to accommodate different use cases:

| Environment | Description | Use Case |
|-------------|-------------|----------|
| Standard | Complete environment with all tools (`conda-requirements-riscv-tools-linux-64.conda-lock.yml`) [conda-reqs/conda-lock-reqs/conda-requirements-riscv-tools-linux-64.conda-lock.yml:1-16]() | Full Chipyard development, FireSim, FireMarshal |
| Lean | Minimal environment, skipping FireSim/FireMarshal (`--use-lean-conda`) [scripts/build-setup.sh:40-40](), [conda-reqs/conda-lock-reqs/conda-requirements-riscv-tools-linux-64-lean.conda-lock.yml:1-16]() | Basic RTL development, CI/CD pipelines |

Sources: [scripts/build-setup.sh:40-40](), [conda-reqs/conda-lock-reqs/conda-requirements-riscv-tools-linux-64.conda-lock.yml:1-16](), [conda-reqs/conda-lock-reqs/conda-requirements-riscv-tools-linux-64-lean.conda-lock.yml:1-16]()

## Using the Setup Script

`scripts/build-setup.sh` provides flexibility through command-line options [scripts/build-setup.sh:14-58]():

- `--help`, `-h`: Display help message [scripts/build-setup.sh:37-37]()
- `--verbose`, `-v`: Enable verbose tracing (`set -x`) [scripts/build-setup.sh:38-38]()
- `--use-lean-conda`: Install a leaner version of the repository (skipping steps 4, 6, 7, 8, 9) [scripts/build-setup.sh:40-40](), [scripts/build-setup.sh:81-83]()
- `--build-circt`: Build CIRCT from source instead of downloading binaries [scripts/build-setup.sh:41-42]()
- `--conda-env-name NAME`: Use a global Conda environment name instead of a local directory [scripts/build-setup.sh:43-43]()
- `--skip -s N`: Skip specific initialization steps [scripts/build-setup.sh:46-55]()

Sources: [scripts/build-setup.sh:14-58](), [scripts/build-setup.sh:70-120]()

## Environment Structure & Activation

Once set up, the Chipyard environment creates local directories such as `.conda-env/` or `.conda-lock-env/` [scripts/build-setup.sh:183-186](). To activate the environment and load all necessary environment variables, source the `env.sh` script at the root of the repository:

```bash
source env.sh
```

Sources: [scripts/build-setup.sh:151-153]()

## Troubleshooting

1. **Existing Conda Environments**: If Conda environment directories already exist, `scripts/build-setup.sh` reports an error to prevent accidental overwrites [scripts/build-setup.sh:186-190](). Delete them or use `-s 1` to skip Conda setup [scripts/build-setup.sh:188-190]().
2. **CIRCT Installation**: Use `--build-circt` if binary downloads fail for your platform or `--skip-circt` to defer installation [scripts/build-setup.sh:41-42](), [scripts/build-setup.sh:54-54]().

Sources: [scripts/build-setup.sh:41-42](), [scripts/build-setup.sh:54-54](), [scripts/build-setup.sh:186-190]()

---

# Page: RISC-V Toolchain

# RISC-V Toolchain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conda-reqs/conda-lock-reqs/conda-requirements-riscv-tools-linux-aarch64-lean.conda-lock.yml](conda-reqs/conda-lock-reqs/conda-requirements-riscv-tools-linux-aarch64-lean.conda-lock.yml)
- [conda-reqs/conda-lock-reqs/conda-requirements-riscv-tools-linux-aarch64.conda-lock.yml](conda-reqs/conda-lock-reqs/conda-requirements-riscv-tools-linux-aarch64.conda-lock.yml)
- [scripts/build-circt-from-source.sh](scripts/build-circt-from-source.sh)
- [scripts/build-openocd.sh](scripts/build-openocd.sh)
- [scripts/build-toolchain-extra.sh](scripts/build-toolchain-extra.sh)
- [tests/atexit-workaround.c](tests/atexit-workaround.c)

</details>



This document covers the installation, configuration, and implementation details of the RISC-V toolchain, simulation runtimes, proxy kernel, architectural tests, debugging infrastructure, and CIRCT within the Chipyard framework. The RISC-V toolchain infrastructure compiles software binaries, drives ISA simulations, and coordinates hardware-software co-design flows. For information about the overall environment setup, see [Environment Setup](#2.1).

## Overview & Architecture

Chipyard manages software toolchains and auxiliary simulation components through dedicated shell scripts located in the `scripts/` directory and submodules mapped under `toolchains/` and `tools/`. Unlike standard Chisel/Scala generators, these C/C++ packages and toolchains require separate compilation or prebuilt binary setup via conda lockfiles.

```mermaid
graph TB
    subgraph "Script Space"
        BTE[scripts/build-toolchain-extra.sh]
        BCO[scripts/build-openocd.sh]
        BCI[scripts/build-circt-from-source.sh]
        BU[scripts/build-util.sh]
    end

    subgraph "Component Space"
        ISA[riscv-isa-sim]
        PK[riscv-pk]
        RT[riscv-tests]
        LG[libgloss]
        OCD[riscv-openocd]
        CIRCT[tools/circt]
        DRAM[tools/DRAMSim2]
        TSI[uart_tsi]
    end

    BTE --> ISA
    BTE --> PK
    BTE --> RT
    BTE --> LG
    BTE --> DRAM
    BTE --> TSI
    BCO --> OCD
    BCI --> CIRCT
    BU -.-> BTE
    BU -.-> BCO
```

Sources: [scripts/build-toolchain-extra.sh:1-177](), [scripts/build-circt-from-source.sh:1-129](), [scripts/build-openocd.sh:1-24]()

---

## Toolchain Build Scripts and Flow

The toolchain installation workflow is orchestrated by `scripts/build-toolchain-extra.sh`, which relies on `scripts/build-util.sh` helper functions (`module_all`, `module_make`, `module_run`, `module_build`) to configure, compile, and install each submodule package into the designated `$RISCV` prefix [scripts/build-toolchain-extra.sh:10-87]().

```mermaid
flowchart TB
    subgraph "build-toolchain-extra.sh"
        Start["Common Setup & Prefix Check"] --> Spike["module_all riscv-isa-sim"]
        Spike --> Libfesvr["module_make riscv-isa-sim libfesvr.a"]
        Libfesvr --> PK["module_all riscv-pk"]
        PK --> Tests["module_all riscv-tests"]
        Tests --> Libgloss["module_all libgloss"]
        Libgloss --> Extras["DRAMSim2, uart_tsi, spike-devices"]
    end
```

Sources: [scripts/build-toolchain-extra.sh:10-176]()

### Core Build Script Parameters

- **`--prefix -p PREFIX`**: Sets the target installation directory (`$RISCV`) [scripts/build-toolchain-extra.sh:25-44]().
- **`--clean-after-install`**: Triggers a `make clean` invocation after modules are built and installed [scripts/build-toolchain-extra.sh:26-46]().
- **`riscv-tools`**: Default toolchain source path selector pointing to `toolchains/riscv-tools` [scripts/build-toolchain-extra.sh:31-48]().

Sources: [scripts/build-toolchain-extra.sh:18-54]()

---

## Component Details

### 1. Spike ISA Simulator & `libfesvr`
Spike (`riscv-isa-sim`) is compiled explicitly with boost options disabled (`--with-boost=no`, `--with-boost-asio=no`, `--with-boost-regex=no`) to avoid external dependency conflicts [scripts/build-toolchain-extra.sh:73-76](). A static library version of the front-end server (`libfesvr.a`) is compiled from the Spike build directory and copied directly into `${RISCV}/lib/` to facilitate linking into external simulation drivers such as FireSim [scripts/build-toolchain-extra.sh:77-83]().

### 2. Proxy Kernel (`riscv-pk`)
The RISC-V Proxy Kernel (`riscv-pk`) is built using host configuration flags targeting `riscv64-unknown-elf` with architecture spec `rv64gc_zifencei` [scripts/build-toolchain-extra.sh:85-86](). It serves as a lightweight execution environment that intercepts system calls for bare-metal binaries.

### 3. RISC-V Tests & Benchmarks
`riscv-tests` builds both base benchmarks (`median`, `qsort`, `rsort`, `towers`, `vvadd`, `memcpy`, `multiply`, `mm`, `dhrystone`, `spmv`, `mt-vvadd`, `mt-matmul`, `mt-memcpy`, `pmp`) and vector benchmarks (`vec-memcpy`, `vec-daxpy`, `vec-sgemm`, `vec-strcmp`) [scripts/build-toolchain-extra.sh:88-133](). Benchmarks are compiled using specific macro flags:
- Base ABI: `lp64d` (or `ilp32d` for 32-bit XLEN) [scripts/build-toolchain-extra.sh:94-98]().
- GCC Common Options: `-DPREALLOCATE=1 -mcmodel=medany -static -std=gnu99 -O2 -ffast-math -fno-common -fno-builtin-printf -fno-tree-loop-distribute-patterns -Wno-implicit-int -Wno-implicit-function-declaration` [scripts/build-toolchain-extra.sh:99]().

Sources: [scripts/build-toolchain-extra.sh:73-133]()

### 4. Libgloss & Newlib Workarounds
`libgloss` is compiled with multi-lib support enabled (`--enable-multilib=yes`) targeting `riscv64-unknown-elf` [scripts/build-toolchain-extra.sh:144-145](). To address compatibility issues with newer compiler versions (such as GCC 16's nano Newlib dereferencing null `_on_exit_args` pointers), bare-metal runtime wrappers like `__wrap_atexit` are utilized [tests/atexit-workaround.c:1-12]().

Sources: [scripts/build-toolchain-extra.sh:144-145](), [tests/atexit-workaround.c:1-12]()

### 5. OpenOCD
OpenOCD configuration and compilation is managed via `scripts/build-openocd.sh`, which runs bootstrap scripts and configures remote bitbang and JTAG VPI support [scripts/build-openocd.sh:1-24]().

```bash
module_prepare riscv-openocd
module_run riscv-openocd ./bootstrap
module_build riscv-openocd --prefix="${RISCV}" \
    --enable-remote-bitbang --enable-jtag_vpi --disable-werror
```

Sources: [scripts/build-openocd.sh:21-24]()

### 6. CIRCT Installation from Source
CIRCT and its underlying LLVM/MLIR infrastructure can be built from source using `scripts/build-circt-from-source.sh` [scripts/build-circt-from-source.sh:1-129](). The build script configures LLVM with MLIR enabled, targets the host architecture with assertions turned on, and compiles using Ninja [scripts/build-circt-from-source.sh:86-103](). CIRCT is then linked against LLVM and installed to the specified prefix [scripts/build-circt-from-source.sh:105-128]().

```mermaid
flowchart TB
    subgraph "build-circt-from-source.sh"
        Clon["Clone circt & shallow llvm submodule"] --> LLVMBuild["CMake & Ninja build llvm/mlir"]
        LLVMBuild --> CIRCTBuild["CMake & Ninja build circt"]
        CIRCTBuild --> Install["ninja install to PREFIX"]
    end
```

Sources: [scripts/build-circt-from-source.sh:71-128]()

### 7. Auxiliary Utilities (DRAMSim2, uart_tsi, Gemmini Extensions)
- **DRAMSim2**: Compiled into a shared library (`libdramsim.so`) and copied into `$RISCV/lib/` [scripts/build-toolchain-extra.sh:156-162]().
- **`uart_tsi`**: Brought up via `generators/testchipip/uart_tsi`, compiling the `uart_tsi` binary for serial host-target communication [scripts/build-toolchain-extra.sh:164-169]().
- **Gemmini Spike Extensions**: Initializes `generators/gemmini` and its `libgemmini` software library [scripts/build-toolchain-extra.sh:149-154]().

Sources: [scripts/build-toolchain-extra.sh:149-176]()

---

## Environment and Conda Lockfiles

Chipyard defines pre-resolved toolchain requirements using conda lock files (e.g., `conda-requirements-riscv-tools-linux-aarch64.conda-lock.yml` and lean variants) [conda-reqs/conda-lock-reqs/conda-requirements-riscv-tools-linux-aarch64.conda-lock.yml:1-13](). These lockfiles lock precise package versions, channels (`ucb-bar`, `conda-forge`, `litex-hub`), and cryptographic hashes for platforms like `linux-aarch64` and `linux-64`, ensuring deterministic toolchain environments [conda-reqs/conda-lock-reqs/conda-requirements-riscv-tools-linux-aarch64.conda-lock.yml:14-30]().

Sources: [conda-reqs/conda-lock-reqs/conda-requirements-riscv-tools-linux-aarch64.conda-lock.yml:1-30]()

---

## References

- RISC-V Toolchain Build Script: `scripts/build-toolchain-extra.sh`
- CIRCT Build Script: `scripts/build-circt-from-source.sh`
- OpenOCD Build Script: `scripts/build-openocd.sh`
- Conda Lock Requirements: `conda-reqs/conda-lock-reqs/`

Sources: [scripts/build-toolchain-extra.sh:1-177](), [scripts/build-circt-from-source.sh:1-129](), [scripts/build-openocd.sh:1-24](), [conda-reqs/conda-lock-reqs/conda-requirements-riscv-tools-linux-aarch64.conda-lock.yml:1-30]()

---

# Page: Submodule & Repo Scripts

# Submodule & Repo Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ctags](.ctags)
- [.ctagsignore](.ctagsignore)
- [.github/.gitignore](.github/.gitignore)
- [.github/firesim-bitstream-templates/au250/config_build.yaml](.github/firesim-bitstream-templates/au250/config_build.yaml)
- [.github/firesim-bitstream-templates/au250/config_runtime.yaml](.github/firesim-bitstream-templates/au250/config_runtime.yaml)
- [.github/firesim-bitstream-templates/vcu118/config_build.yaml](.github/firesim-bitstream-templates/vcu118/config_build.yaml)
- [docs/Advanced-Concepts/Architectural-Checkpoints.rst](docs/Advanced-Concepts/Architectural-Checkpoints.rst)
- [docs/Advanced-Concepts/Managing-Published-Scala-Dependencies.rst](docs/Advanced-Concepts/Managing-Published-Scala-Dependencies.rst)
- [docs/Advanced-Concepts/index.rst](docs/Advanced-Concepts/index.rst)
- [docs/Chipyard-Basics/index.rst](docs/Chipyard-Basics/index.rst)
- [docs/Simulation/index.rst](docs/Simulation/index.rst)
- [scripts/build-util.sh](scripts/build-util.sh)
- [scripts/firesim-setup.sh](scripts/firesim-setup.sh)
- [scripts/gen-tags.sh](scripts/gen-tags.sh)
- [scripts/generate-ckpt.sh](scripts/generate-ckpt.sh)
- [scripts/init-software.sh](scripts/init-software.sh)
- [scripts/init-submodules-no-riscv-tools.sh](scripts/init-submodules-no-riscv-tools.sh)
- [scripts/replace-content.py](scripts/replace-content.py)
- [scripts/repo-clean.sh](scripts/repo-clean.sh)
- [scripts/uniquify-module-names.py](scripts/uniquify-module-names.py)
- [scripts/utils.sh](scripts/utils.sh)
- [sims/firesim-staging/.gitignore](sims/firesim-staging/.gitignore)
- [sims/firesim-staging/Makefile](sims/firesim-staging/Makefile)
- [tools/stage-chisel7/src/main/scala/ChipyardAnnotations.scala](tools/stage-chisel7/src/main/scala/ChipyardAnnotations.scala)
- [tools/stage-chisel7/src/main/scala/ChipyardCli.scala](tools/stage-chisel7/src/main/scala/ChipyardCli.scala)
- [tools/stage-chisel7/src/main/scala/ChipyardOptions.scala](tools/stage-chisel7/src/main/scala/ChipyardOptions.scala)
- [tools/stage-chisel7/src/main/scala/ChipyardStage.scala](tools/stage-chisel7/src/main/scala/ChipyardStage.scala)
- [tools/stage-chisel7/src/main/scala/StageUtils.scala](tools/stage-chisel7/src/main/scala/StageUtils.scala)
- [tools/stage-chisel7/src/main/scala/package.scala](tools/stage-chisel7/src/main/scala/package.scala)

</details>



The Chipyard repository provides a suite of administrative, build, verification, and post-processing shell and Python scripts located in the `scripts/` directory. These utilities handle submodule initialization, repository cleanups, tag generation, Verilog module uniquification for dual DUT/Model simulation splits, architectural checkpoint generation via Spike, and general shell helpers.

---

## Submodule Initialization & Management

Chipyard relies extensively on git submodules for its hardware generators, software runtimes, and simulation infrastructures. Because fetching the full RISC-V toolchain can be time-consuming or redundant if pre-built toolchains are used, initialization is partitioned into dedicated scripts.

The `scripts/init-submodules-no-riscv-tools.sh` wrapper script determines the top-level git directory, invokes the non-logging counterpart script, and pipes standard error and output into `init-submodules-no-riscv-tools.log` [scripts/init-submodules-no-riscv-tools.sh:1-11](). 

For integrating FireSim as a library within Chipyard, `scripts/firesim-setup.sh` unsets git configurations for the FireSim submodule update behavior and invokes FireSim's own setup script with the `--library` flag [scripts/firesim-setup.sh:1-16]().

Lower-level submodule operations are governed by `scripts/build-util.sh`, which defines reusable shell functions like `module_prepare` for initializing specific submodules while optionally ignoring conflicting sub-submodules, and `module_build` for configuring, building, and installing autotools-based packages [scripts/build-util.sh:1-97]().

```mermaid
graph TD
    A["TopLevelRepo"] -->|"invokes"| B["init-submodules-no-riscv-tools.sh"]
    B -->|"calls"| C["init-submodules-no-riscv-tools-nolog.sh"]
    A -->|"invokes"| D["firesim-setup.sh"]
    D -->|"executes"| E["sims/firesim/build-setup.sh"]
    F["build-util.sh"] -->|"defines"| G["module_prepare()"]
    F -->|"defines"| H["module_build()"]
    G -->|"runs"| I["git submodule update --init"]
    H -->|"runs"| J["../configure && make install"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources:
- `scripts/init-submodules-no-riscv-tools.sh` [scripts/init-submodules-no-riscv-tools.sh:1-11]()
- `scripts/firesim-setup.sh` [scripts/firesim-setup.sh:1-16]()
- `scripts/build-util.sh` [scripts/build-util.sh:1-97]()

---

## Repository Cleanup

The `scripts/repo-clean.sh` script restores the working tree to a clean state by purging build logs from toolchain components such as libgloss, riscv-isa-sim (Spike), riscv-pk, and riscv-tests [scripts/repo-clean.sh:1-11](). Additionally, it deinitializes optional or nested submodules such as `espresso` within `generators/constellation` [scripts/repo-clean.sh:12-19](), configures local untracked file handling for `tools/cde` [scripts/repo-clean.sh:20-24](), and deinitializes the `cva6` submodule if present under `generators/cva6/src/main/resources/cva6/vsrc` [scripts/repo-clean.sh:25-35]().

Sources:
- `scripts/repo-clean.sh` [scripts/repo-clean.sh:1-35]()

---

## Ctags Generation

To support rapid code navigation across Scala, Chisel, C++, and Verilog files, Chipyard provides ctags configuration and generation hooks. The `.ctagsignore` file explicitly excludes build output directories (`*/target`), simulation collateral (`sims`), toolchain installations (`toolchains`), and local conda environments (`.conda-env`, `.ci`) from index traversal [.ctagsignore:1-5](). These rules are paired with `scripts/gen-tags.sh` to construct the project index.

Sources:
- `.ctagsignore` [.ctagsignore:1-5]()

---

## Module Uniquification & Filelist Splitting

When emitting Verilog collateral via `firtool`, Chipyard designs frequently contain shared modules instantiated across both the Device Under Test (DUT) and the simulation Harness/Model. The `scripts/uniquify-module-names.py` script post-processes emitted Verilog to resolve module name collisions by duplicating and renaming shared sources for the Model hierarchy [scripts/uniquify-module-names.py:1-24]().

### Key Functions and Data Flow
- `bfs_collect_modules(tree, child_to_ignore)`: Performs a breadth-first traversal over the firtool-emitted hierarchy JSON to gather all module names [scripts/uniquify-module-names.py:130-153]().
- `replace_module_decl(path, old, new)`: Modifies a SystemVerilog file in-place, locating the target module declaration and replacing its identifier with a uniquified suffix [scripts/uniquify-module-names.py:61-85]().
- `replace_module_instantiation(path, old, new)`: Updates parent instantiations within the Model tree to point to the newly renamed module [scripts/uniquify-module-names.py:87-120]().

```mermaid
graph TD
    A["model-hier-json / top-hier-json"] -->|"parsed by"| B["bfs_collect_modules()"]
    C["in-all-filelist / target-dir"] -->|"provides SV files"| D["uniquify-module-names.py"]
    B -->|"identifies collisions"| D
    D -->|"calls"| E["replace_module_decl()"]
    D -->|"calls"| F["replace_module_instantiation()"]
    E -->|"writes"| G["out-dut-filelist"]
    F -->|"writes"| H["out-model-filelist"]
    D -->|"writes"| I["out-model-hier-json"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources:
- `scripts/uniquify-module-names.py` [scripts/uniquify-module-names.py:1-153]()

---

## Architectural Checkpoint Generation

The `scripts/generate-ckpt.sh` script automates the creation of architectural simulation checkpoints (loadarch format) using Spike (`riscv-isa-sim`). It executes a RISC-V ELF binary under Spike in interactive debug mode until a specified program counter (`-p`) or instruction bit pattern (`-t`) is reached [scripts/generate-ckpt.sh:1-153]().

### Implementation Details
- **Arguments:** Accepts binary (`-b`), number of harts (`-n`), ISA string (`-m`), memory map overrides (`-r`), and instruction count offsets (`-i`) [scripts/generate-ckpt.sh:8-48]().
- **Interactive Command Generation:** Automatically constructs a Spike debug command script (`cmds_tmp.txt`) that dumps all general-purpose registers, floating-point registers, vector registers, control and status registers (CSRs), and memory ranges upon hitting the breakpoint [scripts/generate-ckpt.sh:148-202]().
- **ELF Reconstruction:** Locates `tohost` and `fromhost` symbols via `riscv64-unknown-elf-nm`, wraps memory dumps into raw ELF collateral using `riscv64-unknown-elf-objcopy`, and packages the state into the target `.loadarch` directory [scripts/generate-ckpt.sh:211-224]().

Sources:
- `scripts/generate-ckpt.sh` [scripts/generate-ckpt.sh:1-224]()

---

## Bash Utilities & Helpers

The `scripts/utils.sh` script establishes common execution environments across shell scripts, particularly ensuring compatibility across Linux and macOS platforms [scripts/utils.sh:1-17]().

### Key Utilities
- `common_setup()`: Determines best-effort `readlink` support [scripts/utils.sh:9-17]().
- `realpath_portable()`: Resolves absolute, canonical file paths utilizing `python3`, `perl`, or a fallback pure-shell implementation with `cd -P` [scripts/utils.sh:25-61]().
- `die()`: Standardized error logging and exit routine (`error` + `exit`) [scripts/utils.sh:64-81]().
- `save_bash_options()` / `restore_bash_options()`: Captures and restores shell option states (`set +o`) [scripts/utils.sh:84-99]().
- `replace_content()`: Python-backed wrapper around `replace-content.py` for template substitution within designated file blocks [scripts/utils.sh:101-116]().

Sources:
- `scripts/utils.sh` [scripts/utils.sh:1-116]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [build.sbt](build.sbt)
- [common.mk](common.mk)
- [project/plugins.sbt](project/plugins.sbt)
- [sims/common-sim-flags.mk](sims/common-sim-flags.mk)
- [sims/vcs/Makefile](sims/vcs/Makefile)
- [sims/vcs/vcs.mk](sims/vcs/vcs.mk)
- [sims/verilator/Makefile](sims/verilator/Makefile)
- [sims/xcelium/Makefile](sims/xcelium/Makefile)
- [sims/xcelium/xcelium.mk](sims/xcelium/xcelium.mk)
- [variables.mk](variables.mk)

</details>



This document provides a high-level overview of the Chipyard build system, which manages the compilation, elaboration, and simulation of hardware designs from Chisel/Scala source code to executable simulators. The build system coordinates SBT (Scala Build Tool), Makefiles, and external tools like `firtool` and simulator engines.

For detailed technical specifications, refer to the child pages:
- [SBT Configuration](#3.1) — Details of the SBT build configuration, subprojects, Chisel version selection, and assembly merge strategies.
- [Make-based Build Flow](#3.2) — Explanation of `common.mk`/`variables.mk`, elaboration targets, `firtool` lowering, filelists, and user-interface variables.
- [Elaboration Stage & Tapeout Tools](#3.3) — The `tools/` directory: `ChipyardStage` phases and the tapeout MacroCompiler / macro libraries.

---

## 1. Build System Architecture

The Chipyard build infrastructure couples Scala/Chisel project definitions with a comprehensive Makefile hierarchy. The build flow transforms high-level hardware generator descriptions into intermediate representations (FIRRTL), lowers them via `firtool` into Verilog, and compiles them alongside C++ testbenches into simulation executables.

```mermaid
graph TD
    subgraph "Build System Components"
        VariablesMk["variables.mk"]
        CommonMk["common.mk"]
        SimMakefiles["Simulator Makefiles\n(verilator/vcs/xcelium)"]
        BuildSBT["build.sbt"]
        
        VariablesMk --> CommonMk
        VariablesMk --> SimMakefiles
        CommonMk --> SimMakefiles
        BuildSBT --> |"defines projects"| CommonMk
    end
    
    subgraph "Build Stages"
        ChiselSources["Chisel/Scala Sources"]
        FIRRTL["FIRRTL IR"]
        Verilog["Verilog Collateral"]
        Simulator["Simulator Executable"]
        
        ChiselSources --> |"SBT / SBT Assembly"| FIRRTL
        FIRRTL --> |"firtool Lowering"| Verilog
        Verilog --> |"Verilator / VCS / Xrun"| Simulator
    end
    
    CommonMk --> |"orchestrates"| BuildStages
```

Sources: [variables.mk:1-44](), [common.mk:1-126](), [build.sbt:1-65]()

---

## 2. SBT Configuration

The Scala Build Tool (`sbt`) manages Chipyard's multi-project build definitions, dependencies, and compiler plugins in `build.sbt`. Chipyard aggregates core generators (Rocket Chip, BOOM, Shuttle, Sodor), interconnect fabric generators (Constellation), and verification collateral into a unified build environment.

For detailed information on subprojects, version selection (`USE_CHISEL7`), and assembly merge strategies, see [SBT Configuration](#3.1).

Sources: [build.sbt:1-187]()

---

## 3. Make-based Build Flow

The Makefile system—anchored by `variables.mk` and `common.mk`—defines user-facing compilation and simulation parameters (`MODEL`, `CONFIG`, `BINARY`, `TIMEOUT_CYCLES`), handles prerequisites, and drives simulator generation across backends such as Verilator, VCS, and Xcelium.

For detailed breakdowns of `common.mk`, elaboration rules, filelist generation, and compilation variables, see [Make-based Build Flow](#3.2).

Sources: [common.mk:1-126](), [variables.mk:1-143](), [sims/verilator/Makefile:1-78]()

---

## 4. Elaboration Stage & Tapeout Tools

The `tools/` directory houses elaboration machinery (such as `ChipyardStage` under `tools/stage`) that interfaces with Chisel and FIRRTL transforms, alongside tapeout infrastructure (`tools/tapeout`) containing memory macro compilers (`MacroCompiler`) and integration utilities.

For complete documentation on elaboration phases, aspect flows, and macro compilation, see [Elaboration Stage & Tapeout Tools](#3.3).

Sources: [.gitmodules:109-135]()

---

# Page: SBT Configuration

# SBT Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [build.sbt](build.sbt)
- [generators/chipyard/src/main/scala/config/fragments/PeripheralFragments.scala](generators/chipyard/src/main/scala/config/fragments/PeripheralFragments.scala)
- [project/build.properties](project/build.properties)
- [project/plugins.sbt](project/plugins.sbt)

</details>



## Purpose and Scope

This document details the Scala Build Tool (SBT) configuration for the Chipyard framework (`build.sbt`). It covers project organization, Scala and Chisel version selection logic, custom sbt-assembly merge strategies, subproject dependency management via `freshProject`, and test isolation handling. For information on the downstream Make-based compilation flow, see [Make-based Build Flow](#3.2).

Sources: [build.sbt:1-112]()

## Build Infrastructure & Root Configuration

SBT acts as the primary build orchestrator for Chipyard's Scala and Chisel components. The build is rooted at `chipyardRoot`, which encapsulates the entire hardware generator ecosystem, subprojects, and auxiliary tools.

```mermaid
graph TD
    subgraph "Natural Language & Code Space: Root Project & Settings"
    chipyardRoot["chipyardRoot<br>(Project id: chipyardRoot, base: file(.))"] -->|Applies commonSettings| commonSettings["commonSettings<br>(org, scalaVersion, resolvers, exportJars)"]
    commonSettings --> chiselSettings["chiselSettings<br>(Chisel 6 / 7 dependency injection)"]
    chiselSettings --> subprojects["Subprojects<br>(rocketchip, boom, pmu, testchipip, etc.)"]
    end
```
*Figure 1: Root project structure and settings flow.*

Sources: [build.sbt:12-64](), [build.sbt:105-111]()

## Chisel Version Selection and Compiler Settings

Chipyard supports multiple Chisel versions (Chisel 6 and Chisel 7), governed by environment variables and version mapping values defined at the top of `build.sbt`.

- `chisel6Version`: Set to `"6.7.0"` [build.sbt:3-3]()
- `chisel7Version`: Set to `"7.13.0"` [build.sbt:4-4]()
- `scalaVersionFromChisel`: Conditionally sets Scala `2.13.18` if `USE_CHISEL7` is present in the environment, otherwise `2.13.16` [build.sbt:6-6]()
- `chiselSettings`: Dynamically injects either `chisel7Settings` or `chisel6Settings` alongside Apache Commons dependencies based on the `USE_CHISEL7` environment flag [build.sbt:106-111]()

```mermaid
flowchart TD
    subgraph "Code Entity Space: Chisel Version Resolution"
    envCheck{{"sys.env.contains(\"USE_CHISEL7\")"}}
    envCheck -->|True| chisel7["chisel7Settings<br>(Chisel 7.13.0 + Scala 2.13.18 + json4s 4.1.0)"]
    envCheck -->|False| chisel6["chisel6Settings<br>(Chisel 6.7.0 + Scala 2.13.16 + json4s 4.0.5)"]
    chisel7 --> chiselSettingsNode["chiselSettings val"]
    chisel6 --> chiselSettingsNode
    end
```
*Figure 2: Conditional Chisel version configuration flow.*

Sources: [build.sbt:3-7](), [build.sbt:92-111]()

## Assembly Merge Strategies

When packaging projects into standalone JARs via `sbt-assembly`, conflicts frequently occur across Chisel, FIRRTL, and standard metadata files. Chipyard implements `chiselFirrtlMergeStrategy` and a custom `assemblyMergeStrategy` inside `commonSettings` to resolve these conflicts.

- `chiselFirrtlMergeStrategy`: Inspects dependency metadata (`Project` or `Library`). If the artifact name starts with `firrtl`, `chisel3`, or `chisel`, it preserves the target path; otherwise, it relocates conflicting classes under `renamed/` [build.sbt:15-26]().
- `assembly/assemblyMergeStrategy`: Intercepts `chisel3/stage`, `chisel/stage`, and `firrtl/stage` paths to apply `chiselFirrtlMergeStrategy`, discards `META-INF` and `module-info.class` files, and delegates all other paths to the default strategy [build.sbt:33-43]().

```mermaid
graph TD
    subgraph "Code Entity Space: Assembly Merge Flow"
    assemblyCall["assembly / assemblyMergeStrategy"] --> pathCheck{Path matching}
    pathCheck -->|chisel3/stage, chisel/stage, firrtl/stage| mergeStrat["chiselFirrtlMergeStrategy"]
    pathCheck -->|META-INF / module-info.class| discard["MergeStrategy.discard"]
    pathCheck -->|Other paths| defaultStrat["Old/Default Assembly Strategy"]
    mergeStrat --> nameInspect{"Library / Project name prefix"}
    nameInspect -->|firrtl, chisel3, chisel| keepTarget["Keep original target path"]
    nameInspect -->|Other libraries| renameTarget["Prefix with 'renamed/'"]
    end
```
*Figure 3: sbt-assembly merge strategy resolution pipeline.*

Sources: [build.sbt:15-43]()

## Subproject Organization and `freshProject` Helper

Many external hardware generators in Chipyard do not conform to standard SBT directory layouts out-of-the-box (e.g., they place Scala sources directly under subdirectories rather than `src/main/scala`). Chipyard introduces the `freshProject` helper function to normalize these subprojects.

```scala
def freshProject(name: String, dir: File): Project = {
  Project(id = name, base = dir / "src")
    .settings(
      Compile / scalaSource := baseDirectory.value / "main" / "scala",
      Compile / resourceDirectory := baseDirectory.value / "main" / "resources"
    )
}
```[build.sbt:76-82]()

This function remaps the SBT project root base to `src/` and explicitly configures `Compile / scalaSource` and `Compile / resourceDirectory` [build.sbt:76-82]().

Sources: [build.sbt:76-82]()

## Test Isolation Strategy

Rocket-Chip and Chisel-based generators frequently rely on global mutable state during circuit elaboration and test execution. To prevent state leakage and test pollution across Scala tests, Chipyard defines the `isolateAllTests` grouping function, which forces every test definition to run in an isolated subprocess group (`SubProcess(ForkOptions())`) [build.sbt:85-89]().

Sources: [build.sbt:85-89]()

---

# Page: Make-based Build Flow

# Make-based Build Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common.mk](common.mk)
- [generators/chipyard/src/main/scala/example/EmptyChipTop.scala](generators/chipyard/src/main/scala/example/EmptyChipTop.scala)
- [scripts/split-mems-conf.py](scripts/split-mems-conf.py)
- [sims/common-sim-flags.mk](sims/common-sim-flags.mk)
- [sims/vcs/Makefile](sims/vcs/Makefile)
- [sims/vcs/vcs.mk](sims/vcs/vcs.mk)
- [sims/verilator/Makefile](sims/verilator/Makefile)
- [sims/xcelium/Makefile](sims/xcelium/Makefile)
- [sims/xcelium/xcelium.mk](sims/xcelium/xcelium.mk)
- [variables.mk](variables.mk)

</details>



This document explains the Make-based build system in Chipyard, which handles the compilation process from Chisel/Scala to FIRRTL, Verilog, and finally to simulator executables. For information about SBT configuration and project structure, see [SBT Configuration](#3.1).

## Overview

The Make-based build flow in Chipyard manages the hardware generation pipeline, including:

1. Compiling Scala/Chisel sources into FIRRTL
2. Transforming FIRRTL into Verilog using FIRTOOL
3. Processing memory configurations
4. Building simulator binaries (VCS or Verilator)
5. Running RTL simulations with various options

This build system abstracts away many complex compilation steps through a standardized set of Makefile variables and targets.

```mermaid
flowchart TD
    ScalaSources["Scala/Chisel Sources"] --> |"run_sbt_assembly"| GeneratorJar["Generator JAR\n($(GENERATOR_CLASSPATH))"]
    GeneratorJar --> |"run_jar_scala_main"| FirrtlFile["FIRRTL Files\n($(FIRRTL_FILE))"]
    FirrtlFile --> |"firtool"| VerilogFiles["Verilog Files\n($(GEN_COLLATERAL_DIR))"]
    VerilogFiles --> |"VCS/Verilator"| SimExecutable["Simulator Executable\n($(sim))"]
    
    ClassPathCache["Classpath Cache\n($(CLASSPATH_CACHE))"] --> GeneratorJar
    
    BuildVariables["Build Variables\n(SUB_PROJECT, MODEL, CONFIG, etc.)"] --> GeneratorJar
    
    Annotations["Annotation Files\n($(ANNO_FILE))"] --> FirrtlFile
    
    MemoryConf["Memory Configuration\n($(MFC_SMEMS_CONF))"] --> MacroCompiler["Memory Macro Compiler"]
    VerilogFiles --> MemoryConf
    MacroCompiler --> SimExecutable
```

Sources: [common.mk:126-135](), [common.mk:186-205](), [variables.mk:156-176]()

## Key Makefile Components

The build system is organized across several key Makefiles, coordinating shared variables, common compilation logic, and simulator-specific rules (`sims/verilator/Makefile`, `sims/vcs/Makefile`, `sims/xcelium/Makefile`).

```mermaid
flowchart TD
    variables["variables.mk\n(Shared variables and defaults)"] --> common["common.mk\n(Main build rules and targets)"]
    variables --> verilatorMk["sims/verilator/Makefile"]
    variables --> vcsMk["sims/vcs/Makefile"]
    variables --> xceliumMk["sims/xcelium/Makefile"]
    
    common --> verilatorMk
    common --> vcsMk
    common --> xceliumMk
    
    SimFlags["sims/common-sim-flags.mk\n(Common simulation flags)"] --> verilatorMk
    SimFlags --> vcsMk
    SimFlags --> xceliumMk
    
    VCSFlags["sims/vcs/vcs.mk"] --> vcsMk
    XceliumFlags["sims/xcelium/xcelium.mk"] --> xceliumMk
```

Sources: [common.mk:64-74](), [variables.mk:1-143](), [sims/verilator/Makefile:1-60](), [sims/vcs/Makefile:1-53](), [sims/xcelium/Makefile:1-66]()

## Main Makefile Variables

The build flow relies on several categories of variables defined in `variables.mk` and `common.mk` to control the build process:

### Design Specification Variables

These variables define what hardware you are building and with what configuration:

| Variable | Description | Default (for Chipyard) |
|----------|-------------|------------------------|
| `SUB_PROJECT` | Subproject to build | `chipyard` |
| `SBT_PROJECT` | SBT project containing the generator | `chipyard` |
| `MODEL` | Top-level module in Chisel (usually the test harness) | `TestHarness` |
| `MODEL_PACKAGE` | Scala package containing the model | `chipyard.harness` |
| `CONFIG` | Configuration class for the design | `RocketConfig` |
| `CONFIG_PACKAGE` | Scala package containing the config | `chipyard` |
| `TOP` | Top-level module of the design | `ChipTop` |

Sources: [variables.mk:33-43](), [variables.mk:89-101]()

### Compilation & Build Variables

These variables control how the build process executes:

| Variable | Description |
|----------|-------------|
| `EXTRA_GENERATOR_REQS` | Additional make requirements for the generator |
| `EXTRA_CHISEL_OPTIONS` | Additional options for the Chisel compiler |
| `MFC_BASE_LOWERING_OPTIONS` | Override lowering options for FIRRTL compiler |
| `ASPECTS` | Comma-separated list of Chisel aspect flows to run |
| `JAVA_HEAP_SIZE` | Java heap size for SBT (default: 8G) |
| `JAVA_TOOL_OPTIONS` | Underlying JVM options |
| `FIRTOOL_BIN` | Path to CIRCT `firtool` binary |
| `USE_CHISEL7` | Set to '1' to build with Chisel 7 (requires firtool >= 1.129.0) |

Sources: [common.mk:19-48](), [variables.mk:24-32]()

### Simulation Variables

These variables control the simulation execution:

| Variable | Description |
|----------|-------------|
| `BINARY` | RISC-V ELF binary to run in simulation |
| `BINARIES` | List of RISC-V ELF binaries to run |
| `BINARY_ARGS` | Arguments to pass to the binary |
| `LOADMEM` | ELF binary to load directly into simulated DRAM |
| `EXTRA_SIM_FLAGS` | Additional runtime simulation flags |
| `NUMACTL` | Set to '1' to wrap simulator in numactl command |
| `TIMEOUT_CYCLES` | Max cycles before simulator times out (default: 10000000) |

Sources: [common.mk:63-71](), [variables.mk:45-54]()

## Build Pipeline Stages

### 1. Elaboration & FIRRTL Generation

The first stage compiles Chisel/Scala sources into FIRRTL intermediate representation and annotations via the generator invocation.

```mermaid
flowchart TD
    ScalaSources["Scala/Chisel Sources"] --> SBT["SBT with Generator.scala"]
    SBT --> |"generates"| FIRRTL["FIRRTL (.fir)"]
    SBT --> |"generates"| Annotations["Annotations (.anno.json)"]
    SBT --> |"logs to"| ChiselLog["Chisel Log (.chisel.log)"]
    
    Config["CONFIG (e.g., RocketConfig)"] --> SBT
    TopModule["MODEL (e.g., TestHarness)"] --> SBT
    ExtraOpts["EXTRA_CHISEL_OPTIONS"] --> SBT
```

Sources: [common.mk:126-135](), [variables.mk:33-43]()

### 2. Firtool Lowering & Filelists

The next stage transforms FIRRTL into Verilog using CIRCT `firtool`.

```mermaid
flowchart TD
    FIRRTL["FIRRTL (.fir)"] --> FIRTOOL["CIRCT firtool"]
    Annotations["Annotations (.anno.json)"] --> FIRTOOL
    LoweringOptions["MFC_BASE_LOWERING_OPTIONS"] --> FIRTOOL
    
    FIRTOOL --> |"generates"| SplitVerilog["Split Verilog Files ($(GEN_COLLATERAL_DIR))"]
    FIRTOOL --> |"generates"| MemConfig["Memory Configuration (.mems.conf)"]
    FIRTOOL --> |"generates"| Hierarchy["Module Hierarchy (.json)"]
    FIRTOOL --> |"emits filelists"| FileLists["ALL_MODS_FILELIST / sim_common_files (.f)"]
```

Sources: [common.mk:1-32](), [scripts/split-mems-conf.py:1-40]()

### 3. Memory Macro Compilation

Memory macros are parsed and separated using configuration splitters like `scripts/split-mems-conf.py` [scripts/split-mems-conf.py:58-99]() before being compiled by the macro compiler.

```mermaid
flowchart TD
    MemConfig["MFC_SMEMS_CONF"] --> SplitMems["scripts/split-mems-conf.py"]
    SplitMems --> TopMems["TOP_SMEMS_CONF"]
    SplitMems --> ModelMems["MODEL_SMEMS_CONF"]
    
    TopMems --> MacroCompiler["MacroCompiler"]
    MacroCompiler --> TopMemsVerilog["TOP_SMEMS_FILE (.v)"]
    MacroCompiler --> TopMemsFir["TOP_SMEMS_FIR (.fir)"]
```

Sources: [scripts/split-mems-conf.py:58-99]()

### 4. Simulator Compilation

Verilator, VCS, and Xcelium Makefiles consume the generated filelists (`.f`) and memory collateral to build executable simulators. For instance, Verilator compiles via `sims/verilator/Makefile` [sims/verilator/Makefile:1-168](), VCS via `sims/vcs/Makefile` [sims/vcs/Makefile:1-108](), and Xcelium via `sims/xcelium/Makefile` [sims/xcelium/Makefile:1-139]().

```mermaid
flowchart TD
    VerilogFiles["Verilog Files"] --> SimFiles["sim_common_files (.f)"]
    TopMemsVerilog["Memory Verilog"] --> SimFiles
    
    SimFiles --> VCS["VCS Compilation\n(sims/vcs/Makefile)"]
    SimFiles --> Verilator["Verilator Compilation\n(sims/verilator/Makefile)"]
    SimFiles --> Xcelium["Xcelium Compilation\n(sims/xcelium/Makefile)"]
    
    VCS --> VCSSimulator["VCS Simulator (simv-*)"]
    Verilator --> VerilatorSimulator["Verilator Simulator (simulator-*)"]
    Xcelium --> XceliumSimulator["Xcelium Simulator (simx-*)"]
```

Sources: [sims/verilator/Makefile:44-55](), [sims/vcs/Makefile:37-48](), [sims/xcelium/Makefile:51-62]()

## Common Build Targets

The build system provides several standard targets across simulator directories:

| Target | Description |
|--------|-------------|
| `default` | Builds a non-debug simulator |
| `debug` | Builds a debug simulator with waveform dumping |
| `verilog` | Generates intermediate Verilog files from Chisel elaboration and firtool |
| `firrtl` | Generates intermediate FIRRTL files |
| `run-binary` | Runs a simulation with the specified `BINARY` and logs instructions |
| `run-binary-fast` | Runs a simulation without instruction logs |
| `run-binary-debug` | Runs a debug simulator with instruction logging and waveform output |
| `clean` | Removes all debug/non-debug simulators and intermediate build artifacts |

Sources: [common.mk:74-91](), [variables.mk:57-63](), [sims/vcs/Makefile:30-32](), [sims/vcs/Makefile:100-108]()

Sources: [common.mk:1-126](), [variables.mk:1-143](), [sims/verilator/Makefile:1-168](), [sims/vcs/Makefile:1-108](), [sims/xcelium/Makefile:1-139](), [scripts/split-mems-conf.py:1-99]()

---

# Page: Elaboration Stage & Tapeout Tools

# Elaboration Stage & Tapeout Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Chipyard-Basics/Development-Ecosystem.rst](docs/Chipyard-Basics/Development-Ecosystem.rst)
- [docs/Tools/Chisel.rst](docs/Tools/Chisel.rst)
- [docs/Tools/Dsptools.rst](docs/Tools/Dsptools.rst)
- [docs/Tools/FIRRTL.rst](docs/Tools/FIRRTL.rst)
- [docs/Tools/Treadle.rst](docs/Tools/Treadle.rst)
- [docs/Tools/index.rst](docs/Tools/index.rst)
- [tools/stage/src/main/scala/ChipyardAnnotations.scala](tools/stage/src/main/scala/ChipyardAnnotations.scala)
- [tools/stage/src/main/scala/ChipyardCli.scala](tools/stage/src/main/scala/ChipyardCli.scala)
- [tools/stage/src/main/scala/ChipyardOptions.scala](tools/stage/src/main/scala/ChipyardOptions.scala)
- [tools/stage/src/main/scala/ChipyardStage.scala](tools/stage/src/main/scala/ChipyardStage.scala)
- [tools/stage/src/main/scala/StageUtils.scala](tools/stage/src/main/scala/StageUtils.scala)
- [tools/stage/src/main/scala/package.scala](tools/stage/src/main/scala/package.scala)
- [tools/stage/src/main/scala/phases/AddDefaultTests.scala](tools/stage/src/main/scala/phases/AddDefaultTests.scala)
- [tools/stage/src/main/scala/phases/Checks.scala](tools/stage/src/main/scala/phases/Checks.scala)
- [tools/stage/src/main/scala/phases/GenerateArtefacts.scala](tools/stage/src/main/scala/phases/GenerateArtefacts.scala)
- [tools/stage/src/main/scala/phases/GenerateFirrtlAnnos.scala](tools/stage/src/main/scala/phases/GenerateFirrtlAnnos.scala)
- [tools/stage/src/main/scala/phases/GenerateTestSuiteMakefrags.scala](tools/stage/src/main/scala/phases/GenerateTestSuiteMakefrags.scala)
- [tools/tapeout/src/main/scala/macrolib/ConfReader.scala](tools/tapeout/src/main/scala/macrolib/ConfReader.scala)
- [tools/tapeout/src/main/scala/macrolib/FillerMacroBase.scala](tools/tapeout/src/main/scala/macrolib/FillerMacroBase.scala)
- [tools/tapeout/src/main/scala/macrolib/FlipChipMacro.scala](tools/tapeout/src/main/scala/macrolib/FlipChipMacro.scala)
- [tools/tapeout/src/main/scala/macrolib/IOMacro.scala](tools/tapeout/src/main/scala/macrolib/IOMacro.scala)
- [tools/tapeout/src/main/scala/macrolib/MacroLib.scala](tools/tapeout/src/main/scala/macrolib/MacroLib.scala)
- [tools/tapeout/src/main/scala/macrolib/SRAM.scala](tools/tapeout/src/main/scala/macrolib/SRAM.scala)
- [tools/tapeout/src/main/scala/macrolib/Utils.scala](tools/tapeout/src/main/scala/macrolib/Utils.scala)
- [tools/tapeout/src/main/scala/macros/CostMetric.scala](tools/tapeout/src/main/scala/macros/CostMetric.scala)
- [tools/tapeout/src/main/scala/macros/MacroCompiler.scala](tools/tapeout/src/main/scala/macros/MacroCompiler.scala)
- [tools/tapeout/src/main/scala/macros/SynFlopsPass.scala](tools/tapeout/src/main/scala/macros/SynFlopsPass.scala)
- [tools/tapeout/src/main/scala/macros/Utils.scala](tools/tapeout/src/main/scala/macros/Utils.scala)

</details>



## Purpose and Scope
This page details the implementation of the `tools/` directory within Chipyard, focusing on the custom compilation and elaboration stages (`ChipyardStage` and `ChipyardChiselStage`), the tapeout `MacroCompiler` framework, macro library definitions (`mdf.macrolib`), and digital signal processing utilities (`dsptools`).

---

## 1. ChipyardStage Elaboration Framework

Chipyard extends the standard Chisel and FIRRTL stage mechanisms by introducing `ChipyardStage` and `ChipyardChiselStage` [tools/stage/src/main/scala/ChipyardStage.scala:12-67](). These classes inherit from `ChiselStage` and configure phase sequences using a FIRRTL `PhaseManager` [tools/stage/src/main/scala/ChipyardStage.scala:14-32,37-63]().

`ChipyardChiselStage` configures the underlying Chisel-to-FIRRTL conversion phases, including checks, aspect injection, serialization annotations, and CIRCT-specific targets (`CIRCTTarget.CHIRRTL`) [tools/stage/src/main/scala/ChipyardStage.scala:12-34](). `ChipyardStage` wraps elaboration with pre-elaboration checks, annotation transformations, test generation, test suite makefragment generation, and artifact emission [tools/stage/src/main/scala/ChipyardStage.scala:37-64]().

```mermaid
graph TD
    subgraph "Phase Execution"
      CS[ChipyardStage] --> PM[PhaseManager]
      PM -->|1. Pre-elaboration| PE[chipyard.stage.phases.PreElaboration]
      PM -->|2. Chisel Elaboration| CCS[ChipyardChiselStage]
      PM -->|3. FIRRTL & Test Generation| GA[GenerateArtefacts]
      CCS -->|Target CHIRRTL| CIRCT[circt.stage.phases.CIRCT]
    end
```
Sources: [tools/stage/src/main/scala/ChipyardStage.scala:12-67]()

---

## 2. Command-Line Options and Annotations

The elaboration stage processes several command-line flags and maps them to internal annotations using `ChipyardOptionsView` [tools/stage/src/main/scala/package.scala:10-23]() and `HasShellOptions` mixins [tools/stage/src/main/scala/ChipyardAnnotations.scala:1-79]().

Key annotations include:
* `ConfigsAnnotation`: Parsed from `--configs` (`-C`), holding a sequence of config class names [tools/stage/src/main/scala/ChipyardAnnotations.scala:31-41]().
* `TopModuleAnnotation`: Parsed from `--top-module` (`-T`), resolving the target `BaseModule` class [tools/stage/src/main/scala/ChipyardAnnotations.scala:43-53]().
* `OutputBaseNameAnnotation`: Parsed from `--name` (`-n`), defining output filenames [tools/stage/src/main/scala/ChipyardAnnotations.scala:55-65]().
* `LegacySFCAnnotation`: Parsed from `--emit-legacy-sfc` (`-els`), activating legacy SFC FIRRTL emission [tools/stage/src/main/scala/ChipyardAnnotations.scala:67-79]().

These annotations are processed and folded into a `ChipyardOptions` container instance [tools/stage/src/main/scala/ChipyardOptions.scala:5-9](), [tools/stage/src/main/scala/package.scala:10-23]().

```mermaid
graph LR
    CLI["CLI Arguments (-C, -T, -n)"] --> Annos[ChipyardOption Annotations]
    Annos --> View[ChipyardOptionsView]
    View --> Opts[ChipyardOptions Instance]
```
Sources: [tools/stage/src/main/scala/ChipyardAnnotations.scala:1-79](), [tools/stage/src/main/scala/package.scala:10-23]()

---

## 3. Tapeout Tools and Macro Compiler

The `tools/tapeout/` directory provides infrastructure for mapping abstract memory primitives (`Mem()`) in Chisel to technology-specific SRAM macros [tools/tapeout/src/main/scala/macros/MacroCompiler.scala:1-92]().

### MacroCompilerAnnotation and Modes
`MacroCompilerAnnotation` contains serialization parameters (`Params`) for memory compilation [tools/tapeout/src/main/scala/macros/MacroCompiler.scala:28-32,113-123](). The compiler supports several modes defined in `MacroCompilerAnnotation`:
* `Strict`: Must compile all memories to libraries or throw an error [tools/tapeout/src/main/scala/macros/MacroCompiler.scala:47-48]().
* `Synflops`: Replaces memories with synthesizable flip-flop arrays [tools/tapeout/src/main/scala/macros/MacroCompiler.scala:50-51]().
* `CompileAndSynflops`: Compiles memories and generates mock library versions using synflops [tools/tapeout/src/main/scala/macros/MacroCompiler.scala:53-54]().
* `FallbackSynflops`: Attempts library compilation, falling back to synflops on failure [tools/tapeout/src/main/scala/macros/MacroCompiler.scala:56-57]().
* `CompileAvailable`: Compiles available memories to libraries and leaves uncompiled memories untouched (Default) [tools/tapeout/src/main/scala/macros/MacroCompiler.scala:59-66]().

Sources: [tools/tapeout/src/main/scala/macros/MacroCompiler.scala:28-92]()

---

## 4. Macro Libraries and MDF Parser

The `mdf.macrolib` package parses memory database files (MDF) and configuration files to describe SRAM groups and instances [tools/tapeout/src/main/scala/macrolib/SRAM.scala:1-100]().

* `SRAMMacro`: Represents an individual SRAM instance with width, depth, family, vt, mux settings, and port structures [tools/tapeout/src/main/scala/macrolib/SRAM.scala:8-45](). It supports JSON serialization and deserialization via `SRAMMacro.parseJSON` [tools/tapeout/src/main/scala/macrolib/SRAM.scala:18-99]().
* `SRAMGroup`: Defines generator groups for SRAM instances across ranges of width, depth, and threshold voltage (`vt`) options [tools/tapeout/src/main/scala/macrolib/SRAM.scala:103-143]().

```mermaid
classDiagram
class SRAMMacro {
  +String name
  +Int width
  +BigInt depth
  +Seq[MacroPort] ports
  +toJSON() JsObject
}
class SRAMGroup {
  +Seq[String] name
  +Iterable[Int] depth
  +Iterable[Int] width
  +toJSON JsObject
}
SRAMMacro --> SRAMGroup : "Generated or matched by"
```
Sources: [tools/tapeout/src/main/scala/macrolib/SRAM.scala:8-143]()

---

## 5. DSP Tools & Signal Processing Utilities

`dsptools` is integrated into the Chipyard tool stack as a Chisel library for parameterizable signal processing hardware and fixed-point/floating-point test extensions [docs/Tools/Dsptools.rst:1-15](). Key features include:
* Complex number hardware types (`Complex`) [docs/Tools/Dsptools.rst:9-9]().
* Polymorphic hardware generators via typeclasses [docs/Tools/Dsptools.rst:10-11]().
* A diplomatic implementation of AXI4-Stream and verification models for APB, AXI4, and TileLink [docs/Tools/Dsptools.rst:13-14]().

Sources: [docs/Tools/Dsptools.rst:1-15]()

---

# Page: Simulation

# Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common.mk](common.mk)
- [docs/Chipyard-Basics/Initial-Repo-Setup.rst](docs/Chipyard-Basics/Initial-Repo-Setup.rst)
- [docs/Simulation/FPGA-Accelerated-Simulation.rst](docs/Simulation/FPGA-Accelerated-Simulation.rst)
- [docs/Simulation/Software-RTL-Simulation.rst](docs/Simulation/Software-RTL-Simulation.rst)
- [docs/conf.py](docs/conf.py)
- [sims/common-sim-flags.mk](sims/common-sim-flags.mk)
- [sims/vcs/Makefile](sims/vcs/Makefile)
- [sims/vcs/vcs.mk](sims/vcs/vcs.mk)
- [sims/verilator/Makefile](sims/verilator/Makefile)
- [sims/xcelium/Makefile](sims/xcelium/Makefile)
- [sims/xcelium/xcelium.mk](sims/xcelium/xcelium.mk)
- [variables.mk](variables.mk)

</details>



## Purpose and Scope

This document provides a high-level overview of the simulation options available within the Chipyard framework. Simulation is a fundamental phase of hardware verification, allowing developers to execute software workloads, run unit tests, and evaluate custom SoC configurations before committing designs to silicon or FPGAs. Chipyard integrates multiple simulation paradigms ranging from software-based cycle-approximate RTL simulators to FPGA-accelerated execution and instruction-set co-simulation.

The simulation infrastructure coordinates build systems (`variables.mk`, `common.mk`), target elaboration stages, and test harnesses. The primary simulation paths available in Chipyard include software RTL simulation (`sims/verilator`, `sims/vcs`, `sims/xcelium`), FPGA-accelerated execution via FireSim (`sims/firesim`), architectural co-simulation with Spike, and software workload execution using FireMarshal or the `tests/` directory.

```mermaid
graph TD
    SimTop["Chipyard Simulation Framework"] --> SW["Software RTL Simulation\nsims/verilator/Makefile\nsims/vcs/Makefile"]
    SimTop --> HW["FPGA-Accelerated Simulation\nsims/firesim"]
    SimTop --> CoSim["Spike Co-Simulation\nSpikeTile / SpikeConfigs"]
    SimTop --> Workloads["Software & Bare-metal Workloads\ntests/ & software/"]

    SW --> Verilator["Verilator Simulator\nsims/verilator/"]
    SW --> VCS["Synopsys VCS Simulator\nsims/vcs/"]
    SW --> Xcelium["Cadence Xcelium\nsims/xcelium/"]

    HW --> FireChip["FireChip Bridges\ngenerators/firechip/"]
    HW --> TargetCfgs["Target Configs\nTargetConfigs.scala"]
```
Sources: [common.mk:34-91](), [variables.mk:45-55](), [sims/verilator/Makefile:1-39]()

---

## Software RTL Simulation

Software RTL simulation compiles elaborated Verilog/SystemVerilog collateral into an executable simulator using open-source or commercial tools. Chipyard provides standard makefiles and driver integration for Verilator, Synopsys VCS, and Cadence Xcelium. These simulators execute RISC-V ELF binaries via the `run-binary` and test-suite targets defined in `common.mk` and simulator-specific makefiles.

Waveform generation (`USE_FST`, `USE_VPD`), thread parallelization (`VERILATOR_THREADS`), and runtime preprocessor options (`SIM_PREPROC_DEFINES` in `sims/common-sim-flags.mk`) allow developers to balance simulation throughput against diagnostic visibility. 

For details, run-binary targets, waveform configuration, and test suites, see [Software RTL Simulation](#4.1).

Sources: [common.mk:63-91](), [sims/verilator/Makefile:75-168](), [sims/common-sim-flags.mk:1-42]()

---

## FireSim

For cycle-accurate, large-scale hardware simulation at speeds orders of magnitude faster than software RTL, Chipyard integrates FireSim as a submodule library (`sims/firesim`). FireSim leverages FPGA resources—such as Amazon EC2 F2 instances or local FPGA boards—to execute target SoC designs with high performance.

Target designs in Chipyard are adapted for FireSim using specialized configuration fragments (such as `WithFireSimConfigTweaks` and `WithDefaultFireSimBridges` in `generators/firechip/chip/src/main/scala/TargetConfigs.scala`) that replace simulation-only harnesses with FPGA-compatible Bridge modules, enabling host-target communication, memory models, and networking.

For build recipes, `firesim-staging` configurations, and setup guides, see [FireSim](#4.2).

Sources: [docs/Simulation/FPGA-Accelerated-Simulation.rst:1-85](), [generators/firechip/chip/src/main/scala/TargetConfigs.scala:1-66]()

---

## Spike & Architectural Checkpoints

Chipyard supports instruction-accurate architectural co-simulation and checkpointing via integration with the Spike RISC-V ISA simulator. The `SpikeTile` and associated C++ runtime drivers (`spiketile.cc`, `SpikeConfigs`) enable lock-step execution or functional validation alongside RTL simulators. Additionally, architectural checkpoints can be generated and restored using `LOADARCH` variables in simulation makefiles, allowing complex operating systems or workloads to fast-forward past boot sequences.

For implementation details on `SpikeTile`, `spiketile.cc`, and checkpoint restore mechanisms, see [Spike & Architectural Checkpoints](#4.3).

Sources: [variables.mk:45-55](), [sims/common-sim-flags.mk:1-42]()

---

## Bare-metal Tests & Software Workloads

To verify hardware functionality, Chipyard provides multiple tiers of software tests and workloads. The top-level `tests/` directory contains C programs built with a CMake flow using `libgloss-htif` for minimal system calls. For complex operating systems and linux-based environments, Chipyard integrates FireMarshal, baremetal-ide, Zephyr, and standard benchmark suites under the `software/` directory.

For instructions on compiling custom bare-metal programs, using FireMarshal, and managing benchmark suites, see [Bare-metal Tests & Software Workloads](#4.4).

Sources: [docs/Simulation/Software-RTL-Simulation.rst:82-101]()

---

# Page: Software RTL Simulation

# Software RTL Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common.mk](common.mk)
- [docs/Chipyard-Basics/Initial-Repo-Setup.rst](docs/Chipyard-Basics/Initial-Repo-Setup.rst)
- [docs/Simulation/FPGA-Accelerated-Simulation.rst](docs/Simulation/FPGA-Accelerated-Simulation.rst)
- [docs/Simulation/Software-RTL-Simulation.rst](docs/Simulation/Software-RTL-Simulation.rst)
- [docs/conf.py](docs/conf.py)
- [generators/chipyard/src/main/scala/Subsystem.scala](generators/chipyard/src/main/scala/Subsystem.scala)
- [generators/chipyard/src/main/scala/TestSuites.scala](generators/chipyard/src/main/scala/TestSuites.scala)
- [sims/common-sim-flags.mk](sims/common-sim-flags.mk)
- [sims/vcs/Makefile](sims/vcs/Makefile)
- [sims/vcs/vcs.mk](sims/vcs/vcs.mk)
- [sims/verilator/Makefile](sims/verilator/Makefile)
- [sims/xcelium/Makefile](sims/xcelium/Makefile)
- [sims/xcelium/xcelium.mk](sims/xcelium/xcelium.mk)
- [variables.mk](variables.mk)

</details>



This page documents how to use software-based Register-Transfer Level (RTL) simulators with the Chipyard framework. RTL simulation allows you to verify the behavior of your hardware designs before moving to FPGA implementation or ASIC fabrication. Chipyard supports three main RTL simulators: Verilator (open-source), Synopsys VCS (commercial), and Cadence Xcelium (commercial).

For FPGA-accelerated simulation using FireSim, see [FireSim](#4.2).

## Simulation Types

Chipyard supports three software RTL simulator backends, configured via their respective directories under `sims/`:

| Simulator | License | Build Tool / Command | Waveform Format | Key Makefiles / Scripts |
|-----------|---------|----------------------|-----------------|-------------------------|
| Verilator | Open-source (LGPL) | `verilator --main --timing --cc --exe` [sims/verilator/Makefile:77-77]() | VCD (`.vcd`) or FST (`.fst`) [sims/verilator/Makefile:69-72]() | `sims/verilator/Makefile` [sims/verilator/Makefile:8-14]() |
| VCS       | Commercial | `vcs -full64` [sims/vcs/Makefile:57-57]() | VPD (`.vpd`) or FSDB (`.fsdb`) [sims/vcs/vcs.mk:1-11]() | `sims/vcs/Makefile`, `sims/vcs/vcs.mk` [sims/vcs/Makefile:8-28]() |
| Xcelium   | Commercial | `xrun` [sims/xcelium/Makefile:71-71]() | VCD (`.vcd`) [sims/xcelium/Makefile:106-111]() | `sims/xcelium/Makefile`, `sims/xcelium/xcelium.mk` [sims/xcelium/Makefile:19-42]() |

### Simulator Code Entity Mapping

The following diagram bridges natural language simulation concepts to the underlying code entities and makefile rules in the Chipyard repository:

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        VerilatorSim["Open-Source Verilator Simulator"]
        VCSsim["Commercial VCS Simulator"]
        XceliumSim["Commercial Xcelium Simulator"]
        CommonFlags["Common Simulation Flags & Defines"]
    end

    subgraph CodeSpace["Code Entity Space"]
        VerilatorDir["sims/verilator/Makefile"] -->|includes| CommonMk["common.mk"]
        VCSDir["sims/vcs/Makefile"] -->|includes| VCSMk["sims/vcs/vcs.mk"]
        VCSMk --> CommonMk
        XceliumDir["sims/xcelium/Makefile"] -->|includes| XceliumMk["sims/xcelium/xcelium.mk"]
        XceliumMk --> CommonMk
        CommonFlagsFile["sims/common-sim-flags.mk"] -->|included by| VerilatorDir
        CommonFlagsFile -->|included by| VCSMk
        VariablesFile["variables.mk"] -->|included by| VerilatorDir
        VariablesFile -->|included by| VCSDir
        VariablesFile -->|included by| XceliumDir
    end

    VerilatorSim --> VerilatorDir
    VCSsim --> VCSDir
    XceliumSim --> XceliumDir
    CommonFlags --> CommonFlagsFile

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: [sims/verilator/Makefile:8-60](), [sims/vcs/Makefile:8-53](), [sims/xcelium/Makefile:19-66](), [sims/common-sim-flags.mk:1-42](), [variables.mk:1-143]()

## Simulation Flow

The Chipyard software RTL simulation follows an elaboration, lowering, compilation, and execution pipeline:

```mermaid
flowchart TD
    ChiselSrc["Chisel Sources: generators/chipyard/src/main/scala"] -->|SBT Elaboration| FirrtlOut["FIRRTL Intermediate Representation"]
    FirrtlOut -->|firtool --version >= 1.129.0| VerilogOut["Verilog RTL & Filelists"]
    VerilogOut -->|TestDriver.v & ALL_MODS_FILELIST| SimCompile["Simulator Compilation: make / make debug"]
    SimCompile --> VerilatorExec["Verilator Binary: simulator-<MODEL_PACKAGE>-<CONFIG>"]
    SimCompile --> VCSExec["VCS Binary: simv-<MODEL_PACKAGE>-<CONFIG>"]
    SimCompile --> XceliumExec["Xcelium Workdir & Script: sims/xcelium/Makefile"]
    
    BinInput["RISC-V ELF Binary: BINARY=..."] --> RunSim["Execution: make run-binary"]
    VerilatorExec --> RunSim
    VCSExec --> RunSim
    XceliumExec --> RunSim
    
    RunSim --> Logs["Simulation Log & Disassembly: output/<config>/<binary>.log"]
    RunSim --> Waves["Waveforms (if debug): VCD / FST / VPD / FSDB"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: [common.mk:19-32](), [common.mk:74-90](), [sims/verilator/Makefile:44-55](), [sims/vcs/Makefile:37-48](), [sims/xcelium/Makefile:51-62]()

### Key Pipeline Stages

1. **RTL Elaboration & Lowering**: Chisel code (configured via `SUB_PROJECT`, `CONFIG`, etc. [variables.mk:33-43]()) is elaborated into FIRRTL and compiled via CIRCT `firtool` [common.mk:19-32]() into Verilog collateral in `gen-collateral/`.
2. **Simulator Compilation**: The target simulator makefile compiles the generated Verilog together with C++ drivers, HTIF (`fesvr`), and DRAMSim models (`sims/common-sim-flags.mk`) [sims/common-sim-flags.mk:9-27]().
3. **Execution**: The compiled binary (`sim` or `sim_debug`) runs the target RISC-V ELF binary (`BINARY`) under permissive flags [sims/vcs/Makefile:89-94](), [sims/xcelium/Makefile:101-118](), communicating via host-target interface (HTIF).

## Getting Started

### Choosing a Simulator and Building the Default Design

Navigate to your simulator directory of choice and run `make`:

```bash
# For open-source Verilator
cd sims/verilator
make

# For Synopsys VCS (ensure vcs is in PATH)
cd sims/vcs
make

# For Cadence Xcelium (ensure xrun is in PATH)
cd sims/xcelium
make
```

Elaborating the default `RocketConfig` requires sufficient RAM (approximately 6.5 GB); insufficient memory will result in an `Error 137` out-of-memory failure during FIRRTL/firtool compilation [docs/Simulation/Software-RTL-Simulation.rst:48-52]().

The compilation produces an executable simulator:
- Verilator: `simulator-chipyard.harness-RocketConfig` [sims/verilator/Makefile:24-26]()
- VCS: `simv-chipyard.harness-RocketConfig` [sims/vcs/Makefile:24-26]()
- Xcelium: `simx-chipyard.harness-RocketConfig` [sims/xcelium/Makefile:35-37]()

Sources: [docs/Simulation/Software-RTL-Simulation.rst:27-63](), [sims/verilator/Makefile:24-26](), [sims/vcs/Makefile:24-26](), [sims/xcelium/Makefile:35-37]()

### Running Binaries and Test Suites

Once compiled, you can run individual RISC-V binaries or automated test suites using make rules defined in [common.mk]():

```bash
# Run a specific test binary using the run-binary target
make run-binary BINARY=$RISCV/riscv64-unknown-elf/share/riscv-tests/isa/rv64ui-p-simple

# Run full RISC-V assembly test suites
make run-asm-tests-fast

# Run full RISC-V benchmark suites
make run-bmark-tests-fast
```

Sources: [common.mk:74-85](), [docs/Simulation/Software-RTL-Simulation.rst:64-81]()

## Makefile Structure and Configuration Variables

Simulation makefiles rely on variables defined in `variables.mk` and `common.mk` to parameterize the build and run stages.

```mermaid
graph TD
    subgraph ConfigSpace["Configuration Space"]
        ProjectVars["Project Variables: SBT_PROJECT, MODEL, CONFIG, TOP"]
        CompilationVars["Compilation Variables: EXTRA_SIM_CXXFLAGS, EXTRA_SIM_LDFLAGS, USE_CHISEL7, FIRTOOL_BIN"]
        SimVars["Simulation Variables: BINARY, TIMEOUT_CYCLES, RANDOM_SEED, USE_FST"]
    end

    subgraph BuildEngine["Build Engine Execution"]
        VarFile["variables.mk"] --> ProjectVars
        VarFile --> CompilationVars
        VarFile --> SimVars
        CommonMk["common.mk"] -->|consumes| VarFile
        SimMakefile["sims/{verilator,vcs,xcelium}/Makefile"] -->|includes| CommonMk
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: [variables.mk:1-143](), [common.mk:34-91]()

### Important Simulation and Compilation Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `BINARY` | Path to the RISC-V ELF binary executed by `run-binary` targets | None [variables.mk:46-46]() |
| `BINARIES` | List or directory of ELF binaries for batch execution | None [variables.mk:47-48]() |
| `LOADMEM` | If set to `1`, loads the ELF binary directly into simulated DRAM | Unset [variables.mk:50-50]() |
| `TIMEOUT_CYCLES` | Maximum clock cycles before simulation aborts | `10000000` [variables.mk:53-53]() |
| `RANDOM_SEED` | Seed for pseudo-random initialization | Simulator default [sims/verilator/Makefile:30-35](), [sims/vcs/vcs.mk:13-19]() |
| `VERILATOR_THREADS` | Number of simulation threads used by Verilator | `1` [sims/verilator/Makefile:68-89]() |
| `USE_FST` | Emits FST waveform files instead of VCD in Verilator | `0` [sims/verilator/Makefile:69-92]() |
| `USE_VPD` | Emits VPD waveform files instead of FSDB in VCS | Unset [sims/vcs/vcs.mk:1-11]() |

Sources: [variables.mk:24-54](), [sims/verilator/Makefile:64-97](), [sims/vcs/vcs.mk:1-20]()

## Simulation Outputs, Waveforms, and Debugging

### Output Logs and Traces

Running simulations via `run-binary` automatically invokes `spike-dasm` to generate instruction trace logs (`.out`) alongside standard simulation execution logs (`.log`) in the `output/` directory [sims/vcs/Makefile:88-95](), [sims/xcelium/Makefile:124-127]().

### Waveform Generation

To enable waveform dumping, compile and run the debug target:

```bash
# Build debug simulator
make debug

# Run binary with debug target (produces VCD, FST, VPD, or FSDB depending on simulator)
make run-binary-debug BINARY=...
```

Sources: [sims/vcs/Makefile:78-95](), [sims/xcelium/Makefile:113-127]()

## Performance Optimizations

1. **Fast Memory Loading (`LOADMEM=1`)**: Bypasses slow serial-link boot by loading the ELF binary directly into simulated memory [variables.mk:50-50]().
2. **Verilator Multi-threading (`VERILATOR_THREADS=N`)**: Distributes simulation load across `N` worker threads [sims/verilator/Makefile:68-89]().
3. **NUMA Interleaving (`NUMACTL=1`)**: Automatically wraps simulation execution in `numa_prefix` to optimize memory access latency on multi-socket host systems [common.mk:69-71]().

Sources: [common.mk:63-71](), [sims/verilator/Makefile:68-89]()

## Customizing Simulations and Custom Tests

### Simulating Custom Projects

To build a simulator for a custom Chipyard configuration, pass design specifier variables on the `make` command line:

```bash
make SUB_PROJECT=chipyard CONFIG=MyCustomConfig
```

Alternatively, override individual architecture and package parameters [variables.mk:33-43]():
- `SBT_PROJECT`: Scala project folder containing source definitions [variables.mk:35-35]()
- `MODEL` / `VLOG_MODEL`: Top-level Chisel harness and Verilog model [variables.mk:36-37]()
- `CONFIG` / `CONFIG_PACKAGE`: CDE parameter configuration class and package [variables.mk:39-40]()
- `TOP`: Top-level SoC module instantiated within the harness [variables.mk:43-43]()

Sources: [variables.mk:33-43](), [docs/Simulation/Software-RTL-Simulation.rst:118-159]()

### Custom Test Binaries

To run bare-metal C programs:
1. Place source files in the top-level `tests/` directory.
2. Register them under `PROGRAMS` in `tests/Makefile`.
3. Compile with `make` inside `tests/`, then run with `make run-binary BINARY=../../tests/your_program.riscv` [docs/Simulation/Software-RTL-Simulation.rst:82-98]().

Sources: [docs/Simulation/Software-RTL-Simulation.rst:82-98]()

Sources: [sims/verilator/Makefile](), [sims/vcs/Makefile](), [sims/xcelium/Makefile](), [common.mk](), [variables.mk](), [sims/common-sim-flags.mk](), [sims/vcs/vcs.mk](), [docs/Simulation/Software-RTL-Simulation.rst]()

---

# Page: FireSim

# FireSim

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Chipyard-Basics/Initial-Repo-Setup.rst](docs/Chipyard-Basics/Initial-Repo-Setup.rst)
- [docs/Simulation/FPGA-Accelerated-Simulation.rst](docs/Simulation/FPGA-Accelerated-Simulation.rst)
- [docs/Simulation/Software-RTL-Simulation.rst](docs/Simulation/Software-RTL-Simulation.rst)
- [docs/conf.py](docs/conf.py)
- [scripts/firesim-setup.sh](scripts/firesim-setup.sh)
- [scripts/init-submodules-no-riscv-tools.sh](scripts/init-submodules-no-riscv-tools.sh)
- [sims/firesim-staging/.gitignore](sims/firesim-staging/.gitignore)
- [sims/firesim-staging/Makefile](sims/firesim-staging/Makefile)
- [sims/firesim-staging/sample_config_build_recipes.yaml](sims/firesim-staging/sample_config_build_recipes.yaml)
- [sims/firesim-staging/sample_config_hwdb.yaml](sims/firesim-staging/sample_config_hwdb.yaml)

</details>



Purpose and Scope: This section provides a high-level overview of FPGA-accelerated simulation in Chipyard using FireSim. It covers repository integration, setup procedures, configuration through `firesim-staging`, build recipes, hardware databases, and links to detailed child pages for bridge implementations.

## Architectural Integration with FireSim

FireSim is an open-source cycle-accurate FPGA-accelerated full-system hardware simulation platform [docs/Simulation/FPGA-Accelerated-Simulation.rst:9-10](). Within Chipyard, it integrates via the `sims/firesim` submodule and a staging layer (`sims/firesim-staging`) that translates Chipyard generator outputs into FireSim-compatible formats.

```mermaid
graph TD
    Chipyard["Chipyard Framework"] --> Staging["sims/firesim-staging"]
    Staging --> FireSimCore["sims/firesim Submodule"]
    FireSimCore --> Manager["FireSim Simulation Manager"]
    Manager --> AWS["AWS EC2 F2 / Local FPGAs"]
    
    Recipes["sample_config_build_recipes.yaml"] --> Manager
    HWDB["sample_config_hwdb.yaml"] --> Manager

    subgraph "Generators"
        FireChip["generators/firechip"]
    end
    FireChip -.-> Staging
```

Sources: [docs/Simulation/FPGA-Accelerated-Simulation.rst:6-42](), [sims/firesim-staging/sample_config_build_recipes.yaml:1-36]()

## Setup Process

FireSim requires an explicit setup step beyond the base Chipyard initialization because of its extensive dependencies. By default, Chipyard initializes FireSim as a non-recursive or minimal submodule, which is later configured using dedicated setup scripts.

```mermaid
sequenceDiagram
    participant User as "User"
    participant Script as "scripts/firesim-setup.sh"
    participant FireSim as "sims/firesim"
    
    User->>Script: ./scripts/firesim-setup.sh
    Script->>FireSim: git config --unset submodule.sims/firesim.update
    Script->>FireSim: ./build-setup.sh --library
    Note over FireSim: Initializes FireSim as a library submodule
```

Sources: [docs/Simulation/FPGA-Accelerated-Simulation.rst:23-27](), [scripts/firesim-setup.sh:1-16]()

To prepare your environment for running FireSim simulations, execute the initialization and source the manager environment:
```shell
./scripts/firesim-setup.sh
cd sims/firesim
source sourceme-manager.sh
firesim managerinit --platform f2
```
Sources: [docs/Simulation/FPGA-Accelerated-Simulation.rst:28-36]()

## Build Recipes and Hardware Database (`firesim-staging`)

Chipyard provides pre-configured build recipes and hardware databases under `sims/firesim-staging/` to help users quickly launch simulations or build bitstreams without writing custom configurations from scratch.

- `sample_config_build_recipes.yaml`: Defines simulation build recipes specifying `PLATFORM`, `TARGET_PROJECT`, `DESIGN`, `TARGET_CONFIG`, and `PLATFORM_CONFIG` (e.g., quad-core Rocket or single-core BOOM configurations with DDR3 and NIC support) [sims/firesim-staging/sample_config_build_recipes.yaml:5-69]().
- `sample_config_hwdb.yaml`: Maps hardware database entries to pre-built Amazon Global FPGA Images (AGFIs) or cloud bitstreams (`bitstream_tar`) [sims/firesim-staging/sample_config_hwdb.yaml:1-127]().
- `Makefile`: Interfaces between Chipyard's root `variables.mk`/`common.mk` and FireSim's elaboration requirements [sims/firesim-staging/Makefile:1-44]().

```mermaid
graph LR
    BuildRecipes["sample_config_build_recipes.yaml"] --> Manager["FireSim Manager"]
    HWDB["sample_config_hwdb.yaml"] --> Manager
    Manager --> BuildBitstream["firesim buildbitstream"]
    Manager --> RunWorkload["firesim runworkload"]
```

Sources: [docs/Simulation/FPGA-Accelerated-Simulation.rst:71-85](), [sims/firesim-staging/sample_config_build_recipes.yaml:1-19](), [sims/firesim-staging/sample_config_hwdb.yaml:1-24]()

## 4.2.1 FireChip Bridges

FireSim connects target-side IOs to host-side software models using the Bridge infrastructure located in `generators/firechip`. This includes bridge interfaces, bridge stubs (such as C++ drivers and TracerV), Golden Gate synthesis annotations, and target configuration wrappers (`TargetConfigs.scala`).

For details and deep technical documentation on bridge design, binders, and golden-gate transformations, see [FireChip Bridges](#4.2.1).

Sources: [docs/Simulation/FPGA-Accelerated-Simulation.rst:46-69]()

---

# Page: FireChip Bridges

# FireChip Bridges

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generators/firechip/bridgeinterfaces/src/main/scala/CTC.scala](generators/firechip/bridgeinterfaces/src/main/scala/CTC.scala)
- [generators/firechip/bridgestubs/src/main/cc/bridges/ctc.cc](generators/firechip/bridgestubs/src/main/cc/bridges/ctc.cc)
- [generators/firechip/bridgestubs/src/main/cc/bridges/ctc.h](generators/firechip/bridgestubs/src/main/cc/bridges/ctc.h)
- [generators/firechip/bridgestubs/src/main/cc/bridges/tracerv/test/dwarftest.cc](generators/firechip/bridgestubs/src/main/cc/bridges/tracerv/test/dwarftest.cc)
- [generators/firechip/bridgestubs/src/main/cc/bridges/tracerv/tracerv_dwarf.cc](generators/firechip/bridgestubs/src/main/cc/bridges/tracerv/tracerv_dwarf.cc)
- [generators/firechip/bridgestubs/src/main/cc/bridges/tracerv/tracerv_dwarf.h](generators/firechip/bridgestubs/src/main/cc/bridges/tracerv/tracerv_dwarf.h)
- [generators/firechip/bridgestubs/src/main/cc/bridges/tracerv/tracerv_elf.cc](generators/firechip/bridgestubs/src/main/cc/bridges/tracerv/tracerv_elf.cc)
- [generators/firechip/bridgestubs/src/main/cc/bridges/tracerv/tracerv_elf.h](generators/firechip/bridgestubs/src/main/cc/bridges/tracerv/tracerv_elf.h)
- [generators/firechip/bridgestubs/src/main/scala/ctc/CTCBridge.scala](generators/firechip/bridgestubs/src/main/scala/ctc/CTCBridge.scala)
- [generators/firechip/chip/src/main/scala/BridgeBinders.scala](generators/firechip/chip/src/main/scala/BridgeBinders.scala)
- [generators/firechip/chip/src/main/scala/TargetConfigs.scala](generators/firechip/chip/src/main/scala/TargetConfigs.scala)
- [generators/firechip/goldengateimplementations/src/main/scala/CTCBridge.scala](generators/firechip/goldengateimplementations/src/main/scala/CTCBridge.scala)

</details>



## Purpose and Scope

The `generators/firechip` subprojects provide the integration layer between Chipyard-based SoC designs and FireSim (specifically Golden Gate, FireSim's compiler/simulation generator). FireChip bridges enable cycle-accurate or decoupled FPGA-accelerated simulation of target SoC peripherals (such as UART, block devices, NICs, serial links, debug modules, memory systems, and custom cross-chip interfaces) by instantiating host-target communication channels, Chisel bridge stubs, C++ driver routines, and configuration binders.

Sources: `generators/firechip/chip/src/main/scala/TargetConfigs.scala:1-146`(), `generators/firechip/chip/src/main/scala/BridgeBinders.scala:1-179`()

---

## Architecture & Directory Layout

The `generators/firechip` package is organized into four primary subprojects corresponding to distinct phases of bridge synthesis and simulation:

1. **`bridgeinterfaces`**: Defines target-side Chisel `Bundle` classes and interfaces (e.g., `CTCBridgeTargetIO`) that tap into target IO structures.
2. **`bridgestubs`**: Contains Chisel `BlackBox` stubs that connect to target interfaces and expose FireSim `HostPort` interfaces, along with C++ simulation drivers (`bridgestubs/src/main/cc/bridges/`).
3. **`goldengateimplementations`**: Implements the Golden Gate widget logic in Chisel (e.g., `CTCBridgeModule`, adapters, and FIFOs) that translates host-side streaming data into target-side protocol transactions.
4. **`chip`**: Defines CDE configuration fragments (`TargetConfigs.scala`) and FireSim harness binders (`BridgeBinders.scala`) to assemble the bridge infrastructure into full system designs.

### Component Relationship Diagram

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        TargetSoC["Target SoC Peripherals"]
        BridgeStub["Chisel Bridge Stub"]
        GoldenGateWidget["Golden Gate Widget Module"]
        CPUDriver["C++ Simulation Driver"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        BridgeTargetIO["generators/firechip/bridgeinterfaces/src/main/scala/CTC.scala:23-27"]
        BlackBoxStub["generators/firechip/bridgestubs/src/main/scala/ctc/CTCBridge.scala:14-26"]
        GGModule["generators/firechip/goldengateimplementations/src/main/scala/CTCBridge.scala:101-172"]
        CppDriver["generators/firechip/bridgestubs/src/main/cc/bridges/ctc.cc:26-117"]
    end

    TargetSoC --> BridgeTargetIO
    BridgeStub --> BlackBoxStub
    GoldenGateWidget --> GGModule
    CPUDriver --> CppDriver
```

Sources: `generators/firechip/bridgeinterfaces/src/main/scala/CTC.scala:23-27`(), `generators/firechip/bridgestubs/src/main/scala/ctc/CTCBridge.scala:14-26`(), `generators/firechip/goldengateimplementations/src/main/scala/CTCBridge.scala:101-172`(), `generators/firechip/bridgestubs/src/main/cc/bridges/ctc.cc:26-117`()

---

## Target Configurations (`TargetConfigs.scala`)

The `firechip.chip` package supplies CDE configurations that tune target SoCs specifically for FireSim simulation requirements, such as disabling incompatible hardware features, adjusting clock frequencies, and injecting bridge support.

- **`WithoutClockGating`**: Disables target clock-gating primitives because they interfere with Golden Gate's FAME-1 transformation passes (`generators/firechip/chip/src/main/scala/TargetConfigs.scala:25-28`()).
- **`WithFireSimHarnessClockBridgeInstantiator`**: Configures the test harness to use `FireSimClockBridgeInstantiator` for managing decoupled clock domains (`generators/firechip/chip/src/main/scala/TargetConfigs.scala:31-33`()).
- **`WithFireSimDesignTweaks`**: Applies core design requirements for FireSim, including disabling clock taps, narrowing the Serial TL interface width to `4`, expanding UART FIFO depths to `256` entries, adding trace IO, and incorporating block device support (`generators/firechip/chip/src/main/scala/TargetConfigs.scala:75-92`()).
- **`WithFireSimHighPerfClocking`**: Establishes high-performance multi-clock domains (e.g., `3.2 GHz` uncore buses and a separate `1 GHz` memory bus domain for FASED timing models) (`generators/firechip/chip/src/main/scala/TargetConfigs.scala:95-114`()).

Sources: `generators/firechip/chip/src/main/scala/TargetConfigs.scala:25-114`()

---

## Bridge Binders (`BridgeBinders.scala`)

Harness binders map target-level IO ports exposed by the SoC generator to specific FireSim bridge stubs within the `FireSim` test harness (`th`).

| Binder Class Name | Target Port Type | Associated Bridge Stub / Action | Source Location |
| :--- | :--- | :--- | :--- |
| `WithTSIBridgeAndHarnessRAMOverSerialTL` | `SerialTLPort` | Instantiates `SerialRAM` and attaches `TSIBridge` | `generators/firechip/chip/src/main/scala/BridgeBinders.scala:59-77`() |
| `WithCTCBridge` | `CTCPort` | Connects chip-to-chip interfaces to `CTCBridge` | `generators/firechip/chip/src/main/scala/BridgeBinders.scala:79-87`() |
| `WithDMIBridge` | `DMIPort` | Attaches `DMIBridge` for debug module access | `generators/firechip/chip/src/main/scala/BridgeBinders.scala:89-100`() |
| `WithNICBridge` | `NICPort` | Attaches `NICBridge` for Ethernet simulation | `generators/firechip/chip/src/main/scala/BridgeBinders.scala:102-106`() |
| `WithUARTBridge` | `UARTPort` | Requests a synchronized UART clock and instantiates `UARTBridge` | `generators/firechip/chip/src/main/scala/BridgeBinders.scala:108-112`() |
| `WithBlockDeviceBridge` | `BlockDevicePort` | Connects block device queues to `BlockDevBridge` | `generators/firechip/chip/src/main/scala/BridgeBinders.scala:114-118`() |
| `WithFASEDBridge` | `AXI4MemPort` | Converts AXI4 memory ports to Nasti IO and instantiates `FASEDBridge` | `generators/firechip/chip/src/main/scala/BridgeBinders.scala:121-134`() |
| `WithTracerVBridge` | `TracePort` | Maps tile trace outputs to `TracerVBridge` | `generators/firechip/chip/src/main/scala/BridgeBinders.scala:136-140`() |

Sources: `generators/firechip/chip/src/main/scala/BridgeBinders.scala:59-140`()

---

## Bridge Implementation Case Study: Chip-to-Chip (CTC) Bridge

The Chip-to-Chip (CTC) bridge serves as a concrete reference for how data flows from target logic through the bridge interface, Golden Gate widget, host streaming engine, and into the C++ driver.

### Data Flow Diagram

```mermaid
graph LR
    subgraph TargetSoC ["Target SoC Domain"]
        CTCIOCore["CTCBridgeTargetIO generators/firechip/bridgeinterfaces/src/main/scala/CTC.scala:23"]
    end

    subgraph GoldenGate ["Golden Gate Widget Domain"]
        BlackBox["CTCBridge BlackBox generators/firechip/bridgestubs/src/main/scala/ctc/CTCBridge.scala:14"]
        Widget["CTCBridgeModule generators/firechip/goldengateimplementations/src/main/scala/CTCBridge.scala:101"]
        Adapter["CTCToHostAdapter / HostToCTCAdapter generators/firechip/goldengateimplementations/src/main/scala/CTCBridge.scala:34"]
    end

    subgraph HostDriver ["Host Driver Domain"]
        StreamEngine["StreamEngine"]
        CppBridge["ctc_t Driver generators/firechip/bridgestubs/src/main/cc/bridges/ctc.cc:26"]
    end

    CTCIOCore --> BlackBox
    BlackBox --> Widget
    Widget --> Adapter
    Adapter --> StreamEngine
    StreamEngine --> CppBridge
```

Sources: `generators/firechip/bridgeinterfaces/src/main/scala/CTC.scala:23-27`(), `generators/firechip/bridgestubs/src/main/scala/ctc/CTCBridge.scala:14-26`(), `generators/firechip/goldengateimplementations/src/main/scala/CTCBridge.scala:34-103`(), `generators/firechip/bridgestubs/src/main/cc/bridges/ctc.cc:26-37`()

### 1. Bridge Interface (`bridgeinterfaces`)
The target interface defines decoupled flit channels for client and manager sub-interfaces:
- `CTCBridgeTargetIO` wraps `CTCBridgeIO` with a target clock and reset (`generators/firechip/bridgeinterfaces/src/main/scala/CTC.scala:23-27`()).
- `CTC` object defines the standard `WIDTH = 32` (`generators/firechip/bridgeinterfaces/src/main/scala/CTC.scala:19-21`()).

Sources: `generators/firechip/bridgeinterfaces/src/main/scala/CTC.scala:1-27`()

### 2. Bridge Stub (`bridgestubs`)
The Chisel `BlackBox` stub exposes the target IO and wraps it in a FireSim `HostPort`:
- `CTCBridge` extends `BlackBox` with `Bridge[HostPortIO[CTCBridgeTargetIO]]` (`generators/firechip/bridgestubs/src/main/scala/ctc/CTCBridge.scala:14-16`()).
- The companion object `CTCBridge.apply` wires target interface signals to the black box IO ports (`generators/firechip/bridgestubs/src/main/scala/ctc/CTCBridge.scala:28-53`()).

Sources: `generators/firechip/bridgestubs/src/main/scala/ctc/CTCBridge.scala:1-54`()

### 3. Golden Gate Implementation (`goldengateimplementations`)
`CTCBridgeModule` implements the FPGA-synthesizable bridge widget:
- Mixes in `StreamToHostCPU` and `StreamFromHostCPU` traits to use FireSim's streaming engines (`generators/firechip/goldengateimplementations/src/main/scala/CTCBridge.scala:101-103`()).
- Uses `CTCToHostAdapter` and `HostToCTCAdapter` to pack 32-bit tokens into 512-bit PCIe-width packets (`generators/firechip/goldengateimplementations/src/main/scala/CTCBridge.scala:34-99`()).
- Emits C++ constructor generation metadata pointing to `ctc_t` (`generators/firechip/goldengateimplementations/src/main/scala/CTCBridge.scala:159-171`()).

Sources: `generators/firechip/goldengateimplementations/src/main/scala/CTCBridge.scala:1-172`()

### 4. C++ Simulation Driver (`bridgestubs/src/main/cc/bridges/ctc.cc`)
The `ctc_t` class drives the simulation runtime on the host:
- Parses plusargs (`+macaddr`, `+connectid`, `+fifofile`, `+ctclatency`) to configure multi-chip FIFO interconnects (`generators/firechip/bridgestubs/src/main/cc/bridges/ctc.cc:39-110`()).
- `init()` opens named pipes (FIFOs) for inter-simulator communication and primes the token stream (`generators/firechip/bridgestubs/src/main/cc/bridges/ctc.cc:123-155`()).
- `tick()` pulls tokens from the target simulation stream, writes them to the peer chip's FIFO, reads response tokens from its own FIFO, and pushes them back into the target stream (`generators/firechip/bridgestubs/src/main/cc/bridges/ctc.cc:157-199`()).

Sources: `generators/firechip/bridgestubs/src/main/cc/bridges/ctc.cc:1-199`(), `generators/firechip/bridgestubs/src/main/cc/bridges/ctc.h:22-55`()

---

## TracerV and DWARF/ELF Parsing Support

FireChip includes host-side TracerV C++ utility classes that parse ELF files and DWARF debugging information to decode target program execution counters and correlate PC addresses with source functions/symbols.

- **`elf_t`**: Manages libelf descriptors (`elf_begin`, `elf_memory`), iterates over ELF section headers, extracts executable sections, and parses symbol tables (`generators/firechip/bridgestubs/src/main/cc/bridges/tracerv/tracerv_elf.cc:32-173`()).
- **`dwarf_t`**: Manages libdwarf handles (`dwarf_init_b`), walks compilation units (`dwarf_next_cu_header_d`), extracts subprograms (`DW_TAG_subprogram`), and records call sites for trace analysis (`generators/firechip/bridgestubs/src/main/cc/bridges/tracerv/tracerv_dwarf.cc:44-167`()).
- **`subroutine_map` / `subroutine_find`**: Maps instruction addresses to `subroutine_t` metadata structures for fast PC lookup during trace logging (`generators/firechip/bridgestubs/src/main/cc/bridges/tracerv/tracerv_dwarf.cc:215-226`()).

Sources: `generators/firechip/bridgestubs/src/main/cc/bridges/tracerv/tracerv_elf.cc:1-173`(), `generators/firechip/bridgestubs/src/main/cc/bridges/tracerv/tracerv_dwarf.cc:1-226`(), `generators/firechip/bridgestubs/src/main/cc/bridges/tracerv/tracerv_dwarf.h:1-65`(), `generators/firechip/bridgestubs/src/main/cc/bridges/tracerv/tracerv_elf.h:1-23`()

---

# Page: Spike & Architectural Checkpoints

# Spike & Architectural Checkpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Advanced-Concepts/Architectural-Checkpoints.rst](docs/Advanced-Concepts/Architectural-Checkpoints.rst)
- [docs/Advanced-Concepts/Managing-Published-Scala-Dependencies.rst](docs/Advanced-Concepts/Managing-Published-Scala-Dependencies.rst)
- [docs/Advanced-Concepts/index.rst](docs/Advanced-Concepts/index.rst)
- [docs/Chipyard-Basics/index.rst](docs/Chipyard-Basics/index.rst)
- [docs/Simulation/index.rst](docs/Simulation/index.rst)
- [docs/Software/FireMarshal.rst](docs/Software/FireMarshal.rst)
- [docs/Software/Spike.rst](docs/Software/Spike.rst)
- [docs/Software/index.rst](docs/Software/index.rst)
- [docs/_static/images/bringup-chipyard-config-communication.png](docs/_static/images/bringup-chipyard-config-communication.png)
- [docs/_static/images/chip-bringup-simulation.png](docs/_static/images/chip-bringup-simulation.png)
- [docs/_static/images/chip-bringup.png](docs/_static/images/chip-bringup.png)
- [docs/_static/images/chip-communication.png](docs/_static/images/chip-communication.png)
- [docs/_static/images/default-chipyard-config-communication.png](docs/_static/images/default-chipyard-config-communication.png)
- [generators/chipyard/src/main/resources/csrc/spiketile.cc](generators/chipyard/src/main/resources/csrc/spiketile.cc)
- [generators/chipyard/src/main/resources/vsrc/spiketile.v](generators/chipyard/src/main/resources/vsrc/spiketile.v)
- [generators/chipyard/src/main/scala/SpikeTile.scala](generators/chipyard/src/main/scala/SpikeTile.scala)
- [generators/chipyard/src/main/scala/config/SpikeConfigs.scala](generators/chipyard/src/main/scala/config/SpikeConfigs.scala)
- [scripts/generate-ckpt.sh](scripts/generate-ckpt.sh)

</details>



## Purpose and Scope
This page documents Spike-based co-simulation (`SpikeTile`) and the architectural checkpoint generation and restoration flow in Chipyard. Spike serves as the golden reference functional RISC-V ISA simulator (`docs/Software/Spike.rst:4`). Chipyard extends Spike into a virtual-platform model ("Spike-as-a-Tile") where Spike communicates with the SoC uncore through a cache-coherent TileLink interface or tightly-coupled memory (`docs/Software/Spike.rst:25-36`). Additionally, Chipyard provides shell scripts and configuration hooks to capture architectural state snapshots (checkpoints) using Spike and resume RTL execution from those states (`docs/Advanced-Concepts/Architectural-Checkpoints.rst:3-10`).

Sources: `docs/Software/Spike.rst:1-36()`, `docs/Advanced-Concepts/Architectural-Checkpoints.rst:1-13()`

---

## Spike-as-a-Tile (`SpikeTile`) Architecture
The `SpikeTile` integration bridges the functional RISC-V simulator (Spike) with Chisel-generated SoC components by encapsulating the Spike core model inside a black box wrapper (`generators/chipyard/src/main/scala/SpikeTile.scala:197-211`) linked against a C++ simulation interface (`generators/chipyard/src/main/resources/csrc/spiketile.cc:67-122`).

### Key Classes and Data Flow
- **`SpikeCoreParams`**: Defines ISA parameters, memory management levels (`pgLevels=5`, `useVM=true`), vector extensions, and debugging capabilities for the Spike core (`generators/chipyard/src/main/scala/SpikeTile.scala:19-74`).
- **`SpikeTile`**: A `BaseTile` implementation that exposes TileLink master nodes for instruction caches (`icacheNode`), data caches (`dcacheNode`), and MMIO (`mmioNode`), as well as an optional tightly-coupled memory (`tcmNode`) manager node (`generators/chipyard/src/main/scala/SpikeTile.scala:106-194`).
- **`chipyard_simif_t`**: Implements Spike's `simif_t` interface in C++ (`generators/chipyard/src/main/resources/csrc/spiketile.cc:67-122`) to handle memory loads/stores, cache coherence requests (Acquire/Probe/Release), and MMIO routing during simulation ticks.

```mermaid
graph TD
    subgraph "Chisel Space"
        ST[SpikeTile] --> IN[icacheNode]
        ST --> DN[dcacheNode]
        ST --> MN[mmioNode]
        ST --> TN[tcmNode]
    end

    subgraph "C++ Simulation Space"
        BB[SpikeBlackBox] --> STC[chipyard_simif_t]
        STC --> PT[processor_t]
        STC --> HTIF[htif_t]
    end

    IN --> STC
    DN --> STC
    MN --> STC
```
*Diagram 1: Code Entity Mapping for Spike-as-a-Tile Co-Simulation*

Sources: `generators/chipyard/src/main/scala/SpikeTile.scala:19-194()`, `generators/chipyard/src/main/resources/csrc/spiketile.cc:67-122()`

---

## Spike Configurations (`SpikeConfigs`)
Chipyard provides several predefined CDE configurations in `SpikeConfigs.scala` to instantiate Spike-simulated tiles under different performance and integration constraints (`generators/chipyard/src/main/scala/config/SpikeConfigs.scala:1-54`).

| Configuration Class | Description |
| :--- | :--- |
| `SpikeConfig` | Instantiates a single Spike-simulated core with default AbstractConfig settings (`generators/chipyard/src/main/scala/config/SpikeConfigs.scala:9-11`). |
| `SpikeFastUARTConfig` | Increases UART FIFO buffer entries and configures fast uniform bus frequencies to accelerate Spike text I/O (`generators/chipyard/src/main/scala/config/SpikeConfigs.scala:24-29`). |
| `SpikeUltraFastConfig` | Combines Spike TCM (`WithSpikeTCM`) with broadcast managers and no scratchpads for maximum simulation performance (`generators/chipyard/src/main/scala/config/SpikeConfigs.scala:32-36`). |
| `dmiSpikeConfig` | Configures the debug module to expose a clocked DMI port while tying off Serial-TL (`generators/chipyard/src/main/scala/config/SpikeConfigs.scala:18-21`). |
| `dmiCheckpointingSpikeUltraFastConfig` | Removes PMPs to reduce non-core architectural state for fast checkpoint restoration (`generators/chipyard/src/main/scala/config/SpikeConfigs.scala:43-45`). |

Sources: `generators/chipyard/src/main/scala/config/SpikeConfigs.scala:1-54()`

---

## Architectural Checkpoint Generation
Architectural checkpoints store a complete snapshot of an SoC's state—including memory contents, general-purpose registers, and Control and Status Registers (CSRs)—at a specific execution milestone (`docs/Advanced-Concepts/Architectural-Checkpoints.rst:3-8`).

### Generation Workflow
The shell script `scripts/generate-ckpt.sh` automates the process by invoking Spike in interactive debug mode (`spike -d`) with a generated command script (`scripts/generate-ckpt.sh:148-208`).

```mermaid
graph TD
    SH[scripts/generate-ckpt.sh] --> CMD[cmds_tmp.txt]
    CMD --> SPK[spike -d --debug-cmd]
    SPK --> DUMP[Memory and Register Dumps]
    DUMP --> LA[loadarch Directory]
    LA --> RAWMEM[raw.elf / mem.elf]
```
*Diagram 2: Checkpoint Generation Data Flow*

1. **Trigger Condition**: Users specify instruction counts (`-i`) or program counter addresses (`-p`) where the checkpoint should be captured (`scripts/generate-ckpt.sh:34-38`).
2. **State Dump**: Spike dumps hart states (integer/floating-point registers, vector registers, CSRs like `mstatus`, `satp`, `sepc`, etc.) into an output file (`scripts/generate-ckpt.sh:156-202`).
3. **Memory Packaging**: RAM contents are packaged into raw binary files and converted via `objcopy` into loadable ELF files (`scripts/generate-ckpt.sh:219-222`).

Example invocation to run `hello.riscv` for 1000 instructions and generate a checkpoint (`docs/Advanced-Concepts/Architectural-Checkpoints.rst:20-25`):
```shell
scripts/generate-ckpt.sh -b tests/hello.riscv -i 1000
```

Sources: `scripts/generate-ckpt.sh:1-233()`, `docs/Advanced-Concepts/Architectural-Checkpoints.rst:14-27()`

---

## Loading Checkpoints in RTL Simulation
Checkpoints generated by Spike can be loaded into RTL simulations (such as Verilator, VCS, or Xcelium) to resume execution instantly past long boot sequences or setup phases (`docs/Advanced-Concepts/Architectural-Checkpoints.rst:28-36`).

### Requirements and Execution
To load an architectural checkpoint (`.loadarch`), the target configuration must satisfy specific architectural criteria:
- **DMI Bringup**: Must utilize DMI-based bringup (`WithDMIDTM`) rather than default TSI bringup (`docs/Advanced-Concepts/Architectural-Checkpoints.rst:34`).
- **Fast `LOADMEM`**: Must support rapid memory loading mechanisms (`docs/Advanced-Concepts/Architectural-Checkpoints.rst:35`).
- **Matching State**: Hardware configuration (e.g., ISA strings, absence of PMPs) must align with the parameters used during checkpoint generation (`docs/Advanced-Concepts/Architectural-Checkpoints.rst:36`).

To launch a simulation using a checkpoint:
```shell
cd sims/vcs
make CONFIG=dmiRocketConfig run-binary LOADARCH=../../hello.riscv.*.loadarch
```

Sources: `docs/Advanced-Concepts/Architectural-Checkpoints.rst:28-42()`

---

# Page: Bare-metal Tests & Software Workloads

# Bare-metal Tests & Software Workloads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conda-reqs/conda-lock-reqs/conda-requirements-riscv-tools-linux-aarch64-lean.conda-lock.yml](conda-reqs/conda-lock-reqs/conda-requirements-riscv-tools-linux-aarch64-lean.conda-lock.yml)
- [conda-reqs/conda-lock-reqs/conda-requirements-riscv-tools-linux-aarch64.conda-lock.yml](conda-reqs/conda-lock-reqs/conda-requirements-riscv-tools-linux-aarch64.conda-lock.yml)
- [docs/Software/Baremetal.rst](docs/Software/Baremetal.rst)
- [docs/Software/Zephyr.rst](docs/Software/Zephyr.rst)
- [scripts/build-circt-from-source.sh](scripts/build-circt-from-source.sh)
- [tests/blkdev.c](tests/blkdev.c)
- [tests/blkdev.h](tests/blkdev.h)
- [tests/hello.c](tests/hello.c)
- [tests/marchid.h](tests/marchid.h)
- [tests/mmio.h](tests/mmio.h)
- [tests/mt-hello.c](tests/mt-hello.c)
- [tests/nic-loopback.c](tests/nic-loopback.c)
- [tests/nic.h](tests/nic.h)
- [tests/pingd.c](tests/pingd.c)
- [tests/pwm.c](tests/pwm.c)

</details>



This page covers the software ecosystem available in Chipyard for testing and executing workloads on simulated or physical RISC-V systems. It details the bare-metal C programs located in the `tests/` directory along with their CMake build infrastructure, and reviews advanced software workloads found in the `software/` directory, including the Zephyr RTOS, FireMarshal, baremetal-ide, and performance benchmarks.

---

## 1. Bare-Metal Tests (`tests/` Directory)

The `tests/` directory contains standalone C programs designed to run directly on simulated RISC-V hardware without an operating system. These programs exercise core functionalities, multi-core synchronization, and memory-mapped IO (MMIO) devices such as block devices and network interface controllers (NICs).

### Key Test Programs and Implementation

* **`tests/hello.c`**: A basic single-core test that queries the `marchid` CSR using `read_csr` [tests/hello.c:7] and prints a greeting via standard I/O [tests/hello.c:9] backed by Host-Target Interface (`htif`) system calls.
* **`tests/mt-hello.c`**: A multi-threaded test implementing a custom synchronization barrier [tests/mt-hello.c:8-26] using atomic built-ins (`__sync_synchronize`, `__sync_fetch_and_add`) [tests/mt-hello.c:14,17]. Each hart checks its `mhartid` [tests/mt-hello.c:29], participates in the barrier, and reports its execution core [tests/mt-hello.c:36].
* **`tests/blkdev.c`**: Exercises block device MMIO registers. It reads sector counts and request lengths [tests/blkdev.c:67-68], dispatches asynchronous block read/write requests via `blkdev_send_request()` [tests/blkdev.c:18,44], and polls completion queues [tests/blkdev.c:25,51] to verify data integrity against scratch buffers [tests/blkdev.c:95].
* **`tests/nic-loopback.c` & `tests/pingd.c`**: Test networking peripherals (`simplenic`). `nic-loopback.c` streams packets through send and receive rings and validates round-trip payload consistency [tests/nic-loopback.c:25-48,71], while `pingd.c` implements a lightweight ARP and ICMP/Ping daemon processing raw Ethernet frames via MMIO buffers [tests/nic-loopback.c:1, tests/pingd.c:1-254].
* **`tests/pwm.c`**: Demonstrates simple PWM peripheral control by writing period, duty cycle, and enable configuration bits directly to MMIO control registers [tests/pwm.c:1-14].

### MMIO and Hardware Abstraction Helpers
Low-level register access is standardized across tests using helper inline functions defined in `tests/mmio.h`:
* `reg_write8()` / `reg_read8()` [tests/mmio.h:6-16]
* `reg_write16()` / `reg_read16()` [tests/mmio.h:18-28]
* `reg_write32()` / `reg_read32()` [tests/mmio.h:30-40]
* `reg_write64()` / `reg_read64()` [tests/mmio.h:42-52]

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["Single-Core Hello World"] --> B["Multi-Core Barrier Test"]
        C["Block Device Test"] --> D["NIC Loopback Test"]
        E["PWM Peripheral Test"] --> F["MMIO Register Access"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        A --> G["tests/hello.c: main()"]
        B --> H["tests/mt-hello.c: barrier() & __main()"]
        C --> I["tests/blkdev.c: blkdev_read() & blkdev_write()"]
        D --> J["tests/nic-loopback.c: send_recv()"]
        E --> K["tests/pwm.c: main()"]
        F --> L["tests/mmio.h: reg_write32() & reg_read32()"]
    end
```
*Sources: [tests/hello.c:1-11](), [tests/mt-hello.c:1-48](), [tests/blkdev.c:1-105](), [tests/nic-loopback.c:1-98](), [tests/pwm.c:1-14](), [tests/mmio.h:1-54]()*, and diagram mapping.

---

## 2. Build System for Bare-Metal Programs

Building bare-metal RISC-V binaries requires a cross-compiler toolchain and a board support package like `libgloss`. 

### Compilation and Link Flags
To compile a standalone C source file for Chipyard simulation targets, invoke the compiler with specific HTIF nano specs [docs/Software/Baremetal.rst:6]:
* Compilation: `-fno-common -fno-builtin-printf -specs=htif_nano.specs` [docs/Software/Baremetal.rst:6]
* Linking: `-static -specs=htif_nano.specs` [docs/Software/Baremetal.rst:6]

### CMake Integration
The `tests/` directory provides a root `CMakeLists.txt` file to automate building all test programs [docs/Software/Baremetal.rst:27]. Developers can configure and build the test suite using standard CMake commands [docs/Software/Baremetal.rst:31-32]:

```bash
cmake . -S ./ -B ./build/ -D CMAKE_BUILD_TYPE=Debug
cmake --build ./build/ --target all
```

```mermaid
graph TD
    subgraph BuildProcess["CMake Build Flow"]
        M["CMakeLists.txt"] -->|Configures| C["CMake Build Directory"]
        C -->|Invokes| CC["riscv64-unknown-elf-gcc"]
        CC -->|Applies Flags| SF["-specs=htif_nano.specs"]
        SF -->|Produces| ELF["Standalone .riscv ELFs"]
    end
```
*Sources: [docs/Software/Baremetal.rst:1-37]()*, and diagram compilation flow.

---

## 3. Software Workloads (`software/` Directory)

Beyond simple bare-metal tests, Chipyard supports complex software workloads in the `software/` directory. These include lightweight operating systems, full Linux image generators, development environments, and benchmarks.

### Zephyr RTOS
Zephyr is a lightweight Real-Time Operating System designed for resource-constrained embedded systems, offering deterministic scheduling, low latency, and a POSIX-like API [docs/Software/Zephyr.rst:9-23]. 

#### Initialization and Build Flow
Zephyr integration relies on `west`, Zephyr's CMake-based build tool [docs/Software/Zephyr.rst:43]. The workspace is initialized via the following steps [docs/Software/Zephyr.rst:40-52]:
1. Initialize the submodule: `git submodule update --init software/zephyrproject/zephyr/` [docs/Software/Zephyr.rst:40]
2. Initialize workspace: `west init -l .` and `west config manifest.file west-riscv.yml` [docs/Software/Zephyr.rst:50-51]
3. Fetch dependencies: `west update` [docs/Software/Zephyr.rst:52]
4. Set cross-compilation environment variables (`ZEPHYR_BASE`, `ZEPHYR_TOOLCHAIN_VARIANT=cross-compile`, `CROSS_COMPILE=$RISCV/bin/riscv64-unknown-elf-`) [docs/Software/Zephyr.rst:58-60].
5. Build sample applications (e.g., `hello_world`) targeting Spike or RTL simulation [docs/Software/Zephyr.rst:66]:
   ```bash
   west build -p -b spike_riscv64 ./samples/chipyard/hello_world
   ```

#### Configuration and Architecture
* **KConfig**: Zephyr uses KConfig (`menuconfig`) to enable features, select hardware drivers (such as `CONFIG_UART_HTIF=y`), and tune system parameters [docs/Software/Zephyr.rst:101-115].
* **Device Trees**: Board-level DTS files (e.g., `spike_riscv64.dts`) and SoC-level DTS files (`virt-riscv.dtsi`) describe memory maps and peripheral topologies [docs/Software/Zephyr.rst:134-138].

```mermaid
graph TD
    subgraph ZephyrEcosystem["Zephyr RTOS Workflow"]
        W[west workspace] -->|Configures via KConfig| KC[KConfig Options]
        W -->|Parses DTS| DT[Device Tree Files]
        KC --> B[west build -b spike_riscv64]
        DT --> B
        B --> ELF[zephyr.elf]
        ELF -->|Runs on| Sim[Spike or RTL Simulator]
    end
```
*Sources: [docs/Software/Zephyr.rst:1-176]()*, and diagram Zephyr workflow.

### FireMarshal
FireMarshal is Chipyard's workload generation and management framework. It automates the process of cross-compiling software packages, building Linux kernels, and packaging root filesystems into standard disk images or initramfs archives suitable for RTL simulation and FireSim FPGA acceleration.

### Baremetal-IDE & Benchmarks
* **baremetal-ide**: Provides project templates and debugging support for bare-metal software development.
* **Benchmarks**: Standard benchmark suites (such as CoreMark, Dhrystone, and Stream) are integrated to evaluate processor performance, memory hierarchy latency, and accelerator throughput across different Chipyard core configurations.

---
*Sources: [docs/Software/Zephyr.rst:1-176](), [docs/Software/Baremetal.rst:1-37](), [tests/hello.c:1-11](), [tests/mt-hello.c:1-48](), [tests/blkdev.c:1-105](), [tests/nic-loopback.c:1-98](), [tests/pwm.c:1-14](), [tests/mmio.h:1-54]()*

---

# Page: Core Generators

# Core Generators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Chipyard-Basics/Chipyard-Components.rst](docs/Chipyard-Basics/Chipyard-Components.rst)
- [docs/Generators/CVA6.rst](docs/Generators/CVA6.rst)
- [docs/Generators/Ibex.rst](docs/Generators/Ibex.rst)
- [docs/Generators/Rocket-Chip-Generators.rst](docs/Generators/Rocket-Chip-Generators.rst)
- [docs/Generators/Rocket.rst](docs/Generators/Rocket.rst)
- [docs/Generators/Shuttle.rst](docs/Generators/Shuttle.rst)
- [docs/Generators/VexiiRiscv.rst](docs/Generators/VexiiRiscv.rst)
- [docs/Generators/fft.rst](docs/Generators/fft.rst)
- [docs/Generators/index.rst](docs/Generators/index.rst)

</details>



This page provides a high-level overview of the processor cores, vector units, accelerators, and uncore system components available in the Chipyard framework. Chipyard bundles source code for these generators under the `generators/` directory, elaborating and building them from source into software simulations, FPGA-accelerated simulations, and VLSI flows [docs/Generators/index.rst:3-15]().

As a parent page, this document summarizes the available hardware generators. For deep technical details, parameter configurations, and implementation specifics, refer to the individual child pages linked below.

```mermaid
graph TD
    subgraph "Core Generators (Generators/index.rst)"
        CoreSpace[""GeneratorsRoot [docs/Generators/index.rst:3-12]""] --> RocketTile[""RocketTile [docs/Generators/Rocket.rst:4-5]""]
        CoreSpace --> BoomTile[""BoomTile [docs/Generators/index.rst:23-23]""]
        CoreSpace --> ShuttleTile[""ShuttleTile [docs/Generators/Shuttle.rst:4-5]""]
        CoreSpace --> ThirdParty[""CVA6/Ibex/VexiiRiscv [docs/Chipyard-Basics/Chipyard-Components.rst:27-37]""]
    end

    subgraph "System & Accelerators"
        CoreSpace --> Gemmini[""Gemmini [docs/Chipyard-Basics/Chipyard-Components.rst:43-44]""]
        CoreSpace --> NoC[""Constellation [docs/Chipyard-Basics/Chipyard-Components.rst:49-50]""]
        CoreSpace --> Cache[""InclusiveCache [docs/Generators/Rocket-Chip-Generators.rst:10-10]""]
    end

    RocketTile & BoomTile & ShuttleTile & ThirdParty --> TLBus[""TileLinkBus [docs/Chipyard-Basics/Chipyard-Components.rst:62-64]""]
    Gemmini & NoC & Cache --> TLBus
```
Sources: [docs/Generators/index.rst:3-40](), [docs/Chipyard-Basics/Chipyard-Components.rst:9-64]()

---

## 5.1. BOOM Core

The Berkeley Out-of-Order Machine (BOOM) is a parameterizable superscalar out-of-order RISC-V core written in Chisel. It implements the RISC-V user, supervisor, and machine privilege levels, supporting aggressive speculative execution, advanced branch prediction, and multi-issue pipelines.

BOOM is integrated into Chipyard as a drop-in replacement for in-order tiles, sharing the same TileLink memory interface and configuration infrastructure. For detailed parameterization, microarchitecture variations (e.g., Small, Medium, Large, Mega BOOM), and configuration classes, see [BOOM Core](#5.1).

Sources: [docs/Chipyard-Basics/Chipyard-Components.rst:19-22](), [docs/Generators/index.rst:23-23]()

---

## 5.2. Sodor, Shuttle & Third-Party Cores

Chipyard supports a variety of alternative and educational CPU architectures alongside Rocket and BOOM:

* **Shuttle Core**: A superscalar in-order RISC-V core supporting dual, three, or quad-issue execution, designed to demonstrate multi-issue pipeline trade-offs [docs/Generators/Shuttle.rst:1-10]().
* **Sodor Cores**: Educational Chisel-based RISC-V processors ranging from single-cycle to 5-stage pipelined and microcoded implementations [docs/Generators/index.rst:35-35]().
* **CVA6 Core**: A 6-stage in-order application core (formerly Ariane) written in SystemVerilog and integrated via a Chisel wrapper [docs/Generators/CVA6.rst:1-6]().
* **Ibex Core**: A low-power 32-bit embedded microcontroller core implementing RV32IMC, maintained by lowRISC [docs/Generators/Ibex.rst:1-6]().
* **VexiiRiscv Core**: A dual-issue in-order 64-bit RISC-V core implemented in SpinalHDL and integrated as a Tile [docs/Generators/VexiiRiscv.rst:1-8]().

For detailed integration guides, wrappers, and configuration examples, see [Sodor, Shuttle & Third-Party Cores](#5.2).

Sources: [docs/Chipyard-Basics/Chipyard-Components.rst:23-38](), [docs/Generators/Shuttle.rst:1-10](), [docs/Generators/Ibex.rst:1-16]()

---

## 5.3. Radiance System

The Radiance system provides an integrated ML-focused architecture built around specialized accelerator datapaths. Centered primarily on the **Gemmini** spatial accelerator generator, Radiance combines high-throughput matrix-multiply units with coherent memory hierarchies and customized control processors.

For details on hardware organization, software stacks, and configuration bindings for the Radiance ML platform, see [Radiance System](#5.3).

Sources: [docs/Chipyard-Basics/Chipyard-Components.rst:43-44](), [docs/Generators/index.rst:25-25]()

---

## 5.4. Vector Units & Accelerators

Chipyard hosts a rich collection of vector processing units and decoupled hardware accelerators that interface with processor cores via **RoCC** (Rocket Custom Coprocessor) or **MMIO** TileLink buses:

* **Vector Units**: Saturn and Ara vector extension generators implementing the RISC-V Vector (RVV) ISA [docs/Generators/index.rst:26-40]().
* **Accelerators**: Gemmini (matrix multiply), NVDLA (deep learning), Mempress, CompressAcc, and Caliptra-AES cryptographic accelerators [docs/Generators/index.rst:34-38]().
* **Signal Processing**: Parameterizable FFT generator for fixed-point transform pipelines [docs/Generators/fft.rst:1-18]().

```mermaid
graph TD
    subgraph "Accelerator Generators"
        RoCCInterface[""RoCCInterface [docs/Chipyard-Basics/Chipyard-Components.rst:43-44]""] --> Gemmini[""GemminiAccelerator [docs/Chipyard-Basics/Chipyard-Components.rst:43-44]""]
        MMIOBus[""TileLinkMMIO [docs/Generators/fft.rst:15-18]""] --> FFT[""FFTGenerator [docs/Generators/fft.rst:4-10]""]
        MMIOBus --> NVDLA[""NVDLALayout [docs/Generators/index.rst:34-34]""]
        RoCCInterface --> Saturn[""SaturnVectorUnit [docs/Generators/index.rst:26-26]""]
    end
    
    subgraph "Core Integration"
        RocketTile[""RocketTile [docs/Generators/Rocket.rst:4-5]""] --> RoCCInterface
        RocketTile --> MMIOBus
    end
```
Sources: [docs/Generators/fft.rst:1-18](), [docs/Chipyard-Basics/Chipyard-Components.rst:43-44]()

For complete integration and programming models, see [Vector Units & Accelerators](#5.4).

---

## 5.5. Uncore: Interconnect, Caches & Peripherals

The uncore subsystem ties processor tiles and accelerators together into a unified system-on-chip:

* **Rocket Chip Diplomacy & Buses**: Crossbars, arbiters, and TileLink interconnect fabrics [docs/Chipyard-Basics/Chipyard-Components.rst:62-64]().
* **Caches**: Inclusive last-level cache generator (`rocket-chip-inclusive-cache`) [docs/Generators/Rocket-Chip-Generators.rst:10-10]().
* **Interconnect NoC**: Constellation Network-on-Chip generator for scalable multi-tile architectures [docs/Chipyard-Basics/Chipyard-Components.rst:49-50]().
* **Peripherals & I/O**: `rocket-chip-blocks` (UART, SPI, I2C, PWM, GPIO, JTAG) and `testchipip` simulation utilities [docs/Chipyard-Basics/Chipyard-Components.rst:52-64](), [docs/Generators/Rocket-Chip-Generators.rst:16-17]().

For detailed bus topologies, cache tuning, and peripheral memory mapping, see [Uncore: Interconnect, Caches & Peripherals](#5.5).

Sources: [docs/Chipyard-Basics/Chipyard-Components.rst:49-64](), [docs/Generators/Rocket-Chip-Generators.rst:7-17]()

---

# Page: BOOM Core

# BOOM Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Customization/Dsptools-Blocks.rst](docs/Customization/Dsptools-Blocks.rst)
- [docs/Customization/Heterogeneous-SoCs.rst](docs/Customization/Heterogeneous-SoCs.rst)
- [docs/Generators/BOOM.rst](docs/Generators/BOOM.rst)
- [docs/Generators/IceNet.rst](docs/Generators/IceNet.rst)
- [docs/Generators/TestChipIP.rst](docs/Generators/TestChipIP.rst)
- [generators/chipyard/src/main/scala/ChipTop.scala](generators/chipyard/src/main/scala/ChipTop.scala)
- [generators/chipyard/src/main/scala/config/BoomConfigs.scala](generators/chipyard/src/main/scala/config/BoomConfigs.scala)
- [generators/chipyard/src/main/scala/config/HeteroConfigs.scala](generators/chipyard/src/main/scala/config/HeteroConfigs.scala)
- [generators/chipyard/src/main/scala/config/MMIOAcceleratorConfigs.scala](generators/chipyard/src/main/scala/config/MMIOAcceleratorConfigs.scala)
- [generators/chipyard/src/main/scala/config/TracegenConfigs.scala](generators/chipyard/src/main/scala/config/TracegenConfigs.scala)
- [generators/chipyard/src/main/scala/config/TutorialConfigs.scala](generators/chipyard/src/main/scala/config/TutorialConfigs.scala)
- [generators/chipyard/src/main/scala/config/fragments/TileFragments.scala](generators/chipyard/src/main/scala/config/fragments/TileFragments.scala)
- [generators/chipyard/src/main/scala/example/GCD.scala](generators/chipyard/src/main/scala/example/GCD.scala)
- [tests/fft.c](tests/fft.c)
- [tests/gcd.c](tests/gcd.c)

</details>



The Berkeley Out-of-Order Machine (BOOM) is a high-performance, superscalar, out-of-order RISC-V processor generator implemented in Chisel. Within the Chipyard framework, BOOM cores can be integrated into standard or heterogeneous SoC designs alongside other cores like Rocket or Shuttle (`[generators/chipyard/src/main/scala/config/BoomConfigs.scala:1-146]()`, `[docs/Customization/Heterogeneous-SoCs.rst:1-51]()`).

## 1. Introduction to BOOM

BOOM implements the RV64GC instruction set architecture and is designed to scale from embedded-class micro-architectures up to aggressive, high-frequency superscalar designs. Chipyard provides support for multiple versions of BOOM, notably **BOOM v3** (stable, performant baseline) and **BOOM v4** (advanced micro-architecture exploration) (`[generators/chipyard/src/main/scala/config/BoomConfigs.scala:1-146]()`).

### BOOM Configuration and Attachment Flow in Code

```mermaid
graph TD
    A["AbstractConfig"] --> B["BoomConfigs.scala"]
    B --> C["WithNSmallBooms / WithNLargeBooms"]
    C --> D["BoomTileAttachParams"]
    D --> E["BoomTile / BoomCore"]
    E --> F["DigitalTop / ChipTop"]

    subgraph "Code Entities"
      B
      C
      D
    end
```
Sources: `[generators/chipyard/src/main/scala/config/BoomConfigs.scala:1-147]`, `[generators/chipyard/src/main/scala/config/fragments/TileFragments.scala:52-126]()`

---

## 2. BOOM Pipeline Architecture

BOOM employs a decoupled, speculative, out-of-order execution engine structured around standard RISC-V pipeline stages: fetch, decode, rename, dispatch, issue, execute, memory, writeback, and commit. 

- **Frontend**: Fetch, branch prediction (BTB, Bimodal, Tage, RAS), and instruction caching.
- **Backend**: Register renaming, reorder buffer (ROB), issue queues, and diverse functional execution units (ALUs, FPU, branch units, memory units).
- **Memory Subsystem**: Non-blocking data caches, load/store queues, and memory disambiguation logic.

```mermaid
graph TD
    subgraph "BoomCore Pipeline"
        Fetch["FetchUnit"] --> Decode["DecodeStage"]
        Decode --> Rename["RenameStage"]
        Rename --> Dispatch["DispatchStage"]
        Dispatch --> Issue["IssueQueues"]
        Issue --> Execute["ExecutionUnits"]
        Execute --> Memory["LoadStoreUnit"]
        Memory --> Writeback["Writeback"]
        Writeback --> Commit["CommitStage"]
    end
```
Sources: `[generators/chipyard/src/main/scala/config/fragments/TileFragments.scala:52-126]()`, `[generators/chipyard/src/main/scala/config/BoomConfigs.scala:1-146]()`

---

## 3. Chipyard BOOM Configurations (`BoomConfigs.scala`)

Chipyard defines pre-packaged configuration classes for BOOM v3 and v4 across multiple size classes (Small, Medium, Large, Mega) as well as specialized configurations incorporating performance monitoring units (PMUs), co-simulation (`WithCospike`), and trace generation (`WithTraceIO`) (`[generators/chipyard/src/main/scala/config/BoomConfigs.scala:10-146]()`).

### 3.1 BOOM v3 vs v4 Variant Classes
- **Small Boom (`WithNSmallBooms`)**: 1-2 issue, narrower ROB, optimized for lower area and power.
- **Medium/Large Boom (`WithNMediumBooms`, `WithNLargeBooms`)**: Balanced superscalar designs (3-4 issue).
- **Mega Boom (`WithNMegaBooms`)**: Aggressive superscalar design requiring wider system bus widths (`WithSystemBusWidth(128)`) (`[generators/chipyard/src/main/scala/config/BoomConfigs.scala:31-39]()`).

### 3.2 Configuration Mapping Diagram

```mermaid
graph LR
    Config["SmallBoomV3Config"] --> Frag1["WithNSmallBooms(1)"]
    Config --> Frag2["AbstractConfig"]
    Frag1 --> Attach["BoomTileAttachParams"]
    Attach --> Core["BoomCore"]
```
Sources: `[generators/chipyard/src/main/scala/config/BoomConfigs.scala:10-13]`, `[generators/chipyard/src/main/scala/config/fragments/TileFragments.scala:56-59]()`

---

## 4. Tile Fragments and Customization (`TileFragments.scala`)

BOOM tiles interact with Chipyard's fragment-based configuration system via helper classes defined in `TileFragments.scala`:

- **`WithL2TLBs`**: Adjusts L2 Translation Lookaside Buffer entries for both Rocket and BOOM attach parameters (`[generators/chipyard/src/main/scala/config/fragments/TileFragments.scala:52-62]()`).
- **`WithTraceIO` / `WithNoTraceIO`**: Enables or disables trace outputs on BOOM v3 and v4 cores (`[generators/chipyard/src/main/scala/config/fragments/TileFragments.scala:64-90]()`).
- **`WithNPerfCounters`**: Configures performance counter registers (`[generators/chipyard/src/main/scala/config/fragments/TileFragments.scala:92-102]()`).
- **`WithNPMPs`**: Configures Physical Memory Protection (PMP) entries across tile attach parameters (`[generators/chipyard/src/main/scala/config/fragments/TileFragments.scala:114-126]()`).

Sources: `[generators/chipyard/src/main/scala/config/fragments/TileFragments.scala:52-126]()`

---

## 5. Heterogeneous and Trace Generation Integrations

BOOM cores can be combined with Rocket cores in heterogeneous configurations (e.g., `DualLargeBoomAndSingleRocketConfig`) (`[generators/chipyard/src/main/scala/config/HeteroConfigs.scala:21-27]()`), or paired with specialized trace generators like `BoomV3TraceGenConfig` and `BoomV4TraceGenConfig` for memory hierarchy stress testing (`[generators/chipyard/src/main/scala/config/TracegenConfigs.scala:32-41]()`).

Sources: `[generators/chipyard/src/main/scala/config/HeteroConfigs.scala:21-27]()`, `[generators/chipyard/src/main/scala/config/TracegenConfigs.scala:32-41]()`

---

# Page: Sodor, Shuttle & Third-Party Cores

# Sodor, Shuttle & Third-Party Cores

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Generators/Ara.rst](docs/Generators/Ara.rst)
- [docs/Generators/CVA6.rst](docs/Generators/CVA6.rst)
- [docs/Generators/Ibex.rst](docs/Generators/Ibex.rst)
- [docs/Generators/Saturn.rst](docs/Generators/Saturn.rst)
- [docs/Generators/Shuttle.rst](docs/Generators/Shuttle.rst)
- [docs/Generators/VexiiRiscv.rst](docs/Generators/VexiiRiscv.rst)
- [docs/Generators/fft.rst](docs/Generators/fft.rst)
- [generators/chipyard/src/main/scala/config/ShuttleConfigs.scala](generators/chipyard/src/main/scala/config/ShuttleConfigs.scala)

</details>



This page documents the Sodor, Shuttle, and various third-party processor cores (including CVA6, Ibex, and VexiiRiscv) integrated within the Chipyard framework. These cores serve diverse design points, ranging from educational single-stage pipelines and embedded controllers to superscalar in-order cores and modular third-party RISC-V implementations.

Sources: [docs/Generators/Shuttle.rst:1-10](), [docs/Generators/CVA6.rst:1-20](), [docs/Generators/Ibex.rst:1-15](), [docs/Generators/VexiiRiscv.rst:1-14]()

## 1. Sodor Cores

Sodor cores are simple RISC-V implementations originally designed for educational purposes. They implement the RV32I instruction set and come in several variants with different pipeline depths (1-stage, 2-stage, 3-stage, 5-stage) and a microcode implementation.

### 1.1 Sodor Core Variants

```mermaid
graph LR
    subgraph "SodorCoreVariants"
        direction LR
        S1["Stage1Factory"]
        S2["Stage2Factory"]
        S3["Stage3Factory"]
        S5["Stage5Factory"]
        SU["UCodeFactory"]
    end
    
    S1 --> |"PipelineDepth"| S2
    S2 --> |"PipelineDepth"| S3
    S3 --> |"PipelineDepth"| S5
    
    SU --> |"MicrocodeImpl"| S1
```

Sources: [generators/chipyard/src/main/scala/config/SodorConfigs.scala:7-59]()

### 1.2 Sodor Configuration Options

Each Sodor configuration uses the `WithNSodorCores` config fragment with specific factory implementations for different pipeline depths.

| Configuration | Pipeline Stages | Factory Implementation | Description |
|---------------|----------------|------------------------|-------------|
| `Sodor1StageConfig` | 1 | `sodor.common.Stage1Factory` | Single-cycle implementation |
| `Sodor2StageConfig` | 2 | `sodor.common.Stage2Factory` | Two-stage pipeline |
| `Sodor3StageConfig` | 3 | `sodor.common.Stage3Factory(ports = 2)` | Three-stage pipeline with two memory ports |
| `Sodor3StageSinglePortConfig` | 3 | `sodor.common.Stage3Factory(ports = 1)` | Three-stage with single memory port (arbitrated) |
| `Sodor5StageConfig` | 5 | `sodor.common.Stage5Factory` | Five-stage classic RISC pipeline |
| `SodorUCodeConfig` | - | `sodor.common.UCodeFactory` | Microcode-based implementation |

Sources: [generators/chipyard/src/main/scala/config/SodorConfigs.scala:7-59]()

---

## 2. Shuttle Cores

Shuttle is a Rocket-based superscalar in-order RISC-V core supporting the base RV64IMAFDC instruction set with supervisor and user mode [docs/Generators/Shuttle.rst:1-4](). It is a 6-stage core configurable for dual, three, or quad-issue [docs/Generators/Shuttle.rst:1-4]().

### 2.1 Shuttle Architecture & Configurations

```mermaid
graph TD
    subgraph "ShuttleConfigSpace"
        SC["ShuttleConfig"] --> SC_N["shuttle.common.WithNShuttleCores"]
        SC3["Shuttle3WideConfig"] --> SC3_N["shuttle.common.WithNShuttleCores(retireWidth=3)"]
        SCOS["ShuttleCosimConfig"] --> SCOS_H["chipyard.harness.WithCospike"]
        SCOS --> SCOS_T["chipyard.config.WithTraceIO"]
        SCOS --> SCOS_R["shuttle.common.WithShuttleDebugROB"]
    end
```

Sources: [generators/chipyard/src/main/scala/config/ShuttleConfigs.scala:9-39]()

### 2.2 Shuttle Configuration Table

| Configuration Class | Retire Width | Cosimulation | Key Features | File Reference |
|---------------------|--------------|--------------|--------------|----------------|
| `ShuttleConfig` | 2 (Default) | No | Standard dual-issue | [generators/chipyard/src/main/scala/config/ShuttleConfigs.scala:9-11]() |
| `Shuttle3WideConfig` | 3 | No | Three-issue superscalar | [generators/chipyard/src/main/scala/config/ShuttleConfigs.scala:13-15]() |
| `ShuttleCosimConfig` | 2 | Yes (`WithCospike`) | TraceIO, Debug ROB | [generators/chipyard/src/main/scala/config/ShuttleConfigs.scala:18-23]() |
| `Shuttle3WideCosimConfig` | 3 | Yes (`WithCospike`) | 3-wide, TraceIO, Debug ROB | [generators/chipyard/src/main/scala/config/ShuttleConfigs.scala:25-30]() |
| `dmiShuttleCosimConfig` | 2 | Yes (`WithCospike`) | DMI DTM, SerialTL tied off | [generators/chipyard/src/main/scala/config/ShuttleConfigs.scala:32-39]() |

Sources: [generators/chipyard/src/main/scala/config/ShuttleConfigs.scala:1-39]()

---

## 3. Third-Party & External Cores

Chipyard integrates multiple external processor cores through specific tile wrappers. These wrappers bridge the core's native memory and control interfaces to Chipyard's TileLink system and diplomacy framework.

### 3.1 CVA6 Core

`CVA6` (formerly Ariane) is a 6-stage in-order scalar processor core developed by ETH Zurich and maintained by the OpenHW Group [docs/Generators/CVA6.rst:1-4]().
- **Wrapper**: Wrapped via `cva6-wrapper` into a `CVA6 tile` compatible with Rocket Chip [docs/Generators/CVA6.rst:1-6]().
- **Interface**: Uses an AXI memory interface rather than TileLink; single-core setups are recommended due to AXI non-coherency [docs/Generators/CVA6.rst:1-8]().
- **Simulation**: Supported primarily through VCS simulators (`make CONFIG=CVA6Config`) [docs/Generators/CVA6.rst:1-18]().

Sources: [docs/Generators/CVA6.rst:1-20]()

### 3.2 Ibex Core

`Ibex` is a parameterizable RV32IMC embedded core written in SystemVerilog, maintained by lowRISC [docs/Generators/Ibex.rst:1-5]().
- **Wrapper**: Wrapped via `ibex-wrapper` into an `Ibex tile` [docs/Generators/Ibex.rst:1-5]().
- **Constraints**: The `mtvec` register requires 256-byte alignment, and the reset vector is located at `BOOT_ADDR + 0x80` [docs/Generators/Ibex.rst:1-10]().
- **Build Target**: Built using standard flows (`make CONFIG=IbexConfig`) [docs/Generators/Ibex.rst:1-20]().

Sources: [docs/Generators/Ibex.rst:1-15]()

### 3.3 VexiiRiscv Core

`VexiiRiscv` is an RV64IMAFDCB in-order superscalar core implemented in SpinalHDL [docs/Generators/VexiiRiscv.rst:1-5]().
- **Integration**: Generates SystemVerilog via SpinalHDL during the build process, which is then wrapped as a Chisel blackbox (`vexiiriscv-tile`) [docs/Generators/VexiiRiscv.rst:1-8]().
- **Coherency**: Implements cache-coherent TileLink L1 data caches [docs/Generators/VexiiRiscv.rst:1-5]().
- **Configuration**: Example configuration class is `VexiiRiscvConfig` [docs/Generators/VexiiRiscv.rst:1-7]().

Sources: [docs/Generators/VexiiRiscv.rst:1-14]()

```mermaid
graph TD
    subgraph "ThirdPartyCoreIntegration"
        CVA6["CVA6Tile<br>(AXI Interface)"] --> TL_BRIDGE["AXI-to-TileLink Bridge"]
        IBEX["IbexTile<br>(SystemVerilog Core)"] --> CHISEL_BLACKBOX["Chisel Blackbox Wrapper"]
        VEX["VexiiRiscvTile<br>(SpinalHDL Generator)"] --> TL_L1["TileLink L1 D-Cache"]
        
        TL_BRIDGE --> SYS_BUS["SystemBus (TileLink)"]
        CHISEL_BLACKBOX --> SYS_BUS
        TL_L1 --> SYS_BUS
    end
```

Sources: [docs/Generators/CVA6.rst:1-8](), [docs/Generators/Ibex.rst:1-6](), [docs/Generators/VexiiRiscv.rst:1-5]()

---

## 4. Summary & Feature Comparison

| Core Family | ISA Support | Pipeline / Architecture | Memory Bus | Target Use Case |
|-------------|-------------|-------------------------|------------|-----------------|
| **Sodor** | RV32I | 1-5 stage / Microcoded | Direct / Port-arbitrated | Education & microarchitecture study [docs/Generators/Shuttle.rst:1-4]() |
| **Shuttle** | RV64IMAFDC | 6-stage superscalar (2-3 wide) | TileLink | Demonstrative superscalar / accelerator integration [docs/Generators/Shuttle.rst:1-4]() |
| **CVA6** | RV64GC | 6-stage in-order | AXI | Linux-capable embedded/application processor [docs/Generators/CVA6.rst:1-8]() |
| **Ibex** | RV32IMC | 2-stage embedded | Custom / TileLink | Ultra-low-power embedded control [docs/Generators/Ibex.rst:1-6]() |
| **VexiiRiscv**| RV64IMAFDCB | In-order superscalar (SpinalHDL) | TileLink L1 | Modular Linux-capable core [docs/Generators/VexiiRiscv.rst:1-5]() |

Sources: [docs/Generators/Shuttle.rst:1-4](), [docs/Generators/CVA6.rst:1-8](), [docs/Generators/Ibex.rst:1-6](), [docs/Generators/VexiiRiscv.rst:1-5]()

---

# Page: Vector Units & Accelerators

# Vector Units & Accelerators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Advanced-Concepts/Debugging-RTL.rst](docs/Advanced-Concepts/Debugging-RTL.rst)
- [docs/Customization/DMA-Devices.rst](docs/Customization/DMA-Devices.rst)
- [docs/Customization/Keys-Traits-Configs.rst](docs/Customization/Keys-Traits-Configs.rst)
- [docs/Customization/MMIO-Peripherals.rst](docs/Customization/MMIO-Peripherals.rst)
- [docs/Customization/RoCC-Accelerators.rst](docs/Customization/RoCC-Accelerators.rst)
- [docs/Generators/Ara.rst](docs/Generators/Ara.rst)
- [docs/Generators/Gemmini.rst](docs/Generators/Gemmini.rst)
- [docs/Generators/Saturn.rst](docs/Generators/Saturn.rst)
- [generators/chipyard/src/main/scala/config/RoCCAcceleratorConfigs.scala](generators/chipyard/src/main/scala/config/RoCCAcceleratorConfigs.scala)
- [generators/chipyard/src/main/scala/config/ShuttleConfigs.scala](generators/chipyard/src/main/scala/config/ShuttleConfigs.scala)
- [generators/chipyard/src/main/scala/example/InitZero.scala](generators/chipyard/src/main/scala/example/InitZero.scala)
- [generators/chipyard/src/main/scala/example/dsptools/GenericFIR.scala](generators/chipyard/src/main/scala/example/dsptools/GenericFIR.scala)
- [generators/chipyard/src/main/scala/example/dsptools/StreamingPassthrough.scala](generators/chipyard/src/main/scala/example/dsptools/StreamingPassthrough.scala)

</details>



This page covers the architecture, implementation details, and integration mechanisms for vector processing units (Saturn and Ara) and custom hardware accelerators (RoCC, MMIO, DMA engines like Mempress and InitZero, DNN accelerators like Gemmini, and DSP/FFT generator blocks using `dsptools`) within the Chipyard framework.

---

## 5.4.1 Vector Units: Saturn & Ara

Chipyard supports vector extensions through integrated RVV-compliant vector unit generators. 

### Saturn Vector Unit
Saturn is a parameterized RISC-V Vector Unit generator designed for tight integration with Rocket and Shuttle cores `[docs/Generators/Saturn.rst:1-4]()`. It targets short-vector-length vector microarchitectures suitable for DSP-optimized or area-efficient general-purpose cores `[docs/Generators/Saturn.rst:1-5]()`. Supported configurations and generation rules are maintained in `generators/saturn/chipyard/SaturnConfigs.scala` `[docs/Generators/Saturn.rst:1-8]().`

Key architectural features of Saturn include:
* Full support for the `V` application-profile RVV 1.0 specification `[docs/Generators/Saturn.rst:1-13]()`.
* Precise traps with virtual memory support `[docs/Generators/Saturn.rst:1-14]()`.
* Support for indexed, strided, and segmented loads and stores `[docs/Generators/Saturn.rst:1-15]()`.
* Vector mask operations, register-gather, and reduction primitives `[docs/Generators/Saturn.rst:1-16-1-17]()`.
* Optional extensions: `Zvfh` (FP16), `Zvbb` (bit-manipulation), and `Zve64d` (FP32/FP64) `[docs/Generators/Saturn.rst:1-18-1-20]()`.
* Configurable vector lengths (`Zvl64b` to `Zvl4096b`) and datapath widths (64-bit up to 512-bit) `[docs/Generators/Saturn.rst:1-21-1-22]().`

### Ara Vector Unit
Ara is an open-source, dual-issue, highly scalable vector execution unit implementing the RVV 1.0 specification, integrated into Chipyard alongside Rocket-based and custom core topologies.

```mermaid
graph TD
    Core["Rocket/Shuttle Core"] -->|Vector Instruction Stream| Saturn["SaturnVectorUnit"]
    Saturn -->|HellaCache / TL Port| L1D["Data Cache / L2"]
    
    subsource[Sources]
    classDef default stroke:#000,fill:#fff;
```
**Figure 5.4.1**: Saturn Vector Unit Interaction with Core and Memory.
*Sources:* `[docs/Generators/Saturn.rst:1-22]()`

---

## 5.4.2 RoCC Accelerators & ReRoCC

Rocket Custom Coprocessor (RoCC) accelerators integrate directly into the execution pipeline of Rocket or BOOM tiles `[docs/Customization/RoCC-Accelerators.rst:1-7]()`. 

### LazyRoCC Architecture
RoCC modules extend the `LazyRoCC` class, which wraps an internal `LazyRoCCModuleImp` `[docs/Customization/RoCC-Accelerators.rst:1-9]()`. Communication with the core and memory subsystem occurs via several standard interfaces:
* `io.cmd`: A decoupled interface providing instruction payloads (`inst`, `rs1`, `rs2`, `rd`, opcodes) `[docs/Customization/RoCC-Accelerators.rst:1-23-1-36]()`.
* `atlNode` and `tlNode`: TileLink output nodes connecting to the tile-local arbiter (backside of L1 I-cache) or directly to the L1-L2 crossbar `[docs/Customization/RoCC-Accelerators.rst:1-42-1-45]()`.
* `io.mem`: A `HellaCacheIO` interface allowing the accelerator to read/write through the core's L1 data cache using request tags `[docs/Customization/RoCC-Accelerators.rst:1-47-1-92]()`.
* `io.ptw`: Page-table walker interface for address translation `[docs/Customization/RoCC-Accelerators.rst:1-48]()`.

### ReRoCCTestConfig
ReRoCC provides multi-accelerator virtualization and multiplexing support within a tile. For example, `ReRoCCTestConfig` instantiates multiple accumulator RoCC tiles and a character count RoCC engine using `rerocc.WithReRoCC`:

```scala
class ReRoCCTestConfig extends Config(
  new rerocc.WithReRoCC ++
  new chipyard.config.WithCharacterCountRoCC ++
  new chipyard.config.WithAccumulatorRoCC ++
  new freechips.rocketchip.rocket.WithNHugeCores(1) ++
  new chipyard.config.AbstractConfig)
```
`[generators/chipyard/src/main/scala/config/RoCCAcceleratorConfigs.scala:9-17]()`

```mermaid
graph TD
    Core["Rocket/BOOM Tile"] -->|io.cmd / io.mem| LazyRoCC["LazyRoCC / ReRoCC Wrapper"]
    LazyRoCC -->|atlNode / tlNode| L1DCache["HellaCache / TileLink Bus"]
    LazyRoCC -->|ptw| PTW["Page Table Walker"]
    
    subsource[Sources]
    classDef default stroke:#000,fill:#fff;
```
**Figure 5.4.2**: RoCC Accelerator Data and Control Flow.
*Sources:* `[docs/Customization/RoCC-Accelerators.rst:1-54]()`, `[generators/chipyard/src/main/scala/config/RoCCAcceleratorConfigs.scala:1-17]()`

---

## 5.4.3 MMIO Accelerators & DMA Devices

Memory-Mapped I/O (MMIO) peripherals and Direct Memory Access (DMA) engines interface with the SoC bus hierarchy using TileLink Diplomacy nodes `[docs/Customization/MMIO-Peripherals.rst:1-8]()`.

### MMIO Peripherals & RegField Routing
Peripherals like GCD or custom Streaming Pass-through blocks use `TLRegisterNode` to map control and status registers into the Peripheral Bus (PBUS) address space `[docs/Customization/MMIO-Peripherals.rst:1-66]()`. Registers are declared with `RegField.r` and `RegField.w` primitives to bind hardware decoupled interfaces to memory-mapped registers `[docs/Customization/MMIO-Peripherals.rst:1-30-1-45]()`.

### DMA Devices: InitZero Example
DMA devices act as TileLink masters (`TLClientNode`) capable of initiating autonomous read and write transactions against the coherent memory system (typically coupled to the Front Bus `FBUS`) `[docs/Customization/DMA-Devices.rst:1-8]().` 

The `InitZero` module demonstrates a DMA engine that writes zeros across a configured memory range `[generators/chipyard/src/main/scala/example/InitZero.scala:1-59]()`:
```scala
class InitZero(implicit p: Parameters) extends LazyModule {
  val node = TLClientNode(Seq(TLMasterPortParameters.v1(Seq(TLClientParameters(
    name = "init-zero", sourceId = IdRange(0, 1))))))

  lazy val module = new InitZeroModuleImp(this)
}
```
`[generators/chipyard/src/main/scala/example/InitZero.scala:14-19]()`

The `InitZeroInjector` hooks this DMA engine into the Front Bus (`FBUS`) when `InitZeroKey` is defined in the configuration `[generators/chipyard/src/main/scala/example/InitZero.scala:1-68]()`.

Other specialized accelerators provided or integrated within Chipyard include:
* **Gemmini**: A full-system DNN hardware exploration and evaluation platform incorporating spatial array architectures `[docs/Generators/Gemmini.rst:1-6]`.
* **NVDLA**: Open-source Deep Learning Accelerator integration.
* **Mempress / Compress-acc / Caliptra-AES**: Memory bandwidth stress testers and cryptographic accelerators.

```mermaid
graph TD
    InitZero["InitZero (TLClientNode)"] -->|TL Master A channel| FBUS["Front Bus FBUS"]
    FBUS -->|Coherent Requests| Crossbar["System Bus / Memory"]
    TLRegisterNode["TLRegisterNode (MMIO)"] -->|PBUS Regmap| CPU["Rocket/BOOM Core"]
    
    subsource[Sources]
    classDef default stroke:#000,fill:#fff;
```
**Figure 5.4.3**: DMA (`InitZero`) and MMIO Peripheral Integration via TileLink Diplomacy.
*Sources:* `[generators/chipyard/src/main/scala/example/InitZero.scala:1-68](), [docs/Customization/DMA-Devices.rst:1-40]()`

---

### 5.4.4 FFT & DSP Accelerators (`dsptools` Integration)

Chipyard supports streaming digital signal processing (DSP) blocks through `dsptools` and `dspblocks` libraries. These blocks use AXI4-Stream interfaces wrapped in TileLink adapters (`TLDspBlock`) `[generators/chipyard/src/main/scala/example/dsptools/GenericFIR.scala:140-185]()`.

### GenericFIR and Streaming Chains
The `GenericFIR` module constructs a direct-form FIR filter chain using parameterized ring elements (`GenericFIRDirectCell`) `[generators/chipyard/src/main/scala/example/dsptools/GenericFIR.scala:61-136]`:

```scala
class GenericFIR[T<:Data:Ring](genIn:T, genOut:T, coeffs: => Seq[T]) extends Module {
  val io = IO(GenericFIRIO(genIn, genOut))
  val directCells = Seq.fill(coeffs.length){ Module(new GenericFIRDirectCell(genIn, genOut)).io }
  // Chain connection logic...
}
```
`[generators/chipyard/src/main/scala/example/dsptools/GenericFIR.scala:61-96]()`

`TLGenericFIRBlock` and `TLGenericFIRChain` wrap the FIR engine with TileLink read/write queues, enabling memory-mapped streaming control from software `[generators/chipyard/src/main/scala/example/dsptools/GenericFIR.scala:176-196]()`. Similarly, `TLStreamingPassthroughChain` provides a baseline sanity check streaming path `[generators/chipyard/src/main/scala/example/dsptools/StreamingPassthrough.scala:122-130]()`.

```mermaid
graph LR
    CPU["CPU / MMIO Write Queue"] -->|TLWriteQueue| StreamNode["AXI4StreamIdentityNode (GenericFIRBlock)"]
    StreamNode -->|Decoupled Stream| FIR["GenericFIR (Direct Cells)"]
    FIR -->|Filtered Stream| ReadQueue["TLReadQueue"]
    ReadQueue --> CPU
    
    subsource[Sources]
    classDef default stroke:#000,fill:#fff;
```
**Figure 5.4.4**: Streaming DSP Data Flow for `TLGenericFIRChain`.
*Sources:* `[generators/chipyard/src/main/scala/example/dsptools/GenericFIR.scala:140-197]()`

---

# Page: Uncore: Interconnect, Caches & Peripherals

# Uncore: Interconnect, Caches & Peripherals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Advanced-Concepts/Chip-Communication.rst](docs/Advanced-Concepts/Chip-Communication.rst)
- [docs/Advanced-Concepts/Top-Testharness.rst](docs/Advanced-Concepts/Top-Testharness.rst)
- [docs/Customization/Incorporating-Verilog-Blocks.rst](docs/Customization/Incorporating-Verilog-Blocks.rst)
- [docs/Generators/Constellation.rst](docs/Generators/Constellation.rst)
- [docs/Prototyping/VCU118.rst](docs/Prototyping/VCU118.rst)
- [docs/TileLink-Diplomacy-Reference/Diplomacy-Connectors.rst](docs/TileLink-Diplomacy-Reference/Diplomacy-Connectors.rst)
- [docs/TileLink-Diplomacy-Reference/EdgeFunctions.rst](docs/TileLink-Diplomacy-Reference/EdgeFunctions.rst)
- [docs/TileLink-Diplomacy-Reference/NodeTypes.rst](docs/TileLink-Diplomacy-Reference/NodeTypes.rst)
- [docs/TileLink-Diplomacy-Reference/Register-Node.rst](docs/TileLink-Diplomacy-Reference/Register-Node.rst)
- [docs/TileLink-Diplomacy-Reference/Widgets.rst](docs/TileLink-Diplomacy-Reference/Widgets.rst)
- [docs/TileLink-Diplomacy-Reference/index.rst](docs/TileLink-Diplomacy-Reference/index.rst)
- [generators/chipyard/src/main/scala/DigitalTop.scala](generators/chipyard/src/main/scala/DigitalTop.scala)
- [generators/chipyard/src/main/scala/config/AbstractConfig.scala](generators/chipyard/src/main/scala/config/AbstractConfig.scala)
- [generators/chipyard/src/main/scala/config/ClockingConfigs.scala](generators/chipyard/src/main/scala/config/ClockingConfigs.scala)
- [generators/chipyard/src/main/scala/config/MemorySystemConfigs.scala](generators/chipyard/src/main/scala/config/MemorySystemConfigs.scala)
- [generators/chipyard/src/main/scala/config/NoCConfigs.scala](generators/chipyard/src/main/scala/config/NoCConfigs.scala)
- [generators/chipyard/src/main/scala/config/RocketConfigs.scala](generators/chipyard/src/main/scala/config/RocketConfigs.scala)

</details>



### Purpose and Scope
This section details the uncore architecture of Chipyard systems, which encompasses the top-level interconnect buses, diplomacy-based configuration and connection framework, cache hierarchies (such as the Rocket Chip inclusive L2 cache and scratchpads), Constellation Network-on-Chip (NoC), IceNet network interfaces, testchipip auxiliary utilities (e.g., `SerialTL`, `SimTSI`), and standard MMIO peripherals provided by rocket-chip-blocks and SiFive block libraries.

---

## 1. Rocket Chip Buses and Diplomacy Framework

The uncore interconnect in Chipyard is constructed using Rocket Chip's **Diplomacy** framework, which enables two-phase elaboration where parameter negotiation, address map generation, and dependency tracking occur prior to hardware graph emission. At the core of a Chipyard system (`DigitalTop`) is the `BaseSubsystem` hierarchy `[docs/Advanced-Concepts/Top-Testharness.rst:38-46]()`, which instantiates standard buses without an a priori topology:
- **SBUS (System Bus)**: Connects high-performance masters (cores, DMA, L2 caches) to memory controllers or other crossbars.
- **MBUS (Memory Bus)**: Handles requests destined for off-chip DRAM or high-capacity memory channels.
- **CBUS (Control Bus)**: Routes requests to control/status registers (CSRs) and slow MMIO devices (PLIC, CLINT, UART).
- **PBUS (Periphery Bus)**: Attaches standard peripheral blocks through protocol converters.
- **FBUS (Front Bus)**: Front-end bus often used by serial links (`SerialTL`) to master the subsystem.

```mermaid
graph TD
    subgraph "Diplomacy Graph Elaboration"
        Client["ClientNode[generators/rocket-chip]"] -->|"TileLink A/D"| Crossbar["TLCrossbar[freechips.rocketchip.tilelink]"]
        Crossbar -->|"Manager / RegNode"| Manager["ManagerNode[generators/rocket-chip]"]
    end
    subgraph "Subsystem Buses"
        SBUS["SBUS[BaseSubsystem]"]
        MBUS["MBUS[BaseSubsystem]"]
        CBUS["CBUS[BaseSubsystem]"]
        PBUS["PBUS[BaseSubsystem]"]
    end
    Client -.-> SBUS
    SBUS -.-> MBUS
    CBUS -.-> PBUS

    classDef default fill:none,stroke:black,stroke-width:1px;
```
*Figure 1: Diplomacy Node and Bus Mapping in Chipyard.*

Sources: `[docs/Advanced-Concepts/Top-Testharness.rst:38-46]()`, `[docs/TileLink-Diplomacy-Reference/NodeTypes.rst:6-16]()`

---

## 2. Caches and Coherence

Chipyard supports configurable cache hierarchies, ranging from simple L1-only scratchpads to coherent multi-banked L2 inclusive cache organizations and broadcast managers.

- **Inclusive L2 Cache**: Configured via `WithNBanks`, the Rocket Chip L2 cache maintains coherence across multiple tiles using a directory-based or broadcast structure.
- **Scratchpads**: Using `testchipip.soc.WithMbusScratchpad` or `testchipip.soc.WithSbusScratchpad`, designers can instantiate on-chip SRAM scratchpads directly mapped to the memory or system bus without backing DRAM `[generators/chipyard/src/main/scala/config/MemorySystemConfigs.scala:20-30]()`.
- **Broadcast Coherence**: Enabled via `WithBroadcastManager`, replacing a complex L2 cache directory with a broadcast hub for lightweight coherence `[generators/chipyard/src/main/scala/config/MemorySystemConfigs.scala:42-45]()`.

```mermaid
graph TD
    subgraph "Core & L1 Domain"
        Core["RocketTile / BOOMTile"] --> L1D["L1 D-Cache"]
        Core --> L1I["L1 I-Cache"]
    end
    subgraph "Uncore Memory Subsystem"
        L1D --> SBUS["SBUS"]
        L1I --> SBUS
        SBUS --> L2["InclusiveCache / BroadcastManager"]
        L2 --> MBUS["MBUS / SimAXIMem"]
    end

    classDef default fill:none,stroke:black,stroke-width:1px;
```
*Figure 2: Memory Hierarchy and Coherence Flow.*

Sources: `[generators/chipyard/src/main/scala/config/RocketConfigs.scala:42-50]`, `[generators/chipyard/src/main/scala/config/MemorySystemConfigs.scala:20-45]()`

---

## 3. Constellation Network-on-Chip (NoC)

For many-core scalability, Chipyard integrates the **Constellation** NoC generator. Constellation allows replacing traditional hierarchical crossbars (SBUS, MBUS, CBUS) with packet-switched Network-on-Chip topologies (Meshes, Tori, or custom routing networks).

As demonstrated in `MultiNoCConfig`, separate NoCs can be instantiated for system, memory, and control domains using diplomatic network node mappings `[generators/chipyard/src/main/scala/config/NoCConfigs.scala:64-108]()`:
- **WithSbusNoC**: Replaces SBUS crossbars with a Mesh or custom topology routing core-to-L2 and core-to-peripherals traffic.
- **WithMbusNoC**: Routes L2 bank misses over a torus or line network to memory channels.
- **WithCbusNoC**: Manages control traffic to CLINT, PLIC, and boot ROM.

```mermaid
graph LR
    subgraph "Constellation NoC Domain"
        Core0["Core 0"] -->|"SimpleTLNoCParams"| InNode["DiplomaticNetworkNodeMapping"]
        InNode --> Router["Router[Mesh2D/Torus1D]"]
        Router --> OutNode["Outward Node Mapping"]
        OutNode --> L2Bank["L2 Bank / Memory"]
    end

    classDef default fill:none,stroke:black,stroke-width:1px;
```
*Figure 3: Constellation NoC Transaction Routing Flow.*

Sources: `[generators/chipyard/src/main/scala/config/NoCConfigs.scala:64-108]()`

---

## 4. IceNet Network Interface

Chipyard integrates **IceNet**, a high-performance, FPGA-optimized Ethernet Network Interface Controller (NIC) designed for FireSim-accelerated network simulations. 
- Integrated into `DigitalTop` via the `icenet.CanHavePeripheryIceNIC` trait `[generators/chipyard/src/main/scala/DigitalTop.scala:33-33]()`.
- Interfaces with DMA engines to transfer packet data directly over TileLink memory ports.

Sources: `[generators/chipyard/src/main/scala/DigitalTop.scala:33-33]()`

---

## 5. Testchipip Utility Library

The `testchipip` project provides essential uncore building blocks for serial communication, bringup, and testing:
- **SerialTL (`SerialTLParams`, `DecoupledExternalSyncSerialPhyParams`)**: Converts TileLink requests into a serialized physical stream (`TSIToTileLink` and `TLSerdesser`), enabling chip-to-chip or host-to-DUT communication over narrow pins (`[generators/chipyard/src/main/scala/config/AbstractConfig.scala:74-79]()`).
- **TSI (Tethered Serial Interface)**: Driven by the host-side `SimTSI` C++ stub via FESVR to load binaries and control execution `[docs/Advanced-Concepts/Chip-Communication.rst:44-63]()`.
- **Boot and Bringup**: Includes `CanHavePeripheryCustomBootPin`, boot address registers, and chip ID pins for multi-chip topologies `[generators/chipyard/src/main/scala/DigitalTop.scala:18-25]()`, `[generators/chipyard/src/main/scala/config/AbstractConfig.scala:96-99]()`.

```mermaid
graph TD
    subgraph "Host / Simulation Environment"
        FESVR["Front-End Server FESVR"] -->|"TSI Command"| SimTSI["SimTSI[C++ Test Harness]"]
    end
    subgraph "ChipTop / DUT Uncore"
        SimTSI -->|"Serial Stream"| TLSerdes["TLSerdesser / TSIToTileLink"]
        TLSerdes -->|"Master TileLink"| SBUS["SBUS / System Memory"]
    end

    classDef default fill:none,stroke:black,stroke-width:1px;
```
*Figure 4: Host-to-DUT Communication Pipeline via Testchipip.*

Sources: `[generators/chipyard/src/main/scala/DigitalTop.scala:17-25]()`, `[generators/chipyard/src/main/scala/config/AbstractConfig.scala:74-79]`, `[docs/Advanced-Concepts/Chip-Communication.rst:44-63]()`

---

## 6. Peripherals (`rocket-chip-blocks` and SiFive Blocks)

Standard MMIO peripherals are mixed into `DigitalTop` using predefined traits from SiFive blocks and custom Chipyard generators `[generators/chipyard/src/main/scala/DigitalTop.scala:26-34]()`:
- **UART, SPI, GPIO, I2C, PWM, Timers**: Instantiated via traits like `HasPeripheryUART`, `HasPeripheryGPIO`, and `HasPeripherySPIFlash`.
- **Custom MMIO Accelerators**: Example blocks such as GCD (`chipyard.example.CanHavePeripheryGCD`) demonstrate attaching custom RTL or Verilog blackboxes (`GCDMMIOBlackBox`) to TileLink via `TLRegisterNode` and `regmap` `[generators/chipyard/src/main/scala/DigitalTop.scala:34-34]`, `[docs/Customization/Incorporating-Verilog-Blocks.rst:37-104]()`.

Sources: `[generators/chipyard/src/main/scala/DigitalTop.scala:26-34]()`, `[docs/Customization/Incorporating-Verilog-Blocks.rst:37-104]()`

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Chipyard-Basics/Configs-Parameters-Mixins.rst](docs/Chipyard-Basics/Configs-Parameters-Mixins.rst)
- [docs/Customization/Custom-Core.rst](docs/Customization/Custom-Core.rst)
- [docs/Customization/Memory-Hierarchy.rst](docs/Customization/Memory-Hierarchy.rst)
- [docs/Customization/index.rst](docs/Customization/index.rst)
- [generators/chipyard/src/main/scala/DigitalTop.scala](generators/chipyard/src/main/scala/DigitalTop.scala)
- [generators/chipyard/src/main/scala/config/AbstractConfig.scala](generators/chipyard/src/main/scala/config/AbstractConfig.scala)
- [generators/chipyard/src/main/scala/config/RocketConfigs.scala](generators/chipyard/src/main/scala/config/RocketConfigs.scala)
- [generators/chipyard/src/main/scala/example/TutorialTile.scala](generators/chipyard/src/main/scala/example/TutorialTile.scala)

</details>



The Configuration System in Chipyard provides a flexible, modular framework for customizing SoC designs without requiring invasive RTL modifications. Built on top of the Chisle/Chips Alliance `CDE` (Configurable Design Space) parameter system (`org.chipsalliance.cde.config.Config`), Chipyard allows developers to compose partial configurations—known as config fragments—into complete, instantiable SoC configurations.

For detailed documentation on specific sub-topics, refer to the child pages:
- **[Config Fragments](#6.1)** — Using config fragments (tile, peripheral, clocking, subsystem, RoCC, tracegen) to customize Chipyard designs; `AbstractConfig` and example configs.
- **[IO & Harness Binders](#6.2)** — The `IOBinder` and `HarnessBinder` systems, ports, test harnesses, multi-chip/chiplet binders, and `FlatTestHarness`.
- **[Clock System](#6.3)** — Clock generation and configuration: `ClockBinders`, `HasChipyardPRCI`, dividers, selectors, gaters, reset setters, and clock taps.
- **[DigitalTop, ChipTop & Subsystem](#6.4)** — The top-level hardware hierarchy: `ChipTop`, `DigitalTop`, `Subsystem` / system traits, `ConfigFinder`, custom/flat/empty chip tops, and `TestSuites`.
- **[Customization Guides](#6.5)** — Adding custom cores, MMIO/RoCC/DMA devices, Verilog blocks, HLS, DSP blocks, boot process, and memory hierarchy customization.

---

## Overview of the CDE Parameter System

Chipyard's configuration infrastructure relies heavily on Scala classes extending `org.chipsalliance.cde.config.Config` and parameter maps (`org.chipsalliance.cde.config.Parameters`). A `Config` instance merges configuration functions using the `++` operator, where right-most fragments override or extend left-most parameters.

```mermaid
graph TD
    subgraph "Code Entity Space"
        Config["org.chipsalliance.cde.config.Config"]
        AbstractConfig["chipyard.config.AbstractConfig"]
        RocketConfig["chipyard.RocketConfig"]
        Parameters["org.chipsalliance.cde.config.Parameters"]
        DigitalTop["chipyard.DigitalTop"]
        ChipTop["chipyard.ChipTop"]
    end
    Config --> AbstractConfig
    AbstractConfig --> RocketConfig
    RocketConfig --> Parameters
    Parameters --> DigitalTop
    DigitalTop --> ChipTop
```

Sources: [generators/chipyard/src/main/scala/config/AbstractConfig.scala:13-37](), [generators/chipyard/src/main/scala/config/RocketConfigs.scala:11-14](), [generators/chipyard/src/main/scala/DigitalTop.scala:16-42]()

---

## Configuration Workflow and Components

The configuration workflow moves from granular modifier functions (`With<Setting>`) to composite configurations, culminating in parameter resolution during hardware elaboration of `DigitalTop` and `ChipTop`.

```mermaid
graph TD
    subgraph "Config Workflow"
        Fragments["Config Fragments With<Name>"] --> |"composed with ++"| CompleteConfig["Config"]
        CompleteConfig --> |"produces"| Parameters["Parameters p"]
        Parameters --> |"passed to"| BuildSystem["BuildSystem / DigitalTop"]
        BuildSystem --> |"elaborated by"| ChipTop["ChipTop"]
    end
```

Sources: [generators/chipyard/src/main/scala/DigitalTop.scala:16-42](), [generators/chipyard/src/main/scala/config/AbstractConfig.scala:13-37]()

### AbstractConfig and Base Definitions

Every standard Chipyard design inherits from `chipyard.config.AbstractConfig` [generators/chipyard/src/main/scala/config/AbstractConfig.scala:13-37](). `AbstractConfig` sets up default test harness adapters (`HarnessBinders`), input/output pad cells (`IOBinders`), a single serial TileLink (`SerialTL`) channel, a default UART MMIO device, JTAG debug settings, and memory channel allocations. Concrete configurations like `RocketConfig` [generators/chipyard/src/main/scala/config/RocketConfigs.scala:11-13]() extend `AbstractConfig` by adding processor tiles (e.g., `WithNHugeCores`).

For detailed usage of config fragments and writing custom configuration mixins, see [Config Fragments](#6.1).

Sources: [generators/chipyard/src/main/scala/config/AbstractConfig.scala:13-37](), [generators/chipyard/src/main/scala/config/RocketConfigs.scala:11-14]()

---

## Top-Level Hardware Integration

Once parameters are instantiated into a `Parameters` object (`p`), they govern the structural elaboration of the top-level SoC via `DigitalTop` [generators/chipyard/src/main/scala/DigitalTop.scala:16-42]() and `ChipTop`. Traits mixed into `DigitalTop` (such as `CanHavePeripheryUART`, `HasChipyardPRCI`, and `CanHavePeripheryTLSerial`) conditionally instantiate bus attachments, peripheral devices, and clock/reset networks based entirely on the active configuration keys.

For more details on top-level hardware hierarchy, see [DigitalTop, ChipTop & Subsystem](#6.4). For binder-based IO and test harness mapping, see [IO & Harness Binders](#6.2). For clock distribution and reset management, see [Clock System](#6.3). For instructions on adding custom hardware blocks, cores, or memory subsystems, see [Customization Guides](#6.5).

Sources: [generators/chipyard/src/main/scala/DigitalTop.scala:16-42]()

---

# Page: Config Fragments

# Config Fragments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/Customization/Heterogeneous-SoCs.rst](docs/Customization/Heterogeneous-SoCs.rst)
- [generators/chipyard/src/main/scala/ChipTop.scala](generators/chipyard/src/main/scala/ChipTop.scala)
- [generators/chipyard/src/main/scala/DigitalTop.scala](generators/chipyard/src/main/scala/DigitalTop.scala)
- [generators/chipyard/src/main/scala/config/AbstractConfig.scala](generators/chipyard/src/main/scala/config/AbstractConfig.scala)
- [generators/chipyard/src/main/scala/config/BoomConfigs.scala](generators/chipyard/src/main/scala/config/BoomConfigs.scala)
- [generators/chipyard/src/main/scala/config/HeteroConfigs.scala](generators/chipyard/src/main/scala/config/HeteroConfigs.scala)
- [generators/chipyard/src/main/scala/config/MMIOAcceleratorConfigs.scala](generators/chipyard/src/main/scala/config/MMIOAcceleratorConfigs.scala)
- [generators/chipyard/src/main/scala/config/RocketConfigs.scala](generators/chipyard/src/main/scala/config/RocketConfigs.scala)
- [generators/chipyard/src/main/scala/config/TracegenConfigs.scala](generators/chipyard/src/main/scala/config/TracegenConfigs.scala)
- [generators/chipyard/src/main/scala/config/TutorialConfigs.scala](generators/chipyard/src/main/scala/config/TutorialConfigs.scala)
- [generators/chipyard/src/main/scala/config/fragments/ClockingFragments.scala](generators/chipyard/src/main/scala/config/fragments/ClockingFragments.scala)
- [generators/chipyard/src/main/scala/config/fragments/PeripheralFragments.scala](generators/chipyard/src/main/scala/config/fragments/PeripheralFragments.scala)
- [generators/chipyard/src/main/scala/config/fragments/RoCCFragments.scala](generators/chipyard/src/main/scala/config/fragments/RoCCFragments.scala)
- [generators/chipyard/src/main/scala/config/fragments/SubsystemFragments.scala](generators/chipyard/src/main/scala/config/fragments/SubsystemFragments.scala)
- [generators/chipyard/src/main/scala/config/fragments/TileFragments.scala](generators/chipyard/src/main/scala/config/fragments/TileFragments.scala)
- [generators/chipyard/src/main/scala/config/fragments/TracegenFragments.scala](generators/chipyard/src/main/scala/config/fragments/TracegenFragments.scala)
- [generators/chipyard/src/main/scala/example/GCD.scala](generators/chipyard/src/main/scala/example/GCD.scala)
- [project/build.properties](project/build.properties)
- [tests/fft.c](tests/fft.c)
- [tests/gcd.c](tests/gcd.c)

</details>



Config Fragments are modular, composable units of configuration built on top of the Chisel Design Environment (CDE) framework used in Chipyard. They encapsulate specific customizations applied to an SoC design, such as adding cores, memory hierarchies, peripherals, clock domains, and trace or debugging features.

For broader details on the configuration system, see [Configuration System](#6). For binder-specific configurations, see [IO & Harness Binders](#6.2).

## What are Config Fragments?

Config fragments are classes extending `org.chipsalliance.cde.config.Config` that modify the global `Parameters` map via partial functions `(site, here, up) => PartialFunction[Any, Any]`. They allow designers to:
1. Apply predefined settings to common components (e.g., `WithNHugeCores` in `generators/chipyard/src/main/scala/config/RocketConfigs.scala` [generators/chipyard/src/main/scala/config/RocketConfigs.scala:11-13]()).
2. Compose independent features (e.g., combining `WithUART` and `WithGPIO` from `PeripheralFragments.scala`).
3. Override specific parameters using the `up` delegation mechanism while inheriting base settings from `AbstractConfig` [generators/chipyard/src/main/scala/config/AbstractConfig.scala:13-117]().

```mermaid
graph TD
    Config["Config"] --> AbstractConfig["AbstractConfig"]
    AbstractConfig --> RocketConfig["RocketConfig"]
    AbstractConfig --> SmallBoomV3Config["SmallBoomV3Config"]
    RocketConfig --> MulticlockRocketConfig["MulticlockRocketConfig"]
    RocketConfig --> ScratchpadOnlyRocketConfig["ScratchpadOnlyRocketConfig"]
```
*Diagram: Natural Language Space to Code Entity Space mapping concrete config classes to `AbstractConfig` and `Config`.*

Sources: [generators/chipyard/src/main/scala/config/AbstractConfig.scala:13-117](), [generators/chipyard/src/main/scala/config/RocketConfigs.scala:11-49](), [generators/chipyard/src/main/scala/config/BoomConfigs.scala:10-13]()

## Config Fragment Structure and Categories

Chipyard organizes fragments into several categories:
- **Peripheral Fragments**: Configure memory-mapped I/O devices (UART, GPIO, SPI, I2C) via keys like `PeripheryUARTKey` or `PeripheryGPIOKey` defined in `generators/chipyard/src/main/scala/config/fragments/PeripheralFragments.scala` [generators/chipyard/src/main/scala/config/fragments/PeripheralFragments.scala:50-54]().
- **Core/Tile Fragments**: Configure processor cores such as Rocket, BOOM v3/v4, and Shuttle via `TilesLocated` hooks in `generators/chipyard/src/main/scala/config/fragments/TileFragments.scala` [generators/chipyard/src/main/scala/config/fragments/TileFragments.scala:52-62]().
- **Memory & Cache Fragments**: Modify L1/L2 caches, TLExtMem, scratchpads, and TLBs (e.g., `WithL2TLBs`, `WithRocketDCacheScratchpad`) [generators/chipyard/src/main/scala/config/fragments/TileFragments.scala:52-62](), [generators/chipyard/src/main/scala/config/fragments/TileFragments.scala:137-143]().

```mermaid
classDiagram
    class Config {
        +apply(site, here, up)
    }
    class WithGPIO {
        +address: BigInt
        +width: Int
    }
    class WithUART {
        +baudrate: BigInt
        +address: BigInt
    }
    class WithL2TLBs {
        +entries: Int
    }
    Config <|-- WithGPIO
    Config <|-- WithUART
    Config <|-- WithL2TLBs
```
*Diagram: Class inheritance hierarchy for sample peripheral and tile configuration fragments.*

Sources: [generators/chipyard/src/main/scala/config/fragments/PeripheralFragments.scala:50-54](), [generators/chipyard/src/main/scala/config/fragments/PeripheralFragments.scala:69-72](), [generators/chipyard/src/main/scala/config/fragments/TileFragments.scala:52-62]()

## Using and Composing Config Fragments

Configs are constructed by chaining fragments using the `++` operator. Because evaluation occurs from right-to-left (bottom-to-top when formatted as constructor arguments), later fragments can override settings defined earlier.

```scala
class CustomRocketConfig extends Config(
  new chipyard.config.WithGPIO(0x10010000, 8) ++
  new freechips.rocketchip.rocket.WithNHugeCores(1) ++
  new chipyard.config.AbstractConfig
)
```

```mermaid
graph LR
    AbstractConfig["AbstractConfig"] --> NHugeCores["WithNHugeCores"]
    NHugeCores --> WithGPIO["WithGPIO"]
    WithGPIO --> CustomRocketConfig["CustomRocketConfig"]
```
*Diagram: Composition flow from `AbstractConfig` through core and peripheral fragments into a target `CustomRocketConfig`.*

Sources: [generators/chipyard/src/main/scala/config/AbstractConfig.scala:13-37](), [generators/chipyard/src/main/scala/config/RocketConfigs.scala:11-13](), [generators/chipyard/src/main/scala/config/fragments/PeripheralFragments.scala:50-54]()

## Creating Custom Config Fragments

To create a custom fragment, define a subclass of `Config` that pattern-matches on configuration keys using `up(...)` to preserve existing parameter chains:

```scala
class WithMyCustomPeripheral extends Config((site, here, up) => {
  case PeripheryUARTKey => up(PeripheryUARTKey) ++ Seq(
    UARTParams(address = 0x10020000, nTxEntries = 16, nRxEntries = 16, initBaudRate = 115200)
  )
})
```

Best practices when authoring fragments:
1. Focus each fragment on a single cohesive subsystem or capability.
2. Use sensible parameter defaults.
3. Leverage the `up` reference to safely extend lists or copy case classes.
4. Prefix additive fragments with `With` and removal/disabling fragments with `WithNo` (e.g., `WithNoUART` [generators/chipyard/src/main/scala/config/fragments/PeripheralFragments.scala:59-61]()).

Sources: [generators/chipyard/src/main/scala/config/fragments/PeripheralFragments.scala:59-72]()

## Commonly Used Config Fragments Reference

| Fragment Class | Purpose | Source Reference |
|----------------|---------|------------------|
| `WithBootROM` | Adds a BootROM device with configurable address/size/hang vector | [generators/chipyard/src/main/scala/config/fragments/PeripheralFragments.scala:33-41]() |
| `WithGPIO` | Adds a memory-mapped GPIO controller | [generators/chipyard/src/main/scala/config/fragments/PeripheralFragments.scala:50-54]() |
| `WithUART` | Adds a SiFive-compatible UART peripheral | [generators/chipyard/src/main/scala/config/fragments/PeripheralFragments.scala:69-72]() |
| `WithSPIFlash` | Adds SPI Flash with XIP memory region | [generators/chipyard/src/main/scala/config/fragments/PeripheralFragments.scala:90-94]() |
| `WithL2TLBs` | Configures the number of L2 TLB entries across tiles | [generators/chipyard/src/main/scala/config/fragments/TileFragments.scala:52-62]() |
| `WithTraceIO` | Enables trace ports and core tracing logic | [generators/chipyard/src/main/scala/config/fragments/TileFragments.scala:64-76]() |

Sources: [generators/chipyard/src/main/scala/config/fragments/PeripheralFragments.scala:33-94](), [generators/chipyard/src/main/scala/config/fragments/TileFragments.scala:52-76]()

---

# Page: IO & Harness Binders

# IO & Harness Binders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Customization/IOBinders.rst](docs/Customization/IOBinders.rst)
- [fpga/src/main/scala/arty100t/Harness.scala](fpga/src/main/scala/arty100t/Harness.scala)
- [fpga/src/main/scala/vc707/HarnessBinders.scala](fpga/src/main/scala/vc707/HarnessBinders.scala)
- [fpga/src/main/scala/vc707/TestHarness.scala](fpga/src/main/scala/vc707/TestHarness.scala)
- [generators/chipyard/src/main/scala/config/ChipConfigs.scala](generators/chipyard/src/main/scala/config/ChipConfigs.scala)
- [generators/chipyard/src/main/scala/config/ChipletConfigs.scala](generators/chipyard/src/main/scala/config/ChipletConfigs.scala)
- [generators/chipyard/src/main/scala/config/PeripheralDeviceConfigs.scala](generators/chipyard/src/main/scala/config/PeripheralDeviceConfigs.scala)
- [generators/chipyard/src/main/scala/example/FlatTestHarness.scala](generators/chipyard/src/main/scala/example/FlatTestHarness.scala)
- [generators/chipyard/src/main/scala/harness/HarnessBinders.scala](generators/chipyard/src/main/scala/harness/HarnessBinders.scala)
- [generators/chipyard/src/main/scala/harness/HarnessClocks.scala](generators/chipyard/src/main/scala/harness/HarnessClocks.scala)
- [generators/chipyard/src/main/scala/harness/HasHarnessInstantiators.scala](generators/chipyard/src/main/scala/harness/HasHarnessInstantiators.scala)
- [generators/chipyard/src/main/scala/harness/MultiHarnessBinders.scala](generators/chipyard/src/main/scala/harness/MultiHarnessBinders.scala)
- [generators/chipyard/src/main/scala/harness/TestHarness.scala](generators/chipyard/src/main/scala/harness/TestHarness.scala)
- [generators/chipyard/src/main/scala/harness/package.scala](generators/chipyard/src/main/scala/harness/package.scala)
- [generators/chipyard/src/main/scala/iobinders/IOBinders.scala](generators/chipyard/src/main/scala/iobinders/IOBinders.scala)
- [generators/chipyard/src/main/scala/iobinders/Ports.scala](generators/chipyard/src/main/scala/iobinders/Ports.scala)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/ctc-test.c](tests/ctc-test.c)
- [tests/multi-ctc-test.c](tests/multi-ctc-test.c)

</details>



This document explains the IO Binder and Harness Binder systems in Chipyard. These systems provide an organized way to connect a chip design to both physical IO interfaces and test harness environments. For information about the configuration system, see [Config Fragments](#6.1), and for the clock system, see [Clock System](#6.3).

## Purpose and Overview

In Chipyard, IO Binders and Harness Binders serve distinct but complementary purposes:

- **IO Binders**: Connect internal signals of a design to IO cells or directly to pins at the chip boundary
- **Harness Binders**: Connect chip-level ports to simulator components or FPGA harness elements

Together, these systems provide a clean separation between on-chip and off-chip concerns, making designs more portable across different implementation targets.

```mermaid
graph TD
    subgraph "Chipyard Framework"
        ChipDesign["Chip Design"] --> IOBinders["IO Binders"]
        IOBinders --> Ports["Ports (Chip Boundary)"]
        Ports --> HarnessBinders["Harness Binders"]
        HarnessBinders --> TestHarness["Test Harness"]
    end
    
    style ChipDesign fill:#f6f6f6,stroke:#333
    style IOBinders fill:#f6f6f6,stroke:#333
    style Ports fill:#f6f6f6,stroke:#333
    style HarnessBinders fill:#f6f6f6,stroke:#333
    style TestHarness fill:#f6f6f6,stroke:#333
```

Sources: [generators/chipyard/src/main/scala/harness/HarnessBinders.scala:1-36](), [generators/chipyard/src/main/scala/iobinders/IOBinders.scala:65-110]()

## Key Concepts

### Ports

Ports represent connections that cross between the chip and the outside world. They are abstract representations of the interface between the chip and external devices, defined in `Port` traits and case classes.

```mermaid
classDiagram
    class Port~T~ {
        +getIO: () => T
        +io: T
    }
    
    Port <|-- UARTPort
    Port <|-- JTAGPort
    Port <|-- GPIOPort
    Port <|-- SerialTLPort
    Port <|-- AXI4MemPort
    Port <|-- BlockDevicePort
    Port <|-- DMIPort
    Port <|-- SPIFlashPort
    Port <|-- TLMemPort
    
    note for Port "Base class for all port types defined in iobinders/Ports.scala\nT is the concrete IO type"
```

Each port type encapsulates connection information specific to that interface (like clock frequency, port IDs, etc.).

Sources: [generators/chipyard/src/main/scala/iobinders/Ports.scala:23-120]()

### Binders

Binders are configuration fragments that provide functions for connecting ports to either IO cells (for IO binders) or simulator components (for harness binders).

```mermaid
graph LR
    subgraph "Binding System"
        Config["Config Fragment"] -->|adds| BinderFn["Binder Function"]
        BinderFn -->|matches on| TargetType["Target Type"]
        BinderFn -->|produces| Connection["Connection Logic"]
    end
    
    style Config fill:#f6f6f6,stroke:#333
    style BinderFn fill:#f6f6f6,stroke:#333
    style TargetType fill:#f6f6f6,stroke:#333
    style Connection fill:#f6f6f6,stroke:#333
```

Sources: [generators/chipyard/src/main/scala/iobinders/IOBinders.scala:127-157](), [generators/chipyard/src/main/scala/harness/HarnessBinders.scala:38-42]()

### IOCells

IOCells represent the physical cells that interface between the internal logic and external pins. They handle electrical characteristics like voltage levels, pullups/pulldowns, etc.

```mermaid
graph LR
    subgraph "IO Path"
        Internal["Internal Signal"] --> IOCell["IO Cell"]
        IOCell --> Pad["Pad/Pin"]
    end
    
    style Internal fill:#f6f6f6,stroke:#333
    style IOCell fill:#f6f6f6,stroke:#333
    style Pad fill:#f6f6f6,stroke:#333
```

Sources: [generators/chipyard/src/main/scala/iobinders/IOBinders.scala:84-91]()

## IO Binders in Depth

IO Binders provide a mechanism to connect internal signals of a design to IO cells or directly to pins at the chip boundary via the `HasIOBinders` trait.

### Architecture of IO Binders

```mermaid
graph TD
    subgraph "IO Binder System"
        IOBindersKey["IOBinders Field"] -->|contains| BinderMap["Map: String -> Seq[IOBinderFunction]"]
        BinderMap -->|applied by| HasIOBinders["HasIOBinders Trait"]
        HasIOBinders -->|generates| IOCells["IO Cells"]
        HasIOBinders -->|generates| ChipPorts["Chip Ports"]
    end
    
    style IOBindersKey fill:#f6f6f6,stroke:#333
    style BinderMap fill:#f6f6f6,stroke:#333
    style HasIOBinders fill:#f6f6f6,stroke:#333
    style IOCells fill:#f6f6f6,stroke:#333
    style ChipPorts fill:#f6f6f6,stroke:#333
```

Sources: [generators/chipyard/src/main/scala/iobinders/IOBinders.scala:65-110]()

### IO Binder Classes

There are several variants of IO Binder classes for different use cases:

| Class | Purpose |
|-------|---------|
| `ConcreteIOBinder` | Binds concrete module implementations to ports |
| `LazyIOBinder` | Binds lazy modules during elaboration |
| `IOBinder` | Base configuration modifier class modifying `IOBinders` field |

Sources: [generators/chipyard/src/main/scala/iobinders/IOBinders.scala:127-157]()

## Harness Binders in Depth

Harness Binders connect chip-level ports to simulator components or FPGA harness elements using `HarnessBinder` config objects and `ApplyHarnessBinders`.

### Architecture of Harness Binders

```mermaid
graph TD
    subgraph "Harness Binder System"
        HarnessBindersKey["HarnessBinders Field"] -->|contains| BinderFn["HarnessBinderFunction"]
        ApplyHarnessBinders["ApplyHarnessBinders"] -->|applies| BinderFn
        BinderFn -->|matches| PortTypes["Port Types"]
        BinderFn -->|connects to| TestHarness["Test Harness Components"]
    end
    
    style HarnessBindersKey fill:#f6f6f6,stroke:#333
    style BinderFn fill:#f6f6f6,stroke:#333
    style ApplyHarnessBinders fill:#f6f6f6,stroke:#333
    style PortTypes fill:#f6f6f6,stroke:#333
    style TestHarness fill:#f6f6f6,stroke:#333
```

Sources: [generators/chipyard/src/main/scala/harness/HarnessBinders.scala:30-42]()

### Common Harness Binder Implementations

Chipyard provides many pre-defined Harness Binders for common interfaces in `HarnessBinders.scala`:

| Harness Binder | Purpose |
|----------------|---------|
| `WithUARTAdapter` | Connects UART ports to a simulator `UARTAdapter` |
| `WithSimSPIFlashModel` | Connects SPI flash ports to a simulator SPI model |
| `WithSimBlockDevice` | Connects block device ports to `SimBlockDevice` |
| `WithSimAXIMem` | Connects AXI memory ports to `SimAXIMem` |
| `WithBlackBoxSimMem` | Connects memory ports to `SimDRAM` |
| `WithLoopbackNIC` | Connects network interfaces via `NicLoopback` |

Example of a UART Harness Binder:

```mermaid
graph LR
    UARTPort["UARTPort"] -->|bound by| UARTAdapter["WithUARTAdapter"]
    UARTAdapter -->|instantiates| UARTSim["UARTAdapter.connect()"]
    UARTSim -->|provides| Terminal["Terminal I/O in Simulation"]
```

Sources: [generators/chipyard/src/main/scala/harness/HarnessBinders.scala:59-66]()

## FlatTestHarness

In addition to the standard binder-based `TestHarness`, Chipyard includes `FlatTestHarness` (`generators/chipyard/src/main/scala/example/FlatTestHarness.scala`), which bypasses the dynamic IOBinder/HarnessBinder reflection system and hardcodes direct connections for a specific top-level wrapper (`FlatChipTop`).

```mermaid
graph TD
    subgraph "FlatTestHarness"
        FlatChipTop["FlatChipTop"] -->|direct pads| ClockPad["clock_pad"]
        FlatChipTop -->|direct pads| ResetPad["reset_pad"]
        FlatChipTop -->|direct pads| SerialPad["serial_tl_pad"]
        SerialPad --> SerialRAM["SerialRAM"]
        FlatChipTop -->|direct pads| JtagPad["jtag_pad"] --> SimJTAG["SimJTAG"]
        FlatChipTop -->|direct pads| UARTPad["uart_pad"] --> UARTAdapter["UARTAdapter"]
    end
    
    style FlatChipTop fill:#f6f6f6,stroke:#333
    style ClockPad fill:#f6f6f6,stroke:#333
    style ResetPad fill:#f6f6f6,stroke:#333
    style SerialPad fill:#f6f6f6,stroke:#333
    style SerialRAM fill:#f6f6f6,stroke:#333
    style JtagPad fill:#f6f6f6,stroke:#333
    style SimJTAG fill:#f6f6f6,stroke:#333
    style UARTPad fill:#f6f6f6,stroke:#333
    style UARTAdapter fill:#f6f6f6,stroke:#333
```

Sources: [generators/chipyard/src/main/scala/example/FlatTestHarness.scala:22-84]()

## Advanced Topics

### Multi-Chip and Chiplet Binders

For multi-chip and chiplet simulations, Chipyard utilizes `MultiHarnessBinder` and `ApplyMultiHarnessBinders` located in `MultiHarnessBinders.scala`. These binders cross-connect ports between separate `LazyModule` chip instances (e.g., connecting `SerialTLPort` or `CTCPort`).

```mermaid
graph TD
    MultiHarnessBindersKey["MultiHarnessBinders Field"] -->|contains| BinderFns["MultiHarnessBinderFunction"]
    ApplyMultiHarnessBinders["ApplyMultiHarnessBinders"] -->|applies| BinderFns
    BinderFns -->|connects| Chip0Ports["Chip 0 Ports"]
    BinderFns -->|connects| Chip1Ports["Chip 1 Ports"]
    Chip0Ports -->|communicate with| Chip1Ports
```

A primary example is `WithMultiChipSerialTL`, which hooks up source-synchronous or decoupled phit interfaces between two chip instances:

```mermaid
graph LR
    WithMultiChipSerialTL["WithMultiChipSerialTL"] -->|connects| Chip0SerialTL["Chip0 SerialTL Port"]
    WithMultiChipSerialTL -->|connects| Chip1SerialTL["Chip1 SerialTL Port"]
    Chip0SerialTL <-->|bi-directional communication| Chip1SerialTL
```

Sources: [generators/chipyard/src/main/scala/harness/MultiHarnessBinders.scala:20-81]()

### FPGA Harness Integration

For FPGA boards such as Arty100T and VC707, board-specific test harnesses (`Arty100THarness`, `VC707FPGATestHarness`) instantiate shell overlays and assign clock/reset and IO channels before instantiating the chip tops.

Example for Arty100T harness instantiation:

```mermaid
graph LR
    subgraph "FPGA Harness Flow"
        Arty100THarness["Arty100THarness"] -->|places| ClockOverlay["ClockInputOverlay"]
        ClockOverlay -->|drives| PLL["harnessSysPLLNode"]
        PLL -->|drives| DutClock["dutClock"]
        DutClock -->|instantiates| ChipTops["instantiateChipTops()"]
    end
    
    style Arty100THarness fill:#f6f6f6,stroke:#333
    style ClockOverlay fill:#f6f6f6,stroke:#333
    style PLL fill:#f6f6f6,stroke:#333
    style DutClock fill:#f6f6f6,stroke:#333
    style ChipTops fill:#f6f6f6,stroke:#333
```

Sources: [fpga/src/main/scala/arty100t/Harness.scala:21-91](), [fpga/src/main/scala/vc707/TestHarness.scala:23-126]()

## Usage Examples

### Configuring a Multi-Chip Simulation

```mermaid
graph TD
    TetheredChipLikeRocketConfig["TetheredChipLikeRocketConfig"] -->|includes| Harness["WithAbsoluteFreqHarnessClockInstantiator"]
    TetheredChipLikeRocketConfig -->|includes| MultiChipSerialTL["WithMultiChipSerialTL(0,1)"]
    TetheredChipLikeRocketConfig -->|includes| Chip0["WithMultiChip(0, ChipLikeRocketConfig)"]
    TetheredChipLikeRocketConfig -->|includes| Chip1["WithMultiChip(1, ChipBringupHostConfig)"]
```

Sources: [generators/chipyard/src/main/scala/config/ChipConfigs.scala:110-116]()

### Creating a Custom Harness Binder

To create a custom harness binder, extend `HarnessBinder` and match on the specific port type:

```scala
class WithCustomHarnessBinder extends HarnessBinder({
  case (th: HasHarnessInstantiators, port: UARTPort, chipId: Int) => {
    // Custom connection logic here
  }
})
```

Sources: [generators/chipyard/src/main/scala/harness/HarnessBinders.scala:38-42]()

Sources: [generators/chipyard/src/main/scala/harness/HarnessBinders.scala](), [generators/chipyard/src/main/scala/iobinders/IOBinders.scala](), [generators/chipyard/src/main/scala/harness/MultiHarnessBinders.scala](), [generators/chipyard/src/main/scala/iobinders/Ports.scala](), [generators/chipyard/src/main/scala/example/FlatTestHarness.scala](), [generators/chipyard/src/main/scala/harness/HasHarnessInstantiators.scala]()

---

# Page: Clock System

# Clock System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Advanced-Concepts/Harness-Clocks.rst](docs/Advanced-Concepts/Harness-Clocks.rst)
- [generators/chipyard/src/main/resources/vsrc/ClockDividerN.sv](generators/chipyard/src/main/resources/vsrc/ClockDividerN.sv)
- [generators/chipyard/src/main/scala/clocking/ClockBinders.scala](generators/chipyard/src/main/scala/clocking/ClockBinders.scala)
- [generators/chipyard/src/main/scala/clocking/ClockDividerN.scala](generators/chipyard/src/main/scala/clocking/ClockDividerN.scala)
- [generators/chipyard/src/main/scala/clocking/ClockGroupCombiner.scala](generators/chipyard/src/main/scala/clocking/ClockGroupCombiner.scala)
- [generators/chipyard/src/main/scala/clocking/DividerOnlyClockGenerator.scala](generators/chipyard/src/main/scala/clocking/DividerOnlyClockGenerator.scala)
- [generators/chipyard/src/main/scala/clocking/FakePLL.scala](generators/chipyard/src/main/scala/clocking/FakePLL.scala)
- [generators/chipyard/src/main/scala/clocking/HasChipyardPRCI.scala](generators/chipyard/src/main/scala/clocking/HasChipyardPRCI.scala)
- [generators/chipyard/src/main/scala/clocking/TLClockDivider.scala](generators/chipyard/src/main/scala/clocking/TLClockDivider.scala)
- [generators/chipyard/src/main/scala/clocking/TLClockSelector.scala](generators/chipyard/src/main/scala/clocking/TLClockSelector.scala)
- [generators/chipyard/src/main/scala/clocking/TileClockGater.scala](generators/chipyard/src/main/scala/clocking/TileClockGater.scala)
- [generators/chipyard/src/main/scala/clocking/TileResetSetter.scala](generators/chipyard/src/main/scala/clocking/TileResetSetter.scala)
- [generators/chipyard/src/main/scala/example/FlatChipTop.scala](generators/chipyard/src/main/scala/example/FlatChipTop.scala)
- [generators/chipyard/src/test/scala/clocking/SimplePllConfigurationSpec.scala](generators/chipyard/src/test/scala/clocking/SimplePllConfigurationSpec.scala)

</details>



The Clock System in Chipyard provides the infrastructure for generating, configuring, gating, dividing, resetting, and distributing clocks throughout an SoC design. This document covers how clock domains are specified, configured, and generated using `ClockBinders`, `HasChipyardPRCI`, TileLink-memory-mapped dividers, selectors, gaters, reset setters, and clock taps.

For information about IO and harness binding, see [IO & Harness Binders](#6.2).

## Clock System Architecture & `HasChipyardPRCI`

The core integration trait for Chipyard's PRCI (Power, Reset, Clock, Interrupt) infrastructure is `HasChipyardPRCI` [generators/chipyard/src/main/scala/clocking/HasChipyardPRCI.scala:33](). It connects the subsystem's diplomatic clock domains to the top-level clock aggregation nodes, configures a control bus (`prci_ctrl_bus`) coupled to a TileLink bus wrapper, and inserts optional hardware blocks like `TileClockGater` and `TileResetSetter`.

```mermaid
graph TD
    subgraph "HasChipyardPRCI Architecture"
        subsystem["BaseSubsystem"] --> allClocks["allClockGroupsNode"]
        allClocks --> prefixer["ClockGroupNamePrefixer"]
        prefixer --> aggregator["ClockGroupAggregator"]
        aggregator --> freqSpec["ClockGroupFrequencySpecifier"]
        freqSpec --> combiner["ClockGroupCombiner"]
        combiner --> asyncCoercer["ClockGroupAsyncResetCoercer"]
        asyncCoercer --> resetSync["ClockGroupResetSynchronizer / FakeResetSynchronizer"]
        resetSync --> resetSetter["Option[TileResetSetter]"]
        resetSetter --> clockGater["Option[TileClockGater]"]
        clockGater --> chiptopNode["chiptopClockGroupsNode"]
    end

    subgraph "Control Bus Domain"
        tlbus["TLBusWrapper (CBUS)"] --> xbar["prci_ctrl_bus (TLXbar)"]
        xbar --> gaterReg["TileClockGater (0x00000)"]
        xbar --> resetReg["TileResetSetter (0x10000)"]
        xbar --> divReg["TLClockDivider (0x20000)"]
        xbar --> selReg["TLClockSelector (0x30000)"]
        xbar --> pllReg["FakePLLCtrl (0x40000)"]
    end

    Sources: [generators/chipyard/src/main/scala/clocking/HasChipyardPRCI.scala:33-116]()
```

`ChipyardPRCIControlParams` defines control parameters such as `slaveWhere`, `baseAddress`, `enableTileClockGating`, `enableTileResetSetting`, and `enableResetSynchronizers` [generators/chipyard/src/main/scala/clocking/HasChipyardPRCI.scala:20-26]().

Sources: [generators/chipyard/src/main/scala/clocking/HasChipyardPRCI.scala:1-116]()

## Clock Binders (`ClockBinders.scala`)

`ClockBinders` map the top-level `chiptopClockGroupsNode` to physical pins, external test harness clocks, or PLL modules using `OverrideLazyIOBinder`. Several standard clock binders are available:

- `WithPLLSelectorDividerClockGenerator`: Integrates a `FakePLL`, a `TLClockDivider`, a `TLClockSelector`, and a `FakePLLCtrl` into the PRCI control domain. It binds external clock and reset wires via IO cells [generators/chipyard/src/main/scala/clocking/ClockBinders.scala:20-74]().
- `WithPassthroughClockGenerator`: Passes all individual diplomatic clock groups through to the `TestHarness` as independent clock ports [generators/chipyard/src/main/scala/clocking/ClockBinders.scala:77-103]().
- `WithSingleClockBroadcastClockGenerator`: Broadcasts a single top-level clock input to all internal clock domains, ignoring requested individual frequencies [generators/chipyard/src/main/scala/clocking/ClockBinders.scala:105-129]().
- `WithMultiIOCellsClockGenerator`: Generates multi-IO cell structures for independent clock/reset ports [generators/chipyard/src/main/scala/clocking/ClockBinders.scala:131-148]().

```mermaid
graph LR
    subgraph "ClockBinders"
        pllBinder["WithPLLSelectorDividerClockGenerator"]
        passBinder["WithPassthroughClockGenerator"]
        singleBinder["WithSingleClockBroadcastClockGenerator"]
        multiBinder["WithMultiIOCellsClockGenerator"]
    end
    
    chiptopNode["chiptopClockGroupsNode"] --> pllBinder
    chiptopNode --> passBinder
    chiptopNode --> singleBinder
    chiptopNode --> multiBinder
```

Sources: [generators/chipyard/src/main/scala/clocking/ClockBinders.scala:1-148]()

## TLClockDivider & TLClockSelector

Memory-mapped control blocks allow runtime configuration of clock division and domain muxing over TileLink.

### `TLClockDivider`
Defined at base address `+ 0x20000` (relative to `prciParams.baseAddress`), `TLClockDivider` instantiates a `TLRegisterNode` and maps an array of `AsyncResetRegVec` dividers controlling `ClockDivideOrPass` instances for each clock domain [generators/chipyard/src/main/scala/clocking/TLClockDivider.scala:21-86]().

### `TLClockSelector`
Defined at base address `+ 0x30000`, `TLClockSelector` provides a memory-mapped clock mux (`ClockMutexMux`) for each downstream clock domain, enabling dynamic switching between multiple clock sources (e.g., a slow off-chip clock and a fast PLL clock) [generators/chipyard/src/main/scala/clocking/TLClockSelector.scala:27-79]().

```mermaid
graph TD
    subgraph "TL-UL Control Bus"
        tlNode["TLRegisterNode"] --> divRegs["Divider Registers (base + 0x20000)"]
        tlNode --> selRegs["Selector Registers (base + 0x30000)"]
    end
    
    subgraph "Clock Graph Transformation"
        divIn["Clock Source In"] --> divBlock["ClockDivideOrPass / TLClockDivider"]
        divBlock --> selBlock["ClockMutexMux / TLClockSelector"]
        selBlock --> sinkDomains["Synchronized Sink Clock Domains"]
    end
```

Sources: [generators/chipyard/src/main/scala/clocking/TLClockDivider.scala:1-86](), [generators/chipyard/src/main/scala/clocking/TLClockSelector.scala:1-79]()

## Tile Clock Gaters and Reset Setters

### `TileClockGater`
Located at base address `+ 0x00000`, `TileClockGater` inspects sink names and inserts a `ClockGate` cell on any domain containing "tile", driven by a memory-mapped read-write register [generators/chipyard/src/main/scala/clocking/TileClockGater.scala:22-47]().

### `TileResetSetter`
Located at base address `+ 0x10000`, `TileResetSetter` provides memory-mapped individual reset control for each core tile. It asserts asynchronous resets derived from the register state combined with upstream system resets [generators/chipyard/src/main/scala/clocking/TileResetSetter.scala:20-64]().

```mermaid
graph TD
    subgraph "Tile-Level PRCI Controls"
        gater["TileClockGater (+0x00000)"] -->|Clock Gate| tileClock["Tile Clock Domain"]
        setter["TileResetSetter (+0x10000)"] -->|Async Reset Override| tileReset["Tile Reset Domain"]
    end
```

Sources: [generators/chipyard/src/main/scala/clocking/TileClockGater.scala:1-47](), [generators/chipyard/src/main/scala/clocking/TileResetSetter.scala:1-64]()

## Reference Frequency Calculation & PLL Configuration

The clock system calculates optimal reference frequencies using `FrequencyUtils` and `SimplePllConfiguration` in `DividerOnlyClockGenerator.scala` [generators/chipyard/src/main/scala/clocking/DividerOnlyClockGenerator.scala:1-93]().

```mermaid
flowchart TD
    start["requestedOutputs (Seq[ClockParameters])"] --> findMax["Find fastest frequency"]
    findMax --> cand["Generate candidate reference frequencies (multiples of fastest)"]
    cand --> err["Compute squaredError() RMS across all requested sinks"]
    err --> select["Select smallest viable reference frequency"]
    select --> pllConfig["SimplePllConfiguration (referenceFreqMHz & sinkDividerMap)"]
```

Sources: [generators/chipyard/src/main/scala/clocking/DividerOnlyClockGenerator.scala:1-93](), [generators/chipyard/src/test/scala/clocking/SimplePllConfigurationSpec.scala:1-29]()

Sources: [generators/chipyard/src/main/scala/clocking/DividerOnlyClockGenerator.scala:1-93](), [generators/chipyard/src/test/scala/clocking/SimplePllConfigurationSpec.scala:1-29]()

---

# Page: DigitalTop, ChipTop & Subsystem

# DigitalTop, ChipTop & Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generators/chipyard/src/main/scala/ConfigFinder.scala](generators/chipyard/src/main/scala/ConfigFinder.scala)
- [generators/chipyard/src/main/scala/DigitalTop.scala](generators/chipyard/src/main/scala/DigitalTop.scala)
- [generators/chipyard/src/main/scala/Subsystem.scala](generators/chipyard/src/main/scala/Subsystem.scala)
- [generators/chipyard/src/main/scala/System.scala](generators/chipyard/src/main/scala/System.scala)
- [generators/chipyard/src/main/scala/TestSuites.scala](generators/chipyard/src/main/scala/TestSuites.scala)
- [generators/chipyard/src/main/scala/config/AbstractConfig.scala](generators/chipyard/src/main/scala/config/AbstractConfig.scala)
- [generators/chipyard/src/main/scala/config/RocketConfigs.scala](generators/chipyard/src/main/scala/config/RocketConfigs.scala)
- [generators/chipyard/src/main/scala/example/CustomChipTop.scala](generators/chipyard/src/main/scala/example/CustomChipTop.scala)
- [generators/tracegen/src/main/scala/Configs.scala](generators/tracegen/src/main/scala/Configs.scala)
- [generators/tracegen/src/main/scala/System.scala](generators/tracegen/src/main/scala/System.scala)

</details>



This page documents the top-level hardware hierarchy in Chipyard, detailing the composition of `DigitalTop`, `ChipTop`, subsystem traits (`ChipyardSubsystem`, `ChipyardSystem`), configuration discovery via `ConfigFinder`, customization mechanisms (`CustomChipTop`), and test suite generation (`TestSuites`).

---

## 1. Top-Level Hierarchy Overview (`ChipTop` and `DigitalTop`)

The Chipyard hardware architecture separates the digital logic of the System-on-Chip (SoC) from the package-level pad frame and I/O cell instantiation. 

- **`DigitalTop`**: Defined in [generators/chipyard/src/main/scala/DigitalTop.scala](generators/chipyard/src/main/scala/DigitalTop.scala), `DigitalTop` is a `LazyModule` that extends `ChipyardSystem` and mixes in a large set of peripheral traits (such as SiFive blocks, TileLink serial interfaces, boot pins, and PRCI clock/reset controllers). Its companion module implementation class is `DigitalTopModule`, which inherits from `ChipyardSystemModule` [generators/chipyard/src/main/scala/DigitalTop.scala:16-45]().
- **`ChipTop`**: The top-level wrapper that instantiates `DigitalTop` (or any custom SoC instantiation via `BuildTop`) and wraps its digital I/O bundles with physical I/O cells (`IOCell`) determined by the active `IOBinder` definitions in the configuration [generators/chipyard/src/main/scala/config/AbstractConfig.scala:9-68]().

```mermaid
graph TD
    subgraph TestHarness["Test Harness (TestHarness.scala)"]
        HarnessBinders["HarnessBinders (SimDRAM, SimJTAG, UARTAdapter)"]
    end

    subgraph ChipPackage["Chip Package Level"]
        ChipTop["ChipTop (BuildTop)"]
        IOCells["IOCell Map / IOCellKey"]
    end

    subgraph CoreSoC["Digital Core Logic"]
        DigitalTop["DigitalTop (DigitalTop.scala)"]
        ChipyardSystem["ChipyardSystem (System.scala)"]
        ChipyardSubsystem["ChipyardSubsystem (Subsystem.scala)"]
        Tiles["Cores (Rocket / BOOM) & Buses (SBUS, MBUS, CBUS, PBUS)"]
    end

    HarnessBinders -->|"drives pins"| ChipTop
    ChipTop -->|"wraps with IOCells"| IOCells
    IOCells -->|"digital IO bundle"| DigitalTop
    DigitalTop --> ChipyardSystem
    ChipyardSystem --> ChipyardSubsystem
    ChipyardSubsystem --> Tiles
```
*Figure 1: Hardware hierarchy bridge from test harness through `ChipTop` to `DigitalTop` and inner subsystem elements.*

**Sources:**
- [generators/chipyard/src/main/scala/DigitalTop.scala](generators/chipyard/src/main/scala/DigitalTop.scala)
- [generators/chipyard/src/main/scala/config/AbstractConfig.scala](generators/chipyard/src/main/scala/config/AbstractConfig.scala)

---

## 2. System and Subsystem Traits (`ChipyardSubsystem` & `ChipyardSystem`)

Chipyard's subsystem architecture is built on top of Rocket Chip's `BaseSubsystem`, adding standard infrastructural traits for multi-core, boot ROM, interrupt handling, and clock/reset generation.

### `ChipyardSubsystem`
Defined in [generators/chipyard/src/main/scala/Subsystem.scala](generators/chipyard/src/main/scala/Subsystem.scala), `ChipyardSubsystem` mixes in:
- `InstantiatesHierarchicalElements`, `HasHierarchicalElements`: Supports hierarchical multi-tile and cluster instantiations.
- `CanHavePeripheryCLINT` and `CanHavePeripheryPLIC`: Core local interrupters and platform-level interrupt controllers [generators/chipyard/src/main/scala/Subsystem.scala:73-74]().
- `CanHaveHTIF` and `CanHaveChosenInDTS`: Host-Target InterFace binding and Device Tree Generator (DTS) serial/chosen node configurations [generators/chipyard/src/main/scala/Subsystem.scala:25-67]().

### `ChipyardSystem`
Defined in [generators/chipyard/src/main/scala/System.scala](generators/chipyard/src/main/scala/System.scala), `ChipyardSystem` extends `ChipyardSubsystem` and provides standard boot media and memory ports:
- `BootROM` and `MaskROM` attached to the Control Bus (`CBUS`) [generators/chipyard/src/main/scala/System.scala:32-33]().
- `CanHaveMasterTLMemPort`: Allows exporting a TileLink (TL) memory port alongside or instead of standard AXI4 memory ports [generators/chipyard/src/main/scala/System.scala:54-93]().

```mermaid
graph TD
    BaseSubsystem["BaseSubsystem (Rocket Chip)"] --> ChipyardSubsystem["ChipyardSubsystem (Subsystem.scala)"]
    
    subgraph SubsystemMixins["ChipyardSubsystem Traits"]
        ClintPlic["CanHavePeripheryCLINT / PLIC"]
        HTIF["CanHaveHTIF"]
        DTS["CanHaveChosenInDTS"]
        Hierarchical["InstantiatesHierarchicalElements"]
    end
    
    ChipyardSubsystem --> ChipyardSystem["ChipyardSystem (System.scala)"]
    
    subgraph SystemMixins["ChipyardSystem Traits"]
        ExtMem["CanHaveMasterAXI4MemPort / CanHaveMasterTLMemPort"]
        RomAttach["BootROM / MaskROM (CBUS)"]
        Interrupts["HasAsyncExtInterrupts"]
    end

    ChipyardSystem --> DigitalTop["DigitalTop (DigitalTop.scala)"]
```
*Fixture 2: Inheritance and trait mixin hierarchy from Rocket Chip's `BaseSubsystem` up to Chipyard's `DigitalTop`.*

**Sources:**
- [generators/chipyard/src/main/scala/Subsystem.scala](generators/chipyard/src/main/scala/Subsystem.scala)
- [generators/chipyard/src/main/scala/System.scala](generators/chipyard/src/main/scala/System.scala)

---

## 3. Configuration Discovery (`ConfigFinder`)

To simplify selecting configurations from the command-line build system (`make CONFIG=...`), Chipyard uses reflection utilities located in [generators/chipyard/src/main/scala/ConfigFinder.scala](generators/chipyard/src/main/scala/ConfigFinder.scala).

- **`ConfigFinder`**: Scans the classpath using the `Reflections` library for all subclasses of `org.chipsalliance.cde.config.Config` and prints them [generators/chipyard/src/main/scala/ConfigFinder.scala:10-19]().
- **`ChipyardConfigFinder`**: Filters discovered classes to isolate valid top-level Chipyard configurations. It retains classes starting with `chipyard.` (excluding `chipyard.example`, `chipyard.harness`, `chipyard.iobinders`, and `chipyard.config`) whose names end with `Config` [generators/chipyard/src/main/scala/ConfigFinder.scala:25-44]().

**Sources:**
- [generators/chipyard/src/main/scala/ConfigFinder.scala](generators/chipyard/src/main/scala/ConfigFinder.scala)

---

## 4. Custom, Flat, and Empty Chip Tops (`CustomChipTop`)

By default, `ChipTop` is instantiated via the `BuildTop` configuration key. Users can substitute custom top-level wrappers to inject non-standard I/O cells, custom bonding pads, or broken-out peripheral signals.

An example of custom top-level integration is provided in [generators/chipyard/src/main/scala/example/CustomChipTop.scala](generators/chipyard/src/main/scala/example/CustomChipTop.scala):
- **`CustomChipTop`**: Extends `ChipTop` with `desiredName = "ChipTop"` so that top-level Verilog module naming remains consistent for simulation flows without altering Makefile `TOP` variables [generators/chipyard/src/main/scala/example/CustomChipTop.scala:35-38]().
- **`WithCustomChipTop`**: A CDE configuration fragment that overrides `BuildTop` to return `new CustomChipTop()(p)` [generators/chipyard/src/main/scala/example/CustomChipTop.scala:65-67]().
- **`WithCustomIOCells`**: Configures custom `IOCellTypeParams` defining specialized digital input, output, and analog cells [generators/chipyard/src/main/scala/example/CustomChipTop.scala:28-63]().

**Sources:**
- [generators/chipyard/src/main/scala/example/CustomChipTop.scala](generators/chipyard/src/main/scala/example/CustomChipTop.scala)

---

## 5. Test Suites and Regression (`TestSuites`)

Test generation for RTL simulation and formal verification is managed by `TestSuiteHelper` and `RegressionTestSuites` in [generators/chipyard/src/main/scala/TestSuites.scala](generators/chipyard/src/main/scala/TestSuites.scala).

- **`RegressionTestSuites`**: Defines collections of fixed RV32 and RV64 architectural regression test names (e.g., `rv64ud-v-fcvt`, `rv64mi-p-breakpoint`) [generators/chipyard/src/main/scala/TestSuites.scala:13-50]().
- **`TestSuiteHelper`**: Inspects instantiated tile parameters (`TileParams`), core configurations, and extensions (FPU, atomics, vector extensions, compression) to assemble appropriate ISA test suites and microarchitectural benchmarks [generators/chipyard/src/main/scala/TestSuites.scala:55-108]().
- **`TestSuitesKey`**: A CDE configuration field that invokes `TestSuiteHelper` during elaboration to emit test compilation targets for the build flow [generators/chipyard/src/main/scala/TestSuites.scala:114-118]().

**Sources:**
- [generators/chipyard/src/main/scala/TestSuites.scala](generators/chipyard/src/main/scala/TestSuites.scala)

---

# Page: Customization Guides

# Customization Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Advanced-Concepts/Debugging-RTL.rst](docs/Advanced-Concepts/Debugging-RTL.rst)
- [docs/Chipyard-Basics/Configs-Parameters-Mixins.rst](docs/Chipyard-Basics/Configs-Parameters-Mixins.rst)
- [docs/Customization/Boot-Process.rst](docs/Customization/Boot-Process.rst)
- [docs/Customization/Custom-Chisel.rst](docs/Customization/Custom-Chisel.rst)
- [docs/Customization/Custom-Core.rst](docs/Customization/Custom-Core.rst)
- [docs/Customization/DMA-Devices.rst](docs/Customization/DMA-Devices.rst)
- [docs/Customization/Incorporating-HLS.rst](docs/Customization/Incorporating-HLS.rst)
- [docs/Customization/Incorporating-Verilog-Blocks.rst](docs/Customization/Incorporating-Verilog-Blocks.rst)
- [docs/Customization/Keys-Traits-Configs.rst](docs/Customization/Keys-Traits-Configs.rst)
- [docs/Customization/MMIO-Peripherals.rst](docs/Customization/MMIO-Peripherals.rst)
- [docs/Customization/Memory-Hierarchy.rst](docs/Customization/Memory-Hierarchy.rst)
- [docs/Customization/RoCC-Accelerators.rst](docs/Customization/RoCC-Accelerators.rst)
- [docs/Customization/index.rst](docs/Customization/index.rst)
- [docs/Generators/Gemmini.rst](docs/Generators/Gemmini.rst)
- [docs/Prototyping/Arty.rst](docs/Prototyping/Arty.rst)
- [docs/Prototyping/NexysVideo.rst](docs/Prototyping/NexysVideo.rst)
- [docs/TileLink-Diplomacy-Reference/Diplomacy-Connectors.rst](docs/TileLink-Diplomacy-Reference/Diplomacy-Connectors.rst)
- [docs/TileLink-Diplomacy-Reference/EdgeFunctions.rst](docs/TileLink-Diplomacy-Reference/EdgeFunctions.rst)
- [docs/TileLink-Diplomacy-Reference/NodeTypes.rst](docs/TileLink-Diplomacy-Reference/NodeTypes.rst)
- [docs/TileLink-Diplomacy-Reference/Register-Node.rst](docs/TileLink-Diplomacy-Reference/Register-Node.rst)
- [docs/TileLink-Diplomacy-Reference/Widgets.rst](docs/TileLink-Diplomacy-Reference/Widgets.rst)
- [docs/TileLink-Diplomacy-Reference/index.rst](docs/TileLink-Diplomacy-Reference/index.rst)
- [generators/chipyard/src/main/scala/example/TutorialTile.scala](generators/chipyard/src/main/scala/example/TutorialTile.scala)

</details>



## Purpose and Scope
This section covers the comprehensive set of guides required to customize a Chipyard-based System-on-Chip (SoC). It details how to integrate custom processor cores, build and attach memory-mapped I/O (MMIO), RoCC, and DMA peripherals, incorporate external Verilog blocks and high-level synthesis (HLS) modules, customize the memory hierarchy, and adapt the SoC boot process.

---

## 1. Adding Custom Cores
To integrate a custom RISC-V core into Chipyard, the core must interface with the Rocket Chip parameter and tile generation infrastructure. Chipyard instantiates a core for every `InstantiableTileParams` object found within the `TilesLocated(InSubsystem)` key `[docs/Customization/Custom-Core.rst:28-30]()`.

### Core Parameterization Classes
All custom cores require two primary parameter classes:
1. `CoreParams`: Contains processor-specific parameters (such as `bootFreqHz`, `useVM`, `useUser`, `fetchWidth`, `retireWidth`) `[docs/Customization/Custom-Core.rst:67-98]()`.
2. `InstantiableTileParams[TileType]`: Extends `TileParams` and defines the `instantiate()` function to construct the concrete tile `[docs/Customization/Custom-Core.rst:28-42]()`.

```scala
case class MyCoreParams(
  bootFreqHz: BigInt = BigInt(1700000000),
  rasEntries: Int = 4,
  btbEntries: Int = 16
) extends CoreParams {
  val xLen: Int = 32
  val useVM: Boolean = true
  val useUser: Boolean = true
  val useSupervisor: Boolean = false
  val useDebug: Boolean = true
  val useAtomics: Boolean = true
  val useAtomicsOnlyForIO: Boolean = false
  val useCompressed: Boolean = true
  val mulDiv: Option[MulDivParams] = Some(MulDivParams())
  val fpu: Option[FPUParams] = Some(FPUParams())
  val nLocalInterrupts: Int = 0
  val nPMPs: Int = 0
  val pmpGranularity: Int = 4
  val nBreakpoints: Int = 0
  val useBPWatch: Boolean = false
  val nPerfCounters: Int = 29
  val haveBasicCounters: Boolean = true
  val haveFSDirty: Boolean = false
  val misaWritable: Boolean = false
  val haveCFlush: Boolean = false
  val nL2TLBEntries: Int = 512
  val mtvecInit: Option[BigInt] = Some(BigInt(0))
  val mtvecWritable: Boolean = true
  val instBits: Int = if (useCompressed) 16 else 32
  val lrscCycles: Int = 80
  val decodeWidth: Int = 1
  val fetchWidth: Int = 1
  val retireWidth: Int = 2
}
```
*Sources: [docs/Customization/Custom-Core.rst:1-112](), [generators/chipyard/src/main/scala/example/TutorialTile.scala:22-72]()*

---

## 2. MMIO Peripherals and Accelerators
Peripherals that communicate via memory-mapped I/O (MMIO) use TileLink or AXI4 protocols. They are encapsulated inside a `LazyModule` that exposes a `TLRegisterNode` for register-mapping `[docs/Customization/MMIO-Peripherals.rst:6-8]`.

### Register Mapping with `RegField`
The `RegField` API provides polymorphic `r` and `w` methods to tie hardware handshaking interfaces or wires to specific address offsets `[docs/Customization/MMIO-Peripherals.rst:30-38]()`:
* `RegField.r(width, status)`: Read-only register capturing a wire value.
* `RegField.w(width, signal)`: Write-only register asserting `valid` upon a write.

Diagram: Natural Language Space to Code Entity Space for MMIO Integration.
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Design["MMIO Peripheral Design"] --> NL_Map["Register Map & RegField API"]
        NL_Map --> NL_Top["Top-Level DigitalTop Hookup"]
    end
    subgraph "Code Entity Space"
        CE_Lazy["generators/chipyard/src/main/scala/example/GCD.scala:GCDTL"] --> CE_Node["freechips.rocketchip.tilelink.TLRegisterNode"]
        CE_Node --> CE_Reg["freechips.regmapper.RegField"]
        CE_Reg --> CE_Top["generators/chipyard/src/main/scala/DigitalTop.scala:DigitalTop"]
    end
    NL_Design -.-> CE_Lazy
    NL_Map -.-> CE_Node
    NL_Map -.-> CE_Reg
    NL_Top -.-> CE_Top
```
*Sources: [docs/Customization/MMIO-Peripherals.rst:1-121](), [generators/chipyard/src/main/scala/example/GCD.scala:1-76]()*

---

## 3. Incorporating Verilog Blocks and Blackboxes
To integrate pre-existing Verilog IP, Chisel provides `BlackBox` abstractions. Verilog source files must reside in `src/main/resources/vsrc/` within a project directory `[docs/Customization/Incorporating-Verilog-Blocks.rst:26-35]()`.

### Defining a Chisel BlackBox
A Chisel `BlackBox` links the external Verilog module by specifying an `io` Bundle matching the Verilog portlist and parameter maps `[docs/Customization/Incorporating-Verilog-Blocks.rst:56-64]()`.

```scala
class GCDMMIOBlackBox(val width: Int) extends BlackBox(
  Map("WIDTH" -> IntParam(width))
) with HasBlackBoxResource {
  val io = IO(new Bundle {
    val clock = Input(Clock())
    val reset = Input(Bool())
    val in = FailsafeDecoupled(new GCDIO(width))
    val out = Decoupled(UInt(width.W))
  })
  addResource("/vsrc/GCDMMIOBlackBox.v")
}
```
*Sources: [docs/Customization/Incorporating-Verilog-Blocks.rst:1-165]()*

---

## 4. Memory Hierarchy Customization
Chipyard allows deep customization of the on-chip memory hierarchy, including L1 caches, system interconnects, last-level caches (LLC), and outer memory ports `[docs/Customization/Memory-Hierarchy.rst:1-107]()`.

### Memory Hierarchy Components
* **L1 Caches**: Configure size and associativity via config fragments like `WithL1ICacheSets` and `WithL1DCacheWays` `[docs/Customization/Memory-Hierarchy.rst:15-24]()`.
* **System Bus**: Can be configured as a traditional TileLink crossbar or upgraded to a Network-on-Chip (NoC) using Constellation `[docs/Customization/Memory-Hierarchy.rst:41-47]()`.
* **Inclusive L2 Cache**: Configured via `rocket-chip-inclusive-cache` parameters (number of banks and ways must be powers of two) `[docs/Customization/Memory-Hierarchy.rst:49-60]()`.
* **Broadcast Hub**: Can replace the L2 cache for resource-constrained systems using `freechips.rocketchip.subsystem.WithBufferlessBroadcastHub` `[docs/Customization/Memory-Hierarchy.rst:63-74]()`.
* **Outer Memory System**: Connects to DRAM via `SimAXIMem` during simulation or to a scratchpad via `testchipip.soc.WithScratchpad` `[docs/Customization/Memory-Hierarchy.rst:77-98]()`.

Diagram: Natural Language Space to Code Entity Space for Memory Hierarchy.
```mermaid
graph TD
    subgraph "Natural Language Space"
        MH_L1["CPU L1 Caches"] --> MH_Bus["System Bus / Interconnect"]
        MH_Bus --> MH_LLC["Inclusive Last-Level Cache"]
        MH_LLC --> MH_DRAM["Outer Memory / SimAXIMem"]
    end
    subgraph "Code Entity Space"
        CE_Tile["freechips.rocketchip.subsystem.BaseTile"] --> CE_Bus["freechips.rocketchip.subsystem.SystemBusKey"]
        CE_Bus --> CE_LLC["rocket_chip_inclusive_cache.InclusiveCache"]
        CE_Bus --> CE_Hub["freechips.rocketchip.subsystem.WithBufferlessBroadcastHub"]
        CE_LLC --> CE_Mem["testchipip.soc.SimAXIMem"]
    end
    MH_L1 -.-> CE_Tile
    MH_Bus -.-> CE_Bus
    MH_LLC -.-> CE_LLC
    MH_LLC -.-> CE_Hub
    MH_DRAM -.-> CE_Mem
```
*Sources: [docs/Customization/Memory-Hierarchy.rst:1-107](), [generators/chipyard/src/main/scala/config/RocketConfigs.scala]()*

---

## 5. Boot Process and Customization
The boot sequence begins at the BootROM reset vector, loading initial software via the RISC-V Frontend Server (FESVR) and Tethered Serial Interface (TSI) `[docs/Customization/Boot-Process.rst:7-35]()`.

### BootROM and FESVR Flow
1. **Reset Execution**: The CPU boots from address `0x10000`, defined by `BootROMParams`, executing assembly code starting at the `_hang` label in `generators/testchipip/src/main/resources/testchipip/bootrom/bootrom.S` `[docs/Customization/Boot-Process.rst:13-16]()`.
2. **WFI Loop**: The default bootloader loops on a Wait-For-Interrupt (WFI) instruction while FESVR loads target binaries (e.g., BBL or Linux kernels) into DRAM via TSI `[docs/Customization/Boot-Process.rst:31-38]()`.
3. **CPU Wakeup**: FESVR triggers a software interrupt on HART 0, causing it to wake up other harts and jump to the DRAM entry point `[docs/Customization/Boot-Process.rst:38-44]()`.
4. **Host Communication**: Programs communicate with FESVR using memory-mapped `tohost` and `fromhost` registers for console I/O and system calls `[docs/Customization/Boot-Process.rst:46-52]`.

*Sources: [docs/Customization/Boot-Process.rst:1-79]()*

---

# Page: FPGA Prototyping

# FPGA Prototyping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Prototyping/General.rst](docs/Prototyping/General.rst)
- [docs/Prototyping/index.rst](docs/Prototyping/index.rst)
- [fpga/Makefile](fpga/Makefile)
- [fpga/src/main/scala/arty/Configs.scala](fpga/src/main/scala/arty/Configs.scala)
- [fpga/src/main/scala/arty/HarnessBinders.scala](fpga/src/main/scala/arty/HarnessBinders.scala)
- [fpga/src/main/scala/arty/IOBinders.scala](fpga/src/main/scala/arty/IOBinders.scala)
- [fpga/src/main/scala/arty/TestHarness.scala](fpga/src/main/scala/arty/TestHarness.scala)
- [fpga/src/main/scala/nexysvideo/Configs.scala](fpga/src/main/scala/nexysvideo/Configs.scala)
- [fpga/src/main/scala/nexysvideo/Harness.scala](fpga/src/main/scala/nexysvideo/Harness.scala)
- [fpga/src/main/scala/nexysvideo/HarnessBinders.scala](fpga/src/main/scala/nexysvideo/HarnessBinders.scala)
- [fpga/src/main/scala/vc707/Configs.scala](fpga/src/main/scala/vc707/Configs.scala)
- [fpga/src/main/scala/vcu118/Configs.scala](fpga/src/main/scala/vcu118/Configs.scala)
- [fpga/src/main/scala/vcu118/HarnessBinders.scala](fpga/src/main/scala/vcu118/HarnessBinders.scala)
- [fpga/src/main/scala/vcu118/TestHarness.scala](fpga/src/main/scala/vcu118/TestHarness.scala)

</details>



This page provides a high-level overview of prototyping Chipyard-generated SoC designs on physical FPGA hardware [docs/Prototyping/General.rst:7-8](). Chipyard utilizes the `fpga` top-level directory and the `fpga-shells` framework to bridge abstract system designs to real-world development boards such as the AMD/Xilinx VCU118, VC707, ZCU104, Genesys 2, Nexys Video, and Arty series [docs/Prototyping/index.rst:4-7](). 

```mermaid
graph TD
    subgraph "FPGABuildPipeline"
        Config["ChipyardSoCConfig"] --> Harness["FPGATestHarnessAndBinders"]
        Harness --> Makefile["fpga/Makefile"]
        Makefile --> Vivado["VivadoSynthesisTools"]
        Vivado --> Bitstream["BitstreamOutput"]
    end
```
Sources: [docs/Prototyping/General.rst:7-19](), [fpga/Makefile:1-31]()

## 7.1. FPGA Test Harnesses

Chipyard connects abstract SoC peripheral interfaces and core IOs to board-specific physical pins using specialized test harnesses and the Harness Binder system [fpga/src/main/scala/vcu118/TestHarness.scala:22-92](). Each board target defines custom configuration mixins that adjust clock frequencies, memory controllers (such as DDR4 or DDR3), UART, SPI SD-card boot interfaces, and JTAG debug connections [fpga/src/main/scala/vcu118/Configs.scala:43-66]().

For details, see [FPGA Test Harnesses](#7.1).
Sources: [fpga/src/main/scala/vcu118/TestHarness.scala:22-92](), [fpga/src/main/scala/vcu118/Configs.scala:43-66]()

## 7.2. FPGA Build Process

The FPGA compilation flow is orchestrated by `fpga/Makefile`, which integrates with `fpga-shells` and vendor EDA tools like Xilinx Vivado to produce FPGA programming bitstreams [fpga/Makefile:1-192](). The build process automates Chisel elaboration, Verilog source aggregation, batch TCL script execution, and target boot firmware generation such as `sdboot` for SD-card rootfs and kernel loading [fpga/src/main/scala/vcu118/Configs.scala:30-38]().

For details, see [FPGA Build Process](#7.2).
Sources: [fpga/Makefile:1-192](), [fpga/src/main/scala/vcu118/Configs.scala:30-38]()

---

# Page: FPGA Test Harnesses

# FPGA Test Harnesses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Prototyping/Genesys2.rst](docs/Prototyping/Genesys2.rst)
- [docs/Prototyping/ZCU104.rst](docs/Prototyping/ZCU104.rst)
- [fpga/src/main/scala/arty/Configs.scala](fpga/src/main/scala/arty/Configs.scala)
- [fpga/src/main/scala/arty/HarnessBinders.scala](fpga/src/main/scala/arty/HarnessBinders.scala)
- [fpga/src/main/scala/arty/IOBinders.scala](fpga/src/main/scala/arty/IOBinders.scala)
- [fpga/src/main/scala/arty/TestHarness.scala](fpga/src/main/scala/arty/TestHarness.scala)
- [fpga/src/main/scala/arty100t/Configs.scala](fpga/src/main/scala/arty100t/Configs.scala)
- [fpga/src/main/scala/arty100t/HarnessBinders.scala](fpga/src/main/scala/arty100t/HarnessBinders.scala)
- [fpga/src/main/scala/genesys2/Configs.scala](fpga/src/main/scala/genesys2/Configs.scala)
- [fpga/src/main/scala/genesys2/Harness.scala](fpga/src/main/scala/genesys2/Harness.scala)
- [fpga/src/main/scala/genesys2/HarnessBinders.scala](fpga/src/main/scala/genesys2/HarnessBinders.scala)
- [fpga/src/main/scala/vc707/Configs.scala](fpga/src/main/scala/vc707/Configs.scala)
- [fpga/src/main/scala/vcu118/Configs.scala](fpga/src/main/scala/vcu118/Configs.scala)
- [fpga/src/main/scala/vcu118/CustomOverlays.scala](fpga/src/main/scala/vcu118/CustomOverlays.scala)
- [fpga/src/main/scala/vcu118/HarnessBinders.scala](fpga/src/main/scala/vcu118/HarnessBinders.scala)
- [fpga/src/main/scala/vcu118/TestHarness.scala](fpga/src/main/scala/vcu118/TestHarness.scala)
- [fpga/src/main/scala/zcu104/Configs.scala](fpga/src/main/scala/zcu104/Configs.scala)

</details>



This page documents the FPGA test harnesses in Chipyard, which enable prototyping and testing Chipyard SoC designs on physical FPGA hardware. These harnesses provide the necessary infrastructure to connect a Chipyard design to FPGA board peripherals and create a functional system.

For information about the FPGA build process, including bitstream generation, see [FPGA Build Process](#7.2).

## Key Concepts

FPGA test harnesses in Chipyard serve as the bridge between the SoC design (`ChipTop`) and the physical FPGA hardware. They provide:

1. Board-specific implementations for different FPGA platforms
2. Clock generation and management
3. Reset handling
4. Memory connections (DDR)
5. Peripheral interfacing (UART, SPI, JTAG, etc.)
6. Configuration parameters optimized for FPGA implementation

## Architecture Overview

The FPGA test harnesses follow a consistent architectural pattern across different FPGA boards:

```mermaid
graph TD
    subgraph "FPGA Test Harness"
        TestHarnessClass["VCU118FPGATestHarness / Arty35THarness\n(Extends Board-Specific Shell)"]
        HarnessBinders["HarnessBinders"]
        ClockGen["Clock Generation"]
        ResetControl["Reset Controller"]
        MemInterface["Memory Interface"]
        PeripheralIO["Peripheral IO"]
    end
    
    subgraph "Board Resources"
        FPGA_Pins["FPGA Pins"]
        DDR["DDR Memory"]
        UART["UART"]
        SPI["SPI"]
        JTAG["JTAG"]
        Clocks["External Clock"]
    end
    
    subgraph "Chipyard Design"
        ChipTop["ChipTop"]
        IOBinders["IOBinders"]
    end
    
    TestHarnessClass --> HarnessBinders
    TestHarnessClass --> ClockGen
    TestHarnessClass --> ResetControl
    TestHarnessClass --> MemInterface
    TestHarnessClass --> PeripheralIO
    
    ClockGen <--> Clocks
    MemInterface <--> DDR
    PeripheralIO <--> UART
    PeripheralIO <--> SPI
    PeripheralIO <--> JTAG
    PeripheralIO <--> FPGA_Pins
    
    HarnessBinders <--> ChipTop
    IOBinders <--> ChipTop
    HarnessBinders <--> IOBinders
```

Sources: [fpga/src/main/scala/vcu118/TestHarness.scala:22-91](), [fpga/src/main/scala/arty/TestHarness.scala:13-34](), [fpga/src/main/scala/arty100t/HarnessBinders.scala:22-104](), [fpga/src/main/scala/vc707/Configs.scala:42-62]()

## HasHarnessInstantiators Trait

All FPGA test harnesses mix in the `HasHarnessInstantiators` trait, which provides common functionality:

```mermaid
classDiagram
    class HasHarnessInstantiators {
        +harnessBinderClock: Clock
        +harnessBinderReset: Reset
        +harnessClockInstantiator: HarnessClockInstantiator
        +referenceClockFreqMHz(): Double
        +referenceClock(): Clock
        +referenceReset(): Reset
        +instantiateChipTops(): Seq[LazyModule]
    }
    
    class VCU118FPGATestHarness {
        +vcu118Outer: VCU118ShellBasicOverlays
        +dutClock: ClockSinkNode
        +dutFreqMHz: Int
    }
    
    class Arty35THarness {
        +clock_32MHz: Clock
        +hReset: Reset
        +dReset: AsyncReset
    }
    
    HasHarnessInstantiators <|-- VCU118FPGATestHarness
    HasHarnessInstantiators <|-- Arty35THarness
```

Sources: [generators/chipyard/src/main/scala/harness/HasHarnessInstantiators.scala:49-115]()

The `instantiateChipTops()` method is particularly important, as it:
1. Creates the `ChipTop` instances
2. Connects them to the harness through harness binders (`HarnessBinder`)
3. Sets up the clock and reset connections
4. Returns the instantiated modules

## Board-Specific Harnesses & Configs

Chipyard supports multiple FPGA boards, each with its own test harness implementation and configuration system (`Config`).

### VCU118 (Xilinx Virtex UltraScale+)

The VCU118 harness supports high-performance designs with DDR memory support, multiple peripheral interfaces (UART, SPI, JTAG), and configurable clock frequencies.

```mermaid
graph TD
    subgraph "fpga/src/main/scala/vcu118"
        VCU118_Class["VCU118FPGATestHarness"]
        VCU118_Imp["VCU118FPGATestHarnessImp"]
        VCU118_Configs["WithVCU118Tweaks / RocketVCU118Config"]
        VCU118_Binders["WithUART / WithSPISDCard / WithDDRMem / WithJTAG"]
    end
    
    VCU118_Class --> VCU118_Imp
    VCU118_Configs --> VCU118_Class
    VCU118_Binders --> VCU118_Imp
```

Sources: [fpga/src/main/scala/vcu118/TestHarness.scala:22-130](), [fpga/src/main/scala/vcu118/Configs.scala:44-67](), [fpga/src/main/scala/vcu118/HarnessBinders.scala:17-53]()

Key configuration components for VCU118:
```scala
class WithVCU118Tweaks extends Config(
  // clocking
  new chipyard.harness.WithAllClocksFromHarnessClockInstantiator ++
  new chipyard.clocking.WithPassthroughClockGenerator ++
  new chipyard.config.WithUniformBusFrequencies(100) ++
  new WithFPGAFrequency(100) ++ // default 100MHz freq
  // harness binders
  new WithUART ++
  new WithSPISDCard ++
  new WithDDRMem ++
  new WithJTAG ++
  // other configuration
  new WithDefaultPeripherals ++
  new chipyard.config.WithTLBackingMemory ++ // use TL backing memory
  new WithSystemModifications ++ // setup busses, use sdboot bootrom, setup ext. mem. size
  new freechips.rocketchip.subsystem.WithoutTLMonitors ++
  new freechips.rocketchip.subsystem.WithNMemoryChannels(1)
)

class RocketVCU118Config extends Config(
  new WithVCU118Tweaks ++
  new chipyard.RocketConfig
)
```

Sources: [fpga/src/main/scala/vcu118/Configs.scala:44-67]()

### Arty & Arty100T (Digilent Arty A7-35T / A7-100T)

The Arty harnesses target smaller resource devices. The Arty 35T uses a fixed 32 MHz clock and specific binders for debug reset, JTAG reset, JTAG, and UART (`WithArtyUARTHarnessBinder`) [fpga/src/main/scala/arty/Configs.scala:18-36](). The Arty 100T supports `WithArty100TUARTTSI`, `WithArty100TDDRTL`, `WithArty100TSerialTLToGPIO`, and `WithArty100TJTAG` [fpga/src/main/scala/arty100t/HarnessBinders.scala:22-152]().

```mermaid
graph TD
    subgraph "fpga/src/main/scala/arty"
        Arty_Class["Arty35THarness"]
        Arty_Configs["WithArtyTweaks / TinyRocketArtyConfig"]
        Arty_Binders["WithArtyJTAGHarnessBinder / WithArtyUARTHarnessBinder"]
    end

    subgraph "fpga/src/main/scala/arty100t"
        Arty100T_Configs["WithArty100TTweaks / RocketArty100TConfig"]
        Arty100T_Binders["WithArty100TUARTTSI / WithArty100TDDRTL"]
    end
    
    Arty_Configs --> Arty_Class
    Arty_Binders --> Arty_Class
    Arty100T_Configs --> Arty100T_Binders
```

Sources: [fpga/src/main/scala/arty/TestHarness.scala:13-34](), [fpga/src/main/scala/arty/Configs.scala:18-36](), [fpga/src/main/scala/arty100t/Configs.scala:27-46](), [fpga/src/main/scala/arty100t/HarnessBinders.scala:22-53]()

### VC707 (Xilinx Virtex-7)

The VC707 harness features 1GB DDR memory, UART, SPI interfaces, and support for both Rocket and BOOM cores via `WithVC707Tweaks` [fpga/src/main/scala/vc707/Configs.scala:42-73]().

Sources: [fpga/src/main/scala/vc707/Configs.scala:42-73]()

### Genesys2 & ZCU104

Genesys2 and ZCU104 provide additional Xilinx/AMD platform support. ZCU104 uses `WithZCU104Tweaks` [fpga/src/main/scala/zcu104/Configs.scala:35-52]() supporting SPI SDIO, UART, DDR, and JTAG, alongside alternative UART-TSI configurations (`RocketZCU104NoDDRConfig`) [fpga/src/main/scala/zcu104/Configs.scala:60-79](). Genesys2 supports UART-TSI and Serial-TL over GPIO configurations (`BringupGenesys2Config`) [fpga/src/main/scala/genesys2/Configs.scala:14-62]().

Sources: [fpga/src/main/scala/genesys2/Configs.scala:14-62](), [fpga/src/main/scala/zcu104/Configs.scala:15-84]()

## Clock Generation System

Clock generation is managed through `HarnessClockInstantiator`. For FPGA implementations, `AllClocksFromHarnessClockInstantiator` is typically selected to drive all requested clocks from a single reference clock [generators/chipyard/src/main/scala/harness/HarnessClocks.scala:83-95]().

Sources: [generators/chipyard/src/main/scala/harness/HarnessClocks.scala:18-99]()

## Memory and Peripherals Integration

Test harnesses wire external memory (`TLMemPort`) and peripherals (`UARTPort`, `SPIPort`, `JTAGPort`) to physical pins via board-specific `HarnessBinder` implementations (e.g., `WithDDRMem`, `WithUART`, `WithJTAG`) [fpga/src/main/scala/vcu118/HarnessBinders.scala:17-53](), [fpga/src/main/scala/arty100t/HarnessBinders.scala:22-152]().

Sources: [fpga/src/main/scala/vcu118/TestHarness.scala:60-85](), [fpga/src/main/scala/vcu118/HarnessBinders.scala:17-53]()

---

# Page: FPGA Build Process

# FPGA Build Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Prototyping/General.rst](docs/Prototyping/General.rst)
- [docs/Prototyping/index.rst](docs/Prototyping/index.rst)
- [fpga/.gitignore](fpga/.gitignore)
- [fpga/Makefile](fpga/Makefile)
- [fpga/scripts/run_impl_bitstream.tcl](fpga/scripts/run_impl_bitstream.tcl)
- [fpga/src/main/resources/vcu118/sdboot/.gitignore](fpga/src/main/resources/vcu118/sdboot/.gitignore)
- [fpga/src/main/resources/vcu118/sdboot/Makefile](fpga/src/main/resources/vcu118/sdboot/Makefile)
- [fpga/src/main/resources/vcu118/sdboot/include/platform.h](fpga/src/main/resources/vcu118/sdboot/include/platform.h)
- [fpga/src/main/resources/vcu118/sdboot/linker/sdboot.elf.lds](fpga/src/main/resources/vcu118/sdboot/linker/sdboot.elf.lds)
- [fpga/src/main/resources/vcu118/sdboot/sd.c](fpga/src/main/resources/vcu118/sdboot/sd.c)
- [fpga/src/main/scala/nexysvideo/Configs.scala](fpga/src/main/scala/nexysvideo/Configs.scala)
- [fpga/src/main/scala/nexysvideo/Harness.scala](fpga/src/main/scala/nexysvideo/Harness.scala)
- [fpga/src/main/scala/nexysvideo/HarnessBinders.scala](fpga/src/main/scala/nexysvideo/HarnessBinders.scala)

</details>



This document describes the process of building FPGA bitstreams for Chipyard designs on supported FPGA platforms. It covers the `fpga/Makefile` build flow, `fpga-shells` integration, Vivado bitstream TCL scripts, and SD-card boot firmware collateral.

For information about specific test harnesses for different FPGA boards, see [FPGA Test Harnesses](#7.1).

## Overview of the Build Process

The FPGA build process in Chipyard converts Chisel/Scala hardware generator designs into FPGA bitstreams through a series of transformation steps managed by `fpga/Makefile`. The process invokes vendor-specific tools (such as Vivado for Xilinx FPGAs) to synthesize, place, route, and generate the final bitstream and debugging artifacts.

```mermaid
flowchart TD
    ChiselDesign["ChiselDesign (*.scala)"] --> SBT["SBTCompilation"]
    SBT --> VerilogGen["VerilogGeneration"]
    VerilogGen --> SynthList["SynthListFile (.vsrcs.f)"]
    SynthList --> VendorTool["VendorTool (Vivado)"]
    VendorTool --> Synth["Synthesis (vivado.tcl)"]
    Synth --> PnR["PlaceAndRoute (run_impl_bitstream.tcl)"]
    PnR --> Bitstream["BitstreamGeneration (top.bit)"]
    
    Config["CONFIG (RocketVCU118Config)"] --> SBT
    Model["MODEL (VCU118FPGATestHarness)"] --> SBT
    Board["BOARD (vcu118)"] --> VendorTool
    FPGA_BRAND["FPGA_BRAND (xilinx)"] --> VendorTool
```

Sources: [fpga/Makefile:1-12](), [fpga/Makefile:140-192](), [docs/Prototyping/General.rst:10-46]()

## Supported FPGA Boards & Make Flow Variables

Chipyard supports several FPGA development boards configured via `SUB_PROJECT` variables in `fpga/Makefile`. Each board sets default SBT projects, test harness top modules, board names, and vendor brands.

| Board | SUB_PROJECT | FPGA Vendor | Default Config | Test Harness Model |
|-------|-------------|-------------|----------------|---------------------|
| VC707 | `vc707` | Xilinx | `RocketVC707Config` | `VC707FPGATestHarness` |
| VCU118 | `vcu118` | Xilinx | `RocketVCU118Config` | `VCV118FPGATestHarness` |
| ZCU104 | `zcu104` | Xilinx | `RocketZCU104Config` | `ZCU104FPGATestHarness` |
| Nexys Video | `nexysvideo` | Xilinx | `RocketNexysVideoConfig` | `NexysVideoHarness` |
| Arty A7-35T | `arty35t` | Xilinx | `TinyRocketArtyConfig` | `Arty35THarness` |
| Arty A7-100T | `arty100t` | Xilinx | `RocketArty100TConfig` | `Arty100THarness` |
| Datastorm | `datastorm` | Altera | `RocketDatastormConfig` | `DatastormHarness` |

The following diagram bridges natural language configuration parameters to code entities defined in `fpga/Makefile`:

```mermaid
flowchart LR
    SubProject["SUB_PROJECT=vcu118"] --> MakeFile["fpga/Makefile"]
    MakeFile --> ModelParam["MODEL=VCU118FPGATestHarness"]
    MakeFile --> ConfigParam["CONFIG=RocketVCU118Config"]
    MakeFile --> BoardParam["BOARD=vcu118"]
    MakeFile --> BrandParam["FPGA_BRAND=xilinx"]
    
    ModelParam --> HarnessClass["fpga/src/main/scala/vcu118/Harness.scala"]
    ConfigParam --> ConfigClass["fpga/src/main/scala/vcu118/Configs.scala"]
    BoardParam --> ShellDir["fpga/fpga-shells/xilinx"]
```

Sources: [fpga/Makefile:17-129]()

## Makefile Build Flow & Vendor TCL Scripts

The `fpga/Makefile` combines pre-existing Verilog sources (`all_vsrcs`) and generated simulation collateral into a single synthesis file list (`synth_list_f`), which is passed to vendor synthesis and implementation tools.

For Xilinx targets, `fpga/Makefile` executes Vivado in batch mode, referencing `vivado.tcl` located in `fpga/fpga-shells/xilinx/common/tcl` [fpga/Makefile:144-192]().

```mermaid
flowchart TD
    MakeInvocation["make SUB_PROJECT=vcu118 bitstream"] --> MakefileRules["fpga/Makefile"]
    MakefileRules --> SynthListF["synth_list_f (*.vsrcs.f)"]
    SynthListF --> VivadoBatch["vivado -mode batch -source vivado.tcl"]
    VivadoBatch --> VivadoTcl["fpga-shells/xilinx/common/tcl/vivado.tcl"]
    VivadoTcl --> Synthesis["Synthesize Design & Write post_synth.dcp"]
    Synthesis --> ImplScript["fpga/scripts/run_impl_bitstream.tcl"]
    ImplScript --> BitstreamGen["write_bitstream -force top.bit"]
```

The implementation script `fpga/scripts/run_impl_bitstream.tcl` drives the post-synthesis stages:
1. `opt_design` followed by `write_checkpoint` (`post_opt`) [fpga/scripts/run_impl_bitstream.tcl:31-33]()
2. `place_design`, `phys_opt_design`, and checkpointing (`post_place`) [fpga/scripts/run_impl_bitstream.tcl:35-38]()
3. `route_design`, comprehensive timing/utilization reports, and bitstream generation (`top.bit`) [fpga/scripts/run_impl_bitstream.tcl:44-60]()

Sources: [fpga/Makefile:140-192](), [fpga/scripts/run_impl_bitstream.tcl:1-60]()

## Implementation, Timing Closure, and Debugging with ILAs

Bitstream generation can be customized or rerun for debugging when incorporating Integrated Logic Analyzers (ILAs). Developers can open the post-synthesis design checkpoint (`post_synth.dcp`) in Vivado, insert debugging cores, and invoke the debug bitstream target [docs/Prototyping/General.rst:49-62]().

```mermaid
flowchart TD
    PostSynthDcp["post_synth.dcp"] --> VivadoGUI["Vivado GUI / Tcl Debug Insertion"]
    VivadoGUI --> ModifiedDcp["Modified Checkpoint with ILAs"]
    ModifiedDcp --> DebugBitstreamTarget["make SUB_PROJECT=vcu118 debug-bitstream"]
    DebugBitstreamTarget --> DebugObj["generated-src/<LONG_NAME>/debug_obj/top.bit"]
    DebugBitstreamTarget --> ProbesFile["generated-src/<LONG_NAME>/debug_nets.ltx"]
```

Sources: [docs/Prototyping/General.rst:49-62]()

## SD-Card Boot Firmware & Bare-metal Initializers

For standalone board deployments (such as VCU118), Chipyard provides SD-card boot firmware located in `fpga/src/main/resources/vcu118/sdboot/`. This firmware runs on the bootrom/SPI interface to load larger payloads from the SD card into main memory.

The following diagram associates the boot firmware source files with their build actions:

```mermaid
flowchart LR
    BootDir["fpga/src/main/resources/vcu118/sdboot/"] --> MakeFile["sdboot/Makefile"]
    MakeFile --> Sources["head.S, kprintf.c, sd.c"]
    Sources --> Compiler["riscv64-unknown-elf-gcc"]
    Compiler --> Elf["sdboot.elf"]
    Elf --> ObjCopy["riscv64-unknown-elf-objcopy"]
    ObjCopy --> Bin["sdboot.bin"]
```

The main SD card initialization routine is implemented in `sd.c`, where SPI commands (`CMD0`, `CMD8`, `ACMD41`, `CMD58`, `CMD16`) initialize the card before bulk reading sectors into memory [fpga/src/main/resources/vcu118/sdboot/sd.c:228-249](). The `sdboot/Makefile` compiles these sources with `riscv64-unknown-elf-gcc` using customized linker scripts (`sdboot.elf.lds`) [fpga/src/main/resources/vcu118/sdboot/Makefile:1-36](), [fpga/src/main/resources/vcu118/sdboot/linker/sdboot.elf.lds:1-80]().

Sources: [fpga/src/main/resources/vcu118/sdboot/sd.c:1-249](), [fpga/src/main/resources/vcu118/sdboot/Makefile:1-43](), [fpga/src/main/resources/vcu118/sdboot/linker/sdboot.elf.lds:1-80]()

---

# Page: VLSI Flow

# VLSI Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VLSI/ASAP7-Tutorial.rst](docs/VLSI/ASAP7-Tutorial.rst)
- [docs/VLSI/Advanced-Usage.rst](docs/VLSI/Advanced-Usage.rst)
- [docs/VLSI/Basic-Flow.rst](docs/VLSI/Basic-Flow.rst)
- [docs/VLSI/Building-A-Chip.rst](docs/VLSI/Building-A-Chip.rst)
- [docs/VLSI/Hammer.rst](docs/VLSI/Hammer.rst)
- [docs/VLSI/Sky130-Commercial-Tutorial.rst](docs/VLSI/Sky130-Commercial-Tutorial.rst)
- [docs/VLSI/Sky130-OpenROAD-Tutorial.rst](docs/VLSI/Sky130-OpenROAD-Tutorial.rst)
- [docs/VLSI/index.rst](docs/VLSI/index.rst)
- [docs/_static/images/vlsi-openroad-klayout-drc.png](docs/_static/images/vlsi-openroad-klayout-drc.png)
- [docs/_static/images/vlsi-openroad-par-tinyrocketconfig.png](docs/_static/images/vlsi-openroad-par-tinyrocketconfig.png)
- [scripts/upgrade-vlsi.sh](scripts/upgrade-vlsi.sh)
- [vlsi/Makefile](vlsi/Makefile)
- [vlsi/example-openroad.yml](vlsi/example-openroad.yml)
- [vlsi/example-tech.yml](vlsi/example-tech.yml)
- [vlsi/example-tools.yml](vlsi/example-tools.yml)
- [vlsi/power.mk](vlsi/power.mk)
- [vlsi/sim.mk](vlsi/sim.mk)

</details>



The purpose of this page is to provide a high-level overview of implementing Chipyard designs in silicon using the Hammer framework. For detailed technical information, see the child pages:
- [Hammer Integration](#8.1) — covers `vlsi/Makefile`, `sim.mk`, `power.mk`, tool and technology configs, SRAM generation, and example-vlsi drivers.
- [VLSI Tutorials](#8.2) — covers tutorials for running the VLSI flow with Sky130 (OpenROAD and commercial tool flows) and ASAP7 PDKs, as well as advanced usage.

---

## VLSI Flow Overview

The VLSI flow in Chipyard enables users to take a design from RTL to GDSII for physical fabrication. The flow integrates the Hammer VLSI framework with the Chipyard SoC generator infrastructure to abstract tool and technology differences.

### High-Level VLSI Flow Architecture

```mermaid
graph TD
    subgraph "Chipyard Infrastructure"
        Chisel["Chisel RTL"]
        FIRRTL["FIRRTL IR"]
        Verilog["Verilog"]
        MacroCompiler["SRAM MacroCompiler"]
    end
    
    subgraph "Hammer Framework"
        HammerIR["Hammer IR"]
        TechPlugin["technology.sky130 / TECHNOLOGY_PLUGIN"]
        ToolPlugin["vlsi.core.synthesis_tool / vlsi.core.par_tool"]
    end
    
    subgraph "VLSI Flow Steps"
        Synthesis["make syn"]
        PlaceRoute["make par"]
        DRC["make drc"]
        LVS["make lvs"]
        PowerAnalysis["make power-par"]
        Simulation["make sim-par"]
    end
    
    Chisel --> FIRRTL
    FIRRTL --> Verilog
    Verilog --> MacroCompiler
    MacroCompiler --> HammerIR
    
    TechPlugin --> HammerIR
    ToolPlugin --> HammerIR
    
    HammerIR --> Synthesis
    Synthesis --> PlaceRoute
    PlaceRoute --> DRC
    PlaceRoute --> LVS
    PlaceRoute --> PowerAnalysis
    PlaceRoute --> Simulation
```

Sources: [vlsi/Makefile:1-178](), [docs/VLSI/Basic-Flow.rst:1-310](), [docs/VLSI/Hammer.rst:1-83]()

### VLSI Directory Structure

```mermaid
graph TD
    vlsi["vlsi/"]
    Makefile["Makefile"]
    simMk["sim.mk"]
    powerMk["power.mk"]
    entry["example-vlsi"]
    envYml["env.yml"]
    configYml["example-*.yml"]
    buildDir["build/"]
    genSrc["generated-src/"]
    
    vlsi --> Makefile
    vlsi --> simMk
    vlsi --> powerMk
    vlsi --> entry
    vlsi --> envYml
    vlsi --> configYml
    vlsi --> buildDir
    vlsi --> genSrc
    
    buildDir --> synDir["syn-rundir/"]
    buildDir --> parDir["par-rundir/"]
    buildDir --> drcDir["drc-rundir/"]
    buildDir --> lvsDir["lvs-rundir/"]
    buildDir --> simDir["sim-*-rundir/"]
    buildDir --> inputsYml["inputs.yml"]
    buildDir --> hammerD["hammer.d"]
```

Sources: [docs/VLSI/Sky130-OpenROAD-Tutorial.rst:8-44](), [docs/VLSI/Sky130-Commercial-Tutorial.rst:8-44](), [docs/VLSI/ASAP7-Tutorial.rst:8-48]()

---

## Setup and Configuration

Setting up the VLSI flow involves initializing the Hammer plugins via scripts, configuring environment variables (`env.yml`), and setting design parameters.

### Initialization & Configuration Files

To initialize the VLSI flow environment and clone required tech/tool plugins, run:

```shell
./scripts/init-vlsi.sh <tech_name> [<open_source_tool>]
```
For detailed steps on setting up configuration files (`env.yml`, technology IR files, tool configuration files, and design constraints), see [Hammer Integration](#8.1) and [VLSI Tutorials](#8.2).

Sources: [scripts/init-vlsi.sh:1-24](), [docs/VLSI/Sky130-OpenROAD-Tutorial.rst:45-67](), [docs/VLSI/Basic-Flow.rst:8-30]()

---

## Running the VLSI Flow

The underlying Make build system coordinates elaboration, memory generation, synthesis, place-and-route, signoff (DRC/LVS), simulation, and power analysis.

### Build and Implementation Targets

- **Buildfile Generation**: Elaborates Chisel into Verilog and creates Hammer configuration make targets:
  ```shell
  make buildfile CONFIG=<chipyard_config_name> tech_name=<tech_name> INPUT_CONFS="..."
  ```
  [docs/VLSI/Basic-Flow.rst:51-69]()

- **Synthesis**: Compiles RTL into a gate-level netlist:
  ```shell
  make syn CONFIG=<chipyard_config_name> tech_name=<tech_name>
  ```
  [docs/VLSI/ASAP7-Tutorial.rst:100-107]()

- **Place and Route**: Generates layout instances and routing:
  ```shell
  make par CONFIG=<chipyard_config_name> tech_name=<tech_name>
  ```
  [docs/VLSI/ASAP7-Tutorial.rst:108-127]()

- **DRC & LVS**: Signoff checks for layout rules and netlist equivalence:
  ```shell
  make drc CONFIG=<chipyard_config_name> tech_name=<tech_name>
  make lvs CONFIG=<chipyard_config_name> tech_name=<tech_name>
  ```
  [docs/VLSI/ASAP7-Tutorial.rst:128-139]()

- **Simulation & Power**: Hierarchical or top-level gate-level simulations and power estimation:
  ```shell
  make sim-par CONFIG=<chipyard_config_name> BINARY=<path/to/binary>
  make power-par CONFIG=<chipyard_config_name> BINARY=<path/to/binary>
  ```
  [vlsi/sim.mk:1-154](), [vlsi/power.mk:1-82](), [docs/VLSI/Advanced-Usage.rst:74-109]()

Sources: [vlsi/Makefile:1-177](), [vlsi/sim.mk:1-167](), [vlsi/power.mk:1-82](), [docs/VLSI/Advanced-Usage.rst:1-127]()

---

# Page: Hammer Integration

# Hammer Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/init-vlsi.sh](scripts/init-vlsi.sh)
- [vlsi/Makefile](vlsi/Makefile)
- [vlsi/example-asap7.yml](vlsi/example-asap7.yml)
- [vlsi/example-design.yml](vlsi/example-design.yml)
- [vlsi/example-designs/sky130-commercial.yml](vlsi/example-designs/sky130-commercial.yml)
- [vlsi/example-designs/sky130-openroad-rockettile.yml](vlsi/example-designs/sky130-openroad-rockettile.yml)
- [vlsi/example-designs/sky130-openroad.yml](vlsi/example-designs/sky130-openroad.yml)
- [vlsi/example-designs/sky130-rocket.yml](vlsi/example-designs/sky130-rocket.yml)
- [vlsi/example-sky130.yml](vlsi/example-sky130.yml)
- [vlsi/example-tech.yml](vlsi/example-tech.yml)
- [vlsi/example-tools.yml](vlsi/example-tools.yml)
- [vlsi/example-vlsi](vlsi/example-vlsi)
- [vlsi/example-vlsi-sky130](vlsi/example-vlsi-sky130)
- [vlsi/power.mk](vlsi/power.mk)
- [vlsi/sim.mk](vlsi/sim.mk)
- [vlsi/tutorial.mk](vlsi/tutorial.mk)

</details>



## Purpose and Scope

The Hammer Integration in Chipyard provides a standardized, automated interface to VLSI (Very Large Scale Integration) implementation tools via the Hammer framework. It converts Chipyard's RTL outputs (Verilog filelists and memory IP metadata) into physical silicon layouts through commercial and open-source EDA tools. 

This page details the implementation of `vlsi/Makefile`, simulation (`vlsi/sim.mk`) and power (`vlsi/power.mk`) integration scripts, tool/technology configurations (`example-tools.yml`, `example-sky130.yml`, `example-asap7.yml`, `tutorial.mk`), SRAM generation, and custom VLSI driver scripts (`vlsi/example-vlsi`).

Sources: [vlsi/Makefile:1-10](), [vlsi/sim.mk:1-5](), [vlsi/power.mk:1-6]()

## Hammer Architecture and Data Flow

Hammer acts as an abstraction layer between Chipyard's build system and vendor-specific VLSI tools (such as Cadence Genus/Innovus/Voltus, Synopsys, Mentor Calibre, or open-source OpenROAD/Yosys). The top-level Makefile (`vlsi/Makefile`) coordinates filelist creation, SRAM generation, configuration synthesis, and execution of the Hammer CLI driver.

```mermaid
graph TD
    subgraph "Chipyard Build System"
        TopMods["TOP_MODS_FILELIST"] --> VLSI_RTL["vlsi/Makefile: VLSI_RTL (syn.f)"]
        TopSmems["TOP_SMEMS_FILE"] --> SMEMS_HAMMER["SMEMS_HAMMER (.mems.hammer.json)"]
    end

    subgraph "SRAM Generation Flow"
        SMEMS_HAMMER --> SRAM_CONF["SRAM_CONF (sram_generator-output.json)"]
        SRAM_CONF --> SYN_CONF["SYN_CONF (inputs.yml)"]
    end

    subgraph "Hammer Execution"
        SYN_CONF --> HammerD["OBJ_DIR/hammer.d"]
        TechConf["TECH_CONF (example-sky130.yml)"] --> HammerD
        ToolsConf["TOOLS_CONF (example-tools.yml)"] --> HammerD
        Driver["HAMER_EXCEC (example-vlsi)"] --> HammerD
    end

    subgraph "EDA Backends"
        HammerD --> Synthesis["Synthesis (Genus)"]
        HammerD --> PAR["Place & Route (Innovus/OpenROAD)"]
        HammerD --> DRC_LVS["DRC/LVS (Calibre/Magic)"]
    end
```

**Hammer Execution and Data Flow Diagram**

Sources: [vlsi/Makefile:69-171]()

## Makefile and Build Flow Implementation (`vlsi/Makefile`)

The `vlsi/Makefile` script orchestrates the generation of input files, SRAM compilation, and execution of the Hammer build flow.

### Path Variables and Technology Setup
`vlsi/Makefile` defines general path variables relative to the repository root and resolves technology directories [vlsi/Makefile:8-28]():
- `tech_name`: Specifies the target PDK (e.g., `asap7`, `sky130`, `nangate45`) [vlsi/Makefile:22]().
- `tech_dir`: Automatically detects built-in Python technology plugin directories or local `hammer-<tech>-plugin` submodules [vlsi/Makefile:23-26]().
- `HAMMER_EXEC`: Points to either `./example-vlsi` or `./example-sky130` depending on the technology [vlsi/Makefile:41-43]().

### RTL Processing
The target `$(VLSI_RTL)` (`build/syn.f`) consolidates all design Verilog files, module lists, and memory filelists [vlsi/Makefile:71-89]():
```make
$(VLSI_RTL): $(RTL_DEPS)
ifneq ($(CUSTOM_VLOG), )
	> $(VLSI_RTL)
	$(foreach file,$^,echo $(file) >> $(VLSI_RTL))
else
	cat $(TOP_MODS_FILELIST) | sort -u > $(VLSI_RTL)
	echo $(TOP_SMEMS_FILE) >> $(VLSI_RTL)
ifneq ($(EXT_FILELISTS),)
	cat $(EXT_FILELISTS) >> $(VLSI_RTL)
endif
endif
```
Sources: [vlsi/Makefile:79-89]()

### SRAM Generation Flow
Hammer handles memory IP instantiation by interacting with SRAM compilers or cache models. The SRAM generation rules create a YAML parameter file (`sram_generator-input.yml`) from memory metadata (`.mems.hammer.json`) and run the Hammer SRAM generator tool [vlsi/Makefile:94-112]():
```make
$(SRAM_CONF): $(SRAM_GENERATOR_CONF)
	cd $(vlsi_dir) && $(HAMMER_EXEC) -e $(ENV_YML) $(foreach x,$(INPUT_CONFS) $(SRAM_GENERATOR_CONF), -p $(x)) --obj_dir $(build_dir) sram_generator
	cd $(vlsi_dir) && cp output.json $@
```
Sources: [vlsi/Makefile:110-112]()

### Automatic Build Flow (`hammer.d`)
Hammer generates a GNU Make dependency file (`hammer.d`) that contains recipes for all steps in the VLSI flow (synthesis, place-and-route, DRC, LVS) [vlsi/Makefile:164-171]():
```make
$(OBJ_DIR)/hammer.d: $(HAMMER_D_DEPS)
	$(HAMMER_EXEC) -e $(ENV_YML) $(foreach x,$(INPUT_CONFS) $(GENERATED_CONFS), -p $(x)) --obj_dir $(OBJ_DIR) build

-include $(OBJ_DIR)/hammer.d
```
Sources: [vlsi/Makefile:168-171]()

Sources: [vlsi/Makefile:1-177]()

## Simulation Integration (`vlsi/sim.mk`)

`vlsi/sim.mk` creates input configuration YAML files (`sim-inputs.yml`, `sim-debug-inputs.yml`, `sim-timing-inputs.yml`) that allow Hammer to execute testbenches at various stages of silicon implementation (RTL, post-synthesis, post-PAR) [vlsi/sim.mk:1-83]().

```mermaid
graph TD
    subgraph "Simulation Config Generation"
        sim_common_files --> SIM_CONF["sim-inputs.yml"]
        sim_common_files --> SIM_DEBUG_CONF["sim-debug-inputs.yml"]
        sim_common_files --> SIM_TIMING_CONF["sim-timing-inputs.yml"]
    end

    subgraph "Make Simulation Targets"
        SIM_CONF --> SimRTL["sim-rtl / redo-sim-rtl"]
        SIM_DEBUG_CONF --> SimRTLDebug["sim-rtl-debug"]
        SIM_TIMING_CONF --> SimTiming["sim-syn-timing-debug"]
    end
```

**Simulation Integration Flow Diagram**

### Key Configuration Files
- **`$(SIM_CONF)`**: Collects compiler options, preprocessor defines (`SIM_PREPROC_DEFINES`), execution flags (`SIM_FLAGS`), and sets the testbench top hierarchy (`tb_dut: 'TestDriver.testHarness.$(VLSI_MODEL_DUT_NAME)'`) [vlsi/sim.mk:7-49]().
- **`$(SIM_DEBUG_CONF)`**: Enables waveform dumping (`.fsdb` or `.vpd`), waveform database options (`-kdb`), and activity tracing (`saif.mode: 'time'`) for power estimation [vlsi/sim.mk:50-76]().
- **`$(SIM_TIMING_CONF)`**: Defines standard delay format (SDF) timing annotation by passing `NTC` defines and `timing_annotated: true` [vlsi/sim.mk:77-83]().

Sources: [vlsi/sim.mk:1-83]()

## Power Analysis Integration (`vlsi/power.mk`)

`vlsi/power.mk` generates power analysis configuration inputs for Cadence Joules (RTL/Synthesis level) and Cadence Voltus (post-layout PAR level) [vlsi/power.mk:1-54]().

| Target File | Analysis Level | Tool Driver | Description |
|---|---|---|---|
| `$(POWER_RTL_CONF)` | RTL | `hammer.power.joules` | Early RTL power estimation using simulation waveforms [vlsi/power.mk:29-37]() |
| `$(POWER_SYN_CONF)` | Synthesis | `hammer.power.joules` | Post-synthesis gate-level power analysis [vlsi/power.mk:38-42]() |
| `$(POWER_PAR_CONF)` | Place & Route | `hammer.power.voltus` | Full post-layout power analysis using flat Innovus databases [vlsi/power.mk:43-48]() |
| `$(POWER_PAR_HIER_CONF)` | Place & Route (Hierarchical) | `hammer.power.voltus` | Hierarchical block-level power analysis [vlsi/power.mk:49-54]() |

Sources: [vlsi/power.mk:1-82]()

## Tool and Technology Configurations

Hammer relies on layered YAML files to configure EDA tool versions, process technology parameters, floorplans, and design constraints.

### Technology Configurations (`example-sky130.yml`, `example-asap7.yml`)
- **`vlsi.core.technology`**: Defines the Python plugin namespace (e.g., `"hammer.technology.sky130"`, `"hammer.technology.asap7"`) [vlsi/example-sky130.yml:3](), [vlsi/example-asap7.yml:3]().
- **Placement Constraints**: Define hardmacro coordinates (such as SRAM instances for data and instruction caches) and block dimensions [vlsi/example-sky130.yml:31-75](), [vlsi/example-asap7.yml:28-80]().
- **Power Straps & Pins**: Configure automatic power grid generation and pin layer assignments [vlsi/example-sky130.yml:77-106](), [vlsi/example-asap7.yml:82-87]().

### Tool Configurations (`example-tools.yml`)
Binds tool plugins to specific EDA tools and versions:
```yaml
vlsi.core.synthesis_tool: "hammer.synthesis.genus"
synthesis.genus.version: "211"
vlsi.core.par_tool: "hammer.par.innovus"
par.innovus.version: "211"
vlsi.core.drc_tool: "hammer.drc.calibre"
vlsi.core.lvs_tool: "hammer.lvs.calibre"
vlsi.core.sim_tool: "hammer.sim.vcs"
vlsi.core.power_tool: "hammer.power.voltus"
```
Sources: [vlsi/example-tools.yml:1-23]()

### Tutorial Matrix (`vlsi/tutorial.mk`)
The `tutorial.mk` include file configures predefined presets for running quick tutorials (`tutorial=asap7`, `tutorial=sky130-commercial`, `tutorial=sky130-openroad`) [vlsi/tutorial.mk:1-44](). For instance, `sky130-openroad` sets `ENABLE_YOSYS_FLOW = 1` and selects open-source tool configs [vlsi/tutorial.mk:31-44]().

Sources: [vlsi/tutorial.mk:1-44](), [vlsi/example-tools.yml:1-23](), [vlsi/example-sky130.yml:1-110](), [vlsi/example-asap7.yml:1-90]()

## Custom VLSI Drivers (`vlsi/example-vlsi`)

Custom Python driver scripts inherit from Hammer's `CLIDriver` class and allow users to inject custom TCL hooks, replace CAD flow steps, or remove unnecessary passes [vlsi/example-vlsi:38-61]().

```mermaid
classDiagram
    class CLIDriver {
        +main()
        +get_extra_par_hooks() List[HammerToolHookAction]
    }
    class ExampleDriver {
        +get_extra_par_hooks() List[HammerToolHookAction]
    }
    CLIDriver <|-- ExampleDriver : inherits
```

**Driver Class Hierarchy Diagram**

### Example Driver Implementation
In `vlsi/example-vlsi`, `ExampleDriver` overrides `get_extra_par_hooks()` to modify the Place & Route (Innovus or OpenROAD) step sequence [vlsi/example-vlsi:38-58]():
```python
class ExampleDriver(CLIDriver):
    def get_extra_par_hooks(self) -> List[HammerToolHookAction]:
        extra_hooks = [
            # Remove bump placement for non-flip-chip designs
            HammerTool.make_removal_hook("place_bumps"),
        ]
        return extra_hooks
```
Sources: [vlsi/example-vlsi:38-59]()

Sources: [vlsi/example-vlsi:1-61]()

## Initialization Script (`scripts/init-vlsi.sh`)

The `scripts/init-vlsi.sh` script prepares the environment by ensuring the Chipyard conda environment is active and initializing the required Hammer technology plugins as submodules [scripts/init-vlsi.sh:1-24]()`:
```bash
if [[ `basename $CONDA_PREFIX` != .conda-env ]]; then
    echo 'ERROR: Chipyard conda env not activated.'
    exit
fi

if [[ $1 != *asap7* ]] && [[ $1 != *sky130* ]]; then
    git submodule update --init --recursive vlsi/hammer-$1-plugin
    pip install -e vlsi/hammer-$1-plugin
fi
```
Sources: [scripts/init-vlsi.sh:1-24]()

Sources: [scripts/init-vlsi.sh:1-24]()

---

# Page: VLSI Tutorials

# VLSI Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VLSI/ASAP7-Tutorial.rst](docs/VLSI/ASAP7-Tutorial.rst)
- [docs/VLSI/Advanced-Usage.rst](docs/VLSI/Advanced-Usage.rst)
- [docs/VLSI/Basic-Flow.rst](docs/VLSI/Basic-Flow.rst)
- [docs/VLSI/Building-A-Chip.rst](docs/VLSI/Building-A-Chip.rst)
- [docs/VLSI/Hammer.rst](docs/VLSI/Hammer.rst)
- [docs/VLSI/Sky130-Commercial-Tutorial.rst](docs/VLSI/Sky130-Commercial-Tutorial.rst)
- [docs/VLSI/Sky130-OpenROAD-Tutorial.rst](docs/VLSI/Sky130-OpenROAD-Tutorial.rst)
- [docs/VLSI/index.rst](docs/VLSI/index.rst)
- [docs/_static/images/vlsi-openroad-klayout-drc.png](docs/_static/images/vlsi-openroad-klayout-drc.png)
- [docs/_static/images/vlsi-openroad-par-tinyrocketconfig.png](docs/_static/images/vlsi-openroad-par-tinyrocketconfig.png)
- [scripts/upgrade-vlsi.sh](scripts/upgrade-vlsi.sh)
- [vlsi/example-asap7.yml](vlsi/example-asap7.yml)
- [vlsi/example-design.yml](vlsi/example-design.yml)
- [vlsi/example-designs/sky130-commercial.yml](vlsi/example-designs/sky130-commercial.yml)
- [vlsi/example-designs/sky130-openroad-rockettile.yml](vlsi/example-designs/sky130-openroad-rockettile.yml)
- [vlsi/example-designs/sky130-openroad.yml](vlsi/example-designs/sky130-openroad.yml)
- [vlsi/example-designs/sky130-rocket.yml](vlsi/example-designs/sky130-rocket.yml)
- [vlsi/example-openroad.yml](vlsi/example-openroad.yml)
- [vlsi/example-sky130.yml](vlsi/example-sky130.yml)
- [vlsi/tutorial.mk](vlsi/tutorial.mk)

</details>



This page provides practical guidance for implementing Chipyard designs in silicon using various Process Design Kits (PDKs) and EDA tools. The tutorials walk through complete VLSI flows from RTL to GDS using Hammer, demonstrating different technology and tool combinations suitable for both open-source and commercial environments.

For general information about the Hammer integration with Chipyard, see [VLSI Flow](#8) and [Hammer Integration](#8.1).

## Purpose and Overview

The VLSI tutorials demonstrate how to run complete physical design flows on Chipyard designs using the Hammer framework. Each tutorial uses a simple configuration (usually `TinyRocketConfig`) to minimize tool runtime while illustrating key aspects of the flow. These tutorials cover:

1. Sky130 PDK with OpenROAD tools (completely open-source)
2. Sky130 PDK with commercial tools
3. ASAP7 PDK with commercial tools

The tutorials demonstrate the practical application of Hammer's separation of concerns philosophy, allowing you to switch between different technologies and tools while maintaining a consistent design methodology.

```mermaid
graph TD
    A["Chipyard VLSI Flow"] --> B["Hammer Framework"]
    B --> C["Technology Plugins"]
    B --> D["Tool Plugins"]
    
    C --> C1["Sky130 Plugin"]
    C --> C2["ASAP7 Plugin"]
    C --> C3["Other Tech Plugins"]
    
    D --> D1["Open-source Tools"]
    D --> D2["Commercial Tools"]
    
    D1 --> D1A["Yosys"]
    D1 --> D1B["OpenROAD"]
    D1 --> D1C["KLayout/Magic/Netgen"]
    
    D2 --> D2A["Genus/Innovus"]
    D2 --> D2B["VCS"]
    D2 --> D2C["Calibre"]
    
    A --> E["VLSI Tutorials"]
    E --> E1["Sky130 + OpenROAD"]
    E --> E2["Sky130 + Commercial"]
    E --> E3["ASAP7 + Commercial"]
```

Sources: [docs/VLSI/Sky130-OpenROAD-Tutorial.rst](), [docs/VLSI/Sky130-Commercial-Tutorial.rst](), [docs/VLSI/ASAP7-Tutorial.rst]()

## Hammer VLSI Flow Structure

All tutorials follow this general VLSI flow structure within the Hammer framework:

```mermaid
graph TD
    A["RTL Generation"] --> B["Synthesis"]
    B --> C["Place and Route"]
    C --> D1["DRC"]
    C --> D2["LVS"]
    C --> D3["Gate-level Simulation"]
    D3 --> E["Power Analysis"]
    
    B -- "netlist.v" --> C
    C -- "layout.gds" --> D1
    C -- "layout.gds, netlist.v" --> D2
    C -- "netlist.v, SDF" --> D3
    D3 -- "SAIF" --> E
    
    F["Hammer IR Configuration"] --> B
    F --> C
    F --> D1
    F --> D2
    F --> D3
    F --> E
    
    G["makefile buildfile"] --> A
    G --> B
    G --> C
    G --> D1
    G --> D2
    G --> D3
    G --> E
```

Sources: [docs/VLSI/Basic-Flow.rst](), [docs/VLSI/Hammer.rst]()

## Tutorial Project Structure

Each tutorial uses a similar file structure:

```mermaid
graph TD
    A["vlsi/"] --> B["Makefile, sim.mk, power.mk"]
    A --> C["build/"]
    A --> D["env.yml"]
    A --> E["example-vlsi-*"]
    A --> F["Configuration YAMLs"]
    A --> G["generated-src/"]
    
    F --> F1["example-sky130.yml"]
    F --> F2["example-openroad.yml / example-tools.yml"]
    F --> F3["example-design.yml"]
    
    C --> C1["syn-rundir/"]
    C --> C2["par-rundir/"]
    C --> C3["drc-rundir/"]
    C --> C4["lvs-rundir/"]
    
    E --> E1["example-vlsi-sky130"]
    E --> E2["example-vlsi"]
```

The key files and directories are:
- **Makefile, sim.mk, power.mk**: Integration of Hammer's build system into Chipyard
- **build/**: Output directory for tool runs, reports, and generated files
- **env.yml**: Tool environment configuration (paths, license servers)
- **example-vlsi-\***: Entry point scripts with hooks for customization
- **Configuration YAMLs**: Hammer IR files for design, technology, and tools
- **generated-src/**: Elaborated Chisel and FIRRTL designs

Sources: [docs/VLSI/Sky130-OpenROAD-Tutorial.rst](), [docs/VLSI/Sky130-Commercial-Tutorial.rst]()

## Sky130 + OpenROAD Tutorial

This tutorial demonstrates a fully open-source VLSI flow using the Sky130 PDK and OpenROAD toolchain [docs/VLSI/Sky130-OpenROAD-Tutorial.rst]().

### Prerequisites

- Python 3.9+ [docs/VLSI/Sky130-OpenROAD-Tutorial.rst]()
- OpenROAD flow tools:
  - Yosys 0.27+3 (synthesis) [docs/VLSI/Sky130-OpenROAD-Tutorial.rst]()
  - OpenROAD v2.0-7070-g0264023b6 (place-and-route) [docs/VLSI/Sky130-OpenROAD-Tutorial.rst]()
  - KLayout 0.28.5 (DEF to GDSII conversion, DRC) [docs/VLSI/Sky130-OpenROAD-Tutorial.rst]()
  - Magic 8.3.376 (DRC) [docs/VLSI/Sky130-OpenROAD-Tutorial.rst]()
  - NetGen 1.5.250 (LVS) [docs/VLSI/Sky130-OpenROAD-Tutorial.rst]()
- Sky130A PDK [docs/VLSI/Sky130-OpenROAD-Tutorial.rst]()
- Sram22 Sky130 SRAM macros [docs/VLSI/Sky130-OpenROAD-Tutorial.rst]()

Most prerequisites can be installed using conda: [docs/VLSI/Sky130-OpenROAD-Tutorial.rst]()

```shell
# channel settings
conda config --set channel_priority true
conda config --add channels defaults

# PDK and tools installation
conda create -c litex-hub --prefix ~/.conda-sky130 open_pdks.sky130a=1.0.457_0_g32e8f23
git clone https://github.com/rahulk29/sram22_sky130_macros ~/sram22_sky130_macros
conda create -c litex-hub --prefix ~/.conda-yosys yosys=0.27_4_gb58664d44
conda create -c litex-hub --prefix ~/.conda-openroad openroad=2.0_7070_g0264023b6
conda create -c litex-hub --prefix ~/.conda-klayout klayout=0.28.5_98_g87e2def28
conda create -c litex-hub --prefix ~/.conda-signoff magic=8.3.376_0_g5e5879c netgen=1.5.250_0_g178b172
```

### Initial Setup

From the Chipyard root with conda environment activated: [docs/VLSI/Sky130-OpenROAD-Tutorial.rst]()

```shell
./scripts/init-vlsi.sh sky130 openroad
cd vlsi
```

Edit `example-sky130.yml` to specify PDK and SRAM macro locations [docs/VLSI/Sky130-OpenROAD-Tutorial.rst]():

```yaml
# technology paths
technology.sky130.sky130A: ~/.conda-sky130/share/pdk/sky130A
technology.sky130.sram22_sky130_macros: ~/sram22_sky130_macros
```

Edit `example-openroad.yml` to specify tool binary paths (if not on PATH) [docs/VLSI/Sky130-OpenROAD-Tutorial.rst]():

```yaml
# tool binary paths
synthesis.yosys.yosys_bin: ~/.conda-yosys/bin/yosys
par.openroad.openroad_bin: ~/.conda-openroad/bin/openroad
par.openroad.klayout_bin: ~/.conda-klayout/bin/klayout
drc.klayout.klayout_bin: ~/.conda-klayout/bin/klayout
drc.magic.magic_bin: ~/.conda-signoff/bin/magic
lvs.netgen.netgen_bin: ~/.conda-signoff/bin/netgen
```

### Building the Design

```shell
make buildfile tutorial=sky130-openroad
```

This command:
- Elaborates the `TinyRocketConfig` design from Chisel to Verilog [docs/VLSI/Sky130-Commercial-Tutorial.rst]()
- Maps memories to SRAM macros [docs/VLSI/Sky130-Commercial-Tutorial.rst]()
- Generates Hammer build targets [docs/VLSI/Sky130-Commercial-Tutorial.rst]()

### Running the VLSI Flow

#### Synthesis

```shell
make syn tutorial=sky130-openroad
```

Results are in `build/syn-rundir/` [docs/VLSI/ASAP7-Tutorial.rst]().

#### Place-and-Route

```shell
make par tutorial=sky130-openroad
```

Results are in `build/par-rundir/` [docs/VLSI/ASAP7-Tutorial.rst](). To view the final layout: [docs/VLSI/Sky130-OpenROAD-Tutorial.rst]()

```shell
cd ./build/chipyard.harness.TestHarness.TinyRocketConfig-ChipTop/par-rundir
./generated-scripts/open_chip
```

Note: The conda OpenROAD package has the GUI disabled. For layout viewing, install OpenROAD from source [docs/VLSI/Sky130-OpenROAD-Tutorial.rst]().

Here's an example of the TinyRocketConfig layout generated with OpenROAD: [docs/VLSI/Sky130-OpenROAD-Tutorial.rst]()

![TinyRocketConfig in OpenROAD](docs/_static/images/vlsi-openroad-par-tinyrocketconfig.png)

#### DRC & LVS

```shell
make drc tutorial=sky130-openroad
./build/chipyard.harness.TestHarness.TinyRocketConfig-ChipTop/drc-rundir/generated-scripts/view_drc

make lvs tutorial=sky130-openroad
./build/chipyard.harness.TestHarness.TinyRocketConfig-ChipTop/lvs-rundir/generated-scripts/view_lvs
```

Sources: [docs/VLSI/Sky130-OpenROAD-Tutorial.rst]()

## Sky130 Commercial Tutorial

This tutorial uses the Sky130 PDK with commercial EDA tools [docs/VLSI/Sky130-Commercial-Tutorial.rst]().

### Prerequisites

- Python 3.9+ [docs/VLSI/Sky130-Commercial-Tutorial.rst]()
- Commercial EDA tools with licenses: [docs/VLSI/Sky130-Commercial-Tutorial.rst]()
  - Cadence Genus (synthesis) [docs/VLSI/Sky130-Commercial-Tutorial.rst]()
  - Cadence Innovus (place-and-route) [docs/VLSI/Sky130-Commercial-Tutorial.rst]()
  - Cadence Voltus (power analysis) [docs/VLSI/Sky130-Commercial-Tutorial.rst]()
  - Synopsys VCS (simulation) [docs/VLSI/Sky130-Commercial-Tutorial.rst]()
  - Mentor Calibre (DRC & LVS) [docs/VLSI/Sky130-Commercial-Tutorial.rst]()
- Sky130A PDK [docs/VLSI/Sky130-Commercial-Tutorial.rst]()
- Sram22 Sky130 SRAM macros [docs/VLSI/Sky130-Commercial-Tutorial.rst]()

### Initial Setup

From the Chipyard root with conda environment activated: [docs/VLSI/Sky130-Commercial-Tutorial.rst]()

```shell
./scripts/init-vlsi.sh sky130
cd vlsi
```

Edit `example-sky130.yml` to specify PDK and SRAM macro locations [docs/VLSI/Sky130-Commercial-Tutorial.rst]():

```yaml
# technology paths
technology.sky130.sky130A: ~/.conda-sky130/share/pdk/sky130A
technology.sky130.sram22_sky130_macros: ~/sram22_sky130_macros
```

### Building the Design

```shell
make buildfile tutorial=sky130-commercial
```

### Running the VLSI Flow

#### Synthesis

```shell
make syn tutorial=sky130-commercial
```

#### Place-and-Route

```shell
make par tutorial=sky130-commercial
```

View the layout in Innovus: [docs/VLSI/ASAP7-Tutorial.rst]()

```shell
./build/par-rundir/generated-scripts/open_chip
```

#### DRC & LVS

```shell
make drc tutorial=sky130-commercial
./build/chipyard.harness.TestHarness.TinyRocketConfig-ChipTop/drc-rundir/generated-scripts/view_drc

make lvs tutorial=sky130-commercial
./build/chipyard.harness.TestHarness.TinyRocketConfig-ChipTop/lvs-rundir/generated-scripts/view_lvs
```

#### Simulation and Power Analysis

```shell
# RTL simulation
make sim-rtl tutorial=sky130-commercial BINARY=$RISCV/riscv64-unknown-elf/share/riscv-tests/isa/rv64ui-p-simple

# Post-synthesis simulation
make sim-syn tutorial=sky130-commercial

# Post-P&R simulation
make sim-par tutorial=sky130-commercial

# Power analysis
make power-par tutorial=sky130-commercial
```

Append the `BINARY` parameter to use activity data from simulation for more accurate power analysis [docs/VLSI/Advanced-Usage.rst]().

Sources: [docs/VLSI/Sky130-Commercial-Tutorial.rst]()

## ASAP7 Tutorial

This tutorial uses the ASAP7 PDK with commercial EDA tools, suitable for academic research [docs/VLSI/ASAP7-Tutorial.rst]().

### Prerequisites

- Python 3.9+ [docs/VLSI/ASAP7-Tutorial.rst]()
- Commercial EDA tools with licenses (same as Sky130 Commercial) [docs/VLSI/ASAP7-Tutorial.rst]()
- ASAP7 PDK v1.7 [docs/VLSI/ASAP7-Tutorial.rst]()
- Encrypted Calibre decks tarball [docs/VLSI/ASAP7-Tutorial.rst]()

### Initial Setup

From the Chipyard root with conda environment activated: [docs/VLSI/ASAP7-Tutorial.rst]()

```shell
./scripts/init-vlsi.sh asap7
cd vlsi
```

Edit `example-asap7.yml` to specify PDK location: [docs/VLSI/ASAP7-Tutorial.rst]()

```yaml
technology.asap7.tarball_dir: /path/to/tarball/directory
technology.asap7.pdk_install_dir: /path/to/asap7/PDK  # if not in tarball_dir
```

### Building and Running the Flow

```shell
# Build design
make buildfile CONFIG=TinyRocketConfig

# Synthesis
make syn CONFIG=TinyRocketConfig

# Place-and-Route
make par CONFIG=TinyRocketConfig

# View layout
./build/par-rundir/generated-scripts/open_chip
./view_gds.py build/chipyard.harness.TestHarness.TinyRocketConfig/par-rundir/ChipTop.gds

# DRC & LVS
make drc CONFIG=TinyRocketConfig
make lvs CONFIG=TinyRocketConfig

# Simulation & Power
make sim-rtl CONFIG=TinyRocketConfig BINARY=$RISCV/riscv64-unknown-elf/share/riscv-tests/isa/rv32ui-p-simple
make power-par CONFIG=TinyRocketConfig
```

Sources: [docs/VLSI/ASAP7-Tutorial.rst]()

## Configuration System

Hammer uses YAML/JSON configuration files that separate design, technology, and tool concerns [docs/VLSI/Hammer.rst]().

```mermaid
graph LR
    A["Hammer IR Configuration"] --> B["Design Configuration"]
    A --> C["Technology Configuration"]
    A --> D["Tool Configuration"]
    A --> E["Environment Configuration"]
    
    B --> B1["example-design.yml"]
    C --> C1["example-sky130.yml"]
    C --> C2["example-asap7.yml"]
    D --> D1["example-openroad.yml"]
    D --> D2["example-tools.yml"]
    E --> E1["env.yml"]
    
    F["Make buildfile"] --> G["Hammer Execution"]
    B1 --> F
    C1 --> F
    D1 --> F
    E1 --> F
    
    G --> H1["Synthesis"]
    G --> H2["Place-and-Route"]
    G --> H3["DRC/LVS"]
    G --> H4["Simulation"]
    G --> H5["Power Analysis"]
```

### Key Configuration Files

1. **Environment Configuration** (`env.yml`): Tool paths and license servers [docs/VLSI/Basic-Flow.rst]()
2. **Technology Configuration** (`example-sky130.yml`, `example-asap7.yml`): PDK paths, layer stack, standard cells [docs/VLSI/Basic-Flow.rst]()
3. **Tool Configuration** (`example-openroad.yml`, `example-tools.yml`): Tool selection and parameters [docs/VLSI/Basic-Flow.rst]()
4. **Design Configuration** (`example-design.yml`): Design-specific settings like floorplan and pin placement [docs/VLSI/Basic-Flow.rst]()

Sources: [docs/VLSI/Hammer.rst](), [docs/VLSI/Basic-Flow.rst]()

## VLSI Flow Control

Hammer provides fine-grained control over the VLSI flow steps [docs/VLSI/Advanced-Usage.rst]():

```shell
# Run until extraction step
make par HAMMER_EXTRA_ARGS="--stop_after_step extraction"

# Continue from extraction step
make redo-par HAMMER_EXTRA_ARGS="--start_before_step extraction"

# Run only floorplanning
make redo-par HAMMER_EXTRA_ARGS="--only_step floorplan_design"

# Override configuration
make redo-par HAMMER_EXTRA_ARGS="--only_step floorplan_design -p my_overrides.yml"
```

Available flow control options [docs/VLSI/Advanced-Usage.rst]():
- `--start_before_step`: Start at a specific step
- `--start_after_step`: Start after a specific step
- `--stop_after_step`: Stop after a specific step
- `--only_step`: Run only a specific step

The `redo-` prefix to make targets (e.g., `redo-par`, `redo-syn`) breaks dependency tracking to re-run only the specified action [docs/VLSI/Advanced-Usage.rst]().

Sources: [docs/VLSI/Sky130-OpenROAD-Tutorial.rst](), [docs/VLSI/Sky130-Commercial-Tutorial.rst](), [docs/VLSI/Advanced-Usage.rst]()

## Customizing the VLSI Flow

### Entry Script Hooks

The `example-vlsi-*` scripts include placeholders for hooks to customize tool behavior [docs/VLSI/Sky130-OpenROAD-Tutorial.rst]():

```python
def get_extra_par_hooks(self):
    hooks = []
    # Pre-hook for floorplanning
    hooks.append(self.make_pre_hook("floorplan_design", my_floorplan_hook))
    # Post-hook for power straps
    hooks.append(self.make_post_hook("power_straps", my_power_straps_hook))
    return hooks
```

Hooks can insert custom TCL commands or modify parameters at specific points in the flow [docs/VLSI/Sky130-OpenROAD-Tutorial.rst]().

### Hierarchical Design

For large designs, Hammer supports hierarchical physical design [docs/VLSI/Basic-Flow.rst]():

```yaml
vlsi.inputs.hierarchical.top_module: "ChipTop"
vlsi.inputs.hierarchical.mode: "manual"
vlsi.inputs.hierarchical.manual_modules:
  - ChipTop:
    - RocketTile
    - InclusiveCache
  - RocketTile:
    - Gemmini
```

This approach runs the physical design flow on sub-modules separately before integrating them at the top level [docs/VLSI/Basic-Flow.rst]().

Sources: [docs/VLSI/Basic-Flow.rst]()

## Advanced Usage

### Alternative RTL Flows

Hammer can be used with custom Verilog designs instead of Chipyard-generated RTL [docs/VLSI/Advanced-Usage.rst]():

```shell
make buildfile CUSTOM_VLOG="your_file1.v your_file2.v" VLSI_TOP="your_top_module"
```

### VLSI Tool Upgrades

To upgrade Hammer or specific plugins to their latest versions [docs/VLSI/Advanced-Usage.rst]():

```shell
# Upgrade specific plugins
./scripts/upgrade-vlsi.sh <pattern>

# Upgrade all plugins and Hammer
./scripts/upgrade-vlsi.sh
```

### Simulation and Power Analysis

Advanced simulation and power targets [docs/VLSI/Advanced-Usage.rst]():

```shell
# Debug simulation with waveform dumping
make sim-rtl-debug
make sim-syn-debug
make sim-par-debug

# Timing-annotated simulation
make sim-syn-timing-debug
make sim-par-timing-debug

# Power analysis using simulation activity
make power-syn BINARY=/path/to/binary.riscv
make power-par BINARY=/path/to/binary.riscv
```

Sources: [docs/VLSI/Advanced-Usage.rst](), [scripts/upgrade-vlsi.sh]()

## Further Documentation

For more information:
- Hammer documentation: https://hammer-vlsi.readthedocs.io/
- Sky130 plugin documentation: https://github.com/ucb-bar/hammer/blob/master/hammer/technology/sky130
- OpenROAD plugin documentation: https://github.com/ucb-bar/hammer/blob/master/hammer/par/openroad

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature-request.yml](.github/ISSUE_TEMPLATE/feature-request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/scripts/build-zephyr.sh](.github/scripts/build-zephyr.sh)
- [.mergify.yml](.mergify.yml)
- [dockerfiles/Dockerfile](dockerfiles/Dockerfile)
- [dockerfiles/README.md](dockerfiles/README.md)
- [scripts/check-tracegen.sh](scripts/check-tracegen.sh)
- [scripts/entrypoint.sh](scripts/entrypoint.sh)

</details>



The Continuous Integration (CI) and deployment infrastructure for Chipyard automates code verification, dependency management, artifact caching, container image generation, and release workflows. This parent page provides a high-level overview of the CI/CD pipeline components. 

For detailed technical documentation, refer to the following child pages:
- [Workflows & CI Scripts](#9.1) — Details of `.github/workflows` jobs, caching, conda env setup, and helper scripts used in CI.
- [Contributing & Release Process](#9.2) — Branching policy, submodule bumping, changelog, licensing, and git hooks.

Sources: [dockerfiles/Dockerfile:1-17](), [.github/workflows/chipyard-run-tests.yml:1-12]()

---

## CI Architecture Overview

The Chipyard CI pipeline coordinates automated checks across pull requests, weekly scheduled full-flow runs, and release branches. It combines GitHub Actions workflows with containerized environments, automated dependency updaters, and merge automation to guarantee framework stability across hardware generators and software toolchains.

```mermaid
flowchart TD
    subgraph "CI Automation Architecture"
        PR[Pull Request] --> GHA["GitHub Actions Workflows (.github/workflows/)"]
        Submodules[".gitmodules / Submodules"] --> Dependabot[".github/dependabot.yml"]
        MergedPR[Merged PR with 'Please Backport'] --> Mergify[".mergify.yml"]
        
        GHA --> Tests["Run Tests & Build RTL"]
        GHA --> Docker["dockerfiles/Dockerfile"]
        Dependabot -->|Weekly Bumps| SubmodulePR["Submodule Bumps"]
        Mergify -->|Automated Backport| ReleaseBranch["Release Branches (e.g. 1.6.x)"]
    end
```

Sources: [.github/workflows/chipyard-run-tests.yml:1-12](), [.github/dependabot.yml:1-32](), [.mergify.yml:1-24]()

---

## Docker Images & Containerization

To ensure reproducible builds across GitHub Actions runners and local developer setups, Chipyard provides container build specifications in `dockerfiles/Dockerfile` and documentation in `dockerfiles/README.md`. 

The build pipeline relies on a multi-stage architecture (`base` and `base-with-tools`) that installs host dependencies, bootstraps Miniforge conda environments, compiles RISC-V toolchains via `build-setup.sh`, and invokes `scripts/entrypoint.sh` to configure environment variables on container startup.

```mermaid
flowchart LR
    subgraph "Docker Build Stages"
        Base["ubuntu:24.04 (Dockerfile:7)"] -->|"Apt Dependencies & Conda"| BaseStage["base Stage (Dockerfile:7)"]
        BaseStage -->|"build-setup.sh riscv-tools"| ToolsStage["base-with-tools Stage (Dockerfile:89)"]
        ToolsStage -->|"entrypoint.sh"| Entry["Container Runtime (dockerfiles/Dockerfile:152)"]
    end
```

Sources: [dockerfiles/Dockerfile:1-156](), [dockerfiles/README.md:1-24](), [scripts/entrypoint.sh:1-8]()

---

## Dependency Management & Automation

Chipyard utilizes automated bots to manage external dependencies and backports:

* **Dependabot (`.github/dependabot.yml`)**: Configured to run weekly package-ecosystem updates for Git submodules (such as `sims/firesim`, `software/firemarshal`, `toolchains/riscv-tools/riscv-isa-sim`, and others) and GitHub Actions dependencies [.github/dependabot.yml:1-32]().
* **Mergify (`.mergify.yml`)**: Automatically backports merged PRs from `main` to the latest minor release branch (e.g., `1.6.x`) when labeled with `"Please Backport"` [.mergify.yml:1-24]().

Sources: [.github/dependabot.yml:1-32](), [.mergify.yml:1-24]()

---

## Issue & Pull Request Templates

Issue and PR management are standardized through templates located under `.github/ISSUE_TEMPLATE/` and `.github/PULL_REQUEST_TEMPLATE.md`. 

The pull request template enforces strict contributor checklists, impact classification (RTL, software, build system), and specific changelog labels (`changelog:added`, `changelog:changed`, `changelog:fixed`, `changelog:removed`, `changelog:omit`) [.github/PULL_REQUEST_TEMPLATE.md:1-40](). It also provides CI control flags such as `ci:fpga-deploy`, `ci:local-fpga-buildbitstream-deploy`, and `ci:disable` to customize workflow behavior per PR [.github/PULL_REQUEST_TEMPLATE.md:47-53]().

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-53](), [.github/ISSUE_TEMPLATE/feature-request.yml:1-27]()

---

## Child Pages

For detailed information on specific CI/CD topics, see the following sub-pages:
- [Workflows & CI Scripts](#9.1) — Details of `.github/workflows` jobs, caching, conda env setup, and helper scripts used in CI.
- [Contributing & Release Process](#9.2) — Branching policy, submodule bumping, changelog, licensing, and git hooks.

---

# Page: Workflows & CI Scripts

# Workflows & CI Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ctags](.ctags)
- [.ctagsignore](.ctagsignore)
- [.github/.gitignore](.github/.gitignore)
- [.github/firesim-bitstream-templates/au250/config_build.yaml](.github/firesim-bitstream-templates/au250/config_build.yaml)
- [.github/firesim-bitstream-templates/au250/config_runtime.yaml](.github/firesim-bitstream-templates/au250/config_runtime.yaml)
- [.github/firesim-bitstream-templates/vcu118/config_build.yaml](.github/firesim-bitstream-templates/vcu118/config_build.yaml)
- [.github/scripts/build-zephyr.sh](.github/scripts/build-zephyr.sh)
- [scripts/check-tracegen.sh](scripts/check-tracegen.sh)
- [scripts/gen-tags.sh](scripts/gen-tags.sh)

</details>



This page details the continuous integration (CI) infrastructure, GitHub Actions workflows, supporting helper scripts, build automation routines, and FireSim bitstream configuration templates used within the Chipyard repository.

---

## 1. Zephyr Software CI Build Script

The script `[.github/scripts/build-zephyr.sh]()` automates the setup and compilation of Zephyr RTOS samples targeting Chipyard configurations within the CI environment. It verifies that the RISC-V toolchain environment is correctly sourced before initializing submodules and invoking the `west` meta-tool.

### Execution Flow

The script executes the following key phases:
1. Validates the existence of the `RISCV` environment variable [`.github/scripts/build-zephyr.sh:7-10]`.
2. Initializes the Zephyr submodule if not already present [`.github/scripts/build-zephyr.sh:12]`.
3. Sets up the workspace using `west init` and configures the manifest file to `west-riscv.yml` [`.github/scripts/build-zephyr.sh:15-18]`.
4. Exports cross-compilation variables (`ZEPHYR_BASE`, `ZEPHYR_TOOLCHAIN_VARIANT`, and `CROSS_COMPILE`) pointing to the toolchain binaries [`.github/scripts/build-zephyr.sh:21-23]`.
5. Builds the target sample project via `west build` [`.github/scripts/build-zephyr.sh:25]`.

```mermaid
title "Zephyr Build Workflow Execution Flow"
graph TD
    subgraph "Environment Validation"
        A["check_riscv_env[.github/scripts/build-zephyr.sh:7-10]"] --> B["init_submodule[.github/scripts/build-zephyr.sh:12]"]
    end
    subgraph "West Initialization"
        B --> C["west_init[.github/scripts/build-zephyr.sh:15-17]"]
        C --> D["west_config[.github/scripts/build-zephyr.sh:18]"]
        D --> E["west_update[.github/scripts/build-zephyr.sh:19]"]
    end
    subgraph "Compilation"
        E --> F["export_toolchain_vars[.github/scripts/build-zephyr.sh:21-23]"]
        F --> G["west_build[.github/scripts/build-zephyr.sh:25]"]
    end
```
*Sources: [.github/scripts/build-zephyr.sh:1-25]()*

---

## 2. Trace Generation and Verification Flow

Chipyard utilizes automated trace checking scripts like `[scripts/check-tracegen.sh]()` to validate memory consistency models (such as WMO) against architectural simulation traces. Because several heritage tools depend on Python 2, the script incorporates automated syntax migration.

### Trace Check Pipeline

The script performs the following actions:
1. Resolves paths to `tools/axe` and `generators/rocket-chip` [scripts/check-tracegen.sh:6-7].
2. Sets up a temporary scratch directory with an exit trap for cleanup [scripts/check-tracegen.sh:9-10].
3. Employs `2to3` (`run_2to3`) to convert older helper utilities like `toaxe.py` and `axe-shrink.py` into Python 3 compatible scripts [scripts/check-tracegen.sh:17-34].
4. Cleans and processes trace output logs, feeding them into `toaxe.py` and checking compliance via `axe check wmo` [scripts/check-tracegen.sh:38-46].

```mermaid
title "Trace Generation Verification Pipeline"
graph TD
    subgraph "Initialization"
        H1["mktemp_setup[scripts/check-tracegen.sh:9-10]"] --> H2["run_2to3[scripts/check-tracegen.sh:17-29]"]
    end
    subgraph "Python Conversion"
        H2 --> H3["convert_toaxe[scripts/check-tracegen.sh:32]"]
        H2 --> H4["convert_axe_shrink[scripts/check-tracegen.sh:34]"]
    end
    subgraph "Validation"
        H3 --> H5["filter_trace[scripts/check-tracegen.sh:38-43]"]
        H5 --> H6["run_axe_check[scripts/check-tracegen.sh:45-46]"]
        H6 --> H7{"result == OK?"}
        H7 -- "Yes" --> H8["success"]
        H7 -- "No" --> H9["run_axe_shrink[scripts/check-tracegen.sh:49]"]
    end
```
*Sources: [scripts/check-tracegen.sh:1-52]()*

---

## 3. FireSim Bitstream Generation Templates

Continuous integration workflows for FPGA-accelerated simulations rely on pre-configured FireSim templates located under `.github/firesim-bitstream-templates/`. These directory structures govern build farms, target designs, and runtime execution parameters for boards such as the Xilinx Alveo U250 and Xilinx VCU118.

### Build and Runtime Configuration Mapping

The templates define specific build recipes and design targets (such as single-core Rocket, BOOM, Gemmini, and Saturn vector configurations) as mapped below:

```mermaid
title "FireSim Bitstream Template Architecture"
graph TD
    subgraph "Alveo U250 Templates"
        T1[".github/firesim-bitstream-templates/au250/config_build.yaml"] -->|Defines Farms & Builds| B1["alveo_u250_firesim_rocket_singlecore_no_nic[.github/firesim-bitstream-templates/au250/config_build.yaml:40]"]
        T1 -->|Defines AGFIs| B2["alveo_u250_firesim_boom_singlecore_no_nic[.github/firesim-bitstream-templates/au250/config_build.yaml:43]"]
        T2[".github/firesim-bitstream-templates/au250/config_runtime.yaml"] -->|Sets Run Parameters| R1["target_config[.github/firesim-bitstream-templates/au250/config_runtime.yaml:40-59]"]
    end
    subgraph "VCU118 Templates"
        T3[".github/firesim-bitstream-templates/vcu118/config_build.yaml"] -->|Defines VCU118 Builds| V1["xilinx_vcu118_firesim_rocket_singlecore_4GB_no_nic[.github/firesim-bitstream-templates/vcu118/config_build.yaml:30]"]
    end
```
*Sources: [.github/firesim-bitstream-templates/au250/config_build.yaml:1-61](), [.github/firesim-bitstream-templates/au250/config_runtime.yaml:1-105](), [.github/firesim-bitstream-templates/vcu118/config_build.yaml:1-39]()*

---

## 4. Repository Maintenance and Helper Scripts

Chipyard includes scripts to assist developers and CI pipelines with repository maintenance, such as code navigation tag generation.

### Ctags Generation Utility

The `[scripts/gen-tags.sh]()` script acts as an Exuberant Ctags wrapper targeting Scala, C, C++, and Python source files across submodules:
* Excludes build directories, simulation outputs, and conda environments as dictated by `[.ctagsignore]()` [`.ctagsignore:1-6`].
* Applies custom Scala regex rules and type mappings defined in `[.ctags]()` to properly index traits, case classes, objects, and methods [`.ctags:1-14`].
* Invokes `ctags -R` with language-specific filters [scripts/gen-tags.sh:17].

```mermaid
title "Ctags Generation Control Flow"
graph TD
    S1["gen-tags.sh[scripts/gen-tags.sh:17]"] --> S2["ctags_engine"]
    S2 --> S3["exclude_filters[.ctagsignore:1-6]"]
    S2 --> S4["scala_regex_rules[.ctags:4-12]"]
    S2 --> S5["tags_output_file"]
```
*Sources: [.ctags:1-13](), [.ctagsignore:1-5](), [scripts/gen-tags.sh:1-17]()*

---

# Page: Contributing & Release Process

# Contributing & Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ciignore](.ciignore)
- [.githooks/ignore-certain-dirs-commit-msg](.githooks/ignore-certain-dirs-commit-msg)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/Generators/Rocket-Chip.rst](docs/Generators/Rocket-Chip.rst)
- [docs/_static/css/custom.css](docs/_static/css/custom.css)
- [docs/index.rst](docs/index.rst)
- [docs/public/favicon/apple-touch-icon.png](docs/public/favicon/apple-touch-icon.png)
- [docs/public/favicon/favicon-96x96.png](docs/public/favicon/favicon-96x96.png)
- [docs/public/favicon/favicon.ico](docs/public/favicon/favicon.ico)
- [scripts/add-githooks.sh](scripts/add-githooks.sh)
- [tests/accum.c](tests/accum.c)
- [tests/charcount.c](tests/charcount.c)
- [tests/rocc.h](tests/rocc.h)

</details>



## Purpose and Scope
This page details the contributor guidelines, branching models, submodule dependency policies, release procedures, licensing frameworks, and git automation hooks used within the Chipyard framework. Maintaining rigid standards across these areas ensures stable core generator integration (such as Rocket Chip and BOOM), reproducible simulation environments, and traceable changes across submodules.

Sources: [`CONTRIBUTING.md:1-9`](), [`CHANGELOG.md:1-10`](), [`LICENSE:1-30`]()

---

## 1. Branch Management & Policies

Chipyard utilizes a centralized pull-request workflow centered around the main repository hosted at `ucb-bar/chipyard`. 

* **The `main` Branch**: Acts as the pre-release, non-stable integration branch containing the latest frontend, RTL, and toolchain features. Direct commits to `main` are prohibited; all modifications must enter via Pull Requests (PRs) [CONTRIBUTING.md:6]().
* **Tags and Releases**: Official releases are marked by specific tags or tagged release branches (`github.com/ucb-bar/chipyard` tags) [CONTRIBUTING.md:7]().
* **Dependency Submodules**: External submodules (such as `firesim`, `riscv-boom`, `rocket-chip`) must point their `master` or `main` branches to the specific commits submoduled in `ucb-bar/chipyard` `main` [CONTRIBUTING.md:8]().

```mermaid
graph TD
    Developer["Developer Workspace"] -->|Creates PR| MainBranch["ucb-bar/chipyard:main"]
    MainBranch -->|CI Validation & Review| MergePR["Merge to main"]
    MergePR -->|Periodic Release| TaggedRelease["Official Tagged Release"]
    TaggedRelease -->|Pins Submodules| Submodules["External Submodules (rocket-chip, boom, firesim)"]

    subgraph "Code Entity Space"
      MainBranch
      MergePR
      TaggedRelease
      Submodules
    end
```
*Sources: [`CONTRIBUTING.md:1-9`]*

---

## 2. Release Process & Changelog

Chipyard follows structured release schedules (e.g., a 3-4 month pace) adhering to the Keep a Changelog format [CHANGELOG.md:3-9](). Releases compile major hardware, software, toolchain, and documentation features.

### Changelog Categories
Every release entry under `CHANGELOG.md` partitions updates into:
* **Major Features**: High-level platform additions (e.g., AWS F2 FireSim support, Chisel 7 support, modular "lite" builds) [CHANGELOG.md:11-20]().
* **Added**: Specific contributor contributions, submodules, or config integrations [CHANGELOG.md:22-47]().
* **Changed**: Refactoring of build systems, dependency updates, or script modifications [CHANGELOG.md:48-75]().
* **Fixed**: Bug fixes, regression patches, and simulation accuracy improvements [CHANGELOG.md:76-98]().

Sources: [`CHANGELOG.md:1-103`]()

---

## 3. Submodule Bumping & Dependency Management

Because Chipyard integrates numerous decoupled subprojects, bumping and dependency management follow strict synchronization rules. Submodules such as `rocket-chip`, `riscv-boom`, `testchipip`, `gemmini`, and `riscv-spike-devices` are bumped concurrently to maintain API compatibility across Chisel, FIRRTL, and TileLink interfaces [CHANGELOG.md:55](). 

* **Modular Builds**: Recent versions introduce support for "lite" builds with a minimal subset of submodules, allowing developers to omit heavy accelerators or verification targets if unneeded [CHANGELOG.md:15](), [CHANGELOG.md:50]().
* **Lockfiles & Toolchains**: Conda environment lockfiles and sysroot submodules are updated alongside compiler changes to guarantee binary compatibility across GCC, LLVM, and VCS/Verilator simulation toolchains [CHANGELOG.md:87-89]().

Sources: [`CHANGELOG.md:15-55`]()

---

## 4. Licensing & Copyright

Chipyard and its core components are distributed under the **BSD 3-Clause License**, protecting the intellectual property of the Regents of the University of California while allowing open-source and commercial downstream usage [LICENSE:1-29]().

* **Copyright Holder**: Copyright (c) 2017-2020, The Regents of the University of California (Regents) [LICENSE:3]().
* **Conditions**: Redistributions of source code must retain the original copyright notice, disclaimer conditions, and limitation of liability clauses [LICENSE:9-29]().

Sources: [`LICENSE:1-30`]()

---

## 5. Git Hooks & CI Automation

Chipyard includes auxiliary git hooks to automate commit-msg formatting and bypass redundant CI pipelines for documentation-only or ignored path updates.

### Hook Implementation: `ignore-certain-dirs-commit-msg`
The script `.githooks/ignore-certain-dirs-commit-msg` checks staged files against patterns specified in `.ciignore`. If all modified files match the blocklist, the commit message is automatically prefixed with `[skip ci]`.

```mermaid
graph TD
    Start[.githooks/ignore-certain-dirs-commit-msg] --> CheckCiIgnore{".ciignore exists?"}
    CheckCiIgnore -->|No| ExitHook[Exit Hook]
    CheckCiIgnore -->|Yes| ReadChanges["Read git diff --cached into changes[]"]
    ReadChanges --> LoadBlocklist["Load .ciignore into blocklist[]"]
    LoadBlocklist --> FilterChanges["Filter out blocklist patterns from changes[]"]
    FilterChanges --> CheckRemaining{"changes[] length > 0?"}
    CheckRemaining -->|Yes| ExitHook
    CheckRemaining -->|No| PrependMsg["sed -i '1s/^/[skip ci] /' commit_msg"]

    subgraph "Code Entity Space"
      Start
      ReadChanges
      LoadBlocklist
      FilterChanges
      PrependMsg
    end
```
*Sources: [.githooks/ignore-certain-dirs-commit-msg:1-31]()*

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [common.mk](common.mk)
- [docs/Chipyard-Basics/Development-Ecosystem.rst](docs/Chipyard-Basics/Development-Ecosystem.rst)
- [docs/Generators/Rocket-Chip.rst](docs/Generators/Rocket-Chip.rst)
- [docs/Tools/Chisel.rst](docs/Tools/Chisel.rst)
- [docs/Tools/FIRRTL.rst](docs/Tools/FIRRTL.rst)
- [docs/_static/css/custom.css](docs/_static/css/custom.css)
- [docs/index.rst](docs/index.rst)
- [docs/public/favicon/apple-touch-icon.png](docs/public/favicon/apple-touch-icon.png)
- [docs/public/favicon/favicon-96x96.png](docs/public/favicon/favicon-96x96.png)
- [docs/public/favicon/favicon.ico](docs/public/favicon/favicon.ico)
- [generators/chipyard/src/main/scala/DigitalTop.scala](generators/chipyard/src/main/scala/DigitalTop.scala)
- [generators/chipyard/src/main/scala/config/AbstractConfig.scala](generators/chipyard/src/main/scala/config/AbstractConfig.scala)
- [generators/chipyard/src/main/scala/config/ChipConfigs.scala](generators/chipyard/src/main/scala/config/ChipConfigs.scala)
- [generators/chipyard/src/main/scala/config/ChipletConfigs.scala](generators/chipyard/src/main/scala/config/ChipletConfigs.scala)
- [generators/chipyard/src/main/scala/config/PeripheralDeviceConfigs.scala](generators/chipyard/src/main/scala/config/PeripheralDeviceConfigs.scala)
- [generators/chipyard/src/main/scala/config/RocketConfigs.scala](generators/chipyard/src/main/scala/config/RocketConfigs.scala)
- [generators/chipyard/src/main/scala/example/FlatTestHarness.scala](generators/chipyard/src/main/scala/example/FlatTestHarness.scala)
- [generators/chipyard/src/main/scala/harness/HarnessBinders.scala](generators/chipyard/src/main/scala/harness/HarnessBinders.scala)
- [generators/chipyard/src/main/scala/harness/MultiHarnessBinders.scala](generators/chipyard/src/main/scala/harness/MultiHarnessBinders.scala)
- [sims/common-sim-flags.mk](sims/common-sim-flags.mk)
- [sims/vcs/Makefile](sims/vcs/Makefile)
- [sims/vcs/vcs.mk](sims/vcs/vcs.mk)
- [sims/verilator/Makefile](sims/verilator/Makefile)
- [sims/xcelium/Makefile](sims/xcelium/Makefile)
- [sims/xcelium/xcelium.mk](sims/xcelium/xcelium.mk)
- [variables.mk](variables.mk)
- [vlsi/Makefile](vlsi/Makefile)
- [vlsi/example-tech.yml](vlsi/example-tech.yml)
- [vlsi/example-tools.yml](vlsi/example-tools.yml)
- [vlsi/power.mk](vlsi/power.mk)
- [vlsi/sim.mk](vlsi/sim.mk)

</details>



This wiki page provides formal technical definitions, architectural context, and codebase pointers for key Chipyard-specific terms, jargon, abbreviations, and frameworks. It serves as a reference manual for understanding the interactions between Chisel, Rocket Chip, FireSim, Hammer, and supporting subprojects within the Chipyard repository.

---

## 1. Hardware Construction & Compilation Languages

### Chisel
An open-source Hardware Construction Language (HCL) embedded in Scala that modernizes hardware design and generation [README.md:17-18](). Chisel compiles into FIRRTL, enabling advanced parameterization, object-oriented hardware design, and functional generation of complex RTL.
- **Code Entity**: `chisel3._` [generators/chipyard/src/main/scala/DigitalTop.scala:3-3]()
- **Sources**: [README.md:17-18](), [generators/chipyard/src/main/scala/DigitalTop.scala:3-3]()

### FIRRTL (Flexible Intermediate Representation for RTL)
An intermediate representation compiler infrastructure and language designed specifically for digital hardware. Chisel code lowers into FIRRTL, which undergoes optimization and transformation passes before being translated into Verilog or lowering targets.
- **Sources**: [README.md:78-78]()

### firtool
The primary MLIR-based FIRRTL compiler binary provided by the CIRCT (MLIR-based CIRCT compiler infrastructure) project. It replaces the legacy Scala-based `firrtl` compiler, lowering FIRRTL directly into synthesizable Verilog, memory configuration files, and annotation JSONs.
- **Code Entity**: `FIRTOOL_BIN` [variables.mk:30-30]()
- **Sources**: [common.mk:19-32](), [variables.mk:30-30]()

---

## 2. Configuration & SoC Generation Frameworks

### CDE (Configurable Design Ecosystem)
The configuration library (`org.chipsalliance.cde.config`) used by Rocket Chip and Chipyard to parameterize hardware designs. CDE allows hierarchical, modular modification of SoC parameters using Scala `Config` classes combined via sequence concatenation (`++`).
- **Code Entity**: `org.chipsalliance.cde.config.Config` [generators/chipyard/src/main/scala/config/RocketConfigs.scala:3-3]()
- **Sources**: [generators/chipyard/src/main/scala/config/RocketConfigs.scala:1-14]()

### Diplomacy
A parameter negotiation and address-map allocation framework built into Rocket Chip. Diplomacy enables decoupled hardware components (LazyModules) to dynamically negotiate bus widths, protocols, clock domains, and memory-mapped address ranges at elaboration time before hardware generation.
- **Code Entity**: `freechips.rocketchip.diplomacy.LazyModule` [generators/chipyard/src/main/scala/harness/HarnessBinders.scala:9-9]()
- **Sources**: [generators/chipyard/src/main/scala/harness/HarnessBinders.scala:9-9]()

### TileLink
An open-source, cache-coherent, on-chip interconnect standard defined by Rocket Chip. TileLink supports multiple conformance levels (TL-UL for Uncached Lightweight, TL-UH for Uncached Header, and TL-C for Cached) to facilitate high-throughput communication between tiles, buses, memory controllers, and MMIO peripherals.
- **Sources**: [README.md:17-19]()

---

## 3. Interface & Harness Abstractions

### IOBinder
A mechanism in Chipyard that maps digital IO bundles from the core system (`DigitalTop`) to top-level ASIC or FPGA ports (`ChipTop`), automatically instantiating physical pad cells (`IOCells`) when targeting silicon or punch-through ports when targeting emulation.
- **Code Entity**: `chipyard.iobinders` [generators/chipyard/src/main/scala/config/AbstractConfig.scala:44-67]()
- **Sources**: [generators/chipyard/src/main/scala/config/AbstractConfig.scala:40-68]()

### HarnessBinder
A mechanism in Chipyard that inspects top-level IO ports and instantiates appropriate simulation drivers, memory models, or interface adapters (e.g., `SimDRAM`, `UARTAdapter`) inside the test harness (`TestHarness`).
- **Code Entity**: `chipyard.harness.HarnessBinders` [generators/chipyard/src/main/scala/harness/HarnessBinders.scala:30-30]()
- **Sources**: [generators/chipyard/src/main/scala/harness/HarnessBinders.scala:30-42]()

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["SoCBusBundle"] --> B["IOBinder"]
        B --> C["ChipTopPort"]
        C --> D["HarnessBinder"]
        D --> E["TestHarnessSimModel"]
    end
    subgraph "CodeEntitySpace"
        F["DigitalTop"] --> G["IOBinders"]
        G --> H["ChipTop"]
        H --> I["HarnessBinders"]
        I --> J["TestHarness"]
    end
    A -.-> F
    B -.-> G
    C -.-> H
    D -.-> I
    E -.-> J
```
*Sources: [generators/chipyard/src/main/scala/DigitalTop.scala:16-46](), [generators/chipyard/src/main/scala/harness/HarnessBinders.scala:30-42]() *

### PRCI (Power, Reset, Clock, Interrupt)
The clock generation, distribution, and reset management subsystem in Chipyard. It handles asynchronous clock domain crossings, PLL configurations, clock gating, and reset synchronization across the SoC (`HasChipyardPRCI`).
- **Code Entity**: `chipyard.clocking.HasChipyardPRCI` [generators/chipyard/src/main/scala/DigitalTop.scala:35-35]()
- **Sources**: [generators/chipyard/src/main/scala/DigitalTop.scala:35-35]()

### RoCC (Rocket Custom Coprocessor)
A standardized decoupled coprocessor interface for Rocket Chip and BOOM cores that allows tightly-coupled custom accelerators to share the core's register file, load/store queue, and memory subsystem.
- **Sources**: [README.md:17-20]()

---

## 4. Chip-to-Chip & Host Communication

### SerialTL (Serial TileLink)
A serialization protocol and physical layer wrapper (`testchipip.serdes.SerialTL`) that serializes TileLink requests and responses over narrow physical links. It enables multi-chip communication, chiplet topologies, and off-chip memory access.
- **Code Entity**: `testchipip.serdes.SerialTL` [generators/chipyard/src/main/scala/config/AbstractConfig.scala:74-79]()
- **Sources**: [generators/chipyard/src/main/scala/config/AbstractConfig.scala:74-79]()

### TSI (Test Serial Interface)
A simple host-to-target communication protocol used to load binaries into simulated or emulated physical memory, control execution, and inspect core states via a serial link (often layered over SerialTL or UART).
- **Code Entity**: `testchipip.tsi.TSI` [generators/chipyard/src/main/scala/harness/HarnessBinders.scala:17-17]()
- **Sources**: [generators/chipyard/src/main/scala/harness/HarnessBinders.scala:17-17]()

### CTC (Chipyard Test Controller / Chip-to-Chip)
An auxiliary link interface (`testchipip.ctc.CTCBridgeIO`) that provides control and status channels for multi-chip bringup and inter-chip communication bridges.
- **Code Entity**: `testchipip.ctc.CTCBridgeIO` [generators/chipyard/src/main/scala/harness/HarnessBinders.scala:24-24]()
- **Sources**: [generators/chipyard/src/main/scala/harness/HarnessBinders.scala:24-24]()

---

## 5. ASIC & Tapeout Tooling

### Hammer (Highly Agile Metadata-based Electronic Research)
An open-source ASIC implementation framework integrated into Chipyard (`vlsi/`) that abstracts physical design tools (synthesis, place-and-route, signoff) using Python-based metadata and YAML configurations.
- **Code Entity**: `HAMMER_EXEC` [vlsi/Makefile:41-43]()
- **Sources**: [vlsi/Makefile:41-43]()

### MacroCompiler
An automated tool chain component located in `tools/tapeout` that processes extracted SRAM memory blackboxes (`.mems.hjson`) from generated SoC designs and matches them against technology-specific SRAM generator libraries or cache compilers.
- **Code Entity**: `TOP_MACROCOMPILER_MODE` [vlsi/Makefile:32-34]()
- **Sources**: [vlsi/Makefile:31-36]()

---

## 6. Simulation & Workload Frameworks

### FireMarshal
An automated workload generation and management framework designed for FireSim and software RTL simulations. It builds rootfs images, Linux kernels, and bare-metal disk images for RISC-V targets.
- **Sources**: [README.md:80-80]()

### FireChip
The integration layer (`generators/firechip`) within Chipyard that wraps Chipyard SoC top-level designs into FireSim-compatible target models, hooking up MIDAS bridges (such as TracerV, UART bridges, and block device bridges).
- **Sources**: [common.mk:119-122]()

### Golden Gate
The FireSim compiler infrastructure (MIDAS) that takes target RTL annotated with bridge interfaces and transforms it into a decoupled, FPGA-accelerated simulator design that executes orders of magnitude faster than software simulators.
- **Sources**: [README.md:73-73]()

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["TargetRTLWithBridges"] --> B["GoldenGateCompiler"]
        B --> C["FPGABuildRecipe"]
        C --> D["FireSimHardwareSimulator"]
    end
    subgraph "CodeEntitySpace"
        E["DigitalTop"] --> F["FireChipBridges"]
        F --> G["sims/firesim"]
        G --> H["FireSimDriver"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
*Sources: [common.mk:119-122](), [README.md:70-75]() *