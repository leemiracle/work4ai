<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page Go, D, and Modula-2 Frontends · fetched 2026-11-17 -->

# Go, D, and Modula-2 Frontends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/d/d-attribs.cc](gcc/d/d-attribs.cc)
- [gcc/d/d-codegen.cc](gcc/d/d-codegen.cc)
- [gcc/d/d-gimplify.cc](gcc/d/d-gimplify.cc)
- [gcc/d/d-lang.cc](gcc/d/d-lang.cc)
- [gcc/d/d-spec.cc](gcc/d/d-spec.cc)
- [gcc/d/d-target.cc](gcc/d/d-target.cc)
- [gcc/d/d-tree.h](gcc/d/d-tree.h)
- [gcc/d/decl.cc](gcc/d/decl.cc)
- [gcc/d/expr.cc](gcc/d/expr.cc)
- [gcc/d/implement-d.texi](gcc/d/implement-d.texi)
- [gcc/d/intrinsics.cc](gcc/d/intrinsics.cc)
- [gcc/d/modules.cc](gcc/d/modules.cc)
- [gcc/d/runtime.cc](gcc/d/runtime.cc)
- [gcc/d/runtime.def](gcc/d/runtime.def)
- [gcc/d/toir.cc](gcc/d/toir.cc)
- [gcc/d/typeinfo.cc](gcc/d/typeinfo.cc)
- [gcc/d/types.cc](gcc/d/types.cc)
- [gcc/m2/ChangeLog](gcc/m2/ChangeLog)
- [gcc/testsuite/gcc.target/powerpc/pr125327.c](gcc/testsuite/gcc.target/powerpc/pr125327.c)
- [gcc/testsuite/gdc.dg/attr_no_split_stack.d](gcc/testsuite/gdc.dg/attr_no_split_stack.d)
- [gcc/testsuite/gdc.dg/debug/pr123263.d](gcc/testsuite/gdc.dg/debug/pr123263.d)
- [gcc/testsuite/gdc.dg/driver_debuglib.d](gcc/testsuite/gdc.dg/driver_debuglib.d)
- [gcc/testsuite/gdc.dg/driver_defaultlib.d](gcc/testsuite/gdc.dg/driver_defaultlib.d)
- [gcc/testsuite/gdc.dg/pr121477.d](gcc/testsuite/gdc.dg/pr121477.d)
- [gcc/testsuite/gdc.dg/pr122817.d](gcc/testsuite/gdc.dg/pr122817.d)
- [gcc/testsuite/gdc.dg/pr123046.d](gcc/testsuite/gdc.dg/pr123046.d)
- [gcc/testsuite/gdc.dg/pr123264.d](gcc/testsuite/gdc.dg/pr123264.d)
- [gcc/testsuite/gdc.dg/pr123407a.d](gcc/testsuite/gdc.dg/pr123407a.d)
- [gcc/testsuite/gdc.dg/pr123407b.d](gcc/testsuite/gdc.dg/pr123407b.d)
- [gcc/testsuite/gdc.dg/pr123411.d](gcc/testsuite/gdc.dg/pr123411.d)
- [gcc/testsuite/gdc.dg/pr123419.d](gcc/testsuite/gdc.dg/pr123419.d)
- [gcc/testsuite/gdc.dg/pr123798.d](gcc/testsuite/gdc.dg/pr123798.d)
- [gcc/testsuite/gdc.dg/pr123995.d](gcc/testsuite/gdc.dg/pr123995.d)
- [gcc/testsuite/gdc.dg/pr124922.d](gcc/testsuite/gdc.dg/pr124922.d)
- [gcc/testsuite/gdc.dg/pr125089.d](gcc/testsuite/gdc.dg/pr125089.d)
- [gcc/testsuite/gdc.dg/torture/pr123422.d](gcc/testsuite/gdc.dg/torture/pr123422.d)
- [libphobos/libdruntime/gcc/attributes.d](libphobos/libdruntime/gcc/attributes.d)

</details>



This page provides a technical overview of the GCC frontends for the Go (`gccgo`), D (`GDC`), and Modula-2 (`gm2`) programming languages. These frontends bridge language-specific abstract syntax trees and intermediate formats with GCC's shared middle-end and backend infrastructure, emitting GIMPLE IR while relying on specialized runtime libraries (`libgo`, `libphobos`, and `libgm2`) for concurrency, memory management, and standard library support.

---

## 1. D Frontend (GDC)

The GCC D frontend (`GDC`) integrates the D programming language into GCC by combining the upstream `dmd` compiler frontend for parsing and semantic analysis with a GCC-specific "glue layer" that converts D AST nodes into GENERIC and GIMPLE trees.

### 1.1 Implementation and Data Flow
The translation process is driven by visitor classes and helper functions that map D concepts directly onto GCC tree structures (`tree`). The core visitor implementations reside under `gcc/d/`.

| Component / Visitor | Role | File Reference |
|:---|:---|:---|
| `ExprVisitor` | Lowers D expressions to GCC trees via visitor pattern overrides | [gcc/d/expr.cc:181-208]() |
| `DeclVisitor` | Lowers D declarations (variables, functions, aggregates) | [gcc/d/decl.cc:225-247]() |
| `IRVisitor` / `toir` | Lowers D control-flow and statements into statement lists | [gcc/d/toir.cc:92-116]() |
| `TypeVisitor` | Maps D `Type` structures into GCC backend types | [gcc/d/types.cc:1-44]() |

Sources: [gcc/d/expr.cc:181-208](), [gcc/d/decl.cc:225-247](), [gcc/d/toir.cc:92-116](), [gcc/d/types.cc:1-44]().

### 1.2 Key Data Structures and Lowering Functions
- **Location Mapping**: Source positions (`Loc` / `SourceLoc`) are translated into GCC `location_t` handles using `make_location_t`, integrating with libcpp's line-map subsystem [gcc/d/d-codegen.cc:48-71]().
- **Type Conversion**: The central type translation routine `build_ctype` converts D type nodes into GCC types. Static arrays with specific bounds or zero lengths are constructed via `make_array_type` [gcc/d/types.cc:168-194]().
- **Attribute Handling**: User-defined and compiler attributes (`always_inline`, `cold`, `no_icf`) are processed and validated against GCC's attribute registry in `d_attribs.cc` and exposed via runtime helper declarations [libphobos/libdruntime/gcc/attributes.d:104-182]().

Sources: [gcc/d/d-codegen.cc:48-71](), [gcc/d/types.cc:168-194](), [libphobos/libdruntime/gcc/attributes.d:104-182]().

### 1.3 D Frontend Architecture
The following diagram bridges natural language subsystem concepts to actual code entities in `gcc/d/` during frontend translation.

**Diagram: GDC Frontend Compilation Flow to GIMPLE**
```mermaid
graph TD
    subgraph "D_Frontend_Parser"
        A["SourceFile[.d]"] --> B["DMD_Lexer_Parser"]
        B --> C["Semantic_Analysis"]
    end

    subgraph "GCC_Glue_Layer_gcc/d/"
        C --> D["ExprVisitor_[gcc/d/expr.cc]"]
        C --> E["DeclVisitor_[gcc/d/decl.cc]"]
        C --> F["IRVisitor_[gcc/d/toir.cc]"]
        
        D --> G["build_expr()"]
        E --> H["get_symbol_decl()"]
        F --> I["add_stmt()"]
    end

    subgraph "GCC_Middle_End"
        G --> J["GENERIC_and_GIMPLE_IR"]
        H --> J
        I --> J
    end
    
    style A fill:none,stroke-dasharray: 5 5
    style J fill:none,stroke-width:2px
```
Sources: [gcc/d/expr.cc:1-40](), [gcc/d/decl.cc:1-66](), [gcc/d/toir.cc:1-40]().

---

## 2. Modula-2 Frontend (gm2)

The Modula-2 frontend (`gm2`) supports standard dialects including PIM and ISO Modula-2. It utilizes a dedicated compiler front-end parser that emits intermediate quadruples before generating GCC tree structures.

### 2.1 Implementation Details
- **Grammar and Parsing**: Modula-2 modules (`.def` and `.mod`) are parsed using language-specific parser tables and symbol builders located under `gcc/m2/gm2-compiler/`.
- **Quadruple Generation**: Intermediate code is organized as quadruples in modules such as `M2Quads.mod` and subsequently lowered to GCC representation via code generators (`M2GenGCC.mod`) [gcc/m2/ChangeLog:32-34]().
- **Builtins and System Modules**: Built-in procedures and intrinsic operations are registered via `m2builtins.cc` to interface cleanly with target-specific optimization hooks [gcc/m2/gm2-gcc/m2builtins.cc:150-155]().

Sources: [gcc/m2/ChangeLog:32-34](), [gcc/m2/gm2-gcc/m2builtins.cc:150-155]().

### 2.2 Integration with GCC Middle-End
Modula-2 types, scopes, and statements are registered into the GCC symbol table through specialized interface units:
- `m2type.cc`: Handles layout and translation of Modula-2 specific type constructors.
- `m2statement.cc`: Lowers structured statements, loops, and memory operations into GCC statement lists.

Sources: [gcc/m2/gm2-gcc/m2builtins.cc:57-63](), [gcc/m2/gm2-gcc/m2statement.cc:174-185]().

---

## 3. Go Frontend (gccgo)

The Go frontend (`gccgo`) is a complete, alternative implementation of the Go programming language specification. 

### 3.1 Architecture and Integration
- **Frontend Representation**: `gccgo` parses Go source files into an internal parse tree and type-checks them, managing packages, imports, and interface satisfaction checks.
- **Middle-End Translation**: Rather than emitting bytecode or using an independent code generator, `gccgo` translates Go ASTs directly into GCC generic trees. This allows Go programs to benefit fully from GCC's comprehensive optimization pipeline (SSA optimizations, loop transformations, and LTO).
- **Runtime Support**: Features intrinsic to Go—such as goroutine creation, channel multiplexing, `defer`/`panic`/`recover` unwind handling, and garbage collection—are delegated to the companion runtime library `libgo`.

Sources: [gcc/d/d-spec.cc:40-62]().

---

## 4. Runtime Libraries

Each frontend relies on an accompanying runtime library to supply necessary language primitives, memory allocation routines, and standard library interfaces.

| Frontend | Runtime Library | Primary Responsibilities |
|:---|:---|:---|
| **D** | `libphobos` | Comprises `druntime` (garbage collection, threading, type info) and `phobos` (standard library). |
| **Go** | `libgo` | Goroutine scheduler, channel primitives, memory allocator, and Go runtime services. |
| **Modula-2** | `libgm2` | ISO/PIM library support, coroutine primitives, and low-level heap storage management. |

Sources: [libphobos/libdruntime/gcc/attributes.d:1-25](), [gcc/m2/ChangeLog:24-27]().

### 4.1 libphobos Driver Integration
The D driver (`d-spec.cc`) intercepts command-line options during compilation, manages linking behavior for `libphobos` (`-lgphobos`), and handles options like `-nophoboslib`, `-fdruntime`, and `-defaultlib=` [gcc/d/d-spec.cc:143-180]().

Sources: [gcc/d/d-spec.cc:143-180]().

### 4.2 Runtime Library Architecture
The following diagram illustrates how language-specific runtimes interface with low-level system facilities and `libgcc`.

**Diagram: Runtime Library Dependency Architecture**
```mermaid
graph LR
    subgraph "Language_Frontends"
        GDC["GDC_D"]
        GCCGO["GCCGO_Go"]
        GM2["GM2_Modula2"]
    end

    subgraph "Runtime_Libraries"
        LP["libphobos_[libphobos]"]
        LG["libgo_[libgo]"]
        LM["libgm2_[libgm2]"]
    end

    subgraph "Low_Level_Support"
        OS["Operating_System"]
        LGCC["libgcc_[libgcc]"]
    end

    GDC --> LP
    GCCGO --> LG
    GM2 --> LM
    
    LP --> LGCC
    LG --> LGCC
    LM --> LGCC
    
    LP --> OS
    LG --> OS
    LM --> OS
```
Sources: [libphobos/libdruntime/gcc/attributes.d:1-25](), [gcc/d/d-spec.cc:40-62](), [gcc/m2/ChangeLog:24-27]().

---

## 5. Driver Integration

Language-specific drivers extend the behavior of the master GCC driver (`gcc.cc`) to recognize custom source suffixes and inject appropriate default libraries and spec files.

- **D Driver (`d-spec.cc`)**: Recognizes `.d` and `.di` source files, manages dependency generation flags (`-M`, `-MMD`), and ensures proper ordering of runtime libraries (`libphobos` and `libstdc++` when interoperating with C++) [gcc/d/d-spec.cc:120-192]().
- **Modula-2 Driver**: Handles suffix mapping for `.mod` and `.def` files, selecting appropriate search paths and dialect options for PIM or ISO compliance.

Sources: [gcc/d/d-spec.cc:120-192](), [gcc/m2/ChangeLog:1-50]().

---

