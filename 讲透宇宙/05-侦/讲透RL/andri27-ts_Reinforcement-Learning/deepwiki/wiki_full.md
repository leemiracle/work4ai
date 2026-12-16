# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/logo6.png](images/logo6.png)

</details>



This document provides a comprehensive introduction to the Deep Reinforcement Learning repository, a structured 60-day learning challenge designed to explore the combination of neural networks and reinforcement learning. The repository serves as both an educational resource and a collection of algorithm implementations in Python and PyTorch.

The material is organized as a progressive 8-week learning path, covering fundamentals of reinforcement learning through advanced concepts, with practical implementations for each algorithm family.

## Purpose and Scope

The repository aims to provide:

1. A structured learning path for reinforcement learning concepts
2. Implementations of key RL algorithms in PyTorch 
3. Practical examples applied to OpenAI Gym environments
4. A combination of theoretical resources and coding exercises

This repository focuses on deep reinforcement learning methods, including both model-free approaches (like DQN, Policy Gradients, and Evolution Strategies) and model-based methods.

Sources: [README.md:1-37]()

## Repository Structure

The repository is organized into weekly modules, each focusing on specific aspects of reinforcement learning:

```mermaid
flowchart TD
    subgraph "Repository Structure"
        direction TB
        repo["60_Days_RL_Challenge"] --> weekly_modules["Weekly Modules"]
        repo --> resources["Resources"]
        
        weekly_modules --> w1["Week1: Introduction"]
        weekly_modules --> w2["Week2: RL Basics"]
        weekly_modules --> w3["Week3: DQN"]
        weekly_modules --> w4["Week4: Policy Gradients"]
        weekly_modules --> w5["Week5: Advanced PG"]
        weekly_modules --> w6["Week6: Evolution Strategies"]
        weekly_modules --> w7["Week7: Model-Based RL"]
        weekly_modules --> w8["Week8: Advanced Concepts"]
        
        w2 --> qlearning["Q-learning Implementation"]
        w3 --> dqn_impl["DQN Implementation"]
        w4 --> pg_impl["REINFORCE & A2C Implementation"]
        w5 --> ppo_impl["PPO Implementation"]
        w6 --> es_impl["ES Implementation"]
        w7 --> mb_impl["Model-Based Implementation"]
        
        resources --> lectures["Lectures (YouTube)"]
        resources --> papers["Research Papers"]
        resources --> additional["Additional Resources"]
    end
```

Each weekly module typically includes:
- Theoretical resources (lectures, papers, articles)
- Code implementations
- Practical projects tied to OpenAI Gym environments
- References to additional learning materials

Sources: [README.md:77-88](), [README.md:90-137]()

## Learning Path and Course Progression

The course follows a logical progression from fundamental concepts to advanced techniques:

```mermaid
flowchart LR
    subgraph "Learning Path"
        direction LR
        
        fundamentals["Fundamentals"] --> value["Value-based Methods"] --> policy["Policy-based Methods"] --> advanced["Advanced Methods"] --> special["Specialized Approaches"]
        
        subgraph "Week 1-2"
            fundamentals --> mdp["MDP"]
            fundamentals --> dp["Dynamic Programming"]
        end
        
        subgraph "Week 3"
            value --> qlearning["Q-learning"]
            value --> dqn["DQN"]
            value --> dqn_variants["DQN Variants"]
        end
        
        subgraph "Week 4"
            policy --> reinforce["REINFORCE"]
            policy --> a2c["A2C"]
        end
        
        subgraph "Week 5"
            advanced --> ppo["PPO"]
        end
        
        subgraph "Week 6-7"
            special --> es["Evolution Strategies"]
            special --> modelbased["Model-Based"]
        end
        
        subgraph "Week 8"
            special --> meta["Meta-learning"]
            special --> multiagent["Multi-agent"]
        end
    end
```

The progression is designed to build upon previous concepts, with each week introducing new algorithms and techniques that extend or enhance those learned previously.

Sources: [README.md:91-137]()

## Algorithm Taxonomy

The repository covers three major families of reinforcement learning algorithms:

```mermaid
flowchart TD
    subgraph "Algorithm Taxonomy"
        rl["Reinforcement Learning"] --> modelfree["Model-Free Methods"]
        rl --> modelbased["Model-Based Methods"]
        
        modelfree --> valuebased["Value-Based Methods"]
        modelfree --> policybased["Policy-Based Methods"]
        modelfree --> evolution["Evolution Strategies"]
        
        valuebased --> qlearning["Q-Learning (Week 2)"]
        qlearning --> dqn["Deep Q-Network (Week 3)"]
        dqn --> variants["DQN Variants:
        - Double DQN
        - Dueling Networks
        - Noisy Nets
        - Multi-step Learning"]
        
        policybased --> reinforce["REINFORCE (Week 4)"]
        policybased --> actorcritic["Actor-Critic Methods"]
        actorcritic --> a2c["A2C (Week 4)"]
        actorcritic --> ppo["PPO (Week 5)"]
        
        modelbased --> mbrl["Model Learning + Planning (Week 7)"]
    end
```

### Value-Based Methods
These methods learn a value function that predicts the expected return of being in a state and taking an action. Implementations include:
- Tabular Q-learning (Week 2)
- Deep Q-Network (DQN) and variants (Week 3)

### Policy-Based Methods
These methods directly optimize the policy without necessarily using a value function. Implementations include:
- REINFORCE (Week 4)
- Advantage Actor-Critic (A2C) (Week 4)
- Proximal Policy Optimization (PPO) (Week 5)

### Evolution Strategies
These are derivative-free black-box optimization algorithms that optimize policy parameters directly. Implemented in Week 6.

### Model-Based Methods
These methods learn a model of the environment and use planning algorithms. Implemented in Week 7.

Sources: [README.md:152-170](), [README.md:173-197](), [README.md:205-226](), [README.md:249-268](), [README.md:298-317](), [README.md:339-362]()

## Common Implementation Architecture

Despite the diversity of algorithms, implementations in the repository follow a common architectural pattern:

```mermaid
graph TD
    subgraph "Common Implementation Architecture"
        direction TB
        
        agent["Agent"] --> policy["Policy/Value Function"]
        agent --> environment["Environment"]
        environment --> observation["State/Observation"]
        observation --> agent
        agent --> action["Action"]
        action --> environment
        environment --> reward["Reward"]
        reward --> agent
        
        agent --> buffer["Memory/Experience Buffer"]
        buffer --> learning["Learning Algorithm"]
        learning --> policy
        
        policy --> neuralnet["Neural Network Implementation"]
    end
```

This architecture represents the core reinforcement learning loop:
1. **Agent** receives an observation from the environment
2. Agent uses its policy to select an action
3. Environment transitions to a new state and provides reward
4. Agent stores experience and updates its policy/value function

The specific components vary by algorithm but follow this general pattern.

Sources: [README.md:140-141](), [README.md:178-187]()

## Weekly Projects and Environments

Each week focuses on implementing a specific algorithm and applying it to a suitable environment:

| Week | Algorithm | Environment | Implementation Folder |
|------|-----------|-------------|------------------------|
| 2 | Q-learning | FrozenLake | Week2/ |
| 3 | DQN & Variants | Atari Pong | Week3/ | 
| 4 | REINFORCE & A2C | CartPole | Week4/ |
| 5 | PPO | BipedalWalker | Week5/ |
| 6 | Evolution Strategies | LunarLander | Week6/ |
| 7 | Model-Based RL | RoboschoolAnt | Week7/ |

Sources: [README.md:140-143](), [README.md:175-179](), [README.md:230-233](), [README.md:272-277](), [README.md:316-322](), [README.md:370-374]()

## Implementation Details by Algorithm

### Week 2: Q-learning (Tabular)

The first algorithm implementation is tabular Q-learning applied to the FrozenLake environment:

```mermaid
graph LR
    subgraph "Q-learning Implementation"
        direction LR
        state["State"] --> qtable["Q-Table"]
        qtable --> action["Action Selection"]
        action --> env["FrozenLake Environment"]
        env --> next_state["Next State"]
        env --> reward["Reward"]
        next_state --> update["Q-Value Update"]
        reward --> update
        update --> qtable
    end
```

This implementation demonstrates:
- Tabular representation of the Q-function
- Epsilon-greedy policy for exploration
- Q-value updates using the Bellman equation

Sources: [README.md:142-143]()

### Week 3: Deep Q-Network (DQN)

The DQN implementation and its variants are applied to Atari Pong:

```mermaid
graph TD
    subgraph "DQN Implementation"
        direction TB
        
        state["Preprocessed State"] --> cnn["Convolutional Neural Network"]
        cnn --> qvalues["Q-Values"]
        qvalues --> action["Action Selection"]
        action --> env["Atari Environment"]
        env --> next_state["Next State"]
        env --> reward["Reward"]
        
        next_state --> preprocessor["State Preprocessor"]
        preprocessor --> memory["Replay Buffer"]
        reward --> memory
        state --> memory
        action --> memory
        
        memory --> batch["Experience Batch"]
        batch --> loss["Loss Calculation"]
        loss --> optimizer["Optimizer"]
        optimizer --> cnn
        
        dqn_variants["DQN Variants:
        - Double DQN
        - Dueling Networks
        - Noisy Nets
        - Multi-step Learning"]
    end
```

Key components in the DQN implementation:
- Convolutional neural network for Q-function approximation
- Replay buffer for experience storage
- Target network for stable learning
- Various extensions to improve performance

Sources: [README.md:176-179](), [README.md:184-197]()

### Week 4: Policy Gradient Methods (REINFORCE & A2C)

The policy gradient implementations are applied to the CartPole environment:

```mermaid
graph TD
    subgraph "Policy Gradient Implementation"
        direction TB
        
        subgraph "REINFORCE"
            state_r["State"] --> policy_r["Policy Network"]
            policy_r --> action_r["Action"]
            action_r --> env_r["CartPole Environment"]
            env_r --> next_state_r["Next State"]
            env_r --> reward_r["Reward"]
            reward_r --> return_r["Return Calculation"]
            return_r --> pg_loss["Policy Gradient Loss"]
            pg_loss --> optimizer_r["Optimizer"]
            optimizer_r --> policy_r
        end
        
        subgraph "A2C"
            state_a["State"] --> policy_a["Policy Network"]
            state_a --> value_a["Value Network"]
            policy_a --> action_a["Action"]
            action_a --> env_a["CartPole Environment"]
            env_a --> next_state_a["Next State"]
            env_a --> reward_a["Reward"]
            reward_a --> advantage["Advantage Calculation"]
            value_a --> advantage
            advantage --> actor_loss["Actor Loss"]
            advantage --> critic_loss["Critic Loss"]
            actor_loss --> optimizer_a["Actor Optimizer"]
            critic_loss --> optimizer_v["Critic Optimizer"]
            optimizer_a --> policy_a
            optimizer_v --> value_a
        end
    end
```

These implementations demonstrate:
- REINFORCE: Monte Carlo policy gradient
- A2C: Actor-Critic architecture with advantage function
- Variance reduction techniques

Sources: [README.md:232-233](), [README.md:239-241]()

### Week 5: Proximal Policy Optimization (PPO)

The PPO implementation is applied to the BipedalWalker environment:

```mermaid
graph TD
    subgraph "PPO Implementation"
        direction TB
        
        state["State"] --> actor["Actor Network"]
        state --> critic["Critic Network"]
        actor --> action_dist["Action Distribution"]
        action_dist --> action["Action Sampling"]
        action --> env["BipedalWalker Environment"]
        env --> next_state["Next State"]
        env --> reward["Reward"]
        
        next_state --> rollout["Rollout Buffer"]
        reward --> rollout
        state --> rollout
        action --> rollout
        action_dist --> rollout
        
        rollout --> advantage["Advantage Calculation"]
        critic --> advantage
        
        rollout --> clip_objective["Clipped Surrogate Objective"]
        advantage --> clip_objective
        clip_objective --> actor_optimizer["Actor Optimizer"]
        advantage --> value_loss["Value Loss"]
        value_loss --> critic_optimizer["Critic Optimizer"]
        
        actor_optimizer --> actor
        critic_optimizer --> critic
    end
```

Key features of the PPO implementation:
- Clipped surrogate objective for stable updates
- Actor-Critic architecture
- Rollout buffer for trajectory collection
- Trust region approach to policy updates

Sources: [README.md:275-277](), [README.md:286-287]()

### Week 6: Evolution Strategies (ES)

The Evolution Strategies implementation is applied to the LunarLander environment:

```mermaid
graph TD
    subgraph "Evolution Strategies Implementation"
        direction TB
        
        init["Initialize Population"] --> evaluate["Evaluate Individuals"]
        evaluate --> fitness["Fitness Calculation"]
        fitness --> selection["Selection"]
        selection --> noise["Noise Generation"]
        noise --> update["Parameter Update"]
        update --> evaluate
        
        state["State"] --> policy["Policy Network"]
        policy --> action["Action"]
        action --> env["LunarLander Environment"]
        env --> next_state["Next State"]
        env --> reward["Reward"]
        reward --> total_reward["Total Episode Reward"]
        total_reward --> fitness
    end
```

Key aspects of the ES implementation:
- Population-based approach without gradients
- Parameter perturbation with random noise
- Fitness evaluation based on total rewards
- Parallel implementation for scalability

Sources: [README.md:318-322](), [README.md:330-331]()

### Week 7: Model-Based Reinforcement Learning

The Model-Based RL implementation is applied to the RoboschoolAnt environment:

```mermaid
graph TD
    subgraph "Model-Based RL Implementation"
        direction TB
        
        state["State"] --> dynamics["Dynamics Model"]
        state --> action["Action Selection"]
        action --> dynamics
        dynamics --> pred_next["Predicted Next State"]
        state --> reward_model["Reward Model"]
        action --> reward_model
        reward_model --> pred_reward["Predicted Reward"]
        
        pred_next --> planning["Planning Algorithm"]
        pred_reward --> planning
        planning --> policy["Policy"]
        policy --> action
        
        action --> env["RoboschoolAnt Environment"]
        env --> real_next["Actual Next State"]
        env --> real_reward["Actual Reward"]
        
        real_next --> model_update["Model Update"]
        real_reward --> model_update
        model_update --> dynamics
        model_update --> reward_model
    end
```

Key features of the Model-Based implementation:
- Learning environment dynamics and reward models
- Planning using learned models
- Combining model-based and model-free approaches
- Sample efficiency improvements

Sources: [README.md:372-374](), [README.md:381-383]()

## Resources and Prerequisites

The repository includes a rich collection of resources for learning:

### Prerequisites
- Basic knowledge of Python and PyTorch
- Foundational understanding of machine learning concepts
- Familiarity with neural networks (MLP, CNN, RNN)

### Included Resources
- Video lectures from DeepMind and UC Berkeley
- Research papers for each algorithm
- Additional reading materials and references
- Code implementations with comments

Sources: [README.md:39-42](), [README.md:99-104](), [README.md:147-149](), [README.md:198-201](), [README.md:242-245](), [README.md:289-293](), [README.md:332-334](), [README.md:385-387](), [README.md:423-431](), [README.md:442-450]()

## Conclusion

This repository provides a structured approach to learning deep reinforcement learning, from foundational concepts to state-of-the-art algorithms. By combining theoretical resources with practical implementations, it offers a comprehensive path for mastering both the theory and practice of reinforcement learning.

For more detailed information about specific topics, please refer to:
- Course Structure - see [Course Structure](#1.1)
- Reinforcement Learning Fundamentals - see [Reinforcement Learning Fundamentals](#1.2)
- Specific algorithms - see the appropriate sections under [Algorithms](#2)

Sources: [README.md:1-19](), [README.md:77-88]()

---

# Page: Course Structure

# Course Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/logo6.png](images/logo6.png)

</details>



This page outlines the 8-week progression of the Deep Reinforcement Learning repository, which is structured as a "60 Days RL Challenge". The course follows a pedagogical path from basic reinforcement learning concepts to advanced techniques, with each week building upon knowledge from previous weeks. For information about the specific algorithms implemented, see [Algorithms](#2).

## Overview

The course is designed as a progressive learning journey through reinforcement learning concepts and implementations. It combines theoretical learning from lectures and research papers with practical implementation exercises using Python and PyTorch. Each week focuses on a specific family of reinforcement learning algorithms and includes corresponding implementation projects with specific environments.

Sources: [README.md:71-88]()

## Weekly Structure

The 8-week curriculum follows a structured progression through reinforcement learning concepts, starting from foundational theory and gradually moving toward more advanced and specialized techniques.

```mermaid
flowchart TB
    subgraph "Course_Timeline"
        direction TB
        w1["Week 1: Introduction"] --> w2["Week 2: RL Basics & MDP"]
        w2 --> w3["Week 3: Value-based - DQN"]
        w3 --> w4["Week 4: Policy Gradient - REINFORCE & A2C"]
        w4 --> w5["Week 5: Advanced Policy Gradients - PPO"]
        w5 --> w6["Week 6: Evolution Strategies"]
        w6 --> w7["Week 7: Model-Based RL"]
        w7 --> w8["Week 8: Advanced Concepts & Projects"]
    end
```

Sources: [README.md:76-87](), [README.md:91-496]()

### Week 1: Introduction

An introduction to reinforcement learning concepts and motivation. This week focuses on understanding why reinforcement learning is an important learning method and gaining an overview of the field.

**Key Resources:**
- Introduction and course overview from CS294 (Berkeley)
- "Deep Reinforcement Learning: Pong from Pixels" by Karpathy
- "The learning machines" article on medium

Sources: [README.md:91-96]()

### Week 2: RL Basics - MDP, Dynamic Programming and Model-Free Control

Focuses on fundamental building blocks of reinforcement learning, including Markov Decision Processes (MDP), dynamic programming, and model-free methods.

**Key Topics:**
- Markov Decision Processes
- Policy iteration and value iteration
- Monte Carlo learning
- Temporal Difference learning
- SARSA and Q-learning

**Project:** Q-learning applied to the FrozenLake environment

Sources: [README.md:107-143]()

### Week 3: Value-Based Methods - DQN

This week covers value function approximation and deep Q-learning networks (DQN), introducing the use of neural networks in reinforcement learning.

**Key Topics:**
- Value function approximation
- Replay buffer
- DQN and its variants (Double DQN, Dueling Networks, etc.)
- Practical implementation tips

**Project:** DQN and variants applied to Atari Pong

Sources: [README.md:152-202]()

### Week 4: Policy Gradient Methods - REINFORCE & A2C

Introduces policy gradient methods, which directly optimize the policy rather than learning a value function.

**Key Topics:**
- Policy gradient theory
- REINFORCE algorithm
- Actor-critic methods
- Advantage calculations

**Project:** REINFORCE and A2C applied to CartPole environment

Sources: [README.md:205-246]()

### Week 5: Advanced Policy Gradients - PPO

Covers advanced policy gradient techniques, particularly Proximal Policy Optimization (PPO), addressing the stability and convergence issues of vanilla policy gradient methods.

**Key Topics:**
- Problems with vanilla policy gradients
- Policy performance bounds
- Monotonic improvement theory
- Trust Region Policy Optimization (TRPO)
- Proximal Policy Optimization (PPO)

**Project:** PPO applied to BipedalWalker environment

Sources: [README.md:249-294]()

### Week 6: Evolution Strategies and Genetic Algorithms

Explores derivative-free black-box optimization algorithms for reinforcement learning, which have been shown to achieve results comparable to traditional RL methods.

**Key Topics:**
- Introduction to evolution strategies
- Visual guide to evolution strategies
- Genetic algorithms

**Project:** Evolution Strategies applied to LunarLander environment

Sources: [README.md:297-334]()

### Week 7: Model-Based Reinforcement Learning

Focuses on model-based reinforcement learning, which learns the environment dynamics to plan future actions.

**Key Topics:**
- Overview of model-based RL
- Integrating learning and planning
- Global and local models
- Learning with local models and trust regions
- Models in latent space

**Project:** Model-Based RL applied to RoboschoolAnt

Sources: [README.md:337-388]()

### Week 8: Advanced Concepts and Project Of Your Choice

The final week covers advanced reinforcement learning concepts and allows students to work on a project of their choice.

**Key Topics:**
- Connection between inference and control
- Inverse reinforcement learning
- Exploration techniques
- Multi-task learning and transfer
- Meta-learning and parallelism

**Final Project Options:**
- Pommerman (Multiplayer)
- AI for Prosthetics Challenge
- Word Models
- Research projects
- Transfer learning

Sources: [README.md:391-437]()

## Projects and Environments

Each week includes practical implementation projects with specific environments, providing hands-on experience with the algorithms learned.

```mermaid
flowchart LR
    subgraph "Weekly_Projects"
        direction TB
        w2p["FrozenLake - Q-learning"] 
        w3p["Atari Pong - DQN"]
        w4p["CartPole - REINFORCE & A2C"]
        w5p["BipedalWalker - PPO"]
        w6p["LunarLander - Evolution Strategies"]
        w7p["RoboschoolAnt - Model-Based RL"]
    end

    subgraph "Environments"
        direction TB
        frozen["OpenAI Gym: FrozenLake"]
        atari["Atari Environments"]
        cart["OpenAI Gym: CartPole"]
        walker["OpenAI Gym: BipedalWalker"]
        lunar["OpenAI Gym: LunarLander"]
        ant["RoboschoolAnt"]
    end

    w2p --> frozen
    w3p --> atari
    w4p --> cart
    w5p --> walker
    w6p --> lunar
    w7p --> ant
```

Sources: [README.md:140-143](), [README.md:172-179](), [README.md:230-233](), [README.md:272-278](), [README.md:316-322](), [README.md:368-374]()

## Algorithm Taxonomy

The course covers a comprehensive range of reinforcement learning algorithms, organized into different families based on their approach to solving RL problems.

```mermaid
flowchart TD
    rl["Reinforcement Learning"] --> modelfree["Model-Free Methods"]
    rl --> modelbased["Model-Based Methods"]
    
    modelfree --> valuebased["Value-Based Methods"]
    modelfree --> policybased["Policy-Based Methods"]
    modelfree --> evolution["Evolution Strategies"]
    
    valuebased --> qlearning["Q-Learning (Week 2)"]
    qlearning --> dqn["Deep Q-Network (Week 3)"]
    dqn --> variants["DQN Variants:
    Double DQN
    Dueling Networks
    Noisy Nets
    Multi-step Learning"]
    
    policybased --> reinforce["REINFORCE (Week 4)"]
    policybased --> actorcritic["Actor-Critic Methods"]
    actorcritic --> a2c["A2C (Week 4)"]
    actorcritic --> ppo["PPO (Week 5)"]
    
    modelbased --> mbrl["Model Learning + Planning (Week 7)"]
```

Sources: [README.md:76-87](), [README.md:107-143](), [README.md:152-202](), [README.md:205-246](), [README.md:249-294](), [README.md:297-334](), [README.md:337-388]()

## Key Resources

The course leverages high-quality learning resources from both academic institutions and industry leaders in reinforcement learning:

### Primary Video Lectures
- David Silver's RL Course (DeepMind)
- Sergey Levine's Deep RL Course (UC Berkeley)

### Recommended Reading
- "Reinforcement Learning: An Introduction" by Sutton & Barto
- Research papers relevant to each algorithm (DQN, PPO, A2C, etc.)

### Implementation Framework
- Python with PyTorch
- OpenAI Gym environments
- Custom implementations of algorithms

Sources: [README.md:440-451]()

## Algorithm Implementation Framework

Each week's implementation follows a common framework while incorporating algorithm-specific components.

```mermaid
graph TB
    subgraph "General_Implementation_Structure"
        direction TB
        
        agent["Agent Class"] --> policy["Policy/Value Function"]
        agent --> environment["Environment Interface"]
        environment --> observation["State/Observation"]
        observation --> agent
        agent --> action["Action Selection"]
        action --> environment
        environment --> reward["Reward Processing"]
        reward --> agent
        
        agent --> buffer["Memory/Experience Buffer"]
        buffer --> learning["Learning Algorithm"]
        learning --> policy
        
        policy --> neuralnet["Neural Network Implementation (PyTorch)"]
    end
```

Sources: [README.md:140-143](), [README.md:172-179](), [README.md:230-233](), [README.md:272-278](), [README.md:316-322](), [README.md:368-374]()

## Week-Specific Implementations

The implementation details vary between weeks, with each algorithm requiring specific components and architectural patterns.

```mermaid
graph TD
    subgraph "Week_2_Q-learning"
        ql_state["State"] --> ql_table["Q-Table (tabular)"]
        ql_table --> ql_action["Action Selection"]
        ql_action --> ql_env["FrozenLake Environment"]
        ql_env --> ql_reward["Reward"]
        ql_reward --> ql_update["Q-Value Update"]
        ql_update --> ql_table
    end
    
    subgraph "Week_3_DQN"
        dqn_state["State"] --> dqn_nn["DQN Neural Network"]
        dqn_nn --> dqn_action["Action Selection"]
        dqn_action --> dqn_env["Atari Environment"]
        dqn_env --> dqn_reward["Reward"]
        dqn_reward --> dqn_buffer["Replay Buffer"]
        dqn_buffer --> dqn_loss["Loss Calculation"]
        dqn_loss --> dqn_nn
    end
    
    subgraph "Week_5_PPO"
        ppo_state["State"] --> ppo_actor["Actor Network"]
        ppo_state --> ppo_critic["Critic Network"]
        ppo_actor --> ppo_action["Action Selection"]
        ppo_action --> ppo_env["BipedalWalker Environment"]
        ppo_env --> ppo_reward["Reward"]
        ppo_reward --> ppo_adv["Advantage Calculation"]
        ppo_critic --> ppo_adv
        ppo_adv --> ppo_loss["Clipped PPO Loss"]
        ppo_loss --> ppo_actor
        ppo_loss --> ppo_critic
    end
```

Sources: [README.md:140-143](), [README.md:172-179](), [README.md:230-233](), [README.md:272-278]()

---

# Page: Reinforcement Learning Fundamentals

# Reinforcement Learning Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Week2/frozenlake_Qlearning.ipynb](Week2/frozenlake_Qlearning.ipynb)
- [Week2/img/Q_function.png](Week2/img/Q_function.png)
- [Week2/img/frozenlake_v0.png](Week2/img/frozenlake_v0.png)
- [Week2/img/short_diag.jpg](Week2/img/short_diag.jpg)
- [images/logo6.png](images/logo6.png)

</details>



This document provides an introduction to the basic concepts, terminology, and principles of Reinforcement Learning (RL) that form the foundation for all algorithms implemented in this repository. This covers the theoretical underpinnings of RL but does not delve into specific algorithm implementations, which are covered in their respective pages (see [Algorithms](#2) section).

## What is Reinforcement Learning?

Reinforcement Learning is a machine learning paradigm where an agent learns to make decisions by interacting with an environment. Unlike supervised learning (which learns from labeled examples) or unsupervised learning (which finds patterns in unlabeled data), reinforcement learning learns from the consequences of actions, receiving rewards or penalties.

The fundamental goal in RL is to find a strategy, or policy, that maximizes the cumulative reward over time.

```mermaid
flowchart LR
    subgraph "Machine Learning Paradigms"
        SL["Supervised Learning"]
        UL["Unsupervised Learning"]
        RL["Reinforcement Learning"]
    end
    
    SL --> |"Learns from"|labeled["Labeled examples"]
    UL --> |"Finds patterns in"|unlabeled["Unlabeled data"]
    RL --> |"Learns from"|consequences["Consequences of actions"]
```

Sources: README.md:4-16

## The Reinforcement Learning Framework

### Agent-Environment Interaction Loop

At the core of reinforcement learning is the agent-environment interaction loop:

```mermaid
flowchart LR
    Agent --> |"Action (a)"|Environment
    Environment --> |"State (s)"|Agent
    Environment --> |"Reward (r)"|Agent
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

1. The **agent** takes an **action** based on its current state
2. The **environment** responds with a new **state** and a **reward**
3. The agent uses this feedback to improve its policy for future actions
4. This cycle repeats, with the agent aiming to maximize cumulative rewards

This interaction loop forms the basis of all RL algorithms implemented in this repository, from basic Q-learning to advanced policy gradient methods.

Sources: README.md:76-101, Week2/frozenlake_Qlearning.ipynb:23-26

### Core Components

The core components of a reinforcement learning system are:

| Component | Description |
|-----------|-------------|
| **Agent** | The learner or decision-maker that interacts with the environment |
| **Environment** | The world in which the agent operates |
| **State (s)** | A representation of the current situation in the environment |
| **Action (a)** | The choices that the agent can make |
| **Reward (r)** | The feedback signal that indicates how well the agent is doing |
| **Policy (π)** | The strategy that the agent follows to decide actions |
| **Value Function** | Estimates how good is it to be in a given state (or take an action in a given state) |

Sources: README.md:108-137, Week2/frozenlake_Qlearning.ipynb:32-37

## Markov Decision Processes (MDPs)

Reinforcement learning problems are typically formalized using Markov Decision Processes (MDPs), which provide a mathematical framework for modeling decision-making situations where outcomes are partly random and partly under the control of the agent.

```mermaid
flowchart TD
    subgraph "Markov Decision Process (MDP)"
        S["States (S)"]
        A["Actions (A)"]
        T["Transition Probability\nP(s'|s,a)"]
        R["Reward Function\nR(s,a,s')"]
        gamma["Discount Factor (γ)"]
    end
    
    S --> MDP["Reinforcement Learning\nProblem"]
    A --> MDP
    T --> MDP
    R --> MDP
    gamma --> MDP
```

An MDP is defined by:
- A set of states **S**
- A set of actions **A**
- Transition probabilities **P(s'|s,a)** - the probability of transitioning to state s' when taking action a in state s
- Reward function **R(s,a,s')** - the reward received after transitioning to state s' from state s after taking action a
- Discount factor **γ** - a value between 0 and 1 that determines the importance of future rewards

MDPs are fundamental to understanding algorithms like Dynamic Programming, Q-learning, and Monte Carlo methods, which are covered in [RL Basics](#2.1) and [Q-Learning](#2.1).

Sources: README.md:119-126

## Value Functions and Policies

### Value Functions

Value functions estimate how good it is for an agent to be in a given state, or to take a specific action in a given state. There are two main types:

1. **State-Value Function V(s)**: The expected return when starting in state s and following policy π
2. **Action-Value Function Q(s,a)**: The expected return after taking action a in state s and following policy π

```mermaid
flowchart TB
    subgraph "Value Functions"
        direction LR
        
        V["State-Value Function\nV(s)"]
        Q["Action-Value Function\nQ(s,a)"]
    end
    
    V --> |"Estimates value of"|state["Being in state s"]
    Q --> |"Estimates value of"|action["Taking action a in state s"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

The Q-function in Q-learning (as implemented in the FrozenLake example) directly estimates the expected future reward for each state-action pair.

Sources: Week2/frozenlake_Qlearning.ipynb:111-119

### Policies

A policy (π) is the agent's strategy for choosing actions in each state. Policies can be:

1. **Deterministic**: π(s) = a (for each state s, there is a specific action a)
2. **Stochastic**: π(a|s) = P(a|s) (the probability of taking action a in state s)

In many algorithms, we define a policy based on the value function, such as:
- Greedy policy: Always choose the action with the highest value
- ε-greedy policy: Choose the best action most of the time, but occasionally explore by selecting a random action

```mermaid
flowchart TD
    subgraph "Policies"
        direction LR
        
        greedy["Greedy Policy"]
        egreedy["ε-greedy Policy"]
        softmax["Softmax Policy"]
    end
    
    greedy --> |"Always selects"|best["Action with highest Q-value"]
    egreedy --> |"With probability 1-ε"|best
    egreedy --> |"With probability ε"|random["Random action"]
    softmax --> |"Selects actions with"|probability["Probability proportional\nto their Q-values"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

The FrozenLake implementation in this repository demonstrates both greedy and ε-greedy policies for action selection.

Sources: Week2/frozenlake_Qlearning.ipynb:74-104

## Fundamental RL Algorithm Types

Reinforcement learning algorithms can be categorized in several ways:

```mermaid
flowchart TD
    RL["Reinforcement Learning Algorithms"]
    
    RL --> ModelBased["Model-Based Methods"]
    RL --> ModelFree["Model-Free Methods"]
    
    ModelFree --> ValueBased["Value-Based Methods"]
    ModelFree --> PolicyBased["Policy-Based Methods"]
    ModelFree --> ActorCritic["Actor-Critic Methods"]
    
    ValueBased --> DP["Dynamic Programming"]
    ValueBased --> MC["Monte Carlo Methods"]
    ValueBased --> TD["Temporal Difference\nLearning"]
    ValueBased --> DQN["Deep Q-Networks"]
    
    PolicyBased --> REINFORCE["REINFORCE"]
    PolicyBased --> PPO["Proximal Policy\nOptimization"]
    
    ActorCritic --> A2C["Advantage Actor-Critic"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

### Model-Based vs. Model-Free

- **Model-Based**: These methods build an explicit model of the environment's dynamics and use it to plan actions
- **Model-Free**: These methods learn directly from experience without building an explicit model of the environment

### Value-Based vs. Policy-Based

- **Value-Based**: Learn the value function and derive a policy from it (e.g., Q-learning)
- **Policy-Based**: Directly learn the policy (e.g., REINFORCE, PPO)
- **Actor-Critic**: Hybrid methods that learn both a value function and a policy (e.g., A2C)

The repository provides implementations of various algorithms across these categories, from basic Q-learning to advanced policy gradient methods like PPO.

Sources: README.md:77-87

## Core Learning Methods

### Dynamic Programming

Dynamic Programming methods solve the reinforcement learning problem by breaking it down into subproblems and solving them recursively. These methods require full knowledge of the environment's dynamics.

Key algorithms include:
- Policy Iteration
- Value Iteration

These are covered in the [RL Basics](#2) section of the repository.

Sources: README.md:123-126

### Monte Carlo Methods

Monte Carlo methods learn from complete episodes of experience without requiring knowledge of environment dynamics. They update value estimates based on the average returns observed from completed episodes.

Sources: README.md:127-131

### Temporal Difference Learning

Temporal Difference (TD) learning combines ideas from Dynamic Programming and Monte Carlo methods. TD methods learn from incomplete episodes by bootstrapping (updating estimates based partly on other estimates).

The Q-learning implementation for FrozenLake in this repository is a form of TD learning:

```
Q(s,a) ← Q(s,a) + α [r + γ max_a' Q(s',a') - Q(s,a)]
```

Where:
- α is the learning rate
- γ is the discount factor
- max_a' Q(s',a') is the maximum Q-value for the next state
- r is the immediate reward

Sources: Week2/frozenlake_Qlearning.ipynb:120-135

## Exploration vs. Exploitation

A fundamental challenge in reinforcement learning is the balance between exploration (trying new actions to find better strategies) and exploitation (using known good strategies).

```mermaid
flowchart LR
    subgraph "Exploration-Exploitation Tradeoff"
        explore["Exploration"] 
        exploit["Exploitation"]
    end
    
    explore --> |"Tries new actions to"|discover["Discover better strategies"]
    exploit --> |"Uses known actions to"|maximize["Maximize immediate reward"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Common strategies for balancing exploration and exploitation include:
- ε-greedy: Choose random actions with probability ε, and the best-known action with probability 1-ε
- Decaying ε-greedy: Decrease ε over time to shift from exploration to exploitation
- Softmax: Choose actions with probability proportional to their estimated values
- Upper Confidence Bound (UCB): Choose actions based on their estimated value plus an exploration bonus

The FrozenLake implementation in this repository uses a decaying ε-greedy strategy to balance exploration and exploitation.

Sources: Week2/frozenlake_Qlearning.ipynb:89-93, Week2/frozenlake_Qlearning.ipynb:191-196

## RL Implementation Architecture in This Repository

The repository implements a progressive approach to learning reinforcement learning, starting with basic concepts and algorithms and moving to more advanced methods. The implementation architecture follows a consistent pattern across different algorithms:

```mermaid
flowchart TD
    subgraph "Common RL Implementation Architecture"
        direction TB
        
        agent["Agent Class"] --> policy["Policy/Value Function"]
        agent --> env["Environment Interface"]
        env --> state["State/Observation"]
        state --> agent
        agent --> action["Action Selection"]
        action --> env
        env --> reward["Reward"]
        reward --> agent
        
        agent --> buffer["Memory/Experience Buffer\n(for some algorithms)"]
        buffer --> learning["Learning Algorithm"]
        learning --> policy
        
        policy --> nn["Neural Network\n(for Deep RL)"]
    end
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

This architecture shows how the different components interact in a reinforcement learning system and how they map to the code implementation in this repository. The specific implementations may vary across algorithms, but they all follow this general pattern.

Sources: README.md:102-106

## Algorithm Progression in the Repository

This repository follows a structured progression of reinforcement learning algorithms, from simple to complex:

```mermaid
flowchart LR
    tabular["Tabular Methods\n(Q-learning)"] --> dqn["Deep Q-Networks\n(DQN)"]
    dqn --> pg["Policy Gradient\n(REINFORCE, A2C)"]
    pg --> ppo["Advanced PG\n(PPO)"]
    ppo --> es["Evolution Strategies"]
    es --> mb["Model-Based RL"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

1. **Tabular Q-learning**: Implements basic Q-learning for discrete state spaces (FrozenLake environment)
2. **Deep Q-Networks (DQN)**: Extends Q-learning with neural networks for complex state spaces (Atari games)
3. **Policy Gradient Methods**: Directly optimize the policy (REINFORCE, A2C for CartPole)
4. **Advanced Policy Gradients**: Improved policy gradient methods (PPO for BipedalWalker)
5. **Evolution Strategies**: Alternative to traditional RL (ES for LunarLander)
6. **Model-Based RL**: Learning environment dynamics (for RoboschoolAnt)

Each algorithm builds on concepts from previous ones, creating a comprehensive understanding of reinforcement learning methods.

Sources: README.md:75-87, README.md:140-143

## Conclusion

Understanding these fundamental concepts of reinforcement learning provides the foundation for implementing and understanding the various algorithms in this repository. As you progress through the repository from basic Q-learning to advanced policy gradient methods and beyond, these core principles remain consistent even as the algorithms become more sophisticated.

For specific algorithm implementations and details, see the [Algorithms](#2) section, starting with [Q-Learning](#2.1).

---

# Page: Algorithms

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

# Page: Q-Learning

# Q-Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Week2/frozenlake_Qlearning.ipynb](Week2/frozenlake_Qlearning.ipynb)
- [Week2/img/Q_function.png](Week2/img/Q_function.png)
- [Week2/img/frozenlake_v0.png](Week2/img/frozenlake_v0.png)
- [Week2/img/short_diag.jpg](Week2/img/short_diag.jpg)

</details>



This document provides a detailed explanation of tabular Q-learning as implemented in this repository. It covers the algorithm's theoretical foundations, implementation details, and application to the FrozenLake environment. For information about deep Q-Networks (DQN), see [Deep Q-Networks (DQN)](#2.2).

## Overview of Q-Learning

Q-Learning is a model-free, off-policy reinforcement learning algorithm used to find an optimal action-selection policy for a given finite Markov Decision Process (MDP). It learns the value of an action in a particular state, represented as a Q-value, without requiring a model of the environment.

The algorithm builds and maintains a Q-table that maps each state-action pair to its expected long-term reward. Through exploration and learning, this table is refined until it represents the optimal policy.

```mermaid
flowchart LR
    subgraph "Q-Learning Process"
        direction LR
        init["Initialize Q-table\nwith zeros"] --> select["Select action using\nε-greedy policy"]
        select --> perform["Perform action\nObserve reward & next state"]
        perform --> update["Update Q-value using\nBellman equation"]
        update --> terminate{{"Episode\nterminated?"}}
        terminate -- No --> select
        terminate -- Yes --> converge{{"Converged?"}}
        converge -- No --> newep["Start new episode"]
        newep --> select
        converge -- Yes --> end["Final Q-table\n(Optimal Policy)"]
    end
```

Sources: [Week2/frozenlake_Qlearning.ipynb:14-26]()

## Q-Learning Algorithm

The core of Q-learning is the update rule based on the Bellman equation:

```
Q(s, a) ← Q(s, a) + α * [r + γ * max(Q(s', a')) - Q(s, a)]
```

Where:
- `Q(s, a)` is the current Q-value for state `s` and action `a`
- `α` (alpha) is the learning rate
- `r` is the reward received
- `γ` (gamma) is the discount factor
- `s'` is the next state
- `max(Q(s', a'))` is the maximum Q-value for the next state
- The term in brackets `[r + γ * max(Q(s', a')) - Q(s, a)]` is called the TD-error or Q-error

The implementation of this update rule can be found in the `Q_learning` function:

```mermaid
flowchart TD
    start["Start"] --> A["Get Q(s, a)"]
    A --> B["Calculate best possible Q-value\nfrom next state"]
    B --> C["Calculate Q-target = r + γ * best_value"]
    C --> D["Calculate Q-error = Q-target - Q(s, a)"]
    D --> E["Update Q(s, a) += learning_rate * Q-error"]
    E --> end["End"]
```

Sources: [Week2/frozenlake_Qlearning.ipynb:119-135]()

## Exploration vs. Exploitation

Q-learning uses an ε-greedy policy to balance exploration (trying new actions) and exploitation (using known good actions):

- With probability ε, select a random action (exploration)
- With probability 1-ε, select the action with the highest Q-value (exploitation)

The ε value typically starts high (e.g., 1.0) and decays over time, allowing more exploration at the beginning and more exploitation as the agent learns.

```mermaid
flowchart TD
    start["Start"] --> A["Input: state, Q-table"]
    A --> B{"Random number < epsilon?"}
    B -- Yes --> C["Select random action\n(Exploration)"]
    B -- No --> D["Select action with highest Q-value\n(Exploitation)"]
    C --> end["Return selected action"]
    D --> end
```

Sources: [Week2/frozenlake_Qlearning.ipynb:74-83]()

## Implementation Details

### Key Functions

The implementation consists of several key functions:

1. **Action Selection Functions**:
   - `select_eps_greedy_action`: Selects actions using the ε-greedy policy
   - `select_greedy_action`: Selects the best action according to current Q-values
   - `best_action_value`: Helper function to find the best action for a state

2. **Q-Learning Update Function**:
   - `Q_learning`: Implements the Q-learning update rule

3. **Policy Testing Function**:
   - `test_game`: Evaluates the current policy by running multiple test episodes

### Q-Table Structure

The Q-table is implemented as a Python dictionary that maps state-action pairs to Q-values:

```mermaid
flowchart TD
    subgraph "Q-Table Structure"
        qtable["collections.defaultdict(float)"]
        qtable --> pair1["(state 0, action 0): value"]
        qtable --> pair2["(state 0, action 1): value"]
        qtable --> pair3["(state 1, action 0): value"]
        qtable --> pairn["..."]
    end
```

This allows efficient lookup and update of Q-values for each state-action pair.

Sources: [Week2/frozenlake_Qlearning.ipynb:254]()

### Hyperparameters

The implementation uses the following hyperparameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| GAMMA | 0.95 | Discount factor for future rewards |
| EPS_DECAY_RATE | 0.9993 | Rate at which exploration probability decays |
| LEARNING_RATE | 0.8 | Learning rate for Q-value updates |
| TEST_EPISODES | 100 | Number of episodes for testing policy |
| MAX_GAMES | 15000 | Maximum number of training episodes |

Sources: [Week2/frozenlake_Qlearning.ipynb:188-199]()

## FrozenLake Environment

The implementation uses OpenAI Gym's FrozenLake environment, a grid-world environment where:

- The agent navigates a frozen lake from the start state to a goal
- Some grid cells are holes (which terminate the episode with zero reward)
- The agent receives a reward of 1 only upon reaching the goal
- The ice is slippery, causing the agent to sometimes move in a direction different from the intended one

```mermaid
flowchart TD
    subgraph "FrozenLake-v0 Environment"
        S["S (Start)"] --> F1["F (Frozen)"]
        F1 --> F2["F (Frozen)"]
        F2 --> H1["H (Hole)"]
        
        S --> F3["F (Frozen)"]
        F3 --> H2["H (Hole)"]
        F3 --> F4["F (Frozen)"]
        
        F1 --> H3["H (Hole)"]
        H3 --> F5["F (Frozen)"]
        
        F2 --> F6["F (Frozen)"]
        F6 --> F7["F (Frozen)"]
        
        F4 --> H4["H (Hole)"]
        H4 --> G["G (Goal)"]
    end
```

The agent can take four actions:
- 0: Move left
- 1: Move down
- 2: Move right
- 3: Move up

Sources: [Week2/frozenlake_Qlearning.ipynb:32-37]()

## Training Process

The training process follows these steps:

1. Initialize the Q-table with zeros
2. For each episode:
   - Reset the environment to the starting state
   - Until the episode terminates:
     - Select an action using the ε-greedy policy
     - Perform the action and observe the reward and next state
     - Update the Q-value using the Q-learning update rule
   - Decay the exploration rate ε
   - Periodically test the current policy

```mermaid
flowchart TD
    subgraph "Training Process Implementation"
        init["Initialize Q-table\nand environment"] --> ep["Start episode"]
        ep --> select["Select action\nusing ε-greedy"]
        select --> step["Environment step:\nPerform action,\nObserve reward & next state"]
        step --> update["Update Q-value"]
        update --> term{"Episode\nterminated?"}
        term -- No --> select
        term -- Yes --> decay["Decay epsilon"]
        decay --> test{"Test interval\nreached?"}
        test -- Yes --> evaluate["Evaluate policy"]
        test -- No --> max{"Reached\nMAX_GAMES?"}
        evaluate --> max
        max -- No --> ep
        max -- Yes --> end["End training"]
    end
```

Sources: [Week2/frozenlake_Qlearning.ipynb:242-292]()

## Results and Performance

The training results show how the agent's performance improves over time. The test rewards typically start low as the agent mostly explores, then gradually increase as it learns the optimal policy.

The decay rate of ε controls the exploration-exploitation trade-off. A higher decay rate means the agent will explore more early on, while a lower rate biases it towards exploitation sooner.

```mermaid
flowchart LR
    subgraph "Learning Progress"
        direction TB
        init["Initial Q-Table\n(Random Policy)"] --> mid["Partial Learning\n(Some Exploration)"]
        mid --> final["Final Q-Table\n(Optimal Policy)"]
    end
    
    init -. "Test reward: ~0.0" .-> low["Low Success Rate"]
    mid -. "Test reward: ~0.3-0.5" .-> med["Medium Success Rate"]
    final -. "Test reward: ~0.7-0.8" .-> high["High Success Rate"]
```

The output from training shows that the agent eventually achieves a test reward of around 0.7-0.8, indicating it successfully reaches the goal in 70-80% of test episodes, which is good performance considering the stochastic nature of the environment.

Sources: [Week2/frozenlake_Qlearning.ipynb:207-239]()

## Relation to Other Algorithms

Q-Learning is a foundational algorithm in reinforcement learning and serves as a basis for more advanced techniques like Deep Q-Networks (DQN).

```mermaid
flowchart TD
    subgraph "Reinforcement Learning Taxonomy"
        rl["Reinforcement Learning"]
        modelfree["Model-Free Methods"]
        modelbased["Model-Based Methods"]
        
        valuebased["Value-Based Methods"]
        policybased["Policy-Based Methods"]
        
        rl --> modelfree
        rl --> modelbased
        
        modelfree --> valuebased
        modelfree --> policybased
        
        valuebased --> qlearning["Q-Learning (Tabular)"]
        qlearning --> dqn["Deep Q-Network"]
    end
```

This implementation uses a tabular approach where the Q-values are stored in a table. For high-dimensional state spaces, deep learning techniques are used to approximate the Q-function, leading to Deep Q-Networks (DQN).

Sources: [Week2/frozenlake_Qlearning.ipynb:14-16]()

---

# Page: Deep Q-Networks (DQN)

# Deep Q-Networks (DQN)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Week3/README.md](Week3/README.md)
- [Week3/agent.py](Week3/agent.py)
- [Week3/central_control.py](Week3/central_control.py)

</details>



## Purpose and Scope

This document describes the Deep Q-Networks (DQN) implementation in the repository, which is applied specifically to the Atari Pong environment. It covers the architecture, key components, algorithm variants, and implementation details of the DQN system. For information about other reinforcement learning algorithms in this repository, see their respective pages such as [Q-Learning](#2.1) for tabular methods or [Policy Gradient Methods](#2.3) for policy-based approaches.

## Overview

Deep Q-Networks (DQN) combine Q-learning with deep neural networks to handle high-dimensional observation spaces. The implementation follows the architecture and hyperparameters specified in the original DQN paper by Mnih et al., with additional variants to improve performance.

```mermaid
flowchart TB
    subgraph "DQN Implementation Overview"
        env["Environment (Atari Pong)"]
        agent["DQNAgent"]
        cc["CentralControl"]
        buffer["ReplayBuffer"]
        nn["Neural Networks (DQN/DuelingDQN)"]
        
        env -->|"state, reward, done"| agent
        agent -->|"action"| env
        agent -->|"store experience"| buffer
        agent -->|"act, optimize"| cc
        buffer -->|"sample mini-batch"| cc
        cc -->|"update"| nn
    end
```

Sources: [Week3/README.md:85-92](), [Week3/agent.py:16-29]()

## Core Components

### DQNAgent

The `DQNAgent` class serves as the central entity that:
- Interacts with the environment
- Collects experiences using epsilon-greedy exploration
- Stores transitions in the replay buffer
- Triggers the optimization process
- Tracks performance metrics

Key methods include:
- `act_eps_greedy`: Selects actions using epsilon-greedy policy
- `add_env_feedback`: Stores environment feedback in replay buffer
- `sample_and_optimize`: Samples memory batch and triggers optimization

```mermaid
classDiagram
    class DQNAgent {
        +CentralControl cc
        +ReplayBuffer replay_buffer
        +float epsilon
        +list rewards
        +namedtuple Memory
        +act(obs)
        +act_eps_greedy(obs)
        +add_env_feedback(obs, action, new_obs, reward, done)
        +sample_and_optimize(batch_size)
        +reset_stats()
    }
```

Sources: [Week3/agent.py:16-138]()

### CentralControl

The `CentralControl` class manages the neural networks and optimization process:
- Maintains two networks: target network and moving network
- Calculates loss values
- Performs optimization steps
- Implements Double DQN logic when enabled

Key methods include:
- `optimize`: Performs one optimization step
- `update_target`: Synchronizes target network with moving network
- `get_max_action`: Gets the best action for a given state
- `_calculate_loss`: Computes the loss for network training

```mermaid
classDiagram
    class CentralControl {
        +DQN target_nn
        +DQN moving_nn
        +optimizer
        +float gamma
        +int n_multi_step
        +bool double_DQN
        +set_optimizer(learning_rate)
        +optimize(mini_batch)
        +update_target()
        +get_max_action(obs)
        -_calculate_loss(mini_batch)
    }
```

Sources: [Week3/central_control.py:13-106]()

### Neural Network Architectures

The implementation offers two neural network architectures:
1. Standard DQN: Basic convolutional network with fully connected layers
2. Dueling DQN: Separates value and advantage streams

For noisy networks, standard linear layers are replaced with NoisyLinear layers.

```mermaid
flowchart TB
    subgraph "Neural Network Architectures"
        direction TB
        
        subgraph "Standard DQN"
            input1["Input (State)"] --> conv1["Convolutional Layers"]
            conv1 --> fc1["Fully Connected Layers"]
            fc1 --> output1["Q-Values Output"]
        end
        
        subgraph "Dueling DQN"
            input2["Input (State)"] --> conv2["Convolutional Layers"]
            conv2 --> split["Split"]
            split --> value["Value Stream"]
            split --> advantage["Advantage Stream"]
            value --> combine["Combine"]
            advantage --> combine
            combine --> output2["Q-Values Output"]
        end
    end
```

Sources: [Week3/README.md:31-37]()

### Replay Buffer

The `ReplayBuffer` stores and manages agent experiences:
- Stores transitions (state, action, next state, reward, done)
- Samples random mini-batches for training
- Supports multi-step returns calculation

Sources: [Week3/README.md:90]()

## DQN Variants

The implementation includes several improvements to the basic DQN algorithm:

### Double Q-Learning

Reduces overestimation bias in Q-learning by decoupling action selection and evaluation:
- Moving network selects the best action
- Target network evaluates that action

```mermaid
flowchart LR
    moving["Moving Network"] -->|"Select Action"| action["Best Action"]
    action --> target["Target Network"]
    target -->|"Evaluate Action"| value["Q-Value"]
```

Sources: [Week3/README.md:15-27](), [Week3/central_control.py:90-94]()

### Dueling Networks

Separates value and advantage streams in the network:
- Value stream estimates state value V(s)
- Advantage stream estimates advantage of each action A(s,a)
- Combines streams to produce Q-values

Sources: [Week3/README.md:31-44]()

### Multi-step Learning

Uses forward-view multi-step returns to accelerate learning:
- Accumulates rewards over multiple steps
- Adjusts target calculation to account for multi-step returns

Sources: [Week3/README.md:64-77](), [Week3/central_control.py:103]()

### Noisy Networks

Replaces standard linear layers with noisy layers to improve exploration:
- Adds parametric noise to network weights
- Removes need for epsilon-greedy exploration
- Network learns to balance exploration and exploitation

Sources: [Week3/README.md:48-60](), [Week3/agent.py:73-75]()

## Training Process

The training process follows these steps:

```mermaid
flowchart TB
    subgraph "DQN Training Loop"
        init["Initialize agent, buffer, networks"]
        play["Play episode step"]
        store["Store experience in buffer"]
        sampleCheck["Buffer size > threshold?"]
        sample["Sample mini-batch"]
        update["Update networks"]
        targetCheck["Update interval reached?"]
        updateTarget["Update target network"]
        
        init --> play
        play --> store
        store --> sampleCheck
        sampleCheck -->|"Yes"| sample
        sampleCheck -->|"No"| play
        sample --> update
        update --> targetCheck
        targetCheck -->|"Yes"| updateTarget
        targetCheck -->|"No"| play
        updateTarget --> play
    end
```

Sources: [Week3/agent.py:97-112]()

## Loss Calculation

The loss function for DQN is the Mean Squared Error (MSE) between:
1. Current Q-value estimate for the taken action
2. Target value based on the Bellman equation:
   - For standard DQN: reward + γ * max(Q(s', a'))
   - For Double DQN: reward + γ * Q_target(s', argmax(Q_moving(s', a')))
   - For multi-step: reward + (γ^n) * Q_target(s_n, a)

Sources: [Week3/central_control.py:70-105]()

## Epsilon-Greedy Exploration

Unless using Noisy Networks, the agent selects actions using an epsilon-greedy policy:
- With probability ε: Select random action
- With probability 1-ε: Select action with highest Q-value
- ε decays from `epsilon_start` to `epsilon_final` over time

```mermaid
flowchart TD
    start["Get action for state"] --> noisy{"Using Noisy Net?"}
    noisy -->|"Yes"| greedy["Greedy action (network handles exploration)"]
    noisy -->|"No"| random{"Random < epsilon?"}
    random -->|"Yes"| randAction["Random action"]
    random -->|"No"| greedyAction["Greedy action"]
    greedyAction --> returnAction["Return action"]
    randAction --> returnAction
    greedy --> returnAction
```

Sources: [Week3/agent.py:62-80](), [Week3/README.md:48-60]()

## Code Structure

The DQN implementation is structured across several files:

| File | Purpose |
|------|---------|
| `main.py` | Creates agent, environment and runs the game |
| `agent.py` | Contains the `DQNAgent` class for agent control |
| `central_control.py` | Manages neural networks and optimization |
| `buffers.py` | Implements the replay buffer |
| `neural_net.py` | Defines DQN network architectures |
| `atari_wrappers.py` | Contains Atari environment wrappers |

Sources: [Week3/README.md:85-92]()

## Configuration

The DQN implementation can be configured with various hyperparameters:

```
DQN_HYPERPARAMS = {
    'double_DQN': True/False,      # Enable Double Q-learning
    'dueling': True/False,         # Enable Dueling network architecture
    'noisy_net': True/False,       # Enable Noisy Networks
    'n_multi_step': 1/2/3,         # Number of steps for multi-step learning
    'buffer_capacity': int,        # Replay buffer capacity
    'buffer_start_size': int,      # Minimum buffer size before learning
    'gamma': float,                # Discount factor
    'learning_rate': float,        # Learning rate
    'epsilon_start': float,        # Initial exploration rate
    'epsilon_final': float,        # Final exploration rate
    'epsilon_decay': float,        # Decay rate for exploration
    'n_iter_update_target': int    # Target network update frequency
}
```

Sources: [Week3/README.md:21-27](), [Week3/README.md:38-44](), [Week3/README.md:54-60](), [Week3/README.md:71-77]()

## Performance Results

According to test results, the DQN variants can learn to play Pong effectively within approximately 120 games. The performance varies between different variants:
- Basic DQN
- 2-step DQN
- 2-step Dueling DQN

Performance depends on the specific environment and hyperparameters.

Sources: [Week3/README.md:95-106]()

For detailed information about specific components of the DQN implementation, see [DQN Components](#2.2.1) and [DQN Variants](#2.2.2).

---

# Page: DQN Components

# DQN Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Week3/README.md](Week3/README.md)
- [Week3/atari_wrappers.py](Week3/atari_wrappers.py)
- [Week3/buffers.py](Week3/buffers.py)

</details>



## Purpose and Scope

This page details the key components of the Deep Q-Network (DQN) implementation in the repository. It focuses on the architectural elements that enable DQN to function effectively, specifically highlighting the Replay Buffer and Environment Wrappers. For information about DQN variants such as Double DQN, Dueling Networks, and Noisy Nets, see [DQN Variants](#2.2.2).

## High-Level Architecture

The DQN implementation is structured with several interconnected components. Below is a diagram showing how these components interact:

```mermaid
flowchart TB
    subgraph "DQN System Components"
        Agent["Agent Class"]
        CC["CentralControl"]
        RB["ReplayBuffer"]
        NN["Neural Networks<br>(DQN/DuelingDQN/NoisyNets)"]
        Env["Environment"]
        EW["Atari Wrappers"]
        
        Agent -->|"controls"| CC
        Agent -->|"stores experience in"| RB
        CC -->|"uses/updates"| NN
        CC -->|"samples from"| RB
        Agent -->|"interacts with"| Env
        Env -->|"wrapped by"| EW
        EW -->|"processed observations"| Agent
    end
```

Sources: [Week3/README.md:85-92]()

The DQN implementation is divided into six main Python files:
- **main.py**: Creates the agent and environment, controls the game loop
- **agents.py**: Contains the Agent class that interfaces with other components
- **central_control.py**: Manages DQN instantiation, optimization, and loss calculation
- **buffers.py**: Implements the ReplayBuffer for experience storage and retrieval
- **neural_net.py**: Defines the neural network architectures
- **atari_wrappers.py**: Contains environment wrappers for preprocessing observations

## Environment Wrappers

Environment wrappers are crucial for transforming raw game observations into a format suitable for neural network processing. The implementation includes several wrappers adapted from OpenAI Baselines.

### Wrapper Pipeline

```mermaid
flowchart LR
    RawEnv["Raw Atari Environment"]
    MaxSkip["MaxAndSkipEnv<br>(4-frame skip)"]
    Fire["FireResetEnv<br>(Auto-fire on reset)"]
    Warp["WarpFrame<br>(84x84 grayscale)"]
    PyTorch["ImageToPyTorch<br>(CHW format)"]
    Stack["FrameStack<br>(4 frames stacked)"]
    Scale["ScaledFloatFrame<br>(0-1 normalization)"]
    
    RawEnv --> MaxSkip
    MaxSkip --> Fire
    Fire --> Warp
    Warp --> PyTorch
    PyTorch --> Stack
    Stack --> Scale
    
    Style["Processed Observation<br>4x84x84 float tensor"]
    
    Scale --> Style
```

Sources: [Week3/atari_wrappers.py:160-169]()

### Key Wrappers

1. **MaxAndSkipEnv**: Returns only every 4th frame and takes the maximum pixel values between the last two frames to handle flickering objects.
   
2. **FireResetEnv**: Automatically presses the FIRE button at the beginning of episodes for games that require it.
   
3. **WarpFrame**: Converts RGB images to 84x84 grayscale format.
   
4. **ImageToPyTorch**: Reorders dimensions from HWC (height, width, channel) format to CHW (channel, height, width) format used by PyTorch.
   
5. **FrameStack**: Stacks the last 4 frames together to provide temporal information.
   
6. **ScaledFloatFrame**: Normalizes pixel values from 0-255 to 0-1 range.

The combined wrappers efficiently transform complex visual inputs into a standardized format suitable for neural network processing.

Sources: [Week3/atari_wrappers.py:42-169]()

## Replay Buffer

The Replay Buffer is a critical component that stores the agent's experiences and enables efficient learning from past interactions. The implementation supports standard experience replay as well as multi-step learning.

### Implementation Details

```mermaid
classDiagram
    class ReplayBuffer {
        -buffer: collections.deque
        -n_multi_step: int
        -gamma: float
        +append(memory)
        +sample(batch_size)
        +__len__()
    }
    
    class Memory {
        +obs: np.array
        +action: int
        +reward: float
        +new_obs: np.array
        +done: bool
    }
    
    ReplayBuffer --o Memory : "stores"
```

Sources: [Week3/buffers.py:6-64]()

The ReplayBuffer class uses a double-ended queue (deque) with a fixed maximum length to store experiences. Each experience (memory) contains:
- Current observation
- Action taken
- Reward received
- Next observation
- Done flag (whether the episode ended)

### Multi-Step Learning Support

The buffer supports n-step returns for improved learning efficiency:

1. When sampling experiences, the buffer computes n-step rewards by summing discounted rewards across multiple timesteps.
2. It also correctly handles episode terminations within the n-step window.
3. The future state is taken from the nth step rather than the immediate next state.

This implementation calculates the n-step return as:

R_t + γR_{t+1} + γ²R_{t+2} + ... + γ^{n-1}R_{t+n-1}

Sources: [Week3/buffers.py:24-64](), [Week3/README.md:65-76]()

## Agent and Central Control

The DQN agent implementation follows a clear separation of responsibilities:

```mermaid
flowchart LR
    subgraph "Agent Components"
        Agent["Agent Class<br>(agents.py)"]
        CC["CentralControl<br>(central_control.py)"]
        
        Agent -->|"1. Select actions<br>2. Store experiences<br>3. Manage training"| CC
        CC -->|"1. Optimize network<br>2. Calculate loss<br>3. Handle target updates"| NN["Neural Networks<br>(neural_net.py)"]
    end
```

Sources: [Week3/README.md:85-89]()

The Agent class handles high-level operations:
- Interacting with the environment
- Storing experiences in the replay buffer
- Deciding when to train the network

The CentralControl class manages network-specific operations:
- Instantiating the appropriate network architecture
- Performing optimization steps
- Computing loss values
- Handling target network updates

This separation creates a modular design that allows for easy swapping of different DQN variants.

## Neural Network Architectures

The implementation supports several neural network architectures for DQN:

1. **Basic DQN**: Standard convolutional network that outputs Q-values for each action.

2. **Dueling DQN**: Separates value and advantage streams:
   - One stream estimates state value V(s)
   - Another stream estimates advantage values A(s,a)
   - Combines these to produce Q-values: Q(s,a) = V(s) + A(s,a) - mean(A(s))

3. **Noisy Networks**: Replaces standard linear layers with noisy layers that add parameterized noise for exploration.

These networks share a common convolutional backbone for processing visual inputs from Atari environments.

Sources: [Week3/README.md:31-60]()

## Summary

The DQN implementation is organized into modular components that work together to enable effective reinforcement learning:
- **Environment Wrappers** transform raw observations into suitable network inputs
- **Replay Buffer** stores experiences and supports multi-step learning
- **Agent and Central Control** manage the interaction and training process
- **Neural Networks** approximate the Q-function with various architectural improvements

This modular design allows for easy experimentation with different DQN variants while maintaining a common framework.

---

# Page: DQN Variants

# DQN Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Week3/README.md](Week3/README.md)
- [Week3/imgs/DQN_variations.png](Week3/imgs/DQN_variations.png)
- [Week3/imgs/Dueling_img.png](Week3/imgs/Dueling_img.png)
- [Week3/imgs/double_Qlearning_formula.png](Week3/imgs/double_Qlearning_formula.png)
- [Week3/imgs/multistep_formula.png](Week3/imgs/multistep_formula.png)
- [Week3/imgs/noisenet_formula.png](Week3/imgs/noisenet_formula.png)

</details>



This page documents the variants of Deep Q-Network (DQN) implemented in the codebase, focusing on Double Q-learning, Dueling Networks, Noisy Nets, and Multi-step Learning approaches. These variants address different limitations of the original DQN algorithm and are applied to the Atari Pong environment. For basic DQN implementation details, see [DQN Components](#2.2.1).

## Overview of DQN Variants

While the basic DQN algorithm was groundbreaking for reinforcement learning with high-dimensional inputs, it has several limitations. The variants implemented in this repository address these limitations:

| Variant | Main Purpose | Key Innovation |
|---------|--------------|----------------|
| Double DQN | Reduce overestimation bias | Decouples action selection and evaluation |
| Dueling Networks | Better value estimation | Separates state value and action advantage functions |
| Noisy Nets | Improve exploration | Replaces ε-greedy with parametric noise in network weights |
| Multi-step Learning | Faster value propagation | Uses n-step returns instead of single-step returns |

```mermaid
flowchart TD
    subgraph "DQN Architecture Family"
        DQN["Base DQN"] --> DoubleDQN["Double DQN"]
        DQN --> DuelingDQN["Dueling Networks"]
        DQN --> NoisyNets["Noisy Nets"]
        DQN --> MultiStep["Multi-step Learning"]
        
        DoubleDQN --> Rainbow["Rainbow DQN"]
        DuelingDQN --> Rainbow
        NoisyNets --> Rainbow
        MultiStep --> Rainbow
    end
```

Sources: [Week3/README.md:1-11]()

## Implementation Architecture

The implementation of these variants is distributed across several files in the codebase:

```mermaid
flowchart TD
    Main["main.py\nDQN_HYPERPARAMS"] --> Agent["agents.py\nAgent class"]
    Main --> Environment["Atari Pong Environment"]
    
    Agent --> CentralControl["central_control.py\nCentralControl class"]
    Agent --> ReplayBuffer["buffers.py\nReplayBuffer class"]
    
    CentralControl --> Networks["neural_net.py\nDQN, DuelingDQN, NoisyLinear"]
    
    Environment --> AtariWrappers["atari_wrappers.py\nEnvironment Wrappers"]
    
    subgraph "Variant Enablement"
        Main -->|"double_DQN: True"| DoubleDQN["Double DQN"]
        Main -->|"dueling: True"| DuelingNet["Dueling Networks"]
        Main -->|"noisy_net: True"| NoisyNet["Noisy Nets"]
        Main -->|"n_multi_step: 2"| MultiStep["Multi-step Learning"]
    end
```

Sources: [Week3/README.md:85-92]()

## Double DQN

### Purpose and Theory

Double DQN addresses the overestimation bias in the original DQN algorithm. Standard Q-learning uses the same maximum operation for both action selection and evaluation, which can lead to overoptimistic value estimates, especially in noisy environments.

The formula for Double DQN:

![Double Q-learning formula](Week3/imgs/double_Qlearning_formula.png)

Double DQN decouples the selection of actions from their evaluation by:
1. Using the online network to select the action (argmax)
2. Using the target network to evaluate the action

### Implementation

In the implementation, Double DQN is integrated through the `calculate_loss` method in the `CentralControl` class. When enabled, it uses a different formula to calculate target Q-values:

```
# Standard DQN
Q_target = reward + gamma * max(Q_target_network(next_state))

# Double DQN  
best_action = argmax(Q_online_network(next_state))
Q_target = reward + gamma * Q_target_network(next_state, best_action)
```

### Usage

To enable Double DQN, set the following in the hyperparameters:

```python
DQN_HYPERPARAMS = {
    'double_DQN': True,
    # other parameters...
}
```

Sources: [Week3/README.md:15-27]()

## Dueling Networks

### Purpose and Theory

Dueling Networks separate the estimation of state value function V(s) and the advantage function A(s,a). This separation allows the network to learn which states are valuable without having to learn the effect of each action for each state, which is particularly useful in states where actions don't affect the environment significantly.

The architecture looks like this:

![Dueling Network architecture](Week3/imgs/Dueling_img.png)

### Implementation

Dueling Networks are implemented in the `neural_net.py` file through the `DuelingDQN` class. The network architecture splits into two streams after the convolutional layers:
1. A state value stream V(s)
2. An advantage stream A(s,a)

These streams are then combined to form the Q-value:

```
Q(s,a) = V(s) + (A(s,a) - mean(A(s,.)))
```

By subtracting the mean of the advantage function, the network ensures that the advantage function values only provide relative comparisons between actions.

### Usage

To enable Dueling Networks, set the following in the hyperparameters:

```python
DQN_HYPERPARAMS = {
    'dueling': True,
    # other parameters...
}
```

Sources: [Week3/README.md:31-44]()

## Noisy Networks

### Purpose and Theory

Noisy Networks address the limitation of the ε-greedy exploration strategy, which uses a fixed probability of random action that doesn't adapt to the agent's knowledge. Noisy Nets introduce parametric noise to the network weights, allowing the agent to learn a state-dependent exploration strategy.

The formula for a noisy linear layer:

![NoisyNet formula](Week3/imgs/noisenet_formula.png)

### Implementation

Noisy Networks are implemented in the `neural_net.py` file through the `NoisyLinear` class, which replaces standard linear layers. When enabled, the DQN or DuelingDQN network uses these noisy layers instead of regular linear layers.

Key features of the implementation:
- Each weight is represented as a deterministic value plus a noise component
- The noise is state-dependent, allowing more exploration in unfamiliar states
- The noise parameters are learned through backpropagation
- Epsilon-greedy exploration is disabled when using Noisy Nets

### Usage

To enable Noisy Networks, set the following in the hyperparameters:

```python
DQN_HYPERPARAMS = {
    'noisy_net': True,
    # other parameters...
}
```

Sources: [Week3/README.md:48-60]()

## Multi-step Learning

### Purpose and Theory

Multi-step learning accelerates value propagation by using n-step returns instead of single-step returns. This is particularly valuable in environments with sparse rewards, as it allows reward information to propagate faster through the value function.

The formula for the n-step return:

![Multi-step formula](Week3/imgs/multistep_formula.png)

### Implementation

Multi-step learning is implemented through:
1. The `ReplayBuffer` class in `buffers.py` - stores and samples n-step transitions
2. The `calculate_loss` method in `CentralControl` class - uses n-step returns for updates

The implementation uses a forward-view multi-step approach similar to TD(λ), but with a fixed number of steps.

### Usage

To enable Multi-step learning, set the following in the hyperparameters:

```python
DQN_HYPERPARAMS = {
    'n_multi_step': 2,  # or 3 for three-step learning
    # other parameters...
}
```

Sources: [Week3/README.md:64-77]()

## Experimental Results

The repository includes experimental results comparing the performance of different DQN variants on the Atari Pong environment. The evaluation metrics used are the mean rewards over the last 10 games and the last 40 games.

Key findings from the experiments:

- The 2-step DQN outperformed the basic DQN, showing that multi-step learning helps
- The 2-step Dueling DQN performed slightly worse than the 2-step DQN in the specific experiment
- All variants learned the game well after only about 120 training games

![DQN Variants Performance](Week3/imgs/DQN_variations.png)

The authors note that while 2-step Dueling DQN showed lower performance in this specific test, the original Dueling DQN paper reported better results across a wider range of games. This highlights the importance of testing variants across multiple environments before drawing conclusions.

```mermaid
flowchart LR
    subgraph "Performance Comparison"
        BasicDQN["Basic DQN"] -->|"Medium Performance"| Performance1["~15 score"]
        TwoStepDQN["2-step DQN"] -->|"Best Performance"| Performance2["~17 score"]
        TwoStepDuelingDQN["2-step Dueling DQN"] -->|"Good Performance"| Performance3["~14 score"]
    end
```

Sources: [Week3/README.md:95-106]()

## Combining DQN Variants

One of the strengths of these implementations is that multiple variants can be combined to create more powerful agents. The combinations can potentially address multiple limitations of the basic DQN algorithm simultaneously.

For example, to create a sophisticated agent that combines Double DQN, Dueling Networks, and 2-step learning:

```python
DQN_HYPERPARAMS = {
    'double_DQN': True,   # Reduce overestimation bias
    'dueling': True,      # Better value estimation
    'n_multi_step': 2,    # Faster value propagation
    # other parameters...
}
```

These combinations form the foundation for the Rainbow DQN algorithm, which combines all these improvements (along with Prioritized Experience Replay and Distributional RL) into a state-of-the-art DQN agent.

Sources: [Week3/README.md:9-11](), [Week3/README.md:20-27](), [Week3/README.md:38-44](), [Week3/README.md:56-60](), [Week3/README.md:71-77]()

---

# Page: Policy Gradient Methods

# Policy Gradient Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Week4/A2C.ipynb](Week4/A2C.ipynb)
- [Week4/PolicyGradient.ipynb](Week4/PolicyGradient.ipynb)

</details>



## Purpose and Scope

This document covers policy gradient methods, a family of reinforcement learning algorithms that directly optimize the policy function rather than learning a value function. Policy gradient methods are implemented in Week 4 of the course and serve as a foundation for more advanced methods such as Proximal Policy Optimization (PPO) covered in [Week 5: Advanced Policy Gradients - PPO](#2.4).

The repository implements two key policy gradient methods:
- REINFORCE (vanilla policy gradient) - detailed in [REINFORCE](#2.3.1)
- Advantage Actor-Critic (A2C) - detailed in [Advantage Actor-Critic (A2C)](#2.3.2)

Both implementations are demonstrated on the CartPole environment.

Sources: [Week4/PolicyGradient.ipynb](), [Week4/A2C.ipynb]()

## Core Concepts

Policy gradient methods differ from value-based methods (like DQN) by directly parameterizing and optimizing the policy, rather than deriving a policy from a learned value function. The policy is typically represented as a parametrized function π<sub>θ</sub>(a|s) that maps states to action probabilities.

The objective function for policy gradients is defined as:
```
J(θ) = ∑s d^π(s) ∑a π_θ(a|s) Q^π(s,a)
```

Where d^π(s) is the state distribution under policy π.

Sources: [Week4/PolicyGradient.ipynb:13-20]()

### Policy Gradient Algorithm Flow

```mermaid
flowchart TD
    subgraph "Policy Gradient Core Flow"
        direction LR
        state["Environment State"] --> 
        policy["Policy Network π_θ(a|s)"] -->
        action["Sample Action"] -->
        env["Execute in Environment"] -->
        reward["Collect Reward"] -->
        update["Update Policy Parameters θ"]
        update --> state
    end
```

Sources: [Week4/PolicyGradient.ipynb:144-206]()

### Policy Network Architecture

The policy network in both implementations follows a simple multi-layer perceptron architecture:

```mermaid
flowchart LR
    input["Input State"] --> fc1["Linear(state_dim, 64)"]
    fc1 --> relu["ReLU Activation"]
    relu --> fc2["Linear(64, action_dim)"]
    fc2 --> output["Output (Action Logits)"]
    
    subgraph "REINFORCE Policy Network"
        input
        fc1
        relu
        fc2
        output
    end
    
    output --> softmax["Softmax Distribution"]
    softmax --> sample["Sample Action"]
```

Sources: [Week4/PolicyGradient.ipynb:57-71]()

## REINFORCE Algorithm

REINFORCE is the most basic policy gradient algorithm, also known as vanilla policy gradient. It updates the policy parameters by estimating the return R<sub>t</sub> and applying a gradient ascent step, often with a baseline to reduce variance.

Key implementation components include:
- A policy neural network (`PG_nn`)
- Discounted reward calculation function (`discounted_rewards`)
- Baseline for variance reduction

The update rule follows:
```
θ ← θ + α∇_θ log π_θ(a|s) (R - baseline)
```

Sources: [Week4/PolicyGradient.ipynb:79-93](), [Week4/PolicyGradient.ipynb:168-186]()

## Advantage Actor-Critic (A2C)

A2C extends policy gradients by introducing a critic network that estimates the value function. This helps reduce variance by replacing the Monte Carlo estimate of returns with the advantage function: A(s,a) = Q(s,a) - V(s).

### Actor-Critic Architecture

```mermaid
flowchart TD
    subgraph "A2C_nn Implementation"
        input["Input State"] --> shared["Shared Layer (Linear + ReLU)"]
        shared --> actor["Policy Head (Actor)"]
        shared --> critic["Value Head (Critic)"]
        actor --> policy["π_θ(a|s)"]
        critic --> value["V(s)"]
    end
    
    policy --> action["Sample Action"]
    action --> env["Environment"]
    env --> state["New State"]
    env --> reward["Reward"]
    
    state --> shared
    
    reward --> advantage["Advantage = R - V(s)"]
    value --> advantage
    
    advantage --> actor_loss["Actor Loss"]
    advantage --> critic_loss["Critic Loss"]
    
    actor_loss --> update["Update Parameters θ"]
    critic_loss --> update
```

Sources: [Week4/A2C.ipynb:69-87]()

The A2C implementation includes three loss components:
1. Actor (policy) loss: `-act_log_softmax * advantage`
2. Critic (value) loss: `MSE(predicted_value, discounted_rewards)`
3. Entropy loss: to encourage exploration

Total loss = policy loss + value loss - entropy loss

Sources: [Week4/A2C.ipynb:106-139]()

## Implementation Comparison

| Feature | REINFORCE | A2C |
|---------|-----------|-----|
| Network Architecture | Single policy network | Shared network with policy and value heads |
| Variance Reduction | Simple baseline | Advantage function |
| Learning Process | Updates after episode completion | Can update after fixed number of steps |
| Parallelization | Single environment | Multiple environments (N_ENVS=40) |
| Key Hyperparameters | GAMMA=0.99, LEARNING_RATE=0.002 | GAMMA=0.95, LEARNING_RATE=0.003 |

Sources: [Week4/PolicyGradient.ipynb:102-107](), [Week4/A2C.ipynb:236-247]()

## Environment Interaction Pattern

```mermaid
flowchart LR
    subgraph "REINFORCE"
        pg_nn["PG_nn Class"] --> policy_output["Policy Output"]
        policy_output --> sample_action["Sample Action"]
        sample_action --> env_step["Environment Step"]
        env_step --> experience["Update Experience"]
        
        subgraph "Episode End Processing"
            experience --> disc_rewards["Calculate Discounted Rewards"]
            disc_rewards --> baseline_sub["Subtract Baseline"]
            baseline_sub --> loss_calc["Calculate Loss"]
            loss_calc --> backprop["Backpropagation"]
        end
    end
    
    subgraph "A2C"
        a2c_nn["A2C_nn Class"] --> a2c_output["Policy & Value Output"]
        a2c_output --> a2c_sample["Sample Action"]
        a2c_sample --> a2c_env["Multiple Environments Step"]
        a2c_env --> a2c_memories["Collect Memories"]
        
        subgraph "Step Processing"
            a2c_memories --> a2c_advantage["Calculate Advantage"]
            a2c_advantage --> a2c_loss["Calculate Combined Loss"]
            a2c_loss --> a2c_backprop["Backpropagation"]
        end
    end
```

Sources: [Week4/PolicyGradient.ipynb:144-206](), [Week4/A2C.ipynb:275-293]()

## Performance and Challenges

The REINFORCE implementation shows successful learning on the CartPole environment. However, the A2C implementation notes some challenges:

- Rapidly decreasing loss
- Policy converging to a single action
- Unstable learning behavior

This suggests that A2C implementation might require further tuning or architectural changes, such as using separate networks for actor and critic rather than a shared network.

Sources: [Week4/A2C.ipynb:298-328]()

## Key Files and Classes

| File | Key Classes/Functions | Purpose |
|------|----------------------|---------|
| [Week4/PolicyGradient.ipynb]() | `PG_nn` | Policy network for REINFORCE algorithm |
| [Week4/PolicyGradient.ipynb]() | `discounted_rewards()` | Calculates discounted rewards for policy updates |
| [Week4/A2C.ipynb]() | `A2C_nn` | Combined actor-critic network with shared layers |
| [Week4/A2C.ipynb]() | `Env` | Environment wrapper for handling multiple parallel environments |
| [Week4/A2C.ipynb]() | `calculate_loss()` | Computes the combined actor-critic loss |

Both implementations use PyTorch for neural network operations and TensorboardX for logging training progress.

Sources: [Week4/PolicyGradient.ipynb:57-71](), [Week4/PolicyGradient.ipynb:79-93](), [Week4/A2C.ipynb:69-87](), [Week4/A2C.ipynb:148-226](), [Week4/A2C.ipynb:106-139]()

---

# Page: REINFORCE

# REINFORCE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Week4/PolicyGradient.ipynb](Week4/PolicyGradient.ipynb)
- [Week4/imgs/Vanilla_policy_gradient.png](Week4/imgs/Vanilla_policy_gradient.png)

</details>



## Purpose and Scope

This document covers the implementation of the REINFORCE algorithm (also known as vanilla policy gradient) within the repository. REINFORCE is a fundamental policy gradient method that directly optimizes the policy function using gradient ascent. The implementation discussed here focuses on applying REINFORCE to the CartPole environment. For more advanced policy gradient methods, see [Advantage Actor-Critic (A2C)](#2.3.2) and [Proximal Policy Optimization (PPO)](#2.4).

## Algorithm Overview

REINFORCE is a Monte Carlo policy gradient method that learns directly from episodic experience. Unlike value-based methods that learn a value function and derive a policy, REINFORCE directly parameterizes and optimizes the policy.

The core objective of REINFORCE is to maximize the expected return:

$$J(\theta) = \sum_{s}d^{\pi}(s)\sum_{a}\pi_{\theta}(a|s)Q^{\pi}(s,a)$$

Where:
- $\pi_{\theta}(a|s)$ is the policy parameterized by $\theta$
- $Q^{\pi}(s,a)$ is the action-value function
- $d^{\pi}(s)$ is the stationary distribution of states under policy $\pi$

### Basic Algorithm Flow

```mermaid
flowchart TD
    A["Initialize policy parameters θ"] --> B["Collect episode using current policy π_θ"]
    B --> C["Calculate discounted returns for each timestep"]
    C --> D["Update policy parameters using gradient ascent"]
    D --> B
    
    subgraph "Episode Collection"
        B1["Sample action from π_θ(a|s)"] --> B2["Execute action in environment"]
        B2 --> B3["Store state, action, reward"]
        B3 --> B4["Continue until episode ends"]
    end
    
    B --- B1
```

Sources: [Week4/PolicyGradient.ipynb:14-20]()

### Variance Reduction with Baseline

A key enhancement in the implementation is the use of a baseline to reduce the variance of gradient estimates. This is achieved by subtracting a baseline value (typically the mean of historical returns) from the episode returns.

```mermaid
flowchart LR
    subgraph "Standard REINFORCE"
        A1["Calculate gradients using raw returns"]
    end
    
    subgraph "REINFORCE with Baseline"
        B1["Maintain historical returns"] --> B2["Calculate baseline (mean of returns)"]
        B2 --> B3["Subtract baseline from episode returns"]
        B3 --> B4["Calculate gradients using adjusted returns"]
    end
    
    A1 --> |"High variance"| C["Policy Update"]
    B4 --> |"Reduced variance"| C
```

Sources: [Week4/PolicyGradient.ipynb:167-171]()

## Implementation Details

The implementation in this repository consists of several key components:

### Policy Network

A simple neural network is used to represent the policy. It takes the state as input and outputs action probabilities.

```mermaid
flowchart LR
    I["Input Layer (state dimension)"] --> H["Hidden Layer (64 units)"]
    H --> O["Output Layer (action dimension)"]
    
    subgraph "PG_nn"
        I
        H
        O
    end
```

The policy network (`PG_nn`) is implemented as a simple MLP with one hidden layer:

- Input: State observation (observation space dimension)
- Hidden layer: 64 units with ReLU activation
- Output: Action logits (number of possible actions)

Sources: [Week4/PolicyGradient.ipynb:58-72]()

### Discounted Rewards Calculation

A critical component is the calculation of discounted rewards, which is done backwards through the episode:

```mermaid
flowchart TD
    A["Start with zero accumulated reward"] --> B["Loop backward through episode"]
    B --> C{"Is this a terminal state?"}
    C -->|"Yes"| D["Reset accumulated reward to 0"]
    C -->|"No"| E["Continue with current accumulated reward"]
    D --> F["Add current reward to accumulated"]
    E --> F
    F --> G["Store accumulated reward for this timestep"]
    G --> B
```

Sources: [Week4/PolicyGradient.ipynb:80-93]()

### Training Loop

The main training process follows these steps:

1. Collect experience using the current policy
2. When an episode terminates:
   - Calculate discounted rewards
   - Update the baseline with new rewards
   - Subtract baseline mean from rewards to reduce variance
   - Calculate loss using log probabilities of taken actions and adjusted rewards
   - Add entropy regularization to encourage exploration
   - Update policy network parameters through backpropagation

Sources: [Week4/PolicyGradient.ipynb:144-206]()

## System Components

```mermaid
classDiagram
    class PG_nn {
        +forward(x)
        -mlp
    }
    
    class Memory {
        +obs
        +action
        +new_obs
        +reward
        +done
    }
    
    class TrainingProcess {
        +collect_experience()
        +calculate_discounted_rewards()
        +update_policy()
        +maintain_baseline()
    }
    
    TrainingProcess --> PG_nn: uses
    TrainingProcess --> Memory: stores experiences as
```

Sources: [Week4/PolicyGradient.ipynb:58-72](), [Week4/PolicyGradient.ipynb:102]()

## Algorithm Implementation Walkthrough

The REINFORCE implementation in this repository follows these specific steps:

1. **Environment and Network Setup**:
   - Initialize the CartPole environment
   - Create a policy neural network
   - Initialize Adam optimizer
   - Set up TensorboardX for logging

2. **Experience Collection**:
   - Sample action from current policy
   - Execute action in environment
   - Store observation, action, reward, and done flag
   - Continue until episode ends

3. **Policy Update**:
   - At the end of each episode:
     - Calculate discounted rewards
     - Update baseline with new rewards
     - Subtract baseline mean to reduce variance
     - Calculate action log probabilities
     - Compute policy loss and entropy regularization
     - Update policy parameters via gradient descent

4. **Monitoring**:
   - Log loss and reward to TensorboardX
   - Track statistics for visualization

Sources: [Week4/PolicyGradient.ipynb:124-206]()

## Mathematical Formulation

The policy gradient used in REINFORCE is:

$$\nabla_\theta J(\theta) = E_{\pi_\theta}[\nabla_\theta \log \pi_\theta(a|s) \cdot R_t]$$

In the code, this translates to:
- `game_act_log_softmax_t`: The log probabilities of taken actions
- `disc_rewards_t`: The discounted rewards (with baseline subtraction)
- `loss = -torch.mean(disc_rewards_t * game_act_log_softmax_t)`: The negative policy gradient (for minimization)

An additional entropy term is added to encourage exploration:
- `l_entropy = ENTROPY_BETA * torch.mean(torch.sum(F.softmax(acts, dim=1) * F.log_softmax(acts, dim=1), dim=1))`

Sources: [Week4/PolicyGradient.ipynb:182-186]()

## Practical Considerations and Extensions

Several practical considerations enhance the basic REINFORCE algorithm in this implementation:

1. **Baseline Subtraction**: Uses a running mean of historical returns to reduce variance
2. **Entropy Regularization**: Encourages exploration by adding an entropy bonus
3. **Adam Optimizer**: Uses adaptive learning rates for more stable training
4. **TensorboardX Integration**: Provides visualization of training progress

Despite these enhancements, REINFORCE still has limitations compared to more advanced methods like A2C and PPO, primarily due to its high sample inefficiency and sensitivity to hyperparameters.

Sources: [Week4/PolicyGradient.ipynb:167-171](), [Week4/PolicyGradient.ipynb:182-186]()

## Hyperparameters

The implementation uses the following key hyperparameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| GAMMA | 0.99 | Discount factor for future rewards |
| LEARNING_RATE | 0.002 | Learning rate for Adam optimizer |
| ENTROPY_BETA | 0.01 | Coefficient for entropy regularization |

Sources: [Week4/PolicyGradient.ipynb:104-106]()

## Performance

The implementation shows learning progress on the CartPole environment, with reward increasing over time as the policy improves. The notebook includes a reward curve visualization showing this improvement.

Sources: [Week4/PolicyGradient.ipynb:212-214]()

---

# Page: Advantage Actor-Critic (A2C)

# Advantage Actor-Critic (A2C)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Week4/A2C.ipynb](Week4/A2C.ipynb)
- [Week4/imgs/Advantage_actor_critic.png](Week4/imgs/Advantage_actor_critic.png)
- [Week4/imgs/actions_plot_a2c.png](Week4/imgs/actions_plot_a2c.png)
- [Week4/imgs/loss_plot_a2c.png](Week4/imgs/loss_plot_a2c.png)

</details>



This page documents the Advantage Actor-Critic (A2C) implementation in the repository, which is a policy gradient method that combines policy-based and value-based approaches to reinforcement learning. The implementation applies A2C to the CartPole environment, using a shared neural network for both policy (actor) and value function (critic) estimation.

A2C is an enhancement over the REINFORCE algorithm covered in [REINFORCE](#2.3.1), adding a critic component to reduce variance in training.

## Algorithm Overview

Advantage Actor-Critic builds upon vanilla policy gradient methods by incorporating a value function approximator (critic) to estimate the advantage function. This helps reduce variance in policy updates while maintaining the ability to learn stochastic policies.

```mermaid
graph TD
    subgraph "A2C Algorithm Structure"
        direction TB
        input["State Input"] --> actor["Actor Network"]
        input --> critic["Critic Network"]
        actor --> action["Action Distribution"]
        critic --> value["State Value V(s)"]
        action --> env["Environment"]
        env --> reward["Reward"]
        env --> next["Next State"]
        reward --> advantage["Advantage Calculation\nA(s,a) = R - V(s)"]
        value --> advantage
        advantage --> actor_update["Actor Update"]
        reward --> critic_update["Critic Update"]
        value --> critic_update
    end
```

Sources: [Week4/A2C.ipynb:14-40]()

Key characteristics of A2C:

- **Synchronous Updates**: Unlike A3C (Asynchronous Advantage Actor-Critic), A2C runs multiple environments in parallel but updates the network synchronously
- **Advantage Function**: Uses the difference between actual returns and the value estimate as the advantage
- **Shared Network**: Often uses a network with shared layers for both policy and value estimation

## Neural Network Architecture

The implementation uses a shared neural network architecture with two heads - one for policy estimation (actor) and one for value function estimation (critic).

```mermaid
classDiagram
    class A2C_nn {
        +lp: Sequential
        +policy: Linear
        +value: Linear
        +__init__(input_shape, n_actions)
        +forward(x) → policy_output, value_output
    }
    
    class nn.Module {
        +__init__()
        +forward()
    }
    
    A2C_nn --|> nn.Module
```

Sources: [Week4/A2C.ipynb:69-87]()

The neural network implementation:

- Takes state as input (CartPole has 4-dimensional state)
- Processes it through a shared layer (64 neurons with ReLU activation)
- Splits into two heads:
  - Policy head: outputs action logits
  - Value head: outputs state value estimate

## Loss Function Components

The A2C loss function consists of three components:

| Component | Formula | Purpose |
|-----------|---------|---------|
| Policy Loss | `-log(π(a\|s)) * advantage` | Updates policy to favor actions with high advantage |
| Value Loss | `MSE(V(s), discounted_reward)` | Improves value function estimation |
| Entropy Loss | `-β * entropy(π)` | Encourages exploration by maintaining policy entropy |

The total loss is calculated as:
```
loss = policy_loss + value_loss - entropy_loss
```

Sources: [Week4/A2C.ipynb:100-139]()

## Environment Management

The implementation uses a custom environment wrapper that manages multiple parallel environments and handles advantage calculation.

```mermaid
classDiagram
    class Env {
        +game_rew: float
        +last_game_rew: float
        +env: gym.Env
        +obs: ndarray
        +n_steps: int
        +action_n: int
        +observation_n: int
        +gamma: float
        +__init__(env_name, n_steps, gamma)
        +step(agent) → memories
        +discounted_rewards(memories) → updated_memories
    }
```

Sources: [Week4/A2C.ipynb:148-225]()

Key functions of the `Env` class:
- `step()`: Executes the agent in the environment for n steps, collecting experiences
- `discounted_rewards()`: Computes discounted rewards backward through time

## Training Process

The training process coordinates multiple environments, experience collection, and network updates.

```mermaid
graph TD
    subgraph "A2C Training Flow"
        init["Initialize A2C_nn and Environments"] --> loop["Training Loop"]
        loop --> collect["Collect Experiences from All Environments"]
        collect --> calculate["Calculate Loss\n(Policy + Value + Entropy)"]
        calculate --> update["Update Network Parameters"]
        update --> loop
    end
```

Sources: [Week4/A2C.ipynb:243-295]()

Training algorithm steps:
1. Initialize the actor-critic network and create multiple environment instances
2. For each iteration:
   - Collect experiences from all environments
   - Calculate the combined loss using policy, value, and entropy components
   - Update the network using backpropagation and gradient clipping
   - Log performance metrics

## Hyperparameters

The implementation uses the following key hyperparameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| GAMMA | 0.95 | Discount factor for future rewards |
| LEARNING_RATE | 0.003 | Learning rate for Adam optimizer |
| ENTROPY_BETA | 0.01 | Coefficient for entropy regularization |
| N_ENVS | 40 | Number of parallel environments |
| CLIP_GRAD | 0.1 | Maximum gradient norm for clipping |
| MAX_ITER | 100000 | Maximum training iterations |

Sources: [Week4/A2C.ipynb:234-252]()

## Known Issues and Potential Improvements

The current implementation has several documented issues:

1. **Unstable Learning**: The reward plot shows unstable behavior during training
2. **Rapid Loss Decrease**: The loss decreases quickly but doesn't correlate with improved performance
3. **Policy Collapse**: The model sometimes converges to always selecting the same action

```mermaid
graph TD
    subgraph "Issues and Improvements"
        issues["Identified Issues"] --> unstable["Unstable Learning"]
        issues --> rapid["Rapidly Decreasing Loss"]
        issues --> collapse["Policy Collapse"]
        
        improvements["Potential Improvements"] --> separate["Separate Networks\nfor Actor and Critic"]
        improvements --> tuning["Hyperparameter Tuning"]
        improvements --> advantage["Better Advantage\nNormalization"]
    end
```

Sources: [Week4/A2C.ipynb:302-328]()

The notebook suggests using separate neural networks for actor and critic as a potential improvement.

## Implementation Details

Here's a summary of the key implementation components:

1. **Neural Network (`A2C_nn` class)**:
   - Shared feature extraction layer (64 neurons)
   - Policy head for action probabilities
   - Value head for state value estimation

2. **Environment Management (`Env` class)**:
   - Handles multiple environment instances
   - Collects experiences and calculates discounted rewards

3. **Loss Calculation (`calculate_loss` function)**:
   - Policy gradient loss
   - Value function loss
   - Entropy loss for exploration

4. **Training Loop**:
   - Collects experiences from multiple environments
   - Calculates loss components and updates network
   - Monitors and logs performance metrics

Sources: [Week4/A2C.ipynb:69-295]()

---

# Page: Proximal Policy Optimization (PPO)

# Proximal Policy Optimization (PPO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Week5/PPO.py](Week5/PPO.py)
- [Week5/README.md](Week5/README.md)
- [Week5/imgs/rew_walker.png](Week5/imgs/rew_walker.png)
- [Week5/imgs/walker_gif.gif](Week5/imgs/walker_gif.gif)

</details>



## Purpose and Scope

This document describes the Proximal Policy Optimization (PPO) implementation in the repository. PPO is an advanced policy gradient method developed by OpenAI that combines environment interaction sampling with the optimization of a clipped surrogate objective function. This implementation is specifically designed to solve the BipedalWalker environment in OpenAI Gym, but the algorithm can be applied to various continuous control tasks.

For information about basic policy gradient methods like REINFORCE and A2C, see [Policy Gradient Methods](#2.3).

## Algorithm Overview

Proximal Policy Optimization (PPO) addresses key challenges in policy gradient methods by ensuring stable updates while improving sample efficiency. The algorithm prevents destructively large policy updates by constraining the new policy to be close to the old one.

```mermaid
flowchart TD
    subgraph "PPO Algorithm Flow"
        direction TB
        A["Collect trajectories using current policy"] --> B["Compute advantages"]
        B --> C["Optimize surrogate objective"]
        C --> D["Clip policy updates to prevent large changes"]
        D --> E["Update policy and value networks"]
        E --> A
    end
```

Sources: [Week5/README.md:3-5](), [Week5/PPO.py:169-187]()

### Key Innovations

PPO introduces several innovations over previous policy gradient methods:

1. **Clipped Surrogate Objective**: Limits the size of policy updates to prevent destructively large changes
2. **Multiple Epochs of Updates**: Performs multiple optimization steps on the same data to improve sample efficiency
3. **Generalized Advantage Estimation (GAE)**: Uses a blended approach to estimate advantages, balancing bias and variance

The core of PPO is the clipped objective function:

L^CLIP(θ) = E[min(r_t(θ)A_t, clip(r_t(θ), 1-ε, 1+ε)A_t)]

Where:
- r_t(θ) is the ratio of the probability of taking action a_t under the new policy to that under the old policy
- A_t is the advantage estimate
- ε is the clipping parameter (typically 0.1 or 0.2)

Sources: [Week5/PPO.py:169-187]()

## System Architecture

The PPO implementation consists of several interconnected components:

```mermaid
graph TD
    subgraph "PPO System Architecture"
        direction TB
        
        P["A2C_policy"] --> |"Outputs actions"| E["Env"]
        V["A2C_value"] --> |"Estimates state values"| E
        E --> |"Generates experiences"| M["Memories"]
        M --> |"Used for training"| CALC["Compute PPO Loss"]
        CALC --> |"Update weights"| P
        CALC --> |"Update weights"| V
    end
```

Sources: [Week5/PPO.py:16-57](), [Week5/PPO.py:60-149](), [Week5/PPO.py:169-187]()

### Neural Network Design

The PPO implementation uses an actor-critic architecture with two separate networks:

1. **Policy Network (Actor)**: Outputs action means and standard deviations for the continuous action space
2. **Value Network (Critic)**: Estimates the value of states for advantage calculation

```mermaid
graph TD
    subgraph "Neural Network Architecture"
        direction TB
        
        input["Input: State"] --> p_net["Policy Network"]
        input --> v_net["Value Network"]
        
        p_net --> mean["Action Mean"]
        p_net --> logstd["Log Standard Deviation"]
        
        mean --> action["Action = mean + exp(logstd) * noise"]
        logstd --> action
        
        v_net --> value["State Value"]
        
        action --> env["Environment"]
        env --> reward["Reward"]
        reward --> advantage["Advantage Calculation"]
        value --> advantage
    end
```

Sources: [Week5/PPO.py:16-57]()

## Core Components and Implementation

### Policy Network

The policy network (`A2C_policy`) maps states to continuous actions using a neural network that outputs action means. The network consists of:

- Two hidden layers with 32 neurons each and ReLU activation
- An output layer that produces action means with tanh activation
- Learnable log standard deviations as parameters

Sources: [Week5/PPO.py:16-39]()

### Value Network

The value network (`A2C_value`) estimates the value of states:

- Two hidden layers with 32 neurons each and ReLU activation
- An output layer that produces a single scalar value estimate

Sources: [Week5/PPO.py:41-57]()

### Environment Wrapper

The `Env` class handles:

- Environment interactions
- Experience collection
- Advantage estimation using Generalized Advantage Estimation (GAE)

Sources: [Week5/PPO.py:60-149]()

### Memory Structure

Experiences are stored in a named tuple `Memory` with the following fields:

| Field | Description |
|-------|-------------|
| obs | Current observation/state |
| action | Action taken |
| new_obs | Resulting observation/state |
| reward | Reward received |
| done | Whether the episode ended |
| value | Estimated state value |
| adv | Calculated advantage |

Sources: [Week5/PPO.py:218]()

## Training Process

The PPO training process follows these steps:

```mermaid
flowchart LR
    subgraph "PPO Training Loop"
        direction TB
        
        A["Collect trajectories"] --> B["Compute advantages"]
        B --> C["Store old policy probabilities"]
        C --> D["Execute multiple PPO epochs"]
        D --> E["Update policy and value networks"]
        E --> F["Test agent performance"]
        F --> A
    end
```

Sources: [Week5/PPO.py:280-350]()

### Trajectory Collection

The agent interacts with the environment to collect experience trajectories:

1. The current policy is used to generate actions with added exploration noise
2. Actions, observations, rewards, and done flags are stored in memory
3. State values are estimated for advantage calculation

Sources: [Week5/PPO.py:84-129]()

### Advantage Estimation

Generalized Advantage Estimation (GAE) is used to calculate advantages:

1. For each timestep, compute the temporal difference error: δ = r_t + γV(s_{t+1}) - V(s_t)
2. Calculate advantages using GAE: A(s_t) = δ_t + (γλ)δ_{t+1} + ... + (γλ)^{T-t-1}δ_{T-1}
3. Add advantages to memories for training

Sources: [Week5/PPO.py:131-149]()

### Policy Update with Clipping

The policy is updated using the clipped PPO objective:

1. Compute the ratio of new and old policy probabilities
2. Clip the ratio to prevent large updates
3. Minimize the negative of the minimum of the clipped and unclipped objective
4. Update both policy and value networks using mini-batch gradient descent

Sources: [Week5/PPO.py:169-187](), [Week5/PPO.py:302-323]()

## Hyperparameters

The implementation uses the following key hyperparameters:

| Hyperparameter | Value | Description |
|----------------|-------|-------------|
| CLIP_EPS | 0.2 | Clipping parameter for PPO |
| GAMMA | 0.99 | Discount factor |
| GAE_LAMBDA | 0.95 | GAE smoothing parameter |
| TRAJECTORY_SIZE | 2049 | Number of steps to collect before updating |
| BATCH_SIZE | 64 | Mini-batch size for updates |
| PPO_EPOCHS | 7 | Number of epochs to train on each batch of data |
| POLICY_LR | 0.0004 | Learning rate for policy network |
| VALUE_LR | 0.001 | Learning rate for value network |

Sources: [Week5/PPO.py:220-243]()

## Results and Performance

The PPO implementation successfully learns to control the BipedalWalker environment. While the environment defines "solving" as achieving an average reward of 300 over 100 consecutive trials, the current implementation shows significant progress toward this goal.

Key performance metrics:
- Training gradually increases rewards over time
- The agent learns to maintain balance and navigate the terrain
- Performance can be further improved with hyperparameter tuning

The implementation includes a test function that periodically evaluates the agent's performance and saves the best-performing model.

Sources: [Week5/README.md:12-18](), [Week5/PPO.py:331-345]()

## Implementation Details

### Action Sampling

The agent samples actions from a normal distribution where:
- Mean is determined by the policy network
- Standard deviation is derived from learnable log standard deviations
- Actions are clipped to the range [-1, 1] to meet environment constraints

Sources: [Week5/PPO.py:92-99]()

### Loss Calculation

The implementation calculates two losses:
1. **Policy Loss**: The clipped PPO objective
2. **Value Loss**: Mean squared error between predicted and actual returns

These losses are used to update the respective networks separately.

Sources: [Week5/PPO.py:169-187]()

### Training Loop

The main training loop follows this procedure:
1. Collect experiences using the current policy
2. Compute old policy log probabilities for ratio calculation
3. Normalize advantages for stable training
4. For each PPO epoch:
   - Divide data into mini-batches
   - Calculate policy and value losses
   - Update networks with gradient descent
5. Periodically test the agent and save the best model

Sources: [Week5/PPO.py:280-350]()

---

# Page: Evolution Strategies (ES)

# Evolution Strategies (ES)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Week6/ES.py](Week6/ES.py)
- [Week6/README.md](Week6/README.md)
- [Week6/imgs/LunarLanderContinuous.gif](Week6/imgs/LunarLanderContinuous.gif)
- [Week6/imgs/plot_rewards.PNG](Week6/imgs/plot_rewards.PNG)

</details>



## Purpose and Overview

This page documents the Evolution Strategies (ES) implementation in the repository, which provides an alternative approach to traditional Markov Decision Process (MDP) based reinforcement learning algorithms. The implementation follows the OpenAI paper ["Evolution Strategies as a Scalable Alternative to Reinforcement Learning"](https://arxiv.org/pdf/1703.03864.pdf) and is designed to demonstrate ES's applicability and competitiveness on the LunarLander environment.

Unlike policy gradient methods covered in [Policy Gradient Methods](#2.3) or [Proximal Policy Optimization](#2.4), ES takes a fundamentally different approach to solving reinforcement learning problems by using evolutionary optimization rather than gradient-based learning.

Sources: [Week6/README.md:1-4](), [Week6/ES.py:1-239]()

## ES Algorithm Fundamentals

Evolution Strategies is a black-box optimization technique that evolves a population of parameter vectors to maximize a fitness function. In the context of reinforcement learning, ES:

1. Treats the policy parameters (neural network weights) as the evolving entity
2. Uses episode returns as the fitness function
3. Applies random perturbations (mutations) to parameters
4. Updates parameters based on the performance of perturbed policies

The approach offers several advantages over traditional RL methods:
- Robust exploration through parameter-space noise
- High parallelizability with minimal communication overhead
- Simpler implementation without complex replay buffers or value functions
- Reduced sensitivity to hyperparameters and reward sparsity

**Evolution Strategies Algorithm High-Level Workflow**

```mermaid
flowchart TD
    subgraph "Evolution Strategies Algorithm"
        Init["Initialize policy parameters θ"] --> MainLoop["Main ES Loop"]
        
        MainLoop --> Sample["Sample noise vectors εᵢ"]
        Sample --> Evaluate["Evaluate perturbed policies θ + σεᵢ"]
        Evaluate --> Compute["Compute weighted average update"]
        Compute --> Update["Update policy parameters θ"]
        Update --> Continue{{"Continue?"}}
        Continue -->|"Yes"| MainLoop
        Continue -->|"No"| End["Return optimized policy"]
    end
```

Sources: [Week6/README.md:3-10](), [Week6/ES.py:149-239]()

## Implementation Architecture

The ES implementation in this repository consists of several key components: a neural network policy, noise sampling functionality, distributed workers for parallel evaluation, and a centralized controller.

**System Architecture Overview**

```mermaid
flowchart TD
    subgraph "ES Implementation Architecture"
        Actor["NeuralNetwork\n(actor)"] --> Optimizer["optimizer\n(Adam)"]
        
        Params["params_queue"] --> Workers["worker processes (MAX_WORKERS)"]
        Workers --> Results["output_queue"]
        
        Results --> Controller["Central Controller\n(Main Loop)"]
        Controller --> NoiseGen["sample_noise()"]
        NoiseGen --> NormRank["normalized_rank()"]
        NormRank --> Optimizer
        Optimizer --> Actor
        
        Workers --> Sampler["sample_noise()"]
        Workers --> Evaluator["evaluate_noisy_net()"]
        Evaluator --> Simulator["evaluate_neuralnet()"]
        Simulator --> LunarLander["LunarLanderContinuous-v2\n(env)"]
    end
```

Sources: [Week6/ES.py:17-120](), [Week6/ES.py:149-239]()

### Neural Network Model

The policy is represented by a neural network defined in the `NeuralNetwork` class that maps observations to continuous actions. It's designed specifically for the LunarLander environment's continuous action space.

```mermaid
classDiagram
    class NeuralNetwork {
        +init(input_shape, n_actions)
        +mlp: Sequential
        +mean_l: Linear
        +var_l: Linear
        +logstd: Parameter
        +forward(x): tensor
    }
```

The neural network architecture:
- Input layer with size matching the observation space
- Hidden layers (32 neurons with tanh activation)
- Output layer with size matching the action space
- Outputs are processed through a tanh activation for bounded actions

Sources: [Week6/ES.py:17-40]()

### Noise Sampling and Evaluation

A critical component of ES is how it generates and evaluates noise perturbations to the policy parameters.

```mermaid
flowchart LR
    NN["Neural Network\nParameters"] --> SampleNoise["sample_noise()"]
    SampleNoise --> NoiseVectors["Noise Vectors\n(Gaussian)"]
    
    NoiseVectors --> PosNoise["Positive Noise\nθ + σε"]
    NoiseVectors --> NegNoise["Negative Noise\nθ - σε"]
    
    PosNoise --> EvalNoisy["evaluate_noisy_net()"]
    NegNoise --> EvalNoisy
    
    EvalNoisy --> EvalNN["evaluate_neuralnet()"]
    EvalNN --> Rewards["Episode Rewards"]
```

Key functions:
- `sample_noise()`: Generates random Gaussian noise for each neural network parameter
- `evaluate_neuralnet()`: Evaluates the neural network by running it in the environment
- `evaluate_noisy_net()`: Applies noise to the neural network and evaluates it

Sources: [Week6/ES.py:43-90]()

### Parallel Worker Model

The implementation uses a multiprocessing approach to parallelize policy evaluation, which is a key advantage of ES.

```mermaid
flowchart TD
    subgraph "Parallel Worker Model"
        Main["Main Process"] --> ParamsQ["params_queue"]
        ParamsQ --> Worker1["worker process 1"]
        ParamsQ --> Worker2["worker process 2"]
        ParamsQ --> WorkerN["worker process N"]
        
        Worker1 --> OutputQ["output_queue"]
        Worker2 --> OutputQ
        WorkerN --> OutputQ
        OutputQ --> Main
        
        Worker1 --> Eval1["evaluate_noisy_net()\n(positive and negative noise)"]
        Worker2 --> Eval2["evaluate_noisy_net()\n(positive and negative noise)"]
        WorkerN --> EvalN["evaluate_noisy_net()\n(positive and negative noise)"]
        
        Eval1 --> SendSeed1["Send (rewards, seed)"]
        Eval2 --> SendSeed2["Send (rewards, seed)"]
        EvalN --> SendSeedN["Send (rewards, seed)"]
        
        SendSeed1 --> OutputQ
        SendSeed2 --> OutputQ
        SendSeedN --> OutputQ
    end
```

Each worker:
1. Receives policy parameters from the main process
2. Generates random seeds and uses them to sample noise
3. Evaluates the perturbed policy with both positive and negative noise (mirrored sampling)
4. Returns the rewards and seed back to the main process

Sources: [Week6/ES.py:92-120](), [Week6/ES.py:171-177](), [Week6/ES.py:184-204]()

### Training Loop

The main training loop coordinates the workers and performs policy updates.

```mermaid
flowchart TD
    subgraph "Main Training Loop"
        Start["Start Iteration"] --> SendParams["Send actor parameters to workers"]
        SendParams --> GetResults["Collect rewards and seeds from workers"]
        GetResults --> Resample["Resample noise using seeds"]
        Resample --> NormalizeRank["Normalize rewards using rank"]
        NormalizeRank --> ComputeUpdate["Compute parameter updates"]
        ComputeUpdate --> OptimizerStep["Apply updates with optimizer"]
        OptimizerStep --> NextIter["Next Iteration"]
        NextIter --> Start
    end
```

The loop:
1. Distributes the current policy parameters to all workers
2. Collects rewards and seeds from the workers
3. Uses the seeds to regenerate the noise vectors
4. Normalizes the rewards using rank-based normalization
5. Computes parameter updates based on weighted rewards and noise
6. Applies the updates using the Adam optimizer

Sources: [Week6/ES.py:179-227]()

## Key Features

### Mirrored Sampling

Mirrored sampling is a variance reduction technique that evaluates both θ + σε and θ - σε (positive and negative noise) for each sampled noise vector.

```mermaid
flowchart LR
    Noise["Noise Vector ε"] --> PosNoise["Policy with Positive Noise\nθ + σε"]
    Noise --> NegNoise["Policy with Negative Noise\nθ - σε"]
    PosNoise --> PosReward["Positive Noise Reward"]
    NegNoise --> NegReward["Negative Noise Reward"]
    PosReward --> Update["Policy Update"]
    NegReward --> Update
```

This technique:
- Reduces variance in the gradient estimate
- Improves sample efficiency
- Exploits the symmetry of perturbations

In the code, this is implemented in the `worker` function that evaluates both positive and negative noise versions for each noise sample.

Sources: [Week6/ES.py:92-120](), [Week6/README.md:8]()

### Normalized Rank

Instead of using raw rewards, this implementation uses normalized rank-based fitness shaping to make the algorithm robust to reward scaling.

```mermaid
flowchart LR
    Rewards["Raw Rewards"] --> RankData["ss.rankdata()"]
    RankData --> Normalize["Normalize to [-0.5, 0.5]"]
    Normalize --> NormalizedRewards["Normalized Rewards"]
```

The `normalized_rank` function:
1. Ranks the rewards (using scipy's rankdata)
2. Normalizes the ranks to the range [-0.5, 0.5]
3. Makes the updates invariant to reward scaling and outliers

This makes the algorithm less sensitive to reward scaling and more robust to outliers in the reward distribution.

Sources: [Week6/ES.py:123-130](), [Week6/README.md:9]()

### Communication Strategy

The implementation uses a novel communication strategy based on common random numbers to minimize communication bandwidth.

```mermaid
flowchart TD
    subgraph "Communication Strategy"
        Worker["Worker"] --> GenerateSeed["Generate random seed"]
        GenerateSeed --> SeedNoise["Use seed to generate noise"]
        SeedNoise --> EvaluatePolicy["Evaluate policy with noise"]
        EvaluatePolicy --> SendResults["Send (rewards, seed) to main process"]
        
        SendResults --> Main["Main Process"]
        Main --> RecreateNoise["Recreate identical noise using seed"]
        RecreateNoise --> UpdatePolicy["Update policy parameters"]
    end
```

Instead of sending full noise vectors (which would be large for neural networks with many parameters), the system:
1. Generates a random seed in each worker
2. Uses the seed to generate the noise
3. Sends back only the seed and resulting rewards
4. The main process recreates the identical noise using the same seed

This significantly reduces communication overhead, making the system more scalable.

Sources: [Week6/ES.py:92-120](), [Week6/ES.py:184-204](), [Week6/README.md:7]()

## Results and Performance

The ES implementation was tested on the LunarLanderContinuous-v2 environment and successfully solved it after approximately 650 iterations. Since each iteration uses 100 sample games, this means the algorithm solved the environment after about 65,000 game experiences.

The reward progression shows that ES steadily improves performance over time, eventually achieving consistent successful landings.

![LunarLander results](imgs/plot_rewards.PNG)

The visualization shows the trained agent successfully landing the lunar module, demonstrating that ES is indeed a viable alternative to traditional RL methods for this type of continuous control task.

Sources: [Week6/README.md:16-22](), [Week6/imgs/plot_rewards.PNG]()

## Usage

To run the ES implementation:

1. Install the required dependencies:
   - gym, torch, tensorboardX, and other required libraries
   - Box2D for the LunarLander environment

2. Run the implementation with default hyperparameters:
   - STD_NOISE = 0.05 (standard deviation of the noise)
   - BATCH_SIZE = 100 (number of noise samples per iteration)
   - LEARNING_RATE = 0.01 (learning rate for the Adam optimizer)
   - MAX_ITERATIONS = 10000 (maximum number of iterations)
   - MAX_WORKERS = 4 (number of parallel workers)

3. Monitor training progress using tensorboard:
   ```
   tensorboard --logdir content/runs --host localhost
   ```

The system will automatically save videos of test episodes at regular intervals to visualize learning progress.

Sources: [Week6/README.md:25-35](), [Week6/ES.py:133-145](), [Week6/ES.py:239]()

---

# Page: Model-Based Reinforcement Learning

# Model-Based Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Week7/README.md](Week7/README.md)
- [Week7/imgs/animation.gif](Week7/imgs/animation.gif)
- [Week7/imgs/pseudocode.png](Week7/imgs/pseudocode.png)
- [Week7/model_based.py](Week7/model_based.py)

</details>



Model-based reinforcement learning (MB-RL) is an approach where an agent learns a model of the environment dynamics and reward function, then uses this model for planning future actions. This page documents the MB-RL implementation in the repository, which applies this approach to the RoboschoolAnt environment.

## Overview

The implementation is based on the approach described in Section IV of [this paper](https://arxiv.org/pdf/1708.02596.pdf) with several adaptations:

- Uses Roboschool instead of Mujoco
- Learns both the environment dynamics and reward function using separate neural networks
- Adapts hyperparameters for the RoboschoolAnt environment

The key advantage of model-based methods is that they are generally more sample-efficient than model-free approaches, although this can come at the cost of performance if the learned model is imperfect.

Sources: [Week7/README.md:1-9]()

## System Architecture

```mermaid
flowchart TD
    subgraph "Model-Based RL System"
        A["Environment"] --> B["Data Collection"]
        B --> C["Dataset"]
        C --> D["Model Training"]
        D --> E["Environment Models"]
        E --> F["Planning/Control"]
        F --> A
    end
```

The system follows a cyclical process:
1. Collect data from environment interactions
2. Train models to predict environment dynamics and rewards
3. Use trained models for planning to select optimal actions
4. Interact with the environment using these actions
5. Repeat the process with newly collected data

Sources: [Week7/model_based.py:358-408](), [Week7/README.md:10-14]()

## Key Components

### Neural Network Models

Two separate neural networks are used:

```mermaid
flowchart LR
    subgraph "NNDynamicModel"
        I1["Input: State + Action"] --> FC1["Linear(input_dim, 512)"]
        FC1 --> BN1["BatchNorm1d(512)"]
        BN1 --> R1["ReLU"]
        R1 --> FC2["Linear(512, 256)"]
        FC2 --> BN2["BatchNorm1d(256)"]
        BN2 --> R2["ReLU"]
        R2 --> FC3["Linear(256, obs_output_dim)"]
        FC3 --> O1["Output: State Delta"]
    end
    
    subgraph "NNRewardModel"
        I2["Input: State + Action"] --> FC4["Linear(input_dim, 512)"]
        FC4 --> BN3["BatchNorm1d(512)"]
        BN3 --> R3["ReLU"]
        R3 --> FC5["Linear(512, 256)"]
        FC5 --> BN4["BatchNorm1d(256)"]
        BN4 --> R4["ReLU"]
        R4 --> FC6["Linear(256, reward_output_dim)"]
        FC6 --> O2["Output: Reward"]
    end
```

1. **Dynamics Model (`NNDynamicModel`)**: 
   - Predicts the change in state (s_t+1 - s_t) given the current state and action
   - Defined as a 3-layer MLP with batch normalization

2. **Reward Model (`NNRewardModel`)**:
   - Predicts the expected reward given the current state and action
   - Uses a similar architecture to the dynamics model but outputs a single value

Sources: [Week7/model_based.py:26-65]()

### Data Collection Process

Data collection happens in two phases:

1. **Initial Random Exploration**:
   - Function: `gather_random_trajectories`
   - Collects experiences by taking random actions
   - Creates an initial dataset to bootstrap model learning

2. **Model-Guided Exploration**:
   - Collects additional data using the trained models
   - Actions are selected using the multi_model_based_control planning method
   - New experiences are added to the dataset

Sources: [Week7/model_based.py:67-94](), [Week7/model_based.py:371-407]()

### Model Training

The training process for both neural network models is implemented in the `train_dyna_model` function:

```mermaid
flowchart TD
    A["Combine random + RL datasets"] --> B["Split into train/validation"]
    B --> C["Standardize inputs/outputs"]
    C --> D["Train models on mini-batches"]
    D --> E["Evaluate validation loss"]
    E --> F["Return trained models and scalers"]
```

Key aspects of model training:
- Models are trained in a supervised manner to minimize Mean Squared Error
- Inputs and outputs are standardized using `StandardScaler`
- Mini-batch training with Adam optimizer
- Gaussian noise is added to inputs during training for regularization (scale=0.001)
- Models are evaluated on a validation set

Sources: [Week7/model_based.py:104-249]()

### Planning/Control

The planning process uses a random-sampling shooting method implemented in the `multi_model_based_control` function:

```mermaid
flowchart TD
    A["Current State"] --> B["Generate multiple action sequences"]
    B --> C["Roll out each sequence using models"]
    C --> D["Calculate cumulative reward for each sequence"]
    D --> E["Select sequence with highest reward"]
    E --> F["Return first action of best sequence"]
```

For planning:
1. Generate `NUM_ACTIONS_SEQUENCES` (20,000) random action sequences
2. Simulate each sequence for `HORIZION_LENGTH` (10) steps using the learned models
3. Compute cumulative predicted reward for each sequence
4. Select the first action from the sequence with the highest predicted reward

This approach is computationally efficient and works well with learned models that may have inaccuracies.

Sources: [Week7/model_based.py:252-305]()

## Training Loop

The main training loop iteratively improves the models and policy:

```mermaid
flowchart TD
    A["Initialize random dataset"] --> B["Begin aggregation iterations"]
    B --> C["Train dynamics & reward models"]
    C --> D["Reset environment"]
    D --> E["Execute planning loop"]
    E --> F["Take actions in environment"]
    F --> G["Add new experiences to dataset"]
    G -->|"Repeat for STEPS_PER_AGGR steps"| E
    G -->|"When done"| H["Next aggregation iteration"]
    H -->|"Repeat for AGGR_ITER iterations"| C
```

Key hyperparameters:
- `AGGR_ITER`: Number of aggregation iterations (3)
- `STEPS_PER_AGGR`: Steps per aggregation (20,000)
- `NUM_RAND_TRAJECTORIES`: Initial random trajectories (1,000)
- `TRAIN_ITER_MODEL`: Training iterations for models (55)
- `NUM_ACTIONS_SEQUENCES`: Action sequences for planning (20,000)
- `HORIZION_LENGTH`: Planning horizon (10)

Sources: [Week7/model_based.py:335-408](), [Week7/model_based.py:310-328]()

## Results and Performance

The implementation has been tested on the RoboschoolAnt-v1 environment, achieving a mean reward of about 800 after playing 10,000 games with random actions. The algorithm demonstrates the sample efficiency characteristic of model-based methods.

Sources: [Week7/README.md:18-24]()

## Practical Implementation Flow

The step-by-step process of the implementation follows this pseudocode:

```
1. Collect random trajectories to create initial dataset
2. For each aggregation iteration:
   a. Train dynamics and reward models on dataset
   b. For steps in STEPS_PER_AGGR:
      i. Use models to plan optimal action
      ii. Take action in environment
      iii. Add new experience to dataset
3. Return trained models and policy
```

This matches the algorithm described in the original paper's pseudocode, with the addition of the separate reward model.

Sources: [Week7/README.md:10-14](), [Week7/model_based.py:335-408]()

## Data Processing Details

An important aspect of this implementation is the data preprocessing:

1. Input features are standardized using `StandardScaler`
2. Output features (next state deltas and rewards) are also standardized
3. For dynamics model, the target is the state difference (s_t+1 - s_t) rather than absolute state
4. When using the models for planning, predictions must be transformed back using inverse_transform

This preprocessing improves training stability and model performance.

Sources: [Week7/model_based.py:154-170](), [Week7/model_based.py:284-286]()

---

# Page: Environments

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/logo6.png](images/logo6.png)

</details>



This page provides an overview of the various environments used within the repository for testing and evaluating different reinforcement learning algorithms. Each environment presents unique challenges and characteristics, making them suitable for specific learning algorithms as part of the 60-day reinforcement learning challenge curriculum.

For information about the algorithms applied to these environments, see [Algorithms](#2).

## Core Concepts

In reinforcement learning, environments represent the worlds in which agents interact. They define:

1. **State Space**: The set of possible observations an agent can receive
2. **Action Space**: The set of possible actions an agent can take
3. **Reward Function**: How the agent is rewarded or penalized
4. **Transition Dynamics**: How states change based on actions

All environments in this repository follow the OpenAI Gym interface, which provides a standardized way for agents to interact with environments.

## Environment-Agent Interface

The diagram below illustrates the standard interaction pattern between agents and environments:

```mermaid
flowchart LR
    agent["Agent"] -->|"action"| env["Environment"]
    env -->|"state, reward, done, info"| agent
    agent -->|"updates"| policy["Policy/Value Function"]
    policy -->|"action selection"| agent
```

Sources:
- README.md

## Environment Progression

The repository follows a curriculum that pairs specific environments with algorithms in increasing complexity:

```mermaid
flowchart LR
    flake["FrozenLake"] -->|"Week 2: Q-learning"| pong["Atari Pong"]
    pong -->|"Week 3: DQN"| pole["CartPole"]
    pole -->|"Week 4: Policy Gradients"| walker["BipedalWalker"]
    walker -->|"Week 5: PPO"| lander["LunarLander"]
    lander -->|"Week 6: Evolution Strategies"| ant["RoboschoolAnt"]
```

Sources:
- README.md

## Environment Characteristics

Each environment has different characteristics that make it suitable for demonstrating specific reinforcement learning concepts and algorithms:

| Environment    | State Space   | Action Space  | Algorithm Used           | Week |
|----------------|---------------|---------------|--------------------------|------|
| FrozenLake     | Discrete      | Discrete      | Q-Learning               | 2    |
| Atari Pong     | Image (Pixels)| Discrete      | DQN and variants         | 3    |
| CartPole       | Continuous    | Discrete      | REINFORCE & A2C          | 4    |
| BipedalWalker  | Continuous    | Continuous    | PPO                      | 5    |
| LunarLander    | Continuous    | Continuous/Discrete | Evolution Strategies     | 6    |
| RoboschoolAnt  | Continuous    | Continuous    | Model-Based RL           | 7    |

Sources:
- README.md

## Environment Implementation Details

```mermaid
flowchart TD
    subgraph "OpenAI Gym Environments"
        direction LR
        gym["gym.Env Base Class"] --> flake["FrozenLake-v0"]
        gym --> atari["AtariEnv"]
        gym --> pole["CartPole-v0"]
        gym --> walker["BipedalWalker-v2"]
        gym --> lander["LunarLander-v2"]
        gym --> robo["RoboschoolAnt-v1"]
        
        atari --> wrappers["AtariWrappers"]
        wrappers --> pong["PongNoFrameskip-v4"]
    end
    
    subgraph "Repository Implementation"
        direction TB
        qlearn["Q-learning (Week2)"] --> flake
        dqn["DQN (Week3)"] --> pong
        pg["Policy Gradients (Week4)"] --> pole
        ppo["PPO (Week5)"] --> walker
        es["Evolution Strategies (Week6)"] --> lander
        mbrl["Model-Based RL (Week7)"] --> robo
    end
```

Sources:
- README.md

## Environment Details

### FrozenLake

A grid-world environment where the agent must navigate from the start to a goal without falling into holes.

- **State Space**: 16 discrete states (4x4 grid)
- **Action Space**: 4 discrete actions (left, down, right, up)
- **Challenge**: Slippery dynamics make optimal paths difficult
- **Implementation**: Used in Week 2 for demonstrating tabular Q-learning

**For more details, see [FrozenLake (Q-Learning)](#3.1)**

Sources:
- Week2/frozenlake_Qlearning.ipynb

### Atari Games (Pong)

The classic Atari game Pong, where the agent controls a paddle to bounce a ball back to an opponent.

- **State Space**: Raw pixel inputs (preprocessed with wrappers)
- **Action Space**: Discrete game actions
- **Challenge**: Learning directly from high-dimensional visual inputs
- **Implementation**: Used in Week 3 for Deep Q-Network and its variants

**For more details, see [Atari Games (DQN)](#3.2)**

Sources:
- Week3/

### CartPole

A pole balancing on a cart, where the agent must move the cart to keep the pole upright.

- **State Space**: 4 continuous values (cart position, velocity, pole angle, pole angular velocity)
- **Action Space**: 2 discrete actions (move left, move right)
- **Challenge**: Balance the pole for as long as possible
- **Implementation**: Used in Week 4 for REINFORCE and A2C algorithms

**For more details, see [CartPole (Policy Gradients)](#3.3)**

Sources:
- Week4/

### BipedalWalker

A robot with two legs that must learn to walk efficiently.

- **State Space**: Continuous values representing joint positions, velocities, and lidar readings
- **Action Space**: Continuous actions for joint torques
- **Challenge**: Coordinating multiple joints for smooth walking
- **Implementation**: Used in Week 5 for PPO algorithm

**For more details, see [BipedalWalker (PPO)](#3.4)**

Sources:
- Week5/

### LunarLander

A spacecraft that must land safely on a landing pad.

- **State Space**: 8 continuous values (position, velocity, angle, etc.)
- **Action Space**: Continuous or discrete depending on version (main engine, side thrusters)
- **Challenge**: Landing safely with limited fuel and complex physics
- **Implementation**: Used in Week 6 for Evolution Strategies

**For more details, see [LunarLander (ES)](#3.5)**

Sources:
- Week6/

### RoboschoolAnt

A 3D robot with multiple joints that must learn to walk efficiently.

- **State Space**: High-dimensional continuous values (joint positions, velocities, etc.)
- **Action Space**: Continuous actions for joint torques
- **Challenge**: Learning coordinated movement with many degrees of freedom
- **Implementation**: Used in Week 7 for Model-Based Reinforcement Learning

**For more details, see [RoboschoolAnt (Model-Based RL)](#3.6)**

Sources:
- Week7/

## Environment Wrappers

For certain environments, especially Atari games, the repository uses wrappers to preprocess observations, modify rewards, or handle frame skipping. These wrappers help standardize the environment interface and make learning more efficient.

```mermaid
flowchart TD
    env["Original Environment"] --> wrap1["FrameStack Wrapper"]
    wrap1 --> wrap2["Reward Clipping Wrapper"]
    wrap2 --> wrap3["Observation Preprocessing"]
    wrap3 --> agent["Agent"]
    
    subgraph "Example: Atari Wrappers"
        direction LR
        raw["Raw Atari Frames"] --> gray["Grayscale Conversion"]
        gray --> resize["Resize (84x84)"]
        resize --> stack["Stack 4 Frames"]
        stack --> norm["Normalize Values"]
    end
```

Sources:
- README.md

## Using Environments in the Repository

Each environment is integrated with its corresponding algorithm implementation in the weekly project folders. The repository follows a standard pattern for environment initialization and interaction:

1. **Environment Setup**: Create and configure the environment
2. **Agent Initialization**: Initialize the agent with environment parameters
3. **Training Loop**: Run episodes where the agent interacts with the environment
4. **Evaluation**: Test the trained agent's performance

This pattern is consistent across all projects, with environment-specific adaptations where needed.

Sources:
- README.md

---

# Page: FrozenLake (Q-Learning)

# FrozenLake (Q-Learning)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Week2/frozenlake_Qlearning.ipynb](Week2/frozenlake_Qlearning.ipynb)
- [Week2/img/Q_function.png](Week2/img/Q_function.png)
- [Week2/img/frozenlake_v0.png](Week2/img/frozenlake_v0.png)
- [Week2/img/short_diag.jpg](Week2/img/short_diag.jpg)

</details>



This page details the implementation of tabular Q-learning on the FrozenLake environment from OpenAI Gym. The implementation uses a simple tabular representation of the Q-function and epsilon-greedy exploration strategy to solve this classic grid world problem. For more advanced Deep Q-Learning methods, see [Deep Q-Networks (DQN)](#2.2).

## Environment Overview

The FrozenLake environment is a 4x4 grid world from the OpenAI Gym library. In this environment, the agent must navigate from the starting position (top-left) to the goal (bottom-right) without falling into holes. The surface is slippery, introducing stochasticity into the environment dynamics.

**FrozenLake Grid Layout**

```mermaid
graph TD
    subgraph "FrozenLake-v0 4x4 Grid"
        S["Start (S)"] --- F1["Frozen (F)"]
        F1 --- F2["Frozen (F)"]
        F2 --- F3["Frozen (F)"]
        
        S --- F4["Frozen (F)"]
        F4 --- H1["Hole (H)"]
        H1 --- F5["Frozen (F)"]
        
        F4 --- F6["Frozen (F)"]
        F6 --- F7["Frozen (F)"]
        F7 --- H2["Hole (H)"]
        
        F6 --- H3["Hole (H)"]
        H3 --- F8["Frozen (F)"]
        F8 --- G["Goal (G)"]
    end
```

**Environment Properties:**
- **State Space**: 16 discrete states (grid positions)
- **Action Space**: 4 discrete actions (left, right, up, down)
- **Rewards**: +1 for reaching the goal, 0 otherwise
- **Dynamics**: Stochastic (slippery surface)

Sources: [Week2/frozenlake_Qlearning.ipynb:31-37]()

## Q-Learning Algorithm Overview

Q-Learning is a model-free reinforcement learning algorithm that learns the value of taking a specific action in a specific state. It updates a Q-table that stores these state-action values based on the reward received and the estimated future rewards.

**Q-Learning Update Rule**

The Q-value for a state-action pair is updated using the formula:

Q(s, a) = Q(s, a) + α[r + γ·max<sub>a'</sub>Q(s', a') - Q(s, a)]

Where:
- Q(s, a) is the current Q-value
- α is the learning rate
- r is the reward received
- γ is the discount factor
- max<sub>a'</sub>Q(s', a') is the maximum Q-value for the next state
- The term [r + γ·max<sub>a'</sub>Q(s', a') - Q(s, a)] is known as the TD error or Q-error

**Q-Learning Algorithm Pipeline**

```mermaid
flowchart TD
    init["Initialize Q-table with zeros"] --> interact["Agent interacts with environment"]
    interact --> observe["Observe reward and next state"]
    observe --> update["Update Q-value using Q-learning rule"]
    update --> select["Select next action using policy"]
    select --> interact
    
    subgraph "Action Selection"
        eps["Epsilon-greedy policy"]
        greedy["Greedy policy (for testing)"]
    end
    
    select --> eps
    test["Test agent periodically"] --> greedy
```

Sources: [Week2/frozenlake_Qlearning.ipynb:13-27](), [Week2/frozenlake_Qlearning.ipynb:107-136]()

## Implementation Details

### Q-Table Representation

The Q-table is implemented as a Python dictionary (specifically `collections.defaultdict`) where the keys are (state, action) pairs and the values are the corresponding Q-values. This provides a simple and efficient way to store and access Q-values.

```mermaid
graph TD
    subgraph "Q-Table Structure"
        state_action["(state, action) pairs"] --> qvalues["Q-values"]
        table["{(0,0): 0.1, (0,1): 0.2, ...}"]
    end
```

Sources: [Week2/frozenlake_Qlearning.ipynb:254-255]()

### Action Selection Policies

Two policies are implemented for action selection:

1. **Epsilon-Greedy Policy**: Used during training to balance exploration and exploitation
   - With probability ε, selects a random action (exploration)
   - With probability 1-ε, selects the action with the highest Q-value (exploitation)
   - ε decays over time to reduce exploration as the agent learns

2. **Greedy Policy**: Used during testing to evaluate the agent's performance
   - Always selects the action with the highest Q-value

```mermaid
flowchart TD
    subgraph "select_eps_greedy_action"
        eps_start["Get best action from Q-table"]
        eps_rand["Generate random number"]
        eps_check{"Random < epsilon?"}
        eps_explore["Select random action"]
        eps_exploit["Return best action"]
        
        eps_start --> eps_rand --> eps_check
        eps_check -->|"Yes"| eps_explore
        eps_check -->|"No"| eps_exploit
    end
    
    subgraph "select_greedy_action"
        greedy_start["Get best action from Q-table"]
        greedy_return["Return best action"]
        
        greedy_start --> greedy_return
    end
    
    subgraph "best_action_value"
        find["Find action with highest Q-value"]
        return["Return max value and action"]
        
        find --> return
    end
    
    select_eps_greedy_action -->|"Uses"| best_action_value
    select_greedy_action -->|"Uses"| best_action_value
```

Sources: [Week2/frozenlake_Qlearning.ipynb:69-105]()

### Q-Value Update

The Q-value update function implements the Q-learning update rule. It takes the current state, action, reward, and next state, and updates the Q-value accordingly.

```mermaid
flowchart TD
    subgraph "Q_learning function"
        get_best["Get best value from next state"]
        calc_target["Calculate Q-target value"]
        calc_error["Calculate Q-error"]
        update["Update Q-value"]
        
        get_best --> calc_target
        calc_target --> calc_error
        calc_error --> update
    end
```

Sources: [Week2/frozenlake_Qlearning.ipynb:119-135]()

### Training and Testing Process

The training process involves:
1. Initializing the Q-table
2. Repeatedly interacting with the environment
3. Selecting actions using the epsilon-greedy policy
4. Updating Q-values based on rewards and next states
5. Periodically testing the agent's performance
6. Decaying epsilon over time

```mermaid
flowchart TD
    subgraph "Training Loop"
        init["Initialize Q-table and epsilon"]
        interact["Select action and interact with environment"]
        update["Update Q-value"]
        decay["Decay epsilon"]
        test{"Test period?"}
        evaluate["Test agent performance"]
        reset["Reset environment"]
        increment["Increment games count"]
        check{"Reached MAX_GAMES?"}
        
        init --> interact --> update --> decay --> test
        test -->|"Yes"| evaluate --> reset
        test -->|"No"| reset
        reset --> increment --> check
        check -->|"No"| interact
        check -->|"Yes"| end["End training"]
    end
```

Sources: [Week2/frozenlake_Qlearning.ipynb:242-286]()

### Hyperparameters

The implementation uses several key hyperparameters:

| Hyperparameter | Value | Description |
|----------------|-------|-------------|
| GAMMA | 0.95 | Discount factor for future rewards |
| EPS_DECAY_RATE | 0.9993 | Rate at which epsilon decays |
| LEARNING_RATE | 0.8 | Learning rate for Q-value updates |
| TEST_EPISODES | 100 | Number of episodes for testing |
| MAX_GAMES | 15000 | Maximum number of training games |

Sources: [Week2/frozenlake_Qlearning.ipynb:188-199]()

## System Components and Data Flow

The implementation consists of several interacting components:

```mermaid
graph TD
    subgraph "FrozenLake Q-Learning System"
        env["OpenAI Gym Environment"]
        agent["Q-Learning Agent"]
        qtable["Q-Table (defaultdict)"]
        policies["Action Selection Policies"]
        
        agent -->|"Selects actions"| policies
        policies -->|"Consult"| qtable
        policies -->|"Return action"| agent
        agent -->|"Takes action"| env
        env -->|"Returns state, reward, done"| agent
        agent -->|"Updates"| qtable
    end
```

Sources: [Week2/frozenlake_Qlearning.ipynb:242-286]()

## Results and Performance

The implementation shows how the agent's performance improves over time as it learns the optimal policy. The test rewards graph indicates the agent eventually achieves a success rate of around 75-80%.

The implementation demonstrates key challenges in reinforcement learning:
- The need for exploration in the early stages
- The trade-off between exploration and exploitation
- The effect of stochasticity in the environment
- The importance of proper hyperparameter tuning

```mermaid
graph LR
    subgraph "Learning Progress Characteristics"
        initial["Initial random behavior"]
        exploration["High exploration phase"]
        learning["Improving performance"]
        convergence["Policy convergence"]
        
        initial --> exploration --> learning --> convergence
    end
```

Sources: [Week2/frozenlake_Qlearning.ipynb:207-239]()

## Relation to Other Algorithms

Q-Learning is a foundational algorithm in reinforcement learning. This tabular implementation serves as an introduction to more complex methods:

```mermaid
flowchart LR
    subgraph "Reinforcement Learning Progression"
        tabular["Tabular Q-Learning"]
        fn_approx["Function Approximation"]
        dqn["Deep Q-Networks"]
        policy["Policy Gradient Methods"]
        
        tabular -->|"Extension to continuous state spaces"| fn_approx
        fn_approx -->|"Neural network representation"| dqn
        dqn -->|"Direct policy optimization"| policy
    end
```

Sources: [Week2/frozenlake_Qlearning.ipynb:13-27]()

## Summary

This implementation demonstrates:
1. The tabular Q-learning algorithm on a discrete environment
2. The use of epsilon-greedy exploration strategy
3. How to represent and update a Q-table
4. The training and evaluation process for a reinforcement learning agent

The FrozenLake environment serves as an ideal testbed for understanding basic reinforcement learning concepts due to its simplicity and discrete nature. This implementation provides a foundation before moving to more complex environments and algorithms like Deep Q-Networks.

Sources: [Week2/frozenlake_Qlearning.ipynb:1-325]()

---

# Page: Atari Games (DQN)

# Atari Games (DQN)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Week3/README.md](Week3/README.md)
- [Week3/atari_wrappers.py](Week3/atari_wrappers.py)

</details>



This page documents how Deep Q-Networks (DQN) are applied to Atari games in this repository, focusing specifically on the implementation for Pong. For information about the general DQN algorithm and its components, see [DQN Components](#2.2.1) and [Deep Q-Networks](#2.2).

## Overview

The implementation applies the DQN algorithm and several of its variants to the Atari Pong environment. This serves as a practical demonstration of how deep reinforcement learning can learn directly from raw pixel inputs to master arcade games.

![Pong implementation as described in the repository](Week3/imgs/pong_gif.gif)

The implementation follows the architecture and hyperparameters from the original DQN paper by Mnih et al., with additional improvements including Double Q-learning, Dueling Networks, Multi-step learning, and Noisy Nets.

Sources:
- [Week3/README.md:3-9]()

## Environment Preprocessing Pipeline

Atari games require significant preprocessing to be suitable for DQN training. The implementation uses a sequence of wrappers to transform the raw environment:

```mermaid
flowchart TD
    raw["Raw Atari Environment"] --> max_skip["MaxAndSkipEnv
    (Skip frames)"]
    max_skip --> fire["FireResetEnv
    (Fire action on reset)"]
    fire --> warp["WarpFrame
    (Resize to 84x84, Grayscale)"]
    warp --> pytorch["ImageToPyTorch
    (Channel first format)"]
    pytorch --> stack["FrameStack
    (Stack 4 consecutive frames)"]
    stack --> scale["ScaledFloatFrame
    (Normalize pixel values)"]
    scale --> final["Processed Environment"]
```

The preprocessing steps include:

1. **Frame Skipping**: `MaxAndSkipEnv` returns only every 4th frame to reduce computation and creates a more stable input stream
2. **Fire Reset**: `FireResetEnv` automatically presses the FIRE button at the beginning of episodes (required for Pong and similar games)
3. **Frame Processing**: `WarpFrame` resizes frames to 84×84 pixels and converts them to grayscale
4. **PyTorch Format**: `ImageToPyTorch` converts the image format to channel-first to match PyTorch's expected input format
5. **Frame Stacking**: `FrameStack` stacks 4 consecutive frames to capture motion information
6. **Normalization**: `ScaledFloatFrame` scales pixel values from [0, 255] to [0, 1]

These transformations are handled by the `make_env` function that creates a properly wrapped environment.

Sources:
- [Week3/atari_wrappers.py:160-169]()
- [Week3/atari_wrappers.py:41-56]()
- [Week3/atari_wrappers.py:62-88]()
- [Week3/atari_wrappers.py:92-104]()
- [Week3/atari_wrappers.py:138-145]()
- [Week3/atari_wrappers.py:108-135]()
- [Week3/atari_wrappers.py:149-157]()

## Code Architecture

The DQN implementation for Atari games is distributed across several files, each handling specific aspects of the training process:

```mermaid
flowchart TD
    main["main.py
    (Entry point, training loop)"] --> agent["agents.py
    (Agent class)"]
    main --> env["atari_wrappers.py
    (Environment preprocessing)"]
    agent --> central["central_control.py
    (DQN optimization, loss)"]
    agent --> buffer["buffers.py
    (ReplayBuffer class)"]
    central --> nn["neural_net.py
    (DQN, DuelingDQN, NoisyLinear)"]
    main --> utils["utils.py
    (Testing utilities)"]
```

The key components include:

- **main.py**: Creates the agent and environment, runs the training loop for N games
- **agents.py**: Implements the `Agent` class that controls the central control, replay buffer and basic functions
- **central_control.py**: Contains the `CentralControl` class that manages the DQN networks, optimization, and loss calculation
- **buffers.py**: Implements the `ReplayBuffer` class for storing and sampling experiences
- **neural_net.py**: Defines the neural network architectures including standard DQN, Dueling DQN, and NoisyLinear layers
- **atari_wrappers.py**: Provides environment wrappers for preprocessing Atari game frames
- **utils.py**: Contains testing utilities

Sources:
- [Week3/README.md:85-92]()

## DQN Variants

The implementation includes several DQN variants that improve upon the basic algorithm:

```mermaid
flowchart TD
    dqn["Basic DQN"] --> double["Double DQN
    (Reduces overestimation bias)"]
    dqn --> dueling["Dueling Networks
    (Separate value and advantage)"]
    dqn --> noisy["Noisy Networks
    (Parameter space noise for exploration)"]
    dqn --> multi["Multi-step Learning
    (n-step returns)"]
```

### Double Q-learning

Double Q-learning addresses the overestimation bias in standard Q-learning by using separate networks for action selection and action evaluation.

```
Q(s_{t+1}, argmax_a Q(s_{t+1}, a; θ_t); θ_target)
```

Instead of using the same network for both selecting and evaluating actions, Double DQN uses the online network to select actions and the target network to evaluate them.

Sources:
- [Week3/README.md:15-27]()

### Dueling Networks

Dueling networks split the Q-function into two streams:
- One stream estimates the state value V(s)
- One stream estimates the advantage A(s,a) for each action

These streams share the convolutional encoder but have separate fully connected layers. The final Q-value is calculated by combining the value and advantage.

Sources:
- [Week3/README.md:31-44]()

### NoisyNet

NoisyNet replaces standard fully-connected layers with noisy layers that add parametric noise to the weights. This provides a more directed approach to exploration compared to epsilon-greedy, allowing the network to learn how much noise to apply at each layer.

Sources:
- [Week3/README.md:48-60]()

### Multi-step Learning

Multi-step learning uses n-step returns instead of single-step returns when calculating the target for the Q-network. Similar to TD(λ), this helps propagate rewards faster through the value function.

Sources:
- [Week3/README.md:64-77]()

## Configuration

Each DQN variant can be enabled by setting the appropriate hyperparameters in the configuration:

| Variant | Configuration Parameter | Example |
|---------|-------------------------|---------|
| Double DQN | `double_DQN` | `double_DQN: True` |
| Dueling Network | `dueling` | `dueling: True` |
| Noisy Network | `noisy_net` | `noisy_net: True` |
| Multi-step Learning | `n_multi_step` | `n_multi_step: 2` |

These parameters can be combined to enable multiple variants simultaneously, creating hybrid approaches.

Sources:
- [Week3/README.md:21-27]()
- [Week3/README.md:38-44]()
- [Week3/README.md:54-60]()
- [Week3/README.md:71-77]()

## Results

The implementation demonstrates effective learning on the Pong environment. Performance evaluations show that:

- Only 120 games are sufficient to learn the game well
- 2-step DQN outperforms the basic DQN implementation
- 2-step Dueling DQN shows variable performance compared to 2-step DQN

The repository notes that the performance of Dueling DQN may vary due to the stochastic nature of neural network training and the limited testing scope.

| DQN Variant | Performance |
|-------------|-------------|
| Basic DQN | Good baseline performance |
| 2-step DQN | Better than baseline |
| 2-step Dueling DQN | Variable (better in other games per original paper) |

Sources:
- [Week3/README.md:95-106]()

## Implementation Notes

The implementation runs best on GPUs for efficient training of the deep neural networks. For tracking results, the code uses TensorboardX for visualization of training metrics.

When running on different hardware:
- For GPU training, set `DEVICE` from 'cpu' to 'cuda' in main.py
- For systems without a GPU, consider using Google Colab as suggested in the README

Sources:
- [Week3/README.md:79-83]()

---

# Page: CartPole (Policy Gradients)

# CartPole (Policy Gradients)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Week4/A2C.ipynb](Week4/A2C.ipynb)
- [Week4/PolicyGradient.ipynb](Week4/PolicyGradient.ipynb)

</details>



## Purpose and Scope

This document describes the implementation of policy gradient methods for solving the CartPole environment from OpenAI Gym. The repository contains two policy gradient implementations:

1. **REINFORCE** - A vanilla policy gradient algorithm with baseline
2. **Advantage Actor-Critic (A2C)** - A more sophisticated actor-critic implementation

The implementations demonstrate how policy gradient methods can be applied to solve relatively simple control tasks like CartPole balancing. For more advanced policy gradient methods like PPO, see [Proximal Policy Optimization (PPO)](#2.4).

## CartPole Environment Overview

The CartPole environment presents a classic control problem where a pole is attached to a cart that moves along a frictionless track. The goal is to prevent the pole from falling over by moving the cart left or right.

```mermaid
graph TD
    subgraph "CartPole Environment"
        cart["Cart"] --- pole["Pole"]
        cart --- track["Track"]
    end
    
    subgraph "Observation Space (4 dimensions)"
        position["Cart Position"]
        velocity["Cart Velocity"]
        angle["Pole Angle"]
        angular_velocity["Pole Angular Velocity"]
    end
    
    subgraph "Action Space (Discrete, 2 actions)"
        left["Move Left (0)"]
        right["Move Right (1)"]
    end
    
    episode["Episode Termination Conditions:
    - Pole Angle > 15 degrees
    - Cart Position > 2.4 units
    - Episode length > 200 steps"]
```

Sources: [Week4/PolicyGradient.ipynb:124-125](), [Week4/A2C.ipynb:160-161]()

## REINFORCE Implementation

The REINFORCE algorithm is a Monte Carlo policy gradient method that uses the complete episode returns to update the policy.

### Algorithm Overview

```mermaid
flowchart TD
    subgraph "REINFORCE with Baseline"
        init["Initialize policy parameters θ
        Initialize baseline (value function)"]
        collect["For each episode:
        Collect trajectory τ following π_θ"]
        disc["Calculate discounted rewards R_t"]
        baseline["Subtract baseline from rewards"]
        update["Update policy:
        θ ← θ + α∇_θ log π_θ(a_t|s_t)(R_t - baseline)"]
        entropy["Add entropy bonus to encourage exploration"]
    end
    
    init --> collect
    collect --> disc
    disc --> baseline
    baseline --> update
    update --> entropy
    entropy --> collect
```

Sources: [Week4/PolicyGradient.ipynb:13-20]()

### System Architecture

```mermaid
flowchart LR
    subgraph "REINFORCE Components"
        PG_nn["PG_nn Neural Network"]
        discounted_rewards["discounted_rewards Function"]
        memories["Experience Memory"]
        baseline["Baseline (deque)"]
    end
    
    subgraph "Execution Flow"
        env["gym.make('CartPole-v0')"] --> state["Environment State (obs)"]
        state --> PG_nn
        PG_nn --> action["Action Selection (softmax + sampling)"]
        action --> env
        env --> reward["Reward"]
        env --> next_state["Next State (new_obs)"]
        env --> done["Episode Done?"]
        
        state --> memories
        action --> memories
        next_state --> memories
        reward --> memories
        done --> memories
        
        done -- "Yes" --> discounted_rewards
        memories --> discounted_rewards
        discounted_rewards --> disc_rewards["Discounted Rewards"]
        disc_rewards --> baseline
        baseline --> adj_rewards["Baseline-Adjusted Rewards"]
        
        memories --> policy_update["Policy Update"]
        adj_rewards --> policy_update
        policy_update --> PG_nn
    end
```

Sources: [Week4/PolicyGradient.ipynb:58-72](), [Week4/PolicyGradient.ipynb:80-93](), [Week4/PolicyGradient.ipynb:144-205]()

### Key Components

#### Policy Network

The policy is represented by a simple neural network with one hidden layer:

```mermaid
graph TD
    subgraph "PG_nn Architecture"
        input["Input (Observation)"] --> hidden["Hidden Layer (64 units, ReLU)"]
        hidden --> output["Output Layer (action_n units)"]
        output --> softmax["Softmax (Action Probabilities)"]
    end
```

Sources: [Week4/PolicyGradient.ipynb:58-72]()

#### Discounted Rewards Calculation

The discounted rewards function calculates the returns for each time step by working backward through the episode:

```
R_t = r_t + γ * r_{t+1} + γ^2 * r_{t+2} + ... + γ^{T-t} * r_T
```

Where:
- R_t is the discounted return at time t
- r_t is the immediate reward at time t
- γ is the discount factor (GAMMA = 0.99)

Sources: [Week4/PolicyGradient.ipynb:80-93]()

#### Training Process

The training process follows these steps:
1. Initialize the environment and policy network
2. For each episode:
   - Collect experiences by following the current policy
   - When the episode ends, calculate discounted rewards
   - Update baseline with new discounted rewards
   - Calculate the policy gradient loss
   - Add entropy bonus to encourage exploration
   - Update policy network parameters using Adam optimizer

Sources: [Week4/PolicyGradient.ipynb:144-205]()

#### Hyperparameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| GAMMA | 0.99 | Discount factor for future rewards |
| LEARNING_RATE | 0.002 | Learning rate for Adam optimizer |
| ENTROPY_BETA | 0.01 | Coefficient for entropy bonus |

Sources: [Week4/PolicyGradient.ipynb:102-107]()

## Advantage Actor-Critic (A2C) Implementation

A2C is an algorithm that combines policy gradient (actor) and value function approximation (critic) methods.

### Algorithm Overview

```mermaid
flowchart TD
    subgraph "Advantage Actor-Critic"
        init["Initialize actor-critic network parameters"]
        env["Initialize multiple environments"]
        collect["For each environment:
        Collect experiences following current policy"]
        value["Estimate state values using critic"]
        advantage["Calculate advantage = R - V(s)"]
        update_policy["Update policy (actor):
        θ_π ← θ_π + α∇_θ log π_θ(a|s) * advantage"]
        update_value["Update value function (critic):
        θ_v ← θ_v + β∇_θ(R - V_θ(s))²"]
        entropy["Add entropy bonus"]
    end
    
    init --> env
    env --> collect
    collect --> value
    value --> advantage
    advantage --> update_policy
    advantage --> update_value
    update_policy --> entropy
    entropy --> collect
```

Sources: [Week4/A2C.ipynb:13-14](), [Week4/A2C.ipynb:93-97]()

### System Architecture

```mermaid
flowchart TD
    subgraph "A2C Components"
        A2C_nn["A2C_nn Neural Network"]
        Env["Env Class (Multiple Environments)"]
        calculate_loss["calculate_loss Function"]
    end
    
    subgraph "Neural Network Architecture"
        shared["Shared Feature Extractor"] --> policy["Policy Head"]
        shared --> value["Value Head"]
    end
    
    subgraph "Execution Flow"
        init["Initialize environments"] --> step["Step in environments using current policy"]
        step --> memories["Collect memories"]
        memories --> calculate_loss
        calculate_loss --> total_loss["Total Loss (Policy + Value + Entropy)"]
        total_loss --> optimizer["Adam Optimizer"]
        optimizer --> A2C_nn
        A2C_nn --> step
    end
```

Sources: [Week4/A2C.ipynb:69-87](), [Week4/A2C.ipynb:148-225](), [Week4/A2C.ipynb:261-295]()

### Key Components

#### Actor-Critic Network

The A2C implementation uses a shared neural network with separate heads for policy (actor) and value (critic):

```mermaid
graph TD
    subgraph "A2C_nn Architecture"
        input["Input (Observation)"] --> shared["Shared Layer (64 units, ReLU)"]
        shared --> policy["Policy Head (action_n units)"]
        shared --> value["Value Head (1 unit)"]
        policy --> softmax["Softmax (Action Probabilities)"]
        value --> state_value["State Value V(s)"]
    end
```

Sources: [Week4/A2C.ipynb:69-87]()

#### Environment Management

The `Env` class handles environment interactions and reward discounting for multiple parallel environments:
- Creates and manages gym environments
- Executes agent actions in the environment
- Calculates discounted rewards
- Handles episode termination and environment reset

Sources: [Week4/A2C.ipynb:148-225]()

#### Loss Calculation

The total loss is a combination of three components:
1. **Policy Gradient Loss**: Encourages actions that lead to higher advantage
2. **Value Loss**: Mean squared error between predicted values and actual returns
3. **Entropy Loss**: Encourages exploration by penalizing deterministic policies

Sources: [Week4/A2C.ipynb:106-139]()

#### Hyperparameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| GAMMA | 0.95 | Discount factor for future rewards |
| LEARNING_RATE | 0.003 | Learning rate for Adam optimizer |
| ENTROPY_BETA | 0.01 | Coefficient for entropy bonus |
| N_ENVS | 40 | Number of parallel environments |
| CLIP_GRAD | 0.1 | Maximum gradient norm |

Sources: [Week4/A2C.ipynb:236-247]()

## Implementation Challenges

The A2C implementation in the repository faced some issues:

1. The model exhibited unexpected behavior with reward declining over time
2. The loss decreased too rapidly
3. In some cases, the agent would always select the same action

These issues might be due to:
- Using a shared network for both policy and value functions
- Hyperparameter tuning issues
- Implementation details related to advantage calculation

Sources: [Week4/A2C.ipynb:302-328]()

## Comparison Between Implementations

| Feature | REINFORCE | A2C |
|---------|-----------|-----|
| Network Architecture | Single policy network | Shared network with policy and value heads |
| Update Frequency | End of episode | Every n steps |
| Baseline | Moving average of returns | Learned value function |
| Parallelization | Single environment | Multiple parallel environments |
| Performance | Converges successfully | Reported issues with convergence |

Sources: [Week4/PolicyGradient.ipynb:58-72](), [Week4/A2C.ipynb:69-87](), [Week4/A2C.ipynb:302-328]()

---

# Page: BipedalWalker (PPO)

# BipedalWalker (PPO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Week5/PPO.py](Week5/PPO.py)
- [Week5/README.md](Week5/README.md)
- [Week5/imgs/rew_walker.png](Week5/imgs/rew_walker.png)
- [Week5/imgs/walker_gif.gif](Week5/imgs/walker_gif.gif)

</details>



## Purpose and Scope

This document describes the implementation of the Proximal Policy Optimization (PPO) algorithm for solving the BipedalWalker environment in OpenAI Gym. It covers the architecture of the neural networks used, the environment interaction, the PPO algorithm implementation, and the training process. For information about other policy gradient methods like REINFORCE and A2C, see [Policy Gradient Methods](#2.3).

Sources: [Week5/README.md:1-5]()

## BipedalWalker Environment Overview

BipedalWalker is a continuous control task in OpenAI Gym where a two-legged robot must walk forward without falling. It has:

- **Observation space**: 24-dimensional vector containing information about hull angle, velocity, joint angles, etc.
- **Action space**: 4-dimensional continuous vector controlling the torque applied to the joints
- **Reward function**: +1 for moving forward, penalties for torque usage and falling
- **Goal**: Achieve an average reward of 300 over 100 consecutive episodes

The environment is considered challenging because it requires coordinated movement of multiple joints in a physics simulation with continuous state and action spaces.

Sources: [Week5/README.md:12-16](), [Week5/PPO.py:221-222]()

## System Architecture

The implementation consists of several key components working together to train an agent using PPO:

```mermaid
flowchart TD
    subgraph "System Architecture"
        Agent["Agent (PPO)"] --> PolicyNetwork["A2C_policy Network"]
        Agent --> ValueNetwork["A2C_value Network"]
        Agent --> Memory["Memory Buffer"]
        Agent --> Optimizer["Optimizers (Adam)"]
        
        PolicyNetwork --> Environment["Env (BipedalWalker)"]
        Environment --> Observation["State Observation"]
        Observation --> PolicyNetwork
        PolicyNetwork --> Action["Action (4D vector)"]
        Action --> Environment
        Environment --> Reward["Reward Signal"]
        Reward --> Memory
        
        Memory --> GAE["Generalized Advantage Estimation"]
        GAE --> PPOLoss["Clipped PPO Loss"]
        PPOLoss --> PolicyNetwork
        PPOLoss --> ValueNetwork
    end
```

Sources: [Week5/PPO.py:16-57](), [Week5/PPO.py:60-149](), [Week5/PPO.py:169-187]()

## Neural Network Architecture

The implementation uses an actor-critic architecture with two separate networks:

### Policy Network (Actor)

```mermaid
flowchart LR
    subgraph "A2C_policy Network"
        Input["Input (24D state)"] --> FC1["Linear(24, 32)"]
        FC1 --> ReLU1["ReLU"]
        ReLU1 --> FC2["Linear(32, 32)"]
        FC2 --> ReLU2["ReLU"]
        ReLU2 --> MeanFC["Linear(32, 4)"]
        MeanFC --> Tanh["tanh (Action Output)"]
        
        ReLU2 --> LogStd["logstd Parameter"]
    end
```

The policy network represents a Gaussian policy that outputs:
- Mean actions through feedforward layers
- Log standard deviation as a learnable parameter

Sources: [Week5/PPO.py:16-39]()

### Value Network (Critic)

```mermaid
flowchart LR
    subgraph "A2C_value Network"
        Input["Input (24D state)"] --> FC1["Linear(24, 32)"]
        FC1 --> ReLU1["ReLU"]
        ReLU1 --> FC2["Linear(32, 32)"]
        FC2 --> ReLU2["ReLU"]
        ReLU2 --> FC3["Linear(32, 1)"]
        FC3 --> Value["Value Output"]
    end
```

The value network estimates the value function V(s) for each state.

Sources: [Week5/PPO.py:41-57]()

## Implementation Details

### Memory Structure

The implementation uses a namedtuple to store experiences:

```
Memory = namedtuple('Memory', ['obs', 'action', 'new_obs', 'reward', 'done', 'value', 'adv'])
```

Each memory tuple contains:
- Current observation
- Action taken
- Next observation
- Reward received
- Done flag
- Estimated state value
- Calculated advantage

Sources: [Week5/PPO.py:218]()

### Generalized Advantage Estimation (GAE)

The advantage function is calculated using GAE, which provides a good balance between bias and variance:

```mermaid
flowchart LR
    subgraph "Generalized Advantage Estimation"
        Start["Start"] --> Loop["For each timestep t in reversed order"]
        Loop --> IfDone{"If done?"}
        IfDone -->|"Yes"| SetReward["advantage = reward"]
        IfDone -->|"No"| ComputeDelta["delta = r_t + gamma * V(s_t+1) - V(s_t)"]
        ComputeDelta --> UpdateAdvantage["advantage = delta + gamma * lambda * advantage"]
        SetReward --> NextTime["Next timestep"]
        UpdateAdvantage --> NextTime
        NextTime --> LoopBack["Continue loop"]
    end
```

The GAE calculation uses two hyperparameters:
- `GAMMA` (discount factor): 0.99
- `GAE_LAMBDA` (smoothing parameter): 0.95

Sources: [Week5/PPO.py:131-149](), [Week5/PPO.py:233-234]()

### PPO Loss Function

The implementation uses the clipped PPO objective:

```mermaid
flowchart TD
    subgraph "Clipped PPO Loss Calculation"
        OldPolicy["Compute old policy probability"]
        NewPolicy["Compute new policy probability"]
        RatioCalc["Calculate probability ratio r_t(θ)"]
        ClipRatio["Clip ratio to [1-ε, 1+ε]"]
        AdvCalc["Multiply by advantage"]
        MinOp["Take minimum of clipped and unclipped objective"]
        NegMean["Negate and take mean (for minimization)"]
        
        OldPolicy --> RatioCalc
        NewPolicy --> RatioCalc
        RatioCalc --> ClipRatio
        RatioCalc --> AdvCalc
        ClipRatio --> AdvClipped["Multiply clipped ratio by advantage"]
        AdvCalc --> MinOp
        AdvClipped --> MinOp
        MinOp --> NegMean
    end
```

The value loss is calculated using Mean Squared Error between predicted values and rewards.

Sources: [Week5/PPO.py:169-187](), [Week5/PPO.py:152-167]()

## Training Process

### Hyperparameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| BATCH_SIZE | 64 | Mini-batch size for optimization |
| PPO_EPOCHS | 7 | Number of epochs to optimize on same data |
| CLIP_EPS | 0.2 | Clipping parameter for PPO |
| TRAJECTORY_SIZE | 2049 | Number of steps to collect before optimization |
| GAMMA | 0.99 | Discount factor |
| GAE_LAMBDA | 0.95 | GAE smoothing parameter |
| POLICY_LR | 0.0004 | Learning rate for policy network |
| VALUE_LR | 0.001 | Learning rate for value network |

Sources: [Week5/PPO.py:220-244]()

### Training Loop

The training process follows these steps:

1. Collect experiences by running the agent in the environment for `TRAJECTORY_SIZE` steps
2. Calculate advantages using GAE
3. For each PPO epoch:
   - Divide data into mini-batches
   - Compute the clipped PPO loss and value loss
   - Update the policy and value networks
4. Periodically test the agent's performance
5. Save the best model based on test performance

```mermaid
flowchart TD
    subgraph "PPO Training Loop"
        Init["Initialize networks"] --> CollectExperience["Collect trajectory of experiences"]
        CollectExperience --> ComputeOldProb["Compute old policy probabilities"]
        ComputeOldProb --> NormalizeAdv["Normalize advantages"]
        NormalizeAdv --> EpochLoop["For each PPO epoch"]
        EpochLoop --> BatchLoop["For each mini-batch"]
        BatchLoop --> ComputeLoss["Compute policy and value losses"]
        ComputeLoss --> UpdatePolicy["Update policy network"]
        UpdatePolicy --> UpdateValue["Update value network"]
        UpdateValue --> BatchEnd["End mini-batch loop"]
        BatchEnd --> EpochEnd["End epoch loop"]
        EpochEnd --> LogMetrics["Log metrics (TensorBoard)"]
        LogMetrics --> TestAgent["Periodically test agent"]
        TestAgent --> SaveBest["Save best model"]
        SaveBest --> LoopBack["Loop back to collect more experience"]
    end
```

Sources: [Week5/PPO.py:283-350]()

### Testing and Evaluation

The agent is evaluated every `N_ITER_TEST` (100) iterations by running `test_episodes` (5) episodes in the environment. The best model is saved based on the average test reward.

Sources: [Week5/PPO.py:189-215](), [Week5/PPO.py:236-240](), [Week5/PPO.py:332-348]()

## Results

The implementation shows progress in learning to control the BipedalWalker, but has not yet reached the "solved" criteria of 300 average reward over 100 consecutive episodes. The training produces visualizations showing the agent's improvement over time.

![BipedalWalker results showing training progress]

Sources: [Week5/README.md:12-18]()

## Practical Usage

To run the implementation:

1. Install dependencies (gym, PyTorch, tensorboardX)
2. Install PyBox2D for the BipedalWalker environment
3. Run the PPO.py script
4. Monitor progress through TensorBoard logs

The implementation allows loading pre-trained models for further training or evaluation.

Sources: [Week5/README.md:21-32](), [Week5/PPO.py:270-277]()

---

# Page: LunarLander (ES)

# LunarLander (ES)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Week6/ES.py](Week6/ES.py)
- [Week6/README.md](Week6/README.md)
- [Week6/imgs/LunarLanderContinuous.gif](Week6/imgs/LunarLanderContinuous.gif)
- [Week6/imgs/plot_rewards.PNG](Week6/imgs/plot_rewards.PNG)

</details>



This page documents the implementation of Evolution Strategies (ES) applied to the LunarLander-Continuous-v2 environment from OpenAI Gym. This implementation serves as an alternative approach to traditional reinforcement learning techniques, showcasing how ES can effectively solve continuous control tasks. The system demonstrates the applicability and competitiveness of evolutionary algorithms in reinforcement learning problems.

## Overview

The LunarLander (ES) implementation is based on the OpenAI paper ["Evolution Strategies as a Scalable Alternative to Reinforcement Learning"](https://arxiv.org/pdf/1703.03864.pdf). Unlike traditional reinforcement learning methods that rely on value functions or policy gradients (see [Policy Gradient Methods](#2.3) and [Proximal Policy Optimization](#2.4)), Evolution Strategies operates by iteratively perturbing the parameters of a policy network, evaluating the perturbed policies, and moving the parameters in the direction of higher rewards.

Key features of this implementation include:
- Novel communication strategy based on common random numbers
- Mirrored sampling for efficient parameter space exploration
- Normalized rank for stable policy updates
- Parallelized evaluation using multiple worker processes

Sources: [Week6/README.md:1-12]()

## System Architecture

The system architecture consists of several components working together to implement the Evolution Strategies algorithm for the LunarLander environment.

### High-Level Architecture

```mermaid
flowchart TD
    subgraph "Evolution Strategies System"
        direction TB
        
        init["Initialize Neural Network Policy"] --> loop["Main Loop"]
        loop --> sample["Sample Noise for Parameters"]
        sample --> paraeval["Parallel Evaluation of Perturbed Policies"]
        paraeval --> rank["Normalized Ranking of Rewards"]
        rank --> update["Update Policy Parameters"]
        update --> loop

        env["LunarLanderContinuous-v2 Environment"] <--> paraeval
    end
```

Sources: [Week6/ES.py:1-239](), [Week6/README.md:3-11]()

### Neural Network Architecture

The policy is represented by a neural network that maps observations from the environment to continuous actions.

```mermaid
flowchart LR
    subgraph "NeuralNetwork Class"
        direction TB
        
        input["Input Layer (observation_space.shape[0])"] --> mlp["MLP (Sequential)"]
        mlp --> hidden1["Linear(input_size, 32)"]
        hidden1 --> tanh1["Tanh()"]
        tanh1 --> hidden2["Linear(32, 32)"]
        hidden2 --> tanh2["Tanh()"]
        tanh2 --> mean["Linear(32, action_space.shape[0])"]
        mean --> tanh3["Tanh()"]
        tanh3 --> output["Output Layer (Continuous Action)"]
    end
```

The neural network architecture consists of:
- Input layer with size matching the observation space dimension
- Two hidden layers of 32 neurons each with tanh activation
- Output layer with size matching the action space dimension, also with tanh activation to bound actions between -1 and 1

Sources: [Week6/ES.py:17-40]()

## Evolution Strategies Implementation

### Core Algorithm Flow

```mermaid
flowchart TD
    subgraph "Evolution Strategies Algorithm"
        direction TB
        
        actor["Base Actor (Neural Network)"] --> params["Generate Parameter State Dict"]
        params --> workers["Send to Worker Processes"]
        workers --> evaluate["Evaluate Perturbed Policies"]
        evaluate --> rewards["Collect Rewards & Seeds"]
        rewards --> recreate["Recreate Noise using Seeds"]
        recreate --> rank["Normalized Ranking"]
        rank --> gradient["Compute Parameter Updates"]
        gradient --> optimizer["Adam Optimizer Step"]
        optimizer --> actor
    end
```

Sources: [Week6/ES.py:178-226]()

### Noise Sampling and Evaluation

The core of Evolution Strategies is to explore the parameter space by adding random noise to the neural network parameters and evaluating the resulting perturbed policies:

1. **Noise Sampling**: Random Gaussian noise is sampled for each parameter of the neural network
2. **Mirrored Sampling**: Both positive and negative versions of the same noise are evaluated
3. **Policy Evaluation**: Each perturbed policy is evaluated in the environment to obtain a reward
4. **Normalized Ranking**: Rewards are converted to ranks and normalized to improve stability

```mermaid
flowchart LR
    subgraph "Noise Sampling & Evaluation"
        direction TB
        
        baseNN["Base Neural Network"] --> noise1["Noise Sample 1"]
        baseNN --> noise2["Noise Sample 2"]
        baseNN --> noiseN["Noise Sample N..."]
        
        noise1 --> posNN1["Positive Perturbation"]
        noise1 --> negNN1["Negative Perturbation"]
        
        noise2 --> posNN2["Positive Perturbation"]
        noise2 --> negNN2["Negative Perturbation"]
        
        noiseN --> posNNN["Positive Perturbation"]
        noiseN --> negNNN["Negative Perturbation"]
        
        posNN1 --> eval1["+Reward 1"]
        negNN1 --> eval2["-Reward 1"]
        
        posNN2 --> eval3["+Reward 2"]
        negNN2 --> eval4["-Reward 2"]
        
        posNNN --> evalN["+Reward N"]
        negNNN --> evalNN["-Reward N"]
        
        eval1 --> rank["Normalized Rank"]
        eval2 --> rank
        eval3 --> rank
        eval4 --> rank
        evalN --> rank
        evalNN --> rank
        
        rank --> update["Parameter Update"]
        update --> baseNN
    end
```

Sources: [Week6/ES.py:43-73](), [Week6/ES.py:123-130]()

### Key Functions

| Function | Purpose |
|----------|---------|
| `sample_noise` | Creates random Gaussian noise for each parameter of the neural network |
| `evaluate_neuralnet` | Evaluates a neural network by running it in the environment |
| `evaluate_noisy_net` | Adds noise to a neural network and evaluates it |
| `normalized_rank` | Converts raw rewards to normalized ranks |
| `worker` | Function executed by each worker process to evaluate perturbed policies |

Sources: [Week6/ES.py:43-121]()

## Parallelization Strategy

The implementation uses multiple worker processes to parallelize the evaluation of perturbed policies, significantly improving throughput.

```mermaid
flowchart TD
    subgraph "Parallelization Architecture"
        direction TB
        
        main["Main Process"] -->|"Params Queue"| worker1["Worker 1"]
        main -->|"Params Queue"| worker2["Worker 2"]
        main -->|"Params Queue"| workerN["Worker N..."]
        
        worker1 -->|"1. Get network params"| eval1["Evaluate Perturbed Network"]
        worker2 -->|"1. Get network params"| eval2["Evaluate Perturbed Network"]
        workerN -->|"1. Get network params"| evalN["Evaluate Perturbed Network"]
        
        eval1 -->|"2. Sample noise with seed"| run1["Run in Environment"]
        eval2 -->|"2. Sample noise with seed"| run2["Run in Environment"]
        evalN -->|"2. Sample noise with seed"| runN["Run in Environment"]
        
        run1 -->|"3. Evaluate +/- noise"| result1["Return Rewards & Seed"]
        run2 -->|"3. Evaluate +/- noise"| result2["Return Rewards & Seed"]
        runN -->|"3. Evaluate +/- noise"| resultN["Return Rewards & Seed"]
        
        result1 -->|"Output Queue"| main
        result2 -->|"Output Queue"| main
        resultN -->|"Output Queue"| main
        
        main -->|"4. Recreate noise using seed"| update["Update Network Parameters"]
    end
```

Key aspects of the parallelization strategy:
- Uses multiprocessing for parallel evaluation of perturbed policies
- Communicates through parameter and output queues
- Leverages random seeds for efficient noise communication (common random numbers)
- Main process aggregates results and updates the neural network

Sources: [Week6/ES.py:92-121](), [Week6/ES.py:167-176](), [Week6/README.md:7]()

## Implementation Details

### Hyperparameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `STD_NOISE` | 0.05 | Standard deviation of the parameter noise |
| `BATCH_SIZE` | 100 | Number of perturbed neural networks to evaluate per iteration |
| `LEARNING_RATE` | 0.01 | Learning rate for the Adam optimizer |
| `MAX_ITERATIONS` | 10000 | Maximum number of iterations to run |
| `MAX_WORKERS` | 4 | Number of worker processes for parallel evaluation |

Sources: [Week6/ES.py:135-138]()

### Worker Process Workflow

Each worker process follows these steps:
1. Receive neural network parameters from the main process
2. Generate a random seed
3. Use the seed to sample noise
4. Apply positive and negative noise to the neural network (mirrored sampling)
5. Evaluate the perturbed networks in the environment
6. Return the rewards and the seed to the main process

Sources: [Week6/ES.py:92-121]()

### Main Process Workflow

The main process handles:
1. Initializing the neural network and optimizer
2. Creating and managing worker processes
3. Distributing neural network parameters to workers
4. Collecting evaluation results from workers
5. Reconstructing noise using the seeds
6. Ranking rewards and computing parameter updates
7. Updating the neural network parameters using the Adam optimizer
8. Logging results and periodically evaluating the unperturbed network

Sources: [Week6/ES.py:178-231]()

## Results

The Evolution Strategies approach successfully solves the LunarLander-Continuous-v2 environment after approximately 650 iterations. Each iteration consists of 100 game evaluations, meaning the algorithm solves the game after approximately 65,000 total environment interactions.

![LunarLander Rewards](imgs/plot_rewards.PNG)

The results demonstrate that Evolution Strategies can effectively learn complex continuous control tasks like LunarLander, offering a viable alternative to traditional reinforcement learning approaches.

Sources: [Week6/README.md:16-22](), [Week6/imgs/plot_rewards.PNG:1-1]()

## Comparison to Traditional RL Methods

Evolution Strategies differs from traditional reinforcement learning methods in several key ways:

| Feature | Evolution Strategies | Traditional RL (e.g., Policy Gradients) |
|---------|---------------------|----------------------------------------|
| Gradient Estimation | Black-box optimization, no backpropagation | Requires backpropagation through policy |
| Exploration | Parameter-space exploration via noise | Action-space exploration via stochastic policies |
| Credit Assignment | Simple reward per episode | Often requires value functions, returns, or advantages |
| Parallelization | Embarrassingly parallel | Often requires sequential updates |
| Memory Requirements | No replay buffer needed | May require experience replay (DQN) or trajectory storage |
| Problem Formulation | Treats RL as black-box optimization | Formulated as Markov Decision Process |

Sources: [Week6/README.md:3-11]()

## Conclusion

The LunarLander (ES) implementation demonstrates that Evolution Strategies can effectively solve challenging continuous control tasks. It provides a scalable alternative to traditional reinforcement learning methods, with advantages in terms of parallelization and simplicity. The implementation showcases key ES concepts including mirrored sampling, normalized rank, and efficient noise communication.

---

# Page: RoboschoolAnt (Model-Based RL)

# RoboschoolAnt (Model-Based RL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Week7/README.md](Week7/README.md)
- [Week7/imgs/animation.gif](Week7/imgs/animation.gif)
- [Week7/imgs/pseudocode.png](Week7/imgs/pseudocode.png)
- [Week7/model_based.py](Week7/model_based.py)

</details>



This document describes the implementation of Model-Based Reinforcement Learning (MB-RL) applied to the RoboschoolAnt-v1 environment. Model-based RL aims to learn a model of the environment dynamics and use it to plan actions, which can be more sample-efficient than model-free approaches. This implementation is based on the approach described in the paper "Deep Reinforcement Learning in a Handful of Trials using Probabilistic Dynamics Models" with adaptations for the RoboschoolAnt environment.

## System Overview

The Model-Based RL system for RoboschoolAnt consists of two learned models:

1. A dynamics model that predicts the next state given the current state and action
2. A reward model that predicts the expected reward for a state-action pair

These models are used with a planning algorithm to select actions that maximize predicted rewards over a finite horizon.

### Architecture Diagram

```mermaid
graph TD
    A["Agent"] --> B["Environment: RoboschoolAnt-v1"]
    B --> C["Observations & Rewards"]
    C --> D["Dataset"]
    D --> E["Train Models"]
    E --> F["Dynamics Model (NNDynamicModel)"]
    E --> G["Reward Model (NNRewardModel)"]
    F --> H["Model-Based Controller"]
    G --> H
    H --> I["Action Selection"]
    I --> A
```

Sources: [Week7/model_based.py:334-405](), [Week7/README.md:1-15]()

## Neural Network Models

### Dynamics Model (NNDynamicModel)

The dynamics model predicts the change in state (delta) rather than the absolute next state, which improves learning stability:

```mermaid
graph LR
    subgraph "NNDynamicModel"
    A1["Input: State + Action"] --> B1["Linear(input_dim, 512)"]
    B1 --> C1["BatchNorm + ReLU"]
    C1 --> D1["Linear(512, 256)"]
    D1 --> E1["BatchNorm + ReLU"]
    E1 --> F1["Linear(256, obs_output_dim)"]
    F1 --> G1["Next State Delta"]
    end
```

The model takes a concatenated vector of the current observation and action as input and outputs the predicted change in state.

Sources: [Week7/model_based.py:26-45]()

### Reward Model (NNRewardModel)

The reward model has an identical architecture to the dynamics model but outputs a single value representing the predicted immediate reward:

```mermaid
graph LR
    subgraph "NNRewardModel"
    A2["Input: State + Action"] --> B2["Linear(input_dim, 512)"]
    B2 --> C2["BatchNorm + ReLU"]
    C2 --> D2["Linear(512, 256)"]
    D2 --> E2["BatchNorm + ReLU"]
    E2 --> F2["Linear(256, reward_output_dim)"]
    F2 --> G2["Predicted Reward"]
    end
```

Sources: [Week7/model_based.py:47-65]()

## Data Collection Process

The system collects data in two phases:

1. **Initial Random Data Collection**: Gathering trajectories using random actions to create an initial dataset
2. **Dataset Aggregation**: Collecting additional data as the agent interacts with the environment using its learned models

```mermaid
sequenceDiagram
    participant Agent
    participant Environment
    participant Models
    participant Dataset
    
    Agent->>Environment: Execute random actions
    Environment->>Dataset: Store (state, action, next_state, reward)
    Dataset->>Models: Train initial models
    
    loop Aggregation Iterations
        Agent->>Models: Get current state
        Models->>Agent: Plan optimal action
        Agent->>Environment: Execute action
        Environment->>Dataset: Store new experience
        Dataset->>Models: Retrain models with expanded dataset
    end
```

Sources: [Week7/model_based.py:67-94](), [Week7/model_based.py:358-405]()

## Model Training

Both models are trained using supervised learning with MSE loss. The training process involves:

1. Standardizing inputs and outputs using `StandardScaler`
2. Splitting data into training (80%) and validation (20%) sets
3. Training for a fixed number of iterations with batch size 512
4. Adding small Gaussian noise to inputs during training to prevent overfitting

```mermaid
graph TD
    A["Dataset"] --> B["Split into Train/Validation"]
    B --> C["Standardize Inputs/Outputs"]
    C --> D["Create Mini-Batches"]
    D --> E["Add Gaussian Noise"]
    E --> F["Forward Pass Through Models"]
    F --> G["Compute MSE Loss"]
    G --> H["Backward Pass"]
    H --> I["Optimizer Step"]
    I --> J["Evaluate on Validation Set"]
```

Sources: [Week7/model_based.py:104-249]()

## Model-Based Control

The control method uses a random-sampling shooting technique called Multi-Model Based Control:

```mermaid
graph TD
    A["Current State"] --> B["Generate num_sequences Random Action Sequences"]
    B --> C["Predict Future States & Rewards for horizon_length Steps"]
    C --> D["Sum Predicted Rewards for Each Sequence"]
    D --> E["Select Sequence with Highest Total Reward"]
    E --> F["Return First Action from Best Sequence"]
```

This approach:
1. Generates `NUM_ACTIONS_SEQUENCES` (20,000) random action sequences
2. Simulates each sequence for `HORIZION_LENGTH` (10) steps using the learned models
3. Selects the first action from the sequence with the highest predicted cumulative reward

The implementation processes all sequences in batches for computational efficiency.

Sources: [Week7/model_based.py:252-305]()

## Implementation Details

### Main Loop Algorithm

The main algorithm follows these steps:

1. Gather random trajectories to create an initial dataset
2. Train the dynamics and reward models on the collected data
3. For each aggregation iteration:
   - Use the models to select actions through model-based control
   - Execute the actions in the environment and observe outcomes
   - Add new observations to the dataset
   - Retrain the models on the augmented dataset

The pseudocode from the original paper is adapted as follows:

```
1. Initialize dataset D with random trajectories
2. Train dynamics model and reward model on D
3. For iterations 1 to AGGR_ITER:
   4. For steps 1 to STEPS_PER_AGGR:
      5. Get current state s_t
      6. Plan actions using multi_model_based_control
      7. Execute first action a_t in environment
      8. Observe next state s_t+1 and reward r_t
      9. Add (s_t, a_t, s_t+1, r_t) to dataset D
   10. Retrain dynamics and reward models on updated D
```

Sources: [Week7/model_based.py:334-405](), [Week7/README.md:10-12]()

### Hyperparameters

Key hyperparameters for the implementation include:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `AGGR_ITER` | 3 | Number of dataset aggregation iterations |
| `STEPS_PER_AGGR` | 20,000 | Steps to collect per aggregation iteration |
| `NUM_RAND_TRAJECTORIES` | 1,000 | Initial random trajectories to collect |
| `HORIZION_LENGTH` | 10 | Planning horizon for the controller |
| `NUM_ACTIONS_SEQUENCES` | 20,000 | Number of action sequences to evaluate |
| `BATCH_SIZE` | 512 | Batch size for model training |
| `TRAIN_ITER_MODEL` | 55 | Training iterations for the models |
| `ENV_LEARNING_RATE` | 1e-3 | Learning rate for dynamics model |
| `REW_LEARNING_RATE` | 1e-3 | Learning rate for reward model |

Sources: [Week7/model_based.py:310-328]()

## Technical Implementation

### Environment Details

The RoboschoolAnt-v1 environment features a 3D simulated quadruped robot that must learn to walk forward. The environment has:

- Observation space: 28-dimensional vector representing the ant's position, rotation, velocities, and joint angles
- Action space: 8-dimensional vector representing torques applied to the ant's joints
- Reward function: Based on forward velocity and energy usage

### Data Processing

The implementation uses scikit-learn's `StandardScaler` to normalize inputs and outputs:

```mermaid
graph LR
    A["Raw Input (s_t, a_t)"] --> B["StandardScaler"]
    B --> C["Normalized Input"]
    C --> D["Neural Network Models"]
    D --> E["Normalized Output"]
    E --> F["Inverse Transform"]
    F --> G["Predicted Next State / Reward"]
```

This normalization is crucial for stable training and effective generalization of the neural network models.

Sources: [Week7/model_based.py:154-170]()

## Results

As reported in the README, playing 10,000 games with the trained agent achieves a mean reward of approximately 800. The model-based approach is sample-efficient compared to model-free methods, requiring fewer actual environment interactions to learn an effective policy.

The animation in the repository shows the ant learning to walk effectively using this model-based control approach.

Sources: [Week7/README.md:18-24]()

## Usage

To train an agent on the RoboschoolAnt environment using this implementation:

1. Ensure Roboschool and PyTorch are installed
2. Run the `model_based.py` script
3. The script will perform the initial random data collection, train the models, and then run the model-based control algorithm

The implementation also includes functionality to save videos of the agent's performance, which can be enabled by setting `save_video_test` to `True`.

Sources: [Week7/model_based.py:330-346](), [Week7/README.md:26-73]()