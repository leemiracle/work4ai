<!-- source: DeepWiki mcp.deepwiki.com · repo scala/scala3 · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug.md](.github/ISSUE_TEMPLATE/bug.md)
- [.github/ISSUE_TEMPLATE/crash.md](.github/ISSUE_TEMPLATE/crash.md)
- [.github/ISSUE_TEMPLATE/feature.md](.github/ISSUE_TEMPLATE/feature.md)
- [.github/ISSUE_TEMPLATE/other-issue.md](.github/ISSUE_TEMPLATE/other-issue.md)
- [.github/ISSUE_TEMPLATE/syntax-highlight.md](.github/ISSUE_TEMPLATE/syntax-highlight.md)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LLM_POLICY.md](LLM_POLICY.md)
- [README.md](README.md)
- [compiler/src/dotty/tools/dotc/Compiler.scala](compiler/src/dotty/tools/dotc/Compiler.scala)
- [compiler/src/dotty/tools/dotc/Run.scala](compiler/src/dotty/tools/dotc/Run.scala)
- [compiler/src/dotty/tools/dotc/core/CompilationUnitInfo.scala](compiler/src/dotty/tools/dotc/core/CompilationUnitInfo.scala)
- [compiler/src/dotty/tools/dotc/core/NameKinds.scala](compiler/src/dotty/tools/dotc/core/NameKinds.scala)
- [compiler/src/dotty/tools/dotc/core/NameOps.scala](compiler/src/dotty/tools/dotc/core/NameOps.scala)
- [compiler/src/dotty/tools/dotc/core/NameTags.scala](compiler/src/dotty/tools/dotc/core/NameTags.scala)
- [compiler/src/dotty/tools/dotc/core/Names.scala](compiler/src/dotty/tools/dotc/core/Names.scala)
- [compiler/src/dotty/tools/dotc/core/Phases.scala](compiler/src/dotty/tools/dotc/core/Phases.scala)
- [compiler/src/dotty/tools/dotc/core/Scopes.scala](compiler/src/dotty/tools/dotc/core/Scopes.scala)
- [compiler/src/dotty/tools/dotc/core/Signature.scala](compiler/src/dotty/tools/dotc/core/Signature.scala)
- [compiler/src/dotty/tools/dotc/core/SymbolLoaders.scala](compiler/src/dotty/tools/dotc/core/SymbolLoaders.scala)
- [compiler/src/dotty/tools/dotc/core/TastyInfo.scala](compiler/src/dotty/tools/dotc/core/TastyInfo.scala)
- [compiler/src/dotty/tools/dotc/core/TypeErasure.scala](compiler/src/dotty/tools/dotc/core/TypeErasure.scala)
- [compiler/src/dotty/tools/dotc/core/classfile/ClassfileParser.scala](compiler/src/dotty/tools/dotc/core/classfile/ClassfileParser.scala)
- [compiler/src/dotty/tools/dotc/core/tasty/NameBuffer.scala](compiler/src/dotty/tools/dotc/core/tasty/NameBuffer.scala)
- [compiler/src/dotty/tools/dotc/core/tasty/TastyUnpickler.scala](compiler/src/dotty/tools/dotc/core/tasty/TastyUnpickler.scala)
- [compiler/src/dotty/tools/dotc/transform/CheckUnused.scala](compiler/src/dotty/tools/dotc/transform/CheckUnused.scala)
- [compiler/src/dotty/tools/dotc/transform/Erasure.scala](compiler/src/dotty/tools/dotc/transform/Erasure.scala)
- [compiler/src/dotty/tools/dotc/transform/TreeChecker.scala](compiler/src/dotty/tools/dotc/transform/TreeChecker.scala)
- [compiler/test/dotty/tools/dotc/core/tasty/TastyHeaderUnpicklerTest.scala](compiler/test/dotty/tools/dotc/core/tasty/TastyHeaderUnpicklerTest.scala)
- [docs/_blog/index.html](docs/_blog/index.html)
- [docs/_docs/index.md](docs/_docs/index.md)
- [docs/_docs/internals/index.md](docs/_docs/internals/index.md)
- [docs/_docs/reference/changed-features/changed-features.md](docs/_docs/reference/changed-features/changed-features.md)
- [docs/_docs/reference/contextual/right-associative-extension-methods.md](docs/_docs/reference/contextual/right-associative-extension-methods.md)
- [docs/_docs/reference/dropped-features/dropped-features.md](docs/_docs/reference/dropped-features/dropped-features.md)
- [docs/_docs/reference/experimental/better-fors.md](docs/_docs/reference/experimental/better-fors.md)
- [docs/_docs/reference/experimental/fewer-braces.md](docs/_docs/reference/experimental/fewer-braces.md)
- [docs/_docs/reference/experimental/generalized-method-syntax.md](docs/_docs/reference/experimental/generalized-method-syntax.md)
- [docs/_docs/reference/experimental/named-typeargs.md](docs/_docs/reference/experimental/named-typeargs.md)
- [docs/_docs/reference/experimental/package-object-values.md](docs/_docs/reference/experimental/package-object-values.md)
- [docs/_docs/reference/experimental/runtimeChecked.md](docs/_docs/reference/experimental/runtimeChecked.md)
- [docs/_docs/reference/other-new-features/better-fors.md](docs/_docs/reference/other-new-features/better-fors.md)
- [docs/_docs/reference/other-new-features/indentation.md](docs/_docs/reference/other-new-features/indentation.md)
- [docs/_docs/reference/other-new-features/runtimeChecked.md](docs/_docs/reference/other-new-features/runtimeChecked.md)
- [docs/_docs/reference/other-new-features/toplevel-definitions.md](docs/_docs/reference/other-new-features/toplevel-definitions.md)
- [docs/_docs/reference/preview/into.md](docs/_docs/reference/preview/into.md)
- [docs/_docs/reference/preview/overview.md](docs/_docs/reference/preview/overview.md)
- [docs/_layouts/index.html](docs/_layouts/index.html)
- [docs/sidebar.nightly.template.yml](docs/sidebar.nightly.template.yml)
- [docs/sidebar.yml](docs/sidebar.yml)
- [library/src/scala/annotation/internal/RuntimeChecked.scala](library/src/scala/annotation/internal/RuntimeChecked.scala)
- [project/ScalaLibraryPlugin.scala](project/ScalaLibraryPlugin.scala)
- [project/build.sbt](project/build.sbt)
- [project/scripts/checkSidebarDocs.scala](project/scripts/checkSidebarDocs.scala)
- [project/scripts/docsLinksStability](project/scripts/docsLinksStability)
- [project/scripts/expected-links/reference-expected-links.txt](project/scripts/expected-links/reference-expected-links.txt)
- [project/scripts/regenerateExpectedLinks](project/scripts/regenerateExpectedLinks)
- [project/stubs.scala](project/stubs.scala)
- [sbt-test/scala2-compat/i24998/build.sbt](sbt-test/scala2-compat/i24998/build.sbt)
- [sbt-test/scala2-compat/i24998/lib/ArraysOpsTests.scala](sbt-test/scala2-compat/i24998/lib/ArraysOpsTests.scala)
- [sbt-test/scala2-compat/i24998/lib/EnumerationTests.scala](sbt-test/scala2-compat/i24998/lib/EnumerationTests.scala)
- [sbt-test/scala2-compat/i24998/lib/LazyZipTests.scala](sbt-test/scala2-compat/i24998/lib/LazyZipTests.scala)
- [sbt-test/scala2-compat/i24998/lib/MurmurHash3Tests.scala](sbt-test/scala2-compat/i24998/lib/MurmurHash3Tests.scala)
- [sbt-test/scala2-compat/i24998/lib/OrderingTests.scala](sbt-test/scala2-compat/i24998/lib/OrderingTests.scala)
- [scaladoc/resources/dotty_res/images/def-dark.svg](scaladoc/resources/dotty_res/images/def-dark.svg)
- [scaladoc/resources/dotty_res/images/def.svg](scaladoc/resources/dotty_res/images/def.svg)
- [tasty/src/dotty/tools/tasty/TastyHeaderUnpickler.scala](tasty/src/dotty/tools/tasty/TastyHeaderUnpickler.scala)
- [tasty/src/dotty/tools/tasty/TastyVersion.scala](tasty/src/dotty/tools/tasty/TastyVersion.scala)
- [tasty/test/dotty/tools/tasty/TastyVersionFormatTest.scala](tasty/test/dotty/tools/tasty/TastyVersionFormatTest.scala)
- [tests/neg-macros/i23008.check](tests/neg-macros/i23008.check)
- [tests/neg-macros/i23008/Macro_1.scala](tests/neg-macros/i23008/Macro_1.scala)
- [tests/neg-macros/i23008/Test_2.scala](tests/neg-macros/i23008/Test_2.scala)
- [tests/neg/i12554a.scala](tests/neg/i12554a.scala)
- [tests/neg/i12554b.scala](tests/neg/i12554b.scala)
- [tests/neg/outdent-dot.check](tests/neg/outdent-dot.check)
- [tests/neg/outdent-dot.scala](tests/neg/outdent-dot.scala)
- [tests/pos/no-selftype.scala](tests/pos/no-selftype.scala)
- [tests/pos/outdent-dot.scala](tests/pos/outdent-dot.scala)
- [tests/run-macros/i24006/Eval.scala](tests/run-macros/i24006/Eval.scala)
- [tests/run-macros/i24006/Test.scala](tests/run-macros/i24006/Test.scala)
- [tests/run/i13862.scala](tests/run/i13862.scala)
- [tests/warn/i15503e.scala](tests/warn/i15503e.scala)
- [tests/warn/i15503f.scala](tests/warn/i15503f.scala)
- [tests/warn/i22742.scala](tests/warn/i22742.scala)
- [tests/warn/i22969.scala](tests/warn/i22969.scala)
- [tests/warn/i23349.scala](tests/warn/i23349.scala)
- [tests/warn/i23494.scala](tests/warn/i23494.scala)
- [tests/warn/unused-params.scala](tests/warn/unused-params.scala)

</details>



## Purpose and Scope

This document provides a high-level introduction to the Scala 3 compiler repository at [https://github.com/scala/scala3](https://github.com/scala/scala3). It describes the repository's structure, main components, and how they interact to provide the complete Scala 3 toolchain.

The Scala 3 compiler repository contains:
- The Scala 3 compiler (`dotc`) and its various phases.
- The Scala standard library.
- The TASTy format for separate compilation and metaprogramming.
- Build infrastructure including bootstrapping logic.
- Testing frameworks and the community build.
- Developer tooling, including Scaladoc and REPL.

For detailed information about specific subsystems:
- Compilation pipeline details: see [Compilation Pipeline](#1.1).
- Core systems (Contexts, Symbols, Phases): see [Core Components](#1.2).

## Repository Structure

```mermaid
graph TB
    Root["Repository Root"]
    
    Compiler["compiler/src/<br/>Compiler Sources"]
    Library["library/src/<br/>Standard Library"]
    TastyCore["tasty/src/<br/>TASTy Core"]
    
    BuildDef["project/Build.scala<br/>SBT Build Definition"]
    CI[".github/workflows/<br/>CI Configuration"]
    Tests["tests/<br/>Test Suites"]
    
    CompilerCore["dotty/tools/dotc/<br/>Compiler Core"]
    AST["ast/<br/>Abstract Syntax Trees"]
    Core["core/<br/>Types, Symbols, Contexts"]
    Typer["typer/<br/>Type Checking"]
    Transform["transform/<br/>Tree Transformations"]
    Backend["backend/<br/>Code Generation"]
    
    Root --> Compiler
    Root --> Library
    Root --> TastyCore
    Root --> BuildDef
    Root --> CI
    Root --> Tests
    
    Compiler --> CompilerCore
    CompilerCore --> AST
    CompilerCore --> Core
    CompilerCore --> Typer
    CompilerCore --> Transform
    CompilerCore --> Backend
```
Sources: [compiler/src/dotty/tools/dotc/Compiler.scala:1-10](), [README.md:1-10]()

## Main Components

The Scala 3 compiler is organized into several major subsystems. The architecture centers around the `Compiler` class, which orchestrates the flow of `CompilationUnit` objects through a sequence of `Phase` objects.

```mermaid
graph TB
    subgraph Frontend["Frontend - Parsing & Naming"]
        Parser["Parser<br/>untpd.Tree construction"]
        TyperPhase["TyperPhase<br/>Namer & Typer"]
    end
    
    subgraph CoreTypes["Core Systems"]
        Context["Context<br/>Compilation state"]
        Symbols["Symbols & SymDenotations<br/>Symbol table"]
        Types["Types.Type<br/>Type representations"]
    end
    
    subgraph Transforms["Transformations"]
        Pickler["Pickler<br/>TASTY generation"]
        Inlining["Inlining<br/>Macro expansion"]
        Erasure["Erasure<br/>Type removal"]
        PatternMatcher["PatternMatcher<br/>Decision trees"]
    end
    
    subgraph Backend["Backend"]
        GenBCode["GenBCode<br/>JVM bytecode"]
    end
    
    Parser --> TyperPhase
    TyperPhase --> Pickler
    Pickler --> Inlining
    Inlining --> PatternMatcher
    PatternMatcher --> Erasure
    Erasure --> GenBCode
    
    Context -.provides env.-> TyperPhase
    Symbols -.references.-> TyperPhase
    Types -.describes.-> TyperPhase
```

### Key Subsystems

| Subsystem | Primary Responsibility | Key Classes |
| :--- | :--- | :--- |
| **Frontend** | Lexical analysis, parsing, and initial type checking. | `Parser` [compiler/src/dotty/tools/dotc/Compiler.scala:34](), `TyperPhase` [compiler/src/dotty/tools/dotc/Compiler.scala:35]() |
| **Core** | Fundamental abstractions like types, symbols, and the compilation context. | `Context` [compiler/src/dotty/tools/dotc/Run.scala:45](), `Symbol` [compiler/src/dotty/tools/dotc/core/SymbolLoaders.scala:37](), `Type` [compiler/src/dotty/tools/dotc/core/TypeErasure.scala:77]() |
| **Transformations** | Progressive lowering of high-level Scala to JVM-compatible trees. | `Erasure` [compiler/src/dotty/tools/dotc/transform/Erasure.scala:41](), `PatternMatcher` [compiler/src/dotty/tools/dotc/Compiler.scala:84]() |
| **Backend** | Generation of target-specific code (JVM bytecode or JS). | `GenBCode` [compiler/src/dotty/tools/dotc/Compiler.scala:114](), `PrepJSInterop` [compiler/src/dotty/tools/dotc/Compiler.scala:44]() |

Sources: [compiler/src/dotty/tools/dotc/Compiler.scala:29-115](), [compiler/src/dotty/tools/dotc/Run.scala:45-46]()

## Compilation Pipeline

The compilation pipeline transforms source code through multiple representations, from `untpd.Tree` (untyped) to `tpd.Tree` (typed), and finally to bytecode.

Title: **Compiler Phase Flow and Tree Evolution**

```mermaid
graph LR
    subgraph Representation["Tree State"]
        Untyped["untpd.Tree"]
        Typed["tpd.Tree"]
        Erased["Erased Trees"]
    end

    subgraph Pipeline["Compiler.phases"]
        P1["Parser"]
        P2["TyperPhase"]
        P3["Pickler"]
        P4["Erasure"]
        P5["GenBCode"]
    end

    Untyped --> P1
    P1 --> P2
    P2 --> Typed
    Typed --> P3
    P3 --> P4
    P4 --> Erased
    Erased --> P5
```

- **Parsing**: The `Parser` phase converts source text into an untyped abstract syntax tree (`untpd.Tree`) [compiler/src/dotty/tools/dotc/Compiler.scala:34]().
- **Type Checking**: The `TyperPhase` performs name resolution via `Namer` and type assignment via `Typer`, producing a typed tree (`tpd.Tree`) [compiler/src/dotty/tools/dotc/Compiler.scala:35]().
- **Pickling**: The `Pickler` phase serializes the typed AST into the TASTy format [compiler/src/dotty/tools/dotc/Compiler.scala:50]().
- **Erasure**: The `Erasure` phase removes Scala-specific types (e.g., generics, value classes) to match the JVM type model [compiler/src/dotty/tools/dotc/transform/Erasure.scala:41]().
- **Bytecode Generation**: `GenBCode` uses the ASM library to emit JVM `.class` files [compiler/src/dotty/tools/dotc/Compiler.scala:114]().

For details, see [Compilation Pipeline](#1.1).

Sources: [compiler/src/dotty/tools/dotc/Compiler.scala:29-115](), [compiler/src/dotty/tools/dotc/transform/Erasure.scala:41-52]()

## Core Abstractions

The compiler relies on a set of core abstractions that maintain the symbol table and compilation state.

- **Contexts**: The `Context` object threads state (like the current `Run`, `Scope`, or `Phase`) through the compiler [compiler/src/dotty/tools/dotc/Run.scala:45]().
- **Symbols and Denotations**: A `Symbol` represents a definition (class, method, etc.). Its content, which can change across phases, is stored in a `Denotation` [compiler/src/dotty/tools/dotc/core/SymbolLoaders.scala:37](), [compiler/src/dotty/tools/dotc/transform/Erasure.scala:53-54]().
- **Names**: All identifiers are interned as `Name` objects, categorized into `TermName` and `TypeName` [compiler/src/dotty/tools/dotc/core/Names.scala:31](), [compiler/src/dotty/tools/dotc/core/Names.scala:161]().

For details, see [Core Components](#1.2).

Sources: [compiler/src/dotty/tools/dotc/core/Names.scala:31-180](), [compiler/src/dotty/tools/dotc/transform/Erasure.scala:53-60]()

## Build and Testing

The Scala 3 project uses a multi-stage bootstrapping process.

- **Bootstrapping**: The `referenceVersion` (a stable published compiler) is used to build a "non-bootstrapped" version of the current source code, which then compiles itself to produce the final "bootstrapped" compiler [docs/sidebar.yml:1-10]().
- **Testing**: Validation is performed using the `TreeChecker` phase to ensure AST invariants [compiler/src/dotty/tools/dotc/transform/TreeChecker.scala:39](), along with a massive suite of `pos`, `neg`, and `run` tests.
- **CI**: GitHub Actions workflows handle the automated build and testing pipeline [README.md:3]().

Sources: [compiler/src/dotty/tools/dotc/transform/TreeChecker.scala:29-39](), [README.md:1-25]()

---

