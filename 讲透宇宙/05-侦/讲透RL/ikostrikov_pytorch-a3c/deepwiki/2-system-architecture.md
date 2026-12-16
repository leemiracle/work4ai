<!-- source: DeepWiki mcp.deepwiki.com · repo ikostrikov/pytorch-a3c · page 2 System Architecture · fetched 2026-12-07 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [train.py](train.py)

</details>



This document describes the overall system design and multiprocess architecture of the pytorch-a3c implementation. It covers how the main components interact through shared memory, process coordination mechanisms, and the data flow between training and evaluation workers. For details on the A3C algorithm implementation, see [Algorithm Background](#1.2). For specific component functionality, see [Core Components](#3).

## Architecture Overview

The pytorch-a3c system implements a distributed reinforcement learning architecture where multiple training processes asynchronously update a shared neural network model. The system is designed around PyTorch's multiprocessing capabilities to achieve parallelism without requiring explicit synchronization between workers.

### High-Level System Design

```mermaid
graph TB
    subgraph "Process Orchestrator"
        main_py["main.py"]
    end
    
    subgraph "Shared Memory Resources"
        shared_model["shared_model: ActorCritic"]
        shared_optimizer["optimizer: SharedAdam"]
        counter["counter: mp.Value('i', 0)"]
        lock["lock: mp.Lock()"]
    end
    
    subgraph "Worker Processes"
        train_0["train(rank=0)"]
        train_1["train(rank=1)"]
        train_n["train(rank=n)"]
        test_process["test()"]
    end
    
    subgraph "Environment Layer"
        env_0["create_atari_env()"]
        env_1["create_atari_env()"]
        env_n["create_atari_env()"]
        env_test["create_atari_env()"]
    end
    
    main_py --> shared_model
    main_py --> shared_optimizer
    main_py --> counter
    main_py --> lock
    
    main_py --> train_0
    main_py --> train_1
    main_py --> train_n
    main_py --> test_process
    
    train_0 --> env_0
    train_1 --> env_1
    train_n --> env_n
    test_process --> env_test
    
    train_0 -.-> shared_model
    train_1 -.-> shared_model
    train_n -.-> shared_model
    test_process -.-> shared_model
    
    train_0 -.-> shared_optimizer
    train_1 -.-> shared_optimizer
    train_n -.-> shared_optimizer
```

The system follows a master-worker pattern where `main.py` acts as the orchestrator, creating shared resources and spawning worker processes. Each worker operates independently while accessing shared model parameters.

**Sources:** [main.py:45-78](), [train.py:17-110]()

## Multiprocess Architecture

### Process Creation and Management

The system creates `args.num_processes` training workers plus one evaluation worker. Each process runs independently with its own environment instance and local model copy.

```mermaid
graph LR
    subgraph "main.py Process Creation"
        parse_args["args = parser.parse_args()"]
        create_shared["shared_model = ActorCritic()"]
        share_memory["shared_model.share_memory()"]
        create_optimizer["optimizer = SharedAdam()"]
        spawn_test["mp.Process(target=test)"]
        spawn_train["mp.Process(target=train)"]
    end
    
    parse_args --> create_shared
    create_shared --> share_memory
    share_memory --> create_optimizer
    create_optimizer --> spawn_test
    create_optimizer --> spawn_train
```

The process spawning occurs in [main.py:68-77](), where the test process is created first, followed by training processes in a loop. Each training process receives a unique `rank` parameter for seeding and identification.

**Sources:** [main.py:68-77](), [main.py:53-61]()

### Process Synchronization Mechanisms

The system uses several synchronization primitives to coordinate between processes:

| Mechanism | Type | Purpose | Location |
|-----------|------|---------|----------|
| `counter` | `mp.Value('i', 0)` | Global step counting | [main.py:65]() |
| `lock` | `mp.Lock()` | Protect counter updates | [main.py:66]() |
| `shared_model.share_memory()` | PyTorch tensor sharing | Parameter synchronization | [main.py:55]() |
| `optimizer.share_memory()` | Custom SharedAdam | Gradient sharing | [main.py:61]() |

The `counter` tracks global training steps across all processes, protected by the `lock` during increments in [train.py:66-67](). This enables monitoring training progress and early termination conditions.

**Sources:** [main.py:65-66](), [train.py:66-67]()

## Shared Memory Design

### Model Parameter Sharing

The core innovation is the shared `ActorCritic` model that allows asynchronous parameter updates. Each training worker maintains a local copy but periodically synchronizes with the shared version.

```mermaid
graph TD
    subgraph "Shared Memory Space"
        shared_params["shared_model.parameters()"]
        shared_state["shared_model.state_dict()"]
    end
    
    subgraph "Training Process 1"
        local_model_1["model = ActorCritic()"]
        load_state_1["model.load_state_dict()"]
        compute_grads_1["loss.backward()"]
        share_grads_1["ensure_shared_grads()"]
    end
    
    subgraph "Training Process 2"
        local_model_2["model = ActorCritic()"]
        load_state_2["model.load_state_dict()"]
        compute_grads_2["loss.backward()"]
        share_grads_2["ensure_shared_grads()"]
    end
    
    shared_state --> load_state_1
    shared_state --> load_state_2
    
    share_grads_1 --> shared_params
    share_grads_2 --> shared_params
    
    compute_grads_1 --> share_grads_1
    compute_grads_2 --> share_grads_2
```

The synchronization pattern follows these steps:
1. Load shared parameters: `model.load_state_dict(shared_model.state_dict())` [train.py:37]()
2. Compute local gradients through backpropagation [train.py:105]()
3. Copy gradients to shared model: `ensure_shared_grads(model, shared_model)` [train.py:108]()
4. Apply updates via shared optimizer [train.py:109]()

**Sources:** [train.py:37](), [train.py:105](), [train.py:108-109](), [train.py:9-14]()

### SharedAdam Optimizer

The custom `SharedAdam` optimizer from `my_optim.py` enables distributed parameter updates. Unlike standard optimizers, it maintains shared momentum buffers across processes.

```mermaid
graph LR
    subgraph "SharedAdam Architecture"
        shared_params["shared_model.parameters()"]
        shared_state["optimizer.state (shared)"]
        step_method["optimizer.step()"]
    end
    
    subgraph "Process 1 Gradients"
        grad_1["param.grad from process 1"]
    end
    
    subgraph "Process 2 Gradients"
        grad_2["param.grad from process 2"]
    end
    
    grad_1 --> step_method
    grad_2 --> step_method
    step_method --> shared_params
    step_method --> shared_state
```

The `ensure_shared_grads` function [train.py:9-14]() copies computed gradients from local models to the shared model, enabling the `SharedAdam` optimizer to apply updates to shared parameters.

**Sources:** [main.py:60-61](), [train.py:9-14](), [train.py:108-109]()

## Process Coordination Flow

### Training Worker Lifecycle

Each training worker follows a continuous loop with periodic synchronization points:

```mermaid
graph TD
    start["Process Start"]
    seed["torch.manual_seed(args.seed + rank)"]
    create_env["env = create_atari_env()"]
    create_model["model = ActorCritic()"]
    
    sync_point["model.load_state_dict(shared_model.state_dict())"]
    collect_exp["Collect num_steps experience"]
    compute_loss["Compute policy + value loss"]
    backprop["loss.backward()"]
    share_grads["ensure_shared_grads()"]
    update["optimizer.step()"]
    increment["counter.value += 1"]
    
    start --> seed
    seed --> create_env
    create_env --> create_model
    create_model --> sync_point
    sync_point --> collect_exp
    collect_exp --> compute_loss
    compute_loss --> backprop
    backprop --> share_grads
    share_grads --> update
    update --> increment
    increment --> sync_point
```

The critical synchronization occurs at [train.py:37]() where workers load the latest shared parameters before each training iteration. This ensures workers benefit from updates made by other processes.

**Sources:** [train.py:17-110](), [train.py:37](), [train.py:66-67]()

### Evaluation Process Integration

The evaluation process runs independently, periodically loading shared model parameters to assess performance:

```mermaid
graph LR
    subgraph "test.py Process"
        load_shared["model.load_state_dict(shared_model.state_dict())"]
        run_episode["Run evaluation episode"]
        log_results["Print reward, FPS metrics"]
        check_stuck["Anti-sticking mechanism"]
    end
    
    subgraph "Shared Resources"
        shared_model_test["shared_model"]
        counter_test["counter.value"]
    end
    
    shared_model_test --> load_shared
    counter_test --> check_stuck
    load_shared --> run_episode
    run_episode --> log_results
    log_results --> check_stuck
    check_stuck --> load_shared
```

The evaluation worker accesses `counter.value` to monitor global training progress and implements an anti-sticking mechanism to detect when training has stalled.

**Sources:** [main.py:68-70](), [test.py]() (referenced but not provided in full)

This architecture enables scalable asynchronous learning where adding more training processes increases parallelism without requiring complex coordination protocols. The shared memory design minimizes communication overhead while maintaining consistency through the synchronized parameter updates.

---

