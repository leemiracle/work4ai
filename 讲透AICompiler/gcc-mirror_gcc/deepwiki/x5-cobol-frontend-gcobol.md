<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page COBOL Frontend (gcobol) · fetched 2026-11-17 -->

# COBOL Frontend (gcobol)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/cobol/Make-lang.in](gcc/cobol/Make-lang.in)
- [gcc/cobol/cbldiag.h](gcc/cobol/cbldiag.h)
- [gcc/cobol/cdf.y](gcc/cobol/cdf.y)
- [gcc/cobol/cobol1.cc](gcc/cobol/cobol1.cc)
- [gcc/cobol/compare.cc](gcc/cobol/compare.cc)
- [gcc/cobol/copybook.h](gcc/cobol/copybook.h)
- [gcc/cobol/gcobol.1](gcc/cobol/gcobol.1)
- [gcc/cobol/genapi.cc](gcc/cobol/genapi.cc)
- [gcc/cobol/genapi.h](gcc/cobol/genapi.h)
- [gcc/cobol/gengen.cc](gcc/cobol/gengen.cc)
- [gcc/cobol/gengen.h](gcc/cobol/gengen.h)
- [gcc/cobol/genmath.cc](gcc/cobol/genmath.cc)
- [gcc/cobol/genutil.cc](gcc/cobol/genutil.cc)
- [gcc/cobol/genutil.h](gcc/cobol/genutil.h)
- [gcc/cobol/lang-specs.h](gcc/cobol/lang-specs.h)
- [gcc/cobol/lang.opt](gcc/cobol/lang.opt)
- [gcc/cobol/lexio.cc](gcc/cobol/lexio.cc)
- [gcc/cobol/lexio.h](gcc/cobol/lexio.h)
- [gcc/cobol/messages.cc](gcc/cobol/messages.cc)
- [gcc/cobol/move.cc](gcc/cobol/move.cc)
- [gcc/cobol/parse.y](gcc/cobol/parse.y)
- [gcc/cobol/parse_ante.h](gcc/cobol/parse_ante.h)
- [gcc/cobol/parse_util.h](gcc/cobol/parse_util.h)
- [gcc/cobol/picture.cc](gcc/cobol/picture.cc)
- [gcc/cobol/scan.l](gcc/cobol/scan.l)
- [gcc/cobol/scan_ante.h](gcc/cobol/scan_ante.h)
- [gcc/cobol/scan_post.h](gcc/cobol/scan_post.h)
- [gcc/cobol/semantic_token.h](gcc/cobol/semantic_token.h)
- [gcc/cobol/structs.cc](gcc/cobol/structs.cc)
- [gcc/cobol/symbols.cc](gcc/cobol/symbols.cc)
- [gcc/cobol/symbols.h](gcc/cobol/symbols.h)
- [gcc/cobol/token_names.h](gcc/cobol/token_names.h)
- [gcc/cobol/util.cc](gcc/cobol/util.cc)
- [gcc/cobol/util.h](gcc/cobol/util.h)
- [gcc/testsuite/cobol.dg/group2/CBL_GET_PROGRAM_INFO__get_program_name_-_functions_0_and_2_.cob](gcc/testsuite/cobol.dg/group2/CBL_GET_PROGRAM_INFO__get_program_name_-_functions_0_and_2_.cob)
- [gcc/testsuite/cobol.dg/group2/CBL_GET_PROGRAM_INFO__get_program_name_-_functions_0_and_2_.out](gcc/testsuite/cobol.dg/group2/CBL_GET_PROGRAM_INFO__get_program_name_-_functions_0_and_2_.out)
- [gcc/testsuite/cobol.dg/group2/Compare_numeric-display_to_alphanumeric.cob](gcc/testsuite/cobol.dg/group2/Compare_numeric-display_to_alphanumeric.cob)
- [gcc/testsuite/cobol.dg/group2/Compare_numeric-display_to_alphanumeric.out](gcc/testsuite/cobol.dg/group2/Compare_numeric-display_to_alphanumeric.out)
- [gcc/testsuite/cobol.dg/group2/Test_refmod_against_named-conditional.cob](gcc/testsuite/cobol.dg/group2/Test_refmod_against_named-conditional.cob)
- [gcc/testsuite/cobol.dg/group2/Test_refmod_against_named-conditional.out](gcc/testsuite/cobol.dg/group2/Test_refmod_against_named-conditional.out)
- [libgcobol/Makefile.am](libgcobol/Makefile.am)
- [libgcobol/Makefile.in](libgcobol/Makefile.in)
- [libgcobol/compat/gnu/cpy/cbltypes.cpy](libgcobol/compat/gnu/cpy/cbltypes.cpy)
- [libgcobol/compat/gnu/lib/CBL_GET_PROGRAM_INFO.cbl](libgcobol/compat/gnu/lib/CBL_GET_PROGRAM_INFO.cbl)
- [libgcobol/compat/gnu/lib/cbl_get_program_info.3](libgcobol/compat/gnu/lib/cbl_get_program_info.3)
- [libgcobol/compat/gnu/lib/cbl_gpi.cc](libgcobol/compat/gnu/lib/cbl_gpi.cc)
- [libgcobol/gmath.cc](libgcobol/gmath.cc)
- [libgcobol/inspect.cc](libgcobol/inspect.cc)
- [libgcobol/intrinsic.cc](libgcobol/intrinsic.cc)
- [libgcobol/libgcobol.cc](libgcobol/libgcobol.cc)
- [libgcobol/libgcobol.h](libgcobol/libgcobol.h)
- [libgcobol/libgcobol.map](libgcobol/libgcobol.map)
- [libgcobol/libgcobol_compat_gnu.map](libgcobol/libgcobol_compat_gnu.map)
- [libgcobol/libgcobol_posix.map](libgcobol/libgcobol_posix.map)
- [libgcobol/posix/cpy/posix-clock-gettime.cpy](libgcobol/posix/cpy/posix-clock-gettime.cpy)
- [libgcobol/posix/shim/gettime.cc](libgcobol/posix/shim/gettime.cc)
- [libgcobol/posix/shim/timespec.h](libgcobol/posix/shim/timespec.h)
- [libgcobol/posix/t/Makefile](libgcobol/posix/t/Makefile)
- [libgcobol/posix/t/gettime.cbl](libgcobol/posix/t/gettime.cbl)
- [libgcobol/posix/udf/posix-clock-gettime.cbl](libgcobol/posix/udf/posix-clock-gettime.cbl)
- [libgcobol/valconv.h](libgcobol/valconv.h)

</details>



The `gcobol` frontend provides GNU COBOL support for the GCC compiler suite. It implements a multi-stage compilation pipeline that translates COBOL source code into GCC's GENERIC/GIMPLE intermediate representation. The architecture consists of a Flex/Bison-based parser, a persistent memory-mapped symbol table for managing COBOL's hierarchical data structures, a code generation layer (`genapi`), and a comprehensive runtime library (`libgcobol`).

## Compilation Pipeline

The `gcobol` frontend follows the standard GCC frontend pattern but introduces specialized handling for COBOL reference formats, copybooks, and compiler-directing facilities (CDF).

### Lexical Analysis and CDF
The lexer (`scan.l`) handles COBOL's distinct reference formats (fixed and free) and processes CDF directives such as `COPY` and `REPLACE`.

*   **Format Management**: The lexer determines whether the input source conforms to fixed-form or free-form rules using `is_fixed_format()` [gcc/cobol/scan_ante.h:51-51]().
*   **Text Replacement**: Text patterns defined by CDF `REPLACE` directives are managed and recognized inside `lexio.cc` via `recognize_replacements()` [gcc/cobol/lexio.cc:145-198]().
*   **Start Conditions**: Flex start conditions (e.g., `PICTURE`, procedure divisions) manage context-sensitive tokenization [gcc/cobol/scan.l:86-119]().

### Parsing and Semantic Analysis
The parser (`parse.y`) is an LALR(1) grammar generated by Bison. It validates program structure across COBOL divisions (Identification, Environment, Data, and Procedure) and populates the symbol table.

*   **Division Tracking**: The parser tracks division boundaries using `cbl_division_t` [gcc/cobol/symbols.h:116-121]() to enforce valid clause ordering [gcc/cobol/parse_ante.h:74-76]().
*   **Syntax-Only Mode**: If data division errors preclude code generation, the parser transitions into `mode_syntax_only` to continue diagnosing errors throughout the Procedure Division without emitting trees [gcc/cobol/parse_ante.h:78-107]().

### Diagram: Source to IR Flow

This diagram bridges the Natural Language Space of COBOL constructs to the Code Entity Space of the `gcobol` implementation.

```mermaid
graph TD
    subgraph "Source Space"
        SRC["COBOL Source (.cbl)"]
        CPY["Copybooks (.cpy)"]
    end

    subgraph "Lexer & CDF (Code Entity Space)"
        LEX["scan.l"]
        CDF["cdf.y / lexio.cc"]
        REPLACE["recognize_replacements()"]
    end

    subgraph "Parser (Code Entity Space)"
        BISON["parse.y"]
        SYM_TAB["symbol_table_t"]
    end

    subgraph "Code Generation (GENERIC/GIMPLE)"
        GENAPI["genapi.cc"]
        GG["gengen.cc (gg_* helpers)"]
    end

    SRC --> LEX
    CPY --> CDF
    LEX --> CDF
    CDF --> REPLACE
    REPLACE --> BISON
    BISON --> SYM_TAB
    BISON --> GENAPI
    GENAPI --> GG
    GG --> GCC_ME["GCC Middle-End"]
```
Sources: [gcc/cobol/scan.l:86-119](), [gcc/cobol/parse.y:31-102](), [gcc/cobol/lexio.cc:145-198](), [gcc/cobol/genapi.cc:31-60]().

---

## Symbol Table Management

COBOL requires an intricate symbol table to represent hierarchical records (Level numbers 01–49), redefines, and renamed items. The symbol table is implemented in `symbols.cc` and declared in `symbols.h`.

### Implementation Details
To support very large COBOL copybooks and data structures while ensuring pointer stability across extensions, the symbol table uses a temporary memory-mapped file (`mmap`).

*   **Structure**: The global symbol table is managed via `struct symbol_table_t` [gcc/cobol/symbols.cc:92-155]().
*   **Dynamic Extension**: When capacity is exhausted, `symbol_table_extend()` uses `ftruncate()` and `mmap()` to grow the backing store while keeping prior references valid [gcc/cobol/symbols.cc:157-201]().
*   **Dialect Handling**: Dialect flags (ISO, IBM, Micro Focus, GNU) are evaluated using inline helpers such as `dialect_ibm()` and `dialect_mf()` [gcc/cobol/symbols.h:83-91]().

### Key Entities
| Entity | Role | File Reference |
| :--- | :--- | :--- |
| `symbol_table_t` | Core table tracking scopes, variables, files, and labels | [gcc/cobol/symbols.cc:92-155]() |
| `symbol_table_extend()` | Grows the memory-mapped symbol table backing file | [gcc/cobol/symbols.cc:157-201]() |
| `cbl_division_t` | Enumerates standard COBOL compilation divisions | [gcc/cobol/symbols.h:116-121]() |

Sources: [gcc/cobol/symbols.cc:92-201](), [gcc/cobol/symbols.h:83-121]().

---

## Code Generation (`genapi`)

The `genapi` module (`genapi.cc`) bridges semantic actions in the Bison parser to GCC's tree infrastructure (`tree.h`). It relies on `gengen.cc` and helper macros (prefixed with `gg_`) to emit GENERIC nodes.

### Execution Logic
*   **Variable Allocation**: `gg_define_variable()` allocates GCC tree variables corresponding to COBOL data items [gcc/cobol/genapi.cc:186-186]().
*   **Statement Translation**: Parser actions invoke entry points like `parser_move()` and arithmetic routines (`genmath.cc`) to generate intermediate expressions. For instance, optimizations for contiguous moves are handled by helper routines like `mh_identical()` [gcc/cobol/move.cc:164-211]().
*   **Main Synthesis**: When `-main` is active, the frontend synthesizes a C `main()` function wrapper that initializes the runtime and invokes the primary program [gcc/cobol/genapi.cc:147-157]().

### Diagram: Code Generation Bridge

This diagram maps COBOL verbs to internal code generation functions and their resulting GCC tree actions.

```mermaid
graph LR
    subgraph "COBOL Language"
        MOVE["MOVE A TO B"]
        ADD["ADD A TO B"]
        PERFORM["PERFORM PROC-1"]
    end

    subgraph "genapi / genutil (Code Entity Space)"
        PMOVE["parser_move()"]
        PADD["parser_add()"]
        PPERFORM["parser_perform()"]
        GG_MEMCPY["gg_memcpy()"]
        GG_CALL["gg_call()"]
    end

    subgraph "GCC Trees"
        MEMCPY_CALL["CALL_EXPR: memcpy"]
        PLUS_EXPR["PLUS_EXPR"]
        BRANCH["GOTO_EXPR / LABEL_EXPR"]
    end

    MOVE --> PMOVE
    ADD --> PADD
    PERFORM --> PPERFORM

    PMOVE --> GG_MEMCPY
    PADD --> PLUS_EXPR
    PPERFORM --> GG_CALL
    GG_MEMCPY --> MEMCPY_CALL
```
Sources: [gcc/cobol/genapi.cc:31-186](), [gcc/cobol/move.cc:164-211]().

---

## Runtime Library (`libgcobol`)

The `libgcobol` library implements runtime support routines for operations too complex or verbose to expand directly into inline GENERIC trees.

### Core Components
*   **Data Conversion & Movement**: Implements runtime coercion functions (e.g., `__gg__move()`) supporting decimal-to-binary conversions, packing, and truncation rules [libgcobol/libgcobol.cc:213-222]().
*   **Exception Subsystem**: Manages declarative exception handling and error status codes via internal runtime hooks (`ec.h`, `exceptl.h`) [libgcobol/libgcobol.cc:63-79]().
*   **File I/O**: Manages sequential, relative, and indexed COBOL file organizations, interacting with system file routines through `gfileio.cc` [libgcobol/libgcobol.cc:70-70]().

Sources: [libgcobol/libgcobol.cc:30-222](), [libgcobol/libgcobol.h:1-50]().

---

