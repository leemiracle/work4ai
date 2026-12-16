<!-- source: DeepWiki mcp.deepwiki.com · repo exaloop/codon · page 5 Compiler Middle-end · fetched 2026-11-17 -->

# Compiler Middle-end

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/parser/cache.cpp](codon/parser/cache.cpp)
- [codon/parser/cache.h](codon/parser/cache.h)
- [codon/parser/visitors/translate/translate.cpp](codon/parser/visitors/translate/translate.cpp)
- [codon/parser/visitors/typecheck/access.cpp](codon/parser/visitors/typecheck/access.cpp)
- [codon/parser/visitors/typecheck/call.cpp](codon/parser/visitors/typecheck/call.cpp)
- [codon/parser/visitors/typecheck/function.cpp](codon/parser/visitors/typecheck/function.cpp)
- [codon/parser/visitors/typecheck/infer.cpp](codon/parser/visitors/typecheck/infer.cpp)
- [codon/parser/visitors/typecheck/typecheck.cpp](codon/parser/visitors/typecheck/typecheck.cpp)
- [codon/parser/visitors/typecheck/typecheck.h](codon/parser/visitors/typecheck/typecheck.h)
- [stdlib/internal/core.codon](stdlib/internal/core.codon)
- [stdlib/internal/internal.codon](stdlib/internal/internal.codon)

</details>



The Compiler Middle-end in the Codon compiler transforms the Abstract Syntax Tree (AST) produced by the [Compiler Frontend](#3) into Codon's Intermediate Representation (IR). This IR serves as a bridge between the high-level AST and the lower-level LLVM IR required by the [Compiler Backend](#5). The middle-end is responsible for AST-to-IR translation and applying transformation passes to optimize the IR before code generation.

## Middle-end Architecture

The middle-end consists of two main components: the translation mechanism and the IR transformation passes.

```mermaid
flowchart TD
    subgraph "AST from Frontend"
        ast[AST with Type Information]
    end

    subgraph "Middle-end Components"
        translate[TranslateVisitor]
        cir[Codon IR]
        passes[IR Transformation Passes]
    end

    subgraph "Cache System"
        cache[Compilation Cache]
    end

    subgraph "Output to Backend"
        llvm[LLVM Visitor]
    end

    ast --> translate
    translate --> cir
    cir --> passes
    passes --> cir
    cache <--> translate
    cache <--> passes
    cir --> llvm

    classDef component font-weight:bold;
    class translate,cir,passes component;
```

Sources: [codon/parser/visitors/translate/translate.cpp:22-27](), [codon/parser/visitors/translate/translate.cpp:70-146](), [codon/parser/visitors/translate/translate.cpp:329-336]()

## Translation Process

The translation from AST to IR is handled by the `TranslateVisitor` class, which implements the visitor pattern to traverse the AST and generate corresponding IR nodes.

```mermaid
flowchart LR
    subgraph "AST" 
        expr["AST Expression Nodes"]
        stmt["AST Statement Nodes"]
    end

    subgraph "TranslateVisitor"
        transform_expr["transform(ExprPtr)"]
        transform_stmt["transform(StmtPtr)"]
        visit_methods["Visit Methods"]
    end

    subgraph "IR"
        values["IR Values
        - VarValue
        - IntConst
        - StringConst
        - etc."]
        
        flows["IR Flows
        - SeriesFlow
        - IfFlow
        - WhileFlow
        - ForFlow
        - etc."]
        
        instrs["IR Instructions
        - CallInstr
        - ReturnInstr
        - AssignInstr
        - etc."]
    end
    
    expr --> transform_expr
    stmt --> transform_stmt
    transform_expr --> visit_methods
    transform_stmt --> visit_methods
    visit_methods --> values
    visit_methods --> flows
    visit_methods --> instrs
```

Sources: [codon/parser/visitors/translate/translate.cpp:70-146](), [codon/parser/visitors/translate/translate.cpp:329-336]()

### AST to IR Translation

The `TranslateVisitor` provides two main entry points for translation:

1. `transform(const ExprPtr &expr)` - Transforms expressions into IR values
2. `transform(const StmtPtr &stmt)` - Transforms statements into IR flows or instructions

These methods dispatch to specific visitor methods based on the AST node type, such as:

- `visit(NoneExpr*)`, `visit(BoolExpr*)`, `visit(IntExpr*)` - For literal expressions
- `visit(CallExpr*)` - For function calls
- `visit(IfStmt*)`, `visit(WhileStmt*)`, `visit(ForStmt*)` - For control flow statements
- `visit(ReturnStmt*)`, `visit(YieldStmt*)` - For function return statements

Each visitor method creates the appropriate IR nodes to represent the semantics of the AST node.

Sources: [codon/parser/visitors/translate/translate.cpp:148-265](), [codon/parser/visitors/translate/translate.cpp:338-539]()

### Function Translation

Functions are translated using specialized methods:

- `transformFunctionRealizations(const std::string &name, bool isLLVM)` - Processes all realizations of a function
- `transformFunction(types::FuncType *type, FunctionStmt *ast, ir::Func *func)` - Translates a regular function
- `transformLLVMFunction(types::FuncType *type, FunctionStmt *ast, ir::Func *func)` - Translates an LLVM function

LLVM functions contain embedded LLVM IR code as strings, which are extracted and processed separately.

Sources: [codon/parser/visitors/translate/translate.cpp:552-674]()

## Codon IR Structure

The Codon IR is an intermediate representation designed to:

1. Represent the program semantics in a structured form
2. Facilitate optimization through transformation passes
3. Be easily translatable to LLVM IR

The IR consists of several key abstractions:

| IR Component | Description | Examples |
|--------------|-------------|----------|
| Values | Represent data used in computations | `VarValue`, `IntConst`, `StringConst` |
| Instructions | Represent operations that produce values | `CallInstr`, `AssignInstr`, `ReturnInstr` |
| Flows | Represent control flow structures | `SeriesFlow`, `IfFlow`, `WhileFlow`, `ForFlow` |
| Functions | Represent callable units of code | `BodiedFunc`, `LLVMFunc` |
| Types | Represent types in the program | Various type classes in the IR type system |

Sources: [codon/parser/visitors/translate/translate.cpp:70-146](), [codon/parser/visitors/translate/translate.cpp:329-336]()

## Cache System and IR Generation

The Codon compiler uses a cache system to store and manage shared data across compilation stages.

```mermaid
flowchart LR
    subgraph "Cache Components"
        classes["Classes
        - AST
        - Methods
        - Fields
        - Realizations"]
        
        functions["Functions
        - AST
        - Types
        - Realizations"]
        
        types["Types
        - Class Types
        - Function Types"]
        
        realizations["Pending Realizations
        - Function realizations
        - Class realizations"]
    end

    subgraph "TranslateVisitor"
        transform["transform()"]
        getType["getType()"]
        realize["transformFunctionRealizations()"]
    end

    classes <--> transform
    functions <--> transform
    types <--> getType
    realizations <--> realize
```

Sources: [codon/parser/cache.h:51-232](), [codon/parser/cache.cpp:93-234]()

### Key Cache Components

The cache stores several crucial data structures for IR generation:

1. **Classes**: Stores class definitions and their realizations.
2. **Functions**: Stores function definitions and their realizations.
3. **Types**: Provides access to type information.
4. **Pending Realizations**: Tracks which function realizations need to be translated.

During IR generation, the `TranslateVisitor` interacts with the cache to:

- Look up type information using `getType()`
- Process function realizations using `transformFunctionRealizations()`
- Access class and function definitions for translation

Sources: [codon/parser/cache.h:51-232](), [codon/parser/visitors/translate/translate.cpp:543-549]()

### Template Realization

One key aspect of the middle-end is handling generic templates and their realizations:

1. The AST may contain generic functions and classes with type parameters.
2. During typechecking, concrete types are determined for these parameters.
3. During IR generation, the middle-end realizes these templates by generating specialized IR for each concrete type combination.
4. The cache tracks these realizations and ensures each is translated only once.

Sources: [codon/parser/cache.cpp:93-151](), [codon/parser/visitors/translate/translate.cpp:552-567]()

## Python Integration

For Python interoperability, the middle-end includes special handling to generate Python extension bindings:

1. The `populatePythonModule()` method in the cache creates Python bindings for exported Codon types and functions.
2. Special wrapper functions are generated to convert between Codon and Python types.
3. Python method mappings are created for exposed Codon methods.

Sources: [codon/parser/cache.cpp:236-557]()

## IR Transformation Flow

```mermaid
sequenceDiagram
    participant Frontend as "Compiler Frontend"
    participant TranslateVisitor as "TranslateVisitor"
    participant IR as "Codon IR"
    participant Passes as "IR Transformation Passes"
    participant Backend as "Compiler Backend"
    
    Frontend->>TranslateVisitor: AST with Type Information
    TranslateVisitor->>IR: translate expressions
    TranslateVisitor->>IR: translate statements
    TranslateVisitor->>IR: translate functions
    
    IR->>Passes: Apply transformation passes
    Passes->>IR: Return optimized IR
    
    IR->>Backend: Pass optimized IR for LLVM generation
```

Sources: [codon/parser/visitors/translate/translate.cpp:25-66](), [codon/parser/cache.cpp:180-193]()

## Conclusion

The Compiler Middle-end forms a critical bridge in the Codon compilation pipeline. It transforms the typed AST from the frontend into a structured IR that can be effectively optimized and translated to LLVM IR by the backend. Its key responsibilities include:

1. Translating AST nodes to IR constructs
2. Managing template instantiations and realizations
3. Providing a foundation for optimization passes
4. Supporting Python interoperability features

For information about how the IR is further processed and lowered to machine code, see the [Compiler Backend](#5) page. For details about specific IR optimization passes, see [IR Passes](#4.2).

---

