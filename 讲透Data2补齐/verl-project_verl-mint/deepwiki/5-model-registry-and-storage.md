<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-mint · page 5 Model Registry and Storage · fetched 2026-11-22 -->

# Model Registry and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl_mint/model_registry.py](src/verl_mint/model_registry.py)
- [src/verl_mint/storage.py](src/verl_mint/storage.py)

</details>



The Model Registry and Storage modules provide the infrastructure for configuring model architectures and managing the persistence of artifacts (checkpoints, logs, and datasets) across the `verl-mint` ecosystem. These modules ensure that backends have access to consistent hardware parallelism settings and a unified interface for file I/O, whether running on a single node or a distributed cluster.

### Infrastructure Overview

The relationship between the registry and storage modules is centered around the lifecycle of a model. The **Model Registry** defines how a model should be loaded and partitioned across GPUs, while the **Storage** layer defines where the resulting weights and states are saved.

#### Registry-to-Storage Mapping
| Component | Responsibility | Primary Entity |
|:---|:---|:---|
| **Model Registry** | Hardware & Parallelism Config | `ModelConfig` [src/verl_mint/model_registry.py:9-31]() |
| **Storage** | URI Resolution & Path Safety | `LocalStorageRepo` [src/verl_mint/storage.py:24-113]() |

---

## Model Registry

The Model Registry serves as a centralized database of `ModelConfig` objects. It defines critical parameters for both training and inference, such as Tensor Parallelism (`tp`), Pipeline Parallelism (`pp`), and Expert Parallelism (`ep`) for MoE models [src/verl_mint/model_registry.py:15-19]().

The registry supports several Qwen3 variants by default, ranging from 0.6B to 30B-A3B (MoE) models [src/verl_mint/model_registry.py:46-122](). It also provides utility functions like `normalize_model_name` to map local disk paths (e.g., HuggingFace cache directories) back to known registry keys [src/verl_mint/model_registry.py:125-134]().

### Runtime Overrides
A key feature of the registry is the ability to override hardcoded configurations at runtime using the `VERL_MINT_MODEL_CONFIG_OVERRIDES_JSON` environment variable [src/verl_mint/model_registry.py:139-155](). This allows users to adjust parallelism or memory utilization settings without modifying the source code.

For details, see [Model Registry](#5.1).

**Sources:**
- [src/verl_mint/model_registry.py:9-122]()
- [src/verl_mint/model_registry.py:125-160]()

---

## Storage and Artifact Management

The Storage module manages artifact persistence through the `LocalStorageRepo` class [src/verl_mint/storage.py:24](). It abstracts physical file paths behind a URI-based system, primarily using the `mint://` scheme [src/verl_mint/storage.py:90-92]().

### URI Schemes and Resolution
- `mint://`: Resolves relative to the configured storage root [src/verl_mint/storage.py:90]().
- `repo://`: A legacy alias for `mint://` [src/verl_mint/storage.py:93-96]().
- `file://`: Resolves absolute paths, provided they remain within the storage root boundary [src/verl_mint/storage.py:97-100]().

### Shared Storage Detection
In distributed environments (like Ray-based training), `verl-mint` must distinguish between node-local storage (e.g., `/tmp`) and shared network storage (e.g., NFS or Lustre). The system uses environment variables like `VERL_MINT_STORAGE_SHARED` and `VERL_MINT_SHARED_STORAGE_ROOTS` to enforce path safety and ensure that checkpoints are accessible by all participating workers [src/verl_mint/storage.py:44-76]().

For details, see [Storage and Artifact Management](#5.2).

**Sources:**
- [src/verl_mint/storage.py:7-10]()
- [src/verl_mint/storage.py:24-31]()
- [src/verl_mint/storage.py:78-101]()

---

## Infrastructure Entity Map

The following diagram illustrates how the natural language concepts of "Model Configs" and "Artifact Storage" map to specific code entities and environment variables.

### Entity Relationship Diagram
```mermaid
graph TD
    subgraph "Model Registry Space"
        MODEL_CONFIGS["MODEL_CONFIGS (dict)"]
        ModelConfig["class ModelConfig"]
        get_model_config["get_model_config()"]
        ENV_OVERRIDES["VERL_MINT_MODEL_CONFIG_OVERRIDES_JSON"]
    end

    subgraph "Storage Space"
        LocalStorageRepo["class LocalStorageRepo"]
        STORAGE_ROOT["VERL_MINT_STORAGE_ROOT"]
        SHARED_ROOTS["VERL_MINT_SHARED_STORAGE_ROOTS"]
        mint_uri["mint:// URI"]
    end

    subgraph "Backend Integration"
        Backend["Training/Inference Backend"]
    end

    ENV_OVERRIDES -.->|Overrides| get_model_config
    get_model_config -->|Returns| ModelConfig
    MODEL_CONFIGS -->|Stores| ModelConfig
    
    Backend -->|Queries| get_model_config
    Backend -->|Resolves Paths| LocalStorageRepo
    
    LocalStorageRepo -->|Uses| STORAGE_ROOT
    LocalStorageRepo -->|Validates| SHARED_ROOTS
    mint_uri -->|Input to| LocalStorageRepo
```
**Sources:**
- [src/verl_mint/model_registry.py:9-155]()
- [src/verl_mint/storage.py:7-106]()

### Path Resolution Logic
```mermaid
graph LR
    InputURI["Input URI"] --> SchemeMatch{"Scheme?"}
    SchemeMatch -->|"mint://"| SafeJoin["_safe_join(relative)"]
    SchemeMatch -->|"file://"| AbsoluteCheck["_ensure_inside_root(path)"]
    SchemeMatch -->|"raw path"| SafeJoin
    
    SafeJoin --> RootConcat["self.root / relative"]
    RootConcat --> FinalPath["Resolved Path"]
    AbsoluteCheck --> FinalPath
    
    subgraph "Safety Enforcement"
        FinalPath --> RelativeCheck["path.relative_to(self.root)"]
        RelativeCheck -->|Fails| ValueError["raise ValueError"]
    end
```
**Sources:**
- [src/verl_mint/storage.py:89-113]()

---

