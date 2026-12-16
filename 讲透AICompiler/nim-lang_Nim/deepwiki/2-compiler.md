<!-- source: DeepWiki mcp.deepwiki.com · repo nim-lang/Nim · page 2 Compiler · fetched 2026-11-17 -->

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

