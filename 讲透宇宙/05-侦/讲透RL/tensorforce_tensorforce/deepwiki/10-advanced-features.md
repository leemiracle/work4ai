<!-- source: DeepWiki mcp.deepwiki.com · repo tensorforce/tensorforce · page 10 Advanced Features · fetched 2026-11-13 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/basics/features.md](docs/basics/features.md)
- [docs/basics/getting-started.md](docs/basics/getting-started.md)
- [test/test_agents.py](test/test_agents.py)
- [test/test_documentation.py](test/test_documentation.py)
- [test/test_examples.py](test/test_examples.py)
- [test/test_reward_estimation.py](test/test_reward_estimation.py)
- [test/test_saving.py](test/test_saving.py)

</details>



This document provides a comprehensive overview of advanced features in the Tensorforce framework that extend beyond the basic usage patterns. These features enable more sophisticated control, optimization, and deployment of reinforcement learning agents. For basic functionality and getting started information, refer to the [Getting Started](#9) page.

## Agent Persistence

Tensorforce provides several methods for saving and loading trained agents, allowing you to persist your models for later use, evaluation, or deployment.

### Saving and Loading Formats

The framework supports multiple formats for saving agent states:

| Format | Description | Saves | Use Case |
|--------|-------------|-------|----------|
| `checkpoint` | TensorFlow native format | Full model state (default) | Complete model preservation |
| `numpy` | NumPy arrays | Weights only | Lightweight storage |
| `hdf5` | HDF5 format | Weights only | Compatibility with other frameworks |
| `saved-model` | TensorFlow SavedModel | Model for deployment | Production deployment |

### Auto-saving During Training

You can configure agents to automatically save checkpoints during training:

```python
Agent.create(
    agent='ppo',
    environment=environment,
    # Save model every 10 updates and keep the 5 most recent checkpoints
    saver=dict(
        directory='data/checkpoints',
        frequency=10,
        max_checkpoints=5
    )
)
```

### Manual Saving

Agents can be manually saved at any point:

```python
# Save with appended episode count
agent.save(directory='data/checkpoints', format='numpy', append='episodes')
```

### Loading Saved Agents

Loading agents is straightforward:

```python
# Load from checkpoint directory
agent = Agent.load(directory='data/checkpoints', environment=environment)

# Load specific format
agent = Agent.load(directory='data/checkpoints', format='numpy', environment=environment)
```

#### Advanced SavedModel Loading

The `saved-model` format allows deployment in production environments:

```python
import tensorflow as tf

# Load agent SavedModel
agent = tf.saved_model.load(export_dir='data/model')

# Use for inference
states = np.expand_dims(states, axis=0)  # Batch dimension
actions = agent.act(states, auxiliaries, deterministic=True)
actions = np.squeeze(actions, axis=0)  # Remove batch dimension
```

**Diagram: Agent Persistence Workflow**

```mermaid
flowchart TD
    subgraph "Agent Saving Process"
        A["Agent"] --> B{"Save Format"}
        B -->|"checkpoint"| C["Full TensorFlow Model\n(Default)"]
        B -->|"numpy"| D["Weight Arrays Only"]
        B -->|"hdf5"| E["Weight Arrays\n(HDF5 Format)"]
        B -->|"saved-model"| F["TensorFlow SavedModel\n(Deployment Ready)"]
        
        C --> G["agent.save()\nwith format='checkpoint'"]
        D --> H["agent.save()\nwith format='numpy'"]
        E --> I["agent.save()\nwith format='hdf5'"]
        F --> J["agent.save()\nwith format='saved-model'"]
        
        G --> K["Checkpoint Files\n(.index, .data)"]
        H --> L["NumPy Files\n(.npz)"]
        I --> M["HDF5 Files\n(.hdf5)"]
        J --> N["SavedModel\nDirectory Structure"]
        
        O["Optional Append\n'timesteps', 'episodes', 'updates'"] --> G
        O --> H
        O --> I
        O --> J
    end
    
    subgraph "Agent Loading Process"
        P["Agent.load()"] --> Q{"Format Specified?"}
        Q -->|"Yes"| R["Load Specific Format"]
        Q -->|"No"| S["Auto-detect Format"]
        
        R --> T["Create Agent\nwith Loaded Weights"]
        S --> T
        
        T --> U["Ready-to-use\nAgent"]
    end
```

Sources: [test/test_saving.py:65-146](), [docs/basics/features.md:94-130]()

## Reward Estimation

Tensorforce offers sophisticated reward estimation techniques that can significantly impact agent learning. These features allow you to customize how rewards are processed, returns are calculated, and advantages are estimated.

### Horizon Configuration

The horizon parameter defines how far into the future the agent looks when estimating rewards:

| Horizon Setting | Description |
|-----------------|-------------|
| Fixed integer (e.g., `3`) | Use a fixed number of steps |
| `'episode'` | Use the entire episode |

### Value Prediction Methods

Value prediction methods determine how the agent estimates future values:

| Method | Description |
|--------|-------------|
| `False` or `None` | No value prediction (use actual rewards only) |
| `'early'` | Predict values at the beginning of the horizon |
| `'late'` | Predict values at the end of the horizon |

### Advanced Configuration Options

```python
Agent.create(
    # ... other parameters ...
    reward_estimation=dict(
        horizon=10,                           # Look 10 steps ahead
        discount=0.99,                        # Discount factor
        predict_horizon_values='late',        # Predict values at horizon end
        predict_terminal_values=True,         # Predict values at episode end
        predict_action_values=True,           # Use action-value function (if applicable)
        estimate_advantage=True,              # Calculate advantage
        reward_processing=dict(               # Process raw rewards
            type='clipping', 
            lower=-1.0, 
            upper=1.0
        ),
        return_processing='batch_normalization',  # Process returns
        advantage_processing='batch_normalization'  # Process advantages
    )
)
```

**Diagram: Reward Estimation Process**

```mermaid
flowchart TD
    subgraph "Reward Estimation Configuration"
        A["Raw Rewards"] --> B["Reward Processing\n(Optional Clipping/Normalization)"]
        
        B --> C{"Horizon Setting"}
        C -->|"Fixed (e.g., 3)"| D["Fixed-length Look-ahead"]
        C -->|"'episode'"| E["Full Episode"]
        
        D --> F{"Value Prediction"}
        E --> F
        
        F -->|"None"| G["Use Raw Rewards Only"]
        F -->|"'early'"| H["Predict Values at\nHorizon Start"]
        F -->|"'late'"| I["Predict Values at\nHorizon End"]
        
        subgraph "Optional Features"
            J["Terminal Value\nPrediction"]
            K["Action Value\nPrediction"]
        end
        
        H --> L["Return Calculation"]
        I --> L
        G --> L
        J --> L
        K --> L
        
        L --> M["Return Processing\n(Optional Normalization)"]
        
        subgraph "Advantage Estimation (Optional)"
            M --> N["Baseline Value\nSubtraction"]
            N --> O["Advantage Processing\n(Optional Normalization)"]
        end
        
        O --> P["Final Advantage\nEstimate"]
        M --> Q["Final Return\nEstimate"]
    end
```

Sources: [test/test_reward_estimation.py:44-68](), [test/test_reward_estimation.py:148-192](), [test/test_reward_estimation.py:228-276]()

## Action Masking

Action masking allows you to dynamically restrict which actions an agent can take in a given state. This is particularly useful for environments where some actions may be invalid in certain states.

### Implementation

To implement action masking, your environment needs to provide an action mask along with the state. The mask should be a boolean array where `True` indicates that an action is available and `False` indicates it is unavailable.

```python
# In your environment's reset or execute method
states = {
    'state': actual_state_data,           # The actual state observation
    'action_mask': [True, False, True]    # Mask indicating valid actions
}
```

The mask should be named with the pattern `'ACTION_NAME_mask'`. With the default action name 'action', this would be `'action_mask'`.

### Example Environment With Action Masking

```python
class EnvironmentWithMasking(Environment):
    def states(self):
        # State specification (doesn't need to include the mask)
        return dict(type=int, shape=(), num_values=11)
    
    def actions(self):
        # Only discrete actions can be masked
        return dict(type=int, shape=(), num_values=3)
    
    def reset(self):
        self.state = np.random.randint(3, 7)
        # Create mask: action -1 invalid for state 0, action 1 invalid for state 10
        action_mask = np.asarray([self.state > 0, True, self.state < 10])
        # Return both state and mask
        return dict(state=self.state, action_mask=action_mask)
    
    def execute(self, actions):
        # Update state
        self.state += actions - 1
        # Generate new mask for updated state
        action_mask = np.asarray([self.state > 0, True, self.state < 10])
        # Return updated state, terminal flag, reward, and the new mask
        return dict(state=self.state, action_mask=action_mask), False, reward
```

Sources: [docs/basics/features.md:17-34](), [test/test_examples.py:269-329](), [test/test_documentation.py:354-370]()

## Environment Interaction

Tensorforce provides several advanced features for environment interaction that can improve training efficiency and handle complex scenarios.

### Abort-terminal Handling

Tensorforce distinguishes between genuine episode termination and episode abortion due to reaching a timestep limit:

| Terminal Value | Meaning |
|----------------|---------|
| `False` or `0` | Non-terminal state |
| `True` or `1`  | True terminal state |
| `2`            | Abort-terminal (episode reached timestep limit) |

When environments are created with `max_episode_timesteps`, they automatically return the appropriate terminal value.

### Parallel Environment Execution

There are several approaches to parallel environment execution:

1. **Local Batched Execution**:
   ```python
   runner = Runner(agent=agent, environment=environment, num_parallel=4)
   runner.run(num_episodes=100, batch_agent_calls=True)
   ```

2. **Multiprocessing Execution**:
   ```python
   runner = Runner(
       agent=agent, environment=environment, 
       num_parallel=4, remote='multiprocessing'
   )
   runner.run(num_episodes=100)
   ```

3. **Distributed Execution via Sockets**:
   ```python
   # Environment machines
   Environment.create(environment=environment, remote='socket-server', port=65432)
   
   # Agent machine
   runner = Runner(
       agent=agent, num_parallel=2, remote='socket-client', 
       host='127.0.0.1', port=65432
   )
   runner.run(num_episodes=100)
   ```

### Vectorized Environments

For environments that support it, vectorized execution can be more efficient than parallel execution:

```python
class VectorizedEnvironment(Environment):
    def is_vectorizable(self):
        return True  # Indicates that environment is vectorizable
        
    # Implementation needs to handle batched states/actions
    # See vectorized_environment example for details
```

**Diagram: Parallel Execution Architectures**

```mermaid
flowchart TD
    subgraph "Parallel Execution Options"
        A["Runner with num_parallel > 1"] --> B{"Execution Type"}
        
        B -->|"Local Batched"| C["Single Process\nBatched Agent Calls"]
        B -->|"Multiprocessing"| D["Multiple Processes\nShared Memory"]
        B -->|"Socket-based"| E["Distributed\nSocket Communication"]
        
        C --> F["Environment.execute()\nwith Batched Actions"]
        D --> G["Worker Processes\nfor Each Environment"]
        E --> H["Remote Environments\non Different Machines"]
        
        F --> I["Batched States\nand Rewards"]
        G --> J["States and Rewards\nvia Shared Memory"]
        H --> K["States and Rewards\nvia Socket"]
        
        I --> L["Agent.act()\nwith Batched States"]
        J --> L
        K --> L
    end
    
    subgraph "Vectorized Environment Alternative"
        M["Environment.is_vectorizable() = True"] --> N["Single Environment\nHandling Batched Data"]
        N --> O["Efficient Vector Operations\non Multiple States"]
        O --> P["Single Process\nNo Communication Overhead"]
    end
```

Sources: [docs/basics/features.md:11-13](), [docs/basics/features.md:38-78](), [test/test_examples.py:490-543](), [test/test_examples.py:954-1043]()

## Advanced Training Techniques

Tensorforce offers several advanced training techniques to enhance agent performance, monitoring, and deployment.

### TensorBoard Integration

You can monitor training progress with TensorBoard:

```python
Agent.create(
    # ... other parameters ...
    summarizer=dict(
        directory='data/summaries',
        # List of labels to track, or 'all'
        labels=['entropy', 'kl-divergence', 'loss', 'reward', 'update-norm']
    )
)
```

### Act-Experience-Update Interface

This alternative to the standard act-observe pattern gives more control over experience collection:

```python
# Record episode experience
episode_states = []
episode_internals = []
episode_actions = []
episode_terminal = []
episode_reward = []

# Episode using independent-act
states = environment.reset()
internals = agent.initial_internals()
terminal = False
while not terminal:
    episode_states.append(states)
    episode_internals.append(internals)
    actions, internals = agent.act(states=states, internals=internals, independent=True)
    episode_actions.append(actions)
    states, terminal, reward = environment.execute(actions=actions)
    episode_terminal.append(terminal)
    episode_reward.append(reward)

# Feed recorded experience to agent
agent.experience(
    states=episode_states, internals=episode_internals, actions=episode_actions,
    terminal=episode_terminal, reward=episode_reward
)
agent.update()
```

### Record & Pretrain

You can record agent interactions and use them to pretrain other agents:

```python
# Recording agent experiences
agent = Agent.create(
    agent='ppo', environment=environment,
    recorder=dict(directory='traces', start=0)  # Start recording from episode 0
)
runner.run(num_episodes=10)

# Pretrain a new agent on recorded experiences
new_agent = Agent.create(agent='ppo', environment=environment)
new_agent.pretrain(
    directory='traces',      # Directory with recorded traces
    num_iterations=30,       # Number of training iterations
    num_traces=1,            # Number of traces to use per iteration
    num_updates=1            # Number of updates per iteration
)
```

**Diagram: Act-Experience-Update vs Standard Workflow**

```mermaid
flowchart TD
    subgraph "Standard Act-Observe Pattern"
        A1["environment.reset()"] --> B1["agent.act(states)"]
        B1 --> C1["environment.execute(actions)"]
        C1 --> D1["agent.observe(terminal, reward)"]
        D1 -->|"Not Terminal"| B1
        D1 -->|"Terminal"| A1
    end
    
    subgraph "Act-Experience-Update Pattern"
        A2["Collect Episode Data"] --> B2["environment.reset()"]
        B2 --> C2["agent.initial_internals()"]
        C2 --> D2["agent.act(states, internals, independent=True)"]
        D2 --> E2["environment.execute(actions)"]
        E2 --> F2["Store states, internals, actions, terminal, reward"]
        F2 -->|"Not Terminal"| D2
        F2 -->|"Terminal"| G2["agent.experience(episode_data)"]
        G2 --> H2["agent.update()"]
        H2 -->|"Next Episode"| A2
    end
```

Sources: [docs/basics/features.md:135-145](), [docs/basics/features.md:149-158](), [test/test_examples.py:204-267](), [test/test_examples.py:545-656]()

## Multi-actor Environments

Tensorforce supports environments with multiple actors, allowing for scenarios with multiple agents interacting.

### Implementation

To create a multi-actor environment:

1. Implement the `num_actors()` method that returns the number of actors
2. Handle parallel indices in `reset()` and `execute()`
3. Return actor-specific states, actions, and rewards

```python
class MultiactorEnvironment(Environment):
    def num_actors(self):
        return 2  # Environment has 2 actors
    
    def reset(self):
        # Initialize parallel indices
        self._parallel_indices = np.arange(self.num_actors())
        # Initialize environment state and return per-actor states
        self._states = initial_state
        states = np.stack([per_actor_state_1, per_actor_state_2], axis=0)
        return self._parallel_indices.copy(), states
    
    def execute(self, actions):
        # Update environment state based on multiple actions
        # Return updated parallel indices and per-actor states, terminals, rewards
        terminal = np.stack([actor1_terminal, actor2_terminal], axis=0)
        self._parallel_indices = self._parallel_indices[~terminal]
        return self._parallel_indices.copy(), states, terminal, reward
```

Sources: [docs/basics/features.md:88-90](), [test/test_examples.py:419-488]()

## Summary

This document has covered the advanced features of the Tensorforce framework that enable sophisticated reinforcement learning applications:

1. **Agent Persistence** - Save and load agents in various formats
2. **Reward Estimation** - Configure how rewards are processed and returns estimated
3. **Action Masking** - Restrict available actions based on the environment state
4. **Environment Interaction** - Handle abort-terminals and parallel execution
5. **Advanced Training Techniques** - Use TensorBoard, alternative interfaces, and pretraining
6. **Multi-actor Environments** - Implement environments with multiple actors

These features provide the tools needed to design, train, evaluate, and deploy complex reinforcement learning systems beyond the basic capabilities covered in the getting started guide.