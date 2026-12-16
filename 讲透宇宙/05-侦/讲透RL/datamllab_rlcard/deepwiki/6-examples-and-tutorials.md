<!-- source: DeepWiki mcp.deepwiki.com · repo datamllab/rlcard · page 6 Examples and Tutorials · fetched 2026-11-13 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [examples/evaluate.py](examples/evaluate.py)
- [examples/pettingzoo/README.md](examples/pettingzoo/README.md)
- [examples/pettingzoo/run_dmc.py](examples/pettingzoo/run_dmc.py)
- [examples/pettingzoo/run_rl.py](examples/pettingzoo/run_rl.py)
- [examples/run_cfr.py](examples/run_cfr.py)
- [examples/run_random.py](examples/run_random.py)
- [examples/run_rl.py](examples/run_rl.py)
- [rlcard/agents/dmc_agent/pettingzoo_model.py](rlcard/agents/dmc_agent/pettingzoo_model.py)
- [rlcard/agents/dmc_agent/pettingzoo_utils.py](rlcard/agents/dmc_agent/pettingzoo_utils.py)
- [rlcard/agents/dmc_agent/trainer.py](rlcard/agents/dmc_agent/trainer.py)
- [rlcard/agents/pettingzoo_agents.py](rlcard/agents/pettingzoo_agents.py)
- [rlcard/utils/pettingzoo_utils.py](rlcard/utils/pettingzoo_utils.py)

</details>



This page provides an overview of example scripts and tutorials for using RLCard, focusing on how to train, evaluate, and deploy reinforcement learning agents for card games. For information about specific agent implementations, refer to [Reinforcement Learning Agents](#4), and for extending RLCard with new environments, see [Extending RLCard](#7).

## Overview of Example Scripts

RLCard provides several example scripts to help users get started with training and evaluating agents:

```mermaid
graph TD
    subgraph "Examples Structure"
        runRL["run_rl.py - Train DQN/NFSP"] --> eval["evaluate.py"]
        runCFR["run_cfr.py - Train CFR"] --> eval
        runRandom["run_random.py - Random Play"] --> traj["View Trajectories"]
        
        subgraph "PettingZoo Integration"
            pzRL["pettingzoo/run_rl.py"]
            pzDMC["pettingzoo/run_dmc.py"]
        end
    end
```

Sources: [examples/run_rl.py](), [examples/run_cfr.py](), [examples/run_random.py](), [examples/evaluate.py](), [examples/pettingzoo/run_rl.py](), [examples/pettingzoo/run_dmc.py]()

## Basic Training Examples

### DQN/NFSP Training

The `run_rl.py` script demonstrates how to train Deep Q-Network (DQN) and Neural Fictitious Self-Play (NFSP) agents on any RLCard environment:

```mermaid
sequenceDiagram
    participant Main as "run_rl.py"
    participant Env as "Environment"
    participant Agent as "DQN/NFSP Agent"
    participant Logger as "Logger"
    
    Main->>Env: "rlcard.make(args.env)"
    Main->>Agent: "Initialize agent (DQN/NFSP)"
    Main->>Env: "env.set_agents([agent, RandomAgent, ...])"
    
    loop "for episode in range(args.num_episodes)"
        alt "NFSP agent"
            Main->>Agent: "agents[0].sample_episode_policy()"
        end
        
        Main->>Env: "trajectories, payoffs = env.run(is_training=True)"
        Main->>Main: "trajectories = reorganize(trajectories, payoffs)"
        
        loop "for transition in trajectories[0]"
            Main->>Agent: "agent.feed(transition)"
        end
        
        alt "episode % args.evaluate_every == 0"
            Main->>Main: "tournament(env, args.num_eval_games)"
            Main->>Logger: "logger.log_performance(episode, result)"
        end
    end
    
    Main->>Logger: "plot_curve(csv_path, fig_path, args.algorithm)"
    Main->>Main: "torch.save(agent, save_path)"
```

Example command:
```
python examples/run_rl.py --env leduc-holdem --algorithm dqn --num_episodes 5000
```

The main workflow includes:
1. Creating an environment using `rlcard.make()`
2. Initializing agent (DQN or NFSP)
3. Training loop with periodic evaluation
4. Saving the trained model and plotting the learning curve

Key parameters:
- `--env`: Environment name (leduc-holdem, limit-holdem, doudizhu, etc.)
- `--algorithm`: Agent type (dqn or nfsp)
- `--num_episodes`: Number of training episodes
- `--num_eval_games`: Number of games for evaluation
- `--evaluate_every`: Evaluation frequency
- `--log_dir`: Directory to save logs and model

Sources: [examples/run_rl.py:19-107]()

### CFR Training Example

The `run_cfr.py` script demonstrates how to use Counterfactual Regret Minimization (CFR) to solve Leduc Hold'em:

```mermaid
graph TD
    A["Create leduc-holdem environment<br>with allow_step_back=True"] --> B["Initialize CFR Agent"]
    B --> C["Create evaluation environment"]
    C --> D["Set up evaluation (CFR vs Random)"]
    D --> E["Training Loop"]
    E --> F["agent.train()"]
    F --> G["Periodically evaluate<br>and save model"]
    G --> E
    G --> H["Plot learning curve"]
```

Example command:
```
python examples/run_cfr.py --num_episodes 5000
```

CFR is specifically designed for games with imperfect information. Note that in RLCard, CFR currently only supports Leduc Hold'em.

Sources: [examples/run_cfr.py:18-72]()

### Playing Randomly

The `run_random.py` script shows how to use random agents to play and observe game trajectories:

```
python examples/run_random.py --env leduc-holdem
```

This example is useful for understanding:
- The format of trajectories returned by the environment
- The structure of observations and legal actions
- The overall flow of a game

Sources: [examples/run_random.py:10-35]()

## Evaluating Trained Agents

The `evaluate.py` script allows you to evaluate trained agents against each other:

```mermaid
graph TD
    A["Load models from various sources"] --> B["Set up environment"]
    B --> C["Run tournament"]
    C --> D["Print results"]
    
    subgraph "Model Sources"
        E["Torch saved models (.pth)"]
        F["CFR saved models (directory)"]
        G["Random agents ('random')"]
        H["Model zoo models"]
    end
    
    E --> A
    F --> A
    G --> A
    H --> A
```

Example command:
```
python examples/evaluate.py --env leduc-holdem --models experiments/leduc_holdem_dqn_result/model.pth random
```

This script supports loading models from:
- Saved Torch models (.pth files)
- Saved CFR models (directories)
- Random agents (by specifying 'random')
- Pre-trained models from the RLCard model zoo

Sources: [examples/evaluate.py:17-101]()

## PettingZoo Integration

RLCard environments are also wrapped by [PettingZoo](https://www.pettingzoo.ml/) which implements the Agent Environment Cycle (AEC) games model for multi-agent reinforcement learning.

### Setting Up PettingZoo

```
pip install pettingzoo[classic]
```

If you already have RLCard installed, you may need to reinstall it after installing PettingZoo.

Sources: [examples/pettingzoo/README.md:10-18]()

### Training DQN/NFSP with PettingZoo

The `examples/pettingzoo/run_rl.py` script shows how to train DQN and NFSP agents using PettingZoo environments:

```mermaid
graph TD
    A["env = env_func.env()"] --> B["Initialize agent<br>(DQNAgentPettingZoo/NFSPAgentPettingZoo)"]
    B --> C["Set up random opponents"]
    C --> D["Training Loop"]
    D --> E["run_game_pettingzoo(env, agents)"]
    E --> F["reorganize_pettingzoo(trajectories)"]
    F --> G["agent.feed(transitions)"]
    G --> H["Periodically evaluate<br>with tournament_pettingzoo()"]
    H --> D
    H --> I["Save model and plot curve"]
```

The main differences from the standard RLCard example are:
1. Using PettingZoo environment constructors instead of `rlcard.make()`
2. Using PettingZoo-specific agent wrappers (e.g., `DQNAgentPettingZoo`)
3. Using PettingZoo-specific utility functions for running games and reorganizing data

Sources: [examples/pettingzoo/run_rl.py:34-162](), [rlcard/utils/pettingzoo_utils.py:5-72](), [rlcard/agents/pettingzoo_agents.py:7-42]()

### Training DMC Agents with PettingZoo

Deep Monte-Carlo (DMC) is another algorithm that can be used for card games:

```
python examples/pettingzoo/run_dmc.py --env leduc-holdem
```

This example uses the `DMCTrainer` class to train DMC agents in PettingZoo environments. DMC uses distributed training with multiple actors to generate experience and a central learner to update the model.

Sources: [examples/pettingzoo/run_dmc.py:31-125](), [rlcard/agents/dmc_agent/trainer.py:83-381](), [rlcard/agents/dmc_agent/pettingzoo_utils.py:9-107](), [rlcard/agents/dmc_agent/pettingzoo_model.py:7-56]()

## Core Training Workflow Comparison

Here's a comparison of the training workflow between standard RLCard and PettingZoo integration:

```mermaid
graph LR
    subgraph "Standard RLCard API"
        A1["rlcard.make()"] --> B1["env.set_agents()"]
        B1 --> C1["env.run()"]
        C1 --> D1["reorganize()"]
        D1 --> E1["agent.feed()"]
    end
    
    subgraph "PettingZoo API"
        A2["env_func.env()"] --> B2["run_game_pettingzoo()"]
        B2 --> C2["reorganize_pettingzoo()"]
        C2 --> D2["agent.feed()"]
    end
```

Sources: [examples/run_rl.py:19-107](), [examples/pettingzoo/run_rl.py:34-162](), [rlcard/utils/pettingzoo_utils.py:20-72]()

## Common Patterns Across Examples

All examples follow a similar pattern:

1. **Environment Setup**: Create an environment using either `rlcard.make()` or a PettingZoo environment constructor.
2. **Agent Initialization**: Initialize agents with the appropriate number of actions and state shape.
3. **Training Loop**:
   - Generate experiences (trajectories) from the environment
   - Reorganize the data into a suitable format for training
   - Feed transitions to the agent for learning
   - Periodically evaluate the agent's performance
4. **Model Saving and Visualization**: Save the trained model and plot learning curves.

The key files to customize when implementing your own training scripts are:
- Agent initialization and configuration
- Environment selection and configuration
- Training hyperparameters (number of episodes, evaluation frequency, etc.)

---

