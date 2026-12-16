<!-- source: DeepWiki mcp.deepwiki.com · repo java-decompiler/jd-core · page 3 Java Syntax Model (AST) · fetched 2026-11-16 -->

# Java Syntax Model (AST)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/jd/core/v1/model/javasyntax/AbstractJavaSyntaxVisitor.java](src/main/java/org/jd/core/v1/model/javasyntax/AbstractJavaSyntaxVisitor.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/expression/TernaryOperatorExpression.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/TernaryOperatorExpression.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/AbstractUpdateExpressionVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/AbstractUpdateExpressionVisitor.java)
- [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/SingleLineStatementVisitor.java](src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/SingleLineStatementVisitor.java)

</details>



## Purpose and Scope

The Java Syntax Model package (`org.jd.core.v1.model.javasyntax`) provides the complete Abstract Syntax Tree (AST) representation used throughout `jd-core` to model decompiled Java source code. Once bytecode is parsed and control flow graphs are structured, the resulting constructs are expressed as interconnected trees of declarations, statements, expressions, and type signatures. 

This page serves as a high-level parent overview of the Java syntax model architecture and its traversal mechanisms. For deep technical details on specific node implementations, refer to the child pages:
- [Expression Nodes](#3.1)
- [Declaration and Statement Nodes](#3.2)
- [Type System Model](#3.3)
- [Visitor Infrastructure and Collections](#3.4)

```mermaid
graph TD
  Root["CompilationUnit"] --> TD["TypeDeclarations"]
  TD --> CD["ClassDeclaration"]
  CD --> BD["BodyDeclaration"]
  BD --> MD["MethodDeclaration"]
  MD --> Stmts["Statement List"]
  Stmts --> Exprs["Expression Nodes"]
  
  classDef default stroke:#000,fill:none;
```
*Figure 1: High-level AST containment hierarchy from `CompilationUnit` down to expression nodes.*

**Sources:**
- `src/main/java/org/jd/core/v1/model/javasyntax/AbstractJavaSyntaxVisitor.java:20-22` []()

---

## 3.1 Expression Nodes

Expressions represent calculations, values, variable accesses, and operator evaluations within statements and declarations. The expression hierarchy anchors on the `BaseExpression` and `Expression` contracts, managing precedence, line numbering, types, and operator children such as binaries, unaries, method invocations, and conditionals like `TernaryOperatorExpression`.

For detailed information on the expression contracts, factories, and concrete types, see [Expression Nodes](#3.1).

**Sources:**
- `src/main/java/org/jd.core/v1/model/javasyntax/expression/TernaryOperatorExpression.java:12-22` []()

---

## 3.2 Declaration and Statement Nodes

Declarations structure top-level types (classes, interfaces, enums, annotations, and modules) along with their members (fields, constructors, methods, and initializers). Statements represent executable control flow instructions, including conditionals (`IfStatement`, `SwitchStatement`), loops (`WhileStatement`, `ForStatement`, `ForEachStatement`), exception handling (`TryStatement`), and block scopes.

For detailed information on declaration layouts and statement hierarchies, see [Declaration and Statement Nodes](#3.2).

**Sources:**
- `src/main/java/org/jd/core/v1/model/javasyntax/statement/SingleLineStatementVisitor.java:41-48` []()

---

## 3.3 Type System Model

The type system models Java types uniformly across primitives, reference/object types, arrays, wildcards, and parameterized generics. Classes such as `Type`, `PrimitiveType`, `ObjectType`, and `GenericType` capture fully qualified internal names, type bounds, and type arguments, enabling type resolution and assignability checks during decompilation.

For detailed information on the type hierarchy and parameter binders, see [Type System Model](#3.3).

**Sources:**
- `src/main/java/org/jd/core/v1/model/javasyntax/AbstractJavaSyntaxVisitor.java:14-19` []()

---

## 3.4 Visitor Infrastructure and Collections

AST traversal relies extensively on the visitor pattern. `AbstractJavaSyntaxVisitor` implements multiple visitor interfaces (`ExpressionVisitor`, `StatementVisitor`, `DeclarationVisitor`, `TypeVisitor`, etc.) to provide default no-op or recursive traversals over syntax trees. Specialized visitors like `SingleLineStatementVisitor` inspect specific statement subsets to compute line metrics or formatting constraints.

```mermaid
graph TD
  VisitorVisitor["AbstractJavaSyntaxVisitor"] --> DeclVis["DeclarationVisitor"]
  VisitorVisitor --> ExprVis["ExpressionVisitor"]
  VisitorVisitor --> StmtVis["StatementVisitor"]
  VisitorVisitor --> TypeVis["TypeVisitor"]
  
  VisitorVisitor --> SLV["SingleLineStatementVisitor"]
  VisitorVisitor --> AUEV["AbstractUpdateExpressionVisitor"]
  
  classDef default stroke:#000,fill:none;
```
*Figure 2: Visitor infrastructure showing `AbstractJavaSyntaxVisitor` extending multi-domain visitor contracts and specialized utility visitors.*

For detailed information on visitor contracts, nop implementations, and list collection utilities, see [Visitor Infrastructure and Collections](#3.4).

**Sources:**
- `src/main/java/org/jd/core/v1/model/javasyntax/AbstractJavaSyntaxVisitor.java:19-22` []()
- `src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/SingleLineStatementVisitor.java:18-30` []()
- `src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/AbstractUpdateExpressionVisitor.java:19-21` []()

---

