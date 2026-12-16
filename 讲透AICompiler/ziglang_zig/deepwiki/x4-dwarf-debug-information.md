<!-- source: DeepWiki mcp.deepwiki.com · repo ziglang/zig · extra page DWARF Debug Information · fetched 2026-11-17 -->

# DWARF Debug Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/std/debug.zig](lib/std/debug.zig)
- [lib/std/debug/Coverage.zig](lib/std/debug/Coverage.zig)
- [lib/std/debug/Dwarf.zig](lib/std/debug/Dwarf.zig)
- [lib/std/debug/Dwarf/SelfUnwinder.zig](lib/std/debug/Dwarf/SelfUnwinder.zig)
- [lib/std/debug/Dwarf/Unwind.zig](lib/std/debug/Dwarf/Unwind.zig)
- [lib/std/debug/Dwarf/Unwind/VirtualMachine.zig](lib/std/debug/Dwarf/Unwind/VirtualMachine.zig)
- [lib/std/debug/Dwarf/expression.zig](lib/std/debug/Dwarf/expression.zig)
- [lib/std/debug/ElfFile.zig](lib/std/debug/ElfFile.zig)
- [lib/std/debug/Info.zig](lib/std/debug/Info.zig)
- [lib/std/debug/SelfInfo/Elf.zig](lib/std/debug/SelfInfo/Elf.zig)
- [lib/std/debug/SelfInfo/MachO.zig](lib/std/debug/SelfInfo/MachO.zig)
- [lib/std/debug/SelfInfo/Windows.zig](lib/std/debug/SelfInfo/Windows.zig)
- [lib/std/debug/cpu_context.zig](lib/std/debug/cpu_context.zig)
- [lib/std/dwarf.zig](lib/std/dwarf.zig)
- [lib/std/dwarf/EH.zig](lib/std/dwarf/EH.zig)
- [src/crash_report.zig](src/crash_report.zig)
- [tools/dump-cov.zig](tools/dump-cov.zig)

</details>



## Purpose and Scope

This document describes the DWARF debug information parsing, caching, and interpretation system in the Zig standard library. DWARF is the primary debugging format used for ELF and Mach-O object files, providing source location resolution, stack unwinding capabilities, and symbol lookup functionality.

The system provides unopinionated DWARF data structures in `std.dwarf` and a full-featured parser/cache in `std.debug.Dwarf`. For information about how DWARF is used during stack unwinding, see [Stack Unwinding](#4.9.2). For information about how DWARF is generated during linking, see [Debug Information in Linking](#2.7.3).

Sources: [lib/std/debug/Dwarf.zig:1-10]()

## DWARF Sections and Data Structures

DWARF debug information is organized into multiple ELF/Mach-O sections, each serving a specific purpose. The Zig implementation supports the following key sections:

| Section | Purpose |
|---------|---------|
| `.debug_info` | Core debugging information including DIEs (Debug Information Entries) |
| `.debug_abbrev` | Abbreviation tables that define DIE structure |
| `.debug_str` | String table for shared strings |
| `.debug_str_offsets` | Indirect string offsets (DWARF 5) |
| `.debug_line` | Line number program for PC-to-source mapping |
| `.debug_line_str` | String table for line number program |
| `.debug_ranges` | Address ranges (DWARF 4 and earlier) |
| `.debug_rnglists` | Range lists (DWARF 5) |
| `.debug_loclists` | Location lists (DWARF 5) |
| `.debug_addr` | Address table (DWARF 5) |
| `.debug_names` | Accelerated access tables |
| `.eh_frame` | Exception handling frame information |
| `.debug_frame` | Call frame information |

### Core DWARF Types

```mermaid
graph TB
    subgraph "std.dwarf Namespace"
        TAG["TAG<br/>DW_TAG_* constants"]
        AT["AT<br/>DW_AT_* constants"]
        FORM["FORM<br/>DW_FORM_* constants"]
        OP["OP<br/>DW_OP_* expression opcodes"]
        CFA["CFA<br/>Call frame instructions"]
        EH["EH.PE<br/>Exception handling pointer encoding"]
    end
    
    subgraph "Format Types"
        FORMAT["Format<br/>{@32, @64}"]
        ENDIAN["Endian<br/>builtin.Endian"]
    end
    
    subgraph "Structural Constants"
        LNS["LNS<br/>Line number standard opcodes"]
        LNE["LNE<br/>Line number extended opcodes"]
        RLE["RLE<br/>Range list entries"]
        UT["UT<br/>Unit types"]
    end
    
    TAG --> FORMAT
    AT --> FORMAT
    FORM --> FORMAT
    
    style TAG fill:#f9f9f9
    style AT fill:#f9f9f9
    style FORM fill:#f9f9f9
```

**DWARF Constant Namespaces**

Sources: [lib/std/dwarf.zig:1-185](), [lib/std/dwarf/EH.zig:1-35]()

## DWARF Parsing and Caching Architecture

### Dwarf Type Structure

The `std.debug.Dwarf` type provides a comprehensive DWARF parser that loads and caches debug information for efficient repeated queries.

```mermaid
graph TB
    subgraph "Dwarf Main Structure"
        DWARF["Dwarf<br/>(lib/std/debug/Dwarf.zig)"]
        SECTIONS["sections: SectionArray<br/>Array of ?Section"]
        ABBREV_LIST["abbrev_table_list<br/>ArrayList(Abbrev.Table)"]
        CU_LIST["compile_unit_list<br/>ArrayList(CompileUnit)"]
        FUNC_LIST["func_list<br/>ArrayList(Func)"]
        RANGES["ranges<br/>ArrayList(Range)"]
    end
    
    subgraph "Section Structure"
        SEC_ID["Section.Id<br/>enum {debug_info, debug_abbrev, ...}"]
        SEC_DATA["Section.data: []const u8"]
        SEC_OWNED["Section.owned: bool"]
    end
    
    subgraph "Abbreviation Tables"
        ABBREV_TABLE["Abbrev.Table<br/>offset + abbrevs[]"]
        ABBREV["Abbrev<br/>code + tag_id + has_children + attrs[]"]
        ABBREV_ATTR["Abbrev.Attr<br/>id + form_id + payload"]
    end
    
    subgraph "Compilation Units"
        CU["CompileUnit"]
        CU_VERSION["version: u16"]
        CU_FORMAT["format: Format"]
        CU_DIE["die: Die"]
        CU_CACHE["src_loc_cache: ?SrcLocCache"]
    end
    
    DWARF --> SECTIONS
    DWARF --> ABBREV_LIST
    DWARF --> CU_LIST
    DWARF --> FUNC_LIST
    DWARF --> RANGES
    
    SECTIONS --> SEC_ID
    SECTIONS --> SEC_DATA
    
    ABBREV_LIST --> ABBREV_TABLE
    ABBREV_TABLE --> ABBREV
    ABBREV --> ABBREV_ATTR
    
    CU_LIST --> CU
    CU --> CU_VERSION
    CU --> CU_FORMAT
    CU --> CU_DIE
    CU --> CU_CACHE
```

**Dwarf Type and Its Key Data Structures**

Sources: [lib/std/debug/Dwarf.zig:27-73](), [lib/std/debug/Dwarf.zig:75-112](), [lib/std/debug/Dwarf.zig:114-164]()

### Initialization and Scanning

The `Dwarf` type requires a two-phase initialization:

1. **Section loading**: The caller populates the `sections` array with raw section data
2. **Scanning**: The `open` function scans compilation units and functions

```mermaid
graph LR
    INIT["Dwarf instance<br/>sections populated"]
    OPEN["Dwarf.open(gpa, endian)"]
    SCAN_FUNCS["scanAllFunctions()"]
    SCAN_CUS["scanAllCompileUnits()"]
    READY["Ready for queries"]
    
    INIT --> OPEN
    OPEN --> SCAN_FUNCS
    SCAN_FUNCS --> SCAN_CUS
    SCAN_CUS --> READY
    
    SCAN_FUNCS -.populates.-> FUNC_LIST["func_list"]
    SCAN_FUNCS -.populates.-> ABBREV["abbrev_table_list"]
    SCAN_CUS -.populates.-> CU_LIST["compile_unit_list"]
```

**DWARF Initialization Flow**

The scanning process involves:
- Reading the `.debug_info` section sequentially
- Parsing unit headers to determine format (32-bit vs 64-bit)
- Loading abbreviation tables from `.debug_abbrev`
- Parsing DIEs (Debug Information Entries) for functions and compilation units
- Building lookup tables for efficient PC-to-function mapping

Sources: [lib/std/debug/Dwarf.zig:308-311](), [lib/std/debug/Dwarf.zig:376-566](), [lib/std/debug/Dwarf.zig:568-657]()

### DIE (Debug Information Entry) Parsing

DIEs are the fundamental unit of DWARF information. Each DIE has a tag (e.g., `DW_TAG_subprogram` for functions), a set of attributes, and optionally child DIEs.

```mermaid
graph TB
    subgraph "DIE Structure"
        DIE["Die<br/>tag_id + has_children + attrs[]"]
        ATTR["Die.Attr<br/>id + value"]
        FORM_VALUE["FormValue<br/>union of value types"]
    end
    
    subgraph "FormValue Types"
        FV_ADDR["addr: u64"]
        FV_ADDRX["addrx: u64<br/>(indirect)"]
        FV_BLOCK["block: []const u8"]
        FV_UDATA["udata: u64"]
        FV_SDATA["sdata: i64"]
        FV_STRING["string: [:0]const u8"]
        FV_STRP["strp: u64<br/>(offset into .debug_str)"]
        FV_STRX["strx: u64<br/>(indirect)"]
        FV_EXPRLOC["exprloc: []const u8<br/>(DWARF expression)"]
        FV_REF["ref: u64<br/>(DIE reference)"]
    end
    
    DIE --> ATTR
    ATTR --> FORM_VALUE
    
    FORM_VALUE --> FV_ADDR
    FORM_VALUE --> FV_ADDRX
    FORM_VALUE --> FV_BLOCK
    FORM_VALUE --> FV_UDATA
    FORM_VALUE --> FV_SDATA
    FORM_VALUE --> FV_STRING
    FORM_VALUE --> FV_STRP
    FORM_VALUE --> FV_STRX
    FORM_VALUE --> FV_EXPRLOC
    FORM_VALUE --> FV_REF
```

**DIE and FormValue Structure**

The `parseDie` function reads a DIE from the instruction stream:
1. Reads the abbreviation code (LEB128)
2. Looks up the abbreviation in the abbreviation table
3. Reads each attribute value according to its form
4. Returns a `Die` struct with parsed attributes

Sources: [lib/std/debug/Dwarf.zig:205-298](), [lib/std/debug/Dwarf.zig:166-203]()

## Source Location Resolution

### Line Number Program

DWARF encodes source location information using a line number program - a sequence of opcodes that incrementally builds a table mapping program counter values to source file/line/column locations.

```mermaid
graph TB
    subgraph "Line Number Program Execution"
        HEADER["Line Program Header<br/>version + directories + files"]
        INIT_STATE["Initial State<br/>address=0, line=1, file=1"]
        OPCODES["Line Program Opcodes<br/>special, standard, extended"]
        STATE_MACHINE["State Machine<br/>address, line, column, file"]
        LINE_TABLE["Line Table<br/>HashMap(u64, LineEntry)"]
    end
    
    subgraph "State Transitions"
        ADVANCE_PC["advance_pc<br/>increment address"]
        ADVANCE_LINE["advance_line<br/>increment line"]
        SET_FILE["set_file<br/>change current file"]
        COPY["copy<br/>emit row to table"]
        SPECIAL["special opcode<br/>advance both PC and line"]
    end
    
    HEADER --> INIT_STATE
    INIT_STATE --> OPCODES
    OPCODES --> STATE_MACHINE
    
    STATE_MACHINE --> ADVANCE_PC
    STATE_MACHINE --> ADVANCE_LINE
    STATE_MACHINE --> SET_FILE
    STATE_MACHINE --> COPY
    STATE_MACHINE --> SPECIAL
    
    COPY --> LINE_TABLE
    SPECIAL --> LINE_TABLE
```

**Line Number Program State Machine**

Sources: [lib/std/debug/Dwarf.zig:1129-1399]()

### Source Location Cache

To avoid re-parsing the line number program on every query, `CompileUnit` maintains an optional `SrcLocCache`:

```mermaid
graph LR
    subgraph "SrcLocCache"
        LINE_TABLE["line_table<br/>AutoArrayHashMap(u64, LineEntry)"]
        DIRECTORIES["directories: []FileEntry"]
        FILES["files: []FileEntry"]
        VERSION["version: u16"]
    end
    
    subgraph "LineEntry"
        LE_LINE["line: u32"]
        LE_COL["column: u32"]
        LE_FILE["file: u32<br/>(index into files[])"]
    end
    
    subgraph "FileEntry"
        FE_DIR["dir_index: u32"]
        FE_PATH["path: [:0]const u8"]
        FE_MTIME["mtime: u64"]
        FE_SIZE["size: u64"]
    end
    
    LINE_TABLE --> LE_LINE
    LINE_TABLE --> LE_COL
    LINE_TABLE --> LE_FILE
    
    DIRECTORIES --> FE_DIR
    FILES --> FE_DIR
    FILES --> FE_PATH
```

**Source Location Cache Structure**

The `findSource` method performs binary search on the sorted line table keys to find the line entry for a given address.

Sources: [lib/std/debug/Dwarf.zig:129-163](), [lib/std/debug/Dwarf.zig:1400-1416]()

### Symbol and Location Lookup

The high-level query interface provides:
- `getSymbolName(address)`: Returns function name for a PC
- `getLineNumberInfo(gpa, endian, compile_unit, address)`: Returns source location

```mermaid
graph TB
    QUERY["Query: address"]
    
    subgraph "Symbol Lookup"
        FIND_FUNC["Search func_list<br/>for PC in range"]
        FUNC_NAME["Return Func.name"]
    end
    
    subgraph "Source Location Lookup"
        FIND_CU["Find compile_unit<br/>containing address"]
        ENSURE_CACHE["Ensure src_loc_cache<br/>is populated"]
        BINARY_SEARCH["Binary search<br/>line_table keys"]
        RESOLVE_FILE["Resolve file path<br/>from directories + files"]
        RETURN_LOC["Return SourceLocation<br/>file + line + column"]
    end
    
    QUERY --> FIND_FUNC
    FIND_FUNC --> FUNC_NAME
    
    QUERY --> FIND_CU
    FIND_CU --> ENSURE_CACHE
    ENSURE_CACHE --> BINARY_SEARCH
    BINARY_SEARCH --> RESOLVE_FILE
    RESOLVE_FILE --> RETURN_LOC
```

**Symbol and Source Location Query Flow**

Sources: [lib/std/debug/Dwarf.zig:349-365](), [lib/std/debug/Dwarf.zig:1400-1416]()

## Stack Unwinding with DWARF

### Unwind Sections and FDEs

DWARF provides call frame information (CFI) through either `.eh_frame` (LSB Core standard) or `.debug_frame` (pure DWARF) sections. These sections contain Frame Description Entries (FDEs) and Common Information Entries (CIEs).

```mermaid
graph TB
    subgraph "Dwarf.Unwind Structure"
        UNWIND["Unwind"]
        FRAME_SEC["frame_section<br/>id + vaddr + bytes"]
        LOOKUP["lookup<br/>?union{eh_frame_hdr, sorted_fdes}"]
        CIE_LIST["cie_list<br/>MultiArrayList"]
    end
    
    subgraph "Entry Types"
        ENTRY_HEADER["EntryHeader<br/>union{cie, fde, terminator}"]
        CIE["CommonInformationEntry<br/>version + code_align + data_align + return_reg + initial_instructions"]
        FDE["FrameDescriptionEntry<br/>pc_begin + pc_range + instructions"]
    end
    
    subgraph "Fast Lookup"
        EH_HDR["EhFrameHeader<br/>parsed from .eh_frame_hdr"]
        SEARCH_TABLE["SearchTable<br/>binary searchable PC->FDE"]
        SORTED_FDES["sorted_fdes<br/>built by prepare()"]
    end
    
    UNWIND --> FRAME_SEC
    UNWIND --> LOOKUP
    UNWIND --> CIE_LIST
    
    FRAME_SEC --> ENTRY_HEADER
    ENTRY_HEADER --> CIE
    ENTRY_HEADER --> FDE
    
    LOOKUP --> EH_HDR
    LOOKUP --> SORTED_FDES
    EH_HDR --> SEARCH_TABLE
```

**Unwind Structure and Entry Types**

The `Unwind` type provides:
- `initEhFrameHdr()`: Initialize from `.eh_frame_hdr` section
- `initSection()`: Initialize from `.eh_frame` or `.debug_frame` section
- `prepare()`: Scan CIEs and optionally build search table
- `lookupPc()`: Find FDE for a given program counter
- `getFde()`: Parse and return a specific FDE and its CIE

Sources: [lib/std/debug/Dwarf/Unwind.zig:1-110](), [lib/std/debug/Dwarf/Unwind.zig:244-308](), [lib/std/debug/Dwarf/Unwind.zig:310-507]()

### CFI Virtual Machine

Call Frame Instructions (CFI) are interpreted by a virtual machine that maintains a table of register rules for each program counter.

```mermaid
graph TB
    subgraph "VirtualMachine State"
        VM["VirtualMachine"]
        COLUMNS["columns<br/>ArrayList(Column)"]
        STACK["stack<br/>saved states"]
        CURRENT_ROW["current_row: Row<br/>offset + cfa + columns"]
        CIE_ROW["cie_row: ?Row<br/>cached initial state"]
    end
    
    subgraph "Row Contents"
        ROW["Row"]
        CFA_RULE["cfa: CfaRule<br/>union{none, reg_off, expression}"]
        COL_RANGE["columns: ColumnRange<br/>start + len into VM.columns"]
    end
    
    subgraph "Column Contents"
        COLUMN["Column"]
        REG["register: u8"]
        RULE["rule: RegisterRule"]
    end
    
    subgraph "RegisterRule Types"
        RR_DEFAULT["default"]
        RR_UNDEFINED["undefined"]
        RR_SAME["same_value"]
        RR_OFFSET["offset: i64"]
        RR_VAL_OFFSET["val_offset: i64"]
        RR_REGISTER["register: u8"]
        RR_EXPR["expression: []const u8"]
        RR_VAL_EXPR["val_expression: []const u8"]
    end
    
    VM --> COLUMNS
    VM --> STACK
    VM --> CURRENT_ROW
    VM --> CIE_ROW
    
    CURRENT_ROW --> CFA_RULE
    CURRENT_ROW --> COL_RANGE
    
    COL_RANGE --> COLUMN
    COLUMN --> REG
    COLUMN --> RULE
    
    RULE --> RR_DEFAULT
    RULE --> RR_UNDEFINED
    RULE --> RR_SAME
    RULE --> RR_OFFSET
    RULE --> RR_VAL_OFFSET
    RULE --> RR_REGISTER
    RULE --> RR_EXPR
    RULE --> RR_VAL_EXPR
```

**CFI Virtual Machine State Structure**

The virtual machine processes CFI instructions to build a `Row` for a target PC:
1. Initialize from CIE's `initial_instructions`
2. Process FDE's `instructions` until target PC is reached
3. Return the `Row` containing register rules

Key instruction types:
- `advance_loc`: Move to a new PC
- `def_cfa`: Define canonical frame address rule
- `offset`: Set register rule to `[CFA + offset]`
- `register`: Set register rule to another register's value
- `remember_state` / `restore_state`: Save/restore entire rule set

Sources: [lib/std/debug/Dwarf/Unwind/VirtualMachine.zig:1-127](), [lib/std/debug/Dwarf/Unwind/VirtualMachine.zig:175-286]()

### SelfUnwinder Integration

The `SelfUnwinder` type bridges DWARF unwinding to the stack tracing API:

```mermaid
graph TB
    subgraph "SelfUnwinder"
        UNWINDER["SelfUnwinder"]
        CPU_STATE["cpu_state<br/>cpu_context.Native"]
        PC["pc: usize"]
        CFI_VM["cfi_vm<br/>Unwind.VirtualMachine"]
        EXPR_VM["expr_vm<br/>expression.StackMachine"]
    end
    
    subgraph "CacheEntry"
        CACHE["CacheEntry"]
        CACHE_PC["pc: usize"]
        CACHE_CIE["cie: *const CIE"]
        CACHE_CFA["cfa_rule: CfaRule"]
        CACHE_RULES["rules: [32]RegisterRule"]
    end
    
    subgraph "Unwind Flow"
        COMPUTE["computeRules()<br/>PC -> CacheEntry"]
        LOOKUP_FDE["lookupPc() in Unwind"]
        RUN_VM["runTo() in VirtualMachine"]
        APPLY["next()<br/>apply rules to cpu_state"]
        EVAL_EXPR["evaluate DWARF expressions"]
        UPDATE_STATE["update cpu_state + pc"]
    end
    
    UNWINDER --> CPU_STATE
    UNWINDER --> PC
    UNWINDER --> CFI_VM
    UNWINDER --> EXPR_VM
    
    COMPUTE --> LOOKUP_FDE
    LOOKUP_FDE --> RUN_VM
    RUN_VM --> CACHE
    
    CACHE --> CACHE_PC
    CACHE --> CACHE_CIE
    CACHE --> CACHE_CFA
    CACHE --> CACHE_RULES
    
    APPLY --> EVAL_EXPR
    EVAL_EXPR --> UPDATE_STATE
```

**SelfUnwinder and Caching Strategy**

The unwinder uses a fixed-size hash table to cache computed rules, avoiding repeated CFI interpretation for the same PCs during stack traces.

Sources: [lib/std/debug/Dwarf/SelfUnwinder.zig:1-123](), [lib/std/debug/Dwarf/SelfUnwinder.zig:163-256]()

## DWARF Expression Evaluation

### Expression Context and Stack Machine

DWARF expressions are used in various contexts (location descriptions, CFI, etc.) and are evaluated by a stack machine.

```mermaid
graph TB
    subgraph "StackMachine Configuration"
        OPTIONS["Options<br/>addr_size + endian + call_frame_context"]
        CONTEXT["Context<br/>format + compile_unit + cpu_context + cfa"]
    end
    
    subgraph "Stack Machine State"
        SM["StackMachine"]
        STACK["stack<br/>ArrayList(Value)"]
    end
    
    subgraph "Value Types"
        VAL_GENERIC["generic: addr_type"]
        VAL_REGVAL["regval_type<br/>type_offset + type_size + value"]
        VAL_CONST["const_type<br/>type_offset + value_bytes"]
    end
    
    subgraph "Expression Opcodes"
        OP_ADDR["DW_OP_addr<br/>push address"]
        OP_REG["DW_OP_reg*<br/>push register value"]
        OP_BREG["DW_OP_breg*<br/>push [reg + offset]"]
        OP_DEREF["DW_OP_deref<br/>dereference TOS"]
        OP_ARITH["DW_OP_plus/minus/mul/div<br/>arithmetic"]
        OP_STACK["DW_OP_dup/drop/swap<br/>stack manipulation"]
        OP_CALL["DW_OP_call*<br/>call sub-expression"]
    end
    
    OPTIONS --> SM
    CONTEXT --> SM
    SM --> STACK
    
    STACK --> VAL_GENERIC
    STACK --> VAL_REGVAL
    STACK --> VAL_CONST
    
    SM -.evaluates.-> OP_ADDR
    SM -.evaluates.-> OP_REG
    SM -.evaluates.-> OP_BREG
    SM -.evaluates.-> OP_DEREF
    SM -.evaluates.-> OP_ARITH
    SM -.evaluates.-> OP_STACK
    SM -.evaluates.-> OP_CALL
```

**Expression Stack Machine Structure**

The stack machine provides:
- `run()`: Execute an expression to completion
- `step()`: Execute a single opcode
- Type safety for typed DWARF values
- Integration with CPU context for register access

Key expression features:
- Register value access via `cpu_context`
- Memory dereference via pointer reads
- Arithmetic and logical operations
- Control flow (skip, branch)
- Sub-expression calls (for DW_OP_call*)

Sources: [lib/std/debug/Dwarf/expression.zig:19-70](), [lib/std/debug/Dwarf/expression.zig:72-159](), [lib/std/debug/Dwarf/expression.zig:322-755]()

## Platform Integration

### SelfInfo Implementations

Platform-specific code integrates DWARF through `SelfInfo` implementations:

| Platform | Implementation | DWARF Usage |
|----------|----------------|-------------|
| Linux/ELF | `SelfInfo/Elf.zig` | `ElfFile` loads DWARF sections, `Dwarf` for queries, `Unwind` for unwinding |
| macOS/Mach-O | `SelfInfo/MachO.zig` | `MachOFile` loads split debug info, compact unwind with DWARF fallback |
| Windows/PE | `SelfInfo/Windows.zig` | Loads PDB or DWARF from external file |

```mermaid
graph TB
    subgraph "ELF Integration"
        ELF_SI["Elf.zig SelfInfo"]
        ELF_MODULES["modules: ArrayList(Module)"]
        ELF_RANGES["ranges: ArrayList(Range)"]
        ELF_MODULE["Module<br/>load_offset + name + gnu_eh_frame"]
        ELF_LOADED["LoadedElf<br/>file: ElfFile + scanned_dwarf"]
        ELF_UNWIND["UnwindSections<br/>buf: [2]Dwarf.Unwind"]
    end
    
    subgraph "ElfFile"
        EF["ElfFile"]
        EF_DWARF["dwarf: ?Dwarf"]
        EF_EH_FRAME["eh_frame: ?UnwindSection"]
        EF_DEBUG_FRAME["debug_frame: ?UnwindSection"]
        EF_SYMTAB["symtab: ?SymtabSection"]
    end
    
    subgraph "Query Flow"
        QUERY["getSymbol(address)"]
        FIND_MOD["findModule()<br/>scan ranges, dl_iterate_phdr"]
        LOAD_ELF["getLoadedElf()<br/>mmap + parse"]
        DWARF_OPEN["dwarf.open()<br/>scan CUs"]
        DWARF_QUERY["dwarf.getSymbol()"]
    end
    
    ELF_SI --> ELF_MODULES
    ELF_SI --> ELF_RANGES
    ELF_MODULES --> ELF_MODULE
    ELF_MODULE --> ELF_LOADED
    ELF_MODULE --> ELF_UNWIND
    
    ELF_LOADED --> EF
    EF --> EF_DWARF
    EF --> EF_EH_FRAME
    EF --> EF_DEBUG_FRAME
    EF --> EF_SYMTAB
    
    QUERY --> FIND_MOD
    FIND_MOD --> LOAD_ELF
    LOAD_ELF --> DWARF_OPEN
    DWARF_OPEN --> DWARF_QUERY
```

**ELF Platform DWARF Integration**

The ELF implementation:
1. Uses `dl_iterate_phdr` to enumerate loaded modules
2. Memory-maps ELF files and searches for external debug info
3. Lazily initializes `Dwarf` on first symbol query
4. Caches `Unwind` sections for efficient unwinding

Sources: [lib/std/debug/SelfInfo/Elf.zig:1-508](), [lib/std/debug/ElfFile.zig:1-93]()

### Coverage Integration

The `Coverage` type uses DWARF to resolve program counter addresses to source locations for code coverage:

```mermaid
graph LR
    COVERAGE["Coverage"]
    DIRS["directories<br/>ArrayHashMap(String, void)"]
    FILES["files<br/>ArrayHashMap(File, void)"]
    STRINGS["string_bytes<br/>ArrayList(u8)"]
    
    RESOLVE["resolveAddressesDwarf()"]
    PC_ADDRS["sorted_pc_addrs: []const u64"]
    OUTPUT["output: []SourceLocation"]
    
    COVERAGE --> DIRS
    COVERAGE --> FILES
    COVERAGE --> STRINGS
    
    RESOLVE --> PC_ADDRS
    PC_ADDRS --> RANGES["binary search ranges"]
    RANGES --> CU["find CompileUnit"]
    CU --> LINE_TABLE["populate src_loc_cache"]
    LINE_TABLE --> OUTPUT
```

**Coverage System Integration**

The coverage system maintains global indices for directories and files across all loaded modules, allowing efficient deduplication when resolving many addresses.

Sources: [lib/std/debug/Coverage.zig:1-249]()

---

