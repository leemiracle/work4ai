<!-- source: DeepWiki mcp.deepwiki.com · repo c3lang/c3c · page 5 C3 Language Grammar · fetched 2026-11-17 -->

# C3 Language Grammar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/grammar/Makefile](resources/grammar/Makefile)
- [resources/grammar/c3.l](resources/grammar/c3.l)
- [resources/grammar/check_grammar.sh](resources/grammar/check_grammar.sh)
- [resources/grammar/grammar.y](resources/grammar/grammar.y)
- [src/compiler/lexer.c](src/compiler/lexer.c)

</details>



This document describes the formal grammar specification of the C3 programming language, outlining the lexical elements, syntactic structures, and language constructs that form valid C3 programs. This grammar definition is used by the lexer and parser components of the C3 compiler to transform source code into an abstract syntax tree (AST) for further processing.

For information about the semantic analysis of C3 code after parsing, see [Semantic Analysis](#2.2). For details about the compiler internals that implement this grammar, see [Parsing and Lexical Analysis](#2.1).

## 1. Grammar Definition System

The C3 language grammar is defined using a combination of lexical patterns (handled by Flex) and grammar rules (handled by Bison), following the standard approach for compiler front-ends.

### 1.1 Grammar Components

The core grammar is defined in two primary resource files:
*   `c3.l`: The Flex lexer specification containing regex patterns for tokens.
*   `grammar.y`: The Bison parser specification containing the Context-Free Grammar (CFG).

```mermaid
graph TD
    subgraph "Natural Language Space"
        C3Src["C3 Source Code"]
    end

    subgraph "Code Entity Space"
        Lexer["Lexer (lexer.c / c3.l)"]
        Parser["Parser (grammar.y)"]
        Tokens["TokenType (compiler_internal.h)"]
        AST["AST Nodes (ast.h)"]
    end

    C3Src -->|"lexical scanning"| Lexer
    Lexer -->|"produces"| Tokens
    Tokens -->|"consumed by"| Parser
    Parser -->|"builds"| AST
```

Sources: [resources/grammar/c3.l:1-280](), [resources/grammar/grammar.y:1-40](), [src/compiler/lexer.c:15-186]()

### 1.2 Build Process

The grammar is compiled into lexer and parser components using the following build process:

```mermaid
flowchart LR
    C3L["c3.l"] --> Flex["flex"]
    GrammarY["grammar.y"] --> Bison["bison"]
    Flex --> LexYY["lex.yy.c"]
    Bison --> GrammarTab["grammar.tab.c"]
    LexYY --> CC["cc compiler"]
    GrammarTab --> CC
    CC --> C3Yacc["c3yacc executable"]
```

Sources: [resources/grammar/Makefile:1-4]()

## 2. Lexical Elements

The lexical analyzer (lexer) breaks down the source code into tokens, which are the fundamental building blocks of the language.

### 2.1 Token Types

The C3 language defines several categories of tokens, including:

| Token Category | Examples | Description |
|----------------|----------|-------------|
| Keywords | `IF`, `WHILE`, `RETURN`, `STRUCT` | Reserved words with special meaning [resources/grammar/c3.l:109-173]() |
| Identifiers | `IDENT`, `TYPE_IDENT`, `CONST_IDENT` | Names for variables, types, and constants [resources/grammar/grammar.y:14-15]() |
| Special Identifiers | `AT_IDENT`, `HASH_IDENT`, `CT_IDENT` | Identifiers with special prefixes (`@`, `#`, `$`) [resources/grammar/c3.l:175-186]() |
| Literals | `INTEGER`, `STRING_LITERAL`, `CHAR_LITERAL`, `REAL` | Constant values [resources/grammar/c3.l:187-205]() |
| Operators | `ADD_ASSIGN`, `SHL_OP`, `EQ_OP`, `NE_OP` | Symbols for operations [resources/grammar/c3.l:221-230]() |
| Compile-time | `CT_IF`, `CT_ECHO`, `CT_ASSERT`, `CT_VAARG` | Tokens for compile-time operations [resources/grammar/c3.l:61-88]() |

Sources: [resources/grammar/grammar.y:14-39](), [resources/grammar/c3.l:59-279]()

### 2.2 Lexer Implementation

The compiler implements a manual lexer in `src/compiler/lexer.c` that mirrors many of the rules in `c3.l`. It uses helper functions like `peek()` [src/compiler/lexer.c:19](), `next()` [src/compiler/lexer.c:39](), and `match()` [src/compiler/lexer.c:70]() to traverse the source buffer.

```mermaid
graph LR
    subgraph "lexer.c Scanning"
        WS["skip_whitespace"]
        CM["parse_line_comment"]
        MCM["parse_multiline_comment"]
        TK["lexer_scan_token_inner"]
    end

    TK --> WS
    WS --> CM
    WS --> MCM
```

Sources: [src/compiler/lexer.c:195-246]()

## 3. Syntax Structure

### 3.1 Top-Level Declarations

The C3 language allows the following declarations at the top level of a source file, defined by the `translation_unit` [resources/grammar/grammar.y:43]() and `top_level_decl` [resources/grammar/grammar.y:86]() rules.

*   **Module & Imports**: `MODULE` [resources/grammar/grammar.y:49]() and `IMPORT` [resources/grammar/grammar.y:174]().
*   **Functions**: `func_definition` [resources/grammar/grammar.y:92]().
*   **Types**: `struct_declaration` [resources/grammar/grammar.y:103](), `enum_declaration` [resources/grammar/grammar.y:105](), `typedef_declaration` [resources/grammar/grammar.y:102]().
*   **Globals**: `global_declaration` [resources/grammar/grammar.y:100]() and `const_declaration` [resources/grammar/grammar.y:99]().
*   **Compile-time**: `ct_assert_stmt` [resources/grammar/grammar.y:148](), `ct_error_stmt` [resources/grammar/grammar.y:158](), `ct_echo_stmt` [resources/grammar/grammar.y:162]().

Sources: [resources/grammar/grammar.y:43-109]()

### 3.2 Expression Hierarchy

Expressions in C3 follow a specific precedence hierarchy. The lexer defines the base tokens used in these expressions:

1.  **Constants**: `INTEGER` [resources/grammar/c3.l:190](), `REAL` [resources/grammar/c3.l:198](), `STRING_LITERAL` [resources/grammar/c3.l:204]().
2.  **Assignment**: `MUL_ASSIGN`, `DIV_ASSIGN`, `ADD_ASSIGN`, `SUB_ASSIGN` [resources/grammar/c3.l:225-228]().
3.  **Logical**: `AND_OP`, `OR_OP` [resources/grammar/grammar.y:20]().
4.  **Relational**: `LE_OP`, `GE_OP`, `EQ_OP`, `NE_OP` [resources/grammar/grammar.y:19]().
5.  **Shift**: `SHL_OP`, `SHR_OP` [resources/grammar/grammar.y:19]().

Sources: [resources/grammar/grammar.y:14-22](), [resources/grammar/c3.l:187-230]()

## 4. Language Constructs

### 4.1 Statements

C3 supports a variety of statement types:

| Statement Type | Bison Token | Description |
|----------------|--------------|-------------|
| Control Flow | `IF`, `ELSE`, `SWITCH`, `WHILE`, `DO`, `FOR` | Standard branching and loops [resources/grammar/grammar.y:30-31]() |
| Iteration | `FOREACH`, `FOREACH_R` | Iteration over containers [resources/grammar/grammar.y:30]() |
| Error Handling | `TRY`, `CATCH` | Optional-based error management [resources/grammar/grammar.y:33]() |
| Scoping | `DEFER`, `SCOPE` | Resource and scope management [resources/grammar/grammar.y:33]() |

Sources: [resources/grammar/grammar.y:30-33]()

### 4.2 Type System

C3 supports a rich type system including primitives (e.g., `INT`, `FLOAT128`, `BOOL`), user-defined types (`STRUCT`, `UNION`, `ENUM`), and derived types like pointers and arrays.

| Type Category | Bison Token | Description |
|---------------|-------------|-------------|
| Integer | `INT`, `LONG`, `SHORT`, `CHAR`, `INT128` | Signed integers [resources/grammar/grammar.y:24-25]() |
| Unsigned | `UINT`, `ULONG`, `USHORT`, `ICHAR`, `UINT128` | Unsigned integers [resources/grammar/grammar.y:24-25]() |
| Float | `FLOAT`, `DOUBLE`, `FLOAT16`, `FLOAT128` | Floating point [resources/grammar/grammar.y:24-25]() |
| Special | `VOID`, `ANY`, `TYPEID`, `BOOL` | Built-in special types [resources/grammar/grammar.y:24-26]() |

For details, see the [Type System](#2.4) page.

Sources: [resources/grammar/grammar.y:24-27]()

## 5. Debug Symbols Generation

C3 provides comprehensive support for generating debug information (DWARF for Linux/macOS, CodeView for Windows) based on the language grammar and AST structure. This involves emitting metadata for types, variables, functions, and lexical scopes, which is crucial for effective debugging.

For details, see [Debug Symbols Generation](#5.1).

## 6. Language Features and Metaprogramming

The C3 language includes several distinctive features and metaprogramming capabilities that extend beyond a typical C-like language. These features are integrated into the grammar and supported by the compiler's semantic analysis and code generation phases. Examples include macros, generics, compile-time evaluation, attributes, contracts, and more.

For details, see [Language Features and Metaprogramming](#5.2).

## 7. Example C3 Code

### 7.1 Macros and Attributes
Macros use the `MACRO` keyword and can take attributes using the `@` prefix.
```c3
macro void @swap(&a, &b)
{
    $typeof(*a) temp = *a;
    *a = *b;
    *b = temp;
}
```
Sources: [resources/grammar/grammar.y:108](), [resources/grammar/c3.l:150]()

### 7.2 Faults and Error Handling
Faults are defined with `FAULTDEF` and handled via `try` or `catch`.
```c3
faultdef MyError { BAD_VALUE, OUT_OF_BOUNDS }

fn int! get_value(int i) {
    if (i < 0) return MyError.BAD_VALUE!;
    return i;
}
```
Sources: [resources/grammar/grammar.y:205-212](), [resources/grammar/c3.l:131]()

---

