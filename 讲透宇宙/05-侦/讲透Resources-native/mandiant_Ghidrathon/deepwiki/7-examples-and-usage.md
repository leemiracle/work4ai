<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/Ghidrathon · page 7 Examples and Usage · fetched 2026-11-16 -->

# Examples and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ghidra_scripts/ghidrathon_example.py](ghidra_scripts/ghidrathon_example.py)

</details>



This page provides practical examples and common usage patterns for Ghidrathon users. It demonstrates how to use Ghidrathon's three main interfaces: the interactive console, script manager integration, and headless mode execution. For installation and setup instructions, see [Installation and Setup](#2). For architectural details about how these examples work internally, see [Core Architecture](#3) and [Python-Java Bridge](#4).

## User Interaction Patterns

Ghidrathon provides three primary ways for users to execute Python code within Ghidra, each suited for different workflows and use cases.

**Ghidrathon Execution Modes**
```mermaid
graph TB
    subgraph UserInterfaces["User Interface Entry Points"]
        InteractiveConsole["`GhidrathonPlugin`<br/>Interactive Console<br/>Window > Ghidrathon"]
        ScriptManager["`GhidrathonScript`<br/>Script Manager<br/>Create/Run Python Scripts"]
        HeadlessMode["`analyzeHeadless`<br/>Headless Execution<br/>Command Line"]
    end
    
    subgraph CoreComponents["Core Execution Components"]
        GhidrathonInterpreter["`GhidrathonInterpreter`<br/>Python Execution Engine"]
        JepBridge["`jepwrappers.py`<br/>Java-Python Bridge"]
        PythonEnv["`Python 3 Environment`<br/>Local Python Installation"]
    end
    
    subgraph GhidraAPIs["Available Ghidra APIs"]
        BuiltinFunctions["`currentProgram()`<br/>`state()`<br/>`monitor()`"]
        FlatProgramAPI["`FlatProgramAPI`<br/>`findBytes()`, `createFunction()`"]
        GhidraObjects["`Ghidra Java Objects`<br/>`BasicBlockModel`, `Listing`"]
    end
    
    InteractiveConsole --> GhidrathonInterpreter
    ScriptManager --> GhidrathonInterpreter
    HeadlessMode --> GhidrathonInterpreter
    
    GhidrathonInterpreter --> JepBridge
    JepBridge --> PythonEnv
    
    PythonEnv --> BuiltinFunctions
    PythonEnv --> FlatProgramAPI
    PythonEnv --> GhidraObjects
```

Sources: [README.md:65-98](), [ghidra_scripts/ghidrathon_example.py:1-31]()

## Interactive Console Usage

The interactive console provides immediate access to Python 3 with full Ghidra API integration. Access it through `Window > Ghidrathon` in Ghidra's interface.

**Basic Console Commands**
```python
# Access current program
program = currentProgram()
print(f"Program name: {program.getName()}")

# List functions
for func in program.getListing().getFunctions(True):
    print(f"Function: {func.getName()} at {hex(func.getEntryPoint().getOffset())}")

# Use monitor for long operations
if monitor().isCancelled():
    print("Operation cancelled by user")
```

**Console Integration Architecture**
```mermaid
graph LR
    subgraph GhidraUI["Ghidra UI Components"]
        WindowMenu["`Window Menu`<br/>Ghidrathon Option"]
        ConsoleWindow["`GhidrathonPlugin`<br/>Interactive Console Window"]
        GhidraConsole["`Ghidra Console`<br/>Output Display"]
    end
    
    subgraph Processing["Processing Layer"]
        InputThread["`GhidrathonConsoleInputThread`<br/>User Input Handler"]
        Interpreter["`GhidrathonInterpreter`<br/>Python Execution"]
        StateManager["`jepwrappers.py`<br/>Thread-safe State"]
    end
    
    subgraph PythonRuntime["Python Runtime"]
        PythonInterpreter["`Python 3 Interpreter`<br/>Embedded via Jep"]
        BuiltinScope["`__builtins__`<br/>Ghidra API Access"]
    end
    
    WindowMenu --> ConsoleWindow
    ConsoleWindow --> InputThread
    InputThread --> Interpreter
    Interpreter --> StateManager
    StateManager --> PythonInterpreter
    PythonInterpreter --> BuiltinScope
    PythonInterpreter --> GhidraConsole
```

Sources: [README.md:65-69]()

## Script Manager Integration

Ghidrathon integrates with Ghidra's Script Manager, allowing creation and execution of Python 3 scripts with `.py` extension.

**Example Script Structure**

The basic structure follows the pattern shown in [ghidrathon_example.py:1-31]():

```python
# Script header with metadata
# @author Your Name
# @category Python 3

# Import Ghidra classes directly
from ghidra.program.model.block import BasicBlockModel, SimpleBlockIterator

# Use Ghidra API functions as builtins
for func in currentProgram().getListing().getFunctions(True):
    # Access function properties
    block_count = 0
    
    # Work with Ghidra objects
    block_itr = SimpleBlockIterator(BasicBlockModel(currentProgram()), func.getBody(), monitor())
    while block_itr.hasNext():
        block_count += 1
        block_itr.next()
    
    # Print results
    print(f"Function {func.getName()}: {block_count} blocks")
```

**Script Execution Flow**
```mermaid
graph TD
    subgraph ScriptManager["Script Manager Interface"]
        CreateScript["`Create New Script`<br/>Select Python 3"]
        EditScript["`Script Editor`<br/>Edit .py file"]
        RunScript["`Run Script`<br/>Execute via GhidrathonScript"]
    end
    
    subgraph ExecutionEngine["Execution Engine"]
        GhidrathonScript["`GhidrathonScript`<br/>Script Wrapper"]
        RunMethod["`run() method`<br/>Script Entry Point"]
        JepRunScript["`jeprunscript.py`<br/>Script Execution Handler"]
    end
    
    subgraph RuntimeEnvironment["Runtime Environment"]
        ScriptState["`GhidraScript State`<br/>currentProgram(), state()"]
        PythonModules["`Python Modules`<br/>Import System"]
        OutputCapture["`Output Capture`<br/>Console Integration"]
    end
    
    CreateScript --> EditScript
    EditScript --> RunScript
    RunScript --> GhidrathonScript
    GhidrathonScript --> RunMethod
    RunMethod --> JepRunScript
    JepRunScript --> ScriptState
    JepRunScript --> PythonModules
    JepRunScript --> OutputCapture
```

Sources: [README.md:71-75](), [ghidra_scripts/ghidrathon_example.py:1-31]()

## Headless Mode Execution

Ghidrathon supports headless execution for automated analysis workflows using the `analyzeHeadless` command.

**Command Line Usage**

Based on the example in [README.md:82-96]():

```bash
analyzeHeadless /path/to/project example -process example.o -postScript ghidrathon_example.py
```

**Headless Execution Architecture**
```mermaid
graph TB
    subgraph CommandLine["Command Line Interface"]
        AnalyzeHeadless["`analyzeHeadless`<br/>Ghidra Headless Tool"]
        PostScriptArg["`-postScript`<br/>Python Script Parameter"]
        ScriptFile["`ghidrathon_example.py`<br/>User Script File"]
    end
    
    subgraph HeadlessEngine["Headless Analysis Engine"]
        HeadlessAnalyzer["`HeadlessAnalyzer`<br/>Ghidra Core Component"]
        ScriptManager["`Script Manager`<br/>Script Discovery"]
        GhidrathonScript["`GhidrathonScript`<br/>Python Script Handler"]
    end
    
    subgraph PythonExecution["Python Execution Context"]
        JepRunScript["`jeprunscript.py`<br/>Script Execution"]
        ProgramState["`Program State`<br/>Loaded Binary Context"]
        ConsoleOutput["`Console Output`<br/>stdout/stderr Capture"]
    end
    
    AnalyzeHeadless --> PostScriptArg
    PostScriptArg --> ScriptFile
    ScriptFile --> HeadlessAnalyzer
    HeadlessAnalyzer --> ScriptManager
    ScriptManager --> GhidrathonScript
    GhidrathonScript --> JepRunScript
    JepRunScript --> ProgramState
    JepRunScript --> ConsoleOutput
```

Sources: [README.md:77-98]()

## Working with Ghidra APIs

Ghidrathon provides seamless access to Ghidra's Java APIs through function calls rather than direct variable access.

**API Access Pattern**

Key difference from Java/Jython scripts noted in [README.md:108-110]():

| Java/Jython | Python 3 (Ghidrathon) | Purpose |
|--------------|------------------------|---------|
| `currentProgram` | `currentProgram()` | Access current program |
| `state` | `state()` | Access script state |
| `monitor` | `monitor()` | Access task monitor |

**Common API Usage Patterns**

```python
# Program analysis
program = currentProgram()
listing = program.getListing()
functions = listing.getFunctions(True)

# Memory operations
memory = program.getMemory()
bytes_data = getBytes(address, length)

# Function analysis
for func in functions:
    body = func.getBody()
    entry_point = func.getEntryPoint()
    
    # Basic block analysis
    block_model = BasicBlockModel(program)
    block_iterator = SimpleBlockIterator(block_model, body, monitor())
```

**API Integration Architecture**
```mermaid
graph LR
    subgraph PythonScript["Python Script Context"]
        UserCode["`User Python Code`<br/>Script Logic"]
        BuiltinCalls["`currentProgram()`<br/>`state()`, `monitor()`"]
        GhidraImports["`from ghidra.program.model`<br/>Java Class Imports"]
    end
    
    subgraph JepBridge["Jep Bridge Layer"]
        JepWrappers["`jepwrappers.py`<br/>API Wrapper Functions"]
        StateCache["`GhidrathonCachedGhidraState`<br/>Thread-local Cache"]
        FlatAPIWrapper["`flatprogramapi_wrapper`<br/>Method Delegation"]
    end
    
    subgraph GhidraCore["Ghidra Core APIs"]
        GhidraScript["`GhidraScript Instance`<br/>Java Object"]
        ProgramAPI["`Program`, `Listing`<br/>Core Interfaces"]
        FlatProgramAPI["`FlatProgramAPI`<br/>Utility Methods"]
    end
    
    UserCode --> BuiltinCalls
    UserCode --> GhidraImports
    BuiltinCalls --> JepWrappers
    JepWrappers --> StateCache
    StateCache --> GhidraScript
    GhidraImports --> ProgramAPI
    FlatAPIWrapper --> FlatProgramAPI
```

Sources: [README.md:107-110](), [ghidra_scripts/ghidrathon_example.py:13-30]()

## Third-Party Python Module Integration

One of Ghidrathon's key features is seamless integration with third-party Python modules, as mentioned in [README.md:100-104]().

**Module Integration Examples**

```python
# Using scientific computing libraries
import numpy as np
data_array = np.array(getBytes(address, size))

# Using analysis frameworks
import unicorn
uc = unicorn.Uc(unicorn.UC_ARCH_ARM, unicorn.UC_MODE_THUMB)

# Using security analysis tools
import capa.main
rules = capa.main.get_rules(rule_path)
```

**Module Integration Flow**
```mermaid
graph TB
    subgraph PythonEnvironment["Python Environment"]
        LocalPython["`Local Python Installation`<br/>User's Python 3.8+"]
        VirtualEnv["`Virtual Environment`<br/>Optional Isolation"]
        PipModules["`pip install`<br/>Third-party Modules"]
    end
    
    subgraph GhidrathonRuntime["Ghidrathon Runtime"]
        JepIntegration["`Jep Integration`<br/>Python-in-Java Bridge"]
        ModuleImports["`import statements`<br/>Standard Python Imports"]
        GhidraAPIAccess["`Ghidra API Access`<br/>Built-in Functions"]
    end
    
    subgraph ExampleModules["Example Third-party Modules"]
        Numpy["`numpy`<br/>Scientific Computing"]
        Unicorn["`unicorn`<br/>CPU Emulation"]
        Capa["`capa`<br/>Capability Analysis"]
        Angr["`angr`<br/>Binary Analysis"]
    end
    
    LocalPython --> VirtualEnv
    VirtualEnv --> PipModules
    PipModules --> JepIntegration
    JepIntegration --> ModuleImports
    ModuleImports --> Numpy
    ModuleImports --> Unicorn
    ModuleImports --> Capa
    ModuleImports --> Angr
    ModuleImports --> GhidraAPIAccess
```

Sources: [README.md:100-104](), [README.md:24-25]()

## Common Workflow Patterns

**Analysis Script Template**

Typical structure for analysis scripts:

```python
# Import required Ghidra classes
from ghidra.program.model.block import BasicBlockModel
from ghidra.program.model.listing import Function

# Initialize analysis
program = currentProgram()
listing = program.getListing()

# Iterate through functions
for function in listing.getFunctions(True):
    if monitor().isCancelled():
        break
    
    # Perform analysis
    analyze_function(function)
    
    # Report results
    print(f"Analyzed {function.getName()}")

def analyze_function(func):
    # Function-specific analysis logic
    pass
```

**Error Handling Pattern**

```python
try:
    # Ghidra operations
    result = performAnalysis()
    if result is None:
        print("Analysis returned no results")
except Exception as e:
    print(f"Error during analysis: {e}")
    if monitor().isCancelled():
        print("Operation was cancelled")
```

Sources: [ghidra_scripts/ghidrathon_example.py:15-30](), [README.md:107-110]()

---

