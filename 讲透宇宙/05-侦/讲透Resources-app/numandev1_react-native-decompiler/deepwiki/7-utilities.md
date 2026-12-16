<!-- source: DeepWiki mcp.deepwiki.com · repo numandev1/react-native-decompiler · page 7 Utilities · fetched 2026-11-16 -->

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/util/arrayMap.ts](src/util/arrayMap.ts)
- [src/util/bindingArrayMap.ts](src/util/bindingArrayMap.ts)
- [src/util/performanceTracker.ts](src/util/performanceTracker.ts)
- [src/util/progressBar.ts](src/util/progressBar.ts)

</details>



The `react-native-decompiler` codebase utilizes several shared utility classes to manage complex data structures and provide cross-cutting concerns like performance monitoring and CLI feedback. These utilities are designed to support the specific needs of AST traversal and high-volume module processing.

### System Utility Overview

The following diagram illustrates how these utility classes are integrated into the system's execution flow.

**Utility Integration Map**
```mermaid
graph TD
    subgraph "Execution & Monitoring"
        [Router] --> [PerformanceTracker]
        [Router] --> [ProgressBar]
        [PerformanceTracker] -- "measures" --> [PluginPasses]
    end

    subgraph "Data Structures"
        [BindingArrayMap] -- "uses" --> [ArrayMap]
        [DecompilerPlugins] -- "store bindings" --> [BindingArrayMap]
        [ModuleParsers] -- "collect values" --> [ArrayMap]
    end

    style [PerformanceTracker] stroke-dasharray: 5 5
    style [ProgressBar] stroke-dasharray: 5 5
```
Sources: [src/util/performanceTracker.ts:19-21](), [src/util/progressBar.ts:18-21](), [src/util/bindingArrayMap.ts:22-24]()

---

### Collection Utilities
The project implements specialized Map structures to handle cases where a single key must map to multiple values, a common requirement when tracking variable bindings or module dependencies.

*   **`ArrayMap<K, V>`**: A wrapper around the native `Map` that automatically initializes an empty array for new keys. It provides a `push(key, value)` method to simplify multi-value collection [src/util/arrayMap.ts:19-48]().
*   **`BindingArrayMap<V>`**: A more complex implementation designed specifically for Babel `Binding` objects. It uses a two-tier indexing system (based on identifier names and internal binding references) to disambiguate different scopes that might share the same variable name [src/util/bindingArrayMap.ts:22-60]().

For details on API usage and internal indexing, see **[Collection Utilities](#7.1)**.

Sources: [src/util/arrayMap.ts:19-31](), [src/util/bindingArrayMap.ts:22-42]()

---

### Performance & Progress Utilities
To handle large-scale decompilation of production bundles, the tool includes mechanisms for measuring execution time and providing visual feedback to the user.

*   **`PerformanceTracker`**: A base class that provides high-resolution timing via `perf_hooks`. It supports starting, pausing, unpausing, and stopping timers using unique tags [src/util/performanceTracker.ts:19-61](). It is globally controlled via a static `enabled` flag, typically toggled by the `-p` CLI argument [src/util/performanceTracker.ts:21-29]().
*   **`ProgressBar`**: A singleton wrapper for `cli-progress` that manages the visual status bar during long-running operations like the `Router`'s module traversal [src/util/progressBar.ts:18-28]().

For details on how these metrics integrate with the Router's `traverseTimeTaken` and `recrawlTimeTaken`, see **[Performance & Progress Utilities](#7.2)**.

Sources: [src/util/performanceTracker.ts:19-67](), [src/util/progressBar.ts:18-62]()

---

### Class Hierarchy and Code Entities

The following diagram maps the natural language concepts of "Tracking" and "Mapping" to the specific classes and methods found in the `src/util/` directory.

**Utility Entity Mapping**
```mermaid
classDiagram
    class PerformanceTracker {
        <<Utility>>
        -static enabled: boolean
        -tag: string
        #startTimer(tag)
        #pauseTimer(tag)
        #stopTimer(tag)
    }

    class ProgressBar {
        <<Singleton>>
        -static instance: ProgressBar
        +start(startValue, total)
        +increment(amount)
        +stop()
    }

    class ArrayMap {
        <<DataStructure>>
        -map: Map
        +push(key, value)
        +get(key)
        +forEachElement(key, fn)
    }

    class BindingArrayMap {
        <<DataStructure>>
        -map: ArrayMap
        -innerBindingMap: ArrayMap
        +push(key, value)
        -findBindingIndex(binding)
    }

    BindingArrayMap ..> ArrayMap : uses
```
Sources: [src/util/performanceTracker.ts:19-67](), [src/util/progressBar.ts:18-62](), [src/util/arrayMap.ts:19-89](), [src/util/bindingArrayMap.ts:22-90]()

---

