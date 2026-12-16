<!-- source: DeepWiki mcp.deepwiki.com · repo nikhilbarhate99/PPO-PyTorch · page 4 Testing Guide · fetched 2026-12-07 -->

# Testing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PPO.py](PPO.py)
- [test.py](test.py)

</details>



This guide provides comprehensive instructions for evaluating trained PPO agents using the `test.py` script. It covers the testing workflow, configuration parameters, and interpretation of test results. For information about training agents, see [Training Guide](#3), and for visualizing agent behavior, see [Agent Behavior Visualization](#5.2).

## Testing Workflow

The testing process evaluates a pretrained PPO agent in a specified environment to assess its performance. This process involves loading a saved model, running it through test episodes, and calculating performance metrics.

```mermaid
flowchart TB
    A["Initialize Environment & Agent"] --> B["Load Pretrained Model"]
    B --> C["Run Test Episodes"]
    C --> D["Calculate Average Reward"]
    
    subgraph "Setup Phase"
        A
        B
    end
    
    subgraph "Execution Phase"
        C
    end
    
    subgraph "Evaluation Phase"
        D
    end
```

Sources: [test.py:15-78](), [test.py:82-107]()

## Key Components

The testing framework consists of several interconnected components that work together to evaluate agent performance.

```mermaid
classDiagram
    class TestingFramework {
        +initialize_environment()
        +load_agent()
        +run_episodes()
        +calculate_metrics()
    }
    
    class Environment {
        +observation_space
        +action_space
        +reset()
        +step(action)
        +render()
    }
    
    class PPOAgent {
        +policy_old
        +buffer
        +select_action(state)
        +load(checkpoint_path)
    }
    
    TestingFramework --> Environment : uses
    TestingFramework --> PPOAgent : evaluates
    Environment --> PPOAgent : provides state to
    PPOAgent --> Environment : acts on
```

Sources: [test.py:15-116](), [PPO.py:124-258]()

## Configuration Parameters

Testing requires proper configuration to ensure accurate evaluation of agent performance. The key parameters are organized into three categories:

### Environment Parameters

| Parameter | Description | Example |
|-----------|-------------|---------|
| `env_name` | Name of the Gym environment to test | "RoboschoolWalker2d-v1" |
| `has_continuous_action_space` | Boolean indicating if actions are continuous | `True` |
| `max_ep_len` | Maximum timesteps in one episode | 1000 |
| `action_std` | Standard deviation for action distribution (for continuous action spaces) | 0.1 |

Sources: [test.py:19-39]()

### Testing Parameters

| Parameter | Description | Example |
|-----------|-------------|---------|
| `render` | Boolean to render environment on screen | `True` |
| `frame_delay` | Delay between frames (in seconds) | 0 |
| `total_test_episodes` | Number of test episodes to run | 10 |

Sources: [test.py:41-44]()

### Agent Hyperparameters

| Parameter | Description | Example |
|-----------|-------------|---------|
| `K_epochs` | Update policy for K epochs | 80 |
| `eps_clip` | Clip parameter for PPO | 0.2 |
| `gamma` | Discount factor | 0.99 |
| `lr_actor` | Learning rate for actor | 0.0003 |
| `lr_critic` | Learning rate for critic | 0.001 |

Sources: [test.py:46-51]()

## Running Tests

To test a trained agent, you need to:

1. Configure the parameters in `test.py`
2. Specify the correct path to the pretrained model
3. Run the script

The test process loads a pretrained model from the `PPO_preTrained` directory and runs it for the specified number of episodes. The average reward across all test episodes is reported at the end.

```mermaid
sequenceDiagram
    participant User
    participant TestScript as "test.py"
    participant Env as "Gym Environment"
    participant Agent as "PPO Agent"
    
    User->>TestScript: Execute
    TestScript->>Env: Initialize (env_name)
    TestScript->>Agent: Initialize (state_dim, action_dim)
    TestScript->>Agent: Load model (checkpoint_path)
    
    loop For each episode
        TestScript->>Env: Reset
        loop Until done or max_ep_len
            TestScript->>Agent: select_action(state)
            Agent->>TestScript: Return action
            TestScript->>Env: step(action)
            Env->>TestScript: Return state, reward, done
            opt If render enabled
                TestScript->>Env: render()
            end
        end
        TestScript->>TestScript: Accumulate episode reward
    end
    
    TestScript->>User: Report average test reward
```

Sources: [test.py:83-115]()

### Loading Pretrained Models

The test script loads pretrained models from the `PPO_preTrained` directory. The model path is constructed using the environment name, random seed, and run number:

```
PPO_preTrained/{env_name}/PPO_{env_name}_{random_seed}_{run_num_pretrained}.pth
```

You need to set the `random_seed` and `run_num_pretrained` variables to load a specific checkpoint.

Sources: [test.py:70-78]()

## Example Test Execution

When you run the test script, it will print progress information and results:

```
loading network from : PPO_preTrained/RoboschoolWalker2d-v1/PPO_RoboschoolWalker2d-v1_0_0.pth
--------------------------------------------------------------------------------------------
Episode: 1 		 Reward: 983.45
Episode: 2 		 Reward: 876.21
Episode: 3 		 Reward: 912.73
...
Episode: 10 		 Reward: 902.18
============================================================================================
average test reward : 923.56
============================================================================================
```

This output shows the reward for each test episode and the average reward across all episodes, which is the key performance metric.

Sources: [test.py:80-115]()

## Understanding Test Results

The primary metric for evaluating agent performance is the average reward across all test episodes. Higher values indicate better performance, though the specific interpretation depends on the environment:

- For locomotion tasks (like RoboschoolWalker2d-v1), rewards typically measure distance traveled and energy efficiency
- For balancing tasks (like CartPole-v1), rewards measure how long the agent maintains balance
- For more complex tasks, rewards may incorporate multiple objectives

The appropriate performance benchmark depends on the specific environment and task difficulty.

## Testing Different Action Spaces

The PPO implementation supports both continuous and discrete action spaces. The testing procedure differs slightly between them:

### Continuous Action Spaces

For environments with continuous action spaces (like robotic locomotion tasks):
- Set `has_continuous_action_space = True`
- Set appropriate `action_std` value (should match training value)
- The agent outputs continuous action values

Sources: [test.py:36-39](), [PPO.py:176-187]()

### Discrete Action Spaces

For environments with discrete action spaces (like CartPole-v1):
- Set `has_continuous_action_space = False`
- Set `action_std = None`
- The agent outputs discrete action indices

Sources: [test.py:21-24](), [PPO.py:188-198]()

## Customizing Test Execution

You can customize the testing process by modifying various parameters in the `test.py` file:

- To disable rendering (for faster testing): Set `render = False`
- To test more episodes: Increase `total_test_episodes`
- To test different environments: Change `env_name` and related parameters
- To add delay between frames (for better visualization): Set `frame_delay` to a positive value

Sources: [test.py:41-44]()

---

