<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/Agentar-Scale-SQL · page 5 Infrastructure Components · fetched 2026-11-24 -->

# Infrastructure Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the foundational infrastructure systems that support Agentar-Scale-SQL's core functionality. These components provide essential services including LLM integration, database execution, vector storage, prompt template management, exception handling, and utility functions.

The infrastructure layer abstracts external dependencies and provides consistent interfaces for:
- **Language Model Integration** - Unified client for OpenAI-compatible APIs (see [LLM Integration](#5.1))
- **Database Query Execution** - SQLAlchemy-based execution with error handling (see [Query Execution System](#5.2))
- **Vector Storage and Retrieval** - ChromaDB abstraction for semantic search (see [Vector Store System](#5.3))
- **Prompt Template Management** - YAML-based prompt definitions and utilities (see [Prompt Management](#5.4))
- **Error Management** - Structured exception hierarchy (see [Exception Handling and Error Management](#6))
- **Common Utilities** - Logging, environment configuration, and formatting (see [Utilities and Helpers](#7))

This page provides an architectural overview of how these components interact. Detailed implementation documentation is available in the sub-pages listed above.

**Sources:** [README.md:67-81]()

---

## Infrastructure Architecture Overview

The infrastructure components form a layered architecture that supports both the preprocessing pipeline and the future runtime query processing system.

### System-Level Infrastructure Organization

```mermaid
graph TB
    subgraph "Application Layer"
        WORKFLOWS["workflows/<br/>schema_generation.py<br/>train_skeleton_process.py<br/>database_cell_process.py"]
        MODULES["modules/<br/>keyword_extraction.py<br/>light_schema.py<br/>metadata_generation.py<br/>retrieve.py"]
    end
    
    subgraph "Infrastructure Layer"
        subgraph "External Integration"
            LLM["llms/<br/>llm.py<br/>__init__.py"]
            RETRIEVE["retrievers/<br/>base.py<br/>chroma.py"]
            EXEC["executions/<br/>base.py<br/>sqlalchemy.py"]
        end
        
        subgraph "Configuration & Templates"
            PROMPT["prompts/<br/>utils.py<br/>nlu.yaml<br/>database_understanding.yaml"]
            CONFIG["config/<br/>pipeline_config.yaml"]
        end
        
        subgraph "Error Management"
            EXCEPT["exceptions/<br/>base.py<br/>execution.py<br/>retrieve.py"]
        end
        
        subgraph "Utilities"
            UTILS["utils/<br/>logging.py<br/>load_env.py<br/>markdown.py"]
        end
    end
    
    subgraph "External Systems"
        OPENAI["OpenAI-Compatible<br/>LLM APIs"]
        CHROMADB["ChromaDB<br/>Vector Store"]
        SQLDB["SQL Databases<br/>via SQLAlchemy"]
    end
    
    WORKFLOWS --> MODULES
    MODULES --> LLM
    MODULES --> RETRIEVE
    MODULES --> EXEC
    MODULES --> PROMPT
    
    LLM --> UTILS
    LLM --> EXCEPT
    LLM --> CONFIG
    
    RETRIEVE --> EXCEPT
    EXEC --> EXCEPT
    
    PROMPT --> UTILS
    
    LLM --> OPENAI
    RETRIEVE --> CHROMADB
    EXEC --> SQLDB
```

**Sources:** [README.md:67-81]()

---

## Component Categories

The infrastructure is organized into six functional categories:

| Category | Directory | Purpose | Key Classes/Modules |
|----------|-----------|---------|---------------------|
| **LLM Integration** | `ScaleSQL/llms/` | Unified interface for language model APIs | `llm.py`, `__init__.py` |
| **Vector Storage** | `ScaleSQL/retrievers/` | Semantic search and retrieval abstractions | `base.py`, `chroma.py` |
| **Query Execution** | `ScaleSQL/executions/` | Database query execution layer | `base.py`, `sqlalchemy.py` |
| **Prompt Management** | `ScaleSQL/prompts/` | Template storage and rendering | `utils.py`, YAML templates |
| **Exception Handling** | `ScaleSQL/exceptions/` | Structured error types and error codes | `base.py`, `execution.py`, `retrieve.py` |
| **Utilities** | `ScaleSQL/utils/` | Common helper functions | `logging.py`, `load_env.py`, `markdown.py` |

**Sources:** [README.md:67-81]()

---

## LLM Integration Layer

### Overview

The `ScaleSQL/llms/` module provides a unified abstraction for interacting with OpenAI-compatible language model APIs. This layer enables the system to use various LLM providers (OpenAI, Azure OpenAI, local vLLM instances) through a consistent interface.

### Code Structure

```mermaid
graph LR
    subgraph "llms Module"
        INIT["llms/__init__.py<br/>exports: get_openai_client"]
        LLM["llms/llm.py<br/>get_openai_client()<br/>create_completion()"]
    end
    
    subgraph "Dependencies"
        ENV["utils/load_env.py<br/>load_llm_credentials()"]
        EXCEPT["exceptions/base.py<br/>ScaleSQLException"]
    end
    
    subgraph "Configuration"
        ENVFILE[".env<br/>OPENAI_API_KEY<br/>OPENAI_BASE_URL<br/>OPENAI_API_VERSION"]
    end
    
    subgraph "External API"
        OPENAI_API["OpenAI SDK<br/>openai.OpenAI"]
    end
    
    LLM --> ENV
    LLM --> ENVFILE
    LLM --> EXCEPT
    LLM --> OPENAI_API
    INIT --> LLM
```

### Key Functionality

The LLM integration layer provides:

- **Client Factory**: `get_openai_client()` function creates configured OpenAI client instances with credentials from `.env`
- **Credential Management**: Loads `OPENAI_API_KEY`, `OPENAI_BASE_URL`, and `OPENAI_API_VERSION` from environment
- **Unified Interface**: Abstracts differences between OpenAI, Azure, and vLLM endpoints
- **Error Handling**: Wraps API errors in `ScaleSQLException` hierarchy

### Usage in System

The LLM client is used throughout the system for:
- **Keyword Extraction**: `modules/keyword_extraction.py` uses LLM for database literal extraction
- **Metadata Generation**: `modules/metadata_generation.py` generates table and column annotations
- **Future Query Processing**: Task understanding and SQL generation modules will leverage this interface

For detailed implementation documentation, see [LLM Integration](#5.1).

**Sources:** [README.md:67-81]()

---

## Query Execution System

### Overview

The `ScaleSQL/executions/` module provides a database-agnostic query execution layer built on SQLAlchemy. This infrastructure enables SQL query execution with structured request/response models and comprehensive error handling.

### Execution Architecture

```mermaid
graph TB
    subgraph "Execution Module"
        BASE["executions/base.py<br/>ExecutionRequest<br/>ExecutionResponse<br/>ExecutionError"]
        SQLALCH["executions/sqlalchemy.py<br/>SQLAlchemyExecutor<br/>execute_query()"]
    end
    
    subgraph "Data Models"
        REQ["ExecutionRequest<br/>- query: str<br/>- database_path: str<br/>- timeout: int"]
        RESP["ExecutionResponse<br/>- result: List[Dict]<br/>- execution_time: float<br/>- row_count: int"]
        ERR["ExecutionError<br/>- error_message: str<br/>- error_type: str<br/>- traceback: str"]
    end
    
    subgraph "Exception Layer"
        EXEC_EXC["exceptions/execution.py<br/>ExecutionException<br/>TimeoutException<br/>SQLSyntaxException"]
    end
    
    subgraph "External Library"
        SA["SQLAlchemy<br/>create_engine()<br/>text()<br/>execute()"]
    end
    
    BASE --> REQ
    BASE --> RESP
    BASE --> ERR
    
    SQLALCH --> BASE
    SQLALCH --> EXEC_EXC
    SQLALCH --> SA
```

### Execution Flow

The execution system follows this pattern:

1. **Request Creation**: Application creates `ExecutionRequest` with query and database path
2. **Executor Invocation**: `SQLAlchemyExecutor.execute_query()` processes the request
3. **Database Connection**: SQLAlchemy engine created for target database
4. **Query Execution**: SQL executed with timeout and error handling
5. **Response Building**: Results packaged in `ExecutionResponse` or `ExecutionError`

### Features

- **Timeout Control**: Configurable query timeout to prevent long-running queries
- **Connection Pooling**: Efficient database connection management
- **Result Serialization**: Query results converted to JSON-serializable format
- **Error Classification**: Distinguishes syntax errors, timeout errors, and runtime exceptions

For detailed API documentation, see [Query Execution System](#5.2).

**Sources:** [README.md:67-81]()

---

## Vector Store System

### Overview

The `ScaleSQL/retrievers/` module provides an abstraction layer for vector databases, with ChromaDB as the concrete implementation. This infrastructure enables semantic search over training skeletons and database cell values.

### Vector Store Architecture

```mermaid
graph TB
    subgraph "Retrieval Module"
        BASE["retrievers/base.py<br/>BaseRetriever<br/>retrieve()<br/>add_documents()"]
        CHROMA["retrievers/chroma.py<br/>ChromaRetriever<br/>init_collection()<br/>query_vectors()"]
    end
    
    subgraph "Data Models"
        DOC["Document<br/>- content: str<br/>- metadata: Dict<br/>- embedding: List[float]"]
        QUERY["QueryRequest<br/>- query_text: str<br/>- top_k: int<br/>- filter: Dict"]
        RESULT["QueryResult<br/>- documents: List[Document]<br/>- scores: List[float]<br/>- distances: List[float]"]
    end
    
    subgraph "Embedding Model"
        EMB["sentence-transformers<br/>all-MiniLM-L6-v2"]
    end
    
    subgraph "Storage Backend"
        CHROMADB["ChromaDB<br/>/tmp/ScaleSQL/chroma/<br/>bird_train_skeleton/<br/>bird_test/"]
    end
    
    subgraph "Exception Layer"
        RET_EXC["exceptions/retrieve.py<br/>RetrievalException<br/>CollectionNotFoundException"]
    end
    
    BASE --> DOC
    BASE --> QUERY
    BASE --> RESULT
    
    CHROMA --> BASE
    CHROMA --> EMB
    CHROMA --> CHROMADB
    CHROMA --> RET_EXC
```

### Vector Database Collections

The system maintains two primary vector database collections:

| Collection | Location | Purpose | Content Type |
|------------|----------|---------|--------------|
| **bird_train_skeleton** | `/tmp/ScaleSQL/chroma/bird_train_skeleton/` | Training pattern retrieval | Question skeletons with SQL patterns |
| **bird_test** | `/tmp/ScaleSQL/chroma/bird_test/` | Database cell retrieval | Cell values with table/column metadata |

### Embedding Pipeline

```mermaid
graph LR
    subgraph "Input"
        TEXT["Text Input<br/>question or cell value"]
    end
    
    subgraph "Embedding Generation"
        MODEL["all-MiniLM-L6-v2<br/>384-dimensional vectors"]
    end
    
    subgraph "Vector Storage"
        CHROMA["ChromaDB<br/>persistent storage"]
    end
    
    subgraph "Retrieval"
        SEARCH["Similarity Search<br/>cosine distance"]
        RESULTS["Top-K Results<br/>with metadata"]
    end
    
    TEXT --> MODEL
    MODEL --> CHROMA
    CHROMA --> SEARCH
    SEARCH --> RESULTS
```

### Usage Patterns

The vector store is used in two preprocessing workflows:

- **Training Skeleton Processing**: `workflows/train_skeleton_process.py` indexes question skeletons for pattern matching
- **Database Cell Processing**: `workflows/database_cell_process.py` indexes cell values for semantic search

For implementation details, see [Vector Store System](#5.3).

**Sources:** [README.md:67-81](), [README.md:159-176]()

---

## Prompt Management System

### Overview

The `ScaleSQL/prompts/` module provides a template-based system for managing LLM prompts. Prompts are stored in YAML files and loaded dynamically with variable substitution support.

### Prompt System Architecture

```mermaid
graph TB
    subgraph "Prompt Module"
        UTILS["prompts/utils.py<br/>load_prompt()<br/>render_template()<br/>get_prompt_path()"]
    end
    
    subgraph "Prompt Templates"
        NLU["prompts/nlu.yaml<br/>keyword_extraction:<br/>  system:<br/>  user:"]
        DB["prompts/database_understanding.yaml<br/>table_annotation:<br/>column_annotation:"]
    end
    
    subgraph "Template Variables"
        VARS["Variable Substitution<br/>{{ question }}<br/>{{ schema }}<br/>{{ examples }}"]
    end
    
    subgraph "Consumers"
        KEYWORD["modules/keyword_extraction.py<br/>uses: nlu.yaml"]
        META["modules/metadata_generation.py<br/>uses: database_understanding.yaml"]
    end
    
    NLU --> UTILS
    DB --> UTILS
    UTILS --> VARS
    UTILS --> KEYWORD
    UTILS --> META
```

### Prompt Template Structure

YAML prompt files follow this structure:

```yaml
prompt_name:
  system: "System role instructions"
  user: "User prompt with {{ variables }}"
  examples:
    - input: "example input"
      output: "example output"
```

### Key Features

- **Template Storage**: YAML-based prompt definitions in `ScaleSQL/prompts/`
- **Variable Substitution**: Jinja2-style `{{ variable }}` syntax for dynamic content
- **Multi-Part Prompts**: Support for `system`, `user`, and `examples` sections
- **Centralized Management**: All prompts in one location for easy versioning
- **Type Safety**: Schema validation for prompt structure

### Prompt Categories

| Category | File | Purpose |
|----------|------|---------|
| **NLU Prompts** | `nlu.yaml` | Keyword extraction and question skeleton generation |
| **Database Understanding** | `database_understanding.yaml` | Table and column annotation generation |

For detailed prompt specifications, see [Prompt Management](#5.4).

**Sources:** [README.md:67-81]()

---

## Exception Handling Infrastructure

### Exception Hierarchy

The `ScaleSQL/exceptions/` module defines a structured exception hierarchy for error management across the system.

```mermaid
graph TD
    BASE["exceptions/base.py<br/>ScaleSQLException<br/>- error_code: ErrorCode<br/>- message: str<br/>- context: Dict"]
    
    EXEC["exceptions/execution.py<br/>ExecutionException<br/>TimeoutException<br/>SQLSyntaxException<br/>ConnectionException"]
    
    RET["exceptions/retrieve.py<br/>RetrievalException<br/>CollectionNotFoundException<br/>EmbeddingException<br/>VectorStoreException"]
    
    CODES["Error Code Enum<br/>EXECUTION_ERROR: 1001<br/>TIMEOUT_ERROR: 1002<br/>RETRIEVAL_ERROR: 2001<br/>EMBEDDING_ERROR: 2002"]
    
    BASE --> EXEC
    BASE --> RET
    BASE --> CODES
```

### Error Handling Pattern

The infrastructure enforces this error handling pattern:

1. **Catch Exceptions**: Infrastructure components catch external library exceptions
2. **Wrap in Custom Type**: Convert to appropriate `ScaleSQLException` subclass
3. **Add Context**: Include relevant debugging information (query, database, etc.)
4. **Assign Error Code**: Use standardized error codes for categorization
5. **Propagate**: Allow application layer to handle or log

### Exception Categories

| Module | Exception Types | Purpose |
|--------|----------------|---------|
| `execution.py` | `ExecutionException`, `TimeoutException`, `SQLSyntaxException` | Database query errors |
| `retrieve.py` | `RetrievalException`, `CollectionNotFoundException`, `EmbeddingException` | Vector search errors |
| `base.py` | `ScaleSQLException`, `ConfigurationException` | General system errors |

For comprehensive exception documentation, see [Exception Handling and Error Management](#6).

**Sources:** [README.md:67-81]()

---

## Utility Systems

### Overview

The `ScaleSQL/utils/` module provides common utility functions used throughout the system.

### Utility Module Structure

```mermaid
graph TB
    subgraph "Utility Modules"
        LOG["utils/logging.py<br/>setup_logger()<br/>get_logger()<br/>log_decorator()"]
        
        ENV["utils/load_env.py<br/>load_llm_credentials()<br/>get_env_variable()<br/>validate_config()"]
        
        MD["utils/markdown.py<br/>format_table()<br/>escape_markdown()<br/>render_schema()"]
    end
    
    subgraph "Configuration Sources"
        ENVFILE[".env<br/>API keys<br/>base URLs"]
        
        YAML["pipeline_config.yaml<br/>dataset paths<br/>model configs"]
    end
    
    subgraph "Consumers"
        LLM_MOD["llms/llm.py"]
        WORKFLOWS["workflows/"]
        MODULES["modules/"]
    end
    
    ENV --> ENVFILE
    ENV --> YAML
    
    LOG --> WORKFLOWS
    LOG --> MODULES
    
    ENV --> LLM_MOD
    MD --> MODULES
```

### Logging System

The logging infrastructure provides:

- **Centralized Configuration**: Single `setup_logger()` call configures all loggers
- **Structured Output**: JSON-formatted logs for production environments
- **Log Levels**: DEBUG, INFO, WARNING, ERROR with configurable filtering
- **Performance Tracking**: `log_decorator()` for function execution timing

### Environment Configuration

The environment system manages:

- **Credential Loading**: Loads API keys and URLs from `.env` file
- **Path Resolution**: Resolves dataset and model paths from `pipeline_config.yaml`
- **Validation**: Ensures required configuration values are present
- **Type Conversion**: Converts string configs to appropriate Python types

### Markdown Utilities

The markdown formatting tools provide:

- **Table Rendering**: Converts data structures to markdown tables
- **Schema Formatting**: Pretty-prints database schemas for prompts
- **Escape Utilities**: Handles special characters in markdown output

For detailed utility documentation, see [Utilities and Helpers](#7).

**Sources:** [README.md:67-81](), [README.md:131-141]()

---

## Component Interaction Patterns

### Dependency Flow

The following diagram shows how infrastructure components depend on each other:

```mermaid
graph TD
    subgraph "Application Layer"
        APP["Workflows & Modules"]
    end
    
    subgraph "Infrastructure Components"
        LLM["llms/llm.py"]
        EXEC["executions/sqlalchemy.py"]
        RET["retrievers/chroma.py"]
        PROMPT["prompts/utils.py"]
    end
    
    subgraph "Foundation Layer"
        ENV["utils/load_env.py"]
        LOG["utils/logging.py"]
        EXCEPT["exceptions/base.py"]
    end
    
    subgraph "Configuration"
        ENVFILE[".env"]
        CONFIG["pipeline_config.yaml"]
    end
    
    APP --> LLM
    APP --> EXEC
    APP --> RET
    APP --> PROMPT
    
    LLM --> ENV
    LLM --> LOG
    LLM --> EXCEPT
    
    EXEC --> LOG
    EXEC --> EXCEPT
    
    RET --> LOG
    RET --> EXCEPT
    
    PROMPT --> LOG
    
    ENV --> ENVFILE
    ENV --> CONFIG
```

### Cross-Component Communication

Infrastructure components interact through these patterns:

1. **Exception Propagation**: All components use `ScaleSQLException` hierarchy for error handling
2. **Logging Convention**: All components use `get_logger(__name__)` for consistent logging
3. **Configuration Loading**: All components access configuration through `load_env.py` utilities
4. **Async Support**: Components designed for potential async/await integration in future

**Sources:** [README.md:67-81]()

---

## Configuration Management

### Configuration Files

The infrastructure layer relies on two primary configuration files:

| File | Location | Purpose | Format |
|------|----------|---------|--------|
| `.env` | Project root | API credentials and external service URLs | Key-value pairs |
| `pipeline_config.yaml` | `ScaleSQL/workflows/config/` | Dataset paths and processing parameters | YAML |

### Environment Variables

Required environment variables in `.env`:

```
OPENAI_API_KEY=sk-...
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_API_VERSION=2023-05-15
ANONYMIZED_TELEMETRY=False
```

### Pipeline Configuration

Key configuration values in `pipeline_config.yaml`:

```yaml
dataset_folder: /temp/bird_test
column_meaning_path: /path/to/column_meaning.json
embedding_model: ./ScaleSQL/model/all-MiniLM-L6-v2
chroma_persist_directory: /tmp/ScaleSQL/chroma
```

**Sources:** [README.md:131-141](), [README.md:159-176]()

---

## Infrastructure Initialization Sequence

### System Startup Flow

```mermaid
graph TD
    START["System Start"]
    
    LOAD_ENV["Load Environment<br/>utils/load_env.py<br/>parse .env file"]
    
    LOAD_CONFIG["Load Pipeline Config<br/>parse pipeline_config.yaml"]
    
    SETUP_LOG["Setup Logging<br/>utils/logging.py<br/>configure handlers"]
    
    INIT_LLM["Initialize LLM Client<br/>llms/llm.py<br/>create OpenAI client"]
    
    INIT_EMB["Load Embedding Model<br/>all-MiniLM-L6-v2<br/>into memory"]
    
    INIT_CHROMA["Initialize ChromaDB<br/>connect to collections"]
    
    READY["Infrastructure Ready<br/>for workflows"]
    
    START --> LOAD_ENV
    LOAD_ENV --> LOAD_CONFIG
    LOAD_CONFIG --> SETUP_LOG
    SETUP_LOG --> INIT_LLM
    INIT_LLM --> INIT_EMB
    INIT_EMB --> INIT_CHROMA
    INIT_CHROMA --> READY
```

### Initialization Responsibilities

Each infrastructure component handles its own initialization:

- **Environment Loader**: Validates presence of required environment variables on import
- **Logger**: Configures console and file handlers with appropriate formatting
- **LLM Client**: Creates OpenAI client with credentials and base URL
- **Embedding Model**: Downloads and caches model if not present locally
- **ChromaDB**: Creates persistent storage directory and initializes collections

**Sources:** [README.md:87-128]()

---

## Performance Considerations

### Optimization Strategies

The infrastructure implements several performance optimizations:

| Component | Optimization | Benefit |
|-----------|--------------|---------|
| **LLM Client** | Connection pooling | Reduces API latency |
| **SQLAlchemy** | Query result streaming | Handles large result sets |
| **ChromaDB** | Batch embedding | Faster indexing |
| **Embedding Model** | GPU acceleration | 10x faster inference |
| **Logging** | Async handlers | Non-blocking I/O |

### Resource Management

Infrastructure components follow these resource management patterns:

- **Context Managers**: Database connections and file handles use `with` statements
- **Connection Pooling**: Reuse database and API connections
- **Memory Limits**: Vector store collections have size limits to prevent OOM
- **Timeout Controls**: All external API calls have configurable timeouts

**Sources:** [README.md:115-119]()

---

## Extensibility Points

### Adding New Components

The infrastructure is designed for extensibility:

1. **New LLM Provider**: Implement `get_openai_client()` for new API
2. **New Vector Store**: Subclass `BaseRetriever` in `retrievers/base.py`
3. **New Execution Engine**: Subclass base executor in `executions/base.py`
4. **New Prompt Templates**: Add YAML files to `prompts/` directory

### Interface Contracts

Infrastructure components expose consistent interfaces:

```python
# Retriever interface
class BaseRetriever:
    def retrieve(self, query: str, top_k: int) -> List[Document]
    def add_documents(self, documents: List[Document]) -> None

# Executor interface  
class BaseExecutor:
    def execute(self, request: ExecutionRequest) -> ExecutionResponse

# LLM interface
def get_openai_client(config: Dict) -> OpenAI
```

**Sources:** [README.md:67-81]()

---

## Summary

The infrastructure layer provides robust, well-abstracted foundations for Agentar-Scale-SQL:

- **LLM Integration** ([5.1](#5.1)): Unified OpenAI-compatible API client
- **Query Execution** ([5.2](#5.2)): SQLAlchemy-based database execution with error handling
- **Vector Storage** ([5.3](#5.3)): ChromaDB abstraction for semantic search
- **Prompt Management** ([5.4](#5.4)): YAML-based template system
- **Exception Handling** ([6](#6)): Structured error hierarchy with error codes
- **Utilities** ([7](#7)): Logging, configuration, and formatting helpers

These components form a cohesive infrastructure that enables the preprocessing pipeline and will support the future runtime query processing system. Each component follows consistent patterns for error handling, logging, and configuration, making the system maintainable and extensible.

**Sources:** [README.md:1-219]()

---

