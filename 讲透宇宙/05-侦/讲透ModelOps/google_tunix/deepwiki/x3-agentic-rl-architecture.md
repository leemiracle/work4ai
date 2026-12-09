<!-- source: DeepWiki mcp.deepwiki.com · repo google/tunix · extra page Agentic RL Architecture · fetched 2026-11-28 -->

# Agentic RL Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/deepscaler/train_deepscaler_nb.py](examples/deepscaler/train_deepscaler_nb.py)
- [examples/deepswe/train_deepswe_nb.py](examples/deepswe/train_deepswe_nb.py)
- [tests/experimental/queue_manager/trajectory_queue_manager_test.py](tests/experimental/queue_manager/trajectory_queue_manager_test.py)
- [tests/experimental/worker/trainer_worker_test.py](tests/experimental/worker/trainer_worker_test.py)
- [tests/generate/vllm_driver_test.py](tests/generate/vllm_driver_test.py)
- [tests/rl/agentic/agentic_grpo_learner_test.py](tests/rl/agentic/agentic_grpo_learner_test.py)
- [tests/rl/agentic/agentic_rl_learner_test.py](tests/rl/agentic/agentic_rl_learner_test.py)
- [tests/rl/agentic/pipeline/rollout_orchestrator_test.py](tests/rl/agentic/pipeline/rollout_orchestrator_test.py)
- [tests/rl/agentic/queue_manager/group_queue_manager_test.py](tests/rl/agentic/queue_manager/group_queue_manager_test.py)
- [tests/rl/agentic/trajectory/trajectory_collect_engine_test.py](tests/rl/agentic/trajectory/trajectory_collect_engine_test.py)
- [tests/rl/packing_test.py](tests/rl/packing_test.py)
- [tests/utils/trajectory_logger_test.py](tests/utils/trajectory_logger_test.py)
- [tunix/experimental/queue_manager/trajectory_queue_manager.py](tunix/experimental/queue_manager/trajectory_queue_manager.py)
- [tunix/generate/vllm_async_driver.py](tunix/generate/vllm_async_driver.py)
- [tunix/rl/agentic/agentic_grpo_learner.py](tunix/rl/agentic/agentic_grpo_learner.py)
- [tunix/rl/agentic/agentic_rl_learner.py](tunix/rl/agentic/agentic_rl_learner.py)
- [tunix/rl/agentic/agents/agent_types.py](tunix/rl/agentic/agents/agent_types.py)
- [tunix/rl/agentic/pipeline/rollout_orchestrator.py](tunix/rl/agentic/pipeline/rollout_orchestrator.py)
- [tunix/rl/agentic/queue_manager/group_queue_manager.py](tunix/rl/agentic/queue_manager/group_queue_manager.py)
- [tunix/rl/agentic/trajectory/trajectory_collect_engine.py](tunix/rl/agentic/trajectory/trajectory_collect_engine.py)
- [tunix/utils/trajectory_logger.py](tunix/utils/trajectory_logger.py)

</details>



## Purpose and Scope

This document explains the experimental agentic reinforcement learning (RL) architecture in Tunix (`tunix/rl/agentic/`), designed to support multi-turn agent-environment interactions, tool use, and asynchronous trajectory collection. It covers core classes such as `AgenticRLLearner`, `RolloutOrchestrator`, `GroupQueueManager`, and `TrajectoryCollectEngine`, along with the producer-consumer async pattern that decouples parallel trajectory generation from model updates.

Sources: `tunix/rl/agentic/agentic_rl_learner.py:15-186]`, `tunix/rl/agentic/pipeline/rollout_orchestrator.py:47-90]`, `tunix/rl/agentic/queue_manager/group_queue_manager.py:37-96]`, `tunix/rl/agentic/trajectory/trajectory_collect_engine.py:43-125]()

## Architecture Overview and Code Entity Mapping

The agentic RL framework translates natural language specifications of agentic loops and reinforcement learning objectives into concrete JAX/Python code entities. The diagram below bridges the natural language conceptual space to the exact code classes and files implemented in Tunix.

### Natural Language to Code Entity Space

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_Learner[""Agentic RL Learner""]
        NL_Orchestrator[""Parallel Rollout Orchestrator""]
        NL_Queue[""Group Queue Manager""]
        NL_Engine[""Single Episode Trajectory Engine""]
        NL_Config[""Algorithm Configuration""]
    end

    subgraph "Code Entity Space"
        CE_Learner[""AgenticRLLearner<br/>tunix/rl/agentic/agentic_rl_learner.py:101""]
        CE_Grpo[""GRPOLearner<br/>tunix/rl/agentic/agentic_grpo_learner.py""]
        CE_Orchestrator[""RolloutOrchestrator<br/>tunix/rl/agentic/pipeline/rollout_orchestrator.py:47""]
        CE_Queue[""GroupQueueManager<br/>tunix/rl/agentic/queue_manager/group_queue_manager.py:37""]
        CE_Engine[""TrajectoryCollectEngine<br/>tunix/rl/agentic/trajectory/trajectory_collect_engine.py:43""]
        CE_Config[""AgenticRLConfig<br/>tunix/rl/agentic/agentic_rl_learner.py:67""]
    end

    NL_Learner -.-> CE_Learner
    NL_Learner -.-> CE_Grpo
    NL_Orchestrator -.-> CE_Orchestrator
    NL_Queue -.-> CE_Queue
    NL_Engine -.-> CE_Engine
    NL_Config -.-> CE_Config

    style CE_Learner fill:#f9f9f9,stroke:#333,stroke-width:1px
    style CE_Grpo fill:#f9f9f9,stroke:#333,stroke-width:1px
    style CE_Orchestrator fill:#f9f9f9,stroke:#333,stroke-width:1px
    style CE_Queue fill:#f9f9f9,stroke:#333,stroke-width:1px
    style CE_Engine fill:#f9f9f9,stroke:#333,stroke-width:1px
    style CE_Config fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: `tunix/rl/agentic/agentic_rl_learner.py:67-101]`, `tunix/rl/agentic/pipeline/rollout_orchestrator.py:47-85]`, `tunix/rl/agentic/queue_manager/group_queue_manager.py:37-63]`, `tunix/rl/agentic/trajectory/trajectory_collect_engine.py:43-71]()

## Core Components

### AgenticRLLearner Base Class

`AgenticRLLearner` (`tunix/rl/agentic/agentic_rl_learner.py`) is the abstract base class managing asynchronous agentic RL workflows. It wraps an `RLEngine` (`rl_engine`), initializes reward managers via `function_registry`, sets external management flags on trainers, and coordinates the producer-consumer async queues.

The base configuration is defined by `AgenticRLConfig`:

```python
@dataclasses.dataclass(slots=True, kw_only=True)
class AgenticRLConfig(algo_config_lib.AlgorithmConfig):
  system_prompt: str = ""
  reward_manager: str = "agentic-sequence-level"
  max_response_length: int = 1024
  max_concurrency: int = 32
  off_policy_steps: int = 0
  num_generations: int = 1
  num_iterations: int = 1
  episode_timeout: float = 1800.0
  filter_statuses: Optional[Set] = None
  overlong_filter: bool = False
  use_rollout_logps: bool = True
```

Sources: `tunix/rl/agentic/agentic_rl_learner.py:67-96]`, `tunix/rl/agentic/agentic_rl_learner.py:101-170]()

### RolloutOrchestrator

`RolloutOrchestrator` (`tunix/rl/agentic/pipeline/rollout_orchestrator.py`) manages concurrent execution of multiple agent-environment pairs using `TrajectoryCollectEngine` instances. It coordinates batching through `GroupQueueManager` and uses a `RolloutSyncLock` to synchronize rollouts.

Key methods include `_collect_trajectory()`, `_run_and_queue_one_episode()`, and `_runner()` which runs the episodic loop for each pair `[tunix/rl/agentic/pipeline/rollout_orchestrator.py:91-176]()`.

Sources: `tunix/rl/agentic/pipeline/rollout_orchestrator.py:47-90]`, `tunix/rl/agentic/pipeline/rollout_orchestrator.py:91-176]()`

### Group Queue Manager

`GroupQueueManager` (`tunix/rl/agentic/queue_manager/group_queue_manager.py`) manages collections of items grouped by pluggable strategies (such as `group_id` or prompt indices). 

- **Buckets**: Items are accumulated in `self._buckets` until a group reaches `group_size` or satisfies `group_fn` `[tunix/rl/agentic/queue_manager/group_queue_manager.py:74-86]()`.
- **Filtering**: Candidate groups pass through `filter_fn` to separate valid items from filtered-out items `[tunix/rl/agentic/queue_manager/group_queue_manager.py:158-171]()`.
- **Concurrency**: Consumers await ready groups using `asyncio.Lock` and `asyncio.Event` (`self._have_ready`) `[tunix/rl/agentic/queue_manager/group_queue_manager.py:98-100]`, `[tunix/rl/agentic/queue_manager/group_queue_manager.py:182-195]()`.

Sources: `tunix/rl/agentic/queue_manager/group_queue_manager.py:37-96]`, `tunix/rl/agentic/queue_manager/group_queue_manager.py:128-195]()`

### TrajectoryCollectEngine

`TrajectoryCollectEngine` (`tunix/rl/agentic/trajectory/trajectory_collect_engine.py`) executes complete rollout episodes by managing the interaction loop between an LLM-based agent (`ConversationAgentBase`) and a task environment (`BaseTaskEnv`) `[tunix/rl/agentic/trajectory/trajectory_collect_engine.py:43-54]()`.

It supports running synchronous functions via `_run_with_timing` in executors, tracks environment latencies (`env_time`), computes Monte Carlo returns, and respects response token limits and timeouts `[tunix/rl/agentic/trajectory/trajectory_collect_engine.py:106-170]()`.

Sources: `tunix/rl/agentic/trajectory/trajectory_collect_engine.py:43-125]`, `tunix/rl/agentic/trajectory/trajectory_collect_engine.py:146-172]()`

## Producer-Consumer Async Pattern

The agentic RL pipeline operates via an asynchronous producer-consumer architecture, decoupling trajectory generation from gradient updates.

### Asynchronous Data Flow Diagram

```mermaid
graph TB
    subgraph "Producer Loop (Async)"
        Dataset["Dataset Iterator<br/>(Prompts)"]
        PromptQ["Prompt Queue<br/>(queue.Queue)"]
        Producer["_producer()<br/>(Async Coroutine)"]
        Orchestrator["RolloutOrchestrator<br/>(_runner tasks)"]
        Engine["TrajectoryCollectEngine<br/>(Agent-Env Interaction)"]
        TrainDataQ["Train Data Queue<br/>(queue.Queue)"]
    end

    subgraph "Consumer Loop (Main Trainer)"
        Consumer["_data_consumer_batch_generator()"]
        Trainer["rl_engine.actor_trainer.update()"]
        Sync["sync_weights()<br/>(Policy Version Increment)"]
    end

    Dataset --> PromptQ
    PromptQ --> Producer
    Producer --> Orchestrator
    Orchestrator --> Engine
    Engine --> TrainDataQ
    TrainDataQ --> Consumer
    Consumer --> Trainer
    Trainer --> Sync
    Sync -.->|"Updated Weights"| Engine

    style PromptQ fill:#f9f9f9,stroke:#333,stroke-width:1px
    style TrainDataQ fill:#f9f9f9,stroke:#333,stroke-width:1px
```

### Async Iterator and Queue Synchronization

`AgenticRLLearner` defines an internal `_AsyncQueueIterator` class that bridges synchronous `queue.Queue` instances to asynchronous iteration loops using `loop.run_in_executor(None, self.q.get)` `[tunix/rl/agentic/agentic_rl_learner.py:104-123]()`. 

Sources: `tunix/rl/agentic/agentic_rl_learner.py:101-123]()`

---

