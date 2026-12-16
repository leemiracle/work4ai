<!-- source: DeepWiki mcp.deepwiki.com · repo rlcode/reinforcement-learning · extra page Policy Gradient for CartPole · fetched 2026-12-07 -->

# Policy Gradient for CartPole

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2-cartpole/1-dqn/save_model/cartpole_dqn.h5](2-cartpole/1-dqn/save_model/cartpole_dqn.h5)
- [2-cartpole/2-double-dqn/save_graph/cartpole_ddqn.png](2-cartpole/2-double-dqn/save_graph/cartpole_ddqn.png)
- [2-cartpole/2-double-dqn/save_model/cartpole_ddqn.h5](2-cartpole/2-double-dqn/save_model/cartpole_ddqn.h5)
- [2-cartpole/3-reinforce/cartpole_reinforce.py](2-cartpole/3-reinforce/cartpole_reinforce.py)
- [2-cartpole/4-actor-critic/cartpole_a2c.py](2-cartpole/4-actor-critic/cartpole_a2c.py)
- [3-atari/2-pong/pong_reinforce.py](3-atari/2-pong/pong_reinforce.py)

</details>



## Introduction

This document covers the implementation of the REINFORCE algorithm, a Policy Gradient method, for solving the CartPole environment. Policy Gradient methods are a class of reinforcement learning algorithms that directly optimize the policy function without using a value function as an intermediary. Unlike value-based methods such as DQN (covered in [DQN for CartPole](#5.1)), policy gradient methods learn a stochastic policy that directly maps states to action probabilities.

The implementation demonstrates how to train an agent to balance a pole on a moving cart using the REINFORCE algorithm, which is a Monte Carlo policy gradient method.

Sources: [2-cartpole/3-reinforce/cartpole_reinforce.py:1-146]()

## Policy Gradient Algorithm Overview

Policy gradient methods work by optimizing the parameters of a policy function to maximize expected rewards. The REINFORCE algorithm is one of the simplest policy gradient methods, following these steps:

1. Initialize policy parameters
2. Generate trajectories by executing the current policy
3. For each state-action pair, calculate the discounted reward-to-go
4. Update policy parameters using gradient ascent
5. Repeat until convergence

```mermaid
graph TD
    subgraph "REINFORCE Algorithm Flow"
        A["Initialize Policy Network"] --> B["Collect Episodes"]
        B --> C["Calculate Discounted Rewards"]
        C --> D["Update Policy Network"]
        D --> E["Check Convergence"]
        E -->|"Not Converged"| B
        E -->|"Converged"| F["Final Policy"]
    end
```

Sources: [2-cartpole/3-reinforce/cartpole_reinforce.py:12-92]()

## Agent Architecture

The `REINFORCEAgent` class contains the core implementation. It uses a neural network to learn a policy that maps states to action probabilities. The agent follows these steps during training:

1. Initialize policy network with random weights
2. For each episode:
   - Collect state, action, reward samples
   - Calculate discounted rewards
   - Update policy network using gradient ascent

```mermaid
classDiagram
    class REINFORCEAgent {
        +discount_factor
        +learning_rate
        +hidden1, hidden2
        +states[], actions[], rewards[]
        +model
        +build_model()
        +get_action(state)
        +discount_rewards(rewards)
        +append_sample(state, action, reward)
        +train_model()
    }
    
    class PolicyNetwork {
        +Input Layer(4)
        +Hidden Layer 1(24)
        +Hidden Layer 2(24)
        +Output Layer(2)
    }
    
    REINFORCEAgent --> PolicyNetwork : uses
```

Sources: [2-cartpole/3-reinforce/cartpole_reinforce.py:12-92]()

## Policy Network

The policy network takes the state of the CartPole as input (4 variables: cart position, cart velocity, pole angle, and pole angular velocity) and outputs probabilities for each possible action (left or right).

```mermaid
graph LR
    subgraph "Policy Network Architecture"
        I["Input(4)"] --> H1["Hidden Layer(24) ReLU"]
        H1 --> H2["Hidden Layer(24) ReLU"]
        H2 --> O["Output Layer(2) Softmax"]
    end
```

The network uses:
- ReLU activation for hidden layers
- Softmax activation for output layer to produce action probabilities
- Categorical crossentropy as the loss function
- Adam optimizer with a learning rate of 0.001

Sources: [2-cartpole/3-reinforce/cartpole_reinforce.py:37-52]()

## Categorical Crossentropy Trick

An interesting aspect of this implementation is the use of categorical crossentropy as the loss function. As explained in the code comments:

```
Categorical cross entropy is defined as H(p, q) = sum(p_i * log(q_i)).
For the action taken, a, you set p_a = advantage. q_a is the output of
the policy network, which is the probability of taking the action a,
i.e. policy(s, a). All other p_i are zero, thus we have
H(p, q) = A * log(policy(s, a))
```

This provides a mathematical shortcut to implement the policy gradient update rule.

Sources: [2-cartpole/3-reinforce/cartpole_reinforce.py:46-51]()

## Discounting Rewards

A critical part of the REINFORCE algorithm is calculating the discounted rewards for each time step. This is implemented in the `discount_rewards` method:

```mermaid
graph TD
    subgraph "Reward Discounting Process"
        A["Initialize discounted_rewards array"] --> B["Set running_add = 0"]
        B --> C["Loop from last time step to first"]
        C --> D["running_add = running_add * discount_factor + current_reward"]
        D --> E["Set discounted_rewards[t] = running_add"]
        E --> C
    end
```

The discounted rewards are later normalized to reduce variance during training.

Sources: [2-cartpole/3-reinforce/cartpole_reinforce.py:61-67](), [2-cartpole/3-reinforce/cartpole_reinforce.py:79-81]()

## Training Process

The training process involves running episodes, collecting experiences, and updating the policy:

```mermaid
flowchart TD
    A["Initialize Environment"] --> B["Reset Environment"]
    B --> C["Get Action from Policy"]
    C --> D["Take Action in Environment"]
    D --> E["Store S, A, R"]
    E --> F["Is Episode Done?"]
    F -->|"No"| C
    F -->|"Yes"| G["Calculate Discounted Rewards"]
    G --> H["Update Policy Network"]
    H --> I["Check Mean Score"]
    I -->|"Score < 490"| B
    I -->|"Score >= 490"| J["Save Model"]
```

Key features of the training process:
- Episodes run until the pole falls or 500 steps are reached
- A penalty of -100 is given if the pole falls before 499 steps
- Training stops when the mean score of the last 10 episodes exceeds 490
- The model is saved every 50 episodes

Sources: [2-cartpole/3-reinforce/cartpole_reinforce.py:93-147]()

## Implementation Details

### Agent Initialization

The `REINFORCEAgent` class initializes with:
- Discount factor (gamma): 0.99
- Learning rate: 0.001
- Network architecture: 24 neurons in each of two hidden layers
- Lists to store states, actions, and rewards

Sources: [2-cartpole/3-reinforce/cartpole_reinforce.py:14-32]()

### Action Selection

The agent selects actions stochastically according to the policy probabilities:

```mermaid
graph LR
    subgraph "Action Selection Process"
        A["Current State"] --> B["Policy Network"]
        B --> C["Action Probabilities"]
        C --> D["Stochastic Selection"]
        D --> E["Selected Action"]
    end
```

This stochastic selection allows for exploration during training.

Sources: [2-cartpole/3-reinforce/cartpole_reinforce.py:54-57]()

### Training the Model

The policy network is updated using:
1. States as inputs
2. Advantages (discounted rewards) as the target
3. One training epoch per episode

```mermaid
graph TD
    subgraph "Model Training Flow"
        A["Collect Episode Data"] --> B["Create advantage vector\nfor each action taken"]
        B --> C["Set advantage[action] = discounted_reward"]
        C --> D["Train network with\nstates and advantages"]
    end
```

Sources: [2-cartpole/3-reinforce/cartpole_reinforce.py:75-91]()

## Comparison with Other Algorithms

Policy Gradient methods like REINFORCE differ from value-based methods in several key ways:

| Aspect | Policy Gradient (REINFORCE) | Value-Based (DQN) |
|--------|----------------------------|-------------------|
| What is learned | Policy function directly | Action-value function |
| Action selection | Stochastic, based on probabilities | Deterministic (max Q-value) |
| Update mechanism | Monte Carlo updates after episode completion | Temporal difference updates |
| Exploration | Natural through stochastic policy | Requires epsilon-greedy or other strategies |
| Convergence | Can converge to local optima | Theoretically converges to optimal Q-values |

Sources: [2-cartpole/3-reinforce/cartpole_reinforce.py:1-147](), [2-cartpole/1-dqn/cartpole_dqn.py]()

## Relation to Other Implementations

This REINFORCE implementation forms the foundation for more advanced policy-based methods in the repository:

```mermaid
graph TD
    subgraph "Policy-Based Methods Evolution"
        A["REINFORCE (CartPole)"] --> B["REINFORCE (Grid World)"]
        A --> C["REINFORCE (Pong)"]
        A --> D["Actor-Critic (CartPole)"]
        D --> E["A3C (CartPole)"]
    end
```

The Actor-Critic method ([Actor-Critic for CartPole](#5.4)) extends REINFORCE by adding a value function critic to reduce variance, while A3C ([A3C for CartPole](#5.5)) further extends this with asynchronous parallel training.

Sources: [2-cartpole/3-reinforce/cartpole_reinforce.py](), [2-cartpole/4-actor-critic/cartpole_a2c.py](), [3-atari/2-pong/pong_reinforce.py]()

## Running the Implementation

The implementation can be executed directly by running the `cartpole_reinforce.py` script. During execution:

1. Episodes are run until the CartPole is balanced for nearly 500 timesteps consistently
2. Learning progress is plotted to a graph stored in `./save_graph/cartpole_reinforce.png`
3. The trained model is saved every 50 episodes to `./save_model/cartpole_reinforce.h5`

Sources: [2-cartpole/3-reinforce/cartpole_reinforce.py:93-147]()

## Conclusion

The REINFORCE implementation for CartPole demonstrates a fundamental policy gradient method that directly learns a stochastic policy for action selection. This approach differs from value-based methods by learning the policy directly, making it suitable for continuous action spaces and problems where the optimal policy is stochastic. While REINFORCE can suffer from high variance in gradient estimates, it forms the foundation for more advanced policy gradient methods that address this limitation.

---

