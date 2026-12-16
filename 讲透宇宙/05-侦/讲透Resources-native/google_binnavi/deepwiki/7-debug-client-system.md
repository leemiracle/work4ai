<!-- source: DeepWiki mcp.deepwiki.com · repo google/binnavi · page 7 Debug Client System · fetched 2026-11-16 -->

# Debug Client System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [debug/client/windowscommon/exceptions.cc](debug/client/windowscommon/exceptions.cc)
- [debug/client/windowscommon/exceptions.h](debug/client/windowscommon/exceptions.h)
- [debug/client/windynamorio/AbstractCommandReader.cc](debug/client/windynamorio/AbstractCommandReader.cc)
- [debug/client/windynamorio/AbstractCommandReader.h](debug/client/windynamorio/AbstractCommandReader.h)
- [debug/client/windynamorio/BitReference.h](debug/client/windynamorio/BitReference.h)
- [debug/client/windynamorio/ScopedLocker.h](debug/client/windynamorio/ScopedLocker.h)
- [debug/client/windynamorio/WinDynamoRioSystem.cpp](debug/client/windynamorio/WinDynamoRioSystem.cpp)
- [debug/client/windynamorio/WinDynamoRioSystem.hpp](debug/client/windynamorio/WinDynamoRioSystem.hpp)
- [debug/client/windynamorio/WinPipeCommandReader.cc](debug/client/windynamorio/WinPipeCommandReader.cc)

</details>



The Debug Client System provides the debugging capabilities that allow BinNavi to interact with target processes for dynamic analysis. This system enables setting breakpoints, inspecting memory and registers, handling exceptions, and controlling the execution flow of debugged applications. The Debug Client System primarily focuses on Windows-based debugging with two distinct approaches: native Windows debugging and DynamoRIO-based dynamic instrumentation.

For information about how the Debug Client System integrates with the overall BinNavi application, see [System Architecture](#2).

## Overview and Architecture

The Debug Client System serves as the bridge between BinNavi's graphical interface and the target processes being debugged. It translates high-level debugging commands into platform-specific operations and relays execution events back to the application.

```mermaid
graph TD
    subgraph "Debug Client System"
        DebugClient["Debug Client"] --> WinDebugger["Windows Debugger"]
        DebugClient --> WinDynamoRIO["WinDynamoRioSystem"]
        WinDebugger --> ExceptionHandling["Exception Handling"]
        WinDynamoRIO --> CommandReader["Command Reader System"]
    end
    
    subgraph "External Components"
        DynamoRIOProcess["DynamoRIO Process"]
        DebuggedProcess["Debugged Process"]
    end
    
    WinDynamoRIO <--> |"Named Pipe"| DynamoRIOProcess
    DynamoRIOProcess --> DebuggedProcess
    WinDebugger <--> |"Debug API"| DebuggedProcess
    
    BinNavi["BinNavi Core"] --> DebugClient
```

Sources: [debug/client/windynamorio/WinDynamoRioSystem.hpp](), [debug/client/windowscommon/exceptions.h]()

### Core Components

The Debug Client System consists of several interrelated components:

1. **Windows Debugger**: Provides native Windows debugging capabilities using the Windows Debug API
2. **WinDynamoRioSystem**: Implements debugging via the DynamoRIO dynamic binary instrumentation framework
3. **Exception Handling**: Manages and configures responses to various exception types
4. **Command Reader System**: Facilitates communication between BinNavi and the debugged process

```mermaid
classDiagram
    class BaseSystem {
        +readDebugEvents()
        +getRegisterNames()
        +getAddressSize()
        +getDebuggerOptions()
        +startProcess()
        +terminateProcess()
        +setBreakpoint()
        +removeBreakpoint()
        +resumeProcess()
        +readRegisters()
    }
    
    class WinDynamoRioSystem {
        -dr_pipe_: HANDLE
        -pipe_name_: string
        -client_dll_path_: string
        -drrun_path_: string
        -register_names_: vector~RegisterDescription~
        +readDebugEvents()
        +getRegisterNames()
        +getAddressSize()
        +getDebuggerOptions()
        -sendCommandToDr()
        -pingDynamoDll()
    }
    
    class AbstractCommandReader {
        +WaitForCommand()
        +SendResponse()
    }
    
    class WinPipeCommandReader {
        -pipe_: HANDLE
        -in_buf_: vector~char~
        -packet_len_: int
        -buf_pos_: int
        +Connect()
        +Disconnect()
        +WaitForCommand()
        +SendResponse()
    }
    
    class DebugExceptionContainer {
        +list of DebugException
    }
    
    BaseSystem <|-- WinDynamoRioSystem
    AbstractCommandReader <|-- WinPipeCommandReader
    WinDynamoRioSystem --> WinPipeCommandReader : uses
    WinDynamoRioSystem --> DebugExceptionContainer : references
```

Sources: [debug/client/windynamorio/WinDynamoRioSystem.hpp](), [debug/client/windynamorio/AbstractCommandReader.h](), [debug/client/windynamorio/WinPipeCommandReader.cc](), [debug/client/windowscommon/exceptions.h]()

## Windows DynamoRIO Integration

DynamoRIO is a dynamic binary instrumentation framework that allows BinNavi to perform runtime analysis of applications without modifying the executable files. The WinDynamoRioSystem component provides this functionality through a flexible communication protocol.

### Communication Architecture

BinNavi communicates with DynamoRIO through a named pipe mechanism, sending commands in a structured format and receiving responses:

```mermaid
sequenceDiagram
    participant BinNavi as "BinNavi (WinDynamoRioSystem)"
    participant Pipe as "Named Pipe"
    participant DR as "DynamoRIO Client"
    participant Target as "Target Process"
    
    BinNavi->>Pipe: Create Named Pipe
    BinNavi->>BinNavi: Generate random pipe name
    BinNavi->>DR: Launch with target process
    DR->>Pipe: Connect to pipe
    BinNavi->>DR: PING command
    DR->>BinNavi: SUCCESS response
    
    loop Debugging Session
        BinNavi->>DR: Command (ADD_BREAKPOINT, READ_REGISTERS, etc.)
        DR->>Target: Apply command
        DR->>BinNavi: Response
        
        DR->>DR: Monitor target execution
        DR->>BinNavi: Debug events (breakpoints, exceptions, etc.)
    end
    
    BinNavi->>DR: TERMINATE_PROCESS command
    DR->>Target: Terminate
    DR->>BinNavi: SUCCESS response
```

Sources: [debug/client/windynamorio/WinDynamoRioSystem.cpp:225-275](), [debug/client/windynamorio/WinPipeCommandReader.cc:29-47]()

### Key Operations

The WinDynamoRioSystem provides several critical debugging operations:

1. **Process Launch**: Starts a target process under DynamoRIO control
2. **Breakpoint Management**: Sets and removes software breakpoints
3. **Register Access**: Reads and writes CPU registers
4. **Memory Operations**: Inspects memory regions and reads memory data
5. **Debug Event Handling**: Processes events like breakpoints, exceptions, and thread creation/termination

Table: Command Types Supported by WinDynamoRioSystem

| Command | Description | Implementation |
|---------|-------------|----------------|
| PING | Tests connectivity | [WinDynamoRioSystem.cpp:626-635]() |
| ADD_BREAKPOINT | Sets a breakpoint | [WinDynamoRioSystem.cpp:299-329]() |
| REMOVE_BREAKPOINT | Removes a breakpoint | [WinDynamoRioSystem.cpp:331-347]() |
| READ_REGISTERS | Retrieves register values | [WinDynamoRioSystem.cpp:392-414]() |
| WRITE_REGISTERS | Updates register values | [WinDynamoRioSystem.cpp:416-433]() |
| READ_MEMORY | Reads process memory | [WinDynamoRioSystem.cpp:459-479]() |
| LIST_MEMORY | Lists memory regions | [WinDynamoRioSystem.cpp:440-457]() |
| GET_DEBUG_EVENTS | Retrieves pending debug events | [WinDynamoRioSystem.cpp:51-170]() |
| RESUME_FROM_BP | Continues execution after breakpoint | [WinDynamoRioSystem.cpp:355-364]() |
| TERMINATE_PROCESS | Ends the debugged process | [WinDynamoRioSystem.cpp:282-292]() |

Sources: [debug/client/windynamorio/WinDynamoRioSystem.cpp]()

## Exception Handling System

The Exception Handling System is responsible for managing how BinNavi responds to various exception types that occur in the debugged process. It allows for configurable actions for different exception types.

### Exception Types and Actions

The system defines a comprehensive list of Windows exceptions with their corresponding default handling actions:

```mermaid
graph TD
    subgraph "Exception Handling System"
        ExceptionContainer["DebugExceptionContainer"]
        ExceptionHandler["Exception Handler"]
        ExceptionTypes["Exception Types"]
        HandlingActions["Handling Actions"]
    end
    
    ExceptionContainer --> ExceptionTypes
    ExceptionContainer --> HandlingActions
    ExceptionHandler --> ExceptionContainer
    
    subgraph "Exception Types"
        AccessViolation["Access Violation (0xC0000005)"]
        IllegalInstruction["Illegal Instruction (0xC000001D)"]
        DivideByZero["Division by Zero (0xC0000094)"]
        StackOverflow["Stack Overflow (0xC00000FD)"]
        Other["Other Windows Exceptions"]
    end
    
    subgraph "Handling Actions"
        HALT["HALT - Stop Execution"]
        PASS_TO_APP["PASS_TO_APP - Let Application Handle"]
        SKIP_APP_HANDLER["SKIP_APP_HANDLER - Ignore Exception"]
    end
```

Sources: [debug/client/windowscommon/exceptions.cc:21-43](), [debug/client/windynamorio/WinDynamoRioSystem.cpp:507-522]()

BinNavi's exception handling system defines three possible actions for each exception:

1. **HALT**: Stop the execution and notify BinNavi (default for critical exceptions)
2. **PASS_TO_APP**: Forward the exception to the application's exception handler
3. **SKIP_APP_HANDLER**: Silently continue execution, bypassing the application's handler

Table: Default Exception Handling Actions

| Exception | Description | Default Action |
|-----------|-------------|----------------|
| Access violation | Memory access violation | HALT |
| Illegal instruction | Invalid opcode | HALT |
| Privileged instruction | Instruction requiring higher privilege | HALT |
| Integer division by zero | Division by zero | HALT |
| Stack overflow | Stack limit exceeded | HALT |
| Guard page | Memory protection violation | HALT |
| Floating point division by zero | FPU division by zero | HALT |
| Microsoft C++ Exception | C++ exception mechanism | PASS_TO_APP |
| IE Internal Communication | Internet Explorer exception | PASS_TO_APP |
| RPC Exception | Remote procedure call canceled | PASS_TO_APP |

Sources: [debug/client/windowscommon/exceptions.cc:21-43]()

## Command Reader System

The Command Reader System provides the communication infrastructure between BinNavi and the DynamoRIO client. It defines an abstract interface (`AbstractCommandReader`) and a Windows-specific implementation (`WinPipeCommandReader`) that uses named pipes.

```mermaid
classDiagram
    class AbstractCommandReader {
        <<interface>>
        +WaitForCommand()
        +SendResponse()
    }
    
    class WinPipeCommandReader {
        -pipe_: HANDLE
        -packet_len_: int
        -buf_pos_: int
        -in_buf_: vector~char~
        -received_queue_: queue
        -response_queue_: vector
        +Connect(pipe_name)
        +Disconnect()
        +WaitForCommand()
        +SendResponse()
    }
    
    AbstractCommandReader <|-- WinPipeCommandReader
```

Sources: [debug/client/windynamorio/AbstractCommandReader.h](), [debug/client/windynamorio/WinPipeCommandReader.cc]()

### Communication Protocol

The Command Reader system uses a simple protocol for message exchange:

1. **Message Format**:
   - 4-byte length prefix
   - Protocol Buffer serialized message

2. **Command Packet Structure**:
   - Contains multiple commands that can be batched
   - Each command specifies an operation and arguments

3. **Response Packet Structure**:
   - Contains responses corresponding to each command
   - Each response includes a success/error code and operation-specific data

Sources: [debug/client/windynamorio/WinPipeCommandReader.cc:58-137]()

## Debug Events and Handling

The Debug Client System processes various events that occur during debugging. These events are collected through the `readDebugEvents()` method and dispatched to appropriate handlers.

### Event Types

The system handles several types of debug events:

1. **Breakpoint Hit**: When execution reaches a breakpoint
2. **Thread Events**: Thread creation and termination
3. **Module Events**: Module loading and unloading
4. **Process Events**: Process start and exit
5. **Exception Events**: When exceptions occur in the debugged process

```mermaid
flowchart TD
    subgraph "Debug Events Flow"
        ReadEvents["readDebugEvents()"]
        EventProcessing["Event Processing"]
        BreakpointEvent["Breakpoint Hit Event"]
        ThreadEvent["Thread Event"]
        ModuleEvent["Module Event"]
        ProcessEvent["Process Event"]
        ExceptionEvent["Exception Event"]
        
        EventCallback["Callback to BinNavi UI"]
    end
    
    ReadEvents --> |"GET_DEBUG_EVENTS command"| EventProcessing
    EventProcessing --> BreakpointEvent
    EventProcessing --> ThreadEvent
    EventProcessing --> ModuleEvent
    EventProcessing --> ProcessEvent
    EventProcessing --> ExceptionEvent
    
    BreakpointEvent --> |"breakpointHit()"| EventCallback
    ThreadEvent --> |"threadCreated()/threadExit()"| EventCallback
    ModuleEvent --> |"moduleLoaded()/moduleUnloaded()"| EventCallback
    ProcessEvent --> |"processStart()/processExit()"| EventCallback
    ExceptionEvent --> |"exceptionRaised()"| EventCallback
```

Sources: [debug/client/windynamorio/WinDynamoRioSystem.cpp:51-170]()

## Capabilities and Limitations

The Debug Client System provides extensive debugging capabilities, but also has some limitations.

### Capabilities

- **Process Control**: Start, terminate processes
- **Breakpoint Management**: Set and remove software breakpoints
- **Register Access**: Read and modify CPU registers
- **Memory Inspection**: View memory regions and read memory data
- **Exception Handling**: Configure responses to various exception types
- **Multi-threading Support**: Track thread creation and termination

### Limitations

- **No Attach Support**: Cannot attach to already running processes ([WinDynamoRioSystem.cpp:207-209]())
- **No Detach Support**: Cannot detach from a debugged process ([WinDynamoRioSystem.cpp:278-280]())
- **Limited Thread Control**: Individual thread suspend/resume operations not implemented ([WinDynamoRioSystem.cpp:366-372]())
- **No Single Step Support**: Single-stepping is not implemented ([WinDynamoRioSystem.cpp:349-353]())
- **No Memory Writing**: Cannot write to process memory ([WinDynamoRioSystem.cpp:481-484]())

Sources: [debug/client/windynamorio/WinDynamoRioSystem.cpp]()

## Integration with DynamoRIO

The Debug Client System leverages DynamoRIO for powerful dynamic binary instrumentation capabilities. DynamoRIO runs as a separate process that controls the target application, providing BinNavi with enhanced debugging features.

### Launch Process

When starting a debugging session with DynamoRIO:

1. BinNavi creates a named pipe with a random name
2. It launches DynamoRIO (`drrun.exe`) with the BinNavi client DLL
3. The named pipe name is passed as an argument to establish communication
4. The target application is launched under DynamoRIO control
5. BinNavi pings the DynamoRIO client to verify connection

Sources: [debug/client/windynamorio/WinDynamoRioSystem.cpp:211-276]()

## Summary

The Debug Client System provides BinNavi with the ability to dynamically analyze binary code through debugging. Its integration with DynamoRIO offers advanced instrumentation capabilities beyond traditional debugging, allowing for detailed runtime analysis of applications without modifying the original executables.

The system's modular design with separate components for exception handling, command reading, and DynamoRIO integration provides a flexible framework for debugging operations. While it has some limitations, particularly around attaching to processes and memory writing, it supports the core functionality required for BinNavi's dynamic analysis capabilities.

For information about the Windows-specific debugging functionality, see [Windows Debugging](#7.1). For more details about the DynamoRIO integration, see [DynamoRIO Integration](#7.2).

---

