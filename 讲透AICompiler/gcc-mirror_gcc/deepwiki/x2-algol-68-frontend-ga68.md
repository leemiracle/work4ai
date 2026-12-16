<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page Algol 68 Frontend (ga68) · fetched 2026-11-17 -->

# Algol 68 Frontend (ga68)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/algol68/Make-lang.in](gcc/algol68/Make-lang.in)
- [gcc/algol68/README](gcc/algol68/README)
- [gcc/algol68/a68-diagnostics.cc](gcc/algol68/a68-diagnostics.cc)
- [gcc/algol68/a68-exports.cc](gcc/algol68/a68-exports.cc)
- [gcc/algol68/a68-imports-archive.cc](gcc/algol68/a68-imports-archive.cc)
- [gcc/algol68/a68-imports.cc](gcc/algol68/a68-imports.cc)
- [gcc/algol68/a68-lang.cc](gcc/algol68/a68-lang.cc)
- [gcc/algol68/a68-low-bits.cc](gcc/algol68/a68-low-bits.cc)
- [gcc/algol68/a68-low-bools.cc](gcc/algol68/a68-low-bools.cc)
- [gcc/algol68/a68-low-chars.cc](gcc/algol68/a68-low-chars.cc)
- [gcc/algol68/a68-low-clauses.cc](gcc/algol68/a68-low-clauses.cc)
- [gcc/algol68/a68-low-coercions.cc](gcc/algol68/a68-low-coercions.cc)
- [gcc/algol68/a68-low-complex.cc](gcc/algol68/a68-low-complex.cc)
- [gcc/algol68/a68-low-decls.cc](gcc/algol68/a68-low-decls.cc)
- [gcc/algol68/a68-low-generator.cc](gcc/algol68/a68-low-generator.cc)
- [gcc/algol68/a68-low-holes.cc](gcc/algol68/a68-low-holes.cc)
- [gcc/algol68/a68-low-ints.cc](gcc/algol68/a68-low-ints.cc)
- [gcc/algol68/a68-low-misc.cc](gcc/algol68/a68-low-misc.cc)
- [gcc/algol68/a68-low-moids.cc](gcc/algol68/a68-low-moids.cc)
- [gcc/algol68/a68-low-multiples.cc](gcc/algol68/a68-low-multiples.cc)
- [gcc/algol68/a68-low-prelude.cc](gcc/algol68/a68-low-prelude.cc)
- [gcc/algol68/a68-low-reals.cc](gcc/algol68/a68-low-reals.cc)
- [gcc/algol68/a68-low-runtime.cc](gcc/algol68/a68-low-runtime.cc)
- [gcc/algol68/a68-low-runtime.def](gcc/algol68/a68-low-runtime.def)
- [gcc/algol68/a68-low-structs.cc](gcc/algol68/a68-low-structs.cc)
- [gcc/algol68/a68-low-unions.cc](gcc/algol68/a68-low-unions.cc)
- [gcc/algol68/a68-low-units.cc](gcc/algol68/a68-low-units.cc)
- [gcc/algol68/a68-low.cc](gcc/algol68/a68-low.cc)
- [gcc/algol68/a68-moids-diagnostics.cc](gcc/algol68/a68-moids-diagnostics.cc)
- [gcc/algol68/a68-moids-misc.cc](gcc/algol68/a68-moids-misc.cc)
- [gcc/algol68/a68-moids-sorting.cc](gcc/algol68/a68-moids-sorting.cc)
- [gcc/algol68/a68-moids-to-string.cc](gcc/algol68/a68-moids-to-string.cc)
- [gcc/algol68/a68-parser-attrs.def](gcc/algol68/a68-parser-attrs.def)
- [gcc/algol68/a68-parser-bottom-up.cc](gcc/algol68/a68-parser-bottom-up.cc)
- [gcc/algol68/a68-parser-brackets.cc](gcc/algol68/a68-parser-brackets.cc)
- [gcc/algol68/a68-parser-extract.cc](gcc/algol68/a68-parser-extract.cc)
- [gcc/algol68/a68-parser-keywords.cc](gcc/algol68/a68-parser-keywords.cc)
- [gcc/algol68/a68-parser-modes.cc](gcc/algol68/a68-parser-modes.cc)
- [gcc/algol68/a68-parser-moids-check.cc](gcc/algol68/a68-parser-moids-check.cc)
- [gcc/algol68/a68-parser-pragmat.cc](gcc/algol68/a68-parser-pragmat.cc)
- [gcc/algol68/a68-parser-prelude.cc](gcc/algol68/a68-parser-prelude.cc)
- [gcc/algol68/a68-parser-scanner.cc](gcc/algol68/a68-parser-scanner.cc)
- [gcc/algol68/a68-parser-scope.cc](gcc/algol68/a68-parser-scope.cc)
- [gcc/algol68/a68-parser-taxes.cc](gcc/algol68/a68-parser-taxes.cc)
- [gcc/algol68/a68-parser-top-down.cc](gcc/algol68/a68-parser-top-down.cc)
- [gcc/algol68/a68-parser-victal.cc](gcc/algol68/a68-parser-victal.cc)
- [gcc/algol68/a68-parser.cc](gcc/algol68/a68-parser.cc)
- [gcc/algol68/a68-pretty-print.h](gcc/algol68/a68-pretty-print.h)
- [gcc/algol68/a68-tree.def](gcc/algol68/a68-tree.def)
- [gcc/algol68/a68-types.h](gcc/algol68/a68-types.h)
- [gcc/algol68/a68.h](gcc/algol68/a68.h)
- [gcc/algol68/ga68-coding-guidelines.texi](gcc/algol68/ga68-coding-guidelines.texi)
- [gcc/algol68/ga68-exports.pk](gcc/algol68/ga68-exports.pk)
- [gcc/algol68/ga68.texi](gcc/algol68/ga68.texi)
- [gcc/algol68/lang.opt](gcc/algol68/lang.opt)
- [gcc/m2/lang.opt](gcc/m2/lang.opt)
- [gcc/testsuite/algol68/compile/error-attr-format-token-1.a68](gcc/testsuite/algol68/compile/error-attr-format-token-1.a68)
- [gcc/testsuite/algol68/compile/error-loop-1.a68](gcc/testsuite/algol68/compile/error-loop-1.a68)
- [gcc/testsuite/algol68/compile/error-nest-4.a68](gcc/testsuite/algol68/compile/error-nest-4.a68)
- [gcc/testsuite/algol68/compile/formal-hole-1.a68](gcc/testsuite/algol68/compile/formal-hole-1.a68)
- [gcc/testsuite/algol68/compile/formal-hole-2.a68](gcc/testsuite/algol68/compile/formal-hole-2.a68)
- [gcc/testsuite/algol68/compile/modules/program-11.a68](gcc/testsuite/algol68/compile/modules/program-11.a68)
- [gcc/testsuite/algol68/compile/modules/program-error-multiple-delaration-module-1.a68](gcc/testsuite/algol68/compile/modules/program-error-multiple-delaration-module-1.a68)
- [gcc/testsuite/algol68/compile/warning-scope-module-1.a68](gcc/testsuite/algol68/compile/warning-scope-module-1.a68)
- [gcc/testsuite/algol68/compile/warning-scope-module-2.a68](gcc/testsuite/algol68/compile/warning-scope-module-2.a68)
- [gcc/testsuite/algol68/execute/backslash-1.a68](gcc/testsuite/algol68/execute/backslash-1.a68)
- [gcc/testsuite/algol68/execute/char-in-string-1.a68](gcc/testsuite/algol68/execute/char-in-string-1.a68)
- [gcc/testsuite/algol68/execute/gen-in-constructor-1.a68](gcc/testsuite/algol68/execute/gen-in-constructor-1.a68)
- [gcc/testsuite/algol68/execute/gen-in-constructor-2.a68](gcc/testsuite/algol68/execute/gen-in-constructor-2.a68)
- [gcc/testsuite/algol68/execute/max-abs-char-1.a68](gcc/testsuite/algol68/execute/max-abs-char-1.a68)
- [gcc/testsuite/algol68/execute/modules/Modules20.map](gcc/testsuite/algol68/execute/modules/Modules20.map)
- [gcc/testsuite/algol68/execute/modules/module-bar.a68](gcc/testsuite/algol68/execute/modules/module-bar.a68)
- [gcc/testsuite/algol68/execute/modules/module-foo.a68](gcc/testsuite/algol68/execute/modules/module-foo.a68)
- [gcc/testsuite/algol68/execute/modules/module17.a68](gcc/testsuite/algol68/execute/modules/module17.a68)
- [gcc/testsuite/algol68/execute/modules/module22bar.a68](gcc/testsuite/algol68/execute/modules/module22bar.a68)
- [gcc/testsuite/algol68/execute/modules/module22foo.a68](gcc/testsuite/algol68/execute/modules/module22foo.a68)
- [gcc/testsuite/algol68/execute/modules/module25a.a68](gcc/testsuite/algol68/execute/modules/module25a.a68)
- [gcc/testsuite/algol68/execute/modules/module25b.a68](gcc/testsuite/algol68/execute/modules/module25b.a68)
- [gcc/testsuite/algol68/execute/modules/program-19.a68](gcc/testsuite/algol68/execute/modules/program-19.a68)
- [gcc/testsuite/algol68/execute/modules/program-20.a68](gcc/testsuite/algol68/execute/modules/program-20.a68)
- [gcc/testsuite/algol68/execute/modules/program-22.a68](gcc/testsuite/algol68/execute/modules/program-22.a68)
- [gcc/testsuite/algol68/execute/modules/program-25.a68](gcc/testsuite/algol68/execute/modules/program-25.a68)
- [gcc/testsuite/algol68/execute/not-word-bits-1.a68](gcc/testsuite/algol68/execute/not-word-bits-1.a68)
- [gcc/testsuite/algol68/execute/posix-exit-1.a68](gcc/testsuite/algol68/execute/posix-exit-1.a68)
- [gcc/testsuite/algol68/execute/pow-real-1.a68](gcc/testsuite/algol68/execute/pow-real-1.a68)
- [gcc/testsuite/algol68/execute/word-bits-shift-1.a68](gcc/testsuite/algol68/execute/word-bits-shift-1.a68)
- [gcc/testsuite/gcc.misc-tests/help.exp](gcc/testsuite/gcc.misc-tests/help.exp)
- [libga68/Makefile.am](libga68/Makefile.am)
- [libga68/Makefile.in](libga68/Makefile.in)
- [libga68/README](libga68/README)
- [libga68/acinclude.m4](libga68/acinclude.m4)
- [libga68/aclocal.m4](libga68/aclocal.m4)
- [libga68/config.h.in](libga68/config.h.in)
- [libga68/configure](libga68/configure)
- [libga68/configure.ac](libga68/configure.ac)
- [libga68/floor.c](libga68/floor.c)
- [libga68/ga68-alloc.c](libga68/ga68-alloc.c)
- [libga68/ga68-error.c](libga68/ga68-error.c)
- [libga68/ga68-math.c](libga68/ga68-math.c)
- [libga68/ga68-posix.c](libga68/ga68-posix.c)
- [libga68/ga68-standenv.c](libga68/ga68-standenv.c)
- [libga68/ga68-unistr.c](libga68/ga68-unistr.c)
- [libga68/ga68.h](libga68/ga68.h)
- [libga68/ga68.map](libga68/ga68.map)
- [libga68/libga68.c](libga68/libga68.c)
- [libga68/libga68.spec.in](libga68/libga68.spec.in)
- [libga68/libtool-version](libga68/libtool-version)
- [libga68/m4/autoconf.m4](libga68/m4/autoconf.m4)

</details>



The `ga68` frontend implements support for the Algol 68 language within the GNU Compiler Collection. Its architecture manages the Van Wijngaarden two-level grammar via a Mailloux-type bottom-up parser, semantic mode resolution, lowering handlers targeting GCC's GENERIC tree representation, and an object-based module import/export system coupled with `libga68`.

## Compilation Pipeline

The compilation flow transforms Algol 68 text into GENERIC representation through tokenization, structural parsing, table elaborations, mode checking, and lowering.

### Pipeline Stages
1. **Scanning and Tokenization**: The scanner (`[gcc/algol68/a68-parser-scanner.cc:1-274]()`) reads source files, processes file inclusions (`[gcc/algol68/a68-parser-scanner.cc:38]()`), and produces linear symbol tokens (`[gcc/algol68/a68-parser.cc:47-49]()`).
2. **Top-Down & Parenthesis Checking**: The top-down parser establishes basic block ranges and validates matching parentheses (`[gcc/algol68/a68-parser.cc:81-85]()`).
3. **Bottom-Up Parsing**: The hand-coded Mailloux parser (`[gcc/algol68/a68-parser-bottom-up.cc:1-140]`) analyzes phrases and resolves structures where tags can precede their definitions (`[gcc/algol68/a68-parser-bottom-up.cc:22-30]()`).
4. **Mode Collection and Checking**: Phases 4 through 7 collect modes, enforce structural equivalence, apply coercion insertion, perform static scope checks, and evaluate dynamic stack allocations (`[gcc/algol68/a68-parser.cc:98-113]()`).
5. **Lowering**: Handlers in `[gcc/algol68/a68-low.cc:1-1798]()`, `[gcc/algol68/a68-low-units.cc:1-1399]()`, and `[gcc/algol68/a68-low-prelude.cc:1-1998]()` translate the tree nodes into GCC GENERIC `tree` nodes.

### Data Flow Diagram
This diagram bridges natural language input to internal code entities across the front-end pipeline.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Source["Algol68SourceText"]
    end

    subgraph "CodeEntitySpace"
        Scanner["a68_file_read (a68-parser-scanner.cc)"]
        Parser["a68_parser_state (a68-parser.cc)"]
        BottomUp["reduce_units (a68-parser-bottom-up.cc)"]
        NodeStruct["NODE_T (a68-types.h)"]
        Lowerer["a68_lower_identifier (a68-low-units.cc)"]
        GenericTree["GENERIC tree (tree.h)"]
    end

    Source --> Scanner
    Scanner --> Parser
    Parser --> NodeStruct
    NodeStruct --> BottomUp
    BottomUp --> Lowerer
    Lowerer --> GenericTree
```
**Sources:** [gcc/algol68/a68-parser-scanner.cc:1-191](), [gcc/algol68/a68-parser.cc:47-113](), [gcc/algol68/a68-parser-bottom-up.cc:22-128](), [gcc/algol68/a68-low-units.cc:56-161]()

---

## Parser Architecture

The parser implements B. J. Mailloux's thesis approach to parsing Algol 68 two-level grammars, rendering them LALR through phrase scanning and bottom-up reduction (`[gcc/algol68/a68-parser-bottom-up.cc:22-30]()`).

### Core Parser Mechanics
- **Phrase and Branch Handling**: Parse trees link sibling nodes in phrases via `NEXT` and `PREVIOUS` pointers, while sub-trees branch via `SUB` pointers (`[gcc/algol68/a68-parser-bottom-up.cc:37-52]()`).
- **Reduction Routines**: Functions such as `reduce_units` (`[gcc/algol68/a68-parser-bottom-up.cc:127]()`), `reduce_enclosed_clauses` (`[gcc/algol68/a68-parser-bottom-up.cc:135]()`), and `reduce_serial_clauses` (`[gcc/algol68/a68-parser-bottom-up.cc:131]()`) structure the statement sequences.
- **Bold Tag Elaboration**: The function `a68_elaborate_bold_tags` processes bold tags to classify them as indicants, operators, or module indicants (`[gcc/algol68/a68-parser-extract.cc:145-186]()`).

**Sources:** [gcc/algol68/a68-parser-bottom-up.cc:22-140](), [gcc/algol68/a68-parser-extract.cc:99-186]()

---

## Lowering to GENERIC

The lowering subsystem converts the validated `NODE_T` parse tree into GCC `tree` nodes suitable for middle-end optimization and code generation.

### Mangling and Identifier Resolution
- **Mangling**: `get_mangled_identifier_or_indicant` translates bold words, operators, and tags into valid symbol identifiers. Monads and nomads (e.g., `%`, `^`, `&`, `+`, `-`) are encoded with descriptive letter sequences followed by underscores (`[gcc/algol68/a68-low.cc:76-170]()`).
- **Applied Identifiers**: `a68_lower_identifier` resolves applied identifiers against the symbol table or instantiates external references (`[gcc/algol68/a68-low-units.cc:56-161]()`).
- **String Denotations**: `a68_lower_string_denotation` processes UTF-8 strings into UCS-4 multiples (`[gcc/algol68/a68-low-units.cc:174-198]()`).
- **Prelude Lowering**: Operators and standard math functions are lowered via dedicated handlers such as `a68_lower_negate2` and `a68_lower_plus_int` (`[gcc/algol68/a68-low-prelude.cc:91-175]()`).

### Entity Association Diagram
This diagram links language syntax elements to their lowering C++ functions.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        LangIdent["Identifier"]
        LangString["StringDenotation"]
        LangOp["PlusOperator"]
    end

    subgraph "CodeEntitySpace"
        FnIdent["a68_lower_identifier (a68-low-units.cc)"]
        FnString["a68_lower_string_denotation (a68-low-units.cc)"]
        FnOp["a68_lower_plus_int (a68-low-prelude.cc)"]
        GenTree["tree (tree.h)"]
    end

    LangIdent --> FnIdent
    LangString --> FnString
    LangOp --> FnOp

    FnIdent --> GenTree
    FnString --> GenTree
    FnOp --> GenTree
```
**Sources:** [gcc/algol68/a68-low.cc:76-186](), [gcc/algol68/a68-low-units.cc:56-198](), [gcc/algol68/a68-low-prelude.cc:169-175]()

---

## Module System and libga68

Algol 68 provides separate compilation through modules and export records.

### Import/Export Mechanisms
- **Export Data Section**: Export metadata is stored in section `.a68_exports` under segment `__GNU_A68` (`[gcc/algol68/a68.h:69-77]()`).
- **Module Mapping**: `a68_process_module_map` parses module map specifications and binds filenames to module indicants (`[gcc/algol68/a68-imports.cc:88-148]()`).
- **Export Reading**: `a68_read_export_data` uses `simple_object_start_read` to retrieve section contents from object files or archives (`[gcc/algol68/a68-imports.cc:167-230]()`).
- **Standard Prelude**: The standenv symbol table is populated via `add_a68_standenv` and `stand_moids` (`[gcc/algol68/a68-parser-prelude.cc:50-164]()`).

**Sources:** [gcc/algol68/a68-imports.cc:88-230](), [gcc/algol68/a68.h:69-77](), [gcc/algol68/a68-parser-prelude.cc:50-164]()

---

