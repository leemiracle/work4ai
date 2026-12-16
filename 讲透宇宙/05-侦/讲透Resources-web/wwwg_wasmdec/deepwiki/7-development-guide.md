<!-- source: DeepWiki mcp.deepwiki.com · repo wwwg/wasmdec · page 7 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/decompiler/DecompilerCtx.h](src/decompiler/DecompilerCtx.h)
- [src/parsers/nop.cc](src/parsers/nop.cc)
- [src/parsers/parser.cc](src/parsers/parser.cc)
- [src/parsers/parser.h](src/parsers/parser.h)
- [src/wasm/WasmContext.cc](src/wasm/WasmContext.cc)
- [src/wasm/WasmContext.h](src/wasm/WasmContext.h)
- [src/wasm/WasmUtils.cc](src/wasm/WasmUtils.cc)
- [src/wasm/WasmUtils.h](src/wasm/WasmUtils.h)

</details>



This document provides guidance for developers who want to understand, modify, or extend the wasmdec codebase. It covers the development environment setup, code organization patterns, key extension points, and debugging practices.

For information about using wasmdec as an end user, see [Getting Started](#2). For details about the overall system architecture, see [Architecture](#3). For comprehensive documentation of individual components, see [Core Decompilation Engine](#4).

## Development Environment Setup

### Repository Structure

The wasmdec codebase follows a modular organization that separates concerns across different functional areas:

```mermaid
graph TD
    subgraph "Repository Root"
        GITIGNORE[".gitignore<br/>Build artifacts exclusion"]
        MAKEFILE["Makefile<br/>Build orchestration"]
        INSTALL["install.sh<br/>Installation script"]
    end
    
    subgraph "Source Code"
        SRC_DIR["src/"]
        PARSERS["src/parsers/<br/>Expression parsing system"]
        WASM["src/wasm/<br/>WASM utilities and context"]
        CONVERT["src/convert/<br/>WASM to C conversion"]
        DECOMPILER["src/decompiler/<br/>Core decompilation logic"]
    end
    
    subgraph "Build Outputs"
        OUT_DIR["out/<br/>Compilation artifacts"]
        RELEASE_DIR["release/<br/>Distribution packages"]
        EMCC_OUT["emcc_out/<br/>WebAssembly build outputs"]
    end
    
    subgraph "Generated Files"
        OUT_C["out.c<br/>Decompilation output"]
        BINARY["wasmdec<br/>CLI executable"]
        LIB_SO["libbinaryen.so<br/>Runtime library"]
    end
    
    SRC_DIR --> PARSERS
    SRC_DIR --> WASM
    SRC_DIR --> CONVERT
    SRC_DIR --> DECOMPILER
    
    MAKEFILE --> OUT_DIR
    MAKEFILE --> RELEASE_DIR
    MAKEFILE --> EMCC_OUT
```

Sources: [.gitignore:1-15]()

### Build Artifacts and Exclusions

The development environment generates several categories of build artifacts that are excluded from version control:

| Category | Files | Purpose |
|----------|-------|---------|
| Compilation | `*.o`, `*.bin` | Intermediate object files |
| Executables | `wasmdec`, `release/wasmdec` | Built CLI tools |
| Libraries | `libbinaryen.so`, `release/libbinaryen.so` | Runtime dependencies |
| Output | `out.c`, `wasmdec*.wast` | Generated decompilation results |
| Packages | `release*.tar.gz`, `wasmdec*.tar.gz` | Distribution archives |
| Debug | `.gdb_history`, `wasmdec*.map` | Debugging information |
| Web Build | `emcc_out/` | Emscripten WebAssembly outputs |

Sources: [.gitignore:1-15]()

## Core Code Organization

### Expression Processing Architecture

The parser system implements a centralized dispatch pattern where the main `expression` function routes different WASM expression types to specialized handlers:

```mermaid
graph TD
    subgraph "Central Dispatcher"
        EXPR_FUNC["wasmdec::parsers::expression()<br/>parser.cc:4"]
    end
    
    subgraph "Expression Type Handlers"
        BLOCK_H["block(Context*, Expression*)<br/>Block expressions"]
        BINARY_H["binary(Context*, Expression*)<br/>Binary operations"]
        CALL_H["call(Context*, Expression*)<br/>Function calls"]
        IF_H["_if(Context*, Expression*)<br/>Conditional expressions"]
        LOAD_H["load(Context*, Expression*)<br/>Memory load operations"]
        STORE_H["store(Context*, Expression*)<br/>Memory store operations"]
        CONST_H["_const(Context*, Expression*)<br/>Constant values"]
        UNARY_H["unary(Context*, Expression*)<br/>Unary operations"]
    end
    
    subgraph "WASM Expression Types"
        BLOCK_TYPE["Block"]
        BINARY_TYPE["Binary"]
        CALL_TYPE["Call"]
        IF_TYPE["If"]
        LOAD_TYPE["Load"]
        STORE_TYPE["Store"]
        CONST_TYPE["Const"]
        UNARY_TYPE["Unary"]
    end
    
    EXPR_FUNC --> BLOCK_H
    EXPR_FUNC --> BINARY_H
    EXPR_FUNC --> CALL_H
    EXPR_FUNC --> IF_H
    EXPR_FUNC --> LOAD_H
    EXPR_FUNC --> STORE_H
    EXPR_FUNC --> CONST_H
    EXPR_FUNC --> UNARY_H
    
    BLOCK_TYPE --> EXPR_FUNC
    BINARY_TYPE --> EXPR_FUNC
    CALL_TYPE --> EXPR_FUNC
    IF_TYPE --> EXPR_FUNC
    LOAD_TYPE --> EXPR_FUNC
    STORE_TYPE --> EXPR_FUNC
    CONST_TYPE --> EXPR_FUNC
    UNARY_TYPE --> EXPR_FUNC
```

Sources: [src/parsers/parser.h:8-35](), [src/parsers/parser.cc:4-56]()

### Context Management System

The context system provides state management across different scopes of the decompilation process:

```mermaid
graph LR
    subgraph "Context Types"
        GLOBAL_CTX["Context(Module*)<br/>Global scope<br/>WasmContext.cc:17"]
        FUNC_CTX["Context(Function*, Module*, DecompilerCtx*)<br/>Function scope<br/>WasmContext.cc:4"]
    end
    
    subgraph "Context State"
        IS_GLOBAL["isGlobal: bool<br/>Scope identifier"]
        DEPTH["depth: int<br/>Expression nesting level"]
        FUNCTION["fn: Function*<br/>Current function context"]
        MODULE["mod: Module*<br/>Current module context"]
        DECOMP_CTX["dctx: DecompilerCtx*<br/>Decompiler state"]
    end
    
    subgraph "Processing State"
        LAST_SET["lastSetLocal: int<br/>Recent local variable"]
        LAST_EXPR["lastExpr: Expression*<br/>Previous expression"]
        FUNC_LEVEL["functionLevelExpression: bool<br/>Top-level detection"]
        IF_CONDITION["isIfCondition: bool<br/>Conditional context"]
    end
    
    GLOBAL_CTX --> IS_GLOBAL
    GLOBAL_CTX --> MODULE
    FUNC_CTX --> FUNCTION
    FUNC_CTX --> MODULE
    FUNC_CTX --> DECOMP_CTX
    
    IS_GLOBAL --> DEPTH
    FUNCTION --> LAST_SET
    MODULE --> LAST_EXPR
    DECOMP_CTX --> FUNC_LEVEL
    DEPTH --> IF_CONDITION
```

Sources: [src/wasm/WasmContext.h:11-28](), [src/wasm/WasmContext.cc:4-21]()

## Extending the Parser System

### Adding New Expression Handlers

To add support for new WASM expression types, developers follow this pattern:

1. **Declare the handler function** in [src/parsers/parser.h:8-35]()
2. **Implement the handler** in a separate `.cc` file following the pattern in [src/parsers/nop.cc:1-6]()
3. **Register the handler** in the central dispatcher [src/parsers/parser.cc:4-56]()

Example handler implementation pattern:
```cpp
// Following the pattern from nop.cc
string wasmdec::parsers::new_expression_type(Context* ctx, Expression* ex) {
    // Cast to specific expression type
    // Process expression using ctx for state
    // Return C code string with proper indentation using util::tab()
}
```

### Utility Functions for Parser Development

The `util` class provides essential helper functions for parser development:

| Function | Purpose | Usage Pattern |
|----------|---------|---------------|
| `tab(int)` | Code indentation | `util::tab(ctx->depth) + "code"` |
| `getLiteralValue(Literal*)` | Convert WASM literals to C | Type-safe literal conversion |
| `getLocalIndex(Function*, int)` | Local variable indexing | Account for parameter offset |
| `getAddrStr(Address*)` | Memory address formatting | Hexadecimal address representation |
| `resolveFType(Module*, Name)` | Function type resolution | Type signature lookup |

Sources: [src/wasm/WasmUtils.h:9-20](), [src/wasm/WasmUtils.cc:4-66]()

## Development Patterns and Conventions

### Context-Aware Processing

All parser functions receive a `Context*` parameter that provides:

- **Scope information**: Global vs function-level processing
- **Nesting depth**: For proper code indentation via `ctx->depth`
- **Module state**: Access to WASM module structure
- **Function state**: Current function being processed
- **Decompiler state**: Shared processing context

```mermaid
graph TD
    subgraph "Context Usage Pattern"
        PARSER_FUNC["Parser Function"]
        CHECK_SCOPE["Check ctx->isGlobal"]
        ACCESS_MODULE["Access ctx->mod"]
        ACCESS_FUNCTION["Access ctx->fn"]
        USE_DEPTH["Use ctx->depth for indentation"]
        UPDATE_STATE["Update ctx state as needed"]
    end
    
    PARSER_FUNC --> CHECK_SCOPE
    CHECK_SCOPE --> ACCESS_MODULE
    ACCESS_MODULE --> ACCESS_FUNCTION
    ACCESS_FUNCTION --> USE_DEPTH
    USE_DEPTH --> UPDATE_STATE
```

Sources: [src/wasm/WasmContext.h:11-28](), [src/parsers/nop.cc:4-6]()

### Error Handling and Fallbacks

The expression dispatcher includes fallback handling for unknown expression types:

```cpp
// From parser.cc:56
return "/* UNKNOWN EXPRESSION */";
```

This pattern ensures that decompilation continues even when encountering unsupported WASM constructs, producing commented placeholders in the output C code.

Sources: [src/parsers/parser.cc:56]()

### Type Safety and Literal Conversion

The `getLiteralValue` function demonstrates the type-safe approach used throughout the codebase:

```cpp
// Pattern from WasmUtils.cc:28-51
switch (val->type) {
    case Type::i32: /* convert and return */
    case Type::i64: /* convert and return */
    case Type::f32: /* convert and return */
    case Type::f64: /* convert and return */
    default: return "/* invalid type */";
}
```

This explicit type handling ensures robust conversion from WASM types to C equivalents.

Sources: [src/wasm/WasmUtils.cc:23-52]()

## Testing and Debugging

### Debug Output Integration

The context system supports debug output through the `DecompilerCtx` component, though the current implementation is minimal:

```cpp
// From DecompilerCtx.h
class DecompilerCtx {
    int stackOverflowAbortId;
};
```

Developers can extend this class to add debugging state and configuration options.

Sources: [src/decompiler/DecompilerCtx.h:5-8]()

### Development Workflow

1. **Local Development**: Use the standard build system for native compilation
2. **Web Development**: Use Emscripten build target for browser testing
3. **Expression Testing**: Add test cases by implementing new parser functions
4. **Integration Testing**: Test with actual WASM files through the CLI interface

For comprehensive testing procedures, see [Testing Framework](#7.1).

---

