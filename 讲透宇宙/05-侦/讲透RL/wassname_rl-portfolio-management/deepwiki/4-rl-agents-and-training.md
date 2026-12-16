<!-- source: DeepWiki mcp.deepwiki.com · repo wassname/rl-portfolio-management · page 4 RL Agents and Training · fetched 2026-12-07 -->

# RL Agents and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [outputs/baselines_PPO/2017-07-22/checkpoint](outputs/baselines_PPO/2017-07-22/checkpoint)
- [outputs/baselines_PPO/2017-07-22/saved.data-00000-of-00001](outputs/baselines_PPO/2017-07-22/saved.data-00000-of-00001)
- [outputs/baselines_PPO/2017-07-22/saved.index](outputs/baselines_PPO/2017-07-22/saved.index)
- [outputs/baselines_PPO/2017-07-22/saved.meta](outputs/baselines_PPO/2017-07-22/saved.meta)
- [pytorch-deeprl-DDPG-EIIE.ipynb](pytorch-deeprl-DDPG-EIIE.ipynb)
- [tensorforce-PPO-IEET.ipynb](tensorforce-PPO-IEET.ipynb)

</details>



This document covers the reinforcement learning agents implemented for cryptocurrency portfolio management and their training procedures. The system implements multiple RL algorithms including Proximal Policy Optimization (PPO), Deep Deterministic Policy Gradient (DDPG), and Vanilla Policy Gradient (VPG), with custom network architectures based on the EIIE (Ensemble of Identical Independent Evaluators) model from academic research.

For information about the portfolio environment that these agents interact with, see [Core Environment System](#3). For details about environment wrappers that adapt the environment for different frameworks, see [Environment Wrappers](#6).

## Agent Architecture Overview

The system implements three main RL algorithms, each designed to work with the portfolio management environment:

```mermaid
graph TB
    subgraph "RL Algorithms"
        PPO["PPO Agent<br/>(Tensorforce)"]
        DDPG["DDPG Agent<br/>(PyTorch)"]
        VPG["VPG Agent<br/>(Tensorforce)"]
    end
    
    subgraph "Network Architectures"
        EIIE["EIIE Network<br/>Custom CNN"]
        ActorCritic["Actor-Critic<br/>Separate Networks"]
        PolicyNet["Policy Network<br/>Standard Implementation"]
    end
    
    subgraph "Environment Interface"
        ENV["PortfolioEnv"]
        WRAP["Environment Wrappers<br/>SoftmaxActions, ConcatStates"]
    end
    
    PPO --> EIIE
    DDPG --> ActorCritic
    VPG --> PolicyNet
    
    PPO --> WRAP
    DDPG --> WRAP
    VPG --> WRAP
    
    WRAP --> ENV
```

Sources: [tensorforce-PPO-IEET.ipynb:1-50](), [pytorch-deeprl-DDPG-EIIE.ipynb:1-50]()

## PPO Implementation with EIIE Network

The primary implementation uses Proximal Policy Optimization with a custom EIIE network architecture implemented in Tensorforce. The EIIE layer replicates the convolutional architecture from the research paper "A Deep Reinforcement Learning Framework for the Financial Portfolio Management Problem".

### Custom EIIE Layer Implementation

```mermaid
graph LR
    INPUT["Input State<br/>(3,51,4)"] --> SPLIT["Split Weights<br/>w0 = x[:,:,:1,:1]"]
    INPUT --> CONV1["Conv2D Layer 1<br/>window=(1,3), size=3"]
    CONV1 --> RELU1["ReLU Activation"]
    RELU1 --> CONV2["Conv2D Layer 2<br/>window=(1,47), size=20"]
    CONV2 --> RELU2["ReLU Activation"]
    RELU2 --> CONCAT["Concatenate<br/>with w0"]
    SPLIT --> CONCAT
    CONCAT --> CONV3["Conv2D Layer 3<br/>window=(1,1), size=1"]
    CONV3 --> CASH["Add Cash Bias"]
    CASH --> OUTPUT["Portfolio Weights<br/>(batch_size, 4)"]
```

The EIIE layer is implemented as a custom Tensorforce layer with three convolutional operations:

**Sources:** [tensorforce-PPO-IEET.ipynb:390-520]()

### PPO Agent Configuration

The PPO agent uses specific hyperparameters optimized for the portfolio management task:

| Parameter | Value | Purpose |
|-----------|--------|---------|
| `batch_size` | 4096 | Large batch for stable training |
| `learning_rate` | 1e-4 | Conservative learning rate |
| `optimization_steps` | 10 | PPO update iterations |
| `likelihood_ratio_clipping` | 0.2 | Standard PPO clipping |
| `discount` | 0.0 | No future discounting for portfolio |
| `gae_lambda` | 0.97 | Generalized Advantage Estimation |

**Sources:** [tensorforce-PPO-IEET.ipynb:639-680]()

### Environment Wrappers for Tensorforce

The PPO implementation requires specific environment adaptations:

```mermaid
graph LR
    PORT["PortfolioEnv"] --> CONCAT["ConcatStates<br/>Combine observation spaces"]
    CONCAT --> SOFT["SoftmaxActions<br/>Normalize portfolio weights"]
    SOFT --> TFWRAP["TFOpenAIGymCust<br/>Tensorforce compatibility"]
```

**Sources:** [tensorforce-PPO-IEET.ipynb:188-250]()

## DDPG Implementation

The DDPG implementation uses PyTorch with the DeepRL framework, featuring separate actor and critic networks both implementing the EIIE architecture.

### Actor-Critic Architecture

```mermaid
graph TB
    subgraph "Actor Network"
        ACTOR_IN["State Input<br/>(4,51,3)"] --> ACTOR_CONV1["Conv2d(features, 2, (3,1))"]
        ACTOR_CONV1 --> ACTOR_CONV2["Conv2d(2, 30, (stride_time,1))"]
        ACTOR_CONV2 --> ACTOR_CONCAT["Concatenate w0"]
        ACTOR_CONCAT --> ACTOR_CONV3["Conv2d(31, 1, (1,1))"]
        ACTOR_CONV3 --> ACTOR_CASH["Add Cash Bias"]
        ACTOR_CASH --> ACTOR_OUT["Portfolio Actions"]
    end
    
    subgraph "Critic Network"  
        CRITIC_STATE["State Input"] --> CRITIC_CONV1["Conv2d Feature Extraction"]
        CRITIC_ACTION["Action Input"] --> CRITIC_CONV1
        CRITIC_CONV1 --> CRITIC_CONV2["Conv2d Processing"]
        CRITIC_CONV2 --> CRITIC_LINEAR["Linear(h1+2*actions, 1)"]
        CRITIC_LINEAR --> CRITIC_OUT["Q-Value"]
    end
```

### DDPG Training Loop

The DDPG agent implements experience replay and target networks:

**Sources:** [pytorch-deeprl-DDPG-EIIE.ipynb:456-570](), [pytorch-deeprl-DDPG-EIIE.ipynb:648-759]()

### Model Architecture Details

The PyTorch implementation defines the network architectures with specific layer configurations:

```python
# Actor Network Architecture
stride_time = state_dim[1] - 1 - 2  # 48 for 51-timestep input
conv1 = nn.Conv2d(features, 2, (3, 1))
conv2 = nn.Conv2d(2, 30, (stride_time, 1), stride=(stride_time, 1))
conv3 = nn.Conv2d(31, 1, (1, 1))  # 31 = 30 + 1 for concatenated weights

# Critic Network Architecture  
conv1 = nn.Conv2d(features, 2, (3, 1))
conv2 = nn.Conv2d(2, 20, (stride_time, 1), stride=(stride_time, 1))
linear = nn.Linear((20+2)*actions, 1)  # Include action inputs
```

**Sources:** [pytorch-deeprl-DDPG-EIIE.ipynb:648-759]()

## VPG Implementation

The Vanilla Policy Gradient implementation provides a baseline comparison and is built using Tensorforce's standard policy gradient algorithms.

### Saved Models

The system maintains saved VPG models with their training artifacts:

```mermaid
graph LR
    TRAIN["Training Process"] --> SAVE["Model Checkpoints"]
    SAVE --> META["saved.meta<br/>Graph Structure"]
    SAVE --> INDEX["saved.index<br/>Variable Index"]  
    SAVE --> DATA["saved.data<br/>Weight Values"]
    SAVE --> CHECKPOINT["checkpoint<br/>Latest Model Path"]
```

**Sources:** [outputs/baselines_PPO/2017-07-22/saved.meta:1-10](), [outputs/baselines_PPO/2017-07-22/checkpoint:1-3]()

## Training Infrastructure

### Tensorboard Integration

Both PPO and DDPG implementations include comprehensive logging for training visualization:

| Metric Category | Logged Values |
|-----------------|---------------|
| **Performance** | `reward`, `portfolio_value`, `sharpe_ratio` |
| **Training** | `critic_loss`, `actor_loss`, `gradient_norms` |
| **Environment** | `memory_size`, `exploration_rate` |
| **Portfolio** | Individual asset weights, trading costs |

**Sources:** [tensorforce-PPO-IEET.ipynb:627-638](), [pytorch-deeprl-DDPG-EIIE.ipynb:508-566]()

### Training Configuration

The training process uses specific configurations for each algorithm:

```mermaid
graph TB
    subgraph "PPO Training"
        PPO_CONFIG["batch_size: 4096<br/>steps: 300k<br/>exploration: epsilon_anneal"]
        PPO_SAVE["Save every 2M steps<br/>Tensorboard logging"]
    end
    
    subgraph "DDPG Training"
        DDPG_CONFIG["memory_size: 600<br/>batch_size: 64<br/>noise: OrnsteinUhlenbeck"]
        DDPG_SAVE["Save every 40 episodes<br/>Test every 10 episodes"]
    end
    
    subgraph "Common Elements"
        ENV_SETUP["Environment Wrappers<br/>Data Scaling<br/>State Normalization"]
        METRICS["Performance Tracking<br/>Financial Metrics<br/>Live Visualization"]
    end
    
    PPO_CONFIG --> ENV_SETUP
    DDPG_CONFIG --> ENV_SETUP
    ENV_SETUP --> METRICS
```

**Sources:** [tensorforce-PPO-IEET.ipynb:608-680](), [pytorch-deeprl-DDPG-EIIE.ipynb:814-850]()

## Network Architecture Implementation

### EIIE Network Components

The EIIE architecture implements the following computational flow:

1. **Input Processing**: Separates portfolio weights from price history
2. **Feature Extraction**: Three convolutional layers with increasing receptive fields  
3. **Portfolio Integration**: Concatenates extracted features with previous weights
4. **Output Generation**: Produces normalized portfolio weights

### Regularization and Training Stability

Both implementations include regularization techniques:

- **L1/L2 Regularization**: Applied to convolutional layers
- **Gradient Clipping**: Prevents exploding gradients
- **Reward Scaling**: Normalizes small portfolio returns for stable training
- **Experience Replay**: (DDPG only) Breaks correlation in training samples

**Sources:** [tensorforce-PPO-IEET.ipynb:516-518](), [pytorch-deeprl-DDPG-EIIE.ipynb:471-473]()

## Model Persistence and Evaluation

### Checkpoint Management

The system implements comprehensive model saving and loading:

```mermaid
graph LR
    TRAINING["Training Process"] --> AUTO_SAVE["Automatic Checkpoints<br/>Every N steps/episodes"]
    AUTO_SAVE --> MODEL_FILES["Model Files<br/>.ckpt, .meta, .index"]
    MODEL_FILES --> EVAL["Evaluation Pipeline<br/>Test Environment"]
    EVAL --> METRICS_OUT["Performance Metrics<br/>Sharpe, MDD, Returns"]
```

### Performance Tracking

Training progress is monitored through multiple metrics:

- **Financial Performance**: Sharpe ratio, Maximum Drawdown, total returns
- **Training Stability**: Loss convergence, gradient norms, exploration rates
- **Portfolio Behavior**: Asset allocation patterns, turnover rates

**Sources:** [tensorforce-PPO-IEET.ipynb:715-717](), [pytorch-deeprl-DDPG-EIIE.ipynb:355-394]()

---

