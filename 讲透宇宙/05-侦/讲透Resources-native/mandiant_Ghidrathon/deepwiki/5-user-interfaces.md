<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/Ghidrathon · page 5 User Interfaces · fetched 2026-11-16 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrathon/GhidrathonConsoleInputThread.java](src/main/java/ghidrathon/GhidrathonConsoleInputThread.java)
- [src/main/java/ghidrathon/GhidrathonScriptProvider.java](src/main/java/ghidrathon/GhidrathonScriptProvider.java)

</details>



This document describes the user-facing interfaces through which users interact with Ghidrathon to execute Python code within the Ghidra environment. Ghidrathon provides three primary interaction methods: an interactive Python console, integration with Ghidra's Script Manager, and support for headless execution. For information about the underlying interpreter architecture, see [Core Architecture](#3). For details about Python script execution mechanics, see [Python-Java Bridge](#4).

## Overview of User Interaction Methods

Ghidrathon exposes Python functionality through three distinct user interfaces, each designed for different use cases and workflows:

```mermaid
graph TD
    subgraph "User Interface Entry Points"
        InteractiveConsole["Interactive Console<br/>(Window > Ghidrathon)"]
        ScriptManager["Script Manager<br/>(.py file execution)"]
        HeadlessMode["Headless Mode<br/>(analyzeHeadless)"]
    end
    
    subgraph "Core Processing Components"
        GhidrathonPlugin["GhidrathonPlugin"]
        ConsoleInputThread["GhidrathonConsoleInputThread"]
        ScriptProvider["GhidrathonScriptProvider"]
        GhidrathonScript["GhidrathonScript"]
    end
    
    subgraph "Python Execution Layer"
        Interpreter["GhidrathonInterpreter"]
        JepBridge["Jep Bridge"]
        PythonRuntime["Python 3 Runtime"]
    end
    
    InteractiveConsole --> GhidrathonPlugin
    GhidrathonPlugin --> ConsoleInputThread
    ConsoleInputThread --> Interpreter
    
    ScriptManager --> ScriptProvider
    ScriptProvider --> GhidrathonScript
    GhidrathonScript --> Interpreter
    
    HeadlessMode --> GhidrathonScript
    
    Interpreter --> JepBridge
    JepBridge --> PythonRuntime
```

**Sources:** [src/main/java/ghidrathon/GhidrathonConsoleInputThread.java:29-50](), [src/main/java/ghidrathon/GhidrathonScriptProvider.java:21-47]()

## Interactive Console

The interactive console provides a real-time Python REPL (Read-Eval-Print Loop) environment within Ghidra, accessible through **Window > Ghidrathon** in the Ghidra interface. This console allows users to execute Python statements interactively with immediate feedback.

### Console Architecture

```mermaid
graph TD
    subgraph "Ghidra UI Layer"
        GhidraMenu["Window > Ghidrathon Menu"]
        InterpreterConsole["InterpreterConsole<br/>(Ghidra UI Component)"]
    end
    
    subgraph "Input Processing Thread"
        ConsoleInputThread["GhidrathonConsoleInputThread"]
        BufferedReader["BufferedReader<br/>(stdin processing)"]
        InputLoop["Input Reading Loop<br/>(lines 86-109)"]
    end
    
    subgraph "Python Evaluation"
        EvalPython["evalPython()<br/>(lines 135-167)"]
        TransactionContext["Transaction Context<br/>(program modifications)"]
        GhidraStateSetup["GhidraState Setup<br/>(current program/selection)"]
    end
    
    subgraph "Output Streams"
        ConsoleStdOut["console.getStdOut()"]
        ConsoleStdErr["console.getStdErr()"]
        PromptHandling["Primary/Secondary Prompts"]
    end
    
    GhidraMenu --> InterpreterConsole
    InterpreterConsole --> ConsoleInputThread
    ConsoleInputThread --> BufferedReader
    BufferedReader --> InputLoop
    InputLoop --> EvalPython
    
    EvalPython --> TransactionContext
    EvalPython --> GhidraStateSetup
    
    ConsoleInputThread --> ConsoleStdOut
    ConsoleInputThread --> ConsoleStdErr
    ConsoleInputThread --> PromptHandling
```

### Console Input Thread Implementation

The `GhidrathonConsoleInputThread` class manages the interactive console session. Key implementation details:

| Component | Function | Implementation Details |
|-----------|----------|----------------------|
| **Thread Management** | Dedicated input processing | Uses `AtomicBoolean shouldContinue` for thread lifecycle |
| **Input Reading** | Stdin processing | `BufferedReader` with 50ms polling interval |
| **Python Evaluation** | Statement execution | Calls `python.eval()` with current `GhidraState` |
| **Prompt Handling** | Multi-line support | Primary (`>>>`) and secondary (`...`) prompts |
| **Transaction Context** | Program modification safety | Wraps evaluations in Ghidra transactions |

The console input thread runs continuously, polling for input and maintaining Python interpreter state:

```mermaid
stateDiagram-v2
    [*] --> Initializing
    Initializing --> WaitingForInput: python.printWelcome()
    WaitingForInput --> ReadingInput: stdin.available() > 0
    ReadingInput --> EvaluatingPython: line received
    EvaluatingPython --> UpdatingPrompt: evaluation complete
    UpdatingPrompt --> WaitingForInput: set primary/secondary prompt
    WaitingForInput --> Disposing: shouldContinue = false
    Disposing --> [*]: python.close()
```

**Sources:** [src/main/java/ghidrathon/GhidrathonConsoleInputThread.java:59-123](), [src/main/java/ghidrathon/GhidrathonConsoleInputThread.java:135-167]()

### Console State Management

Each console session maintains its own Python interpreter instance and Ghidra state context. The `evalPython` method configures the execution environment:

- **Program Context**: Current program, location, selection, and highlight
- **Task Monitoring**: Interactive task monitor for cancellation support  
- **Transaction Safety**: Database transactions for program modifications
- **Output Redirection**: Python stdout/stderr routed to console

**Sources:** [src/main/java/ghidrathon/GhidrathonConsoleInputThread.java:139-161]()

## Script Manager Integration

Ghidrathon integrates with Ghidra's native Script Manager through the `GhidrathonScriptProvider` class, allowing users to create, edit, and execute `.py` files as first-class Ghidra scripts.

### Script Provider Architecture

```mermaid
graph TD
    subgraph "Ghidra Script Manager UI"
        ScriptManagerWindow["Script Manager Window"]
        CreateNewScript["Create New Script Button"]
        RunScriptButton["Run Script Button"]
        ScriptEditor["Script Editor"]
    end
    
    subgraph "Script Provider System"
        GhidraScriptProvider["GhidraScriptProvider<br/>(base class)"]
        GhidrathonScriptProvider["GhidrathonScriptProvider<br/>(.py extension handler)"]
        CompareTo["compareTo() Override<br/>(extension priority)"]
    end
    
    subgraph "Script Execution"
        GhidraScript["GhidraScript<br/>(base class)"]
        GhidrathonScript["GhidrathonScript<br/>(Python execution)"]
        ScriptInstance["getScriptInstance()<br/>(factory method)"]
    end
    
    ScriptManagerWindow --> CreateNewScript
    CreateNewScript --> GhidrathonScriptProvider
    RunScriptButton --> GhidrathonScriptProvider
    ScriptEditor --> GhidrathonScriptProvider
    
    GhidrathonScriptProvider --> GhidraScriptProvider
    GhidrathonScriptProvider --> CompareTo
    GhidrathonScriptProvider --> ScriptInstance
    
    ScriptInstance --> GhidrathonScript
    GhidrathonScript --> GhidraScript
```

### Extension Priority Handling

The `GhidrathonScriptProvider` commandeers the `.py` extension by overriding the `compareTo` method to ensure Ghidrathon handles Python files instead of Ghidra's built-in Python support:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `getExtension()` | File extension | Returns `".py"` |
| `getDescription()` | Provider name | Returns `"Python 3"` |
| `compareTo()` | Priority ordering | Returns `-1` for `.py` extensions to take precedence |
| `getScriptInstance()` | Script factory | Creates `GhidrathonScript` instances |
| `createNewScript()` | Template generation | Generates Python script templates |

**Sources:** [src/main/java/ghidrathon/GhidrathonScriptProvider.java:78-87](), [src/main/java/ghidrathon/GhidrathonScriptProvider.java:36-47]()

### Script Template Creation

When users create new Python scripts through the Script Manager, `GhidrathonScriptProvider.createNewScript()` generates a template with appropriate headers and boilerplate code. The method uses:

- `writeHeader()` for script metadata and imports
- `writeBody()` for initial script structure  
- Python comment character `#` for documentation

**Sources:** [src/main/java/ghidrathon/GhidrathonScriptProvider.java:50-65]()

## Headless Mode

Ghidrathon supports headless execution through Ghidra's `analyzeHeadless` command-line tool, enabling automated script execution without GUI interaction. This mode is essential for:

- **Batch Processing**: Analyzing multiple programs automatically
- **CI/CD Integration**: Running scripts in continuous integration pipelines  
- **Server Deployments**: Executing analysis scripts on remote systems
- **Automated Workflows**: Integrating with external automation tools

### Headless Execution Flow

```mermaid
graph LR
    subgraph "Command Line Interface"
        AnalyzeHeadless["analyzeHeadless command"]
        ScriptArguments["-postScript script.py args"]
        ProjectPath["project path"]
        ProgramName["program name"]
    end
    
    subgraph "Ghidra Headless Framework"
        HeadlessAnalyzer["HeadlessAnalyzer"]
        ScriptManager["GhidraScriptManager"]
        ScriptLoader["Script Loading System"]
    end
    
    subgraph "Ghidrathon Execution"
        ScriptProvider["GhidrathonScriptProvider"]
        ScriptInstance["GhidrathonScript instance"]
        PythonExecution["Python script execution"]
    end
    
    AnalyzeHeadless --> HeadlessAnalyzer
    ScriptArguments --> HeadlessAnalyzer
    ProjectPath --> HeadlessAnalyzer
    ProgramName --> HeadlessAnalyzer
    
    HeadlessAnalyzer --> ScriptManager
    ScriptManager --> ScriptLoader
    ScriptLoader --> ScriptProvider
    ScriptProvider --> ScriptInstance
    ScriptInstance --> PythonExecution
```

### Headless Configuration Considerations

Headless mode requires proper environment setup since there's no GUI for error reporting:

- **Python Path**: Must be correctly configured via `ghidrathon_configure.py`
- **Library Dependencies**: All required Python modules must be available
- **Error Handling**: Exceptions are logged rather than displayed in console
- **Output Capture**: Script output goes to logs or specified output files

The same `GhidrathonScript` and `GhidrathonInterpreter` components handle execution, but without interactive console features.

**Sources:** [src/main/java/ghidrathon/GhidrathonScriptProvider.java:36-47]()

## User Interface Integration Summary

All three user interfaces converge on the same core execution components but provide different interaction models:

| Interface | Primary Use Case | Input Method | Output Method | State Management |
|-----------|------------------|--------------|---------------|------------------|
| **Interactive Console** | Real-time exploration | Line-by-line input | Console display | Persistent session |
| **Script Manager** | Script development | File-based | Console + GUI | Per-execution |
| **Headless Mode** | Automation | Command-line args | Log files | Per-execution |

Each interface leverages the same underlying `GhidrathonInterpreter` and Python bridge infrastructure while providing appropriate user experience patterns for different workflows.

**Sources:** [src/main/java/ghidrathon/GhidrathonConsoleInputThread.java:29-173](), [src/main/java/ghidrathon/GhidrathonScriptProvider.java:21-88]()

---

