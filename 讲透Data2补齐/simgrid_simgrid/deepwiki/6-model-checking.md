<!-- source: DeepWiki mcp.deepwiki.com · repo simgrid/simgrid · page 6 Model Checking · fetched 2026-11-22 -->

# Model Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mc/api/ActorState.hpp](src/mc/api/ActorState.hpp)
- [src/mc/api/ClockVector.cpp](src/mc/api/ClockVector.cpp)
- [src/mc/api/ClockVector.hpp](src/mc/api/ClockVector.hpp)
- [src/mc/api/RemoteApp.cpp](src/mc/api/RemoteApp.cpp)
- [src/mc/api/RemoteApp.hpp](src/mc/api/RemoteApp.hpp)
- [src/mc/api/states/SoftLockedState.hpp](src/mc/api/states/SoftLockedState.hpp)
- [src/mc/explo/CommunicationDeterminismChecker.cpp](src/mc/explo/CommunicationDeterminismChecker.cpp)
- [src/mc/explo/DFSExplorer.cpp](src/mc/explo/DFSExplorer.cpp)
- [src/mc/explo/DFSExplorer.hpp](src/mc/explo/DFSExplorer.hpp)
- [src/mc/explo/Exploration.cpp](src/mc/explo/Exploration.cpp)
- [src/mc/explo/Exploration.hpp](src/mc/explo/Exploration.hpp)
- [src/mc/explo/odpor/ClockVector_test.cpp](src/mc/explo/odpor/ClockVector_test.cpp)
- [src/mc/explo/odpor/Execution.cpp](src/mc/explo/odpor/Execution.cpp)
- [src/mc/explo/odpor/Execution.hpp](src/mc/explo/odpor/Execution.hpp)
- [src/mc/explo/odpor/Execution_test.cpp](src/mc/explo/odpor/Execution_test.cpp)
- [src/mc/explo/odpor/WakeupTree.cpp](src/mc/explo/odpor/WakeupTree.cpp)
- [src/mc/explo/odpor/WakeupTree.hpp](src/mc/explo/odpor/WakeupTree.hpp)
- [src/mc/explo/odpor/WakeupTree_test.cpp](src/mc/explo/odpor/WakeupTree_test.cpp)
- [src/mc/explo/odpor/odpor_forward.hpp](src/mc/explo/odpor/odpor_forward.hpp)
- [src/mc/explo/simgrid_mc.cpp](src/mc/explo/simgrid_mc.cpp)
- [src/mc/mc_config.cpp](src/mc/mc_config.cpp)
- [src/mc/mc_config.hpp](src/mc/mc_config.hpp)
- [src/mc/remote/AppSide.cpp](src/mc/remote/AppSide.cpp)
- [src/mc/remote/AppSide.hpp](src/mc/remote/AppSide.hpp)
- [src/mc/remote/Channel.cpp](src/mc/remote/Channel.cpp)
- [src/mc/remote/Channel.hpp](src/mc/remote/Channel.hpp)
- [src/mc/remote/CheckerSide.cpp](src/mc/remote/CheckerSide.cpp)
- [src/mc/remote/CheckerSide.hpp](src/mc/remote/CheckerSide.hpp)
- [src/mc/remote/mc_protocol.h](src/mc/remote/mc_protocol.h)

</details>



Model checking in SimGrid provides a powerful verification mechanism for distributed applications by systematically exploring all possible execution paths. Unlike traditional testing that verifies the behavior of a program for specific inputs, model checking exhaustively examines the entire state space to detect issues such as deadlocks, assertion violations, and non-deterministic behaviors. This page describes the architecture, components, and usage of SimGrid's model checking capabilities.

For information about running MPI simulations specifically, see [MPI Simulation (SMPI)](#5).

## Architecture Overview

SimGrid's model checking system follows a client-server architecture where the model checker (server) controls the execution of the application being verified (client). This separation enables the checker to manipulate and explore different execution paths of the application.

```mermaid
graph TD
    subgraph "Checker Side (Server)"
        Exploration["Exploration Algorithm<br>(DFS, BeFS)"]
        Reduction["Reduction Algorithms<br>(DPOR, ODPOR, etc.)"]
        RemoteApp["RemoteApp"]
        CheckerSide["CheckerSide"]
    end
    
    subgraph "Application Side (Client)"
        AppSide["AppSide"]
        Actors["Actors"]
        Simcalls["Simcalls"]
    end
    
    Channel["Communication Channel"]
    
    Exploration --> Reduction
    Exploration --> RemoteApp
    RemoteApp --> CheckerSide
    CheckerSide <--> Channel
    Channel <--> AppSide
    AppSide --> Actors
    Actors --> Simcalls
```

Sources: [src/mc/remote/CheckerSide.cpp](), [src/mc/remote/AppSide.cpp](), [src/mc/remote/Channel.cpp](), [src/mc/explo/Exploration.cpp]()

### Process Separation

The model checker operates as two separate processes:

1. **Checker Process**: Responsible for exploring the state space and making decisions about which paths to explore.
2. **Application Process**: The application being verified, which executes transitions as directed by the checker.

The checker process launches and controls the application process, communicating with it via a socket-based protocol to direct its execution and collect state information.

#### Communication Protocol

The checker and application communicate through a message-passing protocol defined in [src/mc/remote/mc_protocol.h](). Key message types include:

| Message Type | Direction | Purpose |
|--------------|-----------|---------|
| SIMCALL_EXECUTE | Checker → App | Instructs the application to execute a specific actor transition |
| SIMCALL_EXECUTE_REPLY | App → Checker | Informs the checker about the executed transition |
| DEADLOCK_CHECK | Checker → App | Asks the application to check for deadlock |
| ACTORS_STATUS | Checker → App | Requests the status of all actors |
| ASSERTION_FAILED | App → Checker | Notifies the checker of an assertion failure |
| FORK | Checker → App | Requests the application to fork a new process |
| WAITING | App → Checker | Indicates the application is waiting for instructions |

Sources: [src/mc/remote/mc_protocol.h](), [src/mc/remote/Channel.cpp:95-170](), [src/mc/remote/AppSide.cpp:81-169]()

### Key Components

```mermaid
classDiagram
    class Exploration {
        <<abstract>>
        +run()
        +get_record_trace()
        +log_state()
        +check_deadlock()
        +backtrack_to_state()
    }
    
    class DFSExplorer {
        -reduction_algo_
        -reduction_mode_
        +run()
        +explore()
        +step_exploration()
    }
    
    class RemoteApp {
        -checker_side_
        -application_factory_
        +get_actors_status()
        +check_deadlock()
        +handle_simcall()
        +replay_sequence()
    }
    
    class CheckerSide {
        -channel_
        -pid_
        +handle_simcall()
        +clone()
        +go_one_way()
    }
    
    class AppSide {
        -channel_
        +handle_messages()
        +main_loop()
    }
    
    class Channel {
        -socket_
        -buffer_in_
        -buffer_out_
        +send()
        +receive()
        +pack()
        +unpack()
    }
    
    class State {
        <<abstract>>
        -num_
        -parent_state_
        +get_actor_count()
        +execute_next()
    }
    
    class Reduction {
        <<abstract>>
        +state_create()
        +races_computation()
        +next_to_explore()
    }
    
    Exploration --> RemoteApp
    DFSExplorer --|> Exploration
    DFSExplorer --> Reduction
    RemoteApp --> CheckerSide
    CheckerSide --> Channel
    AppSide --> Channel
    Exploration ..> State
```

Sources: [src/mc/explo/Exploration.hpp](), [src/mc/explo/DFSExplorer.hpp](), [src/mc/api/RemoteApp.hpp](), [src/mc/remote/CheckerSide.hpp](), [src/mc/remote/AppSide.hpp](), [src/mc/remote/Channel.hpp]()

## Exploration Process

Model checking in SimGrid explores the state space of the application by systematically executing different transitions (actor operations) and checking for property violations. The exploration process consists of the following steps:

1. **Initialization**: The model checker launches the application in a separate process
2. **State Space Exploration**: The checker systematically explores possible execution paths
3. **Property Verification**: Checks for deadlocks, assertion violations, and other properties during exploration
4. **Results Reporting**: Reports violations and generates counter-examples when issues are found

```mermaid
sequenceDiagram
    participant Exploration as Exploration Algorithm
    participant RemoteApp as Remote App
    participant CheckerSide as Checker Side
    participant Channel as Channel
    participant AppSide as App Side
    
    Exploration->>RemoteApp: handle_simcall(aid, times_considered)
    RemoteApp->>CheckerSide: handle_simcall(aid, times_considered)
    CheckerSide->>Channel: send(SIMCALL_EXECUTE)
    Channel->>AppSide: receive(SIMCALL_EXECUTE)
    AppSide->>AppSide: actor->simcall_handle()
    AppSide->>Channel: send(WAITING)
    Channel->>CheckerSide: receive(WAITING)
    AppSide->>Channel: send(SIMCALL_EXECUTE_REPLY)
    Channel->>CheckerSide: receive(SIMCALL_EXECUTE_REPLY)
    CheckerSide-->>RemoteApp: Return Transition
    RemoteApp-->>Exploration: Return Transition
    
    Exploration->>Exploration: explore()
    Exploration->>RemoteApp: check_deadlock()
    RemoteApp->>CheckerSide: send(DEADLOCK_CHECK)
    CheckerSide->>Channel: send(DEADLOCK_CHECK)
    Channel->>AppSide: receive(DEADLOCK_CHECK)
    AppSide->>AppSide: check for deadlock
    AppSide->>Channel: send(DEADLOCK_CHECK_REPLY)
    Channel->>CheckerSide: receive(DEADLOCK_CHECK_REPLY)
    CheckerSide-->>RemoteApp: Return result
    RemoteApp-->>Exploration: Return result
```

Sources: [src/mc/explo/DFSExplorer.cpp:63-213](), [src/mc/remote/CheckerSide.cpp:222-250](), [src/mc/remote/AppSide.cpp:81-99]()

### State Space Management

The model checker represents the state space as a directed graph where:
- **Nodes** are application states (represented by the `State` class)
- **Edges** are transitions between states (changes in the application state due to actor operations)

To handle the potentially large state space, SimGrid uses various optimization techniques:

1. **State Caching**: Periodically saves complete application state snapshots to avoid repeatedly replaying long execution sequences
2. **Backtracking**: Ability to revert to previous states through checkpoints or replaying from the initial state
3. **Sleep Sets and Done Sets**: Used by reduction algorithms to avoid exploring redundant paths

Sources: [src/mc/explo/DFSExplorer.cpp:146-169](), [src/mc/explo/Exploration.cpp:94-304]()

## Reduction Techniques

Due to the state explosion problem, exhaustive exploration of all possible interleavings is often infeasible. SimGrid implements several state-space reduction techniques to address this challenge:

```mermaid
graph TD
    NoReduction["NoReduction"]
    DPOR["DPOR<br>(Dynamic Partial Order Reduction)"]
    SDPOR["SDPOR<br>(Source DPOR)"]
    ODPOR["ODPOR<br>(Optimal DPOR)"]
    BeFSODPOR["BeFSODPOR<br>(Best-First ODPOR)"]
    
    NoReduction --> DPOR
    DPOR --> SDPOR
    SDPOR --> ODPOR
    ODPOR --> BeFSODPOR
```

Sources: [src/mc/explo/DFSExplorer.cpp:239-270](), [src/mc/mc_config.cpp:53-59](), [src/mc/mc_config.cpp:160-176]()

### DPOR (Dynamic Partial Order Reduction)

DPOR reduces the state space by identifying transitions that can be safely reordered without affecting the final outcome. It leverages dependency analysis between operations to avoid exploring unnecessary interleavings.

Key DPOR components:
- **Clock Vectors**: Track happens-before relations between events
- **Race Detection**: Identifies conflicting transitions that could lead to different outcomes
- **Backtrack Sets**: Tracks which actors need to be explored from each state

Sources: [src/mc/explo/odpor/Execution.cpp:77-181](), [src/mc/api/ClockVector.hpp]()

### ODPOR (Optimal DPOR)

ODPOR improves upon DPOR by ensuring that each Mazurkiewicz trace (a unique interleaving class) is explored exactly once. It uses:

- **Wakeup Trees**: Data structure for tracking execution sequences that need to be explored
- **Reversible Races**: Identifies races that can be reversed to explore new behaviors
- **Source Sets**: Computes the minimal set of transitions needed to explore from a given state

ODPOR reduces redundancy by only exploring one interleaving from each equivalence class of interleavings.

```mermaid
classDiagram
    class Execution {
        -contents_
        -skip_list_
        +push_transition()
        +remove_last_event()
        +happens_before()
        +get_racing_events_of()
    }
    
    class Event {
        -contents_
        -race_considered_
        +get_transition()
        +get_clock_vector()
    }
    
    class ClockVector {
        -contents_
        +max()
        +operator[]()
    }
    
    class WakeupTree {
        -root_
        +insert()
        +get_min_single_process_actor()
    }
    
    class WakeupTreeNode {
        -parent_
        -children_
        -action_
        -sequence_
        +add_child()
        +is_leaf()
    }
    
    Execution --> Event
    Event --> ClockVector
    WakeupTree --> WakeupTreeNode
```

Sources: [src/mc/explo/odpor/Execution.hpp](), [src/mc/explo/odpor/WakeupTree.hpp](), [src/mc/explo/odpor/Execution.cpp:295-396](), [src/mc/explo/odpor/WakeupTree.cpp:129-197]()

## Exploration Algorithms

SimGrid supports different algorithms for exploring the state space:

### DFS (Depth-First Search)

The default exploration algorithm that traverses the state space in depth-first order. It explores each path to its maximum depth before backtracking to explore alternative paths.

Key characteristics:
- Memory-efficient as it only needs to store the current execution path
- Can find deep errors quickly
- Works well with partial order reduction techniques
- Implemented in the `DFSExplorer` class

Sources: [src/mc/explo/DFSExplorer.cpp:183-213](), [src/mc/explo/DFSExplorer.hpp]()

### BeFS (Best-First Search)

An alternative exploration algorithm that prioritizes states based on heuristics. It allows for guided exploration strategies that can focus on more "interesting" parts of the state space.

Key characteristics:
- More flexible than DFS for integrating search strategies
- Can be configured with different heuristics
- Supports exploration strategies via the `--cfg=model-check/strategy` option

Sources: [src/mc/mc_config.cpp:79-86](), [src/mc/explo/simgrid_mc.cpp:65-70]()

## Verification Capabilities

SimGrid's model checker can detect various types of issues in distributed applications:

### Deadlock Detection

The model checker automatically detects deadlocks by checking if there are any enabled actors in the system. When no actor can make progress but the application has not terminated, a deadlock is reported.

Sources: [src/mc/remote/AppSide.cpp:81-99](), [src/mc/explo/Exploration.cpp:217-239]()

### Assertion Violations

Applications can use the `MC_assert()` macro to specify properties that must hold. When an assertion fails, the model checker reports the violation and provides a counter-example execution trace.

Sources: [src/mc/remote/AppSide.cpp:519-524](), [src/mc/explo/Exploration.cpp:186-216]()

### Communication Determinism

SimGrid can verify communication determinism properties:
- **Send-determinism**: Checks if the same processes always send the same messages in the same order
- **Receive-determinism**: Checks if the same processes always receive the same messages in the same order

This is useful for verifying the correctness of parallel applications like MPI programs.

Sources: [src/mc/explo/CommunicationDeterminismChecker.cpp](), [src/mc/mc_config.cpp:96-105]()

## Configuration and Usage

SimGrid's model checking capabilities can be configured using command-line options:

### Basic Usage

To run the model checker on an application:

```
simgrid-mc ./my_application [application_args]
```

### Key Configuration Options

| Option | Description | Default |
|--------|-------------|---------|
| `--cfg=model-check/reduction:mode` | Reduction algorithm (none, dpor, sdpor, odpor) | dpor |
| `--cfg=model-check/exploration-algo:algo` | Exploration algorithm (DFS, BeFS) | DFS |
| `--cfg=model-check/max-depth:N` | Maximum exploration depth | 1000 |
| `--cfg=model-check/max-errors:N` | Maximum number of errors before stopping | 0 |
| `--cfg=model-check/replay:path` | Replay a specific execution path | (empty) |
| `--cfg=model-check/communications-determinism` | Enable communications determinism checking | false |
| `--cfg=model-check/send-determinism` | Enable send-determinism checking | false |
| `--cfg=model-check/timeout-soft:N` | Soft timeout in seconds | -1 |

Sources: [src/mc/mc_config.cpp:34-152](), [src/mc/mc_config.hpp:21-40]()

## Advanced Features

### Critical Transition Identification

When an error is detected, SimGrid can automatically identify the critical transition that leads to the error. This helps developers understand the root cause of issues.

Sources: [src/mc/explo/Exploration.cpp:135-169]()

### Execution Replay

The model checker can replay specific execution traces to reproduce issues:

```
./my_application --cfg=model-check/replay:"1;2;1;3"
```

This feature is useful for debugging issues found by the model checker without running the full exploration again.

Sources: [src/mc/remote/AppSide.cpp:136-169](), [src/mc/mc_config.cpp:34-46]()

### Parallel Exploration

SimGrid supports experimental parallel exploration of the state space, where multiple instances explore different parts concurrently.

Sources: [src/mc/explo/simgrid_mc.cpp:67-68]()

## Implementation Details

### State Representation

States in the model checker represent the complete state of the application at a specific point in time. They contain:

- The status of all actors (enabled/disabled)
- The set of transitions that have been explored
- References to the parent state and incoming transition

Sources: [src/mc/api/ActorState.hpp]()

### Transition System

Transitions represent actions taken by actors:

- **Type**: The kind of action (communication, execution, etc.)
- **Actor ID**: The actor performing the action
- **Times Considered**: How many times this transition has been explored with different outcomes

Sources: [src/mc/transition/Transition.hpp]()

### Clock Vectors

Clock vectors track happens-before relationships between events in the execution:

- Each actor has its own component in the vector
- Vector values are updated during execution based on dependencies between transitions
- Used to identify concurrent events and potential races

Sources: [src/mc/api/ClockVector.hpp](), [src/mc/api/ClockVector.cpp]()

## Limitations

- The model checker relies on process forking, which can be resource-intensive
- The state space can grow exponentially with the number of actors and transitions
- Some operations are not fully supported in model checking mode (e.g., some SimGrid configurations)

Sources: [src/mc/remote/CheckerSide.cpp:304-317](), [src/mc/mc_config.cpp:140-146]()

---

