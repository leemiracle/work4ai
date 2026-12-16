<!-- source: DeepWiki mcp.deepwiki.com · repo TradeMaster-NTU/TradeMaster · page 6 Training and Evaluation Workflow · fetched 2026-11-12 -->

# Training and Evaluation Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/algorithmic_trading/train.py](tools/algorithmic_trading/train.py)
- [tools/high_frequency_trading/train.py](tools/high_frequency_trading/train.py)
- [tools/order_execution/train_eteo.py](tools/order_execution/train_eteo.py)
- [tools/order_execution/train_pd.py](tools/order_execution/train_pd.py)
- [tools/portfolio_management/train.py](tools/portfolio_management/train.py)
- [tools/portfolio_management/train_deeptrader.py](tools/portfolio_management/train_deeptrader.py)
- [tools/portfolio_management/train_eiie.py](tools/portfolio_management/train_eiie.py)
- [tools/portfolio_management/train_sarl.py](tools/portfolio_management/train_sarl.py)
- [tutorial/Tutorial1_EIIE.ipynb](tutorial/Tutorial1_EIIE.ipynb)
- [tutorial/Tutorial2_DeepScalper.ipynb](tutorial/Tutorial2_DeepScalper.ipynb)
- [tutorial/Tutorial3_SARL.ipynb](tutorial/Tutorial3_SARL.ipynb)
- [tutorial/Tutorial4_PPO.ipynb](tutorial/Tutorial4_PPO.ipynb)
- [tutorial/Tutorial6_DDQN.ipynb](tutorial/Tutorial6_DDQN.ipynb)

</details>



This document provides a comprehensive guide to the training and evaluation workflow in TradeMaster. It covers the end-to-end process from configuration setup to model training and performance evaluation for reinforcement learning-based trading agents. For information about specific trading environments, see [Trading Environments](#3), and for details on different trainer implementations, see [Trainer Implementations](#4).

## Configuration System

The configuration system is the foundation of TradeMaster's training and evaluation workflow, providing a structured way to define experiment parameters.

### Configuration Files

Configuration files in TradeMaster are Python files located in the `configs` directory and follow this naming convention:

```
{task_name}_{dataset_name}_{net_name}_{agent_name}_{optimizer_name}_{loss_name}.py
```

For example, `portfolio_management_dj30_eiie_eiie_adam_mse.py` indicates:
- Task: Portfolio Management
- Dataset: DJ30 (Dow Jones 30)
- Network: EIIE
- Agent: EIIE
- Optimizer: Adam
- Loss: MSE

### Configuration Structure

A typical configuration contains sections for:

1. **Data**: Dataset parameters, data paths, technical indicators
2. **Environment**: Trading environment type and parameters
3. **Agent**: Reinforcement learning agent parameters
4. **Trainer**: Settings for the training process
5. **Loss**: Loss function specification
6. **Optimizer**: Optimizer settings
7. **Neural Network**: Architecture specifications
8. **Task-specific parameters**: Parameters specific to the trading task

### Configuration Management Workflow

```mermaid
graph TD
    A["Configuration File (.py)"] --> B["Config Object"]
    C["Command Line Arguments"] --> D["Parameter Updates"]
    B --> D
    D --> E["Final Configuration"]
    
    E --> F["Data Configuration"]
    E --> G["Environment Configuration"]
    E --> H["Agent Configuration"]
    E --> I["Trainer Configuration"]
    E --> J["Network Configuration"]
    E --> K["Optimizer Configuration"]
    E --> L["Loss Configuration"]
    
    F --> M["build_dataset()"]
    G --> N["build_environment()"]
    H --> O["build_agent()"]
    I --> P["build_trainer()"]
    J --> Q["build_net()"]
    K --> R["build_optimizer()"]
    L --> S["build_loss()"]
```

Sources: [tools/algorithmic_trading/train.py:38-43](), [tools/portfolio_management/train.py:39-46](), [tutorial/Tutorial1_EIIE.ipynb:72-81]()

## Training Workflow

The training workflow in TradeMaster follows a modular builder pattern where each component is constructed based on the configuration.

### Component Building Process

```mermaid
graph TD
    A["Config"] --> B["build_dataset()"]
    B --> C["Dataset"]
    
    C --> D1["build_environment() - Train"]
    C --> D2["build_environment() - Valid"]
    C --> D3["build_environment() - Test"]
    
    D1 --> E["Extract State/Action Dimensions"]
    E --> F1["build_net() - Actor"]
    E --> F2["build_net() - Critic"]
    
    F1 --> G1["build_optimizer() - Actor"]
    F2 --> G2["build_optimizer() - Critic"]
    
    G1 --> H["build_loss()"]
    G2 --> H
    H --> I["build_transition()"]
    
    I --> J["build_agent()"]
    J --> K["build_trainer()"]
    
    K --> L["train_and_valid()"]
    L --> M["test()"]
    
    N["Checkpoints"] <--> L
```

Sources: [tools/algorithmic_trading/train.py:50-110](), [tutorial/Tutorial1_EIIE.ipynb:117-124](), [tools/portfolio_management/train_eiie.py:51-112]()

### Dataset Building

First, the dataset component is constructed:

```python
dataset = build_dataset(cfg)
```

This loads financial data according to the configuration and prepares it for use in environments.

Sources: [tools/algorithmic_trading/train.py:50](), [tutorial/Tutorial1_EIIE.ipynb:117]()

### Environment Building

Trading environments are constructed for training, validation, and testing:

```python
train_environment = build_environment(cfg, default_args=dict(dataset=dataset, task="train"))
valid_environment = build_environment(cfg, default_args=dict(dataset=dataset, task="valid"))
test_environment = build_environment(cfg, default_args=dict(dataset=dataset, task="test"))
```

For dynamic testing with different market conditions, additional environments can be created:

```python
test_dynamic_environments = []
for i, path in enumerate(dataset.test_dynamic_paths):
    test_dynamic_environments.append(build_environment(cfg, default_args=dict(
        dataset=dataset, task="test_dynamic", dynamics_test_path=path,
        task_index=i, work_dir=cfg.work_dir
    )))
```

Sources: [tools/algorithmic_trading/train.py:54-64](), [tutorial/Tutorial1_EIIE.ipynb:133-136]()

### Network Building

Neural networks for the actor and critic are constructed based on the environment's dimensions:

```python
action_dim = train_environment.action_dim
state_dim = train_environment.state_dim

cfg.act.update(dict(action_dim=action_dim, state_dim=state_dim))
act = build_net(cfg.act)

if cfg.cri:
    cfg.cri.update(dict(action_dim=action_dim, state_dim=state_dim))
    cri = build_net(cfg.cri)
else:
    cri = None
```

Sources: [tools/algorithmic_trading/train.py:66-78](), [tutorial/Tutorial1_EIIE.ipynb:340-351]()

### Agent and Trainer Building

The agent and trainer are constructed using the previously built components:

```python
agent = build_agent(cfg, default_args=dict(
    action_dim=action_dim, state_dim=state_dim,
    act=act, cri=cri, act_optimizer=act_optimizer,
    cri_optimizer=cri_optimizer, criterion=criterion,
    transition=transition, device=device
))

trainer = build_trainer(cfg, default_args=dict(
    train_environment=train_environment,
    valid_environment=valid_environment,
    test_environment=test_environment,
    agent=agent, device=device
))
```

Sources: [tools/algorithmic_trading/train.py:84-108](), [tutorial/Tutorial1_EIIE.ipynb:399-431]()

## Training and Evaluation Process

### Training and Validation

Training and validation are executed by calling:

```python
trainer.train_and_valid()
```

This trains the agent for the specified number of epochs, periodically validating on the validation environment. During training, the agent:

1. Interacts with the environment
2. Collects experiences
3. Updates model parameters
4. Periodically evaluates on validation data
5. Saves checkpoints of the best models

Sources: [tools/algorithmic_trading/train.py:112-114](), [tutorial/Tutorial1_EIIE.ipynb:478]()

### Testing

After training, the agent is evaluated on the test environment:

```python
trainer.test()
```

For dynamic testing across different market conditions:

```python
daily_return_list = []
for trainer in trainers:
    daily_return_list.extend(trainer.test())
```

Sources: [tools/algorithmic_trading/train.py:115-117](), [tutorial/Tutorial1_EIIE.ipynb:508]()

### Evaluation Process

```mermaid
graph TD
    A["Trained Agent"] --> B["Test Environment"]
    B --> C["Performance Evaluation"]
    
    C --> D1["Standard Metrics Calculation"]
    C --> D2["Task-Specific Metrics"]
    
    D1 --> E1["Total Return"]
    D1 --> E2["Sharpe Ratio"]
    D1 --> E3["Volatility"]
    D1 --> E4["Max Drawdown"]
    D1 --> E5["Win Rate"]
    
    D2 --> F1["Portfolio Management Metrics"]
    D2 --> F2["Algorithmic Trading Metrics"]
    D2 --> F3["Order Execution Metrics"]
    D2 --> F4["High-Frequency Trading Metrics"]
    
    E1 --> G["Visualization"]
    E2 --> G
    E3 --> G
    E4 --> G
    E5 --> G
    F1 --> G
    F2 --> G
    F3 --> G
    F4 --> G
    
    G --> H1["Performance Tables"]
    G --> H2["Asset Value Plots"]
    G --> H3["Radar Charts"]
```

Sources: [tools/algorithmic_trading/train.py:124-139](), [tools/portfolio_management/train_eiie.py:132-147]()

## Task-Specific Workflows

### Portfolio Management

Portfolio management involves allocating capital across multiple assets to maximize returns while managing risk.

```python
# For EIIE-based portfolio management
cfg.act.update(dict(input_dim=input_dim, time_steps=time_steps))
cfg.cri.update(dict(input_dim=input_dim, action_dim=action_dim, time_steps=time_steps))
```

Sources: [tools/portfolio_management/train_eiie.py:69-71](), [tutorial/Tutorial1_EIIE.ipynb:345-346]()

### Algorithmic Trading

Algorithmic trading involves making trading decisions (buy, sell, hold) based on market data.

```python
# For DeepScalper algorithmic trading
act = build_net(cfg.act)
act_optimizer = build_optimizer(cfg, default_args=dict(params=act.parameters()))
```

Sources: [tools/algorithmic_trading/train.py:69-71](), [tutorial/Tutorial2_DeepScalper.ipynb:346-358]()

### Order Execution

Order execution involves optimizing the execution of large orders to minimize market impact.

```python
# For order execution
action_dim = train_environment.action_dim
state_dim = train_environment.state_dim
public_state_dim = train_environment.public_state_dim
private_state_dim = train_environment.private_state_dim
```

Sources: [tools/order_execution/train_pd.py:64-67]()

### High-Frequency Trading

High-frequency trading involves executing many trades in very short time frames.

```python
# For high-frequency trading
cfg.environment = cfg.train_environment
train_environment = build_environment(cfg, default_args=dict(dataset=dataset, task="train"))
```

Sources: [tools/high_frequency_trading/train.py:77-78](), [tutorial/Tutorial6_DDQN.ipynb:139-140]()

## Hyperparameter Tuning

TradeMaster supports automatic hyperparameter tuning using Optuna.

### Tunable Parameters

Parameters that can be tuned include:
- Learning rate
- Batch size
- Network architecture (layer sizes, activation functions)
- Agent-specific parameters (gamma, exploration rate, etc.)
- Training parameters (epochs, buffer size, etc.)

### Tuning Process

1. Define parameter search space
2. Define objective function (typically validation performance)
3. Run optimization trials
4. Select best parameters for final model training

## Command-Line Interface

TradeMaster provides command-line scripts for training and evaluation:

### Training Scripts

Each trading task has dedicated training scripts:

- `tools/portfolio_management/train.py`: For portfolio management
- `tools/algorithmic_trading/train.py`: For algorithmic trading
- `tools/order_execution/train_eteo.py`: For order execution with ETEO
- `tools/order_execution/train_pd.py`: For order execution with PD
- `tools/high_frequency_trading/train.py`: For high-frequency trading

### Common Command-Line Arguments

```
--config: Path to the configuration file
--task_name: Task to perform (train, test, dynamics_test)
--test_dynamic: Dynamic test index
--verbose: Verbosity level (0 or 1)
```

Example usage:

```bash
python tools/portfolio_management/train.py --config configs/portfolio_management/portfolio_management_dj30_eiie_eiie_adam_mse.py --task_name train
```

Sources: [tools/algorithmic_trading/train.py:26-34](), [tools/portfolio_management/train.py:26-35]()

## Evaluation Metrics

### Standard Metrics

TradeMaster calculates several standard metrics to evaluate trading performance:

| Metric | Description |
|--------|-------------|
| Total Return | The overall percentage return of the strategy |
| Sharpe Ratio | Return divided by risk (volatility) |
| Volatility | Standard deviation of returns |
| Maximum Drawdown | Largest percentage drop from peak to trough |
| Win Rate | Percentage of profitable trades |

### Task-Specific Metrics

Different trading tasks have specialized metrics:

| Task | Metrics |
|------|---------|
| Portfolio Management | Asset allocation, turnover ratio |
| Algorithmic Trading | Profit per trade, trade frequency |
| Order Execution | Implementation shortfall, VWAP ratio |
| High-Frequency Trading | Latency, fill rate |

Sources: [tools/portfolio_management/train_eiie.py:136-144](), [tools/order_execution/train_eteo.py:127-132]()

## Example Workflow

Below is an example workflow for training a portfolio management model using EIIE:

1. **Configuration Loading**:
   ```python
   cfg = Config.fromfile(args.config)
   cfg = replace_cfg_vals(cfg)
   ```

2. **Dataset Building**:
   ```python
   dataset = build_dataset(cfg)
   ```

3. **Environment Building**:
   ```python
   train_environment = build_environment(cfg, default_args=dict(dataset=dataset, task="train"))
   valid_environment = build_environment(cfg, default_args=dict(dataset=dataset, task="valid"))
   test_environment = build_environment(cfg, default_args=dict(dataset=dataset, task="test"))
   ```

4. **Network and Agent Building**:
   ```python
   # Extract dimensions
   action_dim = train_environment.action_dim
   state_dim = train_environment.state_dim
   
   # Build networks and components
   act = build_net(cfg.act)
   cri = build_net(cfg.cri)
   act_optimizer = build_optimizer(cfg, default_args=dict(params=act.parameters()))
   cri_optimizer = build_optimizer(cfg, default_args=dict(params=cri.parameters()))
   criterion = build_loss(cfg)
   transition = build_transition(cfg)
   
   # Build agent
   agent = build_agent(cfg, default_args=dict(
       action_dim=action_dim, state_dim=state_dim,
       act=act, cri=cri, act_optimizer=act_optimizer,
       cri_optimizer=cri_optimizer, criterion=criterion,
       transition=transition, device=device
   ))
   ```

5. **Trainer Building and Execution**:
   ```python
   trainer = build_trainer(cfg, default_args=dict(
       train_environment=train_environment,
       valid_environment=valid_environment,
       test_environment=test_environment,
       agent=agent, device=device
   ))
   
   # Training and evaluation
   trainer.train_and_valid()
   trainer.test()
   ```

Sources: [tutorial/Tutorial1_EIIE.ipynb:72-508]()

## Conclusion

The TradeMaster framework provides a comprehensive training and evaluation workflow for reinforcement learning-based trading strategies. By following this standardized process, researchers and practitioners can efficiently develop, test, and compare various trading algorithms across different market conditions and trading tasks.

---

