<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/nccl-extensions · extra page Configuration: Environment Variables and Policies · fetched 2026-11-24 -->

# Configuration: Environment Variables and Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nccl_ep/README.md](nccl_ep/README.md)
- [nccl_ep/docs/documentation/custom_allocators.md](nccl_ep/docs/documentation/custom_allocators.md)
- [nccl_ep/docs/documentation/eager_mode.md](nccl_ep/docs/documentation/eager_mode.md)
- [nccl_ep/docs/documentation/elastic_buffers.md](nccl_ep/docs/documentation/elastic_buffers.md)
- [nccl_ep/docs/documentation/execution_modes.md](nccl_ep/docs/documentation/execution_modes.md)
- [nccl_ep/docs/documentation/jit.md](nccl_ep/docs/documentation/jit.md)
- [nccl_ep/docs/documentation/overflow_policy.md](nccl_ep/docs/documentation/overflow_policy.md)
- [nccl_ep/docs/documentation/usage_examples.md](nccl_ep/docs/documentation/usage_examples.md)
- [nccl_ep/examples/nccl_ep_elastic_buffer.h](nccl_ep/examples/nccl_ep_elastic_buffer.h)
- [nccl_ep/ht_sm_policy.hpp](nccl_ep/ht_sm_policy.hpp)
- [nccl_ep/nccl_ep_env.cc](nccl_ep/nccl_ep_env.cc)
- [nccl_ep/nccl_ep_env.h](nccl_ep/nccl_ep_env.h)
- [nccl_ep/tests/test_elastic_buffer.cu](nccl_ep/tests/test_elastic_buffer.cu)
- [nccl_ep/tests/test_ht_dispatch_async.cu](nccl_ep/tests/test_ht_dispatch_async.cu)

</details>



## Purpose and Scope
This page covers the configuration subsystems of NCCL EP, detailing how runtime environment variables are parsed, validated, and stored via `ncclEpEnvConfig` [nccl_ep/nccl_ep_env.h:52-112](); how hardware streaming multi-processor (SM) counts and chunk sizes are allocated via SM policies [nccl_ep/ht_sm_policy.hpp:1-31](); overflow handling strategies (`NCCL_EP_OVERFLOW_TRAP` vs `NCCL_EP_OVERFLOW_DROP`) [nccl_ep/docs/documentation/overflow_policy.md:1-141](); eager mode per-iteration sizing [nccl_ep/docs/documentation/eager_mode.md:1-43](); zero-copy constraints and elastic GPU+CPU receive buffers [nccl_ep/docs/documentation/elastic_buffers.md:1-60](); and custom host memory allocators [nccl_ep/docs/documentation/custom_allocators.md:1-44]().

---

## 1. Environment Variable Parsing and Configuration Architecture

NCCL EP initializes runtime options once per EP group through `nccl_ep_env_init()`, reading process environment variables into a structured configuration object `ncclEpEnvConfig`. Individual handles read their group's configuration directly (`handle->group->env`) [nccl_ep/nccl_ep_env.h:10-18]. 

Variables are encapsulated using the `ncclEpEnvVar` struct, which tracks whether a variable was set (`is_set`), its variable name, its data type (`ncclEpEnvType::flag`, `ncclEpEnvType::ulong`, or `ncclEpEnvType::choice`), valid string choices, and a union holding the parsed value [nccl_ep/nccl_ep_env.h:28-50].

```mermaid
graph TD
    subgraph NaturalLanguage["Configuration Space"]
        Env[/"Process Environment Variables (std::getenv)"/]
    end

    subgraph CodeSpace["Code Entity Space"]
        Env --> Parse["nccl_ep_env.cc: parse_flag / parse_ulong / parse_choice"]
        Parse --> Var["ncclEpEnvVar struct (nccl_ep_env.h)"]
        Var --> Cfg["ncclEpEnvConfig struct (nccl_ep_env.h)"]
        Cfg --> Init["nccl_ep_env_init()"]
        Init --> Print["nccl_ep_env_print()"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Environment parsing flow mapping process environment strings to `ncclEpEnvConfig` through `nccl_ep_env_init`.*

Sources: `nccl_ep/nccl_ep_env.h` [nccl_ep/nccl_ep_env.h:28-112](), `nccl_ep/nccl_ep_env.cc` [nccl_ep/nccl_ep_env.cc:21-127]()

---

## 2. Core `NCCL_EP_*` Flags and Modifiers

The configuration subsystem supports boolean toggles, numeric parameters, and string-indexed choice settings:

* **Boolean Flags (`ncclEpEnvType::flag`)**: Case-insensitive parsing accepts `"1"`, `"on"`, or `"true"` for enabled, and `"0"`, `"off"`, or `"false"` for disabled [nccl_ep/nccl_ep_env.cc:21-33]. Key flags include `NCCL_EP_ENV_VERBOSE` (`cfg.verbose`), `NCCL_EP_DEBUG` (`cfg.debug`), duplication controls (`NCCL_EP_HT_EM_LOCAL_DUP`, `NCCL_EP_HT_EM_NVLINK_DUP`), pull-push scheduling (`NCCL_EP_HT_PULL_PUSH`), and counted fabric transport (`NCCL_EP_LL_CFT`) [nccl_ep/nccl_ep_env.h:52-112].
* **Choice Options (`ncclEpEnvType::choice`)**: String choices mapped to zero-based indices. For instance, `NCCL_EP_HT_RECV_TOPK_ORDER` accepts `"source-compact"` (default) or `"expert-ascend"` [nccl_ep/nccl_ep_env.h:73-76]; `NCCL_EP_DISPATCH_COPY_MODE` accepts `"CE"`, `"SIMT"`, or `"TMA"` [nccl_ep/nccl_ep_env.h:77-78]; and `NCCL_EP_DISPATCH_LSA` selects among `"simt"`, `"tma"`, or `"universal"` [nccl_ep/nccl_ep_env.h:103-107].
* **Numeric Parameters (`ncclEpEnvType::ulong`)**: Unsigned long integers configuring resource allocations such as `NCCL_EP_COMM_SMS`, `NCCL_EP_DISPATCH_SMS`, `NCCL_EP_COMBINE_SMS`, chunk budgets (`NCCL_EP_TOKENS_PER_CHUNK`), and pipeline stages (`NCCL_EP_DISPATCH_NUM_STAGES`) [nccl_ep/nccl_ep_env.h:81-92].

Sources: `nccl_ep/nccl_ep_env.h` [nccl_ep/nccl_ep_env.h:52-112](), `nccl_ep/nccl_ep_env.cc` [nccl_ep/nccl_ep_env.cc:87-177]()

---

## 3. High-Throughput (HT) SM and Chunk Policies

High-Throughput (HT) kernels dynamically resolve streaming multiprocessor (SM) geometry and chunk boundaries depending on the hardware architecture and layout configuration via policies defined in `ht_sm_policy.hpp` [nccl_ep/ht_sm_policy.hpp:1-31].

```mermaid
graph TD
    subgraph CodeSpace["ht_sm_policy.hpp Logic"]
        CheckDev{{"device_sm and expert_major?"}}
        CheckDev -- "Rubin (SM107) & Expert-Major" --> RubinSM["kHtRubinsExpertMajorSms (32 SMs)"]
        CheckDev -- "Expert-Major (Other)" --> EMDefault["kHtExpertMajorDefaultSms (24 SMs)"]
        CheckDev -- "Flat Layout" --> FlatDefault["kHtFlatDefaultSms (16 SMs)"]
        
        CheckBatch{{"max_dispatch_tokens >= kHtLargeBatchTokens (8192)?"}}
        CheckBatch -- "Yes" --> LargeBatch["kHtFlatCombineLargeBatchSms (32 SMs)"]
        CheckBatch -- "No" --> SmallBatch["kHtFlatDefaultSms (16 SMs)"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Hardware SM resolution paths implemented in `ht_sm_policy.hpp` (`ht_default_comm_sms` and `ht_flat_combine_default_sms`).*

Key constants and helper functions:
* `ht_default_comm_sms(unsigned int device_sm, bool expert_major)`: Returns `kHtRubinExpertMajorSms` (32) for SM107 expert-major paths, `kHtExpertMajorDefaultSms` (24) for standard expert-major, and `kHtFlatDefaultSms` (16) for flat layouts [nccl_ep/ht_sm_policy.hpp:9-21].
* `ht_flat_combine_default_sms(unsigned int max_dispatch_tokens_per_rank)`: Scales combine SMs to `kHtFlatCombineLargeBatchSms` (32) when tokens exceed `kHtLargeBatchTokens` (8192) [nccl_ep/ht_sm_policy.hpp:22-29].

Sources: `nccl_ep/ht_sm_policy.hpp` [nccl_ep/ht_sm_policy.hpp:1-31]()

---

## 4. Recv Overflow Policies

Because routing is data-dependent, a target rank can receive more tokens than its allocated `max_recv_tokens_per_rank` budget [nccl_ep/docs/documentation/overflow_policy.md:1-5]. Overflow checks occur inside handle creation/update metadata scans by validating staging buffers and output layouts [nccl_ep/docs/documentation/overflow_policy.md:10-36].

* **`NCCL_EP_OVERFLOW_TRAP` (Default)**: Executes `__trap()` on the device when an overflow occurs, aborting the process and tearing down the CUDA context after printing a diagnostic [nccl_ep/docs/documentation/overflow_policy.md:40-44].
* **`NCCL_EP_OVERFLOW_DROP`**: Discards overflowing tokens, clamping per-expert counts while allowing the pipeline to continue successfully (`ncclSuccess`) [nccl_ep/docs/documentation/overflow_policy.md:45-48]. Under this policy, `ncclEpLayoutInfo_t::recv_total_counter` reflects the true pre-drop token count, allowing callers to detect packet loss [nccl_ep/docs/documentation/overflow_policy.md:49-54].

Sources: `nccl_ep/docs/documentation/overflow_policy.md` [nccl_ep/docs/documentation/overflow_policy.md:1-141]()

---

## 5. Eager Mode and Execution Modes

### Eager Mode
Instead of reserving a fixed worst-case per-rank receive buffer (`max_recv_tokens_per_rank`), **Eager Mode** enables dynamic per-iteration sizing [nccl_ep/docs/documentation/eager_mode.md:1-10]. By initializing the group with `NCCL_EP_AUTO`, the host inspects `ncclEpLayoutInfo_t::recv_total_counter` after metadata evaluation to size dispatch recv buffers to the exact count required for the current iteration [nccl_ep/docs/documentation/eager_mode.md:15-20]. Eager mode requires `num_topk` specification for `NCCL_EP_LAYOUT_EXPERT_MAJOR`, disallows CUDA graph capture of dispatch, and excludes `NCCL_EP_OVERFLOW_DROP` [nccl_ep/docs/documentation/eager_mode.md:29-43].

### Synchronous vs. Staged Execution Modes
* **Synchronous Mode (Default)**: Allocates GPU resources for the duration of the call, waiting for data receipt without supporting compute-communication overlap [nccl_ep/docs/documentation/execution_modes.md:5-16].
* **Staged Mode (Low Latency Only)**: Splits dispatch/combine into send and receive phases using `send_only = true` in `ncclEpDispatchConfig_t` [nccl_ep/docs/documentation/execution_modes.md:18-24]. Resources are released immediately after initiating transfers, enabling overlap with local computation until final completion via `ncclEpComplete()` [nccl_ep/docs/documentation/execution_modes.md:20-41].

Sources: `nccl_ep/docs/documentation/eager_mode.md` [nccl_ep/docs/documentation/eager_mode.md:1-43](), `nccl_ep/docs/documentation/execution_modes.md` [nccl_ep/docs/documentation/execution_modes.md:1-41]()

---

## 6. Zero-Copy Modes and Elastic Receive Buffers

### Zero-Copy Access
Zero-copy modes bypass staging buffers by mapping caller-owned memory directly for peer access, eliminating internal memory copy overheads.

### Elastic Receive Buffers
An **elastic buffer** combines a GPU segment for common-case token volume with a CPU (HOST_NUMA) segment mapped via CUDA Virtual Memory Management (`cuMem*`) APIs to absorb rare tail-outliers [nccl_ep/docs/documentation/elastic_buffers.md:1-4]. 

* **Supported Configuration**: Only supported under `NCCL_EP_LAYOUT_EXPERT_MAJOR` with local-dup and NVLink-dup options disabled [nccl_ep/docs/documentation/elastic_buffers.md:7-14]. This forces the pipeline to use kernel SASS stores/loads (`ncclEpElasticAlloc`) rather than `cudaMemcpy`/`cudaMemset`, which fault on `cuMem` HOST_NUMA pointers [nccl_ep/docs/documentation/elastic_buffers.md:15-28].
* **API Reference**: Implemented via reference helpers in `nccl_ep_elastic_buffer.h` (`ncclEpElasticAlloc`, `ncclEpElasticFree`, `ncclEpElasticTotalBytes`) [nccl_ep/examples/nccl_ep_elastic_buffer.h:67-147]().

Sources: `nccl_ep/docs/documentation/elastic_buffers.md` [nccl_ep/docs/documentation/elastic_buffers.md:1-60](), `nccl_ep/examples/nccl_ep_elastic_buffer.h` [nccl_ep/examples/nccl_ep_elastic_buffer.h:1-147]()

---

## 7. Custom Memory Allocators

NCCL EP permits custom memory management strategies through callback configuration (`ncclEpAllocConfig_t`), allowing integration with framework allocators or custom memory pools [nccl_ep/docs/documentation/custom_allocators.md:1-4].

```c
typedef cudaError_t (*ncclEpAllocFn_t)(void** ptr, size_t size, void* context);
typedef cudaError_t (*ncclEpFreeFn_t)(void* ptr, void* context);

typedef struct {
    ncclEpAllocFn_t alloc_fn;  // NULL -> default cudaMalloc
    ncclEpFreeFn_t  free_fn;   // NULL -> default cudaFree
    void*           context;   // opaque pointer forwarded to every call
} ncclEpAllocConfig_t;
```
If `alloc_fn` or `free_fn` are left `NULL` (the default via `NCCL_EP_GROUP_CONFIG_INIT`), the runtime falls back to standard `cudaMalloc` and `cudaFree` [nccl_ep/docs/documentation/custom_allocators.md:44-45].

Sources: `nccl_ep/docs/documentation/custom_allocators.md` [nccl_ep/docs/documentation/custom_allocators.md:1-44]()

---

