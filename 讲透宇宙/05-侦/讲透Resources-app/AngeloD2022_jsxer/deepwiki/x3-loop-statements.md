<!-- source: DeepWiki mcp.deepwiki.com · repo AngeloD2022/jsxer · extra page Loop Statements · fetched 2026-11-16 -->

# Loop Statements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/jsxer/nodes/AssignmentExpression.cpp](src/jsxer/nodes/AssignmentExpression.cpp)
- [src/jsxer/nodes/ConstAssignment.h](src/jsxer/nodes/ConstAssignment.h)
- [src/jsxer/nodes/ForInStatement.h](src/jsxer/nodes/ForInStatement.h)
- [src/jsxer/nodes/ForStatement.cpp](src/jsxer/nodes/ForStatement.cpp)
- [src/jsxer/nodes/ForStatement.h](src/jsxer/nodes/ForStatement.h)
- [src/jsxer/nodes/ListExpression.h](src/jsxer/nodes/ListExpression.h)
- [src/jsxer/nodes/LocalAssignmentExpression.cpp](src/jsxer/nodes/LocalAssignmentExpression.cpp)
- [src/jsxer/nodes/SimpleForStatement.cpp](src/jsxer/nodes/SimpleForStatement.cpp)
- [src/jsxer/nodes/SimpleForStatement.h](src/jsxer/nodes/SimpleForStatement.h)

</details>



## Purpose and Scope

This page documents the implementation of loop statements within the `jsxer` AST node system (`src/jsxer/nodes/`). Specifically, it covers the decoding of loop headers, body constraints, and code reconstruction for standard C-style loops (`ForStatement`), optimized numeric iterator loops (`SimpleForStatement`), and property enumeration loops (`ForInStatement`).

---

## Standard For-Loop (`ForStatement`)

The `ForStatement` class handles traditional C-style `for` loops consisting of an initialization clause, a test expression, an update expression, and a statement body.

During parsing (`src/jsxer/nodes/ForStatement.cpp:5-15`), the reader extracts line and block information using `decoders::d_line_info`, followed by three distinct AST nodes representing the loop header components via `decoders::d_node`:
1. `initial`: The initialization expression or variable declaration list.
2. `test`: The loop continuation condition.
3. `update`: The increment/decrement expression executed at the end of each iteration.

If the `initial` component resolves to a `ListExpression`, `ForStatement` flags it explicitly by invoking `set_for_loop(true)` to modify how variable lists format themselves within a loop header context [src/jsxer/nodes/ForStatement.cpp:9-11].

```mermaid
graph TD
  subgraph "Code Entity Space"
    FS["ForStatement::parse()"] --> LI["decoders::d_line_info()"]
    FS --> INI["decoders::d_node() initial"]
    FS --> TST["decoders::d_node() test"]
    FS --> UPD["decoders::d_node() update"]
    INI --> LE["ListExpression::set_for_loop(true)"]
  end

  subgraph "Natural Language Space"
    FS_DESC["Standard C-Style For Loop Parsing"]
  end

  FS_DESC -.-> FS
  
  classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: `src/jsxer/nodes/ForStatement.cpp:1-26`, `src/jsxer/nodes/ForStatement.h:1-25`, `src/jsxer/nodes/ListExpression.h:1-30`

---

## Simple Numeric For-Loop (`SimpleForStatement`)

ExtendScript binaries often encode optimized numeric loops compactly. The `SimpleForStatement` node decodes these specialized constructs [src/jsxer/nodes/SimpleForStatement.cpp:4-12]:

* `bodyInfo`: Decoded via `decoders::d_line_info` [src/jsxer/nodes/SimpleForStatement.cpp:5].
* `loopVar`: Decoded via `decoders::d_node` [src/jsxer/nodes/SimpleForStatement.cpp:6].
* `iteratorInitial`: A numeric string decoded via `decoders::d_number` [src/jsxer/nodes/SimpleForStatement.cpp:7].
* `upperBound`: An AST node representing the limit expression decoded via `decoders::d_node` [src/jsxer/nodes/SimpleForStatement.cpp:8].
* `stepSize`: A numeric string decoded via `decoders::d_number` [src/jsxer/nodes/SimpleForStatement.cpp:9].
* `length`: A block or token length decoded via `decoders::d_length` [src/jsxer/nodes/SimpleForStatement.cpp:10].
* `comparisonOperator`: A string ID decoded via `decoders::d_sid` [src/jsxer/nodes/SimpleForStatement.cpp:11].

The `to_string()` method synthesizes these components into standard JavaScript syntax [src/jsxer/nodes/SimpleForStatement.cpp:14-26]:
```javascript
for (var <loopVar> = <iteratorInitial>; <loopVar> <comparisonOperator> <upperBound>; <loopVar> += <stepSize>) {
  <bodyInfo.create_body()>
}
```

```mermaid
graph TD
  subgraph "Code Entity Space"
    SFS["SimpleForStatement::parse()"] --> BI["decoders::d_line_info()"]
    SFS --> LV["decoders::d_node() loopVar"]
    SFS --> II["decoders::d_number() iteratorInitial"]
    SFS --> UB["decoders::d_node() upperBound"]
    SFS --> SS["decoders::d_number() stepSize"]
    SFS --> LEN["decoders::d_length() length"]
    SFS --> CO["decoders::d_sid() comparisonOperator"]
  end

  subgraph "Natural Language Space"
    SFS_DESC["Optimized Numeric For Loop Decoding"]
  end

  SFS_DESC -.-> SFS

  classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: `src/jsxer/nodes/SimpleForStatement.cpp:1-27`, `src/jsxer/nodes/SimpleForStatement.h:1-28`

---

## Property Enumeration Loop (`ForInStatement`)

The `ForInStatement` class manages `for...in` (and potentially `for each...in`) iteration structures. 

As defined in `src/jsxer/nodes/ForInStatement.h`, the internal state tracks line information via `decoders::LineInfo bodyInfo`, the enumeration target via `AstOpNode loopVariable` and `AstOpNode objExpression`, length metrics, symbol identifiers (`id`), and a boolean flag `forEach` indicating collection-iteration modes [src/jsxer/nodes/ForInStatement.h:20-25].

Sources: `src/jsxer/nodes/ForInStatement.h:1-27`

---

## Loop Node Architecture Mapping

The following diagram bridges the abstract taxonomy of loop constructs to their corresponding concrete C++ classes and decoder functions within the codebase.

```mermaid
graph TD
  subgraph "Natural Language Space"
    NL_STD["Standard For Loop"]
    NL_SIMP["Optimized Numeric Loop"]
    NL_IN["For-In / For-Each Loop"]
  end

  subgraph "Code Entity Space"
    AN["jsxer::nodes::AstNode"] --> FS["jsxer::nodes::ForStatement"]
    AN --> SFS["jsxer::nodes::SimpleForStatement"]
    AN --> FIS["jsxer::nodes::ForInStatement"]
    
    FS --> DEC["jsxer::decoders"]
    SFS --> DEC
    FIS --> DEC
  end

  NL_STD -.-> FS
  NL_SIMP -.-> SFS
  NL_IN -.-> FIS

  classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: `src/jsxer/nodes/ForStatement.h:1-25`, `src/jsxer/nodes/SimpleForStatement.h:1-28`, `src/jsxer/nodes/ForInStatement.h:1-27`, `src/jsxer/decoders.h`

---

