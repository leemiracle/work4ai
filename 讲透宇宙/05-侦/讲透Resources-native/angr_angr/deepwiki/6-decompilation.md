<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · page 6 Decompilation · fetched 2026-11-16 -->

# Decompilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/decompiler/ail_simplifier.py](angr/analyses/decompiler/ail_simplifier.py)
- [angr/analyses/decompiler/block_simplifier.py](angr/analyses/decompiler/block_simplifier.py)
- [angr/analyses/decompiler/clinic.py](angr/analyses/decompiler/clinic.py)
- [angr/analyses/decompiler/decompilation_options.py](angr/analyses/decompiler/decompilation_options.py)
- [angr/analyses/decompiler/decompiler.py](angr/analyses/decompiler/decompiler.py)
- [angr/analyses/decompiler/optimization_passes/optimization_pass.py](angr/analyses/decompiler/optimization_passes/optimization_pass.py)
- [angr/analyses/decompiler/structured_codegen/c.py](angr/analyses/decompiler/structured_codegen/c.py)
- [tests/analyses/decompiler/test_decompiler.py](tests/analyses/decompiler/test_decompiler.py)

</details>



The Decompilation system is angr's framework for converting binary code into readable C-like pseudocode. This page covers the complete decompilation pipeline from binary instructions to structured pseudocode output. For information about the intermediate representation used internally, see [AIL: Angr Intermediate Language](#6.2). For details about individual transformation stages, see [Clinic: AIL Transformation Pipeline](#6.3) and [Control Flow Structuring](#6.4).

## Purpose and Scope

Decompilation transforms machine code into high-level pseudocode through a multi-stage pipeline involving intermediate representations, static analysis, optimization passes, variable recovery, control flow structuring, and C code generation. The system is designed to be modular, allowing different structuring algorithms and optimization strategies to be applied based on the target binary characteristics.

## Decompilation Pipeline Architecture

The decompilation process consists of five major phases executed sequentially:

```mermaid
graph TB
    subgraph "Input"
        Binary["Binary Function<br/>Machine Code Blocks"]
        CFG["CFG (Control Flow Graph)<br/>Function.graph"]
    end

    subgraph "Phase 1: IR Conversion"
        VEXLifter["VEX Lifter<br/>pyvex.IRSB"]
        VEXToAIL["VEXIRSBConverter<br/>→ ailment.Block"]
        PCODELifter["P-code Lifter<br/>pypcode"]
        PCODEToAIL["PCodeIRSBConverter<br/>→ ailment.Block"]
    end

    subgraph "Phase 2: Clinic (AIL Transformation)"
        SSA0["SSA Level 0<br/>Registers"]
        ConstProp["Constant Propagation<br/>SPropagatorAnalysis"]
        CallSites["Callsite Maker<br/>CallSiteMaker"]
        SSA1["SSA Level 1<br/>Stack Variables"]
        VarRecovery["Variable Recovery<br/>VariableRecoveryFast"]
        OptPasses["Optimization Passes<br/>~40 passes"]
    end

    subgraph "Phase 3: Region Identification"
        RegionID["RegionIdentifier<br/>GraphRegion trees"]
    end

    subgraph "Phase 4: Structuring"
        Structurer["RecursiveStructurer<br/>Phoenix/DREAM/SAILR"]
        CondProc["ConditionProcessor<br/>Claripy AST"]
    end

    subgraph "Phase 5: Code Generation"
        CodeGen["CStructuredCodeGenerator<br/>C AST"]
        LLMRefine["LLMClient<br/>Optional refinement"]
    end

    subgraph "Output"
        Pseudocode["C Pseudocode<br/>codegen.text"]
    end

    Binary --> VEXLifter
    Binary --> PCODELifter
    VEXLifter --> VEXToAIL
    PCODELifter --> PCODEToAIL
    CFG --> VEXToAIL
    CFG --> PCODEToAIL

    VEXToAIL --> SSA0
    PCODEToAIL --> SSA0
    SSA0 --> ConstProp
    ConstProp --> CallSites
    CallSites --> SSA1
    SSA1 --> VarRecovery
    VarRecovery --> OptPasses

    OptPasses --> RegionID
    RegionID --> Structurer
    Structurer --> CondProc
    CondProc --> Structurer

    Structurer --> CodeGen
    CodeGen --> LLMRefine
    LLMRefine --> Pseudocode
```

**Sources**: [angr/analyses/decompiler/decompiler.py:48-198](), [angr/analyses/decompiler/clinic.py:126-284]()

## Entry Point: Decompiler Analysis

The `Decompiler` class serves as the main entry point for decompilation. It orchestrates the entire pipeline and manages caching, error handling, and configuration.

### Basic Usage

```python
# Decompile a single function
dec = project.analyses.Decompiler(
    func,                    # Function object
    cfg=cfg.model,           # CFG model
    options=[(opt, value)],  # Decompilation options
    preset="default"         # Optimization preset
)
print(dec.codegen.text)      # Generated pseudocode
```

### Key Components

| Component | Type | Purpose |
|-----------|------|---------|
| `func` | `Function` | Target function to decompile |
| `cfg` | `CFGModel` | Control flow graph for analysis |
| `clinic` | `Clinic` | AIL transformation pipeline result |
| `codegen` | `CStructuredCodeGenerator` | C code generator and output |
| `region_identifier` | `RegionIdentifier` | Control flow region tree |
| `cache` | `DecompilationCache` | Cached intermediate results |

The decompiler supports multiple presets (`"basic"`, `"default"`, `"full"`) which determine the optimization passes applied during transformation. For details, see [Decompilation Options and Caching](#6.7).

**Sources**: [angr/analyses/decompiler/decompiler.py:48-198](), [angr/analyses/decompiler/decompiler.py:220-331]()

## Phase 1: VEX/P-code to AIL Conversion

Binary blocks are first lifted to VEX IR (or P-code for certain architectures), then converted to AIL blocks. This phase handles architecture-specific details and normalizes the representation.

```mermaid
graph LR
    subgraph "Binary Representation"
        MachineCode["Machine Code<br/>x86, ARM, MIPS, etc."]
    end

    subgraph "Low-Level IR"
        VEX["VEX IR<br/>pyvex.IRSB<br/>Temporaries, Registers"]
        PCode["P-code<br/>pypcode<br/>Ghidra IR"]
    end

    subgraph "AIL Conversion"
        VEXConv["VEXIRSBConverter<br/>_convert_all()"]
        PCodeConv["PCodeIRSBConverter"]
    end

    subgraph "AIL Blocks"
        AILBlock["ailment.Block<br/>Statements:<br/>Assignment, Store<br/>Jump, Call, Return<br/>Expressions:<br/>VirtualVariable<br/>BinaryOp, Load"]
    end

    MachineCode -->|"x86, ARM, etc."| VEX
    MachineCode -->|"P-code archs"| PCode
    VEX --> VEXConv
    PCode --> PCodeConv
    VEXConv --> AILBlock
    PCodeConv --> AILBlock
```

AIL blocks maintain statement-level granularity with strongly-typed expressions and explicit virtual variables (`VirtualVariable`) instead of VEX temporaries. For details, see [AIL: Angr Intermediate Language](#6.2).

**Sources**: [angr/analyses/decompiler/clinic.py:349-370](), [angr/analyses/decompiler/clinic.py:133-173]()

## Phase 2: Clinic - AIL Transformation Pipeline

The `Clinic` analysis performs extensive transformations on the AIL graph through multiple stages. This is the most complex phase of decompilation.

### Clinic Stages

The pipeline progresses through distinct stages defined by `ClinicStage`:

```mermaid
graph TD
    Init["INITIALIZATION<br/>Graph Setup"]
    AILConv["AIL_GRAPH_CONVERSION<br/>Block simplification"]
    RetSites["MAKE_RETURN_SITES<br/>ReturnMaker"]
    ArgList["MAKE_ARGUMENT_LIST<br/>Function arguments"]
    StackPtr["TRACK_STACK_POINTERS<br/>StackPointerTracker"]
    ConstProp["CONSTANT_PROPAGATION<br/>SPropagatorAnalysis"]
    CallSites["MAKE_CALLSITES<br/>CallSiteMaker"]
    PostCall["POST_CALLSITES<br/>Simplifications"]
    PreSSA0["PRE_SSA_LEVEL0_FIXUPS<br/>Graph fixes"]
    SSA0["SSA_LEVEL0_TRANSFORMATION<br/>Ssailification (registers)"]
    PreSSA1["PRE_SSA_LEVEL1_SIMPLIFICATIONS<br/>Block & function simplification"]
    SSA1["SSA_LEVEL1_TRANSFORMATION<br/>Ssailification (memory)"]
    PostSSA1["POST_SSA_LEVEL1_SIMPLIFICATIONS<br/>Final optimizations"]
    VarRec["RECOVER_VARIABLES<br/>VariableRecoveryFast"]
    SemNaming["SEMANTIC_VARIABLE_NAMING<br/>SemanticNamingOrchestrator"]
    Externs["COLLECT_EXTERNS<br/>Global variables"]

    Init --> AILConv
    AILConv --> RetSites
    RetSites --> ArgList
    ArgList --> StackPtr
    StackPtr --> PreSSA0
    PreSSA0 --> SSA0
    SSA0 --> ConstProp
    ConstProp --> CallSites
    CallSites --> PostCall
    PostCall --> PreSSA1
    PreSSA1 --> SSA1
    SSA1 --> PostSSA1
    PostSSA1 --> VarRec
    VarRec --> SemNaming
    SemNaming --> Externs
```

**Sources**: [angr/analyses/decompiler/clinic.py:178-199](), [angr/analyses/decompiler/clinic.py:593-614]()

### Key Clinic Operations

| Stage | Primary Analysis | Purpose |
|-------|-----------------|---------|
| SSA Level 0 | `Ssailification` | Convert register uses to SSA form with phi variables |
| SSA Level 1 | `Ssailification` | Convert stack variable uses to SSA form |
| Constant Propagation | `SPropagatorAnalysis` | Propagate constants and simplify expressions |
| Callsite Making | `CallSiteMaker` | Identify function call arguments and returns |
| Variable Recovery | `VariableRecoveryFast` | Determine variable types and unify related uses |
| Simplification | `AILSimplifier` | Fold expressions, remove dead code, unify variables |

For details, see [Clinic: AIL Transformation Pipeline](#6.3).

**Sources**: [angr/analyses/decompiler/clinic.py:126-284](), [angr/analyses/decompiler/ail_simplifier.py:157-212]()

## Phase 3: Region Identification

The `RegionIdentifier` recursively identifies single-entry-single-exit control flow regions, creating a tree of `GraphRegion` objects.

```mermaid
graph TB
    subgraph "Input: AIL Graph"
        AILGraph["networkx.DiGraph<br/>Nodes: ailment.Block<br/>Edges: Control flow"]
    end

    subgraph "Region Identification"
        RegionID["RegionIdentifier"]
        SuperGraph["_make_supergraph()<br/>Merge trivial nodes"]
        LoopDetect["_find_loops()<br/>dfs_back_edges"]
        RegionMake["_make_regions()<br/>Recursive identification"]
    end

    subgraph "Region Tree"
        GraphRegion["GraphRegion<br/>head: Block<br/>graph: DiGraph<br/>successors: Set<br/>cyclic: bool"]
        Nested["Nested GraphRegions<br/>Recursive structure"]
    end

    AILGraph --> RegionID
    RegionID --> SuperGraph
    SuperGraph --> LoopDetect
    LoopDetect --> RegionMake
    RegionMake --> GraphRegion
    GraphRegion --> Nested
```

Each `GraphRegion` contains:
- `head`: Entry node
- `graph`: Subgraph of region nodes (may include nested regions)
- `successors`: Successor nodes outside the region
- `cyclic`: Whether region contains loops

**Sources**: [angr/analyses/decompiler/region_identifier.py:36-124](), [angr/analyses/decompiler/graph_region.py:16-56]()

## Phase 4: Control Flow Structuring

Structuring converts the region tree into structured control flow constructs (if/else, while, switch-case) using algorithms like Phoenix or SAILR.

### Structuring Algorithms

| Algorithm | Class | Strategy | Strengths |
|-----------|-------|----------|-----------|
| **Phoenix** | `PhoenixStructurer` | Schema-based pattern matching | Fast, handles complex switch-cases |
| **DREAM** | `DREAMStructurer` | Dominance and refinement | Academic baseline |
| **SAILR** | `SAILRStructurer` | Extends Phoenix with improvements | Best overall results, default |

For details, see [Control Flow Structuring](#6.4).

**Sources**: [angr/analyses/decompiler/structuring/recursive_structurer.py:1-207](), [angr/analyses/decompiler/structuring/phoenix.py:93-163]()

## Phase 5: Code Generation

The `CStructuredCodeGenerator` traverses the structured node tree and generates C pseudocode.

```mermaid
graph TB
    subgraph "Input: Structured Nodes"
        StructNodes["SequenceNode root<br/>Nested structure"]
    end

    subgraph "Code Generator"
        CGen["CStructuredCodeGenerator"]
        Visitor["SequenceWalker<br/>Recursive traversal"]
    end

    subgraph "C Constructs"
        CFunc["CFunction<br/>Header, local vars"]
        CStmt["CStatements<br/>CAssignment, CIf<br/>CWhile, CSwitch"]
        CExpr["CExpressions<br/>CVariable, CBinaryOp<br/>CConstant, CCall"]
    end

    subgraph "Output"
        Text["C Pseudocode Text<br/>codegen.text"]
        Mapping["Position Mappings<br/>pos_to_node<br/>pos_to_addr"]
    end

    StructNodes --> CGen
    CGen --> Visitor
    Visitor --> CFunc
    CFunc --> CStmt
    CStmt --> CExpr
    CFunc --> Text
    Text --> Mapping
```

For details, see [Code Generation](#6.5).

**Sources**: [angr/analyses/decompiler/structured_codegen/c.py:392-714](), [angr/analyses/decompiler/structured_codegen/c.py:716-1650]()

## LLM Integration for Code Refinement

The decompiler can optionally use Large Language Models via `LLMClient` to refine variable and function names for improved readability.

```mermaid
graph LR
    subgraph "Decompilation Result"
        InitCode["Initial Pseudocode<br/>Generic names:<br/>v0, v1, a0"]
    end

    subgraph "LLM Integration"
        LLMClient["LLMClient<br/>llm_client.py"]
        Provider["LLM Provider<br/>OpenAI/Anthropic<br/>Ollama/Local"]
    end

    subgraph "Refinement"
        VarNaming["Variable Renaming<br/>Context-aware names"]
        FuncNaming["Function Renaming<br/>Purpose-based names"]
    end

    subgraph "Output"
        RefinedCode["Refined Pseudocode<br/>Meaningful names:<br/>buffer, count, result"]
    end

    InitCode --> LLMClient
    LLMClient --> Provider
    Provider --> VarNaming
    Provider --> FuncNaming
    VarNaming --> RefinedCode
    FuncNaming --> RefinedCode
```

LLM refinement is enabled with the `llm` option and requires the `pydantic-ai` dependency. For details, see [LLM Integration for Decompilation](#6.6).

**Sources**: [angr/llm_client.py:1-50](), [pyproject.toml:59-59]()

## Decompilation Configuration

The decompiler accepts numerous configuration options via the `options` parameter and preset selection. These options are defined by `DecompilationOption` objects and control various aspects of the decompilation process, from graph simplification to output display. For details, see [Decompilation Options and Caching](#6.7).

**Sources**: [angr/analyses/decompiler/decompilation_options.py:48-231](), [angr/analyses/decompiler/decompiler.py:56-87]()

---

