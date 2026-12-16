<!-- source: DeepWiki mcp.deepwiki.com · repo andri27-ts/Reinforcement-Learning · page 2 Algorithms · fetched 2026-12-07 -->

# Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/logo6.png](images/logo6.png)

</details>



This page provides a comprehensive overview of the reinforcement learning algorithms implemented in the repository. It covers the key algorithms explored throughout the 60-day RL challenge, explaining their theoretical foundations, implementation details, and relationships to each other. For information about specific environments used to test these algorithms, see [Environments](#3).

## Algorithm Taxonomy

Reinforcement learning algorithms in this repository are organized into several families based on their fundamental approaches to solving RL problems.

```mermaid
flowchart TD
    rl["Reinforcement Learning"] --> modelfree["Model-Free Methods"]
    rl --> modelbased["Model-Based Methods"]
    
    modelfree --> valuebased["Value-Based Methods"]
    modelfree --> policybased["Policy-Based Methods"]
    modelfree --> evolution["Evolution Strategies"]
    
    valuebased --> qlearning["Q-Learning"]
    qlearning --> dqn["Deep Q-Network"]
    dqn --> variants["DQN Variants:
    - Double DQN
    - Dueling Networks
    - Noisy Nets
    - Multi-step Learning"]
    
    policybased --> reinforce["REINFORCE"]
    policybased --> actorcritic["Actor-Critic Methods"]
    actorcritic --> a2c["A2C"]
    actorcritic --> ppo["PPO"]
    
    modelbased --> mbrl["Model Learning + Planning"]
```

Sources: README.md

## Implementation Architecture

All algorithms in this repository follow a common implementation architecture pattern, while each has its own specific components for addressing particular reinforcement learning challenges.

```mermaid
graph TD
    subgraph "Common Architecture Components"
        agent["Agent"] --> policy["Policy/Value Function"]
        agent --> env["Environment Interface"]
        env --> state["State Observation"]
        state --> agent
        agent --> action["Action Selection"]
        action --> env
        env --> reward["Reward Signal"]
        reward --> agent
        
        agent --> memory["Experience Storage"]
        memory --> learn["Learning Algorithm"]
        learn --> policy
        
        policy --> nn["Neural Network Implementation"]
    end
    
    subgraph "Algorithm-Specific Implementations"
        qtable["Week2.Q-Learning: 
        State-Action Table"] -.-> policy
        
        dqn_impl["Week3.DQN: 
        Target Network + Replay Buffer"] -.-> policy
        
        pg_impl["Week4.PolicyGradient: 
        Policy Network + Value Network"] -.-> policy
        
        ppo_impl["Week5.PPO: 
        Clipped Surrogate Objective"] -.-> policy
        
        es_impl["Week6.ES: 
        Population-based Learning"] -.-> policy
        
        mb_impl["Week7.ModelBased: 
        Environment Dynamics Model"] -.-> policy
    end
```

Sources: README.md

## Value-Based Methods

Value-based methods focus on estimating the value (expected return) of states or state-action pairs. They aim to find a policy that maximizes this value.

### Q-Learning

Q-Learning is a model-free, value-based algorithm that learns the value of state-action pairs (Q-values). It uses a tabular approach for small, discrete state and action spaces.

#### Implementation Details

The implementation uses a simple Q-table to store and update state-action values:

```mermaid
graph TD
    state["State Observation"] --> lookup["Q-Table Lookup"]
    lookup --> action["Action Selection (ε-greedy)"]
    action --> env["Environment"]
    env --> next_state["Next State"]
    env --> reward["Reward"]
    next_state --> update["Q-value Update"]
    reward --> update
    update --> qtable["Q-Table"]
    qtable --> lookup
```

The Q-learning algorithm updates the Q-values using the following equation:

```
Q(s,a) = Q(s,a) + α * [r + γ * max_a' Q(s',a') - Q(s,a)]
```

Where:
- `α` is the learning rate
- `γ` is the discount factor
- `r` is the reward
- `s` is the current state
- `a` is the chosen action
- `s'` is the next state

Key parameters in the implementation:

| Parameter | Description | Value |
|-----------|-------------|-------|
| Learning Rate | Step size for Q-value updates | 0.8 |
| Discount Factor | Weight given to future rewards | 0.95 |
| Exploration Rate (ε) | Probability of random action | Decaying from 1.0 to 0.1 |

Sources: Week2/frozenlake_Qlearning.ipynb

### Deep Q-Networks (DQN)

Deep Q-Networks extend Q-learning by using neural networks to approximate the Q-function, making it applicable to environments with large or continuous state spaces.

#### DQN Components

The DQN implementation consists of several key components:

```mermaid
graph TD
    subgraph "DQN Architecture"
        state["State Observation"] --> preproc["Preprocessing/Wrappers"]
        preproc --> qnet["Q-Network"]
        qnet --> qvalues["Q-Values"]
        qvalues --> action["Action Selection (ε-greedy)"]
        action --> env["Environment"]
        env --> next_state["Next State"]
        env --> reward["Reward"]
        
        next_state --> rbuffer["Replay Buffer"]
        reward --> rbuffer
        action --> rbuffer
        state --> rbuffer
        
        rbuffer --> batch["Mini-batch Sampling"]
        batch --> loss["TD Loss Calculation"]
        loss --> optimizer["Optimizer"]
        optimizer --> qnet
        
        qnet --> target_update["Target Network Update"]
        target_update --> target_net["Target Q-Network"]
        target_net --> loss
    end
```

Key components:

1. **Q-Network**: A neural network that approximates Q-values for a given state
2. **Target Network**: A copy of the Q-network that is updated less frequently to stabilize learning
3. **Replay Buffer**: Stores experience tuples (state, action, reward, next_state) for off-policy learning
4. **Environment Wrappers**: Process observations (e.g., frame stacking, grayscale conversion for Atari)

Code structure:

| Component | Implementation |
|-----------|----------------|
| DQN Agent | Manages interaction with environment, training loop, and network updates |
| Q-Network | Deep neural network that maps states to Q-values |
| Replay Buffer | Stores transitions and samples mini-batches for training |
| Atari Wrappers | Preprocesses Atari game frames for neural network input |

Sources: Week3/

#### DQN Variants

The repository implements several improvements to the original DQN algorithm:

1. **Double DQN**: Addresses overestimation bias by decoupling action selection and evaluation
2. **Dueling Networks**: Separate estimation of state value and action advantage
3. **Noisy Nets**: Parametric noise in network weights for better exploration
4. **Multi-step Learning**: Uses n-step returns for faster learning and better credit assignment

```mermaid
graph TD
    dqn["Basic DQN"] --> double["Double DQN
    - Separate networks for
    action selection and evaluation"]
    
    dqn --> dueling["Dueling Networks
    - Separate value and advantage streams"]
    
    dqn --> noisy["Noisy Networks
    - Parametric noise for exploration"]
    
    dqn --> nstep["Multi-step Learning
    - n-step returns for TD targets"]
    
    double --> rainbow["Combined Improvements"]
    dueling --> rainbow
    noisy --> rainbow
    nstep --> rainbow
```

Implementation differences:

| Variant | Key Modification | Benefit |
|---------|------------------|---------|
| Double DQN | Uses online network for action selection, target network for value estimation | Reduces overestimation bias |
| Dueling Networks | Architecture with separate value and advantage streams | Better value estimation when actions don't affect environment |
| Noisy Networks | Replaces ε-greedy with learnable noise parameters | State-dependent exploration |
| Multi-step Learning | Incorporates rewards from multiple steps | Faster reward propagation |

Sources: Week3/

## Policy-Based Methods

Policy-based methods directly optimize the policy without requiring a value function, though some variants (Actor-Critic) use value functions to reduce variance.

### REINFORCE (Vanilla Policy Gradient)

REINFORCE is a Monte-Carlo policy gradient method that updates the policy based on complete episode returns.

```mermaid
graph TD
    init["Initialize Policy Network"] --> observe["Observe State"]
    observe --> select["Select Action from Policy"]
    select --> step["Take Action in Environment"]
    step --> reward["Receive Reward"]
    step --> next_state["Observe Next State"]
    next_state --> terminal{"Terminal State?"}
    terminal -- "No" --> observe
    terminal -- "Yes" --> calculate["Calculate Episode Return"]
    calculate --> update["Update Policy Network
    Using Episode Return"]
    update --> observe
```

The policy gradient is calculated as:

```
∇J(θ) = E[∇ log π(a|s;θ) * G_t]
```

Where:
- `θ` represents the policy parameters
- `π(a|s;θ)` is the probability of taking action `a` in state `s`
- `G_t` is the return from time step `t`

Implementation details:

| Component | Description |
|-----------|-------------|
| Policy Network | Neural network that outputs action probabilities |
| Optimizer | Adam optimizer for updating policy parameters |
| Return Calculator | Computes discounted returns for each time step |

Sources: Week4/

### Advantage Actor-Critic (A2C)

A2C is a policy gradient method that uses a value function (critic) to reduce variance in policy updates.

```mermaid
graph TD
    state["State"] --> actor["Actor Network"]
    state --> critic["Critic Network"]
    
    actor --> action_probs["Action Probabilities"]
    action_probs --> sample["Sample Action"]
    sample --> env["Environment"]
    
    env --> next_state["Next State"]
    env --> reward["Reward"]
    
    next_state --> critic
    reward --> advantage["Advantage Calculation"]
    critic --> advantage
    
    advantage --> actor_loss["Actor Loss"]
    advantage --> critic_loss["Critic Loss"]
    
    actor_loss --> update_actor["Update Actor"]
    critic_loss --> update_critic["Update Critic"]
    
    update_actor --> actor
    update_critic --> critic
```

Key components:

1. **Actor Network**: Outputs action probabilities
2. **Critic Network**: Estimates state value function
3. **Advantage Function**: A(s,a) = R + γV(s') - V(s)

Implementation details:

| Component | Description |
|-----------|-------------|
| Actor | Policy network that maps states to action probabilities |
| Critic | Value network that estimates state values |
| Advantage | Difference between actual returns and value estimates |
| Optimization | Simultaneous updates to actor and critic networks |

Sources: Week4/

### Proximal Policy Optimization (PPO)

PPO is an advanced policy gradient method that uses a clipped surrogate objective to ensure stable policy updates.

```mermaid
graph TD
    state["State"] --> actor["Actor Network"]
    state --> critic["Critic Network"]
    
    actor --> action_dist["Action Distribution"]
    action_dist --> action["Sample Action"]
    action --> env["Environment"]
    
    env --> next_state["Next State"]
    env --> reward["Reward"]
    
    next_state --> critic
    reward --> advantage["Advantage Calculation"]
    critic --> advantage
    
    old_probs["Old Action Probabilities"] --> ratio["Probability Ratio"]
    action_dist --> ratio
    
    ratio --> clipped["Clipped Objective"]
    advantage --> clipped
    
    clipped --> loss["PPO Loss"]
    loss --> update["Network Updates"]
    update --> actor
    update --> critic
```

Key features:

1. **Clipped Surrogate Objective**: Limits policy changes to prevent destructively large updates
2. **Multiple Epochs**: Performs multiple optimization steps on the same data
3. **Normalized Advantages**: Reduces variance in policy updates

The PPO loss function is:

```
L = min(r_t(θ) * A_t, clip(r_t(θ), 1-ε, 1+ε) * A_t)
```

Where:
- `r_t(θ)` is the ratio of new policy probability to old policy probability
- `A_t` is the advantage estimate
- `ε` is the clip parameter (typically 0.1 or 0.2)

Implementation details:

| Parameter | Description | Value |
|-----------|-------------|-------|
| Clip Parameter | Limits policy ratio | 0.2 |
| Value Function Coef | Weight for value loss | 0.5 |
| Entropy Coef | Weight for entropy bonus | 0.01 |
| Optimization Epochs | Number of passes over data | 4 |
| Mini-batch Size | Size of training batches | 64 |

Sources: Week5/

## Evolution Strategies (ES)

Evolution Strategies is a black-box optimization method that uses population-based learning instead of gradients.

```mermaid
graph TD
    init["Initialize Parameters θ"] --> noise["Generate Noise Vectors"]
    noise --> perturb["Create Perturbed Policies
    θ_i = θ + σ*ε_i"]
    perturb --> evaluate["Evaluate Each Policy"]
    evaluate --> rewards["Collect Rewards"]
    rewards --> update["Update Parameters
    θ = θ + α*(1/nσ)*Σ(R_i*ε_i)"]
    update --> noise
```

Key features:

1. **Parameter Perturbation**: Adds random noise to policy parameters
2. **Parallel Evaluation**: Tests multiple perturbed policies simultaneously
3. **Reward-Weighted Update**: Updates base policy based on perturbed policy performance

Implementation details:

| Component | Description |
|-----------|-------------|
| Policy Network | Simple neural network with perturbed weights |
| Noise Generation | Gaussian noise added to policy parameters |
| Parallel Workers | Multiple environments for evaluating perturbed policies |
| Update Rule | Reward-weighted average of noise vectors |

Sources: Week6/

## Model-Based Reinforcement Learning

Model-based RL learns a model of the environment's dynamics and uses it for planning or policy improvement.

```mermaid
graph TD
    subgraph "Model Learning"
        data["Collect Experience"] --> dynamics["Train Dynamics Model
        s_{t+1} = f(s_t, a_t)"]
        data --> reward_model["Train Reward Model
        r_t = g(s_t, a_t)"]
    end
    
    subgraph "Planning"
        dynamics --> simulate["Simulate Trajectories"]
        reward_model --> simulate
        simulate --> policy_update["Update Policy"]
    end
    
    subgraph "Model-Free RL Integration"
        policy_update --> hybrid["Hybrid Controller"]
        model_free["Model-Free Updates"] --> hybrid
    end
    
    hybrid --> data
```

Key components:

1. **Dynamics Model**: Predicts next state given current state and action
2. **Reward Model**: Predicts immediate reward
3. **Trajectory Simulation**: Uses learned models to simulate future outcomes
4. **Model-Free Integration**: Combines model-based planning with model-free updates

Implementation details:

| Component | Description |
|-----------|-------------|
| Dynamics Network | Neural network that predicts state transitions |
| Reward Network | Neural network that predicts rewards |
| Planning Algorithm | Uses learned models to optimize actions |
| Model-Free Component | Standard RL algorithm (e.g., DDPG) for policy updates |

Sources: Week7/

## Algorithm Comparison

This table summarizes the key characteristics of the implemented algorithms:

| Algorithm | Type | Sample Efficiency | Stability | Implementation Complexity | Application |
|-----------|------|-------------------|-----------|---------------------------|-------------|
| Q-Learning | Value-based, Model-free | Low | Medium | Low | Discrete state/action spaces (FrozenLake) |
| DQN | Value-based, Model-free | Medium | Medium | Medium | High-dimensional observations (Atari) |
| REINFORCE | Policy-based, Model-free | Very Low | Low | Low | Simple control tasks (CartPole) |
| A2C | Actor-Critic, Model-free | Medium | Medium | Medium | Control tasks (CartPole) |
| PPO | Actor-Critic, Model-free | Medium-High | High | Medium | Complex control tasks (BipedalWalker) |
| ES | Black-box, Model-free | Low | High | Low | Parallelizable tasks (LunarLander) |
| Model-Based | Model-based | High | Medium | High | Tasks with learnable dynamics (RoboschoolAnt) |

Sources: README.md

## Implementation Flow

The following diagram shows how the main algorithm implementations interact with their environments and the overall training process:

```mermaid
graph TD
    subgraph "Q-Learning Implementation"
        q_env["Environment (FrozenLake)"] --> q_state["State"]
        q_state --> q_table["Q-Table"]
        q_table --> q_action["Action Selection"]
        q_action --> q_env
        q_env --> q_reward["Reward"] 
        q_reward --> q_update["Q-Value Update"]
        q_update --> q_table
    end
    
    subgraph "DQN Implementation"
        dqn_env["Environment (Atari)"] --> dqn_state["State"]
        dqn_state --> dqn_preproc["Preprocessing"]
        dqn_preproc --> dqn_nn["DQN Network"]
        dqn_nn --> dqn_action["Action Selection"]
        dqn_action --> dqn_env
        dqn_env --> dqn_reward["Reward"]
        dqn_reward --> dqn_buffer["Replay Buffer"]
        dqn_state --> dqn_buffer
        dqn_action --> dqn_buffer
        dqn_buffer --> dqn_batch["Mini-batch Sampling"]
        dqn_batch --> dqn_loss["TD Loss Calculation"]
        dqn_loss --> dqn_update["Network Update"]
        dqn_update --> dqn_nn
    end
    
    subgraph "Policy Gradient Implementation"
        pg_env["Environment (CartPole)"] --> pg_state["State"]
        pg_state --> pg_policy["Policy Network"]
        pg_policy --> pg_action["Action Selection"]
        pg_action --> pg_env
        pg_env --> pg_reward["Reward"]
        pg_reward --> pg_return["Return Calculation"]
        pg_return --> pg_loss["Policy Gradient Loss"]
        pg_loss --> pg_update["Network Update"]
        pg_update --> pg_policy
    end
    
    subgraph "PPO Implementation"
        ppo_env["Environment (BipedalWalker)"] --> ppo_state["State"]
        ppo_state --> ppo_actor["Actor Network"]
        ppo_state --> ppo_critic["Critic Network"]
        ppo_actor --> ppo_action["Action Selection"]
        ppo_action --> ppo_env
        ppo_env --> ppo_reward["Reward"]
        ppo_reward --> ppo_adv["Advantage Calculation"]
        ppo_critic --> ppo_adv
        ppo_adv --> ppo_loss["PPO Loss"]
        ppo_loss --> ppo_update["Network Update"]
        ppo_update --> ppo_actor
        ppo_update --> ppo_critic
    end
```

Sources: Week2/frozenlake_Qlearning.ipynb, Week3/, Week4/, Week5/

## Learning Progression

The algorithms in this repository are organized in a progressive learning path, with each building on concepts from previous implementations:

```mermaid
graph LR
    q["Q-Learning
    - Tabular method
    - Discrete spaces"] --> dqn["DQN
    - Neural networks
    - Experience replay
    - Target networks"]
    
    dqn --> pg["Policy Gradients
    - Direct policy optimization
    - REINFORCE
    - A2C"]
    
    pg --> ppo["PPO
    - Proximal updates
    - Clipped objective
    - Multiple optimization epochs"]
    
    ppo --> es["Evolution Strategies
    - Population-based
    - Derivative-free
    - Parallelizable"]
    
    es --> mb["Model-Based RL
    - Environment modeling
    - Planning
    - Model-free integration"]
```

Each algorithm represents a significant advancement in reinforcement learning techniques, addressing limitations of previous approaches:

- **Q-Learning to DQN**: Extends tabular methods to high-dimensional spaces using neural networks
- **DQN to Policy Gradients**: From value-based to direct policy optimization
- **Policy Gradients to PPO**: Improves stability and sample efficiency
- **PPO to ES**: Alternative approach that scales well with parallelization
- **ES to Model-Based**: Incorporates environment modeling for improved sample efficiency

Sources: README.md

---

