<!-- source: DeepWiki mcp.deepwiki.com · repo Phoenix-Shen/ReinforcementLearning · page 4 Actor-Critic Methods · fetched 2026-12-07 -->

# Actor-Critic Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ActorCriticwithExperienceReplay(ACER)/acer-github/LICENSE.md](ActorCriticwithExperienceReplay(ACER)/acer-github/LICENSE.md)
- [ActorCriticwithExperienceReplay(ACER)/acer-github/README.md](ActorCriticwithExperienceReplay(ACER)/acer-github/README.md)
- [ActorCriticwithExperienceReplay(ACER)/acer-github/brain.py](ActorCriticwithExperienceReplay(ACER)/acer-github/brain.py)
- [ActorCriticwithExperienceReplay(ACER)/acer-github/ornstein_uhlenbeck.py](ActorCriticwithExperienceReplay(ACER)/acer-github/ornstein_uhlenbeck.py)
- [ActorCriticwithExperienceReplay(ACER)/acer-github/replay_memory.py](ActorCriticwithExperienceReplay(ACER)/acer-github/replay_memory.py)
- [ActorCriticwithExperienceReplay(ACER)/readme.md](ActorCriticwithExperienceReplay(ACER)/readme.md)
- [ProximalPolicyOptimization(PPO)/lossBipedalWalker-v3.png](ProximalPolicyOptimization(PPO)/lossBipedalWalker-v3.png)
- [ProximalPolicyOptimization(PPO)/readme.md](ProximalPolicyOptimization(PPO)/readme.md)
- [readme.md](readme.md)

</details>



Actor-Critic methods represent a hybrid approach in reinforcement learning that combines elements from both policy-based and value-based methods. This page covers the Actor-Critic methods implemented in the repository, including basic Actor-Critic (AC), Advantage Actor-Critic (A2C), Actor-Critic with Experience Replay (ACER), Deep Deterministic Policy Gradient (DDPG), Twin Delayed DDPG (TD3), and Soft Actor-Critic (SAC). For information about Policy Gradient methods, see [Policy-Based Methods](#3).

## Core Concept of Actor-Critic

Actor-Critic methods feature two main components:
1. An **Actor** that learns the policy function π(a|s) - determining which actions to take
2. A **Critic** that learns the value function (either Q-value or state-value) - evaluating those actions

This dual architecture allows for policy improvement guided by value estimation, combining the advantages of both policy-based and value-based methods.

```mermaid
flowchart TD
    subgraph "Actor-Critic Architecture"
        Environment["Environment"]
        Actor["Actor Network\nπ(a|s;θ)"]
        Critic["Critic Network\nQ(s,a;w) or V(s;w)"]
        
        Environment -- "State s" --> Actor
        Environment -- "State s" --> Critic
        Actor -- "Action a" --> Environment
        Environment -- "Reward r\nNext state s'" --> Critic
        Critic -- "TD Error\nor Advantage" --> Actor
    end
```

Sources: [readme.md:563-570](). 

## Actor-Critic Methods vs Other Approaches

Actor-Critic methods bridge the gap between value-based methods (like DQN) and policy-based methods (like Policy Gradient).

| Approach | Primary Component | Update Method | Action Selection | Continuous Actions |
|----------|-------------------|---------------|------------------|-------------------|
| Value-Based | Value Function | TD Error | ε-greedy or argmax | Challenging |
| Policy-Based | Policy Function | REINFORCE | Stochastic sampling | Natural |
| Actor-Critic | Both Policy and Value | Policy Gradient with Value Baseline | Guided by both | Natural |

The key advantage of Actor-Critic methods is that they can provide lower variance policy updates than pure policy gradient methods while remaining sample-efficient when combined with techniques like experience replay.

Sources: [readme.md:563-570](), [readme.md:30-40]().

## Basic Actor-Critic (AC)

The basic Actor-Critic algorithm uses TD learning to update the critic and policy gradients to update the actor.

```mermaid
flowchart LR
    subgraph "Basic Actor-Critic Learning Process"
        direction LR
        A["Observe state s"] --> B["Select action a\nusing Actor π(a|s;θ)"]
        B --> C["Execute action a\nGet reward r, new state s'"]
        C --> D["Compute TD Error\nδ = r + γV(s';w) - V(s;w)"]
        D --> E["Update Critic\nw ← w + α·δ·∇wV(s;w)"]
        E --> F["Update Actor\nθ ← θ + β·δ·∇θlogπ(a|s;θ)"]
        F --> G["Set s ← s'"]
        G --> |"Loop"| A
    end
```

In this implementation, the critic learns to estimate the value function while the actor updates its policy based on the TD error from the critic. Unlike pure policy gradient methods, AC doesn't need to complete full episodes to update the policy.

Sources: [readme.md:563-570]().

## Advantage Actor-Critic (A2C)

A2C enhances the basic AC algorithm by using the advantage function instead of just the TD error to guide policy updates.

```mermaid
flowchart TD
    subgraph "A2C Components"
        Actor["Actor Network\nπ(a|s;θ)"]
        Critic["Critic Network\nV(s;w)"]
        Advantage["Advantage Calculator\nA(s,a) = Q(s,a) - V(s)"]
        
        Actor --> |"Policy Loss"| PolicyUpdate["Policy Update"]
        Critic --> |"Value Estimate"| Advantage
        Advantage --> |"Advantage Value"| PolicyUpdate
        Critic --> |"Value Loss"| ValueUpdate["Value Update"]
    end
```

The advantage function A(s,a) = Q(s,a) - V(s) measures how much better taking a specific action is compared to the average action in that state. By using the advantage function, A2C reduces variance in policy updates while maintaining an unbiased policy gradient estimate.

Sources: [readme.md:30-31](), [readme.md:563-564]().

## Actor-Critic with Experience Replay (ACER)

ACER extends Actor-Critic methods to an off-policy setting by incorporating experience replay, allowing for more sample-efficient learning.

```mermaid
flowchart TD
    subgraph "ACER Architecture"
        Actor["Actor Network\nπ(a|s;θ)"]
        Critic["Critic Network\nQ(s,a;w)"]
        ExpReplay["Experience Replay Buffer"]
        ImSampling["Importance Sampling\nρ = π(a|s)/μ(a|s)"]
        TruncImRatio["Truncated Importance Ratio\nmin(c, ρ)"]
        RetraceLoss["Retrace Q-value Estimation"]
        TrustRegion["Trust Region Update"]
        
        Environment --> |"Experiences\n(s,a,r,s')"| ExpReplay
        ExpReplay --> |"Batch Samples"| ImSampling
        ImSampling --> TruncImRatio
        TruncImRatio --> RetraceLoss
        RetraceLoss --> |"Q-value Targets"| Critic
        Critic --> |"Action-values"| Actor
        Actor --> |"Policy Update"| TrustRegion
        TrustRegion --> Actor
    end
```

ACER introduces several important techniques:
1. **Truncated importance sampling** to handle off-policy learning with less variance
2. **Retrace Q-value estimation** for more efficient learning 
3. **Efficient trust region policy optimization** to control policy updates

The code structure in ACER includes:
- **ActorCritic** base class with parameter/gradient copying functionality
- **DiscreteActorCritic** and **ContinuousActorCritic** implementations for different action spaces
- **Brain** class that centralizes these networks
- **ReplayBuffer** for storing and sampling transitions

Sources: [ActorCriticwithExperienceReplay(ACER)/readme.md:1-26](), [ActorCriticwithExperienceReplay(ACER)/acer-github/brain.py:8-182](), [ActorCriticwithExperienceReplay(ACER)/acer-github/replay_memory.py:10-99]().

## Deep Deterministic Policy Gradient (DDPG)

DDPG is an Actor-Critic algorithm specifically designed for continuous action spaces, combining ideas from DQN and deterministic policy gradients.

```mermaid
flowchart LR
    subgraph "DDPG Architecture"
        direction LR
        State["State s"] --> Actor["Actor μ(s;θ)"]
        State --> Critic["Critic Q(s,a;w)"]
        Actor --> |"Action a"| Critic
        Critic --> |"∇aQ(s,a;w)|a=μ(s;θ)"| ActorGrad["∇θμ(s;θ)·∇aQ(s,a;w)|a=μ(s;θ)"]
        ActorGrad --> ActorUpdate["Actor Update"]
        
        TargetActor["Target Actor μ'(s;θ')"]
        TargetCritic["Target Critic Q'(s,a;w')"]
        State --> |"Next State s'"| TargetActor
        TargetActor --> |"Next Action a'"| TargetCritic
        TargetCritic --> |"y = r + γQ'(s',a';w')"| CriticTarget["Critic Target"]
        CriticTarget --> |"(y - Q(s,a;w))²"| CriticUpdate["Critic Update"]
        
        SoftUpdate1["Soft Update\nθ' ← τθ' + (1-τ)θ"]
        SoftUpdate2["Soft Update\nw' ← τw' + (1-τ)w"]
        ActorUpdate --> SoftUpdate1 --> TargetActor
        CriticUpdate --> SoftUpdate2 --> TargetCritic
    end
```

Key features of DDPG:
1. **Deterministic policy** that directly outputs the action: a = μ(s;θ)
2. **Experience replay** for sample efficiency
3. **Target networks** for stability in learning
4. **Soft updates** to slowly track the learned networks
5. **Exploration noise** (often Ornstein-Uhlenbeck process) added to the deterministic policy during training

Sources: [readme.md:34](), [ActorCriticwithExperienceReplay(ACER)/acer-github/ornstein_uhlenbeck.py:4-27]().

## Twin Delayed DDPG (TD3)

TD3 addresses several issues with DDPG, particularly the overestimation bias in Q-value estimation.

```mermaid
flowchart LR
    subgraph "TD3 Architecture"
        direction LR
        
        Actor["Actor μ(s;θ)"]
        Critic1["Critic 1 Q1(s,a;w1)"]
        Critic2["Critic 2 Q2(s,a;w2)"]
        
        TargetActor["Target Actor μ'(s;θ')"]
        TargetCritic1["Target Critic 1 Q1'(s,a;w1')"]
        TargetCritic2["Target Critic 2 Q2'(s,a;w2')"]
        
        State --> Actor
        State --> Critic1
        State --> Critic2
        Actor --> |"Action a"| Critic1
        Actor --> |"Action a"| Critic2
        
        NextState["Next State s'"] --> TargetActor
        TargetActor --> |"Next Action a'\n+ Noise"| TargetCritic1
        TargetActor --> |"Next Action a'\n+ Noise"| TargetCritic2
        
        TargetCritic1 --> Min["min(Q1',Q2')"]
        TargetCritic2 --> Min
        Min --> |"y = r + γ·min(Q1',Q2')"| Target["Target Q-value"]
        
        Target --> |"Update Critic 1"| Critic1
        Target --> |"Update Critic 2"| Critic2
        
        DelayedUpdate["Delayed Policy Update\n(Every d steps)"]
        Critic1 --> |"Policy Gradient"| DelayedUpdate
        DelayedUpdate --> Actor
        
        SoftUpdate["Soft Target Updates"]
        Actor --> SoftUpdate --> TargetActor
        Critic1 --> SoftUpdate --> TargetCritic1
        Critic2 --> SoftUpdate --> TargetCritic2
    end
```

TD3 introduces three key innovations:
1. **Twin critics** to reduce overestimation bias by taking the minimum Q-value
2. **Delayed policy updates** to reduce variance by updating the policy less frequently than the critics
3. **Target policy smoothing** by adding noise to the target actions

Optional components include Prioritized Experience Replay (PER) and Hindsight Experience Replay (HER) for improved performance in specific scenarios.

Sources: [readme.md:35]().

## Soft Actor-Critic (SAC)

SAC is an off-policy Actor-Critic algorithm that maximizes both expected return and entropy, encouraging exploration while optimizing performance.

```mermaid
flowchart TD
    subgraph "SAC Architecture"
        State["State s"] --> PolicyNetwork["Policy Network\nπ(a|s;φ)"]
        State --> QNetwork1["Q-Network 1\nQ1(s,a;θ1)"]
        State --> QNetwork2["Q-Network 2\nQ2(s,a;θ2)"]
        State --> ValueNetwork["Value Network\nV(s;ψ)"]
        
        PolicyNetwork --> |"Sample action a"| QNetwork1
        PolicyNetwork --> |"Sample action a"| QNetwork2
        
        QNetwork1 --> MinQ["min(Q1,Q2)"]
        QNetwork2 --> MinQ
        
        PolicyNetwork --> |"Entropy\nH(π(·|s))"| EntropyTerm["α·H(π(·|s))"]
        MinQ --> |"Q-value"| AdvantageCalc["A(s,a) = Q(s,a) - V(s)"]
        ValueNetwork --> |"Baseline"| AdvantageCalc
        
        EntropyTerm --> PolicyLoss["Policy Loss"]
        AdvantageCalc --> PolicyLoss
        
        PolicyLoss --> UpdatePolicy["Update Policy"]
        
        TargetValueNetwork["Target Value Network\nV'(s;ψ')"]
        MinQ --> |"Soft Value\nV(s) = Ea~π[Q(s,a) - αlogπ(a|s)]"| UpdateValue["Update Value Network"]
        EntropyTerm --> UpdateValue
        UpdateValue --> |"Soft Update"| TargetValueNetwork
        
        NextState["Next State s'"] --> TargetValueNetwork
        TargetValueNetwork --> |"y = r + γV'(s')"| QTargets["Q-Network Targets"]
        QTargets --> UpdateQ["Update Q-Networks"]
    end
```

Key features of SAC:
1. **Maximum entropy** framework that balances exploitation and exploration
2. **Twin Q-networks** to mitigate overestimation bias (similar to TD3)
3. **Automatic temperature adjustment** for the entropy term
4. **Reparameterization trick** for efficient gradient computation
5. **Optional PER** for prioritized sampling from the replay buffer

Sources: [readme.md:33]().

## Code Structure of Actor-Critic Implementations

The repository implements Actor-Critic methods with a modular architecture that separates the actor and critic components while allowing them to interact.

```mermaid
classDiagram
    class ActorCritic {
        +forward(states)
        +copy_parameters_from(source, decay)
        +copy_gradients_from(source)
    }
    
    class DiscreteActorCritic {
        -input_layer
        -hidden_layer
        -action_layer
        -action_value_layer
        +forward(states)
    }
    
    class ContinuousActorCritic {
        -policy_input_layer
        -policy_hidden_layer
        -policy_mean_layer
        -policy_logsd
        -value_layer
        -sdn_state_input_layer
        -sdn_action_input_layer
        -sdn_hidden_layer
        -sdn_advantage_layer
        +forward(states, actions)
        -sdn_forward(states, actions)
    }
    
    class Brain {
        +actor_critic
        +average_actor_critic
    }
    
    class ReplayBuffer {
        -episodes
        +add(transition)
        +sample(batch_size, window_length)
        +extend(transition)
    }
    
    ActorCritic <|-- DiscreteActorCritic
    ActorCritic <|-- ContinuousActorCritic
    Brain *-- ActorCritic
    Brain --> ReplayBuffer
```

The Actor-Critic implementations follow these general principles:
1. Base `ActorCritic` class defines common functionality
2. Specialized implementations for discrete and continuous action spaces
3. Centralized `Brain` class to manage the networks
4. Experience replay functionality through the `ReplayBuffer` class
5. On-policy algorithms (AC, A2C) don't use replay buffers
6. Off-policy algorithms (ACER, DDPG, TD3, SAC) leverage experience replay

Sources: [ActorCriticwithExperienceReplay(ACER)/acer-github/brain.py:8-182](), [ActorCriticwithExperienceReplay(ACER)/acer-github/replay_memory.py:10-99]().

## Actor-Critic Variants: Key Differences

The various Actor-Critic methods in the repository differ in several key aspects:

| Algorithm | Policy Type | Action Space | Off-policy | Key Features |
|-----------|-------------|--------------|------------|--------------|
| AC/A2C | Stochastic | Discrete/Continuous | No | Basic advantage actor-critic |
| ACER | Stochastic | Discrete/Continuous | Yes | Truncated importance sampling, Retrace Q-estimation |
| DDPG | Deterministic | Continuous | Yes | Target networks, exploration noise |
| TD3 | Deterministic | Continuous | Yes | Twin critics, delayed policy updates, target policy smoothing |
| SAC | Stochastic | Continuous | Yes | Maximum entropy, twin critics, temperature tuning |

These variations allow the algorithms to be applied to different types of problems, with trade-offs in terms of sample efficiency, stability, and exploration capabilities.

Sources: [readme.md:30-35](), [ActorCriticwithExperienceReplay(ACER)/readme.md:1-26]().

## Actor-Critic Methods Across Learning Tasks

Actor-Critic methods offer unique benefits for different types of reinforcement learning tasks:

- **Tasks with discrete action spaces**: A2C and ACER work well, with ACER providing better sample efficiency through experience replay
- **Tasks with continuous action spaces**: DDPG, TD3, and SAC excel, with SAC generally offering better exploration through its entropy maximization
- **Tasks requiring exploration**: SAC's entropy maximization framework provides natural exploration
- **Sample-limited scenarios**: Off-policy methods (ACER, DDPG, TD3, SAC) allow reuse of experience through replay buffers
- **Unstable problems**: TD3 and SAC's twin critic approach helps mitigate instability from overestimation bias

The repository provides implementations for all these variants, allowing users to select the most appropriate algorithm for their specific tasks.

Sources: [readme.md:30-35](), [ActorCriticwithExperienceReplay(ACER)/readme.md:43-48]().

---

