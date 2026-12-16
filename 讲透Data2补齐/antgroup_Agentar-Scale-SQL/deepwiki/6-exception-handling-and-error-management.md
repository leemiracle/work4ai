<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/Agentar-Scale-SQL · page 6 Exception Handling and Error Management · fetched 2026-11-24 -->

# Exception Handling and Error Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ScaleSQL/exceptions/__init__.py](ScaleSQL/exceptions/__init__.py)
- [ScaleSQL/exceptions/base.py](ScaleSQL/exceptions/base.py)

</details>



## Purpose and Scope

This document describes the exception handling and error management system in Agentar-Scale-SQL. The exception framework provides a structured approach to error propagation, categorization, and handling across all system components. The system defines a hierarchical exception structure with standardized error codes, retry policies, and attention flags.

For information about specific component integrations with the exception system, see [LLM Integration](#5.1), [Query Execution System](#5.2), and [Vector Store System](#5.3).

---

## Exception System Architecture

The exception system is implemented in the `ScaleSQL/exceptions/` package and provides a centralized framework for error handling across all modules. The architecture follows a three-tier structure: a base abstract exception class, domain-specific exception types, and a comprehensive error code enumeration.

```mermaid
graph TB
    subgraph "Base Layer"
        ChatBIBaseException["ChatBIBaseException<br/>(Abstract Base)"]
        ErrorCodeEnum["ErrorCodeEnum<br/>(Error Code Registry)"]
    end
    
    subgraph "Domain-Specific Exceptions"
        ExecutionServiceException["ExecutionServiceException<br/>error_code: EXECUTION_SERVICE_ERROR"]
        ExecutionTimeoutException["ExecutionTimeoutException<br/>error_code: EXECUTION_SERVICE_TIMEOUT"]
        RetrieveServiceException["RetrieveServiceException<br/>error_code: RETRIEVE_SERVICE_ERROR"]
        RetrieveTimeoutException["RetrieveTimeoutException<br/>error_code: RETRIEVE_SERVICE_TIMEOUT"]
    end
    
    subgraph "System Components"
        SQLAlchemy["SQLAlchemy Executor<br/>executions/sqlalchemy.py"]
        ChromaRetriever["ChromaDB Retriever<br/>retrievers/chroma.py"]
        LLMService["LLM Service<br/>llms/llm.py"]
    end
    
    ChatBIBaseException --> ExecutionServiceException
    ChatBIBaseException --> ExecutionTimeoutException
    ChatBIBaseException --> RetrieveServiceException
    ChatBIBaseException --> RetrieveTimeoutException
    
    ErrorCodeEnum -.defines.-> ExecutionServiceException
    ErrorCodeEnum -.defines.-> ExecutionTimeoutException
    ErrorCodeEnum -.defines.-> RetrieveServiceException
    ErrorCodeEnum -.defines.-> RetrieveTimeoutException
    
    SQLAlchemy -.raises.-> ExecutionServiceException
    SQLAlchemy -.raises.-> ExecutionTimeoutException
    ChromaRetriever -.raises.-> RetrieveServiceException
    ChromaRetriever -.raises.-> RetrieveTimeoutException
    LLMService -.may raise.-> ChatBIBaseException
```

**Exception System Architecture and Component Integration**

The base exception class `ChatBIBaseException` defines three core properties that all exceptions must implement: `need_attention` (for alerting), `error_code` (for categorization), and `retryable` (for automatic retry logic).

Sources: [ScaleSQL/exceptions/base.py:1-46](), [ScaleSQL/exceptions/__init__.py:1-12]()

---

## Base Exception Class

The `ChatBIBaseException` class serves as the abstract base for all system exceptions. It extends Python's built-in `Exception` and implements the Abstract Base Class (ABC) pattern to enforce consistent exception interfaces across the system.

### Class Definition

```mermaid
classDiagram
    class Exception {
        <<Python Built-in>>
    }
    
    class ABC {
        <<Python ABC>>
    }
    
    class ChatBIBaseException {
        <<Abstract>>
        +need_attention: bool
        +error_code: ErrorCodeEnum*
        +retryable: bool*
    }
    
    class ExecutionServiceException {
        +error_code: ErrorCodeEnum
        +retryable: bool
    }
    
    class ExecutionTimeoutException {
        +error_code: ErrorCodeEnum
        +retryable: bool
    }
    
    class RetrieveServiceException {
        +error_code: ErrorCodeEnum
        +retryable: bool
    }
    
    class RetrieveTimeoutException {
        +error_code: ErrorCodeEnum
        +retryable: bool
    }
    
    Exception <|-- ChatBIBaseException
    ABC <|-- ChatBIBaseException
    ChatBIBaseException <|-- ExecutionServiceException
    ChatBIBaseException <|-- ExecutionTimeoutException
    ChatBIBaseException <|-- RetrieveServiceException
    ChatBIBaseException <|-- RetrieveTimeoutException
```

**Exception Class Hierarchy**

### Core Properties

| Property | Type | Default | Purpose |
|----------|------|---------|---------|
| `need_attention` | `bool` | `False` | Indicates whether the exception requires immediate developer attention or alerting |
| `error_code` | `ErrorCodeEnum` | Abstract | Maps the exception to a specific error code for categorization and logging |
| `retryable` | `bool` | Abstract | Determines whether the operation can be automatically retried |

The `error_code` and `retryable` properties are abstract and must be implemented by all concrete exception classes. This ensures consistent error categorization and retry behavior across the system.

Sources: [ScaleSQL/exceptions/base.py:32-46]()

---

## Error Code Enumeration

The `ErrorCodeEnum` class defines a comprehensive registry of error codes organized by functional domain. Error codes are integer values grouped into ranges to indicate the error category.

### Error Code Ranges

```mermaid
graph LR
    subgraph "2000-2999: System Configuration"
        ILLEGAL_PARAM["2001<br/>ILLEGAL_PARAM"]
        AGENT_CONFIG_ERROR["2002<br/>AGENT_CONFIG_ERROR"]
        MODEL_CONFIG_ERROR["2003<br/>MODEL_CONFIG_ERROR"]
        AGENT_BUILD_ERROR["2004<br/>AGENT_BUILD_ERROR"]
        AUTH_ERROR["2005<br/>AUTH_ERROR"]
    end
    
    subgraph "4000-4999: Service Operations"
        LLM_SERVICE_ERROR["4001<br/>LLM_SERVICE_ERROR"]
        LLM_GENERATION_PARSE_ERROR["4002<br/>LLM_GENERATION_PARSE_ERROR"]
        LLM_LENGTH_ERROR["4003<br/>LLM_LENGTH_ERROR"]
        RETRIEVE_SERVICE_ERROR["4004<br/>RETRIEVE_SERVICE_ERROR"]
        RETRIEVE_SERVICE_TIMEOUT["4005<br/>RETRIEVE_SERVICE_TIMEOUT"]
        EXECUTION_SERVICE_ERROR["4006<br/>EXECUTION_SERVICE_ERROR"]
        EXECUTION_SERVICE_TIMEOUT["4007<br/>EXECUTION_SERVICE_TIMEOUT"]
        WHITE_BOX_SERVICE_ERROR["4008<br/>WHITE_BOX_SERVICE_ERROR"]
        WHITE_BOX_SERVICE_TIMEOUT["4009<br/>WHITE_BOX_SERVICE_TIMEOUT"]
    end
    
    subgraph "9000-9999: Critical Errors"
        SERVER_INIT_ERROR["9996<br/>SERVER_INIT_ERROR"]
        INTERNAL_ERROR["9997<br/>INTERNAL_ERROR"]
        RUNTIME_ERROR["9998<br/>RUNTIME_ERROR"]
        UNKNOWN_ERROR["9999<br/>UNKNOWN_ERROR"]
    end
```

**Error Code Organization by Domain**

### Complete Error Code Reference

| Error Code | Enum Name | Range | Category | Description |
|------------|-----------|-------|----------|-------------|
| 2001 | `ILLEGAL_PARAM` | System | Configuration | Invalid parameter provided to function or API |
| 2002 | `AGENT_CONFIG_ERROR` | System | Configuration | Agent configuration is invalid or missing |
| 2003 | `MODEL_CONFIG_ERROR` | System | Configuration | Model configuration is invalid or missing |
| 2004 | `AGENT_BUILD_ERROR` | System | Configuration | Error during agent initialization or building |
| 2005 | `AUTH_ERROR` | System | Configuration | Authentication or authorization failure |
| 4001 | `LLM_SERVICE_ERROR` | Service | LLM Operations | General LLM service error or API failure |
| 4002 | `LLM_GENERATION_PARSE_ERROR` | Service | LLM Operations | Unable to parse LLM generation output |
| 4003 | `LLM_LENGTH_ERROR` | Service | LLM Operations | Input or output exceeds length limits |
| 4004 | `RETRIEVE_SERVICE_ERROR` | Service | Retrieval Operations | Vector store or retrieval service error |
| 4005 | `RETRIEVE_SERVICE_TIMEOUT` | Service | Retrieval Operations | Retrieval operation exceeded timeout |
| 4006 | `EXECUTION_SERVICE_ERROR` | Service | Execution Operations | Database execution error or query failure |
| 4007 | `EXECUTION_SERVICE_TIMEOUT` | Service | Execution Operations | Database query exceeded timeout |
| 4008 | `WHITE_BOX_SERVICE_ERROR` | Service | White Box Operations | White box service operation failed |
| 4009 | `WHITE_BOX_SERVICE_TIMEOUT` | Service | White Box Operations | White box operation exceeded timeout |
| 9996 | `SERVER_INIT_ERROR` | Critical | System Initialization | Server failed to initialize |
| 9997 | `INTERNAL_ERROR` | Critical | Internal | Unexpected internal system error |
| 9998 | `RUNTIME_ERROR` | Critical | Runtime | Runtime execution error |
| 9999 | `UNKNOWN_ERROR` | Critical | Unknown | Error of unknown or unclassified type |

Sources: [ScaleSQL/exceptions/base.py:5-30]()

---

## Domain-Specific Exception Types

The system implements four concrete exception types exported through the package interface. Each exception corresponds to a specific functional domain within the system architecture.

### Execution Exceptions

Execution exceptions are raised by the database query execution layer when SQL operations fail or exceed time limits.

#### ExecutionServiceException

- **Error Code**: `EXECUTION_SERVICE_ERROR` (4006)
- **Raised By**: `ScaleSQL.executions.sqlalchemy` module
- **Typical Causes**: 
  - SQL syntax errors
  - Database connection failures
  - Invalid database paths
  - Constraint violations
- **Usage Context**: See [Query Execution System](#5.2) for integration details

#### ExecutionTimeoutException

- **Error Code**: `EXECUTION_SERVICE_TIMEOUT` (4007)
- **Raised By**: `ScaleSQL.executions.sqlalchemy` module
- **Typical Causes**:
  - Long-running queries exceeding timeout threshold
  - Database lock contention
  - Resource exhaustion
- **Retry Recommendation**: May be retryable depending on timeout cause

### Retrieval Exceptions

Retrieval exceptions are raised by the vector store and retrieval systems when semantic search or data access operations fail.

#### RetrieveServiceException

- **Error Code**: `RETRIEVE_SERVICE_ERROR` (4004)
- **Raised By**: `ScaleSQL.retrievers.chroma` module
- **Typical Causes**:
  - ChromaDB connection failures
  - Invalid collection names
  - Corrupted vector database
  - Embedding model errors
- **Usage Context**: See [Vector Store System](#5.3) for integration details

#### RetrieveTimeoutException

- **Error Code**: `RETRIEVE_SERVICE_TIMEOUT` (4005)
- **Raised By**: `ScaleSQL.retrievers.chroma` module
- **Typical Causes**:
  - Large-scale similarity search timeouts
  - Network latency to vector store
  - Resource contention during retrieval
- **Retry Recommendation**: Generally retryable with exponential backoff

Sources: [ScaleSQL/exceptions/__init__.py:1-12](), [ScaleSQL/exceptions/execution.py](), [ScaleSQL/exceptions/retrieve.py]()

---

## Exception Usage Patterns

The exception system integrates with core system components through consistent patterns for error detection, propagation, and handling.

```mermaid
sequenceDiagram
    participant Workflow as "Workflow Script<br/>workflows/*.py"
    participant Module as "Business Module<br/>modules/*.py"
    participant Executor as "SQLAlchemy Executor<br/>executions/sqlalchemy.py"
    participant Retriever as "Chroma Retriever<br/>retrievers/chroma.py"
    participant LLM as "LLM Service<br/>llms/llm.py"
    
    Workflow->>Module: execute_operation()
    
    alt Database Execution Path
        Module->>Executor: execute_query(sql)
        Executor->>Executor: validate_query()
        alt Query Invalid
            Executor-->>Module: raise ExecutionServiceException<br/>error_code=4006
        end
        Executor->>Executor: run_with_timeout()
        alt Timeout Exceeded
            Executor-->>Module: raise ExecutionTimeoutException<br/>error_code=4007
        end
        Executor-->>Module: return QueryResult
    end
    
    alt Retrieval Path
        Module->>Retriever: retrieve_similar(query)
        Retriever->>Retriever: validate_collection()
        alt Collection Error
            Retriever-->>Module: raise RetrieveServiceException<br/>error_code=4004
        end
        Retriever->>Retriever: query_with_timeout()
        alt Timeout Exceeded
            Retriever-->>Module: raise RetrieveTimeoutException<br/>error_code=4005
        end
        Retriever-->>Module: return RetrievalResults
    end
    
    alt LLM Path
        Module->>LLM: generate_response(prompt)
        LLM->>LLM: validate_config()
        alt Config Error
            LLM-->>Module: raise ChatBIBaseException<br/>error_code=4001
        end
        LLM-->>Module: return LLMResponse
    end
    
    Module-->>Workflow: return Result or Exception
    
    Workflow->>Workflow: handle_exception()
    alt Retryable Exception
        Workflow->>Workflow: retry_with_backoff()
    end
    alt Non-retryable Exception
        Workflow->>Workflow: log_and_exit()
    end
```

**Exception Propagation and Handling Flow**

### Error Handling Strategy

The system employs a three-tier error handling strategy:

1. **Detection and Raising**: Component-level code detects errors and raises domain-specific exceptions with appropriate error codes
2. **Propagation**: Exceptions propagate up the call stack without transformation, preserving error context
3. **Handling**: Top-level workflow scripts handle exceptions based on `retryable` property and error severity

### Retry Logic

Exceptions with `retryable=True` should be handled with exponential backoff retry logic:

| Exception Type | Retryable | Max Retries | Backoff Strategy |
|----------------|-----------|-------------|------------------|
| `ExecutionServiceException` | Context-dependent | 3 | Exponential (1s, 2s, 4s) |
| `ExecutionTimeoutException` | Yes | 2 | Exponential (2s, 4s) |
| `RetrieveServiceException` | Context-dependent | 3 | Exponential (1s, 2s, 4s) |
| `RetrieveTimeoutException` | Yes | 3 | Exponential (1s, 2s, 4s) |

### Attention Flagging

The `need_attention` property indicates errors requiring immediate developer attention. When `need_attention=True`, the system should:

- Log the exception with ERROR or CRITICAL level
- Send alerts to monitoring systems
- Capture full stack traces and context
- Potentially halt pipeline execution for investigation

Sources: [ScaleSQL/exceptions/base.py:32-46]()

---

## Integration with System Components

The exception system integrates with multiple layers of the system architecture, providing consistent error semantics across preprocessing workflows, retrieval operations, and execution layers.

```mermaid
graph TB
    subgraph "Preprocessing Workflows"
        SchemaGen["schema_generation.py<br/>workflows/"]
        TrainSkel["train_skeleton_process.py<br/>workflows/"]
        CellProc["database_cell_process.py<br/>workflows/"]
    end
    
    subgraph "Core Modules"
        LightSchema["light_schema.py<br/>modules/"]
        MetaGen["metadata_generation.py<br/>modules/"]
        Retrieve["retrieve.py<br/>modules/"]
    end
    
    subgraph "Infrastructure Layer"
        LLMService["llm.py<br/>llms/"]
        SQLAlchemy["sqlalchemy.py<br/>executions/"]
        ChromaDB["chroma.py<br/>retrievers/"]
    end
    
    subgraph "Exception System"
        ErrorCodeEnum["ErrorCodeEnum<br/>exceptions/base.py"]
        ExecutionExc["Execution Exceptions<br/>exceptions/execution.py"]
        RetrieveExc["Retrieve Exceptions<br/>exceptions/retrieve.py"]
    end
    
    SchemaGen -.uses.-> LightSchema
    TrainSkel -.uses.-> Retrieve
    CellProc -.uses.-> ChromaDB
    
    LightSchema -.calls.-> LLMService
    MetaGen -.calls.-> LLMService
    Retrieve -.calls.-> ChromaDB
    
    LLMService -.may raise.-> ErrorCodeEnum
    SQLAlchemy -.raises.-> ExecutionExc
    ChromaDB -.raises.-> RetrieveExc
    
    ExecutionExc -.uses.-> ErrorCodeEnum
    RetrieveExc -.uses.-> ErrorCodeEnum
    
    SchemaGen -.handles.-> ExecutionExc
    TrainSkel -.handles.-> RetrieveExc
    CellProc -.handles.-> RetrieveExc
```

**Exception Integration Across System Layers**

### Workflow-Level Exception Handling

Preprocessing workflows (`schema_generation.py`, `train_skeleton_process.py`, `database_cell_process.py`) implement top-level exception handlers that:

- Catch domain-specific exceptions from infrastructure layers
- Log exceptions using the centralized logging system (see [Logging System](#7.1))
- Determine retry eligibility based on `retryable` property
- Exit with appropriate status codes for CI/CD integration

### Module-Level Exception Propagation

Core modules in `ScaleSQL/modules/` propagate exceptions without transformation, allowing workflows to implement consistent handling policies. Modules do not catch infrastructure exceptions except for:

- Resource cleanup operations
- Graceful degradation scenarios
- Telemetry and metrics collection

### Infrastructure-Level Exception Raising

Infrastructure components (`llms/`, `executions/`, `retrievers/`) are responsible for:

- Detecting error conditions
- Creating appropriate exception instances with correct error codes
- Enriching exceptions with context (query text, parameters, timestamps)
- Raising exceptions to calling code

Sources: [ScaleSQL/exceptions/__init__.py:1-12](), [ScaleSQL/exceptions/base.py:1-46]()

---

## Error Code Categorization

Error codes are organized into functional ranges that enable systematic error classification and monitoring.

### System Configuration Errors (2000-2999)

Configuration errors occur during system initialization and setup. These are typically non-retryable and require configuration file corrections or environment adjustments.

| Code | Name | Common Resolution |
|------|------|-------------------|
| 2001 | `ILLEGAL_PARAM` | Validate input parameters and function arguments |
| 2002 | `AGENT_CONFIG_ERROR` | Check `pipeline_config.yaml` structure and paths |
| 2003 | `MODEL_CONFIG_ERROR` | Verify model names, API keys in `.env` file |
| 2004 | `AGENT_BUILD_ERROR` | Review agent initialization sequence and dependencies |
| 2005 | `AUTH_ERROR` | Validate API credentials and access permissions |

### Service Operation Errors (4000-4999)

Service errors occur during runtime operations involving external systems (LLMs, databases, vector stores). These may be retryable depending on the specific error context.

#### LLM Service Errors (4001-4003)

| Code | Name | Retry Strategy |
|------|------|----------------|
| 4001 | `LLM_SERVICE_ERROR` | Retry with exponential backoff, check API status |
| 4002 | `LLM_GENERATION_PARSE_ERROR` | May retry with modified prompt, check output format |
| 4003 | `LLM_LENGTH_ERROR` | Non-retryable, reduce input/output length |

#### Retrieval Service Errors (4004-4005)

| Code | Name | Retry Strategy |
|------|------|----------------|
| 4004 | `RETRIEVE_SERVICE_ERROR` | Check ChromaDB connection, validate collection names |
| 4005 | `RETRIEVE_SERVICE_TIMEOUT` | Retry with increased timeout, reduce query complexity |

#### Execution Service Errors (4006-4007)

| Code | Name | Retry Strategy |
|------|------|----------------|
| 4006 | `EXECUTION_SERVICE_ERROR` | Validate SQL syntax, check database path |
| 4007 | `EXECUTION_SERVICE_TIMEOUT` | Retry with optimized query, increase timeout threshold |

#### White Box Service Errors (4008-4009)

| Code | Name | Usage Context |
|------|------|---------------|
| 4008 | `WHITE_BOX_SERVICE_ERROR` | Reserved for future white-box analysis features |
| 4009 | `WHITE_BOX_SERVICE_TIMEOUT` | Reserved for future white-box analysis features |

### Critical System Errors (9000-9999)

Critical errors indicate severe system failures requiring immediate attention. These are never retryable automatically.

| Code | Name | Action Required |
|------|------|-----------------|
| 9996 | `SERVER_INIT_ERROR` | Review initialization logs, check dependencies |
| 9997 | `INTERNAL_ERROR` | Capture full context, report to development team |
| 9998 | `RUNTIME_ERROR` | Analyze stack trace, check system resources |
| 9999 | `UNKNOWN_ERROR` | Log all available context, investigate root cause |

Sources: [ScaleSQL/exceptions/base.py:5-30]()

---

## Best Practices and Guidelines

### Exception Creation

When creating new exception types, follow these guidelines:

1. **Inherit from ChatBIBaseException**: All exceptions must extend the base class
2. **Implement Required Properties**: Override `error_code` and `retryable` abstract properties
3. **Add to __init__.py**: Export new exception types through package interface
4. **Register Error Code**: Add corresponding entry to `ErrorCodeEnum`
5. **Document Behavior**: Specify when the exception is raised and typical causes

### Exception Handling

When handling exceptions in workflow code:

1. **Check Retryable Flag**: Use the `retryable` property to determine retry eligibility
2. **Respect Attention Flag**: Log with appropriate severity when `need_attention=True`
3. **Preserve Context**: Maintain error context through exception chains
4. **Use Specific Handlers**: Catch specific exception types rather than base Exception
5. **Log Error Codes**: Include error code in log messages for monitoring and analysis

### Error Code Selection

When selecting error codes for new exceptions:

1. **Follow Range Convention**: Use appropriate range for error category
2. **Avoid Code Reuse**: Each error condition should have a unique code
3. **Document Semantics**: Clearly document what each error code represents
4. **Consider Monitoring**: Choose codes that enable effective alerting and dashboards

Sources: [ScaleSQL/exceptions/base.py:1-46](), [ScaleSQL/exceptions/__init__.py:1-12]()

---

## Future Extensions

The exception system is designed for extensibility as new runtime components are added. Planned extensions include:

### Task Understanding Exceptions

For the upcoming Task Understanding Module (see [Task Understanding Module](#9.1)):

- `TASK_UNDERSTANDING_ERROR` (4010): General task parsing failures
- `TASK_UNDERSTANDING_TIMEOUT` (4011): Task analysis timeout
- `SCHEMA_RETRIEVAL_ERROR` (4012): Unable to retrieve schema artifacts

### SQL Generation Exceptions

For the SQL Candidate Generation system (see [SQL Candidate Generation](#9.2)):

- `SQL_GENERATION_ERROR` (4013): SQL generation failures
- `SQL_GENERATION_TIMEOUT` (4014): Generation timeout
- `CANDIDATE_VALIDATION_ERROR` (4015): Invalid SQL candidate

### SQL Selection Exceptions

For the SQL Selection Module (see [SQL Selection Module](#9.3)):

- `SQL_SELECTION_ERROR` (4016): Selection model failures
- `SQL_SELECTION_TIMEOUT` (4017): Selection timeout
- `RANKING_ERROR` (4018): Candidate ranking failures

These future error codes will maintain the established patterns and integrate seamlessly with the existing exception hierarchy.

Sources: [ScaleSQL/exceptions/base.py:22-24]()

---

