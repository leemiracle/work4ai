# Page: Overview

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

# Page: Compiler Architecture

# Compiler Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asmcomp/CSEgen.ml](asmcomp/CSEgen.ml)
- [asmcomp/cmm.ml](asmcomp/cmm.ml)
- [asmcomp/cmm.mli](asmcomp/cmm.mli)
- [asmcomp/cmmgen.ml](asmcomp/cmmgen.ml)
- [asmcomp/linearize.ml](asmcomp/linearize.ml)
- [asmcomp/linearize.mli](asmcomp/linearize.mli)
- [asmcomp/mach.ml](asmcomp/mach.ml)
- [asmcomp/mach.mli](asmcomp/mach.mli)
- [asmcomp/printcmm.ml](asmcomp/printcmm.ml)
- [asmcomp/printlinear.ml](asmcomp/printlinear.ml)
- [asmcomp/printmach.ml](asmcomp/printmach.ml)
- [asmcomp/selectgen.ml](asmcomp/selectgen.ml)
- [boot/menhir/parser.ml](boot/menhir/parser.ml)
- [lambda/lambda.ml](lambda/lambda.ml)
- [lambda/lambda.mli](lambda/lambda.mli)
- [lambda/matching.ml](lambda/matching.ml)
- [lambda/printlambda.ml](lambda/printlambda.ml)
- [lambda/simplif.ml](lambda/simplif.ml)
- [lambda/tmc.ml](lambda/tmc.ml)
- [lambda/translclass.ml](lambda/translclass.ml)
- [lambda/translcore.ml](lambda/translcore.ml)
- [lambda/translprim.ml](lambda/translprim.ml)
- [lambda/value_rec_compiler.ml](lambda/value_rec_compiler.ml)
- [middle_end/clambda_primitives.ml](middle_end/clambda_primitives.ml)
- [middle_end/clambda_primitives.mli](middle_end/clambda_primitives.mli)
- [middle_end/closure/closure.ml](middle_end/closure/closure.ml)
- [middle_end/convert_primitives.ml](middle_end/convert_primitives.ml)
- [middle_end/flambda/closure_conversion.ml](middle_end/flambda/closure_conversion.ml)
- [middle_end/internal_variable_names.ml](middle_end/internal_variable_names.ml)
- [middle_end/printclambda_primitives.ml](middle_end/printclambda_primitives.ml)
- [parsing/ast_helper.ml](parsing/ast_helper.ml)
- [parsing/ast_helper.mli](parsing/ast_helper.mli)
- [parsing/ast_mapper.ml](parsing/ast_mapper.ml)
- [parsing/ast_mapper.mli](parsing/ast_mapper.mli)
- [parsing/parser.mly](parsing/parser.mly)
- [parsing/parsetree.mli](parsing/parsetree.mli)
- [parsing/pprintast.ml](parsing/pprintast.ml)
- [parsing/pprintast.mli](parsing/pprintast.mli)
- [parsing/printast.ml](parsing/printast.ml)
- [typing/btype.ml](typing/btype.ml)
- [typing/btype.mli](typing/btype.mli)
- [typing/ctype.ml](typing/ctype.ml)
- [typing/ctype.mli](typing/ctype.mli)
- [typing/env.ml](typing/env.ml)
- [typing/env.mli](typing/env.mli)
- [typing/envaux.ml](typing/envaux.ml)
- [typing/mtype.ml](typing/mtype.ml)
- [typing/mtype.mli](typing/mtype.mli)
- [typing/parmatch.ml](typing/parmatch.ml)
- [typing/parmatch.mli](typing/parmatch.mli)
- [typing/patterns.ml](typing/patterns.ml)
- [typing/patterns.mli](typing/patterns.mli)
- [typing/printtyp.ml](typing/printtyp.ml)
- [typing/printtyp.mli](typing/printtyp.mli)
- [typing/printtyped.ml](typing/printtyped.ml)
- [typing/subst.ml](typing/subst.ml)
- [typing/subst.mli](typing/subst.mli)
- [typing/tast_iterator.ml](typing/tast_iterator.ml)
- [typing/tast_iterator.mli](typing/tast_iterator.mli)
- [typing/tast_mapper.ml](typing/tast_mapper.ml)
- [typing/typeclass.ml](typing/typeclass.ml)
- [typing/typecore.ml](typing/typecore.ml)
- [typing/typecore.mli](typing/typecore.mli)
- [typing/typedecl.ml](typing/typedecl.ml)
- [typing/typedecl.mli](typing/typedecl.mli)
- [typing/typedtree.ml](typing/typedtree.ml)
- [typing/typedtree.mli](typing/typedtree.mli)
- [typing/typemod.ml](typing/typemod.ml)
- [typing/typemod.mli](typing/typemod.mli)
- [typing/types.ml](typing/types.ml)
- [typing/types.mli](typing/types.mli)
- [typing/typetexp.ml](typing/typetexp.ml)
- [typing/typetexp.mli](typing/typetexp.mli)
- [typing/untypeast.ml](typing/untypeast.ml)

</details>



This page provides a high-level overview of the OCaml compiler's architecture, detailing the main components and phases of the compilation process. It describes how the compiler transforms OCaml source code into bytecode or native executables, and introduces the intermediate representations and data structures involved.

## Compilation Pipeline Overview

The OCaml compiler is organized as a multi-stage pipeline, progressively translating OCaml source code through several intermediate forms to produce executable code. The pipeline contains a frontend for parsing and type checking, a middle-end that optimizes the code via the Lambda intermediate representation, and a backend that generates either bytecode or native code.

```mermaid
flowchart TB
    subgraph "Frontend"
        Parser["Parser<br><code>parsing/parser.mly</code>"]
        ParseTree["Parse Tree<br><code>parsing/parsetree.mli</code>"]
        TypeChecker["Type Checker<br><code>typing/typecore.ml</code>,<br><code>typing/ctype.ml</code>"]
        TypedTree["Typed Tree<br><code>typing/typedtree.mli</code>"]
        LambdaGen["Lambda Generation<br><code>lambda/translcore.ml</code>"]

        Parser --> ParseTree
        ParseTree --> TypeChecker
        TypeChecker --> TypedTree
        TypedTree --> LambdaGen
    end

    subgraph "Middle-End"
        LambdaGen --> LambdaIR["Lambda IR<br><code>lambda/lambda.ml</code>"]
        PatternMatch["Pattern Matching Compilation<br><code>lambda/matching.ml</code>"]
        Simplify["Simplification<br><code>lambda/simplif.ml</code>"]

        LambdaIR --> PatternMatch
        PatternMatch --> Simplify
        LambdaIR --> Simplify
    end

    subgraph "Bytecode Backend"
        Simplify --> Bytegen["Bytecode Generation<br><code>bytecomp/bytegen.ml</code>"]
        Bytecode["Bytecode<br><code>bytecomp/instruct.ml</code>"]
        Bytelink["Bytecode Linker<br><code>bytecomp/bytelink.ml</code>"]

        Bytegen --> Bytecode
        Bytecode --> Bytelink
    end

    subgraph "Native Backend"
        Simplify --> CmmGen["Cmm Generation<br><code>asmcomp/cmmgen.ml</code>"]
        CmmIR["Cmm IR<br><code>asmcomp/cmm.ml</code>"]
        Select["Instruction Selection<br><code>asmcomp/selectgen.ml</code>"]
        Linearize["Linearization<br><code>asmcomp/linearize.ml</code>"]
        Emit["Assembly Emission"]
        Asmlink["Native Linker<br><code>asmcomp/asmlink.ml</code>"]

        CmmGen --> CmmIR
        CmmIR --> Select
        Select --> Linearize
        Linearize --> Emit
        Emit --> Asmlink
    end

    Bytelink --> BytecodeExec["Bytecode Executable"]
    Asmlink --> NativeExec["Native Executable"]
```

This diagram identifies key code entities by file and module for each compilation stage, bridging conceptual phases with concrete code artifacts.

Sources: [typing/typecore.ml:16-29](), [parsing/parser.mly:16-35](), [lambda/matching.ml:16-88](), [asmcomp/cmmgen.ml:16-45]().

---

## Frontend: Parsing and Typing

The frontend processes OCaml source code into a typed abstract syntax tree (AST), providing the foundation for subsequent code transformations.

### Parsing

Source code is first processed by a lexer (based on `ocamllex`) producing tokens, which are then fed into the parser implemented using `Menhir` grammar files (`parsing/parser.mly`). The parser constructs the initial untyped abstract syntax tree defined in the `Parsetree` module. The parser manages OCaml syntax constructs with precise location tracking and annotated nodes to aid in error reporting and tooling.

### Type Checking

Once an untyped AST is produced, the typechecker verifies type correctness, infers missing types, and produces a Typedtree representation. The typechecking is divided into two main parts:

- **Core Language Typing:** Managed in `typing/typecore.ml` and supporting files (like `typing/ctype.ml`), this layer performs type inference and checks over expressions, patterns, and types in the core language.

- **Module System Typing:** Handled in `typing/typemod.ml` and related modules, it typechecks OCaml's module system, including functor application, signature matching, and abstraction.

Supporting data structures such as the environment (`Env.t`) maintain mappings from identifiers to their associated types and declarations.

For detailed information, see [Frontend: Parsing and Typing](#2.1).

Sources: [typing/typecore.ml:16-70](), [typing/ctype.ml:16-87](), [typing/typemod.ml:49-100](), [typing/env.ml:146-162](), [parsing/parser.mly:16-187]().

---

## Middle-End: Lambda Representation

The middle-end transforms the typed AST into the Lambda intermediate representation (IR), a low-level tree-based language designed for optimization and code generation.

### Lambda IR and Transformations

The Lambda IR (defined in `lambda/lambda.ml`) simplifies OCaml language constructs into forms closer to machine operations, facilitating optimizations and compiler backend portability. This stage applies transformations including:

- **Pattern Matching Compilation:** Using algorithms implemented in `lambda/matching.ml`, complex pattern matches are compiled into efficient decision trees and control flow structures based on the Lefessant-Maranget approach.

- **Tail Modulo Cons (TMC) Optimization:** Implemented in `lambda/tmc.ml`, this transformation optimizes tail-recursive functions that produce cons cells, improving runtime efficiency.

- **Other Simplifications:** Additional middle-end transformations strip unnecessary constructs and prepare the code for backend consumption (in `lambda/simplif.ml`).

These transformations operate sequentially on the Lambda IR, improving both performance and code size before backend compilation.

```mermaid
flowchart LR
    typedtree["Typedtree<br><code>typing/typedtree.ml</code>"] --> translcore["Lambda Generation<br><code>lambda/translcore.ml</code>"]
    translcore --> lambdaIR["Lambda IR<br><code>lambda/lambda.ml</code>"]
    lambdaIR --> patternMatching["Pattern Matching<br><code>lambda/matching.ml</code>"]
    patternMatching --> simplif["Simplification<br><code>lambda/simplif.ml</code>"]
    lambdaIR --> simplif
```

For details, see [Middle-End: Lambda Representation](#2.2).

Sources: [lambda/matching.ml:16-88](), [lambda/lambda.ml:1-40]().

---

## Backend: Code Generation

The backend compiles the optimized Lambda IR into executable code, either bytecode for the OCaml runtime or native code for specific target architectures.

### Bytecode Backend

- **Bytecode Generation:** The backend translates Lambda IR into OCaml bytecode instructions. This bytecode is executed by the `ocamlrun` virtual machine. The primary translation is implemented in `bytecomp/bytegen.ml`.

- **Bytecode Linking:** Bytecode objects are linked using the linker in `bytecomp/bytelink.ml` to produce a single executable bytecode file.

This backend prioritizes portability and fast compilation times.

### Native Backend

- **Cmm Generation:** The Lambda IR is compiled to C--, an intermediate low-level machine-like language represented as `Cmm`, handled by `asmcomp/cmmgen.ml`. This transformation performs explicit memory and control flow management.

- **Instruction Selection and Optimization:** The `asmcomp/selectgen.ml` module selects target architecture instructions from the Cmm IR and performs machine-specific optimizations.

- **Linearization and Emission:** The compiler linearizes (in `asmcomp/linearize.ml`) and then emits assembly source (or object files) for the target platform.

- **Native Linking:** The native linker (`asmcomp/asmlink.ml`) combines object files and resolves symbols to produce the final native executable.

```mermaid
flowchart TD
    lambdaIR["Lambda IR"] --> cmmGen["Cmm Generation<br><code>asmcomp/cmmgen.ml</code>"]
    cmmGen --> cmmIR["Cmm IR<br><code>asmcomp/cmm.ml</code>"]
    cmmIR --> select["Instruction Selection<br><code>asmcomp/selectgen.ml</code>"]
    select --> linearize["Linearization<br><code>asmcomp/linearize.ml</code>"]
    linearize --> emit["Assembly Emission<br>(Various asmcomp emit modules)"]
    emit --> asmlink["Native Linker<br><code>asmcomp/asmlink.ml</code>"]
```

For full details, see [Backend: Code Generation](#2.3).

Sources: [asmcomp/cmmgen.ml:16-68](), [asmcomp/cmm.ml:1-40](), [asmcomp/selectgen.ml:1-50]().

---

## Compiler Internals: The Environment and Key Data Structures

An essential concept used throughout typing and other phases is the **environment** (`Env.t`). It encapsulates the context in which identifiers—values, types, modules, classes, etc.—are bound during typechecking.

| Component          | Code Entity        | File Reference          |
|--------------------|--------------------|-------------------------|
| Value Bindings     | `Env_value`         | [typing/env.ml:148-148]() |
| Type Definitions   | `Env_type`          | [typing/env.ml:149-149]() |
| Module Bindings    | `Env_module`        | [typing/env.ml:151-151]() |
| Open Statements    | `Env_open`          | [typing/env.ml:155-155]() |

The environment supports typechecking complexity by tracking scopes, recursive bindings, and supporting operations for inclusion and module signature checking. It is a functional layered data structure enabling efficient access and updates during compilation.

Sources: [typing/env.ml:146-162](), [typing/env.ml:20-105]().

---

This page has described the general flow of compilation in the OCaml compiler, connecting natural language conceptual stages to their realization in source code modules and key functions. It serves as an entry point for deeper exploration of each compilation phase.

See the child pages for comprehensive technical details:

- [Frontend: Parsing and Typing](#2.1)
- [Middle-End: Lambda Representation](#2.2)
- [Backend: Code Generation](#2.3)

---

# Page: Frontend: Parsing and Typing

# Frontend: Parsing and Typing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [boot/menhir/parser.ml](boot/menhir/parser.ml)
- [lambda/translattribute.ml](lambda/translattribute.ml)
- [parsing/ast_helper.ml](parsing/ast_helper.ml)
- [parsing/ast_helper.mli](parsing/ast_helper.mli)
- [parsing/ast_iterator.ml](parsing/ast_iterator.ml)
- [parsing/ast_mapper.ml](parsing/ast_mapper.ml)
- [parsing/ast_mapper.mli](parsing/ast_mapper.mli)
- [parsing/builtin_attributes.ml](parsing/builtin_attributes.ml)
- [parsing/builtin_attributes.mli](parsing/builtin_attributes.mli)
- [parsing/depend.ml](parsing/depend.ml)
- [parsing/lexer.mli](parsing/lexer.mli)
- [parsing/lexer.mll](parsing/lexer.mll)
- [parsing/longident.ml](parsing/longident.ml)
- [parsing/longident.mli](parsing/longident.mli)
- [parsing/parse.ml](parsing/parse.ml)
- [parsing/parse.mli](parsing/parse.mli)
- [parsing/parser.mly](parsing/parser.mly)
- [parsing/parsetree.mli](parsing/parsetree.mli)
- [parsing/pprintast.ml](parsing/pprintast.ml)
- [parsing/pprintast.mli](parsing/pprintast.mli)
- [parsing/printast.ml](parsing/printast.ml)
- [parsing/syntaxerr.ml](parsing/syntaxerr.ml)
- [parsing/syntaxerr.mli](parsing/syntaxerr.mli)
- [testsuite/tests/warnings/marshall_for_w53.ml](testsuite/tests/warnings/marshall_for_w53.ml)
- [testsuite/tests/warnings/w53.compilers.reference](testsuite/tests/warnings/w53.compilers.reference)
- [testsuite/tests/warnings/w53.ml](testsuite/tests/warnings/w53.ml)
- [testsuite/tests/warnings/w53_marshalled.ml](testsuite/tests/warnings/w53_marshalled.ml)
- [typing/printtyped.ml](typing/printtyped.ml)
- [typing/tast_iterator.ml](typing/tast_iterator.ml)
- [typing/tast_iterator.mli](typing/tast_iterator.mli)
- [typing/tast_mapper.ml](typing/tast_mapper.ml)
- [typing/typedtree.ml](typing/typedtree.ml)
- [typing/typedtree.mli](typing/typedtree.mli)
- [typing/untypeast.ml](typing/untypeast.ml)

</details>



This document describes the frontend of the OCaml compiler, covering the parsing and typing phases. These phases transform OCaml source code first into an untyped abstract syntax tree (**Parsetree**) and then into a typed abstract syntax tree (**Typedtree**). For information about middle-end transformations and subsequent compilation phases, see [Middle-End: Lambda Representation](#2.2). For detailed explanations of type representation, type inference, and environment handling, see the dedicated [Type System](#2.1.1) page.

---

## Overview of the Frontend Pipeline

The OCaml compiler frontend operates in two main phases:

1. **Parsing**: Transforms OCaml source files into an untyped AST called the **Parsetree**. This phase includes lexical analysis (tokenizing source text) and syntactic analysis (building the parse tree).

2. **Typing**: Checks the Parsetree for type correctness and enriches it with type information, resulting in the **Typedtree**.

These phases set the foundation for later intermediate representations and code generation.

### Frontend Data Flow Diagram

```mermaid
graph LR
    src["OCaml Source Code"]
    lex["Lexer (parsing/lexer.mll)"]
    parser["Parser (parsing/parser.mly)"]
    parsetree["Parsetree (parsing/parsetree.mli)"]
    typechecker["Typechecker (typecore.ml, typemod.ml)"]
    typedtree["Typedtree (typing/typedtree.mli)"]
    middleend["Middle-end (Lambda IR)"]

    src -->|Token Stream| lex
    lex -->|Tokens| parser
    parser -->|Parsetree AST| parsetree
    parsetree -->|Typed AST| typechecker
    typechecker --> typedtree
    typedtree --> middleend
```

Sources: [parsing/parser.mly:16-62](), [parsing/parsetree.mli:16-20](), [typing/typedtree.mli:16-22]()

---

## Parsing Phase

The parsing phase’s goal is to convert textual source code into a structured, untyped abstract syntax tree (**Parsetree**).

### Lexer: Lexical Analysis

The lexer is defined in `parsing/lexer.mll`. Its responsibilities include:

- Recognizing keywords, symbols, identifiers, literals, and comments.
- Using a keyword table to differentiate identifiers from keywords based on OCaml language versions.
- Handling escapes and normalization in string literals.
- Producing a stream of tokens consumed by the parser.

**Key components:**

- `all_keywords` list defines the recognized keywords and their versions [parsing/lexer.mll:45-111]().
- String buffering mechanisms maintain literal contents during lexing.
- Exception and error definitions handle illegal characters and incomplete constructs.

### Parser: Syntax Analysis

The syntax parser is specified via Menhir in `parsing/parser.mly`. It takes tokens from the lexer and produces OCaml’s **Parsetree** representing the source code structure.

**Key points:**

- The parser follows an LALR(1) grammar specification, generating an untyped AST.
- Parser constructs are built using helpers from `parsing/ast_helper.ml` to set node locations and attributes.
- The main output AST types are defined in `parsing/parsetree.mli`.

### Parsetree: Untyped Abstract Syntax Tree

The Parsetree represents the source structure but without type annotations. It has several important components:

| Component          | Description                                       | Location in Code           |
|--------------------|-------------------------------------------------|---------------------------|
| Structure          | List of structure items in `.ml` files           | [parsing/parsetree.mli:810-814]()  |
| Signature          | List of signature items in `.mli` files           | [parsing/parsetree.mli:687-691]()  |
| Expressions        | Syntax nodes like `Pexp_apply`, `Pexp_let`, etc. | [parsing/parsetree.mli:428-543]()  |
| Patterns           | Used in bindings and `match` cases                 | [parsing/parsetree.mli:235-300]()  |
| Core Types         | Type expressions before inference                  | [parsing/parsetree.mli:84-210]()   |
| Attributes & Extensions | Metadata and language extension points           | [parsing/parsetree.mli:53-71]()     |

### Interaction of Lexer, Parser, and Parsetree

```mermaid
graph TD
    subgraph Lexer
        Keywords["all_keywords (lexer.mll)"]
        Buffer["string_buffer (lexer.mll)"]
        Lexer["Lexer rules (lexer.mll)"]
    end
    subgraph Parsing
        Parser["OCaml Parser (parser.mly)"]
        AstHelper["Ast_helper (ast_helper.ml)"]
        ParsetreeNodes["Parsetree Nodes (parsetree.mli)"]
    end
    subgraph Tools
        AstMapper["Ast_mapper (ast_mapper.ml)"]
    end

    Keywords -->|Tokens| Lexer
    Lexer --> Parser
    Parser -->|Calls constructors| AstHelper
    AstHelper --> ParsetreeNodes
    ParsetreeNodes --> AstMapper
```

**Ast Mapper:**  
`parsing/ast_mapper.ml` provides a generic mapping interface for the Parsetree, facilitating transformations like PPX preprocessing [parsing/ast_mapper.ml:32-88]().

Sources: [parsing/lexer.mll:45-111](), [parsing/parser.mly:25-62](), [parsing/parsetree.mli:16-210](), [parsing/ast_mapper.ml:30-88]()

---

## AST Transformations

Between parsing and typing, OCaml allows applying source-level AST transformations:

- **Ast_mapper**: Provides a customizable traversal and transformation framework for the Parsetree, used in PPX rewriters [parsing/ast_mapper.ml]().

- **Ast_iterator**: Like Ast_mapper but for read-only traversals.

- **Pprintast**: Converts Parsetree back to legal OCaml source code for pretty-printing or debugging [parsing/pprintast.ml]().

These tools enable extensible syntax features without changing the core compiler.

---

## Typing Phase

The typing phase enriches the Parsetree with inferred or checked type information, producing the **Typedtree** which is strongly typed and resolves module paths and variable identities.

### Typedtree: Typed Abstract Syntax Tree

The `Typedtree` uses the same overall structure but augments it with:

- Types of expressions and patterns (`Types.type_expr`).
- Resolved identifiers as `Path.t` values for variables, constructors, and modules.
- Environments `[Env.t]` capturing context during typing.
- Additional info about polymorphism, constraints, and GADTs.

For example, expressions (`expression`) include:

- `exp_type` field to hold the expression's inferred type.
- `exp_desc` variants such as `Texp_ident` carrying resolved paths and value descriptions.

Patterns (`pattern`) carry their type and extra metadata including type constraints.

### Typing Process Modules

- **Typecore**: Handles typing of expressions and patterns.

- **Typemod**: Manages typing of module expressions and module-level constructs.

- **Typedecl**: Handles type declarations.

- **Untypeast**: A utility that converts a `Typedtree` back to the `Parsetree` if needed, useful for tooling and pretty-printing [typing/untypeast.ml]().

### Mapping Parsetree to Typedtree Entities

```mermaid
graph TD
    subgraph "Parsetree AST"
        PExp["Parsetree.expression"]
        PId["Longident.t"]
    end

    subgraph "Typedtree AST"
        TExp["Typedtree.expression"]
        TPath["Path.t (resolved identifiers)"]
        TType["Types.type_expr (inferred types)"]
    end

    PExp -- "type_exp in typecore.ml" --> TExp
    PId -- "Env.lookup_value" --> TPath
    TExp -- "contains" --> TPath
    TExp -- "contains" --> TType
```

Sources: [typing/typedtree.mli:90-170](), [typing/untypeast.ml:20-122]()

### Typechecking Details

Typing involves:

- Name resolution and environment management.

- Type inference and unification ensuring expressions conform to expected types.

- Handling advanced features like GADTs, polymorphism, and modules.

For a thorough discussion on the type system internals including inference, unification, and GADT support, see the [Type System](#2.1.1) child page.

---

## Printing and Debugging Utilities

The compiler includes facilities to visualize ASTs at different compilation stages:

- **Printast**: Prints the Parsetree in a readable format [parsing/printast.ml]().

- **Printtyped**: Prints the Typedtree including types and resolved paths [typing/printtyped.ml]().

These tools assist compiler developers and tool authors in debugging and analysis.

---

# Summary

This Frontend section outlines how OCaml source code is transformed into a typed internal representation:

- The **lexer** (`parsing/lexer.mll`) tokenizes input code.

- The **Menhir-based parser** (`parsing/parser.mly`) builds the untyped **Parsetree**.

- Generic mappers (`parsing/ast_mapper.ml`) allow AST transformations (e.g. PPX).

- The **typechecker** transforms the Parsetree into a typed **Typedtree** (`typing/typedtree.mli`), enriching nodes with type information and path resolution.

Together, these components form the initial and essential phases of OCaml compilation, enabling sound typing and semantic analysis.

---

For deep dives into the OCaml type system internals and typing algorithms, refer to the child page: [Type System](#2.1.1).

---

Sources:  
[parsing/parser.mly:16-62](), [parsing/parsetree.mli:16-210](), [parsing/lexer.mll:45-111](), [parsing/ast_mapper.ml:30-88](), [typing/typedtree.mli:90-170](), [typing/untypeast.ml:20-122](), [parsing/pprintast.ml](), [parsing/printast.ml](), [typing/printtyped.ml]()

---

# Page: Type System

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [testsuite/tests/formats-transition/ignored_scan_counters.ml](testsuite/tests/formats-transition/ignored_scan_counters.ml)
- [testsuite/tests/printing-types/disambiguation.ml](testsuite/tests/printing-types/disambiguation.ml)
- [testsuite/tests/typing-extensions/cast.ml](testsuite/tests/typing-extensions/cast.ml)
- [testsuite/tests/typing-extensions/disambiguation.ml](testsuite/tests/typing-extensions/disambiguation.ml)
- [testsuite/tests/typing-extensions/extensions.ml](testsuite/tests/typing-extensions/extensions.ml)
- [testsuite/tests/typing-extensions/open_types.ml](testsuite/tests/typing-extensions/open_types.ml)
- [testsuite/tests/typing-fstclassmod/errors.ml](testsuite/tests/typing-fstclassmod/errors.ml)
- [testsuite/tests/typing-fstclassmod/nondep_instance.ml](testsuite/tests/typing-fstclassmod/nondep_instance.ml)
- [testsuite/tests/typing-fstclassmod/scope_escape.ml](testsuite/tests/typing-fstclassmod/scope_escape.ml)
- [testsuite/tests/typing-gadts/return_type.ml](testsuite/tests/typing-gadts/return_type.ml)
- [testsuite/tests/typing-immediate/immediate.ml](testsuite/tests/typing-immediate/immediate.ml)
- [testsuite/tests/typing-misc/pr14603.ml](testsuite/tests/typing-misc/pr14603.ml)
- [testsuite/tests/typing-misc/pr7937.ml](testsuite/tests/typing-misc/pr7937.ml)
- [testsuite/tests/typing-misc/records.ml](testsuite/tests/typing-misc/records.ml)
- [testsuite/tests/typing-misc/variant.ml](testsuite/tests/typing-misc/variant.ml)
- [testsuite/tests/typing-missing-cmi-3/middle.ml](testsuite/tests/typing-missing-cmi-3/middle.ml)
- [testsuite/tests/typing-missing-cmi-3/original.ml](testsuite/tests/typing-missing-cmi-3/original.ml)
- [testsuite/tests/typing-missing-cmi-3/user.ml](testsuite/tests/typing-missing-cmi-3/user.ml)
- [testsuite/tests/typing-modular-explicits/general.ml](testsuite/tests/typing-modular-explicits/general.ml)
- [testsuite/tests/typing-modular-explicits/typedefs.ml](testsuite/tests/typing-modular-explicits/typedefs.ml)
- [testsuite/tests/typing-modules/Test.ml](testsuite/tests/typing-modules/Test.ml)
- [testsuite/tests/typing-modules/applicative_functor_type.ml](testsuite/tests/typing-modules/applicative_functor_type.ml)
- [testsuite/tests/typing-modules/extension_constructors_errors_test.ml](testsuite/tests/typing-modules/extension_constructors_errors_test.ml)
- [testsuite/tests/typing-modules/firstclass.ml](testsuite/tests/typing-modules/firstclass.ml)
- [testsuite/tests/typing-modules/functors.ml](testsuite/tests/typing-modules/functors.ml)
- [testsuite/tests/typing-modules/pr6394.ml](testsuite/tests/typing-modules/pr6394.ml)
- [testsuite/tests/typing-modules/records_errors_test.ml](testsuite/tests/typing-modules/records_errors_test.ml)
- [testsuite/tests/typing-modules/variants_errors_test.ml](testsuite/tests/typing-modules/variants_errors_test.ml)
- [testsuite/tests/typing-objects-bugs/pr4018_bad.compilers.reference](testsuite/tests/typing-objects-bugs/pr4018_bad.compilers.reference)
- [testsuite/tests/typing-private/private.compilers.principal.reference](testsuite/tests/typing-private/private.compilers.principal.reference)
- [testsuite/tests/typing-private/private.compilers.reference](testsuite/tests/typing-private/private.compilers.reference)
- [testsuite/tests/typing-short-paths/cycles.ml](testsuite/tests/typing-short-paths/cycles.ml)
- [testsuite/tests/typing-short-paths/errors.ml](testsuite/tests/typing-short-paths/errors.ml)
- [testsuite/tests/typing-warnings/records.ml](testsuite/tests/typing-warnings/records.ml)
- [typing/btype.ml](typing/btype.ml)
- [typing/btype.mli](typing/btype.mli)
- [typing/ctype.ml](typing/ctype.ml)
- [typing/ctype.mli](typing/ctype.mli)
- [typing/datarepr.ml](typing/datarepr.ml)
- [typing/datarepr.mli](typing/datarepr.mli)
- [typing/env.ml](typing/env.ml)
- [typing/env.mli](typing/env.mli)
- [typing/envaux.ml](typing/envaux.ml)
- [typing/errortrace.ml](typing/errortrace.ml)
- [typing/errortrace.mli](typing/errortrace.mli)
- [typing/errortrace_report.ml](typing/errortrace_report.ml)
- [typing/gprinttyp.ml](typing/gprinttyp.ml)
- [typing/ident.ml](typing/ident.ml)
- [typing/ident.mli](typing/ident.mli)
- [typing/includecore.ml](typing/includecore.ml)
- [typing/includecore.mli](typing/includecore.mli)
- [typing/includemod.ml](typing/includemod.ml)
- [typing/includemod.mli](typing/includemod.mli)
- [typing/includemod_errorprinter.ml](typing/includemod_errorprinter.ml)
- [typing/mtype.ml](typing/mtype.ml)
- [typing/mtype.mli](typing/mtype.mli)
- [typing/oprint.ml](typing/oprint.ml)
- [typing/out_type.ml](typing/out_type.ml)
- [typing/out_type.mli](typing/out_type.mli)
- [typing/outcometree.mli](typing/outcometree.mli)
- [typing/path.ml](typing/path.ml)
- [typing/path.mli](typing/path.mli)
- [typing/predef.ml](typing/predef.ml)
- [typing/predef.mli](typing/predef.mli)
- [typing/printtyp.ml](typing/printtyp.ml)
- [typing/printtyp.mli](typing/printtyp.mli)
- [typing/rawprinttyp.ml](typing/rawprinttyp.ml)
- [typing/subst.ml](typing/subst.ml)
- [typing/subst.mli](typing/subst.mli)
- [typing/typeclass.ml](typing/typeclass.ml)
- [typing/typecore.ml](typing/typecore.ml)
- [typing/typecore.mli](typing/typecore.mli)
- [typing/typedecl.ml](typing/typedecl.ml)
- [typing/typedecl.mli](typing/typedecl.mli)
- [typing/typedecl_immediacy.ml](typing/typedecl_immediacy.ml)
- [typing/typedecl_immediacy.mli](typing/typedecl_immediacy.mli)
- [typing/typedecl_properties.ml](typing/typedecl_properties.ml)
- [typing/typedecl_properties.mli](typing/typedecl_properties.mli)
- [typing/typedecl_unboxed.ml](typing/typedecl_unboxed.ml)
- [typing/typedecl_unboxed.mli](typing/typedecl_unboxed.mli)
- [typing/typedecl_variance.mli](typing/typedecl_variance.mli)
- [typing/typemod.ml](typing/typemod.ml)
- [typing/typemod.mli](typing/typemod.mli)
- [typing/typeopt.ml](typing/typeopt.ml)
- [typing/typeopt.mli](typing/typeopt.mli)
- [typing/types.ml](typing/types.ml)
- [typing/types.mli](typing/types.mli)
- [typing/typetexp.ml](typing/typetexp.ml)
- [typing/typetexp.mli](typing/typetexp.mli)

</details>



This page describes OCaml's type system implementation in the compiler. It explains how types are represented, unified, checked, and manipulated throughout the compilation process, covering the core type system, unification, generalization, GADT support, the module system type-checker, and the environment.

## Overview

OCaml's type system is based on the Hindley-Milner framework, extended to support features like polymorphic variants, objects, and Generalized Algebraic Data Types (GADTs). It performs automatic type inference via a constraint-based algorithm that derives the most general type for expressions and patterns without explicit annotations.

The core components of the type system include:

- **Core type representations:** The internal representation of types is defined mainly in `Types` and manipulated in `Btype`.
- **Unification and checking:** Type equality, unification, and subtyping checks are implemented in `Ctype`.
- **Type inference of expressions and patterns:** Logic for typing expressions/patterns is implemented in `Typecore` and `Typetexp`.
- **Type environments:** The typing environment `Env` tracks identifiers and their types in a persistent functional structure.
- **Module system type-checker:** Handling modules, signatures, and functors is done by `Typemod` and inclusion checks by `Includemod`.

Sources: [typing/ctype.ml:16-62](), [typing/typecore.ml:16-43](), [typing/env.ml:16-32]()

---

## Type Representation

### Core Type Structure

OCaml represents types via the `type_expr` data structure, which wraps a `type_desc` variant describing the kind of the type. Each `type_expr` carries metadata such as levels and scopes that govern generalization and unification behavior.

```mermaid
classDiagram
    class type_expr {
        +type_desc desc
        +int level
        +int scope
        +int id
    }

    class type_desc {
      <<enumeration>>
      Tvar(string option)
      Tarrow(arg_label, type_expr, type_expr, commutable)
      Ttuple(type_expr list)
      Tconstr(Path.t, type_expr list, abbrev_memo ref)
      Tobject(type_expr, type_expr option ref)
      Tfield(string, field_kind, type_expr, type_expr)
      Tnil
      Tlink(type_expr)
      Tsubst(type_expr, type_expr option)
      Tvariant(row_desc)
      Tunivar(string option)
      Tpoly(type_expr, type_expr list)
      Tpackage(package)
    }

    type_expr *-- type_desc
```

- `Tvar` represents a type variable such as `'a`.
- `Tarrow` represents function types with argument labels.
- `Tconstr` is a type constructor applied to parameters (e.g., `int`, `'a list`).
- `Tlink` is used internally during unification to link type variables to their representatives.
- `Tpoly` represents polymorphic types with explicit quantification.
- Various other constructors support objects, polymorphic variants, packages, and extensible rows.

This structure supports sharing via mutable indirections (`Tlink`) and tracking of abstraction levels.

Sources: [typing/types.ml:21-52](), [typing/types.mli:16-37]()

### Type Levels and Generalization

A crucial concept in OCaml's type system is the *level* associated with each type node, which controls *generalization*—deciding when types can become polymorphic or must remain monomorphic:

- **current_level:** The depth level during typing, incremented when entering scopes.
- **nongen_level:** Marks the minimal level for non-generalizable types (e.g., those affected by the value restriction).
- **generic_level:** The maximum level, indicating fully generalizable, universally quantified types.

Levels decrease when going deeper. Variables and types with level equal to `generic_level` are fully polymorphic and can be instantiated freely.

The compiler raises and lowers these levels during typing to control whether free variables can be generalized or locked at a monomorphic level.

Sources: [typing/ctype.ml:42-62](), [typing/ctype.ml:187-195]()

---

## Type Unification and Checking

### Unification Algorithm

The unification algorithm is the core operation of type inference, combining two types by finding a substitution that makes them structurally equal. It is implemented primarily in `ctype.ml`.

Key points:

- Unification tries to prove *equality* between type expressions.
- If either side is a type variable (`Tvar`), the algorithm links it to the other, performing an occurs check to avoid infinite types.
- For constructed types `Tconstr`, it checks path equality and unifies parameters.
- For functions `Tarrow`, tuple `Ttuple`, objects, variants, etc., unification is done recursively on their components.
- On mismatch, unification raises exceptions with rich traces to report detailed error messages.

```mermaid
flowchart TD
    unify["ctype.ml: unify env ty1 ty2"] --> check_eq{"Are ty1 and ty2 equal?"}
    check_eq -->|"Yes"| success["Return successfully"]
    check_eq -->|"No"| is_var{"Is one a Tvar (type variable)?"}
    is_var -->|"Yes"| update_level["update_level(ty1, ty2)"]
    update_level --> occur_check{"Perform occurs check"}
    occur_check --> link["Link Tvar to counterpart (via Tlink)"]
    is_var -->|"No"| match_desc{"Match type_desc constructors"}
    match_desc -->|"Tarrow"| unify_args["Recursively unify argument labels and types"]
    match_desc -->|"Tconstr"| unify_params["Check Paths and unify parameters recursively"]
    match_desc -->|"Mismatch"| raise_unify["Raise Unify exception with trace"]
```

Unification also respects type levels for generalization and happens with exception handling to build detailed error traces.

Sources: [typing/ctype.ml:80-106](), [typing/ctype.ml:800-1100]()

### Type Environments (`Env`)

The typing environment `Env.t` holds all information about visible declarations: types, values, modules, classes, extensions, and so on.

- Functional persistent data structure enabling undo and reuse.
- Provides lookup functions by paths (`Path.t`) or long identifiers (`Longident.t`).
- Tracks imported modules and opened signatures.
- Manages shadowing, freshness of identifiers, and marks usage for warnings/errors.

Important functions include:

- `Env.lookup_value`: Finds a value description for a given identifier.
- `Env.find_type`: Finds type declarations by path.
- `Env.add_type`: Inserts new type declarations, supporting polymorphism and visibility.
- `Env.open_signature`: Extends the environment by opening a module signature.
- Environment interaction involves normalization of paths and expansion of manifest types.

```mermaid
graph TD
    Env["Env.t"]
    Env --> Lookup["lookup_value / find_type / find_module"]
    Env --> Add["add_type / add_value"]
    Env --> OpenSig["open_signature"]
```

Sources: [typing/env.ml:146-178](), [typing/env.mli:85-95]()

---

## Module System Type-Checker

The module system enforces typing rules on modules, module types, functors, and signatures.

- The main module typing driver is `Typemod`.
- Inclusion and subtyping checks between signatures are done by `Includemod`.
- `Includecore` assists with core inclusion checks of individual signature components like values, types, and extensions.

### Signature Inclusion

`Includemod.signatures` checks whether one signature is included in (is a subtype of) another. This includes:

- Matching signature items by identifiers.
- Checking value descriptions with variance and subtyping via `Includecore.value_descriptions`.
- Checking type declarations for compatibility, including manifest types and variance.
- Recursive checks of submodules and functor parameters.

```mermaid
flowchart LR
    incl[Includemod.signatures]
    incl --> match["Match signature items"]
    match --> val_check[Includecore.value_descriptions]
    match --> ty_check[Includecore.type_declarations]
    val_check --> unify_test[Ctype.moregen (check implementation generality)]
    ty_check --> variant_check[Check variance and manifest compatibility]
```

The module system uses the environment to resolve paths, normalize types, and enforce aliasing and sharing constraints.

Sources: [typing/includemod.ml:22-41](), [typing/typemod.ml:100-115]()

---

## Type Inference Process

### Typetexp and Typecore

- **Typetexp** converts syntactic type expressions (`Parsetree.core_type`) into internal types (`Types.type_expr`), handling scoping of type variables and genericity via `TyVarEnv`.
- **Typecore** performs the main typing of expressions, patterns, and top-level bindings.
- Typing is expressed by functions such as `type_expression` and `type_binding` which take an environment and return typed trees (`Typedtree`).

```mermaid
sequenceDiagram
    participant P as Parsetree
    participant TC as Typecore.ml
    participant TE as Typetexp.ml
    participant CT as Ctype.ml
    participant T as Typedtree

    P->>TC: type_expression(env, expr)
    TC->>TE: transl_type(env, core_type)
    TE-->>TC: type_expr
    TC->>CT: unify(env, inferred_ty, expected_ty)
    CT-->>TC: success / exception
    TC->>T: Build typed expression node (Texp_apply, Texp_function, ...)
```

This sequence shows the flow from source code parsing to internal typed tree construction.

Sources: [typing/typecore.ml:115-132](), [typing/typetexp.ml:18-51]()

### GADT Support

Generalized Algebraic Data Types enrich OCaml's type system by allowing constructors to refine the return types of sum types with local existential constraints.

- When a GADT constructor pattern is matched, `Typecore` extracts existential variables and related type equations.
- The environment tracks these local constraints (using `Env.has_local_constraints`) to prevent unsound type generalization.
- The unification system (`Ctype`) respects these constraints during checking.
- OCaml emits warnings and errors if GADT constraints are violated or if unification fails with existential variables.

```mermaid
flowchart TD
    GADTConstructor["Matching a GADT constructor"]
    GADTConstructor --> ExtractExistentials["Typecore: extract existential vars and equations"]
    ExtractExistentials --> EnvAddConstraints["Add constraints to Env"]
    EnvAddConstraints --> Unify["Unification in Ctype aware of GADT constraints"]
    Unify --> Success["Typing success or detailed error"]
```

GADT support is tightly coupled with existentials and the environment constraint management to ensure sound typing.

Sources: [typing/typecore.ml:79-82](), [typing/ctype.ml:162-174]()

---

## Error Handling and Printing

OCaml's type system produces detailed error messages enriched with context:

- The `type_forcing_context` variant explains why a type was expected, e.g., condition of an `if`, body of a `while`.
- Unification errors produce traces (`Errortrace`) showing the steps leading to the mismatch.
- `Printtyp` converts internal types and module types back to readable forms with alpha-renaming and namespace disambiguation.
- Error messages specifically mention inconsistent labels, wrong arities, and unsound usages enabled by precise tracking in `typecore` and `ctype`.

```mermaid
classDiagram
    class type_forcing_context {
      <<enumeration>>
      If_conditional
      If_no_else_branch
      While_loop_conditional
      While_loop_body
      For_loop_start_index
      For_loop_stop_index
      For_loop_body
      Assert_condition
      Sequence_left_hand_side
      When_guard
    }

    class Errortrace {
      +unification_trace
      +contextual_errors
    }

    class Printtyp {
      +type_expr: type_expr -> string
      +module_type: module_type -> string
      +value_desc: value_description -> string
    }
```

This machinery provides highly informative and user-friendly diagnostics.

Sources: [typing/typecore.ml:32-43](), [typing/printtyp.ml:32-54](), [typing/ctype.ml:66-78]()

---

# Summary Mermaid Diagrams Bridging Natural Language to Code Entities

### OCaml Type System Core Components and Code Modules

```mermaid
graph LR
    Types["Types module (type_expr, type_desc)"]
    Btype["Btype (basic type constructors, substitution)"]
    Ctype["Ctype (type unification, subtyping)"]
    Typecore["Typecore (expression and pattern typing)"]
    Typetexp["Typetexp (translates Parsetree types to Types)"]
    Env["Env (typing environment)"]
    Typemod["Typemod (module system typing)"]
    Includemod["Includemod (signature inclusion checks)"]

    Types --> Btype
    Btype --> Ctype
    Ctype --> Typecore
    Typetexp --> Typecore
    Env --> Typecore
    Env --> Typemod
    Typemod --> Includemod
```

This diagram shows dependencies and flow among key code modules for the type system.

---

### Expression Typing Flow from Syntax to Typedtree

```mermaid
sequenceDiagram
    participant Parsetree
    participant Typetexp as Typetexp.ml
    participant Typecore as Typecore.ml
    participant Ctype as Ctype.ml
    participant Typedtree

    Parsetree->>Typetexp: Convert core_type -> type_expr
    Typetexp-->>Typecore: type_expr
    Typecore->>Ctype: unify(inferred_type, expected_type)
    Ctype-->>Typecore: unification result or error
    Typecore->>Typedtree: Build typed expression node
```

This sequence captures the main data flow of type inference.

---

# References by Source Files

- `typing/ctype.ml` — type unification, core operations, exception tracing.
- `typing/typecore.ml` — inference on core expressions and patterns, error contexts.
- `typing/env.ml` — environment management, lookup, and usage tracking.
- `typing/typemod.ml` — module typing and environment extension.
- `typing/includemod.ml` — module signature inclusion and subtyping checks.
- `typing/typetexp.ml` — translating parsed type expressions to internal representations.
- `typing/printtyp.ml` — printing and pretty-printing types and signatures.
- `typing/typecore.mli` and `.ml` — interface and implementation of core typechecking.
- `typing/ctype.mli` and `.ml` — interface and implementation of core type operations.

---

This page provided a technical deep dive into OCaml's type system implementation, revealing the components, their interactions, and the key code entities driving type representation, checking, generalization, GADT handling, module typing, and error handling.

---

# Page: Middle-End: Lambda Representation

# Middle-End: Lambda Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lambda/debuginfo.ml](lambda/debuginfo.ml)
- [lambda/debuginfo.mli](lambda/debuginfo.mli)
- [lambda/lambda.ml](lambda/lambda.ml)
- [lambda/lambda.mli](lambda/lambda.mli)
- [lambda/matching.ml](lambda/matching.ml)
- [lambda/printlambda.ml](lambda/printlambda.ml)
- [lambda/simplif.ml](lambda/simplif.ml)
- [lambda/tmc.ml](lambda/tmc.ml)
- [lambda/translclass.ml](lambda/translclass.ml)
- [lambda/translcore.ml](lambda/translcore.ml)
- [lambda/translmod.ml](lambda/translmod.ml)
- [lambda/translprim.ml](lambda/translprim.ml)
- [lambda/value_rec_compiler.ml](lambda/value_rec_compiler.ml)
- [middle_end/clambda_primitives.ml](middle_end/clambda_primitives.ml)
- [middle_end/clambda_primitives.mli](middle_end/clambda_primitives.mli)
- [middle_end/closure/closure.ml](middle_end/closure/closure.ml)
- [middle_end/convert_primitives.ml](middle_end/convert_primitives.ml)
- [middle_end/flambda/closure_conversion.ml](middle_end/flambda/closure_conversion.ml)
- [middle_end/internal_variable_names.ml](middle_end/internal_variable_names.ml)
- [middle_end/printclambda_primitives.ml](middle_end/printclambda_primitives.ml)
- [testsuite/tests/asmgen/invariants.cmm](testsuite/tests/asmgen/invariants.cmm)
- [testsuite/tools/codegen_main.ml](testsuite/tools/codegen_main.ml)
- [testsuite/tools/lexcmm.mli](testsuite/tools/lexcmm.mli)
- [testsuite/tools/lexcmm.mll](testsuite/tools/lexcmm.mll)
- [testsuite/tools/parsecmm.mly](testsuite/tools/parsecmm.mly)
- [testsuite/tools/parsecmmaux.ml](testsuite/tools/parsecmmaux.ml)
- [testsuite/tools/parsecmmaux.mli](testsuite/tools/parsecmmaux.mli)
- [typing/parmatch.ml](typing/parmatch.ml)
- [typing/parmatch.mli](typing/parmatch.mli)
- [typing/patterns.ml](typing/patterns.ml)
- [typing/patterns.mli](typing/patterns.mli)

</details>



The Lambda representation is the primary intermediate representation (IR) of the OCaml compiler's middle-end. It serves as a bridge between the typed abstract syntax tree (AST) generated by the frontend and the backend code generators for bytecode and native code. This page provides a high-level overview of the Lambda IR, its role in the compilation pipeline, and the key transformations applied to it, including pattern matching compilation, Tail-Modulo-Cons (TMC) optimization, and the Flambda optimization pipeline.

For the frontend producing the typed AST, see [Frontend: Parsing and Typing](#2.1).

For the backends consuming Lambda code, see [Backend: Code Generation](#2.3).

---

## Lambda in the Compilation Pipeline

Lambda lies at the heart of the compilation pipeline, serving as the pivot between high-level typed code and lower-level backend code generation. The typed AST from the frontend is translated into Lambda expressions by the `Translmod` and `Translcore` modules. 

Pattern matching expressions are compiled into Lambda code using the `matching.ml` algorithms, after which simplification passes like `simplif.ml` apply optimizations. The Lambda code can then be optimized further through the Flambda pipeline or translated via closure conversion for backend generation.

```mermaid
flowchart TB
    subgraph "Frontend Space"
        TypedTree["Typedtree.structure"]
        TypedTree -->|transl_struct_item| LambdaGen["Translmod / Translcore"]
    end
    
    subgraph "Middle-End Space"
        LambdaGen -->|produces| LambdaIR["Lambda.lambda"]
        LambdaIR -->|compile_match| PatternMatching["Pattern Matching Compilation"]
        PatternMatching -->|simplify_lambda| Simplification["Simplification Pass"]
    end
    
    subgraph "Optimization Space"
        Simplification -->|if Flambda enabled| Flambda["Flambda Pipeline"]
        Simplification -->|else| Closure["Closure Conversion"]
    end

    subgraph "Backend Space"
        Flambda -->|Cmmgen| Cmm["Cmm.phrase"]
        Closure -->|Cmmgen| Cmm
    end
```

This pipeline highlights how the Lambda IR modules interact with the rest of the compiler phases.

**Sources:** [lambda/matching.ml:16-87](), [lambda/translcore.ml:16-50](), [lambda/simplif.ml:16-20](), [lambda/translmod.ml:16-40](), [middle_end/closure/closure.ml:16-25]()

---

## Lambda IR Structure

Lambda is a functional intermediate language designed to represent OCaml programs after type checking. It boasts a rich set of constructs supporting variables, constants, functions, let-bindings, conditionals, pattern matchings, exceptions, loops, assignments, method calls, and debug events.

### Key Lambda Constructs and Types

```mermaid
classDiagram
    class lambda {
        +Lvar(Ident.t)
        +Lmutvar(Ident.t)
        +Lconst(structured_constant)
        +Lapply(apply)
        +Lfunction(function_declaration)
        +Llet(str_flag, value_kind, Ident.t, lambda, lambda)
        +Lletrec(binding list, lambda)
        +Lprim(primitive, lambda list, location)
        +Lswitch(lambda, switch, location)
        +Lstringswitch(lambda, (string * lambda) list, lambda option, location)
        +Lstaticraise(int, lambda list)
        +Lstaticcatch(lambda, (int * (Ident.t * value_kind) list), lambda)
        +Ltrywith(lambda, Ident.t, lambda, location)
        +Lifthenelse(lambda, lambda, lambda)
        +Lsequence(lambda, lambda)
        +Lwhile(lambda, lambda)
        +Lfor(Ident.t, lambda, lambda, direction_flag, lambda)
        +Lassign(Ident.t, lambda)
        +Lsend(meth_kind, lambda, lambda, lambda list, location)
        +Levent(lambda, event)
        +Lifused(Ident.t, lambda)
    }
    
    class primitive {
        +Pbytes_to_string
        +Pbytes_of_string
        +Pignore
        +Pgetglobal(Ident.t)
        +Psetglobal(Ident.t)
        +Pmakeblock(int, mutable_flag, block_shape)
        +Pfield(int, immediate_or_pointer, mutable_flag)
        +Psetfield(int, immediate_or_pointer, initialization_or_assignment)
        +... (many others)
    }
    
    class function_declaration {
        +params: (Ident.t * value_kind) list
        +body: lambda
        +attr: function_attribute
        +loc: location
    }
    
    primitive <-- lambda: "used by Lprim"
    function_declaration <-- lambda: "used by Lfunction"
```

- **lambda:** The principal type modelling expressions in this IR.  
- **primitive:** Low-level operations, ranging from arithmetic, mutable field accesses, exceptions, to special runtime operations.  
- **function_declaration:** Encapsulates function definitions with parameter lists, body expressions, attributes, and source location info.  
- **value_kind:** Provides typing information about values (general, float, int, boxed integer, etc.).

The Lambda IR captures crucial semantic information from the typed AST while simplifying constructs for easier optimization and code generation.

**Sources:** [lambda/lambda.ml:191-301](), [lambda/lambda.mli:20-169]()

---

## Pattern Matching Compilation

Pattern matching is essential in OCaml's expressivity. The `lambda/matching.ml` module handles the translation of pattern matches into Lambda expressions implementing efficient decision trees.

### Overview of the Compilation Algorithm

The pattern matching compiler is inspired primarily by the Lefessant-Maranget "Optimizing Pattern-Matching" algorithm (ICFP 2001). The main phases are:

1. **Precompilation:**  
   The initial pattern matrix is split along its first column using `split_and_precompile`, producing simpler pattern matchings with either a unified head or disjoint heads amongst patterns.  
2. **Division:**  
   Each precompiled pattern matrix is further divided using `divide`, grouping rows starting with the same pattern head and removing that head from each row. This creates a list of "cells", each associating a discriminating pattern head with a submatrix.  
3. **Recursive Compilation:**  
   Each cell's submatrix is compiled recursively with `compile_match` or `compile_list`.  
4. **Combination:**  
   The compiled cells are merged back using conditional control flow constructs (switches or if-then-elses) with functions like `combine_constant` and `combine_construct`.  
5. **Chaining of Matches:**  
   Finally, the compiled pattern matchings are chained with exception handlers representing jumps to the next potential match alternatives using `comp_match_handlers`.

The compiled Lambda code implements optimized, linear decision trees, minimizing redundant tests and branches.

```mermaid
flowchart TD
  subgraph Pattern_Matching_Compilation
      A["split_and_precompile (Precompilation)"]
      B["divide (Division by pattern heads)"]
      C["compile_match / compile_list (Recursion)"]
      D["combine_constant / combine_construct ... (Combining)"]
      E["comp_match_handlers (Chaining)"]

      A --> B --> C --> D --> E
  end
```

This process ensures pattern matches with complex nested patterns, or or-patterns, are compiled into efficient executable trees in Lambda form.

**Sources:** [lambda/matching.ml:16-87](), [typing/parmatch.ml:16-40]()

---

## Simplification

After pattern matching compilation, the Lambda code undergoes several simplifications and optimizations defined primarily in `simplif.ml`.

### Key Simplifications

- **Elimination of Useless Alias Bindings:**  
  `Llet(Alias)` bindings not contributing to the computation are removed.
- **Transformation of References:**  
  Let-bound references that behave as mutable variables are replaced by `Lmutvar` constructs.
- **Exit Simplification:**  
  Counts uses of exception exits (`Lstaticraise`) to remove unused handlers or inline those used only once for better control flow simplification.

These simplifications streamline the Lambda code, reducing overhead and preparing it for efficient backend translation.

**Sources:** [lambda/simplif.ml:16-101](), [lambda/simplif.ml:109-155]()

---

## Tail Modulo Cons (TMC) Optimization

An important optimization implemented on Lambda is **Tail Modulo Cons**, transforming tail-recursive functions returning constructors so they run in constant stack space, a notable benefit for functions like list builders or tree traversals.

### TMC Essentials in Lambda

- The transformation represents function results as *destinations* consisting of:
  - A block variable (`var`)
  - An offset within this block where the recursive result should be placed  
- A mutable placeholder value is introduced in the constructor's block to be filled on recursive calls.  
- The optimized code uses the destination argument to write the constructed result directly, enabling tail calls in recursive patterns.

```mermaid
flowchart LR
    Constr["Constr.t"] -->|apply| LambdaExpr["lambda expression"]
    Constr -->|with_placeholder| Placeholder["TMC Placeholder destination"]
    Placeholder -->|assign_to_dst| Assignment["Assignment in Lambda"]
```

This allows the compiler to produce stack-friendly code for recursive functions producing linked data structures.

**Sources:** [lambda/tmc.ml:18-110](), [lambda/tmc.ml:120-174]()

---

## Flambda Optimization Pipeline

While Lambda is the main IR, for the native code backend, **Flambda** provides a more advanced middle-end optimization pipeline, focusing on aggressive inlining, unboxing, and closure conversion.

- Flambda operates on a distinct IR converted from Lambda.
- It performs analyses and transformations that better optimize the program's runtime behavior.
- After Flambda's optimization, backend code generation proceeds.

For an in-depth description of Flambda, see the child page: [Flambda Optimization Pipeline](#2.2.1).

**Sources:** [middle_end/flambda/closure_conversion.ml:1-9]()

---

## Debugging and Visualization

To aid debugging and understanding, the Lambda IR can be pretty-printed using the utilities in `printlambda.ml`.

- Pretty printers for constants, primitives, and Lambda expressions provide readable text outputs.
- These outputs are highly useful during compiler development and intermediate diagnostics.

**Sources:** [lambda/printlambda.ml:16-200]()

---

## Summary

The Lambda intermediate representation is central to the OCaml compiler's middle-end. It forms a crucial bridge between the rich typed AST produced by the frontend and the backend code generators producing machine code or bytecode.

Key points about Lambda:

- Represents OCaml programs as expressions with explicit control flow, data structure manipulation, and runtime operations.
- Pattern matching compilation transforms high-level matches into efficient Lambda decision trees.
- Simplification phases remove redundant bindings and streamline control flow.
- Tail Modulo Cons optimization enables stack-efficient recursive functions that construct data.
- Flambda provides an alternative, advanced optimization pipeline that consumes Lambda code.
- The representation is supported by rich debugging and printing tools.

This page has provided a high-level overview of Lambda's role, key data structures, and main transformations. For detailed behavior and implementation, follow the links to child and related pages.

---

# Additional Mermaid Diagram: Mapping System Names to Code Entities

```mermaid
flowchart TD
    TypedAST["Typedtree (Typedtree module)"]
    Translmod["Translmod.transl_module"]
    Translcore["Translcore.transl_exp"]
    Matching["matching.ml: compile_match"]
    Simplif["simplif.ml: simplify_lambda"]
    TMC["tmc.ml: TMC transformations"]
    Flambda["Flambda Pipeline (middle_end/flambda)"]
    Closure["middle_end/closure/closure.ml: Closure conversion"]
    BackendCmm["Cmm generation (backend)"]

    TypedAST --> Translmod --> Translcore --> LambdaIR["Lambda IR"]
    LambdaIR --> Matching --> Simplif
    Simplif -->|Opt: Flambda enabled| Flambda --> BackendCmm
    Simplif -->|Else| Closure --> BackendCmm
```

This diagram bridges the natural language compiler phases to concrete code entities for quick reference.

---

# References

Complete citation of files referenced:

- [lambda/matching.ml:16-87]()
- [typing/parmatch.ml:16-40]()
- [lambda/translcore.ml:16-50]()
- [lambda/translmod.ml:16-40]()
- [lambda/simplif.ml:16-101]()
- [lambda/tmc.ml:18-174]()
- [middle_end/flambda/closure_conversion.ml:1-9]()
- [middle_end/closure/closure.ml:16-25]()
- [lambda/lambda.ml:191-301]()
- [lambda/lambda.mli:20-169]()
- [lambda/printlambda.ml:16-200]()

---

For detailed exploration of the Flambda optimization pipeline, see [Flambda Optimization Pipeline](#2.2.1).

---

# Page: Flambda Optimization Pipeline

# Flambda Optimization Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asmcomp/afl_instrument.ml](asmcomp/afl_instrument.ml)
- [asmcomp/cmm_helpers.ml](asmcomp/cmm_helpers.ml)
- [asmcomp/cmm_helpers.mli](asmcomp/cmm_helpers.mli)
- [asmcomp/strmatch.ml](asmcomp/strmatch.ml)
- [asmcomp/strmatch.mli](asmcomp/strmatch.mli)
- [file_formats/cmo_format.mli](file_formats/cmo_format.mli)
- [file_formats/cmx_format.mli](file_formats/cmx_format.mli)
- [file_formats/cmxs_format.mli](file_formats/cmxs_format.mli)
- [lambda/lambda.ml](lambda/lambda.ml)
- [lambda/lambda.mli](lambda/lambda.mli)
- [lambda/matching.ml](lambda/matching.ml)
- [lambda/printlambda.ml](lambda/printlambda.ml)
- [lambda/simplif.ml](lambda/simplif.ml)
- [lambda/tmc.ml](lambda/tmc.ml)
- [lambda/translclass.ml](lambda/translclass.ml)
- [lambda/translcore.ml](lambda/translcore.ml)
- [lambda/translprim.ml](lambda/translprim.ml)
- [lambda/value_rec_compiler.ml](lambda/value_rec_compiler.ml)
- [middle_end/clambda_primitives.ml](middle_end/clambda_primitives.ml)
- [middle_end/clambda_primitives.mli](middle_end/clambda_primitives.mli)
- [middle_end/closure/closure.ml](middle_end/closure/closure.ml)
- [middle_end/compilenv.ml](middle_end/compilenv.ml)
- [middle_end/compilenv.mli](middle_end/compilenv.mli)
- [middle_end/convert_primitives.ml](middle_end/convert_primitives.ml)
- [middle_end/flambda/closure_conversion.ml](middle_end/flambda/closure_conversion.ml)
- [middle_end/internal_variable_names.ml](middle_end/internal_variable_names.ml)
- [middle_end/printclambda_primitives.ml](middle_end/printclambda_primitives.ml)
- [runtime/caml/gc_stats.h](runtime/caml/gc_stats.h)
- [runtime/caml/globroots.h](runtime/caml/globroots.h)
- [runtime/dynlink_nat.c](runtime/dynlink_nat.c)
- [runtime/gc_stats.c](runtime/gc_stats.c)
- [runtime/globroots.c](runtime/globroots.c)
- [typing/parmatch.ml](typing/parmatch.ml)
- [typing/parmatch.mli](typing/parmatch.mli)
- [typing/patterns.ml](typing/patterns.ml)
- [typing/patterns.mli](typing/patterns.mli)

</details>



The Flambda middle-end is a sophisticated optimization framework within the OCaml compiler that operates on the Flambda intermediate representation (IR). It performs aggressive optimizations such as inlining, unboxing, closure conversion, and specialized analyses to produce efficient native code. The aim is to make costs of functional abstractions explicit and to enable cross-module optimizations and code transformations that are difficult in the base Lambda IR.

---

## Pipeline Overview

The Flambda optimization pipeline replaces the traditional `simplif.ml` and `closure.ml` phases when the `-flambda` flag is enabled in the native-code compiler (`ocamlopt`). It transforms the program from the Lambda IR to Clambda IR via Flambda:

1. **Lambda to Flambda conversion**: The unoptimized Lambda AST is converted to the Flambda IR.
2. **Optimization passes on Flambda IR**:
   - Inlining of functions and specialization based on argument values.
   - Unboxing of floating-point and integer values, avoiding unnecessary heap allocation.
   - Constant propagation and folding.
   - Dead code elimination.
3. **Closure conversion**: Functions are transformed into closures with explicit captured environments.
4. **Flambda to Clambda lowering**: The optimized Flambda IR is translated into Clambda IR, where closures and calls are fully explicit.
5. **Backend passes generate native code**.

### Summary diagram of the pipeline flow

```mermaid
graph TD
    subgraph Frontend
        T["Typedtree"] --> TL["translcore: Lambda IR"]
    end

    subgraph "Middle-End: Flambda Pipeline"
        TL --> FL["Flambda IR"]

        FL --> INL["Inlining & Specialization passes"]
        INL --> UNB["Unboxing & Constant Folding"]
        UNB --> CLO["Closure Conversion"]
        CLO --> CL["Clambda IR"]
    end

    subgraph Backend
        CL --> CMM["Cmm IR"]
        CMM --> ASM["Assembly"]
    end

    style FL stroke-width:3px
    style CLO stroke-width:3px
```

Sources:  
[lambda/translcore.ml:16-26](),  
[middle_end/closure/closure.ml:16-92](),  
[middle_end/flambda/closure_conversion.ml:1-20]()  

---

## Flambda Intermediate Representation

Flambda is an enriched form of the Lambda IR designed to enable fine-grained and aggressive optimizations. It distinguishes function calls, bindings, and expressions more explicitly and tracks usage and provenance information.

### Key Properties of Flambda IR

- **Explicit control over inlining**  
  Functions and calls are annotated with metadata guiding when and how inlining should happen.

- **Distinct representations for immediate values vs boxed values**  
  This allows the optimizer to remove unnecessary boxing/unboxing of floats and integers.

- **Environment tracking for closure conversion**  
  Identifies which values a closure captures and represents closure creation explicitly.

- **Annotations for transformations**  
  Flambda IR nodes carry information about which optimizations are enabled or disabled to control code evolution.

---

## Core Optimization Passes

### Inlining and Specialization

Flambda makes use of a sophisticated heuristic that:

- Measures function size and potential gain.
- Considers constant arguments at call sites for specialization.
- Prevents code explosion with thresholding strategies.

The decision logic is managed by modules like `Inlining_decision` and tracked with `Inlining_stats` during compilation.

### Unboxing and Constant Folding

OCaml's runtime typically boxes floats and large integers to uniform `value` heap objects. Flambda's unboxing pass statically determines whether values can be kept unboxed in registers or on the stack, eliminating the heap allocation and indirection costs.

- Uses the `Backend_var.With_provenance` abstraction to track where and how values originate.
- Optimizes primitives operating on floatfields (`Pfloatfield`) and set operations (`Psetfloatfield`) to avoid generating boxed intermediate values.

### Closure Conversion

Closure conversion makes the function's environment explicit by:

- Collecting free variables that need to be captured.
- Creating closure blocks containing those variables.
- Representing function calls as either direct calls to known function labels or generic apply calls requiring closure lookup.

In Flambda, closure conversion is implemented in `middle_end/closure/closure.ml`. The main transformation:

- Identifies direct calls (`Udirect_apply`).
- Converts function expressions into closure blocks (`Uclosure`).
- Represents calls that must be generic (unknown target) as `Ugeneric_apply`.

The entry point in closure conversion, e.g. `Closure_conversion.convert_entry`, processes Flambda IR to produce Clambda IR decorated with explicit closures.

Sources:  
[middle_end/closure/closure.ml:63-92](),  
[middle_end/closure/closure.ml:106-138](),  
[middle_end/flambda/closure_conversion.ml:1-20]()  

---

## Pattern Matching Compilation in the Pipeline

Although Flambda handles post-Lambda optimizations, pattern matching compilation (from Typedtree to Lambda) is performed by the `Matching` module.

- Implements Lefessant-Maranget efficient pattern matching compilation algorithm.
- Produces optimized decision trees represented as Lambda constructs such as `Lswitch` and `Lstaticcatch`.
- Decomposes pattern matrices, splits patterns by discriminating heads, and compiles nested matches recursively.

### Matching Module Workflow

```mermaid
graph LR
    subgraph Matching steps (lambda/matching.ml)
        split_and_precompile["split_and_precompile"] --> divide["divide by pattern head"]
        divide --> compile_match["compile_match (recursive)"]
        compile_match --> combine["combine_construct / combine_constant"]
        combine --> comp_match_handlers["comp_match_handlers (stitch catch blocks)"]
    end

    subgraph Data Flow
        Texp_match["Texp_match (Typedtree)"] -- Input --> split_and_precompile
        comp_match_handlers -- Output --> Lambda_match["Lambda (Lswitch, Lstaticcatch)"]
    end
```

Sources:  
[lambda/matching.ml:16-88](),  
[lambda/matching.ml:151-165]()  

### Core functions in Matching

| Function                | Description                                                    | Location                      |
|-------------------------|----------------------------------------------------------------|-------------------------------|
| `split_and_precompile`  | Splits initial pattern matching into simpler pattern matrices. | [lambda/matching.ml:30-33]()  |
| `divide`                | Groups rows by discriminating pattern head and strips columns. | [lambda/matching.ml:45-49]()  |
| `compile_match`          | Recursive compilation of pattern submatrices.                  | [lambda/matching.ml:51-55]()  |
| `comp_match_handlers`   | Chains compiled pattern matching cases with catch exceptions.  | [lambda/matching.ml:65-76]()  |

---

## Tail-Call Modulo Cons (TMC) Interaction

The Flambda pipeline integrates with the **Tail-recursion modulo cons (TMC)** optimization, which transforms non-tail recursive functions with constructor applications in tail position into truly tail-recursive forms.

### Key Concepts in TMC

- Uses a **destination-passing style (DPS)** where recursive calls write directly to a mutable placeholder in a heap block.
- `offset destination` represents the location within a heap block that will receive the tail call’s result.
- The `Tmc` module provides functions such as `assign_to_dst` to place the call result into that placeholder using the primitive `Psetfield_computed`.

This integration post-Flambda ensures optimized tail-recursion, minimizing allocations and improving runtime efficiency.

```mermaid
graph TD
    Lambda_IR --> Flambda_IR --> TMC_Optimization --> Closure_Conversion --> Clambda_IR
    TMC_Optimization -->|Destination passing style| Dest_Placeholder
    Dest_Placeholder["offset destination"] -.-> Psetfield_computed
```

Sources:  
[lambda/tmc.ml:43-59](),  
[lambda/tmc.ml:69-72]()  

---

## Flambda to Clambda Lowering and Backend Preparation

After Flambda optimizations, the IR is translated into Clambda IR:

- **Clambda** makes closure allocations explicit.
- Calls are represented either as direct (`Udirect_apply`) when the target is statically known or generic (`Ugeneric_apply`) otherwise.
- Global symbols (external functions, primitives) are accessed through `Pread_symbol`.

This lowering ensures that backend stages can safely assume explicit closures and calls, enabling efficient code generation and register allocation.

| Clambda IR Entity   | Role                                        | Defined in / Source         |
|---------------------|---------------------------------------------|----------------------------|
| `Uclosure`          | Closure creation, capturing environment vars| [middle_end/closure/closure.ml:69-69]()  |
| `Udirect_apply`     | Direct function call to a known label        | [middle_end/closure/closure.ml:67-67]()  |
| `Ugeneric_apply`    | Generic function call (closure lookup)       | [middle_end/closure/closure.ml:68-68]()  |
| `Pread_symbol`      | Accessing named global (e.g. C primitives)  | [middle_end/closure/closure.ml:58-59]()  |

Sources:  
[middle_end/closure/closure.ml:63-92]()  

---

# Summary

The Flambda optimization pipeline is a critical middle-end component in the OCaml native compiler, bridging the high-level typed AST and efficient assembly code. It comprises:

- Conversion from Lambda to an enriched Flambda IR.
- A sequence of optimization passes that inline, specialize, unbox, and optimize closures.
- Integration with tail-call optimizations like TMC.
- Lowering to Clambda IR for backend code generation.

This pipeline enables more aggressive and effective optimizations than traditional Lambda-based compilation, contributing to the performance improvements in OCaml programs compiled with the `-flambda` flag.

---

# References and Sources

- Pattern Matching Compilation: [lambda/matching.ml:16-88](), [lambda/matching.ml:151-165]()
- Lambda to Flambda and Frontend: [lambda/translcore.ml:16-26]()
- Closure Conversion and Flambda passes: [middle_end/closure/closure.ml:16-138](), [middle_end/flambda/closure_conversion.ml:1-20]()
- Tail-Call Modulo Cons (TMC) integration: [lambda/tmc.ml:43-72]()
- Clambda IR definitions: [middle_end/closure/closure.ml:63-92]()

---

# Page: Backend: Code Generation

# Backend: Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asmcomp/CSEgen.ml](asmcomp/CSEgen.ml)
- [asmcomp/amd64/CSE.ml](asmcomp/amd64/CSE.ml)
- [asmcomp/amd64/arch.ml](asmcomp/amd64/arch.ml)
- [asmcomp/amd64/arch.mli](asmcomp/amd64/arch.mli)
- [asmcomp/amd64/emit.mlp](asmcomp/amd64/emit.mlp)
- [asmcomp/amd64/proc.ml](asmcomp/amd64/proc.ml)
- [asmcomp/amd64/reload.ml](asmcomp/amd64/reload.ml)
- [asmcomp/amd64/selection.ml](asmcomp/amd64/selection.ml)
- [asmcomp/arm64/arch.ml](asmcomp/arm64/arch.ml)
- [asmcomp/arm64/arch.mli](asmcomp/arm64/arch.mli)
- [asmcomp/arm64/emit.mlp](asmcomp/arm64/emit.mlp)
- [asmcomp/arm64/proc.ml](asmcomp/arm64/proc.ml)
- [asmcomp/arm64/reload.ml](asmcomp/arm64/reload.ml)
- [asmcomp/arm64/selection.ml](asmcomp/arm64/selection.ml)
- [asmcomp/asmgen.ml](asmcomp/asmgen.ml)
- [asmcomp/asmgen.mli](asmcomp/asmgen.mli)
- [asmcomp/asmlibrarian.ml](asmcomp/asmlibrarian.ml)
- [asmcomp/asmlibrarian.mli](asmcomp/asmlibrarian.mli)
- [asmcomp/asmlink.ml](asmcomp/asmlink.ml)
- [asmcomp/asmlink.mli](asmcomp/asmlink.mli)
- [asmcomp/asmpackager.ml](asmcomp/asmpackager.ml)
- [asmcomp/asmpackager.mli](asmcomp/asmpackager.mli)
- [asmcomp/cmm.ml](asmcomp/cmm.ml)
- [asmcomp/cmm.mli](asmcomp/cmm.mli)
- [asmcomp/cmmgen.ml](asmcomp/cmmgen.ml)
- [asmcomp/coloring.mli](asmcomp/coloring.mli)
- [asmcomp/dataflow.ml](asmcomp/dataflow.ml)
- [asmcomp/dataflow.mli](asmcomp/dataflow.mli)
- [asmcomp/deadcode.ml](asmcomp/deadcode.ml)
- [asmcomp/emitaux.ml](asmcomp/emitaux.ml)
- [asmcomp/emitaux.mli](asmcomp/emitaux.mli)
- [asmcomp/linearize.ml](asmcomp/linearize.ml)
- [asmcomp/linearize.mli](asmcomp/linearize.mli)
- [asmcomp/liveness.ml](asmcomp/liveness.ml)
- [asmcomp/liveness.mli](asmcomp/liveness.mli)
- [asmcomp/mach.ml](asmcomp/mach.ml)
- [asmcomp/mach.mli](asmcomp/mach.mli)
- [asmcomp/power/arch.ml](asmcomp/power/arch.ml)
- [asmcomp/power/arch.mli](asmcomp/power/arch.mli)
- [asmcomp/power/emit.mlp](asmcomp/power/emit.mlp)
- [asmcomp/power/proc.ml](asmcomp/power/proc.ml)
- [asmcomp/power/reload.ml](asmcomp/power/reload.ml)
- [asmcomp/power/scheduling.ml](asmcomp/power/scheduling.ml)
- [asmcomp/power/selection.ml](asmcomp/power/selection.ml)
- [asmcomp/printcmm.ml](asmcomp/printcmm.ml)
- [asmcomp/printlinear.ml](asmcomp/printlinear.ml)
- [asmcomp/printmach.ml](asmcomp/printmach.ml)
- [asmcomp/proc.mli](asmcomp/proc.mli)
- [asmcomp/reload.mli](asmcomp/reload.mli)
- [asmcomp/reloadgen.ml](asmcomp/reloadgen.ml)
- [asmcomp/reloadgen.mli](asmcomp/reloadgen.mli)
- [asmcomp/riscv/arch.ml](asmcomp/riscv/arch.ml)
- [asmcomp/riscv/arch.mli](asmcomp/riscv/arch.mli)
- [asmcomp/riscv/emit.mlp](asmcomp/riscv/emit.mlp)
- [asmcomp/riscv/proc.ml](asmcomp/riscv/proc.ml)
- [asmcomp/s390x/CSE.ml](asmcomp/s390x/CSE.ml)
- [asmcomp/s390x/arch.ml](asmcomp/s390x/arch.ml)
- [asmcomp/s390x/arch.mli](asmcomp/s390x/arch.mli)
- [asmcomp/s390x/emit.mlp](asmcomp/s390x/emit.mlp)
- [asmcomp/s390x/proc.ml](asmcomp/s390x/proc.ml)
- [asmcomp/s390x/reload.ml](asmcomp/s390x/reload.ml)
- [asmcomp/s390x/scheduling.ml](asmcomp/s390x/scheduling.ml)
- [asmcomp/s390x/selection.ml](asmcomp/s390x/selection.ml)
- [asmcomp/schedgen.ml](asmcomp/schedgen.ml)
- [asmcomp/schedgen.mli](asmcomp/schedgen.mli)
- [asmcomp/selectgen.ml](asmcomp/selectgen.ml)
- [asmcomp/selectgen.mli](asmcomp/selectgen.mli)
- [asmcomp/spill.ml](asmcomp/spill.ml)
- [asmcomp/split.ml](asmcomp/split.ml)
- [asmcomp/x86_ast.mli](asmcomp/x86_ast.mli)
- [asmcomp/x86_dsl.ml](asmcomp/x86_dsl.ml)
- [asmcomp/x86_dsl.mli](asmcomp/x86_dsl.mli)
- [asmcomp/x86_gas.ml](asmcomp/x86_gas.ml)
- [asmcomp/x86_masm.ml](asmcomp/x86_masm.ml)
- [asmcomp/x86_proc.ml](asmcomp/x86_proc.ml)
- [asmcomp/x86_proc.mli](asmcomp/x86_proc.mli)
- [bytecomp/bytegen.ml](bytecomp/bytegen.ml)
- [bytecomp/bytelibrarian.ml](bytecomp/bytelibrarian.ml)
- [bytecomp/bytelibrarian.mli](bytecomp/bytelibrarian.mli)
- [bytecomp/bytelink.ml](bytecomp/bytelink.ml)
- [bytecomp/bytelink.mli](bytecomp/bytelink.mli)
- [bytecomp/bytepackager.ml](bytecomp/bytepackager.ml)
- [bytecomp/bytepackager.mli](bytecomp/bytepackager.mli)
- [bytecomp/emitcode.ml](bytecomp/emitcode.ml)
- [bytecomp/emitcode.mli](bytecomp/emitcode.mli)
- [bytecomp/instruct.ml](bytecomp/instruct.ml)
- [bytecomp/instruct.mli](bytecomp/instruct.mli)
- [bytecomp/meta.ml](bytecomp/meta.ml)
- [bytecomp/meta.mli](bytecomp/meta.mli)
- [bytecomp/printinstr.ml](bytecomp/printinstr.ml)
- [bytecomp/symtable.ml](bytecomp/symtable.ml)
- [bytecomp/symtable.mli](bytecomp/symtable.mli)
- [runtime/amd64.S](runtime/amd64.S)
- [runtime/arm64.S](runtime/arm64.S)
- [runtime/caml/asm.h](runtime/caml/asm.h)
- [runtime/power.S](runtime/power.S)
- [runtime/riscv.S](runtime/riscv.S)
- [runtime/s390x.S](runtime/s390x.S)
- [testsuite/tests/asmcomp/polling_insertion.ml](testsuite/tests/asmcomp/polling_insertion.ml)
- [tools/dumpobj.ml](tools/dumpobj.ml)
- [utils/ccomp.ml](utils/ccomp.ml)
- [utils/ccomp.mli](utils/ccomp.mli)
- [utils/diffing.ml](utils/diffing.ml)
- [utils/diffing.mli](utils/diffing.mli)
- [utils/diffing_with_keys.ml](utils/diffing_with_keys.ml)
- [utils/diffing_with_keys.mli](utils/diffing_with_keys.mli)
- [utils/local_store.mli](utils/local_store.mli)

</details>



This document explains the final phase of the OCaml compilation process where the Lambda intermediate representation is transformed into executable code. The backend handles two different code generation paths: bytecode for the OCaml virtual machine and native code for direct execution on various hardware architectures.

For information about the previous phase that produces Lambda code, see [Middle-End: Lambda Representation](2.2). For details about the runtime system that executes the generated code, see [Runtime System](3).

## Compilation Pipeline Overview

The backend is the final stage in the OCaml compiler, taking Lambda code from the middle-end and producing either bytecode or native code depending on whether `ocamlc` or `ocamlopt` is used.

```mermaid
flowchart TB
    Lambda["Lambda IR"] --> BytecodeBackend["Bytecode Backend"]
    Lambda --> NativeBackend["Native Code Backend"]
    
    subgraph "Bytecode Path"
        BytecodeBackend --> ByteGen["Lambda to Bytecode\n(bytecomp/bytegen.ml)"]
        ByteGen --> ByteEmit["Bytecode Emission\n(bytecomp/emitcode.ml)"]
        ByteEmit --> ByteObj[".cmo/.cma Files"]
        ByteObj --> ByteLink["Bytecode Linking\n(bytecomp/bytelink.ml)"]
        ByteLink --> ByteExe["Bytecode Executable"]
    end
    
    subgraph "Native Code Path"
        NativeBackend --> CmmGen["Lambda to Cmm\n(asmcomp/cmmgen.ml)"]
        CmmGen --> Selection["Instruction Selection\n(asmcomp/selectgen.ml)"]
        Selection --> Scheduling["Instruction Scheduling\n(asmcomp/schedgen.ml)"]
        Scheduling --> RegAlloc["Register Allocation\n(asmcomp/liveness.ml / asmcomp/spill.ml)"]
        RegAlloc --> LinearIR["Linear IR\n(asmcomp/linearize.ml)"]
        LinearIR --> Emit["Architecture-specific\nEmission\n(asmcomp/amd64/emit.mlp, etc.)"]
        Emit --> ObjFile[".o/.cmx/.cmxa Files"]
        ObjFile --> NativeLink["Native Linking\n(asmcomp/asmlink.ml)"]
        NativeLink --> NativeExe["Native Executable"]
    end
```

Sources: [asmcomp/cmmgen.ml:16-27](), [bytecomp/bytegen.ml:16-24](), [bytecomp/bytelink.ml:119-166](), [asmcomp/asmlink.ml:138-186]()

---

## Bytecode Generation

Bytecode generation translates Lambda expressions into a sequence of instructions for the OCaml virtual machine. This process is platform-independent, producing portable bytecode executable on any OCaml runtime.

### Lambda to Bytecode Translation

The main translation logic for converting Lambda terms to bytecode is implemented in the `bytegen.ml` module.

- **Compilation Environment:** It manages two environments:
  - `ce_stack`: for variables allocated on the local stack.
  - `ce_closure`: indicating if a variable is captured in a closure or not.
- **Label Management:** Generates unique labels to represent control flow points such as jump targets [bytecomp/bytegen.ml:26-32]().

- **Control Flow Handling:** It carefully optimizes continuation labels and branches to avoid unnecessary jumps. For example, if a continuation begins with a branch, that branch's target label is used directly [bytecomp/bytegen.ml:85-106]().

- **Tail Call Analysis:** Helper functions detect tail call positions to optimize calling conventions [bytecomp/bytegen.ml:132-138]().

- **Closure Environment:** The environment for closures is computed tracking free variables and functions, guiding allocation in closures [bytecomp/bytegen.ml:59-82]().

```mermaid
flowchart TB
    Lambda["Lambda Expression"] --> ByteGen["comp_expr\n(bytegen.ml)"]
    ByteGen --> EnvMgmt["Environment Handling\nempty_env / add_var / closure_entries"]
    ByteGen --> LabelGen["Label Generation\nnew_label / label_code"]
    ByteGen --> ControlFlow["Continuation and Tail Call\nmake_branch / is_tailcall"]
    EnvMgmt --> Bytecode["Bytecode Instructions\n(instruct.ml)"]
    LabelGen --> Bytecode
    ControlFlow --> Bytecode
    Bytecode --> EmitCode["Emit Bytecode\n(emitcode.ml)"]
    EmitCode --> ByteObj[".cmo/.cma Object Files"]
```

Sources: [bytecomp/bytegen.ml:26-48](), [bytecomp/bytegen.ml:85-115](), [bytecomp/bytegen.ml:134-138](), [bytecomp/instruct.ml:1-40]()

### Bytecode Linking

Linking bytecode files (`.cmo`) and archives (`.cma`) is handled by the module `bytelink.ml`.

- **Dependency Scanning Pass:** Reads object files and archives to determine required compilation units (modules) via their relocations, integrating linking dependencies via the `Linkdeps` module. This logic ensures only needed modules are linked in [bytecomp/bytelink.ml:99-138]().

- **Consistency Checking:** Uses cyclic redundancy checks (CRC) to ensure interface files (`.cmi`) are consistent across modules, avoiding linking mismatched versions [bytecomp/bytelink.ml:171-190]().

- **C Object and Runtime Linking:** The linker collects C objects and options embedded in archives, respecting options like `-noautolink` or `-use-runtime`. It maintains lists of C objects and dynamic libraries to link with the bytecode executable [bytecomp/bytelink.ml:56-75]().

```mermaid
flowchart TB
    CmoFiles[".cmo Files"] --> DepScan["Dependency Scanning\n(bytelink.ml)"]
    CmaArchives[".cma Files"] --> DepScan
    DepScan --> ConsistencyCheck["Interface CRC Checking\n(Consistbl)"]
    ConsistencyCheck --> LinkerOutput["Linked Bytecode Executable"]
    DepScan --> CObjectHandling["C Objects and Options"]
```

Sources: [bytecomp/bytelink.ml:56-118](), [bytecomp/bytelink.ml:171-190]()

---

## Native Code Generation

Native code compilation translates Lambda expressions into platform-specific machine code using several intermediate representations and sophisticated code processing passes.

### Lambda to Cmm Translation

The `cmmgen.ml` module converts closed Lambda terms (`Clambda`) into `Cmm`, an intermediate representation similar to C--. Key features include:

- **Unboxing Decisions:** Identifies which variables or constants should be represented unboxed (e.g., floats or integers) to optimize calling conventions and memory layout [asmcomp/cmmgen.ml:36-45]().

- **Constant Translation:** Maps OCaml structured constants (like integers, blocks, strings, closures) into appropriate Cmm data items or symbols. Complex constants like closures add associated function definitions and data entries [asmcomp/cmmgen.ml:145-183]().

- **Boxing Integers:** Handles boxing of native integer types (int32, int64, nativeint) for runtime representation [asmcomp/cmmgen.ml:186-211]().

```mermaid
flowchart TB
    Clambda["Closed Lambda"] --> CmmGen["Translation to Cmm\n(cmmgen.ml)"]
    CmmGen --> Unboxing["Unboxed Variables\n(is_unboxed_id/add_unboxed_id)"]
    CmmGen --> Constants["Constants Translation\n(transl_constant / emit_structured_constant)"]
    Unboxing --> CmmIR["Cmm Expressions and Data Items"]
    Constants --> CmmIR
```

Sources: [asmcomp/cmmgen.ml:36-45](), [asmcomp/cmmgen.ml:145-183](), [asmcomp/cmmgen.ml:186-211]()

### Instruction Selection and Register Allocation

Next, the backend transforms Cmm code into `Mach` pseudo-assembly code, performs instruction selection, register allocation, and prepares for final emission.

- The `selectgen.ml` module performs **instruction selection**:
  - Mapping Cmm expressions to machine instruction templates.
  - Assigning pseudo-registers represented by `Reg.t`.
  - Tracking variable mutability and exception handlers' register requirements [asmcomp/selectgen.ml:27-63]().

- **Type Inference:** Infer machine-level types (`Val`, `Addr`, `Float`, `Int`) for expressions, guiding instruction choice [asmcomp/selectgen.ml:67-95]().

- **Register Naming and Joining:** Assigns persistent register names for variables and merges register assignment across different control-flow branches ensuring result consistency [asmcomp/selectgen.ml:153-193]().

- **Environment Management:** Maintains mapping between variables and assigned registers, including static exception handlers [asmcomp/selectgen.ml:27-63]().

After selection, **instruction scheduling** happens in `schedgen.ml`, followed by dataflow analysis in `liveness.ml` and spilling in `spill.ml`.

```mermaid
flowchart TB
    CmmIR --> SelectGen["Instruction Selection\n(selectgen.ml)"]
    SelectGen --> InstrSeq["Pseudo-Assembly\n(Mach)"]
    InstrSeq --> Scheduling["Instruction Scheduling\n(schedgen.ml)"]
    Scheduling --> Liveness["Liveness Analysis\n(liveness.ml)"]
    Liveness --> Spill["Spilling\n(spill.ml)"]
    Spill --> LinearIR["Linearized Instructions\n(linearize.ml)"]
```

Sources: [asmcomp/selectgen.ml:27-63](), [asmcomp/selectgen.ml:67-95](), [asmcomp/selectgen.ml:153-193]()

### Architecture-specific Emission

Finally, `linearize.ml` produces a linear instruction stream, and `emit.mlp` modules emit assembly code for specific architectures.

| Architecture | Emission Module | Key Aspects |
|--------------|-----------------|-------------|
| AMD64        | `amd64/emit.mlp` | Uses the `X86_dsl` DSL for generating instructions; handles platform-specific calling conventions and debugging info like CFI directives [asmcomp/amd64/emit.mlp:40-85]() |
| ARM64        | `arm64/emit.mlp` | Manages ARM64-specific registers such as `x28` for domain state and stack frames [asmcomp/arm64/emit.mlp:32-156]() |
| PowerPC      | `power/emit.mlp` | Handles unique PowerPC stack layout and TOC (Table of Contents) entries for data [asmcomp/power/emit.mlp:139-160]() |
| S390x        | `s390x/emit.mlp` | Implements call conventions and global offset table (GOT) indirect calls to avoid PLT issues [asmcomp/s390x/emit.mlp:55-63]() |

#### Example: AMD64 Emission Highlights

- The backend maps pseudo-register indices to physical AMD64 registers `RAX`, `RBX`, `RDI`, etc., and also XMM registers for floating point data [asmcomp/amd64/emit.mlp:44-52]().

- Stack frame size computation includes slots for integer and float locals, return address, and optional frame pointer [asmcomp/amd64/emit.mlp:81-89]().

- Symbol management collects referenced and defined symbols, producing relocation tables if needed [asmcomp/amd64/emit.mlp:100-140]().

```mermaid
flowchart TB
    MachInstr["Mach Pseudo-instructions"] --> AMD64Emit["amd64/emit.mlp"]
    AMD64Emit --> Assembly["x86_64 Assembly"]
    Assembly --> ObjectFiles[".o / .cmx / .cmxa"]
```

Sources: [asmcomp/amd64/emit.mlp:40-89](), [asmcomp/arm64/emit.mlp:32-156](), [asmcomp/power/emit.mlp:139-160](), [asmcomp/s390x/emit.mlp:55-63]()

---

## Runtime and Assembly Integration

The backend-generated assembly relies on runtime assembly and C files in the `runtime/` directory implementing core runtime functions and platform-dependent ABI glue.

- **Stack Switching:** Macros defined in assembly (e.g., `SWITCH_OCAML_TO_C`, `SWITCH_C_TO_OCAML`) save the current OCaml stack pointer in the domain state, switch to the C stack, and restore on return (see `runtime/amd64.S`, `runtime/arm64.S`) [runtime/amd64.S:190-230](), [runtime/arm64.S:206-231]().

- **Domain State:** A dedicated pointer register (e.g., `%r14` on AMD64, `x28` on ARM64) references thread-local domain state used for GC, exception handling, and runtime bookkeeping [runtime/amd64.S:178-179](), [runtime/arm64.S:70]().

- **GC and Debug Info:** The emitted assembly code includes labels and frame descriptors that allow the runtime garbage collector to identify roots and stack roots to preserve during collections [asmcomp/arm64/emit.mlp:153-156]().

```mermaid
flowchart LR
    subgraph "Machine Code Space"
        AsmCode["Generated Assembly\n(from emit.mlp)"]
        RuntimeAsm["Runtime Assembly\n(amd64.S, arm64.S)"]
    end

    subgraph "Code Entity Space"
        AsmCode -- "Calls" --> caml_call_gc["caml_call_gc"]
        AsmCode -- "Accesses" --> Caml_state["Caml_state\n(Domain State)"]
        RuntimeAsm -- "Defines" --> SWITCH_OCAML_TO_C["SWITCH_OCAML_TO_C"]
    end
```

Sources: [runtime/amd64.S:178-230](), [runtime/arm64.S:70-231](), [asmcomp/arm64/emit.mlp:153-156]()

---

## Native Code Linking

The final step to create an executable from native object files is handled by `asmlink.ml`.

- It performs **consistency checks** for interfaces (`.cmi`) and implementations (`.cmx`) using CRC hashes to ensure that linked files are compatible and up-to-date [asmcomp/asmlink.ml:38-46]().

- The linker manages linking of `.cmx` objects and `.cmxa` archives, including adding C objects and compiling linking options [asmcomp/asmlink.ml:95-105]().

- It detects any missing `.cmx` files required for linking and produces appropriate error messages [asmcomp/asmlink.ml:84-86]().

```mermaid
flowchart TB
    ObjectFiles[".cmx and .o Object Files"] --> Linker["asmlink.ml Linker"]
    Linker --> Consistency["CRC Consistency Checking"]
    Consistency --> FinalExe["Native Executable"]
```

Sources: [asmcomp/asmlink.ml:38-46](), [asmcomp/asmlink.ml:84-105](), [asmcomp/asmlink.ml:160-186]()

---

This concludes the detailed explanation of the OCaml backend code generation. The backend transitions Lambda representations through Cmm and Mach intermediate forms, processes platform-specific instruction selection and register allocation, and emits the final assembly with support from runtime assembly for correct execution and integration with OCaml's runtime system. The bytecode pipeline remains straightforward and architecture neutral, while the native path is rich with optimization and low-level target-specific code generation.

# Summary Table of Key Backend Modules

| Phase                          | Description                         | Key Files / Modules             |
|------------------------------|-----------------------------------|-------------------------------|
| Lambda to Bytecode            | Translation of Lambda to bytecode instructions | `bytegen.ml`, `emitcode.ml`  |
| Bytecode Linking              | Dependency resolution and linking bytecode files | `bytelink.ml`                |
| Lambda to Cmm                 | Translate Lambda to C-- intermediate form | `cmmgen.ml`                  |
| Instruction Selection         | Select lower-level instructions and allocate registers | `selectgen.ml`               |
| Scheduling and Register Alloc | Optimize instruction order and assign registers | `schedgen.ml`, `liveness.ml`, `spill.ml` |
| Linearization and Emission   | Linearize instructions and emit assembly code | `linearize.ml`, `amd64/emit.mlp` (and others) |
| Native Linking               | Link native object files and libraries | `asmlink.ml`                 |
| Runtime Assembly              | Low-level assembly glue and runtime support | `runtime/amd64.S`, `runtime/arm64.S` |

---

By understanding these modules and their interactions, developers can follow the path from OCaml source through high-level Lambda representations down to executable machine code optimized for different hardware targets.

Sources:  
[asmcomp/cmmgen.ml:36-183](),  
[bytecomp/bytegen.ml:26-48](),  
[bytecomp/bytelink.ml:56-118,171-190](),  
[asmcomp/selectgen.ml:27-63,67-95,153-193](),  
[asmcomp/amd64/emit.mlp:40-89](),  
[asmcomp/arm64/emit.mlp:32-156](),  
[asmcomp/power/emit.mlp:139-160](),  
[asmcomp/s390x/emit.mlp:55-63](),  
[runtime/amd64.S:178-230](),  
[runtime/arm64.S:70-231](),  
[asmcomp/asmlink.ml:38-46,84-105,160-186]()

---

# Page: Runtime System

# Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bytecomp/dll.ml](bytecomp/dll.ml)
- [bytecomp/dll.mli](bytecomp/dll.mli)
- [otherlibs/systhreads/st_posix.h](otherlibs/systhreads/st_posix.h)
- [otherlibs/systhreads/st_pthreads.h](otherlibs/systhreads/st_pthreads.h)
- [otherlibs/systhreads/st_stubs.c](otherlibs/systhreads/st_stubs.c)
- [otherlibs/systhreads/st_win32.h](otherlibs/systhreads/st_win32.h)
- [otherlibs/unix/kill.c](otherlibs/unix/kill.c)
- [otherlibs/unix/signals.c](otherlibs/unix/signals.c)
- [runtime/alloc.c](runtime/alloc.c)
- [runtime/backtrace.c](runtime/backtrace.c)
- [runtime/backtrace_byt.c](runtime/backtrace_byt.c)
- [runtime/backtrace_nat.c](runtime/backtrace_nat.c)
- [runtime/callback.c](runtime/callback.c)
- [runtime/caml/backtrace.h](runtime/caml/backtrace.h)
- [runtime/caml/backtrace_prim.h](runtime/caml/backtrace_prim.h)
- [runtime/caml/compatibility.h](runtime/caml/compatibility.h)
- [runtime/caml/config.h](runtime/caml/config.h)
- [runtime/caml/domain.h](runtime/caml/domain.h)
- [runtime/caml/domain_state.h](runtime/caml/domain_state.h)
- [runtime/caml/domain_state.tbl](runtime/caml/domain_state.tbl)
- [runtime/caml/dynlink.h](runtime/caml/dynlink.h)
- [runtime/caml/fail.h](runtime/caml/fail.h)
- [runtime/caml/fiber.h](runtime/caml/fiber.h)
- [runtime/caml/finalise.h](runtime/caml/finalise.h)
- [runtime/caml/gc_ctrl.h](runtime/caml/gc_ctrl.h)
- [runtime/caml/major_gc.h](runtime/caml/major_gc.h)
- [runtime/caml/memory.h](runtime/caml/memory.h)
- [runtime/caml/minor_gc.h](runtime/caml/minor_gc.h)
- [runtime/caml/misc.h](runtime/caml/misc.h)
- [runtime/caml/mlvalues.h](runtime/caml/mlvalues.h)
- [runtime/caml/osdeps.h](runtime/caml/osdeps.h)
- [runtime/caml/platform.h](runtime/caml/platform.h)
- [runtime/caml/shared_heap.h](runtime/caml/shared_heap.h)
- [runtime/caml/signals.h](runtime/caml/signals.h)
- [runtime/caml/stack.h](runtime/caml/stack.h)
- [runtime/caml/startup_aux.h](runtime/caml/startup_aux.h)
- [runtime/domain.c](runtime/domain.c)
- [runtime/dynlink.c](runtime/dynlink.c)
- [runtime/fail_byt.c](runtime/fail_byt.c)
- [runtime/fail_nat.c](runtime/fail_nat.c)
- [runtime/fiber.c](runtime/fiber.c)
- [runtime/finalise.c](runtime/finalise.c)
- [runtime/gc_ctrl.c](runtime/gc_ctrl.c)
- [runtime/instrtrace.c](runtime/instrtrace.c)
- [runtime/interp.c](runtime/interp.c)
- [runtime/major_gc.c](runtime/major_gc.c)
- [runtime/memory.c](runtime/memory.c)
- [runtime/meta.c](runtime/meta.c)
- [runtime/minor_gc.c](runtime/minor_gc.c)
- [runtime/misc.c](runtime/misc.c)
- [runtime/obj.c](runtime/obj.c)
- [runtime/platform.c](runtime/platform.c)
- [runtime/shared_heap.c](runtime/shared_heap.c)
- [runtime/signals.c](runtime/signals.c)
- [runtime/signals_nat.c](runtime/signals_nat.c)
- [runtime/startup_aux.c](runtime/startup_aux.c)
- [runtime/startup_byt.c](runtime/startup_byt.c)
- [runtime/startup_nat.c](runtime/startup_nat.c)
- [runtime/sys.c](runtime/sys.c)
- [runtime/unix.c](runtime/unix.c)
- [runtime/win32.c](runtime/win32.c)
- [testsuite/tools/test_ld_conf.ml](testsuite/tools/test_ld_conf.ml)

</details>



This page provides a comprehensive overview of the OCaml runtime system, which serves as the foundation for executing OCaml programs. The runtime system manages memory allocation and collection, coordinates concurrency between domains and threads, handles signals, and provides mechanisms for dynamic linking. This document focuses on the internal structure and behavior of the runtime rather than its external API.

## Overview of the Runtime System

The OCaml runtime system is responsible for several crucial facets of executing OCaml programs:

1. **Memory Management** — Allocating heap values and performing garbage collection, with a generational GC design.
2. **Concurrency** — Managing multiple domains (parallel execution entities), fibers (lightweight concurrency with effects), and OS threads.
3. **Bytecode Interpreter** — A virtual machine executing compiled OCaml bytecode.
4. **Signal Handling** — Processing asynchronous signals and interrupt requests in a thread-safe manner.
5. **Dynamic Linking** — Loading compiled OCaml code or external shared libraries at runtime.

These components collaborate closely, with concurrency managed by domains sharing a global major heap, while each domain maintains its own minor heap and execution state.

```mermaid
flowchart TB
    subgraph "Runtime System Components"
        domain["Domain Management<br>(runtime/domain.c)"]
        memory["Memory Management<br>(runtime/memory.c,<br>runtime/minor_gc.c,<br>runtime/major_gc.c,<br>runtime/shared_heap.c)"]
        interp["Bytecode Interpreter<br>(runtime/interp.c)"]
        signals["Signal Handling<br>(runtime/signals.c)"]
        dynamiclink["Dynamic Linking<br>(bytecomp/dll.ml,<br>runtime/win32.c)"]
        fiber["Fibers and Effects<br>(runtime/fiber.c)"]
    end
    
    application["OCaml Application"] --> domain
    application --> memory
    application --> interp
    application --> signals
    application --> dynamiclink
    domain --> fiber
    domain --> memory
    domain --> signals
```

Sources: [runtime/domain.c:1-160](), [runtime/memory.c:1-134](), [runtime/minor_gc.c:1-163](), [runtime/major_gc.c:1-125](), [runtime/shared_heap.c:1-130](), [runtime/signals.c:1-140](), [runtime/interp.c:18-138]()

---

## Domain Architecture and Concurrency Model

Since OCaml 5, the runtime uses **domains** to support parallel execution. A domain corresponds conceptually to an OS thread running OCaml code, with its own minor heap and stack, but sharing a major heap with other domains. This enables true parallelism on multicore CPUs.

### Domain State and Lifecycle

Each domain's state is encapsulated in a `caml_domain_state` struct defined in `runtime/caml/domain_state.h` and exposed via `runtime/caml/domain.h`. Key fields include:

- `young_ptr` and `young_end`: pointers managing the domain's minor heap.
- `current_stack`: pointer to the active execution stack.
- `id` and `unique_id`: identifiers for over domain lifecycle.

Domains coordinate using a stop-the-world (STW) mechanism for synchronization points such as garbage collection phases, ensuring no mutator code runs concurrently during critical GC operations. Domains register as STW participants and poll for interrupts frequently during mutator code execution.

A backup thread mechanism supports servicing STW interrupts during blocking C calls from OCaml, by handing off responsibilities between the main OS thread and backup thread within the domain's lifecycle [runtime/domain.c:84-153]().

### Threads and Fibers

The concurrency model is layered:

- **Domains** are OS-level threads running OCaml code in parallel.
- **Lightweight Fibers** implement effect handlers and cooperative multitasking within domains, switching between stacks efficiently [runtime/fiber.c:50-93]().
- **Systhreads library** (otherlibs/systhreads/st_stubs.c) offers an OCaml-threading abstraction mapped to OS threads.

Threads are managed per domain with saved registers and stacks, and special support is included for blocking sections where the domain releases its lock to allow concurrency.

For detailed concurrency mechanisms, see the [Concurrency and Parallelism](#3.2) child page.

```mermaid
flowchart LR
    subgraph "Domain and Concurrency"
      domain_state["caml_domain_state (runtime/caml/domain_state.h)"]
      stw_mechanism["STW Mechanism<br>(runtime/domain.c)"]
      backup_thread["Backup Thread States<br>(runtime/domain.c)"]
      fibers["Fibers & Stack Cache<br>(runtime/fiber.c)"]
      systhreads["Systhreads<br>(otherlibs/systhreads/st_stubs.c)"]
      
      domain_state --> stw_mechanism
      stw_mechanism --> backup_thread
      domain_state --> fibers
      domain_state --> systhreads
    end
```

Sources: [runtime/caml/domain.h:17-156](), [runtime/domain.c:84-153](), [runtime/fiber.c:50-93](), [otherlibs/systhreads/st_stubs.c:110-147]()

---

## Memory Management

The OCaml runtime employs a **generational garbage collector** with a split heap:

- **Minor Heap**: Per-domain, short-lived objects live here. Allocation is via bump-pointer in `young_ptr` region.
- **Major Heap**: Shared among all domains, uses a concurrent mark-and-sweep collector.

New objects are first allocated in the minor heap, and when the minor heap fills, a **minor collection** copies live data ("oldifies" objects) into the major heap. The major collector runs in incremental slices, stops all mutators for phases, and performs sweeping operations.

### Components Summary

| Component         | Description                                                  | Implementation Files                        |
|-------------------|--------------------------------------------------------------|---------------------------------------------|
| Minor Garbage Collector | Per-domain copying collector on minor heap               | runtime/minor_gc.c                           |
| Major Garbage Collector | Concurrent mark-and-sweep on shared heap                  | runtime/major_gc.c                           |
| Shared Heap       | Manages shared pools and large object management              | runtime/shared_heap.c                         |
| GC Control & Stats| Interfaces for tuning and statistics reporting                | runtime/gc_ctrl.c                            |

### Allocation and Garbage Collection Workflow

```mermaid
flowchart LR
    subgraph "Memory Allocation and GC"
      alloc_small["caml_alloc_small()"]
      minor_heap["Minor Heap (domain-specific)"]
      minor_gc["Minor GC<br>(runtime/minor_gc.c)"]
      promotion["Promotion to Major Heap"]
      major_heap["Major Heap (shared)"]
      major_gc["Major GC<br>(runtime/major_gc.c)"]
      shared_heap["Shared Heap pools<br>(runtime/shared_heap.c)"]

      alloc_small --> minor_heap
      minor_heap -- "Minor heap full?" --> minor_gc
      minor_gc --> promotion
      promotion --> major_heap
      major_heap --> major_gc
      major_heap --> shared_heap
    end
```

Minor collections are triggered when the `young_ptr` passes a `young_limit` threshold. The runtime tracks minor and major GC metrics, supporting tuning parameters such as `caml_percent_free` and minor heap sizes [runtime/gc_ctrl.c:45-150](). 

For details on data structure representations, allocation strategies, and the full GC pipeline including ephemerons, weak references, and memory profiling, see the [Memory Management](#3.1) child page.

Sources: [runtime/minor_gc.c:1-163](), [runtime/major_gc.c:1-120](), [runtime/shared_heap.c:40-130](), [runtime/gc_ctrl.c:15-150]()

---

## Bytecode Interpreter

The OCaml bytecode interpreter executes compiled OCaml bytecode in a platform-independent way. It implements an abstract machine with registers:

- `pc`: program counter (points to next instruction)
- `sp`: stack pointer (grows downward)
- `accu`: accumulator holding intermediate values
- `env`: environment pointer (closure environment)

Optimizations include **threaded code** (direct branching to instruction labels) to reduce instruction dispatch overhead when supported by the compiler and architecture [runtime/interp.c:50-67](). The interpreter manages cooperative interaction with the GC by saving and restoring registers around allocation and garbage collection calls.

The interpreter loop supports signaling, trapping exceptions, and debugger hooks that integrate with the runtime's concurrency and garbage collector subsystems.

```mermaid
flowchart TB
    interpreter["Bytecode Interpreter (runtime/interp.c)"]
    registers["Abstract Machine Registers<br>(pc, sp, accu, env)"]
    threaded_code["Threaded Code Dispatch"]
    gc_interface["GC Interface<br>(Setup_for_gc, Restore_after_gc)"]
    signals["Signal and Interrupt Handling"]
    debugger["Debugger Hooks"]

    interpreter --> registers
    interpreter --> threaded_code
    interpreter --> gc_interface
    interpreter --> signals
    interpreter --> debugger
```

Sources: [runtime/interp.c:18-138]()

---

## Signal Handling and Interrupts

Signal handling ensures asynchronous signals (e.g., `SIGINT`) are safely processed in the OCaml runtime. Signals are recorded atomically in a global bit vector (`caml_pending_signals`) and processed at safe poll points.

Key features and flow:

- Signals are marked as pending by `caml_record_signal` [runtime/signals.c:112-121]().
- Pending signals are processed synchronously by `caml_process_pending_signals_res` at predefined points such as allocations or poll loops [runtime/signals.c:62-107]().
- The runtime uses the `young_limit` variable inside the domain state as an interrupt point forcing execution into the runtime system to check for signals or perform GC [runtime/caml/domain.h:44-55]().
- Blocking sections allow the runtime to safely release and re-acquire locks around C calls, ensuring signal delivery doesn't stall [runtime/signals.c:144-184]().

This design supports low-latency, safe signal processing even in the presence of multiple domains and threads.

Sources: [runtime/signals.c:41-140](), [runtime/caml/domain.h:44-76]()

---

## Dynamic Linking

The runtime provides an interface to load OCaml code dynamically at runtime, supporting both bytecode and native code:

- Bytecode dynamic linking involves loading `.cmo` files, updating symbol tables for the interpreter.
- Native dynamic linking (`.cmxs` files) uses platform-specific shared library loading (e.g., `.dll` on Windows, `.so` on Unix).
- The dynamic linking interface integrates with the runtime loader and symbol resolver.
- The interface also supports runtime events and tracing related to dynamic code loading.

For details on the dynamic linker design, interaction with the DLL interface, and the runtime event tracing system, see the [Dynamic Linking](#3.3) child page.

Sources: [runtime/win32.c:220-235](), [bytecomp/dll.ml]()

---

# Summary

The OCaml runtime system comprises several interlocking components designed for efficient, parallel, and safe execution of OCaml programs:

- Memory management balances per-domain minor heaps with a shared major heap, coordinating garbage collection between domains.
- Domains provide the concurrency primitive for parallel execution, with fibers and threads built on top.
- The bytecode interpreter supports portable execution complemented by support for native code dynamic loading.
- Signal handling integrates asynchronous event processing robustly across concurrent domains.
- The dynamic linking interface allows extensible and dynamic program composition at runtime.

For in-depth technical details, exploration of specific data structures, algorithms, and tuning options, please consult the following child pages:

- [Memory Management](#3.1)
- [Concurrency and Parallelism](#3.2)
- [Dynamic Linking](#3.3)

---

# Code Citations Summary

- `runtime/domain.c:1-160`
- `runtime/caml/domain.h:17-198`
- `runtime/minor_gc.c:1-163`
- `runtime/major_gc.c:1-120`
- `runtime/shared_heap.c:1-130`
- `runtime/memory.c:1-134`
- `runtime/gc_ctrl.c:15-150`
- `runtime/interp.c:18-138`
- `runtime/signals.c:41-140`
- `otherlibs/systhreads/st_stubs.c:110-147`
- `runtime/win32.c:220-235`
- `bytecomp/dll.ml`

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manual/src/cmds/top.etex](manual/src/cmds/top.etex)
- [manual/src/tutorials/parallelism.etex](manual/src/tutorials/parallelism.etex)
- [otherlibs/systhreads/st_posix.h](otherlibs/systhreads/st_posix.h)
- [otherlibs/systhreads/st_pthreads.h](otherlibs/systhreads/st_pthreads.h)
- [otherlibs/systhreads/st_stubs.c](otherlibs/systhreads/st_stubs.c)
- [otherlibs/systhreads/st_win32.h](otherlibs/systhreads/st_win32.h)
- [otherlibs/unix/itimer.c](otherlibs/unix/itimer.c)
- [otherlibs/unix/kill.c](otherlibs/unix/kill.c)
- [otherlibs/unix/mmap_ba.c](otherlibs/unix/mmap_ba.c)
- [otherlibs/unix/signals.c](otherlibs/unix/signals.c)
- [runtime/bigarray.c](runtime/bigarray.c)
- [runtime/caml/address_class.h](runtime/caml/address_class.h)
- [runtime/caml/bigarray.h](runtime/caml/bigarray.h)
- [runtime/caml/camlatomic.h](runtime/caml/camlatomic.h)
- [runtime/caml/codefrag.h](runtime/caml/codefrag.h)
- [runtime/caml/compatibility.h](runtime/caml/compatibility.h)
- [runtime/caml/custom.h](runtime/caml/custom.h)
- [runtime/caml/domain.h](runtime/caml/domain.h)
- [runtime/caml/domain_state.h](runtime/caml/domain_state.h)
- [runtime/caml/domain_state.tbl](runtime/caml/domain_state.tbl)
- [runtime/caml/finalise.h](runtime/caml/finalise.h)
- [runtime/caml/frame_descriptors.h](runtime/caml/frame_descriptors.h)
- [runtime/caml/gc_ctrl.h](runtime/caml/gc_ctrl.h)
- [runtime/caml/intext.h](runtime/caml/intext.h)
- [runtime/caml/lf_skiplist.h](runtime/caml/lf_skiplist.h)
- [runtime/caml/major_gc.h](runtime/caml/major_gc.h)
- [runtime/caml/memory.h](runtime/caml/memory.h)
- [runtime/caml/memprof.h](runtime/caml/memprof.h)
- [runtime/caml/minor_gc.h](runtime/caml/minor_gc.h)
- [runtime/caml/shared_heap.h](runtime/caml/shared_heap.h)
- [runtime/caml/signals.h](runtime/caml/signals.h)
- [runtime/caml/skiplist.h](runtime/caml/skiplist.h)
- [runtime/caml/sys.h](runtime/caml/sys.h)
- [runtime/caml/weak.h](runtime/caml/weak.h)
- [runtime/codefrag.c](runtime/codefrag.c)
- [runtime/compare.c](runtime/compare.c)
- [runtime/custom.c](runtime/custom.c)
- [runtime/domain.c](runtime/domain.c)
- [runtime/extern.c](runtime/extern.c)
- [runtime/finalise.c](runtime/finalise.c)
- [runtime/frame_descriptors.c](runtime/frame_descriptors.c)
- [runtime/gc_ctrl.c](runtime/gc_ctrl.c)
- [runtime/intern.c](runtime/intern.c)
- [runtime/lf_skiplist.c](runtime/lf_skiplist.c)
- [runtime/major_gc.c](runtime/major_gc.c)
- [runtime/memory.c](runtime/memory.c)
- [runtime/memprof.c](runtime/memprof.c)
- [runtime/minor_gc.c](runtime/minor_gc.c)
- [runtime/shared_heap.c](runtime/shared_heap.c)
- [runtime/signals.c](runtime/signals.c)
- [runtime/signals_nat.c](runtime/signals_nat.c)
- [runtime/skiplist.c](runtime/skiplist.c)
- [runtime/weak.c](runtime/weak.c)
- [stdlib/bigarray.ml](stdlib/bigarray.ml)
- [stdlib/bigarray.mli](stdlib/bigarray.mli)
- [stdlib/gc.ml](stdlib/gc.ml)
- [stdlib/gc.mli](stdlib/gc.mli)
- [stdlib/obj.ml](stdlib/obj.ml)
- [stdlib/obj.mli](stdlib/obj.mli)
- [stdlib/weak.ml](stdlib/weak.ml)
- [stdlib/weak.mli](stdlib/weak.mli)
- [testsuite/tests/lf_skiplist/stubs.c](testsuite/tests/lf_skiplist/stubs.c)
- [testsuite/tests/lf_skiplist/test.ml](testsuite/tests/lf_skiplist/test.ml)
- [testsuite/tests/lf_skiplist/test_parallel.ml](testsuite/tests/lf_skiplist/test_parallel.ml)
- [testsuite/tests/lib-bigarray/bigarrays.ml](testsuite/tests/lib-bigarray/bigarrays.ml)
- [testsuite/tests/lib-bigarray/bigarrays.reference](testsuite/tests/lib-bigarray/bigarrays.reference)
- [testsuite/tests/lib-bigarray/reshape_overflow.ml](testsuite/tests/lib-bigarray/reshape_overflow.ml)
- [testsuite/tests/lib-bigarray/reshape_overflow.reference](testsuite/tests/lib-bigarray/reshape_overflow.reference)
- [testsuite/tests/parsetree/source.ml](testsuite/tests/parsetree/source.ml)
- [testsuite/tests/parsetree/test.ml](testsuite/tests/parsetree/test.ml)
- [testsuite/tests/parsetree/test.reference](testsuite/tests/parsetree/test.reference)
- [testsuite/tests/regression/pr11865/mkroot.ml](testsuite/tests/regression/pr11865/mkroot.ml)
- [testsuite/tests/regression/pr11865/mkroot.reference](testsuite/tests/regression/pr11865/mkroot.reference)
- [testsuite/tests/regression/pr11865/mkroot_stubs.c](testsuite/tests/regression/pr11865/mkroot_stubs.c)
- [testsuite/tests/statmemprof/arrays_in_major.ml](testsuite/tests/statmemprof/arrays_in_major.ml)
- [testsuite/tests/statmemprof/arrays_in_major.reference](testsuite/tests/statmemprof/arrays_in_major.reference)
- [testsuite/tests/statmemprof/arrays_in_minor.ml](testsuite/tests/statmemprof/arrays_in_minor.ml)
- [testsuite/tests/statmemprof/arrays_in_minor.reference](testsuite/tests/statmemprof/arrays_in_minor.reference)
- [testsuite/tests/statmemprof/intern.ml](testsuite/tests/statmemprof/intern.ml)
- [testsuite/tests/statmemprof/intern.reference](testsuite/tests/statmemprof/intern.reference)
- [testsuite/tests/statmemprof/lists_in_minor.ml](testsuite/tests/statmemprof/lists_in_minor.ml)
- [testsuite/tests/statmemprof/lists_in_minor.reference](testsuite/tests/statmemprof/lists_in_minor.reference)

</details>



This page documents OCaml's memory management system in technical detail, covering both the multimode garbage collector and the runtime memory organization. It explains allocation strategies, object representation, weak references, ephemerons, and the mechanisms for statistical profiling of memory usage. Multicore OCaml concurrency considerations related to memory management are also detailed.

## Memory Model Overview

OCaml employs a generational garbage collection (GC) system with two primary memory regions:

- **Minor Heap:** A per-domain (thread-like domain of execution) heap for fast allocation of short-lived objects. This region uses bump-pointer allocation and frequent minor collections.
- **Major Heap:** A shared, multi-domain heap storing long-lived objects promoted from the minor heap. Managed with size-classed pools to minimize fragmentation.

The collector is incremental and concurrent across domains, coordinating phases such as marking and sweeping via stop-the-world (STW) synchronization.

### Key Runtime Memory Entities

```mermaid
graph TD
  subgraph "Memory Architecture"
    Domain_1["caml_domain_state (Domain 1)"]
    Domain_2["caml_domain_state (Domain 2)"]

    Domain_1 --> Minor1["Minor Heap (young_ptr, young_limit, etc.)"]
    Domain_2 --> Minor2["Minor Heap (young_ptr, young_limit, etc.)"]

    Minor1 -->|oldify/promotion| Shared_Heap["caml_shared_heap (Major Heap)"]
    Minor2 -->|oldify/promotion| Shared_Heap

    Shared_Heap --> Pools["Pools (fixed-size blocks by sizeclass)"]
    Shared_Heap --> Large["Large allocations (large_alloc)"]

    Domain_1 --> Stack1["Stack / local roots"]
    Domain_2 --> Stack2["Stack / local roots"]
  end
```

**Sources:**  
[runtime/domain.c:79-82]()  
[runtime/caml/domain_state.tbl:28-35]()  
[runtime/shared_heap.c:48-68]()  
[runtime/minor_gc.c:126-143]()

---

## Memory Representation

Values in OCaml are represented by tagged pointers and immediate integers:

- **Immediate values:** Integers with the lowest bit set (bit 0 = 1).
- **Block pointers:** Pointers to heap blocks with headers describing size, tag, and GC metadata.

Each heap block header encodes:

- **Tag:** Classifies the block (e.g., closure, string, array).
- **Size:** Block size in machine words (excluding header).
- **Color bits:** GC marking state: MARKED, UNMARKED, or GARBAGE.

```mermaid
graph TD
  Value["value (machine word)"]

  Value -->|Is_int(bit0=1)| Immediate["Immediate integer (Long_val)"]
  Value -->|Is_block(bit0=0)| Block["Heap block pointer (Hp_val)"]
  
  Block --> Header["header_t (Hd_val)"]
  Block --> Fields["Fields (Field(block,n))"]

  Header --> Tag["Tag_hd (e.g. Closure_tag, String_tag)"]
  Header --> Size["Wosize_hd (size in words)"]
  Header --> Color["Color_hd (GC marking color)"]
```

**Sources:**  
[runtime/caml/mlvalues.h:112-224]()  
[runtime/shared_heap.c:42-46]()  
[runtime/caml/memory.h:193-249]()

---

## Minor Heap Management

### Organization and Allocation

- Each domain maintains its own **minor heap arena**, a contiguous memory buffer.
- Allocation uses a **bump pointer** (`young_ptr`) moving towards `young_start`, bounded by `young_limit`.
- Minor heap arena boundaries: `young_start` (start), `young_ptr` (next free allocation), and `young_end`.
- User allocations proceed as pointer decrement from `young_ptr`.
- Interrupts or GC triggers are detected by comparing `young_ptr` to `young_limit` (via `caml_check_gc_interrupt`, a hot path).

### Minor Collection

- Triggered when `young_ptr` crosses `young_limit` (minor heap full or interrupt).
- If multicore, a **Stop-The-World (STW)** mutex blocks mutator domains.
- Live objects are traced from roots including:

  - Stack roots
  - `local_roots` in domain state
  - The *remembered set* of major heap references (`major_ref`)
  
- Live objects are *copied* into the major heap ("oldified").
- A **forwarding pointer** replaces the minor heap block header for tracking copied objects.
- After promotion, `young_ptr` resets to `young_end`, starting a fresh minor heap.

**Sources:**  
[runtime/caml/domain_state.tbl:17-39]()  
[runtime/caml/domain.h:44-58]()  
[runtime/minor_gc.c:126-143]()  
[runtime/minor_gc.c:505-631]()  
[runtime/domain.c:84-107]()

---

## Major Heap Management

### Structure and Object Allocation

The major heap is shared among domains and structured to reduce fragmentation and synchronize concurrent access:

- Memory is divided into **size classes**; each size class contains fixed-size **pools** (typically ~4KiB slabs).
- Each pool holds multiple blocks of the same sizeclass.
- Large objects that do not fit in pools are chunked as **large_alloc** entries.
- Pools are tracked per domain (`caml_heap_state`), classified as:
  - Available pools (partial free space)
  - Full pools (exhausted)
  - Unswept pools (awaiting sweeping after GC)
- Synchronization on pool freelists is managed with locks and atomic pointers.

### Major GC Phases and Execution

Major GC is incremental to avoid long pauses and is coordinated over multiple domains via phase synchronization `caml_gc_phase`.

| Phase                 | Description                                                         |
|-----------------------|---------------------------------------------------------------------|
| Phase_sweep_main      | Sweeping memory to reclaim garbage from previous cycle             |
| Phase_sweep_and_mark_main | Trace and mark live objects, scan major heap and roots            |
| Phase_mark_final      | Mark finalizers before execution                                    |
| Phase_sweep_ephe      | Clean ephemerons and weak references after marking                 |

- Each GC cycle increments `caml_major_cycles_completed`.
- Domains perform slices of GC work within allocation points.
- Finalizers are processed in two phases: first and last finalizers.
- The sweeping phase turns dead blocks into free blocks with clear headers.

```mermaid
sequenceDiagram
    participant Allocator as Domain Allocator
    participant STW as Stop-The-World Synchronizer
    participant MarkSweep as GC Mark & Sweep

    Allocator->>STW: Request Major GC phase
    STW->>MarkSweep: Trigger Phase_sweep_main
    MarkSweep->>MarkSweep: Sweep old garbage
    STW->>MarkSweep: Trigger Phase_sweep_and_mark_main
    MarkSweep->>MarkSweep: Mark reachable objects
    STW->>MarkSweep: Trigger Phase_mark_final
    MarkSweep->>MarkSweep: Mark finalizers
    STW->>MarkSweep: Trigger Phase_sweep_ephe
    MarkSweep->>MarkSweep: Clean ephemerons
    MarkSweep->>Allocator: GC Done
```

**Sources:**  
[runtime/shared_heap.c:48-105]()  
[runtime/shared_heap.c:114-131]()  
[runtime/major_gc.c:118-153]()  
[runtime/major_gc.c:56-98]()  
[runtime/caml/domain_state.tbl:167-175]()

---

## Weak References and Ephemerons

OCaml supports **weak references** and **ephemerons**, special heap objects used for caching and memoization.

### Key Concepts

- **Ephemerons:** Containers where the "data" cell is only retained if the "key" cell is reachable.
- **Weak arrays:** A specialized ephemeron with a single key-data field pair.
- The **minor GC** may temporarily lock ephemeron keys (setting to `caml_ephe_locked`) while moving them.
- Accessors must spin on these locked keys via `caml_ephe_await_key`.
- In the **Phase_sweep_ephe**, dead keys cause their data values to be cleared (`caml_ephe_none`).

### Creation & Cleaning

- New ephemerons are created via `caml_ephe_create` (and `caml_weak_create` as alias).
- Newly created ephemerons are registered into the domain’s ephemeron live list.
- Cleaning phase iterates all ephemerons, removing unreachable key references and corresponding data.

**Sources:**  
[runtime/weak.c:50-56]()  
[runtime/weak.c:68-88]()  
[runtime/weak.c:146-196]()

---

## Multicore and Memory Consistency

OCaml 5+ runtime implements a memory consistency model that strengthens the relaxed atomic memory model of C++ to ensure **causality** and safe concurrent mutation semantics.

### Write Barrier: `caml_modify`

- All updates to heap-allocated fields must pass through `caml_modify` to maintain the invariant that pointers in the major heap are updated correctly and visible across domains.
- Implementation adds a `memory_order_acquire` fence to upgrade prior relaxed loads and ensure proper synchronization ordering between reads and writes.

Example from `runtime/memory.c`:
```c
void caml_modify(volatile value *fp, value val) {
  /* ... barrier logic to synchronize with other threads/domains ... */
  atomic_thread_fence(memory_order_acquire);
  atomic_store_explicit(&(Op_atomic_val((value)fp)[0]), val, memory_order_release);
}
```

### Stop-The-World (STW) Synchronization

- STW sections coordinate domains for GC and runtime tasks requiring all mutators to pause.
- Domains register for STW participation and process callback phases in parallel.
- "Backup threads" can service STW requests for domains blocked in C calls.
- Poll points are inserted in mutator code to respond timely to STW requests.

```mermaid
flowchart TB
    STW_Request["STW Request arrive"]
    Domain_Main["Domain Main Thread"]
    Domain_Backup["Backup Thread"]

    STW_Request --> Domain_Main -->|poll point| STW_Handler["Run STW Handler"]
    Domain_Main -->|blocking call| Domain_Backup
    Domain_Backup --> STW_Handler
```

**Sources:**  
[runtime/memory.c:44-132]()  
[runtime/domain.c:109-153]()  
[runtime/memory.c:183-230]()

---

## Statistics and Profiling

The runtime provides extensive GC statistics and a statistical memory profiler.

### GC Statistics

- Per-domain counters track allocation, promotion, collections, and heap sizes.
- The public API in module `Gc` exposes these counters via:
  - `Gc.stat` — detailed statistics record.
  - `Gc.quick_stat` — faster snapshot with essential fields.
  - `Gc.counters` — raw counters for allocation metrics.
- Statistics include counts of minor and major words allocated, collections, live and free words, heap fragmentation, and stack sizes.

### Memprof: Statistical Memory Profiler

- Samples allocations probabilistically per profile.
- Tracks block life cycles and triggers callbacks on allocations, promotions, and extinctions.
- Profiles and tracked entries exist per domain and thread.
- When domains terminate, their tracked entries ("orphans") are moved to a global list from which other domains can adopt and process them.
- Synchronization is coordinated with a global lock protecting orphans.

```mermaid
graph TD
  Domain["Domain State"]
  Thread["Thread State"]
  Entries["Entries Table"]
  Orphans_Global["Global Orphans List"]
  Orphans_Local["Domain Orphans List"]

  Domain --> Thread
  Thread --> Entries
  Domain --> Entries
  Domain --> Orphans_Local
  Orphans_Local --> Orphans_Global
  Orphans_Global -.-> Domain
```

**Sources:**  
[runtime/gc_ctrl.c:56-95]()  
[stdlib/gc.mli:19-111]()  
[runtime/memprof.c:34-126]()  
[runtime/caml/domain_state.tbl:186-192]()

---

# Summary

OCaml's memory management is a finely tuned, generational, incremental, and concurrent GC system designed to work efficiently in both single-threaded and multicore domains. The runtime architecture leverages per-domain minor heaps with fast bump-pointer allocation, a shared pool-oriented major heap, and sophisticated synchronization with stop-the-world phases for garbage collection.

Additional runtime features like weak references, ephemerons, and a statistical memory profiler offer fine grained control over memory usage and tracing. The system balances performance, safety, and concurrency through well-defined memory models and synchronization primitives.

# References

- `runtime/domain.c`  
- `runtime/major_gc.c`  
- `runtime/minor_gc.c`  
- `runtime/shared_heap.c`  
- `runtime/weak.c`  
- `runtime/memory.c`  
- `runtime/gc_ctrl.c`  
- `runtime/memprof.c`  
- `stdlib/gc.mli`  
- `runtime/caml/domain_state.tbl`

---

# Page: Concurrency and Parallelism

# Concurrency and Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asmcomp/thread_sanitizer.ml](asmcomp/thread_sanitizer.ml)
- [manual/src/refman/extensions/effects.etex](manual/src/refman/extensions/effects.etex)
- [otherlibs/runtime_events/caml/runtime_events_consumer.h](otherlibs/runtime_events/caml/runtime_events_consumer.h)
- [otherlibs/systhreads/st_posix.h](otherlibs/systhreads/st_posix.h)
- [otherlibs/systhreads/st_pthreads.h](otherlibs/systhreads/st_pthreads.h)
- [otherlibs/systhreads/st_stubs.c](otherlibs/systhreads/st_stubs.c)
- [otherlibs/systhreads/st_win32.h](otherlibs/systhreads/st_win32.h)
- [otherlibs/systhreads/thread.ml](otherlibs/systhreads/thread.ml)
- [otherlibs/systhreads/thread.mli](otherlibs/systhreads/thread.mli)
- [otherlibs/unix/kill.c](otherlibs/unix/kill.c)
- [otherlibs/unix/signals.c](otherlibs/unix/signals.c)
- [runtime/addrmap.c](runtime/addrmap.c)
- [runtime/caml/addrmap.h](runtime/caml/addrmap.h)
- [runtime/caml/compatibility.h](runtime/caml/compatibility.h)
- [runtime/caml/domain.h](runtime/caml/domain.h)
- [runtime/caml/domain_state.h](runtime/caml/domain_state.h)
- [runtime/caml/domain_state.tbl](runtime/caml/domain_state.tbl)
- [runtime/caml/finalise.h](runtime/caml/finalise.h)
- [runtime/caml/gc_ctrl.h](runtime/caml/gc_ctrl.h)
- [runtime/caml/major_gc.h](runtime/caml/major_gc.h)
- [runtime/caml/memory.h](runtime/caml/memory.h)
- [runtime/caml/minor_gc.h](runtime/caml/minor_gc.h)
- [runtime/caml/printexc.h](runtime/caml/printexc.h)
- [runtime/caml/roots.h](runtime/caml/roots.h)
- [runtime/caml/shared_heap.h](runtime/caml/shared_heap.h)
- [runtime/caml/signals.h](runtime/caml/signals.h)
- [runtime/caml/sync.h](runtime/caml/sync.h)
- [runtime/caml/tsan.h](runtime/caml/tsan.h)
- [runtime/domain.c](runtime/domain.c)
- [runtime/finalise.c](runtime/finalise.c)
- [runtime/gc_ctrl.c](runtime/gc_ctrl.c)
- [runtime/major_gc.c](runtime/major_gc.c)
- [runtime/memory.c](runtime/memory.c)
- [runtime/minor_gc.c](runtime/minor_gc.c)
- [runtime/roots.c](runtime/roots.c)
- [runtime/shared_heap.c](runtime/shared_heap.c)
- [runtime/signals.c](runtime/signals.c)
- [runtime/signals_nat.c](runtime/signals_nat.c)
- [runtime/sync.c](runtime/sync.c)
- [runtime/sync_posix.h](runtime/sync_posix.h)
- [runtime/sync_win32.h](runtime/sync_win32.h)
- [runtime/tsan.c](runtime/tsan.c)
- [stdlib/condition.ml](stdlib/condition.ml)
- [stdlib/domain.ml](stdlib/domain.ml)
- [stdlib/domain.mli](stdlib/domain.mli)
- [stdlib/effect.ml](stdlib/effect.ml)
- [stdlib/effect.mli](stdlib/effect.mli)
- [stdlib/mutex.ml](stdlib/mutex.ml)
- [stdlib/mutex.mli](stdlib/mutex.mli)
- [testsuite/tests/backtrace/backtrace_effects_nested.flambda.reference](testsuite/tests/backtrace/backtrace_effects_nested.flambda.reference)
- [testsuite/tests/backtrace/backtrace_systhreads.ml](testsuite/tests/backtrace/backtrace_systhreads.ml)
- [testsuite/tests/backtrace/backtrace_systhreads.reference](testsuite/tests/backtrace/backtrace_systhreads.reference)
- [testsuite/tests/backtrace/callstack.ml](testsuite/tests/backtrace/callstack.ml)
- [testsuite/tests/backtrace/callstack.reference](testsuite/tests/backtrace/callstack.reference)
- [testsuite/tests/effects/backtrace.reference](testsuite/tests/effects/backtrace.reference)
- [testsuite/tests/effects/issue479.compilers.reference](testsuite/tests/effects/issue479.compilers.reference)
- [testsuite/tests/effects/issue479.ml](testsuite/tests/effects/issue479.ml)
- [testsuite/tests/lib-sync/prodcons.ml](testsuite/tests/lib-sync/prodcons.ml)
- [testsuite/tests/lib-sync/prodcons.reference](testsuite/tests/lib-sync/prodcons.reference)
- [testsuite/tests/lib-sync/trylock.ml](testsuite/tests/lib-sync/trylock.ml)
- [testsuite/tests/lib-sync/trylock.reference](testsuite/tests/lib-sync/trylock.reference)
- [testsuite/tests/lib-sync/trylock2.ml](testsuite/tests/lib-sync/trylock2.ml)
- [testsuite/tests/lib-sync/trylock2.reference](testsuite/tests/lib-sync/trylock2.reference)
- [testsuite/tests/lib-threads/mutex_errors.ml](testsuite/tests/lib-threads/mutex_errors.ml)
- [testsuite/tests/lib-threads/uncaught_exception_handler.ml](testsuite/tests/lib-threads/uncaught_exception_handler.ml)
- [testsuite/tests/lib-threads/uncaught_exception_handler.reference](testsuite/tests/lib-threads/uncaught_exception_handler.reference)
- [testsuite/tests/misc/gc_mark_stack_overflow.ml](testsuite/tests/misc/gc_mark_stack_overflow.ml)
- [testsuite/tests/misc/gc_mark_stack_overflow.reference](testsuite/tests/misc/gc_mark_stack_overflow.reference)

</details>



This page documents OCaml's concurrency and parallelism mechanisms, focusing on how the runtime system supports multiple execution units. It covers the domain system (for parallelism across multiple cores), the threading model via systhreads, effects and fibers, and the Domain-Local Storage (DLS) mechanism.

## Architecture Overview

OCaml 5.0 introduced multicore support with two main entities:

- **Domains**: Independent execution units for parallel execution across CPU cores. Each domain has its own runtime state (`caml_domain_state`).
- **Threads (Systhreads)**: Execution units that share a domain. Only one systhread per domain can run OCaml code at a time, enforced by a domain-level lock.

```mermaid
graph TD
    subgraph "OCaml_Process"
        subgraph "Domain_0_[caml_domain_state]"
            d0_minor["Minor Heap\n[young_ptr]"]
            subgraph "Systhreads_in_Domain_0"
                t0["Thread 0\n[Active_thread]"]
                t1["Thread 1"]
            end
        end
        
        subgraph "Domain_1_[caml_domain_state]"
            d1_minor["Minor Heap"]
            subgraph "Systhreads_in_Domain_1"
                t3["Thread 3"]
            end
        end
        
        shared_heap["Shared Major Heap\n[caml_heap_state]"]
        
        d0_minor -->|"Promotion"| shared_heap
        d1_minor -->|"Promotion"| shared_heap
    end
```

Each domain maintains its independent minor heap and stack state but shares a major heap with other domains. Systhreads within a domain multiplex execution, but only one thread can run OCaml code concurrently via the domain lock.

Sources: [runtime/domain.c:79-82](), [otherlibs/systhreads/st_stubs.c:156-165](), [runtime/shared_heap.c:42-46]()

---

## Domain System

Domains are OCaml's core parallel execution abstraction introduced in OCaml 5. Each domain corresponds to an operating system thread bound to a CPU core or hardware thread, enabling true parallelism.

### Domain State and Lifecycle

Each domain's runtime state is represented by the `caml_domain_state` structure. It holds:

- Minor heap pointers (`young_ptr`, `young_start`, `young_end`, etc.) for thread-local allocations.
- Execution stack information (`current_stack`).
- Domain identification parameters (`id`, `unique_id`).
- GC statistics, barriers, and synchronization fields.
- Domain-local state (`dls_root`).

The layout of the `caml_domain_state` structure is carefully laid out without padding for performance and is verified by a static assertion in `runtime/domain.c` [runtime/domain.c:77-82]().

Domains are spawned using the `caml_domain_spawn` external primitive, with user-level interface in `stdlib/domain.ml` [stdlib/domain.ml:19-40](). The domain lifecycle involves:

- **Startup**: Initialization of domain state and runtime.
- **Normal operation**: Runs OCaml code, manages its minor heap and stack.
- **Stop-The-World coordination**: Participates in global synchronization points.
- **Termination**: Waits for STW sections to complete and finalizes resources [runtime/domain.c:95-97]().

### Stop-The-World (STW) Coordination

To perform global operations like minor or major GC, all active domains must synchronize at Stop-The-World (STW) points. During STW:

- All participant domains execute the same callback in parallel.
- The callback contains barrier synchronizations ensuring no mutator code runs concurrently after the last barrier.
- Domains must register as STW participants before performing mutator work.
- New domains cannot start mutator work while STW is in progress.
- Domains terminating block until participation in all outstanding STW sections is done.

This synchronizes global runtime state transitions efficiently [runtime/domain.c:84-107]().

### Backup Threads

When a domain enters a blocking C call (e.g., I/O system call), it temporarily releases the domain lock, and a dedicated **backup thread** takes over. The backup thread services STW requests and other runtime duties for the blocked domain to avoid stalling the global system [runtime/domain.c:114-153]().

The backup thread state machine:

| State                  | Description                             | Transition Trigger            |
|------------------------|-------------------------------------|------------------------------|
| `BT_INIT`              | Initial dormant state                 | `install_backup_thread_exn`   |
| `BT_ENTERING_OCAML`    | Main thread is resuming OCaml code   | `caml_enter_blocking_section` |
| `BT_IN_BLOCKING_SECTION` | Backup thread services STW duties    | `caml_enter_blocking_section` sets state to this |
| `BT_TERMINATE`         | Domain is terminating                | `caml_domain_terminate` call |

The backup thread transitions between these states coordinated with the main thread, ensuring continuous runtime progress [runtime/domain.c:114-153]().

Sources: [runtime/domain.c:77-158](), [runtime/caml/domain.h:118-121](), [stdlib/domain.ml:19-46]()

---

## Systhreads Model

OCaml systhreads provides a preemptive threading model within each domain. Although multiple systhreads can exist per domain, only one thread at a time runs OCaml bytecode or native code due to the domain-level lock.

### Thread Control Block

Each systhread is represented by a `caml_thread_struct` structure containing:

- The heap-allocated OCaml `descr` object (used for root registration).
- Saved execution context pointers: `current_stack`, `c_stack`.
- Local roots for the thread.
- Backtrace state.
- Domain membership identifier.
- Memprof profiling state for the thread.
- Signal handling stack.

These fields allow context switching and exception/backtrace maintenance during preemption and cooperative scheduling [otherlibs/systhreads/st_stubs.c:118-146]().

```mermaid
classDiagram
    class caml_thread_struct {
        +value descr
        +stack_info* current_stack
        +c_stack_link* c_stack
        +caml__roots_block* local_roots
        +backtrace_slot* backtrace_buffer
        +int domain_id
        +int backtrace_pos
        +value backtrace_last_exn
        +memprof_thread_t memprof
        +void* signal_stack
    }
    class caml_thread_table {
        +caml_thread_t active_thread
        +st_masterlock thread_lock
        +int tick_thread_running
        +st_thread_id tick_thread_id
        +atomic_uintnat tick_thread_stop
    }
    caml_thread_table "1" -- "n" caml_thread_struct : manages
```

### Scheduling and Preemption

A "tick thread" per domain wakes up periodically (every 50ms) and triggers a rescheduling event by setting an interrupt flag [otherlibs/systhreads/st_stubs.c:71-72](). The mutator thread periodically polls for this event at "poll points" inserted by the compiler to regain control for switching.

Only one thread holds the domain lock and runs OCaml code; others are either blocked or interrupted and scheduled based on this locking mechanism.

Sources: [otherlibs/systhreads/st_stubs.c:71-177](), [runtime/caml/domain.h:30-55]()

---

## Effects and Fibers

OCaml provides support for algebraic effects via **fibers**, which are stackful execution contexts capable of suspending and resuming computations.

### Fiber Stacks

Fibers have their own stacks, separate from the call stacks of domains or threads. They are represented by the `caml_fiber` structures within the runtime. The runtime maintains a `stack_cache` of available stacks by size class within each domain to efficiently reuse stack memory [runtime/fiber.c:53-55]().

### Stack Growth and Overflow

A fiber stack has a threshold pointer that triggers a reallocation or stack overflow check if passed [runtime/fiber.c:75-87](). The allocation and recycling of these stacks form a key part of fibers' memory management.

### Exception and Effect Handling

Handlers for exceptions and effects use **trap frames** (special frames pushed on the fiber stack) to track effect handlers and resume points in the interpreter [runtime/interp.c:140-165]().

- Values representing continuations and effect handler context are managed transparently with fibers.
- This enables concurrency primitives implemented in OCaml via algebraic effects.

Sources: [runtime/fiber.c:53-90](), [runtime/interp.c:140-165]()

---

## Domain-Local Storage (DLS)

Domain-Local Storage (DLS) provides thread-safe mutable state isolated per domain, akin to thread-local storage but scoped to domains. It enables domains to maintain domain-specific global variables without data races.

### Implementation Details

- Each domain holds a `dls_state` array of OCaml `Obj.t` values, each slot representing a key-value pair [stdlib/domain.ml:81-83]().
- Keys are created with an identifier index and an initializer function.
- When accessing a key, if the index exceeds the current array size, the array is grown exponentially ([stdlib/domain.ml:122-142]()) using an atomic compare-and-swap to ensure thread safety.
- Values are stored and retrieved using `Obj.repr` to allow any arbitrary OCaml data.

### Key Inheritance on Domain Spawn

Keys can be created with a `split_from_parent` function, which allows the parent's value to be computed and a derived child value to be provided ahead of domain creation [stdlib/domain.ml:111-119]().

```mermaid
sequenceDiagram
    participant O as OCaml_Code
    participant D as DLS_Module
    participant R as Runtime_%dls_get
    
    O->>D: DLS.get(key)
    D->>R: get_dls_state()
    R-->>D: array [obj_0, obj_1, ..., obj_n]
    alt index < array_length
        D-->>O: return array.(index)
    else index >= array_length
        D->>D: maybe_grow(index)
        D->>D: init_key()
        D-->>O: return initialized value
    end
```

### API Overview

```ocaml
module DLS : sig
  type 'a key
  
  val new_key : ?split_from_parent:('a -> 'a) -> (unit -> 'a) -> 'a key
  (** Create a new DLS key with an initializer. If [split_from_parent] is given,
      it derives the child domain's value from the parent. *)
  
  val get : 'a key -> 'a
  (** Retrieve the value bound to the key in the current domain, initializing if necessary. *)
  
  val set : 'a key -> 'a -> unit
  (** Update the value bound to the key in the current domain. *)
end
```

Sources: [stdlib/domain.ml:59-190](), [stdlib/domain.mli:116-200]()

---

## Memory Model and Barriers

OCaml enforces a memory consistency model called "Bounding Data Races in Space and Time" to ensure safe concurrent access to the heap from multiple domains [runtime/memory.c:44-132]().

### Key Components

- Non-atomic (ordinary) heap accesses are implemented with relaxed memory operations but are strengthened via release/acquire fences to achieve the required happens-before relations.
- Atomic operations use sequentially consistent semantics where required.
- Write barriers in the runtime detect when an OCaml mutable field points to a young object (in the minor heap) and record it to the domain's major reference table for safe major GC marking [runtime/minor_gc.c:187-215]().

This memory model guarantees correct inter-thread and inter-domain synchronization for the OCaml heap.

Sources: [runtime/memory.c:44-132](), [runtime/minor_gc.c:187-215]()

---

# Summary

OCaml's concurrency and parallelism model rests on multiple interacting layers:

- The **domain system**, where multiple OS threads run parallel OCaml domains with independent minor heaps but a shared major heap.
- The **systhreads** library, providing cooperative multithreading multiplexed on each domain with preemptive scheduling.
- Support for **effects and fibers**, enabling lightweight suspend/resume semantics and concurrency primitives at the language level.
- The **Domain-Local Storage** API, letting domains maintain thread-safe global state isolated per domain.
- A carefully engineered **memory model and synchronization** design ensuring safety and performance across concurrent interactions.

Together, these components allow OCaml programs to leverage parallelism efficiently and safely, preserving the language's functional semantics while extending it with concurrent features.

---

**References:**

- Domain system and STW coordination: [runtime/domain.c:1-158]()
- Systhreads and thread structures: [otherlibs/systhreads/st_stubs.c:70-177]()
- Shared heap and minor/major GC interaction: [runtime/shared_heap.c:40-130](), [runtime/minor_gc.c:170-215]()
- Fibers and effects integration: [runtime/fiber.c:53-90](), [runtime/interp.c:140-165]()
- Domain-Local Storage implementation: [stdlib/domain.ml:59-190](), [stdlib/domain.mli:116-200]()
- Memory model and barriers: [runtime/memory.c:44-132]()

---

# Page: Dynamic Linking

# Dynamic Linking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bytecomp/dll.ml](bytecomp/dll.ml)
- [bytecomp/dll.mli](bytecomp/dll.mli)
- [manual/src/cmds/runtime-tracing.etex](manual/src/cmds/runtime-tracing.etex)
- [otherlibs/dynlink/byte/dynlink.ml](otherlibs/dynlink/byte/dynlink.ml)
- [otherlibs/dynlink/dynlink_common.ml](otherlibs/dynlink/dynlink_common.ml)
- [otherlibs/dynlink/dynlink_common.mli](otherlibs/dynlink/dynlink_common.mli)
- [otherlibs/dynlink/dynlink_platform_intf.ml](otherlibs/dynlink/dynlink_platform_intf.ml)
- [otherlibs/dynlink/dynlink_types.ml](otherlibs/dynlink/dynlink_types.ml)
- [otherlibs/dynlink/native/dynlink.ml](otherlibs/dynlink/native/dynlink.ml)
- [otherlibs/runtime_events/runtime_events.ml](otherlibs/runtime_events/runtime_events.ml)
- [otherlibs/runtime_events/runtime_events.mli](otherlibs/runtime_events/runtime_events.mli)
- [otherlibs/runtime_events/runtime_events_consumer.c](otherlibs/runtime_events/runtime_events_consumer.c)
- [runtime/caml/dynlink.h](runtime/caml/dynlink.h)
- [runtime/caml/misc.h](runtime/caml/misc.h)
- [runtime/caml/osdeps.h](runtime/caml/osdeps.h)
- [runtime/caml/platform.h](runtime/caml/platform.h)
- [runtime/caml/runtime_events.h](runtime/caml/runtime_events.h)
- [runtime/caml/startup_aux.h](runtime/caml/startup_aux.h)
- [runtime/dynlink.c](runtime/dynlink.c)
- [runtime/misc.c](runtime/misc.c)
- [runtime/platform.c](runtime/platform.c)
- [runtime/runtime_events.c](runtime/runtime_events.c)
- [runtime/startup_aux.c](runtime/startup_aux.c)
- [runtime/startup_byt.c](runtime/startup_byt.c)
- [runtime/startup_nat.c](runtime/startup_nat.c)
- [runtime/sys.c](runtime/sys.c)
- [runtime/unix.c](runtime/unix.c)
- [runtime/win32.c](runtime/win32.c)
- [testsuite/tests/backtrace/backtrace_dynlink.flambda.reference](testsuite/tests/backtrace/backtrace_dynlink.flambda.reference)
- [testsuite/tests/backtrace/backtrace_dynlink.reference](testsuite/tests/backtrace/backtrace_dynlink.reference)
- [testsuite/tests/lib-dynlink-initializers/test10_main.byte.reference](testsuite/tests/lib-dynlink-initializers/test10_main.byte.reference)
- [testsuite/tests/lib-dynlink-initializers/test10_main.native.reference](testsuite/tests/lib-dynlink-initializers/test10_main.native.reference)
- [testsuite/tests/lib-runtime-events/test_caml_counters.ml](testsuite/tests/lib-runtime-events/test_caml_counters.ml)
- [testsuite/tools/test_ld_conf.ml](testsuite/tools/test_ld_conf.ml)

</details>



This document describes OCaml's dynamic linking system, which enables loading compiled OCaml code at runtime and integrating it with a running program. Dynamic linking serves as the foundation for plugin systems, REPLs (Read-Eval-Print Loops), and applications requiring runtime code loading.

## Overview of Dynamic Linking in OCaml

OCaml's dynamic linking system allows programs to load and execute compiled code that was not included when the program was initially built. The system supports two primary modes for code formats:

- **Bytecode dynamic linking**: Loading `.cmo` (individual bytecode object files) and `.cma` (bytecode library archive) files.
- **Native code dynamic linking**: Loading `.cmxs` (native code shared libraries, plugins).

The key interface is exposed through the `Dynlink` module, which provides functions to load compiled objects or libraries, control module visibility and access constraints, and handle errors related to dynamic loading.

```mermaid
flowchart TD
    subgraph "Running OCaml Program"
        RT["Runtime System"]
        MT["Memory & Types"]
        GMT["Global Module Table"]
    end
    
    subgraph "Dynamic Loading"
        DL["Dynlink Module"]
        BC["Bytecode Loader"]
        NC["Native Code Loader"]
    end
    
    subgraph "Loadable Modules"
        CMO[".cmo Files"]
        CMA[".cma Files"]
        CMXS[".cmxs Files"]
    end
    
    DL --> BC
    DL --> NC
    BC --> CMO
    BC --> CMA
    NC --> CMXS
    
    BC --> GMT
    NC --> GMT
    
    BC -.-> RT
    NC -.-> RT
```

Sources: [otherlibs/dynlink/dynlink_common.mli:18-80](), [runtime/dynlink.c:35-120](), [otherlibs/dynlink/byte/dynlink.ml:25-50]()

## Dynamic Linking Interface

The `Dynlink` module is the primary OCaml-level interface for dynamic linking.

### Loading Compiled Code

- **`loadfile`**: Loads a bytecode object file (`.cmo`), bytecode library file (`.cma`), or native plugin file (`.cmxs`). It links the code and evaluates all top-level expressions within the loaded units. This function raises exceptions on error conditions such as file not found or initialization failures [otherlibs/dynlink/dynlink_common.ml:105-115]().

- **`loadfile_private`**: Similar to `loadfile`, but loaded units are made private. Private units cannot be referenced by subsequent dynlinked units, ensuring encapsulation of dynamically loaded code fragments [otherlibs/dynlink/dynlink_common.ml:117-120]().

### Control Over Visibility and Access

- **`set_allowed_units`**: Restricts the set of units that may be referenced by dynamically linked code. This controls the visibility of previously loaded code from subsequent loads. It helps maintain safety and integrity of modules [otherlibs/dynlink/dynlink_common.ml:150-160]().

- **`allow_unsafe_modules`**: Applies to the bytecode realm only. This function enables or disables the loading of modules containing `external` declarations (i.e., those depending on C primitives). When disallowed, such modules cannot be dynamically loaded, improving security by restricting unsafe code [otherlibs/dynlink/dynlink_common.ml:180-185]().

### Error Handling

The module defines exceptions for dynamic linking failures such as `Error` and `Error(String)` describing why linking or initialization failed.

Sources: [otherlibs/dynlink/dynlink_common.mli:20-140](), [otherlibs/dynlink/dynlink_types.ml:18-45]()

## DLL and Shared Library Interface

At the runtime and OS interaction level, dynamic linking is achieved through platform-specific mechanisms to load shared libraries (DLLs on Windows, `.so` on Unix, `.dylib` on macOS).

### OS Abstraction Layer

OCaml abstracts these operations through the functions:

- **`caml_dlopen(char_os *libname, int global)`**: Opens a shared library file with the given platform-specific name. The `global` flag indicates whether symbols exported by this library should be made available globally for symbol resolution in subsequently loaded modules. Returns `NULL` on failure [runtime/caml/osdeps.h:61-66]().

- **`caml_dlsym(void *handle, const char *name)`**: Looks up the address of a symbol with the given name in the shared library identified by `handle`. Returns `NULL` if the symbol is not found [runtime/caml/osdeps.h:68-70]().

- **`caml_dlclose(void *handle)`**: Closes a previously opened shared library handle to release resources [runtime/caml/osdeps.h:58-59]().

- **`caml_globalsym(const char *name)`**: Finds the address of a symbol in the main executable image, useful for linking dynamically loaded code against symbols defined in the base program [runtime/caml/osdeps.h:72-72]().

On Windows, these functions are implemented using the FlexDLL library, providing cross-platform compatibility and symbol handling support, including for Windows DLL peculiarities [runtime/win32.c:222-240]().

On Unix-like systems, they map trivially to `dlopen`, `dlsym`, and `dlclose` calls from `<dlfcn.h>` [runtime/unix.c:120-145]().

### Search Path Management

The runtime maintains environment-variable-controlled search paths for locating DLLs or shared libraries before attempting to load them:

- **`caml_decompose_path(struct ext_table *tbl, char_os *path)`**: Parses a path string (e.g., `PATH`, `CAML_LD_LIBRARY_PATH`) into a table of directories for search [runtime/caml/osdeps.h:42-44](), [runtime/win32.c:130-150]().

- **`caml_search_dll_in_path(struct ext_table *path, const char_os *name)`**: Searches for the named library in the specified path, appending native extensions (e.g., `.dll`, `.so`) as appropriate [runtime/caml/osdeps.h:54-56](), [runtime/win32.c:211-220]().

This search infrastructure allows dynamic linking to find the right dynamic libraries consistently across platforms.

Sources: [runtime/caml/osdeps.h:32-85](), [runtime/win32.c:211-220](), [runtime/unix.c:120-145]()

## Runtime Events Tracing System

OCaml includes a runtime events tracing subsystem to enable continuous, low-overhead tracing of runtime phases such as garbage collection, allocation, and other internal events for performance monitoring and debugging purposes [manual/src/cmds/runtime-tracing.etex:5-16]().

### Architecture

The runtime events system is composed of:

- **Event Sources**: Instrumentation points in the runtime emitting raw events (`caml_ev_*` probes).
- **Transport Layer**: The events are collected into per-domain ring buffers stored in a memory-mapped file named `<pid>.events`.
- **Consumers**: Either inside the process or external programs can read the event buffers asynchronously to analyze runtime behavior [runtime/runtime_events.c:49-115]().

The ring buffer operates as a flight recorder with overwriting old events when full, avoiding complex synchronization between producer and consumers.

```mermaid
flowchart LR
    subgraph "Producer (OCaml Domain)"
        EV["Event Source<br>(caml_ev_*)"]
        RB["Ring Buffer<br>(runtime_events.c)"]
    end
    
    subgraph "Transport"
        MM["Memory Mapped File<br>(.events)"]
    end
    
    subgraph "Consumer (OCaml or C)"
        C["Cursor<br>(Runtime_events.create_cursor)"]
        P["Poll<br>(Runtime_events.read_poll)"]
    end
    
    EV --> RB
    RB --> MM
    MM --> C
    C --> P
```

Sources: [runtime/runtime_events.c:71-85](), [manual/src/cmds/runtime-tracing.etex:22-55](), [runtime/caml/runtime_events.h:17-45]()

### File Structure

- **File Header**: Metadata including version and offsets.
- **Metadata Section**: Holds ring buffer indices for all domains, aligning to one cache line each.
- **Ring Data Section**: Stores actual events data as a circular buffer.
- **Custom Event IDs Section**: Holds user-defined event names for higher-level instrumentation.

Initialization may be controlled by environment variables such as `OCAML_RUNTIME_EVENTS_START` and configured through `OCAMLRUNPARAM` settings [runtime/runtime_events.c:134-155]().

### Event Types

Three main types of events are supported:

1. **Spans**: Events with a start and end timestamp, such as phases of the garbage collector [manual/src/cmds/runtime-tracing.etex:27-32]().

2. **Lifecycle Events**: One-time events occurring at a specific instant, e.g., domain creation or termination [manual/src/cmds/runtime-tracing.etex:33-34]().

3. **Counters**: Numeric measurements captured over time, such as allocation or promotion rates [manual/src/cmds/runtime-tracing.etex:35-38]().

Consumers use cursor-based APIs to read events asynchronously and invoke callbacks for interested event types.

Sources: [runtime/runtime_events.c:49-115](), [manual/src/cmds/runtime-tracing.etex:22-55](), [runtime/caml/runtime_events.h:17-45]()

## Implementation Architecture

### Bytecode Dynamic Linking

Bytecode dynamic linking involves reading `.cmo` and `.cma` files containing compiled object code and linking them into the runtime environment:

- **Trailer Reading**: The runtime reads the bytecode executable or object trailer to identify and seek sections such as `CODE`, `DATA`, and `PRIM` [runtime/startup_byt.c:98-115]().

- **Section Reads**: After locating section descriptors, the runtime reads the necessary sections for code and data, ensuring the correct module state is reconstructed [runtime/startup_byt.c:178-204]().

- **Global Data Table**: Loaded modules register their global values in a structure accessible to all code, maintained through the `caml_globals` array, allowing symbol lookup and linking of references [runtime/caml/startup_aux.h:50-55]().

- **Execution**: Dynamically loaded bytecode is then linked with the interpreter and executed in the current context, with possible evaluation of initialization code.

### Native Code Dynamic Linking

Native code dynamic linking loads `.cmxs` files (native shared libraries) using OS dynamic linker facilities:

- **Code Fragment Registration**: Dynamically loaded native code is registered in the runtime's code fragment table, allowing the garbage collector and debugger to recognize dynamically loaded code addresses [runtime/startup_nat.c:49-79]().

- **Initialization Function**: Native libraries contain a standardized initialization function invoked after loading to link globals and perform any required setup [runtime/startup_nat.c:119-134]().

- **Dynamic Symbol Loading**: OS-level symbol resolution is leveraged to bind native code symbols to existing runtime symbols and to satisfy dependencies between plugins.

This mechanism enables native plugin architectures and improves runtime extensibility for optimized code.

Sources: [runtime/startup_byt.c:89-222](), [runtime/startup_nat.c:49-79](), [runtime/caml/osdeps.h:59-75]()

## Summary of File Formats

| Format | Usage | Linker/Loader Component |
| :---   | :---  | :---                    |
| `.cmo` | Individual bytecode unit | Bytelink / Dynlink (bytecode) |
| `.cma` | Bytecode library archive | Bytelink / Dynlink (bytecode) |
| `.cmxs`| Native dynamic plugin library | Asmlink / OS dynamic linker (native) |
| `.events` | Runtime event ring buffer log | Runtime_events tracing system |

Sources: [otherlibs/dynlink/dynlink_common.mli:20-25](), [runtime/runtime_events.c:64-70]()

---

This dynamic linking interface is essential for flexible OCaml applications which need to load new code safely and efficiently at runtime, powering tools like the OCaml top-level, debugging tools, plugin systems, and runtime monitoring instrumentation.

# End of 3.3 Dynamic Linking

---

# Page: Build System

# Build System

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
- [boot/ocamlc](boot/ocamlc)
- [boot/ocamllex](boot/ocamllex)
- [build-aux/ax_check_compile_flag.m4](build-aux/ax_check_compile_flag.m4)
- [build-aux/ocaml_version.m4](build-aux/ocaml_version.m4)
- [configure](configure)
- [configure.ac](configure.ac)
- [ocaml-variants.opam](ocaml-variants.opam)
- [otherlibs/Makefile.otherlibs.common](otherlibs/Makefile.otherlibs.common)
- [otherlibs/str/.depend](otherlibs/str/.depend)
- [otherlibs/systhreads/.depend](otherlibs/systhreads/.depend)
- [otherlibs/systhreads/Makefile](otherlibs/systhreads/Makefile)
- [otherlibs/unix/.depend](otherlibs/unix/.depend)
- [parsing/HACKING.adoc](parsing/HACKING.adoc)
- [runtime/HACKING.adoc](runtime/HACKING.adoc)
- [runtime/caml/m.h.in](runtime/caml/m.h.in)
- [runtime/caml/s.h.in](runtime/caml/s.h.in)
- [stdlib/CONTRIBUTING.md](stdlib/CONTRIBUTING.md)
- [stdlib/HACKING.adoc](stdlib/HACKING.adoc)
- [stdlib/Makefile](stdlib/Makefile)
- [testsuite/HACKING.adoc](testsuite/HACKING.adoc)
- [testsuite/Makefile](testsuite/Makefile)
- [testsuite/tests/lib-bigarray/change_layout.ml](testsuite/tests/lib-bigarray/change_layout.ml)
- [testsuite/tests/lib-bigarray/change_layout.reference](testsuite/tests/lib-bigarray/change_layout.reference)
- [tools/check-typo](tools/check-typo)
- [typing/HACKING.adoc](typing/HACKING.adoc)
- [utils/config.common.ml.in](utils/config.common.ml.in)
- [utils/config.fixed.ml](utils/config.fixed.ml)
- [utils/config.generated.ml.in](utils/config.generated.ml.in)
- [utils/config.mli](utils/config.mli)

</details>



The OCaml build system orchestrates the process of configuring, compiling, and installing the OCaml compiler along with its standard and auxiliary libraries. It employs a staged bootstrapping approach wherein bootstrap binaries are first built and used to compile the full compiler and libraries, ensuring consistency across compilation phases.

---

## Overview

The build system integrates several key mechanisms:

- **Configuration**: Platform detection and environment setup via the `configure` script.
- **Bootstrapping**: Initial compiler tools (`boot/ocamlc`, `boot/ocamllex`) are built to seed compilation.
- **Compilation**: Building compiler executables, the runtime system, the standard library, and other ancillary libraries.
- **Testing**: Using the `ocamltest` infrastructure to verify correctness throughout development.
- **Installation and Release**: Supporting packaging and versioning for distribution.

This system is based on a mix of GNU Make, autoconf scripts, and custom tooling designed for cross-platform support and ease of extension.

Sources: [Makefile:16-29](), [configure.ac:16-27](), [boot/ocamlc:1-5](), [boot/ocamllex:1-5]()

---

## Build System Architecture

The following diagram shows the high-level architecture of the build system, bridging natural language concepts and code entities:

```mermaid
flowchart TB
    subgraph "Configuration"
        AC["configure.ac"]
        CONF["configure (shell script)"]
        MAKECFG["Makefile.config"]
        CFGML["utils/config.ml"]
        RUNTIME_HEADERS["runtime/caml/m.h / s.h"]
        AUTOCONF["autoconf tool"]
    end

    subgraph "Bootstrap Phase"
        BOOT_OCAMLC["boot/ocamlc (bootstrap bytecode compiler)"]
        BOOT_OCAMLLEX["boot/ocamllex (bootstrap lexer)"]
    end

    subgraph "Full Compilation"
        OCAMLC["ocamlc (bytecode compiler)"]
        OCAMLOPT["ocamlopt (native code compiler)"]
        RUNTIME["Runtime System (runtime/)"]
        STDLIB["Standard Library (stdlib/)"]
        OTHERLIBS["Other Libraries (otherlibs/)"]
    end

    AUTOCONF --> AC
    AC --> CONF
    CONF --> MAKECFG
    CONF --> CFGML
    CONF --> RUNTIME_HEADERS

    BOOT_OCAMLLEX --> OCAMLC
    BOOT_OCAMLC --> OCAMLC
    OCAMLC --> STDLIB
    OCAMLC --> OTHERLIBS
    OCAMLC --> OCAMLOPT
    RUNTIME --> OCAMLC
```

This architecture captures the flow from configuration through bootstrapping and into the full compilation of the compiler and libraries. The runtime system supports execution throughout this process.

Sources: [configure:58-61](), [Makefile:25-41](), [VERSION:3-9]()

---

## Configuration and Setup

OCaml's platform detection and configuration are driven by the traditional GNU autoconf system. The primary entry point is the `configure.ac` file which generates the `configure` shell script using autoconf.

- The `configure` script queries the system for compiler availability, platform architecture (e.g., `amd64`, `arm64`), linker flags, and optional runtime features like Thread Sanitizer support.
- Configuration variables are propagated into Makefiles via `Makefile.config` and are also embedded into the compiler via `utils/config.ml`.
- The runtime system headers (`runtime/caml/m.h`, `runtime/caml/s.h`) reflect configuration options relevant to the runtime behavior.
- Git-based extensions support caching and customized configure arguments for development builds.

This robust setup adapts the build system to diverse platforms and toolchains seamlessly.

For comprehensive details, see [Configuration and Setup](#4.1).

Sources: [configure.ac:16-24](), [configure.ac:78-83](), [Makefile:64-89](), [VERSION:3-9]()

---

## Dependency Management

OCaml manages source and module dependencies carefully to ensure correct incremental builds:

- **`ocamldep`**: This tool analyses OCaml source files to establish compilation dependencies at the module level, outputting `.depend` files consumed by the build system.
- **Load Path**: The internal module `utils/load_path.ml` manages directories where compiled interface (`.cmi`), bytecode object (`.cmo`), and native object (`.cmx`) files are searched for during compilation.
- **Link Dependencies**: The `utils/linkdeps.ml` module tracks module linking dependencies.
- The overall integration with the Dune build system (used externally) complements this by providing higher-level project dependency management.

This ensures modular compilation with correct tracking of dependency graphs.

For more on dependency resolution, see [Dependency Management](#4.2).

Sources: [.depend:1-22](), [Makefile:72-79](), [Makefile:111]()

---

## Library Building

The build system compiles OCaml's standard library and other core libraries in a carefully staged process:

### Standard Library

- Controlled primarily by `stdlib/Makefile`.
- The OCaml standard library is built in multiple stages:
  1. **Coldstart**: Initial build using the bootstrapped compiler `boot/ocamlc`.
  2. **Coreall**: Building with `ocamlc` running on the bootstrap runtime `boot/ocamlrun`.
  3. **Coreboot**: Building with `ocamlc` running on the final runtime `runtime/ocamlrun`.
- This staged approach ensures consistency and reusability of compiled artifacts.

### Other Libraries

- Libraries like `threads`, `str`, `unix` reside in `otherlibs/`.
- They share a common build infrastructure defined in `otherlibs/Makefile.otherlibs.common`.
- These libraries are compiled after the base standard library is ready, supporting optional features and extensions.

For full exposition, see [Library Building](#4.3).

Sources: [stdlib/Makefile:29-46](), [Makefile:32-41](), [Makefile:57]()

---

## CI and Release Infrastructure

OCaml's continuous integration and release process includes:

- **Testing Framework**: `ocamltest` is the primary test runner, which runs the comprehensive OCaml testsuite [testsuite/Makefile].
- **CI Pipelines**: The project uses GitHub Actions for Linux/macOS, AppVeyor for Windows, and Inria's Jenkins infrastructure to automate builds and tests on multiple platforms.
- **Release Process**: Versioning and release notes are managed using `build-aux/ocaml_version.m4`, with changelogs in the `Changes` file.
- These tools ensure high code quality and automate release packaging.

Details on workflows and tooling can be found in [CI and Release Infrastructure](#4.4).

Sources: [testsuite/Makefile:42-51](), [VERSION:3-11](), [Changes:1-15]()

---

## Build System Components Association

To relate the natural-language components of the build system to the actual code and files, we provide this detailed association diagram:

```mermaid
graph LR
    subgraph "Build Logic & Templates"
        MAKEFILE["Makefile"]
        MAKEFILE_COMMON["Makefile.common"]
        CONFIG_AC["configure.ac"]
    end

    subgraph "Build Tools & Scripts"
        CONFIGURE_SH["configure (shell script)"]
        BOOT_OCAMLC_BIN["boot/ocamlc (binary)"]
        BOOT_OCAMLLEX_BIN["boot/ocamllex (binary)"]
        OCAMLDEP_TOOL["ocamldep (tool)"]
    end

    subgraph "Generated Outputs & Artifacts"
        MAKEFILE_CONFIG["Makefile.config"]
        CONFIG_ML["utils/config.ml"]
        STDLIB_CMA["stdlib/stdlib.cma (compiled archive)"]
        DEPEND_FILE[".depend (dependencies)"]
    end

    CONFIG_AC -- "processed by autoconf" --> CONFIGURE_SH
    CONFIGURE_SH -- "generates" --> MAKEFILE_CONFIG
    CONFIGURE_SH -- "generates" --> CONFIG_ML
    MAKEFILE -- "includes" --> MAKEFILE_COMMON
    MAKEFILE -- "includes" --> MAKEFILE_CONFIG

    BOOT_OCAMLC_BIN -- "used to build" --> STDLIB_CMA
    OCAMLDEP_TOOL -- "generates" --> DEPEND_FILE
```

This diagram maps key build stages and codebase entities, elucidating how configuration, bootstrapping, dependency tracking, and library builds connect.

Sources: [Makefile:16-26](), [configure.ac:16-20](), [VERSION:3-11](), [stdlib/Makefile:133-134]()

---

## Summary of Key Files

| File                     | Role                                                                    |
|--------------------------|-------------------------------------------------------------------------|
| `Makefile`               | Main build entry point, includes rules and dependencies [Makefile:16]().|
| `configure`              | Shell script for system/platform detection and config file generation [configure:1](). |
| `Makefile.common`        | Shared build rules across components [Makefile:26]().                   |
| `boot/ocamlc`            | Bootstrap bytecode compiler binary [boot/ocamlc:1-5]().                 |
| `boot/ocamllex`          | Bootstrap lexer binary [boot/ocamllex:1-5]().                           |
| `stdlib/Makefile`        | Build system for the standard library [stdlib/Makefile:1-46]().         |
| `.depend`                 | Generated dependency files for modules [.depend:1-22]().                |
| `utils/load_path.ml`     | Module managing load paths for compiled units [Makefile:72]().          |
| `testsuite/Makefile`     | Defines rules for running tests using `ocamltest` [testsuite/Makefile:48-51](). |

---

For detailed discussion and technical depth on each of these topics, see the child pages:

- [Configuration and Setup](#4.1)
- [Dependency Management](#4.2)
- [Library Building](#4.3)
- [CI and Release Infrastructure](#4.4)

---

This overview provides a map of OCaml's build system and its integration with various sources, settings, and tools to produce the final working compiler and its libraries.

Sources:  
[Makefile:16-41](), [configure.ac:16-152](), [boot/ocamlc:1-5](), [boot/ocamllex:1-5](), [.depend:1-22](), [stdlib/Makefile:29-46](), [testsuite/Makefile:48-51](), [VERSION:3-11](), [Changes:1-15]()

---

# Page: Configuration and Setup

# Configuration and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.depend](.depend)
- [Changes](Changes)
- [Makefile](Makefile)
- [Makefile.build_config.in](Makefile.build_config.in)
- [Makefile.common](Makefile.common)
- [Makefile.config.in](Makefile.config.in)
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
- [runtime/caml/m.h.in](runtime/caml/m.h.in)
- [runtime/caml/s.h.in](runtime/caml/s.h.in)
- [runtime/dune](runtime/dune)
- [runtime/gen_primitives.sh](runtime/gen_primitives.sh)
- [runtime/ints.c](runtime/ints.c)
- [stdlib/Compflags](stdlib/Compflags)
- [stdlib/Makefile](stdlib/Makefile)
- [stdlib/dune](stdlib/dune)
- [stdlib/dune_support/dune](stdlib/dune_support/dune)
- [stdlib/dune_support/new_predef_types.mli](stdlib/dune_support/new_predef_types.mli)
- [tools/dune](tools/dune)
- [toplevel/dune](toplevel/dune)
- [utils/config.common.ml.in](utils/config.common.ml.in)
- [utils/config.fixed.ml](utils/config.fixed.ml)
- [utils/config.generated.ml.in](utils/config.generated.ml.in)
- [utils/config.mli](utils/config.mli)
- [utils/domainstate.ml.c](utils/domainstate.ml.c)
- [utils/domainstate.mli.c](utils/domainstate.mli.c)
- [utils/dune](utils/dune)

</details>



This document explains the configuration and build setup system for the OCaml compiler. It covers how to configure OCaml for different platforms, available build options, and how the build process is initialized.

## Configuration System Overview

The OCaml compiler employs an autoconf-based configuration system that adapts automatically to the host platform and user preferences. This system detects the build environment, processes user-provided options, and generates configuration files that steer the build and installation.

### Configuration Flow

```mermaid
flowchart TD
    A["configure script"] --> B["System Detection"]
    A --> C["User Options"]
    B --> D["Makefile.config"]
    C --> D
    B --> E["utils/config.ml"]
    C --> E
    D --> F["Build System"]
    E --> F
    F --> G["Compiled OCaml Components"]
```

- The `configure` script is the primary entry point, performing system detection and option processing.
- Outputs include `Makefile.config` with variables for the build process and `utils/config.ml` (the `Config` module) providing OCaml values about configuration.
- These outputs integrate into the build system, which compiles the OCaml compiler and its libraries accordingly.

Sources:  
- [configure:1-100]()  
- [configure.ac:16-31]()  
- [Makefile.config.in:1-20]()

## The Configure Script

The `configure` script is generated from the `configure.ac` input by GNU Autoconf. Its responsibilities include environment detection, assembling compilation and linking flags, and producing all necessary configuration files.

### Git Configuration Integration

For development clones of the repository, the `configure` script inspects the Git configuration to automatically inject user-specified options, facilitating common development workflows. It can detect the presence of a `.git` subdirectory and re-run itself with additional options if appropriate Git config values are found.

**Process flow:**

```mermaid
flowchart TD
    START["Start configure script"] --> GIT_CHECK{"Is .git directory present?"}
    GIT_CHECK -- "Yes" --> READ_GIT_CONFIG["Read git config ocaml.configure"]
    READ_GIT_CONFIG --> REINVOKE["Re-invoke configure with extra args"]
    GIT_CHECK -- "No" --> NORMAL_CONF["Proceed with normal configuration"]
    REINVOKE --> NORMAL_CONF
```

The workflow ensures special per-repository configurations can be set irreproducibly:

```sh
git config ocaml.configure "--enable-flambda --prefix=/opt/ocaml"
```

This feature is controlled by variables `ocaml.configure` and `ocaml.configure-cache` in git config (lines 3-57 in `configure`).

Sources:  
- [configure:3-57]()  
- [configure.ac:52-54]()

### System Detection and Magic Numbers

The configuration system defines *magic numbers* used as file signature headers and version identifiers for the compiled OCaml files. These magic numbers encode the compiler version and ABI stability, ensuring that incompatible binaries and interface files are easily detected.

Key magic number constants defined by `configure.ac` include:

| File Type | Magic Number Variable | Config Reference |
|-----------|-----------------------|------------------|
| Compiled Interface (`.cmi`) | `CMI_MAGIC_NUMBER` | [configure.ac:143]() |
| Bytecode Object (`.cmo`) | `CMO_MAGIC_NUMBER` | [configure.ac:144]() |
| Library Archive (`.cma`) | `CMA_MAGIC_NUMBER` | [configure.ac:145]() |
| Native Object (`.cmx`) | `CMX_MAGIC_NUMBER` | [configure.ac:146]() |
| Typedtree Metadata (`.cmt`) | `CMT_MAGIC_NUMBER` | [configure.ac:151]() |

These constants are substituted into configuration files and used at runtime and compile-time to validate file compatibility.

Sources:  
- [configure.ac:137-152]()

## Build Configuration and The Config Module

The OCaml compiler's runtime and compiler libraries gather their configuration from the `Config` module (`utils/config.ml`). This module provides a source of truth for versioning, architecture, platform, and installed library paths as OCaml values.

### Composition of the Config Module

The `Config` module is generated from three main files:

- `utils/config.common.ml.in`: Contains configuration defaults common across platforms.
- `utils/config.generated.ml.in`: Contains values auto-generated by the `configure` script reflecting the user system and options.
- `utils/config.fixed.ml`: Contains fixed values that are constant regardless of configuration.

These are merged to form `utils/config.ml`, which exposes key configuration constants to the OCaml codebase.

```mermaid
flowchart LR
    subgraph "Real World / Natural Language"
        V["Compiler Version"]
        L["Standard Library Path"]
        A["Target Architecture"]
    end 

    subgraph "Code Entity / Config Module"
        VERSION["Config.version"]
        LIBDIR["Config.standard_library"]
        ARCH["Config.architecture"]
    end

    V -->|maps to| VERSION
    L -->|maps to| LIBDIR
    A -->|maps to| ARCH
```

Example configured values:

- `Config.version` = `"5.6.0+dev0"`
- `Config.architecture` = `"amd64", "arm64", ...`
- `Config.standard_library` = path to the installed stdlib directory, based on prefix

Sources:  
- [utils/config.mli:1-30]()  
- [Makefile:63-66]()  
- [.depend:60-64]()

## Bootstrapping Process

OCaml's build process is a multi-stage bootstrap that utilizes a previously built OCaml compiler to build the next one. The compiled OCaml bytecode compiler `boot/ocamlc` is used during the coldstart phase to compile foundational modules such as those under `utils/`.

### Bootstrapping flow diagram

```mermaid
flowchart TD
    BOOT_OCAMLC["boot/ocamlc executable"]
    UTILS["utils/*.ml modules"]
    PARSING["parsing/*.ml modules"]
    TYPING["typing/*.ml modules"]
    COMPILER_BIN["ocamlc (compiler binary)"]

    BOOT_OCAMLC -->|Compiles| UTILS
    UTILS -->|Compiles| PARSING
    PARSING -->|Compiles| TYPING
    TYPING -->|Compiles| COMPILER_BIN
    COMPILER_BIN -->|Compiles| STDLIB["stdlib/*.ml (standard library)"]
```

- The `Makefile` arranges these dependencies, ensuring that initial compilation is done with `boot/ocamlc`.
- Later stages use the freshly compiled compiler binary to build more complex components.

Sources:  
- [Makefile:34-41]()  
- [stdlib/Makefile:29-40]()  
- [boot/ocamlc:1-30]()

## Build Targets and Platform Adaptation

The build system supports multiple platforms (Unix variants, Windows) and toolchains (GCC, MSVC). Platform-specific options, flags, and file suffixes are configured at the `configure` stage and recorded in configuration headers.

### Key Build Variables from Configure

| Variable | Purpose | Source Reference |
| -------- | ------- | ---------------- |
| `CC` | C compiler for runtime and stubs | [Makefile.build_config.in:75]() |
| `OC_CFLAGS` | C compiler flags for OCaml runtime | [Makefile.build_config.in:98]() |
| `MKEXE` | Command template to build executables | [configure.ac:195]() |
| `ARCH` | Target machine architecture | [configure.ac:172]() |

### Standard Library Compilation Choices

- The `stdlib/Makefile` selects a compiler (`CAMLC`) based on build stage:
  - During coldstart: uses `boot/ocamlc`
  - Later stages: uses the newly compiled `ocamlc`
- This is controlled by the `USE_BOOT_OCAMLC` variable.

Sources:  
- [stdlib/Makefile:42-46]()  
- [stdlib/Makefile:133-138]()

## Platform-Specific Build Paths and Reproducibility

To improve build reproducibility and remove deterministic path dependencies from compiled artifacts (like debug info), OCaml supports a *Build Path Prefix Map*.

- Configurable path remappings strip off or substitute absolute build paths.
- This is controlled by options set in the `configure` script and affects compilation flags.

Sources:  
- [Makefile.build_config.in:89-96]()  
- [Makefile:65-66]()  
- [.depend:11-15]()

## Troubleshooting Configuration

If configuration or build fails, the following files provide diagnostic information:

| File | Description |
|-------|-------------|
| `config.log` | Detailed log of all tests run by the `configure` script, including compiler checks and environment probes. |
| `Makefile.config` | Contains variables generated by `configure` for the build system. |
| `utils/config.ml` | Generated OCaml module holding configuration constants used by the compiler. |

Sources:  
- [Makefile.build_config.in:1-20]()  
- [configure.ac:125-153]()

---

This page detailed the internal configuration and setup system of the OCaml compiler repository. It bridges the natural language descriptions of configuration steps with concrete code entities and file artifacts involved in bootstrapping and building the compiler across platforms.

# END

Sources:  
- [configure:1-100]()  
- [configure.ac:16-54]()  
- [configure.ac:137-152]()  
- [utils/config.mli:1-30]()  
- [Makefile:34-46]()  
- [stdlib/Makefile:29-40]()  
- [boot/ocamlc:1-30]()  
- [Makefile.build_config.in:75-105]()  
- [.depend:11-15]()

---

# Page: Dependency Management

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asmcomp/dune](asmcomp/dune)
- [build-aux/Makefile](build-aux/Makefile)
- [build-aux/dune](build-aux/dune)
- [bytecomp/dune](bytecomp/dune)
- [debugger/dune](debugger/dune)
- [driver/compile.ml](driver/compile.ml)
- [driver/compile.mli](driver/compile.mli)
- [driver/compile_common.ml](driver/compile_common.ml)
- [driver/compile_common.mli](driver/compile_common.mli)
- [driver/errors.ml](driver/errors.ml)
- [driver/makedepend.ml](driver/makedepend.ml)
- [driver/optcompile.ml](driver/optcompile.ml)
- [driver/optcompile.mli](driver/optcompile.mli)
- [driver/opterrors.ml](driver/opterrors.ml)
- [driver/pparse.ml](driver/pparse.ml)
- [driver/pparse.mli](driver/pparse.mli)
- [dune](dune)
- [dune-project](dune-project)
- [manual/src/cmds/ocamldoc.etex](manual/src/cmds/ocamldoc.etex)
- [ocamldoc/dune](ocamldoc/dune)
- [ocamldoc/odoc_analyse.ml](ocamldoc/odoc_analyse.ml)
- [ocamltest/dune](ocamltest/dune)
- [otherlibs/dynlink/dune](otherlibs/dynlink/dune)
- [otherlibs/str/dune](otherlibs/str/dune)
- [otherlibs/unix/dune](otherlibs/unix/dune)
- [parsing/ast_iterator.ml](parsing/ast_iterator.ml)
- [parsing/depend.ml](parsing/depend.ml)
- [parsing/depend.mli](parsing/depend.mli)
- [runtime/dune](runtime/dune)
- [runtime/gen_primitives.sh](runtime/gen_primitives.sh)
- [runtime/ints.c](runtime/ints.c)
- [stdlib/Compflags](stdlib/Compflags)
- [stdlib/dune](stdlib/dune)
- [stdlib/dune_support/dune](stdlib/dune_support/dune)
- [stdlib/dune_support/new_predef_types.mli](stdlib/dune_support/new_predef_types.mli)
- [tools/dune](tools/dune)
- [tools/ocamldep.ml](tools/ocamldep.ml)
- [toplevel/dune](toplevel/dune)
- [typing/printtyped.mli](typing/printtyped.mli)
- [utils/domainstate.ml.c](utils/domainstate.ml.c)
- [utils/domainstate.mli.c](utils/domainstate.mli.c)
- [utils/dune](utils/dune)
- [utils/load_path.ml](utils/load_path.ml)
- [utils/load_path.mli](utils/load_path.mli)

</details>



## Purpose and Scope

This document explains the dependency management system in the OCaml codebase. It covers how dependencies between OCaml source files (`.ml` and `.mli`) and compiled artifacts (`.cmo`, `.cmi`, `.cmx`) are tracked and resolved, focusing on the `ocamldep` tool, the internal `Load_path` system for module resolution, and integration with the Dune build system.

## Overview of OCaml Dependency Management

OCaml maintains a rigorous dependency tracking mechanism that allows recompilation of source files in the correct order when dependencies change. The relationships among interfaces (`.mli`), implementations (`.ml`), and compiled files (`.cmi`, `.cmo`, `.cmx`) form the basis of this system.

### Dependency Flow

```mermaid
flowchart TB
    subgraph "Source Files"
        mli["Module.mli<br>(Interface)"]
        ml["Module.ml<br>(Implementation)"]
    end
    
    subgraph "Compiled Files"
        cmi["Module.cmi<br>(Compiled Interface)"]
        cmo["Module.cmo<br>(Bytecode Object)"]
        cmx["Module.cmx<br>(Native Object)"]
    end
    
    mli -->|"ocamlc -c"| cmi
    ml -->|"ocamlc -c"| cmo
    ml -->|"ocamlopt -c"| cmx
    cmi --> cmo
    cmi --> cmx
    
    subgraph "Dependency Tracking"
        depend_ml["parsing/depend.ml<br>AST Module Dependency Analysis"]
        makedepend_ml["driver/makedepend.ml<br>Filesystem & Output Logic"]
        load_path["utils/load_path.ml<br>Module Search Path"]
    end
    
    ml --> depend_ml
    mli --> depend_ml
    depend_ml --> makedepend_ml
    makedepend_ml --> load_path
    makedepend_ml --> output["Makefile-compatible Dependency Output / stdout"]
```

Sources: [parsing/depend.ml:1-20](), [driver/makedepend.ml:1-16](), [utils/load_path.ml:1-23]()

## The Dependency Tool: `ocamldep`

`ocamldep` is the primary tool that analyzes OCaml source files to extract dependencies. It is implemented mainly in `driver/makedepend.ml` and relies on syntactic analysis in `parsing/depend.ml`.

### Key Components

1. **AST Traversal and Dependency Extraction**  
   The `Depend` module in `parsing/depend.ml` traverses the abstract syntax tree (AST) from OCaml source files to identify module references and dependencies. It inspects `open` statements and other module references to build a set of dependencies. The mapping is from syntactic constructs to module names resolved in the build [parsing/depend.ml:16-100]().

2. **Module Resolution and Bound Variables**  
   To discriminate local from external modules, `Depend` maintains a `map_tree` (a nested map/tree of bound modules and their submodules). This tree supports lookup of free modules that need to be included in the dependency list [parsing/depend.ml:25-78]().

3. **Filesystem and Format Handling**  
   The `Makedepend` module (`driver/makedepend.ml`) interfaces with the filesystem and manages how dependencies are output, either for Makefiles or other formats. It uses the `Load_path` module to resolve files by module names, accounting for `-I` directories and file existence for `.ml` or `.mli` [driver/makedepend.ml:39-160]().

### Dataflow in ocamldep

```mermaid
graph TD
    subgraph "AST Dependency Extraction (parsing/depend.ml)"
        add_path["Depend.add_path"]
        lookup_free["Depend.lookup_free"]
        open_module["Depend.open_module"]
        add_names["Depend.add_names to free_structure_names"]
    end
    
    add_path --> lookup_free
    lookup_free -- unbound --> add_names
    open_module --> add_names
    
    subgraph "Dependency Output (driver/makedepend.ml)"
        find_module["find_module_in_load_path"]
        print_deps["print_dependencies"]
        load_path_module["Load_path Module (utils/load_path.ml)"]
    end
    
    add_names --> find_module
    find_module --> load_path_module
    find_module --> print_deps
```

Sources: [parsing/depend.ml:25-78](), [driver/makedepend.ml:100-160](), [utils/load_path.ml:1-66]()

## Load Path Management

The `Load_path` system (`utils/load_path.ml`) is crucial for resolving module names to actual source files in the filesystem, supporting include directory management, and automatic library inclusion.

### Key Concepts

- **Directories and Visibility**  
  Load paths are organized as a list of tuples `(dir, contents)` where `contents` is the cached directory entries. Directories could be `visible` or `hidden`, affecting module lookup priority.

- **Module Registry**  
  The system maintains a map from basenames (e.g., `"List"`) to resolved absolute file paths, aiding fast resolution.

- **Initialization**  
  `Load_path.init` resets and populates the load path with visible and hidden directories, based on OCaml’s standard library and additional `-I` options [utils/load_path.ml:120-126]().

- **File Resolution**  
  When asked for a basename, the `Load_path.find` algorithm searches through visible directories first, then fallback to hidden directories, returning the resolved path if found [utils/load_path.ml:184-198]().

- **Automatic `+otherlibs` Inclusion**  
  `Load_path` also provides facilities to automatically include standard libraries like `+unix` if indirectly referenced during compilation [utils/load_path.ml:200-210]().

Sources: [utils/load_path.ml:28-66](), [utils/load_path.ml:120-126](), [utils/load_path.mli:90-100]()

## Dune Build Integration

The OCaml codebase's build process is managed via Dune, which organizes compilation into libraries and executables with explicit module listings and dependency declarations.

### Compiler Libraries

The OCaml compiler is split logically into several internal Dune libraries:

| Library Name      | Description                           | Key Modules Location          |
|-------------------|-----------------------------------|------------------------------|
| `ocamlcommon`     | Frontend, parsing, typing, utilities | parsing/, typing/, utils/    |
| `ocamlbytecomp`   | Bytecode compilation backend         | bytecomp/, driver/           |
| `ocamlmiddleend`  | Flambda and middle-end optimizations | middle_end/, middle_end/flambda/ |
| `ocamloptcomp`    | Native code backend                   | asmcomp/, driver/optcompile.ml |

This modularization encourages clear separation of concerns with dependencies specified explicitly via Dune. For example, `ocamloptcomp` depends on `ocamlmiddleend`.

### Module and File Selection

Dune uses the `(copy_files# ...)` stanza to gather `.ml` and `.mli` files from multiple directories such as `utils/`, `parsing/`, `typing/` to form the build context for internal libraries [dune:23-35](). 

Preprocessing steps, such as running `expand_module_aliases.awk` via flags in the standard library Dune file, ensure proper alias expansion for compilation [stdlib/dune:24-29]().

### Special Handling for Standard Library

The standard library's build uses specific compilation flags (e.g., `-nopervasives -no-alias-deps`) to avoid circular dependencies during bootstrap, and selective inlining behaviors are specified for certain modules [stdlib/Compflags:18-40]().

Sources: [dune:36-174](), [stdlib/dune:15-29](), [stdlib/Compflags:1-40]()

## Dependency Analysis Implementation Details

### `Makedepend` Module

`Makedepend` drives the dependency extraction and printing for the `ocamldep` tool.

- **Load Path Management**  
  Maintains the `load_path` variable, a list of `(directory, directory_contents)` tuples, with caching of directory reads to minimize system calls [driver/makedepend.ml:39-81]().
  
- **Suffix and File Kinds**  
  Supports synonyms for `.ml` and `.mli` suffixes configurable at runtime [driver/makedepend.ml:23-38]().

- **Module Resolution**  
  The function `find_module_in_load_path` attempts to locate the physical file for a given module by searching through all relevant directories and suffixes. It returns the corresponding `.ml` or `.mli` file path as needed [driver/makedepend.ml:100-115]().
  
- **Dependency Targets**  
  Given a module name and target kind (`ML` or `MLI`), the function `find_dependency` determines the appropriate dependencies on `.cmi`, `.cmo`, or `.cmx` files based on filesystem presence and build mode flags (`bytecode_only`, `native_only`, `all_dependencies`) [driver/makedepend.ml:117-161]().

### Dependency Output Formatting

- `print_dependencies` emits Make-compatible dependency rules, handling line continuations, spacing, and file path sanitization (e.g., backslash escaping spaces on Windows) [driver/makedepend.ml:164-215]().

- The output adapts to options like printing all dependencies, one-line formatting, or raw dependency lists.

### Error Handling and Diagnostics

The `Error_occurred` module tracks errors during dependency extraction to provide feedback without crashing the entire build system [driver/makedepend.ml:44-53](). 

Sources: [driver/makedepend.ml:23-62](), [driver/makedepend.ml:100-161](), [driver/makedepend.ml:164-215]()

---

# Summary Diagrams Connecting Natural Language Concepts to Code Entities

## Diagram 1: Tools and Modules Involved in Dependency Extraction and Resolution

```mermaid
graph LR
    A["ocamldep (driver/makedepend.ml)"]
    B["Dependency Analysis (parsing/depend.ml)"]
    C["Load Path Management (utils/load_path.ml)"]
    D["Makefile Dependency Output (driver/makedepend.ml)"]
    
    A --> B
    B --> C
    A --> D
    D --> C
```

## Diagram 2: Build System Integration with Dependency Management

```mermaid
graph LR
    Dune["Dune Build System (dune files)"]
    CompilerLibs["Compiler Libraries: ocamlcommon, ocamlbytecomp, ..."]
    StdLib["Standard Library Build (stdlib/dune, Compflags)"]
    DependencyTool["ocamldep Tool (driver/makedepend.ml)"]
    
    Dune --> CompilerLibs
    CompilerLibs --> DependencyTool
    StdLib --> DependencyTool
    Dune -.-> DependencyTool
```

---

# Notes

- Dependency analysis is tightly integrated with the OCaml compiler frontend, utilizing the typed and parsed AST structures.
- The `Load_path` module ensures consistent resolution of module names to files, respecting user and system include paths.
- Dune facilitates dependency tracking at the build level by explicitly declaring library boundaries and module sets.
- The `ocamldep` tool output is essential for external build systems, although the OCaml repository itself relies on Dune for internal builds.

---

Sources:
- [parsing/depend.ml:1-100]()
- [driver/makedepend.ml:1-215]()
- [utils/load_path.ml:1-66]()
- [utils/load_path.mli:90-100]()
- [dune:15-174]()
- [stdlib/dune:15-29]()
- [stdlib/Compflags:1-40]()

---

# Page: Library Building

# Library Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.depend](.depend)
- [Changes](Changes)
- [Makefile](Makefile)
- [Makefile.build_config.in](Makefile.build_config.in)
- [Makefile.common](Makefile.common)
- [Makefile.config.in](Makefile.config.in)
- [VERSION](VERSION)
- [aclocal.m4](aclocal.m4)
- [boot/ocamlc](boot/ocamlc)
- [boot/ocamllex](boot/ocamllex)
- [build-aux/ax_check_compile_flag.m4](build-aux/ax_check_compile_flag.m4)
- [build-aux/ocaml_version.m4](build-aux/ocaml_version.m4)
- [configure](configure)
- [configure.ac](configure.ac)
- [manual/src/library/stdlib-blurb.etex](manual/src/library/stdlib-blurb.etex)
- [manual/tests/README.md](manual/tests/README.md)
- [manual/tests/check-stdlib-modules](manual/tests/check-stdlib-modules)
- [ocaml-variants.opam](ocaml-variants.opam)
- [otherlibs/Makefile.otherlibs.common](otherlibs/Makefile.otherlibs.common)
- [otherlibs/str/.depend](otherlibs/str/.depend)
- [otherlibs/str/Makefile](otherlibs/str/Makefile)
- [otherlibs/systhreads/.depend](otherlibs/systhreads/.depend)
- [otherlibs/systhreads/Makefile](otherlibs/systhreads/Makefile)
- [otherlibs/unix/.depend](otherlibs/unix/.depend)
- [otherlibs/unix/Makefile](otherlibs/unix/Makefile)
- [otherlibs/unix/unix.mli](otherlibs/unix/unix.mli)
- [otherlibs/unix/unixLabels.mli](otherlibs/unix/unixLabels.mli)
- [runtime/caml/m.h.in](runtime/caml/m.h.in)
- [runtime/caml/s.h.in](runtime/caml/s.h.in)
- [stdlib/.depend](stdlib/.depend)
- [stdlib/Makefile](stdlib/Makefile)
- [stdlib/StdlibModules](stdlib/StdlibModules)
- [stdlib/dynarray.ml](stdlib/dynarray.ml)
- [stdlib/dynarray.mli](stdlib/dynarray.mli)
- [stdlib/filename.ml](stdlib/filename.ml)
- [stdlib/filename.mli](stdlib/filename.mli)
- [stdlib/std_exit.mli](stdlib/std_exit.mli)
- [stdlib/stdlib.ml](stdlib/stdlib.ml)
- [stdlib/stdlib.mli](stdlib/stdlib.mli)
- [stdlib/sys.ml.in](stdlib/sys.ml.in)
- [stdlib/sys.mli](stdlib/sys.mli)
- [testsuite/tests/lib-dynarray/heap_sort.ml](testsuite/tests/lib-dynarray/heap_sort.ml)
- [testsuite/tests/lib-dynarray/test.ml](testsuite/tests/lib-dynarray/test.ml)
- [testsuite/tests/lib-sys/signal.ml](testsuite/tests/lib-sys/signal.ml)
- [testsuite/tests/lib-sys/signal.reference](testsuite/tests/lib-sys/signal.reference)
- [utils/config.common.ml.in](utils/config.common.ml.in)
- [utils/config.fixed.ml](utils/config.fixed.ml)
- [utils/config.generated.ml.in](utils/config.generated.ml.in)
- [utils/config.mli](utils/config.mli)

</details>



This document details the process by which OCaml libraries are built, focusing on the standard library and other bundled libraries such as threads, str, and unix. It explains the bootstrapping stages of the compiler and standard library, the specialized indexing and dependency tracking used during builds, and the build infrastructure for the other libraries housed in `otherlibs/`.

For broader context, see related pages on [Configuration and Setup](#4.1) and [Dependency Management](#4.2).

---

## Overview of the Library Building Process

Library building is an essential part of the OCaml build pipeline. OCaml's libraries are built in multiple stages that reflect the compiler bootstrapping phases:

- **Standard library** compiled early for integration with the compiler
- **Other libraries** (`otherlibs/`), including threads, unix, str, etc., built after the standard library is bootstrapped

The build system uses specialized makefiles and scripts to ensure precise dependency management and correct integration of libraries with the compiler runtime and tooling.

### High-Level Build Flow

```mermaid
flowchart TD
    configure["./configure\n(Configure Script)"]
    stdlib["Build Standard Library\n(stdlib/)"]
    otherlibs["Build Other Libraries\n(otherlibs/)"]
    install["Install Libraries"]

    configure --> stdlib
    stdlib --> otherlibs
    otherlibs --> install
```

Sources: [configure:1-57](), [Makefile:15-29](), [stdlib/Makefile:1-40]()

---

## Bootstrapping and Build Stages

Building OCaml libraries fits into an overarching bootstrap process designed to avoid circular dependencies and ensure correct compiler invocation.

### Bootstrap Build Stages

```mermaid
flowchart TD
    bootstrap["boot/ocamlc\n(Bootstrap Compiler)"]
    stdlib1["Initial Standard Library\n(Coldstart Phase)"]
    compiler["ocamlc\n(New Compiler)"]
    stdlib2["Final Standard Library\n(Coreall Phase)"]
    otherlibs["Build Other Libraries\n(otherlibs/)"]

    bootstrap --> stdlib1
    stdlib1 --> compiler
    compiler --> stdlib2
    stdlib2 --> otherlibs

    subgraph Coldstart
        bootstrap
        stdlib1
    end
    subgraph Compiler_Building
        compiler
    end
    subgraph Library_Building
        stdlib2
        otherlibs
    end
```

- **Coldstart phase**: Builds the initial standard library using the prebuilt `boot/ocamlc` compiler. This compiler runs on `boot/ocamlrun` (the bootstrap bytecode interpreter).
- **Coreall phase**: The newly built `ocamlc` is used to rebuild a more complete standard library, running again on the bootstrap `ocamlrun`.
- **Library building phase**: After bootstrapping the standard library and compiler, the other libraries are built using the final compiler and runtime.

This staged process avoids circular dependency problems between the compiler and its libraries and ensures correct versioning and flags are applied consistently.

Sources: [stdlib/Makefile:29-40](), [Makefile:21-27](), [boot/ocamlc:1-20](), [boot/ocamllex:1-20]()

---

## Standard Library Building

The standard library resides in the `stdlib/` directory. Its build process is complex due to:

- Compiler bootstrapping requirements
- The need for special dependency and compilation flags
- Supporting both bytecode and native compilation targets

### Standard Library Compilation Flow

```mermaid
flowchart TD
    source["stdlib Source Files\n(stdlib/*.ml, *.mli)"]
    interfaces["Compile Interfaces\n(*.cmi)"]
    bytecode["Compile Bytecode Objects\n(*.cmo)"]
    bytecode_archive["Create Bytecode Archive\n(stdlib.cma)"]
    native["Compile Native Objects\n(*.cmx)"]
    native_archive["Create Native Archive\n(stdlib.cmxa)"]
    std_exit_b["std_exit.cmo"]
    std_exit_n["std_exit.cmx"]

    source --> interfaces
    interfaces --> bytecode
    bytecode --> bytecode_archive
    interfaces --> native
    native --> native_archive
    bytecode_archive --> std_exit_b
    native_archive --> std_exit_n
```

Key points:

- Bytecode `.cmo` and native `.cmx` files are built from the same source files with distinct compiler invocations.
- The archives `stdlib.cma` (bytecode) and `stdlib.cmxa` (native) are collections of compiled modules.
- The terminating `std_exit` module is compiled separately and linked into the final library files.
- Compilation flags like `-nostdlib`, `-absname`, and strict warnings are used during build.
- The compiler executables used vary with build phase:

| Build Phase          | Compiler (`CAMLC`)              | Runtime Interpreter (`OCAMLRUN`)             |
|----------------------|--------------------------------|----------------------------------------------|
| Coldstart            | `../boot/ocamlc`                | `../boot/ocamlrun`                            |
| Coreall (via library) | `../ocamlc`                    | `../boot/ocamlrun`                            |
| Coreboot (cross)     | `../ocamlc`                    | `../runtime/ocamlrun`                         |

- Whether to use the bootstrap compiler or built compiler is controlled by `USE_BOOT_OCAMLC`.

Modules compiled in the library are declared in `stdlib/StdlibModules`.

Sources: [stdlib/Makefile:29-59](), [stdlib/Makefile:133-175]()

---

## Building Other Libraries (otherlibs)

The `otherlibs/` directory contains additional libraries distributed with OCaml, such as:

- `unix` — Unix system interface
- `str` — Regular expressions
- `systhreads` — POSIX threads for OCaml
- `dynlink` — Dynamic loading support

### Other Libraries Build Flow

```mermaid
flowchart TD
    stubs_c["st_stubs.c\n(C source)"] --> stubs_o["st_stubs.o\n(C object)"]
    stubs_o --> mklib["ocamlmklib (tool)"]
    ml_source["thread.ml (ML source)"] --> ml_obj["thread.cmo/cmx (ML object)"]
    ml_obj --> mklib

    mklib --> cma["threads.cma (bytecode archive)"]
    mklib --> cmxa["threads.cmxa (native archive)"]
    mklib --> dll["dllthreads.so/dll (shared library)"]
```

### Special Cases and Details:

- Libraries with C stubs (like `systhreads`) compile their C sources twice: once for bytecode `.b.o` and once for native `.n.o` objects due to runtime differences.
- The `ocamlmklib` tool is used to create `.cma`, `.cmxa`, and DLL/shared libraries from compiled objects and C stubs.
- `systhreads` explicitly adds a dependency on the `unix` library via `LIBS = $(STDLIBFLAGS) -I $(ROOTDIR)/otherlibs/unix`.
  
| Library    | Directory               | Purpose                | Makefile Reference              |
|------------|-------------------------|------------------------|--------------------------------|
| Unix       | `otherlibs/unix`         | OS interface            | [Makefile:40]()                |
| Systhreads | `otherlibs/systhreads`   | POSIX threads support   | [otherlibs/systhreads/Makefile:42-80]() |
| Str        | `otherlibs/str`          | Regex engine            | [Makefile:40]()                |
| Dynlink    | `otherlibs/dynlink`      | Dynamic linking support | [Makefile:35]()                |

Sources: [otherlibs/systhreads/Makefile:42-64](), [otherlibs/systhreads/Makefile:86-92](), [Makefile:37-41]()

---

## Library Dependency Management

Accurate dependency tracking is critical to ensure libraries are built in the correct order. OCaml uses `.depend` files generated by `ocamlc -depend`.

### Dependency Relationships Between Libraries

```mermaid
flowchart TD
    Stdlib["Stdlib\n(stdlib.cma)"] --> Unix["Unix\n(otherlibs/unix/unix.cma)"]
    Unix --> Threads["Systhreads\n(otherlibs/systhreads/threads.cma)"]
    Stdlib --> Str["Str\n(otherlibs/str/str.cma)"]
```

- `systhreads` relies on `unix`, so the `unix` directory is included in compilation paths.
- `.depend` files specify dependencies at the module level and the Makefiles include them to drive incremental builds.

Sources: [stdlib/.depend:1-20](), [otherlibs/systhreads/Makefile:25-28](), [Makefile:57]()

---

## Installation of Libraries

Installation procedures copy the built artifacts to specific output directories, differentiated by library type and platform:

| Artifact               | Target Directory           | Install Path Variable           |
|------------------------|----------------------------|--------------------------------|
| Bytecode archives (.cma, .cmi) | `lib`                      | `INSTALL_LIBDIR`                |
| Native archives (.cmxa, .a)      | `lib`                      | `INSTALL_LIBDIR`                |
| Shared objects (.so, .dll)       | `stublibs`                 | `INSTALL_STUBLIBDIR`            |
| Headers (.h)                    | `lib/caml`                 | `INSTALL_LIBDIR_CAML`           |

Installation uses macros defined in `Makefile.common` for portability and correctness.

- For example, `systhreads` installs its DLL to `stublibs` and other compiled files to the `threads` subdirectory in `lib`.
- Standard library installs archives, interface files, and optionally sources if `INSTALL_SOURCE_ARTIFACTS` is enabled.

Sources: [Makefile.common:96-111](), [stdlib/Makefile:72-79](), [otherlibs/systhreads/Makefile:115-130]()

---

## Build Configuration Specific to Libraries

The build configuration (detected by `configure`) controls which libraries are built based on platform, options, and capabilities:

| Config Variable       | Effect                                  | Relevant Source        |
|----------------------|-----------------------------------------|------------------------|
| `systhread_support`  | Enables building `otherlibs/systhreads` | [configure.ac:186]()   |
| `lib_dynlink`        | Controls building `dynlink`              | [configure.ac:97]()    |
| `INSTALL_SOURCE_ARTIFACTS` | Whether to install `.ml` and `.cmt` files | [stdlib/Makefile:76]() |
| `FLAMBDA`            | If `true`, applies `-O3` optimization to library compilations | [stdlib/Makefile:50-52]() |

Sources: [configure.ac:97-101](), [configure.ac:186](), [stdlib/Makefile:50-52]()

---

# Summary Diagrams Bridging Conceptual to Code Entities

### 1. Standard Library Build with Compiler Entities

```mermaid
flowchart TD
    src["stdlib/*.ml, *.mli"]
    cmi["Interface Files (*.cmi)"]
    cmo["Bytecode Objects (*.cmo)"]
    cma["Bytecode Archive stdlib.cma"]
    cmx["Native Objects (*.cmx)"]
    cmxa["Native Archive stdlib.cmxa"]
    std_exit_cmo["std_exit.cmo"]
    std_exit_cmx["std_exit.cmx"]
    boot_ocamlc["boot/ocamlc"]
    ocamlc["ocamlc"]
    ocamlrun_boot["boot/ocamlrun"]
    ocamlrun_runtime["runtime/ocamlrun"]

    src --> cmi
    cmi --> cmo
    cmi --> cmx
    cmo --> cma
    cmx --> cmxa
    cma --> std_exit_cmo
    cmxa --> std_exit_cmx
    boot_ocamlc --> cmo
    ocamlc --> cmx
    boot_ocamlc --> ocamlrun_boot
    ocamlc --> ocamlrun_runtime
```

Explanation:

- `boot/ocamlc` compiles bytecode objects during coldstart phase.
- `ocamlc` compiles native code in later phases.
- Runtime switch from `boot/ocamlrun` to `runtime/ocamlrun` after cross compiling.
- `std_exit` modules finalize the runtime linking interface.

---

### 2. Otherlibs Build and Dependencies

```mermaid
flowchart TD
    ocamlmklib["tools/ocamlmklib"]
    c_src["C stubs (e.g., st_stubs.c)"]
    c_obj_b["st_stubs.b.o (bytecode)"]
    c_obj_n["st_stubs.n.o (native)"]
    ml_src["ML source files (thread.ml, etc.)"]
    ml_obj_b["ML bytecode objects (*.cmo)"]
    ml_obj_n["ML native objects (*.cmx)"]
    cma[".cma (bytecode archive)"]
    cmxa[".cmxa (native archive)"]
    dll["Shared libraries (dllthreads.so, dll)"]
    unix["otherlibs/unix (dependency)"]

    c_src --> c_obj_b
    c_src --> c_obj_n
    ml_src --> ml_obj_b
    ml_src --> ml_obj_n
    c_obj_b --> ocamlmklib
    c_obj_n --> ocamlmklib
    ml_obj_b --> ocamlmklib
    ml_obj_n --> ocamlmklib
    ocamlmklib --> cma
    ocamlmklib --> cmxa
    ocamlmklib --> dll
    unix --> ml_src
```

Explanation:

- `systhreads` and similar libraries compile C code twice for bytecode and native runtimes.
- `ocamlmklib` combines compiled objects into library archives and DLLs.
- Otherlibs may depend on the Unix library for system interfaces, reflected by the inclusion paths and dependencies.

---


# References

- [compile bootstrap process and library building](stdlib/Makefile:29-46)  
- [standard library modules and compilation flags](stdlib/Makefile:32-59)  
- [otherlibs/systhreads Makefile and build rules](otherlibs/systhreads/Makefile:25-80)  
- [Makefile dependency and library inclusion](Makefile:37-41, 57)  
- [configure.ac - library related configuration variables](configure.ac:90-200)  
- [boot/ocamlc and boot/ocamllex](boot/ocamlc:1-20, boot/ocamllex:1-20)  
- [Makefile.common - install macros and platform-specific logic](Makefile.common:90-115)  

---

This page is a leaf node and concludes the detail of OCaml's library building mechanism. For further understanding of the entire OCaml build system, consult related sections on configuration and dependency management.

---

# Page: CI and Release Infrastructure

# CI and Release Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-cross.yml](.github/workflows/build-cross.yml)
- [.github/workflows/build-msvc.yml](.github/workflows/build-msvc.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/hygiene.yml](.github/workflows/hygiene.yml)
- [.github/workflows/multicoretests.yml](.github/workflows/multicoretests.yml)
- [.github/workflows/parsetree-change.yml](.github/workflows/parsetree-change.yml)
- [.github/workflows/tsan.yml](.github/workflows/tsan.yml)
- [.gitmodules](.gitmodules)
- [appveyor.yml](appveyor.yml)
- [asmcomp/stackframegen.ml](asmcomp/stackframegen.ml)
- [ocamltest/actions_helpers.ml](ocamltest/actions_helpers.ml)
- [ocamltest/builtin_actions.ml](ocamltest/builtin_actions.ml)
- [ocamltest/builtin_actions.mli](ocamltest/builtin_actions.mli)
- [ocamltest/builtin_variables.ml](ocamltest/builtin_variables.ml)
- [ocamltest/builtin_variables.mli](ocamltest/builtin_variables.mli)
- [ocamltest/filecompare.ml](ocamltest/filecompare.ml)
- [ocamltest/filecompare.mli](ocamltest/filecompare.mli)
- [ocamltest/main.ml](ocamltest/main.ml)
- [ocamltest/ocaml_actions.ml](ocamltest/ocaml_actions.ml)
- [ocamltest/ocaml_commands.ml](ocamltest/ocaml_commands.ml)
- [ocamltest/ocaml_commands.mli](ocamltest/ocaml_commands.mli)
- [ocamltest/ocaml_directories.ml](ocamltest/ocaml_directories.ml)
- [ocamltest/ocaml_directories.mli](ocamltest/ocaml_directories.mli)
- [ocamltest/ocaml_files.ml](ocamltest/ocaml_files.ml)
- [ocamltest/ocaml_files.mli](ocamltest/ocaml_files.mli)
- [ocamltest/ocaml_flags.ml](ocamltest/ocaml_flags.ml)
- [ocamltest/ocaml_flags.mli](ocamltest/ocaml_flags.mli)
- [ocamltest/ocaml_variables.ml](ocamltest/ocaml_variables.ml)
- [ocamltest/ocaml_variables.mli](ocamltest/ocaml_variables.mli)
- [ocamltest/ocamltest_config.ml.in](ocamltest/ocamltest_config.ml.in)
- [ocamltest/ocamltest_config.mli](ocamltest/ocamltest_config.mli)
- [ocamltest/ocamltest_stdlib.ml](ocamltest/ocamltest_stdlib.ml)
- [ocamltest/ocamltest_stdlib.mli](ocamltest/ocamltest_stdlib.mli)
- [ocamltest/ocamltest_unix.mli](ocamltest/ocamltest_unix.mli)
- [ocamltest/ocamltest_unix_dummy.ml](ocamltest/ocamltest_unix_dummy.ml)
- [ocamltest/ocamltest_unix_real.ml](ocamltest/ocamltest_unix_real.ml)
- [ocamltest/options.ml](ocamltest/options.ml)
- [ocamltest/options.mli](ocamltest/options.mli)
- [release-info/News](release-info/News)
- [release-info/calendar.md](release-info/calendar.md)
- [release-info/howto.md](release-info/howto.md)
- [release-info/introduction.md](release-info/introduction.md)
- [release-info/markdown-add-pr-links.sh](release-info/markdown-add-pr-links.sh)
- [release-info/templates/beta.md](release-info/templates/beta.md)
- [release-info/templates/production.md](release-info/templates/production.md)
- [release-info/templates/rc.md](release-info/templates/rc.md)
- [testsuite/tests/lib-runtime-events/test_create_cursor_failures.ml](testsuite/tests/lib-runtime-events/test_create_cursor_failures.ml)
- [testsuite/tests/lib-runtime-events/test_create_cursor_failures.reference](testsuite/tests/lib-runtime-events/test_create_cursor_failures.reference)
- [testsuite/tests/lib-unix/unix-sockaddr/sockaddr_cxx.ml](testsuite/tests/lib-unix/unix-sockaddr/sockaddr_cxx.ml)
- [testsuite/tests/regression/pr9853/compaction_corner_case.ml](testsuite/tests/regression/pr9853/compaction_corner_case.ml)
- [testsuite/tests/regression/pr9853/compaction_corner_case.reference](testsuite/tests/regression/pr9853/compaction_corner_case.reference)
- [tools/autogen](tools/autogen)
- [tools/ci/actions/check-changes-modified.sh](tools/ci/actions/check-changes-modified.sh)
- [tools/ci/actions/check-configure.sh](tools/ci/actions/check-configure.sh)
- [tools/ci/actions/check-manual-modified.sh](tools/ci/actions/check-manual-modified.sh)
- [tools/ci/actions/check-typo.sh](tools/ci/actions/check-typo.sh)
- [tools/ci/actions/deepen-fetch.sh](tools/ci/actions/deepen-fetch.sh)
- [tools/ci/actions/multicoretests.sh](tools/ci/actions/multicoretests.sh)
- [tools/ci/actions/runner.sh](tools/ci/actions/runner.sh)
- [tools/ci/appveyor/appveyor_build.cmd](tools/ci/appveyor/appveyor_build.cmd)
- [tools/ci/appveyor/appveyor_build.sh](tools/ci/appveyor/appveyor_build.sh)
- [tools/ci/inria/README.md](tools/ci/inria/README.md)
- [tools/ci/inria/Risc-V/Jenkinsfile](tools/ci/inria/Risc-V/Jenkinsfile)
- [tools/ci/inria/bootstrap/Jenkinsfile](tools/ci/inria/bootstrap/Jenkinsfile)
- [tools/ci/inria/bootstrap/remove-sinh-primitive.patch](tools/ci/inria/bootstrap/remove-sinh-primitive.patch)
- [tools/ci/inria/bootstrap/script](tools/ci/inria/bootstrap/script)
- [tools/ci/inria/check-typo/Jenkinsfile](tools/ci/inria/check-typo/Jenkinsfile)
- [tools/ci/inria/dune-build/Jenkinsfile](tools/ci/inria/dune-build/Jenkinsfile)
- [tools/ci/inria/dune-build/script](tools/ci/inria/dune-build/script)
- [tools/ci/inria/light](tools/ci/inria/light)
- [tools/ci/inria/main](tools/ci/inria/main)
- [tools/ci/inria/other-configs/Jenkinsfile](tools/ci/inria/other-configs/Jenkinsfile)
- [tools/ci/inria/other-configs/script](tools/ci/inria/other-configs/script)
- [tools/ci/inria/sanitizers/Jenkinsfile](tools/ci/inria/sanitizers/Jenkinsfile)
- [tools/ci/inria/sanitizers/lsan-suppr.txt](tools/ci/inria/sanitizers/lsan-suppr.txt)
- [tools/ci/inria/step-by-step-build/Jenkinsfile](tools/ci/inria/step-by-step-build/Jenkinsfile)
- [tools/ci/inria/step-by-step-build/script](tools/ci/inria/step-by-step-build/script)
- [tools/pre-commit-githook](tools/pre-commit-githook)

</details>



The OCaml compiler repository utilizes a distributed and multi-platform CI infrastructure to ensure cross-platform compatibility, robustness, and timely integration of changes. The core CI providers include GitHub Actions for Linux and macOS, AppVeyor for Windows builds, and Inria's Jenkins infrastructure for specialized builds on less common architectures. The tests are executed via `ocamltest`, a specialized OCaml test driver that coordinates complex test sequences over multiple compiler backends.

## 1. Continuous Integration Pipelines

OCaml's CI is organized to cover a wide matrix of platforms, architectures, tools, and configurations such as Flambda optimizations and Multicore OCaml features.

### GitHub Actions

GitHub Actions constitutes the primary CI for Linux and macOS builds. It manages compilation, testing, documentation builds, and specialized checks.

- **Workflow Orchestration**: The main workflow is defined in `.github/workflows/build.yml` [`.github/workflows/build.yml:1-176`]() which triggers on pushes to core branches (`trunk`, `4.**`, `5.**`) and on pull requests.
- **Scripted Build Steps**: The workflow invokes the shell build driver `tools/ci/actions/runner.sh` with commands such as `configure`, `build`, `test`, and others to interact with the compiler build system [.github/workflows/build.yml:73-129]() and [tools/ci/actions/runner.sh:43-112]().
- **Matrix Testing**: Workflows define job matrices to test multiple combinations of compiler switches (e.g., debug runtime), configurations (e.g., opam integration), and test subsets.
- **Additional Specialized Workflows**: Separate workflows handle MSVC builds on Windows [.github/workflows/build-msvc.yml:1-80]() and hygiene checks, as well as ThreadSanitizer (TSan) specific builds [.github/workflows/hygiene.yml](), [.github/workflows/tsan.yml]().

### AppVeyor (Windows)

AppVeyor serves as the dedicated CI provider for Windows-based builds, especially targeting the Mingw-w64 port and MSVC configurations.

- **Configuration**: Defined via `appveyor.yml` which configures branch filters, build platform, environment setup, and caching strategy [appveyor.yml:1-74]().
- **Windows Build Script**: The `tools/ci/appveyor/appveyor_build.sh` script orchestrates build configuration, flexdll setup, runtime checks, and conducts partial and full testsuites, with specific care to sanitize environment paths and dependency versions [tools/ci/appveyor/appveyor_build.sh:1-100]().
- **Caching**: The build caches Cygwin package caches and configure cache files to speed up repeated builds [tools/ci/appveyor/appveyor_build.sh:66-98]().

### Inria Jenkins Infrastructure

The Inria Jenkins infrastructure is used primarily for:

- Testing on specialized and older hardware architectures (e.g., PowerPC).
- Long-running bootstrap tests ensuring the compiler can build itself from a minimal environment (bootstrap).
- Running additional custom validation steps.

The main build script `tools/ci/inria/main`:

- Detects architecture via environment variable `OCAML_ARCH` to determine appropriate flags and configuration [tools/ci/inria/main:20-55]().
- Supports options for skipping native compiler builds, applying patches, controlling parallel jobs, and running bootstraps [tools/ci/inria/main:30-60]().
- Provides environment setup hooks for Windows ports [tools/ci/inria/main:105-130]().

---

### CI Workflow to Script Mapping

```mermaid
graph TD
    subgraph "Natural Language Tasks"
        Configure["Configure Compiler"]
        Build["Build Binaries"]
        Test["Run Testsuite"]
        Windows["Windows-specific Builds & Checks"]
    end

    subgraph "Code Entities (Scripts & Workflows)"
        GH_Workflow[".github/workflows/build.yml"]
        Runner["tools/ci/actions/runner.sh"]
        Appveyor_Script["tools/ci/appveyor/appveyor_build.sh"]
        Inria_Script["tools/ci/inria/main"]

        Runner_Configure["runner.sh: Configure()"]
        Runner_Build["runner.sh: Build()"]
        Runner_Test["runner.sh: Test()"]
    end

    Configure --> GH_Workflow
    Build --> GH_Workflow
    Test --> GH_Workflow
    Windows --> Appveyor_Script
    Windows --> Inria_Script

    GH_Workflow --> Runner
    Runner --> Runner_Configure
    Runner --> Runner_Build
    Runner --> Runner_Test
```

Sources:  
[.github/workflows/build.yml:1-176](), [tools/ci/actions/runner.sh:1-112](), [tools/ci/appveyor/appveyor_build.sh:1-100](), [tools/ci/inria/main:1-130]()

---

## 2. Test Infrastructure: ocamltest

The OCaml compiler employs an integrated test driver called `ocamltest`, built specifically to handle the complex requirements of compiler testing across multiple backends and environments. It is configured to run precise test scripts and compare output with reference results.

### Core Architecture

- **Main Driver**: The entry point is in `ocamltest/main.ml` which parses test script files (TSL scripts), prepares build directories, installs hooks, and executes the tests [ocamltest/main.ml:110-155]().
- **Test Specification Language (TSL)**: Tests are encoded in a bespoke DSL that supports build-time variables, test actions (compile/link/run), and environmental modifiers.
- **Environmental Variables**: `ocamltest` encapsulates all configuration variables in the environment module, e.g., compiler flags, platform info, file extensions, and paths [ocamltest/ocaml_variables.ml:20-80]().
- **Atomic Actions**: The core steps of testing (lexing, parsing, compiling, linking) are implemented as actions, for example `generate_lexer`, `generate_parser`, that invoke compiler tools with appropriate flags [ocamltest/ocaml_actions.ml:131-166]().
- **Built-in Actions**: Common actions for skipping, failing, or checking platform capabilities are pre-defined in `builtin_actions.ml`, e.g., `skip`, `fail`, `hasunix` [ocamltest/builtin_actions.ml:26-49]().

### TSL Execution Flow

1. **Parsing**: The TSL test script is parsed by `Tsl_parser.tsl_script` invoked from `tsl_parse_file` in `ocamltest/main.ml` [ocamltest/main.ml:57-65]().
2. **Environment Extraction**: The root environment variables are extracted and merged for use in subsequent steps [ocamltest/main.ml:106-109]().
3. **Action Discovery**: The tests contain references to specific actions and tests extracted via queries in `Tsl_query`.
4. **Action Execution**: Actions are executed invoking commands or OCaml compiler invocations; outputs and exit statuses are checked against expectations. Modules like `Ocaml_actions` provide support for flags and configurations depending on bytecode/native backend [ocamltest/ocaml_actions.ml:30-40,131-180]().
5. **Output Comparison**: Test results are compared against `.reference` files, with configurable tolerance for differences, by utilities in `filecompare.ml`.

### Configuration and Adaptation

The module `Ocamltest_config` is a compiled configuration module generated during configure time from `ocamltest_config.ml.in`. It exposes flags like whether the native compiler is enabled, library availability, system type, compiler flags, and extensions used in tests [ocamltest/ocamltest_config.mli:18-164](), [ocamltest/ocamltest_config.ml.in:1-115]().

---

### ocamltest Internal Data Flow

```mermaid
graph LR
    subgraph "Input Sources"
        TSL_Script["TSL Script (.ml)"]
        Reference_File[".reference file"]
    end

    subgraph "ocamltest Core"
        Parser["Tsl_parser.tsl_script"]
        Env["Environments.t"]
        ActionExecutor["Ocaml_actions.generate_module & Actions"]
        Config["Ocamltest_config"]
    end

    subgraph "External/Environment"
        Compiler["ocamlc / ocamlopt invocations"]
        Filesystem["Test Build Directory (_ocamltest)"]
    end

    TSL_Script --> Parser
    Parser --> Env
    Env --> ActionExecutor
    Config --> ActionExecutor
    ActionExecutor --> Compiler
    Compiler --> Filesystem
    Filesystem --> Reference_File
```

Sources:  
[ocamltest/main.ml:57-65,110-155](), [ocamltest/ocaml_actions.ml:30-40,131-180](), [ocamltest/ocamltest_config.ml.in:1-115]()

---

## 3. Release Process Tooling

The OCaml release process uses a suite of internal tools and scripts to generate, verify, and publish official compiler releases with proper versioning, consistency checks, and documentation generation.

### Versioning and Metadata

- The `configure` step generates configuration metadata (`config.status` and cached config data) that describe the build. This metadata is embedded and used for release reproducibility [tools/ci/actions/runner.sh:43-65]().

- Release schedules, instructions, and conventions are documented in the repository under `release-info/howto.md` and `release-info/calendar.md`.

### Artifact Generation and Validation

- **Symbol Prefix Checking**: The tool `check-symbol-names` validates that all symbols in `runtime/*.a` and `otherlibs/*/lib*.a` are correctly prefixed to avoid clashes and namespace pollution. This check is incorporated in the `runner.sh` build phase [tools/ci/actions/runner.sh:89-92]().

- **Installation Tests**: The `Install()` function performs sanity checks on the output of `make install` ensuring no duplicate installed files and verifies that the installed compiler functions correctly. It also performs installation via clone mode to validate the repository layout [tools/ci/actions/runner.sh:128-149]().

- **Manual Build**: CI checks the manual directory for changes and runs documentation builds in LaTeX and HTML to prevent broken manuals from reaching releases [.github/workflows/build.yml:166-169]().

### Summary of Key Release Tools

| Tool / Script                | Location                               | Purpose                                  |
|-----------------------------|--------------------------------------|------------------------------------------|
| `check-symbol-names`         | `tools/check-symbol-names`            | Ensure runtime and libs use proper symbol prefixes [tools/ci/actions/runner.sh:89-92]() |
| `runner.sh`                  | `tools/ci/actions/runner.sh`          | Script used by CI for configuring, building, testing, installing [tools/ci/actions/runner.sh:1-149]() |
| `ocamltest`                  | `ocamltest/`                          | Custom test driver for running compiler tests [ocamltest/main.ml:16-155]() |
| `appveyor_build.sh`          | `tools/ci/appveyor/appveyor_build.sh`| Windows-specific build and test orchestration [tools/ci/appveyor/appveyor_build.sh:1-100]() |

---

# Summary

OCaml's CI and release infrastructure integrates multiple systems and custom tooling:

- **CI Pipelines:** GitHub Actions for Linux/macOS, AppVeyor for Windows, and Inria's Jenkins for other architectures.
- **Test Harness:** The `ocamltest` driver provides a flexible and scriptable framework for compiling and testing OCaml codebases.
- **Release Tools:** Scripts and checks ensure the validity, reproducibility, and documentation quality of generated compiler releases.

This infrastructure maintains the build, test, and release quality of the OCaml compiler across a diverse ecosystem of platforms and configurations.

---

Sources:  
[.github/workflows/build.yml:1-176](), [tools/ci/actions/runner.sh:1-149](), [tools/ci/appveyor/appveyor_build.sh:1-100](), [appveyor.yml:1-74](), [tools/ci/inria/main:1-130](), [ocamltest/main.ml:57-155](), [ocamltest/ocaml_actions.ml:30-40,131-180](), [ocamltest/builtin_actions.ml:26-49](), [ocamltest/ocamltest_config.mli:18-164](), [ocamltest/ocamltest_config.ml.in:1-115](), [ocamltest/ocaml_variables.ml:20-80]()

---

# Page: Standard Library

# Standard Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manual/src/library/stdlib-blurb.etex](manual/src/library/stdlib-blurb.etex)
- [manual/tests/README.md](manual/tests/README.md)
- [manual/tests/check-stdlib-modules](manual/tests/check-stdlib-modules)
- [runtime/array.c](runtime/array.c)
- [stdlib/.depend](stdlib/.depend)
- [stdlib/StdlibModules](stdlib/StdlibModules)
- [stdlib/array.ml](stdlib/array.ml)
- [stdlib/array.mli](stdlib/array.mli)
- [stdlib/arrayLabels.mli](stdlib/arrayLabels.mli)
- [stdlib/bytes.ml](stdlib/bytes.ml)
- [stdlib/bytes.mli](stdlib/bytes.mli)
- [stdlib/bytesLabels.mli](stdlib/bytesLabels.mli)
- [stdlib/char.ml](stdlib/char.ml)
- [stdlib/char.mli](stdlib/char.mli)
- [stdlib/dynarray.ml](stdlib/dynarray.ml)
- [stdlib/dynarray.mli](stdlib/dynarray.mli)
- [stdlib/float.ml](stdlib/float.ml)
- [stdlib/float.mli](stdlib/float.mli)
- [stdlib/list.ml](stdlib/list.ml)
- [stdlib/list.mli](stdlib/list.mli)
- [stdlib/listLabels.mli](stdlib/listLabels.mli)
- [stdlib/std_exit.mli](stdlib/std_exit.mli)
- [stdlib/stdlib.ml](stdlib/stdlib.ml)
- [stdlib/stdlib.mli](stdlib/stdlib.mli)
- [stdlib/string.ml](stdlib/string.ml)
- [stdlib/string.mli](stdlib/string.mli)
- [stdlib/stringLabels.mli](stdlib/stringLabels.mli)
- [stdlib/templates/float.template.mli](stdlib/templates/float.template.mli)
- [stdlib/templates/floatarraylabeled.template.mli](stdlib/templates/floatarraylabeled.template.mli)
- [testsuite/tests/array-functions/test.ml](testsuite/tests/array-functions/test.ml)
- [testsuite/tests/array-functions/test.reference](testsuite/tests/array-functions/test.reference)
- [testsuite/tests/lib-array/test_array.ml](testsuite/tests/lib-array/test_array.ml)
- [testsuite/tests/lib-dynarray/heap_sort.ml](testsuite/tests/lib-dynarray/heap_sort.ml)
- [testsuite/tests/lib-dynarray/test.ml](testsuite/tests/lib-dynarray/test.ml)
- [testsuite/tests/lib-floatarray/floatarray.ml](testsuite/tests/lib-floatarray/floatarray.ml)
- [testsuite/tests/lib-list/test.ml](testsuite/tests/lib-list/test.ml)
- [testsuite/tests/lib-string/test_string.ml](testsuite/tests/lib-string/test_string.ml)
- [testsuite/tests/lib-string/test_string.reference](testsuite/tests/lib-string/test_string.reference)

</details>



The OCaml Standard Library provides essential functionality for OCaml programs with modules implementing fundamental data structures, utilities, I/O, and interaction with the system environment. It serves as the foundational codebase that most OCaml projects depend on, offering both immutable and mutable collections, numeric types, exception definitions, and concurrency primitives among others.

The library is structured into a core part (`stdlib/`) automatically available to all programs and some optional or platform-specific extensions (such as `Unix`) that must be explicitly linked.

## Overview of Standard Library

At a high level, the standard library is a collection of modules covering wide areas from collection types to formatted I/O and system primitives, organized in a manner that supports both ease of use and efficient implementation.

### Logical Organization and Key Components

The following graph depicts major categories of the standard library linked to prominent modules and their source files:

```mermaid
graph TD
    subgraph "Core Standard Library (stdlib/)"
        STDLIB["Stdlib Module<br/>stdlib.mli"]
        LIST["List Operations<br/>list.ml / list.mli"]
        ARRAY["Array Operations<br/>array.ml / array.mli"]
        DYN["Dynamic Arrays<br/>dynarray.ml / dynarray.mli"]
        STRING["String & Bytes<br/>string.ml / bytes.ml"]
    end
    
    subgraph "Formatted I/O Subsystem"
        FORMAT["Format Module<br/>format.mli"]
        PRINTF["Printf Module<br/>printf.mli"]
        INTERNAL["Internal Formatter<br/>camlinternalFormat.ml"]
    end
    
    subgraph "Runtime & System"
        SYS["Sys Module<br/>sys.mli"]
        DOMAIN["Domain (Multicore)<br/>domain.mli"]
        ATOMIC["Atomic<br/>atomic.mli"]
    end

    STDLIB --> LIST
    STDLIB --> ARRAY
    STDLIB --> STRING
    PRINTF --> INTERNAL
    FORMAT --> INTERNAL
    ARRAY --> DYN
```

This structure clarifies how the core data structures like lists, arrays, and strings fit under the main implicit `Stdlib` module, and how formatted I/O and system interaction form separate, though interconnected, subsystems.

Sources:  
- [stdlib/stdlib.mli:16-26]()  
- [stdlib/array.ml:16-34]()  
- [stdlib/list.ml:16-19]()  
- [stdlib/dynarray.mli:18-43]()  
- [stdlib/string.mli:24-71]()

## Core Library Components

The core of the standard library is a comprehensive set of modules offering essential data types and algorithms. Many modules have corresponding signatures with documentation and labeled argument versions for convenient use.

### Important Core Modules and Usage

| Module | Description | Implementation References |
|--------|-------------|---------------------------|
| `Stdlib` | Base operators, exceptions, and implicitly opened definitions | [stdlib/stdlib.mli]() |
| `List` | Functional linked lists with recursive and tail-recursive functions | [stdlib/list.ml:55-115]() |
| `Array` | Mutable fixed-length arrays, including optimized float arrays | [stdlib/array.ml:16-44]() |
| `Dynarray` | Dynamic arrays that support extension and truncation | [stdlib/dynarray.ml:18-90]() |
| `String` | Immutable byte sequences, typically UTF-8 encoded string operations | [stdlib/string.mli:24-71]() |
| `Bytes` | Mutable byte sequences, similar API to String but mutable | [stdlib/bytes.mli]() |
| `Seq` | On-demand sequences for lazy iteration and composition | [stdlib/seq.mli]() |

Modules like the `List`, `Array`, and `Dynarray` serve different needs: `List` for purely functional programming, `Array` for random-access fixed containers, and `Dynarray` for efficient dynamic collections with fast indexing.

### Concurrency and Parallelism Support

With OCaml’s move toward multicore support, the standard library includes modules like `Domain` for parallel execution domains and `Atomic` for atomic concurrency primitives, enabling thread-safe shared state and parallel computation patterns.

For detailed descriptions, see the child page [Core Library Components](#5.1).

Sources:  
- [stdlib/stdlib.mli:28-118]()  
- [stdlib/list.ml:110-115]()  
- [stdlib/array.ml:16-44]()  
- [stdlib/dynarray.ml:18-90]()  

## Formatted I/O System

OCaml’s standard library provides a powerful and extensible formatted I/O subsystem supporting both simple and advanced pretty-printing techniques.

### System Architecture & Modules

The formatting system is based on an internal generalized algebraic datatype (GADT) that represents format strings with strong typing, enabling safety and expressivity.

```mermaid
graph LR
    UserCode["User Code"] -- "%d %s" --> PRINTF["Printf.printf (printf.mli)"]
    UserCode -- "@[ @]" --> FORMAT["Format.printf (format.mli)"]
    
    PRINTF --> CIF["camlinternalFormat.ml"]
    FORMAT --> CIF
    
    CIF --> CIFB["camlinternalFormatBasics.mli<br/>(type format6)"]
```

- The `Printf` module offers convenient, type-safe formatting for simple needs.
- The `Format` module builds on this, presenting a sophisticated box and pretty-printing mechanism with fine-grained control of indentation and line breaks.
- Both rely on internal modules such as `camlinternalFormat` and the format string definition in `camlinternalFormatBasics` for implementing the type-safe GADT based format representation.

For deeper insight, see [Formatted I/O System](#5.2).

Sources:  
- [stdlib/format.mli:16-57]()  
- [stdlib/printf.mli:18-127]()  
- [stdlib/camlinternalFormat.ml:110-127]()  
- [stdlib/camlinternalFormatBasics.mli:1-135]()  

## Unix Interface and System Access

Beyond the core library, OCaml offers system-level interaction primarily through the `Unix` module, located in `otherlibs/unix`.

- `Unix` exposes POSIX-like system functions (file operations, process control, sockets, signals).
- The `Sys` module in core offers platform-independent system queries and environment control.
- Additional support includes `Filename` for portable filename manipulations.

These modules enable OCaml programs to perform OS-level operations, essential for system programming and interoperability.

For detailed coverage, see [Unix Interface](#5.3).

Sources:  
- [otherlibs/unix/unix.mli]()  
- [stdlib/sys.mli]()  

## Build and Implementation Details

The standard library is bootstrapped carefully, with strict dependency ordering to avoid circularity. Several modules use `external` declarations to bind OCaml functions to low-level primitives or C runtime functions (e.g., `%array_safe_get` for safe array indexing).

Modules have variant implementations to optimize common use-cases, for example, the `Array` module contains a specialized submodule for efficient float arrays.

The internal dependency graph reflected in `.depend` files enforces build order and correctness.

Sources:  
- [stdlib/.depend]()  
- [stdlib/array.ml:21-34]()  
- [stdlib/string.ml:24-28]()  

---

This overview sets the conceptual map of the standard library modules and their role in the OCaml ecosystem. For comprehensive practical details and API specifications, refer to the dedicated child pages linked throughout this document.

---

# Page: Core Library Components

# Core Library Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.mailmap](.mailmap)
- [manual/src/library/stdlib-blurb.etex](manual/src/library/stdlib-blurb.etex)
- [manual/tests/README.md](manual/tests/README.md)
- [manual/tests/check-stdlib-modules](manual/tests/check-stdlib-modules)
- [runtime/array.c](runtime/array.c)
- [runtime/blake2.c](runtime/blake2.c)
- [runtime/md5.c](runtime/md5.c)
- [stdlib/.depend](stdlib/.depend)
- [stdlib/StdlibModules](stdlib/StdlibModules)
- [stdlib/arg.ml](stdlib/arg.ml)
- [stdlib/arg.mli](stdlib/arg.mli)
- [stdlib/array.ml](stdlib/array.ml)
- [stdlib/array.mli](stdlib/array.mli)
- [stdlib/arrayLabels.mli](stdlib/arrayLabels.mli)
- [stdlib/atomic.ml](stdlib/atomic.ml)
- [stdlib/atomic.mli](stdlib/atomic.mli)
- [stdlib/buffer.ml](stdlib/buffer.ml)
- [stdlib/buffer.mli](stdlib/buffer.mli)
- [stdlib/bytes.ml](stdlib/bytes.ml)
- [stdlib/bytes.mli](stdlib/bytes.mli)
- [stdlib/bytesLabels.mli](stdlib/bytesLabels.mli)
- [stdlib/camlinternalLazy.ml](stdlib/camlinternalLazy.ml)
- [stdlib/camlinternalLazy.mli](stdlib/camlinternalLazy.mli)
- [stdlib/camlinternalMod.ml](stdlib/camlinternalMod.ml)
- [stdlib/camlinternalOO.ml](stdlib/camlinternalOO.ml)
- [stdlib/camlinternalOO.mli](stdlib/camlinternalOO.mli)
- [stdlib/char.ml](stdlib/char.ml)
- [stdlib/char.mli](stdlib/char.mli)
- [stdlib/digest.ml](stdlib/digest.ml)
- [stdlib/digest.mli](stdlib/digest.mli)
- [stdlib/dynarray.ml](stdlib/dynarray.ml)
- [stdlib/dynarray.mli](stdlib/dynarray.mli)
- [stdlib/ephemeron.ml](stdlib/ephemeron.ml)
- [stdlib/ephemeron.mli](stdlib/ephemeron.mli)
- [stdlib/float.ml](stdlib/float.ml)
- [stdlib/float.mli](stdlib/float.mli)
- [stdlib/fun.ml](stdlib/fun.ml)
- [stdlib/fun.mli](stdlib/fun.mli)
- [stdlib/hashtbl.ml](stdlib/hashtbl.ml)
- [stdlib/hashtbl.mli](stdlib/hashtbl.mli)
- [stdlib/int.ml](stdlib/int.ml)
- [stdlib/int.mli](stdlib/int.mli)
- [stdlib/int32.ml](stdlib/int32.ml)
- [stdlib/int32.mli](stdlib/int32.mli)
- [stdlib/int64.ml](stdlib/int64.ml)
- [stdlib/int64.mli](stdlib/int64.mli)
- [stdlib/lazy.ml](stdlib/lazy.ml)
- [stdlib/lazy.mli](stdlib/lazy.mli)
- [stdlib/lexing.ml](stdlib/lexing.ml)
- [stdlib/lexing.mli](stdlib/lexing.mli)
- [stdlib/list.ml](stdlib/list.ml)
- [stdlib/list.mli](stdlib/list.mli)
- [stdlib/listLabels.mli](stdlib/listLabels.mli)
- [stdlib/map.ml](stdlib/map.ml)
- [stdlib/map.mli](stdlib/map.mli)
- [stdlib/marshal.ml](stdlib/marshal.ml)
- [stdlib/marshal.mli](stdlib/marshal.mli)
- [stdlib/moreLabels.mli](stdlib/moreLabels.mli)
- [stdlib/nativeint.ml](stdlib/nativeint.ml)
- [stdlib/nativeint.mli](stdlib/nativeint.mli)
- [stdlib/oo.ml](stdlib/oo.ml)
- [stdlib/oo.mli](stdlib/oo.mli)
- [stdlib/parsing.ml](stdlib/parsing.ml)
- [stdlib/parsing.mli](stdlib/parsing.mli)
- [stdlib/pqueue.ml](stdlib/pqueue.ml)
- [stdlib/pqueue.mli](stdlib/pqueue.mli)
- [stdlib/printexc.ml](stdlib/printexc.ml)
- [stdlib/printexc.mli](stdlib/printexc.mli)
- [stdlib/queue.ml](stdlib/queue.ml)
- [stdlib/queue.mli](stdlib/queue.mli)
- [stdlib/random.ml](stdlib/random.ml)
- [stdlib/random.mli](stdlib/random.mli)
- [stdlib/seq.ml](stdlib/seq.ml)
- [stdlib/seq.mli](stdlib/seq.mli)
- [stdlib/set.ml](stdlib/set.ml)
- [stdlib/set.mli](stdlib/set.mli)
- [stdlib/stack.ml](stdlib/stack.ml)
- [stdlib/stack.mli](stdlib/stack.mli)
- [stdlib/std_exit.mli](stdlib/std_exit.mli)
- [stdlib/stdlib.ml](stdlib/stdlib.ml)
- [stdlib/stdlib.mli](stdlib/stdlib.mli)
- [stdlib/string.ml](stdlib/string.ml)
- [stdlib/string.mli](stdlib/string.mli)
- [stdlib/stringLabels.mli](stdlib/stringLabels.mli)
- [stdlib/templates/float.template.mli](stdlib/templates/float.template.mli)
- [stdlib/templates/floatarraylabeled.template.mli](stdlib/templates/floatarraylabeled.template.mli)
- [stdlib/templates/hashtbl.template.mli](stdlib/templates/hashtbl.template.mli)
- [stdlib/templates/map.template.mli](stdlib/templates/map.template.mli)
- [stdlib/templates/set.template.mli](stdlib/templates/set.template.mli)
- [testsuite/tests/array-functions/test.ml](testsuite/tests/array-functions/test.ml)
- [testsuite/tests/array-functions/test.reference](testsuite/tests/array-functions/test.reference)
- [testsuite/tests/atomic-locs/cmm.compilers.reference](testsuite/tests/atomic-locs/cmm.compilers.reference)
- [testsuite/tests/atomic-locs/cmm.ml](testsuite/tests/atomic-locs/cmm.ml)
- [testsuite/tests/atomic-locs/record_fields.ml](testsuite/tests/atomic-locs/record_fields.ml)
- [testsuite/tests/backtrace/backtrace2.reference](testsuite/tests/backtrace/backtrace2.reference)
- [testsuite/tests/backtrace/lazy.flambda.reference](testsuite/tests/backtrace/lazy.flambda.reference)
- [testsuite/tests/backtrace/lazy.ml](testsuite/tests/backtrace/lazy.ml)
- [testsuite/tests/backtrace/lazy.reference](testsuite/tests/backtrace/lazy.reference)
- [testsuite/tests/basic/opt_variants.ml](testsuite/tests/basic/opt_variants.ml)
- [testsuite/tests/flambda/afl_lazy.ml](testsuite/tests/flambda/afl_lazy.ml)
- [testsuite/tests/generalized-open/accepted_expect.ml](testsuite/tests/generalized-open/accepted_expect.ml)
- [testsuite/tests/lazy/lazy3.ml](testsuite/tests/lazy/lazy3.ml)
- [testsuite/tests/lazy/lazy3.reference](testsuite/tests/lazy/lazy3.reference)
- [testsuite/tests/lazy/lazy4.ml](testsuite/tests/lazy/lazy4.ml)
- [testsuite/tests/lazy/lazy4.reference](testsuite/tests/lazy/lazy4.reference)
- [testsuite/tests/lazy/lazy5.ml](testsuite/tests/lazy/lazy5.ml)
- [testsuite/tests/lazy/lazy6.ml](testsuite/tests/lazy/lazy6.ml)
- [testsuite/tests/lazy/lazy7.ml](testsuite/tests/lazy/lazy7.ml)
- [testsuite/tests/lazy/lazy7.reference](testsuite/tests/lazy/lazy7.reference)
- [testsuite/tests/lazy/lazy8.ml](testsuite/tests/lazy/lazy8.ml)
- [testsuite/tests/lazy/lazy8.reference](testsuite/tests/lazy/lazy8.reference)
- [testsuite/tests/lib-arg/testarg.ml](testsuite/tests/lib-arg/testarg.ml)
- [testsuite/tests/lib-arg/testarg.reference](testsuite/tests/lib-arg/testarg.reference)
- [testsuite/tests/lib-arg/testerror.ml](testsuite/tests/lib-arg/testerror.ml)
- [testsuite/tests/lib-arg/testerror.reference](testsuite/tests/lib-arg/testerror.reference)
- [testsuite/tests/lib-array/test_array.ml](testsuite/tests/lib-array/test_array.ml)
- [testsuite/tests/lib-atomic/test_atomic.ml](testsuite/tests/lib-atomic/test_atomic.ml)
- [testsuite/tests/lib-buffer/test.ml](testsuite/tests/lib-buffer/test.ml)
- [testsuite/tests/lib-buffer/test.reference](testsuite/tests/lib-buffer/test.reference)
- [testsuite/tests/lib-bytes/binary.ml](testsuite/tests/lib-bytes/binary.ml)
- [testsuite/tests/lib-dynarray/heap_sort.ml](testsuite/tests/lib-dynarray/heap_sort.ml)
- [testsuite/tests/lib-dynarray/test.ml](testsuite/tests/lib-dynarray/test.ml)
- [testsuite/tests/lib-floatarray/floatarray.ml](testsuite/tests/lib-floatarray/floatarray.ml)
- [testsuite/tests/lib-fun/test_stdlib_todo.ml](testsuite/tests/lib-fun/test_stdlib_todo.ml)
- [testsuite/tests/lib-hashtbl/hfun.ml](testsuite/tests/lib-hashtbl/hfun.ml)
- [testsuite/tests/lib-hashtbl/htbl.ml](testsuite/tests/lib-hashtbl/htbl.ml)
- [testsuite/tests/lib-hashtbl/htbl.reference](testsuite/tests/lib-hashtbl/htbl.reference)
- [testsuite/tests/lib-int/test.ml](testsuite/tests/lib-int/test.ml)
- [testsuite/tests/lib-int64/test.ml](testsuite/tests/lib-int64/test.ml)
- [testsuite/tests/lib-lazy/test.ml](testsuite/tests/lib-lazy/test.ml)
- [testsuite/tests/lib-list/test.ml](testsuite/tests/lib-list/test.ml)
- [testsuite/tests/lib-pqueue/test.ml](testsuite/tests/lib-pqueue/test.ml)
- [testsuite/tests/lib-pqueue/test.reference](testsuite/tests/lib-pqueue/test.reference)
- [testsuite/tests/lib-queue/test.ml](testsuite/tests/lib-queue/test.ml)
- [testsuite/tests/lib-queue/test.reference](testsuite/tests/lib-queue/test.reference)
- [testsuite/tests/lib-random/chi2.ml](testsuite/tests/lib-random/chi2.ml)
- [testsuite/tests/lib-random/compat_32_64.ml](testsuite/tests/lib-random/compat_32_64.ml)
- [testsuite/tests/lib-random/compat_32_64.reference](testsuite/tests/lib-random/compat_32_64.reference)
- [testsuite/tests/lib-seq/test.ml](testsuite/tests/lib-seq/test.ml)
- [testsuite/tests/lib-set/testmap.ml](testsuite/tests/lib-set/testmap.ml)
- [testsuite/tests/lib-set/testset.ml](testsuite/tests/lib-set/testset.ml)
- [testsuite/tests/lib-stack/test.ml](testsuite/tests/lib-stack/test.ml)
- [testsuite/tests/lib-stack/test.reference](testsuite/tests/lib-stack/test.reference)
- [testsuite/tests/lib-string/test_string.ml](testsuite/tests/lib-string/test_string.ml)
- [testsuite/tests/lib-string/test_string.reference](testsuite/tests/lib-string/test_string.reference)
- [testsuite/tests/local-functions/non_local.compilers.reference](testsuite/tests/local-functions/non_local.compilers.reference)
- [testsuite/tests/local-functions/non_local.ml](testsuite/tests/local-functions/non_local.ml)
- [testsuite/tests/output-complete-obj/puts.c](testsuite/tests/output-complete-obj/puts.c)
- [testsuite/tests/output-complete-obj/test2.ml](testsuite/tests/output-complete-obj/test2.ml)
- [testsuite/tests/output-complete-obj/test2.reference](testsuite/tests/output-complete-obj/test2.reference)
- [testsuite/tests/typing-implicit_unpack/implicit_unpack.ml](testsuite/tests/typing-implicit_unpack/implicit_unpack.ml)
- [testsuite/tests/typing-modules/aliases.ml](testsuite/tests/typing-modules/aliases.ml)
- [testsuite/tests/typing-modules/pr7818.ml](testsuite/tests/typing-modules/pr7818.ml)
- [testsuite/tests/typing-recmod/pr9494.ml](testsuite/tests/typing-recmod/pr9494.ml)
- [testsuite/tests/typing-recmod/pr9494.reference](testsuite/tests/typing-recmod/pr9494.reference)
- [testsuite/tests/typing-short-paths/short-paths.compilers.reference](testsuite/tests/typing-short-paths/short-paths.compilers.reference)
- [utils/targetint.ml](utils/targetint.ml)
- [utils/targetint.mli](utils/targetint.mli)

</details>



This document describes the core components of the OCaml standard library. These modules provide the fundamental data structures, numeric types, and utility functions that form the basis of all OCaml development.

The standard library is located primarily within the `stdlib/` directory and is structured around the `Stdlib` module, which serves as the primary entry point and is automatically opened by the compiler [stdlib/stdlib.mli:18-20]().

## Overview of Core Library Architecture

The library is organized into several categories: basic types and operators, collections (both functional and imperative), and system utilities.

```mermaid
graph TD
    subgraph "Core Standard Library (stdlib/)"
        ST["Stdlib Module<br/>(Implicitly Opened)"]
        
        subgraph "Data Structures"
            LIST["List / ListLabels"]
            ARR["Array / ArrayLabels"]
            STR["String / StringLabels"]
            BYT["Bytes / BytesLabels"]
            DYN["Dynarray (since 5.2)"]
            IARR["Iarray (Immutable Array)"]
        end
        
        subgraph "Ordered Collections"
            MAP["Map (AVL Trees)"]
            SET["Set (AVL Trees)"]
            HASH["Hashtbl (Imperative Hash Tables)"]
        end

        subgraph "Numeric Types"
            INT["Int (Standard Integer)"]
            INT32["Int32"]
            INT64["Int64"]
            NATIVEINT["Nativeint"]
            FLOAT["Float"]
            COMPLEX["Complex"]
        end
        
        subgraph "Utility Modules"
            FUN["Fun"]
            OPTION["Option"]
            RESULT["Result"]
            EITHER["Either"]
            SEQ["Seq"]
            PQUEUE["Pqueue"]
        end

        subgraph "System & Utilities"
            SYS["Sys"]
            ARG["Arg"]
            GC["Gc"]
            RANDOM["Random"]
            ATOMIC["Atomic"]
        end
    end
    
    ST --> LIST
    ST --> ARR
    ST --> STR
    ST --> BYT
    ST --> DYN
    ST --> IARR
    ST --> MAP
    ST --> SET
    ST --> HASH
    ST --> INT
    ST --> INT32
    ST --> INT64
    ST --> NATIVEINT
    ST --> FLOAT
    ST --> COMPLEX
    ST --> FUN
    ST --> OPTION
    ST --> RESULT
    ST --> EITHER
    ST --> SEQ
    ST --> PQUEUE
    ST --> SYS
    ST --> ARG
    ST --> GC
    ST --> RANDOM
    ST --> ATOMIC
```
Sources: [stdlib/stdlib.mli:16-26](), [stdlib/StdlibModules](), [stdlib/dynarray.mli:18-43]()

## The Stdlib Module

The `Stdlib` module, formerly known as `Pervasives`, is the foundational module of OCaml's standard library. It is automatically opened in all OCaml programs, providing access to a wide range of basic operations and types without requiring explicit imports [stdlib/stdlib.mli:18-20]().

### Core Exceptions

Several core exceptions are defined in `Stdlib` to represent common programmatic errors and runtime conditions:

- `Invalid_argument`: Raised for programming errors such as out-of-bound indices or invalid inputs [stdlib/stdlib.mli:60-66]().
- `Failure`: Represents general logic failures [stdlib/stdlib.mli:68-74]().
- `Not_found`: Raised when a search or lookup fails [stdlib/stdlib.mli:76-78]().
- `Out_of_memory` and `Stack_overflow`: Raised by the runtime system in low-memory or deep-recursion conditions [stdlib/stdlib.mli:80-91]().

### Basic Comparisons and Operators

Structural comparison operators and equality are defined using OCaml runtime primitives:

- `(=)`, `(<>)`, `(<)`, `(>)`, `(<=)`, `(>=)` are backed by `%equal` and `%compare` runtime directives and handle all types except functional values [stdlib/stdlib.mli:121-159]().
- Physical equality `(==)` and inequality `(!=)` are provided for reference equality [stdlib/stdlib.mli:167-175]().

These operators form the backbone of value-level comparisons and ordering in OCaml.

Sources: [stdlib/stdlib.mli:28-175]()

## Collection Modules

The standard library provides both immutable (functional) and mutable (imperative) collections.

### List

The immutable linked-list type is implemented as a singly linked structure of nodes holding one element and a pointer to the next [stdlib/list.mli:40-200](). Lists are central to functional programming in OCaml. Important features include:

- Tail-recursive functions like `List.rev` and `List.append` (tail-recursive as of OCaml 5.1).
- Functional combinators: `map`, `mapi`, `fold_left`, `fold_right`.
- Efficient pattern matching via built-in syntactic support.

Lists are preferred for sequences where constant-time head access and easy construction are required.

### Array

Arrays are mutable, fixed-length sequences of elements, implemented as contiguous memory blocks [stdlib/array.mli:30-175](). Notable points:

- Indexed access `Array.get` and mutation `Array.set` are constant time and bounds-checked.
- Optimizations for float arrays use flat float arrays internally for performance.
- Functional combinators and utility functions for concatenation, subarrays, and matrix creation.

### String and Bytes

Strings in OCaml are immutable sequences of bytes, recommended to hold UTF-8 sequences [stdlib/string.mli:24-225](), implemented largely in `string.ml`.

- `String` operations are mostly wrappers around `Bytes` operations, producing immutable sequences while ensuring safety [stdlib/string.ml:16-121]().
- Important functions include `String.length`, `String.get`, `String.sub`, `String.concat`.
- For efficient mutations, mutable `Bytes` are provided, representing mutable sequences of bytes similar to `String` but with in-place update capabilities.

A clear distinction of immutability is enforced post OCaml 4.02 to avoid unsafe mutations of strings.

### Dynarray

`Dynarray` is a mutable, dynamically-sized array introduced since OCaml 5.2 [stdlib/dynarray.mli:18-181](), implemented via a backing static array plus a logical length descriptor:

- Supports efficient append at the end (`add_last`), truncation, and resizing.
- Uses a special "dummy" element (via the `Dummy` module) to mark unused slots safely, preventing memory leaks by avoiding retention of arbitrary user values.
- Iteration and copying are provided, similar to arrays but with dynamic flexibility.

This module balances efficiency and flexibility when the size of collection changes frequently.

### Iarray

`Iarray` is an immutable array abstraction (not detailed fully here) designed for functional use cases, combining benefits of arrays with immutability guarantees.

### Map and Set

Both `Map` and `Set` modules are implemented as balanced binary trees (AVL trees) that are purely functional, maintaining immutability through persistent structures [stdlib/map.mli:19-75](), [stdlib/set.mli:21-57]().

- `Map` provides an association structure from keys (ordered by a total ordering) to values, with O(log n) lookup, insertion, and removal.
- `Set` represents a collection of ordered elements without duplicates.
- Both are implemented via functors taking an `OrderedType` signature module specifying key type and comparison function.

These modules are preferred for applications requiring sorted collections and functional persistence.

### Hashtbl

`Hashtbl` implements mutable hash tables with imperative in-place updates [stdlib/hashtbl.mli:19-160]():

- Supports polymorphic hashing and equality via the OCaml runtime `SipHash`.
- Features an optional randomized hashing mode to prevent collision-based denial-of-service attacks, using a random seed at table creation.
- Supports operations: add, remove, find, replace, iteration, and resizing.
- Warns users with unsynchronized access alerts since concurrent unsynchronized accesses to hash tables are programming errors.

```mermaid
classDiagram
    class Map_S {
        <<interface>>
        +empty
        +add(key, data, t)
        +find(key, t)
        +remove(key, t)
    }
    class Set_S {
        <<interface>>
        +empty
        +add(elt, t)
        +mem(elt, t)
    }
    class Hashtbl_t {
        +create(int)
        +add(tbl, key, data)
        +replace(tbl, key, data)
        +find(tbl, key)
    }
    Map_S <.. Map_Make : "Functor returns"
    Set_S <.. Set_Make : "Functor returns"
    Hashtbl_t --> Stdlib : "Used by"
```

Sources: [stdlib/map.mli:19-75](), [stdlib/set.mli:21-57](), [stdlib/hashtbl.mli:19-160](), [stdlib/dynarray.ml:16-179]()

## Numeric Types

OCaml provides a collection of modules for different numeric types with specialized operations:

- `Int`: The standard integer type with arithmetic and bitwise operations.
- `Int32`, `Int64`, `Nativeint`: Modules for 32-bit, 64-bit, and platform-native integers respectively, providing fixed-width arithmetic and conversions [stdlib/StdlibModules]().
- `Float`: Extensive floating-point operations.
- `Complex`: Support for complex numbers, including arithmetic and functions [stdlib/complex.mli]().

These modules provide independent, optimized implementations to cater to various numeric programming needs.

Sources: [stdlib/stdlib.mli:16-26](), [stdlib/complex.mli]()

## Utility Modules

Several auxiliary modules support functional and imperative programming paradigms:

- `Fun`: Higher-order combinators for function manipulation.
- `Option`: Operations on the optional value type.
- `Result`: Facilities for computations that may succeed or fail.
- `Either`: Sum type representing values of two possible types.
- `Seq`: Lazy sequences for on-demand iteration.
- `Pqueue`: Priority queue data structure.

These modules provide functional abstractions and patterns commonly used in OCaml programming.

### Other Utility Modules

- `Arg`: Command-line argument parsing utilities [stdlib/arg.mli]().
- `Random`: Pseudorandom number generation with domain-local PRNG state in OCaml 5 [stdlib/random.mli]().
- `Atomic`: Atomic references for safe concurrent programming in OCaml multicore contexts [stdlib/atomic.mli]().

## Concurrency and Multicore Integration

The standard library includes design considerations and modules supporting OCaml 5's multicore features:

- Modules like `Hashtbl` and `Dynarray` include alerts warning against unsynchronized access and concurrency errors [stdlib/hashtbl.mli:47-50](), [stdlib/dynarray.mli:47-49]().
- The `Domain` module facilitates multicore parallelism primitives.
- `Atomic` module provides atomic operations fundamental for multicore-safe shared-memory communication.

These components aim to allow safe, efficient concurrent programming and highlight areas requiring explicit synchronization.

## Summary Diagram: From Natural Language Components to Code Entities

```mermaid
graph TD
    NL_Stdlib["Stdlib (Core Module)"]
    NL_Collections["Collections"]
    NL_Numeric["Numeric Types"]
    NL_Utilities["Utilities"]

    CE_Stdlib["stdlib/stdlib.{ml,mli}"]
    CE_List["stdlib/list.{ml,mli}"]
    CE_Array["stdlib/array.{ml,mli}"]
    CE_String["stdlib/string.{ml,mli}"]
    CE_Bytes["stdlib/bytes.{ml,mli}"]
    CE_Map["stdlib/map.{ml,mli}"]
    CE_Set["stdlib/set.{ml,mli}"]
    CE_Hashtbl["stdlib/hashtbl.{ml,mli}"]
    CE_Dynarray["stdlib/dynarray.{ml,mli}"]
    CE_Iarray["stdlib/iarray.{ml,mli}"]
    CE_Fun["stdlib/fun.{ml,mli}"]
    CE_Option["stdlib/option.{ml,mli}"]
    CE_Result["stdlib/result.{ml,mli}"]
    CE_Either["stdlib/either.{ml,mli}"]
    CE_Seq["stdlib/seq.{ml,mli}"]
    CE_Pqueue["stdlib/pqueue.{ml,mli}"]
    CE_Int["stdlib/int.{ml,mli}"]
    CE_Int32["stdlib/int32.{ml,mli}"]
    CE_Int64["stdlib/int64.{ml,mli}"]
    CE_Nativeint["stdlib/nativeint.{ml,mli}"]
    CE_Float["stdlib/float.{ml,mli}"]
    CE_Complex["stdlib/complex.{ml,mli}"]
    CE_Arg["stdlib/arg.{ml,mli}"]
    CE_Random["stdlib/random.{ml,mli}"]
    CE_Atomic["stdlib/atomic.{ml,mli}"]

    NL_Stdlib --> CE_Stdlib
    NL_Collections --> CE_List
    NL_Collections --> CE_Array
    NL_Collections --> CE_String
    NL_Collections --> CE_Bytes
    NL_Collections --> CE_Map
    NL_Collections --> CE_Set
    NL_Collections --> CE_Hashtbl
    NL_Collections --> CE_Dynarray
    NL_Collections --> CE_Iarray
    NL_Utilities --> CE_Fun
    NL_Utilities --> CE_Option
    NL_Utilities --> CE_Result
    NL_Utilities --> CE_Either
    NL_Utilities --> CE_Seq
    NL_Utilities --> CE_Pqueue
    NL_Numeric --> CE_Int
    NL_Numeric --> CE_Int32
    NL_Numeric --> CE_Int64
    NL_Numeric --> CE_Nativeint
    NL_Numeric --> CE_Float
    NL_Numeric --> CE_Complex
    NL_Utilities --> CE_Arg
    NL_Utilities --> CE_Random
    NL_Utilities --> CE_Atomic
```

Sources: File list across stdlib/*.ml and *.mli as above.

## Licensing

The OCaml Core System is distributed under the **GNU Lesser General Public License (LGPL) version 2.1**, with a special exception that allows linking the library into a work without imposing LGPL on the work itself [LICENSE:1-20]().

Sources: [LICENSE:1-20](), [stdlib/stdlib.mli](), [stdlib/dynarray.mli:47-57](), [stdlib/hashtbl.mli:47-56]()

---

# Page: Formatted I/O System

# Formatted I/O System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stdlib/camlinternalFormat.ml](stdlib/camlinternalFormat.ml)
- [stdlib/camlinternalFormat.mli](stdlib/camlinternalFormat.mli)
- [stdlib/camlinternalFormatBasics.ml](stdlib/camlinternalFormatBasics.ml)
- [stdlib/camlinternalFormatBasics.mli](stdlib/camlinternalFormatBasics.mli)
- [stdlib/format.ml](stdlib/format.ml)
- [stdlib/format.mli](stdlib/format.mli)
- [stdlib/printf.ml](stdlib/printf.ml)
- [stdlib/printf.mli](stdlib/printf.mli)
- [stdlib/scanf.ml](stdlib/scanf.ml)
- [stdlib/scanf.mli](stdlib/scanf.mli)
- [testsuite/tests/lib-format/pr6824.ml](testsuite/tests/lib-format/pr6824.ml)
- [testsuite/tests/lib-format/pr6824.reference](testsuite/tests/lib-format/pr6824.reference)
- [testsuite/tests/lib-format/tformat.ml](testsuite/tests/lib-format/tformat.ml)
- [testsuite/tests/lib-format/tformat.reference](testsuite/tests/lib-format/tformat.reference)
- [testsuite/tests/lib-printf/tprintf.ml](testsuite/tests/lib-printf/tprintf.ml)
- [testsuite/tests/lib-printf/tprintf.reference](testsuite/tests/lib-printf/tprintf.reference)
- [testsuite/tests/lib-scanf/tscanf.ml](testsuite/tests/lib-scanf/tscanf.ml)
- [testsuite/tests/lib-scanf/tscanf.reference](testsuite/tests/lib-scanf/tscanf.reference)

</details>



The OCaml Formatted I/O System provides a robust, type-safe framework for formatted input and output, heavily leveraging advanced type features like GADTs. It consists of three core standard library modules:

- **`Format`**: Supports pretty-printing with a sophisticated box-based algorithm for controlled line-breaking and indentation.
- **`Printf`**: Provides traditional formatted output (like C's printf) but with full static typing of format strings and arguments.
- **`Scanf`**: Implements formatted input scanning that works symmetrically with the printf-style format strings.

The system revolves around the typed representation of format strings, ensuring at compile time that formatting verbs are applied to values of the correct type. This is embodied by a generalized algebraic data type (GADT) for format strings (`format6`), shared internally in modules such as `CamlinternalFormatBasics` and `CamlinternalFormat`.

---

## Architecture Overview

The formatted I/O modules share a common internal codebase for parsing, representing, and processing format strings expressed as GADTs. The public `Format`, `Printf`, and `Scanf` modules provide different user-level APIs that build on this foundation.

The parsing of format strings produces GADT values which carry the expected input and output types for arguments, and the pretty-printing engine in `Format` enables advanced layout capabilities like automatic line wrapping.

### Mapping from Natural Concepts to Code Entities

| Concept | Code Entity / Type | Relevant Files & Lines |
|---|---|---|
| Format String GADT type | `('a,'b,'c,'d,'e,'f) format6` | [stdlib/camlinternalFormatBasics.ml:172-271]() |
| Pretty-printing box type (layout policies) | `type box_type = Pp_hbox | Pp_vbox | Pp_hvbox | Pp_hovbox | Pp_box | Pp_fits` | [stdlib/format.ml:61-63]() |
| Formatter state (pretty-printer with stacks) | `type formatter` | [stdlib/format.ml:137-191]() |
| Pretty-printing token type | `type pp_token` | [stdlib/format.ml:68-86]() |
| Formatted input channel (scanning buffer) | `type Scanning.in_channel` | [stdlib/scanf.ml:144-154]() |
| Accumulator for printf arguments | `type ('b,'c) acc` and `Args` module | [stdlib/camlinternalFormat.ml:40-140](), [stdlib/camlinternalFormat.ml:70-78]() |

---

### System-Level Overview Diagram

```mermaid
flowchart TD
  UserModules["User-Facing Modules"]
  InternalCore["Internal Core Modules"]

  UserModules -->|Uses| Format["Format\n(stdlib/format.ml)"]
  UserModules -->|Uses| Printf["Printf\n(stdlib/printf.ml)"]
  UserModules -->|Uses| Scanf["Scanf\n(stdlib/scanf.ml)"]

  Format --> InternalCore
  Printf --> InternalCore
  Scanf --> InternalCore

  InternalCore --> CamlinternalFormat["CamlinternalFormat\n(stdlib/camlinternalFormat.ml)"]
  CamlinternalFormat --> CamlinternalFormatBasics["CamlinternalFormatBasics\n(stdlib/camlinternalFormatBasics.ml)"]
```

Sources:  
[stdlib/format.mli:16-45](), [stdlib/printf.mli:16-17](), [stdlib/scanf.mli:16-20](), [stdlib/camlinternalFormat.mli:16-35](), [stdlib/camlinternalFormatBasics.mli:16-80]()

---

## Format String Representation Using GADTs

OCaml's formatted I/O depends on typed format strings that embed the expected argument and result types into their type. The backbone is the generalized algebraic datatype (GADT) named `format6` defined in `CamlinternalFormatBasics`.

### The `format6` GADT Type

This GADT (abbreviated from full type param names) encodes the structure of a format string, with constructors corresponding to format codes:

- **`Int`** (for `%d`, `%i`) expects an `int` argument.
- **`String`** (for `%s`) expects a `string` argument.
- **`Char`** (for `%c`) expects a `char` argument.
- **`Format_subst`** (for `%(...)`) supports format string substitution and recursive composition.
- **`End_of_acc`** marks the end of the format string.

This design ensures that format strings are first-class typed objects that can be composed, manipulated, and type-checked at compile time. This makes formatted I/O robust and flexible.

### GADT and Relational Types for Polymorphism

A common historical problem was that the type of subformats in substitution `%(...)` depended on their position in the format string, limiting polymorphism. To solve this, OCaml uses a *relational* GADT `fmtty_rel` relating two format types to define polymorphic correspondence between different views of the format.

This ensures polymorphic and consistent composition of format strings, e.g., allowing the use of the same subformat multiple times in different positions.

Sources:  
[stdlib/camlinternalFormatBasics.ml:172-271](), [stdlib/camlinternalFormatBasics.ml:100-144]()

---

## The Format Module: Pretty-Printing Infrastructure

`Format` provides an advanced pretty-printing system based on Philip Wadler's "pretty-printer" algorithm and Oppen's layout algorithm. It allows controlled line-breaking, indentation, and semantic tagging for generated text.

### Pretty-Printing Boxes

The key abstraction in `Format` is the **box**, controlling how text and breaks behave together:

| Box Type    | Code Variant  | Behavior Description                                                    |
|-------------|---------------|------------------------------------------------------------------------|
| **hbox**    | `Pp_hbox`     | No line breaking; all text printed horizontally (no splits)            |
| **vbox**    | `Pp_vbox`     | All break hints force a newline                                        |
| **hvbox**   | `Pp_hvbox`    | Break hints split line only if box doesn't fit horizontally            |
| **hovbox**  | `Pp_hovbox`   | Compacting box, breaks only when necessary                             |
| **box**     | `Pp_box`      | Like hovbox with enhanced behavior                                     |

Boxes form a hierarchical tree structure during formatting.

### Pretty-Printing Tokens

Tokens emitted into a pretty-printer queue (`pp_queue`) represent either textual content or formatting commands:

- `Pp_text` for raw text.
- `Pp_break` for break hints, carrying alternative text and indentation.
- `Pp_begin`, `Pp_end` to delimit boxes.
- `Pp_newline` forces a newline regardless.
- Semantic tags for rich rendering.

### Formatter State

A value of type `formatter` maintains the entire pretty-printer state including:

- **Stacks:**
  - `pp_scan_stack`: Tracks deferred tokens for size computation before output.
  - `pp_format_stack`: Represents the open boxes for layout decisions.
  - `pp_tag_stack`: For semantic markup.
- **Margins and Indentation:**
  - `pp_margin`: Right margin width.
  - `pp_current_indent`: Current line indentation.
- **Output Functions:**
  - `pp_out_string`, `pp_out_newline`, `pp_out_spaces` — callbacks to low-level output.

This stateful machine schedules line breaks and indentation on the fly before flushing output.

### Pretty-Printing Data Flow

```mermaid
sequenceDiagram
    participant U as "User code"
    participant F as "Format Module"
    participant Q as "pp_queue"
    participant E as "Pretty-Printing Engine"
    participant O as "Output Channel"

    U->>F: printf with format string including boxes
    F->>Q: Enqueue text and formatting tokens
    Note over Q,E: Size calculation via pp_scan_stack, determines breaks
    E->>O: Output with applied indentation and line breaks
```

Sources:  
[stdlib/format.ml:61-191](), [stdlib/format.mli:123-190]()

---

## The Printf Module: Formatted Output

`Printf` provides familiar formatted output functions similar to C's `printf` family but fully typed and safer.

### Core Implementation

`Printf.fprintf` and friends parse the format string into a `format6` GADT. The function `make_printf` in `CamlinternalFormat` is then used to process the format GADT recursively, accumulating arguments into an `acc` type representing the partial output.

Once all arguments are obtained, the accumulated data is emitted to the output channel.

### Argument Accumulation and Output

- The `acc` type represents a heterogeneous argument accumulator which holds intermediate pieces of text, formatting actions, or delayed computations.
- Functions such as `output_acc`, `bufput_acc`, and `strput_acc` consume an `acc` value to output to an output channel, buffer, or string respectively.
- The `Args` module provides helpers to handle heterogeneous argument lists in a type-safe way.

---

### Printf Data Flow

```mermaid
flowchart TD
    FormatStr["Format String (format6 GADT)"] --> MakePrintf["make_printf function"]
    MakePrintf --> Accumulator["acc: Argument accumulator"]
    Accumulator --> OutputFunc["output_acc / bufput_acc / strput_acc"]
    OutputFunc --> Output["Output Channel or Buffer"]
```

Sources:  
[stdlib/printf.ml:19-44](), [stdlib/camlinternalFormat.ml:60-140]()

---

## The Scanf Module: Formatted Input Scanning

`Scanf` complements `Printf` by providing formatted input reading, parsing text according to format strings.

### Formatted Input Channel

Input is read through a scanning buffer abstraction (`Scanning.in_channel`), which maintains state:

- **Lookahead:** The current character in the input stream `ic_current_char`.
- **Input Source:** The underlying actual source (e.g., file, string).
- **Token Buffer:** Accumulates matched characters to form tokens.

This abstraction enables efficient, buffered reading with lookahead functionality required for scanning complex formats.

### Scanning Process

- The key function `bscanf` takes a scanning buffer, a typed format string, and a receiver function.
- It matches the format string recursively against the input, reading input, parsing tokens, and converting to OCaml values.
- Parsed values are collected in a heterogeneous list (`heter_list`), typed correspondingly to the format string.
- At the end, the receiver function is applied to the parsed values.

---

### Scanf Buffer and Parsing Relationship

```mermaid
flowchart LR
  InputSources["Input Sources"]
  InputSources --> FileSource["from_file"]
  InputSources --> StringSource["from_string"]
  InputSources --> ChannelSource["from_channel"]

  ScanningBuf["Scanning.in_channel"]
  ScanningBuf --> LookaheadChar["ic_current_char"]
  ScanningBuf --> TokenBuffer["ic_token_buffer"]
  ScanningBuf --> GetNextChar["ic_get_next_char"]

  FileSource & StringSource & ChannelSource --> GetNextChar
  GetNextChar --> LookaheadChar
  LookaheadChar --> FormatMatcher["Format Parser & Matcher"]
  FormatMatcher --> TokenBuffer
  TokenBuffer --> ReceiverFunc["Receiver Function"]
```

Sources:  
[stdlib/scanf.ml:131-154](), [stdlib/scanf.mli:101-124](), [stdlib/camlinternalFormat.ml:144-146]()

---

## Internal Utilities: Format and Scan Management

Several internal modules provide common utilities:

- **`CamlinternalFormatBasics`**: Defines core types (e.g., padding, conversions, character sets, GADT types for format kinds).
- **`CamlinternalFormat`**: Provides functions for building and manipulating format strings, parsing assistants, and argument accumulation types (`acc`).
- **Character Set Manipulation:** Efficient bitmasking implementations for character sets used in scanning `%[...]`.
- **Heterogeneous lists (`heter_list`):** To hold arguments and parsed values of mixed types in a type-safe manner during formatting and scanning.
- **`Args` module:** Type-safe heterogeneous lists builder and applicator for accumulated printf arguments.

---

# Summary

OCaml's formatted I/O system tightly integrates powerful type-safe format strings represented by GADTs with efficient runtime machinery for output and input. From pretty-printing boxes and break hints in `Format`, traditional but typed formatted output in `Printf`, to scanning buffers enabling typed input in `Scanf`, the system combines compile-time safety with runtime layout control.

---

# References

- Pretty-printing boxes, formatter state, tokens: [stdlib/format.ml:61-191](), [stdlib/format.mli:123-190]()
- Format string GADT and typing: [stdlib/camlinternalFormatBasics.ml:172-271](), [stdlib/camlinternalFormatBasics.ml:100-144]()
- Printf formatted output: [stdlib/printf.ml:19-44](), [stdlib/camlinternalFormat.ml:60-140]()
- Scanf scanner and parsing: [stdlib/scanf.ml:131-154](), [stdlib/scanf.mli:101-124]()

---

# Diagrams Summary

1. **Formatted I/O System Architecture**

```mermaid
flowchart TD
  UserModules["User-Facing Modules"]
  InternalCore["Internal Core Modules"]

  UserModules -->|Uses| Format["Format\n(stdlib/format.ml)"]
  UserModules -->|Uses| Printf["Printf\n(stdlib/printf.ml)"]
  UserModules -->|Uses| Scanf["Scanf\n(stdlib/scanf.ml)"]

  Format --> InternalCore
  Printf --> InternalCore
  Scanf --> InternalCore

  InternalCore --> CamlinternalFormat["CamlinternalFormat\n(stdlib/camlinternalFormat.ml)"]
  CamlinternalFormat --> CamlinternalFormatBasics["CamlinternalFormatBasics\n(stdlib/camlinternalFormatBasics.ml)"]
```

2. **Pretty-Printing Data Flow**

```mermaid
sequenceDiagram
    participant U as "User code"
    participant F as "Format Module"
    participant Q as "pp_queue"
    participant E as "Pretty-Printing Engine"
    participant O as "Output Channel"

    U->>F: printf with format string including boxes
    F->>Q: Enqueue text and formatting tokens
    Note over Q,E: Size calculation via pp_scan_stack, determines breaks
    E->>O: Output with applied indentation and line breaks
```

3. **Printf Formatted Output Flow**

```mermaid
flowchart TD
    FormatStr["Format String (format6 GADT)"] --> MakePrintf["make_printf function"]
    MakePrintf --> Accumulator["acc: Argument accumulator"]
    Accumulator --> OutputFunc["output_acc / bufput_acc / strput_acc"]
    OutputFunc --> Output["Output Channel or Buffer"]
```

4. **Scanf Buffer and Parsing**

```mermaid
flowchart LR
  InputSources["Input Sources"]
  InputSources --> FileSource["from_file"]
  InputSources --> StringSource["from_string"]
  InputSources --> ChannelSource["from_channel"]

  ScanningBuf["Scanning.in_channel"]
  ScanningBuf --> LookaheadChar["ic_current_char"]
  ScanningBuf --> TokenBuffer["ic_token_buffer"]
  ScanningBuf --> GetNextChar["ic_get_next_char"]

  FileSource & StringSource & ChannelSource --> GetNextChar
  GetNextChar --> LookaheadChar
  LookaheadChar --> FormatMatcher["Format Parser & Matcher"]
  FormatMatcher --> TokenBuffer
  TokenBuffer --> ReceiverFunc["Receiver Function"]
```

---

Sources:  
[stdlib/format.mli:16-45](), [stdlib/format.ml:61-191](), [stdlib/camlinternalFormatBasics.ml:100-144](), [stdlib/camlinternalFormatBasics.ml:172-271](), [stdlib/printf.ml:19-44](), [stdlib/camlinternalFormat.ml:40-140](), [stdlib/scanf.ml:131-154](), [stdlib/scanf.mli:101-124]()

---

# Page: Unix Interface

# Unix Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [otherlibs/str/Makefile](otherlibs/str/Makefile)
- [otherlibs/unix/Makefile](otherlibs/unix/Makefile)
- [otherlibs/unix/channels_win32.c](otherlibs/unix/channels_win32.c)
- [otherlibs/unix/close_on.c](otherlibs/unix/close_on.c)
- [otherlibs/unix/createprocess.c](otherlibs/unix/createprocess.c)
- [otherlibs/unix/errmsg_win32.c](otherlibs/unix/errmsg_win32.c)
- [otherlibs/unix/fsync.c](otherlibs/unix/fsync.c)
- [otherlibs/unix/getcwd.c](otherlibs/unix/getcwd.c)
- [otherlibs/unix/isatty_win32.c](otherlibs/unix/isatty_win32.c)
- [otherlibs/unix/read_unix.c](otherlibs/unix/read_unix.c)
- [otherlibs/unix/read_win32.c](otherlibs/unix/read_win32.c)
- [otherlibs/unix/stat_unix.c](otherlibs/unix/stat_unix.c)
- [otherlibs/unix/stat_win32.c](otherlibs/unix/stat_win32.c)
- [otherlibs/unix/termios.c](otherlibs/unix/termios.c)
- [otherlibs/unix/unix.mli](otherlibs/unix/unix.mli)
- [otherlibs/unix/unixLabels.mli](otherlibs/unix/unixLabels.mli)
- [otherlibs/unix/unix_unix.ml](otherlibs/unix/unix_unix.ml)
- [otherlibs/unix/unix_win32.ml](otherlibs/unix/unix_win32.ml)
- [otherlibs/unix/unixsupport_unix.c](otherlibs/unix/unixsupport_unix.c)
- [otherlibs/unix/unixsupport_win32.c](otherlibs/unix/unixsupport_win32.c)
- [otherlibs/unix/windir.c](otherlibs/unix/windir.c)
- [otherlibs/unix/winwait.c](otherlibs/unix/winwait.c)
- [otherlibs/unix/write_unix.c](otherlibs/unix/write_unix.c)
- [otherlibs/unix/write_win32.c](otherlibs/unix/write_win32.c)
- [runtime/caml/io.h](runtime/caml/io.h)
- [runtime/io.c](runtime/io.c)
- [stdlib/filename.ml](stdlib/filename.ml)
- [stdlib/filename.mli](stdlib/filename.mli)
- [stdlib/header.c](stdlib/header.c)
- [stdlib/in_channel.ml](stdlib/in_channel.ml)
- [stdlib/in_channel.mli](stdlib/in_channel.mli)
- [stdlib/out_channel.ml](stdlib/out_channel.ml)
- [stdlib/out_channel.mli](stdlib/out_channel.mli)
- [stdlib/sys.ml.in](stdlib/sys.ml.in)
- [stdlib/sys.mli](stdlib/sys.mli)
- [testsuite/tests/lib-channels/close_during_flush.ml](testsuite/tests/lib-channels/close_during_flush.ml)
- [testsuite/tests/lib-channels/close_during_flush.reference](testsuite/tests/lib-channels/close_during_flush.reference)
- [testsuite/tests/lib-channels/close_in.ml](testsuite/tests/lib-channels/close_in.ml)
- [testsuite/tests/lib-channels/close_out.ml](testsuite/tests/lib-channels/close_out.ml)
- [testsuite/tests/lib-channels/input_all.ml](testsuite/tests/lib-channels/input_all.ml)
- [testsuite/tests/lib-channels/input_lines.ml](testsuite/tests/lib-channels/input_lines.ml)
- [testsuite/tests/lib-sys/signal.ml](testsuite/tests/lib-sys/signal.ml)
- [testsuite/tests/lib-sys/signal.reference](testsuite/tests/lib-sys/signal.reference)
- [tools/check-symbol-names](tools/check-symbol-names)

</details>



The Unix Interface module provides comprehensive access to operating system functionality through OCaml bindings to POSIX system calls and related services. This module enables OCaml programs to interact with the underlying OS for file I/O, process management, networking, signals, and more, abstracting platform differences between Unix-like systems and Windows.

---

## Overview

The `Unix` module, located in the `otherlibs/unix` directory, offers a thorough interface to system-level operations, exposed as OCaml types and functions. It includes:

- File descriptor manipulation and I/O
- Directory and file system operations
- Process creation and control
- Networking with sockets
- Signal handling
- Time and permissions management

The module is implemented as a combination of OCaml code for the interface and C code for system call bindings and platform-specific adaptations. This design ensures both portability and access to low-level system features.

```mermaid
graph TD
    subgraph "OCaml Application"
        app["Application Code"]
    end
    
    subgraph "Unix Interface"
        unix["Unix Module<br>unix.mli"]
        unixLabels["UnixLabels Module<br>unixLabels.mli"]
        
        subgraph "Implementation"
            ocamlImpl["OCaml Implementation"]
            cBindings["C Bindings"]
        end
    end
    
    subgraph "Operating System"
        unixOS["Unix/Linux/macOS<br>System Calls"]
        winOS["Windows API"]
    end
    
    app --> unix
    app --> unixLabels
    unix --> ocamlImpl
    unixLabels --> ocamlImpl
    ocamlImpl --> cBindings
    cBindings --> unixOS
    cBindings --> winOS
```

*Sources: [otherlibs/unix/unix.mli:1-39](), [otherlibs/unix/unixLabels.mli:1-39](), [otherlibs/unix/Makefile:16-27]()*


---

## Module Structure

The `Unix` module organizes system-level functionality into logical groupings, exposing system calls and related abstractions as OCaml types and functions.

```mermaid
graph TD
    unix["Unix Module"]
    
    errors["Error Handling<br>Unix_error exception"]
    env["Environment Variables<br>environment, unsafe_environment"]
    process["Process Management<br>fork, exec, wait, kill"]
    files["File Operations<br>openfile, read, write, lseek"]
    dirs["Directory Operations<br>opendir, readdir, closedir"]
    network["Networking<br>socket, bind, listen, accept, connect"]
    signals["Signal Handling<br>signal, kill"]
    permissions["Permissions<br>chmod, umask"]
    time["Time Functions<br>gettimeofday, sleep"]
    
    unix --> errors
    unix --> env
    unix --> process
    unix --> files
    unix --> dirs
    unix --> network
    unix --> signals
    unix --> permissions
    unix --> time
```

*Sources: [otherlibs/unix/unix.mli:41-1153]()*


---

## Error Handling

The `Unix` module's system call functions raise the exception `Unix_error` upon failure. This exception encapsulates:

- The POSIX error code (an `error` variant)
- The name of the failing function as a string
- An optional string parameter related to the call (e.g., a filename)

### The `error` Type

The `error` type enumerates error codes corresponding to standard POSIX error codes, augmented by UNIX98 and BSD variants. Errors unknown to the system map to an `EUNKNOWNERR` carrying the raw integer code. Examples:

| Error Code      | Description                     |
|-----------------|---------------------------------|
| `E2BIG`         | Argument list too long          |
| `EACCES`        | Permission denied              |
| `EAGAIN`        | Resource temporarily unavailable |
| `EBADF`         | Bad file descriptor            |
| `EINTR`         | Interrupted system call        |
| `ENOENT`        | No such file or directory      |
| `EUNKNOWNERR`   | Unknown error (code carried)   |

```ocaml
exception Unix_error of error * string * string
```

### Utility Functions

- `error_message : error -> string` returns a human-readable description of an error code.
- `handle_unix_error : ('a -> 'b) -> 'a -> 'b` calls a function and exits with error message on Unix_error.

These are foundational for robust error handling in system-level code.

*Sources: [otherlibs/unix/unix.mli:44-139](), [otherlibs/unix/unixLabels.mli:44-139]()*


---

## File Operations and Filenames

### File Descriptors and I/O

The `Unix` module uses the abstract type `file_descr` to represent OS file descriptors. Standard descriptors (`stdin`, `stdout`, `stderr`) are predefined [otherlibs/unix/unix.mli:321-328]().

Key functions include:

| Function | Description |
|----------|-------------|
| `openfile` | Opens a file with a specified path, flags (e.g., `O_RDONLY`, `O_CREAT`), and permissions (mode_t) [otherlibs/unix/unix.mli:346-372]() |
| `read` | Reads bytes into a `bytes` buffer from a descriptor [otherlibs/unix/unix.mli:385-388]() |
| `write` | Writes bytes from a `bytes` buffer to a descriptor [otherlibs/unix/unix.mli:397-400]() |
| `lseek` | Sets the offset position of a file descriptor [otherlibs/unix/unix.mli:414-419]() |
| `close` | Closes a descriptor [otherlibs/unix/unix.mli:402-404]() |

#### Internal Buffering

File I/O uses OCaml's runtime support of buffered channels, represented internally by the C `struct channel` [runtime/caml/io.h:35-47](), and implemented with blocking and threading support in `runtime/io.c`. Buffered channels use thread-local locking and track position offsets for efficient I/O [runtime/io.c:58-106]().

### Filename Manipulation - `Filename` Module

The `Filename` module (in stdlib) supplements Unix by providing:

- Portable operations on file names and paths
- Careful handling of directory separators (`/` vs `\`) and special names (`.`, `..`)
- Functions conforming to POSIX specifications for `basename` and `dirname` [stdlib/filename.mli:16-121]()

Key constants and functions:

| Name                   | Description                                      |
|------------------------|-------------------------------------------------|
| `current_dir_name`     | Standard name for current directory (`"."` or `"."`) |
| `parent_dir_name`      | Parent directory name (`".."`)                  |
| `dir_sep`              | Directory separator depending on OS             |
| `concat`               | Concatenates directory and file components      |
| `basename`, `dirname`  | Returns last component or all but last component of a path |
| `temp_file`, `open_temp_file` | Create secure temporary files with unique names |

Implementation accounts for platform-specific details, such as Windows accepting both `/` and `\` as separators and case-insensitive suffix checking [stdlib/filename.ml:16-169]().

```mermaid
graph TD
    Filename[Filename Module]
    Unix[Unix Module]
    OS[Operating System File System]

    Filename --> Unix
    Unix --> OS
```

*Sources: [otherlibs/unix/unix.mli:321-420](), [stdlib/filename.mli:16-121](), [stdlib/filename.ml:16-169](), [runtime/caml/io.h:35-47](), [runtime/io.c:58-106]()*


---

## Process Management

The `Unix` module supports Unix-style process creation and control primitives.

### Types for Process Status

The `process_status` type distinguishes the result of waiting on processes:

```ocaml
type process_status =
  | WEXITED of int        (* Normal exit status *)
  | WSIGNALED of int      (* Terminated by signal *)
  | WSTOPPED of int       (* Stopped by signal *)
```

### Creation and Execution

- `fork` clones the current process.
- `exec` family (`execv`, `execve`, `execvp`, `execvpe`) replaces the current process image.
- `create_process` and `create_process_env` start new processes with simplified semantics.
- `system` invokes a command using the shell.

### Process Control

- `wait` and `waitpid` wait for process termination and return `process_status`.
- `kill` sends signals to processes.
- `getpid`, `getppid` return process identifiers.
- `_exit` terminates the current process immediately.

```mermaid
flowchart LR
    fork["fork"]
    exec["execv / execve / execvp"]
    create["create_process / create_process_env"]
    system["system"]
    wait["wait / waitpid"]
    kill["kill"]
    pid["getpid / getppid"]
    exit["_exit"]

    fork --> exec
    fork --> newChild["child process"]
    newChild --> exit
    fork --> parent["parent process"]
    parent --> wait
    parent --> kill
    parent --> pid
```

*Sources: [otherlibs/unix/unix.mli:186-304]()*


---

## Networking

The Unix module provides access to BSD sockets through the following abstractions:

### Socket Addressing

The variant type `sockaddr` encodes socket addresses:

```ocaml
type sockaddr = 
    ADDR_UNIX of string      (* Unix domain socket path *)
  | ADDR_INET of inet_addr * int (* Internet socket address *)
```

`inet_addr` represents IPv4/IPv6 addresses and is used extensively in `sockaddr`.

### Core Socket Functions

- `socket` creates a new socket with a given domain, type, and protocol.
- `bind` associates the socket with a local address.
- `listen` prepares the socket for incoming connections.
- `accept` accepts new connection attempts.
- `connect` initiates a connection to a remote socket.
- `send` and `recv` perform data transfer on sockets.
- `shutdown` closes part or all of a socket connection.

### Socket Options and Constants

The module exposes many constants for domains (`PF_INET`, `PF_UNIX`), socket types (`SOCK_STREAM`, `SOCK_DGRAM`), and protocols (e.g., `IPPROTO_TCP`). Socket options can be manipulated using setsockopt and getsockopt primitives.

### Implementation Note

Sockets are represented as file descriptors (`file_descr`), and the bindings handle underlying OS differences. Conversion of `sockaddr` between OCaml and system structs is implemented in C (`socketaddr.c`), handling complex compatibility issues [otherlibs/unix/socketaddr.c:52-106]().

*Sources: [otherlibs/unix/unix.mli:1343-1434](), [otherlibs/unix/socketaddr.c:52-106]()*


---

## Sys Module

The `Sys` module, part of the standard library, provides a portable subset of system interface functions useful for everyday programming.

### Key Features

- Access command-line arguments: `argv`
- Name of executable: `executable_name`
- File system operations: `file_exists`, `is_directory`, `remove`, `rename`
- Environment variables: `getenv`, `getenv_opt`
- Process control: `command` (execute shell command)
- Current working directory: `chdir`, `getcwd`
- Directory listing: `readdir`
- Temporary folder name: `temp_dir_name`
- Runtime OS detection: `os_type` reports "Unix", "Win32", or "Cygwin"

### Interaction with Unix Module

While `Sys` offers convenient portable calls, `Unix` exposes richer system call interface for deeper control.

```mermaid
graph LR
    App[Application] --> Sys[Sys Module]
    App --> Unix[Unix Module]
    Sys --> Unix
    Unix --> OS[Operating System]
```

*Sources: [stdlib/sys.mli:16-162]()*


---

## Implementation Details

### Build System

The Unix library compiles its OCaml interface and C stubs controlled by `otherlibs/unix/Makefile`. This Makefile conditionally includes OS-specific sources depending on `UNIX_OR_WIN32` to support both Unix-like and Windows platforms.

- Common C sources: access, chdir, mkdir, rename, socketaddr, etc.
- Unix-specific: fork, signals, nice, wait, etc.
- Windows-specific: createprocess, winwait, startup, etc.

The structure ensures maximum code reuse with targeted platform adaptations [otherlibs/unix/Makefile:37-70]()

### Channels and Buffered I/O

Channels implement buffered input/output around Unix file descriptors, supporting concurrency with mutex locking. The channel struct is defined in `runtime/caml/io.h`, and implemented in `runtime/io.c` with support for automatic unlocking on exceptions, channel management, and binary vs text modes.

This facility serves as the foundation for OCaml’s in_channel/out_channel abstractions [runtime/caml/io.h:35-47](), [runtime/io.c:58-106]().

### Windows Support

On Windows, file descriptors and sockets are wrapped carefully to expose a Unix-like interface. The module `channels_win32.c` manages compatibility between Windows HANDLEs and OCaml descriptors, including stream semantics checks and CRT integration, ensuring OCaml I/O functions work transparently on Windows [otherlibs/unix/channels_win32.c:28-155]().

---

## Labeled Interface - `UnixLabels`

The `UnixLabels` module provides the same functionality as `Unix`, but with all functions rewritten to use labeled arguments:

```ocaml
val read : fd:file_descr -> buf:bytes -> pos:int -> len:int -> int
```

This interface enhances code readability and minimizes errors in argument order.

- Shares the same exception types (`Unix_error`) and error codes.
- Generated from `unixLabels.mli` to produce `unix.mli` using the build tool `tools/sync_stdlib_docs`.

```mermaid
graph TB
  UnixLabels["UnixLabels Module<br>unixLabels.mli"]
  Unix["Unix Module<br>unix.mli"]

  UnixLabels --- Unix
  UnixLabels --> Functions["Functions with labeled args"]
```

*Sources: [otherlibs/unix/unixLabels.mli:31-129]()*

---

# Summary Diagram of Natural Language Concepts to Code Entities

```mermaid
graph LR
    subgraph "System Concepts"
        env["Environment Variables"]
        proc["Process Management"]
        file["File I/O & Descriptors"]
        net["Networking"]
        signals["Signal Handling"]
        error["Error Handling"]
    end

    subgraph "OCaml Interface"
        SysMod["Sys Module (stdlib/sys.mli)"]
        UnixMod["Unix Module (otherlibs/unix/unix.mli)"]
        UnixLabelsMod["UnixLabels Module (otherlibs/unix/unixLabels.mli)"]
        FilenameMod["Filename Module (stdlib/filename.mli)"]
    end

    subgraph "Implementation"
        OCamlImpl["OCaml Implementation"]
        CBindings["C Bindings (otherlibs/unix/*.c)"]
        RuntimeChan["Runtime Channels (runtime/io.c, caml/io.h)"]
    end

    subgraph "OS & Platform"
        UnixOS["Unix/Linux/macOS"]
        WinOS["Windows API"]
    end

    env --> SysMod
    env --> UnixMod
    proc --> UnixMod
    file --> UnixMod
    file --> FilenameMod
    net --> UnixMod
    signals --> UnixMod
    error --> UnixMod

    SysMod --> OCamlImpl
    UnixMod --> OCamlImpl
    UnixLabelsMod --> OCamlImpl
    FilenameMod --> OCamlImpl

    OCamlImpl --> CBindings
    OCamlImpl --> RuntimeChan

    CBindings --> UnixOS
    CBindings --> WinOS
```

---

## References

- `otherlibs/unix/unix.mli` — primary OCaml interface for Unix system calls.
- `otherlibs/unix/unixLabels.mli` — labeled argument version of Unix.
- `stdlib/sys.mli` — simpler system interface for common operations.
- `stdlib/filename.ml` and `stdlib/filename.mli` — portable filename and path operations.
- `runtime/caml/io.h` and `runtime/io.c` — channels and buffered I/O implementation.
- `otherlibs/unix/Makefile` — build orchestration depending on platform.

---

*Sources:*  
[otherlibs/unix/unix.mli:1-39,44-139,186-304,321-420,1343-1434]()  
[otherlibs/unix/unixLabels.mli:31-139]()  
[stdlib/sys.mli:16-162]()  
[stdlib/filename.mli:16-121]()  
[stdlib/filename.ml:16-169]()  
[runtime/caml/io.h:35-47]()  
[runtime/io.c:58-106]()  
[otherlibs/unix/channels_win32.c:28-155]()  
[otherlibs/unix/socketaddr.c:52-106]()  
[otherlibs/unix/Makefile:37-70]()

---

# Page: Development Tools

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

# Page: Interactive Toplevel

# Interactive Toplevel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [debugger/debugcom.ml](debugger/debugcom.ml)
- [debugger/debugcom.mli](debugger/debugcom.mli)
- [debugger/eval.ml](debugger/eval.ml)
- [debugger/loadprinter.ml](debugger/loadprinter.ml)
- [debugger/printval.ml](debugger/printval.ml)
- [debugger/printval.mli](debugger/printval.mli)
- [testsuite/tests/tool-toplevel/pr6468.compilers.reference](testsuite/tests/tool-toplevel/pr6468.compilers.reference)
- [testsuite/tests/tool-toplevel/pr6468.ml](testsuite/tests/tool-toplevel/pr6468.ml)
- [testsuite/tests/tool-toplevel/pr9701.compilers.reference](testsuite/tests/tool-toplevel/pr9701.compilers.reference)
- [toplevel/byte/topeval.ml](toplevel/byte/topeval.ml)
- [toplevel/byte/topmain.ml](toplevel/byte/topmain.ml)
- [toplevel/genprintval.ml](toplevel/genprintval.ml)
- [toplevel/genprintval.mli](toplevel/genprintval.mli)
- [toplevel/native/topeval.ml](toplevel/native/topeval.ml)
- [toplevel/native/topmain.ml](toplevel/native/topmain.ml)
- [toplevel/topcommon.ml](toplevel/topcommon.ml)
- [toplevel/topcommon.mli](toplevel/topcommon.mli)
- [toplevel/topdirs.ml](toplevel/topdirs.ml)
- [toplevel/topdirs.mli](toplevel/topdirs.mli)
- [toplevel/toploop.ml](toplevel/toploop.ml)
- [toplevel/toploop.mli](toplevel/toploop.mli)

</details>



The OCaml Interactive Toplevel (REPL) is an environment where users can enter expressions, evaluate them immediately, and inspect results interactively. It supports value printing, directives for environment control, and employs two backend execution strategies: bytecode and native. This page presents an in-depth exploration of the toplevel system, its internals, data flow, key modules, and implementations.

---

## Overview

The toplevel system processes user input through reading, parsing, type-checking, evaluation, and printing cycles, with hooks for directives and custom printers. Inputs can come from standard input, files, or strings, and phrases are typed and executed maintaining a persistent environment.

The architecture distinguishes between:

- **Input and Parsing:** Accept different input forms; skip shebangs; parse toplevel phrases.
- **Preprocessing:** Allows rewriting via PPX and other preprocessors.
- **Evaluation:** Runs bytecode or native code based on the build; native toplevel requires dynamic linking.
- **Printing:** Prints typed results using user-defined or generic printers.
- **Directives:** Special commands (start with `#`) that control environment and execution.

```mermaid
flowchart TD
    subgraph "Toplevel System (Toploop)"
        InputSources["Input Sources\n(Stdin, File, String)"] --> SkipShebang["Lexer.skip_hash_bang"]
        SkipShebang --> Parser["Parser Hooks\n(parse_toplevel_phrase ref)"]
        Parser --> Phrases["Parsetree.toplevel_phrase"]
        Phrases --> Preprocess["preprocess_phrase\n(Pparse.apply_rewriters_str)"]
        Preprocess --> Executor["execute_phrase\n(typecheck + evaluation)"]
        Executor --> Printer["Value Printer\n(print_value)"]

        Directives["Directives\n(#use, #load, #install_printer)"] --> Executor
    end

    subgraph "Evaluation Backends (Topeval)"
        Executor --> BytecodeBackend["Bytecode: Bytegen + Meta.reify_bytecode"]
        Executor --> NativeBackend["Native: Tophooks.load (DLL)"]
    end

    subgraph "Context and Environment"
        TypeChecking["Typemod.type_toplevel_phrase"] <--> Executor
        ToplevelEnv["toplevel_env : Env.t ref"] <--> Executor
    end
```

**Sources:** [toplevel/toploop.ml:20-53](), [toplevel/topcommon.ml:193-218]()

---

## Core Components and Data Flow

The toplevel is composed of multiple cooperating modules:

| Component                | Description                                                                                             | Key Functions/Values                                                          |
|--------------------------|-----------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------|
| **Input Handler**        | Reads user input from various sources and normalizes them into a lexbuf with location tracking       | `use_input`, `use_lexbuf` (toplevel/toploop.ml:81-89)                        |
| **Preprocessor**         | Applies PPX or other rewriters to user phrases                                                      | `preprocess_phrase` (toplevel/topcommon.ml:193-205)                          |
| **Typechecker**          | Checks and elaborates toplevel phrases, producing typed AST and updating environment                | `typecheck_phrase` (toplevel/topcommon.ml:207-218)                           |
| **Evaluator**            | Compiles and runs phrase expressions according to backend (bytecode/native)                         | `execute_phrase` (toplevel/byte/topeval.ml:122-180), (toplevel/native/topeval.ml:159-210)|
| **Printer**              | Converts runtime values to structured output trees, supporting user printers                        | `print_value` (toplevel/topcommon.ml:142-143), Genprintval.Make               |
| **Directives Handler**   | Parses and dispatches toplevel directives to special handlers                                       | `add_directive`, `try_run_directive` (toplevel/topdirs.ml)                    |
| **Environment Manager**  | Maintains the persistent typing environment `toplevel_env`                                         | `toplevel_env` reference (toplevel/topcommon.ml:82)                          |

```mermaid
classDiagram
    class Toploop {
      <<Module>>
      +use_input(formatter, input) bool
      +execute_phrase(print_results:bool, formatter, Parsetree.toplevel_phrase) bool
      +toplevel_env : Env.t ref
    }

    class Topeval {
      <<Module>>
      +load_lambda
      +getvalue(name: string) : Obj.t
      +setvalue(name: string, v: Obj.t) : unit
    }

    class Topdirs {
      <<Module>>
      +add_directive(string, directive_fun)
      +dir_load(formatter, string)
      +dir_use(formatter, string)
    }

    class Genprintval {
      <<Module>>
      +outval_of_value(...)
      +install_printer(...)
    }

    Toploop ..> Topeval : "Runs the compiled phrases"
    Toploop ..> Topdirs : "Processes #directives"
    Toploop ..> Genprintval : "Prints evaluation results"
```

**Sources:** [toplevel/toploop.ml:81-101](), [toplevel/topcommon.ml:82-82, 207-218](), [toplevel/topdirs.ml:135-163](), [toplevel/genprintval.ml:132-136]()

---

## Bytecode vs. Native Toplevel Execution

OCaml provides two toplevel implementations with distinct evaluation engines:

### Bytecode Toplevel

- Phrases compile to bytecode instructions (`Bytegen.compile_phrase`).
- Bytecode is emitted in-memory and linked for execution (`Emitcode.to_memory`).
- The compiled closure is invoked inside the runtime (`Meta.reify_bytecode`).
- Values are stored in a toplevel bindings map (`toplevel_value_bindings`) for lookups.

Execution example (simplified data flow):

```
Toplevel phrase
   ↓
Lambda IR (`Translmod.transl_toplevel_definition`)
   ↓
Bytecode instructions (`Bytegen.compile_phrase`)
   ↓
In-memory code + closure via Meta
   ↓
Closure executes; value captured
```

**Relevant code:** [toplevel/byte/topeval.ml:74-108, 122-180]()

### Native Toplevel

- Phrases compile to native code producing a shared object.
- Expressions are named (e.g., `let _$ = expr`) to allow symbol lookup since direct evaluation is not possible.
- Compiled shared object dynamically loaded by `Tophooks.load`.
- The toplevel environment is updated with exported symbols for subsequent evaluation.

Execution example:

```
Typed phrase
   ↓
Named expression inserted (`name_expression`)
   ↓
Native code compilation to DLL
   ↓
DLL dynamically loaded (`Tophooks.load`)
   ↓
Value accessible via global symbol table (`global_symbol`)
```

**Relevant code:** [toplevel/native/topeval.ml:120-210]()

```mermaid
flowchart LR
    Phrase["Toplevel Phrase"]
    ByteLambda["Lambda IR (Translmod)"]
    ByteInstructions["Bytecode Instructions (Bytegen)"]
    LoadCode["Load to memory (Emitcode)"]
    Closure["Closure Evaluation (Meta.reify_bytecode)"]
    ResultBC["Result: runtime value"]

    NativeTyped["Typed Phrase (Typedtree)"]
    NamedExpr["Named Expression (name_expression)"]
    CompileNative["Native code compile"]
    LoadDLL["Dynamic load DLL (Tophooks.load)"]
    ResultNative["Result: value via symbol lookup"]

    Phrase --> ByteLambda --> ByteInstructions --> LoadCode --> Closure --> ResultBC
    Phrase --> NativeTyped --> NamedExpr --> CompileNative --> LoadDLL --> ResultNative
```

**Sources:** [toplevel/byte/topeval.ml:74-108, 122-180](), [toplevel/native/topeval.ml:120-210]()

---

## Directive System

Toplevel directives are special commands prefixed by `#`, processed by `topdirs.ml`. They provide essential environment and compilation controls such as loading files or changing the current directory.

Example directives include:

| Directive        | Type                | Purpose                                 | Source Lines                     |
|------------------|---------------------|-----------------------------------------|---------------------------------|
| `quit`           | `Directive_none`    | Exit the toplevel                       | [topdirs.ml:66-72]()             |
| `directory`      | `Directive_string`  | Add a directory to the load path       | [topdirs.ml:76-93]()             |
| `remove_directory`| `Directive_string` | Remove directory from load path        | [topdirs.ml:96-111]()            |
| `load`           | `Directive_string`  | Load a bytecode object file (`.cmo`)   | [topdirs.ml:135-142]()           |
| `use`            | `Directive_string`  | Execute source phrases from file       | [topdirs.ml:158-168]()           |
| `install_printer`| `Directive_ident`   | Register a custom value printer        | [topdirs.ml:187-202]()           |

Directives are registered using `add_directive` and invoked by the toplevel loop when detected.

```mermaid
flowchart TD
    UserInput["User enters directive #load \"file.cmo\""]
        --> DirectiveTable["Directive Table (topdirs directive_table)"]
        --> Dispatch["Dispatch to directive handler"]
        --> Effect["Perform effect: load file, modify env, etc."]
```

**Sources:** [toplevel/topdirs.ml:35-202](), [toplevel/toploop.mli:49-61]()

---

## Value Printing and Custom Printers

Value printing is a crucial feature for an interactive environment. The toplevel uses `Genprintval` to convert OCaml runtime values (`Obj.t`) paired with type information into structured representations (`Outcometree.out_value`) suitable for pretty printing.

### Generic Printing

- Uses runtime object structure and type expressions.
- Limits on depth and traversal steps avoid infinite recursion.
- Prints primitive values, built-in containers, functions, exceptions, etc.

### User-Defined Printers

- Users can register custom printers for specific types via `#install_printer`.
- These printers override default structural printers.
- Printers are stored in `User_printer.printers` as a list of `(Path.t * printer)` pairs.
- Printing calls query for such printers and fallback to generic otherwise.

### Outcometree

`Outcometree` abstracts printed values and phrases into:

- `Ophr_eval` for evaluated expressions.
- `Ophr_signature` for signatures of definitions.
- `Ophr_exception` for raised exceptions.

The pretty printing backend uses the `Outcometree` structure for consistent output formatting.

```mermaid
flowchart LR
    RuntimeValue["Obj.t + Types.type_expr"]
    UserPrinters["User Printers (User_printer.printers)"]
    GenericPrinter["Generic Structural Printing"]
    Outcometree["Outcometree Representation"]
    PrettyPrinter["Pretty Printer (Oprint.out_value)"]

    RuntimeValue -->|check user printers| UserPrinters
    UserPrinters -->|print if match| Outcometree
    RuntimeValue -->|else| GenericPrinter
    GenericPrinter --> Outcometree
    Outcometree --> PrettyPrinter
```

**Sources:** [toplevel/genprintval.ml:53-126](), [toplevel/genprintval.ml:138-198](), [toplevel/topcommon.ml:142-143](), [toplevel/byte/topeval.ml:133-157]()

---

## The Toplevel Loop

The central loop of the interactive toplevel is implemented in `Toploop.loop`. It:

- Displays a prompt for user input.
- Reads phrases using the parser hooks.
- Preprocesses phrases for rewrites.
- Executes phrases via `execute_phrase`.
- Prints results if successful.
- Handles exceptions and signals.
- Supports EOF and interruption cleanly.

```mermaid
sequenceDiagram
    participant User
    participant Loop as Toploop.loop
    participant Parser as Parser
    participant Executor as execute_phrase
    participant Backend as Topeval
    participant Printer as print_value

    Loop->>User: Display prompt
    User->>Loop: Enter phrase
    Loop->>Parser: Parse phrase
    Parser-->>Loop: Parsetree phrase
    Loop->>Executor: execute_phrase(phrase)
    Executor->>Backend: typecheck + eval
    Backend-->>Executor: Result or Exception
    Executor->>Printer: print_value (if success)
    Printer-->>User: Display output or error
```

`loop` gracefully handles exceptions and manages environment state to maintain a persistent REPL session, running hooks at startup and after setup.

**Sources:** [toplevel/toploop.ml:382-415](), [toplevel/topcommon.ml:220-290](), [toplevel/byte/topeval.ml:122-157]()

---

## Debugger Interaction

The OCaml debugger (`ocamldebug`) shares printing and evaluation code similar to the toplevel but operates over the debuggee's memory space. Printing uses `Genprintval.Make` instantiated with `Debugcom.Remote_value` to inspect remote values.

- Remote evaluation (`eval_address`) finds values on the debug stack or global table.
- Printers can be dynamically loaded in the debugger using mechanisms from `debugger/loadprinter.ml`.

This integration allows consistent printing and user-defined printers between the toplevel and debugger.

**Sources:** [debugger/printval.ml:71-71](), [debugger/eval.ml:43-77](), [debugger/loadprinter.ml:34-63]()

---

# Summary

The OCaml interactive toplevel is a refined system combining parsing, typing, compilation to bytecode or native, dynamic loading, evaluation, and rich output formatting. It features a flexible directive system and supports custom user printers. The bytecode toplevel uses in-memory bytecode execution, while the native toplevel dynamically links compiled native code. The toplevel loop and environment persist across interactions, facilitating an interactive and extensible OCaml experience.

# References and Sources

- toplevel/toploop.ml [20-53](), [81-101](), [382-415]()
- toplevel/topcommon.ml [193-218](), [220-290]()
- toplevel/byte/topeval.ml [74-108](), [122-180]()
- toplevel/native/topeval.ml [120-210]()
- toplevel/topdirs.ml [35-202]()
- toplevel/genprintval.ml [53-126](), [138-198]()
- debugger/printval.ml [71-71]()
- debugger/eval.ml [43-77]()
- debugger/loadprinter.ml [34-63]()

---

# Page: Error Reporting

# Error Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [parsing/location.ml](parsing/location.ml)
- [parsing/location.mli](parsing/location.mli)
- [testsuite/tests/basic-modules/recursive_module_evaluation_errors.ml](testsuite/tests/basic-modules/recursive_module_evaluation_errors.ml)
- [testsuite/tests/typing-warnings/ambiguous_guarded_disjunction.ml](testsuite/tests/typing-warnings/ambiguous_guarded_disjunction.ml)
- [testsuite/tests/typing-warnings/application.ml](testsuite/tests/typing-warnings/application.ml)
- [testsuite/tests/typing-warnings/pr6872.ml](testsuite/tests/typing-warnings/pr6872.ml)
- [testsuite/tests/typing-warnings/pr7297.ml](testsuite/tests/typing-warnings/pr7297.ml)
- [testsuite/tests/warnings/w52.ml](testsuite/tests/warnings/w52.ml)
- [utils/misc.ml](utils/misc.ml)
- [utils/misc.mli](utils/misc.mli)
- [utils/warnings.ml](utils/warnings.ml)
- [utils/warnings.mli](utils/warnings.mli)

</details>



This document describes the error reporting system in the OCaml compiler. It covers how errors, warnings, and alerts are represented, formatted, and displayed to users. The system provides rich error messages with source code locations, contextual highlighting, and structured reporting.

For information about the compiler driver (which invokes the error reporting system), see [Compiler Driver](#6.3).

---

## Overview of the Error Reporting System

The OCaml error reporting system is designed to provide informative, contextual error messages that help developers quickly understand and fix issues in their code. Key components work together across the compilation pipeline:

- **Location System:** Tracks precise source code positions.
- **Warning System:** Configurable mechanism to warn about suspicious code patterns.
- **Error Traces:** Detailed explanations for complex typing errors.
- **Error Formatting:** Structured, hierarchical presentation of error messages.
- **Source Highlighting:** Visual cues for problematic code in context.

The following diagram summarizes the flow and relationships between these components:

```mermaid
flowchart TD
    subgraph "Error Reporting Components"
        Loc["Location System\n(parsing/location.ml)"]
        Warn["Warning System\n(utils/warnings.ml)"]
        ET["Error Traces\n(typing/errortrace.ml)"]
        Report["Report Structure\n(errors, warnings, alerts)"]
        Format["Formatters\n(contextual highlighting, batch printing)"]
    end
    
    subgraph "Input"
        Parser["Parser"]
        Typechecker["Type Checker"]
        Compiler["Compiler Phases"]
    end
    
    subgraph "Output"
        Terminal["Terminal Display"]
        IDE["IDE Integration"]
        Build["Build System"]
    end
    
    Parser -->|"generates" Loc
    Typechecker -->|"generates" Loc
    Typechecker -->|"generates" ET
    Compiler -->|"uses" Loc
    
    Loc -->|"enriches" Report
    Warn -->|"defines" Report
    ET -->|"explains" Report
    Report -->|"formatted by" Format
    Format -->|"output on" Terminal
    Format -->|"integrated with" IDE
    Format -->|"used in" Build
```

Sources: [parsing/location.ml:18-25](), [utils/warnings.ml:21-25](), [typing/errortrace_report.ml:23-40]()

---

## Location System

The location system provides the fundamental mechanism for mapping compiler messages to specific character ranges in source files.

### Location Data Structures

Locations (`Location.t`) describe ranges in source files using the record `Warnings.loc`:

```mermaid
classDiagram
    class "Warnings.loc" {
        +loc_start: Lexing.position
        +loc_end: Lexing.position
        +loc_ghost: bool
    }
    class "Lexing.position" {
        +pos_fname: string
        +pos_lnum: int
        +pos_bol: int
        +pos_cnum: int
    }
    class "Location.t" {
        <<alias>>
    }
    "Location.t" --|> "Warnings.loc" : "is identical to"
    "Warnings.loc" --> "Lexing.position": loc_start
    "Warnings.loc" --> "Lexing.position": loc_end
```

- `loc_start` and `loc_end` mark the start and end positions in the source file.
- `loc_ghost` flags locations that are not directly parsed from the original source (synthetic or approximate) [parsing/location.mli:25-53]().

Locations are created by the lexer and parser at the time of source code analysis and are propagated through all compilation stages to annotate AST nodes with precise source information.

### Source Tracking State

The `Location` module maintains mutable references to track the current input stream:

- `input_name`: Current filename being processed.
- `input_lexbuf`: Current `Lexing.lexbuf` for reading source.
- `input_phrase_buffer`: Used by the toplevel to store the last phrase, facilitating error display in interactive environments.

These help in error reporting for source files, including handling of the toplevel REPL [parsing/location.ml:81-83](), [parsing/location.mli:100-110]().

### Terminal Setup & Output Tracking

`Location` also manages terminal capabilities such as color support setup via `setup_terminal()` [parsing/location.ml:90-93]().

To properly space multiple diagnostics in the terminal or interactive prompt, it maintains a count of newline characters output via `num_loc_lines` and functions like `print_updating_num_loc_lines`. This ensures that consecutive errors or warnings are visually separated [parsing/location.ml:103-143]().

### Path Display and Rewriting

For reproducible builds, absolute paths can be rewritten according to `BUILD_PATH_PREFIX_MAP` environment variable settings. Functions like `rewrite_absolute_path` implement this, enabling path normalization and hiding local paths in error messages [parsing/location.ml:152-190]().

---

## Warning System

The warning system controls detection, representation, and configuration of warnings and translates certain warnings into errors when requested.

### Warning Representation

Warnings are represented by the variant type `Warnings.t` with over 75 constructors representing different categories and scenarios, e.g.:

| Warning Number | Constructor                | Sample Description                     |
| -------------- | -------------------------- | ------------------------------------ |
| 8              | `Partial_match`            | Non-exhaustive pattern match          |
| 11             | `Redundant_case`           | Case in pattern matching that is unused |
| 26             | `Unused_var`               | Unused variable detected               |
| 56             | `Unreachable_case`         | Case in pattern matching that is unreachable |

Each warning is tagged with a unique integer ID and may carry additional string or structured information [utils/warnings.ml:41-118](), [utils/warnings.mli:46-124]().

### Warning Configuration and State

The warning system allows user control over which warnings are active or treated as errors:

- `is_active : t -> bool` queries whether a warning is currently enabled.
- `is_error : t -> bool` signals if a warning should be treated as a compile-time error.
- `parse_options` parses warning configuration options from user flags like `-w`.

The system supports saving and restoring warning states for isolated evaluation of code blocks via backup and restore functions [utils/warnings.mli:128-165](), [utils/warnings.ml:623-644]().

### Alerts

Alerts are specialized warnings (e.g., "deprecated") that carry an explicit message and two source locations indicating the definition and use sites. These are represented by the `alert` record type [utils/warnings.ml:125-126](), [utils/warnings.mli:126-134]().

---

## Error Formatting and Traces

OCaml includes rich presentation of errors, particularly for type errors where difference explanations aid developer comprehension.

### Errortrace: Type Expansion Errors

When the typechecker encounters a unification failure, it produces an `Errortrace.unification` structure that records the chain of type expansions leading to the mismatch. 

The `Errortrace_report` module formats these traces:

- `trace` formats the trace of expansions and differences recursively.
- `explanation_diff` produces user-friendly hints (e.g., suggesting forgotten unit arguments) based on the nature of type incompatibilities, such as expected vs actual arrows or variant types [typing/errortrace_report.ml:23-51](), [typing/errortrace_report.ml:138-155]().

Diagram of error trace generation flow:

```mermaid
flowchart LR
    CtypeUnify["Ctype.unify"]
    UnifyFail["Unification failure"]
    TraceObj["Errortrace.Diff structure"]
    FormatReport["Errortrace_report: formatting"]
    UserHint["Hint to user"]
    
    CtypeUnify --fails--> UnifyFail
    UnifyFail --captured as--> TraceObj
    TraceObj --formatted by--> FormatReport
    FormatReport --produces--> UserHint
```

### Outcometree: Intermediate Pretty-printing

For errors, warnings, and toplevel printing, types and values are internally represented as `Outcometree` values before formatting. This structured representation supports detailed, typed error messages.

Key Outcometree representations include:

- `out_value`: represents runtime values,
- `out_type`: represents type descriptions,
- `out_signature`: for module signatures.

The `Oprint` module contains functions to pretty-print these values to standard formatters [typing/outcometree.mli:25-181](), [typing/oprint.ml:165-190]().

---

## Implementation Details

### Fatal Errors Handling

The compiler handles critical unrecoverable errors via the `Misc.Fatal_error` exception.

Functions:

- `Misc.fatal_errorf`: formatted raise of fatal errors with message [utils/misc.ml:20-24]().
- `Misc.fatal_error`: raise with a simple string [utils/misc.ml:26-26]().

These are used across the compiler for non-recoverable failure points.

### Reporting and Terminal Setup

The `Location` module handles print setup for coloring and spacing:

- `setup_terminal()`: initializes terminal color support [parsing/location.ml:90-93]().
- `print_updating_num_loc_lines`: wraps printing with line count updates to ensure appropriate message spacing [parsing/location.ml:128-143]().
- `rewrite_absolute_path` enables path rewriting for deterministic builds [parsing/location.ml:152-169]().

### Summary of Key Functions and Types

| Module         | Function/Type              | Description                                  |
|----------------|---------------------------|----------------------------------------------|
| `Location`     | `curr`                    | Retrieve current token location from lexbuf [parsing/location.ml:26-30]() |
| `Location`     | `errorf`                  | Create formatted error reports [parsing/location.mli:389-397]() |
| `Warnings`     | `check_fatal`             | Check if warnings are treated as errors [utils/warnings.mli:157-157]() |
| `Misc`         | `try_finally`             | Execute with cleanup, preserving backtrace [utils/misc.ml:30-50]() |
| `Errortrace_report` | `pp_type_expansion`    | Pretty-print type expansion differences [typing/errortrace_report.ml:48-50]() |

---

This error reporting system ensures that compiler diagnostics are precise, informative, and actionable, assisting users in understanding and resolving issues efficiently with contextual source code markup and descriptive messages.

Sources:  
[parsing/location.ml:18-190](),  
[parsing/location.mli:25-110](),  
[utils/warnings.ml:21-124 125-126 623-644](),  
[utils/warnings.mli:46-134 128-130 139-140 157-157](),  
[utils/misc.ml:18-50](),  
[typing/errortrace_report.ml:23-51 138-155](),  
[typing/outcometree.mli:25-181](),  
[typing/oprint.ml:165-190]()

---

# Page: Compiler Driver

# Compiler Driver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [driver/compenv.ml](driver/compenv.ml)
- [driver/compenv.mli](driver/compenv.mli)
- [driver/compile.ml](driver/compile.ml)
- [driver/compile.mli](driver/compile.mli)
- [driver/compile_common.ml](driver/compile_common.ml)
- [driver/compile_common.mli](driver/compile_common.mli)
- [driver/compmisc.ml](driver/compmisc.ml)
- [driver/compmisc.mli](driver/compmisc.mli)
- [driver/errors.ml](driver/errors.ml)
- [driver/main.ml](driver/main.ml)
- [driver/main_args.ml](driver/main_args.ml)
- [driver/main_args.mli](driver/main_args.mli)
- [driver/maindriver.ml](driver/maindriver.ml)
- [driver/optcompile.ml](driver/optcompile.ml)
- [driver/optcompile.mli](driver/optcompile.mli)
- [driver/opterrors.ml](driver/opterrors.ml)
- [driver/optmain.ml](driver/optmain.ml)
- [driver/optmaindriver.ml](driver/optmaindriver.ml)
- [driver/pparse.ml](driver/pparse.ml)
- [driver/pparse.mli](driver/pparse.mli)
- [ocamldoc/odoc_analyse.ml](ocamldoc/odoc_analyse.ml)
- [tools/ocamlcp.ml](tools/ocamlcp.ml)
- [tools/ocamldep.ml](tools/ocamldep.ml)
- [tools/ocamloptp.ml](tools/ocamloptp.ml)
- [typing/printtyped.mli](typing/printtyped.mli)
- [utils/clflags.ml](utils/clflags.ml)
- [utils/clflags.mli](utils/clflags.mli)

</details>



The OCaml Compiler Driver is the central coordinator responsible for parsing command-line arguments, configuring compiler flags and environment, managing compilation parameters, and orchestrating the compilation process from source to output artifacts. It acts as the entry point for the OCaml compiler toolchain, interfacing with both the bytecode and native backends (`ocamlc` and `ocamlopt`), and ensures the compilation phases execute in correct order with appropriate settings.

This page provides a detailed technical explanation of the compiler driver's components including the argument parsing mechanisms (`main_args`), flag management (`clflags`), environment setup (`compenv`), and the compilation orchestration (`compile`, `optcompile`, and shared logic).

---

## Architecture Overview

The compiler driver is composed of these key components:

- **Main Entry Points**: Small wrappers in `main.ml` and `optmain.ml` that invoke the compiler driver logic.
- **Argument Definitions and Parsing** (`main_args.ml`): Defines all command-line compiler options in a modular and composable way.
- **Compiler Flags State** (`clflags.ml`): Stores mutable references to options set by parsed flags and environment variables.
- **Compilation Environment** (`compenv.ml`): Handles environment variables (`OCAMLPARAM`), output file naming, configuration printing, and error handling.
- **Compilation Process Orchestration** (`compile.ml`, `optcompile.ml`, and `compile_common.ml`): Controls the compilation pipeline phases and delegates to backend implementations.

```mermaid
flowchart TB
    subgraph "Compiler Driver Components"
        main["Main Entry Points (driver/main.ml, driver/optmain.ml)"]
        args["Command-Line Arguments (driver/main_args.ml)"]
        flags["Compiler Flags (utils/clflags.ml)"]
        env["Compilation Environment (driver/compenv.ml)"]
        comp["Compilation Process (driver/compile.ml, driver/optcompile.ml)"]
        common["Shared Compile Logic (driver/compile_common.ml)"]
    end

    main --> args
    main --> env
    main --> comp
    args --> flags
    env --> flags
    comp --> common
    comp --> flags

    subgraph "Compilation Pipeline"
        parser["Parsing (Pparse)"]
        typing["Typing (Typemod)"]
        lambda["Lambda IR Generation"]
        backend["Backend (Bytecode or Native)"]
    end

    comp --> parser
    comp --> typing
    comp --> lambda
    comp --> backend
```

**Sources:**  
[driver/main.ml:1-3](), [driver/optmain.ml:1-3](), [driver/main_args.ml:1-150](), [utils/clflags.ml:1-180](), [driver/compenv.ml:1-56](), [driver/compile.ml:1-71](), [driver/optcompile.ml:1-119](), [driver/compile_common.ml:1-115]()

---

## Command-Line Arguments Processing

### Defining Compiler Options: `main_args.ml`

The OCaml compiler defines its command-line interface declaratively within `driver/main_args.ml`. This file declares a rich set of compiler options grouped by purpose and usage. Each option is created via helper functions exposing an `Arg` specification used by OCaml's standard `Arg` module.

Options cover functionalities such as building libraries (`-a`), alert management (`-alert`), interface and implementation input (`-impl`, `-intf`), optimization controls (`-inline`), debugging toggles (`-g`), include paths (`-I`), output naming (`-o`), and many others.

Options are organized into modules and functors to logically separate concerns between bytecode compilation (`ocamlc`), native compilation (`ocamlopt`), the interactive toplevel, and other tools.

```mermaid
classDiagram
    class Main_args {
        +Common_options
        +Core_options
        +Compiler_options
        +Optcommon_options
        +Bytecomp_options
        +Optcomp_options
    }

    class Make_bytecomp_options {
        <<functor>>
        +list(): Arg.spec list
    }

    class Make_optcomp_options {
        <<functor>>
        +list(): Arg.spec list
    }

    class Clflags {
        +objfiles: string list ref
        +include_dirs: string list ref
        +compile_only: bool ref
        +output_name: string option ref
        +native_code: bool ref
        +debug: bool ref
    }

    Main_args --> Make_bytecomp_options: "Defines options for ocamlc"
    Main_args --> Make_optcomp_options: "Defines options for ocamlopt"
    Make_bytecomp_options --> Clflags: "Populates option refs"
    Make_optcomp_options --> Clflags: "Populates option refs"
```

The modularity facilitates reuse and extension of options when building other compiler tools or variants.

**Sources:**  
[driver/main_args.ml:16-118](), [driver/main_args.mli:19-155](), [utils/clflags.ml:30-132]()

---

### Runtime Options State: `clflags.ml`

The parsed options set mutable references in the `utils/clflags.ml` module, acting as the global state for the compilation session. This module contains hundreds of `ref` variables representing flags, parameters, file lists, and other compiler settings.

For example:

- `compile_only : bool ref` toggled by `-c` controls whether files are only compiled without linking.
- `output_name : string option ref` stores `-o` filename override.
- `include_dirs : string list ref` accumulates `-I` include directory entries.
- `native_code : bool ref` indicates whether native compilation (`ocamlopt`) is enabled.

The driver reads these variables throughout compilation to determine phase behavior and pass options to internal subsystems.

**Sources:**  
[utils/clflags.ml:40-132]()

---

## Compilation Environment: `compenv.ml`

`compenv.ml` manages environmental concerns influencing the compilation:

- **Output File Naming:**  
  The function `output_prefix` respects the user-specified `-o` option and whether `-c` (compile only) is set, determining the base name for output files (e.g., `.cmi`, `.cmo`, `.cmx`) [driver/compenv.ml:20-25]().
  
- **Environment Variable `OCAMLPARAM` Parsing:**  
  The environment variable `OCAMLPARAM` can specify compiler flags outside the command line, allowing per-user or per-project default options. The syntax parses two groups of key-value pairs separated by `_` (underscore) to specify "before" and "after" argument overrides [driver/compenv.ml:73-114](). These are applied safely at well-defined stages.

- **Version and Configuration Printing:**  
  Utility functions print version and library path info and stop execution, such as `print_version_and_library` [driver/compenv.ml:27-36]().

- **Error Handling:**  
  Fatal errors and usage mistakes in environment or options result in immediate termination with informative messages [driver/compenv.ml:42-46]().

```mermaid
flowchart LR
    raw_ocamlparam["Env Variable OCAMLPARAM: raw string"]
          --> parse_args["parse_args: splits string using separator"]
    parse_args --> before_args["before '_' options"]
    parse_args --> after_args["after '_' options"]
    before_args --> read_one_param["read_one_param: applies options"]
    after_args --> read_one_param
    read_one_param --> update_clflags["Updates Clflags refs"]
```

**Sources:**  
[driver/compenv.ml:15-115](), [driver/compenv.ml:217-380]()

---

## Compilation Pipelines

The driver orchestrates the compiler phases, moving from source code input to generated code.

### Shared Compilation Logic: `compile_common.ml`

Both the bytecode (`ocamlc`) and native (`ocamlopt`) compilers leverage shared logic in `compile_common.ml` to:

- Initialize environment and flags.
- Preprocess and parse source files to parsetrees.
- Type-check to produce typed trees.
- Apply a backend compilation callback to generate output files.

This common layer ensures consistency and reduces duplication between `compile.ml` and `optcompile.ml`.

**Sources:**  
[driver/compile_common.ml:1-115]()

---

### Bytecode Compilation: `compile.ml`

The bytecode driver, built around `compile.ml`, transforms OCaml source into bytecode objects:

1. **Typedtree to Lambda IR:**  
   Using `Translmod.transl_implementation`, the typedtree is translated into the Lambda intermediate representation [driver/compile.ml:31-44]().

2. **Simplification:**  
   The Lambda IR is simplified with `Simplif.simplify_lambda` [driver/compile.ml:39-40]().

3. **Bytecode Generation:**  
   `Bytegen.compile_implementation` generates bytecode instructions from Lambda IR [driver/compile.ml:40-43]().

4. **Emission to File:**  
   The bytecode is serialized to `.cmo` files with `Emitcode.to_file` [driver/compile.ml:46-59]().

```mermaid
flowchart TD
    Typedtree["Typedtree (from parse/type)"] --> transl["Translmod.transl_implementation"]
    transl --> Lambda["Lambda IR"]
    Lambda --> simpl["Simplif.simplify_lambda"]
    simpl --> Bytegen["Bytegen.compile_implementation"]
    Bytegen --> Bytecode["Bytecode Instructions"]
    Bytecode --> Emit["Emitcode.to_file (.cmo) output"]
```

**Sources:**  
[driver/compile.ml:31-70]()

---

### Native Compilation: `optcompile.ml`

For native compilation, `optcompile.ml` supports two middle-end variants:

- **Flambda Middle-End:**

  When the compiler is configured with flambda optimizations enabled (`Config.flambda = true`), this pipeline uses:

  - `Translmod.transl_implementation_flambda` to translate to the flambda AST [driver/optcompile.ml:35-45]().
  - Simplifies and compiles to assembly with `Asmgen.compile_implementation` using the flambda middle-end [driver/optcompile.ml:46-71]().

- **Classic Clambda Middle-End:**

  Otherwise, the classic pipeline uses:

  - `Translmod.transl_store_implementation` to generate classic Lambda IR [driver/optcompile.ml:76-87]().
  - Simplification and then assembly emission with `Asmgen.compile_implementation` and closure conversion middle-end [driver/optcompile.ml:88-96]().

- Both code paths save compilation metadata (`.cmx` files).

```mermaid
flowchart TD
    Typedtree["Typedtree (from parse/type)"] --> flambda["Translmod.transl_implementation_flambda"]
    flambda --> simplify["Simplif.simplify_lambda"]
    simplify --> asmgen["Asmgen.compile_implementation (Flambda pipeline)"]

    Typedtree -. fallback .-> clambda["Translmod.transl_store_implementation"]
    clambda --> simplify2["Simplif.simplify_lambda"]
    simplify2 --> asmgen2["Asmgen.compile_implementation (Clambda pipeline)"]

    asmgen --> Emit["Emit assembly & save artifacts"]
    asmgen2 --> Emit
```

**Sources:**  
[driver/optcompile.ml:33-119]()

---

## Main Entry Points

The actual executable binaries for compilation exist as minimal wrappers invoking the driver modules:

| Tool         | Entry Point File      | Driver Call                |
|--------------|----------------------|----------------------------|
| `ocamlc`     | `driver/main.ml`     | Calls `Maindriver.main`     |
| `ocamlopt`   | `driver/optmain.ml`  | Calls `Optmaindriver.main`  |
| `ocamldep`   | `tools/ocamldep.ml`  | Calls `Makedepend.main`     |

These entry points initialize I/O and error handling environments before handing off argument processing and compilation orchestration to the driver modules.

**Sources:**  
[driver/main.ml:1-3](), [driver/optmain.ml:1-3](), [tools/ocamldep.ml:1-2]()

---

## Controlling Compiler Passes

The driver supports fine-grained control to stop compilation at a given phase via the `-stop-after` option, configured in `main_args.ml` and stored in `Clflags.Compiler_pass` [driver/main_args.ml:119-125](), [utils/clflags.ml:469-536]().

Possible phases include:

- Parsing
- Typing
- Lambda generation
- Closure conversion (Clambda)
- Flambda optimization
- Cmm intermediate stages
- Linear IR optimization
- Final emit stage

This facility is useful for debugging, optimization inspection, and incremental compilation workflows.

---

## Summary Table: Key Driver Components

| File                         | Purpose                                             |
|------------------------------|-----------------------------------------------------|
| `driver/main_args.ml`         | Defines all compiler command-line options           |
| `utils/clflags.ml`            | Stores global mutable references for compiler flags |
| `driver/compenv.ml`           | Handles environment parsing and output file naming  |
| `driver/compile_common.ml`    | Common compilation front-end logic                   |
| `driver/compile.ml`           | Bytecode compilation orchestration (`ocamlc`)       |
| `driver/optcompile.ml`        | Native compilation orchestration (`ocamlopt`)       |
| `driver/main.ml`, `optmain.ml`| Entry point launching respective drivers            |

---

# Detailed Data Flow Diagram Showing Natural Language Components and Code Entities

```mermaid
flowchart TD
    subgraph Natural_Language_Space
        NL_Main["Main Entry Points"]
        NL_Args["Command-Line Arguments"]
        NL_Flags["Compiler Flags State"]
        NL_Env["Compilation Environment"]
        NL_Compilation["Compilation Process"]
    end

    subgraph Code_Entity_Space
        CE_Main["driver/main.ml\n driver/optmain.ml"]
        CE_MainDriver["Maindriver.main\nOptmaindriver.main"]
        CE_Args["driver/main_args.ml"]
        CE_Flags["utils/clflags.ml"]
        CE_Env["driver/compenv.ml"]
        CE_Common["driver/compile_common.ml"]
        CE_CompileC["driver/compile.ml (ocamlc)"]
        CE_CompileOpt["driver/optcompile.ml (ocamlopt)"]
    end

    NL_Main --> CE_Main
    CE_Main --> CE_MainDriver
    NL_Args --> CE_Args
    NL_Flags --> CE_Flags
    NL_Env --> CE_Env
    NL_Compilation --> CE_Common
    NL_Compilation --> CE_CompileC
    NL_Compilation --> CE_CompileOpt

    CE_Args --> CE_Flags
    CE_Env --> CE_Flags
    CE_CompileC --> CE_Common
    CE_CompileOpt --> CE_Common
```

---

# Conclusion

The OCaml Compiler Driver is a layered coordination system that:

- Defines and parses an extensive set of command-line options (`main_args.ml`).
- Stores and manages global compiler state and flags (`clflags.ml`).
- Handles environment-based configuration, including `OCAMLPARAM` parsing and file naming (`compenv.ml`).
- Orchestrates the compilation phases consistently for bytecode and native backends (`compile.ml`, `optcompile.ml`).
- Exposes simple entry points in binaries for smooth startup (`main.ml`, `optmain.ml`).

Its modular design by segregating concerns into specialized modules ensures robustness and extensibility of the OCaml compilation experience.

---

**Sources:**  
[driver/main.ml:1-3](), [driver/optmain.ml:1-3](), [driver/main_args.ml:1-150](), [driver/main_args.mli:19-155](), [utils/clflags.ml:1-180](), [driver/compenv.ml:1-115](), [driver/compile_common.ml:1-115](), [driver/compile.ml:1-71](), [driver/optcompile.ml:1-119](), [tools/ocamldep.ml:1-2]()

---

# Page: OCamldoc and Documentation Tools

# OCamldoc and Documentation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api_docgen/Compiler_libs.pre.mld](api_docgen/Compiler_libs.pre.mld)
- [api_docgen/Makefile](api_docgen/Makefile)
- [api_docgen/Makefile.common](api_docgen/Makefile.common)
- [api_docgen/Makefile.docfiles](api_docgen/Makefile.docfiles)
- [api_docgen/alldoc.tex](api_docgen/alldoc.tex)
- [api_docgen/ocamldoc/Makefile](api_docgen/ocamldoc/Makefile)
- [api_docgen/odoc/Makefile](api_docgen/odoc/Makefile)
- [debugger/debugger_parser.mly](debugger/debugger_parser.mly)
- [file_formats/cmt_format.ml](file_formats/cmt_format.ml)
- [file_formats/cmt_format.mli](file_formats/cmt_format.mli)
- [man/Makefile](man/Makefile)
- [manual/Makefile](manual/Makefile)
- [manual/README.md](manual/README.md)
- [manual/src/Makefile](manual/src/Makefile)
- [manual/src/allfiles.etex](manual/src/allfiles.etex)
- [manual/src/cmds/Makefile](manual/src/cmds/Makefile)
- [manual/src/cmds/native-debugger.etex](manual/src/cmds/native-debugger.etex)
- [manual/src/cmds/ocamldep.etex](manual/src/cmds/ocamldep.etex)
- [manual/src/cmds/profil.etex](manual/src/cmds/profil.etex)
- [manual/src/cmds/tsan.etex](manual/src/cmds/tsan.etex)
- [manual/src/html_processing/Makefile](manual/src/html_processing/Makefile)
- [manual/src/html_processing/js/search.js](manual/src/html_processing/js/search.js)
- [manual/src/html_processing/scss/_common.scss](manual/src/html_processing/scss/_common.scss)
- [manual/src/html_processing/scss/manual.scss](manual/src/html_processing/scss/manual.scss)
- [manual/src/html_processing/scss/style.scss](manual/src/html_processing/scss/style.scss)
- [manual/src/html_processing/src/common.ml.in](manual/src/html_processing/src/common.ml.in)
- [manual/src/html_processing/src/process_api.ml](manual/src/html_processing/src/process_api.ml)
- [manual/src/html_processing/src/process_manual.ml](manual/src/html_processing/src/process_manual.ml)
- [manual/src/library/builtin.etex](manual/src/library/builtin.etex)
- [manual/src/macros.hva](manual/src/macros.hva)
- [manual/src/macros.tex](manual/src/macros.tex)
- [manual/src/manual.tex](manual/src/manual.tex)
- [manual/src/refman/Makefile](manual/src/refman/Makefile)
- [manual/src/refman/exten.etex](manual/src/refman/exten.etex)
- [manual/src/refman/extensions/arrayliterals.etex](manual/src/refman/extensions/arrayliterals.etex)
- [manual/src/refman/extensions/externaltypes.etex](manual/src/refman/extensions/externaltypes.etex)
- [manual/src/refman/extensions/privatetypes.etex](manual/src/refman/extensions/privatetypes.etex)
- [manual/src/refman/extensions/recursivemodules.etex](manual/src/refman/extensions/recursivemodules.etex)
- [manual/src/tutorials/Makefile](manual/src/tutorials/Makefile)
- [manual/tests/Makefile](manual/tests/Makefile)
- [manual/tools/Makefile](manual/tools/Makefile)
- [manual/tools/transfmain.ml](manual/tools/transfmain.ml)
- [ocamldoc/Changes.txt](ocamldoc/Changes.txt)
- [ocamldoc/odoc.ml](ocamldoc/odoc.ml)
- [ocamldoc/odoc_args.ml](ocamldoc/odoc_args.ml)
- [ocamldoc/odoc_args.mli](ocamldoc/odoc_args.mli)
- [ocamldoc/odoc_ast.ml](ocamldoc/odoc_ast.ml)
- [ocamldoc/odoc_comments.ml](ocamldoc/odoc_comments.ml)
- [ocamldoc/odoc_cross.ml](ocamldoc/odoc_cross.ml)
- [ocamldoc/odoc_dep.ml](ocamldoc/odoc_dep.ml)
- [ocamldoc/odoc_env.ml](ocamldoc/odoc_env.ml)
- [ocamldoc/odoc_html.ml](ocamldoc/odoc_html.ml)
- [ocamldoc/odoc_info.ml](ocamldoc/odoc_info.ml)
- [ocamldoc/odoc_info.mli](ocamldoc/odoc_info.mli)
- [ocamldoc/odoc_latex.ml](ocamldoc/odoc_latex.ml)
- [ocamldoc/odoc_lexer.mll](ocamldoc/odoc_lexer.mll)
- [ocamldoc/odoc_man.ml](ocamldoc/odoc_man.ml)
- [ocamldoc/odoc_merge.ml](ocamldoc/odoc_merge.ml)
- [ocamldoc/odoc_messages.ml](ocamldoc/odoc_messages.ml)
- [ocamldoc/odoc_misc.ml](ocamldoc/odoc_misc.ml)
- [ocamldoc/odoc_misc.mli](ocamldoc/odoc_misc.mli)
- [ocamldoc/odoc_module.ml](ocamldoc/odoc_module.ml)
- [ocamldoc/odoc_ocamlhtml.mll](ocamldoc/odoc_ocamlhtml.mll)
- [ocamldoc/odoc_parser.mly](ocamldoc/odoc_parser.mly)
- [ocamldoc/odoc_search.ml](ocamldoc/odoc_search.ml)
- [ocamldoc/odoc_sig.ml](ocamldoc/odoc_sig.ml)
- [ocamldoc/odoc_str.ml](ocamldoc/odoc_str.ml)
- [ocamldoc/odoc_texi.ml](ocamldoc/odoc_texi.ml)
- [ocamldoc/odoc_text_lexer.mll](ocamldoc/odoc_text_lexer.mll)
- [ocamldoc/odoc_text_parser.mly](ocamldoc/odoc_text_parser.mly)
- [ocamldoc/odoc_to_text.ml](ocamldoc/odoc_to_text.ml)
- [ocamldoc/odoc_type.ml](ocamldoc/odoc_type.ml)
- [ocamldoc/odoc_type.mli](ocamldoc/odoc_type.mli)
- [ocamldoc/odoc_types.ml](ocamldoc/odoc_types.ml)
- [ocamldoc/odoc_types.mli](ocamldoc/odoc_types.mli)
- [stdlib/iarray.ml](stdlib/iarray.ml)
- [stdlib/iarray.mli](stdlib/iarray.mli)
- [testsuite/tests/array-functions/test_iarray.ml](testsuite/tests/array-functions/test_iarray.ml)
- [testsuite/tests/array-functions/test_iarray.reference](testsuite/tests/array-functions/test_iarray.reference)
- [testsuite/tests/lib-array/test_iarray.ml](testsuite/tests/lib-array/test_iarray.ml)
- [testsuite/tests/shapes/aliases.ml](testsuite/tests/shapes/aliases.ml)
- [testsuite/tests/shapes/comp_units.ml](testsuite/tests/shapes/comp_units.ml)
- [testsuite/tests/shapes/functors.ml](testsuite/tests/shapes/functors.ml)
- [testsuite/tests/shapes/incl_md_typeof.ml](testsuite/tests/shapes/incl_md_typeof.ml)
- [testsuite/tests/shapes/more_func.ml](testsuite/tests/shapes/more_func.ml)
- [testsuite/tests/shapes/nested_types.ml](testsuite/tests/shapes/nested_types.ml)
- [testsuite/tests/shapes/open_arg.ml](testsuite/tests/shapes/open_arg.ml)
- [testsuite/tests/shapes/open_struct.ml](testsuite/tests/shapes/open_struct.ml)
- [testsuite/tests/shapes/recmodules.ml](testsuite/tests/shapes/recmodules.ml)
- [testsuite/tests/shapes/rotor_example.ml](testsuite/tests/shapes/rotor_example.ml)
- [testsuite/tests/shapes/shape_size_blowup.ml](testsuite/tests/shapes/shape_size_blowup.ml)
- [testsuite/tests/shapes/simple.ml](testsuite/tests/shapes/simple.ml)
- [testsuite/tests/shapes/typeof_include.ml](testsuite/tests/shapes/typeof_include.ml)
- [testsuite/tests/typing-extensions/iarray.ml](testsuite/tests/typing-extensions/iarray.ml)
- [tools/objinfo.ml](tools/objinfo.ml)
- [tools/ocamlcp_common.ml](tools/ocamlcp_common.ml)
- [tools/sync_stdlib_docs](tools/sync_stdlib_docs)
- [typing/shape.ml](typing/shape.ml)
- [typing/shape.mli](typing/shape.mli)

</details>



This page describes the OCaml documentation infrastructure, focusing on the `ocamldoc` documentation generator and related tools such as `ocamlobjinfo` and shape-based analysis for inspecting compiled artifacts.

---

## OCamldoc: The Documentation Generator

`ocamldoc` converts OCaml source files annotated with documentation comments into human-readable documentation in several formats. Its main role is to parse and analyze OCaml code, extract documentation comments, cross-reference identifiers, and generate formatted output.

### Analysis Pipeline

The analysis pipeline of `ocamldoc` can be broken down into the following key phases:

#### 1. Parsing and Analysis

- For interface files (`.mli`), `ocamldoc` uses the compiler frontend to parse and type-check the signatures, producing a typed signature representation.
- For implementation files (`.ml`), it extracts the typed AST (`Typedtree`) representing the implementation.
- The modules `Odoc_sig` and `Odoc_ast` handle analysis of interface and implementation files, respectively:
  - `Odoc_sig.Analyzed_signature` builds a searchable hash table mapping names to signature items from `.mli` files [ocamldoc/odoc_sig.ml:29-109]().
  - `Odoc_ast.Typedtree_search` similarly indexes structure items from the `Typedtree` for `.ml` files [ocamldoc/odoc_ast.ml:36-120]().

#### 2. Merging

- When both `.mli` and `.ml` files are available, the `Odoc_merge` module merges the interface and implementation documentation information, resolving overlaps and preferring interface documentation by default [ocamldoc/odoc_merge.ml:1-20]().

#### 3. Cross-Referencing

- The `Odoc_cross` module handles resolving intra-document references expressed in documentation comments, such as `{!Module.name}`, into precise, fully qualified names.
- It builds association tables for known modules, types, exceptions, etc., enabling link generation in output backends [ocamldoc/odoc_cross.ml:94-100]().

---

### Data Representation

`ocamldoc` stores extracted information in the `Odoc_info` module, defining the format for structured documentation data:

| Type         | Description                                                                                             | Referenced File/Lines                |
| ------------ | ----------------------------------------------------------------------------------------------------- | ---------------------------------- |
| `text`       | A list of `text_element` that can be raw text, code, bold, italic, links, etc., representing formatted text blocks. | [ocamldoc/odoc_info.mli:34-66]()   |
| `info`       | Container for documentation tags such as author, version, since, deprecated, parameters, exceptions.  | [ocamldoc/odoc_info.mli:95-108]()  |
| `t_module`   | Structured information for a module, including contained values, types, submodules, and annotations.  | [ocamldoc/odoc_module.ml:1-30]()   |

---

### OCamldoc Analysis Pipeline Diagram

```mermaid
graph TD
    subgraph "Source Files"
        ML[".ml File"]
        MLI[".mli File"]
    end

    subgraph "Compiler Frontend"
        PARSER["Parsing & Type Checking"]
        TYPER["Parsing & Type Checking"]
    end

    subgraph "OCamldoc Analysis"
        SIG_ANA["Odoc_sig.Analyzed_signature (interface analysis)"]
        AST_ANA["Odoc_ast.Typedtree_search (implementation analysis)"]
        MERGE["Odoc_merge.merge"]
        CROSS["Odoc_cross.associate (cross-referencing)"]
    end

    subgraph "Documentation Model"
        MOD_INFO["Odoc_module.t_module"]
        VAL_INFO["Odoc_value.t_value"]
    end

    MLI --> PARSER
    ML --> TYPER
    PARSER --> SIG_ANA
    TYPER --> AST_ANA
    SIG_ANA --> MERGE
    AST_ANA --> MERGE
    MERGE --> CROSS
    CROSS --> MOD_INFO
    CROSS --> VAL_INFO
```

**Explanation:**

- `.ml` and `.mli` source files feed into the compiler frontend for parsing and typing.
- `Odoc_sig` analyzes signatures from `.mli` files.
- `Odoc_ast` analyzes typed structures from `.ml` files.
- `Odoc_merge` merges results from interface and implementation analyses.
- `Odoc_cross` adds cross-reference link resolution.
- Resulting structured documentation models are then forwarded for backend generation.

Sources: [ocamldoc/odoc_sig.ml:29-109](), [ocamldoc/odoc_ast.ml:36-120](), [ocamldoc/odoc_info.mli:34-108](), [ocamldoc/odoc_cross.ml:94-100]()

---

## Output Backends

`ocamldoc` supports several output formats, implemented as backend modules which consume the documentation model (`Odoc_info` types) and produce formatted output files.

### HTML Backend

- Implemented in `Odoc_html`.
- Generates HTML pages with links to navigate types, values, modules, and other OCaml entities.
- Uses the `Naming` module for consistent file names and anchor targets for OCaml elements, e.g., `mark_value` for values and `mark_type` for types [ocamldoc/odoc_html.ml:37-68]().
- Supports options like CSS styling, code colorization, and inclusion/exclusion of navigation bars [ocamldoc/odoc_html.ml:27-33]().

### LaTeX Backend

- Implemented in `Odoc_latex`.
- Produces `.tex` documents suitable for PDF generation via `pdflatex`.
- Handles careful escaping of LaTeX special characters, mapping OCaml module hierarchies to LaTeX sectioning commands (`\section`, `\subsection`, etc.) [ocamldoc/odoc_latex.ml:89-163]().
- Supports producing one file per toplevel module and customizing label prefixes for references in LaTeX.

### Man Page Backend

- Implemented in `Odoc_man`.
- Generates traditional groff-formatted man pages.
- Can produce "mini" man pages containing only top-level signatures.
- Provides detailed escaping of content to conform with groff standards [ocamldoc/odoc_man.ml:26-100]().

### Texinfo Backend

- Implemented in `Odoc_texi`.
- Generates Texinfo (`.texi`) files suitable for conversion to GNU Info or HTML via Texinfo utilities.
- Supports creating menus, cross-references, and escapes special characters according to Texinfo syntax [ocamldoc/odoc_texi.ml:16-117](), [ocamldoc/odoc_texi.ml:183-216]().

---

### Generator Backend Relationships

```mermaid
graph LR
    subgraph "Base Generator Class"
        GEN["Odoc_args.extend_generator"]
    end

    subgraph "Output Backends"
        HTML["Odoc_html.html"]
        LATEX["Odoc_latex.latex"]
        MAN["Odoc_man.man"]
        TEXI["Odoc_texi.texi"]
    end

    GEN --> HTML
    GEN --> LATEX
    GEN --> MAN
    GEN --> TEXI

    subgraph "HTML Naming Constants"
        MARK_VAL["mark_value"]
        MARK_TYP["mark_type"]
        MARK_MOD["mark_module"]
    end

    HTML -.-> MARK_VAL
    HTML -.-> MARK_TYP
    HTML -.-> MARK_MOD
```

**Explanation:**

- All backends derive from a base `extend_generator` class in `Odoc_args`.
- HTML, LaTeX, man, and Texinfo backends implement their own formatting logic.
- HTML backend notably depends on naming constants for building links to OCaml entities.

Sources: [ocamldoc/odoc_html.ml:37-68](), [ocamldoc/odoc_latex.ml:89-163](), [ocamldoc/odoc_man.ml:38-100](), [ocamldoc/odoc_texi.ml:184-217]()

---

## Inspection Tools for Compiled Artifacts

OCaml provides tools and mechanisms to inspect information stored in compiled files (`.cmi`, `.cmo`, `.cmx`, `.cmt`, `.cma`, `.cmxa`, `.cmxs`). Documentation generated by `ocamldoc` benefits from analysis of these artifacts, especially `.cmt` files storing typed AST information.

### ocamlobjinfo

- Implemented in `tools/objinfo.ml`.
- Prints detailed metadata about compiled files, including:
  - Unit name, interfaces imported with their CRCs.
  - Required global compilation units.
  - Declared primitives indicating use of unsafe features [tools/objinfo.ml:59-71]().

- Supports flags to control output such as omitting CRCs, code, or approximations.
- Can display information from `.cmi`, `.cmo`, `.cmt` files including dependencies, UID mappings, and semantic shape information [tools/objinfo.ml:103-162]().

### Shape-Based Analysis

- With `.cmt` files (compiled typedtrees), the OCaml compiler emits semantic "shapes" representing the structure and meaning of the code.
- The `file_formats/cmt_format.ml` module stores shapes in `cmt_impl_shape` and tracks identifier occurrences in `cmt_ident_occurrences` for "Go to definition" style tooling [file_formats/cmt_format.ml:49-67]().
- Shapes facilitate fine-grained semantic navigation and uniqueness tracking using UIDs for definitions, used by IDEs and analysis tools (merlin, odoc).
- `ocamlobjinfo` can print UIDs of declarations and dependency graphs between them for precise understanding of artifact structure [tools/objinfo.ml:163-198]().

---

### Compiled Artifact Inspection Diagram

```mermaid
graph TD
    subgraph "Compiled Artifact Files"
        CMI[".cmi Files (Compiled Interfaces)"]
        CMT[".cmt Files (Typedtree + Annotations)"]
        CMO[".cmo/.cmx Files (Bytecode/Native objects)"]
    end

    subgraph "ocamlobjinfo (tools/objinfo.ml)"
        PRINT_CMI["print_cmi_infos"]
        PRINT_CMT["print_cmt_infos"]
        PRINT_CMO["print_cmo_infos"]
        PRINT_UID["UID and Shape info print"]
    end

    subgraph "Shape System"
        UID["Shape.Uid"]
        SHAPE_PRINT["Shape_reduce.print_result"]
    end

    CMI --> PRINT_CMI
    CMT --> PRINT_CMT
    CMO --> PRINT_CMO

    PRINT_CMT --> UID
    PRINT_CMT --> SHAPE_PRINT
    PRINT_CMT --> PRINT_UID
```

**Explanation:**

- `ocamlobjinfo` reads compiled files and displays metadata.
- `.cmt` files provide rich semantic data including shapes and UIDs.
- Shape modules enable semantic printing and UID dependency tracing.

Sources: [tools/objinfo.ml:59-102](), [tools/objinfo.ml:103-162](), [file_formats/cmt_format.ml:49-67](), [typing/shape.ml:1-30]()

---

## OCaml Manual Generation

The OCaml manual is generated using a dedicated toolchain based on extended LaTeX source files (`.etex`). These sources are processed by `tools/ocamltex` to evaluate embedded OCaml code examples and produce the final `.tex` files, which are then compiled to PDF or converted to HTML.

- The manual has multiple parts like tutorials (`tutorials/`), language reference (`refman/`), and tools documentation (`cmds/`).
- Documentation is structured with modular files per language feature or tool.
- The manual generates output in HTML, PDF, and plain text formats [manual/README.md:1-110]().

---

# Summary

OCamldoc is a multi-stage pipeline starting from parsing and typing OCaml source files, extracting annotated documentation, merging interface and implementation information, and resolving cross-references. It outputs richly formatted documentation in HTML, LaTeX, man pages, and Texinfo.

Companion tools like `ocamlobjinfo` provide metadata dumping for compiled artifacts, enriched by the compiler's shape-based semantic analysis. These underpin tooling advances like semantic navigation and accurate cross-referencing.

All output backends share a common architecture that processes the deeply structured internal documentation model, ensuring consistent output across formats.

---

Sources:  
[ocamldoc/odoc_sig.ml:29-109](), [ocamldoc/odoc_ast.ml:36-120](), [ocamldoc/odoc_info.mli:34-108](), [ocamldoc/odoc_cross.ml:94-100](),  
[ocamldoc/odoc_html.ml:27-89](), [ocamldoc/odoc_latex.ml:89-163](), [ocamldoc/odoc_man.ml:26-100](), [ocamldoc/odoc_texi.ml:16-117,184-217](),  
[tools/objinfo.ml:59-102,103-162](), [file_formats/cmt_format.ml:49-67](), [typing/shape.ml:1-30](),  
[manual/README.md:1-110]()

---

# Page: Debugger

# Debugger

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



The OCaml debugger, `ocamldebug`, is a symbolic bytecode debugger providing a rich interactive debugging experience for OCaml bytecode programs. It features a command-line interface with GDB-like commands, supports time-travel debugging using process checkpoints, manages breakpoints via symbol and event data extracted from the debuggee, and prints OCaml values by carefully reconstructing their representations using type information. This page describes the design, architecture, and key implementation details of the OCaml bytecode debugger.

## Overview and Execution Model

The debugger is implemented as a separate process distinct from the debugged program (the "debuggee"). Communication between the debugger and debuggee processes occurs over a socket, mediated by the `Debugcom` module [`debugger/debugcom.ml:1-10`]().

The main components of the debugger include:

- **Command Line Interface (CLI):** Managed primarily by `Debugger_command_line` (`command_line.ml`), which handles input parsing, maps commands to actions, and orchestrates other modules [`debugger/command_line.ml:51-150`]().

- **Time-Travel Debugging:** Implemented by the `Time_travel` module (`time_travel.ml`) in conjunction with checkpoint management, this subsystem maintains multiple debuggee process checkpoints, allowing the user to step forward and backward through the program's execution [`debugger/time_travel.ml:17-222`]().

- **Symbol and Event Management:** The `Symbols` module (`symbols.ml`) loads and organizes debugging symbols extracted from the bytecode executable's `.DBUG` section. It indexes debug events by program counter (PC) addresses and modules, supporting breakpoint placement and source analysis [`debugger/symbols.ml:17-197`]().

- **Value Evaluation and Printing:** Managed by modules such as `Eval` (`eval.ml`), which locates runtime values at given addresses, and `Printval` (`printval.ml`) with the generic value printing logic implemented by `Genprintval` (`genprintval.ml`). These cooperate to read and display OCaml values in the debuggee's memory [`debugger/eval.ml:40-170`]() and [`debugger/printval.ml:17-100`]().

- **User-Defined Printers:** The `Loadprinter` module (`loadprinter.ml`) allows loading external printer functions dynamically into the debugger, enhancing the value printing capabilities [`debugger/loadprinter.ml:1-135`]().

This architecture supports a powerful debugging experience for OCaml bytecode programs.

### High-Level Architecture Diagram (Natural Language to Code Entities)

```mermaid
graph TD
  subgraph Debugger_Process
    CLI["Command_line (command_line.ml)"]
    TT["Time_travel (time_travel.ml)"]
    CP["Checkpoints"]
    SYMB["Symbols (symbols.ml)"]
    PV["Printval (printval.ml)"]
    EV["Eval (eval.ml)"]
    LP["Loadprinter (loadprinter.ml)"]
    DC["Debugcom (debugcom.ml)"]

    CLI --> TT
    CLI --> PV
    CLI --> SYMB
    CLI --> LP
    TT --> CP
    CP --> DC
    EV --> DC
    PV --> EV
    PV --> SYMB
    LP --> PV
  end

  subgraph Debuggee_Processes
    CurrentCP["Current Checkpoint Process (PID X)"]
    OtherCP1["Checkpoint Process (PID Y)"]
    OtherCP2["Checkpoint Process (PID Z)"]
  end

  DC <-->|Socket Communication| CurrentCP
  CurrentCP -.fork.-> OtherCP1
  OtherCP1 -.fork.-> OtherCP2
```

_Sources: [`debugger/command_line.ml:51-130`](), [`debugger/time_travel.ml:17-70,95-160`](), [`debugger/symbols.ml:17-200`](), [`debugger/printval.ml:17-100`](), [`debugger/eval.ml:40-170`](), [`debugger/loadprinter.ml:1-66`](), [`debugger/main.ml:16-50`]()

## Time-Travel Debugging

### Implementation and Data Flow

`ocamldebug` supports backward as well as forward stepping by using *checkpoints*, each representing a frozen process image of the debuggee at a particular execution time (measured in bytecode instructions executed).

- Checkpoints are managed as a sorted list by increasing time in the `Checkpoints` data structure [`debugger/time_travel.ml:17-70`]().

- Each checkpoint corresponds to a forked debuggee process, connected via a socket. The debugger can switch between these checkpoints to "time travel" — enabling stepping backward by selecting an earlier checkpoint and advancing forward to the target execution time [`debugger/time_travel.ml:95-160`](), [`debugger/main.ml:30-55`]().

- The debugger maintains the `current_checkpoint` reference (`Time_travel.current_checkpoint`) representing the active debuggee process.

- When the user requests to go back to an earlier time (`go_to time`), the debugger finds the nearest checkpoint at or before the requested time, switches the debuggee to that checkpoint, and replays execution forward as needed [`debugger/time_travel.ml:205-222`](), effectively simulating instruction-level reverse debugging.

- Checkpoints are periodically pruned to limit system resource consumption based on the user-configured maximum number of checkpoints (default 15), balancing time-travel granularity against resource usage [`debugger/time_travel.ml:189-199`](), [`debugger/main.ml:150-165`]()

### Time Travel Control Flow

```mermaid
sequenceDiagram
  participant Dbg as Debugger
  participant CPList as Checkpoint List
  participant Debuggee as Debuggee (Process)
  
  Dbg->>CPList: find_checkpoint_before(time)
  CPList-->>Dbg: checkpoint_to_use
  Dbg->>Debuggee: switch to checkpoint_to_use (via sockets)
  Dbg->>Debuggee: run forward from checkpoint time to target time
  Debuggee-->>Dbg: report execution status
```

_Sources: [`debugger/time_travel.ml:130-222`](), [`debugger/main.ml:32-100`]()

## Breakpoints and Symbol Management

### Symbol Loading

The debugger reads debugging symbols from the `.DBUG` section of the bytecode executable file. The `Symbols` module provides these functions:

- `read_symbols` reads and restores the symbol tables, relocates event offsets relative to the code fragment, and partitions events by module [`debugger/symbols.ml:67-123`]()

- It maintains several lookup tables:
  - `events_by_pc`: maps a program counter (`pc`) to a debug event.
  - `events_by_module`: maps module names to the array of debug events.
  - `all_events_by_module`: maps module names to lists of all events (including non-breakpoint pseudo-events) [`debugger/symbols.ml:32-40`]().

### Breakpoint Handling

- Breakpoints are represented as records attached to debug events that correspond to specific points in the code (e.g., function entry, line numbers) [`debugger/command_line.ml:126-148`]()

- Adding a breakpoint via command-line commands uses helper functions like `add_breakpoint_at_pc` which creates a breakpoint on a given program counter by first locating a debug event (`any_event_at_pc pc`) and then registering the breakpoint [`debugger/command_line.ml:126-134`]()

- The separate `Breakpoints` module (not detailed here) manages breakpoint insertion, removal, and activation during execution.

### Symbol and Breakpoint Data Flow

```mermaid
sequenceDiagram
    participant CLI as Command Line
    participant SYMB as Symbols
    participant BKPT as Breakpoints
    participant Debuggee

    CLI->>SYMB: read_symbols(program_file)
    SYMB->>SYMB: parse Debug sections, relocate events
    CLI->>BKPT: new_breakpoint(event)
    BKPT->>Debuggee: enable_breakpoint at pc
    Debuggee-->>BKPT: stop_execution_at_breakpoint
    BKPT-->>CLI: notify breakpoint_hit
```

_Sources: [`debugger/symbols.ml:67-123`](), [`debugger/command_line.ml:126-148`](), [`debugger/main.ml:32-60`]().

## Value Printing

### Evaluation of Expressions

- To print a value, the debugger first needs to evaluate an OCaml expression in the current debugging environment to obtain its address in the debuggee's memory. This is performed by the `Eval` module [`debugger/eval.ml:43-83,90-111`]()

- The `Eval.address` function handles resolving variables by inspecting global, local stack, or closure environments, using information in debug events to find values [`debugger/eval.ml:43-83`]()

- It returns a `Remote_value.t` handle that represents a pointer or value on the debugged process.

### Accessing Remote Values

- Remote values are accessed through the `Debugcom.Remote_value` interface that manages reading of raw memory from the debuggee process via the communication socket [`debugger/debugcom.ml`]() (not detailed here).

### Printing Formatted Values

- The `Printval` module, leveraging the generic printer from `Genprintval`, reconstructs and pretty-prints OCaml values according to their types [`debugger/printval.ml:17-98`](), [`toplevel/genprintval.ml:18-70`]()

- `Printval.print_value` traverses the runtime representation accessed remotely and formats the value with type information recovered from symbols.

- Named values that are too complex to print fully are given symbolic names and can be referred to later [`debugger/printval.ml:25-45`]()

### Custom User Printers

- Users can load external printer functions dynamically using `load_printer`, managed by `Loadprinter` [`debugger/loadprinter.ml:30-66`]()

- The debugger loads bytecode modules (.cmo or .cma) into its own address space and attempts to install their printers for rendering values of specific types, improving debugging output quality.

### Value Printing Data Flow Diagram

```mermaid
graph LR
  subgraph Debugger
    EV[Eval.expression]
    AD[Eval.address]
    RV[Debugcom.Remote_value]
    PV[Printval.print_value]
    GP[Genprintval.Make]
    LP[Loadprinter]
  end
  subgraph Debuggee_Process
    MEM["Process Memory"]
  end

  EV --> AD --> RV
  RV <--> MEM
  RV --> PV --> GP
  LP --> PV
  PV --> "User Display"
```

_Sources: [`debugger/eval.ml:43-111`](), [`debugger/printval.ml:17-98`](), [`toplevel/genprintval.ml:16-80`](), [`debugger/loadprinter.ml:30-66`]()

## Command-Line Interface

`ocamldebug` offers a rich set of commands via a command-line interface reminiscent of GDB's interaction style. The CLI is managed in `command_line.ml`.

### Command Structure

- Commands are represented as `dbg_instruction` records that define:
  - `instr_name`: The command string.
  - `instr_action`: The function executed on command invocation.
  - `instr_help`: Documentation string.
  - `instr_repeat`: Whether the command can be repeated by user input ('Enter').
  - `instr_prio`: Priority flag affecting command matching.

- The list of all commands is stored in a global reference `instruction_list` [`debugger/command_line.ml:51-60`]()

### Key Commands Summary

| Command        | Corresponding Function          | Description                                                |
|----------------|--------------------------------|------------------------------------------------------------|
| `run`          | `instr_run`                    | Start or restart execution from time 0                     |
| `step`         | `instr_step`                   | Execute a single instruction (step into)                   |
| `next`         | `instr_next`                   | Step over source lines (step to next event in same frame)  |
| `backstep`     | `instr_backstep`               | Step backward one instruction                               |
| `break`        | `instr_break`                  | Set a breakpoint at a specified source location or function|
| `print`        | `instr_print`                  | Evaluate and print an expression in current environment    |
| `goto`         | `instr_goto`                   | Jump to a specified execution time                          |
| `quit`         | `dir_quit` (in toplevel directives) | Exit the debugger                                         |

### Command Handling Flow

- When a user enters a command line, the input is lexed (`Debugger_lexer`), then matched against the available commands using prefix matching [`debugger/command_line.ml:170-212`]()

- The corresponding action function is invoked, which performs the requested operation possibly involving breakpoints, time travel, or printing.

- Errors such as unknown or ambiguous commands are reported immediately [`debugger/command_line.ml:77-120`]()

### CLI Command Data Flow Diagram

```mermaid
graph TD
  UserInput["User Input Line"] --> Lexer["Debugger_lexer"]
  Lexer --> Parser["Command Parser (command_line.ml)"]
  Parser --> MatchCmd["Match command in instruction_list"]
  MatchCmd -->|Found| Action["Execute instr_action"]
  Action --> CmdModules["Time_travel, Breakpoints, Printval, etc."]
  CmdModules --> Output["Output / Debugger feedback"]
  MatchCmd -->|Unknown| Error["Error message"]
```

_Sources: [`debugger/command_line.ml:51-75,170-212`]()

---

This detailed overview reveals how the OCaml bytecode debugger combines interaction, symbolic information, and process control to provide a powerful environment for inspecting and controlling OCaml program execution.

# References

- `command_line.ml`: Command parsing and instruction dispatch
- `time_travel.ml`: Time-travel checkpoint management and process control
- `symbols.ml`: Symbol table loading and event mapping for source debugging
- `eval.ml`: Expression evaluation and memory access
- `printval.ml` and `genprintval.ml`: Value printing using type-driven reconstruction
- `loadprinter.ml`: Dynamic loading of user-defined value printers
- `main.ml`: Debugger main loop and command execution cycle

% END OF PAGE %

---

# Page: Lexer and Parser Generators

# Lexer and Parser Generators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.menhir](Makefile.menhir)
- [lex/common.ml](lex/common.ml)
- [lex/common.mli](lex/common.mli)
- [lex/compact.ml](lex/compact.ml)
- [lex/lexer.mll](lex/lexer.mll)
- [lex/lexgen.ml](lex/lexgen.ml)
- [lex/lexgen.mli](lex/lexgen.mli)
- [lex/main.ml](lex/main.ml)
- [lex/output.ml](lex/output.ml)
- [lex/output.mli](lex/output.mli)
- [lex/outputbis.ml](lex/outputbis.ml)
- [lex/outputbis.mli](lex/outputbis.mli)
- [lex/parser.mly](lex/parser.mly)
- [lex/syntax.ml](lex/syntax.ml)
- [lex/syntax.mli](lex/syntax.mli)
- [testsuite/tests/tool-lexyacc/chars.mll](testsuite/tests/tool-lexyacc/chars.mll)
- [yacc/closure.c](yacc/closure.c)
- [yacc/defs.h](yacc/defs.h)
- [yacc/error.c](yacc/error.c)
- [yacc/lalr.c](yacc/lalr.c)
- [yacc/lr0.c](yacc/lr0.c)
- [yacc/main.c](yacc/main.c)
- [yacc/mkpar.c](yacc/mkpar.c)
- [yacc/output.c](yacc/output.c)
- [yacc/reader.c](yacc/reader.c)
- [yacc/skeleton.c](yacc/skeleton.c)
- [yacc/symtab.c](yacc/symtab.c)
- [yacc/verbose.c](yacc/verbose.c)

</details>



This page explains the OCaml lexer and parser generators: `ocamllex` and `ocamlyacc`. It covers their input formats, the construction of deterministic finite automata (DFAs) for lexers, the LALR(1) parsing tables for parsers, and how these tools are used in building the OCaml compiler frontend.

---

## 1. ocamllex: Lexer Generator

`ocamllex` is a tool to generate lexical analyzers from a set of regular expressions paired with semantic actions. It converts regular expressions into DFAs for efficient scanning.

### 1.1 Input Format and Parsing

The source input to `ocamllex` is a `.mll` file describing:

- Optional header code embedded verbatim in output.
- Named regular expressions.
- Lexer rules (entry points) with associated semantic actions.
- Optional trailer code appended at the end.

The lexical analyzer for `.mll` files is itself written in OCaml and bootstrapped using `ocamllex`:

- The lexer is defined in `lex/lexer.mll`, which tokenizes the `.mll` input language including keywords like `rule`, `parse`, identifiers, strings, and actions in braces [lex/lexer.mll:16-197]().
- The parser is written in Menhir (`.mly` file `lex/parser.mly`) and defines the grammar for lexer definitions, supporting headers, named regexps, refill handlers, and multiple lexer rules, including support for `shortest` matching [lex/parser.mly:91-206]().
  
This structure enables `ocamllex` to parse definitions flexibly with semantic checks and location tracking.

### 1.2 DFA Generation and Optimization

The core DFA generation logic resides in `lex/lexgen.ml`, which operates on a deep abstract syntax of regular expressions:

- Regular expressions are encoded as algebraic data types with constructs like `Empty`, `Chars`, `Seq`, `Alt`, and `Star` [lex/lexgen.ml:30-38]().
- Variable bindings (`as` clauses in regexps) are analyzed to detect optional variables, double bindings, and whether variables correspond to single characters [lex/lexgen.ml:133-225]().
- The automaton is constructed with states representing position sets, supporting memory operations for tracking variable bindings and backtracking as needed.
- The resulting DFA's transition tables are compacted via table compression techniques implemented in `lex/compact.ml` to optimize size and speed.

Two output modes are supported:

- The default mode outputs compact transition tables as encoded string arrays, which rely on the OCaml `Lexing` module's interpreted engine [lex/output.ml:36-84]().
- The `-ml` mode outputs fully expanded OCaml code implementing the automaton as functions without using the interpreted engine, potentially yielding faster lexers [lex/outputbis.ml:21-190]().

### 1.3 Code Generation and Data Flow

The generation pipeline involves these stages:

| Component      | Responsibility                              | Key Functions/Files                           |
|----------------|--------------------------------------------|----------------------------------------------|
| Frontend       | Parse `.mll` source to internal AST       | `Parser.lexer_definition` [lex/main.ml:95]()|
| DFA Construction | Build DFA from regexps                     | `Lexgen.make_dfa` [lex/main.ml:96]()         |
| Table Compaction | Compress transition tables                | `Compact.compact_tables`                      |
| Backend        | Emit OCaml code or transition tables      | `Output.output_lexdef` / `Outputbis.output_lexdef` [lex/main.ml:110-111]() |

**DFA Generation Flow in ocamllex**

```mermaid
graph LR
  A[.mll Source File]
  B[Lexical Analysis: lex/lexer.mll]
  C[Parsing to LexerDefinition: lex/parser.mly]
  D[Deep Regexp AST: lex/lexgen.ml]
  E[DFA Construction: Lexgen.make_dfa]
  F[Table Compaction: lex/compact.ml]
  G[Code Output: lex/output.ml or lex/outputbis.ml]

  A --> B --> C --> D --> E --> F --> G
```

Sources: [lex/lexer.mll:16-197](), [lex/parser.mly:91-206](), [lex/lexgen.ml:30-81](), [lex/output.ml:36-84](), [lex/outputbis.ml:18-210](), [lex/main.ml:74-115]().

---

## 2. ocamlyacc: Parser Generator

`ocamlyacc` is a parser generator producing LALR(1) parsers from context-free grammar definitions, similar to the classic Berkeley Yacc. It is implemented in C to output OCaml code encapsulating parsing tables and semantic actions.

### 2.1 Implementation Structure

The main source files include:

- **Reader (`yacc/reader.c`)**: Parses `.mly` grammars, managing symbol tables, rules, and actions. It reads grammar rules, handling token precedence, associativity, and action code embedding [yacc/reader.c:22-156]().
- **Symbol and Definitions (`yacc/defs.h`)**: Defines key data structures like `bucket` which represents symbols and rules, and associated flags for precedence and associativity [yacc/defs.h:136-152]().
- **Parser Table Generator**: In separate C files (`yacc/lr0.c`, `yacc/lalr.c`), the LR(0) and LALR(1) state machines are constructed.
- **Output (`yacc/output.c`)**: Outputs OCaml source code containing parsing tables (`yylhs`, `yylen`, `yydefred`, `yytable`, `yycheck`) and the semantic action array `yyact` [yacc/output.c:62-95]().

These steps collectively implement the Yacc parsing algorithm generating a compact optimized parser.

### 2.2 Table Construction

Generated files contain:

| Table       | Description                               | Location in Code         |
|-------------|-------------------------------------------|-------------------------|
| `yylhs`     | Left-hand sides of grammar rules          | `output_rule_data()` [yacc/output.c:119-121]() |
| `yylen`     | Lengths of RHS for each rule               | `output_rule_data()` [yacc/output.c:139-141]() |
| `yydefred`  | Default reduction per state                | `output_yydefred()` [yacc/output.c:165-166]() |
| `yytable` & `yycheck` | Parser transition and validation tables | `output_actions()` [yacc/output.c:209-212]() |
| `yyact`     | Semantic action functions array            | `output()` and `output_semantic_actions()` [yacc/output.c:79-90]() |

The grammar is transformed into shift-reduce tables, encoding parse decisions into efficient data structures.

### 2.3 Integration with OCaml

The generated parser OCaml module uses a runtime parsing loop that interprets these tables:

- Symbol information corresponds to `bucket` structures defined in `yacc/defs.h`.
- Semantic actions are compiled landmarks, each wrapped in OCaml functions stored in the `yyact` array.
- The parser dispatches actions based on parser states and lookahead tokens.

**OCamlyacc Code Entity Map**

```mermaid
graph TD
  subgraph LogicSpace
    GrammarInput["Input Grammar (.mly)"]
    TableGen["Table Generation"]
    ActionGen["Semantic Actions"]
  end

  subgraph CCodeSpace["C code (yacc/)"]
    Reader["reader.c: read_grammar()"]
    Output["output.c: output()"]
    Bucket["struct bucket (defs.h)"]
  end

  subgraph OutputSpace["Output OCaml (.ml)"]
    YYAct["let yyact = [| ... |]"]
    YYTables["let yytables = ..."]
  end

  GrammarInput --> Reader
  Reader --> Bucket
  Bucket --> TableGen
  TableGen --> Output
  Output --> YYTables
  Reader --> ActionGen
  ActionGen --> Output
  Output --> YYAct
```

Sources: [yacc/reader.c:22-156](), [yacc/defs.h:136-152](), [yacc/output.c:62-95](), [yacc/main.c:69-79]().

---

## 3. Use in the OCaml Compiler

### 3.1 The Menhir Transition for Parsing

Although `ocamlyacc` was historically the OCaml parser generator, the OCaml compiler now primarily uses **Menhir**, a modern LR(1) parser generator, for its main parser. This transition leverages Menhir's enhanced error reporting and extensibility.

- The compiler grammar `parsing/parser.mly` is processed by Menhir with flags enabling strict checking, derivation of useful error messages, and generation of inference for semantic actions.
- Build rules labeled `promote-menhir` in `Makefile.menhir` produce a stable parser located in the `boot/menhir/` directory. This helps the bootstrapping process by allowing the compiler to build itself reliably with a fixed parser artifact.
- The `promote-menhir` target applies sed substitutions to sanitize absolute paths in generated files for reproducible builds [Makefile.menhir:86-100]().

### 3.2 Project Structure and Role

| Directory | Purpose                           |
|-----------|---------------------------------|
| `lex/`    | Source of `ocamllex` lexer tool |
| `yacc/`   | Source of `ocamlyacc` parser tool (C code) |
| `parsing/`| OCaml compiler frontend's lexer (`lexer.mll`) and parser (`parser.mly`) definitions |
| `boot/`   | Generated lexer/parser artifacts used during bootstrapping |

**Parser Build Process**

```mermaid
graph LR
  Source["parsing/parser.mly"]
  Menhir["Menhir Parser Generator"]
  Sed["sed (Path Fixups)"]
  BootML["boot/menhir/parser.ml"]
  BootMLI["boot/menhir/parser.mli"]

  Source -- "MENHIRFLAGS" --> Menhir
  Menhir --> Sed
  Sed --> BootML
  Sed --> BootMLI
```

### 3.3 Use of `ocamllex` and `ocamlyacc`

- The compiler uses `ocamllex` to generate lexers such as the one in `parsing/lexer.mll`. This lexer handles OCaml syntax tokens.
- Parser generation is now primarily done via Menhir but historically `ocamlyacc` was used and remains present to support legacy parts and tools.
- Both tools play a crucial role in bootstrap and tooling infrastructures of the OCaml system.

Sources: [Makefile.menhir:86-100](), [lex/main.ml:74-115](), [yacc/main.c:69-79]().

---

# Summary

- `ocamllex` takes `.mll` files describing lexing rules as regular expressions with semantic actions, and produces efficient DFA-based scanners in OCaml source form.
- `ocamlyacc` consumes `.mly` grammar files and produces tables for an LALR(1) parser along with semantic actions as an OCaml module, implemented via C modules.
- The OCaml compiler now primarily uses Menhir for parsing, with build infrastructure to manage parser promotion and bootstrapping.
- The sources for `ocamllex` and `ocamlyacc` reflect classical and robust implementations of lexer and parser generation integrated tightly with the OCaml toolchain.

---

# Sources

- `lex/lexer.mll:16-197`  
- `lex/parser.mly:91-206`  
- `lex/lexgen.ml:30-81`  
- `lex/output.ml:36-84`  
- `lex/outputbis.ml:18-210`  
- `lex/main.ml:74-115`  
- `yacc/reader.c:22-156`  
- `yacc/defs.h:136-152`  
- `yacc/output.c:62-95`  
- `yacc/main.c:69-79`  
- `Makefile.menhir:86-100`

---

# Page: File Formats and Object Files

# File Formats and Object Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asmcomp/afl_instrument.ml](asmcomp/afl_instrument.ml)
- [asmcomp/cmm_helpers.ml](asmcomp/cmm_helpers.ml)
- [asmcomp/cmm_helpers.mli](asmcomp/cmm_helpers.mli)
- [asmcomp/strmatch.ml](asmcomp/strmatch.ml)
- [asmcomp/strmatch.mli](asmcomp/strmatch.mli)
- [file_formats/cmo_format.mli](file_formats/cmo_format.mli)
- [file_formats/cmt_format.ml](file_formats/cmt_format.ml)
- [file_formats/cmt_format.mli](file_formats/cmt_format.mli)
- [file_formats/cmx_format.mli](file_formats/cmx_format.mli)
- [file_formats/cmxs_format.mli](file_formats/cmxs_format.mli)
- [middle_end/compilenv.ml](middle_end/compilenv.ml)
- [middle_end/compilenv.mli](middle_end/compilenv.mli)
- [runtime/caml/gc_stats.h](runtime/caml/gc_stats.h)
- [runtime/caml/globroots.h](runtime/caml/globroots.h)
- [runtime/dynlink_nat.c](runtime/dynlink_nat.c)
- [runtime/gc_stats.c](runtime/gc_stats.c)
- [runtime/globroots.c](runtime/globroots.c)
- [testsuite/tests/shapes/aliases.ml](testsuite/tests/shapes/aliases.ml)
- [testsuite/tests/shapes/comp_units.ml](testsuite/tests/shapes/comp_units.ml)
- [testsuite/tests/shapes/functors.ml](testsuite/tests/shapes/functors.ml)
- [testsuite/tests/shapes/incl_md_typeof.ml](testsuite/tests/shapes/incl_md_typeof.ml)
- [testsuite/tests/shapes/more_func.ml](testsuite/tests/shapes/more_func.ml)
- [testsuite/tests/shapes/nested_types.ml](testsuite/tests/shapes/nested_types.ml)
- [testsuite/tests/shapes/open_arg.ml](testsuite/tests/shapes/open_arg.ml)
- [testsuite/tests/shapes/open_struct.ml](testsuite/tests/shapes/open_struct.ml)
- [testsuite/tests/shapes/recmodules.ml](testsuite/tests/shapes/recmodules.ml)
- [testsuite/tests/shapes/rotor_example.ml](testsuite/tests/shapes/rotor_example.ml)
- [testsuite/tests/shapes/shape_size_blowup.ml](testsuite/tests/shapes/shape_size_blowup.ml)
- [testsuite/tests/shapes/simple.ml](testsuite/tests/shapes/simple.ml)
- [testsuite/tests/shapes/typeof_include.ml](testsuite/tests/shapes/typeof_include.ml)
- [tools/objinfo.ml](tools/objinfo.ml)
- [typing/shape.ml](typing/shape.ml)
- [typing/shape.mli](typing/shape.mli)

</details>



The OCaml compiler system employs a set of binary file formats designed to store compiled interfaces, bytecode and native-code objects, and rich typing and semantic metadata. These artifacts form the backbone of the compilation process and support advanced tooling by providing persistent type information and structure descriptions.

This page provides a high-level overview of these file formats, their roles, and how they relate to one another in the OCaml toolchain. For detailed technical explanations, including binary layout, header formats, and exact serialization semantics, see the child pages:
- [Compiled Interface and Object Formats](#7.1)
- [Shapes and UIDs](#7.2)

---

## Overview of OCaml Binary Artifacts

The OCaml compiler produces several key file formats during compilation. These files serve as inputs and outputs for the bytecode and native code compilers, and as metadata stores for development tools such as Merlin and odoc.

| Extension | Description               | Typical Contents                         |
|-----------|---------------------------|----------------------------------------|
| `.cmi`    | Compiled interface         | Exported signatures, type information  |
| `.cmo`    | Bytecode object            | Bytecode instructions, linking info    |
| `.cma`    | Bytecode library archive   | Archive of multiple `.cmo` units        |
| `.cmx`    | Native-code object         | Native code, cross-module optimization |
| `.cmxa`   | Native-code library        | Archive of `.cmx` and `.o/.obj` files   |
| `.cmxs`   | Native plugin (shared object) | Dynamically loadable native code       |
| `.cmt`/`.cmti` | Typedtree and semantic metadata | Typed AST, environment, shapes, UIDs  |

### Magic Numbers

Each OCaml binary file format starts with a *magic number*—a unique string to identify the format and version compatibility. These magic numbers are defined and maintained in the `Config` module and ensure that files are decoded correctly only by matching OCaml tool versions [file_formats/cmt_format.ml:28-30]().

---

## Compiler Artifact Generation Flow

The following diagram summarizes how the OCaml frontend and compiler drivers produce these various binary artifacts:

```mermaid
title "OCaml Compiler Artifact Generation Flow"
graph TD
  subgraph frontend[Frontend (Parsing & Typing)]
    MLI["Interface Source (.mli)"]
    ML["Implementation Source (.ml)"]
  end

  subgraph driver["Compiler Drivers"]
    OCAMLC["ocamlc (Bytecode Compiler)"]
    OCAMLOPT["ocamlopt (Native-Compile Driver)"]
  end

  subgraph binary["Binary Artifacts"]
    CMI[".cmi (Compiled Interface)"]
    CMO[".cmo (Bytecode Object)"]
    CMX[".cmx (Native Object)"]
    CMT[".cmt / .cmti (Typedtree and Metadata)"]
    CMA[".cma (Bytecode Library)"]
    CMXA[".cmxa (Native Archive)"]
    CMXS[".cmxs (Native Plugin)"]
  end

  MLI -->|Typechecking & Interface Generation| OCAMLC
  MLI --> OCAMLOPT
  ML -->|Typed & Compiled| OCAMLC
  ML --> OCAMLOPT

  OCAMLC --> CMI
  OCAMLC --> CMO
  OCAMLC --> CMT

  OCAMLOPT --> CMI
  OCAMLOPT --> CMX
  OCAMLOPT --> CMT

  CMO --> CMA
  CMX --> CMXA
  CMX --> CMXS
```

This flow highlights the production of compiled interface files `.cmi` early in both compilation modes, object files `.cmo` (bytecode) or `.cmx` (native), and auxiliary typedtree metadata `.cmt` (or `.cmti` for interfaces). Archive files `.cma` and `.cmxa` bundle these objects for linking and distribution.

Sources: [tools/objinfo.ml:18-32](), [file_formats/cmt_format.mli:20-32]()

---

## Compiled Interface and Object Formats

Compiled interface (`.cmi`), bytecode object (`.cmo`), and native object (`.cmx`) files are the core products of OCaml compilation.

- **Compiled Interface Files (`.cmi`)**:  
  Store the exported signature of a compilation unit including type declarations, type abbreviations, and related metadata. The primary record is `cmi_infos` that contains the unit name and CRC hashes of imported interfaces to detect inconsistencies [tools/objinfo.ml:96-101]().  

- **Bytecode Object Files (`.cmo`)**:  
  Contain the bytecode instructions for a single compilation unit plus linking metadata. These hold a `compunit` record recording unit name, imports, required globals, and any primitives defined in the module [tools/objinfo.ml:59-72]().  

- **Native Object Files (`.cmx`)**:  
  Contain the native code generated along with cross-module optimization results and approximation data aiding global optimizations. Native archives (`.cmxa`) collect multiple `.cmx`s along with compiled C objects.  

For more extensive details on layout, headers, magic numbers, and reading/writing these files, see [Compiled Interface and Object Formats](#7.1).

Sources: [tools/objinfo.ml:59-101](), [file_formats/cmt_format.mli:20-32]()

---

## Typedtree Metadata: `.cmt` and `.cmti`

To support tooling needs such as IDE semantic analysis, jump-to-definition, and documentation extraction, OCaml generates `.cmt` and `.cmti` files containing the typed abstract syntax tree (Typedtree) and additional semantic shape information.

- `.cmt` files accompany implementation files and `.cmti` files accompany interface files.
- These files store a rich `cmt_infos` record which includes:
  - Module name
  - Typedtree annotations (`binary_annots`)
  - The initial typing environment from the compiler (`Env.t`)
  - Source file paths and compilation flags
  - Shape representation of the implementation (`Shape.t option`)
  - Occurrence indexes for semantic navigation
  - UID-to-declaration mappings for tooling references
  - Lists of dependencies between UIDs

**Overview of `.cmt` Metadata Components**

```mermaid
classDiagram
  class cmt_infos {
    +string cmt_modname
    +binary_annots cmt_annots
    +Env.t cmt_initial_env
    +Shape.t option cmt_impl_shape
    +item_declaration Tbl cmt_uid_to_decl
    +(string * Location.t)[] cmt_comments
    +string[] cmt_args
    +Load_path.paths cmt_loadpath
    +Digest.BLAKE128.t option cmt_source_digest
    +(Uid.Deps.kind * Uid.t * Uid.t)[] cmt_declaration_dependencies
    +(Longident.t Location.loc * Shape_reduce.result)[] cmt_ident_occurrences
  }

  class Shape_Uid {
    +Compilation_unit(string)
    +Item{comp_unit:string; id:int; from: Unit_info.intf_or_impl}
    +Local_opaque_item{comp_unit:string; id:int}
    +Internal
    +Predef(string)
  }

  class binary_annots {
    <<union>>
    Implementation(structure)
    Interface(signature)
    Partial_implementation(array)
    Partial_interface(array)
    Packed(Types.signature, string list)
  }

  cmt_infos "1" --> "*" Shape_Uid : "UIDs for definitions and dependencies"
  cmt_infos "1" --> "1" binary_annots : "Typedtree AST"
  cmt_infos "1" --> "1" Env.t : "Initial environment"
```

These metadata files enable tools like Merlin, `ocaml-index`, and odoc to provide precise semantic services. They use the **Shape** system to track module implementations abstractly, and **UIDs** (Unique Identifiers) to distinguish individual definitions and declarations consistently across compilation units.

Sources: [file_formats/cmt_format.ml:49-67](), [file_formats/cmt_format.mli:20-32](), [typing/shape.ml:16-191]()

---

## Shapes and UIDs for Semantic Navigation

The **Shape** and **UID** systems form an advanced semantic layer linking source-level entities to their definitions and types as compiled.

### Unique Identifiers (UIDs)

The `Shape.Uid` module provides unique tags for every significant definition (values, types, modules, classes, labels, etc.) in the program. These UIDs encode the compilation unit and an internal identifier, and distinguish between items from compiled units, local opaque items, predefined entities, or internal compiler artifacts [typing/shape.ml:16-90]().

UID dependencies are recorded during compilation and stored in `.cmt` files to enable cross-referencing and dependency tracking.

### Shape Representations

Shapes represent the abstract "structure" of module implementations and signatures. They allow tracking of how individual components (types, values, submodules) relate and reduce through module expressions such as functor applications or aliases [typing/shape.ml:179-191](). This abstraction is crucial for tooling to model complex modules without loading full implementations eagerly.

### Leveraging Shapes and UIDs

External tools use the shape system to:

- Build shapes for a path prefix, resolving semantic meanings bound to names.
- Reduce shapes fully to understand actual definitions.
- Access the declaration locations via UID-to-declaration tables in `.cmt` files.
- Track dependencies and enable precise refactoring and navigation features.

See [Shapes and UIDs](#7.2) for detailed technical exposition.

---

## Runtime Interaction and Native Plugins

The OCaml runtime interacts with these compiled artifacts primarily during dynamic linking and loading of plugins.

- Native plugins (`.cmxs`) are shared objects dynamically loaded at runtime.
- The runtime's dynamic linker registers global roots, frametables, and symbols for garbage collection and exception handling.
- Functions such as `caml_register_dyn_globals` in the runtime's `globroots.c` manage registered global roots from dynamically loaded native code [runtime/globroots.c:200-205]().
- The native toplevel and dynamic linker (`dynlink_nat.c`) facilitate loading and executing code from `.cmxs` files [runtime/dynlink_nat.c:73-160]().

---

# Summary

OCaml's binary file formats encapsulate various stages and facets of compilation from typing information to executable code and rich typed metadata. The `.cmi`, `.cmo`, `.cmx`, and archive files represent core compiled outputs, while `.cmt` and `.cmti` files provide the typedtree and semantic shapes system vital for tooling integration. The runtime system uses these artifacts dynamically during native code loading and linking.

For comprehensive technical details on file headers, serialization formats, the exact content of compiled interfaces and objects, and the intricate shape and UID schemes, consult the child pages:

- [Compiled Interface and Object Formats](#7.1)  
- [Shapes and UIDs](#7.2)

---

## Sources

- tools/objinfo.ml:18-101  
- file_formats/cmt_format.ml:28-67  
- file_formats/cmt_format.mli:20-32  
- typing/shape.ml:16-191  
- runtime/globroots.c:200-205  
- runtime/dynlink_nat.c:73-160

---

# Page: Compiled Interface and Object Formats

# Compiled Interface and Object Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asmcomp/afl_instrument.ml](asmcomp/afl_instrument.ml)
- [asmcomp/asmgen.ml](asmcomp/asmgen.ml)
- [asmcomp/asmgen.mli](asmcomp/asmgen.mli)
- [asmcomp/asmlibrarian.ml](asmcomp/asmlibrarian.ml)
- [asmcomp/asmlibrarian.mli](asmcomp/asmlibrarian.mli)
- [asmcomp/asmlink.ml](asmcomp/asmlink.ml)
- [asmcomp/asmlink.mli](asmcomp/asmlink.mli)
- [asmcomp/asmpackager.ml](asmcomp/asmpackager.ml)
- [asmcomp/asmpackager.mli](asmcomp/asmpackager.mli)
- [asmcomp/cmm_helpers.ml](asmcomp/cmm_helpers.ml)
- [asmcomp/cmm_helpers.mli](asmcomp/cmm_helpers.mli)
- [asmcomp/strmatch.ml](asmcomp/strmatch.ml)
- [asmcomp/strmatch.mli](asmcomp/strmatch.mli)
- [bytecomp/bytegen.ml](bytecomp/bytegen.ml)
- [bytecomp/bytelibrarian.ml](bytecomp/bytelibrarian.ml)
- [bytecomp/bytelibrarian.mli](bytecomp/bytelibrarian.mli)
- [bytecomp/bytelink.ml](bytecomp/bytelink.ml)
- [bytecomp/bytelink.mli](bytecomp/bytelink.mli)
- [bytecomp/bytepackager.ml](bytecomp/bytepackager.ml)
- [bytecomp/bytepackager.mli](bytecomp/bytepackager.mli)
- [bytecomp/emitcode.ml](bytecomp/emitcode.ml)
- [bytecomp/emitcode.mli](bytecomp/emitcode.mli)
- [bytecomp/instruct.ml](bytecomp/instruct.ml)
- [bytecomp/instruct.mli](bytecomp/instruct.mli)
- [bytecomp/meta.ml](bytecomp/meta.ml)
- [bytecomp/meta.mli](bytecomp/meta.mli)
- [bytecomp/printinstr.ml](bytecomp/printinstr.ml)
- [bytecomp/symtable.ml](bytecomp/symtable.ml)
- [bytecomp/symtable.mli](bytecomp/symtable.mli)
- [file_formats/cmo_format.mli](file_formats/cmo_format.mli)
- [file_formats/cmt_format.ml](file_formats/cmt_format.ml)
- [file_formats/cmt_format.mli](file_formats/cmt_format.mli)
- [file_formats/cmx_format.mli](file_formats/cmx_format.mli)
- [file_formats/cmxs_format.mli](file_formats/cmxs_format.mli)
- [middle_end/compilenv.ml](middle_end/compilenv.ml)
- [middle_end/compilenv.mli](middle_end/compilenv.mli)
- [runtime/caml/gc_stats.h](runtime/caml/gc_stats.h)
- [runtime/caml/globroots.h](runtime/caml/globroots.h)
- [runtime/dynlink_nat.c](runtime/dynlink_nat.c)
- [runtime/gc_stats.c](runtime/gc_stats.c)
- [runtime/globroots.c](runtime/globroots.c)
- [testsuite/tests/shapes/aliases.ml](testsuite/tests/shapes/aliases.ml)
- [testsuite/tests/shapes/comp_units.ml](testsuite/tests/shapes/comp_units.ml)
- [testsuite/tests/shapes/functors.ml](testsuite/tests/shapes/functors.ml)
- [testsuite/tests/shapes/incl_md_typeof.ml](testsuite/tests/shapes/incl_md_typeof.ml)
- [testsuite/tests/shapes/more_func.ml](testsuite/tests/shapes/more_func.ml)
- [testsuite/tests/shapes/nested_types.ml](testsuite/tests/shapes/nested_types.ml)
- [testsuite/tests/shapes/open_arg.ml](testsuite/tests/shapes/open_arg.ml)
- [testsuite/tests/shapes/open_struct.ml](testsuite/tests/shapes/open_struct.ml)
- [testsuite/tests/shapes/recmodules.ml](testsuite/tests/shapes/recmodules.ml)
- [testsuite/tests/shapes/rotor_example.ml](testsuite/tests/shapes/rotor_example.ml)
- [testsuite/tests/shapes/shape_size_blowup.ml](testsuite/tests/shapes/shape_size_blowup.ml)
- [testsuite/tests/shapes/simple.ml](testsuite/tests/shapes/simple.ml)
- [testsuite/tests/shapes/typeof_include.ml](testsuite/tests/shapes/typeof_include.ml)
- [tools/dumpobj.ml](tools/dumpobj.ml)
- [tools/objinfo.ml](tools/objinfo.ml)
- [typing/shape.ml](typing/shape.ml)
- [typing/shape.mli](typing/shape.mli)
- [utils/ccomp.ml](utils/ccomp.ml)
- [utils/ccomp.mli](utils/ccomp.mli)

</details>



This page details the binary file formats used by the OCaml compiler to store compiled interfaces, bytecode objects, native objects, and library archives. It elaborates on the format headers, magic numbers, the reading and writing procedures, and the interplay between these formats in the compilation and linking phases.

---

## 1. Overview of File Formats

OCaml distinguishes several binary file formats, optimized for various stages and targets of the compilation pipeline. Each format begins with a unique magic number string that facilitates quick identification and version consistency checks.

| Format             | Extension | Description                                     | Magic Number Variable           |
|--------------------|-----------|------------------------------------------------|--------------------------------|
| Compiled Interface | `.cmi`    | Exported interface: signatures and type info. | `Config.cmi_magic_number`       |
| Bytecode Object    | `.cmo`    | Compiled bytecode with relocation info.        | `Config.cmo_magic_number`       |
| Bytecode Library   | `.cma`    | Archive of multiple `.cmo` files                | `Config.cma_magic_number`       |
| Native Object      | `.cmx`    | Native code metadata and optimization info     | `Config.cmx_magic_number`       |
| Native Library     | `.cmxa`   | Archive of multiple `.cmx` files                | `Config.cmxa_magic_number`      |

These files hold structured data beyond raw bytecode or native code, including CRCs for interface consistency, relocation tables, debugging events, and compilation flags.

Sources: `[bytecomp/bytelink.ml:127-139]()`, `[file_formats/cmt_format.ml:28-30]()`.

---

## 2. Bytecode Object Format (`.cmo`)

The `.cmo` format encapsulates compiled OCaml bytecode, relocation info for linking, and metadata describing the compilation unit.

### Structure and Header

The file begins with the `cmo_magic_number` (found in `Config.cmo_magic_number`). Immediately following is a 4-byte integer indicating the file position where the `compilation_unit` descriptor is stored near the file's end. This allows rapid seeking to parse the metadata after loading the code section.

```ocaml
val cmo_magic_number : string
let magic_length = String.length cmo_magic_number
(* Reading flow *)
let ic = open_in_bin filename in
let magic = really_input_string ic magic_length in
if magic <> cmo_magic_number then raise Not_an_object_file;
let compunit_pos = input_binary_int ic in
seek_in ic compunit_pos;
let compunit = input_value ic : compilation_unit
...
```
Sources: `[bytecomp/bytelink.ml:127-134]()`.

### The `compilation_unit` Descriptor

The descriptor holds essential metadata:

- `cu_name` (module name of type `Symtable.compunit`).
- `cu_imports`: list of imported interfaces with optional CRCs for consistency validation.
- `cu_reloc`: list of relocations for symbols and literals inside the bytecode.
- `cu_codesize`: size of the bytecode block in the file.
- `cu_debug`: file offset of debugging events (if any).

These fields enable the linker to resolve primitives, global variables, and ensure interface consistency between units.

The descriptor is serialized with OCaml's `Marshal` module to guarantee precise reproduction.

Sources: `[bytecomp/bytelink.ml:176-184]()` (imports), `[bytecomp/bytelink.ml:101-102]()` (relocations), `[bytecomp/bytepackager.ml:171-174]()` (codesize and debug offset).

### Bytecode Emission and Relocation

Bytecode instructions are emitted to an in-memory buffer (`out_buffer`), backed by a Bigarray for efficient writes. Labels are managed via a `label_table` to support forward references and backpatching of jump offsets once their target locations are known.

Relocations track references to global variables and primitives using `Reloc_getcompunit`, `Reloc_setcompunit`, or `Reloc_primitive` entries. These relocation entries are stored as `(reloc_info * int)` pairs, representing the relocation kind and offset in the code stream. The linker adjusts these to actual addresses in the final executable.

This scheme decouples code generation from final memory layout, enabling independent compilation and separate linking.

```mermaid
graph TD
  subgraph "Code Entity Space"
    L[Lambda IR] --> BG["bytecomp/bytegen.ml"]
    BG --> I[Bytecode Instructions]
    I --> EC["bytecomp/emitcode.ml"]
    EC --> OUT["out_buffer (Bigarray)"]
    OUT --> CMO[".cmo file content"]
  end

  subgraph "Metadata Handling"
    ST["bytecomp/symtable.ml"] --> RELOC[Relocation info]
    RELOC --> CU["Cmo_format.compilation_unit"]
    CU --> CMO
  end
```

Sources: `[bytecomp/bytegen.ml:16-17]()`, `[bytecomp/emitcode.ml:58-77]()`, `[bytecomp/emitcode.ml:155-160]()`, `[bytecomp/bytelink.ml:132-134]()`.

---

## 3. Native Object Format (`.cmx`)

The native code compiler produces `.cmx` files containing unit metadata required for native linking, cross-module optimizations like inlining, and interface consistency checks. Actual machine code resides in corresponding `.o` or `.obj` files, depending on the platform and compiler configuration.

### Unit Information Record

`unit_infos` is a record type encapsulating:

- `ui_name`: the unit's name (module name).
- `ui_imports_cmi`: list of imported interface CRC hashes for consistency checks.
- `ui_imports_cmx`: list of imported native compilation unit CRC hashes (for inlining and implementation consistency).
- `ui_force_link`: boolean flag to force linker to include this unit.
- `ui_symbol` and `ui_compiler`: additional metadata for name mangling and compiler versioning.

This data is stored in the `.cmx` file and read by the linker.

Sources: `[asmcomp/asmlink.ml:48-56]()` (consistency check).

### Linking and Consistency Checks

The native linker component (`asmcomp/asmlink.ml`) reads `.cmx` files and verifies CRC consistency of imported interfaces and implementations before linking. Any CRC mismatch raises a linking error, preventing inconsistently compiled modules from being linked.

Included units and archives are scanned to construct dependency graphs, ensuring correct inclusion and ordering.

```mermaid
graph LR
  subgraph "Input Artifacts"
    CMX[".cmx Metadata"]
    OBJ[".o/.obj Machine Code"]
  end

  subgraph "Linker Logic (asmcomp/asmlink.ml)"
    LD["Linkdeps.add"]
    CRC["Cmx_consistbl.check CRCs"]
  end

  subgraph "External Tools"
    ASM["System Assembler"]
    CC["C Compiler/Linker"]
  end

  CMX --> CRC
  CRC --> LD
  LD --> CC
  OBJ --> CC
  CC --> EXE["Executable"]
```

Sources: `[asmcomp/asmlink.ml:48-56]()`, `[asmcomp/asmlink.ml:160-166]()`, `[asmcomp/asmlink.ml:181-187]()`.

---

## 4. Library Archives (`.cma` and `.cmxa`)

Library archives aggregate multiple sets of compiled units to simplify distribution, linking, and bootstrapping.

### Bytecode Library Archive (`.cma`)

- Begins with the `cma_magic_number`.
- Contains an integer position pointing to the "table of contents" (TOC).
- TOC stores a `library` type, which is a list of `compilation_unit` descriptors for each `.cmo` included.
- Each member unit's bytecode is concatenated after the TOC.
- During linking, only required units are included unless `-linkall` or `cu_force_link` is set.

### Native Library Archive (`.cmxa`)

- Similar structure to `.cma`, but contains `library_infos`.
- `library_infos` holds a list of pairs `(unit_infos * Digest.t)` for native units.
- Accompanies a system archive `.a` or `.lib` acting as the machine code archive.
- Linking `.cmxa` files follows similar inclusion rules to `.cma`, driven by dependency graphs.

```mermaid
graph TD
  subgraph ".cma Archive"
    MAGIC["cma_magic_number"]
    TOC["Table of Contents (library)"]
    UNITS["Compiled Units (.cmo)"]
  end

  subgraph ".cmxa Archive"
    MAGICX["cmxa_magic_number"]
    TOCX["Table of Contents (library_infos)"]
    UNITSX["Compiled Units Metadata (.cmx)"]
    OBJLIB["System Archive (.a/.lib)"]
  end
```

Sources: `[bytecomp/bytelink.ml:139-161]()`, `[asmcomp/asmlink.ml:168-185]()`.

---

## 5. Inspection and Diagnostic Tools

Several tools allow developers to inspect the contents of compiled artifacts, assisting debugging and linking diagnostics.

### `ocamlobjinfo`

- Parses `.cmi`, `.cmo`, `.cmx`, `.cma`, `.cmxa`, and `.cmxs` files.
- Prints unit metadata: unit names, CRC checksums, import lists.
- For `.cmo` and `.cma`, shows imported interfaces and bytecode dependencies.
- For `.cmi`, lists interface CRCs.
- Displays archive contents and extra linking options (C objects and options in `.cma`).

### `dumpobj`

- Disassembles bytecode instructions from `.cmo` files or executables.
- Uses relocation tables to resolve symbol names.
- Prints symbolic information about globals, primitives, constants.
- Tracks debugging events and optimization hints.

```mermaid
graph LR
  OBJFILE[".cmo/.cma/.cmx file"]
  OBJINFO["tools/objinfo.ml"]
  DUMPOBJ["tools/dumpobj.ml"]

  OBJFILE --> OBJINFO
  OBJFILE --> DUMPOBJ
```

Sources: `[tools/objinfo.ml:18-19]()`, `[tools/objinfo.ml:59-94]()`, `[tools/dumpobj.ml:154-180]()`.

---

## 6. Implementation Details: Symtable and Relocation

The `Symtable` module manages the numbering and tables of globals and primitives during the compilation and linking phases.

- Globals (compilation units or predefined exceptions) are assigned indices used for runtime access `[bytecomp/symtable.ml:42-73]()`.
- A global table `global_table` keeps this mapping, along with literals used for constant folding.
- During bytecode emission, relocations are generated instead of direct addresses `[bytecomp/emitcode.ml:163-179]()`.
- The linker later resolves these relocations to runtime slots, supporting late binding and separate compilation.

```mermaid
graph TD
  Compiler["Compiler emitting bytecode"]
  EmitCode["bytecomp/emitcode.ml"]
  Symtable["bytecomp/symtable.ml"]
  Relocs["Relocation info embedded in bytecode"]
  Linker["Linking phase (bytecomp/bytelink.ml)"]

  Compiler --> EmitCode
  EmitCode --> Symtable
  EmitCode --> Relocs
  Relocs --> Linker
```

Sources: `[bytecomp/symtable.ml:113-132]()`, `[bytecomp/emitcode.ml:155-179]()`, `[bytecomp/bytelink.ml:127-160]()`.

---

# Summary

OCaml's binary file formats encode rich metadata alongside bytecode or native code to enable separate compilation, incremental builds, and robust linking. Magic numbers mark format versions, and descriptors track dependencies and interfaces. The `Symtable` and relocation mechanisms decouple code generation from final addresses, allowing powerful linking and inlining. Tools like `ocamlobjinfo` and `dumpobj` provide visualization and inspection of these formats for debugging and maintenance.

# Additional References

For more detailed insights into bytecode generation, linking algorithms, and the shape/uid system referenced by these file formats, see:

- `bytecomp/bytegen.ml` — Lambda to bytecode translation.
- `bytecomp/bytelink.ml` — Bytecode object linking.
- `asmcomp/asmlink.ml` — Native linking processes.
- `file_formats/cmt_format.ml` — Typedtree annotations and interface for `.cmt` files.

---

Sources:  
`[bytecomp/bytelink.ml:127-161]()`  
`[asmcomp/asmlink.ml:48-86]()`  
`[bytecomp/bytepackager.ml:160-185]()`  
`[bytecomp/emitcode.ml:58-160]()`  
`[tools/objinfo.ml:18-94]()`  
`[tools/dumpobj.ml:154-180]()`  
`[bytecomp/symtable.ml:42-132]()`

---

# Page: Shapes and UIDs

# Shapes and UIDs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [file_formats/cmt_format.ml](file_formats/cmt_format.ml)
- [file_formats/cmt_format.mli](file_formats/cmt_format.mli)
- [testsuite/tests/shapes/aliases.ml](testsuite/tests/shapes/aliases.ml)
- [testsuite/tests/shapes/comp_units.ml](testsuite/tests/shapes/comp_units.ml)
- [testsuite/tests/shapes/functors.ml](testsuite/tests/shapes/functors.ml)
- [testsuite/tests/shapes/incl_md_typeof.ml](testsuite/tests/shapes/incl_md_typeof.ml)
- [testsuite/tests/shapes/more_func.ml](testsuite/tests/shapes/more_func.ml)
- [testsuite/tests/shapes/nested_types.ml](testsuite/tests/shapes/nested_types.ml)
- [testsuite/tests/shapes/open_arg.ml](testsuite/tests/shapes/open_arg.ml)
- [testsuite/tests/shapes/open_struct.ml](testsuite/tests/shapes/open_struct.ml)
- [testsuite/tests/shapes/recmodules.ml](testsuite/tests/shapes/recmodules.ml)
- [testsuite/tests/shapes/rotor_example.ml](testsuite/tests/shapes/rotor_example.ml)
- [testsuite/tests/shapes/shape_size_blowup.ml](testsuite/tests/shapes/shape_size_blowup.ml)
- [testsuite/tests/shapes/simple.ml](testsuite/tests/shapes/simple.ml)
- [testsuite/tests/shapes/typeof_include.ml](testsuite/tests/shapes/typeof_include.ml)
- [tools/objinfo.ml](tools/objinfo.ml)
- [typing/shape.ml](typing/shape.ml)
- [typing/shape.mli](typing/shape.mli)

</details>



The OCaml compiler uses a sophisticated system of **Shapes** and **Unique Identifiers (UIDs)** to enable semantic navigation, precise tracking of definitions across compilation units, and tooling such as `merlin` and `odoc`. This system supports jump-to-definition, renaming, cross-referencing, and other intelligent features by recording rich structural and identity metadata during compilation.

---

## 1. Unique Identifiers (UIDs)

### Purpose

UIDs provide a stable, unique handle on every semantic definition in a program — values, types, modules, constructors, class types, etc. This stable naming is crucial for tooling to track identifiers across compilation units, and through renaming and retyping in the compiler.

### Implementation

The UID abstraction is implemented as the type `Shape.Uid.t`, defined in `typing/shape.ml`. The variants and management include:

```ocaml
type t =
  | Compilation_unit of string
  | Item of { comp_unit: string; id: int; from: Unit_info.intf_or_impl }
  | Local_opaque_item of { comp_unit: string; id: int }
  | Internal
  | Predef of string
```

- **Compilation_unit** — identifies an entire module compilation unit by name.
- **Item** — uniquely identifies an item (a declaration, value, type, etc.) inside some compilation unit, assigned a numeric id.
- **Local_opaque_item** — synthesized UID for local usages whose definitions are not statically known (e.g., inside first-class modules or functors).
- **Internal** and **Predef** — internal or predefined identifiers.

UIDs are created during typing with the function:

```ocaml
val mk : current_unit:(Unit_info.t option) -> t
```

which generates fresh UIDs with increasing numeric IDs for new items within the current compilation unit.

There is also:

```ocaml
val mk_local_opaque : current_unit:(Unit_info.t option) -> t
```

used to generate UIDs for local opaque items.

UIDs have a well-defined ordering, equality, and hashing used throughout the compiler and tooling.

### Dependency Tracking

The submodule `Shape.Uid.Deps` records declaration dependencies between UIDs, modeling relations like "Definition depends on declaration" or "Declaration depends on declaration". These dependencies are stored and can be emitted into `.cmt` files.

### Usage in Typedtree and Environment

- Every semantic declaration in `Typedtree` carries a UID (usually the `val_uid` for values).
- The typing environment (`Env.t`) keeps usage tables tracking whether these UIDs have been "used" to detect unused definitions.
- The UID always corresponds to the *actual* binding location of the definition, making it useful for tooling to jump from usage to definition.

**Sources:** [typing/shape.ml:16-105](), [typing/env.ml:30-80](), [typing/typedecl.ml:113-157]().

---

## 2. Shapes: Structural Descriptions of Module Contents

### Purpose

While UIDs supply stable identities for particular declarations, **Shapes** provide a richer *structural* description of modules and their components. Shapes are intrinsic to OCaml's module system representation used for semantic navigation.

Shapes allow tools to:

- Resolve aliases and includes
- Specialize functors
- Traverse nested modules
- Navigate through type constructors and record fields as structures

Shapes also enable partial evaluation and reduction of module-level expressions to find ultimate definitions.

### Shape Representation

Shapes are represented by the type `Shape.t` (also in `typing/shape.ml`) and include:

- `Var` and `Abs` for functor abstractions
- `App` for functor application
- `Struct` — a map from module components (names tagged by their kind) to their respective shapes
- `Alias` (via `Leaf`) representing an alias to a module or value (directly pointing to a UID)
- `Proj` for projecting a component from a nested module shape
- `Comp_unit` to represent a compilation unit shape
- `Error` to indicate invalid or unknown parts

This recursive structure allows representing arbitrarily complex module compositions.

The `Shape.Item` module provides identifiers for individual components in a shape, pairing a string name and a kind (`Value`, `Type`, `Constructor`, etc.).

### Approximation

The shape system marks some shapes as *approximated* when it cannot precisely resolve definitions, for example, when encountering first-class modules or dynamic unpacking.

### Shape Construction and Reduction

Shapes are constructed during the type-checking phase in `typemod.ml` (module typing), which translates module expressions into their shapes.

Shape reduction (in `Shape_reduce`) resolves aliases and functor applications, producing a fully resolved shape annotated with UIDs.

### Usage Flow Diagram: From Source to Shape to Tooling

```mermaid
graph TD
  A["Source Code"]
  B["Typedtree + Environment (Typing Phase)"]
  C["Shape Generation (typemod.ml)"]
  D["Shape Reduction and UID annotation (Shape_reduce)"]
  E["Serialization in .cmt and .cmi files"]
  F["Tooling: merlin, odoc, ocaml-lsp"]
  
  A --> B
  B --> C
  C --> D
  D --> E
  E --> F
```

- The source code is parsed and typed into a `Typedtree` and environment.
- Module expressions are typed into shapes.
- Shapes get reduced to reveal final UID associations.
- These shapes and UID mappings get serialized in `.cmt` and `.cmi` artifacts.
- External tools load these artifacts to provide semantic features.

**Sources:** [typing/shape.ml:1-130](), [typing/typemod.ml:70-110](), [file_formats/cmt_format.ml:50-140]().

---

## 3. Integration with `.cmt` Files and Tooling

The `.cmt` files contain annotations including:

- The **Shape** of the implementation (`cmt_impl_shape`) — optionally `None` for interface files.
- The mapping of UIDs to declarations (`cmt_uid_to_decl`), enabling lookup from UID to source location.
- UID dependencies for cross-references and usage tracking.

This affords external tools the ability to:

- Load a `.cmt` file,
- Traverse the shape of a module to resolve aliases,
- Find the UID of any definition,
- Retrieve the location and declaration from the UID table,
- Track usage and dependencies efficiently for semantic and refactoring tools.

The `tools/objinfo.ml` program can visualize `.cmt` shape contents, UID dependency graphs, and declarations with their UIDs.

### Tool Data Flow Diagram: From `.cmt` to Jump-to-Definition

```mermaid
graph LR
  A[".cmt file"] --> B["Load Shapes (cmt_impl_shape)"]
  B --> C["Build Shape Reduction Environment"]
  C --> D["Resolve Path in Shape (Env.shape_of_path)"]
  D --> E["Retrieve UID from Shape"]
  E --> F["Lookup UID in cmt_uid_to_decl for Location"]
  F --> G["Perform Jump-to-Definition in Editor"]
```

This illustrates how the `.cmt` file acts as the semantic database bridging from source paths to original definitions.

**Sources:** [file_formats/cmt_format.mli:40-80](), [tools/objinfo.ml:110-160](), [typing/env.ml:113-140]().

---

## 4. Key Functions and Modules

| Module / File       | Key Function / Type                            | Role / Description                                             |
|---------------------|------------------------------------------------|----------------------------------------------------------------|
| `Shape.Uid`         | `mk`, `mk_local_opaque`, `print`, `compare`  | Create and manipulate UIDs unique across compilation units.    |
| `Shape`             | `t`, `reduce`                                  | Shape type and reduction functions to resolve structure/Uids. |
| `Env`               | `find_uid`, `shape_of_path`                     | Look up UIDs and shapes from environment and paths.            |
| `typemod.ml`        | `type_structure`                               | Entry point for generating Shapes from module typing.          |
| `file_formats/cmt_format.ml` | `add_saved_type`, `cmt_uid_to_decl`           | Serializing shape and UID info into `.cmt` files.               |
| `tools/objinfo.ml`  | `print_cmt_infos`                              | Inspect contents of `.cmt` files including Shapes & UIDs.      |

### Example: Generating a Shape for a Module Component

In `typemod.ml` during typing of a module structure, the `type_structure` function converts the module expression into an internal shape representation, associating each component with a UID.

### Example: Shape Reduction to Find Definitive UID

The `Shape.reduce` function recursively resolves aliases and functor applications to produce a shape annotated with the UID of the actual definition, allowing precise navigation back to the source.

---

## 5. Practical Examples: Shapes in Action

### Functor Application

```ocaml
module F(X : sig type t end) = X
module App = F(struct type t = int end)
```

- `F` is represented as an abstraction (`Abs` in the Shape).
- Applying `F` to a module substitutes shapes inside.
- The shape of `App` reveals the UID of `t`, tracing back to the implementation inside the argument.

### Module Aliasing

```ocaml
module A = struct type t end
module B = A
```

- Shape of `B` is an alias shape pointing to `A`.
- Tools can follow the alias to find the UID of `t` inside `A`.

Such examples appear in the compiler’s internal test suites (e.g., `testsuite/tests/shapes/functors.ml`) showing textual dumps of shapes with UIDs, demonstrating how shapes accurately represent complex module structures.

---

# Summary

The combined system of **Shapes** and **UIDs** in OCaml:

- Assigns a **unique identifier** to every semantic definition in the program.
- Constructs a **recursive structural representation** (“shape”) of modules and types.
- Serializes this information into **`.cmt` and `.cmi` files** as semantic metadata.
- Enables tools like `merlin` and `odoc` to implement **jump-to-definition**, **cross-referencing**, and semantic navigation robustly even under module aliases, functors, and includes.

This design allows OCaml tooling to handle the rich modular abstraction features of the language while providing precise and reliable semantic information to developers and tools.

---

# Diagrams

### Diagram 1: Mapping Natural Language Space to Code Entity Space via Shapes and UIDs

```mermaid
graph LR
  NL["Source code: let x = 42"]
  AST["Typedtree: Ident.t 'x'"]
  VAL_DESC["Types.value_description with val_uid"]
  UID["Shape.Uid.t (val_uid)"]
  SHAPE["Shape.t for module containing x"]

  NL --> AST
  AST --> VAL_DESC
  VAL_DESC --> UID
  UID --> SHAPE
  SHAPE -.-> UID["UID in Shape resolves to item definition"]
```

### Diagram 2: Tools Using Shapes and UIDs for Semantic Navigation

```mermaid
graph TD
  CMT[".cmt file loaded by tooling"]
  SHAPE_DATA["cmt_impl_shape: Shape.t"]
  UID_TABLE["cmt_uid_to_decl: Uid.t -> Location"]
  REDUCER["Shape_reduce: resolve aliases to Uid"]
  PATH_QUERY["Env.shape_of_path(path)"]
  TOOL["Editor/merlin: jump-to-definition"]

  CMT --> SHAPE_DATA
  CMT --> UID_TABLE
  PATH_QUERY --> REDUCER
  REDUCER --> SHAPE_DATA
  REDUCER --> UID_TABLE
  TOOL --> PATH_QUERY
  TOOL --> UID_TABLE
```

---

**Sources:**  
- [typing/shape.ml:1-100]()  
- [typing/shape.mli:16-130]()  
- [file_formats/cmt_format.ml:40-140]()  
- [file_formats/cmt_format.mli:40-80]()  
- [tools/objinfo.ml:100-180]()  
- [typing/env.ml:30-100]()  
- [typing/typemod.ml:70-110]()  
- [testsuite/tests/shapes/functors.ml]()  
- [testsuite/tests/shapes/aliases.ml]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.depend](.depend)
- [Changes](Changes)
- [Makefile](Makefile)
- [Makefile.build_config.in](Makefile.build_config.in)
- [Makefile.common](Makefile.common)
- [Makefile.config.in](Makefile.config.in)
- [VERSION](VERSION)
- [aclocal.m4](aclocal.m4)
- [asmcomp/CSEgen.ml](asmcomp/CSEgen.ml)
- [asmcomp/cmm.ml](asmcomp/cmm.ml)
- [asmcomp/cmm.mli](asmcomp/cmm.mli)
- [asmcomp/cmmgen.ml](asmcomp/cmmgen.ml)
- [asmcomp/linearize.ml](asmcomp/linearize.ml)
- [asmcomp/linearize.mli](asmcomp/linearize.mli)
- [asmcomp/mach.ml](asmcomp/mach.ml)
- [asmcomp/mach.mli](asmcomp/mach.mli)
- [asmcomp/printcmm.ml](asmcomp/printcmm.ml)
- [asmcomp/printlinear.ml](asmcomp/printlinear.ml)
- [asmcomp/printmach.ml](asmcomp/printmach.ml)
- [asmcomp/selectgen.ml](asmcomp/selectgen.ml)
- [boot/menhir/parser.ml](boot/menhir/parser.ml)
- [boot/ocamlc](boot/ocamlc)
- [boot/ocamllex](boot/ocamllex)
- [build-aux/ax_check_compile_flag.m4](build-aux/ax_check_compile_flag.m4)
- [build-aux/ocaml_version.m4](build-aux/ocaml_version.m4)
- [configure](configure)
- [configure.ac](configure.ac)
- [lambda/lambda.ml](lambda/lambda.ml)
- [lambda/lambda.mli](lambda/lambda.mli)
- [lambda/matching.ml](lambda/matching.ml)
- [lambda/printlambda.ml](lambda/printlambda.ml)
- [lambda/simplif.ml](lambda/simplif.ml)
- [lambda/tmc.ml](lambda/tmc.ml)
- [lambda/translclass.ml](lambda/translclass.ml)
- [lambda/translcore.ml](lambda/translcore.ml)
- [lambda/translprim.ml](lambda/translprim.ml)
- [lambda/value_rec_compiler.ml](lambda/value_rec_compiler.ml)
- [middle_end/clambda_primitives.ml](middle_end/clambda_primitives.ml)
- [middle_end/clambda_primitives.mli](middle_end/clambda_primitives.mli)
- [middle_end/closure/closure.ml](middle_end/closure/closure.ml)
- [middle_end/convert_primitives.ml](middle_end/convert_primitives.ml)
- [middle_end/flambda/closure_conversion.ml](middle_end/flambda/closure_conversion.ml)
- [middle_end/internal_variable_names.ml](middle_end/internal_variable_names.ml)
- [middle_end/printclambda_primitives.ml](middle_end/printclambda_primitives.ml)
- [ocaml-variants.opam](ocaml-variants.opam)
- [otherlibs/Makefile.otherlibs.common](otherlibs/Makefile.otherlibs.common)
- [otherlibs/str/.depend](otherlibs/str/.depend)
- [otherlibs/systhreads/.depend](otherlibs/systhreads/.depend)
- [otherlibs/systhreads/Makefile](otherlibs/systhreads/Makefile)
- [otherlibs/systhreads/st_posix.h](otherlibs/systhreads/st_posix.h)
- [otherlibs/systhreads/st_pthreads.h](otherlibs/systhreads/st_pthreads.h)
- [otherlibs/systhreads/st_stubs.c](otherlibs/systhreads/st_stubs.c)
- [otherlibs/systhreads/st_win32.h](otherlibs/systhreads/st_win32.h)
- [otherlibs/unix/.depend](otherlibs/unix/.depend)
- [otherlibs/unix/kill.c](otherlibs/unix/kill.c)
- [otherlibs/unix/signals.c](otherlibs/unix/signals.c)
- [parsing/ast_helper.ml](parsing/ast_helper.ml)
- [parsing/ast_helper.mli](parsing/ast_helper.mli)
- [parsing/ast_mapper.ml](parsing/ast_mapper.ml)
- [parsing/ast_mapper.mli](parsing/ast_mapper.mli)
- [parsing/parser.mly](parsing/parser.mly)
- [parsing/parsetree.mli](parsing/parsetree.mli)
- [parsing/pprintast.ml](parsing/pprintast.ml)
- [parsing/pprintast.mli](parsing/pprintast.mli)
- [parsing/printast.ml](parsing/printast.ml)
- [runtime/caml/compatibility.h](runtime/caml/compatibility.h)
- [runtime/caml/domain.h](runtime/caml/domain.h)
- [runtime/caml/domain_state.h](runtime/caml/domain_state.h)
- [runtime/caml/domain_state.tbl](runtime/caml/domain_state.tbl)
- [runtime/caml/finalise.h](runtime/caml/finalise.h)
- [runtime/caml/gc_ctrl.h](runtime/caml/gc_ctrl.h)
- [runtime/caml/m.h.in](runtime/caml/m.h.in)
- [runtime/caml/major_gc.h](runtime/caml/major_gc.h)
- [runtime/caml/memory.h](runtime/caml/memory.h)
- [runtime/caml/minor_gc.h](runtime/caml/minor_gc.h)
- [runtime/caml/s.h.in](runtime/caml/s.h.in)
- [runtime/caml/shared_heap.h](runtime/caml/shared_heap.h)
- [runtime/caml/signals.h](runtime/caml/signals.h)
- [runtime/domain.c](runtime/domain.c)
- [runtime/finalise.c](runtime/finalise.c)
- [runtime/gc_ctrl.c](runtime/gc_ctrl.c)
- [runtime/major_gc.c](runtime/major_gc.c)
- [runtime/memory.c](runtime/memory.c)
- [runtime/minor_gc.c](runtime/minor_gc.c)
- [runtime/shared_heap.c](runtime/shared_heap.c)
- [runtime/signals.c](runtime/signals.c)
- [runtime/signals_nat.c](runtime/signals_nat.c)
- [stdlib/Makefile](stdlib/Makefile)
- [typing/btype.ml](typing/btype.ml)
- [typing/btype.mli](typing/btype.mli)
- [typing/ctype.ml](typing/ctype.ml)
- [typing/ctype.mli](typing/ctype.mli)
- [typing/env.ml](typing/env.ml)
- [typing/env.mli](typing/env.mli)
- [typing/envaux.ml](typing/envaux.ml)
- [typing/mtype.ml](typing/mtype.ml)
- [typing/mtype.mli](typing/mtype.mli)
- [typing/parmatch.ml](typing/parmatch.ml)
- [typing/parmatch.mli](typing/parmatch.mli)
- [typing/patterns.ml](typing/patterns.ml)
- [typing/patterns.mli](typing/patterns.mli)
- [typing/printtyp.ml](typing/printtyp.ml)
- [typing/printtyp.mli](typing/printtyp.mli)
- [typing/printtyped.ml](typing/printtyped.ml)
- [typing/subst.ml](typing/subst.ml)
- [typing/subst.mli](typing/subst.mli)
- [typing/tast_iterator.ml](typing/tast_iterator.ml)
- [typing/tast_iterator.mli](typing/tast_iterator.mli)
- [typing/tast_mapper.ml](typing/tast_mapper.ml)
- [typing/typeclass.ml](typing/typeclass.ml)
- [typing/typecore.ml](typing/typecore.ml)
- [typing/typecore.mli](typing/typecore.mli)
- [typing/typedecl.ml](typing/typedecl.ml)
- [typing/typedecl.mli](typing/typedecl.mli)
- [typing/typedtree.ml](typing/typedtree.ml)
- [typing/typedtree.mli](typing/typedtree.mli)
- [typing/typemod.ml](typing/typemod.ml)
- [typing/typemod.mli](typing/typemod.mli)
- [typing/types.ml](typing/types.ml)
- [typing/types.mli](typing/types.mli)
- [typing/typetexp.ml](typing/typetexp.ml)
- [typing/typetexp.mli](typing/typetexp.mli)
- [typing/untypeast.ml](typing/untypeast.ml)
- [utils/config.common.ml.in](utils/config.common.ml.in)
- [utils/config.fixed.ml](utils/config.fixed.ml)
- [utils/config.generated.ml.in](utils/config.generated.ml.in)
- [utils/config.mli](utils/config.mli)

</details>



This page provides definitions for OCaml-specific terminology, internal jargon, and domain concepts found within the compiler and runtime codebase. It serves as a technical reference for onboarding engineers to navigate the complex relationships between high-level language concepts and their low-level implementations.

## 1. Compiler Frontend & Type System

### AST (Abstract Syntax Tree)
The initial structured representation of the source code after parsing. In OCaml, this is primarily represented by the `Parsetree`.
*   **Key Type**: `Parsetree.structure` [parsing/parsetree.mli:1-100]()
*   **Key File**: `parsing/parser.mly` [parsing/parser.mly:1-100]()

### CMI (Compiled Interface)
A binary file containing the exported type information and module signature of a compilation unit.
*   **Key Module**: `Cmi_format` [file_formats/cmi_format.mli:1-50]()
*   **Magic Number**: `CMI_MAGIC_NUMBER` [configure.ac:143-143]()

### GADT (Generalized Algebraic Data Type)
Variants where constructors can have specific return types, requiring sophisticated unification and existential type tracking.
*   **Implementation**: `typing/typecore.ml` [typing/typecore.ml:79-82]()
*   **Check**: `contains_gadt` type [typing/typecore.ml:79-82]()

### Shape
A mechanism for tracking the semantic definitions of identifiers across compilation units, used by tools like Merlin for "locate definition".
*   **Key Module**: `Shape` [typing/shape.mli:1-50]()
*   **Usage**: `typing/typemod.ml` [typing/typemod.ml:28-28]()

### Typedtree
The AST decorated with type information after the type-checking phase.
*   **Key Type**: `Typedtree.structure` [typing/typedtree.mli:1-100]()
*   **Transformation**: Produced by `Typemod.type_implementation` [typing/typemod.ml:1-100]()

### Unification
The process of finding a substitution that makes two type expressions equal.
*   **Key Function**: `Ctype.unify` [typing/ctype.ml:84-84]()
*   **Trace**: `Unify_trace` [typing/ctype.ml:80-80]()

**Sources:** [parsing/parsetree.mli:1-100](), [parsing/parser.mly:1-100](), [file_formats/cmi_format.mli:1-50](), [configure.ac:143-143](), [typing/typecore.ml:79-82](), [typing/shape.mli:1-50](), [typing/typemod.ml:1-100](), [typing/ctype.ml:80-84]().

---

## 2. Middle-End & Optimizations

### Lambda
The first intermediate representation (IR) after the Typedtree. It simplifies OCaml constructs (like pattern matching) into a functional language with explicit closures.
*   **Key File**: `lambda/lambda.mli` [lambda/lambda.mli:1-100]()
*   **Matching**: Pattern matching is compiled to switches in `lambda/matching.ml` [lambda/matching.ml:1-100]()

### Flambda
An optimization-centric IR that supports aggressive inlining, unboxing, and specialization.
*   **Path**: `middle_end/flambda/` [Makefile:38-38]()

### TMC (Tail Modulo Constructor)
An optimization that transforms certain non-tail-recursive functions (where the recursive call is an argument to a constructor) into tail-recursive loops.
*   **Logic**: Handled during the Lambda transformation phase.

**Sources:** [lambda/lambda.mli:1-100](), [lambda/matching.ml:1-100](), [Makefile:38-38]().

---

## 3. Backend & Code Generation

### Cmm (C-- Like)
A low-level, machine-independent IR that represents code as a graph of basic blocks with explicit register access and memory operations.
*   **Key File**: `asmcomp/cmmgen.ml` [asmcomp/cmmgen.ml:1-100]()

### Mach
The final IR before assembly emission, which is machine-specific and includes register allocation.
*   **Path**: `asmcomp/` [Makefile:39-39]()

### Emit
The phase that prints the final assembly code for a specific architecture.
*   **Example**: `asmcomp/amd64/emit.mlp` [asmcomp/amd64/emit.mlp:1-100]()

**Sources:** [asmcomp/cmmgen.ml:1-100](), [Makefile:39-39]().

---

## 4. Runtime & Concurrency

### Domain
A unit of parallel execution in OCaml 5. Each domain has its own minor heap and can run code in parallel with others.
*   **C Struct**: `caml_domain_state` [runtime/domain.c:79-82]()
*   **State Machine**: `BT_IN_BLOCKING_SECTION`, `BT_ENTERING_OCAML` [runtime/domain.c:154-157]()

### STW (Stop-The-World)
A synchronization mechanism where all domains are paused to perform global operations like major GC cycles.
*   **Logic**: `caml_try_run_on_all_domains_with_spin_work` [runtime/domain.c:84-107]()

### Minor GC
A fast, generational garbage collector that clears the per-domain minor heap (nursery).
*   **Source**: `runtime/minor_gc.c` [runtime/minor_gc.c:1-50]()

### Major GC
A mark-and-sweep collector for the shared heap.
*   **Source**: `runtime/major_gc.c` [runtime/major_gc.c:1-50]()

**Sources:** [runtime/domain.c:79-157](), [runtime/minor_gc.c:1-50](), [runtime/major_gc.c:1-50]().

---

## 5. Technical Diagrams

### Data Flow: From Source to Machine Code
The following diagram maps the natural language names of compilation phases to their respective implementation modules and file entities.

```mermaid
graph TD
    subgraph "Frontend_parsing_and_typing"
        SRC["Source_Code_.ml"] --> LEX["Lexer_lexer.mll"]
        LEX --> PAR["Parser_parser.mly"]
        PAR --> PT["Parsetree_parsetree.mli"]
        PT --> TYP["Typechecker_typemod.ml"]
        TYP --> TT["Typedtree_typedtree.mli"]
    end

    subgraph "Middle_End_lambda_and_middle_end"
        TT --> LAM["Lambda_lambda.mli"]
        LAM --> MAT["Match_Compiler_matching.ml"]
        MAT --> FLAM["Flambda_middle_end_flambda"]
    end

    subgraph "Backend_asmcomp"
        FLAM --> CMM["Cmm_cmmgen.ml"]
        CMM --> MACH["Mach_asmcomp"]
        MACH --> EMIT["Emit_amd64_emit.mlp"]
        EMIT --> ASM["Assembly_.s"]
    end

Sources: [Makefile:37-41](), [parsing/parser.mly:1-50](), [typing/typemod.ml:1-100](), [asmcomp/cmmgen.ml:1-50]()
```

### Runtime Domain & STW Synchronization
This diagram bridges the concept of "Multicore Execution" to the C implementation entities in the runtime.

```mermaid
graph LR
    subgraph "Domain_Lifecycle_runtime_domain.c"
        DS["caml_domain_state"]
        BT["Backup_Thread_State"]
        DS --- BT
        BT --> BT_INIT["BT_INIT_157"]
        BT --> BT_BLOCK["BT_IN_BLOCKING_SECTION_154"]
        BT --> BT_OCAML["BT_ENTERING_OCAML_155"]
    end

    subgraph "Synchronization_runtime_sync.c_and_domain.c"
        STW["Stop_The_World_Section"]
        INT["interruptor_struct_160"]
        STW --> INT
        INT --> PEND["interrupt_pending_175"]
    end

    subgraph "Memory_Management"
        MGC["Minor_GC_minor_gc.c"]
        JGC["Major_GC_major_gc.c"]
        DS --> MGC
        INT --> JGC
    end

Sources: [runtime/domain.c:154-178](), [runtime/domain.c:79-107]()
```

---

## 6. Common Abbreviations

| Abbreviation | Full Term | Context | Pointer |
| :--- | :--- | :--- | :--- |
| **Pervasives** | Standard Library Core | The default opened module | [Makefile:53-53]() |
| **Lident** | Long Identifier | Path to a value (e.g., `M.x`) | [parsing/longident.mli]() |
| **Ccomp** | C Compiler | Invoking the system C compiler | [utils/ccomp.ml]() |
| **Clflags** | Command Line Flags | Global compiler configuration | [utils/clflags.ml]() |
| **Env** | Environment | Mapping from idents to types | [typing/env.ml]() |

**Sources:** [Makefile:53-53](), [utils/ccomp.ml:1-100](), [utils/clflags.ml:1-100](), [typing/env.ml:1-100]().