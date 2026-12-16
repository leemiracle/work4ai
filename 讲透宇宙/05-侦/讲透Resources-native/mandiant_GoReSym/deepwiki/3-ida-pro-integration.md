<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/GoReSym · page 3 IDA Pro Integration · fetched 2026-11-16 -->

# IDA Pro Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IDAPython/goresym_rename.py](IDAPython/goresym_rename.py)
- [main.go](main.go)
- [objfile/objfile.go](objfile/objfile.go)

</details>



## Purpose and Scope

This page explains how GoReSym integrates with IDA Pro to transform stripped Go binaries into fully annotated reverse engineering databases. It covers the integration workflow, the data that gets imported, and the benefits of using this approach. The integration operates through the `goresym_rename.py` IDAPython script, which consumes GoReSym's JSON output and systematically populates IDA's type, function, and name databases.

For step-by-step instructions on running the script, see [Running the IDA Script](#3.1). For detailed technical explanation of the import phases, see [How Types Are Applied](#3.2).

## Overview

The IDA Pro integration bridges GoReSym's extracted metadata with IDA's database through a specialized IDAPython script. This script transforms raw JSON metadata into structured IDA database entries, enabling advanced reverse engineering capabilities on stripped Go binaries.

### Integration Workflow

```mermaid
graph LR
    A["Go Binary"] --> B["GoReSym CLI"]
    B --> C["JSON Output<br/>(ExtractMetadata)"]
    C --> D["goresym_rename.py<br/>IDAPython Script"]
    D --> E["IDA Database<br/>(Enhanced)"]
    
    E --> F["Type Database"]
    E --> G["Function Database"]
    E --> H["Name Database"]
    
    F --> I["Improved Decompilation"]
    G --> I
    H --> I
```

**Sources:** [IDAPython/goresym_rename.py:101-168](), [main.go:54-67]()

The workflow operates in three stages:

1. **Extraction:** GoReSym analyzes the binary and produces `ExtractMetadata` containing types, functions, and runtime structure locations
2. **Import:** The IDAPython script reads the JSON and applies it to IDA's databases
3. **Enhancement:** IDA's analysis engine uses the imported metadata to improve disassembly and decompilation

## Data Flow from GoReSym to IDA

The `ExtractMetadata` structure produced by GoReSym contains several categories of information that the IDA script consumes:

| JSON Field | IDA Target | Purpose |
|------------|-----------|---------|
| `Types` | Type Library | Struct and type definitions for C reconstruction |
| `Interfaces` | Type Library | Interface type metadata |
| `UserFunctions` | Function Database | User-defined function boundaries and names |
| `StdFunctions` | Function Database | Standard library function boundaries and names |
| `TabMeta.VA` | Name Database | Address of `runtime_pclntab` |
| `ModuleMeta.VA` | Name Database | Address of `runtime_firstmoduledata` |

**Sources:** [main.go:54-67](), [IDAPython/goresym_rename.py:105-167]()

### Type Metadata Structure

Each type in the `Types` array contains reconstruction information specifically formatted for IDA's type parser:

```mermaid
graph TB
    Type["Type Object"]
    Type --> VA["VA: uint64<br/>Memory address"]
    Type --> Str["Str: string<br/>Go-style name"]
    Type --> CStr["CStr: string<br/>C-style name"]
    Type --> Kind["Kind: string<br/>Struct/Interface/Ptr/etc"]
    Type --> Reconstructed["Reconstructed: string<br/>Go syntax definition"]
    Type --> CReconstructed["CReconstructed: string<br/>C syntax for IDA parser"]
    
    CReconstructed --> IDA["ida_typeinf.idc_parse_types"]
```

**Sources:** [objfile/objfile.go:700-709](), [IDAPython/goresym_rename.py:129-145]()

The `CReconstructed` field is critical—it contains C-style type definitions that IDA's type parser can understand. For example, a Go struct becomes a C struct definition with appropriate field types and names.

## IDA Script Architecture

The `goresym_rename.py` script implements a structured import process that handles IDA's parsing constraints and dependencies:

```mermaid
graph TB
    Main["main(json_file)"]
    
    Main --> Phase1["Phase 1:<br/>Import Primitives"]
    Main --> Phase2["Phase 2:<br/>Forward Declare Structs"]
    Main --> Phase3["Phase 3:<br/>Import Type Definitions"]
    Main --> Phase4["Phase 4:<br/>Define Functions"]
    Main --> Phase5["Phase 5:<br/>Rename Runtime Structures"]
    
    Phase1 --> Prim["import_primitives()<br/>Go types → IDA types"]
    Phase2 --> Fwd["forward_declare_structs()<br/>Prevent incomplete types"]
    Phase3 --> Types["Process Types array<br/>idc_parse_types()"]
    Phase4 --> Funcs["Process Functions arrays<br/>add_func() + set_name()"]
    Phase5 --> Runtime["Rename pclntab/moduledata<br/>set_name()"]
    
    Types --> Apply["apply_tinfo()<br/>Apply type to VA"]
```

**Sources:** [IDAPython/goresym_rename.py:101-168]()

### Phase Ordering Rationale

The phases execute in a specific order to satisfy IDA's type system dependencies:

1. **Primitives First:** IDA must know about Go primitive types (`string`, `uint8`, `complex64_t`) before parsing complex types that reference them
2. **Forward Declarations:** Prevents IDA from creating incorrect placeholder types when parsing pointer typedefs
3. **Reverse Order Import:** Types are imported in reverse order (`[::-1]`) to handle dependency chains where later types reference earlier ones
4. **Functions After Types:** Function definitions may reference custom types, so types must exist first
5. **Runtime Names Last:** Purely cosmetic renaming with no dependencies

**Sources:** [IDAPython/goresym_rename.py:122-145]()

## Key IDA API Operations

The script uses specific IDA API calls with carefully chosen flags to override IDA's auto-analysis:

### Function Definition

```mermaid
graph LR
    Start["Function Start VA"] --> Del["ida_bytes.del_items()<br/>Clear existing data"]
    Del --> Add["ida_funcs.add_func()<br/>Define function boundary"]
    Add --> SetRange["idaapi.add_func()<br/>Set end address"]
    SetRange --> Name["idaapi.set_name()<br/>SN_FORCE | SN_NOWARN | SN_NOCHECK"]
```

**Sources:** [IDAPython/goresym_rename.py:106-120]()

The `del_items()` call is critical—it removes IDA's auto-analysis results that may have incorrectly interpreted the bytes as data rather than code.

### Type Application

For each type, the script applies two operations:

1. **Name Assignment:** Sets the symbolic name at the type's virtual address
2. **Type Information:** Applies `abi_Type` type information to the memory location

```mermaid
graph TB
    TypeVA["Type Virtual Address"]
    TypeVA --> SetName["set_name(VA, name, SN_FORCE)"]
    TypeVA --> DelItems["del_items(VA, 0, 4)<br/>Clear string interpretation"]
    DelItems --> GetType["get_type_by_name('abi_Type')"]
    GetType --> Apply["apply_tinfo(VA, type, TINFO_DEFINITE)"]
```

**Sources:** [IDAPython/goresym_rename.py:138-145]()

The `abi_Type` corresponds to Go's internal type representation structure, allowing IDA to understand the binary layout of type metadata.

## Benefits of Integration

The IDA integration provides several reverse engineering advantages:

### Before and After Comparison

| Aspect | Without GoReSym | With GoReSym |
|--------|----------------|--------------|
| **Function Names** | `sub_401000`, `sub_401234` | `main.processRequest`, `github.com/user/pkg.Helper` |
| **Type Information** | Generic `void*` pointers | Full struct definitions with field names |
| **Code Understanding** | Manual pattern matching required | Automatic propagation of type information |
| **Decompilation Quality** | Poor variable naming, no type hints | Meaningful variable names, accurate types |
| **Navigation** | Address-based only | Package and function name search |

### Type Propagation

Once types are imported, IDA's analysis engine automatically propagates type information through the code:

```mermaid
graph TB
    Import["Imported Type:<br/>struct User<br/>{name string; age int}"]
    
    Import --> Func["Function using User"]
    Func --> Deref["Pointer dereferences"]
    Deref --> Fields["Field access recognized"]
    Fields --> Names["Field names displayed"]
    
    Import --> CrossRef["Cross-references typed"]
    Import --> Stack["Stack variables typed"]
```

**Sources:** [IDAPython/goresym_rename.py:138-155]()

This propagation dramatically improves decompilation output, as IDA can now display meaningful field names instead of offset calculations.

## Supported Metadata Categories

The script handles multiple metadata categories with different processing requirements:

### User Functions

User-defined functions receive full processing:

- Boundary definition (`Start` to `End` VA)
- Full package-qualified naming
- Forced naming to override any existing symbols

**Sources:** [IDAPython/goresym_rename.py:106-112](), [main.go:290-308]()

### Standard Functions

Standard library functions follow the same process as user functions but are optional via the `-d` flag to GoReSym. Many reverse engineers focus on user code and skip standard library annotations.

**Sources:** [IDAPython/goresym_rename.py:114-120](), [main.go:292-300]()

### Type Definitions

Type definitions undergo the most complex processing:

1. Primitive type mapping (Go types → IDA types)
2. Forward declarations for all structs
3. C-style definition parsing via `idc_parse_types()`
4. Type information application at each type's VA

**Sources:** [IDAPython/goresym_rename.py:122-145]()

### Interface Types

Interfaces are treated similarly to regular types but may represent virtual method tables. The script applies the same naming and type information process.

**Sources:** [IDAPython/goresym_rename.py:147-155]()

### Runtime Structures

Two critical runtime structures receive fixed names:

- `runtime_pclntab`: The PC-line table at `TabMeta.VA`
- `runtime_firstmoduledata`: The module data structure at `ModuleMeta.VA`

These names help reverse engineers quickly locate Go runtime metadata for manual analysis.

**Sources:** [IDAPython/goresym_rename.py:157-167]()

## Error Handling

The script includes basic error handling for type import failures:

```mermaid
graph LR
    Parse["idc_parse_types(typedef)"]
    Parse --> Check{"errors > 0?"}
    Check -->|Yes| Print["Print failure message"]
    Check -->|No| Continue["Continue to next type"]
```

**Sources:** [IDAPython/goresym_rename.py:131-133]()

Failed type imports are logged but do not halt the script, allowing partial database population even when some types cannot be parsed.

## Integration with IDA's Analysis Engine

After the script completes, IDA's auto-analysis engine re-analyzes the binary with the new information:

```mermaid
graph TB
    Script["goresym_rename.py completes"]
    
    Script --> Types["Type Database populated"]
    Script --> Funcs["Function Database populated"]
    Script --> Names["Name Database populated"]
    
    Types --> Analysis["IDA Auto-Analysis"]
    Funcs --> Analysis
    Names --> Analysis
    
    Analysis --> Propagate["Type Propagation"]
    Analysis --> Xrefs["Cross-reference Updates"]
    Analysis --> Decompile["Improved Decompilation"]
    
    Propagate --> Final["Enhanced Database"]
    Xrefs --> Final
    Decompile --> Final
```

The enhanced database enables more accurate reverse engineering, as IDA can now understand Go-specific constructs and propagate that understanding throughout the codebase.

**Sources:** [IDAPython/goresym_rename.py:1-193]()

---

