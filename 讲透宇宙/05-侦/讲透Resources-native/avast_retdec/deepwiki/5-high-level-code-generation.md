<!-- source: DeepWiki mcp.deepwiki.com · repo avast/retdec · page 5 High-Level Code Generation · fetched 2026-11-16 -->

# High-Level Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/retdec/llvmir2hll/hll/hll_writer.h](include/retdec/llvmir2hll/hll/hll_writer.h)
- [include/retdec/llvmir2hll/hll/hll_writer_factory.h](include/retdec/llvmir2hll/hll/hll_writer_factory.h)
- [include/retdec/llvmir2hll/hll/hll_writers/c_hll_writer.h](include/retdec/llvmir2hll/hll/hll_writers/c_hll_writer.h)
- [include/retdec/llvmir2hll/hll/output_manager.h](include/retdec/llvmir2hll/hll/output_manager.h)
- [include/retdec/llvmir2hll/hll/output_managers/json_manager.h](include/retdec/llvmir2hll/hll/output_managers/json_manager.h)
- [include/retdec/llvmir2hll/hll/output_managers/plain_manager.h](include/retdec/llvmir2hll/hll/output_managers/plain_manager.h)
- [include/retdec/llvmir2hll/ir/global_var_def.h](include/retdec/llvmir2hll/ir/global_var_def.h)
- [src/bin2llvmir/optimizations/asm_inst_remover/asm_inst_remover.cpp](src/bin2llvmir/optimizations/asm_inst_remover/asm_inst_remover.cpp)
- [src/llvmir2hll/hll/hll_writer.cpp](src/llvmir2hll/hll/hll_writer.cpp)
- [src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp](src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp)
- [src/llvmir2hll/hll/output_manager.cpp](src/llvmir2hll/hll/output_manager.cpp)
- [src/llvmir2hll/hll/output_managers/json_manager.cpp](src/llvmir2hll/hll/output_managers/json_manager.cpp)
- [src/llvmir2hll/hll/output_managers/plain_manager.cpp](src/llvmir2hll/hll/output_managers/plain_manager.cpp)
- [src/llvmir2hll/ir/global_var_def.cpp](src/llvmir2hll/ir/global_var_def.cpp)
- [tests/llvmir2hll/hll/hll_writers/hll_writer_tests.cpp](tests/llvmir2hll/hll/hll_writers/hll_writer_tests.cpp)

</details>



This page documents the high-level code generation subsystem in RetDec. This subsystem is responsible for converting optimized LLVM IR into human-readable high-level language (HLL) code, primarily C. It is the final stage in the decompilation pipeline, following IR generation and optimization.

## System Overview

The high-level code generation system receives optimized LLVM IR and emits code in a target high-level language. The architecture is modular and supports multiple output formats (plain text, JSON) and is designed for future extensibility to other languages.

### System Data Flow

```mermaid
flowchart TB
    "OptimizedLLVMIR"["OptimizedLLVM IR"] --> "retdec::llvmir2hll::HLLWriter"
    "retdec::llvmir2hll::HLLWriter" --> "retdec::llvmir2hll::OutputManager"
    "retdec::llvmir2hll::HLLWriter" --> "retdec::llvmir2hll::CHLLWriter"
    "retdec::llvmir2hll::HLLWriter" --> "OtherHLLWriters"["Other HLL Writers"]
    "retdec::llvmir2hll::OutputManager" --> "retdec::llvmir2hll::PlainOutputManager"
    "retdec::llvmir2hll::OutputManager" --> "retdec::llvmir2hll::JsonOutputManager"
    "retdec::llvmir2hll::BracketManager" --> "retdec::llvmir2hll::HLLWriter"
    "retdec::llvmir2hll::CompoundOpManager" --> "retdec::llvmir2hll::HLLWriter"
    "retdec::llvmir2hll::OutputManager" --> "GeneratedCode"["Generated HLL Code"]
```
Sources: [src/llvmir2hll/hll/hll_writer.cpp:142-299](), [src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp:549-563](), [include/retdec/llvmir2hll/hll/hll_writer.h:41-225](), [include/retdec/llvmir2hll/hll/output_manager.h:20-120]()


## Key Components

The high-level code generation system is composed of several main classes and interfaces. The following diagram maps system concepts to code entities:

#### Diagram: Main Classes in High-Level Code Generation

```mermaid
classDiagram
    class "retdec::llvmir2hll::HLLWriter" {
        - module: ShPtr<Module>
        - out: UPtr<OutputManager>
        - bracketsManager: ShPtr<BracketManager>
        - emitConstantsInStructuredWay: bool
        + emitTargetCode(ShPtr<Module>) bool
        + setOptionEmitDebugComments(bool)
        + setOptionKeepAllBrackets(bool)
        + setOptionUseCompoundOperators(bool)
        # emitFileHeader() bool
        # emitGlobalVariables() bool
        # emitFunctions() bool
        # emitClasses() bool
        # emitMetaInfo() bool
    }
    class "retdec::llvmir2hll::CHLLWriter" {
        - compoundOpManager: ShPtr<CompoundOpManager>
        - structNames: StructTypeNameMap
        # emitFileHeader() bool
        # emitGlobalVariables() bool
        # emitFunctionPrototypes() bool
        # visit(Variable)
        # visit(Function)
        # visit(ConstArray)
        # visit(ConstStruct)
    }
    class "retdec::llvmir2hll::OutputManager" {
        - _commentPrefix: std::string
        - _outLanguage: std::string
        + newLine()
        + space()
        + punctuation(char)
        + keyword(std::string)
        + operatorX(std::string)
        + comment(std::string)
        + commentLine(std::string)
    }
    class "retdec::llvmir2hll::PlainOutputManager" {
        - _out: llvm::raw_ostream&
        + newLine()
        + space()
        + punctuation(char)
        + keyword(std::string)
    }
    class "retdec::llvmir2hll::JsonOutputManager" {
        - _out: llvm::raw_ostream&
        - sb: rapidjson::StringBuffer
        - writer: Writer
        + newLine()
        + space()
        + punctuation(char)
        + keyword(std::string)
    }
    "retdec::llvmir2hll::HLLWriter" <|-- "retdec::llvmir2hll::CHLLWriter"
    "retdec::llvmir2hll::OutputManager" <|-- "retdec::llvmir2hll::PlainOutputManager"
    "retdec::llvmir2hll::OutputManager" <|-- "retdec::llvmir2hll::JsonOutputManager"
    "retdec::llvmir2hll::HLLWriter" o-- "retdec::llvmir2hll::OutputManager"
```
Sources: [include/retdec/llvmir2hll/hll/hll_writer.h:41-225](), [include/retdec/llvmir2hll/hll/hll_writers/c_hll_writer.h:32-199](), [include/retdec/llvmir2hll/hll/output_manager.h:20-120]()


### HLLWriter Base Class

`retdec::llvmir2hll::HLLWriter` is the abstract base class for all high-level language writers. It provides:

- Output formatting (indentation, comments)
- Sectioned code emission (file header, classes, globals, functions, meta-info)
- Visitor pattern for traversing IR constructs
- Emission of debug and metadata information

The main entry point is `emitTargetCode(ShPtr<Module>)`, which emits code in the following order:

1. File header
2. Classes
3. Function prototypes
4. Global variables
5. Dynamically linked functions
6. Function definitions
7. Statically linked functions
8. Syscall functions
9. Instruction idiom functions
10. Meta-information

Sources: [src/llvmir2hll/hll/hll_writer.cpp:142-299](), [src/llvmir2hll/hll/hll_writer.cpp:358-366](), [include/retdec/llvmir2hll/hll/hll_writer.h:41-225]()


### Language-Specific Writers

Language-specific writers inherit from `HLLWriter` and implement the visitor interface for language-specific code emission.

- `retdec::llvmir2hll::CHLLWriter` specializes in C code generation:
  - Handles C syntax for expressions, statements, and types
  - Manages compound operators (e.g., `+=`)
  - Generates C function declarations and definitions
  - Handles type declarations, conversions, and operator precedence

Sources: [src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp:240-248](), [src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp:549-563](), [include/retdec/llvmir2hll/hll/hll_writers/c_hll_writer.h:32-199]()


### Output Managers

The `retdec::llvmir2hll::OutputManager` class hierarchy abstracts the output format:

- `PlainOutputManager`: Emits plain text code
- `JsonOutputManager`: Emits structured JSON for programmatic use
- `JsonOutputManagerPretty`: Emits human-readable JSON

This abstraction allows the same code generation logic to be reused for different output formats.

Sources: [include/retdec/llvmir2hll/hll/output_manager.h:20-120](), [src/llvmir2hll/hll/output_managers/plain_manager.cpp:13-145](), [src/llvmir2hll/hll/output_managers/json_manager.cpp:60-348]()


### Supporting Components

Supporting components used by HLL writers include:

- `BracketManager`: Decides when brackets are needed for correct operator precedence
- `CompoundOpManager`: Detects and emits compound operators (e.g., `+=`)

Sources: [src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp:550-560]()


## Code Generation Process

The code generation process uses the visitor pattern. The HLL writer traverses the IR, emitting code for each construct.

#### Diagram: Code Generation Sequence

```mermaid
sequenceDiagram
    participant "Main" as "RetDec"
    participant "HLLWriter" as "retdec::llvmir2hll::HLLWriter"
    participant "Visitor" as "Visitor Methods"
    participant "OutputManager" as "retdec::llvmir2hll::OutputManager"

    "Main"->>"HLLWriter": emitTargetCode(module)
    "HLLWriter"->>"HLLWriter": emitFileHeader()
    "HLLWriter"->>"HLLWriter": emitClassesHeader(), emitClasses()
    "HLLWriter"->>"HLLWriter": emitFunctionPrototypesHeader(), emitFunctionPrototypes()
    "HLLWriter"->>"HLLWriter": emitGlobalVariablesHeader(), emitGlobalVariables()

    loop "For each global variable"
        "HLLWriter"->>"Visitor": visit(GlobalVarDef)
        "Visitor"->>"OutputManager": emit tokens (type, name, initializer)
    end

    "HLLWriter"->>"HLLWriter": emitFunctionsHeader(), emitFunctions()

    loop "For each function"
        "HLLWriter"->>"HLLWriter": emitFunction(func)
        "HLLWriter"->>"Visitor": func->accept(this)
        loop "For each statement"
            "Visitor"->>"Visitor": visit(Statement)
            "Visitor"->>"OutputManager": emit tokens (keywords, operators, variables)
            loop "For each expression"
                "Visitor"->>"Visitor": visit(Expression)
                "Visitor"->>"OutputManager": emit tokens (operators, variables, constants)
            end
        end
    end

    "HLLWriter"->>"HLLWriter": emitMetaInfoHeader(), emitMetaInfo()
    "HLLWriter"->>"OutputManager": finalize()
```
Sources: [src/llvmir2hll/hll/hll_writer.cpp:223-296](), [src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp:564-1038]()


### File Header Generation

The file header includes:

- Copyright
- `#include` directives (based on used types and functions)
- Type definitions (typedefs for integers, floats)
- Structure declarations

For C output, `CHLLWriter` inspects the module to determine required headers and types.

Sources: [src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp:272-450]()


### Global Variables Emission

Global variables are sorted by interdependencies and emitted with correct types and initializers. The emission order ensures that global variables initialized with functions are emitted after function prototypes.

Sources: [src/llvmir2hll/hll/hll_writer.cpp:441-448](), [src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp:453-459](), [src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp:504-539]()


### Function Emission

Functions are sorted by source line (if available) or address range, then emitted with correct declarations, parameters, and bodies.

Sources: [src/llvmir2hll/hll/hll_writer.cpp:516-529](), [src/llvmir2hll/hll/hll_writer.cpp:542-566]()


### Statement and Expression Emission

The visitor pattern is used to emit code for:

- Variable declarations
- Assignments
- Control flow (if, switch, loops)
- Function calls
- Arithmetic and logical expressions
- Constants

Sources: [src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp:838-1065](), [src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp:582-836]()


### Type Handling

The system emits correct syntax for:

- Basic types (int, float, bool)
- Pointers
- Arrays
- Structures
- Function pointers

Each type is handled with appropriate C syntax.

Sources: [src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp:272-450](), [src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp:1066-1300]()


## Output Formatting

The `OutputManager` hierarchy provides token-based output methods:

- Whitespace, newlines
- Punctuation, operators
- Keywords, identifiers
- Constants (numbers, strings)
- Comments

This enables the same code generation logic to target different output formats.

#### Diagram: OutputManager Token Flow

```mermaid
flowchart LR
    "retdec::llvmir2hll::HLLWriter"["HLLWriter"] --> "TokenAPI"["Token API (newLine, space, keyword, etc.)"]
    "TokenAPI" --> "retdec::llvmir2hll::PlainOutputManager"
    "TokenAPI" --> "retdec::llvmir2hll::JsonOutputManager"
    "retdec::llvmir2hll::PlainOutputManager" --> "TextFile[.c]"
    "retdec::llvmir2hll::JsonOutputManager" --> "JSONFile[.json]"
```
Sources: [include/retdec/llvmir2hll/hll/output_manager.h:36-109](), [src/llvmir2hll/hll/output_managers/plain_manager.cpp:19-142](), [src/llvmir2hll/hll/output_managers/json_manager.cpp:86-345]()


## Customization Options

The system provides options for:

- Emitting debug comments
- Retaining all brackets (even redundant)
- Using compound operators
- Emitting function prototypes for non-library functions

These are set via the `HLLWriter` interface.

Sources: [src/llvmir2hll/hll/hll_writer.cpp:167-198](), [src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp:240-248]()


## Factory System

A factory pattern is used to instantiate the correct HLL writer for the requested language.

#### Diagram: HLLWriterFactory Relationships

```mermaid
classDiagram
    class "retdec::llvmir2hll::HLLWriterFactory" {
        + create(id, out): HLLWriter
        + getInstance(): HLLWriterFactory
        + registerCreator(id, creator)
    }
    class "retdec::llvmir2hll::HLLWriter" {
        + emitTargetCode(module): bool
        + getId(): string
    }
    class "retdec::llvmir2hll::CHLLWriter" {
        + create(out): HLLWriter
        + getId(): string
    }
    "retdec::llvmir2hll::HLLWriter" <|-- "retdec::llvmir2hll::CHLLWriter"
    "retdec::llvmir2hll::HLLWriterFactory" ..> "retdec::llvmir2hll::HLLWriter" : creates
    "retdec::llvmir2hll::HLLWriterFactory" ..> "retdec::llvmir2hll::CHLLWriter" : creates
```

Writers are registered using the `REGISTER_AT_FACTORY` macro, enabling easy extension for new languages.

Sources: [include/retdec/llvmir2hll/hll/hll_writer_factory.h:29-38](), [src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp:111]()


## Integration with the Decompilation Pipeline

High-level code generation is the final stage in the RetDec decompilation pipeline.

#### Diagram: Decompilation Pipeline with High-Level Code Generation

```mermaid
flowchart TB
    "BinaryFile"["Binary File"] --> "FileFormatParsing"["File Format Parsing"]
    "FileFormatParsing" --> "Unpacking"
    "Unpacking" --> "SignatureRecognition"
    "SignatureRecognition" --> "Disassembly"
    "Disassembly" --> "LLVMIRGeneration"["LLVM IR Generation"]
    "LLVMIRGeneration" --> "IROptimization"
    "IROptimization" --> "retdec::llvmir2hll::HLLWriter"["High-Level Code Generation"]
    "retdec::llvmir2hll::HLLWriter" --> "FinalCode"["Generated HLL Code"]
```

Before this stage, special mapping instructions are removed from the IR, as they are not needed for high-level code emission.

Sources: [src/bin2llvmir/optimizations/asm_inst_remover/asm_inst_remover.cpp:32-99]()


## Conclusion

The high-level code generation system in RetDec is a flexible and extensible framework for converting LLVM IR into readable high-level languages. Its modular design allows for:

1. Supporting multiple target languages
2. Different output formats (plain text, JSON)
3. Customization of code generation behavior
4. Future extensions with new language writers or formatting options

The current implementation primarily focuses on C output but is designed to accommodate additional languages in the future.

---

