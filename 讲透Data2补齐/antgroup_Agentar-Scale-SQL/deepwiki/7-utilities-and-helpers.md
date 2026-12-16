<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/Agentar-Scale-SQL · page 7 Utilities and Helpers · fetched 2026-11-24 -->

# Utilities and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ScaleSQL/utils/__init__.py](ScaleSQL/utils/__init__.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the utility modules and helper functions available in the `ScaleSQL/utils/` package. These utilities provide foundational support for logging, environment configuration, data formatting, token counting, timeout management, and various display and I/O operations used throughout the Agentar-Scale-SQL system.

For detailed information about specific utility subsystems:
- **Logging configuration**: See [Logging System](#7.1)
- **Data formatting utilities**: See [Data Formatting Utilities](#7.2)
- **Environment variable management**: See [Environment Configuration](#7.3)

This page documents the overall utility architecture, module organization, and utility functions that don't have dedicated sub-pages (such as timeout decorators, token counting, display functions, and JSON I/O operations).

## Utility Module Structure

The `ScaleSQL/utils/` package exports utility functions from multiple specialized modules, providing a centralized access point for common operations used across preprocessing workflows, core modules, and infrastructure components.

```mermaid
graph TB
    subgraph "ScaleSQL/utils/"
        INIT["__init__.py<br/>Central Export Point"]
        
        subgraph "Module Files"
            LOAD_ENV["load_env.py<br/>Environment Configuration"]
            MARKDOWN["markdown.py<br/>Markdown Formatting"]
            QWEN["qwen_count_token.py<br/>Token Counting"]
            TIMEOUT["timeout.py<br/>Timeout Decorator"]
            UTILS["utils.py<br/>General Utilities"]
            LOGGING["logging.py<br/>Logger Setup"]
        end
        
        subgraph "Exported Functions"
            ENV_FUNCS["read_env()"]
            MD_FUNCS["dict_to_markdown()"]
            TOKEN_FUNCS["count_qwen_tokens()"]
            TO_FUNCS["timeout()"]
            DISPLAY_FUNCS["display_execution_result()<br/>display_for_merge()<br/>display_for_selection()<br/>display_matched_contents()<br/>display_similar_questions()"]
            JSON_FUNCS["read_json()<br/>save_or_append_json()"]
            DB_FUNCS["get_cursor_from_path()<br/>get_worker_db_uri()"]
            LOG_FUNCS["setup_logging()"]
        end
    end
    
    INIT --> LOAD_ENV
    INIT --> MARKDOWN
    INIT --> QWEN
    INIT --> TIMEOUT
    INIT --> UTILS
    INIT --> LOGGING
    
    LOAD_ENV --> ENV_FUNCS
    MARKDOWN --> MD_FUNCS
    QWEN --> TOKEN_FUNCS
    TIMEOUT --> TO_FUNCS
    UTILS --> DISPLAY_FUNCS
    UTILS --> JSON_FUNCS
    UTILS --> DB_FUNCS
    LOGGING --> LOG_FUNCS
```

**Sources:** [ScaleSQL/utils/__init__.py:1-34]()

## Utility Function Categories

The utility functions are organized into seven primary categories based on their functionality:

| Category | Module | Primary Functions | Documentation |
|----------|--------|------------------|---------------|
| Environment Configuration | `load_env.py` | `read_env()` | [Page 7.3](#7.3) |
| Data Formatting | `markdown.py` | `dict_to_markdown()` | [Page 7.2](#7.2) |
| Logging | `logging.py` | `setup_logging()` | [Page 7.1](#7.1) |
| Token Counting | `qwen_count_token.py` | `count_qwen_tokens()` | This page |
| Timeout Management | `timeout.py` | `timeout()` | This page |
| Display Functions | `utils.py` | `display_*()` functions | This page |
| JSON I/O | `utils.py` | `read_json()`, `save_or_append_json()` | This page |
| Database Utilities | `utils.py` | `get_cursor_from_path()`, `get_worker_db_uri()` | This page |

**Sources:** [ScaleSQL/utils/__init__.py:1-34]()

## Utility Usage Across the System

The utilities are consumed by various components throughout the Agentar-Scale-SQL architecture:

```mermaid
graph LR
    subgraph "Consumers"
        WORKFLOWS["workflows/<br/>Preprocessing Scripts"]
        MODULES["modules/<br/>Core Business Logic"]
        LLM["llms/<br/>LLM Integration"]
        EXEC["executions/<br/>Query Execution"]
        RET["retrievers/<br/>Vector Search"]
    end
    
    subgraph "Utils Package"
        JSON_IO["read_json()<br/>save_or_append_json()"]
        ENV_MGMT["read_env()"]
        LOGGING_SETUP["setup_logging()"]
        DISPLAY["display_*()"]
        DB_UTILS["get_cursor_from_path()<br/>get_worker_db_uri()"]
        TIMEOUT_DEC["@timeout"]
        TOKEN_COUNT["count_qwen_tokens()"]
        MARKDOWN_FMT["dict_to_markdown()"]
    end
    
    WORKFLOWS --> JSON_IO
    WORKFLOWS --> LOGGING_SETUP
    WORKFLOWS --> DISPLAY
    
    MODULES --> JSON_IO
    MODULES --> DISPLAY
    MODULES --> MARKDOWN_FMT
    
    LLM --> ENV_MGMT
    LLM --> TOKEN_COUNT
    
    EXEC --> DB_UTILS
    EXEC --> TIMEOUT_DEC
    
    RET --> LOGGING_SETUP
```

**Sources:** [ScaleSQL/utils/__init__.py:1-34]()

## Token Counting Utilities

### `count_qwen_tokens()`

The `count_qwen_tokens()` function provides token counting for Qwen language models, enabling precise calculation of token usage for prompts and responses. This is essential for managing model context windows and API costs when using Qwen-based models in the system.

**Module:** `qwen_count_token.py`

**Purpose:**
- Calculate token count for input text using Qwen tokenizer
- Support context window management
- Enable token budget tracking

**Usage Context:** This utility is primarily used within the LLM integration layer ([Page 5.1](#5.1)) when working with Qwen models to ensure prompts stay within token limits and to track API usage.

**Sources:** [ScaleSQL/utils/__init__.py:3](), [ScaleSQL/utils/__init__.py:23]()

## Timeout Management

### `timeout()` Decorator

The `timeout()` decorator provides a mechanism to enforce time limits on function execution, preventing operations from blocking indefinitely. This is particularly important for database queries and external API calls.

**Module:** `timeout.py`

**Key Features:**
- Function-level timeout enforcement
- Configurable timeout duration
- Exception handling for timeout events
- Support for concurrent operations

**Usage Context:** The timeout decorator is commonly used in:
- Database query execution ([Page 5.2](#5.2))
- LLM API calls with response time limits
- Vector database retrieval operations

**Example Application:**
```python
from ScaleSQL.utils import timeout

@timeout(seconds=30)
def query_database(sql):
    # Database operation with 30-second timeout
    pass
```

**Sources:** [ScaleSQL/utils/__init__.py:4](), [ScaleSQL/utils/__init__.py:24]()

## Display Functions

The `utils.py` module provides several specialized display functions for formatting and presenting data during preprocessing and debugging. These functions create human-readable output for various system operations.

```mermaid
graph TB
    subgraph "Display Function Categories"
        EXEC_DISPLAY["display_execution_result()<br/>Shows SQL execution results"]
        MERGE_DISPLAY["display_for_merge()<br/>Formats candidate SQL for merging"]
        SEL_DISPLAY["display_for_selection()<br/>Formats candidates for selection"]
        MATCH_DISPLAY["display_matched_contents()<br/>Shows retrieved database content"]
        SIMILAR_DISPLAY["display_similar_questions()<br/>Shows similar training examples"]
    end
    
    subgraph "Use Cases"
        DEBUG["Debugging<br/>Preprocessing"]
        LOGGING["Runtime<br/>Logging"]
        EVAL["Result<br/>Evaluation"]
    end
    
    EXEC_DISPLAY --> DEBUG
    EXEC_DISPLAY --> EVAL
    
    MERGE_DISPLAY --> DEBUG
    SEL_DISPLAY --> DEBUG
    
    MATCH_DISPLAY --> LOGGING
    SIMILAR_DISPLAY --> LOGGING
```

### `display_execution_result()`

Formats SQL execution results for display, showing query outcomes, error messages, and execution metadata. Used extensively in the query execution system ([Page 5.2](#5.2)).

### `display_for_merge()`

Formats multiple SQL candidates for the merging stage, presenting them in a structured way for the merge operation. Used in the future SQL candidate generation module ([Page 9.2](#9.2)).

### `display_for_selection()`

Formats SQL candidates for the selection module, organizing them for evaluation and ranking. Supports the SQL selection process ([Page 9.3](#9.3)).

### `display_matched_contents()`

Displays retrieved database cell values and content that match the query context. Used in database cell retrieval ([Page 3.3](#3.3)).

### `display_similar_questions()`

Shows similar training questions retrieved from the vector database, with similarity scores and metadata. Used in training skeleton retrieval ([Page 3.2](#3.2)).

**Sources:** [ScaleSQL/utils/__init__.py:5-10](), [ScaleSQL/utils/__init__.py:25-29]()

## JSON I/O Utilities

The `utils.py` module provides two essential functions for JSON file operations used throughout the preprocessing pipeline and data management workflows.

### `read_json()`

Reads and parses JSON files, returning Python dictionaries or lists.

**Parameters:**
- File path to JSON file

**Returns:**
- Parsed JSON data structure

**Usage:** Loading configuration files, training data, schema definitions, and other JSON-formatted inputs across all preprocessing workflows ([Page 3](#3)).

### `save_or_append_json()`

Saves data to JSON files with support for appending to existing files, enabling incremental data collection and result aggregation.

**Parameters:**
- File path for output
- Data to save
- Append mode flag

**Returns:**
- Success/failure status

**Usage:** Saving preprocessing outputs, intermediate results, and generated schemas. Particularly useful in workflows that process data in batches and need to accumulate results incrementally.

**Sources:** [ScaleSQL/utils/__init__.py:5-15](), [ScaleSQL/utils/__init__.py:19-20]()

## Database Utilities

The `utils.py` module provides specialized utilities for database connection management and cursor creation used in the preprocessing pipeline and query execution system.

### `get_cursor_from_path()`

Creates a database cursor from a SQLite database file path, enabling direct database operations during preprocessing.

**Parameters:**
- Database file path

**Returns:**
- SQLite database cursor object

**Usage Context:**
- Schema introspection during light schema generation ([Page 3.1](#3.1))
- Database cell value extraction ([Page 3.3](#3.3))
- DDL schema generation ([Page 3.4](#3.4))

### `get_worker_db_uri()`

Generates SQLAlchemy database URIs for worker processes, supporting distributed processing of large datasets.

**Parameters:**
- Database identifier or path
- Worker configuration

**Returns:**
- Formatted database URI string

**Usage Context:**
- Multi-process preprocessing workflows
- Parallel database cell indexing
- Distributed schema generation

**Sources:** [ScaleSQL/utils/__init__.py:5-15](), [ScaleSQL/utils/__init__.py:31-32]()

## Utility Integration Example

The following diagram illustrates how multiple utilities work together in a typical preprocessing workflow:

```mermaid
sequenceDiagram
    participant Workflow as "Preprocessing Workflow"
    participant Logger as "setup_logging()"
    participant JSON as "read_json()"
    participant DB as "get_cursor_from_path()"
    participant Display as "display_*() functions"
    participant Save as "save_or_append_json()"
    
    Workflow->>Logger: Initialize logging
    Logger-->>Workflow: Logger configured
    
    Workflow->>JSON: Load training data
    JSON-->>Workflow: Parsed JSON data
    
    Workflow->>DB: Get database cursor
    DB-->>Workflow: Cursor object
    
    Note over Workflow: Process data and<br/>generate results
    
    Workflow->>Display: Format results for display
    Display-->>Workflow: Formatted output
    
    Workflow->>Save: Save results to JSON
    Save-->>Workflow: Write complete
```

**Sources:** [ScaleSQL/utils/__init__.py:1-34]()

## Import and Usage Patterns

All utility functions are exported through the central `__init__.py` module, enabling clean imports throughout the codebase:

```python
# Standard import pattern
from ScaleSQL.utils import (
    read_json,
    save_or_append_json,
    setup_logging,
    timeout,
    display_execution_result
)

# Environment configuration
from ScaleSQL.utils import read_env

# Markdown formatting
from ScaleSQL.utils import dict_to_markdown

# Token counting
from ScaleSQL.utils import count_qwen_tokens

# Database utilities
from ScaleSQL.utils import get_cursor_from_path, get_worker_db_uri
```

The `__all__` export list ([ScaleSQL/utils/__init__.py:18-33]()) explicitly defines the public API surface, ensuring that only intended functions are accessible to consumers.

**Sources:** [ScaleSQL/utils/__init__.py:1-34]()

## Related Documentation

For detailed information about specific utility subsystems:
- **Logging configuration and best practices**: [Logging System](#7.1)
- **Markdown and data formatting utilities**: [Data Formatting Utilities](#7.2)
- **Environment variable loading and LLM credentials**: [Environment Configuration](#7.3)

For information about how utilities integrate with other system components:
- **LLM Integration** (uses environment and token utilities): [Page 5.1](#5.1)
- **Query Execution System** (uses database and timeout utilities): [Page 5.2](#5.2)
- **Preprocessing Pipeline** (uses JSON, display, and database utilities): [Page 3](#3)

**Sources:** [ScaleSQL/utils/__init__.py:1-34]()

---

