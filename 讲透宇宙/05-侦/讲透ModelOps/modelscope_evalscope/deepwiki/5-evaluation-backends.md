<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/evalscope · page 5 Evaluation Backends · fetched 2026-11-28 -->

# Evaluation Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evalscope/api/sandbox/__init__.py](evalscope/api/sandbox/__init__.py)
- [evalscope/backend/opencompass/tasks/eval_api.py](evalscope/backend/opencompass/tasks/eval_api.py)
- [evalscope/backend/opencompass/tasks/eval_datasets.py](evalscope/backend/opencompass/tasks/eval_datasets.py)
- [evalscope/evaluator/perf_collector.py](evalscope/evaluator/perf_collector.py)
- [evalscope/report/combinator.py](evalscope/report/combinator.py)
- [evalscope/run.py](evalscope/run.py)
- [evalscope/utils/doc_utils/translate_description.py](evalscope/utils/doc_utils/translate_description.py)
- [evalscope/utils/tqdm_utils/progress_tracker.py](evalscope/utils/tqdm_utils/progress_tracker.py)
- [evalscope/version.py](evalscope/version.py)
- [requirements/opencompass.txt](requirements/opencompass.txt)
- [requirements/vlmeval.txt](requirements/vlmeval.txt)
- [tests/agent/test_sandbox_service.py](tests/agent/test_sandbox_service.py)

</details>



EvalScope provides a pluggable architecture that supports multiple evaluation backends. While the **Native Backend** is the default and recommended engine for most tasks (LLM, VLM, and Agent evaluation), EvalScope also integrates industry-standard frameworks like **OpenCompass**, **VLMEvalKit**, and **RAGEval** to leverage their specific benchmark ecosystems and existing workflows.

For detailed implementation of the built-in evaluation system, see [Native Backend](#5.1). For specific third-party integrations, see [OpenCompass Backend](#5.2), [VLMEvalKit Backend](#5.3), and [RAGEval Backend](#5.4).

## Backend Types

EvalScope categorizes backends into several types, each mapped to specific manager classes that handle the underlying framework's configuration and execution lifecycle.

| Backend Type | Target Models | Manager Class | Key Feature |
|--------------|---------------|---------------|-------------|
| **Native** | LLM, VLM, Agent | `DefaultEvaluator` | Unified evaluation for LLM/VLM/Embedding/T2I models. |
| **OpenCompass** | Text LLMs | `OpenCompassBackendManager` | Support for OpenCompass datasets and API model configuration. |
| **VLMEvalKit** | Multimodal (VLM) | `VLMEvalKitBackendManager` | Support for 70+ VLM benchmarks via `ms-vlmeval`. |
| **RAGEval** | Embedding, Reranker | `RAGEvalBackendManager` | MTEB benchmark support and RAG component evaluation. |

Sources: [evalscope/run.py:113-124](), [evalscope/constants.py:10-10]()

## Backend Architecture

The architecture follows a delegation pattern. The `run_task` function serves as the entry point, which calls `run_single_task` to determine if the evaluation should be handled by the Native engine or routed to a specialized backend manager.

### Logic Flow for Backend Selection
The routing logic resides in `evalscope/run.py` [evalscope/run.py:19-48](). If `eval_backend` in the `TaskConfig` is not set to `EvalBackend.NATIVE`, the system invokes `run_non_native_backend` [evalscope/run.py:36-37](), which retrieves the appropriate manager via `get_backend_manager_class` [evalscope/run.py:111-128]().

**Backend Routing and Entity Mapping**

```mermaid
graph TB
    subgraph "Input Layer: Code Entity Space"
        TaskCfg["TaskConfig (dataclass)"]
        RunTask["run_task()"]
    end
    
    subgraph "Routing Layer: evalscope/run.py"
        CheckBackend{"eval_backend?"}
        NativePath["evaluate_model()"]
        NonNativePath["run_non_native_backend()"]
    end
    
    subgraph "Execution Layer: Backend Managers"
        OC_Mgr["OpenCompassBackendManager"]
        VLM_Mgr["VLMEvalKitBackendManager"]
        RAG_Mgr["RAGEvalBackendManager"]
    end
    
    subgraph "Native Layer: evalscope/api/evaluator.py"
        DefEval["DefaultEvaluator"]
    end
    
    RunTask --> TaskCfg
    TaskCfg --> CheckBackend
    
    CheckBackend -- "NATIVE / None" --> NativePath
    NativePath --> DefEval
    
    CheckBackend -- "OPEN_COMPASS" --> NonNativePath
    CheckBackend -- "VLM_EVAL_KIT" --> NonNativePath
    CheckBackend -- "RAG_EVAL" --> NonNativePath
    
    NonNativePath -- "get_backend_manager_class()" --> OC_Mgr
    NonNativePath -- "get_backend_manager_class()" --> VLM_Mgr
    NonNativePath -- "get_backend_manager_class()" --> RAG_Mgr
```

Sources: [evalscope/run.py:19-48](), [evalscope/run.py:92-108](), [evalscope/run.py:111-128]()

## Backend Integration Details

### Native Backend
The Native backend is the core of EvalScope. It is recommended for LLM, VLM, and Agent evaluation as it provides a unified interface. It uses `LazyModel` [evalscope/run.py:141-141]() for efficient model loading and supports sandbox execution for code-heavy benchmarks [evalscope/run.py:51-61](). It also includes a `ProgressTracker` to monitor evaluation status in real-time [evalscope/utils/tqdm_utils/progress_tracker.py:14-41]().

For details, see [Native Backend](#5.1).

### OpenCompass Backend
EvalScope provides an advanced encapsulation of OpenCompass via the `OpenCompassBackendManager`. It simplifies task submission for language models and supports a wide range of datasets such as `gsm8k`, `ARC_c`, and `ceval` [evalscope/backend/opencompass/tasks/eval_datasets.py:5-54](). It requires the `ms-opencompass` dependency [requirements/opencompass.txt:1-1]().

For details, see [OpenCompass Backend](#5.2).

### VLMEvalKit Backend
This backend uses `ms-vlmeval` [requirements/vlmeval.txt:1-1]() and is managed by `VLMEvalKitBackendManager`. It supports lightweight multimodal evaluation tasks and handles its own work directory structure within the EvalScope ecosystem [evalscope/run.py:79-80]().

**Multimodal Backend Comparison**

```mermaid
graph LR
    subgraph "VLM Evaluation Space"
        NativeVLM["evaluate_model() (Native)"]
        KitVLM["VLMEvalKitBackendManager"]
    end
    
    subgraph "Model Integration Entities"
        LazyModel["LazyModel"]
        OpenAI_API["ApiModelConfig"]
    end
    
    subgraph "Dependencies"
        MS_VLM["ms-vlmeval"]
    end
    
    NativeVLM --- LazyModel
    KitVLM --- MS_VLM
    KitVLM --- OpenAI_API
```

For details, see [VLMEvalKit Backend](#5.3).

### RAGEval Backend
Managed by `RAGEvalBackendManager`, this backend is integrated for evaluating Embedding and Reranker models. It primarily supports the **MTEB** (Massive Text Embedding Benchmark) suite and **CLIP** benchmarks [evalscope/run.py:81-88]().

For details, see [RAGEval Backend](#5.4).

## Summary of Child Pages

| Page | Description |
|------|-------------|
| [Native Backend](#5.1) | Default engine with support for LLM, VLM, Agent, and tool integration. |
| [OpenCompass Backend](#5.2) | Integration with OpenCompass for comprehensive text-only benchmark suites. |
| [VLMEvalKit Backend](#5.3) | Specialized multimodal evaluation using the `ms-vlmeval` toolkit. |
| [RAGEval Backend](#5.4) | Evaluation for embedding models, rerankers, and RAG pipelines via MTEB. |

Sources: [evalscope/run.py:111-128](), [evalscope/constants.py:10-15]()

---

