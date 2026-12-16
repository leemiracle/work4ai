<!-- source: DeepWiki mcp.deepwiki.com · repo skypjack/entt · page 5 Signal and Event System · fetched 2026-11-12 -->

# Signal and Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/entt/signal/delegate.hpp
- src/entt/signal/dispatcher.hpp
- src/entt/signal/emitter.hpp
- src/entt/signal/fwd.hpp
- src/entt/signal/sigh.hpp
- test/entt/signal/delegate.cpp
- test/entt/signal/dispatcher.cpp
- test/entt/signal/emitter.cpp
- test/entt/signal/sigh.cpp

</details>



EnTT provides a comprehensive signal and event system that implements the observer pattern and event dispatching mechanisms. This system enables decoupled communication between components through signal/slot connections, immediate event triggering, and queued event dispatching.

The signal system consists of four primary components that work together to provide flexible event handling:

| Component | Purpose | Key Feature |
|-----------|---------|-------------|
| `delegate<Ret(Args...)>` | Type-erased callable wrapper | Zero-overhead function storage |
| `sigh<Ret(Args...), Allocator>` | Signal handler with multiple listeners | Multi-cast event broadcasting |
| `basic_dispatcher<Allocator>` | Event queue manager | Immediate and deferred dispatch |
| `emitter<Derived, Allocator>` | CRTP-based event publisher | Type-safe event publishing |

**Related Pages:**
- For detailed information on delegates, signal handlers, sinks, and connection management, see [Delegates and Signal Handlers](#5.1)
- For event queuing, dispatchers, and emitters, see [Dispatchers and Emitters](#5.2)
- For ECS-integrated component lifecycle signals, see [Signals and Component Lifecycle](#3.5)

Sources: [src/entt/signal/delegate.hpp:50-66](), [src/entt/signal/sigh.hpp:38-54](), [src/entt/signal/dispatcher.hpp:94-107](), [src/entt/signal/emitter.hpp:16-35]()

## System Architecture

**System Component Relationships**

```mermaid
graph TB
    subgraph "Low-Level Signal Components"
        DELEGATE["delegate&lt;Ret(Args...)&gt;"]
        SIGH["sigh&lt;Ret(Args...), Allocator&gt;"]
        SINK["sink&lt;sigh&lt;...&gt;&gt;"]
    end
    
    subgraph "High-Level Event Systems"
        DISPATCHER["basic_dispatcher&lt;Allocator&gt;"]
        EMITTER["emitter&lt;Derived, Allocator&gt;"]
    end
    
    subgraph "Connection Management"
        CONNECTION["connection"]
        SCOPED["scoped_connection"]
    end
    
    DELEGATE -->|"stored in"| SIGH
    SIGH -->|"accessed via"| SINK
    SINK -->|"returns"| CONNECTION
    CONNECTION -->|"wrapped by"| SCOPED
    
    DISPATCHER -->|"uses internally"| SIGH
    EMITTER -->|"manages handlers"| DISPATCHER
    
    style DELEGATE fill:#f9f9f9
    style SIGH fill:#f9f9f9
    style DISPATCHER fill:#e8e8e8
    style EMITTER fill:#e8e8e8
```

The system is layered with low-level primitives (`delegate`, `sigh`, `sink`) providing the foundation for high-level event systems (`basic_dispatcher`, `emitter`). Connection objects manage listener lifecycles through manual (`connection`) or automatic (`scoped_connection`) disconnection.

Sources: [src/entt/signal/delegate.hpp:50-66](), [src/entt/signal/sigh.hpp:38-67](), [src/entt/signal/dispatcher.hpp:107-119](), [src/entt/signal/emitter.hpp:35-48]()

## Signal/Slot Pattern

The signal/slot pattern is implemented through `sigh` (signal handler) and `sink` (connection interface). A signal can have multiple listeners (slots) that are invoked when the signal is published.

**Basic Signal/Slot Usage**

| Step | Code | Purpose |
|------|------|---------|
| 1. Create signal | `sigh<void(int)> signal;` | Define signal type |
| 2. Get sink | `sink connector{signal};` | Obtain connection interface |
| 3. Connect listener | `connector.connect<&handler>();` | Add listener function |
| 4. Publish signal | `signal.publish(42);` | Invoke all listeners |
| 5. Disconnect | `connector.disconnect<&handler>();` | Remove listener |

**Example: Simple Signal Handler**

```cpp
// Define a signal that passes an integer reference
entt::sigh<void(int&)> signal;
entt::sink sink{signal};

// Connect a free function
void increment(int& value) { ++value; }
sink.connect<&increment>();

// Publish the signal
int count = 0;
signal.publish(count);  // count is now 1
```

Sources: [src/entt/signal/sigh.hpp:53-220](), [src/entt/signal/sigh.hpp:359-558](), [test/entt/signal/sigh.cpp:163-182]()

## Event Dispatching

EnTT provides two event dispatching mechanisms: immediate dispatch and queued dispatch.

**Event Dispatch Comparison**

```mermaid
graph LR
    subgraph "Immediate Dispatch"
        TRIGGER["trigger&lt;Event&gt;(args)"]
        IMMEDIATE_PROCESS["Listeners invoked<br/>immediately"]
    end
    
    subgraph "Queued Dispatch"
        ENQUEUE["enqueue&lt;Event&gt;(args)"]
        QUEUE["Event stored<br/>in queue"]
        UPDATE["update()"]
        DEFERRED_PROCESS["Listeners invoked<br/>later"]
    end
    
    TRIGGER --> IMMEDIATE_PROCESS
    ENQUEUE --> QUEUE
    QUEUE --> UPDATE
    UPDATE --> DEFERRED_PROCESS
```

**Immediate Dispatch:**
- Events are processed synchronously when `trigger()` is called
- Listeners execute immediately in the calling context
- Used for critical events requiring immediate response

**Queued Dispatch:**
- Events are stored in a queue when `enqueue()` is called
- Listeners execute when `update()` is called, typically once per frame
- Used for events that can be batched for better performance
- Allows event processing to be deferred to specific points in the application loop

Sources: [src/entt/signal/dispatcher.hpp:273-332](), [test/entt/signal/dispatcher.cpp:29-91]()

## Reactive Programming Support

The signal system enables reactive programming patterns where components respond automatically to changes in other components. This is achieved through:

**Observer Pattern:**
- Components subscribe to signals from other components
- Automatic notification when events occur
- Decoupled communication without direct references

**Event-Driven Architecture:**
- Systems communicate through events rather than direct calls
- Events can be queued and processed in batches
- Loose coupling between systems

**CRTP-Based Publishers:**
- The `emitter` class uses CRTP to provide type-safe event publishing
- Derived classes inherit publishing capabilities
- Listeners receive both the event and a reference to the emitter

Sources: [src/entt/signal/emitter.hpp:16-84](), [test/entt/signal/emitter.cpp:123-138]()

## Core Components Overview

### Delegate: Type-Erased Callable Wrapper

The `delegate<Ret(Args...)>` class provides a lightweight wrapper for callables without heap allocation or virtual dispatch. It stores a function pointer and an optional payload pointer, enabling it to wrap:

- Free functions: `delegate.connect<&free_function>()`
- Member functions: `delegate.connect<&Class::method>(instance)`
- Functions with payload: `delegate.connect<&function>(payload)`
- Raw function pointers: `delegate.connect(fn_ptr, payload_ptr)`

The delegate achieves zero overhead by storing only two pointers: one for the callable and one for the instance/payload data.

Sources: [src/entt/signal/delegate.hpp:65-286](), [test/entt/signal/delegate.cpp:64-111]()

### Sigh: Multi-Listener Signal Handler

The `sigh<Ret(Args...), Allocator>` class manages multiple listeners for a single signal. It internally stores a `std::vector` of `delegate` objects. Key operations:

- `publish(args...)`: Broadcasts to all listeners in reverse order
- `collect(func, args...)`: Invokes listeners and collects return values
- `size()` / `empty()`: Query listener count

The `sink<sigh<...>>` class provides the connection interface to safely add/remove listeners without exposing the publish functionality.

Sources: [src/entt/signal/sigh.hpp:38-220](), [src/entt/signal/sigh.hpp:340-558]()

### Dispatcher: Event Queue Manager

The `basic_dispatcher<Allocator>` maintains per-type event queues and signal handlers. It supports:

- **Immediate dispatch**: `trigger<Event>(args)` invokes listeners immediately
- **Queued dispatch**: `enqueue<Event>(args)` stores events for later processing via `update()`
- **Named queues**: Multiple queues per event type using `id_type` identifiers
- **Selective processing**: `update<Event>()` processes specific event types

Internally, the dispatcher uses a `dense_map` to store type-erased `dispatcher_handler` instances, each containing a `sigh` and event queue.

Sources: [src/entt/signal/dispatcher.hpp:107-394](), [src/entt/signal/dispatcher.hpp:31-88]()

### Emitter: CRTP Event Publisher

The `emitter<Derived, Allocator>` base class uses CRTP to provide type-safe event publishing. Derived classes inherit:

- `publish<Event>(event)`: Publishes event to registered listeners
- `on<Event>(std::function<void(Event&, Derived&)>)`: Registers listener
- `erase<Event>()`: Removes listener for event type
- `contains<Event>()` / `empty()`: Query handler registration

Listeners receive both the event and a reference to the derived emitter, enabling bidirectional communication.

Sources: [src/entt/signal/emitter.hpp:16-142](), [test/entt/signal/emitter.cpp:11-98]()

## Integration Patterns

### Signal Handler Integration

```mermaid
graph LR
    subgraph "Application Code"
        USER_FUNC["User Functions<br/>&my_handler"]
        USER_OBJECT["User Objects<br/>instance.method()"]
    end
    
    subgraph "EnTT Signal System"
        DELEGATE_WRAP["delegate<br/>Function wrapper"]
        SIGH_STORE["sigh<br/>Signal storage"]
        SINK_MGMT["sink<br/>Connection management"]
    end
    
    subgraph "Event Publishing"
        PUBLISH_CALL["signal.publish(args)"]
        DELEGATE_INVOKE["delegate(args)"]
    end
    
    USER_FUNC --> DELEGATE_WRAP
    USER_OBJECT --> DELEGATE_WRAP
    DELEGATE_WRAP --> SIGH_STORE
    SIGH_STORE --> SINK_MGMT
    
    PUBLISH_CALL --> SIGH_STORE
    SIGH_STORE --> DELEGATE_INVOKE
    DELEGATE_INVOKE --> USER_FUNC
    DELEGATE_INVOKE --> USER_OBJECT
```

Sources: [src/entt/signal/sigh.hpp:173-177](), [src/entt/signal/delegate.hpp:260-263](), [test/entt/signal/sigh.cpp:163-182]()

### Cross-Component Event Flow

The signal system integrates with other EnTT components to provide comprehensive event handling:

```mermaid
graph TB
    subgraph "ECS Integration"
        REGISTRY_SIGNALS["Registry signals<br/>on_construct/destroy"]
        OBSERVER_MIXIN["Observer patterns<br/>Reactive components"]
    end
    
    subgraph "Signal System Core"
        DISPATCHER_QUEUE["Dispatcher<br/>Event queuing"]
        SIGH_BROADCAST["Signal handlers<br/>Multi-cast events"]
        EMITTER_CRTP["Emitters<br/>CRTP publishing"]
    end
    
    subgraph "Application Layer"
        GAME_EVENTS["Game events<br/>User-defined types"]
        SYSTEM_EVENTS["System events<br/>Cross-system communication"]
    end
    
    REGISTRY_SIGNALS --> SIGH_BROADCAST
    OBSERVER_MIXIN --> DISPATCHER_QUEUE
    
    GAME_EVENTS --> DISPATCHER_QUEUE
    GAME_EVENTS --> EMITTER_CRTP
    SYSTEM_EVENTS --> SIGH_BROADCAST
    
    DISPATCHER_QUEUE --> SIGH_BROADCAST
    EMITTER_CRTP --> SIGH_BROADCAST
```

Sources: [src/entt/signal/dispatcher.hpp:107-119](), [src/entt/signal/emitter.hpp:35-45](), [src/entt/signal/sigh.hpp:53-67]()

---

