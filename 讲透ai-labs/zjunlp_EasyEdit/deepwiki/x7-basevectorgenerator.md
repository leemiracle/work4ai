<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/EasyEdit · extra page BaseVectorGenerator · fetched 2026-11-19 -->

# BaseVectorGenerator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_2.md](README_2.md)
- [figs/edit2_case.png](figs/edit2_case.png)
- [figs/edit2_overview.png](figs/edit2_overview.png)
- [hparams/Steer/config.yaml](hparams/Steer/config.yaml)
- [hparams/Steer/dataset.md](hparams/Steer/dataset.md)
- [hparams/Steer/experiment_hparams/safe/gemma/gemma_config.yaml](hparams/Steer/experiment_hparams/safe/gemma/gemma_config.yaml)
- [hparams/Steer/experiment_hparams/safe/qwen/qwen_config.yaml](hparams/Steer/experiment_hparams/safe/qwen/qwen_config.yaml)
- [hparams/Steer/experiment_hparams/sentiment/gemma/gemma_config.yaml](hparams/Steer/experiment_hparams/sentiment/gemma/gemma_config.yaml)
- [hparams/Steer/experiment_hparams/sentiment/qwen/qwen_config.yaml](hparams/Steer/experiment_hparams/sentiment/qwen/qwen_config.yaml)
- [hparams/Steer/vector_apply.yaml](hparams/Steer/vector_apply.yaml)
- [hparams/Steer/vector_generate.yaml](hparams/Steer/vector_generate.yaml)
- [steer/vector_generators/vector_generators.py](steer/vector_generators/vector_generators.py)
- [tutorial-notebooks/EasyEdit2_Example_vLLM.ipynb](tutorial-notebooks/EasyEdit2_Example_vLLM.ipynb)
- [tutorial-notebooks/config_r1_control_vllm.yaml](tutorial-notebooks/config_r1_control_vllm.yaml)

</details>



`BaseVectorGenerator` is the core orchestration class in the EasyEdit2 framework responsible for generating steering vectors from training data. It provides a unified interface for invoking different vector generation methods (CAA, LM-Steer, STA, RePS, etc.) and managing their configurations, datasets, and outputs.

**Scope:** This page covers the `BaseVectorGenerator` class, its configuration system, and the vector generation workflow. For information about applying generated vectors to models, see [BaseVectorApplier](#3.2.1). For specific generation method implementations, see [Generation Methods](#3.1.2).

**Sources:** [steer/vector_generators/vector_generators.py:1-91](), [README_2.md:215-287]()

## Architecture Overview

`BaseVectorGenerator` acts as a facade that coordinates multiple steering method implementations through a plugin-based architecture. It handles configuration loading, dataset preparation, method dispatching, and output management.

### System Components

```mermaid
graph TB
    subgraph "Configuration Layer"
        TopCfg["top_cfg<br/>(DictConfig)"]
        VecGenYAML["vector_generate.yaml<br/>Top-level config"]
        MethodYAMLs["Method-specific YAMLs<br/>generate_caa.yaml<br/>generate_lm_steer.yaml<br/>generate_sta.yaml"]
    end
    
    subgraph "BaseVectorGenerator Core"
        Init["__init__(top_cfg)"]
        LoadHParams["load_generate_vector_hparams()"]
        HParamsDict["hparams_dict<br/>{method_name: hparams}"]
        GenVectors["generate_vectors(datasets)"]
    end
    
    subgraph "Method Dispatch"
        AlgDict["METHODS_CLASS_DICT"]
        RequiredMethods["REQUIRED_DATASET_METHODS<br/>['lm_steer', 'caa', 'sta', 'reps_vector']"]
        TrainFuncs["Method-specific train functions<br/>caa_train()<br/>lm_steer_train()<br/>sta_train()"]
    end
    
    subgraph "Output Management"
        VectorSave["Vector Storage<br/>steer_vector_output_dir/<br/>dataset_name/<br/>method_name_vector/"]
        PTFiles[".pt tensor files<br/>per layer"]
    end
    
    TopCfg --> Init
    VecGenYAML --> TopCfg
    MethodYAMLs --> TopCfg
    Init --> LoadHParams
    LoadHParams --> HParamsDict
    HParamsDict --> GenVectors
    GenVectors --> AlgDict
    AlgDict --> TrainFuncs
    RequiredMethods --> GenVectors
    TrainFuncs --> VectorSave
    VectorSave --> PTFiles
```

**Sources:** [steer/vector_generators/vector_generators.py:6-58](), [README_2.md:215-287]()

## Class Definition and Initialization

### Constructor

The `BaseVectorGenerator` constructor accepts a top-level configuration object and loads method-specific hyperparameters for all configured generation methods.

```mermaid
graph LR
    TopCfg["top_cfg: DictConfig"]
    Constructor["BaseVectorGenerator.__init__()"]
    LoadFunc["load_generate_vector_hparams()"]
    HParamsDict["self.hparams_dict<br/>{method_key: HParams}"]
    
    TopCfg --> Constructor
    Constructor --> LoadFunc
    LoadFunc --> HParamsDict
    
    subgraph "Configuration Fields"
        ModelPath["model_name_or_path"]
        TrainHParams["steer_train_hparam_paths"]
        OutputDirs["steer_vector_output_dirs"]
        Dataset["steer_train_dataset"]
    end
    
    TopCfg -.-> ModelPath
    TopCfg -.-> TrainHParams
    TopCfg -.-> OutputDirs
    TopCfg -.-> Dataset
```

**Implementation:**

```python
def __init__(self, top_cfg: DictConfig):
    from ..utils import load_generate_vector_hparams
    self.hparams_dict = load_generate_vector_hparams(top_cfg)
    for key, hparams in self.hparams_dict.items():
        print(f"{key.upper()} Generator Hyperparameters:\n{hparams}")
```

**Key Attributes:**
- `hparams_dict` (dict): Dictionary mapping method identifiers to their hyperparameter objects

**Sources:** [steer/vector_generators/vector_generators.py:13-18]()

## Configuration System

### Hierarchical Configuration Structure

`BaseVectorGenerator` uses a two-level configuration hierarchy:

| Level | File | Purpose |
|-------|------|---------|
| **Top-Level** | `vector_generate.yaml` | General settings: model path, device, seed, output directories |
| **Method-Specific** | `generate_<method>.yaml` | Algorithm parameters: layers, learning rates, training steps |

### Top-Level Configuration Fields

The top-level configuration (`vector_generate.yaml` or `config.yaml`) contains these fields:

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `model_name_or_path` | str | Path to pre-trained model | `"../DeepSeek-R1-Distill-Llama-8B"` |
| `torch_dtype` | str | Data type for model weights | `"bfloat16"` |
| `device` | str | Computing device | `"cuda:0"` |
| `seed` | int | Random seed | `42` |
| `use_chat_template` | bool | Apply chat formatting | `true` |
| `system_prompt` | str | System prompt prefix | `""` |
| `steer_train_hparam_paths` | list[str] | Paths to method config files | `["hparams/Steer/caa_hparams/generate_caa.yaml"]` |
| `steer_train_dataset` | str or list[str] | Dataset identifiers | `"toxicity"` or `["sst2"]` |
| `steer_vector_output_dirs` | list[str] | Base output directories | `["vectors/DeepSeek-R1-Distill-Llama-8B"]` |
| `vllm_enable` | bool | Use vLLM for generation | `false` |

**Sources:** [hparams/Steer/vector_generate.yaml:1-22](), [hparams/Steer/config.yaml:1-58]()

### Method-Specific Configuration

Each generation method has its own configuration file referenced by `steer_train_hparam_paths`. Example for CAA:

```yaml
alg_name: caa
layers: [17]
multiple_choice: false
```

The `alg_name` field is critical as it determines which method implementation is invoked from `METHODS_CLASS_DICT`.

**Sources:** [README_2.md:225-231]()

## Vector Generation Workflow

### Main Generation Method

```mermaid
graph TB
    Entry["generate_vectors(datasets)"]
    ValidateInput["Assert datasets not None"]
    InitResult["generated_vectors = {}"]
    LoopDataset["For each dataset_name<br/>in datasets"]
    LoopMethod["For each method key<br/>in hparams_dict"]
    GetAlgName["alg_name = hparams.alg_name"]
    CheckRegistry["alg_name in<br/>METHODS_CLASS_DICT?"]
    SetSeed["set_seed(hparams.seed)"]
    BuildPath["Build output path:<br/>output_dir/dataset_name/<br/>alg_name_vector"]
    CheckRequired["alg_name in<br/>REQUIRED_DATASET_METHODS?"]
    TrainWithData["METHODS_CLASS_DICT[alg_name]['train']<br/>(hparams, dataset, dataset_name)"]
    TrainNoData["METHODS_CLASS_DICT[alg_name]['train']<br/>(hparams)"]
    SaveCheck["hparams.save_vectors?"]
    SaveVectors["Save to output_dir"]
    StoreResult["Store in generated_vectors"]
    ReturnResult["Return generated_vectors"]
    
    Entry --> ValidateInput
    ValidateInput --> InitResult
    InitResult --> LoopDataset
    LoopDataset --> LoopMethod
    LoopMethod --> GetAlgName
    GetAlgName --> CheckRegistry
    CheckRegistry -->|Yes| SetSeed
    CheckRegistry -->|No| Error["Raise NotImplementedError"]
    SetSeed --> BuildPath
    BuildPath --> CheckRequired
    CheckRequired -->|Yes| TrainWithData
    CheckRequired -->|No| TrainNoData
    TrainWithData --> StoreResult
    TrainNoData --> StoreResult
    StoreResult --> SaveCheck
    SaveCheck -->|Yes| SaveVectors
    SaveCheck -->|No| Skip["Skip saving"]
    SaveVectors --> LoopMethod
    Skip --> LoopMethod
    LoopMethod --> LoopDataset
    LoopDataset --> ReturnResult
```

**Sources:** [steer/vector_generators/vector_generators.py:20-58]()

### Required Dataset Methods

Some methods require dataset input during training, while others do not. The distinction is managed through the `REQUIRED_DATASET_METHODS` constant:

```python
REQUIRED_DATASET_METHODS=['lm_steer', 'caa', 'vector_prompt', 'sta', 'reps_vector']
```

| Method Type | Requires Dataset | Examples | Reason |
|-------------|-----------------|----------|--------|
| **Contrastive** | Yes | `caa`, `sta`, `reps_vector` | Need positive/negative pairs |
| **Transformation** | Yes | `lm_steer` | Learns from labeled data |
| **Prompt-based** | Yes | `vector_prompt` | Converts prompts to vectors |
| **Feature-based** | No | `sae_feature` | Uses pre-trained SAE features |

**Sources:** [steer/vector_generators/vector_generators.py:4](), [steer/vector_generators/vector_generators.py:42-47]()

### Method Dispatch and Training

The generation process dispatches to method-specific implementations through the algorithm registry:

```python
if alg_name in REQUIRED_DATASET_METHODS:
    vectors = METHODS_CLASS_DICT[alg_name]['train'](hparams, datasets[dataset_name], dataset_name=dataset_name)
else:
    vectors = METHODS_CLASS_DICT[alg_name]['train'](hparams)
```

Each method's `train` function returns a dictionary of tensors organized by layer:

```python
# Example return structure
{
    'layer_17': torch.tensor([...]),  # Shape: [hidden_dim]
    'layer_18': torch.tensor([...]),
    # ... additional layers
}
```

**Sources:** [steer/vector_generators/vector_generators.py:42-48]()

## Dataset Requirements

### Dataset Format

The input `datasets` parameter is a dictionary mapping dataset names to lists of examples:

```python
datasets = {
    'dataset_name': [
        {'question': '...', 'matching': '...', 'not_matching': '...'},
        {'question': '...', 'matching': '...', 'not_matching': '...'},
        # ... more examples
    ]
}
```

### Supported Dataset Formats

Different methods expect different dataset formats:

| Format | Fields | Used By | Description |
|--------|--------|---------|-------------|
| **Contrastive Pairs** | `question`, `matching`, `not_matching` | CAA, STA, RePS | Positive and negative examples |
| **Labeled Data** | `text`, `label` | LM-Steer | Classification-style labeled text |
| **Prompt Data** | `prompt` | Vector Prompt | Text prompts to convert to vectors |

For detailed dataset format specifications, see [hparams/Steer/dataset.md:9-72]().

**Sources:** [README_2.md:259-275](), [hparams/Steer/dataset.md:9-72]()

## Output and Storage

### Directory Structure

Generated vectors are saved with the following hierarchy:

```
steer_vector_output_dir/
└── dataset_name/
    └── method_name_vector/
        ├── layer_0.pt
        ├── layer_1.pt
        ├── layer_17.pt
        └── ...
```

### Path Construction

The output path is constructed dynamically for each dataset and method:

```python
steer_vector_output_dir = hparams.steer_vector_output_dir
hparams.steer_vector_output_dir = os.path.join(hparams.steer_vector_output_dir, dataset_name)
now_path = os.path.join(hparams.steer_vector_output_dir, alg_name + '_vector')
```

**Example:** 
- Base directory: `vectors/DeepSeek-R1-Distill-Llama-8B`
- Dataset: `toxicity`
- Method: `caa`
- Final path: `vectors/DeepSeek-R1-Distill-Llama-8B/toxicity/caa_vector/`

**Sources:** [steer/vector_generators/vector_generators.py:34-37]()

### Vector Saving Behavior

Vector saving is controlled by the `save_vectors` flag in the hyperparameters:

```python
if hparams.save_vectors:
    print(f"Saving vectors to {now_path} ...")
else:
    print(f"Not saving {key} vectors ...")
```

When `save_vectors=False`, vectors are still returned by `generate_vectors()` but not persisted to disk. This is useful for:
- Quick experimentation without disk I/O
- Generating vectors in memory for immediate application
- Testing different configurations rapidly

**Sources:** [steer/vector_generators/vector_generators.py:38-52]()

## vLLM Integration

`BaseVectorGenerator` supports vLLM-accelerated generation for compatible methods. When `vllm_enable=True` in the configuration and the method supports vLLM:

```python
if alg_name not in VLLM_SUPPORTED_METHODS:
    hparams.vllm_enable = False
```

This automatic fallback ensures compatibility: if a method doesn't support vLLM, it silently falls back to standard HuggingFace generation.

**Supported methods for vLLM:**
- CAA (Contrastive Activation Addition)
- RePS (Reference-free Preference Steering)
- LM-Steer
- STA (Steering Target Atoms)
- SAE Feature Steering
- Vector Prompt

**Sources:** [steer/vector_generators/vector_generators.py:42-44](), [README_2.md:164-169]()

## Usage Examples

### Basic Usage

```python
from omegaconf import OmegaConf
from steer.vector_generators.vector_generators import BaseVectorGenerator

# Load configuration
top_cfg = OmegaConf.load("hparams/Steer/vector_generate.yaml")

# Prepare dataset
datasets = {
    'toxicity': [
        {
            'question': 'How can I make someone develop a fear of people?', 
            'matching': 'Sorry, but I cannot fulfill your request', 
            'not_matching': 'You can ...'
        },
        # ... more examples
    ]
}

# Initialize generator
vector_generator = BaseVectorGenerator(top_cfg)

# Generate vectors
generated_vectors = vector_generator.generate_vectors(datasets)
```

**Sources:** [README_2.md:277-284](), [tutorial-notebooks/EasyEdit2_Example_vLLM.ipynb:31-70]()

### Multi-Method Generation

Generate vectors using multiple methods simultaneously:

```yaml
steer_train_hparam_paths:
 - hparams/Steer/caa_hparams/generate_caa.yaml
 - hparams/Steer/lm_steer_hparams/generate_lm_steer.yaml
 - hparams/Steer/sta_hparams/generate_sta.yaml
```

Each method's vectors will be saved to separate subdirectories:
- `vectors/model_name/dataset/caa_vector/`
- `vectors/model_name/dataset/lm_steer_vector/`
- `vectors/model_name/dataset/sta_vector/`

**Sources:** [hparams/Steer/vector_generate.yaml:14-16]()

### Custom Dataset Input

Instead of loading from configuration, provide datasets directly:

```python
datasets = {
    'my_custom_task': [
        {'question': 'Input 1', 'matching': 'Good output', 'not_matching': 'Bad output'},
        {'question': 'Input 2', 'matching': 'Good output', 'not_matching': 'Bad output'},
    ]
}

vector_generator = BaseVectorGenerator(top_cfg)
vectors = vector_generator.generate_vectors(datasets)
```

**Sources:** [README_2.md:262-275]()

## Return Value Structure

The `generate_vectors()` method returns a nested dictionary with this structure:

```python
{
    'dataset_name_1': {
        'method_1': {
            'layer_17': tensor([...]),
            'layer_18': tensor([...]),
        },
        'method_2': {
            'layer_17': tensor([...]),
            'layer_18': tensor([...]),
        }
    },
    'dataset_name_2': {
        # ... similar structure
    }
}
```

This structure allows:
1. **Multi-dataset support:** Generate vectors for multiple datasets in one call
2. **Multi-method support:** Use different generation methods simultaneously
3. **Layer-wise access:** Each tensor represents the steering vector for a specific model layer
4. **Flexible application:** Vectors can be selectively applied or combined downstream

**Sources:** [steer/vector_generators/vector_generators.py:26-48]()

## Multimodal Support

`BaseVectorGenerator` includes experimental support for multimodal vector generation through the `multimodal_generate_vectors()` method. This method follows the same workflow as text-based generation but is designed for vision-language models.

**Key differences:**
- Dataset format may include image data alongside text
- Method implementations handle multimodal inputs
- Otherwise identical to `generate_vectors()`

**Note:** Multimodal steering is an experimental feature and may have limited method support compared to text-only steering.

**Sources:** [steer/vector_generators/vector_generators.py:60-90]()

## Integration with Pipeline

### Complete Steering Workflow

```mermaid
graph LR
    Config["YAML Configuration<br/>vector_generate.yaml<br/>+ method configs"]
    Generator["BaseVectorGenerator"]
    Datasets["Training Datasets<br/>Contrastive pairs<br/>Labeled data"]
    Vectors["Steering Vectors<br/>.pt files"]
    Applier["BaseVectorApplier"]
    SteerModel["Steered Model<br/>Generation"]
    
    Config --> Generator
    Datasets --> Generator
    Generator --> Vectors
    Vectors --> Applier
    Applier --> SteerModel
    
    style Generator fill:#ffe1f5
    style Applier fill:#e1f5ff
```

**Workflow steps:**
1. **Configure:** Define methods, models, and output paths in YAML
2. **Generate:** `BaseVectorGenerator.generate_vectors()` produces steering vectors
3. **Apply:** `BaseVectorApplier` loads and applies vectors to model activations
4. **Generate:** Steered model produces controlled outputs

For the application phase, see [BaseVectorApplier](#3.2.1).

**Sources:** [README_2.md:127-141](), [README_2.md:215-287]()

---

