<!-- source: DeepWiki mcp.deepwiki.com · repo jd-opensource/arkdecompiler · page 5 Output Generation · fetched 2026-11-16 -->

# Output Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arkts.cpp](arkts.cpp)
- [arkts.h](arkts.h)
- [ast.h](ast.h)

</details>



This document covers the final stage of the arkdecompiler pipeline - converting the generated AST (Abstract Syntax Tree) into human-readable ArkTS source code. The output generation system takes `es2panda::ir` AST nodes and transforms them into properly formatted TypeScript/ArkTS source files.

For information about AST creation from compiler IR, see [Core Decompilation System](#3). For the complete decompilation pipeline orchestration, see [Decompilation Pipeline](#4).

## Overview

The output generation system is centered around the `ArkTSGen` class, which implements a visitor pattern to traverse AST nodes and emit corresponding source code. The system handles the conversion from internal AST representation to syntactically correct ArkTS code with proper formatting, indentation, and punctuation.

```mermaid
graph TB
    subgraph "Input AST Nodes"
        PROGRAM["es2panda::parser::Program<br/>Root AST Container"]
        BLOCKSTMT["BlockStatement<br/>Statement Collections"]
        EXPRESSIONS["Expression Nodes<br/>Binary, Unary, Call, etc."]
        STATEMENTS["Statement Nodes<br/>If, While, Try, etc."]
    end
    
    subgraph "ArkTSGen Core"
        ARKTSGEN["ArkTSGen Class<br/>Main Orchestrator"]
        EMITSTATEMENT["EmitStatement()<br/>Statement Dispatcher"]
        EMITEXPRESSION["EmitExpression()<br/>Expression Dispatcher"]
    end
    
    subgraph "Emission Methods"
        EMITIF["EmitIfStatement()"]
        EMITWHILE["EmitWhileStatement()"]
        EMITBINARY["Binary Expression Handler"]
        EMITCALL["Call Expression Handler"]
        EMITLITERAL["Literal Handlers"]
    end
    
    subgraph "Output Generation"
        STRINGSTREAM["std::stringstream<br/>Code Buffer"]
        FORMATTING["Formatting Methods<br/>Indent, Braces, etc."]
        ARKTS["ArkTS Source Code<br/>(.ts file)"]
    end
    
    PROGRAM --> ARKTSGEN
    BLOCKSTMT --> ARKTSGEN
    EXPRESSIONS --> ARKTSGEN
    STATEMENTS --> ARKTSGEN
    
    ARKTSGEN --> EMITSTATEMENT
    ARKTSGEN --> EMITEXPRESSION
    
    EMITSTATEMENT --> EMITIF
    EMITSTATEMENT --> EMITWHILE
    EMITEXPRESSION --> EMITBINARY
    EMITEXPRESSION --> EMITCALL
    EMITEXPRESSION --> EMITLITERAL
    
    EMITIF --> STRINGSTREAM
    EMITWHILE --> STRINGSTREAM
    EMITBINARY --> STRINGSTREAM
    EMITCALL --> STRINGSTREAM
    EMITLITERAL --> STRINGSTREAM
    
    STRINGSTREAM --> FORMATTING
    FORMATTING --> ARKTS
```

*Sources: arkts.h:1-249, arkts.cpp:1-829*

## ArkTSGen Class Architecture

The `ArkTSGen` class serves as the main controller for output generation. It maintains internal state for formatting and provides a comprehensive set of methods for emitting different types of AST nodes.

```mermaid
graph TB
    subgraph "ArkTSGen Class Structure"
        CONSTRUCTOR1["ArkTSGen(BlockStatement*, StringView)<br/>Program Mode"]
        CONSTRUCTOR2["ArkTSGen(AstNode*)<br/>Single Node Mode"]
        
        subgraph "Core Emission Methods"
            EMITSTATEMENT["EmitStatement(AstNode*)<br/>Statement Dispatcher"]
            EMITEXPRESSION["EmitExpression(AstNode*)<br/>Expression Dispatcher"]
            EMITBLOCK["EmitBlockStatement(AstNode*)"]
        end
        
        subgraph "Statement Emitters"
            EMITIF["EmitIfStatement()"]
            EMITWHILE["EmitWhileStatement()"]
            EMITDOWHILE["EmitDoWhileStatement()"]
            EMITTRY["EmitTryStatement()"]
            EMITFUNC["EmitFunctionDeclaration()"]
            EMITVAR["EmitVariableDeclarationStatement()"]
            EMITRETURN["EmitReturnStatement()"]
        end
        
        subgraph "Expression Emitters"
            BINARY["Binary Expression"]
            UNARY["Unary Expression"]
            CALL["Call Expression"]
            MEMBER["Member Expression"]
            OBJECT["Object Expression"]
            ARRAY["Array Expression"]
            LITERALS["Literal Types"]
        end
        
        subgraph "Formatting Utilities"
            WRITEBRACE["writeLeftBrace()/writeRightBrace()"]
            WRITEINDENT["writeIndent()/writeNewLine()"]
            WRITEPUNCT["writeComma()/writeSpace()"]
            WRITEKEYWORD["writeKeyWords(string)"]
        end
        
        subgraph "State Management"
            INDENT["indent_<br/>Current Indentation Level"]
            STRINGSTREAM["ss_<br/>Output String Stream"]
            DUMPNODEONLY["dumpNodeOnly_<br/>Mode Flag"]
        end
    end
    
    CONSTRUCTOR1 --> EMITSTATEMENT
    CONSTRUCTOR2 --> EMITSTATEMENT
    
    EMITSTATEMENT --> EMITIF
    EMITSTATEMENT --> EMITWHILE
    EMITSTATEMENT --> EMITDOWHILE
    EMITSTATEMENT --> EMITTRY
    EMITSTATEMENT --> EMITFUNC
    EMITSTATEMENT --> EMITVAR
    EMITSTATEMENT --> EMITRETURN
    
    EMITEXPRESSION --> BINARY
    EMITEXPRESSION --> UNARY
    EMITEXPRESSION --> CALL
    EMITEXPRESSION --> MEMBER
    EMITEXPRESSION --> OBJECT
    EMITEXPRESSION --> ARRAY
    EMITEXPRESSION --> LITERALS
    
    EMITIF --> WRITEBRACE
    EMITWHILE --> WRITEBRACE
    EMITFUNC --> WRITEINDENT
    EMITVAR --> WRITEKEYWORD
    
    WRITEBRACE --> STRINGSTREAM
    WRITEINDENT --> STRINGSTREAM
    WRITEPUNCT --> STRINGSTREAM
    WRITEKEYWORD --> STRINGSTREAM
    
    INDENT --> WRITEINDENT
    DUMPNODEONLY --> EMITSTATEMENT
```

*Sources: arkts.h:26-246, arkts.cpp:5-13*

## Statement Emission System

The statement emission system uses a switch-based dispatcher that routes different AST node types to specialized emission methods. Each method handles the specific syntax and formatting requirements for its statement type.

| Statement Type | Handler Method | Key Features |
|---|---|---|
| `BLOCK_STATEMENT` | `EmitBlockStatement()` | Iterates through child statements |
| `IF_STATEMENT` | `EmitIfStatement()` | Handles if/else blocks, empty block detection |
| `WHILE_STATEMENT` | `EmitWhileStatement()` | Loop condition and body formatting |
| `DO_WHILE_STATEMENT` | `EmitDoWhileStatement()` | Post-condition loop syntax |
| `TRY_STATEMENT` | `EmitTryStatement()` | Try/catch blocks with error parameter |
| `FUNCTION_DECLARATION` | `EmitFunctionDeclaration()` | Function signature and body |
| `VARIABLE_DECLARATION` | `EmitVariableDeclarationStatement()` | const/let/var with declarators |
| `RETURN_STATEMENT` | `EmitReturnStatement()` | Return keyword and expression |
| `EXPRESSION_STATEMENT` | `EmitExpressionStatement()` | Expression with trailing semicolon |

```mermaid
graph LR
    subgraph "Statement Dispatch Flow"
        ASTNODE["AstNode*<br/>Input Statement"]
        SWITCH["switch(node->Type())<br/>Type-based Dispatch"]
        
        subgraph "Control Flow Statements"
            IF["AstNodeType::IF_STATEMENT<br/>EmitIfStatement()"]
            WHILE["AstNodeType::WHILE_STATEMENT<br/>EmitWhileStatement()"]
            TRY["AstNodeType::TRY_STATEMENT<br/>EmitTryStatement()"]
        end
        
        subgraph "Declaration Statements"
            FUNC["AstNodeType::FUNCTION_DECLARATION<br/>EmitFunctionDeclaration()"]
            VAR["AstNodeType::VARIABLE_DECLARATION<br/>EmitVariableDeclarationStatement()"]
        end
        
        subgraph "Simple Statements"
            RETURN["AstNodeType::RETURN_STATEMENT<br/>EmitReturnStatement()"]
            EXPR["AstNodeType::EXPRESSION_STATEMENT<br/>EmitExpressionStatement()"]
            BREAK["AstNodeType::BREAK_STATEMENT<br/>EmitBreakStatement()"]
        end
        
        subgraph "Output Generation"
            KEYWORDS["writeKeyWords()<br/>Language Keywords"]
            BRACES["writeBraces()<br/>Block Delimiters"]
            SEMICOLON["writeTrailingSemicolon()<br/>Statement Terminators"]
        end
    end
    
    ASTNODE --> SWITCH
    SWITCH --> IF
    SWITCH --> WHILE
    SWITCH --> TRY
    SWITCH --> FUNC
    SWITCH --> VAR
    SWITCH --> RETURN
    SWITCH --> EXPR
    SWITCH --> BREAK
    
    IF --> KEYWORDS
    WHILE --> KEYWORDS
    FUNC --> KEYWORDS
    VAR --> KEYWORDS
    RETURN --> KEYWORDS
    
    IF --> BRACES
    WHILE --> BRACES
    TRY --> BRACES
    FUNC --> BRACES
    
    RETURN --> SEMICOLON
    EXPR --> SEMICOLON
    BREAK --> SEMICOLON
```

*Sources: arkts.cpp:527-615, arkts.cpp:435-525*

## Expression Emission System

The expression emission system handles the conversion of expression AST nodes to their corresponding ArkTS syntax. It supports a wide range of expression types from simple literals to complex object and array expressions.

```mermaid
graph TB
    subgraph "Expression Types and Handlers"
        ASTNODE["Expression AstNode*"]
        DISPATCH["EmitExpression()<br/>Type Dispatcher"]
        
        subgraph "Arithmetic & Logical"
            BINARY["BINARY_EXPRESSION<br/>+, -, *, /, ==, !=, etc."]
            UNARY["UNARY_EXPRESSION<br/>!, -, +, typeof"]
            ASSIGN["ASSIGNMENT_EXPRESSION<br/>=, +=, -=, etc."]
        end
        
        subgraph "Literals & Identifiers"
            IDENTIFIER["IDENTIFIER<br/>Variable Names"]
            NUMBER["NUMBER_LITERAL<br/>Numeric Values"]
            STRING["STRING_LITERAL<br/>String Values"]
            BOOLEAN["BOOLEAN_LITERAL<br/>true/false"]
            NULL["NULL_LITERAL<br/>null"]
            BIGINT["BIGINT_LITERAL<br/>BigInt Values"]
        end
        
        subgraph "Complex Expressions"
            CALL["CALL_EXPRESSION<br/>Function Calls"]
            MEMBER["MEMBER_EXPRESSION<br/>Property Access"]
            OBJECT["OBJECT_EXPRESSION<br/>Object Literals"]
            ARRAY["ARRAY_EXPRESSION<br/>Array Literals"]
            NEW["NEW_EXPRESSION<br/>Constructor Calls"]
            SPREAD["SPREAD_ELEMENT<br/>...args"]
        end
        
        subgraph "Token Conversion"
            TOKENTOSTRING["TokenToString()<br/>Operator Conversion"]
            SERIALIZESTRING["SerializeString()<br/>String Formatting"]
            SERIALIZENUMBER["SerializeNumber()<br/>Number Formatting"]
        end
    end
    
    ASTNODE --> DISPATCH
    
    DISPATCH --> BINARY
    DISPATCH --> UNARY
    DISPATCH --> ASSIGN
    DISPATCH --> IDENTIFIER
    DISPATCH --> NUMBER
    DISPATCH --> STRING
    DISPATCH --> BOOLEAN
    DISPATCH --> NULL
    DISPATCH --> BIGINT
    DISPATCH --> CALL
    DISPATCH --> MEMBER
    DISPATCH --> OBJECT
    DISPATCH --> ARRAY
    DISPATCH --> NEW
    DISPATCH --> SPREAD
    
    BINARY --> TOKENTOSTRING
    UNARY --> TOKENTOSTRING
    ASSIGN --> TOKENTOSTRING
    STRING --> SERIALIZESTRING
    NUMBER --> SERIALIZENUMBER
```

*Sources: arkts.cpp:96-302*

## Code Formatting and Output Structure

The formatting system maintains proper indentation, spacing, and punctuation throughout the generated code. The `ArkTSGen` class includes numerous utility methods for consistent code formatting.

| Formatting Method | Purpose | Usage |
|---|---|---|
| `writeIndent()` | Current indentation level | Applied before each statement |
| `writeNewLine()` | Line termination | After blocks and statements |
| `writeTrailingSemicolon()` | Statement termination | After expression statements |
| `writeLeftBrace()` / `writeRightBrace()` | Block delimiters | For function bodies, if blocks, etc. |
| `writeLeftParentheses()` / `writeRightParentheses()` | Expression grouping | Function calls, if conditions |
| `writeComma()` | Element separation | Function arguments, array elements |
| `writeSpace()` | Token separation | Between operators and operands |

The indentation system uses a simple integer counter (`indent_`) with a configurable single indentation width (`singleindent_ = 2`). Block statements increase the indentation level, and closing braces restore the previous level.

```mermaid
graph LR
    subgraph "Formatting Flow Example"
        IFSTATEMENT["if (condition) {<br/>  statement1;<br/>  statement2;<br/>}"]
        
        subgraph "Method Calls"
            WRITEKEYWORD1["writeKeyWords('if')"]
            WRITELEFTPAREN["writeLeftParentheses()"]
            EMITCONDITION["EmitExpression(test)"]
            WRITERIGHTPAREN["writeRightParentheses()"]
            WRITELEFTBRACE["writeLeftBrace()"]
            WRITENEWLINE1["writeNewLine()"]
            INCREMENTINDENT["indent_ += singleindent_"]
            EMITBODY["EmitStatement(body)"]
            DECREMENTINDENT["indent_ -= singleindent_"]
            WRITEINDENT["writeIndent()"]
            WRITERIGHTBRACE["writeRightBrace()"]
            WRITENEWLINE2["writeNewLine()"]
        end
    end
    
    WRITEKEYWORD1 --> WRITELEFTPAREN
    WRITELEFTPAREN --> EMITCONDITION
    EMITCONDITION --> WRITERIGHTPAREN
    WRITERIGHTPAREN --> WRITELEFTBRACE
    WRITELEFTBRACE --> WRITENEWLINE1
    WRITENEWLINE1 --> INCREMENTINDENT
    INCREMENTINDENT --> EMITBODY
    EMITBODY --> DECREMENTINDENT
    DECREMENTINDENT --> WRITEINDENT
    WRITEINDENT --> WRITERIGHTBRACE
    WRITERIGHTBRACE --> WRITENEWLINE2
```

*Sources: arkts.cpp:30-94, arkts.cpp:435-475*

## Integration with Parser Program

The output generation system integrates with the `es2panda::parser::Program` container that holds the complete AST structure. The `ArkTSGen` constructor accepts either a complete program or individual AST nodes for targeted emission.

```mermaid
graph TB
    subgraph "Integration Points"
        PARSERPROGRAM["es2panda::parser::Program<br/>Complete AST Container"]
        BLOCKSTATEMENT["BlockStatement*<br/>Root Statement Collection"]
        SOURCEVIEW["util::StringView<br/>Original Source Context"]
        
        subgraph "ArkTSGen Initialization"
            CONSTRUCTOR["ArkTSGen(BlockStatement*, StringView)<br/>Full Program Mode"]
            SINGLENODE["ArkTSGen(AstNode*)<br/>Single Node Mode"]
        end
        
        subgraph "Output Generation"
            SERIALIZEOBJECT["SerializeObject()<br/>AST Traversal"]
            EMITSTATEMENT["EmitStatement()<br/>Node Processing"]
            STRINGSTREAM["std::stringstream<br/>Output Buffer"]
            FINALOUTPUT["std::string<br/>Generated ArkTS Code"]
        end
    end
    
    PARSERPROGRAM --> BLOCKSTATEMENT
    BLOCKSTATEMENT --> CONSTRUCTOR
    SOURCEVIEW --> CONSTRUCTOR
    
    CONSTRUCTOR --> SERIALIZEOBJECT
    SINGLENODE --> EMITSTATEMENT
    
    SERIALIZEOBJECT --> EMITSTATEMENT
    EMITSTATEMENT --> STRINGSTREAM
    STRINGSTREAM --> FINALOUTPUT
```

*Sources: arkts.h:146-147, arkts.cpp:5-13*

## Error Handling and Debugging

The output generation system includes error handling for unsupported AST node types and debugging output for tracking the emission process. Debug statements are embedded throughout the emission methods to trace execution flow.

The system calls `handleError()` when encountering null nodes or unsupported AST node types, ensuring that decompilation failures are properly reported rather than producing malformed output.

*Sources: arkts.cpp:98-99, arkts.cpp:299-300, arkts.cpp:529-531, arkts.cpp:604-606*

---

