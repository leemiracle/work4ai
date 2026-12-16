<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/DI-engine · page 2 Core Architecture · fetched 2026-11-13 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [README.md](README.md)
- [conda/meta.yaml](conda/meta.yaml)
- [ding/__init__.py](ding/__init__.py)
- [ding/entry/serial_entry_offline.py](ding/entry/serial_entry_offline.py)
- [ding/example/dqn_nstep.py](ding/example/dqn_nstep.py)
- [ding/framework/__init__.py](ding/framework/__init__.py)
- [ding/framework/context.py](ding/framework/context.py)
- [ding/framework/middleware/functional/ctx_helper.py](ding/framework/middleware/functional/ctx_helper.py)
- [ding/framework/parallel.py](ding/framework/parallel.py)
- [ding/framework/task.py](ding/framework/task.py)
- [ding/framework/tests/context_fake_data.py](ding/framework/tests/context_fake_data.py)
- [ding/framework/tests/test_context.py](ding/framework/tests/test_context.py)
- [ding/framework/tests/test_parallel.py](ding/framework/tests/test_parallel.py)
- [ding/framework/tests/test_task.py](ding/framework/tests/test_task.py)
- [ding/framework/tests/test_wrapper.py](ding/framework/tests/test_wrapper.py)
- [ding/model/template/vac.py](ding/model/template/vac.py)
- [ding/policy/base_policy.py](ding/policy/base_policy.py)
- [ding/utils/__init__.py](ding/utils/__init__.py)
- [ding/utils/log_helper.py](ding/utils/log_helper.py)
- [ding/utils/log_writer_helper.py](ding/utils/log_writer_helper.py)
- [ding/utils/memory_helper.py](ding/utils/memory_helper.py)
- [ding/utils/pytorch_ddp_dist_helper.py](ding/utils/pytorch_ddp_dist_helper.py)
- [ding/utils/tests/test_k8s_launcher.py](ding/utils/tests/test_k8s_launcher.py)
- [ding/utils/tests/test_log_helper.py](ding/utils/tests/test_log_helper.py)
- [ding/utils/tests/test_log_writer_helper.py](ding/utils/tests/test_log_writer_helper.py)
- [ding/utils/tests/test_memory_helper.py](ding/utils/tests/test_memory_helper.py)
- [ding/worker/learner/base_learner.py](ding/worker/learner/base_learner.py)
- [ding/worker/learner/learner_hook.py](ding/worker/learner/learner_hook.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the core architecture of DI-engine, a generalized decision intelligence engine for PyTorch. It explains the foundational components, their interactions, and the overall system design that powers the various reinforcement learning algorithms in the framework. This page focuses on the internal architecture rather than the usage patterns - for information about how to use DI-engine to implement specific algorithms, see the respective algorithm pages or the [Getting Started](#1.2) guide.

DI-engine's architecture is designed to be modular, extensible, and focused on reinforcement learning workflows. It provides a python-first, asynchronous-native framework built around a task middleware model that coordinates the essential components of reinforcement learning systems: environments, policies, and models.

## High-Level Architecture Overview

```mermaid
graph TD
    subgraph "Core Framework" ["Core Framework"]
        Task["Task & Context"]
        Config["Configuration System"]
        Middleware["Middleware System"]
    end
    
    subgraph "Policy System" ["Policy System"]
        BasePolicy["Base Policy"]
        CommandMode["Command Mode"]
        LearningAlgorithms["RL Algorithms<br>(DQN, PPO, SAC, etc.)"]
    end
    
    subgraph "Model System" ["Model System"]
        ModelRegistry["MODEL_REGISTRY"]
        ModelTemplates["Model Templates"]
        ModelComponents["Model Components<br>(Encoders, Heads)"]
    end
    
    subgraph "Environment System" ["Environment System"]
        BaseEnv["BaseEnv Interface"]
        EnvWrapper["DingEnvWrapper"]
        EnvManager["Environment Managers"]
    end
    
    subgraph "Pipeline System" ["Pipeline System"]
        SerialPipeline["Serial Pipeline"]
        Collectors["Collectors"]
        Evaluators["Evaluators"]
        Learners["Learners"]
        Buffer["Replay Buffer"]
    end
    
    Task --> Middleware
    Task --> SerialPipeline
    
    Config --> BasePolicy
    Config --> EnvManager
    Config --> ModelTemplates
    
    BasePolicy --> CommandMode
    CommandMode --> LearningAlgorithms
    
    LearningAlgorithms --> ModelTemplates
    ModelRegistry --> ModelTemplates
    ModelTemplates --> ModelComponents
    
    EnvManager --> EnvWrapper
    EnvWrapper --> BaseEnv
    
    SerialPipeline --> Collectors
    SerialPipeline --> Evaluators
    SerialPipeline --> Learners
    SerialPipeline --> Buffer
    
    Collectors --> EnvManager
    Collectors --> BasePolicy
    Evaluators --> EnvManager
    Evaluators --> BasePolicy
    Learners --> BasePolicy
```

Sources:
- [README.md:47-63](README.md:47-63)
- [setup.py:38-52](setup.py:38-52)
- [ding/utils/__init__.py:1-44](ding/utils/__init__.py:1-44)

## Framework Core Components

The foundation of DI-engine is built on several key abstractions that structure and orchestrate the workflow of reinforcement learning algorithms. These core components provide the framework within which the rest of the system operates.

### Task and Context

At the heart of DI-engine's architecture is the Task and Context system that orchestrates the workflow of RL algorithms.

```mermaid
classDiagram
    class Task {
        +start(async_mode, ctx, labels) Task
        +use(fn, lock) Task
        +forward(fn, ctx) Generator
        +backward(backward_stack) None
        +run(max_step) None
        +emit(event, *args, **kwargs) None
        +on(event, fn) None
        +wait_for(event, timeout) Any
        -_middleware List
        -_async_stack List
        -_backward_stack OrderedDict
        -_finish boolean
    }
    
    class Context {
        +renew() Context
        +keep(*keys) None
        +has_attr(key) boolean
    }
    
    class OnlineRLContext {
        +total_step int
        +env_step int
        +env_episode int
        +train_iter int
        +train_data Dict
        +train_output Dict
        +obs Tensor
        +action Dict
        +inference_output Dict
        +eval_value float
    }
    
    class OfflineRLContext {
        +total_step int
        +trained_env_step int
        +train_epoch int
        +train_iter int
        +train_data Dict
        +train_output Dict
        +eval_value float
    }
    
    Context <|-- OnlineRLContext
    Context <|-- OfflineRLContext
    Task --> Context : uses
```

- **Task**: Manages the execution flow of the middleware pipeline. It handles execution order, provides async capability, and facilitates communication between components.
- **Context**: Acts as a data container that passes information between middleware. Different context types (OnlineRLContext, OfflineRLContext) store different types of training state.

The Task system provides:
- **Sequential and asynchronous execution modes**: Tasks can run middleware sequentially or in parallel
- **Event-based communication**: Components can emit and listen for events
- **Generator-based control flow**: Middleware can yield to pause execution at strategic points

Sources:
- [ding/framework/task.py:69-553](ding/framework/task.py:69-553)
- [ding/framework/context.py:7-104](ding/framework/context.py:7-104)
- [ding/framework/tests/test_task.py:10-383](ding/framework/tests/test_task.py:10-383)
- [ding/framework/tests/context_fake_data.py:1-69](ding/framework/tests/context_fake_data.py:1-69)

### Middleware System

The middleware system provides a flexible way to define and compose processing steps in the RL pipeline.

```mermaid
graph TD
    subgraph "Middleware Architecture"
        Task["Task"] -- "registers" --> Middleware1["Middleware Function 1"]
        Task -- "registers" --> Middleware2["Middleware Function 2"]
        Task -- "passes" --> Context["Context"]
        Middleware1 -- "reads/writes" --> Context
        Middleware2 -- "reads/writes" --> Context
    end
    
    subgraph "Common Middleware"
        Collector["StepCollector"]
        Evaluator["InteractionEvaluator"]
        Learner["OffPolicyLearner"]
        DataHandler["DataPusher"]
    end
    
    subgraph "Execution Flow"
        Forward["task.forward()"]
        Backward["task.backward()"]
        Run["task.run()"]
        
        Forward --> Backward
        Backward --> Run
    end
```

- **Middleware**: Functions that process the context data and implement steps of the RL workflow
- **Pipeline composition**: Middleware can be composed sequentially or in parallel
- **Yield mechanism**: Middleware can yield control flow to implement before/after patterns

Middleware follows a simple pattern - they are functions that receive a context object, process it, and optionally yield to implement pre/post processing:

```python
def example_middleware(ctx):
    # Pre-processing
    ctx.some_value = prepare_data()
    yield  # Control returns after all other middleware has executed
    # Post-processing
    process_results(ctx.results)
```

Sources:
- [ding/framework/task.py:16-54](ding/framework/task.py:16-54)
- [ding/framework/middleware/functional/ctx_helper.py:1-29](ding/framework/middleware/functional/ctx_helper.py:1-29)
- [ding/example/dqn_nstep.py:1-64](ding/example/dqn_nstep.py:1-64)

### Parallel Execution

DI-engine supports distributed execution through its Parallel system, enabling multi-process and multi-node training.

```mermaid
classDiagram
    class Parallel {
        +runner(n_parallel_workers, mq_type, protocol, topology) Callable
        +on(event, fn) None
        +emit(event, *args, **kwargs) None
        +stop() None
        -_retries int
        -_event_loop EventLoop
        -_listener Thread
    }
    
    class MessageQueue {
        +subscribe(topic) None
        +publish(topic, msg) None
        +recv() Tuple
        +listen() None
    }
    
    Parallel --> MessageQueue : uses
    Parallel --> "EventLoop" : uses
```

Key features of the parallel system:
- **Process-based parallelism**: Spawns multiple processes for parallel execution
- **Message-passing communication**: Uses message queues for inter-process communication
- **Event-based API**: Provides emit/on methods for publishing and subscribing to events
- **Network topologies**: Supports different connection patterns (mesh, star, etc.)
- **Auto-recovery**: Can automatically recover from crashes in worker processes

Sources:
- [ding/framework/parallel.py:1-413](ding/framework/parallel.py:1-413)
- [ding/framework/tests/test_parallel.py:1-157](ding/framework/tests/test_parallel.py:1-157)
- [ding/utils/pytorch_ddp_dist_helper.py:1-251](ding/utils/pytorch_ddp_dist_helper.py:1-251)

## Policy System

The Policy system is the core component for implementing reinforcement learning algorithms. It defines how agents interact with environments, learn from data, and make decisions.

```mermaid
classDiagram
    class Policy {
        +default_config() EasyDict
        +learn_mode learn_function
        +collect_mode collect_function
        +eval_mode eval_function
        #_init_learn() None
        #_init_collect() None
        #_init_eval() None
        #_forward_learn(data) Dict
        #_forward_collect(data) Dict
        #_forward_eval(data) Dict
        #_create_model(cfg, model) Module
    }
    
    class PolicyMode {
        +forward(data) Dict
        +reset() None
        +state_dict() Dict
        +load_state_dict(state_dict) None
    }
    
    class CommandModePolicy {
        +_pre_process(obs) Dict
        +_post_process(output) Dict
        #command mode logic
    }
    
    class DQNPolicy {
        #DQN algorithm implementation
    }
    
    class PPOPolicy {
        #PPO algorithm implementation
    }
    
    class SACPolicy {
        #SAC algorithm implementation
    }
    
    Policy <|-- CommandModePolicy
    CommandModePolicy <|-- DQNPolicy
    CommandModePolicy <|-- PPOPolicy
    CommandModePolicy <|-- SACPolicy
    
    Policy --> "3" PolicyMode : has
```

The Policy system has several key design features:

1. **Three operational modes**:
   - **Learn mode**: For updating the policy from collected data
   - **Collect mode**: For interacting with environments to gather experiences
   - **Eval mode**: For evaluating policy performance

2. **Command Mode Architecture**: All specific algorithm policies inherit from a CommandModePolicy, which provides common pre/post-processing operations.

3. **Configuration System**: Policies use a recursive configuration system, where derived policies inherit and extend base configurations.

4. **Model Integration**: Policies are responsible for creating and using neural network models that implement the algorithm's decision-making and learning capabilities.

Sources:
- [ding/policy/base_policy.py:14-630](ding/policy/base_policy.py:14-630)
- [README.md:194-247](README.md:194-247)

## Model System

The Model system defines the neural network architectures that implement the various reinforcement learning algorithms. It provides a modular approach to building and combining model components.

```mermaid
graph TD
    subgraph "Model Registry System"
        ModelRegistry["MODEL_REGISTRY"]
        ModelCreation["create_model()"]
        
        ModelRegistry --> ModelCreation
    end
    
    subgraph "Model Templates"
        VACModel["VAC (Value Actor-Critic)"]
        DQNModel["DQN"]
        QACModel["QAC (Q Actor-Critic)"]
    end
    
    subgraph "Model Components"
        Encoders["Encoders<br>FCEncoder, ConvEncoder"]
        Heads["Heads<br>DiscreteHead, ReparameterizationHead"]
        Wrappers["Wrappers<br>TargetNetwork, HiddenState"]
    end
    
    ModelCreation --> VACModel
    ModelCreation --> DQNModel
    ModelCreation --> QACModel
    
    VACModel --> Encoders
    VACModel --> Heads
    
    DQNModel --> Encoders
    DQNModel --> Heads
    
    QACModel --> Encoders
    QACModel --> Heads
    
    VACModel --> Wrappers
    DQNModel --> Wrappers
    QACModel --> Wrappers
```

Key components of the Model system:

1. **Registry Pattern**: Models are registered with MODEL_REGISTRY and can be created by name.

2. **Model Templates**: Pre-defined architectures like VAC (Value Actor-Critic), DQN, etc., that implement specific algorithms.

3. **Component Composition**:
   - **Encoders**: Transform observations into feature representations (FCEncoder, ConvEncoder, etc.)
   - **Heads**: Output action distributions or value estimates (DiscreteHead, ReparameterizationHead, etc.)
   - **Wrappers**: Add functionality to models (TargetNetwork, HiddenState, etc.)

4. **Forward Mode Selection**: Models can have different forward methods for different purposes (e.g., `compute_actor`, `compute_critic`).

Example of a model template (VAC - Value Actor-Critic):

The VAC model shows how components are combined into a complete architecture:
- Observation input → Encoder → Actor and Critic Heads → Action logits and state values
- Supports discrete, continuous, and hybrid action spaces
- Configurable sharing of encoder between actor and critic

Sources:
- [ding/model/template/vac.py:1-384](ding/model/template/vac.py:1-384)
- [ding/utils/__init__.py:20-24](ding/utils/__init__.py:20-24)

## Environment System

The Environment system provides a standardized interface for interacting with a variety of reinforcement learning environments. It handles the communication between the agent and the environment.

```mermaid
classDiagram
    class BaseEnv {
        <<Interface>>
        +reset() observation
        +step(action) Tuple
        +close() None
        +seed(seed) None
        +observation_space Any
        +action_space Any
    }
    
    class DingEnvWrapper {
        -_env BaseEnv
        -_cfg Dict
        +reset() observation
        +step(action) Tuple
        +close() None
        +seed(seed, dynamic_seed) None
        +random_action() action
    }
    
    class BaseEnvManager {
        -_env_states List
        -_env_seed int
        +reset(reset_param) List
        +step(actions) List
        +seed(seed, dynamic_seed) None
        +launch(reset_param) None
        +close() None
    }
    
    class AsyncSubprocessEnvManager {
        -_env_fn Callable
        -_shared_memory Any
        -_conn List
        +reset(reset_param) List
        +step(actions) List
        -_worker_fn_robust() None
        -_wait() List
    }
    
    class SyncSubprocessEnvManager {
        +step(actions) List
    }
    
    BaseEnv <|-- DingEnvWrapper : implements
    BaseEnvManager <|-- AsyncSubprocessEnvManager : extends
    AsyncSubprocessEnvManager <|-- SyncSubprocessEnvManager : extends
    BaseEnvManager o-- DingEnvWrapper : manages
```

Key components of the Environment system:

1. **BaseEnv Interface**: Defines the standard methods for environment interaction (reset, step, close, seed).

2. **DingEnvWrapper**: Adapts various environments (Gym, Gymnasium, etc.) to the BaseEnv interface.

3. **Environment Managers**: Coordinate multiple environments for parallel data collection.
   - **AsyncSubprocessEnvManager**: Runs environments in separate processes asynchronously.
   - **SyncSubprocessEnvManager**: Runs environments in separate processes synchronously.
   - **GymVectorEnvManager**: Uses Gym's vectorized environment implementation.

4. **Vectorized Execution**: Enables efficient interaction with multiple environments in parallel.

The environment system supports:
- Various action spaces (discrete, continuous, hybrid)
- Dynamic and fixed seeding for reproducibility
- Environment state serialization for checkpointing
- Automatic retry mechanisms for robustness

Sources:
- [README.md:122-174](README.md:122-174)

## Pipeline System

The Pipeline system orchestrates the training process by connecting the various components of the reinforcement learning workflow.

```mermaid
graph TD
    subgraph "Pipeline System"
        SerialPipeline["Serial Pipeline"]
        
        subgraph "Components"
            Collector["Collector"]
            Evaluator["Evaluator"]
            Learner["Learner"]
            Buffer["Replay Buffer"]
        end
        
        SerialPipeline --> Collector
        SerialPipeline --> Evaluator
        SerialPipeline --> Learner
        SerialPipeline --> Buffer
        
        Collector --> Buffer
        Buffer --> Learner
        Learner --> Policy
        Evaluator --> Policy
        Collector --> Policy
    end
    
    subgraph "Learner Components"
        BaseLearner["BaseLearner"]
        Hooks["Learner Hooks"]
        LogBuffer["Log Buffer"]
        
        BaseLearner --> Hooks
        BaseLearner --> LogBuffer
    end
    
    Policy["Policy System"]
    Environment["Environment System"]
    
    Collector --> Environment
    Evaluator --> Environment
```

Key components of the Pipeline system:

1. **Serial Pipeline**: Orchestrates the training loop by coordinating the other components.

2. **Collector**: Gathers experiences by having the agent interact with the environment.
   - Manages the exploration-exploitation tradeoff
   - Collects transitions (state, action, reward, next state)
   - Handles episode boundaries and terminal states

3. **Buffer**: Stores collected experiences for training.
   - Supports various sampling strategies (uniform, prioritized, etc.)
   - May implement additional processing (n-step returns, etc.)

4. **Learner**: Updates the policy based on collected experiences.
   - Implements the optimization step of RL algorithms
   - Tracks training statistics and learning progress
   - Manages model checkpoints and logging

5. **Evaluator**: Assesses the performance of the current policy.
   - Runs the policy without exploration
   - Computes performance metrics (episode returns, success rate, etc.)
   - May visualize agent behavior

The BaseLearner class handles the learning process with features like:
- Hook system for extensibility (save checkpoints, log metrics, etc.)
- Monitoring training metrics
- Automatic logging to console and tensorboard
- Distributed training support

Sources:
- [ding/worker/learner/base_learner.py:16-634](ding/worker/learner/base_learner.py:16-634)
- [ding/worker/learner/learner_hook.py:1-344](ding/worker/learner/learner_hook.py:1-344)
- [ding/utils/log_helper.py:1-174](ding/utils/log_helper.py:1-174)
- [ding/utils/log_writer_helper.py:1-135](ding/utils/log_writer_helper.py:1-135)

## Integration and Data Flow

Here we illustrate how all the components interact in a complete training pipeline:

```mermaid
sequenceDiagram
    participant CLI as CLI Entry
    participant Pipe as Serial Pipeline
    participant Col as Collector
    participant Env as Environment
    participant Buf as Buffer
    participant Learn as Learner
    participant Pol as Policy
    participant Eval as Evaluator
    
    CLI->>Pipe: Initialize training
    Pipe->>Col: Create collector
    Pipe->>Env: Create environment
    Pipe->>Buf: Create buffer
    Pipe->>Learn: Create learner
    Pipe->>Eval: Create evaluator
    Pipe->>Pol: Create policy
    
    loop Training Loop
        Col->>Pol: Get action (collect mode)
        Pol-->>Col: Return action
        Col->>Env: Apply action
        Env-->>Col: Return observation, reward, done
        Col->>Buf: Store transition
        
        Buf->>Learn: Provide training batch
        Learn->>Pol: Update policy (learn mode)
        Pol-->>Learn: Return training metrics
        
        Eval->>Pol: Get action (eval mode)
        Pol-->>Eval: Return action
        Eval->>Env: Apply action
        Env-->>Eval: Return observation, reward, done
        Eval->>Pipe: Report evaluation metrics
        
        Pipe->>Pipe: Check stopping condition
    end
```

Key integration points:

1. **Configuration Flow**: Configuration parameters flow from the entry point through the pipeline to each component.

2. **Data Flow**:
   - Environment generates observations and rewards
   - Policy generates actions based on observations
   - Collector mediates the interaction and stores transitions
   - Buffer provides data batches to the learner
   - Learner updates the policy
   - Evaluator assesses policy performance

3. **Control Flow**: The task system manages the execution order, ensuring that steps happen in the correct sequence:
   - Collection happens before learning
   - Learning happens before evaluation
   - State is maintained across iterations

4. **Event System**: Components can communicate through the event system:
   - Learner can emit training statistics
   - Evaluator can emit performance metrics
   - Pipeline can emit control events (stop, pause, resume)

Sources:
- [ding/entry/serial_entry_offline.py:18-113](ding/entry/serial_entry_offline.py:18-113)
- [ding/framework/__init__.py:1-12](ding/framework/__init__.py:1-12)

## Advanced Features

DI-engine includes several advanced features that enhance its capabilities:

### Memory Profiling and Optimization

DI-engine provides tools for monitoring and optimizing memory usage:

```mermaid
graph TD
    subgraph "Memory Profiling System"
        Profiler["SimpleMemoryProfiler"]
        MemState["SimpleMemState"]
        ActState["ActivationMemState"]
        
        Profiler --> MemState
        Profiler --> ActState
        
        MemState --> ModelView["Model Memory View"]
        ActState --> ActivationView["Activation Memory View"]
    end
```

- **Memory Profiler**: Tracks memory usage of model parameters, gradients, and activations
- **Memory Tracking**: Hierarchical view of memory usage by model component
- **Visualization**: Generates visualizations of memory usage patterns

Sources:
- [ding/utils/memory_helper.py:1-376](ding/utils/memory_helper.py:1-376)
- [ding/utils/tests/test_memory_helper.py:1-40](ding/utils/tests/test_memory_helper.py:1-40)

### Deployment and Distribution

DI-engine supports deployment on various platforms:

```mermaid
graph TD
    subgraph "Deployment Options"
        Docker["Docker Containers"]
        K8s["Kubernetes"]
        
        Docker --> K8s
        
        K8sLauncher["K8sLauncher"]
        OrchestratorLauncher["OrchestratorLauncher"]
        
        K8s --> K8sLauncher
        K8sLauncher --> OrchestratorLauncher
    end
```

- **Docker Integration**: Ready-to-use Docker images for different environments
- **Kubernetes Support**: Orchestration for large-scale training
- **Multi-GPU Training**: Distributed data parallel training on multiple GPUs

Sources:
- [ding/utils/tests/test_k8s_launcher.py:1-77](ding/utils/tests/test_k8s_launcher.py:1-77)

## Summary

DI-engine's core architecture is built on a flexible framework of Task and Middleware that coordinate the key components of reinforcement learning systems:

- **Policy System**: Implements RL algorithms with learn, collect, and eval modes
- **Model System**: Provides modular neural network components for implementing policies
- **Environment System**: Standardizes interaction with various simulation environments
- **Pipeline System**: Orchestrates the training process connecting all components

This architecture enables:
1. **Modularity**: Components can be developed and tested independently
2. **Flexibility**: Different algorithms can be implemented by combining components
3. **Scalability**: Distributed training across multiple processes and machines
4. **Extensibility**: New features can be added through the middleware system

The middleware-based approach also makes it easy to implement common RL practices like:
- Checkpointing and restoration
- Logging and visualization
- Custom data processing
- Complex training schedules

Sources:
- [README.md:47-126](README.md:47-126)
- [CHANGELOG:1-554](CHANGELOG:1-554)

---

