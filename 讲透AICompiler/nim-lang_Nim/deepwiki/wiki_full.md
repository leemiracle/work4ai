# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)
- [compiler/ast.nim](compiler/ast.nim)
- [compiler/cbuilderbase.nim](compiler/cbuilderbase.nim)
- [compiler/cbuilderdecls.nim](compiler/cbuilderdecls.nim)
- [compiler/cbuilderexprs.nim](compiler/cbuilderexprs.nim)
- [compiler/cbuilderstmts.nim](compiler/cbuilderstmts.nim)
- [compiler/ccgcalls.nim](compiler/ccgcalls.nim)
- [compiler/ccgexprs.nim](compiler/ccgexprs.nim)
- [compiler/ccgliterals.nim](compiler/ccgliterals.nim)
- [compiler/ccgreset.nim](compiler/ccgreset.nim)
- [compiler/ccgstmts.nim](compiler/ccgstmts.nim)
- [compiler/ccgthreadvars.nim](compiler/ccgthreadvars.nim)
- [compiler/ccgtrav.nim](compiler/ccgtrav.nim)
- [compiler/ccgtypes.nim](compiler/ccgtypes.nim)
- [compiler/ccgutils.nim](compiler/ccgutils.nim)
- [compiler/cgen.nim](compiler/cgen.nim)
- [compiler/cgendata.nim](compiler/cgendata.nim)
- [compiler/commands.nim](compiler/commands.nim)
- [compiler/condsyms.nim](compiler/condsyms.nim)
- [compiler/extccomp.nim](compiler/extccomp.nim)
- [compiler/lexer.nim](compiler/lexer.nim)
- [compiler/main.nim](compiler/main.nim)
- [compiler/msgs.nim](compiler/msgs.nim)
- [compiler/options.nim](compiler/options.nim)
- [compiler/parser.nim](compiler/parser.nim)
- [compiler/pragmas.nim](compiler/pragmas.nim)
- [compiler/prefixmatches.nim](compiler/prefixmatches.nim)
- [compiler/renderer.nim](compiler/renderer.nim)
- [compiler/sem.nim](compiler/sem.nim)
- [compiler/semcall.nim](compiler/semcall.nim)
- [compiler/semdata.nim](compiler/semdata.nim)
- [compiler/semexprs.nim](compiler/semexprs.nim)
- [compiler/seminst.nim](compiler/seminst.nim)
- [compiler/semstmts.nim](compiler/semstmts.nim)
- [compiler/semtypes.nim](compiler/semtypes.nim)
- [compiler/semtypinst.nim](compiler/semtypinst.nim)
- [compiler/sigmatch.nim](compiler/sigmatch.nim)
- [compiler/types.nim](compiler/types.nim)
- [compiler/wordrecg.nim](compiler/wordrecg.nim)
- [doc/advopt.txt](doc/advopt.txt)
- [doc/grammar.txt](doc/grammar.txt)
- [koch.nim](koch.nim)
- [lib/js/jsre.nim](lib/js/jsre.nim)
- [lib/std/jsfetch.nim](lib/std/jsfetch.nim)
- [lib/std/jsformdata.nim](lib/std/jsformdata.nim)
- [lib/std/jsheaders.nim](lib/std/jsheaders.nim)
- [lib/std/sha1.nim](lib/std/sha1.nim)
- [lib/system.nim](lib/system.nim)
- [tests/compiler/tint128.nim](tests/compiler/tint128.nim)
- [tests/compiler/tnimblecmd.nim](tests/compiler/tnimblecmd.nim)
- [tests/compiler/tpathutils.nim](tests/compiler/tpathutils.nim)
- [tools/kochdocs.nim](tools/kochdocs.nim)

</details>



The Nim programming language is a statically typed, imperative language with a focus on efficiency, expressiveness, and elegance. This document provides a high-level overview of the Nim language's architecture, compiler design, and key components. It serves as an entry point to understand how Nim functions at a system level.

For details about specific language features, see [Language Features](#1.1); for repository organization, see [Repository Structure](#1.2).

## Nim System Architecture

Nim follows a multi-stage compilation model where source code is first processed by the Nim compiler, which then generates code in an intermediate language (typically C, but can also be C++, Objective-C, or JavaScript), which is then processed by the corresponding backend compiler to produce executable code.

```mermaid
flowchart TD
    subgraph "Nim Compilation Process"
        SourceCode["Nim Source Code (.nim)"] --> NimCompiler["Nim Compiler"]
        NimCompiler --> IntermediateCode["Intermediate Code (.c, .cpp, .js)"]
        IntermediateCode --> BackendCompiler["Backend Compiler (gcc, clang, etc.)"]
        BackendCompiler --> Executable["Executable"]
    end

    subgraph "Nim Compiler Pipeline"
        direction LR
        Parser["Parsing"] --> AST["Abstract Syntax Tree"]
        AST --> SemAnalysis["Semantic Analysis"]
        SemAnalysis --> Transforms["AST Transformations"]
        Transforms --> CodeGen["Code Generation"]
    end
```

Sources: [compiler/main.nim:10-33](), [compiler/parser.nim:10-17](), [compiler/extccomp.nim:10-17]()

## Core Components

The Nim system consists of several core components that work together to provide its functionality:

```mermaid
graph TD
    subgraph "Nim System"
        Compiler["Nim Compiler"]
        StdLib["Standard Library"]
        Runtime["Runtime System"]
    end

    subgraph "Compiler Components"
        Parser["Parser (parser.nim)"]
        Lexer["Lexer (lexer.nim)"]
        SemAnalysis["Semantic Analysis"]
        CodeGen["Code Generation"]
        ModuleSystem["Module System (modules.nim)"]
        CompilerAPI["Compiler API"]
    end

    subgraph "Standard Library Components"
        SystemModule["System Module (system.nim)"]
        CoreLibs["Core Libraries"]
        Utilities["Utility Libraries"]
    end

    Compiler --- Parser
    Compiler --- Lexer
    Compiler --- SemAnalysis
    Compiler --- CodeGen
    Compiler --- ModuleSystem

    StdLib --- SystemModule
    StdLib --- CoreLibs
    StdLib --- Utilities

    SystemModule -.-> Runtime
```

Sources: [compiler/lexer.nim:10-17](), [compiler/parser.nim:10-17](), [lib/system.nim:10-20]()

### Compiler

The Nim compiler (`nim`) is the core tool that translates Nim source code into executable programs. It's responsible for parsing, type checking, optimization, and code generation.

#### Command Structure

The compiler provides various commands for different operations:

- **compile/cc**: Compile to C
- **cpp**: Compile to C++
- **js**: Compile to JavaScript
- **check**: Perform syntax and semantic checking
- **doc**: Generate documentation
- **and others**: Various utility commands

Sources: [compiler/commands.nim:42-107](), [doc/advopt.txt:1-21]()

#### Compilation Pipeline

```mermaid
flowchart LR
    Source["Source Code (.nim)"] --> Lexer["Lexical Analysis (lexer.nim)"]
    Lexer --> Parser["Parsing (parser.nim)"]
    Parser --> AST["Abstract Syntax Tree"]
    AST --> SemAnalysis["Semantic Analysis"]
    SemAnalysis --> Transform["AST Transformations"]
    Transform --> CodeGen["Code Generation"]
    CodeGen --> Output["Generated Code (.c, .cpp, .js)"]
```

1. **Lexical Analysis**: Converts source text into tokens
2. **Parsing**: Builds an Abstract Syntax Tree (AST) from tokens
3. **Semantic Analysis**: Type checking and symbol resolution
4. **AST Transformations**: Various optimizations and transformations
5. **Code Generation**: Generates code for the target backend

Sources: [compiler/lexer.nim:10-17](), [compiler/parser.nim:10-17](), [compiler/passes.nim:10-20]()

### System Module

The System module (`system.nim`) is the core of Nim's standard library. It's implicitly imported by every Nim module and provides fundamental types and operations.

Key features of the System module:

- Basic types definition (int, float, string, etc.)
- Memory management primitives
- Core operators and procedures
- Exception handling
- Low-level system operations

Example from system.nim showing the definition of core types:

```nim
type
  range*[T]{.magic: "Range".}         ## Generic type to construct range types.
  array*[I, T]{.magic: "Array".}      ## Generic type to construct fixed-length arrays.
  openArray*[T]{.magic: "OpenArray".} ## Generic type to construct open arrays.
  varargs*[T]{.magic: "Varargs".}     ## Generic type to construct a varargs type.
  seq*[T]{.magic: "Seq".}             ## Generic type to construct sequences.
  set*[T]{.magic: "Set".}             ## Generic type to construct bit sets.
```

Sources: [lib/system.nim:186-196]()

## Memory Management

Nim offers multiple memory management strategies:

- **Reference Counting (refc)**: Default GC
- **Arc/Orc**: Deterministic memory management with cycle detection
- **Mark & Sweep**: Traditional tracing GC
- **Boehm**: Conservative GC
- **None**: Manual memory management
- **Go**: Go-like concurrent GC

The GC mode can be selected via compiler options:

```
--gc:refc|arc|orc|markAndSweep|boehm|go|none|regions
```

Sources: [compiler/options.nim:183-196](), [lib/system.nim:125-129]()

## Code Generation

Nim compiles to intermediate code which is then processed by backend compilers. The main backends are:

- **C**: Default backend, produces highly portable code
- **C++**: For C++ interoperability
- **JavaScript**: For web applications
- **Objective-C**: For macOS/iOS integration

The compiler handles interoperation with the foreign language, including memory management, data type conversions, and calling conventions.

```mermaid
graph TD
    NimCode["Nim Source Code"] --> NimCompiler["Nim Compiler"]
    NimCompiler --> CCode["C Code"]
    NimCompiler --> CPPCode["C++ Code"]
    NimCompiler --> JSCode["JavaScript Code"]
    
    CCode --> CCompiler["C Compiler (gcc, clang, etc.)"]
    CPPCode --> CPPCompiler["C++ Compiler"]
    JSCode --> JSEngine["JavaScript Engine"]
    
    CCompiler --> NativeExe["Native Executable"]
    CPPCompiler --> NativeExe
    JSEngine --> WebApp["Web Application"]
```

Sources: [compiler/extccomp.nim:65-268](), [compiler/options.nim:136-144]()

## Module System

Nim organizes code into modules, which are essentially single source files. A project typically consists of multiple modules organized in a hierarchy.

Key aspects of the module system:

- Each file is a module
- Modules can import other modules
- Symbols must be explicitly exported to be visible from other modules
- The module dependency graph is tracked by the compiler

```mermaid
graph TD
    MainModule["Main Module"] --> ImportedModule1["Imported Module 1"]
    MainModule --> ImportedModule2["Imported Module 2"]
    ImportedModule1 --> SystemModule["system.nim (implicit)"]
    ImportedModule2 --> SystemModule
    MainModule --> SystemModule
```

Sources: [compiler/modules.nim:10-20](), [compiler/modulegraphs.nim:10-20]()

## Command Line Interface

The Nim compiler provides a rich command-line interface with many options for controlling the compilation process. The general syntax is:

```
nim [command] [options] [projectfile]
```

Common commands include:

- **c/cc/compile**: Compile to C
- **cpp**: Compile to C++
- **js**: Compile to JavaScript
- **check**: Check syntax and semantics
- **doc**: Generate documentation

Options control various aspects of compilation such as optimization level, warnings, debugging information, and more.

Sources: [compiler/commands.nim:42-107](), [doc/advopt.txt:1-21]()

## Error Handling

Nim provides a sophisticated error reporting system that includes:

- Detailed error messages with file and line information
- Warning and hint categories that can be selectively enabled/disabled
- Structured error output for IDE integration

Error messages are designed to be user-friendly and provide helpful context and suggestions when possible.

Sources: [compiler/msgs.nim:171-252]()

## Conclusion

This overview has provided a high-level understanding of the Nim programming language system, including its compiler architecture, core components, and key features. For more detailed information about specific aspects of Nim, please refer to the other sections of this documentation.

---

# Page: Compilation Pipeline

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)
- [compiler/ast.nim](compiler/ast.nim)
- [compiler/cbuilderbase.nim](compiler/cbuilderbase.nim)
- [compiler/cbuilderdecls.nim](compiler/cbuilderdecls.nim)
- [compiler/cbuilderexprs.nim](compiler/cbuilderexprs.nim)
- [compiler/cbuilderstmts.nim](compiler/cbuilderstmts.nim)
- [compiler/ccgcalls.nim](compiler/ccgcalls.nim)
- [compiler/ccgexprs.nim](compiler/ccgexprs.nim)
- [compiler/ccgliterals.nim](compiler/ccgliterals.nim)
- [compiler/ccgreset.nim](compiler/ccgreset.nim)
- [compiler/ccgstmts.nim](compiler/ccgstmts.nim)
- [compiler/ccgthreadvars.nim](compiler/ccgthreadvars.nim)
- [compiler/ccgtrav.nim](compiler/ccgtrav.nim)
- [compiler/ccgtypes.nim](compiler/ccgtypes.nim)
- [compiler/ccgutils.nim](compiler/ccgutils.nim)
- [compiler/cgen.nim](compiler/cgen.nim)
- [compiler/cgendata.nim](compiler/cgendata.nim)
- [compiler/commands.nim](compiler/commands.nim)
- [compiler/condsyms.nim](compiler/condsyms.nim)
- [compiler/extccomp.nim](compiler/extccomp.nim)
- [compiler/lexer.nim](compiler/lexer.nim)
- [compiler/main.nim](compiler/main.nim)
- [compiler/msgs.nim](compiler/msgs.nim)
- [compiler/options.nim](compiler/options.nim)
- [compiler/parser.nim](compiler/parser.nim)
- [compiler/pragmas.nim](compiler/pragmas.nim)
- [compiler/renderer.nim](compiler/renderer.nim)
- [compiler/sem.nim](compiler/sem.nim)
- [compiler/semcall.nim](compiler/semcall.nim)
- [compiler/semdata.nim](compiler/semdata.nim)
- [compiler/semexprs.nim](compiler/semexprs.nim)
- [compiler/seminst.nim](compiler/seminst.nim)
- [compiler/semstmts.nim](compiler/semstmts.nim)
- [compiler/semtypes.nim](compiler/semtypes.nim)
- [compiler/semtypinst.nim](compiler/semtypinst.nim)
- [compiler/sigmatch.nim](compiler/sigmatch.nim)
- [compiler/types.nim](compiler/types.nim)
- [compiler/wordrecg.nim](compiler/wordrecg.nim)
- [doc/advopt.txt](doc/advopt.txt)
- [doc/grammar.txt](doc/grammar.txt)
- [lib/system.nim](lib/system.nim)

</details>



The Nim compiler transforms source code through a series of well-defined stages, from lexical analysis through semantic checking to final code generation. This page provides a detailed walkthrough of each compilation stage and the key modules involved in processing Nim source code into executable programs or JavaScript output.

## Pipeline Overview

The compilation process follows a seven-stage pipeline:

```mermaid
graph LR
    Source["Source File<br/>.nim"] --> Lexer["Stage 1:<br/>Lexical Analysis<br/>lexer.nim"]
    Lexer --> Tokens["Token Stream"]
    Tokens --> Parser["Stage 2:<br/>Parsing<br/>parser.nim"]
    Parser --> RawAST["Raw AST<br/>PNode tree"]
    RawAST --> Sem1["Stage 3:<br/>Semantic Pass 1<br/>sem*.nim"]
    Sem1 --> TypedAST["Typed AST"]
    TypedAST --> Sem2["Stage 4:<br/>Semantic Pass 2<br/>sempass2.nim"]
    Sem2 --> Analyzed["Analyzed AST"]
    Analyzed --> Transform["Stage 5:<br/>Transformations<br/>transf.nim, etc"]
    Transform --> FinalAST["Transformed AST"]
    FinalAST --> Backend["Stage 6:<br/>Code Generation"]
    Backend --> Output["Stage 7:<br/>Output Files"]
```

Each stage progressively refines the program representation, performing validations and transformations necessary for correct code generation.

Sources: [compiler/lexer.nim:1-20](), [compiler/parser.nim:1-50](), [compiler/sem.nim:1-35]()

## Stage 1: Lexical Analysis

The lexer (`compiler/lexer.nim`) performs tokenization, breaking the source file into a stream of tokens. It handles:

### Tokenization Process

```mermaid
graph TD
    SourceChars["Source Characters"] --> ReadChar["readChar<br/>Read next character"]
    ReadChar --> TokenType{"Determine Token Type"}
    
    TokenType -->|"Letter"| Identifier["getSymbol<br/>Parse identifier/keyword"]
    TokenType -->|"Digit"| Number["getNumber<br/>Parse numeric literal"]
    TokenType -->|"Quote"| String["getString<br/>Parse string literal"]
    TokenType -->|"Operator"| Operator["getTok<br/>Parse operator"]
    TokenType -->|"Whitespace"| Skip["Skip whitespace"]
    TokenType -->|"#"| Comment["handleComment<br/>Skip comment"]
    
    Identifier --> Token["Token<br/>kind, ident, lineInfo"]
    Number --> Token
    String --> Token
    Operator --> Token
    Skip --> ReadChar
    Comment --> ReadChar
```

Key token types handled by the lexer:

| Token Category | Examples | Handler Function |
|----------------|----------|------------------|
| Keywords | `proc`, `var`, `let`, `type`, `import` | `getSymbol` checks keyword table |
| Identifiers | `myVar`, `calculateSum` | `getSymbol` |
| Literals | `123`, `3.14`, `"hello"`, `'a'` | `getNumber`, `getString` |
| Operators | `+`, `-`, `*`, `/`, `==`, `and` | `getTok` |
| Delimiters | `(`, `)`, `[`, `]`, `{`, `}`, `,`, `:` | `getTok` |

The lexer maintains line and column information for each token, enabling accurate error reporting. It also handles indentation tracking, which is critical for Nim's significant whitespace syntax.

Sources: [compiler/lexer.nim:1-50](), [compiler/lexer.nim:400-450]()

## Stage 2: Parsing

The parser (`compiler/parser.nim`) consumes tokens from the lexer and constructs an Abstract Syntax Tree (AST). The parser implements Nim's grammar using recursive descent with operator precedence parsing.

### Grammar and AST Construction

```mermaid
graph TD
    Tokens["Token Stream"] --> ParseModule["parseModule<br/>Top-level entry"]
    ParseModule --> Statements["Parse Statements"]
    
    Statements --> ParseStmt["parseStmt"]
    ParseStmt --> StmtType{"Statement Type"}
    
    StmtType -->|"proc/func"| ParseRoutine["parseRoutine<br/>Parse procedure/function"]
    StmtType -->|"var/let/const"| ParseVarSection["parseSection<br/>Parse variable declaration"]
    StmtType -->|"type"| ParseTypeSection["parseTypeSection<br/>Parse type definition"]
    StmtType -->|"if/while/for"| ParseControlFlow["Parse control flow"]
    StmtType -->|"expression"| ParseExpr["parseExpr<br/>Parse expression"]
    
    ParseExpr --> Precedence["Operator Precedence<br/>Climbing"]
    Precedence --> Primary["parsePrimary<br/>Literals, identifiers, calls"]
    
    ParseRoutine --> ProcNode["nkProcDef PNode"]
    ParseVarSection --> VarNode["nkVarSection PNode"]
    ParseTypeSection --> TypeNode["nkTypeDef PNode"]
    Primary --> ExprNode["Expression PNode"]
```

### Key Parsing Functions

| Function | Purpose | Node Kinds Produced |
|----------|---------|---------------------|
| `parseModule` | Entry point, parses entire module | `nkStmtList` |
| `parseRoutine` | Parses proc/func/method/iterator definitions | `nkProcDef`, `nkFuncDef`, `nkIteratorDef` |
| `parseExpr` | Expression parsing with operator precedence | Various expression nodes |
| `parsePrimary` | Parses atomic expressions | `nkIdent`, `nkIntLit`, `nkCall`, etc. |
| `parseTypeDesc` | Type expression parsing | `nkObjectTy`, `nkTupleTy`, etc. |

The parser creates a tree of `PNode` objects. Each node has a kind (from `TNodeKind` enum), optional child nodes, type information (initially nil), and line info for error reporting.

Sources: [compiler/parser.nim:1-50](), [compiler/parser.nim:600-650](), [compiler/ast.nim:1-50]()

## Stage 3: Semantic Analysis Pass 1

The first semantic pass performs type resolution, symbol table construction, and initial validation. This is handled by multiple semantic checking modules:

### Type Checking and Symbol Resolution

```mermaid
graph TD
    RawAST["Raw AST"] --> SemModule["semModule<br/>Process module"]
    SemModule --> SemStmt["semStmt<br/>Check statement"]
    
    SemStmt --> StmtKind{"Statement Kind"}
    StmtKind -->|"Variable"| SemVarDecl["semIdentDef<br/>Process declaration"]
    StmtKind -->|"Procedure"| SemProc["semProcAux<br/>Check procedure"]
    StmtKind -->|"Type"| SemTypeDef["semTypeNode<br/>Check type definition"]
    StmtKind -->|"Expression"| SemExpr["semExpr<br/>Check expression"]
    
    SemExpr --> ExprType{"Expression Type"}
    ExprType -->|"Call"| SemCall["semDirectCall/semOverloadedCall<br/>Resolve call"]
    ExprType -->|"Dot"| SemDot["semFieldAccess<br/>Field access"]
    ExprType -->|"Binary op"| SemBinOp["semBinaryOp<br/>Operator overloading"]
    
    SemCall --> SigMatch["sigmatch.nim<br/>Overload resolution"]
    SigMatch --> TypeRel["typeRel<br/>Check type compatibility"]
    
    SemVarDecl --> SymTable["Add to Symbol Table"]
    SemProc --> SymTable
    SemTypeDef --> TypeTable["Add to Type Table"]
    
    TypeRel --> TypedAST["Typed AST<br/>PNode with typ field"]
```

### Semantic Checking Modules

The semantic analysis is divided across specialized modules:

| Module | Responsibility |
|--------|---------------|
| `compiler/sem.nim` | Main orchestration, module-level processing |
| `compiler/semexprs.nim` | Expression semantic checking |
| `compiler/semstmts.nim` | Statement semantic checking |
| `compiler/semtypes.nim` | Type definition checking |
| `compiler/sigmatch.nim` | Overload resolution for calls |
| `compiler/semcall.nim` | Call expression handling |

Key tasks in this phase:
- **Symbol Resolution**: Identifiers are looked up in symbol tables and bound to their declarations
- **Type Inference**: Types are computed for expressions based on operands and operators
- **Overload Resolution**: For function calls, the correct overload is selected based on argument types
- **Generic Instantiation**: Generic types and procedures are instantiated with concrete type parameters
- **Pragma Processing**: Pragmas are interpreted and applied to symbols

Sources: [compiler/sem.nim:1-50](), [compiler/semexprs.nim:1-50](), [compiler/semstmts.nim:1-50](), [compiler/semtypes.nim:1-50](), [compiler/sigmatch.nim:1-100]()

## Stage 4: Semantic Analysis Pass 2

The second semantic pass (`compiler/sempass2.nim`) performs effect tracking, data flow analysis, and prepares for memory management transformations.

### Effects and Data Flow Analysis

```mermaid
graph TD
    TypedAST["Typed AST"] --> SemPass2["trackProc<br/>sempass2.nim"]
    
    SemPass2 --> ConstructCFG["constructCfg<br/>Build control flow graph"]
    ConstructCFG --> CFG["Control Flow Graph<br/>Linear instruction list"]
    
    CFG --> DataFlow["Data Flow Analysis"]
    DataFlow --> IsLastRead["isLastRead<br/>Liveness analysis"]
    DataFlow --> VarInit["Check variable initialization"]
    
    SemPass2 --> EffectTrack["trackStmt<br/>Track effects"]
    EffectTrack --> Exceptions["Track exception raises"]
    EffectTrack --> SideEffects["Track side effects"]
    EffectTrack --> GcSafety["Track GC safety"]
    
    SemPass2 --> TypeBound["createTypeBoundOps<br/>Generate type-bound ops"]
    TypeBound --> Destructors["Generate =destroy"]
    TypeBound --> CopyOps["Generate =copy"]
    TypeBound --> SinkOps["Generate =sink"]
    
    IsLastRead --> OptInfo["Optimization info<br/>for move semantics"]
    Destructors --> ReadyForTransform["Ready for AST transformation"]
```

### Pass 2 Responsibilities

| Task | Module/Function | Description |
|------|-----------------|-------------|
| Effect Tracking | `trackProc`, `trackStmt` | Tracks exceptions, side effects, GC safety |
| Control Flow Graph | `dfa.nim: constructCfg` | Builds CFG for data flow analysis |
| Liveness Analysis | `dfa.nim: isLastRead` | Determines last use of variables for move optimization |
| Type-Bound Operations | `createTypeBoundOps` | Generates `=destroy`, `=copy`, `=sink` for types needing memory management |
| Destructor Lifting | `liftdestructors.nim` | Generates implementations for type-bound operations |

This pass is critical for ARC/ORC memory management. It determines when objects can be moved vs. copied, when destructors must be called, and validates that effects are properly declared.

Sources: [compiler/sempass2.nim:1-50](), [compiler/sempass2.nim:150-200](), [compiler/dfa.nim:1-50](), [compiler/liftdestructors.nim:1-50]()

## Stage 5: AST Transformation

After semantic analysis, the AST undergoes transformations to lower high-level constructs into simpler forms suitable for code generation.

### Transformation Pipeline

```mermaid
graph TD
    AnalyzedAST["Analyzed AST"] --> TransfPass["transformBody<br/>transf.nim"]
    
    TransfPass --> LowerConstruct["Lower high-level constructs"]
    LowerConstruct --> ForLoop["Transform for loops"]
    LowerConstruct --> StringConcat["Optimize string concat"]
    LowerConstruct --> SetConstr["Transform set constructors"]
    
    TransfPass --> LambdaLift["lambdalifting.nim<br/>Transform closures"]
    LambdaLift --> NestedProc["Find nested procedures"]
    NestedProc --> EnvCreation["Create closure environment"]
    EnvCreation --> EnvParam["Add environment parameter"]
    EnvParam --> LiftedProc["Top-level procedure with env"]
    
    TransfPass --> ClosureIter["closureiters.nim<br/>Transform iterators"]
    ClosureIter --> YieldStmt["Find yield statements"]
    YieldStmt --> StateMachine["Generate state machine"]
    StateMachine --> IteratorClosure["Iterator as closure"]
    
    TransfPass --> InjectDest["injectdestructors.nim<br/>Inject destructors"]
    InjectDest --> ScopeTrack["Track scopes and lifetimes"]
    ScopeTrack --> InsertDestroy["Insert =destroy calls"]
    ScopeTrack --> OptimizeMove["Optimize copy to move"]
    InsertDestroy --> ManagedAST["Memory-managed AST"]
    
    LiftedProc --> FinalAST["Transformed AST"]
    IteratorClosure --> FinalAST
    ManagedAST --> FinalAST
```

### Key Transformation Modules

| Module | Transformation | Purpose |
|--------|---------------|---------|
| `compiler/transf.nim` | General AST transformations | Lowers constructs, optimizes patterns |
| `compiler/lambdalifting.nim` | Lambda lifting | Converts nested procs to top-level with environment |
| `compiler/closureiters.nim` | Closure iterator transformation | Converts iterators to state machines |
| `compiler/injectdestructors.nim` | Destructor injection | Inserts explicit memory management calls for ARC/ORC |

#### Lambda Lifting

Nested procedures that capture variables are transformed into top-level procedures with an explicit environment parameter:

- **Environment Creation**: Captured variables are gathered into an environment object
- **Parameter Addition**: The nested proc becomes a regular proc with an environment parameter
- **Call Site Updates**: Calls to the nested proc are updated to pass the environment

#### Destructor Injection

For ARC/ORC memory management, explicit destructor calls and move operations are injected:

- **Scope Tracking**: Each lexical scope tracks owned variables and temporaries
- **Liveness Analysis**: Uses results from data flow analysis to determine last reads
- **Move Optimization**: When a variable is last-read, generates a move instead of copy
- **Destructor Insertion**: At scope exit, inserts `=destroy` calls in reverse order

Sources: [compiler/transf.nim:1-50](), [compiler/lambdalifting.nim:1-50](), [compiler/closureiters.nim:1-50](), [compiler/injectdestructors.nim:1-50](), [compiler/injectdestructors.nim:150-250]()

## Stage 6: Code Generation

The transformed AST is passed to one of the code generation backends based on the compilation target. Nim supports three main backends:

### Backend Architecture

```mermaid
graph TD
    FinalAST["Transformed AST"] --> BackendChoice{"Backend Selection"}
    
    BackendChoice -->|"--backend:c"| CBackend["C/C++ Backend"]
    BackendChoice -->|"--backend:js"| JSBackend["JavaScript Backend"]
    BackendChoice -->|"nimvm"| VMBackend["VM Backend"]
    
    CBackend --> CGen["cgen.nim<br/>Main orchestration"]
    CGen --> BModule["BModule<br/>Per-file context"]
    BModule --> BProc["BProc<br/>Per-procedure context"]
    
    BProc --> CCGExprs["ccgexprs.nim<br/>Expression codegen"]
    BProc --> CCGStmts["ccgstmts.nim<br/>Statement codegen"]
    BProc --> CCGTypes["ccgtypes.nim<br/>Type mapping"]
    BProc --> CCGCalls["ccgcalls.nim<br/>Call generation"]
    
    CCGExprs --> CCode[".c/.cpp Files"]
    CCGStmts --> CCode
    
    JSBackend --> JSGen["jsgen.nim<br/>TJSGen context"]
    JSGen --> JSExprs["Generate JS expressions"]
    JSGen --> JSStmts["Generate JS statements"]
    JSExprs --> JSCode[".js Files"]
    JSStmts --> JSCode
    
    VMBackend --> VMGen["vmgen.nim<br/>Bytecode generation"]
    VMGen --> Instructions["Emit instructions<br/>gABC, gABx"]
    Instructions --> Bytecode["VM Bytecode<br/>TInstr sequence"]
    Bytecode --> VM["vm.nim<br/>rawExecute loop"]
    VM --> CompileTime["Compile-time result"]
```

### C/C++ Backend

The C backend generates C or C++ code through a multi-level context system:

#### Context Hierarchy

| Context | Scope | Key Data |
|---------|-------|----------|
| `BModule` | Per source file | Type cache, forward declarations, sections (header, vars, procs) |
| `BProc` | Per procedure | Local variables, temporaries, code sections (locals, body) |

#### Code Generation Process

```mermaid
graph TD
    ProcDef["Procedure AST"] --> GenProc["genProc<br/>cgen.nim"]
    GenProc --> SetupBProc["Setup BProc context"]
    
    SetupBProc --> GenParams["Generate parameters"]
    GenParams --> GenLocals["Declare locals"]
    GenLocals --> GenBody["Generate body"]
    
    GenBody --> StmtType{"Statement Type"}
    StmtType -->|"Assignment"| GenAsgn["genAsgn<br/>ccgexprs.nim"]
    StmtType -->|"Call"| GenCall["genCall<br/>ccgcalls.nim"]
    StmtType -->|"If/While"| GenControl["genIf/genWhile<br/>ccgstmts.nim"]
    StmtType -->|"Return"| GenReturn["genReturn"]
    
    GenAsgn --> EmitC["Emit C code<br/>to BProc sections"]
    GenCall --> EmitC
    GenControl --> EmitC
    GenReturn --> EmitC
    
    EmitC --> AssembleProc["Assemble procedure<br/>Locals + Body"]
    AssembleProc --> ModuleSection["Add to BModule"]
```

The C backend uses specialized modules for different aspects:
- `ccgexprs.nim`: Expression code generation (operators, calls, literals)
- `ccgstmts.nim`: Statement code generation (control flow, loops, case statements)
- `ccgtypes.nim`: Type descriptor generation and name mangling
- `ccgcalls.nim`: Function call generation with various calling conventions

Sources: [compiler/cgen.nim:1-50](), [compiler/cgen.nim:100-200](), [compiler/ccgexprs.nim:1-50](), [compiler/ccgstmts.nim:1-50](), [compiler/ccgtypes.nim:1-50]()

### JavaScript Backend

The JavaScript backend (`compiler/jsgen.nim`) generates JavaScript code directly. It has a simpler architecture than the C backend:

- **TJSGen**: Main context holding generated code and symbol mappings
- **Direct Generation**: Generates JavaScript expressions and statements directly
- **Type Mapping**: Handles Nim-specific types like `tyOpenArray` which becomes a two-field object with data and length
- **Runtime Support**: `lib/system/jssys.nim` provides JavaScript-specific runtime support including exception handling

Sources: [compiler/jsgen.nim:1-50]()

### VM Backend

The VM backend generates bytecode for compile-time execution:

```mermaid
graph TD
    ASTNode["AST Node"] --> VMGen["genExpr/genStmt<br/>vmgen.nim"]
    
    VMGen --> InstrType{"Instruction Type"}
    InstrType -->|"Load"| EmitLoad["gABC<br/>Load local/global"]
    InstrType -->|"Store"| EmitStore["gABC<br/>Store to location"]
    InstrType -->|"Call"| EmitCall["gABx<br/>Call with args"]
    InstrType -->|"Jump"| EmitJump["gABx<br/>Conditional/unconditional"]
    
    EmitLoad --> Bytecode["VM Bytecode"]
    EmitStore --> Bytecode
    EmitCall --> Bytecode
    EmitJump --> Bytecode
    
    Bytecode --> VMExecute["rawExecute<br/>vm.nim"]
    VMExecute --> RegisterVM["Register-based VM"]
    RegisterVM --> TStackFrame["Stack frames"]
    TStackFrame --> Result["Execution result<br/>for static/const"]
```

The VM is used for:
- **Compile-time evaluation**: `const` declarations, `static` blocks
- **Macro execution**: Macros run in the VM during compilation
- **Constant folding**: Evaluating constant expressions

Sources: [compiler/vmgen.nim:1-50](), [compiler/vm.nim:1-50]()

## Stage 7: Output and Linking

The final stage produces executable code or scripts from the generated output.

### C/C++ Compilation Path

```mermaid
graph LR
    CCode[".c/.cpp Files"] --> ExtCC["External C Compiler<br/>extccomp.nim"]
    
    ExtCC --> CompilerChoice{"Compiler"}
    CompilerChoice -->|"GCC"| GCC["gcc invocation"]
    CompilerChoice -->|"Clang"| Clang["clang invocation"]
    CompilerChoice -->|"MSVC"| MSVC["cl.exe invocation"]
    CompilerChoice -->|"TCC"| TCC["tcc invocation"]
    
    GCC --> ObjFiles[".o Object Files"]
    Clang --> ObjFiles
    MSVC --> ObjFiles
    TCC --> ObjFiles
    
    ObjFiles --> Linker["Linker"]
    Linker --> Output{"Output Type"}
    
    Output -->|"Executable"| Exe["Executable"]
    Output -->|"--app:lib"| DLL["Dynamic Library<br/>.so/.dll/.dylib"]
    Output -->|"--app:staticlib"| StaticLib["Static Library<br/>.a/.lib"]
```

### External Compiler Integration

The `compiler/extccomp.nim` module handles invoking external C compilers:

| Compiler | Detection | Flags |
|----------|-----------|-------|
| GCC | `gcc --version` | Configured in `config/nim.cfg`, includes optimization, debug symbols |
| Clang | `clang --version` | Similar to GCC with Clang-specific options |
| MSVC | `cl.exe` detection | Windows-specific flags, different syntax |
| Tiny C | Built-in when `-d:tinyc` | Fast compilation for development |

Compilation steps:
1. **Generate C files**: One per Nim source file, plus generated code
2. **Compile to objects**: Each C file compiled to object file (`.o`, `.obj`)
3. **Link**: Object files linked together with necessary libraries
4. **Output**: Produces executable, dynamic library, or static library based on `--app` flag

Sources: [compiler/extccomp.nim:1-50](), [compiler/cgen.nim:1-50]()

### JavaScript Output

For JavaScript backend, the generated `.js` files are ready to execute:

- **Direct execution**: Can be run with Node.js or in browser
- **No linking step**: JavaScript is interpreted/JIT-compiled
- **Module system**: Uses CommonJS or ES modules depending on target

Sources: [compiler/jsgen.nim:1-50]()

### VM Execution

VM-generated bytecode is executed immediately during compilation:

- **No persistent output**: Results are used for compile-time evaluation
- **Integration with compilation**: `static` blocks, `const` evaluation, macros all use VM
- **Symbol generation**: Can generate code that's then compiled by other backends

Sources: [compiler/vm.nim:1-50]()

## Pipeline Integration

The compilation pipeline is orchestrated by `compiler/main.nim` and the modules command system. The entire process from source to executable happens in one compiler invocation:

1. **Module discovery**: Finds and tracks all imported modules
2. **Incremental compilation**: Only recompiles changed modules when using IC (Incremental Compilation)
3. **Parallel compilation**: Can compile multiple C files in parallel
4. **Caching**: Uses `nimcache/` directory to store intermediate files
5. **Symbol files**: In IC mode, uses symbol files (`.rod`) for faster recompilation

Each stage validates its input and adds information, ensuring that later stages receive well-formed, type-checked, and transformed code ready for efficient code generation.

Sources: [compiler/main.nim:1-50](), [compiler/options.nim:1-50](), [compiler/commands.nim:1-50]()

## Object-Oriented Features

Nim supports object-oriented programming through its type system:

### Object Types and Inheritance

```nim
type
  Animal = object of RootObj
    name: string
    age: int
  
  Dog = object of Animal
    breed: string
  
  Cat = object of Animal
    color: string
```

Sources: [lib/system.nim:484-502]()

### Methods and Dynamic Dispatch

```nim
method makeSound(a: Animal): string {.base.} =
  return "Some generic sound"

method makeSound(d: Dog): string =
  return "Woof!"

method makeSound(c: Cat): string =
  return "Meow!"
```

The `{.base.}` pragma marks the base method that will be overridden.

## Metaprogramming

Nim has powerful metaprogramming capabilities:

### Templates

Templates are a compile-time mechanism for substituting code:

```nim
template twice(x: untyped): untyped =
  x
  x

# Usage:
twice:
  echo "This will be echoed twice!"
```

### Macros

Macros allow for more complex compile-time code manipulation:

```nim
import macros

macro debug(n: varargs[untyped]): untyped =
  # Implementation that generates code to print values
  # and their names
  result = newStmtList()
  for i in 0..<n.len:
    result.add newCall("echo", newLit(repr(n[i])), newLit(" = "), n[i])
```

### Compile-Time Function Execution

Nim can execute functions at compile time:

```nim
const
  compileTimeCalculation = staticRead("config.txt")

static:
  echo "This code runs at compile time"
```

## Advanced Features

### Effect System

Nim has an effect system that tracks side effects like IO operations and exceptions:

```nim
proc pureFunction(x: int): int {.noSideEffect.} =
  return x * 2

proc mayRaiseException() {.raises: [IOError, ValueError].} =
  # Can only raise IOError or ValueError
  if fileExists("data.txt"):
    raise newException(IOError, "File error")
```

Sources: [doc/effects.txt:1-43](), [lib/system.nim:505-510]()

### Distinct Types

Distinct types create new types that are incompatible with their base type:

```nim
type
  Dollars = distinct int
  Euros = distinct int

# Operations on the base type are not automatically available
# You must define them explicitly
proc `+`(x, y: Dollars): Dollars = Dollars(int(x) + int(y))
```

### Hot Code Reloading

Nim supports hot code reloading, which allows you to update code in a running program:

```nim
import std/hotcodereloading

# Reload code without restarting the program
if keyPressed == F9:
  performCodeReload()
```

Sources: [doc/hcr.md:1-195]()

### Generic Programming

Nim has powerful generic programming features:

```nim
proc min[T](x, y: T): T =
  if x < y: x else: y

# Can be used with any type that supports the < operator
echo min(5, 10)      # Works with integers
echo min(3.14, 2.71)  # Works with floats
echo min("abc", "xyz") # Works with strings
```

## Experimental Features

Nim continues to evolve with new experimental features being added:

```nim
# Type-bound operators
{.experimental: "typeBoundOps".}
```

Sources: [changelog.md:41-76]()

This overview covers the core language features of Nim. For more detailed information about specific topics, see the relevant pages in this wiki.

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)
- [compiler/commands.nim](compiler/commands.nim)
- [compiler/condsyms.nim](compiler/condsyms.nim)
- [compiler/extccomp.nim](compiler/extccomp.nim)
- [compiler/lexer.nim](compiler/lexer.nim)
- [compiler/main.nim](compiler/main.nim)
- [compiler/msgs.nim](compiler/msgs.nim)
- [compiler/options.nim](compiler/options.nim)
- [compiler/parser.nim](compiler/parser.nim)
- [compiler/prefixmatches.nim](compiler/prefixmatches.nim)
- [compiler/renderer.nim](compiler/renderer.nim)
- [doc/advopt.txt](doc/advopt.txt)
- [doc/grammar.txt](doc/grammar.txt)
- [koch.nim](koch.nim)
- [lib/js/jsre.nim](lib/js/jsre.nim)
- [lib/std/jsfetch.nim](lib/std/jsfetch.nim)
- [lib/std/jsformdata.nim](lib/std/jsformdata.nim)
- [lib/std/jsheaders.nim](lib/std/jsheaders.nim)
- [lib/std/sha1.nim](lib/std/sha1.nim)
- [lib/system.nim](lib/system.nim)
- [tests/compiler/tint128.nim](tests/compiler/tint128.nim)
- [tests/compiler/tnimblecmd.nim](tests/compiler/tnimblecmd.nim)
- [tests/compiler/tpathutils.nim](tests/compiler/tpathutils.nim)
- [tools/kochdocs.nim](tools/kochdocs.nim)

</details>



This page provides an overview of the organization of the Nim repository, located at [https://github.com/nim-lang/Nim](). It explains the key directories and their purposes to help developers navigate and understand the codebase. For information about the compiler architecture, see [Compiler Architecture](#2.1).

## High-Level Repository Organization

The Nim repository follows a structured organization that separates different components of the language ecosystem. The root directory contains configuration files (`koch.nim`, `changelog.md`, `config.nims`) and several key subdirectories:

**Top-Level Directory Structure**

```mermaid
graph TD
    root["nim-lang/Nim Repository Root"]
    
    root --> compiler["compiler/\nCompiler source code"]
    root --> lib["lib/\nStandard library"]
    root --> tools["tools/\nBuild and development tools"]
    root --> tests["tests/\nTest suites"]
    root --> doc["doc/\nDocumentation sources"]
    root --> bin["bin/\nCompiled executables"]
    root --> dist["dist/\nExternal dependencies"]
    root --> nimcache["nimcache/\nCompilation artifacts"]
    
    compiler --> compilerMain["compiler/main.nim\ncompiler/nim.nim"]
    compiler --> compilerParser["compiler/parser.nim\ncompiler/lexer.nim"]
    compiler --> compilerOptions["compiler/options.nim\ncompiler/commands.nim"]
    
    lib --> libSystem["lib/system.nim\nCore runtime"]
    lib --> libPure["lib/pure/\nPlatform-independent"]
    lib --> libStd["lib/std/\nStandard modules"]
    
    tools --> koch["koch.nim\nBuild system"]
    tools --> kochdocs["tools/kochdocs.nim\nDoc generation"]
    
    tests --> testament["testament/testament.nim\nTest runner"]
```

Sources: [koch.nim:1-11](), [compiler/main.nim:1-23](), [lib/system.nim:1-23](), [tools/kochdocs.nim:1-13]()

## Main Components

### Compiler Directory (`compiler/`)

The `compiler/` directory contains the Nim compiler source code, which is written in Nim itself. The compiler implements a multi-pass architecture for processing source code.

**Compiler Module Organization**

```mermaid
flowchart TD
    subgraph "Entry Points and Orchestration"
        main["compiler/main.nim\nCommand dispatch"]
        commands["compiler/commands.nim\nCommand-line processing"]
        options["compiler/options.nim\nConfigRef, compiler settings"]
    end
    
    subgraph "Frontend: Lexing and Parsing"
        lexer["compiler/lexer.nim\nTokenization, TokType"]
        parser["compiler/parser.nim\nGrammar, Parser object"]
    end
    
    subgraph "Semantic Analysis"
        sem["compiler/sem.nim\nOrchestration"]
        semexprs["compiler/semexprs.nim"]
        semstmts["compiler/semstmts.nim"]
        semtypes["compiler/semtypes.nim"]
    end
    
    subgraph "Code Generation"
        cgen["compiler/cgen.nim\nC backend"]
        extccomp["compiler/extccomp.nim\nExternal C compiler"]
    end
    
    subgraph "Support Infrastructure"
        msgs["compiler/msgs.nim\nError messages"]
        renderer["compiler/renderer.nim\nAST to text"]
        condsyms["compiler/condsyms.nim\nConditional symbols"]
    end
    
    main --> commands
    commands --> options
    main --> parser
    parser --> lexer
    parser --> sem
    sem --> semexprs
    sem --> semstmts
    sem --> semtypes
    sem --> cgen
    cgen --> extccomp
```

**Key Compiler Files**

| File | Key Types/Functions | Purpose |
|------|---------------------|---------|
| main.nim | `commandCompileToC`, `commandCheck` | Main entry point, command dispatch |
| commands.nim | `processSwitch`, `TCmdLinePass` | Command-line argument processing |
| options.nim | `ConfigRef`, `TOptions`, `Command` | Compiler configuration and settings |
| lexer.nim | `Lexer`, `Token`, `TokType` | Lexical analysis, tokenization |
| parser.nim | `Parser`, `parseModule` | Syntax parsing to AST |
| msgs.nim | `TMsgKind`, `localError` | Error and warning messages |
| extccomp.nim | `callCCompiler`, `TInfoCC` | External C/C++ compiler integration |
| renderer.nim | `renderTree`, `TSrcGen` | AST rendering back to source |
| condsyms.nim | `defineSymbol`, `initDefines` | Conditional compilation symbols |

Sources: [compiler/main.nim:10-23](), [compiler/commands.nim:10-47](), [compiler/options.nim:1-456](), [compiler/lexer.nim:10-27](), [compiler/parser.nim:10-125](), [compiler/msgs.nim:1-24](), [compiler/extccomp.nim:10-61](), [compiler/renderer.nim:10-61](), [compiler/condsyms.nim:1-33]()

### Standard Library Directory (`lib/`)

The `lib/` directory contains Nim's standard library, organized into subdirectories based on functionality and platform dependencies. The `system.nim` module is implicitly imported into every Nim program.

**Standard Library Organization**

```mermaid
flowchart TD
    subgraph "Core Runtime"
        system["lib/system.nim\nImplicit imports, compiler magic\nException, RootObj, seq, string"]
        systemDir["lib/system/\nbasic_types, compilation, exceptions"]
    end
    
    subgraph "Pure Modules (Platform-Independent)"
        pure["lib/pure/"]
        pureAsync["asyncdispatch.nim\nEvent loop, Future, async/await"]
        pureOs["os.nim\nFile operations, path manipulation"]
        pureJson["json.nim"]
        pureMath["math.nim"]
    end
    
    subgraph "Standard Modules"
        std["lib/std/"]
        stdPaths["paths.nim"]
        stdFiles["files.nim"]
        stdDirs["dirs.nim"]
    end
    
    subgraph "Platform-Specific APIs"
        posix["lib/posix/\nPOSIX API bindings"]
        windows["lib/windows/\nwinlean.nim - Windows API"]
    end
    
    subgraph "JavaScript Backend"
        js["lib/js/"]
        jsre["jsre.nim\nRegExp"]
        jsfetch["lib/std/jsfetch.nim\nFetch API"]
        jsformdata["lib/std/jsformdata.nim\nFormData"]
        jsheaders["lib/std/jsheaders.nim\nHeaders"]
    end
    
    system --> systemDir
    system --> pure
    pure --> pureAsync
    pure --> pureOs
    pure --> pureJson
    pure --> pureMath
    
    pureOs --> std
    std --> stdPaths
    std --> stdFiles
    std --> stdDirs
    
    system --> posix
    system --> windows
    
    system --> js
    js --> jsre
    js --> jsfetch
    js --> jsformdata
    js --> jsheaders
```

**Key Standard Library Files**

| File | Key Symbols | Purpose |
|------|-------------|---------|
| system.nim | `Exception`, `seq`, `string`, `int`, `RootObj` | Core types, implicitly imported everywhere |
| pure/asyncdispatch.nim | `Future`, `async`, `await` | Async I/O framework with event loop |
| pure/os.nim | `joinPath`, `walkDir`, `removeFile` | OS abstraction, file operations |
| std/paths.nim | `Path` | Type-safe path handling |
| std/jsfetch.nim | `FetchOptions`, `fetch` | JavaScript Fetch API bindings |
| js/jsre.nim | `RegExp` | JavaScript regular expressions |
| std/jsformdata.nim | `FormData`, `newFormData` | JavaScript FormData API |
| std/jsheaders.nim | `Headers`, `newHeaders` | JavaScript Headers API |

**Module Dependencies Note**

Some modules like `md5` and `sha1` have been deprecated and moved to external Nimble packages (e.g., `checksums` package). Current code references these but recommends using `nimble install checksums` instead.

Sources: [lib/system.nim:11-50](), [lib/std/jsfetch.nim:1-16](), [lib/js/jsre.nim:1-8](), [lib/std/jsformdata.nim:1-8](), [lib/std/jsheaders.nim:1-8](), [lib/std/sha1.nim:30-30](), [changelog.md:26-26]()

### Tools Directory (`tools/`)

The `tools/` directory contains development and build utilities. Most tools are built via the `koch` build system and placed in the `bin/` directory.

**Tools and Build Utilities**

```mermaid
flowchart TD
    subgraph "Build System"
        koch["koch.nim\nMain build orchestrator\nkochExec, kochExecFold"]
        kochdocs["tools/kochdocs.nim\nbuildDocs, gaCode, nimExe"]
    end
    
    subgraph "External Tool Sources (in dist/)"
        nimble["dist/nimble/\nPackage manager\nNimbleStableCommit"]
        atlas["dist/atlas/\nDependency resolver\nAtlasStableCommit"]
        checksums["dist/checksums/\nsha1, checksums\nChecksumsStableCommit"]
        nimsuggest["nimsuggest/\nIDE support tool"]
    end
    
    subgraph "Built Tools (output to bin/)"
        binNimgrep["bin/nimgrep\nCode search"]
        binNimpretty["bin/nimpretty\nCode formatter"]
        binTestament["bin/testament\nTest runner"]
        binNimble["bin/nimble"]
        binAtlas["bin/atlas"]
        binNimsuggest["bin/nimsuggest"]
    end
    
    koch --> kochdocs
    koch --> nimble
    koch --> atlas
    koch --> checksums
    koch --> nimsuggest
    
    koch --> binNimgrep
    koch --> binNimpretty
    koch --> binTestament
    
    nimble --> binNimble
    atlas --> binAtlas
    nimsuggest --> binNimsuggest
```

**Key Tool Files and Functions**

| File | Key Symbols | Purpose |
|------|-------------|---------|
| koch.nim | `boot`, `tools`, `docs`, `tests`, `runCI` | Main build system orchestration |
| kochdocs.nim | `buildDocs`, `nimExe`, `findNim` | Documentation generation |
| - | `bundleNimbleExe`, `bundleAtlasExe` | External tool building |
| - | `NimbleStableCommit`, `AtlasStableCommit` | Pinned dependency versions |

**Build Tool Constants**

The build system uses stable commit hashes for reproducible builds:
- `NimbleStableCommit`: Version-locked Nimble package manager
- `AtlasStableCommit`: Version-locked Atlas dependency resolver  
- `ChecksumsStableCommit`: Version-locked checksums library

Sources: [koch.nim:12-22](), [koch.nim:113-120](), [koch.nim:163-195](), [tools/kochdocs.nim:1-72]()

### Documentation Directory

The `doc/` directory contains the documentation for Nim, written in Markdown format:

```mermaid
flowchart TD
    subgraph "doc/ Directory"
        manuals["manual.md, lib.md\n(Core documentation)"]
        tutorials["tut1.md, tut2.md, tut3.md\n(Tutorials)"]
        apis["apis/\n(API documentation)"]
        html["html/\n(Generated HTML)"]
        nep["nep/\n(Nim Enhancement Proposals)"]
        intern["intern.md\n(Internals documentation)"]
        koch["koch.md\n(Koch tool documentation)"]
    end

    manuals --> |"Generated with"| htmlDocs["HTML documentation"]
    tutorials --> |"Generated with"| htmlDocs
    apis --> |"Generated with"| htmlDocs
    intern --> |"Generated with"| htmlDocs
    koch --> |"Generated with"| htmlDocs
```

Sources: [doc/readme.txt:1-7](), [tools/kochdocs.nim:114-123](), [koch.nim:10-10]()

### Tests Directory

The `tests/` directory contains test suites for Nim and its standard library:

```mermaid
flowchart LR
    subgraph "tests/ Directory"
        testament["testament/\n(Test runner)"]
        compiler["compiler/\n(Compiler tests)"]
        stdlib["stdlib/\n(Standard library tests)"]
        misc["misc/\n(Miscellaneous tests)"]
        js["js/\n(JavaScript backend tests)"]
        nimsuggest["nimsuggest/\n(Nimsuggest tests)"]
    end

    testament --> |"Runs"| compiler
    testament --> |"Runs"| stdlib
    testament --> |"Runs"| misc
    testament --> |"Runs"| js
    testament --> |"Runs"| nimsuggest
```

Sources: [koch.nim:103-104](), [koch.nim:488-494]()

## Build System (Koch)

The Nim repository uses `koch.nim` as its build orchestrator. Koch provides commands for bootstrapping, testing, documentation generation, and packaging.

**Koch Build Pipeline**

```mermaid
flowchart TD
    subgraph "Bootstrap Process"
        findNim["findStartNim\nLocate initial compiler"]
        nim1["nim1.exe\nStage 1 bootstrap"]
        nim2["nim2.exe\nStage 2 build"]
        nim3["nim3.exe\nStage 3 verification"]
        verify["sameFileContent check\nIntegrity verification"]
        final["bin/nim\nFinal compiler"]
    end
    
    subgraph "Build Commands"
        boot["koch boot\n--skipIntegrityCheck option"]
        tools["koch tools\nbuildTools function"]
        docs["koch docs\nbuildDocs via kochdocs"]
        tests["koch tests\ntestament runner"]
        runCI["koch runCI\nCI pipeline"]
    end
    
    subgraph "Tool Building"
        nimsuggest["bundleNimsuggest"]
        nimgrep["nimgrep compilation"]
        nimpretty["bundleNimpretty"]
        testament["testament compilation"]
        nimDebug["nim_dbg\nDebug compiler"]
    end
    
    subgraph "Packaging"
        csource["koch csource\nGenerate C sources"]
        zip["koch zip\nZIP archive"]
        xz["koch xz\nTar.xz archive"]
        nsis["koch nsis\nWindows installer"]
    end
    
    findNim --> nim1
    nim1 --> nim2
    nim2 --> nim3
    nim3 --> verify
    verify --> final
    
    boot --> findNim
    tools --> nimsuggest
    tools --> nimgrep
    tools --> nimpretty
    tools --> testament
    tools --> nimDebug
    
    docs --> buildDocs["buildDocs\nGenerate HTML/PDF"]
    tests --> testamentExec["testament/testament.nim"]
    
    runCI --> boot
    runCI --> tools
    runCI --> tests
```

**Koch Command Reference**

| Command | Function | Purpose |
|---------|----------|---------|
| `boot` | `boot(args, skipIntegrityCheck)` | Three-stage compiler bootstrap with verification |
| `tools` | `buildTools(args)` | Build nimsuggest, nimgrep, nimpretty, testament, nim_dbg |
| `nimble` | `bundleNimbleExe(latest, args)` | Clone and build Nimble from `dist/nimble` |
| `atlas` | `bundleAtlasExe(latest, args)` | Clone and build Atlas from `dist/atlas` |
| `docs` | `buildDocs(gaCode)` | Generate documentation using `tools/kochdocs.nim` |
| `tests` | `tests(args)` | Run testament test suite with specified categories |
| `runCI` | `runCI(cmd)` | Execute full CI pipeline: boot, tools, tests |
| `csource` | `csource(args)` | Generate C source distribution |
| `zip`, `xz`, `nsis` | Various | Create distribution packages |

**Bootstrap Verification Process**

The `boot` command performs a three-stage bootstrap to ensure compiler integrity:
1. **Stage 1**: Use `findStartNim` to locate an existing compiler (or build from C sources)
2. **Stage 2**: Compile `compiler/nim.nim` with Stage 1 to produce `nim2.exe`
3. **Stage 3**: Compile `compiler/nim.nim` with Stage 2 to produce `nim3.exe`
4. **Verification**: Check that `nim2.exe` and `nim3.exe` are byte-identical
5. If verification passes, `nim2.exe` becomes `bin/nim`

The `--skipIntegrityCheck` flag reduces this to two iterations for faster development builds.

Sources: [koch.nim:56-111](), [koch.nim:314-402](), [koch.nim:247-266](), [koch.nim:590-651]()

## Distribution and Dependencies (`dist/`)

The `dist/` directory contains external dependencies that are cloned and built as needed. These are managed via stable commit hashes for reproducible builds.

**Distribution Directory Structure**

```mermaid
flowchart TD
    subgraph "External Dependencies (dist/)"
        nimble["dist/nimble/\nPackage manager\nNimbleStableCommit: 9207e8b"]
        atlas["dist/atlas/\nDependency resolver\nAtlasStableCommit: 26cecf4"]
        checksums["dist/checksums/\nHashing utilities\nChecksumsStableCommit: 0b8e463"]
        sat["dist/atlas/dist/sat/\nSAT solver for Atlas\nSatStableCommit: faf1617"]
        nimony["dist/nimony/\nExperimental compiler\nNimonyStableCommit: 1dbabac"]
    end
    
    subgraph "Optional Dependencies"
        libffi["dist/libffi/\nFFI support\ninstallDeps libffi"]
        tinyc["dist/tinyc/\nTiny C compiler"]
        c2nim["dist/c2nim/\nC to Nim converter"]
    end
    
    nimble --> bundleNimbleExe["koch nimble\nbundleNimbleExe"]
    atlas --> bundleAtlasExe["koch atlas\nbundleAtlasExe"]
    checksums --> bundleChecksums["bundleChecksums"]
    sat --> atlas
    
    libffi --> compileFFI["koch boot -d:nimHasLibFFI"]
    tinyc --> installTinyC["koch installdeps tinyc"]
```

**Dependency Version Constants**

| Constant | Commit Hash | Purpose |
|----------|-------------|---------|
| `NimbleStableCommit` | `9207e8b2bbdf66b5a4d1020214cff44d2d30df92` | Nimble 0.20.1 |
| `AtlasStableCommit` | `26cecf4d0cc038d5422fc1aa737eec9c8803a82b` | Atlas 0.9 |
| `ChecksumsStableCommit` | `0b8e46379c5bc1bf73d8b3011908389c60fb9b98` | Checksums 2.0.1 |
| `SatStableCommit` | `faf1617f44d7632ee9601ebc13887644925dcc01` | SAT solver for Atlas |
| `NimonyStableCommit` | `1dbabac403ae32e185ee4c29f006d04e04b50c6d` | Experimental Nimony |

**Dependency Functions**

- `bundleNimbleExe(latest, args)`: Clones `dist/nimble`, updates submodules, compiles to `bin/nimble`
- `bundleAtlasExe(latest, args)`: Clones `dist/atlas` and `dist/atlas/dist/sat`, compiles to `bin/atlas`
- `bundleChecksums(latest)`: Clones checksums library for use by nimsuggest and build tools
- `installDeps(dep, commit)`: Installs optional dependencies like `tinyc` or `libffi`

Sources: [koch.nim:12-22](), [koch.nim:163-189](), [koch.nim:298-312]()

## Compilation Cache and Distribution

The `nimcache/` and `dist/` directories serve special purposes:

- `nimcache/`: Stores temporary compilation files and cached code
- `dist/`: Contains external dependencies and distribution-related files

```mermaid
flowchart TD
    subgraph "Special Directories"
        nimcache["nimcache/\n(Compilation cache)"]
        dist["dist/\n(External dependencies)"]
    end
    
    nimcache --> |"Stores"| tempFiles["Temporary build files\nGenerated C code\nObject files"]
    dist --> |"Contains"| extDeps["External dependencies\nTinyC\nLibFFI\nNimble\nAtlas"]
```

Sources: [koch.nim:146-146](), [koch.nim:295-296](), [koch.nim:301-303]()

## Output Directories

### Compiled Binaries (`bin/`)

The `bin/` directory contains compiled executables produced by the build system:

| Executable | Built By | Purpose |
|------------|----------|---------|
| `nim` | `koch boot` | Main Nim compiler |
| `nim_dbg` | `koch tools` | Debug version of compiler with `--stacktrace`, `-d:debug` |
| `nimsuggest` | `koch tools` | IDE support tool for code completion and analysis |
| `nimgrep` | `koch tools` | Code search utility |
| `nimpretty` | `koch tools` | Code formatter |
| `testament` | `koch tools` | Test runner |
| `nimble` | `koch nimble` | Package manager |
| `atlas` | `koch atlas` | Dependency resolver |

Sources: [koch.nim:247-266](), [koch.nim:349-398]()

### Compilation Cache (`nimcache/`)

The `nimcache/` directory stores temporary compilation artifacts:

- Generated C/C++ source files
- Object files (`.o`, `.obj`)
- Intermediate build products
- JSON build instructions (when `--compileOnly` is used)

The cache location can be customized via `--nimcache` option or affected by build mode:
- Debug builds: `nimcache/d_<os>_<cpu>/`
- Release builds: `nimcache/r_<os>_<cpu>/`

Sources: [compiler/main.nim:38-47](), [koch.nim:353-354]()

## Web Directory

The `web/` directory contains files related to the Nim website and online documentation:

```mermaid
flowchart TD
    subgraph "web/ Directory"
        upload["upload/\n(Uploadable documentation)"]
        assets["assets/\n(Website assets)"]
        website["website/\n(Website source)"]
    end
    
    upload --> |"Contains"| docs["Generated documentation\nAPI reference\nTutorials"]
```

Sources: [tools/kochdocs.nim:22-23](), [koch.nim:470-474]()

## Summary

The Nim repository is organized into several directories, each with a specific purpose. The main directories include:

1. `compiler/`: Contains the Nim compiler source code
2. `lib/`: Houses the standard library modules
3. `tools/`: Contains build tools and utilities
4. `doc/`: Contains documentation in Markdown format
5. `tests/`: Contains test suites
6. `bin/`: Stores compiled binaries
7. `nimcache/`: Used for temporary compilation files
8. `dist/`: Contains external dependencies
9. `web/`: Contains website and documentation files
10. `pkgs/`: Houses official packages

This structure facilitates the development, testing, and distribution of the Nim programming language and its ecosystem.

---

# Page: Compiler

# Compiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)
- [compiler/ast.nim](compiler/ast.nim)
- [compiler/cbuilderbase.nim](compiler/cbuilderbase.nim)
- [compiler/cbuilderdecls.nim](compiler/cbuilderdecls.nim)
- [compiler/cbuilderexprs.nim](compiler/cbuilderexprs.nim)
- [compiler/cbuilderstmts.nim](compiler/cbuilderstmts.nim)
- [compiler/ccgcalls.nim](compiler/ccgcalls.nim)
- [compiler/ccgexprs.nim](compiler/ccgexprs.nim)
- [compiler/ccgliterals.nim](compiler/ccgliterals.nim)
- [compiler/ccgreset.nim](compiler/ccgreset.nim)
- [compiler/ccgstmts.nim](compiler/ccgstmts.nim)
- [compiler/ccgthreadvars.nim](compiler/ccgthreadvars.nim)
- [compiler/ccgtrav.nim](compiler/ccgtrav.nim)
- [compiler/ccgtypes.nim](compiler/ccgtypes.nim)
- [compiler/ccgutils.nim](compiler/ccgutils.nim)
- [compiler/cgen.nim](compiler/cgen.nim)
- [compiler/cgendata.nim](compiler/cgendata.nim)
- [compiler/commands.nim](compiler/commands.nim)
- [compiler/condsyms.nim](compiler/condsyms.nim)
- [compiler/extccomp.nim](compiler/extccomp.nim)
- [compiler/jsgen.nim](compiler/jsgen.nim)
- [compiler/lexer.nim](compiler/lexer.nim)
- [compiler/main.nim](compiler/main.nim)
- [compiler/msgs.nim](compiler/msgs.nim)
- [compiler/options.nim](compiler/options.nim)
- [compiler/parser.nim](compiler/parser.nim)
- [compiler/pragmas.nim](compiler/pragmas.nim)
- [compiler/renderer.nim](compiler/renderer.nim)
- [compiler/sem.nim](compiler/sem.nim)
- [compiler/semcall.nim](compiler/semcall.nim)
- [compiler/semdata.nim](compiler/semdata.nim)
- [compiler/semexprs.nim](compiler/semexprs.nim)
- [compiler/semfold.nim](compiler/semfold.nim)
- [compiler/seminst.nim](compiler/seminst.nim)
- [compiler/semstmts.nim](compiler/semstmts.nim)
- [compiler/semtypes.nim](compiler/semtypes.nim)
- [compiler/semtypinst.nim](compiler/semtypinst.nim)
- [compiler/sigmatch.nim](compiler/sigmatch.nim)
- [compiler/types.nim](compiler/types.nim)
- [compiler/vm.nim](compiler/vm.nim)
- [compiler/vmdef.nim](compiler/vmdef.nim)
- [compiler/vmgen.nim](compiler/vmgen.nim)
- [compiler/wordrecg.nim](compiler/wordrecg.nim)
- [doc/advopt.txt](doc/advopt.txt)
- [doc/grammar.txt](doc/grammar.txt)
- [lib/core/macros.nim](lib/core/macros.nim)
- [lib/system.nim](lib/system.nim)
- [lib/system/jssys.nim](lib/system/jssys.nim)
- [tests/generics/taliashijack.nim](tests/generics/taliashijack.nim)
- [tests/pragmas/tcustom_pragma.nim](tests/pragmas/tcustom_pragma.nim)
- [tests/vm/ttypedesc.nim](tests/vm/ttypedesc.nim)
- [tests/vm/tvmmisc.nim](tests/vm/tvmmisc.nim)

</details>



## Purpose and Scope

This page provides an architectural overview of the Nim compiler, describing its major subsystems, core data structures, and compilation pipeline. The Nim compiler transforms Nim source code into executable programs through multiple phases: lexical analysis, parsing, semantic checking, AST transformations, and code generation to various backends (C/C++, JavaScript, or VM bytecode).

For detailed information on specific subsystems, see:
- Frontend processing: [Compiler Architecture](#2.1) and [Frontend: Lexer and Parser](#2.2)
- Type checking and analysis: [Semantic Analysis](#2.3)
- High-level transformations: [AST Transformation](#2.4)
- Output generation: [Code Generation](#2.5)
- Standard library and runtime: [Standard Library](#3)
- Build system: [Build System and Tools](#4)

---

## Compiler Architecture Overview

The Nim compiler is a multi-pass, multi-backend compiler implemented primarily in Nim itself. It follows a traditional compiler architecture with distinct phases, but incorporates unique features like compile-time execution, macro expansion, and automatic memory management code injection.

### Overall Compilation Flow

```mermaid
graph TB
    Source["Source Files<br/>.nim files"]
    
    subgraph "Frontend Phase"
        Lexer["Lexer<br/>compiler/lexer.nim<br/>Tokenization"]
        Parser["Parser<br/>compiler/parser.nim<br/>Grammar application"]
        AST1["Abstract Syntax Tree<br/>PNode structures"]
    end
    
    subgraph "Semantic Phase"
        Sem["Semantic Checker<br/>compiler/sem.nim"]
        SemExprs["Expression Analysis<br/>compiler/semexprs.nim"]
        SemStmts["Statement Analysis<br/>compiler/semstmts.nim"]
        SemTypes["Type Analysis<br/>compiler/semtypes.nim"]
        Sigmatch["Overload Resolution<br/>compiler/sigmatch.nim"]
        SemPass2["Second Pass<br/>compiler/sempass2.nim<br/>Effects & data flow"]
        AST2["Typed AST<br/>PNode + PType + PSym"]
    end
    
    subgraph "Transformation Phase"
        Transf["AST Transformer<br/>compiler/transf.nim"]
        Lambda["Lambda Lifting<br/>compiler/lambdalifting.nim"]
        Inject["Destructor Injection<br/>compiler/injectdestructors.nim"]
        AST3["Transformed AST<br/>Ready for codegen"]
    end
    
    subgraph "Backend Phase"
        Backend{"Backend<br/>Selection"}
        CGen["C Generator<br/>compiler/cgen.nim"]
        JSGen["JS Generator<br/>compiler/jsgen.nim"]
        VMGen["VM Generator<br/>compiler/vmgen.nim"]
    end
    
    subgraph "Output"
        CCode["C/C++ Code<br/>.c/.cpp files"]
        JSCode["JavaScript<br/>.js files"]
        VMCode["VM Bytecode<br/>Compile-time execution"]
        ExtCC["External Compiler<br/>GCC/Clang/MSVC"]
        Binary["Executable"]
    end
    
    Source --> Lexer
    Lexer --> Parser
    Parser --> AST1
    
    AST1 --> Sem
    Sem --> SemExprs
    Sem --> SemStmts
    Sem --> SemTypes
    SemExprs --> Sigmatch
    SemTypes --> Sigmatch
    Sigmatch --> SemPass2
    SemPass2 --> AST2
    
    AST2 --> Transf
    Transf --> Lambda
    Transf --> Inject
    Lambda --> AST3
    Inject --> AST3
    
    AST3 --> Backend
    Backend -->|"--backend:c"| CGen
    Backend -->|"--backend:js"| JSGen
    Backend -->|nimvm| VMGen
    
    CGen --> CCode
    JSGen --> JSCode
    VMGen --> VMCode
    
    CCode --> ExtCC
    ExtCC --> Binary
```

**Sources:**
- [compiler/main.nim:1-200]()
- [compiler/sem.nim:1-100]()
- Diagram 2 from high-level architecture diagrams

---

## Core Data Structures

The compiler relies on three fundamental data structures that form the basis of all compilation phases.

### AST Representation (PNode)

```mermaid
graph TB
    PNode["PNode<br/>Core AST node type<br/>compiler/ast.nim"]
    
    subgraph "Node Properties"
        Kind["kind: TNodeKind<br/>nkIdent, nkCall, nkIntLit, etc."]
        Info["info: TLineInfo<br/>Source location"]
        Typ["typ: PType<br/>Type information (after sem)"]
        Flags["flags: TNodeFlags<br/>nfSem, nfDisabledOpenSym, etc."]
        Sons["sons: seq[PNode]<br/>Child nodes"]
    end
    
    subgraph "Specialized Fields"
        SymNode["sym: PSym<br/>For nkSym nodes"]
        IntVal["intVal: BiggestInt<br/>For literal nodes"]
        FloatVal["floatVal: BiggestFloat<br/>For float literals"]
        StrVal["strVal: string<br/>For string literals"]
        Ident["ident: PIdent<br/>For nkIdent nodes"]
    end
    
    PNode --> Kind
    PNode --> Info
    PNode --> Typ
    PNode --> Flags
    PNode --> Sons
    
    PNode -.->|"kind == nkSym"| SymNode
    PNode -.->|"kind in nkIntLiterals"| IntVal
    PNode -.->|"kind in nkFloatLiterals"| FloatVal
    PNode -.->|"kind in nkStrLiterals"| StrVal
    PNode -.->|"kind == nkIdent"| Ident
```

The `PNode` type represents syntax tree nodes and is defined in [compiler/ast.nim:800-850](). Each node has a `kind` field determining its structure, an `info` field for source location tracking, and optional type information (`typ`) filled during semantic analysis.

### Type Representation (PType)

```mermaid
graph TB
    PType["PType<br/>Type descriptor<br/>compiler/ast.nim"]
    
    subgraph "Type Properties"
        TKind["kind: TTypeKind<br/>tyInt, tyString, tyProc, tyObject, etc."]
        Size["size: BiggestInt<br/>Size in bytes"]
        Align["align: int16<br/>Alignment requirement"]
        Sym["sym: PSym<br/>Declaring symbol"]
        Owner["owner: PSym<br/>Owning module/type"]
        Sons["sons: seq[PType]<br/>Generic params, fields, etc."]
        N["n: PNode<br/>Additional type info"]
    end
    
    subgraph "Type Flags"
        Flags["flags: TTypeFlags<br/>tfHasMeta, tfHasOwned,<br/>tfRequiresInit, etc."]
    end
    
    subgraph "Type Relations"
        Base["Base type for ranges,<br/>element type for sequences"]
        GenericInst["Generic instantiation info"]
        CallConv["callConv: TCallingConvention<br/>For tyProc"]
    end
    
    PType --> TKind
    PType --> Size
    PType --> Align
    PType --> Sym
    PType --> Owner
    PType --> Sons
    PType --> N
    PType --> Flags
    
    Sons -.-> Base
    Sons -.-> GenericInst
    TKind -.-> CallConv
```

The `PType` type represents Nim's type system, defined in [compiler/ast.nim:1300-1400](). Types are organized hierarchically with `sons` for generic parameters and nested types. The `kind` field determines the type category, and `flags` track type properties like whether initialization is required.

### Symbol Table (PSym)

```mermaid
graph TB
    PSym["PSym<br/>Symbol descriptor<br/>compiler/ast.nim"]
    
    subgraph "Symbol Identity"
        Name["name: PIdent<br/>Symbol name"]
        Kind["kind: TSymKind<br/>skProc, skVar, skType,<br/>skModule, etc."]
        Magic["magic: TMagic<br/>Built-in magic operations"]
        Owner["owner: PSym<br/>Enclosing scope"]
    end
    
    subgraph "Symbol Properties"
        Typ["typ: PType<br/>Symbol's type"]
        Flags["flags: TSymFlags<br/>sfExported, sfUsed,<br/>sfCompilerProc, etc."]
        Info["info: TLineInfo<br/>Declaration location"]
        Options["options: TOptions<br/>Compilation options"]
    end
    
    subgraph "Code and Location"
        Ast["ast: PNode<br/>Implementation (for procs)<br/>or value (for consts)"]
        Loc["loc: TLoc<br/>Backend code location"]
        Position["position: int<br/>Field offset or enum ordinal"]
    end
    
    PSym --> Name
    PSym --> Kind
    PSym --> Magic
    PSym --> Owner
    PSym --> Typ
    PSym --> Flags
    PSym --> Info
    PSym --> Options
    PSym --> Ast
    PSym --> Loc
    PSym --> Position
```

The `PSym` type represents symbols (identifiers and their properties), defined in [compiler/ast.nim:600-750](). Symbols connect names to their meanings through `typ` (type), `kind` (role), and `owner` (scope). The `ast` field holds the implementation for procedures or the value for constants.

**Sources:**
- [compiler/ast.nim:1-250]()
- [compiler/ast.nim:600-900]()
- [compiler/ast.nim:1300-1500]()

---

## Compilation Phases

### Phase 1: Lexical Analysis and Parsing

```mermaid
graph LR
    Input["Source Text<br/>example.nim"]
    
    subgraph "Lexer"
        Stream["Character Stream"]
        Tokenize["getTok()<br/>getIdent()"]
        TokenStream["Token Stream<br/>TToken objects"]
    end
    
    subgraph "Parser"
        Grammar["Grammar Rules<br/>parseStmt()<br/>parseExpr()"]
        Build["AST Construction<br/>newNodeI()"]
        RawAST["Raw AST<br/>Untyped PNode tree"]
    end
    
    Input --> Stream
    Stream --> Tokenize
    Tokenize --> TokenStream
    TokenStream --> Grammar
    Grammar --> Build
    Build --> RawAST
```

The lexer ([compiler/lexer.nim]()) breaks source text into tokens, handling keywords, identifiers, operators, and literals. The parser ([compiler/parser.nim:1-100]()) applies Nim's grammar rules to construct an abstract syntax tree. Key parsing functions include:

- `parseStmt()` - Statement parsing
- `parseExpr()` - Expression parsing with precedence handling
- `parseTypeDesc()` - Type syntax parsing
- `parseProcExpr()` - Procedure definition parsing

The output is an untyped AST where nodes have no type information and identifiers are represented as `nkIdent` nodes rather than resolved symbols.

**Sources:**
- [compiler/lexer.nim:1-100]()
- [compiler/parser.nim:1-150]()
- [compiler/parser.nim:600-800]()

### Phase 2: Semantic Analysis

```mermaid
graph TB
    RawAST["Raw AST<br/>Untyped"]
    
    subgraph "Symbol Resolution"
        Lookup["Symbol Lookup<br/>compiler/lookups.nim<br/>searchInScopes()<br/>qualifiedLookUp()"]
        SymChoice["Symbol Choices<br/>nkOpenSymChoice for<br/>overloaded symbols"]
    end
    
    subgraph "Type Checking"
        SemExpr["Expression Semantics<br/>compiler/semexprs.nim<br/>semExpr()<br/>semExprWithType()"]
        SemTypes["Type Semantics<br/>compiler/semtypes.nim<br/>semTypeNode()"]
        Sigmatch["Overload Resolution<br/>compiler/sigmatch.nim<br/>resolveOverloads()<br/>typeRel()"]
        TypedAST["Typed AST<br/>PNode with PType<br/>and PSym"]
    end
    
    subgraph "Second Pass"
        Effects["Effect Tracking<br/>trackProc()"]
        DataFlow["Data Flow Analysis<br/>compiler/dfa.nim<br/>constructCfg()"]
        TypeBound["Type-Bound Ops<br/>createTypeBoundOps()"]
    end
    
    RawAST --> Lookup
    Lookup --> SymChoice
    SymChoice --> SemExpr
    SemExpr --> SemTypes
    SemTypes --> Sigmatch
    Sigmatch --> TypedAST
    
    TypedAST --> Effects
    TypedAST --> DataFlow
    TypedAST --> TypeBound
```

Semantic analysis transforms the raw AST into a fully typed and resolved tree through multiple sub-phases:

**Symbol Resolution**: The compiler resolves identifiers to their declarations using scope-based lookup ([compiler/lookups.nim:1-100]()). Overloaded symbols create `nkOpenSymChoice` or `nkClosedSymChoice` nodes for later resolution.

**Type Checking**: Expression semantics ([compiler/semexprs.nim:50-150]()) checks expressions recursively, resolving types and transforming `nkIdent` to `nkSym` nodes. Type analysis ([compiler/semtypes.nim:1-100]()) handles type declarations and constructs `PType` objects. Overload resolution ([compiler/sigmatch.nim:100-300]()) selects the correct overload based on argument types using `typeRel()` to compare types.

**Second Pass** ([compiler/sempass2.nim:1-100]()): Tracks side effects, exception handling, and GC safety. Performs data flow analysis to check variable initialization. Generates type-bound operations (`=destroy`, `=copy`, `=sink`) for memory management.

**Sources:**
- [compiler/sem.nim:1-200]()
- [compiler/semexprs.nim:1-150]()
- [compiler/semstmts.nim:1-100]()
- [compiler/semtypes.nim:1-150]()
- [compiler/sigmatch.nim:1-200]()

### Phase 3: AST Transformation

```mermaid
graph TB
    TypedAST["Typed AST<br/>After semantic analysis"]
    
    subgraph "Transformations"
        Transf["General Transform<br/>compiler/transf.nim<br/>transform()"]
        Lambda["Lambda Lifting<br/>compiler/lambdalifting.nim<br/>liftLambdas()"]
        Closure["Closure Iterators<br/>compiler/closureiters.nim<br/>lowerStmtListExprs()"]
        Inject["Destructor Injection<br/>compiler/injectdestructors.nim<br/>injectDestructorCalls()"]
    end
    
    subgraph "Transformations Detail"
        LambdaDesc["Convert closures to<br/>environment-passing<br/>top-level procs"]
        ClosureDesc["Transform iterators<br/>with yield into<br/>state machines"]
        InjectDesc["Insert =destroy, =copy,<br/>=sink calls for<br/>ARC/ORC memory mgmt"]
    end
    
    FinalAST["Transformed AST<br/>Ready for codegen"]
    
    TypedAST --> Transf
    Transf --> Lambda
    Transf --> Closure
    Transf --> Inject
    
    Lambda -.-> LambdaDesc
    Closure -.-> ClosureDesc
    Inject -.-> InjectDesc
    
    Lambda --> FinalAST
    Closure --> FinalAST
    Inject --> FinalAST
```

AST transformations convert high-level Nim constructs into simpler forms suitable for code generation:

**Lambda Lifting** ([compiler/lambdalifting.nim:1-100]()): Converts nested procedures with captured variables into top-level procedures that receive an environment parameter. Creates closure objects containing captured variables.

**Closure Iterators** ([compiler/closureiters.nim:1-100]()): Transforms iterators with `yield` statements into state machines. Each `yield` becomes a state, and the iterator maintains its position across calls.

**Destructor Injection** ([compiler/injectdestructors.nim:1-150]()): The most critical transformation for ARC/ORC memory management. Analyzes variable lifetimes and inserts calls to `=destroy`, `=copy`, and `=sink` operations. Optimizes moves when variables are last-read using data flow analysis. Manages scope-based resource cleanup.

**Sources:**
- [compiler/transf.nim:1-100]()
- [compiler/lambdalifting.nim:1-150]()
- [compiler/closureiters.nim:1-150]()
- [compiler/injectdestructors.nim:1-200]()

### Phase 4: Code Generation

```mermaid
graph TB
    TransformedAST["Transformed AST"]
    
    subgraph "Backend Selection"
        Backend{"Backend Type<br/>--backend flag"}
    end
    
    subgraph "C/C++ Backend"
        BModule["BModule<br/>Per-file context<br/>compiler/cgen.nim"]
        BProc["BProc<br/>Per-procedure context"]
        CCGExprs["Expression Gen<br/>compiler/ccgexprs.nim<br/>expr()"]
        CCGStmts["Statement Gen<br/>compiler/ccgstmts.nim<br/>genStmt()"]
        CCGTypes["Type Mapping<br/>compiler/ccgtypes.nim<br/>getTypeDesc()"]
        COutput["Generated C Code<br/>.c/.h files"]
    end
    
    subgraph "JavaScript Backend"
        JSGen["TJSGen Context<br/>compiler/jsgen.nim"]
        JSExpr["gen()<br/>genExpr()"]
        JSOutput["Generated JS<br/>.js files"]
    end
    
    subgraph "VM Backend"
        VMGen["Bytecode Gen<br/>compiler/vmgen.nim<br/>gen()"]
        VMCode["VM Bytecode<br/>TInstr sequence"]
        VM["VM Execution<br/>compiler/vm.nim<br/>rawExecute()"]
    end
    
    TransformedAST --> Backend
    Backend -->|"c/cpp"| BModule
    Backend -->|"js"| JSGen
    Backend -->|"nimvm"| VMGen
    
    BModule --> BProc
    BProc --> CCGExprs
    BProc --> CCGStmts
    BProc --> CCGTypes
    CCGExprs --> COutput
    CCGStmts --> COutput
    CCGTypes --> COutput
    
    JSGen --> JSExpr
    JSExpr --> JSOutput
    
    VMGen --> VMCode
    VMCode --> VM
```

The compiler supports three backend targets:

**C/C++ Backend** ([compiler/cgen.nim:1-200]()): The primary and most mature backend. Uses a two-level context system:
- `BModule` - Module-level state (type definitions, forward declarations)
- `BProc` - Procedure-level state (local variables, temporaries)

Key modules: [compiler/ccgexprs.nim]() for expressions, [compiler/ccgstmts.nim]() for statements, [compiler/ccgtypes.nim:1-150]() for type mapping. Generated C code is compiled by an external compiler via [compiler/extccomp.nim]().

**JavaScript Backend** ([compiler/jsgen.nim:1-200]()): Generates JavaScript directly. Uses `TJSGen` context and handles Nim-specific concepts like fat pointers (`etyBaseIndex` for var parameters) and the `Future` type for async operations.

**VM Backend** ([compiler/vmgen.nim:1-100](), [compiler/vm.nim:1-150]()): A register-based bytecode VM for compile-time execution. Enables constant folding, `static` blocks, and macro execution. The VM executes bytecode generated from the AST using a `rawExecute()` loop.

**Sources:**
- [compiler/cgen.nim:1-250]()
- [compiler/ccgexprs.nim:1-150]()
- [compiler/ccgstmts.nim:1-150]()
- [compiler/jsgen.nim:1-200]()
- [compiler/vmgen.nim:1-150]()
- [compiler/vm.nim:1-200]()

---

## Module Graph and Compilation

```mermaid
graph TB
    Main["Main Module<br/>Entry point"]
    
    subgraph "Module Graph"
        MG["ModuleGraph<br/>compiler/modulegraphs.nim<br/>Central compilation state"]
        Modules["modules: seq[PSym]<br/>All compiled modules"]
        Deps["importDeps: Table<br/>Import dependencies"]
        Backend["backend: RootRef<br/>Backend-specific state"]
    end
    
    subgraph "Module Processing"
        Importer["Module Import<br/>compiler/importer.nim<br/>importModule()"]
        Cache["IC Cache<br/>compiler/ic/<br/>Incremental compilation"]
        Process["processModule()<br/>Full compilation"]
    end
    
    subgraph "System Module"
        System["lib/system.nim<br/>Implicitly imported<br/>Fundamental types<br/>Compiler magic"]
    end
    
    Main --> MG
    MG --> Modules
    MG --> Deps
    MG --> Backend
    
    Modules --> Importer
    Importer --> Cache
    Importer --> Process
    
    System -.->|"Implicit import"| Process
```

The `ModuleGraph` ([compiler/modulegraphs.nim:1-100]()) manages the compilation of multiple modules and their dependencies. Every Nim module implicitly imports the system module ([lib/system.nim:1-50]()), which provides fundamental types (`int`, `string`, `seq`), operators, and compiler magic functions.

Module compilation uses the importer ([compiler/importer.nim]()) to resolve and load dependencies. The incremental compilation system ([compiler/ic/]()) caches compiled module information for faster recompilation.

**Sources:**
- [compiler/modulegraphs.nim:1-150]()
- [compiler/importer.nim]()
- [lib/system.nim:1-100]()
- [compiler/main.nim:1-150]()

---

## Configuration System

```mermaid
graph TB
    CLI["Command Line<br/>Arguments"]
    
    subgraph "Configuration"
        ConfigRef["ConfigRef<br/>compiler/options.nim<br/>Central configuration"]
        Options["options: TOptions<br/>Compile-time checks"]
        GlobalOpts["globalOptions: TGlobalOptions<br/>Output type, linking"]
        Backend["backend: TBackend<br/>c/cpp/js/vm"]
        Target["target: Target<br/>OS and CPU"]
        Symbols["symbols: StringTableRef<br/>Conditional compilation"]
    end
    
    subgraph "Processing"
        Commands["Command Processing<br/>compiler/commands.nim<br/>processSwitch()"]
        ConditionalSyms["Conditional Symbols<br/>compiler/condsyms.nim<br/>defined(), declared()"]
    end
    
    subgraph "Pragmas and Features"
        Pragmas["Pragma Processing<br/>compiler/pragmas.nim<br/>--experimental, --legacy"]
        Features["Feature Flags<br/>legacyFeatures<br/>experimentalFeatures"]
    end
    
    CLI --> Commands
    Commands --> ConfigRef
    ConfigRef --> Options
    ConfigRef --> GlobalOpts
    ConfigRef --> Backend
    ConfigRef --> Target
    ConfigRef --> Symbols
    
    Symbols --> ConditionalSyms
    Commands --> Pragmas
    Pragmas --> Features
```

The compiler's behavior is controlled through `ConfigRef` ([compiler/options.nim:1-200]()), which stores:

- **Compilation Options** (`TOptions`): Runtime checks (bounds, overflow, nil), optimizations, tracing
- **Global Options** (`TGlobalOptions`): Output type (executable, library), linking mode, debug info
- **Backend Selection** (`TBackend`): Target language (C, C++, JavaScript, VM)
- **Target Platform** (`Target`): Operating system and CPU architecture
- **Conditional Symbols**: Defined symbols for conditional compilation

Command-line arguments are processed by [compiler/commands.nim]() and stored in the configuration. The pragma system ([compiler/pragmas.nim:1-100]()) handles compile-time directives like `{.experimental.}` and `{.push.}` that modify compilation settings.

**Sources:**
- [compiler/options.nim:1-300]()
- [compiler/commands.nim:1-200]()
- [compiler/condsyms.nim]()
- [compiler/pragmas.nim:1-150]()

---

## Integration with Standard Library

```mermaid
graph TB
    Compiler["Compiler"]
    
    subgraph "System Module"
        System["lib/system.nim<br/>Fundamental operations"]
        Magic["Compiler Magic<br/>{.magic: 'Name'.}<br/>Built-in implementations"]
        TypeBound["Type-Bound Ops<br/>=destroy, =copy, =sink"]
    end
    
    subgraph "Core Libraries"
        Macros["lib/core/macros.nim<br/>AST manipulation<br/>in user code"]
        TypeInfo["Type Information<br/>RTTI for generics"]
    end
    
    subgraph "Compiler Integration"
        MagicSys["compiler/magicsys.nim<br/>Magic symbol resolution"]
        SemPass2["compiler/sempass2.nim<br/>Generate type-bound ops"]
        VMBridge["VM Integration<br/>Execute user macros"]
    end
    
    Compiler --> Magic
    Magic --> System
    System --> TypeBound
    
    Compiler --> MagicSys
    MagicSys --> System
    
    SemPass2 --> TypeBound
    
    Macros --> VMBridge
    VMBridge --> Compiler
    
    System --> TypeInfo
```

The compiler and standard library are tightly integrated:

**System Module**: The compiler recognizes "magic" procedures in [lib/system.nim]() (marked with `{.magic: "MagicName".}`) and provides special implementations. Examples include arithmetic operators, array access, and memory management operations.

**Type-Bound Operations**: The compiler automatically generates `=destroy`, `=copy`, and `=sink` operations for types requiring memory management ([compiler/sempass2.nim:150-250]()). These integrate with the system module's memory management infrastructure.

**Macro System**: User-defined macros ([lib/core/macros.nim]()) execute at compile time in the VM, manipulating the AST before code generation. The compiler provides access to type information and symbol resolution.

**Sources:**
- [lib/system.nim:1-150]()
- [compiler/magicsys.nim]()
- [compiler/sempass2.nim:1-200]()
- [lib/core/macros.nim:1-100]()

---

# Page: Compiler Architecture

# Compiler Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)
- [compiler/ast.nim](compiler/ast.nim)
- [compiler/cbuilderbase.nim](compiler/cbuilderbase.nim)
- [compiler/cbuilderdecls.nim](compiler/cbuilderdecls.nim)
- [compiler/cbuilderexprs.nim](compiler/cbuilderexprs.nim)
- [compiler/cbuilderstmts.nim](compiler/cbuilderstmts.nim)
- [compiler/ccgcalls.nim](compiler/ccgcalls.nim)
- [compiler/ccgexprs.nim](compiler/ccgexprs.nim)
- [compiler/ccgliterals.nim](compiler/ccgliterals.nim)
- [compiler/ccgreset.nim](compiler/ccgreset.nim)
- [compiler/ccgstmts.nim](compiler/ccgstmts.nim)
- [compiler/ccgthreadvars.nim](compiler/ccgthreadvars.nim)
- [compiler/ccgtrav.nim](compiler/ccgtrav.nim)
- [compiler/ccgtypes.nim](compiler/ccgtypes.nim)
- [compiler/ccgutils.nim](compiler/ccgutils.nim)
- [compiler/cgen.nim](compiler/cgen.nim)
- [compiler/cgendata.nim](compiler/cgendata.nim)
- [compiler/closureiters.nim](compiler/closureiters.nim)
- [compiler/commands.nim](compiler/commands.nim)
- [compiler/condsyms.nim](compiler/condsyms.nim)
- [compiler/extccomp.nim](compiler/extccomp.nim)
- [compiler/guards.nim](compiler/guards.nim)
- [compiler/lambdalifting.nim](compiler/lambdalifting.nim)
- [compiler/lexer.nim](compiler/lexer.nim)
- [compiler/lowerings.nim](compiler/lowerings.nim)
- [compiler/main.nim](compiler/main.nim)
- [compiler/msgs.nim](compiler/msgs.nim)
- [compiler/options.nim](compiler/options.nim)
- [compiler/parser.nim](compiler/parser.nim)
- [compiler/pragmas.nim](compiler/pragmas.nim)
- [compiler/renderer.nim](compiler/renderer.nim)
- [compiler/sem.nim](compiler/sem.nim)
- [compiler/semcall.nim](compiler/semcall.nim)
- [compiler/semdata.nim](compiler/semdata.nim)
- [compiler/semexprs.nim](compiler/semexprs.nim)
- [compiler/seminst.nim](compiler/seminst.nim)
- [compiler/semparallel.nim](compiler/semparallel.nim)
- [compiler/semstmts.nim](compiler/semstmts.nim)
- [compiler/semtypes.nim](compiler/semtypes.nim)
- [compiler/semtypinst.nim](compiler/semtypinst.nim)
- [compiler/sigmatch.nim](compiler/sigmatch.nim)
- [compiler/transf.nim](compiler/transf.nim)
- [compiler/types.nim](compiler/types.nim)
- [compiler/wordrecg.nim](compiler/wordrecg.nim)
- [doc/advopt.txt](doc/advopt.txt)
- [doc/grammar.txt](doc/grammar.txt)
- [lib/pure/concurrency/threadpool.nim](lib/pure/concurrency/threadpool.nim)
- [lib/system.nim](lib/system.nim)
- [lib/system/embedded.nim](lib/system/embedded.nim)
- [tests/async/t23602.nim](tests/async/t23602.nim)
- [tests/destructor/tuse_ownedref_after_move.nim](tests/destructor/tuse_ownedref_after_move.nim)
- [tests/iter/titer_issues.nim](tests/iter/titer_issues.nim)
- [tests/iter/tyieldintry.nim](tests/iter/tyieldintry.nim)

</details>



This document explains the Nim compiler's core design patterns, data structures, and module organization. For the compilation pipeline and phases, see page 1.1. For language semantics and type checking, see page 2.3.

## Overview

The Nim compiler is structured around three central data structures (`PNode`, `PSym`, `PType`) that represent the Abstract Syntax Tree, symbols, and types respectively. The compiler is organized into distinct module layers: frontend (lexing/parsing), semantic analysis, transformations, and code generation backends.

**Compiler Architecture - Module Layers**
```mermaid
flowchart TB
    subgraph "Frontend Layer"
        Lexer["compiler/lexer.nim<br/>Tokenization"]
        Parser["compiler/parser.nim<br/>Grammar parsing"]
    end
    
    subgraph "Semantic Analysis Layer"
        Sem["compiler/sem.nim<br/>Orchestration"]
        SemExprs["compiler/semexprs.nim<br/>Expression analysis"]
        SemStmts["compiler/semstmts.nim<br/>Statement analysis"]
        SemTypes["compiler/semtypes.nim<br/>Type analysis"]
        SigMatch["compiler/sigmatch.nim<br/>Overload resolution"]
    end
    
    subgraph "Transformation Layer"
        Transf["compiler/transf.nim<br/>AST transformation"]
        LambdaLifting["compiler/lambdalifting.nim<br/>Closure support"]
        InjectDestructors["compiler/injectdestructors.nim<br/>ARC/ORC"]
    end
    
    subgraph "Code Generation Layer"
        CGen["compiler/cgen.nim<br/>C backend orchestration"]
        CCGExprs["compiler/ccgexprs.nim<br/>C expression generation"]
        CCGStmts["compiler/ccgstmts.nim<br/>C statement generation"]
        JSGen["compiler/jsgen.nim<br/>JavaScript backend"]
        VM["compiler/vm.nim<br/>Compile-time execution"]
    end
    
    subgraph "Infrastructure"
        AST["compiler/ast.nim<br/>PNode, PSym, PType"]
        Types["compiler/types.nim<br/>Type operations"]
        Options["compiler/options.nim<br/>ConfigRef"]
        Msgs["compiler/msgs.nim<br/>Error reporting"]
    end
    
    Lexer --> Parser
    Parser --> Sem
    Sem --> SemExprs
    Sem --> SemStmts
    Sem --> SemTypes
    SemExprs --> SigMatch
    Sem --> Transf
    Transf --> LambdaLifting
    Transf --> InjectDestructors
    Transf --> CGen
    Transf --> JSGen
    Transf --> VM
    CGen --> CCGExprs
    CGen --> CCGStmts
    
    AST -.used by.-> Lexer
    AST -.used by.-> Parser
    AST -.used by.-> Sem
    AST -.used by.-> Transf
    AST -.used by.-> CGen
    Types -.used by.-> Sem
    Types -.used by.-> CGen
    Options -.used by.-> Lexer
    Options -.used by.-> Sem
    Options -.used by.-> CGen
    Msgs -.used by.-> Parser
    Msgs -.used by.-> Sem
```

Sources: [compiler/ast.nim:1-50](), [compiler/sem.nim:1-50](), [compiler/cgen.nim:1-50](), [compiler/jsgen.nim:1-30](), [compiler/options.nim:1-50]()


## Core Data Structures

The compiler's architecture centers on three interdependent data structures that form a graph representing the program being compiled.

**Core Data Structure Relationships**
```mermaid
classDiagram
    class PNode {
        +TNodeKind kind
        +PSym sym
        +PType typ
        +seq[PNode] sons
        +TLineInfo info
        +TNodeFlags flags
    }
    
    class PSym {
        +TSymKind kind
        +PIdent name
        +PType typ
        +PNode ast
        +PSym owner
        +TSymFlags flags
        +TLoc loc
        +TLineInfo info
    }
    
    class PType {
        +TTypeKind kind
        +seq[PType] sons
        +PNode n
        +PSym sym
        +PSym owner
        +TTypeFlags flags
        +int size
    }
    
    class TNodeKind {
        <<enumeration>>
        nkIdent
        nkSym
        nkIntLit..nkUInt64Lit
        nkCall
        nkIfStmt
        nkProcDef
        nkTypeSection
        +200 more variants
    }
    
    class TSymKind {
        <<enumeration>>
        skProc
        skFunc
        skVar
        skLet
        skConst
        skType
        skModule
        +20 more variants
    }
    
    class TTypeKind {
        <<enumeration>>
        tyInt, tyFloat, tyString
        tyArray, tyObject, tyTuple
        tyProc
        tyGenericInst
        tyGenericBody
        +50 more variants
    }
    
    PNode --> PNode : sons
    PNode --> PSym : sym
    PNode --> PType : typ
    PSym --> PType : typ
    PSym --> PNode : ast
    PSym --> PSym : owner
    PType --> PSym : sym
    PType --> PSym : owner
    PType --> PNode : n
    PType --> PType : sons
    PNode ..> TNodeKind
    PSym ..> TSymKind
    PType ..> TTypeKind
```

Sources: [compiler/ast.nim:294-329](), [compiler/ast.nim:420-609](), [compiler/ast.nim:177-271]()

### PNode - AST Nodes

`PNode` represents AST nodes and is defined in [compiler/ast.nim:294-329](). Each node has:

- `kind: TNodeKind` - One of ~200 node kinds (expressions, statements, literals, etc.)
- `sons: seq[PNode]` - Child nodes forming the tree structure
- `typ: PType` - Type annotation (populated during semantic analysis)
- `sym: PSym` - Associated symbol for `nkSym` nodes
- `info: TLineInfo` - Source location for error reporting
- `flags: TNodeFlags` - Node-specific flags (e.g., `nfSem` indicates semantic checking complete)

Common `TNodeKind` values include:
- Literals: `nkIntLit`, `nkStrLit`, `nkFloatLit`, `nkNilLit`
- Identifiers: `nkIdent` (before resolution), `nkSym` (after resolution)
- Expressions: `nkCall`, `nkInfix`, `nkDotExpr`, `nkBracketExpr`
- Statements: `nkIfStmt`, `nkWhileStmt`, `nkForStmt`, `nkReturnStmt`
- Definitions: `nkProcDef`, `nkFuncDef`, `nkTypeDef`, `nkVarSection`
- Sections: `nkStmtList`, `nkTypeSection`, `nkConstSection`

Sources: [compiler/ast.nim:294-329](), [compiler/nodekinds.nim]()

### PSym - Symbols

`PSym` represents named entities in the program, defined in [compiler/ast.nim:420-609](). Each symbol has:

- `kind: TSymKind` - Category of symbol (proc, var, type, module, etc.)
- `name: PIdent` - The symbol's identifier
- `typ: PType` - The symbol's type
- `owner: PSym` - Enclosing scope (module or proc)
- `ast: PNode` - Definition node (proc body, type def, const value)
- `loc: TLoc` - Code generation information (backend-specific name, storage location)
- `flags: TSymFlags` - Symbol properties (exported, imported, generic, etc.)

Symbol kinds (`TSymKind`) include:
- Routines: `skProc`, `skFunc`, `skMethod`, `skIterator`, `skMacro`, `skTemplate`
- Variables: `skVar`, `skLet`, `skConst`, `skResult`, `skParam`, `skForVar`
- Types: `skType`, `skGenericParam`
- Scopes: `skModule`, `skPackage`
- Special: `skField`, `skEnumField`, `skLabel`

Symbols are organized in scopes (symbol tables) and connected via the `owner` field to form a hierarchy.

Sources: [compiler/ast.nim:420-609](), [compiler/ast.nim:44-143]()

### PType - Types

`PType` represents type information, defined in [compiler/ast.nim:611-726](). Each type has:

- `kind: TTypeKind` - Category of type
- `sons: seq[PType]` - Component types (element type, parameter types, etc.)
- `n: PNode` - Additional structure (object fields, enum values, range bounds)
- `sym: PSym` - Defining symbol (for named types)
- `owner: PSym` - Module or type that owns this type
- `flags: TTypeFlags` - Type properties (has destructor, needs init, etc.)
- `size: int` - Size in bytes (computed during code generation)

Type kinds (`TTypeKind`) include:
- Primitives: `tyInt`, `tyInt8`..`tyInt64`, `tyFloat`, `tyFloat32`, `tyFloat64`, `tyChar`, `tyString`, `tyBool`
- Composites: `tyArray`, `tySequence`, `tySet`, `tyTuple`, `tyObject`, `tyEnum`
- Pointers: `tyPtr`, `tyRef`, `tyVar`, `tyLent`, `tySink`
- Routines: `tyProc` (calling convention, parameters, return type in `sons`)
- Generics: `tyGenericBody`, `tyGenericInst`, `tyGenericParam`, `tyGenericInvocation`
- Special: `tyTypeDesc`, `tyStatic`, `tyFromExpr`, `tyVoid`, `tyNil`, `tyUntyped`, `tyTyped`

For `tyObject`, the `n` field contains a `nkRecList` with field symbols. For `tyEnum`, it contains enum field symbols. For `tyProc`, `sons[0]` is the return type, and `sons[1..^1]` are parameter types.

Sources: [compiler/ast.nim:611-726](), [compiler/ast.nim:177-271](), [compiler/types.nim:1-50]()

### Type System Implementation

The type system operations are implemented in [compiler/types.nim](). Key operations include:

- `skipTypes(t: PType, flags: TTypeFlags): PType` - Skip type modifiers like `tyGenericInst`, `tyAlias`, `tyDistinct`
- `sameType(a, b: PType): bool` - Structural type equality
- `typeAllowed(t: PType, kind: TSymKind): PTypeAllowed` - Check if type is valid for symbol kind
- `firstOrd(t: PType): BiggestInt` / `lastOrd(t: PType): BiggestInt` - Ordinal type bounds
- `lengthOrd(t: PType): BiggestInt` - Number of values in ordinal type
- `elemType(t: PType): PType` - Element type of container
- `base(t: PType): PType` - Base type of object hierarchy

Sources: [compiler/types.nim:1-100]()

### Symbol Tables and Scopes

Symbol tables map identifier names to symbols (`PSym`). The compiler maintains a hierarchy of scopes, implemented using `TStrTable` (a string-keyed hash table) in [compiler/ast.nim:737-785]().

**Scope Hierarchy**
```mermaid
flowchart TD
    ModuleGraph["ModuleGraph<br/>(compiler/modulegraphs.nim)<br/>Project-wide state"] --> SystemModule["System Module<br/>PSym(kind=skModule)<br/>Implicitly imported"]
    ModuleGraph --> Module1["User Module<br/>PSym(kind=skModule)"]
    ModuleGraph --> Module2["Imported Module<br/>PSym(kind=skModule)"]
    
    Module1 --> ModuleScope["Module Scope<br/>TStrTable<br/>Top-level symbols"]
    ModuleScope --> GlobalProc["Global Proc<br/>PSym(kind=skProc)"]
    ModuleScope --> GlobalType["Global Type<br/>PSym(kind=skType)"]
    ModuleScope --> GlobalVar["Global Var<br/>PSym(kind=skVar)"]
    
    GlobalProc --> ProcScope["Procedure Scope<br/>TScope<br/>Local symbols"]
    ProcScope --> Param1["Parameter<br/>PSym(kind=skParam)"]
    ProcScope --> LocalVar["Local Variable<br/>PSym(kind=skVar)"]
    
    GlobalType --> ObjectFields["Object Type<br/>PType(kind=tyObject)"]
    ObjectFields --> Field1["Field<br/>PSym(kind=skField)"]
    ObjectFields --> Field2["Field<br/>PSym(kind=skField)"]
```

Each symbol has an `owner` field pointing to its enclosing scope:
- Module-level symbols have `owner` pointing to the module symbol
- Local variables have `owner` pointing to the procedure symbol
- Type fields have `owner` pointing to the type symbol

The `PContext` structure (in [compiler/semdata.nim]()) maintains the current scope stack during semantic analysis:
- `c.currentScope` - Current lexical scope
- `c.topLevelScope` - Module-level scope
- `c.importTable` - Imported symbols from other modules

Symbol lookup proceeds from innermost to outermost scope using `searchInScopes()` and `qualifiedLookup()` in [compiler/lookups.nim]().

Sources: [compiler/ast.nim:737-785](), [compiler/semdata.nim:1-100](), [compiler/lookups.nim](), [compiler/modulegraphs.nim]()

## Module Organization

The compiler codebase is organized into functional layers, with each module responsible for specific aspects of compilation.

### Frontend Modules

**Lexer** (`compiler/lexer.nim`): Tokenizes source code into a stream of tokens. Handles:
- Keywords, identifiers, operators
- Numeric and string literals
- Comments and documentation comments
- Indentation-based syntax tracking

**Parser** (`compiler/parser.nim`): Constructs AST from token stream. Implements:
- Recursive descent parsing
- Operator precedence handling
- Grammar rules from `doc/grammar.txt`
- Creation of `PNode` trees

Sources: [compiler/lexer.nim:1-100](), [compiler/parser.nim:1-100]()

### Semantic Analysis Modules

**Orchestration** (`compiler/sem.nim`): Main semantic checker that:
- Coordinates all semantic analysis phases
- Manages symbol table construction
- Handles imports and module loading
- Dispatches to specialized semantic analyzers

**Expression Analysis** (`compiler/semexprs.nim`): Handles expressions:
- `semExpr()` - Main expression checker
- `semExprWithType()` - Expression that must have a type
- Type inference and checking
- Operator overloading resolution
- Template/macro expansion

**Statement Analysis** (`compiler/semstmts.nim`): Handles statements:
- Control flow: `if`, `while`, `for`, `case`
- Variable declarations: `var`, `let`, `const`
- Procedure definitions
- Block and scope management

**Type Analysis** (`compiler/semtypes.nim`): Handles type expressions:
- Type definition checking (`type` sections)
- Generic type instantiation
- Type compatibility checking
- Object inheritance validation

**Overload Resolution** (`compiler/sigmatch.nim`): Resolves procedure calls:
- `matches()` - Check if arguments match parameters
- `paramTypesMatch()` - Type compatibility
- `TCandidate` - Represents a candidate match
- Generic parameter inference
- Implicit conversions

**Call Resolution** (`compiler/semcall.nim`): Handles procedure calls:
- Argument matching to parameters
- Named arguments and default values
- Method dispatch
- Integrates with `sigmatch.nim`

Sources: [compiler/sem.nim:1-50](), [compiler/semexprs.nim:1-50](), [compiler/semstmts.nim:1-50](), [compiler/semtypes.nim:1-50](), [compiler/sigmatch.nim:1-100](), [compiler/semcall.nim:1-50]()

### Transformation Modules

**Main Transformer** (`compiler/transf.nim`): AST transformation orchestration:
- Inlines iterators
- Constant folding
- Converts `continue` to `break`
- Method dispatcher generation
- Prepares AST for code generation

**Lambda Lifting** (`compiler/lambdalifting.nim`): Converts closures:
- Identifies captured variables
- Creates environment types
- Transforms nested procs to top-level with environment parameter
- Handles closure iterators

**Destructor Injection** (`compiler/injectdestructors.nim`): Memory management for ARC/ORC:
- Inserts `=destroy` calls at scope exits
- Implements move optimization (`=wasMoved`)
- Tracks object lifetimes
- Generates cleanup code

Sources: [compiler/transf.nim:1-50](), [compiler/lambdalifting.nim:1-50](), [compiler/injectdestructors.nim:1-100]()

### Code Generation Modules

**C Backend Orchestration** (`compiler/cgen.nim`): Main C code generator:
- `genProc()` - Generate C function
- `BModule` - Per-module code generation state
- `BProc` - Per-procedure code generation state
- Coordinates with specialized generators

**C Expression Generation** (`compiler/ccgexprs.nim`): Generates C expressions:
- `expr()` - Main expression generator
- Literal generation
- Operator translation
- Function call generation

**C Statement Generation** (`compiler/ccgstmts.nim`): Generates C statements:
- Control flow translation
- Variable declarations
- Assignment generation
- Memory management calls

**C Type Generation** (`compiler/ccgtypes.nim`): Generates C type declarations:
- Type name mangling
- Struct/union definitions
- Forward declarations
- Type descriptor generation

**JavaScript Backend** (`compiler/jsgen.nim`): Generates JavaScript:
- `TJSGen` - JavaScript generation context
- Expression and statement generation
- JavaScript-specific optimizations
- No external compiler needed

**Virtual Machine** (`compiler/vm.nim`): Compile-time execution:
- `rawExecute()` - Bytecode interpreter loop
- `TCtx` - VM execution context
- Evaluates `static` blocks
- Executes macros
- Constant folding

Sources: [compiler/cgen.nim:1-100](), [compiler/ccgexprs.nim:1-50](), [compiler/ccgstmts.nim:1-50](), [compiler/ccgtypes.nim:1-50](), [compiler/jsgen.nim:1-50](), [compiler/vm.nim:1-100]()

### Infrastructure Modules

**Configuration** (`compiler/options.nim`): Compiler settings:
- `ConfigRef` - Global configuration object
- `TOption` - Individual compiler options (bounds checks, optimizations, etc.)
- `TGlobalOption` - Project-wide settings
- Target platform and architecture
- GC mode selection

**Messages** (`compiler/msgs.nim`): Error reporting:
- `localError()`, `globalError()` - Report errors
- `message()` - Warnings and hints
- Source location tracking
- Error message formatting

**Line Info** (`compiler/lineinfos.nim`): Source location tracking:
- `TLineInfo` - File, line, column information
- File ID management
- Used throughout compiler for error messages

Sources: [compiler/options.nim:32-114](), [compiler/msgs.nim:1-100](), [compiler/lineinfos.nim]()

## Compilation Process Flow

The following diagram shows how a typical compilation process flows through the Nim compiler:

```mermaid
sequenceDiagram
    participant User
    participant Main as Main Command Handler
    participant Parser
    participant Sem as Semantic Analyzer
    participant TransformPhase as Transformation Phase
    participant CodeGen as Code Generator
    participant ExtCC as External C Compiler
    
    User->>Main: nim c file.nim
    Main->>Parser: Parse file.nim
    Parser->>Sem: Process AST
    Sem->>TransformPhase: Transform AST
    TransformPhase->>CodeGen: Generate target code
    CodeGen->>ExtCC: Compile C code
    ExtCC->>User: Return executable
```

The entry point for the compiler is in `main.nim`, which dispatches commands to the appropriate handlers.

Sources: [compiler/main.nim](), [compiler/commands.nim](), [compiler/passes.nim]()

## Error Handling

The compiler uses a sophisticated error handling system:

- **Error Messages**: Defined and emitted from `msgs.nim`
- **Line Information**: Tracking source locations for error reporting
- **Context-Sensitive Errors**: Providing detailed information about type mismatches

When an error is encountered, the compiler attempts to continue compilation to find more errors, making it more user-friendly.

Sources: [compiler/msgs.nim](), [compiler/lineinfos.nim]()

## Conclusion

The Nim compiler has a well-structured, multi-pass architecture that supports multiple target languages. Its modular design allows for easy extension and maintenance, while its robust type system and semantic analysis ensure type safety and correctness of Nim programs.

Understanding the compiler architecture is crucial for contributors who want to extend the compiler, fix bugs, or add new features to the Nim language.

---

# Page: Frontend: Lexer and Parser

# Frontend: Lexer and Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)
- [compiler/commands.nim](compiler/commands.nim)
- [compiler/condsyms.nim](compiler/condsyms.nim)
- [compiler/extccomp.nim](compiler/extccomp.nim)
- [compiler/lexer.nim](compiler/lexer.nim)
- [compiler/main.nim](compiler/main.nim)
- [compiler/msgs.nim](compiler/msgs.nim)
- [compiler/options.nim](compiler/options.nim)
- [compiler/parser.nim](compiler/parser.nim)
- [compiler/renderer.nim](compiler/renderer.nim)
- [doc/advopt.txt](doc/advopt.txt)
- [doc/grammar.txt](doc/grammar.txt)
- [lib/system.nim](lib/system.nim)

</details>



## Overview

This page documents the frontend phases of the Nim compiler: **lexical analysis** (tokenization) and **parsing**. These stages convert Nim source code text into an Abstract Syntax Tree (AST) that is used by subsequent compiler phases.

- **Lexical Analysis**: Breaks source text into tokens (keywords, identifiers, literals, operators, etc.)
- **Parsing**: Applies Nim's grammar to construct an initial AST from the token stream

The lexer is implemented in [compiler/lexer.nim]() and the parser in [compiler/parser.nim](). The formal grammar is documented in [doc/grammar.txt]().

For information about the AST data structures and overall compiler architecture, see [Compiler Architecture](#2.1). For semantic analysis that follows parsing, see [Semantic Analysis](#2.3).

---

## Lexical Analysis (Lexer)

### Lexer Architecture

The lexer transforms raw source code into a stream of tokens. It is implemented as a state machine that maintains buffering and position information.

**Core Data Structures**:

| Type | Purpose | Key Fields |
|------|---------|------------|
| `Lexer` | Lexer state machine | `fileIdx`, `indentAhead`, `currLineIndent`, `lex` (base lexer), `cache` (IdentCache), `config` |
| `Token` | Represents one lexical token | `tokType`, `indent`, `spacing`, `ident`, `iNumber`, `fNumber`, `literal`, `line`, `col` |
| `TokType` | Token type enumeration | 80+ token types from `tkInvalid` to `tkHideableEnd` |

```mermaid
graph TB
    Source["Source Code<br/>(string/file)"]
    Stream["PLLStream<br/>(llstream.nim)"]
    Lexer["Lexer Object<br/>(TBaseLexer + state)"]
    Token1["Token 1"]
    Token2["Token 2"]
    TokenN["Token N"]
    
    Source --> Stream
    Stream --> Lexer
    
    Lexer -->|"rawGetTok()"| Token1
    Lexer -->|"rawGetTok()"| Token2
    Lexer -->|"rawGetTok()"| TokenN
    
    subgraph "Lexer State"
        FileIdx["fileIdx: FileIndex"]
        Indent["indentAhead: int<br/>currLineIndent: int"]
        Cache["cache: IdentCache"]
        Config["config: ConfigRef"]
    end
    
    Lexer -.contains.- FileIdx
    Lexer -.contains.- Indent
    Lexer -.contains.- Cache
    Lexer -.contains.- Config
```

**Sources**: [compiler/lexer.nim:119-131](), [compiler/lexer.nim:100-117]()

### Token Types

Nim's lexer recognizes 80+ distinct token types, organized into several categories:

**Token Type Taxonomy**:

```mermaid
graph TB
    TokType["TokType Enum<br/>(tkInvalid..tkHideableEnd)"]
    
    Special["Special Tokens"]
    Keywords["Keywords<br/>(tokKeywordLow..tokKeywordHigh)"]
    Literals["Literal Tokens"]
    Operators["Operator Tokens"]
    Delimiters["Delimiter Tokens"]
    
    TokType --> Special
    TokType --> Keywords
    TokType --> Literals
    TokType --> Operators
    TokType --> Delimiters
    
    Special --> tkInvalid["tkInvalid"]
    Special --> tkEof["tkEof"]
    Special --> tkSymbol["tkSymbol"]
    Special --> tkComment["tkComment"]
    
    Keywords --> tkAddr["tkAddr (addr)"]
    Keywords --> tkAnd["tkAnd (and)"]
    Keywords --> tkProc["tkProc (proc)"]
    Keywords --> tkVar["tkVar (var)"]
    Keywords --> More["...40+ keywords..."]
    
    Literals --> IntLits["Integer Literals<br/>tkIntLit, tkInt8Lit, etc."]
    Literals --> FloatLits["Float Literals<br/>tkFloatLit, tkFloat32Lit, etc."]
    Literals --> StrLits["String Literals<br/>tkStrLit, tkRStrLit, tkTripleStrLit"]
    Literals --> tkCharLit["tkCharLit"]
    
    Operators --> tkOpr["tkOpr (general)"]
    Operators --> tkDot["tkDot (.)"]
    Operators --> tkDotDot["tkDotDot (..)"]
    Operators --> tkEquals["tkEquals (=)"]
    
    Delimiters --> tkParLe["tkParLe '('"]
    Delimiters --> tkParRi["tkParRi ')'"]
    Delimiters --> tkBracketLe["tkBracketLe '['"]
    Delimiters --> tkCurlyLe["tkCurlyLe '{'"]
    Delimiters --> tkComma["tkComma ','"]
    Delimiters --> tkSemiColon["tkSemiColon ';'"]
```

**Sources**: [compiler/lexer.nim:38-80]()

### Character Classification

The lexer uses predefined character sets to classify input:

| Character Set | Definition | Purpose |
|---------------|------------|---------|
| `SymChars` | `'a'..'z', 'A'..'Z', '0'..'9', '\x80'..'\xFF'` | Valid characters in symbols/identifiers |
| `SymStartChars` | `'a'..'z', 'A'..'Z', '\x80'..'\xFF'` | Valid first characters of symbols |
| `OpChars` | `'+', '-', '*', '/', '\\', '<', '>', '!', '?', '^', '.', '|', '=', '%', '&', '$', '@', '~', ':'` | Operator characters |
| `numChars` | `'0'..'9', 'a'..'z', 'A'..'Z'` | Characters in numeric literals (includes hex digits) |

**Sources**: [compiler/lexer.nim:28-33]()

### Tokenization Process

**High-Level Tokenization Flow**:

```mermaid
graph TB
    Start["openLexer()<br/>Initialize state"]
    Buffer["Buffer Management<br/>(TBaseLexer)"]
    ReadChar["Read next character"]
    Classify{"Classify<br/>character"}
    
    Start --> Buffer
    Buffer --> ReadChar
    ReadChar --> Classify
    
    Classify -->|"SymStartChars"| Symbol["Parse Symbol/Identifier<br/>getSymbol()"]
    Classify -->|"'0'..'9'"| Number["Parse Number<br/>getNumber()"]
    Classify -->|"' ', '\t'"| Whitespace["Handle Whitespace<br/>Track spacing/indent"]
    Classify -->|"'\n', '\r'"| Newline["Handle Newline<br/>Increment line counter"]
    Classify -->|"OpChars"| Operator["Parse Operator<br/>getTok()"]
    Classify -->|"'\"', '\''"| String["Parse String/Char<br/>getString()"]
    Classify -->|"'#'"| Comment["Parse Comment<br/>skipComment()"]
    Classify -->|"Delimiters"| Delimiter["Return Delimiter Token"]
    
    Symbol --> CheckKeyword{"Is Keyword?"}
    CheckKeyword -->|Yes| Keyword["Return Keyword Token<br/>(tkAddr, tkProc, etc.)"]
    CheckKeyword -->|No| Ident["Return tkSymbol<br/>Store PIdent"]
    
    Number --> NumToken["Return Number Token<br/>(tkIntLit, tkFloatLit, etc.)"]
    String --> StrToken["Return String Token<br/>(tkStrLit, tkCharLit, etc.)"]
    Comment --> CommentToken["Return tkComment"]
    Operator --> OpToken["Return tkOpr or specific<br/>(tkDot, tkEquals, etc.)"]
    Whitespace --> TrackSpacing["Update Token.spacing"]
    Newline --> UpdatePos["Update lineNumber,<br/>lineStart"]
    Delimiter --> DelimToken["Return Delimiter Token<br/>(tkParLe, tkComma, etc.)"]
    
    Keyword --> Token["Token Object"]
    Ident --> Token
    NumToken --> Token
    StrToken --> Token
    CommentToken --> Token
    OpToken --> Token
    TrackSpacing --> ReadChar
    UpdatePos --> ReadChar
    DelimToken --> Token
    
    Token --> NextTok{"More input?"}
    NextTok -->|Yes| ReadChar
    NextTok -->|No| EOF["Return tkEof"]
```

**Key Lexer Functions**:

- **`openLexer(lex, fileIdx, inputStream, cache, config)`** [compiler/lexer.nim:178-186](): Initializes lexer state
- **`rawGetTok(lex, tok)`** [compiler/lexer.nim](): Main tokenization function, fills the `tok` object
- **`getLineInfo(lex, tok)`** [compiler/lexer.nim:133-139](): Extracts line information from a token
- **`closeLexer(lex)`**: Cleans up lexer resources

**Sources**: [compiler/lexer.nim:178-186](), [compiler/lexer.nim:28-33]()

### Indentation Tracking

Nim is indentation-sensitive. The lexer tracks indentation to support the parser:

- **`Token.indent`**: Indentation level of the token (-1 if not preceded by newline)
- **`Lexer.currLineIndent`**: Current line's indentation level
- **`Lexer.indentAhead`**: Look-ahead indentation for comment handling
- **`Token.spacing`**: Set of `TokenSpacing` flags (`tsLeading`, `tsTrailing`, `tsEof`) indicating whitespace around token

**Sources**: [compiler/lexer.nim:97-99](), [compiler/lexer.nim:104-106]()

---

## Parsing

### Parser Architecture

The parser consumes tokens from the lexer and constructs an Abstract Syntax Tree (AST) according to Nim's grammar.

**Parser State**:

```mermaid
graph TB
    Parser["Parser Object"]
    
    subgraph "Parser State"
        Indent["currInd: int<br/>(current indentation level)"]
        FirstTok["firstTok: bool<br/>(first token read?)"]
        Progress["hasProgress: bool<br/>(progress tracking)"]
        Lexer["lex: Lexer<br/>(tokenizer)"]
        CurrTok["tok: Token<br/>(current token)"]
        Pragma["inPragma: int<br/>(pragma nesting)"]
        SemiStmt["inSemiStmtList: int<br/>(semicolon stmt list)"]
        EmptyNode["emptyNode: PNode"]
    end
    
    Parser --> Indent
    Parser --> FirstTok
    Parser --> Progress
    Parser --> Lexer
    Parser --> CurrTok
    Parser --> Pragma
    Parser --> SemiStmt
    Parser --> EmptyNode
    
    Lexer -->|"provides"| Tokens["Token Stream"]
    CurrTok -->|"updated by"| getTok["getTok()"]
    getTok -->|"calls"| Lexer
```

**Sources**: [compiler/parser.nim:69-84]()

### Grammar Overview

Nim's grammar is formally documented in [doc/grammar.txt](). The parser implements this grammar through recursive descent parsing.

**Top-Level Grammar Structure**:

| Construct | Grammar Rule | Parser Function |
|-----------|--------------|-----------------|
| Module | `module = complexOrSimpleStmt ^* (';' / IND{=})` | Entry point |
| Expression | `expr = blockExpr / ifExpr / whenExpr / caseStmt / forExpr / simpleExpr` | `parseExpr()` |
| Statement | `stmt = (IND{>} complexOrSimpleStmt^+(IND{=} / ';') DED) / simpleStmt ^+ ';'` | `parseStmt()` |
| Type | `typeDesc = rawTypeDesc / typeDescExpr` | `parseTypeDesc()` |
| Symbol | `symbol = '`' ... '`' / IDENT / 'addr' / 'type' / 'static'` | `parseSymbol()` |

**Grammar Notation**:
- `^+`: One or more (with separator)
- `^*`: Zero or more (with separator)
- `IND{>}`: Increased indentation
- `IND{=}`: Same indentation
- `DED`: Dedentation
- `?`: Optional
- `/`: Alternative

**Sources**: [doc/grammar.txt:1-223](), [compiler/parser.nim:290-294]()

### Parsing Process

**High-Level Parsing Flow**:

```mermaid
graph TB
    Start["openParser()<br/>Initialize parser, open lexer"]
    GetFirst["getTok()<br/>Read first token"]
    
    Start --> GetFirst
    GetFirst --> ParseLoop
    
    subgraph "Main Parsing Loop"
        ParseLoop["Parse Loop"]
        CheckTok{"Check<br/>tok.tokType"}
        
        ParseLoop --> CheckTok
        
        CheckTok -->|"Keywords"| ParseKeyword["Parse Keyword Construct<br/>(proc, type, var, if, etc.)"]
        CheckTok -->|"Identifiers"| ParseIdent["parseSymbol()<br/>Parse identifier/call"]
        CheckTok -->|"Literals"| ParseLit["Parse Literal<br/>(numbers, strings)"]
        CheckTok -->|"Operators"| ParseOp["Parse Operator Expression"]
        CheckTok -->|"Delimiters"| ParseDelim["Parse Delimited Construct<br/>(par, bracket, curly)"]
        CheckTok -->|"tkEof"| Done["End of file"]
        
        ParseKeyword --> BuildNode["Build AST Node<br/>(newNodeP)"]
        ParseIdent --> BuildNode
        ParseLit --> BuildNode
        ParseOp --> BuildNode
        ParseDelim --> BuildNode
        
        BuildNode --> AddChildren["Add child nodes<br/>(recursive parsing)"]
        AddChildren --> NextToken["getTok()<br/>Advance to next token"]
        NextToken --> ParseLoop
    end
    
    Done --> Close["closeParser()<br/>Clean up"]
```

**Key Parsing Functions by Category**:

| Category | Function | Purpose |
|----------|----------|---------|
| **Initialization** | `openParser(p, fileIdx, stream, cache, config)` | Initialize parser state |
| | `closeParser(p)` | Clean up resources |
| | `getTok(p)` | Get next token from lexer |
| **Symbols** | `parseSymbol(p, mode)` | Parse identifiers/symbols |
| | `qualifiedIdent(p)` | Parse qualified identifier (`module.symbol`) |
| **Expressions** | `parseExpr(p)` | Parse any expression |
| | `simpleExpr(p, mode)` | Parse simple expressions (no block/if/when/case/for) |
| | `primary(p, mode)` | Parse primary expressions |
| **Statements** | `parseStmt(p)` | Parse statements |
| | `complexOrSimpleStmt(p)` | Parse complex or simple statement |
| | `parseBlock(p)` | Parse block statement |
| | `parseCase(p)` | Parse case statement |
| | `parseTry(p, isExpr)` | Parse try statement/expression |
| **Types** | `parseTypeDesc(p, fullExpr)` | Parse type descriptions |
| | `parseTypeDefValue(p)` | Parse type definition value |
| **Parameters** | `parseParamList(p, retColon)` | Parse parameter list |
| **Constructs** | `parsePar(p)` | Parse parenthesized construct |
| | `setOrTableConstr(p)` | Parse set/table constructor `{}` |
| | `parseCast(p)` | Parse cast expression |

**Sources**: [compiler/parser.nim:149-168](), [compiler/parser.nim:365-417](), [compiler/parser.nim:290-294]()

### Expression Parsing (Operator Precedence)

Nim uses precedence climbing to parse expressions with operators. Operators are grouped into 11 precedence levels (OP0 through OP10):

```mermaid
graph TB
    simpleExpr["simpleExpr<br/>(lowest precedence)"]
    arrowExpr["arrowExpr<br/>(OP0: ->, =>)"]
    assignExpr["assignExpr<br/>(OP1: =, +=, -=, etc.)"]
    orExpr["orExpr<br/>(OP2: or, xor)"]
    andExpr["andExpr<br/>(OP3: and)"]
    cmpExpr["cmpExpr<br/>(OP4: ==, <, >, etc.)"]
    sliceExpr["sliceExpr<br/>(OP5: ..)"]
    ampExpr["ampExpr<br/>(OP6: &)"]
    plusExpr["plusExpr<br/>(OP7: +, -, |, etc.)"]
    mulExpr["mulExpr<br/>(OP8: *, /, div, mod, etc.)"]
    dollarExpr["dollarExpr<br/>(OP9: $, %, etc.)"]
    primary["primary<br/>(OP10: ., ^, etc.)<br/>(highest precedence)"]
    
    simpleExpr --> arrowExpr
    arrowExpr --> assignExpr
    assignExpr --> orExpr
    orExpr --> andExpr
    andExpr --> cmpExpr
    cmpExpr --> sliceExpr
    sliceExpr --> ampExpr
    ampExpr --> plusExpr
    plusExpr --> mulExpr
    mulExpr --> dollarExpr
    dollarExpr --> primary
```

Each level parses operators at that precedence, then recursively calls the next higher precedence level.

**Grammar excerpt**:
```
simpleExpr = arrowExpr (OP0 optInd arrowExpr)* pragma?
arrowExpr = assignExpr (OP1 optInd assignExpr)*
assignExpr = orExpr (OP2 optInd orExpr)*
...
dollarExpr = primary (OP10 optInd primary)*
```

**Sources**: [doc/grammar.txt:14-24](), [compiler/parser.nim:333-343]()

### Indentation Handling

The parser validates and uses indentation information from tokens:

**Indentation Functions**:
- **`validInd(p)`** [compiler/parser.nim:196-197](): Checks if token indentation is valid (< 0 or > currInd)
- **`skipInd(p)`** [compiler/parser.nim:226-228](): Requires increased indentation
- **`optInd(p, n)`** [compiler/parser.nim:234-236](): Allows optional indentation, skips comments
- **`optPar(p)`** [compiler/parser.nim:230-232](): Allows optional parallel indentation

**Sources**: [compiler/parser.nim:196-236]()

---

## Token Stream to AST Transformation

### AST Node Creation

The parser creates AST nodes using factory functions that capture position information:

| Function | Purpose |
|----------|---------|
| `newNodeP(kind, p)` | Create new AST node of given kind |
| `newIntNodeP(kind, intVal, p)` | Create integer literal node |
| `newFloatNodeP(kind, floatVal, p)` | Create float literal node |
| `newStrNodeP(kind, strVal, p)` | Create string literal node |
| `newIdentNodeP(ident, p)` | Create identifier node |

All functions use `parLineInfo(p)` to capture the current token's source location.

**Sources**: [compiler/parser.nim:274-288]()

### Transformation Example

**Source to AST Flow**:

```mermaid
graph LR
    subgraph "Source Text"
        Src["proc add(x, y: int): int =<br/>  result = x + y"]
    end
    
    subgraph "Token Stream"
        T1["tkProc 'proc'"]
        T2["tkSymbol 'add'"]
        T3["tkParLe '('"]
        T4["tkSymbol 'x'"]
        T5["tkComma ','"]
        T6["tkSymbol 'y'"]
        T7["tkColon ':'"]
        T8["tkSymbol 'int'"]
        T9["tkParRi ')'"]
        T10["tkColon ':'"]
        T11["tkSymbol 'int'"]
        T12["tkEquals '='"]
        T13["...body tokens..."]
    end
    
    subgraph "AST"
        Root["nkProcDef"]
        Name["nkIdent 'add'"]
        Params["nkFormalParams"]
        RetType["nkIdent 'int'"]
        Param1["nkIdentDefs (x,y)"]
        Body["nkStmtList"]
        Assign["nkAsgn"]
    end
    
    Src -->|"Lexer"| T1
    T1 --> T2
    T2 --> T3
    T3 --> T4
    T4 --> T5
    T5 --> T6
    T6 --> T7
    T7 --> T8
    T8 --> T9
    T9 --> T10
    T10 --> T11
    T11 --> T12
    T12 --> T13
    
    T1 -->|"Parser"| Root
    T2 --> Name
    T3 --> Params
    T4 --> Param1
    T8 --> Param1
    T11 --> RetType
    T13 --> Body
    
    Root --> Name
    Root --> Params
    Params --> RetType
    Params --> Param1
    Root --> Body
    Body --> Assign
```

**Sources**: [compiler/parser.nim:274-288](), [compiler/parser.nim:259-261]()

---

## Error Handling

### Error Reporting

The parser uses messaging functions to report errors:

**Error Reporting Functions**:
- **`parMessage(p, msg, arg)`** [compiler/parser.nim:170-172](): Emit parser error message
- **`eat(p, tokType)`** [compiler/parser.nim:250-257](): Consume expected token or error
- **`expectIdent(p)`** [compiler/parser.nim:246-248](): Require identifier token
- **`expectIdentOrKeyw(p)`** [compiler/parser.nim:242-244](): Allow identifier or keyword

**Common Error Constants**:
```
errInvalidIndentation = "invalid indentation"
errIdentifierExpected = "identifier expected, but got '$1'"
errExprExpected = "expression expected, but found '$1'"
```

**Error Recovery**:
The parser attempts to continue after errors to report multiple issues. It uses:
- Empty node (`p.emptyNode`) for missing constructs
- Progress tracking (`p.hasProgress`) to prevent infinite loops
- Token advancement to skip invalid syntax

**Sources**: [compiler/parser.nim:170-180](), [compiler/parser.nim:221-224](), [compiler/parser.nim:250-257]()

### Lexer Error Handling

The lexer reports errors through the `ErrorHandler` callback:

```nim
ErrorHandler* = proc (conf: ConfigRef; info: TLineInfo; msg: TMsgKind; arg: string)
```

Errors include:
- Invalid characters
- Malformed numeric literals
- Unclosed string literals
- Invalid escape sequences

**Sources**: [compiler/lexer.nim:118]()

---

## Integration with Compiler Pipeline

The lexer and parser form the first stages of the compilation pipeline:

```mermaid
graph LR
    Source["Source Files<br/>(.nim)"]
    Lexer["Lexer<br/>(lexer.nim)"]
    Parser["Parser<br/>(parser.nim)"]
    AST["Raw AST<br/>(PNode tree)"]
    Sem["Semantic Analysis<br/>(see section 2.3)"]
    
    Source -->|"openLexer"| Lexer
    Lexer -->|"Token stream"| Parser
    Parser -->|"parseModule"| AST
    AST --> Sem
    
    style Lexer fill:#f9f9f9
    style Parser fill:#f9f9f9
```

**Entry Points**:
- **`openLexer(lex, fileIdx, inputStream, cache, config)`**: Initialize lexer for a file
- **`openParser(p, fileIdx, inputStream, cache, config)`**: Initialize parser (calls openLexer internally)
- Parser functions are called by the module loading system (see [compiler/modules.nim]())

The resulting AST is passed to semantic analysis passes for type checking and symbol resolution.

**Sources**: [compiler/parser.nim:149-164](), [compiler/lexer.nim:178-186](), [compiler/main.nim:208-220]()

---

# Page: Semantic Analysis

# Semantic Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/ast.nim](compiler/ast.nim)
- [compiler/dfa.nim](compiler/dfa.nim)
- [compiler/injectdestructors.nim](compiler/injectdestructors.nim)
- [compiler/liftdestructors.nim](compiler/liftdestructors.nim)
- [compiler/sem.nim](compiler/sem.nim)
- [compiler/semcall.nim](compiler/semcall.nim)
- [compiler/semdata.nim](compiler/semdata.nim)
- [compiler/semexprs.nim](compiler/semexprs.nim)
- [compiler/seminst.nim](compiler/seminst.nim)
- [compiler/sempass2.nim](compiler/sempass2.nim)
- [compiler/semstmts.nim](compiler/semstmts.nim)
- [compiler/semtypes.nim](compiler/semtypes.nim)
- [compiler/semtypinst.nim](compiler/semtypinst.nim)
- [compiler/sigmatch.nim](compiler/sigmatch.nim)
- [compiler/typeallowed.nim](compiler/typeallowed.nim)
- [compiler/types.nim](compiler/types.nim)
- [compiler/varpartitions.nim](compiler/varpartitions.nim)
- [tests/arc/tarcmisc.nim](tests/arc/tarcmisc.nim)
- [tests/arc/tmovebug.nim](tests/arc/tmovebug.nim)
- [tests/arc/topt_no_cursor.nim](tests/arc/topt_no_cursor.nim)
- [tests/arc/trtree.nim](tests/arc/trtree.nim)
- [tests/destructor/t7346.nim](tests/destructor/t7346.nim)
- [tests/destructor/tmove_objconstr.nim](tests/destructor/tmove_objconstr.nim)
- [tests/destructor/tobjfield_analysis.nim](tests/destructor/tobjfield_analysis.nim)
- [tests/destructor/tuse_result_prevents_sinks.nim](tests/destructor/tuse_result_prevents_sinks.nim)
- [tests/views/tcan_compile_nim.nim](tests/views/tcan_compile_nim.nim)
- [tests/views/tdont_mutate.nim](tests/views/tdont_mutate.nim)

</details>



Semantic analysis is the phase of the Nim compiler that analyzes the abstract syntax tree (AST) produced by the parser to verify semantic correctness of Nim code. This process includes type checking, symbol resolution, overload resolution, and more. This document explains how semantic analysis works in the Nim compiler, its components, and how it handles various language features.

For information about code generation after semantic analysis, see [Code Generation](#2.3).

## Position in the Compilation Pipeline

Semantic analysis comes after parsing and before code generation in the Nim compiler pipeline. It transforms the initial abstract syntax tree into a semantically verified and typed AST.

```mermaid
flowchart TD
    Source["Source Code"] --> Parser["Parser"]
    Parser --> AST["Abstract Syntax Tree"]
    AST --> SemAnalysis["Semantic Analysis"]
    SemAnalysis --> TypedAST["Typed AST"]
    TypedAST --> Transform["AST Transformations"]
    Transform --> CG["Code Generation"]
    CG --> Target["Target Code (C, JavaScript, etc.)"]
```

Sources: [compiler/sem.nim:36-44](), [compiler/semexprs.nim:10-11](), [compiler/semstmts.nim:10-11]()

## Components of the Semantic Analyzer

The semantic analyzer in Nim is implemented as several interrelated modules, each responsible for a specific aspect of semantic checking:

```mermaid
flowchart TD
    SemMain["sem.nim\nMain Semantic Module"] --> SemExprs["semexprs.nim\nExpression Analysis"]
    SemMain --> SemStmts["semstmts.nim\nStatement Analysis"]
    SemMain --> SemTypes["semtypes.nim\nType Analysis"]
    
    SemMain --> SigMatch["sigmatch.nim\nSignature Matching"]
    SemExprs --> SemCall["semcall.nim\nCall Resolution"]
    
    SemMain --> SemPass2["sempass2.nim\nSecond Pass Analysis"]
    SemPass2 --> EffectTracking["Effect Tracking"]
    SemPass2 --> VarInitChecks["Variable Initialization Checks"]
    SemPass2 --> InjectDest["injectdestructors.nim\nDestructor Injection"]
```

Sources: [compiler/sem.nim:11-21](), [compiler/sempass2.nim:27-45]()

## Semantic Analysis Process

### First Semantic Pass

The first pass of semantic analysis focuses on symbol resolution, type checking, and expression evaluation. It is performed by functions in `sem.nim`, `semexprs.nim`, `semstmts.nim`, and `semtypes.nim`.

Key functions in the first pass include:

| Function | Module | Purpose |
|----------|--------|---------|
| `semExpr` | semexprs.nim | Analyze expressions and assign types |
| `semExprWithType` | semexprs.nim | Analyze expressions with expected type |
| `semStmt` | semstmts.nim | Analyze statements |
| `semTypeNode` | semtypes.nim | Analyze type nodes |

Sources: [compiler/semexprs.nim:81-106](), [compiler/semstmts.nim:68-95](), [compiler/semtypes.nim:62-191]()

### Second Semantic Pass

The second pass of semantic analysis, implemented in `sempass2.nim`, focuses on effect tracking, variable initialization, and memory management:

```mermaid
flowchart TD
    SemPass2["sempass2.nim\nSecond Pass Analysis"] --> EffectTracking["Effect Tracking\n- Exception tracking\n- Side effect analysis"]
    SemPass2 --> VarInit["Variable Initialization Checks\n- Ensure variables are initialized before use"]
    SemPass2 --> LiftDestructors["liftdestructors.nim\n- Generate type-bound operators"]
    SemPass2 --> InjectDest["injectdestructors.nim\n- Insert destructor calls\n- Optimize copies to moves"]
```

Sources: [compiler/sempass2.nim:27-45](), [compiler/injectdestructors.nim:10-13]()

## Type System and Type Checking

Type checking is a core component of the semantic analysis in Nim. The type system is defined in `types.nim` and `ast.nim`, while type checking is performed in `semtypes.nim` and `sigmatch.nim`.

### Type Relation Hierarchy

Type relations determine compatibility between types:

```mermaid
flowchart TD
    isEqual["isEqual\nExact type match"] --> isSubtype["isSubtype\nOne type is subtype of another"]
    isSubtype --> isSubrange["isSubrange\nRange type to base type"]
    isSubrange --> isIntConv["isIntConv\nNumeric conversion between int types"]
    isIntConv --> isConvertible["isConvertible\nGeneral conversion possible"]
    isConvertible --> isNone["isNone\nNo relation/incompatible"]
```

Sources: [compiler/sigmatch.nim:36-50](), [compiler/types.nim:36-50]()

### Type Checking Process

Type checking involves:

1. Resolving type symbols in `semtype.nim`
2. Determining type compatibility in `sigmatch.nim`
3. Checking expression types in `semexprs.nim`
4. Enforcing type constraints

Here's how a simplified type checking flow works:

```mermaid
flowchart TD
    Expr["Expression Node"] --> SemExpr["semExpr/semExprWithType"]
    SemExpr --> TypeCheck["Type Checking"]
    TypeCheck --> |"Direct match"| Match["Types Match\nContinue"]
    TypeCheck --> |"Need conversion"| Convert["Insert Conversion\nCheck if legal"]
    TypeCheck --> |"Incompatible"| Error["Type Error"]
```

Sources: [compiler/semexprs.nim:81-106](), [compiler/sigmatch.nim:313-367]()

## Overload Resolution

Overload resolution selects the most appropriate procedure when multiple procedures with the same name are available. It's implemented in `sigmatch.nim` and used by `semcall.nim`.

### Candidate Selection Process

```mermaid
flowchart TD
    Find["Find all candidates\nwith matching name"] --> Filter["Filter by parameter count\nand constraints"]
    Filter --> Score["Score each candidate"]
    Score --> Rank["Rank by score\nRelation type, conversions, etc."]
    Rank --> |"Clear winner"| Select["Select best match"]
    Rank --> |"Ambiguous"| Error["Ambiguity error"]
```

Sources: [compiler/semcall.nim:105-143](), [compiler/sigmatch.nim:414-435]()

### Scoring System

Candidates are scored based on:

- Exact matches
- Generic matches
- Subtype matches
- Integer conversion matches
- General conversion matches
- Inheritance hierarchy depth

The candidate with the highest score is selected. If multiple candidates score equally, the compiler reports an ambiguity error.

Sources: [compiler/sigmatch.nim:44-92](), [compiler/sigmatch.nim:414-435]()

## Generic Instantiation

The Nim compiler handles generic types and procedures through instantiation. When a generic entity is used with specific type arguments, a specialized instance is created.

### Generic Instantiation Process

```mermaid
flowchart TD
    Detect["Detect generic usage\n(Type or procedure)"] --> Match["Match generic params\nto concrete types"]
    Match --> CheckConstraints["Check type constraints"]
    CheckConstraints --> |"Constraints satisfied"| Instantiate["Instantiate generic\nwith concrete types"]
    CheckConstraints --> |"Constraints violated"| Error["Type constraint error"]
    Instantiate --> Analyze["Analyze instantiated code"]
```

Sources: [compiler/semtypinst.nim:10-11](), [compiler/seminst.nim:10-11](), [compiler/sigmatch.nim:141-218]()

## Resource Management and Destructor Injection

Nim uses a sophisticated system for resource management, implemented in `injectdestructors.nim`. It automatically injects destructor calls and optimizes copies to moves when safe.

### Types of Injected Operations

| Operation | Purpose |
|-----------|---------|
| `=destroy` | Cleanup resources |
| `=copy` | Create a copy |
| `=sink` | Move an object |
| `=dup` | Create a deep copy |

Sources: [compiler/liftdestructors.nim:10-12](), [compiler/injectdestructors.nim:10-13]()

### Destructor Injection Process

```mermaid
flowchart TD
    Analyze["Analyze variable scope"] --> Track["Track variable usage\nand lifecycle"]
    Track --> Inject["Inject destructor calls\nat end of scope"]
    Track --> Optimize["Optimize copies to moves\nwhen variable won't be used again"]
    Track --> Check["Check for use-after-move errors"]
```

Sources: [compiler/injectdestructors.nim:83-187]()

## Data Flow Analysis

Data flow analysis is implemented in `dfa.nim` and is used for various semantic checks, particularly in the second pass.

```mermaid
flowchart TD
    Build["Build control flow graph"] --> Analyze["Analyze variable definitions\nand uses"]
    Analyze --> Check["Check for:\n- Uninitialized variables\n- Use after move\n- Unreachable code"]
```

Sources: [compiler/dfa.nim:10-23](), [compiler/dfa.nim:100-153]()

## Effect Tracking

Effect tracking monitors exceptions, side effects, and other runtime behaviors:

| Effect | Tracking |
|--------|----------|
| Exceptions | What exceptions a procedure might raise |
| Side effects | Whether a procedure has observable side effects |
| Memory safety | GC safety, thread safety, etc. |

Sources: [compiler/sempass2.nim:68-88]()

## Advanced Features

### Type Classes and Concepts

Nim supports ad-hoc polymorphism through type classes and concepts, which are verified during semantic analysis.

### Static Expressions

The compiler evaluates static expressions at compile time, implemented in `semfold.nim`.

### Template and Macro Expansion

Templates and macros are expanded during semantic analysis, with the resulting code going through the same semantic checks.

### Operator Overloading

Operator overloading is implemented as a special case of procedure overloading, with operators treated as procedures with special names.

## Conclusion

Semantic analysis in the Nim compiler ensures that programs are not just syntactically correct but also semantically valid. It involves type checking, overload resolution, generic instantiation, effect tracking, and resource management. This comprehensive analysis allows Nim to detect errors at compile time and optimize code based on semantic information.

Sources: [compiler/sem.nim](), [compiler/semexprs.nim](), [compiler/semstmts.nim](), [compiler/semtypes.nim](), [compiler/sigmatch.nim](), [compiler/sempass2.nim](), [compiler/injectdestructors.nim]()

---

# Page: Type Checking and Overload Resolution

# Type Checking and Overload Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/ast.nim](compiler/ast.nim)
- [compiler/sem.nim](compiler/sem.nim)
- [compiler/semcall.nim](compiler/semcall.nim)
- [compiler/semdata.nim](compiler/semdata.nim)
- [compiler/semexprs.nim](compiler/semexprs.nim)
- [compiler/seminst.nim](compiler/seminst.nim)
- [compiler/semstmts.nim](compiler/semstmts.nim)
- [compiler/semtypes.nim](compiler/semtypes.nim)
- [compiler/semtypinst.nim](compiler/semtypinst.nim)
- [compiler/sigmatch.nim](compiler/sigmatch.nim)
- [compiler/types.nim](compiler/types.nim)

</details>



Type checking and overload resolution are core components of Nim's semantic analysis phase. Type checking verifies that expressions and statements conform to type constraints, while overload resolution selects the appropriate procedure from multiple candidates based on argument types. This page covers the mechanics of type inference, signature matching, and the interplay between expressions, statements, and generic instantiation.

For information about effects analysis and data flow, see page 2.3.2. For detailed generic instantiation, see page 2.3.3.

## Overview

Type checking in Nim operates on the Abstract Syntax Tree (AST) after parsing, enriching nodes with type information and verifying semantic correctness. The process is handled primarily by `semexprs.nim` for expressions and `semstmts.nim` for statements, with `sigmatch.nim` providing overload resolution capabilities.

**Type Checking and Overload Resolution Process**

```mermaid
flowchart TD
    subgraph "Type Checking Pipeline"
        ParsedNode["Parsed AST Node<br/>(nkCall, nkIdent, etc.)"] --> CheckKind{"Node Kind?"}
        
        CheckKind --> |"nkCall/nkInfix"| CallAnalysis["semCall<br/>Call expression analysis"]
        CheckKind --> |"nkIdent"| SymLookup["qualifiedLookUp<br/>Symbol resolution"]
        CheckKind --> |"nkConv"| TypeConv["semConv<br/>Type conversion"]
        CheckKind --> |"Literal"| LiteralCheck["Type assignment<br/>setIntLitType, etc."]
        
        SymLookup --> |"Multiple symbols"| OverloadResolve["pickBestCandidate<br/>sigmatch.nim"]
        SymLookup --> |"Single symbol"| TypedNode["Typed Node<br/>with PType assigned"]
        
        CallAnalysis --> OverloadResolve
        OverloadResolve --> |"csMatch"| GenericCheck{"Generic?"}
        OverloadResolve --> |"csNoMatch"| TypeError["Type error<br/>presentFailedCandidates"]
        
        GenericCheck --> |"Yes"| InstantiateGeneric["generateInstance<br/>seminst.nim"]
        GenericCheck --> |"No"| TypedNode
        InstantiateGeneric --> TypedNode
        
        TypeConv --> TypedNode
        LiteralCheck --> TypedNode
    end
```

Sources: [compiler/semexprs.nim:1-63](), [compiler/semcall.nim:105-216](), [compiler/sigmatch.nim:105-218]()

## Core Type Checking Functions

Type checking is distributed across several key functions in `semexprs.nim` and `semstmts.nim`:

| Function | Module | Purpose |
|----------|--------|---------|
| `semExpr` | semexprs.nim | Main expression analysis entry point; dispatches based on node kind |
| `semExprWithType` | semexprs.nim | Ensures expression has valid type; derefs `var`/`lent` types |
| `semOperand` | semexprs.nim | Similar to `semExprWithType` but allows symbol choices for later resolution |
| `semStmt` | semstmts.nim | Statement-level semantic analysis; handles control flow, declarations |
| `semExprCheck` | semexprs.nim | Validates expression and reports detailed type errors |
| `semSymChoice` | semexprs.nim | Resolves `nkOpenSymChoice` or `nkClosedSymChoice` nodes |
| `semConv` | semexprs.nim | Handles explicit type conversions `T(expr)` |
| `semCast` | semexprs.nim | Handles unsafe type casts `cast[T](expr)` |

Sources: [compiler/semexprs.nim:51-112](), [compiler/semstmts.nim:10-40]()

## Overload Resolution via Signature Matching

When a call expression references an overloaded symbol (multiple procedures with the same name), the compiler uses `sigmatch.nim` to select the best match based on argument types. The central data structure is `TCandidate`, which tracks match quality.

**Overload Resolution Process**

```mermaid
flowchart TD
    subgraph "Overload Resolution in sigmatch.nim"
        CallNode["Call Node<br/>nkCall with arguments"] --> InitCandidates["pickBestCandidate<br/>Collect all overloads"]
        
        InitCandidates --> TypeBoundOps{"typeBoundOps<br/>feature enabled?"}
        TypeBoundOps --> |"Yes"| AddTypeBoundOps["addTypeBoundSymbols<br/>Add ops from argument types"]
        TypeBoundOps --> |"No"| IterateCandidates["Iterate candidates"]
        AddTypeBoundOps --> IterateCandidates
        
        IterateCandidates --> NextCandidate["Get next candidate<br/>PSym"]
        NextCandidate --> InitCandidate["initCandidate<br/>Create TCandidate"]
        InitCandidate --> Matches["matches<br/>Check each argument"]
        
        Matches --> ParamLoop["For each parameter"]
        ParamLoop --> TypeRel["typeRel<br/>Check type compatibility"]
        TypeRel --> |"isEqual"| IncExact["exactMatches++"]
        TypeRel --> |"isSubtype"| IncSubtype["subtypeMatches++"]
        TypeRel --> |"isConvertible"| IncConv["convMatches++"]
        TypeRel --> |"isNone"| SetNoMatch["state = csNoMatch"]
        
        IncExact --> UpdateCandidate["Update TCandidate"]
        IncSubtype --> UpdateCandidate
        IncConv --> UpdateCandidate
        UpdateCandidate --> NextParam{"More params?"}
        NextParam --> |"Yes"| ParamLoop
        NextParam --> |"No"| CheckState{"Candidate state?"}
        
        SetNoMatch --> NextCand2["Next candidate"]
        CheckState --> |"csMatch"| CompareBest["cmpCandidates<br/>Compare with best"]
        CheckState --> |"csNoMatch"| NextCand2
        
        CompareBest --> |"Better"| UpdateBest["best = candidate"]
        CompareBest --> |"Equal"| UpdateAlt["alt = candidate"]
        CompareBest --> |"Worse"| NextCand2
        
        UpdateBest --> NextCand2
        UpdateAlt --> NextCand2
        NextCand2 --> MoreCandidates{"More candidates?"}
        MoreCandidates --> |"Yes"| NextCandidate
        MoreCandidates --> |"No"| FinalCheck{"best.state?"}
        
        FinalCheck --> |"csMatch, alt != best"| Ambiguous["Ambiguity error"]
        FinalCheck --> |"csMatch, no alt"| Success["Return best match"]
        FinalCheck --> |"csNoMatch"| Failure["presentFailedCandidates<br/>Error message"]
    end
```

Sources: [compiler/sigmatch.nim:105-216](), [compiler/semcall.nim:105-216]()

### TCandidate Structure

The `TCandidate` type tracks the quality of a match between a call and a procedure signature:

| Field | Type | Purpose |
|-------|------|---------|
| `exactMatches` | int | Count of parameters with exact type match (`isEqual`) |
| `genericMatches` | int | Count of generic parameter matches |
| `subtypeMatches` | int | Count of subtype matches (`isSubtype`) |
| `intConvMatches` | int | Count of integer conversions (low cost) |
| `convMatches` | int | Count of general conversions (higher cost) |
| `state` | TCandidateState | `csEmpty`, `csMatch`, or `csNoMatch` |
| `callee` | PType | Procedure type being matched |
| `calleeSym` | PSym | Procedure symbol |
| `bindings` | LayeredIdTable | Generic type variable bindings |
| `firstMismatch` | MismatchInfo | Details of first parameter mismatch for error reporting |

The comparison function `cmpCandidates` uses these fields to determine which candidate is better, preferring candidates with higher `exactMatches`, then `genericMatches`, then `subtypeMatches`, etc.

Sources: [compiler/sigmatch.nim:47-91](), [compiler/sigmatch.nim:414-435]()

## Type Relation Checking

The `typeRel` function in `sigmatch.nim` determines the relationship between a formal parameter type and an actual argument type. It returns a `TTypeRelation` value indicating compatibility:

**Type Relation Hierarchy (most to least specific)**

```mermaid
flowchart TD
    subgraph "TTypeRelation Values"
        IsEqual["isEqual<br/>Types are identical"]
        IsFromIntLit["isFromIntLit<br/>Conversion from int literal"]
        IsGeneric["isGeneric<br/>Generic parameter match"]
        IsInferred["isInferred<br/>Generic type inferred"]
        IsInferredConv["isInferredConvertible<br/>Inferred with conversion"]
        IsBothMeta["isBothMetaConvertible<br/>Both are meta types"]
        IsSubrange["isSubrange<br/>Subrange of target"]
        IsSubtype["isSubtype<br/>Subtype relationship"]
        IsIntConv["isIntConv<br/>Integer conversion"]
        IsConvertible["isConvertible<br/>General conversion"]
        IsNone["isNone<br/>Incompatible types"]
        
        IsEqual --> |"Better than"| IsFromIntLit
        IsFromIntLit --> IsGeneric
        IsGeneric --> IsInferred
        IsInferred --> IsInferredConv
        IsInferredConv --> IsBothMeta
        IsBothMeta --> IsSubrange
        IsSubrange --> IsSubtype
        IsSubtype --> IsIntConv
        IsIntConv --> IsConvertible
        IsConvertible --> IsNone
    end
```

Sources: [compiler/types.nim:36-50](), [compiler/sigmatch.nim:138-172]()

### Key Type Checking Rules

The type relation checking implements several important rules:

1. **Exact Match**: If types are identical (same `id` and `flags`), return `isEqual`
2. **Generic Parameters**: When checking against `tyGenericParam`, bind the parameter to the argument type
3. **Subtyping**: Object types follow inheritance; `Derived` is subtype of `Base`
4. **Integer Literals**: Integer literals can convert to any integer type if in range → `isFromIntLit`
5. **Implicit Conversions**: User-defined converters are considered → `isConvertible`
6. **Var/Lent Parameters**: Require exact match or subtype (no implicit conversions)

Sources: [compiler/sigmatch.nim:138-316](), [compiler/types.nim:86-88]()

## Type Conversions and Coercions

Nim distinguishes between type conversions (`T(expr)`) and casts (`cast[T](expr)`). Conversions provide type safety through `checkConvertible`, while casts are unchecked.

**Conversion Checking Process**

```mermaid
flowchart TD
    subgraph "semConv: Type Conversion Analysis"
        ConvNode["nkConv Node<br/>T(expr)"] --> SemTarget["semTypeNode<br/>Analyze target type"]
        ConvNode --> SemSource["semExprWithType<br/>Analyze source expr"]
        
        SemTarget --> CheckTarget{"Target type kind?"}
        CheckTarget --> |"tyGenericParam"| MakeFromExpr["makeTypeFromExpr<br/>Defer to instantiation"]
        CheckTarget --> |"tyStatic"| EvalStatic["semStaticExpr<br/>Compile-time eval"]
        CheckTarget --> |"Normal"| CheckConvert["checkConvertible<br/>Verify legality"]
        
        SemSource --> CheckConvert
        CheckConvert --> Status{"Conversion status?"}
        
        Status --> |"convOK"| FitNode["fitNode<br/>Apply conversion"]
        Status --> |"convNotNeeded"| Warning["Hint: conversion not needed"]
        Status --> |"convNotLegal"| TryFitNode["fitNode with nil check<br/>May find implicit converter"]
        Status --> |"convNotInRange"| RangeError["Error: value not in range"]
        
        TryFitNode --> |"Success"| ConvertedExpr["Converted Expression"]
        TryFitNode --> |"Failure"| TypeError["Type error"]
        FitNode --> ConvertedExpr
    end
```

Sources: [compiler/semexprs.nim:380-478]()

### fitNode and Implicit Conversions

The `fitNode` function in `sem.nim` attempts to coerce an argument to match a formal parameter type. It searches for implicit converter procedures marked with the `converter` pragma. The process:

1. Check if types are already compatible via `indexTypesMatch`
2. If not, search for `converter` procedures in scope
3. Select best converter using overload resolution
4. Insert implicit conversion node (`nkHiddenStdConv` or `nkHiddenSubConv`)

Sources: [compiler/sem.nim:99-131]()

## Type Inference and Generic Instantiation

Type inference occurs when the compiler deduces types from context, particularly with generic parameters. The `typeRel` function performs inference by binding generic parameters during signature matching.

**Generic Parameter Binding During Type Matching**

```mermaid
flowchart TD
    subgraph "Type Inference in typeRel"
        FormalType["Formal: T<br/>(tyGenericParam)"]
        ActualType["Actual: int"]
        
        FormalType --> CheckBinding["lookup(bindings, T)"]
        CheckBinding --> |"Not bound"| Bind["put(bindings, T, int)<br/>Bind T to int"]
        CheckBinding --> |"Already bound to int"| MatchOK["Return isGeneric"]
        CheckBinding --> |"Bound to different type"| Conflict["Type conflict<br/>Return isNone"]
        
        Bind --> MatchOK
        ActualType --> CheckBinding
    end
```

Sources: [compiler/sigmatch.nim:141-171]()

### Generic Procedure Instantiation

When overload resolution selects a generic procedure, `generateInstance` in `seminst.nim` creates a concrete instance:

1. **Collect Bindings**: Extract generic parameter bindings from `TCandidate.bindings`
2. **Create Symbol**: `copySym` creates a new symbol for the instantiated procedure
3. **Instantiate Type**: `replaceTypeVarsT` in `semtypinst.nim` substitutes generic parameters with concrete types
4. **Instantiate Body**: `instantiateBody` applies type substitutions to the procedure body
5. **Cache Instance**: Store in `procInstCache` to avoid re-instantiation

Sources: [compiler/seminst.nim:122-171](), [compiler/semtypinst.nim:98-182]()

### replaceTypeVarsT: Type Substitution

The `replaceTypeVarsT` function recursively walks a type tree, replacing `tyGenericParam` nodes with concrete types from the binding table:

```mermaid
flowchart TD
    subgraph "replaceTypeVarsT in semtypinst.nim"
        TypeNode["PType node"] --> CheckKind{"Type kind?"}
        
        CheckKind --> |"tyGenericParam"| LookupBinding["lookup(cl.typeMap, t)"]
        LookupBinding --> |"Found"| ReturnBound["Return bound type"]
        LookupBinding --> |"Not found"| ReturnParam["Return tyGenericParam<br/>(unresolved)"]
        
        CheckKind --> |"tyGenericInst"| ReplaceInst["Recursively replace<br/>generic arguments"]
        CheckKind --> |"tyProc"| ReplaceProc["Replace param types<br/>and return type"]
        CheckKind --> |"tyObject"| ReplaceFields["Replace field types"]
        CheckKind --> |"Other"| RecurseKids["Recursively replace<br/>child types"]
        
        ReplaceInst --> NewType["New type with<br/>substitutions"]
        ReplaceProc --> NewType
        ReplaceFields --> NewType
        RecurseKids --> NewType
    end
```

Sources: [compiler/semtypinst.nim:83-182]()

## Statement-Level Type Checking

While expressions compute values, statements perform actions. The `semstmts.nim` module handles statement-level semantic analysis, which includes type checking for control flow, variable declarations, and assignments.

**Key Statement Checking Functions**

| Statement Kind | Function | Type Checking Behavior |
|----------------|----------|------------------------|
| `nkVarSection`, `nkLetSection` | `semVarOrLet` | Checks initializer type matches declared type; performs type inference if type omitted |
| `nkAsgn` | `semAsgn` | Verifies RHS type is assignable to LHS type; checks mutability |
| `nkIfStmt`, `nkIfExpr` | `semIf` | Checks condition is bool; computes common type for branches in expressions |
| `nkWhileStmt` | `semWhile` | Checks condition is bool |
| `nkCaseStmt` | `semCase` | Checks selector type is ordinal/string; verifies all branches are covered if required |
| `nkTryStmt` | `semTry` | Checks exception types; computes common type for branches in expressions |
| `nkReturnStmt` | `semReturn` | Checks return value type matches procedure return type |
| `nkCallKinds` | `semExpr` | Delegates to expression analysis for call overload resolution |

Sources: [compiler/semstmts.nim:53-120](), [compiler/semstmts.nim:307-451]()

### Common Type Computation

When an `if` or `case` is used as an expression, the compiler must compute a common type for all branches. The `commonType` function handles this:

- If one branch is `tyNil` or `tyUntyped`, use the other branch's type
- If both are `tySequence`/`tyArray`/`tySet` with one having `tyEmpty` element, use the non-empty element type
- For object types with inheritance, find common superclass
- Otherwise, types must match exactly

Sources: [compiler/sem.nim:138-216]()

## Type Bound Operations

The `typeBoundOps` feature allows procedures to be "attached" to types, enabling them to be found during overload resolution based on argument types. This is used for implementing operations like `=destroy`, `=copy`, `=sink` for ARC/ORC memory management.

**Type Bound Operation Resolution**

When `typeBoundOps` is enabled and overload resolution encounters a call:

1. **Extract Nominal Type**: For each typed argument, find its nominal root type (the original type definition)
2. **Search Module**: Look in the module where the type is defined for procedures with matching name
3. **Filter Attachable**: Check if procedure has a parameter of the nominal type (via `isAttachableRoutineTo`)
4. **Add to Candidates**: Include these procedures in overload resolution with lower priority than explicitly imported symbols

Sources: [compiler/semcall.nim:72-103]()

Example:
```nim
type MyType = object
  value: int

proc process(x: MyType) =  # Attachable to MyType
  echo x.value

# Later, in different scope:
var obj: MyType
obj.process()  # Found via type bound ops
```

### Type Checking for Special Constructs

Special language constructs require custom type checking:

- **`is` operator** (`semIs`): Checks if expression type matches or is subtype of given type
- **`typeof` expression** (`semTypeOf`): Returns the type of an expression as a `tyTypeDesc`
- **Static expressions** (`semStaticExpr`): Evaluates expression at compile-time and wraps result in `tyStatic`
- **Array/Seq construction** (`semArrayConstr`): Infers common element type from elements
- **Tuple construction** (`semTupleConstr`): Matches element types to tuple field types

Sources: [compiler/semexprs.nim:587-628](), [compiler/semexprs.nim:724-830]()

## Error Handling

Expression analysis includes detailed error reporting for various issues:

| Error Type | Description |
|------------|-------------|
| Type mismatch | Incompatible types in an expression |
| Undefined symbol | Reference to an undefined identifier |
| Ambiguous call | Call matching multiple overloads |
| Invalid conversion | Cannot convert between types |
| Non-callable | Attempt to call a non-callable value |

The expression analyzer provides detailed error messages to help developers understand and fix issues in their code.

Sources: [compiler/semexprs.nim:16-25](compiler/semexprs.nim:16-25), [compiler/sigmatch.nim:24-42](compiler/sigmatch.nim:24-42)

## Conclusion

Expression analysis is a core component of the Nim compiler's semantic checking phase. It ensures that expressions are well-formed, properly typed, and semantically correct. Through a recursive process, it analyzes expression nodes, resolves symbols, checks types, and evaluates constant expressions where possible.

Understanding expression analysis provides insight into how the Nim compiler processes code, detects errors, and prepares expressions for code generation.

---

# Page: Effects and Data Flow Analysis

# Effects and Data Flow Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/dfa.nim](compiler/dfa.nim)
- [compiler/injectdestructors.nim](compiler/injectdestructors.nim)
- [compiler/liftdestructors.nim](compiler/liftdestructors.nim)
- [compiler/sempass2.nim](compiler/sempass2.nim)
- [compiler/typeallowed.nim](compiler/typeallowed.nim)
- [compiler/varpartitions.nim](compiler/varpartitions.nim)
- [tests/arc/tarcmisc.nim](tests/arc/tarcmisc.nim)
- [tests/arc/tmovebug.nim](tests/arc/tmovebug.nim)
- [tests/arc/topt_no_cursor.nim](tests/arc/topt_no_cursor.nim)
- [tests/arc/trtree.nim](tests/arc/trtree.nim)
- [tests/destructor/t7346.nim](tests/destructor/t7346.nim)
- [tests/destructor/tmove_objconstr.nim](tests/destructor/tmove_objconstr.nim)
- [tests/destructor/tobjfield_analysis.nim](tests/destructor/tobjfield_analysis.nim)
- [tests/destructor/tuse_result_prevents_sinks.nim](tests/destructor/tuse_result_prevents_sinks.nim)
- [tests/views/tcan_compile_nim.nim](tests/views/tcan_compile_nim.nim)
- [tests/views/tdont_mutate.nim](tests/views/tdont_mutate.nim)

</details>



This document describes the second semantic pass of the Nim compiler (`sempass2`), which performs effect tracking, data flow analysis, and variable initialization checking. For information about type checking and overload resolution performed in the first semantic pass, see [Type Checking and Overload Resolution](#2.3.1). For information about how data flow analysis results are used for destructor injection and move optimization, see [Destructor Injection and Move Optimization](#2.4.3).

## Purpose and Scope

The second semantic pass analyzes the fully typed AST to:
- Track effects: exceptions that can be raised, side effects, and GC safety violations
- Perform data flow analysis to determine variable usage patterns
- Check for "usage before initialization" errors
- Validate that functions marked as `{.noSideEffect.}` or `{.gcsafe.}` satisfy their contracts
- Determine when variables can be safely moved vs. copied (used by destructor injection)
- Generate type-bound operations (`=destroy`, `=copy`, `=sink`) for types that need them

## Second Semantic Pass Architecture

```mermaid
graph TB
    AST["Typed AST<br/>(from sempass1)"]
    TrackProc["track(n: PNode)<br/>Main traversal"]
    
    subgraph "TEffects Context"
        EffCtx["TEffects Object"]
        ExcStack["exc: PNode<br/>Exception stack"]
        Tags["tags/forbids: PNode<br/>Effect tags"]
        Init["init: seq[int]<br/>Initialized vars"]
        Scopes["scopes: Table[int, int]<br/>Var scopes"]
        Guards["guards: TModel<br/>Conditional facts"]
        Flags["Flags: gcUnsafe,<br/>hasSideEffect, etc."]
    end
    
    subgraph "Analysis Types"
        ExcTrack["Exception Tracking<br/>trackTryStmt()"]
        SideEffectTrack["Side Effect Tracking<br/>markSideEffect()"]
        GCSafeTrack["GC Safety Tracking<br/>markGcUnsafe()"]
        VarInit["Variable Initialization<br/>initVar(), useVar()"]
        TypeOps["Type-Bound Ops<br/>createTypeBoundOps()"]
    end
    
    AST --> TrackProc
    TrackProc --> EffCtx
    
    EffCtx --> ExcTrack
    EffCtx --> SideEffectTrack
    EffCtx --> GCSafeTrack
    EffCtx --> VarInit
    EffCtx --> TypeOps
    
    ExcTrack --> Result["Updated AST with<br/>effect information"]
    SideEffectTrack --> Result
    GCSafeTrack --> Result
    VarInit --> Result
    TypeOps --> Result
    
    Result --> InjDest["injectdestructors.nim<br/>Uses results"]
```

**Sources:** [compiler/sempass2.nim:27-45](), [compiler/sempass2.nim:68-94]()

The `TEffects` object maintains the state during analysis:

| Field | Type | Purpose |
|-------|------|---------|
| `exc` | `PNode` | Stack of possible exceptions that can be raised |
| `tags` | `PNode` | List of effect tags (e.g., `ReadIOEffect`) |
| `forbids` | `PNode` | List of forbidden effect tags |
| `init` | `seq[int]` | IDs of variables that have been initialized |
| `scopes` | `Table[int, int]` | Maps variable IDs to their scope level |
| `guards` | `TModel` | Tracks conditional facts for proving properties |
| `gcUnsafe` | `bool` | Whether code accesses GC-unsafe memory |
| `hasSideEffect` | `bool` | Whether code has side effects |
| `owner` | `PSym` | Current procedure being analyzed |

**Sources:** [compiler/sempass2.nim:71-94]()

## Exception Tracking

Exception tracking determines which exceptions a procedure can raise, enabling the compiler to verify `{.raises: [].}` annotations and provide accurate exception information.

```mermaid
graph TB
    ProcCall["Procedure Call<br/>trackCall()"]
    
    RaisesSpec["Check raises<br/>specification"]
    PropExc["propagateEffects()<br/>Merge exceptions"]
    
    AddExc["addRaiseEffect()<br/>Add to exc stack"]
    
    TryStmt["Try Statement<br/>trackTryStmt()"]
    ExceptBranch["Except Branches"]
    Catches["catches(e: PType)<br/>Remove caught exceptions"]
    
    RaiseStmt["Raise Statement"]
    
    ProcCall --> RaisesSpec
    RaisesSpec --> PropExc
    PropExc --> AddExc
    
    TryStmt --> ExceptBranch
    ExceptBranch --> Catches
    
    RaiseStmt --> AddExc
    
    AddExc --> ExcStack["Exception Stack<br/>(bottom..top)"]
    Catches --> ExcStack
```

**Sources:** [compiler/sempass2.nim:416-504](), [compiler/sempass2.nim:519-598]()

### Exception Stack Management

The exception stack (`TEffects.exc`) is a `PNode` containing all exceptions that might be raised from the current position:

- **Adding exceptions:** When a call is made or `raise` statement is encountered, exceptions are added via `addRaiseEffect()` [compiler/sempass2.nim:443-453]()
- **Removing exceptions:** When entering an `except` branch, caught exception types are removed via `catches()` [compiler/sempass2.nim:486-500]()
- **Bottom marker:** `TEffects.bottom` marks the start of the current `try` block's exception scope [compiler/sempass2.nim:520-521]()

### Try-Except Analysis

```mermaid
graph LR
    Try["try:<br/>body"]
    Bottom["Save bottom<br/>position"]
    TrackBody["Track body"]
    RestoreBottom["Restore bottom"]
    
    Except1["except E1:<br/>handler1"]
    Except2["except E2:<br/>handler2"]
    
    Catch1["catches(E1)<br/>Remove E1 from stack"]
    Catch2["catches(E2)<br/>Remove E2 from stack"]
    
    Try --> Bottom
    Bottom --> TrackBody
    TrackBody --> RestoreBottom
    RestoreBottom --> Except1
    Except1 --> Catch1
    Catch1 --> Except2
    Except2 --> Catch2
```

**Sources:** [compiler/sempass2.nim:519-598]()

The analysis tracks initialization state through try-except branches using `TIntersection` - a variable is considered initialized only if it's initialized in all branches that don't break/return [compiler/sempass2.nim:403-414]().

## Side Effect and GC Safety Tracking

Side effects and GC safety are tracked to enforce `{.noSideEffect.}` and `{.gcsafe.}` pragmas.

### Side Effect Detection

A procedure has side effects if it:
- Accesses or modifies global variables [compiler/sempass2.nim:360-372]()
- Calls another procedure marked with side effects [compiler/sempass2.nim:642-656]()
- Performs I/O operations or other externally visible actions

```mermaid
graph TB
    UseVar["useVarNoInitCheck()"]
    CheckGlobal{"Is global var<br/>or thread var?"}
    CheckGCMem{"Has GC'd<br/>memory?"}
    MarkGcUnsafe["markGcUnsafe()"]
    MarkSideEffect["markSideEffect()"]
    
    UseVar --> CheckGlobal
    CheckGlobal -->|Yes| CheckGCMem
    CheckGlobal -->|Yes| MarkSideEffect
    CheckGCMem -->|Yes| MarkGcUnsafe
    
    TrackCall["trackCall()"]
    CheckImportC{"Imported<br/>from C?"}
    CheckProcFlags{"Has noSideEffect<br/>or gcsafe flags?"}
    PropEffects["propagateEffects()"]
    
    TrackCall --> CheckImportC
    CheckImportC -->|No| CheckProcFlags
    CheckProcFlags -->|No| PropEffects
    PropEffects --> MarkSideEffect
    PropEffects --> MarkGcUnsafe
```

**Sources:** [compiler/sempass2.nim:360-372](), [compiler/sempass2.nim:642-656]()

### GC Safety Rules

GC-unsafe code includes:
- Accessing global variables with GC'd memory (seq, string, ref) [compiler/sempass2.nim:364-367]()
- Calling procedures that are not marked `{.gcsafe.}` [compiler/sempass2.nim:652-654]()
- Indirect calls through procedure variables without `{.gcsafe.}` type [compiler/sempass2.nim:738-750]()

The compiler reports the chain of calls that led to GC unsafety via `listGcUnsafety()` [compiler/sempass2.nim:297-333]().

## Data Flow Analysis and Control Flow Graphs

Data flow analysis is performed via control flow graphs (CFG) constructed by `dfa.nim`. This determines liveness information critical for move optimization.

### CFG Instruction Types

```mermaid
graph LR
    subgraph "Control Flow Instructions"
        Goto["goto<br/>Unconditional jump"]
        Fork["fork<br/>Conditional jump"]
        Loop["loop<br/>Backward jump"]
    end
    
    subgraph "Data Flow Instructions"
        Def["def<br/>Variable definition"]
        Use["use<br/>Variable use"]
    end
    
    Instr["InstrKind<br/>enum"]
    
    Instr --> Goto
    Instr --> Fork
    Instr --> Loop
    Instr --> Def
    Instr --> Use
```

**Sources:** [compiler/dfa.nim:33-40]()

| Instruction | Meaning | dest field |
|-------------|---------|------------|
| `goto` | Unconditional jump | Relative offset to target |
| `fork` | Conditional branch | Offset to else branch (then is next) |
| `loop` | Backward jump (loop) | Negative offset to loop start |
| `def` | Variable definition/write | N/A (node stored) |
| `use` | Variable read | N/A (node stored) |

**Sources:** [compiler/dfa.nim:33-40]()

### CFG Construction Example

For a simple if-statement:
```nim
if cond:
  stmt1
else:
  stmt2
```

The CFG is constructed as [compiler/dfa.nim:156-201]():

```mermaid
graph TB
    L0["0: use cond"]
    L1["1: fork +4"]
    L2["2: stmt1 body"]
    L3["3: goto +2"]
    L4["4: stmt2 body"]
    L5["5: continue"]
    
    L0 --> L1
    L1 -->|then| L2
    L1 -->|else| L4
    L2 --> L3
    L3 --> L5
    L4 --> L5
```

**Sources:** [compiler/dfa.nim:156-201]()

### Last Read Analysis

The `isLastRead()` function determines if a variable usage is its last read before destruction or redefinition, enabling move optimization [compiler/injectdestructors.nim:100-165]().

```mermaid
graph TB
    Start["isLastRead(n, c, scope)"]
    BuildCFG["constructCfg(owner, body, root)"]
    FindUse["Find use instruction<br/>matching n"]
    
    Start --> BuildCFG
    BuildCFG --> FindUse
    
    Traverse["Traverse all paths<br/>from use point"]
    CheckInstr{"Check instruction"}
    
    FindUse --> Traverse
    Traverse --> CheckInstr
    
    AnotherUse["Another use<br/>of same var"]
    Def["Definition that<br/>overwrites var"]
    End["Reach end<br/>of function"]
    
    CheckInstr --> AnotherUse
    CheckInstr --> Def
    CheckInstr --> End
    
    AnotherUse --> NotLast["Not last read"]
    Def --> IsLast["Is last read"]
    End --> IsLast
```

**Sources:** [compiler/injectdestructors.nim:100-165](), [compiler/dfa.nim:479-492]()

The algorithm uses path compression and marked sets to efficiently handle loops and complex control flow [compiler/injectdestructors.nim:122-162]().

## Variable Initialization Tracking

The compiler tracks which variables have been initialized to prevent "usage before definition" errors.

### Initialization State Management

```mermaid
graph TB
    VarDecl["Variable Declaration<br/>varDecl(n)"]
    AddScope["scopes[sym.id] = currentBlock"]
    
    Write["Variable Write<br/>initVar(n)"]
    CheckInit{"Already in<br/>init list?"}
    AddInit["init.add(sym.id)"]
    CheckScope{"Same scope as<br/>declaration?"}
    SetFirstWrite["n.flags.incl nfFirstWrite"]
    
    Read["Variable Read<br/>useVar(n)"]
    CheckInitRead{"In init list?"}
    Error["Error: usage before<br/>initialization"]
    OK["OK"]
    
    VarDecl --> AddScope
    
    Write --> CheckInit
    CheckInit -->|No| AddInit
    AddInit --> CheckScope
    CheckScope -->|Yes| SetFirstWrite
    
    Read --> CheckInitRead
    CheckInitRead -->|No| Error
    CheckInitRead -->|Yes| OK
```

**Sources:** [compiler/sempass2.nim:211-250](), [compiler/sempass2.nim:373-394]()

### First Write Optimization

The `nfFirstWrite` flag marks the first write to a variable within its declaration scope. This enables the destructor injection pass to optimize the assignment to a raw `nkFastAsgn` instead of calling `=sink` [compiler/injectdestructors.nim:288-293]():

```nim
var x: T
if cond:
  x = T()  # First write in same scope - can use nkFastAsgn
else:
  x = T()  # First write in same scope - can use nkFastAsgn
use x
```

The analysis must handle control flow carefully - if a variable is written in a loop, subsequent writes are not "first writes" [compiler/sempass2.nim:234-249]().

**Sources:** [compiler/sempass2.nim:234-249](), [compiler/injectdestructors.nim:177-179]()

## Type-Bound Operation Generation

The second semantic pass determines which types need type-bound operations and triggers their generation.

```mermaid
graph TB
    CreateOps["createTypeBoundOps()<br/>sempass2.nim"]
    
    CheckType{"Type needs<br/>operations?"}
    
    LiftDest["liftdestructors.nim<br/>produceSym()"]
    
    subgraph "Generated Operations"
        Destroy["=destroy<br/>Free resources"]
        Copy["=copy<br/>Deep copy"]
        Sink["=sink<br/>Move semantics"]
        WasMoved["=wasMoved<br/>Reset state"]
    end
    
    SetFlag["owner.flags.incl<br/>sfInjectDestructors"]
    
    CreateOps --> CheckType
    CheckType -->|Yes| LiftDest
    LiftDest --> Destroy
    LiftDest --> Copy
    LiftDest --> Sink
    LiftDest --> WasMoved
    
    Destroy --> SetFlag
    Copy --> SetFlag
    Sink --> SetFlag
    WasMoved --> SetFlag
```

**Sources:** [compiler/sempass2.nim:128-144](), [compiler/liftdestructors.nim:42-46]()

Type-bound operations are generated when:
- The type contains fields with destructors [compiler/liftdestructors.nim:54-56]()
- The type is marked with `tfHasAsgn` [compiler/sempass2.nim:141-144]()
- `optSeqDestructors` is enabled for seq/string types [compiler/sempass2.nim:141-142]()

The `sfInjectDestructors` flag on the owner symbol indicates that the destructor injection pass should run [compiler/sempass2.nim:144]().

## Integration with Destructor Injection

The results of data flow analysis are consumed by the destructor injection pass (`injectdestructors.nim`):

```mermaid
graph LR
    subgraph "sempass2 Output"
        FirstWrite["nfFirstWrite flags<br/>on assignment nodes"]
        TypeBoundOps["Type-bound ops<br/>generated"]
        EffectInfo["Effect information<br/>on procedures"]
    end
    
    subgraph "injectdestructors Usage"
        IsFirstWrite["isFirstWrite()<br/>Check flag"]
        IsLastRead["isLastRead()<br/>Build CFG"]
        GenSink["genSink()<br/>Optimize to nkFastAsgn"]
        DestructMove["destructiveMoveVar()<br/>Generate wasMoved"]
    end
    
    FirstWrite --> IsFirstWrite
    IsFirstWrite --> GenSink
    
    TypeBoundOps --> GenSink
    TypeBoundOps --> DestructMove
    
    IsLastRead --> DestructMove
    IsLastRead --> DecideMove["Decide move vs copy"]
```

**Sources:** [compiler/injectdestructors.nim:177-179](), [compiler/injectdestructors.nim:100-165](), [compiler/injectdestructors.nim:288-309]()

The interplay:
1. **First write detection:** `nfFirstWrite` allows skipping `=destroy` calls before initialization [compiler/injectdestructors.nim:288-293]()
2. **Last read detection:** CFG analysis determines when variables can be moved instead of copied [compiler/injectdestructors.nim:171-175]()
3. **Type-bound ops:** Generated operations are called at appropriate points for resource management

## Guard Tracking and Provable Properties

The compiler tracks "guard" conditions to prove properties about code, such as array bounds or not-nil guarantees.

```mermaid
graph TB
    IfStmt["if condition"]
    AddFact["addFact(guards, cond)"]
    ThenBody["then branch:<br/>condition is true"]
    
    AddFactNeg["addFactNeg(guards, cond)"]
    ElseBody["else branch:<br/>condition is false"]
    
    CheckBounds["checkBounds(arr, idx)"]
    ProveLe["proveLe(guards, idx,<br/>high(arr))"]
    
    IfStmt --> AddFact
    AddFact --> ThenBody
    
    IfStmt --> AddFactNeg
    AddFactNeg --> ElseBody
    
    ThenBody --> CheckBounds
    CheckBounds --> ProveLe
    
    Result{"Can prove<br/>idx <= high?"}
    ProveLe --> Result
    Result -->|Yes| OK["OK"]
    Result -->|No| Warn["Warning: cannot<br/>prove bounds"]
```

**Sources:** [compiler/sempass2.nim:847-889](), [compiler/sempass2.nim:932-947]()

Guards are used to:
- Prove array accesses are in bounds [compiler/sempass2.nim:945-947]()
- Prove range constraints [compiler/sempass2.nim:949-957]()
- Prove not-nil conditions [compiler/sempass2.nim:665-691]()
- Ensure guarded field access is safe [compiler/sempass2.nim:171-205]()

Facts are tracked through control flow and cleared at appropriate points using `invalidateFacts()` [compiler/sempass2.nim:753]().

**Sources:** [compiler/sempass2.nim:171-205](), [compiler/sempass2.nim:665-691](), [compiler/sempass2.nim:932-957]()

---

# Page: Generic Instantiation

# Generic Instantiation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/ast.nim](compiler/ast.nim)
- [compiler/sem.nim](compiler/sem.nim)
- [compiler/semcall.nim](compiler/semcall.nim)
- [compiler/semdata.nim](compiler/semdata.nim)
- [compiler/semexprs.nim](compiler/semexprs.nim)
- [compiler/seminst.nim](compiler/seminst.nim)
- [compiler/semstmts.nim](compiler/semstmts.nim)
- [compiler/semtypes.nim](compiler/semtypes.nim)
- [compiler/semtypinst.nim](compiler/semtypinst.nim)
- [compiler/sigmatch.nim](compiler/sigmatch.nim)
- [compiler/types.nim](compiler/types.nim)

</details>



This document describes generic instantiation in the Nim compiler, which creates concrete types and procedures from generic definitions by binding type variables to actual types. Generic instantiation is a key mechanism enabling Nim's compile-time polymorphism.

## Generic Instantiation in Compiler Pipeline

Generic instantiation occurs during semantic analysis when the compiler encounters uses of generic types or calls to generic procedures:

```mermaid
flowchart TD
    Source["Generic Definition\nproc foo[T](x: T)"] --> SemAnalysis["Semantic Analysis"]
    
    Call["Generic Call\nfoo(42)"] --> SigMatch["Signature Matching\nsigmatch.nim"]
    
    SigMatch --> TypeInference["Type Inference\nBind T -> int"]
    TypeInference --> CheckCache{"Instantiation\nCached?"}
    
    CheckCache -->|"Yes"| UseCache["Use Cached Instance"]
    CheckCache -->|"No"| GenType["Generate Type Instance\nsemtypinst.nim"]
    
    GenType --> GenProc["Generate Proc Instance\nseminst.nim"]
    GenProc --> ReplaceVars["Replace Type Variables\nTReplTypeVars"]
    ReplaceVars --> SemBody["Semantically Check Body"]
    SemBody --> Cache["Cache Instance"]
    
    Cache --> CodeGen["Code Generation"]
    UseCache --> CodeGen
```

Sources: [compiler/semtypinst.nim:1-20](), [compiler/seminst.nim:1-11](), [compiler/sigmatch.nim:1-23]()

## Key Concepts

### Generic Parameters and Type Variables

Generic definitions introduce type parameters that act as placeholders for concrete types:

```mermaid
flowchart LR
    GenericDef["proc map[T, S](xs: seq[T], f: T->S): seq[S]"]
    
    GenericDef --> TypeParam1["T: tyGenericParam\n(input element type)"]
    GenericDef --> TypeParam2["S: tyGenericParam\n(output element type)"]
    
    Call["map(@[1,2,3], proc(x: int): string = $x)"]
    Call --> Bind1["T -> int"]
    Call --> Bind2["S -> string"]
    
    Bind1 --> Instance["proc map(xs: seq[int], f: int->string): seq[string]"]
    Bind2 --> Instance
```

Sources: [compiler/ast.nim:194](), [compiler/semtypinst.nim:67-81]()

### Type Variable Binding

Type variable binding is the process of mapping generic parameters to concrete types. This is tracked using `LayeredIdTable` which maps `PType` (generic param) to `PType` (concrete type):

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| **LayeredIdTable** | Maps type parameters to bound types | Layered mapping allowing nested scopes |
| **TReplTypeVars** | Context for type variable replacement | `typeMap`, `symMap`, `localCache`, `allowMetaTypes` |
| **TCandidate** | Candidate match during overload resolution | `bindings`, `exactMatches`, `genericMatches` |

Sources: [compiler/semtypinst.nim:67-81](), [compiler/sigmatch.nim:47-91](), [compiler/layeredtable.nim]()

## Type Variable Replacement Structure

The `TReplTypeVars` structure is central to generic instantiation, managing the replacement of type variables with concrete types:

```mermaid
classDiagram
    class TReplTypeVars {
        c: PContext
        typeMap: LayeredIdTable
        symMap: SymMapping
        localCache: TypeMapping
        info: TLineInfo
        allowMetaTypes: bool
        skipTypedesc: bool
        isReturnType: bool
        owner: PSym
        recursionLimit: int
    }
    
    class LayeredIdTable {
        topLayer: TypeMapping
        nextLayer: LayeredIdTable
    }
    
    TReplTypeVars --> "1" LayeredIdTable: type bindings
    TReplTypeVars --> "1" PContext: compilation context
```

Sources: [compiler/semtypinst.nim:67-81]()

## Generic Type Instantiation Process

Generic type instantiation creates a concrete type from a generic type definition by replacing type parameters with concrete types:

```mermaid
flowchart TD
    GenericUse["Generic Type Use\nseq[int]"] --> SearchCache["searchInstTypes()\nCheck if already instantiated"]
    
    SearchCache --> CacheHit{"Cache Hit?"}
    CacheHit -->|"Yes"| ReturnCached["Return cached instance"]
    CacheHit -->|"No"| CreateInst["Create tyGenericInst node"]
    
    CreateInst --> InitReplVars["Initialize TReplTypeVars\nwith type bindings"]
    InitReplVars --> OpenScope["Open scope for generic params"]
    OpenScope --> AddParams["Add generic params to scope"]
    AddParams --> ReplaceTypes["replaceTypeVarsT()\nReplace type variables"]
    
    ReplaceTypes --> HandleKind{"Type Kind?"}
    HandleKind -->|"tyGenericParam"| LookupBinding["Lookup in typeMap"]
    HandleKind -->|"tyGenericInst"| RecursiveReplace["Recursively replace children"]
    HandleKind -->|"tyObject/tyTuple"| ReplaceFields["Replace field types"]
    HandleKind -->|"tyProc"| ReplaceParams["Replace param/return types"]
    
    LookupBinding --> CloseScope["Close scope"]
    RecursiveReplace --> CloseScope
    ReplaceFields --> CloseScope
    ReplaceParams --> CloseScope
    
    CloseScope --> CacheResult["cacheTypeInst()\nStore in cache"]
    CacheResult --> ReturnInstance["Return instantiated type"]
```

Sources: [compiler/semtypinst.nim:34-58](), [compiler/semtypinst.nim:98-100](), [compiler/semtypinst.nim:178-215]()

### Type Variable Replacement Algorithm

The `replaceTypeVarsT` function recursively replaces type variables throughout a type tree:

1. **Base Case**: If type is `tyGenericParam`, lookup concrete type in `typeMap`
2. **Recursive Cases**: 
   - For `tyGenericInst`, `tyAlias`, `tySink`, `tyInferred`: Skip modifier and recurse
   - For container types (`tyArray`, `tySequence`, etc.): Replace element types
   - For `tyObject`: Replace field types and base class
   - For `tyProc`: Replace parameter and return types
3. **Special Handling**:
   - `tyStatic`: If has value, use that; otherwise treat as type parameter
   - `tyTypeDesc`: Handle type description wrapping
   - Preserve type flags where appropriate

Sources: [compiler/semtypinst.nim:98-100](), [compiler/semtypinst.nim:260-470]()

## Generic Procedure Instantiation Process

Generic procedure instantiation creates a concrete procedure from a generic definition:

```mermaid
flowchart TD
    GenericCall["Generic Proc Call\nmap(@[1,2], f)"] --> SigMatch["Signature Matching\nmatchGenericParams()"]
    
    SigMatch --> InferTypes["Infer type parameters\nfrom arguments"]
    InferTypes --> CheckCache["genericCacheGet()\nCheck proc cache"]
    
    CheckCache --> Found{"Found?"}
    Found -->|"Yes"| UseExisting["Return existing instance"]
    Found -->|"No"| GenerateInstance["generateInstance()"]
    
    GenerateInstance --> CreateSym["Create new PSym\nfor instantiated proc"]
    CreateSym --> InstType["instantiateProcType()\nInstantiate signature"]
    
    InstType --> IterParams["For each parameter:"]
    IterParams --> ReplaceParamType["replaceTypeVarsT(param.typ)"]
    ReplaceParamType --> HandleDefault["Handle default values"]
    HandleDefault --> CopyParam["Create new param symbol"]
    
    CopyParam --> InstBody["instantiateBody()\nInstantiate proc body"]
    InstBody --> FreshGenSyms["freshGenSyms()\nCreate fresh gensym'd symbols"]
    FreshGenSyms --> SemBody["semProcBody()\nSemantically check body"]
    
    SemBody --> AddToCache["Add to proc cache"]
    AddToCache --> AddToGenerics["Add to c.generics queue"]
    AddToGenerics --> ReturnProc["Return instantiated proc"]
```

Sources: [compiler/seminst.nim:37-76](), [compiler/seminst.nim:122-154](), [compiler/seminst.nim:225-371]()

### Instantiation Context Management

During instantiation, the compiler maintains several pieces of state:

| Component | Purpose | Location |
|-----------|---------|----------|
| **c.generics** | Queue of pending generic instantiations to process | [compiler/semdata.nim:153]() |
| **Proc cache** | Cache of instantiated procs per generic symbol | [compiler/modulegraphs.nim]() |
| **Type cache** | Cache of instantiated types per generic type | [compiler/modulegraphs.nim]() |
| **c.inGenericInst** | Counter tracking instantiation depth | [compiler/semdata.nim:122]() |
| **c.instCounter** | Counter to prevent infinite instantiation | [compiler/semdata.nim:115]() |

Sources: [compiler/semdata.nim:95-179](), [compiler/seminst.nim:89-95]()

## Matching and Binding During Overload Resolution

Generic instantiation is tightly coupled with overload resolution. The `sigmatch` module determines type bindings:

```mermaid
flowchart TD
    Call["Overloaded Call"] --> InitCandidates["Initialize TCandidate\nfor each overload"]
    
    InitCandidates --> MatchArgs["matches()\nMatch arguments"]
    MatchArgs --> IterParams["For each parameter:"]
    
    IterParams --> ParamMatch["paramTypesMatch()\nCheck parameter compatibility"]
    ParamMatch --> TypeRel["typeRel()\nCompute type relation"]
    
    TypeRel --> IsGeneric{"Is generic param?"}
    IsGeneric -->|"Yes"| Bind["put(candidate.bindings, T, concreteType)"]
    IsGeneric -->|"No"| Compare["Compare types directly"]
    
    Bind --> UpdateScore["Update candidate scores:\nexactMatches, genericMatches, etc."]
    Compare --> UpdateScore
    
    UpdateScore --> NextParam["Next parameter"]
    NextParam --> IterParams
    
    UpdateScore --> AllMatched{"All params\nmatched?"}
    AllMatched -->|"Yes"| SetMatch["candidate.state = csMatch"]
    AllMatched -->|"No"| SetNoMatch["candidate.state = csNoMatch"]
    
    SetMatch --> BestCandidate["Select best candidate\nvia cmpCandidates()"]
    SetNoMatch --> BestCandidate
    
    BestCandidate --> Instantiate["Instantiate generic\nif best is generic"]
```

Sources: [compiler/sigmatch.nim:110-276](), [compiler/sigmatch.nim:414-435]()

### Type Relation Calculation

The `typeRel` function computes how closely two types match, which is critical for both overload resolution and determining if generic instantiation is needed:

| Relation | Meaning | Example |
|----------|---------|---------|
| **isEqual** | Types are identical | `int` matches `int` |
| **isGeneric** | One type is a generic parameter | `T` can bind to `int` |
| **isSubtype** | Subtype relationship | `Dog` is subtype of `Animal` |
| **isConvertible** | Implicit conversion exists | `int32` convertible to `int` |
| **isNone** | No relation | `int` doesn't match `string` |

Sources: [compiler/sigmatch.nim:138-139](), [compiler/types.nim:36-50]()

## Caching and Optimization

Generic instantiation is expensive, so the compiler employs aggressive caching:

### Type Instance Cache

```mermaid
flowchart LR
    GenericType["Generic Type Symbol\nseq"] --> TypeCache["typeInstCache\nTable per generic symbol"]
    
    TypeCache --> Check["searchInstTypes()\nLinear search through instances"]
    Check --> Compare["Compare generic args:\nseq[int] vs seq[string]"]
    
    Compare --> Match{"Match found?"}
    Match -->|"Yes"| Reuse["Return cached PType"]
    Match -->|"No"| Create["Create new instance"]
    
    Create --> Store["addToGenericCache()\nStore in cache"]
    Store --> Return["Return new PType"]
```

Sources: [compiler/semtypinst.nim:34-58](), [compiler/semtypinst.nim:60-65]()

### Procedure Instance Cache

```mermaid
flowchart LR
    GenericProc["Generic Proc Symbol\nmap[T,S]"] --> ProcCache["procInstCache\nTable per generic proc"]
    
    ProcCache --> Check["genericCacheGet()\nLinear search"]
    Check --> Compare["sameInstantiation():\nCompare concrete types"]
    
    Compare --> Match{"Match found?"}
    Match -->|"Yes"| Reuse["Return cached PSym"]
    Match -->|"No"| Create["Generate new instance"]
    
    Create --> Store["Add to cache"]
    Store --> Return["Return new PSym"]
```

Sources: [compiler/seminst.nim:78-95](), [compiler/modulegraphs.nim]()

### Cache Lookup Strategy

Both caches use linear search with `sameType` or `compareTypes` to find matching instantiations. Key comparison flags include:

- `ExactGenericParams`: Generic parameters must match exactly
- `ExactTypeDescValues`: TypeDesc values must be identical  
- `PickyCAliases`: Distinguish between different C aliases

Sources: [compiler/seminst.nim:78-87](), [compiler/semtypinst.nim:42-57]()

## Special Template Processing Cases

### Template Parameters and Identity

Template parameters are tracked using the `sfTemplateParam` flag, which distinguishes them from regular parameters or genSym'd symbols:

```nim
for i in 1..<s.typ.n.len:
  let param = s.typ.n[i].sym
  if param.name.id != ord(wUnderscore):
    param.flags.incl sfTemplateParam
    param.flags.excl sfGenSym
```

Sources: [compiler/semtempl.nim:724-732]()

### Template Dirtyness

For performance reasons, templates marked with the `sfDirty` flag undergo a simpler, "dirty" analysis with `semTemplBodyDirty`, which performs less comprehensive checks:

```mermaid
flowchart TD
    TemplateAnalysis["Template Analysis"] --> CheckDirty{"Is template\nmarked dirty?"}
    CheckDirty -->|"Yes"| DirtyAnalysis["semTemplBodyDirty()\nSimpler analysis"]
    CheckDirty -->|"No"| FullAnalysis["semTemplBody()\nFull analysis"]
```

Sources: [compiler/semtempl.nim:656-682](), [compiler/semtempl.nim:773-776]()

## Conclusion

The template analysis phase in Nim's compiler is responsible for making templates work correctly, ensuring hygiene, proper symbol binding, and correct expansion. It processes templates by analyzing their structure, managing symbols, and preparing them for expansion when called. The hygienic nature of templates, combined with flexible binding mechanisms, makes them a powerful metaprogramming feature in Nim.

---

# Page: AST Transformation

# AST Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/closureiters.nim](compiler/closureiters.nim)
- [compiler/dfa.nim](compiler/dfa.nim)
- [compiler/guards.nim](compiler/guards.nim)
- [compiler/injectdestructors.nim](compiler/injectdestructors.nim)
- [compiler/lambdalifting.nim](compiler/lambdalifting.nim)
- [compiler/liftdestructors.nim](compiler/liftdestructors.nim)
- [compiler/lowerings.nim](compiler/lowerings.nim)
- [compiler/semparallel.nim](compiler/semparallel.nim)
- [compiler/sempass2.nim](compiler/sempass2.nim)
- [compiler/transf.nim](compiler/transf.nim)
- [compiler/typeallowed.nim](compiler/typeallowed.nim)
- [compiler/varpartitions.nim](compiler/varpartitions.nim)
- [lib/pure/concurrency/threadpool.nim](lib/pure/concurrency/threadpool.nim)
- [lib/system/embedded.nim](lib/system/embedded.nim)
- [tests/arc/tarcmisc.nim](tests/arc/tarcmisc.nim)
- [tests/arc/tmovebug.nim](tests/arc/tmovebug.nim)
- [tests/arc/topt_no_cursor.nim](tests/arc/topt_no_cursor.nim)
- [tests/arc/trtree.nim](tests/arc/trtree.nim)
- [tests/async/t23602.nim](tests/async/t23602.nim)
- [tests/destructor/t7346.nim](tests/destructor/t7346.nim)
- [tests/destructor/tmove_objconstr.nim](tests/destructor/tmove_objconstr.nim)
- [tests/destructor/tobjfield_analysis.nim](tests/destructor/tobjfield_analysis.nim)
- [tests/destructor/tuse_ownedref_after_move.nim](tests/destructor/tuse_ownedref_after_move.nim)
- [tests/destructor/tuse_result_prevents_sinks.nim](tests/destructor/tuse_result_prevents_sinks.nim)
- [tests/iter/titer_issues.nim](tests/iter/titer_issues.nim)
- [tests/iter/tyieldintry.nim](tests/iter/tyieldintry.nim)
- [tests/views/tcan_compile_nim.nim](tests/views/tcan_compile_nim.nim)
- [tests/views/tdont_mutate.nim](tests/views/tdont_mutate.nim)

</details>



AST Transformation is a critical phase in the Nim compiler that manipulates the Abstract Syntax Tree (AST) to facilitate code generation. It performs various optimizations and lowerings that simplify subsequent compilation phases. This document explains how AST transformation works in the Nim compiler, its key components, and the transformations it performs.

For information about semantic analysis, which precedes AST transformation, see [Semantic Analysis](#2.2). For details about code generation that follows transformation, see [Code Generation](#2.3).

## Purpose and Scope

The AST transformator's primary purpose is to convert the semantically analyzed AST into a simpler form that code generators can more easily process. This involves:

1. Simplifying complex language constructs by lowering them to simpler ones
2. Performing optimizations like constant folding and inlining
3. Transforming high-level constructs like closures, iterators, and parallel blocks
4. Preparing the AST for the peculiarities of different backend code generators

Sources: [compiler/transf.nim:10-19]()

## Transformation Process Overview

```mermaid
flowchart TD
    subgraph "AST Transformation Pipeline"
        sem["Semantic Analysis"] --> |"Typed AST"| transform["AST Transformer"]
        transform --> |"Transformed AST"| codeGen["Code Generation"]
        
        transform --> inlining["Iterator/Constant Inlining"]
        transform --> constFold["Constant Folding"]
        transform --> breakCont["Break/Continue Transformation"]
        transform --> lambdaLift["Lambda Lifting"]
        transform --> deferTransform["Defer Transform"]
        transform --> methodDisp["Method Dispatchers"]
        transform --> parallel["Parallel Construct Transform"]
    end
```

Sources: [compiler/transf.nim:10-19](), [compiler/transf.nim:37-38]()

## Key Data Structures

The AST transformation process uses several key data structures to track context and state:

### Transformation Context

The transformation process maintains context through two main structures:

```mermaid
classDiagram
    class PTransCon {
        mapping: Table[ItemId, PNode]
        owner: PSym
        forStmt: PNode
        forLoopBody: PNode
        yieldStmts: int
        next: PTransCon
    }
    
    class PTransf {
        module: PSym
        transCon: PTransCon
        inlining: int
        contSyms, breakSyms: seq[PSym]
        deferDetected, tooEarly: bool
        isIntroducingNewLocalVars: bool
        flags: TransformFlags
        graph: ModuleGraph
        idgen: IdGenerator
    }
    
    PTransf --> PTransCon : transCon
```

- `PTransCon`: Maintains a mapping of symbols to nodes and tracks context around for loops and iterators
- `PTransf`: The main transformation context that includes the module being transformed, break/continue symbols, and other state

Sources: [compiler/transf.nim:42-61]()

## Main Transformation Functions

### transformBody

The entry point for transforming Nim procedures and other callable constructs:

```mermaid
flowchart TD
    transformBody["transformBody()"] --> transform["transform()"]
    transform --> transformSons["transformSons()"]
    transform --> transformSymAux["transformSymAux()"]
    transform --> transformVarSection["transformVarSection()"]
    transform --> transformBlock["transformBlock()"]
    transform --> transformWhile["transformWhile()"]
    transform --> transformFor["transformFor()"]
    transform --> transformBreak["transformBreak()"]
    transform --> transformYield["transformYield()"]
    transform --> transformCall["transformCall()"]
    transform --> transformConv["transformConv()"]
    transform --> transformAddrDeref["transformAddrDeref()"]
```

Sources: [compiler/transf.nim:37-38](), [compiler/transf.nim:102-107]()

## Key Transformations

### Lambda Lifting

Lambda lifting is a crucial transformation for supporting closures in Nim. It:

1. Identifies variables captured by inner procedures
2. Creates environment objects to hold these captured variables
3. Transforms inner procedures to accept these environments as parameters

```mermaid
flowchart TD
    closure["Closure Detection"] --> envCreate["Environment Object Creation"]
    envCreate --> captureVars["Captured Variables Mapping"]
    captureVars --> procTransform["Procedure Transformation"]
    procTransform --> callSiteTransform["Call Site Transformation"]
```

Sources: [compiler/lambdalifting.nim:10-110](), [compiler/transf.nim:125-136]()

### Closure Transformation

For closures, the transformation creates a special environment object to hold captured variables and transforms the function to access these variables indirectly:

```mermaid
flowchart TD
    subgraph "Before"
        proc1["proc outer()"]
        var1["var x = 10"]
        proc2["proc inner() = echo x"]
        proc1 --> var1
        proc1 --> proc2
    end
    
    subgraph "After"
        procA["proc outer()"]
        envObj["Create env object"]
        envVar["env.x = 10"]
        closure["Create closure (inner, env)"]
        procB["proc inner(env) = echo env.x"]
        
        procA --> envObj
        procA --> envVar
        procA --> closure
        procB --> closure
    end
```

Sources: [compiler/lambdalifting.nim:218-243](), [compiler/transf.nim:530-544]()

### Iterator Inlining

The transformation inlines iterator calls within for loops:

```mermaid
flowchart TD
    forLoop["for item in iterator()"] --> inlineIter["Extract Iterator Body"]
    inlineIter --> mapVars["Map Iterator Variables"]
    mapVars --> replaceYield["Replace yield with assignment"]
    replaceYield --> insertBody["Insert Transformed Body"]
```

Sources: [compiler/transf.nim:734-838]()

### Defer Statement Transformation

Defer statements are transformed into try-finally blocks:

```mermaid
flowchart TD
    defer["defer statement"] --> try["try-finally block"]
    try --> bodyMove["Move body before defer"]
    try --> deferMove["Move defer statements to finally"]
```

Sources: [compiler/transf.nim:10-19]()

### Break and Continue Transformation

The transformation also normalizes break and continue statements:

1. Convert `continue` to `break` with appropriate labels
2. Disambiguate unlabeled `break` statements

Sources: [compiler/transf.nim:255-295](), [compiler/transf.nim:309-316]()

### AST Node Transformation Examples

The following table shows examples of how various Nim constructs are transformed:

| Original Construct | Transformed To |
|---|---|
| `defer cleanup()` | `try: block finally: cleanup()` |
| `for i in iter()` | Iterator body with `yield` replaced by assignments to `i` |
| `proc inner() = use(outerVar)` | `proc inner(env) = use(env.outerVar)` |
| `continue` | `break` with appropriate label |
| `x += 1` | Implementation-specific inc operation |

## Transformation of Specific Constructs

### For Loops and Iterators

For loops undergo significant transformation, especially when using iterators:

1. The transformation creates a state machine for each iterator
2. For closures, it creates environment objects to hold state and captured variables
3. Yield statements are transformed into assignments to the loop variables

The transformation inspects the iterator body, analyzes which variables are captured, and modifies the AST to implement the closure semantics correctly.

Sources: [compiler/transf.nim:734-838](), [compiler/closureiters.nim]()

### Parallel Construct Transformation

The `parallel` statement is a high-level construct that requires special transformation for safe concurrent execution:

1. Static analysis verifies that parallel sections are safe
2. Slices used in parallel operations are checked to ensure they are disjoint
3. Monotonic variables (like loop counters) are tracked to ensure proper behavior
4. Spawn expressions are transformed into appropriate threadpool calls

```mermaid
flowchart TD
    parallel["parallel statement"] --> analyze["Analyze for Safety"]
    analyze --> loopTransform["Transform Loop Bodies"]
    loopTransform --> spawnTransform["Transform Spawn Expressions"]
    spawnTransform --> barrierInsert["Insert Barrier Synchronization"]
```

Sources: [compiler/semparallel.nim:10-23](), [compiler/semparallel.nim:79-121]()

## Integration with Other Compiler Phases

The AST transformation phase sits between semantic analysis and code generation:

```mermaid
flowchart LR
    parser["Parser"] --> semAnalysis["Semantic Analysis"]
    semAnalysis --> transform["AST Transformation"]
    transform --> lambdaLifting["Lambda Lifting"]
    transform --> injectDestructors["Destructor Injection"]
    transform --> codeGen["Code Generation"]
```

Before transformation, the AST has been semantically analyzed and typed. After transformation, it contains simplified constructs that can be readily translated to the target language by the code generator.

Sources: [compiler/transf.nim:10-19](), [compiler/transf.nim:37-38]()

## Implementation Details

### Symbol Transformation

Symbols are transformed to handle various cases:

1. Closure symbols are processed by the lambda lifter
2. Borrowing is resolved by recursively finding the implementation
3. Symbols in inline context are handled by creating fresh copies

Sources: [compiler/transf.nim:123-177]()

### Variable Section Transformation

Variable sections (like `var` and `let` declarations) receive special handling:

1. Fresh variables are created for inlined contexts
2. Proper documentation and comment preservation
3. Special handling for destructuring assignments

Sources: [compiler/transf.nim:188-245]()

### Call Transformation

Function and method calls undergo transformations that:

1. Flatten complex expressions like string concatenation
2. Apply method dispatching for object-oriented calls
3. Handle magic operations like constant folding

Sources: [compiler/transf.nim:898-959]()

### Address and Dereference Transformation

Address and dereference operations (`addr` and `[]`) are optimized:

1. Eliminating redundant operations like `addr(deref(x))`
2. Handling type conversions around address operations
3. Special handling for openArray types

Sources: [compiler/transf.nim:487-529]()

## Conclusion

AST transformation is a crucial phase in the Nim compiler that simplifies complex language constructs, performs optimizations, and prepares the code for generation. It's particularly important for supporting high-level features like closures, iterators, and parallel constructs which require significant manipulation of the original source code structure to implement efficiently.

The transformation process is deeply integrated with other compiler phases, working closely with semantic analysis to ensure type correctness and with code generation to provide a suitable intermediate representation.

---

# Page: Lambda Lifting and Closures

# Lambda Lifting and Closures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/closureiters.nim](compiler/closureiters.nim)
- [compiler/guards.nim](compiler/guards.nim)
- [compiler/lambdalifting.nim](compiler/lambdalifting.nim)
- [compiler/lowerings.nim](compiler/lowerings.nim)
- [compiler/semparallel.nim](compiler/semparallel.nim)
- [compiler/transf.nim](compiler/transf.nim)
- [lib/pure/concurrency/threadpool.nim](lib/pure/concurrency/threadpool.nim)
- [lib/system/embedded.nim](lib/system/embedded.nim)
- [tests/async/t23602.nim](tests/async/t23602.nim)
- [tests/destructor/tuse_ownedref_after_move.nim](tests/destructor/tuse_ownedref_after_move.nim)
- [tests/iter/titer_issues.nim](tests/iter/titer_issues.nim)
- [tests/iter/tyieldintry.nim](tests/iter/tyieldintry.nim)

</details>



This document describes the lambda lifting transformation in the Nim compiler, which converts nested procedures that capture variables from their enclosing scopes into top-level procedures with explicit environment parameters. This transformation enables closure support by moving captured variables to heap-allocated environment objects.

For information about closure iterators specifically (which involve state machine transformations with yield statements), see the detailed treatment in [Closure Iterators](#2.4.2). For destructor injection and memory management of closures, see [Destructor Injection and Move Optimization](#2.4.3).

## Purpose and Scope

Lambda lifting solves the problem of nested functions accessing variables from outer scopes. In Nim, when a nested procedure captures variables from its parent, those variables must outlive the parent's stack frame. The lambda lifting pass:

1. Identifies which variables are captured by nested procedures
2. Creates environment objects (heap-allocated records) to hold captured variables
3. Transforms nested procedures to take an explicit environment parameter
4. Converts procedure references into closure pairs `(function, environment)`

This transformation occurs in the AST transformation phase, after semantic analysis and before code generation.

**Sources:** [compiler/lambdalifting.nim:1-110](), [compiler/transf.nim:10-20]()

## Core Concepts

### Closure Representation

A closure in Nim is represented as a pair `(function_pointer, environment_pointer)`. At the AST level, this is an `nkClosure` node with two children: the function symbol and the environment reference.

```mermaid
graph TB
    Closure["nkClosure node"]
    FuncPtr["Function Symbol<br/>(nkSym or nkHiddenSubConv)"]
    EnvPtr["Environment Reference<br/>(nkSym or nkNilLit)"]
    
    Closure --> FuncPtr
    Closure --> EnvPtr
    
    EnvPtr -.-> EnvObj["Environment Object<br/>(tyRef tyObject)"]
    EnvObj --> Field1["Captured Variable 1"]
    EnvObj --> Field2["Captured Variable 2"]
    EnvObj --> UpField[":up field<br/>(link to parent env)"]
```

**Sources:** [compiler/lambdalifting.nim:219-232](), [compiler/transf.nim:530-544]()

### Environment Objects

Environment objects are heap-allocated reference types (`tyRef`) containing fields for each captured variable. They are created using `createEnvObj`:

- **Object Type**: `tyObject` with fields for captured variables
- **Reference Type**: Wrapped in `tyRef` (or `tyOwned` with `--newruntime`)
- **Special Fields**: 
  - `:state` for closure iterators (first field, used by C codegen)
  - `:up` for accessing parent environments in nested closures

**Sources:** [compiler/lambdalifting.nim:151-156](), [compiler/lowerings.nim:146-159]()

### Hidden Environment Parameter

Each closure receives a hidden parameter named `:envP` that provides access to its environment:

| Aspect | Details |
|--------|---------|
| Parameter Name | `:envP` (constant `paramName`) |
| Type | `tyRef tyObject` (the environment type) |
| Position | Last parameter in the parameter list |
| Flags | `sfFromGeneric` flag is set |
| Access Pattern | Dereferenced to access environment fields |

**Sources:** [compiler/lambdalifting.nim:124-127](), [compiler/lambdalifting.nim:167-186]()

## The Lambda Lifting Process

### Overview

```mermaid
graph TB
    Input["AST after<br/>Semantic Analysis"]
    
    subgraph Detection["Detection Pass (DetectionPass)"]
        Analyze["detectCapturedVars<br/>Traverse AST"]
        MarkClosure["markAsClosure<br/>Set tfCapturesEnv"]
        CreateEnvType["getEnvTypeForOwner<br/>Create environment type"]
        AddFields["addField<br/>Add captured vars to env"]
        CreateUpField["createUpField<br/>Link parent environments"]
    end
    
    subgraph Lifting["Lifting Pass (LiftingPass)"]
        CreateEnv["rawClosureCreation<br/>Allocate environment"]
        Transform["liftCapturedVars<br/>Replace var access"]
        GenClosure["symToClosure<br/>Create closure pairs"]
    end
    
    Output["Transformed AST<br/>with closures"]
    
    Input --> Analyze
    Analyze --> MarkClosure
    MarkClosure --> CreateEnvType
    CreateEnvType --> AddFields
    AddFields --> CreateUpField
    CreateUpField --> CreateEnv
    CreateEnv --> Transform
    Transform --> GenClosure
    GenClosure --> Output
```

**Sources:** [compiler/lambdalifting.nim:297-517](), [compiler/lambdalifting.nim:518-795]()

### Detection Pass

The detection pass (`DetectionPass`) analyzes the AST to determine which variables are captured and what environment types are needed. It builds a mapping from owner symbols to environment types.

**Key Data Structure:**

```
DetectionPass:
  - processed: IntSet          # Already processed symbols
  - capturedVars: IntSet       # Variables that need lifting
  - ownerToType: Table[int, PType]  # Owner -> environment type
  - somethingToDo: bool        # Whether lifting is needed
  - graph: ModuleGraph
  - idgen: IdGenerator
```

**Key Functions:**

- `initDetectionPass`: Initialize the detection context
- `detectCapturedVars(n, owner, c)`: Recursively analyze AST node `n`
- `markAsClosure(g, owner, n)`: Mark procedure as closure (set `tfCapturesEnv`)
- `getEnvTypeForOwner(c, owner, info)`: Get or create environment type
- `addClosureParam(c, fn, info)`: Add `:envP` parameter to function

**Algorithm:**

1. Traverse AST looking for symbol references (`nkSym`)
2. For each symbol, check if it's an interesting variable (local, non-global)
3. If variable owner differs from current owner, it's captured
4. Create environment type for owner if not exists
5. Add captured variable as field to environment object
6. Create `:up` fields to link nested environments
7. Add hidden `:envP` parameter to closures

**Sources:** [compiler/lambdalifting.nim:297-517]()

### Lifting Pass

The lifting pass (`LiftingPass`) performs the actual transformation, replacing variable accesses with environment accesses and creating closure values.

**Key Data Structure:**

```
LiftingPass:
  - processed: IntSet                    # Already processed symbols
  - envVars: Table[int, PNode]           # Owner -> env var node
  - inContainer: int                     # Nesting level
  - unownedEnvVars: Table[int, PNode]    # For --newruntime
```

**Key Functions:**

- `rawClosureCreation(owner, d, c, info)`: Create and initialize environment
- `liftCapturedVars(n, owner, d, c)`: Transform AST to use environments
- `accessViaEnvParam(g, n, owner)`: Access captured var via `:envP`
- `accessViaEnvVar(n, owner, d, c)`: Access via local env variable
- `symToClosure(n, owner, d, c)`: Convert proc symbol to closure pair

**Algorithm:**

1. For each function that needs an environment:
   - Create env variable declaration
   - Add `new(env)` or `genCreateEnv(env)` call
   - Assign captured parameters to env fields
   - Set up `:up` field to parent environment
2. Transform variable accesses:
   - Replace captured var with `env.field` access
   - Navigate `:up` chain for nested captures
3. Transform procedure references:
   - Convert `proc_sym` to `(proc_sym, env)`
   - Create `nkClosure` node with environment

**Sources:** [compiler/lambdalifting.nim:518-795]()

## Closure Creation Examples

### Simple Closure

**Original Code:**
```nim
proc outer() =
  var x = 0
  proc inner() = echo x
  inner()
```

**After Lambda Lifting (conceptual):**

```mermaid
graph TB
    subgraph "Transformed outer()"
        EnvDecl["var :env: ref EnvObj<br/>new(:env)<br/>:env.x = 0"]
        InnerCall["inner(:env)"]
    end
    
    subgraph "Transformed inner(:envP)"
        Access["echo :envP.x"]
    end
    
    EnvDecl --> InnerCall
    InnerCall -.calls.-> Access
    
    subgraph "EnvObj Type"
        XField["x: int"]
    end
```

**Sources:** [compiler/lambdalifting.nim:22-73]()

### Nested Closures with Up-Chain

When closures are nested multiple levels deep, the `:up` field creates a chain:

```mermaid
graph TB
    A["outer env"]
    B["middle env"]
    C["inner env"]
    
    B -->|":up"| A
    C -->|":up"| B
    
    A -.-> A1["captured from outer"]
    B -.-> B1["captured from middle"]
    C -.-> C1["captured from inner"]
    
    C -->|"access outer var"| B
    B -->|"via :up chain"| A
```

The compiler generates code to traverse this chain: `envP.up.up.var` to access variables from multiple levels up.

**Sources:** [compiler/lambdalifting.nim:350-380](), [compiler/lambdalifting.nim:529-546]()

## Closure Iterators

Closure iterators are iterators with calling convention `ccClosure`. They require special handling because they must maintain state across calls and support `yield` statements.

### State Field

The environment object for a closure iterator always includes a `:state` field as the first field. This field is of type `tyRange` from -1 to 0 initially, and tracks which state the iterator is in.

| State Value | Meaning |
|-------------|---------|
| -1 | Iterator finished |
| 0 | Initial state / first entry |
| N > 0 | Nth state after a yield |

**Sources:** [compiler/lambdalifting.nim:134-149](), [compiler/closureiters.nim:36-41]()

### Integration with Closure Iterators

Lambda lifting occurs before the closure iterator transformation. The sequence is:

1. **Lambda lifting**: Creates environment with `:state` field placeholder
2. **Closure iterator transformation**: Fills in state machine logic (see [Closure Iterators](#2.4.2))

When an iterator references another iterator, `liftIterSym` creates the nested closure:

**Sources:** [compiler/lambdalifting.nim:252-278]()

## Key Operations and Helpers

### Environment Creation

```mermaid
graph LR
    CreateEnvObj["createEnvObj<br/>(creates tyObject)"]
    NewRef["newType(tyRef)<br/>(wraps in reference)"]
    AddField["addField/addUniqueField<br/>(add captured vars)"]
    CreateState["createStateField<br/>(for iterators)"]
    
    CreateEnvObj --> CreateState
    CreateState --> AddField
    AddField --> NewRef
```

Functions:
- `createEnvObj(g, idgen, owner, info)`: Creates the object type
- `createStateField(g, iter, idgen)`: Adds `:state` field for iterators
- `addField(obj, s, cache, idgen)`: Adds captured variable as field
- `addUniqueField(obj, s, cache, idgen)`: Avoids duplicate fields

**Sources:** [compiler/lambdalifting.nim:151-156](), [compiler/lowerings.nim:213-246]()

### Environment Access

Two patterns for accessing environment fields:

1. **Via Parameter** (`accessViaEnvParam`): Used inside the closure itself
   - Access the `:envP` hidden parameter
   - Dereference and get field
   - Traverse `:up` chain if needed

2. **Via Local Variable** (`accessViaEnvVar`): Used in the owner function
   - Access local `:env` variable
   - Used before closure is called

**Sources:** [compiler/lambdalifting.nim:529-546](), [compiler/lambdalifting.nim:696-707]()

### Closure Pair Construction

The `makeClosure` function creates the `nkClosure` node:

```mermaid
graph TB
    MakeClosure["makeClosure(g, idgen, prc, env, info)"]
    
    CreateNode["newNodeIT(nkClosure, info, prc.typ)"]
    AddProc["add(newSymNode(prc))"]
    AddEnv["add(env or nkNilLit)"]
    CreateOps["createTypeBoundOps<br/>(for =copy, =destroy)"]
    
    MakeClosure --> CreateNode
    CreateNode --> AddProc
    AddProc --> AddEnv
    AddEnv --> CreateOps
```

Special case: If `env` is `nil`, a `nkNilLit` is used (for non-capturing closures).

**Sources:** [compiler/lambdalifting.nim:219-232]()

## Integration with Transformations

### Entry Points

Lambda lifting is invoked from the transformer (`transf.nim`) at several points:

| Call Site | Purpose |
|-----------|---------|
| `transformSymAux` | Handle closure-typed symbols and iterators |
| `transformFor` | Lift for-loop with closure iterator |
| `generateThunk` | Create thunk for proc-to-closure conversion |

**Sources:** [compiler/transf.nim:123-180](), [compiler/transf.nim:757-876]()

### For Loop Lifting

For loops with closure iterators need special handling via `liftForLoop`:

```mermaid
graph TB
    ForStmt["nkForStmt<br/>(for x in iter(): body)"]
    
    CheckIter["Check if iter is closure"]
    NoLift["Regular inline"]
    DoLift["lambdalifting.liftForLoop"]
    
    CreateEnv["Create environment for loop vars"]
    TransformIter["Transform iterator call"]
    TransformBody["Transform loop body"]
    
    ForStmt --> CheckIter
    CheckIter -->|"not closure"| NoLift
    CheckIter -->|"is closure"| DoLift
    DoLift --> CreateEnv
    CreateEnv --> TransformIter
    TransformIter --> TransformBody
```

**Sources:** [compiler/transf.nim:757-776](), [compiler/lambdalifting.nim:796-861]()

## Restrictions and Illegal Captures

Not all variables can be captured. The compiler enforces restrictions through `illegalCapture`:

| Restriction | Reason |
|-------------|--------|
| View types (`tyLent`, `tyVar`, `tySink`, `tyOpenArray`) | Would violate memory safety |
| `skResult` | Result variable has special semantics |

When an illegal capture is detected, an error is reported via `localError`.

**Sources:** [compiler/lambdalifting.nim:195-202](), [compiler/lambdalifting.nim:281-295]()

## Backend Considerations

### C/C++ Backend

The C backend generates:
- Environment structs as C structs
- Closure as a struct with function pointer and env pointer
- Access to captured variables via pointer dereference

The `:state` field for iterators must be the first field (C codegen depends on this).

**Sources:** [compiler/closureiters.nim:36-41]()

### JavaScript Backend

With `jsNoLambdaLifting` legacy feature, lambda lifting is disabled for JavaScript to use native closures. Otherwise, the same transformation applies.

**Sources:** [compiler/lambdalifting.nim:233-236](), [compiler/transf.nim:536]()

## Memory Management

Environment objects are reference types, so they participate in memory management:

- **Reference Counting (ARC/ORC)**: Environments are ref-counted
- **Type-Bound Operations**: `createTypeBoundOps` generates `=destroy`, `=copy`, etc.
- **Owned References**: With `--newruntime`, environments can be `tyOwned`

The `sfInjectDestructors` flag is set when type-bound operations are needed.

**Sources:** [compiler/lambdalifting.nim:229-232](), [compiler/lambdalifting.nim:238-244]()

## Summary Flow

```mermaid
graph TB
    Start["AST after<br/>Semantic Analysis"]
    
    Transform["transformBody<br/>(transf.nim)"]
    
    Detect["Detection Pass<br/>detectCapturedVars"]
    
    Decision{{"Closures<br/>needed?"}}
    
    Lift["Lifting Pass<br/>liftCapturedVars"]
    
    CreateClosure["makeClosure<br/>Create closure pairs"]
    
    Done["Transformed AST<br/>Ready for codegen"]
    
    Start --> Transform
    Transform --> Detect
    Detect --> Decision
    Decision -->|"No"| Done
    Decision -->|"Yes"| Lift
    Lift --> CreateClosure
    CreateClosure --> Done
    
    style Decision fill:#fff
```

**Sources:** [compiler/transf.nim:37-39](), [compiler/lambdalifting.nim:297-861]()

---

# Page: Closure Iterators

# Closure Iterators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/closureiters.nim](compiler/closureiters.nim)
- [compiler/guards.nim](compiler/guards.nim)
- [compiler/lambdalifting.nim](compiler/lambdalifting.nim)
- [compiler/lowerings.nim](compiler/lowerings.nim)
- [compiler/semparallel.nim](compiler/semparallel.nim)
- [compiler/transf.nim](compiler/transf.nim)
- [lib/pure/concurrency/threadpool.nim](lib/pure/concurrency/threadpool.nim)
- [lib/system/embedded.nim](lib/system/embedded.nim)
- [tests/async/t23602.nim](tests/async/t23602.nim)
- [tests/destructor/tuse_ownedref_after_move.nim](tests/destructor/tuse_ownedref_after_move.nim)
- [tests/iter/titer_issues.nim](tests/iter/titer_issues.nim)
- [tests/iter/tyieldintry.nim](tests/iter/tyieldintry.nim)

</details>



## Purpose and Scope

This page describes the closure iterator transformation pass in the Nim compiler, which converts iterators with `{.closure.}` calling convention into state machines. This transformation enables iterators to be paused and resumed, supporting the `yield` statement and exception handling within iterators. For general closure creation and environment management, see [Lambda Lifting and Closures](#2.4.1). For memory management in transformed code, see [Destructor Injection and Move Optimization](#2.4.3).

**Sources:** [compiler/closureiters.nim:1-139]()

## Overview

Closure iterators in Nim are iterators that can be stored, passed around, and resumed later. The compiler transforms these iterators by splitting their body into multiple states at each `yield` statement, creating a state machine controlled by a `:state` field in the closure environment.

```mermaid
graph TB
    Source["Source: Closure Iterator<br/>with yield statements"]
    Transform["closureiters.nim<br/>State Splitting"]
    StateMachine["State Machine Code<br/>case :state of..."]
    LambdaLift["lambdalifting.nim<br/>Environment Creation"]
    CodeGen["Code Generation<br/>(cgen.nim/jsgen.nim)"]
    
    Source --> Transform
    Transform --> StateMachine
    StateMachine --> LambdaLift
    LambdaLift --> CodeGen
    
    Transform -.-> StateVar[":state field<br/>(first in env)"]
    Transform -.-> ExcSupport[":curExcLevel<br/>:finallyPath<br/>exception table"]
```

**Sources:** [compiler/closureiters.nim:1-139](), [compiler/transf.nim:39](), [compiler/lambdalifting.nim:134-165]()

## Basic State Machine Transformation

The core transformation splits the iterator body at each `yield` statement, creating a separate state for each segment of code. Each state is assigned a numeric label starting from 0, and execution flow is controlled by the `:state` variable.

### Transformation Example

Given this closure iterator:

```nim
iterator example(): int {.closure.} =
  echo "start"
  yield 1
  echo "middle"
  yield 2
  echo "end"
```

The transformer creates this structure:

```mermaid
graph TB
    Entry["Entry: :state = 0"]
    State0["State 0:<br/>echo 'start'<br/>:state = 1<br/>return 1"]
    State1["State 1:<br/>echo 'middle'<br/>:state = 2<br/>return 2"]
    State2["State 2:<br/>echo 'end'<br/>:state = -1"]
    StateNeg1["State -1:<br/>Finished<br/>return"]
    
    Entry --> State0
    State0 -->|next call| State1
    State1 -->|next call| State2
    State2 -->|next call| StateNeg1
```

**Sources:** [compiler/closureiters.nim:14-38]()

## Key Data Structures

### Context (Ctx)

The transformation context tracks all information needed during the state splitting process:

| Field | Type | Purpose |
|-------|------|---------|
| `g` | `ModuleGraph` | Access to compiler graph |
| `fn` | `PSym` | The iterator being transformed |
| `states` | `seq[State]` | Accumulated states during transformation |
| `stateLoopLabel` | `PSym` | Label for breaking between states |
| `hasExceptions` | `bool` | Whether iterator contains yield in try |
| `curExcLandingState` | `PNode` | Current exception handler state |
| `finallyPathStack` | `seq[FinallyTarget]` | Stack of finally blocks |
| `tmpResultSym` | `PSym` | Temp for return values in finally |
| `curExcLevelSym` | `PSym` | Current exception nesting level |
| `finallyPathSym` | `PSym` | Array controlling finally exit paths |

**Sources:** [compiler/closureiters.nim:163-180]()

### State Object

Each state represents a code segment between yields:

| Field | Type | Purpose |
|-------|------|---------|
| `label` | `PNode` | Integer literal state index |
| `body` | `PNode` | Code to execute in this state |
| `excLandingState` | `PNode` | Exception handler for this state |
| `inlinable` | `bool` | Whether state can be inlined |
| `deletable` | `bool` | Whether state can be eliminated |

**Sources:** [compiler/closureiters.nim:156-162]()

## Exception Handling

When a closure iterator contains a `yield` inside a `try` block, the transformation becomes significantly more complex. The system generates exception tables, tracks exception levels, and manages finally block execution paths.

```mermaid
graph TB
    subgraph "Exception Support Infrastructure"
        ExcTable["Exception Table<br/>exceptionTable[stateIdx] = handlerStateIdx"]
        CurExcLevel[":curExcLevel env field<br/>tracks exception nesting"]
        FinallyPath[":finallyPath env field<br/>array of exit states"]
        TmpResult[":tmpResult env field<br/>stores return value"]
    end
    
    subgraph "State Wrapping"
        OuterTry["Outer try block<br/>wraps entire state machine"]
        CatchBlock["Catch block<br/>:state = exceptionTable[:state]<br/>:tmp = getCurrentException()"]
        PushExc["pushCurrentException(:tmp)"]
    end
    
    ExcTable --> CatchBlock
    CurExcLevel --> FinallyExit["Finally exit logic"]
    FinallyPath --> FinallyExit
    TmpResult --> ReturnInFinally["Return in finally"]
    
    OuterTry --> CatchBlock
    CatchBlock --> PushExc
```

**Sources:** [compiler/closureiters.nim:58-139]()

### Exception Table

The exception table is a compile-time constant array mapping each state index to its exception landing state. This allows the runtime exception handler to jump to the correct `except` or `finally` block.

- States in `try` blocks → exception table points to `except` or `finally` state
- States in `except` blocks → exception table points to `finally` state  
- States in `finally` blocks → exception table points to next finally or 0
- Other states → exception table entry is 0 (no handler)

**Sources:** [compiler/closureiters.nim:59-66]()

### Finally Path Management

The `:finallyPath` array controls how finally blocks exit. Each entry corresponds to a finally nesting level and stores the state to jump to after the finally completes:

| Situation | `:finallyPath[level]` Value |
|-----------|---------------------------|
| Normal flow | State after finally |
| Exception caught in except | State after finally |
| Return statement | 0 (special exit marker) |
| Break statement | Target block's exit state |

**Sources:** [compiler/closureiters.nim:67-70](), [compiler/closureiters.nim:229-243]()

### Exception Level Tracking

The `:curExcLevel` field tracks exception nesting depth:

```mermaid
graph LR
    A["Enter try block<br/>set :finallyPath"] --> B["Exception raised"]
    B --> C["Catch handler<br/>dec :curExcLevel"]
    C --> D{":curExcLevel == 0?"}
    D -->|Yes| E["No outer exception<br/>can proceed normally"]
    D -->|No| F["Outer exception active<br/>must re-raise"]
```

**Sources:** [compiler/closureiters.nim:68](), [compiler/closureiters.nim:245-249](), [compiler/closureiters.nim:301-314]()

## Return Statement Transformation

Return statements within try/except/finally blocks require special handling to ensure all finally blocks execute before exiting:

### Return in Try/Except/Finally

Original code:
```nim
iterator example(): int {.closure.} =
  try:
    yield 1
    return 5
  finally:
    echo "cleanup"
```

Transformed to:
1. Store return value: `:tmpResult = 5`
2. Set finally paths: `:finallyPath[0] = 0` (bottom finally exits)
3. Jump to innermost finally state
4. Finally checks `:finallyPath` and exits or continues

**Sources:** [compiler/closureiters.nim:82-88](), [compiler/closureiters.nim:211-214]()

## Statement List Expression Lowering

When a `nkStmtListExpr` contains a `yield`, it must be lowered into separate statements before state splitting can proceed:

Before lowering:
```nim
let x = (yield 1; 2)
if x == 2:
  yield 3
```

After lowering:
```nim
yield 1
:tmpSlLower = 2
let x = :tmpSlLower
if x == 2:
  yield 3
```

**Sources:** [compiler/closureiters.nim:42-57](), [compiler/closureiters.nim:280-286](), [compiler/closureiters.nim:461-560]()

## Implementation Details

### State Creation and Management

```mermaid
graph TB
    NewState["newState(ctx, body, label)<br/>Creates State object"]
    AddToSeq["Add to ctx.states seq"]
    SetExcLanding["Set excLandingState<br/>from ctx.curExcLandingState"]
    
    NewState --> AddToSeq
    NewState --> SetExcLanding
    
    StateAccess["newStateAccess(ctx)<br/>Generates :state field access"]
    StateAssign["newStateAssgn(ctx, toValue)<br/>Generates :state = X"]
    
    StateAccess -.->|used by| StateAssign
```

**Sources:** [compiler/closureiters.nim:187-194](), [compiler/closureiters.nim:253-261]()

### Environment Variable Management

The transformation creates several special environment variables when needed:

| Variable | Created When | Purpose |
|----------|--------------|---------|
| `:state` | Always | Current state index (first field in env) |
| `:tmpResult` | Return in try/finally | Store return value |
| `:curExcLevel` | Yield in try | Track exception depth |
| `:finallyPath` | Finally with yield | Control finally exit paths |
| `:tmpSlLowerN` | StmtListExpr with yield | Temporary for expression results |

**Sources:** [compiler/closureiters.nim:196-248]()

### State Loop Structure

The final transformed iterator body is wrapped in a labeled loop that allows jumping between states:

```mermaid
graph TB
    EnterIter["Enter Iterator"]
    StateLoop["while true:<br/>:stateLoop"]
    CaseStmt["case :state"]
    State0["of 0: ..."]
    State1["of 1: ..."]
    StateN["of N: ..."]
    ElseReturn["else: return"]
    BreakLoop["break :stateLoop"]
    
    EnterIter --> StateLoop
    StateLoop --> CaseStmt
    CaseStmt --> State0
    CaseStmt --> State1
    CaseStmt --> StateN
    CaseStmt --> ElseReturn
    
    State0 -.->|may contain| BreakLoop
    State1 -.->|may contain| BreakLoop
    StateN -.->|may contain| BreakLoop
    
    BreakLoop --> StateLoop
```

**Sources:** [compiler/closureiters.nim:1012-1106]()

## Integration with Compiler Pipeline

Closure iterator transformation is called from the general AST transformer (`transf.nim`) and integrates with lambda lifting:

```mermaid
graph TB
    subgraph "Semantic Analysis (sempass2.nim)"
        SemPass["Type checking<br/>Effect analysis"]
        CreateOps["createTypeBoundOps<br/>for closure types"]
    end
    
    subgraph "AST Transformation (transf.nim)"
        TransformSym["transformSym checks<br/>if s.kind == skIterator"]
        CheckCC["if s.typ.callConv == ccClosure"]
        LiftIter["liftIterSym"]
    end
    
    subgraph "Closure Iterator Transform (closureiters.nim)"
        TransformBody["transformBody<br/>with {useCache}"]
        SplitStates["Split body at yields"]
        GenStates["Generate state machine"]
        WrapException["Wrap in exception handler<br/>if hasExceptions"]
    end
    
    subgraph "Lambda Lifting (lambdalifting.nim)"
        CreateEnv["createEnvObj<br/>adds :state field first"]
        AddEnvParam["addHiddenParam<br/>:envP parameter"]
        CreateClosure["makeClosure<br/>(proc, env) tuple"]
    end
    
    SemPass --> CreateOps
    CreateOps --> TransformSym
    TransformSym --> CheckCC
    CheckCC -->|Yes| LiftIter
    LiftIter --> TransformBody
    
    TransformBody --> SplitStates
    SplitStates --> GenStates
    GenStates --> WrapException
    
    WrapException --> CreateEnv
    CreateEnv --> AddEnvParam
    AddEnvParam --> CreateClosure
```

**Sources:** [compiler/transf.nim:123-133](), [compiler/lambdalifting.nim:134-165](), [compiler/lambdalifting.nim:252-277](), [compiler/closureiters.nim:951-1106]()

### State Field Position

The `:state` field is always the first field in the closure environment object. This is a requirement that the C code generator depends on for correct closure iterator operation:

**Sources:** [compiler/closureiters.nim:39-40](), [compiler/lambdalifting.nim:144-156]()

## Special Cases and Optimizations

### Control Flow Statements

Break and continue statements within loops that contain yields require special handling:

- **Break**: Must check if breaking out of a loop or block, may need to trigger finally blocks
- **Continue**: Converted to break with appropriate state transitions
- **Return**: Must execute all finally blocks in reverse order before exiting

**Sources:** [compiler/closureiters.nim:749-824]()

### Nested Iterators

When a closure iterator calls another closure iterator, each maintains its own state:

```mermaid
graph TB
    OuterIter["Outer Iterator<br/>:state in outer :env"]
    InnerIter["Inner Iterator<br/>:state in inner :env"]
    OuterCallsInner["Outer yields from inner"]
    
    OuterIter --> OuterCallsInner
    OuterCallsInner --> InnerIter
    InnerIter -.->|separate state| OuterIter
```

**Sources:** [tests/iter/titer_issues.nim:215-224]()

### Inlining and Deletion

Some states can be optimized away:

- **Inlinable states**: Simple states with no branches that can be merged with previous state
- **Deletable states**: Empty states that just jump to next state

**Sources:** [compiler/closureiters.nim:156-162]()

## Testing and Validation

Key test cases demonstrate the transformation correctness:

| Test File | Coverage |
|-----------|----------|
| `tests/iter/tyieldintry.nim` | Exception handling with yields |
| `tests/iter/titer_issues.nim` | Various iterator patterns and edge cases |
| `tests/async/t23602.nim` | Async/await interaction with exceptions |

**Sources:** [tests/iter/tyieldintry.nim:1-47](), [tests/iter/titer_issues.nim:1-47]()

---

# Page: Destructor Injection and Move Optimization

# Destructor Injection and Move Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/dfa.nim](compiler/dfa.nim)
- [compiler/injectdestructors.nim](compiler/injectdestructors.nim)
- [compiler/liftdestructors.nim](compiler/liftdestructors.nim)
- [compiler/sempass2.nim](compiler/sempass2.nim)
- [compiler/typeallowed.nim](compiler/typeallowed.nim)
- [compiler/varpartitions.nim](compiler/varpartitions.nim)
- [tests/arc/tarcmisc.nim](tests/arc/tarcmisc.nim)
- [tests/arc/tmovebug.nim](tests/arc/tmovebug.nim)
- [tests/arc/topt_no_cursor.nim](tests/arc/topt_no_cursor.nim)
- [tests/arc/trtree.nim](tests/arc/trtree.nim)
- [tests/destructor/t7346.nim](tests/destructor/t7346.nim)
- [tests/destructor/tmove_objconstr.nim](tests/destructor/tmove_objconstr.nim)
- [tests/destructor/tobjfield_analysis.nim](tests/destructor/tobjfield_analysis.nim)
- [tests/destructor/tuse_result_prevents_sinks.nim](tests/destructor/tuse_result_prevents_sinks.nim)
- [tests/views/tcan_compile_nim.nim](tests/views/tcan_compile_nim.nim)
- [tests/views/tdont_mutate.nim](tests/views/tdont_mutate.nim)

</details>



This document describes the AST transformation pass that implements Nim's ARC (Automatic Reference Counting) and ORC (Owned References Counting) memory management through destructor injection and copy-to-move optimization. For information about the semantic analysis that determines which types need memory management operations, see [Effects and Data Flow Analysis](#2.3.2). For details on how type-bound operations are invoked in generated code, see [C/C++ Code Generation](#2.5.1).

## Purpose and Scope

The destructor injection system transforms Nim's AST to insert explicit memory management operations (`=destroy`, `=copy`, `=sink`, `=wasMoved`) for types with custom destructors. It optimizes away unnecessary copies by detecting when variables can be moved instead, based on liveness analysis. This transformation occurs after all semantic analysis and before code generation, ensuring that memory management is explicit and predictable.

The system operates through three main components:
1. **Type-bound operation generation** - Creates default implementations of memory management operations
2. **Data flow analysis** - Constructs control flow graphs to determine variable lifetimes
3. **Destructor injection** - Inserts explicit operation calls and performs move optimization

## System Architecture

```mermaid
graph TB
    subgraph "Input: Typed AST"
        TypedAST["Typed AST<br/>with type info"]
        TypeInfo["Type metadata<br/>hasDestructor flags"]
    end
    
    subgraph "Phase 1: Type-Bound Operation Generation"
        CreateOps["createTypeBoundOps<br/>sempass2.nim:128"]
        LiftDest["produceSym + fillBody<br/>liftdestructors.nim:42-41"]
        
        GenDestroy["Generate =destroy"]
        GenCopy["Generate =copy"]
        GenSink["Generate =sink"]
        GenWasMoved["Generate =wasMoved"]
        
        CreateOps --> LiftDest
        LiftDest --> GenDestroy
        LiftDest --> GenCopy
        LiftDest --> GenSink
        LiftDest --> GenWasMoved
    end
    
    subgraph "Phase 2: Data Flow Analysis"
        ConstructCfg["constructCfg<br/>dfa.nim:479"]
        CFG["Control Flow Graph<br/>seq[Instr]"]
        IsLastRead["isLastRead analysis<br/>injectdestructors.nim:100"]
        
        ConstructCfg --> CFG
        CFG --> IsLastRead
    end
    
    subgraph "Phase 3: Destructor Injection"
        InjectPass["p(n, c, s, mode)<br/>injectdestructors.nim:84"]
        
        Decision{"Copy or Move?"}
        MoveOrCopy["moveOrCopy<br/>injectdestructors.nim:90"]
        
        GenSinkCall["genSink<br/>injectdestructors.nim:288"]
        GenCopyCall["genCopy<br/>injectdestructors.nim:354"]
        GenDestroyCall["genDestroy<br/>injectdestructors.nim:264"]
        GenWasMovedCall["genWasMoved<br/>injectdestructors.nim:405"]
        
        InjectPass --> MoveOrCopy
        MoveOrCopy --> Decision
        Decision -->|"Last read"| GenSinkCall
        Decision -->|"Not last read"| GenCopyCall
        GenSinkCall --> GenWasMovedCall
        GenDestroyCall
    end
    
    subgraph "Phase 4: Scope Management"
        ScopeObj["Scope object<br/>injectdestructors.nim:43-52"]
        VarsList["vars: seq[PSym]<br/>Temporaries to declare"]
        WasMovedList["wasMoved: seq[PNode]<br/>Reset calls"]
        FinalList["final: seq[PNode]<br/>Destructors (LIFO)"]
        
        ScopeObj --> VarsList
        ScopeObj --> WasMovedList
        ScopeObj --> FinalList
    end
    
    subgraph "Output"
        TransformedAST["Transformed AST<br/>with explicit ops"]
    end
    
    TypedAST --> CreateOps
    TypeInfo --> CreateOps
    TypedAST --> InjectPass
    IsLastRead --> Decision
    InjectPass --> ScopeObj
    ScopeObj --> TransformedAST
```

**Sources:** [compiler/injectdestructors.nim:1-100](), [compiler/sempass2.nim:1-145](), [compiler/liftdestructors.nim:1-50](), [compiler/dfa.nim:1-100]()

## Type-Bound Operation Generation

The `liftdestructors` module generates default implementations of memory management operations for types that need them. This happens during semantic analysis when a type is first marked as requiring destructor support.

### Generation Process

```mermaid
graph TB
    Start["createTypeBoundOps<br/>sempass2.nim:128"]
    CheckOp{"Op already<br/>generated?"}
    ProduceSym["produceSym<br/>liftdestructors.nim:42"]
    
    CreateCtx["Create TLiftCtx<br/>liftdestructors.nim:23-34"]
    FillBody["fillBody<br/>liftdestructors.nim:41"]
    
    RecurseFields["Process type structure"]
    
    subgraph "Type Structure Handlers"
        FillTuple["fillBodyTup<br/>For tuples"]
        FillObj["fillBodyObjT<br/>For objects"]
        FillSeq["fillSeqOp<br/>For sequences"]
    end
    
    GenOp["genOp/newHookCall<br/>Generate operation call"]
    SetAttached["setAttachedOp<br/>Store in type metadata"]
    
    Start --> CheckOp
    CheckOp -->|"No"| ProduceSym
    CheckOp -->|"Yes"| End["Return existing"]
    ProduceSym --> CreateCtx
    CreateCtx --> FillBody
    FillBody --> RecurseFields
    RecurseFields --> FillTuple
    RecurseFields --> FillObj
    RecurseFields --> FillSeq
    FillTuple --> GenOp
    FillObj --> GenOp
    FillSeq --> GenOp
    GenOp --> SetAttached
    SetAttached --> End
```

### Operation Types

| Operation | Purpose | Signature |
|-----------|---------|-----------|
| `=destroy` | Free resources | `proc(x: var T)` or `proc(x: sink T)` |
| `=copy` / `=` | Deep copy | `proc(x: var T, y: T)` |
| `=sink` | Move with destruction | `proc(x: var T, y: T)` |
| `=wasMoved` | Reset moved-from object | `proc(x: var T)` |
| `=dup` | Duplicate for sink param | `proc(x: T): T` |

The generation logic recursively processes type structure:

- **Tuples**: Generate operations for each element at compile-time indices
- **Objects**: Process fields in order (reverse order for destructors per [liftdestructors.nim:221-226]())
- **Object variants (case objects)**: Generate case statements to handle active branch
- **Sequences/strings**: Use built-in memory management operations
- **Refs**: Integrate with cycle collector for ORC

**Sources:** [compiler/liftdestructors.nim:1-100](), [compiler/liftdestructors.nim:221-312](), [compiler/liftdestructors.nim:600-632]()

## Data Flow Analysis and Control Flow Graphs

The `dfa` module constructs control flow graphs (CFGs) that linearize the AST into a sequence of instructions, enabling liveness analysis for move optimization.

### Control Flow Graph Structure

```mermaid
graph LR
    subgraph "Instruction Types"
        Goto["goto<br/>Unconditional jump<br/>dest: int"]
        Fork["fork<br/>Conditional jump<br/>dest: int"]
        Loop["loop<br/>Backward jump<br/>dest: int"]
        Def["def<br/>Variable definition<br/>n: PNode"]
        Use["use<br/>Variable use<br/>n: PNode"]
    end
    
    subgraph "CFG Construction"
        Gen["gen(c, n)<br/>dfa.nim:411"]
        GenIf["genIf - if statements"]
        GenWhile["genWhile - loops"]
        GenCase["genCase - case statements"]
        GenTry["genTry - exception handling"]
    end
    
    subgraph "Liveness Analysis"
        IsLastRead["isLastReadImpl<br/>injectdestructors.nim:100"]
        TraverseCFG["Traverse from use site"]
        CheckAliases["Check for aliases"]
        CheckDefs["Check for redefinitions"]
    end
    
    Gen --> GenIf
    Gen --> GenWhile
    Gen --> GenCase
    Gen --> GenTry
    
    GenIf --> Fork
    GenWhile --> Loop
    GenCase --> Fork
    GenTry --> Fork
    
    Fork --> IsLastRead
    Loop --> IsLastRead
    Def --> IsLastRead
    Use --> IsLastRead
```

### Last Read Detection Algorithm

The `isLastRead` analysis determines if a variable usage is its final read before destruction or reassignment. The algorithm:

1. **Construct CFG**: Build linearized instruction sequence for the procedure ([dfa.nim:479-491]())
2. **Find use instruction**: Locate the specific variable usage in the CFG
3. **Traverse forward paths**: Follow all possible execution paths from the use site
4. **Check each instruction**:
   - `use`: If aliases with target variable → not last read
   - `def`: If overwrites target → last read on this path
   - `def`: If partially overwrites → not last read
   - `loop`: Handle backward jumps with cycle detection
   - `fork`: Recursively check both branches
5. **Return result**: Last read only if true on all paths

**Sources:** [compiler/dfa.nim:1-100](), [compiler/dfa.nim:411-461](), [compiler/injectdestructors.nim:100-176]()

## Destructor Injection and Move Optimization

The `injectdestructors` module performs the main AST transformation pass, inserting explicit memory management operations and optimizing copies to moves.

### Core Data Structures

```mermaid
classDiagram
    class Con {
        +PSym owner
        +ControlFlowGraph g
        +ModuleGraph graph
        +int inLoop
        +int inSpawn
        +IntSet uninit
        +IdGenerator idgen
        +PNode body
    }
    
    class Scope {
        +seq[PSym] vars
        +seq[PNode] wasMoved
        +seq[PNode] final
        +seq[PSym] locals
        +PNode body
        +bool needsTry
        +ptr Scope parent
    }
    
    class ProcessMode {
        <<enumeration>>
        normal
        consumed
        sinkArg
    }
    
    class MoveOrCopyFlag {
        <<enumeration>>
        IsDecl
        IsExplicitSink
        IsReturn
    }
    
    Con --> Scope : manages
    Con --> ProcessMode : uses
    Scope --> MoveOrCopyFlag : affects
```

### Transformation Flow

```mermaid
graph TB
    Start["p(n, c, s, mode)<br/>Process node"]
    
    CheckKind{"Node kind?"}
    
    subgraph "Assignment Handling"
        Asgn["nkAsgn/nkFastAsgn"]
        ProcessRHS["Process RHS<br/>p(n[1], c, s, consumed)"]
        MoveOrCopy["moveOrCopy(dest, ri, c, s)<br/>injectdestructors.nim:90"]
        
        CheckFirst{"isFirstWrite?<br/>nfFirstWrite flag"}
        CheckLast{"isLastRead?<br/>CFG analysis"}
        CheckCursor{"isCursor?<br/>sfCursor flag"}
        
        FastAsgn["nkFastAsgn<br/>Bitwise copy"]
        GenSink["genSink<br/>Move semantics"]
        GenCopy["genCopy<br/>Copy semantics"]
        
        Asgn --> ProcessRHS
        ProcessRHS --> MoveOrCopy
        MoveOrCopy --> CheckFirst
        CheckFirst -->|"Yes"| FastAsgn
        CheckFirst -->|"No"| CheckLast
        CheckLast -->|"Yes"| CheckCursor
        CheckCursor -->|"No cursor"| GenSink
        CheckCursor -->|"Cursor"| GenCopy
        CheckLast -->|"No"| GenCopy
    end
    
    subgraph "Variable Declaration"
        VarDecl["nkVarSection"]
        RegVar["registerVariable<br/>Add to scope"]
        InitValue["Process initializer"]
        PVarTop["pVarTopLevel<br/>Add destructor to scope.final"]
    end
    
    subgraph "Scope Handling"
        Block["nkBlockStmt/nkIfStmt"]
        NestedScope["nestedScope<br/>Create child scope"]
        ProcessScope["processScope<br/>injectdestructors.nim:584"]
        
        DeclVars["Declare temporaries"]
        ExecBody["Execute body"]
        ExecWasMoved["Execute wasMoved calls"]
        ExecDest["Execute destructors<br/>reverse order"]
    end
    
    Start --> CheckKind
    CheckKind --> Asgn
    CheckKind --> VarDecl
    CheckKind --> Block
    
    VarDecl --> RegVar
    RegVar --> InitValue
    InitValue --> PVarTop
    
    Block --> NestedScope
    NestedScope --> ProcessScope
    ProcessScope --> DeclVars
    DeclVars --> ExecBody
    ExecBody --> ExecWasMoved
    ExecWasMoved --> ExecDest
```

### Scope-Based Memory Management

Each lexical scope tracks variables that need cleanup:

1. **vars**: Temporary variables to declare in a `nkVarSection`
2. **wasMoved**: `=wasMoved` calls to reset moved variables
3. **final**: Destructor calls to execute on scope exit (LIFO order)
4. **needsTry**: Whether to wrap in try-finally for exception safety

On scope exit, the transformation generates ([injectdestructors.nim:584-604]()):

```
nkStmtList
  nkVarSection
    # Declare temporaries
  nkTryStmt (if needsTry)
    # Body statements
  nkFinally
    # wasMoved calls
    # Destructor calls (reverse order)
```

**Sources:** [compiler/injectdestructors.nim:43-52](), [compiler/injectdestructors.nim:84-90](), [compiler/injectdestructors.nim:288-310](), [compiler/injectdestructors.nim:584-604]()

## Move vs Copy Decision Logic

The `moveOrCopy` function determines whether to perform a move or copy operation based on several factors:

### Decision Tree

```mermaid
graph TD
    Start["moveOrCopy(dest, ri, c, s, flags)"]
    
    CheckUnpacked{"isFullyUnpackedTuple?"}
    CheckDecl{"IsDecl flag?"}
    CheckFirstWrite{"isFirstWrite<br/>&&<br/>isAnalysableFieldAccess?"}
    CheckNoInit{"isNoInit?"}
    CheckReturn{"IsReturn flag?"}
    
    CheckLastRead{"isLastRead(ri, c, s)?"}
    CheckCursor{"isCursor(ri)?"}
    
    FastAsgn["nkFastAsgn<br/>Optimized bitcopy"]
    GenSink["genSink<br/>Call =sink or<br/>destroy+bitcopy"]
    GenCopy["genCopy<br/>Call =copy"]
    
    Start --> CheckUnpacked
    CheckUnpacked -->|"Yes"| FastAsgn
    CheckUnpacked -->|"No"| CheckDecl
    CheckDecl -->|"Yes"| FastAsgn
    CheckDecl -->|"No"| CheckFirstWrite
    CheckFirstWrite -->|"Yes"| FastAsgn
    CheckFirstWrite -->|"No"| CheckNoInit
    CheckNoInit -->|"Yes"| FastAsgn
    CheckNoInit -->|"No"| CheckReturn
    CheckReturn -->|"Yes"| FastAsgn
    CheckReturn -->|"No"| CheckLastRead
    
    CheckLastRead -->|"Yes"| CheckCursor
    CheckCursor -->|"No"| GenSink
    CheckCursor -->|"Yes"| GenCopy
    CheckLastRead -->|"No"| GenCopy
```

### Fast Assignment Conditions

A fast assignment (direct bitcopy without calling `=sink`) occurs when:

- Destination is a fully unpacked tuple temporary ([injectdestructors.nim:192-198]())
- `IsDecl` flag is set (first initialization)
- Destination is an analyzable field access with `nfFirstWrite` flag
- Destination has `sfNoInit` pragma
- Assignment is a return statement

Otherwise, the system checks if the source is its last read to decide between move and copy.

### genSink Implementation

The `genSink` function implements move semantics:

1. **Check for custom =sink**: If type has `attachedSink` operator, call it
2. **Default implementation**: 
   - If destination and source alias: create temporary, assign dest to temp, assign source to dest, destroy temp
   - Otherwise: call `=destroy(dest)`, then bitcopy source to dest
3. **Add cyclic marking**: For ORC, may add cycle detection flag

**Sources:** [compiler/injectdestructors.nim:90-310](), [compiler/injectdestructors.nim:171-176](), [compiler/injectdestructors.nim:288-310]()

## Integration with Code Generation

The transformed AST with explicit operation calls is passed to the code generation backends. The C backend generates corresponding C code for each operation.

### Generated Operation Patterns

| Nim Operation | Generated C Pattern |
|---------------|---------------------|
| `nkFastAsgn` | Direct memory copy |
| `=destroy(x)` | Call to `T__destroy_P(addr(x))` or `T__destroy_V(x)` |
| `=copy(x, y)` | Call to `T__copy_P(addr(x), y)` |
| `=sink(x, y)` | Call to `T__sink_P(addr(x), y)` |
| `=wasMoved(x)` | Call to `T__wasMoved_P(addr(x))` or `wasMoved(addr(x))` |

The backend determines whether to pass parameters by address based on the operation's signature ([injectdestructors.nim:229-236]()).

### Destructor Ordering

Destructors are executed in reverse order of construction (LIFO) to ensure correct destruction of dependent objects:

- Object fields destroyed in reverse order ([liftdestructors.nim:221-226]())
- Scope variables destroyed in reverse order ([injectdestructors.nim:595]())
- Base class destructors called after derived class fields

**Sources:** [compiler/injectdestructors.nim:229-262](), [compiler/liftdestructors.nim:141-153](), [compiler/cgen.nim:1-50]()

## Optimization Examples

### Example 1: Move Optimization

Original code:
```nim
proc foo(x: string): string =
  result = x & "suffix"
  return result
```

CFG analysis shows `result` is last read at return, enabling move:
```nim
proc foo(x: string): string =
  var tmp = x & "suffix"
  result = move(tmp)  # genSink, no =copy needed
  return result
```

### Example 2: Scope Cleanup

Original code:
```nim
proc bar() =
  var x = MyObj()
  doSomething(x)
```

Transformed with scope management:
```nim
proc bar() =
  var x: MyObj
  try:
    x = MyObj()
    doSomething(x)
  finally:
    =destroy(x)
```

### Example 3: Unpacked Tuple Optimization

Original code:
```nim
proc unpack(): (seq[int], seq[int]) =
  let tmp = (newSeq[int](), newSeq[int]())
  result = tmp
```

Since `tmp` is a fully unpacked tuple temporary, direct assignment:
```nim
proc unpack(): (seq[int], seq[int]) =
  let tmp = (newSeq[int](), newSeq[int]())
  result = tmp  # nkFastAsgn, no destructor on tmp
```

**Sources:** [tests/arc/topt_no_cursor.nim:1-100](), [tests/arc/tmovebug.nim:1-200](), [tests/destructor/tmove_objconstr.nim:1-100]()

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/cbuilderbase.nim](compiler/cbuilderbase.nim)
- [compiler/cbuilderdecls.nim](compiler/cbuilderdecls.nim)
- [compiler/cbuilderexprs.nim](compiler/cbuilderexprs.nim)
- [compiler/cbuilderstmts.nim](compiler/cbuilderstmts.nim)
- [compiler/ccgcalls.nim](compiler/ccgcalls.nim)
- [compiler/ccgexprs.nim](compiler/ccgexprs.nim)
- [compiler/ccgliterals.nim](compiler/ccgliterals.nim)
- [compiler/ccgreset.nim](compiler/ccgreset.nim)
- [compiler/ccgstmts.nim](compiler/ccgstmts.nim)
- [compiler/ccgthreadvars.nim](compiler/ccgthreadvars.nim)
- [compiler/ccgtrav.nim](compiler/ccgtrav.nim)
- [compiler/ccgtypes.nim](compiler/ccgtypes.nim)
- [compiler/ccgutils.nim](compiler/ccgutils.nim)
- [compiler/cgen.nim](compiler/cgen.nim)
- [compiler/cgendata.nim](compiler/cgendata.nim)
- [compiler/jsgen.nim](compiler/jsgen.nim)
- [compiler/pragmas.nim](compiler/pragmas.nim)
- [compiler/semfold.nim](compiler/semfold.nim)
- [compiler/vm.nim](compiler/vm.nim)
- [compiler/vmdef.nim](compiler/vmdef.nim)
- [compiler/vmgen.nim](compiler/vmgen.nim)
- [compiler/wordrecg.nim](compiler/wordrecg.nim)
- [lib/core/macros.nim](lib/core/macros.nim)
- [lib/system/jssys.nim](lib/system/jssys.nim)
- [tests/generics/taliashijack.nim](tests/generics/taliashijack.nim)
- [tests/pragmas/tcustom_pragma.nim](tests/pragmas/tcustom_pragma.nim)
- [tests/vm/ttypedesc.nim](tests/vm/ttypedesc.nim)
- [tests/vm/tvmmisc.nim](tests/vm/tvmmisc.nim)

</details>



This document describes the code generation phase of the Nim compiler, focusing on how the abstract syntax tree (AST) is transformed into target languages such as C and JavaScript. Code generation is the final major phase of compilation after parsing and semantic analysis. For information about the semantic analysis phase, see [Semantic Analysis](#2.2).

## Overview

The code generation system in Nim is responsible for translating the semantically analyzed AST into target language code. The compiler supports multiple backends, with C being the primary target and JavaScript as an alternative. Each backend has specialized modules for handling different aspects of code generation, such as types, expressions, and statements.

```mermaid
graph TD
    subgraph "Code Generation Pipeline"
        AST["AST after Semantic Analysis"] --> CodeGen["Code Generation"]
        CodeGen --> CCodeGen["C Code Generation"]
        CodeGen --> JSCodeGen["JavaScript Code Generation"]
        
        CCodeGen --> CTypes["Type Mapping"]
        CCodeGen --> CExprs["Expression Generation"]
        CCodeGen --> CStmts["Statement Generation"]
        
        JSCodeGen --> JSTypes["JS Type Mapping"]
        JSCodeGen --> JSExprs["JS Expression Generation"]
        JSCodeGen --> JSStmts["JS Statement Generation"]
        
        CTypes --> COutput["C Output Files"]
        CExprs --> COutput
        CStmts --> COutput
        
        JSTypes --> JSOutput["JavaScript Output Files"]
        JSExprs --> JSOutput
        JSStmts --> JSOutput
    end
```

Sources: [compiler/cgen.nim:10-11](compiler/cgen.nim:10-11), [compiler/jsgen.nim:10-11](compiler/jsgen.nim:10-11)

## Code Generation Process

The code generation process involves several steps:

1. **Type Mapping**: Converting Nim types to corresponding types in the target language
2. **Expression Generation**: Translating Nim expressions to the target language
3. **Statement Generation**: Converting Nim statements to the target language
4. **Memory Management**: Generating appropriate memory management code
5. **Output Organization**: Organizing generated code into appropriate sections

Each backend follows these general steps but implements them according to the target language's specific requirements.

```mermaid
flowchart TD
    subgraph "Code Generation Process"
        AST["AST Node"] --> TypeMapping["Map Types"]
        TypeMapping --> ExprGen["Generate Expressions"]
        ExprGen --> StmtGen["Generate Statements"]
        StmtGen --> MemMgmt["Memory Management Code"]
        MemMgmt --> Output["Organized Output"]
    end
```

Sources: [compiler/cgen.nim:112-358](compiler/cgen.nim:112-358), [compiler/jsgen.nim:187-224](compiler/jsgen.nim:187-224)

## C Code Generation

The C code generator is the primary backend of the Nim compiler. It consists of several components that work together to produce efficient C code.

### C Code Generator Architecture

The C code generator organizes the output into several sections:

| Section | Purpose |
|---------|---------|
| Headers | C include file headers |
| ForwardTypes | C forward typedefs |
| Types | C typedefs |
| SeqTypes | Sequence types definitions |
| TypeInfo | Type information for ABI checks |
| ProcHeaders | C procedure prototypes |
| Data | Constant data |
| Vars | Variable declarations |
| Procs | C procedures |
| InitProc | Initialization procedure |

This organization ensures that dependencies are properly ordered in the generated code.

```mermaid
flowchart TD
    subgraph "C Code Generator"
        CLoc["Locations (TLoc)"] --> CProc["Procedures (BProc)"]
        CProc --> CModule["Modules (BModule)"]
        CModule --> CGlobals["Globals"]
        
        CLoc -- "rdLoc()" --> AccessLoc["Access Location"]
        CProc -- "genStmts()" --> GenStatements["Generate Statements"]
        CProc -- "genProc()" --> GenProcedures["Generate Procedures"]
    end
```

Sources: [compiler/cgen.nim:32-40](compiler/cgen.nim:32-40), [compiler/cgendata.nim:20-35](compiler/cgendata.nim:20-35)

### Type Mapping

The C code generator maps Nim types to C types using a comprehensive mapping system:

```mermaid
flowchart LR
    subgraph "Nim Types"
        NimBool["Bool"]
        NimInt["Int Types"]
        NimFloat["Float Types"]
        NimString["String"]
        NimSeq["Sequence"]
        NimObject["Object"]
        NimRef["Ref Types"]
    end
    
    subgraph "C Types"
        CBool["bool"]
        CInt["int/int64_t etc."]
        CFloat["float/double"]
        CNimStr["NimStringDesc*"]
        CNimSeq["Struct + Array"]
        CStruct["struct"]
        CPtr["Pointer"]
    end
    
    NimBool --> CBool
    NimInt --> CInt
    NimFloat --> CFloat
    NimString --> CNimStr
    NimSeq --> CNimSeq
    NimObject --> CStruct
    NimRef --> CPtr
```

The mapping function `mapType` in `ccgtypes.nim` handles this conversion, taking into account complex cases like generic types, nested types, and platform-specific considerations.

Sources: [compiler/ccgtypes.nim:178-230](compiler/ccgtypes.nim:178-230)

### Expression Generation

Expression generation is handled by `ccgexprs.nim`, which implements methods for different expression types:

- **Literals**: Generating literals (integers, floats, strings, etc.)
- **Binary Operations**: Handling operators like addition, subtraction, etc.
- **Unary Operations**: Handling operators like negation
- **Function Calls**: Translating function calls to C
- **Assignments**: Generating assignment expressions
- **Memory Access**: Handling pointer dereferencing and field access

The code generator often needs to handle register allocation and temporary variable generation to properly execute these expressions.

Sources: [compiler/ccgexprs.nim:21-41](compiler/ccgexprs.nim:21-41), [compiler/ccgexprs.nim:92-93](compiler/ccgexprs.nim:92-93), [compiler/ccgexprs.nim:716-842](compiler/ccgexprs.nim:716-842)

### Memory Management

The C code generator includes memory management code for Nim's garbage collection system. This involves:

- **Object Initialization**: Setting up objects with proper type information
- **Reference Counting**: For ref types when using reference counting GC
- **Destructors**: Calling destructors for objects with custom cleanup
- **Memory Allocation**: Generating appropriate allocation calls
- **Memory Deallocation**: Generating code to free memory

These aspects are particularly important for maintaining Nim's memory safety guarantees in the generated C code.

Sources: [compiler/cgen.nim:437-471](compiler/cgen.nim:437-471), [compiler/ccgexprs.nim:472-506](compiler/ccgexprs.nim:472-506)

## JavaScript Code Generation

JavaScript code generation follows a similar pattern to C code generation but with JavaScript-specific considerations.

### JS Code Generator Architecture

The JavaScript code generator uses a different approach to code generation compared to the C backend:

```mermaid
flowchart TD
    subgraph "JavaScript Code Generator"
        JSProc["Procedures (PProc)"] --> JSModule["Modules (BModule)"]
        JSModule --> JSGlobals["Globals (PGlobals)"]
        
        JSProc -- "gen()" --> GenExpressions["Generate Expressions"]
        JSProc -- "genStmt()" --> GenStatements["Generate Statements"]
    end
```

The JS generator produces more direct JavaScript code, as JavaScript is higher-level and includes garbage collection.

Sources: [compiler/jsgen.nim:50-117](compiler/jsgen.nim:50-117)

### Type Mapping to JavaScript

JavaScript has fewer primitive types than C, so the mapping is somewhat simpler:

```mermaid
flowchart LR
    subgraph "Nim Types"
        JSNimBool["Bool"]
        JSNimInt["Int Types"]
        JSNimFloat["Float Types"]
        JSNimString["String"]
        JSNimSeq["Sequence"]
        JSNimObject["Object"]
        JSNimRef["Ref Types"]
    end
    
    subgraph "JavaScript Types"
        JSBool["Boolean"]
        JSNumber1["Number"]
        JSNumber2["Number"]
        JSString["String"]
        JSArray["Array"]
        JSObject["Object"]
        JSObject2["Object"]
    end
    
    JSNimBool --> JSBool
    JSNimInt --> JSNumber1
    JSNimFloat --> JSNumber2
    JSNimString --> JSString
    JSNimSeq --> JSArray
    JSNimObject --> JSObject
    JSNimRef --> JSObject2
```

The JS code generator maps Nim types to JavaScript types in `jsgen.nim`, with special handling for complex types like objects and tuples.

Sources: [compiler/jsgen.nim:187-223](compiler/jsgen.nim:187-223)

### JavaScript-Specific Features

JavaScript code generation includes special handling for:

- **Closures**: Making proper JavaScript closures
- **Iterators**: Converting Nim iterators to JavaScript iterators or generator functions
- **Exception Handling**: Mapping Nim's exceptions to JavaScript exceptions
- **DOM Interaction**: Facilitating interaction with the browser's DOM
- **JavaScript Libraries**: Allowing interoperation with existing JavaScript code

These features allow Nim code to work seamlessly in JavaScript environments like web browsers.

Sources: [compiler/jsgen.nim:364-470](compiler/jsgen.nim:364-470), [lib/system/jssys.nim:10-51](lib/system/jssys.nim:10-51)

## Compilation Process

The overall compilation process integrates code generation with the earlier compiler phases:

```mermaid
flowchart TD
    subgraph "Nim Compiler Pipeline"
        Parse["Parsing"] --> AST["AST"]
        AST --> SemAnalysis["Semantic Analysis"]
        SemAnalysis --> CodeGen["Code Generation"]
        
        CodeGen --> CTarget["C Target"]
        CodeGen --> JSTarget["JavaScript Target"]
        
        CTarget --> CCompile["C Compiler (gcc/clang)"]
        CCompile --> Executable["Executable"]
        
        JSTarget --> JSFile["JavaScript File"]
    end
```

This pipeline allows Nim code to be compiled to different target languages while maintaining consistent semantics.

Sources: [compiler/cgen.nim:10-11](compiler/cgen.nim:10-11), [compiler/jsgen.nim:10-11](compiler/jsgen.nim:10-11)

## VM Code Generation

In addition to generating code for target languages, Nim also includes a Virtual Machine (VM) for compile-time code execution, which is essential for macros and compile-time function evaluation.

The VM code generator creates bytecode instructions that are executed by the Nim VM during compilation rather than generating code for the target language. This is separate from the C and JavaScript code generation paths.

Sources: [compiler/vmgen.nim:10-22](compiler/vmgen.nim:10-22), [compiler/vmdef.nim:10-11](compiler/vmdef.nim:10-11), [compiler/vm.nim:10-11](compiler/vm.nim:10-11)

## Conclusion

The code generation phase is the final major step in the compilation process, translating semantically analyzed Nim code into target languages like C and JavaScript. The different backends share common concepts but implement them differently according to the target language's requirements. The C backend is the most mature and feature-complete, while the JavaScript backend provides access to web platform features.

---

# Page: C/C++ Code Generation

# C Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/cbuilderbase.nim](compiler/cbuilderbase.nim)
- [compiler/cbuilderdecls.nim](compiler/cbuilderdecls.nim)
- [compiler/cbuilderexprs.nim](compiler/cbuilderexprs.nim)
- [compiler/cbuilderstmts.nim](compiler/cbuilderstmts.nim)
- [compiler/ccgcalls.nim](compiler/ccgcalls.nim)
- [compiler/ccgexprs.nim](compiler/ccgexprs.nim)
- [compiler/ccgliterals.nim](compiler/ccgliterals.nim)
- [compiler/ccgreset.nim](compiler/ccgreset.nim)
- [compiler/ccgstmts.nim](compiler/ccgstmts.nim)
- [compiler/ccgthreadvars.nim](compiler/ccgthreadvars.nim)
- [compiler/ccgtrav.nim](compiler/ccgtrav.nim)
- [compiler/ccgtypes.nim](compiler/ccgtypes.nim)
- [compiler/ccgutils.nim](compiler/ccgutils.nim)
- [compiler/cgen.nim](compiler/cgen.nim)
- [compiler/cgendata.nim](compiler/cgendata.nim)
- [compiler/pragmas.nim](compiler/pragmas.nim)
- [compiler/wordrecg.nim](compiler/wordrecg.nim)

</details>



## Purpose and Scope

This document explains how the Nim compiler transforms Nim code into C code during the compilation process. The C code generation is a crucial backend component that allows Nim to leverage C compilers for portability and performance. This page focuses specifically on the process of generating C code from Nim's internal representation, not on JavaScript generation (see [JavaScript Generation](#2.3.2)) or the broader compilation pipeline (see [Compiler Architecture](#2.1)).

## Overview of C Code Generation System

The C code generation system transforms Nim's typed Abstract Syntax Tree (AST) into optimized C code. The main entry point is the `cgen` module, which orchestrates the generation process through `BModule` (module context) and `BProc` (procedure context) structures.

### C Backend Architecture

```mermaid
flowchart TD
    subgraph Frontend["Compiler Frontend"]
        TransformedAST["Transformed AST<br/>(after injectdestructors)"]
    end
    
    subgraph CGenOrchestration["cgen.nim Orchestration"]
        GenModule["genModule()"]
        GenProc["genProc()"]
        BModuleCtx["BModule Context"]
        BProcCtx["BProc Context"]
    end
    
    subgraph CodeGeneration["Code Generation Modules"]
        CCGTypes["ccgtypes.nim<br/>getTypeDesc()<br/>mapType()"]
        CCGExprs["ccgexprs.nim<br/>expr()<br/>genLiteral()"]
        CCGStmts["ccgstmts.nim<br/>genStmts()<br/>genAssignment()"]
        CCGCalls["ccgcalls.nim<br/>genCall()<br/>fixupCall()"]
    end
    
    subgraph Output["C Code Output"]
        TCFileSections["TCFileSections<br/>cfsHeaders, cfsTypes,<br/>cfsVars, cfsProcs"]
        Builder["Builder<br/>String construction"]
        CFiles[".c/.cpp files"]
    end
    
    subgraph ExternalCompilation["External Compiler"]
        ExtCComp["extccomp.nim<br/>callCCompiler()"]
        GCC["GCC/Clang/MSVC"]
        Binary["Executable/Library"]
    end
    
    TransformedAST --> GenModule
    GenModule --> BModuleCtx
    GenModule --> GenProc
    GenProc --> BProcCtx
    
    BModuleCtx --> CCGTypes
    BProcCtx --> CCGExprs
    BProcCtx --> CCGStmts
    BProcCtx --> CCGCalls
    
    CCGTypes --> TCFileSections
    CCGExprs --> TCFileSections
    CCGStmts --> TCFileSections
    CCGCalls --> TCFileSections
    
    TCFileSections --> Builder
    Builder --> CFiles
    
    CFiles --> ExtCComp
    ExtCComp --> GCC
    GCC --> Binary
```

**Sources**: [compiler/cgen.nim:1-60](), [compiler/cgendata.nim:1-190](), [compiler/extccomp.nim:1-50]()

## Key Data Structures

The C code generation system is built around several core data structures:

### BModule: Module-Level Context

`BModule` represents a C source file being generated. It maintains all module-level state including type declarations, global variables, and procedure prototypes.

```mermaid
classDiagram
    class BModule {
        +TCFileSections s
        +PSym module
        +AbsoluteFile filename
        +Rope tmpBase
        +TypeCache typeCache
        +TypeCache forwTypeCache
        +IntSet declaredThings
        +IntSet declaredProtos
        +seq[string] headerFiles
        +BProc initProc
        +BProc preInitProc
        +TNodeTable dataCache
        +Natural labels
        +BModuleList g
        +bool compileToCpp
    }
    
    class TCFileSections {
        +Builder[cfsHeaders]
        +Builder[cfsFrameDefines]
        +Builder[cfsForwardTypes]
        +Builder[cfsTypes]
        +Builder[cfsSeqTypes]
        +Builder[cfsTypeInfo]
        +Builder[cfsProcHeaders]
        +Builder[cfsStrData]
        +Builder[cfsData]
        +Builder[cfsVars]
        +Builder[cfsProcs]
        +Builder[cfsInitProc]
        +Builder[cfsDatInitProc]
    }
    
    class TypeCache {
        +Table[SigHash, Rope]
    }
    
    BModule "1" --> "1" TCFileSections : s
    BModule "1" --> "1" TypeCache : typeCache
    BModule "1" --> "1" TypeCache : forwTypeCache
```

**Key BModule responsibilities:**
- **Type management**: Caches generated type descriptors via `typeCache` and forward declarations via `forwTypeCache`
- **Symbol tracking**: Uses `declaredThings` and `declaredProtos` IntSets to avoid duplicate declarations
- **Code organization**: Segregates code into sections (`s: TCFileSections`) for headers, types, variables, and procedures
- **Label generation**: Provides unique labels via `labels` counter and `tmpBase` rope
- **Initialization**: Maintains `initProc` and `preInitProc` for module setup code

**Sources**: [compiler/cgendata.nim:142-176](), [compiler/cgen.nim:58-129]()

### BProc: Procedure-Level Context

`BProc` represents a C procedure being generated. It manages local variables, code blocks, and procedure-specific state.

```mermaid
classDiagram
    class BProc {
        +PSym prc
        +set[TCProcFlag] flags
        +TLineInfo lastLineInfo
        +TLineInfo currLineInfo
        +seq[TBlock] blocks
        +seq[tuple] nestedTryStmts
        +seq[Rope] finallySafePoints
        +Natural labels
        +int breakIdx
        +TOptions options
        +BModule module
        +int withinLoop
        +int splitDecls
        +int withinTryWithExcept
        +CountTable[string] sigConflicts
    }
    
    class TBlock {
        +int id
        +Rope label
        +TCProcSections sections
        +bool isLoop
        +int16 nestedTryStmts
        +int16 nestedExceptStmts
        +int16 frameLen
    }
    
    class TCProcSections {
        +Builder[cpsLocals]
        +Builder[cpsInit]
        +Builder[cpsStmts]
    }
    
    class TCProcFlag {
        <<enumeration>>
        beforeRetNeeded
        threadVarAccessed
        hasCurFramePointer
        noSafePoints
        nimErrorFlagAccessed
        nimErrorFlagDeclared
        nimErrorFlagDisabled
    }
    
    BProc "1" --> "n" TBlock : blocks
    BProc "1" --> "1" BModule : module
    TBlock "1" --> "1" TCProcSections : sections
    BProc --> TCProcFlag : flags
```

**Key BProc responsibilities:**
- **Block management**: Maintains nested `blocks` stack for scoped code generation with per-block sections (locals, init, stmts)
- **Exception handling**: Tracks `nestedTryStmts` and `finallySafePoints` for proper exception cleanup
- **Name mangling**: Uses `sigConflicts` CountTable to generate unique local variable names
- **Control flow**: Manages `breakIdx` for break statement targets and `withinLoop` counter
- **Line tracking**: Records `lastLineInfo` to emit `#line` directives efficiently

**Sources**: [compiler/cgendata.nim:64-100](), [compiler/cgen.nim:235-250]()

### TLoc: Location Descriptor

`TLoc` represents a location in generated C code (variable, expression, literal, etc.). It encapsulates both the C code snippet and metadata about storage and indirection.

```mermaid
classDiagram
    class TLoc {
        +TLocKind k
        +Rope snippet
        +PNode lode
        +PType t
        +TStorageLoc storage
        +set[TLocFlag] flags
    }
    
    class TLocKind {
        <<enumeration>>
        locNone
        locTemp
        locLocalVar
        locGlobalVar
        locParam
        locField
        locExpr
        locProc
        locData
        locCall
    }
    
    class TStorageLoc {
        <<enumeration>>
        OnUnknown
        OnStatic
        OnStack
        OnHeap
    }
    
    class TLocFlag {
        <<enumeration>>
        lfIndirect
        lfNoDeepCopy
        lfNoDecl
        lfDynamicLib
        lfExportLib
        lfHeader
        lfImportCompilerProc
        lfSingleUse
        lfEnforceDeref
    }
    
    TLoc --> TLocKind : k
    TLoc --> TStorageLoc : storage
    TLoc --> TLocFlag : flags
```

**TLoc fields:**
- `k`: Kind of location (temp, var, param, expr, etc.)
- `snippet`: The actual C code text (as Rope)
- `lode`: AST node this location represents
- `t`: Nim type of the location (derived from lode.typ)
- `storage`: Where the value lives (stack, heap, static, unknown)
- `flags`: Various metadata (indirect access, no deep copy, etc.)

**Key functions:**
- `rdLoc(a: TLoc)`: Read location, dereferencing if `lfIndirect` flag is set
- `addrLoc(conf, a: TLoc)`: Get address of location, adding `&` if needed
- `initLoc(k, lode, s, flags)`: Create new TLoc with given parameters
- `initLocExpr(p: BProc, e: PNode)`: Evaluate expression into a TLoc

**Sources**: [compiler/cgen.nim:73-100](), [compiler/cgen.nim:358-428]()

### Builder: Code Construction

`Builder` is a string builder for C code with indentation management. It's the low-level primitive used throughout code generation.

```mermaid
classDiagram
    class Builder {
        +string buf
        +int indents
        +add(s: string)
        +add(c: char)
        +addNewline()
        +addLineEnd(s: string)
        +addLineEndIndent(s: string)
        +addLineEndDedent(s: string)
        +addIntValue(val: int)
        +addFloatValue(val: float)
    }
```

**Builder operations:**
- `add(s)`: Append string without newline
- `addLineEnd(s)`: Append string with newline and proper indentation
- `addLineEndIndent(s)`: Append, then increase indent level
- `addLineEndDedent(s)`: Decrease indent, then append
- `extract()`: Get final string and reset

**Sources**: [compiler/cbuilderbase.nim:1-88]()

## C File Structure

Generated C files are organized into sections, each serving a specific purpose:

| Section Name | Description | Purpose |
|--------------|-------------|---------|
| `cfsHeaders` | C include file headers | Includes required C header files |
| `cfsForwardTypes` | C forward typedefs | Forward declarations for types |
| `cfsTypes` | C typedefs | Type definitions |
| `cfsSeqTypes` | Sequence types | Definitions for sequence types |
| `cfsData` | C constant data | Constant data declarations |
| `cfsVars` | C variable declarations | Global variable declarations |
| `cfsProcs` | C procedures | Function implementations |
| `cfsInitProc` | C initialization proc | Module initialization code |
| `cfsDatInitProc` | C data initialization proc | Data initialization code |

Sources: [compiler/cgendata.nim:20-39]()

## Type Mapping

The C backend maps Nim types to C types through a two-stage process: `mapType()` determines the C type kind (struct, pointer, array, etc.), then `getTypeDesc()` generates the full C type declaration.

### Type Mapping Strategy

```mermaid
flowchart TD
    NimType["PType (Nim)"] --> MapType["mapType()<br/>(ccgtypes.nim:178-231)"]
    MapType --> TCTypeKind["TCTypeKind"]
    
    TCTypeKind --> GetTypeDesc["getTypeDesc()<br/>(ccgtypes.nim:252+)"]
    GetTypeDesc --> CheckCache{"Type in<br/>typeCache?"}
    CheckCache -->|Yes| CachedType["Return cached<br/>Rope"]
    CheckCache -->|No| GenType["getTypeDescAux()<br/>Generate declaration"]
    
    GenType --> AddCache["Add to typeCache"]
    AddCache --> CType["C Type String<br/>(Rope)"]
    CachedType --> CType
    
    subgraph TypeKindMapping["mapType() Cases"]
        tyInt["tyInt → ctInt"]
        tyFloat["tyFloat → ctFloat"]
        tyString["tyString → ctNimStr"]
        tySequence["tySequence → ctNimSeq"]
        tyArray["tyArray → ctArray"]
        tyObject["tyObject → ctStruct"]
        tyRef["tyRef → ctPtr"]
        tyPtr["tyPtr → ctPtr"]
        tyProc["tyProc → ctProc"]
    end
```

**Sources**: [compiler/ccgtypes.nim:178-231](), [compiler/ccgtypes.nim:252-450]()

### C Type Kinds

The `mapType()` function returns a `TCTypeKind` that categorizes how the type should be represented:

| Nim Type | TCTypeKind | C Representation | Notes |
|----------|-----------|------------------|-------|
| `tyInt`, `tyInt32` | `ctInt`, `ctInt32` | `NimInt`, `NI32` | Platform-dependent sizes |
| `tyFloat` | `ctFloat` | `NF` | Float type |
| `tyBool` | `ctBool` | `NB` | Boolean as byte |
| `tyChar` | `ctChar` | `NIM_CHAR` | Character |
| `tyString` | `ctNimStr` | `NimStringV2` or `NimStringDesc*` | Depends on `--newruntime` |
| `tySequence` | `ctNimSeq` | `struct { NI len; T* p; }` | With `--newruntime` |
| `tyArray` | `ctArray` | `T[N]` | C array |
| `tyObject` | `ctStruct` | `struct TY { ... }` | C struct |
| `tyTuple` | `ctStruct` | `struct { T0 Field0; T1 Field1; }` | Anonymous struct |
| `tyRef`, `tyPtr` | `ctPtr` | `T*` | Pointer |
| `tyProc` | `ctProc` | `T (*)(...)` | Function pointer |
| `tyProc` (closure) | `ctStruct` | `struct { void* ClP_0; void* ClE_0; }` | Closure struct |
| `tyOpenArray` | `ctArray` (param), `ctStruct` (local) | `T*` and `NI len` | Fat pointer |
| `tySet` | `ctInt8/16/32/64` or `ctArray` | Depends on size | Bit set |

**Sources**: [compiler/ccgtypes.nim:178-231](), [compiler/ccgutils.nim:71-77]()

### Type Name Generation

Type names are generated using `getTypeName()` which creates unique names based on type structure and a signature hash:

```mermaid
flowchart TD
    GetTypeName["getTypeName()"] --> CheckImportc{"Has importc<br/>pragma?"}
    CheckImportc -->|Yes| UseImportc["Use sym.loc.snippet"]
    CheckImportc -->|No| BuildName["Build type name"]
    
    BuildName --> AddKind["Add type kind<br/>(tyObject, tySeq, etc)"]
    AddKind --> AddSymName{"Has sym?"}
    AddSymName -->|Yes| AddMangle["Add mangled sym name"]
    AddSymName -->|No| Continue["Continue"]
    
    AddMangle --> AddSig["Add signature hash"]
    Continue --> AddSig
    AddSig --> CheckCache{"In typeCache?"}
    CheckCache -->|Yes| Return["Return cached"]
    CheckCache -->|No| AddToCache["Store in cache"]
    
    UseImportc --> FinalName["Type name (Rope)"]
    Return --> FinalName
    AddToCache --> FinalName
```

**Example type names:**
- `tyObject_Example_rJ9cjPc0dK1ER9aBaSsVoJDA` (object type Example with signature)
- `tySequence_tyInt_Zq7Qs9bRg03RXqiSqRqOKqQ` (sequence of int)
- `tyArray_tyInt_100_Z...` (array[100, int])

**Sources**: [compiler/ccgtypes.nim:147-168](), [compiler/ccgutils.nim:109-172]()

### Type Descriptor Generation

The full type declaration is generated by `getTypeDescAux()`, which handles each type kind:

**For objects:**
1. Generate forward declaration if needed: `typedef struct TYxxx TYxxx;`
2. Generate field declarations with proper alignment
3. Handle inheritance (Sup field for base class)
4. Handle case objects (union with discriminator)

**For sequences (with `--newruntime`):**
1. Generate content struct: `struct TYxxx_Content { NI cap; T data[]; }`
2. Generate wrapper: `struct TYxxx { NI len; TYxxx_Content* p; }`

**For procedures:**
1. Determine calling convention
2. Generate parameter list
3. Build function pointer type: `RetType (CC*)(Params)`
4. For closures: generate struct with function pointer and environment

**Sources**: [compiler/ccgtypes.nim:400-800]()

## Expression Generation

Expression generation in `ccgexprs.nim` converts Nim expressions to C expressions. The main entry point is `expr()`, which dispatches to specialized generators based on node kind.

### Expression Generation Flow

```mermaid
flowchart TD
    ExprNode["PNode (Expression)"] --> Expr["expr(p: BProc, n: PNode,<br/>d: var TLoc)"]
    
    Expr --> Dispatch{"Node kind?"}
    
    Dispatch -->|"nkIntLit..nkFloat128Lit"| GenLiteral["genLiteral()<br/>(ccgexprs.nim:23-93)"]
    Dispatch -->|"nkStrLit..nkTripleStrLit"| GenStringLit["genStringLiteral()<br/>(ccgliterals.nim:58+)"]
    Dispatch -->|"nkSym"| LoadSym["Load symbol<br/>from sym.loc"]
    Dispatch -->|"nkCall, nkHiddenCall"| GenCall["genCall()<br/>(ccgcalls.nim)"]
    Dispatch -->|"nkBracketExpr"| GenBracket["genArrayAccess()<br/>(ccgexprs.nim:1150+)"]
    Dispatch -->|"nkDotExpr"| GenDot["genFieldAccess()<br/>(ccgexprs.nim:1016+)"]
    Dispatch -->|"nkAddr, nkHiddenAddr"| GenAddr["genAddr()<br/>(ccgexprs.nim:970-991)"]
    Dispatch -->|"nkDerefExpr, nkHiddenDeref"| GenDeref["genDeref()<br/>(ccgexprs.nim:900-952)"]
    Dispatch -->|"nkConv"| GenConv["genConv()<br/>(ccgexprs.nim:1280+)"]
    
    GenLiteral --> PutInto["putIntoDest(p, d, n, snippet)"]
    GenStringLit --> PutInto
    LoadSym --> PutInto
    GenCall --> PutInto
    GenBracket --> PutInto
    GenDot --> PutInto
    GenAddr --> PutInto
    GenDeref --> PutInto
    GenConv --> PutInto
    
    PutInto --> Result["d: TLoc with<br/>generated code"]
```

**Sources**: [compiler/ccgexprs.nim:1800-2200]()

### Literal Generation

The `genLiteral()` function handles integer, float, char, bool, and nil literals:

```mermaid
flowchart TD
    GenLit["genLiteral(p, n, ty)"] --> Kind{"Literal kind?"}
    
    Kind -->|"nkCharLit..nkUInt64Lit"| IntLit["Integer literal"]
    Kind -->|"nkFloatLit..nkFloat128Lit"| FloatLit["Float literal"]
    Kind -->|"nkNilLit"| NilLit["Nil literal"]
    Kind -->|"nkStrLit..nkTripleStrLit"| StrLit["String literal"]
    
    IntLit --> IntType{"Target type?"}
    IntType -->|"tyChar, tyNil"| AddInt["result.addIntLiteral(n.intVal)"]
    IntType -->|"tyBool"| AddBool["result.add NimTrue/NimFalse"]
    IntType -->|"tyInt64"| AddInt64["result.addInt64Literal(n.intVal)"]
    IntType -->|"tyUInt64"| AddUint64["result.addUint64Literal(n.intVal)"]
    IntType -->|"other"| AddCast["result.addCast(getTypeDesc(ty),<br/>n.intVal)"]
    
    FloatLit --> FloatType{"Target type?"}
    FloatType -->|"tyFloat32"| AddF32["result.add rope(n.floatVal.float32)"]
    FloatType -->|"other"| AddF64["result.add rope(n.floatVal)"]
    
    NilLit --> NilType{"Type kind?"}
    NilType -->|"tyProc (closure)"| CacheNil["Cache closure {NIL, NIL}"]
    NilType -->|"pointer types"| AddNimNil["result.add NimNil"]
    NilType -->|"other"| CastNil["result.add cCast(type, NimNil)"]
    
    StrLit --> StrType{"String type?"}
    StrType -->|"empty && !optSeqDestructors"| GenNilStr["genNilStringLiteral()"]
    StrType -->|"normal"| GenStr["genStringLiteral()"]
    StrType -->|"cstring"| MakeCStr["result.add makeCString(n.strVal)"]
```

**Examples:**
- `42` → `42` or `IL64(42)` for int64
- `3.14` → `3.14` or `3.14f` for float32
- `true` → `NIM_TRUE`
- `nil` → `((void*)0)` or cached closure literal
- `"hello"` → Reference to string literal in data section

**Sources**: [compiler/ccgexprs.nim:23-93](), [compiler/ccgliterals.nim:36-150]()

### Arithmetic and Comparison Operations

Binary operations are dispatched by magic value to specialized functions:

```mermaid
flowchart TD
    BinOp["Binary operation<br/>(nkCall with magic)"] --> Magic{"Magic kind?"}
    
    Magic -->|"mAddI, mSubI, etc<br/>(overflow check)"| BinArithOvf["binaryArithOverflow()<br/>(ccgexprs.nim:643-689)"]
    Magic -->|"mAddF64, mMulF64, etc"| BinArith["binaryArith()<br/>(ccgexprs.nim:718-841)"]
    Magic -->|"mEqI, mLeI, mLtI, etc"| BinArith
    
    BinArithOvf --> CheckOvf{"optOverflowCheck?"}
    CheckOvf -->|Yes| CallOvf["Call nimAddInt/nimSubInt/etc<br/>with overflow detection"]
    CheckOvf -->|No| DirectOp["Direct C operator"]
    
    CallOvf --> CheckRange{"Range type?"}
    CheckRange -->|Yes| AddRange["Add range check:<br/>if (result < first || result > last)<br/>  raiseOverflow()"]
    CheckRange -->|No| Done1["Done"]
    
    DirectOp --> Done2["Done"]
    AddRange --> Done1
    
    BinArith --> GenOperands["Generate operand locs:<br/>a = initLocExpr(p, e[1])<br/>b = initLocExpr(p, e[2])"]
    GenOperands --> SelectOp{"Operation?"}
    
    SelectOp -->|"mAddF64"| AddOp["cOp(Add, type,<br/>cCast(type, ra), cCast(type, rb))"]
    SelectOp -->|"mShrI"| ShrOp["cOp(Shr, uint_type,<br/>cCast(uint_type, ra), rb)"]
    SelectOp -->|"mBitandI"| BitOp["cOp(BitAnd, type, ra, rb)"]
    SelectOp -->|"mEqI, mLeI, etc"| CmpOp["cOp(Equal/LessEqual/etc, ra, rb)"]
```

**Key optimizations:**
- Overflow checking conditionally enabled via `optOverflowCheck`
- Range checks added for range types after overflow-checked ops
- Bitwise operations cast to unsigned types to get defined behavior
- Division by zero checked separately before overflow check

**Sources**: [compiler/ccgexprs.nim:643-841]()

### Function Calls

Call generation involves parameter marshalling, return value handling, and exception management:

```mermaid
flowchart TD
    Call["genCall(p, n, d)"] --> BuildArgs["Build argument list:<br/>for i in 1..<n.len:<br/>  genArg(n[i])"]
    
    BuildArgs --> FixupCall["fixupCall(p, le, ri, d)"]
    
    FixupCall --> CheckRet{"Return type?"}
    CheckRet -->|"Invalid return type<br/>(large struct)"| PassByRef["Add result pointer<br/>as first argument"]
    CheckRet -->|"Valid return type"| PassByVal["Return by value"]
    
    PassByRef --> CheckNRVO{"Can use destination<br/>d directly?"}
    CheckNRVO -->|Yes| UseD["result.addArgument(&d)"]
    CheckNRVO -->|No| UseTmp["tmp = getTemp(p, retType)<br/>result.addArgument(&tmp)<br/>genAssignment(d, tmp)"]
    
    PassByVal --> AddCall["result.finishCallBuilder()"]
    UseD --> AddCall
    UseTmp --> AddCall
    
    AddCall --> CheckRaise{"Can raise exception?"}
    CheckRaise -->|Yes| RaiseExit["raiseExit(p)<br/>(add exception check)"]
    CheckRaise -->|No| Done["Done"]
    
    RaiseExit --> Done
```

**Invalid return types** (passed by pointer):
- Arrays (C can't return arrays)
- Large structs (> 3 * floatSize)
- Structs with GC refs in most cases
- Structs without type fields

**Exception handling:**
- If `exc == excGoto`, generates error checks after calls
- If `exc == excSetjmp`, relies on setjmp/longjmp

**Sources**: [compiler/ccgcalls.nim:98-178](), [compiler/ccgtypes.nim:254-284]()

### Memory Operations

Special operations handle address-of, dereference, and field access:

**Address-of (`genAddr`):**
- For refs/ptrs: just use the snippet (already a pointer)
- For arrays: pass directly (decay to pointer)
- For other types: add `&` operator
- Handles conversions by transforming `addr(conv(x))` to `conv(addr(x))`

**Dereference (`genDeref`):**
- For arrays: no dereference needed (pointer arithmetic)
- For refs: set `storage = OnHeap`
- For vars/lents: set `storage = OnUnknown`
- For C++ refs (`tfVarIsPtr` not set): no dereference in C++
- Otherwise: add `*` operator

**Field access (`genRecordFieldAux`, `genTupleElem`):**
- Objects: use mangled field name from `field.loc.snippet`
- Tuples: use `Field0`, `Field1`, etc.
- Use `.` for direct access, `->` for pointer access

**Sources**: [compiler/ccgexprs.nim:900-952](), [compiler/ccgexprs.nim:970-1015](), [compiler/ccgexprs.nim:995-1050]()

## Statement Generation

Statement generation converts Nim statements to C statements, implemented in `ccgstmts.nim`:

### Assignment Statements

Assignments are handled by `genAssignment`, which manages different kinds of assignments based on the types involved:

```
proc genAssignment(p: BProc, dest, src: TLoc, flags: TAssignmentFlags) =
  # This function replaces all other methods for generating
  # the assignment operation in C.
  if src.t != nil and src.t.kind == tyPtr:
    # little HACK to support the new 'var T' as return type:
    simpleAsgn(p.s(cpsStmts), dest, src)
    return
  let ty = skipTypes(dest.t, abstractRange + tyUserTypeClasses + {tyStatic})
  case ty.kind
  of tyRef:
    genRefAssign(p, dest, src)
  of tySequence:
    if optSeqDestructors in p.config.globalOptions:
      genGenericAsgn(p, dest, src, flags)
    elif (needToCopy notin flags and src.storage != OnStatic) or canMove(p, src.lode, dest):
      genRefAssign(p, dest, src)
    else:
      let rad = addrLoc(p.config, dest)
      let rs = rdLoc(src)
      p.s(cpsStmts).addCallStmt(cgsymValue(p.module, "genericSeqAssign"),
        rad,
        rs,
        genTypeInfoV1(p.module, dest.t, dest.lode.info))
  ...
```

Sources: [compiler/ccgexprs.nim:334-460]()

### Control Flow Statements

Control flow statements (if, while, for, etc.) are translated to their C equivalents:

```mermaid
flowchart TD
    IfStmt["if statement"] --> GenIf["genIfStmt()"]
    GenIf --> CIf["C if statement"]
    
    WhileStmt["while statement"] --> GenWhile["genWhileStmt()"]
    GenWhile --> CWhile["C while loop"]
    
    ForStmt["for statement"] --> GenFor["genForStmt()"]
    GenFor --> CFor["C for loop"]
    
    CaseStmt["case statement"] --> GenCase["genCaseStmt()"]
    GenCase --> CSwitch["C switch statement"]
    
    TryStmt["try statement"] --> GenTry["genTryStmt()"]
    GenTry --> CSetJmp["C setjmp/longjmp"]
```

Sources: [compiler/ccgstmts.nim]()

## Memory Management

Nim's memory management features are translated to C code that interfaces with the runtime system:

### Reference Counting and Garbage Collection

For reference counting, the C code generator emits calls to runtime functions like `nimGCref` and `nimGCunref`:

```
proc genRefAssign(p: BProc, dest, src: TLoc) =
  if (dest.storage == OnStack and p.config.selectedGC != gcGo) or not usesWriteBarrier(p.config):
    simpleAsgn(p.s(cpsStmts), dest, src)
  else:
    let fnName =
      if dest.storage == OnHeap: cgsymValue(p.module, "asgnRef")
      else: cgsymValue(p.module, "unsureAsgnRef")
    let rad = addrLoc(p.config, dest)
    let rs = rdLoc(src)
    p.s(cpsStmts).addCallStmt(fnName, cCast(ptrType(CPointer), rad), rs)
```

Sources: [compiler/ccgexprs.nim:175-184]()

### Memory Traversal for Garbage Collection

For garbage collection, the C code generator creates traversal procedures that visit references:

```
proc genTraverseProc(c: TTraversalClosure, accessor: Rope, typ: PType) =
  if typ == nil: return

  var p = c.p
  case typ.kind
  of tyGenericInst, tyGenericBody, tyTypeDesc, tyAlias, tyDistinct, tyInferred,
     tySink, tyOwned:
    genTraverseProc(c, accessor, skipModifier(typ))
  of tyArray:
    let arraySize = lengthOrd(c.p.config, typ.indexType)
    var i: TLoc = getTemp(p, getSysType(c.p.module.g.graph, unknownLineInfo, tyInt))
    var oldCode = p.s(cpsStmts)
    var oldLen, newLen: int
    p.s(cpsStmts).addForRangeExclusive(i.snippet, cIntValue(0), cIntValue(arraySize)):
      oldLen = p.s(cpsStmts).buf.len
      genTraverseProc(c, subscript(accessor, i.snippet), typ.elementType)
      newLen = p.s(cpsStmts).buf.len
  ...
```

Sources: [compiler/ccgtrav.nim:73-121]()

## External Compiler Integration

After C code generation, the C code is compiled by an external C compiler (GCC, Clang, MSVC, etc.) via the `extccomp` module.

### External Compilation Flow

```mermaid
flowchart TD
    CFiles[".c/.cpp files"] --> Extccomp["extccomp.nim"]
    
    Extccomp --> GetCC["getCompiler(conf)<br/>(extccomp.nim:100+)"]
    GetCC --> CCChoice{"Compiler choice?"}
    
    CCChoice -->|"--cc:gcc"| GCC["GCC/MinGW"]
    CCChoice -->|"--cc:clang"| Clang["Clang/LLVM"]
    CCChoice -->|"--cc:vcc"| MSVC["MSVC"]
    CCChoice -->|"--cc:icc"| ICC["Intel C++"]
    CCChoice -->|"other"| Other["Tcc, env CC, etc"]
    
    GCC --> BuildCmd["buildCCmd(conf, c)<br/>(extccomp.nim:300+)"]
    Clang --> BuildCmd
    MSVC --> BuildCmd
    ICC --> BuildCmd
    Other --> BuildCmd
    
    BuildCmd --> AddFlags["Add compiler flags:<br/>-c, -o, optimization,<br/>debug, warnings"]
    AddFlags --> AddIncludes["Add include dirs:<br/>-I for each path"]
    AddIncludes --> AddDefines["Add defines:<br/>-D for each symbol"]
    AddDefines --> CmdString["Command string"]
    
    CmdString --> CallCompiler["callCCompiler(conf, cmd)<br/>(extccomp.nim:450+)"]
    CallCompiler --> ExecCmd["execExternalProgram()<br/>Run compiler"]
    
    ExecCmd --> CheckResult{"Success?"}
    CheckResult -->|Yes| NextFile["Next C file"]
    CheckResult -->|No| Error["Report error"]
    
    NextFile --> AllCompiled{"All files<br/>compiled?"}
    AllCompiled -->|No| CFiles
    AllCompiled -->|Yes| LinkStep["Linking step"]
    
    LinkStep --> BuildLinkCmd["buildLinkCmd()<br/>(extccomp.nim:600+)"]
    BuildLinkCmd --> AddObjs["Add object files"]
    AddObjs --> AddLibs["Add libraries:<br/>-l for each lib"]
    AddLibs --> AddLibDirs["Add library dirs:<br/>-L for each path"]
    AddLibDirs --> LinkCmd["Link command"]
    
    LinkCmd --> CallLinker["callLinker()<br/>(extccomp.nim:700+)"]
    CallLinker --> Binary["Executable/Library"]
```

**Sources**: [compiler/extccomp.nim:1-800]()

### Compiler Detection and Configuration

The compiler is selected and configured based on command-line options and platform:

```mermaid
flowchart TD
    GetCC["getCompiler(conf)"] --> CheckOption{"--cc option?"}
    
    CheckOption -->|"specified"| UseOption["Use specified compiler"]
    CheckOption -->|"not specified"| DetectPlatform{"Platform?"}
    
    DetectPlatform -->|"Windows"| CheckVCC{"VCC available?"}
    DetectPlatform -->|"macOS"| UseClang["Use clang"]
    DetectPlatform -->|"Linux/BSD"| UseGCC["Use gcc"]
    
    CheckVCC -->|Yes| UseVCC["Use vcc"]
    CheckVCC -->|No| UseMingw["Use gcc (MinGW)"]
    
    UseOption --> GetCfg["getConfigVar(conf, cc,<br/>'compiler.xxx')"]
    UseVCC --> GetCfg
    UseGCC --> GetCfg
    UseClang --> GetCfg
    UseMingw --> GetCfg
    
    GetCfg --> LoadConfig["Load compiler config:<br/>- exe (compiler path)<br/>- options.always<br/>- options.speed<br/>- options.size<br/>- options.debug<br/>- options.linker"]
```

**Compiler configurations** are loaded from `config/nim.cfg` or platform-specific config files. Each compiler has settings for:
- Executable path (or auto-detected)
- Flags for optimization levels (speed, size, debug)
- Flags for warnings, C standard version
- Linker flags and library paths

**Sources**: [compiler/extccomp.nim:100-200](), [compiler/options.nim]()

### Compilation Command Construction

The `buildCCmd()` function constructs the compiler command line:

**Command structure:**
```
<compiler-exe> <always-flags> <opt-flags> -c <source.c> -o <output.o> \
  <include-flags> <define-flags> <user-flags>
```

**Flag categories:**
- **Always flags**: Basic flags always included (e.g., `-w`, `-fPIC`)
- **Optimization flags**: From `options.speed`, `options.size`, or default
- **Debug flags**: `-g` and related when debugging enabled
- **Include paths**: `-I<path>` for lib and user include dirs
- **Defines**: `-D<symbol>` for conditional compilation
- **Warning flags**: Control compiler warnings
- **C++ mode**: `-x c++` when `compileToCpp` is set

**Sources**: [compiler/extccomp.nim:300-450]()

### Linking

After compilation, object files are linked via `buildLinkCmd()`:

**Link command structure:**
```
<linker-exe> <obj-files> <always-link-flags> <opt-link-flags> \
  -o <output-binary> <lib-dirs> <libs> <user-link-flags>
```

**Linking stages:**
1. Collect object files from compilation
2. Add linker flags from config
3. Add library directories (`-L` flags)
4. Add libraries (`-l` flags)
5. Handle special cases:
   - GUI vs console app on Windows
   - Dynamic vs static linking
   - Thread libraries
   - Math library on Unix

**Sources**: [compiler/extccomp.nim:600-800]()

### C++ Compilation

When `--backend:cpp` or `{.compileToCpp.}` is used, the backend generates C++ code with specific differences:

| Feature | C Mode | C++ Mode |
|---------|--------|----------|
| **File extension** | `.c` | `.cpp` |
| **Name mangling** | Simple | C++ mangling with namespaces |
| **References** | Pointers with `*` | Can use `&` references (`tfVarIsPtr` flag) |
| **Initialization** | Zero-init or explicit | Constructor calls |
| **By-value params** | Passed by pointer if large | Can use `const &` |
| **Imports** | C structs | C++ classes with methods |
| **Member procs** | Regular functions | Can be class methods (`{.member.}`) |

**Checking C++ mode:**
```nim
proc compileToCpp(m: BModule): bool =
  m.config.backend == backendCpp or sfCompileToCpp in m.module.flags
```

**Sources**: [compiler/cgen.nim:344-346](), [compiler/ccgtypes.nim:240-280]()

## Advanced Features

### Thread Variables

Thread-local storage is handled differently based on platform support:

```mermaid
flowchart TD
    ThreadVar["Thread variable declaration"] --> CheckEmulated{"emulatedThreadVars?<br/>(optThreads && optTlsEmulation)"}
    
    CheckEmulated -->|Yes| Emulated["Emulated TLS"]
    CheckEmulated -->|No| Native["Native TLS"]
    
    Emulated --> AddToStruct["Add to NimThreadVars struct:<br/>m.g.nimtv.addField(name, typ)"]
    AddToStruct --> GenAccess["Generate access:<br/>NimTV_->varname"]
    
    Native --> DeclThread["Declare with platform TLS:<br/>__thread (GCC)<br/>__declspec(thread) (MSVC)"]
    DeclThread --> DirectAccess["Direct access to variable"]
```

**Emulated TLS** (when native not available):
1. All thread variables collected in `NimThreadVars` struct
2. Stored in `m.g.nimtv` builder during module generation
3. Runtime provides `GetThreadLocalVars()` to get thread-specific struct pointer
4. Access: `NimTV_->varname` where `NimTV_` is local cached pointer

**Native TLS** (when available):
1. Variables declared with platform-specific TLS specifier
2. Direct access without indirection

**Sources**: [compiler/ccgthreadvars.nim:15-65]()

### Exception Handling

Exception handling is implemented via setjmp/longjmp or goto-based error propagation:

**setjmp/longjmp mode (`--exceptions:setjmp`):**
```c
// Try statement:
TFrame FR_;
FR_.len = 0;
if (!setjmp(FR_.jmpbuf)) {
  // try body
} else {
  // exception caught, dispatch to handlers
  if (FR_.excType->m_type->base == ExcType1) {
    // except ExcType1 handler
  }
}
// finally always executed
```

**goto mode (`--exceptions:goto`):**
```c
// After each call that can raise:
if (unlikely(nimErr_.isRaised)) goto LA1_;

LA1_: // exception handler
  if (nimErr_.excType == ExcType1) {
    // except ExcType1 handler
    nimErr_.isRaised = false;
  }
```

**Sources**: [compiler/ccgstmts.nim:700-900]()

## Pragmas Affecting C Code Generation

Various pragmas control how Nim constructs are mapped to C code:

### Import/Export Pragmas

| Pragma | Effect | Generated C Code |
|--------|--------|------------------|
| `{.importc: "name".}` | Import C symbol | Uses `name` directly, no declaration generated |
| `{.importc: "$1".}` | Import with pattern | Uses symbol name, no declaration generated |
| `{.exportc: "name".}` | Export symbol to C | Generates declaration with specified name |
| `{.exportc.}` | Export with default name | Generates declaration with mangled name |
| `{.importcpp: "name".}` | Import C++ symbol | Uses C++ syntax, sets `sfInfixCall` flag |
| `{.exportcpp.}` | Export to C++ | Generates C++ compatible declaration |

**Sources**: [compiler/pragmas.nim:156-204]()

### Code Generation Customization

| Pragma | Effect | Example |
|--------|--------|---------|
| `{.codegenDecl: "...".}` | Custom C declaration | `{.codegenDecl: "extern __thread $# $#;".}` |
| `{.header: "file.h".}` | Include C header | Adds `#include "file.h"` |
| `{.nodecl.}` | Skip declaration | Only generates references, no declaration |
| `{.volatile.}` | Mark as volatile | `volatile T varname` |
| `{.register.}` | Register storage | `register T varname` |
| `{.packed.}` | Packed struct | `__attribute__((packed))` or `#pragma pack` |
| `{.align: N.}` | Alignment | `__attribute__((aligned(N)))` |

**Sources**: [compiler/pragmas.nim:247-250](), [compiler/ccgtypes.nim]()

### Calling Conventions

| Pragma | C Representation | Platform Support |
|--------|-----------------|------------------|
| `{.cdecl.}` | Default C calling convention | All platforms |
| `{.stdcall.}` | `__stdcall` | Windows x86 |
| `{.fastcall.}` | `__fastcall` | x86 |
| `{.safecall.}` | `__safecall` | Windows |
| `{.syscall.}` | System call ABI | Unix |
| `{.nimcall.}` | Nim's optimized convention | Internal use |
| `{.closure.}` | Closure calling convention | Uses closure struct |
| `{.noconv.}` | No specific convention | Used for imported funcs |

**Macro expansion:**
```c
// For {.cdecl.}:
N_CDECL(rettype, name) (params)

// For {.closure.}:
struct closureName {
  void* ClP_0;  // function pointer
  void* ClE_0;  // environment pointer
};
```

**Sources**: [compiler/pragmas.nim:266-270](), [compiler/ccgtypes.nim:584-650]()

### Type-Related Pragmas

| Pragma | Effect on Type Generation |
|--------|---------------------------|
| `{.pure.}` | Pure enum - adds namespace to members |
| `{.bycopy.}` | Pass/return object by value (C++) |
| `{.byref.}` | Pass/return object by reference (C++) |
| `{.union.}` | Generate C union instead of struct |
| `{.incompleteStruct.}` | Forward declaration only |
| `{.completeStruct.}` | Full struct definition required |
| `{.requiresInit.}` | Type requires initialization |
| `{.cppNonPod.}` | C++ non-POD type - needs special handling |

**Sources**: [compiler/pragmas.nim:74-79]()

### Memory Management Pragmas

| Pragma | Effect |
|--------|--------|
| `{.shallow.}` | Use shallow copy (memcpy) instead of deep copy |
| `{.cursor.}` | No ref counting for this ref type |
| `{.acyclic.}` | Type cannot form cycles (optimization) |
| `{.guard: var.}` | Field protected by a lock variable |
| `{.noalias.}` | Pointer/reference has no aliases (optimization) |

**Sources**: [compiler/pragmas.nim:80-86]()

## Conclusion

The C code generation system in Nim is a sophisticated component that transforms Nim's high-level, expressive language features into efficient C code. It handles complex tasks like memory management, exception handling, and type mapping, allowing Nim programs to achieve both high-level expressiveness and low-level performance.

The generated C code serves as an intermediate representation that can be compiled by standard C compilers on various platforms, providing excellent portability while maintaining performance characteristics close to hand-written C code.

---

# Page: JavaScript Generation

# JavaScript Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/jsgen.nim](compiler/jsgen.nim)
- [compiler/semfold.nim](compiler/semfold.nim)
- [compiler/vm.nim](compiler/vm.nim)
- [compiler/vmdef.nim](compiler/vmdef.nim)
- [compiler/vmgen.nim](compiler/vmgen.nim)
- [lib/core/macros.nim](lib/core/macros.nim)
- [lib/system/jssys.nim](lib/system/jssys.nim)
- [tests/generics/taliashijack.nim](tests/generics/taliashijack.nim)
- [tests/pragmas/tcustom_pragma.nim](tests/pragmas/tcustom_pragma.nim)
- [tests/vm/ttypedesc.nim](tests/vm/ttypedesc.nim)
- [tests/vm/tvmmisc.nim](tests/vm/tvmmisc.nim)

</details>



This page documents the JavaScript code generation backend of the Nim compiler. This backend allows Nim code to be compiled to JavaScript rather than the default C target, enabling Nim programs to run in web browsers, Node.js, and any other JavaScript runtime environment.

For information about C code generation, see [C Code Generation](#2.3.1).

## System Overview

The JavaScript backend is responsible for translating Nim's abstract syntax tree (AST) into equivalent JavaScript code after semantic analysis and various AST transformations have been applied. The translation carefully maps Nim's rich type system and language constructs to JavaScript equivalents, handling various edge cases and optimizations.

```mermaid
flowchart TD
    subgraph "Nim Compiler Pipeline"
        Parser["Parser"] --> AST["Abstract Syntax Tree"]
        AST --> SemAnalysis["Semantic Analysis"]
        SemAnalysis --> Transformations["AST Transformations"]
        Transformations --> CodeGen["Code Generation"]
        CodeGen --> CGen["C Code Generation"]
        CodeGen --> JSGen["JavaScript Generation"]
    end
    
    JSGen --> JSOutput["JavaScript Output (.js files)"]
```

Sources: [compiler/jsgen.nim:9-28]()

## Core Components

The JavaScript generator consists of several key components responsible for different aspects of the code generation process:

```mermaid
flowchart TD
    JSGen["JavaScript Generator"] --> TypeMapping["Type Mapping"]
    JSGen --> SymbolMangling["Symbol Mangling"]
    JSGen --> ExprGen["Expression Generation"]
    JSGen --> StmtGen["Statement Generation"]
    JSGen --> ProcGen["Procedure Generation"]
    
    TypeMapping --> |"mapType()"| JSTypes["JS Type Representation"]
    SymbolMangling --> |"mangleName()"| JSIdentifiers["Valid JS Identifiers"]
    ExprGen --> |"gen()"| JSExpressions["JS Expressions"]
    StmtGen --> |"genStmt()"| JSStatements["JS Statements"]
    ProcGen --> |"genProc()"| JSFunctions["JS Functions"]
```

Sources: [compiler/jsgen.nim:30-117](), [compiler/jsgen.nim:187-223]()

### Key Data Structures

The JavaScript generator uses several important data structures to track state and represent code:

1. **TJSGen**: The main context object for JavaScript generation, containing the module being compiled and configuration options.

2. **TJSTypeKind**: Represents the necessary JavaScript "types" used during code generation, including `etyNone`, `etyNull`, `etyProc`, `etyBool`, `etySeq`, etc.

3. **TCompRes**: Holds the result of expression evaluation, including its kind, type, and result value.

4. **PGlobals**: Stores global state for JS generation, including constants, type information, and unique identifiers.

5. **PProc**: Contains information about a procedure being compiled, including local variables, body, options, and blocks.

Sources: [compiler/jsgen.nim:49-117]()

## Type Mapping

A crucial aspect of JavaScript generation is mapping Nim's rich type system to JavaScript's more limited types. The `mapType` function performs this translation:

| Nim Type | JavaScript Type | Description |
|----------|----------------|-------------|
| `tyInt..tyInt64`, `tyUInt..tyUInt64`, `tyEnum`, `tyChar` | `etyInt` | Maps to JavaScript numbers |
| `tyFloat..tyFloat128` | `etyFloat` | Maps to JavaScript floating-point numbers |
| `tyBool` | `etyBool` | Maps to JavaScript booleans |
| `tyString`, `tySequence` | `etySeq` | Maps to JavaScript arrays |
| `tyObject`, `tyArray`, `tyTuple`, etc. | `etyObject` | Maps to JavaScript objects |
| `tyVar`, `tyRef`, `tyPtr` to complex types | `etyBaseIndex` | Maps to "fat pointers" (base, index pairs) |
| `tyNil` | `etyNull` | Maps to JavaScript null |
| `tyProc` | `etyProc` | Maps to JavaScript functions |

Sources: [compiler/jsgen.nim:187-223]()

## Symbol Mangling

Nim symbol names need to be converted to valid JavaScript identifiers. The `mangleName` function handles this by:

1. Checking if the name is a valid JavaScript identifier
2. Converting special characters to their hexadecimal representation
3. Adding unique identifiers to avoid name collisions
4. Handling reserved JavaScript keywords

This ensures Nim symbols have valid, unique representations in the generated JavaScript code.

Sources: [compiler/jsgen.nim:228-281]()

## Special Techniques

The JavaScript generator employs several special techniques to handle the translation of Nim code to JavaScript:

### 1. Fat Pointers

Pointers and references to complex types are represented as pairs (array, index) called "fat pointers". Dereferencing them translates to `array[index]` in JavaScript.

```
# Nim code with a pointer
var x: ptr SomeType
echo x[]

# Translates to JavaScript (conceptually)
var x = [array, index];
console.log(x[0][x[1]]);
```

Sources: [compiler/jsgen.nim:12-19]()

### 2. Boolean Operations

When possible, the generator uses JavaScript's `&&` and `||` operators for Nim's `and` and `or`. However, for more complex cases like `foo and (let bar = baz())`, it needs to transform expressions into statements.

```nim
# Simple case that can use &&
if a > 0 and b > 0:
  # code

# Complex case that needs transformation
if a > 0 and (let x = getValue(); x > 0):
  # code
```

The generator includes functions `genAnd` and `genOr` to handle these different cases.

Sources: [compiler/jsgen.nim:364-407](), [compiler/jsgen.nim:20-28]()

### 3. Exception Handling

The JavaScript generator carefully maps Nim's try-except-finally blocks to JavaScript's try-catch-finally, preserving Nim's exception handling semantics, including:

- Exception type checking
- Multiple except blocks
- Finally blocks
- Exception propagation

Sources: [compiler/jsgen.nim:916-1023]()

## Code Generation Process

The main code generation process is handled by the `gen` procedure, which recursively processes the AST:

1. For each node in the AST, identify its kind and call the appropriate generator function
2. Generate code for expressions, statements, procedures, etc.
3. Handle special cases like operator overloading, type conversions, etc.
4. Combine the generated code fragments into the final JavaScript output

The generator includes specialized functions for different kinds of AST nodes:

- `genWhileStmt`: Generates code for while loops
- `genIfStmt`: Generates code for if statements
- `genCaseJS`: Generates code for case statements
- `genTry`: Generates code for try-except-finally blocks
- `genProc`: Generates code for procedures and functions

Sources: [compiler/jsgen.nim:890-915](), [compiler/jsgen.nim:1039-1074]()

## BigInt Support

Nim supports 64-bit integer operations via JavaScript's BigInt when the `jsBigInt64` option is enabled. This allows accurate representation of large integers in JavaScript:

```nim
# With jsBigInt64 option enabled
var x: int64 = 9223372036854775807
```

The generator produces specialized code for arithmetic operations involving 64-bit integers when this option is enabled.

Sources: [compiler/jsgen.nim:573-591](), [compiler/jsgen.nim:654-668]()

## Usage

To compile a Nim file to JavaScript, use the `js` compilation target:

```bash
nim js myfile.nim
```

Common compiler options for JavaScript compilation:

- `--target:js`: Set JavaScript as the compilation target
- `--outdir:<dir>`: Specify output directory
- `-d:jsBigInt64`: Enable BigInt support for 64-bit integers
- `-d:release`: Optimize the generated code
- `--opt:size`: Optimize for code size

## Limitations and Considerations

When compiling to JavaScript, some limitations apply:

1. **Threading**: JavaScript doesn't support native threading (though Web Workers are available)
2. **Memory Management**: JavaScript has automatic garbage collection, so Nim's memory management is adapted
3. **FFI**: Foreign function interfaces function differently in JavaScript
4. **Integer Precision**: Regular JavaScript numbers are 64-bit floating point, which can cause precision issues for large integers (unless using BigInt)
5. **Performance**: Some Nim constructs may not map efficiently to JavaScript

Sources: [compiler/jsgen.nim:585-603](), [lib/system/jssys.nim:1-38]()

## Runtime Support

The JavaScript backend includes runtime support from `lib/system/jssys.nim`, which provides:

1. JavaScript implementations of Nim's standard library functions
2. Exception handling support
3. Type conversion utilities
4. String manipulation utilities
5. Set operations

This enables Nim's standard library to function in a JavaScript environment.

Sources: [lib/system/jssys.nim:40-360]()

---

# Page: Virtual Machine

# Virtual Machine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/jsgen.nim](compiler/jsgen.nim)
- [compiler/semfold.nim](compiler/semfold.nim)
- [compiler/vm.nim](compiler/vm.nim)
- [compiler/vmdef.nim](compiler/vmdef.nim)
- [compiler/vmgen.nim](compiler/vmgen.nim)
- [lib/core/macros.nim](lib/core/macros.nim)
- [lib/system/jssys.nim](lib/system/jssys.nim)
- [tests/generics/taliashijack.nim](tests/generics/taliashijack.nim)
- [tests/pragmas/tcustom_pragma.nim](tests/pragmas/tcustom_pragma.nim)
- [tests/vm/ttypedesc.nim](tests/vm/ttypedesc.nim)
- [tests/vm/tvmmisc.nim](tests/vm/tvmmisc.nim)

</details>



## Overview

The Nim VM is a register-based virtual machine that executes Nim code at compile time. It enables compile-time function evaluation (`static` blocks), macro execution, and constant folding. The VM operates on a transformed AST and generates bytecode that is interpreted during compilation rather than producing native machine code or JavaScript.

For information about runtime code generation backends (C/C++ and JavaScript), see [Code Generation](#2.5). For information about macro expansion and compile-time metaprogramming APIs, see [Generic Instantiation](#2.3.3).

**Sources**: [compiler/vm.nim:1-12](), [compiler/vmdef.nim:1-11](), Diagram 1, Diagram 4

## Architecture Overview

```mermaid
graph TB
    subgraph "Input: Transformed AST"
        AST["Transformed AST<br/>PNode with types<br/>Destructors injected"]
    end
    
    subgraph "Bytecode Generation (vmgen.nim)"
        Gen["genProc<br/>Main entry point"]
        Emit["Instruction Emission<br/>gABC, gABx, gABI"]
        RegAlloc["Register Allocation<br/>getTemp, freeTemp<br/>getTempRange"]
        
        Gen --> Emit
        Gen --> RegAlloc
    end
    
    subgraph "Bytecode Structure"
        Code["c.code: seq[TInstr]<br/>1-3 int32s per instruction"]
        Debug["c.debug: seq[TLineInfo]<br/>Line info per instruction"]
        Constants["c.constants: PNode<br/>Constant pool"]
        Types["c.types: seq[PType]<br/>Type table"]
        
        Code -.references.-> Constants
        Code -.references.-> Types
        Debug -.parallel to.-> Code
    end
    
    subgraph "Bytecode Execution (vm.nim)"
        Execute["rawExecute<br/>Main interpreter loop"]
        Regs["regs: seq[TFullReg]<br/>Register file"]
        Stack["tos: PStackFrame<br/>Call stack"]
        
        Execute --> Regs
        Execute --> Stack
    end
    
    subgraph "Register Types (TFullReg)"
        RKInt["rkInt: BiggestInt"]
        RKFloat["rkFloat: BiggestFloat"]
        RKNode["rkNode: PNode"]
        RKAddr["rkRegisterAddr<br/>rkNodeAddr"]
    end
    
    AST --> Gen
    Emit --> Code
    Code --> Execute
    Constants --> Execute
    Types --> Execute
    
    Regs -.contains.-> RKInt
    Regs -.contains.-> RKFloat
    Regs -.contains.-> RKNode
    Regs -.contains.-> RKAddr
```

The VM uses a **register-based architecture** where each instruction operates on virtual registers rather than a stack. An instruction is encoded as 1-3 `int32` values in memory (`TInstr`), with the first `int32` containing the opcode and up to three register operands.

**Sources**: [compiler/vmdef.nim:17-50](), [compiler/vm.nim:553-589](), [compiler/vmgen.nim:1-11]()

## Instruction Format

```mermaid
graph LR
    subgraph "TInstr Encoding (64-bit)"
        Opcode["Opcode<br/>8 bits<br/>regOBits=8"]
        RegA["Register A<br/>16 bits<br/>regABits=16"]
        RegB["Register B<br/>16 bits<br/>regBBits=16"]
        RegC["Register C<br/>16 bits<br/>regCBits=16"]
    end
    
    subgraph "Alternative: ABx Format"
        OpcodeABx["Opcode<br/>8 bits"]
        RegAABx["Register A<br/>16 bits"]
        Bx["Extended Operand Bx<br/>24 bits<br/>regBxBits=24"]
    end
    
    Opcode --> RegA
    RegA --> RegB
    RegB --> RegC
    
    OpcodeABx --> RegAABx
    RegAABx --> Bx
```

Instructions use either **ABC format** (opcode + 3 register operands) or **ABx format** (opcode + register A + extended operand Bx). The Bx operand is used for larger immediates, jump offsets, and indices into the constants/types tables.

**Instruction encoding details**:
- `TInstrType` is a `uint64` that packs all fields
- Register indices are in range `[0..regAMask]` where `regAMask = 65535`
- Bx operands use excess-K encoding with `wordExcess = 1 shl 23` to represent negative offsets
- Jump instructions use `regBxMin = -8388607` to `regBxMax = 8388606`

**Sources**: [compiler/vmdef.nim:17-45](), [compiler/vmgen.nim:120-166]()

## Bytecode Generation (vmgen.nim)

### Main Entry Point

The `genProc` function is the primary entry point for converting a typed AST into VM bytecode:

```mermaid
graph TB
    GenProc["genProc(c: PCtx, s: PSym): int<br/>Returns starting PC"]
    
    Setup["Setup PProc context<br/>Initialize register info"]
    GenBody["gen(c, body, dest)<br/>Generate bytecode for body"]
    GenRet["gABC(opcRet)<br/>Emit return instruction"]
    
    GenProc --> Setup
    Setup --> GenBody
    GenBody --> GenRet
    
    subgraph "Register Management"
        GetTemp["getTemp(c: PCtx, typ: PType): TRegister<br/>Allocate temporary register"]
        FreeTemp["freeTemp(c: PCtx, r: TRegister)<br/>Mark register as free"]
        GetRange["getTempRange(c: PCtx, n: int): TRegister<br/>Allocate consecutive registers"]
    end
    
    GenBody --> GetTemp
    GenBody --> FreeTemp
    GenBody --> GetRange
```

**Sources**: [compiler/vmgen.nim:483-486](), [compiler/vmgen.nim:234-253](), [compiler/vmgen.nim:254-276]()

### Instruction Emission Helpers

Three key functions emit different instruction formats:

| Function | Format | Purpose | Example |
|----------|--------|---------|---------|
| `gABC(c, opc, a, b, c)` | ABC | Three-register operations | `opcAddInt ra, rb, rc` |
| `gABx(c, opc, a, bx)` | ABx | Load constants, jumps | `opcLdConst ra, constIdx` |
| `gABI(c, opc, a, b, imm)` | ABI | Immediate operations | `opcAddImmInt ra, rb, 5` |

The `gABx` function handles:
- **Jump instructions**: `opcJmp`, `opcFJmp`, `opcTJmp`, `opcJmpBack`
- **Constant loading**: `opcLdConst`, `opcAsgnConst`
- **Type operations**: `opcExcept`, `opcSetType`
- **Branch tables**: `opcBranch` for `case` statements

**Sources**: [compiler/vmgen.nim:120-166]()

### Register Allocation Strategy

The VM reuses registers aggressively to minimize memory usage:

```mermaid
graph TB
    AllocReq["Register Allocation Request<br/>getTemp(c, typ)"]
    
    SlotKind["Determine TSlotKind<br/>slotTempInt/Float/Str/Complex"]
    
    SearchFree["Search for free register<br/>of matching kind"]
    
    ReuseHigh{{"Register pressure<br/>>= HighRegisterPressure (40)?"}}
    
    SearchAny["Search for any<br/>free register"]
    
    Allocate["Allocate new register<br/>Extend regInfo array"]
    
    AllocReq --> SlotKind
    SlotKind --> SearchFree
    SearchFree --> ReuseHigh
    ReuseHigh -->|Yes| SearchAny
    ReuseHigh -->|No| Allocate
    SearchAny --> Allocate
    
    subgraph "TSlotKind Categories"
        Fixed["slotFixedVar/Let<br/>Named variables"]
        Temp["slotTempInt/Float/Str<br/>Temporary values"]
        Complex["slotTempComplex<br/>Complex types (node field)"]
    end
```

When register pressure is high (`>= 40` registers in use), the allocator becomes more aggressive and reuses any available slot regardless of type. This prevents exceeding the register limit of 65535.

**Sources**: [compiler/vmgen.nim:192-233](), [compiler/vmgen.nim:254-273]()

### Control Flow Generation

**While loops**:
```mermaid
graph TB
    Lab1["Label L1<br/>genLabel()"]
    Cond["Generate condition<br/>gen(n[0], tmp)"]
    FJmp["opcFJmp tmp, L2<br/>xjmp(opcFJmp, tmp)"]
    Body["Generate body<br/>gen(n[1])"]
    JmpBack["opcJmpBack L1<br/>jmpBack(n, lab1)"]
    Lab2["Label L2<br/>patch(lab2)"]
    
    Lab1 --> Cond
    Cond --> FJmp
    FJmp --> Body
    Body --> JmpBack
    JmpBack --> Lab1
    FJmp -.jump if false.-> Lab2
```

**Try-except-finally**:
```mermaid
graph TB
    Try["opcTry, jump to exception handler<br/>xjmp(n, opcTry, 0)"]
    Body["Generate try body<br/>gen(n[0], dest)"]
    JmpFin["opcJmp to finally<br/>xjmp(n, opcJmp, 0)"]
    
    ExceptChain["Exception handler chain"]
    Except1["opcExcept, end label<br/>xjmp(it, opcExcept, 0)"]
    TypeCheck["opcExcept for each type<br/>gABx(opcExcept, 0, typeIdx)"]
    Handler["Exception handler body"]
    
    Finally["opcFinally<br/>gABx(fin, opcFinally, 0, 0)"]
    FinBody["Finally body<br/>gen(fin[0])"]
    FinEnd["opcFinallyEnd<br/>gABx(fin, opcFinallyEnd, 0, 0)"]
    
    Try --> Body
    Body --> JmpFin
    Try -.on exception.-> ExceptChain
    ExceptChain --> Except1
    Except1 --> TypeCheck
    TypeCheck --> Handler
    JmpFin --> Finally
    Finally --> FinBody
    FinBody --> FinEnd
```

The `opcTry` instruction pushes a safepoint onto the stack. When an exception is raised, `findExceptionHandler` walks the safepoint chain to find matching `opcExcept` handlers or `opcFinally` blocks.

**Sources**: [compiler/vmgen.nim:326-352](), [compiler/vmgen.nim:552-596]()

## Bytecode Execution (vm.nim)

### The rawExecute Loop

The core interpreter is the `rawExecute` function, which implements a **fetch-decode-execute** cycle:

```mermaid
graph TB
    Entry["rawExecute(c: PCtx, start: int, tos: PStackFrame)"]
    
    Init["Initialize<br/>pc = start<br/>regs = tos.slots"]
    
    Loop["Main loop:<br/>while true"]
    
    Fetch["Fetch instruction<br/>instr = c.code[pc]<br/>ra = instr.regA"]
    
    Decode["Decode opcode<br/>case instr.opcode"]
    
    Execute["Execute operation<br/>Read rb, rc operands<br/>Perform operation<br/>Write to ra"]
    
    PC["Increment pc"]
    
    Special{{"Special opcodes?"}}
    
    Exit["Return or Exception"]
    
    Entry --> Init
    Init --> Loop
    Loop --> Fetch
    Fetch --> Decode
    Decode --> Execute
    Execute --> Special
    Special -->|Normal| PC
    Special -->|opcRet/opcEof| Exit
    Special -->|opcJmp*| Loop
    PC --> Loop
```

The loop continues until an `opcRet` or `opcEof` instruction is encountered. Jump instructions modify `pc` directly instead of incrementing.

**Sources**: [compiler/vm.nim:553-1616]()

### Register File (TFullReg)

Each register is a `TFullReg` discriminated union that can hold different value types:

```mermaid
graph TB
    TFullReg["TFullReg<br/>kind: TRegisterKind"]
    
    RkNone["rkNone<br/>Empty/uninitialized"]
    RkInt["rkInt<br/>intVal: BiggestInt<br/>Integers, bools, chars, enums"]
    RkFloat["rkFloat<br/>floatVal: BiggestFloat<br/>Floating point values"]
    RkNode["rkNode<br/>node: PNode<br/>Strings, seqs, objects, complex types"]
    RkRegAddr["rkRegisterAddr<br/>regAddr: ptr TFullReg<br/>Address of another register"]
    RkNodeAddr["rkNodeAddr<br/>nodeAddr: ptr PNode<br/>Address of AST node field"]
    
    TFullReg --> RkNone
    TFullReg --> RkInt
    TFullReg --> RkFloat
    TFullReg --> RkNode
    TFullReg --> RkRegAddr
    TFullReg --> RkNodeAddr
```

The VM uses **value semantics** for simple types (`rkInt`, `rkFloat`) and **reference semantics** for complex types (`rkNode`). The `rkRegisterAddr` and `rkNodeAddr` kinds support address-of operations for `var` parameters and pointer manipulation.

**Sources**: [compiler/vmdef.nim:221-232](), [compiler/vm.nim:93-128]()

### Key Operation Categories

**Arithmetic Operations** (`opcAddInt`, `opcSubInt`, `opcMulInt`, etc.):
```
opcAddInt ra, rb, rc  # regs[ra].intVal = regs[rb].intVal + regs[rc].intVal
opcAddFloat ra, rb, rc  # regs[ra].floatVal = regs[rb].floatVal + regs[rc].floatVal
```

**Load/Store Operations**:
```
opcLdArr ra, rb, rc    # regs[ra] = regs[rb].node[regs[rc].intVal]
opcWrArr ra, rb, rc    # regs[ra].node[regs[rb].intVal] = regs[rc]
opcLdObj ra, rb, field # regs[ra] = regs[rb].node.sons[field]
opcWrObj ra, field, rc # regs[ra].node.sons[field] = regs[rc]
```

**String/Sequence Operations**:
```
opcLenSeq ra, rb       # regs[ra].intVal = regs[rb].node.len
opcSetLenSeq ra, rb    # setLen(regs[ra].node, regs[rb].intVal)
opcConcatStr ra, rb, rc # regs[ra].node.strVal = regs[rb].strVal & regs[rc].strVal
```

**Control Flow**:
```
opcFJmp ra, offset     # if regs[ra].intVal == 0: pc += offset
opcJmp offset          # pc += offset
opcJmpBack offset      # pc += offset (with loop iteration check)
```

**Sources**: [compiler/vmdef.nim:52-186](), [compiler/vm.nim:613-1450]()

## Exception Handling

The VM implements exception handling using a **safepoint chain**:

```mermaid
graph TB
    subgraph "PStackFrame"
        Frame["tos: PStackFrame<br/>Current call frame"]
        SafePoints["safePoints: seq[int]<br/>Stack of exception handlers"]
    end
    
    subgraph "Exception Flow"
        Try["opcTry instruction<br/>pushSafePoint(f, pc)"]
        
        Raise["Exception raised<br/>opcRaise or VM error"]
        
        Find["findExceptionHandler(c, f, exc)<br/>Walk safepoint chain"]
        
        Match{{"Handler matches<br/>exception type?"}}
        
        Handler["Jump to exception handler<br/>ExceptionGotoHandler"]
        
        Finally["Execute finally block<br/>ExceptionGotoFinally"]
        
        Unhandled["Unhandled exception<br/>ExceptionGotoUnhandled<br/>bailOut()"]
    end
    
    Try --> SafePoints
    Raise --> Find
    Find --> Match
    Match -->|Yes| Handler
    Match -->|No, has finally| Finally
    Match -->|No, no finally| Unhandled
    Finally --> Unhandled
    
    Handler -.pops.-> SafePoints
    Finally -.pops.-> SafePoints
```

Exception handler structure in bytecode:
1. `opcTry` instruction marks the start and stores the handler offset
2. Exception handler chain consists of:
   - `opcExcept` with end-of-block offset
   - One or more `opcExcept` instructions with type indices
   - Handler body code
3. Optional `opcFinally` block executes regardless of exception
4. `opcFinallyEnd` marks completion

**Sources**: [compiler/vm.nim:283-382](), [compiler/vmgen.nim:552-596]()

## Macro Execution and Compile-Time Evaluation

### Static Block Evaluation

When the compiler encounters a `static` block or needs to evaluate a constant expression, it:

1. **Generates bytecode** for the expression via `vmgen.genProc`
2. **Executes** the bytecode via `vm.rawExecute`
3. **Extracts** the result from register 0 and converts back to AST

```mermaid
graph LR
    Static["static:<br/>  let x = 2 + 3"]
    
    AST["AST: nkStaticStmt<br/>nkLetSection"]
    
    VMGen["vmgen.genProc<br/>Generate bytecode"]
    
    Bytecode["Bytecode:<br/>opcLdImmInt r0, 2<br/>opcLdImmInt r1, 3<br/>opcAddInt r0, r0, r1<br/>opcRet"]
    
    Execute["vm.rawExecute<br/>Execute bytecode"]
    
    Result["Result: r0.intVal = 5<br/>Convert to nkIntLit"]
    
    Static --> AST
    AST --> VMGen
    VMGen --> Bytecode
    Bytecode --> Execute
    Execute --> Result
```

**Sources**: [compiler/vm.nim:1-12](), [compiler/semfold.nim:57-61]()

### Macro Execution

Macros receive their AST arguments as `NimNode` values (represented as `PNode` internally). The macro body executes in the VM with access to special **macro API opcodes**:

| Opcode Category | Examples | Purpose |
|----------------|----------|---------|
| AST construction | `opcNNewNimNode`, `opcNCopyNimNode` | Create new AST nodes |
| AST manipulation | `opcNAdd`, `opcNDel`, `opcNSetChild` | Modify AST structure |
| AST inspection | `opcNKind`, `opcNIntVal`, `opcNStrVal` | Read node properties |
| Symbol operations | `opcNBindSym`, `opcGenSym` | Symbol binding |
| Type operations | `opcNGetType`, `opcNGetSize` | Type introspection |
| Code generation | `opcParseExprToAst`, `opcParseStmtToAst` | Parse string to AST |

**Example macro execution flow**:
```mermaid
graph TB
    Call["Macro invocation<br/>myMacro(arg1, arg2)"]
    
    Setup["Setup VM context<br/>c.mode = emStaticExpr"]
    
    Args["Pass arguments as PNode<br/>Store in registers"]
    
    Execute["Execute macro body<br/>VM interprets bytecode"]
    
    MacroOps["Macro API operations<br/>opcNAdd, opcNNewNimNode, etc."]
    
    Result["Return result AST<br/>from register 0"]
    
    Insert["Insert result into<br/>calling code"]
    
    Call --> Setup
    Setup --> Args
    Args --> Execute
    Execute --> MacroOps
    MacroOps --> Execute
    Execute --> Result
    Result --> Insert
```

**Sources**: [compiler/vm.nim:1452-1616](), [lib/core/macros.nim:1-30](), [compiler/vmdef.nim:116-149]()

## VM Context and State

The `PCtx` object maintains all VM state during compilation:

```mermaid
graph TB
    PCtx["PCtx (VM Context)"]
    
    subgraph "Bytecode Storage"
        Code["code: seq[TInstr]<br/>Generated instructions"]
        Debug["debug: seq[TLineInfo]<br/>Source locations"]
        Constants["constants: PNode<br/>Constant pool"]
        Types["types: seq[PType]<br/>Type information"]
    end
    
    subgraph "Execution State"
        CallDepth["callDepth: int<br/>Recursion depth"]
        LoopIter["loopIterations: int<br/>Infinite loop detection"]
        Exception["currentExceptionA/B: PNode<br/>Active exception"]
        ExInstr["exceptionInstr: int<br/>Instruction that raised"]
    end
    
    subgraph "Compilation Context"
        Module["module: PSym<br/>Current module"]
        Proc["prc: PProc<br/>Current procedure context"]
        Mode["mode: TEvalMode<br/>emConst/emStaticExpr/etc"]
        Features["features: TSandboxFlags<br/>Allowed operations"]
    end
    
    subgraph "Global State"
        Globals["globals: PNode<br/>Global variables"]
        Callbacks["callbacks: seq[VmCallback]<br/>FFI callbacks"]
        ErrorFlag["errorFlag: string<br/>Error state"]
    end
    
    PCtx --> Code
    PCtx --> Debug
    PCtx --> Constants
    PCtx --> Types
    PCtx --> CallDepth
    PCtx --> LoopIter
    PCtx --> Exception
    PCtx --> ExInstr
    PCtx --> Module
    PCtx --> Proc
    PCtx --> Mode
    PCtx --> Features
    PCtx --> Globals
    PCtx --> Callbacks
    PCtx --> ErrorFlag
```

**TEvalMode** determines why the VM is evaluating code:
- `emRepl`: REPL mode evaluation
- `emConst`: Const expression evaluation (strict spec compliance)
- `emOptimize`: Optimization/constant folding
- `emStaticExpr`: Explicit `static` context
- `emStaticStmt`: `static` statement

**TSandboxFlags** control what operations are permitted:
- `allowCast`: Allow unsafe `cast` operations
- `allowInfiniteLoops`: Disable loop iteration limit
- `allowInfiniteRecursion`: Disable recursion depth limit

**Sources**: [compiler/vmdef.nim:245-278](), [compiler/vmdef.nim:192-205]()

## Performance Characteristics

### Register Allocation Overhead

The VM tracks register usage in `c.prc.regInfo`:
- Each entry is `tuple[inUse: bool, kind: TSlotKind]`
- Linear scan for free registers when pressure is low
- Aggressive reuse when `>= 40` registers allocated
- Maximum 65,535 registers per procedure

### Instruction Decoding

The VM uses a simple `case` statement for dispatch rather than computed goto. Each iteration:
1. Fetches instruction: `instr = c.code[pc]`
2. Extracts opcode: `instr.opcode`
3. Decodes operands: `ra = instr.regA`, `rb = instr.regB`, etc.
4. Executes operation
5. Increments `pc` (unless jump)

When `traceCode` is enabled, additional debugging output is generated per instruction.

### Stack Frame Allocation

Call frames (`PStackFrame`) are allocated per function call and contain:
- Register file: `slots: seq[TFullReg]`
- Safepoint chain: `safePoints: seq[int]`
- Return address: `comesFrom: int`
- Procedure symbol: `prc: PSym`

**Sources**: [compiler/vm.nim:553-589](), [compiler/vmgen.nim:212-233]()

## Integration with Compilation Pipeline

```mermaid
graph TB
    subgraph "Semantic Analysis"
        Typed["Typed AST<br/>Types resolved<br/>Overloads selected"]
    end
    
    subgraph "AST Transformation"
        Lambda["Lambda lifting<br/>Closure conversion"]
        Destruct["Destructor injection<br/>ARC/ORC operations"]
        Transformed["Fully transformed AST"]
    end
    
    subgraph "VM Bytecode Generation"
        VMCheck{{"Needs VM execution?"}}
        VMGen["vmgen.genProc<br/>Generate bytecode"]
        VMExec["vm.rawExecute<br/>Execute at compile-time"]
        Result["Result AST node"]
    end
    
    subgraph "Backend Code Generation"
        CGen["C backend<br/>cgen.nim"]
        JSGen["JavaScript backend<br/>jsgen.nim"]
    end
    
    Typed --> Lambda
    Lambda --> Destruct
    Destruct --> Transformed
    
    Transformed --> VMCheck
    VMCheck -->|static/const/macro| VMGen
    VMGen --> VMExec
    VMExec --> Result
    
    Result --> CGen
    Result --> JSGen
    Transformed --> CGen
    Transformed --> JSGen
```

The VM integrates at multiple points:
1. **Constant folding** during semantic analysis (`semfold.nim` calls `getConstExpr`)
2. **Static evaluation** after type checking but before backend code gen
3. **Macro expansion** during semantic analysis when macro calls are encountered

**Sources**: Diagram 1, Diagram 2, [compiler/semfold.nim:57-61](), [compiler/vm.nim:483-486]()

## Limitations and Constraints

### Resource Limits

- **Max call depth**: Configurable via `--maxCallDepthVM` (default varies)
- **Max loop iterations**: Configurable via `--maxLoopIterationsVM` (prevents infinite loops)
- **Max registers**: 65,535 per procedure (hardware limit from 16-bit register field)

### Unsupported Operations

The VM cannot execute:
- Direct memory allocation via `alloc`/`dealloc`
- Raw pointer arithmetic beyond basic `cast`
- Inline assembly
- Foreign function interface (FFI) calls (unless wrapped in callbacks)
- Platform-specific syscalls

### Error Handling

When limits are exceeded or unsupported operations are attempted:
- `errTooManyIterations`: Loop iteration limit exceeded
- `errCallDepthExceeded`: Recursion depth limit exceeded
- `errNilAccess`: Attempted to dereference nil
- `stackTrace`: Generates compile-time stack trace via `stackTraceAux`

**Sources**: [compiler/vm.nim:512-521](), [compiler/vm.nim:35-88](), [compiler/vmgen.nim:228-230]()

---

# Page: Configuration and Options

# Compiler Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)
- [compiler/commands.nim](compiler/commands.nim)
- [compiler/condsyms.nim](compiler/condsyms.nim)
- [compiler/extccomp.nim](compiler/extccomp.nim)
- [compiler/lexer.nim](compiler/lexer.nim)
- [compiler/main.nim](compiler/main.nim)
- [compiler/msgs.nim](compiler/msgs.nim)
- [compiler/options.nim](compiler/options.nim)
- [compiler/parser.nim](compiler/parser.nim)
- [compiler/renderer.nim](compiler/renderer.nim)
- [doc/advopt.txt](doc/advopt.txt)
- [doc/grammar.txt](doc/grammar.txt)
- [lib/system.nim](lib/system.nim)

</details>



This page documents the compiler options available in the Nim compiler. It covers the different categories of options, how they're defined in the code, how they're processed from command-line arguments, and how they affect the compilation process. For information about commands like `nim doc` or `nim check`, see [Compiler](#2).

## Overview of the Compiler Options System

The Nim compiler supports numerous options that control how code is compiled, optimized, and linked. These options are defined in various enums and are processed through a hierarchical system.

### Option Types

```mermaid
classDiagram
    class ConfigRef["ConfigRef"]
    class TOption["TOption"]
    class TGlobalOption["TGlobalOption"]
    class Command["Command"]
    class TGCMode["TGCMode"]
    class ExceptionSystem["ExceptionSystem"]
    
    ConfigRef --> "TOptions" : options
    ConfigRef --> "TGlobalOptions" : globalOptions
    ConfigRef --> "Command" : cmd
    ConfigRef --> "TGCMode" : selectedGC
    ConfigRef --> "ExceptionSystem" : exc
    
    note for TOption "Regular compiler options\nlike runtime checks"
    note for TGlobalOption "Global options like\ndebug info, linking"
    note for Command "Main commands like\ncompile, check, doc"
    note for TGCMode "Garbage collector mode\narc, orc, etc."
    note for ExceptionSystem "Exception handling\nimplementation"
```

Sources: [compiler/options.nim:32-65](). [compiler/options.nim:137-148](). [compiler/options.nim:183-194](). [compiler/options.nim:261-266]().

## Regular Options (TOption)

Regular options (`TOption`) control compile-time and runtime behavior like bounds checking, overflow checking, and warnings. These are stored in the `options` field of `ConfigRef` as a set.

Key regular options include:

| Option | Description |
|--------|-------------|
| `optObjCheck` | Object conversion checks |
| `optFieldCheck` | Case variant field checks |
| `optRangeCheck` | Range checks |
| `optBoundsCheck` | Bounds checks |
| `optOverflowCheck` | Integer overflow checks |
| `optNaNCheck` | NaN checks |
| `optInfCheck` | Infinity checks |
| `optAssert` | Enable assertions |
| `optWarns` | Enable warnings |
| `optHints` | Enable hints |
| `optStackTrace` | Enable stack trace generation |

Sources: [compiler/options.nim:34-53](). [compiler/options.nim:500-507]().

## Global Options (TGlobalOption)

Global options (`TGlobalOption`) control broader aspects of compilation like debug information, library generation, and threadability. These are stored in the `globalOptions` field of `ConfigRef`.

Key global options include:

| Option | Description |
|--------|-------------|
| `optForceFullMake` | Force recompilation of all files |
| `optCDebug` | Generate C debugging information |
| `optGenDynLib` | Generate a dynamic library |
| `optGenStaticLib` | Generate a static library |
| `optGenGuiApp` | Generate a GUI application |
| `optGenScript` | Generate a script file for compilation |
| `optThreads` | Enable thread support |
| `optStackTrace` | Enable stack trace support |
| `optUseColors` | Use colors for terminal output |

Sources: [compiler/options.nim:56-112](). [compiler/options.nim:508-510]().

## Memory Management Options

The memory management mode is controlled by the `selectedGC` field of `ConfigRef`, which is of type `TGCMode`.

Available memory managers:

| Mode | Description |
|------|-------------|
| `gcArc` | Automatic reference counting |
| `gcOrc` | Automatic reference counting with cycle collector |
| `gcRefc` | Reference counting with cycle collector |
| `gcBoehm` | Boehm garbage collector |
| `gcRegions` | Region-based memory management |
| `gcMarkAndSweep` | Mark and sweep garbage collector |
| `gcNone` | No garbage collection |

Sources: [compiler/options.nim:183-194](). [compiler/commands.nim:576-620]().

## Configuration Reference

The `ConfigRef` type is the central repository for all compiler options, storing runtime options, global options, paths, compiler selection, and more.

```mermaid
classDiagram
    class ConfigRef {
        +options: TOptions
        +globalOptions: TGlobalOptions
        +selectedGC: TGCMode
        +excMech: ExceptionSystem
        +cCompiler: TSystemCC
        +outFile: RelativeFile
        +outDir: AbsoluteDir
        +searchPaths: seq[AbsoluteDir]
        +projectPath: AbsoluteDir
        +compileOptions: string
        +linkOptions: string
        +configVars: StringTableRef
        +symbols: StringTableRef
        +notes: TNoteKinds
        +mainPackageNotes: TNoteKinds
        +foreignPackageNotes: TNoteKinds
        +backend: TBackend
        +verbosity: int
        +...()
    }
```

Sources: [compiler/options.nim:337-452]().

## Default Options

Nim comes with predefined default options, which provide a good balance between performance and safety.

```nim
const
  DefaultOptions* = {optObjCheck, optFieldCheck, optRangeCheck,
    optBoundsCheck, optOverflowCheck, optAssert, optWarns, optRefCheck,
    optHints, optStackTrace, optLineTrace,
    optTrMacros, optStyleCheck, optCursorInference}
  DefaultGlobalOptions* = {optThreadAnalysis, optExcessiveStackTrace,
    optJsBigInt64}
```

Sources: [compiler/options.nim:504-510]().

## Command-Line Option Processing

```mermaid
flowchart TD
    A["Command-Line Arguments"] --> B["parseCommands()"]
    B --> C["processSwitch()"]
    C --> D["setOption()"]
    D --> E["ConfigRef"]
    
    subgraph "commands.nim"
        B
        C
        D
    end
    
    subgraph "options.nim"
        E
    end
    
    F["Environment Variables"] --> D
    G["Configuration Files"] --> D
```

The command-line arguments are processed in the following order:

1. Command parsing to determine the main command (e.g., compile, check)
2. Option processing to set various compiler options
3. Configuration creation and validation
4. Application of options to the compilation process

Sources: [compiler/commands.nim:127-183](). [compiler/commands.nim:257-306]().

## Setting Options Programmatically

Options can be set programmatically by manipulating the `ConfigRef` object:

```nim
# Setting a regular option
conf.options.incl optRangeCheck

# Setting a global option
conf.globalOptions.incl optThreads

# Setting the garbage collector
conf.selectedGC = gcArc
```

Sources: [compiler/options.nim:455-474](). [compiler/commands.nim:576-620]().

## How Options Affect Compilation

```mermaid
flowchart TD
    A["Command-Line\nOptions"] --> B["ConfigRef"]
    B --> C["Frontend\nCompilation"]
    B --> D["Backend\nCompilation"]

    C --> C1["Parser"]
    C --> C2["Semantic Analysis"]
    C --> C3["Macro Expansion"]
    
    D --> D1["Code Generation"]
    D --> D2["Optimization"]
    D --> D3["Linking"]
    
    E["Project Config\n(nim.cfg)"] --> B
    F["Environment\nVariables"] --> B
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
```

Compiler options affect different phases of the compilation process:

- **Parser options**: Affect how source code is parsed and tokenized
- **Semantic options**: Control type checking, overload resolution, etc.
- **Code generation options**: Determine the generated code (C, C++, JS)
- **Optimization options**: Control code optimization for speed or size
- **Linking options**: Determine how the final executable is linked

Sources: [compiler/main.nim:120-158](). [compiler/main.nim:240-277]().

## Common Command-Line Options

| Option | Description | Category |
|--------|-------------|----------|
| `-d:release` | Enable release mode optimizations | Define |
| `-d:danger` | Enable dangerous optimizations | Define |
| `--gc:arc` | Use ARC garbage collector | Memory Management |
| `--gc:orc` | Use ORC garbage collector (default) | Memory Management |
| `--opt:speed` | Optimize for speed | Optimization |
| `--opt:size` | Optimize for size | Optimization |
| `-c` | Compile only, don't link | Global Option |
| `--app:gui` | Create a GUI application | Global Option |
| `--app:console` | Create a console application | Global Option |
| `--threads:on` | Enable thread support | Global Option |
| `-o:file` | Set output file name | Output |
| `--out:file` | Set output file name | Output |
| `--outdir:dir` | Set output directory | Output |
| `--warning:X:on|off` | Turn warning X on or off | Warnings |
| `--hint:X:on|off` | Turn hint X on or off | Hints |
| `--verbosity:0|1|2` | Set compiler verbosity | Debugging |
| `--nimcache:path` | Set the nimcache directory | Cache |

Sources: [doc/advopt.txt:34-181](). [compiler/commands.nim:257-306]().

## Command Support by Backend

Different backends (C, C++, JavaScript) support different sets of options:

```mermaid
graph TB
    subgraph "Backends"
        C["C Backend\nbackendC"]
        CPP["C++ Backend\nbackendCpp"]
        JS["JavaScript Backend\nbackendJs"]
        OBJC["Objective-C Backend\nbackendObjc"]
    end
    
    subgraph "Memory Management"
        MM1["GC: ARC, ORC"]
        MM2["GC: Refc"]
        MM3["GC: Boehm"]
        MM4["GC: None"]
    end
    
    C --- MM1
    C --- MM2
    C --- MM3
    C --- MM4
    
    CPP --- MM1
    CPP --- MM2
    CPP --- MM3
    CPP --- MM4
    
    JS --- MM4
    
    OBJC --- MM1
    OBJC --- MM2
    OBJC --- MM3
    OBJC --- MM4
```

The memory management options depend on the selected backend. For example, when using the JavaScript backend, memory management options like `--gc:arc` are ignored.

Sources: [compiler/commands.nim:572-575](). [compiler/main.nim:240-277]().

## Configuration Files

Nim searches for configuration files in the following order:

1. System-wide config file (`/etc/nim/nim.cfg` on Unix, `%NIMROD%/config/nim.cfg` on Windows)
2. User-wide config file (`~/.config/nim/nim.cfg` on Unix, `%APPDATA%/nim/nim.cfg` on Windows)
3. Project-specific config file (`nim.cfg` in the project directory)
4. Additional config files specified with the `--config` option

Configuration files have the same syntax as command-line options, but each option is on a separate line.

Sources: [compiler/options.nim:125-133](). [compiler/commands.nim:498-525]().

## Notes, Warnings, and Hints

Nim provides a fine-grained system for warning and hint control:

```mermaid
flowchart TD
    A["TNoteKind"] --> B["notes"]
    A --> C["mainPackageNotes"]
    A --> D["foreignPackageNotes"]
    A --> E["warningAsErrors"]
    
    B["notes\n(All files)"]
    C["mainPackageNotes\n(Main package only)"]
    D["foreignPackageNotes\n(External deps)"]
    E["warningAsErrors\n(Treated as errors)"]
    
    style A stroke-width:2px
```

Notes, warnings, and hints can be controlled with `--warning`, `--hint`, and `--warningAsError` options.

Sources: [compiler/options.nim:376-385](). [compiler/msgs.nim:516-569](). [compiler/commands.nim:185-241]().

## External Compiler Options

For C/C++ compilation, you can pass options directly to the external compiler:

```
--passC:option    # Pass option to the C compiler
--passL:option    # Pass option to the linker
--cincludes:dir   # Add directory to C include path
--clibdir:dir     # Add directory to linker library path
--clib:lib        # Link with library
```

Sources: [compiler/extccomp.nim:379-389](). [doc/advopt.txt:92-99]().

## Debug and Development Options

Options for debugging and development:

| Option | Description |
|--------|-------------|
| `--debuginfo` | Generate debug information |
| `--debugger:native` | Use native debugger |
| `--linedir:on` | Generate #line directives |
| `--stacktrace:on` | Enable stack traces |
| `--linetrace:on` | Enable line tracing |
| `--excessiveStackTrace:on` | Show full file paths in stack traces |
| `--benchmarkVM:on` | Benchmark VM operations |
| `--profileVM:on` | Profile VM operations |

Sources: [compiler/options.nim:500-510](). [doc/advopt.txt:173-178]().

## Conclusion

The Nim compiler provides a rich set of options for controlling the compilation process, from high-level features like garbage collection to low-level optimizations. Understanding these options allows developers to fine-tune their compilation process for different use cases, whether optimizing for performance, safety, or debug information.

By setting the appropriate options, Nim developers can create applications that are both safe and efficient, tailored to their specific requirements.

---

# Page: Standard Library

# Standard Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)
- [compiler/commands.nim](compiler/commands.nim)
- [compiler/condsyms.nim](compiler/condsyms.nim)
- [compiler/extccomp.nim](compiler/extccomp.nim)
- [compiler/lexer.nim](compiler/lexer.nim)
- [compiler/main.nim](compiler/main.nim)
- [compiler/msgs.nim](compiler/msgs.nim)
- [compiler/options.nim](compiler/options.nim)
- [compiler/parser.nim](compiler/parser.nim)
- [compiler/pathutils.nim](compiler/pathutils.nim)
- [compiler/renderer.nim](compiler/renderer.nim)
- [compiler/vmhooks.nim](compiler/vmhooks.nim)
- [compiler/vmops.nim](compiler/vmops.nim)
- [doc/advopt.txt](doc/advopt.txt)
- [doc/grammar.txt](doc/grammar.txt)
- [lib/impure/rdstdin.nim](lib/impure/rdstdin.nim)
- [lib/js/jscore.nim](lib/js/jscore.nim)
- [lib/packages/docutils/dochelpers.nim](lib/packages/docutils/dochelpers.nim)
- [lib/posix/posix.nim](lib/posix/posix.nim)
- [lib/pure/asyncdispatch.nim](lib/pure/asyncdispatch.nim)
- [lib/pure/asyncfile.nim](lib/pure/asyncfile.nim)
- [lib/pure/asynchttpserver.nim](lib/pure/asynchttpserver.nim)
- [lib/pure/asyncnet.nim](lib/pure/asyncnet.nim)
- [lib/pure/base64.nim](lib/pure/base64.nim)
- [lib/pure/browsers.nim](lib/pure/browsers.nim)
- [lib/pure/dynlib.nim](lib/pure/dynlib.nim)
- [lib/pure/fenv.nim](lib/pure/fenv.nim)
- [lib/pure/hashes.nim](lib/pure/hashes.nim)
- [lib/pure/httpclient.nim](lib/pure/httpclient.nim)
- [lib/pure/httpcore.nim](lib/pure/httpcore.nim)
- [lib/pure/json.nim](lib/pure/json.nim)
- [lib/pure/math.nim](lib/pure/math.nim)
- [lib/pure/md5.nim](lib/pure/md5.nim)
- [lib/pure/nativesockets.nim](lib/pure/nativesockets.nim)
- [lib/pure/net.nim](lib/pure/net.nim)
- [lib/pure/os.nim](lib/pure/os.nim)
- [lib/pure/osproc.nim](lib/pure/osproc.nim)
- [lib/pure/parsejson.nim](lib/pure/parsejson.nim)
- [lib/pure/pathnorm.nim](lib/pure/pathnorm.nim)
- [lib/pure/random.nim](lib/pure/random.nim)
- [lib/pure/streamwrapper.nim](lib/pure/streamwrapper.nim)
- [lib/pure/terminal.nim](lib/pure/terminal.nim)
- [lib/std/appdirs.nim](lib/std/appdirs.nim)
- [lib/std/dirs.nim](lib/std/dirs.nim)
- [lib/std/files.nim](lib/std/files.nim)
- [lib/std/paths.nim](lib/std/paths.nim)
- [lib/std/private/jsutils.nim](lib/std/private/jsutils.nim)
- [lib/std/private/osseps.nim](lib/std/private/osseps.nim)
- [lib/std/symlinks.nim](lib/std/symlinks.nim)
- [lib/system.nim](lib/system.nim)
- [lib/windows/winlean.nim](lib/windows/winlean.nim)
- [lib/wrappers/openssl.nim](lib/wrappers/openssl.nim)
- [tests/async/hello.txt](tests/async/hello.txt)
- [tests/async/tasyncfile.nim](tests/async/tasyncfile.nim)
- [tests/int/tints.nim](tests/int/tints.nim)
- [tests/js/ttypedarray.nim](tests/js/ttypedarray.nim)
- [tests/lexer/tunary_minus.nim](tests/lexer/tunary_minus.nim)
- [tests/stdlib/tbase64.nim](tests/stdlib/tbase64.nim)
- [tests/stdlib/tdochelpers.nim](tests/stdlib/tdochelpers.nim)
- [tests/stdlib/tfenv.nim](tests/stdlib/tfenv.nim)
- [tests/stdlib/tfilesanddirs.nim](tests/stdlib/tfilesanddirs.nim)
- [tests/stdlib/tgetfileinfo.nim](tests/stdlib/tgetfileinfo.nim)
- [tests/stdlib/thashes.nim](tests/stdlib/thashes.nim)
- [tests/stdlib/thttpclient.nim](tests/stdlib/thttpclient.nim)
- [tests/stdlib/tjson.nim](tests/stdlib/tjson.nim)
- [tests/stdlib/tjsonmacro.nim](tests/stdlib/tjsonmacro.nim)
- [tests/stdlib/tjsonmacro_reject.nim](tests/stdlib/tjsonmacro_reject.nim)
- [tests/stdlib/tmath.nim](tests/stdlib/tmath.nim)
- [tests/stdlib/tnetconnect.nim](tests/stdlib/tnetconnect.nim)
- [tests/stdlib/tos.nim](tests/stdlib/tos.nim)
- [tests/stdlib/tosproc.nim](tests/stdlib/tosproc.nim)
- [tests/stdlib/tpaths.nim](tests/stdlib/tpaths.nim)
- [tests/stdlib/trandom.nim](tests/stdlib/trandom.nim)
- [tests/stdlib/tstrutils.nim](tests/stdlib/tstrutils.nim)
- [tests/system/tdollars.nim](tests/system/tdollars.nim)
- [tests/vm/tcastint.nim](tests/vm/tcastint.nim)

</details>



The Nim Standard Library is a comprehensive collection of modules providing essential functionality for Nim programs. It consists of the implicitly imported core system module and numerous additional modules covering file operations, networking, string manipulation, time handling, and more. This document provides an overview of the standard library's structure and functionality.

For compiler-specific information, see [Compiler](#2). For development tools, see [Development Tools](#4).

## Core System Module

The `system` module forms the foundation of Nim's standard library. It is implicitly imported by all Nim code, so explicit imports are unnecessary. Defined in `system.nim`, this module provides fundamental types, operations, memory management, and exception handling.

```mermaid
graph TD
    subgraph "system.nim Core Components"
        BasicTypes["Basic Types"] --> |"includes"| TypeClasses["int, float, string, seq, etc."]
        Operators["Operators"] --> |"includes"| OpExamples["==, +, -, *, etc."]
        Memory["Memory Management"] --> |"includes"| MemFeatures["new, alloc, dealloc, GC"]
        Exceptions["Exception Handling"] --> |"includes"| ExFeatures["try/except, raise"]
    end
```

### Basic Types and Operations

The core system module defines and implements fundamental types like `int`, `float`, `bool`, `char`, `string`, `array`, and `seq`. It provides range types like `Natural` (0 to high(int)) and `Positive` (1 to high(int)).

```nim
type
  byte* = uint8                 # Alias for uint8
  Natural* = range[0..high(int)] # Non-negative integers
  Positive* = range[1..high(int)] # Positive integers
```

Sources: [lib/system.nim:484-492]()

### Memory Management

Nim's system module includes memory management facilities like `new` for creating objects on the heap, memory allocation functions, and garbage collection controls.

```nim
proc new*[T](a: var ref T) {.magic: "New", noSideEffect.}
proc newSeq*[T](s: var seq[T], len: Natural) {.magic: "NewSeq", noSideEffect.}
```

Sources: [lib/system.nim:568-619](), [lib/system.nim:825-841]()

### Exception Handling

The system module defines the exception handling mechanism and exception hierarchy, starting with the `Exception` base class.

```nim
type
  Exception* {.compilerproc, magic: "Exception".} = object of RootObj
    parent*: ref Exception  # Parent exception (can be used as a stack)
    name*: cstring         # Exception name
    msg* {.exportc: "message".}: string # Exception message
    # ...
```

Sources: [lib/system.nim:530-547]()

## OS and File System Operations

The `os` module provides a cross-platform interface for operating system interactions, including file operations, environment variables, process execution, and path manipulation.

```mermaid
graph TD
    subgraph "OS Module Functionality"
        FileOps["File Operations"] --> |"includes"| FileFeatures["fileExists, copyFile, removeFile"]
        DirOps["Directory Operations"] --> |"includes"| DirFeatures["createDir, removeDir, walkDir"]
        PathOps["Path Manipulation"] --> |"includes"| PathFeatures["joinPath, splitPath, normalizePath"]
        ProcOps["Process Operations"] --> |"includes"| ProcFeatures["execCmd, execProcess, sleep"]
        EnvOps["Environment"] --> |"includes"| EnvFeatures["getEnv, setEnv, existsEnv"]
    end
```

### File and Directory Operations

The `os` module provides procedures for file and directory manipulation:

```nim
proc fileExists*(filename: string): bool
proc copyFile*(source, dest: string)
proc createDir*(path: string)
proc removeDir*(dir: string, checkDir = false)
```

Sources: [lib/pure/os.nim:10-46](), [lib/pure/os.nim:223-277]()

### Path Manipulation

The module includes functions for working with file paths:

```nim
proc splitPath*(path: string): tuple[head, tail: string]
proc joinPath*(head, tail: string): string
proc expandTilde*(path: string): string
```

Sources: [lib/pure/os.nim:110-138](), [lib/pure/os.nim:32-46]()

### Process Execution

The `os` module provides functions for executing external processes:

```nim
proc execCmd*(command: string): int
proc execProcess*(command: string, workingDir = "", args: openArray[string] = [],
                  env: StringTableRef = nil, options: set[ProcessOption] = {}): string
```

Sources: [lib/pure/os.nim:484-500](), [lib/pure/osproc.nim:78-118]()

## String Handling

Nim's standard library includes comprehensive string manipulation functionality through various modules, with `strutils.nim` being the primary module.

```mermaid
graph TD
    subgraph "String Manipulation Modules"
        StrUtils["strutils.nim"] --> |"provides"| StrUtilsFeatures["split, join, replace, format"]
        Unicode["unicode.nim"] --> |"provides"| UnicodeFeatures["Unicode operations"]
        ParseUtils["parseutils.nim"] --> |"provides"| ParseUtilsFeatures["parsing utilities"]
        RegEx["re.nim"] --> |"provides"| RegExFeatures["regular expressions"]
        StrFormat["strformat.nim"] --> |"provides"| StrFormatFeatures["string interpolation"]
    end
```

### Basic String Operations

The `strutils` module offers functions for common string operations:

```nim
func split*(s: string, sep: char, maxsplit: int = -1): seq[string]
func join*(a: openArray[string], sep: string = ""): string
func replace*(s, sub: string, by = ""): string
func strip*(s: string, chars: set[char] = Whitespace): string
```

Sources: [lib/pure/strutils.nim:421-506](), [lib/pure/strutils.nim:748-957]()

### Character Classification

Functions for classifying characters are provided:

```nim
func isAlphaAscii*(c: char): bool
func isDigit*(c: char): bool
func isSpaceAscii*(c: char): bool
```

Sources: [lib/pure/strutils.nim:138-174]()

### Case Conversion

The library includes functions for case conversion:

```nim
func toLowerAscii*(c: char): char
func toUpperAscii*(c: char): char
func toLowerAscii*(s: string): string
func toUpperAscii*(s: string): string
```

Sources: [lib/pure/strutils.nim:204-270]()

## Time Handling

The `times` module provides utilities for working with dates, times, and durations.

```mermaid
graph TD
    subgraph "times.nim Components"
        DateTime["DateTime"] --> |"represents"| DateTimeDesc["date and time value"]
        Time["Time"] --> |"represents"| TimeDesc["time as int64 nanoseconds"]
        Duration["Duration"] --> |"represents"| DurationDesc["time span in seconds and nanoseconds"]
        TimeInterval["TimeInterval"] --> |"represents"| TimeIntervalDesc["calendar interval (years, months, etc.)"]
        TimeOps["Time Operations"] --> |"includes"| TimeOpsDesc["now(), utc(), local(), parse(), format()"]
    end
```

### Date and Time Types

The module defines several types for representing time:

```nim
type
  Time* = distinct int64  # Nanoseconds since epoch
  DateTime* = object      # Calendar date + time representation
    # ...
  Duration* = object      # Time duration (seconds + nanoseconds)
    # ...
  TimeInterval* = object  # Calendar interval (years, months, days, etc.)
    # ...
```

Sources: [lib/pure/times.nim:206-244](), [lib/pure/times.nim:1152-1177]()

### Time Operations

Common time operations are provided:

```nim
proc now*(): DateTime  # Current local time
proc utc*(): DateTime  # Current UTC time
proc getTime*(): Time  # Current time as Time
proc parse*(format, timestr: string): DateTime  # Parse time string
proc format*(dt: DateTime, format: string): string  # Format time
```

Sources: [lib/pure/times.nim:1291-1396](), [lib/pure/times.nim:5044-5170]()

## Asynchronous Programming

Nim provides robust support for asynchronous programming through the `asyncdispatch` module and related modules.

```mermaid
graph TD
    subgraph "Async Programming Stack"
        AsyncDispatch["asyncdispatch.nim"] --> |"provides"| EventLoop["Event Loop"]
        AsyncDispatch --> |"provides"| Future["Future Type"]
        AsyncDispatch --> |"provides"| AsyncAwait["async/await mechanism"]
        AsyncNet["asyncnet.nim"] --> |"builds on"| AsyncDispatch
        AsyncNet --> |"provides"| AsyncSockets["Async Socket Operations"]
        AsyncHttpServer["asynchttpserver.nim"] --> |"builds on"| AsyncNet
        AsyncHttpServer --> |"provides"| HttpServer["HTTP Server"]
    end
```

### Future Type and Event Loop

The core of Nim's async model is the `Future` type and event loop:

```nim
type
  Future*[T] = ref object  # Represents a value that will be available in the future
  # ...

proc poll*(timeout = 500) # Poll for events with timeout in milliseconds
proc runForever*()        # Run the event loop forever
```

Sources: [lib/pure/asyncdispatch.nim:229-271]()

### async/await Mechanism

The module provides an `async` pragma and `await` operation for asynchronous programming:

```nim
proc async*(someProc: proc): Future[T]  # Mark a procedure as asynchronous
template await*(fut: Future): untyped   # Await a future's completion
```

Sources: [lib/pure/asyncdispatch.nim:10-19](), [lib/pure/asyncdispatch.nim:67-87]()

### Asynchronous IO

Asynchronous IO operations are provided:

```nim
proc connect*(socket: AsyncSocket, address: string, port: Port): Future[void]
proc send*(socket: AsyncSocket, data: string): Future[void]
proc recv*(socket: AsyncSocket, size: int): Future[string]
```

Sources: [lib/pure/asyncnet.nim:68-73](), [lib/pure/asyncnet.nim:273-321]()

## Networking

Nim's networking stack provides both synchronous and asynchronous interfaces for socket operations, HTTP clients, and HTTP servers.

```mermaid
graph TD
    subgraph "Networking Stack"
        NativeSockets["nativesockets.nim"] --> |"low-level socket API"| Net["net.nim"]
        Net --> |"synchronous sockets"| HttpClient["httpclient.nim"]
        AsyncDispatch["asyncdispatch.nim"] --> |"async foundation"| AsyncNet["asyncnet.nim"]
        AsyncNet --> |"async sockets"| AsyncHttpServer["asynchttpserver.nim"]
        AsyncNet --> |"used by"| HttpClient
    end
```

### Socket Operations

The `net` module provides synchronous socket operations:

```nim
proc newSocket*(domain = AF_INET, typ = SOCK_STREAM, protocol = IPPROTO_TCP): Socket
proc connect*(socket: Socket, address: string, port: Port)
proc send*(socket: Socket, data: string)
proc recv*(socket: Socket, size: int): string
```

Sources: [lib/pure/net.nim:157-177](), [lib/pure/net.nim:744-820]()

### HTTP Client

The `httpclient` module provides an HTTP client for making HTTP requests:

```nim
proc newHttpClient*(userAgent = defUserAgent, maxRedirects = 5,
                  sslContext = defaultSSLContext, proxy: Proxy = nil,
                  timeout = -1, headers = newHttpHeaders()): HttpClient
proc get*(client: HttpClient, url: string): Response
proc post*(client: HttpClient, url: string, body = "",
          multipart: MultipartData = nil): Response
```

Sources: [lib/pure/httpclient.nim:10-76](), [lib/pure/httpclient.nim:762-791]()

### HTTP Server

The `asynchttpserver` module provides an asynchronous HTTP server:

```nim
proc newAsyncHttpServer*(): AsyncHttpServer
proc serve*(server: AsyncHttpServer, port: Port,
           callback: proc (request: Request): Future[void],
           address = ""): Future[void]
```

Sources: [lib/pure/asynchttpserver.nim:10-32](), [lib/pure/asynchttpserver.nim:198-217]()

## Collections and Data Structures

Nim's standard library includes various collection types and data structures.

```mermaid
graph TD
    subgraph "Collections and Data Structures"
        Array["array[T]"] --> |"fixed-size"| ArrayDesc["fixed-size sequence"]
        Seq["seq[T]"] --> |"dynamic"| SeqDesc["dynamic array"]
        Table["Table[K, V]"] --> |"hash table"| TableDesc["key-value store"]
        OrderedTable["OrderedTable[K, V]"] --> |"preserves"| OrderDesc["insertion order"]
        Set["set[T]"] --> |"bit set"| SetDesc["set of elements"]
        Deque["Deque[T]"] --> |"double-ended"| DequeDesc["double-ended queue"]
    end
```

### Sequence Operations

The system module provides sequence operations:

```nim
proc newSeq*[T](len = 0.Natural): seq[T]
proc add*[T](x: var seq[T], y: T)
proc len*[T](x: seq[T]): int
proc `[]`*[T](x: seq[T], i: int): T
```

Sources: [lib/system.nim:633-651](), [lib/system.nim:900-916]()

### Tables

The `tables` module provides hash table implementations:

```nim
type
  Table*[K, V] = object  # Hash table
    # ...
  OrderedTable*[K, V] = object  # Hash table preserving insertion order
    # ...
```

## Platform-specific Libraries

Nim provides platform-specific modules for low-level access to operating system APIs.

### Windows API

The `winlean` module provides a lightweight wrapper around Windows API functions:

```nim
type
  Handle* = int
  DWORD* = int32
  WINBOOL* = int32
  # ...

proc CreateProcessW*(lpApplicationName, lpCommandLine: WideCString,
                   lpProcessAttributes, lpThreadAttributes: pointer,
                   bInheritHandles: WINBOOL, dwCreationFlags: DWORD,
                   lpEnvironment, lpCurrentDirectory: pointer,
                   lpStartupInfo: var STARTUPINFO,
                   lpProcessInformation: var PROCESS_INFORMATION): WINBOOL
```

Sources: [lib/windows/winlean.nim:21-43](), [lib/windows/winlean.nim:106-132]()

### POSIX API

The `posix` module provides access to POSIX APIs on Unix-like systems:

```nim
type
  Pid* = distinct int
  Time* = distinct int
  # ...

proc fork*(): Pid
proc waitpid*(pid: Pid, status: ptr cint, options: cint): Pid
proc kill*(pid: Pid, signal: cint): cint
```

Sources: [lib/posix/posix.nim:10-32](), [lib/posix/posix.nim:520-537]()

## SSL Support

Nim provides SSL support through the `ssl_config` and related modules. SSL support is enabled using the `-d:ssl` flag during compilation.

```nim
proc newContext*(protVersion = protSSLv23, verifyMode = CVerifyPeer,
                certFile = "", keyFile = ""): SslContext
proc wrapSocket*(ctx: SslContext, socket: Socket)
proc wrapConnectedSocket*(ctx: SslContext, socket: Socket, handshake: SslHandshakeType,
                        hostname = "")
```

Sources: [lib/pure/net.nim:117-147](), [lib/wrappers/openssl.nim:10-25]()

## Summary

Nim's standard library provides a comprehensive set of modules for various programming tasks, from low-level system operations to high-level abstractions. The library is designed to be cross-platform, with platform-specific details abstracted away where possible. The core `system` module provides fundamental types and operations, while other modules build upon this foundation to provide more specialized functionality.

The following table summarizes the key modules in the standard library:

| Module | Description |
|--------|-------------|
| system.nim | Core types, operators, memory management, exceptions |
| os.nim | File and directory operations, environment variables, process execution |
| strutils.nim | String manipulation, conversion, searching, replacement |
| times.nim | Date and time handling, formatting, parsing |
| asyncdispatch.nim | Asynchronous programming model with futures and event loop |
| net.nim | Synchronous socket operations |
| asyncnet.nim | Asynchronous socket operations |
| httpclient.nim | HTTP client for making HTTP requests |
| asynchttpserver.nim | Asynchronous HTTP server |
| winlean.nim | Windows API wrapper |
| posix.nim | POSIX API interface |

Sources: [lib/system.nim](), [lib/pure/os.nim](), [lib/pure/strutils.nim](), [lib/pure/times.nim](), [lib/pure/asyncdispatch.nim](), [lib/pure/net.nim](), [lib/pure/asyncnet.nim](), [lib/pure/httpclient.nim](), [lib/pure/asynchttpserver.nim](), [lib/windows/winlean.nim](), [lib/posix/posix.nim]()

---

# Page: System Module

# System Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)
- [compiler/commands.nim](compiler/commands.nim)
- [compiler/condsyms.nim](compiler/condsyms.nim)
- [compiler/extccomp.nim](compiler/extccomp.nim)
- [compiler/lexer.nim](compiler/lexer.nim)
- [compiler/main.nim](compiler/main.nim)
- [compiler/msgs.nim](compiler/msgs.nim)
- [compiler/options.nim](compiler/options.nim)
- [compiler/parser.nim](compiler/parser.nim)
- [compiler/renderer.nim](compiler/renderer.nim)
- [doc/advopt.txt](doc/advopt.txt)
- [doc/grammar.txt](doc/grammar.txt)
- [lib/system.nim](lib/system.nim)

</details>



## Purpose and Scope

The System Module (`lib/system.nim`) is the foundational module of Nim's standard library. It is implicitly imported into every Nim module and provides:

- Fundamental types (integers, floats, strings, containers)
- Core operators and built-in functions
- Exception hierarchy and error handling primitives
- Type-bound memory management operations (for ARC/ORC)
- Compiler magic procs that receive special treatment during compilation

Every Nim source file automatically imports the system module without requiring an explicit `import system` statement. The compiler depends on this module to function properly, and conversely, the system module depends on compiler magic to implement many of its features.

For detailed information about memory management operations (`=destroy`, `=copy`, `=sink`), see [Memory Management](#3.1.1). For OS abstraction and file operations, see [OS and File System](#3.2).

**Sources:** [lib/system.nim:1-50](), [compiler/options.nim:1-50]()

## Architecture Overview

```mermaid
graph TB
    subgraph "Every Nim Module"
        UserCode["User Code<br/>.nim file"]
    end
    
    subgraph "lib/system.nim"
        BasicTypes["Basic Types<br/>basic_types include"]
        Compilation["Compilation Checks<br/>compilation include"]
        MetaTypes["Meta Types<br/>static, type"]
        Containers["Container Types<br/>seq, array, openArray"]
        TypeBound["Type-Bound Operations<br/>=destroy, =copy, =sink"]
        Exceptions["Exception Hierarchy<br/>Exception, Defect"]
        Operators["Built-in Operators<br/>high, low, len, addr"]
        MemOps["Memory Operations<br/>new, sizeof, alignof"]
    end
    
    subgraph "Compiler Integration"
        Parser["Parser<br/>compiler/parser.nim"]
        SemAnalysis["Semantic Analysis<br/>compiler/sem.nim"]
        MagicRecognition["Magic Recognition<br/>{.magic.} pragma"]
    end
    
    UserCode -.implicit import.-> BasicTypes
    BasicTypes --> MetaTypes
    BasicTypes --> Containers
    BasicTypes --> Operators
    
    Compilation --> MetaTypes
    MetaTypes --> TypeBound
    Containers --> TypeBound
    TypeBound --> Exceptions
    Operators --> MemOps
    
    Parser -.uses.-> MetaTypes
    SemAnalysis -.instantiates.-> TypeBound
    MagicRecognition -.special treatment.-> Operators
    MagicRecognition -.special treatment.-> MemOps
```

**Sources:** [lib/system.nim:1-50](), [lib/system.nim:126-160](), [compiler/parser.nim:1-50]()

## Implicit Import Mechanism

The system module is implicitly imported into every Nim module through the compiler's internal mechanisms. This is hardcoded behavior:

- The compiler automatically adds system module symbols to every module's scope
- No explicit `import system` statement is allowed (it's redundant)
- User-defined modules cannot be named `system`

The constant `ThisIsSystem = true` at [lib/system.nim:126]() is used internally to detect when the system module itself is being compiled.

**Sources:** [lib/system.nim:11-17](), [lib/system.nim:126]()

## Fundamental Types

### Meta Types

The system module defines meta types that represent compile-time concepts:

| Type | Purpose | Magic |
|------|---------|-------|
| `static[T]` | Values that can be evaluated at compile-time | "Static" |
| `type[T]` | Type of all type values | "Type" |
| `typedesc` | Used for type parameters | Built-in |
| `Ordinal[T]` | Generic ordinal type (int, bool, char, enum) | "Ordinal" |
| `iterable[T]` | Expressions that yield T | "IterableType" |

```mermaid
graph LR
    TypeSystem["Type System"]
    
    StaticT["static[T]<br/>Compile-time values"]
    TypeT["type[T]<br/>Type expressions"]
    Ordinal["Ordinal[T]<br/>Orderable types"]
    Iterable["iterable[T]<br/>Yield expressions"]
    
    TypeSystem --> StaticT
    TypeSystem --> TypeT
    TypeSystem --> Ordinal
    TypeSystem --> Iterable
    
    StaticT -.example.-> StaticInt["static[int]<br/>static(42)"]
    TypeT -.example.-> TypeInt["type(int)<br/>typedesc[int]"]
    Ordinal -.includes.-> OrdTypes["int, bool, char<br/>enum, range"]
    Iterable -.used in.-> Iterators["iterator definitions"]
```

**Sources:** [lib/system.nim:40-96]()

### Container Types

Core container types provided by the system module:

```mermaid
graph TB
    Containers["Container Types"]
    
    Array["array[I, T]<br/>Fixed-length, stack-allocated"]
    Seq["seq[T]<br/>Dynamic, heap-allocated"]
    OpenArray["openArray[T]<br/>Slice view, procedure params"]
    Varargs["varargs[T]<br/>Variable arguments"]
    Set["set[T]<br/>Bit set for ordinal types"]
    UncheckedArray["UncheckedArray[T]<br/>No bounds checking"]
    
    Containers --> Array
    Containers --> Seq
    Containers --> OpenArray
    Containers --> Varargs
    Containers --> Set
    Containers --> UncheckedArray
    
    Array -.magic.-> ArrayMagic["Magic: Array"]
    Seq -.magic.-> SeqMagic["Magic: Seq"]
    OpenArray -.magic.-> OpenArrayMagic["Magic: OpenArray"]
    Set -.magic.-> SetMagic["Magic: Set"]
```

**Sources:** [lib/system.nim:187-200]()

### Special Type Modifiers

| Type | Purpose | Line Reference |
|------|---------|----------------|
| `range[T]` | Subrange of ordinal type | [lib/system.nim:187]() |
| `sink[T]` | Move semantics parameter | [lib/system.nim:202]() |
| `lent[T]` | Borrowed view (no copy) | [lib/system.nim:203]() |
| `owned[T]` | Owned reference (for ownership tracking) | [lib/system.nim:795-798]() |

**Sources:** [lib/system.nim:187-203](), [lib/system.nim:795-841]()

## Type-Bound Operations

Type-bound operations are special procedures that define how types interact with Nim's memory management system. These are crucial for ARC/ORC:

```mermaid
graph TB
    TypeBoundOps["Type-Bound Operations"]
    
    Destroy["=destroy<br/>Free resources"]
    Copy["=copy<br/>Deep copy assignment"]
    Sink["=sink<br/>Move with destruction"]
    WasMoved["=wasMoved<br/>Reset moved-from state"]
    Dup["=dup<br/>Explicit duplication"]
    Trace["=trace<br/>GC tracing"]
    
    TypeBoundOps --> Destroy
    TypeBoundOps --> Copy
    TypeBoundOps --> Sink
    TypeBoundOps --> WasMoved
    TypeBoundOps --> Dup
    TypeBoundOps --> Trace
    
    UserType["User Type<br/>object/ref"]
    
    UserType -.overrides.-> Destroy
    UserType -.overrides.-> Copy
    UserType -.overrides.-> Sink
    
    ARC["ARC/ORC<br/>Memory Management"]
    Destroy --> ARC
    Copy --> ARC
    Sink --> ARC
    WasMoved --> ARC
```

Key operations defined in system module:

- **`=destroy`**: Called when a value goes out of scope. Default implementation does nothing; can be overridden for custom cleanup [lib/system.nim:385-391]()
- **`=copy`**: Assignment operator that performs deep copy [lib/system.nim:376]()
- **`=sink`**: Move operation that transfers ownership [lib/system.nim:408-413]()
- **`=wasMoved`**: Resets object to binary zero state after move [lib/system.nim:161-167]()
- **`=dup`**: Explicit duplication (experimental) [lib/system.nim:403-406]()
- **`=trace`**: GC tracing hook (experimental) [lib/system.nim:415-418]()

The `move` proc explicitly moves a value and marks the source as moved [lib/system.nim:169-172]().

For comprehensive details on how these operations are generated and injected, see [Memory Management](#3.1.1) and [Destructor Injection and Move Optimization](#2.4.3).

**Sources:** [lib/system.nim:161-419](), [compiler/sempass2.nim:1-50]()

## Exception Hierarchy

The system module defines the base exception hierarchy that all exceptions inherit from:

```mermaid
graph TB
    RootObj["RootObj<br/>Base of object hierarchy"]
    Exception["Exception<br/>Base exception type"]
    Defect["Defect<br/>Uncatchable defects"]
    CatchableError["CatchableError<br/>Catchable errors"]
    
    RootObj --> Exception
    Exception --> Defect
    Exception --> CatchableError
    
    Exception -.fields.-> ExceptionFields["parent: ref Exception<br/>name: cstring<br/>msg: string<br/>trace: seq[StackTraceEntry]"]
    
    Defect -.semantic.-> DefectNote["Mapped to quit/trap<br/>Strictly uncatchable"]
    CatchableError -.semantic.-> CatchNote["Normal exceptions<br/>Can be caught"]
    
    StackTrace["StackTraceEntry<br/>procname, line, filename"]
    Exception --> StackTrace
```

### Exception Types

| Type | Purpose | Catchable |
|------|---------|-----------|
| `RootObj` | Base of Nim's object hierarchy | N/A |
| `Exception` | Base exception class | Yes |
| `Defect` | Runtime defects (can be mapped to quit) | No (with `--panics:on`) |
| `CatchableError` | Normal catchable exceptions | Yes |

### Stack Trace Support

The `StackTraceEntry` type stores stack trace information when exceptions occur:

- `procname`: Name of the procedure
- `line`: Line number
- `filename`: Source file name
- `frameMsg`: Optional message for the frame (when `NimStackTraceMsgs` is enabled)
- `programCounter`: PC value (when `nimStackTraceOverride` is defined)

**Sources:** [lib/system.nim:496-560](), [lib/system.nim:513-546]()

## Built-in Operations

### Memory Operations

The system module provides fundamental memory operations:

```mermaid
graph LR
    MemOps["Memory Operations"]
    
    Addr["addr[T]<br/>Take address"]
    New["new[T]<br/>Allocate reference"]
    UnsafeNew["unsafeNew[T]<br/>Allocate with size"]
    Sizeof["sizeof[T]<br/>Size in bytes"]
    Alignof["alignof[T]<br/>Alignment requirement"]
    Offsetof["offsetOf<br/>Field offset"]
    
    MemOps --> Addr
    MemOps --> New
    MemOps --> UnsafeNew
    MemOps --> Sizeof
    MemOps --> Alignof
    MemOps --> Offsetof
    
    Addr -.magic.-> AddrMagic["Magic: Addr"]
    New -.magic.-> NewMagic["Magic: New"]
    Sizeof -.magic.-> SizeofMagic["Magic: SizeOf"]
```

| Operation | Purpose | Magic | Line Reference |
|-----------|---------|-------|----------------|
| `addr[T]` | Returns pointer to memory location | "Addr" | [lib/system.nim:99-118]() |
| `new[T]` | Creates new traced reference | "New" / "NewFinalize" | [lib/system.nim:825-840]() |
| `unsafeNew[T]` | Allocates with explicit size | "New" | [lib/system.nim:567-576]() |
| `sizeof[T]` | Returns size in bytes | "SizeOf" | [lib/system.nim:578-611]() |
| `alignof[T]` | Returns alignment requirement | "AlignOf" | [lib/system.nim:597-598]() |
| `offsetOf` | Returns field offset in struct | "OffsetOf" | [lib/system.nim:600-607]() |

**Sources:** [lib/system.nim:99-612]()

### Container Operations

Operations for querying and manipulating containers:

| Operation | Applies To | Purpose | Magic |
|-----------|------------|---------|-------|
| `high[T]` | ordinal, enum, range, array, seq, string, cstring | Highest index/value | "High" |
| `low[T]` | ordinal, enum, range, array, seq, string, cstring | Lowest index/value | "Low" |
| `len` | openArray, varargs, array, seq, string, cstring | Length/size | "LengthOpenArray", "LengthStr", "LengthArray", "LengthSeq" |
| `setLen` | seq, string | Set length | "SetLengthSeq", "SetLengthStr" |
| `newSeq` | seq | Create sequence with length | "NewSeq" |
| `newSeqOfCap` | seq | Create sequence with capacity | "NewSeqOfCap" |

**Sources:** [lib/system.nim:205-282]() (high/low), [lib/system.nim:665-715]() (len), [lib/system.nim:614-663]() (newSeq), [lib/system.nim:943-984]() (setLen)

### Type Operations

Operations for runtime type checking and conversion:

```mermaid
graph TB
    TypeOps["Type Operations"]
    
    Typeof["typeof(x)<br/>Get type of expression"]
    Is["x is T<br/>Type equality check"]
    Isnot["x isnot T<br/>Type inequality"]
    Of["x of T<br/>Instance type check"]
    Cmp["cmp[T]<br/>Generic comparison"]
    
    TypeOps --> Typeof
    TypeOps --> Is
    TypeOps --> Isnot
    TypeOps --> Of
    TypeOps --> Cmp
    
    Typeof -.magic.-> TypeofMagic["Magic: TypeOf"]
    Is -.magic.-> IsMagic["Magic: Is"]
    Of -.magic.-> OfMagic["Magic: Of"]
    
    Typeof -.compile time.-> CTEval["Evaluated at compile-time"]
    Is -.static check.-> StaticCheck["Checks type equality"]
    Of -.runtime check.-> RTCheck["Checks inheritance"]
```

**Sources:** [lib/system.nim:57-87]() (typeof, type traits), [lib/system.nim:770-793]() (is/isnot), [lib/system.nim:850-874]() (of), [lib/system.nim:876-899]() (cmp)

### Slice and Range Operations

The `HSlice[T, U]` type represents inclusive ranges:

```nim
type
  HSlice*[T, U] = object   # "Heterogeneous" slice
    a*: T                  # Lower bound (inclusive)
    b*: U                  # Upper bound (inclusive)
  Slice*[T] = HSlice[T, T] # Homogeneous slice
```

The `..` operator constructs slices [lib/system.nim:426-445]().

**Sources:** [lib/system.nim:421-445]()

## Compiler Magic

Many system module operations have `{.magic: "MagicName".}` pragmas. This tells the compiler to provide special implementations:

```mermaid
graph TB
    MagicProcs["Magic Procedures"]
    
    CompilerRecognition["Compiler Recognition<br/>compiler/wordrecg.nim"]
    SpecialCodegen["Special Code Generation"]
    
    AddrMagic["addr<br/>Magic: Addr"]
    NewMagic["new<br/>Magic: New"]
    SizeofMagic["sizeof<br/>Magic: SizeOf"]
    HighMagic["high<br/>Magic: High"]
    LenMagic["len<br/>Magic: LengthSeq"]
    ArrGetMagic["[]<br/>Magic: ArrGet"]
    ArrPutMagic["[]=<br/>Magic: ArrPut"]
    AsgnMagic["=<br/>Magic: Asgn"]
    
    MagicProcs --> CompilerRecognition
    CompilerRecognition --> AddrMagic
    CompilerRecognition --> NewMagic
    CompilerRecognition --> SizeofMagic
    CompilerRecognition --> HighMagic
    CompilerRecognition --> LenMagic
    CompilerRecognition --> ArrGetMagic
    CompilerRecognition --> ArrPutMagic
    CompilerRecognition --> AsgnMagic
    
    AddrMagic --> SpecialCodegen
    NewMagic --> SpecialCodegen
    SizeofMagic --> SpecialCodegen
    
    SpecialCodegen -.generates.-> BackendCode["Backend-specific code<br/>C, JS, VM"]
```

### How Magic Works

1. **Declaration**: System module procs are marked with `{.magic: "Name".}` pragma
2. **Recognition**: Compiler's semantic analysis identifies magic procs by their magic string
3. **Special Treatment**: Instead of normal code generation, compiler emits optimized backend-specific code
4. **Type Safety**: Magic procs still go through type checking like normal procs

Example magic declarations:

```nim
proc `addr`*[T](x: T): ptr T {.magic: "Addr", noSideEffect.}
proc high*[T](x: typedesc[T]): T {.magic: "High", noSideEffect.}
proc len*[T](x: seq[T]): int {.magic: "LengthSeq".}
proc `[]`*[I: Ordinal;T](a: T; i: I): T {.magic: "ArrGet".}
proc `[]=`*[I: Ordinal;T,S](a: T; i: I; x: sink S) {.magic: "ArrPut".}
```

### Categories of Magic

| Category | Examples | Purpose |
|----------|----------|---------|
| Memory | `addr`, `new`, `sizeof`, `alignof` | Direct memory manipulation |
| Containers | `high`, `low`, `len`, `setLen` | Container introspection/modification |
| Array Access | `[]`, `[]=` | Subscript operators |
| Assignment | `=`, `=copy`, `=destroy`, `=sink` | Memory management hooks |
| Type Info | `typeof`, `is`, `of` | Type introspection |
| Construction | `@`, `newSeq`, `newString` | Container construction |

**Sources:** [lib/system.nim:99](), [lib/system.nim:218](), [lib/system.nim:371-381](), [lib/system.nim:614](), [compiler/wordrecg.nim:1-50]()

## String Operations

Basic string operations provided by the system module:

```mermaid
graph LR
    StringOps["String Operations"]
    
    Concat["& operator<br/>Concatenation"]
    Add["add<br/>In-place append"]
    NewString["newString<br/>Allocate with length"]
    NewStringOfCap["newStringOfCap<br/>Allocate with capacity"]
    SetLen["setLen<br/>Resize string"]
    
    StringOps --> Concat
    StringOps --> Add
    StringOps --> NewString
    StringOps --> NewStringOfCap
    StringOps --> SetLen
    
    Concat -.magic.-> ConcatMagic["Magic: ConStrStr"]
    Add -.magic.-> AddMagic["Magic: AppendStrCh<br/>AppendStrStr"]
    NewString -.magic.-> NewStrMagic["Magic: NewString"]
```

- **Concatenation (`&`)**: Combines strings and chars [lib/system.nim:1002-1025]()
- **`add`**: In-place append operations [lib/system.nim:1030-1048]()
- **`newString`**: Creates string with specified length [lib/system.nim:986-993]()
- **`newStringOfCap`**: Creates empty string with capacity [lib/system.nim:995-1000]()

**Sources:** [lib/system.nim:986-1048]()

## Integration with Compiler

The system module has a bidirectional relationship with the compiler:

```mermaid
graph TB
    subgraph "Compiler Components"
        Parser["Parser<br/>compiler/parser.nim"]
        SemAnalysis["Semantic Analysis<br/>compiler/sem.nim"]
        TypeCheck["Type Checking<br/>compiler/semtypes.nim"]
        SemPass2["Effects & DFA<br/>compiler/sempass2.nim"]
        Backends["Code Generators<br/>cgen, jsgen, vmgen"]
    end
    
    subgraph "lib/system.nim"
        Types["Fundamental Types"]
        Magic["Magic Procs"]
        TypeBound["Type-Bound Ops"]
        Exceptions["Exception Types"]
    end
    
    Parser -.recognizes.-> Types
    SemAnalysis -.uses.-> Magic
    SemAnalysis -.instantiates.-> TypeBound
    TypeCheck -.validates against.-> Types
    SemPass2 -.generates calls to.-> TypeBound
    Backends -.special codegen for.-> Magic
    
    Types -.requires.-> Parser
    Magic -.requires.-> SemAnalysis
    TypeBound -.requires.-> SemPass2
    Exceptions -.used by.-> Backends
```

### Compiler Dependencies on System

1. **Parser**: Recognizes built-in types like `int`, `string`, `seq` [compiler/parser.nim:1-50]()
2. **Semantic Analysis**: Implicitly imports system module into all modules [compiler/sem.nim:1-50]()
3. **Type Checking**: Validates operations against system type definitions [compiler/semtypes.nim:1-50]()
4. **Effects Pass**: Generates calls to type-bound operations for memory management [compiler/sempass2.nim:1-50]()
5. **Code Generation**: Emits backend-specific code for magic operations [compiler/cgen.nim:1-50](), [compiler/jsgen.nim:1-50]()

### System Dependencies on Compiler

1. **Magic Recognition**: Compiler must recognize and handle magic procs specially
2. **Type-Bound Op Generation**: Compiler generates `=destroy`, `=copy`, `=sink` for types [compiler/liftdestructors.nim:1-50]()
3. **Implicit Calls**: Compiler inserts destructor and assignment calls automatically [compiler/injectdestructors.nim:1-50]()
4. **Compile-Time Evaluation**: System procs like `sizeof`, `typeof` evaluated at compile-time

**Sources:** [lib/system.nim:11-13](), [compiler/options.nim:1-50](), [compiler/parser.nim:1-50](), [compiler/sem.nim:1-50]()

## Constants and Platform Information

The system module exposes compile-time constants about the platform and compiler configuration:

| Constant | Type | Purpose | Line Reference |
|----------|------|---------|----------------|
| `appType` | `string` | Application type: "console", "gui", "lib" | [lib/system.nim:456-458]() |
| `cpuEndian` | `Endianness` | CPU endianness (littleEndian or bigEndian) | [lib/system.nim:1054]() |
| `hostOS` | `string` | Host operating system name | [lib/system.nim:1059]() |
| `hostCPU` | `string` | Host CPU architecture | [lib/system.nim:1066]() |
| `ThisIsSystem` | `bool` | True when compiling system module itself | [lib/system.nim:126]() |

These constants are set by compiler magic and can be used for conditional compilation.

**Sources:** [lib/system.nim:126](), [lib/system.nim:456](), [lib/system.nim:1050-1067]()

## Module Includes

The system module is composed of several included sub-modules for organization:

```mermaid
graph TB
    System["lib/system.nim"]
    
    BasicTypes["system/basic_types<br/>Primitive type definitions"]
    Compilation["system/compilation<br/>Compile-time checks"]
    Arithmetics["system/arithmetics<br/>Arithmetic operators"]
    Comparisons["system/comparisons<br/>Comparison operators"]
    Inclrtl["system/inclrtl<br/>C runtime includes"]
    Hti["system/hti<br/>Type information"]
    Setops["system/setops<br/>Set operations"]
    Exceptions["system/exceptions<br/>Exception handling"]
    
    System --> BasicTypes
    System --> Compilation
    System --> Arithmetics
    System --> Comparisons
    System --> Inclrtl
    System --> Hti
    System --> Setops
    System --> Exceptions
```

Key includes:
- `system/basic_types`: Core primitive types [lib/system.nim:25]()
- `system/compilation`: Compile-time configuration [lib/system.nim:34]()
- `system/arithmetics`: Arithmetic operations [lib/system.nim:452]()
- `system/comparisons`: Comparison operations [lib/system.nim:453]()
- `system/exceptions`: Exception infrastructure [lib/system.nim:556-560]()
- `system/setops`: Set operations [lib/system.nim:741]()

**Sources:** [lib/system.nim:25](), [lib/system.nim:34](), [lib/system.nim:452-453](), [lib/system.nim:556-560](), [lib/system.nim:741]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)
- [compiler/commands.nim](compiler/commands.nim)
- [compiler/condsyms.nim](compiler/condsyms.nim)
- [compiler/dfa.nim](compiler/dfa.nim)
- [compiler/extccomp.nim](compiler/extccomp.nim)
- [compiler/injectdestructors.nim](compiler/injectdestructors.nim)
- [compiler/lexer.nim](compiler/lexer.nim)
- [compiler/liftdestructors.nim](compiler/liftdestructors.nim)
- [compiler/main.nim](compiler/main.nim)
- [compiler/msgs.nim](compiler/msgs.nim)
- [compiler/options.nim](compiler/options.nim)
- [compiler/parser.nim](compiler/parser.nim)
- [compiler/renderer.nim](compiler/renderer.nim)
- [compiler/sempass2.nim](compiler/sempass2.nim)
- [compiler/typeallowed.nim](compiler/typeallowed.nim)
- [compiler/varpartitions.nim](compiler/varpartitions.nim)
- [doc/advopt.txt](doc/advopt.txt)
- [doc/grammar.txt](doc/grammar.txt)
- [lib/system.nim](lib/system.nim)
- [tests/arc/tarcmisc.nim](tests/arc/tarcmisc.nim)
- [tests/arc/tmovebug.nim](tests/arc/tmovebug.nim)
- [tests/arc/topt_no_cursor.nim](tests/arc/topt_no_cursor.nim)
- [tests/arc/trtree.nim](tests/arc/trtree.nim)
- [tests/destructor/t7346.nim](tests/destructor/t7346.nim)
- [tests/destructor/tmove_objconstr.nim](tests/destructor/tmove_objconstr.nim)
- [tests/destructor/tobjfield_analysis.nim](tests/destructor/tobjfield_analysis.nim)
- [tests/destructor/tuse_result_prevents_sinks.nim](tests/destructor/tuse_result_prevents_sinks.nim)
- [tests/views/tcan_compile_nim.nim](tests/views/tcan_compile_nim.nim)
- [tests/views/tdont_mutate.nim](tests/views/tdont_mutate.nim)

</details>



## Purpose and Scope

This document describes Nim's memory management system, specifically the implementation of ARC (Automatic Reference Counting) and ORC (Owned References Counting). These memory management strategies are implemented through a sophisticated system of type-bound operations and compile-time analysis that automatically inserts memory management calls into the generated code.

The system operates at compile time, analyzing code to determine optimal placement of destructor calls, copy operations, and move operations. For information about the general compilation pipeline, see [Compilation Pipeline](#1.1). For details about AST transformations more broadly, see [AST Transformation](#2.4).

## Type-Bound Operations

Nim's memory management is based on five core type-bound operations that can be defined for any type. These operations are stored as attached operations on the type itself and are invoked automatically by the compiler.

```mermaid
graph TB
    Type["PType<br/>(any user type)"]
    
    Destroy["=destroy<br/>attachedDestructor<br/>Frees resources"]
    Copy["=copy<br/>attachedAsgn<br/>Deep copy"]
    Sink["=sink<br/>attachedSink<br/>Move with destroy source"]
    WasMoved["=wasMoved<br/>attachedWasMoved<br/>Reset moved-from state"]
    Dup["=dup<br/>attachedDup<br/>Duplicate value"]
    
    Type --> Destroy
    Type --> Copy
    Type --> Sink
    Type --> WasMoved
    Type --> Dup
    
    Destroy -.calls.-> WasMoved
    Sink -.calls.-> Destroy
```

**Type-Bound Operation Hooks in System Module**

The `=destroy`, `=copy`, `=sink`, `=wasMoved`, and `=dup` operations are declared in the system module with special compiler magic. These declarations provide the interface that user code can override to customize memory management behavior for specific types.

| Operation | Purpose | When Invoked |
|-----------|---------|--------------|
| `=destroy` | Free resources | End of scope, before reassignment |
| `=copy` | Deep copy | Assignment when not last read |
| `=sink` | Move with destroy | Assignment from temporary or last read |
| `=wasMoved` | Reset state | After value has been moved out |
| `=dup` | Duplicate | Explicit duplication requests |

**Sources:** [lib/system.nim:161-184](), [lib/system.nim:384-418](), [compiler/ast.nim:TTypeAttachedOp](), [compiler/sempass2.nim:128-144]()

## Operation Generation

When a type requires memory management (contains managed memory, has custom destructors, etc.), the compiler automatically generates implementations for the type-bound operations. This process is called "lifting" and is handled by the `liftdestructors` module.

```mermaid
graph TB
    sempass2["sempass2.nim<br/>createTypeBoundOps"]
    
    liftdestructors["liftdestructors.nim<br/>createTypeBoundOps"]
    
    produceSym["produceSym<br/>Create operation symbol"]
    
    fillBody["fillBody<br/>Generate operation body"]
    
    attachedOp["Attached to PType<br/>via TTypeAttachedOp"]
    
    sempass2 -->|"Type needs ops"| liftdestructors
    liftdestructors --> produceSym
    produceSym --> fillBody
    fillBody --> attachedOp
    
    fillBody -->|"For objects"| fillBodyObjTImpl["fillBodyObjTImpl<br/>Handle object fields"]
    fillBody -->|"For tuples"| fillBodyTup["fillBodyTup<br/>Handle tuple elements"]
    fillBody -->|"For sequences"| considerAsgnOrSink["considerAsgnOrSink<br/>Generate sequence ops"]
```

**Operation Lifting Process**

The lifting process examines the type structure recursively:

1. **Detection Phase**: `sempass2.nim` identifies types needing operations when they appear in assignments, parameter passing, or local variable declarations
2. **Symbol Creation**: `produceSym` creates a new symbol for the operation with appropriate signature
3. **Body Generation**: `fillBody` recursively generates the operation body by handling each field/element
4. **Attachment**: The generated operation is attached to the type via `setAttachedOp`

For object types, the destructor calls field destructors in reverse declaration order. For inherited types, the base destructor is called after derived fields are destroyed. The `fillBodyObjTImpl` function handles this logic.

**Sources:** [compiler/sempass2.nim:128-144](), [compiler/liftdestructors.nim:42-46](), [compiler/liftdestructors.nim:58-62](), [compiler/liftdestructors.nim:189-267]()

## Data Flow Analysis

To optimize memory operations, the compiler performs data flow analysis to determine when a variable usage is its "last read". If a usage is provably the last read, the compiler can emit a move operation instead of a copy, avoiding unnecessary duplication.

```mermaid
graph TB
    constructCfg["constructCfg<br/>dfa.nim<br/>Build control flow graph"]
    
    CFG["ControlFlowGraph<br/>seq[Instr]"]
    
    InstrKind["InstrKind<br/>goto, fork, loop, def, use"]
    
    isLastReadImpl["isLastReadImpl<br/>injectdestructors.nim<br/>Analyze variable lifetime"]
    
    Result["Last read decision:<br/>move vs copy"]
    
    constructCfg --> CFG
    CFG --> InstrKind
    InstrKind --> isLastReadImpl
    isLastReadImpl --> Result
    
    use["use instruction<br/>Variable is read"]
    def["def instruction<br/>Variable is written"]
    
    InstrKind --> use
    InstrKind --> def
    
    isLastReadImpl -->|"No more uses"| CanMove["Can move:<br/>genWasMoved"]
    isLastReadImpl -->|"Used again"| MustCopy["Must copy:<br/>genCopy"]
```

**Control Flow Graph Structure**

The control flow graph linearizes the AST into a sequence of instructions that can be analyzed efficiently:

- `goto`: Unconditional jump to destination
- `fork`: Conditional branch (if/case statement)
- `loop`: Backward jump for loops
- `def`: Variable definition/write
- `use`: Variable read/usage

The analysis walks forward from a `use` instruction to determine if any subsequent code path contains another `use` of the same variable. If no path leads to another use before a `def` (redefinition), the usage is a last read.

**Sources:** [compiler/dfa.nim:32-42](), [compiler/injectdestructors.nim:100-164](), [compiler/injectdestructors.nim:171-175]()

## Destructor Injection and Move Optimization

The `injectdestructors` module performs an AST-to-AST transformation that inserts explicit calls to the type-bound operations. This pass runs after semantic analysis but before code generation.

```mermaid
graph TB
    p["p proc<br/>injectdestructors.nim<br/>Main AST traversal"]
    
    moveOrCopy["moveOrCopy<br/>Decide move vs copy"]
    
    isLastRead["isLastRead<br/>Check via DFA"]
    
    genSink["genSink<br/>Generate wasMoved call"]
    genCopy["genCopy<br/>Generate copy call"]
    
    Scope["Scope object<br/>Track locals & cleanup"]
    
    p --> moveOrCopy
    moveOrCopy --> isLastRead
    
    isLastRead -->|"Yes: last read"| genSink
    isLastRead -->|"No: used again"| genCopy
    
    p --> Scope
    
    Scope --> vars["vars: seq[PSym]<br/>Local variables"]
    Scope --> wasMoved["wasMoved: seq[PNode]<br/>Reset calls"]
    Scope --> final["final: seq[PNode]<br/>Destructors"]
```

**Move-to-Copy Decision Process**

At each assignment `x = expr`:

1. Analyze `expr` to determine if it's the last read of its source variable
2. If last read and source is movable: emit `=sink` operation (which calls `=wasMoved` on source)
3. If not last read: emit `=copy` operation
4. Special case for `sink` parameters: always move
5. First writes (detected by `nfFirstWrite` flag): can skip destructor on destination

**Sources:** [compiler/injectdestructors.nim:84-90](), [compiler/injectdestructors.nim:100-175](), [compiler/injectdestructors.nim:237-358]()

## Scope Management

The destructor injection system uses a scope-based approach to manage variable lifetimes. Each lexical scope tracks its local variables and ensures proper cleanup at scope exit.

```mermaid
graph TB
    Scope["Scope<br/>injectdestructors.nim"]
    
    vars["vars: seq[PSym]<br/>Variables declared in scope"]
    wasMoved["wasMoved: seq[PNode]<br/>wasMoved calls to emit"]
    final["final: seq[PNode]<br/>Destructor calls to emit"]
    locals["locals: seq[PSym]<br/>All locals in tree"]
    needsTry["needsTry: bool<br/>Wrap in try-finally"]
    parent["parent: ptr Scope<br/>Enclosing scope"]
    
    Scope --> vars
    Scope --> wasMoved
    Scope --> final
    Scope --> locals
    Scope --> needsTry
    Scope --> parent
    
    ExitScope["Scope Exit Processing"]
    
    ExitScope -->|"1"| DeclareTemps["Declare temporaries"]
    ExitScope -->|"2"| ExecuteBody["Execute scope body"]
    ExitScope -->|"3"| EmitWasMoved["Emit wasMoved calls"]
    ExitScope -->|"4"| EmitDestructors["Emit destructors<br/>reverse order"]
    
    needsTry -->|"true"| TryFinally["Wrap in try-finally"]
```

**Scope Cleanup Order**

When a scope exits, cleanup happens in a specific order:

1. **Temporary Declaration**: Any temporaries created during scope are declared
2. **Body Execution**: The scope's code executes normally
3. **WasMoved Calls**: Variables that were moved-from are reset via `=wasMoved`
4. **Destructor Calls**: Destructors run in reverse order of variable declaration (LIFO)

If `needsTry` is true (because the scope contains operations that might raise exceptions), the destructor calls are wrapped in a `finally` clause to ensure cleanup even on exception paths.

**Sources:** [compiler/injectdestructors.nim:43-52](), [compiler/injectdestructors.nim:669-718]()

## Memory Safety Features

### Cursor Inference

Variables marked with the `{.cursor.}` pragma are excluded from automatic memory management. The compiler tracks cursor variables to prevent accidental use-after-free.

### Uninitialized Variable Tracking

The compiler tracks which variables have been initialized using the `init` field in the `TEffects` object during semantic analysis. Variables must be initialized before use.

### First Write Detection

The `nfFirstWrite` flag marks assignments that are guaranteed to be the first write to a variable in its scope. This allows the compiler to skip destructor calls on the destination, as it contains no valid data yet.

```mermaid
graph TB
    VarDecl["Variable Declaration<br/>var x: T"]
    
    ScopeTracking["scopes: Table[int, int]<br/>sempass2.TEffects<br/>Map var ID to scope"]
    
    FirstWrite["Assignment in same scope<br/>Set nfFirstWrite flag"]
    
    SkipDestructor["Skip =destroy on dest<br/>No valid data yet"]
    
    VarDecl --> ScopeTracking
    ScopeTracking --> FirstWrite
    FirstWrite --> SkipDestructor
    
    InitTracking["init: seq[int]<br/>sempass2.TEffects<br/>Track initialized vars"]
    
    CheckInit["initVar<br/>sempass2.nim<br/>Mark as initialized"]
    
    VarDecl --> InitTracking
    CheckInit --> InitTracking
```

**Sources:** [compiler/sempass2.nim:71-94](), [compiler/sempass2.nim:219-249](), [compiler/injectdestructors.nim:177-179]()

## Configuration and Control

Memory management behavior can be controlled through several mechanisms:

| Mechanism | Effect |
|-----------|--------|
| `--mm:arc` | Enable ARC (Automatic Reference Counting) |
| `--mm:orc` | Enable ORC (adds cycle detection to ARC) |
| `--mm:atomicArc` | Thread-safe variant of ARC |
| `{.cursor.}` pragma | Exclude variable from memory management |
| `sfGeneratedOp` flag | Skip operation generation in procedures with `nodestroy` |
| `nfFirstWrite` flag | Mark first write to optimize away destination destructor |

The memory management mode is stored in `ConfigRef.selectedGC` and checked throughout the compiler to enable or disable memory management features.

**Sources:** [compiler/options.nim:185-198](), [compiler/sempass2.nim:128-144](), [lib/system.nim:128]()

---

# Page: OS and File System

# OS and File System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/pathutils.nim](compiler/pathutils.nim)
- [lib/packages/docutils/dochelpers.nim](lib/packages/docutils/dochelpers.nim)
- [lib/pure/os.nim](lib/pure/os.nim)
- [lib/pure/pathnorm.nim](lib/pure/pathnorm.nim)
- [lib/std/appdirs.nim](lib/std/appdirs.nim)
- [lib/std/dirs.nim](lib/std/dirs.nim)
- [lib/std/files.nim](lib/std/files.nim)
- [lib/std/paths.nim](lib/std/paths.nim)
- [lib/std/private/osseps.nim](lib/std/private/osseps.nim)
- [lib/std/symlinks.nim](lib/std/symlinks.nim)
- [tests/stdlib/tdochelpers.nim](tests/stdlib/tdochelpers.nim)
- [tests/stdlib/tfilesanddirs.nim](tests/stdlib/tfilesanddirs.nim)
- [tests/stdlib/tgetfileinfo.nim](tests/stdlib/tgetfileinfo.nim)
- [tests/stdlib/tos.nim](tests/stdlib/tos.nim)
- [tests/stdlib/tpaths.nim](tests/stdlib/tpaths.nim)

</details>



This page documents the operating system abstraction layer and file system operations in Nim's standard library. This includes path manipulation, file and directory operations, platform-specific abstractions, and access to special system directories.

**Scope:** This page covers modules in `lib/pure/os.nim`, `lib/std/paths.nim`, `lib/std/files.nim`, `lib/std/dirs.nim`, `lib/std/appdirs.nim`, and related private modules. For process execution beyond `execShellCmd`, see the `osproc` module (not covered here). For asynchronous I/O operations, see [Asynchronous I/O](#3.3).

## Module Organization

The OS and file system functionality is organized into several layers, from low-level platform-specific code to high-level cross-platform APIs.

```mermaid
graph TB
    subgraph "High-Level API"
        OS["os.nim<br/>Main module<br/>Re-exports from private modules"]
        Paths["paths.nim<br/>Path type<br/>Path operations"]
        Files["files.nim<br/>File operations<br/>copyFile, moveFile, removeFile"]
        Dirs["dirs.nim<br/>Directory operations<br/>walkDir, copyDir, removeDir"]
        Appdirs["appdirs.nim<br/>Special directories<br/>getHomeDir, getTempDir, getConfigDir"]
        Symlinks["symlinks.nim<br/>Symlink operations<br/>createSymlink, expandSymlink"]
    end
    
    subgraph "Private Implementation Modules"
        OSPaths2["private/ospaths2.nim<br/>Path utilities<br/>joinPath, splitPath, normalizePath"]
        OSFiles["private/osfiles.nim<br/>File operations implementation"]
        OSDirs["private/osdirs.nim<br/>Directory operations implementation"]
        OSSymlinks["private/ossymlinks.nim<br/>Symlink implementation"]
        OSAppDirs["private/osappdirs.nim<br/>Special directories implementation"]
        OSSeps["private/osseps.nim<br/>OS constants<br/>DirSep, PathSep, FileSystemCaseSensitive"]
        PathNorm["pathnorm.nim<br/>Path normalization<br/>addNormalizePath, PathIter"]
    end
    
    subgraph "Platform-Specific APIs"
        WinLean["winlean.nim<br/>Windows API"]
        Posix["posix.nim<br/>POSIX API"]
    end
    
    OS --> OSFiles
    OS --> OSDirs
    OS --> OSSymlinks
    OS --> OSPaths2
    OS --> OSAppDirs
    
    Paths --> OSPaths2
    Paths --> PathNorm
    Paths --> OSSeps
    
    Files --> OSFiles
    Dirs --> OSDirs
    Symlinks --> OSSymlinks
    Appdirs --> OSAppDirs
    
    OSPaths2 --> OSSeps
    OSPaths2 --> PathNorm
    OSFiles --> WinLean
    OSFiles --> Posix
    OSDirs --> WinLean
    OSDirs --> Posix
    OSSymlinks --> WinLean
    OSSymlinks --> Posix
```

**Sources:** [lib/pure/os.nim:1-50](), [lib/std/paths.nim:1-30](), [lib/std/files.nim:1-15](), [lib/std/dirs.nim:1-10]()

### Module Responsibilities

| Module | Purpose | Key Types/Functions |
|--------|---------|-------------------|
| `os.nim` | Main entry point, re-exports functionality | `expandTilde`, `quoteShell`, `execShellCmd`, `getFileSize`, `findExe` |
| `paths.nim` | Path type and operations | `Path`, `/`, `splitPath`, `relativePath`, `getCurrentDir` |
| `files.nim` | File-level operations | `copyFile`, `moveFile`, `removeFile`, `getFilePermissions`, `setFilePermissions` |
| `dirs.nim` | Directory-level operations | `createDir`, `removeDir`, `walkDir`, `walkDirRec`, `copyDir`, `setCurrentDir` |
| `appdirs.nim` | Special system directories | `getHomeDir`, `getTempDir`, `getConfigDir`, `getCacheDir` |
| `symlinks.nim` | Symbolic link operations | `createSymlink`, `expandSymlink`, `symlinkExists` |
| `pathnorm.nim` | Path normalization | `normalizePath`, `addNormalizePath`, `PathIter` |
| `private/osseps.nim` | Platform constants | `DirSep`, `AltSep`, `PathSep`, `FileSystemCaseSensitive`, `ExeExts` |

**Sources:** [lib/pure/os.nim:32-48](), [lib/std/paths.nim:14-23](), [lib/std/files.nim:8-13](), [lib/std/dirs.nim:5-9](), [lib/std/appdirs.nim:5-7]()

## Path Handling

The standard library provides two path systems: a string-based API in `os.nim` and a type-safe `Path` distinct type in `paths.nim`.

### Path Type System

```mermaid
graph TB
    subgraph "Standard Library Path Type"
        Path["Path<br/>distinct string<br/>paths.nim"]
    end
    
    subgraph "Compiler Path Types (compiler/pathutils.nim)"
        AbsoluteFile["AbsoluteFile<br/>distinct string<br/>Absolute file path"]
        AbsoluteDir["AbsoluteDir<br/>distinct string<br/>Absolute directory path"]
        RelativeFile["RelativeFile<br/>distinct string<br/>Relative file path"]
        RelativeDir["RelativeDir<br/>distinct string<br/>Relative directory path"]
        AnyPath["AnyPath<br/>Union type<br/>AbsoluteFile|AbsoluteDir|RelativeFile|RelativeDir"]
    end
    
    Path -.->|"Used by"| StdLib["Standard library modules<br/>paths, files, dirs"]
    AbsoluteFile -.->|"Used by"| Compiler["Compiler internals<br/>Path safety enforcement"]
    AbsoluteDir -.->|"Used by"| Compiler
    RelativeFile -.->|"Used by"| Compiler
    RelativeDir -.->|"Used by"| Compiler
```

**Sources:** [lib/std/paths.nim:25-26](), [compiler/pathutils.nim:18-23]()

### Path Operations

**Path Joining and Splitting:**

The `/` operator joins paths, while `splitPath` and `splitFile` decompose them:

```nim
# From paths.nim
func `/`*(head, tail: Path): Path
func splitPath*(path: Path): tuple[head, tail: Path]
func splitFile*(path: Path): tuple[dir, name: Path, ext: string]
```

**Path Normalization:**

Path normalization removes redundant separators and resolves `.` and `..` components:

```nim
# From pathnorm.nim
proc normalizePath*(path: string; dirSep = DirSep): string
proc addNormalizePath*(x: string; result: var string; state: var int; dirSep = DirSep)
```

The normalization process uses a state machine implemented via `PathIter` to iterate over path components:

**Sources:** [lib/std/paths.nim:57-68](), [lib/std/paths.nim:70-80](), [lib/std/paths.nim:82-98](), [lib/pure/pathnorm.nim:112-123](), [lib/pure/pathnorm.nim:59-111]()

### Path Normalization Algorithm

```mermaid
graph LR
    Input["Input Path<br/>e.g., 'foo/../bar/./baz'"]
    Iter["PathIter<br/>State machine<br/>Tracks position and component count"]
    Process["Process Component"]
    
    Input --> Iter
    Iter -->|"next()"| Process
    
    Process -->|"isDot(.)"| Skip["Skip component"]
    Process -->|"isDotDot(..)"| Pop["Pop previous component<br/>if exists"]
    Process -->|"isSlash(/)"| AddSep["Add separator<br/>if absolute"]
    Process -->|"Normal"| Add["Add to result"]
    
    Skip --> Iter
    Pop --> Iter
    AddSep --> Iter
    Add --> Iter
    
    Iter -->|"hasNext"| Process
    Iter -->|"Complete"| Output["Normalized Path<br/>'bar/baz'"]
```

The state value encodes two pieces of information:
- Bit 0: Set if the path is absolute
- Higher bits: Count of path components (right-shifted by 1)

**Sources:** [lib/pure/pathnorm.nim:20-45](), [lib/pure/pathnorm.nim:47-54](), [lib/pure/pathnorm.nim:59-111]()

### Platform-Specific Constants

```mermaid
graph TB
    subgraph "Platform Detection"
        Defined["Conditional compilation<br/>defined(windows), defined(posix), etc."]
    end
    
    subgraph "Constants (private/osseps.nim)"
        DirSep["DirSep<br/>Windows: '\\\\'<br/>POSIX: '/'<br/>Classic Mac: ':'"]
        AltSep["AltSep<br/>Windows: '/'<br/>Others: same as DirSep"]
        PathSep["PathSep<br/>Windows: ';'<br/>POSIX: ':'"]
        CurDir["CurDir<br/>Usually '.'"]
        ParDir["ParDir<br/>Usually '..'"]
        ExeExt["ExeExt<br/>Windows: 'exe'<br/>POSIX: ''"]
        CaseSensitive["FileSystemCaseSensitive<br/>Windows/Mac: false<br/>Linux: true"]
    end
    
    Defined --> DirSep
    Defined --> AltSep
    Defined --> PathSep
    Defined --> CurDir
    Defined --> ParDir
    Defined --> ExeExt
    Defined --> CaseSensitive
```

**Sources:** [lib/std/private/osseps.nim:8-77]()

## File Operations

File operations are implemented in `lib/std/private/osfiles.nim` and exposed through `files.nim` and `os.nim`.

### Core File Operations

**File Manipulation:**

```mermaid
graph LR
    subgraph "File Operations"
        Copy["copyFile<br/>source, dest<br/>bufferSize, options"]
        CopyPerm["copyFileWithPermissions<br/>Preserves permissions"]
        Move["moveFile<br/>Rename or move file"]
        Remove["removeFile<br/>Delete file"]
        TryRemove["tryRemoveFile<br/>Returns bool on failure"]
    end
    
    subgraph "Platform Implementation"
        Windows["Windows<br/>CopyFileW, MoveFileExW, DeleteFileW"]
        Unix["Unix/POSIX<br/>copy buffer loop, rename, unlink"]
    end
    
    Copy --> Windows
    Copy --> Unix
    Move --> Windows
    Move --> Unix
    Remove --> Windows
    Remove --> Unix
```

Key implementation details:

- **copyFile**: On Windows, uses `CopyFileW`. On Unix, reads and writes in chunks of `bufferSize` (default 16384 bytes). On macOS, can use `copyfile` C API unless `-d:nimLegacyCopyFile` is defined.
- **moveFile**: On Windows, uses `MoveFileExW` with `MOVEFILE_REPLACE_EXISTING`. On Unix, uses `rename(2)`, falling back to copy-and-delete if cross-device.
- **removeFile**: On Windows, uses `DeleteFileW` (ignores read-only attribute). On Unix, uses `unlink(2)`.

**Sources:** [lib/std/files.nim:79-94](), [lib/std/files.nim:96-127](), [lib/std/files.nim:65-77]()

### File Copy Options

The `CopyFlag` enum controls symlink handling during copy operations:

| Flag | Behavior |
|------|----------|
| `cfSymlinkFollow` | Follow symlinks (copy target file) - default |
| `cfSymlinkIgnore` | Skip symlinks entirely |
| `cfSymlinkAsIs` | Copy symlink itself (non-Windows only) |

**Sources:** [lib/std/files.nim:96-127]()

### File Permissions

```mermaid
graph TB
    subgraph "FilePermission Enum"
        UserRead["fpUserRead"]
        UserWrite["fpUserWrite"]
        UserExec["fpUserExec"]
        GroupRead["fpGroupRead"]
        GroupWrite["fpGroupWrite"]
        GroupExec["fpGroupExec"]
        OthersRead["fpOthersRead"]
        OthersWrite["fpOthersWrite"]
        OthersExec["fpOthersExec"]
    end
    
    subgraph "Operations"
        Get["getFilePermissions<br/>Returns set[FilePermission]"]
        Set["setFilePermissions<br/>Sets permissions"]
        Incl["inclFilePermissions<br/>Add permissions"]
        Excl["exclFilePermissions<br/>Remove permissions"]
    end
    
    subgraph "Platform Implementation"
        Win["Windows<br/>Only readonly flag<br/>FILE_ATTRIBUTE_READONLY"]
        Posix["POSIX<br/>Full chmod support<br/>S_IRUSR, S_IWUSR, etc."]
    end
    
    Get --> Win
    Get --> Posix
    Set --> Win
    Set --> Posix
```

**Note:** On Windows, only the read-only flag is meaningfully mapped. All other permissions are available by default.

**Sources:** [lib/pure/os.nim:502-518](), [lib/std/files.nim:17-45]()

## Directory Operations

Directory operations are implemented in `lib/std/private/osdirs.nim` and exposed through `dirs.nim` and `os.nim`.

### Core Directory Operations

```mermaid
graph TB
    subgraph "Basic Operations"
        CreateDir["createDir<br/>Recursive creation<br/>Parent dirs created automatically"]
        RemoveDir["removeDir<br/>Recursive deletion<br/>Removes contents first"]
        MoveDir["moveDir<br/>Rename or move directory"]
        ExistsOrCreate["existsOrCreateDir<br/>Returns true if already exists"]
    end
    
    subgraph "Directory Walking"
        WalkDir["walkDir<br/>Non-recursive<br/>Returns (PathComponent, path)"]
        WalkDirRec["walkDirRec<br/>Recursive<br/>yieldFilter, followFilter"]
    end
    
    subgraph "Advanced Operations"
        CopyDir["copyDir<br/>Recursive copy<br/>skipSpecial option"]
        CopyDirPerm["copyDirWithPermissions<br/>Preserves permissions"]
    end
    
    CreateDir --> Platform["Platform-specific<br/>CreateDirectoryW (Windows)<br/>mkdir (POSIX)"]
    RemoveDir --> Platform
    WalkDir --> Platform
    WalkDirRec --> WalkDir
```

**Sources:** [lib/std/dirs.nim:17-30](), [lib/std/dirs.nim:44-57](), [lib/std/dirs.nim:59-72](), [lib/std/dirs.nim:74-90](), [lib/std/dirs.nim:92-128]()

### Directory Walking

The `walkDir` iterator yields `(PathComponent, Path)` tuples:

```nim
type PathComponent* = enum
  pcFile           ## A regular file
  pcLinkToFile     ## A symbolic link to a file
  pcDir            ## A directory
  pcLinkToDir      ## A symbolic link to a directory
```

**Walking options:**

- `relative`: Return paths relative to the base directory
- `checkDir`: Raise `OSError` if directory doesn't exist
- `skipSpecial`: On Unix, skip special files (FIFOs, device files, etc.)

**Sources:** [lib/std/dirs.nim:74-90]()

### Recursive Walking

`walkDirRec` provides recursive directory traversal with filtering:

```mermaid
graph TB
    Start["walkDirRec<br/>dir, yieldFilter, followFilter"]
    
    subgraph "Yield Control (yieldFilter)"
        YieldFile["pcFile<br/>Yield regular files"]
        YieldLink["pcLinkToFile<br/>Yield symlinks to files"]
        YieldDir["pcDir<br/>Yield directories"]
        YieldLinkDir["pcLinkToDir<br/>Yield symlinks to dirs"]
    end
    
    subgraph "Follow Control (followFilter)"
        FollowDir["pcDir<br/>Descend into directories"]
        FollowLinkDir["pcLinkToDir<br/>Follow symlink dirs"]
    end
    
    Start --> Check["Check PathComponent"]
    Check --> YieldFile
    Check --> YieldLink
    Check --> YieldDir
    Check --> YieldLinkDir
    
    Check -->|"In followFilter"| Recurse["Recurse into directory"]
    Recurse --> Start
```

**Default behavior:**
- `yieldFilter = {pcFile}`: Only yield regular files
- `followFilter = {pcDir}`: Follow real directories but not symlinks

**Sources:** [lib/std/dirs.nim:92-128]()

## Platform Abstraction Layer

The platform abstraction layer provides cross-platform file system operations by wrapping Windows and POSIX APIs.

### Platform API Mapping

```mermaid
graph TB
    subgraph "High-Level API"
        FileOp["File/Directory Operations"]
    end
    
    subgraph "Windows Path"
        WinCheck{"defined(windows)"}
        WinAPI["Windows APIs<br/>lib/windows/winlean.nim"]
        WinFuncs["CreateDirectoryW<br/>DeleteFileW<br/>CopyFileW<br/>MoveFileExW<br/>GetFileAttributesW<br/>FindFirstFileW<br/>GetFullPathNameW<br/>CreateHardLinkW"]
    end
    
    subgraph "POSIX Path"
        PosixCheck{"defined(posix)"}
        PosixAPI["POSIX APIs<br/>lib/posix/posix.nim"]
        PosixFuncs["mkdir<br/>unlink<br/>rename<br/>stat/lstat<br/>opendir/readdir<br/>realpath<br/>link<br/>symlink"]
    end
    
    FileOp --> WinCheck
    FileOp --> PosixCheck
    
    WinCheck -->|"Yes"| WinAPI
    WinAPI --> WinFuncs
    
    PosixCheck -->|"Yes"| PosixAPI
    PosixAPI --> PosixFuncs
```

**Sources:** [lib/pure/os.nim:79-82]()

### Cross-Platform File Metadata

The `FileInfo` object provides cross-platform file metadata:

```mermaid
graph TB
    subgraph "FileInfo Object"
        ID["id: (DeviceId, FileId)<br/>Unique file identifier"]
        Kind["kind: PathComponent<br/>File, Dir, Symlink"]
        Size["size: BiggestInt<br/>File size in bytes"]
        Perms["permissions: set[FilePermission]<br/>Access permissions"]
        Links["linkCount: BiggestInt<br/>Number of hard links"]
        Access["lastAccessTime: Time<br/>Last access timestamp"]
        Write["lastWriteTime: Time<br/>Last modification timestamp"]
        Create["creationTime: Time<br/>Creation timestamp"]
        Block["blockSize: int<br/>Preferred I/O block size"]
        Special["isSpecial: bool<br/>Is special file (FIFO, device, etc.)"]
    end
    
    subgraph "Platform Sources"
        WinInfo["Windows<br/>BY_HANDLE_FILE_INFORMATION<br/>GetFileInformationByHandle"]
        PosixInfo["POSIX<br/>struct stat<br/>stat/fstat/lstat"]
    end
    
    GetInfo["getFileInfo<br/>(path) or (handle) or (File)"]
    
    GetInfo --> WinInfo
    GetInfo --> PosixInfo
    
    WinInfo --> ID
    WinInfo --> Kind
    WinInfo --> Size
    WinInfo --> Perms
    PosixInfo --> ID
    PosixInfo --> Kind
    PosixInfo --> Size
    PosixInfo --> Perms
```

The `rawToFormalFileInfo` template converts platform-specific structures to `FileInfo`:

**Windows mapping:**
- File ID: Combine `nFileIndexLow` and `nFileIndexHigh`
- Device ID: `dwVolumeSerialNumber`
- Permissions: Check `FILE_ATTRIBUTE_READONLY` flag
- Kind: Check `FILE_ATTRIBUTE_DIRECTORY` and `FILE_ATTRIBUTE_REPARSE_POINT`
- Block size: Hardcoded to 8192

**POSIX mapping:**
- File ID: `st_ino` (inode number)
- Device ID: `st_dev`
- Permissions: Extract from `st_mode` using `S_IRUSR`, `S_IWUSR`, etc.
- Kind: Check `S_ISDIR`, `S_ISLNK`, `S_ISREG` macros
- Block size: `st_blksize`

**Sources:** [lib/pure/os.nim:742-766](), [lib/pure/os.nim:767-834](), [lib/pure/os.nim:835-860](), [lib/pure/os.nim:872-910]()

## Special Directories

The `appdirs` module provides access to platform-specific special directories.

### Special Directory Resolution

```mermaid
graph TB
    subgraph "Application Directories"
        Home["getHomeDir<br/>User home directory"]
        Config["getConfigDir<br/>User configuration"]
        Cache["getCacheDir<br/>User cache"]
        Data["getDataDir<br/>User data"]
        Temp["getTempDir<br/>Temporary files"]
    end
    
    subgraph "Windows Resolution"
        WinHome["USERPROFILE env"]
        WinConfig["APPDATA env"]
        WinCache["LOCALAPPDATA env"]
        WinData["APPDATA env"]
        WinTemp["GetTempPath API"]
    end
    
    subgraph "POSIX Resolution (XDG)"
        PosixHome["HOME env"]
        XDGConfig["XDG_CONFIG_HOME env<br/>Default: ~/.config"]
        XDGCache["XDG_CACHE_HOME env<br/>Default: ~/.cache"]
        XDGData["XDG_DATA_HOME env<br/>Default: ~/.local/share"]
        PosixTemp["TMPDIR/TEMP/TMP env<br/>Default: /tmp"]
    end
    
    subgraph "macOS Specifics"
        MacConfig["~/Library/Application Support"]
        MacCache["~/Library/Caches"]
        MacData["~/Library/Application Support"]
    end
    
    Home -->|"Windows"| WinHome
    Home -->|"POSIX"| PosixHome
    
    Config -->|"Windows"| WinConfig
    Config -->|"macOS"| MacConfig
    Config -->|"Linux/Unix"| XDGConfig
    
    Cache -->|"Windows"| WinCache
    Cache -->|"macOS"| MacCache
    Cache -->|"Linux/Unix"| XDGCache
    
    Data -->|"Windows"| WinData
    Data -->|"macOS"| MacData
    Data -->|"Linux/Unix"| XDGData
    
    Temp -->|"Windows"| WinTemp
    Temp -->|"POSIX"| PosixTemp
```

**Sources:** [lib/std/appdirs.nim:9-18](), [lib/std/appdirs.nim:37-51](), [lib/std/appdirs.nim:53-69](), [lib/std/appdirs.nim:78-94]()

### Path Expansion

The `expandTilde` function expands `~` to the home directory:

```nim
proc expandTilde*(path: Path): Path
```

**Behavior:**
- `~` → `getHomeDir()`
- `~/foo/bar` → `getHomeDir() / "foo/bar"`
- `~\foo` → `getHomeDir() / "foo"` (Windows also supports backslash)
- `/foo/bar` → `/foo/bar` (unchanged if not starting with `~`)

**Note:** Does not support `~username` expansion (Unix convention for other users' home directories).

**Sources:** [lib/pure/os.nim:111-138](), [lib/std/paths.nim:278-302]()

## File System Metadata Operations

### File Timestamps

Three timestamp operations are provided:

```mermaid
graph TB
    subgraph "Timestamp Operations"
        GetMod["getLastModificationTime<br/>File modification time"]
        GetAccess["getLastAccessTime<br/>File access time"]
        GetCreate["getCreationTime<br/>File creation time"]
        SetMod["setLastModificationTime<br/>Set modification time"]
    end
    
    subgraph "Windows Implementation"
        WinGet["FindFirstFileW<br/>Returns WIN32_FIND_DATA<br/>ftLastWriteTime, ftLastAccessTime, ftCreationTime"]
        WinSet["SetFileTime API<br/>Requires file handle"]
    end
    
    subgraph "POSIX Implementation"
        PosixGet["stat syscall<br/>Returns struct stat<br/>st_mtim, st_atim, st_ctim"]
        PosixSet["utimes syscall<br/>Sets access and modification times"]
    end
    
    GetMod --> WinGet
    GetMod --> PosixGet
    GetAccess --> WinGet
    GetAccess --> PosixGet
    GetCreate --> WinGet
    GetCreate --> PosixGet
    SetMod --> WinSet
    SetMod --> PosixSet
```

**Important notes:**
- On POSIX, `creationTime` actually returns `st_ctim` (inode change time), not true creation time
- `setLastModificationTime` only sets modification time; Windows can set all three, POSIX only mod+access
- Timestamps use nanosecond precision on systems that support it

**Sources:** [lib/pure/os.nim:282-298](), [lib/pure/os.nim:300-316](), [lib/pure/os.nim:318-338](), [lib/pure/os.nim:958-973]()

### File Size and Existence

```mermaid
graph LR
    subgraph "Existence Checks"
        FileExists["fileExists<br/>Checks for regular file"]
        DirExists["dirExists<br/>Checks for directory"]
        SymExists["symlinkExists<br/>Checks for symlink"]
    end
    
    subgraph "Size Operations"
        GetSize["getFileSize<br/>Returns file size in bytes"]
    end
    
    subgraph "Comparison"
        FileNewer["fileNewer<br/>Compare modification times"]
        SameContent["sameFileContent<br/>Binary content comparison"]
        SameFile["sameFile (via FileInfo)<br/>Compare device and inode"]
    end
    
    FileExists --> Platform["Platform APIs<br/>Windows: FindFirstFileW<br/>POSIX: stat"]
    DirExists --> Platform
    GetSize --> Platform
    FileNewer --> GetMod["getLastModificationTime"]
    SameContent --> Read["Read and compare buffers"]
    SameFile --> GetInfo["getFileInfo"]
```

**Sources:** [lib/pure/os.nim:457-471](), [lib/pure/os.nim:340-355](), [lib/pure/os.nim:912-944]()

## Symlinks and Hard Links

### Symlink Operations

```mermaid
graph TB
    subgraph "Symlink API"
        Create["createSymlink<br/>src, dest"]
        Exists["symlinkExists<br/>Check if symlink exists"]
        Expand["expandSymlink<br/>Read symlink target"]
    end
    
    subgraph "Windows Behavior"
        WinWarning["Requires admin rights or<br/>Developer Mode enabled<br/>CreateSymbolicLinkW"]
        WinExpand["No-op: returns path unchanged"]
    end
    
    subgraph "POSIX Behavior"
        PosixCreate["symlink syscall"]
        PosixExpand["readlink syscall<br/>May require multiple reads<br/>for long paths"]
    end
    
    Create -->|"Windows"| WinWarning
    Create -->|"POSIX"| PosixCreate
    Expand -->|"Windows"| WinExpand
    Expand -->|"POSIX"| PosixExpand
```

**Symlink handling in file operations:**

- `copyFile`: Controlled by `CopyFlag` enum
  - `cfSymlinkFollow` (default): Copy target file
  - `cfSymlinkIgnore`: Skip symlink
  - `cfSymlinkAsIs`: Copy symlink itself (non-Windows)
- `copyDir`: Symlinks are copied as-is on non-Windows, skipped on Windows
- `moveFile` / `moveDir`: Symlink itself is moved, not its target

**Sources:** [lib/std/symlinks.nim:14-24](), [lib/std/symlinks.nim:26-33](), [lib/pure/os.nim:224-276]()

### Hard Links

```nim
proc createHardlink*(src, dest: string)
```

Creates a hard link at `dest` pointing to `src`. Hard links are references to the same inode, so modifications affect all links.

**Platform implementation:**
- Windows: `CreateHardLinkW` API
- POSIX: `link` syscall

**Restrictions:**
- Some systems restrict hard link creation to root users
- Hard links cannot span file systems
- Cannot create hard links to directories (except root)

**Sources:** [lib/pure/os.nim:426-442]()

## Utility Functions

### Shell Quoting

Cross-platform shell argument quoting:

```mermaid
graph LR
    subgraph "Quoting Functions"
        QuoteShell["quoteShell<br/>Platform-specific quoting"]
        QuoteShellCmd["quoteShellCommand<br/>Quote array of args"]
    end
    
    subgraph "Platform Implementations"
        Windows["quoteShellWindows<br/>Quote spaces/tabs<br/>Escape backslashes before quotes"]
        Posix["quoteShellPosix<br/>Single quotes<br/>Escape embedded quotes as '\"'\"'"]
    end
    
    QuoteShell -->|"Windows"| Windows
    QuoteShell -->|"POSIX"| Posix
    QuoteShellCmd --> QuoteShell
```

**Windows quoting rules:**
- Add quotes if string contains spaces or tabs
- Backslashes before quotes must be doubled
- Based on Python's `subprocess.list2cmdline`

**POSIX quoting rules:**
- Characters `%+-./0-9:=@A-Z_a-z` need no quoting
- Everything else wrapped in single quotes
- Single quotes in string become `'\"'\"'`

**Sources:** [lib/pure/os.nim:140-182](), [lib/pure/os.nim:184-208]()

### Executable Finding

```nim
proc findExe*(exe: string, followSymlinks: bool = true;
              extensions: openArray[string] = ExeExts): string
```

Searches for an executable:

1. Check current directory (on Windows always, on POSIX only if `exe` contains `/`)
2. Search each directory in `PATH` environment variable
3. Try each extension in `extensions` (default: `["exe", "cmd", "bat"]` on Windows, `[""]` on POSIX)
4. If `followSymlinks`, resolve symlink chain to actual file (POSIX only)

Returns empty string if not found.

**Sources:** [lib/pure/os.nim:224-276]()

### Process and System Information

```nim
proc getCurrentProcessId*(): int
proc isAdmin*: bool
proc getAppFilename*(): string
proc getAppDir*(): string
proc sleep*(milsecs: int)
```

- `getCurrentProcessId`: Returns current process ID (`GetCurrentProcessId` on Windows, `getpid` on POSIX)
- `isAdmin`: Checks if process has admin/root privileges
  - Windows: Checks `Administrators` group membership
  - POSIX: Checks if `geteuid() == 0`
- `getAppFilename`: Returns full path to current executable (platform-specific implementation)
- `getAppDir`: Returns directory containing current executable
- `sleep`: Sleeps for specified milliseconds (`Sleep` on Windows, `nanosleep` on POSIX)

**Sources:** [lib/pure/os.nim:946-956](), [lib/pure/os.nim:358-387](), [lib/pure/os.nim:651-715](), [lib/pure/os.nim:710-715](), [lib/pure/os.nim:444-455]()

### Validation

```nim
func isValidFilename*(filename: string, maxLen = 259.Positive): bool
```

Validates filename for cross-platform use:
- Checks against `invalidFilenameChars`: `{'/', '\\', ':', '*', '?', '"', '<', '>', '|', '^', '\0'}`
- Checks against `invalidFilenames`: Windows reserved names like `CON`, `PRN`, `AUX`, `NUL`, `COM0-9`, `LPT0-9`
- Checks length against `maxLen` (default 259, which is 260 minus null terminator)

Returns `true` if filename is safe for use across Windows, Linux, and macOS.

**Sources:** [lib/pure/os.nim:64-75](), [lib/pure/os.nim:1003-1022]()

### File Comparison

```nim
proc sameFileContent*(path1, path2: string): bool
```

Compares two files for identical binary content:
1. Opens both files
2. Uses `getFileInfo` to get optimal `blockSize` for I/O
3. Reads and compares buffers of `blockSize` bytes
4. Returns `true` only if all content matches exactly

**Sources:** [lib/pure/os.nim:912-944]()

---

# Page: Asynchronous I/O

# Asynchronous I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/impure/rdstdin.nim](lib/impure/rdstdin.nim)
- [lib/posix/posix.nim](lib/posix/posix.nim)
- [lib/pure/asyncdispatch.nim](lib/pure/asyncdispatch.nim)
- [lib/pure/asyncfile.nim](lib/pure/asyncfile.nim)
- [lib/pure/asynchttpserver.nim](lib/pure/asynchttpserver.nim)
- [lib/pure/asyncnet.nim](lib/pure/asyncnet.nim)
- [lib/pure/base64.nim](lib/pure/base64.nim)
- [lib/pure/browsers.nim](lib/pure/browsers.nim)
- [lib/pure/dynlib.nim](lib/pure/dynlib.nim)
- [lib/pure/httpclient.nim](lib/pure/httpclient.nim)
- [lib/pure/httpcore.nim](lib/pure/httpcore.nim)
- [lib/pure/nativesockets.nim](lib/pure/nativesockets.nim)
- [lib/pure/net.nim](lib/pure/net.nim)
- [lib/pure/osproc.nim](lib/pure/osproc.nim)
- [lib/pure/terminal.nim](lib/pure/terminal.nim)
- [lib/windows/winlean.nim](lib/windows/winlean.nim)
- [lib/wrappers/openssl.nim](lib/wrappers/openssl.nim)
- [tests/async/hello.txt](tests/async/hello.txt)
- [tests/async/tasyncfile.nim](tests/async/tasyncfile.nim)
- [tests/stdlib/tbase64.nim](tests/stdlib/tbase64.nim)
- [tests/stdlib/thttpclient.nim](tests/stdlib/thttpclient.nim)
- [tests/stdlib/tnetconnect.nim](tests/stdlib/tnetconnect.nim)

</details>



This page documents Nim's asynchronous I/O framework, which enables non-blocking I/O operations within a single thread. The framework is centered around the `asyncdispatch` module, which implements an event loop (the dispatcher), the `Future[T]` type for representing pending operations, and the `async`/`await` transformation for writing asynchronous code in a synchronous style. Higher-level modules like `asyncnet` and `asynchttpserver` build on this foundation to provide asynchronous networking and HTTP server capabilities.

## Architecture Overview

Nim's asynchronous programming model consists of multiple layers:

```mermaid
flowchart TD
    subgraph "Application Code"
        AsyncAwait["async/await syntax"]
    end
    
    subgraph "Core Async Library"
        AsyncDispatch["asyncdispatch module"]
        Futures["Future[T] type"]
        EventLoop["Dispatcher (Event Loop)"]
    end
    
    subgraph "Platform-Specific Implementation"
        WinImpl["Windows: IOCP"]
        LinuxImpl["Linux: epoll"]
        OtherImpl["Other: select"]
    end
    
    subgraph "High-Level APIs"
        AsyncNet["asyncnet"]
        AsyncFile["asyncfile"]
        AsyncHttpClient["AsyncHttpClient"]
        AsyncHttpServer["AsyncHttpServer"]
    end
    
    AsyncAwait --> AsyncDispatch
    AsyncDispatch --> Futures
    AsyncDispatch --> EventLoop
    EventLoop --> WinImpl
    EventLoop --> LinuxImpl
    EventLoop --> OtherImpl
    AsyncNet --> AsyncDispatch
    AsyncFile --> AsyncDispatch
    AsyncHttpClient --> AsyncNet
    AsyncHttpServer --> AsyncNet
```

Sources: [lib/pure/asyncdispatch.nim:1-228](), [lib/pure/asyncnet.nim:1-49]()

## Core Components

### Futures

A `Future[T]` is a type that holds a value which is not yet available but will be in the future. It represents the eventual result of an asynchronous operation.

```mermaid
stateDiagram-v2
    [*] --> "Pending"
    "Pending" --> "Completed": Value available
    "Pending" --> "Failed": Exception raised
    "Completed" --> [*]
    "Failed" --> [*]
    
    note right of "Pending"
        Future awaiting result
    end
    note right of "Completed"
        Future.read() returns value
    end
    note right of "Failed"
        Future.failed == true
        readError() gives exception
    end
```

Futures can be:
- **Pending**: The operation is still in progress
- **Completed**: The operation completed successfully and holds a value
- **Failed**: The operation failed with an exception

Sources: [lib/pure/asyncdispatch.nim:21-42](), [lib/pure/asyncdispatch.nim:128-146]()

### The Dispatcher (Event Loop)

The dispatcher acts as an event loop that polls for events and processes callbacks when operations complete. It's implemented differently based on the platform:

- **Windows**: Uses IO Completion Ports (IOCP) via `getQueuedCompletionStatus`
- **Linux**: Uses epoll
- **Other platforms**: Uses select

Event Loop Components and Flow:

```mermaid
flowchart TD
    subgraph "PDispatcherBase"
        timers["timers: HeapQueue[tuple]"]
        callbacks["callbacks: Deque[proc]"]
        handles["handles: HashSet[AsyncFD] (Windows)"]
    end
    
    subgraph "Event Loop Cycle"
        runOnce["runOnce(timeout)"]
        processTimers["processTimers()"]
        processPendingCallbacks["processPendingCallbacks()"]
        adjustTimeout["adjustTimeout()"]
        platformPoll["Platform poll:<br/>getQueuedCompletionStatus (Windows)<br/>epoll_wait (Linux)<br/>select (Other)"]
    end
    
    runOnce --> processTimers
    processTimers --> adjustTimeout
    adjustTimeout --> platformPoll
    platformPoll --> processTimers
    platformPoll --> processPendingCallbacks
    processPendingCallbacks --> runOnce
    
    register["register(AsyncFD)"] --> handles
    platformPoll --> complete["CompletionData.cb()"]
    complete --> futureComplete["future.complete()"]
```

Key Functions:
- `getGlobalDispatcher()`: Returns the thread-local dispatcher instance ([lib/pure/asyncdispatch.nim:362-365]())
- `register(AsyncFD)`: Registers a file descriptor with the dispatcher ([lib/pure/asyncdispatch.nim:372-379]() on Windows)
- `poll(timeout)`: Runs one iteration of the event loop ([lib/pure/asyncdispatch.nim:395-456]() on Windows)
- `runForever()`: Runs the event loop indefinitely
- `waitFor(future)`: Blocks the current thread until a future completes

The event loop processes timers in order of expiration, handles pending callbacks, and waits for I/O completions with a timeout adjusted based on the next timer.

Sources: [lib/pure/asyncdispatch.nim:244-283](), [lib/pure/asyncdispatch.nim:346-456]()

### Async and Await

The `{.async.}` pragma marks a procedure as asynchronous, allowing it to use `await` to suspend execution until a Future completes without blocking the thread.

```mermaid
sequenceDiagram
    participant Caller
    participant AsyncProc as "Async Procedure"
    participant Future
    participant Dispatcher
    participant IO as "I/O Operation"
    
    Caller->>AsyncProc: Call async proc
    AsyncProc->>Future: Create and return future
    AsyncProc->>IO: Begin I/O operation
    AsyncProc-->>Caller: Return future (still pending)
    Note over Caller,IO: Caller can continue execution
    IO-->>Dispatcher: Register for completion
    
    loop Event loop
        Dispatcher->>Dispatcher: Poll for events
    end
    
    IO->>Dispatcher: Operation complete
    Dispatcher->>Future: Complete future
    Note over Future: Waiting code resumes
    AsyncProc->>Caller: Future now holds result
```

Sources: [lib/pure/asyncdispatch.nim:67-146]()

## Working with Async Code

### Creating Async Procedures

To create an asynchronous procedure, mark it with the `{.async.}` pragma. The procedure must return a `Future[T]` or `Future[void]`:

```nim
proc fetchData(url: string): Future[string] {.async.} =
  let client = newAsyncHttpClient()
  try:
    result = await client.getContent(url)
  finally:
    client.close()
```

The `async` pragma transforms the procedure into a state machine that can be paused and resumed when `await` is encountered.

Sources: [lib/pure/asyncdispatch.nim:74-87]()

### Handling Futures

There are three primary ways to interact with Futures:

| Operation | Context | Behavior | Use Case |
|-----------|---------|----------|----------|
| `asyncCheck(future)` | Any | Doesn't wait, raises exception if future fails | Fire-and-forget operations |
| `waitFor(future)` | Non-async | Blocks thread until future completes | Running async code from sync context |
| `await future` | Async only | Suspends current proc until future completes | Inside async procedures |

Sources: [lib/pure/asyncdispatch.nim:145-165]()

### Error Handling

Error handling in async code uses standard try/except blocks:

```nim
proc safeRequest(url: string): Future[string] {.async.} =
  try:
    let client = newAsyncHttpClient()
    try:
      return await client.getContent(url)
    finally:
      client.close()
  except:
    return "Error: " & getCurrentExceptionMsg()
```

You can also use `yield` instead of `await` to get a future without error propagation, and then check `future.failed`:

```nim
var future = sock.recv(100)
yield future
if future.failed:
  # Handle exception
```

Sources: [lib/pure/asyncdispatch.nim:105-127]()

### Important Rules

1. Never discard futures directly. Use `asyncCheck` if you don't care about the result.
2. Never use `waitFor` inside an async procedure. Use `await` instead.
3. Don't modify `var` parameters in async procedures. Use references instead.
4. The effect system (`raises: []`) doesn't work with async procedures.

Sources: [lib/pure/asyncdispatch.nim:133-139](), [lib/pure/asyncdispatch.nim:195-199]()

## High-Level Async APIs

### AsyncSocket (asyncnet)

The `asyncnet` module provides `AsyncSocket`, which wraps a socket file descriptor for non-blocking socket operations. It builds on `asyncdispatch` and integrates with the event loop.

AsyncSocket Structure and Key Operations:

```mermaid
classDiagram
    class AsyncSocketDesc {
        +fd: SocketHandle
        +closed: bool
        +isBuffered: bool
        +buffer: array[0..BufferSize, char]
        +currPos: int
        +bufLen: int
        +isSsl: bool
        +sslHandle: SslPtr
        +sslContext: SslContext
        +domain: Domain
        +sockType: SockType
        +protocol: Protocol
    }
    
    class AsyncSocket {
        +newAsyncSocket()
        +dial() Future[AsyncSocket]
        +connect() Future[void]
        +recv() Future[string]
        +recvInto() Future[int]
        +send() Future[void]
        +acceptAddr() Future[tuple]
        +accept() Future[AsyncSocket]
        +recvLine() Future[string]
        +recvLineInto() Future[bool]
        +close()
        +getSockOpt()
        +setSockOpt()
    }
    
    AsyncSocket o-- AsyncSocketDesc
```

Key Procedures:
- `newAsyncSocket()`: Creates a new async socket and registers it with the dispatcher
- `dial(address, port)`: Convenience function that connects to an address/port
- `connect(socket, address, port)`: Initiates a connection
- `recv(socket, size)`: Reads up to `size` bytes asynchronously
- `send(socket, data)`: Sends data asynchronously
- `accept(socket)`: Accepts an incoming connection

The `asyncnet` module supports SSL/TLS through integration with OpenSSL when compiled with `-d:ssl`.

Sources: [lib/pure/asyncnet.nim:115-179](), [lib/pure/asyncnet.nim:298-522]()

### AsyncFile

`AsyncFile` enables asynchronous file I/O:

```mermaid
classDiagram
    class AsyncFile {
        +fd: AsyncFD
        +offset: int64
        +getFileSize()
        +readBuffer()
        +readAll()
        +readLine()
        +write()
        +setFilePos()
        +close()
    }
```

Basic usage example:

```nim
proc example() {.async.} =
  var file = openAsync("example.txt", fmReadWrite)
  await file.write("Hello World")
  file.setFilePos(0)
  let content = await file.readAll()
  echo content  # Outputs: Hello World
  file.close()
```

Sources: [lib/pure/asyncfile.nim:41-44](), [lib/pure/asyncfile.nim:95-127](), [tests/async/tasyncfile.nim:10-60]()

### AsyncHttpClient

`AsyncHttpClient` provides non-blocking HTTP client functionality:

```mermaid
flowchart TD
    subgraph "AsyncHttpClient"
        request["request()"]
        get["get()"]
        post["post()"]
        getContent["getContent()"]
        downloadFile["downloadFile()"]
    end
    
    request --> AsyncSocket["AsyncSocket"]
    get --> request
    post --> request
    getContent --> request
    downloadFile --> AsyncFile["AsyncFile"]
```

Example usage:

```nim
proc fetchPage() {.async.} =
  var client = newAsyncHttpClient()
  try:
    let content = await client.getContent("http://example.com")
    echo content
  finally:
    client.close()
```

Sources: [lib/pure/httpclient.nim:662-704](), [tests/stdlib/thttpclient.nim:47-103]()

### AsyncHttpServer

`AsyncHttpServer` implements a non-blocking HTTP server:

```mermaid
flowchart TD
    subgraph "AsyncHttpServer"
        listen["listen()"]
        acceptRequest["acceptRequest()"]
        shouldAcceptRequest["shouldAcceptRequest()"]
    end
    
    subgraph "Request"
        respond["respond()"]
        respondError["respondError()"]
        sendHeaders["sendHeaders()"]
    end
    
    listen --> AsyncSocket["AsyncSocket"]
    acceptRequest --> processClient["processClient()"]
    processClient --> processRequest["processRequest()"]
    processRequest --> respond
```

Example usage:

```nim
proc main() {.async.} =
  var server = newAsyncHttpServer()
  proc cb(req: Request) {.async.} =
    let headers = {"Content-type": "text/plain; charset=utf-8"}
    await req.respond(Http200, "Hello, World!", headers.newHttpHeaders())
  
  server.listen(Port(8080))
  while true:
    if server.shouldAcceptRequest():
      await server.acceptRequest(cb)
    else:
      await sleepAsync(500)

waitFor main()
```

The `Request` object contains:
- `client: AsyncSocket` - The connected client socket
- `reqMethod: HttpMethod` - The HTTP method (GET, POST, etc.)
- `headers: HttpHeaders` - Request headers
- `url: Uri` - The requested URL
- `body: string` - Request body

The `respond()` procedure sends an HTTP response back to the client without closing the connection.

Sources: [lib/pure/asynchttpserver.nim:17-40](), [lib/pure/asynchttpserver.nim:61-75](), [lib/pure/asynchttpserver.nim:105-137](), [lib/pure/asynchttpserver.nim:173-338]()

## Multiple Async Backend Support

Nim supports multiple async backends besides the standard `asyncdispatch` module:

| Backend | Description |
|---------|-------------|
| `asyncdispatch` | Default, part of standard library |
| `chronos` | Alternative implementation (https://github.com/status-im/nim-chronos/) |
| `none` | Disable async support completely |

Libraries can support multiple backends by either:
1. Creating separate modules for each backend, or
2. Using a global compile flag `-d:asyncBackend=<backend_name>`

Sources: [lib/pure/asyncdispatch.nim:205-227]()

## Debugging Async Code

To debug stalled futures, compile with `-d:futureLogging` and use `getFuturesInProgress()` to get a list of pending futures with stack traces to their creation point.

Sources: [lib/pure/asyncdispatch.nim:174-191]()

---

# Page: Core Utilities

# Core Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/vmhooks.nim](compiler/vmhooks.nim)
- [compiler/vmops.nim](compiler/vmops.nim)
- [lib/js/jscore.nim](lib/js/jscore.nim)
- [lib/pure/fenv.nim](lib/pure/fenv.nim)
- [lib/pure/hashes.nim](lib/pure/hashes.nim)
- [lib/pure/json.nim](lib/pure/json.nim)
- [lib/pure/math.nim](lib/pure/math.nim)
- [lib/pure/md5.nim](lib/pure/md5.nim)
- [lib/pure/parsejson.nim](lib/pure/parsejson.nim)
- [lib/pure/random.nim](lib/pure/random.nim)
- [lib/pure/streamwrapper.nim](lib/pure/streamwrapper.nim)
- [lib/std/private/jsutils.nim](lib/std/private/jsutils.nim)
- [tests/int/tints.nim](tests/int/tints.nim)
- [tests/js/ttypedarray.nim](tests/js/ttypedarray.nim)
- [tests/lexer/tunary_minus.nim](tests/lexer/tunary_minus.nim)
- [tests/stdlib/tfenv.nim](tests/stdlib/tfenv.nim)
- [tests/stdlib/thashes.nim](tests/stdlib/thashes.nim)
- [tests/stdlib/tjson.nim](tests/stdlib/tjson.nim)
- [tests/stdlib/tjsonmacro.nim](tests/stdlib/tjsonmacro.nim)
- [tests/stdlib/tjsonmacro_reject.nim](tests/stdlib/tjsonmacro_reject.nim)
- [tests/stdlib/tmath.nim](tests/stdlib/tmath.nim)
- [tests/stdlib/tosproc.nim](tests/stdlib/tosproc.nim)
- [tests/stdlib/trandom.nim](tests/stdlib/trandom.nim)
- [tests/stdlib/tstrutils.nim](tests/stdlib/tstrutils.nim)
- [tests/system/tdollars.nim](tests/system/tdollars.nim)
- [tests/vm/tcastint.nim](tests/vm/tcastint.nim)

</details>



This document describes Nim's core utility modules, which provide essential data structures and algorithms for common programming tasks. These modules include JSON parsing/generation, mathematical functions, hashing, random number generation, and their integration with the VM for compile-time execution.

## Overview

Core Utilities Architecture

```mermaid
graph TB
    subgraph "Standard Library Core Utilities"
        JSON["lib/pure/json.nim<br/>JSON Processing"]
        Math["lib/pure/math.nim<br/>Math Functions"]
        Hashes["lib/pure/hashes.nim<br/>Hash Functions"]
        Random["lib/pure/random.nim<br/>RNG"]
    end
    
    subgraph "VM Integration"
        VMOps["compiler/vmops.nim<br/>VM Operations"]
        VMConv["compiler/vmconv.nim<br/>Value Conversion"]
    end
    
    subgraph "Compile-Time Execution"
        StaticEval["Static Evaluation"]
        MacroExec["Macro Execution"]
    end
    
    JSON --> VMOps
    Math --> VMOps
    Hashes --> VMOps
    Random --> VMOps
    
    VMOps --> VMConv
    VMOps --> StaticEval
    VMOps --> MacroExec
```

Sources: [lib/pure/json.nim:1-169](), [lib/pure/math.nim:1-60](), [lib/pure/hashes.nim:1-99](), [lib/pure/random.nim:1-80](), [compiler/vmops.nim:1-428]().

The core utilities are designed to work both at runtime and compile-time through VM integration. The `vmops.nim` module registers callbacks that allow these utilities to be used in compile-time contexts such as macros and `static` blocks.

### JsonNode Structure

```mermaid
classDiagram
    class JsonNodeKind {
        JNull
        JBool
        JInt
        JFloat
        JString
        JObject
        JArray
    }
    
    class JsonNode {
        kind: JsonNodeKind
        isUnquoted: bool
        str: string (if JString)
        num: BiggestInt (if JInt)
        fnum: float (if JFloat)
        bval: bool (if JBool)
        fields: OrderedTable[string, JsonNode] (if JObject)
        elems: seq[JsonNode] (if JArray)
    }
    
    JsonNode --> JsonNodeKind
```

Sources: [lib/pure/json.nim:185-213]().

## Parsing JSON

The `json` module provides several functions for parsing JSON from different sources:

| Function | Description |
|----------|-------------|
| `parseJson(buffer: string)` | Parses JSON from a string |
| `parseJson(s: Stream, filename: string)` | Parses JSON from a stream |
| `parseFile(filename: string)` | Parses JSON from a file |

Example usage:

```nim
import std/json

let jsonNode = parseJson("""{"name": "John", "age": 30}""")
```

Sources: [lib/pure/json.nim:952-1058]().

## Accessing JSON Data

After parsing JSON into a `JsonNode`, you can access its data using indexing operators and specialized accessors:

| Access Method | Description |
|---------------|-------------|
| `node[key]` | Gets the value associated with `key` in a JSON object |
| `node[index]` | Gets the value at `index` in a JSON array |
| `node{key1, key2, ...}` | Traverses a nested structure safely (returns nil if path doesn't exist) |
| `getStr()`, `getInt()`, `getFloat()`, `getBool()` | Extract values with appropriate types |

Example:

```nim
import std/json

let jsonNode = parseJson("""{"person": {"name": "John", "hobbies": ["reading", "coding"]}}""")

# Safe access with {}
echo jsonNode{"person", "name"}.getStr()  # "John"

# Direct access with [] (raises exception if key doesn't exist)
echo jsonNode["person"]["hobbies"][0].getStr()  # "reading"
```

Sources: [lib/pure/json.nim:518-620](), [lib/pure/json.nim:251-303]().

## Creating JSON

Nim provides two main ways to create JSON:

1. The `%` operator converts Nim values to JsonNode
2. The `%*` macro provides a more convenient syntax for complex structures

```nim
import std/json

# Using % operator (verbose)
let person1 = %{"name": %"John", "age": %30}

# Using %* macro (convenient)
let person2 = %* {"name": "John", "age": 30, "hobbies": ["reading", "coding"]}
```

The `%*` macro is preferred for complex structures as it automatically applies the `%` operator to nested values.

Sources: [lib/pure/json.nim:315-446]().

## Serializing JSON

To convert `JsonNode` back to a string:

| Function | Description |
|----------|-------------|
| `$node` | Converts to a compact JSON string |
| `pretty(node, indent = 2)` | Converts to a pretty-printed JSON string with indentation |

Example:

```nim
import std/json

let jsonNode = %* {"name": "John", "age": 30}

echo $jsonNode  # Compact: {"name":"John","age":30}
echo pretty(jsonNode)  # Pretty-printed with indentation
```

Sources: [lib/pure/json.nim:708-825]().

## Converting Between JSON and Nim Types

JSON can be converted to Nim types using the `to` macro:

```nim
import std/json

type
  Person = object
    name: string
    age: int

let jsonNode = parseJson("""{"name": "John", "age": 30}""")
let person = jsonNode.to(Person)

echo person.name  # "John"
echo person.age   # 30
```

This provides a convenient way to deserialize JSON directly into Nim objects.

Sources: [lib/pure/json.nim:1060-1173]().

## Working with Optional Fields

The module provides ways to handle optional JSON fields:

| Method | Description |
|--------|-------------|
| `node{"key"}` | Returns nil if key doesn't exist (unlike `node["key"]` which raises an exception) |
| `getStr/getInt/etc. with default` | Extract values with a default if nil or wrong type |

Example:

```nim
import std/json

let jsonNode = parseJson("""{"name": "John"}""")

# Safe access with default values
echo jsonNode{"age"}.getInt(25)  # 25 (key doesn't exist, use default)
echo jsonNode{"name"}.getStr()   # "John"
```

Sources: [lib/pure/json.nim:582-620](), [lib/pure/json.nim:251-303]().

## Modifying JSON

JSON structures can be modified after creation:

```nim
import std/json

var jsonNode = %* {"name": "John", "hobbies": ["reading"]}

# Add/modify fields in objects
jsonNode["age"] = %30
jsonNode["name"] = %"John Smith"

# Add elements to arrays
jsonNode["hobbies"].add(%"coding")

echo $jsonNode  # {"name":"John Smith","age":30,"hobbies":["reading","coding"]}
```

Sources: [lib/pure/json.nim:394-414](), [lib/pure/json.nim:305-313]().

## Error Handling

JSON parsing and manipulation can encounter errors:

| Exception | Raised When |
|-----------|-------------|
| `JsonParsingError` | Invalid JSON syntax during parsing |
| `KeyError` | Accessing a non-existent key with `node["key"]` |
| `JsonKindError` | Type mismatch when using extraction functions |

Example:

```nim
import std/json

try:
  let jsonNode = parseJson("""{"name": "John", "age": invalid}""")
except JsonParsingError:
  echo "Invalid JSON syntax"

let jsonNode = parseJson("""{"name": "John"}""")

try:
  # Will raise KeyError as "age" doesn't exist
  echo jsonNode["age"].getInt()
except KeyError:
  echo "Key 'age' not found"
```

Sources: [lib/pure/json.nim:1060-1072](), [lib/pure/parsejson.nim:180-205]().

## Performance Considerations

For efficient serialization without human-readable formatting:

```nim
import std/json

let jsonNode = %* {"name": "John", "age": 30}

var result = newStringOfCap(64)
toUgly(result, jsonNode)  # Much faster than $jsonNode
```

Sources: [lib/pure/json.nim:708-747]().

## JSON Processing Workflow

```mermaid
flowchart LR
    subgraph "Input"
        A["JSON String"]
        B["File"]
        C["Stream"]
    end
    
    subgraph "Parsing"
        D["parseJson()"]
        E["parseFile()"]
    end
    
    subgraph "Manipulation"
        F["Access ([] and {})"]
        G["Modify ([]= and add())"]
        H["getStr/getInt/etc."]
    end
    
    subgraph "Output"
        I["$ (compact)"]
        J["pretty() (formatted)"]
    end
    
    A --> D
    B --> E
    C --> D
    D --> F & G & H
    E --> F & G & H
    F & G & H --> I & J
```

Sources: [lib/pure/json.nim:27-159]().

## Summary

The `json` module provides a complete set of tools for working with JSON in Nim:

- Parsing JSON from strings, streams, or files
- Creating JSON from Nim values
- Accessing and modifying JSON data
- Converting between JSON and Nim types
- Serializing JSON back to strings

The design combines ease of use with performance and flexibility, making it suitable for a wide range of applications.

---

# Page: Build System and Tools

# Build System and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/docgen.nim](compiler/docgen.nim)
- [compiler/prefixmatches.nim](compiler/prefixmatches.nim)
- [config/nimdoc.tex.cfg](config/nimdoc.tex.cfg)
- [doc/keywords.txt](doc/keywords.txt)
- [doc/nimdoc.css](doc/nimdoc.css)
- [koch.nim](koch.nim)
- [lib/js/jsre.nim](lib/js/jsre.nim)
- [lib/packages/docutils/highlite.nim](lib/packages/docutils/highlite.nim)
- [lib/packages/docutils/rst.nim](lib/packages/docutils/rst.nim)
- [lib/packages/docutils/rstast.nim](lib/packages/docutils/rstast.nim)
- [lib/packages/docutils/rstgen.nim](lib/packages/docutils/rstgen.nim)
- [lib/std/jsfetch.nim](lib/std/jsfetch.nim)
- [lib/std/jsformdata.nim](lib/std/jsformdata.nim)
- [lib/std/jsheaders.nim](lib/std/jsheaders.nim)
- [lib/std/sha1.nim](lib/std/sha1.nim)
- [nimdoc/testproject/expected/nimdoc.out.css](nimdoc/testproject/expected/nimdoc.out.css)
- [tests/compiler/tint128.nim](tests/compiler/tint128.nim)
- [tests/compiler/tnimblecmd.nim](tests/compiler/tnimblecmd.nim)
- [tests/compiler/tpathutils.nim](tests/compiler/tpathutils.nim)
- [tests/stdlib/thighlite.nim](tests/stdlib/thighlite.nim)
- [tests/stdlib/trst.nim](tests/stdlib/trst.nim)
- [tests/stdlib/trstgen.nim](tests/stdlib/trstgen.nim)
- [tools/dochack/dochack.nim](tools/dochack/dochack.nim)
- [tools/dochack/fuzzysearch.nim](tools/dochack/fuzzysearch.nim)
- [tools/kochdocs.nim](tools/kochdocs.nim)

</details>



This page documents Nim's build system and development infrastructure. The build system centers on Koch, a maintenance program that orchestrates compiler bootstrapping, tool building, documentation generation, and testing. This infrastructure enables both Nim's own development and provides tools for application developers.

## Koch Build System

Koch (`koch.nim`) is the central orchestration tool for Nim's build system. It provides a command-based interface for bootstrapping the compiler, building tools, generating documentation, running tests, and creating distribution packages.

### Core Commands

| Command | Description |
|---------|-------------|
| `boot [options]` | Bootstraps the compiler with given command line options |
| `distrohelper [bindir]` | Helper for distribution packagers |
| `tools` | Builds Nim-related tools (Nimble, Atlas, etc.) |
| `toolsNoExternal` | Builds internal tools only (no network required) |
| `nimble` | Builds the Nimble package manager |
| `atlas` | Builds the Atlas dependency resolver |
| `checksums` | Installs the checksums dependency |
| `docs [options]` | Generates the full documentation |
| `csource -d:danger` | Builds the C sources for installation |
| `zip` / `xz` / `nsis` | Builds installation packages |
| `tests [options]` | Runs the test suite |
| `runCI` | Runs continuous integration workflow |

Sources: [koch.nim:56-111]()

### Compiler Bootstrap Process

The `boot` command performs a multi-stage bootstrap to build the compiler from source. The process is designed to verify reproducibility and correctness:

**Bootstrap Stages:**

```mermaid
graph LR
    Start["findStartNim"]
    Nim0["Initial Nim Compiler"]
    Nim1["nim1.exe"]
    Nim2["nim2.exe"]
    Nim3["nim3.exe"]
    Verify["Verify nim2 == nim3"]
    Final["bin/nim"]
    
    Start -->|"Find existing nim or build from C sources"| Nim0
    Nim0 -->|"Stage 1"| Nim1
    Nim1 -->|"Stage 2"| Nim2
    Nim2 -->|"Stage 3"| Nim3
    Nim3 --> Verify
    Verify -->|"Success"| Final
```

**Stage 1:** The initial compiler (found via `findStartNim`) builds `nim1.exe` from `compiler/nim.nim`. This uses `--skipUserCfg --skipParentCfg -d:nimKochBootstrap` to prevent configuration issues.

**Stage 2:** `nim1.exe` builds `nim2.exe` with the same source. This produces a fully functional compiler.

**Stage 3:** `nim2.exe` builds `nim3.exe`. If `nim2.exe` and `nim3.exe` are identical (byte-for-byte), the bootstrap is successful, proving the compiler can rebuild itself reproducibly.

The `--skipIntegrityCheck` flag reduces this to two iterations for faster development builds.

Sources: [koch.nim:316-402]()

### External Dependencies Management

Koch manages external tool dependencies with version control. Each tool can be built from either stable commit hashes or bleeding-edge HEAD:

```mermaid
graph TD
    KochTools["koch tools"]
    Latest{{"--latest flag?"}}
    
    Nimble["bundleNimbleExe"]
    Atlas["bundleAtlasExe"]
    Checksums["bundleChecksums"]
    
    StableCommits["Stable Commits"]
    HeadCommits["HEAD Commits"]
    
    NimbleCommit["NimbleStableCommit"]
    AtlasCommit["AtlasStableCommit"]
    ChecksumsCommit["ChecksumsStableCommit"]
    
    KochTools --> Latest
    Latest -->|"No"| StableCommits
    Latest -->|"Yes"| HeadCommits
    
    StableCommits --> Nimble
    StableCommits --> Atlas
    StableCommits --> Checksums
    
    Nimble --> NimbleCommit
    Atlas --> AtlasCommit
    Checksums --> ChecksumsCommit
```

**Stable Commits** (default):
- `NimbleStableCommit`: Pinned version for reproducible builds
- `AtlasStableCommit`: Pinned version for Atlas
- `ChecksumsStableCommit`: Pinned version for checksums library
- `SatStableCommit`: Pinned version for SAT solver (used by Atlas)

**Tool Building Process:**
1. Clone repository at specified commit via `cloneDependency` from `tools/deps.nim`
2. Update git submodules if needed via `updateSubmodules`
3. Compile with `--noNimblePath` to avoid interference from installed packages
4. Output executable to `bin/` directory

Sources: [koch.nim:12-22](), [koch.nim:163-195](), [tools/deps.nim]()

### CI Workflow

The `runCI` command orchestrates the complete continuous integration workflow:

```mermaid
graph TD
    RunCI["runCI command"]
    Boot["Boot compiler with ORC"]
    BuildTools["Build development tools"]
    InstallDeps["Install package dependencies"]
    Tests["Run test suite"]
    
    TestCategories["Test Categories"]
    Stdlib["stdlib tests"]
    Async["async tests"]
    ARC["arc/orc tests"]
    Destructor["destructor tests"]
    Nimble["nimble-packages tests"]
    
    RunCI --> Boot
    Boot --> BuildTools
    BuildTools --> InstallDeps
    InstallDeps --> Tests
    Tests --> TestCategories
    
    TestCategories --> Stdlib
    TestCategories --> Async
    TestCategories --> ARC
    TestCategories --> Destructor
    TestCategories --> Nimble
```

**CI Steps:**
1. Bootstrap compiler with `-d:release -d:nimStrictMode --lib:lib` using ORC memory management
2. Build development tools (Nimble, Atlas, Testament)
3. Install required packages (e.g., `smtp` for testing)
4. Run comprehensive test suite using Testament with batching for parallelization
5. Test compiler with `-d:nimHasLibFFI` to verify FFI support
6. Run specialized tests (nimdoc, rst2html, nimpretty, nimsuggest)
7. Verify bootstrap with refc memory management for compatibility

Sources: [koch.nim:590-652]()

### Distribution Building

Koch provides commands to create distribution packages:

**`csource` command:** Generates C source files from the Nim compiler using the `niminst` tool, enabling bootstrapping on systems without an existing Nim compiler.

**`zip` / `xz` commands:** Create compressed archives containing:
- Compiled Nim compiler
- Development tools (Nimble, Atlas, Nimsuggest, Nimpretty)
- Standard library
- Documentation
- C sources for bootstrapping

**`nsis` command:** Generates Windows installers using NSIS (Nullsoft Scriptable Install System).

These commands ensure the packages are clean (via `ensureCleanGit`) and bundle all necessary components with stable versions of external tools.

Sources: [koch.nim:153-157](), [koch.nim:221-289]()

## Testing Infrastructure

Testament is Nim's test runner, responsible for executing the compiler and standard library test suites. It is built by Koch and invoked via the `tests` command or directly as an executable.

### Test Execution

Testament can be invoked in several ways:

```mermaid
graph LR
    Koch["koch tests"]
    Direct["testament/testament.exe"]
    
    Pattern["pattern <glob>"]
    Category["category <name>"]
    All["all"]
    Single["<filename>"]
    
    Koch --> Testament
    Direct --> Testament
    
    Testament["Testament Test Runner"]
    
    Testament --> Pattern
    Testament --> Category
    Testament --> All
    Testament --> Single
```

**Common invocation patterns:**
- `koch tests all` - Run all tests
- `koch tests cat async` - Run tests in async category
- `testament pattern "tests/stdlib/t*.nim"` - Run tests matching pattern
- `testament tests/stdlib/tos.nim` - Run single test

Sources: [koch.nim:495-503]()

### Test Categories

Tests are organized into category directories under `tests/`:

```mermaid
graph TD
    TestsDir["tests/"]
    
    Stdlib["stdlib/"]
    Async["async/"]
    ARC["arc/"]
    Destructor["destructor/"]
    GC["gc/"]
    JS["js/"]
    Threads["threads/"]
    Manyloc["manyloc/"]
    NimblePackages["nimble-packages/"]
    
    TestsDir --> Stdlib
    TestsDir --> Async
    TestsDir --> ARC
    TestsDir --> Destructor
    TestsDir --> GC
    TestsDir --> JS
    TestsDir --> Threads
    TestsDir --> Manyloc
    TestsDir --> NimblePackages
```

**Key Categories:**
- `stdlib/` - Standard library tests
- `async/` - Asynchronous I/O tests
- `arc/` - ARC/ORC memory management tests
- `destructor/` - Destructor injection tests
- `gc/` - Garbage collector tests
- `js/` - JavaScript backend tests
- `threads/` - Threading and concurrency tests
- `manyloc/` - Large codebase tests
- `nimble-packages/` - Tests for important Nimble packages

Sources: [koch.nim:608-629]()

### Test Specifications

Each test file contains a specification block that defines expected behavior:

```nim
discard """
  action: run          # run/compile/reject
  output: "expected"   # expected stdout
  exitcode: 0          # expected exit code
  matrix: "--mm:refc; --mm:orc"  # test with different options
  targets: "c cpp js"  # compilation targets
"""
```

**Test Actions:**
- `run` - Compile and execute, verify output
- `compile` - Compile only, verify successful compilation
- `reject` - Verify compilation fails with expected error

**Output Verification:**
- Exact match against `output` field
- Substring match with `outputsub`
- Pattern match with regular expressions

Sources: [testament/specs.nim]()

### Test Execution Flow

**Test Process:**

```mermaid
graph TD
    TestFile["Test File"]
    ParseSpec["parseSpec"]
    PrepareTest["prepareTestCmd"]
    RunCompiler["Execute Nim Compiler"]
    RunExecutable["Execute Generated Binary"]
    CompareOutput["compareOutputs"]
    RecordResult["Record Pass/Fail"]
    
    TestFile --> ParseSpec
    ParseSpec --> PrepareTest
    PrepareTest --> RunCompiler
    RunCompiler -->|"action: run"| RunExecutable
    RunCompiler -->|"action: compile"| CompareOutput
    RunExecutable --> CompareOutput
    CompareOutput --> RecordResult
```

**Batching:** Testament supports test batching via `--batch:N` to run N tests in parallel, significantly speeding up test execution in CI.

**Special Testing Features:**
- Remote networking can be enabled via `NIM_TESTAMENT_REMOTE_NETWORKING=1`
- Tests can be filtered by category, pattern, or explicit file list
- HTML reports can be generated for test results
- Valgrind integration for memory testing

Sources: [koch.nim:495-503](), [koch.nim:608-629]()

## Documentation Generator

Nim's documentation system processes Nim source files and reStructuredText/Markdown documents into HTML or LaTeX output. The system is invoked via `koch docs` and consists of several integrated components.

### Architecture

**Documentation Generation Pipeline:**

```mermaid
graph TD
    KochDocs["koch docs"]
    
    BuildJS["buildJS"]
    DocHackJS["dochack.js"]
    
    BuildDoc["buildDoc"]
    BuildDocPackages["buildDocPackages"]
    BuildDocSamples["buildDocSamples"]
    
    NimDoc["nim doc"]
    NimMd2Html["nim md2html"]
    NimBuildIndex["nim buildIndex"]
    
    DocGen["compiler/docgen.nim"]
    RstParse["rst.rstParse"]
    RstGen["rstgen.renderRstToOut"]
    Highlite["highlite.nim"]
    
    HTMLFiles["HTML Files"]
    IdxFiles[".idx Files"]
    TheIndex["theindex.html"]
    
    KochDocs --> BuildJS
    BuildJS --> DocHackJS
    
    KochDocs --> BuildDoc
    KochDocs --> BuildDocPackages
    KochDocs --> BuildDocSamples
    
    BuildDoc --> NimDoc
    BuildDoc --> NimMd2Html
    NimDoc --> DocGen
    NimMd2Html --> DocGen
    
    DocGen --> RstParse
    RstParse --> RstGen
    DocGen --> Highlite
    
    RstGen --> HTMLFiles
    DocGen --> IdxFiles
    
    BuildDoc --> NimBuildIndex
    IdxFiles --> NimBuildIndex
    NimBuildIndex --> TheIndex
```

Sources: [tools/kochdocs.nim:349-390]()

### Core Components

**`compiler/docgen.nim`:** The main documentation generator that orchestrates the documentation process. Key responsibilities:

- Extracts doc comments from Nim AST nodes via `genComment` and `genRecComment`
- Processes `runnableExamples` blocks by extracting code and preparing it for execution
- Generates HTML anchors and cross-references
- Maintains a symbol table (`seenSymbols`) to avoid duplicate entries
- Creates `.idx` index files for search functionality
- Handles module imports and cross-module references

**`packages/docutils/rst.nim`:** RST and Markdown parser that converts markup text into an AST:

- Supports both reStructuredText and Markdown syntax (configurable via `RstParseOptions`)
- Parses directives (e.g., `.. code-block::`, `.. image::`)
- Handles inline markup (emphasis, code literals, hyperlinks)
- Processes footnotes, citations, and references
- Builds table of contents from headings

**`packages/docutils/rstgen.nim`:** Renders RST AST to HTML or LaTeX:

- Traverses RST AST and generates output via `renderRstToOut`
- Applies syntax highlighting to code blocks
- Generates HTML table of contents
- Creates hyperlinks and anchors
- Uses configuration templates from `config/nimdoc.cfg` or `config/nimdoc.tex.cfg`

**`packages/docutils/highlite.nim`:** Syntax highlighter supporting multiple languages:

- Nim, C, C++, C#, Java
- YAML, Python
- Shell/Command-line (`langCmd`, `langConsole`)
- Tokenizes code and assigns CSS classes for styling

Sources: [compiler/docgen.nim:1-40](), [lib/packages/docutils/rst.nim:10-53](), [lib/packages/docutils/rstgen.nim:10-50](), [lib/packages/docutils/highlite.nim:10-58]()

### Documentation Build Process

**Two-Phase Generation:**

```mermaid
graph TD
    Phase1["Phase 1: Index Generation"]
    Phase2["Phase 2: Full HTML Generation"]
    
    BuildDocIndex["buildDoc --index:only"]
    BuildPackagesIndex["buildDocPackages --index:only"]
    BuildIndex["nim buildIndex"]
    
    BuildDocFull["buildDoc (no index flag)"]
    BuildPackagesFull["buildDocPackages (no index flag)"]
    
    IdxFiles[".idx files"]
    TheIndex["theindex.html"]
    HTMLFiles["HTML documentation"]
    
    Phase1 --> BuildDocIndex
    Phase1 --> BuildPackagesIndex
    BuildDocIndex --> IdxFiles
    BuildPackagesIndex --> IdxFiles
    IdxFiles --> BuildIndex
    BuildIndex --> TheIndex
    
    Phase2 --> BuildDocFull
    Phase2 --> BuildPackagesFull
    BuildDocFull --> HTMLFiles
    BuildPackagesFull --> HTMLFiles
```

**Phase 1 (Index Generation):**
1. Process all `.nim`, `.rst`, `.md` files with `--index:only` flag
2. Extract symbols, headings, and anchors into `.idx` files
3. Run `nim buildIndex` to merge all `.idx` files into `theindex.html`

**Phase 2 (HTML Generation):**
1. Process all files again without `--index:only`
2. Generate complete HTML with cross-references using index data
3. Copy support files (CSS, JavaScript)

This two-phase approach enables cross-references between documents.

Sources: [tools/kochdocs.nim:349-390]()

### Configuration and Customization

**HTML Configuration (`config/nimdoc.cfg`):**
- Defines HTML templates for document structure
- Sets up CSS classes for styling
- Configures code block formatting
- Defines section and item layouts

**LaTeX Configuration (`config/nimdoc.tex.cfg`):**
- Defines LaTeX document structure
- Sets up formatting commands
- Configures code listing environments

**Client-Side Enhancements (`tools/dochack/dochack.nim`):**
- Theme switching (light/dark mode)
- Interactive table of contents
- Fuzzy search functionality
- Pragma expansion (showing hidden code)

The generated `dochack.js` is included in HTML documentation to provide these interactive features.

Sources: [config/nimdoc.cfg](), [config/nimdoc.tex.cfg:1-84](), [tools/dochack/dochack.nim:1-50]()

### Special Directives

**`runnableExamples`:** Code examples that are compiled and executed during documentation generation to verify correctness:

```nim
runnableExamples:
  doAssert 1 + 1 == 2
```

These examples are extracted by `prepareExample`, compiled into test files, and executed. Failures cause documentation build to fail.

**`importdoc`:** Imports documentation index from another module, enabling cross-references to external `.nim` files.

Sources: [compiler/docgen.nim:619-689]()

## Package Management - Nimble

Nimble is Nim's package manager, built by Koch and used for installing, managing, and publishing packages.

### Key Features

- Package installation and removal
- Dependency resolution
- Package search
- Package building and testing
- Package publishing

### Nimble Packages

The `testament/important_packages.nim` file lists packages that are regularly tested as part of Nim's CI process, including:

- asyncftpclient
- nimcrypto
- karax
- nimpy
- regex
- websocket
- Many others

Nimble packages are tested using Testament as part of Nim's CI process to ensure compatibility with new Nim versions.

Sources: [koch.nim:158-167](), [testament/important_packages.nim:36-186]()

## IDE Support - Nimsuggest

Nimsuggest provides IDE integration tools for Nim, including:

- Code completion
- Definition lookup
- Documentation display
- Error checking
- Type information

This tool enables rich editor support for Nim in various editors and IDEs through plugins.

Sources: [koch.nim:182-186]()

## Code Formatter - Nimpretty

Nimpretty is a tool for automatically formatting Nim code according to style guidelines. It helps maintain consistent code style across projects.

Sources: [koch.nim:197-199]()

## Development Toolchain Integration

The following diagram illustrates the complete integration of Nim's development tools:

```mermaid
graph TD
    Koch["Koch (Maintenance Program)"]
    
    Boot["Bootstrapping"]
    Docs["Documentation Generation"]
    Tests["Test Suite"]
    Tools["Development Tools"]
    
    Nimble["Nimble (Package Manager)"]
    Nimsuggest["Nimsuggest (IDE Support)"]
    Nimpretty["Nimpretty (Code Formatter)"]
    Atlas["Atlas Tool"]
    
    Testament["Testament (Testing Framework)"]
    
    DocGen["Documentation Generator (docgen.nim)"]
    RstGen["RST/MD Generation (rstgen.nim)"]
    
    Koch --> Boot
    Koch --> Docs
    Koch --> Tests
    Koch --> Tools
    
    Tools --> Nimble
    Tools --> Nimsuggest
    Tools --> Nimpretty
    Tools --> Atlas
    
    Tests --> Testament
    
    Docs --> DocGen
    DocGen --> RstGen
```

Sources: [koch.nim](), [testament/testament.nim](), [compiler/docgen.nim](), [lib/packages/docutils/rstgen.nim](), [lib/packages/docutils/rst.nim]()

## Development Workflow

The typical development workflow with Nim tools involves:

1. Use Koch to bootstrap the compiler (`./koch boot`)
2. Build development tools (`./koch tools`)
3. Write Nim code with editor support via Nimsuggest
4. Format code with Nimpretty
5. Manage dependencies with Nimble
6. Write tests and run them with Testament
7. Generate documentation with docgen via Koch

This integrated toolchain provides a complete environment for Nim development, from code writing to testing and documentation.

Sources: [koch.nim:700-781]()

---

# Page: Koch Build System

# Koch Build Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/prefixmatches.nim](compiler/prefixmatches.nim)
- [koch.nim](koch.nim)
- [lib/js/jsre.nim](lib/js/jsre.nim)
- [lib/std/jsfetch.nim](lib/std/jsfetch.nim)
- [lib/std/jsformdata.nim](lib/std/jsformdata.nim)
- [lib/std/jsheaders.nim](lib/std/jsheaders.nim)
- [lib/std/sha1.nim](lib/std/sha1.nim)
- [tests/compiler/tint128.nim](tests/compiler/tint128.nim)
- [tests/compiler/tnimblecmd.nim](tests/compiler/tnimblecmd.nim)
- [tests/compiler/tpathutils.nim](tests/compiler/tpathutils.nim)
- [tools/kochdocs.nim](tools/kochdocs.nim)

</details>



The Koch Build Tool is Nim's primary maintenance and build system utility. It serves as a central command-line interface for building the Nim compiler, managing dependencies, generating documentation, running tests, and creating distribution packages. Named after the main script file `koch.nim`, this tool is essential for both Nim core development and maintenance tasks.

For information about running tests specifically, see the Testament Testing Framework documentation at [Testament Testing Framework](#4.2).

## Overview

Koch provides a unified command interface for various operations related to Nim development and maintenance. It handles complex tasks like bootstrapping the compiler, creating documentation, building development tools, and packaging releases.

```mermaid
graph TD
    subgraph "Koch Build Tool Components"
        Koch["koch.nim\nMain Command Processor"]
        KochDocs["tools/kochdocs.nim\nDocumentation Generator"]
        Deps["tools/deps.nim\nDependency Manager"]
    end
    
    subgraph "Main Operations"
        Boot["Bootstrapping Process"]
        DocGen["Documentation Generation"]
        ToolBuild["Tool Building"]
        Testing["Test Execution"]
        Packaging["Package Creation"]
    end
    
    Koch --> Boot
    Koch --> DocGen
    Koch --> ToolBuild
    Koch --> Testing
    Koch --> Packaging
    
    KochDocs --> DocGen
    Deps --> Boot
    Deps --> ToolBuild
```

Sources: [koch.nim:3-10](), [koch.nim:51-106]()

## Command Processing Architecture

Koch processes commands through a straightforward workflow, parsing command-line arguments and dispatching to appropriate functions:

```mermaid
flowchart TD
    Start["Start koch.nim"]
    InitOptParser["Initialize OptParser"]
    ParseArgs["Parse Command-Line Arguments"]
    IdentifyCommand["Identify Command"]
    ExecuteCommand["Execute Command Function"]
    End["End Process"]
    
    Start --> InitOptParser
    InitOptParser --> ParseArgs
    ParseArgs --> IdentifyCommand
    IdentifyCommand --> ExecuteCommand
    ExecuteCommand --> End
    
    subgraph "Global Options"
        Help["--help, -h"]
        Latest["--latest"]
        Stable["--stable"]
        NimPath["--nim:path"]
        LocalDocs["--localdocs[:path]"]
    end
    
    subgraph "Command Execution"
        BootCommand["boot()\nBootstrap Compiler"]
        DocsCommand["buildDocs()\nGenerate Documentation"]
        ToolsCommand["buildTools()\nBuild Nim Tools"]
        TestsCommand["tests()\nRun Tests"]
        NimbleCommand["bundleNimbleExe()\nBuild Nimble"]
    end
    
    ParseArgs --> GlobalOptions
    IdentifyCommand --> BootCommand
    IdentifyCommand --> DocsCommand
    IdentifyCommand --> ToolsCommand
    IdentifyCommand --> TestsCommand
    IdentifyCommand --> NimbleCommand
```

Sources: [koch.nim:709-780]()

## Key Koch Commands

Koch supports numerous commands for different aspects of Nim maintenance:

| Command | Description | Implementation |
|---------|-------------|---------------|
| `boot` | Bootstraps the Nim compiler | [koch.nim:334-394]() |
| `docs` | Generates documentation | [tools/kochdocs.nim:374-389]() |
| `tools` | Builds Nim tools (nimsuggest, nimgrep, etc.) | [koch.nim:243-265]() |
| `toolsNoExternal` | Builds Nim tools without requiring network connectivity | [koch.nim:759-760]() |
| `nimble` | Builds the Nimble package manager | [koch.nim:158-167]() |
| `atlas` | Builds the Atlas tool | [koch.nim:169-177]() |
| `tests` | Runs the test suite | [koch.nim:487-494]() |
| `csource` | Builds C sources for installation | [koch.nim:148-151]() |
| `zip`/`xz` | Creates installation packages | [koch.nim:213-237]() |
| `runCI` | Runs CI tests | [koch.nim:582-645]() |
| `pdf` | Builds PDF documentation | [koch.nim:310-340]() in kochdocs.nim |
| `checksums` | Installs the checksums dependency | [koch.nim:179-181]() |

Sources: [koch.nim:51-106](), [koch.nim:710-780]()

## Bootstrapping Process

One of Koch's most critical functions is bootstrapping the Nim compiler, implemented as a multi-step process to ensure stability:

```mermaid
flowchart TD
    Start["Start boot()"]
    FindStartNim["findStartNim()\nFind or build initial Nim"]
    
    subgraph "Bootstrap Iterations"
        Iter0["Iteration 0\nUse existing Nim to compile"]
        Iter1["Iteration 1\nUse nim1.exe to compile"]
        Iter2["Iteration 2\nUse nim2.exe to compile"]
    end
    
    CompileOnly["--compileOnly\nGenerate JSON file"]
    JsonBuild["jsonscript\nBuild from JSON"]
    
    CompareExes["Compare Executables"]
    Success["Success - Executables Equal"]
    Warning["Warning - Executables Not Equal"]
    
    Start --> FindStartNim
    FindStartNim --> Iter0
    Iter0 --> CompileOnly
    CompileOnly --> JsonBuild
    JsonBuild --> Iter1
    Iter1 --> CompileOnly
    CompileOnly --> JsonBuild
    JsonBuild --> Iter2
    Iter2 --> CompareExes
    
    CompareExes -- "Equal" --> Success
    CompareExes -- "Not Equal" --> Warning
```

Sources: [koch.nim:334-394]()

The bootstrapping process is described in comments at [koch.nim:334-336]():

1. Use csourcesAny to produce nim1.exe - a basic compiler sufficient for building Nim itself
2. Use nim1.exe to produce nim2.exe - the actual production-quality compiler
3. Use nim2.exe to build nim3.exe - which should be identical to nim2.exe to verify stability

The process splits compilation into two steps (--compileOnly and jsonscript) to reduce memory usage.

## Building Nim Tools

Koch can build various Nim-related tools using the `buildTools()` function:

```mermaid
flowchart TD
    BuildTools["buildTools()\nMain Function"]
    
    BuildNimsuggest["bundleNimsuggest()\nCode Completion Tool"]
    BuildNimgrep["nimCompileFold() for nimgrep\nCode Search Tool"]
    BuildVccTool["buildVccTool()\nVisual C++ Integration"]
    BuildNimpretty["bundleNimpretty()\nCode Formatter"]
    BuildTestament["nimCompileFold() for testament\nTest Suite"]
    BuildDebugNim["nimCompileFold() for nim_dbg\nDebug Compiler"]
    
    BuildTools --> BuildNimsuggest
    BuildTools --> BuildNimgrep
    BuildTools --> BuildVccTool
    BuildTools --> BuildNimpretty
    BuildTools --> BuildTestament
    BuildTools --> BuildDebugNim
```

Sources: [koch.nim:243-265]()

The `buildTools()` function compiles several utility programs that are useful for Nim development:

- **nimsuggest**: Tool for IDE integration, providing code completion and navigation
- **nimgrep**: Search tool specialized for Nim code
- **nimpretty**: Code formatter for Nim
- **testament**: Nim's testing framework
- **vccexe**: Visual C++ integration tool (Windows only)
- **nim_dbg**: Debug version of the Nim compiler with extra debugging capabilities

## Dependency Management

Koch manages external dependencies through several dedicated functions:

| Function | Purpose | Implementation |
|----------|---------|---------------|
| `bundleNimbleExe()` | Builds the Nimble package manager | [koch.nim:158-167]() |
| `bundleAtlasExe()` | Builds the Atlas tool | [koch.nim:169-177]() |
| `bundleChecksums()` | Installs the checksums dependency | [koch.nim:179-181]() |
| `installDeps()` | Installs external dependencies | [koch.nim:290-304]() |

Koch tracks specific versions of dependencies using commit hashes defined at the top of the file [koch.nim:12-21]():

```nim
NimbleStableCommit = "b1dc28450f028aead0b7cf5da8adf2267db65f89" # 0.18.2
AtlasStableCommit = "26cecf4d0cc038d5422fc1aa737eec9c8803a82b" # 0.9
ChecksumsStableCommit = "f8f6bd34bfa3fe12c64b919059ad856a96efcba0" # 2.0.1
```

This approach ensures reproducible builds by pinning dependencies to specific versions.

## Documentation Generation

Koch's documentation generation is handled through functions in the `kochdocs.nim` file:

```mermaid
flowchart TD
    BuildDocs["buildDocs()\nMain Documentation Function"]
    
    BuildJS["buildJS()\nGenerate JavaScript"]
    GitClonePackages["gitClonePackages()\nClone Dependencies"]
    BuildDocsDir["buildDocsDir()\nBuild Documentation Directory"]
    
    BuildDocSamples["buildDocSamples()\nGenerate Samples"]
    BuildDoc["buildDoc()\nGenerate HTML from Nim files"]
    BuildDocPackages["buildDocPackages()\nGenerate Package Docs"]
    BuildIndex["buildIndex\nGenerate Index"]
    
    BuildDocs --> BuildJS
    BuildDocs --> GitClonePackages
    BuildDocs --> BuildDocsDir
    
    BuildDocsDir --> BuildDocSamples
    BuildDocsDir --> BuildDoc
    BuildDocsDir --> BuildDocPackages
    BuildDocsDir --> BuildIndex
```

Sources: [tools/kochdocs.nim:374-389](), [tools/kochdocs.nim:349-373]()

The documentation system handles:
- Converting Markdown files to HTML
- Generating API documentation from Nim source files
- Creating unified indexes
- Building documentation for official packages
- Optionally generating PDF documentation

## Package Creation

Koch supports creating installation packages for distribution:

| Command | Function | Purpose |
|---------|----------|---------|
| `zip` | [koch.nim:213-223]() | Creates a ZIP archive for distribution |
| `xz` | [koch.nim:232-237]() | Creates a tar.xz archive for distribution |
| `nsis` | [koch.nim:267-280]() | Creates a Windows installer using NSIS |

These functions bundle the necessary components for a complete Nim installation, including the compiler, standard library, and tools.

## Usage Examples

### Basic Usage

```bash
# Bootstrap the Nim compiler
./koch boot

# Build Nim tools
./koch tools

# Generate documentation
./koch docs

# Run tests
./koch tests
```

### Advanced Usage

```bash
# Bootstrap a release version of the compiler
./koch boot -d:release

# Build a "lean" compiler (no JS backend or docs generator)
./koch boot -d:leanCompiler

# Build with linenoise support
./koch boot -d:nimUseLinenoise

# Run tests for a specific category
./koch tests cat async
```

Sources: [koch.nim:51-106]()

## Environment Variables and Configuration

Koch responds to several environment variables that modify its behavior:

| Variable | Purpose | Usage |
|----------|---------|-------|
| `NIM_COMPILE_TO_CPP` | Compiles to C++ instead of C | [koch.nim:331]() |
| `PATH` | System path for finding tools | Modified in several places |
| `GITHUB_ACTIONS` | CI environment detection | [tools/kochdocs.nim:50-59]() |
| `TF_BUILD` | Azure Pipelines CI detection | [tools/kochdocs.nim:50-59]() |
| `NIM_TESTAMENT_BATCH` | Testament batch mode | [koch.nim:600]() |

Sources: [koch.nim:331](), [tools/kochdocs.nim:50-59]()

## Conclusion

The Koch Build Tool is the central utility for building and maintaining the Nim programming language ecosystem. It orchestrates the entire process of bootstrapping the compiler, building tools, generating documentation, and creating distribution packages. Understanding Koch is essential for anyone involved in Nim core development or who needs to build custom versions of Nim.

---

# Page: Documentation Generator

# Documentation Generator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/docgen.nim](compiler/docgen.nim)
- [config/nimdoc.tex.cfg](config/nimdoc.tex.cfg)
- [doc/keywords.txt](doc/keywords.txt)
- [doc/nimdoc.css](doc/nimdoc.css)
- [lib/packages/docutils/highlite.nim](lib/packages/docutils/highlite.nim)
- [lib/packages/docutils/rst.nim](lib/packages/docutils/rst.nim)
- [lib/packages/docutils/rstast.nim](lib/packages/docutils/rstast.nim)
- [lib/packages/docutils/rstgen.nim](lib/packages/docutils/rstgen.nim)
- [nimdoc/testproject/expected/nimdoc.out.css](nimdoc/testproject/expected/nimdoc.out.css)
- [tests/stdlib/thighlite.nim](tests/stdlib/thighlite.nim)
- [tests/stdlib/trst.nim](tests/stdlib/trst.nim)
- [tests/stdlib/trstgen.nim](tests/stdlib/trstgen.nim)
- [tools/dochack/dochack.nim](tools/dochack/dochack.nim)
- [tools/dochack/fuzzysearch.nim](tools/dochack/fuzzysearch.nim)

</details>



The Documentation Generator is a core component of the Nim compiler that creates documentation from Nim source code comments and standalone documentation files. It processes both reStructuredText (RST) and Markdown formats, and can output documentation in HTML or LaTeX formats. This system enables Nim developers to maintain documentation alongside code and generate well-formatted, navigable documentation.

The generator is primarily implemented in `compiler/docgen.nim`, with support from various modules in the `lib/packages/docutils` package. For information about writing documentation comments in Nim source code, see the [Nim DocGen Tools Guide](#4.3.1).

## Architecture Overview

The Documentation Generator works by extracting documentation from source files, processing it through a parsing pipeline, and generating formatted output. The system can handle both documentation embedded in Nim source code and standalone documentation files.

```mermaid
graph TD
    subgraph "Input Sources"
        NimSource["Nim Source Files (.nim)"]
        RSTFiles["RST Files (.rst)"]
        MarkdownFiles["Markdown Files (.md)"]
    end

    subgraph "Processing Pipeline"
        DocExtractor["Documentation Extractor"]
        RSTParser["RST/Markdown Parser"]
        RSTAST["RST AST"]
        PreProcessor["Pre-processor"]
        ItemPre["Pre-processed Items"]
        HTMLRenderer["HTML Renderer"]
        LaTeXRenderer["LaTeX Renderer"]
        IndexGenerator["Index Generator"]
    end

    subgraph "Configuration"
        Config["Configuration Files"]
    end

    subgraph "Output"
        HTMLOutput["HTML Output"]
        LaTeXOutput["LaTeX Output"]
        IndexOutput["Index Output (.idx)"]
    end

    NimSource --> DocExtractor
    RSTFiles --> RSTParser
    MarkdownFiles --> RSTParser
    DocExtractor --> RSTParser
    RSTParser --> RSTAST
    RSTAST --> PreProcessor
    PreProcessor --> ItemPre
    ItemPre --> HTMLRenderer
    ItemPre --> LaTeXRenderer
    Config --> HTMLRenderer
    Config --> LaTeXRenderer
    HTMLRenderer --> HTMLOutput
    LaTeXRenderer --> LaTeXOutput
    HTMLRenderer --> IndexGenerator
    LaTeXRenderer --> IndexGenerator
    IndexGenerator --> IndexOutput
```

Sources: [compiler/docgen.nim:9-16](), [lib/packages/docutils/rstgen.nim:10-14](), [lib/packages/docutils/rst.nim:10-16]()

## Core Components

The documentation generator is built around several key components that work together to transform source documentation into formatted output.

### TDocumentor

The central type in the documentation generation system is `TDocumentor`, which inherits from `RstGenerator`. It manages the entire documentation generation process from extraction to output.

```mermaid
classDiagram
    class TDocumentor {
        "modDescPre: ItemPre" 
        "modDescFinal: string"
        "module: PSym"
        "section: ModSections"
        "tocSimple: array[TSymKind, seq[TocItem]]"
        "tocTable: array[TSymKind, Table[string, seq[TocItem]]]"
        "seenSymbols: StringTableRef"
        "exampleGroups: OrderedTable[string, ExampleGroup]"
        
        "initGeneralTokenizer()"
        "renderRstToOut()"
        "genComment()"
        "getAllRunnableExamples()"
        "renderHtml()"
        "renderLatex()"
    }
    
    class RstGenerator {
        "target: OutputTarget"
        "config: StringTableRef"
        "splitAfter: int"
        "listingCounter: int"
        "tocPart: seq[PRstNode]"
        "hasToc: bool"
        "theIndex: string"
    }
    
    TDocumentor --|> RstGenerator
```

Sources: [compiler/docgen.nim:79-111](), [lib/packages/docutils/rstgen.nim:69-96]()

### Document Structure

The documentation is organized into a hierarchical structure of sections, items, and fragments:

```mermaid
classDiagram
    class Item {
        "descRst: ItemPre"
        "substitutions: seq[string]"
        "sortName: string"
        "anchor: string"
        "name: string"
        "detailedName: string"
    }
    
    class ModSection {
        "secItems: Table[string, seq[Item]]"
        "finalMarkup: string"
    }
    
    class ModSections {
        "array[TSymKind, ModSection]"
    }
    
    class ItemPre {
        "seq[ItemFragment]"
    }
    
    class ItemFragment {
        "isRst: bool"
        "rst: PRstNode"
        "str: string"
    }
    
    ModSections o-- ModSection
    ModSection o-- Item
    Item o-- ItemPre
    ItemPre o-- ItemFragment
```

Sources: [compiler/docgen.nim:40-64]()

## Documentation Generation Process

The documentation generation follows a well-defined process from source extraction to final output.

### 1. Initialization

A `TDocumentor` object is created and initialized with the source file and configuration settings.

```mermaid
graph TD
    Init["Initialize TDocumentor"] --> Config["Load Configuration"]
    Config --> Prepare["Prepare Output Directory"]
```

Sources: [compiler/docgen.nim:324-372]()

### 2. Documentation Extraction

Documentation comments are extracted from Nim source files. In Nim, documentation comments begin with `##`.

```mermaid
graph TD
    Source["Parse Nim Source File"] --> Extract["Extract Documentation Comments"]
    Extract --> Process["Process Documentation Content"]
```

Sources: [compiler/docgen.nim:434-476]()

### 3. RST/Markdown Parsing

Extracted documentation and standalone files are parsed into an abstract syntax tree (AST).

```mermaid
graph TD
    DocComment["Documentation Content"] --> Tokenize["Tokenize Content"]
    Tokenize --> Parse["Parse Tokens"]
    Parse --> AST["Create RST AST"]
```

Sources: [lib/packages/docutils/rst.nim:284-606]()

### 4. Pre-processing

The AST is processed to resolve references, handle directives, and prepare for rendering.

```mermaid
graph TD
    AST["RST AST"] --> Resolve["Resolve References"]
    Resolve --> Process["Process Directives"]
    Process --> Transform["Transform AST"]
    Transform --> Ready["Ready for Rendering"]
```

Sources: [compiler/docgen.nim:287-304](), [compiler/docgen.nim:704-757]()

### 5. Rendering

The pre-processed documentation is rendered to HTML or LaTeX based on the target format.

```mermaid
graph TD
    Items["Pre-processed Items"] --> Format["Apply Format Templates"]
    Format --> Generate["Generate Output"]
    Generate --> Syntax["Apply Syntax Highlighting"]
    Syntax --> Final["Final Document"]
```

Sources: [compiler/docgen.nim:4000-5000](), [lib/packages/docutils/rstgen.nim:287-304]()

### 6. Index Generation

Index files are generated to facilitate navigation and search within the documentation.

```mermaid
graph TD
    Symbols["Collect Symbols"] --> Index["Create Index Entries"]
    Index --> Write["Write Index Files"]
```

Sources: [compiler/docgen.nim:325-353]()

## Special Features

### Runnable Examples

The documentation generator supports `runnableExamples` blocks, which are code examples that are verified during documentation generation. This ensures that code examples in the documentation are correct and up to date.

```nim
proc add*(x, y: int): int =
  ## Adds two integers and returns the result.
  ##
  ## Example:
  ## 
  ## runnableExamples:
  ##   assert add(5, 5) == 10
  ##   assert add(-5, 5) == 0
  ##
  result = x + y
```

The generator extracts these examples, compiles and runs them to verify their correctness, and includes them in the generated documentation.

Sources: [compiler/docgen.nim:574-688]()

### Index Files

The generator creates `.idx` files that contain information about all documented symbols. These files can be used to generate a searchable index for the entire documentation.

Sources: [lib/packages/docutils/rstgen.nim:325-353](), [lib/packages/docutils/rstgen.nim:577-677]()

## Configuration

The documentation generator can be configured through configuration files and command-line options.

### Configuration Files

The main configuration files are:

- `config/nimdoc.cfg`: Templates for HTML output
- `config/nimdoc.tex.cfg`: Templates for LaTeX output

These files define how different parts of the documentation (sections, items, TOC, etc.) are rendered.

Key configuration variables include:

| Variable | Description |
|----------|-------------|
| `doc.file` | Template for the HTML output file |
| `doc.section` | Template for a documentation section |
| `doc.section.toc` | Template for the table of contents section |
| `doc.item` | Template for a documentation item |
| `doc.item.toc` | Template for a table of contents item |
| `doc.listing_start` | Template for the start of a code listing |
| `doc.listing_end` | Template for the end of a code listing |

Sources: [config/nimdoc.cfg](), [config/nimdoc.tex.cfg]()

### Command-line Options

The documentation generator can be invoked using the `nim doc` command with various options:

```
nim doc [options] file
```

Common options include:

| Option | Description |
|--------|-------------|
| `--outdir:dir` | Set the output directory |
| `--index:on/off` | Enable/disable index generation |
| `--docroot:dir` | Set the documentation root directory |
| `--git.url:url` | Set the URL for source links |

Sources: [compiler/docgen.nim:178-213]()

## Usage Examples

### Basic Documentation Generation

To generate documentation for a Nim file:

```bash
nim doc mymodule.nim
```

This generates an HTML file (`mymodule.html`) with the documentation extracted from `mymodule.nim`.

### Documentation with Index

To generate documentation with an index:

```bash
nim doc --index:on mymodule.nim
```

This also generates an index file (`mymodule.idx`) that can be used for searching.

### Multi-module Documentation

For a project with multiple modules, you can generate documentation for all modules and combine them:

```bash
nim doc --project --outdir:docs myproject.nim
```

This generates documentation for `myproject.nim` and all its dependencies.

## Integration with Tools

The documentation generator integrates with the Nim ecosystem through several tools:

- **nim doc**: The main command for generating documentation
- **testament**: Used to verify runnable examples
- **Koch**: The Nim build tool, which includes commands for generating the Nim documentation
- **Dochack.js**: A JavaScript library for enhancing the generated HTML documentation with features like search and theming

Sources: [tools/dochack/dochack.nim]()

## Summary

The Documentation Generator is a powerful tool that enables Nim developers to create comprehensive, accurate, and navigable documentation. It supports a wide range of formatting options, code verification through runnable examples, and integration with the Nim ecosystem. By leveraging the generator effectively, developers can ensure that their code is well-documented and accessible to users.

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/prefixmatches.nim](compiler/prefixmatches.nim)
- [koch.nim](koch.nim)
- [lib/js/jsre.nim](lib/js/jsre.nim)
- [lib/std/jsfetch.nim](lib/std/jsfetch.nim)
- [lib/std/jsformdata.nim](lib/std/jsformdata.nim)
- [lib/std/jsheaders.nim](lib/std/jsheaders.nim)
- [lib/std/sha1.nim](lib/std/sha1.nim)
- [tests/compiler/tint128.nim](tests/compiler/tint128.nim)
- [tests/compiler/tnimblecmd.nim](tests/compiler/tnimblecmd.nim)
- [tests/compiler/tpathutils.nim](tests/compiler/tpathutils.nim)
- [tools/kochdocs.nim](tools/kochdocs.nim)

</details>



This page documents the Nim testing infrastructure, including the test suite organization, the Testament test runner, test categories, and the continuous integration (CI) workflow. For information about the build system that orchestrates testing, see [Koch Build System](#4.1). For documentation generation testing, see [Documentation Generator](#4.2).

## Overview

The Nim testing infrastructure consists of three main components:

1. **Testament**: A custom test runner written in Nim that executes test files and validates their output
2. **Test Suite**: A structured collection of test files organized by category in the `tests/` directory
3. **CI Integration**: Automated testing workflows orchestrated by Koch that run on continuous integration services

The testing system supports various test categories, batch execution for parallelism, and integration with multiple backends (C, C++, JavaScript) and memory management modes (ARC, ORC, refc).

Sources: [koch.nim:495-502](), [koch.nim:590-652]()

## Test Suite Organization

### Directory Structure

The test suite is organized in the `tests/` directory with subdirectories for different categories:

```
tests/
├── stdlib/          # Standard library tests
├── async/           # Asynchronous I/O tests
├── arc/             # ARC memory management tests
├── destructor/      # Destructor and move semantics tests
├── compiler/        # Compiler-specific tests
├── nimble/          # Nimble package manager tests
├── misc/            # Miscellaneous tests
└── test_nimscript.nims  # NimScript testing
```

Each test file typically has a `.nim` extension and contains test code along with special comments that Testament uses to determine expected behavior (expected output, whether it should compile successfully, etc.).

### Test File Examples

The repository includes various compiler tests that demonstrate the testing patterns:

| Test File | Purpose |
|-----------|---------|
| `tests/compiler/tnimblecmd.nim` | Tests Nimble package version comparison and package selection logic |
| `tests/compiler/tpathutils.nim` | Tests path manipulation utilities and cross-platform path handling |
| `tests/compiler/tint128.nim` | Tests 128-bit integer operations including arithmetic and conversions |

Sources: [tests/compiler/tnimblecmd.nim:1-76](), [tests/compiler/tpathutils.nim:1-19](), [tests/compiler/tint128.nim:1-185]()

## Testament Test Runner

### Overview

Testament is Nim's custom test runner that executes test files and validates their behavior. It is compiled from `testament/testament.nim` and supports multiple execution modes, categories, and configuration options.

```mermaid
graph TB
    Koch["koch.nim<br/>tests command"]
    Testament["testament/testament.nim<br/>Test Runner Binary"]
    TestFiles["Test Files<br/>(*.nim in tests/)"]
    Compiler["nim compiler<br/>Compiles & runs tests"]
    Results["Test Results<br/>Success/Failure reports"]
    
    Koch -->|"Compiles"| Testament
    Koch -->|"Invokes with args"| Testament
    Testament -->|"Discovers & executes"| TestFiles
    TestFiles -->|"Compiled by"| Compiler
    TestFiles -->|"Produces"| Results
    Testament -->|"Aggregates"| Results
```

**Diagram: Testament Test Execution Flow**

Sources: [koch.nim:495-502](), [koch.nim:610-611]()

### Compilation and Invocation

Testament is compiled before being used:

```nim
# From koch.nim, tests proc
nimexec "cc --opt:speed testament/testament"
var testCmd = quoteShell(getCurrentDir() / "testament/testament".exe)
testCmd.add " " & quoteShell("--nim:" & findNim())
testCmd.add " " & (args|"all")
```

**Key compilation flags:**
- `--opt:speed`: Optimizes Testament for faster execution
- `--nim:path`: Specifies which Nim compiler binary to use for running tests
- `-d:release`: Used in CI builds for consistent performance

Sources: [koch.nim:496-499]()

### Test Categories

Testament supports organizing tests into categories, which can be run individually or together:

| Category | Description | Example Command |
|----------|-------------|-----------------|
| `all` | Runs all test categories | `testament all` |
| `stdlib` | Standard library tests | `testament cat stdlib` |
| `async` | Async I/O framework tests | `testament cat async` |
| `arc` | ARC memory management tests | `testament cat arc` |
| `destructor` | Destructor injection tests | `testament cat destructor` |
| `megatest` | Comprehensive test suite | `testament cat megatest` |
| `nimble-packages` | Tests Nimble package ecosystem | `testament pcat nimble-packages` |

The `cat` command runs a single category, while `pcat` is used for special categories like package testing.

Sources: [koch.nim:499](), [koch.nim:611](), [koch.nim:678]()

### Batch Execution

Testament supports batch execution for parallel testing, controlled by the `--batch` flag:

```nim
# From runCI in koch.nim
let batchParam = "--batch:$1" % "NIM_TESTAMENT_BATCH".getEnv("_")
# ...
execFold("Run tester", "nim c -r --putenv:NIM_TESTAMENT_REMOTE_NETWORKING:1 
         -d:nimStrictMode testament/testament $# all -d:nimCoroutines" % batchParam)
```

The `NIM_TESTAMENT_BATCH` environment variable can be set to split test execution across multiple processes or CI jobs. The default value `"_"` means no batching (run all tests serially).

Sources: [koch.nim:608](), [koch.nim:629]()

## Continuous Integration Workflow

### CI Orchestration

The `runCI` command in Koch orchestrates the complete CI workflow, which is designed to run on GitHub Actions and other CI services:

```mermaid
graph TB
    runCI["koch runCI<br/>CI Orchestrator"]
    
    Boot["Bootstrap Compiler<br/>koch boot -d:release<br/>-d:nimStrictMode --lib:lib"]
    BuildTools["Build Tools<br/>koch nimble<br/>koch tools"]
    InstallPkgs["Install Packages<br/>nimble install smtp"]
    
    TestNimScript["Test NimScript<br/>nim e tests/test_nimscript.nims"]
    CompileTestament["Compile Testament<br/>nim c -d:release<br/>testament/testament.nim"]
    RunTests["Run Main Tests<br/>testament all<br/>-d:nimCoroutines"]
    
    TestLibFFI["Test with LibFFI<br/>-d:nimHasLibFFI"]
    TestDocs["Test Documentation<br/>nim r nimdoc/tester"]
    TestTools["Test Tools<br/>nimpretty, nimsuggest"]
    BootRefc["Test refc<br/>koch boot --mm:refc"]
    
    runCI --> Boot
    Boot --> BuildTools
    BuildTools --> InstallPkgs
    InstallPkgs --> TestNimScript
    TestNimScript --> CompileTestament
    CompileTestament --> RunTests
    RunTests --> TestLibFFI
    TestLibFFI --> TestDocs
    TestDocs --> TestTools
    TestTools --> BootRefc
```

**Diagram: CI Workflow Stages**

Sources: [koch.nim:590-652]()

### CI Workflow Steps

The CI workflow executes the following stages:

**1. Compiler Bootstrap (ORC mode)**
```nim
kochExecFold("Boot Nim ORC", "boot -d:release -d:nimStrictMode --lib:lib")
```
- Builds the compiler with ORC memory management
- Uses `-d:nimStrictMode` for stricter error checking
- `--lib:lib` ensures proper library path handling

**2. Build Development Tools**
```nim
kochExecFold("Build Nimble", "nimble")
```
- Builds Nimble package manager early so tests can use it
- Other tools built via `testTools()` or full `buildTools()`

**3. Install Test Dependencies**
```nim
execFold("Install smtp", "nimble install smtp -y")
```
- Installs packages required by tests (e.g., SMTP for email-related tests)

**4. Execute Test Categories**

The workflow handles two testing modes based on `NIM_TEST_PACKAGES` environment variable:

| Mode | Condition | Action |
|------|-----------|--------|
| Package Testing | `NIM_TEST_PACKAGES=1` | Runs `testament pcat nimble-packages` |
| Standard Testing | Default | Runs multiple test suites (NimScript, main tests, docs, tools) |

**5. Main Test Execution**
```nim
execFold("Run tester", "nim c -r --putenv:NIM_TESTAMENT_REMOTE_NETWORKING:1 
         -d:nimStrictMode testament/testament $# all -d:nimCoroutines" % batchParam)
```

Key flags:
- `--putenv:NIM_TESTAMENT_REMOTE_NETWORKING:1`: Enables tests that require network access
- `-d:nimCoroutines`: Enables coroutine support for async tests
- `-d:nimStrictMode`: Stricter compilation checks

**6. LibFFI Testing (POSIX only)**
```nim
when defined(posix):
  installDeps("libffi")
  const nimFFI = "bin/nim.ctffi"
  execFold("build with -d:nimHasLibFFI", 
           "nim $1 -d:release --noNimblePath -d:nimHasLibFFI 
            --path:./dist -o:$2 compiler/nim.nim" % [backend, nimFFI])
```
- Tests FFI (Foreign Function Interface) integration
- Only runs on POSIX systems (Linux, macOS)
- Uses a separate compiler build with LibFFI support

**7. Documentation and Tool Testing**
```nim
execFold("Run nimdoc tests", "nim r nimdoc/tester")
execFold("Run rst2html tests", "nim r nimdoc/rsttester")
execFold("Run nimpretty tests", "nim r nimpretty/tester.nim")
execFold("Run nimsuggest tests", "nim r nimsuggest/tester")
```

**8. Memory Management Testing**
```nim
kochExecFold("Testing booting in refc", 
             "boot -d:release --mm:refc -d:nimStrictMode --lib:lib")
```
- Ensures the compiler can bootstrap with the legacy refc memory manager
- Verifies backward compatibility

Sources: [koch.nim:597-651]()

### Environment Variables

The CI workflow uses several environment variables for configuration:

| Variable | Purpose | Default |
|----------|---------|---------|
| `NIM_TESTAMENT_BATCH` | Controls test batching for parallelism | `"_"` (no batching) |
| `NIM_TEST_PACKAGES` | Enables Nimble package testing mode | `"0"` (disabled) |
| `NIM_TESTAMENT_REMOTE_NETWORKING` | Allows tests requiring network access | `"1"` in CI |
| `GITHUB_ACTIONS` | Enables GitHub Actions-specific output formatting | Set by GitHub |
| `TF_BUILD` | Enables Azure Pipelines-specific output | Set by Azure |

Sources: [koch.nim:608-609](), [koch.nim:629](), [koch.nim:51-59]()

### CI Log Folding

The CI system uses log folding to improve readability of CI output:

```nim
template inFold*(desc, body) =
  if existsEnv("GITHUB_ACTIONS"):
    echo "::group::" & desc
  elif existsEnv("TF_BUILD"):
    echo "##[group]" & desc
  body
  if existsEnv("GITHUB_ACTIONS"):
    echo "::endgroup::"
  elif existsEnv("TF_BUILD"):
    echo "##[endgroup]"

proc execFold*(desc, cmd: string, errorcode: int = QuitFailure, additionalPath = "") =
  let desc = if desc.len == 0: cmd else: desc
  inFold(desc):
    exec(cmd, errorcode, additionalPath)
```

This creates collapsible sections in GitHub Actions and Azure Pipelines, making long CI logs easier to navigate.

Sources: [tools/kochdocs.nim:50-65]()

## Running Tests Locally

### Basic Usage

To run tests locally, developers use the `koch tests` command:

```bash
# Run all tests
./koch tests

# Run a specific category
./koch tests cat stdlib

# Run tests with specific options
./koch tests all -d:release
```

The `tests` command:
1. Compiles Testament with optimization: `nim cc --opt:speed testament/testament`
2. Invokes Testament with the current Nim compiler: `testament --nim:bin/nim [args]`
3. Reports results (success/failure counts)

Sources: [koch.nim:495-502]()

### Testing with Temporary Compiler

For development, Koch provides a `temp` command that builds a temporary compiler for quick testing:

```nim
proc temp(args: string) =
  # Builds a debug compiler with special flags
  let nimexec = findNim().quoteShell()
  exec(nimexec & " c -d:debug --debugger:native -d:nimBetterRun " & 
       bootArgs & " " & (d / "compiler" / "nim"), 125)
  copyExe(output, finalDest)
```

This creates `bin/nim_temp` optimized for quick iteration during development, with:
- Debug symbols enabled
- Native debugger support
- Faster compilation with lean compiler mode (when applicable)

Sources: [koch.nim:504-534]()

### Test Selection Strategies

```mermaid
graph LR
    Developer["Developer"]
    
    AllTests["Run All Tests<br/>koch tests all"]
    Category["Run Category<br/>koch tests cat stdlib"]
    SingleTest["Run Single Test<br/>testament specific_test.nim"]
    TempCompiler["Test Changes<br/>koch temp"]
    
    Developer --> AllTests
    Developer --> Category
    Developer --> SingleTest
    Developer --> TempCompiler
    
    AllTests -.->|"Full validation"| CI["CI Equivalent"]
    Category -.->|"Targeted testing"| Faster["Faster Iteration"]
    SingleTest -.->|"Unit testing"| Debug["Debugging"]
    TempCompiler -.->|"Quick verification"| Dev["Development"]
```

**Diagram: Test Selection Strategies**

Sources: [koch.nim:495-534]()

## Test File Structure

### Test Annotations

Testament test files use special comments to control test behavior:

```nim
# Example patterns from test files

# Test that should compile and run successfully
# (no special annotation needed)
doAssert v"1.0" < v"1.1"

# Test with specific imports
import compiler/[nimblecmd], sets

# Test with specific pragma
{.deprecated: "use command `nimble install checksums` ...".}
```

Common test patterns include:
- Direct assertions using `doAssert`
- Testing compile-time vs runtime behavior
- Cross-platform compatibility tests (using `when defined(windows)`)
- Runnnable examples with `-r:off` for documentation

Sources: [tests/compiler/tnimblecmd.nim:1-76](), [tests/compiler/tpathutils.nim:1-19](), [lib/std/sha1.nim:19-28]()

### Cross-Platform Testing

Tests often include platform-specific logic:

```nim
when defined(windows):
  let nasty = string(AbsoluteDir(r"C:\Users\..."))
  doAssert nasty.replace('/', '\\') == r"C:\Users\..."
```

This ensures tests validate behavior on all supported platforms (Windows, Linux, macOS, BSD variants).

Sources: [tests/compiler/tpathutils.nim:16-18]()

## Test Results and Reporting

Testament produces test results that include:

1. **Pass/Fail Status**: Whether each test succeeded or failed
2. **Compilation Results**: Whether tests compiled successfully
3. **Output Validation**: Whether test output matches expected results
4. **Performance Metrics**: Execution time for tests (when applicable)
5. **Error Messages**: Detailed failure information for debugging

In CI, these results are aggregated and reported back to the pull request or commit that triggered the workflow.

The test infrastructure exits with a failure code if any test fails, causing the CI pipeline to fail and alert developers to issues.

Sources: [koch.nim:500-502]()

---

# Page: Concurrency and Parallelism

# Concurrency and Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/closureiters.nim](compiler/closureiters.nim)
- [compiler/guards.nim](compiler/guards.nim)
- [compiler/lambdalifting.nim](compiler/lambdalifting.nim)
- [compiler/lowerings.nim](compiler/lowerings.nim)
- [compiler/semparallel.nim](compiler/semparallel.nim)
- [compiler/transf.nim](compiler/transf.nim)
- [lib/impure/rdstdin.nim](lib/impure/rdstdin.nim)
- [lib/posix/posix.nim](lib/posix/posix.nim)
- [lib/pure/asyncdispatch.nim](lib/pure/asyncdispatch.nim)
- [lib/pure/asyncfile.nim](lib/pure/asyncfile.nim)
- [lib/pure/asynchttpserver.nim](lib/pure/asynchttpserver.nim)
- [lib/pure/asyncnet.nim](lib/pure/asyncnet.nim)
- [lib/pure/base64.nim](lib/pure/base64.nim)
- [lib/pure/browsers.nim](lib/pure/browsers.nim)
- [lib/pure/concurrency/threadpool.nim](lib/pure/concurrency/threadpool.nim)
- [lib/pure/dynlib.nim](lib/pure/dynlib.nim)
- [lib/pure/httpclient.nim](lib/pure/httpclient.nim)
- [lib/pure/httpcore.nim](lib/pure/httpcore.nim)
- [lib/pure/nativesockets.nim](lib/pure/nativesockets.nim)
- [lib/pure/net.nim](lib/pure/net.nim)
- [lib/pure/osproc.nim](lib/pure/osproc.nim)
- [lib/pure/terminal.nim](lib/pure/terminal.nim)
- [lib/system/embedded.nim](lib/system/embedded.nim)
- [lib/windows/winlean.nim](lib/windows/winlean.nim)
- [lib/wrappers/openssl.nim](lib/wrappers/openssl.nim)
- [tests/async/hello.txt](tests/async/hello.txt)
- [tests/async/t23602.nim](tests/async/t23602.nim)
- [tests/async/tasyncfile.nim](tests/async/tasyncfile.nim)
- [tests/destructor/tuse_ownedref_after_move.nim](tests/destructor/tuse_ownedref_after_move.nim)
- [tests/iter/titer_issues.nim](tests/iter/titer_issues.nim)
- [tests/iter/tyieldintry.nim](tests/iter/tyieldintry.nim)
- [tests/stdlib/tbase64.nim](tests/stdlib/tbase64.nim)
- [tests/stdlib/thttpclient.nim](tests/stdlib/thttpclient.nim)
- [tests/stdlib/tnetconnect.nim](tests/stdlib/tnetconnect.nim)

</details>



This document describes Nim's approaches to concurrent and parallel programming. Nim provides two main paradigms: asynchronous I/O for single-threaded, event-driven concurrency, and thread-based parallelism for true parallel execution across multiple CPU cores. The async I/O model is ideal for I/O-bound operations and network services, while thread-based parallelism is suited for CPU-bound computations. For asynchronous I/O details, see also [Asynchronous I/O](#3.3).

---

## Asynchronous I/O Architecture

Nim's async I/O system provides single-threaded, non-blocking concurrency through an event loop pattern. The system is built on multiple layers, from low-level OS primitives to high-level async/await syntax.

### Async I/O Stack

```mermaid
graph TB
    subgraph "Application Layer"
        AsyncNet["AsyncSocket<br/>lib/pure/asyncnet.nim<br/>High-level async sockets"]
        AsyncHTTP["AsyncHttpServer<br/>lib/pure/asynchttpserver.nim<br/>HTTP server"]
        AsyncFile["AsyncFile<br/>lib/pure/asyncfile.nim<br/>File operations"]
    end
    
    subgraph "Async Framework Layer"
        AsyncAwait["async/await syntax<br/>Macro transformation<br/>Converts procs to iterators"]
        Future["Future[T]<br/>lib/pure/asyncfutures.nim<br/>Promise-like container"]
    end
    
    subgraph "Event Loop Layer"
        Dispatcher["PDispatcher<br/>lib/pure/asyncdispatch.nim<br/>Event loop orchestrator"]
        Callbacks["Callbacks: Deque[proc]<br/>Pending callback queue"]
        Timers["Timers: HeapQueue<br/>Scheduled timeouts"]
    end
    
    subgraph "Platform Backends"
        Windows["Windows: IOCP<br/>IO Completion Ports<br/>CompletionData callbacks"]
        Linux["Linux: epoll<br/>via selectors module"]
        BSD["BSD/macOS: kqueue<br/>via selectors module"]
        Other["Other: select()<br/>via selectors module"]
    end
    
    subgraph "OS Primitives"
        IOCP["CreateIoCompletionPort<br/>GetQueuedCompletionStatus"]
        Epoll["epoll_create<br/>epoll_wait"]
        Kqueue["kqueue()<br/>kevent()"]
        Select["select()"]
    end
    
    AsyncNet --> AsyncAwait
    AsyncHTTP --> AsyncAwait
    AsyncFile --> AsyncAwait
    
    AsyncAwait --> Future
    Future --> Dispatcher
    
    Dispatcher --> Callbacks
    Dispatcher --> Timers
    
    Dispatcher --> Windows
    Dispatcher --> Linux
    Dispatcher --> BSD
    Dispatcher --> Other
    
    Windows --> IOCP
    Linux --> Epoll
    BSD --> Kqueue
    Other --> Select
```

**Sources:** [lib/pure/asyncdispatch.nim:10-28](), [lib/pure/asyncnet.nim:14-46](), [lib/pure/asyncdispatch.nim:244-247](), [lib/pure/asyncdispatch.nim:304-370]()

### Event Loop Operation

The async dispatcher implements a proactor pattern where operations are initiated, and futures are completed when the operation finishes. The `runOnce` function drives the event loop.

```mermaid
graph TB
    Start["runOnce(timeout)"]
    ProcessTimers["processTimers()<br/>Complete expired futures"]
    AdjustTimeout["adjustTimeout()<br/>Calculate poll timeout"]
    PollOS["Poll OS backend<br/>Windows: GetQueuedCompletionStatus<br/>Unix: epoll_wait/kevent/select"]
    HandleCompletion["Handle completed I/O<br/>Execute CompletionData.cb<br/>or update selector state"]
    ProcessCallbacks["processPendingCallbacks()<br/>Execute queued callbacks"]
    Complete["Return: bool<br/>true if work done"]
    
    Start --> ProcessTimers
    ProcessTimers --> AdjustTimeout
    AdjustTimeout --> PollOS
    PollOS --> HandleCompletion
    HandleCompletion --> ProcessTimers
    ProcessTimers --> ProcessCallbacks
    ProcessCallbacks --> Complete
```

**Sources:** [lib/pure/asyncdispatch.nim:249-264](), [lib/pure/asyncdispatch.nim:266-270](), [lib/pure/asyncdispatch.nim:395-457]()

### Future Type and Callbacks

The `Future[T]` type represents a value that will be available in the future. Futures can have callbacks attached that execute upon completion.

| Component | Type | Description | Location |
|-----------|------|-------------|----------|
| `Future[T]` | Generic type | Container for future value | `lib/pure/asyncfutures.nim` |
| `callback` | `proc()` | Executed on completion | Future field |
| `finished` | `bool` | Completion status | Future field |
| `error` | `ref Exception` | Error if failed | Future field |
| `complete()` | Proc | Mark future complete | `asyncfutures.nim` |
| `fail()` | Proc | Mark future failed | `asyncfutures.nim` |
| `addCallback()` | Proc | Attach completion handler | `asyncfutures.nim` |

**Sources:** [lib/pure/asyncdispatch.nim:21-32]()

### Windows IOCP Implementation

On Windows, the async system uses IO Completion Ports for efficient I/O multiplexing.

```mermaid
graph TB
    subgraph "Dispatcher State"
        PDispatcher["PDispatcher<br/>ioPort: Handle<br/>handles: HashSet[AsyncFD]"]
    end
    
    subgraph "I/O Operation"
        StartOp["Start async operation<br/>e.g., recv(socket, size)"]
        CreateCustom["newCustom()<br/>Allocate CustomRef<br/>GC_ref()")
        FillData["Fill CompletionData<br/>fd: AsyncFD<br/>cb: completion callback"]
        CallWinAPI["Call Windows API<br/>WSARecv/WSASend/AcceptEx<br/>Pass OVERLAPPED"]
    end
    
    subgraph "Completion"
        IOCPQueue["IOCP Queue<br/>Kernel completes I/O"]
        GetQueued["GetQueuedCompletionStatus<br/>Retrieves CustomRef"]
        ExecCallback["Execute CompletionData.cb<br/>Complete Future"]
        Dispose["Dispose environment<br/>GC_unref if needed"]
    end
    
    PDispatcher --> StartOp
    StartOp --> CreateCustom
    CreateCustom --> FillData
    FillData --> CallWinAPI
    CallWinAPI --> IOCPQueue
    IOCPQueue --> GetQueued
    GetQueued --> ExecCallback
    ExecCallback --> Dispose
```

**Sources:** [lib/pure/asyncdispatch.nim:306-353](), [lib/pure/asyncdispatch.nim:487-493](), [lib/pure/asyncdispatch.nim:494-565](), [lib/pure/asyncdispatch.nim:395-457]()

### Async Networking Example

The `AsyncSocket` type provides high-level async networking built on the dispatcher.

```mermaid
graph LR
    subgraph "Socket Creation"
        NewSocket["newAsyncSocket()<br/>Creates AsyncFD<br/>Registers with dispatcher"]
    end
    
    subgraph "Operations"
        Connect["connect(host, port)<br/>Returns Future[void]"]
        Send["send(data)<br/>Returns Future[void]"]
        Recv["recv(size)<br/>Returns Future[string]"]
        Accept["accept()<br/>Returns Future[AsyncSocket]"]
    end
    
    subgraph "Buffering"
        Buffer["Internal buffer<br/>BufferSize = 4000 bytes<br/>For efficiency"]
    end
    
    subgraph "SSL Support"
        SSL["SSL/TLS<br/>wrapSocket(ctx, socket)<br/>-d:ssl flag required"]
    end
    
    NewSocket --> Connect
    NewSocket --> Send
    NewSocket --> Recv
    NewSocket --> Accept
    
    Recv --> Buffer
    SSL -.optional.-> NewSocket
```

**Sources:** [lib/pure/asyncnet.nim:115-136](), [lib/pure/asyncnet.nim:137-178](), [lib/pure/net.nim:153-154]()

---

## Thread-Based Parallelism

Nim's thread-based parallelism uses the `threadpool` module (deprecated) and compiler support for `spawn` and `parallel` statements. This enables true parallel execution on multiple CPU cores.

### Thread Pool Architecture

```mermaid
graph TB
    subgraph "API Layer"
        Spawn["spawn expr<br/>Creates task"]
        Parallel["parallel:<br/>  for i in 0..N:<br/>    spawn task(i)<br/>Parallel loop"]
    end
    
    subgraph "Compiler Transformations"
        SemParallel["semparallel.nim<br/>Semantic analysis<br/>Data race detection"]
        LambdaLift["lambdalifting.nim<br/>Closure creation<br/>Environment capture"]
        Transform["transf.nim<br/>AST transformation"]
    end
    
    subgraph "Runtime Thread Pool"
        Pool["Thread Pool<br/>Worker threads<br/>Task queue"]
        Workers["Worker Thread Array<br/>Count = countProcessors()"]
        Queue["Task Queue<br/>Pending FlowVars"]
    end
    
    subgraph "Synchronization"
        FlowVar["FlowVar[T]<br/>Future-like result holder"]
        Barrier["Barrier<br/>Thread synchronization<br/>entered/left counters"]
        Semaphore["Semaphore<br/>Cond + Lock + counter"]
    end
    
    Spawn --> SemParallel
    Parallel --> SemParallel
    
    SemParallel --> LambdaLift
    LambdaLift --> Transform
    
    Transform --> Pool
    Pool --> Workers
    Pool --> Queue
    
    Spawn -.result.-> FlowVar
    Parallel --> Barrier
    Barrier --> Semaphore
```

**Sources:** [lib/pure/concurrency/threadpool.nim:1-26](), [lib/pure/concurrency/threadpool.nim:32-58](), [lib/pure/concurrency/threadpool.nim:62-67](), [compiler/semparallel.nim:1-9]()

### Spawn Statement Execution Flow

The `spawn` statement creates a task that executes on a worker thread.

```mermaid
graph TB
    SpawnExpr["spawn computeHeavyTask(arg)"]
    CreateTask["Create task descriptor<br/>Capture arguments<br/>Store in closure"]
    Enqueue["Enqueue to thread pool<br/>Add to task queue"]
    Schedule["Thread pool scheduler<br/>Assigns to worker"]
    Execute["Worker thread executes<br/>Calls task procedure"]
    StoreResult["Store result in FlowVar"]
    Signal["Signal completion<br/>Update FlowVar state"]
    Await["^result or sync()<br/>Blocks until complete"]
    
    SpawnExpr --> CreateTask
    CreateTask --> Enqueue
    Enqueue --> Schedule
    Schedule --> Execute
    Execute --> StoreResult
    StoreResult --> Signal
    Signal --> Await
```

**Sources:** [lib/pure/concurrency/threadpool.nim:12]()

### Parallel Statement and Barriers

The `parallel` statement executes iterations in parallel and synchronizes at the end.

```mermaid
graph TB
    ParallelBlock["parallel:<br/>  for i in 0..N:<br/>    spawn work(i)"]
    
    InitBarrier["Initialize Barrier<br/>entered = 0<br/>left = 0<br/>interest = true"]
    
    SpawnTasks["Spawn N tasks<br/>Each calls barrierEnter"]
    
    BarrierEnter["barrierEnter(barrier)<br/>Increment entered counter"]
    
    ExecuteTask["Execute task body<br/>work(i)"]
    
    BarrierLeave["barrierLeave(barrier)<br/>Decrement left counter<br/>Signal if last"]
    
    MasterWait["Master thread<br/>blockUntil(barrier.cv)<br/>Waits for all tasks"]
    
    AllDone["All tasks complete<br/>Continue execution"]
    
    ParallelBlock --> InitBarrier
    InitBarrier --> SpawnTasks
    SpawnTasks --> BarrierEnter
    BarrierEnter --> ExecuteTask
    ExecuteTask --> BarrierLeave
    BarrierLeave --> MasterWait
    MasterWait --> AllDone
```

**Sources:** [lib/pure/concurrency/threadpool.nim:62-67](), [lib/pure/concurrency/threadpool.nim:68-73]()

### Parallel Safety Analysis

The compiler performs semantic analysis to ensure thread safety in `parallel` blocks.

| Check | Purpose | Error Condition | Location |
|-------|---------|-----------------|----------|
| Disjoint access | Prevent data races | Multiple threads write same variable | `semparallel.nim` |
| No captured vars | Avoid shared state | Closure captures mutable outer var | `semparallel.nim` |
| Guard detection | Ensure proper locking | Access without guard check | `guards.nim` |
| Effect tracking | Track side effects | Non-gcsafe proc in parallel | `sempass2.nim` |
| No global mutation | Prevent races on globals | Write to global in parallel | `semparallel.nim` |

**Sources:** [compiler/semparallel.nim:1-9](), [compiler/guards.nim:1-11]()

### Closure Transformation for Spawn

When `spawn` captures variables, lambda lifting creates a closure environment.

```mermaid
graph TB
    subgraph "Original Code"
        Original["proc outer() =<br/>  var x = 5<br/>  spawn inner(x)"]
    end
    
    subgraph "Transformed Code"
        Transformed["proc outer() =<br/>  var env: ref Env<br/>  new(env)<br/>  env.x = 5<br/>  spawn innerLifted(env)"]
        EnvType["type Env = object<br/>  x: int"]
        Lifted["proc innerLifted(env: ref Env) =<br/>  use env.x"]
    end
    
    subgraph "Compiler Passes"
        Detect["Lambda lifting detection<br/>Find captured vars"]
        CreateEnv["Create environment type<br/>Add fields for each capture"]
        Transform["Transform proc<br/>Add env parameter<br/>Replace var refs"]
    end
    
    Original --> Detect
    Detect --> CreateEnv
    CreateEnv --> Transform
    Transform --> Transformed
    Transform --> EnvType
    Transform --> Lifted
```

**Sources:** [compiler/lambdalifting.nim:23-109](), [compiler/lambdalifting.nim:151-156](), [compiler/lambdalifting.nim:219-232]()

---

## Async vs Threads: Comparison

The choice between async I/O and thread-based parallelism depends on the workload characteristics.

### Decision Matrix

| Factor | Async I/O | Thread-Based |
|--------|-----------|--------------|
| **Concurrency Model** | Cooperative, event-driven | Preemptive, parallel |
| **Thread Count** | Single-threaded | Multi-threaded |
| **CPU Utilization** | Single core | Multiple cores |
| **Best For** | I/O-bound operations | CPU-bound computations |
| **Overhead** | Low (callback switching) | Higher (thread context switches) |
| **Memory** | Lighter (shared stack) | Heavier (per-thread stacks) |
| **Coordination** | Implicit (no races) | Explicit (locks, atomics) |
| **Blocking** | Non-blocking only | Can block threads |
| **Scalability** | 1000s of concurrent ops | Limited by CPU cores |
| **Debugging** | Easier (single thread) | Harder (races, deadlocks) |

**Sources:** [lib/pure/asyncdispatch.nim:1-28](), [lib/pure/concurrency/threadpool.nim:10-20]()

### Use Case Guidelines

```mermaid
graph TB
    Start["Workload Analysis"]
    
    IOBound{"I/O-bound?<br/>Network, Files, DB"}
    CPUBound{"CPU-bound?<br/>Computation, Processing"}
    
    ManyConns{"Many concurrent<br/>connections?<br/>(>100)"}
    Blocking{"Operations<br/>must block?"}
    
    UseAsync["Use Async I/O<br/>asyncdispatch<br/>asyncnet"]
    
    Cores{"Need multiple<br/>CPU cores?"}
    
    UseThreads["Use Thread Pool<br/>spawn<br/>parallel"]
    
    UseSerial["Use serial<br/>execution"]
    
    Start --> IOBound
    Start --> CPUBound
    
    IOBound -->|Yes| ManyConns
    ManyConns -->|Yes| UseAsync
    ManyConns -->|No| Blocking
    Blocking -->|Yes| UseThreads
    Blocking -->|No| UseAsync
    
    CPUBound -->|Yes| Cores
    Cores -->|Yes| UseThreads
    Cores -->|No| UseSerial
```

**Sources:** [lib/pure/asyncdispatch.nim:10-28](), [lib/pure/concurrency/threadpool.nim:12]()

### Integration Example: Hybrid Approach

Nim allows combining both paradigms: async I/O for network operations with thread pool for CPU-intensive tasks.

```mermaid
graph LR
    subgraph "Main Async Thread"
        AsyncServer["AsyncHttpServer<br/>Accept connections<br/>Handle I/O"]
        AsyncReq["Async request handler<br/>Parse request"]
    end
    
    subgraph "Worker Thread Pool"
        Spawn["spawn heavyComputation(data)"]
        Compute["CPU-intensive work<br/>Image processing<br/>Data analysis"]
        Result["FlowVar[Result]"]
    end
    
    subgraph "Response"
        AwaitResult["await toAsync(flowVar)<br/>Bridge threads to async"]
        SendResponse["Send HTTP response<br/>Async write"]
    end
    
    AsyncServer --> AsyncReq
    AsyncReq --> Spawn
    Spawn --> Compute
    Compute --> Result
    Result --> AwaitResult
    AwaitResult --> SendResponse
    SendResponse --> AsyncServer
```

**Sources:** [lib/pure/asynchttpserver.nim:17-40](), [lib/pure/concurrency/threadpool.nim:12]()

---

## Implementation Details

### Async Transformation

The `async` macro transforms procedures into closure iterators that can be suspended and resumed.

**Sources:** [lib/pure/asyncdispatch.nim:67-99](), [compiler/closureiters.nim:1-60]()

### CallSoon Mechanism

The `callSoon` procedure schedules callbacks to execute on the next event loop iteration.

**Sources:** [lib/pure/asyncdispatch.nim:286-292](), [lib/pure/asyncdispatch.nim:266-270]()

### Platform-Specific Notes

| Platform | Backend | Notes | Files |
|----------|---------|-------|-------|
| **Windows** | IOCP | Uses `GetQueuedCompletionStatus`, `CompletionData` callbacks | `asyncdispatch.nim:304-457` |
| **Linux** | epoll | Via `selectors` module, edge-triggered mode | `asyncdispatch.nim` (Unix path) |
| **BSD/macOS** | kqueue | Via `selectors` module, efficient event notification | `asyncdispatch.nim` (Unix path) |
| **Others** | select | Fallback, limited to 1024 FDs | `asyncdispatch.nim` (Unix path) |

**Sources:** [lib/pure/asyncdispatch.nim:304-370](), [lib/pure/asyncdispatch.nim:18-19]()

### Closure Iterator State Machine

Closure iterators (used by async procs) are transformed into state machines with explicit state tracking.

**Sources:** [compiler/closureiters.nim:14-37](), [compiler/lambdalifting.nim:134-156]()

### GC Safety in Parallel Code

Thread-based parallelism requires `gcsafe` procedures to prevent race conditions on GC heap.

**Sources:** [compiler/semparallel.nim:1-9](), [lib/pure/concurrency/threadpool.nim:22-23]()

---

# Page: Thread Pool and Spawn

# Threading and Spawn

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/closureiters.nim](compiler/closureiters.nim)
- [compiler/guards.nim](compiler/guards.nim)
- [compiler/lambdalifting.nim](compiler/lambdalifting.nim)
- [compiler/lowerings.nim](compiler/lowerings.nim)
- [compiler/semparallel.nim](compiler/semparallel.nim)
- [compiler/transf.nim](compiler/transf.nim)
- [lib/pure/concurrency/threadpool.nim](lib/pure/concurrency/threadpool.nim)
- [lib/system/embedded.nim](lib/system/embedded.nim)
- [tests/async/t23602.nim](tests/async/t23602.nim)
- [tests/destructor/tuse_ownedref_after_move.nim](tests/destructor/tuse_ownedref_after_move.nim)
- [tests/iter/titer_issues.nim](tests/iter/titer_issues.nim)
- [tests/iter/tyieldintry.nim](tests/iter/tyieldintry.nim)

</details>



This page documents Nim's threading model and spawn mechanism for parallel execution. It explains how these features work internally, their usage patterns, and important safety considerations. For information about asynchronous programming, see [Async vs Parallel](#5.2).

## Overview of Threading and Spawn in Nim

Nim provides a thread pool-based model for parallel programming through the `spawn` statement and `parallel` block construct. These features allow developers to execute code concurrently across multiple threads with relatively high-level abstractions.

```mermaid
graph TD
    subgraph "Nim Concurrency Components"
        ThreadPool["Thread Pool System"]
        SpawnMech["Spawn Mechanism"]
        ParallelStmt["Parallel Statement"]
        FlowVar["FlowVar (Result Type)"]
        
        ThreadPool --> SpawnMech
        ThreadPool --> ParallelStmt
        SpawnMech --> FlowVar
        ParallelStmt --> SpawnMech
    end
    
    subgraph "User Interface"
        UserCode["User Code"]
        UserCode --> |"parallel { ... }"| ParallelStmt
        UserCode --> |"spawn func()"| SpawnMech
        UserCode --> |"^flowVar"| FlowVar
    end
```

Sources:
- [lib/pure/concurrency/threadpool.nim]

## Thread Pool Architecture

The foundation of Nim's threading system is a managed thread pool that handles worker thread creation, task distribution, and synchronization.

```mermaid
graph TD
    subgraph "Thread Pool Implementation"
        ThreadPool["Thread Pool"]
        WorkerThreads["Worker Threads (Dynamic Count)"]
        TaskQueue["Task Distribution"]
        SyncPrims["Synchronization Primitives"]
        
        ThreadPool --> WorkerThreads
        ThreadPool --> TaskQueue
        ThreadPool --> SyncPrims
        
        WorkerThreads --> |"signal/wait"| SyncPrims
        TaskQueue --> |"assigns to"| WorkerThreads
    end
    
    subgraph "Configuration"
        MaxSize["MaxThreadPoolSize (256)"]
        MinSize["MinPoolSize (4)"]
        CPUCount["CPU Count Detection"]
        
        MaxSize --> ThreadPool
        MinSize --> ThreadPool
        CPUCount --> ThreadPool
    end
```

The thread pool dynamically manages worker threads based on demand, with configurable minimum and maximum sizes. By default, the pool initializes with a number of threads equal to the detected CPU cores (up to the maximum).

### Key Thread Pool Components

| Component | Purpose |
|-----------|---------|
| `Worker` | Structure that holds task data and synchronization primitives for a worker thread |
| `ToFreeQueue` | Queue for objects that need to be freed after task completion |
| `Semaphore` | Custom synchronization primitive using condition variables |
| `Barrier` | Synchronization barrier for managing thread coordination |

Sources:
- [lib/pure/concurrency/threadpool.nim:32-116]
- [lib/pure/concurrency/threadpool.nim:393-427]

## The Spawn Mechanism

The `spawn` statement is the primary way to execute code in parallel:

```nim
let result = spawn someFunction(arg1, arg2)
echo ^result  # Wait for and retrieve the result
```

### How Spawn Works

```mermaid
sequenceDiagram
    participant User as User Code
    participant Spawn as spawn statement
    participant Pool as ThreadPool
    participant Worker as Worker Thread
    participant FV as FlowVar
    
    User->>Spawn: spawn function(args)
    Spawn->>Pool: nimSpawn3(function, args)
    Pool->>Worker: selectWorker(function, args)
    Worker->>Worker: signal(taskArrived)
    Worker->>Pool: blockUntil(taskStarted)
    Pool->>User: Return FlowVar
    Worker->>Worker: Execute function
    Worker->>FV: Store result
    User->>FV: Get result (^)
    FV->>User: Return result value
```

When a function is spawned:

1. The compiler transforms the `spawn` statement into a call to `nimSpawn3`
2. `nimSpawn3` selects an available worker thread (or creates one if needed)
3. The task (function pointer and arguments) is passed to the worker thread
4. A `FlowVar` is returned immediately to the caller
5. The worker thread executes the function and stores the result in the `FlowVar`
6. The caller can retrieve the result using the `^` operator, which blocks if necessary

### FlowVar Type

A `FlowVar[T]` is a handle to a value that will be computed in parallel. It provides synchronization mechanisms to safely access the result.

```mermaid
graph TD
    subgraph "FlowVar Structure"
        FV["FlowVar[T]"]
        FVB["FlowVarBase"]
        Data["Data (T)"]
        Ready["Ready Flag"]
        CV["Condition Variable"]
        
        FV --> FVB
        FVB --> Ready
        FVB --> CV
        FVB --> Data
    end
    
    GetResult["^flowVar"] --> CheckReady["Check Ready Flag"]
    CheckReady --> |"Not Ready"| Wait["blockUntil()"]
    CheckReady --> |"Ready"| Return["Return Data"]
    Wait --> |"When signaled"| Return
```

Key operations on FlowVars:
- `^flowVar` - Block until the result is available and return it
- `flowVar.awaitAndThen(proc(x: T))` - Block until available, then call the provided procedure with the result
- `isReady(flowVar)` - Check if the result is available without blocking

Sources:
- [lib/pure/concurrency/threadpool.nim:102-119]
- [lib/pure/concurrency/threadpool.nim:142-150]
- [lib/pure/concurrency/threadpool.nim:236-252]
- [lib/pure/concurrency/threadpool.nim:263-270]

## The Parallel Statement

The `parallel` statement provides a block-level construct for parallel execution:

```nim
parallel:
  for i in 0..9:
    spawn someFunction(i)
```

### Semantic Checking and Safety

The `parallel` statement undergoes extensive semantic checking to ensure thread safety:

```mermaid
graph TD
    subgraph "Parallel Block Processing"
        ParallelBlock["parallel { ... }"]
        CheckVars["Check Variable Usage"]
        CheckSlices["Analyze Array Slices"]
        CheckDisjoint["Prove Slices Disjoint"]
        Transform["Transform to Thread Pool Calls"]
        InsertSync["Insert sync() at End"]
        
        ParallelBlock --> CheckVars
        CheckVars --> CheckSlices
        CheckSlices --> CheckDisjoint
        CheckDisjoint --> Transform
        Transform --> InsertSync
    end
```

The compiler performs several key safety checks:

1. Variables captured by spawned functions are analyzed for thread safety
2. Array slices are checked to ensure they don't overlap (disjoint slices)
3. Variable modifications are tracked to prevent race conditions
4. A `sync()` call is implicitly inserted at the end of the parallel block

Sources:
- [compiler/semparallel.nim:78-127]
- [compiler/semparallel.nim:207-257]
- [compiler/semparallel.nim:484-490]

## Implementation Details

### Lambda Lifting and Closures

For functions that capture variables from their environment (closures), Nim performs lambda lifting to ensure they work correctly when spawned:

```mermaid
graph TD
    subgraph "Closure Handling"
        Closure["Closure Function"]
        Detect["Detect Captured Variables"]
        Create["Create Environment Object"]
        Transform["Transform to Explicit Param"]
        LiftedFn["Lifted Function"]
        
        Closure --> Detect
        Detect --> Create
        Create --> Transform
        Transform --> LiftedFn
    end
```

The compiler:
1. Identifies variables captured by the closure
2. Creates an environment object to hold these variables
3. Transforms the function to take this environment as an explicit parameter
4. Handles copying or sharing of the environment as appropriate

Sources:
- [compiler/lambdalifting.nim:155-227]
- [compiler/lambdalifting.nim:412-507]

### Deep Copying of Complex Data

When values are passed between threads via `spawn`, they may need to be deep-copied to avoid sharing mutable state:

```nim
proc `=deepCopy`[T](b: ref Bar[T]): ref Bar[T] =
  result.new
  result.x = b.x
  when T is int:
    echo "called deepCopy for int"
  else:
    echo "called deepCopy for something else"
```

For custom types, you can define a `=deepCopy` operator to control how values are copied between threads.

Sources:
- [tests/parallel/tdeepcopy2.nim:11-24]

## Usage Patterns

### Basic Spawning

Simple tasks can be spawned directly:

```nim
let result = spawn someFunction(arg1, arg2)
echo ^result  # Blocks until result is available
```

### Parallel For Loops

The most common pattern is spawning tasks in a parallel for loop:

```nim
parallel:
  for i in 0..high(data):
    spawn processItem(data[i])
```

### Working with Multiple FlowVars

You can wait for any of multiple tasks to complete:

```nim
var tasks: seq[FlowVarBase] = @[]
for i in 0..high(data):
  tasks.add spawn processItem(data[i])

var index = blockUntilAny(tasks)
while index != -1:
  # Process completed task at index
  let result = ^cast[FlowVar[ResultType]](tasks[index])
  tasks.del(index)
  index = blockUntilAny(tasks)
```

### Using awaitAndThen

The `awaitAndThen` procedure allows processing results without copying:

```nim
let result = spawn expensiveComputation()
result.awaitAndThen(proc(x: ResultType) = 
  # Process x directly without copying
  echo "Result: ", x
)
```

Sources:
- [tests/parallel/tconvexhull.nim:46-51]
- [tests/parallel/twaitany.nim:16-27]
- [lib/pure/concurrency/threadpool.nim:236-252]

## Limitations and Best Practices

### Thread Safety Considerations

- Ensure data shared between threads is either immutable or properly synchronized
- Be cautious with global variables and thread-local storage
- Use `FlowVar` for returning results rather than modifying shared variables

### Memory Management

- Objects passed between threads are deep-copied by default
- Define custom `=deepCopy` operators for complex data structures
- Be aware of potential performance costs of deep copies

### Performance Guidelines

- Use `setMinPoolSize` and `setMaxPoolSize` to control thread pool size
- Consider using `pinnedSpawn` for tasks that should always run on a specific thread
- Use `spawnX` to only spawn if a CPU core is available, otherwise execute immediately
- The `sync()` procedure waits for all spawned tasks to complete

Sources:
- [lib/pure/concurrency/threadpool.nim:403-415]
- [lib/pure/concurrency/threadpool.nim:464-472]
- [lib/pure/concurrency/threadpool.nim:473-483]
- [lib/pure/concurrency/threadpool.nim:593-606]

## Internal Implementation

Underneath the high-level interface, the `spawn` statement is translated to calls to specialized internal procedures:

- `nimSpawn3` - Regular spawn implementation
- `nimSpawn4` - Pinned spawn implementation (for specific thread IDs)

The thread pool dynamically adjusts its size based on workload, with worker threads created and terminated as needed.

Sources:
- [lib/pure/concurrency/threadpool.nim:498-576]
- [lib/pure/concurrency/threadpool.nim:582-591]

---

# Page: Async vs Threads

# Async vs Threads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/closureiters.nim](compiler/closureiters.nim)
- [compiler/guards.nim](compiler/guards.nim)
- [compiler/lambdalifting.nim](compiler/lambdalifting.nim)
- [compiler/lowerings.nim](compiler/lowerings.nim)
- [compiler/semparallel.nim](compiler/semparallel.nim)
- [compiler/transf.nim](compiler/transf.nim)
- [lib/impure/rdstdin.nim](lib/impure/rdstdin.nim)
- [lib/posix/posix.nim](lib/posix/posix.nim)
- [lib/pure/asyncdispatch.nim](lib/pure/asyncdispatch.nim)
- [lib/pure/asyncfile.nim](lib/pure/asyncfile.nim)
- [lib/pure/asynchttpserver.nim](lib/pure/asynchttpserver.nim)
- [lib/pure/asyncnet.nim](lib/pure/asyncnet.nim)
- [lib/pure/base64.nim](lib/pure/base64.nim)
- [lib/pure/browsers.nim](lib/pure/browsers.nim)
- [lib/pure/concurrency/threadpool.nim](lib/pure/concurrency/threadpool.nim)
- [lib/pure/dynlib.nim](lib/pure/dynlib.nim)
- [lib/pure/httpclient.nim](lib/pure/httpclient.nim)
- [lib/pure/httpcore.nim](lib/pure/httpcore.nim)
- [lib/pure/nativesockets.nim](lib/pure/nativesockets.nim)
- [lib/pure/net.nim](lib/pure/net.nim)
- [lib/pure/osproc.nim](lib/pure/osproc.nim)
- [lib/pure/terminal.nim](lib/pure/terminal.nim)
- [lib/system/embedded.nim](lib/system/embedded.nim)
- [lib/windows/winlean.nim](lib/windows/winlean.nim)
- [lib/wrappers/openssl.nim](lib/wrappers/openssl.nim)
- [tests/async/hello.txt](tests/async/hello.txt)
- [tests/async/t23602.nim](tests/async/t23602.nim)
- [tests/async/tasyncfile.nim](tests/async/tasyncfile.nim)
- [tests/destructor/tuse_ownedref_after_move.nim](tests/destructor/tuse_ownedref_after_move.nim)
- [tests/iter/titer_issues.nim](tests/iter/titer_issues.nim)
- [tests/iter/tyieldintry.nim](tests/iter/tyieldintry.nim)
- [tests/stdlib/tbase64.nim](tests/stdlib/tbase64.nim)
- [tests/stdlib/thttpclient.nim](tests/stdlib/thttpclient.nim)
- [tests/stdlib/tnetconnect.nim](tests/stdlib/tnetconnect.nim)

</details>



## Purpose and Scope

This page compares Nim's two primary approaches to concurrency: asynchronous I/O (async/await) and thread-based parallelism (parallel/spawn). It explains the fundamental differences between these models, their implementation mechanisms, and guidelines for choosing between them. 

For details on the async I/O framework itself, see [Asynchronous I/O](#3.3). For thread pool implementation details, see [Thread Pool and Spawn](#5.1).

## Overview of Concurrency Models

Nim provides two distinct concurrency models that serve different purposes:

| Aspect | Async I/O | Thread-based Parallelism |
|--------|-----------|-------------------------|
| **Threading** | Single-threaded | Multi-threaded |
| **Execution Model** | Non-blocking, cooperative | Blocking or non-blocking |
| **Primary Use Case** | I/O-bound operations | CPU-bound operations |
| **Compilation Flag** | None required | `--threads:on` required |
| **Key Modules** | `asyncdispatch`, `asyncnet` | `threadpool` |
| **Syntax** | `async`/`await` | `spawn`, `parallel` |
| **Overhead** | Low (no thread creation) | Higher (thread management) |
| **Shared State** | Direct access (single thread) | Requires synchronization primitives |

**Sources**: [lib/pure/asyncdispatch.nim:1-228](), [lib/pure/concurrency/threadpool.nim:1-30]()

## Asynchronous I/O Model

### Architecture

```mermaid
graph TB
    UserCode["User Async Code<br/>async/await syntax"]
    Future["Future[T]<br/>asyncfutures"]
    EventLoop["Event Loop<br/>PDispatcher<br/>asyncdispatch.poll()"]
    Selector["Platform Selector"]
    
    subgraph "Platform Implementations"
        WindowsIOCP["Windows:<br/>IO Completion Ports<br/>GetQueuedCompletionStatus"]
        LinuxEpoll["Linux: epoll"]
        BSDKqueue["BSD/macOS: kqueue"]
        UnixSelect["Fallback: select()"]
    end
    
    subgraph "Async Operations"
        AsyncNet["AsyncSocket<br/>asyncnet.recv/send"]
        AsyncFile["AsyncFile<br/>asyncfile.read/write"]
        AsyncHTTP["AsyncHttpServer<br/>asynchttpserver"]
    end
    
    UserCode --> Future
    Future --> EventLoop
    EventLoop --> Selector
    
    Selector --> WindowsIOCP
    Selector --> LinuxEpoll
    Selector --> BSDKqueue
    Selector --> UnixSelect
    
    AsyncNet --> EventLoop
    AsyncFile --> EventLoop
    AsyncHTTP --> EventLoop
    
    EventLoop --> |"completes"| Future
    Future --> |"resumes"| UserCode
```

**Architecture Diagram: Async I/O Stack**

The async model is single-threaded and uses an event loop to multiplex I/O operations. The `PDispatcher` object maintains timers and callbacks, while platform-specific mechanisms handle the actual I/O notifications.

**Sources**: [lib/pure/asyncdispatch.nim:10-38](), [lib/pure/asyncdispatch.nim:244-283]()

### How Async Works

The async/await mechanism is implemented through **closure iterator transformation**:

1. **Async procedures are transformed into closure iterators** by the compiler
2. **Each `await` point becomes a `yield` statement** in the iterator
3. **The closure iterator is split into a state machine** with one state per yield point
4. **The event loop resumes the iterator** when the awaited Future completes

```mermaid
graph LR
    subgraph "Source Code"
        AsyncProc["proc fetch() {.async.} =<br/>let data = await socket.recv(100)<br/>echo data"]
    end
    
    subgraph "Compiler Transformation"
        ClosureIter["Closure Iterator:<br/>state machine with<br/>yield points"]
        LambdaLift["Lambda Lifting:<br/>create environment<br/>object for captured vars"]
    end
    
    subgraph "Runtime"
        StateMachine["State Machine Execution:<br/>case :state<br/>of 0: initiate recv<br/>of 1: process data"]
        EventLoop2["Event Loop:<br/>resume iterator when<br/>Future completes"]
    end
    
    AsyncProc --> ClosureIter
    ClosureIter --> LambdaLift
    LambdaLift --> StateMachine
    StateMachine --> EventLoop2
    EventLoop2 --> |"next iteration"| StateMachine
```

**Diagram: Async Procedure Transformation**

**Sources**: [compiler/closureiters.nim:1-60](), [compiler/lambdalifting.nim:1-121](), [compiler/transf.nim:1-39]()

### Key Async Components

#### Future Type

The `Future[T]` type represents a value that will be available in the future. It can be in three states:
- **Pending**: The operation has not completed
- **Completed**: The operation succeeded, value is available
- **Failed**: The operation raised an exception

**Sources**: [lib/pure/asyncdispatch.nim:21-41]()

#### Event Loop Operations

The `PDispatcher` maintains:
- **Timers**: Heap queue of scheduled futures with `MonoTime` deadlines
- **Callbacks**: Deque of procedures to execute on next iteration
- **Platform-specific handles**: IOCP handles (Windows) or file descriptors (Unix)

```mermaid
graph TB
    RunOnce["runOnce(timeout: int)"]
    ProcessTimers["processTimers()<br/>Check expired timers"]
    PollIO["Platform Poll:<br/>GetQueuedCompletionStatus (Win)<br/>epoll/kqueue (Unix)"]
    ProcessCallbacks["processPendingCallbacks()<br/>Execute queued callbacks"]
    
    RunOnce --> ProcessTimers
    ProcessTimers --> PollIO
    PollIO --> ProcessCallbacks
    ProcessCallbacks --> |"Complete Futures"| FutureComplete["Future.complete()"]
    FutureComplete --> |"Trigger callbacks"| ResumeProc["Resume async proc"]
```

**Diagram: Event Loop Iteration**

**Sources**: [lib/pure/asyncdispatch.nim:249-283](), [lib/pure/asyncdispatch.nim:395-457]()

### When to Use Async

Use async I/O when:
- **I/O-bound operations dominate**: Network requests, file operations, database queries
- **High concurrency needed**: Handling many simultaneous connections (e.g., web server)
- **Low memory overhead required**: No thread stacks needed
- **Operations are naturally asynchronous**: Waiting for external events

**Limitations**:
- Cannot use blocking operations (blocks entire event loop)
- No true parallelism (single thread, CPU-bound work blocks other tasks)
- Effect system not supported for async procs
- Mutable parameters (`var`) not supported in async procs

**Sources**: [lib/pure/asyncdispatch.nim:67-118](), [lib/pure/asyncdispatch.nim:195-200]()

## Thread-based Parallelism

### Architecture

```mermaid
graph TB
    UserCode["User Code with<br/>spawn/parallel"]
    Threadpool["Thread Pool<br/>Worker Threads"]
    
    subgraph "Threadpool Components"
        Master["Master Thread"]
        Workers["Worker Thread Array<br/>Thread[WorkerProc]"]
        TaskQueue["Task Queue<br/>FlowVar channel"]
        Barrier["Barrier<br/>Synchronization"]
    end
    
    subgraph "Worker Thread"
        WorkerProc["Worker Proc:<br/>Loop waiting for tasks"]
        Execute["Execute Task"]
        StoreResult["Store result in<br/>FlowVar"]
    end
    
    UserCode --> |"spawn task()"| Threadpool
    Threadpool --> TaskQueue
    TaskQueue --> Workers
    Workers --> WorkerProc
    WorkerProc --> Execute
    Execute --> StoreResult
    StoreResult --> |"signal completion"| Master
```

**Diagram: Thread Pool Architecture**

Thread-based parallelism uses a pool of OS threads to execute tasks in parallel. Each thread runs independently and can utilize a separate CPU core.

**Sources**: [lib/pure/concurrency/threadpool.nim:1-72]()

### How Threads Work

#### Spawn Statement

`spawn` creates a new task and returns a `FlowVar[T]` that will eventually contain the result:

```
let fv = spawn expensiveComputation()
# ... do other work ...
let result = ^fv  # Block until result is ready
```

The spawned task is:
1. **Analyzed for safe parallelism** by `semparallel.nim`
2. **Captured variables are checked** for thread safety
3. **Task is enqueued** to the thread pool
4. **Worker thread executes** the task
5. **Result is stored** in the FlowVar

**Sources**: [lib/pure/concurrency/threadpool.nim:1-30](), [compiler/semparallel.nim:1-50]()

#### Parallel Statement

`parallel` executes multiple statements in parallel:

```
parallel:
  spawn task1()
  spawn task2()
  spawn task3()
# Implicit barrier here - waits for all to complete
```

The `parallel` block:
- Creates a **Barrier** synchronization object
- Each spawned task **enters the barrier**
- The master thread **waits at the barrier** until all tasks complete
- Ensures all tasks finish before proceeding

**Sources**: [lib/pure/concurrency/threadpool.nim:62-72]()

### Thread Safety Analysis

The compiler performs static analysis to ensure thread safety:

```mermaid
graph TB
    SpawnExpr["spawn expression"]
    SemAnalysis["Semantic Analysis<br/>semparallel.nim"]
    
    CheckCapture["Check Captured Variables:<br/>- No 'var' parameters<br/>- No closures with var capture<br/>- No unsafe globals"]
    CheckTypes["Check Types:<br/>- Ensure deep copy or safe transfer"]
    CheckGuards["Check Guards:<br/>- Ensure proper synchronization"]
    
    Accept["Accept: Generate parallel code"]
    Reject["Reject: Compile error"]
    
    SpawnExpr --> SemAnalysis
    SemAnalysis --> CheckCapture
    CheckCapture --> CheckTypes
    CheckTypes --> CheckGuards
    CheckGuards --> |"Safe"| Accept
    CheckGuards --> |"Unsafe"| Reject
```

**Diagram: Thread Safety Analysis Flow**

**Sources**: [compiler/semparallel.nim:1-100]()

### When to Use Threads

Use thread-based parallelism when:
- **CPU-bound operations dominate**: Computation, data processing, image manipulation
- **True parallelism needed**: Utilize multiple CPU cores simultaneously
- **Operations are independent**: Minimal shared state between tasks
- **Blocking operations are unavoidable**: Long computations, external process calls

**Limitations**:
- **Higher overhead**: Thread creation, context switching, synchronization
- **Memory usage**: Each thread has its own stack (typically 1-8 MB)
- **Complexity**: Shared state requires locks, channels, or other synchronization
- **Not suitable for I/O-bound tasks**: Threads would spend time waiting

**Sources**: [lib/pure/concurrency/threadpool.nim:1-30]()

## Implementation Details

### Async Implementation: Closure Iterators

Async procedures are implemented as closure iterators through several compiler transformations:

#### Step 1: Closure Iterator Creation

In [compiler/closureiters.nim:1-60](), the compiler transforms:
- `proc fetch() {.async.}` → closure iterator with state field
- `await future` → `yield future`
- Procedure body split by yield points into states

#### Step 2: State Machine Generation

The closure iterator body becomes a state machine:

```
case :state
of 0: # Initial state
  # ... setup code ...
  :state = 1
  yield futureForRecv
of 1: # After first await
  # ... process received data ...
  :state = 2
  yield futureForSend
of 2: # After second await
  :state = -1 # End
```

**Sources**: [compiler/closureiters.nim:14-38]()

#### Step 3: Lambda Lifting

In [compiler/lambdalifting.nim:1-121](), captured variables are moved to a heap-allocated environment:

```mermaid
graph TB
    LocalVars["Local Variables:<br/>var x, y, z"]
    EnvObj["Environment Object:<br/>ref object<br/>  :state: int<br/>  x: T1<br/>  y: T2<br/>  z: T3"]
    ClosureProc["Closure Proc:<br/>proc iterImpl(env: ref Env)"]
    
    LocalVars --> |"Lambda Lifting"| EnvObj
    EnvObj --> ClosureProc
    ClosureProc --> |":envP parameter"| EnvObj
```

**Diagram: Lambda Lifting for Async Procs**

The `:state` field is always the first field in the environment, as required by the C code generator.

**Sources**: [compiler/lambdalifting.nim:134-156](), [compiler/lambdalifting.nim:252-277]()

#### Step 4: Integration with Event Loop

When a Future completes:
1. Event loop calls the Future's **callback**
2. Callback **resumes the closure iterator** (calls it with current state)
3. Iterator executes until next `yield` or completion
4. If another Future is yielded, process repeats

**Sources**: [lib/pure/asyncdispatch.nim:395-457]()

### Thread Pool Implementation

The thread pool maintains an array of worker threads and a task queue:

#### Worker Thread Loop

Each worker thread runs:
```
while true:
  task = dequeue from task queue
  if task is terminate signal:
    break
  result = execute(task)
  store result in FlowVar
  signal completion
```

#### Task Distribution

- Master thread enqueues tasks via `spawn`
- Worker threads compete for tasks (channel-based)
- FlowVars provide **future-like result handles** for threads
- Barrier synchronization coordinates `parallel` blocks

**Sources**: [lib/pure/concurrency/threadpool.nim:1-72]()

## Comparing Async and Threads

```mermaid
graph TB
    subgraph "Async I/O Model"
        AsyncApp["Application Code"]
        AsyncLoop["Single Thread<br/>Event Loop"]
        AsyncIO["Non-blocking I/O<br/>Network/Files"]
        
        AsyncApp --> |"await"| AsyncLoop
        AsyncLoop --> AsyncIO
        AsyncIO --> |"completion event"| AsyncLoop
        AsyncLoop --> |"resume"| AsyncApp
    end
    
    subgraph "Thread-based Model"
        ThreadApp["Application Code"]
        ThreadPool["Thread Pool"]
        Thread1["Thread 1<br/>Task Execution"]
        Thread2["Thread 2<br/>Task Execution"]
        Thread3["Thread 3<br/>Task Execution"]
        
        ThreadApp --> |"spawn"| ThreadPool
        ThreadPool --> Thread1
        ThreadPool --> Thread2
        ThreadPool --> Thread3
        Thread1 --> |"result"| ThreadApp
        Thread2 --> |"result"| ThreadApp
        Thread3 --> |"result"| ThreadApp
    end
```

**Diagram: Async vs Threads Execution Models**

### Key Differences

| Characteristic | Async I/O | Threads |
|---------------|-----------|---------|
| **Concurrency Type** | Cooperative (explicit yield points) | Preemptive (OS scheduler) |
| **Context Switching** | User-space (fast, ~50-100 ns) | Kernel-space (slower, ~1-10 μs) |
| **Memory per Task** | Minimal (environment object) | Large (thread stack, 1-8 MB) |
| **Scalability** | Excellent (10k+ connections) | Limited (100-1000 threads) |
| **CPU Utilization** | Single core maximum | All cores available |
| **Blocking Operations** | Forbidden (blocks event loop) | Allowed (blocks only that thread) |
| **Shared State** | Direct access (no locks needed) | Requires synchronization |
| **Error Handling** | Try/catch in async context | Per-thread error handling |

**Sources**: [lib/pure/asyncdispatch.nim:1-60](), [lib/pure/concurrency/threadpool.nim:1-30]()

### Mixing Async and Threads

**Important**: Async procedures and threaded code cannot be easily mixed:

- **Async procs cannot be spawned**: They return `Future[T]`, not the actual value
- **Spawn cannot be used in async procs**: Creates threading in async context
- **Event loop is not thread-safe**: Multiple threads cannot share a dispatcher

**Workaround patterns**:
1. **Run event loop in dedicated thread**: Use `spawn runForever()`
2. **Bridge with channels**: Thread → channel → async code
3. **Separate concerns**: I/O in async, computation in threads

**Sources**: [lib/pure/asyncdispatch.nim:195-200]()

## Choosing Between Async and Threads

### Decision Framework

```mermaid
graph TD
    Start["Need Concurrency?"]
    IOBound{"I/O Bound?<br/>Network, Files,<br/>Database"}
    CPUBound{"CPU Bound?<br/>Computation,<br/>Processing"}
    Concurrent{"Many simultaneous<br/>operations?"}
    UseAsync["Use Async I/O<br/>asyncdispatch<br/>asyncnet"]
    UseThreads["Use Threads<br/>spawn/parallel<br/>threadpool"]
    UseBoth["Use Both:<br/>Async for I/O<br/>Threads for CPU work"]
    
    Start --> |"Yes"| IOBound
    IOBound --> |"Yes"| Concurrent
    IOBound --> |"No"| CPUBound
    CPUBound --> |"Yes"| UseThreads
    Concurrent --> |"Yes (>100)"| UseAsync
    Concurrent --> |"No (<100)"| UseThreads
    IOBound --> |"Both"| UseBoth
```

**Diagram: Concurrency Model Decision Tree**

### Practical Guidelines

**Use Async I/O for**:
- **Web servers**: Handle many HTTP connections ([lib/pure/asynchttpserver.nim:1-60]())
- **Network clients**: Multiple API calls, webhooks
- **Chat/messaging systems**: Many concurrent connections
- **Proxy servers**: I/O forwarding between connections
- **Monitoring tools**: Poll multiple endpoints

**Use Threads for**:
- **Data processing**: Transform, filter, aggregate large datasets
- **Image/video processing**: Parallel pixel operations
- **Scientific computing**: Numerical simulations, matrix operations
- **File processing**: Process multiple files independently
- **Build systems**: Compile/test tasks in parallel

**Hybrid Approach**:
1. **Main event loop (async)** handles I/O (HTTP server, database queries)
2. **Spawn threads** for CPU-intensive operations (image resizing, data analysis)
3. **Communicate via channels** or shared memory
4. **Return results** to async context for I/O operations (sending response)

**Sources**: [lib/pure/asyncdispatch.nim:167-172](), [lib/pure/concurrency/threadpool.nim:1-30]()

### Performance Characteristics

| Operation | Async (approx.) | Threads (approx.) |
|-----------|-----------------|-------------------|
| **Startup overhead** | < 1 μs (closure alloc) | 10-100 μs (thread creation) |
| **Context switch** | 50-100 ns (function call) | 1-10 μs (kernel switch) |
| **Memory per task** | 100-1000 bytes | 1-8 MB (stack) |
| **Maximum concurrency** | 10,000+ | 100-1,000 |

**Trade-offs**:
- Async has **lower overhead** but **no parallelism**
- Threads have **higher overhead** but utilize **multiple cores**
- Async requires **cooperative** design (no blocking)
- Threads allow **existing blocking** code to work

**Sources**: [lib/pure/asyncdispatch.nim:1-60](), [lib/pure/concurrency/threadpool.nim:1-72]()