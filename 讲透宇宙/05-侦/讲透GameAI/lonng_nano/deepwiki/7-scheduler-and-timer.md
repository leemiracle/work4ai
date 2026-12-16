<!-- source: DeepWiki mcp.deepwiki.com · repo lonng/nano · page 7 Scheduler and Timer · fetched 2026-11-12 -->

# Scheduler and Timer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- component/method.go
- component/options.go
- examples/cluster/master/topic_service.go
- examples/cluster/master/web/index.html
- scheduler/scheduler.go
- scheduler/timer.go
- session/router.go

</details>



The Nano framework provides a scheduler and timer system to handle task scheduling and execution of time-based operations. This page documents the scheduler and timer components, how they work together, and how to use them in your Nano applications.

## 1. Overview

The scheduler and timer system in Nano serves two primary purposes:

1. Executing tasks in a controlled, sequential manner through a dedicated goroutine
2. Running functions at specified intervals or after specific delays

This system is designed to ensure that time-based operations execute reliably while providing protection against panics and ensuring proper cleanup of resources.

Sources: [scheduler/scheduler.go:21-101](), [scheduler/timer.go:21-217]()

## 2. Scheduler System

### 2.1 Purpose and Design

The scheduler provides a single-threaded execution environment for tasks. It handles the execution of both timer callbacks and arbitrary tasks that need to be executed in a sequential manner. This design prevents race conditions that might occur if these operations were executed concurrently across multiple goroutines.

```mermaid
flowchart TD
    subgraph "Scheduler System"
        direction LR
        chTasks["chTasks channel"]
        ticker["Environment Timer"]
        scheduler["Sched() function"]
        cron["cron() function"]
        
        chTasks --> scheduler
        ticker --> scheduler
        scheduler --> cron
    end
    
    subgraph "External Components"
        components["Nano Components"]
        components -- "PushTask()" --> chTasks
    end
    
    subgraph "Timer System"
        timerManager["timerManager"]
        cron -- "Process timers" --> timerManager
    end
```

The scheduler runs in a dedicated goroutine and processes tasks from a channel. It also invokes the `cron()` function periodically to process timers.

Sources: [scheduler/scheduler.go:38-101]()

### 2.2 Main Components

- **Task**: A function type that represents an executable task with no parameters and no return value
- **LocalScheduler**: An interface that defines a `Schedule` method for scheduling tasks
- **Scheduler functions**:
  - `Sched()`: Starts the scheduler
  - `Close()`: Stops the scheduler
  - `PushTask(task Task)`: Adds a task to the scheduler's execution queue

The scheduler uses several internal channels:
- `chTasks`: Queue for tasks to be executed
- `chDie`: Signal to stop the scheduler
- `chExit`: Signal that the scheduler has stopped

Sources: [scheduler/scheduler.go:38-100]()

### 2.3 Usage

The scheduler is typically started when the Nano application begins, and it runs until the application shuts down. Tasks can be pushed to the scheduler from any goroutine:

```go
// Push a task to the scheduler
scheduler.PushTask(func() {
    // Task code here
})
```

The scheduler provides panic protection through the `try()` function, which catches and logs panics without crashing the application.

Sources: [scheduler/scheduler.go:55-62](), [scheduler/scheduler.go:98-100]()

## 3. Timer System

### 3.1 Purpose and Design

The timer system builds on top of the scheduler to provide time-based function execution. It allows functions to be executed:
- After a specified delay
- At regular intervals
- A specified number of times
- When a condition is met

```mermaid
classDiagram
    class Timer {
        +id int64
        +fn TimerFunc
        +createAt int64
        +interval time.Duration
        +condition TimerCondition
        +elapse int64
        +closed int32
        +counter int
        +ID() int64
        +Stop()
    }
    
    class TimerManager {
        +incrementID int64
        +timers map[int64]*Timer
        +closingTimer []int64
        +createdTimer []*Timer
    }
    
    class TimerFunc {
        <<function>>
    }
    
    class TimerCondition {
        <<interface>>
        +Check(now time.Time) bool
    }
    
    TimerManager "1" --> "*" Timer : manages
    Timer --> "1" TimerFunc : executes
    Timer --> "0..1" TimerCondition : checked by
```

All timers are managed by a global `timerManager` that keeps track of active timers and handles their lifecycle.

Sources: [scheduler/timer.go:33-47](), [scheduler/timer.go:51-72]()

### 3.2 Types of Timers

Nano provides several functions to create different types of timers:

1. **Recurring Timers** - `NewTimer(interval, fn)`: Executes a function repeatedly at a specified interval
2. **Counted Timers** - `NewCountTimer(interval, count, fn)`: Executes a function a specific number of times at the given interval
3. **One-time Timers** - `NewAfterTimer(duration, fn)`: Executes a function once after a specified duration
4. **Condition-based Timers** - `NewCondTimer(condition, fn)`: Executes a function when a specified condition is met

Sources: [scheduler/timer.go:159-217]()

### 3.3 Timer Lifecycle

```mermaid
flowchart LR
    subgraph "Timer Creation"
        new["NewTimer()"]
        newCount["NewCountTimer()"]
        newAfter["NewAfterTimer()"]
        newCond["NewCondTimer()"]
    end
    
    subgraph "Timer Registration"
        create["Create Timer object"]
        register["Add to createdTimer list"]
    end
    
    subgraph "Timer Execution"
        cronFunc["cron() function"]
        addTimers["Add new timers to timerManager"]
        checkTimers["Check timer conditions"]
        execute["Execute timer functions"]
        decrement["Decrement counter if needed"]
        cleanup["Mark completed timers for cleanup"]
    end
    
    subgraph "Timer Cleanup"
        removeTimers["Remove completed timers"]
    end
    
    new --> create
    newCount --> create
    newAfter --> create
    newCond --> create
    create --> register
    register --> addTimers
    
    addTimers --> checkTimers
    checkTimers --> execute
    execute --> decrement
    decrement --> cleanup
    cleanup --> removeTimers
```

1. **Creation**: When a timer is created, it's added to a temporary list of created timers
2. **Registration**: During the next tick of the scheduler, these new timers are registered with the timer manager
3. **Execution**: When a timer is due to execute, its function is called within a protected context
4. **Cleanup**: Timers that have completed their executions are marked for removal and cleaned up on the next tick

Sources: [scheduler/timer.go:93-157](), [scheduler/timer.go:174-217]()

### 3.4 Timer Usage Examples

#### Recurring Timer
```go
// Create a timer that executes every 5 seconds indefinitely
timer := scheduler.NewTimer(5*time.Second, func() {
    // This function will be called every 5 seconds
})
```

#### Counted Timer
```go
// Create a timer that executes 10 times, every 1 second
timer := scheduler.NewCountTimer(1*time.Second, 10, func() {
    // This function will be called 10 times at 1-second intervals
})
```

#### One-time Timer
```go
// Create a timer that executes once after 30 seconds
timer := scheduler.NewAfterTimer(30*time.Second, func() {
    // This function will be called once after 30 seconds
})
```

#### Condition-based Timer

For condition-based timers, you need to implement the `TimerCondition` interface:

```go
type MyCondition struct {
    // condition state
}

func (c *MyCondition) Check(now time.Time) bool {
    // Return true when the condition is met
    return true
}

// Create a timer that executes when the condition is met
timer := scheduler.NewCondTimer(&MyCondition{}, func() {
    // This function will be called when the condition is met
})
```

All timers can be stopped manually using the `Stop()` method:

```go
timer.Stop()  // Stops the timer
```

Sources: [scheduler/timer.go:78-90](), [scheduler/timer.go:159-217]()

## 4. Integration with Component System

The scheduler and timer system integrates with Nano's component system through the scheduler options in component configuration.

```mermaid
flowchart TD
    subgraph "Component System"
        component["Component"]
        handlers["Handlers"]
        options["Component Options"]
    end
    
    subgraph "Scheduler System"
        scheduler["Scheduler"]
        timer["Timer"]
    end
    
    options -- "WithSchedulerName()" --> scheduler
    component --> handlers
    handlers -- "Execute timed tasks" --> timer
    timer -- "Execute handlers" --> handlers
```

Components can be configured to use a specific scheduler name:

```go
component.Register(myComponent, component.WithSchedulerName("customScheduler"))
```

This allows components to have their handlers executed in specific scheduler contexts, which can be useful for organizing handler execution by logical domain.

Sources: [component/options.go:21-54]()

## 5. Best Practices

### 5.1 Use Cases

The scheduler and timer system is particularly useful for:

1. **Regular maintenance tasks** - Cleaning up expired data, updating cached information
2. **Delayed processing** - Executing operations after a specific delay
3. **Game mechanics** - Time-based events, cooldowns, periodic effects
4. **Rate limiting** - Controlling the frequency of certain operations

### 5.2 Performance Considerations

- **Timer Precision**: The precision of timers is determined by the `env.TimerPrecision` setting, which controls how frequently the `cron()` function is called. Higher precision means more frequent checking but also higher CPU usage.
- **Timer Function Execution Time**: Timer functions should be relatively quick to execute. Long-running operations should be offloaded to a separate goroutine to avoid blocking the scheduler.
- **Number of Timers**: While the system can handle many timers, having an extremely large number of active timers can impact performance as each must be checked on every tick.

### 5.3 Error Handling

Timer functions and scheduled tasks execute within a protected context that catches and logs panics, preventing them from crashing the application. However, you should still handle errors appropriately within your timer functions.

Sources: [scheduler/scheduler.go:55-62](), [scheduler/timer.go:93-101]()

## 6. Summary

The scheduler and timer system in Nano provides a robust foundation for time-based operations and sequential task execution. By leveraging this system, you can implement reliable time-dependent features in your application while maintaining control over execution flow and error handling.

For more information about how this system integrates with other parts of the Nano framework, see:
- [Component System](#2) for details on component architecture
- [Configuration](#6) for information on configuring the timer precision

---

