<!-- source: DeepWiki mcp.deepwiki.com · repo rlcode/reinforcement-learning · extra page Actor-Critic for CartPole · fetched 2026-12-07 -->

# Actor-Critic for CartPole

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



## Purpose and Scope

This document describes the implementation of the Advantage Actor-Critic (A2C) algorithm for the CartPole environment. A2C is a policy-based method that combines the strengths of both policy gradients and value-based methods. This page focuses on the implementation found in the CartPole section of the repository, which represents a step forward from the policy gradient (REINFORCE) approach covered in [Policy Gradient for CartPole](#5.3) and builds upon concepts from value-based methods like [DQN for CartPole](#5.1).

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:12-13]()

## Algorithm Overview

The Actor-Critic architecture combines two fundamental components: an actor that determines which actions to take, and a critic that evaluates those actions by estimating expected returns. This approach helps reduce variance in policy gradient methods while maintaining their ability to learn stochastic policies.

### Actor-Critic Architecture

```mermaid
flowchart TB
    subgraph "A2CAgent"
        subgraph "Actor Network"
            A["Input Layer: State<br>(4 neurons)"] --> B["Hidden Layer<br>(24 neurons, ReLU)"]
            B --> C["Output Layer<br>(2 neurons, Softmax)"]
            C --> D["Action Probabilities"]
        end

        subgraph "Critic Network"
            E["Input Layer: State<br>(4 neurons)"] --> F["Hidden Layer<br>(24 neurons, ReLU)"]
            F --> G["Output Layer<br>(1 neuron, Linear)"]
            G --> H["State Value<br>V(s)"]
        end

        I["get_action()"] --> |"Uses actor output"| J["Stochastic Policy"]
        K["train_model()"] --> |"Updates both networks"| L["Learning Process"]
    end

    M["CartPole Environment"] --> |"state"| A
    M["CartPole Environment"] --> |"state"| E
    D --> |"action selection"| M
    M --> |"reward, next_state"| K
    H --> |"value estimate"| K
```

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:13-36](), [2-cartpole/4-actor-critic/cartpole_a2c.py:37-59]()

### Key Benefits of Actor-Critic

Unlike pure policy gradient methods like REINFORCE, which can suffer from high variance, the Actor-Critic approach:

1. Reduces variance in updates by using the critic's value estimates
2. Improves learning efficiency by providing a more stable gradient signal
3. Allows for online updates (no need to wait until the end of an episode)

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:66-82]()

## Implementation Details

The A2C implementation for CartPole is encapsulated in the `A2CAgent` class, which manages two separate neural networks for the actor and critic.

### A2CAgent Initialization

```mermaid
classDiagram
    class A2CAgent {
        +render: bool
        +load_model: bool
        +state_size: int
        +action_size: int
        +value_size: int
        +discount_factor: float
        +actor_lr: float
        +critic_lr: float
        +actor: Sequential
        +critic: Sequential
        +build_actor()
        +build_critic()
        +get_action(state)
        +train_model(state, action, reward, next_state, done)
    }
```

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:13-36]()

The agent is initialized with key hyperparameters:
- `discount_factor`: 0.99 (gamma)
- `actor_lr`: 0.001 (learning rate for the actor network)
- `critic_lr`: 0.005 (learning rate for the critic network)

The networks are built with Keras' Sequential API with these architectures:

### Neural Network Architecture

| Network | Layer                  | Output Shape | Activation | Purpose |
|---------|------------------------|--------------|------------|---------|
| Actor   | Input                  | (4)          | -          | State input (cart position, velocity, pole angle, pole velocity) |
| Actor   | Dense                  | (24)         | ReLU       | Feature extraction |
| Actor   | Dense                  | (2)          | Softmax    | Policy (action probabilities) |
| Critic  | Input                  | (4)          | -          | State input (same as actor) |
| Critic  | Dense                  | (24)         | ReLU       | Feature extraction |
| Critic  | Dense                  | (1)          | Linear     | Value function estimation |

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:37-59]()

## Training Process

The A2C agent training loop follows a key pattern that distinguishes it from both value-based methods (like DQN) and basic policy gradient methods (like REINFORCE):

```mermaid
flowchart TD
    A["Start Episode"] --> B["Reset Environment<br>Get Initial State"]
    B --> C["get_action(state)<br>Selects Action from Policy"]
    C --> D["Environment Step<br>next_state, reward, done"]
    D --> E["Calculate Advantage and Target"]
    E --> F["train_model()<br>Update Actor and Critic"]
    F --> G{"Episode Done?"}
    G -- "No" --> |"state = next_state"| C
    G -- "Yes" --> H["Save Model<br>every 50 episodes"]
    H --> I{"Average Score > 490?"}
    I -- "No" --> A
    I -- "Yes" --> J["End Training"]

    subgraph "Advantage Calculation"
        E1["value = critic.predict(state)"]
        E2["next_value = critic.predict(next_state)"]
        E3["if done: advantage = reward - value<br>else: advantage = reward + discount_factor * next_value - value"]
        E4["target = reward (if done)<br>or reward + discount_factor * next_value (if not done)"]
        E1 --> E2 --> E3 --> E4
    end
```

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:66-82](), [2-cartpole/4-actor-critic/cartpole_a2c.py:97-130]()

### Key Training Components

1. **Action Selection**: The actor network outputs a probability distribution over actions, and actions are selected stochastically using these probabilities.

2. **Advantage Calculation**: The advantage is calculated as:
   - If terminal state: `advantage = reward - value`
   - Otherwise: `advantage = reward + discount_factor * next_value - value`

3. **Target Calculation**: The target for the critic is:
   - If terminal state: `target = reward`
   - Otherwise: `target = reward + discount_factor * next_value`

4. **Network Updates**:
   - Actor is updated using the calculated advantages
   - Critic is updated using the calculated targets

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:66-82]()

### Implementation Specifics

The `train_model` method handles the core learning process:

```python
# Update policy network every episode
def train_model(self, state, action, reward, next_state, done):
    target = np.zeros((1, self.value_size))
    advantages = np.zeros((1, self.action_size))

    value = self.critic.predict(state)[0]
    next_value = self.critic.predict(next_state)[0]

    if done:
        advantages[0][action] = reward - value
        target[0][0] = reward
    else:
        advantages[0][action] = reward + self.discount_factor * (next_value) - value
        target[0][0] = reward + self.discount_factor * next_value

    self.actor.fit(state, advantages, epochs=1, verbose=0)
    self.critic.fit(state, target, epochs=1, verbose=0)
```

This implementation provides a one-step advantage estimate, allowing the agent to learn after every step rather than waiting until the end of an episode.

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:66-82]()

## Execution Flow

The main execution flow follows this pattern:

1. Create the CartPole environment
2. Initialize the A2CAgent with appropriate state and action sizes
3. For each episode:
   - Reset the environment
   - For each step in the episode:
     - Get action from the agent
     - Take action, observe reward and next state
     - Train agent with this experience
     - Check if episode is done
   - Log and plot performance
   - Save model weights periodically
   - Terminate if performance threshold is reached

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:85-135]()

## Performance Evaluation

The A2C implementation includes performance tracking:

1. Scores are recorded for each episode
2. A running plot is maintained (using pylab)
3. Training stops when the average score of the last 10 episodes exceeds 490
4. Model weights are saved every 50 episodes

The CartPole environment is considered "solved" when the agent can balance the pole for 500 time steps (maximum score), which this implementation can achieve consistently after sufficient training.

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:118-130]()

## Comparison with Other Algorithms

### Actor-Critic vs. Other RL Methods

```mermaid
flowchart LR
    subgraph "Value-Based Methods"
        DQN[DQN]
        DDQN[Double DQN]
    end

    subgraph "Policy-Based Methods"
        PG[REINFORCE]
    end

    subgraph "Actor-Critic Methods"
        A2C[A2C]
        A3C[A3C]
    end

    DQN --> |"Adds value function"| A2C
    PG --> |"Adds critic"| A2C
    A2C --> |"Adds async updates"| A3C

    classDef valuebased fill:#f9f9f9,stroke:#333
    classDef policybased fill:#f9f9f9,stroke:#333
    classDef actorcritic fill:#f9f9f9,stroke:#333

    class DQN,DDQN valuebased
    class PG policybased
    class A2C,A3C actorcritic
```

| Algorithm | Strengths | Weaknesses | When to Use |
|-----------|-----------|------------|-------------|
| DQN       | Value estimation, experience replay | Struggles with continuous actions | Discrete action spaces, when stable learning is needed |
| REINFORCE | Direct policy optimization, stochastic policies | High variance, requires full episodes | When exploration is important, continuous action spaces |
| A2C       | Reduced variance, online updates | More complex architecture | When you need stability of value methods with flexibility of policy methods |
| A3C       | Parallel training, efficiency | Implementation complexity | When training speed and scalability matter |

The A2C implementation serves as a bridge between pure policy-based methods like REINFORCE and more advanced actor-critic methods like A3C covered in [A3C for CartPole](#5.5).

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:12-13]()

## Conclusion

The Actor-Critic implementation for CartPole demonstrates a powerful reinforcement learning approach that combines policy gradients with value function approximation. This hybrid approach offers several advantages:

1. More stable learning than pure policy gradient methods
2. Online updates (after each step) rather than episodic updates
3. Can learn stochastic policies, unlike pure value-based methods

The implementation showcases a foundation for more advanced actor-critic methods and provides a stepping stone to understanding distributed reinforcement learning algorithms like A3C.

---

