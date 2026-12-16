<!-- source: DeepWiki mcp.deepwiki.com · repo agda/agda · page 4 Compilation System · fetched 2026-11-19 -->

# Compilation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/data/MAlonzo/src/MAlonzo/RTE.hs](src/data/MAlonzo/src/MAlonzo/RTE.hs)
- [src/data/MAlonzo/src/MAlonzo/RTE/Float.hs](src/data/MAlonzo/src/MAlonzo/RTE/Float.hs)
- [src/full/Agda/Benchmarking.hs](src/full/Agda/Benchmarking.hs)
- [src/full/Agda/Compiler/Backend/Base.hs](src/full/Agda/Compiler/Backend/Base.hs)
- [src/full/Agda/Compiler/MAlonzo/Compiler.hs](src/full/Agda/Compiler/MAlonzo/Compiler.hs)
- [src/full/Agda/Compiler/MAlonzo/Encode.hs](src/full/Agda/Compiler/MAlonzo/Encode.hs)
- [src/full/Agda/Compiler/MAlonzo/HaskellTypes.hs](src/full/Agda/Compiler/MAlonzo/HaskellTypes.hs)
- [src/full/Agda/Compiler/MAlonzo/Misc.hs](src/full/Agda/Compiler/MAlonzo/Misc.hs)
- [src/full/Agda/Compiler/MAlonzo/Pragmas.hs](src/full/Agda/Compiler/MAlonzo/Pragmas.hs)
- [src/full/Agda/Compiler/MAlonzo/Pretty.hs](src/full/Agda/Compiler/MAlonzo/Pretty.hs)
- [src/full/Agda/Compiler/MAlonzo/Primitives.hs](src/full/Agda/Compiler/MAlonzo/Primitives.hs)
- [src/full/Agda/Compiler/ToTreeless.hs](src/full/Agda/Compiler/ToTreeless.hs)
- [src/full/Agda/Compiler/Treeless/Builtin.hs](src/full/Agda/Compiler/Treeless/Builtin.hs)
- [src/full/Agda/Compiler/Treeless/Compare.hs](src/full/Agda/Compiler/Treeless/Compare.hs)
- [src/full/Agda/Compiler/Treeless/EliminateDefaults.hs](src/full/Agda/Compiler/Treeless/EliminateDefaults.hs)
- [src/full/Agda/Compiler/Treeless/EliminateLiteralPatterns.hs](src/full/Agda/Compiler/Treeless/EliminateLiteralPatterns.hs)
- [src/full/Agda/Compiler/Treeless/Erase.hs](src/full/Agda/Compiler/Treeless/Erase.hs)
- [src/full/Agda/Compiler/Treeless/GuardsToPrims.hs](src/full/Agda/Compiler/Treeless/GuardsToPrims.hs)
- [src/full/Agda/Compiler/Treeless/NormalizeNames.hs](src/full/Agda/Compiler/Treeless/NormalizeNames.hs)
- [src/full/Agda/Compiler/Treeless/Pretty.hs](src/full/Agda/Compiler/Treeless/Pretty.hs)
- [src/full/Agda/Compiler/Treeless/Simplify.hs](src/full/Agda/Compiler/Treeless/Simplify.hs)
- [src/full/Agda/Compiler/Treeless/Subst.hs](src/full/Agda/Compiler/Treeless/Subst.hs)
- [src/full/Agda/Compiler/Treeless/Uncase.hs](src/full/Agda/Compiler/Treeless/Uncase.hs)
- [src/full/Agda/Compiler/Treeless/Unused.hs](src/full/Agda/Compiler/Treeless/Unused.hs)
- [src/full/Agda/Interaction/Options/Arguments.hs](src/full/Agda/Interaction/Options/Arguments.hs)
- [src/full/Agda/Interaction/Options/BashCompletion.hs](src/full/Agda/Interaction/Options/BashCompletion.hs)
- [src/full/Agda/Syntax/Treeless.hs](src/full/Agda/Syntax/Treeless.hs)
- [src/full/Agda/TypeChecking/DeadCode.hs](src/full/Agda/TypeChecking/DeadCode.hs)
- [src/full/Agda/TypeChecking/Monad/Benchmark.hs](src/full/Agda/TypeChecking/Monad/Benchmark.hs)
- [src/full/Agda/Utils/Benchmark.hs](src/full/Agda/Utils/Benchmark.hs)
- [src/full/Agda/Utils/CompressedTrie.hs](src/full/Agda/Utils/CompressedTrie.hs)
- [src/full/Agda/Utils/GetOpt.hs](src/full/Agda/Utils/GetOpt.hs)
- [src/full/Agda/Utils/Haskell/Syntax.hs](src/full/Agda/Utils/Haskell/Syntax.hs)
- [test/Compiler/simple/Issue2712.options](test/Compiler/simple/Issue2712.options)
- [test/Compiler/simple/Word.agda](test/Compiler/simple/Word.agda)
- [test/Compiler/simple/Word.out](test/Compiler/simple/Word.out)

</details>



The Agda Compilation System is responsible for translating Agda code into executable code through various backends. It serves as the bridge between Agda's type-checked internal representation and target languages like Haskell, JavaScript, LaTeX, and HTML. This page provides a high-level overview of the compilation pipeline, the Treeless intermediate representation, and the backend interface.

For information about the Type Checking System that produces the internal representation consumed by the compilation system, see [Type Checking System](#2).

## Compilation System Architecture

All Agda backends implement the `Backend'` record type (defined in `src/full/Agda/Compiler/Backend.hs`), which the shared compiler driver uses to invoke lifecycle callbacks at three levels: the whole compilation run, each module, and each definition. The GHC and JavaScript backends compile through a shared `TTerm`-based treeless intermediate representation. The LaTeX and HTML backends produce rendered output from highlighting data rather than from compiled code.

| Backend | Entry Point | Output |
|---------|-------------|--------|
| GHC/Haskell | `ghcBackend` [src/full/Agda/Compiler/MAlonzo/Compiler.hs:89-90]() | Haskell `.hs` files + native executable |
| JavaScript | `jsBackend` | `.js` / `.mjs` / `.amd.js` files |
| LaTeX | see page [LaTeX and HTML Backends](#4.4) | `.tex` files using `agda.sty` |
| HTML | see page [LaTeX and HTML Backends](#4.4) | `.html` files with syntax highlighting |

**Backend entry points and their relationship to the shared `TTerm` IR:**

```mermaid
graph TD
    InternalSyn["Agda.Syntax.Internal.Definition"] --> toTreeless["Agda.Compiler.ToTreeless.toTreeless"]
    toTreeless --> TTerm["Agda.Syntax.Treeless.TTerm"]

    TTerm --> ghcBackend["Agda.Compiler.MAlonzo.Compiler.ghcBackend"]
    TTerm --> jsBackend["Agda.Compiler.JS.Compiler.jsBackend"]

    InternalSyn --> LatexHTML["LaTeX/HTML Backends"]

    ghcBackend --> HaskellFiles[".hs files"]
    HaskellFiles --> GHC["GHC compiler"]
    GHC --> Exec["native executable"]

    jsBackend --> JSFiles[".js/.mjs files"]
    LatexHTML --> RenderedFiles[".tex/.html files"]
```

Sources:
- [src/full/Agda/Compiler/ToTreeless.hs:133-146]()
- [src/full/Agda/Compiler/MAlonzo/Compiler.hs:89-108]()

## Compilation Pipeline

The compilation process transforms Agda's internal syntax into executable code through several stages:

**Compilation stages with key functions and types:**

```mermaid
flowchart LR
    subgraph "Type Checking"
        Internal["Agda.Syntax.Internal.Definition"]
    end

    subgraph "Treeless Conversion"
        Internal -- "getCompiledClauses" --> CC["Agda.TypeChecking.CompiledClause.CompiledClauses"]
        CC -- "casetreeTop" --> TTerm0["Agda.Syntax.Treeless.TTerm"]
        TTerm0 -- "runPipeline" --> TTerm1["Optimized TTerm"]
    end

    subgraph "Backend Code Generation"
        TTerm1 --> ghcCompileDef["Agda.Compiler.MAlonzo.Compiler.ghcCompileDef"]
        TTerm1 --> jsCompileDef["Agda.Compiler.JS.Compiler.jsCompileDef"]

        ghcCompileDef --> HaskellAST["Agda.Utils.Haskell.Syntax.Decl"]
        jsCompileDef --> JSAST["Agda.Compiler.JS.Syntax.Exp"]
    end
```

1.  **`getCompiledClauses`**: Retrieves the compiled case tree from a definition's clauses [src/full/Agda/Compiler/ToTreeless.hs:64-77]().
2.  **`casetreeTop`** (inside `ccToTreelessWith`): Converts `CompiledClauses` into the initial `TTerm` [src/full/Agda/Compiler/ToTreeless.hs:153-153]().
3.  **`runPipeline` / `compilerPipeline`**: Applies a sequence of optimization passes to the `TTerm` [src/full/Agda/Compiler/ToTreeless.hs:169-173]().
4.  **`ghcCompileDef` / `jsCompileDef`**: Each backend translates the optimized `TTerm` into its own AST [src/full/Agda/Compiler/MAlonzo/Compiler.hs:103-103]().
5.  **Post-module / post-compile hooks**: Assemble and write output files, then invoke GHC or verification tools [src/full/Agda/Compiler/MAlonzo/Compiler.hs:100-102]().

Sources:
- [src/full/Agda/Compiler/ToTreeless.hs:64-182]()
- [src/full/Agda/Compiler/MAlonzo/Compiler.hs:89-108]()

## Backend Interface

All code-generating backends implement the `Backend'` record type, parameterised by five type variables. For details, see [GHC/Haskell Backend](#4.2) and [JavaScript Backend](#4.3).

```haskell
data Backend' flags env menv mod def
```

| Type Parameter | Role | GHC Implementation |
|---------------|------|--------------------|
| `flags` | Command-line flag record | `GHCFlags` [src/full/Agda/Compiler/MAlonzo/Compiler.hs:112-124]() |
| `env` | Global compilation environment | `GHCEnv` [src/full/Agda/Compiler/MAlonzo/Misc.hs:68-101]() |
| `menv` | Per-module environment | `GHCModuleEnv` [src/full/Agda/Compiler/MAlonzo/Misc.hs:106-109]() |
| `mod` | Compiled module result | `GHCModule` [src/full/Agda/Compiler/MAlonzo/Compiler.hs:204-205]() |
| `def` | Compiled definition result | `GHCDefinition` |

The compiler driver calls each backend's callbacks in a structured order, managing initialization, per-module checks, definition compilation, and finalization.

Sources:
- [src/full/Agda/Compiler/MAlonzo/Compiler.hs:89-108]()
- [src/full/Agda/Compiler/MAlonzo/Misc.hs:39-109]()

## Treeless Intermediate Representation

The Treeless IR (`TTerm`) is a simplified representation of Agda code intended for compiler backends. It replaces complex internal patterns with case expressions and removes type-checking-specific information. The `TTerm` data type defines the structure of this IR, including variables (`TVar`), primitives (`TPrim`), applications (`TApp`), lambdas (`TLam`), literals (`TLit`), constructors (`TCon`), let-bindings (`TLet`), and case expressions (`TCase`) [src/full/Agda/Syntax/Treeless.hs:81-105]().

The conversion to `TTerm` is handled by `toTreelessWith` [src/full/Agda/Compiler/ToTreeless.hs:133-146](), which takes a `CCConfig` [src/full/Agda/Compiler/ToTreeless.hs:112-112]() to configure the evaluation strategy and argument erasure. After initial conversion, a pipeline of compiler passes is applied, including optimizations such as argument erasure (`eraseTerms`), constant folding and rewriting (`simplifyTTerm`), and builtin translation [src/full/Agda/Compiler/Treeless/Erase.hs:70-76]() [src/full/Agda/Compiler/Treeless/Simplify.hs:92-99]().

For complete details on the AST constructors, compilation configuration, and optimization pipeline passes, see [Treeless Intermediate Representation](#4.1).

Sources:
- [src/full/Agda/Syntax/Treeless.hs:81-105]()
- [src/full/Agda/Compiler/ToTreeless.hs:112-146]()
- [src/full/Agda/Compiler/Treeless/Erase.hs:70-76]()
- [src/full/Agda/Compiler/Treeless/Simplify.hs:92-99]()

## GHC/Haskell Backend

The GHC backend translates optimized `TTerm` into Haskell source code via the MAlonzo compiler. It handles Agda's erasure, maps primitives to Haskell functions, and generates a `main` wrapper for executable modules. The `ghcBackend` is the entry point, configured by `GHCFlags` which define command-line options like `--compile` and `--ghc-strict` [src/full/Agda/Compiler/MAlonzo/Compiler.hs:89-124]().

The backend uses `HaskellPragma`s (such as `COMPILE GHC`) to allow users to specify custom Haskell code or types for Agda definitions [src/full/Agda/Compiler/MAlonzo/Pragmas.hs:44-54](). Primitive functions and built-in types are mapped to their Haskell equivalents in the MAlonzo runtime (`MAlonzo.RTE`), and `haskellType` ensures proper type compatibility for generated code [src/full/Agda/Compiler/MAlonzo/HaskellTypes.hs:166-187]().

For complete details on command-line options (`GHCFlags`), module hooks, the `COMPILE GHC` pragma system, and the MAlonzo runtime environment, see [GHC/Haskell Backend](#4.2).

Sources:
- [src/full/Agda/Compiler/MAlonzo/Compiler.hs:89-124]()
- [src/full/Agda/Compiler/MAlonzo/Pragmas.hs:44-54]()
- [src/full/Agda/Compiler/MAlonzo/HaskellTypes.hs:166-187]()

## JavaScript Backend

The JavaScript backend translates Agda code to JavaScript, supporting multiple module systems (CommonJS, AMD, ES6). It uses Scott encoding for data types and provides a specialized runtime (`agda-rts.js`) to support Agda's execution semantics in JS target environments.

For complete details on `JSOptions`, AST generation, module styles, and verification features, see [JavaScript Backend](#4.3).

Sources:
- [src/full/Agda/Compiler/JS/Compiler.hs:95-119]()

## LaTeX and HTML Backends

The LaTeX and HTML backends are unique in that they do not use the Treeless IR. Instead, they process internal syntax and highlighting information to produce formatted documentation and syntax-highlighted code output.

For complete details on the `agda.sty` package, environments like `AgdaAlign`, QuickLaTeX mode, and HTML syntax highlighting, see [LaTeX and HTML Backends](#4.4).

Sources:
- [src/full/Agda/Compiler/Backend.hs:1-50]()

---

