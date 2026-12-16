<!-- source: DeepWiki mcp.deepwiki.com · repo joernio/joern · page 3 Language Frontends · fetched 2026-11-16 -->

# Language Frontends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/main/scala/io/joern/console/cpgcreation/CCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/CCpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/CSharpCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/CSharpCpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/CpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/CpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/GhidraCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/GhidraCpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/GoCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/GoCpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/JavaCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/JavaCpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/JavaSrcCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/JavaSrcCpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/JsCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/JsCpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/JsSrcCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/JsSrcCpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/KotlinCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/KotlinCpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/LlvmCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/LlvmCpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/PhpCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/PhpCpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/PythonSrcCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/PythonSrcCpgGenerator.scala)
- [dataflowengineoss/build.sbt](dataflowengineoss/build.sbt)
- [joern-cli/frontends/c2cpg/build.sbt](joern-cli/frontends/c2cpg/build.sbt)
- [joern-cli/frontends/ghidra2cpg/build.sbt](joern-cli/frontends/ghidra2cpg/build.sbt)
- [joern-cli/frontends/javasrc2cpg/build.sbt](joern-cli/frontends/javasrc2cpg/build.sbt)
- [joern-cli/frontends/jimple2cpg/build.sbt](joern-cli/frontends/jimple2cpg/build.sbt)
- [joern-cli/frontends/kotlin2cpg/build.sbt](joern-cli/frontends/kotlin2cpg/build.sbt)
- [joern-cli/frontends/php2cpg/build.sbt](joern-cli/frontends/php2cpg/build.sbt)
- [joern-cli/frontends/pysrc2cpg/build.sbt](joern-cli/frontends/pysrc2cpg/build.sbt)
- [joern-cli/frontends/x2cpg/build.sbt](joern-cli/frontends/x2cpg/build.sbt)
- [macros/build.sbt](macros/build.sbt)
- [semanticcpg/build.sbt](semanticcpg/build.sbt)

</details>



## Purpose and Scope

Language frontends are the components responsible for parsing source code in various programming languages and converting it into Joern's unified Code Property Graph (CPG) representation. Each frontend implements language-specific parsing logic while adhering to a common architectural pattern provided by the `x2cpg` framework [joern-cli/frontends/x2cpg/build.sbt:1-29]() to enable consistent CPG generation across all supported languages.

This page provides a high-level overview of all language frontends and their common processing patterns: parsing, AST creation, type resolution, and CPG generation. Because this is a parent page, deep technical details are delegated to dedicated child pages for each frontend.

Sources: [joern-cli/frontends/x2cpg/build.sbt:1-29]()

---

## Overview of Supported Frontends

Joern includes twelve language frontends distributed as part of the `joern-cli` package, supporting source code, bytecode, binaries, and intermediate representations.

| Frontend | Language / Target | Module Name | Parser / Engine Technology | Child Page Link |
|----------|-------------------|-------------|----------------------------|-----------------|
| `rubysrc2cpg` | Ruby | `rubysrc2cpg` | `ruby_ast_gen` & JRuby | [Ruby Frontend](#3.1) |
| `kotlin2cpg` | Kotlin | `kotlin2cpg` | IntelliJ PSI & Kotlin Compiler API | [Kotlin Frontend](#3.2) |
| `c2cpg` | C/C++ | `c2cpg` | Eclipse CDT [joern-cli/frontends/c2cpg/build.sbt:11-17]() | [C/C++ Frontend](#3.3) |
| `jssrc2cpg` | JavaScript/TypeScript | `jssrc2cpg` | Babel JSON AST via `astgen` | [JavaScript/TypeScript Frontend](#3.4) |
| `javasrc2cpg` | Java (source) | `javasrc2cpg` | JavaParser & JavaSymbolSolver [joern-cli/frontends/javasrc2cpg/build.sbt:11-18]() | [Java Frontend](#3.5) |
| `php2cpg` | PHP | `php2cpg` | PHP-Parser via PHP Composer [joern-cli/frontends/php2cpg/build.sbt:5-65]() | [PHP Frontend](#3.6) |
| `csharpsrc2cpg` | C# | `csharpsrc2cpg` | `dotnetastgen` (Roslyn-based) | [C# Frontend](#3.7) |
| `pysrc2cpg` | Python | `pysrc2cpg` | JavaCC Python grammar & Visitor [joern-cli/frontends/pysrc2cpg/build.sbt:1-38]() | [Python Frontend](#3.8) |
| `swiftsrc2cpg` | Swift | `swiftsrc2cpg` | `SwiftAstGen` syntax tree | [Swift Frontend](#3.9) |
| `rust2cpg` | Rust | `rust2cpg` | `rust_ast_gen` runner | [Rust Frontend](#3.10) |
| `gosrc2cpg` | Go | `gosrc2cpg` | `goastgen` parser AST | [Go Frontend](#3.11) |
| `jimple2cpg` / `ghidra2cpg` | Bytecode & Binaries | `jimple2cpg`, `ghidra2cpg` | Soot [joern-cli/frontends/jimple2cpg/build.sbt:11-17]() / Ghidra PCode [joern-cli/frontends/ghidra2cpg/build.sbt:17-24]() | [Bytecode and Binary Frontends](#3.12) |

Sources: [joern-cli/frontends/c2cpg/build.sbt:11-17](), [joern-cli/frontends/javasrc2cpg/build.sbt:11-18](), [joern-cli/frontends/php2cpg/build.sbt:5-65](), [joern-cli/frontends/jimple2cpg/build.sbt:11-17](), [joern-cli/frontends/ghidra2cpg/build.sbt:17-24](), [joern-cli/frontends/pysrc2cpg/build.sbt:1-38]()

---

## Common Processing Patterns

Regardless of the target language, every Joern frontend follows a standardized four-stage processing pipeline to transform raw source artifacts into rich CPG graphs, mediated by shared infrastructure in `x2cpg`.

### Frontend Pipeline Architecture
```mermaid
graph TD
    Source["Source Code / Binaries"] --> Parsing["1. Parsing & AST Generation"]
    Parsing --> ASTCreation["2. AstCreator / AST Building"]
    ASTCreation --> TypeResolution["3. Type Resolution & Scope Management"]
    TypeResolution --> CPGGen["4. DiffGraphBuilder CPG Emission"]

    Sources: [joern-cli/frontends/x2cpg/build.sbt:1-29]()
```

### Frontend-to-Code Entity Mapping
```mermaid
graph TD
    PythonGen["PythonSrcCpgGenerator"] --> PyParse["pysrc2cpg (PythonGrammar.jj)"]
    JavaGen["JavaCpgGenerator"] --> JavaParse["javasrc2cpg (JavaParser)"]
    CPlusPlusGen["CCpgGenerator"] --> CDTParse["c2cpg (Eclipse CDT)"]
    BytecodeGen["JimpleCpgGenerator"] --> SootParse["jimple2cpg (Soot)"]

    PyParse --> DiffGraph["DiffGraphBuilder"]
    JavaParse --> DiffGraph
    CDTParse --> DiffGraph
    SootParse --> DiffGraph

    Sources: [console/src/main/scala/io/joern/console/cpgcreation/PythonSrcCpgGenerator.scala:12-30](), [joern-cli/frontends/x2cpg/build.sbt:1-29]()
```

### 1. Parsing and AST Generation
Frontends either embed native compiler parser libraries or invoke external binary parsers. For instance, `c2cpg` integrates the Eclipse CDT core libraries [joern-cli/frontends/c2cpg/build.sbt:11-17](), `javasrc2cpg` uses JavaParser and JavaSymbolSolver [joern-cli/frontends/javasrc2cpg/build.sbt:11-18](), `jimple2cpg` utilizes Soot for Java bytecode [joern-cli/frontends/jimple2cpg/build.sbt:11-17](), `pysrc2cpg` compiles a JavaCC grammar [joern-cli/frontends/pysrc2cpg/build.sbt:1-38](), and `php2cpg` manages external PHP-Parser phar artifacts [joern-cli/frontends/php2cpg/build.sbt:5-65]().

Sources: [joern-cli/frontends/c2cpg/build.sbt:11-17](), [joern-cli/frontends/javasrc2cpg/build.sbt:11-18](), [joern-cli/frontends/jimple2cpg/build.sbt:11-17](), [joern-cli/frontends/pysrc2cpg/build.sbt:1-38](), [joern-cli/frontends/php2cpg/build.sbt:5-65]()

### 2. AST Creation (`AstCreator`)
The frontend's `AstCreator` classes traverse parsed AST nodes, mapping language-specific syntax elements to standard CPG nodes (`METHOD`, `CALL`, `LOCAL`, `IDENTIFIER`, `BLOCK`, etc.). This phase relies heavily on `x2cpg` base traits and builders.

Sources: [joern-cli/frontends/x2cpg/build.sbt:1-29]()

### 3. Type Resolution and Scope Management
During or after AST creation, frontends utilize symbol tables, scope managers, and type recovery configurations (such as `PythonSrcCpgGenerator` wrapping `XTypeRecoveryConfig` [console/src/main/scala/io/joern/console/cpgcreation/PythonSrcCpgGenerator.scala:12-30]()) to resolve local variables, methods, and member references.

Sources: [console/src/main/scala/io/joern/console/cpgcreation/PythonSrcCpgGenerator.scala:12-30](), [joern-cli/frontends/x2cpg/build.sbt:1-29]()

### 4. CPG Generation
Changes are accumulated into a `DiffGraphBuilder` structure provided by `codepropertygraph`. Once traversal completes, graph modifications are atomically applied to produce the final CPG output file.

Sources: [joern-cli/frontends/x2cpg/build.sbt:1-29]()

---

## Frontend Details and Child Pages

For comprehensive technical documentation on each language frontend, refer to the respective child pages:

- **Ruby:** For architecture details including `AstCreator`, `RubyIntermediateAst`, `RubyScope`, and type recovery, see [Ruby Frontend](#3.1).
- **Kotlin:** For integration with Kotlin compiler BindingContext and PSI utilities, see [Kotlin Frontend](#3.2).
- **C/C++:** For Eclipse CDT integration, macro handling, and compilation databases, see [C/C++ Frontend](#3.3).
- **JavaScript/TypeScript:** For Babel AST processing and AstGen runners, see [JavaScript/TypeScript Frontend](#3.4).
- **Java:** For JavaParser, JavaSymbolSolver, and Delombok support, see [Java Frontend](#3.5).
- **PHP:** For PHP-Parser domain model and scope management, see [PHP Frontend](#3.6).
- **C#:** For `dotnetastgen` JSON AST processing and CSharpScope, see [C# Frontend](#3.7).
- **Python:** For JavaCC grammar parsing and ContextStack management, see [Python Frontend](#3.8).
- **Swift:** For SwiftAstGen syntax tree processing and type providers, see [Swift Frontend](#3.9).
- **Rust:** For `rust_ast_gen` integration, visitor dispatch, and trait/impl naming, see [Rust Frontend](#3.10).
- **Go:** For `goastgen` parser AST and GoGlobal shared state, see [Go Frontend](#3.11).
- **Bytecode & Binaries:** For Soot/Jimple bytecode and Ghidra PCode analysis, see [Bytecode and Binary Frontends](#3.12).

Sources: [joern-cli/frontends/jimple2cpg/build.sbt:1-17](), [joern-cli/frontends/ghidra2cpg/build.sbt:17-24]()

---

