<!-- source: DeepWiki mcp.deepwiki.com · repo harskish/ganspace · page 4 Core Architecture · fetched 2026-11-28 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomposition.py](decomposition.py)
- [environment.yml](environment.yml)
- [models/wrappers.py](models/wrappers.py)
- [notebooks/figure_edit_zoo.ipynb](notebooks/figure_edit_zoo.ipynb)

</details>



This document provides a technical overview of GANSpace's internal architecture, covering the main system components and their interactions. The architecture is designed around a plugin-based model abstraction system that enables PCA analysis across different GAN architectures.

For information about using GANSpace tools, see [User Guide](#3). For details about specific subsystems, see [Model Integration System](#4.1), [PCA Analysis Engine](#4.2), and [Caching and Performance](#4.3).

## System Overview

GANSpace follows a layered architecture that separates model-specific implementations from analysis algorithms. The core design enables consistent PCA-based latent space analysis across different GAN architectures through a unified interface.

### High-Level Architecture

```mermaid
graph TD
    subgraph "User Interface Layer"
        CLI["interactive.py<br/>visualize.py"]
        NB["Jupyter Notebooks"]
    end
    
    subgraph "Configuration Layer"
        CONFIG["config.py<br/>Config class"]
    end
    
    subgraph "Analysis Engine"
        DECOMP["decomposition.py<br/>compute()"]
        EST["estimators.py<br/>PCA/ICA implementations"]
        CACHE["Cache Management<br/>get_or_compute()"]
    end
    
    subgraph "Model Abstraction Layer"
        FACTORY["get_model()<br/>get_instrumented_model()"]
        BASE["BaseModel<br/>Abstract Interface"]
        WRAPPERS["Model Implementations"]
    end
    
    subgraph "External Dependencies"
        NETDISSECT["netdissect<br/>InstrumentedModel"]
        MODELS["GAN Checkpoints<br/>PyTorch Models"]
    end
    
    CLI --> CONFIG
    NB --> CONFIG
    CONFIG --> DECOMP
    DECOMP --> EST
    DECOMP --> CACHE
    DECOMP --> FACTORY
    FACTORY --> BASE
    BASE --> WRAPPERS
    FACTORY --> NETDISSECT
    WRAPPERS --> MODELS
```

Sources: [models/wrappers.py:27-95](), [decomposition.py:150-402](), [config.py]()

## Model Abstraction System

The model abstraction system provides a unified interface for different GAN architectures through the `BaseModel` class and its concrete implementations. This design allows the analysis engine to work with any supported GAN model without architecture-specific code.

### BaseModel Interface

The `BaseModel` abstract class defines the core interface that all GAN models must implement:

```mermaid
classDiagram
    class BaseModel {
        <<abstract>>
        +model_name: str
        +outclass: str
        +sample_latent(n_samples, seed, truncation)*
        +partial_forward(x, layer_name)*
        +get_latent_shape()
        +latent_space_name()
        +forward(x)
        +sample_np(z, n_samples, seed)
    }
    
    class StyleGAN2 {
        +truncation: float
        +w_primary: bool
        +use_w()
        +use_z()
        +set_noise_seed(seed)
    }
    
    class BigGAN {
        +truncation: float
        +v_class: Tensor
        +set_output_class(class_id)
        +get_conditional_state(z)
    }
    
    class ProGAN {
        +outclass: str
        +load_model()
    }
    
    BaseModel <|-- StyleGAN2
    BaseModel <|-- StyleGAN
    BaseModel <|-- BigGAN
    BaseModel <|-- ProGAN
    BaseModel <|-- GANZooModel
```

Key interface methods:
- `sample_latent()`: Generate latent vectors from the model's prior distribution
- `partial_forward()`: Execute model up to a specified layer (for efficiency)
- `get_latent_shape()`: Return the shape of latent vectors
- `latent_space_name()`: Identify the primary latent space (Z or W)

Sources: [models/wrappers.py:27-95]()

### Model Factory System

The factory functions provide centralized model instantiation with caching and reuse capabilities:

```mermaid
graph TD
    REQ["Model Request<br/>(name, class, device)"] --> FACTORY["get_model()"]
    FACTORY --> CACHE_CHECK{"Cached Model<br/>Available?"}
    CACHE_CHECK -->|Yes| REUSE["Reuse Existing<br/>set_output_class()"]
    CACHE_CHECK -->|No| CREATE["Create New Model"]
    
    CREATE --> STYLEGAN2["StyleGAN2(device, class)"]
    CREATE --> BIGGAN["BigGAN(device, resolution, class)"]
    CREATE --> PROGAN["ProGAN(device, class)"]
    
    REUSE --> INST_WRAP["get_instrumented_model()"]
    STYLEGAN2 --> INST_WRAP
    BIGGAN --> INST_WRAP
    PROGAN --> INST_WRAP
    
    INST_WRAP --> NETDISSECT["netdissect.InstrumentedModel"]
    NETDISSECT --> RESULT["Instrumented Model<br/>Ready for Analysis"]
```

The factory system supports:
- Model reuse across different output classes (e.g., BigGAN class switching)
- Automatic checkpoint downloading and caching
- Integration with netdissect's `InstrumentedModel` for layer access

Sources: [models/wrappers.py:651-735]()

## Analysis Engine

The analysis engine performs PCA decomposition on GAN latent spaces and intermediate activations. It consists of the main computation pipeline and caching mechanisms.

### Computation Pipeline

```mermaid
flowchart TD
    START["compute(config, model)"] --> SETUP["Setup Device & Model<br/>torch.cuda.is_available()"]
    SETUP --> SAMPLE_SHAPE["Determine Feature Shape<br/>partial_forward(sample_latent(1))"]
    SAMPLE_SHAPE --> ESTIMATOR["Initialize Estimator<br/>get_estimator(config.estimator)"]
    
    ESTIMATOR --> BATCH_SIZE["Calculate Batch Size<br/>get_max_batch_size()"]
    BATCH_SIZE --> SAMPLE_LOOP["Sample Collection Loop<br/>N samples in batches of B"]
    
    SAMPLE_LOOP --> LATENT_GEN["model.sample_latent(B)"]
    LATENT_GEN --> FORWARD["model.partial_forward(z, layer)"]
    FORWARD --> EXTRACT["Extract Features<br/>inst.retained_features()"]
    EXTRACT --> ACCUMULATE["Accumulate in X matrix"]
    
    ACCUMULATE --> FIT_CHECK{"Estimator<br/>batch_support?"}
    FIT_CHECK -->|Yes| PARTIAL_FIT["transformer.fit_partial(X)"]
    FIT_CHECK -->|No| STORE["Store for batch fit"]
    
    PARTIAL_FIT --> CONTINUE{"More samples?"}
    STORE --> CONTINUE
    CONTINUE -->|Yes| SAMPLE_LOOP
    CONTINUE -->|No| FINAL_FIT
    
    STORE --> FINAL_FIT["transformer.fit(X)"]
    PARTIAL_FIT --> FINAL_FIT
    FINAL_FIT --> COMPONENTS["Extract Components<br/>get_components()"]
    
    COMPONENTS --> REGRESSION["Regression to Latent Space<br/>linreg_lstsq()"]
    REGRESSION --> SAVE["Save Results<br/>np.savez_compressed()"]
```

Key stages:
1. **Sample Collection**: Generate latent vectors and compute intermediate activations
2. **PCA Fitting**: Apply PCA/ICA to activation matrix using incremental or batch methods
3. **Latent Regression**: Map activation space components back to latent space directions
4. **Caching**: Store results for future use

Sources: [decomposition.py:150-402](), [decomposition.py:76-149]()

### Component Structure

The analysis produces several types of components stored in NPZ format:

| Component | Description | Shape |
|-----------|-------------|--------|
| `act_comp` | Principal components in activation space | `(n_components, *feature_shape)` |
| `act_mean` | Mean activation vector | `(*feature_shape,)` |
| `act_stdev` | Standard deviations along components | `(n_components,)` |
| `lat_comp` | Corresponding directions in latent space | `(n_components, *latent_shape)` |
| `lat_mean` | Mean latent vector | `(*latent_shape,)` |
| `lat_stdev` | Latent space standard deviations | `(n_components,)` |
| `var_ratio` | Variance explained by each component | `(n_components,)` |

Sources: [decomposition.py:332-341]()

## Configuration and Integration

### Configuration System

The `Config` class centralizes all analysis parameters and provides validation:

```mermaid
graph LR
    subgraph "Config Parameters"
        MODEL["model: str<br/>'StyleGAN2', 'BigGAN-512'"]
        CLASS["output_class: str<br/>'ffhq', 'husky'"]
        LAYER["layer: str<br/>'style', 'generator.gen_z'"]
        EST["estimator: str<br/>'pca', 'ipca', 'ica'"]
        COMP["components: int<br/>default 80-128"]
        N["n: int<br/>sample count"]
        W["use_w: bool<br/>use W space for StyleGAN"]
    end
    
    CONFIG_OBJ["Config Object"] --> MODEL
    CONFIG_OBJ --> CLASS
    CONFIG_OBJ --> LAYER
    CONFIG_OBJ --> EST
    CONFIG_OBJ --> COMP
    CONFIG_OBJ --> N
    CONFIG_OBJ --> W
```

Sources: [config.py]()

### Cache Management

The caching system uses filename-based keys to store and retrieve precomputed components:

```python
# Cache filename format
"{model}-{class}_{layer}_{estimator}_n{samples}{_w}{_seed}.npz"
# Example: "stylegan2-ffhq_style_ipca80_n1000000_w.npz"
```

Cache operations are handled by `get_or_compute()`:

```mermaid
graph TD
    REQUEST["Analysis Request"] --> CACHE_KEY["Generate Cache Key<br/>config → filename"]
    CACHE_KEY --> EXISTS{"Cache File<br/>Exists?"}
    EXISTS -->|Yes| LOAD["Load from cache/<br/>components/*.npz"]
    EXISTS -->|No| COMPUTE["compute(config, model)"]
    COMPUTE --> SAVE["Save to Cache"]
    SAVE --> LOAD
    LOAD --> RETURN["Return Path to Results"]
```

Sources: [decomposition.py:362-402]()

## Integration Points

### NetDissect Integration

GANSpace integrates with the NetDissect library for model instrumentation and layer access:

- `InstrumentedModel` wraps GAN models to provide layer retention
- `retain_layer()` captures intermediate activations
- `partial_forward()` enables efficient computation stopping at target layers

### Estimator Integration

The analysis engine supports multiple decomposition algorithms through a plugin interface:

- PCA: Standard principal component analysis
- IPCA: Incremental PCA for large datasets  
- ICA: Independent component analysis
- Custom estimators can be added through the estimator registry

Sources: [estimators.py](), [models/wrappers.py:692-735]()

---

