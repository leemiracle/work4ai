<!-- source: DeepWiki mcp.deepwiki.com · repo fcavallarin/wirebrowser · page 5 Memory Analysis · fetched 2026-11-16 -->

# Memory Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/BDHS-Origin-Trace.md](docs/BDHS-Origin-Trace.md)
- [docs/index.md](docs/index.md)

</details>



## Purpose and Scope

This document provides an overview of Wirebrowser's memory analysis capabilities, which enable deep inspection of JavaScript heap memory in Chromium-based browser instances. The memory system offers three distinct analysis modes—Live Object Search, Heap Snapshots, and Origin Trace (BDHS)—each designed for specific investigation scenarios. All three modes share a common Object Similarity Engine for structural comparison.

For detailed information on each analysis mode, see:
- Live Object Search: [#5.1](#5.1)
- Heap Snapshots: [#5.2](#5.2)
- Origin Trace (BDHS): [#5.3](#5.3)
- Object Similarity Engine: [#5.4](#5.4)

---

## Three Analysis Modes

The Memory module provides three complementary approaches to JavaScript memory analysis, each with distinct capabilities and constraints:

| Mode | Timing | Target | Patching | Primary Use Case |
|------|--------|--------|----------|------------------|
| **Live Object Search** | Runtime | Objects only | ✅ Yes | Find and modify live objects in memory |
| **Heap Snapshots** | Point-in-time | Objects + primitives | ❌ No | Search complete heap state including strings |
| **Origin Trace (BDHS)** | Temporal (multi-snapshot) | Objects + primitives | ❌ No | Trace when and where values first appear |

### Live Object Search

Scans the active JavaScript heap via Chrome DevTools Protocol's `Runtime` domain. Supports regex, structural, and similarity-based searches. Enables runtime patching—the ability to modify object properties while the application runs.

**Key constraint**: Cannot detect primitives (strings, numbers) due to V8 internals. Only objects with identity are searchable.

### Heap Snapshots

Captures a complete V8 heap snapshot using `HeapProfiler.takeHeapSnapshot`. Includes all objects, primitives, closure-captured values, and unreachable nodes. Enables search for strings and primitive values that Live Object Search cannot detect.

**Key constraint**: Read-only. Snapshots represent frozen memory state at capture time.

### Origin Trace (BDHS)

Performs step-out debugger execution, capturing heap snapshots at each function boundary. Searches each snapshot to identify when a target value first appears. Maps origins to user-land functions while filtering framework internals.

**Key capability**: Provides temporal dimension. Answers "when did this value first exist?" and "which function introduced it?"

Sources: [README.md:18-30](), [docs/BDHS-Origin-Trace.md:218-246]()

---

## Memory Module Architecture

The following diagram shows how the Memory module integrates with Wirebrowser's core architecture:

```mermaid
graph TB
    subgraph "Renderer Process (React)"
        MemoryUI["Memory UI Component"]
        UserActions["User Actions<br/>(search, patch, BDHS)"]
    end
    
    subgraph "Main Process Communication"
        UIEventsBus["UI Events Bus<br/>(IPC Channel)"]
    end
    
    subgraph "Main Process - Memory Module"
        MemoryModule["Memory Module"]
        
        subgraph "Analysis Modes"
            LiveSearch["Live Object Search"]
            SnapshotAnalysis["Heap Snapshot Analysis"]
            BDHS["Origin Trace (BDHS)"]
        end
        
        subgraph "Shared Infrastructure"
            SimilarityEngine["Object Similarity Engine"]
            Tokenizer["Object Tokenizer"]
            JaccardSim["Jaccard Similarity"]
            DiceSim["Dice/Fuzzy Similarity"]
            SimHashGen["SimHash Generator"]
        end
    end
    
    subgraph "Browser Control Layer"
        PagesMgr["Pages Manager"]
        CDPSessions["CDP Sessions"]
    end
    
    subgraph "Browser Instance"
        Browser["Chromium Browser"]
        RuntimeDomain["Runtime Domain"]
        HeapProfiler["HeapProfiler Domain"]
        DebuggerDomain["Debugger Domain"]
    end
    
    UserActions --> MemoryUI
    MemoryUI --> UIEventsBus
    UIEventsBus --> MemoryModule
    
    MemoryModule --> LiveSearch
    MemoryModule --> SnapshotAnalysis
    MemoryModule --> BDHS
    
    LiveSearch --> SimilarityEngine
    SnapshotAnalysis --> SimilarityEngine
    BDHS --> SimilarityEngine
    
    SimilarityEngine --> Tokenizer
    Tokenizer --> JaccardSim
    Tokenizer --> DiceSim
    Tokenizer --> SimHashGen
    
    LiveSearch --> PagesMgr
    SnapshotAnalysis --> PagesMgr
    BDHS --> PagesMgr
    
    PagesMgr --> CDPSessions
    
    LiveSearch --> RuntimeDomain
    SnapshotAnalysis --> HeapProfiler
    BDHS --> HeapProfiler
    BDHS --> DebuggerDomain
    
    CDPSessions --> Browser
    RuntimeDomain --> Browser
    HeapProfiler --> Browser
    DebuggerDomain --> Browser
    
    MemoryModule -.reports results.-> UIEventsBus
    UIEventsBus -.updates.-> MemoryUI
```

**Memory Module Integration**

The Memory module operates in the Electron main process and communicates with the React UI via the UI Events bus (IPC). All three analysis modes access the browser through the Pages Manager, which maintains CDP session mappings. Each mode uses different CDP domains:

- **Live Object Search**: `Runtime.queryObjects`, `Runtime.getProperties`
- **Heap Snapshots**: `HeapProfiler.takeHeapSnapshot`
- **Origin Trace (BDHS)**: `Debugger.stepOut`, `HeapProfiler.takeHeapSnapshot`

Sources: [README.md:8-33](), High-level system diagrams (Diagram 3)

---

## Data Flow: Memory Search Operation

This diagram illustrates the typical flow for a memory search operation:

```mermaid
sequenceDiagram
    participant User
    participant MemoryUI as "Memory UI<br/>(Renderer)"
    participant UIEvents as "UI Events Bus"
    participant MemoryMod as "Memory Module<br/>(Main Process)"
    participant PagesMgr as "Pages Manager"
    participant CDP as "CDP Session"
    participant Browser
    participant SimilarityEngine as "Similarity Engine"
    
    User->>MemoryUI: Initiate search<br/>(value, mode, tabId)
    MemoryUI->>UIEvents: Dispatch memory.search event
    UIEvents->>MemoryMod: Route to Memory Module
    
    alt Live Object Search
        MemoryMod->>PagesMgr: Get CDP session for tabId
        PagesMgr->>CDP: Return active session
        MemoryMod->>CDP: Runtime.queryObjects()
        CDP->>Browser: Execute heap scan
        Browser->>CDP: Return object references
        CDP->>MemoryMod: Object results
        
        opt Similarity search requested
            MemoryMod->>SimilarityEngine: Compare objects
            SimilarityEngine->>MemoryMod: Filtered results
        end
        
    else Heap Snapshot
        MemoryMod->>PagesMgr: Get CDP session for tabId
        PagesMgr->>CDP: Return active session
        MemoryMod->>CDP: HeapProfiler.takeHeapSnapshot()
        CDP->>Browser: Capture heap
        Browser->>CDP: Stream snapshot data
        CDP->>MemoryMod: Parsed snapshot
        MemoryMod->>MemoryMod: Search snapshot nodes
        
        opt Similarity search
            MemoryMod->>SimilarityEngine: Compare objects
            SimilarityEngine->>MemoryMod: Filtered results
        end
        
    else Origin Trace (BDHS)
        MemoryMod->>PagesMgr: Get CDP session for tabId
        PagesMgr->>CDP: Return active session
        MemoryMod->>CDP: Debugger.setBreakpoint()<br/>on user event
        User->>Browser: Trigger event
        Browser->>CDP: Breakpoint hit
        MemoryMod->>CDP: Debugger.stepOut()
        
        loop For each function boundary
            Browser->>CDP: Paused at return
            MemoryMod->>CDP: HeapProfiler.takeHeapSnapshot()
            CDP->>Browser: Capture heap
            Browser->>CDP: Snapshot data
            MemoryMod->>MemoryMod: Search snapshot
            MemoryMod->>SimilarityEngine: Compare objects
            
            alt Target found
                MemoryMod->>MemoryMod: Record origin snapshot
                MemoryMod->>CDP: Continue with tolerance window
            else Target not found
                MemoryMod->>CDP: Debugger.stepOut()
            end
        end
    end
    
    MemoryMod->>UIEvents: Dispatch memory.results
    UIEvents->>MemoryUI: Update UI with results
    MemoryUI->>User: Display results
```

**Search Flow Characteristics**

Each mode follows a different execution pattern:
- **Live Object Search**: Single CDP call, immediate results
- **Heap Snapshots**: Capture once, search locally
- **BDHS**: Iterative stepping with snapshot capture at each pause

All modes integrate the Object Similarity Engine when structural or shape-based searches are requested.

Sources: [docs/BDHS-Origin-Trace.md:55-151](), High-level system diagrams (Diagram 3)

---

## Mode Comparison: Capabilities Matrix

| Feature | Live Object Search | Heap Snapshots | Origin Trace (BDHS) |
|---------|-------------------|----------------|---------------------|
| **Search primitives** | ❌ No (V8 limitation) | ✅ Yes | ✅ Yes |
| **Search objects** | ✅ Yes | ✅ Yes | ✅ Yes |
| **Find closure-captured values** | ❌ Limited | ✅ Yes | ✅ Yes |
| **Runtime patching** | ✅ Yes | ❌ No | ❌ No |
| **Temporal tracking** | ❌ No | ❌ No | ✅ Yes |
| **Function-level origin mapping** | ❌ No | ❌ No | ✅ Yes |
| **Structural similarity** | ✅ Yes | ✅ Yes | ✅ Yes |
| **Performance** | Fast (single scan) | Medium (parse overhead) | Slow (multiple captures) |
| **Memory overhead** | Low | Medium | High |
| **Real-time updates** | ✅ Yes | ❌ No | ❌ No |

### When to Use Each Mode

**Use Live Object Search when:**
- Need to find objects by structure or pattern in real-time
- Want to modify object state without reloading the page
- Investigating state machines, config objects, or handlers
- Need interactive exploration of live heap

**Use Heap Snapshots when:**
- Searching for strings or primitive values (tokens, IDs, URLs)
- Need to find closure-captured variables
- Want to analyze memory at a specific moment
- Investigating memory leaks or object retention

**Use Origin Trace (BDHS) when:**
- Need to know where a value was created
- Tracing data flow through framework layers
- Investigating minified/bundled code
- Analyzing temporal state evolution
- Need to map values to user-land functions

Sources: [docs/BDHS-Origin-Trace.md:218-246](), [README.md:18-30]()

---

## Code Structure

The Memory subsystem consists of backend analysis logic and frontend UI components. The following diagram maps conceptual components to code entities:

```mermaid
graph TB
    subgraph "Frontend Components"
        MemoryJSX["src/ui/memory.jsx<br/>Main Memory UI"]
        LiveSearchUI["Live Search Panel"]
        SnapshotUI["Snapshot Search Panel"]
        BDHSPanel["BDHS/Origin Trace Panel"]
        ResultsDisplay["Results Display<br/>Table + Details"]
    end
    
    subgraph "Backend Memory Logic"
        MemoryModule["lib/memory.js<br/>Memory Module Core"]
        LiveSearchBackend["Live Object Search<br/>Implementation"]
        SnapshotParser["Snapshot Parser<br/>Heap Analysis"]
        BDHSEngine["BDHS Engine<br/>Debugger + Snapshots"]
    end
    
    subgraph "Shared Analysis Infrastructure"
        SimilarityModule["lib/similarity.js<br/>Similarity Engine"]
        TokenizerFunc["tokenize()<br/>Object Tokenization"]
        JaccardFunc["jaccardSimilarity()"]
        DiceFunc["diceSimilarity()"]
        SimHashFunc["generateSimHash()"]
    end
    
    subgraph "CDP Interaction Layer"
        PagesManager["lib/pages.js<br/>Pages Manager"]
        CDPClient["CDP Client Sessions"]
    end
    
    MemoryJSX --> LiveSearchUI
    MemoryJSX --> SnapshotUI
    MemoryJSX --> BDHSPanel
    MemoryJSX --> ResultsDisplay
    
    LiveSearchUI -.IPC.-> MemoryModule
    SnapshotUI -.IPC.-> MemoryModule
    BDHSPanel -.IPC.-> MemoryModule
    
    MemoryModule --> LiveSearchBackend
    MemoryModule --> SnapshotParser
    MemoryModule --> BDHSEngine
    
    LiveSearchBackend --> SimilarityModule
    SnapshotParser --> SimilarityModule
    BDHSEngine --> SimilarityModule
    
    SimilarityModule --> TokenizerFunc
    TokenizerFunc --> JaccardFunc
    TokenizerFunc --> DiceFunc
    TokenizerFunc --> SimHashFunc
    
    LiveSearchBackend --> PagesManager
    SnapshotParser --> PagesManager
    BDHSEngine --> PagesManager
    
    PagesManager --> CDPClient
```

**Code Organization**

While exact file paths would require codebase inspection, the typical structure follows Electron conventions:

- **Frontend**: React components in `src/ui/` for rendering search interfaces and results
- **Backend**: Memory analysis logic in `lib/` or similar, handling CDP communication
- **Shared**: Similarity engine used across all modes, likely in a dedicated module

Key functions typically include:
- Object serialization for display
- Snapshot parsing and node traversal
- Debugger control for BDHS stepping
- Similarity computation (Jaccard, Dice, SimHash)

Sources: High-level system diagrams (Diagram 3)

---

## Object Similarity Engine Integration

All three analysis modes share the Object Similarity Engine, enabling consistent structural comparison across live memory, snapshots, and temporal BDHS traces.

```mermaid
graph LR
    subgraph "Analysis Modes (Consumers)"
        LiveSearch["Live Object Search"]
        SnapshotSearch["Snapshot Search"]
        BDHSSearch["BDHS Search"]
    end
    
    subgraph "Similarity Engine"
        Interface["compare(obj1, obj2)"]
        
        subgraph "Algorithms"
            Tokenizer["Tokenizer<br/>Extract structure"]
            Jaccard["Jaccard Similarity<br/>Token set comparison"]
            Dice["Dice/Fuzzy<br/>Key matching"]
            SimHash["SimHash<br/>Locality-sensitive hash"]
        end
        
        Hybrid["Hybrid Metric<br/>Combined score"]
    end
    
    LiveSearch --> Interface
    SnapshotSearch --> Interface
    BDHSSearch --> Interface
    
    Interface --> Tokenizer
    Tokenizer --> Jaccard
    Tokenizer --> Dice
    Tokenizer --> SimHash
    
    Jaccard --> Hybrid
    Dice --> Hybrid
    SimHash --> Hybrid
    
    Hybrid --> Interface
```

**Hybrid Similarity Approach**

Pure SimHash performs poorly on small or sparse JavaScript objects. The hybrid engine combines:

1. **Jaccard similarity**: Set-based comparison of structural tokens (keys, value types)
2. **Dice/fuzzy similarity**: Fuzzy matching of nested key paths
3. **SimHash**: Locality-sensitive hashing for large objects

This enables robust matching for:
- Small state objects (where SimHash alone fails)
- Deeply nested structures (where token sets alone are insufficient)
- Object families with slight variations (tolerant matching)

The same similarity API is exposed to all three analysis modes, enabling seamless cross-mode queries like:
- "Find all objects shaped like this one" (Live Search)
- "Search snapshot for similar objects" (Snapshot)
- "Trace first appearance of this object family" (BDHS)

Sources: [docs/BDHS-Origin-Trace.md:179-215](), [README.md:31-33]()

---

## Common Investigation Patterns

### Pattern 1: Find → Trace → Patch

**Scenario**: Unknown value appears in application behavior

1. **Find**: Use Live Object Search to locate the value in memory
2. **Trace**: Reload page, run BDHS to identify where it's created
3. **Patch**: Use Live Search to modify related objects and test hypotheses

**Example use case**: Tracing a JWT-like token in request headers

### Pattern 2: Snapshot → Similarity → Temporal

**Scenario**: Investigate object state evolution

1. **Snapshot**: Capture heap at specific moment
2. **Similarity**: Find structurally similar objects
3. **Temporal**: Run BDHS using similarity signature to trace origins

**Example use case**: Finding where configuration objects are initialized

### Pattern 3: Live Scan → Runtime Modification

**Scenario**: Test edge cases without UI interaction

1. **Live Scan**: Find state machine or config object
2. **Modify**: Patch properties to simulate error conditions
3. **Observe**: Watch application behavior change in real-time

**Example use case**: Security testing, bypassing client-side checks

### Pattern 4: BDHS Tolerance Window

**Scenario**: Understanding value creation context

1. **Trigger**: Start BDHS with target value
2. **Capture**: BDHS finds first match and captures N snapshots before/after
3. **Analyze**: Review tolerance window to see precursor data structures

**Example use case**: Identifying which functions prepare data before final state

Sources: [docs/BDHS-Origin-Trace.md:273-391](), [README.md:18-29]()

---

## Performance Characteristics

| Operation | Performance Impact | Recommendations |
|-----------|-------------------|-----------------|
| **Live Object Search** | Low-Medium | Fast for targeted searches; slower for broad scans |
| **Heap Snapshot Capture** | Medium-High | Pauses execution briefly; larger heaps take longer |
| **Snapshot Search** | Low | Fast after initial parse; in-memory operation |
| **BDHS Execution** | High | Multiple snapshots + stepping; expect significant overhead |
| **Similarity Computation** | Medium | Depends on object size and complexity |

**Memory Overhead**

- **Live Search**: Minimal (references only)
- **Single Snapshot**: ~50-500MB depending on application size
- **BDHS**: N × snapshot size (can exceed 1GB for long traces)

**Best Practices**

- Use Live Search for interactive exploration
- Use Snapshots when primitives are needed
- Use BDHS selectively on specific user interactions
- Configure BDHS tolerance window to balance context vs. overhead
- Filter results using similarity thresholds to reduce noise

Sources: [docs/BDHS-Origin-Trace.md:55-70]()

---

## Limitations and Constraints

### Live Object Search Limitations

- **Cannot detect primitives**: V8 does not expose primitive identity via Runtime domain
- **Limited closure visibility**: Only reachable objects are found
- **Performance**: Full heap scans on large applications can be slow

### Heap Snapshot Limitations

- **Read-only**: Cannot modify values in snapshots
- **Capture overhead**: Heap snapshots pause execution
- **Memory cost**: Large snapshots consume significant memory

### BDHS Limitations

- **Function-level granularity**: Cannot pinpoint exact line of origin due to CDP stepping
- **Heuristic handler detection**: Not fully deterministic; works best on common frameworks
- **Not a complete trace**: Step-out creates sparse timeline, not instruction-level trace
- **Performance**: Multiple snapshots make BDHS slow for long executions
- **Framework filtering**: Blackboxing heuristics may miss some framework code

### General Constraints

- **V8-specific**: Features depend on Chrome DevTools Protocol and V8 internals
- **Framework compatibility**: Some SPAs may interfere with debugger attachment
- **Async boundaries**: BDHS follows synchronous step-out, may miss async transitions

Sources: [docs/BDHS-Origin-Trace.md:31-52](), [docs/BDHS-Origin-Trace.md:244-246]()

---

## Integration with Other Modules

The Memory module integrates with other Wirebrowser subsystems:

| Integration Point | Purpose | Related Page |
|------------------|---------|--------------|
| **Network Module** | Correlate request/response payloads with memory objects | [#4](#4) |
| **Automation** | Run scripts to trigger conditions for memory analysis | [#6](#6) |
| **API Collection** | Extract values from memory to populate API requests | [#7](#7) |
| **Pages Manager** | Track which browser page/tab to analyze | [#11.1](#11.1) |
| **Settings** | Configure memory analysis behavior and help visibility | [#9](#9) |

### Cross-Module Workflows

**Network → Memory**: When suspicious data appears in network traffic, use Memory to trace its origin

**Memory → Automation**: Patch objects found via Live Search, then run automation scripts to validate behavior

**BDHS → API Collection**: Extract values discovered via Origin Trace and add to API request templates

Sources: High-level system diagrams (Diagram 2), [README.md:108-126]()

---

## Summary

Wirebrowser's Memory Analysis system provides three complementary modes for JavaScript heap inspection:

1. **Live Object Search**: Real-time scanning and runtime patching of live objects
2. **Heap Snapshots**: Point-in-time analysis including primitives and closure-captured values
3. **Origin Trace (BDHS)**: Temporal multi-snapshot analysis to identify value origins

All modes share a Hybrid Structural Similarity Engine that enables shape-based searches and cross-modal queries. This architecture supports investigation workflows that combine finding, tracing, and patching—capabilities traditional debuggers cannot provide in framework-heavy, async-intensive applications.

For implementation details on each mode, see the child pages: [#5.1](#5.1), [#5.2](#5.2), [#5.3](#5.3), [#5.4](#5.4).

Sources: [README.md:8-33](), [docs/BDHS-Origin-Trace.md:1-448](), High-level system diagrams

---

