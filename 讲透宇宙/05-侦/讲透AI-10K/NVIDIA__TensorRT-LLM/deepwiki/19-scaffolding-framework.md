<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-LLM · page 19 Scaffolding Framework · fetched 2026-11-19 -->

# Scaffolding Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/scaffolding/contrib/Dynasor/scaffolding_dynasor_run.py](examples/scaffolding/contrib/Dynasor/scaffolding_dynasor_run.py)
- [examples/scaffolding/run_basic_generation.py](examples/scaffolding/run_basic_generation.py)
- [examples/scaffolding/run_best_of_n_with_reward.py](examples/scaffolding/run_best_of_n_with_reward.py)
- [examples/scaffolding/run_majority_vote_aime24.py](examples/scaffolding/run_majority_vote_aime24.py)
- [examples/scaffolding/token_budget_majority_vote.py](examples/scaffolding/token_budget_majority_vote.py)
- [tensorrt_llm/scaffolding/__init__.py](tensorrt_llm/scaffolding/__init__.py)
- [tensorrt_llm/scaffolding/contrib/Dynasor/dynasor_controller.py](tensorrt_llm/scaffolding/contrib/Dynasor/dynasor_controller.py)
- [tensorrt_llm/scaffolding/controller.py](tensorrt_llm/scaffolding/controller.py)
- [tensorrt_llm/scaffolding/result.py](tensorrt_llm/scaffolding/result.py)
- [tensorrt_llm/scaffolding/scaffolding_llm.py](tensorrt_llm/scaffolding/scaffolding_llm.py)
- [tensorrt_llm/scaffolding/task.py](tensorrt_llm/scaffolding/task.py)
- [tensorrt_llm/scaffolding/task_collection.py](tensorrt_llm/scaffolding/task_collection.py)
- [tensorrt_llm/scaffolding/worker.py](tensorrt_llm/scaffolding/worker.py)
- [tests/unittest/scaffolding/test_bench.py](tests/unittest/scaffolding/test_bench.py)
- [tests/unittest/scaffolding/test_parallel_process.py](tests/unittest/scaffolding/test_parallel_process.py)
- [tests/unittest/scaffolding/test_scaffolding.py](tests/unittest/scaffolding/test_scaffolding.py)
- [tests/unittest/scaffolding/test_task_collection.py](tests/unittest/scaffolding/test_task_collection.py)
- [tests/unittest/scaffolding/test_worker.py](tests/unittest/scaffolding/test_worker.py)

</details>



## Purpose and scope

TensorRT-LLM’s scaffolding package provides an inference-time orchestration layer for test-time scaling workflows. It separates the orchestration strategy that decides what computational steps to perform from the workers that execute model generation, reward scoring, or auxiliary tasks. This parent page introduces the framework components and links to child pages for implementation details. 

- [Scaffolding Architecture and Controllers](#19.1) — Explain `ScaffoldingLlm`, Controller hierarchy (`MajorityVoteController`, `BestOfNController`, `PRMController`), Task/Worker abstractions, and the scaffolding execution model.
- [Scaffolding Workers and Backends](#19.2) — Document `TRTLLMWorker`, `OpenaiWorker`, MCP integration, trace replay, and contrib examples such as Dynasor and async generation.

Sources: [tensorrt_llm/scaffolding/__init__.py:2-27](), [tensorrt_llm/scaffolding/controller.py:17-33](), [tensorrt_llm/scaffolding/worker.py:50-64]()

---

## Framework overview

A `ScaffoldingLlm` is initialized with a prototype `Controller` and a mapping of worker roles to `Worker` instances [tensorrt_llm/scaffolding/scaffolding_llm.py:28-35](). Controllers yield lists of tasks or parallel process groups [tensorrt_llm/scaffolding/controller.py:25-33](), [tensorrt_llm/scaffolding/controller.py:36-47](), which the `ScaffoldingLlm` asynchronous event loop dispatches to the appropriate worker via `worker_tag` [tensorrt_llm/scaffolding/scaffolding_llm.py:69-92](), [tensorrt_llm/scaffolding/task.py:35-36]().

The runtime manages concurrent task execution, streaming outputs, and scope tracking across branching trajectories [tensorrt_llm/scaffolding/scaffolding_llm.py:69-132](). 

### High-level component interaction

**Diagram: Request flow from API to task worker**

```mermaid
flowchart LR
    Prompt["User prompt"] --> ScaffoldingLlm["ScaffoldingLlm"]
    ScaffoldingLlm --> Controller["Controller.generate"]
    Controller --> Tasks["Task list"]
    Tasks --> Dispatch["workers[task.worker_tag].run_task"]
    Dispatch --> Worker["Worker"]
    Worker --> Tasks
    Tasks --> Controller
    Controller --> Output["Scaffolding output"]

    subgraph CodeEntities["Code entity space"]
        ScaffoldingLlm
        Controller
        Tasks
        Dispatch
        Worker
    end
```

Sources: [tensorrt_llm/scaffolding/scaffolding_llm.py:69-92](), [tensorrt_llm/scaffolding/controller.py:25-33](), [tensorrt_llm/scaffolding/task.py:33-58](), [tensorrt_llm/scaffolding/worker.py:50-61]()

---

## Core components

| Component | Role | Code Reference |
| --- | --- | --- |
| `ScaffoldingLlm` | Main entry point that coordinates request queuing, controller execution, and asynchronous task dispatch. | [tensorrt_llm/scaffolding/scaffolding_llm.py:26-50]() |
| `Controller` | Abstract base class defining test-time scaling strategies via generator methods yielding tasks. | [tensorrt_llm/scaffolding/controller.py:17-33]() |
| `ParallelProcess` | Represents concurrent execution branches (e.g., Tree-of-Thought or Best-of-N branches) under isolated scopes. | [tensorrt_llm/scaffolding/controller.py:36-62]() |
| `Task` | Data structure carrying inputs, sampling parameters, routing tags, and results. | [tensorrt_llm/scaffolding/task.py:33-58]() |
| `Worker` | Execution backend base class routing tasks to registered handlers. | [tensorrt_llm/scaffolding/worker.py:50-64]() |

Sources: [tensorrt_llm/scaffolding/scaffolding_llm.py:26-50](), [tensorrt_llm/scaffolding/controller.py:17-62](), [tensorrt_llm/scaffolding/task.py:33-112](), [tensorrt_llm/scaffolding/worker.py:50-64]()

---

## Mapping strategies to code entities

The framework supports various test-time scaling strategies by composing specialized controllers and task types. For detailed architecture and controller implementations, see [Scaffolding Architecture and Controllers](#19.1).

**Diagram: Strategy names mapped to controller and task identifiers**

```mermaid
flowchart LR
    MajorityVote["Majority voting"] --> MajorityVoteController["MajorityVoteController"]
    BestOfN["Best-of-N with reward scoring"] --> BestOfNController["BestOfNController"]
    ProcessReward["Process reward scoring"] --> PRMController["PRMController"]
    BasicGeneration["Basic generation"] --> NativeGenerationController["NativeGenerationController"]

    MajorityVoteController --> GenerationTask["GenerationTask"]
    BestOfNController --> GenerationController["NativeGenerationController"]
    BestOfNController --> RewardController["PRMController"]
    NativeGenerationController --> GenerationTask

    subgraph CodeEntities["Code entity space"]
        MajorityVoteController
        BestOfNController
        PRMController
        NativeGenerationController
        GenerationTask
    end
```

Sources: [tensorrt_llm/scaffolding/__init__.py:3-6](), [tests/unittest/scaffolding/test_scaffolding.py:11-45](), [examples/scaffolding/run_best_of_n_with_reward.py:43-56](), [tensorrt_llm/scaffolding/controller.py:138-167](), [tensorrt_llm/scaffolding/task.py:65-112]()

### Example: majority vote and backend wiring

Scaffolding applications wire controllers together with specific workers. For instance, the AIME24 math evaluation example combines a `NativeGenerationController` with a `MajorityVoteController` and routes tasks through a `TRTLLMWorker` [examples/scaffolding/run_majority_vote_aime24.py:44-67]().

**Diagram: Example wiring in `run_majority_vote_aime24.py`**

```mermaid
flowchart LR
    Prompt["Prompt"] --> ScaffoldingLlm["ScaffoldingLlm"]
    ScaffoldingLlm --> MajorityVoteController["MajorityVoteController"]
    MajorityVoteController --> NativeGenerationController["NativeGenerationController"]
    NativeGenerationController --> GenerationTask["GenerationTask"]
    GenerationTask --> TRTLLMWorker["TRTLLMWorker"]
    TRTLLMWorker --> GenerationTask
    GenerationTask --> MajorityVoteController
    MajorityVoteController --> Result["Scaffolding result"]

    subgraph CodeEntities["Code entity space"]
        ScaffoldingLlm
        MajorityVoteController
        NativeGenerationController
        GenerationTask
        TRTLLMWorker
    end
```

Sources: [examples/scaffolding/run_majority_vote_aime24.py:44-67](), [examples/scaffolding/run_majority_vote_aime24.py:86-95]()

---

## Child Pages

For deeper technical details, refer to the following child pages:
- [Scaffolding Architecture and Controllers](#19.1)
- [Scaffolding Workers and Backends](#19.2)

Sources: [tensorrt_llm/scaffolding/__init__.py:2-27](), [tensorrt_llm/scaffolding/controller.py:17-33](), [tensorrt_llm/scaffolding/worker.py:50-64]()

---

