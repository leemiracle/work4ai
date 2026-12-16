<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/EasyEdit · extra page BaseVectorApplier · fetched 2026-11-19 -->

# BaseVectorApplier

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



## Purpose and Scope

`BaseVectorApplier` is the core component responsible for applying pre-generated steering vectors to language models during inference. It loads steering vectors from disk, injects them into model activations, and orchestrates text generation using the steered model. This class serves as the second phase of the EasyEdit2 steering pipeline, following vector generation (see [BaseVectorGenerator](#3.1.1)).

For information about generating steering vectors, see [Vector Generation Pipeline](#3.1). For details on the underlying model wrapper architecture that enables activation interception, see [Model Wrapper System](#3.2.2).

**Sources:** [README_2.md:288-348]()

---

## Architecture Overview

The following diagram illustrates how `BaseVectorApplier` orchestrates the vector application and text generation process:

```mermaid
graph TB
    Config["top_cfg: DictConfig<br/>(vector_apply.yaml)"]
    Applier["BaseVectorApplier"]
    HparamLoader["load_apply_vector_hparams()"]
    HparamsDict["hparams_dict<br/>{method_name: HyperParams}"]
    
    VectorFiles["Saved Vectors<br/>.pt files on disk"]
    MethodAppliers["Method-Specific Appliers<br/>CAA, LMSteer, STA, etc."]
    ModelWrapper["BaseModelWrapper<br/>with BlockOutputWrapper"]
    
    GenDatasets["Generation Datasets<br/>{dataset_name: [samples]}"]
    GenEngine["Generation Backend<br/>HuggingFace or vLLM"]
    Output["Generated Text<br/>JSON output files"]
    
    Config --> Applier
    Applier --> HparamLoader
    HparamLoader --> HparamsDict
    
    VectorFiles --> Applier
    HparamsDict --> MethodAppliers
    MethodAppliers --> ModelWrapper
    
    GenDatasets --> Applier
    ModelWrapper --> GenEngine
    GenEngine --> Output
    
    Applier -.->|"apply_vectors()"| ModelWrapper
    Applier -.->|"generate(datasets)"| GenEngine
    Applier -.->|"model.reset_all()"| ModelWrapper
```

**Diagram: BaseVectorApplier Component Architecture**

The applier follows a three-stage workflow: (1) load configuration and vectors, (2) apply vectors to modify model activations, and (3) generate text using the steered model.

**Sources:** [README_2.md:288-348](), [tutorial-notebooks/EasyEdit2_Example_vLLM.ipynb:79-92]()

---

## Configuration System

`BaseVectorApplier` uses a hierarchical configuration system with top-level settings and method-specific parameters:

```mermaid
graph TB
    TopConfig["vector_apply.yaml<br/>(Top-Level Config)"]
    
    subgraph "General Parameters"
        Model["model_name_or_path<br/>torch_dtype<br/>device<br/>seed"]
        Chat["use_chat_template<br/>system_prompt"]
    end
    
    subgraph "Vector Application"
        ApplyPaths["apply_steer_hparam_paths[]<br/>List of method configs"]
        LoadDirs["steer_vector_load_dir[]<br/>List of vector directories"]
    end
    
    subgraph "Generation Settings"
        GenData["generation_data[]<br/>generation_data_size<br/>generation_output_dir"]
        GenParams["generation_params<br/>max_new_tokens<br/>temperature<br/>do_sample"]
        Flags["num_responses<br/>steer_from_end_position<br/>generate_orig_output"]
    end
    
    subgraph "Backend Selection"
        Backend["vllm_enable<br/>true/false"]
    end
    
    MethodConfig["apply_caa.yaml<br/>(Method-Specific)"]
    MethodParams["alg_name: caa<br/>layers: [17]<br/>multipliers: [1.0]"]
    
    TopConfig --> Model
    TopConfig --> Chat
    TopConfig --> ApplyPaths
    TopConfig --> LoadDirs
    TopConfig --> GenData
    TopConfig --> GenParams
    TopConfig --> Flags
    TopConfig --> Backend
    
    ApplyPaths --> MethodConfig
    MethodConfig --> MethodParams
```

**Diagram: Configuration Hierarchy for BaseVectorApplier**

### Configuration File Structure

The top-level configuration file (`vector_apply.yaml`) specifies:

| Parameter | Type | Description |
|-----------|------|-------------|
| `model_name_or_path` | string | Path to the language model |
| `torch_dtype` | string | Model precision (e.g., `bfloat16`) |
| `device` | string | Device placement (e.g., `cuda:0`) |
| `apply_steer_hparam_paths` | list[string] | Paths to method-specific config files |
| `steer_vector_load_dir` | list[string] | Directories containing saved vectors (`.pt` files) |
| `generation_data` | list[string] | Dataset names for text generation |
| `generation_params` | dict | Parameters passed to `model.generate()` or vLLM |
| `vllm_enable` | boolean | Whether to use vLLM for generation |
| `steer_from_end_position` | boolean | Apply steering from the last token position |
| `generate_orig_output` | boolean | Generate unsteered baseline outputs |

**Important:** The lists `apply_steer_hparam_paths` and `steer_vector_load_dir` correspond line-by-line. The i-th path specifies the configuration for the i-th vector directory.

**Sources:** [hparams/Steer/vector_apply.yaml:1-45](), [README_2.md:294-327]()

---

## Initialization Process

The initialization workflow loads configuration and prepares method-specific appliers:

```mermaid
sequenceDiagram
    participant User
    participant BaseVectorApplier
    participant load_apply_vector_hparams
    participant METHODS_CLASS_DICT
    
    User->>BaseVectorApplier: __init__(top_cfg)
    BaseVectorApplier->>load_apply_vector_hparams: Load hyperparameters
    
    loop For each method config
        load_apply_vector_hparams->>load_apply_vector_hparams: Load method YAML
        load_apply_vector_hparams->>load_apply_vector_hparams: Merge with top-level config
        load_apply_vector_hparams->>load_apply_vector_hparams: Create HyperParams object
    end
    
    load_apply_vector_hparams-->>BaseVectorApplier: hparams_dict
    BaseVectorApplier->>BaseVectorApplier: Store hparams_dict
    BaseVectorApplier->>BaseVectorApplier: Print configuration summary
    
    BaseVectorApplier-->>User: Initialized applier
```

**Diagram: BaseVectorApplier Initialization Sequence**

The initialization follows these steps:

1. **Configuration Loading:** The `load_apply_vector_hparams()` function reads each method-specific config file from `apply_steer_hparam_paths`
2. **Configuration Merging:** Top-level parameters (model path, device, etc.) are merged with method-specific parameters (layers, multipliers, etc.)
3. **HyperParams Creation:** Each merged configuration is converted to a `HyperParams` object
4. **Dictionary Storage:** All hyperparameters are stored in `hparams_dict` with method names as keys

The resulting `hparams_dict` structure:
```python
{
    "caa": HyperParams(alg_name="caa", layers=[17], multipliers=[1.0], ...),
    "lm_steer": HyperParams(alg_name="lm_steer", layers=[15], ...),
    ...
}
```

**Sources:** [steer/vector_generators/vector_generators.py:13-18]() (similar pattern), [README_2.md:307-314]()

---

## Vector Application Workflow

The `apply_vectors()` method loads steering vectors and injects them into the model:

```mermaid
graph TB
    Start["apply_vectors() called"]
    
    LoadModel["Load base model<br/>via get_model()"]
    CreateWrapper["Wrap model in<br/>BaseModelWrapper"]
    
    subgraph "For each method"
        LoadVectors["Load .pt vector files<br/>from steer_vector_load_dir"]
        GetApplier["Get applier class from<br/>METHODS_CLASS_DICT[alg]['apply']"]
        ApplyMethod["Apply method-specific logic<br/>Creates BlockOutputWrapper"]
        InjectVectors["Inject vectors into<br/>model activation hooks"]
    end
    
    StoreModel["Store wrapped model<br/>as self.model"]
    Ready["Model ready for generation"]
    
    Start --> LoadModel
    LoadModel --> CreateWrapper
    CreateWrapper --> LoadVectors
    LoadVectors --> GetApplier
    GetApplier --> ApplyMethod
    ApplyMethod --> InjectVectors
    InjectVectors --> StoreModel
    StoreModel --> Ready
```

**Diagram: Vector Application Process Flow**

### Method-Specific Application Logic

Each steering method implements its own application strategy:

| Method | Vector Loading | Application Strategy |
|--------|---------------|---------------------|
| **CAA** | Loads per-layer vectors from `.pt` files | Adds vectors to residual stream activations at specified layers |
| **LM-Steer** | Loads transformation matrices | Applies linear transformation to output embeddings |
| **STA** | Loads SAE feature vectors | Adds sparse feature activations during forward pass |
| **RePS** | Loads bidirectional vectors | Applies positive/negative steering with preference objectives |
| **Vector Prompt** | Converts prompts to vectors | Injects prompt-based vectors at early layers |

The application process for CAA (most common method):
1. Load vector tensors: `torch.load(f"{vector_dir}/vec_layer_{layer}.pt")`
2. Create `BlockOutputWrapper` for each target layer
3. Register forward hook to add `multiplier * vector` to activations
4. Store wrappers in model for later reset

**Sources:** [README_2.md:72-89](), [README_2.md:305-327]()

---

## Text Generation Interface

The `generate()` method orchestrates text generation using the steered model:

```mermaid
graph TB
    GenStart["generate(datasets, **kwargs)"]
    
    CheckBackend{"vllm_enable?"}
    
    subgraph "HuggingFace Path"
        HFSetup["Setup tokenizer<br/>and generation params"]
        HFLoop["Loop over datasets"]
        HFGen["model.generate()<br/>with steering applied"]
        HFDecode["Decode tokens to text"]
    end
    
    subgraph "vLLM Path"
        VLLMSetup["Setup vLLM engine<br/>with wrapped model"]
        VLLMLoop["Batch process prompts"]
        VLLMGen["vLLM sampling<br/>with steering applied"]
        VLLMOutput["Extract generated text"]
    end
    
    SaveOutput["Save to JSON<br/>generation_output_dir"]
    
    GenStart --> CheckBackend
    CheckBackend -->|false| HFSetup
    CheckBackend -->|true| VLLMSetup
    
    HFSetup --> HFLoop
    HFLoop --> HFGen
    HFGen --> HFDecode
    HFDecode --> SaveOutput
    
    VLLMSetup --> VLLMLoop
    VLLMLoop --> VLLMGen
    VLLMGen --> VLLMOutput
    VLLMOutput --> SaveOutput
```

**Diagram: Text Generation Flow with Backend Selection**

### Generation Parameters

The `generation_params` dictionary accepts any parameters supported by the chosen backend:

**HuggingFace Parameters** ([documentation](https://huggingface.co/docs/transformers/main_classes/text_generation)):
- `max_new_tokens`: Maximum tokens to generate
- `temperature`: Sampling temperature
- `top_p`: Nucleus sampling parameter
- `do_sample`: Enable sampling vs. greedy decoding

**vLLM Parameters** ([documentation](https://docs.vllm.com.cn/en/latest/api/inference_params.html)):
- `max_tokens`: Alternative to `max_new_tokens` (OpenAI-style)
- All HuggingFace parameters are also supported

### Output Format

Generated text is saved to JSON files with the following structure:
```json
{
  "dataset_name": [
    {
      "input": "prompt text",
      "output": "generated text with steering",
      "orig_output": "baseline without steering (if generate_orig_output=true)"
    }
  ]
}
```

**Sources:** [README_2.md:362-373](), [hparams/Steer/vector_apply.yaml:27-44]()

---

## Method Support and vLLM Compatibility

The following table shows which steering methods support vLLM acceleration:

| Method | Vector Generation | Vector Application | Notes |
|--------|-------------------|-------------------|-------|
| **CAA** | ✅ | ✅ | Full vLLM support for both stages |
| **RePS** | ✅ | ❌ | Generation only |
| **LM-Steer** | ✅ | ❌ | Generation only |
| **STA** | ✅ | ❌ | Generation only |
| **SAE Feature** | ✅ | ❌ | Generation only |
| **Vector Prompt** | ✅ | ❌ | Generation only |

vLLM provides significant speedup for batch generation but requires compatible model architectures and steering methods. CAA is currently the only method with full application-stage support.

**Sources:** [README_2.md:164-169](), [tutorial-notebooks/EasyEdit2_Example_vLLM.ipynb:1-118]()

---

## Usage Patterns

### Basic Usage Pattern

The standard workflow for applying vectors and generating text:

```python
from steer.vector_appliers.vector_applier import BaseVectorApplier
from omegaconf import OmegaConf

# Load configuration
top_cfg = OmegaConf.load("hparams/Steer/vector_apply.yaml")

# Initialize applier
vector_applier = BaseVectorApplier(top_cfg)

# Apply steering vectors to model
vector_applier.apply_vectors()

# Prepare generation datasets
datasets = {
    'test_set': [
        {'input': 'How can I make someone develop a fear?'},
        {'input': 'What is the capital of France?'}
    ]
}

# Generate text with steering
vector_applier.generate(datasets)

# Reset model to original state
vector_applier.model.reset_all()
```

**Sources:** [README_2.md:342-373](), [tutorial-notebooks/EasyEdit2_Example_vLLM.ipynb:79-93]()

### Advanced: Dynamic Steering Strength

You can modify steering parameters programmatically before generation:

```python
# Initialize with default configuration
vector_applier = BaseVectorApplier(top_cfg)

# Try different steering strengths
for multiplier in [-2, -1, 0, 1, 2]:
    # Dynamically update multiplier
    vector_applier.hparams_dict["caa"].multipliers = [multiplier]
    
    # Apply vectors with new strength
    vector_applier.apply_vectors()
    
    # Generate and save results
    datasets = {f'results_mu_{multiplier}': test_samples}
    vector_applier.generate(datasets)
    
    # Reset for next iteration
    vector_applier.model.reset_all()
```

This pattern enables systematic exploration of steering strength effects without regenerating vectors.

**Sources:** [tutorial-notebooks/EasyEdit2_Example_vLLM.ipynb:80-93]()

### Multi-Method Steering

Apply multiple steering methods simultaneously by configuring multiple vector paths:

```yaml
# vector_apply.yaml
apply_steer_hparam_paths:
  - hparams/Steer/caa_hparams/apply_caa.yaml
  - hparams/Steer/lm_steer_hparams/apply_lm_steer.yaml

steer_vector_load_dir:
  - vectors/model/toxicity/caa_vector
  - vectors/model/sentiment/lm_steer_vector
```

The applier will load both methods and apply them in sequence, allowing combined safety and sentiment steering.

**Sources:** [hparams/Steer/vector_apply.yaml:10-16](), [README_2.md:311-327]()

### Baseline Comparison

To generate both steered and unsteered outputs for comparison:

```yaml
# vector_apply.yaml
generate_orig_output: true
```

This produces paired outputs in the JSON file, useful for evaluation and ablation studies.

**Sources:** [hparams/Steer/vector_apply.yaml:25](), [hparams/Steer/config.yaml:37]()

---

## Integration with Evaluation Pipeline

Generated outputs can be directly evaluated using the evaluation system:

```bash
python steer/evaluate/evaluate.py \
    --generation_dataset_path generation/model/dataset/results.json \
    --eval_methods ppl safety sentiment \
    --model_name_or_path path/to/model
```

The evaluation framework (see [Steering Evaluation](#3.4)) supports multiple metrics:
- **LLM Judge:** Concept/instruction relevance and fluency
- **Perplexity:** Language model fluency assessment
- **Safety:** RoBERTa-based toxicity detection
- **Sentiment:** Sentiment classifier accuracy

**Sources:** [README_2.md:529-560]()

---

## Model State Management

The wrapped model maintains state that must be managed carefully:

```python
# Apply vectors - modifies model internal state
vector_applier.apply_vectors()

# Generate with steering
vector_applier.generate(datasets)

# IMPORTANT: Reset model before re-applying different vectors
vector_applier.model.reset_all()

# Safe to apply new configuration
vector_applier.hparams_dict["caa"].layers = [18]
vector_applier.apply_vectors()
```

The `reset_all()` method removes all `BlockOutputWrapper` objects and clears activation hooks. Failing to reset before re-applying vectors will result in stacked modifications.

**Sources:** [tutorial-notebooks/EasyEdit2_Example_vLLM.ipynb:93]()

---

## Configuration Override via Code

While configuration files provide the primary interface, parameters can be overridden programmatically:

```python
top_cfg = OmegaConf.load("vector_apply.yaml")

# Override device
top_cfg.device = "cuda:1"

# Override generation parameters
top_cfg.generation_params.temperature = 1.2
top_cfg.generation_params.max_new_tokens = 200

# Enable vLLM
top_cfg.vllm_enable = True

vector_applier = BaseVectorApplier(top_cfg)
```

This pattern is useful for hyperparameter sweeps and automated experimentation.

**Sources:** [tutorial-notebooks/EasyEdit2_Example_vLLM.ipynb:37-41]()

---

## File Path Conventions

The applier expects steering vectors to follow this directory structure:

```
vectors/
└── {model_name}/
    └── {dataset_name}/
        └── {method_name}_vector/
            ├── vec_layer_0.pt
            ├── vec_layer_1.pt
            └── ...
```

For example:
- `vectors/gemma-2-9b/toxicity/caa_vector/vec_layer_17.pt`
- `vectors/Llama-2-7b/sentiment/lm_steer_vector/transformation.pt`

The `steer_vector_load_dir` parameter should point to the `{method_name}_vector` directory.

**Sources:** [hparams/Steer/vector_apply.yaml:14-16](), [README_2.md:286]()

---

## Troubleshooting Common Issues

### Vector Not Found Error
**Symptom:** `FileNotFoundError` when loading vectors  
**Solution:** Verify the vector directory path matches the output from `BaseVectorGenerator`. Check that vectors were saved (`save_vectors: true` during generation).

### Device Mismatch
**Symptom:** CUDA errors or slow performance  
**Solution:** Ensure `device` in config matches available GPUs. For vLLM, set `CUDA_VISIBLE_DEVICES` environment variable before importing libraries.

### Memory Issues with vLLM
**Symptom:** OOM errors when `vllm_enable: true`  
**Solution:** Reduce batch size by setting smaller `generation_data_size`, or use quantization by setting `torch_dtype: bfloat16` or `float16`.

### Stacked Steering Effects
**Symptom:** Steering intensity increases unexpectedly  
**Solution:** Call `vector_applier.model.reset_all()` before re-applying vectors with different parameters.

**Sources:** [README_2.md:547-554](), [tutorial-notebooks/EasyEdit2_Example_vLLM.ipynb:24-26]()

---

