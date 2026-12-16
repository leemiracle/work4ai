<!-- source: DeepWiki mcp.deepwiki.com · repo parallel101/course · page 6 Performance and Benchmarking · fetched 2026-11-17 -->

# Performance and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [10/03/.vim_localrc](10/03/.vim_localrc)
- [10/03/00.cpp](10/03/00.cpp)
- [10/03/00z.cpp](10/03/00z.cpp)
- [10/03/01.cpp](10/03/01.cpp)
- [10/03/CMakeLists.txt](10/03/CMakeLists.txt)
- [10/03/bate.h](10/03/bate.h)
- [10/04/00.cpp](10/04/00.cpp)
- [10/04/01.cpp](10/04/01.cpp)
- [10/04/02.cpp](10/04/02.cpp)
- [10/04/03.cpp](10/04/03.cpp)
- [10/04/04.cpp](10/04/04.cpp)
- [10/04/05.cpp](10/04/05.cpp)
- [10/04/06.cpp](10/04/06.cpp)
- [10/04/CMakeLists.txt](10/04/CMakeLists.txt)
- [10/04/bate.h](10/04/bate.h)
- [10/06/07.cpp](10/06/07.cpp)
- [10/06/CMakeLists.txt](10/06/CMakeLists.txt)
- [10/07/00.cpp](10/07/00.cpp)
- [10/07/01.cpp](10/07/01.cpp)
- [10/07/CMakeLists.txt](10/07/CMakeLists.txt)
- [10/slides.pptx](10/slides.pptx)
- [slides/bench/BM_latency.csv](slides/bench/BM_latency.csv)
- [slides/bench/BM_struct.csv](slides/bench/BM_struct.csv)
- [slides/bench/CMakeLists.txt](slides/bench/CMakeLists.txt)
- [slides/bench/chart.py](slides/bench/chart.py)
- [slides/bench/test.cpp](slides/bench/test.cpp)
- [slides/muduotest/CMakeLists.txt](slides/muduotest/CMakeLists.txt)
- [slides/muduotest/align.cpp](slides/muduotest/align.cpp)
- [slides/muduotest/main.cpp](slides/muduotest/main.cpp)
- [slides/muduotest/muduo_div.cpp](slides/muduotest/muduo_div.cpp)
- [slides/muduotest/muduo_jd.cpp](slides/muduotest/muduo_jd.cpp)
- [slides/oldreflect/CMakeLists.txt](slides/oldreflect/CMakeLists.txt)
- [slides/oldreflect/main.cpp](slides/oldreflect/main.cpp)
- [slides/oldreflect/reflectver1.cpp](slides/oldreflect/reflectver1.cpp)

</details>



This page provides an overview of performance optimization techniques and benchmarking tools demonstrated throughout the course. It covers methods for measuring performance, analyzing memory access patterns, optimizing spatial data structures, and comparing algorithmic implementations.

## Benchmarking Framework and Methodology

The repository uses Google Benchmark for performance measurement, providing a consistent way to time code execution and compare performance across different implementations.

```cpp
BENCHMARK(BM_example)->Arg(0)->Arg(1)->MinTime(0.05);
```

Benchmarks are defined with specific parameters, including minimum running time, argument values, and iteration count. The framework handles measurements and statistical analysis automatically.

The primary benchmarking pattern involves:
1. Setting up test data
2. Running a function multiple times
3. Using the `benchmark::DoNotOptimize()` function to ensure computations aren't eliminated by the compiler
4. Analyzing and visualizing results

The repository includes a Python visualization script for generating charts from benchmark data:

```mermaid
flowchart LR
    A["Benchmark Code"] --> B["Google Benchmark"]
    B --> C["CSV Output"]
    C --> D["chart.py"]
    D --> E["Matplotlib Visualization"]
```

Sources:
- [slides/bench/test.cpp:38-51]()
- [slides/bench/test.cpp:85-100]()
- [slides/bench/CMakeLists.txt:1-22]()
- [slides/bench/chart.py:1-36]()

## Memory Alignment and Cache Effects

A key performance insight demonstrated in the course is that memory alignment itself has minimal impact on performance. Instead, crossing cache line boundaries is what causes significant performance degradation.

### Cache Line Boundary Effects

The benchmarks show that data access crossing cache lines (typically 64 bytes) is approximately 25% slower than aligned access, even when the memory address isn't aligned to the natural size of the data.

```mermaid
flowchart TD
    subgraph "Memory Layout"
        CL1["Cache Line 1 (64 bytes)"]
        CL2["Cache Line 2 (64 bytes)"]
    end
    
    subgraph "Access Patterns"
        A1["Aligned Access (Within single cache line)"] --> P1["Good Performance"]
        A2["Unaligned Access (Within single cache line)"] --> P1
        A3["Access Crossing Cache Line Boundary"] --> P2["~25% Performance Penalty"]
    end
```

The benchmark code demonstrates this through three experiments:
1. A large array test with unaligned access
2. A precision latency test that prevents instruction pipelining to isolate the effect
3. A struct access test showing that only specific alignments cause performance issues

The results from `BM_latency` benchmark clearly show ~25% higher CPU time for memory access that crosses cache line boundaries (offsets 57-63), while other unaligned accesses remain fast.

Sources:
- [slides/bench/test.cpp:3-46]()
- [slides/bench/test.cpp:47-100]()
- [slides/bench/test.cpp:100-133]()
- [slides/bench/BM_latency.csv:1-83]()
- [slides/bench/BM_struct.csv:1-83]()

## Spatial Data Structures for Performance

The course demonstrates optimized spatial data structures, particularly grid-based approaches that improve cache locality and performance for 2D data.

### Multi-level Grid Structure

The primary data structure introduced is a multi-level block-based grid that organizes 2D data for efficient access and memory utilization.

```mermaid
flowchart TD
    subgraph "Grid Structure"
        G["Grid"] --> B1["Block Level 1 (2048×2048)"]
        B1 --> B2["Block Level 2 (256×256)"]
        B2 --> D["Data (char values)"]
    end
    
    subgraph "Access Pattern"
        C1["Coordinates (x,y)"] --> M1["Bit Masking/Shifting"]
        M1 --> L1["Level 1 Index"]
        M1 --> L2["Level 2 Index"]
        M1 --> O["Offset Inside Block"]
        L1 --> BA["Block Access"]
        L2 --> BA
        BA --> DA["Data Access"]
        O --> DA
    end
```

Key optimizations in the grid implementation:
- Lazy allocation of blocks (only allocate what's used)
- Bit-shifting and masking for fast coordinate translation
- Cache-aligned blocks for optimal memory access
- Support for parallel access to different blocks

Sources:
- [10/03/00.cpp:5-51]()
- [10/04/00.cpp:5-51]()
- [10/03/01.cpp:5-183]()

### Thread-Safe Spatial Data Access

For parallel access, several synchronization mechanisms are demonstrated:

```mermaid
flowchart LR
    subgraph "Synchronization Methods"
        direction TB
        M1["Mutex"] --> B["Per-Block Locking"]
        M2["Spin Lock"] --> B
        A["Atomic Operations"] --> CT["Concurrent Traversal"]
    end
    
    subgraph "Operations"
        W["Write"] --> CL["Check-Lock-Initialize Pattern"]
        R["Read"] --> NL["No Locking (Read-Only)"]
        T["Traversal"] --> OMP["OpenMP Parallel For"]
    end
```

The implementations balance thread safety with performance by:
1. Using fine-grained locking (one lock per block)
2. Implementing a check-then-lock pattern to avoid locking for read-only or already-initialized blocks
3. Using specialized locks (TBB spin locks) for shorter critical sections
4. Employing atomic operations for counters in traversal operations

Sources:
- [10/04/03.cpp:7-58]()
- [10/04/04.cpp:7-58]()
- [10/04/05.cpp:7-78]()

## Algorithm Implementation Benchmarking

The course examines how different algorithm implementations affect performance, with several case studies demonstrating measurement and analysis.

### Case Study: Division vs. Comparison vs. Lookup

This example compares three methods for determining if a month is in the first quarter:
1. Division: `(14 - month) / 12`
2. Conditional: `(month < 3) ? 1 : 0`
3. Lookup table: `lut[month]`

The benchmarks demonstrate that for simple calculations, a well-designed lookup table can outperform both division and conditional logic.

Sources:
- [slides/muduotest/muduo_div.cpp:1-48]()

### Case Study: Date Calculation Optimization

This example compares two methods for Julian day calculation:
1. Traditional algorithm with multiple arithmetic operations
2. Modern approach using C++ date library and time_point conversions

The benchmarks show how modern, library-based implementations can sometimes outperform hand-optimized algorithms while providing better readability and maintainability.

Sources:
- [slides/muduotest/muduo_jd.cpp:1-118]()
- [slides/muduotest/main.cpp:1-108]()

### Float Precision vs. Performance Trade-offs

The course also examines precision-performance trade-offs, using BFloat16 (brain floating-point) as an example of how reduced precision can significantly improve performance with minimal quality impact for certain applications.

```mermaid
flowchart TD
    subgraph "Float Precision Comparison"
        F32["float (32-bit)"] --> |"Full Precision"| P1["Baseline Performance"]
        BF16["BFloat16 (16-bit)"] --> |"Reduced Precision"| P2["Improved Performance<br>Reduced Memory Usage"]
    end
    
    subgraph "Implementation"
        C1["Convert to BFloat16"] --> S1["Store 16-bit Values"]
        S1 --> C2["Convert back to float for computation"]
        C2 --> R["Reduced Memory Bandwidth"]
    end
```

Sources:
- [10/06/07.cpp:1-63]()

## Visualizing Benchmark Results

The benchmark framework generates CSV files that can be visualized using the included Python script. The visualization helps identify patterns, outliers, and performance cliffs in the data.

```mermaid
flowchart LR
    BM["Benchmark"] --> CSV["CSV File"]
    CSV --> PY["chart.py"]
    PY --> |"matplotlib"| BAR["Bar Chart"]
    BAR --> AN["Analysis"]
    
    subgraph "Example: Cache Line Analysis"
        CPP["test.cpp Benchmark"] --> L["BM_latency.csv"]
        L --> PLOT["Plot with Colored Bars"]
        PLOT --> OBS["Observe 25% Slowdown<br>at Cache Line Boundaries"]
    end
```

The visualization clearly shows performance cliffs at cache line boundaries (offsets 57-63), helping to identify the exact conditions under which performance degrades.

Sources:
- [slides/bench/chart.py:1-36]()
- [slides/bench/BM_latency.csv:1-83]()
- [slides/bench/BM_struct.csv:1-83]()

## Best Practices for Performance Optimization

Based on the benchmarks and examples, the course derives several key principles for performance optimization:

1. **Measure First**: Always measure performance before and after optimization to verify improvements.
2. **Understand Hardware**: Cache lines, memory hierarchy, and CPU features significantly impact performance.
3. **Data Locality**: Organize data to maximize spatial and temporal locality.
4. **Avoid Premature Optimization**: Focus on bottlenecks identified through measurement.
5. **Consider Cache Effects**: Cache line boundaries often matter more than alignment of individual data items.
6. **Balance Thread Synchronization**: Use the lightest synchronization mechanism that ensures correctness.
7. **Algorithmic Improvements**: An improved algorithm often yields better performance than micro-optimizations.

Sources:
- [slides/bench/test.cpp:133-141]()
- [10/04/05.cpp:7-78]()
- [slides/muduotest/muduo_div.cpp:1-48]()

## Related Pages

For information about memory tracking and analysis tools, see [Memory Tracking and Analysis](#7).

For details on memory alignment and cache effects on specific data structures, see [Memory Alignment and Cache Effects](#6.1).

For information about spatial data structures used in the course, see [Spatial Data Structures](#6.2).

---

