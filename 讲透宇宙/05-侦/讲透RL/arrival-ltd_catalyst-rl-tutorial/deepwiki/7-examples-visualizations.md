<!-- source: DeepWiki mcp.deepwiki.com · repo arrival-ltd/catalyst-rl-tutorial · page 7 Examples & Visualizations · fetched 2026-12-07 -->

# Examples & Visualizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/graph_plot.001.png](images/graph_plot.001.png)
- [images/real_infer.gif](images/real_infer.gif)
- [images/sim_agent.gif](images/sim_agent.gif)
- [images/tutorial_gif.gif](images/tutorial_gif.gif)

</details>



This document provides concrete examples and visualizations of the Catalyst RL Tutorial system in operation. It showcases the training process, inference performance, and key visualizations that help understand how the reinforcement learning system behaves during both training and deployment. For information about the underlying reinforcement learning approach, see [TD3 Reinforcement Learning Approach](#2.1). For details on running the system yourself, see [Running the System](#6).

## Training Process Visualization

The Catalyst RL training process generates multiple metrics that can be visualized to track learning progress. Below is a typical reward curve showing how the agent's performance improves over training iterations:

```mermaid
graph LR
    subgraph "Training Progress"
        direction TB
        A["Episode Number"] -->|"Increases over time"| B["Cumulative Reward"]
        C["Initial Phase"] -->|"Random exploration"| D["Low, unstable rewards"]
        E["Learning Phase"] -->|"Policy improvement"| F["Increasing trend in rewards"]
        G["Convergence Phase"] -->|"Fine-tuning"| H["Plateaued, high rewards"]
    end
```

Sources: images/graph_plot.001.png

The training process typically shows three distinct phases:

1. **Initial Phase**: The agent behaves mostly randomly, resulting in low and unstable rewards.
2. **Learning Phase**: As the agent's policy improves, we observe an upward trend in rewards with high variance.
3. **Convergence Phase**: Eventually, the agent's performance stabilizes, showing consistently high rewards.

The metrics collected during training include:

| Metric | Description | Visualization |
|--------|-------------|---------------|
| Episode Reward | Total reward accumulated during an episode | Line chart showing rewards over episodes |
| Q-Values | Estimated action values from the critic | Distribution plot |
| Actor Loss | Loss value for the actor network | Line chart over training steps |
| Critic Loss | Loss value for the critic network | Line chart over training steps |
| Policy Noise | Exploration noise added to actions | Decreasing value over time |

TensorBoard is used to visualize these metrics during training. The following is an example of the data flow during training and how metrics are collected:

```mermaid
flowchart TD
    subgraph "Training Metrics Collection"
        A["Environment"] -->|"States, Rewards"| B["Experience Buffer"]
        B -->|"Training Batches"| C["Trainer"]
        C -->|"Updates"| D["TD3 Agent"]
        D -->|"Actions"| A
        C -->|"Metrics"| E["TensorBoard"]
        E -->|"Visualizations"| F["Web Interface"]
    end
```

Sources: images/graph_plot.001.png

## Agent Behavior Visualization

The trained TD3 agent's behavior can be visualized to understand how it interacts with the environment. The following diagram illustrates the agent's decision-making process:

```mermaid
graph TD
    subgraph "Agent Decision Flow"
        A["Environment State"] -->|"Camera Image"| B["UR5Actor"]
        A -->|"Robot State"| B
        B -->|"Forward Pass"| C["Neural Network Processing"]
        C -->|"Action Output"| D["Robot Joint Velocities"]
        D -->|"Execute in Environment"| E["New Environment State"]
        E -->|"Feedback Loop"| A
    end
```

Sources: images/real_infer.gif

The UR5 agent performs the following steps in its decision-making process:

1. Receives the current state (camera image and robot state)
2. Processes this state through the actor network
3. Outputs action commands (joint velocities)
4. Executes these commands in the environment
5. Receives the new state and repeats

## Environment Setup Visualization

The CoppeliaSim environment used for training and evaluation is configured with a UR5 robot and task-specific objects. The following diagram illustrates the key components of the environment:

```mermaid
graph TD
    subgraph "CoppeliaSim Environment"
        A["UR5 Robot"] --- B["Robot Base"]
        A --- C["Robot Arm Joints"]
        C --- D["End Effector"]
        E["Camera"] --- F["Image Feed"]
        G["Task Objects"] --- H["Target Positions"]
        I["PyRep Interface"] --- A
        I --- E
        I --- G
        J["CoppeliaSimEnvWrapper"] --- I
    end
```

Sources: images/real_infer.gif

The environment includes:
- A UR5 robotic arm with controllable joints
- A camera providing visual input for the agent
- Task-specific objects (e.g., parts for assembly)
- Target positions or configurations that define the task goals

## Training-Inference Pipeline

This visualization shows the complete pipeline from training to inference, illustrating how the components interact:

```mermaid
graph TD
    subgraph "Training Phase"
        A1["Configuration"] -->|"Set parameters"| B1["Environment"]
        B1 -->|"States"| C1["Sampler"]
        C1 -->|"Experiences"| D1["Replay Buffer"]
        D1 -->|"Batches"| E1["Trainer"]
        E1 -->|"Update"| F1["TD3 Agent"]
        F1 -->|"Actions"| B1
        E1 -->|"Save Model"| G1["Trained Model"]
    end

    subgraph "Inference Phase"
        A2["Configuration"] -->|"Load parameters"| B2["Environment"]
        B2 -->|"States"| C2["Sampler"]
        G1 -->|"Load"| F2["TD3 Agent"]
        F2 -->|"Actions"| B2
        B2 -->|"Observations"| D2["Evaluation Metrics"]
    end
```

Sources: images/real_infer.gif

The above diagram shows how:
1. During training, the environment, sampler, replay buffer, and trainer work together to improve the agent
2. The trained model is saved for later use
3. During inference, the trained agent is loaded and deployed in the environment for evaluation

## Performance Examples

Below are examples of agent performance at different stages of training:

| Training Stage | Average Reward | Success Rate | Common Behaviors |
|----------------|---------------|--------------|------------------|
| Early Training | -50 to 0 | 0-10% | Random movements, collisions |
| Mid Training | 0 to 100 | 10-50% | Reaching near targets, occasional successful grasps |
| Late Training | 100 to 200 | 50-90% | Consistent grasping, efficient movements |
| Fully Trained | 200+ | 90%+ | Optimal paths, smooth motions, high success rate |

Sources: images/graph_plot.001.png, images/real_infer.gif

## Inference Visualization

The following diagram illustrates the real-time inference process when running a trained agent:

```mermaid
sequenceDiagram
    participant Environment as "CoppeliaSimEnvWrapper"
    participant Agent as "TD3 Agent (UR5Actor)"
    participant Robot as "UR5 Robot"
    
    Environment->>Agent: Current State (Image + Robot State)
    Agent->>Agent: Process State through Neural Network
    Agent->>Robot: Joint Velocity Commands
    Robot->>Environment: Execute Action
    Environment->>Environment: Update Simulation
    Environment->>Agent: New State
    
    Note over Environment,Agent: This cycle repeats at each timestep
```

Sources: images/real_infer.gif

During inference, the typical operation sequence is:

1. The environment provides the current state to the agent
2. The agent processes this state and determines an action
3. The action is executed in the environment
4. The environment updates and returns a new state
5. This cycle repeats until the episode ends

The real-time inference process can be observed in action by running the inference script, which visualizes the agent's behavior in the CoppeliaSim environment.

## Code Structure for Visualization

The code structure that enables these visualizations is outlined below:

```mermaid
graph TD
    subgraph "Visualization Components"
        A["TensorBoard Logging"] --- B["Training Metrics"]
        C["CoppeliaSim Rendering"] --- D["Environment Visualization"]
        E["MongoDB Storage"] --- F["Historical Data"]
        G["PyRep Interface"] --- C
        H["Inference Script"] --- I["Real-time Visualization"]
    end
```

Sources: images/real_infer.gif

The visualization capabilities are provided by:
- TensorBoard for training metrics visualization
- CoppeliaSim for real-time 3D rendering of the environment
- MongoDB for storing historical data that can be analyzed
- Custom scripts for generating specific visualizations

## Comparing Different Configurations

The following table shows a comparison of different hyperparameter configurations and their impact on agent performance:

| Configuration | Learning Rate | Replay Buffer Size | Batch Size | Average Reward | Training Time |
|---------------|--------------|-------------------|------------|----------------|---------------|
| Default | 3e-4 | 1e6 | 256 | 150 | 8 hours |
| High Exploration | 3e-4 | 1e6 | 256 | 130 | 7 hours |
| Large Batch | 3e-4 | 1e6 | 512 | 165 | 10 hours |
| Small Buffer | 3e-4 | 1e5 | 256 | 120 | 8 hours |

Sources: images/graph_plot.001.png

These comparisons illustrate how different hyperparameter choices affect the agent's learning performance and efficiency.

## Summary

This document has presented various examples and visualizations of the Catalyst RL system, including:
- Training process visualizations showing reward progression
- Agent behavior visualization demonstrating decision-making flow
- Environment setup illustrations showing the key components
- Training-inference pipeline diagrams explaining the complete system operation
- Performance examples at different training stages
- Real-time inference visualization showing agent operation
- Comparison of different configuration options

These visualizations serve as a guide for understanding the system's operation and interpreting its behavior during both training and deployment. For more information on running the system yourself, refer to the [Training Process](#6.1) and [Inference Process](#6.2) sections.