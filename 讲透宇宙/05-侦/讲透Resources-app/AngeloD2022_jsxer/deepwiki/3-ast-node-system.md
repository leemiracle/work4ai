<!-- source: DeepWiki mcp.deepwiki.com · repo AngeloD2022/jsxer · page 3 AST Node System · fetched 2026-11-16 -->

# AST Node System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/jsxer/nodes/AstNode.h](src/jsxer/nodes/AstNode.h)
- [src/jsxer/nodes/ForInStatement.cpp](src/jsxer/nodes/ForInStatement.cpp)
- [src/jsxer/nodes/Program.h](src/jsxer/nodes/Program.h)
- [src/jsxer/nodes/node-types.h](src/jsxer/nodes/node-types.h)
- [src/jsxer/nodes/nodes.h](src/jsxer/nodes/nodes.h)

</details>



## Purpose and Scope
The AST Node System located in `src/jsxer/nodes` provides the hierarchical representation of JavaScript code decoded from JSXBIN binary streams. It defines the abstract base contract for all syntax tree nodes, a character-based type registry, factory resolution logic, and the root program container. 

For detailed breakdowns of specific node categories, see the child pages:
- [Declarations and Statement Nodes](#3.1)
- [Expression Nodes](#3.2)

Sources: [src/jsxer/nodes/AstNode.h:1-24](), [src/jsxer/nodes/node-types.h:1-62]()

---

## The `AstNode` Base Contract and Interface
Every node in the abstract syntax tree inherits from the virtual base class `AstNode`. Defined in `src/jsxer/nodes/AstNode.h`, the base class mandates three core pure virtual methods that govern node type inspection, parsing, and code generation:

- `virtual NodeType type() = 0`: Returns the unique `NodeType` identifier for the node [src/jsxer/nodes/AstNode.h:13-13]().
- `virtual void parse() = 0`: Reads node-specific payloads, child nodes, and attributes from the underlying binary `Reader` stream [src/jsxer/nodes/AstNode.h:17-17]().
- `virtual string to_string() = 0`: Serializes the node back into valid JavaScript source code representation [src/jsxer/nodes/AstNode.h:15-15]().

To manage memory safety and hierarchical node trees safely across the decompilation pipeline, nodes are wrapped in standard shared pointers via the `AstOpNode` type alias [src/jsxer/nodes/AstNode.h:23-23].

Title: AST Node Hierarchy and Base Interface
```mermaid
classDiagram
    class AstNode {
        <<abstract>>
        #Reader& reader
        +type() NodeType
        +parse() void
        +to_string() string
    }
    class Program {
        -AstOpNode body
        +type() NodeType
        +parse() void
        +to_string() string
    }
    class ForInStatement {
        -AstOpNode loopVariable
        -AstOpNode objExpression
        +parse() void
        +to_string() string
    }
    AstNode <|-- Program : inherits
    AstNode <|-- ForInStatement : inherits
```
Sources: [src/jsxer/nodes/AstNode.h:1-24](), [src/jsxer/nodes/Program.h:6-21]()

---

## NodeType Registry and Factory Dispatcher
The type system identifies distinct syntax elements through the `NodeType` enum (`src/jsxer/nodes/node-types.h`). Each node type maps directly to a specific binary tag byte (e.g., `NodeType::Program = '\x00'`, `NodeType::ArrayExpression = 'A'`) [src/jsxer/nodes/node-types.h:8-61]().

The `jsxer::nodes::get()` factory function (`src/jsxer/nodes/nodes.h`) inspects a given `NodeType` tag and instantiates the corresponding concrete subclass wrapped inside an `AstOpNode` [src/jsxer/nodes/nodes.h:50-150]().

Title: Factory Dispatch Flow to Concrete Node Classes
```mermaid
graph TD
    ReaderStream["Reader Stream"] --> ParseType["NodeType Tag"]
    ParseType --> NodeFactory["jsxer::nodes::get()"]
    NodeFactory -->|"NodeType::ArrayExpression"| ArrayExpr["ArrayExpression"]
    NodeFactory -->|"NodeType::ForInStatement"| ForInStmt["ForInStatement"]
    NodeFactory -->|"NodeType::FunctionDeclaration"| FnDecl["FunctionDeclaration"]
    NodeFactory -->|"NodeType::BinaryExpression"| BinExpr["BinaryExpression"]
    
    sub:CodeEntities["Code Entity Space"]
    class NodeFactory,ArrayExpr,ForInStmt,FnDecl,BinExpr internal;
```
Sources: [src/jsxer/nodes/node-types.h:8-61](), [src/jsxer/nodes/nodes.h:50-150]()

---

## The `Program` Root Node
The entry point for any decoded JSXBIN script is the `Program` class (`src/jsxer/nodes/Program.h`). It acts as the root container of the AST hierarchy, managing the top-level body statement list.

Title: Program Root Lifecycle and Decoding
```mermaid
sequenceDiagram
    participant Decompiler as jsxer::decompile
    participant ProgramNode as Program
    participant ReaderObj as Reader

    Decompiler->>ProgramNode: parse()
    ProgramNode->>ReaderObj: Read top-level body nodes
    Decompiler->>ProgramNode: to_string()
    ProgramNode-->>Decompiler: Generated JavaScript source string
```
Sources: [src/jsxer/nodes/Program.h:6-21]()

---

## Overview of Node Categories (Child Pages)
The concrete node types are organized into specialized sub-categories detailed in the respective child wiki pages:

1. **Declarations and Statement Nodes ([Declarations and Statement Nodes](#3.1))**: Handles flow control statements (`IfStatement`, `SwitchStatement`, `TryStatement`, `WhileStatement`, `ForStatement`), declarations (`FunctionDeclaration`), blocks (`StatementList`), and utility statements.
2. **Expression Nodes ([Expression Nodes](#3.2))**: Handles data manipulation, arithmetic, logic, and variable access, including binary/unary operators, call expressions, member indexing, and literal values.

Sources: [src/jsxer/nodes/nodes.h:1-151]()

---

