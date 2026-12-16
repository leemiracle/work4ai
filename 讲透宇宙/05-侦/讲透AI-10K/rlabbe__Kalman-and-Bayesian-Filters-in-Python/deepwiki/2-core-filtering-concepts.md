<!-- source: DeepWiki mcp.deepwiki.com · repo rlabbe/Kalman-and-Bayesian-Filters-in-Python · page 2 Core Filtering Concepts · fetched 2026-11-19 -->

# Core Filtering Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01-g-h-filter.ipynb](01-g-h-filter.ipynb)
- [02-Discrete-Bayes.ipynb](02-Discrete-Bayes.ipynb)
- [03-Gaussians.ipynb](03-Gaussians.ipynb)
- [04-One-Dimensional-Kalman-Filters.ipynb](04-One-Dimensional-Kalman-Filters.ipynb)
- [05-Multivariate-Gaussians.ipynb](05-Multivariate-Gaussians.ipynb)

</details>



This page provides an overview of the core concepts that underpin filtering and state estimation in the Kalman-and-Bayesian-Filters-in-Python repository. It covers the fundamental mathematical principles, filter types, and relationships between them. For specific implementation details of individual filters, please see related wiki pages like [g-h Filter](#2.1), [Discrete Bayes Filter](#2.2), [Gaussian Models](#2.3), and [One-Dimensional Kalman Filter](#2.4).

## Filtering Fundamentals

Filtering is the process of estimating the state of a system from noisy or uncertain measurements. This is a fundamental problem in tracking, navigation, and control systems. All filters in this repository follow a similar pattern:

1. **Predict**: Use a model to predict the next state based on the current state
2. **Update**: Incorporate new measurements to refine the prediction

```mermaid
flowchart LR
    A["Initial State\nEstimate"] --> B["Predict"]
    B --> C["Predicted State"]
    D["Measurement"] --> E["Update"]
    C --> E
    E --> F["Updated State\nEstimate"]
    F -->|Next Timestep| B
```

**Diagram: Basic Filtering Cycle**

Sources: [01-g-h-filter.ipynb:72-88](), [02-Discrete-Bayes.ipynb:78-106](), [04-One-Dimensional-Kalman-Filters.ipynb:66-72]()

The key difference between various filters is how they represent uncertainty and perform the predict and update steps.

## Filter Types and Progression

The repository presents a progression of increasingly sophisticated filtering techniques:

```mermaid
flowchart TD
    A["g-h Filter"] -->|"Adds Probability\nTheory"| B["Discrete Bayes Filter"]
    B -->|"Adds Continuous\nState Space"| C["Gaussian Filter"]
    C -->|"Adds Optimal\nUpdates"| D["Kalman Filter"]
    D -->|"Adds Multi-\nDimensional States"| E["Multivariate Kalman Filter"]
    E -->|"Adds Nonlinear\nTransformations"| F["Extended & Unscented\nKalman Filters"]
    F -->|"Adds Non-Gaussian\nDistributions"| G["Particle Filters"]
```

**Diagram: Filter Progression**

Sources: [01-g-h-filter.ipynb:72-95](), [02-Discrete-Bayes.ipynb:66-77](), [03-Gaussians.ipynb:62-96](), [04-One-Dimensional-Kalman-Filters.ipynb:66-72]()

### g-h Filter

The g-h filter (also known as the alpha-beta filter) is the simplest form of filter presented. It uses weighted averages to combine predictions with measurements.

Key characteristics:
- Uses simple weighted averaging
- No probability theory
- Easy to implement and computationally efficient
- Limited handling of uncertainty

Sources: [01-g-h-filter.ipynb:72-95]()

### Discrete Bayes Filter

The Discrete Bayes filter introduces probability theory to filtering. It represents the state as a discrete probability distribution.

Key characteristics:
- Handles uncertainty through probability distributions
- Can represent multimodal beliefs (multiple possible states)
- Requires discretization of the state space
- Computationally expensive for large state spaces

Sources: [02-Discrete-Bayes.ipynb:66-106]()

### Gaussian Models

Gaussian (normal) distributions provide a way to represent continuous probability distributions with just two parameters: mean and variance/covariance.

Key characteristics:
- Enables continuous state representation
- Computationally efficient
- Requires only mean and variance to represent uncertainty
- Limited to unimodal, symmetric uncertainty

Sources: [03-Gaussians.ipynb:62-106]()

### Kalman Filter

The Kalman filter combines Gaussian representations with optimal update equations to provide the best possible state estimate under certain assumptions.

Key characteristics:
- Optimal for linear systems with Gaussian noise
- Computationally efficient
- Handles continuous states
- Maintains uncertainty representation throughout the filtering process

Sources: [04-One-Dimensional-Kalman-Filters.ipynb:66-72]()

## Mathematical Representations

The different filters use different mathematical representations for states and uncertainty:

```mermaid
graph TB
    subgraph "Discrete Representations"
        A["Discrete State Vector"]
        B["Discrete Probability\nDistribution"]
    end
    
    subgraph "Continuous Representations"
        C["Single Point\nEstimate"]
        D["Gaussian\nDistribution"]
        E["Multivariate\nGaussian"]
        F["Particle Set"]
    end
    
    A -->|"Used in"| G["Simple trackers"]
    B -->|"Used in"| H["Discrete Bayes Filter"]
    C -->|"Used in"| I["g-h Filter"]
    D -->|"Used in"| J["One-Dimensional\nKalman Filter"]
    E -->|"Used in"| K["Multivariate\nKalman Filter"]
    F -->|"Used in"| L["Particle Filter"]
```

**Diagram: Mathematical Representations in Different Filters**

Sources: [02-Discrete-Bayes.ipynb:113-169](), [03-Gaussians.ipynb:96-145](), [04-One-Dimensional-Kalman-Filters.ipynb:92-117]()

### Bayesian Framework

All the filters in this repository (except the basic g-h filter) can be understood within the Bayesian framework, which gives us:

1. **Prior Probability**: Our belief about the state before a measurement
2. **Likelihood**: The probability of a measurement given a state
3. **Posterior Probability**: Our updated belief after incorporating the measurement

The Bayes' theorem that relates these is:

```
P(state|measurement) ∝ P(measurement|state) × P(state)
```

Where:
- P(state|measurement) is the posterior
- P(measurement|state) is the likelihood
- P(state) is the prior

Sources: [02-Discrete-Bayes.ipynb:115-144](), [03-Gaussians.ipynb:102-124]()

## Prediction and Update Equations

Each filter has specific equations for the predict and update steps:

### g-h Filter:
- Predict: `x_pred = x + dx`
- Update: `x = x_pred + g × (z - x_pred)`
- Update: `dx = dx + h × (z - x_pred) / dt`

Where:
- `x` is the state
- `dx` is the rate of change
- `z` is the measurement
- `g` and `h` are filter parameters

Sources: [01-g-h-filter.ipynb:200-225]()

### Discrete Bayes Filter:
- Predict: `prior = convolve(posterior, motion_model)`
- Update: `posterior = prior * likelihood`
- Normalize: `posterior = posterior / sum(posterior)`

Sources: [02-Discrete-Bayes.ipynb:490-512]()

### Kalman Filter:
- Predict: `x = F·x + B·u`
- Predict: `P = F·P·Fᵀ + Q`
- Update (Kalman Gain): `K = P·Hᵀ·(H·P·Hᵀ + R)⁻¹`
- Update (State): `x = x + K·(z - H·x)`
- Update (Covariance): `P = (I - K·H)·P`

Where:
- `x` is the state
- `P` is the covariance
- `F` is the state transition matrix
- `B` is the control input matrix
- `u` is the control input
- `Q` is the process noise covariance
- `H` is the measurement matrix
- `R` is the measurement noise covariance
- `z` is the measurement
- `K` is the Kalman gain

Sources: [04-One-Dimensional-Kalman-Filters.ipynb:400-430]()

## Implementation Structure

The filters in this repository are implemented with a common structure:

```mermaid
classDiagram
    class "Filter" {
        +predict()
        +update()
        +get_state()
        +get_uncertainty()
    }
    
    class "g-h Filter" {
        +x (state)
        +dx (velocity)
        +g, h (parameters)
        +predict()
        +update(z)
    }
    
    class "Discrete Bayes Filter" {
        +belief (probability distribution)
        +predict(motion_model)
        +update(likelihood)
    }
    
    class "Kalman Filter" {
        +x (state mean)
        +P (state covariance)
        +F, Q (prediction parameters)
        +H, R (measurement parameters)
        +predict()
        +update(z)
    }
    
    "Filter" <|-- "g-h Filter"
    "Filter" <|-- "Discrete Bayes Filter"
    "Filter" <|-- "Kalman Filter"
```

**Diagram: Filter Class Structure**

Sources: [01-g-h-filter.ipynb:310-350](), [02-Discrete-Bayes.ipynb:490-520](), [04-One-Dimensional-Kalman-Filters.ipynb:530-580]()

## Key Concepts Summary

| Filter Type | State Representation | Uncertainty Representation | Advantages | Limitations |
|-------------|----------------------|---------------------------|------------|-------------|
| g-h Filter | Point estimate | None (implicit in g and h) | Simple, computationally efficient | Limited handling of uncertainty |
| Discrete Bayes | Discrete probability | Full probability distribution | Can handle multimodal distributions | Computationally expensive for large state spaces |
| Kalman Filter | Continuous Gaussian mean | Covariance matrix | Optimal for linear systems, efficient | Limited to Gaussian uncertainty, linear systems |

Sources: [01-g-h-filter.ipynb:72-95](), [02-Discrete-Bayes.ipynb:66-106](), [03-Gaussians.ipynb:62-106](), [04-One-Dimensional-Kalman-Filters.ipynb:66-95]()

## Common Applications

State estimation filters are used in a wide range of applications:

1. **Navigation Systems**:
   - GPS position filtering
   - Inertial navigation systems
   - Autonomous vehicle localization

2. **Control Systems**:
   - Robot control
   - Aircraft autopilots
   - Process control

3. **Signal Processing**:
   - Noise reduction
   - Signal tracking
   - Sensor fusion

4. **Financial Analysis**:
   - Stock price prediction
   - Economic indicator filtering
   - Trend analysis

Sources: [01-g-h-filter.ipynb:80-88](), [04-One-Dimensional-Kalman-Filters.ipynb:66-72]()

## Mathematical Foundation

At their core, all these filters are based on:

1. **Probability Theory**: Representing uncertainty through probability distributions
2. **Bayes' Theorem**: Updating beliefs based on evidence
3. **Linear Algebra**: Matrix operations for efficient computation in higher dimensions

The power of these filtering techniques comes from their ability to:
- Handle noise and uncertainty in both the system and measurements
- Incorporate prior knowledge and models
- Optimally combine information from different sources
- Provide estimates of the uncertainty in the results

Sources: [02-Discrete-Bayes.ipynb:115-144](), [03-Gaussians.ipynb:102-124]()

The material presented in this wiki page provides the foundation for understanding the more complex filtering techniques detailed in subsequent pages, where multidimensional states, nonlinear systems, and non-Gaussian distributions are addressed.

---

