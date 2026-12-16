<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinRL · page 4 Agent Layer · fetched 2026-11-19 -->

# Agent Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/.readthdocs.yaml](docs/.readthdocs.yaml)
- [docs/Makefile](docs/Makefile)
- [docs/make.bat](docs/make.bat)
- [finrl/agents/elegantrl/models.py](finrl/agents/elegantrl/models.py)
- [finrl/plot.py](finrl/plot.py)
- [finrl/test.py](finrl/test.py)
- [finrl/trade.py](finrl/trade.py)
- [finrl/train.py](finrl/train.py)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



The Agent Layer provides a unified interface for Deep Reinforcement Learning (DRL) algorithms and manages the integration with multiple DRL libraries. This layer abstracts the complexity of different DRL frameworks and provides consistent APIs for model training, testing, and prediction across ElegantRL, Stable Baselines 3, and Ray RLlib implementations.

For information about trading environments that agents interact with, see [Environment Layer](#3). For details about the complete training workflow, see [Train-Test-Trade Pipeline](#5).

## Unified DRL Agent Interface

The Agent Layer implements a common interface pattern across different DRL libraries, enabling seamless switching between frameworks without changing the higher-level application code. Each library implementation provides the same core functionality through standardized method signatures.

```mermaid
graph TB
    subgraph "Agent Layer Interface"
        UNIFIED["Unified DRL Agent Interface"]
        GET_MODEL["get_model()"]
        TRAIN_MODEL["train_model()"]
        DRL_PREDICTION["DRL_prediction()"]
    end
    
    subgraph "Library Implementations"
        ERL_AGENT["finrl.agents.elegantrl.models.DRLAgent"]
        SB3_AGENT["finrl.agents.stablebaselines3.models.DRLAgent"]
        RLLIB_AGENT["finrl.agents.rllib.models.DRLAgent"]
    end
    
    subgraph "Training Workflow"
        TRAIN_PY["finrl.train.py"]
        TEST_PY["finrl.test.py"]
        TRADE_PY["finrl.trade.py"]
    end
    
    UNIFIED --> GET_MODEL
    UNIFIED --> TRAIN_MODEL
    UNIFIED --> DRL_PREDICTION
    
    GET_MODEL --> ERL_AGENT
    GET_MODEL --> SB3_AGENT
    GET_MODEL --> RLLIB_AGENT
    
    TRAIN_MODEL --> ERL_AGENT
    TRAIN_MODEL --> SB3_AGENT
    TRAIN_MODEL --> RLLIB_AGENT
    
    DRL_PREDICTION --> ERL_AGENT
    DRL_PREDICTION --> SB3_AGENT
    DRL_PREDICTION --> RLLIB_AGENT
    
    TRAIN_PY --> UNIFIED
    TEST_PY --> UNIFIED
    TRADE_PY --> UNIFIED
```

**Sources:** [finrl/train.py:16-101](), [finrl/test.py:11-81](), [finrl/agents/elegantrl/models.py:29-170]()

## Supported Algorithms and Libraries

The Agent Layer supports multiple DRL algorithms across three major libraries, categorized by their learning paradigms:

| Algorithm | ElegantRL | Stable Baselines 3 | RLlib | Category |
|-----------|-----------|-------------------|-------|----------|
| PPO | ✓ | ✓ | ✓ | On-Policy |
| SAC | ✓ | ✓ | ✓ | Off-Policy |
| DDPG | ✓ | ✓ | ✓ | Off-Policy |
| TD3 | ✓ | ✓ | ✓ | Off-Policy |
| A2C | ✓ | ✓ | ✓ | On-Policy |

```mermaid
graph TD
    subgraph "Algorithm Categories"
        ON_POLICY["ON_POLICY_MODELS"]
        OFF_POLICY["OFF_POLICY_MODELS"]
    end
    
    subgraph "ElegantRL Algorithms"
        ERL_PPO["AgentPPO"]
        ERL_SAC["AgentSAC"]
        ERL_DDPG["AgentDDPG"]
        ERL_TD3["AgentTD3"]
        ERL_A2C["AgentA2C"]
    end
    
    subgraph "Model Configuration"
        MODELS_DICT["MODELS = {'ppo': AgentPPO, 'sac': AgentSAC, ...}"]
        ERL_PARAMS["ERL_PARAMS"]
        CONFIG_CLASS["elegantrl.train.config.Config"]
    end
    
    ON_POLICY --> ERL_PPO
    ON_POLICY --> ERL_A2C
    OFF_POLICY --> ERL_SAC
    OFF_POLICY --> ERL_DDPG
    OFF_POLICY --> ERL_TD3
    
    MODELS_DICT --> ERL_PPO
    MODELS_DICT --> ERL_SAC
    MODELS_DICT --> ERL_DDPG
    MODELS_DICT --> ERL_TD3
    MODELS_DICT --> ERL_A2C
    
    ERL_PARAMS --> CONFIG_CLASS
```

**Sources:** [finrl/agents/elegantrl/models.py:12-26](), [requirements.txt:4](), [requirements.txt:25-26](), [requirements.txt:44]()

## Agent Lifecycle Management

The Agent Layer manages the complete lifecycle of DRL models through three primary phases: model initialization, training, and prediction. Each phase is handled through specific methods that maintain consistency across different library implementations.

### Model Initialization

The `get_model()` method initializes DRL agents with environment-specific configurations and algorithm parameters. It calculates state and action dimensions based on the trading environment setup.

```mermaid
graph LR
    subgraph "Model Initialization Flow"
        ENV_CONFIG["env_config = {'price_array': price_array, 'tech_array': tech_array, 'turbulence_array': turbulence_array, 'if_train': True}"]
        STATE_DIM["state_dim = 1 + 2 + 3 * stock_dim + tech_array.shape[1]"]
        ACTION_DIM["action_dim = stock_dim"]
        ENV_ARGS["env_args = {'env_name': 'StockEnv', 'config': env_config, 'state_dim': state_dim, 'action_dim': action_dim, 'if_discrete': False, 'max_step': price_array.shape[0] - 1}"]
        MODEL_CONFIG["Config(agent_class=agent, env_class=env, env_args=env_args)"]
    end
    
    ENV_CONFIG --> STATE_DIM
    STATE_DIM --> ACTION_DIM
    ACTION_DIM --> ENV_ARGS
    ENV_ARGS --> MODEL_CONFIG
```

### Training Process

The `train_model()` method orchestrates the training process with library-specific configurations and hyperparameters.

### Prediction and Testing

The `DRL_prediction()` method loads trained models and executes trading decisions in test environments, returning episode performance metrics.

**Sources:** [finrl/agents/elegantrl/models.py:52-102](), [finrl/agents/elegantrl/models.py:104-108](), [finrl/agents/elegantrl/models.py:109-170]()

## Library-Specific Integration Patterns

### ElegantRL Integration

The ElegantRL implementation uses the `elegantrl.train.config.Config` class for model configuration and `elegantrl.train.run.train_agent` for training execution.

Key configuration parameters:
- `break_step`: Training termination condition
- `net_dims`: Neural network dimensions (default: 128, 64)
- `gamma`: Discount factor for future rewards
- `learning_rate`: Optimizer learning rate
- `repeat_times`: Network update repetitions

### Stable Baselines 3 Integration

The Stable Baselines 3 implementation provides direct integration with SB3's model classes and training utilities, supporting TensorBoard logging and model persistence.

### RLlib Integration

The RLlib implementation leverages Ray's distributed training capabilities with configurable training parameters including batch sizes, learning rates, and episode limits.

**Sources:** [finrl/train.py:48-62](), [finrl/train.py:86-98](), [finrl/train.py:63-85]()

## Environment Interface Integration

The Agent Layer interfaces with the Environment Layer through standardized environment configurations and state/action space definitions. Agents receive market data arrays and technical indicators from the data processing pipeline.

```mermaid
graph TB
    subgraph "Data Inputs"
        PRICE_ARRAY["price_array"]
        TECH_ARRAY["tech_array"] 
        TURBULENCE_ARRAY["turbulence_array"]
    end
    
    subgraph "Agent Configuration"
        ENV_CONFIG["env_config"]
        STATE_DIM_CALC["state_dim = 1 + 2 + 3*stock_dim + tech_array.shape[1]"]
        ACTION_DIM_CALC["action_dim = stock_dim"]
    end
    
    subgraph "Environment Integration"
        ENV_INSTANCE["env_instance = env(config=env_config)"]
        AGENT_INIT["agent = DRLAgent(env=env_instance)"]
        MODEL_GET["model = agent.get_model(model_name, model_kwargs)"]
    end
    
    PRICE_ARRAY --> ENV_CONFIG
    TECH_ARRAY --> ENV_CONFIG
    TECH_ARRAY --> STATE_DIM_CALC
    TURBULENCE_ARRAY --> ENV_CONFIG
    PRICE_ARRAY --> ACTION_DIM_CALC
    
    ENV_CONFIG --> ENV_INSTANCE
    STATE_DIM_CALC --> AGENT_INIT
    ACTION_DIM_CALC --> AGENT_INIT
    ENV_INSTANCE --> AGENT_INIT
    AGENT_INIT --> MODEL_GET
```

**Sources:** [finrl/train.py:37-43](), [finrl/agents/elegantrl/models.py:68-78](), [finrl/test.py:37-43]()

---

