<!-- source: DeepWiki mcp.deepwiki.com · repo dyninst/dyninst · page 3 Binary Analysis · fetched 2026-11-16 -->

# Binary Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dyninstAPI/src/Parsing.C](dyninstAPI/src/Parsing.C)
- [dyninstAPI/src/Parsing.h](dyninstAPI/src/Parsing.h)
- [parseAPI/h/CFG.h](parseAPI/h/CFG.h)
- [parseAPI/h/CFGFactory.h](parseAPI/h/CFGFactory.h)
- [parseAPI/h/CodeObject.h](parseAPI/h/CodeObject.h)
- [parseAPI/h/InstructionAdapter.h](parseAPI/h/InstructionAdapter.h)
- [parseAPI/h/ParseCallback.h](parseAPI/h/ParseCallback.h)
- [parseAPI/src/Block.C](parseAPI/src/Block.C)
- [parseAPI/src/CFGFactory.C](parseAPI/src/CFGFactory.C)
- [parseAPI/src/CFGModifier.C](parseAPI/src/CFGModifier.C)
- [parseAPI/src/CodeObject.C](parseAPI/src/CodeObject.C)
- [parseAPI/src/Function.C](parseAPI/src/Function.C)
- [parseAPI/src/IA_IAPI.C](parseAPI/src/IA_IAPI.C)
- [parseAPI/src/IA_IAPI.h](parseAPI/src/IA_IAPI.h)
- [parseAPI/src/IA_aarch64.C](parseAPI/src/IA_aarch64.C)
- [parseAPI/src/IA_aarch64.h](parseAPI/src/IA_aarch64.h)
- [parseAPI/src/IA_amdgpu.C](parseAPI/src/IA_amdgpu.C)
- [parseAPI/src/IA_amdgpu.h](parseAPI/src/IA_amdgpu.h)
- [parseAPI/src/IA_power.C](parseAPI/src/IA_power.C)
- [parseAPI/src/IA_power.h](parseAPI/src/IA_power.h)
- [parseAPI/src/IA_x86.C](parseAPI/src/IA_x86.C)
- [parseAPI/src/IA_x86.h](parseAPI/src/IA_x86.h)
- [parseAPI/src/InstructionAdapter.C](parseAPI/src/InstructionAdapter.C)
- [parseAPI/src/ParseCallback.C](parseAPI/src/ParseCallback.C)
- [parseAPI/src/ParseData.C](parseAPI/src/ParseData.C)
- [parseAPI/src/ParseData.h](parseAPI/src/ParseData.h)
- [parseAPI/src/Parser.C](parseAPI/src/Parser.C)
- [parseAPI/src/Parser.h](parseAPI/src/Parser.h)
- [parseAPI/src/ParserDetails.C](parseAPI/src/ParserDetails.C)
- [patchAPI/src/ParseCallback.C](patchAPI/src/ParseCallback.C)
- [symtabAPI/doc/API/Symtab/Symtab.tex](symtabAPI/doc/API/Symtab/Symtab.tex)
- [symtabAPI/h/LineInformation.h](symtabAPI/h/LineInformation.h)
- [symtabAPI/h/Module.h](symtabAPI/h/Module.h)
- [symtabAPI/h/RangeLookup.h](symtabAPI/h/RangeLookup.h)
- [symtabAPI/h/Symbol.h](symtabAPI/h/Symbol.h)
- [symtabAPI/h/Symtab.h](symtabAPI/h/Symtab.h)
- [symtabAPI/src/LineInformation.C](symtabAPI/src/LineInformation.C)
- [symtabAPI/src/Module.C](symtabAPI/src/Module.C)
- [symtabAPI/src/Object-elf.C](symtabAPI/src/Object-elf.C)
- [symtabAPI/src/Object-elf.h](symtabAPI/src/Object-elf.h)
- [symtabAPI/src/Object-nt.C](symtabAPI/src/Object-nt.C)
- [symtabAPI/src/Object-nt.h](symtabAPI/src/Object-nt.h)
- [symtabAPI/src/Object.C](symtabAPI/src/Object.C)
- [symtabAPI/src/Object.h](symtabAPI/src/Object.h)
- [symtabAPI/src/Symbol.C](symtabAPI/src/Symbol.C)
- [symtabAPI/src/Symtab-edit.C](symtabAPI/src/Symtab-edit.C)
- [symtabAPI/src/Symtab-lookup.C](symtabAPI/src/Symtab-lookup.C)
- [symtabAPI/src/Symtab.C](symtabAPI/src/Symtab.C)
- [symtabAPI/src/emitElf.C](symtabAPI/src/emitElf.C)
- [symtabAPI/src/emitElf.h](symtabAPI/src/emitElf.h)

</details>



Binary Analysis in Dyninst refers to the system's core capabilities for extracting, analyzing, and interpreting information from binary executable files. This fundamental subsystem provides the foundation for higher-level operations like instrumentation, modification, and analysis of binaries without requiring source code.

The binary analysis system in Dyninst focuses on parsing binary file formats, extracting symbol information, identifying code regions, building control flow graphs, and analyzing instructions across multiple architectures. For information about applying binary analysis to perform instrumentation, see [Dynamic Instrumentation](#5).

## System Architecture

The binary analysis system consists of three primary interacting components:

```mermaid
graph TD
    subgraph "Binary Analysis System"
        symtab["SymtabAPI
        (Binary Format Parsing)"]
        parse["ParseAPI
        (Control Flow Analysis)"]
        insn["InstructionAPI
        (Instruction Decoding)"]
        
        symtab --> parse
        parse --> insn
        symtab --> insn
    end
    
    subgraph "External Data"
        binary[("Binary Files
        (ELF, PE)")]
        symbols[("Symbol Information")]
        regions[("Code/Data Regions")]
    end
    
    binary --> symtab
    symtab --> symbols
    symtab --> regions
    
    regions --> parse
    symbols --> parse
    
    parse --> cfg[("Control Flow Graphs")]
    insn --> instrs[("Decoded Instructions")]
```

Sources: [symtabAPI/h/Symtab.h:30-562](), [parseAPI/src/Parser.C:30-185](), [symtabAPI/src/Object-elf.C:30-895]()

## Symbol Table Analysis (SymtabAPI)

The SymtabAPI component is responsible for parsing binary files, extracting symbol information, and providing access to the program's structure. It serves as the foundation for binary analysis by identifying code and data regions in the binary.

### Key Classes and Relationships

```mermaid
classDiagram
    class Symtab {
        -Object* obj_private
        -vector~Function*~ everyFunction
        -vector~Variable*~ everyVariable
        +findSymbol()
        +findFunction()
        +findVariable()
        +getAllRegions()
        +getCodeRegions()
        +getDataRegions()
    }
    
    class Object {
        <<abstract>>
        +getArch()
        +isExecutable()
        +isSharedLibrary()
    }
    
    class ObjectELF {
        -Elf_X* elfHdr
        -vector~Region*~ regions_
        +parseFileLineInfo()
        +parseTypeInfo()
    }
    
    class ObjectPE {
        -HANDLE hProc
        +parseFileLineInfo()
        +parseTypeInfo()
    }
    
    class Region {
        -string name_
        -Address dataOffset_
        -unsigned dataSize_
        -RegionType rType_
        +getMemOffset()
        +getMemSize()
    }
    
    class Module {
        -string fileName_
        -supportedLanguages language_
        +findSymbol()
        +getAllSymbols()
    }
    
    Object <|-- ObjectELF
    Object <|-- ObjectPE
    Symtab o-- Object
    Symtab o-- "1..*" Region
    Symtab o-- "1..*" Module
    Module o-- "0..*" Symbol
```

Sources: [symtabAPI/h/Symtab.h:75-560](), [symtabAPI/src/Object-elf.h:158-307](), [symtabAPI/h/Module.h:31-104]()

The `Symtab` class serves as the main interface for binary analysis, providing methods to access symbols, functions, variables, and memory regions within the binary file. It uses format-specific object implementations (`ObjectELF` and `ObjectPE`) to handle different binary formats.

### Binary Format Parsing

The binary parsing system supports multiple file formats:

| Format | Primary Class | Description |
|--------|---------------|-------------|
| ELF    | ObjectELF     | Handles Linux/Unix binaries, parses ELF headers, sections, and symbols |
| PE     | ObjectPE      | Handles Windows binaries, parses PE headers, sections, and symbols |

The parsing process involves:

1. Opening the binary file and mapping it into memory
2. Identifying the file format and creating the appropriate Object implementation
3. Parsing the file headers to locate sections and symbols
4. Building internal representations of regions, symbols, and other structures

```mermaid
flowchart TD
    A["Binary File"] --> B["MappedFile
    (Memory Mapping)"]
    B --> C{"Identify
    Format"}
    C -->|ELF| D["ObjectELF"]
    C -->|PE| E["ObjectPE"]
    
    D --> F["Parse ELF Headers"]
    E --> G["Parse PE Headers"]
    
    F --> H["Extract Sections"]
    G --> H
    
    H --> I["Create Regions"]
    I --> J["Extract Symbols"]
    J --> K["Build Symbol Tables"]
    K --> L["Parse Debug Info
    (if available)"]
```

Sources: [symtabAPI/src/Symtab.C:295-392](), [symtabAPI/src/Object-elf.C:330-895]()

## Binary Code Parsing (ParseAPI)

The ParseAPI component analyzes binary code to identify functions, basic blocks, and control flow relationships. It constructs Control Flow Graphs (CFGs) that represent the program's execution structure.

### ParseAPI Architecture

```mermaid
classDiagram
    class CodeObject {
        +parse()
        +findFunctionsByName()
        +findFunction()
        +cs() CodeSource*
    }
    
    class Parser {
        -CodeObject& _obj
        -ParseData* _parse_data
        +parse()
        +parse_at()
        -parse_frame()
    }
    
    class Function {
        -Address _start
        -string _name
        -vector~Block*~ _bmap
        +blocks()
        +entry()
        +callEdges()
    }
    
    class Block {
        -Address _start
        -Address _end
        -vector~Edge*~ _sources
        -vector~Edge*~ _targets
        +getInsns()
    }
    
    class Edge {
        -Block* _source
        -Block* _target
        -EdgeTypeEnum _type_enum
        +type()
        +src()
        +trg()
    }
    
    class InstructionAdapter {
        <<abstract>>
        +advance()
        +current()
        +isCall()
        +isReturn()
    }
    
    class IA_IAPI {
        +curInsn()
        +getInstruction()
    }
    
    class IA_x86 {
        +isThunk()
        +isTailCall()
    }
    
    CodeObject o-- Parser
    CodeObject o-- "0..*" Function
    Function o-- "1..*" Block
    Block o-- "0..*" Edge
    Edge --> Block
    InstructionAdapter <|-- IA_IAPI
    IA_IAPI <|-- IA_x86
    Parser ..> InstructionAdapter : uses
```

Sources: [parseAPI/h/CFG.h:30-560](), [parseAPI/src/Parser.h:30-102](), [parseAPI/src/IA_IAPI.C:30-175]()

### Parsing Process

The binary code parsing process follows these steps:

1. Identify function entry points (from symbol information or heuristics)
2. For each function, parse instructions and identify control flow
3. Construct basic blocks and connect them with edges to form the CFG
4. Analyze functions for additional properties (leaf functions, stack usage, etc.)

```mermaid
flowchart TD
    A["Identify Entry Points"] --> B["Create Initial Parse Frame"]
    B --> C["Parse Instructions"]
    C --> D{"Identify Control Flow"}
    
    D -->|"Call"| E["Create Call Edge"]
    D -->|"Jump"| F["Create Branch Edge"]
    D -->|"Conditional"| G["Create Conditional Edges"]
    D -->|"Return"| H["Create Return Edge"]
    
    E --> I["Process Next Block"]
    F --> I
    G --> I
    H --> I
    
    I --> J{"More Blocks?"}
    J -->|"Yes"| C
    J -->|"No"| K["Finalize Function CFG"]
```

Sources: [parseAPI/src/Parser.C:165-217](), [parseAPI/src/ParserDetails.C:50-120]()

## Instruction Analysis (InstructionAPI)

The instruction analysis component decodes machine instructions and provides architecture-independent representations for higher-level analysis. It handles details like operand extraction, control flow determination, and instruction semantics.

### Architecture Support

Dyninst supports multiple architectures through specialized instruction adapters:

```mermaid
classDiagram
    class IA_IAPI {
        <<abstract>>
        +curInsn()
        +getInstruction()
        +advance()
        +isCall()
        +isReturn()
    }
    
    class IA_x86 {
        +isThunk()
        +isTailCall()
        +isFrameSetupInsn()
    }
    
    class IA_power {
        +isThunk()
        +isTailCall()
        +isFrameSetupInsn()
    }
    
    class IA_aarch64 {
        +isThunk()
        +isTailCall()
        +isFrameSetupInsn()
    }
    
    class IA_amdgpu {
        +isThunk()
        +isTailCall()
        +isFrameSetupInsn()
    }
    
    IA_IAPI <|-- IA_x86
    IA_IAPI <|-- IA_power
    IA_IAPI <|-- IA_aarch64
    IA_IAPI <|-- IA_amdgpu
```

Sources: [parseAPI/src/IA_IAPI.C:104-131](), [parseAPI/src/IA_x86.C:58-68](), [parseAPI/src/IA_power.C:30-60]()

## Integration and Workflow

The following diagram illustrates how the different components interact in a typical binary analysis workflow:

```mermaid
sequenceDiagram
    participant Client as Client Code
    participant Symtab as SymtabAPI
    participant ParseAPI as ParseAPI
    participant InsnAPI as InstructionAPI
    
    Client->>Symtab: openFile(binaryPath)
    Symtab->>Symtab: Parse binary format
    Symtab->>Symtab: Extract symbols & regions
    Symtab-->>Client: Symtab object
    
    Client->>ParseAPI: Create CodeObject(symtab)
    Client->>ParseAPI: parse()
    
    ParseAPI->>Symtab: Get function symbols
    Symtab-->>ParseAPI: Function entry points
    
    loop For each function
        ParseAPI->>ParseAPI: Create ParseFrame
        loop Until function fully parsed
            ParseAPI->>InsnAPI: Decode instruction
            InsnAPI-->>ParseAPI: Instruction info
            ParseAPI->>ParseAPI: Identify control flow
            ParseAPI->>ParseAPI: Create blocks & edges
        end
    end
    
    ParseAPI-->>Client: Parsed functions & CFGs
    
    Client->>ParseAPI: Access function CFGs
    Client->>ParseAPI: Analyze program structure
```

Sources: [parseAPI/src/Parser.C:165-268](), [symtabAPI/src/Symtab.C:295-431]()

## Key Features of the Binary Analysis System

### Symbol Table Access and Management

The SymtabAPI provides comprehensive access to symbol information:

```cpp
// Finding symbols by name
std::vector<Symbol *> symbols;
symtab->findSymbol(symbols, "main", Symbol::ST_FUNCTION);

// Finding functions
std::vector<Function *> functions;
symtab->findFunctionsByName(functions, "main");

// Getting code and data regions
std::vector<Region *> regions;
symtab->getCodeRegions(regions);
```

Sources: [symtabAPI/h/Symtab.h:139-146](), [symtabAPI/h/Symtab.h:162-169](), [symtabAPI/h/Symtab.h:194-197]()

### Control Flow Graph Analysis

The ParseAPI provides structures and algorithms for CFG analysis:

```cpp
// Creating a code object
CodeObject *co = new CodeObject(symtab);

// Parsing the code
co->parse();

// Finding functions
Function *main = co->findFunctionByName("main");

// Accessing blocks and edges
std::vector<Block *> blocks = main->blocks();
for (auto block : blocks) {
    // Analyze the block
    std::vector<Edge *> targets = block->targets();
    // ...
}
```

Sources: [parseAPI/h/CFG.h:139-190](), [parseAPI/src/Function.C:138-174]()

### Architecture-Specific Analysis

The InstructionAPI provides architecture-specific instruction analysis:

```cpp
// Getting instructions from a block
InstructionAdapter_t *adapter = InstructionAdapter_t::makeIA_IAPI(
    block->region()->getArch(),
    decoder,
    block->start(),
    block->obj(),
    block->region(),
    block->obj()->cs(),
    block);

// Analyzing instructions
while (adapter->getAddr() < block->end()) {
    Instruction curInsn = adapter->curInsn();
    
    // Check instruction properties
    if (adapter->isCall()) {
        // Handle call instruction
    }
    else if (adapter->isReturn()) {
        // Handle return instruction
    }
    
    adapter->advance();
}
```

Sources: [parseAPI/src/IA_IAPI.C:175-200](), [parseAPI/src/IA_x86.C:212-217]()

## Challenges and Considerations

Binary analysis faces several challenges:

1. **Indirect control flow**: Function pointers and indirect jumps are difficult to resolve statically
2. **Compiler optimizations**: Can obfuscate the original program structure
3. **Mixed code and data**: Distinguishing between code and data can be difficult
4. **Architecture-specific details**: Different calling conventions, instruction sets, etc.

The Dyninst binary analysis system addresses these challenges through:

- Heuristic-based approaches for indirect control flow
- Architecture-specific analyses for identifying function boundaries
- Symbol information and pattern matching for distinguishing code from data
- A modular design that supports multiple architectures and binary formats

Sources: [parseAPI/src/Parser.C:285-307](), [parseAPI/src/IA_x86.C:255-287]()

## Summary

The binary analysis system in Dyninst provides a comprehensive foundation for analyzing binary executable files. It offers:

- Binary format parsing for ELF and PE files
- Symbol table extraction and management
- Control flow graph construction and analysis
- Architecture-independent instruction decoding
- Support for multiple architectures and binary formats

These capabilities enable higher-level operations such as binary instrumentation, code modification, and program analysis without requiring source code access.

---

