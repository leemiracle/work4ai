<!-- source: DeepWiki mcp.deepwiki.com · repo joxeankoret/pigaios · page 9 Utilities and Helpers · fetched 2026-11-16 -->

# Utilities and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exporters/terminalsize.py](exporters/terminalsize.py)
- [others/__init__.py](others/__init__.py)
- [others/py3compat.py](others/py3compat.py)
- [others/tarjan_sort.py](others/tarjan_sort.py)

</details>



This document describes the supporting utility modules used throughout the Pigaios codebase. These utilities provide cross-platform functionality, graph algorithms, and compatibility layers that enable the core systems to operate reliably across different environments and Python versions.

The utilities covered here are:
- **Graph algorithms** - Tarjan's strongly connected components and topological sorting for loop detection
- **Terminal size detection** - Cross-platform console dimension detection for display formatting
- **Python 2/3 compatibility** - Type definitions to support both Python versions

For information about the core matching algorithms, see [Matching Engine](#6). For details on the source and binary feature extraction processes, see [Source Code Processing](#4) and [Binary Analysis with IDA Pro](#5).

**Sources:** [others/tarjan_sort.py:1-103](), [exporters/terminalsize.py:1-93](), [others/py3compat.py:1-8]()

## Utility Module Overview

The following diagram shows how these utility modules integrate into the larger Pigaios system:

```mermaid
graph TB
    subgraph "Graph Algorithms"
        TARJAN["tarjan_sort.py"]
        SCC["strongly_connected_components()"]
        TOPO["topological_sort()"]
        ROBUST["robust_topological_sort()"]
    end
    
    subgraph "Terminal Utilities"
        TERM["terminalsize.py"]
        GETSIZE["get_terminal_size()"]
        LINUX["_get_terminal_size_linux()"]
        WIN["_get_terminal_size_windows()"]
        TPUT["_get_terminal_size_tput()"]
    end
    
    subgraph "Compatibility Layer"
        PY3["py3compat.py"]
        TYPES["INTEGER_TYPES"]
        LONG["long type handling"]
    end
    
    subgraph "Usage in Main Systems"
        BINEXP["sourcexp_ida.py<br/>Loop Detection"]
        CHOOSER["sourceimp_ida.py<br/>CDiffChooser Display"]
        CLANGEXP["clang_exporter.py<br/>Type Handling"]
    end
    
    TARJAN --> SCC
    TARJAN --> TOPO
    SCC --> ROBUST
    TOPO --> ROBUST
    
    TERM --> GETSIZE
    GETSIZE --> LINUX
    GETSIZE --> WIN
    GETSIZE --> TPUT
    
    PY3 --> TYPES
    PY3 --> LONG
    
    ROBUST --> BINEXP
    GETSIZE --> CHOOSER
    TYPES --> CLANGEXP
```

**Sources:** [others/tarjan_sort.py:1-103](), [exporters/terminalsize.py:1-93](), [others/py3compat.py:1-8]()

## Graph Algorithms

The `others/tarjan_sort.py` module provides graph traversal algorithms essential for analyzing control flow in binaries. These algorithms are primarily used during binary feature extraction to detect loops and cycles in function control flow graphs.

### Algorithm Implementation

```mermaid
graph TB
    INPUT["Graph Dictionary<br/>node -> [successors]"]
    
    subgraph "strongly_connected_components()"
        SCC_VISIT["visit(node)<br/>Recursive DFS"]
        SCC_STACK["Stack for<br/>component tracking"]
        SCC_LOW["low[] dict<br/>tracks visit order"]
        SCC_RESULT["Returns:<br/>list of components"]
        
        SCC_VISIT --> SCC_STACK
        SCC_VISIT --> SCC_LOW
        SCC_STACK --> SCC_RESULT
    end
    
    subgraph "topological_sort()"
        TOPO_COUNT["count[] dict<br/>incoming edges"]
        TOPO_READY["ready[] queue<br/>zero-degree nodes"]
        TOPO_RESULT["Returns:<br/>sorted node list"]
        
        TOPO_COUNT --> TOPO_READY
        TOPO_READY --> TOPO_RESULT
    end
    
    subgraph "robust_topological_sort()"
        ROBUST_SCC["1. Find SCCs"]
        ROBUST_GRAPH["2. Build component graph"]
        ROBUST_TOPO["3. Topological sort"]
        ROBUST_RESULT["Returns:<br/>sorted components"]
        
        ROBUST_SCC --> ROBUST_GRAPH
        ROBUST_GRAPH --> ROBUST_TOPO
        ROBUST_TOPO --> ROBUST_RESULT
    end
    
    INPUT --> SCC_VISIT
    INPUT --> TOPO_COUNT
    INPUT --> ROBUST_SCC
```

**Sources:** [others/tarjan_sort.py:8-88]()

### Strongly Connected Components

The `strongly_connected_components()` function implements Tarjan's algorithm to identify cycles in directed graphs. This is crucial for loop detection in binary control flow analysis.

**Function signature:** [others/tarjan_sort.py:8-41]()

**Algorithm:**
- Accepts a dictionary where keys are node names and values are lists of successor nodes
- Performs depth-first search with a stack to track visit order
- Uses the `low` dictionary to identify the root of each strongly connected component
- Returns a list of tuples, where each tuple contains nodes forming a component

**Key implementation details:**
- The `visit()` nested function [others/tarjan_sort.py:19-36]() recursively explores the graph
- Nodes are assigned a number representing their visit order [others/tarjan_sort.py:22-23]()
- For each node, the algorithm tracks the lowest visit number reachable [others/tarjan_sort.py:29]()
- When a node's low value equals its visit number, a new component is identified [others/tarjan_sort.py:31-36]()

**Sources:** [others/tarjan_sort.py:8-41]()

### Topological Sorting

The `topological_sort()` function provides a standard topological ordering of nodes in a directed acyclic graph (DAG).

**Function signature:** [others/tarjan_sort.py:43-63]()

**Algorithm:**
- Counts incoming edges for each node [others/tarjan_sort.py:44-49]()
- Identifies nodes with zero incoming edges as "ready" [others/tarjan_sort.py:51]()
- Iteratively removes ready nodes and updates counts [others/tarjan_sort.py:54-61]()
- Returns an ordered list of nodes where each node appears before its successors

**Sources:** [others/tarjan_sort.py:43-63]()

### Robust Topological Sort

The `robust_topological_sort()` function combines both algorithms to handle graphs with cycles by treating strongly connected components as single units.

**Function signature:** [others/tarjan_sort.py:65-87]()

**Process:**
1. Identifies strongly connected components using Tarjan's algorithm [others/tarjan_sort.py:69]()
2. Builds a mapping from nodes to their component [others/tarjan_sort.py:71-74]()
3. Constructs a component graph where edges connect different components [others/tarjan_sort.py:76-85]()
4. Performs topological sort on the component graph [others/tarjan_sort.py:87]()

This approach ensures that cyclic structures (loops) are handled gracefully while maintaining dependency ordering.

**Sources:** [others/tarjan_sort.py:65-87]()

### Usage in Binary Analysis

The graph algorithms are used in the binary export plugin (`sourcexp_ida.py`) to detect loops in function control flow graphs. When analyzing basic blocks in IDA Pro, the system builds a graph of block transitions and applies `robust_topological_sort()` to identify loop structures, which are then stored as a feature for function matching.

**Sources:** [others/tarjan_sort.py:1-103]()

## Terminal Size Detection

The `exporters/terminalsize.py` module provides cross-platform terminal dimension detection. This functionality is used to format console output, particularly in the interactive chooser interface when displaying match results.

### Platform Detection Flow

```mermaid
graph TB
    ENTRY["get_terminal_size()"]
    DETECT["Detect OS:<br/>platform.system()"]
    
    DETECT --> WIN_CHECK{"Windows?"}
    DETECT --> UNIX_CHECK{"Linux/Darwin/CYGWIN?"}
    
    WIN_CHECK -->|Yes| WIN_API["_get_terminal_size_windows()<br/>Windows Console API"]
    WIN_API --> WIN_FAIL{"Success?"}
    WIN_FAIL -->|No| TPUT["_get_terminal_size_tput()<br/>tput command"]
    WIN_FAIL -->|Yes| RETURN
    
    UNIX_CHECK -->|Yes| LINUX["_get_terminal_size_linux()<br/>ioctl TIOCGWINSZ"]
    
    LINUX --> RETURN{"Got size?"}
    TPUT --> RETURN
    
    RETURN -->|No| DEFAULT["Default: (80, 25)"]
    RETURN -->|Yes| TUPLE["Return (width, height)"]
    DEFAULT --> TUPLE
```

**Sources:** [exporters/terminalsize.py:12-31]()

### Main Entry Point

The `get_terminal_size()` function provides a unified interface for obtaining terminal dimensions across platforms.

**Function signature:** [exporters/terminalsize.py:12-31]()

**Return value:** Tuple `(width, height)` representing terminal columns and rows

**Platform handling:**
- Windows systems attempt Windows API first, then fall back to `tput` [exporters/terminalsize.py:21-25]()
- Linux, macOS, and Cygwin systems use ioctl system calls [exporters/terminalsize.py:26-27]()
- Falls back to default `(80, 25)` if all methods fail [exporters/terminalsize.py:28-30]()

**Sources:** [exporters/terminalsize.py:12-31]()

### Windows Terminal Size Detection

The `_get_terminal_size_windows()` function uses Windows Console API to query terminal dimensions.

**Implementation:** [exporters/terminalsize.py:34-51]()

**Method:**
- Uses `ctypes` to access Windows kernel32.dll [exporters/terminalsize.py:36]()
- Gets the standard error handle (-12) [exporters/terminalsize.py:40]()
- Calls `GetConsoleScreenBufferInfo()` to retrieve console information [exporters/terminalsize.py:42]()
- Unpacks the CONSOLE_SCREEN_BUFFER_INFO structure [exporters/terminalsize.py:44-46]()
- Calculates dimensions from window coordinates [exporters/terminalsize.py:47-48]()

**Error handling:** Returns `None` on any exception, allowing fallback to alternative methods

**Sources:** [exporters/terminalsize.py:34-51]()

### Unix/Linux Terminal Size Detection

The `_get_terminal_size_linux()` function uses POSIX ioctl calls to query terminal dimensions.

**Implementation:** [exporters/terminalsize.py:65-88]()

**Method:**
The function attempts multiple strategies in order:

| Strategy | Description | Code Reference |
|----------|-------------|----------------|
| stdin ioctl | Try file descriptor 0 (stdin) | [exporters/terminalsize.py:75]() |
| stdout ioctl | Try file descriptor 1 (stdout) | [exporters/terminalsize.py:75]() |
| stderr ioctl | Try file descriptor 2 (stderr) | [exporters/terminalsize.py:75]() |
| ctermid ioctl | Open controlling terminal device | [exporters/terminalsize.py:78-80]() |
| Environment vars | Read LINES and COLUMNS variables | [exporters/terminalsize.py:84-86]() |

**ioctl implementation:** [exporters/terminalsize.py:66-74]()
- Uses `fcntl.ioctl()` with `termios.TIOCGWINSZ` request
- Unpacks result as two unsigned shorts (height, width)
- Returns in format `(width, height)` [exporters/terminalsize.py:88]()

**Sources:** [exporters/terminalsize.py:65-88]()

### Fallback: tput Command

The `_get_terminal_size_tput()` function uses the `tput` command-line utility as a fallback mechanism.

**Implementation:** [exporters/terminalsize.py:54-62]()

**Method:**
- Executes `tput cols` to get column count [exporters/terminalsize.py:58]()
- Executes `tput lines` to get row count [exporters/terminalsize.py:59]()
- Returns tuple of integers [exporters/terminalsize.py:60]()

This method is particularly useful for Cygwin environments where Windows API may not work correctly.

**Sources:** [exporters/terminalsize.py:54-62]()

## Python 2/3 Compatibility

The `others/py3compat.py` module provides type definitions to ensure code works correctly across Python 2 and Python 3.

### Integer Type Handling

**Implementation:** [others/py3compat.py:1-8]()

The module defines two key symbols:

| Symbol | Python 2 | Python 3 | Purpose |
|--------|----------|----------|---------|
| `INTEGER_TYPES` | `(int, long)` | `(int,)` | Tuple for `isinstance()` checks |
| `long` | Built-in `long` | Aliased to `int` | Backward compatibility |

**Pattern:**
```python
try:
    INTEGER_TYPES = (int, long)  # Python 2
except NameError:
    long = int                    # Python 3: long doesn't exist
    INTEGER_TYPES = (int,)
```

**Usage throughout codebase:**
- When checking if a value is an integer type, code uses `isinstance(value, INTEGER_TYPES)`
- This works correctly regardless of Python version
- The `long` alias allows Python 2 code that explicitly references `long` to work in Python 3

**Sources:** [others/py3compat.py:1-8]()

### Import Pattern

The compatibility module is typically imported at the module level in files that need to handle integer types generically:

```python
from others.py3compat import INTEGER_TYPES
```

This is particularly important in the Clang exporter and macro parser where numeric literal handling must work across both Python versions.

**Sources:** [others/py3compat.py:1-8]()

## Module Organization

```mermaid
graph LR
    subgraph "others/ Directory"
        INIT["__init__.py<br/>(empty)"]
        TARJAN["tarjan_sort.py<br/>Graph Algorithms"]
        PY3["py3compat.py<br/>Compatibility"]
    end
    
    subgraph "exporters/ Directory"
        TERM["terminalsize.py<br/>Terminal Utilities"]
    end
    
    subgraph "Importing Modules"
        BINEXP["sourcexp_ida.py"]
        SRCEXP["clang_exporter.py"]
        CHOOSER["sourceimp_ida.py"]
    end
    
    TARJAN -.->|"Loop detection"| BINEXP
    TERM -.->|"Display formatting"| CHOOSER
    PY3 -.->|"Type checks"| SRCEXP
    PY3 -.->|"Type checks"| BINEXP
```

**Sources:** [others/__init__.py:1](), [others/tarjan_sort.py:1-103](), [others/py3compat.py:1-8](), [exporters/terminalsize.py:1-93]()

### File Organization

| Module | Location | Lines of Code | Purpose |
|--------|----------|---------------|---------|
| `tarjan_sort.py` | `others/` | 103 | Graph algorithms for cycle detection |
| `terminalsize.py` | `exporters/` | 93 | Cross-platform terminal dimension detection |
| `py3compat.py` | `others/` | 8 | Python 2/3 compatibility types |
| `__init__.py` | `others/` | 1 | Package marker (empty) |

**Note:** The `terminalsize.py` module is located in the `exporters/` directory despite being a general utility. This is because it was originally developed as part of the exporter infrastructure and remains there for backward compatibility.

**Sources:** [others/tarjan_sort.py:1-103](), [exporters/terminalsize.py:1-93](), [others/py3compat.py:1-8](), [others/__init__.py:1]()

## Attribution and Licensing

### Tarjan Sort Implementation

The graph algorithm implementation is public domain code by Paul Harrison, retrieved from http://www.logarithmic.net/pfh-files/blog/01208083168/sort.py. The module header explicitly states: "Public domain, do with it as you will" [others/tarjan_sort.py:1-6]().

### Terminal Size Detection

The terminal size detection code was originally retrieved from a Stack Overflow answer addressing cross-platform console width detection [exporters/terminalsize.py:13-18](). The implementation has been adapted and extended to support multiple fallback mechanisms.

**Sources:** [others/tarjan_sort.py:1-7](), [exporters/terminalsize.py:13-18]()

---

