<!-- source: DeepWiki mcp.deepwiki.com · repo google/highway · page 7 Examples and Benchmarking · fetched 2026-11-17 -->

# Examples and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hwy/contrib/math/math_benchmark.cc](hwy/contrib/math/math_benchmark.cc)
- [hwy/examples/README.md](hwy/examples/README.md)
- [hwy/examples/benchmark.cc](hwy/examples/benchmark.cc)
- [hwy/examples/ctf_aes.cc](hwy/examples/ctf_aes.cc)
- [hwy/examples/masks_and_logic.cc](hwy/examples/masks_and_logic.cc)
- [hwy/examples/matrix_transpose_scatter_gather.cc](hwy/examples/matrix_transpose_scatter_gather.cc)
- [hwy/examples/profiler_example.cc](hwy/examples/profiler_example.cc)
- [hwy/examples/skeleton.cc](hwy/examples/skeleton.cc)
- [hwy/examples/skeleton_test.cc](hwy/examples/skeleton_test.cc)
- [hwy/examples/sum_array_advanced.cc](hwy/examples/sum_array_advanced.cc)
- [hwy/examples/sum_array_simple.cc](hwy/examples/sum_array_simple.cc)
- [hwy/nanobenchmark.cc](hwy/nanobenchmark.cc)
- [hwy/nanobenchmark.h](hwy/nanobenchmark.h)
- [hwy/nanobenchmark_test.cc](hwy/nanobenchmark_test.cc)
- [hwy/profiler.cc](hwy/profiler.cc)
- [hwy/profiler.h](hwy/profiler.h)

</details>



This section provides a guide to Highway's example programs and its specialized benchmarking infrastructure. Highway includes a variety of example implementations ranging from basic array summation to advanced cryptographic and matrix operations. To ensure these SIMD implementations perform optimally across diverse architectures, Highway provides `nanobenchmark` for high-precision micro-benchmarking and a low-overhead `Profiler` for instrumentation.

## Example Programs

Highway provides a collection of example programs that serve as both tutorials and templates for new projects. These examples demonstrate essential patterns such as dynamic dispatch, loop unrolling, and tail handling.

### Project Structure and Skeleton
The `skeleton.cc` and `skeleton.h` files provide a recommended template for structuring a Highway-based project. They demonstrate:
*   **Dynamic Dispatch**: Using `HWY_EXPORT` and `HWY_DYNAMIC_DISPATCH` to select the best instruction set at runtime [hwy/examples/skeleton.cc:106-118]().
*   **Target Namespaces**: Wrapping SIMD code in `namespace HWY_NAMESPACE` to allow multiple target implementations to coexist [hwy/examples/skeleton.cc:42-43]().
*   **Type Promotion**: Converting between different lane types (e.g., `uint8_t` to `float`) using `PromoteTo` and `DemoteTo` [hwy/examples/skeleton.cc:58-61]().

### Included Examples
| Example | Key Techniques Demonstrated |
| :--- | :--- |
| `sum_array_simple.cc` | Basic array summation with scalar fallback for remainders [hwy/examples/sum_array_simple.cc:35-52](). |
| `sum_array_advanced.cc` | Loop unrolling (4x) and `LoadN` for precise tail handling [hwy/examples/sum_array_advanced.cc:54-90](). |
| `dot_product_unroll` | Manual unrolling to hide FMA latency and reduction trees [hwy/examples/benchmark.cc:113-145](). |
| `masks_and_logic.cc` | Branching and masking within registers using `IfThenElse` and `AndNot` [hwy/examples/README.md:17-24](). |
| `ctf_aes.cc` | Hardware-accelerated AES rounds via `hn::AESRound` [hwy/examples/README.md:26-30](). |
| `matrix_transpose` | Parallel transposition using `GatherIndex` and `ScatterIndex` [hwy/examples/README.md:32-37](). |

For details, see [Example Programs](#7.1).

**Sources:** [hwy/examples/skeleton.cc:1-131](), [hwy/examples/sum_array_simple.cc:1-79](), [hwy/examples/sum_array_advanced.cc:1-176](), [hwy/examples/README.md:1-93](), [hwy/examples/benchmark.cc:107-165]().

---

## Nanobenchmark and Profiling

Performance measurement in Highway is handled by two distinct systems: `nanobenchmark` for micro-benchmarking specific functions and the `Profiler` for instrumenting larger code blocks.

### Nanobenchmark
`nanobenchmark` is designed to measure functions that take as little as 40 CPU cycles. Unlike standard benchmarks that repeat the same input, `nanobenchmark` varies inputs according to a distribution to provide realistic branch prediction results [hwy/nanobenchmark.h:19-47]().

*   **Robust Statistics**: It uses the "half sample mode" via `robust_statistics::Mode` to provide estimates that are resistant to outliers and skewed data [hwy/nanobenchmark.cc:74-79]().
*   **Stability Detection**: The `SampleUntilStable` function repeatedly samples until the relative median absolute deviation (`rel_mad`) is below a target threshold (default 0.2%) [hwy/nanobenchmark.cc:41-97]().
*   **Elision Prevention**: Uses `Unpredictable1()` and `PreventElision()` to ensure the compiler does not optimize away the code under test [hwy/nanobenchmark.h:57-64]().

### Profiler
The `Profiler` provides high-precision, low-overhead time measurements for user-defined 'zones' (scopes) [hwy/profiler.h:28-33]().

*   **Overhead Compensation**: Upon initialization, the profiler automatically detects and subtracts its own instrumentation overhead (`DetectSelfOverhead` and `DetectChildOverhead`) to ensure accurate results [hwy/profiler.cc:43-102]().
*   **RAII Zones**: Measurements are captured using `PROFILER_ZONE` or `PROFILER_FUNC` macros which use RAII to record start and end timestamps [hwy/profiler.h:31-33]().
*   **Thread Safety**: Supports multi-threaded profiling with a `PerWorker` structure that prevents contention between threads [hwy/profiler.h:165-180]().

For details, see [Nanobenchmark and Profiling](#7.2).

### Benchmarking System Architecture

The following diagram illustrates the relationship between the benchmarking infrastructure and the code under test.

**Benchmarking Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Micro-benchmark Loop"]
        B["Instrumentation Zone"]
        C["Statistical Filter"]
    end

    subgraph "Code Entity Space"
        A --- D["hwy::MeasureClosure"]
        D --> E["hwy::SampleUntilStable"]
        E --> F["hwy::timer::Start/Stop"]
        
        B --- G["PROFILER_ZONE"]
        G --> H["hwy::profiler::Zone"]
        H --> I["hwy::profiler::PerWorker"]
        
        C --- J["hwy::robust_statistics::Mode"]
        J --> K["hwy::nanobenchmark::Result"]
    end
```

**Nanobenchmark Execution Logic**
```mermaid
graph TD
    "Start" --> "hwy::Measure"
    "hwy::Measure" --> "UniqueInputs"
    "UniqueInputs" --> "NumSkip"["hwy::NumSkip (Determine Repetitions)"]
    "NumSkip" --> "SampleLoop"["SampleUntilStable Loop"]
    "SampleLoop" --> "Func"["User Function (FuncInput)"]
    "Func" --> "robust_statistics::Mode"
    "robust_statistics::Mode" --> "hwy::Result"
```

**Sources:** [hwy/nanobenchmark.h:1-163](), [hwy/nanobenchmark.cc:1-105](), [hwy/profiler.h:1-180](), [hwy/profiler.cc:1-147](), [hwy/timer.h:1-50]().

---

