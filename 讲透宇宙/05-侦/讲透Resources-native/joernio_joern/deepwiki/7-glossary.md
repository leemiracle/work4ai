<!-- source: DeepWiki mcp.deepwiki.com · repo joernio/joern · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/ExtendedCfgNode.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/ExtendedCfgNode.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/nodemethods/ExtendedCfgNodeMethods.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/nodemethods/ExtendedCfgNodeMethods.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/package.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/package.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/Engine.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/Engine.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/TaskCreator.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/TaskCreator.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/TaskSolver.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/TaskSolver.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/package.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/package.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/ast/MethodParameterTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/ast/MethodParameterTests.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/querying/LocationQueryTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/querying/LocationQueryTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/CallGraphTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/CallGraphTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/CfgTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/CfgTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/dataflow/FunctionCallTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/dataflow/FunctionCallTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/dataflow/LambdaTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/dataflow/LambdaTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/dataflow/ObjectTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/dataflow/ObjectTests.scala)
- [joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/TypeTests.scala](joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/TypeTests.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/Location.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/Location.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/NodeTypeStarters.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/NodeTypeStarters.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/Steps.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/Steps.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AnnotationLiteralNodeMethods.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AnnotationLiteralNodeMethods.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AnnotationNodeMethods.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AnnotationNodeMethods.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AstNodeMethods.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AstNodeMethods.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/CfgNodeMethods.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/CfgNodeMethods.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/package.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/package.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/expressions/generalizations/AstNodeTraversal.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/expressions/generalizations/AstNodeTraversal.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/expressions/generalizations/CfgNodeTraversal.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/expressions/generalizations/CfgNodeTraversal.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/structure/ConfigFileTraversal.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/structure/ConfigFileTraversal.scala)
- [semanticcpg/src/test/scala/io/shiftleft/semanticcpg/language/StepsTest.scala](semanticcpg/src/test/scala/io/shiftleft/semanticcpg/language/StepsTest.scala)

</details>



## Purpose and Scope
This page defines core codebase-specific terminology, architectural jargon, abbreviations, and domain concepts used throughout the Joern platform and its underlying libraries (such as `codepropertygraph`, `x2cpg`, `semanticcpg`, and `dataflowengineoss`). Each entry provides precise technical descriptions along with direct file pointers and class references to assist developers and security researchers navigating the repository.

---

## 1. Core Architecture & Infrastructure Terms

### Code Property Graph (CPG)
A unified, graph-based intermediate representation of source code that combines Abstract Syntax Trees (ASTs), Control Flow Graphs (CFGs), Control Dependence Graphs (CDGs), and Data Dependence Graphs (DDGs). In Joern, the CPG is stored using `flatgraph` or `codepropertygraph` formats and is queried via traversal domain-specific languages (DSLs).
- Defined in external library: `io.shiftleft.codepropertygraph.generated.Cpg`
- Sources: `[semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/NodeTypeStarters.scala:3-14]()`, `[semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/package.scala:4-6]()`

### x2cpg
The shared framework providing common infrastructure, traits, and AST-building blocks for all language frontends (`pysrc2cpg`, `javasrc2cpg`, `gosrc2cpg`, etc.). It normalizes frontend output into standard CPG structures via `AstCreatorBase`.
- Defined in: `[joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:23-28]()`
- Sources: `[joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:23-28]()`

### AstCreator
The abstract base class (`AstCreatorBase`) and concrete per-frontend implementations responsible for walking parser-specific syntax trees and translating them into CPG nodes and edges.
- Defined in: `[joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:23-42]()`
- Sources: `[joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:23-42]()`

### DiffGraphBuilder
A transactional graph mutation buffer used during CPG generation and analysis passes (`Cpg.newDiffGraphBuilder`). Instead of modifying the graph in-place immediately, AST creators and passes append nodes, edges, and property modifications to a `DiffGraphBuilder`, which is later batched and applied to the CPG.
- Defined in: `[joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:30-31]()`
- Sources: `[joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:30-31]()`

Diagram: Natural Language Space to Code Entity Space for CPG Generation
```mermaid
graph TD
    A["SourceCode"] --> B["ParserAST"]
    B --> C["AstCreatorBase"]
    C -->| "AccumulatesMutations" | D["DiffGraphBuilder"]
    D -->| "AppliedBatch" | E["Cpg"]

    subgraph "x2cpg Framework"
        C
        D
    end
    subgraph "Core Storage"
        E
    end
```
*Figure 1: Mapping natural language concepts to `AstCreatorBase`, `DiffGraphBuilder`, and `Cpg` entities.*
Sources: `[joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:23-42]()`

---

## 2. Graph Nodes & Structural Concepts

### TYPE_DECL
A CPG node representing a type declaration (class, struct, interface, enum, or trait). It contains members, modifier information, and pointers to base types, forming the basis of the type hierarchy layer.
- Defined in generated schema: `io.shiftleft.codepropertygraph.generated.nodes.TypeDecl`
- Sources: `[semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/StepsTest.scala:16-18]()`, `[semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/package.scala:6-10]()`

### Fake Global Method
A synthetic `METHOD` node created by frontends to encapsulate top-level statements, module-level variable declarations, and unbound code that does not reside inside an explicit user-defined function or class. It ensures every instruction in a file belongs to a callable method structure.
- Created via: `io.joern.x2cpg.passes.frontend.MetaDataPass` and file scope builders (`globalNamespaceBlock`).
- Sources: `[joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:51-59]()`

### Overlay / Layer
An optional post-processing pass or enrichment module applied to an existing base CPG. Layers add specialized edges and nodes—such as control flow edges (`CfgNodeMethods`), interprocedural call graphs, or data dependence graphs (`ExtendedCfgNode`)—without mutating the underlying AST base layer.
- Implemented via: `io.shiftleft.semanticcpg.language.nodemethods.CfgNodeMethods` and `io.joern.dataflowengineoss.language.ExtendedCfgNode`.
- Sources: `[semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/CfgNodeMethods.scala:15-48]()`, `[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/ExtendedCfgNode.scala:15-22]()`

Diagram: Natural Language Space to Code Entity Space for Graph Layers
```mermaid
graph TD
    F["OverlayLayer"] --> G["CfgNodeMethods"]
    G --> H["BaseASTLayer"]
    G --> I["CFGAndCDGLayer"]
    G --> J["DDGDataflowLayer"]
    
    subgraph "CPG Enrichment"
        H
        I
        J
    end
```
*Figure 2: Mapping overlay and layer concepts to `CfgNodeMethods` and graph enrichment passes.*
Sources: `[semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/CfgNodeMethods.scala:42-88]()`, `[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/ExtendedCfgNode.scala:17-29]()`

---

## 3. Analysis, Engine & Dataflow Terms

### Semantics
Declarative rules defining how data flows through system and library function calls (e.g., whether data passes from the first argument to the return value of a function like `taintSource` or `concat`). Defined via ANTLR grammars or default semantics configurations (`DefaultSemantics`, `Semantics`).
- Defined in: `io.joern.dataflowengineoss.semanticsloader.Semantics` and `io.joern.dataflowengineoss.DefaultSemantics`
- Sources: `[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/Engine.scala:3-7]()`, `[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/ExtendedCfgNode.scala:17-22]()`

### Reaching Definitions
A standard dataflow analysis problem tracking which variable assignments (definitions) reach a particular program point without being intermediate-reassigned. Used internally to build the Data Dependence Graph (DDG) via `Engine`, `TaskSolver`, and `TaskCreator`.
- Implemented in: `io.joern.dataflowengineoss.queryengine.Engine` and `io.joern.dataflowengineoss.queryengine.TaskSolver`
- Sources: `[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/Engine.scala:43-54]()`, `[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/TaskSolver.scala:30-45]()`

### Slicing
The process of extracting a sub-graph of the CPG relevant to a specific variable, line, or security concern (Program Slicing). Joern supports data-flow reachability queries via `reachableBy`, `reachableByFlows`, and `reachableByDetailed`.
- Implemented in: `io.joern.dataflowengineoss.language.ExtendedCfgNode`
- Sources: `[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/ExtendedCfgNode.scala:31-70]()`

### SARIF (Static Analysis Results Interchange Format)
An industry-standard JSON-based format for outputting static analysis scan results. Joern includes extensions to export query findings and dataflow paths directly into SARIF format for CI/CD integration.
- Implemented in: `io.shiftleft.semanticcpg.language.SarifExtension`
- Sources: `[semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/package.scala:1-8]()`

---

## 4. Tooling & Ecosystem Terms

### astgen
External language-specific binary AST parser tools (implemented in TypeScript/JavaScript, Rust, or Swift depending on the frontend) that parse source files into intermediate JSON AST structures, which are subsequently consumed by frontends like `jssrc2cpg`, `rust2cpg`, and `swiftsrc2cpg`.
- Invoked via: `io.joern.x2cpg.utils.AstGenRunner` (or frontend-specific binary runners).
- Sources: `[semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/NodeTypeStarters.scala:1-14]()`

### querydb
The pre-packaged vulnerability query database module containing security queries for C/C++, Java, PHP, Android, and other languages. It provides metadata tagging (`cwe`, `owasp`, `cred`) and execution fixtures for automated scanning.
- Defined in querydb module and executed via console search/scan infrastructure.
- Sources: `[semanticcpg/src/test/scala/io/shiftleft/semanticcpg/language/StepsTest.scala:1-15]()`