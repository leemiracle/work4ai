<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/nccl-extensions · extra page Test Suites and Harness · fetched 2026-11-22 -->

# Test Suites and Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nccl_ep/docs/release/RELEASE_NOTES_v0.2.md](nccl_ep/docs/release/RELEASE_NOTES_v0.2.md)
- [nccl_ep/ep_bench_recv_budget.hpp](nccl_ep/ep_bench_recv_budget.hpp)
- [nccl_ep/nccl_ep_test_internal.h](nccl_ep/nccl_ep_test_internal.h)
- [nccl_ep/tests/Makefile](nccl_ep/tests/Makefile)
- [nccl_ep/tests/run_tests.sh](nccl_ep/tests/run_tests.sh)
- [nccl_ep/tests/test_common.h](nccl_ep/tests/test_common.h)
- [nccl_ep/tests/test_ep_bench_recv_budget.cpp](nccl_ep/tests/test_ep_bench_recv_budget.cpp)
- [nccl_ep/tests/test_ht_bwd.cu](nccl_ep/tests/test_ht_bwd.cu)
- [nccl_ep/tests/test_ht_chunk_config.cu](nccl_ep/tests/test_ht_chunk_config.cu)
- [nccl_ep/tests/test_ht_compact_prob.cu](nccl_ep/tests/test_ht_compact_prob.cu)
- [nccl_ep/tests/test_ht_overflow_drop.cu](nccl_ep/tests/test_ht_overflow_drop.cu)
- [nccl_ep/tests/test_ht_stale_routing_map.cu](nccl_ep/tests/test_ht_stale_routing_map.cu)
- [nccl_ep/tests/test_lifecycle.cu](nccl_ep/tests/test_lifecycle.cu)
- [nccl_ep/tests/test_output_layout.cu](nccl_ep/tests/test_output_layout.cu)
- [nccl_ep/tests/test_public_struct_abi.cu](nccl_ep/tests/test_public_struct_abi.cu)
- [nccl_ep/tests/test_tensor_create.cu](nccl_ep/tests/test_tensor_create.cu)

</details>



## Purpose and Scope

This section details the validation infrastructure and test suites for the `nccl_ep` expert parallelism library. It covers the `tests/` directory layout, the Makefile build rules, the orchestrating shell script `run_tests.sh`, shared test helpers in `test_common.h`, and specific test implementations verifying chunk configuration policies, overflow drop semantics, handle lifecycles, zero-copy guarantees, and public structure ABI compatibility.

Sources: `nccl_ep/tests/run_tests.sh:1-17`, `nccl_ep/tests/Makefile:1-10`

---

## 1. Test Directory Layout and Makefile Targets

The test suite resides in the `nccl_ep/tests/` directory and is built using a dedicated `Makefile` that integrates with GoogleTest (`third_party/googletest`) and the compiled `libnccl_ep` library [nccl_ep/tests/Makefile:1-21]().

The Makefile defines compilation flags (`NVCUFLAGS`), link flags (`NVLDFLAGS`), and a comprehensive registry of test binaries assigned to `TEST_BINARIES` [nccl_ep/tests/Makefile:26-64]. Host-only tests (such as `test_ep_bench_recv_budget` and `test_ht_chunk_config`) compile with standard host compilers without requiring CUDA runtime initialization or active GPUs [nccl_ep/tests/Makefile:39-44, 69-88]. GPU-bound integration tests link against `libnccl_ep.so` and `googletest` static libraries (`gtest.a`, `gtest_main.a`) [nccl_ep/tests/Makefile:18-20, 125-127].

```
graph TD
    subgraph "Makefile Targets"
        A[all] --> B[test_ht_chunk_config]
        A --> C[test_lifecycle]
        A --> D[test_public_struct_abi]
        A --> E[test_ht_overflow_drop]
        A --> F[test_zero_copy]
        A --> G[test_ep_bench_recv_budget]
    end
    subgraph "Source Files"
        B --> H[test_ht_chunk_config.cu]
        C --> I[test_lifecycle.cu]
        D --> J[test_public_struct_abi.cu]
        E --> K[test_ht_overflow_drop.cu]
    end
    subgraph "Libraries"
        C --> L[libnccl_ep.so]
        D --> L
        E --> L
        B --> M[googletest]
        C --> M
    end
```
Sources: `nccl_ep/tests/Makefile:1-131`

---

## 2. Harness Orchestration and UID Bootstrap (`run_tests.sh`)

Multi-GPU test execution is orchestrated by `run_tests.sh`, which spawns individual rank processes in the background without requiring an external MPI runtime [nccl_ep/tests/run_tests.sh:1-11].

```
graph TD
    subgraph "Process Spawning"
        R0["Rank 0 Process<br>test_bin --rank=0 --uid-file=UID"] -->|Writes UID| U["Shared UID File<br>te_ep_uid_*"]
        R1["Rank 1 Process<br>test_bin --rank=1 --uid-file=UID"] -->|Polls UID| U
        R2["Rank 2 Process<br>test_bin --rank=2 --uid-file=UID"] -->|Polls UID| U
        R3["Rank 3 Process<br>test_bin --rank=3 --uid-file=UID"] -->|Polls UID| U
    end
    subgraph "Device Binding"
        R0 --> D0["cudaSetDevice(0)"]
        R1 --> D1["cudaSetDevice(1)"]
        R2 --> D2["cudaSetDevice(2)"]
        R3 --> D3["cudaSetDevice(3)"]
    end
```

The orchestration workflow proceeds as follows:
1. **Host-Only Checks**: Runs `test_ep_bench_recv_budget`, `test_ht_chunk_config`, and driver API validation (`test_cft_driver_api`) [nccl_ep/tests/run_tests.sh:32-62].
2. **Rank Spawning**: Determines GPU count via `nvidia-smi` or command-line arguments, then launches $N$ background processes of the target test binary [nccl_ep/tests/run_tests.sh:64, 116-124].
3. **UID Bootstrap**: Rank 0 generates a NCCL unique ID via `ncclGetUniqueId` and writes it to a temporary file (`UID_FILE`); all other ranks poll the file until the UID becomes available [nccl_ep/tests/run_tests.sh:5-7, nccl_ep/tests/test_common.h:164-180].
4. **Device Assignment**: Each test binary initializes its local rank and binds to a GPU using `cudaSetDevice(rank % device_count)` [nccl_ep/tests/run_tests.sh:4-7].
5. **Log Collection**: Stderr and stdout for each rank are redirected to individual log files (`rank_${i}.log`), inspected upon failure, and cleaned up on exit [nccl_ep/tests/run_tests.sh:100-144].

Sources: `nccl_ep/tests/run_tests.sh:1-177`, `nccl_ep/tests/test_common.h:164-180`

---

## 3. Shared Test Infrastructure (`test_common.h`)

`test_common.h` supplies shared fixtures, environment wrappers, and tensor allocation helpers included across translation units [nccl_ep/tests/test_common.h:1-15].

* **Environment Scoping**: `ScopedEnvVar` saves and sets environment variables for test isolation [nccl_ep/tests/test_common.h:43-70], while `env_flag_active` parses truthy boolean values (`1`, `on`, `true`) case-insensitively [nccl_ep/tests/test_common.h:35-41].
* **Policy Helpers**: Inline functions such as `ht_pull_push_active()`, `ht_ag_scan_mode_active()`, and `ht_count_mode_active()` inspect active modes to adapt test assertions [nccl_ep/tests/test_common.h:73-114].
* **Tensor Allocation Helper**: `epTensorCreate` wraps `ncclEpTensorAlloc` and binds caller-allocated device memory to the tensor descriptor [nccl_ep/tests/test_common.h:116-125]:
  ```cpp
  template <typename... Dims>
  static inline ncclResult_t
  epTensorCreate(ncclEpTensor_t** t, unsigned int ndim, ncclDataType_t dtype, void* data, Dims... dims) {
      const size_t sizes[] = {static_cast<size_t>(dims)...};
      ncclResult_t r = ncclEpTensorAlloc(t, ndim, dtype, sizes, nullptr);
      if (r != ncclSuccess) return r;
      (*t)->data = data;
      return ncclSuccess;
  }
  ```

Sources: `nccl_ep/tests/test_common.h:1-180`

---

## 4. Core Test Suite Coverage

### Chunk Configuration Coverage (`test_ht_chunk_config.cu`)
This test suite validates host chunk sizing policies for high-throughput dispatch and combine paths [nccl_ep/tests/test_ht_chunk_config.cu:1-156]. It checks that:
* `nccl_ep_resolve_combine_chunk` preserves defaults and respects explicit overrides clamped to integer limits [nccl_ep/tests/test_ht_chunk_config.cu:12-50].
* `HtDispatchChunkPolicy` correctly evaluates dynamic chunk boundaries based on active SM counts and token volumes [nccl_ep/tests/test_ht_chunk_config.cu:88-136].

Sources: `nccl_ep/tests/test_ht_chunk_config.cu:1-156`

### Overflow Drop Semantics (`test_ht_overflow_drop.cu`)
Verifies receive-buffer overflow policies (`ncclEpGroupConfig_t::overflow_policy`) [nccl_ep/tests/test_ht_overflow_drop.cu:1-137]. When `NCCL_EP_OVERFLOW_DROP` is selected, incoming tokens exceeding `max_recv_tokens_per_rank` are dropped rather than triggering a device trap [nccl_ep/tests/test_ht_overflow_drop.cu:5-24]. The test ensures that:
* `ncclEpUpdateHandle` completes successfully without crashing [nccl_ep/tests/test_ht_overflow_drop.cu:95-99].
* `recv_total_counter` accurately records the true pre-drop incoming token count [nccl_ep/tests/test_ht_overflow_drop.cu:115-119].
* Internal receive counts are properly clamped to the configured budget [nccl_ep/tests/test_ht_overflow_drop.cu:121-127].

Sources: `nccl_ep/tests/test_ht_overflow_drop.cu:1-137`

### Lifecycle & Shared Memory Limits (`test_lifecycle.cu`)
Covers handle initialization (`ncclEpInitHandle`), update (`ncclEpUpdateHandle`), and multi-iteration buffer reuse [nccl_ep/tests/test_lifecycle.cu:1-24]. It also tests shared memory budgeting and partitioning constraints for low-latency and high-throughput adapter paths [nccl_ep/tests/test_lifecycle.cu:31-89].

Sources: `nccl_ep/tests/test_lifecycle.cu:1-149`

### Public Structure ABI Compatibility (`test_public_struct_abi.cu`)
Freezes struct offsets and sizes for the 64-bit NCCL EP ABI using compile-time `static_assert` checks [nccl_ep/tests/test_public_struct_abi.cu:1-20]. It validates layout stability across public data structures such as `ncclEpTensor_t`, `ncclEpGroupConfig_t`, `ncclEpLayoutInfo_t`, and `ncclEpDispatchInputs_t` [nccl_ep/tests/test_public_struct_abi.cu:20-135].

```
graph TD
    subgraph "ABI Validation"
        ABI[test_public_struct_abi.cu] -->|static_assert offsetof| T[ncclEpTensor_t size: 48]
        ABI -->|static_assert offsetof| G[ncclEpGroupConfig_t size: 136]
        ABI -->|static_assert offsetof| L[ncclEpLayoutInfo_t size: 48]
        ABI -->|static_assert offsetof| D[ncclEpDispatchInputs_t size: 32]
    end
```
Sources: `nccl_ep/tests/test_public_struct_abi.cu:1-139`

---

## 5. Summary of Test Binaries

| Binary Name | Target Component / Coverage | Execution Mode |
| :--- | :--- | :--- |
| `test_ht_chunk_config` | High-throughput chunk sizing and SM policy [nccl_ep/tests/Makefile:44] | Host-only (No GPU) [nccl_ep/tests/Makefile:83-88] |
| `test_ep_bench_recv_budget` | Benchmark capacity arithmetic [nccl_ep/tests/Makefile:39] | Host-only (No GPU) [nccl_ep/tests/Makefile:69-71] |
| `test_cft_driver_api` | Optional CUDA/driver API resolution [nccl_ep/tests/Makefile:40, 89-94] | Mocked / Host [nccl_ep/tests/Makefile:89-94] |
| `test_lifecycle` | Handle init/update, multi-iteration reuse [nccl_ep/tests/Makefile:52] | Multi-GPU (Rank-spawned) [nccl_ep/tests/run_tests.sh:148-176] |
| `test_output_layout` | Rank-major vs expert-major layouts [nccl_ep/tests/Makefile:59] | Multi-GPU (Rank-spawned) [nccl_ep/tests/run_tests.sh:148-176] |
| `test_ht_overflow_drop` | Overflow policy and token dropping [nccl_ep/tests/Makefile:50] | Multi-GPU (Rank-spawned) [nccl_ep/tests/run_tests.sh:148-176] |
| `test_public_struct_abi` | ABI compatibility and struct offsets [nccl_ep/tests/Makefile:60] | Multi-GPU (Rank-spawned) [nccl_ep/tests/run_tests.sh:148-176] |

Sources: `nccl_ep/tests/Makefile:38-64`, `nccl_ep/tests/run_tests.sh:32-176`

---

