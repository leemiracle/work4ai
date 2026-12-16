<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/EasyEdit · page 7 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.DS_Store](.DS_Store)
- [.github/ISSUE_TEMPLATE/bug-report.yaml](.github/ISSUE_TEMPLATE/bug-report.yaml)
- [.github/ISSUE_TEMPLATE/config.yaml](.github/ISSUE_TEMPLATE/config.yaml)
- [.github/ISSUE_TEMPLATE/feature-report.yaml](.github/ISSUE_TEMPLATE/feature-report.yaml)
- [README.md](README.md)
- [easyeditor/dataset/AKEW_both.py](easyeditor/dataset/AKEW_both.py)
- [easyeditor/evaluate/evaluate_uns.py](easyeditor/evaluate/evaluate_uns.py)
- [easyeditor/models/__init__.py](easyeditor/models/__init__.py)
- [easyeditor/models/ultraedit/ULTRAEDIT.py](easyeditor/models/ultraedit/ULTRAEDIT.py)
- [easyeditor/models/ultraedit/__init__.py](easyeditor/models/ultraedit/__init__.py)
- [easyeditor/models/ultraedit/ultraedit_main.py](easyeditor/models/ultraedit/ultraedit_main.py)
- [easyeditor/models/unke/unke_main.py](easyeditor/models/unke/unke_main.py)
- [easyeditor/models/unke_ARE/__init__.py](easyeditor/models/unke_ARE/__init__.py)
- [easyeditor/models/unke_ARE/compute_z.py](easyeditor/models/unke_ARE/compute_z.py)
- [easyeditor/models/unke_ARE/unke_ARE_hparams.py](easyeditor/models/unke_ARE/unke_ARE_hparams.py)
- [easyeditor/models/unke_ARE/unke_ARE_main.py](easyeditor/models/unke_ARE/unke_ARE_main.py)
- [easyeditor/util/alg_dict.py](easyeditor/util/alg_dict.py)
- [examples/run_AKEW_both.py](examples/run_AKEW_both.py)
- [figs/FrameWork.png](figs/FrameWork.png)
- [figs/Illustration.png](figs/Illustration.png)
- [figs/logo.png](figs/logo.png)
- [hparams/UnKE_ARE/Qwen2.5-7B-Instruct.json](hparams/UnKE_ARE/Qwen2.5-7B-Instruct.json)

</details>



This document is intended for developers who want to extend the EasyEdit framework by implementing custom editing algorithms, custom steering methods, or integrating new datasets. It provides technical guidance on the framework's extension points and how to properly integrate new components.

For basic usage of EasyEdit, see [Overview](#1). For information about using existing editing methods, see [Knowledge Editing Framework](#2) and [Model Steering Framework](#3).

## Overview of Extension Points

The EasyEdit framework provides three main extension points for developers:

```mermaid
graph TB
    subgraph "Extension Points"
        CustomAlg["Custom Editing Algorithms<br/>(Section 7.1)"]
        CustomSteer["Custom Steering Methods<br/>(Section 7.2)"]
        CustomDS["Custom Datasets<br/>(Section 7.3)"]
    end
    
    subgraph "Core Framework"
        ALG_DICT["ALG_DICT Registry"]
        VectorGen["Vector Generator System"]
        DS_DICT["DS_DICT Registry"]
    end
    
    CustomAlg --> ALG_DICT
    CustomSteer --> VectorGen
    CustomDS --> DS_DICT
    
    ALG_DICT --> BaseEditor["BaseEditor"]
    VectorGen --> BaseVectorApplier["BaseVectorApplier"]
    DS_DICT --> DataLoading["Data Loading"]
```

Sources: [easyeditor/util/alg_dict.py:26-83](), [steer/vector_generators/vector_generators.py:14-56](), [easyeditor/dataset/__init__.py]()

## Implementing Custom Editing Algorithms

This section provides a detailed guide for implementing new knowledge editing algorithms in the EasyEdit framework.

### Algorithm Registration System

Diagram: EasyEdit Algorithm Registration Architecture

```mermaid
graph TB
    subgraph "Registration Dictionaries"
        ALG_DICT["ALG_DICT<br/>Text editing methods"]
        ALG_MULTIMODAL_DICT["ALG_MULTIMODAL_DICT<br/>Multimodal methods"]
        PER_ALG_DICT["PER_ALG_DICT<br/>Personality editing"]
    end
    
    subgraph "Method Implementations"
        ROME["apply_rome_to_model"]
        MEMIT["apply_memit_to_model"]
        MEND["MendRewriteExecutor"]
        IKE["apply_ike_to_model"]
        LoRA["apply_lora_to_model"]
    end
    
    subgraph "Usage"
        BaseEditor["BaseEditor.edit()"]
        MultimodalEditor["MultimodalEditor.edit()"]
    end
    
    ALG_DICT --> BaseEditor
    ALG_MULTIMODAL_DICT --> MultimodalEditor
    PER_ALG_DICT --> BaseEditor
    
    ROME --> ALG_DICT
    MEMIT --> ALG_DICT
    MEND --> ALG_DICT
    IKE --> ALG_DICT
    LoRA --> ALG_DICT
```

The algorithm registry system uses Python dictionaries to map method names to implementation functions. This allows `BaseEditor` to dynamically load the appropriate editing method based on the hyperparameter configuration.

Sources: [easyeditor/util/alg_dict.py:27-83](), [easyeditor/editors/editor.py:39-451]()

### Required Interface for Editing Methods

All editing methods must implement a standard interface that `BaseEditor` expects:

**Function Signature:**
```python
def apply_method_to_model(
    model: AutoModelForCausalLM,
    tok: AutoTokenizer,
    requests: List[Dict],
    hparams: HyperParams,
    **kwargs
) -> Tuple[AutoModelForCausalLM, Dict]:
    """
    Apply edits to the model.
    
    Args:
        model: The language model to edit
        tok: The tokenizer for the model
        requests: List of edit requests, each containing:
            - prompt: The input prompt
            - target_new: The desired output
            - subject: The entity being edited (optional)
        hparams: Hyperparameters for the method
        
    Returns:
        Tuple of (edited_model, metadata_dict)
    """
    pass
```

For executor-based methods (like MEND), implement a class with an `apply_to_model` method:

```python
class MethodRewriteExecutor:
    def apply_to_model(self, model, tok, requests, hparams, **kwargs):
        # Implementation
        return edited_model, metadata
```

Sources: [easyeditor/models/rome/rome_main.py:1-107](), [easyeditor/models/mend/mend_main.py:1-50]()

### Step-by-Step Implementation Guide

#### Step 1: Create Directory Structure

Create a new directory under `easyeditor/models/` for your method:

```
easyeditor/models/yourmethod/
├── __init__.py
├── yourmethod_hparams.py
├── yourmethod_main.py
└── compute_z.py  (if needed for optimization)
```

Sources: [easyeditor/models/rome/](), [easyeditor/models/memit/]()

#### Step 2: Define Hyperparameters

Create a dataclass that inherits from `HyperParams`:

```python
from dataclasses import dataclass
from typing import List
from ...util.hparams import HyperParams

@dataclass
class YourMethodHyperParams(HyperParams):
    # Model configuration
    model_name: str
    
    # Method-specific parameters
    layers: List[int]
    learning_rate: float
    num_steps: int
    
    # Module templates (for accessing model internals)
    rewrite_module_tmp: str
    layer_module_tmp: str
    mlp_module_tmp: str
    attn_module_tmp: str
    ln_f_module: str
    lm_head_module: str
```

Sources: [easyeditor/models/rome/rome_hparams.py:1-30](), [easyeditor/models/memit/memit_hparams.py:1-30]()

#### Step 3: Implement Core Editing Logic

Create the main editing function:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
from ...util import nethook
import torch

def apply_yourmethod_to_model(
    model: AutoModelForCausalLM,
    tok: AutoTokenizer,
    requests: List[Dict],
    hparams: YourMethodHyperParams,
    **kwargs
):
    """
    Main editing function for your method.
    """
    # 1. Extract weights that will be modified
    weights_copy = {}
    for layer in hparams.layers:
        weight_name = hparams.rewrite_module_tmp.format(layer)
        weights_copy[weight_name] = nethook.get_parameter(
            model, weight_name
        ).detach().clone()
    
    # 2. Compute updates for each request
    deltas = {}
    for request in requests:
        # Your method's logic to compute parameter updates
        delta = compute_update(model, tok, request, hparams)
        # Apply delta to model
        apply_delta(model, delta, hparams)
    
    # 3. Return the modified model and metadata
    return model, {"case_id": [r.get("case_id") for r in requests]}
```

Sources: [easyeditor/models/rome/rome_main.py:13-107](), [easyeditor/models/memit/memit_main.py:13-125]()

#### Step 4: Register in ALG_DICT

Add your method to the appropriate registry in `alg_dict.py`:

```python
from ..models.yourmethod import YourMethodHyperParams, apply_yourmethod_to_model

ALG_DICT = {
    'ROME': apply_rome_to_model,
    'MEMIT': apply_memit_to_model,
    # ... other methods ...
    'YOURMETHOD': apply_yourmethod_to_model,  # Add your method
}
```

For multimodal methods, add to `ALG_MULTIMODAL_DICT`:

```python
ALG_MULTIMODAL_DICT = {
    'MEND': MendMultimodalRewriteExecutor().apply_to_model,
    # ... other methods ...
    'YOURMETHOD': apply_yourmethod_to_multimodal_model,
}
```

Sources: [easyeditor/util/alg_dict.py:27-83]()

#### Step 5: Create Hyperparameter YAML Files

Create configuration files under `hparams/YOURMETHOD/`:

```yaml
# hparams/YOURMETHOD/llama-7b.yaml
model_name: "huggyllama/llama-7b"
model_class: "LlamaForCausalLM"

# Method parameters
layers: [5, 6, 7]
learning_rate: 5e-1
num_steps: 25

# Model structure templates
rewrite_module_tmp: "model.layers.{}.mlp.down_proj"
layer_module_tmp: "model.layers.{}"
mlp_module_tmp: "model.layers.{}.mlp"
attn_module_tmp: "model.layers.{}.self_attn"
ln_f_module: "model.norm"
lm_head_module: "lm_head"
```

Sources: [hparams/ROME/llama-7b.yaml](), [hparams/MEMIT/llama-7b.yaml]()

#### Step 6: Export in __init__.py

Make your method importable:

```python
# easyeditor/models/yourmethod/__init__.py
from .yourmethod_hparams import YourMethodHyperParams
from .yourmethod_main import apply_yourmethod_to_model
```

Sources: [easyeditor/models/rome/__init__.py:1-2](), [easyeditor/models/memit/__init__.py:1-2]()

### Using nethook for Model Manipulation

The `nethook` utility module provides functions for accessing and modifying model internals:

**Key Functions:**

| Function | Purpose | Example |
|----------|---------|---------|
| `get_parameter` | Get a parameter by name | `nethook.get_parameter(model, "model.layers.5.mlp.down_proj.weight")` |
| `get_module` | Get a module by name | `nethook.get_module(model, "model.layers.5")` |
| `set_requires_grad` | Enable/disable gradients | `nethook.set_requires_grad(False, model)` |
| `TraceDict` | Trace activations | Used to intercept layer outputs |

**Example: Modifying MLP Weights**

```python
# Get the current weight
layer_name = hparams.rewrite_module_tmp.format(layer_idx)
current_weight = nethook.get_parameter(model, layer_name)

# Compute update
delta = compute_your_update(...)

# Apply update
with torch.no_grad():
    current_weight[...] += delta
```

Sources: [easyeditor/util/nethook.py](), [easyeditor/models/rome/rome_main.py:50-107]()

### Implementing Trainable Methods

Some methods (like MEND) require pre-training a hypernetwork. For these methods:

1. **Create a Trainer class** in `easyeditor/trainer/`:

```python
class YourMethodTrainer(BaseTrainer):
    def __init__(self, model, config, train_set, val_set):
        super().__init__(model, config, train_set, val_set)
        # Initialize your hypernetwork
        self.edit_network = YourEditNetwork(config)
    
    def edit_step(self, batch):
        # Training step logic
        pass
```

2. **Register the trainer** in `alg_train_dict.py`:

```python
from ..trainer.yourmethod import YourMethodTrainer

ALG_TRAIN_DICT = {
    'MEND': MENDTrainingAlgorithm,
    'YOURMETHOD': YourMethodTrainer,
}
```

Sources: [easyeditor/trainer/algs/MEND.py:1-200](), [easyeditor/trainer/alg_train_dict.py:1-20]()

### Example: Minimal Editing Method

Here's a minimal example that implements a simple fine-tuning based method:

```python
# yourmethod_main.py
def apply_yourmethod_to_model(model, tok, requests, hparams, **kwargs):
    # Save original weights
    weights_copy = {}
    for layer in hparams.layers:
        param_name = hparams.rewrite_module_tmp.format(layer)
        weights_copy[param_name] = nethook.get_parameter(
            model, param_name
        ).detach().clone()
    
    # Enable gradients only for target layers
    nethook.set_requires_grad(False, model)
    for layer in hparams.layers:
        module = nethook.get_module(
            model, hparams.layer_module_tmp.format(layer)
        )
        nethook.set_requires_grad(True, module)
    
    # Fine-tune on each request
    optimizer = torch.optim.Adam(model.parameters(), lr=hparams.learning_rate)
    for request in requests:
        # Tokenize input
        inputs = tok(request["prompt"], return_tensors="pt").to(model.device)
        targets = tok(request["target_new"], return_tensors="pt").to(model.device)
        
        # Training loop
        for _ in range(hparams.num_steps):
            optimizer.zero_grad()
            outputs = model(**inputs, labels=targets.input_ids)
            loss = outputs.loss
            loss.backward()
            optimizer.step()
    
    return model, weights_copy
```

Sources: [easyeditor/models/ft/ft_main.py:1-100]()

## Hyperparameter Configuration

EasyEdit uses YAML configuration files to control the behavior of editing methods. Understanding and properly configuring these hyperparameters is critical for successful knowledge editing.

### Hyperparameter File Structure

Hyperparameter files in EasyEdit follow a structured organization:

```mermaid
flowchart TD
    subgraph HParamFiles ["Hyperparameter Files"]
        direction LR
        RootDir["hparams/"]
        MethodDirs["Method-specific Directories"]
        ModelConfigs["Model-specific YAML Files"]
    end
    
    subgraph ConfigStructure ["Configuration Structure"]
        ModelParams["Model Parameters"]
        MethodParams["Method-specific Parameters"]
        TrainingParams["Training Parameters"]
        OutputParams["Output Configuration"]
    end
    
    RootDir --> MethodDirs
    MethodDirs --> ModelConfigs
    ModelConfigs --> ConfigStructure
    
    ModelParams --> MethodParams
    MethodParams --> TrainingParams
    TrainingParams --> OutputParams
```

Sources: [hparams/WISE/llama-7b.yaml](), [hparams/LoRA/chatglm4-9b.yaml](), [hparams/R-ROME/chatglm4-9b.yaml](), [hparams/TRAINING/MEND/blip2-vision.yaml]()

### Common Hyperparameters

| Parameter Category | Description | Examples |
|--------------------|-------------|----------|
| Model Configuration | Basic model information | `model_name`, `model_class`, `device`, `model_parallel` |
| Method Configuration | Method-specific settings | `layers`, `rank`, `num_steps`, `kl_factor` |
| Training Parameters | For trainable methods | `batch_size`, `lr`, `weight_decay`, `max_iters` |
| Evaluation Settings | Metrics and evaluation | `silent`, `eval_only`, `final_eval` |
| Output Configuration | Saving and logging | `results_dir`, `save`, `debug` |

Sources: [hparams/WISE/llama-7b.yaml](), [hparams/TRAINING/MEND/blip2-vision.yaml]()

### Method-Specific Parameters

Different editing methods require specific parameters. Here are some examples for popular methods:

#### WISE Parameters (Memory-based method)

```yaml
retrieve: True      # Whether to use retrieve or merge mode
main_memory: 10     # Number of layers to use for main memory
side_memory: 3      # Number of layers to use for side memory
shadow_cls: True    # Whether to use shadow layer classifier
router_strategy: 1  # Strategy for routing between memories
```

#### ROME/MEMIT Parameters (Locate-then-edit methods)

```yaml
layers: [5]                   # Target layers for editing
v_num_grad_steps: 25          # Number of gradient steps
v_lr: 5e-1                    # Learning rate
clamp_norm_factor: 4          # Norm clamping factor
mom2_adjustment: false        # Whether to use second moment adjustment
```

#### Advanced Training Parameters (for trainable methods)

```yaml
lr: 1e-6                  # Learning rate
edit_lr: 1e-4             # Editing learning rate
batch_size: 1             # Batch size
accumulate_bs: 2          # Accumulation steps
val_batch_size: 1         # Validation batch size
max_iters: 50000          # Maximum iterations
val_interval: 5000        # Validation interval
early_stop_patience: 20000 # Early stopping patience
```

Sources: [hparams/WISE/llama-7b.yaml:72-74](), [hparams/R-ROME/chatglm4-9b.yaml:5-12](), [hparams/TRAINING/MEND/blip2-vision.yaml:16-23]()

### Configuring Batch Editing

EasyEdit supports batch editing, which can be configured by adding a `batch_size` parameter to your hyperparameter file:

```yaml
batch_size: 4  # Process 4 edits in a single batch
```

When using batch editing, you should call the `batch_edit` method instead of `edit`:

```python
metrics, edited_model, _ = editor.batch_edit(
    prompts=prompts,
    rephrase_prompts=rephrase_prompts,
    target_new=target_new,
    locality_inputs=locality_inputs,
    sequential_edit=args.sequential_edit,
)
```

Sources: [examples/WISE.md:122-137]()

## Model Compatibility

EasyEdit supports a wide range of language models, but different editing methods have varying levels of compatibility with different model architectures.

### Supported Models Matrix

The following table shows the compatibility of various editing methods with different model architectures:

| **Method** | T5 | GPT series | LlaMA | Baichuan | ChatGLM | InternLM | Qwen | Mistral |
|:----------:|:--:|:----------:|:-----:|:--------:|:-------:|:--------:|:----:|:-------:|
| FT         | ✅ | ✅         | ✅    | ✅       | ✅      | ✅       | ✅   | ✅      |
| AdaLoRA    |    |            | ✅    |          | ✅      |          |      |         |
| SERAC      | ✅ | ✅         | ✅    |          |         |          |      |         |
| IKE        | ✅ | ✅         | ✅    | ✅       | ✅      | ✅       | ✅   | ✅      |
| MEND       | ✅ | ✅         | ✅    | ✅       | ✅      | ✅       | ✅   | ✅      |
| KN         | ✅ | ✅         | ✅    | ✅       | ✅      | ✅       | ✅   | ✅      |
| ROME       |    | ✅         | ✅    | ✅       | ✅      | ✅       | ✅   | ✅      |
| MEMIT      |    | ✅         | ✅    | ✅       | ✅      | ✅       | ✅   | ✅      |
| GRACE      |    | ✅         | ✅    |          |         |          |      |         |
| WISE       |    | ✅         | ✅    | ✅       |         |          | ✅   |         |

Sources: [README.md:288-310]()

### Model Structure Considerations

```mermaid
flowchart LR
    subgraph ModelArch ["Model Architectures"]
        direction TB
        Encoder["Encoder-only Models"]
        EncoderDecoder["Encoder-Decoder Models"]
        Decoder["Decoder-only Models"]
    end
    
    subgraph EditMethods ["Editing Methods"]
        direction TB
        LocateThenEdit["Locate-then-edit Methods"]
        MemoryBased["Memory-based Methods"]
        MetaLearning["Meta-learning Methods"]
        FineTuning["Fine-tuning Methods"]
    end
    
    Encoder --> FineTuning
    Encoder --> MetaLearning
    
    EncoderDecoder --> FineTuning
    EncoderDecoder --> MetaLearning
    
    Decoder --> FineTuning
    Decoder --> MetaLearning
    Decoder --> LocateThenEdit
    Decoder --> MemoryBased
    
    class Decoder highlight;
```

Sources: [README.md:288-310](), [README.md:77-84]()

### Adding Support for New Models

To add support for a new model architecture:

1. **Identify the model architecture type**: Determine if it's an encoder-only, decoder-only, or encoder-decoder model
2. **Select compatible editing methods**: Choose methods that work with that architecture type
3. **Update model initialization code**: Modify the relevant code in the framework to handle the new model
4. **Create model-specific hyperparameter files**: Configure the hyperparameters for the new model
5. **Test and validate**: Ensure that editing works correctly with the new model

Key files for model integration:

- `easyeditor/trainer/models.py`: Handles model loading and initialization
- `easyeditor/editors/editor.py`: Contains the base editor class for all model types
- `easyeditor/util/alg_dict.py`: Maps editing methods to model architectures

Sources: [easyeditor/trainer/models.py:67-108](), [easyeditor/editors/__init__.py]()

## Implementing Custom Steering Methods

The EasyEdit2 framework allows developers to implement custom steering methods for controlling LLM behavior at inference time. This section covers the architecture and implementation process.

### Steering Method Architecture

Diagram: EasyEdit2 Steering Pipeline

```mermaid
graph TB
    subgraph "Phase 1: Vector Generation"
        TrainData["Training Data"]
        VectorGen["BaseVectorGenerator"]
        GenerationMethods["Generation Method<br/>CAA, LM-Steer, STA, etc."]
        SavedVectors["Saved Vectors<br/>.pt files"]
    end
    
    subgraph "Phase 2: Vector Application"
        LoadVectors["Load Vectors"]
        VectorApplier["BaseVectorApplier"]
        BlockOutputWrapper["BlockOutputWrapper"]
        SteeredModel["Steered Model"]
    end
    
    TrainData --> VectorGen
    VectorGen --> GenerationMethods
    GenerationMethods --> SavedVectors
    
    SavedVectors --> LoadVectors
    LoadVectors --> VectorApplier
    VectorApplier --> BlockOutputWrapper
    BlockOutputWrapper --> SteeredModel
```

Sources: [steer/vector_generators/vector_generators.py:14-56](), [steer/vector_appliers/vector_applier.py:10-268]()

### Implementing a Custom Vector Generator

To create a custom vector generation method:

#### Step 1: Create Generator Class

Create a new file under `steer/vector_generators/`:

```python
from .vector_generators import BaseVectorGenerator
import torch

class YourMethodGenerator(BaseVectorGenerator):
    def __init__(self, model_wrapper, tokenizer, config):
        super().__init__(model_wrapper, tokenizer, config)
        # Initialize method-specific components
        
    def generate_vectors(self, train_data):
        """
        Generate steering vectors from training data.
        
        Args:
            train_data: List of training examples
            
        Returns:
            Dict mapping layer indices to steering vectors
        """
        vectors = {}
        
        for layer_idx in self.config.layers:
            # Your method's logic to compute steering vector
            vector = self._compute_layer_vector(layer_idx, train_data)
            vectors[layer_idx] = vector
            
        return vectors
    
    def _compute_layer_vector(self, layer_idx, data):
        # Implement your vector computation logic
        # Example: compute mean activation difference
        activations_pos = []
        activations_neg = []
        
        for example in data:
            # Get activations for positive/negative examples
            act_pos = self.get_activations(example['positive'], layer_idx)
            act_neg = self.get_activations(example['negative'], layer_idx)
            activations_pos.append(act_pos)
            activations_neg.append(act_neg)
        
        # Compute steering vector (e.g., mean difference)
        vector = torch.stack(activations_pos).mean(0) - torch.stack(activations_neg).mean(0)
        return vector
```

Sources: [steer/vector_generators/caa.py:1-150](), [steer/vector_generators/sta.py:1-200]()

#### Step 2: Register Generator

Add your generator to the factory function in `vector_generators.py`:

```python
def get_vector_generator(method_name, model_wrapper, tokenizer, config):
    generators = {
        'caa': CAAGenerator,
        'lm_steer': LMSteerGenerator,
        'sta': STAGenerator,
        'your_method': YourMethodGenerator,  # Add your generator
    }
    return generators[method_name](model_wrapper, tokenizer, config)
```

Sources: [steer/vector_generators/vector_generators.py:14-56]()

#### Step 3: Create Configuration

Add a configuration file under `steer/configs/vector_generators/`:

```yaml
# your_method.yaml
method_name: "your_method"
layers: [10, 11, 12, 13, 14, 15]  # Target layers

# Method-specific parameters
learning_rate: 0.001
num_iterations: 100
batch_size: 32

# Vector storage
vector_dir: "vectors/your_method"
save_vectors: true
```

Sources: [steer/configs/vector_generators/caa.yaml](), [steer/configs/vector_generators/sta.yaml]()

### Implementing Custom Vector Application

To customize how vectors are applied during inference:

#### Step 1: Extend BlockOutputWrapper

The `BlockOutputWrapper` class intercepts and modifies layer outputs:

```python
class BlockOutputWrapper(torch.nn.Module):
    def __init__(self, block, vector_dict, config):
        super().__init__()
        self.block = block
        self.vector_dict = vector_dict  # Dict of layer_idx -> vector
        self.config = config
        
    def forward(self, *args, **kwargs):
        # Get original output
        output = self.block(*args, **kwargs)
        
        # Apply steering vector
        if self.config.layer_idx in self.vector_dict:
            vector = self.vector_dict[self.config.layer_idx]
            
            # Your custom application logic
            if isinstance(output, tuple):
                # Modify hidden states (first element of tuple)
                modified = self._apply_vector(output[0], vector)
                output = (modified,) + output[1:]
            else:
                output = self._apply_vector(output, vector)
                
        return output
    
    def _apply_vector(self, hidden_states, vector):
        """
        Apply steering vector to hidden states.
        Implement your custom logic here.
        """
        # Example: simple addition
        return hidden_states + vector.unsqueeze(0).unsqueeze(0)
```

Sources: [steer/models/model_wrapper.py:100-200]()

#### Step 2: Create Custom Applier

Extend `BaseVectorApplier` for complex application strategies:

```python
class YourMethodApplier(BaseVectorApplier):
    def __init__(self, model_wrapper, config):
        super().__init__(model_wrapper, config)
        
    def apply_vectors(self, vectors, generation_config):
        """
        Apply vectors to model with custom logic.
        """
        # Load vectors
        self.vectors = vectors
        
        # Wrap model layers
        for layer_idx, vector in vectors.items():
            layer = self.model_wrapper.get_layer(layer_idx)
            wrapped_layer = BlockOutputWrapper(layer, {layer_idx: vector}, self.config)
            self.model_wrapper.set_layer(layer_idx, wrapped_layer)
        
        return self.model_wrapper.model
```

Sources: [steer/vector_appliers/vector_applier.py:10-268]()

### Example: Implementing Contrastive Activation Addition (CAA)

Here's how CAA is implemented in EasyEdit2:

**Vector Generation (CAA):**

```python
class CAAGenerator(BaseVectorGenerator):
    def generate_vectors(self, train_data):
        vectors = {}
        
        for layer_idx in self.config.layers:
            # Collect positive and negative activations
            pos_acts = []
            neg_acts = []
            
            for example in train_data:
                # Get activations for positive prompt
                pos_act = self._get_activation(
                    example['positive_prompt'], 
                    layer_idx
                )
                pos_acts.append(pos_act)
                
                # Get activations for negative prompt
                neg_act = self._get_activation(
                    example['negative_prompt'],
                    layer_idx
                )
                neg_acts.append(neg_act)
            
            # Compute steering vector as mean difference
            steering_vector = (
                torch.stack(pos_acts).mean(dim=0) - 
                torch.stack(neg_acts).mean(dim=0)
            )
            
            vectors[layer_idx] = steering_vector
            
        return vectors
```

Sources: [steer/vector_generators/caa.py:50-150]()

### Testing Your Custom Method

Create a test script to verify your implementation:

```python
# test_your_method.py
from steer.vector_generators import get_vector_generator
from steer.vector_appliers import BaseVectorApplier
from steer.models import get_model_wrapper

# 1. Load model
model_wrapper = get_model_wrapper('llama', model_path)

# 2. Generate vectors
generator = get_vector_generator('your_method', model_wrapper, tokenizer, config)
vectors = generator.generate_vectors(train_data)

# 3. Apply vectors
applier = BaseVectorApplier(model_wrapper, config)
steered_model = applier.apply_vectors(vectors)

# 4. Test generation
output = steered_model.generate(test_prompt)
```

Sources: [examples/run_steer.py]()

## Dataset Integration

This section explains how to integrate custom datasets into the EasyEdit framework for both knowledge editing and steering applications.

### Dataset Registration System

Diagram: Dataset Registry Architecture

```mermaid
graph TB
    subgraph "Dataset Registries"
        DS_DICT["DS_DICT<br/>Structured editing datasets"]
        MULTIMODAL_DS_DICT["MULTIMODAL_DS_DICT<br/>Image+text datasets"]
        PER_DS_DICT["PER_DS_DICT<br/>Personality datasets"]
        Safety_DS_DICT["Safety_DS_DICT<br/>Safety editing datasets"]
    end
    
    subgraph "Dataset Classes"
        CounterFactDataset["CounterFactDataset"]
        ZsreDataset["ZsreDataset"]
        CaptionDataset["CaptionDataset"]
        VQADataset["VQADataset"]
        PersonalityDataset["PersonalityDataset"]
        SafetyDataset["SafetyDataset"]
    end
    
    subgraph "Usage"
        BaseEditor["BaseEditor"]
        MultimodalEditor["MultimodalEditor"]
    end
    
    DS_DICT --> BaseEditor
    MULTIMODAL_DS_DICT --> MultimodalEditor
    PER_DS_DICT --> BaseEditor
    Safety_DS_DICT --> BaseEditor
    
    CounterFactDataset --> DS_DICT
    ZsreDataset --> DS_DICT
    CaptionDataset --> MULTIMODAL_DS_DICT
    VQADataset --> MULTIMODAL_DS_DICT
    PersonalityDataset --> PER_DS_DICT
    SafetyDataset --> Safety_DS_DICT
```

Sources: [easyeditor/util/alg_dict.py:68-83](), [easyeditor/dataset/__init__.py]()

### Structured Dataset Format

For knowledge editing, datasets must provide edit requests in a structured format:

**Required Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `prompt` | str | Input prompt containing the subject |
| `target_new` | str | Desired output after editing |
| `ground_truth` | str | Original correct answer |
| `subject` | str | The entity being edited |
| `rephrase` | List[str] | Paraphrases of the prompt |
| `locality_prompt` | List[str] | Unrelated prompts for locality testing |
| `locality_ground_truth` | List[str] | Answers for locality prompts |
| `portability_prompt` | List[str] | Prompts testing reasoning (optional) |
| `portability_ground_truth` | List[str] | Answers for portability (optional) |

Sources: [easyeditor/dataset/zsre.py:20-150](), [easyeditor/dataset/counterfact.py:20-150]()

### Implementing a Custom Dataset Class

#### Step 1: Create Dataset Class

Create a new file under `easyeditor/dataset/`:

```python
from torch.utils.data import Dataset
import json

class YourCustomDataset(Dataset):
    def __init__(self, data_dir, size=None, config=None, *args, **kwargs):
        """
        Initialize your dataset.
        
        Args:
            data_dir: Path to dataset directory
            size: Optional limit on dataset size
            config: Configuration object
        """
        # Load raw data
        with open(f"{data_dir}/your_data.json", "r") as f:
            self.raw_data = json.load(f)
        
        # Process data
        self._data = self._process_data()
        
        if size is not None:
            self._data = self._data[:size]
    
    def _process_data(self):
        """Convert raw data to EasyEdit format."""
        processed = []
        
        for item in self.raw_data:
            processed.append({
                'case_id': item['id'],
                'prompt': item['input_text'],
                'target_new': item['desired_output'],
                'ground_truth': item['original_output'],
                'subject': item['subject_entity'],
                'rephrase': item.get('paraphrases', []),
                'locality_prompt': item.get('locality_tests', []),
                'locality_ground_truth': item.get('locality_answers', []),
                'portability_prompt': item.get('reasoning_tests', []),
                'portability_ground_truth': item.get('reasoning_answers', []),
            })
        
        return processed
    
    def __getitem__(self, idx):
        return self._data[idx]
    
    def __len__(self):
        return len(self._data)
```

Sources: [easyeditor/dataset/zsre.py:20-150](), [easyeditor/dataset/counterfact.py:20-150]()

#### Step 2: Implement Tokenization Support (Optional)

For trainable methods that need tokenized inputs, implement collate functions:

```python
class YourCustomDataset(Dataset):
    # ... __init__ and other methods ...
    
    def collate_fn(self, batch):
        """
        Collate function for DataLoader.
        Tokenizes inputs for training.
        """
        src = [b["prompt"] for b in batch]
        trg = [b["target_new"] for b in batch]
        
        # Tokenize using the configured tokenizer
        batches = {
            f"{k1}_{k2}": v2
            for k1, v1 in {"src": src, "trg": trg}.items()
            for k2, v2 in self.tok(
                v1,
                return_tensors="pt",
                padding=True,
                max_length=self.max_length,
                truncation=True,
            ).items()
        }
        
        batches["raw"] = batch
        return batches
```

Sources: [easyeditor/dataset/zsre.py:100-150]()

#### Step 3: Register Dataset

Add your dataset to the appropriate registry in `alg_dict.py`:

```python
from ..dataset import YourCustomDataset

DS_DICT = {
    "cf": CounterFactDataset,
    "zsre": ZsreDataset,
    "your_dataset": YourCustomDataset,  # Add your dataset
}
```

Sources: [easyeditor/util/alg_dict.py:68-83]()

### Unstructured Dataset Format

For methods like UnKE and UnKE-ARE that work with long-form text, implement unstructured format support:

**Example: AKEW Dataset with Both Formats**

```python
class AKEWUnifiedDataset(Dataset):
    def __init__(self, data_dir, dataset_type="wikiupdate", 
                 use_unstructured_data=False, model_name=None, **kwargs):
        self.use_unstructured_data = use_unstructured_data
        self.model_name = model_name
        
        # Load data
        with open(f"{data_dir}/AKEW/{dataset_type}.json") as f:
            self.raw_data = json.load(f)
        
        # Process based on format
        if use_unstructured_data:
            self._data = self._process_unstructured_format()
        else:
            self._data = self._process_structured_format()
    
    def _process_unstructured_format(self):
        """Format for methods that handle long-form text."""
        data = []
        for record in self.raw_data:
            # Add model-specific prompt formatting
            if 'Llama3' in self.model_name:
                question = self._format_llama_prompt(record['question'])
            else:
                question = record['question']
            
            data.append({
                'id': record['id'],
                'question': question,
                'answer': record['long_form_answer'],
                'para_question': record.get('paraphrase'),
                'sub_question': record.get('sub_questions', []),
                'sub_answer': record.get('sub_answers', []),
            })
        return data
    
    def _process_structured_format(self):
        """Format for traditional editing methods."""
        # Return standard structured format
        pass
```

Sources: [easyeditor/dataset/AKEW_both.py:43-316](), [examples/run_AKEW_both.py:67-176]()

### Creating Steering Datasets

For EasyEdit2 steering methods, datasets should provide contrastive examples:

```python
class SteeringDataset:
    """Dataset for training steering vectors."""
    
    def __init__(self, data_path):
        with open(data_path) as f:
            self.data = json.load(f)
    
    def __getitem__(self, idx):
        item = self.data[idx]
        return {
            'positive_prompt': item['positive_example'],
            'negative_prompt': item['negative_example'],
            'label': item['target_behavior'],  # e.g., 'less_toxic'
        }
```

For CAA-style methods, provide pairs of prompts that differ only in the target attribute (e.g., toxic vs. non-toxic versions of the same content).

Sources: [steer/vector_generators/caa.py:50-100]()

### Example: Registering and Using Custom Dataset

After implementing and registering your dataset:

```python
# In your editing script
from easyeditor import BaseEditor
from easyeditor.util import YourMethodHyperParams

# Load hyperparameters
hparams = YourMethodHyperParams.from_hparams('hparams/YOURMETHOD/model.yaml')

# Create editor
editor = BaseEditor.from_hparams(hparams)

# Load your dataset by name
from easyeditor.dataset import YourCustomDataset
dataset = YourCustomDataset(data_dir='./data', size=100)

# Use with editor
for item in dataset:
    metrics, edited_model, _ = editor.edit(
        prompts=[item['prompt']],
        target_new=[item['target_new']],
        subject=[item['subject']],
        # ...
    )
```

Sources: [easyeditor/editors/editor.py:39-200](), [examples/run_AKEW_both.py:103-175]()

## Advanced Evaluation Techniques

EasyEdit provides comprehensive evaluation methods to assess the quality and effectiveness of knowledge edits.

### Key Evaluation Metrics

| Metric | Description | Implementation |
|--------|-------------|----------------|
| Reliability | Success rate on the exact edit descriptor | Exact match or token prediction |
| Generalization | Performance on paraphrases of the edit | Text similarity to target responses |
| Locality | Preservation of unrelated knowledge | KL divergence from original model |
| Portability | Performance on reasoning based on the edit | Application-specific metrics |

Sources: [README.md:243-257]()

### Custom Evaluation Metrics

Beyond the standard metrics, EasyEdit supports specialized evaluation for different editing scenarios:

1. **Multimodal Evaluation**:
   - Image rephrase accuracy
   - Text locality
   - Image locality

2. **Safety Evaluation**:
   - Defense against malicious inputs
   - Toxicity reduction

3. **Personality Evaluation**:
   - Personality trait evaluation (PAE)
   - Target personality expression index (TPEI)

4. **Concept Evaluation**:
   - Instance change
   - Concept consistency

Sources: [README.md:559-566](), [easyeditor/trainer/MultimodalTrainer.py:152-171]()

### Implementing Custom Evaluation

To implement custom evaluation metrics:

1. Define your evaluation function that takes model outputs and ground truth
2. Incorporate your metric in the evaluation loop of the appropriate trainer
3. Ensure your metric returns a scalar value that can be tracked

Example structure for custom evaluation in a trainer:

```python
def validate(self, steps=None, log: bool = False):
    # Standard evaluation code
    
    # Your custom metric calculation
    custom_metric_value = calculate_custom_metric(model_outputs, ground_truth)
    
    # Add to stats dictionary
    stats["custom_metric"] = custom_metric_value
    
    return stats
```

Sources: [easyeditor/trainer/BaseTrainer.py:213-245]()

## Debugging and Troubleshooting

This section provides guidance on debugging issues with the EasyEdit framework and optimizing editing performance.

### Common Issues and Solutions

| Issue | Possible Causes | Solutions |
|-------|----------------|-----------|
| Editing failures | Incorrect hyperparameters, incompatible model | Check method compatibility, adjust hyperparameters |
| Poor generalization | Overfitting to exact prompt | Increase regularization, use methods with better generalization |
| Memory issues | Large models, insufficient resources | Enable model parallelism, reduce batch size |
| Slow performance | Inefficient method, large model | Use more efficient methods, reduce precision |

### Enabling Debug Mode

To debug issues in EasyEdit, enable debug mode in the hyperparameter file:

```yaml
debug: True   # Enable detailed logging
verbose: True # Print additional information
silent: False # Show all output
```

This will provide more detailed output about the editing process.

Sources: [hparams/TRAINING/MEND/blip2-vision.yaml:56-58]()

### Using Model Parallelism

For large models that don't fit in a single GPU, enable model parallelism:

```yaml
model_parallel: true  # Enable model parallelism
device: 0             # Starting device
```

This distributes the model across available GPUs.

Sources: [hparams/R-ROME/chatglm4-9b.yaml:23-24](), [hparams/TRAINING/MEND/blip2-vision.yaml]()

### Optimizing Memory Usage

EasyEdit provides several options to optimize memory usage:

1. **Half-precision**: Use FP16 or BF16 to reduce memory footprint
   ```yaml
   half: True         # Use half-precision
   fp16: True         # Use FP16 precision
   ```

2. **Gradient Accumulation**: Simulate larger batch sizes without increasing memory
   ```yaml
   accumulate_bs: 2   # Accumulate gradients for 2 steps
   ```

3. **Selective Layer Processing**: Focus on specific layers
   ```yaml
   layers: [5]        # Only edit specific layers
   ```

Sources: [hparams/R-ROME/chatglm4-9b.yaml:24](), [hparams/TRAINING/MEND/blip2-vision.yaml:61]()

## Summary

This Advanced Topics document has covered several key aspects of the EasyEdit framework for power users:

1. **Custom Editing Methods**: How to implement and integrate new editing techniques
2. **Hyperparameter Configuration**: Detailed explanation of parameters for different methods
3. **Model Compatibility**: Supported models and how to add new ones
4. **Continuous Knowledge Editing**: Sequential editing for lifelong learning
5. **Multimodal Editing**: Editing capabilities for vision-language models
6. **Advanced Evaluation**: Specialized metrics and custom evaluation
7. **Debugging and Troubleshooting**: Common issues and optimization techniques

By understanding these advanced topics, users can fully leverage the capabilities of EasyEdit for sophisticated knowledge editing applications.

Sources: [README.md](), [easyeditor/editors/__init__.py](), [easyeditor/dataset/__init__.py]()

---

