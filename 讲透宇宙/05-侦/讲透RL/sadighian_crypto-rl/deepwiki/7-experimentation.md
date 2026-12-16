<!-- source: DeepWiki mcp.deepwiki.com · repo sadighian/crypto-rl · page 7 Experimentation · fetched 2026-12-07 -->

# Experimentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [experiment.py](experiment.py)

</details>



## Purpose

The Experimentation system in crypto-rl provides the framework for configuring, executing, and evaluating reinforcement learning experiments for cryptocurrency trading. This includes setting up the environment, configuring the agent parameters, training the model, and evaluating its performance.

For information about the reinforcement learning agents themselves, see [Reinforcement Learning Agents](#6).
For details on the trading environments used in experiments, see [Trading Environments](#4).

Sources: [experiment.py:1-113](), [README.md:73-79]()

## Experiment Configuration

The `experiment.py` file serves as the main entry point for running experiments. It provides a comprehensive set of command-line arguments to configure various aspects of the experiment:

### Command Line Arguments

The following table shows the key configuration parameters available when running experiments:

| Parameter | Default | Description |
|-----------|---------|-------------|
| window_size | 100 | Number of time steps to include in each observation |
| max_position | 5 | Maximum number of positions that can be held in broker's inventory |
| fitting_file | demo_LTC-USD_20190926.csv.xz | Data set for fitting the z-score scaler (previous day) |
| testing_file | demo_LTC-USD_20190926.csv.xz | Data set for training the agent (current day) |
| symbol | LTC-USD | Name of currency pair or instrument |
| id | trend-following-v0 | Environment ID ('trend-following-v0' or 'market-maker-v0') |
| number_of_training_steps | 1e5 | Number of steps to train the agent |
| gamma | 0.99 | Discount factor for future rewards |
| seed | 1 | Random number seed for reproducibility |
| action_repeats | 5 | Number of steps to pass between agent actions |
| load_weights | False | Load saved weights if TRUE, otherwise start from scratch |
| visualize | False | Render environment on screen if TRUE |
| training | True | If TRUE agent learns, if FALSE agent is tested |
| reward_type | default | Method for calculating environment rewards (see Reward Types) |
| nn_type | cnn | Neural network architecture: 'cnn' or 'mlp' |
| dueling_network | True | Use Dueling architecture in DQN if TRUE |
| double_dqn | True | Use double DQN for Q-value estimation if TRUE |

Sources: [experiment.py:6-101]()

### Reward Types

The experiment system offers multiple reward formulations that significantly impact agent learning:

| Reward Type | Description |
|-------------|-------------|
| default | Inventory count * change in midpoint price returns |
| default_with_fills | Default reward + closed trade PnL |
| realized_pnl | Change in realized PnL between time steps |
| differential_sharpe_ratio | Implements the Differential Sharpe Ratio as described in academic literature |
| asymmetrical | Extended version of default with rewards for fills above/below midpoint |
| trade_completion | Reward generated per trade's round trip |

Sources: [experiment.py:65-88]()

## Experiment Execution Architecture

### Experiment Component Diagram
```mermaid
graph TD
    experiment["experiment.py"] -->|"creates"| Agent["agent.dqn.Agent"]
    experiment -->|"parses"| args["ArgumentParser"]
    Agent -->|"interacts with"| Environment["gym_trading Environment"]
    Environment -->|"uses"| Broker["Broker"]
    Environment -->|"processes"| Features["CSV Feature Files"]
    Agent -->|"trains"| Model["DQN Model"]
    Model -->|"saves"| Weights["Model Weights"]
```

Sources: [experiment.py:1-113](), [README.md:15-24]()

### Experiment Execution Flow
```mermaid
sequenceDiagram
    participant Main as "experiment.py:main()"
    participant Agent as "Agent"
    participant Start as "Agent.start()"
    participant Env as "Environment"
    participant Broker as "Broker"
    
    Main->>Agent: "create(kwargs)"
    Note over Main,Agent: "Creates agent with configuration from ArgumentParser"
    Main->>Start: "agent.start()"
    
    loop "Training Loop"
        Start->>Env: "reset()"
        Note over Start,Env: "Initialize environment with data"
        loop "Episode Loop"
            Start->>Start: "select_action(state)"
            Start->>Env: "step(action)"
            Env->>Broker: "map_action_to_broker(action)"
            Broker-->>Env: "execution_results"
            Env->>Env: "calculate_reward()"
            Env-->>Start: "next_state, reward, done, info"
            Start->>Agent: "update_model(state, action, reward, next_state)"
            
            alt "done == True"
                Start->>Env: "reset()"
            end
        end
    end
```

Sources: [experiment.py:104-112]()

## Training Workflow

The training workflow in crypto-rl involves these key steps:

1. **Data Preparation**:
   - Ensure feature data is available in the `data_recorder/database/data_exports/` folder
   - If not available, see [Data Recording](#3) for how to record and export data

2. **Experiment Configuration**:
   - Determine appropriate parameters for your experiment
   - Configure environment type, reward function, neural network architecture, etc.

3. **Experiment Execution**:
   - Run the experiment using the command line:
     ```bash
     python3 experiment.py --window_size=50 --load_weights=False --fitting_file=your_data.csv.xz
     ```

4. **Training Process**:
   - The `main()` function in `experiment.py` creates an Agent instance with specified parameters
   - The agent interacts with the environment through sequential observations, actions, and rewards
   - Training progress is logged for monitoring performance

5. **Result Analysis**:
   - Evaluate agent performance using metrics like PnL, Sharpe ratio, etc.
   - Model weights are saved for later use in testing or deployment

Sources: [experiment.py:104-112](), [README.md:170-183]()

## Implementation Details

The core implementation of the experimentation system is relatively compact:

```python
def main(kwargs):
    LOGGER.info(f'Experiment creating agent with kwargs: {kwargs}')
    agent = Agent(**kwargs)
    LOGGER.info(f'Agent created. {agent}')
    agent.start()
```

This function in `experiment.py` shows the simplicity of the experiment execution flow:
1. Log the experiment parameters
2. Create an agent with the specified parameters
3. Start the agent's training/testing process

The actual complexity lies in the Agent class and its interaction with the environment, which are covered in [Reinforcement Learning Agents](#6) and [Trading Environments](#4).

Sources: [experiment.py:104-112]()

## Command Line Examples

### Basic Training Example
```bash
python3 experiment.py --window_size=100 --id=trend-following-v0 --reward_type=default --training=True
```

### Training with Custom Neural Network Settings
```bash
python3 experiment.py --window_size=50 --nn_type=cnn --dueling_network=True --double_dqn=True
```

### Testing a Trained Agent
```bash
python3 experiment.py --load_weights=True --training=False --visualize=True
```

Sources: [README.md:180-183](), [experiment.py:1-112]()

## Integration with Overall System

### System Context Diagram
```mermaid
graph TD
    subgraph "Data Pipeline"
        DataRecording["Data Recording"] -->|"records to"| Database["Arctic Tickstore"]
        Database -->|"processed by"| Simulator["Simulator"]
        Simulator -->|"exports to"| CSVFiles["CSV Feature Files"]
    end
    
    subgraph "Experiment System"
        CSVFiles -->|"loaded by"| DataPipeline["DataPipeline"]
        DataPipeline -->|"feeds"| TradingEnv["Trading Environment"]
        ExperimentPy["experiment.py"] -->|"configures"| Agent["DQN Agent"]
        ExperimentPy -->|"configures"| TradingEnv
        Agent <-->|"interacts with"| TradingEnv
    end
    
    subgraph "Evaluation"
        Agent -->|"saves"| ModelWeights["Model Weights"]
        TradingEnv -->|"produces"| Metrics["Performance Metrics"]
    end
```

The experiment system serves as the integration point connecting all components of the crypto-rl framework. It configures both the agent and environment, initiates the training process, and manages the evaluation of results.

Sources: [README.md:15-24](), [experiment.py:1-113]()

---

