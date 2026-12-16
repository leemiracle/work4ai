<!-- source: DeepWiki mcp.deepwiki.com · repo DoctorWkt/acwj · page 7 Development Journey · fetched 2026-11-17 -->

# Development Journey

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01_Scanner/Readme.md](01_Scanner/Readme.md)
- [01_Scanner/scan.c](01_Scanner/scan.c)
- [02_Parser/scan.c](02_Parser/scan.c)
- [03_Precedence/scan.c](03_Precedence/scan.c)
- [04_Assembly/scan.c](04_Assembly/scan.c)
- [05_Statements/scan.c](05_Statements/scan.c)
- [06_Variables/scan.c](06_Variables/scan.c)
- [07_Comparisons/scan.c](07_Comparisons/scan.c)
- [08_If_Statements/scan.c](08_If_Statements/scan.c)
- [09_While_Loops/scan.c](09_While_Loops/scan.c)
- [10_For_Loops/scan.c](10_For_Loops/scan.c)
- [21_More_Operators/tests/mktests](21_More_Operators/tests/mktests)
- [22_Design_Locals/Figs/x64_frame_nonleaf.png](22_Design_Locals/Figs/x64_frame_nonleaf.png)
- [22_Design_Locals/Readme.md](22_Design_Locals/Readme.md)
- [23_Local_Variables/Readme.md](23_Local_Variables/Readme.md)
- [30_Design_Composites/Readme.md](30_Design_Composites/Readme.md)
- [32_Struct_Access_pt1/Readme.md](32_Struct_Access_pt1/Readme.md)
- [55_Lazy_Evaluation/Readme.md](55_Lazy_Evaluation/Readme.md)
- [61_What_Next/Readme.md](61_What_Next/Readme.md)
- [62_Cleanup/cgn.c](62_Cleanup/cgn.c)
- [62_Cleanup/defs.h](62_Cleanup/defs.h)
- [62_Cleanup/main.c](62_Cleanup/main.c)
- [Readme.md](Readme.md)

</details>



This page traces the incremental development process of the ACWJ (A Compiler Writing Journey) compiler, showing how it evolved from a simple scanner to a self-compiling C compiler. The journey is divided into distinct phases, each adding new functionality while building on previous work.

## Overview of the Development Approach

The compiler was developed incrementally, with each step focused on adding a specific feature or capability. This approach allowed for methodical testing and validation at each stage, ensuring a solid foundation before moving to more complex features.

```mermaid
flowchart LR
    P1["01-04: Scanner & Parser"] --> P2["05-10: Statements & Control Flow"]
    P2 --> P3["11-19: Variables & Types"]
    P3 --> P4["20-29: Functions & Parameters"]
    P4 --> P5["30-34: Composite Types"]
    P5 --> P6["35-49: Advanced Features"]
    P6 --> P7["50-60: Self-Compilation"]
    P7 --> P8["61-64: Optimizations & Cleanup"]

    classDef phase stroke:#333,stroke-width:1px;
    class P1,P2,P3,P4,P5,P6,P7,P8 phase;
```

The development journey spans 64 distinct parts, as outlined in the main repository README, with each part addressing a specific compiler feature or enhancement.

Sources: [Readme.md:11-77]()

## Incremental Development Process

Throughout the journey, a consistent design-implement-test cycle was followed:

```mermaid
flowchart TD
    Design["Design\nPlan feature implementation"] --> Implement["Implement\nWrite code"]
    Implement --> Test["Test\nVerify functionality"]
    Test --> Document["Document\nExplain implementation"]
    Document --> Design
```

This methodical approach is particularly evident in parts like 22_Design_Locals, where significant thought was put into designing the implementation of local variables before writing any code.

Sources: [22_Design_Locals/Readme.md:3-8]()

## Scanner Evolution

The scanner was one of the first components implemented and evolved significantly throughout the journey:

```mermaid
flowchart TD
    S1["scan() in 01_Scanner\nT_PLUS, T_MINUS, T_STAR, T_SLASH, T_INTLIT"] --> 
    S2["scan() in 05_Statements\nAdded: T_SEMI, keywords via scanident()"]
    S2 --> 
    S3["scan() in 07_Comparisons\nAdded: T_EQ, T_NE, T_LT, T_GT, T_LE, T_GE"] -->
    S4["scan() in 10_For_Loops\nAdded: T_FOR, T_LBRACE, T_RBRACE, T_LPAREN, T_RPAREN"]
```

The scanner began by recognizing just five token types (the four arithmetic operators and integer literals) in Part 1 and gradually expanded to support a wide range of C language constructs by Part 10. This evolution is evident in the scan.c file across different parts of the project.

Sources: [01_Scanner/scan.c:67-111](), [05_Statements/scan.c:105-162](), [07_Comparisons/scan.c:108-195](), [10_For_Loops/scan.c:122-221]()

## Symbol Table and Variable Management Evolution

The symbol table underwent significant evolution, particularly to support local variables and parameters:

```mermaid
flowchart TD
    ST1["Initial Symbol Table\nGlobal variables only"] --> 
    ST2["Split Symbol Table\nGlobals at one end, locals at other end\nSymtable[NSYMBOLS]"]
    ST2 --> 
    ST3["Linked List Symbol Table\nMultiple linked lists\nC_GLOBAL, C_LOCAL, C_PARAM classes"]
    ST3 --> 
    ST4["Complete Symbol System\nComplex types with struct/union/enum\nsymtable->ctype pointer"]

    classDef stage stroke:#666,stroke-width:1px;
    class ST1,ST2,ST3,ST4 stage;
```

The symbol table began as a simple array of global variables but evolved to support multiple scopes (global, local, parameter) and complex types (structs, unions, enums).

Sources: [23_Local_Variables/Readme.md:8-47](), [30_Design_Composites/Readme.md:293-345]()

## Stack Frame Management

A significant milestone was implementing stack frame management for local variables and function parameters:

```mermaid
flowchart TD
    SF1["Stack Planning\nDesign for locals and parameters\n22_Design_Locals"] --> 
    SF2["Local Variable Implementation\nVariable positioning on stack\nNegative offsets from base pointer"]
    SF2 --> 
    SF3["Function Parameters\nRegister parameters and stack parameters\nCopied to stack on function entry"]
    SF3 --> 
    SF4["Register Spilling\nspillreg mechanism\ncgspillregs() and cgunspillregs()"]

    classDef stage stroke:#666,stroke-width:1px;
    class SF1,SF2,SF3,SF4 stage;
```

The stack frame diagram from Part 22 shows the x86-64 stack frame layout that was implemented:

![](22_Design_Locals/Figs/x64_frame_nonleaf.png)

Sources: [22_Design_Locals/Readme.md:70-83](), [62_Cleanup/cgn.c:118-131](), [62_Cleanup/cgn.c:252-295]()

## Key Data Structures

The compiler's architecture is built around several key data structures that evolved over time:

```mermaid
classDiagram
    class token {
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
    }
    
    class symtable {
        +char* name
        +int type
        +struct symtable* ctype
        +int stype
        +int class
        +int size
        +int st_posn
        +struct symtable* next
        +struct symtable* member
    }
    
    token <-- "scan()"
    ASTnode <-- "expr(), stmt()"
    symtable <-- "findsymbol()"
    ASTnode --> "genAST()"
```

These data structures grew in complexity as new features were added:

1. **Token Structure**: Initially simple with just token type and integer value, later expanded to include string representation.
2. **AST Node**: Started with basic operations, left/right children, and values, then expanded to include types, mid node, and symbol table references.
3. **Symbol Table**: Evolved from a simple array to a complex structure with linked lists, type information, and support for nested structures.

Sources: [62_Cleanup/defs.h:59-63](), [62_Cleanup/defs.h:130-143](), [62_Cleanup/defs.h:110-127]()

## Function Call and Parameter Implementation

Implementing function calls and parameters was a major milestone in the development journey:

```mermaid
flowchart TD
    FC1["Function Declaration\nfuncpreamble(), funcpostamble()"] --> 
    FC2["Parameter Passing\ncgcopyarg(): First 6 in registers, rest on stack"]
    FC2 --> 
    FC3["Stack Frame Management\nlocalOffset tracking, stackOffset alignment"]
    FC3 --> 
    FC4["Register Spilling\nspillreg tracking, pushreg()/popreg() operations"]

    classDef component stroke:#666,stroke-width:1px;
    class FC1,FC2,FC3,FC4 component;
```

The code generator implementation in cgn.c shows how function calls were handled:

1. The `cgfuncpreamble` function sets up the stack frame for a function
2. Parameters are copied from registers to the stack
3. Local variables are allocated on the stack with proper alignment
4. The `cgcall` function handles function calls with appropriate register usage

Sources: [62_Cleanup/cgn.c:252-295](), [62_Cleanup/cgn.c:549-573](), [62_Cleanup/cgn.c:579-593]()

## Register Allocation and Spilling

Register allocation and spilling was another complex challenge:

```mermaid
flowchart TD
    RA1["Register Tracking\nfreereg[] array for NUMFREEREGS registers"] --> 
    RA2["Allocation Strategy\ncgallocreg() finds free register"]
    RA2 --> 
    RA3["Spilling Mechanism\nspillreg counter and pushreg()"]
    RA3 --> 
    RA4["Function Calls\nspillregs() and unspillregs()"]

    classDef regalloc stroke:#666,stroke-width:1px;
    class RA1,RA2,RA3,RA4 regalloc;
```

The implementation evolved to include:
1. Tracking available registers with a free register array
2. Allocating registers on demand
3. Spilling registers to the stack when necessary
4. Preserving registers across function calls

Sources: [62_Cleanup/cgn.c:142-151](), [62_Cleanup/cgn.c:158-197](), [62_Cleanup/cgn.c:199-213]()

## Compiler Driver Evolution

The compiler driver (`main.c`) evolved to support multiple compilation stages:

```mermaid
flowchart LR
    CD1["Source Code"] --> CD2["Preprocessing\nCPPCMD"]
    CD2 --> CD3["Compilation\ndo_compile()"]
    CD3 --> CD4["Assembly\ndo_assemble()"]
    CD4 --> CD5["Linking\ndo_link()"]
    CD5 --> CD6["Executable"]

    classDef stage stroke:#666,stroke-width:1px;
    class CD1,CD2,CD3,CD4,CD5,CD6 stage;
```

The final driver supports:
1. Command-line options (`-v`, `-c`, `-S`, `-T`, `-M`, `-o`)
2. Preprocessing C source files using an external preprocessor
3. Compiling preprocessed source to assembly
4. Assembling assembly files to object files
5. Linking object files to produce executables

Sources: [62_Cleanup/main.c:40-91](), [62_Cleanup/main.c:95-125](), [62_Cleanup/main.c:129-155]()

## The Path to Self-Compilation

The journey toward self-compilation involved several key milestones:

```mermaid
flowchart LR
    SC1["Basic Functionality\nExpressions, Statements"] --> 
    SC2["Complete Type System\nPrimitives, Pointers, Structs"]
    SC2 --> 
    SC3["Function Support\nCalls, Parameters"]
    SC3 --> 
    SC4["Preprocessor Support\n#include, #define"]
    SC4 --> 
    SC5["Triple Test\nSelf-compilation validation"]

    classDef milestone stroke:#666,stroke-width:1px;
    class SC1,SC2,SC3,SC4,SC5 milestone;
```

The "Triple Test" (Part 60) was a crucial validation step, ensuring the compiler could:
1. Compile itself (producing compiler2)
2. Use compiler2 to compile itself again (producing compiler3)
3. Verify that compiler2 and compiler3 produce identical output

Sources: [60_TripleTest/Readme.md](), [61_What_Next/Readme.md:3-7]()

## Design Considerations and Challenges

Throughout the journey, there were several important design considerations and challenges:

### Local Variables Design Challenge

Part 22 provides insight into the design thinking for local variables:

```mermaid
flowchart TD
    DL1["Symbol Table Challenge\nHow to differentiate globals and locals?"] --> 
    DL2["Solution: Split Symbol Table\nGlobals from one end, locals from other end"]
    DL2 --> 
    DL3["Stack Position Challenge\nHow to track variable positions?"]
    DL3 --> 
    DL4["Solution: Negative Offsets\nFrom stack base pointer (RBP)"]
    DL4 --> 
    DL5["Stack Alignment Challenge\nNeed 16-byte alignment for function calls"]
    DL5 --> 
    DL6["Solution: stackOffset calculation\n(localOffset+15) & ~15"]
```

The design considered several key issues:
1. How to differentiate between global and local variables
2. How to track the position of variables on the stack
3. How to maintain proper stack alignment for function calls
4. How to handle parameters passed in registers vs. on the stack

Sources: [22_Design_Locals/Readme.md:14-37](), [22_Design_Locals/Readme.md:110-116](), [62_Cleanup/cgn.c:257-293]()

### Lazy Evaluation Implementation

A more advanced challenge was implementing lazy evaluation for logical operators:

```mermaid
flowchart TD
    LE1["Problem: && and || need lazy evaluation"] --> 
    LE2["Short Circuit: Left operand may determine result"]
    LE2 --> 
    LE3["Implementation: gen_logandor()\nLabels for jumps"]
    LE3 --> 
    LE4["Solution: Conditional jumps based on left operand\nEvaluate right only when needed"]
```

The implementation used a similar approach to IF statements, with conditional jumps based on the left operand's value.

Sources: [55_Lazy_Evaluation/Readme.md:10-30](), [55_Lazy_Evaluation/Readme.md:64-104]()

## Conclusion and Future Directions

The ACWJ compiler successfully achieved its goal of self-compilation, demonstrating the viability of the incremental development approach. Part 61 outlines potential future directions:

1. **Code cleanup** - Refactoring and documentation improvements
2. **Bug fixes** - Addressing issues in the current implementation
3. **BNF grammar documentation** - Formally defining the supported language subset
4. **Feature additions** - Supporting variadic functions, shorts, etc.
5. **Register allocation improvement** - Implementing graph coloring allocation
6. **Optimization** - Adding AST and code generation optimizations
7. **Debugging support** - Enhancing GDB integration
8. **Additional backends** - Completing ARM support and adding others

The project serves as both a practical compiler implementation and an educational resource on compiler construction.

Sources: [61_What_Next/Readme.md:20-138]()

## Testing Framework

A simple but effective testing framework was implemented to validate the compiler's functionality at each stage:

```mermaid
flowchart TD
    TF1["Test Source Files\ninput*.c"] --> 
    TF2["mktests Script\nCompiles with GCC"]
    TF2 --> 
    TF3["Reference Output\nout.input*.c"]
    TF3 --> 
    TF4["runtests Script\nCompares compiler output with reference"]
```

This framework ensured that the compiler correctly implemented each feature and maintained backward compatibility as new features were added.

Sources: [21_More_Operators/tests/mktests:1-12]()

The development journey of the ACWJ compiler demonstrates how a complex system can be built incrementally, with each step building on a solid foundation of previously implemented functionality. This approach allowed for ongoing testing and validation, resulting in a robust, self-compiling compiler.