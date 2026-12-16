<!-- source: DeepWiki mcp.deepwiki.com · repo google/tf-quant-finance · page 4 Stochastic Processes · fetched 2026-11-12 -->

# Stochastic Processes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_quant_finance/models/BUILD](tf_quant_finance/models/BUILD)
- [tf_quant_finance/models/__init__.py](tf_quant_finance/models/__init__.py)
- [tf_quant_finance/models/euler_sampling.py](tf_quant_finance/models/euler_sampling.py)
- [tf_quant_finance/models/euler_sampling_test.py](tf_quant_finance/models/euler_sampling_test.py)
- [tf_quant_finance/models/generic_ito_process.py](tf_quant_finance/models/generic_ito_process.py)
- [tf_quant_finance/models/generic_ito_process_test.py](tf_quant_finance/models/generic_ito_process_test.py)
- [tf_quant_finance/models/joined_ito_process.py](tf_quant_finance/models/joined_ito_process.py)
- [tf_quant_finance/models/joined_ito_process_test.py](tf_quant_finance/models/joined_ito_process_test.py)
- [tf_quant_finance/models/milstein_sampling.py](tf_quant_finance/models/milstein_sampling.py)
- [tf_quant_finance/models/milstein_sampling_test.py](tf_quant_finance/models/milstein_sampling_test.py)
- [tf_quant_finance/models/realized_volatility.py](tf_quant_finance/models/realized_volatility.py)
- [tf_quant_finance/models/realized_volatility_test.py](tf_quant_finance/models/realized_volatility_test.py)
- [tf_quant_finance/models/utils.py](tf_quant_finance/models/utils.py)
- [tf_quant_finance/models/utils_test.py](tf_quant_finance/models/utils_test.py)

</details>



This document describes the stochastic processes module in TensorFlow Quantitative Finance, which provides tools for modeling, simulating, and analyzing stochastic processes. In quantitative finance, stochastic processes are mathematical models used to represent the random evolution of financial variables such as asset prices, interest rates, and volatility over time.

The module primarily focuses on Itô processes and provides:
- A framework for defining general and specific stochastic processes
- Numerical schemes for path simulation (Euler and Milstein methods)
- Tools for analyzing path properties (realized volatility)
- Mechanisms for combining multiple processes with correlation

For specific models built on this framework, see [Interest Rate Models](#3) and [Option Pricing](#2).

Sources: [tf_quant_finance/models/__init__.py:1-60]()

## Core Components and Architecture

The stochastic processes module is structured around a hierarchy of classes and sampling methods that work together to provide a comprehensive framework for simulation and analysis.

```mermaid
graph TD
    A["ItoProcess"] -->|"abstract base class"| B["GenericItoProcess"]
    A -->|"abstract base class"| C["JoinedItoProcess"]
    A -->|"abstract base class"| M["Specialized Models"]
    M --> D["GeometricBrownianMotion"]
    M --> E["HullWhiteModel"]
    M --> F["HestonModel"]
    
    G["Sampling Methods"] --> H["euler_sampling"]
    G --> I["milstein_sampling"]
    
    B --> J["sample_paths()"]
    C --> J
    D --> J
    E --> J
    F --> J
    
    H --> J
    I --> J
    
    J --> K["Path Analysis"]
    K --> L["realized_volatility()"]
```

Sources: [tf_quant_finance/models/__init__.py:14-57](), [tf_quant_finance/models/generic_ito_process.py:27-205]()

### ItoProcess and Derivatives

The core abstraction is the `ItoProcess` class, which defines the interface for all stochastic processes. The most important concrete implementation is `GenericItoProcess`, which represents a general Itô process defined by drift and volatility functions. The library also provides specialized models for common financial processes.

```mermaid
classDiagram
    class ItoProcess {
        <<abstract>>
        +drift_fn()
        +volatility_fn()
        +dim()
        +dtype()
        +sample_paths()
    }
    
    class GenericItoProcess {
        -_dim: int
        -_drift_fn: callable
        -_volatility_fn: callable
        -_dtype: tf.DType
        +sample_paths()
        +fd_solver_backward()
    }
    
    class JoinedItoProcess {
        -_processes: List[ItoProcess]
        -_corr_structure: List
        +sample_paths()
    }
    
    ItoProcess <|-- GenericItoProcess
    ItoProcess <|-- JoinedItoProcess
```

Key components:

1. **ItoProcess**: Abstract base class defining the interface for all stochastic processes
2. **GenericItoProcess**: Implementation of a generic Itô process defined by drift and volatility functions
3. **JoinedItoProcess**: A process that combines multiple Itô processes with a specified correlation structure

Sources: [tf_quant_finance/models/generic_ito_process.py:27-187](), [tf_quant_finance/models/joined_ito_process.py:24-205]()

## Stochastic Process Definition

### Mathematical Background

An Itô process is a stochastic process that satisfies the stochastic differential equation (SDE):

```
dX_i = a_i(t, X) dt + Sum(S_{ij}(t, X) dW_j for 1 <= j <= n), 1 <= i <= n
```

where:
- `X` is an n-dimensional process
- `a_i(t, X)` is the drift function
- `S_{ij}(t, X)` is the volatility function
- `dW_j` represents independent Brownian motion increments

In the library, this is implemented by defining:
1. A drift function that returns the coefficient `a_i(t, X)`
2. A volatility function that returns the coefficient matrix `S_{ij}(t, X)`

Sources: [tf_quant_finance/models/generic_ito_process.py:33-62]()

### Implementation

To define a process, you create drift and volatility functions, then initialize a `GenericItoProcess`:

```python
# Example: Geometric Brownian Motion
def drift_fn(t, x):
  return mu * x

def vol_fn(t, x):
  return sigma * tf.expand_dims(x, -1)

process = tff.models.GenericItoProcess(
    dim=1, 
    drift_fn=drift_fn, 
    volatility_fn=vol_fn,
    dtype=tf.float64)
```

Both functions must accept time `t` and process state `x`, and return tensors of appropriate shape.

Sources: [tf_quant_finance/models/generic_ito_process.py:87-118]()

## Path Sampling Methods

The library provides two main numerical schemes for sampling paths from stochastic processes:

### 1. Euler Sampling

The Euler method is a first-order numerical scheme for solving SDEs. For an Itô process:

```
dX = a(t, X_t) dt + b(t, X_t) dW_t
```

The Euler discretization is:

```
X_{n+1} = X_n + a(t_n, X_n) dt + b(t_n, X_n) (W_{n+1} - W_n)
```

This is implemented in the `euler_sampling.sample()` function, which takes:
- Process dimension
- Drift and volatility functions
- Time points to sample
- Number of sample paths
- Initial state
- Time step size or number of steps
- Random number generation parameters

```mermaid
flowchart TD
    A["euler_sampling.sample()"] --> B["Input Processing"]
    B --> C["Time Grid Generation"]
    C --> D{"Precompute Normal Draws?"}
    
    D -->|"Yes"| E["Generate Normal Draws"]
    D -->|"No"| F["Generate On-the-fly"]
    
    E --> G["Time Stepping Loop"]
    F --> G
    
    G --> H["Drift Calculation"]
    H --> I["Volatility Calculation"]
    I --> J["State Update"]
    J --> K{"More Steps?"}
    
    K -->|"Yes"| G
    K -->|"No"| L["Sample Paths"]
```

Sources: [tf_quant_finance/models/euler_sampling.py:27-233](), [tf_quant_finance/models/euler_sampling.py:405-537]()

### 2. Milstein Sampling

The Milstein method is a second-order numerical scheme, more accurate than Euler for nonlinear processes:

```
X_{n+1} = X_n + a(t_n, X_n) dt + b(t_n, X_n) dW_n + 0.5*b(t_n, X_n)*b'(t_n, X_n)*((dW_n)^2 - dt)
```

For multi-dimensional processes, additional terms involving cross-derivatives and multiple stochastic integrals are required.

The implementation is similar to Euler sampling but adds:
- Volatility derivative calculation
- Higher-order terms for accuracy
- Stratonovich integral approximation

Sources: [tf_quant_finance/models/milstein_sampling.py:35-183]()

### Path Generation Flow

Both methods follow a similar workflow:

1. Process inputs and create time grid
2. Generate random normal draws (for Brownian increments)
3. Iterate through time steps:
   - Compute drift term
   - Compute diffusion term (and higher-order terms for Milstein)
   - Update state
4. Return sampled paths

```mermaid
sequenceDiagram
    participant User
    participant GenericItoProcess
    participant SamplingMethod
    participant RandomGenerator
    
    User->>GenericItoProcess: sample_paths(times, num_samples)
    GenericItoProcess->>SamplingMethod: sample(drift_fn, volatility_fn, ...)
    SamplingMethod->>RandomGenerator: generate_normal_draws()
    RandomGenerator-->>SamplingMethod: normal_draws
    
    loop For each time step
        SamplingMethod->>SamplingMethod: drift = drift_fn(t, X)
        SamplingMethod->>SamplingMethod: vol = volatility_fn(t, X)
        SamplingMethod->>SamplingMethod: X = X + drift*dt + vol*dW
    end
    
    SamplingMethod-->>GenericItoProcess: paths
    GenericItoProcess-->>User: paths
```

Sources: [tf_quant_finance/models/generic_ito_process.py:187-317](), [tf_quant_finance/models/euler_sampling.py:334-403]()

## Combining Processes

The `JoinedItoProcess` class allows you to combine multiple processes with a specified correlation structure. This is useful for modeling assets or risk factors with correlated randomness.

### Process Correlation Structure

When joining processes with dimensions d₁, d₂, ..., dₙ, the correlation is specified as a block-diagonal structure of correlation matrices that define how the Brownian motions of the processes are correlated.

```mermaid
flowchart TD
    subgraph "Process 1 (Dim=2)"
        P1D1["Dimension 1"]
        P1D2["Dimension 2"]
    end
    
    subgraph "Process 2 (Dim=3)"
        P2D1["Dimension 1"]
        P2D2["Dimension 2"]
        P2D3["Dimension 3"]
    end
    
    subgraph "Correlation Structure"
        C1["Corr Matrix 1 (2x2)"]
        C2["Corr Matrix 2 (3x3)"]
    end
    
    P1D1 --- C1
    P1D2 --- C1
    P2D1 --- C2
    P2D2 --- C2
    P2D3 --- C2
    
    C1 -->|"Cholesky"| CM["Combined Process (Dim=5)"]
    C2 -->|"Cholesky"| CM
```

Sources: [tf_quant_finance/models/joined_ito_process.py:30-101]()

### Implementation Details

The joined process:
1. Takes a list of processes and a list of correlation matrices
2. Creates a drift function that concatenates the drifts of individual processes
3. Creates a volatility function that:
   - Builds a block-diagonal matrix from individual volatilities
   - Applies the Cholesky decomposition of the correlation structure
   - Returns the combined volatility

Example usage:

```python
# Create two processes
process1 = tff.models.GeometricBrownianMotion(mu=0.05, sigma=0.2)
process2 = tff.models.hull_white.HullWhiteModel(mean_reversion=0.03, volatility=0.01)

# Define correlation structure
corr_matrix = [[1.0, 0.5], [0.5, 1.0]]

# Create joined process
joined_process = tff.models.JoinedItoProcess(
    [process1, process2],
    [corr_matrix])
```

Sources: [tf_quant_finance/models/joined_ito_process.py:177-204]()

## Path Analysis

### Realized Volatility

The module provides functionality to calculate realized volatility from sampled paths:

```python
realized_vol = tff.models.realized_volatility(
    sample_paths,
    returns_type=tff.models.ReturnsType.LOG,
    path_scale=tff.models.PathScale.ORIGINAL)
```

Two types of returns can be calculated:
1. **Logarithmic returns** (default): `R_k = log(S_{t_k} / S_{t_{k-1}})^2`
2. **Absolute returns**: `R_k = |S_{t_k} - S_{t_{k-1}}| / |S_{t_{k-1}}|`

The function supports:
- Custom time grids
- Scaling factors (e.g., for annualization)
- Different path scales (original or log)

Sources: [tf_quant_finance/models/realized_volatility.py:45-198]()

## Integration with Other Components

The stochastic processes module provides essential building blocks for other parts of the TF Quant Finance library:

```mermaid
graph TD
    A["Stochastic Processes"] -->|"used by"| B["Option Pricing"]
    A -->|"used by"| C["Interest Rate Models"]
    A -->|"leverages"| D["Mathematics Module"]
    A -->|"enables"| E["Monte Carlo Simulation"]
    
    D -->|"provides"| D1["Random Number Generation"]
    D -->|"provides"| D2["PDE Solvers"]
    D -->|"provides"| D3["Gradient Calculation"]
    
    A -->|"contains"| F1["GenericItoProcess"]
    A -->|"contains"| F2["euler_sampling"]
    A -->|"contains"| F3["milstein_sampling"]
    A -->|"contains"| F4["JoinedItoProcess"]
    A -->|"contains"| F5["realized_volatility"]
```

1. **Option Pricing**: Uses processes like Geometric Brownian Motion for Monte Carlo pricing
2. **Interest Rate Models**: Builds specialized processes like Hull-White and Heath-Jarrow-Morton
3. **PDE Methods**: `GenericItoProcess` provides `fd_solver_backward()` for solving the Feynman-Kac PDE

Sources: [tf_quant_finance/models/__init__.py:14-57](), [tf_quant_finance/models/generic_ito_process.py:319-605]()

## Example Usage

### Basic Process Sampling

```python
import tensorflow as tf
import tf_quant_finance as tff

# Define drift and volatility functions for GBM
def drift_fn(t, x):
  return 0.05 * x

def vol_fn(t, x):
  return 0.2 * tf.expand_dims(x, -1)

# Create process
process = tff.models.GenericItoProcess(
    dim=1, 
    drift_fn=drift_fn, 
    volatility_fn=vol_fn,
    dtype=tf.float64)

# Sample paths
paths = process.sample_paths(
    times=[0.1, 0.2, 0.3],
    num_samples=1000,
    initial_state=[1.0],
    time_step=0.01,
    random_type=tff.math.random.RandomType.SOBOL)

# Calculate realized volatility
vol = tff.models.realized_volatility(
    paths,
    scaling_factors=tf.sqrt(252.0),  # Annualization 
    returns_type=tff.models.ReturnsType.LOG)
```

Sources: [tf_quant_finance/models/generic_ito_process.py:46-80](), [tf_quant_finance/models/euler_sampling.py:67-107]()

### Multi-dimensional Process with Correlation

```python
# Define a 2D process with correlation
def drift_fn(t, x):
  return tf.zeros_like(x)

def vol_fn(t, x):
  # Create a 2x2 volatility matrix with correlation
  vol_1 = 0.2 * x[..., 0:1]
  vol_2 = 0.3 * x[..., 1:2]
  rho = 0.5
  vol_matrix = tf.constant([
      [1.0, rho],
      [rho, 1.0]
  ], dtype=x.dtype)
  vol_vector = tf.concat([vol_1, vol_2], axis=-1)
  return tf.linalg.diag(vol_vector) @ vol_matrix

process = tff.models.GenericItoProcess(
    dim=2, 
    drift_fn=drift_fn, 
    volatility_fn=vol_fn)

paths = process.sample_paths(
    times=[0.1, 0.2, 0.3],
    num_samples=1000,
    initial_state=[100.0, 100.0],
    time_step=0.01)
```

Sources: [tf_quant_finance/models/generic_ito_process_test.py:91-146]()

## Performance Considerations

- **Sampling method**: Euler is faster but less accurate than Milstein for nonlinear processes
- **Random number generation**: Different methods affect accuracy and performance:
  - `PSEUDO`: Standard TensorFlow random numbers
  - `SOBOL`, `HALTON`: Quasi-random sequences for better convergence
  - `ANTITHETIC`: Variance reduction technique
- **Precomputing random draws**: Can improve performance at the cost of memory usage
- **Time steps**: Smaller steps increase accuracy but slow computation
- **XLA compilation**: Can significantly improve performance for large simulations

```python
# Use XLA compilation for performance
@tf.function(jit_compile=True)
def sample_paths_fn():
  return process.sample_paths(
      times=times,
      num_samples=10000,
      initial_state=initial_state,
      time_step=0.01)

paths = sample_paths_fn()
```

Sources: [tf_quant_finance/models/euler_sampling.py:156-179](), [tf_quant_finance/models/generic_ito_process_test.py:30-68]()

---

