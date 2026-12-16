<!-- source: DeepWiki mcp.deepwiki.com · repo jundot/omlx · page 11 Model Quantization (oQ) · fetched 2026-11-19 -->

# Model Quantization (oQ)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/oQ_Quantization.md](docs/oQ_Quantization.md)
- [omlx/admin/oq_manager.py](omlx/admin/oq_manager.py)
- [omlx/model_discovery.py](omlx/model_discovery.py)
- [omlx/oq.py](omlx/oq.py)
- [omlx/utils/model_loading.py](omlx/utils/model_loading.py)
- [tests/test_model_discovery.py](tests/test_model_discovery.py)
- [tests/test_model_loading.py](tests/test_model_loading.py)
- [tests/test_oq.py](tests/test_oq.py)
- [tests/test_oq_manager.py](tests/test_oq_manager.py)

</details>



Model Quantization (oQ) is oMLX's universal mixed-precision quantization system designed specifically for Apple Silicon [omlx/oq.py:2-8](). Unlike standard fixed-bit quantization, oQ uses a data-driven approach to measure layer sensitivity and allocate precision where it matters most for model performance, producing standard MLX safetensors models that do not require custom loaders [docs/oQ_Quantization.md:1-5]().

This page provides a high-level overview of the quantization system. For deep technical details, refer to the child pages:
- [oQ Quantization Pipeline](#11.1)
- [OQManager and Quantization Orchestration](#11.2)
- [Model Discovery and Loading](#11.3)

---

## 11.1. oQ Quantization Pipeline

The quantization pipeline handles the transformation of full-precision weights (`bfloat16`/`float16`) into compact, mixed-precision MLX representations [omlx/oq.py:2-10](). It supports quantization levels ranging from `oQ2` to `oQ8`, leveraging the `universal_quant_predicate` decision engine to protect critical layers (such as attention projections, MoE shared experts, and output heads) while compressing bulk weights [omlx/oq.py:59-66](), [docs/oQ_Quantization.md:58-67]().

The pipeline supports both memory-efficient streaming execution via memory mapping (`mmap`) and enhanced post-training quantization paths that incorporate importance matrices (`imatrix`) for error minimization [omlx/oq.py:2208-2230](), [docs/oQ_Quantization.md:35-49]().

For complete details on levels, sensitivity measurement, budget planning, and execution paths, see [oQ Quantization Pipeline](#11.1).

Sources: [omlx/oq.py:2-66](), [docs/oQ_Quantization.md:1-67]()

---

## 11.2. OQManager and Quantization Orchestration

Task management, background execution, and user-facing monitoring for quantization are handled by `OQManager` [omlx/admin/oq_manager.py:158-164](). It mirrors the design patterns of the download manager, using `asyncio.Semaphore(1)` to enforce sequential execution and prevent memory contention during heavy calibration workloads [omlx/admin/oq_manager.py:165-178]().

`OQManager` manages `QuantTask` instances through distinct lifecycle phases—tracking real-time progress, error states, and providing cooperative cancellation hooks [omlx/admin/oq_manager.py:37-92]().

For detailed documentation on asynchronous scheduling and telemetry, see [OQManager and Quantization Orchestration](#11.2).

Sources: [omlx/admin/oq_manager.py:37-178]()

---

## 11.3. Model Discovery and Loading

Before quantization or inference can occur, model directories must be scanned and parsed to identify model architectures and estimate memory footprints [omlx/model_discovery.py:5-16](). The discovery subsystem identifies model types (LLM, VLM, embedding, reranker, and audio models) and dispatches appropriate pre-load configuration patches [omlx/model_discovery.py:31-36](), [omlx/utils/model_loading.py:16-19]().

This subsystem ensures that custom architectures and special weight layouts are correctly understood before checkpoints are opened or quantized [omlx/utils/model_loading.py:43-57]().

For a full breakdown of directory scanning, architecture detection, and footprint estimation, see [Model Discovery and Loading](#11.3).

Sources: [omlx/model_discovery.py:5-36](), [omlx/utils/model_loading.py:16-57]()

---

## System Architecture

The following diagram illustrates how user requests from the admin dashboard flow through the orchestration layer into the core quantization logic and disk storage.

**Quantization System Architecture**
```mermaid
graph TD
    subgraph "AdminLayer["Admin Dashboard UI"]"
        UI["_models.html"] --> API["Admin API Routes"]
    end

    subgraph "OrchestrationLayer["Orchestration Layer"]"
        API --> OQM["OQManager"]
        OQM --> Task["QuantTask"]
    end

    subgraph "LogicLayer["Quantization Logic"]"
        Task --> SQU["quantize_oq_streaming"]
        SQU --> QP["universal_quant_predicate"]
        QP --> Plan["_build_quant_plan"]
    end

    subgraph "StorageLayer["File Storage"]"
        Task --> Src["Source Safetensors"]
        Task --> Dst["Quantized Safetensors"]
    end
```
Sources: [omlx/admin/oq_manager.py:157-177](), [omlx/oq.py:1072-1110](), [omlx/oq.py:2208-2230]()

---

## Code Entity Space Mapping

The following diagrams map high-level quantization concepts to their concrete code implementations in the codebase.

**Entity Mapping: Pipeline and Orchestration**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace1["Natural Language Concepts"]"
        L1["Quantization Level"]
        L2["Task Scheduling"]
        L3["Model Discovery"]
    end

    subgraph "CodeEntitySpace1["Code Entities"]"
        C1["OQ_LEVELS"]
        C2["OQManager"]
        C3["detect_model_type"]
    end

    L1 -.-> C1
    L2 -.-> C2
    L3 -.-> C3
```
Sources: [omlx/oq.py:66](), [omlx/admin/oq_manager.py:158](), [omlx/model_discovery.py:23]()

**Entity Mapping: Decision and Budget Planning**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace2["Natural Language Concepts"]"
        L4["Decision Logic"]
        L5["Budget Planning"]
        L6["Sensitivity Measurement"]
    end

    subgraph "CodeEntitySpace2["Code Entities"]"
        C4["universal_quant_predicate"]
        C5["_build_quant_plan"]
        C6["_measure_sensitivity"]
    end

    L4 -.-> C4
    L5 -.-> C5
    L6 -.-> C6
```
Sources: [omlx/oq.py:86](), [omlx/oq.py:36](), [omlx/oq.py:61]()

---

## Key Files

* `omlx/oq.py`: Core quantization logic, predicates, sensitivity measurement, and streaming paths [omlx/oq.py:2-10]().
* `omlx/admin/oq_manager.py`: Async task management, status tracking (`QuantStatus`), and progress reporting [omlx/admin/oq_manager.py:37-54]().
* `omlx/model_discovery.py`: Model directory scanning and model type classification [omlx/model_discovery.py:5-36]().
* `omlx/utils/model_loading.py`: Model loading helpers and pre-load transform patch dispatch [omlx/utils/model_loading.py:2-19]().
* `docs/oQ_Quantization.md`: Technical documentation and benchmarks for the oQ system [docs/oQ_Quantization.md:1-25]().
* `tests/test_oq.py`: Test suite for bit-allocation logic and hybrid architecture guards [tests/test_oq.py:89-110]().

Sources: [omlx/oq.py](), [omlx/admin/oq_manager.py](), [omlx/model_discovery.py](), [omlx/utils/model_loading.py](), [docs/oQ_Quantization.md](), [tests/test_oq.py]()

---

