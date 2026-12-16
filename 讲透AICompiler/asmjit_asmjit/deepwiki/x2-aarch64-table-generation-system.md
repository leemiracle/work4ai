<!-- source: DeepWiki mcp.deepwiki.com · repo asmjit/asmjit · extra page AArch64 Table Generation System · fetched 2026-11-17 -->

# AArch64 Table Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/generator-commons.js](tools/generator-commons.js)
- [tools/tablegen-a64.js](tools/tablegen-a64.js)
- [tools/tablegen.js](tools/tablegen.js)

</details>



## Purpose and Scope

The AArch64 Table Generation System is a Node.js-based build-time tool that converts the AArch64 instruction database into optimized C++ tables. This system generates instruction name tables, ID enumerations, and alias mappings that are compiled into the AArch64 backend.

The system is primarily implemented in `tools/tablegen.js`, which provides the core foundation and logic for instruction name encoding and task management [tools/tablegen.js:7-11](). The architecture-specific implementation for AArch64 is contained in `tools/tablegen-a64.js`, which specializes the base classes to handle AArch64-specific requirements [tools/tablegen-a64.js:76-79]().

Sources: [tools/tablegen.js:1-11](), [tools/tablegen-a64.js:1-23]()

## System Architecture

The table generation system uses a task-based architecture to manage the transformation from raw instruction data to C++ code.

```mermaid
graph TB
    subgraph "Input Layer"
        JSON["isa_aarch64.json<br/>Instruction definitions"]
    end
    
    subgraph "TableGen Core"
        TG["ArmTableGen (tablegen-a64.js)<br/>Main orchestrator"]
        INJ["Injector (tablegen.js)<br/>File injection system"]
        TG -- extends --> INJ
    end
    
    subgraph "Task Layer"
        IDENUM["IdEnum Task<br/>Generates InstId enum"]
        NAMETBL["NameTable Task<br/>Generates name tables"]
        
        TG -->|manages| IDENUM
        TG -->|manages| NAMETBL
    end
    
    subgraph "Data Structures"
        INSTNAME["InstructionNameData<br/>Name encoding/indexing"]
        ISA["asmdb.aarch64.ISA<br/>ISA Database"]
        
        IDENUM -->|uses| INSTNAME
        NAMETBL -->|uses| INSTNAME
        TG -->|queries| ISA
    end
    
    subgraph "Output Layer"
        A64DB_CPP["a64instdb.cpp<br/>Generated C++ tables"]
        A64DB_H["a64instdb.h<br/>Generated enums"]
    end
    
    JSON -->|read by| ISA
    INJ -->|injects into| A64DB_CPP
    INJ -->|injects into| A64DB_H
```

**Diagram: AArch64 TableGen Architecture**

The system follows a strict lifecycle:
1. **Load**: The `ArmTableGen` class loads the target C++ files into memory [tools/tablegen-a64.js:187-194]().
2. **Parse**: Existing instruction definitions are parsed from `a64instdb.cpp` using regex to populate the internal instruction list [tools/tablegen-a64.js:85-168]().
3. **Run**: Tasks are executed to generate new data structures based on the parsed instructions.
4. **Merge/Save**: The generated strings are injected back into the source files between specific markers [tools/tablegen-a64.js:170-181]().

Sources: [tools/tablegen.js:264-480](), [tools/tablegen-a64.js:76-203]()

## Core Components

### ArmTableGen Class

`ArmTableGen` is the AArch64-specific implementation of the generation orchestrator. It handles the specific regex parsing of the `INST()` macro used in AsmJit's AArch64 backend.

```mermaid
classDiagram
    class Injector {
        +files: Object
        +load(fileList)
        +save()
        +inject(key, str, size)
    }
    
    class TableGen {
        +arch: string
        +tasks: Task[]
        +insts: Instruction[]
        +addTask(task)
        +runTasks()
    }
    
    class ArmTableGen {
        +parse()
        +merge()
        +onBeforeRun()
        +onAfterRun()
    }
    
    Injector <|-- TableGen
    TableGen <|-- ArmTableGen
```

**Diagram: AArch64 TableGen Class Hierarchy**

The `parse()` method specifically extracts fields like `enumName`, `encoding`, `opcodeData`, and `rwInfo` from the C++ source [tools/tablegen-a64.js:133-162]().

| Method | File | Description |
|--------|------|-------------|
| `onBeforeRun` | [tools/tablegen-a64.js:187-196]() | Loads AArch64 source files and initiates parsing. |
| `parse` | [tools/tablegen-a64.js:85-168]() | Uses regex to extract instruction metadata from `a64instdb.cpp`. |
| `merge` | [tools/tablegen-a64.js:170-181]() | Re-formats instructions into the `INST()` macro and injects them. |

Sources: [tools/tablegen.js:373-480](), [tools/tablegen-a64.js:76-203]()

### Instruction Name Encoding

To minimize the memory footprint of instruction names, `InstructionNameData` implements a hybrid encoding scheme.

#### Small Name Encoding
Names up to 6 characters consisting only of `[a-z0-4]` are packed into a 32-bit integer using 5 bits per character [tools/tablegen.js:69-77](). Bit 31 is set to 1 to signal this encoding [tools/tablegen.js:76]().

- **Character Mapping**: 'a'-'z' maps to 1-26, '0'-'4' maps to 27-31 [tools/tablegen.js:38-45]().

#### Large Name Encoding
Names that do not fit the "small" criteria are split into a **prefix** and a **suffix** [tools/tablegen.js:124-126](). These parts are stored in a deduplicated string table.

- **Bit Layout**:
    - `[11:0]`: Prefix Index [tools/tablegen.js:181]()
    - `[15:12]`: Prefix Length [tools/tablegen.js:181]()
    - `[27:16]`: Suffix Index [tools/tablegen.js:181]()
    - `[31:28]`: Suffix Length [tools/tablegen.js:181]()

Sources: [tools/tablegen.js:38-200]()

## Task System

The system uses a `Task` class to encapsulate generation logic. Tasks can have dependencies on other tasks, ensuring correct execution order [tools/tablegen.js:264-280]().

### IdEnum Task
Generates the `InstId` enumeration for AArch64. It maps instruction names to unique identifiers and handles ASIMD (Neon) instruction naming conventions [tools/tablegen-a64.js:209-229]().

### NameTable Task
Generates the optimized lookup tables for instruction names. It utilizes the `InstructionNameData` class to produce the `_inst_name_index_table` and `_inst_name_string_table` [tools/tablegen.js:537-550]().

```mermaid
graph LR
    subgraph "NameTable Task (tools/tablegen.js)"
        A["Add Names"] --> B["index()"]
        B --> C["formatStringTable()"]
        B --> D["formatIndexTable()"]
        C --> E["Inject: NameStringTable"]
        D --> F["Inject: NameIndexTable"]
    end
```

**Diagram: NameTable Task Flow**

Sources: [tools/tablegen.js:486-655](), [tools/tablegen-a64.js:209-239]()

## Code Injection System

The `Injector` class manages the modification of C++ files. It searches for specific comment markers and replaces the content between them [tools/tablegen.js:328-351]().

**Marker Format**:
```cpp
// ${Key:Begin}
... generated content ...
// ${Key:End}
```

The `inject(key, str, size)` method performs the replacement and tracks the size of the generated data for reporting [tools/tablegen.js:336-348]().

Sources: [tools/tablegen.js:286-368]()

---

