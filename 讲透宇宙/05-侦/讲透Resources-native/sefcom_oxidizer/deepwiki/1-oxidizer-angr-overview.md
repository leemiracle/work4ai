<!-- source: DeepWiki mcp.deepwiki.com · repo sefcom/oxidizer · page 1 Oxidizer / angr Overview · fetched 2026-11-16 -->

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

