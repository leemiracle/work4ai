<!-- source: DeepWiki mcp.deepwiki.com · repo SRI-CSL/yices2 · page 7 API and Interfaces · fetched 2026-11-22 -->

# API and Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/sphinx/source/_static/default.css](doc/sphinx/source/_static/default.css)
- [doc/sphinx/source/_static/epub.css](doc/sphinx/source/_static/epub.css)
- [doc/sphinx/source/_static/ppbox2.svg](doc/sphinx/source/_static/ppbox2.svg)
- [doc/sphinx/source/_static/ppbox2.svgz](doc/sphinx/source/_static/ppbox2.svgz)
- [doc/sphinx/source/_static/test_pp.c](doc/sphinx/source/_static/test_pp.c)
- [doc/sphinx/source/api-types.rst](doc/sphinx/source/api-types.rst)
- [doc/sphinx/source/basic-usage.rst](doc/sphinx/source/basic-usage.rst)
- [doc/sphinx/source/conf.py](doc/sphinx/source/conf.py)
- [doc/sphinx/source/context-operations.rst](doc/sphinx/source/context-operations.rst)
- [doc/sphinx/source/error-reports.rst](doc/sphinx/source/error-reports.rst)
- [doc/sphinx/source/index.rst](doc/sphinx/source/index.rst)
- [doc/sphinx/source/install-binaries.rst](doc/sphinx/source/install-binaries.rst)
- [doc/sphinx/source/install-sources.rst](doc/sphinx/source/install-sources.rst)
- [doc/sphinx/source/macros](doc/sphinx/source/macros)
- [doc/sphinx/source/misc-operations.rst](doc/sphinx/source/misc-operations.rst)
- [doc/sphinx/source/model-operations.rst](doc/sphinx/source/model-operations.rst)
- [doc/sphinx/source/overview.rst](doc/sphinx/source/overview.rst)
- [doc/sphinx/source/parameters.rst](doc/sphinx/source/parameters.rst)
- [doc/sphinx/source/pretty-printing.rst](doc/sphinx/source/pretty-printing.rst)
- [doc/sphinx/source/references.rst](doc/sphinx/source/references.rst)
- [doc/sphinx/source/term-operations.rst](doc/sphinx/source/term-operations.rst)
- [doc/sphinx/source/type-operations.rst](doc/sphinx/source/type-operations.rst)
- [doc/sphinx/source/unused/logo3.svg](doc/sphinx/source/unused/logo3.svg)
- [doc/sphinx/source/vectors.rst](doc/sphinx/source/vectors.rst)
- [doc/sphinx/source/version-data.rst](doc/sphinx/source/version-data.rst)
- [tests/api/test_mcsat_set_var_order.c](tests/api/test_mcsat_set_var_order.c)
- [utils/truth_table_compiler.c](utils/truth_table_compiler.c)

</details>



This page provides an overview of the Yices SMT solver's application programming interfaces (APIs) and language interfaces. It explains how users and applications can interact with Yices, the organization of the API, and the available language interfaces. For detailed information about specific API functions and operations, see the corresponding sub-pages on [C API](#7.1), [SMT-LIB 2.0 Interface](#7.2), and [Yices Language Interface](#7.3).

## Core Interfaces Overview

Yices offers multiple ways to interact with its SMT solving capabilities:

1. **C API** - A comprehensive programmatic interface for integrating Yices into applications
2. **SMT-LIB 2.0 Interface** - Support for the standard SMT-LIB 2.0 language
3. **Yices Language Interface** - Yices' native input language
4. **SMT-LIB 1.2 Interface** - Support for the older SMT-LIB 1.2 standard (legacy)

These interfaces serve as entry points to the Yices core functionality, providing access to its term management, context operations, and solving capabilities.

### Interface Architecture

The following diagram illustrates how the different interfaces connect to the core Yices architecture:

```mermaid
flowchart TD
    subgraph "External Interfaces"
        CAPI["C API"]
        SMTLIB2["SMT-LIB 2.0 Interface"]
        SMTLIB1["SMT-LIB 1.2 Interface (Legacy)"]
        YICES["Yices Language Interface"]
    end

    subgraph "Core Components"
        CTX["Context Manager"]
        TERMS["Term Management"]
        TYPES["Type System"]
        SOLVER["Solver Core"]
    end

    CAPI --> CTX
    SMTLIB2 --> PARSER["Parser Subsystem"]
    SMTLIB1 --> PARSER
    YICES --> PARSER
    
    PARSER --> CTX
    
    CTX --> TERMS
    CTX --> TYPES
    CTX --> SOLVER
    
    SOLVER --> SAT["SAT Solver"]
    SOLVER --> THEORY["Theory Solvers"]
    
    SAT <--> THEORY
    
    THEORY --> MODEL["Model Construction"]
    SAT --> RESULT["Result: SAT/UNSAT"]
```

Sources: [doc/sphinx/source/context-operations.rst:10-29](). [doc/sphinx/source/overview.rst:1-20]()

## C API

The C API is the primary programmatic interface to Yices. It provides direct access to all Yices functionality through a set of C functions, types, and constants defined in the following header files:

- `yices.h` - Main API functions
- `yices_types.h` - Type definitions
- `yices_limits.h` - Constant definitions and limits

The C API allows applications to:
- Create and manipulate terms and types
- Configure and manage contexts
- Assert formulas and check satisfiability
- Extract models and query results
- Handle errors and diagnostic information

### API Data Flow

The following diagram shows the typical data flow when using the Yices C API:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "Yices API"
    participant CTX as "Context"
    participant TERMS as "Term Manager"
    participant SOLVER as "Solver"
    participant MODEL as "Model"
    
    App->>API: yices_init()
    App->>TERMS: Create types/terms
    Note over TERMS: Type/term construction<br>and manipulation
    
    App->>API: yices_new_context()
    App->>CTX: Assert formulas
    Note over CTX: Formula internalization
    
    App->>CTX: yices_check_context()
    CTX->>SOLVER: Solve
    SOLVER-->>CTX: SAT/UNSAT result
    CTX-->>App: Status code
    
    alt if SAT
        App->>MODEL: yices_get_model()
        MODEL-->>App: Model data
        App->>MODEL: Query values
    end
    
    App->>API: yices_exit()
```

Sources: [doc/sphinx/source/basic-usage.rst:20-36](), [doc/sphinx/source/context-operations.rst:35-91]()

### Key API Types and Functions

The C API is organized around several core types:

| Type | Description | Key Functions |
|------|-------------|---------------|
| `type_t` | Represents types | `yices_bool_type()`, `yices_int_type()`, `yices_real_type()`, `yices_bv_type()` |
| `term_t` | Represents terms | `yices_new_uninterpreted_term()`, `yices_and()`, `yices_or()`, `yices_not()` |
| `context_t` | Manages assertions and solver state | `yices_new_context()`, `yices_assert_formula()`, `yices_check_context()` |
| `model_t` | Represents solutions | `yices_get_model()`, `yices_get_bool_value()`, `yices_get_int32_value()` |
| `param_t` | Solver configuration | `yices_new_param_record()`, `yices_set_param()` |
| `error_code_t` | Error codes | `yices_error_code()`, `yices_print_error()` |

Sources: [doc/sphinx/source/api-types.rst:14-107](), [doc/sphinx/source/term-operations.rst:10-27]()

### Basic API Usage Pattern

A typical usage pattern for the Yices C API follows these steps:

1. Initialize the library with `yices_init()`
2. Create types and terms
3. Create a context with `yices_new_context()`
4. Assert formulas with `yices_assert_formula()`
5. Check satisfiability with `yices_check_context()`
6. If satisfiable, get a model with `yices_get_model()`
7. Query values from the model
8. Clean up with `yices_free_model()`, `yices_free_context()`, and `yices_exit()`

Sources: [doc/sphinx/source/basic-usage.rst:38-164]()

## SMT-LIB 2.0 Interface

The SMT-LIB 2.0 interface allows Yices to process input in the standard SMT-LIB v2 format, a common language used by various SMT solvers. This interface supports the command structure and syntax defined in the SMT-LIB 2.0 standard.

### SMT-LIB 2.0 Command Processing

```mermaid
flowchart LR
    subgraph "SMT-LIB 2.0 Interface"
        INPUT["SMT-LIB 2.0 Input"]
        LEXER["Lexer"]
        PARSER["Parser"]
        CMD["Command Processor"]
    end
    
    subgraph "Core Components"
        CTX["Context"]
        LOGIC["Logic Selection"]
        ASSERT["Assertion Stack"]
        SOLVER["Solver"]
    end
    
    INPUT --> LEXER
    LEXER --> PARSER
    PARSER --> CMD
    
    CMD -- "set-logic" --> LOGIC
    CMD -- "assert" --> ASSERT
    CMD -- "check-sat" --> SOLVER
    CMD -- "get-model" --> MODEL["Model Output"]
    CMD -- "push/pop" --> ASSERT
    
    LOGIC --> CTX
    ASSERT --> CTX
    CTX --> SOLVER
    SOLVER --> MODEL
```

Sources: [doc/sphinx/source/context-operations.rst:34-91](), [doc/sphinx/source/model-operations.rst:21-66]()

## Yices Language Interface

The Yices Language Interface processes input in Yices' native language format, which offers a more concise syntax compared to SMT-LIB. This interface supports all Yices features including those not available in the SMT-LIB standards.

### Yices Language Processing

```mermaid
flowchart LR
    subgraph "Yices Language Interface"
        INPUT["Yices Language Input"]
        LEXER["Lexer"]
        PARSER["Parser"]
        CMD["Command Processor"]
    end
    
    subgraph "Core Components"
        SYMTAB["Symbol Tables"]
        TYPES["Type Manager"]
        TERMS["Term Manager"]
        CTX["Context"]
        SOLVER["Solver"]
    end
    
    INPUT --> LEXER
    LEXER --> PARSER
    PARSER --> CMD
    
    CMD -- "type declarations" --> TYPES
    CMD -- "term declarations" --> TERMS
    CMD -- "assertions" --> CTX
    CMD -- "check" --> SOLVER
    
    PARSER <--> SYMTAB
    TYPES <--> SYMTAB
    TERMS <--> SYMTAB
    TYPES --> TERMS
    TERMS --> CTX
    CTX --> SOLVER
```

Sources: [doc/sphinx/source/misc-operations.rst:19-179](), [doc/sphinx/source/term-operations.rst:10-27]()

## Integration Patterns and Workflow

The following diagram illustrates the typical workflow when integrating Yices into applications:

```mermaid
stateDiagram-v2
    [*] --> Initialize: yices_init()
    
    state "Choose Interface" as Interface {
        C_API: Use C API directly
        SMTLIB: Use SMT-LIB 2.0
        YICES_LANG: Use Yices Language
    }
    
    Initialize --> Interface
    
    Interface --> BuildProblem
    
    state "Build Problem" as BuildProblem {
        Types: Create/Declare Types
        Terms: Build Terms/Formulas
        Assert: Assert Formulas
    }
    
    BuildProblem --> Solve: check_context()
    
    state "Solve Problem" as Solve {
        Check: Check Satisfiability
        GetModel: Get Model if SAT
        Query: Query Values
    }
    
    Solve --> ManageState
    
    state "Manage State" as ManageState {
        Push: Push State
        Modify: Modify Assertions
        Pop: Pop State
        Incremental: Incremental Solving
    }
    
    ManageState --> Solve
    
    Solve --> Cleanup: Free resources
    Cleanup --> [*]: yices_exit()
```

Sources: [doc/sphinx/source/basic-usage.rst:127-228](), [doc/sphinx/source/context-operations.rst:521-809]()

## API and Interface Components

This section details the key components across all interfaces:

### Common Interface Components

| Component | Description | C API | SMT-LIB 2.0 | Yices Language |
|-----------|-------------|-------|-------------|----------------|
| Type Construction | Creating and manipulating types | Direct function calls | `declare-sort`, `define-sort` | `define-type` |
| Term Construction | Building terms and formulas | Direct function calls | `declare-fun`, `assert` | `define`, `assert` |
| Context Management | Assertion management | `yices_assert_formula()` | `assert`, `push`, `pop` | `assert`, `push`, `pop` |
| Satisfiability Checking | Checking satisfiability | `yices_check_context()` | `check-sat` | `check` |
| Model Handling | Getting and querying models | `yices_get_model()`, value query functions | `get-model`, `get-value` | `show-model` |
| Error Handling | Handling errors and diagnostics | Error codes, error reporting functions | Standard output messages | Standard output messages |

Sources: [doc/sphinx/source/context-operations.rst:34-91](), [doc/sphinx/source/api-types.rst:379-406]()

### API and Component Relationships

The following diagram shows the relationships between the main API components and how they interact:

```mermaid
classDiagram
    class ContextConfig {
        +solver_type (dpllt/mcsat)
        +arith_solver
        +bv_solver
        +array_solver
        +uf_solver
        +arith_fragment
        +mode
    }
    
    class Parameters {
        +restart_parameters
        +variable_order
        +clause_deletion
        +simplification_options
    }
    
    class Type {
        +bool/int/real
        +bitvector
        +scalar
        +uninterpreted
        +tuple/function
    }
    
    class Term {
        +variables
        +constants
        +operations
        +formulas
    }
    
    class Context {
        +assertions
        +push/pop
        +check
        +status
    }
    
    class Model {
        +values
        +functions
        +query methods
    }
    
    ContextConfig --> Context : configures
    Parameters --> Context : tunes solver
    Type --> Term : defines term types
    Term --> Context : assert formulas
    Context --> Model : produces if SAT
    Model --> Term : provides values for
```

Sources: [doc/sphinx/source/context-operations.rst:235-437](), [doc/sphinx/source/api-types.rst:379-486]()

## Error Handling

All interfaces provide mechanisms for error handling:

- **C API**: Returns error codes and provides functions to access error information
  - `yices_error_code()` - Get the error code
  - `yices_print_error()` - Print error message
  - `yices_error_string()` - Get error message as string

- **SMT-LIB 2.0 and Yices Language Interfaces**: Report errors through standard output

The C API defines a comprehensive set of error codes, categorized by the type of error:

1. Type and term construction errors
2. Context operation errors
3. Model construction and query errors
4. I/O and parsing errors

Sources: [doc/sphinx/source/error-reports.rst:7-61](), [doc/sphinx/source/api-types.rst:667-1035]()

## Interface Comparison

This table compares the key features and characteristics of the different interfaces:

| Feature | C API | SMT-LIB 2.0 | Yices Language |
|---------|-------|-------------|----------------|
| Integration Method | Programmatic | File/string input | File/string input |
| Language Support | C (with bindings possible) | Text-based | Text-based |
| Expressiveness | Full access | Standard compliant | Full access |
| Incremental Solving | Yes | Yes | Yes |
| Push/Pop Support | Yes | Yes | Yes |
| Model Generation | Yes | Yes | Yes |
| Error Handling | Detailed error codes | Text messages | Text messages |
| Typical Use Cases | Integration in applications | Tool interoperability | Interactive use |

Sources: [doc/sphinx/source/overview.rst:14-43](), [doc/sphinx/source/basic-usage.rst:20-36]()

## Thread Safety and Performance Considerations

When integrating Yices through its API, consider these important aspects:

1. **Thread Safety**: By default, the Yices library is not thread-safe. If you need to use Yices in a multi-threaded application, you must:
   - Build Yices with thread-safety enabled
   - Never share contexts or models between threads
   - Use separate instances of Yices in each thread

2. **Memory Management**: Proper cleanup is essential to avoid memory leaks
   - Call `yices_free_model()` for models
   - Call `yices_free_context()` for contexts
   - Call `yices_exit()` at program termination

3. **Performance Tuning**:
   - Choose the appropriate context configuration for your problem domain
   - Use the solver parameters to tune the solving process
   - Consider the incremental solving capabilities for related problems

Sources: [doc/sphinx/source/context-operations.rst:235-321](), [doc/sphinx/source/parameters.rst:15-97]()

## Summary

Yices provides multiple interfaces to access its SMT solving capabilities, ranging from a comprehensive C API for tight integration to language interfaces for SMT-LIB 2.0 and Yices' native language. These interfaces offer different trade-offs in terms of integration effort, flexibility, and standard compliance, allowing users to choose the most appropriate approach for their use case.

Most applications will use either the C API for deep integration or the SMT-LIB 2.0 interface for standardized interoperability with other tools. The Yices Language interface provides a more concise alternative with access to all Yices features.

Sources: [doc/sphinx/source/overview.rst:44-96](), [doc/sphinx/source/basic-usage.rst:229-270]()

---

