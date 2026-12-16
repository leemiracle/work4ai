<!-- source: DeepWiki mcp.deepwiki.com · repo rr-debugger/rr · page 5 Debugging Interface · fetched 2026-11-16 -->

# Debugging Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/GdbServer.cc](src/GdbServer.cc)
- [src/GdbServer.h](src/GdbServer.h)
- [src/GdbServerConnection.cc](src/GdbServerConnection.cc)
- [src/GdbServerConnection.h](src/GdbServerConnection.h)
- [src/GdbServerRegister.h](src/GdbServerRegister.h)
- [src/ReplayCommand.cc](src/ReplayCommand.cc)
- [src/ReplayTimeline.cc](src/ReplayTimeline.cc)
- [src/ReplayTimeline.h](src/ReplayTimeline.h)
- [src/TargetDescription.cc](src/TargetDescription.cc)
- [src/TargetDescription.h](src/TargetDescription.h)

</details>



This page documents the GDB debugging interface in rr, which enables powerful interactive debugging of recorded program executions. It explains how rr integrates with debuggers like GDB and LLDB through a GDB-compatible remote protocol server, how this server interacts with rr's replay system, and how advanced features like reverse execution are implemented.

For information about the command line interface for starting debugging sessions, see [Commands Interface](#5.2).

## Overview of the Debugging Architecture

The debugging interface in rr is built around the GDB remote protocol. When you replay a trace with debugging enabled, rr starts a GdbServer that establishes a connection with a debugger client (typically GDB or LLDB). The GdbServer acts as a bridge between the debugger and rr's replay system, translating debugger commands into operations on the replay timeline.

```mermaid
flowchart TD
    subgraph "Debugger Process"
        GDB["GDB/LLDB Client"]
    end
    
    subgraph "rr Process"
        GdbServer["GdbServer"]
        GdbServerConnection["GdbServerConnection"]
        ReplayTimeline["ReplayTimeline"]
        ReplaySession["ReplaySession"]
        
        GdbServer --> GdbServerConnection
        GdbServer --> ReplayTimeline
        ReplayTimeline --> ReplaySession
    end
    
    GDB <-->|"GDB Remote Protocol"| GdbServerConnection
```

At a high level, the debugging interface works as follows:

1. rr's `replay` command initializes a ReplaySession to replay the recorded execution
2. A GdbServer is created to control this session and expose it to a debugger
3. The GdbServer awaits a connection from a debugger client
4. Once connected, the debugger can control execution, set breakpoints, examine memory, etc.
5. The GdbServer translates these requests into operations on the ReplayTimeline
6. The ReplayTimeline manages navigating through the recorded execution

Sources: [src/GdbServer.h:25-323](), [src/ReplayCommand.cc:28-83]()

## Core Components

### GdbServer

The GdbServer class is the central component of the debugging interface. It:

1. Manages the connection with the debugger client
2. Processes debugging requests
3. Controls the ReplayTimeline to navigate the execution history
4. Implements breakpoints and watchpoints
5. Provides access to process memory and registers

```mermaid
classDiagram
    class GdbServer {
        +GdbServerConnection dbg
        +ReplayTimeline* timeline_
        +process_debugger_requests()
        +dispatch_debugger_request()
        +maybe_notify_stop()
        +add_breakpoint()
        +remove_breakpoint()
        +add_watchpoint()
        +remove_watchpoint()
    }
    
    class GdbServerConnection {
        +get_request()
        +notify_stop()
        +reply_get_regs()
        +reply_get_mem()
        +write_packet()
    }
    
    class ReplayTimeline {
        +current_session()
        +mark()
        +seek_to_mark()
        +replay_step_forward()
        +reverse_continue()
        +reverse_singlestep()
    }
    
    GdbServer --> "1" GdbServerConnection : uses
    GdbServer --> "1" ReplayTimeline : controls
```

Sources: [src/GdbServer.h:25-323](), [src/GdbServer.cc:65-157]()

### GdbServerConnection

The GdbServerConnection class handles the low-level details of the GDB remote protocol:

1. Establishes socket connections with the debugger client
2. Parses incoming request packets from the debugger
3. Formats response packets to send back to the debugger
4. Implements the GDB remote protocol command set

The connection maintains a socket with the debugger and handles the binary protocol encoding/decoding required by the GDB remote protocol.

Sources: [src/GdbServerConnection.h:39-596](), [src/GdbServerConnection.cc:62-151]()

### GdbRequest and Response Mechanism

Communication between the debugger and rr follows a request-response pattern:

```mermaid
sequenceDiagram
    participant GDB as GDB Client
    participant Conn as GdbServerConnection
    participant Server as GdbServer
    participant Timeline as ReplayTimeline
    
    GDB->>Conn: Send request packet
    Conn->>Conn: Parse packet into GdbRequest
    Conn->>Server: get_request()
    Server->>Server: process_debugger_requests()
    
    alt Memory request
        Server->>Timeline: Read memory
        Timeline-->>Server: Memory data
        Server->>Conn: reply_get_mem()
    else Register request
        Server->>Timeline: Get registers
        Timeline-->>Server: Register values
        Server->>Conn: reply_get_regs()
    else Continue request
        Server->>Timeline: replay_step_forward()
        Timeline-->>Server: Break status
        Server->>Conn: notify_stop()
    end
    
    Conn->>GDB: Send response packet
```

The `GdbRequest` class encapsulates the different types of requests that can come from the debugger, including:

- Memory access requests (read/write)
- Register access requests (read/write)
- Execution control (continue, step, etc.)
- Breakpoint and watchpoint management
- Miscellaneous information queries

Sources: [src/GdbServerConnection.h:99-457](), [src/GdbServer.cc:312-848]()

## Execution Control and Navigation

### ReplayTimeline Interface

The ReplayTimeline is a key abstraction that provides navigation capabilities over the recording. It allows:

1. Moving to specific points in the recorded execution
2. Creating and restoring checkpoints
3. Setting breakpoints and watchpoints
4. Stepping forward and backward through the execution

The ReplayTimeline maintains a collection of "marks" which represent specific states in the execution that can be navigated to. Some marks have associated checkpoints for efficient navigation.

```mermaid
flowchart TD
    subgraph "Timeline Navigation"
        GdbServer["GdbServer"]
        Timeline["ReplayTimeline"]
        
        GdbServer -->|"seek_to_mark()"| Timeline
        GdbServer -->|"replay_step_forward()"| Timeline
        GdbServer -->|"reverse_continue()"| Timeline
        GdbServer -->|"add_breakpoint()"| Timeline
        GdbServer -->|"add_watchpoint()"| Timeline
    
        subgraph "Marks and Checkpoints"
            M1["Mark A"]
            M2["Mark B (Checkpoint)"]
            M3["Mark C"]
            M4["Mark D (Checkpoint)"]
            M5["Mark E"]
        
            M1 --- M2
            M2 --- M3
            M3 --- M4
            M4 --- M5
        end
        
        Timeline --- M1
    end
```

Sources: [src/ReplayTimeline.h:28-510](), [src/ReplayTimeline.cc:80-141]()

### Breakpoints and Watchpoints

The debugging interface maps GDB breakpoints and watchpoints to the ReplayTimeline API. When a debugger sets a breakpoint, GdbServer:

1. Translates the breakpoint request into a ReplayTimeline breakpoint
2. When continuing execution, checks if the breakpoint is hit
3. Notifies the debugger when a breakpoint is triggered

Breakpoints are implemented in the ReplayTimeline by setting a hardware breakpoint in the current replay session. When a breakpoint triggers, execution stops and control returns to the GdbServer, which then notifies the debugger.

Watchpoints work similarly but monitor memory locations for changes instead of instruction addresses.

Sources: [src/GdbServer.cc:668-746](), [src/ReplayTimeline.cc:628-727]()

## Reverse Execution

One of rr's most powerful features exposed through the debugging interface is reverse execution. This allows stepping backward through the program's execution history.

```mermaid
flowchart LR
    subgraph "Forward Execution"
        RunFwd["RUN_CONTINUE"]
        StepFwd["RUN_SINGLESTEP"]
    end
    
    subgraph "Reverse Execution"
        RunRev["reverse_continue()"]
        StepRev["reverse_singlestep()"]
    end
    
    GDB["GDB Client"] -->|"continue"| RunFwd
    GDB -->|"step"| StepFwd
    GDB -->|"reverse-continue"| RunRev
    GDB -->|"reverse-step"| StepRev
    
    RunRev -->|"1. Find earlier mark"| ReplayTimeline
    RunRev -->|"2. Restore session"| ReplayTimeline
    RunRev -->|"3. Replay forward"| ReplayTimeline
    StepRev -->|"Similar but single step"| ReplayTimeline
```

Reverse execution works by:

1. Finding a mark earlier in the timeline than the current position
2. Restoring the replay session to that mark
3. Replaying forward until just before the target position
4. Reporting the stop to the debugger

For efficiency, the ReplayTimeline maintains a set of checkpoints that allow quickly jumping to earlier states without replaying from the beginning.

Sources: [src/ReplayTimeline.cc:211-254](), [src/ReplayTimeline.cc:397-459]()

## Diversion Sessions

The debugging interface supports "diversion sessions" which are used to evaluate expressions in the debugger without affecting the main replay session. When a debugger needs to execute code (e.g., for an expression evaluation), rr:

1. Creates a cloned "diversion" of the current replay session
2. Allows limited execution in this diversion
3. Captures the results to send back to the debugger
4. Discards the diversion session when done

This allows evaluating expressions without altering the position in the main replay session.

```mermaid
flowchart TD
    GDB["GDB"] -->|"Evaluate expression"| GdbServer
    
    subgraph "rr"
        GdbServer
        ReplayTimeline
        
        subgraph "Main Replay Session"
            Task1["Task"]
            Memory1["Memory"]
        end
        
        subgraph "Diversion Session"
            Task2["Task Copy"]
            Memory2["Memory Copy"]
        end
        
        GdbServer -->|"Create"| DiversionSession["Diversion Session"]
        GdbServer -->|"Execute code"| DiversionSession
        GdbServer -->|"Get result"| DiversionSession
        GdbServer -->|"Discard"| DiversionSession
        
        ReplayTimeline -->|"Clone"| DiversionSession
    end
```

Sources: [src/GdbServer.cc:869-976]()

## Target Description

The debugging interface provides information about the target architecture to GDB through target descriptions. These descriptions inform GDB about:

1. Available registers
2. Register sizes and types
3. Special features of the target architecture (e.g., AVX support)

Target descriptions are XML documents that follow the GDB target description format. The TargetDescription class generates these descriptions based on the target architecture and CPU features.

| Component | Purpose |
|-----------|---------|
| TargetDescription | Generates XML descriptions of the target for GDB |
| GdbServerRegister | Defines register mappings between rr and GDB |
| CPU feature flags | Indicate available CPU extensions (AVX, etc.) |

Sources: [src/TargetDescription.h:14-34](), [src/TargetDescription.cc:12-139](), [src/GdbServerRegister.h:11-324]()

## Request Processing Flow

The core of the debugging interface is the request processing loop in GdbServer:

```mermaid
flowchart TD
    Start["Start debugging session"] --> AwaitConnection["Await debugger connection"]
    AwaitConnection --> ProcessRequests["Process debugger requests"]
    
    ProcessRequests --> GetRequest["Get request from debugger"]
    GetRequest --> IsResume{"Is resume request?"}
    
    IsResume -->|"Yes"| ResumeExecution["Resume execution"]
    ResumeExecution --> CheckBreak["Check for breaks"]
    CheckBreak --> NotifyStop["Notify debugger of stop"]
    NotifyStop --> ProcessRequests
    
    IsResume -->|"No"| DispatchRequest["Dispatch request by type"]
    
    DispatchRequest --> MemReq["Memory request"]
    DispatchRequest --> RegReq["Register request"]
    DispatchRequest --> BreakpointReq["Breakpoint request"]
    DispatchRequest --> OtherReq["Other request"]
    
    MemReq --> HandleReq["Handle request"]
    RegReq --> HandleReq
    BreakpointReq --> HandleReq
    OtherReq --> HandleReq
    
    HandleReq --> SendResponse["Send response to debugger"]
    SendResponse --> ProcessRequests
    
    ProcessRequests --> IsDetach{"Is detach request?"}
    IsDetach -->|"Yes"| End["End debugging session"]
    IsDetach -->|"No"| ProcessRequests
```

The key methods in this flow are:
- `process_debugger_requests()`: The main loop processing requests
- `dispatch_debugger_request()`: Handles non-resume requests
- `debug_one_step()`: Handles resume requests
- `maybe_notify_stop()`: Notifies the debugger when execution stops

Sources: [src/GdbServer.cc:312-848](), [src/GdbServer.cc:113-305]()

## GDB Remote Protocol Support

The debugging interface implements the GDB remote protocol, which is a binary protocol for communicating between GDB and a remote target. The `GdbServerConnection` class handles the protocol details:

| Feature | Description |
|---------|-------------|
| Packet encoding/decoding | Parses binary packets from GDB and formats responses |
| Register access | Allows reading and writing target registers |
| Memory access | Allows examining and modifying target memory |
| Execution control | Supports continue, step, etc. commands |
| Breakpoints | Supports software and hardware breakpoints |
| Watchpoints | Supports read, write, and access watchpoints |
| Thread control | Allows selecting and querying threads |
| Extended features | Supports QStartNoAckMode, qXfer, etc. |

The protocol is implemented according to the GDB Remote Protocol specification, ensuring compatibility with GDB and other debuggers that support this protocol, like LLDB.

Sources: [src/GdbServerConnection.cc:119-201](), [src/GdbServerConnection.cc:348-410]()

## Integration with ReplayCommand

The debugging interface is usually initiated through the `replay` command in rr. The `ReplayCommand` class:

1. Parses command-line options related to debugging
2. Sets up the ReplaySession with appropriate settings
3. Creates and configures the GdbServer
4. Optionally launches a debugger client like GDB

Common command-line options for debugging include:
- `-g/--goto`: Start debugging at a specific event
- `-s/--dbgport`: Specify a port for the GDB server
- `-d/--debugger`: Specify the debugger executable to use

Sources: [src/ReplayCommand.cc:28-83](), [src/ReplayCommand.cc:490-606]()

---

