<!-- source: DeepWiki mcp.deepwiki.com · repo wassname/rl-portfolio-management · page 6 Environment Wrappers · fetched 2026-12-07 -->

# Environment Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_portfolio_management/wrappers/__init__.py](rl_portfolio_management/wrappers/__init__.py)
- [rl_portfolio_management/wrappers/concat_states.py](rl_portfolio_management/wrappers/concat_states.py)
- [rl_portfolio_management/wrappers/softmax_actions.py](rl_portfolio_management/wrappers/softmax_actions.py)
- [rl_portfolio_management/wrappers/transpose_history.py](rl_portfolio_management/wrappers/transpose_history.py)
- [test/test_wrappers.py](test/test_wrappers.py)

</details>



Environment wrappers modify the Portfolio Environment's observation and action spaces to support different model architectures and training requirements. These wrappers implement the OpenAI Gym wrapper interface and can be chained together to transform the base environment.

For information about the core Portfolio Environment that these wrappers modify, see [Core Environment System](#3). For details about specific RL agents that use these wrappers, see [RL Agents and Training](#4).

## Overview

The wrapper system transforms the base `PortfolioEnv` observations and actions through a series of composable modifications. The base environment provides observations as a dictionary containing `history` (market data) and `weights` (current portfolio allocation), while actions represent target portfolio weights that must sum to 1.

### Wrapper Architecture

```mermaid
graph TD
    BaseEnv["PortfolioEnv<br/>obs: {history, weights}<br/>action: portfolio_weights"]
    
    ConcatStates["ConcatStates<br/>Combines history + weights<br/>→ single 3D array"]
    
    SoftmaxActions["SoftmaxActions<br/>Normalizes actions<br/>→ valid probabilities"]
    
    TransposeHistory["TransposeHistory<br/>Reshapes history dimensions<br/>→ (features, time, assets)"]
    
    ModelInput["Model Input<br/>Compatible with CNN/MLP<br/>architectures"]
    
    BaseEnv --> ConcatStates
    BaseEnv --> SoftmaxActions
    BaseEnv --> TransposeHistory
    
    ConcatStates --> ModelInput
    SoftmaxActions --> ModelInput
    TransposeHistory --> ModelInput
    
    subgraph "Wrapper Chain Example"
        Chain1["gym.make('CryptoPortfolioEIIE-v0')"]
        Chain2["SoftmaxActions(env)"]
        Chain3["TransposeHistory(env)"]
        Chain4["ConcatStates(env)"]
        
        Chain1 --> Chain2
        Chain2 --> Chain3
        Chain3 --> Chain4
    end
```

Sources: [rl_portfolio_management/wrappers/__init__.py:1-4](), [test/test_wrappers.py:1-43]()

## ConcatStates Wrapper

The `ConcatStates` wrapper combines the separate `history` and `weights` observations into a single 3D array suitable for models that accept only one input tensor.

### Implementation Details

```mermaid
graph LR
    Input["Dict Observation<br/>history: (assets, time, features)<br/>weights: (assets+1,)"]
    
    Process["concat_states()<br/>• Extract weights[1:]<br/>• Reshape to match history<br/>• Concatenate along time axis"]
    
    Output["Single 3D Array<br/>(assets, time+1, features)<br/>weights in first timestep"]
    
    Input --> Process
    Process --> Output
    
    subgraph "Shape Transformation"
        Before["history: (5, 50, 3)<br/>weights: (6,)"]
        After["output: (5, 51, 3)<br/>weights inserted at time=0"]
        Before --> After
    end
```

The wrapper modifies the observation space from a `Dict` to a `Box` space and handles three different weight array orientations based on the dimensions that match between `weights` and `history`.

**Key Functions:**
- `concat_states()` at [rl_portfolio_management/wrappers/concat_states.py:6-21]() performs the concatenation logic
- `ConcatStates.__init__()` at [rl_portfolio_management/wrappers/concat_states.py:33-38]() updates the observation space
- `step()` and `reset()` methods apply the transformation to observations

Sources: [rl_portfolio_management/wrappers/concat_states.py:1-52](), [test/test_wrappers.py:8-17]()

## SoftmaxActions Wrapper

The `SoftmaxActions` wrapper applies softmax normalization to action vectors, ensuring they represent valid probability distributions that sum to 1. This eliminates the need for agents to learn proper action constraints.

### Action Transformation

```mermaid
graph LR
    RawAction["Raw Agent Output<br/>any real values<br/>may not sum to 1"]
    
    Softmax["softmax() function<br/>temperature t=1<br/>normalize to probabilities"]
    
    ValidAction["Valid Portfolio Weights<br/>sum to 1.0<br/>all values ≥ 0"]
    
    RawAction --> Softmax
    Softmax --> ValidAction
    
    subgraph "Example"
        Ex1["[2.0, -1.0, 0.5]"]
        Ex2["[0.731, 0.090, 0.179]"]
        Ex1 --> Ex2
    end
```

The wrapper handles various input formats including lists, dictionaries, and nested structures, automatically extracting and normalizing the action values.

**Key Features:**
- Uses `softmax()` utility function from [rl_portfolio_management/util]()
- Handles list and dictionary action formats at [rl_portfolio_management/wrappers/softmax_actions.py:18-28]()
- Temperature parameter set to 1 for standard softmax behavior

Sources: [rl_portfolio_management/wrappers/softmax_actions.py:1-29](), [test/test_wrappers.py:19-26]()

## TransposeHistory Wrapper

The `TransposeHistory` wrapper reorders the dimensions of the `history` array to match different model architecture requirements, particularly for CNN models that expect specific input layouts.

### Dimension Reordering

```mermaid
graph TD
    OriginalHistory["Original History<br/>(assets, time, features)<br/>Default: (5, 50, 3)"]
    
    Transpose["np.transpose()<br/>axes=(2, 1, 0)<br/>Configurable ordering"]
    
    TransposedHistory["Transposed History<br/>(features, time, assets)<br/>Result: (3, 50, 5)"]
    
    OriginalHistory --> Transpose
    Transpose --> TransposedHistory
    
    subgraph "Observation Space Update"
        DictSpace["Dict Space<br/>history: Box(5,50,3)<br/>weights: Box(6,)"]
        UpdatedSpace["Dict Space<br/>history: Box(3,50,5)<br/>weights: Box(6,)"]
        DictSpace --> UpdatedSpace
    end
```

The wrapper preserves the dictionary structure of observations while only modifying the `history` component. The transpose axes are configurable through the constructor parameter.

**Configuration:**
- Default axes `(2, 1, 0)` at [rl_portfolio_management/wrappers/transpose_history.py:8]()
- Observation space updated to reflect new shape at [rl_portfolio_management/wrappers/transpose_history.py:14-21]()
- Applies transpose in both `step()` and `reset()` methods

Sources: [rl_portfolio_management/wrappers/transpose_history.py:1-32](), [test/test_wrappers.py:28-43]()

## Usage Patterns

### Model Architecture Compatibility

| Model Type | Required Wrappers | Input Shape | Notes |
|------------|------------------|-------------|-------|
| EIIE CNN | `TransposeHistory` | `(features, time, assets)` | Original paper format |
| MLP | `ConcatStates` | `(flattened_size,)` | Single input vector |
| Atari CNN | `ConcatStates` + padding | `(height, width, channels)` | Image-like format |
| Policy Gradient | `SoftmaxActions` | Any | Ensures valid actions |

### Common Wrapper Chains

```mermaid
graph TD
    BaseEnv["gym.make('CryptoPortfolioEIIE-v0')"]
    
    subgraph "Chain 1: EIIE Compatible"
        EIIE1["SoftmaxActions"]
        EIIE2["TransposeHistory"]
        BaseEnv --> EIIE1
        EIIE1 --> EIIE2
    end
    
    subgraph "Chain 2: MLP Compatible"  
        MLP1["SoftmaxActions"]
        MLP2["ConcatStates"]
        BaseEnv --> MLP1
        MLP1 --> MLP2
    end
    
    subgraph "Chain 3: Robust Training"
        Robust1["SoftmaxActions"]
        Robust2["TransposeHistory"] 
        Robust3["ConcatStates"]
        BaseEnv --> Robust1
        Robust1 --> Robust2
        Robust2 --> Robust3
    end
```

**Typical Usage:**
```python
env = gym.make("CryptoPortfolioEIIE-v0")
env = SoftmaxActions(env)  # Normalize actions
env = TransposeHistory(env)  # Reorder for CNN
```

Sources: [test/test_wrappers.py:9-10](), [test/test_wrappers.py:20-21](), [test/test_wrappers.py:33-34]()

## Testing and Validation

The wrapper test suite verifies correct transformation of observations and actions while maintaining environment interface compatibility.

### Test Coverage

| Test Function | Purpose | Validation |
|---------------|---------|------------|
| `test_concat()` | ConcatStates wrapper | 3D output shape, step/reset compatibility |
| `test_softmax()` | SoftmaxActions wrapper | Handles unnormalized actions |
| `test_transpose()` | TransposeHistory wrapper | Correct dimension reordering |

**Test Methodology:**
- Creates base environment with `gym.make("CryptoPortfolioEIIE-v0")`
- Applies wrapper and calls `reset()` and `step()` 
- Validates observation shapes and action handling
- Ensures `observation_space.contains(obs)` for wrapped observations

Sources: [test/test_wrappers.py:8-43]()

---

