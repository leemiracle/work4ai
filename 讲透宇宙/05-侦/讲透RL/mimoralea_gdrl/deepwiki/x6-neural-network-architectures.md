<!-- source: DeepWiki mcp.deepwiki.com · repo mimoralea/gdrl · extra page Neural Network Architectures · fetched 2026-11-13 -->

# Neural Network Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/chapter_08/chapter-08.ipynb](notebooks/chapter_08/chapter-08.ipynb)
- [notebooks/chapter_09/chapter-09.ipynb](notebooks/chapter_09/chapter-09.ipynb)
- [notebooks/chapter_10/chapter-10.ipynb](notebooks/chapter_10/chapter-10.ipynb)

</details>



## Purpose and Scope

This document details the neural network architectures used for value-based deep reinforcement learning in Chapters 8-10. Specifically, it covers the `FCQ` (Fully Connected Q-network) and `FCDuelingQ` (Dueling Q-network) implementations that serve as function approximators for Q-values in DQN-based algorithms.

For action selection strategies that use these networks, see [4.1.4](#4.1.4). For the DQN and Double DQN algorithms that utilize these architectures, see [4.1.2](#4.1.2). For Prioritized Experience Replay integration, see [4.1.3](#4.1.3).

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:1-11](), [notebooks/chapter_10/chapter-10.ipynb:1-11]()

## Architecture Overview

The codebase implements two primary neural network architectures for Q-value approximation:

| Architecture | Class | Primary Use | Key Feature |
|-------------|-------|-------------|-------------|
| Standard Q-Network | `FCQ` | DQN, Double DQN | Direct Q-value output |
| Dueling Q-Network | `FCDuelingQ` | Dueling DQN | Separate value and advantage streams |

Both architectures are fully-connected feedforward networks that map state observations to action-value estimates, but differ in their output layer structure and how they compute final Q-values.

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:282-334](), [notebooks/chapter_10/chapter-10.ipynb:553-607]()

## FCQ: Standard Q-Network Architecture

### Network Structure

```mermaid
graph TB
    Input["State Input<br/>(input_dim)"]
    
    Input --> InputLayer["nn.Linear<br/>input_layer<br/>(input_dim → hidden_dims[0])"]
    
    InputLayer --> Act1["activation_fc<br/>(F.relu)"]
    
    Act1 --> Hidden1["nn.Linear<br/>hidden_layers[0]<br/>(hidden_dims[0] → hidden_dims[1])"]
    
    Hidden1 --> Act2["activation_fc"]
    
    Act2 --> HiddenN["...<br/>additional hidden_layers"]
    
    HiddenN --> OutputLayer["nn.Linear<br/>output_layer<br/>(hidden_dims[-1] → output_dim)"]
    
    OutputLayer --> QValues["Q-values<br/>(one per action)"]
```

The `FCQ` class implements a standard fully-connected architecture with the following components:

- **Input Layer**: `self.input_layer = nn.Linear(input_dim, hidden_dims[0])`
- **Hidden Layers**: `self.hidden_layers = nn.ModuleList()` containing `nn.Linear` layers between consecutive hidden dimensions
- **Output Layer**: `self.output_layer = nn.Linear(hidden_dims[-1], output_dim)` producing Q-values for each action

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:282-298]()

### Forward Pass Implementation

```mermaid
graph LR
    State["state"] --> Format["_format(state)<br/>Convert to tensor<br/>Add batch dimension"]
    
    Format --> Input["input_layer(x)"]
    
    Input --> ActIn["activation_fc"]
    
    ActIn --> Loop["Iterate hidden_layers<br/>Apply layer + activation"]
    
    Loop --> Output["output_layer(x)"]
    
    Output --> Q["Return Q-values"]
```

The forward pass in `FCQ`:

1. **Input Formatting**: `x = self._format(state)` converts numpy arrays to PyTorch tensors, ensures float32 dtype, moves to device, and adds batch dimension if needed
2. **Input Processing**: `x = self.activation_fc(self.input_layer(x))`
3. **Hidden Layers**: Iterates through `self.hidden_layers`, applying each layer followed by activation
4. **Output**: `x = self.output_layer(x)` produces raw Q-values without final activation

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:314-321](), [notebooks/chapter_09/chapter-09.ipynb:305-313]()

## FCDuelingQ: Dueling Q-Network Architecture

### Network Structure with Value/Advantage Decomposition

```mermaid
graph TB
    Input["State Input<br/>(input_dim)"]
    
    Input --> InputLayer["nn.Linear<br/>input_layer"]
    
    InputLayer --> Act1["activation_fc"]
    
    Act1 --> SharedHidden["Shared Hidden Layers<br/>hidden_layers ModuleList"]
    
    SharedHidden --> Split{" "}
    
    Split --> ValueStream["Value Stream<br/>output_value<br/>(hidden_dims[-1] → 1)"]
    
    Split --> AdvStream["Advantage Stream<br/>output_layer<br/>(hidden_dims[-1] → output_dim)"]
    
    ValueStream --> V["V(s)<br/>State Value"]
    
    AdvStream --> A["A(s,a)<br/>Advantages"]
    
    V --> Combine["Q = V + A - mean(A)"]
    A --> Combine
    
    Combine --> QValues["Q-values<br/>(per action)"]
```

The `FCDuelingQ` class extends the standard architecture by splitting into two streams after the shared hidden layers:

- **Shared Layers**: `self.input_layer` and `self.hidden_layers` (identical to `FCQ`)
- **Value Stream**: `self.output_value = nn.Linear(hidden_dims[-1], 1)` estimates state value V(s)
- **Advantage Stream**: `self.output_layer = nn.Linear(hidden_dims[-1], output_dim)` estimates advantages A(s,a)

**Sources:** [notebooks/chapter_10/chapter-10.ipynb:553-574]()

### Dueling Forward Pass: Q-Value Computation

```mermaid
graph TB
    SharedFeatures["x = shared layers(state)"]
    
    SharedFeatures --> ComputeV["v = output_value(x)"]
    SharedFeatures --> ComputeA["a = output_layer(x)"]
    
    ComputeV --> ExpandV["v.expand_as(a)"]
    ComputeA --> MeanA["a.mean(1, keepdim=True)<br/>.expand_as(a)"]
    
    ExpandV --> Combine["q = v + a - mean(a)"]
    ComputeA --> Combine
    MeanA --> Combine
    
    Combine --> Return["Return q"]
```

The dueling architecture computes Q-values using the formula:

**Q(s,a) = V(s) + (A(s,a) - mean(A(s,·)))**

Implementation in the forward pass:
1. Process input through shared layers: `x = self.activation_fc(self.input_layer(x))` followed by hidden layers
2. Compute value: `v = self.output_value(x).expand_as(a)`
3. Compute advantages: `a = self.output_layer(x)`
4. Combine: `q = v + a - a.mean(1, keepdim=True).expand_as(a)`

The subtraction of the mean advantage ensures identifiability - it removes ambiguity between value and advantage by forcing advantages to have zero mean.

**Sources:** [notebooks/chapter_10/chapter-10.ipynb:585-593]()

## Common Functionality

Both architectures share essential utility methods for device management and data handling:

### Device Management

```mermaid
graph LR
    Init["__init__"] --> CheckCUDA{"torch.cuda<br/>.is_available()"}
    
    CheckCUDA -->|True| SetGPU["device = 'cuda:0'"]
    CheckCUDA -->|False| SetCPU["device = 'cpu'"]
    
    SetGPU --> CreateDevice["self.device =<br/>torch.device(device)"]
    SetCPU --> CreateDevice
    
    CreateDevice --> ToDevice["self.to(self.device)"]
```

Both classes automatically detect GPU availability and move the model to the appropriate device during initialization:

```python
device = "cpu"
if torch.cuda.is_available():
    device = "cuda:0"
self.device = torch.device(device)
self.to(self.device)
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:299-304](), [notebooks/chapter_10/chapter-10.ipynb:570-574]()

### Input Formatting: `_format` Method

The `_format` method ensures inputs are properly formatted as PyTorch tensors:

| Operation | Purpose |
|-----------|---------|
| Type check | `if not isinstance(x, torch.Tensor)` |
| Tensor conversion | `torch.tensor(x, device=self.device, dtype=torch.float32)` |
| Batch dimension | `x.unsqueeze(0)` adds dimension for single states |
| Device placement | Automatically places on `self.device` |

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:305-313](), [notebooks/chapter_10/chapter-10.ipynb:576-583]()

### Experience Loading: `load` Method

```mermaid
graph TB
    Experiences["experiences tuple<br/>(states, actions, new_states,<br/>rewards, is_terminals)"]
    
    Experiences --> Unpack["Unpack arrays"]
    
    Unpack --> ConvertStates["states =<br/>torch.from_numpy(states)<br/>.float().to(device)"]
    
    Unpack --> ConvertActions["actions =<br/>torch.from_numpy(actions)<br/>.long().to(device)"]
    
    Unpack --> ConvertNewStates["new_states =<br/>torch.from_numpy(new_states)<br/>.float().to(device)"]
    
    Unpack --> ConvertRewards["rewards =<br/>torch.from_numpy(rewards)<br/>.float().to(device)"]
    
    Unpack --> ConvertTerminals["is_terminals =<br/>torch.from_numpy(is_terminals)<br/>.float().to(device)"]
    
    ConvertStates --> Return["Return converted tuple"]
    ConvertActions --> Return
    ConvertNewStates --> Return
    ConvertRewards --> Return
    ConvertTerminals --> Return
```

The `load` method batch-converts numpy arrays from replay buffer samples into device-resident PyTorch tensors with appropriate dtypes:
- States and new states: `float()`
- Actions: `long()` (integer indices)
- Rewards and terminals: `float()`

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:326-334](), [notebooks/chapter_10/chapter-10.ipynb:599-607]()

## Architecture Comparison

### Structural Differences

| Component | FCQ | FCDuelingQ |
|-----------|-----|------------|
| Shared layers | `input_layer`, `hidden_layers` | `input_layer`, `hidden_layers` (identical) |
| Output structure | Single `output_layer` → Q-values | Dual streams: `output_value` → V(s), `output_layer` → A(s,a) |
| Q-value computation | Direct from output layer | **Q = V + A - mean(A)** |
| Number of output heads | 1 | 2 (value + advantage) |

### Computational Flow Comparison

```mermaid
graph TB
    subgraph FCQ["FCQ Forward Pass"]
        direction TB
        FCQInput["State"] --> FCQShared["Shared Layers"]
        FCQShared --> FCQOutput["output_layer"]
        FCQOutput --> FCQQ["Q-values"]
    end
    
    subgraph FCDuelingQ["FCDuelingQ Forward Pass"]
        direction TB
        DuelInput["State"] --> DuelShared["Shared Layers"]
        DuelShared --> Split{" "}
        Split --> DuelValue["output_value → V"]
        Split --> DuelAdv["output_layer → A"]
        DuelValue --> Combine["V + A - mean(A)"]
        DuelAdv --> Combine
        Combine --> DuelQ["Q-values"]
    end
```

The key advantage of the dueling architecture is that it explicitly separates the estimation of state value from action advantages, which can lead to better learning efficiency when many actions have similar values.

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:282-334](), [notebooks/chapter_10/chapter-10.ipynb:553-607]()

### Usage in Agent Classes

| Algorithm | Network Class | File Location |
|-----------|--------------|---------------|
| DQN | `FCQ` | chapter_09/chapter-09.ipynb |
| Double DQN | `FCQ` | chapter_09/chapter-09.ipynb |
| Dueling DQN | `FCDuelingQ` | chapter_10/chapter-10.ipynb |

Both architectures are instantiated twice in their respective agent implementations - once as `online_model` for training and once as `target_model` for stable target Q-value computation.

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:282-334](), [notebooks/chapter_10/chapter-10.ipynb:553-607](), [notebooks/chapter_10/chapter-10.ipynb:615-865]()

---

