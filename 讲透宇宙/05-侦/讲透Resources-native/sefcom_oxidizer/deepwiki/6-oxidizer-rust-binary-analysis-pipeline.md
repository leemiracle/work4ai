<!-- source: DeepWiki mcp.deepwiki.com · repo sefcom/oxidizer · page 6 Oxidizer: Rust Binary Analysis Pipeline · fetched 2026-11-16 -->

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

