<!-- source: DeepWiki mcp.deepwiki.com · repo joernio/joern · page 2 Core Components · fetched 2026-11-16 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/JsSrc2Cpg.scala](joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/JsSrc2Cpg.scala)
- [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/Main.scala](joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/Main.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/X2Cpg.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/X2Cpg.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPClient.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPClient.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPServer.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPServer.scala)
- [joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/utils/RetryableAssertionTests.scala](joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/utils/RetryableAssertionTests.scala)
- [joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/utils/server/FrontendHTTPServerTests.scala](joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/utils/server/FrontendHTTPServerTests.scala)

</details>



This page documents the shared infrastructure and cross-cutting systems that support all language frontends in Joern. The core components provide common utilities for AST creation, type inference, CPG passes, dependency resolution, and server infrastructure that are reused across different programming languages.

For information about specific language frontends that use these components, see [Language Frontends](#3). For architectural details, see [Architecture](#1.1).

## 2.1. x2cpg Framework

The `x2cpg` framework provides shared utilities and base classes used across all language frontends [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/X2Cpg.scala:1-178](). Key components include `AstCreatorBase` for translating language ASTs into CPG nodes via `DiffGraphBuilder`, `SourceFiles` for file discovery, `VariableScopeManager` for tracking scopes, `ProgramSummary` for cross-language summaries, and `FrontendHTTPServer` for running frontends in an HTTP server mode [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPServer.scala:1-58]().

```mermaid
graph TB
    subgraph "io.joern.x2cpg"
        X2CpgMain["X2CpgMain<br/>[X2Cpg.scala]"]
        FrontendHTTPServer["FrontendHTTPServer<br/>[FrontendHTTPServer.scala]"]
        FrontendHTTPClient["FrontendHTTPClient<br/>[FrontendHTTPClient.scala]"]
        AstCreatorBase["AstCreatorBase<br/>[X2Cpg.scala]"]
    end
    X2CpgMain --> FrontendHTTPServer
    FrontendHTTPServer --> AstCreatorBase
    FrontendHTTPClient --> FrontendHTTPServer

    style X2CpgMain fill:#f9f9f9
    style FrontendHTTPServer fill:#f9f9f9
    style FrontendHTTPClient fill:#f9f9f9
    style AstCreatorBase fill:#f9f9f9
```
Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/X2Cpg.scala:1-178](), [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPServer.scala:1-58](), [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPClient.scala:1-21]()

For details, see [x2cpg Framework](#2.1).

## 2.2. Type Recovery System

The `XTypeRecovery` system infers and propagates type information through iterative static analysis [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/XTypeRecovery.scala:20-248](). It utilizes a thread-safe `SymbolTable` to track types of local variables, call aliases, and collections, and relies on `XTypeHintCallLinker` to link unresolved calls to actual method declarations. This is particularly crucial for dynamically-typed languages.

```mermaid
graph TB
    subgraph "io.joern.x2cpg.passes.frontend"
        XTypeRecovery["XTypeRecovery<br/>[XTypeRecovery.scala]"]
        SymbolTable["SymbolTable<br/>[SymbolTable.scala]"]
        XTypeHintCallLinker["XTypeHintCallLinker<br/>[XTypeHintCallLinker.scala]"]
    end
    XTypeRecovery --> SymbolTable
    XTypeRecovery --> XTypeHintCallLinker

    style XTypeRecovery fill:#f9f9f9
    style SymbolTable fill:#f9f9f9
    style XTypeHintCallLinker fill:#f9f9f9
```
Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/XTypeRecovery.scala:20-248]()

For details, see [Type Recovery System](#2.2).

## 2.3. CPG Passes: CFG, CDG, and Call Graph

Shared post-processing passes transform the initial AST-based CPG into an enriched Code Property Graph containing control flow graphs (CFG via `CfgCreator`/`CfgCreationPass`), control dependence graphs (CDG via `CdgPass`), method stubs (`MethodStubCreator`), call graph linkers, and type relation passes [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/X2Cpg.scala:4-9](). These layers enable precise static analysis and dataflow queries.

```mermaid
graph TB
    subgraph "io.shiftleft.semanticcpg.layers"
        Base["Base<br/>[Base.scala]"]
        ControlFlow["ControlFlow<br/>[ControlFlow.scala]"]
        CallGraph["CallGraph<br/>[CallGraph.scala]"]
        TypeRelations["TypeRelations<br/>[TypeRelations.scala]"]
    end
    Base --> ControlFlow
    ControlFlow --> CallGraph
    CallGraph --> TypeRelations

    style Base fill:#f9f9f9
    style ControlFlow fill:#f9f9f9
    style CallGraph fill:#f9f9f9
    style TypeRelations fill:#f9f9f9
```
Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/X2Cpg.scala:4-9]()

For details, see [CPG Passes: CFG, CDG, and Call Graph](#2.3).

## 2.4. Dependency Resolution and External Tooling

Frontends often interact with external build tools, package managers, and binary parsers [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/X2Cpg.scala:100-116](). This subsystem covers Gradle/Maven dependency resolution for Java/JVM frontends, `astgen` binary runners for JavaScript/TypeScript and C#, external command execution, and per-language dependency downloaders that fetch libraries to enrich type resolution.

```mermaid
graph TB
    subgraph "External Tooling Infrastructure"
        AstGenRunner["AstGenRunner<br/>External Binary Runner"]
        DependencyDownloader["DependencyDownloader<br/>Gradle/Maven/Composer/Pip"]
        ExternalCmd["External Command Execution"]
    end
    AstGenRunner --> ExternalCmd
    DependencyDownloader --> ExternalCmd

    style AstGenRunner fill:#f9f9f9
    style DependencyDownloader fill:#f9f9f9
    style ExternalCmd fill:#f9f9f9
```
Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/X2Cpg.scala:100-116]()

For details, see [Dependency Resolution and External Tooling](#2.4).

---

