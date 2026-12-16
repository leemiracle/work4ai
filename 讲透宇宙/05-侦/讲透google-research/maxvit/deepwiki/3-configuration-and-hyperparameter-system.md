<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/maxvit · page 3 Configuration and Hyperparameter System · fetched 2026-11-24 -->

# Configuration and Hyperparameter System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [maxvit/models/hparam_configs.py](maxvit/models/hparam_configs.py)
- [maxvit/models/hparams.py](maxvit/models/hparams.py)
- [maxvit/models/hparams_registry.py](maxvit/models/hparams_registry.py)

</details>



The MaxViT repository employs a centralized, hierarchical configuration system to manage model architectures, training regimes, and evaluation settings. This system ensures that experimental parameters are reproducible, easily overridable via command-line or YAML, and strictly typed through a specialized configuration class.

The system is built on three pillars:
1.  **A recursive `Config` utility class** that provides attribute-based access to nested dictionaries.
2.  **A global registry** for mapping model names to their respective configuration objects.
3.  **A library of predefined hyperparameters** covering model variants (Tiny to XL) and specific datasets like ImageNet-1K.

## System Overview

The configuration flow begins with the definition of a base configuration, which is then specialized for different model scales and training tasks. These configurations are registered in a global map, allowing the model factory and evaluation drivers to retrieve the correct settings using a simple string identifier.

### Configuration Entity Map
The following diagram illustrates how natural language concepts for model configuration map to specific code entities within the repository.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Model Variant (e.g., 'maxvit_tiny')"]
        B["Training Recipe"]
        C["Parameter Override"]
    end

    subgraph "Code Entity Space"
        D["hparams.lookup()"]
        E["registry_map"]
        F["Config Class"]
        G["hp/vision_i1k.py"]
        H["hp/vision.py"]
    end

    A --> D
    D --> E
    E --> G
    G --> H
    B --> G
    C --> F
```
**Sources:** [maxvit/models/hparams.py:23-28](), [maxvit/models/hparams_registry.py:16-21](), [maxvit/models/hparam_configs.py:38-45]()

## Config Class and Registry Infrastructure

The foundation of the hyperparameter system is the `Config` class and the registration mechanism. The `Config` class extends the standard Python `dict` to support dot-notation access (e.g., `config.train.learning_rate`) and provides robust methods for merging updates from YAML files or formatted strings.

The registry pattern decouples the model implementation from the specific hyperparameter sets, allowing the `maxvit` library to support a wide array of experimental configurations without modifying the core architecture code.

*   **Config Class:** Implements recursive updates, deep copying, and serialization to/from YAML or "key=value" strings. [maxvit/models/hparam_configs.py:38-222]()
*   **Registry:** Uses a decorator pattern to populate a global `registry_map` with configuration functions. [maxvit/models/hparams_registry.py:16-21]()
*   **Lookup Utility:** Provides a centralized `lookup()` function to retrieve configurations by name (e.g., `maxvit:maxvit_tiny_224`). [maxvit/models/hparams.py:23-28]()

For details, see [Config Class and Registry Infrastructure](#3.1).

**Sources:** [maxvit/models/hparam_configs.py:38-45](), [maxvit/models/hparams_registry.py:16-21](), [maxvit/models/hparams.py:23-28]()

## Model Hyperparameter Definitions

The `hp/` sub-package contains the concrete definitions for every MaxViT variant. These are organized hierarchically:
1.  **Base Vision Config:** Defines universal defaults for the architecture (e.g., number of stages, activation functions) and training (e.g., optimizer settings, augmentation types).
2.  **Model Scales:** Specific dictionaries for `maxvit_t`, `maxvit_s`, `maxvit_b`, `maxvit_l`, and `maxvit_xl` that define the depth (number of blocks) and width (channel dimensions) for each stage.
3.  **Task Recipes:** Specialized configurations in `vision_i1k.py` that combine a model scale with specific resolutions (224, 384, 512) and training regimes (pre-training vs. fine-tuning).

### Hyperparameter Inheritance Flow

```mermaid
graph TD
    subgraph "Base Definitions"
        BASE["vision.py: BASE_CONFIG"]
    end

    subgraph "Model Scales"
        TINY["vision.py: maxvit_t"]
        SMALL["vision.py: maxvit_s"]
    end

    subgraph "Task Specifics"
        I1K_224["vision_i1k.py: maxvit_tiny_224"]
        I1K_384["vision_i1k.py: maxvit_tiny_384"]
    end

    BASE --> TINY
    BASE --> SMALL
    TINY --> I1K_224
    TINY --> I1K_384
```
**Sources:** [maxvit/models/hp/vision.py:1-20](), [maxvit/models/hp/vision_i1k.py:1-20]()

For details, see [Model Hyperparameter Definitions](#3.2).

**Sources:** [maxvit/models/hp/vision.py:1-20](), [maxvit/models/hp/vision_i1k.py:1-20]()

---

