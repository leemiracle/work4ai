<!-- source: DeepWiki mcp.deepwiki.com · repo rizinorg/cutter · page 6 Debugging Capabilities · fetched 2026-11-16 -->

# Debugging Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/AddressableItemModel.h](src/common/AddressableItemModel.h)
- [src/common/AsyncTask.h](src/common/AsyncTask.h)
- [src/common/CommandTask.cpp](src/common/CommandTask.cpp)
- [src/common/CommandTask.h](src/common/CommandTask.h)
- [src/dialogs/preferences/PreferencesDialog.cpp](src/dialogs/preferences/PreferencesDialog.cpp)
- [src/dialogs/preferences/PreferencesDialog.h](src/dialogs/preferences/PreferencesDialog.h)
- [src/dialogs/preferences/PreferencesDialog.ui](src/dialogs/preferences/PreferencesDialog.ui)
- [src/resources.qrc](src/resources.qrc)
- [src/widgets/ConsoleWidget.cpp](src/widgets/ConsoleWidget.cpp)
- [src/widgets/ConsoleWidget.h](src/widgets/ConsoleWidget.h)
- [src/widgets/ConsoleWidget.ui](src/widgets/ConsoleWidget.ui)
- [src/widgets/CutterTreeWidget.cpp](src/widgets/CutterTreeWidget.cpp)
- [src/widgets/CutterTreeWidget.h](src/widgets/CutterTreeWidget.h)
- [src/widgets/DebugActions.cpp](src/widgets/DebugActions.cpp)
- [src/widgets/DebugActions.h](src/widgets/DebugActions.h)

</details>



This page documents the debugging functionality in Cutter, a reverse engineering platform powered by rizin. Cutter provides a comprehensive set of debugging tools that allow users to analyze program execution, inspect memory and registers, and interact with the program being debugged.

## Debug Interface Overview

Cutter's debugging interface consists of multiple components that work together to provide a complete debugging experience:

```mermaid
flowchart TD
    subgraph "Debug Control Components"
        DA["DebugActions<br><i>Debug control toolbar</i>"]
        CW["ConsoleWidget<br><i>Command execution and output</i>"]
        RW["RegistersWidget<br><i>CPU registers view</i>"]
        SW["StackWidget<br><i>Stack memory view</i>"]
    end

    subgraph "Debug Operations"
        Launch["Launch Program"]
        Attach["Attach to Process"]
        Remote["Remote Debugging"]
        Emulate["Emulation"]
        
        Control["Execution Control<br>- Continue<br>- Step<br>- Step Over<br>- Step Out"]
        Trace["Trace Session"]
        Reverse["Reverse Debugging"]
    end

    DA -->|initiates| Launch
    DA -->|initiates| Attach
    DA -->|initiates| Remote
    DA -->|initiates| Emulate
    DA -->|provides| Control
    DA -->|manages| Trace
    DA -->|enables| Reverse

    Launch -->|outputs to| CW
    Attach -->|outputs to| CW
    Remote -->|outputs to| CW
    Control -->|updates| RW
    Control -->|updates| SW
    
    CW -->|sends commands to| Core["CutterCore"]
    Core -->|executes debug commands| Rizin["rizin debug API"]
```

Sources: [src/widgets/DebugActions.cpp:16-248](), [src/widgets/ConsoleWidget.cpp:41-151]()

## Debug Actions Toolbar

The Debug Actions toolbar provides the primary interface for controlling the debugging process. It includes actions for starting a debug session, controlling execution flow, and managing trace sessions.

```mermaid
flowchart LR
    subgraph "Debug Actions Toolbar"
        direction LR
        Start["Start Debug<br>Dropdown"]
        Continue["Continue/Suspend"]
        Stop["Stop Debug"]
        ContinueUntil["Continue Until<br>Dropdown"]
        StepOver["Step Over"]
        Step["Step Into"]
        StepOut["Step Out"]
        StepBack["Step Back"]
        ContinueBack["Continue Back"]
        Trace["Trace Session"]
    end

    subgraph "Start Debug Options"
        direction TB
        Debug["Start Debug"]
        Emulation["Start Emulation"]
        Attach["Attach to Process"]
        Remote["Remote Debugger"]
    end

    subgraph "Continue Until Options"
        direction TB
        Main["Continue Until Main"]
        Call["Continue Until Call"]
        Syscall["Continue Until Syscall"]
    end

    Start -->|expands to| Debug
    Start -->|expands to| Emulation
    Start -->|expands to| Attach
    Start -->|expands to| Remote
    
    ContinueUntil -->|expands to| Main
    ContinueUntil -->|expands to| Call
    ContinueUntil -->|expands to| Syscall
```

Sources: [src/widgets/DebugActions.cpp:59-116](), [src/widgets/DebugActions.cpp:82-104]()

### Debug Actions Implementation

The `DebugActions` class manages all debugging-related actions and their state. It handles the UI elements in the debug toolbar and connects them to the core functionality provided by the `CutterCore` class.

Key features include:
- Managing debug session states (running, stopped, paused)
- Toggling visibility of actions based on the current debug state
- Handling backward debugging when tracing is enabled
- Supporting multiple debugging modes (native, emulation, remote)

Sources: [src/widgets/DebugActions.cpp:16-248](), [src/widgets/DebugActions.h:12-83]()

## Debugging Workflow

Cutter supports multiple debugging workflows to accommodate different use cases:

| Debugging Type | Description | Key Features |
|----------------|-------------|--------------|
| Native Debugging | Debug a binary on the local system | Full control of execution, register viewing, memory inspection |
| Process Attachment | Attach to an already running process | Useful for debugging programs already in execution |
| Remote Debugging | Connect to a remote debugging server | Debug programs on different machines or environments |
| Emulation | Emulate program execution | Useful for quick analysis without actual execution |

### Debugging Session Management

```mermaid
sequenceDiagram
    actor User
    participant DA as DebugActions
    participant Core as CutterCore
    participant Rizin as "rizin core"
    
    alt Native Debugging
        User->>DA: Click "Start Debug"
        DA->>DA: Show NativeDebugDialog
        User->>DA: Configure arguments
        DA->>Core: startDebug()
        Core->>Rizin: Debug commands
    else Attach to Process
        User->>DA: Click "Attach to Process"
        DA->>DA: Show AttachProcDialog
        User->>DA: Select process
        DA->>Core: attachDebug(pid)
        Core->>Rizin: Debug commands
    else Remote Debugging
        User->>DA: Click "Remote Debugger"
        DA->>DA: Show RemoteDebugDialog
        User->>DA: Enter connection details
        DA->>Core: attachRemote(uri)
        Core->>Rizin: Debug commands
    else Emulation
        User->>DA: Click "Start Emulation"
        DA->>Core: startEmulation()
        Core->>Rizin: Emulation commands
    end
    
    Rizin-->>Core: Debug session started
    Core-->>DA: Update UI state
    DA-->>User: Show debug controls
```

Sources: [src/widgets/DebugActions.cpp:380-423](), [src/widgets/DebugActions.cpp:366-378](), [src/widgets/DebugActions.cpp:298-342](), [src/widgets/DebugActions.cpp:200-216]()

### Execution Control

Once a debugging session is started, Cutter provides various controls for program execution:

- **Continue/Suspend**: Resume execution or suspend the running program
- **Step**: Execute a single instruction
- **Step Over**: Execute a function call as a single step
- **Step Out**: Execute until the current function returns
- **Continue Until**: Execute until reaching specific points (main, call, syscall)

For trace sessions, Cutter also provides reverse debugging capabilities:
- **Step Back**: Step backward in the execution history
- **Continue Back**: Run backward until a significant change

Sources: [src/widgets/DebugActions.cpp:192-231]()

## Console Integration

The Console widget provides a command interface that integrates with the debugging functionality. It allows execution of rizin commands and displays output from both the debugger and the debugged program.

```mermaid
flowchart TD
    subgraph "Console Widget Components"
        OutputText["outputTextEdit<br><i>Command output and debuggee output</i>"]
        InputCombo["inputCombo<br><i>Target selection</i>"]
        RzInput["rzInputLineEdit<br><i>rizin commands</i>"]
        DebugeeInput["debugeeInputLineEdit<br><i>Input to debugged program</i>"]
        ExecButton["execButton<br><i>Execute command</i>"]
    end

    subgraph "Input Targets"
        RizinConsole["Rizin Console"]
        Debugee["Debugee Input"]
    end

    InputCombo -->|selects| RizinConsole
    InputCombo -->|selects| Debugee
    
    RizinConsole -->|activates| RzInput
    Debugee -->|activates| DebugeeInput
    
    RzInput -->|executes| CommandTask["CommandTask"]
    DebugeeInput -->|sends to| StdinRedirect["Debuggee stdin"]
    
    CommandTask -->|displays in| OutputText
    StdinRedirect -->|interacts with| DebuggedProcess["Debugged Process"]
    DebuggedProcess -->|output captured by| OutputRedirect["stdout/stderr redirection"]
    OutputRedirect -->|displays in| OutputText
    
    ExecButton -->|triggers| RzInput
```

Sources: [src/widgets/ConsoleWidget.cpp:41-151](), [src/widgets/ConsoleWidget.cpp:219-301](), [src/widgets/ConsoleWidget.ui:34-173]()

### Command Execution

The Console widget executes commands through the `CommandTask` class, which runs commands asynchronously and captures their output. Commands are executed in the context of the current debugging session.

Key features:
- Command history navigation
- Tab completion for rizin commands
- ANSI color output support
- Context-aware command execution

Sources: [src/widgets/ConsoleWidget.cpp:219-247](), [src/common/CommandTask.cpp:1-15]()

### Debuggee Interaction

When debugging a program that accepts input, the Console widget allows sending data to the program's standard input:

- A dropdown menu switches between sending commands to rizin and input to the debugged program
- Input to the debugged program is sent through a pipe or fifo
- Output from the debugged program is captured and displayed in the console

This feature is particularly useful for interactive debugging sessions where the program expects user input.

Sources: [src/widgets/ConsoleWidget.cpp:134-145](), [src/widgets/ConsoleWidget.cpp:249-301](), [src/widgets/ConsoleWidget.cpp:421-493]()

## Advanced Debugging Features

### Trace Sessions

Cutter supports trace sessions, which record program execution for later analysis:

- Start a trace session to begin recording execution
- Reverse debugging commands become available during tracing
- Step back through previously executed instructions
- Continue backward to previous points in execution

The trace functionality works with both native debugging and emulation.

Sources: [src/widgets/DebugActions.cpp:233-244]()

### Debugging Configuration

Cutter provides configuration options for debugging through the Preferences dialog. These options can be accessed from the Preferences menu under the Debug section.

```mermaid
flowchart LR
    subgraph "Debugging Configuration"
        DebugOptions["DebugOptionsWidget"]
        Preferences["PreferencesDialog"]
    end

    subgraph "Configuration Options"
        ESIL["ESIL Options"]
        StepConfig["Step Configuration"]
        ThreadConfig["Thread Handling"]
        OutputRedirect["Output Redirection"]
    end

    Preferences -->|contains| DebugOptions
    DebugOptions -->|configures| ESIL
    DebugOptions -->|configures| StepConfig
    DebugOptions -->|configures| ThreadConfig
    DebugOptions -->|configures| OutputRedirect
```

Sources: [src/dialogs/preferences/PreferencesDialog.cpp:34]()

## Limitations and Considerations

- Debugging is marked as a beta feature in Cutter, as indicated by the warning message shown when starting a debugging session.
- Windows has some limitations regarding stdin redirection for debugged programs.
- Not all binaries can be debugged; the file must have executable permissions.
- Some advanced debugging features depend on the capabilities of the underlying rizin framework.

Sources: [src/widgets/DebugActions.cpp:261-272](), [src/widgets/ConsoleWidget.cpp:255-259](), [src/widgets/DebugActions.cpp:382-391]()

---

