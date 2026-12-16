<!-- source: DeepWiki mcp.deepwiki.com · repo sefcom/oxidizer · page 5 Decompiler Pipeline · fetched 2026-11-16 -->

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

