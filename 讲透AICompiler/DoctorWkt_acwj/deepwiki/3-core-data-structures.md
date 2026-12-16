<!-- source: DeepWiki mcp.deepwiki.com · repo DoctorWkt/acwj · page 3 Core Data Structures · fetched 2026-11-17 -->

# Core Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [21_More_Operators/tests/mktests](21_More_Operators/tests/mktests)
- [22_Design_Locals/Figs/x64_frame_nonleaf.png](22_Design_Locals/Figs/x64_frame_nonleaf.png)
- [22_Design_Locals/Readme.md](22_Design_Locals/Readme.md)
- [23_Local_Variables/Readme.md](23_Local_Variables/Readme.md)
- [30_Design_Composites/Readme.md](30_Design_Composites/Readme.md)
- [32_Struct_Access_pt1/Readme.md](32_Struct_Access_pt1/Readme.md)
- [51_Arrays_pt2/Makefile](51_Arrays_pt2/Makefile)
- [51_Arrays_pt2/cgn.c](51_Arrays_pt2/cgn.c)
- [51_Arrays_pt2/defs.h](51_Arrays_pt2/defs.h)
- [51_Arrays_pt2/tests/runtestsn](51_Arrays_pt2/tests/runtestsn)
- [55_Lazy_Evaluation/Readme.md](55_Lazy_Evaluation/Readme.md)
- [60_TripleTest/cgn.c](60_TripleTest/cgn.c)
- [60_TripleTest/defs.h](60_TripleTest/defs.h)
- [60_TripleTest/main.c](60_TripleTest/main.c)
- [61_What_Next/Readme.md](61_What_Next/Readme.md)
- [Readme.md](Readme.md)

</details>



This page documents the fundamental data structures that power the ACWJ compiler. These data structures form the backbone of the compiler, enabling it to transform C source code into executable assembly. The page focuses on the token system, abstract syntax tree (AST), and symbol table - the three core data structures that facilitate lexical analysis, parsing, semantic analysis, and code generation.

For information about how these data structures are used in the overall compiler architecture, see [Compiler Architecture](#2).

## Overview

The ACWJ compiler uses three primary data structures to represent and process source code:

```mermaid
classDiagram
    class Token {
        +int token
        +char* tokstr
        +int intvalue
    }
    
    class ASTnode {
        +int op
        +int type
        +struct symtable* ctype
        +int rvalue
        +struct ASTnode* left
        +struct ASTnode* mid
        +struct ASTnode* right
        +struct symtable* sym
        +int a_size
        +int linenum
    }
    
    class SymTable {
        +char* name
        +int type
        +struct symtable* ctype
        +int stype
        +int class
        +int size
        +int nelems
        +int st_posn
        +int* initlist
        +struct symtable* next
        +struct symtable* member
    }
    
    Token --> ASTnode : parsed into
    ASTnode --> SymTable : references
    SymTable --> SymTable : links to
```

The compiler pipeline follows these major steps, each relying on these data structures:

```mermaid
flowchart LR
    subgraph "Lexical Analysis"
        direction LR
        source["Source Code"] --> scan["scan()"]
        scan --> Token["Tokens"]
    end
    
    subgraph "Parsing"
        direction LR
        Token --> parse["expr(), stmt(), decl()"]
        parse --> AST["Abstract Syntax Tree"]
    end
    
    subgraph "Semantic Analysis"
        direction LR
        AST --> sema["type checking, type conversion"]
        sema --> TypedAST["Typed AST"]
        SymbolTable["Symbol Table"] <--> sema
    end
    
    subgraph "Code Generation"
        direction LR
        TypedAST --> genAST["genAST()"]
        genAST --> cg["cg functions"]
        cg --> Assembly["Assembly Code"]
    end
    
    Lexical Analysis --> Parsing
    Parsing --> Semantic Analysis
    Semantic Analysis --> Code Generation
```

Sources: [51_Arrays_pt2/defs.h:57-63](), [51_Arrays_pt2/defs.h:124-136](), [51_Arrays_pt2/defs.h:108-122](), [Readme.md]()

## Token Structure

The token structure represents the fundamental lexical units of the input program after scanning:

```c
struct token {
  int token;            // Token type, from the enum list above
  char *tokstr;         // String version of the token
  int intvalue;         // For T_INTLIT, the integer value
};
```

The scanner (`scan.c`) processes the source code character by character, identifying and categorizing each token based on the language's lexical rules. The token types include:

- Binary operators (T_ASSIGN, T_PLUS, T_MINUS, etc.)
- Keywords (T_IF, T_WHILE, T_FOR, T_RETURN, etc.)
- Type specifiers (T_VOID, T_CHAR, T_INT, T_LONG)
- Structural tokens (T_INTLIT, T_STRLIT, T_IDENT, etc.)
- Punctuation (T_SEMI, T_COMMA, T_LPAREN, T_RPAREN, etc.)

### Token Type Organization

```mermaid
classDiagram
    class TokenTypes {
        <<enumeration>>
        T_EOF
        T_PLUS, T_MINUS, T_STAR, T_SLASH
        T_EQ, T_NE, T_LT, T_GT, T_LE, T_GE
        T_INTLIT, T_STRLIT, T_IDENT
        T_VOID, T_CHAR, T_INT, T_LONG
        T_IF, T_ELSE, T_WHILE, T_FOR, T_RETURN
        T_STRUCT, T_UNION, T_ENUM, T_TYPEDEF
        T_SEMI, T_LBRACE, T_RBRACE, T_LPAREN, T_RPAREN
        T_DOT, T_ARROW, T_COMMA
    }
    
    TokenTypes --> Token : categorizes
```

Sources: [51_Arrays_pt2/defs.h:25-55](), [51_Arrays_pt2/defs.h:57-63]()

## Abstract Syntax Tree (AST)

The Abstract Syntax Tree represents the syntactic structure of the source code after parsing. Each node in the tree corresponds to a construct in the source code:

```c
struct ASTnode {
  int op;               // "Operation" to be performed on this tree
  int type;             // Type of any expression this tree generates
  struct symtable *ctype; // If struct/union, ptr to that type
  int rvalue;           // True if the node is an rvalue
  struct ASTnode *left; // Left, middle and right child trees
  struct ASTnode *mid;
  struct ASTnode *right;
  struct symtable *sym; // Pointer to symbol in the symbol table
  int a_size;           // For A_SCALE, the size to scale by / For A_INTLIT, the integer value
  int linenum;          // Line number from where this node comes
};
```

### AST Node Operations

The `op` field specifies the operation (or purpose) of the node. These operations correspond to different language constructs and expression types:

```mermaid
classDiagram
    class ASTOperations {
        <<enumeration>>
        A_ASSIGN, A_ASPLUS, A_ASMINUS
        A_ADD, A_SUBTRACT, A_MULTIPLY, A_DIVIDE
        A_EQ, A_NE, A_LT, A_GT, A_LE, A_GE
        A_INTLIT, A_STRLIT, A_IDENT
        A_GLUE
        A_IF, A_WHILE, A_FOR, A_SWITCH
        A_FUNCTION, A_FUNCCALL
        A_RETURN
        A_WIDEN, A_SCALE, A_CAST
        A_DEREF, A_ADDR
        A_PREINC, A_PREDEC, A_POSTINC, A_POSTDEC
    }
    
    ASTOperations --> ASTnode : defines
```

### AST Construction

The parser builds the AST by creating nodes and connecting them according to the language grammar. For example:

- Binary expressions: Left and right operands connected by an operator node
- If statements: Condition expression, then-statements, and optional else-statements
- Function calls: Function name and argument expressions
- Declarations: Variable or function name, type, and initializers

### Example AST Structure

```mermaid
flowchart TD
    subgraph "x = a + b * 5;"
        assign["A_ASSIGN (=)"]
        id1["A_IDENT (x)"]
        add["A_ADD (+)"]
        id2["A_IDENT (a)"]
        mult["A_MULTIPLY (*)"]
        id3["A_IDENT (b)"]
        intlit["A_INTLIT (5)"]
        
        assign --> id1
        assign --> add
        add --> id2
        add --> mult
        mult --> id3
        mult --> intlit
    end
```

Sources: [51_Arrays_pt2/defs.h:124-136](), [51_Arrays_pt2/defs.h:66-77](), [60_TripleTest/defs.h:67-79]()

## Symbol Table

The symbol table stores information about all identifiers in the program, including variables, functions, types, and constants. The compiler maintains multiple linked lists of symbol table entries for different scopes and categories:

```c
struct symtable {
  char *name;           // Name of a symbol
  int type;             // Primitive type for the symbol
  struct symtable *ctype; // If struct/union, ptr to that type
  int stype;            // Structural type for the symbol
  int class;            // Storage class for the symbol
  int size;             // Total size in bytes of this symbol
  int nelems;           // Functions: # params. Arrays: # elements
  int st_posn;          // For locals, the negative offset from the stack base pointer
  int *initlist;        // List of initial values
  struct symtable *next; // Next symbol in one list
  struct symtable *member; // First member of a function, struct, union or enum
};
```

### Symbol Table Organization

The symbol table was initially designed as a single array but was later refactored to use multiple linked lists for different categories of symbols:

```mermaid
flowchart TD
    subgraph "Symbol Table Lists"
        Globals["Global Symbols\n(Variables & Functions)"]
        Locals["Local Variables\n(Current Function)"]
        Params["Parameters\n(Current Function)"]
        Structs["Struct Definitions"]
        Unions["Union Definitions"]
        Enums["Enum Definitions\nand Values"]
    end
    
    subgraph "Global Symbol Example"
        GlobalHead --> glob1["struct symtable\nname: 'a'\ntype: P_INT\nclass: C_GLOBAL"]
        glob1 --> glob2["struct symtable\nname: 'main'\ntype: P_INT\nstype: S_FUNCTION\nclass: C_GLOBAL"]
        glob2 --> glob3["struct symtable\nname: 'printf'\ntype: P_INT\nstype: S_FUNCTION\nclass: C_EXTERN"]
        
        glob2 --"member"--> param1["struct symtable\nname: 'argc'\ntype: P_INT\nclass: C_PARAM\nst_posn: -8"]
        param1 --> param2["struct symtable\nname: 'argv'\ntype: P_CHAR|2\nclass: C_PARAM\nst_posn: -16"]
    end
    
    subgraph "Local Symbol Example"
        LocalHead --> loc1["struct symtable\nname: 'x'\ntype: P_INT\nclass: C_LOCAL\nst_posn: -4"]
        loc1 --> loc2["struct symtable\nname: 'y'\ntype: P_INT\nclass: C_LOCAL\nst_posn: -8"]
    end
```

### Symbol Storage Classes

The `class` field in the symbol table indicates the storage class and scope of the symbol:

```mermaid
classDiagram
    class StorageClasses {
        <<enumeration>>
        C_GLOBAL: Globally visible symbol
        C_LOCAL: Locally visible symbol
        C_PARAM: Function parameter
        C_EXTERN: External global symbol
        C_STATIC: Static symbol
        C_STRUCT: A struct type
        C_UNION: A union type
        C_MEMBER: Member of struct/union
        C_ENUMTYPE: Named enum type
        C_ENUMVAL: Named enum value
        C_TYPEDEF: Named typedef
    }
    
    StorageClasses --> SymTable : categorizes
```

### Type System

The type system is encoded in several fields of the symbol table entry:

1. `type`: Primitive type (P_VOID, P_CHAR, P_INT, P_LONG, P_STRUCT, P_UNION)
2. `ctype`: For composite types, points to the struct/union definition
3. `stype`: Structural type (S_VARIABLE, S_FUNCTION, S_ARRAY)

Pointer indirection is encoded in the bottom 4 bits of the `type` field.

```mermaid
flowchart TB
    subgraph "Primitive Types"
        P_NONE["P_NONE: No type"]
        P_VOID["P_VOID: void type"]
        P_CHAR["P_CHAR: char type"]
        P_INT["P_INT: int type"]
        P_LONG["P_LONG: long type"]
        P_STRUCT["P_STRUCT: struct type"]
        P_UNION["P_UNION: union type"]
    end
    
    subgraph "Type Encoding Example"
        TypeVal["int**\ntype = P_INT | 2"]
        TypeVal --> TypeBase["Base Type\n(P_INT = 48)"]
        TypeVal --> PtrLevel["Pointer Level\n(2)"]
    end
```

### Symbol Table Access

The compiler uses several functions to manipulate the symbol table:

- `findsymbol()`: Searches for a symbol in both local and global lists
- `findlocl()`: Searches only in the local variables list
- `findglob()`: Searches only in the global symbols list 
- `addglob()`, `addlocl()`: Add symbols to global or local lists
- `updatesym()`: Updates a symbol's properties

Sources: [51_Arrays_pt2/defs.h:108-122](), [60_TripleTest/defs.h:110-127](), [51_Arrays_pt2/defs.h:92-104](), [23_Local_Variables/Readme.md:9-122](), [30_Design_Composites/Readme.md:107-457]()

## Stack Frame Management

The compiler uses the symbol table to manage stack frames for functions. Local variables and parameters are assigned positions in the stack frame:

```mermaid
flowchart TD
    subgraph "Stack Frame Layout"
        direction TB
        PrevBP["Previous Base Pointer (rbp)"]
        RetAddr["Return Address"]
        Param1["Parameter 1 (if > 6 params)"]
        Param2["Parameter 2 (if > 6 params)"]
        EmptySpace["..."]
        Local1["Local Variable 1 (at rbp-4)"]
        Local2["Local Variable 2 (at rbp-8)"]
        Local3["Local Variable 3 (at rbp-12)"]
        
        PrevBP --> RetAddr --> Param1 --> Param2 --> EmptySpace --> Local1 --> Local2 --> Local3
    end
```

Key aspects of stack frame management:

1. Function parameters 1-6 are passed in registers
2. Additional parameters are pushed on the stack
3. Local variable offsets are stored in the `st_posn` field (negative offsets from rbp)
4. The code generator uses these offsets to access variables

Sources: [22_Design_Locals/Readme.md:64-95](), [23_Local_Variables/Readme.md:73-234](), [60_TripleTest/cgn.c:73-267]()

## Register Management

The compiler manages registers for expression evaluation and variable access:

```mermaid
flowchart LR
    subgraph "Register Allocation"
        alloc_register["alloc_register()"] --> freereg["Register Pool\nr10, r11, r12, r13"]
        genAST["genAST()"] --> alloc_register
        
        cgfreereg["cgfreereg()"] --> freereg
        
        subgraph "Register Spilling"
            spillreg["spillreg counter"]
            pushreg["pushreg()"]
            popreg["popreg()"]
            
            spillreg --> pushreg
            spillreg --> popreg
        end
    end
```

Register allocation works as follows:

1. `alloc_register()` allocates a free register
2. If no registers are available, it "spills" a register by pushing it to the stack
3. `cgfreereg()` frees a register when it's no longer needed
4. Before function calls, all registers are spilled to preserve their values

Sources: [60_TripleTest/cgn.c:86-186](), [54_Reg_Spills/Readme.md]()

## Type Handling and Conversion

The compiler represents and manipulates types through several mechanisms:

1. Primitive types and pointer levels encoded in the `type` field
2. Composite types (structs/unions) referenced through the `ctype` field
3. Type checking functions that compare types for compatibility
4. Type conversion nodes (A_WIDEN, A_CAST) in the AST

```mermaid
flowchart LR
    subgraph "Type System Components"
        TypeEncoding["Type Encoding\nPrimitive type (16, 32, 48, 64)\nPointer level (0-15)"]
        
        TypeFunctions["Type Functions\nptrtype()\ntypesize()\nvalue_at()"]
        
        TypeOperations["Type Operations\nA_WIDEN\nA_CAST\nA_SCALE"]
        
        TypeChecks["Type Checking\nmodify_type()"]
    end
```

Sources: [51_Arrays_pt2/defs.h:79-85](), [60_TripleTest/defs.h:84-86]()

## Memory Model

The compiler's memory model encompasses different storage locations for program elements:

```mermaid
flowchart TB
    subgraph "Memory Regions"
        direction TB
        Text[".text segment\nCode"]
        Data[".data segment\nGlobal variables\nString literals"]
        Stack["Stack\nLocal variables\nFunction parameters\nReturn addresses"]
    end
    
    subgraph "Variable Access"
        GlobalAccess["Global variables\nDirect name reference\nvar(%rip)"]
        LocalAccess["Local variables\nStack offset\nN(%rbp)"]
        ParamAccess["Parameters\nStack offset or\nRegister access"]
    end
```

Sources: [60_TripleTest/cgn.c:8-23](), [60_TripleTest/cgn.c:583-668]()

## Data Flow in the Compiler

This diagram illustrates how data flows through the core data structures during compilation:

```mermaid
sequenceDiagram
    participant Source as "Source Code"
    participant Scanner as "Scanner (scan.c)"
    participant Token as "Token Structure"
    participant Parser as "Parser (expr.c, stmt.c, decl.c)"
    participant AST as "AST Structure"
    participant SymTab as "Symbol Table"
    participant CodeGen as "Code Generator (gen.c, cg.c)"
    participant Assembly as "Assembly Output"
    
    Source->>Scanner: Characters
    Scanner->>Token: Create tokens
    Token->>Parser: Parse tokens
    
    Parser->>SymTab: Add symbols
    Parser->>AST: Build AST
    AST->>SymTab: Reference symbols
    
    AST->>CodeGen: Generate code
    SymTab->>CodeGen: Symbol information
    CodeGen->>Assembly: Emit assembly
```

Sources: [Readme.md](), [main.c]()

## Summary

The ACWJ compiler's core data structures provide a foundation for the entire compilation process:

1. **Token Structure**: Represents lexical elements of the source code
2. **AST Structure**: Represents the syntactic structure of the program
3. **Symbol Table**: Stores information about identifiers, their types, and attributes

These structures work together to enable the compiler to parse, analyze, and generate code from C source programs. Each structure serves a specific role in the compilation pipeline and is carefully designed to handle the complexities of the C language.

For more information about how these data structures are used in specific language features, see [Language Features Implementation](#4).

---

