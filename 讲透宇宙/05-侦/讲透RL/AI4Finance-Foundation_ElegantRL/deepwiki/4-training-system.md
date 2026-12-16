<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/ElegantRL · page 4 Training System · fetched 2026-11-13 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [elegantrl/__init__.py](elegantrl/__init__.py)
- [elegantrl/agents/AgentBase.py](elegantrl/agents/AgentBase.py)
- [elegantrl/agents/AgentDQN.py](elegantrl/agents/AgentDQN.py)
- [elegantrl/agents/AgentEmbedDQN.py](elegantrl/agents/AgentEmbedDQN.py)
- [elegantrl/agents/AgentPPO.py](elegantrl/agents/AgentPPO.py)
- [elegantrl/agents/AgentSAC.py](elegantrl/agents/AgentSAC.py)
- [elegantrl/agents/AgentTD3.py](elegantrl/agents/AgentTD3.py)
- [elegantrl/train/config.py](elegantrl/train/config.py)
- [elegantrl/train/evaluator.py](elegantrl/train/evaluator.py)
- [elegantrl/train/replay_buffer.py](elegantrl/train/replay_buffer.py)
- [elegantrl/train/run.py](elegantrl/train/run.py)
- [examples/demo_A2C_PPO_discrete.py](examples/demo_A2C_PPO_discrete.py)

</details>



The Training System in ElegantRL provides a framework for training reinforcement learning agents with various algorithms, supporting both single-process and distributed training across multiple CPUs and GPUs. This system handles the core training loop, experience collection, network updating, and agent evaluation.

For details about specific algorithms, see [Algorithms](#3), and for information about the configuration system, see [Configuration System](#4.1).

## Overview

The training system coordinates the iterative process of agent-environment interaction, experience collection, and policy improvement. It supports both on-policy and off-policy algorithms, enabling efficient training of various RL approaches from simple DQN to complex PPO and SAC implementations.

```mermaid
flowchart TD
    subgraph "Training Entry Points"
        TrainAgentEntryPoint["train_agent()"]
        SingleProcess["train_agent_single_process()"]
        MultiProcess["train_agent_multiprocessing()"]
        MultiGPU["train_agent_multiprocessing_multi_gpu()"]
        
        TrainAgentEntryPoint --> |"if_single_process=True"| SingleProcess
        TrainAgentEntryPoint --> |"if_single_process=False\nlearner_gpu_ids=()"| MultiProcess
        TrainAgentEntryPoint --> |"if_single_process=False\nlearner_gpu_ids != ()"| MultiGPU
    end
    
    subgraph "Single Process Flow"
        Config --> Env
        Config --> Agent
        Agent --> Buffer
        Agent --> Explore["explore_env()"]
        Explore --> Buffer["ReplayBuffer\nor Direct Buffer"]
        Buffer --> Update["update_net()"]
        Update --> Agent
        Agent --> Evaluator
        Evaluator --> SaveModel["Save Model"]
    end
    
    subgraph "Multi-Process Flow"
        MPConfig["Config"] --> MPPipes["Setup Pipes"]
        MPPipes --> LearnerProc["Learner Process"]
        MPPipes --> WorkerProcs["Worker Processes"]
        MPPipes --> EvalProc["Evaluator Process"]
        
        WorkerProcs --> |"send experiences"| LearnerProc
        LearnerProc --> |"send actor"| WorkerProcs
        LearnerProc --> |"send actor & stats"| EvalProc
        EvalProc --> |"send if_train signal"| LearnerProc
    end
```

Sources: [elegantrl/train/run.py:25-36](), [elegantrl/train/run.py:39-139](), [elegantrl/train/run.py:141-173](), [elegantrl/train/run.py:176-202]()

## Training Process Components

### Single-Process Training

The single-process training function (`train_agent_single_process`) handles the complete training loop in a sequential manner:

1. Initialize environment, agent, and evaluator
2. Set up replay buffer for off-policy algorithms
3. Execute the main training loop:
   - Collect experiences through agent-environment interaction
   - Store experiences in the buffer
   - Update agent's networks using collected experiences
   - Evaluate agent periodically and save checkpoints

```mermaid
sequenceDiagram
    participant Config
    participant Agent
    participant Environment
    participant Buffer as ReplayBuffer/Buffer
    participant Evaluator
    
    Config->>Environment: build_env()
    Config->>Agent: agent_class()
    Config->>Buffer: initialize
    Config->>Evaluator: initialize
    
    loop Training Loop
        Agent->>Environment: explore_env(env, horizon_len)
        Environment->>Agent: states, actions, rewards, etc.
        Agent->>Buffer: update(buffer_items) or buffer[:] = buffer_items
        
        Agent->>Agent: update_net(buffer)
        
        Evaluator->>Agent: evaluate_and_save(actor, steps, exp_r)
        Evaluator->>Evaluator: Check termination conditions
    end
    
    Agent->>Agent: save_or_load_agent(cwd, if_save=True)
    Buffer->>Buffer: save_or_load_history(cwd, if_save=True)
```

Sources: [elegantrl/train/run.py:39-139]()

### Multi-Process Training

The multi-process training functions use a more complex architecture with separate processes:

#### Process Types:

1. **Learner Process**: Responsible for network updates
   - Receives experiences from worker processes
   - Updates agent networks
   - Sends updated actor model to workers and evaluator

2. **Worker Processes**: Handle environment interaction
   - Collect experiences with the current policy
   - Send experiences to the learner process
   - Receive updated policy from learner

3. **Evaluator Process**: Assesses agent performance
   - Evaluates agent using the latest policy
   - Saves model checkpoints
   - Determines when to stop training

```mermaid
flowchart LR
    subgraph "Multi-Processing Architecture"
        direction TB
        
        subgraph "Worker Processes"
            Worker1["Worker 1"]
            Worker2["Worker 2"]
            WorkerN["Worker N"]
        end
        
        subgraph "Learner Process"
            Learner["Learner"]
            AgentNetworks["Agent Networks"]
            Buffer["Replay Buffer"]
            
            Learner --- AgentNetworks
            Learner --- Buffer
        end
        
        subgraph "Evaluator Process"
            Evaluator["Evaluator"]
            ModelStorage["Model Storage"]
            
            Evaluator --- ModelStorage
        end
        
        Worker1 -->|"Experiences"| Learner
        Worker2 -->|"Experiences"| Learner
        WorkerN -->|"Experiences"| Learner
        
        Learner -->|"Updated Actor"| Worker1
        Learner -->|"Updated Actor"| Worker2
        Learner -->|"Updated Actor"| WorkerN
        
        Learner -->|"Actor & Stats"| Evaluator
        Evaluator -->|"Training Signal"| Learner
    end
```

Sources: [elegantrl/train/run.py:141-173](), [elegantrl/train/run.py:176-202](), [elegantrl/train/run.py:205-357](), [elegantrl/train/run.py:360-417](), [elegantrl/train/run.py:420-474]()

### Multi-GPU Training

For multi-GPU training, the system extends the multi-process architecture to utilize multiple GPUs:

1. Each GPU runs a separate learner process
2. Learners communicate with each other to share experiences
3. Each learner has its own set of worker processes
4. Training is distributed across GPUs for better resource utilization

```mermaid
flowchart TD
    subgraph "Multi-GPU Architecture"
        direction TB
        
        subgraph "GPU 0"
            Learner0["Learner 0"]
            Workers0["Workers"]
            Eval0["Evaluator"]
            
            Workers0 -->|"Experiences"| Learner0
            Learner0 -->|"Actor"| Workers0
            Learner0 -->|"Actor & Stats"| Eval0
            Eval0 -->|"Training Signal"| Learner0
        end
        
        subgraph "GPU 1"
            Learner1["Learner 1"]
            Workers1["Workers"]
            Eval1["Evaluator"]
            
            Workers1 -->|"Experiences"| Learner1
            Learner1 -->|"Actor"| Workers1
            Learner1 -->|"Actor & Stats"| Eval1
            Eval1 -->|"Training Signal"| Learner1
        end
        
        subgraph "GPU N"
            LearnerN["Learner N"]
            WorkersN["Workers"]
            EvalN["Evaluator"]
            
            WorkersN -->|"Experiences"| LearnerN
            LearnerN -->|"Actor"| WorkersN
            LearnerN -->|"Actor & Stats"| EvalN
            EvalN -->|"Training Signal"| LearnerN
        end
        
        Learner0 <-->|"Experience Sharing"| Learner1
        Learner1 <-->|"Experience Sharing"| LearnerN
        Learner0 <-->|"Experience Sharing"| LearnerN
    end
```

Sources: [elegantrl/train/run.py:165-202]()

## Key Components in Detail

### Agent Exploration

Agents use the `explore_env` method to interact with environments and collect experiences:

```mermaid
flowchart TD
    subgraph "Agent Exploration"
        direction TB
        
        AgentBase["AgentBase.explore_env()"]
        
        AgentBase -->|"if_vec_env=False"| ExploreOneEnv["_explore_one_env()"]
        AgentBase -->|"if_vec_env=True"| ExploreVecEnv["_explore_vec_env()"]
        
        ExploreOneEnv -->|"1. Get action"| ExploreAction["explore_action()"]
        ExploreOneEnv -->|"2. Take step"| EnvStep["env.step()"]
        ExploreOneEnv -->|"3. Collect"| ReturnItems["return (states, actions, rewards, undones, unmasks)"]
        
        ExploreVecEnv -->|"1. Get batch actions"| VecAction["explore_action()"]
        ExploreVecEnv -->|"2. Take parallel steps"| VecStep["env.step()"]
        ExploreVecEnv -->|"3. Collect"| ReturnVecItems["return (states, actions, rewards, undones, unmasks)"]
    end
```

Sources: [elegantrl/agents/AgentBase.py:70-170]()

### Network Updates

The `update_net` method handles network updates using collected experiences:

```mermaid
flowchart TD
    subgraph "Network Update Process"
        direction TB
        
        UpdateNet["AgentBase.update_net()"]
        
        UpdateNet -->|"1. Prepare Data"| ProcessBuffer["Process buffer data"]
        ProcessBuffer -->|"if lambda_fit_cum_r != 0"| UpdateCumR["update_cum_rewards()"]
        
        ProcessBuffer -->|"2. Loop through batches"| UpdateLoop["for update_t in range(update_times)"]
        UpdateLoop -->|"3. Calculate objectives"| UpdateObj["update_objectives()"]
        
        UpdateObj -->|"4. Calculate critic loss"| CriticLoss["obj_critic"]
        UpdateObj -->|"5. Update critic"| UpdateCritic["optimizer_backward(cri_optimizer, obj_critic)"]
        UpdateObj -->|"6. Soft update target"| SoftUpdate["soft_update(cri_target, cri, tau)"]
        
        UpdateObj -->|"7. Calculate actor loss"| ActorLoss["obj_actor"]
        UpdateObj -->|"8. Update actor"| UpdateActor["optimizer_backward(act_optimizer, -obj_actor)"]
        UpdateObj -->|"9. Soft update target"| SoftUpdateActor["soft_update(act_target, act, tau)"]
    end
```

Sources: [elegantrl/agents/AgentBase.py:172-224](), [elegantrl/agents/AgentPPO.py:135-171](), [elegantrl/agents/AgentSAC.py:42-86]()

### Replay Buffer Management

The replay buffer stores and manages transitions for experience replay in off-policy algorithms:

```mermaid
flowchart LR
    subgraph "Replay Buffer Management"
        direction TB
        
        Buffer["ReplayBuffer"]
        
        subgraph "Buffer Structure"
            States["states: Tensor[max_size, num_seqs, state_dim]"]
            Actions["actions: Tensor[max_size, num_seqs, action_dim]"]
            Rewards["rewards: Tensor[max_size, num_seqs]"]
            Undones["undones: Tensor[max_size, num_seqs]"]
            Unmasks["unmasks: Tensor[max_size, num_seqs]"]
        end
        
        Buffer -->|"update(items)"| UpdateBuffer["Store new experiences"]
        Buffer -->|"sample(batch_size)"| SampleBuffer["Sample random batch"]
        Buffer -->|"sample_for_per(batch_size)"| SamplePER["Prioritized sampling"]
        
        UpdateBuffer --> CircularBuffer["Handle circular buffer logic"]
        
        SamplePER --> SumTree["Use SumTree for PER"]
        SamplePER --> IsWeights["Calculate importance weights"]
        
        Buffer -->|"save_or_load_history()"| SaveLoad["Save/Load buffer state"]
    end
```

Sources: [elegantrl/train/replay_buffer.py:11-224]()

### Evaluator System

The evaluator assesses agent performance, saves models, and manages the training progress:

```mermaid
flowchart TD
    subgraph "Evaluator System"
        direction TB
        
        Evaluator["Evaluator"]
        
        Evaluator -->|"evaluate_and_save()"| EvalAgent["Evaluate agent performance"]
        EvalAgent --> GetRewards["get_cumulative_rewards_and_step()"]
        EvalAgent --> RecordMetrics["Record metrics"]
        
        RecordMetrics --> SaveModel["Save model if improved"]
        RecordMetrics --> UpdateTensorboard["Update tensorboard (optional)"]
        
        Evaluator -->|"save_training_curve_jpg()"| PlotCurve["Generate learning curve"]
    end
```

Sources: [elegantrl/train/evaluator.py:12-156]()

## Training Process Flow

The complete training process combines all these components into a coordinated workflow:

### Single Process Flow

```mermaid
sequenceDiagram
    participant Config as Config
    participant Env as Environment
    participant Agent as Agent
    participant Buffer as ReplayBuffer
    participant Evaluator as Evaluator
    
    Config->>Env: build_env()
    Config->>Agent: agent_class()
    Config->>Buffer: Initialize (if off-policy)
    Config->>Evaluator: Initialize
    
    loop Training Loop
        Agent->>Env: explore_env(horizon_len)
        Env->>Agent: Return states, actions, rewards, etc.
        
        alt Off-Policy Algorithm
            Agent->>Buffer: buffer.update(buffer_items)
        else On-Policy Algorithm
            Agent->>Buffer: buffer[:] = buffer_items
        end
        
        Agent->>Agent: update_net(buffer)
        Agent->>Evaluator: evaluate_and_save(actor, steps, exp_r, logging_tuple)
        Evaluator->>Evaluator: Check termination conditions
    end
    
    Evaluator->>Evaluator: save_training_curve_jpg()
    Agent->>Agent: save_or_load_agent(cwd, if_save=True)
    Buffer->>Buffer: save_or_load_history(cwd, if_save=True) (if off-policy)
```

Sources: [elegantrl/train/run.py:39-139]()

### Multi-Process Flow

```mermaid
sequenceDiagram
    participant Worker as Worker Processes
    participant Learner as Learner Process
    participant Evaluator as Evaluator Process
    
    par Workers
        loop Worker Loop
            Learner->>Worker: Send actor
            Worker->>Worker: explore_env(horizon_len)
            Worker->>Learner: Send buffer_items, last_state
        end
    end
    
    par Learner
        loop Learner Loop
            Worker->>Learner: Receive buffer_items, last_state
            Learner->>Learner: Update buffer
            Learner->>Learner: update_net(buffer)
            Learner->>Evaluator: Send actor, steps, exp_r, logging_tuple
            Evaluator->>Learner: Send if_train signal
        end
    end
    
    par Evaluator
        loop Evaluator Loop
            Learner->>Evaluator: Receive actor, steps, exp_r, logging_tuple
            Evaluator->>Evaluator: evaluate_and_save(actor, steps, exp_r, logging_tuple)
            Evaluator->>Evaluator: Check termination conditions
            Evaluator->>Learner: Send if_train signal
        end
    end
```

Sources: [elegantrl/train/run.py:141-173](), [elegantrl/train/run.py:205-357](), [elegantrl/train/run.py:360-417](), [elegantrl/train/run.py:420-474]()

## Training Configuration

The training system is highly configurable through the `Config` class, which manages parameters for:

| Category | Parameters | Description |
|----------|------------|-------------|
| **Environment** | `env_class`, `env_args`, `num_envs` | Environment configuration and vectorization |
| **Agent** | `agent_class`, `net_dims`, `learning_rate` | Agent algorithm and network architecture |
| **Training** | `batch_size`, `horizon_len`, `buffer_size`, `repeat_times` | Core training parameters |
| **Reward** | `gamma`, `reward_scale` | Reward discount and scaling |
| **Device** | `gpu_id`, `num_workers`, `learner_gpu_ids` | Hardware utilization settings |
| **Evaluation** | `eval_times`, `eval_per_step`, `break_step` | Evaluation frequency and stopping criteria |

Sources: [elegantrl/train/config.py:10-115]()

## Conclusion

The ElegantRL training system provides a flexible and scalable framework for reinforcement learning research and applications. Its modular design supports a wide range of algorithms, from value-based methods like DQN to policy gradient approaches like PPO and actor-critic methods like SAC. The system's parallelization capabilities enable efficient utilization of computational resources, while its evaluation and visualization tools facilitate monitoring and analysis of training progress.

For practical usage examples, see the various algorithm implementations in [Single-Agent Algorithms](#3.1) and [Multi-Agent Algorithms](#3.2), as well as the configuration options in [Configuration System](#4.1).

---

