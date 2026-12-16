# Page: Oxidizer / angr Overview

# Oxidizer / angr Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [angr/__init__.py](angr/__init__.py)
- [angr/__main__.py](angr/__main__.py)
- [angr/analyses/decompiler/optimization_passes/eager_std_string_concatenation.py](angr/analyses/decompiler/optimization_passes/eager_std_string_concatenation.py)
- [angr/analyses/decompiler/optimization_passes/eager_std_string_eval.py](angr/analyses/decompiler/optimization_passes/eager_std_string_eval.py)
- [angr/analyses/decompiler/optimization_passes/static_vvar_rewriter.py](angr/analyses/decompiler/optimization_passes/static_vvar_rewriter.py)
- [angr/analyses/decompiler/presets/__init__.py](angr/analyses/decompiler/presets/__init__.py)
- [angr/analyses/decompiler/presets/malware.py](angr/analyses/decompiler/presets/malware.py)
- [binaries/FakeCrypt](binaries/FakeCrypt)
- [binaries/FakeCrypt-stripped](binaries/FakeCrypt-stripped)
- [demo.py](demo.py)
- [docs/appendix/index.rst](docs/appendix/index.rst)
- [docs/conf.py](docs/conf.py)
- [docs/faq.rst](docs/faq.rst)
- [docs/getting-started/installing.rst](docs/getting-started/installing.rst)
- [docs/index.rst](docs/index.rst)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [tests/test_cli.py](tests/test_cli.py)
- [uv.lock](uv.lock)

</details>



Oxidizer is a specialized Rust decompiler built as an extension of the **angr** binary analysis framework [README.md:1-5](). Its primary objective is to transform stripped Rust binaries into concise, high-fidelity Rust pseudocode by recovering high-level abstractions—such as enums, pattern matching, and error propagation—that are typically lost or obscured in traditional C-oriented decompilers [README.md:27-39]().

As of 2026, Oxidizer is integrated directly into the `angr` master branch, leveraging angr's robust static analysis and symbolic execution capabilities to handle modern Rust compilation patterns [README.md:7-13]().

### High-Level Data Flow

The following diagram illustrates how Oxidizer extends the standard angr pipeline to handle Rust-specific semantics.

**Oxidizer Decompilation Pipeline**
```mermaid
graph TD
    subgraph "Binary Loading Space"
        B["Binary File"] --> CLE["CLE Loader"]
        CLE --> PROJ["angr.Project"]
    end

    subgraph "angr Core Space"
        PROJ --> CFG["CFGFast Analysis"]
        CFG --> KB["KnowledgeBase"]
    end

    subgraph "Oxidizer Analysis Space"
        KB --> RSR["RustSymbolRecovery (FLIRT)"]
        RSR --> TDBL["TypeDBLoader (JSON DB)"]
        TDBL --> RCC["RustCallingConvention Analysis"]
        RCC --> RTYP["Rust Typehoon (Inference)"]
    end

    subgraph "Decompiler Space"
        RTYP --> CLINIC["Clinic (AIL Transformation)"]
        CLINIC --> ROP["RustOptimizationPasses"]
        ROP --> STRUCT["SAILR/Phoenix Structurer"]
        STRUCT --> RGEN["RustStructuredCodeGenerator"]
    end

    RGEN --> OUTPUT["Rust Pseudocode"]
```
Sources: [README.md:25-39](), [demo.py:18-35](), [angr/__init__.py:53-199]()

---

### Key Components

Oxidizer is composed of several specialized subsystems that plug into the standard `angr` analysis engine:

| Component | Role | Code Entity |
| --- | --- | --- |
| **Symbol Recovery** | Identifies `rustc` versions and recovers standard library symbols using FLIRT signatures. | `RustSymbolRecovery` [angr/__init__.py:198]() |
| **Type Injection** | Loads version-specific JSON type databases (1.39.0–1.93.0) into the project. | `TypeDBLoader` [demo.py:28]() |
| **Intermediate Language** | Provides an Ad-hoc Intermediate Language (AIL) for transformation and simplification. | `angr.analyses.decompiler.ail` [angr/__main__.py:13-15]() |
| **Rust Optimizations** | Simplifies Rust-specific patterns like `drop_in_place`, bounds checking, and macro expansion. | `RustOptimizationPasses` [README.md:31-35]() |
| **Structuring** | Converts low-level control flow into `match`, `if let`, and `?` operators. | `SAILR` / `Phoenix` [angr/__main__.py:14]() |

### Code Entity Association

This diagram maps the high-level functional stages to the specific Python classes and files responsible for the implementation.

**Oxidizer Component Mapping**
```mermaid
graph LR
    subgraph "Natural Language Concept"
        A["Rust Symbol Recovery"]
        B["Type Database"]
        C["Optimization"]
        D["Code Generation"]
    end

    subgraph "Code Entity Space"
        A --- E["angr.rust.analyses.RustSymbolRecovery"]
        B --- F["angr.rust.analyses.TypeDBLoader"]
        C --- G["angr.analyses.decompiler.optimization_passes"]
        D --- H["angr.analyses.decompiler.structured_codegen.rust"]
    end

    subgraph "Implementation Files"
        E --- I["angr/rust/analyses/"]
        F --- J["angr/rust/analyses/type_db/"]
        G --- K["angr/analyses/decompiler/optimization_passes/"]
        H --- L["angr/analyses/decompiler/structured_codegen/"]
    end
```
Sources: [angr/__init__.py:198-200](), [pyproject.toml:92-94](), [README.md:25-39]()

---

### Getting Started

Oxidizer can be deployed via Docker for a reproducible environment or installed locally using `uv` (recommended) or `pip`.

*   **Docker:** Build using the provided `Dockerfile` which handles Rust toolchain and Python dependencies [Dockerfile:1-25]().
*   **Local (uv):** Use `uv sync --frozen` to install pinned dependencies from `uv.lock` [pyproject.toml:103-116]().
*   **CLI:** The `angr` command-line interface provides a direct way to decompile functions: `angr <binary> decompile --functions <name>` [angr/__main__.py:106-189]().

For detailed instructions, see [Getting Started: Installation and Setup](#1.1).

### Documentation Sections

1.  **[Getting Started: Installation and Setup](#1.1)**: Detailed environment setup for Docker, `uv`, and source builds.
2.  **[Quick-Start Demo and CLI](#1.2)**: Running `demo.py` and using the `angr` CLI for rapid analysis.
3.  **[Project Architecture and Dependency Map](#1.3)**: How the core angr libraries (`cle`, `pyvex`, `claripy`) interact with the Oxidizer Rust extensions.

---
**Sources:**
- `README.md:1-45`
- `angr/__init__.py:53-200`
- `angr/__main__.py:106-189`
- `demo.py:1-35`
- `pyproject.toml:1-116`
- `Dockerfile:1-25`

---

# Page: Getting Started: Installation and Setup

# Getting Started: Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/nightly-ci.yml](.github/workflows/nightly-ci.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Cargo.toml](Cargo.toml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [angr/__init__.py](angr/__init__.py)
- [binaries/FakeCrypt](binaries/FakeCrypt)
- [binaries/FakeCrypt-stripped](binaries/FakeCrypt-stripped)
- [demo.py](demo.py)
- [docs/appendix/index.rst](docs/appendix/index.rst)
- [docs/conf.py](docs/conf.py)
- [docs/faq.rst](docs/faq.rst)
- [docs/getting-started/installing.rst](docs/getting-started/installing.rst)
- [docs/index.rst](docs/index.rst)
- [native/angr/src/segmentlist.rs](native/angr/src/segmentlist.rs)
- [native/unicornlib/log.c](native/unicornlib/log.c)
- [native/unicornlib/log.h](native/unicornlib/log.h)
- [pyproject.toml](pyproject.toml)
- [rust-toolchain.toml](rust-toolchain.toml)
- [setup.py](setup.py)
- [uv.lock](uv.lock)

</details>



This page provides a technical guide for installing and configuring Oxidizer (and the underlying angr framework). It covers standard installation via PyPI, source-based builds using `uv` or `pip`, and containerized deployment via Docker.

Oxidizer requires a hybrid build environment capable of compiling Python, C (for `unicornlib`), and Rust (for `rustylib`).

## Installation Methods

### 1. Installation via PyPI (Recommended for Users)
The simplest way to install the stable version of angr is via `pip`. This method pulls pre-built binary wheels for most platforms.

```bash
pip install angr
```
*Note: Oxidizer-specific Rust analysis features are integrated into the core `angr` package starting from version 9.2.197.dev0.* [[angr/__init__.py:5-5](), [README.md:7-7]()]

### 2. Local Setup via `uv` (Recommended for Developers)
The project uses `uv` for reproducible environment management, utilizing a `uv.lock` file to ensure byte-identical dependencies across machines. [[README.md:57-58]()]

```bash
git clone https://github.com/sefcom/oxidizer.git
cd oxidizer
uv sync --frozen --no-default-groups
uv run python demo.py
```

### 3. Installation from Source (via `pip`)
When building from source, you must ensure that build-time dependencies are satisfied before installing the main package.

```bash
# 1. Install build tools and Rust
pip install setuptools setuptools-rust rust_demangler==1.0

# 2. Install sister dependencies at specific revisions (pinned in pyproject.toml)
pip install git+https://github.com/angr/archinfo.git@84ad167543028b32e170d3659650707b3866185c
pip install git+https://github.com/angr/claripy.git@8b890bb13fe743bfdbaae119062631db4f10047b
pip install git+https://github.com/angr/pyvex.git@3f92fece7147e91cea401e14a3936f20860a402e
pip install git+https://github.com/angr/cle.git@ce3333d0e1e72936fdbb75eefd70299ead4fb998

# 3. Install angr/Oxidizer in editable mode
cd oxidizer
pip install --no-build-isolation -e .
```
Sources: [pyproject.toml:105-116](), [README.md:73-85](), [docs/getting-started/installing.rst:52-59]()

---

## Build Infrastructure and Native Extensions

The installation process involves compiling two primary native extensions that provide performance-critical functionality.

### Build Logic Flow
The `setup.py` script orchestrates the compilation of native components. It overrides the standard `build`, `develop`, and `editable_wheel` commands to trigger the `unicornlib` build process. [[setup.py:76-121]()]

### Native Extension Architecture
| Extension | Source Path | Technology | Purpose |
| :--- | :--- | :--- | :--- |
| `rustylib` | `native/angr/` | Rust (PyO3) | Implements `SegmentList` for `CFGFast`, Icicle emulation, and LibAFL integration. |
| `unicornlib` | `native/unicornlib/` | C | Provides the bridge between `pyvex` and the Unicorn engine for concrete acceleration. |

#### unicornlib Compilation
The `build_unicornlib` function in `setup.py` performs the following steps:
1. Verifies `pyvex` is installed. [[setup.py:31-34]()]
2. Locates `pyvex` include and library paths via `importlib.resources`. [[setup.py:37-46]()]
3. Invokes the system compiler (`nmake` on Windows, `gmake` or `make` elsewhere) in `native/unicornlib`. [[setup.py:48-55]()]
4. Copies the resulting binary (`unicornlib.so`, `.dll`, or `.dylib`) into the `angr` package directory. [[setup.py:61-63]()]

#### rustylib Compilation
Handled via `setuptools-rust` as defined in `pyproject.toml`. It targets the `native/angr/Cargo.toml` file to produce the `angr.rustylib` module. [[pyproject.toml:98-101]()]

### System Dependency Mapping
The following diagram illustrates how the build system connects Python entities to native source files and external dependencies.

**Build Entity Association Map**
```mermaid
graph TD
    subgraph "Python Space"
        PY_SET["setup.py"]
        PY_PROJ["pyproject.toml"]
        PY_INIT["angr/__init__.py"]
    end

    subgraph "Native Source Space"
        RS_SRC["native/angr/Cargo.toml"]
        C_SRC["native/unicornlib/Makefile"]
        UNI_SO["unicornlib.so/dll"]
        RUS_SO["rustylib.so/pyd"]
    end

    subgraph "External Dependencies"
        VEX["pyvex (Headers/Libs)"]
        RUSTC["rustc / cargo"]
        CC["gcc / clang / msvc"]
    end

    PY_SET -- "executes build_unicornlib()" --> C_SRC
    PY_PROJ -- "uses setuptools-rust" --> RS_SRC
    
    C_SRC -- "links against" --> VEX
    C_SRC -- "compiled by" --> CC
    RS_SRC -- "compiled by" --> RUSTC
    
    CC -- "outputs" --> UNI_SO
    RUSTC -- "outputs" --> RUS_SO
    
    UNI_SO -- "included in" --> PY_INIT
    RUS_SO -- "included in" --> PY_INIT
```
Sources: [setup.py:30-64](), [pyproject.toml:1-3](), [pyproject.toml:98-101](), [pyproject.toml:91-93]()

---

## Docker Workflow

The `Dockerfile` provides a standardized environment based on `python:3.12-slim`. It automates the installation of system-level build tools and the Rust toolchain.

### Docker Image Construction
1. **System Tools**: Installs `git`, `build-essential`, `cmake`, and `curl`. [[Dockerfile:3-8]()]
2. **Package Managers**: Installs a pinned version of `uv` (0.10.12) and the latest stable Rust toolchain. [[Dockerfile:10-15]()]
3. **Synchronization**: Uses `uv sync --frozen` to install dependencies exactly as defined in the lock file, ensuring reproducibility. [[Dockerfile:22-22]()]

### Usage
```bash
docker build -t oxidizer .
docker run -it --rm oxidizer python demo.py
```
Sources: [Dockerfile:1-26](), [README.md:45-55]()

---

## Configuration and Initialization

When `angr` is imported, it performs several bootstrap operations to prepare the environment for analysis.

### Initialization Sequence
1. **Version Check**: Ensures Python 3.10+ is used. [[angr/__init__.py:7-21](), [pyproject.toml:18-18]()]
2. **Terminal Setup**: Configures terminal formatting via `setup_terminal()`. [[angr/__init__.py:23-25]()]
3. **Logging**: Initializes the `Loggers` subsystem. [[angr/__init__.py:29-34]()]
4. **Procedures**: Loads `SimProcedures` and external definitions. [[angr/__init__.py:39-40](), [angr/__init__.py:204-204]()]
5. **Rust Extensions**: Imports `rust_analyses` and `rust_knowledge_plugins` which interface with the compiled `rustylib`. [[angr/__init__.py:198-199]()].

**Data Flow: Import to Analysis Readiness**
```mermaid
sequenceDiagram
    participant U as User Script
    participant I as angr/__init__.py
    participant L as Loggers
    participant P as SimProcedures
    participant R as rustylib

    U->>I: import angr
    activate I
    I->>L: Loggers.load_all_loggers()
    I->>P: load_external_definitions()
    Note over I: setup.py ensures .so/.dll are present
    I->>R: Import rust_analyses
    deactivate I
    U->>I: angr.Project("binary")
```
Sources: [angr/__init__.py:1-40](), [angr/__init__.py:198-204](), [setup.py:63-63]()

---

# Page: Quick-Start Demo and CLI

# Quick-Start Demo and CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [angr/__init__.py](angr/__init__.py)
- [angr/__main__.py](angr/__main__.py)
- [angr/analyses/decompiler/optimization_passes/eager_std_string_concatenation.py](angr/analyses/decompiler/optimization_passes/eager_std_string_concatenation.py)
- [angr/analyses/decompiler/optimization_passes/eager_std_string_eval.py](angr/analyses/decompiler/optimization_passes/eager_std_string_eval.py)
- [angr/analyses/decompiler/optimization_passes/static_vvar_rewriter.py](angr/analyses/decompiler/optimization_passes/static_vvar_rewriter.py)
- [angr/analyses/decompiler/presets/__init__.py](angr/analyses/decompiler/presets/__init__.py)
- [angr/analyses/decompiler/presets/malware.py](angr/analyses/decompiler/presets/malware.py)
- [binaries/FakeCrypt](binaries/FakeCrypt)
- [binaries/FakeCrypt-stripped](binaries/FakeCrypt-stripped)
- [demo.py](demo.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [tests/test_cli.py](tests/test_cli.py)
- [uv.lock](uv.lock)

</details>



This page provides a technical walkthrough of the Oxidizer pipeline through the `demo.py` script and explains how to use the `angr` command-line interface (CLI) for disassembly and decompilation.

## Oxidizer Pipeline Walkthrough (`demo.py`)

The `demo.py` script demonstrates the end-to-end flow of lifting a stripped Rust binary into high-fidelity Rust pseudocode. It orchestrates several specialized analyses to overcome the limitations of C-oriented decompilers.

### Execution Flow

The pipeline follows a linear progression of analyses, starting from control-flow recovery and ending with structured code generation.

```mermaid
graph TD
    subgraph "Binary Loading"
        A["angr.Project(is_rust_binary=True)"] --> B["CFGFast"]
    end

    subgraph "Rust Analysis Suite"
        B --> C["CompleteCallingConventions"]
        C --> D["RustSymbolRecovery"]
        D --> E["TypeDBLoader"]
    end

    subgraph "Decompilation"
        E --> F["Decompiler(func)"]
        F --> G["RustStructuredCodeGenerator"]
    end

    [demo.py:19-21] --> [demo.py:23-23]
    [demo.py:23-23] --> [demo.py:26-26]
    [demo.py:26-26] --> [demo.py:28-28]
    [demo.py:28-28] --> [demo.py:32-32]
```

### Key Components in demo.py

| Component | Code Entity | Description |
| :--- | :--- | :--- |
| **Project Setup** | `angr.Project` | Loads the binary. Setting `is_rust_binary=True` flags the project for Rust-specific handling [demo.py:19-19](). |
| **CFG Recovery** | `proj.analyses.CFGFast` | Performs static analysis to recover function boundaries and control flow [demo.py:21-21](). |
| **ABI Recovery** | `CompleteCallingConventions` | Analyzes function signatures. For Rust, it identifies argument passing and return buffers [demo.py:23-23](). |
| **Symbol Recovery** | `RustSymbolRecovery` | Uses FLIRT signatures to identify standard library functions in stripped binaries [demo.py:26-26](). |
| **Type Injection** | `TypeDBLoader` | Loads version-specific Rust type definitions (structs, enums) into the knowledge base [demo.py:28-28](). |
| **Decompilation** | `proj.analyses.Decompiler` | High-level analysis that produces `codegen.text` [demo.py:32-34](). |

**Sources:** [demo.py:1-35](), [README.md:25-40]()

---

## The angr CLI (`angr/__main__.py`)

The codebase provides a command-line entry point defined in `angr/__main__.py`. This tool is registered as the `angr` command via `project.scripts` in `pyproject.toml` [pyproject.toml:63-64]().

### Command Structure

The CLI uses `argparse` to provide two primary subcommands: `decompile` (or `dec`) and `disassemble` (or `dis`).

```mermaid
graph LR
    CLI["angr CLI (__main__.py)"] -- "Subcommand" --> DEC["decompile"]
    CLI -- "Subcommand" --> DIS["disassemble"]

    DEC -- "calls" --> f1["decompile_functions()"]
    DIS -- "calls" --> f2["proj.analyses.CFG()"]
    f2 -- "then" --> f3["func.pp()"]
```

### Decompilation Command
The `decompile` function in the CLI leverages `angr.analyses.decompiler.utils.decompile_functions` to process specific targets [angr/__main__.py:75-87]().

**Key Arguments:**
- `--functions`: Accepts function names or hex addresses [angr/__main__.py:152-157]().
- `--structurer`: Selects the structuring algorithm (e.g., `dream`, `sailr`, `phoenix`) [angr/__main__.py:133-138]().
- `--preset`: Chooses analysis depth (e.g., `full`, `fast`, `malware`) [angr/__main__.py:146-150]().
- `--theme`: Sets syntax highlighting for terminal output using the `rich` library [angr/__main__.py:164-168]().

### Disassembly Command
The `disassemble` function initializes a `Project`, runs a `CFG` analysis to find functions, and then uses the `pp()` (pretty-print) method of the `Function` object [angr/__main__.py:53-73]().

**Implementation Details:**
- It sets `auto_load_libs=False` to speed up CLI response [angr/__main__.py:61-61]().
- It filters out PLT entries, syscalls, and SimProcedures to focus on user code [angr/__main__.py:66-67]().

**Sources:** [angr/__main__.py:1-189](), [tests/test_cli.py:23-120]()

---

## Implementation Details: Environment and Build

The demo and CLI rely on a hybrid Python/Rust environment. The native components must be compiled before the Python scripts can execute.

### Native Extensions
- **`rustylib`**: A PyO3-based extension located in `native/angr/` [pyproject.toml:98-101](). It provides high-performance Rust implementations for core analysis tasks.
- **`unicornlib`**: A C-based bridge for the Unicorn engine. The `setup.py` script handles its compilation, linking against `pyvex` headers [setup.py:30-64]().

### Build and Execution Options
The project supports three primary ways to run the demo/CLI:

| Method | Tool | Commands |
| :--- | :--- | :--- |
| **Docker** | `docker` | `docker build -t oxidizer .` <br> `docker run oxidizer python demo.py` |
| **Local (uv)** | `uv` | `uv sync --frozen` <br> `uv run python demo.py` |
| **Local (pip)** | `pip` | `pip install -e .` (Requires Rust toolchain) |

The `Dockerfile` ensures a reproducible environment by pinning `uv` and installing the necessary `build-essential` and `cmake` dependencies for the native libraries [Dockerfile:1-26]().

**Sources:** [pyproject.toml:1-46](), [setup.py:1-122](), [Dockerfile:1-26](), [README.md:44-91]()

---

# Page: Project Architecture and Dependency Map

# Project Architecture and Dependency Map

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/nightly-ci.yml](.github/workflows/nightly-ci.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [angr/__init__.py](angr/__init__.py)
- [angr/analyses/fcp/fcp.py](angr/analyses/fcp/fcp.py)
- [angr/rustylib/__init__.pyi](angr/rustylib/__init__.pyi)
- [angr/rustylib/fuzzer.pyi](angr/rustylib/fuzzer.pyi)
- [binaries/FakeCrypt](binaries/FakeCrypt)
- [binaries/FakeCrypt-stripped](binaries/FakeCrypt-stripped)
- [demo.py](demo.py)
- [native/angr/Cargo.toml](native/angr/Cargo.toml)
- [native/angr/src/fuzzer.rs](native/angr/src/fuzzer.rs)
- [native/angr/src/fuzzer/corpus.rs](native/angr/src/fuzzer/corpus.rs)
- [native/angr/src/fuzzer/executor.rs](native/angr/src/fuzzer/executor.rs)
- [native/angr/src/fuzzer/monitor.rs](native/angr/src/fuzzer/monitor.rs)
- [native/angr/src/lib.rs](native/angr/src/lib.rs)
- [native/angr/src/segmentlist.rs](native/angr/src/segmentlist.rs)
- [native/unicornlib/log.c](native/unicornlib/log.c)
- [native/unicornlib/log.h](native/unicornlib/log.h)
- [pyproject.toml](pyproject.toml)
- [rust-toolchain.toml](rust-toolchain.toml)
- [setup.py](setup.py)
- [tests/test_fuzzer.py](tests/test_fuzzer.py)
- [uv.lock](uv.lock)

</details>



The Oxidizer project, built on top of the angr framework, utilizes a modular architecture composed of several "sister packages" and native extensions. This design allows for a clear separation of concerns: binary loading, intermediate representation (IR) lifting, symbolic reasoning, and high-level decompilation logic.

## High-Level Dependency Map

The core of the system is the `angr` package, which orchestrates the analysis by leveraging specialized libraries for specific tasks.

### Core Ecosystem Packages
*   **CLE (Executable Loader):** Responsible for loading binary files and their dependencies into a virtual memory space [pyproject.toml:27]().
*   **Archinfo:** Provides architecture-specific details (register maps, stack behavior, endianness) for all supported CPUs [pyproject.toml:22]().
*   **PyVEX:** Lifts binary machine code into VEX IR, a RISC-like intermediate representation used for analysis [pyproject.toml:38]().
*   **Claripy:** The symbolic solver abstraction layer that interfaces with SMT solvers (like Z3) to reason about data [pyproject.toml:26]().

### Native Extensions
Oxidizer introduces two primary native components to accelerate performance and handle Rust-specific logic:
*   **rustylib:** A Rust-based extension using PyO3 that implements performance-critical data structures like `SegmentList` and integrates the Icicle emulator [native/angr/Cargo.toml:7-13]().
*   **unicornlib:** A C-based bridge for the Unicorn Engine, providing concrete acceleration for symbolic execution [setup.py:30-64]().

### System Component Diagram
The following diagram illustrates how these packages interact during a standard analysis session.

Title: Component Dependency and Interaction Map
```mermaid
graph TD
    subgraph "Python Space (angr)"
        Project["Project (angr.project)"]
        Analyses["Analyses (angr.analyses)"]
        KB["KnowledgeBase (angr.knowledge_base)"]
        Decompiler["Decompiler Pipeline (angr.analyses.decompiler)"]
    end

    subgraph "Sister Packages"
        CLE["CLE (Binary Loader)"]
        PyVEX["PyVEX (Lifting)"]
        Claripy["Claripy (Solver Interface)"]
        Archinfo["Archinfo (Arch Metadata)"]
    end

    subgraph "Native Extensions"
        rustylib["rustylib (Rust/PyO3)"]
        unicornlib["unicornlib (C/Unicorn)"]
    end

    Project --> CLE
    Project --> Archinfo
    Analyses --> PyVEX
    Analyses --> Claripy
    Analyses --> rustylib
    Analyses --> unicornlib
    Decompiler --> Analyses
    Analyses --> KB
```
Sources: [angr/__init__.py:53-191](), [pyproject.toml:19-46](), [native/angr/Cargo.toml:1-18]()

---

## Python/Rust Hybrid Build System

Oxidizer utilizes a sophisticated build process to integrate Rust and C code into the Python environment.

### Build Orchestration
The project uses `setuptools` with `setuptools-rust` to compile native modules during installation [pyproject.toml:2-3]().
*   **Rust Compilation:** The `rustylib` extension is defined in `pyproject.toml` and points to the Cargo manifest at `native/angr/Cargo.toml` [pyproject.toml:98-100]().
*   **C Compilation:** The `unicornlib` component is built via a custom command in `setup.py` that invokes `make` or `nmake` depending on the platform [setup.py:48-55]().

### Data Flow in Hybrid Components
Native extensions are exposed to Python via the `angr.rustylib` and `angr.unicornlib` namespaces [angr/__init__.py:198-199]().

Title: Native Extension Build and Integration Flow
```mermaid
graph LR
    subgraph "Build Phase"
        ST["setup.py / pyproject.toml"]
        Cargo["Cargo (Rust)"]
        Make["Make (C)"]
    end

    subgraph "Runtime Namespace"
        RL["angr.rustylib"]
        UL["angr.unicornlib"]
    end

    ST -- "setuptools-rust" --> Cargo
    ST -- "subprocess.run" --> Make
    Cargo -- "rustylib.so/dll" --> RL
    Make -- "unicornlib.so/dll" --> UL

    RL -- "SegmentList" --> CFGFast["CFGFast (Python)"]
    UL -- "Concrete Accel" --> SimEngineUnicorn["SimEngineUnicorn (Python)"]
```
Sources: [setup.py:30-64](), [pyproject.toml:98-102](), [native/angr/Cargo.toml:1-9]()

---

## High-Level Data Flow

The flow of data through Oxidizer follows a pipeline from raw binary input to structured Rust pseudocode.

### 1. Loading and Lifting
`CLE` loads the binary, and `Archinfo` provides the context for `PyVEX` to lift code into VEX IR blocks [angr/__init__.py:165]().

### 2. Analysis and Knowledge Generation
The `Project` object coordinates various analyses (e.g., `CFGFast`, `VariableRecovery`). These analyses populate the `KnowledgeBase` (`kb`), which serves as a centralized repository for recovered information like function boundaries, types, and control flow [angr/__init__.py:191]().

### 3. Decompilation Pipeline
The decompiler consumes the `KnowledgeBase` to transform VEX IR into AIL (Ad-hoc Intermediate Language), performs optimizations, and finally generates pseudocode [angr/__init__.py:160]().

Title: Data Flow from Binary to Pseudocode
```mermaid
graph TD
    Binary["Binary File"]
    
    subgraph "Phase 1: Loading"
        Loader["CLE Loader"]
        Arch["Archinfo Context"]
    end

    subgraph "Phase 2: Analysis"
        CFG["CFGFast (Static CFG)"]
        SymRec["RustSymbolRecovery"]
        TypeDB["TypeDBLoader"]
    end

    subgraph "Phase 3: Decompilation"
        AIL["AIL Lifting"]
        Opt["Rust Optimization Passes"]
        CodeGen["RustStructuredCodeGenerator"]
    end

    Binary --> Loader
    Loader & Arch --> CFG
    CFG --> SymRec
    SymRec --> TypeDB
    TypeDB --> AIL
    AIL --> Opt
    Opt --> CodeGen
    CodeGen --> Output["Rust Pseudocode"]
```
Sources: [angr/__init__.py:53-191](), [README.md:27-40]()

## Key Classes and Implementation
| Entity | File Path | Role |
| :--- | :--- | :--- |
| `Project` | `angr/project.py` | Main entry point for the framework [angr/__init__.py:53](). |
| `SimState` | `angr/sim_state.py` | Represents a program state at a specific point [angr/__init__.py:175](). |
| `KnowledgeBase` | `angr/knowledge_base.py` | Stores analysis results persistent across a project [angr/__init__.py:191](). |
| `SimulationManager` | `angr/sim_manager.py` | Manages multiple `SimState` objects during execution [angr/__init__.py:166](). |
| `rustylib` | `native/angr/src/lib.rs` | Native Rust backend for high-performance analyses [native/angr/Cargo.toml:7](). |

Sources: [angr/__init__.py:53-191](), [native/angr/Cargo.toml:1-10]()

---

# Page: Core angr Framework

# Core angr Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/disassembly.py](angr/analyses/disassembly.py)
- [angr/block.py](angr/block.py)
- [angr/engines/__init__.py](angr/engines/__init__.py)
- [angr/engines/engine.py](angr/engines/engine.py)
- [angr/engines/failure.py](angr/engines/failure.py)
- [angr/engines/hook.py](angr/engines/hook.py)
- [angr/engines/successors.py](angr/engines/successors.py)
- [angr/engines/syscall.py](angr/engines/syscall.py)
- [angr/engines/vex/lifter.py](angr/engines/vex/lifter.py)
- [angr/factory.py](angr/factory.py)
- [angr/project.py](angr/project.py)
- [angr/sim_state.py](angr/sim_state.py)
- [angr/state_plugins/__init__.py](angr/state_plugins/__init__.py)
- [angr/state_plugins/callstack.py](angr/state_plugins/callstack.py)
- [angr/state_plugins/history.py](angr/state_plugins/history.py)
- [angr/state_plugins/inspect.py](angr/state_plugins/inspect.py)
- [angr/state_plugins/plugin.py](angr/state_plugins/plugin.py)
- [tests/analyses/test_disassembly.py](tests/analyses/test_disassembly.py)

</details>



The Core angr Framework provides the foundational abstractions for binary analysis, symbolic execution, and program state modeling. It is designed to be highly modular, utilizing a plugin system for state management and a composable engine architecture for execution.

## Architectural Overview

At the center of the framework is the `Project`, which acts as the primary container for the binary and its associated analyses. The `SimState` represents the snapshot of a program's execution environment, while `SimEngine` implementations define how a state transitions from one point to the next.

### Natural Language to Code Entity Mapping

The following diagram bridges high-level concepts to the specific classes and files that implement them.

| Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| **Analysis Container** | `Project` | [angr/project.py:66-108]() |
| **Object Creator** | `AngrObjectFactory` | [angr/factory.py:38-50]() |
| **Program State** | `SimState` | [angr/sim_state.py:60-81]() |
| **Execution Engine** | `SimEngine` | [angr/engines/engine.py:14-20]() |
| **Execution Result** | `SimSuccessors` | [angr/engines/successors.py:31-56]() |
| **State Instrumentation** | `SimInspector` | [angr/state_plugins/inspect.py:230-252]() |

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Binary Project"]
        B["Program Snapshot"]
        C["Execution Step"]
        D["Analysis Results"]
    end

    subgraph "Code Entity Space"
        A1["Project (angr/project.py)"]
        B1["SimState (angr/sim_state.py)"]
        C1["SimEngine (angr/engines/engine.py)"]
        D1["KnowledgeBase (angr/knowledge_base.py)"]
        E1["SimSuccessors (angr/engines/successors.py)"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
    C1 --> E1
    B1 -.->|"Step"| E1
```
Sources: [angr/project.py:66-108](), [angr/sim_state.py:60-81](), [angr/engines/engine.py:14-20](), [angr/engines/successors.py:31-56]().

## Foundational Abstractions

### Project and Factory
The `Project` class [angr/project.py:66]() is the entry point for most angr operations. It manages the `cle.Loader` for binary loading and provides the `factory` [angr/factory.py:38]() for creating states, blocks, and simulation managers.
*   For details, see [Project and Binary Loading](#2.1).

### SimState and Plugins
A `SimState` [angr/sim_state.py:60]() tracks all aspects of a program's status, including memory, registers, and the symbolic solver. It uses a `SimStatePlugin` system [angr/state_plugins/plugin.py:7]() to remain extensible. Key plugins include:
*   `solver`: The interface to the `claripy` constraint solver [angr/state_plugins/solver.py:7]().
*   `memory` / `registers`: Composable storage models for data [angr/sim_state.py:86-88]().
*   `history`: Tracks the path taken to reach the current state [angr/state_plugins/history.py:21]().
*   `inspect`: Provides breakpoints and instrumentation [angr/state_plugins/inspect.py:230]().

For details, see [SimState, Engines, and Execution Successors](#2.2) and [State Plugins and OS Environments](#2.5).

### Engines and Execution
Execution in angr is performed by engines. The `UberEngine` [angr/factory.py:59]() typically dispatches to specific engines like the `VEXLifter` [angr/engines/vex/lifter.py:23]() for symbolic execution or `SimEngineUnicorn` for concrete acceleration. Every execution step produces a `SimSuccessors` object [angr/engines/successors.py:31](), which categorizes resulting states into "satisfiable", "unsatisfiable", or "unconstrained" [angr/engines/successors.py:62-66]().

```mermaid
sequenceDiagram
    participant P as Project
    participant F as AngrObjectFactory
    participant E as SimEngine
    participant S as SimState
    participant SS as SimSuccessors

    P->>F: factory.entry_state()
    F->>S: create initial state
    P->>F: factory.successors(state)
    F->>E: process(state)
    E->>S: lift & execute blocks
    E->>SS: return successors
    SS->>S: produce sat/unsat states
```
Sources: [angr/factory.py:98-113](), [angr/engines/successors.py:122-157](), [angr/engines/vex/lifter.py:77-100]().

*   For details on engine types, see [Symbolic Execution Engines](#2.4).
*   For details on memory management, see [Memory Model and Storage Mixins](#2.6).

## Simulation and Exploration
The `SimulationManager` [angr/sim_manager.py:21]() (accessible via `project.factory.simgr()`) manages collections of states organized into "stashes". It applies `ExplorationTechnique` plugins to guide the search through the program's state space.
*   For details, see [SimulationManager and Exploration Techniques](#2.3).

## Detailed Subsystems

- **[Project and Binary Loading](#2.1)** — Binary loading (CLE), architecture detection, and basic block lifting.
- **[SimState, Engines, and Execution Successors](#2.2)** — The lifecycle of a single execution step and the state history mechanism.
- **[SimulationManager and Exploration Techniques](#2.3)** — High-level path exploration, stashes, and search strategies (DFS, BFS, Explorer).
- **[Symbolic Execution Engines](#2.4)** — Deep dive into VEX, Unicorn, P-Code, and Soot engines.
- **[State Plugins and OS Environments](#2.5)** — Extensibility via plugins and the SimOS layer for environment modeling.
- **[Memory Model and Storage Mixins](#2.6)** — The architecture of symbolic memory, address concretization, and paged storage.

---

# Page: Project and Binary Loading

# Project and Binary Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/analysis.py](angr/analyses/analysis.py)
- [angr/analyses/disassembly.py](angr/analyses/disassembly.py)
- [angr/block.py](angr/block.py)
- [angr/engines/vex/lifter.py](angr/engines/vex/lifter.py)
- [angr/factory.py](angr/factory.py)
- [angr/project.py](angr/project.py)
- [tests/analyses/test_disassembly.py](tests/analyses/test_disassembly.py)

</details>



The `Project` class is the central entry point of the angr framework. It represents a collection of binaries and their relationships, facilitating all subsequent analyses. This page details the process of loading a binary, the role of the `cle.Loader`, the management of the analysis factory, and the lifting of binary code into basic blocks and disassembly.

## Project Initialization and Binary Loading

When a `Project` is instantiated, it utilizes the CLE (CLE Loads Executables) library to parse and load the target binary into a virtual address space.

### The Loading Process
The initialization of a `Project` follows a structured sequence to set up the analysis environment:

1.  **Binary Loading**: CLE is invoked via `cle.Loader` to handle the backend-specific details of various executable formats (ELF, PE, Mach-O, etc.) [angr/project.py:141-167]().
2.  **Architecture Identification**: The CPU architecture is determined from the binary or explicitly provided via the `arch` parameter [angr/project.py:147-148]().
3.  **SimOS Selection**: A `SimOS` class is assigned to provide OS-specific models (e.g., syscalls, library initialization) [angr/project.py:202-211]().
4.  **Factory Creation**: An `AngrObjectFactory` is initialized to provide a consistent interface for creating states, blocks, and managers [angr/project.py:221-222]().

### CLE Configuration
The `Project` constructor accepts `**kwargs` which are passed directly to `cle.Loader`. Key options include:
*   `auto_load_libs`: Whether to automatically load dependencies.
*   `main_opts`: Specific options for the main binary (e.g., `base_addr`).
*   `force_rebase`: Forces the loader to rebase the binary to a specific address.

**Project and Loader Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Binary["Binary File"]
        Memory["Virtual Memory"]
    end

    subgraph "Code Entity Space"
        Project["Project (angr/project.py)"]
        Loader["cle.Loader"]
        MainObj["loader.main_object"]
        SimOS["SimOS (angr/simos/...)"]
    end

    Binary --> Project
    Project -->|"instantiates"| Loader
    Loader -->|"parses"| MainObj
    Project -->|"assigns"| SimOS
    MainObj -->|"provides entry point"| Project
```
Sources: [angr/project.py:66-108](), [angr/project.py:141-167]()

---

## The Object Factory

The `AngrObjectFactory`, accessible via `project.factory`, is the primary interface for generating core analysis objects. It maintains a reference to the `Project` and manages the default execution engines.

### Key Factory Methods
| Method | Description | Source |
| :--- | :--- | :--- |
| `block()` | Creates a `Block` object for a given address. | [angr/factory.py:175]() |
| `entry_state()` | Returns a `SimState` initialized at the program entry point. | [angr/factory.py:132]() |
| `blank_state()` | Returns a mostly-uninitialized `SimState`. | [angr/factory.py:115]() |
| `simulation_manager()` | Creates a `SimulationManager` for symbolic execution. | [angr/factory.py:221]() |
| `successors()` | Executes a state using the default engine to find next states. | [angr/factory.py:98]() |

The factory also handles engine selection. By default, it uses the `UberEngine` for standard architectures or `UberEnginePcode` for architectures supported via Ghidra's P-Code [angr/factory.py:54-61]().

Sources: [angr/factory.py:38-71](), [angr/factory.py:175-180]()

---

## Block Lifting and IR Translation

Lifting is the process of converting raw machine code into an Intermediate Representation (IR). angr primarily uses **VEX** (via PyVEX) but also supports **P-Code**.

### The Block Class
A `Block` represents a basic block of code starting at a specific address. It is lazily lifted: the IR is only generated when the `.vex` or `.pcode` properties are accessed [angr/block.py:167-199]().

### VEX Lifting Data Flow
The `VEXLifter` engine is responsible for the actual translation. It employs a translation cache to avoid redundant lifting of the same address [angr/engines/vex/lifter.py:23-46]().

**Lifting Sequence Diagram**
```mermaid
sequenceDiagram
    participant U as User/Analysis
    participant B as Block (angr/block.py)
    participant L as VEXLifter (angr/engines/vex/lifter.py)
    participant P as PyVEX

    U->>B: .vex property access
    B->>L: lift_vex(addr, bytes)
    L->>L: Check _block_cache
    alt Cache Miss
        L->>P: pyvex.IRSB(bytes, addr, arch)
        P-->>L: IRSB object
        L->>L: Store in _block_cache
    end
    L-->>B: IRSB
    B-->>U: VEX IR
```
Sources: [angr/block.py:254-258](), [angr/engines/vex/lifter.py:77-110](), [angr/engines/vex/lifter.py:189-195]()

---

## Disassembly Analysis

The `Disassembly` analysis provides a human-readable representation of the binary code. It wraps various backends (like Capstone or P-Code) to provide a unified interface for instruction inspection.

### Components of Disassembly
The analysis breaks a block down into `DisassemblyPiece` objects [angr/analyses/disassembly.py:32]():
*   **Instruction**: Represents a single machine instruction, containing operands and mnemonics [angr/analyses/disassembly.py:167]().
*   **Label**: Represents a symbolic name for an address [angr/analyses/disassembly.py:105]().
*   **IROp**: Represents the underlying IR operations for an instruction [angr/analyses/disassembly.py:114]().

### Architecture-Specific Dissection
The `Instruction` class implements specific dissection logic for complex architectures like ARM and AArch64 to handle features like SIMD registers, shift operands, and condition codes [angr/analyses/disassembly.py:198-207]().

**Instruction Entity Map**
```mermaid
graph LR
    subgraph "Binary Code"
        RawBytes["Raw Bytes (e.g., \x55)"]
    end

    subgraph "Disassembly Engine"
        Insn["Instruction (angr/analyses/disassembly.py)"]
        Opcode["Opcode Object"]
        Operand["Operand Object"]
        MemOp["MemoryOperand"]
    end

    RawBytes --> Insn
    Insn --> Opcode
    Insn -->|"contains"| Operand
    Operand -->|"subclass"| MemOp
```
Sources: [angr/analyses/disassembly.py:167-189](), [tests/analyses/test_disassembly.py:51-80]()

---

## Shellcode and Blob Loading

For non-standard binaries or raw snippets, `angr.load_shellcode` provides a convenience wrapper. It creates a `Project` with the `blob` CLE backend, allowing analysis of raw bytes by manually specifying the architecture and entry point [angr/project.py:22-60]().

Sources: [angr/project.py:22-60](), [tests/analyses/test_disassembly.py:29-38]()

---

# Page: SimState, Engines, and Execution Successors

# SimState, Engines, and Execution Successors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/engines/__init__.py](angr/engines/__init__.py)
- [angr/engines/engine.py](angr/engines/engine.py)
- [angr/engines/failure.py](angr/engines/failure.py)
- [angr/engines/hook.py](angr/engines/hook.py)
- [angr/engines/pcode/engine.py](angr/engines/pcode/engine.py)
- [angr/engines/successors.py](angr/engines/successors.py)
- [angr/engines/syscall.py](angr/engines/syscall.py)
- [angr/engines/vex/claripy/ccall.py](angr/engines/vex/claripy/ccall.py)
- [angr/engines/vex/claripy/datalayer.py](angr/engines/vex/claripy/datalayer.py)
- [angr/engines/vex/claripy/irop.py](angr/engines/vex/claripy/irop.py)
- [angr/engines/vex/heavy/actions.py](angr/engines/vex/heavy/actions.py)
- [angr/engines/vex/heavy/heavy.py](angr/engines/vex/heavy/heavy.py)
- [angr/engines/vex/light/light.py](angr/engines/vex/light/light.py)
- [angr/engines/vex/light/slicing.py](angr/engines/vex/light/slicing.py)
- [angr/knowledge_plugins/key_definitions/unknown_size.py](angr/knowledge_plugins/key_definitions/unknown_size.py)
- [angr/sim_state.py](angr/sim_state.py)
- [angr/state_plugins/__init__.py](angr/state_plugins/__init__.py)
- [angr/state_plugins/callstack.py](angr/state_plugins/callstack.py)
- [angr/state_plugins/history.py](angr/state_plugins/history.py)
- [angr/state_plugins/inspect.py](angr/state_plugins/inspect.py)
- [angr/state_plugins/plugin.py](angr/state_plugins/plugin.py)
- [tests/analyses/cfg/test_cfgemulated.py](tests/analyses/cfg/test_cfgemulated.py)
- [tests/engines/vex/test_vex.py](tests/engines/vex/test_vex.py)
- [tests/exploration_techniques/test_threading.py](tests/exploration_techniques/test_threading.py)
- [tests/factory/block/test_keystone.py](tests/factory/block/test_keystone.py)
- [tests/procedures/libc/test_string.py](tests/procedures/libc/test_string.py)
- [tests/sim/exec_insn/test_imul.py](tests/sim/exec_insn/test_imul.py)
- [tests/sim/test_astdeps.py](tests/sim/test_astdeps.py)

</details>



This page provides a deep dive into the core execution abstractions of angr and Oxidizer. It covers the program state representation (`SimState`), the engine hierarchy that transforms states, and the mechanism by which execution steps produce successors.

### 1. SimState: The Program State

The `SimState` object represents the state of a program at a specific point in time, encompassing memory, registers, and execution history [angr/sim_state.py:60-81](). It is a `PluginHub`, meaning its functionality is largely provided by modular plugins [angr/sim_state.py:60]().

#### Key Components and Plugins
*   **Registers and Memory**: Managed via the `registers` and `memory` plugins, which provide flat storage [angr/sim_state.py:86-88]().
*   **Solver**: The `solver` plugin (backed by Claripy) manages symbolic variables and constraints [angr/sim_state.py:84]().
*   **History**: The `history` plugin tracks the path taken to reach the current state, including jump targets and guards [angr/state_plugins/history.py:21-49]().
*   **Scratch**: The `scratch` plugin stores temporary information for the current execution step, such as VEX temporaries or the current basic block address [angr/sim_state.py:94]().

#### Data Flow: State Initialization
When a state is created, it initializes its architecture and options. For Java/JNI projects, it may track both native and Soot (JVM) architectures [angr/sim_state.py:125-138]().

### 2. The Engine Hierarchy

angr uses a modular engine system to define how a state "steps" forward. All engines inherit from the `SimEngine` base class [angr/engines/engine.py:14]().

#### Engine Taxonomy Diagram
The following diagram illustrates the relationship between the different execution engines and the state.

**Execution Engine Hierarchy**
```mermaid
graph TD
    subgraph "Engine Base Classes"
        SimEngine["SimEngine (engine.py)"] --> SuccessorsEngine["SuccessorsEngine (successors.py)"]
    end

    subgraph "Specialized Engines"
        SuccessorsEngine --> HeavyVEXMixin["HeavyVEXMixin (heavy.py)"]
        SuccessorsEngine --> SimEngineSyscall["SimEngineSyscall (syscall.py)"]
        SuccessorsEngine --> ProcedureMixin["ProcedureMixin (procedure.py)"]
    end

    subgraph "Execution Flow"
        SimState["SimState (sim_state.py)"] -- "Passed to" --> HeavyVEXMixin
        HeavyVEXMixin -- "Produces" --> SimSuccessors["SimSuccessors (successors.py)"]
    end

    HeavyVEXMixin -- "Uses" --> VEXLifter["VEXLifter (lifter.py)"]
    HeavyVEXMixin -- "Calls" --> ClaripyDataMixin["ClaripyDataMixin (datalayer.py)"]
```
Sources: [angr/engines/engine.py:14](), [angr/engines/successors.py:31](), [angr/engines/vex/heavy/heavy.py:60](), [angr/engines/syscall.py:13]().

### 3. SimSuccessors and the Stepping Process

When an engine executes a step, it populates a `SimSuccessors` object [angr/engines/successors.py:31](). This object categorizes the resulting states based on their satisfiability and constraints.

#### Successor Categories
| Category | Description |
| :--- | :--- |
| `successors` | Normal states where the IP is satisfiable and has a reasonable number of solutions [angr/engines/successors.py:62](). |
| `unsat_successors` | States that became unsatisfiable after adding the transition guard [angr/engines/successors.py:65](). |
| `flat_successors` | Normal successors where symbolic IPs have been concretized into individual states [angr/engines/successors.py:64](). |
| `unconstrained_successors` | States where the IP has too many possible solutions to concretize [angr/engines/successors.py:66](). |

#### The Successor Production Loop
In the `HeavyVEXMixin`, the engine lifts code into VEX IRSBs and processes them statement by statement [angr/engines/vex/heavy/heavy.py:82-165]().

1.  **Lifting**: The engine calls `lift_vex` to get a block of IR [angr/engines/vex/heavy/heavy.py:127]().
2.  **Statement Execution**: `handle_vex_block` iterates through VEX statements, updating the state's `scratch` and `history` [angr/engines/vex/heavy/heavy.py:165]().
3.  **Exit Handling**: When an exit (jump/call/ret) is encountered, `add_successor` is called to create a new state [angr/engines/successors.py:122]().

Sources: [angr/engines/successors.py:31-74](), [angr/engines/vex/heavy/heavy.py:82-178]().

### 4. State History and Callstack

The `SimStateHistory` and `CallStack` plugins provide the context needed for inter-procedural analysis.

#### SimStateHistory
The history plugin maintains a linked list of `SimStateHistory` objects. Each step creates a new history node pointing to its `parent` [angr/state_plugins/history.py:32](). It stores:
*   `jump_target` and `jump_source` for the transition [angr/state_plugins/history.py:44-45]().
*   `recent_events` such as memory reads/writes [angr/state_plugins/history.py:51]().
*   The `jumpkind` (e.g., `Ijk_Call`, `Ijk_Ret`) [angr/state_plugins/history.py:48]().

#### CallStack
The `CallStack` plugin tracks the current function context. When a call occurs (`Ijk_Call`), a new frame is pushed [angr/state_plugins/callstack.py:240]().
*   `func_addr`: The entry point of the current function [angr/state_plugins/callstack.py:28]().
*   `stack_ptr`: The stack pointer at the start of the frame [angr/state_plugins/callstack.py:29]().
*   `ret_addr`: Where execution should return [angr/state_plugins/callstack.py:30]().

Sources: [angr/state_plugins/history.py:21-60](), [angr/state_plugins/callstack.py:19-47]().

### 5. Inspect and Breakpoints

The `SimInspector` plugin provides a hook system to intercept execution events [angr/state_plugins/inspect.py:230]().

#### Breakpoint System
Users can register breakpoints (`BP`) for events like `mem_read`, `reg_write`, or `instruction` [angr/state_plugins/inspect.py:11-38]().
*   **When**: Breakpoints can fire `BP_BEFORE` or `BP_AFTER` an event [angr/state_plugins/inspect.py:126-127]().
*   **Conditions**: Breakpoints can be filtered by attributes (e.g., `mem_read_address == 0x4000`) [angr/state_plugins/inspect.py:166-175]().
*   **Actions**: When triggered, they can invoke a Python callback or start an interactive debugger like `ipdb` [angr/state_plugins/inspect.py:207-219]().

**SimInspector Data Flow**
```mermaid
graph LR
    subgraph "Engine Execution"
        VEX["VEX Statement Execution"] -- "state._inspect('mem_read', ...)" --> SimInspector["SimInspector (inspect.py)"]
    end

    subgraph "Breakpoint Management"
        SimInspector -- "Iterates" --> BP_List["_breakpoints['mem_read']"]
        BP_List -- "Checks" --> BP["BP.check(state)"]
        BP -- "If True" --> Action["BP.fire(state)"]
    end

    subgraph "Actions"
        Action --> Callback["User Python Function"]
        Action --> Debugger["ipdb / IPython"]
    end
```
Sources: [angr/state_plugins/inspect.py:11-38](), [angr/state_plugins/inspect.py:134-219](), [angr/state_plugins/inspect.py:230-251]().

### 6. Summary of Execution Successors Flow

1.  **`Project.factory.successors(state)`** is called.
2.  The appropriate **`SimEngine`** (usually `HeavyVEXMixin`) is selected.
3.  The engine **lifts** the code at the current IP.
4.  The engine **executes** the IR, triggering **`SimInspector`** breakpoints at each IR statement.
5.  As exits are found, **`SimSuccessors.add_successor`** is called.
6.  The **`SimStateHistory`** is updated with the transition details.
7.  The **`CallStack`** is updated if the transition is a call or return.
8.  A set of **successor states** is returned to the caller (e.g., a `SimulationManager`).

Sources: [angr/sim_state.py:60-95](), [angr/engines/successors.py:122-157](), [angr/engines/vex/heavy/heavy.py:82-165]().

---

# Page: SimulationManager and Exploration Techniques

# SimulationManager and Exploration Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/congruency_check.py](angr/analyses/congruency_check.py)
- [angr/analyses/propagator/top_checker_mixin.py](angr/analyses/propagator/top_checker_mixin.py)
- [angr/distributed/__init__.py](angr/distributed/__init__.py)
- [angr/distributed/server.py](angr/distributed/server.py)
- [angr/distributed/worker.py](angr/distributed/worker.py)
- [angr/engines/soot/statements/__init__.py](angr/engines/soot/statements/__init__.py)
- [angr/engines/soot/statements/switch.py](angr/engines/soot/statements/switch.py)
- [angr/engines/unicorn.py](angr/engines/unicorn.py)
- [angr/exploration_techniques/__init__.py](angr/exploration_techniques/__init__.py)
- [angr/exploration_techniques/bucketizer.py](angr/exploration_techniques/bucketizer.py)
- [angr/exploration_techniques/dfs.py](angr/exploration_techniques/dfs.py)
- [angr/exploration_techniques/director.py](angr/exploration_techniques/director.py)
- [angr/exploration_techniques/driller_core.py](angr/exploration_techniques/driller_core.py)
- [angr/exploration_techniques/explorer.py](angr/exploration_techniques/explorer.py)
- [angr/exploration_techniques/lengthlimiter.py](angr/exploration_techniques/lengthlimiter.py)
- [angr/exploration_techniques/loop_seer.py](angr/exploration_techniques/loop_seer.py)
- [angr/exploration_techniques/manual_mergepoint.py](angr/exploration_techniques/manual_mergepoint.py)
- [angr/exploration_techniques/oppologist.py](angr/exploration_techniques/oppologist.py)
- [angr/exploration_techniques/spiller.py](angr/exploration_techniques/spiller.py)
- [angr/exploration_techniques/spiller_db.py](angr/exploration_techniques/spiller_db.py)
- [angr/exploration_techniques/threading.py](angr/exploration_techniques/threading.py)
- [angr/exploration_techniques/tracer.py](angr/exploration_techniques/tracer.py)
- [angr/exploration_techniques/veritesting.py](angr/exploration_techniques/veritesting.py)
- [angr/sim_manager.py](angr/sim_manager.py)
- [angr/sim_options.py](angr/sim_options.py)
- [angr/state_plugins/loop_data.py](angr/state_plugins/loop_data.py)
- [angr/state_plugins/preconstrainer.py](angr/state_plugins/preconstrainer.py)
- [angr/state_plugins/solver.py](angr/state_plugins/solver.py)
- [angr/state_plugins/unicorn_engine.py](angr/state_plugins/unicorn_engine.py)
- [angr/state_plugins/view.py](angr/state_plugins/view.py)
- [angr/storage/memory_mixins/regioned_memory/__init__.py](angr/storage/memory_mixins/regioned_memory/__init__.py)
- [angr/storage/memory_mixins/regioned_memory/regioned_memory_mixin.py](angr/storage/memory_mixins/regioned_memory/regioned_memory_mixin.py)
- [angr/vaults.py](angr/vaults.py)

</details>



The `SimulationManager` (often referred to as `simgr`) is the primary interface for controlling symbolic execution in angr. It manages collections of `SimState` objects, organized into "stashes," and applies `ExplorationTechnique` plugins to manipulate the execution flow.

## SimulationManager (sim_manager.py)

The `SimulationManager` [angr/sim_manager.py:27-66]() acts as a container and orchestrator for multiple states. It allows stepping states forward, filtering them based on arbitrary criteria, and managing state explosions through techniques like merging or spilling.

### Stash Management
States are stored in "stashes," which are essentially named lists [angr/sim_manager.py:97]().
- **active**: States that will be stepped in the next iteration [angr/sim_manager.py:71]().
- **deadended**: States that have no further successors (e.g., program exit) [angr/sim_manager.py:174]().
- **unsat**: States that have become unsatisfiable [angr/sim_manager.py:173]().
- **errored**: States that encountered an execution error [angr/sim_manager.py:161]().
- **unconstrained**: States where the Instruction Pointer (IP) became unconstrained [angr/sim_manager.py:175]().

### Key Methods
- `step()`: Advances states in the `active` stash by one basic block or instruction [angr/sim_manager.py:339]().
- `explore()`: A high-level interface that steps until specific conditions (find/avoid) are met [angr/sim_manager.py:648]().
- `use_technique()`: Registers an `ExplorationTechnique` plugin [angr/sim_manager.py:534]().

### Data Flow: State Stepping
The following diagram illustrates how the `SimulationManager` interacts with the execution engine to produce new states and sort them into stashes.

**SimulationManager Stepping Logic**
```mermaid
graph TD
    subgraph "SimulationManager (sim_manager.py)"
        ActiveStash["_stashes['active']"]
        StepFunc["step()"]
        FilterFunc["_filter_states()"]
    end

    subgraph "Execution Engine (SuccessorsEngine)"
        EngineStep["project.factory.successors()"]
    end

    ActiveStash -->|Pop State| StepFunc
    StepFunc -->|SimState| EngineStep
    EngineStep -->|SimSuccessors| StepFunc
    StepFunc -->|New States| FilterFunc
    
    FilterFunc -->|Satisfiable| ActiveStash
    FilterFunc -->|Unsatisfiable| UnsatStash["_stashes['unsat']"]
    FilterFunc -->|IP Unconstrained| UnconstrainedStash["_stashes['unconstrained']"]
    FilterFunc -->|Error| ErroredList["_errored"]
```
Sources: [angr/sim_manager.py:339-400](), [angr/sim_manager.py:465-510]()

---

## Exploration Techniques

Exploration Techniques are plugins that hook into the `SimulationManager` lifecycle to modify its behavior. They inherit from the `ExplorationTechnique` base class [angr/exploration_techniques/base.py]().

### Built-in Techniques

| Technique | Class | Description |
| :--- | :--- | :--- |
| **DFS** | `DFS` | Implements Depth-First Search by keeping only one state in `active` and moving others to `deferred`. [angr/exploration_techniques/dfs.py]() |
| **Explorer** | `Explorer` | Used by `simgr.explore()`. Implements `find` and `avoid` logic. [angr/exploration_techniques/explorer.py]() |
| **Director** | `Director` | Uses a CFG to guide execution toward specific goals like `ExecuteAddressGoal`. [angr/exploration_techniques/director.py:113]() |
| **Tracer** | `Tracer` | Replays a concrete execution trace (e.g., from QEMU) using symbolic execution. [angr/exploration_techniques/tracer.py:130]() |
| **LoopSeer** | `LoopSeer` | Monitors and limits loop iterations to prevent path explosion. [angr/exploration_techniques/loop_seer.py]() |
| **Veritesting** | `Veritesting` | Implements Static Symbolic Execution (SSE) over code regions to reduce branching. [angr/exploration_techniques/veritesting.py]() |
| **Driller** | `DrillerCore` | Implements the "Driller" algorithm, invoking a fuzzer when symbolic execution gets stuck. [angr/exploration_techniques/driller_core.py]() |
| **Oppologist** | `Oppologist` | Attempts to "force" execution through unsupported instructions by concretizing inputs. [angr/exploration_techniques/oppologist.py]() |
| **Spiller** | `Spiller` | Serializes states to disk (using `Vault`) to manage memory usage. [angr/exploration_techniques/spiller.py]() |

### The Tracer and RepHook
The `Tracer` is a specialized technique that follows a basic block trace [angr/exploration_techniques/tracer.py:139](). It often uses `RepHook` [angr/exploration_techniques/tracer.py:48]() to optimize string operations like `rep movs` by replacing them with `SimProcedure` calls to `memcpy` or `memset` [angr/exploration_techniques/tracer.py:88-115]().

Sources: [angr/exploration_techniques/__init__.py:27-53](), [angr/exploration_techniques/tracer.py:130-160]()

---

## State Spilling and Persistence

For long-running analyses, the `Spiller` technique prevents the Python process from exhausting memory.

### Spiller Architecture
The `Spiller` works with a `Vault` [angr/vaults.py]() and a `SpillerDB` [angr/exploration_techniques/spiller_db.py]() to move states out of memory.

**State Spilling Data Flow**
```mermaid
graph LR
    subgraph "In-Memory (sim_manager.py)"
        SM["SimulationManager"]
        Active["active stash"]
    end

    subgraph "ExplorationTechnique (spiller.py)"
        SpillerTech["Spiller.step()"]
    end

    subgraph "Storage (vaults.py)"
        StateVault["Vault.store(state)"]
        Disk["LMDB / File System"]
    end

    SM -->|Threshold Exceeded| SpillerTech
    SpillerTech -->|Pickle SimState| StateVault
    StateVault --> Disk
    Disk -->|Retrieve| StateVault
    StateVault -->|Unpickle| Active
```
Sources: [angr/exploration_techniques/spiller.py:15-40](), [angr/vaults.py:10-30]()

### Key Components:
- **`Spiller`**: Monitors stash sizes and triggers spilling/unspilling based on `max_active` [angr/exploration_techniques/spiller.py]().
- **`Vault`**: Handles the actual serialization of `SimState` objects.
- **`Bucketizer`**: A related technique that groups states into "buckets" (e.g., by code coverage) to ensure diverse exploration [angr/exploration_techniques/bucketizer.py]().

---

## Advanced Search: The Director

The `Director` technique [angr/exploration_techniques/director.py:17]() uses a `KnowledgeBase` and CFG to calculate the distance between current states and target goals.

### Goals
- **`ExecuteAddressGoal`**: Targets a specific instruction pointer [angr/exploration_techniques/director.py:113]().
- **`CallFunctionGoal`**: Targets a function call, optionally with specific symbolic or concrete arguments [angr/exploration_techniques/director.py:166]().

The Director uses `networkx` to perform a Depth-First Search (DFS) on the CFG [angr/exploration_techniques/director.py:77]() to determine if a state is capable of reaching the target within `peek_blocks` [angr/exploration_techniques/director.py:132]().

Sources: [angr/exploration_techniques/director.py:17-52](), [angr/exploration_techniques/director.py:113-164]()

---

# Page: Symbolic Execution Engines

# Symbolic Execution Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/congruency_check.py](angr/analyses/congruency_check.py)
- [angr/emulator.py](angr/emulator.py)
- [angr/engines/icicle.py](angr/engines/icicle.py)
- [angr/engines/pcode/__init__.py](angr/engines/pcode/__init__.py)
- [angr/engines/pcode/behavior.py](angr/engines/pcode/behavior.py)
- [angr/engines/pcode/cc.py](angr/engines/pcode/cc.py)
- [angr/engines/pcode/emulate.py](angr/engines/pcode/emulate.py)
- [angr/engines/pcode/engine.py](angr/engines/pcode/engine.py)
- [angr/engines/pcode/lifter.py](angr/engines/pcode/lifter.py)
- [angr/engines/soot/engine.py](angr/engines/soot/engine.py)
- [angr/engines/soot/statements/goto.py](angr/engines/soot/statements/goto.py)
- [angr/engines/soot/statements/if_.py](angr/engines/soot/statements/if_.py)
- [angr/engines/unicorn.py](angr/engines/unicorn.py)
- [angr/engines/vex/claripy/ccall.py](angr/engines/vex/claripy/ccall.py)
- [angr/engines/vex/claripy/datalayer.py](angr/engines/vex/claripy/datalayer.py)
- [angr/engines/vex/heavy/actions.py](angr/engines/vex/heavy/actions.py)
- [angr/engines/vex/heavy/heavy.py](angr/engines/vex/heavy/heavy.py)
- [angr/engines/vex/light/light.py](angr/engines/vex/light/light.py)
- [angr/engines/vex/light/slicing.py](angr/engines/vex/light/slicing.py)
- [angr/exploration_techniques/tracer.py](angr/exploration_techniques/tracer.py)
- [angr/procedures/java_jni/__init__.py](angr/procedures/java_jni/__init__.py)
- [angr/procedures/java_jni/method_calls.py](angr/procedures/java_jni/method_calls.py)
- [angr/rustylib/icicle.pyi](angr/rustylib/icicle.pyi)
- [angr/sim_options.py](angr/sim_options.py)
- [angr/simos/javavm.py](angr/simos/javavm.py)
- [angr/state_plugins/javavm_classloader.py](angr/state_plugins/javavm_classloader.py)
- [angr/state_plugins/preconstrainer.py](angr/state_plugins/preconstrainer.py)
- [angr/state_plugins/scratch.py](angr/state_plugins/scratch.py)
- [angr/state_plugins/solver.py](angr/state_plugins/solver.py)
- [angr/state_plugins/unicorn_engine.py](angr/state_plugins/unicorn_engine.py)
- [angr/state_plugins/view.py](angr/state_plugins/view.py)
- [angr/storage/memory_mixins/regioned_memory/__init__.py](angr/storage/memory_mixins/regioned_memory/__init__.py)
- [angr/storage/memory_mixins/regioned_memory/regioned_memory_mixin.py](angr/storage/memory_mixins/regioned_memory/regioned_memory_mixin.py)
- [native/angr/src/icicle.rs](native/angr/src/icicle.rs)
- [tests/engines/pcode/test_emulate.py](tests/engines/pcode/test_emulate.py)
- [tests/engines/pcode/test_pcode.py](tests/engines/pcode/test_pcode.py)
- [tests/exploration_techniques/test_threading.py](tests/exploration_techniques/test_threading.py)
- [tests/factory/block/test_keystone.py](tests/factory/block/test_keystone.py)
- [tests/sim/exec_insn/test_imul.py](tests/sim/exec_insn/test_imul.py)
- [tests/sim/test_emulator.py](tests/sim/test_emulator.py)
- [tests/sim/test_icicle.py](tests/sim/test_icicle.py)

</details>



Symbolic execution engines in angr are responsible for "stepping" a `SimState` forward by executing a block of code (or a single instruction) and producing successor states. angr supports multiple engines, ranging from heavy VEX-based symbolic execution to concrete acceleration via Unicorn or Icicle.

The primary entry point for execution is the `SuccessorsEngine.process` method, which selects the appropriate engine based on the state's current architecture and configuration.

## Engine Selection and Hierarchy

Engines are implemented as mixins or subclasses of `SimEngine`. When `project.factory.successors(state)` is called, the framework iterates through available engines until one identifies itself as capable of handling the current state.

| Engine | Primary Use Case | Technology |
| :--- | :--- | :--- |
| **VEX (Heavy)** | Default symbolic execution | VEX IR, Claripy, CCalls |
| **Unicorn** | Concrete acceleration | QEMU-based Unicorn Engine |
| **P-Code** | Architectures not in VEX | Ghidra P-Code lifting |
| **Soot** | Java Analysis | Soot JVM Bytecode lifting |
| **Icicle** | Fast concrete execution | Icicle Emulator (Rust-based) |

### Engine Selection Flow
The selection logic often depends on state options such as `o.UNICORN` [angr/engines/unicorn.py:68-71]() or the architecture type (e.g., `ArchSoot`) [angr/simos/javavm.py:38-40]().

## VEX Heavy Engine

The VEX engine is the default "heavy" engine for symbolic execution. It lifts machine code into VEX Intermediate Representation (IR) and executes it statement-by-statement.

### CCalls and IROP Mappings
VEX uses "CCalls" (Common Calls) to handle complex architecture-specific operations that are difficult to represent purely in IR (e.g., x86 flag calculations).
- **Implementation**: `angr.engines.vex.claripy.ccall` provides Python implementations of these helpers [angr/engines/vex/claripy/ccall.py:1-12]().
- **Logic**: For x86, it calculates parity, zero, and overflow flags based on the operation type (ADD, SUB, etc.) [angr/engines/vex/claripy/ccall.py:154-191]().
- **Option**: Controlled by `o.DO_CCALLS`. If disabled, ccalls return unconstrained symbolic variables [angr/sim_options.py:25-28]().

### Dirty Helpers
Dirty helpers are used for side-effect-heavy instructions (e.g., `cpuid` or `xgetbv`). These are often intercepted and handled by the engine to maintain state consistency.

**Sources**: [angr/engines/vex/claripy/ccall.py](), [angr/sim_options.py](), [angr/engines/vex/heavy/heavy.py]()

## Unicorn Concrete Acceleration

The Unicorn engine provides a mechanism to execute code concretely using a CPU emulator (based on QEMU) when all inputs are concrete. This provides a massive speedup over VEX-based symbolic execution.

### Implementation and Data Flow
The integration relies on `unicornlib`, a native bridge between angr's memory model and the Unicorn emulator.
- **State Synchronization**: Before execution, registers and memory are synchronized from the `SimState` to Unicorn [angr/engines/unicorn.py:144-146]().
- **Taint Tracking**: If `UNICORN_SYM_REGS_SUPPORT` is enabled, Unicorn can handle some symbolic values by tracking taints [angr/state_plugins/unicorn_engine.py:56-65]().
- **Stop Reasons**: Unicorn stops and reverts to VEX if it encounters symbolic memory access, syscalls, or unsupported instructions [angr/state_plugins/unicorn_engine.py:126-160]().

### Unicorn Execution Diagram
Title: Unicorn Engine Integration Flow
```mermaid
graph TD
    subgraph "Python Space (angr)"
        A["SimEngineUnicorn.process()"] --> B["__check()"]
        B --> C["state.unicorn.setup()"]
        C --> D["_UC_NATIVE.start()"]
    end

    subgraph "Native Space (unicornlib)"
        D --> E["hook_mem_read/write"]
        E --> F["SimState Memory Access"]
        F --> G["Concrete Emulation"]
    end

    G --> H["STOP_SYMBOLIC_PC / STOP_SYSCALL"]
    H --> I["Return to VEX Engine"]
```
**Sources**: [angr/engines/unicorn.py](), [angr/state_plugins/unicorn_engine.py](), [angr/sim_options.py]()

## P-Code Engine (Ghidra-based)

The P-Code engine uses Ghidra's SLEIGH library via `pypcode` to lift instructions. This allows angr to support any architecture Ghidra supports.

- **Lifter**: `PcodeLifter` translates bytes into P-Code operations [angr/engines/pcode/lifter.py:166-193]().
- **IRSB**: Unlike VEX, P-Code blocks are encapsulated in a custom `IRSB` class that mimics the VEX interface for compatibility with analyses like `CFGFast` [angr/engines/pcode/lifter.py:94-111]().
- **Emulation**: `SimEnginePcode` handles the execution of these operations within the angr framework.

**Sources**: [angr/engines/pcode/lifter.py](), [angr/engines/pcode/engine.py]()

## Soot Engine (JVM)

The Soot engine handles JVM bytecode by lifting it into the Soot IR.

- **Address Space**: Uses `SootAddressDescriptor` (Method + Block Index + Statement Index) instead of raw integer addresses [angr/engines/soot/engine.py:34-37]().
- **Execution**: `SootMixin` processes successors by iterating through Soot statements [angr/engines/soot/engine.py:122-130]().
- **JNI Support**: `SimJavaVM` manages the transition between the JVM (Soot) and native code (VEX). It allocates a `jni_env` and function table in native memory to allow native libraries to call back into the JVM [angr/simos/javavm.py:78-95]().

### Soot to Native Transition
Title: JNI Interoperability Data Flow
```mermaid
graph LR
    subgraph "Soot Engine"
        S["SimSootStmt_Invoke"] --> J["jni_call"]
    end
    
    subgraph "JavaVM SimOS"
        J --> N["native_simos.state_blank()"]
        N --> H["Hook: jni_function_table"]
    end

    subgraph "VEX Engine"
        H --> V["Execute Native Lib"]
        V --> R["native_return_hook_addr"]
    end

    R --> S
```
**Sources**: [angr/engines/soot/engine.py](), [angr/simos/javavm.py](), [angr/procedures/java_jni/method_calls.py]()

## Icicle Engine

Icicle is a newer Rust-based emulator integrated via `rustylib`. It serves as a high-performance alternative to Unicorn for concrete acceleration.
- **Native Extension**: Located in `native/angr/src/icicle.rs` [native/angr/src/icicle.rs:1-10]().
- **Integration**: Exposed via `angr.engines.icicle.SimEngineIcicle`.
- **Use Case**: Preferred for fast, concrete execution traces where Unicorn's overhead is too high.

**Sources**: [angr/engines/icicle.py](), [native/angr/src/icicle.rs]()

## Engine Comparison Table

| Feature | VEX | Unicorn | P-Code | Soot |
| :--- | :--- | :--- | :--- | :--- |
| **Symbolic Execution** | Full Support | Limited (Taint) | Full Support | Full Support |
| **Performance** | Low | Very High | Low | Medium |
| **Primary IR** | VEX | Machine Code | Ghidra P-Code | Soot IR |
| **Target** | Binaries | Binaries | Any Ghidra Arch | Java/Android |

**Sources**: [angr/sim_options.py](), [angr/engines/successors.py](), [angr/analyses/congruency_check.py]()

---

# Page: State Plugins and OS Environments

# State Plugins and OS Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/reaching_definitions/call_trace.py](angr/analyses/reaching_definitions/call_trace.py)
- [angr/engines/soot/engine.py](angr/engines/soot/engine.py)
- [angr/engines/soot/statements/goto.py](angr/engines/soot/statements/goto.py)
- [angr/engines/soot/statements/if_.py](angr/engines/soot/statements/if_.py)
- [angr/misc/bug_report.py](angr/misc/bug_report.py)
- [angr/misc/hookset.py](angr/misc/hookset.py)
- [angr/misc/plugins.py](angr/misc/plugins.py)
- [angr/procedures/cgc/receive.py](angr/procedures/cgc/receive.py)
- [angr/procedures/cgc/transmit.py](angr/procedures/cgc/transmit.py)
- [angr/procedures/glibc/__errno_location.py](angr/procedures/glibc/__errno_location.py)
- [angr/procedures/java_jni/__init__.py](angr/procedures/java_jni/__init__.py)
- [angr/procedures/java_jni/method_calls.py](angr/procedures/java_jni/method_calls.py)
- [angr/procedures/libc/gets.py](angr/procedures/libc/gets.py)
- [angr/procedures/libc/realloc.py](angr/procedures/libc/realloc.py)
- [angr/procedures/linux_kernel/arm_user_helpers.py](angr/procedures/linux_kernel/arm_user_helpers.py)
- [angr/procedures/linux_kernel/fstat.py](angr/procedures/linux_kernel/fstat.py)
- [angr/procedures/linux_kernel/fstat64.py](angr/procedures/linux_kernel/fstat64.py)
- [angr/procedures/linux_kernel/stat.py](angr/procedures/linux_kernel/stat.py)
- [angr/procedures/posix/mmap.py](angr/procedures/posix/mmap.py)
- [angr/procedures/posix/read.py](angr/procedures/posix/read.py)
- [angr/procedures/posix/select.py](angr/procedures/posix/select.py)
- [angr/procedures/posix/socket.py](angr/procedures/posix/socket.py)
- [angr/procedures/win32/GetLastInputInfo.py](angr/procedures/win32/GetLastInputInfo.py)
- [angr/procedures/win32/GetProcessAffinityMask.py](angr/procedures/win32/GetProcessAffinityMask.py)
- [angr/procedures/win32/gethostbyname.py](angr/procedures/win32/gethostbyname.py)
- [angr/procedures/win32/heap.py](angr/procedures/win32/heap.py)
- [angr/procedures/win32_kernel/__fastfail.py](angr/procedures/win32_kernel/__fastfail.py)
- [angr/simos/cgc.py](angr/simos/cgc.py)
- [angr/simos/javavm.py](angr/simos/javavm.py)
- [angr/simos/linux.py](angr/simos/linux.py)
- [angr/simos/simos.py](angr/simos/simos.py)
- [angr/simos/windows.py](angr/simos/windows.py)
- [angr/state_plugins/cgc.py](angr/state_plugins/cgc.py)
- [angr/state_plugins/filesystem.py](angr/state_plugins/filesystem.py)
- [angr/state_plugins/heap/heap_base.py](angr/state_plugins/heap/heap_base.py)
- [angr/state_plugins/heap/heap_brk.py](angr/state_plugins/heap/heap_brk.py)
- [angr/state_plugins/heap/heap_freelist.py](angr/state_plugins/heap/heap_freelist.py)
- [angr/state_plugins/heap/heap_libc.py](angr/state_plugins/heap/heap_libc.py)
- [angr/state_plugins/heap/heap_ptmalloc.py](angr/state_plugins/heap/heap_ptmalloc.py)
- [angr/state_plugins/javavm_classloader.py](angr/state_plugins/javavm_classloader.py)
- [angr/state_plugins/libc.py](angr/state_plugins/libc.py)
- [angr/state_plugins/posix.py](angr/state_plugins/posix.py)
- [angr/state_plugins/scratch.py](angr/state_plugins/scratch.py)
- [angr/storage/file.py](angr/storage/file.py)
- [tests/test_load_shellcode.py](tests/test_load_shellcode.py)

</details>



This page documents the modular architecture used to represent a program's environment. This is achieved through two primary abstractions: **SimState Plugins**, which provide modular data storage and interaction logic for a `SimState`, and the **SimOS** layer, which handles OS-specific initialization, library modeling, and system call environments.

## 1. The SimState Plugin System

`SimState` itself is a relatively thin container. Its functionality is extended via `SimStatePlugin` objects. This architecture allows different execution environments (e.g., POSIX, CGC, JavaVM) to attach specialized storage and logic to a state.

### 1.1 Plugin Lifecycle and Implementation
All state plugins must inherit from the `SimStatePlugin` base class [angr/state_plugins/plugin.py](). The system uses a "Plugin Hub" pattern [angr/misc/plugins.py:13-26]() to manage these components.

*   **Registration**: Plugins are registered to the state using `state.register_plugin(name, plugin)` [angr/sim_state.py]().
*   **Data Flow**: When a state is branched (copied), every plugin's `copy()` method is invoked to ensure the new state has its own independent version of the plugin data [angr/state_plugins/plugin.py]().
*   **Initialization**: The `set_state(state)` method is called whenever a plugin is attached to a state, allowing it to maintain a reference to its parent `SimState` [angr/state_plugins/plugin.py]().

### 1.2 Key Plugins

| Plugin | Purpose | Implementation |
| :--- | :--- | :--- |
| **Solver** | Interface to the `claripy` constraint solver. | `SimSolver` |
| **POSIX** | Models file descriptors, pipes, and environment variables. | `SimSystemPosix` [angr/state_plugins/posix.py:77-81]() |
| **FS** | The emulated filesystem (VFS). | `SimFilesystem` [angr/state_plugins/filesystem.py:36-50]() |
| **Scratch** | Temporary storage for engine-specific data (VEX temps, etc.). | `SimStateScratch` [angr/state_plugins/scratch.py:16-19]() |
| **CGC** | Specialized plugin for DARPA Cyber Grand Challenge binaries. | `SimCGC` [angr/state_plugins/cgc.py]() |
| **Heap** | Models dynamic memory allocation (ptmalloc, freelist, etc.). | `SimHeapBase` [angr/state_plugins/heap/heap_base.py]() |

**Sources:** [angr/state_plugins/posix.py:77-144](), [angr/state_plugins/filesystem.py:36-74](), [angr/state_plugins/scratch.py:16-57](), [angr/misc/plugins.py:13-33]().

---

## 2. SimOS: Operating System Modeling

`SimOS` is the high-level abstraction that configures a `Project` for a specific operating system. It is responsible for initializing the `SimState` at various entry points (e.g., `state_entry`, `state_blank`) and hooking OS-specific symbols with `SimProcedures`.

### 2.1 OS-State Interaction Diagram
The following diagram illustrates how `SimOS` subclasses initialize a `SimState` and its associated plugins.

**Title: SimOS to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language: OS Environment"
        OS["Operating System (Linux/Windows)"]
        FS_ENV["Filesystem & IO"]
        SYSCALL["System Call Interface"]
    end

    subgraph "Code Entity Space: SimOS Layer"
        SimOS_Base["SimOS (Base Class)"]
        SimLinux["SimLinux"]
        SimWindows["SimWindows"]
        SimJavaVM["SimJavaVM"]
    end

    subgraph "Code Entity Space: State Plugins"
        PosixPlugin["SimSystemPosix (state.posix)"]
        FSPlugin["SimFilesystem (state.fs)"]
        ScratchPlugin["SimStateScratch (state.scratch)"]
    end

    SimOS_Base -- "configures" --> SimState["SimState"]
    SimLinux -- "inherits" --> SimOS_Base
    SimWindows -- "inherits" --> SimOS_Base
    
    SimLinux -- "initializes" --> PosixPlugin
    SimLinux -- "initializes" --> FSPlugin
    
    SimState -- "contains" --> PosixPlugin
    SimState -- "contains" --> FSPlugin
    SimState -- "contains" --> ScratchPlugin
```
**Sources:** [angr/simos/simos.py:25-40](), [angr/simos/linux.py:24-36](), [angr/simos/windows.py:38-44](), [angr/simos/javavm.py:29-31]().

### 2.2 Linux Environment (`SimLinux`)
`SimLinux` handles the complexities of the ELF environment:
*   **Loader Initialization**: Allocates memory for the Linux loader, lock/unlock functions, and thread-local storage (TLS) [angr/simos/linux.py:50-55]().
*   **Symbol Hooking**: Automatically hooks critical symbols like `__tls_get_addr` and `_dl_vdso_vsym` with internal SimProcedures [angr/simos/linux.py:69-74]().
*   **Syscall Alignment**: Configures syscall libraries based on the architecture (e.g., `i386`, `amd64`, `armhf`) [angr/simos/linux.py:127-149]().

### 2.3 Windows Environment (`SimWindows`)
`SimWindows` models the Win32 subsystem:
*   **Security Cookies**: Manages Visual Studio security cookies (`__security_cookie`) for different architectures [angr/simos/windows.py:24-26]().
*   **PEB/TIB**: Initializes the Process Environment Block and Thread Information Block for X86 states [angr/simos/windows.py:179-183]().
*   **Command Line**: Implements Windows-specific command line parsing, concatenating arguments into a single string for `_acmdln` and `_wcmdln` [angr/simos/windows.py:115-136]().

---

## 3. Specialized OS: JavaVM and JNI Support

The `SimJavaVM` environment is unique because it must bridge the gap between the Soot engine (Java bytecode) and native code execution (VEX engine) via the Java Native Interface (JNI).

### 3.1 JNI Data Flow and Architecture
When `SimJavaVM` detects JNI support, it performs a complex multi-step initialization to allow cross-engine calls.

**Title: JNI Native Bridge Data Flow**
```mermaid
graph TD
    subgraph "Java World (Soot Engine)"
        SootStmt["SimSootStmt_Invoke"]
        JavaMem["state.javavm_memory"]
    end

    subgraph "JNI Bridge (SimJavaVM)"
        JNIEnv["jni_env (Interface Pointer)"]
        JNITable["jni_function_table"]
        ReturnHook["native_return_hook_addr"]
    end

    subgraph "Native World (VEX Engine)"
        NativeLib["Native Library (.so/.dll)"]
        NativeMem["state.memory"]
        SimProc["JNISimProcedure"]
    end

    SootStmt -- "detects NATIVE attr" --> JNIEnv
    JNIEnv -- "points to" --> JNITable
    JNITable -- "hooks entries" --> SimProc
    SimProc -- "accesses" --> JavaMem
    NativeLib -- "calls back" --> JNITable
    NativeLib -- "returns via" --> ReturnHook
```
**Sources:** [angr/simos/javavm.py:34-97](), [angr/engines/soot/engine.py:160-166](), [angr/procedures/java_jni/__init__.py:18-40]().

### 3.2 Implementation Details
*   **JNI Table**: `SimJavaVM` allocates native memory for a JNI function table and hooks every entry with a `SimProcedure` that implements the JNI specification [angr/simos/javavm.py:86-94]().
*   **Native Return Hook**: A specific address is allocated and hooked with `prepare_native_return_state` to handle the transition from VEX back to the Soot engine [angr/simos/javavm.py:73-76]().
*   **Memory Access**: `JNISimProcedure` provides helper methods like `_load_from_native_memory` and `_store_in_native_memory` to facilitate data exchange between the Java heap and native buffers [angr/procedures/java_jni/__init__.py:49-80]().

---

## 4. POSIX Filesystem and IO

The POSIX environment is modeled using the `SimSystemPosix` plugin and the `SimFilesystem` plugin.

### 4.1 Virtual Filesystem (VFS)
The `SimFilesystem` manages a collection of `SimFile` objects.
*   **Normalization**: Paths are normalized into "chunks" (lists of directory names) [angr/state_plugins/filesystem.py:147-169]().
*   **Mounting**: The system supports mounting specialized filesystems, such as `PosixDevFS` (for `/dev/stdin`, etc.) and `PosixProcFS` [angr/state_plugins/posix.py:19-51]().

### 4.2 File Descriptors
`SimSystemPosix` maintains the file descriptor table (`self.fd`) [angr/state_plugins/posix.py:192]().
*   **Standard Streams**: By default, FDs 0, 1, and 2 are initialized as `SimPacketsStream` objects [angr/state_plugins/posix.py:171-190]().
*   **Duplex Descriptors**: For TTYs where stdin and stdout are the same underlying device, `SimFileDescriptorDuplex` is used [angr/state_plugins/posix.py:180-189]().

**Sources:** [angr/state_plugins/posix.py:77-197](), [angr/state_plugins/filesystem.py:36-74](), [angr/storage/file.py:51-86]().

---

# Page: Memory Model and Storage Mixins

# Memory Model and Storage Mixins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/reaching_definitions/__init__.py](angr/analyses/reaching_definitions/__init__.py)
- [angr/procedures/libc/strlen.py](angr/procedures/libc/strlen.py)
- [angr/state_plugins/gdb.py](angr/state_plugins/gdb.py)
- [angr/state_plugins/sim_action.py](angr/state_plugins/sim_action.py)
- [angr/state_plugins/sim_action_object.py](angr/state_plugins/sim_action_object.py)
- [angr/state_plugins/sim_event.py](angr/state_plugins/sim_event.py)
- [angr/state_plugins/trace_additions.py](angr/state_plugins/trace_additions.py)
- [angr/state_plugins/uc_manager.py](angr/state_plugins/uc_manager.py)
- [angr/storage/memory_mixins/__init__.py](angr/storage/memory_mixins/__init__.py)
- [angr/storage/memory_mixins/actions_mixin.py](angr/storage/memory_mixins/actions_mixin.py)
- [angr/storage/memory_mixins/address_concretization_mixin.py](angr/storage/memory_mixins/address_concretization_mixin.py)
- [angr/storage/memory_mixins/clouseau_mixin.py](angr/storage/memory_mixins/clouseau_mixin.py)
- [angr/storage/memory_mixins/conditional_store_mixin.py](angr/storage/memory_mixins/conditional_store_mixin.py)
- [angr/storage/memory_mixins/convenient_mappings_mixin.py](angr/storage/memory_mixins/convenient_mappings_mixin.py)
- [angr/storage/memory_mixins/default_filler_mixin.py](angr/storage/memory_mixins/default_filler_mixin.py)
- [angr/storage/memory_mixins/multi_value_merger_mixin.py](angr/storage/memory_mixins/multi_value_merger_mixin.py)
- [angr/storage/memory_mixins/name_resolution_mixin.py](angr/storage/memory_mixins/name_resolution_mixin.py)
- [angr/storage/memory_mixins/paged_memory/page_backer_mixins.py](angr/storage/memory_mixins/paged_memory/page_backer_mixins.py)
- [angr/storage/memory_mixins/paged_memory/paged_memory_mixin.py](angr/storage/memory_mixins/paged_memory/paged_memory_mixin.py)
- [angr/storage/memory_mixins/paged_memory/pages/cooperation.py](angr/storage/memory_mixins/paged_memory/pages/cooperation.py)
- [angr/storage/memory_mixins/paged_memory/pages/list_page.py](angr/storage/memory_mixins/paged_memory/pages/list_page.py)
- [angr/storage/memory_mixins/paged_memory/pages/mv_list_page.py](angr/storage/memory_mixins/paged_memory/pages/mv_list_page.py)
- [angr/storage/memory_mixins/paged_memory/pages/ultra_page.py](angr/storage/memory_mixins/paged_memory/pages/ultra_page.py)
- [angr/storage/memory_mixins/regioned_memory/abstract_address_descriptor.py](angr/storage/memory_mixins/regioned_memory/abstract_address_descriptor.py)
- [angr/storage/memory_mixins/regioned_memory/abstract_merger_mixin.py](angr/storage/memory_mixins/regioned_memory/abstract_merger_mixin.py)
- [angr/storage/memory_mixins/regioned_memory/region_meta_mixin.py](angr/storage/memory_mixins/regioned_memory/region_meta_mixin.py)
- [angr/storage/memory_mixins/regioned_memory/static_find_mixin.py](angr/storage/memory_mixins/regioned_memory/static_find_mixin.py)
- [angr/storage/memory_mixins/simple_interface_mixin.py](angr/storage/memory_mixins/simple_interface_mixin.py)
- [angr/storage/memory_mixins/simplification_mixin.py](angr/storage/memory_mixins/simplification_mixin.py)
- [angr/storage/memory_mixins/size_resolution_mixin.py](angr/storage/memory_mixins/size_resolution_mixin.py)
- [angr/storage/memory_mixins/slotted_memory.py](angr/storage/memory_mixins/slotted_memory.py)
- [angr/storage/memory_mixins/smart_find_mixin.py](angr/storage/memory_mixins/smart_find_mixin.py)
- [angr/storage/memory_mixins/underconstrained_mixin.py](angr/storage/memory_mixins/underconstrained_mixin.py)
- [angr/storage/memory_mixins/unwrapper_mixin.py](angr/storage/memory_mixins/unwrapper_mixin.py)
- [tests/analyses/reaching_definitions/test_rd_state.py](tests/analyses/reaching_definitions/test_rd_state.py)
- [tests/sim/test_state.py](tests/sim/test_state.py)
- [tests/storage/test_memory.py](tests/storage/test_memory.py)

</details>



Oxidizer (via angr) employs a highly modular memory architecture based on **Storage Mixins**. This system allows for the composition of complex memory behaviors—such as symbolic addressing, paging, and multi-valued results—by stacking discrete functional layers.

### The Mixin Architecture

Memory in angr is not a single class but a "cake" of mixins. Each mixin inherits from `MemoryMixin` and implements a specific part of the `load`/`store` logic. The order of these mixins determines the data flow.

#### Default Memory Composition
The standard memory model used for symbolic execution is `DefaultMemory`. It combines high-level features like name resolution and address concretization with low-level paged storage.

| Layer Type | Mixin Class | Responsibility |
|:---|:---|:---|
| **Interface** | `HexDumperMixin`, `SmartFindMixin` | Provides utility methods like `find` and `hex_dump`. |
| **Abstraction** | `NameResolutionMixin`, `SizeConcretizationMixin` | Resolves symbol names to addresses and symbolic sizes to integers. |
| **Symbolic Logic** | `AddressConcretizationMixin` | Handles symbolic addresses using concretization strategies. |
| **Optimization** | `SimplificationMixin`, `DirtyAddrsMixin` | Simplifies ASTs and tracks modified memory pages. |
| **Storage** | `PagedMemoryMixin` | Manages the mapping of addresses to physical `Page` objects. |

**Sources:**
- `DefaultMemory` definition: [angr/storage/memory_mixins/__init__.py:66-95]()
- `MemoryMixin` base: [angr/storage/memory_mixins/memory_mixin.py:1-10]() (implied)

### Memory Entity Mapping
The following diagram bridges the natural language concepts of "Memory" to the specific classes and functions in the codebase.

**Memory System Data Flow**
```mermaid
graph TD
    subgraph "High-Level Interface"
        A["SimState.memory"] --> B["AddressConcretizationMixin.load()"]
    end

    subgraph "Address Resolution"
        B --> C["_apply_concretization_strategies()"]
        C --> D["SimConcretizationStrategyRange"]
    end

    subgraph "Paged Storage"
        D --> E["PagedMemoryMixin.load()"]
        E --> F["_get_page()"]
        F --> G["UltraPage / ListPage"]
    end

    subgraph "Backers"
        G --> H["ClemoryBackerMixin"]
        H --> I["cle.Loader (Binary Data)"]
    end

    style A stroke-width:2px
    style G stroke-width:2px
    style I stroke-dasharray: 5 5
```
**Sources:**
- `AddressConcretizationMixin`: [angr/storage/memory_mixins/address_concretization_mixin.py:43-49]()
- `PagedMemoryMixin`: [angr/storage/memory_mixins/paged_memory/paged_memory_mixin.py:22-29]()
- `ClemoryBackerMixin`: [angr/storage/memory_mixins/paged_memory/page_backer_mixins.py:32-45]()

---

### Paged Memory and Page Types

The `PagedMemoryMixin` serves as the bottom-level storage dispatcher. It divides the address space into fixed-size chunks (default 0x1000 bytes) and delegates actual data management to `Page` objects.

#### Page Implementations
1.  **UltraPage**: The high-performance default. It uses a `bytearray` for concrete data and a `SortedDict` of `SimMemoryObject` for symbolic data. It uses a `symbolic_bitmap` to quickly check if a byte is symbolic [angr/storage/memory_mixins/paged_memory/pages/ultra_page.py:19-40]().
2.  **ListPage**: Stores data as a list of `SimMemoryObject` pointers. Simpler but slower for large concrete blobs [angr/storage/memory_mixins/paged_memory/pages/list_page.py:15-32]().
3.  **MVListPage (Multi-Value)**: Used in static analysis (like Reaching Definitions). It allows a single address to hold a `set` of values simultaneously [angr/storage/memory_mixins/paged_memory/pages/mv_list_page.py:18-42]().

#### Data Cooperation
Because pages can be composed of different object types (e.g., raw bitvectors vs. `SimMemoryObject`), they use `CooperationBase` to `_compose_objects` and `_decompose_objects` during cross-page loads and stores [angr/storage/memory_mixins/paged_memory/pages/cooperation.py:14-35]().

**Sources:**
- `PagedMemoryMixin` logic: [angr/storage/memory_mixins/paged_memory/paged_memory_mixin.py:118-173]()
- `UltraPage` load logic: [angr/storage/memory_mixins/paged_memory/pages/ultra_page.py:56-136]()

---

### Address Concretization

When a `load` or `store` is performed on a symbolic address, the `AddressConcretizationMixin` must resolve it to one or more concrete integers.

#### Concretization Strategies
Strategies are tried in order until one succeeds:
- **SimConcretizationStrategySingle**: Only succeeds if the address has exactly one solution.
- **SimConcretizationStrategyRange**: Resolves the address to a range of values (up to a limit, e.g., 1024) [angr/storage/memory_mixins/address_concretization_mixin.py:84-92]().
- **SimConcretizationStrategyAny**: Simply picks one valid solution [angr/storage/memory_mixins/address_concretization_mixin.py:95-97]().

#### Strategy Flow
```mermaid
sequenceDiagram
    participant M as AddressConcretizationMixin
    participant S as SimState
    participant ST as ConcretizationStrategy
    participant SL as Solver

    M->>S: _inspect(address_concretization, BP_BEFORE)
    M->>ST: strategy.concretize(solver, addr)
    ST->>SL: solver.eval_upto(addr, limit)
    SL-->>ST: [0x4000, 0x4008, ...]
    ST-->>M: [concrete_addresses]
    M->>M: Dispatch concrete load/store for each address
```
**Sources:**
- Strategy application: [angr/storage/memory_mixins/address_concretization_mixin.py:147-170]()
- Default read strategies: [angr/storage/memory_mixins/address_concretization_mixin.py:78-98]()

---

### Regioned Memory and Abstract Analysis

For static analysis (e.g., VSA or Reaching Definitions), angr uses `RegionedMemory`. Instead of a flat address space, memory is divided into regions:
- **Stack Region**: Per-function stack frames.
- **Heap Region**: Dynamically allocated memory.
- **Global Region**: Binary sections (data/bss).

`RegionedMemoryMixin` uses `AbstractAddressDescriptor` to handle addresses that are offsets within these regions [angr/storage/memory_mixins/regioned_memory/abstract_address_descriptor.py:1-10]().

#### Multi-Value Merging
In static analysis, when two paths merge, a memory location might contain values from both paths. `MultiValueMergerMixin` handles this by creating a `MultiValues` object (a mapping of offset to sets of values) [angr/storage/memory_mixins/multi_value_merger_mixin.py:1-15]().

**Sources:**
- `RegionedMemory` definition: [angr/storage/memory_mixins/__init__.py:162-183]()
- `MultiValuedMemory` definition: [angr/storage/memory_mixins/__init__.py:211-218]()
- Reaching Definitions usage: [angr/analyses/reaching_definitions/__init__.py:47-64]()

---

### Specialized Mixins

| Mixin | Functionality |
|:---|:---|
| `DefaultFillerMixin` | Returns unconstrained symbolic bytes for reads from uninitialized memory [angr/storage/memory_mixins/default_filler_mixin.py:1-10](). |
| `ClemoryBackerMixin` | Connects memory to the `cle.Loader`. If a page is missing, it fetches initial bytes from the binary segments [angr/storage/memory_mixins/paged_memory/page_backer_mixins.py:32-62](). |
| `ConvenientMappingsMixin` | Maintains reverse mappings from symbolic variable names/hashes to the memory addresses where they are stored [angr/storage/memory_mixins/convenient_mappings_mixin.py:15-35](). |
| `UnderconstrainedMixin` | Supports execution on partial programs by creating "top" values for unconstrained pointers [angr/storage/memory_mixins/underconstrained_mixin.py:1-10](). |

**Sources:**
- Mixin index: [angr/storage/memory_mixins/__init__.py:1-62]()

---

# Page: Type System and Calling Conventions

# Type System and Calling Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/calling_conventions.py](angr/calling_conventions.py)
- [angr/procedures/definitions/common/glibc.json](angr/procedures/definitions/common/glibc.json)
- [angr/procedures/definitions/glibc_decls.txt](angr/procedures/definitions/glibc_decls.txt)
- [angr/procedures/definitions/parse_glibc.py](angr/procedures/definitions/parse_glibc.py)
- [angr/sim_type.py](angr/sim_type.py)
- [angr/utils/library.py](angr/utils/library.py)
- [angr/utils/types.py](angr/utils/types.py)
- [tests/test_calling_conventions.py](tests/test_calling_conventions.py)
- [tests/types/test_simtypefunction.py](tests/types/test_simtypefunction.py)
- [tests/types/test_types.py](tests/types/test_types.py)

</details>



This section provides an overview of how angr models programming language types and Application Binary Interfaces (ABIs). The system is designed to handle both standard C types and complex Rust abstractions, providing the necessary metadata for symbolic execution, SimProcedures, and decompilation.

The type system and calling convention engine work together to define how data is structured in memory and how it is passed between function boundaries.

## System Architecture

The relationship between types, calling conventions, and variable recovery is foundational to angr's ability to produce high-level pseudocode.

### Data Flow and Code Entity Map
The following diagram illustrates how type definitions from various sources (C headers, JSON databases) are transformed into `SimType` objects and utilized by the `SimCC` engine to resolve function arguments.

**Type and ABI Entity Relationship**
```mermaid
graph TD
    subgraph "Input Space"
        C_Header["C Header Strings"]
        GLIBC_JSON["glibc.json"]
        RUST_DB["Rust Type DB"]
    end

    subgraph "Type System (Code Entity Space)"
        ST[("SimType Hierarchy")]
        ST_Base["SimType [angr/sim_type.py:37-51]"]
        ST_Func["SimTypeFunction [angr/sim_type.py:1000]"]
        ST_Struct["SimStruct [angr/sim_type.py:700]"]
        ST_Rust["RustSimEnum [angr/rust/sim_type.py:44]"]
    end

    subgraph "ABI Engine"
        CC["SimCC Subclasses [angr/calling_conventions.py]"]
        CC_AMD64["SimCCSystemVAMD64"]
        ArgSession["ArgSession"]
    end

    C_Header -->|parse_file| ST
    GLIBC_JSON -->|from_json| ST
    ST_Func -->|arg_locs| CC
    CC -->|locates| SimVariable["SimVariable (Registers/Stack)"]
```
**Sources:** [angr/sim_type.py:37-51](), [angr/calling_conventions.py:1-45](), [angr/procedures/definitions/common/glibc.json:1-25]()

---

## SimType: C and Rust Type Modeling
The `SimType` class hierarchy is the core abstraction for representing data types. It supports basic types (integers, floats), derived types (pointers, arrays), and complex types (structs, unions, and function prototypes).

*   **Hierarchy:** All types inherit from `SimType` [angr/sim_type.py:37](). Specialized classes like `SimStruct` [angr/sim_type.py:700]() and `SimTypePointer` [angr/sim_type.py:450]() model C-style memory layouts.
*   **Parsing:** angr includes a C-style parser powered by `pycparser` and `cxxheaderparser` to convert string declarations into `SimType` objects via `parse_file` [angr/sim_type.py:2000]().
*   **Serialization:** Types can be serialized to and from JSON for persistence in the `KnowledgeBase` [angr/sim_type.py:174-204]().
*   **Rust Extensions:** To support Rust decompilation, the system includes `RustSimEnum`, `RustSimTypeOption`, and `RustSimTypeResult` to handle Algebraic Data Types (ADTs) and fat pointers.

For details, see [SimType: C and Rust Type Modeling](#3.1).

**Sources:** [angr/sim_type.py:37-113](), [angr/utils/library.py:71-104]()

---

## SimCC: Calling Convention Engine
The `SimCC` (Simulation Calling Convention) engine determines how function arguments and return values are mapped to physical hardware entities like registers or stack offsets.

*   **Architecture Support:** angr implements specific ABIs for various architectures, such as `SimCCSystemVAMD64` for Linux x64 and `SimCCMicrosoftAMD64` for Windows [angr/calling_conventions.py:18-21]().
*   **Argument Allocation:** The `ArgSession` lifecycle manages the stateful allocation of arguments, ensuring that complex types (like structs passed by value) are correctly split across multiple registers or spilled to the stack [angr/calling_conventions.py:58-131]().
*   **Refinement:** The system can "refine" abstract memory locations into structured representations based on a `SimType`, allowing the decompiler to show `s->field` instead of `*(base + offset)` [angr/calling_conventions.py:133-181]().

For details, see [SimCC: Calling Convention Engine](#3.2).

**Sources:** [angr/calling_conventions.py:133-200](), [tests/test_calling_conventions.py:33-65]()

---

## Variable Recovery and Type Inference
While `SimType` and `SimCC` provide the *definitions*, the Variable Recovery subsystem discovers the *usage* of variables in a binary.

*   **Variable Recovery:** The `VariableRecoveryFast` analysis identifies `SimVariable` objects, including `SimRegisterVariable` and `SimStackVariable`, by observing how the code accesses registers and memory.
*   **Typehoon:** This is a constraint-based type inference system. It collects constraints from operations (e.g., an addition suggests integer types, a dereference suggests a pointer) and solves them to assign the most likely `SimType` to each recovered variable.
*   **Integration:** Recovered variables and their inferred types are stored in the `VariableManager` within the `KnowledgeBase`.

For details, see [Variable Recovery and Type Inference (Typehoon)](#3.3).

**Sources:** [angr/utils/types.py:79-139](), [angr/sim_type.py:21-24]()

---

## Type System Integration Map

The following table summarizes the primary classes used across the type system:

| Component | Key Classes | Responsibility |
| :--- | :--- | :--- |
| **Definitions** | `SimTypeInt`, `SimStruct`, `SimTypeFunction` | Modeling C/Rust data structures. |
| **Parsing** | `parse_file`, `convert_cproto_to_py` | Converting C source strings to objects. |
| **ABI** | `SimCC`, `SimRegArg`, `SimStackArg` | Mapping types to registers/stack. |
| **Inference** | `Typehoon`, `VariableManager` | Assigning types to raw assembly offsets. |

**Sources:** [angr/sim_type.py:37-42](), [angr/calling_conventions.py:113-130](), [angr/utils/library.py:7-12]()

---

# Page: SimType: C and Rust Type Modeling

# SimType: C and Rust Type Modeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/decompiler/structured_codegen/rust.py](angr/analyses/decompiler/structured_codegen/rust.py)
- [angr/calling_conventions.py](angr/calling_conventions.py)
- [angr/procedures/definitions/common/glibc.json](angr/procedures/definitions/common/glibc.json)
- [angr/procedures/definitions/glibc_decls.txt](angr/procedures/definitions/glibc_decls.txt)
- [angr/procedures/definitions/parse_glibc.py](angr/procedures/definitions/parse_glibc.py)
- [angr/rust/mixins/cfa_mixin.py](angr/rust/mixins/cfa_mixin.py)
- [angr/rust/mixins/dfa_mixin.py](angr/rust/mixins/dfa_mixin.py)
- [angr/rust/mixins/srda_mixin.py](angr/rust/mixins/srda_mixin.py)
- [angr/rust/optimization_passes/__init__.py](angr/rust/optimization_passes/__init__.py)
- [angr/rust/optimization_passes/alloc_simplifier.py](angr/rust/optimization_passes/alloc_simplifier.py)
- [angr/rust/optimization_passes/base.py](angr/rust/optimization_passes/base.py)
- [angr/rust/optimization_passes/cleanup_code_remover.py](angr/rust/optimization_passes/cleanup_code_remover.py)
- [angr/rust/optimization_passes/function_prototype_inference.py](angr/rust/optimization_passes/function_prototype_inference.py)
- [angr/rust/optimization_passes/struct_instantiation_simplifier.py](angr/rust/optimization_passes/struct_instantiation_simplifier.py)
- [angr/rust/optimization_passes/type_corrector.py](angr/rust/optimization_passes/type_corrector.py)
- [angr/rust/optimization_passes/utils.py](angr/rust/optimization_passes/utils.py)
- [angr/rust/sim_type.py](angr/rust/sim_type.py)
- [angr/sim_type.py](angr/sim_type.py)
- [angr/utils/library.py](angr/utils/library.py)
- [angr/utils/types.py](angr/utils/types.py)
- [tests/test_calling_conventions.py](tests/test_calling_conventions.py)
- [tests/types/test_simtypefunction.py](tests/types/test_simtypefunction.py)
- [tests/types/test_types.py](tests/types/test_types.py)

</details>



The `SimType` system provides a robust abstraction for modeling C and Rust data types within the angr framework. It facilitates type-aware analysis, memory extraction, and decompilation by providing a structured representation of types, their sizes, and their memory layouts.

## SimType Hierarchy

The base class `SimType` [angr/sim_type.py:37-40]() serves as the root for all type representations. It tracks essential metadata such as type labels, qualifiers, and architecture-specific properties like size and alignment.

### Core C Types
The system models standard C types through a hierarchy of subclasses:
*   **`SimTypeInt`**: Represents integer types. It includes properties for signedness and size [angr/sim_type.py:461-464]().
*   **`SimTypeFloat` / `SimTypeDouble`**: Represent floating-point types [angr/sim_type.py:657-670]().
*   **`SimTypePointer`**: Models pointers to other `SimType` instances [angr/sim_type.py:821-825]().
*   **`SimStruct`**: Represents C structures. It maintains an `OrderedDict` of fields and calculates offsets based on architecture-specific alignment rules [angr/sim_type.py:1003-1010]().
*   **`SimUnion`**: Models C unions where all members share the same base address [angr/sim_type.py:1260-1264]().
*   **`SimTypeFunction`**: Specifies function prototypes, including argument types and return types [angr/sim_type.py:1418-1422]().

### Data Flow: From C Header to SimType
Angr utilizes `pycparser` and `cxxheaderparser` to transform raw C/C++ declarations into `SimType` objects.

```mermaid
graph TD
    subgraph "Natural Language Space (C Source)"
        CDecl["char* name"]
        CProto["int main(int argc, char** argv)"]
    end

    subgraph "Code Entity Space (angr/sim_type.py)"
        ParseFile["parse_file()"]
        ParseType["parse_type()"]
        STP["SimTypePointer"]
        STC["SimTypeChar"]
        STF["SimTypeFunction"]
        STI["SimTypeInt"]
    end

    CDecl --> ParseType
    CProto --> ParseFile
    ParseType --> STP
    STP --> STC
    ParseFile --> STF
    STF --> STI
    STF --> STP
```
**Sources:** [angr/sim_type.py:18-20](), [angr/utils/library.py:71-93]()

## RustSimType Extensions

Oxidizer extends the standard type system to support Rust-specific abstractions through the `RustSimType` mixin [angr/rust/sim_type.py:22-29]().

### Key Rust Types
*   **`RustSimTypeInt`**: Overrides standard integers to support Rust's fixed-size naming convention (e.g., `u32`, `i64`) [angr/rust/sim_type.py:30-36]().
*   **`RustSimEnum`**: Models Rust's Algebraic Data Types (ADTs). Unlike C enums, these can carry data (variants) [angr/rust/sim_type.py:331-340]().
*   **`RustSimTypeOption` / `RustSimTypeResult`**: Specialized enums representing the `Option<T>` and `Result<T, E>` types [angr/rust/sim_type.py:662-675]().
*   **Fat Pointers**: Supported via `RustSimTypeSlice` and `RustSimTypeStrRef`, which model pointers that include metadata like length [angr/rust/sim_type.py:488-500]().

### Implementation of Rust Enums
Rust enums are modeled by calculating the layout of the discriminant and the data associated with each variant. The `StructBuilder` class in optimization passes often translates these into concrete `Struct` expressions during decompilation [angr/rust/optimization_passes/struct_instantiation_simplifier.py:26-31]().

**Sources:** [angr/rust/sim_type.py:1-41](), [angr/rust/optimization_passes/struct_instantiation_simplifier.py:132-140]()

## Serialization and JSON

`SimType` objects support bidirectional serialization to JSON, enabling persistence in the KnowledgeBase and loading from pre-defined definition files.

*   **`to_json()`**: Recursively converts a type hierarchy into a dictionary using `_ident` strings to track class types [angr/sim_type.py:174-186]().
*   **`from_json()`**: Reconstructs `SimType` objects from JSON dictionaries using the `IDENT_TO_CLS` registry [angr/sim_type.py:206-220]().
*   **`glibc.json`**: A major definition file containing thousands of serialized types for the standard C library [angr/procedures/definitions/common/glibc.json]().

**Sources:** [angr/sim_type.py:174-230](), [angr/rust/sim_type.py:59-68]()

## Integration with Analysis

The type system is a core dependency for several high-level analyses:

### Calling Convention Refinement
The `refine_locs_with_struct_type` function uses `SimType` definitions to map function arguments to specific registers or stack offsets, handling complex cases like splitting a large `SimStruct` across multiple registers [angr/calling_conventions.py:133-140]().

### Optimization and Decompilation
Rust-specific optimization passes like `AllocSimplifier` use `RustSimTypeVec` and `RustSimTypeInt` to identify and collapse heap allocation patterns into high-level constructs like `vec![...]` [angr/rust/optimization_passes/alloc_simplifier.py:113-130]().

```mermaid
graph LR
    subgraph "Analysis Components"
        VR["VariableRecovery"]
        TH["Typehoon (Inference)"]
        RD["ReachingDefinitions"]
    end

    subgraph "Type Modeling"
        ST["SimType Hierarchy"]
        KB["KnowledgeBase.types"]
    end

    RD --> VR
    VR --> TH
    TH --> ST
    ST --> KB
    KB --> DC["Decompiler Output"]
```
**Sources:** [angr/calling_conventions.py:176-181](), [angr/rust/optimization_passes/alloc_simplifier.py:119-125](), [angr/rust/mixins/srda_mixin.py:125-131]()

## Key Classes Summary

| Class | Purpose | File |
| :--- | :--- | :--- |
| `SimType` | Base class for all types | [angr/sim_type.py:37]() |
| `SimStruct` | Models C-style structures and offsets | [angr/sim_type.py:1003]() |
| `RustSimEnum` | Models Rust ADTs (Enums with data) | [angr/rust/sim_type.py:331]() |
| `RustSimTypeSlice` | Models Rust fat pointers (ptr + len) | [angr/rust/sim_type.py:488]() |
| `StructBuilder` | Reconstructs struct/array literals in AIL | [angr/rust/optimization_passes/struct_instantiation_simplifier.py:26]() |

**Sources:** [angr/sim_type.py:37-1010](), [angr/rust/sim_type.py:331-500](), [angr/rust/optimization_passes/struct_instantiation_simplifier.py:26-31]()

---

# Page: SimCC: Calling Convention Engine

# SimCC: Calling Convention Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/calling_convention/calling_convention.py](angr/analyses/calling_convention/calling_convention.py)
- [angr/analyses/calling_convention/fact_collector.py](angr/analyses/calling_convention/fact_collector.py)
- [angr/analyses/calling_convention/utils.py](angr/analyses/calling_convention/utils.py)
- [angr/analyses/complete_calling_conventions.py](angr/analyses/complete_calling_conventions.py)
- [angr/analyses/decompiler/optimization_passes/expr_op_swapper.py](angr/analyses/decompiler/optimization_passes/expr_op_swapper.py)
- [angr/analyses/decompiler/optimization_passes/inlined_string_transformation_simplifier.py](angr/analyses/decompiler/optimization_passes/inlined_string_transformation_simplifier.py)
- [angr/analyses/decompiler/optimization_passes/ite_expr_converter.py](angr/analyses/decompiler/optimization_passes/ite_expr_converter.py)
- [angr/analyses/decompiler/region_simplifiers/cascading_cond_transformer.py](angr/analyses/decompiler/region_simplifiers/cascading_cond_transformer.py)
- [angr/analyses/variable_recovery/engine_vex.py](angr/analyses/variable_recovery/engine_vex.py)
- [angr/analyses/variable_recovery/irsb_scanner.py](angr/analyses/variable_recovery/irsb_scanner.py)
- [angr/calling_conventions.py](angr/calling_conventions.py)
- [angr/procedures/definitions/common/glibc.json](angr/procedures/definitions/common/glibc.json)
- [angr/procedures/definitions/glibc_decls.txt](angr/procedures/definitions/glibc_decls.txt)
- [angr/procedures/definitions/parse_glibc.py](angr/procedures/definitions/parse_glibc.py)
- [angr/rust/optimization_passes/rust_calling_convention.py](angr/rust/optimization_passes/rust_calling_convention.py)
- [angr/sim_type.py](angr/sim_type.py)
- [angr/utils/library.py](angr/utils/library.py)
- [angr/utils/mp.py](angr/utils/mp.py)
- [angr/utils/types.py](angr/utils/types.py)
- [tests/analyses/test_calling_convention_analysis.py](tests/analyses/test_calling_convention_analysis.py)
- [tests/test_calling_conventions.py](tests/test_calling_conventions.py)
- [tests/types/test_simtypefunction.py](tests/types/test_simtypefunction.py)
- [tests/types/test_types.py](tests/types/test_types.py)

</details>



The Calling Convention Engine (`SimCC`) is the subsystem responsible for modeling how functions receive arguments and return values across different architectures and Operating Systems. It bridges the gap between high-level language constructs (like function prototypes and types) and low-level machine states (registers and stack offsets).

## Architecture Overview

The `SimCC` system is built around three primary concepts:
1.  **SimCC Subclasses**: Architecture-specific implementations of ABIs (e.g., System V AMD64, Microsoft x64).
2.  **SimFunctionArgument**: Abstractions representing where a specific piece of data lives (Register, Stack, or a combination).
3.  **ArgSession**: A stateful object used during the allocation process to track which registers or stack slots have been consumed.

### Core Component Relationships

The following diagram illustrates how `SimCC` interacts with the type system and the machine state.

**Calling Convention Logic Flow**
```mermaid
graph TD
    subgraph "Language Space"
        Proto["SimTypeFunction"]
        ST["SimType (int, struct, etc.)"]
    end

    subgraph "Logic Space"
        CC["SimCC Subclass"]
        Session["ArgSession"]
        Refine["refine_locs_with_struct_type"]
    end

    subgraph "Machine Space"
        Reg["SimRegArg (Registers)"]
        Stack["SimStackArg (Stack)"]
        Combo["SimComboArg (Mixed)"]
    end

    Proto -->|contains| ST
    CC -->|allocates via| Session
    Session -->|produces| Reg
    Session -->|produces| Stack
    ST -->|layout refined by| Refine
    Refine -->|returns| Combo
```
**Sources:** [angr/calling_conventions.py:1-50](), [angr/sim_type.py:37-51]()

---

## SimFunctionArgument Types

Arguments are rarely simple register values. Complex types like structs or large arrays may be split across multiple registers or pushed onto the stack. `SimCC` uses `SimFunctionArgument` subclasses to model these locations:

| Class | Description |
| :--- | :--- |
| `SimRegArg` | Data stored in a specific architecture register. |
| `SimStackArg` | Data stored at a specific offset relative to the stack pointer (usually at function entry). |
| `SimComboArg` | A collection of other arguments representing a single logical value split across locations. |
| `SimArrayArg` | A list of argument locations representing an array. |
| `SimStructArg` | A mapping of field names to argument locations for complex types. |

**Sources:** [angr/calling_conventions.py:112-130](), [angr/analyses/calling_convention/calling_convention.py:16-23]()

---

## The Allocation Lifecycle

The process of determining where arguments go is handled by the `ArgSession`.

### ArgSession and Allocation
When `SimCC.arg_locs()` is called with a `SimTypeFunction`, the engine initializes an `ArgSession`. This session maintains the "cursor" for registers and stack space. As each argument in the prototype is processed, the session:
1.  Determines if the type fits in the remaining available argument registers.
2.  If not, overflows the argument to the stack.
3.  Updates its internal state (e.g., incrementing the register index or stack offset).

### setup_callsite and teardown_callsite
These functions are used during symbolic execution to prepare a `SimState` for a function call:
*   **`setup_callsite`**: Takes a list of actual values (bitvectors/pointers), allocates their locations via the CC, and writes them into the state's registers and memory [angr/calling_conventions.py:87-92]().
*   **`teardown_callsite`**: Cleans up the stack and extracts the return value based on the CC's return location.

**Code Entity Mapping: Allocation Flow**
```mermaid
graph LR
    Project["angr.Project"] -->|factory.cc()| CC["SimCC subclass"]
    CC -->|arg_locs(proto)| Session["ArgSession"]
    Session -->|next_arg(type)| Loc["SimFunctionArgument"]
    
    State["SimState"] -->|setup_callsite| CC
    CC -->|set_value| Loc
    Loc -->|writes to| StateRegs["state.regs"]
    Loc -->|writes to| StateMem["state.memory"]
```
**Sources:** [angr/calling_conventions.py:58-92](), [angr/analyses/calling_convention/calling_convention.py:81-101]()

---

## Struct Layout Refinement

One of the most complex tasks of `SimCC` is "refining" how a structure is passed. Many ABIs (like System V AMD64) classify struct fields into classes (INTEGER, SSE, MEMORY).

The function `refine_locs_with_struct_type` is the primary entry point for this logic. It takes a list of word-sized locations and a `SimType` and produces a structured `SimFunctionArgument` (like `SimStructArg`) that matches the structure's fields to specific register/stack pieces [angr/calling_conventions.py:133-140]().

*   **Recursion**: The function recursively traverses `SimStruct` and `SimTypeFixedSizeArray` [angr/calling_conventions.py:166-181]().
*   **Word Splitting**: If a field spans multiple register chunks, it creates a `SimComboArg` to represent the fragmented field [angr/calling_conventions.py:152-165]().

**Sources:** [angr/calling_conventions.py:133-200]()

---

## Calling Convention Analysis

While `SimCC` defines the *rules*, the `CallingConventionAnalysis` (and `CompleteCallingConventionsAnalysis`) *recovers* which rules apply to a specific function in a binary.

### Fact Collection
The engine uses a `FactCollector` (via `SimEngineFactCollectorVEX`) to perform a light-weight static analysis of a function. It tracks:
*   **Register Reads**: Registers read before being written are potential input arguments [angr/analyses/calling_convention/fact_collector.py:56-64]().
*   **Register Writes**: Registers written before the function returns are potential return values or callee-saved registers [angr/analyses/calling_convention/fact_collector.py:73-75]().
*   **Stack Accesses**: Detects arguments passed on the stack [angr/analyses/calling_convention/fact_collector.py:77-83]().

### Analysis Modes
The analysis can operate in different modes:
1.  **FAST**: Uses `FactCollector` to quickly scan VEX IR for patterns [angr/analyses/complete_calling_conventions.py:38-42]().
2.  **VARIABLES**: Relies on full `VariableRecoveryFast` results to identify which variables are inputs [angr/analyses/complete_calling_conventions.py:39-43]().

**Sources:** [angr/analyses/calling_convention/calling_convention.py:81-101](), [angr/analyses/calling_convention/fact_collector.py:108-115](), [angr/analyses/complete_calling_conventions.py:46-71]()

---

# Page: Variable Recovery and Type Inference (Typehoon)

# Variable Recovery and Type Inference (Typehoon)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/calling_convention/calling_convention.py](angr/analyses/calling_convention/calling_convention.py)
- [angr/analyses/calling_convention/fact_collector.py](angr/analyses/calling_convention/fact_collector.py)
- [angr/analyses/calling_convention/utils.py](angr/analyses/calling_convention/utils.py)
- [angr/analyses/decompiler/optimization_passes/inlined_string_transformation_simplifier.py](angr/analyses/decompiler/optimization_passes/inlined_string_transformation_simplifier.py)
- [angr/analyses/typehoon/lifter.py](angr/analyses/typehoon/lifter.py)
- [angr/analyses/typehoon/simple_solver.py](angr/analyses/typehoon/simple_solver.py)
- [angr/analyses/typehoon/translator.py](angr/analyses/typehoon/translator.py)
- [angr/analyses/typehoon/typeconsts.py](angr/analyses/typehoon/typeconsts.py)
- [angr/analyses/typehoon/typehoon.py](angr/analyses/typehoon/typehoon.py)
- [angr/analyses/typehoon/typevars.py](angr/analyses/typehoon/typevars.py)
- [angr/analyses/variable_recovery/engine_ail.py](angr/analyses/variable_recovery/engine_ail.py)
- [angr/analyses/variable_recovery/engine_base.py](angr/analyses/variable_recovery/engine_base.py)
- [angr/analyses/variable_recovery/engine_vex.py](angr/analyses/variable_recovery/engine_vex.py)
- [angr/analyses/variable_recovery/irsb_scanner.py](angr/analyses/variable_recovery/irsb_scanner.py)
- [angr/analyses/variable_recovery/variable_recovery.py](angr/analyses/variable_recovery/variable_recovery.py)
- [angr/analyses/variable_recovery/variable_recovery_base.py](angr/analyses/variable_recovery/variable_recovery_base.py)
- [angr/analyses/variable_recovery/variable_recovery_fast.py](angr/analyses/variable_recovery/variable_recovery_fast.py)
- [angr/knowledge_plugins/variables/variable_manager.py](angr/knowledge_plugins/variables/variable_manager.py)
- [angr/rust/optimization_passes/rust_calling_convention.py](angr/rust/optimization_passes/rust_calling_convention.py)
- [angr/sim_variable.py](angr/sim_variable.py)
- [tests/analyses/test_calling_convention_analysis.py](tests/analyses/test_calling_convention_analysis.py)
- [tests/analyses/test_typehoon.py](tests/analyses/test_typehoon.py)

</details>



Variable recovery and type inference are critical stages in the decompilation pipeline. These analyses transform low-level register and memory accesses into high-level variables and assign them semantically meaningful types. angr uses a combination of abstract interpretation for variable identification and a constraint-based system called **Typehoon** for type inference.

## Variable Recovery

Variable recovery is the process of identifying distinct storage locations (registers, stack slots, or global memory) that behave as independent variables within a function.

### Variable Recovery Analyses
angr provides two primary analyses for this purpose:
1.  **`VariableRecoveryFast`**: The standard analysis used by the decompiler. It uses a data-flow-based approach to identify variables and track their uses across the Control Flow Graph (CFG) [angr/analyses/variable_recovery/variable_recovery_fast.py:48-72]().
2.  **`VariableRecovery`**: A more heavy-weight analysis that uses symbolic execution hooks to track variable access [angr/analyses/variable_recovery/variable_recovery.py:23-40]().

### SimVariable Types
Variables are represented by subclasses of `SimVariable` [angr/sim_variable.py:17-31]():
*   **`SimRegisterVariable`**: Represents a variable stored in a CPU register, identified by its register offset and size [angr/sim_variable.py:232-243]().
*   **`SimStackVariable`**: Represents a variable on the stack, identified by its offset from the stack pointer (or frame pointer) [angr/sim_variable.py:333-345]().
*   **`SimMemoryVariable`**: Represents a variable in global memory, identified by its concrete address [angr/sim_variable.py:393-404]().

### VariableManager
The `VariableManager` knowledge plugin stores the results of variable recovery. It maintains a `VariableManagerInternal` for each function [angr/knowledge_plugins/variables/variable_manager.py:82-92]().
*   **`_variables`**: An `OrderedSet` of all `SimVariable` objects identified in the function [angr/knowledge_plugins/variables/variable_manager.py:94]().
*   **`_variable_accesses`**: Tracks where each variable is read or written [angr/knowledge_plugins/variables/variable_manager.py:100]().
*   **`types`**: A `TypesStore` that maps recovered variables to their inferred `SimType` [angr/knowledge_plugins/variables/variable_manager.py:128-129]().

### Variable Recovery Engine (AIL and VEX)
Variable recovery can operate on either VEX IR or AIL.
*   **`SimEngineVRVEX`**: Scans VEX blocks to identify register and memory accesses [angr/analyses/variable_recovery/engine_vex.py:29-35]().
*   **`SimEngineVRAIL`**: Processes AIL blocks, handling virtual variables and assignments [angr/analyses/variable_recovery/engine_ail.py:29-36]().

Sources: [angr/analyses/variable_recovery/variable_recovery_fast.py](), [angr/sim_variable.py](), [angr/knowledge_plugins/variables/variable_manager.py](), [angr/analyses/variable_recovery/engine_vex.py](), [angr/analyses/variable_recovery/engine_ail.py]()

## Typehoon: Constraint-Based Type Inference

**Typehoon** is a spiritual successor to the `retypd` system. It implements polymorphic type inference for machine code by generating and solving type constraints [angr/analyses/typehoon/typehoon.py:20-32]().

### The Typehoon Pipeline

```mermaid
graph TD
    A["VariableRecoveryFast"] -->|"Generate Constraints"| B["Typehoon Analysis"]
    B -->|"Solve"| C["SimpleSolver"]
    C -->|"Lattice Mapping"| D["TypeConstant Solution"]
    D -->|"Translate"| E["TypeTranslator"]
    E -->|"SimType Output"| F["VariableManager"]
```
Sources: [angr/analyses/typehoon/typehoon.py](), [angr/analyses/typehoon/simple_solver.py](), [angr/analyses/typehoon/translator.py]()

### Key Components

#### 1. Type Variables (`TypeVariable`)
Represent unknown types for variables or expressions. `DerivedTypeVariable` allows representing types derived from others, such as a field within a struct (e.g., `TypeVar1.field_0`) [angr/analyses/typehoon/typevars.py:32]().

#### 2. Type Constraints (`TypeConstraint`)
The engine generates constraints during variable recovery:
*   **`Subtype(A, B)`**: Type A must be a subtype of B [angr/analyses/typehoon/typevars.py:14]().
*   **`Equivalence(A, B)`**: Type A must be exactly type B [angr/analyses/typehoon/typevars.py:15]().
*   **`HasField(bits, offset)`**: Indicates a variable is a struct with a field of a certain size at a specific offset [angr/analyses/typehoon/typevars.py:20]().
*   **`Load/Store`**: Constraints generated from memory operations [angr/analyses/typehoon/typevars.py:25-26]().

#### 3. Type Constants (`TypeConstant`)
The atoms of the type system, including `Int8`, `Int32`, `Pointer32`, `Pointer64`, `Struct`, and `Array` [angr/analyses/typehoon/typeconsts.py:28-233](). These form a lattice (e.g., `BASE_LATTICE_64`) used by the solver [angr/analyses/typehoon/simple_solver.py:109-128]().

#### 4. SimpleSolver
The `SimpleSolver` processes the collected constraints using a DFA-based approach to find the most specific type in the lattice that satisfies all constraints [angr/analyses/typehoon/simple_solver.py:241-250](). It builds a `Sketch` graph representing the relationships between type variables [angr/analyses/typehoon/simple_solver.py:230-240]().

#### 5. TypeTranslator
Once the `SimpleSolver` finds a solution in terms of `TypeConstant` objects, the `TypeTranslator` converts these back into angr's `SimType` system (e.g., `SimTypeInt`, `SimStruct`) for use in the final decompilation output [angr/analyses/typehoon/translator.py:11]().

Sources: [angr/analyses/typehoon/typevars.py](), [angr/analyses/typehoon/typeconsts.py](), [angr/analyses/typehoon/simple_solver.py](), [angr/analyses/typehoon/translator.py](), [angr/analyses/typehoon/typehoon.py]()

## Implementation Details

### Data Flow in Variable Recovery
The following diagram illustrates how `VariableRecoveryFast` interacts with the `SimEngine` and `VariableManager`.

```mermaid
graph LR
    subgraph "VariableRecoveryFast Analysis"
        State["VariableRecoveryFastState"]
        Engine["SimEngineVRAIL / SimEngineVRVEX"]
    end

    subgraph "Knowledge Base"
        VM["VariableManagerInternal"]
    end

    Engine -->|"Read/Write"| State
    State -->|"add_variable()"| VM
    State -->|"add_type_constraint()"| TH["Typehoon Analysis"]
    TH -->|"set_variable_type()"| VM
```
Sources: [angr/analyses/variable_recovery/variable_recovery_fast.py:48-118](), [angr/knowledge_plugins/variables/variable_manager.py:82-109](), [angr/analyses/typehoon/typehoon.py:82-131]()

### Important Functions and Classes

| Class/Function | File | Description |
| :--- | :--- | :--- |
| `VariableRecoveryFast` | [angr/analyses/variable_recovery/variable_recovery_fast.py:2088]() | The main analysis class for fast variable recovery. |
| `RichR` | [angr/analyses/variable_recovery/engine_base.py:36-53]() | Data domain for VR engines; wraps a `claripy` AST with a `TypeVariable`. |
| `_assign_to_register` | [angr/analyses/variable_recovery/engine_base.py:284]() | Logic for creating/updating register variables and generating constraints. |
| `_store` | [angr/analyses/variable_recovery/engine_base.py:534]() | Logic for memory stores, generating `Store` type constraints. |
| `SimpleSolver.solve()` | [angr/analyses/typehoon/simple_solver.py:334]() | Executes the constraint solving algorithm. |

### Type Lifter
The `TypeLifter` is responsible for converting known types (from function prototypes or DWARF) into initial type constraints that the solver must respect [angr/analyses/typehoon/lifter.py:11](). For Rust binaries, the `RustTypeLifter` handles specialized Rust types like Enums and Fat Pointers [angr/rust/typehoon/lifter.py:40]().

Sources: [angr/analyses/variable_recovery/variable_recovery_fast.py](), [angr/analyses/variable_recovery/engine_base.py](), [angr/analyses/typehoon/simple_solver.py](), [angr/analyses/typehoon/lifter.py]()

---

# Page: Control Flow Graph (CFG) Recovery

# Control Flow Graph (CFG) Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/cfg/cfg_base.py](angr/analyses/cfg/cfg_base.py)
- [angr/analyses/cfg/cfg_emulated.py](angr/analyses/cfg/cfg_emulated.py)
- [angr/analyses/cfg/cfg_fast.py](angr/analyses/cfg/cfg_fast.py)
- [angr/analyses/cfg/indirect_jump_resolvers/jumptable.py](angr/analyses/cfg/indirect_jump_resolvers/jumptable.py)
- [angr/blade.py](angr/blade.py)
- [angr/codenode.py](angr/codenode.py)
- [angr/exploration_techniques/slicecutor.py](angr/exploration_techniques/slicecutor.py)
- [angr/knowledge_plugins/cfg/__init__.py](angr/knowledge_plugins/cfg/__init__.py)
- [angr/knowledge_plugins/cfg/cfg_manager.py](angr/knowledge_plugins/cfg/cfg_manager.py)
- [angr/knowledge_plugins/cfg/cfg_model.py](angr/knowledge_plugins/cfg/cfg_model.py)
- [angr/knowledge_plugins/cfg/cfg_node.py](angr/knowledge_plugins/cfg/cfg_node.py)
- [angr/knowledge_plugins/cfg/indirect_jump.py](angr/knowledge_plugins/cfg/indirect_jump.py)
- [angr/knowledge_plugins/cfg/memory_data.py](angr/knowledge_plugins/cfg/memory_data.py)
- [angr/knowledge_plugins/functions/function.py](angr/knowledge_plugins/functions/function.py)
- [angr/knowledge_plugins/functions/function_manager.py](angr/knowledge_plugins/functions/function_manager.py)
- [angr/knowledge_plugins/variables/variable_access.py](angr/knowledge_plugins/variables/variable_access.py)
- [angr/protos/cfg.proto](angr/protos/cfg.proto)
- [angr/protos/cfg_pb2.py](angr/protos/cfg_pb2.py)
- [angr/slicer.py](angr/slicer.py)
- [tests/analyses/cfg/test_jumptables.py](tests/analyses/cfg/test_jumptables.py)
- [tests/knowledge_plugins/cfg/test_cfg_manager.py](tests/knowledge_plugins/cfg/test_cfg_manager.py)

</details>



Control Flow Graph (CFG) recovery is a foundational analysis in angr that identifies code boundaries and transitions within a binary. This process transforms a flat binary blob into a structured graph of basic blocks and edges, which serves as the input for decompilation, data-flow analysis, and symbolic execution.

angr provides two primary engines for CFG recovery: `CFGFast` (static analysis) and `CFGEmulated` (symbolic execution-based). Both interface with the `KnowledgeBase` to store results in a `CFGModel` [angr/knowledge_plugins/cfg/cfg_model.py:37-56]().

### Core Components

| Component | Code Entity | Description |
| --- | --- | --- |
| **CFG Node** | `CFGNode` | Represents a basic block, SimProcedure, or Syscall at a specific address [angr/knowledge_plugins/cfg/cfg_node.py:50-73](). |
| **CFG Model** | `CFGModel` | The underlying `networkx.DiGraph` container and associated metadata like jump tables [angr/knowledge_plugins/cfg/cfg_model.py:37-88](). |
| **CFG Manager** | `CFGManager` | Manages multiple CFG models (e.g., for different libraries or analysis passes) within the `KnowledgeBase`. |
| **Function** | `Function` | A collection of `CFGNode` objects belonging to a single logical routine [angr/knowledge_plugins/functions/function.py:89-142](). |

#### Analysis Architecture
The following diagram illustrates how the CFG recovery engines interact with the project and the knowledge base.

**CFG Recovery Data Flow**
```mermaid
graph TD
    Project["angr.Project"] --> CFGFast["CFGFast (Analysis)"]
    Project --> CFGEmulated["CFGEmulated (Analysis)"]
    
    subgraph "KnowledgeBase (kb)"
        CFGManager["CFGManager"]
        FunctionManager["FunctionManager"]
        IndirectJumps["IndirectJumpsPlugin"]
    end
    
    CFGFast --> CFGModel["CFGModel (ident='fast')"]
    CFGEmulated --> CFGModel2["CFGModel (ident='emulated')"]
    
    CFGModel --> CFGNode["CFGNode (Block/SimProc)"]
    CFGModel --> IndirectJump["IndirectJump (JumpTables)"]
    
    CFGManager --> CFGModel
    FunctionManager --> Function["Function Object"]
```
**Sources:** [angr/analyses/cfg/cfg_base.py:65-93](), [angr/knowledge_plugins/cfg/cfg_model.py:37-88](), [angr/knowledge_plugins/functions/function_manager.py:59-82]()

---

### CFGFast: Static CFG Recovery
`CFGFast` is a high-performance static analysis engine. It uses a combination of recursive descent and linear scanning to identify code. It is the default engine used by the decompiler pipeline.

*   **Performance:** Uses a `PendingJobs` queue to manage discovery [angr/analyses/cfg/cfg_fast.py:135-149]().
*   **Storage:** Utilizes `SpillingFunctionDict` with an LMDB backend to handle massive binaries without exhausting RAM [angr/knowledge_plugins/functions/function_manager.py:185-200]().
*   **Native Acceleration:** Uses `SegmentList` from `rustylib` for efficient tracking of analyzed memory regions [angr/analyses/cfg/cfg_fast.py:48-48]().

For details, see [CFGFast: Static CFG Recovery](#4.1).

### CFGEmulated: Symbolic CFG Recovery
`CFGEmulated` uses forced symbolic execution to explore the binary. While significantly slower than `CFGFast`, it provides higher accuracy in resolving complex control flow and state-dependent branches.

*   **Context Sensitivity:** Supports arbitrary levels of context sensitivity (call-stack tracking) [angr/analyses/cfg/cfg_emulated.py:199-201]().
*   **Stateful:** Tracks `SimState` during traversal to resolve targets that depend on register or memory values [angr/analyses/cfg/cfg_emulated.py:102-132]().

For details, see [CFGEmulated: Symbolic CFG Recovery](#4.2).

### Indirect Jump Resolution
A critical challenge in CFG recovery is resolving indirect jumps (e.g., jump tables, virtual calls). angr employs an `IndirectJumpResolver` architecture to plug in various strategies.

*   **JumpTableResolver:** Uses the `Blade` slicer [angr/blade.py:20-44]() and `Slicecutor` [angr/exploration_techniques/slicecutor.py]() to isolate the index calculation and resolve all possible targets [angr/analyses/cfg/indirect_jump_resolvers/jumptable.py:232-253]().
*   **Specialized Resolvers:** Includes architecture-specific resolvers for MIPS, ARM, and x86 (IAT/GOT) [angr/analyses/cfg/cfg_base.py:53-53]().

For details, see [Indirect Jump Resolution](#4.3).

### Static Analysis Passes
Once a CFG is recovered, angr can perform higher-level static analyses:
*   **VFG (Value-Flow Graph):** Tracks values using Abstract Interpretation.
*   **DDG (Data Dependence Graph):** Maps data dependencies between statements.
*   **Slicing:** Uses the `Blade` engine to perform backward or forward program slicing [angr/blade.py:20-44]().

For details, see [Static Analysis Passes: VFG, DDG, and Slicing](#4.4).

### Code Entity Mapping

**CFG Entity Relationship**
```mermaid
graph LR
    subgraph "angr.knowledge_plugins.cfg"
        Node["CFGNode"] -- "belongs to" --> Model["CFGModel"]
        Model -- "stores" --> IJ["IndirectJump"]
        IJ -- "contains" --> JT["JumptableInfo"]
    end
    
    subgraph "angr.codenode"
        Node -- "wraps" --> BlockNode["BlockNode"]
        Node -- "wraps" --> HookNode["HookNode"]
    end
    
    subgraph "angr.knowledge_plugins.functions"
        Model -- "populates" --> FM["FunctionManager"]
        FM -- "contains" --> Func["Function"]
        Func -- "composed of" --> Node
    end
```
**Sources:** [angr/knowledge_plugins/cfg/cfg_node.py:50-73](), [angr/codenode.py:84-98](), [angr/knowledge_plugins/functions/function.py:89-142](), [angr/protos/cfg_pb2.py:28-46]()

---
**Sources:**
- `angr/analyses/cfg/cfg_base.py`
- `angr/analyses/cfg/cfg_fast.py`
- `angr/analyses/cfg/cfg_emulated.py`
- `angr/knowledge_plugins/cfg/cfg_model.py`
- `angr/knowledge_plugins/cfg/cfg_node.py`
- `angr/knowledge_plugins/functions/function.py`
- `angr/knowledge_plugins/functions/function_manager.py`
- `angr/blade.py`
- `angr/codenode.py`

---

# Page: CFGFast: Static CFG Recovery

# CFGFast: Static CFG Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/cfg/cfb.py](angr/analyses/cfg/cfb.py)
- [angr/analyses/cfg/cfg_base.py](angr/analyses/cfg/cfg_base.py)
- [angr/analyses/cfg/cfg_fast.py](angr/analyses/cfg/cfg_fast.py)
- [angr/analyses/cfg/indirect_jump_resolvers/jumptable.py](angr/analyses/cfg/indirect_jump_resolvers/jumptable.py)
- [angr/analyses/decompiler/optimization_passes/win_stack_canary_simplifier.py](angr/analyses/decompiler/optimization_passes/win_stack_canary_simplifier.py)
- [angr/analyses/smc.py](angr/analyses/smc.py)
- [angr/blade.py](angr/blade.py)
- [angr/codenode.py](angr/codenode.py)
- [angr/exploration_techniques/slicecutor.py](angr/exploration_techniques/slicecutor.py)
- [angr/knowledge_plugins/cfg/__init__.py](angr/knowledge_plugins/cfg/__init__.py)
- [angr/knowledge_plugins/cfg/indirect_jump.py](angr/knowledge_plugins/cfg/indirect_jump.py)
- [angr/knowledge_plugins/functions/function.py](angr/knowledge_plugins/functions/function.py)
- [angr/knowledge_plugins/functions/function_manager.py](angr/knowledge_plugins/functions/function_manager.py)
- [angr/procedures/libc/err.py](angr/procedures/libc/err.py)
- [angr/procedures/libc/error.py](angr/procedures/libc/error.py)
- [angr/slicer.py](angr/slicer.py)
- [angr/utils/funcid.py](angr/utils/funcid.py)
- [angr/utils/tagged_interval_map.py](angr/utils/tagged_interval_map.py)
- [tests/analyses/cfg/test_cfgfast.py](tests/analyses/cfg/test_cfgfast.py)
- [tests/analyses/cfg/test_jumptables.py](tests/analyses/cfg/test_jumptables.py)
- [tests/analyses/test_cfb.py](tests/analyses/test_cfb.py)
- [tests/analyses/test_smc.py](tests/analyses/test_smc.py)
- [tests/regression/test_regression_memcmp_definite_size.py](tests/regression/test_regression_memcmp_definite_size.py)

</details>



`CFGFast` is the primary static control-flow graph recovery analysis in angr. Unlike `CFGEmulated`, which uses symbolic execution, `CFGFast` relies on static analysis, recursive disassembly, and heuristic-based scanning to recover the control flow of a binary quickly [angr/analyses/cfg/cfg_fast.py:127-128](). It is designed to handle large binaries where symbolic execution would be computationally prohibitive.

## System Overview and Core Entities

The following diagram maps the high-level recovery concepts to the specific code entities that implement them.

### Mapping: Concepts to Code Entities
```mermaid
graph TD
    subgraph "Recovery Logic"
        CFGFast["CFGFast (Analysis)"]
        PendingJobs["PendingJobs (Queue)"]
        CFGJob["CFGJob (Work Unit)"]
    end

    subgraph "Memory & Storage"
        FunctionManager["FunctionManager (Knowledge)"]
        SpillingFunctionDict["SpillingFunctionDict (LMDB)"]
        SegmentList["SegmentList (Native)"]
    end

    subgraph "Analysis Plugins"
        JumpTableResolver["JumpTableResolver"]
        IndirectJump["IndirectJump (Metadata)"]
    end

    CFGFast -->|"manages"| PendingJobs
    PendingJobs -->|"contains"| CFGJob
    CFGFast -->|"updates"| FunctionManager
    FunctionManager -->|"uses"| SpillingFunctionDict
    CFGFast -->|"tracks memory with"| SegmentList
    CFGFast -->|"resolves targets via"| JumpTableResolver
    JumpTableResolver -->|"produces"| IndirectJump
```
**Sources:** [angr/analyses/cfg/cfg_fast.py:135-141](), [angr/knowledge_plugins/functions/function_manager.py:185-192](), [angr/analyses/cfg/cfg_fast.py:48]().

## CFGJob Lifecycle and PendingJobs

The recovery process is driven by a work queue of `CFGJob` objects managed by the `PendingJobs` class [angr/analyses/cfg/cfg_fast.py:135-141]().

### Job Processing Flow
1.  **Initial Seeds**: Recovery begins with entry points, exported symbols, and known function starts.
2.  **Job Creation**: A `CFGJob` is created for each new code address.
3.  **Queue Prioritization**: `PendingJobs.pop_job()` prioritizes jobs belonging to functions already known to return, which helps in correctly identifying "FakeRet" edges (edges from a call to the instruction immediately following it) [angr/analyses/cfg/cfg_fast.py:177-205]().
4.  **Scanning**:
    *   **Active Scanning**: Recursive disassembly following direct jumps and calls.
    *   **Passive Scanning**: If the queue is empty but unanalyzed code regions remain, `CFGFast` performs a linear scan for function prologues or data references [angr/analyses/cfg/cfg_fast.py:258-268]().

### Code-to-Code Data Flow: Job Execution
```mermaid
sequenceDiagram
    participant CFGFast
    participant PJ as PendingJobs
    participant Job as CFGJob
    participant Engine as SimEngine

    CFGFast->>PJ: pop_job()
    PJ-->>CFGFast: CFGJob(addr, func_addr)
    CFGFast->>Engine: lift_and_process(addr)
    Engine-->>CFGFast: Successors (Calls, Jumps, Ret)
    CFGFast->>PJ: add_job(new_targets)
    CFGFast->>CFGFast: _analyze_function_features()
```
**Sources:** [angr/analyses/cfg/cfg_fast.py:170-175](), [angr/analyses/cfg/cfg_fast.py:177-205]().

## Function Management and Spilling

Recovering CFGs for large binaries (e.g., `ntoskrnl.exe` or large Rust binaries) can consume gigabytes of RAM. angr manages this using the `FunctionManager` and its specialized dictionary types.

### SpillingFunctionDict
The `SpillingFunctionDict` extends the standard `FunctionDict` by implementing an LRU cache backed by **LMDB** [angr/knowledge_plugins/functions/function_manager.py:185-192](). 
*   **Dirty Tracking**: Functions are only written back to disk if they have been modified (`Function._dirty = True`) [angr/knowledge_plugins/functions/function.py:42-48]().
*   **Eviction**: When the in-memory cache limit is reached, the least recently used `Function` objects are serialized to protobuf and stored in the LMDB database [angr/knowledge_plugins/functions/function_manager.py:197-200]().

### SegmentList
To track which parts of the binary's memory have been analyzed, `CFGFast` uses `SegmentList`, a native data structure implemented in `rustylib` [angr/analyses/cfg/cfg_fast.py:48](). It provides efficient interval tracking to determine "gaps" in the analysis that require passive scanning.

**Sources:** [angr/knowledge_plugins/functions/function_manager.py:185-200](), [angr/knowledge_plugins/functions/function.py:89-107]().

## Edge Detection and Function Boundaries

`CFGFast` must distinguish between different types of control flow transitions to build an accurate `FunctionManager` graph.

| Edge Type | Description | Implementation Detail |
| :--- | :--- | :--- |
| **Call** | Transition to a new function. | Creates a new `Function` entry in `FunctionManager`. |
| **FakeRet** | Edge from a call-site to the return target. | Created assuming the callee returns [angr/analyses/cfg/cfg_fast.py:99-115](). |
| **Jump** | Intra-function or tail-call transition. | Analyzed to see if it crosses function boundaries [angr/analyses/cfg/cfg_base.py:88](). |
| **Indirect Jump** | Jump via register or memory. | Handled by `IndirectJumpResolver` [angr/analyses/cfg/cfg_fast.py:51](). |

### FakeRet and Non-Returning Functions
A critical challenge is identifying functions that do not return (e.g., `exit()`, `abort()`). If a call is made to a non-returning function, `CFGFast` must **not** create a `FakeRet` edge.
*   `PendingJobs.cleanup()` is responsible for removing pending return exits if the source function is discovered to be non-returning during the analysis [angr/analyses/cfg/cfg_fast.py:207-215]().

**Sources:** [angr/analyses/cfg/cfg_fast.py:99-132](), [angr/analyses/cfg/cfg_fast.py:207-215]().

## Indirect Jump Resolution

When `CFGFast` encounters an indirect jump (e.g., `jmp rax`), it delegates resolution to the `IndirectJumpResolver` system.

### JumpTableResolver
The most common resolver is the `JumpTableResolver` [angr/analyses/cfg/indirect_jump_resolvers/jumptable.py:32](). It uses a multi-stage pipeline:
1.  **Blade**: Performs a light-weight backward slice from the jump target to find the index and base address [angr/blade.py:20-25]().
2.  **AnnotatedCFG**: Creates a restricted graph for symbolic execution [angr/exploration_techniques/slicecutor.py:11-14]().
3.  **Slicecutor**: Executes the slice using a `SimState` to concretize potential jump targets [angr/exploration_techniques/slicecutor.py:16-30]().

Resolved targets are stored as `IndirectJump` objects in the `KnowledgeBase` [angr/knowledge_plugins/cfg/indirect_jump.py]().

**Sources:** [angr/analyses/cfg/indirect_jump_resolvers/jumptable.py:24-32](), [angr/blade.py:20-25](), [angr/exploration_techniques/slicecutor.py:11-30]().

---

# Page: CFGEmulated: Symbolic CFG Recovery

# CFGEmulated: Symbolic CFG Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/cfg/cfg_emulated.py](angr/analyses/cfg/cfg_emulated.py)
- [angr/knowledge_plugins/cfg/cfg_manager.py](angr/knowledge_plugins/cfg/cfg_manager.py)
- [angr/knowledge_plugins/cfg/cfg_model.py](angr/knowledge_plugins/cfg/cfg_model.py)
- [angr/knowledge_plugins/cfg/cfg_node.py](angr/knowledge_plugins/cfg/cfg_node.py)
- [angr/knowledge_plugins/cfg/memory_data.py](angr/knowledge_plugins/cfg/memory_data.py)
- [angr/knowledge_plugins/functions/function_parser.py](angr/knowledge_plugins/functions/function_parser.py)
- [angr/knowledge_plugins/variables/variable_access.py](angr/knowledge_plugins/variables/variable_access.py)
- [angr/protos/__init__.py](angr/protos/__init__.py)
- [angr/protos/cfg.proto](angr/protos/cfg.proto)
- [angr/protos/cfg_pb2.py](angr/protos/cfg_pb2.py)
- [angr/protos/function.proto](angr/protos/function.proto)
- [angr/protos/function_pb2.py](angr/protos/function_pb2.py)
- [angr/protos/primitives.proto](angr/protos/primitives.proto)
- [angr/protos/primitives_pb2.py](angr/protos/primitives_pb2.py)
- [angr/protos/variables_pb2.py](angr/protos/variables_pb2.py)
- [angr/protos/xrefs_pb2.py](angr/protos/xrefs_pb2.py)
- [angr/utils/enums_conv.py](angr/utils/enums_conv.py)
- [tests/knowledge_plugins/cfg/test_cfg_manager.py](tests/knowledge_plugins/cfg/test_cfg_manager.py)

</details>



`CFGEmulated` is a control-flow graph recovery analysis that uses symbolic execution (via angr's `SimEngine` and `SimState` abstractions) to explore the binary. Unlike `CFGFast`, which relies on static scanning and lifting, `CFGEmulated` provides higher accuracy by tracking data flow, resolving indirect jumps through symbolic constraints, and maintaining context sensitivity.

## Overview and Comparison

`CFGEmulated` is implemented as a `ForwardAnalysis` that explores the state space of a program to discover reachable code and transitions.

| Feature | CFGFast | CFGEmulated |
| :--- | :--- | :--- |
| **Mechanism** | Static analysis / recursive descent | Symbolic execution / Emulation |
| **Accuracy** | Lower (heuristic-based) | Higher (data-flow aware) |
| **Speed** | Fast | Slow |
| **Context Sensitivity** | Limited | Fully configurable (`context_sensitivity_level`) |
| **Indirect Jumps** | Heuristics / JumpTableResolver | Symbolic resolution / Slicing |
| **Memory Tracking** | Static XRefs | Symbolic memory state |

Sources: [angr/analyses/cfg/cfg_emulated.py:161-210](), [angr/knowledge_plugins/cfg/cfg_manager.py:56-78]()

## Core Components

The following diagram maps the logical concepts of symbolic CFG recovery to the specific classes in the codebase.

### Entity Map: CFG Recovery System
```mermaid
graph TD
    subgraph "Natural Language Space"
        Analysis["CFG Analysis"]
        State["Execution State"]
        Job["Analysis Work Unit"]
        Storage["Graph Storage"]
    end

    subgraph "Code Entity Space"
        Analysis --> CFGE["CFGEmulated"]
        State --> SS["SimState"]
        Job --> CJ["CFGJob"]
        Job --> PJ["PendingJob"]
        Storage --> CM["CFGModel"]
        Storage --> CN["CFGNode"]
    end

    CFGE -- "manages" --> CJ
    CFGE -- "produces" --> CM
    CM -- "contains" --> CN
    CJ -- "wraps" --> SS
```
Sources: [angr/analyses/cfg/cfg_emulated.py:59-102](), [angr/knowledge_plugins/cfg/cfg_model.py:37-56](), [angr/knowledge_plugins/cfg/cfg_node.py:50-73]()

### CFGJob and PendingJob
In `CFGEmulated`, work is divided into `CFGJob` objects.
*   **`CFGJob`**: Represents a block to be analyzed at a specific context. It includes the `SimState`, `call_stack`, and `jumpkind` [angr/analyses/cfg/cfg_emulated.py:59-92]().
*   **`PendingJob`**: Used to handle potential returns from function calls or syscalls. If a callee is determined to be "NoReturn", the `PendingJob` is discarded; otherwise, it is resumed to explore the fall-through/return path [angr/analyses/cfg/cfg_emulated.py:102-132]().

## CFGModel and Data Management

The `CFGModel` is the central repository for recovered graph data. It is stored within the `KnowledgeBase` and managed by `CFGManager`.

### Memory Data Tracking
`CFGEmulated` (and `CFGFast`) tracks syntactic content of memory via the `MemoryData` class.
*   **`MemoryData`**: Describes the type of data at an address (e.g., String, PointerArray, Integer) [angr/knowledge_plugins/cfg/memory_data.py:40-56]().
*   **`MemoryDataSort`**: An enumeration of data types including `String`, `UnicodeString`, `GOTPLTEntry`, and `ELFHeader` [angr/knowledge_plugins/cfg/memory_data.py:7-20]().

### CFGManager
The `CFGManager` allows multiple CFG models to coexist (e.g., one generated by `CFGFast` and another by `CFGEmulated`).
*   **`get_most_accurate()`**: Heuristically selects the best available CFG, preferring `CFGEmulated` over `CFGFast` [angr/knowledge_plugins/cfg/cfg_manager.py:56-78]().

## Protobuf Serialization

CFG data is serialized using Google Protocol Buffers for persistence in `.adb` (AngrDB) files. The `Serializable` mixin is used by `CFGModel`, `CFGNode`, and `MemoryData`.

### Serialization Data Flow
```mermaid
graph LR
    subgraph "Memory Objects"
        Model["CFGModel"]
        Node["CFGNode"]
        MData["MemoryData"]
    end

    subgraph "Protobuf Messages (cfg_pb2)"
        PB_CFG["message CFG"]
        PB_Node["message CFGNode"]
        PB_MData["message MemoryData"]
    end

    Model -- "serialize_to_cmessage()" --> PB_CFG
    Node -- "serialize_to_cmessage()" --> PB_Node
    MData -- "serialize_to_cmessage()" --> PB_MData

    PB_CFG -- "contains" --> PB_Node
    PB_CFG -- "contains" --> PB_MData
```
Sources: [angr/knowledge_plugins/cfg/cfg_model.py:118-162](), [angr/knowledge_plugins/cfg/memory_data.py:139-147](), [angr/protos/cfg.proto:8-45]()

### Serialization Implementation Details
*   **`CFGModel.serialize_to_cmessage`**: Iterates through `self.graph.nodes()` and `self.graph.edges()`, converting them to `CFGNode` and `Edge` protobuf messages [angr/knowledge_plugins/cfg/cfg_model.py:118-149]().
*   **`CFGNode.parse_from_cmessage`**: Reconstructs a node from the `ea`, `size`, and `block_id` fields [angr/knowledge_plugins/cfg/cfg_node.py:245-260]().
*   **`MemoryData.fill_content`**: Uses the `loader` to populate the actual bytes for strings and other data types after deserialization [angr/knowledge_plugins/cfg/memory_data.py:107-130]().

## Key Implementation Classes

| Class | File Path | Role |
| :--- | :--- | :--- |
| `CFGEmulated` | [angr/analyses/cfg/cfg_emulated.py:161]() | The main analysis class for symbolic CFG recovery. |
| `CFGJob` | [angr/analyses/cfg/cfg_emulated.py:59]() | Represents a single unit of work (state + context). |
| `CFGModel` | [angr/knowledge_plugins/cfg/cfg_model.py:37]() | Stores the NetworkX graph and metadata. |
| `CFGNode` | [angr/knowledge_plugins/cfg/cfg_node.py:50]() | Represents a vertex in the CFG (Block, SimProcedure, or Syscall). |
| `MemoryData` | [angr/knowledge_plugins/cfg/memory_data.py:40]() | Metadata about data found in memory during CFG recovery. |
| `CFGManager` | [angr/knowledge_plugins/cfg/cfg_manager.py:10]() | KnowledgeBase plugin for managing multiple CFG instances. |

Sources: [angr/analyses/cfg/cfg_emulated.py](), [angr/knowledge_plugins/cfg/cfg_model.py](), [angr/knowledge_plugins/cfg/cfg_node.py](), [angr/knowledge_plugins/cfg/memory_data.py](), [angr/knowledge_plugins/cfg/cfg_manager.py]()

---

# Page: Indirect Jump Resolution

# Indirect Jump Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/cfg/cfg_base.py](angr/analyses/cfg/cfg_base.py)
- [angr/analyses/cfg/cfg_fast.py](angr/analyses/cfg/cfg_fast.py)
- [angr/analyses/cfg/indirect_jump_resolvers/__init__.py](angr/analyses/cfg/indirect_jump_resolvers/__init__.py)
- [angr/analyses/cfg/indirect_jump_resolvers/amd64_elf_got.py](angr/analyses/cfg/indirect_jump_resolvers/amd64_elf_got.py)
- [angr/analyses/cfg/indirect_jump_resolvers/amd64_pe_iat.py](angr/analyses/cfg/indirect_jump_resolvers/amd64_pe_iat.py)
- [angr/analyses/cfg/indirect_jump_resolvers/arm_elf_fast.py](angr/analyses/cfg/indirect_jump_resolvers/arm_elf_fast.py)
- [angr/analyses/cfg/indirect_jump_resolvers/const_resolver.py](angr/analyses/cfg/indirect_jump_resolvers/const_resolver.py)
- [angr/analyses/cfg/indirect_jump_resolvers/default_resolvers.py](angr/analyses/cfg/indirect_jump_resolvers/default_resolvers.py)
- [angr/analyses/cfg/indirect_jump_resolvers/jumptable.py](angr/analyses/cfg/indirect_jump_resolvers/jumptable.py)
- [angr/analyses/cfg/indirect_jump_resolvers/memload_resolver.py](angr/analyses/cfg/indirect_jump_resolvers/memload_resolver.py)
- [angr/analyses/cfg/indirect_jump_resolvers/mips_elf_fast.py](angr/analyses/cfg/indirect_jump_resolvers/mips_elf_fast.py)
- [angr/analyses/cfg/indirect_jump_resolvers/resolver.py](angr/analyses/cfg/indirect_jump_resolvers/resolver.py)
- [angr/analyses/cfg/indirect_jump_resolvers/x86_elf_pic_plt.py](angr/analyses/cfg/indirect_jump_resolvers/x86_elf_pic_plt.py)
- [angr/analyses/cfg/indirect_jump_resolvers/x86_pe_iat.py](angr/analyses/cfg/indirect_jump_resolvers/x86_pe_iat.py)
- [angr/blade.py](angr/blade.py)
- [angr/codenode.py](angr/codenode.py)
- [angr/exploration_techniques/slicecutor.py](angr/exploration_techniques/slicecutor.py)
- [angr/knowledge_plugins/cfg/__init__.py](angr/knowledge_plugins/cfg/__init__.py)
- [angr/knowledge_plugins/cfg/indirect_jump.py](angr/knowledge_plugins/cfg/indirect_jump.py)
- [angr/knowledge_plugins/functions/function.py](angr/knowledge_plugins/functions/function.py)
- [angr/knowledge_plugins/functions/function_manager.py](angr/knowledge_plugins/functions/function_manager.py)
- [angr/knowledge_plugins/propagations/propagation_model.py](angr/knowledge_plugins/propagations/propagation_model.py)
- [angr/slicer.py](angr/slicer.py)
- [angr/utils/vex.py](angr/utils/vex.py)
- [tests/analyses/cfg/test_cfg_rust_got_resolution.py](tests/analyses/cfg/test_cfg_rust_got_resolution.py)
- [tests/analyses/cfg/test_jumptables.py](tests/analyses/cfg/test_jumptables.py)
- [tests/analyses/test_identifier.py](tests/analyses/test_identifier.py)
- [tests/engines/test_unicorn.py](tests/engines/test_unicorn.py)
- [tests/exploration_techniques/test_driller_core.py](tests/exploration_techniques/test_driller_core.py)
- [tests/exploration_techniques/test_oppologist.py](tests/exploration_techniques/test_oppologist.py)
- [tests/exploration_techniques/test_tracer.py](tests/exploration_techniques/test_tracer.py)
- [tests/factory/test_callable.py](tests/factory/test_callable.py)
- [tests/manual/manual_real_firmware.py](tests/manual/manual_real_firmware.py)
- [tests/procedures/libc/test_strtol.py](tests/procedures/libc/test_strtol.py)
- [tests/sim/options/test_0div.py](tests/sim/options/test_0div.py)
- [tests/sim/test_fauxware.py](tests/sim/test_fauxware.py)
- [tests/state_plugins/posix/test_files.py](tests/state_plugins/posix/test_files.py)

</details>



Indirect jump resolution is a critical component of Control Flow Graph (CFG) recovery in angr. It is responsible for determining the possible targets of control flow transfers where the destination is not a literal constant (e.g., `jmp rax`, `call [ebx + 0x10]`). This process is managed through a plugin-based architecture where various `IndirectJumpResolver` implementations attempt to resolve targets based on architecture-specific patterns, binary formats, or data-flow analysis.

## The Resolver Interface

All resolvers inherit from the `IndirectJumpResolver` base class [angr/analyses/cfg/indirect_jump_resolvers/resolver.py:1](). Resolvers are categorized as either **timeless** (relying only on static information) or **stateful** (potentially requiring data propagation).

### Key Lifecycle Functions
*   `filter(cfg, addr, func_addr, block, jumpkind)`: Determines if the resolver is applicable to a specific indirect jump site [angr/analyses/cfg/indirect_jump_resolvers/mips_elf_fast.py:57-58]().
*   `resolve(cfg, addr, func_addr, block, jumpkind)`: The core logic that returns a tuple of `(resolved, targets_list)` [angr/analyses/cfg/indirect_jump_resolvers/mips_elf_fast.py:60-62]().

### Data Flow and Code Entity Map
The following diagram illustrates how `CFGFast` interacts with the resolver ecosystem to update the `KnowledgeBase`.

**Indirect Jump Resolution Data Flow**
```mermaid
graph TD
    subgraph "CFG Recovery Space"
        CFGFast["CFGFast (cfg_fast.py)"]
        PendingJobs["PendingJobs (cfg_fast.py)"]
    end

    subgraph "Resolution Space"
        DefaultResolvers["default_indirect_jump_resolvers (default_resolvers.py)"]
        JTResolver["JumpTableResolver (jumptable.py)"]
        MIPSResolver["MipsElfFastResolver (mips_elf_fast.py)"]
        ConstResolver["ConstantResolver (const_resolver.py)"]
    end

    subgraph "Knowledge Space"
        KB["KnowledgeBase"]
        IJMap["IndirectJump Map (cfg_base.py)"]
    end

    CFGFast -->|"identifies indirect jump"| IJMap
    CFGFast -->|"requests resolution"| DefaultResolvers
    DefaultResolvers -->|"instantiates"| JTResolver
    DefaultResolvers -->|"instantiates"| MIPSResolver
    
    JTResolver -->|"uses"| Blade["Blade Slicer (blade.py)"]
    JTResolver -->|"uses"| Slicecutor["Slicecutor (slicecutor.py)"]
    
    JTResolver -->|"returns targets"| CFGFast
    MIPSResolver -->|"returns targets"| CFGFast
    
    CFGFast -->|"adds new targets"| PendingJobs
    IJMap -->|"stores results"| KB
```
Sources: [angr/analyses/cfg/cfg_fast.py:26](), [angr/analyses/cfg/cfg_base.py:159-160](), [angr/analyses/cfg/indirect_jump_resolvers/default_resolvers.py:72-82]()

---

## Built-in Resolvers

### 1. JumpTableResolver
The `JumpTableResolver` is the most complex resolver, handling switch-case statements and generic jump tables [angr/analyses/cfg/indirect_jump_resolvers/jumptable.py:32](). It uses a pipeline involving slicing and symbolic execution.

*   **Blade Slicer**: Performs backward slicing from the indirect jump to find the index variable and the table base address [angr/blade.py:20-25]().
*   **JumpTableProcessor**: A specialized VEX engine that tracks data dependencies for stack and register variables to identify the jump table's structure [angr/analyses/cfg/indirect_jump_resolvers/jumptable.py:232-253]().
*   **Slicecutor**: If slicing is successful, angr uses the `Slicecutor` to symbolically execute the relevant slice and extract all possible concrete targets [angr/exploration_techniques/slicecutor.py:1]().

Sources: [angr/analyses/cfg/indirect_jump_resolvers/jumptable.py:24-28](), [angr/blade.py:20-25]()

### 2. MIPS ELF Fast Resolver
The `MipsElfFastResolver` targets MIPS binaries where external function calls are indexed via the Global Pointer (`gp`) and the `$t9` register [angr/analyses/cfg/indirect_jump_resolvers/mips_elf_fast.py:49-52]().

*   **Implementation**: It specifically handles two cases:
    1.  `$t9` is set in the current block (e.g., `lw t9, (gp)`) followed by `jalr t9` [angr/analyses/cfg/indirect_jump_resolvers/mips_elf_fast.py:154]().
    2.  `$t9` is set in predecessor blocks [angr/analyses/cfg/indirect_jump_resolvers/mips_elf_fast.py:187-188]().
*   **Data Flow**: It retrieves the `gp` value from `function.info` (recovered by `CFGFast`) to calculate the final target address [angr/analyses/cfg/indirect_jump_resolvers/mips_elf_fast.py:117-121]().

Sources: [angr/analyses/cfg/indirect_jump_resolvers/mips_elf_fast.py:129-152]()

### 3. x86/AMD64 PE IAT Resolver
These resolvers (`X86PeIatResolver`, `AMD64PeIatResolver`) resolve calls through the **Import Address Table** in Windows binaries.
*   **Mechanism**: They identify jumps or calls targeting a memory location within the IAT.
*   **Entity**: They use the `project.loader` (CLE) to map the IAT entry to the specific library function name.

Sources: [angr/analyses/cfg/indirect_jump_resolvers/default_resolvers.py:22-36](), [angr/analyses/cfg/indirect_jump_resolvers/x86_pe_iat.py:1]()

### 4. AMD64 ELF GOT Resolver
The `AMD64ElfGotResolver` resolves indirect jumps through the **Global Offset Table** (GOT) [angr/analyses/cfg/indirect_jump_resolvers/amd64_elf_got.py:1]().
*   **Mechanism**: It detects `jmp qword ptr [rip + offset]` patterns typical of PLT stubs and resolves them to the underlying library function.

Sources: [angr/analyses/cfg/indirect_jump_resolvers/default_resolvers.py:30-32]()

### 5. ARM ELF Fast Resolver
The `ArmElfFastResolver` handles ARM-specific indirect calls, often used for position-independent code (PIC) or thumb/arm mode switching [angr/analyses/cfg/indirect_jump_resolvers/arm_elf_fast.py:1]().

Sources: [angr/analyses/cfg/indirect_jump_resolvers/default_resolvers.py:48-62]()

### 6. Constant Resolver
The `ConstantResolver` is a "catch-all" resolver that runs `FastConstantPropagation` on the entire function [angr/analyses/cfg/indirect_jump_resolvers/const_resolver.py:42-46]().
*   **Constraint**: For performance, it skips functions with more than `max_func_nodes` (default 512) [angr/analyses/cfg/indirect_jump_resolvers/const_resolver.py:48-50]().
*   **Logic**: If the jump target register can be simplified to a constant after function-wide propagation, the resolver returns that constant [angr/analyses/cfg/indirect_jump_resolvers/const_resolver.py:163-172]().

Sources: [angr/analyses/cfg/indirect_jump_resolvers/const_resolver.py:64-70]()

### 7. Memory Load Resolver
The `MemoryLoadResolver` handles indirect jumps where the target is loaded from a constant, read-only memory address [angr/analyses/cfg/indirect_jump_resolvers/memload_resolver.py:1]().
*   **Mechanism**: It checks if the jump target is a result of a `Load` expression from a `Const` address and queries the loader's memory to find the stored value [angr/analyses/cfg/indirect_jump_resolvers/const_resolver.py:105-115]().

Sources: [angr/analyses/cfg/indirect_jump_resolvers/default_resolvers.py:68]()

---

## Technical Implementation Details

### Resolver Selection Logic
The `default_indirect_jump_resolvers` function in `default_resolvers.py` defines the mapping between architectures/binary formats and the appropriate resolver classes.

| Architecture | Format | Resolvers |
| :--- | :--- | :--- |
| X86 | ELF | `X86ElfPicPltResolver`, `JumpTableResolver`, `MemoryLoadResolver`, `ConstantResolver` |
| AMD64 | ELF | `AMD64ElfGotResolver`, `JumpTableResolver`, `MemoryLoadResolver`, `ConstantResolver` |
| MIPS32 | ELF | `MipsElfGotResolver`, `MipsElfFastResolver`, `JumpTableResolver` |
| PE (Any) | PE | `PeIatResolver` (Arch-specific), `JumpTableResolver`, `MemoryLoadResolver` |

Sources: [angr/analyses/cfg/indirect_jump_resolvers/default_resolvers.py:17-69]()

### Resolution in the CFG Pipeline
The following diagram maps the code entities involved in the jump resolution process during `CFGFast` execution.

**CFGFast Resolution Sequence**
```mermaid
sequenceDiagram
    participant CFG as CFGFast (cfg_fast.py)
    participant Base as CFGBase (cfg_base.py)
    participant Res as IndirectJumpResolver (resolver.py)
    participant KB as KnowledgeBase

    CFG->>Base: _resolve_indirect_jump(addr)
    Base->>Res: filter(cfg, addr, ...)
    alt filter passes
        Base->>Res: resolve(cfg, addr, ...)
        Res->>Res: _is_target_valid(cfg, target)
        Res-->>Base: (True, [targets])
        Base->>KB: Store IndirectJump object (indirect_jump.py)
    else filter fails
        Base-->>CFG: (False, [])
    end
```
Sources: [angr/analyses/cfg/cfg_base.py:159-164](), [angr/analyses/cfg/indirect_jump_resolvers/resolver.py:1](), [angr/knowledge_plugins/cfg/indirect_jump.py:1]()

---

# Page: Static Analysis Passes: VFG, DDG, and Slicing

# Static Analysis Passes: VFG, DDG, and Slicing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/__init__.py](angr/analyses/__init__.py)
- [angr/analyses/backward_slice.py](angr/analyses/backward_slice.py)
- [angr/analyses/bindiff.py](angr/analyses/bindiff.py)
- [angr/analyses/boyscout.py](angr/analyses/boyscout.py)
- [angr/analyses/cdg.py](angr/analyses/cdg.py)
- [angr/analyses/datagraph_meta.py](angr/analyses/datagraph_meta.py)
- [angr/analyses/ddg.py](angr/analyses/ddg.py)
- [angr/analyses/forward_analysis/forward_analysis.py](angr/analyses/forward_analysis/forward_analysis.py)
- [angr/analyses/forward_analysis/job_info.py](angr/analyses/forward_analysis/job_info.py)
- [angr/analyses/forward_analysis/visitors/call_graph.py](angr/analyses/forward_analysis/visitors/call_graph.py)
- [angr/analyses/forward_analysis/visitors/function_graph.py](angr/analyses/forward_analysis/visitors/function_graph.py)
- [angr/analyses/forward_analysis/visitors/graph.py](angr/analyses/forward_analysis/visitors/graph.py)
- [angr/analyses/forward_analysis/visitors/loop.py](angr/analyses/forward_analysis/visitors/loop.py)
- [angr/analyses/forward_analysis/visitors/single_node_graph.py](angr/analyses/forward_analysis/visitors/single_node_graph.py)
- [angr/analyses/loopfinder.py](angr/analyses/loopfinder.py)
- [angr/analyses/purity/__init__.py](angr/analyses/purity/__init__.py)
- [angr/analyses/purity/analysis.py](angr/analyses/purity/analysis.py)
- [angr/analyses/purity/engine.py](angr/analyses/purity/engine.py)
- [angr/analyses/stack_pointer_tracker.py](angr/analyses/stack_pointer_tracker.py)
- [angr/analyses/veritesting.py](angr/analyses/veritesting.py)
- [angr/analyses/vfg.py](angr/analyses/vfg.py)
- [angr/analyses/vsa_ddg.py](angr/analyses/vsa_ddg.py)
- [angr/annocfg.py](angr/annocfg.py)
- [angr/errors.py](angr/errors.py)
- [angr/utils/algo.py](angr/utils/algo.py)
- [tests/analyses/reaching_definitions/test_subject.py](tests/analyses/reaching_definitions/test_subject.py)
- [tests/analyses/test_purity.py](tests/analyses/test_purity.py)

</details>



This page documents the suite of static analysis engines in angr that perform data-flow and control-flow tracking beyond basic CFG recovery. These analyses provide the foundation for program slicing, vulnerability research, and advanced decompilation.

## ForwardAnalysis Framework

Most static analyses in angr that require a fix-point iteration (like VFG and RDA) are built upon the `ForwardAnalysis` framework. It provides a standardized way to manage worklists, job merging, and graph traversal.

*   **Core Logic**: Manages a worklist of "jobs" and executes them until a fix-point is reached or a limit is hit `[angr/analyses/forward_analysis/forward_analysis.py:5-15]()`.
*   **Visitors**: The framework uses "visitors" (e.g., `FunctionGraphVisitor`, `LoopVisitor`) to define the order and scope of the analysis `[angr/analyses/forward_analysis/visitors/graph.py:1-10]()`.
*   **Job Management**: Handles job delays, skipping, and merging via specific exceptions like `AngrDelayJobNotice` and `AngrJobMergingFailureNotice` `[angr/errors.py:109-128]()`.

Sources: `[angr/analyses/forward_analysis/forward_analysis.py]()`, `[angr/errors.py]()`

## Value-Flow Graph (VFG)

The VFG is an abstract interpretation engine that tracks the values of registers and memory across the program using Value-Set Analysis (VSA). Unlike a CFG, which tracks control flow, the VFG tracks the "flow" of values through `SimState` objects containing `StridedInterval` abstract domains.

### Implementation Details
*   **VFGNode**: Represents a node in the VFG, encapsulating a `SimState` at a specific program point `[angr/analyses/vfg.py:219-246]()`.
*   **Analysis Tasks**: VFG breaks analysis into `FunctionAnalysis` and `CallAnalysis` tasks to handle inter-procedural flow `[angr/analyses/vfg.py:133-186]()`.
*   **Widening and Narrowing**: To ensure termination in the presence of loops, VFG implements widening (to reach a fix-point quickly) and narrowing (to regain precision) `[angr/analyses/vfg.py:235-236]()`.

### VFG Data Flow Entity Map
The following diagram maps the VFG analysis components to their code implementations.

```mermaid
graph TD
    subgraph "Value-Flow Analysis Space"
        Project["angr.Project"]
        VFG_Analysis["VFG Analysis (vfg.py)"]
        Worklist["Worklist (ForwardAnalysis)"]
    end

    subgraph "Code Entity Space"
        VFG_Analysis -- "instantiates" --> VFGJob["VFGJob (vfg.py:41)"]
        VFG_Analysis -- "manages" --> VFGNode["VFGNode (vfg.py:219)"]
        VFGNode -- "contains" --> SimState["SimState (sim_state.py)"]
        VFGJob -- "uses" --> CallStack["CallStack (callstack.py)"]
    end

    Project -- "executes" --> VFG_Analysis
    VFG_Analysis -- "populates" --> Graph["networkx.DiGraph"]
```
Sources: `[angr/analyses/vfg.py]()`, `[angr/analyses/forward_analysis/forward_analysis.py]()`

## Data Dependence Graph (DDG)

The DDG tracks data dependencies between different code locations. angr provides two primary implementations: a fast CFG-based version and a more accurate VSA-based version (`VSA_DDG`).

### DDG (Standard)
*   **LiveDefinitions**: Tracks which variables (registers, memory, or temporaries) are currently "live" and which code location last defined them `[angr/analyses/ddg.py:100-115]()`.
*   **Definition Killing**: When a variable is overwritten, `kill_def` is called to update the mapping `[angr/analyses/ddg.py:220-230]()`.
*   **ProgramVariable**: A pair of `SimVariable` and `CodeLocation` used as nodes in the graph `[angr/analyses/ddg.py:49-59]()`.

### VSA_DDG
*   **Integration**: Uses the results of a VFG analysis to determine dependencies `[angr/analyses/vsa_ddg.py:41-59]()`.
*   **Precision**: Because it uses VSA, it can resolve dependencies through memory more accurately than the standard DDG `[angr/analyses/vsa_ddg.py:35-39]()`.

Sources: `[angr/analyses/ddg.py]()`, `[angr/analyses/vsa_ddg.py]()`

## Control Dependence Graph (CDG)

The CDG represents the control dependencies in a program. A node `Y` is control dependent on node `X` if `X` contains a conditional branch that determines whether `Y` executes.

*   **Algorithm**: Based on the dominance frontier of the post-dominator tree `[angr/analyses/cdg.py:87-94]()`.
*   **Prerequisite**: Requires a `CFGEmulated` to build the post-dominator tree `[angr/analyses/cdg.py:95-96]()`.
*   **Key Function**: `compute_dominance_frontier` is used to identify the edges of control influence `[angr/analyses/cdg.py:112-118]()`.

Sources: `[angr/analyses/cdg.py]()`, `[angr/utils/graph.py]()`

## Slicing and AnnotatedCFG

Program slicing allows a developer to extract all statements that contribute to the value of a variable at a specific point (the "slicing criterion").

### BackwardSlice
*   **Input**: Requires a CFG, CDG, and DDG `[angr/analyses/backward_slice.py:26-37]()`.
*   **Mechanism**: Traverses the DDG (for data flow) and CDG (for control flow) backwards from the target `CodeLocation` `[angr/analyses/backward_slice.py:73-81]()`.

### AnnotatedCFG
The `AnnotatedCFG` is a wrapper around a CFG that restricts execution to a specific slice.
*   **Whitelists**: Maintains a `_run_statement_whitelist` to specify exactly which statements in a block are part of the slice `[angr/annocfg.py:34-37]()`.
*   **Execution Control**: Used by symbolic execution engines to follow a specific path or slice `[angr/annocfg.py:126-134]()`.

Sources: `[angr/analyses/backward_slice.py]()`, `[angr/annocfg.py]()`

## Specialized Analysis Passes

| Analysis | Role | Key File |
| :--- | :--- | :--- |
| **BoyScout** | Identifies architecture and endianness via function prologs/epilogs matching `[angr/analyses/boyscout.py:14-23]()`. | `boyscout.py` |
| **BinDiff** | Compares two functions or binaries to find differences in constants or structure `[angr/analyses/bindiff.py:160-168]()`. | `bindiff.py` |
| **StackPointerTracker** | Statically tracks the value of the stack pointer (SP) to resolve stack-relative offsets `[angr/analyses/stack_pointer_tracker.py:25-30]()`. | `stack_pointer_tracker.py` |
| **LoopFinder** | Identifies loops and their headers/tails in a CFG `[angr/analyses/loopfinder.py]()`. | `loopfinder.py` |
| **Veritesting** | Implements Static Symbolic Execution (SSE) to condense code blocks into single constraints `[angr/analyses/veritesting.py:171-180]()`. | `veritesting.py` |

### Slicing and Dependency Entity Map

```mermaid
graph LR
    subgraph "Logic Space"
        Criterion["Slicing Criterion (CodeLocation)"]
        DataDep["Data Dependence"]
        ControlDep["Control Dependence"]
    end

    subgraph "Code Space"
        Criterion -- "defines" --> BS["BackwardSlice (backward_slice.py:18)"]
        BS -- "queries" --> DDG["DDG (ddg.py:9)"]
        BS -- "queries" --> CDG["CDG (cdg.py:13)"]
        BS -- "produces" --> AnnoCFG["AnnotatedCFG (annocfg.py:15)"]
        AnnoCFG -- "whitelists" --> Stmt["Statement Index"]
    end
```
Sources: `[angr/analyses/backward_slice.py]()`, `[angr/annocfg.py]()`, `[angr/analyses/ddg.py]()`, `[angr/analyses/cdg.py]()`

## Stack Pointer Tracker
The `StackPointerTracker` is a critical utility for decompilation and variable recovery. It uses a `ForwardAnalysis` to track the offset of the stack pointer relative to its value at function entry.

*   **Abstract State**: Uses `StackPointerTrackerState` to track register values as `OffsetVal` (base register + constant offset) `[angr/analyses/stack_pointer_tracker.py:106-120]()`.
*   **Memory Tracking**: Optionally tracks values stored on the stack to handle cases where the SP is saved and restored from memory `[angr/analyses/stack_pointer_tracker.py:231-237]()`.
*   **Inconsistency Handling**: If SP values cannot be reconciled at a merge point, the tracker marks the SP as `TOP` (unknown) `[angr/analyses/stack_pointer_tracker.py:42-43]()`.

Sources: `[angr/analyses/stack_pointer_tracker.py]()`

---

# Page: Decompiler Pipeline

# Decompiler Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/decompiler/clinic.py](angr/analyses/decompiler/clinic.py)
- [angr/analyses/decompiler/decompilation_options.py](angr/analyses/decompiler/decompilation_options.py)
- [angr/analyses/decompiler/decompiler.py](angr/analyses/decompiler/decompiler.py)
- [angr/analyses/decompiler/optimization_passes/__init__.py](angr/analyses/decompiler/optimization_passes/__init__.py)
- [angr/analyses/decompiler/optimization_passes/inlined_strlen_simplifier.py](angr/analyses/decompiler/optimization_passes/inlined_strlen_simplifier.py)
- [angr/analyses/decompiler/optimization_passes/peephole_simplifier.py](angr/analyses/decompiler/optimization_passes/peephole_simplifier.py)
- [angr/analyses/decompiler/presets/basic.py](angr/analyses/decompiler/presets/basic.py)
- [angr/analyses/decompiler/presets/fast.py](angr/analyses/decompiler/presets/fast.py)
- [angr/analyses/decompiler/presets/full.py](angr/analyses/decompiler/presets/full.py)
- [angr/analyses/decompiler/presets/preset.py](angr/analyses/decompiler/presets/preset.py)
- [angr/analyses/decompiler/structured_codegen/c.py](angr/analyses/decompiler/structured_codegen/c.py)
- [tests/analyses/decompiler/test_decompiler.py](tests/analyses/decompiler/test_decompiler.py)

</details>



The decompilation pipeline in Oxidizer (built on angr) is a multi-stage transformation process that converts binary code into high-level structured pseudocode (C or Rust). The pipeline transitions from raw machine code to VEX IR (or P-Code), then into a custom intermediate language called **AIL (Ad-Hoc Intermediate Language)**, which undergoes several rounds of optimization, variable recovery, and control-flow structuring before final code emission.

The primary entry point for this process is the `Decompiler` analysis [[angr/analyses/decompiler/decompiler.py:57-63]](), which orchestrates the interaction between the IR transformation engine (**Clinic**), the **Structurer**, and the **Code Generator**.

### Pipeline Architecture Overview

The pipeline follows a linear sequence of major stages, though many sub-stages (within Clinic) are iterative or dependent on data-flow analysis results.

Title: High-Level Decompilation Flow
```mermaid
graph TD
    subgraph "Binary Space"
        BIN["Binary File"]
    end

    subgraph "angr Core Space"
        CFG["CFGFast / CFGModel"]
        VEX["VEX IR / P-Code"]
    end

    subgraph "Decompiler Pipeline (Code Entity Space)"
        CLINIC["Clinic Analysis"]
        AIL["AIL IR (ailment.Block)"]
        OPT["Optimization Passes"]
        STRUCT["RecursiveStructurer"]
        CODEGEN["StructuredCodeGenerator"]
    end

    BIN --> CFG
    CFG --> CLINIC
    CLINIC --> VEX
    VEX --> AIL
    AIL --> OPT
    OPT --> STRUCT
    STRUCT --> CODEGEN
    CODEGEN --> RUST["Final Pseudocode (C/Rust)"]

    style CLINIC fill:none
    style STRUCT fill:none
    style CODEGEN fill:none
```
Sources: [angr/analyses/decompiler/decompiler.py:57-98](), [angr/analyses/decompiler/clinic.py:118-139]()

---

### Pipeline Components

#### 1. AIL: Ad-Hoc Intermediate Language
AIL is the primary intermediate representation used during decompilation. Unlike VEX, which is designed for symbolic execution and is very low-level, AIL is designed to be readable and easily transformable into high-level constructs. It supports concepts like virtual variables, high-level calls, and complex expressions.
For details, see [AIL: Ad-Hoc Intermediate Language](#5.1).

#### 2. Clinic: Transformation and SSA
`Clinic` is the engine responsible for converting low-level IR (VEX/P-Code) into AIL and performing initial simplifications [[angr/analyses/decompiler/clinic.py:141-144]](). It manages the transition through various `ClinicStage` levels, including SSA (Static Single Assignment) transformation for both registers (Level 0) and stack variables (Level 1) [[angr/analyses/decompiler/clinic.py:118-139]]().
For details, see [Clinic: AIL Transformation and SSA](#5.2).

#### 3. Reaching Definitions and Propagation
The pipeline relies heavily on data-flow analysis to perform optimizations. `ReachingDefinitionsAnalysis` (RDA) tracks where values are defined and used [[angr/analyses/reaching_definitions/reaching_definitions.py:35-40]](). This information is used by the `Propagator` to perform constant and copy propagation, effectively collapsing complex expression trees.
For details, see [Reaching Definitions Analysis](#5.3) and [Propagator and S-Reaching Definitions](#5.4).

#### 4. Control Flow Structuring
Once the AIL graph is optimized, it consists of basic blocks and jumps. The `RecursiveStructurer` [[angr/analyses/decompiler/structuring/recursive_structurer.py:18-22]]() converts this graph into a tree of high-level control-flow nodes (e.g., `LoopNode`, `ConditionNode`, `SwitchCaseNode`). Oxidizer defaults to the **SAILR** structuring algorithm [[angr/analyses/decompiler/decompilation_options.py:219-220]]().
For details, see [Control Flow Structuring](#5.5).

#### 5. Optimization Passes
The pipeline executes a variety of optimization passes at different stages (Pre-structuring and Post-structuring) [[angr/analyses/decompiler/optimization_passes/optimization_pass.py:11-17]](). These range from architectural simplifications (like removing stack canary checks) to high-level pattern matching (like identifying inlined `strlen` calls) [[angr/analyses/decompiler/optimization_passes/inlined_strlen_simplifier.py:13-21]]().
For details, see [Optimization Passes and Peephole Optimizations](#5.6).

#### 6. Code Generation
The final stage takes the structured tree of nodes and emits text. The `CStructuredCodeGenerator` produces C code, while the `RustStructuredCodeGenerator` handles Rust-specific syntax and idioms [[angr/analyses/decompiler/decompiler.py:33-34]]().
For details, see [Code Generation: C and Rust Backends](#5.7).

---

### Data Flow and Analysis Presets

The `Decompiler` analysis can be configured using `DecompilationPreset` objects, which define which optimization passes are active [[angr/analyses/decompiler/presets/preset.py:8-13]](). Standard presets include `full`, `fast`, and `basic` [[angr/analyses/decompiler/presets/full.py:37-38]]().

Title: Internal Decompiler Analysis Flow
```mermaid
graph LR
    subgraph "Decompiler.py"
        INIT["__init__"]
        RUN["_run_clinic"]
        ST["_run_structuring"]
        CG["_run_codegen"]
    end

    subgraph "Subsystems"
        C["Clinic (clinic.py)"]
        RS["RecursiveStructurer"]
        GEN["C/Rust CodeGen"]
    end

    INIT --> RUN
    RUN --> C
    C --> ST
    ST --> RS
    RS --> CG
    CG --> GEN
    GEN --> FINAL["codegen.text"]

    style INIT stroke-dasharray: 5 5
```
Sources: [angr/analyses/decompiler/decompiler.py:65-180](), [angr/analyses/decompiler/clinic.py:141-190]()

### Pipeline Configuration Options
Users can tune the pipeline via `DecompilationOption` instances [[angr/analyses/decompiler/decompilation_options.py:13-31]](). Common options include:
* `remove_dead_memdefs`: Aggressively prune unused stack variables [[angr/analyses/decompiler/decompilation_options.py:51-62]]().
* `structurer_cls`: Choose between `SAILR`, `Phoenix`, or `Dream` algorithms [[angr/analyses/decompiler/decompilation_options.py:213-220]]().
* `show_casts`: Toggle the visibility of type casts in the output [[angr/analyses/decompiler/decompilation_options.py:132-141]]().

Sources: [angr/analyses/decompiler/decompiler.py:1-180](), [angr/analyses/decompiler/clinic.py:1-140](), [angr/analyses/decompiler/optimization_passes/__init__.py:49-85](), [angr/analyses/decompiler/decompilation_options.py:1-220]()

---

# Page: AIL: Ad-Hoc Intermediate Language

# AIL: Ad-Hoc Intermediate Language

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/ailment/__init__.py](angr/ailment/__init__.py)
- [angr/ailment/block.py](angr/ailment/block.py)
- [angr/ailment/block_walker.py](angr/ailment/block_walker.py)
- [angr/ailment/constant.py](angr/ailment/constant.py)
- [angr/ailment/converter_common.py](angr/ailment/converter_common.py)
- [angr/ailment/converter_pcode.py](angr/ailment/converter_pcode.py)
- [angr/ailment/converter_vex.py](angr/ailment/converter_vex.py)
- [angr/ailment/expression.py](angr/ailment/expression.py)
- [angr/ailment/manager.py](angr/ailment/manager.py)
- [angr/ailment/statement.py](angr/ailment/statement.py)
- [angr/ailment/tagged_object.py](angr/ailment/tagged_object.py)
- [angr/ailment/utils.py](angr/ailment/utils.py)
- [angr/analyses/decompiler/dephication/rewriting_engine.py](angr/analyses/decompiler/dephication/rewriting_engine.py)
- [angr/analyses/decompiler/ssailification/rewriting.py](angr/analyses/decompiler/ssailification/rewriting.py)
- [angr/analyses/decompiler/ssailification/rewriting_engine.py](angr/analyses/decompiler/ssailification/rewriting_engine.py)
- [angr/analyses/decompiler/ssailification/ssailification.py](angr/analyses/decompiler/ssailification/ssailification.py)
- [angr/analyses/decompiler/ssailification/traversal.py](angr/analyses/decompiler/ssailification/traversal.py)
- [angr/analyses/decompiler/ssailification/traversal_engine.py](angr/analyses/decompiler/ssailification/traversal_engine.py)
- [angr/rust/optimization_passes/combo_register_rewriter.py](angr/rust/optimization_passes/combo_register_rewriter.py)
- [tests/ailment/test_irsb.py](tests/ailment/test_irsb.py)

</details>



The **Ad-Hoc Intermediate Language (AIL)** is a high-level intermediate representation used by angr's decompiler for program analysis and optimization. Unlike VEX or P-Code, which are designed for emulation and semantic precision at the instruction level, AIL is designed to be human-readable, structured, and easy to manipulate for decompilation passes like SSA-conversion, reaching definitions analysis, and control-flow structuring.

## Architecture and Hierarchy

AIL is organized into a three-level hierarchy: **Blocks**, **Statements**, and **Expressions**.

### Block
An `AILBlock` is a basic block containing a sequence of AIL Statements `[angr/ailment/block.py:8-29]()`. It tracks its starting address (`addr`), an optional index (`idx`) for blocks split during analysis, and the original size of the machine code it represents `[angr/ailment/block.py:25-29]()`.

### Statement
Statements represent operations with side effects (e.g., memory writes, register updates, control flow). All statements inherit from the `Statement` base class `[angr/ailment/statement.py:24]()`.

| Statement Class | Description | Key Attributes |
| :--- | :--- | :--- |
| `Assignment` | Updates a destination with an expression value. | `dst`, `src` `[angr/ailment/statement.py:57-71]()` |
| `Store` | Writes data to a memory address. | `addr`, `data`, `size`, `endness` `[angr/ailment/statement.py:176-212]()` |
| `Jump` | Unconditional transfer of control. | `target` `[angr/ailment/statement.py:313-324]()` |
| `ConditionalJump` | Branching based on a condition. | `condition`, `true_target`, `false_target` `[angr/ailment/statement.py:355-373]()` |
| `Call` | Function call representation. | `target`, `args`, `ret_expr` `[angr/ailment/statement.py:441-470]()` |
| `Return` | Return from a function. | `ret_exprs` `[angr/ailment/statement.py:612-623]()` |
| `CAS` | Atomic Compare-and-Swap. | `addr`, `data_lo/hi`, `expd_lo/hi` `[angr/ailment/statement.py:255-285]()` |

### Expression
Expressions represent computations that return a value but have no side effects. They inherit from `Expression` `[angr/ailment/expression.py:22]()`.

*   **Atoms**: Base expressions like `Const`, `Register`, `Tmp`, and `VirtualVariable` `[angr/ailment/expression.py:78-192]()`.
*   **Operations**: `UnaryOp` (e.g., Not, Neg) and `BinaryOp` (e.g., Add, Sub, CmpEQ) `[angr/ailment/expression.py:344-504]()`.
*   **Memory**: `Load` expressions represent reading from memory `[angr/ailment/expression.py:531-554]()`.
*   **Control**: `ITE` (If-Then-Else) expressions for ternary-like operations `[angr/ailment/expression.py:623-644]()`.

### Metadata and TaggedObject
Every AIL object (Block, Statement, Expression) inherits from `TaggedObject` `[angr/ailment/tagged_object.py:36]()`. This allows attaching arbitrary metadata via the `tags` dictionary, such as original instruction addresses (`ins_addr`), VEX statement indices (`vex_stmt_idx`), or type information `[angr/ailment/tagged_object.py:12-34]()`.

**Sources:** `angr/ailment/block.py`, `angr/ailment/statement.py`, `angr/ailment/expression.py`, `angr/ailment/tagged_object.py`.

## Lifting to AIL

AIL is typically produced by lifting from lower-level IRs. This process is managed by the `IRSBConverter` `[angr/ailment/__init__.py:43-59]()`.

### VEX-to-AIL
The `VEXIRSBConverter` translates PyVEX IRSBs into AIL Blocks.
1.  **Expression Mapping**: `VEXExprConverter` maps VEX expressions (like `RdTmp`, `Get`, `Unop`) to AIL equivalents `[angr/ailment/converter_vex.py:30-137]()`.
2.  **Statement Mapping**: VEX statements (like `WrTmp`, `Put`, `Store`) are converted to AIL Statements `[angr/ailment/converter_vex.py:456-478]()`.
3.  **Simplification**: During conversion, some VEX-specific artifacts (like condition code computations) are simplified or wrapped in `VEXCCallExpression` `[angr/ailment/converter_vex.py:23-24]()`.

### P-Code-to-AIL
The `PCodeIRSBConverter` handles Ghidra-based P-Code lifting `[angr/ailment/converter_pcode.py:85]()`.
1.  It iterates through P-Code operations, handling `IMARK` for instruction boundaries `[angr/ailment/converter_pcode.py:147-152]()`.
2.  Special handlers exist for complex P-Code opcodes like `COPY`, `LOAD`, `STORE`, and `BRANCH` `[angr/ailment/converter_pcode.py:115-135]()`.
3.  It manages "uniques" (temporary variables in P-Code) by remapping them to AIL `Tmp` objects `[angr/ailment/converter_pcode.py:111-113]()`.

### Data Flow: Lifting Process
The following diagram illustrates the transformation from Binary to AIL.

```mermaid
graph TD
    subgraph "Binary Space"
        BIN["Binary Instructions"]
    end

    subgraph "Lifting Engine"
        direction LR
        VEX_L["VEX Lifter"]
        PCODE_L["P-Code Lifter"]
    end

    subgraph "AIL Conversion Space"
        V_CONV["VEXIRSBConverter"]
        P_CONV["PCodeIRSBConverter"]
        MANAGER["AIL Manager"]
    end

    subgraph "Code Entity Space"
        BLOCK["ailment.Block"]
        STMT["ailment.Statement"]
        EXPR["ailment.Expression"]
    end

    BIN --> VEX_L
    BIN --> PCODE_L
    VEX_L --> V_CONV
    PCODE_L --> P_CONV
    V_CONV --> MANAGER
    P_CONV --> MANAGER
    MANAGER --> BLOCK
    BLOCK --> STMT
    STMT --> EXPR
```
**Sources:** `angr/ailment/converter_vex.py`, `angr/ailment/converter_pcode.py`, `angr/ailment/__init__.py`.

## Analysis and Transformation Patterns

AIL is designed for iterative transformation using the **Walker/Rewriter** pattern.

### AILBlockWalker
The `AILBlockWalker` provides a recursive traversal mechanism for AIL Blocks `[angr/ailment/block_walker.py:51]()`. It maintains a mapping of statement types and expression types to handler functions (e.g., `_handle_Assignment`, `_handle_BinaryOp`) `[angr/ailment/block_walker.py:57-91]()`. Developers subclass this to implement analyses like variable usage tracking.

### AILBlockRewriter
The `AILBlockRewriter` extends the walker to allow in-place or functional modification of the AIL tree. If a handler returns a new object, the rewriter replaces the old one in the parent structure.

### SSA Transformation
One of the most complex AIL transformations is **SSA-ILification**, which converts AIL into Static Single Assignment form. This involves two primary engines:
1.  **SimEngineSSATraversal**: Walks the AIL to collect all register and stack variable locations, identifying where definitions occur `[angr/analyses/decompiler/ssailification/traversal_engine.py:26-50]()`.
2.  **SimEngineSSARewriting**: Inserts `Phi` nodes and replaces standard `Register` or `Tmp` atoms with `VirtualVariable` objects containing versioned IDs `[angr/analyses/decompiler/ssailification/rewriting_engine.py:53-92]()`.

```mermaid
graph TD
    subgraph "AIL SSA Pipeline"
        direction TB
        INPUT["Original AIL Block"]
        TRAV["SimEngineSSATraversal"]
        REWRITE["SimEngineSSARewriting"]
        OUTPUT["SSA AIL Block"]
    end

    subgraph "Entity Mapping"
        REG["Register"] -- "versioned as" --> VVAR["VirtualVariable"]
        PHI_STMT["Assignment"] -- "uses" --> PHI_EXPR["Phi Expression"]
    end

    INPUT --> TRAV
    TRAV --> REWRITE
    REWRITE --> OUTPUT
    VVAR -.-> OUTPUT
    PHI_EXPR -.-> OUTPUT
```

**Sources:** `angr/ailment/block_walker.py`, `angr/analyses/decompiler/ssailification/traversal_engine.py`, `angr/analyses/decompiler/ssailification/rewriting_engine.py`, `angr/analyses/decompiler/dephication/rewriting_engine.py`.

## Key Utilities

*   **AIL Manager**: The `Manager` class (referenced in `angr/ailment/manager.py`) coordinates atom allocation (e.g., generating unique IDs for new `Tmp` or `VirtualVariable` objects) and maintains the type environment (`tyenv`) during conversion `[angr/ailment/converter_vex.py:60-63]()`.
*   **Stable Hashing**: AIL implements a custom `stable_hash` in `angr/ailment/utils.py` to ensure that structural equality is reflected in hash values, even across different Python executions `[angr/ailment/utils.py:31-34]()`.
*   **Expression Comparison**: AIL provides `likes()` and `matches()` methods. `likes()` checks for structural similarity (ignoring some metadata), while `matches()` is used for pattern matching `[angr/ailment/expression.py:52-58]()`.

**Sources:** `angr/ailment/utils.py`, `angr/ailment/expression.py`, `angr/ailment/converter_vex.py`.

---

# Page: Clinic: AIL Transformation and SSA

# Clinic: AIL Transformation and SSA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/decompiler/ail_simplifier.py](angr/analyses/decompiler/ail_simplifier.py)
- [angr/analyses/decompiler/block_simplifier.py](angr/analyses/decompiler/block_simplifier.py)
- [angr/analyses/decompiler/callsite_maker.py](angr/analyses/decompiler/callsite_maker.py)
- [angr/analyses/decompiler/clinic.py](angr/analyses/decompiler/clinic.py)
- [angr/analyses/decompiler/decompilation_options.py](angr/analyses/decompiler/decompilation_options.py)
- [angr/analyses/decompiler/decompiler.py](angr/analyses/decompiler/decompiler.py)
- [angr/analyses/decompiler/dephication/rewriting_engine.py](angr/analyses/decompiler/dephication/rewriting_engine.py)
- [angr/analyses/decompiler/ssailification/rewriting.py](angr/analyses/decompiler/ssailification/rewriting.py)
- [angr/analyses/decompiler/ssailification/rewriting_engine.py](angr/analyses/decompiler/ssailification/rewriting_engine.py)
- [angr/analyses/decompiler/ssailification/ssailification.py](angr/analyses/decompiler/ssailification/ssailification.py)
- [angr/analyses/decompiler/ssailification/traversal.py](angr/analyses/decompiler/ssailification/traversal.py)
- [angr/analyses/decompiler/ssailification/traversal_engine.py](angr/analyses/decompiler/ssailification/traversal_engine.py)
- [angr/analyses/decompiler/structured_codegen/c.py](angr/analyses/decompiler/structured_codegen/c.py)
- [angr/analyses/propagator/engine_vex.py](angr/analyses/propagator/engine_vex.py)
- [angr/analyses/propagator/propagator.py](angr/analyses/propagator/propagator.py)
- [angr/analyses/propagator/values.py](angr/analyses/propagator/values.py)
- [angr/analyses/propagator/vex_vars.py](angr/analyses/propagator/vex_vars.py)
- [angr/analyses/s_reaching_definitions/s_rda_view.py](angr/analyses/s_reaching_definitions/s_rda_view.py)
- [angr/analyses/xrefs.py](angr/analyses/xrefs.py)
- [angr/engines/light/__init__.py](angr/engines/light/__init__.py)
- [angr/engines/light/data.py](angr/engines/light/data.py)
- [angr/knowledge_plugins/key_definitions/key_definition_manager.py](angr/knowledge_plugins/key_definitions/key_definition_manager.py)
- [angr/knowledge_plugins/patches.py](angr/knowledge_plugins/patches.py)
- [angr/knowledge_plugins/propagations/states.py](angr/knowledge_plugins/propagations/states.py)
- [angr/knowledge_plugins/xrefs/xref.py](angr/knowledge_plugins/xrefs/xref.py)
- [angr/serializable.py](angr/serializable.py)
- [tests/analyses/decompiler/test_decompiler.py](tests/analyses/decompiler/test_decompiler.py)
- [tests/analyses/decompiler/test_decompiler_types.py](tests/analyses/decompiler/test_decompiler_types.py)
- [tests/analyses/decompiler/test_dogbolt_regressions.py](tests/analyses/decompiler/test_dogbolt_regressions.py)
- [tests/engines/light/test_data.py](tests/engines/light/test_data.py)

</details>



`Clinic` is a core decompiler analysis that transforms raw AIL (Ad-hoc Intermediate Language) into a refined, simplified, and SSA-form IR. It serves as the primary engine for high-level optimizations, variable recovery, and call-site normalization.

## Overview

The `Clinic` analysis manages the transition of a function from its initial lifted VEX-to-AIL state into a structured form suitable for control-flow recovery and code generation. It operates through a series of discrete stages, utilizing Static Single Assignment (SSA) to track data flow across registers and stack variables.

### Key Components
*   **ClinicMode**: Defines the purpose of the analysis, either for full decompilation (`DECOMPILE`) or metadata collection (`COLLECT_DATA_REFS`) [[angr/analyses/decompiler/clinic.py:95-101]]().
*   **ClinicStage**: An enumeration of the pipeline phases, from graph conversion to semantic naming [[angr/analyses/decompiler/clinic.py:118-139]]().
*   **SSAILification**: The process of converting standard AIL into SSA form [[angr/analyses/decompiler/ssailification/ssailification.py:12-25]]().
*   **AILSimplifier**: A suite of function-level optimizations including constant propagation and dead code elimination [[angr/analyses/decompiler/ail_simplifier.py:156-181]]().

### Clinic Pipeline Data Flow
The following diagram illustrates how a `Function` is processed through the `Clinic` stages to produce a refined AIL graph.

**Clinic Analysis Pipeline**
```mermaid
graph TD
    subgraph "Input Space"
        Func["Function (angr.knowledge_plugins.functions.Function)"]
        VEX["VEX IRSB"]
    end

    subgraph "Clinic (angr.analyses.decompiler.clinic.Clinic)"
        Init["INITIALIZATION"]
        Conv["AIL_GRAPH_CONVERSION"]
        SSA0["SSA_LEVEL0 (Registers)"]
        SSA1["SSA_LEVEL1 (Stack)"]
        Simp["AILSimplifier"]
        CallM["CallSiteMaker"]
    end

    subgraph "Output Space"
        AILGraph["Refined AIL Graph (networkx.DiGraph)"]
    end

    Func --> Init
    VEX --> Conv
    Init --> Conv
    Conv --> SSA0
    SSA0 --> SSA1
    SSA1 --> Simp
    Simp --> CallM
    CallM --> AILGraph
```
**Sources:** [[angr/analyses/decompiler/clinic.py:118-139]](), [[angr/analyses/decompiler/clinic.py:141-190]]().

---

## SSA Transformation: SSAILification

SSAILification is the process of transforming AIL into Static Single Assignment form. In `Oxidizer/angr`, this is split into two levels:
1.  **Level 0**: SSA for registers.
2.  **Level 1**: SSA for stack variables.

### Traversal and Rewriting
The transformation uses two specialized engines:
*   **SimEngineSSATraversal**: Scans the AIL blocks to collect all register and stack variable locations, linking them to their block of creation [[angr/analyses/decompiler/ssailification/traversal_engine.py:26-50]]().
*   **SimEngineSSARewriting**: Inserts Phi functions (`ailment.expression.Phi`) and replaces variable uses with versioned `VirtualVariable` instances [[angr/analyses/decompiler/ssailification/rewriting_engine.py:53-75]]().

**SSA Transformation Logic**
```mermaid
graph LR
    subgraph "Engine Space"
        T["SimEngineSSATraversal"]
        R["SimEngineSSARewriting"]
    end

    subgraph "State Space"
        TS["TraversalState"]
        RS["RewritingState"]
    end

    subgraph "Code Entity Space"
        VVar["VirtualVariable (ailment.expression.VirtualVariable)"]
        Phi["Phi Assignment (angr.utils.ssa.is_phi_assignment)"]
    end

    T -- "Collects Locs" --> TS
    TS -- "Feeds" --> R
    R -- "Updates" --> RS
    R -- "Generates" --> VVar
    R -- "Inserts" --> Phi
```
**Sources:** [[angr/analyses/decompiler/ssailification/traversal_engine.py:26-50]](), [[angr/analyses/decompiler/ssailification/rewriting_engine.py:53-100]]().

---

## AIL Simplification and RDA Integration

The `AILSimplifier` performs high-level optimizations by leveraging `ReachingDefinitionsAnalysis` (RDA) and `Propagator`.

### Reaching Definitions Analysis (RDA)
`Clinic` uses `SReachingDefinitionsAnalysis` to track `Definition` and `Atom` objects across the AIL graph [[angr/analyses/decompiler/ail_simplifier.py:184-185]](). This allows the simplifier to determine if a variable is dead or if its value can be safely propagated.

### Key Simplification Passes
*   **Constant Propagation**: Uses `SPropagatorAnalysis` to replace variables with constant values [[angr/analyses/decompiler/ail_simplifier.py:185]]().
*   **Dead Assignment Elimination**: Removes assignments to registers or memory that are never used [[angr/analyses/decompiler/block_simplifier.py:131]]().
*   **Peephole Optimizations**: Applies local transformations via `PeepholeOptimizationStmtBase` and `PeepholeOptimizationExprBase` [[angr/analyses/decompiler/block_simplifier.py:61-67]]().

### Block Simplification Cache
To improve performance, `Clinic` maintains a `BlockCache` containing the results of RDA and propagation for individual blocks [[angr/analyses/decompiler/clinic.py:92]](). If a block remains unchanged between iterations, the cached results are reused [[angr/analyses/decompiler/block_simplifier.py:118-120]]().

**Simplification Data Flow**
| Component | Role | File Reference |
| :--- | :--- | :--- |
| `AILSimplifier` | Function-level transformation orchestrator | [[angr/analyses/decompiler/ail_simplifier.py:156]]() |
| `BlockSimplifier` | Local block-level optimizations | [[angr/analyses/decompiler/block_simplifier.py:51]]() |
| `SReachingDefinitions` | SSA-aware data flow analysis | [[angr/analyses/decompiler/ail_simplifier.py:42]]() |
| `SPropagator` | SSA-based value propagation | [[angr/analyses/decompiler/ail_simplifier.py:41]]() |

---

## Callsite Analysis

The `CallSiteMaker` analysis is responsible for normalizing function calls within the AIL graph. It bridges the gap between raw assembly calls and high-level function prototypes.

### Call Normalization Steps
1.  **Prototype Retrieval**: Looks up prototypes from the `KnowledgeBase` (manual, function-specific, or recovered) [[angr/analyses/decompiler/callsite_maker.py:87-115]]().
2.  **Argument Mapping**: Uses the `SimCC` (Calling Convention) to map `VirtualVariable` instances to call arguments [[angr/analyses/decompiler/callsite_maker.py:131-133]]().
3.  **Variadic Support**: Dynamically determines the number of variadic arguments for functions like `printf` [[angr/analyses/decompiler/callsite_maker.py:137-145]]().

**Sources:** [[angr/analyses/decompiler/callsite_maker.py:42-61]](), [[angr/analyses/decompiler/callsite_maker.py:87-145]]().

---

## Dephication (De-SSA)

Before the AIL graph can be structured into high-level C or Rust code, it must be removed from SSA form. This process is known as "Dephication."

*   **Goal**: Remove `Phi` nodes and collapse `VirtualVariable` versions back into single `SimVariable` entities where possible.
*   **Implementation**: Uses `SimEngineDephication` to rewrite the graph, replacing versioned variables with their base identities while ensuring no data-flow conflicts are introduced [[angr/analyses/decompiler/dephication/rewriting_engine.py:1-20]]().

**Sources:** [[angr/analyses/decompiler/clinic.py:132]](), [[angr/analyses/decompiler/dephication/rewriting_engine.py:1-20]]().

---

# Page: Reaching Definitions Analysis

# Reaching Definitions Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/decompiler/ail_simplifier.py](angr/analyses/decompiler/ail_simplifier.py)
- [angr/analyses/decompiler/block_simplifier.py](angr/analyses/decompiler/block_simplifier.py)
- [angr/analyses/decompiler/peephole_optimizations/conv_a_sub0_shr_and.py](angr/analyses/decompiler/peephole_optimizations/conv_a_sub0_shr_and.py)
- [angr/analyses/propagator/engine_vex.py](angr/analyses/propagator/engine_vex.py)
- [angr/analyses/propagator/propagator.py](angr/analyses/propagator/propagator.py)
- [angr/analyses/propagator/values.py](angr/analyses/propagator/values.py)
- [angr/analyses/propagator/vex_vars.py](angr/analyses/propagator/vex_vars.py)
- [angr/analyses/reaching_definitions/dep_graph.py](angr/analyses/reaching_definitions/dep_graph.py)
- [angr/analyses/reaching_definitions/engine_ail.py](angr/analyses/reaching_definitions/engine_ail.py)
- [angr/analyses/reaching_definitions/engine_vex.py](angr/analyses/reaching_definitions/engine_vex.py)
- [angr/analyses/reaching_definitions/function_handler.py](angr/analyses/reaching_definitions/function_handler.py)
- [angr/analyses/reaching_definitions/function_handler_library/__init__.py](angr/analyses/reaching_definitions/function_handler_library/__init__.py)
- [angr/analyses/reaching_definitions/function_handler_library/stdio.py](angr/analyses/reaching_definitions/function_handler_library/stdio.py)
- [angr/analyses/reaching_definitions/function_handler_library/stdlib.py](angr/analyses/reaching_definitions/function_handler_library/stdlib.py)
- [angr/analyses/reaching_definitions/function_handler_library/string.py](angr/analyses/reaching_definitions/function_handler_library/string.py)
- [angr/analyses/reaching_definitions/function_handler_library/unistd.py](angr/analyses/reaching_definitions/function_handler_library/unistd.py)
- [angr/analyses/reaching_definitions/rd_state.py](angr/analyses/reaching_definitions/rd_state.py)
- [angr/analyses/reaching_definitions/reaching_definitions.py](angr/analyses/reaching_definitions/reaching_definitions.py)
- [angr/analyses/xrefs.py](angr/analyses/xrefs.py)
- [angr/code_location.py](angr/code_location.py)
- [angr/engines/light/__init__.py](angr/engines/light/__init__.py)
- [angr/engines/light/data.py](angr/engines/light/data.py)
- [angr/engines/light/engine.py](angr/engines/light/engine.py)
- [angr/knowledge_plugins/key_definitions/atoms.py](angr/knowledge_plugins/key_definitions/atoms.py)
- [angr/knowledge_plugins/key_definitions/constants.py](angr/knowledge_plugins/key_definitions/constants.py)
- [angr/knowledge_plugins/key_definitions/definition.py](angr/knowledge_plugins/key_definitions/definition.py)
- [angr/knowledge_plugins/key_definitions/live_definitions.py](angr/knowledge_plugins/key_definitions/live_definitions.py)
- [angr/knowledge_plugins/key_definitions/liveness.py](angr/knowledge_plugins/key_definitions/liveness.py)
- [angr/knowledge_plugins/key_definitions/rd_model.py](angr/knowledge_plugins/key_definitions/rd_model.py)
- [angr/knowledge_plugins/key_definitions/undefined.py](angr/knowledge_plugins/key_definitions/undefined.py)
- [angr/knowledge_plugins/key_definitions/uses.py](angr/knowledge_plugins/key_definitions/uses.py)
- [angr/knowledge_plugins/propagations/states.py](angr/knowledge_plugins/propagations/states.py)
- [angr/knowledge_plugins/xrefs/xref.py](angr/knowledge_plugins/xrefs/xref.py)
- [angr/serializable.py](angr/serializable.py)
- [angr/storage/memory_mixins/paged_memory/pages/multi_values.py](angr/storage/memory_mixins/paged_memory/pages/multi_values.py)
- [angr/storage/memory_object.py](angr/storage/memory_object.py)
- [angr/utils/cowdict.py](angr/utils/cowdict.py)
- [tests/analyses/reaching_definitions/test_dep_graph.py](tests/analyses/reaching_definitions/test_dep_graph.py)
- [tests/analyses/reaching_definitions/test_reachingdefinitions.py](tests/analyses/reaching_definitions/test_reachingdefinitions.py)
- [tests/engines/light/test_data.py](tests/engines/light/test_data.py)
- [tests/knowledge_plugins/key_definitions/test_atoms.py](tests/knowledge_plugins/key_definitions/test_atoms.py)

</details>



Reaching Definitions Analysis (RDA) is a foundational static data-flow analysis in angr used to determine which definitions of a variable (register, stack, or memory) reach a particular point in the code. It serves as the backbone for use-def chains, def-use chains, and liveness analysis, which are critical for decompiler optimizations and symbolic execution.

## Overview and Architecture

RDA is implemented as a `ForwardAnalysis` that operates on either VEX or AIL IR. It uses abstract interpretation to track the flow of values through a function or block.

### Key Components
- **Analysis Engine**: `ReachingDefinitionsAnalysis` ([angr/analyses/reaching_definitions/reaching_definitions.py:33-47]()) manages the fixed-point iteration over the control flow graph.
- **Execution Engines**: `SimEngineRDVEX` ([angr/analyses/reaching_definitions/engine_vex.py:40]()) and `SimEngineRDAIL` ([angr/analyses/reaching_definitions/engine_ail.py:30]()) handle the semantics of VEX and AIL respectively.
- **Abstract State**: `ReachingDefinitionsState` ([angr/analyses/reaching_definitions/rd_state.py:35]()) contains the `LiveDefinitions` at a specific program point.
- **Data Model**: Uses `Atoms` to represent locations and `Definitions` to represent the act of writing a value to an atom.

### Reaching Definitions Data Flow
The following diagram illustrates how the analysis processes a block and updates the state.

Title: RDA Component Interaction
```mermaid
graph TD
    subgraph "Analysis Loop"
        RDAnalysis["ReachingDefinitionsAnalysis"] -- "processes" --> Subject["Subject (Function/Block)"]
        RDAnalysis -- "uses" --> Engine["SimEngineRDVEX / SimEngineRDAIL"]
    end

    subgraph "State Management"
        Engine -- "updates" --> RDState["ReachingDefinitionsState"]
        RDState -- "contains" --> LiveDefs["LiveDefinitions"]
        LiveDefs -- "tracks" --> Registers["Registers (MultiValuedMemory)"]
        LiveDefs -- "tracks" --> Stack["Stack (MultiValuedMemory)"]
        LiveDefs -- "tracks" --> Memory["Memory (MultiValuedMemory)"]
    end

    subgraph "Core Entities"
        Atom["Atom (Register/Memory/Tmp)"] -- "defined in" --> Definition["Definition"]
        Definition -- "associated with" --> CodeLoc["CodeLocation"]
        Definition -- "tagged with" --> Tag["Tag (Local/Param)"]
    end

    Engine -- "creates" --> Definition
    LiveDefs -- "stores" --> Definition
```
Sources: [angr/analyses/reaching_definitions/reaching_definitions.py:33-120](), [angr/analyses/reaching_definitions/rd_state.py:35-131](), [angr/knowledge_plugins/key_definitions/live_definitions.py:83-112]()

---

## Atom, Definition, and Tag Model

RDA uses a structured model to track data dependencies.

### Atoms
An `Atom` represents a storage location.
- **Register**: Identified by `reg_offset` and `size` ([angr/knowledge_plugins/key_definitions/atoms.py:18]()).
- **MemoryLocation**: Represents a memory address (concrete or stack-relative) and `size` ([angr/knowledge_plugins/key_definitions/atoms.py:18]()).
- **Tmp**: Represents a VEX or AIL temporary variable ([angr/knowledge_plugins/key_definitions/atoms.py:18]()).

### Definitions
A `Definition` pairs an `Atom` with a `CodeLocation` where it was created. This allows the analysis to uniquely identify which specific instruction produced a value.
- **CodeLocation**: Stores `block_addr`, `stmt_idx`, and `ins_addr` ([angr/code_location.py:10]()).

### Tags
`Tags` provide metadata about a definition, such as whether it is a function parameter (`ParameterTag`) or a local variable (`LocalVariableTag`) ([angr/knowledge_plugins/key_definitions/tag.py:17]()).

Sources: [angr/knowledge_plugins/key_definitions/atoms.py:18](), [angr/knowledge_plugins/key_definitions/definition.py:15-21](), [angr/knowledge_plugins/key_definitions/tag.py:17]()

---

## SimEngineLight and IR Engines

RDA is built on top of `SimEngineLight`, a generic engine for static analysis that provides a lightweight alternative to the full symbolic execution engine.

### SimEngineRDVEX
This engine processes VEX IR. It handles:
- **Tmp Writes**: `_handle_stmt_WrTmp` creates a new `Definition` for a VEX temporary ([angr/analyses/reaching_definitions/engine_vex.py:172-181]()).
- **Register Puts**: `_handle_stmt_Put` updates register definitions ([angr/engines/light/engine.py:201]()).
- **Function Calls**: Intercepts `Ijk_Call` to invoke the `FunctionHandler` ([angr/analyses/reaching_definitions/engine_vex.py:82-88]()).

### SimEngineRDAIL
This engine processes AIL (Ad-hoc Intermediate Language) and is used heavily during decompilation.
- **Assignments**: `_handle_stmt_Assignment` uses `kill_and_add_definition` to update the state ([angr/analyses/reaching_definitions/engine_ail.py:133-147]()).
- **Stack Modeling**: Uses `SpOffset` to track stack-relative addresses ([angr/analyses/reaching_definitions/engine_ail.py:171-185]()).

Sources: [angr/engines/light/engine.py:51-143](), [angr/analyses/reaching_definitions/engine_vex.py:40-111](), [angr/analyses/reaching_definitions/engine_ail.py:30-150]()

---

## MultiValues and MultiValuedMemory

RDA uses `MultiValues` to represent the potential values of an atom. Unlike symbolic execution which uses single ASTs, `MultiValues` can hold a set of values for different offsets within an atom.

- **MultiValues**: A mapping from offsets to sets of claripy ASTs ([angr/storage/memory_mixins/paged_memory/pages/multi_values.py:17]()).
- **MultiValuedMemory**: Used within `LiveDefinitions` to store values for registers, stack, and heap ([angr/knowledge_plugins/key_definitions/live_definitions.py:139-191]()).

### The `kill_and_add_definition` Mechanism
When a new value is written to an atom, the analysis must "kill" the old definitions and "add" the new one.
1. **Kill**: Existing definitions that overlap with the target atom are removed from the `LiveDefinitions` ([angr/analyses/reaching_definitions/rd_state.py:263-275]()).
2. **Add**: A new `Definition` is created, annotated with the current `CodeLocation`, and stored in the state ([angr/analyses/reaching_definitions/rd_state.py:277-285]()).

Sources: [angr/storage/memory_mixins/paged_memory/pages/multi_values.py:17](), [angr/knowledge_plugins/key_definitions/live_definitions.py:139-191](), [angr/analyses/reaching_definitions/rd_state.py:263-285]()

---

## Inter-procedural Analysis and Function Handlers

RDA can perform inter-procedural analysis using `FunctionHandler`.

### FunctionHandler
A `FunctionHandler` defines how the analysis should react to a function call. It can:
- **Summarize**: Provide a `FunctionEffect` that describes which registers/memory are modified ([angr/analyses/reaching_definitions/function_handler.py:49-61]()).
- **Recurse**: Trigger a nested RDA on the callee.

### FunctionCallData
When a call is encountered, the engine populates a `FunctionCallData` object containing:
- `args_values`: The values of arguments based on the calling convention ([angr/analyses/reaching_definitions/function_handler.py:95]()).
- `ret_atoms`: The atoms where the return value will be stored ([angr/analyses/reaching_definitions/function_handler.py:96]()).

Title: Function Call Handling Logic
```mermaid
graph LR
    Engine["SimEngineRD"] -- "Encounters Call" --> FHandler["FunctionHandler.handle_function"]
    FHandler -- "Analyzes CC" --> CC["SimCC"]
    FHandler -- "Populates" --> FCD["FunctionCallData"]
    FCD -- "Applies Effects" --> RDState["ReachingDefinitionsState"]
    
    subgraph "Effects"
        Effect["FunctionEffect"] --> Dest["Destination Atom"]
        Effect --> Sources["Source Atoms (Dependencies)"]
    end
```
Sources: [angr/analyses/reaching_definitions/function_handler.py:49-106](), [angr/analyses/reaching_definitions/engine_ail.py:240-260]()

---

## Dependency Graph (DepGraph)

The `DepGraph` is a directed graph where nodes are `Definitions` and edges represent data dependencies (uses).

- **Adding Edges**: When an instruction uses a definition, an edge is added from the source `Definition` to the current `Definition` ([angr/analyses/reaching_definitions/dep_graph.py:66-74]()).
- **Transitive Closure**: RDA can compute the transitive closure of a definition to find all its ancestors in the data flow ([angr/analyses/reaching_definitions/dep_graph.py:85-136]()).

Sources: [angr/analyses/reaching_definitions/dep_graph.py:37-136]()

---

## Stack Modeling and SpOffset

RDA models the stack using `SpOffset`, which represents an offset from the initial stack pointer.

- **Stack Base**: At the start of the analysis, the stack pointer (e.g., `rsp` or `esp`) is initialized to a symbolic `SpOffset` ([angr/engines/light/engine.py:94-98]()).
- **Offset Tracking**: As the stack pointer is modified (e.g., `sub rsp, 20`), the engine tracks the current offset relative to the original stack pointer ([angr/engines/light/engine.py:101-128]()).
- **Memory Atoms**: Stack variables are represented as `MemoryLocation` atoms where the address is an `SpOffset` ([angr/analyses/reaching_definitions/engine_ail.py:183]()).

Sources: [angr/engines/light/engine.py:94-128](), [angr/analyses/reaching_definitions/engine_ail.py:171-185]()

---

# Page: Propagator and S-Reaching Definitions

# Propagator and S-Reaching Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/decompiler/ail_simplifier.py](angr/analyses/decompiler/ail_simplifier.py)
- [angr/analyses/decompiler/block_simplifier.py](angr/analyses/decompiler/block_simplifier.py)
- [angr/analyses/propagator/engine_vex.py](angr/analyses/propagator/engine_vex.py)
- [angr/analyses/propagator/propagator.py](angr/analyses/propagator/propagator.py)
- [angr/analyses/propagator/values.py](angr/analyses/propagator/values.py)
- [angr/analyses/propagator/vex_vars.py](angr/analyses/propagator/vex_vars.py)
- [angr/analyses/s_propagator.py](angr/analyses/s_propagator.py)
- [angr/analyses/s_reaching_definitions/s_rda_model.py](angr/analyses/s_reaching_definitions/s_rda_model.py)
- [angr/analyses/s_reaching_definitions/s_reaching_definitions.py](angr/analyses/s_reaching_definitions/s_reaching_definitions.py)
- [angr/analyses/xrefs.py](angr/analyses/xrefs.py)
- [angr/engines/light/__init__.py](angr/engines/light/__init__.py)
- [angr/engines/light/data.py](angr/engines/light/data.py)
- [angr/knowledge_plugins/propagations/states.py](angr/knowledge_plugins/propagations/states.py)
- [angr/knowledge_plugins/xrefs/xref.py](angr/knowledge_plugins/xrefs/xref.py)
- [angr/serializable.py](angr/serializable.py)
- [angr/utils/ssa/__init__.py](angr/utils/ssa/__init__.py)
- [angr/utils/ssa/vvar_uses_collector.py](angr/utils/ssa/vvar_uses_collector.py)
- [tests/engines/light/test_data.py](tests/engines/light/test_data.py)

</details>



The Propagator and S-Reaching Definitions subsystems provide the data-flow foundation for the decompiler's optimization and simplification passes. While traditional `ReachingDefinitionsAnalysis` (RDA) and `Propagator` handle VEX IR and complex memory states, the **S-variants** (`SPropagator`, `SReachingDefinitions`) are specifically designed for AIL (Ad-Hoc Intermediate Language) in SSA form, offering high performance and precision for high-level optimizations.

## Propagator Analysis

`PropagatorAnalysis` is a forward data-flow analysis designed for constant and copy propagation [angr/analyses/propagator/propagator.py:24-29](). It tracks the values of registers and memory locations to identify expressions that can be simplified or replaced with constants.

### VEX Propagator
The VEX-based propagator uses `SimEnginePropagatorVEX` to step through VEX statements [angr/analyses/propagator/engine_vex.py:25-29]().
*   **Constant Folding**: Performs arithmetic on constants (Add, Sub, Mul, etc.) [angr/analyses/propagator/propagator.py:31-38]().
*   **Register Tracking**: Uses `VEXReg` to track register values across instruction boundaries [angr/analyses/propagator/engine_vex.py:141-142]().
*   **Stack Variable Propagation**: Identifies writes to stack offsets and propagates those values to subsequent loads [angr/analyses/propagator/engine_vex.py:148-151]().

### SPropagator (SSA-based)
`SPropagatorAnalysis` is the specialized version for AIL graphs in SSA form [angr/analyses/s_propagator.py:55-58](). Because it operates on SSA, it does not need to perform a full fixed-point iteration over a graph for many operations; instead, it leverages the unique definition-use properties of SSA virtual variables (`vvars`).

| Feature | `PropagatorAnalysis` (VEX) | `SPropagatorAnalysis` (AIL SSA) |
| :--- | :--- | :--- |
| **IR Support** | VEX [angr/analyses/propagator/propagator.py:29]() | AIL [angr/analyses/s_propagator.py:57]() |
| **Data Flow** | Forward Analysis [angr/analyses/propagator/propagator.py:24]() | Def-Use based [angr/analyses/s_propagator.py:123-126]() |
| **Primary Atom** | Registers/Memory [angr/analyses/propagator/engine_vex.py:17-18]() | Virtual Variables (`vvar`) [angr/analyses/s_propagator.py:149]() |
| **Phi Handling** | N/A (Non-SSA) | Resolves Phis with constant sources [angr/analyses/s_propagator.py:184-187]() |

**Sources:** [angr/analyses/propagator/propagator.py:24-43](), [angr/analyses/s_propagator.py:55-84](), [angr/analyses/propagator/engine_vex.py:25-58]()

## S-Reaching Definitions (SRDA)

`SReachingDefinitionsAnalysis` provides an SSA-aware version of reaching definitions. Unlike the standard RDA, which tracks definitions of physical registers and memory through a complex `LiveDefinitions` state, SRDA maps virtual variable IDs directly to their unique definition locations.

### Key Components
*   **SRDAModel**: Stores the mapping of `varid` to `AILCodeLocation` (definitions) and the list of locations where each `vvar` is used [angr/analyses/s_reaching_definitions/s_rda_model.py:13-31]().
*   **SSA Utilities**: Uses `get_vvar_deflocs` and `get_vvar_uselocs` to populate the model by scanning AIL blocks [angr/utils/ssa/__init__.py:93-130]().
*   **Phi Logic**: Tracks `phi_vvar_ids` and maps them to their source variable IDs, allowing analyses to traverse through Phi nodes [angr/analyses/s_reaching_definitions/s_reaching_definitions.py:90-97]().

### Implementation Diagram: SRDA Data Mapping
This diagram shows how SRDA bridges the gap between AIL Virtual Variables and their analytical definitions.

```mermaid
graph TD
    subgraph "AIL Space"
        AIL_VVAR["VirtualVariable (varid=5)"]
        AIL_STMT["Assignment (dst=vvar_5, src=Const)"]
    end

    subgraph "SRDA Code Entities"
        SRDA_AN["SReachingDefinitionsAnalysis"]
        SRDA_MOD["SRDAModel"]
        VVAR_DEF["get_vvar_deflocs()"]
        VVAR_USE["get_vvar_uselocs()"]
    end

    subgraph "Knowledge Space"
        DEF_OBJ["Definition (Atom=VVar, Loc=AILCodeLocation)"]
    end

    AIL_STMT --> VVAR_DEF
    VVAR_DEF -->|Populates| SRDA_MOD
    AIL_VVAR --> VVAR_USE
    VVAR_USE -->|Populates| SRDA_MOD
    SRDA_MOD -->|Generates| DEF_OBJ
    SRDA_AN -->|Owns| SRDA_MOD
```
**Sources:** [angr/analyses/s_reaching_definitions/s_reaching_definitions.py:19-56](), [angr/analyses/s_reaching_definitions/s_rda_model.py:13-43](), [angr/utils/ssa/__init__.py:93-130]()

## SRDAView and Optimization Interface

The `SRDAView` provides a high-level interface for optimization passes (especially Rust-specific passes) to query data-flow information without interacting with the raw model.

### Functionality
*   **Observation Points**: Allows querying what definitions are "live" at a specific `AILCodeLocation` [angr/analyses/s_reaching_definitions/s_reaching_definitions.py:128-131]().
*   **Implicit Uses**: Handles implicit register uses at call sites by checking the calling convention (`SimCC`) and adding virtual variable uses for argument registers [angr/analyses/s_reaching_definitions/s_reaching_definitions.py:144-160]().

### Usage in Decompiler Simplification
The `AILSimplifier` and `BlockSimplifier` use these analyses to perform dead code elimination and expression folding.

```mermaid
graph LR
    BS["BlockSimplifier"] -->|Calls| SP["SPropagatorAnalysis"]
    BS -->|Calls| SRDA["SReachingDefinitionsAnalysis"]
    
    subgraph "Simplification Loop"
        SP -->|Provides| REPL["Replacements Mapping"]
        SRDA -->|Provides| USE_COUNT["Use Counts / Def Locations"]
        REPL -->|Used by| PE["Peephole Optimizations"]
        USE_COUNT -->|Used by| DA["Dead Assignment Elimination"]
    end
```

**Sources:** [angr/analyses/decompiler/block_simplifier.py:156-176](), [angr/analyses/s_reaching_definitions/s_rda_view.py:1-16](), [angr/analyses/decompiler/ail_simplifier.py:182-205]()

## XRefs Analysis

The `SimEngineXRefsVEX` engine leverages the Propagator's results to identify cross-references (`XRefs`) in the binary [angr/analyses/xrefs.py:18-21]().

1.  **Constant Resolution**: It uses the `replacements` provided by `PropagatorAnalysis` to resolve `RdTmp` (VEX temporaries) to concrete addresses [angr/analyses/xrefs.py:76-81]().
2.  **XRef Types**: It identifies `Read`, `Write`, and `Offset` (pointer) references [angr/analyses/xrefs.py:83-138]().
3.  **Global Data**: If a load/store address is resolved to a concrete value within a loaded binary segment, an `XRef` is added to the `KnowledgeBase` [angr/analyses/xrefs.py:131-138]().

**Sources:** [angr/analyses/xrefs.py:18-138](), [angr/knowledge_plugins/xrefs/xref.py:7-45]()

---

# Page: Control Flow Structuring

# Control Flow Structuring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/decompiler/condition_processor.py](angr/analyses/decompiler/condition_processor.py)
- [angr/analyses/decompiler/goto_manager.py](angr/analyses/decompiler/goto_manager.py)
- [angr/analyses/decompiler/graph_region.py](angr/analyses/decompiler/graph_region.py)
- [angr/analyses/decompiler/optimization_passes/flip_boolean_cmp.py](angr/analyses/decompiler/optimization_passes/flip_boolean_cmp.py)
- [angr/analyses/decompiler/optimization_passes/lowered_switch_simplifier.py](angr/analyses/decompiler/optimization_passes/lowered_switch_simplifier.py)
- [angr/analyses/decompiler/region_identifier.py](angr/analyses/decompiler/region_identifier.py)
- [angr/analyses/decompiler/region_simplifiers/expr_folding.py](angr/analyses/decompiler/region_simplifiers/expr_folding.py)
- [angr/analyses/decompiler/region_simplifiers/goto.py](angr/analyses/decompiler/region_simplifiers/goto.py)
- [angr/analyses/decompiler/region_simplifiers/if_.py](angr/analyses/decompiler/region_simplifiers/if_.py)
- [angr/analyses/decompiler/region_simplifiers/ifelse.py](angr/analyses/decompiler/region_simplifiers/ifelse.py)
- [angr/analyses/decompiler/region_simplifiers/loop.py](angr/analyses/decompiler/region_simplifiers/loop.py)
- [angr/analyses/decompiler/region_simplifiers/region_simplifier.py](angr/analyses/decompiler/region_simplifiers/region_simplifier.py)
- [angr/analyses/decompiler/region_simplifiers/switch_cluster_simplifier.py](angr/analyses/decompiler/region_simplifiers/switch_cluster_simplifier.py)
- [angr/analyses/decompiler/structuring/dream.py](angr/analyses/decompiler/structuring/dream.py)
- [angr/analyses/decompiler/structuring/phoenix.py](angr/analyses/decompiler/structuring/phoenix.py)
- [angr/analyses/decompiler/structuring/recursive_structurer.py](angr/analyses/decompiler/structuring/recursive_structurer.py)
- [angr/analyses/decompiler/structuring/structurer_base.py](angr/analyses/decompiler/structuring/structurer_base.py)
- [angr/analyses/decompiler/structuring/structurer_nodes.py](angr/analyses/decompiler/structuring/structurer_nodes.py)
- [angr/analyses/decompiler/utils.py](angr/analyses/decompiler/utils.py)

</details>



Control Flow Structuring is the process of transforming a low-level Control Flow Graph (CFG) or AIL (Ad-hoc Intermediate Language) graph into a high-level structured representation composed of nested control constructs like loops, conditionals, and switch-cases. In Oxidizer/angr, this phase bridges the gap between flattened IR and readable pseudocode.

## Overview and Core Abstractions

The structuring pipeline operates on **Regions**, which are single-entry subgraphs of the CFG. The process is managed by `RecursiveStructurer`, which identifies nested regions and applies a specific structuring algorithm to each.

### Key Data Structures

*   **GraphRegion**: Represents a subgraph with a defined `head` and a set of `successors` [angr/analyses/decompiler/graph_region.py:16-37](). It tracks whether the region is `cyclic` and maintains a internal `graph` of blocks or nested regions [angr/analyses/decompiler/graph_region.py:39-60]().
*   **RegionIdentifier**: An analysis that recursively identifies the smallest possible single-entry-single-exit (SESE) subgraphs within a function [angr/analyses/decompiler/region_identifier.py:36-44](). It uses dominators and post-dominators to find region boundaries [angr/analyses/decompiler/region_identifier.py:105-110]().

### Structurer Nodes
Instead of raw AIL blocks, the structured output consists of `BaseNode` subclasses [angr/analyses/decompiler/structuring/structurer_nodes.py:69-71]():

| Node Type | Description |
| :--- | :--- |
| `SequenceNode` | A linear list of nodes executed in order [angr/analyses/decompiler/structuring/structurer_nodes.py:101-106](). |
| `ConditionNode` | Represents `if-then-else` constructs [angr/analyses/decompiler/structuring/structurer_nodes.py:192-202](). |
| `LoopNode` | Represents `while`, `do-while`, or `for` loops [angr/analyses/decompiler/structuring/structurer_nodes.py:301-314](). |
| `SwitchCaseNode` | Represents `switch` statements with multiple cases and an optional default [angr/analyses/decompiler/structuring/structurer_nodes.py:381-395](). |
| `MultiNode` | A container for multiple AIL blocks that have been merged [angr/analyses/decompiler/structuring/structurer_nodes.py:18-25](). |

### Entity Mapping: Structuring Framework
The following diagram maps the high-level structuring concepts to their implementing classes in the codebase.

Title: Structuring System Architecture
```mermaid
graph TD
    subgraph "Region Discovery"
        RI["RegionIdentifier"] --> GR["GraphRegion"]
    end

    subgraph "Structuring Orchestration"
        RS["RecursiveStructurer"] -- "uses" --> CP["ConditionProcessor"]
        RS -- "iterates" --> GR
    end

    subgraph "Algorithm Implementations"
        SB["StructurerBase"]
        SB <|-- Phoenix["PhoenixStructurer"]
        SB <|-- SAILR["SAILR (Phoenix with Improvements)"]
        SB <|-- Dream["DreamStructurer"]
    end

    subgraph "Structured Output"
        SN["SequenceNode"]
        CN["ConditionNode"]
        LN["LoopNode"]
        SCN["SwitchCaseNode"]
    end

    RS -- "invokes" --> SB
    SB -- "produces" --> SN
    SN -- "contains" --> CN
    SN -- "contains" --> LN
    SN -- "contains" --> SCN
```
**Sources:** [angr/analyses/decompiler/region_identifier.py:36-44](), [angr/analyses/decompiler/structuring/recursive_structurer.py:25-47](), [angr/analyses/decompiler/structuring/structurer_base.py:48-54](), [angr/analyses/decompiler/structuring/structurer_nodes.py:1-400]()

---

## Structuring Algorithms

Oxidizer supports three primary structuring algorithms, selectable via the `structurer_cls` parameter in `RecursiveStructurer` [angr/analyses/decompiler/structuring/recursive_structurer.py:30-41]().

### 1. Phoenix (Schema-based)
The `PhoenixStructurer` is based on the Phoenix decompiler paper but includes significant improvements [angr/analyses/decompiler/structuring/phoenix.py:93-98](). It uses a schema-matching approach to identify control flow patterns (e.g., If-Then, If-Then-Else, While-Loop).
*   **Cyclic Refinement**: Handles loops by identifying back-edges and virtualizing them if they don't fit standard loop schemas [angr/analyses/decompiler/structuring/phoenix.py:125-136]().
*   **Acyclic Refinement**: Iteratively collapses acyclic regions into structured nodes [angr/analyses/decompiler/structuring/phoenix.py:154-162]().

### 2. SAILR (Default)
SAILR is the default algorithm in Oxidizer. It is an evolution of the Phoenix algorithm designed to minimize "goto" statements and improve structural correctness. It integrates the `LoweredSwitchSimplifier` to revert compiler-optimized switch-case trees (if-else chains) back into `SwitchCaseNode` objects [angr/analyses/decompiler/optimization_passes/lowered_switch_simplifier.py:139-157]().

### 3. Dream
The `DreamStructurer` implements the DREAM algorithm, which focuses on reaching-condition-based structuring rather than pure graph schemas [angr/analyses/decompiler/structuring/recursive_structurer.py:16-17](). It is generally used when graph-based structuring fails to produce clean results for complex control flow.

---

## Condition Processing

The `ConditionProcessor` is a critical utility used by all structurers to simplify and manipulate AIL boolean expressions [angr/analyses/decompiler/condition_processor.py:71-85]().

*   **AIL to Claripy**: It converts AIL expressions into `claripy` ASTs to leverage SMT-based simplification [angr/analyses/decompiler/condition_processor.py:116-180]().
*   **Boolean Simplification**: It performs logical inversions and conjunction/disjunction simplifications using peephole optimizations like `InvertNegatedLogicalConjunctionsAndDisjunctions` [angr/analyses/decompiler/condition_processor.py:20-34]().
*   **Jump Table Conditions**: It identifies and tracks conditions related to jump table bounds, which are later removed during the final structuring cleanup [angr/analyses/decompiler/structuring/recursive_structurer.py:118-122]().

**Sources:** [angr/analyses/decompiler/condition_processor.py:1-40](), [angr/analyses/decompiler/structuring/recursive_structurer.py:39-41]()

---

## Region Simplification

Once a region is structured, the `RegionSimplifier` analysis runs a series of passes to clean up the resulting tree [angr/analyses/decompiler/region_simplifiers/region_simplifier.py:34-48]().

### Data Flow and Simplification Pipeline
The `RegionSimplifier._simplify()` method executes the following passes in order [angr/analyses/decompiler/region_simplifiers/region_simplifier.py:62-111]():

1.  **EmptyNodeRemover**: Deletes nodes with no statements [angr/analyses/decompiler/empty_node_remover.py]().
2.  **GotoSimplifier**: Removes redundant `Jump` statements that target the immediate successor [angr/analyses/decompiler/region_simplifiers/goto.py]().
3.  **IfSimplifier**: Simplifies `if (cond) goto label; label:` patterns [angr/analyses/decompiler/region_simplifiers/if_.py]().
4.  **ExpressionFolder**: Folds variables used only once into their use sites, provided there are no intervening memory stores [angr/analyses/decompiler/region_simplifiers/expr_folding.py:197-217]().
5.  **SwitchClusterFinder**: Merges multiple if-else chains into a single switch-case structure [angr/analyses/decompiler/region_simplifiers/switch_cluster_simplifier.py]().
6.  **LoopSimplifier**: Identifies loop iterators and converts while-loops to for-loops where possible [angr/analyses/decompiler/region_simplifiers/loop.py]().

Title: Region Simplification Data Flow
```mermaid
graph LR
    StructuredNode["Structured Node (from RS)"] --> ENR1["EmptyNodeRemover"]
    ENR1 --> GS["GotoSimplifier"]
    GS --> IS["IfSimplifier"]
    IS --> EF["ExpressionFolder"]
    EF --> SC["SwitchClusterFinder"]
    SC --> LS["LoopSimplifier"]
    LS --> CIT["CascadingConditionTransformer"]
    CIT --> FinalNode["Final Structured Output"]
```
**Sources:** [angr/analyses/decompiler/region_simplifiers/region_simplifier.py:62-111](), [angr/analyses/decompiler/region_simplifiers/expr_folding.py:223-225]()

---

## Recursive Structuring Logic

The `RecursiveStructurer` follows a post-order traversal of the region tree [angr/analyses/decompiler/structuring/recursive_structurer.py:54-76]().

1.  **Post-order DFS**: It visits the innermost regions first.
2.  **Algorithm Preparation**: For each region, it initializes the chosen structurer (e.g., `PhoenixStructurer`) [angr/analyses/decompiler/structuring/recursive_structurer.py:84-95]().
3.  **Region Replacement**: After a sub-region is structured into a `BaseNode`, the parent region's graph is updated to replace the `GraphRegion` node with the new structured node [angr/analyses/decompiler/structuring/recursive_structurer.py:111-116]().
4.  **Cleanup**: Once the top-level region is processed, it performs final label removal via `RedundantLabelRemover` and jump table condition rewriting [angr/analyses/decompiler/structuring/recursive_structurer.py:118-135]().

**Sources:** [angr/analyses/decompiler/structuring/recursive_structurer.py:49-110](), [angr/analyses/decompiler/structuring/structurer_base.py:141-171]()

---

# Page: Optimization Passes and Peephole Optimizations

# Optimization Passes and Peephole Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/complete_calling_conventions.py](angr/analyses/complete_calling_conventions.py)
- [angr/analyses/decompiler/counters/seq_cf_structure_counter.py](angr/analyses/decompiler/counters/seq_cf_structure_counter.py)
- [angr/analyses/decompiler/node_replacer.py](angr/analyses/decompiler/node_replacer.py)
- [angr/analyses/decompiler/optimization_passes/__init__.py](angr/analyses/decompiler/optimization_passes/__init__.py)
- [angr/analyses/decompiler/optimization_passes/base_ptr_save_simplifier.py](angr/analyses/decompiler/optimization_passes/base_ptr_save_simplifier.py)
- [angr/analyses/decompiler/optimization_passes/const_derefs.py](angr/analyses/decompiler/optimization_passes/const_derefs.py)
- [angr/analyses/decompiler/optimization_passes/div_simplifier.py](angr/analyses/decompiler/optimization_passes/div_simplifier.py)
- [angr/analyses/decompiler/optimization_passes/engine_base.py](angr/analyses/decompiler/optimization_passes/engine_base.py)
- [angr/analyses/decompiler/optimization_passes/expr_op_swapper.py](angr/analyses/decompiler/optimization_passes/expr_op_swapper.py)
- [angr/analyses/decompiler/optimization_passes/inlined_strlen_simplifier.py](angr/analyses/decompiler/optimization_passes/inlined_strlen_simplifier.py)
- [angr/analyses/decompiler/optimization_passes/ite_expr_converter.py](angr/analyses/decompiler/optimization_passes/ite_expr_converter.py)
- [angr/analyses/decompiler/optimization_passes/mod_simplifier.py](angr/analyses/decompiler/optimization_passes/mod_simplifier.py)
- [angr/analyses/decompiler/optimization_passes/optimization_pass.py](angr/analyses/decompiler/optimization_passes/optimization_pass.py)
- [angr/analyses/decompiler/optimization_passes/peephole_simplifier.py](angr/analyses/decompiler/optimization_passes/peephole_simplifier.py)
- [angr/analyses/decompiler/optimization_passes/register_save_area_simplifier.py](angr/analyses/decompiler/optimization_passes/register_save_area_simplifier.py)
- [angr/analyses/decompiler/optimization_passes/return_duplicator_base.py](angr/analyses/decompiler/optimization_passes/return_duplicator_base.py)
- [angr/analyses/decompiler/optimization_passes/return_duplicator_high.py](angr/analyses/decompiler/optimization_passes/return_duplicator_high.py)
- [angr/analyses/decompiler/optimization_passes/return_duplicator_low.py](angr/analyses/decompiler/optimization_passes/return_duplicator_low.py)
- [angr/analyses/decompiler/optimization_passes/stack_canary_simplifier.py](angr/analyses/decompiler/optimization_passes/stack_canary_simplifier.py)
- [angr/analyses/decompiler/peephole_optimizations/__init__.py](angr/analyses/decompiler/peephole_optimizations/__init__.py)
- [angr/analyses/decompiler/peephole_optimizations/a_sub_a_sub_n.py](angr/analyses/decompiler/peephole_optimizations/a_sub_a_sub_n.py)
- [angr/analyses/decompiler/peephole_optimizations/base.py](angr/analyses/decompiler/peephole_optimizations/base.py)
- [angr/analyses/decompiler/peephole_optimizations/bool_expr_xor_1.py](angr/analyses/decompiler/peephole_optimizations/bool_expr_xor_1.py)
- [angr/analyses/decompiler/peephole_optimizations/coalesce_same_cascading_ifs.py](angr/analyses/decompiler/peephole_optimizations/coalesce_same_cascading_ifs.py)
- [angr/analyses/decompiler/peephole_optimizations/constant_derefs.py](angr/analyses/decompiler/peephole_optimizations/constant_derefs.py)
- [angr/analyses/decompiler/peephole_optimizations/conv_shl_shr.py](angr/analyses/decompiler/peephole_optimizations/conv_shl_shr.py)
- [angr/analyses/decompiler/peephole_optimizations/eager_eval.py](angr/analyses/decompiler/peephole_optimizations/eager_eval.py)
- [angr/analyses/decompiler/peephole_optimizations/one_sub_bool.py](angr/analyses/decompiler/peephole_optimizations/one_sub_bool.py)
- [angr/analyses/decompiler/peephole_optimizations/remove_empty_if_body.py](angr/analyses/decompiler/peephole_optimizations/remove_empty_if_body.py)
- [angr/analyses/decompiler/peephole_optimizations/remove_redundant_bitmasks.py](angr/analyses/decompiler/peephole_optimizations/remove_redundant_bitmasks.py)
- [angr/analyses/decompiler/peephole_optimizations/remove_redundant_ite_comparisons.py](angr/analyses/decompiler/peephole_optimizations/remove_redundant_ite_comparisons.py)
- [angr/analyses/decompiler/peephole_optimizations/remove_redundant_nots.py](angr/analyses/decompiler/peephole_optimizations/remove_redundant_nots.py)
- [angr/analyses/decompiler/peephole_optimizations/remove_redundant_shifts.py](angr/analyses/decompiler/peephole_optimizations/remove_redundant_shifts.py)
- [angr/analyses/decompiler/peephole_optimizations/rewrite_bit_extractions.py](angr/analyses/decompiler/peephole_optimizations/rewrite_bit_extractions.py)
- [angr/analyses/decompiler/peephole_optimizations/rewrite_mips_gp_loads.py](angr/analyses/decompiler/peephole_optimizations/rewrite_mips_gp_loads.py)
- [angr/analyses/decompiler/peephole_optimizations/simplify_pc_relative_loads.py](angr/analyses/decompiler/peephole_optimizations/simplify_pc_relative_loads.py)
- [angr/analyses/decompiler/presets/basic.py](angr/analyses/decompiler/presets/basic.py)
- [angr/analyses/decompiler/presets/fast.py](angr/analyses/decompiler/presets/fast.py)
- [angr/analyses/decompiler/presets/full.py](angr/analyses/decompiler/presets/full.py)
- [angr/analyses/decompiler/presets/preset.py](angr/analyses/decompiler/presets/preset.py)
- [angr/analyses/decompiler/redundant_label_remover.py](angr/analyses/decompiler/redundant_label_remover.py)
- [angr/analyses/decompiler/region_simplifiers/cascading_cond_transformer.py](angr/analyses/decompiler/region_simplifiers/cascading_cond_transformer.py)
- [angr/utils/mp.py](angr/utils/mp.py)

</details>



The optimization layer in the Oxidizer/angr decompiler pipeline is responsible for transforming raw AIL (Ad-Hoc Intermediate Language) into a form that is both semantically equivalent and human-readable. This is achieved through a structured framework of graph-level `OptimizationPass` classes and expression-level peephole optimizations.

## Optimization Pass Framework

The decompiler uses a pass-based architecture where each pass targets specific code patterns, such as compiler-inserted security checks (stack canaries) or complex arithmetic lowered by the compiler (optimized division).

### The OptimizationPass Base Class
All graph-level optimizations inherit from `OptimizationPass` [angr/analyses/decompiler/optimization_passes/optimization_pass.py:119-122](). This class provides utilities for traversing the AIL graph, updating blocks, and managing virtual variables. Key lifecycle methods include:
*   `_check()`: A fast heuristic check to determine if the optimization is applicable to the current function [angr/analyses/decompiler/optimization_passes/optimization_pass.py:99-106]().
*   `_analyze()`: The core logic that performs the graph transformation if `_check` returns true [angr/analyses/decompiler/optimization_passes/optimization_pass.py:108-116]().

### OptimizationPassStage Lifecycle
Passes are executed at specific stages of the `Clinic` and `Decompiler` pipelines to ensure they have the necessary information (like SSA or reaching definitions).

| Stage Enum | Description |
| :--- | :--- |
| `AFTER_AIL_GRAPH_CREATION` | Immediately after lifting VEX/P-Code to AIL. |
| `BEFORE_SSA_LEVEL0_TRANSFORMATION` | Before registers are converted to virtual variables. |
| `AFTER_SINGLE_BLOCK_SIMPLIFICATION` | After local peephole optimizations within blocks. |
| `AFTER_GLOBAL_SIMPLIFICATION` | After cross-block dataflow analyses. |
| `AFTER_VARIABLE_RECOVERY` | Once high-level variables and stack slots are identified. |
| `AFTER_STRUCTURING` | Final cleanup after the control flow has been structured (e.g., into `if/else`). |

Sources: [angr/analyses/decompiler/optimization_passes/optimization_pass.py:41-65]()

### Decompilation Presets
Oxidizer utilizes presets to determine which passes to run based on the desired balance between speed and quality.
*   **Fast**: Minimal passes, focuses on quick disassembly-like output.
*   **Basic**: Standard optimizations for clear logic.
*   **Full**: All available passes, including expensive data-flow driven ones.
*   **Malware**: Specifically tuned to handle obfuscation patterns.

Sources: [angr/analyses/decompiler/optimization_passes/__init__.py:112-124]()

## Built-in Optimization Passes

### StackCanarySimplifier
Removes compiler-generated stack protector logic. It identifies the initialization of the canary (e.g., loading from `fs:0x28` on x86) and the subsequent check before function return. If the check fails, it usually branches to `__stack_chk_fail`. The pass removes the check and the failure branch, simplifying the control flow.

Sources: [angr/analyses/decompiler/optimization_passes/stack_canary_simplifier.py:15-28](), [angr/analyses/decompiler/optimization_passes/stack_canary_simplifier.py:147-163]()

### DivSimplifier
Compiler-optimized division often replaces `div` instructions with a combination of `mul`, `shr`, and `add` (magic numbers). The `DivSimplifier` uses a specialized AIL engine to recognize these arithmetic patterns and revert them back to a single `Div` or `Mod` expression.

Sources: [angr/analyses/decompiler/optimization_passes/div_simplifier.py:16-19](), [angr/analyses/decompiler/optimization_passes/div_simplifier.py:50-54]()

### ReturnDuplicator (Low and High)
Implements return duplication as described in the SAILR paper. This pass duplicates return blocks to eliminate complex `goto` chains and improve the success of structuring algorithms like Phoenix or SAILR. `ReturnDuplicatorLow` operates on lower-level AIL, while `ReturnDuplicatorHigh` operates after more simplifications.

Sources: [angr/analyses/decompiler/optimization_passes/return_duplicator_base.py:74-78](), [angr/analyses/decompiler/optimization_passes/__init__.py:88-88]()

### LoweredSwitchSimplifier
Recognizes switch-case statements that have been lowered into binary search trees or jump tables by the compiler, reconstructing them into a single `SwitchCase` AIL construct.

Sources: [angr/analyses/decompiler/optimization_passes/__init__.py:68-68]()

### RegisterSaveAreaSimplifier
Identifies code at the function prologue that "spills" callee-saved registers to the stack and the corresponding "fill" logic at the epilogue. It removes these statements to declutter the decompilation.

Sources: [angr/analyses/decompiler/optimization_passes/register_save_area_simplifier.py:17-29](), [angr/analyses/decompiler/optimization_passes/register_save_area_simplifier.py:71-78]()

## Peephole Optimization Framework

Peephole optimizations target local expression patterns within a single block or statement. They are managed by the `PeepholeOptimizationPass`.

### Architecture
The framework distinguishes between three types of peephole optimizations:
1.  **Expression-level (`PeepholeOptimizationExprBase`)**: Replaces an expression (e.g., `x + 0` -> `x`).
2.  **Statement-level (`PeepholeOptimizationStmtBase`)**: Replaces or removes a single statement.
3.  **Multi-statement (`PeepholeOptimizationMultiStmtBase`)**: Replaces a sequence of statements.

Sources: [angr/analyses/decompiler/peephole_optimizations/base.py:61-61](), [angr/analyses/decompiler/peephole_optimizations/__init__.py:123-131]()

### Eager Evaluation
The `EagerEvaluation` pass is a primary peephole optimizer that performs constant folding. For example:
*   `Const(A) + Const(B)` => `Const(A + B)`
*   `x + (-A)` => `x - A`
*   `x * A + x` => `(A + 1) * x`

Sources: [angr/analyses/decompiler/peephole_optimizations/eager_eval.py:10-18](), [angr/analyses/decompiler/peephole_optimizations/eager_eval.py:32-41]()

### Optimization Pipeline Data Flow

The following diagram illustrates how AIL blocks flow through the optimization passes and peephole simplifiers.

Title: AIL Optimization Data Flow
```mermaid
graph TD
    subgraph "Clinic Pipeline"
        A["VEX/P-Code"] --> B["AIL Converter"]
        B --> C["AIL Graph"]
    end

    subgraph "Optimization Layer"
        C --> D{"OptimizationPassStage"}
        D -- "AFTER_SINGLE_BLOCK_SIMPLIFICATION" --> E["PeepholeSimplifier"]
        E --> F["EagerEvaluation"]
        F --> G["ConstantDereferences"]
        
        D -- "AFTER_GLOBAL_SIMPLIFICATION" --> H["Graph Optimization Passes"]
        H --> I["StackCanarySimplifier"]
        H --> J["DivSimplifier"]
        H --> K["RegisterSaveAreaSimplifier"]
    end

    subgraph "Structuring"
        I & J & K --> L["SAILR/Phoenix Structurer"]
        L --> M["C/Rust Code Generation"]
    end

    classDef code font-family:monospace;
    class B,E,F,G,I,J,K,L code;
```
Sources: [angr/analyses/decompiler/optimization_passes/optimization_pass.py:41-65](), [angr/analyses/decompiler/optimization_passes/__init__.py:49-85](), [angr/analyses/decompiler/peephole_optimizations/__init__.py:63-121]()

## Implementation Mapping

This diagram maps the conceptual optimization categories to their specific implementation classes in the codebase.

Title: Optimization Implementation Mapping
```mermaid
graph LR
    subgraph "Graph-Level (OptimizationPass)"
        OP["BaseOptimizationPass"]
        OP --> SC["StackCanarySimplifier"]
        OP --> DS["DivSimplifier"]
        OP --> RD["ReturnDuplicatorBase"]
        OP --> RS["RegisterSaveAreaSimplifier"]
    end

    subgraph "Expression-Level (Peephole)"
        PH["PeepholeOptimizationExprBase"]
        PH --> EE["EagerEvaluation"]
        PH --> CD["ConstantDereferences"]
        PH --> BSW["Bswap"]
    end

    subgraph "AIL Transformation Engines"
        ENG["SimplifierAILEngine"]
        ENG --> DENG["DivSimplifierAILEngine"]
    end

    SC --- [angr/analyses/decompiler/optimization_passes/stack_canary_simplifier.py:15]
    DS --- [angr/analyses/decompiler/optimization_passes/div_simplifier.py:16]
    EE --- [angr/analyses/decompiler/peephole_optimizations/eager_eval.py:10]
    DENG --- [angr/analyses/decompiler/optimization_passes/div_simplifier.py:16]
```
Sources: [angr/analyses/decompiler/optimization_passes/optimization_pass.py:68-71](), [angr/analyses/decompiler/peephole_optimizations/base.py:61-61](), [angr/analyses/decompiler/optimization_passes/engine_base.py:44-46]()

---

# Page: Code Generation: C and Rust Backends

# Code Generation: C and Rust Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/decompiler/clinic.py](angr/analyses/decompiler/clinic.py)
- [angr/analyses/decompiler/decompilation_cache.py](angr/analyses/decompiler/decompilation_cache.py)
- [angr/analyses/decompiler/decompilation_options.py](angr/analyses/decompiler/decompilation_options.py)
- [angr/analyses/decompiler/decompiler.py](angr/analyses/decompiler/decompiler.py)
- [angr/analyses/decompiler/structured_codegen/base.py](angr/analyses/decompiler/structured_codegen/base.py)
- [angr/analyses/decompiler/structured_codegen/c.py](angr/analyses/decompiler/structured_codegen/c.py)
- [angr/analyses/decompiler/structured_codegen/dwarf_import.py](angr/analyses/decompiler/structured_codegen/dwarf_import.py)
- [angr/analyses/decompiler/structured_codegen/rust.py](angr/analyses/decompiler/structured_codegen/rust.py)
- [angr/angrdb/models.py](angr/angrdb/models.py)
- [angr/angrdb/serializers/kb.py](angr/angrdb/serializers/kb.py)
- [angr/angrdb/serializers/structured_code.py](angr/angrdb/serializers/structured_code.py)
- [angr/knowledge_base.py](angr/knowledge_base.py)
- [angr/knowledge_plugins/__init__.py](angr/knowledge_plugins/__init__.py)
- [angr/knowledge_plugins/functions/__init__.py](angr/knowledge_plugins/functions/__init__.py)
- [angr/knowledge_plugins/structured_code.py](angr/knowledge_plugins/structured_code.py)
- [angr/knowledge_plugins/variables/__init__.py](angr/knowledge_plugins/variables/__init__.py)
- [angr/rust/mixins/cfa_mixin.py](angr/rust/mixins/cfa_mixin.py)
- [angr/rust/mixins/dfa_mixin.py](angr/rust/mixins/dfa_mixin.py)
- [angr/rust/mixins/srda_mixin.py](angr/rust/mixins/srda_mixin.py)
- [angr/rust/optimization_passes/__init__.py](angr/rust/optimization_passes/__init__.py)
- [angr/rust/optimization_passes/alloc_simplifier.py](angr/rust/optimization_passes/alloc_simplifier.py)
- [angr/rust/optimization_passes/base.py](angr/rust/optimization_passes/base.py)
- [angr/rust/optimization_passes/cleanup_code_remover.py](angr/rust/optimization_passes/cleanup_code_remover.py)
- [angr/rust/optimization_passes/function_prototype_inference.py](angr/rust/optimization_passes/function_prototype_inference.py)
- [angr/rust/optimization_passes/struct_instantiation_simplifier.py](angr/rust/optimization_passes/struct_instantiation_simplifier.py)
- [angr/rust/optimization_passes/type_corrector.py](angr/rust/optimization_passes/type_corrector.py)
- [angr/rust/optimization_passes/utils.py](angr/rust/optimization_passes/utils.py)
- [angr/rust/sim_type.py](angr/rust/sim_type.py)
- [tests/analyses/decompiler/test_decompiler.py](tests/analyses/decompiler/test_decompiler.py)

</details>



The code generation stage is the final phase of the decompiler pipeline. It transforms structured control-flow nodes (e.g., `SequenceNode`, `LoopNode`, `ConditionNode`) and AIL expressions into human-readable source code. Oxidizer provides two primary backends: a standard C backend for traditional binaries and a specialized Rust backend for decompiling Rust binaries with idiomatic syntax.

### Purpose and Scope
The code generation system is responsible for:
1.  **AST Transformation**: Converting structured nodes and AIL expressions into a language-specific hierarchy (C or Rust).
2.  **Syntax Emission**: Producing a text representation with proper indentation, braces, and keyword usage.
3.  **Metadata Mapping**: Maintaining associations between source code positions and original instruction addresses or AIL expressions.
4.  **Semantic Refinement**: Implementing language-specific features like compound assignments (`+=`), implicit typecasts, and semantic variable naming.

---

### C Backend: CStructuredCodeGenerator

The `CStructuredCodeGenerator` is the primary implementation for C-style pseudocode. It operates by walking the structured node tree and emitting `CConstruct` objects, which are then serialized to text [angr/analyses/decompiler/structured_codegen/c.py:20-81]().

#### Data Flow and Implementation
The generator takes a `SequenceNode` (the root of the structured graph) and recursively processes it. Key internal components include:
*   **PositionMapping**: Tracks the mapping from text ranges (line/column) to the underlying AIL or structured nodes [angr/analyses/decompiler/structured_codegen/base.py:77-78]().
*   **InstructionMapping**: Maps original binary addresses to line numbers in the generated code [angr/analyses/decompiler/structured_codegen/base.py:76-76]().
*   **c_repr_chunks**: A generator pattern used to yield tuples of `(string, object)` to build the final text while maintaining metadata [angr/analyses/decompiler/structured_codegen/c.py:191-194]().

#### Semantic Features
*   **Compound Assignments**: The generator can reduce `a = a + b` to `a += b` if the `use_compound_assignments` option is enabled [angr/analyses/decompiler/decompilation_options.py:163-171]().
*   **Semantic Variable Naming**: Integrates with the `SemanticNamingOrchestrator` to assign names based on usage patterns (e.g., loop counters `i`, `j`) [angr/analyses/decompiler/clinic.py:81-81](), [angr/analyses/decompiler/decompilation_options.py:84-92]().
*   **Typecasting Logic**: Implements logic to decide when typecasts are necessary (`qualifies_for_simple_cast`) or can be omitted (`qualifies_for_implicit_cast`) to reduce visual clutter [angr/analyses/decompiler/structured_codegen/c.py:96-117]().

**Sources:** [angr/analyses/decompiler/structured_codegen/c.py:1-200](), [angr/analyses/decompiler/structured_codegen/base.py:70-85](), [angr/analyses/decompiler/decompilation_options.py:160-200]()

---

### Rust Backend: RustStructuredCodeGenerator

The `RustStructuredCodeGenerator` extends the base generation logic to support Rust-specific syntax and idioms. It is automatically selected when `project.is_rust_binary` is true [angr/analyses/decompiler/decompiler.py:129-130]().

#### Rust-Specific Syntax Emission
Unlike the C backend, the Rust backend handles high-level abstractions unique to the language:
*   **Pattern Matching**: Emits `match` statements and `if let` constructs by processing `PatternMatchNode` and `IfLetNode` [angr/analyses/decompiler/structured_codegen/rust.py:12-12]().
*   **Rust Types**: Uses `RustSimType` hierarchy (e.g., `RustSimTypeVec`, `RustSimTypeOption`, `RustSimTypeResult`) to emit idiomatic types like `Vec<T>` or `Option<T>` [angr/rust/sim_type.py:31-41]().
*   **Macros**: Supports emitting macro-like syntax such as `vec![...]` and `format!(...)` through `FunctionLikeMacro` statements [angr/rust/optimization_passes/alloc_simplifier.py:121-130]().

#### Integration with Optimization Passes
The Rust backend relies heavily on pre-generation optimization passes to simplify the AIL graph into a state that resembles Rust source:
*   **AllocSimplifier**: Converts raw heap allocations into `String::from` or `vec![]` [angr/rust/optimization_passes/alloc_simplifier.py:68-130]().
*   **StructInstantiationSimplifier**: Reconstructs `Struct` and `Array` expressions from individual field assignments [angr/rust/optimization_passes/struct_instantiation_simplifier.py:26-146]().

**Sources:** [angr/analyses/decompiler/structured_codegen/rust.py:1-65](), [angr/rust/sim_type.py:1-150](), [angr/rust/optimization_passes/alloc_simplifier.py:1-135]()

---

### Mapping Architecture: Binary to Code Space

The following diagram illustrates how internal decompiler entities map to final code representations across both backends.

**Code Entity Mapping Diagram**
```mermaid
graph TD
    subgraph "AIL / Structured Space"
        A["SequenceNode"]
        B["Assignment (AIL)"]
        C["Call (AIL)"]
        D["VirtualVariable"]
        E["PatternMatchNode (Rust)"]
    end

    subgraph "Backend Generator (c.py / rust.py)"
        F["CStructuredCodeGenerator"]
        G["RustStructuredCodeGenerator"]
        H["PositionMapping"]
        I["InstructionMapping"]
    end

    subgraph "Source Code Space"
        J["{ ... } (Braces)"]
        K["a = b + c;"]
        L["func_call(args);"]
        M["match var { ... }"]
    end

    A --> F
    A --> G
    B --> F
    B --> G
    E --> G
    
    F --> J
    F --> K
    G --> M
    
    F -.-> H
    G -.-> I
    H -.-> J
    I -.-> K
```
**Sources:** [angr/analyses/decompiler/structured_codegen/base.py:74-81](), [angr/analyses/decompiler/structured_codegen/c.py:62-73](), [angr/analyses/decompiler/structured_codegen/rust.py:52-62]()

---

### Data Structures and Classes

| Class | Backend | Role |
| :--- | :--- | :--- |
| `CStructuredCodeGenerator` | C | Main analysis for C code generation [angr/analyses/decompiler/structured_codegen/c.py:20-20](). |
| `RustStructuredCodeGenerator` | Rust | Main analysis for Rust code generation [angr/analyses/decompiler/decompiler.py:34-34](). |
| `PositionMapping` | Both | Stores `(line, column)` to `AIL/Node` associations [angr/analyses/decompiler/structured_codegen/base.py:77-77](). |
| `InstructionMapping` | Both | Stores `Address` to `Line Number` associations [angr/analyses/decompiler/structured_codegen/base.py:76-76](). |
| `CConstruct` | C | Intermediate AST-like nodes for C syntax [angr/analyses/decompiler/structured_codegen/c.py:74-81](). |
| `StructBuilder` | Rust | Reconstructs Rust structs from field assignments [angr/rust/optimization_passes/struct_instantiation_simplifier.py:26-26](). |

**Sources:** [angr/analyses/decompiler/structured_codegen/c.py:20-81](), [angr/analyses/decompiler/structured_codegen/base.py:70-85](), [angr/rust/optimization_passes/struct_instantiation_simplifier.py:26-146]()

---

### Auxiliary Backends

#### Dummy and DWARF Import
*   **DWARF Import**: A specialized backend that attempts to use DWARF debugging information to guide the structure of the generated code when available [angr/analyses/decompiler/structured_codegen/dwarf_import.py:1-50]().
*   **StructuredCodePlugin**: A knowledge base plugin that stores the results of the code generation, allowing for persistence in `AngrDB` [angr/knowledge_plugins/structured_code.py:1-30]().

### Pipeline Execution Flow

The following diagram shows the sequence of operations from the end of structuring to the final text output.

**Code Generation Flow**
```mermaid
sequenceDiagram
    participant D as Decompiler
    participant CL as Clinic
    participant S as Structurer
    participant G as StructuredCodeGenerator
    participant KB as KnowledgeBase

    D->>CL: run(func)
    CL->>D: AIL Graph
    D->>S: structure(AIL Graph)
    S->>D: SequenceNode (Root)
    D->>G: generate(SequenceNode)
    G->>G: c_repr_chunks()
    G->>G: Build PositionMapping
    G->>D: CodeGen Result
    D->>KB: Store in StructuredCodePlugin
```
**Sources:** [angr/analyses/decompiler/decompiler.py:57-100](), [angr/analyses/decompiler/clinic.py:141-190](), [angr/analyses/decompiler/structured_codegen/c.py:191-195]()

---

# Page: Oxidizer: Rust Binary Analysis Pipeline

# Oxidizer: Rust Binary Analysis Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [angr/__init__.py](angr/__init__.py)
- [angr/analyses/decompiler/structured_codegen/rust.py](angr/analyses/decompiler/structured_codegen/rust.py)
- [angr/rust/mixins/cfa_mixin.py](angr/rust/mixins/cfa_mixin.py)
- [angr/rust/mixins/dfa_mixin.py](angr/rust/mixins/dfa_mixin.py)
- [angr/rust/mixins/srda_mixin.py](angr/rust/mixins/srda_mixin.py)
- [angr/rust/optimization_passes/__init__.py](angr/rust/optimization_passes/__init__.py)
- [angr/rust/optimization_passes/alloc_simplifier.py](angr/rust/optimization_passes/alloc_simplifier.py)
- [angr/rust/optimization_passes/base.py](angr/rust/optimization_passes/base.py)
- [angr/rust/optimization_passes/cleanup_code_remover.py](angr/rust/optimization_passes/cleanup_code_remover.py)
- [angr/rust/optimization_passes/function_prototype_inference.py](angr/rust/optimization_passes/function_prototype_inference.py)
- [angr/rust/optimization_passes/struct_instantiation_simplifier.py](angr/rust/optimization_passes/struct_instantiation_simplifier.py)
- [angr/rust/optimization_passes/type_corrector.py](angr/rust/optimization_passes/type_corrector.py)
- [angr/rust/optimization_passes/utils.py](angr/rust/optimization_passes/utils.py)
- [angr/rust/sim_type.py](angr/rust/sim_type.py)
- [binaries/FakeCrypt](binaries/FakeCrypt)
- [binaries/FakeCrypt-stripped](binaries/FakeCrypt-stripped)
- [demo.py](demo.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [uv.lock](uv.lock)

</details>



Oxidizer is a specialized analysis suite built on top of the angr framework designed to generate concise and high-fidelity Rust pseudocode from stripped Rust binaries [README.md:1-4](). While standard C-oriented decompilers produce verbose and inaccurate output for Rust, Oxidizer implements a pipeline to recover high-level abstractions like enums, pattern matching, error propagation (`?`), and macros [README.md:27-39]().

### High-Level Pipeline Architecture

The Oxidizer pipeline integrates binary-level analysis, type inference, and fCFG (Functional Control Flow Graph) simplification to bridge the gap between low-level implementations and Rust source-level semantics.

```mermaid
graph TD
    subgraph "Binary Analysis Space"
        A["Binary Loading (CLE)"] --> B["CFGFast Recovery"]
        B --> C["RustSymbolRecovery (FLIRT)"]
        C --> D["TypeDBLoader (JSON DBs)"]
    end

    subgraph "Code Entity Space"
        D --> E["RustCallingConvention Analysis"]
        E --> F["fCFG Simplification (No Types)"]
        F --> G["Rust Typehoon (Inference)"]
        G --> H["fCFG Simplification (With Types)"]
        H --> I["RustStructuredCodeGenerator"]
    end

    C -- "Identifies Version" --> D
    G -- "Infers ADTs/Enums" --> H
```
**Sources:** [README.md:25-40](), [angr/__init__.py:198-200]()

---

### Rust Symbol Recovery and Version Identification
Oxidizer identifies the specific `rustc` compiler version used to build a binary (supporting versions 1.39.0 through 1.93.0) [README.md:29-30](). This is achieved via a FLIRT-based (Fast Library Identification and Reverse-engineering Technology) function match rate analysis. The framework utilizes signature databases located in `flirt_sigs/` to recover standard library symbols and identify the compiler version, which is critical for subsequent type-aware analyses.

For details, see [Rust Symbol Recovery and Version Identification](#6.1).

**Sources:** [README.md:29-30](), [pyproject.toml:93-93]()

---

### Type Database and Known Type Loader
Once the compiler version is identified, the `TypeDBLoader` loads version-specific JSON type databases containing definitions for Rust-specific structs, enums, and function signatures [README.md:29-30](). These types are managed via the `KnownStructs` knowledge plugin and injected into the decompiler's type system to guide variable recovery and memory layout analysis.

For details, see [Type Database and Known Type Loader](#6.2).

**Sources:** [README.md:29-30](), [pyproject.toml:93-93]()

---

### Rust Calling Convention Analysis
Rust's Application Binary Interface (ABI) differs significantly from C, particularly in how it handles composite types and return buffers (`retbuf`) [angr/rust/sim_type.py:191-202](). The `RustCallingConvention` analysis uses a `Pathfinder` for return-type lookahead and a `FactCollector` to recover how arguments and return values are passed in a specific binary [angr/rust/optimization_passes/function_prototype_inference.py:43-52]().

For details, see [Rust Calling Convention Analysis](#6.3).

**Sources:** [angr/rust/optimization_passes/function_prototype_inference.py:43-52](), [angr/rust/sim_type.py:191-202]()

---

### Rust Optimization Passes
Oxidizer implements a suite of Rust-specific optimization passes to simplify the AIL (Ad-hoc Intermediate Language) before and after type recovery [angr/rust/optimization_passes/__init__.py:28-59]().

| Pass Name | Purpose |
| :--- | :--- |
| `AllocSimplifier` | Outlines heap allocations into `String::from` or `vec![]` [angr/rust/optimization_passes/alloc_simplifier.py:68-131](). |
| `CleanupCodeRemover` | Removes extraneous `drop_in_place` and deallocation calls [angr/rust/optimization_passes/__init__.py:5-5](). |
| `SecurityCheckRemover` | Eliminates compiler-inserted bounds checks and panics [angr/rust/optimization_passes/__init__.py:20-20](). |
| `StructInstantiationSimplifier` | Recovers struct and enum initialization patterns [angr/rust/optimization_passes/struct_instantiation_simplifier.py:149-154](). |
| `PatternMatchSimplifier` | Recovers high-level `match` and `if let` constructs [angr/rust/optimization_passes/__init__.py:57-57](). |

For details, see [Rust Optimization Passes](#6.4).

**Sources:** [angr/rust/optimization_passes/__init__.py:28-59](), [angr/rust/optimization_passes/alloc_simplifier.py:68-131](), [angr/rust/optimization_passes/struct_instantiation_simplifier.py:149-154]()

---

### Rust Typehoon: Enum and ADT Type Inference
The `RustTypehoon` extension performs inter-procedural type inference to recover complex Rust Algebraic Data Types (ADTs) [README.md:33-34](). It extends the Retypd constraint-based inference system to support `Option<T>`, `Result<T, E>`, and discriminant-based enum recovery [angr/rust/sim_type.py:18-20]().

For details, see [Rust Typehoon: Enum and ADT Type Inference](#6.5).

**Sources:** [README.md:33-34](), [angr/rust/sim_type.py:18-20]()

---

### Decompiler Integration and Code Generation
The pipeline concludes with the `RustStructuredCodeGenerator`, which translates the final AIL into structured Rust pseudocode [angr/analyses/decompiler/structured_codegen/rust.py:63-64](). This generator handles Rust-specific syntax, such as references (`&`), fat pointers, and the `?` operator for error propagation [angr/analyses/decompiler/structured_codegen/rust.py:194-199]().

```mermaid
graph LR
    subgraph "angr Decompiler Core"
        AIL["AIL IR"]
    end

    subgraph "Oxidizer Extensions"
        RP["Rust Optimization Passes"]
        RT["RustTypehoon"]
        RCG["RustStructuredCodeGenerator"]
    end

    AIL --> RP
    RP --> RT
    RT --> RCG
    RCG --> Out["Rust Pseudocode"]
```
**Sources:** [angr/analyses/decompiler/structured_codegen/rust.py:63-64](), [README.md:39-40]()

---

# Page: Rust Symbol Recovery and Version Identification

# Rust Symbol Recovery and Version Identification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/deobfuscator/api_obf_peephole_optimizer.py](angr/analyses/deobfuscator/api_obf_peephole_optimizer.py)
- [angr/analyses/flirt/__init__.py](angr/analyses/flirt/__init__.py)
- [angr/analyses/flirt/consts.py](angr/analyses/flirt/consts.py)
- [angr/analyses/flirt/flirt.py](angr/analyses/flirt/flirt.py)
- [angr/analyses/flirt/flirt_function.py](angr/analyses/flirt/flirt_function.py)
- [angr/analyses/flirt/flirt_matcher.py](angr/analyses/flirt/flirt_matcher.py)
- [angr/analyses/flirt/flirt_module.py](angr/analyses/flirt/flirt_module.py)
- [angr/analyses/flirt/flirt_node.py](angr/analyses/flirt/flirt_node.py)
- [angr/analyses/flirt/flirt_sig.py](angr/analyses/flirt/flirt_sig.py)
- [angr/analyses/flirt/flirt_utils.py](angr/analyses/flirt/flirt_utils.py)
- [angr/flirt/__init__.py](angr/flirt/__init__.py)
- [angr/rust/analyses/__init__.py](angr/rust/analyses/__init__.py)
- [angr/rust/analyses/cleanup_function_identification.py](angr/rust/analyses/cleanup_function_identification.py)
- [angr/rust/analyses/flirt_sig_propagation.py](angr/rust/analyses/flirt_sig_propagation.py)
- [angr/rust/analyses/known_type_loader.py](angr/rust/analyses/known_type_loader.py)
- [angr/rust/analyses/rust_symbol_recovery.py](angr/rust/analyses/rust_symbol_recovery.py)
- [angr/rust/analyses/rustc_version_identification.py](angr/rust/analyses/rustc_version_identification.py)
- [angr/rust/analyses/struct_builder.py](angr/rust/analyses/struct_builder.py)
- [angr/rust/analyses/struct_memory_layout.py](angr/rust/analyses/struct_memory_layout.py)
- [angr/rust/analyses/type_db_loader.py](angr/rust/analyses/type_db_loader.py)
- [angr/rust/knowledge_plugins/__init__.py](angr/rust/knowledge_plugins/__init__.py)
- [angr/rust/knowledge_plugins/known_structs.py](angr/rust/knowledge_plugins/known_structs.py)
- [angr/rust/knowledge_plugins/rust_calling_conventions.py](angr/rust/knowledge_plugins/rust_calling_conventions.py)
- [angr/rust/mixins/ssa_variable_mixin.py](angr/rust/mixins/ssa_variable_mixin.py)
- [angr/rust/optimization_passes/macro/format_macro_simplifier.py](angr/rust/optimization_passes/macro/format_macro_simplifier.py)
- [angr/rust/optimization_passes/outliners/vec_outliner.py](angr/rust/optimization_passes/outliners/vec_outliner.py)
- [tests/analyses/test_flirt.py](tests/analyses/test_flirt.py)

</details>



The Rust Symbol Recovery and Version Identification subsystem is responsible for identifying the specific version of the Rust compiler (`rustc`) used to build a binary and subsequently recovering function names and types using Fast Library Identification and Recognition Technology (FLIRT). This process is critical for Oxidizer because Rust binaries often include a large amount of statically linked standard library code, and many downstream analyses (such as optimization passes and type reconstruction) depend on knowing the exact `rustc` version to load the correct type definitions.

## Rustc Version Identification

Before symbols can be recovered, the system must identify the version of `rustc` that produced the binary. This is primarily handled by the `RustcVersionIdentification` analysis and the `RustVersionIdentifier` helper class.

### Implementation and Logic
The identification process follows a tiered approach:
1.  **Commit Hash Detection**: It scans the binary's memory data for strings matching the pattern `/rustc/([0-9a-f]{40})[/\\]`. If found, it maps the 40-character commit hash to a semantic version (e.g., `1.75.0`) using the `COMMIT_VERSIONS` dictionary [angr/rust/analyses/type_db_loader.py:49-63]().
2.  **Version String Fallback**: If no commit hash is found, it searches for explicit version strings using regex patterns like `rustc\s+([0-9]+\.[0-9]+\.[0-9]+)` or `rust-([0-9]+\.[0-9]+\.[0-9]+)` [angr/rust/analyses/type_db_loader.py:65-75]().
3.  **Default Version**: If all detection methods fail, it defaults to a sane baseline (e.g., `1.88.0` or `1.61.0`) [angr/rust/analyses/type_db_loader.py:78](), [angr/rust/analyses/known_type_loader.py:76]().

### Data Flow for Version Identification
The following diagram illustrates how the `RustVersionIdentifier` extracts version metadata from the `CFGModel`.

**Rustc Version Detection Flow**
```mermaid
graph TD
    Project["angr.Project"] --> CFG["CFGFast"]
    CFG --> KB["KnowledgeBase"]
    KB --> MD["CFGModel.memory_data"]
    
    subgraph RustVersionIdentifier["RustVersionIdentifier (_extract_rustc_version)"]
        MD --> Strings["_get_all_strings()"]
        Strings --> CommitHash["Regex: /rustc/<hash>/"]
        Strings --> VerStr["Regex: rustc <version>"]
        
        CommitHash --> Map["COMMIT_VERSIONS lookup"]
        VerStr --> Final["Version String"]
        Map --> Final
    end
    
    Final --> ProjectAttr["project.rustc_version"]
```
Sources: [angr/rust/analyses/type_db_loader.py:32-80](), [angr/rust/analyses/known_type_loader.py:16-60]()

---

## FLIRT Analysis Framework

The core of symbol recovery is the FLIRT (Fast Library Identification and Recognition Technology) framework. It matches pre-computed signatures of known libraries (like `libstd`) against the functions in the binary.

### Key Components
*   **`FlirtSignature`**: Represents a signature file on disk, including metadata about the architecture and OS [angr/analyses/flirt/flirt_sig.py:14-14]().
*   **`FlirtMatcher`**: The engine that compares the bytes of a `Function` against the patterns defined in the signature [angr/analyses/flirt/flirt_matcher.py:16-16]().
*   **`FlirtAnalysis`**: The top-level analysis that orchestrates loading `.sig` files and applying them to the `KnowledgeBase` [angr/analyses/flirt/flirt.py:28-44]().

### Signature Database (`flirt_sigs/`)
Oxidizer maintains a database of FLIRT signatures organized by `rustc` version and optimization level (`-O0` through `-O3`).
*   **File Naming**: `{version}-O{opt}.sig` (e.g., `1.70.0-O3.sig`).
*   **Application**: `RustSymbolRecovery` iterates through optimization levels and applies every matching signature found for the identified version [angr/rust/analyses/rust_symbol_recovery.py:41-46]().

Sources: [angr/analyses/flirt/flirt.py:28-110](), [angr/rust/analyses/rust_symbol_recovery.py:19-52]()

---

## Rust Symbol Recovery Pipeline

The `RustSymbolRecovery` analysis coordinates multiple sub-analyses to maximize the number of recovered symbols.

### Execution Stages
1.  **Version Identification**: Runs `RustcVersionIdentification` if the version is not already set [angr/rust/analyses/rust_symbol_recovery.py:26-29]().
2.  **FLIRT Application**: Loads and applies signatures from the `flirt_sigs/` directory using the `Flirt` analysis [angr/rust/analyses/rust_symbol_recovery.py:41-46]().
3.  **Signature Propagation**: Runs `FlirtSigPropagation`. This analysis uses the call graph to propagate names from known functions to unknown ones (e.g., if a known `std` function always calls a specific internal wrapper) [angr/rust/analyses/rust_symbol_recovery.py:59]().
4.  **Cleanup Identification**: Runs `CleanupFunctionIdentification` to identify `drop_in_place` and other memory management stubs [angr/rust/analyses/rust_symbol_recovery.py:66]().

### Cleanup Function Identification
This specialized pass identifies common Rust cleanup functions even when signatures fail. It looks for:
*   **Known Names**: Matches against a hardcoded list including `__rust_dealloc`, `core::ptr::drop_in_place`, and `alloc::raw_vec::RawVecInner::deallocate` [angr/rust/analyses/cleanup_function_identification.py:5-13]().
*   **Null Stubs**: Functions that are essentially `ret` or a standard stack frame setup/teardown with no logic [angr/rust/analyses/cleanup_function_identification.py:20-34]().
*   **Callgraph Propagation**: If a function only calls identified cleanup functions, it is itself marked as a cleanup function [angr/rust/analyses/cleanup_function_identification.py:51-65]().

**Symbol Recovery Pipeline Architecture**
```mermaid
graph LR
    Bin["Binary"] --> CFG["CFGFast"]
    CFG --> RSR["RustSymbolRecovery"]
    
    subgraph Pipeline["RustSymbolRecovery._analyze()"]
        RSR --> RVI["RustcVersionIdentification"]
        RVI --> FLIRT["FlirtAnalysis (Apply .sig files)"]
        FLIRT --> FSP["FlirtSigPropagation"]
        FSP --> CFI["CleanupFunctionIdentification"]
    end
    
    CFI --> KB_Funcs["KnowledgeBase.functions (Named & Demangled)"]
```
Sources: [angr/rust/analyses/rust_symbol_recovery.py:12-82](), [angr/rust/analyses/cleanup_function_identification.py:16-68]()

---

## Technical Detail: Signature Propagation and Matching

The matching process is not a simple byte-for-byte comparison. The `FlirtMatcher` handles:
*   **Masked Bytes**: Bytes that change due to relocation or varying constants are masked out in the `.sig` file.
*   **Tolerant Matching**: The analysis can be configured with a `max_mismatched_bytes` threshold to allow for slight variations in compiler output [angr/analyses/flirt/flirt.py:41]().
*   **Iterative Refinement**: `FlirtAnalysis` matches iteratively. When a function is identified, it may provide context that helps identify its callers or callees in subsequent passes [angr/analyses/flirt/flirt.py:142-152]().

### Demangling
Once a symbol is recovered via FLIRT, it is passed through the `demangle` utility. This converts the mangled Rust symbol (e.g., `_ZN3std2io5stdio6_print17h...E`) into a human-readable format (`std::io::stdio::_print`) [angr/rust/analyses/rust_symbol_recovery.py:56]().

### Summary Table: Recovery Components

| Component | File Path | Purpose |
| :--- | :--- | :--- |
| `RustSymbolRecovery` | [angr/rust/analyses/rust_symbol_recovery.py:12]() | Main orchestrator for Rust-specific symbol recovery. |
| `FlirtAnalysis` | [angr/analyses/flirt/flirt.py:28]() | Generic FLIRT engine for matching patterns. |
| `FlirtSigPropagation` | [angr/rust/analyses/flirt_sig_propagation.py]() | Propagates recovered names across the call graph. |
| `CleanupFunctionIdentification` | [angr/rust/analyses/cleanup_function_identification.py:16]() | Identifies `drop` and `free` related functions. |
| `RustcVersionIdentification` | [angr/rust/analyses/rustc_version_identification.py]() | Determines the `rustc` version from binary metadata. |

Sources: [angr/rust/analyses/rust_symbol_recovery.py:1-82](), [angr/rust/analyses/cleanup_function_identification.py:1-68](), [angr/analyses/flirt/flirt.py:28-110]()

---

# Page: Type Database and Known Type Loader

# Type Database and Known Type Loader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/deobfuscator/api_obf_peephole_optimizer.py](angr/analyses/deobfuscator/api_obf_peephole_optimizer.py)
- [angr/analyses/flirt/flirt.py](angr/analyses/flirt/flirt.py)
- [angr/rust/analyses/__init__.py](angr/rust/analyses/__init__.py)
- [angr/rust/analyses/cleanup_function_identification.py](angr/rust/analyses/cleanup_function_identification.py)
- [angr/rust/analyses/flirt_sig_propagation.py](angr/rust/analyses/flirt_sig_propagation.py)
- [angr/rust/analyses/known_type_loader.py](angr/rust/analyses/known_type_loader.py)
- [angr/rust/analyses/rust_symbol_recovery.py](angr/rust/analyses/rust_symbol_recovery.py)
- [angr/rust/analyses/rustc_version_identification.py](angr/rust/analyses/rustc_version_identification.py)
- [angr/rust/analyses/struct_builder.py](angr/rust/analyses/struct_builder.py)
- [angr/rust/analyses/struct_memory_layout.py](angr/rust/analyses/struct_memory_layout.py)
- [angr/rust/analyses/type_db_loader.py](angr/rust/analyses/type_db_loader.py)
- [angr/rust/knowledge_plugins/__init__.py](angr/rust/knowledge_plugins/__init__.py)
- [angr/rust/knowledge_plugins/known_structs.py](angr/rust/knowledge_plugins/known_structs.py)
- [angr/rust/knowledge_plugins/rust_calling_conventions.py](angr/rust/knowledge_plugins/rust_calling_conventions.py)
- [angr/rust/mixins/ssa_variable_mixin.py](angr/rust/mixins/ssa_variable_mixin.py)
- [angr/rust/optimization_passes/macro/format_macro_simplifier.py](angr/rust/optimization_passes/macro/format_macro_simplifier.py)
- [angr/rust/optimization_passes/outliners/vec_outliner.py](angr/rust/optimization_passes/outliners/vec_outliner.py)

</details>



The Type Database and Known Type Loader system is responsible for identifying the specific `rustc` version used to compile a binary and populating the decompiler with accurate type definitions and function prototypes. Unlike C, where standard library types are relatively stable, Rust's internal layouts (especially for the standard library) change frequently between compiler versions. This subsystem ensures that the decompiler uses the correct memory layouts for structs like `String`, `Vec`, and `Arguments` based on the detected version.

## Architecture and Data Flow

The pipeline begins with version identification, followed by the loading of version-specific JSON or Python databases, and finally the injection of these types into the `KnowledgeBase`.

### High-Level Data Flow

Title: Type Recovery and Injection Pipeline
```mermaid
graph TD
    subgraph "Version Identification Space"
        "RustVersionIdentifier"["RustVersionIdentifier"] -->|"Search Strings"| "COMMIT_VERSIONS"["COMMIT_VERSIONS Mapping"]
        "RustVersionIdentifier" -->|"Output"| "rustc_version"["Detected rustc Version"]
    end

    subgraph "Database Loading Space"
        "rustc_version" --> "TypeDBLoader"["TypeDBLoader"]
        "rustc_version" --> "KnownTypeLoader"["KnownTypeLoader"]
        "TypeDBLoader" -->|"Load JSON"| "JSON_DB"["type_db/*.json"]
        "KnownTypeLoader" -->|"Load Python"| "PY_DB"["definitions/known_types/*.py"]
    end

    subgraph "Knowledge Injection"
        "TypeDBLoader" -->|"Register"| "KnownStructs"["KB.known_structs"]
        "KnownTypeLoader" -->|"Update"| "Functions"["KB.functions (Prototypes)"]
        "KnownStructs" -->|"Query"| "StructBuilder"["StructBuilder"]
    end
```
Sources: [angr/rust/analyses/type_db_loader.py:32-81](), [angr/rust/analyses/known_type_loader.py:16-125]()

## Rust Version Identification

The `RustVersionIdentifier` class [angr/rust/analyses/type_db_loader.py:32]() and the version detection logic in `KnownTypeLoader` [angr/rust/analyses/known_type_loader.py:34]() use two primary strategies to identify the compiler version:

1.  **Commit Hash Lookup**: It scans the binary's memory for strings matching the pattern `/rustc/([0-9a-f]{40})`. This hash is then looked up in `COMMIT_VERSIONS` [angr/rust/definitions/commit_versions.py]() to map it to a semantic version (e.g., `1.75.0`) [angr/rust/analyses/type_db_loader.py:52-63]().
2.  **String Pattern Matching**: As a fallback, it searches for regex patterns like `rustc ([0-9]+\.[0-9]+\.[0-9]+)` or `rust-([0-9]+\.[0-9]+\.[0-9]+)` [angr/rust/analyses/type_db_loader.py:65-75]().

If no version is found, it defaults to a sensible recent version (e.g., `1.88.0` or `1.61.0`) [angr/rust/analyses/type_db_loader.py:78](), [angr/rust/analyses/known_type_loader.py:76]().

## Type Database Loader (`TypeDBLoader`)

`TypeDBLoader` [angr/rust/analyses/type_db_loader.py:81]() is an analysis that parses version-specific JSON type databases. It converts these definitions into `RustSimType` objects.

### Key Parsing Logic
*   **Primitives**: Maps Rust types (`u32`, `isize`, `bool`) to `RustSimTypeInt` or `RustSimTypeSize` with appropriate architecture widths [angr/rust/analyses/type_db_loader.py:98-125]().
*   **Structs**: Recursively parses field definitions. If a struct is referenced but not yet defined, it fetches it from the `_struct_db` [angr/rust/analyses/type_db_loader.py:168-192]().
*   **Type Patches**: After parsing, it applies "patches" to handle complex Rust abstractions. For example, `_to_slice` converts structs with a pointer and a length into `RustSimTypeSlice` or `RustSimTypeStrRef` [angr/rust/analyses/type_db_loader.py:127-139]().

Sources: [angr/rust/analyses/type_db_loader.py:81-192]()

## Known Type Loader and Knowledge Plugins

The `KnownTypeLoader` [angr/rust/analyses/known_type_loader.py:16]() works in tandem with the `KnownStructs` knowledge plugin [angr/rust/knowledge_plugins/known_structs.py:55]() to store and manage recovered types.

### KnownStructs Plugin
This plugin acts as a central repository within the `KnowledgeBase` for all identified Rust structures. It provides:
*   **Storage**: An `OrderedDict` of `RustSimStruct` objects [angr/rust/knowledge_plugins/known_structs.py:59]().
*   **Structural Matching**: The `match_with_known_structs` method uses a `StructMatcher` to identify anonymous or recovered structs by comparing their field offsets and types against known library signatures (e.g., matching `core::fmt::Arguments`) [angr/rust/knowledge_plugins/known_structs.py:16-52]().

### Prototype Injection
`KnownTypeLoader` also loads function prototypes from `definitions/known_types/prototypes_<version>.py`. It iterates through all functions in the knowledge base and, if a demangled name matches a known prototype, it updates the function's prototype and calling convention [angr/rust/analyses/known_type_loader.py:104-121]().

Sources: [angr/rust/knowledge_plugins/known_structs.py:10-77](), [angr/rust/analyses/known_type_loader.py:99-122]()

## Struct Memory Layout Analysis

Because Rust does not guarantee field order (unlike C), `StructMemoryLayoutAnalysis` [angr/rust/analyses/struct_memory_layout.py:136]() is used to recover the actual layout of standard library structs in a specific binary.

### Feature Collection
The analysis uses a `FeatureCollector` (an `AILBlockWalkerBase`) to observe how fields are accessed [angr/rust/analyses/struct_memory_layout.py:20]().
*   **Reads/Writes**: Tracks which offsets are read from or written to [angr/rust/analyses/struct_memory_layout.py:53-63]().
*   **Conditional Uses**: Identifies offsets used in `ConditionalJump` statements, which often indicate discriminant checks for enums [angr/rust/analyses/struct_memory_layout.py:73-74]().
*   **Inter-procedural Tracking**: If a struct is passed to another function, the walker recursively analyzes the callee (up to a depth of 5) to aggregate access patterns [angr/rust/analyses/struct_memory_layout.py:81-97]().

Title: Struct Feature Collection and Layout Recovery
```mermaid
graph LR
    subgraph "Code Entity Space"
        "SMLA"["StructMemoryLayoutAnalysis"]
        "FC"["FeatureCollector"]
        "KB"["KnowledgeBase"]
    end

    "SMLA" -->|"Process Function"| "FC"
    "FC" -->|"Walk AIL Block"| "AIL_Stmt"["AIL Statement (Store/Load)"]
    "AIL_Stmt" -->|"extract_vvar_and_offset"| "Offset"["Field Offset"]
    "Offset" -->|"Record"| "FeatureMap"["feature['reads'|'writes']"]
    "FeatureMap" -->|"Compare"| "KB_KnownStructs"["KB.known_structs"]
```
Sources: [angr/rust/analyses/struct_memory_layout.py:20-132](), [angr/rust/analyses/struct_memory_layout.py:136-163]()

## StructBuilder

`StructBuilder` [angr/rust/analyses/struct_builder.py]() is the utility responsible for taking raw field information (offsets and sizes) and constructing a `RustSimStruct`. It is used when the decompiler encounters a memory region that behaves like a struct but has no symbol. It leverages `KnownStructs` to see if the newly built layout matches any known standard library types.

Sources: [angr/rust/analyses/struct_builder.py](), [angr/rust/knowledge_plugins/known_structs.py:73-74]()

---

# Page: Rust Calling Convention Analysis

# Rust Calling Convention Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/decompiler/return_maker.py](angr/analyses/decompiler/return_maker.py)
- [angr/analyses/decompiler/structured_codegen/rust.py](angr/analyses/decompiler/structured_codegen/rust.py)
- [angr/rust/analyses/rust_calling_convention/__init__.py](angr/rust/analyses/rust_calling_convention/__init__.py)
- [angr/rust/analyses/rust_calling_convention/fact_collector.py](angr/rust/analyses/rust_calling_convention/fact_collector.py)
- [angr/rust/analyses/rust_calling_convention/pathfinder.py](angr/rust/analyses/rust_calling_convention/pathfinder.py)
- [angr/rust/analyses/rust_calling_convention/rust_calling_convention.py](angr/rust/analyses/rust_calling_convention/rust_calling_convention.py)
- [angr/rust/analyses/rust_calling_convention/rust_calling_convention_model.py](angr/rust/analyses/rust_calling_convention/rust_calling_convention_model.py)
- [angr/rust/knowledge_plugins/clinic_factory.py](angr/rust/knowledge_plugins/clinic_factory.py)
- [angr/rust/knowledge_plugins/type_hints.py](angr/rust/knowledge_plugins/type_hints.py)
- [angr/rust/mixins/cfa_mixin.py](angr/rust/mixins/cfa_mixin.py)
- [angr/rust/mixins/dfa_mixin.py](angr/rust/mixins/dfa_mixin.py)
- [angr/rust/mixins/srda_mixin.py](angr/rust/mixins/srda_mixin.py)
- [angr/rust/optimization_passes/__init__.py](angr/rust/optimization_passes/__init__.py)
- [angr/rust/optimization_passes/alloc_simplifier.py](angr/rust/optimization_passes/alloc_simplifier.py)
- [angr/rust/optimization_passes/base.py](angr/rust/optimization_passes/base.py)
- [angr/rust/optimization_passes/cleanup_code_remover.py](angr/rust/optimization_passes/cleanup_code_remover.py)
- [angr/rust/optimization_passes/function_prototype_inference.py](angr/rust/optimization_passes/function_prototype_inference.py)
- [angr/rust/optimization_passes/struct_instantiation_simplifier.py](angr/rust/optimization_passes/struct_instantiation_simplifier.py)
- [angr/rust/optimization_passes/type_corrector.py](angr/rust/optimization_passes/type_corrector.py)
- [angr/rust/optimization_passes/utils.py](angr/rust/optimization_passes/utils.py)
- [angr/rust/sim_type.py](angr/rust/sim_type.py)

</details>



Rust's Application Binary Interface (ABI) significantly deviates from the standard C ABI. Key differences include the frequent use of **return buffers** (retbufs) for large structures, the passing of "fat pointers" (e.g., `&str`, `&[T]`) as multiple registers, and aggressive optimizations that change how arguments are packed. The `RustCallingConventionAnalysis` suite in Oxidizer is designed to recover these conventions to produce accurate function prototypes and clean decompilation.

## Overview of the Analysis Pipeline

The analysis is centered around the `RustCallingConventionAnalysis` class, which orchestrates fact collection from both the callee (the function being analyzed) and its callers to infer the true prototype.

### Key Components

| Component | Role |
| :--- | :--- |
| `RustCallingConventionAnalysis` | The main analysis engine that coordinates fact collection and model building [angr/rust/analyses/rust_calling_convention/rust_calling_convention.py:40-108](). |
| `FactCollector` | Collects semantic "facts" such as memory writes to the first argument (retbuf indicator) and register usage [angr/rust/analyses/rust_calling_convention/rust_calling_convention.py:47-54](). |
| `RustCallingConventionModel` | A data structure that stores recovered facts and the final inferred `RustSimTypeFunction` [angr/rust/analyses/rust_calling_convention/rust_calling_convention_model.py:1-20](). |
| `Pathfinder` | A utility to perform lookahead analysis on control flow paths to detect how return values are used (e.g., discriminant checks) [angr/rust/analyses/rust_calling_convention/pathfinder.py:1-15](). |
| `RustCallingConventions` | A `KnowledgePlugin` that caches recovered models for the entire project [angr/rust/analyses/rust_calling_convention/rust_calling_convention.py:79-81](). |

### Logic Flow: Natural Language to Code Entity
The following diagram maps the logical steps of convention recovery to the specific code entities responsible for them.

Title: Rust ABI Recovery Logic Map
```mermaid
graph TD
    subgraph "Fact Discovery Space"
        A["Identify Argument Usage"] --> B["FactCollector.collect()"]
        C["Identify RetBuf Pattern"] --> D["FactCollector._collect_callee_facts()"]
        E["Identify Call-site Context"] --> F["FactCollector._collect_caller_facts()"]
    end

    subgraph "Code Entity Space"
        B --> G["RustCallingConventionAnalysis._analyze()"]
        D --> H["RustCallingConventionModel.has_write_to_arg0"]
        F --> I["RustCallingConventionModel.callsite_memory_writes"]
    end

    subgraph "Prototype Synthesis Space"
        G --> J["RustCallingConventionAnalysis._infer_prototype()"]
        J --> K["RustSimTypeFunction"]
        K --> L["KnowledgeBase.rust_calling_conventions"]
    end

    style G stroke-width:4px
    style J stroke-width:4px
```
Sources: [angr/rust/analyses/rust_calling_convention/rust_calling_convention.py:117-150](), [angr/rust/analyses/rust_calling_convention/fact_collector.py:1-30]()

## Return Type Inference and Retbuf Detection

One of the most complex aspects of Rust analysis is determining if the first argument of a function is actually a pointer to a "return buffer" (retbuf) provided by the caller.

### Heuristics for Retbuf Detection
The analysis considers a function to have a retbuf if:
1. There are memory writes to the first argument within the callee [angr/rust/analyses/rust_calling_convention/rust_calling_convention.py:48-48]().
2. The caller initializes a stack area and passes its address as the first argument [angr/rust/analyses/rust_calling_convention/rust_calling_convention.py:52-52]().
3. The function is not used in a context that expects a standard register return (e.g., `is_call_expr` is false) [angr/rust/analyses/rust_calling_convention/rust_calling_convention.py:154-158]().

### Lookahead with Pathfinder
The `Pathfinder` is used to look forward from a call-site to see how the returned value (or the retbuf) is consumed. This is critical for identifying `Result` or `Option` types where the caller immediately checks a discriminant [angr/rust/optimization_passes/function_prototype_inference.py:84-138]().

Title: Pathfinder Return-Type Lookahead
```mermaid
graph LR
    subgraph "FunctionPrototypeInference"
        A["CallSite"] --> B["Pathfinder.find_forward_path()"]
        B --> C["_detect_callsite_discriminant_hint()"]
    end

    subgraph "Logic"
        C --> D{"Is return value compared?"}
        D -- "Yes (CmpEQ/CmpNE)" --> E["Infer Enum Variant (Ok/Err)"]
        E --> F["Update RustSimTypeFunction"]
    end
```
Sources: [angr/rust/optimization_passes/function_prototype_inference.py:39-51](), [angr/rust/optimization_passes/function_prototype_inference.py:84-105]()

## Fat Pointer and Combo Argument Recovery

Rust frequently passes fat pointers (e.g., `&str`, which is a `(ptr, len)` pair) in two separate registers. The analysis identifies these by looking for:
1. **Consecutive Register Usage**: Two registers used together in the caller that correspond to a single logical entity in the callee [angr/rust/analyses/rust_calling_convention/rust_calling_convention.py:163-164]().
2. **Standard Library Patterns**: Functions like `String::from` or slice-based operations that take known fat pointer types [angr/rust/optimization_passes/alloc_simplifier.py:68-96]().

The `_infer_combo_arg_types` method merges these split registers back into a single `SimComboArg` or a high-level `RustSimTypeStrRef` [angr/rust/analyses/rust_calling_convention/rust_calling_convention.py:139-139]().

## Implementation in Decompiler Passes

The results of the calling convention analysis are consumed by several optimization passes to clean up the AIL (Ad-hoc Intermediate Language) graph.

### FunctionPrototypeInference
This pass applies the recovered `RustSimTypeFunction` to call sites. If a retbuf was detected, it transforms the call from `func(buf, args...)` to `var = func(args...)`, hiding the low-level pointer passing [angr/rust/optimization_passes/function_prototype_inference.py:54-77]().

### CleanupCodeRemover
Rust's ABI often includes complex cleanup (drop) logic. This pass uses the recovered type information to identify `drop_in_place` calls and adds type hints to the `KnowledgeBase` [angr/rust/optimization_passes/cleanup_code_remover.py:52-64]().

### Data Flow Integration
The analysis heavily utilizes `SRDAMixin` (SSA Reaching Definitions Analysis) and `DFAMixin` to track how values flow into registers and memory at call sites [angr/rust/mixins/srda_mixin.py:9-14](), [angr/rust/mixins/dfa_mixin.py:20-24]().

| Method | Purpose |
| :--- | :--- |
| `get_terminal_vvar_values` | Resolves the final source of a register or stack variable [angr/rust/mixins/srda_mixin.py:27-42](). |
| `collect_callsite_stack_defs` | Finds all stack writes occurring just before a function call [angr/rust/mixins/dfa_mixin.py:82-96](). |
| `extract_write_to_stack_vvar` | Identifies AIL statements that define stack variables [angr/rust/mixins/dfa_mixin.py:98-111](). |

Sources: [angr/rust/mixins/srda_mixin.py](), [angr/rust/mixins/dfa_mixin.py](), [angr/rust/optimization_passes/function_prototype_inference.py]()

## Knowledge Base Persistence
The `RustCallingConventions` plugin ensures that once a function's ABI is recovered, it is cached. This prevents redundant expensive clinic analyses (lifting to AIL) for frequently called functions [angr/rust/analyses/rust_calling_convention/rust_calling_convention.py:79-83]().

Sources:
- `angr/rust/analyses/rust_calling_convention/rust_calling_convention.py`
- `angr/rust/analyses/rust_calling_convention/fact_collector.py`
- `angr/rust/analyses/rust_calling_convention/pathfinder.py`
- `angr/rust/optimization_passes/function_prototype_inference.py`
- `angr/rust/mixins/srda_mixin.py`
- `angr/rust/mixins/dfa_mixin.py`

---

# Page: Rust Optimization Passes

# Rust Optimization Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/decompiler/sequence_walker.py](angr/analyses/decompiler/sequence_walker.py)
- [angr/analyses/decompiler/structured_codegen/rust.py](angr/analyses/decompiler/structured_codegen/rust.py)
- [angr/analyses/deobfuscator/api_obf_peephole_optimizer.py](angr/analyses/deobfuscator/api_obf_peephole_optimizer.py)
- [angr/rust/analyses/__init__.py](angr/rust/analyses/__init__.py)
- [angr/rust/analyses/cleanup_function_identification.py](angr/rust/analyses/cleanup_function_identification.py)
- [angr/rust/analyses/flirt_sig_propagation.py](angr/rust/analyses/flirt_sig_propagation.py)
- [angr/rust/analyses/known_type_loader.py](angr/rust/analyses/known_type_loader.py)
- [angr/rust/analyses/rust_type_hints.py](angr/rust/analyses/rust_type_hints.py)
- [angr/rust/analyses/struct_builder.py](angr/rust/analyses/struct_builder.py)
- [angr/rust/analyses/struct_memory_layout.py](angr/rust/analyses/struct_memory_layout.py)
- [angr/rust/knowledge_plugins/__init__.py](angr/rust/knowledge_plugins/__init__.py)
- [angr/rust/knowledge_plugins/known_structs.py](angr/rust/knowledge_plugins/known_structs.py)
- [angr/rust/knowledge_plugins/rust_calling_conventions.py](angr/rust/knowledge_plugins/rust_calling_conventions.py)
- [angr/rust/mixins/cfa_mixin.py](angr/rust/mixins/cfa_mixin.py)
- [angr/rust/mixins/cfg_transformation_mixin.py](angr/rust/mixins/cfg_transformation_mixin.py)
- [angr/rust/mixins/dfa_mixin.py](angr/rust/mixins/dfa_mixin.py)
- [angr/rust/mixins/srda_mixin.py](angr/rust/mixins/srda_mixin.py)
- [angr/rust/mixins/ssa_variable_mixin.py](angr/rust/mixins/ssa_variable_mixin.py)
- [angr/rust/optimization_passes/__init__.py](angr/rust/optimization_passes/__init__.py)
- [angr/rust/optimization_passes/alloc_simplifier.py](angr/rust/optimization_passes/alloc_simplifier.py)
- [angr/rust/optimization_passes/base.py](angr/rust/optimization_passes/base.py)
- [angr/rust/optimization_passes/cleanup_code_remover.py](angr/rust/optimization_passes/cleanup_code_remover.py)
- [angr/rust/optimization_passes/deref_coercion_simplifier.py](angr/rust/optimization_passes/deref_coercion_simplifier.py)
- [angr/rust/optimization_passes/error_propagation_simplifier.py](angr/rust/optimization_passes/error_propagation_simplifier.py)
- [angr/rust/optimization_passes/function_prototype_inference.py](angr/rust/optimization_passes/function_prototype_inference.py)
- [angr/rust/optimization_passes/macro/format_macro_simplifier.py](angr/rust/optimization_passes/macro/format_macro_simplifier.py)
- [angr/rust/optimization_passes/outliners/string_outliner.py](angr/rust/optimization_passes/outliners/string_outliner.py)
- [angr/rust/optimization_passes/outliners/vec_outliner.py](angr/rust/optimization_passes/outliners/vec_outliner.py)
- [angr/rust/optimization_passes/pattern_match_simplifier.py](angr/rust/optimization_passes/pattern_match_simplifier.py)
- [angr/rust/optimization_passes/pre_pattern_match_simplifier.py](angr/rust/optimization_passes/pre_pattern_match_simplifier.py)
- [angr/rust/optimization_passes/security_check_remover.py](angr/rust/optimization_passes/security_check_remover.py)
- [angr/rust/optimization_passes/str_argument_simplifier.py](angr/rust/optimization_passes/str_argument_simplifier.py)
- [angr/rust/optimization_passes/struct_instantiation_simplifier.py](angr/rust/optimization_passes/struct_instantiation_simplifier.py)
- [angr/rust/optimization_passes/struct_return_simplifier.py](angr/rust/optimization_passes/struct_return_simplifier.py)
- [angr/rust/optimization_passes/type_corrector.py](angr/rust/optimization_passes/type_corrector.py)
- [angr/rust/optimization_passes/utils.py](angr/rust/optimization_passes/utils.py)
- [angr/rust/sim_type.py](angr/rust/sim_type.py)

</details>



The Oxidizer pipeline extends the standard angr decompiler with a suite of Rust-specific optimization passes. These passes are designed to transform low-level AIL (Ad-hoc Intermediate Language) code—which often contains artifacts of Rust's heavy abstractions like monomorphization, bounds checking, and complex enum layouts—into idiomatic Rust pseudocode.

## Infrastructure Mixins

Rust optimization passes leverage a set of composable mixins to perform data-flow and control-flow analysis on AIL. These mixins provide a unified interface for accessing analysis results during the transformation process.

### SRDAMixin (SSA Reaching Definitions)
The `SRDAMixin` provides an interface to `SReachingDefinitions` (SRDA), allowing passes to resolve the values and origins of `VirtualVariable` (vvar) instances.
*   **Key Functions**: 
    *   `get_vvar_value()`: Retrieves the immediate expression assigned to a vvar [angr/rust/mixins/srda_mixin.py:16-25]().
    *   `get_terminal_vvar_value()`: Recursively follows assignments and Phi nodes to find the ultimate source value (e.g., a `Call` or `Const`) [angr/rust/mixins/srda_mixin.py:44-45]().
    *   `get_stack_vvar_by_insn()`: Recovers the vvar associated with a specific stack offset at a given instruction address [angr/rust/mixins/srda_mixin.py:81-96]().

### DFAMixin and CFAMixin
*   **DFAMixin**: Facilitates Data-Flow Analysis, often used in conjunction with `SequenceWalker` to track variable states across structured nodes [angr/rust/mixins/dfa_mixin.py:1-10]().
*   **CFAMixin**: Provides Control-Flow Analysis utilities, such as identifying successors and predecessors in the AIL graph [angr/rust/mixins/cfa_mixin.py:1-10]().

### Infrastructure Data Flow
The following diagram illustrates how these mixins bridge the gap between raw AIL and semantic analysis.

Title: Rust Optimization Infrastructure Data Flow
```mermaid
graph TD
    subgraph "AIL Space"
        AIL_Block["AIL Block"]
        VVar["VirtualVariable (SSA)"]
    end

    subgraph "Infrastructure Mixins"
        SRDA["SRDAMixin"]
        CFA["CFAMixin"]
        DFA["DFAMixin"]
    end

    subgraph "angr Core Analyses"
        S_RDA["SReachingDefinitions"]
        Prop["Propagator"]
    end

    AIL_Block --> SRDA
    VVar --> SRDA
    SRDA --> S_RDA
    CFA --> AIL_Block
    DFA --> Prop
    
    SRDA -.->|"get_terminal_vvar_value()"| Source["Call / Const / Struct"]
```
Sources: [angr/rust/mixins/srda_mixin.py:9-15](), [angr/rust/optimization_passes/struct_instantiation_simplifier.py:149-157]()

---

## Core Optimization Passes

### AllocSimplifier
This pass identifies heap allocation patterns (e.g., `__rust_alloc`) followed by immediate initialization and transforms them into high-level Rust constructs like `String::from` or the `vec![]` macro.

*   **Logic**: It looks for a sequence of an allocation call, several `Store` statements to the allocated buffer, and a final object construction (e.g., creating a `Vec` struct) [angr/rust/optimization_passes/alloc_simplifier.py:133-145]().
*   **String Recovery**: If the allocated bytes are printable, it replaces the logic with a call to `String::from` [angr/rust/optimization_passes/alloc_simplifier.py:68-96]().
*   **Vec Recovery**: If the initialization is uniform, it generates a `FunctionLikeMacro` representing `vec![...]` [angr/rust/optimization_passes/alloc_simplifier.py:98-131]().

### StructInstantiationSimplifier
Simplifies the manual field-by-field initialization of structs into a single `Struct` expression.
*   **Implementation**: It uses a `StructBuilder` to resolve offsets and match them against known struct layouts from the `TypeDB` [angr/rust/optimization_passes/struct_instantiation_simplifier.py:26-40]().
*   **Recursive Building**: It can handle nested structs and arrays by rebasing field offsets during the build process [angr/rust/optimization_passes/struct_instantiation_simplifier.py:83-120]().

### FunctionPrototypeInference
Rust functions often return complex types (Enums like `Result` or `Option`) or use return-buffer pointers (`retbuf`). This pass infers these prototypes by looking at how return values are used at call sites.
*   **Discriminant Hinting**: It detects patterns like `if (return_value == 0) { ... }` to determine if a function returns a `Result` and which value corresponds to `Ok` vs `Err` [angr/rust/optimization_passes/function_prototype_inference.py:84-138]().
*   **Retbuf Handling**: If the first argument is a pointer used to store the return value, it normalizes the prototype to show the struct as the actual return type [angr/rust/optimization_passes/function_prototype_inference.py:54-77]().

### CleanupCodeRemover
Removes calls to destructors and deallocators (e.g., `drop_in_place`, `__rust_dealloc`) that clutter the decompilation but are implicitly handled by Rust's ownership system.
*   **Target Functions**: Matches against `core::ptr::drop_in_place`, `free`, and `RawVec::deallocate` [angr/rust/optimization_passes/cleanup_code_remover.py:10-20]().
*   **Type Hinting**: Before removing a `drop_in_place` call, it extracts the type parameter from the demangled name and adds it to the `KnowledgeBase` as a type hint for the variable being dropped [angr/rust/optimization_passes/cleanup_code_remover.py:52-65]().

### PatternMatchSimplifier
One of the most complex passes, it transforms nested `if-else` chains that check enum discriminants into `PatternMatchNode` (match statements) or `IfLetNode` (if let statements).
*   **Scrutinee Extraction**: Identifies the variable being matched (the "scrutinee") and the discriminant being compared [angr/rust/optimization_passes/pattern_match_simplifier.py:174-177]().
*   **Move Statement Collection**: It identifies `Assignment` statements inside the match arms that move data out of the enum fields and hides them, representing them as pattern bindings instead [angr/rust/optimization_passes/pattern_match_simplifier.py:57-99]().

### StructReturnSimplifier
Simplifies functions that return large structs via a pointer passed as the first argument (ABI-level return).
*   **Pathfinding**: Uses the `Pathfinder` to find paths where data is stored into the `arg0` pointer before returning [angr/rust/optimization_passes/struct_return_simplifier.py:137-138]().
*   **Enum Conversion**: If the returned struct matches the layout of a known `Result` or `Option` variant, it converts the return expression into an `Enum` constructor [angr/rust/optimization_passes/struct_return_simplifier.py:92-109]().

### FormatMacroSimplifier
Recovers `println!`, `format!`, and `panic!` macros by analyzing calls to internal formatting functions like `std::io::stdio::_print`.
*   **Arguments Recovery**: It reconstructs the `core::fmt::Arguments` structure, which contains the format string pieces and the arguments to be formatted [angr/rust/optimization_passes/macro/format_macro_simplifier.py:137-152]().
*   **Macro Selection**: Maps internal function names to user-facing macros (e.g., `_print` + `\n` -> `println`) [angr/rust/optimization_passes/macro/format_macro_simplifier.py:107-126]().

### SecurityCheckRemover
Removes compiler-inserted security checks such as stack canary verification and arithmetic overflow checks that are not part of the original source logic [angr/rust/optimization_passes/__init__.py:36]().

---

## Pass Pipeline Execution

The passes are executed in a specific order relative to the decompiler's variable recovery and structuring stages.

| Stage | Passes |
| :--- | :--- |
| **Before Variable Recovery** | `CleanupCodeRemover`, `SecurityCheckRemover`, `FunctionPrototypeInference`, `StructInstantiationSimplifier`, `FormatMacroSimplifier`, `StructReturnSimplifier` |
| **After Variable Recovery** | `StrArgumentSimplifier`, `DerefCoercionSimplifierUninlined` |
| **After Structuring** | `PatternMatchSimplifier`, `ErrorPropagationSimplifier` |

Sources: [angr/rust/optimization_passes/__init__.py:28-59]()

## Optimization Entity Mapping

The following diagram maps high-level Rust concepts to the specific AIL classes and optimization passes that handle them.

Title: Rust Concept to Code Entity Mapping
```mermaid
graph LR
    subgraph "Rust Language Concept"
        Match["match / if let"]
        VecNew["vec![1, 2, 3]"]
        Print["println!"]
        Drop["drop(x)"]
    end

    subgraph "Oxidizer Pass"
        PM_Pass["PatternMatchSimplifier"]
        Alloc_Pass["AllocSimplifier"]
        Fmt_Pass["FormatMacroSimplifier"]
        Clean_Pass["CleanupCodeRemover"]
    end

    subgraph "AIL / Structuring Node"
        PM_Node["PatternMatchNode"]
        IL_Node["IfLetNode"]
        FL_Macro["FunctionLikeMacro"]
        Call_Node["Call"]
    end

    Match --> PM_Pass
    PM_Pass --> PM_Node
    PM_Pass --> IL_Node
    
    VecNew --> Alloc_Pass
    Alloc_Pass --> FL_Macro
    
    Print --> Fmt_Pass
    Fmt_Pass --> FL_Macro
    
    Drop --> Clean_Pass
    Clean_Pass --> Call_Node
```
Sources: [angr/rust/optimization_passes/pattern_match_simplifier.py:17-18](), [angr/rust/optimization_passes/alloc_simplifier.py:121-130](), [angr/rust/optimization_passes/macro/format_macro_simplifier.py:88-93](), [angr/rust/optimization_passes/cleanup_code_remover.py:26-30]()

Sources:
*   Pass Registry: [angr/rust/optimization_passes/__init__.py:28-60]()
*   AllocSimplifier: [angr/rust/optimization_passes/alloc_simplifier.py:48-150]()
*   StructInstantiationSimplifier: [angr/rust/optimization_passes/struct_instantiation_simplifier.py:149-160]()
*   PatternMatchSimplifier: [angr/rust/optimization_passes/pattern_match_simplifier.py:101-173]()
*   CleanupCodeRemover: [angr/rust/optimization_passes/cleanup_code_remover.py:26-40]()
*   SRDAMixin: [angr/rust/mixins/srda_mixin.py:9-42]()
*   FunctionPrototypeInference: [angr/rust/optimization_passes/function_prototype_inference.py:10-53]()
*   FormatMacroSimplifier: [angr/rust/optimization_passes/macro/format_macro_simplifier.py:88-126]()

---

# Page: Rust Typehoon: Enum and ADT Type Inference

# Rust Typehoon: Enum and ADT Type Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/decompiler/optimization_passes/register_save_area_simplifier_adv.py](angr/analyses/decompiler/optimization_passes/register_save_area_simplifier_adv.py)
- [angr/analyses/typehoon/lifter.py](angr/analyses/typehoon/lifter.py)
- [angr/analyses/typehoon/simple_solver.py](angr/analyses/typehoon/simple_solver.py)
- [angr/analyses/typehoon/translator.py](angr/analyses/typehoon/translator.py)
- [angr/analyses/typehoon/typeconsts.py](angr/analyses/typehoon/typeconsts.py)
- [angr/analyses/typehoon/typehoon.py](angr/analyses/typehoon/typehoon.py)
- [angr/analyses/typehoon/typevars.py](angr/analyses/typehoon/typevars.py)
- [angr/analyses/variable_recovery/engine_ail.py](angr/analyses/variable_recovery/engine_ail.py)
- [angr/analyses/variable_recovery/engine_base.py](angr/analyses/variable_recovery/engine_base.py)
- [angr/rust/typehoon/lifter.py](angr/rust/typehoon/lifter.py)
- [angr/rust/typehoon/translator.py](angr/rust/typehoon/translator.py)
- [angr/rust/typehoon/typehoon.py](angr/rust/typehoon/typehoon.py)
- [angr/rustylib.cp313-win_amd64.pyd](angr/rustylib.cp313-win_amd64.pyd)
- [tests/analyses/decompiler/test_register_save_area_simplifier_adv.py](tests/analyses/decompiler/test_register_save_area_simplifier_adv.py)
- [tests/analyses/test_typehoon.py](tests/analyses/test_typehoon.py)

</details>



The **Typehoon** analysis in Oxidizer is a constraint-based type inference system, originally based on the Polymorphic Type Inference for Machine Code (Retypd) approach [angr/analyses/typehoon/typehoon.py:20-29](). The Rust-specific extension, **RustTypehoon**, extends this framework to handle Algebraic Data Types (ADTs), specifically Rust's complex enum layouts and discriminants [angr/rust/typehoon/typehoon.py:17-18]().

## System Architecture and Data Flow

The type inference pipeline starts with `VariableRecoveryFast`, which generates type constraints from AIL IR. These constraints are then solved by `SimpleSolver` and translated back into Rust-specific `SimType` objects.

### Type Inference Pipeline

```mermaid
graph TD
    subgraph "Code Entity Space"
        VR[VariableRecoveryFast]
        TH[RustTypehoon]
        SOLV[SimpleSolver]
        TRANS[RustTypeTranslator]
        LIFT[RustTypeLifter]
    end

    subgraph "Data Flow"
        AIL[AIL IR Blocks] --> VR
        VR -->|TypeConstraints| TH
        TH -->|Constraint Graph| SOLV
        SOLV -->|TypeConstant Solution| TRANS
        TRANS -->|RustSimType| KB[KnowledgeBase: Variable Types]
        EXISTING_TYPES[SimType Objects] --> LIFT
        LIFT -->|TypeConstants| TH
    end

    VR -.->|Uses| LIFT
    TH -.->|Uses| SOLV
    TH -.->|Uses| TRANS
```
**Sources:** [angr/analyses/typehoon/typehoon.py:20-32](), [angr/rust/typehoon/typehoon.py:17-38](), [angr/analyses/variable_recovery/engine_ail.py:29-54]()

## Rust-Specific Type Modeling

Oxidizer introduces several `TypeConstant` and `SimType` subclasses to represent Rust's unique type system.

### Rust ADT Constants
In the Typehoon solver domain, types are represented as `TypeConstant` objects [angr/analyses/typehoon/typeconsts.py:28-31](). Rust extensions include:
*   **`RustEnum`**: A type constant representing a Rust enum with multiple variants, each having a discriminant and optional fields [angr/rust/typehoon/lifter.py:24-25](), [angr/rust/typehoon/translator.py:156-173]().
*   **`EnumVariant`**: Describes a single arm of an enum, including its discriminant value and bit size [angr/rust/typehoon/lifter.py:82-89]().

### SimType Equivalents
The `RustTypeTranslator` converts solved constants into `RustSimType` objects used by the decompiler [angr/rust/typehoon/translator.py:31-34]():
*   **`RustSimTypeResult`**: Specifically handles the `Result<T, E>` layout [angr/rust/typehoon/translator.py:128-141]().
*   **`RustSimTypeOption`**: Specifically handles the `Option<T>` layout [angr/rust/typehoon/translator.py:143-154]().
*   **`RustSimEnum`**: A general-purpose representation for arbitrary Rust enums [angr/rust/typehoon/translator.py:162-173]().

| Type Constant | SimType Equivalent | Purpose |
| :--- | :--- | :--- |
| `Int8` - `Int128` | `RustSimTypeInt` | Sized integers with Rust semantics [angr/rust/typehoon/translator.py:59-72]() |
| `Pointer64` | `RustSimTypeReference` | Rust references (`&T` or `&mut T`) [angr/rust/typehoon/translator.py:48-54]() |
| `Struct` | `RustSimStruct` | Rust ADT structs or Tuple structs [angr/rust/typehoon/translator.py:83-99]() |
| `RustEnum` | `RustSimEnum` | Pattern-matched enums [angr/rust/typehoon/translator.py:156-173]() |

**Sources:** [angr/rust/typehoon/translator.py:8-20](), [angr/rust/typehoon/lifter.py:3-13](), [angr/analyses/typehoon/typeconsts.py:33-57]()

## Implementation Detail: RustTypeTranslator

The `RustTypeTranslator` is responsible for the mapping from the abstract mathematical lattice of the solver back into the concrete type system of the decompiler.

```mermaid
graph LR
    subgraph "RustTypeTranslator [_tc2simtype]"
        TC[TypeConstant] --> H[Handler Lookup]
        H -->|Pointer64| P[_translate_Pointer64]
        H -->|Struct| S[_translate_Struct]
        H -->|RustEnum| RE[_translate_RustEnum]
        
        RE -->|Name check| RES[Result<T,E>]
        RE -->|Name check| OPT[Option<T>]
        RE -->|Default| GEN[General Enum]
    end

    GEN --> RS_ENUM[RustSimEnum]
    RES --> RS_RES[RustSimTypeResult]
    OPT --> RS_OPT[RustSimTypeOption]
```

Key Logic in `RustTypeTranslator`:
*   **Padding**: When translating structs, if offsets are non-contiguous, it automatically inserts `padding_` fields using `RustSimTypeArray` of `u8` [angr/rust/typehoon/translator.py:103-109]().
*   **Backpatching**: Since types can be recursive (e.g., a linked list node pointing to itself), the translator uses `RustSimTypeTempRef` during the first pass and then resolves them in a `backpatch` phase [angr/rust/typehoon/translator.py:23-30](), [angr/rust/typehoon/typehoon.py:111-112]().

**Sources:** [angr/rust/typehoon/translator.py:31-186](), [angr/rust/typehoon/typehoon.py:96-115]()

## Constraint Generation and Lifting

The inference engine relies on `TypeLifter` and `RustTypeLifter` to convert existing knowledge (like symbols from a Type Database) into constraints.

### The Role of SimEngineVRAIL
The `SimEngineVRAIL` engine processes AIL statements and generates constraints [angr/analyses/variable_recovery/engine_ail.py:29-35]():
1.  **Assignments**: `Subtype` constraints are created between the source and destination [angr/analyses/variable_recovery/engine_ail.py:124-126]().
2.  **Loads/Stores**: `Load` and `Store` labels are applied to type variables to track pointer dereferences [angr/analyses/variable_recovery/engine_base.py:24]().
3.  **Calls**: Function arguments and return values generate `FuncIn` and `FuncOut` constraints [angr/analyses/variable_recovery/engine_ail.py:182-185]().

### RustTypeLifter
`RustTypeLifter` performs the inverse of the translator. It takes a `RustSimType` (perhaps recovered from DWARF or a signature) and "lifts" it into the solver's `TypeConstant` domain [angr/rust/typehoon/lifter.py:30-34]().
*   It handles `RustSimStruct` by recursively lifting fields and mapping offsets [angr/rust/typehoon/lifter.py:64-80]().
*   It handles `RustSimEnum` and its variants, preserving discriminant values for the solver [angr/rust/typehoon/lifter.py:91-94]().

**Sources:** [angr/analyses/variable_recovery/engine_ail.py:65-185](), [angr/rust/typehoon/lifter.py:43-106]()

## SimpleSolver and the Lattice

The `SimpleSolver` uses a lattice to determine the "least upper bound" of types when multiple constraints apply to the same variable [angr/analyses/typehoon/simple_solver.py:10-15]().

### 64-bit Rust Lattice
The solver defines a directed graph where edges represent `Subtype` relationships [angr/analyses/typehoon/simple_solver.py:109-128]():
*   `Top` -> `Int`
*   `Int` -> `Int64`, `Int32`, etc.
*   `Int64` -> `Pointer64`
*   `Int32` -> `Enum`
*   `Enum`, `Pointer64`, `IntX` -> `Bottom`

When the solver encounters a Rust-specific discriminant check (e.g., comparing a register against a constant), it constrains the variable to be a `RustEnum` or an `Enum` type constant [angr/analyses/typehoon/simple_solver.py:126-127]().

**Sources:** [angr/analyses/typehoon/simple_solver.py:108-153](), [angr/analyses/typehoon/typevars.py:85-95]()

---

# Page: SimProcedures and Library Modeling

# SimProcedures and Library Modeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/ail_callable.py](angr/ail_callable.py)
- [angr/analyses/cfg/__init__.py](angr/analyses/cfg/__init__.py)
- [angr/analyses/decompiler/expression_narrower.py](angr/analyses/decompiler/expression_narrower.py)
- [angr/engines/ail/__init__.py](angr/engines/ail/__init__.py)
- [angr/engines/ail/callstack.py](angr/engines/ail/callstack.py)
- [angr/engines/ail/engine_light.py](angr/engines/ail/engine_light.py)
- [angr/engines/ail/engine_successors.py](angr/engines/ail/engine_successors.py)
- [angr/engines/ail/setup.py](angr/engines/ail/setup.py)
- [angr/misc/autoimport.py](angr/misc/autoimport.py)
- [angr/procedures/definitions/__init__.py](angr/procedures/definitions/__init__.py)
- [angr/procedures/libc/atoi.py](angr/procedures/libc/atoi.py)
- [angr/procedures/libc/fflush.py](angr/procedures/libc/fflush.py)
- [angr/procedures/libc/fgetc.py](angr/procedures/libc/fgetc.py)
- [angr/procedures/libc/fscanf.py](angr/procedures/libc/fscanf.py)
- [angr/procedures/libc/getchar.py](angr/procedures/libc/getchar.py)
- [angr/procedures/libc/memcmp.py](angr/procedures/libc/memcmp.py)
- [angr/procedures/libc/memcpy.py](angr/procedures/libc/memcpy.py)
- [angr/procedures/libc/memset.py](angr/procedures/libc/memset.py)
- [angr/procedures/libc/puts.py](angr/procedures/libc/puts.py)
- [angr/procedures/libc/scanf.py](angr/procedures/libc/scanf.py)
- [angr/procedures/libc/sscanf.py](angr/procedures/libc/sscanf.py)
- [angr/procedures/libc/system.py](angr/procedures/libc/system.py)
- [angr/procedures/procedure_dict.py](angr/procedures/procedure_dict.py)
- [angr/procedures/stubs/format_parser.py](angr/procedures/stubs/format_parser.py)
- [angr/sim_procedure.py](angr/sim_procedure.py)
- [tests/sim/test_ail_exec.py](tests/sim/test_ail_exec.py)

</details>



In binary analysis, executing every library function (like `malloc`, `printf`, or `strlen`) symbolically is often computationally expensive or impossible if the library code is missing. angr addresses this using **SimProcedures**: Python-based models that simulate the effects of a function on the `SimState` without executing the actual machine code of the function.

### Overview of Library Modeling

SimProcedures provide a high-level summary of a function's behavior. When the simulation engine encounters a call to a hooked address, it executes the Python `run()` method of the associated `SimProcedure` class instead of lifting and executing the binary's basic blocks.

| Component | Role | Code Entity |
| --- | --- | --- |
| **Base Class** | The interface for defining new models. | `SimProcedure` [angr/sim_procedure.py:36-116]() |
| **Registry** | Global mapping of library names to procedure classes. | `SIM_PROCEDURES` [angr/procedures/procedure_dict.py:13-13]() |
| **Library Definition** | Metadata about a library (types, calling conventions). | `SimLibrary` [angr/procedures/definitions/__init__.py:131-142]() |
| **Execution Engine** | Engine capable of executing procedures on AIL. | `SimEngineAILSimState` [angr/engines/ail/engine_light.py:34-37]() |

### Core Abstractions

The following diagram illustrates how natural language function definitions are translated into the angr code entities that model them.

**Library Modeling Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'libc strlen function'"]
        B["'POSIX read syscall'"]
    end

    subgraph "Code Entity Space"
        C["SimProcedure Class"]
        D["SimLibrary Definition"]
        E["SIM_PROCEDURES Registry"]
    end

    A -->|Implements| C
    C -->|Registered in| E
    D -->|Provides Prototypes for| C
    B -->|Defined in| D
    
    style C fill:none,stroke-width:2px
    style D fill:none,stroke-width:2px
    style E fill:none,stroke-width:2px
```
Sources: [angr/sim_procedure.py:36-116](), [angr/procedures/definitions/__init__.py:131-154](), [angr/procedures/procedure_dict.py:11-34]()

---

### SimProcedure Base and Procedure Registry

The `SimProcedure` class is the foundation for all models. It provides access to the current `SimState` via `self.state`, allowing the model to read arguments, modify memory, and set return values. 

- **Argument Extraction**: SimProcedures automatically extract arguments based on the function's prototype or the `num_args` attribute [angr/sim_procedure.py:96-97]().
- **Auto-import**: angr uses an `autoimport` mechanism to scan the `angr.procedures` directory and populate the `SIM_PROCEDURES` dictionary [angr/procedures/procedure_dict.py:17-28]().
- **AIL Execution**: While traditionally used in symbolic execution, the `SimEngineAILSimState` allows SimProcedures to be executed within the AIL (Ad-hoc Intermediate Language) framework used by the decompiler [angr/engines/ail/engine_light.py:34-46]().

For details, see [SimProcedure Base and Procedure Registry](#7.1).

### Platform Procedure Libraries

angr includes an extensive library of pre-written SimProcedures for common platforms:
- **libc/glibc**: Models for standard C functions like `memcpy` [angr/procedures/libc/memcpy.py:13-16](), `memset` [angr/procedures/libc/memset.py:11-11](), and `scanf` family [angr/procedures/libc/fscanf.py:7-7]().
- **Format String Parser**: A specialized stub used by `printf` and `scanf` to parse format specifiers and apply constraints to the state [angr/procedures/stubs/format_parser.py:21-25]().
- **Syscalls**: Linux, Windows (Win32, ntdll), and CGC syscalls are modeled to handle OS-level interactions like file I/O and process management.

**Code Entity Relationship: Library Components**
```mermaid
graph LR
    subgraph "angr.procedures"
        F["SimLibrary (libc)"]
        G["SimProcedure (strlen)"]
        H["FormatString Parser"]
    end

    F -->|Contains| G
    G -->|Uses| H
    
    subgraph "angr.sim_type"
        I["SimTypeFunction"]
    end
    
    F -->|References| I
```
Sources: [angr/procedures/definitions/__init__.py:144-154](), [angr/procedures/stubs/format_parser.py:21-25](), [angr/procedures/libc/memcpy.py:13-16]()

For details, see [Platform Procedure Libraries](#7.2).

### Java/JVM Procedure Support

Modeling Java environments requires a different approach due to the Java Native Interface (JNI) and the Soot IR. 
- **Soot Engine**: The `CFGFastSoot` analysis and the Soot engine handle the execution of JVM bytecode [angr/analyses/cfg/__init__.py:8-8]().
- **JNI Stubs**: SimProcedures are used to model the boundary between Java and native code, including field access, method calls, and array operations.

For details, see [Java/JVM Procedure Support (Soot Engine)](#7.3).

---
Sources:
- [angr/sim_procedure.py:36-116]()
- [angr/procedures/definitions/__init__.py:131-154]()
- [angr/procedures/procedure_dict.py:11-34]()
- [angr/engines/ail/engine_light.py:34-46]()
- [angr/procedures/stubs/format_parser.py:21-25]()
- [angr/analyses/cfg/__init__.py:1-22]()

---

# Page: SimProcedure Base and Procedure Registry

# SimProcedure Base and Procedure Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/ail_callable.py](angr/ail_callable.py)
- [angr/analyses/analysis.py](angr/analyses/analysis.py)
- [angr/analyses/callee_cleanup_finder.py](angr/analyses/callee_cleanup_finder.py)
- [angr/analyses/cfg/__init__.py](angr/analyses/cfg/__init__.py)
- [angr/analyses/decompiler/expression_narrower.py](angr/analyses/decompiler/expression_narrower.py)
- [angr/analyses/static_hooker.py](angr/analyses/static_hooker.py)
- [angr/engines/ail/__init__.py](angr/engines/ail/__init__.py)
- [angr/engines/ail/callstack.py](angr/engines/ail/callstack.py)
- [angr/engines/ail/engine_light.py](angr/engines/ail/engine_light.py)
- [angr/engines/ail/engine_successors.py](angr/engines/ail/engine_successors.py)
- [angr/engines/ail/setup.py](angr/engines/ail/setup.py)
- [angr/engines/procedure.py](angr/engines/procedure.py)
- [angr/misc/autoimport.py](angr/misc/autoimport.py)
- [angr/procedures/definitions/__init__.py](angr/procedures/definitions/__init__.py)
- [angr/procedures/linux_kernel/brk.py](angr/procedures/linux_kernel/brk.py)
- [angr/procedures/linux_kernel/mmap.py](angr/procedures/linux_kernel/mmap.py)
- [angr/procedures/procedure_dict.py](angr/procedures/procedure_dict.py)
- [angr/sim_procedure.py](angr/sim_procedure.py)
- [tests/sim/test_ail_exec.py](tests/sim/test_ail_exec.py)

</details>



SimProcedures are Python-based models of functions and system calls. They allow angr to bypass the symbolic execution of complex library code by providing a high-level summary of the function's effects on the `SimState`. This is essential for performance and for handling external environment interactions (like I/O or heap management) that cannot be easily lifted to VEX or AIL.

## The SimProcedure Base Class

The `SimProcedure` class is the foundational abstraction for modeling library functions [angr/sim_procedure.py:36-116](). It provides the infrastructure to extract arguments from a `SimState` according to a calling convention, execute arbitrary Python code to mutate that state, and handle control flow returns or jumps.

### Key Attributes and Configuration
- **`run()`**: The primary method implemented by subclasses to define the procedure's behavior [angr/sim_procedure.py:40-41]().
- **`prototype`**: A `SimTypeFunction` object describing the function signature, used for automatic argument extraction [angr/sim_procedure.py:140-142]().
- **`cc`**: The `SimCC` (Calling Convention) used to interface with the state's registers and stack [angr/sim_procedure.py:139]().
- **Control Flow Flags**:
    - `NO_RET`: Set to `True` if the procedure never returns (e.g., `exit()`) [angr/sim_procedure.py:62]().
    - `ADDS_EXITS`: Set to `True` if the procedure performs custom control flow (e.g., `longjmp()`) [angr/sim_procedure.py:65]().
    - `IS_FUNCTION`: Indicates if the procedure emulates a function (default `True`) [angr/sim_procedure.py:66]().

### Execution Lifecycle
When a `SimProcedure` is executed, the `ProcedureEngine` (via `ProcedureMixin`) coordinates the transition from the symbolic engine to Python code [angr/engines/procedure.py:13-58]().

1. **Setup**: The engine populates `state.scratch.sim_procedure` and sets up `SimSuccessors` [angr/engines/procedure.py:20-29]().
2. **Argument Extraction**: The procedure uses its `prototype` and `cc` to deserialize arguments from the state into the `self.arguments` list [angr/sim_procedure.py:103-105]().
3. **Run**: The `run()` method is called with extracted arguments.
4. **Return**: If the procedure returns, the engine handles placing the return value in the appropriate register/stack location defined by the calling convention [angr/sim_procedure.py:109-110]().

**Sources:** [angr/sim_procedure.py:36-150](), [angr/engines/procedure.py:13-70]()

## Procedure Registry and Autoimport

angr uses an automated mechanism to discover and categorize SimProcedures across the codebase.

### `SIM_PROCEDURES` Registry
The `SIM_PROCEDURES` global dictionary serves as the central repository for all available procedures [angr/procedures/procedure_dict.py:13](). It is organized by "library name" (e.g., `libc`, `posix`, `linux_kernel`).

### Autoimport Mechanism
The registry is populated using `autoimport.auto_import_packages` [angr/procedures/procedure_dict.py:17](). It scans the `angr.procedures` package for any class inheriting from `SimProcedure` [angr/procedures/procedure_dict.py:19]().
- **Custom Mapping**: Procedures can define a `__provides__` attribute to manually specify which library and function name they represent [angr/procedures/procedure_dict.py:20-24]().
- **Aliasing**: The `ALT_NAMES` attribute allows a single SimProcedure class to register under multiple names (e.g., `_IO_putc` and `putc`) [angr/procedures/procedure_dict.py:29-31]().

### Procedure Discovery Flow
Title: SimProcedure Discovery and Registration
```mermaid
graph TD
    subgraph "Filesystem Space"
        DIR["angr/procedures/"]
        LIBC["libc/strlen.py"]
        POSIX["posix/read.py"]
    end

    subgraph "Code Entity Space"
        AI["auto_import_packages()"]
        SP_BASE["SimProcedure Base Class"]
        REG["SIM_PROCEDURES Registry (dict)"]
        
        PROC_STRLEN["class strlen(SimProcedure)"]
        PROC_READ["class read(SimProcedure)"]
    end

    DIR --> AI
    AI -->|Finds Subclasses| SP_BASE
    LIBC --> PROC_STRLEN
    POSIX --> PROC_READ
    
    PROC_STRLEN -->|Registered as| REG
    PROC_READ -->|Registered as| REG

    REG -->|Used by| PROJ_HOOK["project.hook()"]
```
**Sources:** [angr/procedures/procedure_dict.py:1-51](), [angr/misc/autoimport.py]()

## Library Definitions and SIM_LIBRARIES

While `SIM_PROCEDURES` contains the implementations, `SIM_LIBRARIES` contains the metadata about dynamic libraries.

### `SimLibrary` Class
A `SimLibrary` describes a library's API, including its function prototypes and default calling conventions [angr/procedures/definitions/__init__.py:131-142]().
- **Prototypes**: Stores `SimTypeFunction` definitions for functions, even if a SimProcedure implementation does not exist [angr/procedures/definitions/__init__.py:148]().
- **Type Collections**: References `SimTypeCollection` for library-specific structs and typedefs [angr/procedures/definitions/__init__.py:145]().
- **Fallback Procedures**: Specifies which stub to use (e.g., `ReturnUnconstrained`) if a function is called but no specific SimProcedure is found [angr/procedures/definitions/__init__.py:153]().

### `SimTypeCollection`
This class manages groups of types (often parsed from C headers) that are shared across a library [angr/procedures/definitions/__init__.py:32-41](). It supports lazy loading of types from JSON definitions [angr/procedures/definitions/__init__.py:73-89]().

**Sources:** [angr/procedures/definitions/__init__.py:28-154]()

## AIL Execution Engine for SimProcedures

angr supports executing SimProcedures even when using the AIL (Ad-hoc Intermediate Language) engine, which is primarily used for decompiler-centric analysis.

### `SimEngineAILSimState`
This engine provides a lightweight environment for symbolically executing AIL blocks [angr/engines/ail/engine_light.py:34-46](). It integrates with SimProcedures by:
1. **Lifting**: Using `Clinic` to lift addresses to AIL [angr/engines/ail/engine_light.py:88-91]().
2. **Call Handling**: When an AIL `Call` statement is encountered, the engine can transition to a SimProcedure if the target is hooked [angr/engines/ail/engine_light.py:180-184]().
3. **State Management**: It uses an `AILCallStack` to manage virtual variables and register states during the procedure execution [angr/engines/ail/engine_light.py:82-86]().

### AIL Execution Data Flow
Title: AIL to SimProcedure Execution Flow
```mermaid
graph LR
    subgraph "AIL Engine (SimEngineAILSimState)"
        BLOCK["AIL Block"]
        STMT_CALL["Call Statement"]
        LIFTER["ail_lifter"]
    end

    subgraph "SimProcedure Execution"
        PROC_EXEC["SimProcedure.execute()"]
        STATE["SimState (AIL Mode)"]
        SUCCESSORS["SimSuccessors"]
    end

    BLOCK --> STMT_CALL
    STMT_CALL -->|Lookup Hook| PROC_EXEC
    LIFTER -->|Provides IR| BLOCK
    PROC_EXEC -->|Mutates| STATE
    STATE -->|Produces| SUCCESSORS
```
**Sources:** [angr/engines/ail/engine_light.py:34-184](), [tests/sim/test_ail_exec.py:28-66]()

## Static Hooker Analysis

The `StaticHooker` analysis is a specialized tool that automatically applies SimProcedures to statically linked binaries [angr/analyses/static_hooker.py:13-19]().

1. **Symbol Scanning**: It iterates through the symbols in the main binary [angr/analyses/static_hooker.py:31-33]().
2. **Library Matching**: For each function symbol, it checks `SIM_LIBRARIES` to see if a matching implementation exists for the requested library [angr/analyses/static_hooker.py:39-40]().
3. **Hooking**: If a match is found, it hooks the function's address with the corresponding `SimProcedure` [angr/analyses/static_hooker.py:41-47]().

**Sources:** [angr/analyses/static_hooker.py:13-53]()

---

# Page: Platform Procedure Libraries

# Platform Procedure Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/procedures/definitions/cgc.py](angr/procedures/definitions/cgc.py)
- [angr/procedures/definitions/gnulib.py](angr/procedures/definitions/gnulib.py)
- [angr/procedures/definitions/libstdcpp.py](angr/procedures/definitions/libstdcpp.py)
- [angr/procedures/definitions/linux_kernel.py](angr/procedures/definitions/linux_kernel.py)
- [angr/procedures/definitions/linux_loader.py](angr/procedures/definitions/linux_loader.py)
- [angr/procedures/definitions/msvcr.py](angr/procedures/definitions/msvcr.py)
- [angr/procedures/definitions/parse_syscalls_from_local_system.py](angr/procedures/definitions/parse_syscalls_from_local_system.py)
- [angr/procedures/glibc/__libc_init.py](angr/procedures/glibc/__libc_init.py)
- [angr/procedures/glibc/__libc_start_main.py](angr/procedures/glibc/__libc_start_main.py)
- [angr/procedures/libc/atoi.py](angr/procedures/libc/atoi.py)
- [angr/procedures/libc/feof.py](angr/procedures/libc/feof.py)
- [angr/procedures/libc/fflush.py](angr/procedures/libc/fflush.py)
- [angr/procedures/libc/fgetc.py](angr/procedures/libc/fgetc.py)
- [angr/procedures/libc/fgets.py](angr/procedures/libc/fgets.py)
- [angr/procedures/libc/fprintf.py](angr/procedures/libc/fprintf.py)
- [angr/procedures/libc/fputc.py](angr/procedures/libc/fputc.py)
- [angr/procedures/libc/fputs.py](angr/procedures/libc/fputs.py)
- [angr/procedures/libc/fread.py](angr/procedures/libc/fread.py)
- [angr/procedures/libc/fscanf.py](angr/procedures/libc/fscanf.py)
- [angr/procedures/libc/fseek.py](angr/procedures/libc/fseek.py)
- [angr/procedures/libc/ftell.py](angr/procedures/libc/ftell.py)
- [angr/procedures/libc/fwrite.py](angr/procedures/libc/fwrite.py)
- [angr/procedures/libc/getchar.py](angr/procedures/libc/getchar.py)
- [angr/procedures/libc/memcmp.py](angr/procedures/libc/memcmp.py)
- [angr/procedures/libc/memcpy.py](angr/procedures/libc/memcpy.py)
- [angr/procedures/libc/memset.py](angr/procedures/libc/memset.py)
- [angr/procedures/libc/printf.py](angr/procedures/libc/printf.py)
- [angr/procedures/libc/puts.py](angr/procedures/libc/puts.py)
- [angr/procedures/libc/rand.py](angr/procedures/libc/rand.py)
- [angr/procedures/libc/scanf.py](angr/procedures/libc/scanf.py)
- [angr/procedures/libc/snprintf.py](angr/procedures/libc/snprintf.py)
- [angr/procedures/libc/sprintf.py](angr/procedures/libc/sprintf.py)
- [angr/procedures/libc/srand.py](angr/procedures/libc/srand.py)
- [angr/procedures/libc/sscanf.py](angr/procedures/libc/sscanf.py)
- [angr/procedures/libc/strcat.py](angr/procedures/libc/strcat.py)
- [angr/procedures/libc/strlen.py](angr/procedures/libc/strlen.py)
- [angr/procedures/libc/system.py](angr/procedures/libc/system.py)
- [angr/procedures/libc/vsnprintf.py](angr/procedures/libc/vsnprintf.py)
- [angr/procedures/libstdcpp/__init__.py](angr/procedures/libstdcpp/__init__.py)
- [angr/procedures/libstdcpp/std____throw_length_error.py](angr/procedures/libstdcpp/std____throw_length_error.py)
- [angr/procedures/libstdcpp/std____throw_logic_error.py](angr/procedures/libstdcpp/std____throw_logic_error.py)
- [angr/procedures/libstdcpp/std__terminate.py](angr/procedures/libstdcpp/std__terminate.py)
- [angr/procedures/linux_loader/sim_loader.py](angr/procedures/linux_loader/sim_loader.py)
- [angr/procedures/msvcr/__getmainargs.py](angr/procedures/msvcr/__getmainargs.py)
- [angr/procedures/msvcr/__init__.py](angr/procedures/msvcr/__init__.py)
- [angr/procedures/msvcr/_initterm.py](angr/procedures/msvcr/_initterm.py)
- [angr/procedures/msvcr/fmode.py](angr/procedures/msvcr/fmode.py)
- [angr/procedures/ntdll/exceptions.py](angr/procedures/ntdll/exceptions.py)
- [angr/procedures/posix/bind.py](angr/procedures/posix/bind.py)
- [angr/procedures/posix/fileno.py](angr/procedures/posix/fileno.py)
- [angr/procedures/posix/open.py](angr/procedures/posix/open.py)
- [angr/procedures/posix/pthread.py](angr/procedures/posix/pthread.py)
- [angr/procedures/posix/recv.py](angr/procedures/posix/recv.py)
- [angr/procedures/posix/send.py](angr/procedures/posix/send.py)
- [angr/procedures/posix/sim_time.py](angr/procedures/posix/sim_time.py)
- [angr/procedures/posix/syslog.py](angr/procedures/posix/syslog.py)
- [angr/procedures/stubs/caller.py](angr/procedures/stubs/caller.py)
- [angr/procedures/stubs/format_parser.py](angr/procedures/stubs/format_parser.py)
- [angr/procedures/uclibc/__uClibc_main.py](angr/procedures/uclibc/__uClibc_main.py)
- [angr/procedures/win32/EncodePointer.py](angr/procedures/win32/EncodePointer.py)
- [angr/procedures/win32/ExitProcess.py](angr/procedures/win32/ExitProcess.py)
- [angr/procedures/win32/GetModuleHandle.py](angr/procedures/win32/GetModuleHandle.py)
- [angr/procedures/win32/VirtualAlloc.py](angr/procedures/win32/VirtualAlloc.py)
- [angr/procedures/win32/VirtualProtect.py](angr/procedures/win32/VirtualProtect.py)
- [angr/procedures/win32/dynamic_loading.py](angr/procedures/win32/dynamic_loading.py)
- [angr/procedures/win32/system_paths.py](angr/procedures/win32/system_paths.py)
- [angr/procedures/win_user32/__init__.py](angr/procedures/win_user32/__init__.py)
- [angr/procedures/win_user32/chars.py](angr/procedures/win_user32/chars.py)
- [angr/procedures/win_user32/messagebox.py](angr/procedures/win_user32/messagebox.py)
- [angr/state_plugins/sim_action.py](angr/state_plugins/sim_action.py)
- [angr/state_plugins/sim_action_object.py](angr/state_plugins/sim_action_object.py)
- [angr/state_plugins/sim_event.py](angr/state_plugins/sim_event.py)
- [angr/state_plugins/trace_additions.py](angr/state_plugins/trace_additions.py)
- [angr/storage/memory_mixins/actions_mixin.py](angr/storage/memory_mixins/actions_mixin.py)
- [angr/storage/memory_mixins/clouseau_mixin.py](angr/storage/memory_mixins/clouseau_mixin.py)
- [angr/storage/memory_mixins/name_resolution_mixin.py](angr/storage/memory_mixins/name_resolution_mixin.py)
- [angr/storage/memory_mixins/regioned_memory/abstract_address_descriptor.py](angr/storage/memory_mixins/regioned_memory/abstract_address_descriptor.py)
- [angr/storage/memory_mixins/regioned_memory/static_find_mixin.py](angr/storage/memory_mixins/regioned_memory/static_find_mixin.py)
- [angr/storage/memory_mixins/simplification_mixin.py](angr/storage/memory_mixins/simplification_mixin.py)
- [angr/storage/memory_mixins/smart_find_mixin.py](angr/storage/memory_mixins/smart_find_mixin.py)
- [angr/storage/memory_mixins/unwrapper_mixin.py](angr/storage/memory_mixins/unwrapper_mixin.py)
- [docs/extending-angr/simprocedures.rst](docs/extending-angr/simprocedures.rst)
- [tests/analyses/reaching_definitions/test_rd_state.py](tests/analyses/reaching_definitions/test_rd_state.py)

</details>



Platform Procedure Libraries provide the semantic implementation for external functions (library calls and system calls) that a binary may invoke. Instead of executing the complex and often unavailable code of a shared library (like `libc.so`), angr uses **SimProcedures** to model the effects of these calls on the `SimState`.

## The Format String Parser

The format string parser is a critical stub used by the `printf` and `scanf` families of functions to handle variadic arguments and complex string formatting/parsing logic.

### Implementation and Data Flow
The core logic resides in `FormatString` [angr/procedures/stubs/format_parser.py:21-25](). It decomposes a format string into components (concrete bytes or `FormatSpecifier` objects).

*   **Printf-family (`replace`)**: Iterates through components. For specifiers like `%s`, it loads strings from memory [angr/procedures/stubs/format_parser.py:84-87](). For integers, it evaluates the symbolic value to a concrete integer to perform string formatting [angr/procedures/stubs/format_parser.py:91-93]().
*   **Scanf-family (`interpret`)**: Extracts data from a file descriptor or memory. It creates new symbolic variables (e.g., `scanf_...`) to represent the input [angr/procedures/stubs/format_parser.py:161-163]() and adds constraints to the state based on the format (e.g., ensuring a `%d` input contains digits) [angr/procedures/stubs/format_parser.py:132-135]().

### Format Parser Entity Map
This diagram maps the format string components to the classes and methods that process them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        FmtStr["Format String (e.g., '%d %s')"]
        Specifier["Format Specifier (e.g., %d)"]
    end

    subgraph "Code Entity Space"
        FormatParserClass["FormatParser (Base Class)"]
        FormatStringClass["FormatString [angr/procedures/stubs/format_parser.py:21]"]
        FormatSpec["FormatSpecifier"]
        ReplaceMethod["FormatString.replace() [angr/procedures/stubs/format_parser.py:61]"]
        InterpretMethod["FormatString.interpret() [angr/procedures/stubs/format_parser.py:117]"]
    end

    FmtStr --> FormatStringClass
    Specifier --> FormatSpec
    FormatStringClass --> ReplaceMethod
    FormatStringClass --> InterpretMethod
    FormatParserClass --> FormatStringClass
```
**Sources:** [angr/procedures/stubs/format_parser.py:21-163](), [angr/procedures/libc/snprintf.py:11-12]()

---

## Standard C Library (libc & glibc)

angr provides a comprehensive suite of SimProcedures for standard C functions, focusing on memory manipulation, string operations, and program lifecycle.

### Memory and String Operations
*   **`strlen`**: Uses `state.memory.find` to locate the null terminator [angr/procedures/libc/strlen.py:80-87](). It supports symbolic lengths and can double the search range if a null is not found within the initial `max_str_len` [angr/procedures/libc/strlen.py:91-104]().
*   **`fgets`**: Handles both concrete and symbolic file data. For symbolic data, it adds constraints ensuring that bytes before the end are not newlines [angr/procedures/libc/fgets.py:47-60]().
*   **`memcpy` / `memset`**: Model bulk memory updates, often interacting with `SimActionData` to record the memory effects [angr/state_plugins/sim_action.py:189-212]().

### glibc Initialization
The `__libc_start_main` procedure is essential for setting up the environment before `main()` executes.
*   **Table Initialization**: It initializes `ctype` tables (tolower, toupper, locale) by allocating memory via `malloc` and storing constant arrays [angr/procedures/glibc/__libc_start_main.py:19-120]().
*   **Errno**: Allocates a symbolic location for `errno` [angr/procedures/glibc/__libc_start_main.py:122-127]().
*   **Execution Flow**: It identifies the `main` function and any `initializers` (from `_init` or `INIT_ARRAY`), then uses `self.call` to execute them in sequence [angr/procedures/glibc/__libc_start_main.py:145-181]().

**Sources:** [angr/procedures/libc/strlen.py:15-113](), [angr/procedures/glibc/__libc_start_main.py:12-181](), [angr/procedures/libc/fgets.py:9-66]()

---

## POSIX and Linux Kernel

POSIX procedures model OS-level interactions such as filesystem I/O and threading.

### File and System Calls
The `linux_kernel` library definition maps syscall numbers to SimProcedures. It aliases common functions (e.g., `exit` to `exit_group`) and defines complex types for syscall arguments using `SimStruct` [angr/procedures/definitions/linux_kernel.py:22-138]().

### Pthreads
`pthread_create` simulates multi-threading by treating the new thread entry point as a branch in execution. It uses `self.call` to enter the `start_routine` and sets a callback to `terminate_thread` [angr/procedures/posix/pthread.py:7-17]().

```mermaid
sequenceDiagram
    participant P as pthread_create
    participant S as SimState
    participant R as start_routine
    
    P->>S: Setup Thread Stack
    P->>P: self.call(start_routine)
    Note over P, R: Creates successor state
    R->>P: return from routine
    P->>P: terminate_thread() [angr/procedures/posix/pthread.py:19]
    P->>S: self.exit(0)
```
**Sources:** [angr/procedures/definitions/linux_kernel.py:22-138](), [angr/procedures/posix/pthread.py:7-20]()

---

## Windows (Win32, MSVCR, ntdll)

Windows support involves modeling the PE loading process and the specific behaviors of the Microsoft Visual C++ Runtime.

### Dynamic Loading
*   **`LoadLibraryA`**: Invokes the CLE loader's `dynamic_load` to bring new DLLs into the project address space [angr/procedures/win32/dynamic_loading.py:9-17](). It then registers any SimProcedures associated with the newly loaded objects [angr/procedures/win32/dynamic_loading.py:23-24]().
*   **`GetProcAddress`**: Resolves symbols within a loaded PE object. It handles ordinals and name mangling (e.g., appending `@Z` or `@XZ`) [angr/procedures/win32/dynamic_loading.py:43-78]().

### MSVCR and ntdll
The `msvcr` library (Microsoft Visual C++ Runtime) inherits from the standard `libc` but overrides specific behaviors like `_exit` and `_initterm` [angr/procedures/definitions/msvcr.py:7-23](). It sets the default calling convention to `SimCCMicrosoftAMD64` [angr/procedures/definitions/msvcr.py:25]().

**Sources:** [angr/procedures/win32/dynamic_loading.py:9-93](), [angr/procedures/definitions/msvcr.py:7-26]()

---

## Other Platforms and Libraries

### Cyber Grand Challenge (CGC)
CGC procedures are defined in `angr/procedures/definitions/cgc.py` to support the DARPA CGC format, implementing the unique 7 syscalls (receive, transmit, fdwait, allocate, deallocate, random, terminate).

### libstdcpp
Models C++ standard library exceptions and logic errors, such as `std::__throw_logic_error` and `std::__throw_length_error` [angr/procedures/definitions/libstdcpp.py:1-10]().

### Memory Name Resolution
The `NameResolutionMixin` allows SimProcedures to access registers by string name (e.g., `"sp"`, `"flags"`) rather than raw offsets. It handles architecture-specific logic, such as translating x86 `eflags` or ARM `flags` into the underlying VEX condition registers [angr/storage/memory_mixins/name_resolution_mixin.py:13-50]().

**Sources:** [angr/procedures/definitions/cgc.py:1-5](), [angr/procedures/definitions/libstdcpp.py:1-10](), [angr/storage/memory_mixins/name_resolution_mixin.py:13-68]()

---

# Page: Java/JVM Procedure Support (Soot Engine)

# Java/JVM Procedure Support (Soot Engine)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/cfg/cfg_fast_soot.py](angr/analyses/cfg/cfg_fast_soot.py)
- [angr/analyses/loop_analysis.py](angr/analyses/loop_analysis.py)
- [angr/analyses/soot_class_hierarchy.py](angr/analyses/soot_class_hierarchy.py)
- [angr/engines/soot/engine.py](angr/engines/soot/engine.py)
- [angr/engines/soot/exceptions.py](angr/engines/soot/exceptions.py)
- [angr/engines/soot/expressions/__init__.py](angr/engines/soot/expressions/__init__.py)
- [angr/engines/soot/expressions/arrayref.py](angr/engines/soot/expressions/arrayref.py)
- [angr/engines/soot/expressions/binop.py](angr/engines/soot/expressions/binop.py)
- [angr/engines/soot/expressions/constants.py](angr/engines/soot/expressions/constants.py)
- [angr/engines/soot/expressions/instancefieldref.py](angr/engines/soot/expressions/instancefieldref.py)
- [angr/engines/soot/expressions/invoke.py](angr/engines/soot/expressions/invoke.py)
- [angr/engines/soot/expressions/length.py](angr/engines/soot/expressions/length.py)
- [angr/engines/soot/expressions/local.py](angr/engines/soot/expressions/local.py)
- [angr/engines/soot/expressions/new.py](angr/engines/soot/expressions/new.py)
- [angr/engines/soot/expressions/newArray.py](angr/engines/soot/expressions/newArray.py)
- [angr/engines/soot/expressions/paramref.py](angr/engines/soot/expressions/paramref.py)
- [angr/engines/soot/expressions/staticfieldref.py](angr/engines/soot/expressions/staticfieldref.py)
- [angr/engines/soot/method_dispatcher.py](angr/engines/soot/method_dispatcher.py)
- [angr/engines/soot/statements/assign.py](angr/engines/soot/statements/assign.py)
- [angr/engines/soot/statements/goto.py](angr/engines/soot/statements/goto.py)
- [angr/engines/soot/statements/if_.py](angr/engines/soot/statements/if_.py)
- [angr/engines/soot/values/__init__.py](angr/engines/soot/values/__init__.py)
- [angr/engines/soot/values/arrayref.py](angr/engines/soot/values/arrayref.py)
- [angr/engines/soot/values/constants.py](angr/engines/soot/values/constants.py)
- [angr/engines/soot/values/instancefieldref.py](angr/engines/soot/values/instancefieldref.py)
- [angr/engines/soot/values/staticfieldref.py](angr/engines/soot/values/staticfieldref.py)
- [angr/engines/soot/values/strref.py](angr/engines/soot/values/strref.py)
- [angr/engines/soot/values/thisref.py](angr/engines/soot/values/thisref.py)
- [angr/knowledge_plugins/functions/soot_function.py](angr/knowledge_plugins/functions/soot_function.py)
- [angr/procedures/java/unconstrained.py](angr/procedures/java/unconstrained.py)
- [angr/procedures/java_jni/__init__.py](angr/procedures/java_jni/__init__.py)
- [angr/procedures/java_jni/array_operations.py](angr/procedures/java_jni/array_operations.py)
- [angr/procedures/java_jni/class_and_interface_operations.py](angr/procedures/java_jni/class_and_interface_operations.py)
- [angr/procedures/java_jni/field_access.py](angr/procedures/java_jni/field_access.py)
- [angr/procedures/java_jni/global_and_local_refs.py](angr/procedures/java_jni/global_and_local_refs.py)
- [angr/procedures/java_jni/method_calls.py](angr/procedures/java_jni/method_calls.py)
- [angr/procedures/java_jni/object_operations.py](angr/procedures/java_jni/object_operations.py)
- [angr/procedures/java_util/__init__.py](angr/procedures/java_util/__init__.py)
- [angr/procedures/java_util/scanner_nextline.py](angr/procedures/java_util/scanner_nextline.py)
- [angr/simos/javavm.py](angr/simos/javavm.py)
- [angr/state_plugins/javavm_classloader.py](angr/state_plugins/javavm_classloader.py)
- [angr/state_plugins/jni_references.py](angr/state_plugins/jni_references.py)
- [angr/state_plugins/scratch.py](angr/state_plugins/scratch.py)
- [tests/knowledge_plugins/functions/test_function_manager.py](tests/knowledge_plugins/functions/test_function_manager.py)

</details>



The Java/JVM support in angr is built around the Soot execution engine, which lifts and executes JVM bytecode. Unlike native architectures that use VEX IR, Java analysis utilizes the Soot IR (Shimple). This subsystem includes a specialized SimOS (`SimJavaVM`), a dedicated CFG analysis (`CFGFastSoot`), and an extensive JNI (Java Native Interface) bridge for cross-domain execution between the JVM and native libraries.

## Soot Execution Engine

The Soot engine is implemented as a mixin that handles the execution of Soot blocks and statements. It operates on `SootAddressDescriptor` objects, which encapsulate the method, block index, and statement index.

### Key Components
- **SootMixin**: The primary engine component that processes successors for Java states [angr/engines/soot/engine.py:29-32]().
- **Statement Translation**: The engine iterates through statements in a Soot block, translating them via `translate_stmt` [angr/engines/soot/engine.py:141-148]().
- **Invoke Handling**: Handles method calls (Static, Virtual, Interface, Special). If a method is marked as `NATIVE`, the engine attempts to transition to the native SimOS [angr/engines/soot/engine.py:160-165]().

### Data Flow in Soot Engine
The engine manages state transitions by lifting Soot IR from the binary (usually a JAR or APK) via CLE.

| Entity | Role | Source |
| --- | --- | --- |
| `SootAddressDescriptor` | Represents a unique PC in Java (Method + Block + Stmt) | [archinfo/arch_soot.py]() |
| `translate_stmt` | Converts PySoot statements into executable SimSoot statements | [angr/engines/soot/statements/__init__.py]() |
| `translate_expr` | Converts PySoot expressions into SimSoot expressions | [angr/engines/soot/expressions/__init__.py:40-55]() |

Sources: [angr/engines/soot/engine.py:29-120](), [angr/engines/soot/expressions/__init__.py:40-55]()

## SimJavaVM: The Java SimOS

`SimJavaVM` manages the Java environment, including class loading and JNI support. It is responsible for initializing the state and bridging the gap when native libraries (e.g., `.so` or `.dll` files) are loaded alongside Java code.

### JNI Support Implementation
If JNI support is enabled, `SimJavaVM` performs the following:
1.  **Native Lib Identification**: Finds all loaded objects that are not `ArchSoot` [angr/simos/javavm.py:38-40]().
2.  **Native SimOS instantiation**: Creates a secondary SimOS (e.g., `SimLinux`) to handle native code execution [angr/simos/javavm.py:59-62]().
3.  **JNI Environment Setup**: Allocates memory for the `JNIEnv` pointer and the JNI function table [angr/simos/javavm.py:86-90]().
4.  **Function Hooking**: Each entry in the JNI function table is hooked with a `JNISimProcedure` [angr/simos/javavm.py:92-94]().

### Diagram: Java to Native Transition (JNI)
```mermaid
graph TD
    subgraph "Java Space (Soot Engine)"
        A["SootMixin.process_successors"] --> B{"Is Method NATIVE?"}
        B -- "Yes" --> C["SimJavaVM.get_addr_of_native_method"]
    end

    subgraph "Bridge"
        C --> D["Native Call-site Setup"]
        D --> E["state.ip = native_addr"]
    end

    subgraph "Native Space (VEX Engine)"
        E --> F["SuccessorsEngine (Native)"]
        F --> G["JNIEnv Function Table Call"]
        G --> H["JNISimProcedure (e.g., GetStringUTFChars)"]
    end

    H --> I["Return to Java via native_return_hook_addr"]
```
Sources: [angr/simos/javavm.py:29-97](), [angr/engines/soot/engine.py:160-170]()

## JNI Procedure Stubs

JNI procedures allow native code to interact with the JVM. These are implemented as `JNISimProcedure` subclasses.

- **Field Access**: `GetFieldID`, `GetStaticFieldID`, `GetObjectField`, etc. [angr/procedures/java_jni/field_access.py]().
- **Method Calls**: `CallObjectMethod`, `CallStaticVoidMethod`, etc. [angr/procedures/java_jni/method_calls.py]().
- **Array Operations**: `NewIntArray`, `GetIntArrayElements`, `ReleaseIntArrayElements` [angr/procedures/java_jni/array_operations.py]().
- **Global/Local Refs**: Manages the lifecycle of Java object references in native code [angr/procedures/java_jni/global_and_local_refs.py]().

`JNISimProcedure` provides helper methods like `_store_in_native_memory` and `_load_string_from_native_memory` to handle data marshaling between the JVM heap and native memory [angr/procedures/java_jni/__init__.py:49-144]().

Sources: [angr/procedures/java_jni/__init__.py:18-40](), [angr/simos/javavm.py:86-94]()

## CFGFastSoot and SootFunction

`CFGFastSoot` is a specialized version of `CFGFast` designed for the Shimple IR. It does not require lifting to VEX and instead uses PySoot to traverse the method blocks.

### CFG Construction
1.  **Entry Point**: Starts from the project entry method or searches for a `main` method in the JAR [angr/analyses/cfg/cfg_fast_soot.py:60-71]().
2.  **Job Management**: Inserts a `CFGJob` for every method found in the `main_object` classes [angr/analyses/cfg/cfg_fast_soot.py:94-101]().
3.  **Successor Resolution**: For each block, it identifies successors by inspecting `IfStmt`, `GotoStmt`, and `InvokeStmt` [angr/analyses/cfg/cfg_fast_soot.py:176-190]().

### SootFunction
A `SootFunction` (subclass of `Function`) represents a Java method. It uses the `transition_graph` to store the control flow of the method's Shimple blocks [angr/knowledge_plugins/functions/soot_function.py:12-25]().

Sources: [angr/analyses/cfg/cfg_fast_soot.py:33-103](), [angr/knowledge_plugins/functions/soot_function.py:12-45]()

## Java Memory and Values

Java memory in angr is managed through specialized `SimSootValue` types that interact with the state's memory plugin.

### Value Types
- **SimSootValue_ThisRef**: Represents an object instance on the heap. It manages field access via `get_field` and `set_field` [angr/engines/soot/values/thisref.py:15-37]().
- **SimSootValue_ArrayRef**: Represents an array access. It includes bounds checking logic [angr/engines/soot/values/arrayref.py:50-67]().
- **SimSootValue_StaticFieldRef**: Handles access to static class variables [angr/engines/soot/values/staticfieldref.py]().

### Diagram: Java Value Resolution
```mermaid
classDiagram
    class SimSootValue {
        +from_sootvalue(soot_value, state)
    }
    class SimSootValue_ThisRef {
        +heap_alloc_id
        +type
        +new_object(state, type)
    }
    class SimSootValue_ArrayRef {
        +base
        +index
        +check_array_bounds(idx, array, state)
    }
    class SimSootValue_Local {
        +name
        +type
    }

    SimSootValue <|-- SimSootValue_ThisRef
    SimSootValue <|-- SimSootValue_ArrayRef
    SimSootValue <|-- SimSootValue_Local
```
Sources: [angr/engines/soot/values/arrayref.py:50-123](), [angr/engines/soot/values/thisref.py:15-112]()

## Class Hierarchy Analysis (CHA)

The `SootClassHierarchy` analysis is used to resolve virtual calls and identify class relationships.
- **Method Resolution**: Used by the engine to determine the actual target of a `VirtualInvoke` or `InterfaceInvoke` based on the concrete type of the object [angr/engines/soot/method_dispatcher.py:9]().
- **Inheritance Tracking**: Maintains a graph of class extensions and interface implementations to support `instanceof` checks [angr/engines/soot/expressions/instanceOf.py]().

Sources: [angr/analyses/cfg/cfg_fast_soot.py:41](), [angr/engines/soot/method_dispatcher.py:9-15]()

---

# Page: Knowledge Base and Persistence

# Knowledge Base and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/decompiler/decompilation_cache.py](angr/analyses/decompiler/decompilation_cache.py)
- [angr/analyses/decompiler/structured_codegen/base.py](angr/analyses/decompiler/structured_codegen/base.py)
- [angr/analyses/decompiler/structured_codegen/dwarf_import.py](angr/analyses/decompiler/structured_codegen/dwarf_import.py)
- [angr/angrdb/models.py](angr/angrdb/models.py)
- [angr/angrdb/serializers/kb.py](angr/angrdb/serializers/kb.py)
- [angr/angrdb/serializers/structured_code.py](angr/angrdb/serializers/structured_code.py)
- [angr/knowledge_base.py](angr/knowledge_base.py)
- [angr/knowledge_plugins/__init__.py](angr/knowledge_plugins/__init__.py)
- [angr/knowledge_plugins/functions/__init__.py](angr/knowledge_plugins/functions/__init__.py)
- [angr/knowledge_plugins/structured_code.py](angr/knowledge_plugins/structured_code.py)
- [angr/knowledge_plugins/variables/__init__.py](angr/knowledge_plugins/variables/__init__.py)

</details>



The `KnowledgeBase` (KB) serves as the central repository for all artifacts discovered or generated during the analysis of a binary. It acts as a long-lived container that decouples analysis results from the `Project` or specific `SimState` instances. This system is highly modular, utilizing a plugin architecture to store everything from Control Flow Graphs (CFGs) and function definitions to decompilation caches and Rust-specific type information.

### KnowledgeBase Architecture

The `KnowledgeBase` class manages a collection of `KnowledgeBasePlugin` instances [angr/knowledge_base.py:33-50](). It provides a unified interface for analyses to "request" specific knowledge containers, ensuring that data is shared across different analysis passes without redundant computation.

#### Code Entity to Knowledge Mapping

The following diagram illustrates how high-level analysis concepts map to specific Python classes and storage plugins within the `KnowledgeBase`.

**Knowledge Entity Relationship**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Analysis Results"]
        B["Binary Functions"]
        C["Variables & Types"]
        D["Decompiled Code"]
    end

    subgraph "Code Entity Space"
        KB["KnowledgeBase (angr/knowledge_base.py)"]
        FM["FunctionManager (angr/knowledge_plugins/functions/)"]
        VM["VariableManager (angr/knowledge_plugins/variables/)"]
        SCM["StructuredCodeManager (angr/knowledge_plugins/structured_code.py)"]
        TS["TypesStore (angr/knowledge_plugins/types.py)"]
    end

    A --> KB
    B --> FM
    C --> VM
    C --> TS
    D --> SCM

    KB -- "contains" --> FM
    KB -- "contains" --> VM
    KB -- "contains" --> SCM
    KB -- "contains" --> TS
```
Sources: [angr/knowledge_base.py:33-50](), [angr/knowledge_plugins/__init__.py:3-21]()

---

## Knowledge Plugins

The `KnowledgeBase` is extended via `KnowledgeBasePlugin` subclasses. These plugins are lazily instantiated when accessed via the `KnowledgeBase` object [angr/knowledge_base.py:111-116](). 

Key built-in plugins include:
*   **FunctionManager**: Manages `Function` objects, boundaries, and the callgraph [angr/knowledge_plugins/functions/function_manager.py]().
*   **CFGManager**: Stores various CFG models (e.g., `CFGFast`, `CFGEmulated`) [angr/knowledge_plugins/cfg.py]().
*   **VariableManager**: Tracks stack, register, and memory variables for functions [angr/knowledge_plugins/variables/variable_manager.py]().
*   **StructuredCodeManager**: Caches decompilation results, mapped by `(function_address, flavor)` [angr/knowledge_plugins/structured_code.py:13-18]().
*   **DecompilationCache**: A specialized container within the structured code manager that holds `Clinic` graphs, type constraints, and codegen objects for a specific function [angr/analyses/decompiler/decompilation_cache.py:12-32]().

For a full list of available plugins and their internal structures, see [Knowledge Plugins](#8.1).

Sources: [angr/knowledge_base.py:144-151](), [angr/knowledge_plugins/__init__.py:23-44](), [angr/knowledge_plugins/structured_code.py:13-18]()

---

## AngrDB: Project Serialization

`AngrDB` provides the persistence layer for the `KnowledgeBase`. It uses SQLAlchemy to map knowledge plugins to a SQLite database, allowing users to save the entire state of a project—including recovered functions, CFGs, and decompilation—to a single `.adb` file.

### Serialization Pipeline

The serialization process is handled by a suite of specialized serializers that translate Python objects into database models or Protobuf blobs.

**Serialization Data Flow**
```mermaid
graph LR
    subgraph "Memory (KnowledgeBase)"
        KB["KnowledgeBase"]
        FUNCS["FunctionManager"]
        CFG["CFGModel"]
        CODE["StructuredCodeManager"]
    end

    subgraph "AngrDB Serializers"
        KBS["KnowledgeBaseSerializer"]
        FMS["FunctionManagerSerializer"]
        CMS["CFGModelSerializer"]
        SCS["StructuredCodeManagerSerializer"]
    end

    subgraph "Persistence (SQLite)"
        DB_KB["DbKnowledgeBase"]
        DB_FUNC["DbFunction (BLOB)"]
        DB_CFG["DbCFGModel (BLOB)"]
        DB_CODE["DbStructuredCode"]
    end

    KB --> KBS
    FUNCS --> FMS
    CFG --> CMS
    CODE --> SCS

    KBS --> DB_KB
    FMS --> DB_FUNC
    CMS --> DB_CFG
    SCS --> DB_CODE
```
Sources: [angr/angrdb/serializers/kb.py:13-43](), [angr/angrdb/serializers/structured_code.py:58-91](), [angr/angrdb/models.py:35-52]()

#### Persistence Features
*   **Database Models**: Defined in `angr/angrdb/models.py`, these include `DbKnowledgeBase`, `DbFunction`, `DbCFGModel`, and `DbStructuredCode` [angr/angrdb/models.py:35-131]().
*   **Protobuf Storage**: Complex structures like CFGs and Functions are often serialized into Protobuf messages before being stored as `BLOB` fields in the database [angr/angrdb/models.py:69,87]().
*   **Decompilation Persistence**: The `StructuredCodeManagerSerializer` specifically handles comments, constant formats, and errors encountered during decompilation [angr/angrdb/serializers/structured_code.py:81-106]().

For details on the database schema and the serialization of specific analysis results, see [AngrDB: Project Serialization](#8.2).

Sources: [angr/angrdb/serializers/kb.py:13-43](), [angr/angrdb/serializers/structured_code.py:58-106](), [angr/angrdb/models.py:35-131]()

---

# Page: Knowledge Plugins

# Knowledge Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/decompiler/decompilation_cache.py](angr/analyses/decompiler/decompilation_cache.py)
- [angr/analyses/decompiler/structured_codegen/base.py](angr/analyses/decompiler/structured_codegen/base.py)
- [angr/analyses/decompiler/structured_codegen/dwarf_import.py](angr/analyses/decompiler/structured_codegen/dwarf_import.py)
- [angr/analyses/deobfuscator/api_obf_peephole_optimizer.py](angr/analyses/deobfuscator/api_obf_peephole_optimizer.py)
- [angr/angrdb/models.py](angr/angrdb/models.py)
- [angr/angrdb/serializers/kb.py](angr/angrdb/serializers/kb.py)
- [angr/angrdb/serializers/structured_code.py](angr/angrdb/serializers/structured_code.py)
- [angr/knowledge_base.py](angr/knowledge_base.py)
- [angr/knowledge_plugins/__init__.py](angr/knowledge_plugins/__init__.py)
- [angr/knowledge_plugins/callsite_prototypes.py](angr/knowledge_plugins/callsite_prototypes.py)
- [angr/knowledge_plugins/comments.py](angr/knowledge_plugins/comments.py)
- [angr/knowledge_plugins/custom_strings.py](angr/knowledge_plugins/custom_strings.py)
- [angr/knowledge_plugins/data.py](angr/knowledge_plugins/data.py)
- [angr/knowledge_plugins/functions/__init__.py](angr/knowledge_plugins/functions/__init__.py)
- [angr/knowledge_plugins/indirect_jumps.py](angr/knowledge_plugins/indirect_jumps.py)
- [angr/knowledge_plugins/labels.py](angr/knowledge_plugins/labels.py)
- [angr/knowledge_plugins/plugin.py](angr/knowledge_plugins/plugin.py)
- [angr/knowledge_plugins/structured_code.py](angr/knowledge_plugins/structured_code.py)
- [angr/knowledge_plugins/types.py](angr/knowledge_plugins/types.py)
- [angr/knowledge_plugins/variables/__init__.py](angr/knowledge_plugins/variables/__init__.py)
- [angr/rust/analyses/__init__.py](angr/rust/analyses/__init__.py)
- [angr/rust/analyses/cleanup_function_identification.py](angr/rust/analyses/cleanup_function_identification.py)
- [angr/rust/analyses/flirt_sig_propagation.py](angr/rust/analyses/flirt_sig_propagation.py)
- [angr/rust/analyses/known_type_loader.py](angr/rust/analyses/known_type_loader.py)
- [angr/rust/analyses/struct_builder.py](angr/rust/analyses/struct_builder.py)
- [angr/rust/analyses/struct_memory_layout.py](angr/rust/analyses/struct_memory_layout.py)
- [angr/rust/knowledge_plugins/__init__.py](angr/rust/knowledge_plugins/__init__.py)
- [angr/rust/knowledge_plugins/known_structs.py](angr/rust/knowledge_plugins/known_structs.py)
- [angr/rust/knowledge_plugins/rust_calling_conventions.py](angr/rust/knowledge_plugins/rust_calling_conventions.py)
- [angr/rust/mixins/ssa_variable_mixin.py](angr/rust/mixins/ssa_variable_mixin.py)
- [angr/rust/optimization_passes/macro/format_macro_simplifier.py](angr/rust/optimization_passes/macro/format_macro_simplifier.py)
- [angr/rust/optimization_passes/outliners/vec_outliner.py](angr/rust/optimization_passes/outliners/vec_outliner.py)
- [tests/knowledge_plugins/test_labels.py](tests/knowledge_plugins/test_labels.py)

</details>



Knowledge Plugins are the primary mechanism for persisting analysis results within an angr `KnowledgeBase`. Each plugin is a subclass of `KnowledgeBasePlugin` and manages a specific domain of recovered information, such as function boundaries, control flow graphs, or inferred types. These plugins allow different stages of the decompiler and symbolic execution engines to share a consistent view of the binary's semantics [angr/knowledge_base.py:33-50]().

## Core Knowledge Plugins

The following plugins form the backbone of angr's standard analysis suite.

| Plugin Class | Accessor | Purpose |
| :--- | :--- | :--- |
| `FunctionManager` | `kb.functions` | Tracks function boundaries, names, and properties [angr/knowledge_plugins/__init__.py:3](). |
| `CFGManager` | `kb.cfgs` | Manages multiple CFG models (e.g., `CFGFast`, `CFGEmulated`) [angr/knowledge_plugins/cfg.py:10](). |
| `VariableManager` | `kb.variables` | Stores recovered stack, register, and memory variables [angr/knowledge_plugins/__init__.py:4](). |
| `TypesStore` | `kb.types` | A repository for C-style and Rust-style type definitions [angr/knowledge_plugins/types.py:17](). |
| `LabelsPlugin` | `kb.labels` | Maps addresses to symbolic names (symbols, PLT entries, entry points) [angr/knowledge_plugins/labels.py:8-40](). |
| `CommentsPlugin` | `kb.comments` | Stores user-defined or analysis-generated strings for specific addresses [angr/knowledge_plugins/comments.py:6](). |
| `XRefManager` | `kb.xrefs` | Tracks cross-references between code and data [angr/knowledge_plugins/xrefs.py:11](). |
| `PatchManager` | `kb.patches` | Manages binary patches applied during analysis [angr/knowledge_plugins/patches.py:13](). |
| `IndirectJumps` | `kb.indirect_jumps` | Tracks resolved and unresolved indirect jump targets [angr/knowledge_plugins/indirect_jumps.py:8](). |

### LabelsPlugin Implementation
The `Labels` plugin automatically populates itself upon initialization by scanning the `Project.loader` for symbols and PLT entries [angr/knowledge_plugins/labels.py:15-34](). It maintains a bidirectional mapping between addresses and strings.

**Key Methods:**
* `get(addr)`: Returns the label for an address [angr/knowledge_plugins/labels.py:71-76]().
* `lookup(name)`: Returns the address for a given label string [angr/knowledge_plugins/labels.py:78-83]().
* `get_unique_label(label)`: Generates a non-colliding name by appending suffixes (e.g., `_1`) [angr/knowledge_plugins/labels.py:90-108]().

Sources: [angr/knowledge_plugins/labels.py:8-110](), [angr/knowledge_base.py:33-51]()

## Decompiler & Structuring Plugins

These plugins are specifically used by the decompiler pipeline to cache intermediate representations and final output.

### DecompilationCache
This class is not a `KnowledgeBasePlugin` itself but is heavily utilized by `StructuredCodeManager`. It caches key data structures required to refine decompilation without re-running the entire pipeline [angr/analyses/decompiler/decompilation_cache.py:12-15]().

**Cached Entities:**
* `clinic`: The `Clinic` analysis object (AIL IR) [angr/analyses/decompiler/decompilation_cache.py:44]().
* `codegen`: The `BaseStructuredCodeGenerator` result [angr/analyses/decompiler/decompilation_cache.py:43]().
* `type_constraints`: Constraints recovered by the `Typehoon` system [angr/analyses/decompiler/decompilation_cache.py:37]().
* `local_types`: Accessor for variable types stored in the `variable_kb` [angr/analyses/decompiler/decompilation_cache.py:51-54]().

### StructuredCodeManager
Accessed via `kb.decompilations`, this plugin manages the mapping between function addresses and their corresponding `DecompilationCache` [angr/knowledge_plugins/structured_code.py:16](). It is responsible for serializing structured code to the `AngrDB` format [angr/angrdb/serializers/structured_code.py:1-20]().

Sources: [angr/analyses/decompiler/decompilation_cache.py:12-55](), [angr/knowledge_plugins/__init__.py:16]()

## Rust-Specific Knowledge Plugins

Oxidizer introduces specialized plugins to handle the complexities of Rust's type system and ABI.

### KnownStructs
This plugin stores `RustSimStruct` definitions recovered from the `TypeDBLoader` or inferred via `StructBuilder` [angr/rust/knowledge_plugins/known_structs.py:55-59]().

**Struct Matching:**
It includes a `StructMatcher` that identifies standard library types (like `core::fmt::Arguments`) by checking field offsets and types against known patterns [angr/rust/knowledge_plugins/known_structs.py:10-45]().

### ClinicFactory
Used to manage and retrieve `Clinic` instances for functions during inter-procedural analysis. It ensures that analyses like `FormatMacroSimplifier` can access the AIL IR of callees to resolve complex arguments [angr/rust/optimization_passes/macro/format_macro_simplifier.py:151-152]().

### RustCallingConventions
Stores recovered calling convention models (`RustCallingConventionModel`) for Rust functions. It tracks return buffer locations and argument mappings that deviate from standard C ABIs [angr/rust/knowledge_plugins/rust_calling_conventions.py:3]().

### TypeHints
Allows the analysis to store and retrieve type hints for variables, particularly useful for resolving enums and fat pointers where the binary representation is ambiguous [angr/rust/knowledge_plugins/type_hints.py:2]().

Sources: [angr/rust/knowledge_plugins/known_structs.py:1-78](), [angr/rust/knowledge_plugins/__init__.py:1-7](), [angr/rust/optimization_passes/macro/format_macro_simplifier.py:18-36]()

## Data Flow: Knowledge Recovery

The following diagram illustrates how Knowledge Plugins bridge the gap between raw binary data and high-level Code Entities.

### Natural Language to Code Entity Space: Symbol Mapping
Title: "Symbolic Name Resolution Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["'Where is the entry point?'"]
        SymbolName["'_start'"]
    end

    subgraph "Code Entity Space"
        CLE_Obj["cle.loader.Symbol"]
        KB_Labels["angr.knowledge_plugins.Labels"]
        Addr["0x401000 (rebased_addr)"]
    end

    UserQuery --> SymbolName
    SymbolName -- "lookup(name)" --> KB_Labels
    CLE_Obj -- "v.name / v.rebased_addr" --> KB_Labels
    KB_Labels -- "self._labels[addr]" --> Addr
```
Sources: [angr/knowledge_plugins/labels.py:15-34](), [angr/knowledge_plugins/labels.py:78-83]()

### Code Entity Space: Rust Type Recovery
Title: "Rust Struct Recovery Data Flow"
```mermaid
graph TD
    subgraph "Analyses"
        TDL["TypeDBLoader"]
        SML["StructMemoryLayoutAnalysis"]
        FMI["FormatWrapperIdentification"]
    end

    subgraph "Knowledge Plugins"
        KS["KnownStructs"]
        FW["FormatWrappers"]
        TS["TypesStore"]
    end

    subgraph "Code Entities"
        RSS["RustSimStruct"]
        RST["RustSimType"]
    end

    TDL -- "Registers types" --> KS
    SML -- "Refines field order" --> RSS
    RSS -- "Stored in" --> KS
    FMI -- "Populates" --> FW
    KS -- "Provides type for" --> TS
    TS -- "Used by" --> RST
```
Sources: [angr/rust/analyses/known_type_loader.py:95-96](), [angr/rust/knowledge_plugins/known_structs.py:55-77](), [angr/rust/optimization_passes/macro/format_macro_simplifier.py:71-85]()

## Plugin Registration and Access

KnowledgeBase uses a dynamic registration system. Plugins are registered using `KnowledgeBasePlugin.register_default(name, cls)` [angr/rust/knowledge_plugins/known_structs.py:77]().

**Access Pattern:**
Plugins can be accessed via attribute lookup on the `KnowledgeBase` object. If a plugin is not yet instantiated, the `KnowledgeBase` will create it using the registered default [angr/knowledge_base.py:111-116]().

```python
# Accessing the FunctionManager
func_manager = project.kb.functions 

# Accessing a Rust-specific plugin
known_structs = project.kb.known_structs
```

For type-safe access, the `get_knowledge` and `request_knowledge` methods are preferred:
* `get_knowledge(cls)`: Returns an existing instance or `None` [angr/knowledge_base.py:128-142]().
* `request_knowledge(cls)`: Returns an existing instance or creates a new one [angr/knowledge_base.py:144-150]().

Sources: [angr/knowledge_base.py:95-151](), [angr/knowledge_plugins/plugin.py:12]()

---

# Page: AngrDB: Project Serialization

# AngrDB: Project Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/decompiler/decompilation_cache.py](angr/analyses/decompiler/decompilation_cache.py)
- [angr/analyses/decompiler/structured_codegen/base.py](angr/analyses/decompiler/structured_codegen/base.py)
- [angr/analyses/decompiler/structured_codegen/dummy.py](angr/analyses/decompiler/structured_codegen/dummy.py)
- [angr/analyses/decompiler/structured_codegen/dwarf_import.py](angr/analyses/decompiler/structured_codegen/dwarf_import.py)
- [angr/angrdb/db.py](angr/angrdb/db.py)
- [angr/angrdb/models.py](angr/angrdb/models.py)
- [angr/angrdb/serializers/cfg_model.py](angr/angrdb/serializers/cfg_model.py)
- [angr/angrdb/serializers/funcs.py](angr/angrdb/serializers/funcs.py)
- [angr/angrdb/serializers/kb.py](angr/angrdb/serializers/kb.py)
- [angr/angrdb/serializers/loader.py](angr/angrdb/serializers/loader.py)
- [angr/angrdb/serializers/structured_code.py](angr/angrdb/serializers/structured_code.py)
- [angr/knowledge_base.py](angr/knowledge_base.py)
- [angr/knowledge_plugins/__init__.py](angr/knowledge_plugins/__init__.py)
- [angr/knowledge_plugins/functions/__init__.py](angr/knowledge_plugins/functions/__init__.py)
- [angr/knowledge_plugins/functions/function_parser.py](angr/knowledge_plugins/functions/function_parser.py)
- [angr/knowledge_plugins/structured_code.py](angr/knowledge_plugins/structured_code.py)
- [angr/knowledge_plugins/variables/__init__.py](angr/knowledge_plugins/variables/__init__.py)
- [angr/protos/__init__.py](angr/protos/__init__.py)
- [angr/protos/function.proto](angr/protos/function.proto)
- [angr/protos/function_pb2.py](angr/protos/function_pb2.py)
- [angr/protos/primitives.proto](angr/protos/primitives.proto)
- [angr/protos/primitives_pb2.py](angr/protos/primitives_pb2.py)
- [angr/protos/variables.proto](angr/protos/variables.proto)
- [angr/protos/variables_pb2.py](angr/protos/variables_pb2.py)
- [angr/protos/xrefs_pb2.py](angr/protos/xrefs_pb2.py)
- [angr/utils/enums_conv.py](angr/utils/enums_conv.py)
- [tests/serialization/test_db.py](tests/serialization/test_db.py)

</details>



AngrDB provides a robust serialization framework for `angr.Project` instances, allowing analysts to save and resume complex analysis states. It utilizes a SQLAlchemy-backed SQLite database to store project metadata, loader configurations, and `KnowledgeBase` plugins, including CFGs and decompilation results. Serialization is performed through a pipeline of specialized serializers that translate Python objects into Protobuf messages or JSON blobs for database storage.

### Core Architecture and Data Flow

The `AngrDB` class [angr/angrdb/db.py:22-33]() manages the lifecycle of the serialization process. It coordinates multiple sub-serializers to decompose a project into its constituent parts: the loader state, knowledge base plugins, and binary-specific metadata.

#### Serialization Pipeline
1.  **Loader State**: `LoaderSerializer` captures the binary's loading configuration, including memory maps and backend information [angr/angrdb/serializers/loader.py]().
2.  **Knowledge Base**: `KnowledgeBaseSerializer` iterates through registered plugins (e.g., `Functions`, `CFG`, `Comments`) [angr/angrdb/serializers/kb.py]().
3.  **Function Data**: `FunctionManagerSerializer` uses `FunctionParser` to convert `Function` objects into `function.proto` messages [angr/angrdb/serializers/funcs.py:12-36]().
4.  **CFG Models**: `CFGModelSerializer` handles the serialization of control flow nodes and edges into `cfg.proto` [angr/angrdb/serializers/cfg_model.py]().
5.  **Decompilation**: `StructuredCodeSerializer` saves the output of the decompiler and associated metadata [angr/angrdb/serializers/structured_code.py]().

#### Data Flow Diagram: Project to AngrDB
The following diagram illustrates how a `Project` is decomposed and stored in the `AngrDB` SQLite backend.

```mermaid
graph TD
    subgraph "Python Project Space"
        P["angr.Project"]
        L["CLE Loader"]
        KB["KnowledgeBase"]
        FUNC["FunctionManager"]
        CFGM["CFGModel"]
    end

    subgraph "AngrDB Serializer Pipeline"
        LS["LoaderSerializer"]
        KBS["KnowledgeBaseSerializer"]
        FMS["FunctionManagerSerializer"]
        CMS["CFGModelSerializer"]
    end

    subgraph "Storage Space (SQLite + Protobuf)"
        DB[("angr_db.adb")]
        T_INFO["DbInformation (JSON)"]
        T_KB["DbKnowledgeBase"]
        T_FUNC["DbFunction (Protobuf)"]
        T_CFG["DbCFGModel (Protobuf)"]
    end

    P --> L & KB
    KB --> FUNC & CFGM
    
    L --> LS --> T_INFO
    KB --> KBS --> T_KB
    FUNC --> FMS --> T_FUNC
    CFGM --> CMS --> T_CFG
```
Sources: [angr/angrdb/db.py:160-202](), [angr/angrdb/serializers/funcs.py:12-36](), [angr/angrdb/serializers/kb.py:1-20]()

---

### Function and CFG Serialization

Function serialization is handled by `FunctionParser` [angr/knowledge_plugins/functions/function_parser.py:43-46](), which maps the complex `Function` object to the `Function` Protobuf message defined in `function.proto` [angr/protos/function.proto:8-38]().

#### Protobuf Mapping
The system uses Google Protobuf for efficient storage of graph-heavy data structures. Key attributes serialized include:
*   **Addresses**: Entry point (`ea`), blocks, and endpoints [angr/knowledge_plugins/functions/function_parser.py:57-100]().
*   **Attributes**: `is_plt`, `is_syscall`, `is_simprocedure`, and `returning` status [angr/knowledge_plugins/functions/function_parser.py:61-65]().
*   **Graphs**: The `transition_graph` is converted into a `BlockGraph` message containing `Edge` primitives [angr/knowledge_plugins/functions/function_parser.py:123-157]().
*   **Typing**: `CallingConvention` and `SimType` prototypes are serialized as JSON or typerefs [angr/knowledge_plugins/functions/function_parser.py:69-79]().

#### Code Entity Mapping: Function Parser
This diagram bridges the gap between the `Function` class and the underlying `function_pb2` primitives.

```mermaid
graph LR
    subgraph "Function Object (Python)"
        F_ADDR["addr"]
        F_NAME["name"]
        F_GRAPH["transition_graph"]
        F_PROTO["prototype"]
        F_CC["calling_convention"]
    end

    subgraph "function_parser.py Implementation"
        SERIALIZE["FunctionParser.serialize()"]
        PARSE["FunctionParser.parse_from_cmsg()"]
    end

    subgraph "Protobuf Message (function_pb2)"
        PB_EA["ea"]
        PB_NAME["name"]
        PB_GRAPH["graph (BlockGraph)"]
        PB_PROTO["prototype (bytes)"]
        PB_CC["calling_convention (bytes)"]
    end

    F_ADDR --> SERIALIZE --> PB_EA
    F_NAME --> SERIALIZE --> PB_NAME
    F_GRAPH --> SERIALIZE --> PB_GRAPH
    F_PROTO --> SERIALIZE --> PB_PROTO
    F_CC --> SERIALIZE --> PB_CC

    PB_EA --> PARSE --> F_ADDR
```
Sources: [angr/knowledge_plugins/functions/function_parser.py:48-162](), [angr/protos/function_pb2.py:27-38]()

---

### Database Models and Schema

AngrDB uses SQLAlchemy to define its relational schema [angr/angrdb/models.py](). The primary tables include:

| Table Name | Description |
| :--- | :--- |
| `DbInformation` | Stores global project metadata like `version`, `saved_at`, and Rust-specific flags [angr/angrdb/db.py:109-115](). |
| `DbKnowledgeBase` | Represents a named `KnowledgeBase` instance [angr/angrdb/serializers/kb.py](). |
| `DbFunction` | Stores Protobuf-serialized function data indexed by address [angr/angrdb/serializers/funcs.py:31-36](). |
| `DbCFGModel` | Stores Protobuf-serialized control flow models [angr/angrdb/serializers/cfg_model.py](). |
| `DbStructuredCode` | Stores decompilation results for specific functions [angr/angrdb/serializers/structured_code.py](). |

Sources: [angr/angrdb/db.py:28-32](), [angr/angrdb/serializers/funcs.py:27-36]()

---

### Saving and Loading Projects

The serialization process is invoked via `AngrDB.dump()` and restored via `AngrDB.load()`.

#### Saving Process
When `dump(db_path)` is called, the system:
1.  Creates a SQLite database at the target path [angr/angrdb/db.py:163-165]().
2.  Serializes the `CLE` loader configuration [angr/angrdb/db.py:167]().
3.  Iterates through all `KnowledgeBase` plugins, invoking their respective serializers [angr/angrdb/db.py:173-174]().
4.  Captures unresolvable target hook addresses (e.g., `UnresolvableCallTarget`) to ensure CFG reproducibility across different environments [angr/angrdb/db.py:184-199]().

#### Loading Process
When `load(db_path)` is called:
1.  The database version is checked for compatibility [angr/angrdb/db.py:145-154]().
2.  A new `Project` is instantiated using the stored loader metadata [angr/angrdb/db.py:221-230]().
3.  Knowledge bases are reconstructed, and functions are marked as "dirty" to ensure they are properly managed by the `SpillingFunctionDict` [angr/angrdb/serializers/funcs.py:53-56]().
4.  Callgraphs are rebuilt from the restored function transition graphs [angr/angrdb/serializers/funcs.py:58]().

#### Handling Decompilation State
The `DecompilationCache` [angr/analyses/decompiler/decompilation_cache.py:12-32]() is crucial for persistence. It stores `Clinic` objects, `type_constraints`, and `codegen` results. The `StructuredCodeSerializer` ensures that when a project is reloaded, the analyst can see the previous pseudocode without re-running the entire decompiler pipeline.

Sources: [angr/angrdb/db.py:160-202](), [angr/angrdb/db.py:204-210](), [angr/angrdb/serializers/funcs.py:48-60](), [angr/analyses/decompiler/decompilation_cache.py:12-49]()

---

# Page: Native Extensions and Build Infrastructure

# Native Extensions and Build Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/nightly-ci.yml](.github/workflows/nightly-ci.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [angr/analyses/fcp/fcp.py](angr/analyses/fcp/fcp.py)
- [angr/rustylib/__init__.pyi](angr/rustylib/__init__.pyi)
- [angr/rustylib/fuzzer.pyi](angr/rustylib/fuzzer.pyi)
- [native/angr/Cargo.toml](native/angr/Cargo.toml)
- [native/angr/src/fuzzer.rs](native/angr/src/fuzzer.rs)
- [native/angr/src/fuzzer/corpus.rs](native/angr/src/fuzzer/corpus.rs)
- [native/angr/src/fuzzer/executor.rs](native/angr/src/fuzzer/executor.rs)
- [native/angr/src/fuzzer/monitor.rs](native/angr/src/fuzzer/monitor.rs)
- [native/angr/src/lib.rs](native/angr/src/lib.rs)
- [native/angr/src/segmentlist.rs](native/angr/src/segmentlist.rs)
- [native/unicornlib/log.c](native/unicornlib/log.c)
- [native/unicornlib/log.h](native/unicornlib/log.h)
- [rust-toolchain.toml](rust-toolchain.toml)
- [tests/test_fuzzer.py](tests/test_fuzzer.py)

</details>



Oxidizer extends the core angr framework with high-performance native components written in Rust and C. These extensions provide critical functionality for Rust binary analysis, such as fast segment management for CFG recovery, concrete emulation backends, and feedback-driven fuzzing. The project also employs a robust CI/CD infrastructure to ensure cross-platform compatibility and maintain high code quality across its hybrid codebase.

## Native Extensions Overview

The native components are integrated into the Python environment via two primary libraries: `rustylib` and `unicornlib`. These libraries allow angr to offload computationally expensive tasks to compiled code while maintaining the flexibility of a Python-driven analysis pipeline.

### rustylib: Rust Native Extension
`rustylib` is a PyO3-based extension that bridges the Rust ecosystem with angr. It provides high-performance data structures and integrates advanced binary analysis tools like the Icicle emulator and LibAFL.

*   **SegmentList**: Optimized management of memory segments used during `CFGFast` analysis [native/angr/src/segmentlist.rs:1-10]().
*   **Icicle Integration**: Provides a concrete emulation backend through the `UberIcicleEngine` [native/angr/src/fuzzer/executor.rs:67-70]().
*   **LibAFL Fuzzer**: Implements a feedback-driven fuzzer used for analysis tasks like Function Call Path (FCP) discovery [native/angr/src/fuzzer.rs:50-56]().

For details, see [rustylib: Rust Native Extension](#9.1).

### unicornlib: Unicorn Engine Integration
`unicornlib` provides the bridge to the Unicorn Engine for concrete acceleration of symbolic states. It includes a native C library (`libsimunicorn`) that handles memory mapping, taint tracking, and execution hooks.

*   **SimEngineUnicorn**: The Python-side engine that manages state transitions in Unicorn [native/unicornlib/log.h:1-5]().
*   **Memory Hooks**: Native hooks for tracking memory access and implementing the "cooldown" system for symbolic variables.

For details, see [unicornlib: Unicorn Engine Integration](#9.2).

## Build and CI/CD Infrastructure

Oxidizer uses a modern build stack centered around `uv` for Python dependency management and `cargo` for Rust components. The CI/CD pipeline ensures that both the Python and native codebases are tested across Linux, macOS, and Windows.

### System Architecture Bridge

The following diagram illustrates how the build infrastructure and native extensions interact with the core Python framework.

**Native and Build Integration Map**
```mermaid
graph TD
    subgraph "Python Space (angr)"
        A["angr.Project"] --> B["angr.engines.icicle.UberIcicleEngine"]
        A --> C["angr.engines.unicorn.SimEngineUnicorn"]
        D["angr.analyses.fcp.FCPAnalysis"] --> E["angr.rustylib.fuzzer.Fuzzer"]
    end

    subgraph "Native Extension Space (rustylib)"
        E -- "PyO3" --> F["native/angr/src/fuzzer.rs: Fuzzer"]
        F --> G["libafl::StdFuzzer"]
        F --> H["native/angr/src/fuzzer/executor.rs: PyExecutorInner"]
        H -- "Concrete Exec" --> I["icicle_vm::Vm"]
    end

    subgraph "Build & CI Space"
        J[".github/workflows/ci.yml"] --> K["uv sync"]
        J --> L["cargo test"]
        M[".github/workflows/coverage.yml"] --> N["llvm-cov"]
    end

    B -- "Wraps" --> I
    K -- "Builds" --> F
```
Sources: [.github/workflows/ci.yml:31-32](), [native/angr/src/fuzzer.rs:50-56](), [native/angr/src/fuzzer/executor.rs:67-74](), [native/angr/Cargo.toml:6-18]()

### Build Toolchain
The project enforces specific toolchain versions to ensure reproducibility:
*   **Rust**: Pinned via `rust-toolchain.toml` to version 1.88 [rust-toolchain.toml:1-3]().
*   **Python**: Managed by `uv`, typically targeting Python 3.10 in CI environments [.github/workflows/ci.yml:55-57]().
*   **Dependencies**: Cargo handles Rust crates (including `libafl` and `pyo3`) [native/angr/Cargo.toml:10-22](), while `uv` manages Python requirements and development groups [.github/workflows/coverage.yml:37-38]().

### CI/CD Workflows
The GitHub Actions suite covers several critical areas:
1.  **Standard CI**: Runs installation smoke tests on Windows and macOS, and full Rust lints (`clippy`, `fmt`) and tests on Linux [.github/workflows/ci.yml:19-58]().
2.  **Coverage**: Generates combined coverage reports for both Python (via `pytest-cov`) and Rust (via `llvm-cov`) [.github/workflows/coverage.yml:151-156]().
3.  **Nightly CI**: Performs extended test runs across multiple runners to catch regressions in long-running analyses [.github/workflows/nightly-ci.yml:17-30]().

**CI Execution Flow**
```mermaid
sequenceDiagram
    participant GH as GitHub Actions
    participant UV as uv (Python)
    participant CG as Cargo (Rust)
    participant PT as Pytest

    GH->>UV: uv sync --all-groups
    UV->>CG: Build rustylib (native/angr)
    CG-->>UV: rustylib.so / .pyd
    GH->>PT: Run tests/test_fuzzer.py
    PT->>UV: import angr.rustylib.fuzzer
    UV->>PT: Fuzzer Class
    PT->>GH: JUnit & Coverage Results
```
Sources: [.github/workflows/coverage.yml:73-81](), [tests/test_fuzzer.py:6-34](), [native/angr/src/fuzzer.rs:185-192]()

For details, see [CI/CD, Testing, and Corpus Tests](#9.3).

## Native and Python Interaction Summary

| Component | Language | Implementation File | Python Exposure |
| :--- | :--- | :--- | :--- |
| **Fuzzer** | Rust | [native/angr/src/fuzzer.rs:51]() | `angr.rustylib.fuzzer.Fuzzer` |
| **SegmentList** | Rust | [native/angr/src/segmentlist.rs:1]() | `angr.rustylib.SegmentList` |
| **Corpus** | Rust | [native/angr/src/fuzzer/corpus.rs:51]() | `angr.rustylib.fuzzer.InMemoryCorpus` |
| **Logging** | C | [native/unicornlib/log.c:1]() | Internal to `unicornlib` |

Sources: [native/angr/src/fuzzer.rs:185-192](), [native/angr/src/fuzzer/corpus.rs:49-53](), [native/angr/src/lib.rs:1-10]()

---

# Page: rustylib: Rust Native Extension

# rustylib: Rust Native Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [angr/analyses/fcp/fcp.py](angr/analyses/fcp/fcp.py)
- [angr/emulator.py](angr/emulator.py)
- [angr/engines/icicle.py](angr/engines/icicle.py)
- [angr/rustylib/__init__.pyi](angr/rustylib/__init__.pyi)
- [angr/rustylib/fuzzer.pyi](angr/rustylib/fuzzer.pyi)
- [angr/rustylib/icicle.pyi](angr/rustylib/icicle.pyi)
- [native/angr/Cargo.toml](native/angr/Cargo.toml)
- [native/angr/src/fuzzer.rs](native/angr/src/fuzzer.rs)
- [native/angr/src/fuzzer/corpus.rs](native/angr/src/fuzzer/corpus.rs)
- [native/angr/src/fuzzer/executor.rs](native/angr/src/fuzzer/executor.rs)
- [native/angr/src/fuzzer/monitor.rs](native/angr/src/fuzzer/monitor.rs)
- [native/angr/src/icicle.rs](native/angr/src/icicle.rs)
- [native/angr/src/lib.rs](native/angr/src/lib.rs)
- [tests/sim/test_emulator.py](tests/sim/test_emulator.py)
- [tests/sim/test_icicle.py](tests/sim/test_icicle.py)
- [tests/test_fuzzer.py](tests/test_fuzzer.py)

</details>



The `rustylib` component is a native Rust extension for `angr`, built using the **PyO3** framework `[native/angr/Cargo.toml:18]()`. It serves as a high-performance bridge for computationally intensive tasks, including concrete emulation via the **Icicle** engine, coverage-guided fuzzing using **LibAFL**, and optimized data structures like `SegmentList` for static analysis `[native/angr/src/lib.rs]()`.

## Architecture and Python Integration

`rustylib` is compiled as a `cdylib` `[native/angr/Cargo.toml:8]()` and exposed to Python as `angr.rustylib`. The extension encapsulates several submodules:
*   **`icicle`**: Bindings to the Icicle emulator `[native/angr/src/icicle.rs:3-4]()`.
*   **`fuzzer`**: A LibAFL-based fuzzer integrated with angr's state model `[native/angr/src/fuzzer.rs:50-56]()`.
*   **`segment_list`**: High-performance interval tracking for `CFGFast`.

### Data Flow: Python to Rust

The following diagram illustrates how Python entities are translated into Rust entities within the `rustylib` boundary.

**Bridge: Python to Rust Code Entities**

```mermaid
graph TD
    subgraph Python_Space ["Python Space (angr)"]
        A["IcicleEngine (angr.engines.icicle)"]
        B["SimState (angr.sim_state)"]
        C["Fuzzer (angr.rustylib.fuzzer)"]
        D["Emulator (angr.emulator)"]
    end

    subgraph Rust_Space ["Rust Space (rustylib)"]
        E["Icicle (native/angr/src/icicle.rs)"]
        F["PyExecutorInner (native/angr/src/fuzzer/executor.rs)"]
        G["Fuzzer Struct (native/angr/src/fuzzer.rs)"]
        H["VmExit Enum (native/angr/src/icicle.rs)"]
    end

    A -- "Instantiates" --> E
    B -- "Transferred via mem_write/reg_write" --> E
    C -- "Wraps" --> G
    G -- "Uses" --> F
    F -- "Calls back to" --> D
    E -- "Returns" --> H
```
**Sources:** `[angr/engines/icicle.py:137-175]()`, `[native/angr/src/icicle.rs:43-66]()`, `[native/angr/src/fuzzer.rs:51-56]()`, `[native/angr/src/fuzzer/executor.rs:44-51]()`.

---

## Icicle Concrete Emulator Backend

The `Icicle` module provides an interface to the **Icicle VM**, a high-performance emulator that uses JIT compilation for various architectures (x86, ARM, MIPS, etc.) `[native/angr/src/icicle.rs:3-7]()`.

### Implementation Details
*   **Architecture Mapping**: `IcicleEngine` maps angr architectures to Icicle-specific strings (e.g., `ArchARMCortexM` to `armv7m`) `[angr/engines/icicle.py:69-79]()`.
*   **State Translation**: Before execution, the engine synchronizes registers and memory. It iterates through `state.arch.register_list` to write values to the VM `[angr/engines/icicle.py:143-153]()` and maps memory pages based on `state.memory.permissions` `[angr/engines/icicle.py:169-178]()`.
*   **Execution Control**: The `run()` method executes the VM until a `VmExit` occurs, such as `InstructionLimit`, `Breakpoint`, or `Halt` `[native/angr/src/icicle.rs:45-66]()`.

### Key Components

| Class/Enum | Location | Purpose |
| :--- | :--- | :--- |
| `Icicle` | `[native/angr/src/icicle.rs]()` | Main VM wrapper; handles `mem_map`, `reg_write`, and JIT execution. |
| `VmExit` | `[native/angr/src/icicle.rs:43]()` | Result codes (Running, Breakpoint, MemoryError, etc.). |
| `ExceptionCode` | `[native/angr/src/icicle.rs:95]()` | Specific CPU/Memory exception types (ReadUnmapped, Syscall, etc.). |
| `IcicleEngine` | `[angr/engines/icicle.py:38]()` | Python engine that orchestrates the data transfer between `SimState` and `Icicle`. |

**Sources:** `[native/angr/src/icicle.rs:43-135]()`, `[angr/engines/icicle.py:38-190]()`.

---

## LibAFL-based Fuzzer

The `fuzzer` module integrates the **LibAFL** framework into Oxidizer, enabling coverage-guided fuzzing of binary targets directly within the angr environment `[native/angr/src/fuzzer.rs:7-17]()`.

### Fuzzer Lifecycle and Execution Loop

The fuzzer utilizes a custom `PyExecutorInner` that calls back into Python to execute the target harness `[native/angr/src/fuzzer/executor.rs:14-20]()`.

**Fuzzer Execution Flow**

```mermaid
sequenceDiagram
    participant F as Fuzzer (Rust)
    participant E as PyExecutorInner (Rust)
    participant P as Python Harness (apply_fn)
    participant EM as Emulator (Python/Icicle)

    F->>E: run_target(input)
    E->>P: call apply_fn(state, input)
    Note over P: Writes input to stdin/memory
    P-->>E: return
    E->>EM: Emulator.run()
    Note over EM: JIT execution via Icicle
    EM-->>E: return EmulatorStopReason
    E->>E: Extract last_edge_hitmap
    E->>F: Return ExitKind (Ok, Crash, Timeout)
```
**Sources:** `[native/angr/src/fuzzer/executor.rs:44-175]()`, `[native/angr/src/fuzzer.rs:144-182]()`.

### Corpus Management
The fuzzer supports two types of corpora:
1.  **`InMemoryCorpus`**: Stores test cases in memory, serialized via `postcard` for Python interoperability `[native/angr/src/fuzzer/corpus.rs:49-53]()`.
2.  **`OnDiskCorpus`**: Synchronizes test cases to a directory on the filesystem `[native/angr/src/fuzzer/corpus.rs:135-139]()`.

**Sources:** `[native/angr/src/fuzzer/corpus.rs:15-139]()`.

---

## FCP Analysis (Fast Constant Propagation)

While primarily a Python analysis, `FCPAnalysis` is designed to be highly efficient by using a simplified state (`FCPState`) and a specialized engine (`SimEngineFCPVEX`) `[angr/analyses/fcp/fcp.py:39-117]()`.

*   **`SV` (SizedValue)**: A lightweight alternative to `claripy.ast.BV` for tracking concrete values and bit-widths without the overhead of symbolic expression trees `[angr/analyses/fcp/fcp.py:21-36]()`.
*   **`FCPState`**: Tracks registers, stack, and temporaries using Python dictionaries of `SV` objects `[angr/analyses/fcp/fcp.py:54-61]()`.
*   **Replacement Tracking**: The analysis populates a `replacements` dictionary used by the decompiler to substitute registers and temporaries with concrete constants `[angr/analyses/fcp/fcp.py:153-159]()`.

**Sources:** `[angr/analyses/fcp/fcp.py:21-185]()`.

---

## Build and Dependency Configuration

The native extension is managed via `Cargo.toml` and linked into the Python package during the build process.

*   **Core Dependencies**:
    *   `pyo3`: Python bindings `[native/angr/Cargo.toml:18]()`.
    *   `icicle-vm` / `icicle-fuzzing`: Emulation core `[native/angr/Cargo.toml:12-13]()`.
    *   `libafl`: Fuzzing framework `[native/angr/Cargo.toml:14]()`.
    *   `postcard` / `serde`: Binary serialization for state persistence `[native/angr/Cargo.toml:17,21]()`.

**Sources:** `[native/angr/Cargo.toml:1-26]()`.

---

# Page: unicornlib: Unicorn Engine Integration

# unicornlib: Unicorn Engine Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [angr/__init__.py](angr/__init__.py)
- [angr/analyses/congruency_check.py](angr/analyses/congruency_check.py)
- [angr/engines/unicorn.py](angr/engines/unicorn.py)
- [angr/exploration_techniques/tracer.py](angr/exploration_techniques/tracer.py)
- [angr/sim_options.py](angr/sim_options.py)
- [angr/state_plugins/preconstrainer.py](angr/state_plugins/preconstrainer.py)
- [angr/state_plugins/solver.py](angr/state_plugins/solver.py)
- [angr/state_plugins/unicorn_engine.py](angr/state_plugins/unicorn_engine.py)
- [angr/state_plugins/view.py](angr/state_plugins/view.py)
- [angr/storage/memory_mixins/regioned_memory/__init__.py](angr/storage/memory_mixins/regioned_memory/__init__.py)
- [angr/storage/memory_mixins/regioned_memory/regioned_memory_mixin.py](angr/storage/memory_mixins/regioned_memory/regioned_memory_mixin.py)
- [binaries/FakeCrypt](binaries/FakeCrypt)
- [binaries/FakeCrypt-stripped](binaries/FakeCrypt-stripped)
- [demo.py](demo.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [uv.lock](uv.lock)

</details>



`unicornlib` is a specialized C library and Python integration layer that enables angr to use the [Unicorn Engine](https://www.unicorn-engine.org/) for concrete execution acceleration. It provides a native bridge (`libsimunicorn`) between angr's symbolic state and Unicorn's concrete emulation, handling memory synchronization, taint tracking for symbolic data, and VEX-assisted re-execution of partially symbolic blocks.

## Architecture and Data Flow

The integration consists of three primary layers:
1.  **Native Layer (`unicornlib`)**: A C library (`native/unicornlib/`) that wraps Unicorn and provides hooks for memory access and instruction execution.
2.  **State Plugin (`SimStateUnicorn`)**: A `SimStatePlugin` that manages the synchronization between angr's `SimMemory` and Unicorn's internal memory.
3.  **Execution Engine (`SimEngineUnicorn`)**: A `SuccessorsEngine` that orchestrates the hand-off between the VEX engine and Unicorn.

### System Entity Map

The following diagram maps the high-level components to their specific code entities:

```mermaid
graph TD
    subgraph "Python Space (angr)"
        A["SimEngineUnicorn"] -- "uses" --> B["SimStateUnicorn (state.unicorn)"]
        B -- "wraps" --> C["_UC_NATIVE (CFFI/ctypes)"]
    end

    subgraph "Native Space (unicornlib)"
        C -- "calls" --> D["libsimunicorn.so/dll"]
        D -- "interfaces" --> E["Unicorn Engine (libunicorn)"]
        D -- "accesses" --> F["Taint Map"]
        D -- "uses" --> G["VEX Lift Cache"]
    end

    A["angr/engines/unicorn.py: SimEngineUnicorn"]
    B["angr/state_plugins/unicorn_engine.py: SimStateUnicorn"]
    D["native/unicornlib/"]
```
Sources: [angr/engines/unicorn.py:24-34](), [angr/state_plugins/unicorn_engine.py:18-25]()

## Build Process and Infrastructure

The `unicornlib` native component is compiled during the angr installation process. The `setup.py` script manages this by linking against `pyvex` headers and libraries.

*   **PYVEX Linking**: The build requires `PYVEX_INCLUDE_PATH` and `PYVEX_LIB_PATH` to be set, as the native bridge uses VEX for certain symbolic tracking operations [setup.py:37-47]().
*   **Platform Support**: The build produces `unicornlib.so` (Linux), `unicornlib.dylib` (macOS), or `unicornlib.dll` (Windows) [setup.py:22-27]().
*   **Compilation**: The script invokes `make`, `gmake`, or `nmake` depending on the host environment [setup.py:48-55]().

Sources: [setup.py:30-64](), [pyproject.toml:61-61]()

## SimEngineUnicorn: The Execution Wrapper

`SimEngineUnicorn` is responsible for deciding when to switch from symbolic execution (VEX) to concrete emulation (Unicorn).

### Cooldown System
To prevent "thrashing" (constantly switching between engines when encountering symbolic data), a countdown system is implemented. Execution stays in VEX for a set number of blocks after certain events:
*   **`countdown_symbolic_stop`**: Triggered when Unicorn hits symbolic data [angr/engines/unicorn.py:103-105]().
*   **`countdown_unsupported_stop`**: Triggered when an unsupported VEX statement is encountered during taint tracking [angr/engines/unicorn.py:106-111]().
*   **`countdown_nonunicorn_blocks`**: General delay before attempting Unicorn again [angr/engines/unicorn.py:112-114]().

### Hand-off Logic
```mermaid
sequenceDiagram
    participant SM as SimulationManager
    participant SEU as SimEngineUnicorn
    participant UC as Unicorn (Native)
    participant VEX as SimEngineVEX

    SM->>SEU: step(state)
    SEU->>SEU: __check() (Countdown & Reg Check)
    alt Check Fails
        SEU-->>SM: Return (No Successors)
    else Check Passes
        SEU->>UC: uc_emu_start()
        UC->>UC: Execute Concrete Instrs
        alt Hits Symbolic Data
            UC-->>SEU: STOP_SYMBOLIC_READ_ADDR
            SEU->>VEX: Re-execute partial block in VEX
        end
        SEU-->>SM: Return Successors
    end
```
Sources: [angr/engines/unicorn.py:66-125](), [angr/engines/unicorn.py:134-167]()

## Native Bridge and Taint Tracking

The `libsimunicorn` bridge implements a sophisticated taint tracking mechanism to handle "mostly concrete" execution.

### Stop Reasons
Unicorn execution can stop for various reasons defined in the `STOP` class [angr/state_plugins/unicorn_engine.py:126-161]():
*   **`STOP_NORMAL`**: Reached maximum step count.
*   **`STOP_SYMBOLIC_READ_ADDR`**: Attempted to access memory using a symbolic address [angr/state_plugins/unicorn_engine.py:176-176]().
*   **`STOP_SYSCALL`**: Encountered a syscall that must be handled by angr's `SimOS` [angr/state_plugins/unicorn_engine.py:166-166]().

### Memory Mapping and Synchronization
The `SimStateUnicorn` plugin manages the memory map between angr and Unicorn:
*   **`setup()`**: Initializes the native Unicorn instance and synchronizes registers [angr/state_plugins/unicorn_engine.py:18-25]().
*   **Memory Hooks**: Native hooks detect reads/writes to unmapped regions, triggering a fetch from angr's `SimMemory` to Unicorn's memory.
*   **Dirty Page Tracking**: After execution, Unicorn provides a list of modified memory pages (`MEM_PATCH`) to update the angr state [angr/state_plugins/unicorn_engine.py:39-45]().

## Configuration Options

Unicorn behavior is controlled via `sim_options`:
*   **`UNICORN`**: Master toggle for the engine [angr/sim_options.py:162]().
*   **`UNICORN_SYM_REGS_SUPPORT`**: Allows Unicorn to handle states with symbolic registers (via internal VEX-based taint tracking) [angr/sim_options.py:164]().
*   **`UNICORN_THRESHOLD_CONCRETIZATION`**: Concretizes symbolic data if it is encountered frequently [angr/sim_options.py:169]().
*   **`UNICORN_TRACK_BBL_ADDRS`**: Forces Unicorn to report the address of every basic block executed [angr/sim_options.py:165]().

Sources: [angr/sim_options.py:161-175](), [angr/state_plugins/unicorn_engine.py:21-23]()

---

# Page: CI/CD, Testing, and Corpus Tests

# CI/CD, Testing, and Corpus Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/nightly-ci.yml](.github/workflows/nightly-ci.yml)
- [Cargo.toml](Cargo.toml)
- [angr/analyses/decompiler/peephole_optimizations/cas_intrinsics.py](angr/analyses/decompiler/peephole_optimizations/cas_intrinsics.py)
- [native/angr/src/segmentlist.rs](native/angr/src/segmentlist.rs)
- [native/unicornlib/log.c](native/unicornlib/log.c)
- [native/unicornlib/log.h](native/unicornlib/log.h)
- [rust-toolchain.toml](rust-toolchain.toml)
- [tests/analyses/decompiler/test_cas_rewriting.py](tests/analyses/decompiler/test_cas_rewriting.py)
- [tests/analyses/decompiler/test_head_controlled_loops.py](tests/analyses/decompiler/test_head_controlled_loops.py)
- [tests/analyses/reaching_definitions/results/x86_64/all_definitions.pickle](tests/analyses/reaching_definitions/results/x86_64/all_definitions.pickle)
- [tests/analyses/reaching_definitions/results/x86_64/fauxware_definitions.pickle](tests/analyses/reaching_definitions/results/x86_64/fauxware_definitions.pickle)
- [tests/analyses/reaching_definitions/results/x86_64/loop_definitions.pickle](tests/analyses/reaching_definitions/results/x86_64/loop_definitions.pickle)
- [tests/common.py](tests/common.py)

</details>



This page documents the automation and verification infrastructure for the Oxidizer project. It covers the GitHub Actions workflows, the Python and Rust testing suites, and the regression testing methodologies used to ensure decompiler stability.

## Continuous Integration Workflows

Oxidizer utilizes GitHub Actions to manage a multi-stage CI pipeline that handles environment synchronization, native extension compilation, and distributed test execution.

### Primary Workflows

| Workflow | File | Purpose |
| :--- | :--- | :--- |
| **CI** | [.github/workflows/ci.yml:1-59]() | Standard PR and push validation. Runs `rust_check` (clippy/fmt), `rust_test` across OSs, and `smoketest` for installation. |
| **Test with coverage** | [.github/workflows/coverage.yml:1-193]() | Extensive testing with coverage reporting. Uses `uv` for Python env and `cargo-llvm-cov` for Rust. |
| **Nightly CI** | [.github/workflows/nightly-ci.yml:1-69]() | Full regression suite run daily across Windows and macOS to detect platform-specific regressions. |

### Data Flow: Coverage and Test Execution
The `coverage.yml` workflow implements a sophisticated parallel testing strategy to reduce CI time.

1.  **Build Stage**: Synchronizes dependencies using `uv sync` and archives the environment [.github/workflows/coverage.yml:37-47]().
2.  **Test Stage**: Spawns 10 parallel runners [.github/workflows/coverage.yml:54-55](). Each runner executes a subset of tests using `pytest-xdist` with a `least_duration` algorithm based on cached `test_durations.json` [.github/workflows/coverage.yml:75-79]().
3.  **Rust Coverage**: Runs `cargo llvm-cov` to generate LCOV reports for native components [.github/workflows/coverage.yml:110-113]().
4.  **Reporting**: Merges `.profraw` files using `llvm-profdata` and generates a unified report for both Python and Rust components (e.g., `rustylib`) [.github/workflows/coverage.yml:151-156]().

**Workflow Logic Diagram**
Title: CI Environment and Execution Flow
```mermaid
graph TD
    subgraph "Environment Setup"
        A["uv sync"] --> B["tar environment"]
        B --> C["Upload Artifact: env"]
    end

    subgraph "Parallel Testing"
        C --> D1["Runner 1"]
        C --> D2["Runner 2"]
        C --> DN["Runner 10"]
        
        D1 --> E1["pytest --splits 10"]
        D2 --> E2["pytest --splits 10"]
        DN --> EN["pytest --splits 10"]
    end

    subgraph "Native Coverage"
        F["cargo-llvm-cov"] --> G["lcov.info"]
        E1 & E2 & EN --> H["*.profraw"]
    end

    H & G --> I["llvm-profdata merge"]
    I --> J["Codecov Upload"]
```
Sources: [.github/workflows/coverage.yml:21-170](), [.github/workflows/ci.yml:19-59]()

---

## Testing Infrastructure

The testing suite is split between high-level Python tests (integration and decompiler logic) and low-level Rust tests (data structures and performance-critical logic).

### Python Test Suite
Python tests are located in the `tests/` directory. They rely on a `binaries` repository for test samples.

*   **Common Utilities**: `tests/common.py` provides decorators like `@skip_if_not_linux` [.tests/common.py:55-56]() and helper functions like `compile_c` [.tests/common.py:97-123]() for on-the-fly binary generation.
*   **Decompiler Verification**: Tests like `test_cas_rewriting.py` verify that specific IR patterns (e.g., `CAS`) are correctly optimized into high-level intrinsics like `InterlockedIncrement` [tests/analyses/decompiler/test_cas_rewriting.py:34-38]().
*   **Congruency Checks**: The `run_simple_unicorn_congruency_check` function ensures that symbolic execution results match concrete execution via the Unicorn engine [.tests/common.py:138-159]().

### Regression Testing with `pytest-insta`
Oxidizer uses snapshot-based testing to detect regressions in decompilation output.
1.  **Corpus**: A collection of binaries (the "corpus") is processed.
2.  **Snapshot**: The resulting pseudocode or IR is saved as a "golden" snapshot.
3.  **Verification**: Subsequent runs compare new output against the snapshot. Any difference triggers a failure, requiring manual review or snapshot update.

**Decompiler Test Flow**
Title: Decompiler Analysis Verification
```mermaid
graph LR
    subgraph "Code Space"
        BIN["Binary File"]
        PROJ["angr.Project"]
        CFG["CFGFast"]
        DEC["Decompiler"]
    end

    BIN -->|load| PROJ
    PROJ -->|analyze| CFG
    CFG -->|input| DEC
    DEC -->|codegen| TEXT["C/Rust Pseudocode"]
    
    TEXT -->|match| SNAP["pytest-insta Snapshot"]
    SNAP -->|result| PASS["Pass/Fail"]
```
Sources: [tests/analyses/decompiler/test_cas_rewriting.py:25-31](), [tests/analyses/decompiler/test_head_controlled_loops.py:30-38]()

---

## Corpus Tests and Data

Corpus tests involve running the full Oxidizer pipeline against known binaries to ensure that complex features (like Rust-specific optimizations) remain functional.

### Test Data Management
Test binaries are stored in a separate repository (`angr/binaries`) which is cloned during CI [.github/workflows/coverage.yml:65-71]().
*   **Traces**: Execution traces for binaries are cached as pickles to speed up dynamic analysis tests [.tests/common.py:62-89]().
*   **Definitions**: Reaching Definitions Analysis (RDA) results are stored as `.pickle` files for regression testing of the data-flow engine [tests/analyses/reaching_definitions/results/x86_64/all_definitions.pickle:1]() [tests/analyses/reaching_definitions/results/x86_64/fauxware_definitions.pickle:1]().

### Local Execution with `act`
Developers can simulate the GitHub Actions environment locally using `act`. This allows running the `build` and `test` jobs without pushing to the remote repository.
*   **Requirement**: A local Docker daemon.
*   **Command**: `act -j test` (Note: requires manual configuration of the `env` artifact if running jobs individually).

### Key Test Classes and Functions
| Entity | Location | Description |
| :--- | :--- | :--- |
| `compile_c` | [tests/common.py:97]() | Compiles C strings into temporary binaries for testing. |
| `TestCASRewriting` | [tests/analyses/decompiler/test_cas_rewriting.py:20]() | Validates the `CASIntrinsics` optimization pass [.angr/analyses/decompiler/peephole_optimizations/cas_intrinsics.py:30](). |
| `TestHeadControlledLoops` | [tests/analyses/decompiler/test_head_controlled_loops.py:21]() | Checks for false positives in loop structuring. |
| `do_trace` | [tests/common.py:62]() | Executes a binary under `tracer.QEMURunner` and pickles the trace. |

Sources: [tests/common.py:1-184](), [tests/analyses/decompiler/test_cas_rewriting.py:1-53](), [.github/workflows/coverage.yml:1-193]()

---

# Page: Advanced Topics and Specialized Analyses

# Advanced Topics and Specialized Analyses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/binary_optimizer.py](angr/analyses/binary_optimizer.py)
- [angr/analyses/deobfuscator/__init__.py](angr/analyses/deobfuscator/__init__.py)
- [angr/analyses/deobfuscator/api_obf_finder.py](angr/analyses/deobfuscator/api_obf_finder.py)
- [angr/analyses/deobfuscator/api_obf_type2_finder.py](angr/analyses/deobfuscator/api_obf_type2_finder.py)
- [angr/analyses/deobfuscator/data_transformation_embedder.py](angr/analyses/deobfuscator/data_transformation_embedder.py)
- [angr/analyses/deobfuscator/hash_lookup_api_deobfuscator.py](angr/analyses/deobfuscator/hash_lookup_api_deobfuscator.py)
- [angr/analyses/deobfuscator/scope_ops_analyzer.py](angr/analyses/deobfuscator/scope_ops_analyzer.py)
- [angr/analyses/loop_analysis/__init__.py](angr/analyses/loop_analysis/__init__.py)
- [angr/analyses/loop_analysis/loop_analysis.py](angr/analyses/loop_analysis/loop_analysis.py)
- [angr/analyses/loop_unroller/__init__.py](angr/analyses/loop_unroller/__init__.py)
- [angr/analyses/loop_unroller/loop_unroller.py](angr/analyses/loop_unroller/loop_unroller.py)
- [angr/analyses/outliner/outliner.py](angr/analyses/outliner/outliner.py)
- [angr/analyses/reassembler.py](angr/analyses/reassembler.py)
- [angr/knowledge_plugins/obfuscations.py](angr/knowledge_plugins/obfuscations.py)
- [tests/analyses/test_api_obf_finder.py](tests/analyses/test_api_obf_finder.py)

</details>



This section covers specialized analyses and advanced features of the Oxidizer and angr ecosystem that extend beyond the standard decompilation and symbolic execution pipelines. These components provide capabilities for handling obfuscated binaries, identifying standard library functions, reassembling binaries with modifications, and scaling analysis through distributed execution.

## Deobfuscation Analyses

The deobfuscator suite is a collection of analyses designed to automatically identify and neutralize common obfuscation techniques. This suite includes tools for recovering hidden strings, resolving indirect API calls, and simplifying complex data transformations.

*   **String and API Deobfuscation**: `StringObfuscationFinder` and `APIObfuscationFinder` [angr/analyses/deobfuscator/api_obf_finder.py:91-103]() identify common patterns such as Type 1 (LoadLibrary/GetProcAddress wrappers) and Type 2 (direct GetProcAddress usage) obfuscation.
*   **Hash-based API Resolution**: `HashLookupAPIDeobfuscator` [angr/analyses/deobfuscator/hash_lookup_api_deobfuscator.py:16-21]() identifies functions that resolve symbols by hashing metadata (e.g., in shellcode or malware) and uses the `angr.Callable` interface to execute them concretely to recover the actual API names.
*   **Data Transformation Embedding**: `DataTransformationEmbedder` [angr/analyses/deobfuscator/data_transformation_embedder.py:32-39]() identifies inlined encryption or encoding logic (e.g., XOR loops) and attempts to evaluate them to embed the original "clear" data directly into the decompilation output.
*   **Outliner**: The `Outliner` [angr/analyses/outliner/outliner.py:23-27]() analysis performs code deduplication by identifying common code blocks and extracting them into separate functions, which is particularly useful for reversing heavily inlined binaries.

For details, see [Deobfuscation Analyses](#10.1).

**Sources:** [angr/analyses/deobfuscator/__init__.py:1-22](), [angr/analyses/deobfuscator/api_obf_finder.py:91-118](), [angr/analyses/deobfuscator/hash_lookup_api_deobfuscator.py:16-55](), [angr/analyses/outliner/outliner.py:23-72]().

## Function Identifier and Reassembler

These tools focus on identifying known code and modifying the binary structure.

*   **Identifier**: The `Identifier` analysis uses dynamic testing and symbolic execution to recognize standard library functions (like `libc` or `libstd`) when symbols are missing. It utilizes `custom_callable.py` to verify function behavior against known signatures.
*   **Reassembler**: The `Reassembler` [angr/analyses/reassembler.py:1124-1130]() (part of the patch-and-emit pipeline) transforms the internal `angr` representation back into a re-assemblable form. It handles the complex task of adjusting labels, jumps, and data references to allow the binary to be modified and re-emitted.
*   **Binary Optimizer**: The `BinaryOptimizer` [angr/analyses/binary_optimizer.py:98-106]() applies classic compiler optimizations (constant propagation, dead assignment elimination, etc.) to the binary IR, often used to clean up artifacts from deobfuscation or manual patching.

For details, see [Function Identifier and Reassembler](#10.2).

**Sources:** [angr/analyses/reassembler.py:1124-1150](), [angr/analyses/binary_optimizer.py:98-133]().

## Distributed Execution and State Spilling

To handle the "state explosion" problem in symbolic execution, Oxidizer utilizes distributed computing and advanced state management.

*   **Distributed angr**: An architecture utilizing a central server and multiple workers (`angr/distributed/`) to explore different branches of a program in parallel.
*   **Spiller**: The `Spiller` exploration technique [angr/exploration_techniques/spiller.py]() manages memory usage by "spilling" inactive `SimState` objects to a disk-based database (`SpillerDB`).
*   **Vaults and Bucketizer**: States are serialized into `Vaults` for persistence. The `Bucketizer` technique groups states by similarity to prioritize exploration and avoid redundant work in large state spaces.

For details, see [Distributed Execution and State Spilling](#10.3).

## Callable Interface and Concrete Emulator

Oxidizer provides high-level APIs for interacting with binary code as if it were native Python code.

*   **angr.Callable**: The `Callable` [angr/callable.py]() class allows users to call binary functions directly. It handles the setup of the `SimState`, argument placement according to the calling convention (`SimCC`), and retrieval of the return value.
*   **AILCallable**: Similar to `Callable`, but operates on the `AIL` (Ad-hoc Intermediate Language) [angr/ail_callable.py:17-18]() representation, allowing interaction with the decompiler's intermediate state.
*   **Emulator**: The `Emulator` [angr/emulator.py]() provides a user-friendly wrapper around concrete execution engines like `Unicorn` or `Icicle`. It supports breakpoints, memory inspection, and "stepping" through code with concrete values.

For details, see [Callable Interface and Concrete Emulator](#10.4).

**Sources:** [angr/analyses/deobfuscator/hash_lookup_api_deobfuscator.py:86-92](), [angr/ail_callable.py:17-30]().

## Analysis Orchestration

The following diagram illustrates how advanced analyses interact with the core `KnowledgeBase` and the `Project` to transform a binary.

### Advanced Analysis Data Flow
```mermaid
graph TD
    subgraph "KnowledgeBase (kb)"
        KB_OBJ["obfuscations"]
        KB_FUNC["functions"]
        KB_VARS["variables"]
    end

    PROJ["angr.Project"] --> A_FINDER["APIObfuscationFinder"]
    A_FINDER -->|"updates"| KB_OBJ
    
    A_FINDER --> H_DEOB["HashLookupAPIDeobfuscator"]
    H_DEOB -->|"uses"| CALLABLE["angr.Callable"]
    CALLABLE -->|"executes in"| PROJ
    
    PROJ --> REASS["Reassembler"]
    REASS -->|"emits"| ASM_FILE["Assembly / Patched Binary"]

    subgraph "Deobfuscator Suite"
        A_FINDER
        H_DEOB
        D_TRANS["DataTransformationEmbedder"]
    end
```
**Sources:** [angr/analyses/deobfuscator/api_obf_finder.py:91-118](), [angr/analyses/deobfuscator/hash_lookup_api_deobfuscator.py:16-55](), [angr/knowledge_plugins/obfuscations.py:6-25]().

### Analysis Entity Mapping
This diagram bridges the conceptual "Analysis" space to the specific classes used in the codebase.

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        OBF["Obfuscation Removal"]
        PATCH["Binary Patching"]
        DIST["Scalable Execution"]
    end

    subgraph "Code Entity Space"
        OBF --- CLASS_API["APIObfuscationFinder"]
        OBF --- CLASS_STR["StringObfuscationFinder"]
        PATCH --- CLASS_RE["Reassembler"]
        PATCH --- CLASS_OPT["BinaryOptimizer"]
        DIST --- CLASS_SP["Spiller"]
    end

    CLASS_API --> FILE_API["api_obf_finder.py"]
    CLASS_RE --> FILE_RE["reassembler.py"]
    CLASS_SP --> FILE_SP["spiller.py"]
```
**Sources:** [angr/analyses/deobfuscator/__init__.py:1-22](), [angr/analyses/reassembler.py:1124-1130](), [angr/analyses/binary_optimizer.py:98-106]().

---

# Page: Deobfuscation Analyses

# Deobfuscation Analyses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/decompiler/dephication/dephication_base.py](angr/analyses/decompiler/dephication/dephication_base.py)
- [angr/analyses/decompiler/dephication/graph_dephication.py](angr/analyses/decompiler/dephication/graph_dephication.py)
- [angr/analyses/decompiler/dephication/graph_rewriting.py](angr/analyses/decompiler/dephication/graph_rewriting.py)
- [angr/analyses/decompiler/dephication/graph_vvar_mapping.py](angr/analyses/decompiler/dephication/graph_vvar_mapping.py)
- [angr/analyses/decompiler/dephication/seqnode_dephication.py](angr/analyses/decompiler/dephication/seqnode_dephication.py)
- [angr/analyses/deobfuscator/__init__.py](angr/analyses/deobfuscator/__init__.py)
- [angr/analyses/deobfuscator/api_obf_finder.py](angr/analyses/deobfuscator/api_obf_finder.py)
- [angr/analyses/deobfuscator/api_obf_type2_finder.py](angr/analyses/deobfuscator/api_obf_type2_finder.py)
- [angr/analyses/deobfuscator/data_transformation_embedder.py](angr/analyses/deobfuscator/data_transformation_embedder.py)
- [angr/analyses/deobfuscator/hash_lookup_api_deobfuscator.py](angr/analyses/deobfuscator/hash_lookup_api_deobfuscator.py)
- [angr/analyses/deobfuscator/scope_ops_analyzer.py](angr/analyses/deobfuscator/scope_ops_analyzer.py)
- [angr/analyses/deobfuscator/string_obf_finder.py](angr/analyses/deobfuscator/string_obf_finder.py)
- [angr/analyses/deobfuscator/string_obf_opt_passes.py](angr/analyses/deobfuscator/string_obf_opt_passes.py)
- [angr/analyses/loop_analysis/__init__.py](angr/analyses/loop_analysis/__init__.py)
- [angr/analyses/loop_analysis/loop_analysis.py](angr/analyses/loop_analysis/loop_analysis.py)
- [angr/analyses/loop_unroller/__init__.py](angr/analyses/loop_unroller/__init__.py)
- [angr/analyses/loop_unroller/loop_unroller.py](angr/analyses/loop_unroller/loop_unroller.py)
- [angr/analyses/outliner/__init__.py](angr/analyses/outliner/__init__.py)
- [angr/analyses/outliner/outliner.py](angr/analyses/outliner/outliner.py)
- [angr/analyses/s_liveness.py](angr/analyses/s_liveness.py)
- [angr/callable.py](angr/callable.py)
- [angr/knowledge_plugins/obfuscations.py](angr/knowledge_plugins/obfuscations.py)
- [tests/analyses/decompiler/test_decompilation_notes.py](tests/analyses/decompiler/test_decompilation_notes.py)
- [tests/analyses/decompiler/test_outliner.py](tests/analyses/decompiler/test_outliner.py)
- [tests/analyses/test_api_obf_finder.py](tests/analyses/test_api_obf_finder.py)
- [tests/analyses/test_string_obf_finder.py](tests/analyses/test_string_obf_finder.py)

</details>



The deobfuscator suite in Oxidizer is a collection of static and symbolic analyses designed to counteract common binary obfuscation techniques, specifically targeting string encryption, dynamic API resolution, and code duplication. These analyses operate by identifying obfuscation patterns, emulating deobfuscation logic using angr's `Callable` interface, and back-patching the results into the decompiler's knowledge base.

## String Deobfuscation

The `StringObfuscationFinder` analysis identifies and reverses string obfuscation routines. It categorizes obfuscation into three primary types and stores results in the `Obfuscations` knowledge base plugin [angr/knowledge_plugins/obfuscations.py:6-24]().

### Analysis Types

| Type | Description | Implementation Logic |
| :--- | :--- | :--- |
| **Type 1** | Constant or local string input; decrypted once. | Identifies leaf functions that take constant arguments and return "reasonable" strings [angr/analyses/deobfuscator/string_obf_finder.py:138-151](). |
| **Type 2** | String loader candidates. | Identifies functions responsible for loading encrypted blobs into memory [angr/analyses/deobfuscator/string_obf_finder.py:105-107](). |
| **Type 3** | In-place or stack-based decryption. | Analyzes functions that perform complex arithmetic on stack-allocated buffers [angr/analyses/deobfuscator/string_obf_finder.py:109-111](). |

### Data Flow: String Recovery
The analysis uses `angr.Callable` [angr/callable.py:14-23]() to execute identified deobfuscation functions with concrete arguments found at call sites.

1. **Discovery**: `_find_type1`, `_find_type2`, and `_find_type3` scan the CFG for candidate functions [angr/analyses/deobfuscator/string_obf_finder.py:100-112]().
2. **Execution**: The analysis creates a `Callable` for the candidate [angr/analyses/deobfuscator/string_obf_finder.py:86-92]().
3. **Storage**: Decoded strings are stored in `kb.obfuscations.type1_deobfuscated_strings` [angr/analyses/deobfuscator/string_obf_finder.py:118]().
4. **Integration**: Decompiler optimization passes (e.g., in `string_obf_opt_passes.py`) replace the obfuscated references with the recovered plaintext.

**Sources:** [angr/analyses/deobfuscator/string_obf_finder.py:85-136](), [angr/knowledge_plugins/obfuscations.py:11-24](), [angr/callable.py:14-39]()

---

## API Deobfuscation

Oxidizer supports the recovery of dynamically resolved APIs (e.g., via `GetProcAddress` or custom hash-based lookups) through the `APIObfuscationFinder` suite.

### API Obfuscation Types

1.  **Type 1 (Wrapper-based)**: Functions like `sub_A("dll_name", "api_name")` that internally call `LoadLibrary` and `GetProcAddress`. The `Type1AssignmentFinder` walks the C AST to find assignments where the RHS is a call to such a wrapper [angr/analyses/deobfuscator/api_obf_finder.py:47-88]().
2.  **Type 2 (Global Pointers)**: Global function pointers initialized by resolver calls. `APIObfuscationType2Finder` uses `ReachingDefinitionsAnalysis` to track the return value of `GetProcAddress`/`dlsym` to the memory location where it is stored [angr/analyses/deobfuscator/api_obf_type2_finder.py:38-58]().
3.  **Type 3 (Hash Lookup)**: `HashLookupAPIDeobfuscator` identifies functions that access loader metadata (like the PEB) and take concrete hash values as arguments [angr/analyses/deobfuscator/hash_lookup_api_deobfuscator.py:16-26]().

### Hash Lookup Deobfuscation Workflow

The `HashLookupAPIDeobfuscator` executes candidate functions to see if they resolve to known symbols.

```mermaid
graph TD
    A["HashLookupAPIDeobfuscator"] --> B["_is_metadata_accessor_candidate"]
    B --> C["FindCallsTo('NtGetCurrentPeb')"]
    C --> D["_analyze1: Find Callers"]
    D --> E["angr.factory.callable"]
    E --> F["_analyze2: Concrete Execution"]
    F --> G["loader.find_symbol"]
    G --> H["kb.obfuscations.type3_deobfuscated_apis"]
```
**Sources:** [angr/analyses/deobfuscator/hash_lookup_api_deobfuscator.py:22-55](), [angr/analyses/deobfuscator/api_obf_finder.py:91-119]()

---

## Data Transformation Embedding

The `DataTransformationEmbedder` handles inlined data transformation logic (e.g., custom XOR loops or Base64) by embedding the transformed data directly into the decompilation output [angr/analyses/deobfuscator/data_transformation_embedder.py:32-39]().

### Implementation Details
- **Purity Analysis**: It uses `AILPurityAnalysis` to ensure the transformation function does not have side effects on global memory [angr/analyses/deobfuscator/data_transformation_embedder.py:141-145]().
- **Constant Evaluation**: If arguments are constant, it uses `AILCallable` to evaluate the transformation at analysis time [angr/analyses/deobfuscator/data_transformation_embedder.py:17-18]().
- **Encryption Scopes**: It identifies encryption "scopes" using `ScopeOpsAnalyzer` to detect loops or blocks performing heavy arithmetic [angr/analyses/deobfuscator/data_transformation_embedder.py:70-76]().

**Sources:** [angr/analyses/deobfuscator/data_transformation_embedder.py:32-77](), [angr/analyses/deobfuscator/data_transformation_embedder.py:141-175]()

---

## Code Outlining and Deduplication

The `Outliner` analysis is used to deduplicate code or isolate specific logic into a new function. This is often used to "undo" the effects of aggressive inlining or to simplify complex functions by moving obfuscated blocks into a sub-procedure [angr/analyses/outliner/outliner.py:23-28]().

### Outlining Process

1.  **Subgraph Extraction**: Identifies the blocks between a source location and a frontier [angr/analyses/outliner/outliner.py:144-148]().
2.  **Interface Recovery**: Uses `SReachingDefinitionsAnalysis` to find "undefined" virtual variables that must be passed as arguments to the new function [angr/analyses/outliner/outliner.py:104-125]().
3.  **Graph Rewriting**: Removes the subgraph from the parent and replaces it with a `Call` statement to the new "outlined" function [angr/analyses/outliner/outliner.py:157-182]().

### System Architecture: Outlining and Liveness
The relationship between `Outliner`, `SLivenessAnalysis`, and the AIL graph is shown below.

```mermaid
classDiagram
    class Outliner {
        +parent_graph: DiGraph
        +src_loc: Address
        +frontier_locs: set
        +child_func: Function
        +_analyze()
        +get_interface()
    }
    class SLivenessAnalysis {
        +model: SLivenessModel
        +interference_graph()
        +live_ins: dict
        +live_outs: dict
    }
    class SReachingDefinitionsAnalysis {
        +model: SRDAModel
    }
    Outliner ..> SLivenessAnalysis : uses for interface recovery
    Outliner ..> SReachingDefinitionsAnalysis : uses for def-use tracking
    SLivenessAnalysis --> SLivenessModel : populates
```

**Sources:** [angr/analyses/outliner/outliner.py:23-72](), [angr/analyses/s_liveness.py:27-50](), [angr/analyses/outliner/outliner.py:104-125]()

---

## SSA and Dephication

Deobfuscation often involves transforming code back from SSA (Static Single Assignment) form to a more readable version. This is handled by `GraphDephicationVVarMapping`, which implements the algorithm by Sreedhar et al. to remove phi nodes [angr/analyses/decompiler/dephication/graph_vvar_mapping.py:19-26]().

### Liveness and Interference
To perform dephication safely, the system calculates variable liveness and builds an interference graph to ensure that merging virtual variables does not violate data flow [angr/analyses/decompiler/dephication/graph_vvar_mapping.py:80-88]().

- **SLivenessAnalysis**: Calculates `LiveIn` and `LiveOut` sets for each AIL block [angr/analyses/s_liveness.py:27-39]().
- **Interference Graph**: Nodes are virtual variables; an edge exists if two variables are live at the same time [angr/analyses/s_liveness.py:160-167]().

**Sources:** [angr/analyses/decompiler/dephication/graph_vvar_mapping.py:19-50](), [angr/analyses/s_liveness.py:160-175]()

---

# Page: Function Identifier and Reassembler

# Function Identifier and Reassembler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/binary_optimizer.py](angr/analyses/binary_optimizer.py)
- [angr/analyses/identifier/__init__.py](angr/analyses/identifier/__init__.py)
- [angr/analyses/identifier/custom_callable.py](angr/analyses/identifier/custom_callable.py)
- [angr/analyses/identifier/errors.py](angr/analyses/identifier/errors.py)
- [angr/analyses/identifier/func.py](angr/analyses/identifier/func.py)
- [angr/analyses/identifier/functions/memcpy.py](angr/analyses/identifier/functions/memcpy.py)
- [angr/analyses/identifier/identify.py](angr/analyses/identifier/identify.py)
- [angr/analyses/identifier/runner.py](angr/analyses/identifier/runner.py)
- [angr/analyses/reassembler.py](angr/analyses/reassembler.py)

</details>



This section documents the advanced analyses used for identifying standard library functions through dynamic testing and the reassembly framework for patching and emitting modified binaries.

## Function Identifier

The `Identifier` analysis is designed to recognize standard library functions (like `memcpy`, `malloc`, or `free`) by observing their behavior during execution. Unlike static signature matching (FLIRT), the `Identifier` uses symbolic and concrete execution to verify if a function's output matches expected patterns for known library routines.

### Core Components

The identification process is split across several key classes:

| Class | File | Responsibility |
| :--- | :--- | :--- |
| `Identifier` | [angr/analyses/identifier/identify.py:39-41]() | Main analysis class that orchestrates the identification of all functions in a CFG. |
| `Runner` | [angr/analyses/identifier/runner.py:28-36]() | Handles the setup of `SimState` and execution environment for testing functions. |
| `IdentifierCallable` | [angr/analyses/identifier/custom_callable.py:10-20]() | A specialized version of `angr.Callable` that wraps a binary function for Pythonic interaction during testing. |
| `Func` | [angr/analyses/identifier/func.py:32-34]() | Base class for defining the expected behavior, arguments, and test data for a library function. |

### Data Flow: Function Recognition

The `Identifier` iterates through functions discovered by `CFGFast` [angr/analyses/identifier/identify.py:47-51](). For each function, it attempts to match it against a library of known function behaviors.

1.  **State Initialization**: The `Runner` creates a base state, often simulating a "receive" state to bypass initial setup code [angr/analyses/identifier/runner.py:37-48]().
2.  **Test Generation**: A `Func` subclass (e.g., `memcpy`) generates `TestData` containing input arguments and expected outputs [angr/analyses/identifier/functions/memcpy.py:36-45]().
3.  **Execution**: `IdentifierCallable` executes the function within the `Runner`'s environment, checking for path splits or excessive step counts [angr/analyses/identifier/custom_callable.py:109-124]().
4.  **Verification**: The resulting state's memory and registers are compared against the `expected_output_args` [angr/analyses/identifier/func.py:4-13]().

### Identifier System Map

```mermaid
graph TD
    subgraph "Natural Language Space"
        "Identify 'memcpy'" --> "Verify behavior"
    end

    subgraph "Code Entity Space"
        IDENT["Identifier (identify.py)"]
        RUN["Runner (runner.py)"]
        CALL["IdentifierCallable (custom_callable.py)"]
        FUNC["memcpy (functions/memcpy.py)"]
        STATE["SimState"]

        IDENT -->|calls| RUN
        RUN -->|initializes| STATE
        IDENT -->|instantiates| FUNC
        FUNC -->|provides| DATA["TestData"]
        RUN -->|uses| CALL
        CALL -->|executes| STATE
    end

    DATA -.->|validates| STATE
```
Sources: [angr/analyses/identifier/identify.py:39-105](), [angr/analyses/identifier/runner.py:28-100](), [angr/analyses/identifier/custom_callable.py:10-31](), [angr/analyses/identifier/functions/memcpy.py:15-45]()

---

## Reassembler and Binary Optimizer

The `Reassembler` analysis provides the infrastructure to take an existing binary, disassemble it into a relocatable format, and re-emit it as a new, functional binary. This is frequently used in conjunction with the `BinaryOptimizer` to perform binary-to-binary transformations.

### Reassembler Logic

The `Reassembler` works by converting binary code into assembly labels and symbolic expressions, allowing code to be shifted or modified without breaking relative offsets.

*   **Labeling**: It creates `Label`, `FunctionLabel`, and `DataLabel` objects to track addresses [angr/analyses/reassembler.py:143-211]().
*   **Instruction Handling**: It maps Capstone operand types to internal representations to handle registers, immediates, and memory references [angr/analyses/reassembler.py:52-75]().
*   **Relocation**: By using labels instead of hardcoded addresses in the emitted assembly, the reassembler allows for the insertion of new code or the removal of existing instructions.

### Binary Optimizer

The `BinaryOptimizer` implements several classic compiler optimizations directly on the binary IR.

| Technique | Description |
| :--- | :--- |
| `ConstantPropagation` | Propagates constant values from assignment sites to consumption sites [angr/analyses/binary_optimizer.py:21-25](). |
| `RedundantStackVariable` | Identifies and removes stack variables that simply mirror register arguments [angr/analyses/binary_optimizer.py:31-36](). |
| `RegisterReallocation` | Re-maps stack variables to available registers to reduce memory access [angr/analyses/binary_optimizer.py:43-54](). |
| `DeadAssignment` | Removes writes to registers or memory that are never subsequently read [angr/analyses/binary_optimizer.py:84-92](). |

### Optimization and Reassembly Pipeline

```mermaid
graph LR
    subgraph "Code Entity Space"
        PROJ["angr.Project"]
        CFG["CFGEmulated"]
        DDG["DDG (Data Dependence Graph)"]
        OPT["BinaryOptimizer"]
        REASM["Reassembler"]
        
        PROJ --> CFG
        CFG --> DDG
        DDG --> OPT
        OPT -->|identifies| PATCH["Optimization Objects"]
        PATCH --> REASM
        REASM -->|emits| ASM["Assembly File"]
    end

    subgraph "Natural Language Space"
        "Binary Input" --> "Analyze Data Flow"
        "Analyze Data Flow" --> "Remove Dead Code"
        "Remove Dead Code" --> "Rebuild Binary"
    end
```
Sources: [angr/analyses/reassembler.py:1-45](), [angr/analyses/binary_optimizer.py:98-133](), [angr/analyses/binary_optimizer.py:179-197]()

### Implementation Details: `BinaryOptimizer`
The optimizer relies heavily on the `DDG` (Data Dependence Graph) and `CFGEmulated` with `iropt_level=0` [angr/analyses/binary_optimizer.py:179-187](). Disabling VEX IR optimization is critical here because high-level IR optimizations would otherwise collapse the very register/memory patterns the `BinaryOptimizer` is trying to detect and transform in the underlying assembly.

Sources: [angr/analyses/binary_optimizer.py:163-187](), [angr/analyses/reassembler.py:143-159]()

---

# Page: Distributed Execution and State Spilling

# Distributed Execution and State Spilling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/propagator/top_checker_mixin.py](angr/analyses/propagator/top_checker_mixin.py)
- [angr/distributed/__init__.py](angr/distributed/__init__.py)
- [angr/distributed/server.py](angr/distributed/server.py)
- [angr/distributed/worker.py](angr/distributed/worker.py)
- [angr/engines/soot/statements/__init__.py](angr/engines/soot/statements/__init__.py)
- [angr/engines/soot/statements/switch.py](angr/engines/soot/statements/switch.py)
- [angr/exploration_techniques/bucketizer.py](angr/exploration_techniques/bucketizer.py)
- [angr/exploration_techniques/spiller.py](angr/exploration_techniques/spiller.py)
- [angr/exploration_techniques/spiller_db.py](angr/exploration_techniques/spiller_db.py)
- [angr/vaults.py](angr/vaults.py)

</details>



The distributed execution and state spilling subsystem provides the infrastructure for scaling symbolic execution across multiple processes or machines. This is achieved through the `angr.distributed` architecture, which uses a server-worker model, and the `Spiller` exploration technique, which manages the serialization and offloading of `SimState` objects to persistent storage.

## Distributed Architecture

The distributed execution framework in `angr/distributed/` allows for parallelized exploration of a binary's state space. It consists of a central `Server` that manages the shared state and multiple `Worker` instances that perform the actual symbolic execution.

### The Server and Worker Model

The `Server` class [angr/distributed/server.py:13-26]() acts as the orchestrator. It initializes the `Project`, manages the "spill yard" (disk storage for states), and maintains a database connection for state metadata. It spawns multiple `Worker` processes [angr/distributed/server.py:157-168]() and monitors their progress.

Each `Worker` [angr/distributed/worker.py:56-70]() runs in its own process. It initializes a `SimulationManager` and applies several key exploration techniques to coordinate with the rest of the cluster:
1.  **`Spiller`**: Handles the actual movement of states between memory and the persistent vault.
2.  **`ExplorationStatusNotifier`**: Monitors the `Server` state to gracefully stop exploration [angr/distributed/worker.py:37-45]().
3.  **`BadStatesDropper`**: Automatically serializes and removes non-active states (e.g., `deadended`, `errored`) to save memory [angr/distributed/worker.py:14-22]().

### Distributed Data Flow

The following diagram illustrates how the `Server` and `Worker` entities interact with the database and filesystem.

**Distributed System Entity Map**
```mermaid
graph TD
    subgraph "Distributed Server (server.py)"
        S["Server Class"]
        SV["server_state (multiprocessing.dict)"]
    end

    subgraph "Worker Process (worker.py)"
        W["Worker Class"]
        SM["SimulationManager"]
        SP["Spiller (ExplorationTechnique)"]
        BSD["BadStatesDropper"]
    end

    subgraph "Persistence Layer"
        DB[("PickledStatesDb (SQLAlchemy)")]
        SY["Spill Yard (VaultDirShelf)"]
    end

    S -->|spawns| W
    W --> SM
    SM -->|uses| SP
    SM -->|uses| BSD
    
    SP -->|records metadata| DB
    SP -->|serializes states| SY
    BSD -->|stores bad states| SY
    
    W -->|queries for jobs| DB
    W -->|loads states| SY
```
Sources: [angr/distributed/server.py:13-100](), [angr/distributed/worker.py:56-166](), [angr/exploration_techniques/spiller.py:141-195]()

## State Spilling and Serialization

State spilling is the process of moving `SimState` objects from memory to disk to prevent OOM (Out Of Memory) errors during deep symbolic exploration.

### The Spiller Technique

The `Spiller` [angr/exploration_techniques/spiller.py:141-161]() is an `ExplorationTechnique` that monitors the number of states in a stash. When the number of states exceeds `max`, it "spills" the lowest priority states.

*   **Staging**: States can first be moved to a `staging_stash` [angr/exploration_techniques/spiller.py:180-182]().
*   **Pickling**: When the staging limit is reached, states are serialized using a `Vault` and their metadata (ID and priority) is stored in a `states_collection` [angr/exploration_techniques/spiller.py:208-215]().
*   **Unpickling**: When the number of active states falls below `min`, the `Spiller` retrieves states from the vault to resume exploration [angr/exploration_techniques/spiller.py:196-203]().

### Vaults and Serialization

Serialization is handled by the `Vault` system [angr/vaults.py:56-60](). Unlike standard pickling, `Vault` is persistence-aware and performs deduplication of common objects like `claripy` ASTs to reduce the storage footprint.

| Class | Purpose | Source |
| :--- | :--- | :--- |
| `Vault` | Base class for persistence-aware serialization. | [angr/vaults.py:56]() |
| `VaultPickler` | Custom pickler that replaces deduplicated objects with persistent IDs. | [angr/vaults.py:24]() |
| `VaultUnpickler` | Custom unpickler that restores objects from persistent IDs. | [angr/vaults.py:47]() |
| `VaultDirShelf` | A vault implementation that stores objects in a directory using `shelve`. | [angr/vaults.py:288]() |

Sources: [angr/exploration_techniques/spiller.py:141-215](), [angr/vaults.py:1-100]()

## SpillerDB and Metadata Management

The `Spiller` requires a way to track states that have been written to disk. This is managed by classes inheriting from `PickledStatesBase`.

*   **`PickledStatesList`**: An in-memory list for single-process spilling [angr/exploration_techniques/spiller.py:45-51]().
*   **`PickledStatesDb`**: A SQLAlchemy-backed database for distributed spilling [angr/exploration_techniques/spiller.py:65-85]().

The `PickledStatesDb` uses the `PickledState` model to store state IDs, priorities, and their current stash [angr/exploration_techniques/spiller_db.py:13-20](). This allows any `Worker` in the distributed cluster to query the database and "claim" a state for further execution.

**Spilling Data Flow**
```mermaid
sequenceDiagram
    participant SM as SimulationManager
    participant SP as Spiller
    participant V as Vault
    participant DB as PickledStatesDb

    SM->>SP: step()
    Note over SP: active states > max
    SP->>V: store(state)
    V-->>SP: state_id
    SP->>DB: add(priority, state_id, stash="spilled")
    SP->>SM: drop_states(...)
    
    Note over SM: active states < min
    SM->>SP: successors()
    SP->>DB: pop_n(n)
    DB-->>SP: [(prio, state_id), ...]
    SP->>V: load(state_id)
    V-->>SP: state_object
    SP->>SM: add_to_active(state_object)
```
Sources: [angr/exploration_techniques/spiller.py:65-140](), [angr/exploration_techniques/spiller.py:196-215](), [angr/exploration_techniques/spiller_db.py:13-20]()

## Bucketizer: Managing State Explosion

The `Bucketizer` [angr/exploration_techniques/bucketizer.py:12-15]() is an exploration technique used to mitigate path explosion, specifically within loops. It implements "loop bucketization" by limiting the number of times a specific transition is followed.

### Implementation Details
The technique tracks transitions in `state.globals["transition"]` [angr/exploration_techniques/bucketizer.py:57-62](). For a given transition (usually defined by the destination address `succ.addr`), the `Bucketizer` only allows the transition to be followed if the number of times it has been seen is a power of 2 (i.e., $log_2(n)$ is an integer) [angr/exploration_techniques/bucketizer.py:93-94](). All other successor states are dropped.

This ensures that even in deep loops with many symbolic branches, the `SimulationManager` only retains a logarithmic number of paths, effectively pruning the state space while maintaining coverage of different loop iterations.

Sources: [angr/exploration_techniques/bucketizer.py:12-47](), [angr/exploration_techniques/bucketizer.py:79-95]()

---

# Page: Callable Interface and Concrete Emulator

# Callable Interface and Concrete Emulator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/ail_callable.py](angr/ail_callable.py)
- [angr/analyses/cfg/__init__.py](angr/analyses/cfg/__init__.py)
- [angr/analyses/decompiler/dephication/dephication_base.py](angr/analyses/decompiler/dephication/dephication_base.py)
- [angr/analyses/decompiler/dephication/graph_dephication.py](angr/analyses/decompiler/dephication/graph_dephication.py)
- [angr/analyses/decompiler/dephication/graph_rewriting.py](angr/analyses/decompiler/dephication/graph_rewriting.py)
- [angr/analyses/decompiler/dephication/graph_vvar_mapping.py](angr/analyses/decompiler/dephication/graph_vvar_mapping.py)
- [angr/analyses/decompiler/dephication/seqnode_dephication.py](angr/analyses/decompiler/dephication/seqnode_dephication.py)
- [angr/analyses/decompiler/expression_narrower.py](angr/analyses/decompiler/expression_narrower.py)
- [angr/analyses/deobfuscator/string_obf_finder.py](angr/analyses/deobfuscator/string_obf_finder.py)
- [angr/analyses/deobfuscator/string_obf_opt_passes.py](angr/analyses/deobfuscator/string_obf_opt_passes.py)
- [angr/analyses/outliner/__init__.py](angr/analyses/outliner/__init__.py)
- [angr/analyses/s_liveness.py](angr/analyses/s_liveness.py)
- [angr/callable.py](angr/callable.py)
- [angr/emulator.py](angr/emulator.py)
- [angr/engines/ail/__init__.py](angr/engines/ail/__init__.py)
- [angr/engines/ail/callstack.py](angr/engines/ail/callstack.py)
- [angr/engines/ail/engine_light.py](angr/engines/ail/engine_light.py)
- [angr/engines/ail/engine_successors.py](angr/engines/ail/engine_successors.py)
- [angr/engines/ail/setup.py](angr/engines/ail/setup.py)
- [angr/engines/icicle.py](angr/engines/icicle.py)
- [angr/misc/autoimport.py](angr/misc/autoimport.py)
- [angr/procedures/definitions/__init__.py](angr/procedures/definitions/__init__.py)
- [angr/procedures/procedure_dict.py](angr/procedures/procedure_dict.py)
- [angr/rustylib/icicle.pyi](angr/rustylib/icicle.pyi)
- [angr/sim_procedure.py](angr/sim_procedure.py)
- [native/angr/src/icicle.rs](native/angr/src/icicle.rs)
- [tests/analyses/decompiler/test_decompilation_notes.py](tests/analyses/decompiler/test_decompilation_notes.py)
- [tests/analyses/decompiler/test_outliner.py](tests/analyses/decompiler/test_outliner.py)
- [tests/analyses/test_string_obf_finder.py](tests/analyses/test_string_obf_finder.py)
- [tests/sim/test_ail_exec.py](tests/sim/test_ail_exec.py)
- [tests/sim/test_emulator.py](tests/sim/test_emulator.py)
- [tests/sim/test_icicle.py](tests/sim/test_icicle.py)

</details>



The Callable interface and the Concrete Emulator provide high-level, user-friendly abstractions for executing binary code. While `angr.Callable` allows binary functions to be treated as native Python functions using symbolic or concrete execution, the `Emulator` provides a wrapper around high-performance concrete backends (like Icicle) for rapid execution with support for breakpoints and hooks.

## Callable Interface

The `Callable` class allows a user to call a binary function as if it were a Python function. It handles the setup of the calling convention, argument placement, and result extraction automatically.

### angr.Callable
Defined in `angr/callable.py`, this class wraps a function address and provides a `__call__` method.

*   **Data Flow**:
    1.  **Initialization**: Takes a `Project`, address, and an optional `SimTypeFunction` prototype [angr/callable.py:25-39]().
    2.  **Argument Handling**: When called, it uses `SimCC.guess_prototype` to map Python arguments to the function's expected binary signature [angr/callable.py:85-87]().
    3.  **State Creation**: It uses `project.factory.call_state` to create a `SimState` initialized for the call [angr/callable.py:97-107]().
    4.  **Execution**: A `SimulationManager` runs the state until it reaches a "deadend" address (the return site) [angr/callable.py:109-111]().
    5.  **Result Extraction**: The return value is extracted from the resulting state using the calling convention's `return_val` method [angr/callable.py:88-92]().

### AILCallable
Defined in `angr/ail_callable.py`, `AILCallable` provides a similar interface but specifically for functions lifted to the **Ad-Hoc Intermediate Language (AIL)**. It utilizes the `SimEngineAILSimState` to execute AIL blocks instead of VEX or native code [angr/engines/ail/engine_light.py:34-46]().

### Call Mechanism Diagram
The following diagram illustrates how a Python call is translated into a binary execution state.

```mermaid
graph TD
    User["Python Script"] -->|__call__| CallObj["angr.Callable"]
    CallObj -->|guess_prototype| CC["SimCC (Calling Convention)"]
    CallObj -->|factory.call_state| State["SimState (Initial)"]
    State -->|simgr.run| SM["SimulationManager"]
    SM -->|Step| Engine["SimEngine (VEX/AIL/Icicle)"]
    Engine -->|Return| SM
    SM -->|deadended| ResultState["SimState (Final)"]
    ResultState -->|cc.return_val| Val["Python Result"]
```
Sources: [angr/callable.py:85-111](), [angr/sim_procedure.py:101-115]()

---

## Concrete Emulator

The `Emulator` class (defined in `angr/emulator.py`) provides a high-performance interface for concrete execution. It primarily wraps the `IcicleEngine` or `ConcreteEngine` to allow users to run code with debugger-like features.

### Icicle Engine Integration
The `IcicleEngine` (in `angr/engines/icicle.py`) leverages the **Icicle** emulator, which is a Rust-based P-Code emulator [angr/engines/icicle.py:38-56]().

*   **State Translation**: Before execution, the angr `SimState` (registers and memory) is synchronized into the Icicle VM [angr/engines/icicle.py:128-179]().
*   **Memory Mapping**: angr pages are mapped into Icicle's address space with corresponding permissions [angr/engines/icicle.py:167-175]().
*   **Execution Loop**: Icicle executes until it hits a breakpoint, a syscall, or an unmapped memory access [angr/engines/icicle.py:195-215]().
*   **Synchronization**: After execution, modified registers and memory are copied back to the angr `SimState` [angr/engines/icicle.py:220-250]().

### Breakpoints and Hooks
The `Emulator` class supports:
1.  **Breakpoints**: Linear addresses where execution should pause [angr/engines/icicle.py:66-67]().
2.  **SimProcedures**: If Icicle hits an address hooked by a `SimProcedure`, it exits to allow the heavy engine to process the procedure [angr/engines/icicle.py:181-182]().

### Emulator Entity Relationship
This diagram shows the relationship between the high-level Emulator and the underlying native components.

```mermaid
graph LR
    subgraph "Python Space"
        E["angr.emulator.Emulator"] --> IE["angr.engines.icicle.IcicleEngine"]
        IE --> HT["HeavyConcreteState"]
    end

    subgraph "Native Extension (rustylib)"
        IE --> IC["angr.rustylib.icicle.Icicle"]
        IC --> IVM["icicle_vm::cpu::Cpu"]
    end

    IVM -->|VmExit| IC
    IC -->|State Sync| HT
```
Sources: [angr/engines/icicle.py:38-56](), [native/angr/src/icicle.rs:43-66](), [angr/rustylib/icicle.pyi:1-20]()

---

## AIL Execution Engine

For analyses that operate on the Decompiler's IR, angr provides `SimEngineAILSimState` (in `angr/engines/ail/engine_light.py`).

| Component | Description |
| :--- | :--- |
| **SimEngineAILSimState** | A "light" engine that interprets AIL statements and expressions [angr/engines/ail/engine_light.py:34-46](). |
| **AILCallStack** | Manages virtual variable scopes and function frames during AIL emulation [angr/engines/ail/callstack.py:1-20](). |
| **VEXCCallExpression** | Handles complex VEX-style condition calculations (like x86 flags) within AIL [angr/engines/ail/engine_light.py:126-132](). |

### AIL Execution Data Flow
1.  **Lifting**: The engine uses a `lifter` (usually a `Clinic` instance) to convert a block address to AIL [angr/engines/ail/engine_light.py:88-92]().
2.  **Processing**: It iterates through `ailment.Block.statements` [angr/engines/ail/engine_light.py:180-184]().
3.  **Assignment**: Virtual variables are updated in the `AILCallStack` [angr/engines/ail/engine_light.py:54-70]().
4.  **Successors**: Jumps and Calls generate new `SimSuccessors` [angr/engines/ail/engine_light.py:148-179]().

Sources: [angr/engines/ail/engine_light.py:34-102](), [tests/sim/test_ail_exec.py:28-66]()

---

## Key Classes and Functions

| Class/Function | File Path | Role |
| :--- | :--- | :--- |
| `Callable` | `angr/callable.py` | Python-to-Binary function bridge. |
| `IcicleEngine` | `angr/engines/icicle.py` | Concrete execution using Icicle. |
| `SimProcedure` | `angr/sim_procedure.py` | Models library functions for the emulator [angr/sim_procedure.py:36-116](). |
| `SLiveness` | `angr/analyses/s_liveness.py` | Used by AIL engines to track variable lifetimes [angr/analyses/s_liveness.py:27-53](). |
| `VmExit` | `native/angr/src/icicle.rs` | Native enum for Icicle exit reasons (Breakpoint, Halt, etc.) [native/angr/src/icicle.rs:45-66](). |

Sources: [angr/callable.py:14-23](), [angr/engines/icicle.py:38-56](), [angr/sim_procedure.py:36-116](), [angr/analyses/s_liveness.py:27-53](), [native/angr/src/icicle.rs:43-66]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [angr/__init__.py](angr/__init__.py)
- [angr/ailment/__init__.py](angr/ailment/__init__.py)
- [angr/ailment/block.py](angr/ailment/block.py)
- [angr/ailment/block_walker.py](angr/ailment/block_walker.py)
- [angr/ailment/constant.py](angr/ailment/constant.py)
- [angr/ailment/converter_common.py](angr/ailment/converter_common.py)
- [angr/ailment/converter_pcode.py](angr/ailment/converter_pcode.py)
- [angr/ailment/converter_vex.py](angr/ailment/converter_vex.py)
- [angr/ailment/expression.py](angr/ailment/expression.py)
- [angr/ailment/manager.py](angr/ailment/manager.py)
- [angr/ailment/statement.py](angr/ailment/statement.py)
- [angr/ailment/tagged_object.py](angr/ailment/tagged_object.py)
- [angr/ailment/utils.py](angr/ailment/utils.py)
- [angr/analyses/cfg/cfg_base.py](angr/analyses/cfg/cfg_base.py)
- [angr/analyses/cfg/cfg_fast.py](angr/analyses/cfg/cfg_fast.py)
- [angr/analyses/cfg/indirect_jump_resolvers/jumptable.py](angr/analyses/cfg/indirect_jump_resolvers/jumptable.py)
- [angr/analyses/congruency_check.py](angr/analyses/congruency_check.py)
- [angr/analyses/decompiler/clinic.py](angr/analyses/decompiler/clinic.py)
- [angr/analyses/decompiler/decompilation_options.py](angr/analyses/decompiler/decompilation_options.py)
- [angr/analyses/decompiler/decompiler.py](angr/analyses/decompiler/decompiler.py)
- [angr/analyses/decompiler/structured_codegen/c.py](angr/analyses/decompiler/structured_codegen/c.py)
- [angr/analyses/decompiler/structured_codegen/rust.py](angr/analyses/decompiler/structured_codegen/rust.py)
- [angr/analyses/reaching_definitions/dep_graph.py](angr/analyses/reaching_definitions/dep_graph.py)
- [angr/analyses/reaching_definitions/engine_ail.py](angr/analyses/reaching_definitions/engine_ail.py)
- [angr/analyses/reaching_definitions/engine_vex.py](angr/analyses/reaching_definitions/engine_vex.py)
- [angr/analyses/reaching_definitions/function_handler.py](angr/analyses/reaching_definitions/function_handler.py)
- [angr/analyses/reaching_definitions/rd_state.py](angr/analyses/reaching_definitions/rd_state.py)
- [angr/analyses/reaching_definitions/reaching_definitions.py](angr/analyses/reaching_definitions/reaching_definitions.py)
- [angr/blade.py](angr/blade.py)
- [angr/calling_conventions.py](angr/calling_conventions.py)
- [angr/code_location.py](angr/code_location.py)
- [angr/codenode.py](angr/codenode.py)
- [angr/engines/light/engine.py](angr/engines/light/engine.py)
- [angr/engines/unicorn.py](angr/engines/unicorn.py)
- [angr/exploration_techniques/slicecutor.py](angr/exploration_techniques/slicecutor.py)
- [angr/exploration_techniques/tracer.py](angr/exploration_techniques/tracer.py)
- [angr/knowledge_plugins/cfg/__init__.py](angr/knowledge_plugins/cfg/__init__.py)
- [angr/knowledge_plugins/cfg/indirect_jump.py](angr/knowledge_plugins/cfg/indirect_jump.py)
- [angr/knowledge_plugins/functions/function.py](angr/knowledge_plugins/functions/function.py)
- [angr/knowledge_plugins/functions/function_manager.py](angr/knowledge_plugins/functions/function_manager.py)
- [angr/knowledge_plugins/key_definitions/atoms.py](angr/knowledge_plugins/key_definitions/atoms.py)
- [angr/knowledge_plugins/key_definitions/definition.py](angr/knowledge_plugins/key_definitions/definition.py)
- [angr/knowledge_plugins/key_definitions/live_definitions.py](angr/knowledge_plugins/key_definitions/live_definitions.py)
- [angr/knowledge_plugins/key_definitions/undefined.py](angr/knowledge_plugins/key_definitions/undefined.py)
- [angr/procedures/definitions/common/glibc.json](angr/procedures/definitions/common/glibc.json)
- [angr/procedures/definitions/glibc_decls.txt](angr/procedures/definitions/glibc_decls.txt)
- [angr/procedures/definitions/parse_glibc.py](angr/procedures/definitions/parse_glibc.py)
- [angr/rust/mixins/cfa_mixin.py](angr/rust/mixins/cfa_mixin.py)
- [angr/rust/mixins/dfa_mixin.py](angr/rust/mixins/dfa_mixin.py)
- [angr/rust/mixins/srda_mixin.py](angr/rust/mixins/srda_mixin.py)
- [angr/rust/optimization_passes/__init__.py](angr/rust/optimization_passes/__init__.py)
- [angr/rust/optimization_passes/alloc_simplifier.py](angr/rust/optimization_passes/alloc_simplifier.py)
- [angr/rust/optimization_passes/base.py](angr/rust/optimization_passes/base.py)
- [angr/rust/optimization_passes/cleanup_code_remover.py](angr/rust/optimization_passes/cleanup_code_remover.py)
- [angr/rust/optimization_passes/combo_register_rewriter.py](angr/rust/optimization_passes/combo_register_rewriter.py)
- [angr/rust/optimization_passes/function_prototype_inference.py](angr/rust/optimization_passes/function_prototype_inference.py)
- [angr/rust/optimization_passes/struct_instantiation_simplifier.py](angr/rust/optimization_passes/struct_instantiation_simplifier.py)
- [angr/rust/optimization_passes/type_corrector.py](angr/rust/optimization_passes/type_corrector.py)
- [angr/rust/optimization_passes/utils.py](angr/rust/optimization_passes/utils.py)
- [angr/rust/sim_type.py](angr/rust/sim_type.py)
- [angr/sim_options.py](angr/sim_options.py)
- [angr/sim_type.py](angr/sim_type.py)
- [angr/slicer.py](angr/slicer.py)
- [angr/state_plugins/preconstrainer.py](angr/state_plugins/preconstrainer.py)
- [angr/state_plugins/solver.py](angr/state_plugins/solver.py)
- [angr/state_plugins/unicorn_engine.py](angr/state_plugins/unicorn_engine.py)
- [angr/state_plugins/view.py](angr/state_plugins/view.py)
- [angr/storage/memory_mixins/paged_memory/pages/multi_values.py](angr/storage/memory_mixins/paged_memory/pages/multi_values.py)
- [angr/storage/memory_mixins/regioned_memory/__init__.py](angr/storage/memory_mixins/regioned_memory/__init__.py)
- [angr/storage/memory_mixins/regioned_memory/regioned_memory_mixin.py](angr/storage/memory_mixins/regioned_memory/regioned_memory_mixin.py)
- [angr/storage/memory_object.py](angr/storage/memory_object.py)
- [angr/utils/library.py](angr/utils/library.py)
- [angr/utils/types.py](angr/utils/types.py)
- [binaries/FakeCrypt](binaries/FakeCrypt)
- [binaries/FakeCrypt-stripped](binaries/FakeCrypt-stripped)
- [demo.py](demo.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [tests/ailment/test_irsb.py](tests/ailment/test_irsb.py)
- [tests/analyses/cfg/test_jumptables.py](tests/analyses/cfg/test_jumptables.py)
- [tests/analyses/decompiler/test_decompiler.py](tests/analyses/decompiler/test_decompiler.py)
- [tests/analyses/reaching_definitions/test_dep_graph.py](tests/analyses/reaching_definitions/test_dep_graph.py)
- [tests/analyses/reaching_definitions/test_reachingdefinitions.py](tests/analyses/reaching_definitions/test_reachingdefinitions.py)
- [tests/knowledge_plugins/key_definitions/test_atoms.py](tests/knowledge_plugins/key_definitions/test_atoms.py)
- [tests/test_calling_conventions.py](tests/test_calling_conventions.py)
- [tests/types/test_simtypefunction.py](tests/types/test_simtypefunction.py)
- [tests/types/test_types.py](tests/types/test_types.py)
- [uv.lock](uv.lock)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used within the angr and Oxidizer projects. It serves as a bridge between high-level reverse engineering concepts and their specific implementations in the Python and Rust source code.

## Core Framework Terms

### Project
The top-level object representing a binary and its analysis environment. It serves as the entry point for most angr operations, managing the loader (CLE), the factory for creating states/blocks, and the knowledge base.
*   **Implementation:** `angr.Project` in [angr/project.py:1-100]().
*   **Data Flow:** Initialized with a file path; uses `cle.Loader` to map the binary into memory.

### SimState
A snapshot of a program's CPU, memory, and operating system state at a specific point in execution. It includes plugins for symbolic solvers, registers, and memory.
*   **Implementation:** `angr.SimState` in [angr/sim_state.py:1-175]().
*   **Key Plugins:** `state.solver` (Claripy integration), `state.regs` (Register access), `state.mem` (Memory access).

### SimulationManager
The primary interface for managing sets of `SimState` objects, referred to as "stashes" (e.g., `active`, `deadended`, `errored`). It applies `ExplorationTechniques` to guide symbolic execution.
*   **Implementation:** `angr.SimulationManager` in [angr/sim_manager.py:1-166]().

---

## Analysis & Decompilation Terms

### AIL (Ad-hoc Intermediate Language)
A high-level intermediate representation designed for decompilation. Unlike VEX (which is side-effect-free and low-level), AIL supports complex expressions and statements that resemble high-level language constructs.
*   **Implementation:** `angr.ailment.Block` in [angr/ailment/block.py:1-50](), `Statement` in [angr/ailment/statement.py:1-100](), and `Expression` in [angr/ailment/expression.py:1-100]().
*   **Converters:** VEX to AIL conversion is handled by `VEXToAILConverter` [angr/ailment/converter_vex.py:1-100]().

### Clinic
 the primary analysis engine for AIL-to-AIL transformations. It handles SSA (Static Single Assignment) transformation, constant propagation, and dead code elimination.
*   **Implementation:** `angr.analyses.decompiler.clinic.Clinic` in [angr/analyses/decompiler/clinic.py:141-190]().
*   **Stages:** Includes `SSA_LEVEL0_TRANSFORMATION`, `CONSTANT_PROPAGATION`, and `RECOVER_VARIABLES` [angr/analyses/decompiler/clinic.py:118-138]().

### CFG (Control Flow Graph)
A representation of all paths that might be traversed through a program during execution. angr provides two main versions: `CFGFast` (static, based on recursive disassembly) and `CFGEmulated` (dynamic, based on symbolic execution).
*   **Implementation:** `CFGFast` in [angr/analyses/cfg/cfg_fast.py:64-135]() and `CFGBase` in [angr/analyses/cfg/cfg_base.py:65-93]().

### RDA (Reaching Definitions Analysis)
A data-flow analysis that determines which "definitions" (writes to registers or memory) may reach a particular point in the code. This is foundational for AIL optimizations and variable recovery.
*   **Implementation:** `ReachingDefinitionsAnalysis` in [angr/analyses/reaching_definitions/reaching_definitions.py:1-100]().
*   **Core Entities:** `Atom` (storage location), `Definition` (the act of writing), and `LiveDefinitions` (state of definitions at a point) [angr/analyses/decompiler/clinic.py:22-23]().

---

## Oxidizer & Rust-Specific Terms

### Fat Pointer
A pointer in Rust that carries additional metadata, such as the length of a slice or a vtable pointer for a trait object.
*   **Implementation:** Handled within `RustSimType` extensions and specific optimization passes like `AllocSimplifier` [angr/rust/optimization_passes/alloc_simplifier.py:1-50]().

### rustylib
A native Rust extension for angr that provides high-performance implementations of critical data structures and analyses.
*   **Implementation:** Located in `native/angr/` and exposed via `angr.rustylib` [pyproject.toml:98-102]().
*   **Components:** Includes `SegmentList` used for fast CFG recovery [angr/analyses/cfg/cfg_fast.py:48]().

### Typehoon
A constraint-based type inference system used to recover high-level types (structs, enums, unions) from binary code. Oxidizer extends this for Rust-specific ADTs (Algebraic Data Types).
*   **Implementation:** `Typehoon` in [angr/analyses/decompiler/clinic.py:78](); Rust extensions in `angr.rust.typehoon`.

---

## Code Entity Mapping Diagrams

### Decompiler Pipeline Data Flow
This diagram bridges the conceptual "Decompilation Pipeline" to the specific Python classes and IRs used in the code.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Binary["Binary File"]
        VEX["VEX IR (Low Level)"]
        AIL["AIL IR (High Level)"]
        C_Code["Pseudocode (C/Rust)"]
    end

    subgraph "Code Entity Space"
        Project["angr.Project"]
        Lifter["angr.engines.vex.lifter"]
        Converter["angr.ailment.VEXToAILConverter"]
        Clinic["angr.analyses.decompiler.clinic.Clinic"]
        CodeGen["angr.analyses.decompiler.structured_codegen.c.CStructuredCodeGenerator"]
        RustCodeGen["angr.analyses.decompiler.structured_codegen.rust.RustStructuredCodeGenerator"]
    end

    Binary --> Project
    Project --> Lifter
    Lifter --> VEX
    VEX --> Converter
    Converter --> AIL
    AIL --> Clinic
    Clinic --> CodeGen
    Clinic --> RustCodeGen
    CodeGen --> C_Code
    RustCodeGen --> C_Code
```
**Sources:** [angr/project.py:1-100](), [angr/ailment/converter_vex.py:1-50](), [angr/analyses/decompiler/clinic.py:141-190](), [angr/analyses/decompiler/structured_codegen/c.py:1-50](), [angr/analyses/decompiler/structured_codegen/rust.py:1-50]().

### SimState Composition
This diagram shows how a `SimState` is composed of various plugins and how they map to specific files.

```mermaid
graph LR
    subgraph "SimState"
        State["angr.SimState"]
    end

    subgraph "Plugins (Code Entities)"
        Solver["angr.state_plugins.solver.SimSolver"]
        Memory["angr.storage.memory_mixins.RegionMemory"]
        Registers["angr.state_plugins.SimStatePlugin (regs)"]
        Unicorn["angr.state_plugins.unicorn_engine.SimEngineUnicorn"]
    end

    State --> Solver
    State --> Memory
    State --> Registers
    State --> Unicorn
```
**Sources:** [angr/sim_state.py:1-175](), [angr/state_plugins/solver.py:1-100](), [angr/state_plugins/unicorn_engine.py:1-50](), [angr/storage/memory_mixins/regioned_memory/regioned_memory_mixin.py:1-50]().

---

## Abbreviations Table

| Abbreviation | Full Term | Context / Code Pointer |
| :--- | :--- | :--- |
| **ABI** | Abstract Binary Interface | Handled by `SimCC` classes in [angr/calling_conventions.py:177](). |
| **ADT** | Algebraic Data Type | Rust enums/structs; inferred by `RustTypehoon`. |
| **CLE** | CLE Loads Everything | The binary loader used by `angr.Project` [angr/project.py:53](). |
| **IRSB** | Intermediate Representation Super Block | A basic block in VEX IR [angr/analyses/cfg/cfg_fast.py:58](). |
| **SSA** | Static Single Assignment | IR form where every variable is assigned exactly once [angr/analyses/decompiler/clinic.py:66](). |
| **VSA** | Value Set Analysis | Abstract interpretation used in `CFGEmulated`. |

**Sources:** [angr/project.py:1-100](), [angr/calling_conventions.py:1-177](), [angr/analyses/decompiler/clinic.py:1-100](), [angr/analyses/cfg/cfg_fast.py:1-100]().