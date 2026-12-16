<!-- source: DeepWiki mcp.deepwiki.com · repo ocaml/ocaml · page 2 Compiler Architecture · fetched 2026-11-17 -->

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

