<!-- source: DeepWiki mcp.deepwiki.com · repo chai2010/go-ast-book · page 5 Parser Generation · fetched 2026-11-17 -->

# Parser Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [appendix/a-goyacc/calc.y](appendix/a-goyacc/calc.y)
- [appendix/a-goyacc/examples/calculator/Makefile](appendix/a-goyacc/examples/calculator/Makefile)
- [appendix/a-goyacc/examples/calculator/calc.l](appendix/a-goyacc/examples/calculator/calc.l)
- [appendix/b-antlr4/Calc.g4](appendix/b-antlr4/Calc.g4)
- [appendix/b-antlr4/Makefile](appendix/b-antlr4/Makefile)
- [appendix/b-antlr4/calc/Calc.interp](appendix/b-antlr4/calc/Calc.interp)
- [appendix/b-antlr4/calc/Calc.tokens](appendix/b-antlr4/calc/Calc.tokens)
- [appendix/b-antlr4/calc/CalcLexer.interp](appendix/b-antlr4/calc/CalcLexer.interp)
- [appendix/b-antlr4/calc/CalcLexer.tokens](appendix/b-antlr4/calc/CalcLexer.tokens)

</details>



This document provides an overview of parser generation tools included in the appendices of the Go AST Book. While the main content of the book focuses on Go's built-in AST handling (covered in section [Go Syntax Tree System](#2)), this section examines alternative approaches to parsing through dedicated parser generator tools: goyacc and ANTLR4.

## Introduction to Parser Generation

Parser generation is the automated creation of parser code from formal grammar specifications. Rather than manually writing parsing logic, developers define the language grammar in a specialized format, and a parser generator tool converts this specification into executable code that can transform source text into structured data.

```mermaid
flowchart LR
    A["Grammar Definition"] --> B["Parser Generator"]
    B --> C["Generated Code"]
    D["Source Code"] --> E["Lexical Analysis"]
    C --> E
    E --> F["Syntax Analysis"]
    F --> G["Abstract Syntax Tree"]
```

Sources: 

## The Parser Generation Process

The typical parser generation workflow consists of these steps:

1. **Grammar Definition**: Specifying the language syntax in a formal notation
2. **Code Generation**: Running the generator tool to produce lexer/parser code
3. **Integration**: Combining the generated code with application logic
4. **Execution**: Using the generated parser to process input text

This approach has several advantages over manual parser implementation:
- Reduced development time
- Clearer separation of grammar and processing logic
- Use of established parsing algorithms

## goyacc: Go Implementation of Yacc

goyacc is Go's implementation of the classic Yacc (Yet Another Compiler Compiler) parser generator. It generates LALR(1) parsers from grammar specifications.

### Structure of a goyacc Grammar File

A goyacc grammar file (typically with a `.y` extension) consists of three sections separated by `%%`:

```mermaid
flowchart TD
    A["goyacc Grammar File (.y)"] --> B["Preamble (%{ ... %})" ]
    A --> C["Declarations"]
    A --> D["Grammar Rules"]
    
    B --> B1["Go code for imports"]
    B --> B2["Package declaration"]
    B --> B3["Helper functions/variables"]
    
    C --> C1["%union type definition"]
    C --> C2["%token declarations"]
    C --> C3["%type declarations"]
    
    D --> D1["Production rules"]
    D --> D2["Semantic actions in { }"]
```

Sources: [appendix/a-goyacc/calc.y:1-15]()

### Calculator Example with goyacc

The repository includes a calculator implementation using goyacc in the `appendix/a-goyacc` directory. The grammar file `calc.y` defines:

1. **Tokens**: Including numbers, identifiers, operators, and delimiters
2. **Types**: Specifying non-terminal types in the grammar
3. **Rules**: Defining the grammar production rules
4. **Actions**: Go code to execute when rules are matched

Here's an excerpt showing token and type declarations:

```mermaid
flowchart TD
    A["calc.y Grammar Structure"] --> B["Tokens"]
    A --> C["Types"]
    A --> D["Rules"]
    
    B --> B1["NUMBER (numeric value)"]
    B --> B2["ID (variable identifier)"]
    B --> B3["ADD, SUB, MUL, DIV, ABS"]
    B --> B4["LPAREN, RPAREN, ASSIGN"]
    B --> B5["EOL (end of line)"]
    
    C --> C1["exp (expression)"]
    C --> C2["factor"]
    C --> C3["term"]
    
    D --> D1["calclist (program)"]
    D --> D2["exp (expressions)"]
    D --> D3["factor (term groupings)"]
    D --> D4["term (basic elements)"]
```

Sources: [appendix/a-goyacc/calc.y:17-28]()

#### Grammar Rules and Precedence

The grammar enforces operator precedence through its hierarchical structure:

```mermaid
flowchart TD
    A["Expression Hierarchy"] --> B["exp"]
    B --> B1["factor"]
    B --> B2["exp ADD factor"]
    B --> B3["exp SUB factor"]
    
    A --> C["factor"]
    C --> C1["term"]
    C --> C2["factor MUL term"]
    C --> C3["factor DIV term"]
    
    A --> D["term"]
    D --> D1["NUMBER"]
    D --> D2["ID (variable)"]
    D --> D3["ABS term"]
    D --> D4["LPAREN exp RPAREN"]
```

Sources: [appendix/a-goyacc/calc.y:44-61]()

This structure naturally implements the correct precedence where:
- Parenthesized expressions have highest precedence
- Multiplication and division have higher precedence than addition and subtraction

#### Building the goyacc Example

The Makefile shows how to build the calculator:

```mermaid
flowchart LR
    A["calc.y"] --> B["goyacc -o calc.y.go -p calc"]
    C["calc.l"] --> D["flex"]
    B --> E["calc.y.go"]
    D --> F["calc.lex.c"]
    E --> G["go build/run"]
    F --> G
```

Sources: [appendix/a-goyacc/examples/calculator/Makefile:5-16]()

The build process involves:
1. Running goyacc to generate the parser from the grammar
2. Running flex to generate the lexer from token definitions
3. Compiling and running the resulting Go code

### Lexical Analysis with flex

The lexical analyzer defined in `calc.l` breaks the input into tokens:

```mermaid
flowchart TD
    A["calc.l Lexer Rules"] --> B["Patterns"]
    A --> C["Actions"]
    
    B --> B1["[_a-zA-Z]+ (identifiers)"]
    B --> B2["[0-9]+ (numbers)"]
    B --> B3["Operators: +, -, *, /, |"]
    B --> B4["Parentheses and ="]
    B --> B5["Whitespace and EOL"]
    
    C --> C1["return TOKEN_TYPE"]
```

Sources: [appendix/a-goyacc/examples/calculator/calc.l:13-28]()

## ANTLR4: A Modern Parser Generator

ANTLR4 (ANother Tool for Language Recognition) is a more modern parser generator that creates LL(*) parsers. It supports multiple target languages, including Go.

### ANTLR4 Grammar Structure

An ANTLR4 grammar file (with `.g4` extension) combines lexer and parser rules in a single file:

```mermaid
flowchart TD
    A["ANTLR4 Grammar File (.g4)"] --> B["Grammar Declaration"]
    A --> C["Lexer Rules (uppercase)"]
    A --> D["Parser Rules (lowercase)"]
    
    C --> C1["Token definitions"]
    C --> C2["Skip rules"]
    
    D --> D1["Production rules"]
    D --> D2["Labeled alternatives (#name)"]
```

Sources: [appendix/b-antlr4/Calc.g4:1-19]()

### Calculator Example with ANTLR4

The repository includes a calculator implementation using ANTLR4 in the `appendix/b-antlr4` directory. The grammar file `Calc.g4` defines:

1. **Lexer Rules**: Token definitions for operators, numbers, and whitespace
2. **Parser Rules**: Grammar rules for expressions with labeled alternatives

```mermaid
flowchart TD
    A["Calc.g4 Grammar"] --> B["Lexer Rules"]
    A --> C["Parser Rules"]
    
    B --> B1["MUL: '*'"]
    B --> B2["DIV: '/'"]
    B --> B3["ADD: '+'"]
    B --> B4["SUB: '-'"]
    B --> B5["NUMBER: [0-9]+"]
    B --> B6["WHITESPACE: [ \r\n\t]+ -> skip"]
    
    C --> C1["start: expression EOF"]
    C --> C2["expression"]
    C2 --> C2a["expression ('*'|'/') expression #MulDiv"]
    C2 --> C2b["expression ('+'|'-') expression #AddSub"]
    C2 --> C2c["NUMBER #Number"]
```

Sources: [appendix/b-antlr4/Calc.g4:4-19]()

#### Building the ANTLR4 Example

The Makefile shows how to generate Go code from the ANTLR4 grammar:

```mermaid
flowchart LR
    A["Calc.g4"] --> B["antlr4 -Dlanguage=Go -visitor"]
    B --> C["Generated Files"]
    C --> C1["CalcLexer.go"]
    C --> C2["CalcParser.go"]
    C --> C3["CalcVisitor.go"]
    C --> C4["Support files"]
```

Sources: [appendix/b-antlr4/Makefile:1-5]()

The build process involves:
1. Running ANTLR4 with Go as the target language
2. Generating visitor code for traversing the parse tree
3. Outputting the code to the `calc` directory

## Comparison: goyacc vs ANTLR4

Both tools serve the same general purpose but offer different approaches and features:

| Feature | goyacc | ANTLR4 |
|---------|--------|--------|
| Parser Type | LALR(1) | LL(*) with lookahead |
| Grammar Specification | Separate lexer/parser files | Combined in single file |
| Action Code | Embedded in grammar | Visitor/Listener pattern |
| Error Handling | Basic | Advanced with recovery |
| Target Languages | Go only | Multiple (including Go) |
| Learning Curve | Steeper (traditional) | More accessible (modern) |
| Grammar Style | Bottom-up | Top-down |

Sources: [appendix/a-goyacc/calc.y](), [appendix/b-antlr4/Calc.g4]()

## When to Use Each Tool

### goyacc
- When compatibility with existing Yacc/Bison grammars is important
- For traditional bottom-up parsing applications
- When tight integration with Go is required
- For developers familiar with traditional compiler construction techniques

### ANTLR4
- For new grammar development
- When sophisticated error recovery is important
- When you need to target multiple languages
- When you prefer the visitor/listener pattern for tree traversal
- For more complex language parsing needs

## Relationship to Go's AST System

While these parser generators create their own syntax representations, the principles they demonstrate align with Go's built-in AST system:

1. **Lexical Analysis**: Breaking input into tokens (similar to Go's `scanner` package)
2. **Syntax Analysis**: Building a structured representation (similar to Go's `parser` package)
3. **Tree Traversal**: Processing the resulting structure (similar to AST visitors in Go)

Understanding these parser generators provides valuable context for working with Go's native AST packages discussed in the main sections of this book.

Sources: 

## Conclusion

Parser generators like goyacc and ANTLR4 provide powerful tools for creating parsers from grammar specifications. The examples in the appendices demonstrate how these tools can be used to implement parsers for simple languages like calculators, illustrating the fundamental concepts of parsing that apply to more complex languages including Go itself.

These tools offer different approaches to the same problem, with goyacc representing a traditional LALR parsing approach and ANTLR4 offering a more modern LL(*) parsing system. The choice between them depends on specific project requirements and developer preferences.

Sources: [appendix/a-goyacc/calc.y](), [appendix/b-antlr4/Calc.g4]()