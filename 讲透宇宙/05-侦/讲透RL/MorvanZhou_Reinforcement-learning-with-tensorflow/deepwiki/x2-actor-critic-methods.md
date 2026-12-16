<!-- source: DeepWiki mcp.deepwiki.com · repo MorvanZhou/Reinforcement-learning-with-tensorflow · extra page Actor-Critic Methods · fetched 2026-11-13 -->

# Actor-Critic Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contents/8_Actor_Critic_Advantage/AC_continue_Pendulum.py](contents/8_Actor_Critic_Advantage/AC_continue_Pendulum.py)

</details>



## Purpose and Scope

This document describes Actor-Critic methods as implemented in the reinforcement learning codebase. Actor-Critic methods combine elements of both value-based and policy-based approaches to reinforcement learning, providing a powerful framework for solving complex control problems. This page focuses on the basic Actor-Critic architecture and implementation for continuous action spaces.

For more advanced Actor-Critic implementations, see [A3C: Asynchronous Advantage Actor-Critic](#2.3.2) and [DDPG: Deep Deterministic Policy Gradient](#2.3.4).

## Introduction to Actor-Critic Methods

Actor-Critic methods are hybrid approaches that combine the advantages of both policy-based and value-based methods. They consist of two main components:

1. **Actor**: Determines the policy (how the agent chooses actions)
2. **Critic**: Evaluates the policy by estimating value functions

This architecture allows for more stable learning compared to pure policy gradient methods, while still being able to handle continuous action spaces and learn stochastic policies.

Sources: [contents/8_Actor_Critic_Advantage/AC_continue_Pendulum.py:22-83](), [contents/8_Actor_Critic_Advantage/AC_continue_Pendulum.py:84-123]()

## Actor-Critic Architecture

```mermaid
graph TD
    subgraph "Actor-Critic System"
        S["State Input"] --> A["Actor Network"]
        S --> C["Critic Network"]
        A --> Action["Action Output"]
        C --> V["State Value V(s)"]
        
        State["Next State"] --> C
        R["Reward"] --> TD["TD-Error Calculation"]
        V --> TD
        
        TD --> A_update["Actor Update"]
        TD --> C_update["Critic Update"]
    end
    
    Action --> Environment["Environment"]
    Environment --> R
    Environment --> State
```

Sources: [contents/8_Actor_Critic_Advantage/AC_continue_Pendulum.py:152-178]()

The Actor-Critic architecture implements two neural networks that work together:

1. **Actor Network**: Outputs a policy (probability distribution over actions)
2. **Critic Network**: Estimates the value function to evaluate the actor's policy

The key insight is using the Temporal Difference (TD) error as an advantage estimate to guide policy improvement. The TD error represents the difference between the expected return and the actual observed return, providing a more accurate learning signal.

## Implementation Details

### Actor Component

The Actor component is responsible for learning the policy that maps states to actions. In the repository implementation, the Actor:

1. Takes a state as input
2. Outputs parameters of a probability distribution over actions
3. Uses the TD error from the Critic as a learning signal
4. Updates its policy to maximize expected return

```mermaid
graph TD
    subgraph "Actor Network Implementation"
        S["State Input"] --> L1["Hidden Layer (30 units, ReLU)"]
        L1 --> mu["mu Layer (tanh activation)"]
        L1 --> sigma["sigma Layer (softplus activation)"]
        mu --> Normal["Normal Distribution"]
        sigma --> Normal
        Normal --> Action["Sample Action"]
        TD["TD-Error from Critic"] --> Loss["Policy Loss Calculation"]
        Action --> Loss
        Loss --> Update["Network Update"]
    end
```

Sources: [contents/8_Actor_Critic_Advantage/AC_continue_Pendulum.py:23-81]()

The Actor class implements a neural network that outputs the mean (`mu`) and standard deviation (`sigma`) of a normal distribution. Actions are sampled from this distribution, allowing for both exploration (through randomness) and exploitation (through the learned mean).

Key features of the Actor implementation:
- Uses a normal distribution to model continuous actions
- Includes entropy regularization to encourage exploration
- Uses the TD error from the Critic as the advantage function
- Clips actions to stay within environment bounds

### Critic Component

The Critic component estimates the value function V(s), which represents the expected return from a given state. In the repository implementation, the Critic:

1. Takes a state as input
2. Outputs the estimated state value
3. Uses the observed rewards and next state values to compute the TD error
4. Updates its value estimates to minimize the TD error

```mermaid
graph TD
    subgraph "Critic Network Implementation"
        S["State Input"] --> L1["Hidden Layer (30 units, ReLU)"]
        L1 --> V["Value Output (Linear)"]
        R["Reward"] --> TD["TD-Error Calculation"]
        V --> TD
        Next_V["Next State Value"] --> TD
        TD --> Loss["Squared TD-Error Loss"]
        Loss --> Update["Network Update"]
    end
```

Sources: [contents/8_Actor_Critic_Advantage/AC_continue_Pendulum.py:84-123]()

The Critic class implements a neural network that estimates the state value function. It's trained to minimize the squared TD error, which is the difference between the expected return (reward plus discounted next state value) and the current state value estimate.

## Training Process

The Actor-Critic training loop follows these steps:

1. Initialize Actor and Critic networks
2. For each episode:
   - Reset the environment
   - For each timestep:
     - Actor selects an action based on current state
     - Environment returns next state, reward, and done flag
     - Critic computes TD error using reward and next state value
     - Critic updates its value function using TD error
     - Actor updates its policy using the TD error
     - Transition to next state

```mermaid
sequenceDiagram
    participant E as Environment
    participant A as Actor
    participant C as Critic
    
    Note over E,C: Episode Start
    E->>A: Initial State s
    loop Each Timestep
        A->>E: Action a ~ π(a|s)
        E->>C: Next State s', Reward r
        C->>C: Compute V(s), V(s')
        C->>C: Calculate TD-Error = r + γV(s') - V(s)
        C->>C: Update Critic (minimize squared TD-Error)
        C->>A: TD-Error
        A->>A: Update Actor (maximize log(π(a|s)) * TD-Error)
        Note over E,A: State s = s'
    end
    Note over E,C: Episode End
```

Sources: [contents/8_Actor_Critic_Advantage/AC_continue_Pendulum.py:152-178]()

## Example: Continuous Action Space with Pendulum

The repository implements Actor-Critic for the Pendulum environment, which has:
- Continuous state space: 3 dimensions (angle, angular velocity)
- Continuous action space: 1 dimension (torque applied to pendulum)
- Goal: Keep the pendulum upright

This implementation demonstrates several key aspects of Actor-Critic for continuous action spaces:

1. **Normal distribution for action selection**: The Actor outputs the mean and standard deviation of a normal distribution, from which actions are sampled.
2. **Bounded action space**: Actions are clipped to stay within the environment's action bounds.
3. **Reward scaling**: Rewards are scaled to stabilize learning.

Key hyperparameters used:
- Discount factor (GAMMA): 0.9
- Actor learning rate: 0.001
- Critic learning rate: 0.01
- Episode steps: 200
- Hidden layer units: 30

Sources: [contents/8_Actor_Critic_Advantage/AC_continue_Pendulum.py:126-150]()

## Advantages and Limitations

### Advantages of Actor-Critic Methods

1. **Reduced variance**: Compared to pure policy gradient methods, using a critic reduces the variance of the policy gradient, leading to more stable learning.
2. **Continuous action spaces**: Can naturally handle continuous action spaces, unlike basic value-based methods like Q-learning.
3. **Online updates**: Can update the policy with each step, rather than waiting until the end of an episode.
4. **Stochastic policies**: Can learn stochastic policies, which can be beneficial for exploration.

### Limitations

1. **Instability**: As noted in the code comment, this basic implementation may oscillate and struggle to converge consistently.
2. **Hyperparameter sensitivity**: Performance can be sensitive to learning rates and network architectures.
3. **Two networks**: Requires training two separate networks, increasing computational complexity.

Sources: [contents/8_Actor_Critic_Advantage/AC_continue_Pendulum.py:1-13]()

## Implementation Notes

The implementation in this repository:
- Uses TensorFlow 1.x for neural network implementation
- Uses separate learning rates for Actor (0.001) and Critic (0.01)
- Includes entropy regularization to encourage exploration
- Uses Adam optimizer for both networks
- Has a simple network architecture with one hidden layer of 30 units
- Normalizes rewards for stability

Sources: [contents/8_Actor_Critic_Advantage/AC_continue_Pendulum.py:14-178]()

## Related Advanced Methods

The basic Actor-Critic implementation serves as a foundation for more advanced methods in the repository:

1. **A3C (Asynchronous Advantage Actor-Critic)** - Extends Actor-Critic with parallel agents and uses advantage function more explicitly.
   - See: [A3C: Asynchronous Advantage Actor-Critic](#2.3.2)

2. **DDPG (Deep Deterministic Policy Gradient)** - Actor-Critic variant for deterministic policies with experience replay and target networks.
   - See: [DDPG: Deep Deterministic Policy Gradient](#2.3.4)

These advanced methods address some of the limitations of the basic Actor-Critic approach, offering improved stability and performance.

---

