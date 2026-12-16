<!-- source: DeepWiki mcp.deepwiki.com · repo Luca96/carla-driving-rl-agent · page 3 Training System · fetched 2026-12-07 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/learning.py](core/learning.py)
- [main.py](main.py)

</details>



This document covers the curriculum learning-based training pipeline for the CARLA driving reinforcement learning agent. The training system implements a progressive five-stage curriculum that gradually increases environment complexity while adapting hyperparameters. For details about the neural network architecture used during training, see [Neural Network Architecture](#2.1). For information about the PPO implementation that drives the learning process, see [PPO Agent Implementation](#2.3).

## Training Pipeline Overview

The training system is orchestrated through a curriculum learning approach where the agent progresses through five distinct stages of increasing complexity. Each stage builds upon the previous one by loading pre-trained weights and introducing new environmental challenges.

### Training Pipeline Architecture

```mermaid
flowchart TD
    main_py["main.py"] --> stage1_call["stage_s1()"]
    main_py --> stage2_call["stage_s2()"]
    main_py --> stage3_call["stage_s3()"]
    main_py --> stage4_call["stage_s4()"]
    main_py --> stage5_call["stage_s5()"]
    
    stage1_call --> Stage1["Stage(agent_dict, env_dict)"]
    stage2_call --> Stage2["Stage(agent_dict, env_dict)"]
    stage3_call --> Stage3["Stage(agent_dict, env_dict)"]
    stage4_call --> Stage4["Stage(agent_dict, env_dict)"]
    stage5_call --> Stage5["Stage(agent_dict, env_dict)"]
    
    Stage1 --> run2_1["stage1.run2(epochs=100)"]
    Stage2 --> run2_2["stage2.run2(epochs=100)"]
    Stage3 --> run2_3["stage3.run2(epochs=100)"]
    Stage4 --> run2_4["stage4.run2(epochs=100)"]
    Stage5 --> run2_5["stage5.run2(epochs=100)"]
    
    run2_1 --> rl1["reinforcement_learning()"]
    run2_2 --> rl2["reinforcement_learning()"]
    run2_3 --> rl3["reinforcement_learning()"]
    run2_4 --> rl4["reinforcement_learning()"]
    run2_5 --> rl5["reinforcement_learning()"]
    
    rl1 --> agent_learn1["agent.learn()"]
    rl2 --> agent_learn2["agent.learn()"]
    rl3 --> agent_learn3["agent.learn()"]
    rl4 --> agent_learn4["agent.learn()"]
    rl5 --> agent_learn5["agent.learn()"]
    
    agent_learn1 --> save1["save weights to stage-s1/"]
    agent_learn2 --> save2["save weights to stage-s2/"]
    agent_learn3 --> save3["save weights to stage-s3/"]
    agent_learn4 --> save4["save weights to stage-s4/"]
    agent_learn5 --> save5["save weights to stage-s5/"]
    
    save1 --> load2["load=True in stage_s2()"]
    save2 --> load3["load=True in stage_s3()"]
    save3 --> load4["load=True in stage_s4()"]
    save4 --> load5["load=True in stage_s5()"]
```

Sources: [main.py:47-91](), [core/learning.py:144-161](), [core/learning.py:183-184]()

## Curriculum Learning Stages

The curriculum learning system implements five progressive stages, each with specific environmental configurations and hyperparameter schedules. The complexity increases both in terms of traffic density and learning difficulty.

### Stage Progression and Complexity

```mermaid
graph LR
    subgraph "Stage S1"
        S1_env["Fixed origins (n=10)<br/>No dynamic objects<br/>Town03 only"]
        S1_params["policy_lr: 3e-4<br/>clip_ratio: 0.2<br/>load: False"]
    end
    
    subgraph "Stage S2"
        S2_env["Random origins (n=50)<br/>50 pedestrians<br/>Town03 only"]
        S2_params["policy_lr: 3e-5<br/>clip_ratio: 0.15<br/>load: True"]
    end
    
    subgraph "Stage S3"
        S3_env["Random origins<br/>50 vehicles + 50 pedestrians<br/>Light weather variation"]
        S3_params["policy_lr: 3e-5<br/>clip_ratio: 0.125<br/>load: True"]
    end
    
    subgraph "Stage S4"
        S4_env["Multiple towns<br/>50 vehicles + 50 pedestrians<br/>Data augmentation"]
        S4_params["policy_lr: 1e-5<br/>clip_ratio: 0.1<br/>aug_intensity: 1.0"]
    end
    
    subgraph "Stage S5"
        S5_env["Dense traffic<br/>100 vehicles + 200 pedestrians<br/>Full weather variation"]
        S5_params["policy_lr: 1e-5<br/>clip_ratio: 0.1<br/>aug_intensity: 0.8"]
    end
    
    S1_env --> S2_env
    S2_env --> S3_env
    S3_env --> S4_env
    S4_env --> S5_env
    
    S1_params --> S2_params
    S2_params --> S3_params
    S3_params --> S4_params
    S4_params --> S5_params
```

Sources: [core/learning.py:311-339](), [core/learning.py:342-369](), [core/learning.py:372-409](), [core/learning.py:412-450](), [core/learning.py:453-498]()

### Hyperparameter Evolution

The training system adapts key hyperparameters across stages to maintain learning stability as environmental complexity increases.

| Stage | Policy LR | Value LR | Dynamics LR | Clip Ratio | Entropy Reg | Aug Intensity | Load Weights |
|-------|-----------|----------|-------------|-------------|-------------|---------------|--------------|
| S1    | 3e-4      | 3e-4     | 3e-4        | 0.2         | 1.0         | 0.0           | False        |
| S2    | 3e-5      | 3e-5     | 3e-4        | 0.15        | 2.0         | 0.0           | True         |
| S3    | 3e-5      | 3e-5     | 3e-4        | 0.125       | 1.0         | 0.0           | True         |
| S4    | 1e-5      | 1e-5     | 3e-5        | 0.1         | 1.0         | 1.0           | True         |
| S5    | 1e-5      | 1e-5     | 1e-5        | 0.1         | 1.0         | 0.8           | True         |

Sources: [main.py:49-51](), [main.py:58-61](), [main.py:67-70](), [main.py:76-79](), [main.py:85-88]()

## Stage Configuration System

Each curriculum stage is configured through dedicated factory functions that create `Stage` objects with specific agent and environment configurations.

### Stage Factory Functions

The `core.learning` module provides five stage factory functions:

- `stage_s1()` - Creates baseline stage with fixed origins and no dynamic objects
- `stage_s2()` - Adds pedestrians and randomizes origins  
- `stage_s3()` - Introduces vehicles and weather variation
- `stage_s4()` - Enables multiple towns and data augmentation
- `stage_s5()` - Implements dense traffic scenarios

Each function calls `define_agent()` and `define_env()` helper functions to construct configuration dictionaries that are passed to the `Stage` constructor.

```python
# Example structure from stage_s1()
agent_dict = define_agent(
    class_=CARLAgent, 
    batch_size=batch_size, 
    name=stage_name,
    policy_lr=policy_lr,
    value_lr=value_lr,
    # ... additional parameters
)

env_dict = define_env(
    town=None, 
    debug=True,
    image_shape=(90, 120, 3),
    path=dict(origin=sample_origins(amount=10, seed=seed)),
    # ... additional parameters
)
```

Sources: [core/learning.py:311-339](), [core/learning.py:53-55](), [core/learning.py:58-61]()

### Stage Class Implementation

The `Stage` class manages the lifecycle of individual curriculum stages through these key methods:

- `__init__()` - Stores agent and environment configuration dictionaries
- `init()` - Instantiates the `CARLAEnv` and `CARLAgent` objects
- `run2()` - Executes the training loop with epoch management and weight copying
- `reinforcement_learning()` - Calls `agent.learn()` with configured parameters
- `cleanup()` - Properly closes environment and agent resources

Sources: [core/learning.py:68-190]()

## Training Execution Flow

The training execution follows a structured pattern managed by the `Stage.run2()` method, which handles epoch iteration, learning execution, and model persistence.

### Training Loop Architecture

```mermaid
sequenceDiagram
    participant main as "main.py"
    participant stage as "Stage"
    participant agent as "CARLAgent"
    participant env as "CARLAEnv"
    
    main->>stage: "stage1.run2(epochs=100)"
    stage->>stage: "init()"
    stage->>env: "CARLAEnv(**env_args)"
    stage->>agent: "CARLAgent(env, **agent_args)"
    
    loop "epochs (100)"
        stage->>stage: "reinforcement_learning()"
        stage->>agent: "agent.learn(**learn_args)"
        agent->>env: "collect episodes & timesteps"
        agent->>agent: "PPO updates"
        stage->>stage: "copy_folder(weights)"
    end
    
    stage->>stage: "cleanup()"
    main->>main: "exit()"
```

Sources: [core/learning.py:144-161](), [main.py:54-55]()

### Weight Transfer Between Stages

The curriculum learning system enables progressive skill building through weight transfer between stages. Each stage (except S1) loads weights from the previous stage using the `load=True` parameter in `define_agent()`.

The weight loading mechanism:
1. Sets `load=True` in agent configuration 
2. Uses `load_full=True` to load complete model state
3. Specifies `stage_name` to identify weight directory location
4. Copies weights using `utils.copy_folder()` for backup

Sources: [core/learning.py:350-358](), [core/learning.py:157-158]()

## Evaluation System

The training system includes a comprehensive evaluation framework that tests the trained agent across multiple environmental conditions.

### Evaluation Configuration

The evaluation system tests performance across:
- **Towns**: 8 different CARLA towns (Town01-Town07, Town10)
- **Traffic Levels**: No traffic, regular traffic, dense traffic  
- **Weather Modes**: Training weather conditions vs. test weather conditions
- **Steps**: Configurable episode length (default 512 timesteps)

```python
# Evaluation loop structure from main.py
for mode in ['train', 'test']:
    for town in towns:
        for traffic in ['no', 'regular', 'dense']:
            learning.evaluate(mode, town=town, steps=num_steps, 
                            seeds=[42], traffic=traffic)
```

Sources: [main.py:94-102]()

### Evaluation Implementation

The `evaluate()` function creates temporary `stage_s5` instances configured for evaluation rather than training:

- Uses single episode with specified timestep length
- Disables data augmentation (`aug_intensity=0.0`)
- Configures appropriate weather conditions based on train/test mode
- Calls `stage.evaluate()` with trial and seed specifications

Sources: [core/learning.py:505-530]()

---

