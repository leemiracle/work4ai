<!-- source: DeepWiki mcp.deepwiki.com · repo bliutech/mbased · page 4 Encoding and Metrics Utilities · fetched 2026-11-16 -->

# Encoding and Metrics Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_coding.py](tests/test_coding.py)
- [utils/coding.py](utils/coding.py)
- [utils/metrics.py](utils/metrics.py)

</details>



The `utils/` directory provides essential utility components that bridge raw binary analysis data from Binary Ninja (such as Medium-Level Intermediate Language [MLIL] conditional statements) with the solver's expression parser, alongside mechanisms for quantifying boolean expression complexity. 

The encoding and decoding utilities convert complex, multi-variable MLIL conditional strings into clean boolean expressions using unique uppercase identifiers, allowing the simplification engine to process them cleanly before translating them back [utils/coding.py:7-202](). Meanwhile, the metrics utilities traverse abstract syntax tree (AST) nodes to count operators and variables, providing a concrete metric for measuring the effectiveness of obfuscation and simplification passes [utils/metrics.py:1-54]().

For deep technical details on expression translation and round-trip mapping, see [Dictionary Encoder/Decoder](#4.1). For details on AST complexity analysis using the visitor pattern, see [AST Metrics](#4.2).

```mermaid
graph TD
    MLILString[""MLIL If-String""] -->|Encodes via| DictEncoder[""DictionaryEncoder (utils/coding.py:81)""]
    DictEncoder -->|Uses| NameGen[""NameGenerator (utils/coding.py:7)""]
    DictEncoder -->|Produces| CleanExpr[""Clean Boolean AST String""]
    CleanExpr -->|Decodes via| DictDecoder[""DictionaryDecoder (utils/coding.py:146)""]
    DictDecoder -->|Restores| MLILString
```
*Sources: [utils/coding.py:7-146]()*

```mermaid
graph TD
    ASTNode[""Expression AST""] -->|Visited by| OpCount[""OpCounter (utils/metrics.py:7)""]
    ASTNode -->|Visited by| VarCount[""VarCounter (utils/metrics.py:43)""]
    OpCount -->|Counts| Ops[""OrExpr, AndExpr, XorExpr, NotTerm""]
    VarCount -->|Counts| Vars[""VarVar""]
```
*Sources: [utils/metrics.py:1-54]()*

Sources: [utils/coding.py:7-202](), [utils/metrics.py:1-54](), [tests/test_coding.py:1-79]()

---

