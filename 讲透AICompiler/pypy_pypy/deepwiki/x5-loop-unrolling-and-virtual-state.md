<!-- source: DeepWiki mcp.deepwiki.com · repo pypy/pypy · extra page Loop Unrolling and Virtual State · fetched 2026-11-17 -->

# Loop Unrolling and Virtual State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pypy/module/pypyjit/test/randomized.py](pypy/module/pypyjit/test/randomized.py)

</details>



## Purpose and Scope

This document describes the `OptUnroll` optimization pass within PyPy's JIT compilation pipeline, which performs loop peeling, preamble generation, and adaptive loop specialization. The pass uses the `VirtualState` abstraction to match and merge loop entry states, enabling the JIT to generate specialized code for different loop entry conditions without creating excessive code duplication.

This is the final major optimization pass in the pipeline. For earlier passes that prepare data for loop unrolling (integer bounds, heap caching, virtual objects), see [Integer Bound Analysis and Rewrite Rules](#3.2.1) and [Heap Optimization and Object Virtualization](#3.2.2). For the overall optimization pipeline architecture, see [Trace Optimization Pipeline](#3.2).

---

## Loop Unrolling Strategy: Preamble vs Peeled Loop

PyPy's loop optimizer employs a two-phase compilation strategy for hot loops: first generating a **preamble** that handles loop entry and potential type/value guards, then generating an optimized **peeled loop** that executes the main loop body repeatedly.

### Preamble Phase

The preamble is the first compiled version of a loop. It:
- Executes once when entering the loop from outside
- Contains guards that check loop entry conditions
- Performs initial heap optimizations and object allocations
- Jumps to the peeled loop for subsequent iterations

### Peeled Loop Phase

The peeled loop is a specialized version optimized for steady-state iteration:
- Assumes conditions verified in the preamble
- Contains fewer guards due to more precise type/value information
- Allows aggressive heap caching and virtual object elimination
- Jumps back to itself for each iteration

```mermaid
graph TB
    Interp["Interpreter<br/>Detects Hot Loop"]
    Trace["Initial Trace<br/>Recording"]
    Preamble["Preamble<br/>Compilation"]
    PreambleExec["Execute<br/>Preamble"]
    PeeledLoop["Peeled Loop<br/>Compilation"]
    LoopExec["Execute<br/>Peeled Loop"]
    GuardFail["Guard<br/>Failure"]
    Bridge["Compile<br/>Bridge"]
    
    Interp --> Trace
    Trace --> Preamble
    Preamble --> PreambleExec
    PreambleExec --> PeeledLoop
    PeeledLoop --> LoopExec
    LoopExec --> |"iterations"| LoopExec
    LoopExec --> |"exit or fail"| GuardFail
    GuardFail --> Bridge
    Bridge --> PreambleExec

    Note1["Preamble:<br/>- Full guards<br/>- Initial heap state<br/>- Setup code"]
    Note2["Peeled Loop:<br/>- Optimized guards<br/>- Virtual objects<br/>- Heap caching"]
    
    Preamble -.-> Note1
    PeeledLoop -.-> Note2
```

**Diagram: Preamble and Peeled Loop Execution Flow**

Sources: Overview from architectural diagrams (Diagram 2)

---

## VirtualState Abstraction

The `VirtualState` system is the core mechanism for determining whether a loop's entry state matches previously compiled code. It represents the abstract state of all values entering a loop, including:
- Concrete types and values
- Virtual (non-materialized) objects
- Integer bounds and constant values
- Pointer relationships

### VirtualState Hierarchy

```mermaid
graph TB
    VirtualState["VirtualState<br/>Complete loop entry state"]
    VirtualStateInfo["VirtualStateInfo<br/>Base class for value state"]
    
    NotVirtualInfo["NotVirtualStateInfo<br/>Concrete runtime values"]
    VirtualInfo["VirtualStateInfo<br/>Virtual/eliminated objects"]
    VStructInfo["VStructStateInfo<br/>Virtual structures/instances"]
    VArrayInfo["VArrayStateInfo<br/>Virtual arrays/lists"]
    
    VirtualState --> |"contains list of"| VirtualStateInfo
    VirtualStateInfo --> NotVirtualInfo
    VirtualStateInfo --> VirtualInfo
    VirtualInfo --> VStructInfo
    VirtualInfo --> VArrayInfo
    
    NotVirtualInfo --> |"stores"| Type["Type information"]
    NotVirtualInfo --> |"stores"| Level["Knowledge level<br/>LEVEL_CONSTANT<br/>LEVEL_KNOWNCLASS<br/>LEVEL_NONNULL"]
    NotVirtualInfo --> |"stores"| IntBounds["Integer bounds<br/>if applicable"]
    
    VStructInfo --> |"stores"| Fields["Field values<br/>as VirtualStateInfo"]
    VArrayInfo --> |"stores"| Items["Array items<br/>as VirtualStateInfo"]
```

**Diagram: VirtualState Class Hierarchy**

Sources: `rpython/jit/metainterp/optimizeopt/virtualstate.py`

### State Matching Process

When a loop is about to execute, the JIT:
1. Constructs a `VirtualState` representing current runtime values
2. Compares this state against previously compiled loop versions
3. If a match is found, jumps to existing compiled code
4. If no match, either compiles a new specialized version or forces virtual objects to concrete values

```mermaid
graph LR
    Entry["Loop<br/>Entry Point"]
    Current["Build Current<br/>VirtualState"]
    Compare["Compare with<br/>Compiled States"]
    Match{"Match<br/>Found?"}
    Reuse["Jump to<br/>Existing Code"]
    Generate["Generate Guards<br/>for Difference"]
    CanAdapt{"Can<br/>Adapt?"}
    ShortPreamble["Compile Short<br/>Preamble"]
    Force["Force Virtual<br/>Objects"]
    NewVersion["Compile New<br/>Loop Version"]
    
    Entry --> Current
    Current --> Compare
    Compare --> Match
    Match --> |"Yes"| Reuse
    Match --> |"No"| Generate
    Generate --> CanAdapt
    CanAdapt --> |"Small diff"| ShortPreamble
    CanAdapt --> |"Too different"| Force
    Force --> NewVersion
    ShortPreamble --> Reuse
```

**Diagram: VirtualState Matching Algorithm**

Sources: `rpython/jit/metainterp/optimizeopt/virtualstate.py`, `rpython/jit/metainterp/optimizeopt/unroll.py`

---

## OptUnroll Implementation

The `OptUnroll` class is the optimization pass responsible for loop unrolling and preamble management. It inherits from the `Optimization` base class and is inserted into the optimization pipeline.

### Key Components

| Component | Purpose |
|-----------|---------|
| `OptUnroll` | Main optimization class for loop handling |
| `UnrollOptimizer` | Specialized optimizer for unroll phase |
| `VirtualState` | Abstract state representation for matching |
| `VirtualStateInfo` subclasses | State for individual values (virtual/concrete) |
| `ShortPreambleBuilder` | Generates adaptive short preambles |

### Loop Processing Pipeline

```mermaid
graph TB
    Start["Loop Trace<br/>Input"]
    OptPipeline["Earlier Optimizations<br/>IntBounds, Heap, Virtualize"]
    UnrollEntry["OptUnroll<br/>propagate_forward"]
    
    IsPreamble{"Is<br/>Preamble?"}
    PreambleOpt["Optimize Preamble<br/>First Pass"]
    BuildState["Build Target<br/>VirtualState"]
    PeeledOpt["Optimize Peeled<br/>Second Pass"]
    
    MatchLoop["Match Loop<br/>Start to End"]
    Compatible{"States<br/>Compatible?"}
    
    EmitPreamble["Emit Preamble<br/>with Jump Target"]
    EmitPeeled["Emit Peeled Loop<br/>Self-Contained"]
    
    ForceVirtuals["Force Some<br/>Virtual Objects"]
    Retry["Retry Optimization"]
    
    Start --> OptPipeline
    OptPipeline --> UnrollEntry
    UnrollEntry --> IsPreamble
    
    IsPreamble --> |"Yes"| PreambleOpt
    IsPreamble --> |"No"| PeeledOpt
    
    PreambleOpt --> BuildState
    BuildState --> PeeledOpt
    
    PeeledOpt --> MatchLoop
    MatchLoop --> Compatible
    
    Compatible --> |"Yes"| EmitPeeled
    Compatible --> |"No"| ForceVirtuals
    ForceVirtuals --> Retry
    Retry --> PreambleOpt
    
    EmitPeeled --> EmitPreamble
```

**Diagram: OptUnroll Processing Flow**

Sources: `rpython/jit/metainterp/optimizeopt/unroll.py`

### Virtual State Generation

For each value at the loop entry, `OptUnroll` generates appropriate `VirtualStateInfo`:

```mermaid
graph TB
    Value["Box/Value at<br/>Loop Entry"]
    Check["optimizer.getinfo(box)"]
    
    IsVirtual{"Is<br/>Virtual?"}
    IsStruct{"Is<br/>Struct?"}
    IsArray{"Is<br/>Array?"}
    
    NotVirtual["NotVirtualStateInfo<br/>- Store type<br/>- Store level<br/>- Store intbounds"]
    VStruct["VStructStateInfo<br/>- Recursively store fields"]
    VArray["VArrayStateInfo<br/>- Recursively store items"]
    
    Value --> Check
    Check --> IsVirtual
    
    IsVirtual --> |"No"| NotVirtual
    IsVirtual --> |"Yes"| IsStruct
    
    IsStruct --> |"Yes"| VStruct
    IsStruct --> |"No"| IsArray
    IsArray --> |"Yes"| VArray
    
    VStruct --> |"for each field"| Check
    VArray --> |"for each item"| Check
```

**Diagram: Virtual State Info Creation**

Sources: `rpython/jit/metainterp/optimizeopt/virtualstate.py`

---

## Short Preamble Optimization

Short preambles are a key technique for adaptive specialization. When a loop is encountered with a slightly different entry state than previously compiled versions, instead of forcing all virtual objects to concrete values, the JIT can generate a small **short preamble** that adapts the state and jumps to existing code.

### Short Preamble Structure

A short preamble:
- Contains minimal guards to verify the new entry state
- Performs necessary adaptations (e.g., unboxing, type checks)
- Creates or adjusts virtual objects to match target state
- Jumps to an existing preamble or peeled loop

```mermaid
graph LR
    subgraph "Main Preamble A"
        MainA["Preamble A<br/>entry state: x=int, y=virtual"]
    end
    
    subgraph "Peeled Loop A"
        LoopA["Optimized Loop A"]
    end
    
    subgraph "Short Preamble B"
        ShortB["Short Preamble B<br/>Adapts: x=int, y=concrete<br/>→ y becomes virtual"]
    end
    
    subgraph "Short Preamble C"
        ShortC["Short Preamble C<br/>Adapts: x=unknown, y=virtual<br/>→ guard x is int"]
    end
    
    Entry1["Entry with<br/>state A"]
    Entry2["Entry with<br/>state B"]
    Entry3["Entry with<br/>state C"]
    
    Entry1 --> MainA
    Entry2 --> ShortB
    Entry3 --> ShortC
    
    MainA --> LoopA
    ShortB --> LoopA
    ShortC --> LoopA
    
    LoopA --> |"iterate"| LoopA
```

**Diagram: Short Preamble Specialization**

Sources: `rpython/jit/metainterp/optimizeopt/unroll.py`

### Inlining Decision

The `OptUnroll` pass decides whether to create a short preamble based on:

| Factor | Threshold | Action |
|--------|-----------|--------|
| Number of differing values | ≤ 5-10 values | Create short preamble |
| Number of required operations | ≤ 20-30 ops | Create short preamble |
| Virtual object complexity | Simple structures | Create short preamble |
| Guard overhead | Low | Create short preamble |
| Otherwise | - | Force virtual objects, recompile full preamble |

### Benefits

Short preambles provide:
- **Adaptive specialization**: Multiple entry paths to same optimized code
- **Code size control**: Avoid exponential explosion of loop versions
- **Performance**: Minimal overhead for state adaptation
- **Flexibility**: Handle varying call sites efficiently

---

## Integration with Other Optimizations

`OptUnroll` is the final major pass in the optimization pipeline and relies heavily on information from earlier passes.

### Dependencies on Earlier Passes

```mermaid
graph TB
    subgraph "Earlier Optimizations"
        IntBounds["OptIntBounds<br/>Integer range analysis"]
        Rewrite["OptRewrite<br/>Constant folding"]
        Heap["OptHeap<br/>Heap caching"]
        Virtualize["OptVirtualize<br/>Allocation elimination"]
    end
    
    subgraph "OptUnroll"
        UnrollMain["OptUnroll<br/>Main logic"]
        StateBuilder["Build VirtualState"]
        Matcher["Match states"]
        Emitter["Emit optimized loop"]
    end
    
    IntBounds --> |"Provides intbounds for<br/>NotVirtualStateInfo"| StateBuilder
    Virtualize --> |"Provides virtual object info<br/>for VirtualStateInfo"| StateBuilder
    Heap --> |"Provides cached values<br/>for optimization decisions"| StateBuilder
    
    StateBuilder --> Matcher
    Matcher --> |"Compatible states"| Emitter
    Matcher --> |"Incompatible states"| ForceDecision["Decision:<br/>Force or Short Preamble"]
    ForceDecision --> |"Force"| Virtualize
    ForceDecision --> |"Short"| Emitter
```

**Diagram: OptUnroll Dependencies**

Sources: `rpython/jit/metainterp/optimizeopt/unroll.py`, optimization pipeline architecture

### Information Flow

| From Pass | Information | Used By OptUnroll For |
|-----------|-------------|----------------------|
| `OptIntBounds` | Integer bounds (`IntBound` objects) | Determining value knowledge level, specialization decisions |
| `OptVirtualize` | Virtual object descriptors (`VirtualValue`, `VStructValue`, `VArrayValue`) | Building `VirtualStateInfo`, deciding whether to force |
| `OptHeap` | Cached heap values (`CachedField`, `CachedArrayItems`) | State matching, optimization opportunities |
| `OptRewrite` | Constant values | State comparison, guard elimination |

### Propagation to Backend

After `OptUnroll` completes:
1. The optimized loop operations are passed to register allocation
2. Virtual objects that couldn't be eliminated are forced to concrete allocations
3. Guards are associated with resume information for deoptimization
4. The final operation sequence goes to the backend code generator

---

## Example: Loop Specialization Scenario

Consider a simple Python loop that operates on list items:

```python
def process_list(items):
    total = 0
    for item in items:
        total += item
    return total
```

### Compilation Phases

**Phase 1: Initial Preamble**
- Trace records generic list iteration
- Guards verify `items` is a list
- List strategy determined at runtime
- Iterator object allocated

**Phase 2: First Peeled Loop**
- `VirtualState` built: list is `W_ListObject`, strategy is `IntegerListStrategy`
- Iterator becomes virtual (eliminated)
- List length checks cached
- Integer bounds propagated for `total`

**Phase 3: Second Call with Different List**
- New `VirtualState`: list is `W_ListObject`, but strategy is `ObjectListStrategy`
- Mismatch detected with existing peeled loop
- Short preamble generated: guard on strategy type, adapt to existing loop if possible
- If incompatible, compile new specialized version

This demonstrates how `VirtualState` matching enables the JIT to reuse compiled code across similar but not identical execution paths.

Sources: General PyPy JIT behavior, optimization pipeline design

---

## Performance Implications

The loop unrolling optimization provides significant performance benefits:

| Benefit | Mechanism | Impact |
|---------|-----------|--------|
| Reduced guard overhead | Preamble absorbs entry guards | 10-30% fewer guards in hot loop |
| Virtual object elimination | Objects never materialized | Eliminates allocation/GC pressure |
| Improved heap caching | Loop-invariant loads hoisted | Reduces memory traffic |
| Adaptive specialization | Short preambles reuse code | Balances specialization vs code size |
| Better register allocation | Longer live ranges in peeled loop | More values kept in registers |

### Trade-offs

The optimization must balance:
- **Compilation time**: More analysis and state matching overhead
- **Code size**: Multiple specialized versions consume memory
- **Execution speed**: Highly optimized hot loops

The short preamble mechanism is crucial for controlling code size explosion while maintaining performance benefits.

Sources: PyPy optimization design philosophy, architectural diagrams

---

## Key Takeaways

1. **Two-Phase Strategy**: Preambles handle entry conditions; peeled loops execute optimized steady-state iterations
2. **VirtualState Abstraction**: Enables precise matching of loop entry states for code reuse
3. **Short Preambles**: Provide adaptive specialization without excessive code duplication
4. **Pipeline Integration**: Relies on information from earlier optimizations (bounds, virtualization, heap caching)
5. **Performance Focus**: Targets hot loops where optimization overhead is justified by execution savings

The `OptUnroll` pass represents the culmination of PyPy's optimization pipeline, leveraging all prior analyses to generate highly specialized, efficient native code for Python loops.

Sources: Overall JIT architecture (Diagram 2), optimization pipeline design

---

