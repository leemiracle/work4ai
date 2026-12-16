<!-- source: DeepWiki mcp.deepwiki.com · repo UE4SS-RE/RE-UE4SS · extra page UVTD Dumpers and Generators · fetched 2026-11-16 -->

# UVTD Dumpers and Generators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UVTD/include/UVTD/ExceptionHandling.hpp](UVTD/include/UVTD/ExceptionHandling.hpp)
- [UVTD/include/UVTD/Helpers.hpp](UVTD/include/UVTD/Helpers.hpp)
- [UVTD/include/UVTD/MemberVarsDumper.hpp](UVTD/include/UVTD/MemberVarsDumper.hpp)
- [UVTD/include/UVTD/MemberVarsWrapperGenerator.hpp](UVTD/include/UVTD/MemberVarsWrapperGenerator.hpp)
- [UVTD/include/UVTD/SolBindingsGenerator.hpp](UVTD/include/UVTD/SolBindingsGenerator.hpp)
- [UVTD/include/UVTD/Symbols.hpp](UVTD/include/UVTD/Symbols.hpp)
- [UVTD/include/UVTD/TemplateClassParser.hpp](UVTD/include/UVTD/TemplateClassParser.hpp)
- [UVTD/include/UVTD/TypeContainer.hpp](UVTD/include/UVTD/TypeContainer.hpp)
- [UVTD/include/UVTD/UVTD.hpp](UVTD/include/UVTD/UVTD.hpp)
- [UVTD/include/UVTD/UnrealVirtualGenerator.hpp](UVTD/include/UVTD/UnrealVirtualGenerator.hpp)
- [UVTD/include/UVTD/VTableDumper.hpp](UVTD/include/UVTD/VTableDumper.hpp)
- [UVTD/src/Helpers.cpp](UVTD/src/Helpers.cpp)
- [UVTD/src/MemberVarsDumper.cpp](UVTD/src/MemberVarsDumper.cpp)
- [UVTD/src/MemberVarsWrapperGenerator.cpp](UVTD/src/MemberVarsWrapperGenerator.cpp)
- [UVTD/src/SolBindingsGenerator.cpp](UVTD/src/SolBindingsGenerator.cpp)
- [UVTD/src/Symbols.cpp](UVTD/src/Symbols.cpp)
- [UVTD/src/TypeContainer.cpp](UVTD/src/TypeContainer.cpp)
- [UVTD/src/UVTD.cpp](UVTD/src/UVTD.cpp)
- [UVTD/src/UnrealVirtualGenerator.cpp](UVTD/src/UnrealVirtualGenerator.cpp)
- [UVTD/src/VTableDumper.cpp](UVTD/src/VTableDumper.cpp)
- [UVTD/src/main.cpp](UVTD/src/main.cpp)

</details>



This leaf page details the implementation internals of the Unreal Virtual Table Dumper (UVTD) dumpers and code generators. It covers raw PDB symbol parsing, class and member variable extraction (`MemberVarsDumper`), virtual table layout and mangling extraction (`VTableDumper`), versioned wrapper generation (`MemberVarsWrapperGenerator`, `UnrealVirtualGenerator`), Sol2 binding generation (`SolBindingsGenerator`), and cross-version type harmonization (`TypeContainer`).

---

## 1. PDB Symbol Parsing and Management Internals

The foundational layer of UVTD relies on parsing Microsoft Program Database (`.pdb`) files via CodeView type records. The `Symbols` class coordinates raw PDB opening, stream initialization (`TPIStream`, `DBIStream`), and CPU architecture classification [UVTD/include/UVTD/Symbols.hpp:185-210]().

```mermaid
graph TD
    subcode["PDB Ingestion Pipeline"]
    A["RawPDBFile"] -->| "CreateDBIStream" | B["DBIStream"]
    A -->| "CreateTPIStream" | C["TPIStream"]
    C -->| "GetTypeRecords" | D["TypeRecordKind::LF_CLASS / LF_STRUCTURE"]
    D -->| "Symbols::for_each_field" | E["MemberVarsDumper & VTableDumper"]
```
*Diagram 1: PDB ingestion pipeline connecting raw stream processing to class and member extractors.*

Key operations in the symbol parsing layer include:
* **Prefix Transformation:** Pre-4.25 Unreal Engine versions used `F` prefixes where later versions use `U`. The `change_prefix()` function handles this swap or applies overrides from the class rename map [UVTD/src/Helpers.cpp:28-51]().
* **Numeric Leaf Decoding:** Variable-length numeric leaves (such as class sizes and field offsets) are parsed safely using helper routines that inspect CodeView leaf type tags (`LF_CHAR`, `LF_SHORT`, `LF_USHORT`, `LF_LONG`, `LF_ULONG`, `LF_QUADWORD`, `LF_UQUADWORD`) [UVTD/src/Symbols.cpp:100-175]().
* **UObject Array Unification:** Because Unreal changed its global object array container across engine versions (from `TStaticIndirectArrayThreadSafeRead` to `FFixedUObjectArray` and finally `FChunkedFixedUObjectArray`), `is_inactive_uobject_array_variant()` and `unify_uobject_array_if_needed()` normalize these containers to a uniform `TUObjectArray` representation [UVTD/src/Helpers.cpp:53-77,169-174]().

Sources:
- `UVTD/include/UVTD/Symbols.hpp`
- `UVTD/src/Symbols.cpp`
- `UVTD/src/Helpers.cpp`

---

## 2. Member Variables Dumper (`MemberVarsDumper`)

The `MemberVarsDumper` class iterates over CodeView type records, filtering for structures and classes (`LF_CLASS`, `LF_STRUCTURE`) that are marked valid for member variable extraction [UVTD/src/MemberVarsDumper.cpp:12-37,104-123]().

### Processing Flow
1. **Class Filtering:** It checks whether a class is a forward reference (`fwdref`) or an inactive UObject array variant, then verifies its presence in the configured symbol name map [UVTD/src/MemberVarsDumper.cpp:109-119]().
2. **Size Extraction:** The total class size is read directly from the PDB numeric leaf attached to `class_record->data.LF_CLASS.data` [UVTD/src/MemberVarsDumper.cpp:25-28]().
3. **Field Iteration:** `Symbols::for_each_field()` scans the `field_list` record, triggering `process_member()` for every `LF_MEMBER` entry encountered [UVTD/src/MemberVarsDumper.cpp:31-36]().
4. **Bitfield & Offset Extraction:** For each member, the offset is extracted as a variable-length numeric leaf, size is resolved via `Symbols::get_type_size()`, and bitfield metrics (`is_bitfield`, `bit_position`, `bit_length`) are retrieved [UVTD/src/MemberVarsDumper.cpp:62-93]().

Sources:
- `UVTD/src/MemberVarsDumper.cpp`
- `UVTD/include/UVTD/MemberVarsDumper.hpp`

---

## 3. VTable Dumper (`VTableDumper`)

The `VTableDumper` class extracts virtual function offsets, parameter signatures, and mangled suffixes to produce version-specific virtual table layout definition files (`VTableLayoutTemplates`) [UVTD/include/UVTD/Helpers.hpp:29]().

### Method Signature Sanitization and Mangling
Because function signatures change across engine builds or contain platform-specific types, `VTableDumper` implements type sanitization and mangling:
* `sanitize_type_for_identifier()` strips CV-qualifiers (`const`, `volatile`), reference modifiers (`&`, `&&`), and pointer markers (`*`), replacing template brackets and punctuation with clean underscores [UVTD/src/VTableDumper.cpp:28-100]().
* `normalize_type_for_mangling()` maps equivalent allocators (`TSizedDefaultAllocator<32>` to `FDefaultAllocator`) and `TObjectPtr<X>` to `X*` so that generated identifiers remain stable across engine versions [UVTD/src/VTableDumper.cpp:105-148]().
* `generate_mangled_suffix()` builds parameter-aware mangled suffixes for overloaded virtual methods [UVTD/src/VTableDumper.cpp:150-195]().

Sources:
- `UVTD/src/VTableDumper.cpp`
- `UVTD/include/UVTD/VTableDumper.hpp`

---

## 4. Code Generators

Once raw structures and virtual tables are parsed into memory, code generators convert this data into C++ headers, implementation source files, and template INIs.

```mermaid
graph TD
    subcode["Code Generation Subsystems"]
    A["TypeContainer"] -->| "Shared Container State" | B["UnrealVirtualGenerator"]
    A -->| "Versioned Member Variable Maps" | C["MemberVarsWrapperGenerator"]
    D["Symbols"] -->| "PDB Record Stream" | E["SolBindingsGenerator"]
    B -->| "Writes" | F["UnrealVirtualXX.hpp / .cpp"]
    C -->| "Writes" | G["MacroSetter.hpp"]
    E -->| "Writes" | H["GeneratedSolBindings"]
```
*Diagram 2: Code generation subsystems producing versioned Unreal virtual classes, macro setters, and Lua bindings.*

### Unreal Virtual Generator (`UnrealVirtualGenerator`)
`UnrealVirtualGenerator` generates version-specific header and source files (e.g., `UnrealVirtual427.hpp` and `UnrealVirtual427.cpp`) inside the Unreal dependency include tree [UVTD/src/UnrealVirtualGenerator.cpp:26-48](). It injects `#include` directives for VTable function bodies and handles conditional compilation blocks (`#ifdef`) for engine variants defined in JSON configuration [UVTD/src/UnrealVirtualGenerator.cpp:102-124]().

### Member Variables Wrapper Generator (`MemberVarsWrapperGenerator`)
`MemberVarsWrapperGenerator` consumes the aggregated `TypeContainer` data to output `MacroSetter.hpp` [UVTD/src/MemberVarsWrapperGenerator.cpp:151](). It emits accessor functions that perform runtime offset lookups from `MemberOffsets` maps, throwing a `std::runtime_error` if a variable does not exist in the targeted engine build [UVTD/src/MemberVarsWrapperGenerator.cpp:89-128]().

### Sol Bindings Generator (`SolBindingsGenerator`)
`SolBindingsGenerator` parses PDB symbols to generate Sol2 C++-to-Lua binding code, allowing scripting systems inside UE4SS to interact directly with engine types [UVTD/src/SolBindingsGenerator.cpp]().

Sources:
- `UVTD/src/UnrealVirtualGenerator.cpp`
- `UVTD/src/MemberVarsWrapperGenerator.cpp`
- `UVTD/src/SolBindingsGenerator.cpp`
- `UVTD/include/UVTD/Helpers.hpp`

---

## 5. Cross-Version Type Normalization and Merging (`TypeContainer`)

When processing multiple PDB versions sequentially, `TypeContainer::join()` merges type definitions while detecting breaking type or layout changes across engine versions [UVTD/src/TypeContainer.cpp:18-145]().

* **Type Comparison:** `types_are_different()` normalizes both types via `normalize_type_for_comparison()` before flagging a divergence, preventing false positives caused by allocator renames or whitespace variances [UVTD/src/TypeContainer.cpp:7-16]().
* **Versioned Storage:** When a type change is detected for a class member, the original type and version metadata are recorded in `MemberVariable::types_by_version` indexed by the base version string (e.g., `"4_27"`, `"5_01"`), while updating the active layout to the newer type [UVTD/src/TypeContainer.cpp:80-118]().

Sources:
- `UVTD/src/TypeContainer.cpp`
- `UVTD/include/UVTD/TypeContainer.hpp`
- `UVTD/src/Helpers.cpp`

---

