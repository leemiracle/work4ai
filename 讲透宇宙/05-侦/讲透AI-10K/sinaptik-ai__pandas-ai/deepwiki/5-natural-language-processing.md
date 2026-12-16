<!-- source: DeepWiki mcp.deepwiki.com · repo sinaptik-ai/pandas-ai · page 5 Natural Language Processing · fetched 2026-11-19 -->

# Natural Language Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pandasai/core/code_generation/code_cleaning.py](pandasai/core/code_generation/code_cleaning.py)
- [pandasai/helpers/dataframe_serializer.py](pandasai/helpers/dataframe_serializer.py)
- [tests/unit_tests/core/code_generation/test_code_cleaning.py](tests/unit_tests/core/code_generation/test_code_cleaning.py)
- [tests/unit_tests/helpers/test_dataframe_serializer.py](tests/unit_tests/helpers/test_dataframe_serializer.py)
- [tests/unit_tests/helpers/test_folder.py](tests/unit_tests/helpers/test_folder.py)
- [tests/unit_tests/prompts/test_sql_prompt.py](tests/unit_tests/prompts/test_sql_prompt.py)

</details>



This document covers the natural language processing components that handle the translation of human language queries into executable code within PandasAI. The NLP system serves as the core bridge between user intent and data analysis operations, encompassing DataFrame serialization for LLMs, code generation, validation, and security.

The NLP pipeline consists of three primary stages: DataFrame serialization using `DataframeSerializer`, LLM-driven code generation through the abstraction layer, and code validation through `CodeCleaner`. This architecture ensures secure, reliable translation of natural language to executable Python and SQL code.

For detailed information about specific components, see [Code Generation and Validation](#5.1), [Memory and Conversation Management](#5.2), and [Vector Stores and Training](#5.3).

## DataFrame Serialization for LLMs

The NLP pipeline begins with `DataframeSerializer`, which converts DataFrame objects into a structured text format that LLMs can understand and reason about. This serialization includes schema metadata, column information, and sample data.

### DataFrame Serialization Architecture

```mermaid
graph TD
    A["DataFrame"] --> B["DataframeSerializer.serialize()"]
    B --> C["_truncate_dataframe()"]
    C --> D["truncate_value()"]
    B --> E["Schema metadata extraction"]
    E --> F["table_name, description, columns"]
    B --> G["Sample data via df.head()"]
    G --> H["to_csv() conversion"]
    
    F --> I["<table> XML wrapper"]
    H --> I
    I --> J["Serialized string for LLM"]
    
    subgraph "Metadata Fields"
        K["dialect attribute"]
        L["table_name attribute"] 
        M["description attribute"]
        N["columns JSON"]
        O["dimensions attribute"]
    end
    
    F --> K
    F --> L
    F --> M
    F --> N
    F --> O
```

### Serialization Process

The `DataframeSerializer.serialize()` method creates LLM-consumable representations through several steps:

| Step | Method | Purpose |
|------|--------|---------|
| **Metadata Extraction** | `serialize()` | Extracts `schema.name`, `schema.description`, and column definitions |
| **Data Truncation** | `_truncate_dataframe()` | Limits string values to `MAX_COLUMN_TEXT_LENGTH` (200 chars) |
| **Value Processing** | `truncate_value()` | Converts JSON objects to strings and truncates long text |
| **CSV Generation** | `df.head().to_csv()` | Creates sample data in CSV format |
| **XML Wrapping** | `<table>` tags | Wraps everything in structured XML with attributes |

The output format follows this structure:
```xml
<table dialect="postgres" table_name="table_name" description="..." columns="[...]" dimensions="5x3">
column1,column2,column3
value1,value2,value3
...
</table>
```

Sources: [pandasai/helpers/dataframe_serializer.py:12-46](), [pandasai/helpers/dataframe_serializer.py:48-61]()

## LLM Abstraction Layer

The `LLM` base class provides a unified interface for different language model providers, handling code generation, extraction, and validation. The abstraction supports both direct LLM calls and structured code generation workflows.

### LLM Base Architecture

```mermaid
classDiagram
    class LLM {
        +Optional[str] last_prompt
        +Optional[str] api_key
        +call(instruction: BasePrompt, context: AgentState) str*
        +generate_code(instruction: BasePrompt, context: AgentState) str
        +_extract_code(response: str, separator: str) str
        +_polish_code(code: str) str
        +_is_python_code(string) bool
        +get_system_prompt(memory: Memory) Any
        +prepend_system_prompt(prompt: BasePrompt, memory: Memory)
    }
    
    class FakeLLM {
        +str _output
        +bool called
        +call(instruction: BasePrompt, context: AgentState) str
        +type() str
    }
    
    class GeneratePythonCodeWithSQLPrompt {
        +to_string() str
        +context: AgentState
        +output_type: str
    }
    
    class AgentState {
        +dfs: List[DataFrame]
        +config: Config
        +last_prompt_id: int
    }
    
    LLM <|-- FakeLLM
    LLM --> GeneratePythonCodeWithSQLPrompt : uses
    GeneratePythonCodeWithSQLPrompt --> AgentState : reads
```

### Code Generation Workflow

The `generate_code()` method orchestrates the complete code generation process:

1. **LLM Invocation**: Calls the abstract `call()` method with instruction prompts
2. **Code Extraction**: Uses `_extract_code()` to isolate code blocks from responses
3. **Code Polishing**: Applies `_polish_code()` to clean and standardize output
4. **Syntax Validation**: Employs `_is_python_code()` with `ast.parse()` for validation

Sources: [tests/unit_tests/prompts/test_sql_prompt.py:10-12](), [tests/unit_tests/prompts/test_sql_prompt.py:55-58]()

## Complete NLP Pipeline

The complete natural language processing pipeline integrates DataFrame serialization, LLM interaction, and code cleaning to produce safe, executable code from user queries.

### End-to-End Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant Agent
    participant DataframeSerializer
    participant GeneratePythonCodeWithSQLPrompt
    participant LLM
    participant CodeCleaner
    participant CodeExecutor
    
    User->>Agent: "Natural language query"
    Agent->>DataframeSerializer: serialize(df, dialect="postgres")
    DataframeSerializer->>DataframeSerializer: _truncate_dataframe()
    DataframeSerializer-->>Agent: "<table>...</table>"
    
    Agent->>GeneratePythonCodeWithSQLPrompt: Create prompt with context
    GeneratePythonCodeWithSQLPrompt-->>Agent: Structured prompt
    
    Agent->>LLM: generate_code(prompt, context)
    LLM->>LLM: call() -> _extract_code() -> _polish_code()
    LLM-->>Agent: Raw Python/SQL code
    
    Agent->>CodeCleaner: clean_code(code)
    CodeCleaner->>CodeCleaner: _validate_and_make_table_name_case_sensitive()
    CodeCleaner->>CodeCleaner: _clean_sql_query()
    CodeCleaner->>CodeCleaner: _replace_output_filenames_with_temp_chart()
    CodeCleaner-->>Agent: Validated, secure code
    
    Agent->>CodeExecutor: execute(cleaned_code)
    CodeExecutor-->>Agent: Results
    Agent-->>User: Analysis results
```

### Prompt Generation System

The `GeneratePythonCodeWithSQLPrompt` class creates structured prompts that include:

- **Serialized DataFrames**: Using `DataframeSerializer` output in `<table>` tags
- **Available Functions**: SQL execution functions like `execute_sql_query()`
- **Output Type Templates**: Specific formatting requirements based on expected result type
- **Code Templates**: Initial Python structure with import statements and result declarations

The prompt system supports different output types with specific templates:

| Output Type | Template Example |
|-------------|------------------|
| `"string"` | `{ "type": "string", "value": f"Result: {value}" }` |
| `"number"` | `{ "type": "number", "value": 125 }` |
| `"dataframe"` | `{ "type": "dataframe", "value": pd.DataFrame({...}) }` |
| `"plot"` | `{ "type": "plot", "value": "temp_chart.png" }` |

Sources: [tests/unit_tests/prompts/test_sql_prompt.py:55-103](), [pandasai/helpers/dataframe_serializer.py:24-46]()

## Code Cleaning and Validation

The `CodeCleaner` class provides comprehensive code validation and security checks for LLM-generated code, ensuring safe execution while maintaining functionality.

### CodeCleaner Architecture

```mermaid
graph TD
    A["Raw LLM Code"] --> B["CodeCleaner.clean_code()"]
    B --> C["_replace_output_filenames_with_temp_chart()"]
    C --> D["Remove plt.show() calls"]
    D --> E["ast.parse() - Build AST"]
    E --> F["Iterate AST nodes"]
    
    F --> G["_check_direct_sql_func_def_exists()"]
    G --> H{"SQL function definition?"}
    H -->|Yes| I["Skip node (security)"]
    H -->|No| J["_validate_and_make_table_name_case_sensitive()"]
    
    J --> K["_clean_sql_query()"]
    K --> L["SQLParser.extract_table_names()"]
    L --> M["_replace_table_names()"]
    M --> N{"Table authorized?"}
    N -->|No| O["Raise MaliciousQueryError"]
    N -->|Yes| P["Update AST node"]
    
    P --> Q["astor.to_source()"]
    Q --> R["Clean, validated code"]
    
    I --> Q
```

### Security Validation Process

The `CodeCleaner` implements multiple security layers:

| Validation Type | Method | Purpose |
|----------------|--------|---------|
| **Function Filtering** | `_check_direct_sql_func_def_exists()` | Prevents redefinition of `execute_sql_query()` |
| **Table Authorization** | `_replace_table_names()` | Validates SQL table access against allowed tables |
| **SQL Sanitization** | `_clean_sql_query()` | Removes semicolons, validates table references |
| **File Path Security** | `_replace_output_filenames_with_temp_chart()` | Redirects file outputs to secure temp directories |

### SQL Query Processing

The SQL validation pipeline ensures queries only access authorized data sources:

```mermaid
flowchart LR
    A["SQL Query"] --> B["SQLParser.extract_table_names()"]
    B --> C["Table name list"]
    C --> D["Check against context.dfs"]
    D --> E{"All tables authorized?"}
    E -->|No| F["MaliciousQueryError"]
    E -->|Yes| G["Replace with case-sensitive names"]
    G --> H["Remove trailing semicolons"]
    H --> I["Validated SQL"]
```

The system maintains an `allowed_table_names` dictionary mapping table references to actual DataFrame schema names, preventing unauthorized data access.

Sources: [pandasai/core/code_generation/code_cleaning.py:17-26](), [pandasai/core/code_generation/code_cleaning.py:129-156](), [pandasai/core/code_generation/code_cleaning.py:53-64](), [tests/unit_tests/core/code_generation/test_code_cleaning.py:49-65]()

## Memory and System Prompt Integration

The NLP system integrates closely with PandasAI's memory system to maintain conversation context and generate appropriate system prompts for LLM interactions.

### System Prompt Generation

```mermaid
graph TD
    A["Memory"] --> B["get_system_prompt()"]
    B --> C["GenerateSystemMessagePrompt"]
    C --> D["System prompt string"]
    
    E["BasePrompt"] --> F["prepend_system_prompt()"]
    F --> G["Combined prompt"]
    
    A --> H["get_messages()"]
    H --> I["Previous conversation"]
    
    D --> F
    E --> F
    
    style C fill:#E6E6FA
    style G fill:#98FB98
```

The system provides two key methods for prompt management:

- **`get_system_prompt`**: Generates system-level instructions using `GenerateSystemMessagePrompt` with conversation memory
- **`prepend_system_prompt`**: Combines system prompts with user prompts for models without native chat history support

The `get_messages` method retrieves formatted conversation history from the memory system, enabling context-aware code generation across multiple interactions.

Sources: [pandasai/llm/base.py:122-145]()

## Error Handling and Exceptions

The NLP system includes comprehensive error handling for common failure modes in natural language to code translation.

### Exception Types

| Exception | Trigger Condition | Source Method |
|-----------|-------------------|---------------|
| `NoCodeFoundError` | Invalid Python code after extraction | `_extract_code` |
| `APIKeyNotFoundError` | Missing LLM type implementation | `type` property |
| `MethodNotImplementedError` | Abstract method not implemented | `call` method |

The system uses Python's AST parser as the final validation step, ensuring that only syntactically correct Python code is returned from the generation pipeline. This prevents downstream execution errors and provides clear feedback when code generation fails.

Sources: [pandasai/llm/base.py:12-16](), [pandasai/llm/base.py:117-118](), [pandasai/llm/base.py:156-159]()

---

