<!-- source: DeepWiki mcp.deepwiki.com · repo worawit/blutter · page 5 Output Generation · fetched 2026-11-16 -->

# Output Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blutter/src/CodeAnalyzer.cpp](blutter/src/CodeAnalyzer.cpp)
- [blutter/src/DartDumper.cpp](blutter/src/DartDumper.cpp)
- [blutter/src/FridaWriter.cpp](blutter/src/FridaWriter.cpp)
- [blutter/src/main.cpp](blutter/src/main.cpp)
- [scripts/frida.template.js](scripts/frida.template.js)

</details>



This page covers the three output subsystems that Blutter produces after analyzing a Flutter AOT binary: annotated assembly dumps, IDA Pro integration artifacts, and a Frida dynamic instrumentation agent. For the detailed mechanics of each subsystem, see the sub-pages:

- Assembly and object pool dumps → [Assembly and Object Dump Output](#5.3)
- IDA Pro scripts and struct headers → [IDA Pro Integration](#5.1)
- Frida agent template and class metadata → [Frida Script Generation](#5.2)

For the analysis pipeline that produces the data these outputs consume, see [Core Analysis System](#3).

---

## Role in the Pipeline

Output generation is the final phase of the C++ tool's execution. After `DartApp::LoadInfo` and `CodeAnalyzer::AnalyzeAll` complete, `main.cpp` invokes four output methods in sequence:

**Invocation sequence in `main.cpp`**

```mermaid
sequenceDiagram
    participant M as "main()"
    participant D as "DartDumper"
    participant F as "FridaWriter"

    M->>D: "DumpObjectPool(outDir/pp.txt)"
    M->>D: "DumpObjects(outDir/objs.txt)"
    M->>D: "DumpCode(outDir/asm/)"
    M->>D: "Dump4Ida(outDir/ida_script/)"
    M->>F: "Create(outDir/blutter_frida.js)"
```

Sources: [blutter/src/main.cpp:44-58]()

---

## Output Files at a Glance

| Output path | Producer | Description |
|---|---|---|
| `asm/<library>.dart` | `DartDumper::DumpCode` | Annotated disassembly with IL and pool comments |
| `pp.txt` | `DartDumper::DumpObjectPool` | All object pool entries with resolved descriptions |
| `objs.txt` | `DartDumper::DumpObjects` | Full recursive dump of non-trivial Dart objects |
| `ida_script/addNames.py` | `DartDumper::Dump4Ida` | IDA Python script to name functions and apply structs |
| `ida_script/ida_dart_struct.h` | `DartDumper::DumpStructHeaderFile` | C struct definitions for `DartThread` and `DartObjectPool` |
| `blutter_frida.js` | `FridaWriter::Create` | Self-contained Frida agent with class metadata |

Sources: [blutter/src/main.cpp:44-58](), [blutter/src/DartDumper.cpp:85-150](), [blutter/src/FridaWriter.cpp:11-14]()

---

## Component Relationships

The following diagram maps the major output-related code entities and shows what data flows between them.

**Output subsystem data flow**

```mermaid
flowchart TD
    subgraph "AppModel"
        DA["DartApp"]
        POOL["dart::ObjectPool"]
        LIBS["DartLibrary[]"]
        FNS["DartFunction (with AnalyzedFnData)"]
        STUBS["DartStub[]"]
        TYPEDB["DartTypeDb"]
        CLASSES["DartClass[]"]
    end

    subgraph "DartDumper (DartDumper.cpp)"
        DC["DumpCode()"]
        DOP["DumpObjectPool()"]
        DOBJS["DumpObjects()"]
        D4I["Dump4Ida()"]
        DSH["DumpStructHeaderFile()"]
        A4I["applyStruct4Ida()"]
        OTS["ObjectToString()"]
        DI["dumpInstance()"]
        GPOD["getPoolObjectDescription()"]
        GFN["getFunctionName4Ida()"]
    end

    subgraph "FridaWriter (FridaWriter.cpp)"
        FWC["FridaWriter::Create()"]
    end

    subgraph "Outputs"
        ASM["asm/"]
        PPTXT["pp.txt"]
        OBJSTXT["objs.txt"]
        IDAPY["addNames.py"]
        IDAH["ida_dart_struct.h"]
        FRIDA["blutter_frida.js"]
    end

    DA --> DC --> ASM
    DA --> DOP --> GPOD --> PPTXT
    DA --> DOBJS --> DI --> OTS --> OBJSTXT
    DA --> D4I --> GFN --> IDAPY
    D4I --> DSH --> IDAH
    D4I --> A4I --> IDAPY
    DA --> FWC --> FRIDA

    FNS -->|"asmTexts + il_insns"| DC
    POOL --> DOP
    POOL --> DSH
    LIBS --> DC
    LIBS --> D4I
    STUBS --> D4I
    CLASSES --> FWC
    TYPEDB --> OTS
```

Sources: [blutter/src/DartDumper.cpp:85-876](), [blutter/src/FridaWriter.cpp:11-159](), [blutter/src/main.cpp:44-58]()

---

## DartDumper

`DartDumper` is declared in `blutter/src/DartDumper.h` and implemented in [blutter/src/DartDumper.cpp]() . It holds a reference to `DartApp` and is the single class responsible for all file-based output except the Frida agent.

### Key Static State

`ObjectToString` and `dumpInstance` collaborate to recursively format Dart object graphs. They share a module-level `std::set<intptr_t> knownObjectPtrs` [blutter/src/DartDumper.cpp:390]() that collects instance pointers seen during `DumpObjectPool` and `DumpCode` so that `DumpObjects` can later emit the full field-level detail for each.

### `ObjectToString`

`ObjectToString` [blutter/src/DartDumper.cpp:392-681]() dispatches on the Dart class ID (`cid`) to produce a human-readable string for any `dart::Object`. Coverage includes:

| CID range / type | Representation |
|---|---|
| `kSmiCid`, `kMintCid`, `kDoubleCid` | Hex / decimal value |
| `kBoolCid`, `kNullCid`, `kSentinelCid` | Literal keyword |
| `kOneByteStringCid` | Quoted string (cached in `quoteStringCache`) |
| `kArrayCid`, `kImmutableArrayCid` | `List<T>(len) [elem, ...]` |
| `kConstMapCid`, `kConstSetCid` | `Map<K,V>(len) { k: v, ... }` |
| `kFunctionCid`, `kCodeCid`, `kClosureCid` | Function/stub name and address |
| `kTypedData*` | Element type and values |
| User-defined instances | Delegated to `dumpInstance` |

---

## FridaWriter

`FridaWriter` is declared in `blutter/src/FridaWriter.h` and implemented in [blutter/src/FridaWriter.cpp](). Its single public method, `Create`, performs two steps:

1. **Template copy** — `scripts/frida.template.js` is copied verbatim to the output path [blutter/src/FridaWriter.cpp:13]().
2. **Metadata append** — The output file is reopened in append mode and Dart VM constants plus per-class entries are written as JavaScript [blutter/src/FridaWriter.cpp:15-158]().

The template [scripts/frida.template.js]() contains all runtime JavaScript logic (pointer decompression, object reading, recursive field traversal). The appended section supplies the data the template's functions require.

---

## Operator Name Mapping for IDA

`getFunctionName4Ida` [blutter/src/DartDumper.cpp:28-83]() translates Dart operator symbols to IDA-safe ASCII identifiers using the module-level `OP_MAP` table [blutter/src/DartDumper.cpp:16-26]():

| Dart operator | IDA name suffix |
|---|---|
| `==` | `op_eq` |
| `<`, `>`, `<=`, `>=` | `op_lt`, `op_gt`, `op_lte`, `op_gte` |
| `[]`, `[]=` | `op_at`, `op_at_assign` |
| `+`, `-`, `*`, `~/`, `/` | `op_add`, `op_sub`, `op_mul`, `op_div`, `op_divf` |
| `&`, `\|`, `^`, `~` | `op_LAnd`, `op_LOr`, `op_xor`, `op_not` |

Constructors are mapped to `ctor` or `factory_ctor`, setters/getters to `set_`/`get_` prefixes. Anonymous closures become `_anon_closure`.

---

## `NO_CODE_ANALYSIS` Guard

The assembly dump in `DumpCode` includes IL annotation only when the tool is compiled without `NO_CODE_ANALYSIS`. When that macro is defined, the loop over `asmTexts` and `il_insns` is skipped, and only function signatures and field declarations are written to the `asm/` files [blutter/src/DartDumper.cpp:316-379]().

Sources: [blutter/src/DartDumper.cpp:288-387]()

---

