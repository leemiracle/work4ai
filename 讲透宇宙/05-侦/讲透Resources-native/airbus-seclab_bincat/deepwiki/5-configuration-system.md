<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-seclab/bincat · page 5 Configuration System · fetched 2026-11-16 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ocaml/src/frontend/lexer.mll](ocaml/src/frontend/lexer.mll)
- [ocaml/src/frontend/parser.mly](ocaml/src/frontend/parser.mly)
- [ocaml/src/main.ml](ocaml/src/main.ml)
- [ocaml/src/utils/config.ml](ocaml/src/utils/config.ml)
- [python/idabincat/conf/default.ini](python/idabincat/conf/default.ini)

</details>



The Configuration System is BinCAT's central component for parsing and managing analysis parameters through INI-style configuration files. It bridges user-specified analysis settings with the internal data structures used by the abstract interpretation engine, providing validation, type conversion, and architecture-specific parameter handling.

For information about the specific format and parameters available in configuration files, see [Configuration Format](#5.1).

## Architecture Overview

The Configuration System consists of three main components: a lexical analyzer, a parser, and a configuration storage module that work together to transform INI files into internal data structures.

### Configuration Processing Pipeline

```mermaid
graph TD
    ConfigFile["Configuration File<br/>(*.ini)"] --> Lexer["Lexer<br/>(lexer.mll)"]
    Lexer --> Parser["Parser<br/>(parser.mly)"]
    Parser --> Validator["Validation Logic<br/>(mandatory_keys check)"]
    Validator --> ConfigModule["Config Module<br/>(config.ml)"]
    
    ConfigModule --> AnalysisEngine["Analysis Engine<br/>(interpreter.ml)"]
    ConfigModule --> ArchDecoder["Architecture Decoders<br/>(x86decoder.ml, etc.)"]
    ConfigModule --> StateInit["State Initialization<br/>(domains)"]
    
    subgraph "Parser Components"
        Lexer
        Parser
        Validator
    end
    
    subgraph "Configuration Storage"
        ConfigModule
        GlobalVars["Global Variables<br/>(!Config.architecture, etc.)"]
        HashTables["Hash Tables<br/>(tainting_rules, etc.)"]
        ConfigModule --> GlobalVars
        ConfigModule --> HashTables
    end
```

Sources: [ocaml/src/frontend/lexer.mll:1-256](), [ocaml/src/frontend/parser.mly:1-634](), [ocaml/src/utils/config.ml:1-377]()

### Parser Architecture

```mermaid
graph TD
    subgraph "Lexical Analysis"
        Keywords["Keywords Table<br/>(Hashtbl.t)"]
        Tokens["Token Generation<br/>(STRING, INT, etc.)"]
        ByteReading["Byte String Reading<br/>(read_bytes function)"]
    end
    
    subgraph "Syntactic Analysis"
        Grammar["Grammar Rules<br/>(section, program_item, etc.)"]
        Sections["Section Parsing<br/>(PROGRAM, ANALYZER, STATE)"]
        Validation["Mandatory Key Validation<br/>(mandatory_keys hashtbl)"]
    end
    
    subgraph "Semantic Actions"
        GlobalUpdate["Global Variable Updates<br/>(Config.architecture := a)"]
        TableUpdate["Table Population<br/>(Hashtbl.replace operations)"]
        TypeConversion["Type Conversion<br/>(Z.to_int, update_boolean)"]
    end
    
    Keywords --> Tokens
    Tokens --> Grammar
    Grammar --> Sections
    Sections --> Validation
    Validation --> GlobalUpdate
    GlobalUpdate --> TableUpdate
    TableUpdate --> TypeConversion
```

Sources: [ocaml/src/frontend/lexer.mll:24-141](), [ocaml/src/frontend/parser.mly:44-161](), [ocaml/src/frontend/parser.mly:92-111]()

## Configuration Sections

The configuration system supports multiple sections, each handling different aspects of the analysis setup:

| Section | Purpose | Key Components |
|---------|---------|----------------|
| `[program]` | Binary file and architecture settings | `architecture`, `format`, `filepath`, `call_conv` |
| `[analyzer]` | Analysis parameters and limits | `unroll`, `analysis_ep`, `analysis`, `loglevel` |
| `[state]` | Initial register and memory state | `reg[...]`, `mem[...]`, `heap[...]` |
| `[sections]` | Binary section mapping | `section[name]` with virtual/raw addresses |
| `[libraries]` | Function tainting rules | Library name with function specifications |
| `[assert]` | Assertion rules for validation | `U` (untainted), `T` (tainted) function calls |
| `[imports]` | Import function mappings | Address to library/function name mappings |
| `[override]` | State overrides at specific addresses | Register, memory, and heap overrides |

### Architecture-Specific Sections

```mermaid
graph TD
    ArchSection["Architecture-Specific Sections"] --> X86Section["[x86] Section"]
    ArchSection --> X64Section["[x64] Section"]
    ArchSection --> ARMSection["[armv7]/[armv8] Sections"]
    ArchSection --> PPCSection["[powerpc]/[powerpc64] Sections"]
    ArchSection --> RISCVSection["[rv32i]/[rv64i] Sections"]
    
    X86Section --> X86Config["mem_model = flat/segmented<br/>cs, ds, ss, es, fs, gs<br/>gdt[index] = value"]
    X64Section --> X64Config["cs, ds, ss, es, fs, gs<br/>fs_base, gs_base<br/>gdt[index] = value"]
    ARMSection --> ARMConfig["endianness = little/big"]
    PPCSection --> PPCConfig["endianness = little/big<br/>processor_version = int"]
    RISCVSection --> RISCVConfig["(architecture-specific settings)"]
    
    subgraph "Validation"
        MandatoryCheck["Mandatory Key Checking<br/>(x86_mandatory_keys, x64_mandatory_keys)"]
        X86Config --> MandatoryCheck
        X64Config --> MandatoryCheck
    end
```

Sources: [ocaml/src/frontend/parser.mly:62-111](), [ocaml/src/frontend/parser.mly:426-494](), [ocaml/src/frontend/parser.mly:452-476]()

## Configuration Data Structures

The configuration system uses a variety of OCaml data types to represent different aspects of the analysis configuration:

### Core Configuration Types

```mermaid
graph TD
    ConfigTypes["Configuration Types"] --> BasicTypes["Basic Types"]
    ConfigTypes --> ComplexTypes["Complex Types"]
    ConfigTypes --> GlobalVars["Global Variables"]
    
    BasicTypes --> ArchType["archi_t<br/>(X86, X64, ARMv7, etc.)"]
    BasicTypes --> FormatType["format_t<br/>(PE, ELF, RAW, etc.)"]
    BasicTypes --> CallConvType["call_conv_t<br/>(CDECL, STDCALL, etc.)"]
    BasicTypes --> AnalysisType["analysis_t<br/>(Forward/Backward)"]
    
    ComplexTypes --> TaintType["tvalue<br/>(Taint_all, Taint, etc.)"]
    ComplexTypes --> ContentType["cvalue<br/>(Content, Bytes, etc.)"]
    ComplexTypes --> FunType["fun_t<br/>(Fun_name, Fun_addr)"]
    
    GlobalVars --> ArchVar["architecture: archi_t ref"]
    GlobalVars --> CallConvVar["call_conv: call_conv_t ref"]
    GlobalVars --> EpVar["ep: Z.t ref"]
    GlobalVars --> UnrollVar["unroll: int ref"]
```

Sources: [ocaml/src/utils/config.ml:49-58](), [ocaml/src/utils/config.ml:110-119](), [ocaml/src/utils/config.ml:168-187](), [ocaml/src/utils/config.ml:225-227]()

### Hash Tables for Rules and Mappings

```mermaid
graph TD
    HashTables["Configuration Hash Tables"] --> TaintingRules["tainting_rules<br/>((string * string), (call_conv_t * taint_t option * taint_t list))"]
    HashTables --> TypingRules["typing_rules<br/>(string, TypedC.ftyp)"]
    HashTables --> ImportTbl["import_tbl<br/>(Z.t, (string * string))"]
    HashTables --> FunSkipTbl["funSkipTbl<br/>(fun_t, Z.t * ((cvalue option * tvalue list) option))"]
    HashTables --> RegOverride["reg_override<br/>(Z.t, ((string * (Register.t -> (cvalue option * tvalue list))) list))"]
    HashTables --> MemOverride["mem_override<br/>(Z.t, ((Z.t * int) * (cvalue option * tvalue list)) list)"]
    HashTables --> AssertTbl["assert_untainted_functions<br/>assert_tainted_functions<br/>(Z.t, taint_t list)"]
    
    TaintingRules --> LibraryFunc["Library Function<br/>Taint Specifications"]
    TypingRules --> FuncTypes["Function Type<br/>Information"]
    ImportTbl --> ImportMapping["Import Address<br/>to Function Mapping"]
    FunSkipTbl --> SkipSpecs["Function Skip<br/>Specifications"]
    RegOverride --> StateOverride["State Override<br/>at Addresses"]
    MemOverride --> StateOverride
    AssertTbl --> AssertRules["Assertion Rules<br/>for Validation"]
```

Sources: [ocaml/src/utils/config.ml:232-236](), [ocaml/src/utils/config.ml:253-254](), [ocaml/src/utils/config.ml:263-271]()

## Validation System

The configuration parser includes a comprehensive validation system that ensures all mandatory parameters are provided and validates architecture-specific requirements:

### Mandatory Parameter Validation

```mermaid
graph TD
    MandatoryValidation["Mandatory Parameter Validation"] --> MandatoryKeys["mandatory_keys<br/>(Hashtbl.t)"]
    MandatoryValidation --> ArchMandatory["Architecture-Specific<br/>Mandatory Keys"]
    
    MandatoryKeys --> GlobalMandatory["Global Mandatory Items<br/>(MODE, CALL_CONV, MEM_SZ, etc.)"]
    
    ArchMandatory --> X86Mandatory["x86_mandatory_keys<br/>(SS, DS, CS, ES, FS, GS, GDT, MEM_MODEL)"]
    ArchMandatory --> X64Mandatory["x64_mandatory_keys<br/>(SS, DS, CS, ES, FS, GS, GDT, FS_BASE, GS_BASE)"]
    
    subgraph "Validation Process"
        UpdateMandatory["update_mandatory function<br/>(marks keys as provided)"]
        CheckContext["check_context function<br/>(validates all required keys)"]
        
        GlobalMandatory --> UpdateMandatory
        X86Mandatory --> UpdateMandatory
        X64Mandatory --> UpdateMandatory
        UpdateMandatory --> CheckContext
    end
    
    CheckContext --> ValidationResult["Validation Result<br/>(abort if missing items)"]
```

Sources: [ocaml/src/frontend/parser.mly:44-60](), [ocaml/src/frontend/parser.mly:62-88](), [ocaml/src/frontend/parser.mly:102-111](), [ocaml/src/frontend/parser.mly:121-161]()

## Integration with Analysis Engine

The Configuration System integrates with other BinCAT components through global variables and hash tables that are consulted throughout the analysis process:

### Configuration Usage Flow

```mermaid
graph TD
    ConfigParsing["Configuration Parsing<br/>(parser.mly)"] --> ConfigStorage["Configuration Storage<br/>(config.ml globals)"]
    
    ConfigStorage --> AnalysisEngine["Analysis Engine"]
    ConfigStorage --> ArchDecoder["Architecture Decoders"]
    ConfigStorage --> StateInit["State Initialization"]
    
    AnalysisEngine --> UnrollLimits["Unroll Limits<br/>(!Config.unroll)"]
    AnalysisEngine --> EntryPoint["Entry Point<br/>(!Config.ep)"]
    AnalysisEngine --> AnalysisType["Analysis Type<br/>(!Config.analysis)"]
    
    ArchDecoder --> Architecture["Architecture<br/>(!Config.architecture)"]
    ArchDecoder --> CallConv["Calling Convention<br/>(!Config.call_conv)"]
    ArchDecoder --> ImportRules["Import Rules<br/>(Config.import_tbl)"]
    
    StateInit --> RegisterInit["Register Initialization<br/>(!Config.register_content)"]
    StateInit --> MemoryInit["Memory Initialization<br/>(!Config.memory_content)"]
    StateInit --> TaintRules["Taint Rules<br/>(Config.tainting_rules)"]
    
    subgraph "Runtime Configuration Access"
        GlobalAccess["Global Variable Access<br/>(direct reference)"]
        TableLookup["Hash Table Lookup<br/>(Hashtbl.find operations)"]
    end
```

Sources: [ocaml/src/utils/config.ml:95-148](), [ocaml/src/utils/config.ml:232-271](), [ocaml/src/main.ml:24-51]()

The Configuration System serves as the central hub for all analysis parameters, ensuring that user-specified settings are properly validated, converted to appropriate data types, and made available to all components of the BinCAT analysis engine through a well-defined interface of global variables and lookup tables.

---

