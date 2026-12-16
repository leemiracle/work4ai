<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/agents · page 6 Policy System · fetched 2026-11-13 -->

# Policy System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_agents/policies/boltzmann_policy.py](tf_agents/policies/boltzmann_policy.py)
- [tf_agents/policies/epsilon_greedy_policy.py](tf_agents/policies/epsilon_greedy_policy.py)
- [tf_agents/policies/epsilon_greedy_policy_test.py](tf_agents/policies/epsilon_greedy_policy_test.py)
- [tf_agents/policies/greedy_policy.py](tf_agents/policies/greedy_policy.py)
- [tf_agents/policies/policy_saver.py](tf_agents/policies/policy_saver.py)
- [tf_agents/policies/policy_saver_test.py](tf_agents/policies/policy_saver_test.py)
- [tf_agents/policies/py_epsilon_greedy_policy.py](tf_agents/policies/py_epsilon_greedy_policy.py)
- [tf_agents/policies/py_tf_eager_policy.py](tf_agents/policies/py_tf_eager_policy.py)
- [tf_agents/policies/py_tf_eager_policy_test.py](tf_agents/policies/py_tf_eager_policy_test.py)
- [tf_agents/policies/random_tf_policy.py](tf_agents/policies/random_tf_policy.py)
- [tf_agents/policies/random_tf_policy_test.py](tf_agents/policies/random_tf_policy_test.py)
- [tf_agents/policies/scripted_py_policy.py](tf_agents/policies/scripted_py_policy.py)
- [tf_agents/policies/tf_py_policy.py](tf_agents/policies/tf_py_policy.py)
- [tf_agents/policies/tf_py_policy_test.py](tf_agents/policies/tf_py_policy_test.py)

</details>



The Policy System in TF-Agents provides the core mechanisms for agent decision-making. A policy defines how an agent selects actions based on observations of the environment. This document covers the policy architecture, key policy types, policy conversion between TensorFlow and Python, and policy saving/loading mechanisms. For information about specific agent implementations that use these policies, see [Reinforcement Learning Agents](#3).

## Policy Architecture

The TF-Agents policy system is built around two primary base classes: `TFPolicy` for TensorFlow-based policies and `PyPolicy` for Python-based policies. These provide interfaces for selecting actions based on environment observations.

```mermaid
classDiagram
    class "TFPolicy" {
        +action(time_step, policy_state, seed)
        +distribution(time_step, policy_state)
        +get_initial_state(batch_size)
        #_action()
        #_distribution()
    }
    
    class "PyPolicy" {
        +action(time_step, policy_state, seed)
        +get_initial_state(batch_size)
        #_action()
    }
    
    "TFPolicy" <|-- "GreedyPolicy"
    "TFPolicy" <|-- "EpsilonGreedyPolicy"
    "TFPolicy" <|-- "RandomTFPolicy"
    "TFPolicy" <|-- "BoltzmannPolicy"
    
    "PyPolicy" <|-- "PyTFEagerPolicy"
    "PyTFEagerPolicy" <|-- "SavedModelPyTFEagerPolicy"
    
    "PyPolicy" <|-- "PyEpsilonGreedyPolicy"
    "PyPolicy" <|-- "ScriptedPyPolicy"
    
    "TFPolicy" <.. "TFPyPolicy" : wraps
    "PyPolicy" <.. "PyTFEagerPolicy" : wraps
```

Sources:
- [tf_agents/policies/tf_py_policy.py:37-188](tf_agents/policies/tf_py_policy.py:37-188)
- [tf_agents/policies/py_tf_eager_policy.py:39-145](tf_agents/policies/py_tf_eager_policy.py:39-145)
- [tf_agents/policies/epsilon_greedy_policy.py:42-216](tf_agents/policies/epsilon_greedy_policy.py:42-216)
- [tf_agents/policies/greedy_policy.py:42-90](tf_agents/policies/greedy_policy.py:42-90)
- [tf_agents/policies/random_tf_policy.py:68-256](tf_agents/policies/random_tf_policy.py:68-256)
- [tf_agents/policies/boltzmann_policy.py:31-91](tf_agents/policies/boltzmann_policy.py:31-91)

## Policy Components and Data Flow

Policies transform observations into actions through a well-defined flow. The diagram below shows how policies interact with other components in the TF-Agents framework:

```mermaid
flowchart TD
    subgraph "Environment"
        Env["Environment"]
    end
    
    subgraph "Policy System"
        Policy["Policy"]
        PolicyState["Policy State"]
        PolicyStep["PolicyStep\n(action, state, info)"]
    end
    
    subgraph "Input Data"
        TimeStep["TimeStep\n(observation, reward, etc.)"]
    end
    
    subgraph "Implementation Types"
        TFPolicy["TFPolicy"]
        PyPolicy["PyPolicy"]
    end
    
    TimeStep --> Policy
    PolicyState --> Policy
    Policy --> PolicyStep
    TFPolicy --> Policy
    PyPolicy --> Policy
    PolicyStep --> Env
    Env --> TimeStep
```

Sources:
- [tf_agents/policies/py_tf_eager_policy.py:39-145](tf_agents/policies/py_tf_eager_policy.py:39-145)
- [tf_agents/policies/tf_py_policy.py:37-188](tf_agents/policies/tf_py_policy.py:37-188)

## Core Policy Classes

### TFPolicy

`TFPolicy` is the base class for all TensorFlow-based policies. It defines the core interface with these methods:

1. `action(time_step, policy_state, seed=None)`: Returns a PolicyStep containing the action to take, the next policy state, and any extra info.
2. `distribution(time_step, policy_state)`: Returns distributions over possible actions.
3. `get_initial_state(batch_size)`: Provides the initial policy state.

Specific implementations override the protected methods `_action()` and `_distribution()` to define custom policy behavior.

### PyPolicy

`PyPolicy` is the base class for Python-based policies, with a similar interface to `TFPolicy` but implemented in Python:

1. `action(time_step, policy_state, seed=None)`: Returns a PolicyStep.
2. `get_initial_state(batch_size)`: Provides the initial policy state.

Implementations override the protected method `_action()`.

Sources:
- [tf_agents/policies/py_tf_eager_policy.py:39-145](tf_agents/policies/py_tf_eager_policy.py:39-145)
- [tf_agents/policies/tf_py_policy.py:37-188](tf_agents/policies/tf_py_policy.py:37-188)

## Policy Types

TF-Agents provides several standard policy implementations:

### Greedy Policy

`GreedyPolicy` always selects the action with the highest expected value. It wraps another policy and transforms that policy's action distribution by selecting the mode of the distribution.

```python
greedy_policy = GreedyPolicy(policy)
```

### Epsilon-Greedy Policy

`EpsilonGreedyPolicy` balances exploration and exploitation by selecting random actions with probability epsilon, and greedy actions otherwise.

```python
epsilon_greedy_policy = EpsilonGreedyPolicy(policy, epsilon=0.1)
```

### Random Policy

`RandomTFPolicy` selects actions randomly according to the action spec, useful for pure exploration or as a baseline.

```python
random_policy = RandomTFPolicy(time_step_spec, action_spec)
```

### Boltzmann Policy

`BoltzmannPolicy` applies a temperature parameter to the action distribution, controlling the randomness of action selection.

```python
boltzmann_policy = BoltzmannPolicy(policy, temperature=0.5)
```

Sources:
- [tf_agents/policies/greedy_policy.py:42-90](tf_agents/policies/greedy_policy.py:42-90)
- [tf_agents/policies/epsilon_greedy_policy.py:42-216](tf_agents/policies/epsilon_greedy_policy.py:42-216)
- [tf_agents/policies/random_tf_policy.py:68-256](tf_agents/policies/random_tf_policy.py:68-256)
- [tf_agents/policies/boltzmann_policy.py:31-91](tf_agents/policies/boltzmann_policy.py:31-91)

## Policy Conversion

TF-Agents provides mechanisms to convert between TensorFlow and Python policies:

```mermaid
flowchart LR
    subgraph "TensorFlow Domain"
        TFPolicy["TFPolicy"]
        SavedModel["SavedModel"]
    end
    
    subgraph "Python Domain"
        PyPolicy["PyPolicy"]
        PyRuntime["Python Runtime"]
    end
    
    TFPolicy -->|"TFPyPolicy"| PyRuntime
    PyPolicy -->|"PyTFEagerPolicy"| TFPolicy
    TFPolicy -->|"PolicySaver"| SavedModel
    SavedModel -->|"SavedModelPyTFEagerPolicy"| PyRuntime
```

### TFPyPolicy

`TFPyPolicy` wraps a Python policy so it can be used where a TensorFlow policy is expected:

```python
py_policy_instance = MyPyPolicy(...)
tf_compatible_policy = TFPyPolicy(py_policy_instance)
```

### PyTFEagerPolicy

`PyTFEagerPolicy` wraps a TensorFlow policy for use in Python environments:

```python
tf_policy_instance = MyTFPolicy(...)
py_compatible_policy = PyTFEagerPolicy(tf_policy_instance)
```

Sources:
- [tf_agents/policies/tf_py_policy.py:37-188](tf_agents/policies/tf_py_policy.py:37-188)
- [tf_agents/policies/py_tf_eager_policy.py:39-145](tf_agents/policies/py_tf_eager_policy.py:39-145)

## Policy Saving and Loading

TF-Agents allows policies to be saved and loaded across different contexts:

```mermaid
sequenceDiagram
    participant Agent as Agent
    participant PolicySaver as PolicySaver
    participant SavedModel as SavedModel
    participant PyEnv as Python Environment
    
    Agent->>PolicySaver: Create(policy)
    Agent->>PolicySaver: save(path)
    PolicySaver->>SavedModel: Store policy
    
    Note over SavedModel: Later in deployment
    
    PyEnv->>SavedModel: Load policy
    SavedModel->>PyEnv: SavedModelPyTFEagerPolicy
    PyEnv->>PyEnv: Use policy for inference
```

### PolicySaver

`PolicySaver` saves TensorFlow policies to disk in a format that can be loaded and executed later:

```python
saver = PolicySaver(policy, train_step=train_step)
saver.save('/path/to/policy')
```

The saved policy includes these signatures:
- `action`: Takes a time step and policy state, returns a policy step
- `get_initial_state`: Returns the initial policy state
- `get_train_step`: Returns the saved training step
- `get_metadata`: Returns policy metadata

### SavedModelPyTFEagerPolicy

`SavedModelPyTFEagerPolicy` loads a saved policy for use in Python:

```python
loaded_policy = SavedModelPyTFEagerPolicy(
    '/path/to/policy',
    time_step_spec,
    action_spec
)
```

Alternatively, you can load the specs from the saved policy:

```python
loaded_policy = SavedModelPyTFEagerPolicy(
    '/path/to/policy',
    load_specs_from_pbtxt=True
)
```

Sources:
- [tf_agents/policies/policy_saver.py:103-720](tf_agents/policies/policy_saver.py:103-720)
- [tf_agents/policies/py_tf_eager_policy.py:150-293](tf_agents/policies/py_tf_eager_policy.py:150-293)

## Policy Usage Examples

### Creating and Using a Basic Policy

```python
# Create a policy
policy = MyPolicy(time_step_spec, action_spec)

# Get initial policy state
policy_state = policy.get_initial_state(batch_size=1)

# Use the policy to select an action
time_step = environment.current_time_step()
action_step = policy.action(time_step, policy_state)

# Apply the action
next_time_step = environment.step(action_step.action)
```

### Policy With Exploration

```python
# Create a greedy base policy
greedy_policy = GreedyPolicy(base_policy)

# Wrap with epsilon-greedy for exploration
training_policy = EpsilonGreedyPolicy(
    greedy_policy,
    epsilon=0.1
)

# For evaluation, use the greedy policy
eval_policy = greedy_policy
```

### Saving and Loading a Policy

```python
# Create and train a policy
policy = MyPolicy(...)
train_step = tf.Variable(0)

# Save the policy
saver = PolicySaver(policy, train_step=train_step)
saver.save('/path/to/policy')

# Later, load the policy for deployment
loaded_policy = SavedModelPyTFEagerPolicy(
    '/path/to/policy',
    load_specs_from_pbtxt=True
)

# Use the loaded policy
action = loaded_policy.action(time_step)
```

Sources:
- [tf_agents/policies/policy_saver_test.py:143-147](tf_agents/policies/policy_saver_test.py:143-147)
- [tf_agents/policies/py_tf_eager_policy_test.py:130-143](tf_agents/policies/py_tf_eager_policy_test.py:130-143)
- [tf_agents/policies/epsilon_greedy_policy_test.py:102-128](tf_agents/policies/epsilon_greedy_policy_test.py:102-128)

## Summary

The Policy System in TF-Agents provides a flexible framework for implementing decision-making strategies for reinforcement learning agents. It supports both TensorFlow and Python implementations, various exploration strategies, and seamless saving and loading for deployment. This modularity allows users to easily experiment with different policies while maintaining a consistent interface.

Sources:
- [tf_agents/policies/policy_saver.py:103-720](tf_agents/policies/policy_saver.py:103-720)
- [tf_agents/policies/py_tf_eager_policy.py:39-293](tf_agents/policies/py_tf_eager_policy.py:39-293)
- [tf_agents/policies/tf_py_policy.py:37-188](tf_agents/policies/tf_py_policy.py:37-188)

---

