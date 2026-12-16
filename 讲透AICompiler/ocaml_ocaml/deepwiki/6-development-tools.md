<!-- source: DeepWiki mcp.deepwiki.com · repo ocaml/ocaml · page 6 Development Tools · fetched 2026-11-17 -->

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [debugger/breakpoints.ml](debugger/breakpoints.ml)
- [debugger/command_line.ml](debugger/command_line.ml)
- [debugger/debugcom.ml](debugger/debugcom.ml)
- [debugger/debugcom.mli](debugger/debugcom.mli)
- [debugger/eval.ml](debugger/eval.ml)
- [debugger/frames.ml](debugger/frames.ml)
- [debugger/loadprinter.ml](debugger/loadprinter.ml)
- [debugger/main.ml](debugger/main.ml)
- [debugger/parameters.ml](debugger/parameters.ml)
- [debugger/parameters.mli](debugger/parameters.mli)
- [debugger/parser_aux.mli](debugger/parser_aux.mli)
- [debugger/printval.ml](debugger/printval.ml)
- [debugger/printval.mli](debugger/printval.mli)
- [debugger/program_management.ml](debugger/program_management.ml)
- [debugger/show_information.ml](debugger/show_information.ml)
- [debugger/show_source.ml](debugger/show_source.ml)
- [debugger/show_source.mli](debugger/show_source.mli)
- [debugger/source.ml](debugger/source.ml)
- [debugger/symbols.ml](debugger/symbols.ml)
- [debugger/symbols.mli](debugger/symbols.mli)
- [debugger/time_travel.ml](debugger/time_travel.ml)
- [debugger/unix_tools.ml](debugger/unix_tools.ml)
- [debugger/unix_tools.mli](debugger/unix_tools.mli)
- [toplevel/genprintval.ml](toplevel/genprintval.ml)
- [toplevel/genprintval.mli](toplevel/genprintval.mli)
- [toplevel/topdirs.ml](toplevel/topdirs.ml)
- [toplevel/topdirs.mli](toplevel/topdirs.mli)
- [toplevel/toploop.ml](toplevel/toploop.ml)
- [toplevel/toploop.mli](toplevel/toploop.mli)

</details>



This page provides a high-level overview of the development tools included within the OCaml system. These tools comprise the interactive toplevel REPL, the source-level debugger, documentation generators, and utilities for lexing, parsing, and profiling. Each subsection introduces a major tool or subsystem and links to detailed child pages that cover their technical specifics.

---

## Interactive Toplevel

The OCaml toplevel is an interactive Read-Eval-Print Loop (REPL) enabling immediate execution of OCaml phrases. It supports evaluation of code typed interactively, loading of scripts and files, and has extensible directives like `#use` and `#load`. The toplevel uses the bytecode interpreter underneath to evaluate phrases, integrating typing, compilation to bytecode, and execution in a tightly coupled pipeline.

```mermaid
graph TD
    subgraph "Toplevel/mainloop [toplevel/toploop.ml]"
        LEXBUF["Lexing: lexbuf"] --> PARSE["Parsing: parse_use_file"]
        PARSE --> PHRASE["Parsed phrase"]
        PHRASE --> PRE["Preprocessing phrase (PPX etc.)"]
        PRE --> EXEC["Execution: execute_phrase"]
        EXEC --> PRINT["Result printing"]
        PRINT --> LEXBUF
    end

    subgraph "Evaluation pipeline [toplevel/toploop.ml]"
        EXEC --> TYPECK["Typing: Typing.type_structure"]
        TYPECK --> TRANSL["Translation: Translcore.transl_store_phrases"]
        TRANSL --> BYTEGEN["Bytecode generation: Bytegen.compile_phrase"]
        BYTEGEN --> INTERP["Interpretation: Interp.interprete_bytecode"]
    end

    subgraph "Directives and environment [toplevel/topdirs.ml]"
        DIR["Toplevel directives (#load, #use, #install_printer)"] --> EXEC
    end
```

Key modules and roles:
- **Toploop**: The main REPL loop, input preprocessing, and script execution engine [toplevel/toploop.ml:20-53]()  
- **Topeval**: Conducts typing, translation to Lambda, bytecode compilation, and bytecode interpretation [toplevel/toploop.ml:146-146]()  
- **Topdirs**: Implements many interactive directives for loading code, managing environments, and printers [toplevel/topdirs.ml:16-23]()  
- **Genprintval**: Provides generic and user-extensible value printers that convert OCaml runtime values into printable trees [toplevel/genprintval.ml:25-125]()

For further details, see the [Interactive Toplevel](#6.1) child page.

Sources: [toplevel/toploop.ml:20-53](), [toplevel/topdirs.ml:16-23](), [toplevel/genprintval.ml:25-125]()

---

## Debugger (ocamldebug)

The OCaml debugger (`ocamldebug`) facilitates source-level debugging of bytecode executables. It supports symbolic breakpoints, stepping, examination of values, and notably includes *time-travel* debugging—allowing navigation backward and forward through the program’s execution history via checkpoints.

```mermaid
graph LR
    CMDLINE["Command loop (debugger/command_line.ml)"] -->|Issue debugger commands| TIME_TRAVEL["Time-travel control (debugger/time_travel.ml)"]
    TIME_TRAVEL -->|Manage checkpoints| PROG_MGMT["Program management & loading (debugger/program_management.ml)"]
    TIME_TRAVEL -->|Control execution & breakpoints| BKPTS["Breakpoint management (debugger/breakpoints.ml)"]
    TIME_TRAVEL --> SYMBOLS["Symbol loading & event map (debugger/symbols.ml)"]
    TIME_TRAVEL --> PRINTVAL["Value printing (debugger/printval.ml)"]
    PROG_MGMT --> SYMBOLS
    PRINTVAL -->|Use symbol info| SYMBOLS
```

Core components:
- **Command_line**: Handles the CLI to the debugger, parsing, and dispatching commands [debugger/command_line.ml:170-194]()  
- **Time_travel**: Implements reverse execution and checkpoint management [debugger/time_travel.ml:1-20]()  
- **Program_management**: Manages loading, connections, and program lifecycle [debugger/program_management.ml:1-110]()  
- **Symbols**: Reads and manages symbols and debugging events in the debug information [debugger/symbols.ml:1-59]()  
- **Printval**: Prints runtime values during debugging sessions [debugger/printval.ml:1-98]()  

The debugger communicates with the running program via socket connections and supports advanced features like breakpoint conditions and symbol resolution. It registers custom printers akin to the toplevel’s printing system.

For full coverage, see the [Debugger](#6.5) child page.

Sources: [debugger/command_line.ml:170-194](), [debugger/time_travel.ml:1-20](), [debugger/symbols.ml:1-59](), [debugger/printval.ml:1-98](), [debugger/program_management.ml:1-110]()

---

## OCamldoc and Documentation Tools

OCamldoc is the primary documentation generator for OCaml source code. It extracts comments and type information from `.ml` and `.mli` files to produce structured documentation in multiple output formats, including HTML, LaTeX, man pages, and Texinfo.

```mermaid
graph LR
    SRC["Source (.ml, .mli)"] --> PARSE["Parsing and Type-checking (Compiler frontend)"]
    PARSE --> ODOC_AST["Odoc AST Analysis"]
    ODOC_AST --> INFO["Odoc_info (Documentation model)"]
    INFO --> HTML["HTML backend"]
    INFO --> LATEX["LaTeX backend"]
    INFO --> MAN["Man pages backend"]
    INFO --> TEXI["Texinfo backend"]
```

Major phases:
- Frontend analysis utilizes the compiler's typed AST, converting it to a documentation AST [ocamldoc/odoc_ast.ml:116-120](), [ocamldoc/odoc_sig.ml:59-63]()  
- The `Odoc_info` module captures documentation metadata such as comments, authors, signature items, and cross-references [ocamldoc/odoc_info.mli:95-108]()  
- Multiple backends generate output suitable for different environments: HTML for web, LaTeX for printed manuals, man pages, and Texinfo for GNU info systems [ocamldoc/odoc_html.ml:16-33]()  

Additionally, tools like `ocamlobjinfo` and shape-based inspection utilities exist for analyzing compiled object files and interfaces.

Refer to the [OCamldoc and Documentation Tools](#6.4) for deep technical details.

Sources: [ocamldoc/odoc_ast.ml:116-120](), [ocamldoc/odoc_info.mli:95-108](), [ocamldoc/odoc_html.ml:16-33]()

---

## Lexer and Parser Generators

The OCaml distribution includes two classic tools for language frontends:
- **ocamllex**: A lexer generator that compiles regular expressions into deterministic finite automatons used for scanning input [lexer.mll & related files, not listed here]  
- **ocamlyacc**: An LALR parser generator (similar to Yacc), producing parsers from grammar specifications [parser.mly & related files, not listed here]

These tools are fundamental to the implementation of the OCaml compiler itself, which uses `ocamllex` and `ocamlyacc` to produce its lexer and parser components.

For further information, see the [Lexer and Parser Generators](#6.6).

---

## Error Reporting and Compiler Driver

Two essential systems unify the compiler and tooling experience:
- The **Compiler Driver** manages command-line interface parsing, orchestrates compilation modes, and invokes compiler phases [driver/main_args.ml:16-791]() and [utils/clflags.ml:16-150]().  
- The **Error Reporting** framework tracks locations, warnings, and errors with rich contextual information and source highlighting, leveraging modules like [parsing/location.ml:15-82]() and [utils/warnings.ml:20-201]().

These subsystems ensure consistent error messages, warnings customization, and a smooth user feedback cycle across compilation and interactive sessions.

Details are covered in the respective child pages [Error Reporting](#6.2) and [Compiler Driver](#6.3).

Sources: [driver/main_args.ml:16-791](), [utils/clflags.ml:16-150](), [parsing/location.ml:15-82](), [utils/warnings.ml:20-201]()

---

In summary, OCaml’s development tools ecosystem is rich and tightly integrated, offering interactive evaluation, robust debugging, comprehensive documentation generation, configurable compilation orchestration, and foundational lexer/parser generation. Each tool is backed by carefully designed modules within the OCaml source tree and exposed through user-facing CLIs or APIs.

For detailed exploration, consult the associated child pages:

- [Interactive Toplevel](#6.1)  
- [Error Reporting](#6.2)  
- [Compiler Driver](#6.3)  
- [OCamldoc and Documentation Tools](#6.4)  
- [Debugger](#6.5)  
- [Lexer and Parser Generators](#6.6)

---

