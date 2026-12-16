<!-- source: DeepWiki mcp.deepwiki.com · repo Superalgos/Superalgos · page 6 Task Server · fetched 2026-11-12 -->

# Task Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TaskServer/ProcessInstance.js](TaskServer/ProcessInstance.js)

</details>



The Task Server is a core system component in the Superalgos platform responsible for executing and managing automated processes, particularly trading bots, data mining operations, and machine learning modules.

## Purpose and Scope

The Task Server provides the execution environment for running automated processes within the Superalgos ecosystem. It handles process initialization, lifecycle management, and ensures proper execution of bots that perform algorithmic trading, data mining, and other automated tasks. It coordinates multiple concurrent processes and manages their controlled termination.

For information about the specific trading systems that run on the Task Server, see [Trading Systems](#4).

## Architecture Overview

The Task Server follows a process-based architecture where tasks run as separate process instances, providing isolation between different bot executions.

```mermaid
graph TD
    subgraph "Task Server"
        TaskServer["Task Server Controller"]
        ProcessInstance["Process Instance Manager"]
        ProcessVariables["Process Variables Map"]
        ProcessConstants["Process Constants Map"]
        LoggerVariables["Logger Variables Map"]
    end
    
    subgraph "Bot Modules"
        AlgoTradingBot["Algorithmic Trading Bot"]
        DataMiningBot["Data Mining Bot"]
        MLBot["Machine Learning Bot"]
        OtherBots["Other Bot Types"]
    end
    
    subgraph "External Systems"
        P2PNetwork["P2P Network"]
        ProjectSchemas["Project Schemas"]
    end
    
    TaskServer --> |"creates"| ProcessInstance
    ProcessInstance --> |"initializes"| ProcessVariables
    ProcessInstance --> |"configures"| ProcessConstants
    ProcessInstance --> |"configures"| LoggerVariables
    
    ProcessInstance --> |"locates & executes"| AlgoTradingBot
    ProcessInstance --> |"locates & executes"| DataMiningBot
    ProcessInstance --> |"locates & executes"| MLBot
    ProcessInstance --> |"locates & executes"| OtherBots
    
    TaskServer --> |"connects to"| P2PNetwork
    ProcessInstance --> |"scans"| ProjectSchemas
```

Sources: [TaskServer/ProcessInstance.js:1-129]()

## Process Instance Lifecycle

The ProcessInstance is the core component of the Task Server that manages the complete lifecycle of a single bot execution from initialization to termination.

```mermaid
sequenceDiagram
    participant TS as "Task Server"
    participant PI as "ProcessInstance"
    participant Logger as "Process Logger"
    participant BM as "Bot Module"
    
    TS->>PI: start(processIndex)
    PI->>Logger: initialize logger
    PI->>PI: set up process variables
    PI->>PI: set up process constants
    PI->>PI: scan project schema
    PI->>BM: create bot module instance
    PI->>BM: initialize()
    BM-->>PI: onInitializeReady(err)
    
    alt Initialization Successful
        PI->>BM: run()
        BM-->>PI: whenRunFinishes(err)
        
        alt Run Successful
            PI->>Logger: log success
            PI->>Logger: persist logs
        else Run Failed
            PI->>Logger: log error
            PI->>Logger: persist logs
        end
        
    else Initialization Failed
        PI->>Logger: log error
        PI->>Logger: persist logs
    end
    
    PI->>PI: exitProcessInstance()
    
    note over PI: Increment ENDED_PROCESSES_COUNTER
    
    alt All Processes Ended
        PI->>TS: exitProcess()
    end
```

Sources: [TaskServer/ProcessInstance.js:13-128]()

## Key Components

### Process Instance

The `ProcessInstance` module handles the initialization and execution of a single bot process, providing an isolated environment for each bot to run in:

```javascript
exports.newProcessInstance = function newProcessInstance() {
    // Instance definition
    let thisObject = {
        start: start
    }
    return thisObject;
}
```

Key responsibilities:
- Initialize process-specific variables and loggers
- Locate and instantiate the appropriate bot module
- Manage the bot's execution lifecycle
- Handle completion (success or failure)
- Track process completion for coordinated shutdown

Sources: [TaskServer/ProcessInstance.js:1-12]()

### Process Variables and Constants

Each process instance maintains isolated state through a set of maps that store process-specific data:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Process Variables | Runtime information for the process | `VARIABLES_BY_PROCESS_INDEX_MAP` |
| Process Constants | Configuration constants | `CONSTANTS_BY_PROCESS_INDEX_MAP` |
| Module Objects | References to module objects | `MODULE_OBJECTS_BY_PROCESS_INDEX_MAP` |
| Logger Variables | Process-specific logging | `VARIABLES_BY_PROCESS_INDEX_MAP` (for loggers) |

Sources: [TaskServer/ProcessInstance.js:20-51]()

### Bot Module Resolution

A critical function of the Task Server is dynamically locating and instantiating the correct bot module for each process based on configuration:

```mermaid
graph TD
    Start["Process Start"] --> ScanProjects["Scan Project Definitions"]
    ScanProjects --> FindProject["Find Project by codeName"]
    FindProject --> ScanBotModules["Scan Bot Modules"]
    ScanBotModules --> MatchBotType["Match Bot Type with Task Configuration"]
    MatchBotType --> CreateInstance["Create Bot Module Instance"]
    CreateInstance --> Initialize["Initialize Bot"]
    Initialize --> Run["Run Bot"]
```

The module resolution process scans the project schema to find the appropriate bot module that matches the bot type specified in the task configuration. This allows for a plugin-like architecture where different bot types can be dynamically loaded and executed.

Sources: [TaskServer/ProcessInstance.js:52-78]()

## Process Execution Flow

The execution flow of a process instance follows these steps:

1. **Initialization**: Set up process-specific loggers, variables, and constants
2. **Bot Module Resolution**: Find appropriate bot module by scanning project schema
3. **Bot Initialization**: Initialize the bot module through its `initialize` method
4. **Bot Execution**: If initialization succeeds, execute the bot via its `run` method
5. **Completion Handling**: Process completion (successful or failed), log results
6. **Process Termination**: Exit the process instance, increment completion counter
7. **Task Server Termination**: When all processes complete, shut down Task Server

Sources: [TaskServer/ProcessInstance.js:13-128]()

## Error Handling and Logging

The Task Server implements a robust logging and error handling system:

- Each process has a dedicated logger instance for tracking execution
- Initialization failures prevent bot execution and are properly logged
- Runtime errors during bot execution are captured and logged
- All logs are persisted before process termination
- Error information includes stack traces for debugging

The `WAIT_TIME_FOR_ALL_PROCESS_INSTANCES_TO_START` constant (set to 10000ms) prevents race conditions by ensuring all processes have time to initialize before any begin terminating.

Sources: [TaskServer/ProcessInstance.js:4-4](), [TaskServer/ProcessInstance.js:92-115]()

## Process Coordination and Shutdown

The Task Server implements a coordinated shutdown mechanism:

```javascript
function exitProcessInstance() {
    TS.projects.foundations.globals.processVariables.ENDED_PROCESSES_COUNTER++

    if (TS.projects.foundations.globals.processVariables.ENDED_PROCESSES_COUNTER === 
        TS.projects.foundations.globals.processVariables.TOTAL_PROCESS_INSTANCES_CREATED) {
        TS.projects.foundations.functionLibraries.nodeJSFunctions.exitProcess()
    }
}
```

This system:
- Tracks each completed process via the `ENDED_PROCESSES_COUNTER`
- Compares against `TOTAL_PROCESS_INSTANCES_CREATED` to determine when all are done
- Calls `exitProcess()` only when all processes have terminated
- Uses a timeout to prevent race conditions during startup/shutdown

Sources: [TaskServer/ProcessInstance.js:118-124]()

## Task Server Integration with Superalgos Ecosystem

The Task Server integrates with several other Superalgos components:

```mermaid
graph TD
    subgraph "Superalgos Platform"
        TS["Task Server"]
        PN["P2P Network"]
        AT["Algorithmic Trading"]
        BF["Bitcoin Factory ML"]
        DM["Data Mining"]
        PS["Plugin System"]
    end
    
    TS --> |"runs"| AT
    TS --> |"runs"| BF
    TS --> |"runs"| DM
    TS <--> |"connects via"| PN
    PS --> |"provides modules to"| TS
    
    class TS highlight
```

The Task Server serves as the execution engine for various automated processes within the Superalgos ecosystem, particularly focusing on running trading bots, data mining operations, and machine learning tasks.

Sources: [TaskServer/ProcessInstance.js:1-129]()

## Summary

The Task Server is a critical component of the Superalgos platform that provides an execution environment for automated processes. Through its process-based architecture, it ensures proper initialization, execution, error handling, and coordinated shutdown of all bot processes. This design allows for isolation between different bot executions, robust error handling, and efficient resource management.

---

