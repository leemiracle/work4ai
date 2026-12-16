<!-- source: DeepWiki mcp.deepwiki.com · repo KhronosGroup/glslang · page 3 Frontend Parsing · fetched 2026-11-17 -->

# Frontend Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SPIRV/GLSL.ext.KHR.h](SPIRV/GLSL.ext.KHR.h)
- [SPIRV/GlslangToSpv.cpp](SPIRV/GlslangToSpv.cpp)
- [SPIRV/SpvBuilder.cpp](SPIRV/SpvBuilder.cpp)
- [SPIRV/SpvBuilder.h](SPIRV/SpvBuilder.h)
- [SPIRV/SpvPostProcess.cpp](SPIRV/SpvPostProcess.cpp)
- [SPIRV/doc.cpp](SPIRV/doc.cpp)
- [SPIRV/spirv.hpp](SPIRV/spirv.hpp)
- [SPIRV/spvIR.h](SPIRV/spvIR.h)
- [Test/badMacroArgs.frag](Test/badMacroArgs.frag)
- [Test/baseResults/badMacroArgs.frag.out](Test/baseResults/badMacroArgs.frag.out)
- [Test/baseResults/cppComplexExpr.vert.out](Test/baseResults/cppComplexExpr.vert.out)
- [Test/baseResults/cppNest.vert.out](Test/baseResults/cppNest.vert.out)
- [Test/baseResults/cppSimple.vert.out](Test/baseResults/cppSimple.vert.out)
- [Test/cppComplexExpr.vert](Test/cppComplexExpr.vert)
- [Test/cppIndent.vert](Test/cppIndent.vert)
- [Test/cppNest.vert](Test/cppNest.vert)
- [Test/cppSimple.vert](Test/cppSimple.vert)
- [glslang/Include/Common.h](glslang/Include/Common.h)
- [glslang/Include/Types.h](glslang/Include/Types.h)
- [glslang/Include/intermediate.h](glslang/Include/intermediate.h)
- [glslang/MachineIndependent/Initialize.cpp](glslang/MachineIndependent/Initialize.cpp)
- [glslang/MachineIndependent/Intermediate.cpp](glslang/MachineIndependent/Intermediate.cpp)
- [glslang/MachineIndependent/ParseHelper.cpp](glslang/MachineIndependent/ParseHelper.cpp)
- [glslang/MachineIndependent/ParseHelper.h](glslang/MachineIndependent/ParseHelper.h)
- [glslang/MachineIndependent/Scan.cpp](glslang/MachineIndependent/Scan.cpp)
- [glslang/MachineIndependent/Scan.h](glslang/MachineIndependent/Scan.h)
- [glslang/MachineIndependent/Versions.cpp](glslang/MachineIndependent/Versions.cpp)
- [glslang/MachineIndependent/Versions.h](glslang/MachineIndependent/Versions.h)
- [glslang/MachineIndependent/glslang.y](glslang/MachineIndependent/glslang.y)
- [glslang/MachineIndependent/glslang_tab.cpp](glslang/MachineIndependent/glslang_tab.cpp)
- [glslang/MachineIndependent/glslang_tab.cpp.h](glslang/MachineIndependent/glslang_tab.cpp.h)
- [glslang/MachineIndependent/intermOut.cpp](glslang/MachineIndependent/intermOut.cpp)
- [glslang/MachineIndependent/linkValidate.cpp](glslang/MachineIndependent/linkValidate.cpp)
- [glslang/MachineIndependent/localintermediate.h](glslang/MachineIndependent/localintermediate.h)
- [glslang/MachineIndependent/preprocessor/Pp.cpp](glslang/MachineIndependent/preprocessor/Pp.cpp)
- [glslang/MachineIndependent/preprocessor/PpAtom.cpp](glslang/MachineIndependent/preprocessor/PpAtom.cpp)
- [glslang/MachineIndependent/preprocessor/PpContext.cpp](glslang/MachineIndependent/preprocessor/PpContext.cpp)
- [glslang/MachineIndependent/preprocessor/PpContext.h](glslang/MachineIndependent/preprocessor/PpContext.h)
- [glslang/MachineIndependent/preprocessor/PpScanner.cpp](glslang/MachineIndependent/preprocessor/PpScanner.cpp)
- [glslang/MachineIndependent/preprocessor/PpTokens.cpp](glslang/MachineIndependent/preprocessor/PpTokens.cpp)
- [glslang/MachineIndependent/preprocessor/PpTokens.h](glslang/MachineIndependent/preprocessor/PpTokens.h)
- [gtests/Spv.FromFile.cpp](gtests/Spv.FromFile.cpp)

</details>



This page documents the front-end parsing infrastructure in glslang, which is responsible for transforming shader source code (GLSL or HLSL) into an internal Abstract Syntax Tree (AST) representation. This is the first major phase in the shader compilation pipeline, preceding the Intermediate Representation (IR) generation and SPIR-V code generation.

For information about the Intermediate Representation that parsing produces, see [Intermediate Representation](#4). For details on HLSL-specific parsing, see [HLSL Parsing](#3.2).

## 1. Frontend Parsing Architecture

The frontend parsing subsystem in glslang consists of several components that work together to process shader source code:

```mermaid
flowchart TD
    ShaderSource["Shader Source Code"]
    PP["Preprocessor (Pp.cpp)"]
    Scanner["Scanner/Lexer (Scan.cpp)"]
    Parser["Parser (glslang.y)"]
    SymbolTable["Symbol Table (SymbolTable.cpp)"]
    AST["Abstract Syntax Tree"]
    
    ShaderSource --> PP
    PP --> Scanner
    Scanner --> Parser
    Parser <--> SymbolTable
    Parser --> AST

    subgraph ParseContext
        direction TB
        ParseHelper["ParseHelper (ParseHelper.cpp)"]
        Tokens["Token Processing"]
        ErrorHandling["Error Reporting"]
        
        ParseHelper --- Tokens
        ParseHelper --- ErrorHandling
    end

    Parser <--> ParseContext
```

**Diagram: Frontend Parsing Architecture**

The parsing process involves the following key components:

1. **Preprocessor**: Handles directives like `#include`, `#define`, and conditional compilation.
2. **Scanner/Lexer**: Breaks down the preprocessed source into tokens.
3. **Parser**: Applies grammar rules to build an Abstract Syntax Tree (AST).
4. **Parse Context**: Provides helper functions and state for the parsing process.
5. **Symbol Table**: Tracks identifiers, their types, and scopes.

Sources: [glslang/MachineIndependent/ParseHelper.cpp:186-203](), [glslang/MachineIndependent/preprocessor/Pp.cpp](), [glslang/MachineIndependent/Scan.cpp]()

## 2. Parsing Process

The following diagram shows the detailed sequence of how shader code moves through the parsing pipeline:

```mermaid
sequenceDiagram
    participant Client as Client Code
    participant TParseContext as TParseContext
    participant TPpContext as TPpContext
    participant TInputScanner as TInputScanner
    participant yy as Parser (yyparse)
    participant ST as Symbol Table
    
    Client->>TParseContext: parseShaderStrings()
    activate TParseContext
    TParseContext->>TPpContext: setInput()
    activate TPpContext
    TParseContext->>yy: yyparse()
    activate yy
    
    loop For each token
        yy->>TPpContext: Get next token
        TPpContext->>TInputScanner: Read
        TInputScanner-->>TPpContext: Token
        
        alt Token requires symbol lookup
            yy->>ST: Find symbol
            ST-->>yy: Symbol info
        end
        
        yy->>TParseContext: Build AST node
    end
    
    yy-->>TParseContext: Return success/fail
    deactivate yy
    TParseContext->>TParseContext: finish()
    TParseContext-->>Client: Return result
    deactivate TParseContext
```

**Diagram: Parsing Process Sequence**

The primary entry point for the parsing process is the `parseShaderStrings` method in `TParseContext`, which:

1. Sets up the preprocessor context with the input source code
2. Calls the Bison-generated `yyparse` function to initiate parsing
3. Processes tokens and builds the AST
4. Performs final processing with the `finish` method

Sources: [glslang/MachineIndependent/ParseHelper.cpp:192-203](), [glslang/MachineIndependent/glslang.y]()

## 3. Key Components

### 3.1 Preprocessor

The preprocessor handles preprocessing directives in the shader source before actual parsing begins. It handles:

- Macro definitions and expansions
- Conditional compilation (`#ifdef`, `#if`, etc.)
- File inclusion
- Pragma directives

The preprocessor is implemented primarily in `Pp.cpp` and related files in the `preprocessor` directory. It's controlled by the `TPpContext` class, which maintains the preprocessor state.

Sources: [glslang/MachineIndependent/preprocessor/Pp.cpp](), [glslang/MachineIndependent/preprocessor/PpContext.h]()

### 3.2 Scanner/Lexer

The scanner (or lexer) reads the preprocessed input and converts it into a stream of tokens for the parser. It handles:

- Identifying lexical tokens (identifiers, literals, operators, etc.)
- Tracking source locations for error reporting
- Handling whitespace and comments

The lexical scanner is implemented in `Scan.cpp` and is defined with the `TInputScanner` class. The scanner and preprocessor work closely together.

Sources: [glslang/MachineIndependent/Scan.cpp](), [glslang/MachineIndependent/Scan.h]()

### 3.3 Parser

The parser is the core of the frontend processing. It:

- Applies grammar rules to the token stream
- Builds the Abstract Syntax Tree (AST)
- Performs semantic checking during parsing
- Reports syntax errors

The parser is generated from the grammar defined in `glslang.y` using Bison. The grammar file defines productions for all GLSL language constructs. The generated parser function is `yyparse()`, which is called from `parseShaderStrings()`.

```
Sample Grammar Rules (simplified):

translation_unit:
    external_declaration
    | translation_unit external_declaration

external_declaration:
    function_definition
    | declaration
```

Sources: [glslang/MachineIndependent/glslang.y](), [glslang/MachineIndependent/glslang_tab.cpp]()

### 3.4 Parse Context

The `TParseContext` class provides a context for the parsing process, including:

- Error reporting and recovery
- Symbol table management
- Type checking
- Setting up built-in functions and variables
- Handling language-specific features

It's a critical component that holds the state needed throughout the parsing process and provides helper functions for the parser.

The context is implemented in `ParseHelper.cpp` and its header.

Sources: [glslang/MachineIndependent/ParseHelper.cpp](), [glslang/MachineIndependent/ParseHelper.h]()

## 4. Symbol Table

The symbol table is a key data structure that:

- Tracks all identifiers (variables, functions, types, etc.)
- Manages scoping information
- Stores type information
- Facilitates name lookup during parsing

The symbol table is implemented in `SymbolTable.cpp` and is represented by the `TSymbolTable` class. It works closely with the parse context.

```mermaid
classDiagram
    class TSymbolTable {
        +push()
        +pop()
        +find()
        +insert()
        +insertBuilder()
        +copyUpDeferredInsert()
        +makeGlobalBuiltins()
    }
    
    class TSymbol {
        +getUniqueId()
        +getName()
        +getType()
    }
    
    class TVariable {
        +getConstArray()
        +getQualifier()
    }
    
    class TFunction {
        +getReturnType()
        +getParamCount()
    }
    
    TSymbolTable --> "0..*" TSymbol : contains
    TSymbol <|-- TVariable
    TSymbol <|-- TFunction
```

**Diagram: Symbol Table Class Structure**

Sources: [glslang/MachineIndependent/SymbolTable.cpp](), [glslang/MachineIndependent/ParseHelper.cpp:429-437]()

## 5. Error Handling

The frontend parsing system includes extensive error handling mechanisms:

1. **Error Detection**: The parser detects and reports syntax errors during parsing.
2. **Error Messages**: The parse context provides formatting and output of error messages.
3. **Recovery**: The system attempts to continue parsing after errors to find as many issues as possible.

Error handling is primarily implemented in the `TParseContext` class with methods like:

```cpp
void TParseContext::error(const TSourceLoc& loc, const char* message, const char* token)
void TParseContext::warn(const TSourceLoc& loc, const char* message, const char* token)
void TParseContext::ppError(const TSourceLoc& loc, const char* message, const char* token)
```

Sources: [glslang/MachineIndependent/ParseHelper.cpp:206-215]()

## 6. Integration with Downstream Stages

After the frontend parsing is complete, the resulting AST is ready for:

1. **Validation**: Checking for semantic errors and constraints
2. **Optimization**: Optional transformations on the AST
3. **IR Generation**: Converting the AST to glslang's Intermediate Representation
4. **SPIR-V Generation**: Final code generation for Vulkan/OpenGL consumption

The main integration point is the `TIntermediate` class, which the parser populates with the AST. This class then serves as the basis for all subsequent compilation stages.

Sources: [glslang/MachineIndependent/Intermediate.cpp](), [glslang/MachineIndependent/localintermediate.h]()

## 7. Initialization Process

Before parsing begins, the system initializes:

1. **Built-in Functions**: Sets up signatures for all built-in functions
2. **Built-in Variables**: Registers built-in variables like `gl_Position`
3. **Extension Support**: Prepares for handling extensions encountered in code
4. **Version/Profile Support**: Sets up environment based on language version and profile

This initialization process is critical to properly parse language features that depend on built-ins and extensions.

Sources: [glslang/MachineIndependent/Initialize.cpp](), [glslang/MachineIndependent/Versions.cpp]()

---

The frontend parsing system in glslang is a sophisticated multi-stage pipeline that transforms shader source code into an AST while providing robust error checking and recovery. It forms the foundation upon which the rest of the shader compilation process is built.

---

