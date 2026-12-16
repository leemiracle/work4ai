<!-- source: DeepWiki mcp.deepwiki.com · repo dscharrer/innoextract · page 8 Advanced Features · fetched 2026-11-16 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/goggalaxy.cpp](src/cli/goggalaxy.cpp)
- [src/cli/goggalaxy.hpp](src/cli/goggalaxy.hpp)
- [src/setup/expression.cpp](src/setup/expression.cpp)
- [src/setup/expression.hpp](src/setup/expression.hpp)

</details>



This document covers the advanced specialized features of innoextract that handle complex installer scenarios and conditional logic. These features extend the core extraction capabilities to support sophisticated Inno Setup installer formats and evaluation of conditional expressions.

The two primary advanced features are:
- **Expression Evaluation**: A boolean expression parser and evaluator for handling conditional logic in setup files
- **GOG Galaxy Support**: Specialized handling for GOG.com installers that use multi-part file formats with custom compression and assembly logic

For detailed implementation specifics of these features, see [GOG Galaxy Support and Expression Parsing](#8.1).

## Expression Evaluation System

The expression evaluation system provides boolean logic processing for Inno Setup conditional expressions. This enables innoextract to properly handle files and components that should only be installed under specific conditions.

### Expression Parser Architecture

```mermaid
graph TB
    subgraph "Expression Input"
        EXPR_STR["Expression String<br/>\"lang1 and not lang2\""]
        TEST_VAR["Test Variable<br/>\"lang1\""]
    end
    
    subgraph "Tokenization"
        TOKENIZER["Tokenizer<br/>is_identifier_start()<br/>is_identifier()"]
        TOKENS["Token Types<br/>op_and, op_or, op_not<br/>identifier, paren_left/right"]
    end
    
    subgraph "Parsing & Evaluation"
        EVALUATOR["evaluator class<br/>recursive descent parser"]
        EVAL_EXPR["eval_expression()"]
        EVAL_TERM["eval_term()"]
        EVAL_FACTOR["eval_factor()"]
        EVAL_ID["eval_identifier()"]
    end
    
    subgraph "Output"
        RESULT["Boolean Result<br/>true/false match"]
    end
    
    EXPR_STR --> TOKEN_STREAM
    TEST_VAR --> TOKEN_STREAM
    TOKEN_STREAM --> TOKENIZER
    TOKENIZER --> TOKENS
    TOKENS --> EVALUATOR
    EVALUATOR --> EVAL_EXPR
    EVAL_EXPR --> EVAL_TERM
    EVAL_TERM --> EVAL_FACTOR
    EVAL_FACTOR --> EVAL_ID
    EVAL_ID --> RESULT
```

The expression evaluator implements a recursive descent parser with operator precedence handling. The `evaluator` class processes tokens through a hierarchy of parsing methods: `eval_expression()` handles OR operations, `eval_term()` handles AND operations, and `eval_factor()` handles NOT operations and parentheses.

**Sources:** [src/setup/expression.cpp:42-158](), [src/setup/expression.hpp:21-42]()

### Expression API Functions

| Function | Purpose | Parameters | Returns |
|----------|---------|------------|---------|
| `expression_match()` | Evaluate expression against test variable | `test` string, `expression` string | `bool` - true if expression matches |
| `is_simple_expression()` | Check if expression contains only identifier characters | `expression` string | `bool` - true if simple |

The `expression_match()` function serves as the main entry point, creating an `evaluator` instance and handling parsing errors gracefully by logging warnings and returning true as a safe default.

**Sources:** [src/setup/expression.cpp:162-186]()

## GOG Galaxy Multi-Part File Support

The GOG Galaxy support system handles specialized installer formats used by GOG.com that split large files into multiple compressed parts. This system parses embedded script function calls to reconstruct the original file structure and metadata.

### GOG Galaxy Processing Pipeline

```mermaid
graph TB
    subgraph "Detection"
        GOG_CHECK["GOG Detection<br/>check publisher URLs"]
        FORCE_FLAG["Force Flag<br/>--gog-galaxy option"]
    end
    
    subgraph "Script Parsing"
        FUNC_PARSER["parse_function_call()<br/>before_install()<br/>after_install()"]
        START_INFO["Multi-part Start Info<br/>checksum, filename, part_count"]
        PART_INFO["Part Info<br/>part_checksum, compressed_size, uncompressed_size"]
    end
    
    subgraph "Constraint Processing"
        CONSTRAINT_PARSER["parse_constraints()<br/>language/arch/OS parsing"]
        CONSTRAINT_EXPR["create_constraint_expression()<br/>convert to Inno Setup format"]
    end
    
    subgraph "File Reconstruction"
        MULTI_PART["Multi-part Assembly<br/>additional_locations vector"]
        CHECKSUM_RESTORE["parse_checksum()<br/>MD5 reconstruction"]
        FILTER_SETUP["ZlibFilter assignment<br/>deflate decompression"]
    end
    
    GOG_CHECK --> FUNC_PARSER
    FORCE_FLAG --> FUNC_PARSER
    FUNC_PARSER --> START_INFO
    FUNC_PARSER --> PART_INFO
    START_INFO --> MULTI_PART
    PART_INFO --> FILTER_SETUP
    FUNC_PARSER --> CONSTRAINT_PARSER
    CONSTRAINT_PARSER --> CONSTRAINT_EXPR
    MULTI_PART --> CHECKSUM_RESTORE
```

The `parse_galaxy_files()` function orchestrates the entire GOG Galaxy processing pipeline, automatically detecting GOG installers through publisher information or accepting forced processing via command-line options.

**Sources:** [src/cli/goggalaxy.cpp:251-522]()

### Script Function Call Parsing

The system extracts metadata from embedded Pascal-like function calls within setup scripts:

```mermaid
graph LR
    subgraph "Function Call Types"
        BEFORE["before_install()<br/>before_install_dependency()"]
        AFTER["after_install()<br/>after_install_dependency()"]
        CHECK["check_if_install()<br/>check_if_install_dependency()"]
    end
    
    subgraph "Extracted Data"
        FILE_META["File Metadata<br/>checksum, filename, part_count"]
        PART_META["Part Metadata<br/>compressed_size, uncompressed_size"]
        CONSTRAINTS["Constraints<br/>languages, architectures, OS"]
    end
    
    subgraph "Parser Components"
        TOKEN_EXTRACT["Token Extraction<br/>whitespace/separator handling"]
        STRING_PARSE["String Parsing<br/>single quote escaping"]
        ARG_VECTOR["Argument Vector<br/>std::vector<std::string>"]
    end
    
    BEFORE --> FILE_META
    AFTER --> PART_META
    CHECK --> CONSTRAINTS
    FILE_META --> TOKEN_EXTRACT
    PART_META --> STRING_PARSE
    CONSTRAINTS --> ARG_VECTOR
```

The `parse_function_call()` function implements a custom parser for Pascal-style function calls, handling string literals with quote escaping and comma-separated argument lists.

**Sources:** [src/cli/goggalaxy.cpp:45-140]()

## Integration with Core Systems

Both advanced features integrate seamlessly with the core extraction pipeline:

### Expression System Integration

- **Setup Processing**: Expression evaluation occurs during file entry processing to determine which files should be extracted based on user-selected languages, components, and architectures
- **Conditional Logic**: The `expression_match()` function is called with user selections to evaluate setup conditions like `components` and `languages` fields
- **Error Handling**: Parse failures log warnings but don't halt extraction, ensuring robustness

### GOG Galaxy Integration

- **File Entry Modification**: The system modifies `setup::file_entry` objects in-place, updating destinations, checksums, and constraint expressions
- **Stream Processing**: Sets up `ZlibFilter` for automatic decompression during extraction via the stream processing pipeline
- **Data Location Management**: Uses the `additional_locations` vector to link multi-part files to their constituent data entries

**Sources:** [src/cli/goggalaxy.cpp:269-502](), [src/setup/expression.cpp:162-169]()

## Error Handling and Validation

Both systems implement comprehensive error handling:

| Error Type | Expression System | GOG Galaxy System |
|------------|------------------|-------------------|
| Parse Errors | Log warning, return `true` | Log warning, continue processing |
| Invalid Data | Runtime exception with context | Log warning, set safe defaults |
| Missing Parts | N/A | Track `remaining_parts` counter |
| Constraint Conflicts | N/A | Log warning, prefer original constraints |

The systems prioritize extraction success over perfect parsing, ensuring that minor format variations don't prevent file extraction.

**Sources:** [src/setup/expression.cpp:165-168](), [src/cli/goggalaxy.cpp:278-401]()

---

