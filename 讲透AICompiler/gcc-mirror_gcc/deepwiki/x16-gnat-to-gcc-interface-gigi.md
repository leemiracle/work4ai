<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page GNAT to GCC Interface (gigi) · fetched 2026-11-17 -->

# GNAT to GCC Interface (gigi)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/ada/gcc-interface/ada-tree.h](gcc/ada/gcc-interface/ada-tree.h)
- [gcc/ada/gcc-interface/decl.cc](gcc/ada/gcc-interface/decl.cc)
- [gcc/ada/gcc-interface/gigi.h](gcc/ada/gcc-interface/gigi.h)
- [gcc/ada/gcc-interface/misc.cc](gcc/ada/gcc-interface/misc.cc)
- [gcc/ada/gcc-interface/targtyps.cc](gcc/ada/gcc-interface/targtyps.cc)
- [gcc/ada/gcc-interface/trans.cc](gcc/ada/gcc-interface/trans.cc)
- [gcc/ada/gcc-interface/utils.cc](gcc/ada/gcc-interface/utils.cc)
- [gcc/ada/gcc-interface/utils2.cc](gcc/ada/gcc-interface/utils2.cc)
- [gcc/ada/gnatlink.adb](gcc/ada/gnatlink.adb)
- [gcc/ada/libgnat/i-c.ads](gcc/ada/libgnat/i-c.ads)
- [gcc/ada/libgnat/i-cstrin.ads](gcc/ada/libgnat/i-cstrin.ads)
- [gcc/ada/libgnat/s-crtl.ads](gcc/ada/libgnat/s-crtl.ads)
- [gcc/ada/libgnat/s-parame.ads](gcc/ada/libgnat/s-parame.ads)
- [gcc/ada/libgnat/s-parame__hpux.ads](gcc/ada/libgnat/s-parame__hpux.ads)
- [gcc/ada/libgnat/s-parame__vxworks.ads](gcc/ada/libgnat/s-parame__vxworks.ads)
- [gcc/config/vms/vms.h](gcc/config/vms/vms.h)
- [gcc/dwarf2out.cc](gcc/dwarf2out.cc)
- [gcc/dwarf2out.h](gcc/dwarf2out.h)
- [gcc/testsuite/g++.dg/debug/dwarf2/pr110885.C](gcc/testsuite/g++.dg/debug/dwarf2/pr110885.C)
- [gcc/testsuite/g++.dg/debug/pr124644.C](gcc/testsuite/g++.dg/debug/pr124644.C)
- [gcc/testsuite/g++.dg/guality/decomp1.C](gcc/testsuite/g++.dg/guality/decomp1.C)
- [gcc/testsuite/g++.dg/lto/pr123376_0.C](gcc/testsuite/g++.dg/lto/pr123376_0.C)
- [gcc/testsuite/gcc.dg/debug/dwarf2/dwarf-btf-decl-tag-4.c](gcc/testsuite/gcc.dg/debug/dwarf2/dwarf-btf-decl-tag-4.c)
- [gcc/testsuite/gcc.dg/debug/dwarf2/dwarf-btf-decl-tag-5.c](gcc/testsuite/gcc.dg/debug/dwarf2/dwarf-btf-decl-tag-5.c)
- [gcc/testsuite/gcc.dg/debug/dwarf2/dwarf-btf-decl-tag-6.c](gcc/testsuite/gcc.dg/debug/dwarf2/dwarf-btf-decl-tag-6.c)
- [gcc/testsuite/gcc.dg/debug/dwarf2/pr125421.c](gcc/testsuite/gcc.dg/debug/dwarf2/pr125421.c)
- [gcc/testsuite/gnat.dg/lto30.adb](gcc/testsuite/gnat.dg/lto30.adb)
- [gcc/testsuite/gnat.dg/lto30.ads](gcc/testsuite/gnat.dg/lto30.ads)
- [gcc/testsuite/gnat.dg/object_overflow6.adb](gcc/testsuite/gnat.dg/object_overflow6.adb)
- [gcc/testsuite/gnat.dg/pie1.adb](gcc/testsuite/gnat.dg/pie1.adb)
- [gcc/testsuite/gnat.dg/specs/unchecked_union3.ads](gcc/testsuite/gnat.dg/specs/unchecked_union3.ads)
- [include/dwarf2.h](include/dwarf2.h)

</details>



## 1. Purpose and Architecture of Gigi

**Gigi** (GNAT-to-GCC Interface) is the backend translation layer of the GNAT Ada compiler. It resides in `gcc/ada/gcc-interface/` and serves as the bridge between GNAT's high-level abstract syntax tree (AST) and semantic representation, and GCC's tree-based intermediate representation (**GENERIC** and **GIMPLE**). 

When the GNAT frontend completes semantic analysis and code expansion, gigi traverses the processed Ada tree and invokes builder functions to construct GCC `tree` nodes (`..._DECL`, `..._TYPE`, and expression codes) that can be passed directly to the GCC middle-end via language hooks like `gnat_parse_file` [gcc/ada/gcc-interface/misc.cc:103-124]().

```mermaid
graph TD
  subgraph "GNAT Frontend Space"
    A["Ada Source Files"] --> B["GNAT Parser & Semantic Analyzer"]
    B --> C["Expanded GNAT AST (atree.h, sinfo.h, einfo.h)"]
  end

  subgraph "Gigi Layer Code Space"
    C --> D["gnat_parse_file () (misc.cc:103)"]
    D --> E["Entity & Type Translation (decl.cc)"]
    D --> F["Statement & Expression Translation (trans.cc)"]
    E --> G["Utilities & Helpers (utils.cc, utils2.cc)"]
    F --> G
  end

  subgraph "GCC Middle-End Space"
    G --> H["GENERIC / GIMPLE Trees (tree.h)"]
    H --> I["GCC Optimization Passes & Code Generation"]
  end

  classDef default stroke:#000,fill:#fff;
```
*Sources: `gcc/ada/gcc-interface/misc.cc:103-124`*, `gcc/ada/gcc-interface/decl.cc:1-24`*, `gcc/ada/gcc-interface/trans.cc:1-24`*

---

## 2. Entity and Type Translation (`decl.cc`)

The core responsibility of `gcc/ada/gcc-interface/decl.cc` is translating GNAT `Entity_Id` nodes into their corresponding GCC equivalents [gcc/ada/gcc-interface/gigi.h:28-42](). 

### Key Translation Functions
* `gnat_to_gnu_entity(Entity_Id gnat_entity, tree gnu_expr, bool definition)`: Maps a GNAT defining identifier to a GCC `..._DECL` node (variables, constants, subprograms, types). It handles renaming, storage allocation attributes, and linkage.
* `gnat_to_gnu_type(Entity_Id gnat_entity)`: Translates GNAT type entities into GCC `tree` types (such as `RECORD_TYPE`, `INTEGER_TYPE`, `ARRAY_TYPE`).
* `build_template_type(...)`: Constructs runtime descriptor template types for unconstrained arrays with dynamic bounds [gcc/ada/gcc-interface/gigi.h:125-128]().

```mermaid
graph TD
  subgraph "Entity Mapping Space"
    GNAT_ID["Entity_Id (GNAT AST)"] --> G2G["gnat_to_gnu_entity () (decl.cc)"]
    G2G -->|Type Entity| G2T["gnat_to_gnu_type () (decl.cc)"]
    G2G -->|Object Entity| VAR["VAR_DECL / CONST_DECL / FUNCTION_DECL"]
    G2T --> REC["RECORD_TYPE / ARRAY_TYPE / INTEGER_TYPE"]
  end

  classDef default stroke:#000,fill:#fff;
```
*Sources: `gcc/ada/gcc-interface/gigi.h:28-50`*, `gcc/ada/gcc-interface/decl.cc:96-115`*

*Sources: `gcc/ada/gcc-interface/decl.cc`*, `gcc/ada/gcc-interface/gigi.h`*

---

## 3. Statement and Expression Translation (`trans.cc`)

`gcc/ada/gcc-interface/trans.cc` handles the recursive lowering of Ada control structures, statements, and expressions into GCC GENERIC tree nodes. It manages statement grouping, lexical scopes, and exception handling blocks.

### Statement Groups and Scopes
Gigi organizes generated trees into hierarchical statement groups using `stmt_group` structures [gcc/ada/gcc-interface/trans.cc:155-160](). 

* `start_stmt_group()`: Opens a new nested statement list context [gcc/ada/gcc-interface/gigi.h:64-65]().
* `add_stmt(tree gnu_stmt)`: Appends a GENERIC statement to the active group, filtering out side-effect-free expressions [gcc/ada/gcc-interface/gigi.h:67-69]().
* `end_stmt_group()`: Finalizes the group and returns a `STATEMENT_LIST`, `BIND_EXPR`, or `TRY_FINALLY_EXPR` depending on active blocks and cleanups [gcc/ada/gcc-interface/gigi.h:81-83]().

```mermaid
graph TD
  subgraph "Statement Transformation Space"
    NODE["GNAT Statement Node (sinfo.h)"] --> TRANS["Pragma / Loop / If Translation (trans.cc)"]
    TRANS --> SSG["start_stmt_group () (trans.cc:162)"]
    SSG --> ADD["add_stmt () / add_stmt_with_node () (gigi.h:67)"]
    ADD --> ESG["end_stmt_group () (gigi.h:83)"]
    ESG --> GENERIC["GENERIC Statement List (tree.h)"]
  end

  classDef default stroke:#000,fill:#fff;
```
*Sources: `gcc/ada/gcc-interface/trans.cc:155-165`*, `gcc/ada/gcc-interface/gigi.h:64-83`*

*Sources: `gcc/ada/gcc-interface/trans.cc`*, `gcc/ada/gcc-interface/gigi.h`*

---

## 4. Utility Infrastructure (`utils.cc` and `utils2.cc`)

`utils.cc` and `utils2.cc` provide shared helper routines for managing standard types, runtime exception hooks, and low-level tree manipulations.

### Standard Declarations and Exceptions
* `gnat_std_decls`: An array holding standard GCC `tree` nodes pre-initialized for Ada primitive types (`ADT_LAST` entries) [gcc/ada/gcc-interface/utils.cc:79-80]().
* `gnat_raise_decls`: Maps language-defined exception reasons (`LAST_REASON_CODE`) to runtime raise subprogram declarations [gcc/ada/gcc-interface/utils.cc:82-86]().

### Low-Level Helpers (`utils2.cc`)
* `get_base_type(tree type)`: Strips away padding records, justified modular types, and subrange wrappers to return the underlying base type [gcc/ada/gcc-interface/utils2.cc:62-77]().
* `known_alignment(tree exp)`: Inspects expression trees (such as `POINTER_PLUS_EXPR`, `BIT_AND_EXPR`, `ADDR_EXPR`) to deduce alignment guarantees in bits [gcc/ada/gcc-interface/utils2.cc:83-177]().

```mermaid
graph TD
  subgraph "Utility Operations Space"
    TYPE["tree type"] --> GBT["get_base_type () (utils2.cc:62)"]
    EXPR["tree exp (Address/Pointer)"] --> KA["known_alignment () (utils2.cc:83)"]
    GBT --> BASE["Underlying Base Type"]
    KA --> ALIGN["Alignment in Bits"]
  end

  classDef default stroke:#000,fill:#fff;
```
*Sources: `gcc/ada/gcc-interface/utils.cc:79-87`*, `gcc/ada/gcc-interface/utils2.cc:62-177`*

*Sources: `gcc/ada/gcc-interface/utils.cc`*, `gcc/ada/gcc-interface/utils2.cc`*

---

## 5. Driver, Language Hooks, and Target Integration (`misc.cc`, `targtyps.cc`)

Gigi interfaces with the GCC driver and option processing machinery through language hook definitions in `gcc/ada/gcc-interface/misc.cc`.

### Main Entry Points
* `gnat_parse_file()`: Implements the `lang_hooks.parse_file` interface. It invokes `__gnat_initialize()`, runs frontend binder initialization via `adainit()`, calls `_ada_gnat1drv()` to run the compiler driver, and finalizes global declarations via `gnat_write_global_declarations()` [gcc/ada/gcc-interface/misc.cc:103-124]().
* `gnat_handle_option()`: Processes Ada-specific command-line flags and passes unsupported generic flags to the middle-end [gcc/ada/gcc-interface/misc.cc:138-191]().

### Target Information Retrieval (`targtyps.cc`)
`targtyps.cc` implements target queries required by the GNAT frontend, mapping GCC target macros (`BITS_PER_UNIT`, `BIGGEST_ALIGNMENT`, etc.) to Ada functional interfaces [gcc/ada/gcc-interface/targtyps.cc:45-163]().

| Function Name | Target Macro / Source Mapping | Role |
| :--- | :--- | :--- |
| `get_target_bits_per_unit()` | `BITS_PER_UNIT` [gcc/ada/gcc-interface/targtyps.cc:46-49]() | Returns bits per storage unit. |
| `get_target_pointer_size()` | `POINTER_SIZE` [gcc/ada/gcc-interface/targtyps.cc:104-107]() | Returns target pointer size in bits. |
| `get_target_maximum_default_alignment()` | `BIGGEST_ALIGNMENT` [gcc/ada/gcc-interface/targtyps.cc:118-122]() | Returns maximum default alignment for types. |

*Sources: `gcc/ada/gcc-interface/misc.cc:101-212`*, `gcc/ada/gcc-interface/targtyps.cc:45-164`*

---

## 6. Debug Information and DWARF Integration

Gigi coordinates closely with GCC's DWARF generation subsystem (`gcc/dwarf2out.cc`) to ensure Ada-specific types, variable encodings, and scoping rules are correctly represented in debugging outputs.

* **Encodings (`gnat_encodings`)**: Controlled via `gnat_encodings` in `misc.cc`, determining whether GNAT-specific DWARF attributes or standard DWARF structures are emitted for complex types like constrained records and fat pointers [gcc/ada/gcc-interface/misc.cc:71-74]().
* **Debugging Entries**: Gigi emits custom type DIEs that map directly to Ada source-level semantics, integrating with `dwarf2out_decl()` and related debugging hooks [gcc/dwarf2out.cc:105]().

```mermaid
graph TD
  subgraph "Debug Information Space"
    GIGI_DECL["Gigi Type / Decl Translation (decl.cc)"] --> TREE_NODE["GCC tree Nodes (tree.h)"]
    TREE_NODE --> DWARF["dwarf2out_decl () (dwarf2out.cc:105)"]
    DWARF --> DWARF_DIE["DWARF Debug Information Entries (.debug_info)"]
  end

  classDef default stroke:#000,fill:#fff;
```
*Sources: `gcc/ada/gcc-interface/misc.cc:71-74`*, `gcc/dwarf2out.cc:101-106`*

*Sources: `gcc/ada/gcc-interface/misc.cc`*, `gcc/dwarf2out.cc`*

---

