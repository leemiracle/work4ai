<!-- source: DeepWiki mcp.deepwiki.com · repo decalage2/ViperMonkey · page 4 VBA Function Emulation · fetched 2026-11-16 -->

# VBA Function Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vipermonkey/core/vba_library.py](vipermonkey/core/vba_library.py)
- [vipermonkey/core/vba_object.py](vipermonkey/core/vba_object.py)

</details>



This page covers how ViperMonkey emulates VBA built-in functions and provides runtime behavior. The VBA function emulation system is one of the core components of ViperMonkey, responsible for implementing the extensive library of built-in functions available in Visual Basic for Applications. For information about the core evaluation framework and object model, see [Object Model and Evaluation](#4.2). For details about the built-in function catalog, see [Built-in Function Library](#4.1).

## Architecture Overview

The VBA function emulation system is built around a plugin-like architecture where individual VBA functions are implemented as Python classes that inherit from a common base class. This design allows for modular implementation of the hundreds of VBA built-in functions while maintaining consistent interfaces and behavior.

```mermaid
graph TB
    subgraph "Function Emulation Layer"
        VBA_LIBRARY["VBA_LIBRARY Registry<br/>vba_library.py"]
        VbaLibraryFunc["VbaLibraryFunc Base Class<br/>vba_object.py"]
        run_function["run_function()<br/>vba_library.py"]
    end
    
    subgraph "Function Categories"
        StringFuncs["String Functions<br/>Chr, Mid, Left, Right, Len"]
        MathFuncs["Math Functions<br/>Int, Abs, Hex, Round"]
        IOFuncs["I/O Functions<br/>Shell, MsgBox, FileCopy"]
        TypeFuncs["Type Functions<br/>CStr, CInt, TypeName"]
        ExternalFuncs["External Functions<br/>URLDownloadToFile, RegWrite"]
    end
    
    subgraph "Support Systems"
        eval_arg["eval_arg()<br/>vba_object.py"]
        coerce_funcs["Type Coercion<br/>coerce_to_int, coerce_to_str"]
        context["VBA Context<br/>vba_context.py"]
    end
    
    VBA_LIBRARY --> run_function
    VbaLibraryFunc --> StringFuncs
    VbaLibraryFunc --> MathFuncs
    VbaLibraryFunc --> IOFuncs
    VbaLibraryFunc --> TypeFuncs
    VbaLibraryFunc --> ExternalFuncs
    
    run_function --> eval_arg
    eval_arg --> coerce_funcs
    run_function --> context
    
    StringFuncs --> context
    MathFuncs --> context
    IOFuncs --> context
    TypeFuncs --> context
    ExternalFuncs --> context
```

**Function Emulation Architecture**

Sources: [vipermonkey/core/vba_library.py:1-200](), [vipermonkey/core/vba_object.py:80-98]()

## Base Function Framework

### VbaLibraryFunc Base Class

All VBA function implementations inherit from the `VbaLibraryFunc` class, which provides the common interface and metadata functions needed for function emulation.

```mermaid
classDiagram
    class VbaLibraryFunc {
        +eval(context, params)
        +num_args() int
        +return_type() string
    }
    
    class Chr {
        +eval(context, params)
        +num_args() 1
        +return_type() "STRING"
    }
    
    class Shell {
        +eval(context, params)
        +num_args() 1
        +return_type() "INTEGER"
    }
    
    class Mid {
        +eval(context, params)
        +num_args() 2
        +return_type() "STRING"
    }
    
    class Int {
        +eval(context, params)
        +num_args() 1
        +return_type() "INTEGER"
    }
    
    VbaLibraryFunc <|-- Chr
    VbaLibraryFunc <|-- Shell
    VbaLibraryFunc <|-- Mid
    VbaLibraryFunc <|-- Int
```

**VbaLibraryFunc Class Hierarchy**

The base class defines three key methods:

| Method | Purpose | Default Behavior |
|--------|---------|------------------|
| `eval(context, params)` | Execute the function logic | Must be implemented by subclass |
| `num_args()` | Return minimum required arguments | Returns 1 |
| `return_type()` | Return expected type ("INTEGER" or "STRING") | Returns "INTEGER" |

Sources: [vipermonkey/core/vba_object.py:80-98]()

### Function Registry System

The `VBA_LIBRARY` registry maps function names to their implementation classes, enabling dynamic function lookup and execution.

```mermaid
graph LR
    subgraph "Function Call Processing"
        FuncCall["Function Call<br/>Chr(65)"]
        run_function["run_function()<br/>vba_library.py:147-161"]
        VBA_LIBRARY["VBA_LIBRARY Registry<br/>vba_context.py"]
        FuncImpl["Chr Class Instance<br/>vba_library.py:583"]
        eval_method["eval() Method<br/>Returns 'A'"]
    end
    
    FuncCall --> run_function
    run_function --> VBA_LIBRARY
    VBA_LIBRARY --> FuncImpl
    FuncImpl --> eval_method
    eval_method --> FuncCall
```

**Function Resolution Flow**

The `run_function()` mechanism handles function name normalization and lookup:

```python
def run_function(func_name, context, params):
    # Rename python WScript.Shell.Run() calls
    func_name = func_name.lower()
    if (func_name == "run"):
        func_name = "runshell"
    
    # Create an object for emulating the function
    if (func_name not in VBA_LIBRARY):
        return None
    func_obj = VBA_LIBRARY[func_name]
    return func_obj.eval(context, params=params)
```

Sources: [vipermonkey/core/vba_library.py:147-161](), [vipermonkey/core/vba_context.py:65]()

## Function Categories

### String Manipulation Functions

ViperMonkey implements the complete set of VBA string functions, handling VBA-specific character encoding and indexing conventions.

| Function | Class | Purpose |
|----------|-------|---------|
| `Chr()` | `Chr` | Convert ASCII/Unicode code to character |
| `Mid()` | `Mid` | Extract substring by position |
| `Left()` | `Left` | Extract characters from left |
| `Right()` | `Right` | Extract characters from right |
| `Len()` | `Len` | Get string length with VBA encoding |
| `Replace()` | `Replace` | Replace substrings |
| `Split()` | `Split` | Split string into array |
| `Join()` | `Join` | Join array into string |

Key implementation details:

- **VBA vs VBScript Handling**: String functions check `context.is_vbscript` to handle different encoding behaviors
- **Wide Character Support**: Uses `vb_str.VbStr` class for mixed ASCII/wide character handling  
- **Index Conventions**: VBA uses 1-based indexing while Python uses 0-based

```mermaid
sequenceDiagram
    participant "VBA Code" as VBA
    participant "Mid Function" as Mid
    participant "vb_str.VbStr" as VbStr
    participant "Context" as Ctx
    
    VBA->>Mid: Mid("Hello", 2, 3)
    Mid->>Ctx: Check is_vbscript flag
    Mid->>VbStr: Create VbStr("Hello")
    VbStr-->>Mid: VbStr object
    Mid->>VbStr: get_chunk(1, 4)
    VbStr-->>Mid: "ell"
    Mid-->>VBA: "ell"
```

**String Function Processing Flow**

Sources: [vipermonkey/core/vba_library.py:915-1007](), [vipermonkey/core/vba_library.py:1011-1063]()

### External Function Calls

ViperMonkey emulates external function calls that are commonly used in malicious VBA, tracking these as potential IOCs (Indicators of Compromise).

```mermaid
graph TD
    subgraph "External Functions"
        URLDownload["URLDownloadToFile<br/>vba_library.py:392-405"]
        Shell["Shell/ShellExecute<br/>vba_library.py:1279-1337"]
        RegWrite["RegWrite<br/>vba_library.py:2156-2163"]
        FileCopy["FileCopy<br/>vba_library.py:714-725"]
    end
    
    subgraph "IOC Tracking"
        report_action["context.report_action()<br/>Track malicious activity"]
        Actions["IOCs & Actions<br/>Download URL, Execute Command, etc."]
    end
    
    URLDownload --> report_action
    Shell --> report_action
    RegWrite --> report_action
    FileCopy --> report_action
    report_action --> Actions
```

**External Function IOC Tracking**

External functions typically follow this pattern:
1. Extract and validate parameters
2. Report the action to the context as a potential IOC
3. Return a success value to continue emulation

Sources: [vipermonkey/core/vba_library.py:392-411](), [vipermonkey/core/vba_library.py:1279-1337]()

## Argument Processing and Type Coercion

### Argument Evaluation

The `eval_arg()` function in `vba_object.py` handles complex argument evaluation including variable lookup, expression evaluation, and type coercion.

```mermaid
graph TD
    eval_arg["eval_arg()<br/>vba_object.py:1217-1534"]
    
    subgraph "Evaluation Paths"
        VBA_Object["VBA_Object.eval()"]
        ConstantMath["Constant Math Expression<br/>Cached results"]
        ExcelCell["Excel Cell Access<br/>_read_from_excel()"]
        ObjectText["Object Text Access<br/>_read_from_object_text()"]
        Variable["Variable Lookup<br/>context.get()"]
        DocVariable["Document Variable<br/>context.get_doc_var()"]
    end
    
    eval_arg --> VBA_Object
    eval_arg --> ConstantMath
    eval_arg --> ExcelCell
    eval_arg --> ObjectText
    eval_arg --> Variable
    eval_arg --> DocVariable
```

**Argument Evaluation Decision Tree**

### Type Coercion System

ViperMonkey provides comprehensive type coercion to handle VBA's loose typing system:

| Function | Purpose | Handles |
|----------|---------|---------|
| `coerce_to_str()` | Convert to string | Unicode, byte arrays, Excel cells, NULL |
| `coerce_to_int()` | Convert to integer | Strings, floats, hex strings, NULL |
| `coerce_to_num()` | Convert to number | Strings with decimals, hex, NULL |
| `coerce_args()` | Bulk coercion | Mixed argument lists |

```python
def coerce_to_str(obj, zero_is_null=False):
    # Handle NULL/None as empty string
    if ((obj is None) or (obj == "NULL")):
        return ''
    
    # Handle byte arrays as character strings
    if (isinstance(obj, list)):
        r = ""
        for c in obj:
            if (c == 0): continue  # Skip null bytes
            try:
                r += chr(c)
            except:
                break
        return r
    
    # Handle Excel cell dictionaries
    if (isinstance(obj, dict) and ("value" in obj)):
        return coerce_to_str(obj["value"])
        
    return str(obj)
```

Sources: [vipermonkey/core/vba_object.py:1613-1676](), [vipermonkey/core/vba_object.py:1686-1738]()

## Context Integration

### Variable and State Management

VBA functions interact closely with the execution context for variable access, metadata reading, and action reporting.

```mermaid
graph TB
    subgraph "Function Execution Context"
        Function["VBA Function Instance"]
        Context["VBA Context<br/>Variable storage, metadata"]
        Actions["Action Reporter<br/>IOC tracking"]
        DocVars["Document Variables<br/>Form fields, properties"]
        Metadata["Document Metadata<br/>Built-in properties"]
    end
    
    Function --> Context
    Context --> Actions
    Context --> DocVars
    Context --> Metadata
    
    Function --> Actions
```

**Context Interaction Patterns**

Functions commonly use these context operations:

- `context.get(variable)` - Retrieve variable values
- `context.set(variable, value)` - Set variable values  
- `context.report_action(type, data, source)` - Report potential malicious activity
- `context.get_doc_var(name)` - Access document variables and form fields
- `context.read_metadata_item(property)` - Read document metadata

Sources: [vipermonkey/core/vba_library.py:1157-1178](), [vipermonkey/core/vba_library.py:1279-1316]()

## JIT Compilation Support

### Python Code Generation

For performance optimization, VBA functions can be converted to Python code for direct execution, bypassing the VBA interpretation layer.

```mermaid
graph LR
    subgraph "JIT Compilation"
        VBAFunc["VBA Function Call"]
        to_python["to_python() Method<br/>vba_object.py:862-947"]
        PythonCode["Generated Python Code"]
        exec_python["exec() Evaluation"]
        Result["Function Result"]
    end
    
    VBAFunc --> to_python
    to_python --> PythonCode
    PythonCode --> exec_python
    exec_python --> Result
```

**JIT Function Compilation Flow**

The JIT system generates Python equivalents of VBA function calls:

```python
def to_python(arg, context, params=None, indent=0):
    # VBA Object with to_python method?
    if (hasattr(arg, "to_python")):
        return arg.to_python(context, params=params, indent=indent)
    
    # String literal needs escaping
    elif (isinstance(arg, str)):
        escaped = arg.replace("\\", "\\\\").replace('"', '\\"')
        return '"' + escaped + '"'
    
    # Default string conversion
    else:
        return str(arg)
```

The generated Python code includes:
- Boilerplate imports for VBA library functions
- Variable initialization from context
- Function call translation to Python equivalents
- Result variable updates back to context

Sources: [vipermonkey/core/vba_object.py:862-947](), [vipermonkey/core/vba_object.py:1084-1215]()

---

