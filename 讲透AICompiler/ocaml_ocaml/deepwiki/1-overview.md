<!-- source: DeepWiki mcp.deepwiki.com · repo ocaml/ocaml · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.depend](.depend)
- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [AI.md](AI.md)
- [BOOTSTRAP.adoc](BOOTSTRAP.adoc)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Changes](Changes)
- [HACKING.adoc](HACKING.adoc)
- [INSTALL.adoc](INSTALL.adoc)
- [Makefile](Makefile)
- [Makefile.build_config.in](Makefile.build_config.in)
- [Makefile.common](Makefile.common)
- [Makefile.config.in](Makefile.config.in)
- [Makefile.dev](Makefile.dev)
- [README.adoc](README.adoc)
- [README.win32.adoc](README.win32.adoc)
- [VERSION](VERSION)
- [aclocal.m4](aclocal.m4)
- [asmcomp/dune](asmcomp/dune)
- [boot/ocamlc](boot/ocamlc)
- [boot/ocamllex](boot/ocamllex)
- [build-aux/Makefile](build-aux/Makefile)
- [build-aux/ax_check_compile_flag.m4](build-aux/ax_check_compile_flag.m4)
- [build-aux/dune](build-aux/dune)
- [build-aux/ocaml_version.m4](build-aux/ocaml_version.m4)
- [bytecomp/dune](bytecomp/dune)
- [configure](configure)
- [configure.ac](configure.ac)
- [debugger/dune](debugger/dune)
- [dune](dune)
- [dune-project](dune-project)
- [ocaml-variants.opam](ocaml-variants.opam)
- [ocamldoc/dune](ocamldoc/dune)
- [ocamltest/dune](ocamltest/dune)
- [otherlibs/Makefile.otherlibs.common](otherlibs/Makefile.otherlibs.common)
- [otherlibs/dynlink/dune](otherlibs/dynlink/dune)
- [otherlibs/str/.depend](otherlibs/str/.depend)
- [otherlibs/str/dune](otherlibs/str/dune)
- [otherlibs/systhreads/.depend](otherlibs/systhreads/.depend)
- [otherlibs/systhreads/Makefile](otherlibs/systhreads/Makefile)
- [otherlibs/unix/.depend](otherlibs/unix/.depend)
- [otherlibs/unix/dune](otherlibs/unix/dune)
- [parsing/HACKING.adoc](parsing/HACKING.adoc)
- [runtime/HACKING.adoc](runtime/HACKING.adoc)
- [runtime/caml/m.h.in](runtime/caml/m.h.in)
- [runtime/caml/s.h.in](runtime/caml/s.h.in)
- [runtime/dune](runtime/dune)
- [runtime/gen_primitives.sh](runtime/gen_primitives.sh)
- [runtime/ints.c](runtime/ints.c)
- [stdlib/CONTRIBUTING.md](stdlib/CONTRIBUTING.md)
- [stdlib/Compflags](stdlib/Compflags)
- [stdlib/HACKING.adoc](stdlib/HACKING.adoc)
- [stdlib/Makefile](stdlib/Makefile)
- [stdlib/dune](stdlib/dune)
- [stdlib/dune_support/dune](stdlib/dune_support/dune)
- [stdlib/dune_support/new_predef_types.mli](stdlib/dune_support/new_predef_types.mli)
- [testsuite/HACKING.adoc](testsuite/HACKING.adoc)
- [testsuite/Makefile](testsuite/Makefile)
- [testsuite/tests/lib-bigarray/change_layout.ml](testsuite/tests/lib-bigarray/change_layout.ml)
- [testsuite/tests/lib-bigarray/change_layout.reference](testsuite/tests/lib-bigarray/change_layout.reference)
- [tools/check-typo](tools/check-typo)
- [tools/dune](tools/dune)
- [toplevel/dune](toplevel/dune)
- [typing/HACKING.adoc](typing/HACKING.adoc)
- [utils/config.common.ml.in](utils/config.common.ml.in)
- [utils/config.fixed.ml](utils/config.fixed.ml)
- [utils/config.generated.ml.in](utils/config.generated.ml.in)
- [utils/config.mli](utils/config.mli)
- [utils/domainstate.ml.c](utils/domainstate.ml.c)
- [utils/domainstate.mli.c](utils/domainstate.mli.c)
- [utils/dune](utils/dune)

</details>



This page provides a high-level introduction to the OCaml repository, which contains the reference implementation of the OCaml programming language. It serves as an entry point to understand the architecture, core components, and their interactions within the OCaml system.

## What is OCaml?

OCaml is a multi-paradigm programming language that combines functional, imperative, and object-oriented approaches. It features static typing with type inference, pattern matching, and a sophisticated module system. The OCaml repository contains the complete implementation, including the compiler, runtime system, standard library, and development tools.

## Repository Architecture

The OCaml system consists of several major components that work together to compile and run OCaml programs. These include the compiler front-end for parsing and typing, the middle-end representations and optimizations, separate backends producing bytecode and native code, the runtime system for executing compiled programs, the standard library, and various development tools.

```mermaid
flowchart TD
    subgraph "OCaml System"
        source["Source Code"] --> compiler
        
        subgraph "compiler"
            frontend["Frontend\nParsing & Typing"]
            middleend["Middle-end\nLambda IR"]
            byteback["Bytecode Backend"]
            nativeback["Native Backend"]
            
            frontend --> middleend
            middleend --> byteback
            middleend --> nativeback
        end
        
        byteback --> bytecode["Bytecode Executable"]
        nativeback --> native["Native Executable"]
        
        runtime["Runtime System"] --> execution["Program Execution"]
        bytecode --> runtime
        native --> runtime
        
        stdlib["Standard Library"] --> compiler
        stdlib --> runtime
        
        tools["Development Tools"] --> compiler
    end
```

### Detailed Description:

- **Source Code:** OCaml source code is input to the compiler.
- **Compiler Frontend:** Responsible for lexing, parsing the source text into abstract syntax trees (ASTs), and typing (type checking and inference).
- **Middle-end:** Translates typed ASTs into intermediate representations (notably the Lambda IR), performing optimizations and transformations.
- **Backends:** Two separate backends generate executables: one for portable bytecode (`ocamlc`), and one for optimized native code (`ocamlopt`).
- **Runtime System:** Executes bytecode or native programs, providing garbage collection, memory management, concurrency support, and interfacing with the operating system.
- **Standard Library:** Provides essential libraries and modules available to user programs.
- **Development Tools:** Include lexer/parser generators, documentation generators, REPL toplevel, and debugging tools.


Sources: [Makefile:16-41](), [configure:1-59](), [Changes:16-45]()

## Compilation Pipeline

OCaml's compilation pipeline transforms source code through several intermediate representations before producing either bytecode or native executables. The process is orchestrated primarily by these key compiler drivers:

- `ocamlc`: The bytecode compiler producing `.cmo` (bytecode object) and `.cma` (bytecode library) files.
- `ocamlopt`: The native-code compiler producing `.cmx` (native object) and `.cmxa` (native library) files.
- `ocaml`: The compiler driver that embeds both bytecode and native compilation capabilities.

```mermaid
flowchart TB
    source["OCaml Source Code (.ml)"] --> parser
    
    subgraph "Frontend"
        parser["Parser\n(parsing/parser.mly)"] --> ast["Parse Tree\n(parsing/parsetree.mli)"]
        ast --> typechecker["Type Checker\n(typing/typemod.ml)"]
        typechecker --> typedast["Typed Tree\n(typing/typedtree.ml)"]
        typedast --> lambda_gen["Lambda Generation\n(lambda/translcore.ml)"]
    end
    
    subgraph "Middle-end"
        lambda_gen --> lambda["Lambda IR\n(lambda/lambda.ml)"]
        lambda --> pattern_match["Pattern Matching\n(lambda/matching.ml)"]
        lambda --> simplif["Simplification\n(lambda/simplif.ml)"]
    end
    
    subgraph "Bytecode Backend"
        simplif --> bytegen["Bytecode Generation\n(bytecomp/bytegen.ml)"]
        bytegen --> bytecode["Bytecode\n(bytecomp/instruct.ml)"]
    end
    
    subgraph "Native Backend"
        simplif --> cmmgen["Cmm Generation\n(asmcomp/cmmgen.ml)"]
        cmmgen --> cmm["Cmm IR"]
        cmm --> selection["Instruction Selection"]
        selection --> emit["Assembly Emission\n(asmcomp/*/emit.mlp)"]
    end
    
    bytecode --> exe1["Bytecode Executable (.byte)"]
    emit --> exe2["Native Executable (.native)"]
```

### Key Points:

- The parser transforms `.ml` source files into an initial parse tree (Parsetree).
- The type checker verifies correctness and resolves types; annotated typed trees are produced (Typedtree).
- Lambda is the primary intermediate representation used for optimizations and simplifying code.
- The bytecode backend produces a portable bytecode sequence executable by the runtime interpreter.
- The native backend lowers the Lambda IR to Cmm (a lower-level intermediate representation), followed by instruction selection and assembly emission producing native machine code.

Sources: [Makefile:91-111](), [Makefile:113-171](), [Makefile:172-185](), [Makefile:37-41]()

## Bootstrapping Model

OCaml employs a multi-stage bootstrapping process to build the compiler and standard library:

1. **Bootstrap compilers in `boot/`:** The `boot/` directory contains precompiled bytecode executables like `ocamlc` and `ocamllex`. These are simple, trusted compilers used to initially build the more complex compiler sources.

2. **Building the runtime:** The runtime system (in C) is built first. It provides the execution environment for compiled OCaml programs.

3. **Compiling the compiler and libraries:** The bootstrap `ocamlc` is used to compile the rest of the compiler and the standard library in subsequent stages. After compiling with bootstrap binaries, the newly built compilers are used to build optimized versions (native code, etc.).

This approach supports portability and robustness in building the full system.

| Bootstrap Binary | Description                          |
|------------------|----------------------------------|
| `boot/ocamlc`    | Bytecode compiler bootstrap executable  |
| `boot/ocamllex`  | Lexer generator bootstrap executable   |

Sources: [Makefile:21-34](), [stdlib/Makefile:29-46](), [boot/ocamlc:1-10](), [boot/ocamllex:1-10]()

## Key Binaries

- **`ocamlc` (bytecode compiler):** Compiles `.ml` files to bytecode object files (`.cmo`). It supports library archives (`.cma`), and generates `.cmi` compiled interface files as type information. Runs on the OCaml bytecode runtime (`ocamlrun`).

- **`ocamlopt` (native compiler):** Compiles `.ml` files to native object files (`.cmx`) and produces native executables or libraries (`.cmxa`). It performs more aggressive optimizations and produces platform-specific code.

- **`ocaml` (compiler driver and toplevel):** Serves as the main driver for compilation invoking `ocamlc` or `ocamlopt` as needed. Also includes the interactive toplevel REPL, allowing users to evaluate OCaml code interactively.

These binaries integrate with the runtime system to support program execution.

Sources: [boot/ocamlc:1-10](), [Makefile:34-40](), [Makefile:39-41]()

## Runtime System

The OCaml runtime is implemented mainly in C (under the `runtime/` directory) and provides essential services such as:

- **Memory Management:** Generational garbage collection with minor and major collectors.
- **Multithreading and Domains:** Support for OCaml’s concurrency model and multicore domains.
- **Signal Handling and Other OS Interactions:** Enables smooth interaction with the OS environment.
- **Bytecode Interpreter:** Executes OCaml bytecode produced by `ocamlc`.

```mermaid
graph TD
    subgraph "Runtime System"
        gc["Garbage Collection"] --> minor["Minor GC\n(runtime/minor_gc.c)"]
        gc --> major["Major GC\n(runtime/major_gc.c)"]
        
        domains["Domains\n(runtime/domain.c)"] --> gc
        domains --> memory["Memory Management\n(runtime/memory.c)"]
        
        threads["Threads\n(otherlibs/systhreads/st_stubs.c)"] --> domains
        
        signals["Signal Handling\n(runtime/signals.c)"]
        sigs --> gc
    end
```

Recent changes improved multi-domain GC prefetching and fixed ephemeron handling for better performance and correctness in concurrent environments.

Sources: [Changes:16-45](), [Changes:52-65](), [Makefile:39-40]()

## Standard Library

The OCaml standard library is the collection of core modules for common data structures, utilities, and functionalities. It is built during the compiler build process using the compiler itself.

Core library modules reside in the `stdlib/` directory. External libraries like Unix, Threads, and Dynlink exist under `otherlibs/`.

```mermaid
graph TD
    subgraph "Core Standard Library"
        stdlib["Stdlib\n(stdlib/stdlib.ml)"]
        format["Format\n(stdlib/format.ml)"]
        list["List\n(stdlib/list.ml)"]
        atomic["Atomic\n(stdlib/atomic.ml)"]
    end
    
    subgraph "Other Libraries"
        unix["Unix\n(otherlibs/unix)"]
        threads["Threads\n(otherlibs/systhreads)"]
        dynlink["Dynlink\n(otherlibs/dynlink)"]
    end
```

Recent library extensions include atomic operations, new collection functions such as `List.append_map`, and improvements to the formatting and Unix interface modules.

Sources: [stdlib/Makefile:59-64](), [Changes:114-171](), [Makefile:40-41]()

## Build System

The OCaml build system is based on GNU Autoconf and Make, using the following key components:

- **`configure` script:** Detects platform specifics and configures the build environment, generating `Makefile.config`. It defines compilation flags, magic numbers for OCaml file formats (`.cmi`, `.cmo`, `.cmx`, etc.), and platform-dependent parameters. It is generated from `configure.ac` [configure:1-59](), [configure.ac:1-213]().

- **Makefiles:** Organize compilation targets and dependencies across source directories. The main `Makefile` includes lower-level makefiles (`Makefile.common`, `stdlib/Makefile`, etc.). Targets cover compiler, runtime, libraries, and tools.

- **Testing infrastructure:** The `ocamltest` tool automates test execution with support for timeouts and promotion of results [testsuite/Makefile:16-140]().

Sources: [configure:1-59](), [configure.ac:1-213](), [Makefile:1-32](), [testsuite/Makefile:1-122]()

## Repository Organization

The OCaml repository follows a modular directory layout reflecting the major system components:

| Directory       | Purpose                                             |
|-----------------|-----------------------------------------------------|
| `utils/`        | General utility modules used by the compiler        |
| `parsing/`      | Lexer, parser, and AST data structures              |
| `typing/`       | Type checker and module system implementation        |
| `lambda/`       | Lambda intermediate representation and transforms    |
| `bytecomp/`     | Bytecode compiler backend                            |
| `asmcomp/`      | Native code compiler backend                         |
| `runtime/`      | Runtime system implementation in C                  |
| `stdlib/`       | Standard library implementation                      |
| `otherlibs/`    | External libraries such as `unix`, `threads`, `dynlink` |
| `tools/`        | Compiler utilities like `ocamldep`                   |
| `toplevel/`     | Interactive toplevel (REPL) implementation            |
| `boot/`         | Precompiled bootstrap binaries                       |

```mermaid
flowchart LR
    utils["utils/"]
    parsing["parsing/"]
    typing["typing/"]
    lambda["lambda/"]
    bytecomp["bytecomp/"]
    asmcomp["asmcomp/"]
    runtime["runtime/"]
    stdlib["stdlib/"]
    otherlibs["otherlibs/"]
    tools["tools/"]
    toplevel["toplevel/"]
    boot["boot/"]

    utils --> parsing
    parsing --> typing
    typing --> lambda
    lambda --> bytecomp
    lambda --> asmcomp
    asmcomp --> runtime
    bytecomp --> runtime

    stdlib --> runtime
    otherlibs --> runtime
    tools --> compiler[Compiler (collective)]
    toplevel --> tools

    boot --> compiler
```

This modular layout facilitates maintainability and enables focused development on individual compiler and runtime subsystems.

Sources: [Makefile:37-41](), [Makefile:63-185](), [stdlib/Makefile:16-24]()

---

This overview captures the fundamental structure and build process of the OCaml system repository. For detailed descriptions of each component and subsystem, please refer to other wiki pages listed in the repository documentation index.

---

