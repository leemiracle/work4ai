<!-- source: DeepWiki mcp.deepwiki.com · repo rll/rllab · extra page Recurrent Policies · fetched 2026-11-13 -->

# Recurrent Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sandbox/rocky/tf/core/layers.py](sandbox/rocky/tf/core/layers.py)
- [sandbox/rocky/tf/policies/gaussian_gru_policy.py](sandbox/rocky/tf/policies/gaussian_gru_policy.py)
- [sandbox/rocky/tf/policies/gaussian_lstm_policy.py](sandbox/rocky/tf/policies/gaussian_lstm_policy.py)

</details>



This document explains recurrent policies in rllab, which are policy networks that maintain internal state across timesteps. Unlike feedforward policies (see [MLP Policies](#3.2.1)), recurrent policies can handle partially observable environments and tasks requiring memory by capturing temporal dependencies in observation sequences.

## Overview

Recurrent policies in rllab maintain hidden state information between timesteps, enabling them to effectively "remember" past observations and actions. This is implemented using recurrent neural networks (RNNs), specifically LSTM (Long Short-Term Memory) and GRU (Gated Recurrent Unit) architectures.

```mermaid
graph TD
    subgraph "Policy System Architecture"
        BasePolicy["StochasticPolicy"]
        RecurrentPolicies["Recurrent Policies"]
        LSTM["GaussianLSTMPolicy"]
        GRU["GaussianGRUPolicy"]
        
        BasePolicy --> RecurrentPolicies
        RecurrentPolicies --> LSTM
        RecurrentPolicies --> GRU
    end
```

Sources: `sandbox/rocky/tf/policies/gaussian_lstm_policy.py`, `sandbox/rocky/tf/policies/gaussian_gru_policy.py`

## Common Structure

All recurrent policies in rllab share these characteristics:

1. They inherit from `StochasticPolicy`
2. They maintain internal state across timesteps
3. They implement the `recurrent=True` property
4. They provide methods for resetting state
5. They use the `RecurrentDiagonalGaussian` distribution for action sampling

The following diagram illustrates the common architecture:

```mermaid
graph TD
    subgraph "Recurrent Policy Structure"
        Input["Input Layer<br>(Obs + Prev Action)"]
        Feature["Optional Feature Network"]
        RNN["RNN Network<br>(LSTM/GRU)"]
        Mean["Mean Network"]
        LogStd["Log Std Parameter"]
        Action["Action Sampling"]
        
        Input --> Feature
        Feature --> RNN
        RNN --> Mean
        Mean --> Action
        LogStd --> Action
    end
    
    Obs["Observation"] --> Input
    PrevA["Previous Action"] --> Input
    PrevState["Previous Hidden State"] --> RNN
    
    RNN --> NewState["New Hidden State"]
    Action --> OutputAction["Action"]
```

Sources: `sandbox/rocky/tf/policies/gaussian_lstm_policy.py:15-137`, `sandbox/rocky/tf/policies/gaussian_gru_policy.py:15-134`

## LSTM-Based Policies

### GaussianLSTMPolicy

The `GaussianLSTMPolicy` class provides an implementation of a policy that uses an LSTM network to compute action means and maintains both hidden and cell states across timesteps.

```mermaid
graph TD
    subgraph "GaussianLSTMPolicy Components"
        InputLayer["l_input<br>Shape=(None,None,input_dim)"]
        FeatureNetwork["feature_network<br>(Optional)"]
        MeanNetwork["mean_network<br>(LSTMNetwork)"]
        LogStdLayer["l_log_std"]
        RecurrentGaussian["RecurrentDiagonalGaussian"]
        
        InputLayer --> FeatureNetwork
        FeatureNetwork --> MeanNetwork
        MeanNetwork --> Action["Actions"]
        LogStdLayer --> Action
        Action --> RecurrentGaussian
    end
    
    subgraph "Internal State"
        PrevActions["prev_actions"]
        PrevHiddens["prev_hiddens"]
        PrevCells["prev_cells"]
    end
```

Key characteristics:
- Maintains three state components: previous actions, hidden states, and cell states
- Uses an `LSTMNetwork` to compute action means
- Has learnable or fixed standard deviation parameters
- Supports optional feature extraction before the LSTM layer

#### Implementation Details

The core implementation is in `GaussianLSTMPolicy` class with these key components:

1. **Initialization**: Sets up the network architecture, including optional feature extraction
   ```python
   # From constructor
   mean_network = LSTMNetwork(
       input_shape=(feature_dim,),
       input_layer=l_feature,
       output_dim=action_dim,
       hidden_dim=hidden_dim,
       hidden_nonlinearity=hidden_nonlinearity,
       output_nonlinearity=output_nonlinearity,
       lstm_layer_cls=lstm_layer_cls,
       name="mean_network"
   )
   ```

2. **State Management**: Maintains and resets internal state
   ```python
   # State reset method
   def reset(self, dones=None):
       if dones is None:
           dones = [True]
       dones = np.asarray(dones)
       if self.prev_actions is None or len(dones) != len(self.prev_actions):
           self.prev_actions = np.zeros((len(dones), self.action_space.flat_dim))
           self.prev_hiddens = np.zeros((len(dones), self.hidden_dim))
           self.prev_cells = np.zeros((len(dones), self.hidden_dim))
   ```

3. **Action Sampling**: Gets action based on observation and current state
   ```python
   # Action sampling method
   def get_actions(self, observations):
       # Process observations 
       # Update internal state
       # Sample actions
       means, log_stds, hidden_vec, cell_vec = self.f_step_mean_std(
           all_input, np.hstack([self.prev_hiddens, self.prev_cells]))
       rnd = np.random.normal(size=means.shape)
       actions = rnd * np.exp(log_stds) + means
   ```

Sources: `sandbox/rocky/tf/policies/gaussian_lstm_policy.py:14-229`

## GRU-Based Policies

### GaussianGRUPolicy

The `GaussianGRUPolicy` class is similar to `GaussianLSTMPolicy` but uses a GRU network instead of LSTM. GRU has a simpler architecture with only a hidden state (no separate cell state).

```mermaid
graph TD
    subgraph "GaussianGRUPolicy Components"
        InputLayer["l_input<br>Shape=(None,None,input_dim)"]
        FeatureNetwork["feature_network<br>(Optional)"]
        MeanNetwork["mean_network<br>(GRUNetwork)"]
        LogStdLayer["l_log_std"]
        RecurrentGaussian["RecurrentDiagonalGaussian"]
        
        InputLayer --> FeatureNetwork
        FeatureNetwork --> MeanNetwork
        MeanNetwork --> Action["Actions"]
        LogStdLayer --> Action
        Action --> RecurrentGaussian
    end
    
    subgraph "Internal State"
        PrevActions["prev_actions"]
        PrevHiddens["prev_hiddens"]
    end
```

Key characteristics:
- Maintains two state components: previous actions and hidden states
- Uses a `GRUNetwork` to compute action means
- Has learnable or fixed standard deviation parameters
- Generally more computationally efficient than LSTM

#### Implementation Details

The core implementation is in `GaussianGRUPolicy` class with these key components:

1. **Initialization**: Sets up the network architecture
   ```python
   # From constructor
   mean_network = GRUNetwork(
       input_shape=(feature_dim,),
       input_layer=l_feature,
       output_dim=action_dim,
       hidden_dim=hidden_dim,
       hidden_nonlinearity=hidden_nonlinearity,
       output_nonlinearity=output_nonlinearity,
       gru_layer_cls=gru_layer_cls,
       name="mean_network"
   )
   ```

2. **State Management**: Simpler than LSTM as it only maintains hidden state
   ```python
   # State reset method
   def reset(self, dones=None):
       if dones is None:
           dones = [True]
       dones = np.asarray(dones)
       if self.prev_actions is None or len(dones) != len(self.prev_actions):
           self.prev_actions = np.zeros((len(dones), self.action_space.flat_dim))
           self.prev_hiddens = np.zeros((len(dones), self.hidden_dim))
   ```

3. **Action Sampling**: Similar process to LSTM but with simpler state
   ```python
   # Action sampling method
   def get_actions(self, observations):
       # Process observations
       # Update internal state
       # Sample actions
       means, log_stds, hidden_vec = self.f_step_mean_std(
           all_input, self.prev_hiddens)
       rnd = np.random.normal(size=means.shape)
       actions = rnd * np.exp(log_stds) + means
   ```

Sources: `sandbox/rocky/tf/policies/gaussian_gru_policy.py:15-226`

## Underlying RNN Implementations

### LSTM Layer

The LSTM layer in rllab implements the standard LSTM update equations:

```
Incoming gate:     i(t) = σ(W_xi·x(t) + W_hi·h(t-1) + w_ci·c(t-1) + b_i)
Forget gate:       f(t) = σ(W_xf·x(t) + W_hf·h(t-1) + w_cf·c(t-1) + b_f)
Cell gate:         c(t) = f(t)·c(t-1) + i(t)·tanh(W_xc·x(t) + W_hc·h(t-1) + b_c)
Out gate:          o(t) = σ(W_xo·x(t) + W_ho·h(t-1) + w_co·c(t) + b_o)
New hidden state:  h(t) = o(t)·tanh(c(t))
```

The LSTM implementation supports optional peepholes (connections from the cell state to the gates) and layer normalization.

Sources: `sandbox/rocky/tf/core/layers.py:1341-1489`

### GRU Layer

The GRU layer implements these update equations:

```
Reset gate:        r(t) = σ(W_xr·x(t) + W_hr·h(t-1) + b_r)
Update gate:       u(t) = σ(W_xu·x(t) + W_hu·h(t-1) + b_u)
Cell gate:         c(t) = tanh(W_xc·x(t) + r(t)·(W_hc·h(t-1)) + b_c)
New hidden state:  h(t) = (1-u(t))·h(t-1) + u(t)·c(t)
```

GRU also supports layer normalization for improved training stability.

Sources: `sandbox/rocky/tf/core/layers.py:942-1147`

## Configuration and Usage

### Key Parameters

When initializing recurrent policies, these parameters are important:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `hidden_dim` | Dimension of hidden state | 32 |
| `feature_network` | Optional network for feature extraction | None |
| `state_include_action` | Whether to include previous action as input | True |
| `hidden_nonlinearity` | Nonlinearity for hidden layers | tf.tanh |
| `learn_std` | Whether std dev should be learned | True |
| `init_std` | Initial standard deviation | 1.0 |

### Using Recurrent Policies

To use recurrent policies:

1. **Initialization**:
   ```python
   policy = GaussianLSTMPolicy(
       name="policy",
       env_spec=env.spec,
       hidden_dim=32
   )
   ```

2. **State Reset**: Reset at the beginning of episodes
   ```python
   policy.reset()  # For single environment
   # or
   policy.reset(dones)  # For vectorized environments
   ```

3. **Action Sampling**:
   ```python
   action, agent_info = policy.get_action(observation)
   # or for vectorized environments
   actions, agent_info = policy.get_actions(observations)
   ```

## Choosing Between LSTM and GRU

When deciding which recurrent policy to use:

- **GRU** advantages:
  - Computationally more efficient (fewer parameters)
  - Often works well for shorter-term dependencies
  - Faster training and inference

- **LSTM** advantages:
  - Better at capturing long-term dependencies
  - More stable memory with separate cell state
  - Generally more powerful for complex sequential tasks

For most RL tasks, either architecture can work well, and the choice often comes down to empirical performance and computational constraints.

## Vectorized Execution

Both `GaussianLSTMPolicy` and `GaussianGRUPolicy` support vectorized execution for parallel environments:

1. Maintain internal state for each environment instance
2. Process batches of observations simultaneously
3. Track which environments have been reset
4. Return batches of actions

This vectorization enables efficient training with parallel environment instances.

Sources: `sandbox/rocky/tf/policies/gaussian_lstm_policy.py:162-210`, `sandbox/rocky/tf/policies/gaussian_gru_policy.py:159-203`

---

