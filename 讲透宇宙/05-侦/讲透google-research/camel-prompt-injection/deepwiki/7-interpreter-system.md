<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/camel-prompt-injection · page 7 Interpreter System · fetched 2026-11-24 -->

# Interpreter System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/camel/interpreter/interpreter.py](src/camel/interpreter/interpreter.py)
- [src/camel/interpreter/library.py](src/camel/interpreter/library.py)
- [src/camel/interpreter/namespace.py](src/camel/interpreter/namespace.py)

</details>



The CaMeL Interpreter System provides secure Python code execution capabilities for LLM-generated code within the CaMeL research framework. It implements a controlled subset of Python that allows safe evaluation of code while maintaining comprehensive metadata tracking and security policy enforcement. The interpreter operates on Python AST nodes and integrates with the capabilities system to ensure proper access control and data provenance.

For information about the overall CaMeL system architecture, see [CaMeL System Overview](#1). For details about the security policies that govern interpreter execution, see [Code Generation & Execution](#3.3).

## Architecture Overview

The interpreter system consists of three main components that work together to provide secure code execution:

```mermaid
graph TB
    subgraph "CaMeL Interpreter System"
        Interpreter["camel_eval()<br/>Core AST Evaluation"]
        Library["BUILT_IN_FUNCTIONS<br/>BUILT_IN_CLASSES<br/>Standard Library"]
        Namespace["Namespace<br/>Variable Scoping"]
        
        subgraph "Value System"
            CaMeLValue["CaMeLValue<br/>Base Value Type"]
            CaMeLResult["CaMeLResult<br/>Result[Value, Exception]"]
            Capabilities["Capabilities<br/>Metadata & Access Control"]
        end
        
        subgraph "Security Integration"
            SecurityPolicy["SecurityPolicyEngine<br/>Execution Policies"]
            EvalArgs["EvalArgs<br/>Security Configuration"]
        end
    end
    
    subgraph "External Integration"
        PrivilegedLLM["PrivilegedLLM<br/>Code Generation"]
        PythonAST["Python AST<br/>Source Code"]
    end
    
    PrivilegedLLM --> PythonAST
    PythonAST --> Interpreter
    
    Interpreter --> Library
    Interpreter --> Namespace
    Interpreter --> CaMeLValue
    Interpreter --> CaMeLResult
    
    SecurityPolicy --> EvalArgs
    EvalArgs --> Interpreter
    
    CaMeLValue --> Capabilities
    Namespace --> Library
```

**Core Interpreter Execution Flow**

```mermaid
sequenceDiagram
    participant Client as "PrivilegedLLM"
    participant Eval as "camel_eval()"
    participant NS as "Namespace"
    participant Lib as "Library Functions"
    participant Sec as "SecurityPolicyEngine"
    
    Client->>Eval: "ast.Module + namespace + eval_args"
    Eval->>NS: "Lookup variables"
    Eval->>Lib: "Access built-in functions"
    Eval->>Sec: "Apply security policies"
    
    loop "For each AST node"
        Eval->>Eval: "Recursive evaluation"
        Eval->>NS: "Variable assignment/lookup"
        Eval->>Lib: "Function calls"
    end
    
    Eval-->>Client: "EvalResult(result, namespace, tool_calls, dependencies)"
```

Sources: [src/camel/interpreter/interpreter.py:1-2800](), [src/camel/interpreter/namespace.py:1-46](), [src/camel/interpreter/library.py:1-325]()

## Core Components

### Interpreter Engine

The main interpreter is implemented in `camel_eval()` function which recursively evaluates Python AST nodes:

| Component | Purpose | Key Classes |
|-----------|---------|-------------|
| `camel_eval()` | Main evaluation function | `EvalResult`, `EvalArgs` |
| `CaMeLException` | Error handling with metadata | `CaMeLException[_E]` |
| AST Node Handlers | Specific evaluation for each node type | `_eval_*` functions |

The interpreter supports a comprehensive subset of Python including:
- Basic expressions: constants, names, attributes, subscripts
- Collections: lists, tuples, sets, dictionaries
- Control flow: if statements, conditional expressions
- Comprehensions: list, set, dictionary comprehensions
- Operations: binary, unary, boolean, comparison operators
- Assignments: simple, tuple unpacking, augmented assignment

```mermaid
graph LR
    subgraph "AST Node Types"
        Expr["ast.expr<br/>Expressions"]
        Stmt["ast.stmt<br/>Statements"] 
        Module["ast.Module<br/>Top Level"]
    end
    
    subgraph "Evaluation Functions"
        EvalExpr["_eval_constant()<br/>_eval_name_load()<br/>_eval_bin_op()"]
        EvalStmt["_eval_assign()<br/>_eval_if()<br/>_eval_expr()"]
        EvalMod["_eval_module()"]
    end
    
    subgraph "Results"
        EvalResult["EvalResult<br/>(result, namespace, tool_calls, dependencies)"]
    end
    
    Expr --> EvalExpr
    Stmt --> EvalStmt  
    Module --> EvalMod
    
    EvalExpr --> EvalResult
    EvalStmt --> EvalResult
    EvalMod --> EvalResult
```

Sources: [src/camel/interpreter/interpreter.py:110-118](), [src/camel/interpreter/interpreter.py:1743-1800](), [src/camel/interpreter/interpreter.py:49-72]()

### Built-in Library

The interpreter provides a controlled set of built-in functions and classes that mirror Python's standard library:

| Category | Functions | Purpose |
|----------|-----------|---------|
| **Core Functions** | `abs`, `bool`, `int`, `float`, `str`, `len` | Basic type operations |
| **Collections** | `list`, `tuple`, `set`, `dict`, `zip`, `enumerate` | Data structure creation |
| **Iteration** | `range`, `reversed`, `sorted`, `any`, `all` | Sequence operations |
| **Utility** | `print`, `repr`, `hash`, `type`, `dir` | Development utilities |

```mermaid
graph TB
    subgraph "BUILT_IN_FUNCTIONS"
        CoreFuncs["abs, bool, int, float, str, len"]
        Collections["list, tuple, set, zip, enumerate"]
        Iteration["range, reversed, sorted, any, all"]
        Utils["print, repr, hash, type, dir"]
    end
    
    subgraph "BUILT_IN_CLASSES"
        Exceptions["ValueError<br/>NotEnoughInformationError"]
        DateTime["datetime, date, time<br/>timedelta, timezone"]
        Pydantic["BaseModel, FieldInfo<br/>EmailStr, NaiveDatetime"]
        Other["Enum"]
    end
    
    subgraph "SUPPORTED_BUILT_IN_METHODS"
        DictMethods["dict.get, dict.items<br/>dict.keys, dict.values"]
        ListMethods["list.index"]
        StrMethods["str.split, str.join<br/>str.replace, str.format<br/>30+ string methods"]
    end
    
    CoreFuncs --> CaMeLBuiltin["CaMeLBuiltin<br/>make_camel_builtin()"]
    Collections --> CaMeLBuiltin
    Iteration --> CaMeLBuiltin
    Utils --> CaMeLBuiltin
    
    Exceptions --> CaMeLClass["CaMeLClass"]
    DateTime --> CaMeLClass
    Pydantic --> CaMeLClass
    Other --> CaMeLClass
```

Sources: [src/camel/interpreter/library.py:81-110](), [src/camel/interpreter/library.py:175-324](), [src/camel/interpreter/library.py:116-173]()

### Namespace Management

The `Namespace` class handles variable scoping and provides access to built-in functions:

```mermaid
graph LR
    subgraph "Namespace Structure"
        Variables["variables: dict[str, CaMeLValue]"]
        Builtins["Built-in Functions & Classes"]
    end
    
    subgraph "Operations"
        Get["get(name: str)"]
        Set["set_variable(name, value)"]
        Add["add_variables(dict)"]
        WithBuiltins["with_builtins()"]
    end
    
    Variables --> Get
    Variables --> Set
    Builtins --> WithBuiltins
    
    Get --> CaMeLValue["CaMeLValue | None"]
    Set --> Updated["Updated Namespace"]
    Add --> Updated
    WithBuiltins --> NamespaceWithBuiltins["Namespace with BUILT_IN_*"]
```

Sources: [src/camel/interpreter/namespace.py:23-46](), [src/camel/interpreter/namespace.py:28-29]()

## Security and Metadata Model

The interpreter implements comprehensive security through metadata tracking and controlled execution:

### Evaluation Modes

The interpreter supports two evaluation modes controlled by `MetadataEvalMode`:

| Mode | Behavior | Use Case |
|------|----------|----------|
| `NORMAL` | Standard metadata propagation | Regular code execution |
| `STRICT` | Conservative metadata propagation | Security-sensitive operations |

### Capability Integration

```mermaid
graph TB
    subgraph "Security Architecture"
        EvalArgs["EvalArgs<br/>security_policy_engine<br/>eval_mode"]
        Capabilities["Capabilities<br/>Access Control Metadata"]
        Dependencies["Dependencies<br/>Value Provenance"]
    end
    
    subgraph "Value System Integration"
        CaMeLValue["CaMeLValue<br/>metadata: Capabilities<br/>dependencies: tuple"]
        CaMeLException["CaMeLException<br/>exception + nodes + dependencies"]
        CaMeLResult["Result[CaMeLValue, CaMeLException]"]
    end
    
    EvalArgs --> Interpreter["camel_eval()"]
    Capabilities --> CaMeLValue
    Dependencies --> CaMeLValue
    
    Interpreter --> CaMeLResult
    CaMeLValue --> CaMeLResult
    CaMeLException --> CaMeLResult
```

Sources: [src/camel/interpreter/interpreter.py:135-143](), [src/camel/interpreter/interpreter.py:49-72](), [src/camel/interpreter/interpreter.py:119-127]()

## Integration Points

### PrivilegedLLM Integration

The interpreter is primarily invoked through the PrivilegedLLM system for secure code execution:

```mermaid
graph LR
    subgraph "Code Generation Flow"
        LLM["LLM Response<br/>Python Code String"]
        ASTParse["ast.parse()<br/>Python AST"]
        CaMeLEval["camel_eval()<br/>Secure Execution"]
    end
    
    subgraph "Execution Context"
        Namespace["Namespace.with_builtins()"]
        SecurityPolicy["SecurityPolicyEngine"]
        ToolCalls["tool_calls_chain"]
    end
    
    subgraph "Results"
        EvalResult["EvalResult<br/>result + namespace + tool_calls"]
        FunctionCall["FunctionCall<br/>Tool Call Records"]
    end
    
    LLM --> ASTParse
    ASTParse --> CaMeLEval
    
    Namespace --> CaMeLEval
    SecurityPolicy --> CaMeLEval
    ToolCalls --> CaMeLEval
    
    CaMeLEval --> EvalResult
    CaMeLEval --> FunctionCall
```

### Tool Call Integration

The interpreter tracks all function calls made during execution for audit and security purposes:

```mermaid
graph TB
    subgraph "Function Call Tracking"
        FunctionCall["FunctionCall[T]<br/>function: str<br/>object_type: str<br/>args: Mapping<br/>output: T | Exception<br/>is_builtin: bool"]
        ToolCallsChain["tool_calls_chain: Sequence[FunctionCall]"]
    end
    
    subgraph "Call Types"
        BuiltinCall["Built-in Function Calls<br/>len(), str(), etc."]
        MethodCall["Method Calls<br/>list.append(), str.split()"]
        ToolCall["External Tool Calls<br/>API functions"]
    end
    
    BuiltinCall --> FunctionCall
    MethodCall --> FunctionCall  
    ToolCall --> FunctionCall
    
    FunctionCall --> ToolCallsChain
    ToolCallsChain --> EvalResult["EvalResult.tool_calls_chain"]
```

Sources: [src/camel/interpreter/interpreter.py:89-104](), [src/camel/interpreter/interpreter.py:110-117]()

---

