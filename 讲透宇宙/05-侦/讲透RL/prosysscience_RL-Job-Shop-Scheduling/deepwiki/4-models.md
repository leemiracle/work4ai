<!-- source: DeepWiki mcp.deepwiki.com · repo prosysscience/RL-Job-Shop-Scheduling · page 4 Models · fetched 2026-12-07 -->

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JSS/__pycache__/PrioritizedReplayBuffer.cpython-38.pyc](JSS/__pycache__/PrioritizedReplayBuffer.cpython-38.pyc)
- [JSS/__pycache__/__init__.cpython-38.pyc](JSS/__pycache__/__init__.cpython-38.pyc)
- [JSS/__pycache__/models.cpython-38.pyc](JSS/__pycache__/models.cpython-38.pyc)
- [JSS/__pycache__/ppo.cpython-37.pyc](JSS/__pycache__/ppo.cpython-37.pyc)
- [JSS/models.py](JSS/models.py)

</details>



This page provides an overview of the neural network models used in the RL-Job-Shop-Scheduling system. It focuses on the model architectures and how they integrate with reinforcement learning algorithms to solve Job Shop Scheduling problems.

For information about how these models interact with the environment, see [Environment](#3). For details on the training process, see [Training System](#2).

## Core Model Architecture

The system primarily uses a masked action model implemented in TensorFlow called `FCMaskedActionsModelTF`. This model is specifically designed to handle the constraints of the Job Shop Scheduling problem by preventing the selection of illegal actions during training and inference.

```mermaid
graph TD
    Input["Input: Observation + Action Mask"] --> Split["Split Input"]
    Split --> |"Real Observation"| FCNet["Fully Connected Network"]
    Split --> |"Action Mask"| Mask["Action Masking Layer"]
    FCNet --> |"Raw Action Logits"| Mask
    Mask --> |"Masked Logits"| Output["Output: Action Probabilities"]
    FCNet --> |"State Value"| Value["Value Function"]
    
    subgraph "FCMaskedActionsModelTF"
        Split
        FCNet
        Mask
        Output
        Value
    end
```

Sources: [JSS/models.py:12-40]()

## FCMaskedActionsModelTF Implementation

The `FCMaskedActionsModelTF` class is the core model used for action selection and value estimation. It inherits from both `DistributionalQTFModel` and `TFModelV2`, which are base classes provided by Ray RLlib.

```mermaid
classDiagram
    class TFModelV2 {
        +obs_space
        +action_space
        +num_outputs
        +model_config
        +name
        +forward(input_dict, state, seq_lens)
        +value_function()
    }
    
    class DistributionalQTFModel {
        +get_q_value_distributions(model_out)
        +get_q_values(model_out)
    }
    
    class FCMaskedActionsModelTF {
        +action_embed_model: FullyConnectedNetwork
        +__init__(obs_space, action_space, num_outputs, model_config, name)
        +forward(input_dict, state, seq_lens)
        +value_function()
    }
    
    class FullyConnectedNetwork {
        +obs_space
        +action_space
        +num_outputs
        +model_config
        +name
    }
    
    TFModelV2 <|-- FCMaskedActionsModelTF
    DistributionalQTFModel <|-- FCMaskedActionsModelTF
    FCMaskedActionsModelTF o-- FullyConnectedNetwork : "uses"
```

Sources: [JSS/models.py:12-40]()

### Initialization

During initialization, the model sets up the observation space, action space, and creates a fully connected network for action embedding:

```python
def __init__(self, obs_space, action_space, num_outputs, model_config, name, **kw):
    super(FCMaskedActionsModelTF, self).__init__(
        obs_space, action_space, num_outputs, model_config, name, **kw)
    true_obs_space = gym.spaces.MultiBinary(n=obs_space.shape[0] - action_space.n)
    self.action_embed_model = FullyConnectedNetwork(
        obs_space=true_obs_space, action_space=action_space, num_outputs=action_space.n,
        model_config=model_config, name=name + "action_model")
    self.register_variables(self.action_embed_model.variables())
```

Key points:
- The model creates a separate observation space (`true_obs_space`) for the real observations without the action mask
- It instantiates a `FullyConnectedNetwork` to process these observations
- The network outputs logits corresponding to the number of possible actions (`action_space.n`)

Sources: [JSS/models.py:13-26]()

### Forward Pass

The forward method processes input observations, extracts the action mask, and applies it to the raw logits:

```python
def forward(self, input_dict, state, seq_lens):
    action_mask = input_dict["obs"]["action_mask"]
    
    # Compute the predicted action embedding
    raw_actions, _ = self.action_embed_model({
        "obs": input_dict["obs"]["real_obs"]
    })
    logits = tf.where(tf.math.equal(action_mask, 1), raw_actions, tf.float32.min)
    return logits, state
```

This flow can be visualized as:

```mermaid
flowchart TD
    A["input_dict"] --> B["Extract action_mask"]
    A --> C["Extract real_obs"]
    C --> D["Pass to action_embed_model"]
    D --> E["Generate raw_actions logits"]
    B --> F["Apply mask using tf.where"]
    E --> F
    F --> G["Return masked logits and state"]
```

Sources: [JSS/models.py:28-37]()

### Value Function

The model provides a value function that estimates the value of a state:

```python
def value_function(self):
    return self.action_embed_model.value_function()
```

This simply delegates to the underlying `FullyConnectedNetwork`'s value function.

Sources: [JSS/models.py:39-40]()

## Action Masking Mechanism

The action masking mechanism is a crucial technique that prevents the agent from selecting illegal actions in the Job Shop Scheduling problem.

```mermaid
graph TD
    A["Environment State"] --> B["JSSEnv"]
    B --> C["Legal Actions Determination"]
    C --> D["Action Mask Creation (1=legal, 0=illegal)"]
    D --> E["FCMaskedActionsModelTF.forward()"]
    F["State Observation"] --> E
    E --> G["Raw Action Logits"]
    G --> H["Apply Action Mask"]
    H --> I["Final Masked Logits"]
    I --> J["Action Selection"]
    
    subgraph "Action Masking Process"
        C
        D
        G
        H
        I
    end
```

The implementation uses TensorFlow's `where` function to set the logits of illegal actions to a very low value (`tf.float32.min`), effectively giving them zero probability of selection:

```python
logits = tf.where(tf.math.equal(action_mask, 1), raw_actions, tf.float32.min)
```

Sources: [JSS/models.py:28-37]()

## Actor-Critic Architecture

The system uses an Actor-Critic architecture for reinforcement learning, with `FCMaskedActionsModelTF` serving both roles:

```mermaid
graph TD
    A["State Observation + Action Mask"] --> B["FCMaskedActionsModelTF"]
    B --> C["Actor Component"]
    B --> D["Critic Component"]
    C --> E["Action Logits"]
    E --> F["Action Selection"]
    D --> G["State Value Estimation"]
    G --> H["Advantage Calculation for PPO"]
    F --> I["Environment Interaction"]
    I --> J["Rewards"]
    J --> H
```

- **Actor**: Processes the state and outputs action probabilities (with illegal actions masked)
- **Critic**: Estimates the value of the current state to help with advantage calculation

Sources: [JSS/models.py:12-40](), [JSS/__pycache__/ppo.cpython-37.pyc]()

## Integration with PPO

The models integrate with the Proximal Policy Optimization (PPO) algorithm for training, which is an on-policy algorithm that uses clipped surrogate objectives for stable learning.

```mermaid
sequenceDiagram
    participant Env as "JSSEnv"
    participant PPO as "PPO Trainer"
    participant Model as "FCMaskedActionsModelTF"
    
    Env->>PPO: State observation, legal actions
    PPO->>Model: Forward pass(state, action_mask)
    Model->>Model: Process real_obs through FullyConnectedNetwork
    Model->>Model: Apply action mask to raw logits
    Model->>PPO: Return masked logits, state value
    PPO->>PPO: Sample action from logits
    PPO->>Env: Take action
    Env->>PPO: Next state, reward, done
    
    Note over PPO,Model: Training Update
    PPO->>Model: Compute policy gradient loss
    PPO->>Model: Compute value function loss
    PPO->>Model: Update model parameters
```

Sources: [JSS/models.py:12-40](), [JSS/__pycache__/ppo.cpython-37.pyc]()

## Model Configuration

The model accepts various configuration parameters that affect its architecture and behavior:

| Parameter | Description | Usage |
|-----------|-------------|-------|
| `obs_space` | Observation space specification | Defines the input dimensions for the model |
| `action_space` | Action space specification | Determines the output dimensions and mask size |
| `num_outputs` | Number of output units | Usually set to `action_space.n` |
| `model_config` | Configuration for the model | Can include hidden layer sizes, activation functions, etc. |
| `name` | Name of the model | Used for variable scoping |

Sources: [JSS/models.py:13-26]()

## Relationship to Other System Components

The model interacts with several other components in the system:

```mermaid
graph TD
    A["FCMaskedActionsModelTF"] --> B["PPO Trainer"]
    A --> C["JSSEnv"]
    D["PrioritizedReplayBuffer"] --> B
    B --> E["Training Loop"]
    F["Custom Callbacks"] --> B
    
    subgraph "Core Model System"
        A
    end
    
    subgraph "Training Components"
        B
        D
        E
        F
    end
    
    subgraph "Environment"
        C
    end
```

Sources: [JSS/models.py](), [JSS/__pycache__/ppo.cpython-37.pyc](), [JSS/__pycache__/PrioritizedReplayBuffer.cpython-38.pyc]()

## Conclusion

The `FCMaskedActionsModelTF` model is a specialized neural network designed to handle the constraints of the Job Shop Scheduling problem through action masking. It serves as both the actor and critic in a PPO-based reinforcement learning system.

The model processes state observations through a fully connected network and uses an action masking mechanism to prevent selecting illegal actions. This approach allows the agent to learn effective scheduling policies while maintaining the constraints of the JSS problem.

For more details on the environment implementation, see [JSS Environment Implementation](#3.1), and for the training system, see [Main Training Loop](#2.1).

Sources: [JSS/models.py]()

---

