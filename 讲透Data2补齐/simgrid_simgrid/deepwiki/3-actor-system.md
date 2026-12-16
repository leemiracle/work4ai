<!-- source: DeepWiki mcp.deepwiki.com · repo simgrid/simgrid · page 3 Actor System · fetched 2026-11-22 -->

# Actor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/simgrid/actor.h](include/simgrid/actor.h)
- [include/simgrid/engine.h](include/simgrid/engine.h)
- [include/simgrid/host.h](include/simgrid/host.h)
- [include/simgrid/s4u/Actor.hpp](include/simgrid/s4u/Actor.hpp)
- [include/simgrid/s4u/Engine.hpp](include/simgrid/s4u/Engine.hpp)
- [include/simgrid/simix.hpp](include/simgrid/simix.hpp)
- [include/xbt/system_error.hpp](include/xbt/system_error.hpp)
- [src/kernel/EngineImpl.cpp](src/kernel/EngineImpl.cpp)
- [src/kernel/EngineImpl.hpp](src/kernel/EngineImpl.hpp)
- [src/kernel/actor/ActorImpl.cpp](src/kernel/actor/ActorImpl.cpp)
- [src/kernel/actor/ActorImpl.hpp](src/kernel/actor/ActorImpl.hpp)
- [src/mc/mc_base.cpp](src/mc/mc_base.cpp)
- [src/mc/mc_forward.hpp](src/mc/mc_forward.hpp)
- [src/mc/mc_global.cpp](src/mc/mc_global.cpp)
- [src/mc/mc_record.cpp](src/mc/mc_record.cpp)
- [src/mc/xbt_intrusiveptr.hpp](src/mc/xbt_intrusiveptr.hpp)
- [src/s4u/s4u_Actor.cpp](src/s4u/s4u_Actor.cpp)
- [src/s4u/s4u_Engine.cpp](src/s4u/s4u_Engine.cpp)

</details>



The SimGrid Actor System provides the foundation for simulating independent execution units (processes or threads) in distributed applications. This system is responsible for creating, scheduling, and managing actor lifecycle, enabling realistic simulation of concurrent processes interacting with simulated resources. 

The Actor System bridges user code with SimGrid's simulation kernel, allowing programmers to implement distributed algorithms that run on the simulated platform. For information about activities that actors can perform (execution, communications, I/O), see [Actor Activities](#3.2).

## Architecture Overview

SimGrid's actor system follows a layered architecture that separates the user-facing API from the internal implementation details. This design enables clean separation of concerns while providing an intuitive interface for simulation developers.

```mermaid
classDiagram
    class Engine {
        +run()
        +create_actor()
        +load_platform()
    }
    
    class s4u_Actor {
        +suspend()
        +resume()
        +join()
        +kill()
        +set_host()
    }
    
    class ActorImpl {
        -context
        -simcall
        -waiting_synchros
        -activities
        +suspend()
        +resume()
        +simcall_handle()
    }
    
    class Context {
        <<interface>>
        +suspend()
        +resume()
        +stop()
    }
    
    class ContextFactory {
        <<interface>>
        +create_context()
        +attach()
        +run_all()
    }
    
    class this_actor {
        <<namespace>>
        +sleep_for()
        +yield()
        +execute()
        +exit()
    }
    
    s4u_Actor --> ActorImpl : references
    Engine --> ActorImpl : manages
    ActorImpl --> Context : uses
    ContextFactory --> Context : creates
    Engine --> ContextFactory : uses
    this_actor --> s4u_Actor : uses current
```

**Key Components:**

1. **s4u::Actor**: The user-facing API for interacting with actors, providing methods to create, control, and synchronize actors.

2. **kernel::actor::ActorImpl**: The internal implementation responsible for managing the execution context, processing simulation calls (simcalls), and handling activities.

3. **Context**: The execution context that represents an actor's control flow, enabling the simulation of concurrent execution.

4. **Engine**: The simulation engine that schedules actors, advances simulation time, and manages resources.

5. **this_actor namespace**: A set of functions that operate on the currently executing actor, similar to thread-local operations.

Sources: [include/simgrid/s4u/Actor.hpp:189-222](), [src/kernel/actor/ActorImpl.hpp:59-118](), [src/s4u/s4u_Actor.cpp:34-42]()

## Actor Lifecycle

Actors in SimGrid go through a well-defined lifecycle, from creation to termination, with various states and transitions in between.

```mermaid
stateDiagram-v2
    [*] --> Created: init()
    Created --> Running: start()
    Running --> Running: yield()
    Running --> Suspended: suspend()
    Suspended --> Running: resume()
    Running --> Sleeping: sleep_for()/sleep_until()
    Sleeping --> Running: wake up when time elapses
    Running --> Waiting: wait for activity completion
    Waiting --> Running: activity completes
    Running --> Terminated: exit()/kill()
    Suspended --> Terminated: kill()
    Sleeping --> Terminated: kill()
    Waiting --> Terminated: kill()
    Terminated --> [*]
    
    note right of Created
        Actor is created but not yet started
    end note
    
    note right of Running
        Actor is executing its code
    end note
    
    note right of Suspended
        Actor is explicitly suspended
    end note
    
    note right of Sleeping
        Actor is sleeping for a specified duration
    end note
    
    note right of Waiting
        Actor is waiting for activity completion
    end note
    
    note right of Terminated
        Actor has completed execution or been killed
    end note
```

### Creation and Initialization

Creating an actor involves several steps:

1. **Initialization**: Create an ActorImpl object with a name, host, and parent ID
2. **Context Creation**: Set up the execution context using the context factory
3. **Association with Host**: Add the actor to its host's actor list
4. **Registration with Engine**: Add the actor to the engine's actor list and run queue

```cpp
ActorPtr Engine::add_actor(const std::string& name, s4u::Host* host, const std::function<void()>& code)
{
    kernel::actor::ActorImpl* actor = kernel::actor::simcall_answered([&name, host, &code] {
        auto actor = kernel::actor::ActorImpl::self()->init(name, host);
        actor->start(code);
        return actor;
    });
    return actor->get_iface();
}
```

Sources: [src/s4u/s4u_Engine.cpp:256-269](), [src/kernel/actor/ActorImpl.cpp:429-465]()

### Execution and Scheduling

Actors in SimGrid are cooperatively scheduled, meaning they voluntarily yield control back to the simulator. The execution follows these principles:

1. The simulation engine maintains a list of actors to run
2. Actors are executed one by one (or in parallel if the context implementation supports it)
3. When an actor yields or blocks, control returns to the simulation engine
4. The engine handles any pending events, advances simulation time, and schedules the next actor to run

This cooperative approach allows SimGrid to simulate concurrent execution in a deterministic manner, which is crucial for reproducible simulations.

Sources: [src/kernel/EngineImpl.cpp:412-423](), [src/kernel/actor/ActorImpl.cpp:258-295]()

### Termination and Cleanup

When an actor completes its execution or is killed, several cleanup steps occur:

1. **Exit**: The actor sets the `wannadie` flag, cancels any pending activities, and throws a `ForcefulKillException`
2. **Cleanup from Self**: Called in the actor's context to handle termination callbacks and cancel activities
3. **Cleanup from Kernel**: Called in the maestro (simulation main thread) context to remove the actor from lists and trigger termination signals

Actors can be automatically restarted when their host reboots, and daemon actors are terminated when all non-daemon actors finish.

Sources: [src/kernel/actor/ActorImpl.cpp:145-188](), [src/kernel/actor/ActorImpl.cpp:190-212]()

## Actor Communication and Synchronization

Actors in SimGrid can communicate and synchronize using various mechanisms:

### Inter-Actor Communication

```mermaid
sequenceDiagram
    participant Actor1 as "Actor 1"
    participant Mailbox as "Mailbox"
    participant Actor2 as "Actor 2"
    
    Actor1->>Mailbox: put() 
    Note over Mailbox: Message pending
    Actor2->>Mailbox: get()
    Mailbox-->>Actor2: Message received
    
    Actor1->>Mailbox: async_put()
    Note over Actor1,Mailbox: Actor 1 continues execution
    Note over Mailbox: Message pending
    Actor2->>Mailbox: get()
    Mailbox-->>Actor2: Message received
```

Communication between actors is primarily achieved through mailboxes, which enable asynchronous message passing. This follows the SimGrid communication paradigm where actors exchange messages through named mailboxes.

### Synchronization Mechanisms

Actors can synchronize using:

1. **Join**: Wait for another actor to complete
2. **Mutex**: Mutually exclusive access to a resource
3. **Condition Variable**: Wait for a condition to be satisfied
4. **Barrier**: Synchronize a group of actors at a specific point
5. **Semaphore**: Control access to a limited number of resources

These synchronization primitives are built on top of the same activity system used for communication and execution, providing a consistent interface for all actor operations.

Sources: [src/s4u/s4u_Actor.cpp:113-135](), [include/simgrid/s4u/Actor.hpp:113-147]()

## Actor Implementation Details

### Context Management

The context represents the execution state of an actor and is responsible for saving and restoring the actor's execution environment when it is suspended or resumed. SimGrid provides several context implementations:

| Context Type | Description | Pros | Cons |
|--------------|-------------|------|------|
| Raw | Lightweight context implementation specific to SimGrid | High performance | Platform-specific |
| Boost | Implementation using Boost.Context | Good performance, portability | Dependency on Boost |
| Thread | Implementation using OS threads | Maximum compatibility | Lower performance |

The context factory creates the appropriate context based on configuration and platform capabilities. The actual implementation used can be set using the `--cfg=contexts/factory:` command-line parameter.

Sources: [src/kernel/EngineImpl.cpp:51-73](), [src/kernel/EngineImpl.cpp:219-267]()

### Simcall Mechanism

The simcall mechanism is at the heart of actor interaction with the simulation kernel. It allows actors to:

1. Request operations that involve simulation state changes
2. Block and be awakened by the kernel when operations complete
3. Maintain simulation state consistency and determinism

```mermaid
sequenceDiagram
    participant Actor
    participant ActorImpl
    participant Engine
    participant Resource
    
    Actor->>+ActorImpl: Request operation
    ActorImpl->>+Engine: Issue simcall
    Note over ActorImpl: Actor is suspended
    Engine->>Resource: Process operation
    Resource-->>Engine: Operation result/status
    Engine->>-ActorImpl: Answer simcall
    Note over ActorImpl: Actor is resumed
    ActorImpl-->>-Actor: Return result
```

When an actor issues a simcall, it is suspended and control returns to the simulation engine. The engine processes the simcall, potentially advancing simulation time, before resuming the actor with the operation result.

Sources: [src/kernel/actor/ActorImpl.cpp:521-539](), [src/s4u/s4u_Actor.cpp:221-237]()

### Reference Counting and Memory Management

SimGrid uses reference counting to manage actor memory. Key aspects include:

1. **Intrusive Reference Counting**: Actors maintain their own reference count
2. **Actor Pointers**: `ActorPtr` is a reference-counted pointer to an actor
3. **Ownership Semantics**: Various components can hold references to actors, and the actor is deleted when the last reference is released

This approach simplifies memory management and ensures actors are properly cleaned up when no longer needed, even in complex scenarios like actor migration or termination.

Sources: [src/s4u/s4u_Actor.cpp:98-109](), [src/kernel/actor/ActorImpl.hpp:119-147]()

## Integration with SimGrid Architecture

The Actor System is tightly integrated with other SimGrid components, forming the backbone of the simulation framework.

```mermaid
graph TD
    subgraph "User Code"
        UserCode["User Application Code"]
    end
    
    subgraph "S4U API"
        Actor["s4u::Actor"]
        Host["s4u::Host"]
        Engine["s4u::Engine"]
        Activity["s4u::Activity"]
    end
    
    subgraph "Kernel"
        ActorImpl["kernel::actor::ActorImpl"]
        Context["Context"]
        EngineImpl["kernel::EngineImpl"]
        ActivityImpl["kernel::activity::ActivityImpl"]
        ResourceModel["kernel::resource::Model"]
    end
    
    UserCode --> Actor
    UserCode --> Host
    UserCode --> Engine
    UserCode --> Activity
    
    Actor --> ActorImpl
    Host --> HostImpl["kernel::resource::HostImpl"]
    Engine --> EngineImpl
    Activity --> ActivityImpl
    
    ActorImpl --> Context
    ActorImpl --> ActivityImpl
    EngineImpl --> ActorImpl
    EngineImpl --> ResourceModel
    HostImpl --> ResourceModel
```

### Role in Simulation Loop

The Actor System plays a central role in the simulation loop:

1. The simulation engine schedules actors to run
2. Actors execute until they yield or block on a simcall
3. The engine processes any completed activities, potentially waking blocked actors
4. The engine advances simulation time to the next event
5. The process repeats until the simulation ends

This approach ensures that simulation time advances only when necessary, making the simulation efficient and accurate.

### Interaction with Resources

Actors interact with simulated resources through activities:

1. **Execution**: Uses CPU resources for computation
2. **Communication**: Uses network resources for data transfer
3. **I/O**: Uses disk resources for storage operations

These activities are scheduled and executed by the resource models based on resource availability and contention, affecting the timing of actor operations.

Sources: [src/kernel/EngineImpl.cpp:526-627](), [src/s4u/s4u_Actor.cpp:376-426]()

## Best Practices and Common Patterns

### Creating and Managing Actors

```cpp
// Create an actor with a lambda function
Engine::add_actor("worker", host, []() {
    // Actor code
    this_actor::execute(1e9); // Compute 1 Gflop
    this_actor::sleep_for(10); // Sleep for 10 seconds
});

// Create an actor with a class method
class Worker {
public:
    void operator()() {
        // Actor code
    }
};
Engine::add_actor("worker", host, Worker());

// Join an actor
actor->join(); // Wait indefinitely
actor->join(timeout); // Wait with timeout
```

### Actor Communication

```cpp
// Sender
auto mailbox = Mailbox::by_name("messages");
mailbox->put(data, size);

// Receiver
auto mailbox = Mailbox::by_name("messages");
void* data = mailbox->get();
```

### Error Handling

Actors can use standard C++ exception handling:

```cpp
try {
    // Actor code that might throw
    mailbox->get();
} catch (const TimeoutException& e) {
    // Handle timeout
} catch (const HostFailureException& e) {
    // Handle host failure
}
```

Sources: [include/simgrid/s4u/Actor.hpp:292-315](), [src/s4u/s4u_Actor.cpp:447-491]()

## Conclusion

The SimGrid Actor System provides a powerful and flexible framework for simulating concurrent processes in distributed systems. By separating the user-facing API from the implementation details, it offers an intuitive interface while maintaining simulation efficiency and accuracy.

Understanding the Actor System's architecture, lifecycle, and integration with other SimGrid components is essential for developing effective simulations and correctly interpreting simulation results.

---

