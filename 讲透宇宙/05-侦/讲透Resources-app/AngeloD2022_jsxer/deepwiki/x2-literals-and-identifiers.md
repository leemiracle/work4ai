<!-- source: DeepWiki mcp.deepwiki.com · repo AngeloD2022/jsxer · extra page Literals and Identifiers · fetched 2026-11-16 -->

# Literals and Identifiers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/jsxer/nodes/ArrayExpression.h](src/jsxer/nodes/ArrayExpression.h)
- [src/jsxer/nodes/AssignmentExpression.h](src/jsxer/nodes/AssignmentExpression.h)
- [src/jsxer/nodes/BinaryExpression.h](src/jsxer/nodes/BinaryExpression.h)
- [src/jsxer/nodes/CallExpression.h](src/jsxer/nodes/CallExpression.h)
- [src/jsxer/nodes/ConstantLiteral.h](src/jsxer/nodes/ConstantLiteral.h)
- [src/jsxer/nodes/DoWhileStatement.h](src/jsxer/nodes/DoWhileStatement.h)
- [src/jsxer/nodes/ExpressionStatement.h](src/jsxer/nodes/ExpressionStatement.h)
- [src/jsxer/nodes/Identifier.h](src/jsxer/nodes/Identifier.h)
- [src/jsxer/nodes/LocalIdentifier.h](src/jsxer/nodes/LocalIdentifier.h)
- [src/jsxer/nodes/ObjectExpression.cpp](src/jsxer/nodes/ObjectExpression.cpp)
- [src/jsxer/nodes/RegExpLiteral.cpp](src/jsxer/nodes/RegExpLiteral.cpp)
- [src/jsxer/nodes/ThisExpression.h](src/jsxer/nodes/ThisExpression.h)

</details>



This section covers the leaf expression nodes within `jsxer::nodes` that represent literal values, collections, identifiers, and context references (`this`). These nodes form the atomic building blocks and data structures of the Abstract Syntax Tree (AST) generated during JSXBIN decompilation.

---

## 1. Constant and Regular Expression Literals

Literal values in the JSXBIN AST are captured by `ConstantLiteral` and `RegExpLiteral`. 

`ConstantLiteral` encapsulates primitive constant values parsed from the binary stream. Its interface defines standard AST contract methods (`type()`, `parse()`, and `to_string()`).

```cpp
namespace jsxer::nodes {
    class ConstantLiteral : public AstNode {
    // ...
    private:
        string value;
    };
}
```
[src/jsxer/nodes/ConstantLiteral.h:7-21]()

`RegExpLiteral` handles regular expression literal expressions. During execution of its `parse()` routine, it reads two consecutive string tokens from the binary reader representing the pattern and flags, which are later formatted back into standard JavaScript slash notation (`/<regex>/<flags>`).

```cpp
void RegExpLiteral::parse() {
    regex = utils::to_string(reader.getString());
    flags = utils::to_string(reader.getString());
}

string RegExpLiteral::to_string() {
    return '/' + regex + '/' + flags;
}
```
[src/jsxer/nodes/RegExpLiteral.cpp:6-13]()

### Diagram: Literal Processing Pipeline
```mermaid
graph TD
    "JSXBINStream" -->|"reader.getString()"| "RegExpLiteral"
    "RegExpLiteral" -->|"parse()"| "ExtractRegexAndFlags"
    "ExtractRegexAndFlags" -->|"to_string()"| "FormattedSlashNotation"
    "ConstantLiteral" -->|"parse()"| "ValueAssignment"
    
    classDef default stroke:#000,fill:#fff;
```
Sources: [src/jsxer/nodes/ConstantLiteral.h:1-22](), [src/jsxer/nodes/RegExpLiteral.cpp:1-14]()

---

## 2. Collection Expressions

Collections of items—namely arrays and object literals—are represented by `ArrayExpression` and `ObjectExpression`.

### Array Expressions
`ArrayExpression` contains an `OpListExpression` argument list representing the items contained within the brackets `[]`.
```cpp
namespace jsxer::nodes {
    class ArrayExpression : public AstNode {
    // ...
    private:
        OpListExpression argumentList;
    };
}
```
[src/jsxer/nodes/ArrayExpression.h:8-23]()

### Object Expressions
`ObjectExpression` processes key-value property maps. It decodes an object identifier via `decoders::d_sid`, retrieves the child count length using `decoders::d_length`, and iterates over key-node pairs.

```cpp
void ObjectExpression::parse() {
    objectId = decoders::d_sid(reader);
    size_t child_count = decoders::d_length(reader);

    for (int i = 0; i < child_count; ++i) {
        string id = decoders::d_sid(reader);
        AstOpNode node = decoders::d_node(reader);
        properties[id] = node;
    }
}
```
[src/jsxer/nodes/ObjectExpression.cpp:6-16]()

During code generation (`to_string()`), object keys are validated using `decoders::valid_id`. If an identifier contains invalid characters, it is wrapped as a string literal via `utils::to_string_literal`.

```cpp
string ObjectExpression::to_string() {
    string result = "{";
    if (!properties.empty()) {
        int i = 0;
        for (std::pair<string, AstOpNode> entry: properties) {
            if (!decoders::valid_id(entry.first)) {
                result += utils::to_string_literal(entry.first);
            } else {
                result += entry.first;
            }
            result += ": " + entry.second->to_string();
            if ((i + 1) < properties.size())
                result += ", ";
            i++;
        }
    }
    return result + '}';
}
```
[src/jsxer/nodes/ObjectExpression.cpp:18-40]()

### Diagram: Object Expression Code Entity Mapping
```mermaid
graph TD
    "ObjectExpressionParsing" -->|"decoders::d_sid(reader)"| "ObjectIdAndKey"
    "ObjectExpressionParsing" -->|"decoders::d_length(reader)"| "ChildCount"
    "ObjectExpressionParsing" -->|"decoders::d_node(reader)"| "AstOpNodeValue"
    "ObjectExpressionToString" -->|"decoders::valid_id(entry.first)"| "KeyValidation"
    "KeyValidation" -->|"Invalid"| "utils::to_string_literal(entry.first)"
    "KeyValidation" -->|"Valid"| "DirectKeyAssignment"

    classDef default stroke:#000,fill:#fff;
```
Sources: [src/jsxer/nodes/ArrayExpression.h:1-24](), [src/jsxer/nodes/ObjectExpression.cpp:1-41]()

---

## 3. Identifiers and This Expressions

Variable references, property names, and context pointers are handled by `Identifier`, `LocalIdentifier`, and `ThisExpression`.

### Identifiers
* **`Identifier`**: Represents global or named identifiers. It stores an internal string `id` and an `unknown` flag.
```cpp
namespace jsxer::nodes {
    class Identifier : public AstNode {
    // ...
    private:
        string id;
        bool unknown = false;
    };
}
```
[src/jsxer/nodes/Identifier.h:6-23]()

* **`LocalIdentifier`**: Represents local variables or scope-bound identifiers, referencing variable slots via `decoders::Reference`.
```cpp
namespace jsxer::nodes {
    class LocalIdentifier : public AstNode {
    // ...
    private:
        decoders::Reference reference;
        int _type = 0;
    };
}
```
[src/jsxer/nodes/LocalIdentifier.h:6-23]()

### This Expressions
`ThisExpression` encapsulates the JavaScript `this` keyword reference within member lookups or method bodies, backed by a `decoders::Reference`.
```cpp
namespace jsxer::nodes {
    class ThisExpression : public AstNode {
    // ...
    private:
        decoders::Reference reference;
    };
}
```
[src/jsxer/nodes/ThisExpression.h:6-22]()

### Diagram: Identifier and Context Entity Map
```mermaid
graph TD
    "AstNode" -->|"Inherits"| "Identifier"
    "AstNode" -->|"Inherits"| "LocalIdentifier"
    "AstNode" -->|"Inherits"| "ThisExpression"
    "Identifier" -->|"Stores"| "string_id"
    "LocalIdentifier" -->|"Stores"| "decoders::Reference"
    "ThisExpression" -->|"Stores"| "decoders::Reference"

    classDef default stroke:#000,fill:#fff;
```
Sources: [src/jsxer/nodes/Identifier.h:1-23](), [src/jsxer/nodes/LocalIdentifier.h:1-23](), [src/jsxer/nodes/ThisExpression.h:1-22]()

---

