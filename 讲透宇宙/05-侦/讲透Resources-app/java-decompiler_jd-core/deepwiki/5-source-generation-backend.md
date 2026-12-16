<!-- source: DeepWiki mcp.deepwiki.com · repo java-decompiler/jd-core · page 5 Source Generation Backend · fetched 2026-11-16 -->

# Source Generation Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/jd/core/v1/model/javasyntax/expression/TypeReferenceDotClassExpression.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/TypeReferenceDotClassExpression.java)
- [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/JavaSyntaxToJavaFragmentProcessor.java](src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/JavaSyntaxToJavaFragmentProcessor.java)

</details>



The Source Generation Backend represents the final phase of the `jd-core` decompilation pipeline. Its core responsibility is to translate the high-level Java Abstract Syntax Tree (`CompilationUnit`) into a formatted, syntactically correct stream of source code text. This subsystem bridges the gap between structured syntax nodes and flat text outputs by passing data through a multi-stage pipeline consisting of fragment generation, layout realignment, tokenization, and final printing.

```mermaid
graph TD
    A["CompilationUnit"] --> B["JavaSyntaxToJavaFragmentProcessor"]
    B --> C["List<Fragment>"]
    C --> D["LayoutFragmentProcessor"]
    D --> E["Structured Fragments"]
    E --> F["TokenizeJavaFragmentVisitor"]
    F --> G["Token Stream"]
    G --> H["PrintTokenVisitor"]
    H --> I["Printer"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
Sources: [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/JavaSyntaxToJavaFragmentProcessor.java:24-41]()

---

## 5.1 Java Syntax to Fragments

The first stage of the backend transforms the hierarchical Java syntax model into an ordered list of semantic fragments. This step resolves package imports, type references, and dispatches syntax tree nodes through specialized visitors (`CompilationUnitVisitor`, `ExpressionVisitor`, `TypeVisitor`, and `StatementVisitor`). 

The entry point for this phase is `JavaSyntaxToJavaFragmentProcessor`, which initializes an import search visitor and a compilation unit visitor to build the initial fragment collection [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/JavaSyntaxToJavaFragmentProcessor.java:26-40]().

For details on the visitor hierarchy, factory patterns, and import resolution, see [Java Syntax to Fragments](#5.1).

```mermaid
graph LR
    CU["CompilationUnit"] --> JSTFP["JavaSyntaxToJavaFragmentProcessor"]
    JSTFP --> SIV["SearchImportsVisitor"]
    JSTFP --> CIV["CompilationUnitVisitor"]
    SIV --> IF["ImportsFragment"]
    CIV --> FRAG["List<Fragment>"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
Sources: [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/JavaSyntaxToJavaFragmentProcessor.java:24-41]()

---

## 5.2 Layout and Line Number Realignment

Once fragments are generated, they lack final indentation, spacing, and precise line number mappings. The layout phase processes the raw fragment list to inject whitespace, compute indentation depths, and ensure line numbers align correctly with the original or estimated bytecode positions.

For details on spacing rules, alignment logic, and line number corrections, see [Layout and Line Number Realignment](#5.2).

---

## 5.3 Tokenizer and Token Writer

The final transformation step converts the layout-adjusted fragments into low-level tokens. The `TokenizeJavaFragmentVisitor` inspects each fragment and produces a stream of tokens representing keywords, identifiers, operators, and literals. Finally, `PrintTokenVisitor` consumes these tokens and writes them directly to the target `Printer` implementation.

For details on the token model, `TokenizeJavaFragmentVisitor`, and `PrintTokenVisitor`, see [Tokenizer and Token Writer](#5.3).

---

