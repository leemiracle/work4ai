<!-- source: DeepWiki mcp.deepwiki.com · repo google/ruy · page 7 Testing & Benchmarking · fetched 2026-11-17 -->

# Testing & Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ruy/BUILD](ruy/BUILD)
- [ruy/benchmark.cc](ruy/benchmark.cc)
- [ruy/size_util.h](ruy/size_util.h)
- [ruy/test.h](ruy/test.h)
- [ruy/test_fast.cc](ruy/test_fast.cc)
- [ruy/test_slow.cc](ruy/test_slow.cc)

</details>



Ruy employs a comprehensive testing and benchmarking infrastructure designed to ensure both numerical correctness across diverse hardware paths and high-performance execution. The framework supports automated comparison against reference implementations and external libraries, while providing deep visibility into hardware performance via PMU counters.

### Test Infrastructure Overview

The primary testing mechanism in ruy is centered around the `ruy::TestSet` class template. This class encapsulates the entire lifecycle of a matrix multiplication test case, from data generation to verification.

#### The TestSet Lifecycle
The `TestSet::Run` method orchestrates a sequence of operations to validate a specific `ruy::Mul` configuration:
1.  **Initialization**: Sets up matrix dimensions and layouts [ruy/test.h:2076-2090]().
2.  **MakeZeroPoints**: Generates random or specified zero points for quantized matrices [ruy/test.h:2104-2115]().
3.  **MakeLhsRhs**: Populates the Left-Hand Side (LHS) and Right-Hand Side (RHS) matrices with test data [ruy/test.h:2117-2121]().
4.  **MakeMulParams**: Configures `MulParams`, including bias vectors and quantization multipliers [ruy/test.h:2123-2143]().
5.  **Eval**: Executes the multiplication across all enabled `ruy::Path` implementations (e.g., `kNeon`, `kAvx2Fma`, `kStandardCpp`) [ruy/test.h:2149-2157]().
6.  **Verify**: Compares the results of each path against a reference implementation to ensure bit-exact or epsilon-proximate correctness [ruy/test.h:2163-2175]().

#### External Path Comparisons
To ensure ruy remains competitive and correct, the infrastructure supports optional comparison against external libraries. When `RUY_TEST_EXTERNAL_PATHS` is defined, ruy can validate its output against:
*   **Eigen** (Core and Tensor modules) [ruy/test.h:60-61]()
*   **gemmlowp** [ruy/test.h:63]()
*   **OpenBLAS** [ruy/test.h:86]()

For details on the testing lifecycle and advanced verification techniques like `SeparateMappingAllocator`, see [Test Infrastructure](#7.1).

### Benchmarking & Performance Measurement

Ruy's benchmarking tools are designed to measure real-world performance across various matrix shapes and threading configurations. The main benchmark entry point is `ruy/benchmark.cc`, which utilizes the same `TestSet` infrastructure but focuses on timing and hardware metrics.

#### Key Benchmarking Features
*   **Shape Sweeps**: Supports "cubic" benchmarking where rows, columns, and depth are scaled together, or explicit dimension overrides via environment variables (`ROWS`, `COLS`, `DEPTH`) [ruy/benchmark.cc:122-155]().
*   **PMU Integration**: On supported Linux platforms, ruy can interface with the Performance Monitoring Unit (PMU) to report low-level hardware events such as L1/L2/L3 cache refills and branch mispredictions [ruy/benchmark.cc:184-188]().
*   **Path Comparison**: Benchmarks typically run the same operation across multiple internal paths to visualize the speedup provided by SIMD-optimized kernels [ruy/benchmark.cc:178-182]().

The following diagram illustrates the relationship between the test/benchmark entities and the ruy core:

**Test & Benchmark Entity Relationship**
```mermaid
graph TD
    subgraph "Test Space"
        A["ruy::TestSet"] -- "evaluates" --> B["ruy::Path"]
        A -- "verifies with" --> C["ruy::ReferenceMul"]
        A -- "compares to" --> D["ExternalPath (Eigen/BLAS)"]
    end

    subgraph "Code Entities"
        B --> E["ruy::Mul"]
        F["ruy/benchmark.cc"] -- "uses" --> A
        G["ruy/test_fast.cc"] -- "instantiates" --> A
        H["ruy/test_slow.cc"] -- "instantiates" --> A
    end

    subgraph "Hardware Metrics"
        F -- "collects" --> I["ruy::PmuEvent"]
    end
```
Sources: [ruy/test.h:80-87](), [ruy/test.h:2038-2045](), [ruy/benchmark.cc:28-41](), [ruy/benchmark.cc:184-188]()

### Build System Macros

Ruy provides specialized Bazel macros to simplify the creation of test and benchmark binaries across different scalar type combinations:
*   `ruy_test`: Generates test suites for specific `LhsScalar`, `RhsScalar`, `AccumScalar`, and `DstScalar` types [ruy/ruy_test.bzl:1-10]().
*   `ruy_benchmark`: Generates performance measurement binaries with similar type parametrization [ruy/ruy_test.bzl:1-10]().

For details on the benchmark binary usage and PMU counter configuration, see [Benchmarking & PMU Counters](#7.2).

### Summary of Testing Modules

| Module | Purpose | Key Files |
| :--- | :--- | :--- |
| **Fast Tests** | Quick validation of square, narrow, and shallow matrices. | [ruy/test_fast.cc:31-107]() |
| **Slow Tests** | Exhaustive validation of large matrices and overflow edge cases. | [ruy/test_slow.cc:29-68]() |
| **Benchmark** | Performance measurement and PMU data collection. | [ruy/benchmark.cc:105-200]() |
| **Utilities** | Size calculation and power-of-two helpers for tiling tests. | [ruy/size_util.h:29-103]() |

Sources: [ruy/test_fast.cc:1-110](), [ruy/test_slow.cc:1-71](), [ruy/benchmark.cc:1-200](), [ruy/size_util.h:1-106]()

---

