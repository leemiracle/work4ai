<!-- source: DeepWiki mcp.deepwiki.com · repo T14Raptor/go-fAST · page 4 Scope Resolution · fetched 2026-11-16 -->

# Scope Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resolver/hoister.go](resolver/hoister.go)
- [resolver/resolver.go](resolver/resolver.go)

</details>



## Purpose and Overview

The Scope Resolution system in go-fAST is responsible for analyzing variable and function declarations within JavaScript/ECMAScript code, establishing lexical scoping rules, and resolving identifier references to their proper declarations. It performs semantic analysis on the Abstract Syntax Tree (AST) created by the Parser system, ensuring that variable references are correctly linked to their declarations according to JavaScript scoping rules.

This system handles crucial JavaScript behaviors like variable hoisting, scope chain traversal, and binding resolution, which bridge the gap between syntactic analysis (parsing) and code generation.

For information about the AST system that provides the input to scope resolution, see [Abstract Syntax Tree (AST)](#2).

Sources: [resolver/resolver.go:1-278]()

## Architecture Overview

The Scope Resolution system consists of two main components:

1. **Resolver**: Implements scope creation, traversal, and identifier resolution
2. **Hoister**: Handles JavaScript's hoisting behavior for function and variable declarations

```mermaid
graph TD
    subgraph "Input"
        AST["AST from Parser"]
    end

    subgraph "Scope Resolution System"
        Resolver["Resolver\nTraverse AST and assign scope contexts"]
        Hoister["Hoister\nImplement variable hoisting"]
        ScopeChain["Scope Chain\nHierarchical scope representation"]
        
        Resolver --> Hoister
        Resolver <--> ScopeChain
    end

    subgraph "Output"
        ResolvedAST["AST with Scope Information"]
    end
    
    AST --> Resolver
    Resolver --> ResolvedAST
```

**Key Components Diagram**

```mermaid
classDiagram
    class Resolver {
        +NoopVisitor
        -current *Scope
        -identType IdentType
        -declKind DeclKind
        -nextCtxt ScopeContext
        +Resolve(p *Program) *Resolver
        +pushScope(kind ScopeKind)
        +popScope()
        +modify(id *Identifier, kind DeclKind)
        +lookupContext(sym string) (ScopeContext, *Scope)
    }
    
    class Scope {
        -parent *Scope
        -kind ScopeKind
        -ctx ScopeContext
        -declaredSymbols map[string]DeclKind
        +isDeclared(id string) (DeclKind, bool)
    }
    
    class Hoister {
        +NoopVisitor
        -resolver *Resolver
        -kind DeclKind
        -inBlock bool
        -inCatchBody bool
        -excludedFromCatch map[string]struct{}
        -catchParamDecls map[string]struct{}
        +NewHoister(resolver *Resolver) *Hoister
        +addIdent(id *Identifier)
    }
    
    class "IdentType (enum)" {
        IdentTypeRef
        IdentTypeBinding
    }
    
    class "DeclKind (enum)" {
        DeclKindVar
        DeclKindFunction
    }
    
    class "ScopeKind (enum)" {
        ScopeKindBlock
        ScopeKindFunction
    }
    
    Resolver "1" --> "1" Scope : current
    Resolver "1" --> "1" "IdentType (enum)" : identType
    Resolver "1" --> "1" "DeclKind (enum)" : declKind
    Scope "1" --> "0..1" Scope : parent
    Scope "1" --> "1" "ScopeKind (enum)" : kind
    Hoister "1" --> "1" Resolver : resolver
    Hoister "1" --> "1" "DeclKind (enum)" : kind
```

Sources: [resolver/resolver.go:9-48](), [resolver/resolver.go:49-58](), [resolver/hoister.go:12-26]()

## Key Concepts

### Scope Context

The resolution system assigns a unique numeric "context" to each scope. AST nodes are then tagged with this context value to indicate which scope they belong to. The context values start from a `TopLevelMark` (1) and increment for each new scope.

### Identifier Types and Declaration Kinds

The system distinguishes between different ways identifiers are used in code:

| Type/Kind | Enum Value | Description |
|-----------|------------|-------------|
| **IdentType** | | How an identifier is used |
| `IdentTypeRef` | 0 | An identifier being referenced (read) |
| `IdentTypeBinding` | 1 | An identifier being declared or bound |
| **DeclKind** | | The kind of declaration |
| `DeclKindVar` | 0 | Variable declaration |
| `DeclKindFunction` | 1 | Function declaration |
| **ScopeKind** | | The type of scope |
| `ScopeKindBlock` | 0 | Block-level scope |
| `ScopeKindFunction` | 1 | Function-level scope |

Sources: [resolver/resolver.go:9-28]()

## Resolver Implementation

The `Resolver` is an AST visitor that traverses the AST and performs scope resolution. It maintains a stack of `Scope` objects representing the current scope chain.

### Initialization and Entry Point

The resolver is created and started via the `Resolve` function, which initializes the resolver and begins traversing the AST from the Program node:

```mermaid
sequenceDiagram
    participant Client
    participant ResolveFunc as "Resolve()"
    participant ResolverInst as "Resolver instance"
    participant Program as "AST Program"
    
    Client->>ResolveFunc: Resolve(program)
    ResolveFunc->>ResolverInst: Create with TopLevelMark
    ResolveFunc->>Program: VisitWith(resolver)
    Program->>ResolverInst: VisitProgram(program)
    ResolverInst->>ResolverInst: pushScope(ScopeKindBlock)
    ResolverInst->>Program: VisitChildrenWith(resolver)
    Note over ResolverInst,Program: Process all program statements
    ResolverInst->>ResolverInst: popScope()
    ResolveFunc->>Client: Return resolver
```

Sources: [resolver/resolver.go:65-74](), [resolver/resolver.go:217-221]()

### Scope Management

The resolver maintains a stack of scopes as it traverses the AST. It pushes a new scope when entering blocks and functions, and pops the scope when exiting them.

Key methods:
- `pushScope(kind ScopeKind)`: Creates a new scope and makes it the current scope
- `popScope()`: Restores the parent scope as the current scope
- `modify(id *Identifier, kind DeclKind)`: Records a declaration in the current scope
- `lookupContext(sym string)`: Searches the scope chain for a declaration

Sources: [resolver/resolver.go:76-111]()

### Node Visitors

The resolver implements visitor methods for various AST nodes, including:

1. **Program**: Creates the top-level scope
2. **Block Statement**: Creates a new block scope
3. **Function Declaration/Literal**: Creates a function scope and processes parameters as bindings
4. **Variable Declaration**: Processes variable declarations as bindings
5. **Identifier**: Resolves references or records declarations

Each visitor method handles the specific scoping requirements of its node type:

```mermaid
flowchart TD
    subgraph "AST Traversal"
        Program["VisitProgram()\nCreate top-level scope"]
        Block["VisitBlockStatement()\nCreate block scope"]
        Function["VisitFunctionLiteral()\nCreate function scope\nProcess parameters"]
        Arrow["VisitArrowFunctionLiteral()\nCreate function scope\nProcess parameters"]
        VarDecl["VisitVariableDeclaration()\nProcess declarations as bindings"]
        Ident["VisitIdentifier()\nResolve references or record declarations"]
        
        Program --> Statements
        Statements["VisitStatements()\nApply hoisting first"]
        Statements --> Block
        Statements --> Function
        Statements --> Arrow
        Statements --> VarDecl
        Block --> Statements
        Function --> Statements
        Arrow --> Statements
        VarDecl --> Ident
    end
```

Sources: [resolver/resolver.go:113-277]()

## Variable Hoisting

JavaScript has a behavior called "hoisting" where variable and function declarations are conceptually moved to the top of their containing scope. The `Hoister` class implements this behavior by processing declarations before other statements.

### Hoisting Process

1. When visiting a block of statements, the hoister first processes all variable and function declarations
2. Function declarations are hoisted completely (both declaration and definition)
3. Variable declarations are hoisted, but initializations are left in place
4. Special rules apply for catch clauses and block-scoped declarations (`let`/`const`)

```mermaid
sequenceDiagram
    participant Resolver as "Resolver"
    participant Statements as "Statements"
    participant Hoister as "Hoister"
    participant Declarations as "Declarations"
    participant OtherNodes as "Other Nodes"
    
    Resolver->>Statements: VisitStatements()
    Statements->>Hoister: Create NewHoister(resolver)
    Statements->>Hoister: VisitWith(hoister)
    
    Hoister->>Declarations: Extract variable and function declarations
    Hoister->>Declarations: Process declarations first (hoisting)
    Note over Hoister,Declarations: Variable declarations become bindings
    
    Hoister->>OtherNodes: Process remaining nodes
    
    Statements->>Resolver: VisitChildrenWith(resolver)
    Note over Statements,Resolver: Normal traversal after hoisting
```

### Special Cases in Hoisting

The hoister handles special cases including:

1. **Catch Clause Parameters**: Parameters in catch clauses have special scoping rules
2. **Block-Scoped Declarations**: `let` and `const` declarations aren't hoisted like `var`
3. **Function Declarations in Blocks**: Different behavior based on strict mode

Sources: [resolver/hoister.go:1-168]()

## Resolution Process in Action

When resolving an identifier, the system follows these steps:

1. Determine if the identifier is a binding (declaration) or reference
2. For bindings, record the declaration in the current scope
3. For references, search the scope chain for a matching declaration
4. If a declaration is found, mark the identifier with the scope context of the declaration
5. If no declaration is found (in strict mode), this would be an error

```mermaid
flowchart TD
    Start["Encounter Identifier"]
    IsBinding{"Is binding?"}
    ModifyScope["modify(id, declKind)\nRecord in current scope"]
    LookupContext["lookupContext(name)\nSearch scope chain"]
    Found{"Declaration found?"}
    MarkContext["Mark identifier with\nfound scope context"]
    
    Start --> IsBinding
    IsBinding -->|"Yes"| ModifyScope
    IsBinding -->|"No"| LookupContext
    LookupContext --> Found
    Found -->|"Yes"| MarkContext
    Found -->|"No"| ModifyScope
```

Sources: [resolver/resolver.go:251-277]()

## Integration with Overall System

The Scope Resolution system sits between the Parser and Code Generator in the processing pipeline:

```mermaid
flowchart LR
    Source["Source Code"] --> Parser["Parser System"]
    Parser --> AST["Raw AST"]
    AST --> Resolver["Scope Resolver"]
    Resolver --> ResolvedAST["AST with Scope Information"]
    ResolvedAST --> Generator["Code Generator"]
    Generator --> Output["Generated Code"]
```

The Scope Resolution system takes the raw AST from the Parser and enhances it with scope information, which is then used by the Code Generator to ensure correct variable access and binding.

Sources: [resolver/resolver.go:65-74]()

---

