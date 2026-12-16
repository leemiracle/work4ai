<!-- source: DeepWiki mcp.deepwiki.com · repo T14Raptor/go-fAST · page 5 Code Generation · fetched 2026-11-16 -->

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generator/generator.go](generator/generator.go)
- [parser/error.go](parser/error.go)

</details>



This document details the code generation system within go-fAST, which is responsible for converting an Abstract Syntax Tree (AST) back into JavaScript source code. The code generator takes a fully constructed AST (potentially after scope resolution has been performed) and produces readable JavaScript code that preserves the semantics of the original AST.

For information about constructing an AST from source code, see [Parser System](#3). For details on scope resolution, see [Scope Resolution](#4).

## System Overview

The code generation system is implemented using the visitor pattern, similar to the approach used in AST traversal. A dedicated visitor implementation visits each node in the AST and generates the corresponding JavaScript code.

```mermaid
flowchart TD
    subgraph "Input"
        ast["AST"]
    end

    subgraph "Code Generation"
        gen["Generate()"]
        visitor["GenVisitor"]
        gen -->|"creates"| visitor
        visitor -->|"visits"| ast
        visitor -->|"generates"| code
    end

    subgraph "Output"
        code["JavaScript Code"]
    end
```

Sources: [generator/generator.go:12-17]()

## Core Components

The code generation system consists of two primary components:

1. **Generate Function**: The entry point for code generation that initializes the visitor and starts the traversal.
2. **GenVisitor**: A visitor implementation that handles each AST node type and generates the appropriate JavaScript code.

```mermaid
classDiagram
    class Generate {
        <<function>>
        +Generate(node VisitableNode) string
    }

    class GenVisitor {
        -out strings.Builder
        -indent int
        -p VisitableNode
        -s VisitableNode
        +gen(node VisitableNode)
        +line()
        +lineAndPad()
        +VisitXXX(n *ast.XXX)
    }

    Generate --> GenVisitor: creates
```

Sources: [generator/generator.go:12-28]()

## Code Generation Process

### Initialization and Entry Point

The code generation process begins with a call to the `Generate` function, which:

1. Creates a new `GenVisitor` instance
2. Sets up the visitor for traversal
3. Starts traversing the AST from the provided node
4. Returns the generated code as a string

Sources: [generator/generator.go:12-17]()

### AST Traversal

The `GenVisitor` traverses the AST using the visitor pattern. For each node, it:

1. Keeps track of the parent node (for precedence handling)
2. Visits the node to generate its code
3. Processes child nodes recursively

The traversal mechanism maintains a reference to both the current node and its parent, which is crucial for determining when to add parentheses for correct operator precedence.

```mermaid
flowchart TD
    gen["gen()"] --> visit["node.VisitWith()"]
    visit --> methods["Node-specific VisitXXX methods"]
    methods --> handleNode["Handle current node"]
    methods --> recursive["Recursively call gen() for child nodes"]
    recursive --> gen
```

Sources: [generator/generator.go:30-36]()

### Node-Specific Code Generation

The `GenVisitor` implements a method for each AST node type to generate the appropriate JavaScript code. These methods follow a naming pattern of `VisitXXX` where `XXX` is the node type (e.g., `VisitBinaryExpression`, `VisitIfStatement`).

Each method knows how to generate code for its specific node type, including:
- Handling operator precedence
- Adding required punctuation and keywords
- Proper formatting with indentation
- Recursively generating code for child nodes

Sources: [generator/generator.go:49-739]()

## Code Formatting

The generator implements several formatting features to produce readable JavaScript code:

### Indentation

The code generator maintains an indentation level that increases for nested blocks (such as function bodies, if statements, and loops). The `lineAndPad` method adds a newline and the appropriate number of spaces based on the current indentation level.

Sources: [generator/generator.go:42-47](), [generator/generator.go:146-156]()

### Operator Precedence

The generator carefully handles operator precedence by adding parentheses when needed. For example, when a binary expression is nested inside another binary expression with higher precedence, the generator adds parentheses to ensure correct evaluation order.

```mermaid
flowchart TD
    binary["VisitBinaryExpression()"] --> checkParent["Check parent node precedence"]
    checkParent -->|"Lower precedence needed"| addParens["Add parentheses"]
    checkParent -->|"No conflict"| skipParens["Skip parentheses"]
    addParens --> genLeft["Generate left expression"]
    skipParens --> genLeft
    genLeft --> genOperator["Generate operator"]
    genOperator --> genRight["Generate right expression"]
```

Sources: [generator/generator.go:131-143]()

### Comments

The generator preserves comments from the original code, appending them to the appropriate statements.

Sources: [generator/generator.go:296-298](), [generator/generator.go:681-683]()

## Node Type Handling Examples

The following table shows examples of how different node types are handled during code generation:

| Node Type | Description | Generator Function |
|-----------|-------------|-------------------|
| Program | The root node representing a JavaScript program | VisitProgram |
| BinaryExpression | Expressions with binary operators (+, -, *, etc.) | VisitBinaryExpression |
| IfStatement | If-else conditional statements | VisitIfStatement |
| BlockStatement | Code blocks enclosed in { } | VisitBlockStatement |
| FunctionLiteral | Function declarations and expressions | VisitFunctionLiteral |
| VariableDeclaration | Variable declarations (var, let, const) | VisitVariableDeclaration |
| ForStatement | For loops | VisitForStatement |
| CallExpression | Function calls | VisitCallExpression |
| ObjectLiteral | Object literals | VisitObjectLiteral |
| ArrayLiteral | Array literals | VisitArrayLiteral |

Sources: [generator/generator.go:49-739]()

## Comprehensive Node Coverage

The generator includes support for all JavaScript language constructs, including modern features:

```mermaid
graph TD
    subgraph "Program Structure"
        program["Program"]
        block["BlockStatement"]
    end

    subgraph "Declarations"
        variable["VariableDeclaration"]
        function["FunctionDeclaration"]
        class["ClassLiteral"]
    end

    subgraph "Expressions"
        binary["BinaryExpression"]
        unary["UnaryExpression"]
        call["CallExpression"]
        object["ObjectLiteral"]
        array["ArrayLiteral"]
        arrow["ArrowFunctionLiteral"]
        template["TemplateLiteral"]
    end

    subgraph "Statements"
        if["IfStatement"]
        for["ForStatement"]
        while["WhileStatement"]
        switch["SwitchStatement"]
        try["TryStatement"]
        return["ReturnStatement"]
    end

    subgraph "Patterns"
        object_pat["ObjectPattern"]
        array_pat["ArrayPattern"]
        spread["SpreadElement"]
    end
```

Sources: [generator/generator.go:49-739]()

## Control Flow Generation Examples

Code generation for control flow statements requires special handling to maintain correct indentation and block structure:

### If Statement Generation

The `VisitIfStatement` method generates code for if statements, including handling of the else clause and proper indentation for nested statements.

Sources: [generator/generator.go:397-425]()

### Loop Statement Generation

Several methods handle different types of loops:
- `VisitForStatement`: Regular for loops
- `VisitForInStatement`: For-in loops
- `VisitForOfStatement`: For-of loops
- `VisitWhileStatement`: While loops
- `VisitDoWhileStatement`: Do-while loops

Sources: [generator/generator.go:300-350](), [generator/generator.go:637-642](), [generator/generator.go:262-262]()

## Integration with the Overall Pipeline

The code generation system is the final stage in the go-fAST processing pipeline:

```mermaid
flowchart LR
    source["JavaScript Source"] --> parser["Parser"]
    parser --> ast["AST"]
    ast --> resolver["Scope Resolver"]
    resolver --> resolved_ast["Resolved AST"]
    resolved_ast --> generator["Code Generator"]
    generator --> output["Generated JavaScript"]
```

Code generation can be used for various purposes:
1. **Source code transformation**: Modify the AST and then generate code to implement transformations
2. **Code formatting**: Generate formatted code from an unmodified AST
3. **Transpilation**: Generate equivalent code in a different dialect or with polyfills for newer features

Sources: [generator/generator.go:12-17]()

## Implementation Details

### String Building

The generator uses a `strings.Builder` to efficiently construct the output code.

Sources: [generator/generator.go:22]()

### Precedence Handling

The generator carefully tracks parent nodes and applies parentheses when needed to preserve operator precedence.

Sources: [generator/generator.go:131-143](), [generator/generator.go:595-607]()

### Node Context Awareness

Many generator methods check the parent node type to determine how to format the current node. This context awareness is crucial for generating syntactically correct JavaScript.

Sources: [generator/generator.go:72-84](), [generator/generator.go:185-193](), [generator/generator.go:233-237]()

## Conclusion

The code generation system in go-fAST provides a robust way to convert ASTs back into JavaScript code. By using the visitor pattern, it achieves a clean separation of concerns where each node type knows how to generate its own code. The system handles formatting, precedence, and modern JavaScript features, making it suitable for a wide range of applications from code transformation to formatting.