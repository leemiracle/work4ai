<!-- source: DeepWiki mcp.deepwiki.com · repo lonng/nano · page 2 Component System · fetched 2026-11-12 -->

# Component System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- component/method.go
- component/options.go
- component/service.go
- docs/get_started.md
- group_test.go
- scheduler/scheduler.go
- scheduler/timer.go

</details>



The Component System is the architectural foundation of the Nano framework, providing a structured way to organize business logic through components and handlers. This page explains the core concepts, structure, and lifecycle of components, as well as how they interact with other parts of the Nano framework.

For information about the specific handlers and routes implementation, see [Handlers and Routes](#2.1). For information about how components work with sessions, see [Session Management](#3).

## Core Concepts

The Component System is built around two key abstractions:

1. **Components**: Container objects that bundle related functionality and maintain lifecycle hooks
2. **Handlers**: Methods within components that process incoming messages from clients

Components form the building blocks of a Nano application, providing a modular approach to organizing server-side logic.

```mermaid
classDiagram
    class Component {
        +Init()
        +AfterInit()
        +BeforeShutdown()
        +Shutdown()
    }
    
    class Handler {
        +Method(session *Session, payload)
    }
    
    class Service {
        +Name string
        +Type reflect.Type
        +Receiver reflect.Value
        +Handlers map[string]*Handler
    }
    
    Component <|-- "implements" UserDefinedComponent
    Service "1" *-- "1" UserDefinedComponent : "wraps"
    Service "1" *-- "n" Handler : "contains"
    Handler --> "processes" Message
```

Sources: [component/service.go:38-46](), [docs/get_started.md:38-50]()

## Component Structure

In Nano, a component is any struct that implements the `Component` interface. At minimum, a component should embed the `component.Base` struct, which provides default implementations of the lifecycle methods.

```mermaid
classDiagram
    class Component {
        <<interface>>
        +Init()
        +AfterInit()
        +BeforeShutdown()
        +Shutdown()
    }
    
    class Base {
        +Init()
        +AfterInit()
        +BeforeShutdown()
        +Shutdown()
    }
    
    class UserComponent {
        +Base
        +customField1
        +customField2
        +Handler1(session, payload)
        +Handler2(session, payload)
    }
    
    Component <|.. Base : "implements"
    Base <|-- UserComponent : "embeds"
```

Sources: [docs/get_started.md:38-50](), [README.md:31-35]()

### Component Registration

When creating a Nano application, components must be registered with the framework. This is done through the `nano.Register()` function or by adding components to a `component.Components` instance and registering it with Nano.

```go
// Register a single component
nano.Register(NewRoom())

// Or register multiple components via components container
components := &component.Components{}
components.Register(NewRoom())
components.Register(NewChat())
nano.WithComponents(components)
```

Sources: [README.md:31-35](), [docs/get_started.md:179-180]()

## Component Lifecycle

Each component in Nano has a defined lifecycle with four key methods:

| Lifecycle Method | Description | Timing |
|------------------|-------------|--------|
| `Init()` | Initial setup of the component | Called when the component is first registered |
| `AfterInit()` | Secondary initialization | Called after all components have been initialized |
| `BeforeShutdown()` | Cleanup operations | Called before the framework begins shutdown |
| `Shutdown()` | Final cleanup | Called during framework shutdown |

These lifecycle methods allow components to properly initialize resources, establish connections, and clean up when the application is shutting down.

Sources: [docs/get_started.md:38-50](), [component/service.go:38-46]()

## Handlers

Handlers are methods within components that process specific message types. They follow a specific signature:

```go
func (c *MyComponent) HandlerName(s *session.Session, msg *MyMessageType) error
```

or for raw message handling:

```go
func (c *MyComponent) HandlerName(s *session.Session, msg []byte) error
```

### Handler Registration

Handlers are automatically registered when their parent component is registered. The framework uses reflection to identify eligible handler methods based on their signature.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Nano as "Nano Framework"
    participant Comp as "Component"
    participant Serv as "Service"
    
    App->>Nano: Register(component)
    Nano->>Serv: NewService(component)
    Serv->>Serv: ExtractHandler()
    Serv->>Serv: suitableHandlerMethods()
    
    loop For each method in component
        Serv->>Serv: isHandlerMethod(method)
        Serv->>Serv: Add to Handlers map
    end
    
    Nano->>Comp: Init()
    Nano->>Comp: AfterInit()
```

Sources: [component/service.go:70-90](), [component/service.go:92-127](), [component/method.go:51-77]()

### Handler Method Criteria

For a method to be considered a valid handler, it must:

1. Be exported (start with an uppercase letter)
2. Take exactly three parameters:
   - The receiver (the component itself)
   - A pointer to a `session.Session`
   - Either a pointer to a message structure or a `[]byte` for raw messages
3. Return a single `error` value

The framework uses reflection to examine each method and determine if it meets these criteria.

Sources: [component/method.go:51-77]()

## Service Container

When components are registered, they are wrapped in a `Service` struct that provides metadata and access to the component's handlers. The `Service` struct includes:

- **Name**: The name of the component (used for routing)
- **Type**: The reflection type of the component
- **Receiver**: The reflection value of the component (for calling methods)
- **Handlers**: A map of handler names to Handler objects

```mermaid
flowchart TB
    subgraph "Nano Framework"
        subgraph "Service Container"
            S1["Service: Room"]
            S2["Service: Chat"]
            S3["Service: Player"]
        end
        
        subgraph "Handler Registry"
            H1["Room.Join"]
            H2["Room.Message"]
            H3["Chat.Send"]
            H4["Player.Move"]
        end
        
        S1 --> H1
        S1 --> H2
        S2 --> H3
        S3 --> H4
    end
    
    Client["Client"] -- "Room.Join" --> H1
    Client -- "Room.Message" --> H2
    Client -- "Chat.Send" --> H3
    Client -- "Player.Move" --> H4
```

Sources: [component/service.go:38-46](), [component/service.go:49-68]()

## Component Options

The Component System provides several options for customizing component behavior:

| Option | Description |
|--------|-------------|
| `WithName(name)` | Override the default component name |
| `WithNameFunc(func)` | Provide a function to transform handler names (e.g., `strings.ToLower`) |
| `WithSchedulerName(name)` | Set the name of the scheduler used by the component |

These options can be passed when registering components to modify their behavior.

Sources: [component/options.go:21-54]()

## Component and Scheduler Integration

Components can integrate with Nano's scheduler system for executing delayed or periodic tasks. This is particularly useful for game logic that requires timing, such as:

- Periodic updates
- Delayed actions
- Timed events

The scheduler can be accessed through the `scheduler` package or by using the scheduling facilities provided by Nano.

```mermaid
flowchart TB
    subgraph "Component System"
        Comp["Component"]
        Handler["Handler Methods"]
    end
    
    subgraph "Scheduler System"
        Sched["Scheduler"]
        Timer["Timers"]
        Task["Tasks"]
    end
    
    Comp -- "Creates" --> Timer
    Comp -- "Schedules" --> Task
    Handler -- "Executed via" --> Sched
    Sched -- "Invokes" --> Handler
    Timer -- "Triggers" --> Task
```

Sources: [scheduler/scheduler.go:38-46](), [scheduler/timer.go:51-71]()

## Example Component Implementation

Here's an example structure of a typical component in Nano:

```go
type Room struct {
    component.Base               // Embed base component
    group        *nano.Group     // Custom fields
}

func NewRoom() *Room {
    return &Room{
        group: nano.NewGroup("room"),
    }
}

// Lifecycle method
func (r *Room) AfterInit() {
    nano.OnSessionClosed(func(s *session.Session) {
        r.group.Leave(s)
    })
}

// Handler method
func (r *Room) Join(s *session.Session, msg []byte) error {
    s.Bind(s.ID())
    r.group.Add(s)
    return s.Response(&JoinResponse{Result: "success"})
}

// Another handler method
func (r *Room) Message(s *session.Session, msg *UserMessage) error {
    return r.group.Broadcast("onMessage", msg)
}
```

Sources: [docs/get_started.md:123-176]()

## Component System in the Nano Architecture

The Component System forms the core of the Nano framework, interacting with various other systems:

```mermaid
flowchart TB
    subgraph "Component System"
        Comp["Components"]
        Handler["Handlers"]
        Service["Services"]
    end
    
    subgraph "Session Management"
        Session["Sessions"]
        Group["Groups"]
    end
    
    subgraph "Message System"
        Router["Router"]
        Pipeline["Message Pipeline"]
        Serializer["Serializer"]
    end
    
    subgraph "Scheduling"
        Scheduler["Scheduler"]
        Timer["Timers"]
    end
    
    Client["Client"] --> Router
    Router --> Handler
    Handler --> Session
    Handler --> Group
    Session --> Client
    Group --> Session
    Handler --> Scheduler
    Scheduler --> Handler
    Handler <--> Serializer
```

Sources: [README.md:25-29](), [docs/get_started.md:25-37]()

## Best Practices

When designing components for your Nano application:

1. **Logical Organization**: Group related functionality into single components
2. **Lifecycle Management**: Use lifecycle methods to properly initialize and clean up resources
3. **Session Handling**: Consider how your component will manage player sessions
4. **Concurrency**: Be aware that handlers run in the main goroutine by default
5. **Asynchronous Operations**: Use `nano.Invoke()` to schedule callbacks from asynchronous operations

Sources: [README.md:47-61](), [docs/get_started.md:147-176]()

## Summary

The Component System is the backbone of the Nano framework, providing a structured way to organize server-side game logic. By using components and handlers, developers can build modular, maintainable applications with clear separation of concerns.

Key benefits of the Component System include:
- Clear organization of game logic
- Automatic message routing
- Lifecycle management
- Integration with other Nano systems

For more detailed information on specific aspects of components, see the related pages on [Handlers and Routes](#2.1) and [Session Management](#3).

---

