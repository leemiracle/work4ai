<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/nccl-extensions · extra page ep_test and ep_bench Drivers · fetched 2026-11-22 -->

# ep_test and ep_bench Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nccl_ep/docs/release/RELEASE_NOTES_v0.2.md](nccl_ep/docs/release/RELEASE_NOTES_v0.2.md)
- [nccl_ep/ep_bench.cu](nccl_ep/ep_bench.cu)
- [nccl_ep/ep_bench_recv_budget.hpp](nccl_ep/ep_bench_recv_budget.hpp)
- [nccl_ep/ep_test.cu](nccl_ep/ep_test.cu)
- [nccl_ep/ep_test.py](nccl_ep/ep_test.py)
- [nccl_ep/include/ep_enums.h](nccl_ep/include/ep_enums.h)
- [nccl_ep/include/nccl_ep.h](nccl_ep/include/nccl_ep.h)
- [nccl_ep/nccl_ep.cc](nccl_ep/nccl_ep.cc)
- [nccl_ep/nccl_ep_test_internal.h](nccl_ep/nccl_ep_test_internal.h)
- [nccl_ep/tests/test_ep_bench_recv_budget.cpp](nccl_ep/tests/test_ep_bench_recv_budget.cpp)
- [nccl_ep/tests/test_public_struct_abi.cu](nccl_ep/tests/test_public_struct_abi.cu)
- [nccl_ep/tests/test_zero_copy.cu](nccl_ep/tests/test_zero_copy.cu)

</details>



This page documents the architecture, CLI options, receive-budget calculations, and profiling instrumentation of the `nccl_ep` validation and benchmarking drivers: `ep_test.py`, `ep_test.cu`, and `ep_bench.cu`. These drivers provide test suites covering algorithm correctness, layout variations, quantization recipes, overflow policies, and performance measurements.

---

## 1. Overview of Test and Benchmark Drivers

The NCCL Expert Parallelism repository provides three principal driver executables to validate correctness and measure throughput across high-throughput (`HT`) and low-latency (`LL`) paths:
* `ep_test.cu`: C++ unit and integration driver coordinating rank spawning, tensor allocation, and round-trip verification across multiple MPI ranks [nccl_ep/ep_test.cu:7-196]().
* `ep_test.py`: Pythonic mirror of `ep_test.cu` implemented using `nccl.ep` bindings and `mpi4py` [nccl_ep/ep_test.py:6-40]().
* `ep_bench.cu`: High-performance benchmarking harness aligned with DeepEP methodologies [nccl_ep/ep_bench.cu:6-40](), featuring per-kernel CUPTI timing instrumentation [nccl_ep/ep_bench.cu:82-190]() and dynamic receive-budget resolution [nccl_ep/ep_bench_recv_budget.hpp:18-49]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["PythonTestSuite"] -->|"InvokesPythonFacade"| B["nccl.ep"]
        C["CppIntegrationTest"] -->|"ExecutesBinary"| D["ep_test.cu"]
        E["BenchmarkHarness"] -->|"MeasuresThroughput"| F["ep_bench.cu"]
    end

    subgraph "CodeEntitySpace"
        B --> G["ep_test.py"]
        D --> H["epMakeTensor"]
        F --> I["KernelTimer"]
        F --> J["ep_bench_recv_budget"]
    end

    style A fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
    style I fill:none,stroke:#000,stroke-width:1px
    style J fill:none,stroke:#000,stroke-width:1px
```

Sources: `nccl_ep/ep_test.py:6-40](), [nccl_ep/ep_test.cu:52-85](), [nccl_ep/ep_bench.cu:82-190](), [nccl_ep/ep_bench_recv_budget.hpp:18-49]()`

---

## 2. CLI Flags and Operational Modes

Both `ep_test.py` and `ep_bench.cu` accept a comprehensive set of command-line arguments to configure algorithms, layouts, flow directions, and special test modes.

| Flag / Option | Description | Supported Values |
| :--- | :--- | :--- |
| `-a` / `--algo` | Communication algorithm mode | `ll` (Low-Latency), `ht` (High-Throughput) [nccl_ep/ep_test.py:12]() |
| `-L` / `--layout` | Dispatch output layout | `em` (Expert-Major), `rm` (Rank-Major), `fl` (Flat) [nccl_ep/ep_test.py:13]() |
| `-s` / `--send-only` | Send-only / partial test mode | `none`, `dispatch`, `combine`, `both` [nccl_ep/ep_test.py:15]() |
| `-c` / `--cached` | Enable cached handle mode | HT only [nccl_ep/ep_test.py:16]() |
| `--backward` | Exercise backward dispatch/combine | Flag [nccl_ep/ep_test.py:17]() |
| `--update` | Refresh handle with changed routing | Flag [nccl_ep/ep_test.py:18]() |
| `--overflow-drop` | Exercise HT overflow DROP policy | Flag [nccl_ep/ep_test.py:19]() |
| `--ht-flow` | HT dispatch/combine flow transport | `auto`, `push-pull`, `pull-push` [nccl_ep/ep_test.py:20]() |
| `-r` / `--random` | Enable random routing mode | Flag [nccl_ep/ep_test.py:26]() |
| `-t` / `--tokens` | Number of tokens per rank | Integer (default: `50` or `128`) [nccl_ep/ep_test.py:27]() |
| `-d` / `--hidden` | Hidden dimension size | Integer (default: `7168`) [nccl_ep/ep_test.py:28]() |
| `-Q` / `--quant` | Quantization smoke test (scales-forward) | Flag [nccl_ep/ep_test.py:29-39]() |

Sources: `nccl_ep/ep_test.py:11-40]()`

---

## 3. Benchmark Harness (`ep_bench.cu`) and CUPTI Timing

The benchmark harness `ep_bench.cu` integrates CUPTI (CUDA Profiling Tools Interface) to capture precise, per-kernel execution times without perturbing production code paths in `nccl_ep`.

### CUPTI Instrumentation Architecture

When `HAVE_CUPTI` is defined, `KernelTimer` registers activity callback buffers to intercept concurrent kernel records (`CUPTI_ACTIVITY_KIND_CONCURRENT_KERNEL`), accumulating total nanoseconds and launch counts mapped by mangled kernel name [nccl_ep/ep_bench.cu:105-185](). Without CUPTI, `KernelTimer` falls back to a zero-overhead no-op stub [nccl_ep/ep_bench.cu:194-208]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["BenchmarkIteration"] -->|"LaunchesKernels"| B["ncclEpDispatch"]
        B -->|"ExecutesOnGPU"| C["CUDADeviceKernels"]
    end

    subgraph "CodeEntitySpace"
        C -->|"ActivityRecord"| D["cuptiBufferCompleted"]
        D -->|"Accumulates"| E["g_kernel_stats"]
        E -->|"Queries"| F["KernelTimer::get_avg_us"]
    end

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```

Sources: `nccl_ep/ep_bench.cu:92-208]()`

---

## 4. Receive-Budget Computation

In random routing modes, ranks cannot predict exact token destinations in advance. The header `ep_bench_recv_budget.hpp` provides `ep_bench_recv_budget()` to compute safe receive slot capacities (`max_recv_tokens_per_rank`) for testing [nccl_ep/ep_bench_recv_budget.hpp:13-49]().

### Implementation Logic

The function applies a 15% headroom factor over expected token counts (`tokens * topk`), accounts for legacy staging rank expansions, and adds slot alignment slack per local expert while guarding against 32-bit integer overflows [nccl_ep/ep_bench_recv_budget.hpp:24-48]():

```cpp
inline std::optional<unsigned int> ep_bench_recv_budget(
    unsigned int requested, unsigned int tokens, unsigned int topk, unsigned int local_experts,
    size_t alignment, unsigned int staging_ranks) {
    if (requested != std::numeric_limits<unsigned int>::max()) {
        return requested;
    }
    constexpr uint64_t limit = std::numeric_limits<int>::max();
    const uint64_t expected = static_cast<uint64_t>(tokens) * topk;
    if (expected == 0 || expected > limit) {
        return std::nullopt;
    }

    // ceil(expected * 1.15), using integer arithmetic
    uint64_t budget = expected + (expected * 3 + 19) / 20;
    if (staging_ranks != 0) {
        budget = std::max(budget, expected * staging_ranks);
    }
    if (local_experts != 0 && alignment > 1) {
        const size_t slack_per_expert = alignment - 1;
        budget += static_cast<uint64_t>(local_experts) * slack_per_expert;
    }
    if (budget > limit) {
        return std::nullopt;
    }
    return static_cast<unsigned int>(budget);
}
```

Sources: `nccl_ep/ep_bench_recv_budget.hpp:18-49]()`

---

## 5. CUDA Graph Capture and Random Modes

To evaluate performance under realistic serving workloads, `ep_bench.cu` and `ep_test.py` support CUDA Graph capture and randomized token routing.

* **Random Modes (`-r`)**: Populates `topk_idx` and weights with randomized expert assignments distributed across ranks. When routing exceeds allocated capacities, the group's `overflow_policy` dictates behavior: either triggering a device trap (`NCCL_EP_OVERFLOW_TRAP`) or dropping excess tokens (`NCCL_EP_OVERFLOW_DROP`) [nccl_ep/include/ep_enums.h:33-41]().
* **CUDA Graph Compatibility**: Requires static receive sizing (`num_recv_slots` fixed to worst-case or budget-computed caps rather than dynamic query-then-allocate) to ensure memory descriptor addresses remain invariant across graph instantiations and replays.

Sources: `nccl_ep/include/ep_enums.h:33-41](), [nccl_ep/ep_test.py:26]()`

---

