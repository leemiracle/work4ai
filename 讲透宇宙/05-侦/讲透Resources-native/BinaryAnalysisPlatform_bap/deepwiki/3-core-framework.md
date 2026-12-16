<!-- source: DeepWiki mcp.deepwiki.com · repo BinaryAnalysisPlatform/bap · page 3 Core Framework · fetched 2026-11-16 -->

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/bap/bap.mli](lib/bap/bap.mli)
- [lib/bap/bap_project.ml](lib/bap/bap_project.ml)
- [lib/bap/bap_project.mli](lib/bap/bap_project.mli)
- [lib/bap_image/bap_image.ml](lib/bap_image/bap_image.ml)
- [lib/bap_image/bap_image.mli](lib/bap_image/bap_image.mli)
- [lib/bap_llvm/bap_llvm_loader.ml](lib/bap_llvm/bap_llvm_loader.ml)
- [lib/bap_types/bap_core_theory_bil_parser.ml](lib/bap_types/bap_core_theory_bil_parser.ml)
- [lib/bap_types/bap_core_theory_bil_parser.mli](lib/bap_types/bap_core_theory_bil_parser.mli)
- [lib/knowledge/bap_knowledge.ml](lib/knowledge/bap_knowledge.ml)
- [lib/knowledge/bap_knowledge.mli](lib/knowledge/bap_knowledge.mli)
- [oasis/bap-std](oasis/bap-std)
- [plugins/bil/bil_lifter.ml](plugins/bil/bil_lifter.ml)
- [plugins/bil/bil_semantics.mli](plugins/bil/bil_semantics.mli)
- [plugins/relocatable/rel_symbolizer.ml](plugins/relocatable/rel_symbolizer.ml)

</details>



The Core Framework forms the foundation of BAP's architecture, providing the essential abstractions and infrastructure that all other components depend on. This framework consists of three main pillars: the Standard Library with its layered architecture, the Project Management system that orchestrates analysis workflows, and the Knowledge Base that maintains consistent program facts and reasoning capabilities.

For information about specific analysis algorithms and microexecution, see [Analysis Frameworks](#6). For details about architecture-specific support, see [Architecture Support](#7). For plugin development and extensibility, see [Plugin System](#8).

## Architecture Overview

BAP's core framework implements a layered architecture where each layer builds upon the previous one, with the Project system serving as the primary orchestrator:

```mermaid
graph TB
    subgraph "Project Management Layer"
        Project["Project"]
        Input["Input"]
        State["State"]
        Pass["Pass System"]
    end
    
    subgraph "Knowledge Base"
        KB_Core["Knowledge.t"]
        KB_Domain["Domain"]
        KB_Agent["Agent"]
        KB_Slots["Slots & Properties"]
    end
    
    subgraph "Core Theory"
        Theory_Core["Theory.Core"]
        Theory_Target["Theory.Target"]
        Theory_Semantics["Theory.Semantics"]
        Theory_Label["Theory.Label"]
    end
    
    subgraph "Foundation Layers"
        Semantic["Semantic Analysis<br/>(BIR, Terms)"]
        Disasm["Disassembly<br/>(CFG, Blocks, Instructions)"]
        Memory["Memory Model<br/>(Image, Memmap, Table)"]
        Foundation["Foundation Library<br/>(BIL, Value, Dict, Vector)"]
    end
    
    Project --> KB_Core
    Project --> Theory_Core
    Project --> Semantic
    
    KB_Core --> KB_Domain
    KB_Core --> KB_Agent
    KB_Core --> KB_Slots
    
    Theory_Core --> Theory_Target
    Theory_Core --> Theory_Semantics
    Theory_Core --> Theory_Label
    
    Semantic --> Disasm
    Disasm --> Memory
    Memory --> Foundation
    
    State --> Foundation
    Pass --> Project
    Input --> Project
```

**Sources**: [lib/bap/bap.mli:16-52](), [lib/bap/bap_project.ml:157-163](), [lib/knowledge/bap_knowledge.mli:117-155]()

## Standard Library and Layered Architecture

The BAP Standard Library (`Bap.Std`) implements a four-layer architecture that introduces concepts sequentially, from low-level abstractions to high-level program representations:

```mermaid
graph TB
    subgraph "Layer 4: Semantic Analysis"
        Program["program term"]
        Sub["sub term"]
        Blk["blk term"] 
        Def["def term"]
        Jmp["jmp term"]
        BIR["BAP IR (BIR)"]
    end
    
    subgraph "Layer 3: Disassembly"
        Disasm["disasm"]
        Block["block"]
        Insn["insn"]
        CFG["Graphs.Cfg"]
    end
    
    subgraph "Layer 2: Memory Model"
        Image["image"]
        Memory["mem"]
        Table["'a table"]
        Memmap["'a memmap"]
    end
    
    subgraph "Layer 1: Foundation Library"
        BIL["BIL (Bil.stmt, Bil.exp)"]
        Value["value"]
        Dict["dict"]
        Vector["vector"]
        Trie["Trie.t"]
        Bitvector["bitvector/word/addr"]
    end
    
    Program --> Sub
    Sub --> Blk
    Blk --> Def
    Blk --> Jmp
    BIR --> Program
    
    Disasm --> Block
    Block --> Insn
    CFG --> Disasm
    
    Image --> Memory
    Memory --> Table
    Memory --> Memmap
    
    BIL --> Value
    Value --> Dict
    Dict --> Vector
    Vector --> Trie
    Trie --> Bitvector
    
    Layer4 --> Layer3
    Layer3 --> Layer2
    Layer2 --> Layer1
```

Each layer provides essential abstractions:

- **Foundation Library**: Core data types including BIL (Binary Intermediate Language), extensible values, dictionaries, vectors, and bitvectors
- **Memory Model**: Memory representation with images, memory maps, and tables for organizing binary data
- **Disassembly**: Machine code analysis producing control flow graphs, basic blocks, and instruction sequences
- **Semantic Analysis**: High-level program representation using terms and the BAP Intermediate Representation (BIR)

**Sources**: [lib/bap/bap.mli:127-211](), [lib/bap/bap.mli:213-234](), [lib/bap/bap.mli:236-324](), [lib/bap/bap.mli:326-429]()

## Project Management System

The `Project` module serves as the primary entry point and orchestrator for binary analysis workflows. It consolidates all information about an analysis target and manages the analysis pipeline:

```mermaid
graph LR
    Input_Sources["Input Sources<br/>(files, raw data)"]
    Project_Create["Project.create"]
    Project_State["Project State"]
    Analysis_Pipeline["Analysis Pipeline"]
    
    subgraph "Project Components"
        Main_Unit["main: unit_info"]
        Libraries["libraries: library list"]
        Storage["storage: dict"]
        Program_Term["program: program term"]
        Pass_History["passes: string list"]
    end
    
    subgraph "Input Module"
        Input_Load["Input.load"]
        Input_Custom["Input.custom"]
        Input_Raw["Input.raw_file"]
        Backend_Loaders["Backend Loaders"]
    end
    
    subgraph "Pass System"
        Pass_Register["Pass.register"]
        Pass_Run["Pass.run"]
        Pass_Dependencies["Dependency Resolution"]
    end
    
    Input_Sources --> Input_Load
    Input_Sources --> Input_Custom
    Input_Sources --> Input_Raw
    Input_Load --> Backend_Loaders
    
    Input_Load --> Project_Create
    Input_Custom --> Project_Create
    Input_Raw --> Project_Create
    
    Project_Create --> Main_Unit
    Project_Create --> Libraries
    Project_Create --> Storage
    Project_Create --> Program_Term
    
    Main_Unit --> Project_State
    Libraries --> Project_State
    Storage --> Project_State
    Program_Term --> Project_State
    
    Project_State --> Analysis_Pipeline
    Pass_Register --> Pass_Run
    Pass_Dependencies --> Pass_Run
    Pass_Run --> Analysis_Pipeline
```

Key project management capabilities:

| Component | Purpose | Key Types |
|-----------|---------|-----------|
| `Project.t` | Main project state | Contains analysis target and results |
| `Project.Input` | Input handling | Supports files, raw data, custom loaders |
| `Project.State` | Disassembly state | Tracks disassembly progress and subroutines |
| `Project.Pass` | Analysis passes | Manages transformation pipeline |

**Sources**: [lib/bap/bap_project.ml:157-163](), [lib/bap/bap_project.ml:198-376](), [lib/bap/bap_project.ml:642-749]()

## Knowledge Base

The Knowledge Base provides a sophisticated framework for accumulating, storing, and reasoning about program properties. It maintains consistency while allowing incremental refinement of knowledge:

```mermaid
graph TB
    subgraph "Knowledge Base Core"
        KB_Monad["'a knowledge<br/>(computation monad)"]
        KB_State["state"]
        KB_Conflict["conflict handling"]
    end
    
    subgraph "Object System"
        KB_Class["('k,'s) cls<br/>(object classes)"]
        KB_Object["'k obj<br/>(objects)"]
        KB_Value["'c value<br/>(object values)"]
        KB_Slot["('k,'p) slot<br/>(properties)"]
    end
    
    subgraph "Domain System"
        KB_Domain["'p domain<br/>(property domains)"]
        Domain_Order["order operation"]
        Domain_Join["join operation"]
        Domain_Empty["empty values"]
    end
    
    subgraph "Agent System"
        KB_Agent["agent<br/>(information providers)"]
        KB_Opinions["'a opinions<br/>(multi-agent facts)"]
        Agent_Reliability["reliability levels"]
    end
    
    subgraph "Core Operations"
        KB_Collect["collect<br/>(read properties)"]
        KB_Provide["provide<br/>(write properties)"]
        KB_Promise["promise<br/>(compute properties)"]
        KB_Suggest["suggest<br/>(agent opinions)"]
    end
    
    KB_Monad --> KB_State
    KB_Monad --> KB_Conflict
    
    KB_Class --> KB_Object
    KB_Object --> KB_Value
    KB_Value --> KB_Slot
    
    KB_Slot --> KB_Domain
    KB_Domain --> Domain_Order
    KB_Domain --> Domain_Join
    KB_Domain --> Domain_Empty
    
    KB_Agent --> KB_Opinions
    KB_Agent --> Agent_Reliability
    
    KB_Collect --> KB_Slot
    KB_Provide --> KB_Slot
    KB_Promise --> KB_Slot
    KB_Suggest --> KB_Opinions
```

The Knowledge Base operates on the principle of monotonic information accumulation, where new knowledge can only refine existing knowledge, never contradict it. This ensures consistency across all analysis components.

**Sources**: [lib/knowledge/bap_knowledge.mli:19-116](), [lib/knowledge/bap_knowledge.ml:717-830](), [lib/knowledge/bap_knowledge.ml:632-717]()

## Core Theory Integration

The Core Theory provides the theoretical foundation for BAP's semantic analysis, defining target architectures, instruction semantics, and the intermediate language framework:

```mermaid
graph TB
    subgraph "Core Theory Framework"
        Theory_Core["Theory.Core<br/>(semantic interface)"]
        Theory_Target["Theory.Target<br/>(architecture definition)"]
        Theory_Parser["Theory.Parser<br/>(language translation)"]
    end
    
    subgraph "Semantic Representation"
        Theory_Semantics["Theory.Semantics<br/>(instruction meaning)"]
        Theory_Effect["Theory.Effect<br/>(program effects)"]
        Theory_Value["Theory.Value<br/>(semantic values)"]
    end
    
    subgraph "Program Structure"
        Theory_Label["Theory.Label<br/>(code locations)"]
        Theory_Program["Theory.Program<br/>(program objects)"]
        Theory_Unit["Theory.Unit<br/>(compilation units)"]
    end
    
    subgraph "BIL Integration"
        BIL_Parser["bil_parser<br/>(BIL to Core Theory)"]
        BIL_Lifter["bil_lifter<br/>(machine code to BIL)"]
        BIL_Semantics["bil_semantics<br/>(BIL semantics)"]
    end
    
    Theory_Core --> Theory_Target
    Theory_Core --> Theory_Parser
    
    Theory_Target --> Theory_Semantics
    Theory_Semantics --> Theory_Effect
    Theory_Semantics --> Theory_Value
    
    Theory_Program --> Theory_Label
    Theory_Program --> Theory_Unit
    
    BIL_Parser --> Theory_Parser
    BIL_Lifter --> BIL_Parser
    BIL_Semantics --> Theory_Core
    
    Theory_Core --> Theory_Semantics
    Theory_Label --> Theory_Semantics
```

The Core Theory serves as the bridge between BAP's concrete representations (BIL, machine code) and abstract semantic analysis, enabling architecture-independent reasoning about program behavior.

**Sources**: [lib/bap_types/bap_core_theory_bil_parser.ml:17-183](), [plugins/bil/bil_lifter.ml:300-371](), [plugins/bil/bil_semantics.mli:1-6]()

## Framework Integration Points

The Core Framework components integrate through well-defined interfaces and shared abstractions:

| Integration Point | Description | Key Interfaces |
|------------------|-------------|----------------|
| Project ↔ Knowledge Base | Projects use KB for storing analysis results | `State.slot`, `memory_slot` |
| Knowledge Base ↔ Core Theory | KB stores semantic facts | `Theory.Semantics.slot`, `Theory.Label` slots |
| Project ↔ Foundation | Projects built on foundation types | `program term`, `memmap`, `symtab` |
| Plugin System Interface | Core provides extension points | `register_pass`, `Input.register_loader` |

The framework ensures that all components can interact consistently while maintaining clear separation of concerns and enabling extensibility through the plugin architecture.

**Sources**: [lib/bap/bap_project.ml:36-41](), [lib/bap/bap.mli:86-96](), [lib/knowledge/bap_knowledge.mli:156-295]()

---

