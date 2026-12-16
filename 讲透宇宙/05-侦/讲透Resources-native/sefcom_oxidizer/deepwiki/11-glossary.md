<!-- source: DeepWiki mcp.deepwiki.com · repo sefcom/oxidizer · page 11 Glossary · fetched 2026-11-16 -->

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