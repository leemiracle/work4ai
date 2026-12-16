<!-- source: DeepWiki mcp.deepwiki.com · repo rlcode/reinforcement-learning · extra page Atari Environments · fetched 2026-12-07 -->

# Atari Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2-cartpole/1-dqn/cartpole_dqn.py](2-cartpole/1-dqn/cartpole_dqn.py)
- [2-cartpole/2-double-dqn/cartpole_ddqn.py](2-cartpole/2-double-dqn/cartpole_ddqn.py)
- [2-cartpole/5-a3c/cartpole_a3c.py](2-cartpole/5-a3c/cartpole_a3c.py)
- [3-atari/1-breakout/breakout_a3c.py](3-atari/1-breakout/breakout_a3c.py)
- [3-atari/1-breakout/breakout_ddqn.py](3-atari/1-breakout/breakout_ddqn.py)
- [3-atari/1-breakout/breakout_dqn.py](3-atari/1-breakout/breakout_dqn.py)
- [3-atari/1-breakout/breakout_dueling_ddqn.py](3-atari/1-breakout/breakout_dueling_ddqn.py)
- [3-atari/1-breakout/play_a3c_model.py](3-atari/1-breakout/play_a3c_model.py)
- [3-atari/1-breakout/play_dqn_model.py](3-atari/1-breakout/play_dqn_model.py)
- [3-atari/1-breakout/save_model/breakout_dqn.h5](3-atari/1-breakout/save_model/breakout_dqn.h5)
- [3-atari/2-pong/pong_a3c.py](3-atari/2-pong/pong_a3c.py)
- [4-gym/1-mountaincar/mountaincar_dqn.py](4-gym/1-mountaincar/mountaincar_dqn.py)
- [4-gym/1-mountaincar/save_model/MountainCar_DQN.h5](4-gym/1-mountaincar/save_model/MountainCar_DQN.h5)

</details>



## Purpose and Scope

This page documents the implementation of reinforcement learning algorithms for Atari game environments in the repository. The Atari environments represent a significant step up in complexity from simpler environments like Grid World ([Grid World Environment](#4)) and CartPole ([CartPole Environment](#5)), requiring agents to learn directly from high-dimensional visual inputs rather than compact state representations. The implementations showcase how deep reinforcement learning techniques can be applied to solve complex visual tasks.

The repository currently includes implementations for two Atari games:
- Breakout - with multiple algorithm implementations
- Pong - with policy gradient implementation

## Environment Overview

```mermaid
graph TB
    subgraph "Atari Environment Structure"
        ATR["Atari Games"] --> BRK["Breakout"]
        ATR --> PNG["Pong"]
        
        BRK --> DQN["DQN"]
        BRK --> DDQN["Double DQN"]
        BRK --> DDDQN["Dueling Double DQN"]
        BRK --> A3C_B["A3C"]
        
        PNG --> REINFORCE["REINFORCE (Policy Gradient)"]
    end
```

Sources: [3-atari/1-breakout/breakout_dqn.py](), [3-atari/1-breakout/breakout_ddqn.py](), [3-atari/1-breakout/breakout_dueling_ddqn.py](), [3-atari/1-breakout/breakout_a3c.py]()

## Environment Setup

All implementations use OpenAI Gym's Atari wrappers, specifically the deterministic versions that skip frames to improve training efficiency. The code uses `BreakoutDeterministic-v4` which has a simplified action space compared to the original game.

```python
env = gym.make('BreakoutDeterministic-v4')
```

### Action Space Mapping

In Breakout, the original action space is remapped to a simplified set of actions:

| Agent Action | Real Atari Action | Description |
|--------------|-------------------|-------------|
| 0            | 1                 | FIRE (start game) |
| 1            | 2                 | RIGHT paddle movement |
| 2            | 3                 | LEFT paddle movement |

Sources: [3-atari/1-breakout/breakout_dqn.py:214-220](), [3-atari/1-breakout/breakout_ddqn.py:227-231]()

## State Preprocessing

The raw Atari frames require preprocessing before being fed into neural networks. This preprocessing pipeline is a key component of all Atari implementations.

```mermaid
flowchart LR
    subgraph "Preprocessing Pipeline"
        direction LR
        RGB["RGB Image\n(210x160x3)"] --> GRAY["Grayscale\nConversion"]
        GRAY --> RESIZE["Resize to\n84x84"]
        RESIZE --> UINT8["Convert to\nUint8 (0-255)"]
        UINT8 --> STACK["Stack 4\nFrames"]
        STACK --> NORM["Normalize\n(0-1 scale)"]
        NORM --> STATE["Input State\n(84x84x4)"]
    end
```

### Preprocessing Function

Each implementation includes a similar preprocessing function that converts RGB observations to grayscale and resizes them:

```python
def pre_processing(observe):
    processed_observe = np.uint8(
        resize(rgb2gray(observe), (84, 84), mode='constant') * 255)
    return processed_observe
```

For A3C, there's an additional step that takes the maximum of two consecutive frames to handle flickering objects:

```python
def pre_processing(next_observe, observe):
    processed_observe = np.maximum(next_observe, observe)
    processed_observe = np.uint8(
        resize(rgb2gray(processed_observe), (84, 84), mode='constant') * 255)
    return processed_observe
```

Sources: [3-atari/1-breakout/breakout_dqn.py:174-177](), [3-atari/1-breakout/breakout_a3c.py:342-346]()

## Neural Network Architecture

All implementations use convolutional neural networks to process the visual input. The architecture is largely consistent across different algorithms, with variations to support specific algorithm requirements.

```mermaid
flowchart TD
    subgraph "Neural Network Architecture"
        INPUT["Input Layer\n(84x84x4)"] --> CONV1["Conv2D\n32 filters, 8x8, stride 4\nReLU"]
        CONV1 --> CONV2["Conv2D\n64 filters, 4x4, stride 2\nReLU"]
        CONV2 --> CONV3["Conv2D\n64 filters, 3x3, stride 1\nReLU"]
        CONV3 --> FLAT["Flatten Layer"]

        subgraph "DQN/DDQN"
            FLAT --> FC["Dense\n512 units, ReLU"]
            FC --> QOUT["Q-Values Output\n(action_size)"]
        end

        subgraph "Dueling DQN"
            FLAT --> ADV_FC["Advantage Stream\n512 units, ReLU"]
            FLAT --> VAL_FC["Value Stream\n512 units, ReLU"]
            ADV_FC --> ADV["Advantage Values\n(action_size)"]
            VAL_FC --> VAL["State Value\n(1)"]
            ADV --> MERGE["Merge Layer"]
            VAL --> MERGE
            MERGE --> DOUT["Q-Values Output\n(action_size)"]
        end

        subgraph "A3C"
            FLAT --> A3C_FC["Dense\n256 units, ReLU"]
            A3C_FC --> POLICY["Policy Output\n(action_size, softmax)"]
            A3C_FC --> VALUE["Value Output\n(1, linear)"]
        end
    end
```

### DQN and Double DQN Architecture

```python
def build_model(self):
    model = Sequential()
    model.add(Conv2D(32, (8, 8), strides=(4, 4), activation='relu',
                     input_shape=self.state_size))
    model.add(Conv2D(64, (4, 4), strides=(2, 2), activation='relu'))
    model.add(Conv2D(64, (3, 3), strides=(1, 1), activation='relu'))
    model.add(Flatten())
    model.add(Dense(512, activation='relu'))
    model.add(Dense(self.action_size))
    return model
```

### Dueling DQN Architecture

```python
def build_model(self):
    input = Input(shape=self.state_size)
    shared = Conv2D(32, (8, 8), strides=(4, 4), activation='relu')(input)
    shared = Conv2D(64, (4, 4), strides=(2, 2), activation='relu')(shared)
    shared = Conv2D(64, (3, 3), strides=(1, 1), activation='relu')(shared)
    flatten = Flatten()(shared)

    # Advantage and Value streams
    advantage_fc = Dense(512, activation='relu')(flatten)
    advantage = Dense(self.action_size)(advantage_fc)
    advantage = Lambda(...)(advantage)  # Subtract mean

    value_fc = Dense(512, activation='relu')(flatten)
    value = Dense(1)(value_fc)
    value = Lambda(...)(value)  # Broadcast to match advantage

    # Merge to get Q-values
    q_value = merge([value, advantage], mode='sum')
    model = Model(inputs=input, outputs=q_value)
    return model
```

### A3C Architecture

```python
def build_model(self):
    input = Input(shape=self.state_size)
    conv = Conv2D(16, (8, 8), strides=(4, 4), activation='relu')(input)
    conv = Conv2D(32, (4, 4), strides=(2, 2), activation='relu')(conv)
    conv = Flatten()(conv)
    fc = Dense(256, activation='relu')(conv)
    policy = Dense(self.action_size, activation='softmax')(fc)
    value = Dense(1, activation='linear')(fc)

    actor = Model(inputs=input, outputs=policy)
    critic = Model(inputs=input, outputs=value)
    return actor, critic
```

Sources: [3-atari/1-breakout/breakout_dqn.py:81-91](), [3-atari/1-breakout/breakout_dueling_ddqn.py:82-105](), [3-atari/1-breakout/breakout_a3c.py:70-88]()

## Implemented Algorithms

### Deep Q-Network (DQN)

The DQN implementation uses:
- Experience replay with a large replay buffer (400,000 transitions)
- Target network updated periodically (every 10,000 steps)
- Epsilon-greedy exploration strategy
- RMSprop optimizer
- Huber loss to improve stability

```mermaid
flowchart TD
    subgraph "DQN Training Loop"
        INIT["Initialize replay memory D\nInitialize Q-network with random weights\nInitialize target Q-network"] --> RESET["Reset environment"]
        RESET --> OBSERVE["Observe state s"]
        OBSERVE --> LOOP["For each step:"]
        LOOP --> SELECT["Select action a\n(ε-greedy policy)"]
        SELECT --> EXECUTE["Execute action a\nObserve r, s'"]
        EXECUTE --> STORE["Store transition <s, a, r, s'> in D"]
        STORE --> SAMPLE["Sample random minibatch from D"]
        SAMPLE --> TARGET["Compute target y = r + γ max Q(s', a')\nusing target network"]
        TARGET --> UPDATE["Update Q-network parameters\nusing loss (y - Q(s, a))²"]
        UPDATE --> PERIODIC["Periodically update\ntarget network"]
        PERIODIC --> OBSERVE
    end
```

### Double DQN (DDQN)

Double DQN extends the basic DQN by addressing the overestimation bias problem:
- Uses primary network to select action
- Uses target network to evaluate the selected action
- Otherwise identical to DQN

```python
# Key difference in Double DQN:
# In DQN:
target[i] = reward[i] + self.discount_factor * np.amax(target_value[i])

# In Double DQN:
target[i] = reward[i] + self.discount_factor * target_value[i][np.argmax(value[i])]
```

### Dueling Double DQN

Dueling Double DQN adds a dueling architecture that separates state value estimation from action advantage estimation:
- Splits network into two streams after the convolutional layers
- One stream estimates state value V(s)
- Other stream estimates advantage A(s,a) for each action
- Combines them to produce Q-values: Q(s,a) = V(s) + (A(s,a) - mean(A(s,a)))
- Uses double DQN update rule

### Asynchronous Advantage Actor-Critic (A3C)

A3C uses multiple parallel agents to update a shared model:
- Maintains separate actor (policy) and critic (value) networks
- Uses multiple threads to run parallel environments
- Each thread computes gradients locally and updates the global model
- No need for experience replay due to parallel exploration
- Uses policy gradients with advantage estimation

```mermaid
flowchart TD
    subgraph "A3C Architecture"
        GLOBAL["Global Network\n(Shared Parameters)"]
        
        subgraph "Agent Thread 1"
            ENV1["Environment 1"] <--> AGENT1["Actor-Critic\nAgent 1"]
            AGENT1 -- "Compute Gradients" --> UPDATE1["Update Global Network"]
            GLOBAL -- "Copy Parameters" --> AGENT1
        end
        
        subgraph "Agent Thread 2"
            ENV2["Environment 2"] <--> AGENT2["Actor-Critic\nAgent 2"]
            AGENT2 -- "Compute Gradients" --> UPDATE2["Update Global Network"]
            GLOBAL -- "Copy Parameters" --> AGENT2
        end
        
        subgraph "Agent Thread N"
            ENVN["Environment N"] <--> AGENTN["Actor-Critic\nAgent N"]
            AGENTN -- "Compute Gradients" --> UPDATEN["Update Global Network"]
            GLOBAL -- "Copy Parameters" --> AGENTN
        end
        
        UPDATE1 --> GLOBAL
        UPDATE2 --> GLOBAL
        UPDATEN --> GLOBAL
    end
```

Sources: [3-atari/1-breakout/breakout_dqn.py](), [3-atari/1-breakout/breakout_ddqn.py:139-147](), [3-atari/1-breakout/breakout_dueling_ddqn.py:82-105](), [3-atari/1-breakout/breakout_a3c.py]()

## Training Process

### Episode Structure

All implementations follow a similar episode structure:

```mermaid
flowchart TD
    RESET["Reset Environment"] --> RANDOM["Random No-op Steps\n(1-30 steps)"]
    RANDOM --> INIT["Initialize History\n(with 4 identical frames)"]
    INIT --> LOOP["For each step in episode:"]
    LOOP --> SELECT["Select Action\n(based on algorithm)"]
    SELECT --> STEP["Take Action in Environment"]
    STEP --> PREPROC["Preprocess New Observation"]
    PREPROC --> APPEND["Append to History"]
    APPEND --> CHECK["Check if Done or Dead"]
    CHECK -- "If Dead (lost life)" --> DEAD["Set Dead Flag\nReset History"]
    DEAD --> LOOP
    CHECK -- "If Done (episode end)" --> END["End Episode\nLog Results\nUpdate Target Model"]
    END --> SAVE["Periodically Save Model"]
    APPEND -- "Continue" --> TRAIN["Train Model\n(algorithm-specific)"]
    TRAIN --> LOOP
```

### Hyperparameters

Common hyperparameters across the implementations:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Frame Size | 84x84 | Processed frame dimensions |
| Frame Stack | 4 | Number of frames stacked to form a state |
| Discount Factor | 0.99 | Reward discount factor |
| Replay Memory Size | 400,000 | Maximum transitions in replay buffer |
| Training Start | 50,000 | Collect this many experiences before starting training |
| Target Update Rate | 10,000 | Steps between target network updates |
| Epsilon Start | 1.0 | Initial exploration rate |
| Epsilon End | 0.1 | Final exploration rate |
| Exploration Steps | 1,000,000 | Steps over which to anneal epsilon |
| Batch Size | 32 | Mini-batch size for training |
| No-op Max | 30 | Maximum random no-op actions at the start |

A3C-specific parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Actor Learning Rate | 2.5e-4 | Learning rate for policy network |
| Critic Learning Rate | 2.5e-4 | Learning rate for value network |
| Threads | 8 | Number of parallel agent threads |
| Entropy Coefficient | 0.01 | Weight for entropy bonus |

Sources: [3-atari/1-breakout/breakout_dqn.py:24-36](), [3-atari/1-breakout/breakout_a3c.py:31-37]()

## Playing Trained Models

The repository includes utilities to visualize trained models in action:

### DQN/DDQN/Dueling DDQN Visualization

```python
# Load a trained model and watch it play
agent = TestAgent(action_size=3)
agent.load_model("./save_model/breakout_dqn.h5")

# Main loop
while not done:
    env.render()  # Display the game
    action = agent.get_action(history)  # Get action from trained model
    observe, reward, done, info = env.step(real_action)
    # Process new observation and update history
```

### A3C Visualization

```python
# Load trained A3C model
agent = TestAgent(action_size=3)
agent.load_model("save_model/breakout_a3c_actor.h5")

# Main loop
while not done:
    env.render()  # Display the game
    action = agent.get_action(history)  # Get action using policy network
    next_observe, reward, done, info = env.step(fake_action)
    # Process new observation and update history
```

Sources: [3-atari/1-breakout/play_dqn_model.py](), [3-atari/1-breakout/play_a3c_model.py]()

## Special Implementation Details

### Frame Skipping

The `BreakoutDeterministic-v4` environment automatically skips 4 frames. This means that each action selected by the agent is repeated for 4 frames, reducing the frequency of decision-making and speeding up training.

### Lives as Termination Signal

In Breakout, losing a life is used as an additional learning signal:

```python
# If the agent missed ball, agent is dead --> episode is not over
if start_life > info['ale.lives']:
    dead = True
    start_life = info['ale.lives']
```

When a life is lost, the agent treats it as a terminal state for the current trajectory, but the episode continues. This helps the agent learn from failure more efficiently.

### Reward Clipping

All implementations clip rewards to be between -1 and 1:

```python
reward = np.clip(reward, -1., 1.)
```

This helps stabilize learning by preventing large reward values from causing dramatic updates to the neural network weights.

Sources: [3-atari/1-breakout/breakout_dqn.py:232-234](), [3-atari/1-breakout/breakout_dqn.py:236]()

## Summary

The Atari environment implementations represent sophisticated deep reinforcement learning applications that learn directly from high-dimensional visual inputs. They demonstrate a progression of techniques from basic DQN to more advanced algorithms like Double DQN, Dueling DQN, and A3C, each addressing specific limitations of prior approaches. The implementations follow best practices from the deep RL literature, including frame stacking, reward clipping, and careful handling of environment-specific details like lives in Breakout.

---

