<!-- source: DeepWiki mcp.deepwiki.com · repo sinaptik-ai/pandas-ai · page 7 Security and Validation · fetched 2026-11-19 -->

# Security and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pandasai/core/code_generation/code_cleaning.py](pandasai/core/code_generation/code_cleaning.py)
- [pandasai/data_loader/duck_db_connection_manager.py](pandasai/data_loader/duck_db_connection_manager.py)
- [pandasai/data_loader/sql_loader.py](pandasai/data_loader/sql_loader.py)
- [pandasai/data_loader/view_loader.py](pandasai/data_loader/view_loader.py)
- [pandasai/helpers/dataframe_serializer.py](pandasai/helpers/dataframe_serializer.py)
- [pandasai/helpers/sql_sanitizer.py](pandasai/helpers/sql_sanitizer.py)
- [pandasai/query_builders/sql_parser.py](pandasai/query_builders/sql_parser.py)
- [tests/unit_tests/core/code_generation/test_code_cleaning.py](tests/unit_tests/core/code_generation/test_code_cleaning.py)
- [tests/unit_tests/data_loader/test_duckdbmanager.py](tests/unit_tests/data_loader/test_duckdbmanager.py)
- [tests/unit_tests/data_loader/test_sql_loader.py](tests/unit_tests/data_loader/test_sql_loader.py)
- [tests/unit_tests/helpers/test_dataframe_serializer.py](tests/unit_tests/helpers/test_dataframe_serializer.py)
- [tests/unit_tests/helpers/test_folder.py](tests/unit_tests/helpers/test_folder.py)
- [tests/unit_tests/helpers/test_sql_sanitizer.py](tests/unit_tests/helpers/test_sql_sanitizer.py)
- [tests/unit_tests/prompts/test_sql_prompt.py](tests/unit_tests/prompts/test_sql_prompt.py)
- [tests/unit_tests/query_builders/test_sql_parser.py](tests/unit_tests/query_builders/test_sql_parser.py)

</details>



This document covers the comprehensive security and validation mechanisms implemented throughout PandasAI to ensure safe execution of AI-generated code and SQL queries. The system employs multiple layers of protection including SQL sanitization, code cleaning, table name validation, and malicious query detection.

For information about error handling and exception management, see [Exception Handling](#6.2). For details about code execution environments, see [Code Generation and Validation](#5.1).

## Overview

PandasAI implements a defense-in-depth security model with validation occurring at multiple stages:

- **Input Validation**: SQL query sanitization and safety checks
- **Code Generation Security**: Python code cleaning and import validation  
- **Data Access Control**: Table name validation and schema enforcement
- **Execution Safety**: Sandboxed environments and resource limitations
- **Output Protection**: Data serialization with truncation limits

```mermaid
graph TB
    subgraph "User Input"
        NLQuery["Natural Language Query"]
    end
    
    subgraph "AI Code Generation"
        LLMGen["LLM Generated Code"]
        SqlGen["Generated SQL Query"]
    end
    
    subgraph "Security Validation Layer"
        CodeCleaner["CodeCleaner"]
        SqlSanitizer["is_sql_query_safe()"]
        TableValidator["Table Name Validator"]
        ImportValidator["Import Validator"]
    end
    
    subgraph "Safe Execution"
        SafeCode["Validated Python Code"]
        SafeSQL["Sanitized SQL Query"]
        Executor["Code Executor"]
    end
    
    subgraph "Error Handling"
        MaliciousError["MaliciousQueryError"]
        SecurityLog["Security Logging"]
    end
    
    NLQuery --> LLMGen
    NLQuery --> SqlGen
    
    LLMGen --> CodeCleaner
    SqlGen --> SqlSanitizer
    
    CodeCleaner --> TableValidator
    CodeCleaner --> ImportValidator
    
    SqlSanitizer --> SafeSQL
    TableValidator --> SafeCode
    ImportValidator --> SafeCode
    
    SafeCode --> Executor
    SafeSQL --> Executor
    
    SqlSanitizer -.-> MaliciousError
    CodeCleaner -.-> MaliciousError
    MaliciousError --> SecurityLog
```

Sources: [pandasai/core/code_generation/code_cleaning.py:1-170](), [pandasai/helpers/sql_sanitizer.py:1-135](), [pandasai/data_loader/sql_loader.py:39-63]()

## SQL Query Security

The `sql_sanitizer` module provides comprehensive SQL query validation to prevent malicious operations and ensure only safe SELECT queries are executed.

### Query Safety Validation

The `is_sql_query_safe()` function implements a multi-layered approach to SQL security:

```mermaid
flowchart TD
    SqlQuery["SQL Query Input"]
    
    subgraph "Parsing Validation"
        ParseCheck["SQLGlot Parse Check"]
        SelectCheck["Verify SELECT Statement"]
    end
    
    subgraph "Keyword Filtering"
        InfectedKeywords["Block Dangerous Keywords"]
        CommentCheck["Block SQL Comments"]
        SubqueryCheck["Validate Subqueries"]
    end
    
    subgraph "Dialect Processing"
        PlaceholderReplace["Replace Query Parameters"]
        DialectTranspile["Transpile to Target Dialect"]
    end
    
    SqlQuery --> ParseCheck
    ParseCheck --> SelectCheck
    SelectCheck --> InfectedKeywords
    InfectedKeywords --> CommentCheck
    CommentCheck --> SubqueryCheck
    SubqueryCheck --> PlaceholderReplace
    PlaceholderReplace --> DialectTranspile
    
    ParseCheck -.-> Reject["Return False"]
    SelectCheck -.-> Reject
    InfectedKeywords -.-> Reject
    CommentCheck -.-> Reject
    SubqueryCheck -.-> Reject
    
    DialectTranspile --> SafeQuery["Safe Query Approved"]
```

The system blocks these dangerous SQL operations:

| Category | Blocked Keywords |
|----------|------------------|
| **Data Modification** | `INSERT`, `UPDATE`, `DELETE`, `MERGE`, `REPLACE`, `TRUNCATE` |
| **Schema Changes** | `DROP`, `ALTER`, `CREATE` |
| **System Access** | `EXEC`, `EXECUTE`, `CALL`, `LOAD` |
| **Security** | `GRANT`, `REVOKE`, `USER`, `CURRENT_USER`, `SESSION_USER` |
| **Information Disclosure** | `SHOW`, `DESCRIBE`, `EXPLAIN`, `DATABASE`, `VERSION` |
| **Comments** | `--`, `/* */` (inline and block comments) |

Sources: [pandasai/helpers/sql_sanitizer.py:40-112]()

### Table Name Sanitization

The system provides functions to sanitize table and column names for safe SQL usage:

- `sanitize_sql_table_name()`: Replaces invalid characters and truncates to 64 characters
- `sanitize_view_column_name()`: Applies proper quoting for database identifiers
- `sanitize_file_name()`: Converts file paths to safe table names

Sources: [pandasai/helpers/sql_sanitizer.py:19-38]()

## Code Generation Security

The `CodeCleaner` class validates and sanitizes AI-generated Python code before execution to prevent malicious operations and ensure code safety.

### Code Cleaning Pipeline

```mermaid
graph TB
    subgraph "Input Processing"
        RawCode["AI Generated Python Code"]
        ASTParse["AST Parsing"]
    end
    
    subgraph "Security Validation"
        SQLValidation["SQL Query Validation"]
        TableNameCheck["Table Name Authorization"]
        ImportCheck["Import Validation"]
        FunctionCheck["Direct SQL Function Check"]
    end
    
    subgraph "Code Transformation"
        ChartPathReplace["Replace Chart Filenames"]
        PltShowRemoval["Remove plt.show() calls"]
        CaseSensitiveNames["Make Table Names Case-Sensitive"]
    end
    
    subgraph "Output Generation"
        CleanedAST["Cleaned AST"]
        SafePythonCode["Safe Python Code"]
    end
    
    RawCode --> ASTParse
    ASTParse --> SQLValidation
    ASTParse --> TableNameCheck
    ASTParse --> ImportCheck
    ASTParse --> FunctionCheck
    
    SQLValidation --> ChartPathReplace
    TableNameCheck --> ChartPathReplace
    ImportCheck --> ChartPathReplace
    FunctionCheck --> ChartPathReplace
    
    ChartPathReplace --> PltShowRemoval
    PltShowRemoval --> CaseSensitiveNames
    CaseSensitiveNames --> CleanedAST
    CleanedAST --> SafePythonCode
    
    SQLValidation -.-> MaliciousError["MaliciousQueryError"]
    TableNameCheck -.-> MaliciousError
```

Sources: [pandasai/core/code_generation/code_cleaning.py:129-157]()

### SQL Query Validation in Generated Code

The `CodeCleaner._validate_and_make_table_name_case_sensitive()` method processes AST nodes to validate SQL queries embedded in Python code:

- **Assignment Validation**: Checks variables named `sql_query` or `query`
- **Function Call Validation**: Validates `execute_sql_query()` function calls
- **Table Name Authorization**: Ensures only authorized table names are referenced

Sources: [pandasai/core/code_generation/code_cleaning.py:66-102]()

### Chart Output Security

The system securely handles chart generation by replacing user-specified filenames with controlled temporary paths:

- Generates unique chart filenames using UUID
- Places charts in controlled `DEFAULT_CHART_DIRECTORY`
- Prevents path traversal attacks through filename sanitization

Sources: [pandasai/core/code_generation/code_cleaning.py:158-170]()

## Data Validation and Serialization

The `DataframeSerializer` implements security controls for data serialization to prevent memory exhaustion and information disclosure.

### Serialization Security Controls

```mermaid
graph LR
    subgraph "Input DataFrame"
        OriginalDF["DataFrame with Raw Data"]
        LongStrings["Potentially Long Text Values"]
        JSONData["JSON-like Objects"]
    end
    
    subgraph "Security Processing"
        TruncationCheck["Check Text Length"]
        JSONConversion["Convert Objects to Strings"]
        LengthLimit["Apply 200 Character Limit"]
    end
    
    subgraph "Safe Output"
        TruncatedData["Truncated Values with …"]
        SafeCSV["Safe CSV Format"]
        XMLWrapper["XML Table Wrapper"]
    end
    
    OriginalDF --> TruncationCheck
    LongStrings --> TruncationCheck
    JSONData --> JSONConversion
    
    TruncationCheck --> LengthLimit
    JSONConversion --> LengthLimit
    
    LengthLimit --> TruncatedData
    TruncatedData --> SafeCSV
    SafeCSV --> XMLWrapper
```

The serializer implements these protections:

- **Text Truncation**: Limits text values to `MAX_COLUMN_TEXT_LENGTH` (200 characters)
- **JSON Object Handling**: Converts dict/list objects to JSON strings before truncation
- **Memory Protection**: Uses `df.head()` to serialize only a subset of rows
- **Metadata Inclusion**: Adds schema information and data dimensions

Sources: [pandasai/helpers/dataframe_serializer.py:12-61]()

## Execution Environment Security

Database loaders implement query execution security through validation and error handling.

### SQL Loader Security

The `SQLDatasetLoader` and `ViewDatasetLoader` classes implement comprehensive query security:

```mermaid
sequenceDiagram
    participant Client
    participant SQLLoader
    participant SqlSanitizer
    participant QueryExecutor
    participant Database
    
    Client->>SQLLoader: execute_query(query)
    SQLLoader->>SQLLoader: SQLParser.transpile_sql_dialect()
    SQLLoader->>SqlSanitizer: is_sql_query_safe(query, dialect)
    
    alt Query is Safe
        SqlSanitizer-->>SQLLoader: True
        SQLLoader->>QueryExecutor: Execute validated query
        QueryExecutor->>Database: Safe SQL execution
        Database-->>QueryExecutor: Results
        QueryExecutor-->>SQLLoader: DataFrame
        SQLLoader-->>Client: Safe results
    else Query is Malicious
        SqlSanitizer-->>SQLLoader: False
        SQLLoader->>SQLLoader: raise MaliciousQueryError
        SQLLoader-->>Client: Security Exception
    end
```

Sources: [pandasai/data_loader/sql_loader.py:39-63](), [pandasai/data_loader/view_loader.py:89-116]()

### Connection Security

The system provides secure database connection handling:

- **Module Import Validation**: Validates required database connectors are available
- **Parameter Sanitization**: Handles query parameters safely to prevent injection
- **Error Isolation**: Wraps execution errors to prevent information disclosure

Sources: [pandasai/data_loader/sql_loader.py:55-77]()

## Error Handling and Malicious Query Detection

The security system uses `MaliciousQueryError` exceptions to handle security violations consistently across the codebase.

### Security Exception Flow

```mermaid
graph TD
    subgraph "Detection Points"
        SqlCheck["SQL Safety Check Failure"]
        TableAuth["Unauthorized Table Access"]
        ImportBlock["Dangerous Import Detected"]
        CodeValidation["Code Validation Failure"]
    end
    
    subgraph "Exception Handling"
        MaliciousError["MaliciousQueryError"]
        ErrorLogging["Security Event Logging"]
        UserMessage["Safe Error Message"]
    end
    
    subgraph "System Response"
        ExecutionHalt["Stop Code Execution"]
        SecurityAudit["Security Audit Trail"]
        RetryPrompt["Retry with Corrections"]
    end
    
    SqlCheck --> MaliciousError
    TableAuth --> MaliciousError
    ImportBlock --> MaliciousError
    CodeValidation --> MaliciousError
    
    MaliciousError --> ErrorLogging
    MaliciousError --> UserMessage
    
    ErrorLogging --> ExecutionHalt
    UserMessage --> ExecutionHalt
    
    ExecutionHalt --> SecurityAudit
    ExecutionHalt --> RetryPrompt
```

### Security Violation Types

The system detects and handles these security violations:

| Violation Type | Detection Method | Response |
|----------------|------------------|----------|
| **Malicious SQL** | `is_sql_query_safe()` | `MaliciousQueryError` with query rejection |
| **Unauthorized Tables** | Table name validation | `MaliciousQueryError` with table name |
| **Dangerous Imports** | AST analysis | Code cleaning and sanitization |
| **Path Traversal** | Filename validation | Safe path substitution |
| **Code Injection** | AST parsing validation | Code structure validation |

Sources: [pandasai/data_loader/view_loader.py:98-101](), [pandasai/data_loader/sql_loader.py:46-49](), [pandasai/core/code_generation/code_cleaning.py:48-51]()

---

