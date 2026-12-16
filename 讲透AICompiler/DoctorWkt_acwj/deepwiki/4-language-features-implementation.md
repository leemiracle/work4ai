<!-- source: DeepWiki mcp.deepwiki.com · repo DoctorWkt/acwj · page 4 Language Features Implementation · fetched 2026-11-17 -->

# Language Features Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [15_Pointers_pt1/Readme.md](15_Pointers_pt1/Readme.md)
- [16_Global_Vars/Readme.md](16_Global_Vars/Readme.md)
- [17_Scaling_Offsets/Readme.md](17_Scaling_Offsets/Readme.md)
- [18_Lvalues_Revisited/Readme.md](18_Lvalues_Revisited/Readme.md)
- [19_Arrays_pt1/Readme.md](19_Arrays_pt1/Readme.md)
- [20_Char_Str_Literals/Readme.md](20_Char_Str_Literals/Readme.md)
- [21_More_Operators/Readme.md](21_More_Operators/Readme.md)
- [21_More_Operators/tests/mktests](21_More_Operators/tests/mktests)
- [22_Design_Locals/Figs/x64_frame_nonleaf.png](22_Design_Locals/Figs/x64_frame_nonleaf.png)
- [22_Design_Locals/Readme.md](22_Design_Locals/Readme.md)
- [23_Local_Variables/Readme.md](23_Local_Variables/Readme.md)
- [30_Design_Composites/Readme.md](30_Design_Composites/Readme.md)
- [32_Struct_Access_pt1/Readme.md](32_Struct_Access_pt1/Readme.md)
- [55_Lazy_Evaluation/Readme.md](55_Lazy_Evaluation/Readme.md)
- [61_What_Next/Readme.md](61_What_Next/Readme.md)
- [Readme.md](Readme.md)

</details>



This page provides an overview of how various language features are implemented in the ACWJ compiler. It covers the internal representation, parsing and code generation for key C language elements including types, variables, expressions, control flow, and complex data structures.

For information about the compiler's overall architecture and components, see [Compiler Architecture](#2).

## Type System

The compiler's type system represents both primitive and derived types using integer constants defined in the code.

**Type System Overview:**
```mermaid
flowchart TD
    subgraph "Type Representation"
        Primitive["Primitive Types<br>P_VOID, P_CHAR, P_INT, P_LONG"]
        Pointers["Pointer Types<br>P_VOIDPTR, P_CHARPTR, P_INTPTR, P_LONGPTR"]
        Composite["Composite Types<br>P_STRUCT, P_UNION"]
    end
    
    subgraph "Type Operations"
        pointer_to["pointer_to()<br>Convert type to pointer"]
        value_at["value_at()<br>Get type pointed to"]
        modify_type["modify_type()<br>Type checking and conversion"]
    end
    
    Primitive --> pointer_to
    pointer_to --> Pointers
    Pointers --> value_at
    value_at --> Primitive
    
    modify_type -- "Widening" --> A_WIDEN["A_WIDEN<br>Convert smaller type to larger"]
    modify_type -- "Scaling" --> A_SCALE["A_SCALE<br>Scale integer for pointer arithmetic"]
```

Type conversion is handled by the `modify_type()` function, which can widen a value (e.g., char to int) or scale it for pointer arithmetic. This function is crucial for type checking and ensuring type compatibility in expressions.

Sources:
- [defs.h:40-47]() - Type enum definitions
- [types.c:62-90]() - `pointer_to()` and `value_at()` functions
- [types.c:104-147]() - `modify_type()` function
- [15_Pointers_pt1/Readme.md:38-90]() - Type system for pointers

## Variables and Declarations

Variables are stored in the symbol table with information about their type, size, and storage class.

**Variable Declaration and Access:**
```mermaid
flowchart TD
    subgraph "Variable Declaration"
        var_declaration["var_declaration()<br>Parse variable declarations"]
        parse_type["parse_type()<br>Parse the type"]
        addglob["addglob()<br>Add global variable"]
        addlocl["addlocl()<br>Add local variable"]
    end
    
    subgraph "Symbol Table"
        Symtable["Symbol Table<br>Store variable information"]
        Globals["Global Variables<br>Stored at program start"]
        Locals["Local Variables<br>Stored on stack"]
        Parameters["Parameters<br>Passed to functions"]
    end
    
    subgraph "Variable Access"
        primary["primary()<br>Parse identifiers"]
        findsymbol["findsymbol()<br>Find variable in symbol table"]
        cgloadglob["cgloadglob()<br>Load global variable"]
        cgloadlocal["cgloadlocal()<br>Load local variable"]
    end
    
    var_declaration --> parse_type
    var_declaration -- "Global" --> addglob
    var_declaration -- "Local" --> addlocl
    
    addglob --> Globals
    addlocl --> Locals
    
    primary --> findsymbol
    findsymbol -- "Global" --> cgloadglob
    findsymbol -- "Local" --> cgloadlocal
```

Global variables are declared at the program level, while local variables are declared within functions. The `var_declaration()` function parses both types of declarations, calling `addglob()` or `addlocl()` depending on the context.

Sources:
- [decl.c:183-212]() - `var_declaration()` function
- [sym.c:99-106]() - `findsymbol()` function
- [cg.c:493-539]() - Load functions for globals and locals
- [16_Global_Vars/Readme.md:133-158]() - Global variable declaration
- [23_Local_Variables/Readme.md:183-212]() - Local variable implementation

## Expressions and Operators

Expressions are parsed using a recursive descent parser with operator precedence handling.

**Expression Parsing Overview:**
```mermaid
flowchart TD
    subgraph "Expression Parsing Functions"
        binexpr["binexpr()<br>Parse binary expressions"]
        prefix["prefix()<br>Parse unary expressions"]
        primary["primary()<br>Parse primary expressions"]
        postfix["postfix()<br>Parse postfix expressions"]
    end
    
    subgraph "AST Node Types"
        BinaryOps["Binary Operators<br>A_ADD, A_SUBTRACT, A_LOGOR, etc."]
        UnaryOps["Unary Operators<br>A_NEGATE, A_INVERT, A_LOGNOT, etc."]
        PrePostOps["Pre/Post Operators<br>A_PREINC, A_POSTDEC, etc."]
        Conversion["Type Conversion<br>A_WIDEN, A_SCALE, A_TOBOOL"]
    end
    
    subgraph "Type Checking"
        modify_type["modify_type()<br>Check type compatibility"]
        cgboolean["cgboolean()<br>Convert expression to boolean"]
    end
    
    binexpr --> BinaryOps
    prefix --> UnaryOps
    prefix --> PrePostOps
    primary --> Literal["Literals<br>A_INTLIT, A_STRLIT"]
    primary --> Variable["Variables<br>A_IDENT"]
    postfix --> PrePostOps
    
    binexpr -- "Check types" --> modify_type
    modify_type -- "Widen if needed" --> Conversion
    modify_type -- "Scale if needed" --> Conversion
    Conversion --> cgboolean
```

Binary operators like `+`, `-`, `*`, and `/` are parsed by `binexpr()`, which uses operator precedence to build the correct AST. Unary operators like `++`, `--`, `&`, and `*` are parsed by `prefix()`. Postfix operators are handled by `postfix()`.

Sources:
- [expr.c:238-298]() - `binexpr()` function
- [expr.c:191-226]() - `prefix()` function
- [expr.c:94-136]() - `primary()` function
- [21_More_Operators/Readme.md:93-101]() - Operator precedence tables
- [21_More_Operators/Readme.md:104-154]() - Binary operator implementation
- [21_More_Operators/Readme.md:166-214]() - Unary operator implementation

## Control Flow

Control flow statements include if, while, for, and switch statements.

**Control Flow Implementation:**
```mermaid
flowchart TD
    subgraph "Control Flow Parsing"
        if_statement["if_statement()<br>Parse if statements"]
        while_statement["while_statement()<br>Parse while loops"]
        for_statement["for_statement()<br>Parse for loops"]
        switch_statement["switch_statement()<br>Parse switch"]
    end
    
    subgraph "Code Generation"
        genIF["Generate IF code<br>Condition, true/false branches"]
        genWHILE["Generate WHILE code<br>Condition, loop body"]
        genFOR["Generate FOR code<br>Init, condition, increment, body"]
        genSWITCH["Generate SWITCH code<br>Case comparisons and jumps"]
        gen_logandor["gen_logandor()<br>Lazy evaluation for && and ||"]
    end
    
    subgraph "Assembly Structure"
        Labels["Labels<br>Mark code locations"]
        Jumps["Conditional Jumps<br>je, jne, jmp, etc."]
        CompareInstr["Comparison Instructions<br>cmp, test, etc."]
    end
    
    if_statement --> genIF
    while_statement --> genWHILE
    for_statement --> genFOR
    switch_statement --> genSWITCH
    
    genIF --> Labels
    genIF --> CompareInstr
    genIF --> Jumps
    
    genWHILE --> Labels
    genWHILE --> CompareInstr
    genWHILE --> Jumps
    
    genFOR --> Labels
    genFOR --> CompareInstr
    genFOR --> Jumps
    
    genSWITCH --> Labels
    genSWITCH --> CompareInstr
    genSWITCH --> Jumps
    
    gen_logandor --> Labels
    gen_logandor --> CompareInstr
    gen_logandor --> Jumps
```

Boolean expressions are converted to jumps using `cgboolean()`, which generates code to test a value and jump based on the result. Lazy evaluation is implemented for `&&` and `||` operators to ensure that the right operand is only evaluated if needed.

Sources:
- [stmt.c]() - Control flow statement parsing
- [cg.c:460-470]() - `cgboolean()` function
- [55_Lazy_Evaluation/Readme.md:62-104]() - Lazy evaluation implementation

## Arrays Implementation

Arrays are implemented as pointers to contiguous memory locations of the same type.

**Array Implementation:**
```mermaid
flowchart TD
    subgraph "Array Declaration"
        array_declaration["var_declaration()<br>With bracket syntax"]
        addglob["addglob()<br>S_ARRAY type, pointer_to(type)"]
        genglobsym["genglobsym()<br>Generate array space"]
    end
    
    subgraph "Array Access"
        array_access["array_access()<br>Parse array index syntax"]
        get_base["Get array base address<br>A_ADDR"]
        scale_index["Scale index by element size<br>A_SCALE"]
        add_offset["Add scaled index to base<br>A_ADD"]
        dereference["Dereference result<br>A_DEREF"]
    end
    
    array_declaration --> addglob
    addglob --> genglobsym
    
    array_access --> get_base
    array_access --> scale_index
    scale_index --> add_offset
    get_base --> add_offset
    add_offset --> dereference
```

Array declarations add a symbol of structural type S_ARRAY to the symbol table. The type is set to a pointer to the element type. Array accesses compute the address by scaling the index by the element size and adding to the base address.

Sources:
- [19_Arrays_pt1/Readme.md:183-212]() - Array declaration
- [19_Arrays_pt1/Readme.md:315-347]() - Array access implementation

## Structs and Unions

Structs and unions are implemented as composite types with members at specific offsets.

**Struct and Union Implementation:**
```mermaid
flowchart TD
    subgraph "Struct/Union Declaration"
        struct_declaration["struct_declaration()<br>Parse struct definition"]
        member_declaration["member_declaration()<br>Parse struct members"]
        calculate_offsets["Calculate member offsets<br>Contiguous for structs, overlapping for unions"]
    end
    
    subgraph "Member Access"
        member_access["member_access()<br>Parse dot or arrow syntax"]
        get_base["Get base address<br>A_ADDR or A_IDENT"]
        add_offset["Add member offset<br>A_ADD"]
        dereference["Dereference result<br>A_DEREF"]
    end
    
    subgraph "Symbol Table Storage"
        StructEntry["Struct entry<br>P_STRUCT type, member list"]
        MemberEntries["Member entries<br>Type, offset from base"]
        VariableEntry["Variable entry<br>P_STRUCT type, points to StructEntry"]
    end
    
    struct_declaration --> member_declaration
    member_declaration --> calculate_offsets
    struct_declaration --> StructEntry
    StructEntry --> MemberEntries
    
    member_access --> get_base
    member_access --> add_offset
    get_base --> add_offset
    add_offset --> dereference
    
    VariableEntry -- "References" --> StructEntry
```

Structs and unions are represented by symbol table entries with lists of members. Each member has a type and offset from the base of the struct. Member access is implemented by adding the member's offset to the base address and dereferencing the result.

Sources:
- [30_Design_Composites/Readme.md:312-415]() - Struct and union design
- [32_Struct_Access_pt1/Readme.md:99-175]() - Member access implementation

## Lvalues and Rvalues

The compiler distinguishes between lvalues (locations that can be assigned to) and rvalues (values that can be read).

**Lvalues and Rvalues Handling:**
```mermaid
flowchart TD
    subgraph "Expression Categories"
        Lvalue["Lvalue<br>Can be assigned to"]
        Rvalue["Rvalue<br>Can be read from"]
    end
    
    subgraph "AST Node Configuration"
        rvalueField["rvalue field<br>In ASTnode struct"]
        astTypes["AST node types<br>A_IDENT, A_DEREF, etc."]
    end
    
    subgraph "Code Generation"
        genAST["genAST()<br>Generate assembly code"]
        cgloadglob["cgloadglob()<br>Load variable value"]
        cgstorglob["cgstorglob()<br>Store to variable"]
        cgderef["cgderef()<br>Dereference pointer"]
        cgstorderef["cgstorderef()<br>Store through pointer"]
    end
    
    Lvalue -- "Used in expression" --> Rvalue
    
    astTypes -- "Marked with" --> rvalueField
    rvalueField -- "Determines code gen" --> genAST
    
    genAST -- "rvalue=1" --> cgloadglob
    genAST -- "rvalue=0" --> cgstorglob
    genAST -- "A_DEREF, rvalue=1" --> cgderef
    genAST -- "A_DEREF, rvalue=0" --> cgstorderef
```

The `rvalue` field in the AST node indicates whether a node represents an rvalue. This information is used to generate appropriate code, especially for operations like assignment that require an lvalue on the left side.

Sources:
- [18_Lvalues_Revisited/Readme.md:91-93]() - AST node rvalue field
- [18_Lvalues_Revisited/Readme.md:419-441]() - Code generation for lvalues and rvalues

## String and Character Literals

String literals are stored as global arrays of characters with a unique label. Character literals are treated as integer literals of type char.

**String Literal Implementation:**
```mermaid
flowchart TD
    subgraph "Scanning Phase"
        scanch["scanch()<br>Scan character with escape codes"]
        scanstr["scanstr()<br>Scan string into Text buffer"]
        T_STRLIT["T_STRLIT token<br>String stored in Text"]
    end
    
    subgraph "Parsing Phase"
        primary["primary()<br>Parse string literal token"]
        genglobstr["genglobstr()<br>Generate label for string"]
        A_STRLIT["A_STRLIT node<br>Type P_CHARPTR, label as value"]
    end
    
    subgraph "Code Generation"
        cgglobstr["cgglobstr()<br>Output string bytes"]
        cgloadglobstr["cgloadglobstr()<br>Load string address"]
        leaq["leaq instruction<br>Load effective address"]
    end
    
    scanch --> scanstr
    scanstr --> T_STRLIT
    T_STRLIT --> primary
    primary --> genglobstr
    genglobstr --> A_STRLIT
    A_STRLIT --> cgglobstr
    A_STRLIT --> cgloadglobstr
    cgloadglobstr --> leaq
```

The scanner recognizes string literals and handles escape sequences. String literals are stored as global arrays with a unique label, and the address is loaded when the string is used.

Sources:
- [20_Char_Str_Literals/Readme.md:31-122]() - Scanning character and string literals
- [20_Char_Str_Literals/Readme.md:219-237]() - Generating assembly for strings

## Function Declarations and Calls

Functions are defined with a return type, name, parameter list, and body. Function calls evaluate arguments and pass them according to the calling convention.

**Function Implementation:**
```mermaid
flowchart TD
    subgraph "Function Declaration"
        function_declaration["function_declaration()<br>Parse function definition"]
        param_declaration["param_declaration()<br>Parse parameters"]
        compound_statement["compound_statement()<br>Parse function body"]
    end
    
    subgraph "Stack Frame Management"
        cgfuncpreamble["cgfuncpreamble()<br>Function prologue<br>Push rbp, move rsp to rbp, adjust rsp"]
        cgresetlocals["cgresetlocals()<br>Reset local variable counter"]
        cggetlocaloffset["cggetlocaloffset()<br>Allocate stack space for locals"]
        cgfuncpostamble["cgfuncpostamble()<br>Function epilogue<br>Restore rsp, pop rbp, return"]
    end
    
    subgraph "Function Call"
        funccall["funccall()<br>Parse function call"]
        param_list["param_list()<br>Parse argument list"]
        cgcall["cgcall()<br>Generate call instruction"]
    end
    
    function_declaration --> param_declaration
    function_declaration --> cgresetlocals
    function_declaration --> cgfuncpreamble
    param_declaration -- "Uses" --> cggetlocaloffset
    compound_statement --> cgfuncpostamble
    
    funccall --> param_list
    param_list --> cgcall
```

Function declarations set up stack frames for local variables and parameters. Function calls evaluate arguments and pass them according to the calling convention.

Sources:
- [decl.c]() - Function declaration implementation
- [expr.c]() - Function call implementation
- [22_Design_Locals/Readme.md:250-274]() - Stack frame management
- [23_Local_Variables/Readme.md:194-206]() - Local variable offset calculation

## Enum Implementation

Enums are implemented as named integer constants stored in the symbol table.

**Enum Implementation:**
```mermaid
flowchart TD
    subgraph "Enum Declaration"
        enum_declaration["enum_declaration()<br>Parse enum definition"]
        enum_value["enum_value()<br>Parse enum constant"]
    end
    
    subgraph "Symbol Table Storage"
        P_ENUMLIST["P_ENUMLIST entry<br>Enum name"]
        P_ENUMVAL["P_ENUMVAL entries<br>Constant names and values"]
    end
    
    subgraph "Usage"
        IntLiteral["Treated as integer literals<br>In expressions"]
    end
    
    enum_declaration --> P_ENUMLIST
    enum_value --> P_ENUMVAL
    P_ENUMLIST -- "Associated with" --> P_ENUMVAL
    P_ENUMVAL --> IntLiteral
```

Enums define named integer constants that are stored in the symbol table. Enum values are treated as integer literals when used in expressions.

Sources:
- [30_Design_Composites/Readme.md:222-246]() - Enum design and implementation

## Type Checking and Conversion

Type checking and conversion ensure type compatibility in expressions and assignments.

**Type Checking and Conversion Process:**
```mermaid
flowchart TD
    subgraph "Type Operations"
        modify_type["modify_type()<br>Type checking and conversion"]
        inttype["inttype()<br>Check if type is integer"]
        ptrtype["ptrtype()<br>Check if type is pointer"]
    end
    
    subgraph "Conversion AST Nodes"
        A_WIDEN["A_WIDEN<br>Widen smaller integer type to larger"]
        A_SCALE["A_SCALE<br>Scale integer for pointer arithmetic"]
        A_TOBOOL["A_TOBOOL<br>Convert value to boolean (0 or 1)"]
    end
    
    subgraph "Assembly Generation"
        cgwiden["cgwiden()<br>Sign-extend value"]
        cgshl["cgshl()<br>Shift left (multiply by power of 2)"]
        cgmul["cgmul()<br>Multiply (for non-power-of-2 scaling)"]
        cgboolean["cgboolean()<br>Test value and set 0 or 1"]
    end
    
    modify_type -- "Needs widening" --> A_WIDEN
    modify_type -- "Needs scaling" --> A_SCALE
    
    inttype -- "Used by" --> modify_type
    ptrtype -- "Used by" --> modify_type
    
    A_WIDEN --> cgwiden
    A_SCALE -- "Power of 2" --> cgshl
    A_SCALE -- "Not power of 2" --> cgmul
    A_TOBOOL --> cgboolean
```

Type checking ensures type compatibility in expressions, assignments, and function calls. Conversions like widening (small to large integer) and scaling (for pointer arithmetic) are applied as needed.

Sources:
- [types.c:104-147]() - `modify_type()` function
- [17_Scaling_Offsets/Readme.md:104-147]() - Type compatibility implementation
- [21_More_Operators/Readme.md:325-341]() - Boolean conversion implementation

The ACWJ compiler implements a substantial subset of the C language through these components, providing a foundation for further extensions and optimizations as described in [What's Next?](#61).

Sources:
- [Readme.md:13-77]() - Incremental development of language features
- [61_What_Next/Readme.md:19-150]() - Future language feature considerations

---

