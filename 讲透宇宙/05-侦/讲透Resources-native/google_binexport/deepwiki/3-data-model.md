<!-- source: DeepWiki mcp.deepwiki.com · repo google/binexport · page 3 Data Model · fetched 2026-11-16 -->

# Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [basic_block.h](basic_block.h)
- [binexport.cc](binexport.cc)
- [call_graph.h](call_graph.h)
- [comment.cc](comment.cc)
- [dump_writer.cc](dump_writer.cc)
- [entry_point.cc](entry_point.cc)
- [entry_point.h](entry_point.h)
- [expression.cc](expression.cc)
- [expression.h](expression.h)
- [flow_graph.cc](flow_graph.cc)
- [flow_graph.h](flow_graph.h)
- [function.cc](function.cc)
- [function.h](function.h)
- [instruction.cc](instruction.cc)
- [instruction.h](instruction.h)
- [library_manager.cc](library_manager.cc)
- [statistics_writer.cc](statistics_writer.cc)

</details>



This page documents the core data model used throughout BinExport to represent binary analysis data. The data model provides a uniform representation of disassembled binaries regardless of the source disassembler (IDA Pro, Binary Ninja, or Ghidra). For information about the serialization format of this data model, see [BinExport Format](#3.3).

## Overview of the Data Model

BinExport's data model is a hierarchical structure representing different levels of abstraction in binary code, from individual instruction components up to entire call graphs. This multi-level representation enables accurate binary diffing and analysis.

```mermaid
classDiagram
    direction TB
    class CallGraph {
        +FunctionEntryPoints functions
        +Edges edges
        +Comments comments
    }
    
    class FlowGraph {
        +Functions functions
        +Edges edges
        +ReconstructFunctions()
    }
    
    class Function {
        +Address entry_point
        +BasicBlocks basic_blocks
        +Edges edges
        +string name
        +FunctionType type
    }
    
    class BasicBlock {
        +Instructions instructions
        +Address entry_point
        +Address GetLastAddress()
    }
    
    class Instruction {
        +Address address
        +string mnemonic
        +Operands operands
        +int size
        +GetNextInstruction()
    }
    
    class Operand {
        +Expressions expressions
    }
    
    class Expression {
        +Type type
        +string symbol
        +int64_t immediate
        +Expression* parent
    }
    
    class EntryPoint {
        +Address address
        +Source source
        +IsFunctionPrologue()
        +IsCallTarget()
    }
    
    CallGraph o-- FlowGraph
    CallGraph o-- "0..*" Function
    FlowGraph o-- "0..*" Function
    Function o-- "0..*" BasicBlock
    Function *-- "0..*" FlowGraphEdge : edges
    BasicBlock o-- "0..*" Instruction
    Instruction o-- "0..*" Operand
    Operand o-- "0..*" Expression
    CallGraph o-- "0..*" EntryPoint
```

Sources: [instruction.h](), [function.h](), [flow_graph.h](), [call_graph.h](), [expression.h](), [entry_point.h]()

## Core Components

### Expressions

Expressions are the most fundamental building blocks in the BinExport data model. They represent atomic or compound elements of assembly instructions, such as registers, immediate values, operators, and memory references.

```mermaid
classDiagram
    class Expression {
        +static ExpressionCache expression_cache_
        +static StringCache string_cache_
        +Type type
        +string symbol
        +int64_t immediate
        +Expression* parent
        +uint16_t position
        +bool relocatable
        +int id
        +IsSymbol()
        +IsRegister()
        +IsImmediate()
        +IsOperator()
        +IsDereferenceOperator()
        +IsRelocation()
    }
    
    class Type {
        <<enumeration>>
        TYPE_MNEMONIC
        TYPE_SYMBOL
        TYPE_IMMEDIATE_INT
        TYPE_IMMEDIATE_FLOAT
        TYPE_OPERATOR
        TYPE_REGISTER
        TYPE_SIZEPREFIX
        TYPE_DEREFERENCE
        TYPE_NEWOPERAND
        TYPE_STACKVARIABLE
        TYPE_GLOBALVARIABLE
        TYPE_JUMPLABEL
        TYPE_FUNCTION
    }
    
    Expression o-- Type
```

Expression objects are immutable and uniquely identified by their properties using a flyweight pattern. The `Expression::Create()` method ensures that identical expressions share the same instance.

Expressions can be combined hierarchically to form expression trees representing complex operands. For example, a memory dereference like `[eax+4*ebx+8]` would be represented as a tree of expressions.

Sources: [expression.h:30-168](), [expression.cc:15-194]()

### Operands

Operands contain a collection of expressions that together form a complete operand of an instruction. Each operand can have multiple expressions in a hierarchical structure.

For example, the operand `[eax+4]` would consist of:
1. A dereference expression `[]`
2. An operator expression `+`
3. A register expression `eax`
4. An immediate expression `4`

Operands are organized as vectors of pointers to Expression objects, allowing for efficient storage and access.

Sources: [instruction.h:25](), [expression.h:170]()

### Instructions

Instructions represent assembly instructions with their address, mnemonic, operands, size, and flags. They maintain a reference to their operands and provide methods for retrieving and manipulating instruction properties.

```mermaid
classDiagram
    class Instruction {
        +Address address
        +string mnemonic
        +uint32_t operand_index
        +uint8_t operand_count
        +uint16_t in_degree
        +uint8_t size
        +GetAddress()
        +GetMnemonic()
        +GetOperandCount()
        +GetBytes()
        +IsFlow()
        +HasFlag()
        +SetFlag()
        +Render()
    }
    
    class Flags {
        <<enumeration>>
        FLAG_NONE
        FLAG_VISITED
        FLAG_FLOW
        FLAG_EXPORTED
        FLAG_BRANCH
        FLAG_LIB
        FLAG_INVALID
        FLAG_CALL
        FLAG_TABLE_START
        FLAG_NOP
        FLAG_ENTRY_POINT
    }
    
    Instruction o-- Flags
```

Instructions use a memory-efficient design pattern to minimize memory footprint:

1. Shared string cache for mnemonics
2. Thread-local storage for static data
3. Packed data structure to reduce memory overhead

Sources: [instruction.h:76-142](), [instruction.cc:15-476]()

### Basic Blocks

A basic block is a sequence of instructions with a single entry point (the first instruction) and potentially multiple exit points. The defining property is that if any instruction in the block is executed, all instructions in the block will be executed in sequence (unless an exception occurs).

```mermaid
classDiagram
    class BasicBlock {
        +static Cache cache_
        +InstructionRanges ranges_
        +int id_
        +Address GetEntryPoint()
        +Address GetLastAddress()
        +GetInstructionCount()
        +GetInstruction(Address)
        +AppendBlock(BasicBlock)
        +static Find(Address)
        +static FindContaining(Address)
    }
    
    class BasicBlockInstructions {
        +InstructionRanges ranges_
        +AddInstruction()
    }
    
    BasicBlock --> BasicBlockInstructions : created from
```

Basic blocks use a sophisticated caching mechanism that allows looking up blocks by address efficiently. They store instructions in "instruction ranges" to handle special cases like overlapping instructions and appended blocks.

Basic blocks are owned by Function objects and serve as nodes in the flow graph.

Sources: [basic_block.h:15-192](), [function.h:26]()

### Functions

Functions represent disassembled code functions with their entry point, basic blocks, edges between blocks, and metadata like name and type. They are the primary organizational units within the binary analysis.

```mermaid
classDiagram
    class Function {
        +Address entry_point_
        +BasicBlocks basic_blocks_
        +Edges edges_
        +string name_
        +string demangled_name_
        +FunctionType type_
        +int library_index_
        +AddBasicBlock()
        +AddEdge()
        +SortGraph()
        +GetTypeHeuristic()
        +GetEntryPoint()
        +GetName()
        +HasRealName()
        +GetBasicBlockForAddress()
    }
    
    class FunctionType {
        <<enumeration>>
        TYPE_NONE
        TYPE_STANDARD
        TYPE_LIBRARY
        TYPE_IMPORTED
        TYPE_THUNK
        TYPE_INVALID
    }
    
    Function o-- FunctionType
```

Functions maintain their own copy of the edges connecting their basic blocks and provide methods for navigating and analyzing the function structure, including identifying loop back edges through dominator tree analysis.

Sources: [function.h:15-128](), [function.cc:15-307]()

### Flow Graph

The flow graph represents the control flow between basic blocks across all functions in a binary. It handles the reconstruction of functions from instruction sequences, manages function boundaries, and provides methods for analyzing control flow.

```mermaid
flowchart TB
    subgraph "Flow Graph"
        direction TB
        FlowGraph["FlowGraph"]
        Functions["Functions Map"]
        Edges["Flow Graph Edges"]
        
        FlowGraph --- Functions
        FlowGraph --- Edges
    end
    
    subgraph "Function Reconstruction"
        direction TB
        CreateBasicBlocks["CreateBasicBlocks()"]
        MergeBasicBlocks["MergeBasicBlocks()"]
        FinalizeFunctions["FinalizeFunctions()"]
        
        CreateBasicBlocks --> MergeBasicBlocks
        MergeBasicBlocks --> FinalizeFunctions
    end
    
    FlowGraph --> CreateBasicBlocks
```

The flow graph implements sophisticated algorithms for reconstructing functions from disassembled instructions, including:

1. Identifying basic block boundaries
2. Merging consecutive basic blocks when appropriate
3. Building function structures from connected basic blocks
4. Handling edge cases like large functions, overlapping instructions, and non-returning calls

Sources: [flow_graph.h:15-128](), [flow_graph.cc:15-553]()

### Call Graph

The call graph represents the relationships between functions through function calls. It stores function entry points, call edges between functions, and associated metadata like comments.

```mermaid
classDiagram
    class CallGraph {
        +FunctionEntryPoints functions_
        +Edges edges_
        +Comments comments_
        +StringReferences string_references_
        +LibraryManager library_manager_
        +AddFunction()
        +AddEdge()
        +ScheduleEdgeAdd()
        +SortEdges()
        +CommitEdges()
        +AddComment()
        +GetComments()
    }
    
    class EdgeInfo {
        +Function* function_
        +Address source_
        +Address target_
        +int source_basic_block_id_
    }
    
    class Comment {
        +Address address
        +size_t operand_num
        +string* comment
        +Type type
        +bool repeatable
    }
    
    CallGraph *-- "*" EdgeInfo : edges
    CallGraph *-- "*" Comment : comments
```

The call graph maintains the relationships between functions in a binary and serves as the top-level structure in the BinExport data model.

Sources: [call_graph.h:15-107](), [comment.cc:15-46]()

### Entry Points

Entry points identify locations in the binary where code execution may begin, such as function entry points, call targets, or jump targets. They provide source information that indicates how they were identified.

```mermaid
classDiagram
    class EntryPoint {
        +Address address_
        +Source source_
        +int flags_
        +IsFunctionPrologue()
        +IsCallTarget()
        +IsExternal()
    }
    
    class Source {
        <<enumeration>>
        CODE_FLOW
        CALL_TARGET
        JUMP_ANY
        JUMP_DIRECT
        JUMP_INDIRECT
        JUMP_TABLE
        FUNCTION_SIGNATURE
        FUNCTION_PROLOGUE
        FUNCTION_PROLOGUE_MODEL
        FUNCTION_CHUNK
        ENTRY_POINT_IMAGE
        ENTRY_POINT_FILE
    }
    
    EntryPoint o-- Source
```

Entry points are critical for accurately identifying function boundaries during disassembly and analysis.

Sources: [entry_point.h:15-134](), [entry_point.cc:15-95]()

## Data Transformation and Flow

The BinExport data model supports the transformation of disassembler-specific data into a common format that can be serialized to the BinExport2 Protocol Buffer format. This enables interoperability between different disassemblers and analysis tools.

```mermaid
flowchart TD
    subgraph "Disassemblers"
        IDA["IDA Pro"]
        BN["Binary Ninja"]
        Ghidra["Ghidra"]
    end
    
    subgraph "BinExport Data Model"
        Instructions["Instructions"]
        BasicBlocks["Basic Blocks"]
        Functions["Functions"]
        FlowGraph["Flow Graph"]
        CallGraph["Call Graph"]
    end
    
    subgraph "Serialization"
        Proto["BinExport2 Protocol Buffer"]
    end
    
    IDA --> Instructions
    BN --> Instructions
    Ghidra --> Instructions
    
    Instructions --> BasicBlocks
    BasicBlocks --> Functions
    Functions --> FlowGraph
    Functions --> CallGraph
    
    FlowGraph --> Proto
    CallGraph --> Proto
    Instructions --> Proto
    BasicBlocks --> Proto
    Functions --> Proto
```

The transformation process typically involves these steps:

1. **Instruction Collection**: Gathering instructions from the disassembler
2. **Basic Block Identification**: Finding block boundaries
3. **Function Reconstruction**: Building functions from connected basic blocks
4. **Call Graph Construction**: Identifying relationships between functions
5. **Serialization**: Converting the in-memory data model to the BinExport2 format

Sources: [flow_graph.cc:86-207](), [flow_graph.cc:538-546](), [binexport.cc:15-67]()

## Memory Management and Optimization

The BinExport data model employs several optimization techniques to minimize memory usage while handling large binaries:

### Object Flyweight Pattern

The Expression class uses a flyweight pattern to ensure that identical expressions are stored only once, significantly reducing memory usage.

### Custom Memory Management

Most data model components use specialized data structures and memory management techniques:

1. **String Caching**: Strings like mnemonics and symbols are cached to avoid duplication
2. **Thread-local Storage**: Static data is stored in thread-local variables for thread safety
3. **Packed Structures**: Data structures use the `#pragma pack` directive to minimize padding
4. **Lazy Evaluation**: Some properties are computed on demand rather than stored

### Size Limitations

The FlowGraph implements size limitations to handle extremely large functions:

```
kMaxFunctionBasicBlocks = 10000
kMaxFunctionEdges = 10000
kMaxFunctionInstructions = 40000
```

These limits prevent excessive resource consumption when analyzing binaries with unusually large functions or when disassembly produces incorrect results.

Sources: [flow_graph.h:41-46](), [expression.cc:50-55](), [instruction.h:75](), [function.h:109-114]()

## Conclusion

BinExport's data model provides a comprehensive representation of binary code that supports accurate disassembly, analysis, and diffing. Its hierarchical structure from expressions to call graphs, combined with efficient memory management, enables the analysis of complex binaries across different disassemblers and platforms.

For details on how this data model is serialized, see [BinExport Format](#3.3), and for information about how it's used by specific disassembler plugins, see [Disassembler Integration](#4).

---

