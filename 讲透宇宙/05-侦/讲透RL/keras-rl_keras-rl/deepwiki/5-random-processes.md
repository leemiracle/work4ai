<!-- source: DeepWiki mcp.deepwiki.com · repo keras-rl/keras-rl · page 5 Random Processes · fetched 2026-11-13 -->

# Random Processes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [rl/random.py](rl/random.py)

</details>



## Purpose and Scope

This document details the random process implementations in keras-rl that are primarily used for exploration in continuous action space environments. These processes add controlled noise to agents' actions to encourage exploration during training. For information about discrete exploration strategies like epsilon-greedy, see [Policies](#2.2).

## Random Process Architecture

The random processes in keras-rl follow a hierarchical class structure designed for flexibility and extensibility:

```mermaid
classDiagram
    class "RandomProcess" {
        <<abstract>>
        +reset_states()
    }
    
    class "AnnealedGaussianProcess" {
        +mu: float
        +sigma: float
        +sigma_min: float
        +n_steps: int
        +current_sigma(): float
    }
    
    class "GaussianWhiteNoiseProcess" {
        +size: int
        +sample(): ndarray
    }
    
    class "OrnsteinUhlenbeckProcess" {
        +theta: float
        +dt: float
        +x_prev: ndarray
        +sample(): ndarray
        +reset_states()
    }
    
    "RandomProcess" <|-- "AnnealedGaussianProcess"
    "AnnealedGaussianProcess" <|-- "GaussianWhiteNoiseProcess"
    "AnnealedGaussianProcess" <|-- "OrnsteinUhlenbeckProcess"
```

Sources: [rl/random.py:5-58]()

The base `RandomProcess` class defines the minimal interface for all random processes. The `AnnealedGaussianProcess` extends this with the ability to gradually reduce noise magnitude over time, facilitating the transition from exploration to exploitation during training.

## Random Process Types

### Gaussian White Noise Process

The `GaussianWhiteNoiseProcess` implements simple Gaussian noise sampling from a normal distribution:

```mermaid
graph TD
    subgraph "GaussianWhiteNoiseProcess"
        Params["Parameters:
        - mu (mean)
        - sigma (std dev)
        - sigma_min
        - n_steps_annealing
        - size (output dimension)"] --> Sample["sample():
        np.random.normal(mu, current_sigma, size)"]
    end
```

Sources: [rl/random.py:31-39]()

Key characteristics:
- Independent samples: Each noise sample is independent of previous ones
- No temporal structure: Noise has no time-dependent correlation
- Annealing capability: Noise magnitude can decrease over time 
- Implementation: Simple normal distribution sampling

### Ornstein-Uhlenbeck Process

The `OrnsteinUhlenbeckProcess` generates temporally correlated noise, particularly useful for physical control problems where actions should change smoothly:

```mermaid
graph LR
    subgraph "Ornstein-Uhlenbeck Process"
        Previous["x_t-1"] --> Update["x_t = x_t-1 + θ(μ - x_t-1)dt + σ√dt·N(0,1)"]
        Update --> Current["x_t"]
        Current --> |"Next step"| Previous
    end
```

Sources: [rl/random.py:42-58]()

Key characteristics:
- Mean-reverting: The process tends to drift toward its mean value μ
- Temporally correlated: Each sample depends on the previous sample
- Controlled volatility: Parameter θ controls how quickly the process reverts to the mean
- Physical relevance: Well-suited for physical control tasks requiring smooth action changes

The implementation follows the standard update equation as shown in the diagram above, with the exact code at [rl/random.py:52]().

## Noise Annealing

Both noise processes support annealing through the `AnnealedGaussianProcess` parent class:

```mermaid
graph TD
    Start["Training Start"] --> Initial["Initial sigma = σ"]
    Initial --> |"Training progresses"| Annealing["Sigma decreases linearly"]
    Annealing --> Final["Final sigma = σ_min"]
    
    subgraph "Sigma Calculation"
        Formula["σ_current = max(σ_min, m * steps + c)
        where m = -(σ - σ_min)/n_steps_annealing"]
    end
```

Sources: [rl/random.py:10-28]()

The annealing process:
1. Begins with initial standard deviation (`sigma`)
2. Linearly decreases according to a computed slope
3. Reaches a minimum value (`sigma_min`)
4. Occurs over a specified number of steps (`n_steps_annealing`)

This enables smooth transition from exploration (high noise) to exploitation (low noise) over the course of training.

## Usage in Agents

Random processes are primarily used in continuous action space agents such as DDPG and NAF:

```mermaid
graph TD
    subgraph "Agent Integration"
        DDPG["DDPGAgent"] --> |"uses"| OU["OrnsteinUhlenbeckProcess"]
        NAF["NAFAgent"] --> |"uses"| OU
    end
    
    subgraph "Action Selection Flow"
        Agent["Agent"] --> |"1. Get action from"| Network["Actor Network"]
        Network --> |"2. Return deterministic action"| Action["Deterministic Action"]
        Action --> |"3. Add noise"| Noise["action + noise"]
        RP["random_process.sample()"] --> |"Generates"| Noise
        Noise --> |"4. Apply to"| Env["Environment"]
    end
```

The typical usage pattern in an agent:

1. Initialize a random process in the agent constructor
2. Reset the process state at the beginning of each episode via `reset_states()`
3. Add noise from `sample()` to deterministic actions during training
4. Utilize the annealing mechanism to gradually reduce exploration

## Process Selection Guidelines

When choosing a random process for exploration, consider these guidelines:

| Process Type | Best For | Characteristics |
|--------------|----------|-----------------|
| Gaussian White Noise | Simple problems, discrete timesteps | Independent samples, simple implementation |
| Ornstein-Uhlenbeck | Physical control, continuous timesteps | Temporally correlated, mean-reverting, smooth transitions |

For most physical control problems (robotics, pendulums, etc.), the Ornstein-Uhlenbeck process is recommended due to its temporal correlation properties which produce more natural exploration behavior.

## Implementation Details

### Process Parameters

When configuring random processes, the following parameters are important:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `mu` | Mean of the noise distribution | 0.0 (for zero-centered noise) |
| `sigma` | Initial standard deviation | 0.1-0.3 (environment dependent) |
| `sigma_min` | Minimum standard deviation | 0.01-0.1 (for final exploitation) |
| `n_steps_annealing` | Steps to reach minimum sigma | 10,000-1,000,000 (task dependent) |
| `theta` (OU only) | Mean reversion rate | 0.15-0.3 (higher = faster reversion) |
| `dt` (OU only) | Time step size | 0.01-0.1 (simulation dependent) |

### Example Configuration

A typical configuration for the Ornstein-Uhlenbeck process in a DDPG agent:

```python
# For a typical control problem
random_process = OrnsteinUhlenbeckProcess(
    theta=0.15,         # Mean reversion rate
    mu=0.0,             # Mean (usually zero)
    sigma=0.2,          # Initial noise magnitude 
    dt=0.01,            # Time step
    sigma_min=0.05,     # Final noise magnitude
    n_steps_annealing=100000  # Annealing duration
)
```

## Conclusion

Random processes provide the exploration mechanism for continuous action space reinforcement learning algorithms. The selection of an appropriate process and its parameters can significantly impact learning efficiency. The keras-rl library implements both simple Gaussian White Noise and temporally-correlated Ornstein-Uhlenbeck processes, with support for annealing to smoothly transition from exploration to exploitation during training.

Sources: [rl/random.py:1-59]()

---

