<!-- source: DeepWiki mcp.deepwiki.com · repo cocotb/cocotb · page 4 Triggers · fetched 2026-11-19 -->

# Triggers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cocotb/_base_triggers.py](src/cocotb/_base_triggers.py)
- [src/cocotb/_bridge.py](src/cocotb/_bridge.py)
- [src/cocotb/_extended_awaitables.py](src/cocotb/_extended_awaitables.py)
- [src/cocotb/_gpi_triggers.py](src/cocotb/_gpi_triggers.py)
- [src/cocotb/clock.py](src/cocotb/clock.py)
- [src/cocotb/task.py](src/cocotb/task.py)
- [src/cocotb/triggers.py](src/cocotb/triggers.py)
- [src/cocotb/utils.py](src/cocotb/utils.py)
- [tests/test_cases/test_cocotb/Makefile](tests/test_cases/test_cocotb/Makefile)
- [tests/test_cases/test_cocotb/test_clock.py](tests/test_cases/test_cocotb/test_clock.py)
- [tests/test_cases/test_cocotb/test_deprecated.py](tests/test_cases/test_cocotb/test_deprecated.py)
- [tests/test_cases/test_cocotb/test_edge_triggers.py](tests/test_cases/test_cocotb/test_edge_triggers.py)
- [tests/test_cases/test_cocotb/test_scheduler.py](tests/test_cases/test_cocotb/test_scheduler.py)
- [tests/test_cases/test_cocotb/test_synchronization_primitives.py](tests/test_cases/test_cocotb/test_synchronization_primitives.py)
- [tests/test_cases/test_cocotb/test_timing_triggers.py](tests/test_cases/test_cocotb/test_timing_triggers.py)

</details>



Triggers are awaitable objects that represent future simulation events in cocotb. They allow testbench code to synchronize with simulation time, signal changes, and other concurrent tasks. When a task `await`s a trigger, the scheduler suspends that task until the trigger fires, at which point the task resumes execution.

For information about the scheduler that manages trigger execution, see [Scheduler and Tasks](#3). For details on handle-based signal access that triggers often operate on, see [Handle System](#5).

## Trigger Architecture

The trigger system in cocotb is built on a hierarchy of classes that provide both simulation-based and Python-based synchronization mechanisms.

### Trigger Class Hierarchy

```mermaid
graph TB
    Trigger["Trigger<br/>(Base class)"]
    GPITrigger["GPITrigger<br/>(Simulator callbacks)"]
    Waitable["Waitable<br/>(Coroutine-based)"]
    
    Timer["Timer"]
    ReadOnly["ReadOnly"]
    ReadWrite["ReadWrite"]
    NextTimeStep["NextTimeStep"]
    EdgeBase["_EdgeBase"]
    RisingEdge["RisingEdge"]
    FallingEdge["FallingEdge"]
    ValueChange["ValueChange"]
    
    InternalEvent["_Event"]
    InternalEventTrigger["_InternalEvent"]
    LockTrigger["Lock"]
    NullTrigger["NullTrigger"]
    
    First["First"]
    Combine["Combine"]
    ClockCycles["ClockCycles"]
    
    Trigger --> GPITrigger
    Trigger --> InternalEvent
    Trigger --> InternalEventTrigger
    Trigger --> LockTrigger
    Trigger --> NullTrigger
    
    GPITrigger --> Timer
    GPITrigger --> ReadOnly
    GPITrigger --> ReadWrite
    GPITrigger --> NextTimeStep
    GPITrigger --> EdgeBase
    
    EdgeBase --> RisingEdge
    EdgeBase --> FallingEdge
    EdgeBase --> ValueChange
    
    Waitable --> First
    Waitable --> Combine
    Waitable --> ClockCycles
```

**Sources:** [src/cocotb/_base_triggers.py:51-114](), [src/cocotb/_gpi_triggers.py:18-29](), [src/cocotb/_extended_awaitables.py:10-17]()

### Base Trigger Class

The `Trigger` base class defines the fundamental interface for all triggers in cocotb. Triggers implement the `__await__` protocol, making them awaitable in async functions.

| Method | Purpose |
|--------|---------|
| `_prime()` | Called by the scheduler to enable the underlying mechanism for the Trigger to fire |
| `_unprime()` | Called by the scheduler to disable the underlying mechanism |
| `_react()` | Called when the trigger fires to execute registered callbacks |
| `__await__()` | Returns a generator that yields `self`, enabling `await` syntax |

The trigger lifecycle is managed by the scheduler through these methods. User code should never call `_prime` or `_unprime` directly.

**Sources:** [src/cocotb/_base_triggers.py:51-114](), [tests/test_cases/test_cocotb/test_scheduler.py:170-184]()

### GPITrigger Subclass

`GPITrigger` extends `Trigger` to interface with the simulator through the Generic Procedural Interface (GPI). It manages a `_cbhdl` (callback handle) that represents the registered simulator callback.

```mermaid
graph LR
    Task["Task<br/>await trigger"] --> Scheduler["EventLoop"]
    Scheduler --> Prime["trigger._prime()"]
    Prime --> Register["simulator.register_*_callback()"]
    Register --> GPI["GPI Layer"]
    GPI --> SimEvent["Simulator Event"]
    SimEvent --> React["trigger._react()"]
    React --> Scheduler2["EventLoop<br/>Resume Task"]
```

**Sources:** [src/cocotb/_gpi_triggers.py:18-29](), [src/cocotb/_base_triggers.py:90-114]()

## Timing Triggers

Timing triggers synchronize tasks with specific phases of simulation time. For deep technical details on time conversion and simulation precision, see [Timing Triggers](#4.1).

### Timer

`Timer` fires after a specified simulation time period has elapsed. It always advances simulation time.

```python
# Timer(time, unit="step", round_mode="error")
await Timer(100, "ns")           # Wait 100 nanoseconds
await Timer(Fraction(1, 10**9), unit="sec") # Wait 1ns using Fractions
await Timer(10)                  # Wait 10 simulation steps
```

**Sources:** [src/cocotb/_gpi_triggers.py:26-26](), [tests/test_cases/test_cocotb/test_timing_triggers.py:69-105]()

### ReadOnly

`ReadOnly` fires when the current simulation timestep moves to the read-only phase. In this phase, all signal values are stable, but no new events can be scheduled.

```python
await ReadOnly()
# Signal values are now stable, safe to sample
value = dut.signal.value
```

**Sources:** [src/cocotb/_gpi_triggers.py:23-23](), [tests/test_cases/test_cocotb/test_timing_triggers.py:113-118]()

### ReadWrite

`ReadWrite` fires when the read-write simulation phase is reached. Tasks can write to signals after this trigger fires.

```python
await ReadWrite()
dut.signal.value = 1  # Safe to write in read-write phase
```

**Sources:** [src/cocotb/_gpi_triggers.py:24-24](), [tests/test_cases/test_cocotb/test_timing_triggers.py:203-212]()

### NextTimeStep

`NextTimeStep` fires when the next time step is started. This advances to the next simulation time point.

```python
await NextTimeStep()
# Now at the beginning of the next time step
```

**Sources:** [src/cocotb/_gpi_triggers.py:22-22](), [tests/test_cases/test_cocotb/test_timing_triggers.py:215-223]()

## Edge and Value Change Triggers

Edge triggers fire when signals transition between specific values. For details on coincident trigger behavior and priming, see [Edge and Value Triggers](#4.2).

### RisingEdge, FallingEdge, and ValueChange

These triggers monitor signal transitions. They are often accessed via signal properties like `dut.clk.rising_edge`.

```python
await RisingEdge(dut.clk)   # Transition to 1
await FallingEdge(dut.clk)  # Transition to 0
await ValueChange(dut.sig)  # Any change
```

**Sources:** [src/cocotb/_gpi_triggers.py:25-27](), [tests/test_cases/test_cocotb/test_edge_triggers.py:65-118]()

## Synchronization Primitives

Synchronization primitives enable coordination between concurrent tasks. For details on `gather()` and extended awaitables, see [Synchronization Primitives](#4.3).

### Event and Lock

`Event` allows signaling between tasks, while `Lock` provides mutual exclusion.

```python
e = Event()
await e.wait() # Blocks until e.set()

lock = Lock()
async with lock:
    # Critical section
    pass
```

**Sources:** [src/cocotb/_base_triggers.py:142-230](), [src/cocotb/_base_triggers.py:311-430]()

### First and Combine

These primitives allow waiting on multiple triggers concurrently.

```python
# Wait for the first trigger to fire
res = await First(Timer(10, "ns"), RisingEdge(dut.clk))

# Wait for all triggers to fire
await Combine(task1, task2)
```

**Sources:** [src/cocotb/_extended_awaitables.py:12-13](), [tests/test_cases/test_cocotb/test_scheduler.py:31-33]()

## Clock Generation

The `Clock` class provides a high-level way to drive clock signals in the simulation. For implementation details and usage patterns, see [Clock Generation](#4.4).

```python
c = Clock(dut.clk, 10, "ns")
c.start() # Starts a background task driving the clock
# ... simulation ...
c.stop()
```

**Sources:** [src/cocotb/clock.py:53-148](), [tests/test_cases/test_cocotb/test_clock.py:35-70]()

## Time Conversion Utilities

Utilities for dealing with simulated time and simulator precision.

| Function | Purpose |
|----------|---------|
| `get_sim_steps` | Convert time to simulation steps based on precision |
| `get_sim_time` | Get current simulation time in specified units |
| `get_time_from_sim_steps` | Convert simulation steps back to time units |

**Sources:** [src/cocotb/utils.py:23-27](), [src/cocotb/simtime.py:15-21]()

---

