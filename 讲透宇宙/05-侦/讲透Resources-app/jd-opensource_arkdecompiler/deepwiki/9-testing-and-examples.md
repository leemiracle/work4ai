<!-- source: DeepWiki mcp.deepwiki.com · repo jd-opensource/arkdecompiler · page 9 Testing and Examples · fetched 2026-11-16 -->

# Testing and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [case](case)
- [demo.png](demo.png)
- [scripts/removebc.py](scripts/removebc.py)

</details>



This document covers the testing framework, example cases, and validation mechanisms used to verify the correctness of the arkdecompiler system. It focuses on test case organization, demo examples that showcase decompilation capabilities, and utilities for testing and debugging the decompilation process.

For information about the core decompilation process, see [Core Decompilation System](#3). For details about the main execution pipeline, see [Decompilation Pipeline](#4).

## Test Case Organization

The arkdecompiler testing system is organized around comprehensive test cases that cover the full spectrum of ArkTS language features and bytecode constructs that need to be decompiled back to source code.

### Language Feature Coverage

The testing framework covers all major language constructs through systematic test cases organized by feature category:

```mermaid
graph TB
    subgraph "Test Categories"
        CONST["Constants<br/>Numbers, Strings, Booleans"]
        BINOPS["Binary Operations<br/>Arithmetic, Logical, Comparison"]
        UNARY["Unary Operations<br/>Typeof, Negation, Increment"]
        OBJECTS["Object Operations<br/>Creation, Property Access"]
        ARRAYS["Array Operations<br/>Creation, Indexing, Spread"]
        FUNCTIONS["Function Operations<br/>Calls, Declarations, Apply"]
        CONTROL["Control Flow<br/>If/Else, Loops, Conditionals"]
        ADVANCED["Advanced Features<br/>Enums, Regex, BigInt"]
    end
    
    subgraph "Test Execution Flow"
        ABC_IN["Input .abc Files<br/>Panda Bytecode"]
        DECOMPILER["arkdecompiler<br/>xabc Executable"]
        TS_OUT["Output .ts Files<br/>ArkTS Source"]
        VALIDATOR["Validation Process<br/>Compare Expected Results"]
    end
    
    CONST --> ABC_IN
    BINOPS --> ABC_IN
    UNARY --> ABC_IN
    OBJECTS --> ABC_IN
    ARRAYS --> ABC_IN
    FUNCTIONS --> ABC_IN
    CONTROL --> ABC_IN
    ADVANCED --> ABC_IN
    
    ABC_IN --> DECOMPILER
    DECOMPILER --> TS_OUT
    TS_OUT --> VALIDATOR
```

Sources: [case:1-113]()

### Test Case Structure

Each test case in the system follows a systematic pattern covering specific language features:

| Category | Features Tested | Example Constructs |
|----------|----------------|-------------------|
| Constants | Literal values | `const pi: number = 3.14159` |
| Binary Operations | Arithmetic, logical | `c = 1 + 1`, `c = 3 * 9` |
| Unary Operations | Type checking, negation | `typeof j`, `~1`, `i++`, `i--` |
| Object Operations | Property access, modification | `obj6["a"]`, `obj7.a = 5` |
| Array Operations | Creation, manipulation | `[1, 2, 3]`, `...numbers` |
| Function Calls | Various call patterns | `parseInt("42")`, `Math.max.apply()` |
| Control Flow | Conditionals, loops | `if(x)`, `for...of` loops |
| Advanced Features | Complex constructs | `enum Role`, `new RegExp()` |

Sources: [case:1-113]()

## Demo Examples and Validation

The system includes comprehensive demo cases that demonstrate the decompiler's ability to handle real-world ArkTS code patterns.

### Core Language Features Demo

The demo cases systematically test each major language construct:

```mermaid
graph LR
    subgraph "Constant Handling"
        CONST_NUM["Number Constants<br/>3.14159"]
        CONST_BOOL["Boolean Constants<br/>true, false"]
        CONST_SPECIAL["Special Values<br/>null, undefined, NaN, Infinity"]
    end
    
    subgraph "Operation Handling" 
        BIN_ARITH["Arithmetic<br/>+, -, *, /"]
        BIN_LOGICAL["Logical<br/>&&, ||, !"]
        UNARY_OPS["Unary<br/>typeof, ~, ++, --"]
        INSTANCEOF["instanceof<br/>Type Checking"]
    end
    
    subgraph "Object System"
        OBJ_CREATE["Object Creation<br/>{}, [], new"]
        OBJ_ACCESS["Property Access<br/>obj.prop, obj['key']"]
        OBJ_MODIFY["Property Modification<br/>obj.a = 5"]
        OBJ_SPREAD["Spread Operator<br/>...obj1, ...obj2"]
        OBJ_DELETE["Property Deletion<br/>delete obj.c"]
    end
    
    subgraph "Function System"
        FUNC_CALL["Function Calls<br/>parseInt(), Math.max()"]
        FUNC_APPLY["Apply/Call<br/>Math.max.apply()"]
        FUNC_SPREAD["Spread Arguments<br/>...numbers"]
        FUNC_DECL["Function Declaration<br/>function add()"]
    end
    
    CONST_NUM --> BIN_ARITH
    BIN_ARITH --> OBJ_CREATE  
    OBJ_CREATE --> FUNC_CALL
```

Sources: [case:1-113]()

### Advanced Feature Testing

The testing framework includes coverage for complex ArkTS language features:

```mermaid
graph TB
    subgraph "Advanced Constructs"
        BIGINT["BigInt Support<br/>BigInt('123...890')"]
        REGEX["Regular Expressions<br/>new RegExp('pattern', 'flags')"]
        ENUMS["Enum Declarations<br/>enum Role { A, B, C }"]
        DESTRUCTURE["Object Destructuring<br/>{ a, b, ...rest }"]
    end
    
    subgraph "Control Flow Patterns"
        CONDITIONALS["If/Else Statements<br/>Complex Branching"]
        LOOPS["Loop Constructs<br/>for...of, while"]
        ITERATORS["Iterator Protocol<br/>array.values()"]
    end
    
    subgraph "Function Patterns" 
        CLOSURES["Closure Handling<br/>Nested Scopes"]
        CALLBACKS["Callback Functions<br/>setInterval, setTimeout"]
        METHOD_CALLS["Method Invocation<br/>this Context"]
    end
    
    BIGINT --> CONDITIONALS
    REGEX --> LOOPS  
    ENUMS --> CLOSURES
    DESTRUCTURE --> CALLBACKS
```

Sources: [case:107-113](), [case:58-85]()

## Testing Utilities

The arkdecompiler includes several utility scripts and tools for testing and debugging the decompilation process.

### Bytecode Processing Utilities

The system provides utilities for processing and analyzing intermediate representations during testing:

```mermaid
graph LR
    subgraph "Input Processing"
        IR_FILES["IR Files<br/>logs/func_main_0:(any,any,any).ir"]
        BC_DATA["Bytecode Data<br/>bc: annotations"]
    end
    
    subgraph "removebc.py Utility"
        PARSER["Argument Parser<br/>-f, --file options"]
        PROCESSOR["Line Processor<br/>Remove bc: data"]
        CLEANER["Whitespace Cleaner<br/>Strip trailing spaces"]
    end
    
    subgraph "Output"
        CLEAN_IR["Clean IR Files<br/>Processed for analysis"]
        TEMP_FILES["Temporary Files<br/>.tmp processing"]
    end
    
    IR_FILES --> PARSER
    BC_DATA --> PROCESSOR
    PARSER --> PROCESSOR
    PROCESSOR --> CLEANER
    CLEANER --> CLEAN_IR
    PROCESSOR --> TEMP_FILES
```

Sources: [scripts/removebc.py:1-35]()

### IR File Processing Workflow

The `removebc.py` utility follows a systematic approach to clean IR files for analysis:

| Step | Operation | Purpose |
|------|-----------|---------|
| File Input | Read IR file line by line | Process logs/func_main_0:(any,any,any).ir |
| BC Detection | Find `bc:` markers in lines | Locate bytecode annotation data |
| Data Removal | Truncate lines at `bc:` position | Remove implementation-specific data |
| Whitespace Cleanup | Strip trailing whitespace | Normalize line endings |
| Atomic Update | Use temporary files | Ensure safe file modification |

Sources: [scripts/removebc.py:5-16]()

## Visual Demo Output

The system includes visual demonstration capabilities that showcase decompilation results.

### Demo Visualization

The arkdecompiler provides visual output demonstrating successful decompilation of complex bytecode to readable ArkTS source code. The demo image shows the transformation process and validates that the output maintains semantic equivalence with the original source.

```mermaid
graph TB
    subgraph "Demo Pipeline"
        DEMO_ABC["Demo .abc File<br/>Complex bytecode input"]
        DECOMPILE_PROC["Decompilation Process<br/>Multi-stage conversion"]
        DEMO_OUTPUT["Demo .ts Output<br/>Human-readable source"]
        VISUAL_DEMO["Visual Demonstration<br/>demo.png"]
    end
    
    subgraph "Validation Stages"
        SYNTAX_CHECK["Syntax Validation<br/>TypeScript parser"]
        SEMANTIC_CHECK["Semantic Validation<br/>Behavior equivalence"] 
        VISUAL_VERIFY["Visual Verification<br/>Side-by-side comparison"]
    end
    
    DEMO_ABC --> DECOMPILE_PROC
    DECOMPILE_PROC --> DEMO_OUTPUT
    DEMO_OUTPUT --> VISUAL_DEMO
    
    DEMO_OUTPUT --> SYNTAX_CHECK
    SYNTAX_CHECK --> SEMANTIC_CHECK
    SEMANTIC_CHECK --> VISUAL_VERIFY
```

Sources: [demo.png:1-1]()

## Integration with Decompilation Pipeline

The testing framework integrates directly with the main decompilation pipeline to provide continuous validation.

### Test Execution Flow

Testing occurs at multiple stages of the decompilation process:

```mermaid
graph TB
    subgraph "Pipeline Integration"
        TEST_INPUTS["Test .abc Files<br/>Generated from case examples"]
        XABC_EXEC["xabc Executable<br/>Main decompiler"]
        ASTGEN_TEST["AstGen Testing<br/>IR to AST validation"]
        OUTPUT_VALID["Output Validation<br/>Generated .ts files"]
    end
    
    subgraph "Validation Mechanisms"
        IR_ANALYSIS["IR Analysis<br/>removebc.py processing"]
        AST_CHECK["AST Structure Check<br/>Node type validation"]  
        CODE_SYNTAX["Code Syntax Check<br/>TypeScript compilation"]
        BEHAVIOR_TEST["Behavior Testing<br/>Runtime equivalence"]
    end
    
    TEST_INPUTS --> XABC_EXEC
    XABC_EXEC --> ASTGEN_TEST
    ASTGEN_TEST --> OUTPUT_VALID
    
    XABC_EXEC --> IR_ANALYSIS
    ASTGEN_TEST --> AST_CHECK
    OUTPUT_VALID --> CODE_SYNTAX  
    CODE_SYNTAX --> BEHAVIOR_TEST
```

Sources: [case:1-113](), [scripts/removebc.py:1-35]()

### Error Detection and Debugging

The testing system provides comprehensive error detection and debugging capabilities:

| Error Type | Detection Method | Debug Tool |
|------------|------------------|------------|
| IR Generation Errors | Process logs analysis | removebc.py for clean IR inspection |
| AST Construction Errors | Node validation checks | AstGen visitor pattern debugging |
| Code Generation Errors | TypeScript compilation | Syntax error reporting |
| Semantic Errors | Runtime behavior comparison | Test case execution |

The testing framework ensures that each stage of the decompilation pipeline produces correct results, with utilities for debugging and validating intermediate representations at every level.

Sources: [scripts/removebc.py:18-34](), [case:86-113]()

---

