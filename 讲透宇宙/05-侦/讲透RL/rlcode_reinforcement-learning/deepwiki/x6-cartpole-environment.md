<!-- source: DeepWiki mcp.deepwiki.com · repo rlcode/reinforcement-learning · extra page CartPole Environment · fetched 2026-12-07 -->

# CartPole Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [2-cartpole/1-dqn/save_model/cartpole_dqn.h5](2-cartpole/1-dqn/save_model/cartpole_dqn.h5)
- [2-cartpole/2-double-dqn/save_graph/cartpole_ddqn.png](2-cartpole/2-double-dqn/save_graph/cartpole_ddqn.png)
- [2-cartpole/2-double-dqn/save_model/cartpole_ddqn.h5](2-cartpole/2-double-dqn/save_model/cartpole_ddqn.h5)
- [2-cartpole/3-reinforce/cartpole_reinforce.py](2-cartpole/3-reinforce/cartpole_reinforce.py)
- [2-cartpole/4-actor-critic/cartpole_a2c.py](2-cartpole/4-actor-critic/cartpole_a2c.py)
- [3-atari/2-pong/pong_reinforce.py](3-atari/2-pong/pong_reinforce.py)

</details>



This page provides detailed information about the CartPole environment used throughout the reinforcement learning implementations in this repository. For specific algorithm implementations using CartPole, see the related pages: [DQN for CartPole](#5.1), [Double DQN for CartPole](#5.2), [Policy Gradient for CartPole](#5.3), [Actor-Critic for CartPole](#5.4), and [A3C for CartPole](#5.5).

## Overview

CartPole is a classic control problem in reinforcement learning where a pole is attached to a cart that moves along a frictionless track. The objective is to balance the pole by applying appropriate forces to the cart. This environment provides a simple yet effective testbed for various reinforcement learning algorithms due to its low-dimensional state space and binary action space.

In this repository, the CartPole environment is implemented using OpenAI Gym's `CartPole-v1` variant, which serves as the foundation for various reinforcement learning algorithm implementations in the `2-cartpole` directory.

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:87-90]()

## Environment Specifications

### CartPole-v1 Properties

| Property | Value | Description |
|----------|-------|-------------|
| State Space | 4 continuous variables | Cart position, cart velocity, pole angle, pole angular velocity |
| Action Space | 2 discrete actions | Move cart left (0) or right (1) |
| Reward | +1 per timestep | Reward is given for each step the pole remains upright |
| Episode Termination | - | Episode ends if pole angle exceeds ±12°, cart moves beyond ±2.4 units, or reaches 500 steps |
| Max Episode Steps | 500 | Maximum length of an episode in CartPole-v1 |

### State and Action Space

The state space consists of 4 continuous variables representing the physical state of the cart-pole system. When working with the environment, these values are accessed via the `observation_space` property:

```
state_size = env.observation_space.shape[0]  # Returns 4
```

The action space consists of 2 discrete actions (move left or right), accessed via the `action_space` property:

```
action_size = env.action_space.n  # Returns 2
```

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:87-90](), [2-cartpole/3-reinforce/cartpole_reinforce.py:94-98]()

## CartPole Environment Diagram

```mermaid
graph TD
    subgraph "CartPole Physical System"
        Cart["Cart"]
        Pole["Pole"]
        Cart --- Pole
    end

    subgraph "State Variables"
        CP["Cart Position"]
        CV["Cart Velocity"]
        PA["Pole Angle"]
        PAV["Pole Angular Velocity"]
    end

    subgraph "Action Space"
        AL["Action 0: Move Left"]
        AR["Action 1: Move Right"]
    end
    
    subgraph "Termination Conditions"
        TC1["Pole Angle > ±12°"]
        TC2["Cart Position > ±2.4 units"]
        TC3["Episode Length = 500 steps"]
    end
    
    Cart --> CP
    Cart --> CV
    Pole --> PA
    Pole --> PAV
    
    CP & CV & PA & PAV --> |"Forms state s_t"| State
    State --> |"Agent selects"| Action
    Action --> |"Applied to"| Cart
    AR & AL --> Action
    
    Cart & Pole --> |"If conditions met"| TC1 & TC2 & TC3
    TC1 & TC2 & TC3 --> |"Trigger"| Episode["Episode End"]
```

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:87-90](), [2-cartpole/3-reinforce/cartpole_reinforce.py:107-116]()

## CartPole Integration in the Repository

The CartPole environment is used consistently across multiple algorithm implementations in the `2-cartpole` directory. Each implementation follows a similar pattern for environment initialization and interaction, with differences primarily in the learning algorithms.

```mermaid
graph TD
    CP["CartPole-v1 Environment"] --> DQN["1-dqn/cartpole_dqn.py"]
    CP --> DDQN["2-double-dqn/cartpole_ddqn.py"]
    CP --> PG["3-reinforce/cartpole_reinforce.py"]
    CP --> A2C["4-actor-critic/cartpole_a2c.py"]
    CP --> A3C["5-a3c/cartpole_a3c.py"]
    
    subgraph "Environment Interface Methods"
        Init["env = gym.make('CartPole-v1')"]
        Reset["state = env.reset()"]
        Step["next_state, reward, done, info = env.step(action)"]
        Render["env.render()"]
    end
    
    CP --> Init
    Init --> Reset
    Reset --> Step
    Step --> |"if agent.render"| Render
    Step --> |"Loop until done"| Step
    
    subgraph "State/Action Properties"
        StateSize["state_size = env.observation_space.shape[0]"]
        ActionSize["action_size = env.action_space.n"]
    end
    
    CP --> StateSize
    CP --> ActionSize
```

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:87-90](), [2-cartpole/3-reinforce/cartpole_reinforce.py:94-98]()

## Environment Initialization and Interaction

The standard pattern for initializing and interacting with the CartPole environment is consistent across all implementations:

### Initialization
```python
import gym
env = gym.make('CartPole-v1')
state_size = env.observation_space.shape[0]  # 4
action_size = env.action_space.n  # 2
```

### Episode Loop
```python
state = env.reset()
state = np.reshape(state, [1, state_size])
done = False
score = 0

while not done:
    if render:
        env.render()
    
    # Get action from agent
    action = agent.get_action(state)
    
    # Perform action in environment
    next_state, reward, done, info = env.step(action)
    next_state = np.reshape(next_state, [1, state_size])
    
    # Modify reward for terminal states (optional, implementation-specific)
    reward = reward if not done or score == 499 else -100
    
    # Agent learning step
    agent.train_model(state, action, reward, next_state, done)
    
    # Update for next step
    score += reward
    state = next_state
```

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:97-117](), [2-cartpole/3-reinforce/cartpole_reinforce.py:105-130]()

## Reward Modification

A common pattern across implementations is modifying the reward structure to penalize early termination:

```python
# if an action make the episode end, then gives penalty of -100
reward = reward if not done or score == 499 else -100
```

This modification helps the agent learn to avoid actions that lead to early episode termination, with the exception of reaching the maximum episode length (499 steps in the code, as indexing starts from 0).

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:111](), [2-cartpole/3-reinforce/cartpole_reinforce.py:119]()

## Agent-Environment Interaction Diagram

```mermaid
sequenceDiagram
    participant Agent
    participant Environment as "CartPole-v1 Environment"
    
    Environment->>Environment: Initialize
    Environment->>Agent: Initial state s₀
    
    loop Until episode ends
        Agent->>Agent: Select action a_t based on state s_t
        Agent->>Environment: Execute action a_t
        Environment->>Environment: Update internal state
        Environment->>Agent: Next state s_{t+1}, reward r_t, done flag
        
        alt if done == True
            Environment->>Agent: Episode terminates
        else if done == False
            Agent->>Agent: Update policy/value function
            Agent->>Agent: s_t = s_{t+1}
        end
    end
    
    Agent->>Agent: Update final policy/value function
```

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:97-130](), [2-cartpole/3-reinforce/cartpole_reinforce.py:105-146]()

## Training Monitoring

All CartPole implementations include code for monitoring training progress:

1. Track episode scores
2. Plot learning curves using PyLab
3. Save models at regular intervals
4. Implement early stopping if performance criteria are met

```python
# Every episode
score = score if score == 500.0 else score + 100
scores.append(score)
episodes.append(e)
pylab.plot(episodes, scores, 'b')
pylab.savefig("./save_graph/cartpole_a2c.png")
print("episode:", e, "  score:", score)

# Early stopping
if np.mean(scores[-min(10, len(scores)):]) > 490:
    sys.exit()

# Save model regularly
if e % 50 == 0:
    agent.actor.save_weights("./save_model/cartpole_actor.h5")
    agent.critic.save_weights("./save_model/cartpole_critic.h5")
```

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:120-135](), [2-cartpole/3-reinforce/cartpole_reinforce.py:132-146]()

## CartPole in the Algorithm Progression

The CartPole environment represents an intermediate step in the complexity progression of the repository:

| Algorithm | Environment | Complexity Level |
|-----------|-------------|-----------------|
| Policy Iteration, Value Iteration, etc. | Grid World | Basic |
| DQN, Double DQN, REINFORCE, A2C, A3C | CartPole | Intermediate |
| DQN variants, REINFORCE, A3C | Atari Games | Advanced |

CartPole serves as an excellent bridge between the simple discrete environments like Grid World and the complex visual environments like Atari games, allowing for the implementation and testing of more advanced algorithms while keeping the state space manageable.

Sources: Repository structure and organization

## Conclusion

The CartPole environment provides a balanced combination of simplicity and challenge, making it ideal for implementing and comparing various reinforcement learning algorithms. In this repository, it serves as the testbed for the progression from basic value-based methods (DQN) to more advanced policy-based and actor-critic methods (REINFORCE, A2C, A3C).

---

