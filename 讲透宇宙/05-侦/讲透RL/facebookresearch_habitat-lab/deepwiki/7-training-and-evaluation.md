<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/habitat-lab · page 7 Training and Evaluation · fetched 2026-11-13 -->

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [habitat-baselines/README.md](habitat-baselines/README.md)
- [habitat-baselines/habitat_baselines/config/social_rearrange/plan_pop.yaml](habitat-baselines/habitat_baselines/config/social_rearrange/plan_pop.yaml)
- [habitat-baselines/habitat_baselines/config/social_rearrange/pop_play.yaml](habitat-baselines/habitat_baselines/config/social_rearrange/pop_play.yaml)
- [habitat-lab/habitat/config/habitat/dataset/rearrangement/hssd.yaml](habitat-lab/habitat/config/habitat/dataset/rearrangement/hssd.yaml)
- [res/img/habitat3_social_nav_training_fps.png](res/img/habitat3_social_nav_training_fps.png)
- [res/img/habitat3_social_nav_training_reward.png](res/img/habitat3_social_nav_training_reward.png)
- [res/img/habitat3_social_nav_training_reward_time.png](res/img/habitat3_social_nav_training_reward_time.png)

</details>



This document describes the training and evaluation components of Habitat-Lab, which provide a framework for training embodied AI agents using reinforcement learning and benchmarking their performance. For information about the task definitions themselves, see [Tasks](#4), and for details about environment representation, see [Core Environment System](#2).

## Overview of the Training and Evaluation System

Habitat-Lab offers a complete training pipeline for reinforcement learning with support for various algorithms, observation transformations, and distributed training. The system handles everything from environment configuration to metrics collection, with modular components that can be customized or extended.

```mermaid
graph TD
    subgraph "Training and Evaluation System"
        Config["Configuration"]
        Env["Environment <br> habitat.Env / VectorEnv"]
        ObsTrans["Observation Transformers"]
        Trainers["Trainers <br> (DDPPO, VER)"]
        Policies["Policies <br> (ResNet, etc.)"]
        Benchmark["Benchmarking"]

        Config --> Env
        Config --> Trainers
        Config --> Policies
        Config --> ObsTrans
        Env --> Trainers
        ObsTrans --> Trainers
        Policies --> Trainers
        Trainers --> Benchmark
    end
```

Sources:
- [test/test_baseline_trainers.py:67-113]()
- [habitat-baselines/habitat_baselines/common/obs_transformers.py:8-21]()
- [habitat-lab/habitat/core/environments.py:1-12]()

## Training Pipeline

The training pipeline consists of several components that work together to train policies for embodied AI tasks. For detailed information on the training pipeline, including PPO/DDPPO/VER trainers, rollout storage, agent access managers, and policies, see [Training Pipeline](#7.1).

```mermaid
graph TD
    subgraph "Training Pipeline Flow"
        Config["Configuration<br>get_config()"]
        Dataset["Dataset Creation<br>make_dataset()"]
        EnvSetup["Vector Environment<br>VectorEnv"]
        Trainer["RL Trainer<br>BaseRLTrainer"]
        ObsTrans["Observation Transformers"]
        Policy["Policy<br>PointNavResNetPolicy"]
        TrainLoop["Training Loop<br>train()"]
        Eval["Evaluation<br>eval()"]
        Checkpoint["Checkpointing"]
    end

    Config --> Dataset
    Config --> EnvSetup
    Dataset --> EnvSetup
    Config --> Trainer
    EnvSetup --> Trainer
    ObsTrans --> Trainer
    Policy --> Trainer
    Trainer --> TrainLoop
    TrainLoop --> Eval
    TrainLoop --> Checkpoint
    Eval --> TrainLoop
```

Sources:
- [test/test_baseline_training.py:119-143]()
- [test/test_baseline_trainers.py:94-103]()
- [habitat-lab/habitat/config/default.py:115-140]()

### Configuration

The training process begins with configuration using the `get_config()` function, which loads YAML configuration files and applies overrides. This configures everything from environment settings to training hyperparameters. For more details on the configuration layout for RL experiments, see [Baselines Configurations](#7.5).

```python
# Example of configuration loading
config = get_config(
    "config/path.yaml",
    ["habitat_baselines.num_updates=100", "habitat_baselines.total_num_steps=-1.0"]
)
```

Sources:
- [habitat-lab/habitat/config/default.py:115-140]()
- [test/test_baseline_training.py:140-143]()

### Reinforcement Learning Trainers

Habitat-Lab provides several trainer implementations:

1.  **PPO (Proximal Policy Optimization)**: A standard reinforcement learning algorithm [habitat-baselines/README.md:15-20]().
2.  **DDPPO (Decentralized Distributed PPO)**: A distributed implementation of PPO for multi-GPU training [habitat-baselines/README.md:15-20]().
3.  **VER (Variable Experience Rollout)**: Supports overlapping rollout collection and learning for improved throughput [habitat-baselines/README.md:32-39]().

The trainer is responsible for:
- Setting up environments
- Creating policies
- Executing the training loop
- Collecting rollouts
- Updating policy parameters
- Evaluating performance
- Saving checkpoints

For more in-depth information, see [Training Pipeline](#7.1).

Sources:
- [test/test_baseline_trainers.py:120-152]()
- [test/test_baseline_training.py:336-343]()
- [habitat-baselines/habitat_baselines/rl/ver/environment_worker.py:244-378]()
- [habitat-baselines/README.md:15-20]()
- [habitat-baselines/README.md:32-39]()

### Observation Transformers

Observation transformers preprocess environment observations before they're fed to the policy. They run as `nn.modules` and can be used for preprocessing steps. For a detailed explanation of the observation transformation system, including resizing, cropping, and various projections, see [Observation Transformers](#7.3).

```mermaid
graph LR
    subgraph "Observation Processing Pipeline"
        RawObs["Raw Observations"]

        subgraph "Observation Transformers"
            Resize["ResizeShortestEdge"]
            Crop["CenterCropper"]
            Projection["Projection Converter<br>Cube2Eq, Cube2Fish"]
        end

        TransformedObs["Transformed Observations"]
        Policy["Policy Network"]
    end

    RawObs --> Resize
    Resize --> Crop
    Crop --> Projection
    Projection --> TransformedObs
    TransformedObs --> Policy
```

Common transformers include:
- **ResizeShortestEdge**: Resizes images while maintaining aspect ratio [habitat-baselines/habitat_baselines/common/obs_transformers.py:47-67]().
- **CenterCropper**: Center crops inputs to a specified size [habitat-baselines/habitat_baselines/common/obs_transformers.py:70-153]().
- **Projection transformers**: Convert between different camera projections (equirectangular, fisheye, cubemap) [habitat-baselines/habitat_baselines/common/obs_transformers.py:156-231]().

Sources:
- [habitat-baselines/habitat_baselines/common/obs_transformers.py:47-67]()
- [habitat-baselines/habitat_baselines/common/obs_transformers.py:70-153]()
- [habitat-baselines/habitat_baselines/common/obs_transformers.py:156-231]()
- [test/test_baseline_trainers.py:168-294]()

### Policies

Policies map observations to actions. The default policy architecture in Habitat-Lab is `PointNavResNetPolicy`, which uses ResNet encoders for visual observations. For more information on hierarchical and multi-agent policies, including HRL skills and population play, see [Hierarchical and Multi-Agent Policies](#7.2).

```mermaid
graph TD
    subgraph "PointNavResNetPolicy Architecture"
        Obs["Observation Dict"]
        VisEnc["Visual Encoder<br>ResNetEncoder"]
        SensorProc["Sensor Processing"]
        StateEnc["State Encoder<br>RNN"]
        ActionDist["Action Distribution"]
        Value["Value Head"]
    end

    Obs --> VisEnc
    Obs --> SensorProc
    VisEnc --> StateEnc
    SensorProc --> StateEnc
    StateEnc --> ActionDist
    StateEnc --> Value
```

Sources:
- [habitat-baselines/habitat_baselines/rl/ddppo/policy/resnet_policy.py:50-113]()
- [habitat-baselines/habitat_baselines/rl/ddppo/policy/resnet_policy.py:165-245]()
- [habitat-baselines/habitat_baselines/rl/ddppo/policy/resnet_policy.py:394-429]()

### Vector Environments

For efficient training, Habitat-Lab uses vector environments to run multiple environment instances in parallel:

-   **VectorEnv**: Base class for parallel environments [test/test_baseline_trainers.py:17]().
-   **ThreadedVectorEnv**: Multi-threaded implementation for improved performance.
-   **Environment Workers**: In VER, separate processes handle environment simulation [habitat-baselines/habitat_baselines/rl/ver/environment_worker.py:94-243]().

Sources:
- [test/test_baseline_trainers.py:17]()
- [habitat-baselines/habitat_baselines/rl/ver/environment_worker.py:94-243]()

## Evaluation System

The evaluation system benchmarks trained policies on specified tasks and environments. For detailed information on benchmarking and challenge APIs, see [Performance Benchmarking](#7.4).

```mermaid
graph TD
    subgraph "Evaluation Process"
        Config["Evaluation Config"]
        Checkpoint["Load Checkpoint"]
        Agent["Agent/Policy"]
        Env["Test Environments"]
        Metrics["Collect Metrics"]
        Results["Process Results"]
        Visualize["Generate Visualizations"]
    end

    Config --> Checkpoint
    Checkpoint --> Agent
    Config --> Env
    Agent --> Env
    Env --> Metrics
    Metrics --> Results
    Results --> Visualize
```

Sources:
- [test/test_baseline_trainers.py:300-335]()
- [test/test_visual_utils.py:12-59]()

### Performance Metrics

The evaluation system extracts scalar metrics from environment info dictionaries:

```python
# Extract scalar metrics from info dictionaries
results = extract_scalars_from_infos(episode_infos)
```

Common metrics include:
- Success rate
- Episode length
- Cumulative reward
- SPL (Success weighted by Path Length)
- Other task-specific metrics

Sources:
- [habitat-baselines/habitat_baselines/utils/info_dict.py:11-70]()
- [test/test_baseline_training.py:485-503]()

### ShortestPathFollower

For navigation tasks, the `ShortestPathFollower` utility provides optimal actions towards goals, which can be used as an oracle or for comparison:

```python
follower = ShortestPathFollower(sim, goal_radius, stop_on_error=True)
action = follower.get_next_action(goal_position)
```

Sources:
- [habitat-lab/habitat/tasks/nav/shortest_path_follower.py:25-95]()

### Visual Evaluation

Habitat-Lab provides tools for visualizing observations and maps:

```python
image = observations_to_image(observations, info)
```

This converts sensor observations and environment info into visualization images.

Sources:
- [test/test_visual_utils.py:12-59]()

## Training Environment Wrappers

Habitat-Lab provides environment wrappers for reinforcement learning:

-   **RLTaskEnv**: Base environment for RL tasks with reward and success measures [habitat-lab/habitat/core/environments.py:42-128]().
-   **GymRegistryEnv**: Allows using standard Gym environments with Habitat-Lab.
-   **GymHabitatEnv**: Wraps RLTaskEnv with Gym API compatibility.

Sources:
- [habitat-lab/habitat/core/environments.py:42-128]()

## Practical Training Example

Below is a simplified training workflow:

1.  Load configuration
2.  Initialize trainer
3.  Run training
4.  Evaluate performance

```python
# 1. Create configuration
config = get_config("path/to/config.yaml", ["habitat_baselines.num_updates=10000"])

# 2. Initialize trainer
trainer = baseline_registry.get_trainer(config.habitat_baselines.trainer_name)(config)

# 3. Run training
trainer.train()

# 4. Evaluate
metrics = trainer.eval()
```

Sources:
- [test/test_baseline_training.py:336-347]()
- [test/test_baseline_training.py:483-503]()

## Training Requirements

The training system requires:

-   PyTorch (>=1.3.1) [habitat-baselines/README.md:22-23]()
-   TensorBoard (>=2.8.0)
-   MoviePy (>=1.0.1)
-   TorchVision

Sources:
- [habitat-baselines/habitat_baselines/rl/requirements.txt:1-4]()
- [habitat-baselines/README.md:22-23]()

## Data Generation

For training navigation tasks, Habitat provides utilities to generate datasets:

```python
# Generate PointNav episodes
episodes = list(generate_pointnav_episode(sim, NUM_EPISODES_PER_SCENE))
```

Sources:
- [habitat-baselines/habitat_baselines/rl/ddppo/data_generation/create_gibson_large_dataset.py:23-104]()

## Social Navigation Training Example

Habitat-Lab supports training for multi-agent tasks like social navigation. This involves configuring observations for multiple agents and defining their policies.

```mermaid
graph TD
    subgraph "Social Navigation Training"
        Dataset["HSSD-Hab Dataset"]
        Config["hssd_spot_human_social_nav.yaml"]
        Agent0Obs["Agent 0 Observations<br>(Spot's arm depth, humanoid detector, stereo depth)"]
        Agent1Obs["Agent 1 Observations<br>(Humanoid's head depth, etc.)"]
        Agent0Policy["Agent 0 Policy<br>(e.g., hl_neural_multi_agent)"]
        Agent1Policy["Agent 1 Policy<br>(e.g., hl_planner or hl_neural_multi_agent)"]
        MultiAgentAccessMgr["MultiAgentAccessMgr"]
        DDPPOTrainer["DDPPO Trainer"]
        TrainingLoop["Training Loop"]
        Evaluation["Evaluation"]

        Dataset --> Config
        Config --> Agent0Obs
        Config --> Agent1Obs
        Config --> Agent0Policy
        Config --> Agent1Policy
        Agent0Obs --> MultiAgentAccessMgr
        Agent1Obs --> MultiAgentAccessMgr
        Agent0Policy --> MultiAgentAccessMgr
        Agent1Policy --> MultiAgentAccessMgr
        MultiAgentAccessMgr --> DDPPOTrainer
        DDPPOTrainer --> TrainingLoop
        TrainingLoop --> Evaluation
    end
```

The social navigation task involves a robot (e.g., Spot) finding and following a human. The policy takes observations such as Spot's arm depth image, humanoid detector sensor output, and Spot's depth stereo cameras, and outputs linear and angular velocities [habitat-baselines/README.md:81-86]().

Observations for each agent are defined under `habitat.gym.obs_keys` with prefixes like `agent_0_` and `agent_1_` [habitat-baselines/README.md:87-88](). For example, `agent_0_articulated_agent_arm_depth` refers to the robot's arm depth camera [habitat-baselines/README.md:88-89](). Custom sensors can be defined by creating a new sensor config class, registering the sensor, and then including it in the task configuration [habitat-baselines/README.md:90-93]().

For multi-agent scenarios, the `MultiAgentAccessMgr` is used to manage policies for different agents [habitat-baselines/habitat_baselines/config/social_rearrange/plan_pop.yaml:74-80](). Policies can be hierarchical, combining high-level policies with defined skills [habitat-baselines/habitat_baselines/config/social_rearrange/plan_pop.yaml:82-126]().

Sources:
- [habitat-baselines/README.md:78-93]()
- [habitat-baselines/habitat_baselines/config/social_rearrange/plan_pop.yaml:21-48]()
- [habitat-baselines/habitat_baselines/config/social_rearrange/plan_pop.yaml:74-80]()
- [habitat-baselines/habitat_baselines/config/social_rearrange/plan_pop.yaml:82-126]()
- [habitat-baselines/habitat_baselines/config/social_rearrange/pop_play.yaml:47-52]()
- [habitat-lab/habitat/config/benchmark/multi_agent/hssd_spot_human_social_nav.yaml]()
- [habitat-lab/habitat/config/habitat/dataset/rearrangement/hssd.yaml:10]()

## Conclusion

The training and evaluation system in Habitat-Lab provides a comprehensive framework for developing embodied AI agents. Its modular design allows for customization and extension, while the built-in components handle common reinforcement learning workflows efficiently.

---

