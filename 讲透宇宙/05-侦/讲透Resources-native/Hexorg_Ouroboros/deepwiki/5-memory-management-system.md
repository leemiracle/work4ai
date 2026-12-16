<!-- source: DeepWiki mcp.deepwiki.com · repo Hexorg/Ouroboros · page 5 Memory Management System · fetched 2026-11-16 -->

# Memory Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memory.rs](src/memory.rs)
- [src/symbol_resolver.rs](src/symbol_resolver.rs)
- [src/test.rs](src/test.rs)

</details>



The Memory Management System serves as the central data repository for the Ouroboros decompiler, coordinating storage and access to all analysis artifacts from raw machine code through final decompiled output. This system manages the complete lifecycle of binary analysis data, including literal machine code, intermediate representation blocks, function analysis results, abstract syntax trees, and symbol tables.

For information about the IR data structures stored within this system, see [IR System](#4). For details on the user interface components that consume this data, see [User Interface](#6).

## Core Architecture

The `Memory` struct acts as the central hub connecting all analysis phases. It maintains separate storage domains for different analysis artifacts while providing unified access patterns.

```mermaid
graph TD
    subgraph "Memory Struct Fields"
        MEM[Memory]
        LITERAL["literal: NoditMap<Address, Interval<Address>, LiteralState>"]
        IR["ir: BlockStorage"]
        FUNCTIONS["functions: HashMap<Address, HighFunction>"]
        AST["ast: HashMap<Address, AbstractSyntaxTree>"]
        SYMBOLS["symbols: SymbolTable"]
    end
    
    subgraph "External Dependencies"
        NODIT["nodit crate<br/>Interval Maps"]
        ICED["iced-x86<br/>Disassembly"]
        STD["std::collections<br/>HashMap"]
    end
    
    MEM --> LITERAL
    MEM --> IR
    MEM --> FUNCTIONS
    MEM --> AST
    MEM --> SYMBOLS
    
    LITERAL --> NODIT
    LITERAL --> ICED
    FUNCTIONS --> STD
    AST --> STD
    SYMBOLS --> STD
```

**Sources:** [src/memory.rs:41-51]()

## Data Storage Components

### LiteralState Management

The `LiteralState` struct represents raw machine code or data at specific memory locations. It encapsulates the original bytes along with their decoded interpretation.

```mermaid
graph LR
    subgraph "LiteralState Components"
        LS[LiteralState]
        ADDR["addr: Address"]
        BYTES["bytes: &[u8]"]
        KIND["kind: LiteralKind"]
    end
    
    subgraph "LiteralKind Variants"
        DATA["Data(DataKind)"]
        INSTR["Instruction(Vec<Instruction>)"]
    end
    
    LS --> ADDR
    LS --> BYTES
    LS --> KIND
    KIND --> DATA
    KIND --> INSTR
    
    subgraph "Processing Methods"
        FROM_MC["from_machine_code()"]
        GET_INT["get_interval()"]
        GET_INST["get_instructions()"]
    end
    
    LS --> FROM_MC
    LS --> GET_INT
    LS --> GET_INST
```

The `from_machine_code` method performs instruction decoding using the iced-x86 library, creating a `LiteralState` with decoded instructions:

**Key Implementation Details:**
- Uses `Decoder::with_ip` for position-independent decoding
- Handles invalid instructions by terminating decode loop
- Calculates actual decoded byte range for precise interval mapping
- Stores both raw bytes and decoded instruction vector

**Sources:** [src/memory.rs:29-33](), [src/memory.rs:54-68]()

### Storage Architecture

The memory management system uses specialized data structures optimized for different access patterns:

| Storage Domain | Data Structure | Key Type | Value Type | Purpose |
|---------------|----------------|----------|------------|---------|
| `literal` | `NoditMap` | `Address` | `LiteralState` | Interval-based machine code storage |
| `ir` | `BlockStorage` | `Address` | `BasicBlock` | IR block lookup and iteration |
| `functions` | `HashMap` | `Address` | `HighFunction` | Function analysis results |
| `ast` | `HashMap` | `Address` | `AbstractSyntaxTree` | Decompiled code representations |
| `symbols` | `SymbolTable` | `u64` | `VariableDefinition` | Address-to-symbol resolution |

**Sources:** [src/memory.rs:43-50]()

## Integration with Analysis Pipeline

The Memory system facilitates data flow through the complete analysis pipeline from binary input to decompiled output.

```mermaid
flowchart TD
    subgraph "Input Processing"
        RAW["Raw Machine Code<br/>test::EXAMPLE_CODE"]
        DECODE["LiteralState::from_machine_code()"]
        LITERAL_MAP["literal: NoditMap"]
    end
    
    subgraph "IR Generation"
        IR_GEN["IR Generation<br/>lift() functions"]
        BLOCK_STORAGE["ir: BlockStorage"]
        BASIC_BLOCKS["BasicBlock instances"]
    end
    
    subgraph "Function Analysis"
        CFG_ANALYSIS["Control Flow Analysis"]
        HIGH_FUNC["HighFunction creation"]
        FUNC_MAP["functions: HashMap"]
    end
    
    subgraph "Decompilation"
        AST_GEN["AST Generation"]
        AST_MAP["ast: HashMap"]
        FINAL_CODE["Decompiled Code"]
    end
    
    subgraph "Symbol Resolution"
        SYMBOL_TABLE["symbols: SymbolTable"]
        VAR_DEFS["VariableDefinition entries"]
    end
    
    RAW --> DECODE
    DECODE --> LITERAL_MAP
    LITERAL_MAP --> IR_GEN
    IR_GEN --> BASIC_BLOCKS
    BASIC_BLOCKS --> BLOCK_STORAGE
    BLOCK_STORAGE --> CFG_ANALYSIS
    CFG_ANALYSIS --> HIGH_FUNC
    HIGH_FUNC --> FUNC_MAP
    FUNC_MAP --> AST_GEN
    AST_GEN --> AST_MAP
    AST_MAP --> FINAL_CODE
    
    SYMBOL_TABLE --> VAR_DEFS
    VAR_DEFS --> IR_GEN
    VAR_DEFS --> AST_GEN
```

**Sources:** [src/memory.rs:54-68](), [src/test.rs:2-6]()

## Symbol Management Integration

The `SymbolTable` component provides address-to-name resolution throughout the analysis process. It integrates with the iced-x86 disassembly formatter through the `RefSymbolTable` wrapper.

```mermaid
graph TD
    subgraph "Symbol Resolution Architecture"
        ST["SymbolTable"]
        MAP["map: HashMap<u64, VariableDefinition>"]
        REF_ST["RefSymbolTable"]
        ARC_ST["Arc<SymbolTable>"]
    end
    
    subgraph "iced-x86 Integration"
        RESOLVER["SymbolResolver trait"]
        FORMATTER["NasmFormatter"]
        SYMBOL_RESULT["SymbolResult"]
    end
    
    subgraph "Variable System"
        VAR_DEF["VariableDefinition"]
        VAR_TYPE["VariableType"]
        VAR_SYM["VariableSymbol"]
    end
    
    ST --> MAP
    ST --> REF_ST
    REF_ST --> ARC_ST
    REF_ST --> RESOLVER
    RESOLVER --> FORMATTER
    FORMATTER --> SYMBOL_RESULT
    
    MAP --> VAR_DEF
    VAR_DEF --> VAR_TYPE
    VAR_DEF --> VAR_SYM
```

The symbol resolution process provides formatted output during disassembly, replacing raw addresses with meaningful names in the decompiler's various views.

**Key Methods:**
- `add()` - Inserts address-to-symbol mappings
- `resolve()` - Retrieves symbol definitions by `VariableSymbol`
- `resolve_exp()` - Retrieves symbol definitions by `Expression`

**Sources:** [src/symbol_resolver.rs:7-9](), [src/symbol_resolver.rs:40-59]()

## Memory Initialization and Lifecycle

The `Memory` struct provides a straightforward initialization pattern through its `new()` method, creating empty storage containers for all analysis domains:

```rust
// Initialization creates empty storage containers
Memory {
    literal: NoditMap::new(),
    ir: NoditMap::new(), 
    functions: HashMap::new(),
    ast: HashMap::new(),
    symbols: SymbolTable::new(),
}
```

This design supports incremental population as analysis progresses, with each storage domain filled independently based on analysis phase requirements. The system maintains data consistency through address-keyed lookups across all storage domains.

**Sources:** [src/memory.rs:82-91]()

---

