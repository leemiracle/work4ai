<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/planet · page 3 Models · fetched 2026-11-24 -->

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [planet/models/drnn.py](planet/models/drnn.py)
- [planet/models/rssm.py](planet/models/rssm.py)
- [planet/models/ssm.py](planet/models/ssm.py)
- [planet/scripts/configs.py](planet/scripts/configs.py)

</details>



This document covers PlaNet's core state-space model architectures and their implementations. These models serve as the foundation for learning world dynamics from pixel observations in model-based reinforcement learning. For information about neural network architectures used for encoding and decoding, see [Networks](#6). For details on how models are configured and selected, see [Configuration System](#2).

## Purpose and Scope

The models module provides three different state-space model architectures that learn to predict future states and observations given past states and actions. Each model implements a common interface defined in the base class and can be selected through the configuration system. The models are designed to work with sequential data and support both prior (prediction without observation) and posterior (prediction with observation) inference.

## Model Architecture Overview

PlaNet implements three state-space model variants that share a common design pattern but differ in their internal architectures:

```mermaid
graph TB
    subgraph "Common Interface"
        A["Base.transition_tpl"] --> B["Prior State Prediction"]
        C["Base.posterior_tpl"] --> D["Posterior State Update"]
    end
    
    subgraph "Model Implementations"
        E["RSSM"] --> F["GRU + Stochastic States"]
        G["SSM"] --> H["Feed-forward Transition"]
        I["DRNN"] --> J["Dual GRU Architecture"]
    end
    
    subgraph "State Components"
        K["mean"] --> L["Distribution Parameters"]
        M["stddev"] --> L
        N["sample"] --> O["Latent State"]
        P["belief/encoder_state"] --> Q["Deterministic State"]
        R["rnn_state/decoder_state"] --> Q
    end
    
    E --> A
    E --> C
    G --> A
    G --> C
    I --> A
    I --> C
    
    B --> K
    B --> M
    B --> N
    D --> K
    D --> M
    D --> N
    
    F --> P
    F --> R
    H --> N
    J --> P
    J --> R
```

**Model State Prediction Flow**

```mermaid
graph LR
    subgraph "Input Processing"
        A["prev_state"] --> D["Model._transition"]
        B["prev_action"] --> D
        C["zero_obs"] --> D
    end
    
    subgraph "Prior Prediction"
        D --> E["Prior State"]
        E --> F["mean, stddev, sample"]
    end
    
    subgraph "Posterior Update"
        G["prev_state"] --> J["Model._posterior"]
        H["prev_action"] --> J
        I["observation"] --> J
        J --> K["Posterior State"]
        K --> L["mean, stddev, sample"]
    end
    
    subgraph "Feature Extraction"
        F --> M["features_from_state"]
        L --> M
        M --> N["Decoder Features"]
    end
```

Sources: [planet/models/base.py](), [planet/models/rssm.py:26-141](), [planet/models/ssm.py:26-118](), [planet/models/drnn.py:26-145]()

## Model Selection and Configuration

The model type is selected through the configuration system, which creates appropriate model instances based on the `model` parameter:

| Model Type | Configuration Key | Primary Use Case |
|------------|------------------|------------------|
| `RSSM` | `model='rssm'` | Default model with recurrent belief state |
| `SSM` | `model='ssm'` | Simpler feed-forward transitions |
| `DRNN` | `model='drnn'` | Complex dual-recurrent architecture |

```mermaid
graph TD
    subgraph "Configuration Flow"
        A["configs._model_components"] --> B{"params.get('model')"}
        B -->|"'rssm'"| C["models.RSSM"]
        B -->|"'ssm'"| D["models.SSM"] 
        B -->|"'drnn'"| E["models.DRNN"]
    end
    
    subgraph "Parameter Binding"
        C --> F["tools.bind with state_size, belief_size, embed_size"]
        D --> G["tools.bind with state_size, embed_size"]
        E --> H["tools.bind with state_size, belief_size, embed_size"]
    end
    
    subgraph "Configuration Parameters"
        I["state_size: 30"] --> F
        J["model_size: 200"] --> F
        K["future_rnn: True"] --> F
        L["mean_only: False"] --> F
        M["min_stddev: 1e-1"] --> F
        N["activation: relu"] --> F
        O["model_layers: 1"] --> F
    end
```

Sources: [planet/scripts/configs.py:106-151]()

## RSSM (Recurrent State-Space Model)

The `RSSM` class implements a recurrent state-space model that maintains both deterministic (belief) and stochastic (sample) state representations. It uses a GRU cell to maintain temporal dependencies.

### Architecture Components

```mermaid
graph TB
    subgraph "RSSM State Flow"
        A["prev_sample + prev_action"] --> B["Dense Layers"]
        B --> C["GRU Cell"]
        C --> D["belief state"]
        D --> E["Dense Layers"]
        E --> F["mean, stddev"]
        F --> G["sample ~ N(mean, stddev)"]
    end
    
    subgraph "Posterior Update"
        H["belief + observation"] --> I["Dense Layers"]
        I --> J["posterior mean, stddev"]
        J --> K["posterior sample"]
    end
    
    subgraph "State Components"
        L["mean: state_size"]
        M["stddev: state_size"] 
        N["sample: state_size"]
        O["belief: belief_size"]
        P["rnn_state: belief_size"]
    end
```

### Key Methods

- **`_transition`**: Computes prior state prediction from previous state and action
- **`_posterior`**: Updates state estimate given observation  
- **`features_from_state`**: Concatenates sample and belief for decoder input
- **`dist_from_state`**: Creates multivariate normal distribution from state parameters

The RSSM maintains a `belief_size` dimensional deterministic state through a GRU and a `state_size` dimensional stochastic state through sampling.

Sources: [planet/models/rssm.py:26-141]()

## SSM (State-Space Model)

The `SSM` class implements a simpler state-space model using only feed-forward networks for transitions. It lacks the recurrent belief state of RSSM.

### Architecture Components

```mermaid
graph TB
    subgraph "SSM Transition"
        A["prev_sample + prev_action"] --> B["Dense Layer"]
        B --> C["mean, stddev outputs"]
        C --> D["sample ~ N(mean, stddev)"]
    end
    
    subgraph "SSM Posterior"
        E["prior_mean + prior_stddev + observation"] --> F["Dense Layer"]
        F --> G["posterior mean, stddev"]
        G --> H["posterior sample"]
    end
    
    subgraph "State Components"
        I["mean: state_size"]
        J["stddev: state_size"]
        K["sample: state_size"]
    end
```

### Key Differences from RSSM

- No recurrent belief state - only stochastic sample state
- `features_from_state` returns only the sample (no belief concatenation)
- Simpler architecture with fewer parameters
- Faster computation but potentially less expressive

Sources: [planet/models/ssm.py:26-118]()

## DRNN (Doubly Recurrent Neural Network)

The `DRNN` class implements the most complex architecture with separate encoder and decoder GRU cells, allowing for sophisticated information flow patterns.

### Architecture Components

```mermaid
graph TB
    subgraph "DRNN Architecture"
        A["obs + prev_action"] --> B["Encoder GRU"]
        B --> C["encoder_state"]
        C --> D["Sample Generation"]
        D --> E["sample"]
        E --> F["Decoder GRU"]
        F --> G["decoder_state"]
    end
    
    subgraph "Connection Options"
        H["sample_to_sample"] --> I["Recurrent Sample"]
        J["sample_to_encoder"] --> K["Sample to Encoder"]
        L["decoder_to_encoder"] --> M["Decoder to Encoder"]
        N["encoder_to_decoder"] --> O["Encoder to Decoder"]
        P["decoder_to_sample"] --> Q["Decoder to Sample"]
        R["action_to_decoder"] --> S["Action to Decoder"]
    end
    
    subgraph "State Components"
        T["encoder_state: belief_size"]
        U["decoder_state: belief_size"]
        V["mean: state_size"]
        W["stddev: state_size"]
        X["sample: state_size"]
    end
```

### Configurable Connections

The DRNN supports multiple connection patterns controlled by boolean parameters:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `encoder_to_decoder` | Connect encoder to decoder | `False` |
| `sample_to_sample` | Recurrent sample connections | `True` |
| `sample_to_encoder` | Feed sample to encoder | `True` |
| `decoder_to_encoder` | Feed decoder to encoder | `False` |
| `decoder_to_sample` | Feed decoder to sample | `True` |
| `action_to_decoder` | Feed action to decoder | `False` |

### Key Methods

- **`_posterior`**: Handles both prior and posterior inference (same template used for both)
- **`features_from_state`**: Returns decoder state for downstream networks
- Uses two separate GRU cells for encoding and decoding pathways

Sources: [planet/models/drnn.py:26-145]()

## Common Interface and Patterns

All models inherit from `base.Base` and implement a consistent interface:

### Required Methods

```mermaid
graph LR
    subgraph "Base Interface"
        A["transition_tpl"] --> B["Prior State Prediction"]
        C["posterior_tpl"] --> D["Posterior State Update"]
    end
    
    subgraph "Utility Methods"
        E["dist_from_state"] --> F["Distribution Creation"]
        G["features_from_state"] --> H["Decoder Input"]
        I["divergence_from_states"] --> J["KL Divergence"]
    end
    
    subgraph "State Properties"
        K["state_size"] --> L["State Dictionary Structure"]
    end
```

### State Dictionary Structure

All models return state dictionaries containing:

- **`mean`**: Mean parameters for the latent distribution
- **`stddev`**: Standard deviation parameters for the latent distribution  
- **`sample`**: Sampled latent state values
- Additional model-specific components (e.g., `belief`, `encoder_state`, `decoder_state`)

### Common Parameters

| Parameter | Purpose | Typical Values |
|-----------|---------|----------------|
| `state_size` | Dimensionality of stochastic state | 30 |
| `mean_only` | Disable stochastic sampling | `False` |
| `min_stddev` | Minimum standard deviation | 1e-1 |
| `activation` | Activation function | `tf.nn.elu` |

Sources: [planet/models/base.py](), [planet/scripts/configs.py:121-151]()

---

