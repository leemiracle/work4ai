<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/EasyEdit · extra page Algorithm Registry and Extension · fetched 2026-11-19 -->

# Algorithm Registry and Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyeditor/dataset/AKEW_both.py](easyeditor/dataset/AKEW_both.py)
- [easyeditor/evaluate/evaluate_uns.py](easyeditor/evaluate/evaluate_uns.py)
- [easyeditor/models/__init__.py](easyeditor/models/__init__.py)
- [easyeditor/models/unke/unke_main.py](easyeditor/models/unke/unke_main.py)
- [easyeditor/models/unke_ARE/__init__.py](easyeditor/models/unke_ARE/__init__.py)
- [easyeditor/models/unke_ARE/compute_z.py](easyeditor/models/unke_ARE/compute_z.py)
- [easyeditor/models/unke_ARE/unke_ARE_hparams.py](easyeditor/models/unke_ARE/unke_ARE_hparams.py)
- [easyeditor/models/unke_ARE/unke_ARE_main.py](easyeditor/models/unke_ARE/unke_ARE_main.py)
- [easyeditor/util/alg_dict.py](easyeditor/util/alg_dict.py)
- [examples/run_AKEW_both.py](examples/run_AKEW_both.py)
- [hparams/UnKE_ARE/Qwen2.5-7B-Instruct.json](hparams/UnKE_ARE/Qwen2.5-7B-Instruct.json)

</details>



## Purpose and Scope

This document describes the algorithm registry system that enables extensible plugin architecture for knowledge editing methods. The registry uses dictionary-based mappings to dynamically select and instantiate editing algorithms at runtime. This page focuses on the registry mechanism itself; for details on specific editing algorithms, see [Locate-then-Edit Methods](#2.2.1), [Meta-Learning Methods](#2.2.2), [Memory-Based Methods](#2.2.3), and [Fine-Tuning Methods](#2.2.4). For information on how editors use these registries, see [BaseEditor](#2.1.1).

---

## Registry Architecture Overview

The EasyEdit framework implements a plugin architecture where algorithms are registered in dictionary mappings that associate string identifiers with implementation functions or classes. This allows algorithm selection by name at runtime without requiring code changes.

**Registry Architecture**

```mermaid
graph TB
    subgraph "Registry Layer (alg_dict.py)"
        ALG_DICT["ALG_DICT<br/>{name: function}"]
        ALG_MULTIMODAL["ALG_MULTIMODAL_DICT<br/>{name: function}"]
        PER_ALG["PER_ALG_DICT<br/>{name: function}"]
        DS_DICT["DS_DICT<br/>{name: class}"]
    end
    
    subgraph "Algorithm Implementations"
        ROME["apply_rome_to_model"]
        MEMIT["apply_memit_to_model"]
        MEND["MendRewriteExecutor"]
        IKE["apply_ike_to_model"]
        GRACE["apply_grace_to_model"]
    end
    
    subgraph "HyperParams Classes"
        ROMEParams["ROMEHyperParams"]
        MEMITParams["MEMITHyperParams"]
        MENDParams["MENDHyperParams"]
        IKEParams["IKEHyperParams"]
    end
    
    subgraph "Editor Layer"
        BaseEditor["BaseEditor.from_hparams()"]
        MultiEditor["MultimodalEditor"]
        PerEditor["PerEditor"]
    end
    
    ALG_DICT -->|"'ROME'"| ROME
    ALG_DICT -->|"'MEMIT'"| MEMIT
    ALG_DICT -->|"'MEND'"| MEND
    ALG_DICT -->|"'IKE'"| IKE
    
    ALG_MULTIMODAL -->|"'GRACE'"| GRACE
    ALG_MULTIMODAL -->|"'IKE'"| IKE
    
    BaseEditor --> ALG_DICT
    MultiEditor --> ALG_MULTIMODAL
    PerEditor --> PER_ALG
    
    ROMEParams -.-> ROME
    MEMITParams -.-> MEMIT
    MENDParams -.-> MEND
    IKEParams -.-> IKE
```

**Sources:** [easyeditor/util/alg_dict.py:1-83]()

---

## Core Registry Dictionaries

The framework defines multiple registry dictionaries in `alg_dict.py` for different editing domains:

| Registry Name | Purpose | Algorithm Count | Key Algorithms |
|---------------|---------|-----------------|----------------|
| `ALG_DICT` | General text-based editing | 21 | ROME, MEMIT, MEND, IKE, LoRA, GRACE, FT |
| `ALG_MULTIMODAL_DICT` | Vision-language model editing | 6 | MEND, SERAC, IKE, LoRA, WISE, GRACE |
| `PER_ALG_DICT` | Personality/opinion editing | 2 | IKE, MEND |
| `DS_DICT` | Structured dataset loading | 2 | CounterFact, ZsRE |
| `MULTIMODAL_DS_DICT` | Multimodal datasets | 2 | Caption, VQA |
| `PER_DS_DICT` | Personality datasets | 1 | PersonalityEdit |
| `Safety_DS_DICT` | Safety/detoxification datasets | 1 | SafeEdit |

### ALG_DICT: Main Algorithm Registry

The primary registry maps algorithm names to their implementation functions:

```python
ALG_DICT = {
    'ROME': apply_rome_to_model,
    'MEMIT': apply_memit_to_model,
    "FT": apply_ft_to_model,
    "DINM": apply_dinm_to_model,
    'KN': apply_kn_to_model,
    'MEND': MendRewriteExecutor().apply_to_model,
    'SERAC': SeracRewriteExecutor().apply_to_model,
    'IKE': apply_ike_to_model,
    'FT-Api': apply_ft_api_to_model,
    'QLoRA': apply_qlora_to_model,
    'LoRA': apply_lora_to_model,
    'DPO': apply_dpo_to_model,
    'GRACE': apply_grace_to_model,
    'PMET': apply_pmet_to_model,
    'MELO': apply_melo_to_model,
    'WISE': apply_wise_to_model,
    'R-ROME': apply_r_rome_to_model,
    "EMMET": apply_emmet_to_model,
    "AlphaEdit": apply_AlphaEdit_to_model,
    "ULTRAEDIT": UltraEditRewriteExecutor().apply_to_model,
    "CORE": apply_core_to_model,
    "DeepEdit-Api": apply_deepedit_api_to_model,
    "SimIE": apply_simie_to_model
}
```

**Sources:** [easyeditor/util/alg_dict.py:27-51]()

### Specialized Registries

**ALG_MULTIMODAL_DICT** restricts to algorithms compatible with vision-language models:

```python
ALG_MULTIMODAL_DICT = {
    'MEND': MendMultimodalRewriteExecutor().apply_to_model,
    'SERAC': SeracMultimodalRewriteExecutor().apply_to_model,
    'SERAC_MULTI': SeracMultimodalRewriteExecutor().apply_to_model,
    'IKE': apply_ike_to_multimodal_model,
    'LoRA': apply_lora_to_multimodal_model,
    'WISE': apply_wise_to_multimodal_model,
    'GRACE': apply_grace_to_multimodal_model
}
```

**PER_ALG_DICT** provides personality editing variants:

```python
PER_ALG_DICT = {
    "IKE": apply_ike_to_per_model,
    "MEND": MendPerRewriteExecutor().apply_to_model,
}
```

**Sources:** [easyeditor/util/alg_dict.py:53-66]()

---

## Algorithm Interface Requirements

To register an algorithm, implementations must conform to a standard interface pattern consisting of a HyperParams class and an application function.

**Algorithm Component Structure**

```mermaid
graph LR
    subgraph "Required Components"
        HParams["HyperParams Class<br/>e.g., ROMEHyperParams"]
        ApplyFunc["Application Function<br/>apply_*_to_model()"]
    end
    
    subgraph "Optional Components"
        Executor["Executor Class<br/>*RewriteExecutor"]
        HelperFuncs["Helper Functions<br/>compute_z, compute_k, etc."]
    end
    
    subgraph "Interface Contract"
        Inputs["Inputs:<br/>- model<br/>- tok<br/>- requests<br/>- hparams<br/>- **kwargs"]
        Outputs["Outputs:<br/>- edited_model<br/>OR weights_copy dict"]
    end
    
    HParams --> ApplyFunc
    Executor -.-> ApplyFunc
    HelperFuncs -.-> ApplyFunc
    
    ApplyFunc --> Inputs
    ApplyFunc --> Outputs
```

**Sources:** [easyeditor/util/alg_dict.py:1-25](), [easyeditor/models/rome/__init__.py](), [easyeditor/models/memit/__init__.py]()

### HyperParams Classes

Each algorithm defines a dataclass inheriting from `HyperParams` specifying configuration parameters:

**Key HyperParams Attributes:**
- `model_name`: Path or identifier for the target model
- `layers`: Target layer indices for editing
- Algorithm-specific parameters (learning rates, loss weights, etc.)
- Module template strings (e.g., `layer_module_tmp`, `mlp_module_tmp`)

Example hyperparameter files can be found in the `hparams/` directory for each algorithm.

**Sources:** [easyeditor/util/hparams.py](), [hparams/UnKE_ARE/Qwen2.5-7B-Instruct.json:1-22]()

### Application Functions

Application functions follow one of two signatures:

**Signature 1: Direct Function (ROME, MEMIT, FT, etc.)**
```python
def apply_*_to_model(
    model: AutoModelForCausalLM,
    tok: AutoTokenizer,
    requests: List[Dict],
    hparams: *HyperParams,
    copy: bool = False,
    return_orig_weights: bool = False,
    **kwargs
) -> Tuple[AutoModelForCausalLM, Dict[str, torch.Tensor]]
```

**Signature 2: Executor Class (MEND, SERAC, ULTRAEDIT)**
```python
class *RewriteExecutor:
    def apply_to_model(
        self,
        model: AutoModelForCausalLM,
        tok: AutoTokenizer,
        requests: List[Dict],
        hparams: *HyperParams,
        copy: bool = False,
        return_orig_weights: bool = False,
        **kwargs
    ) -> Tuple[AutoModelForCausalLM, Dict[str, torch.Tensor]]
```

The `requests` parameter is a list of edit specifications, each containing:
- `prompt`: The input prompt
- `target_new`: The desired output after editing
- `subject`: (optional) The subject entity being edited

**Sources:** [easyeditor/models/rome/rome_main.py](), [easyeditor/models/mend/mend_main.py](), [easyeditor/util/alg_dict.py:33-34]()

---

## Dataset Registries

The framework uses parallel registry patterns for datasets:

**Dataset Registry Structure**

```mermaid
graph TB
    subgraph "Dataset Registries"
        DS_DICT["DS_DICT<br/>Structured text datasets"]
        MULTIMODAL_DS["MULTIMODAL_DS_DICT<br/>Vision-language datasets"]
        PER_DS["PER_DS_DICT<br/>Personality datasets"]
        SAFETY_DS["Safety_DS_DICT<br/>Safety datasets"]
    end
    
    subgraph "Dataset Classes"
        CF["CounterFactDataset"]
        ZsRE["ZsreDataset"]
        Caption["CaptionDataset"]
        VQA["VQADataset"]
        Per["PersonalityDataset"]
        Safe["SafetyDataset"]
    end
    
    DS_DICT -->|"'cf'"| CF
    DS_DICT -->|"'zsre'"| ZsRE
    MULTIMODAL_DS -->|"'caption'"| Caption
    MULTIMODAL_DS -->|"'vqa'"| VQA
    PER_DS -->|"'personalityEdit'"| Per
    SAFETY_DS -->|"'safeEdit'"| Safe
```

**Registry Definitions:**

```python
DS_DICT = {
    "cf": CounterFactDataset,
    "zsre": ZsreDataset,
}

MULTIMODAL_DS_DICT = {
    "caption": CaptionDataset,
    "vqa": VQADataset,
}

PER_DS_DICT = {
    "personalityEdit": PersonalityDataset
}

Safety_DS_DICT = {
    "safeEdit": SafetyDataset
}
```

**Sources:** [easyeditor/util/alg_dict.py:68-83]()

---

## Extending the Registry System

### Adding a New Algorithm to Existing Registries

To add a new algorithm to the framework:

**Step 1: Implement the HyperParams Class**

Create a dataclass in your algorithm's module:

```python
from dataclasses import dataclass
from ...util.hparams import HyperParams

@dataclass
class MyAlgHyperParams(HyperParams):
    model_name: str
    layers: List[int]
    learning_rate: float
    # ... other parameters
    layer_module_tmp: str
    mlp_module_tmp: str
```

**Step 2: Implement the Application Function**

```python
def apply_myalg_to_model(
    model: AutoModelForCausalLM,
    tok: AutoTokenizer,
    requests: List[Dict],
    hparams: MyAlgHyperParams,
    copy: bool = False,
    return_orig_weights: bool = False,
    **kwargs
):
    # Algorithm implementation
    # ...
    return edited_model, original_weights
```

**Step 3: Register in alg_dict.py**

Add imports and registry entry:

```python
# At top of easyeditor/util/alg_dict.py
from ..models.myalg import MyAlgHyperParams, apply_myalg_to_model

# In ALG_DICT
ALG_DICT = {
    # ... existing entries
    'MyAlg': apply_myalg_to_model,
}
```

**Step 4: Export from __init__.py**

```python
# In easyeditor/models/__init__.py
from .myalg import *
```

**Sources:** [easyeditor/util/alg_dict.py:1-51](), [easyeditor/models/__init__.py:1-28]()

### Creating Custom Registries

For specialized workflows, you can define custom registries outside the core framework. The AKEW benchmark demonstrates this pattern:

**Custom Registry Example from AKEW**

```mermaid
graph TB
    subgraph "Custom AKEW Registries"
        STRUCT["STRUCTURED_ALG_DICT<br/>Standard structured editing"]
        UNSTRUCT["UNSTRUCTURED_ALG_DICT<br/>Long-form text editing"]
    end
    
    subgraph "Structured Algorithms"
        FT["FTHyperParams"]
        ROME["ROMEHyperParams"]
        LoRA["LoRAHyperParams"]
    end
    
    subgraph "Unstructured Algorithms"
        UnKE["unkeHyperParams<br/>apply_unke_to_model"]
        UnKE_ARE["unkeAREHyperParams<br/>apply_unke_ARE_to_model"]
        LoRA_uns["LoRA_uns_HyperParams<br/>apply_lora_uns_to_model"]
        FT_uns["FT_uns_HyperParams<br/>apply_ft_uns_to_model"]
    end
    
    subgraph "Runtime Selection"
        Parser["argparse<br/>--use_unstructured_data"]
        Branch["if use_unstructured_data"]
    end
    
    STRUCT -->|"'FT'"| FT
    STRUCT -->|"'ROME'"| ROME
    STRUCT -->|"'LoRA'"| LoRA
    
    UNSTRUCT -->|"'unke'"| UnKE
    UNSTRUCT -->|"'unke_ARE'"| UnKE_ARE
    UNSTRUCT -->|"'LoRA_uns'"| LoRA_uns
    UNSTRUCT -->|"'FT_uns'"| FT_uns
    
    Parser --> Branch
    Branch -->|"True"| UNSTRUCT
    Branch -->|"False"| STRUCT
```

**Implementation:**

```python
# Custom registries in examples/run_AKEW_both.py
STRUCTURED_ALG_DICT = {
    "FT": FTHyperParams,
    "ROME": ROMEHyperParams,
    "LoRA": LoRAHyperParams,
}

UNSTRUCTURED_ALG_DICT = {
    "unke": (unkeHyperParams, apply_unke_to_model),
    "unke_ARE": (unkeAREHyperParams, apply_unke_ARE_to_model),
    "LoRA_uns": (LoRA_uns_HyperParams, apply_lora_uns_to_model),
    "FT_uns": (FT_uns_HyperParams, apply_ft_uns_to_model),
}

# Runtime selection
if args.use_unstructured_data:
    params_class, apply_algo = UNSTRUCTURED_ALG_DICT[args.editing_method]
    hparams = params_class.from_json(args.hparams_dir)
    # ... unstructured workflow
else:
    editing_hparams = STRUCTURED_ALG_DICT[args.editing_method]
    hparams = editing_hparams.from_hparams(args.hparams_dir)
    # ... structured workflow
```

**Key Differences:**
- Structured algorithms use `HyperParams` classes directly (for BaseEditor compatibility)
- Unstructured algorithms use tuples of `(HyperParams, apply_function)` for manual application
- Separate evaluation pipelines for each format

**Sources:** [examples/run_AKEW_both.py:38-50](), [examples/run_AKEW_both.py:103-175](), [examples/run_AKEW_both.py:177-346]()

---

## Integration with Editors

### How BaseEditor Uses Registries

The `BaseEditor` class dynamically selects algorithms from `ALG_DICT` based on the `alg_name` field in the hyperparameters:

**Editor-Registry Integration Flow**

```mermaid
graph LR
    subgraph "1. Initialization"
        HParams["HyperParams<br/>alg_name='ROME'"]
        FromHParams["BaseEditor.from_hparams()"]
    end
    
    subgraph "2. Registry Lookup"
        ALG_DICT_Lookup["ALG_DICT['ROME']"]
        GetFunc["apply_rome_to_model"]
    end
    
    subgraph "3. Algorithm Execution"
        Edit["editor.edit(prompts, targets)"]
        Apply["apply_rome_to_model(model, tok, requests)"]
    end
    
    subgraph "4. Return"
        EditedModel["edited_model"]
        Metrics["metrics dict"]
    end
    
    HParams --> FromHParams
    FromHParams --> ALG_DICT_Lookup
    ALG_DICT_Lookup --> GetFunc
    
    Edit --> Apply
    Apply --> EditedModel
    Apply --> Metrics
```

**BaseEditor Algorithm Selection Logic:**

The editor determines which registry to use based on its class type:
- `BaseEditor`: Uses `ALG_DICT`
- `MultimodalEditor`: Uses `ALG_MULTIMODAL_DICT`
- `PerEditor`: Uses `PER_ALG_DICT`
- `SafetyEditor`: Uses `ALG_DICT` (same as BaseEditor)

**Sources:** [easyeditor/editors/editor.py:39-451](), [easyeditor/util/alg_dict.py:27-66]()

### Algorithm Selection by Name

Users specify algorithms via hyperparameter configuration files or programmatically:

**Configuration File Method:**
```yaml
# hparams/ROME/llama-7b.yaml
alg_name: ROME
model_name: meta-llama/Llama-2-7b-hf
# ... other parameters
```

**Programmatic Method:**
```python
from easyeditor import ROMEHyperParams, BaseEditor

hparams = ROMEHyperParams.from_hparams('./hparams/ROME/llama-7b.yaml')
# hparams.alg_name == 'ROME'

editor = BaseEditor.from_hparams(hparams)
# Internally looks up ALG_DICT['ROME']
```

**Invalid Algorithm Names:** If an algorithm name is not found in the registry, the editor will raise a `KeyError` at runtime.

**Sources:** [easyeditor/editors/editor.py:88-107]()

---

## Registry Extension Patterns

### Pattern 1: Variant Algorithms

Algorithms can have multiple variants registered with different names:

```python
ALG_MULTIMODAL_DICT = {
    'SERAC': SeracMultimodalRewriteExecutor().apply_to_model,
    'SERAC_MULTI': SeracMultimodalRewriteExecutor().apply_to_model,  # Alias
}
```

Both `'SERAC'` and `'SERAC_MULTI'` map to the same implementation in the multimodal context.

**Sources:** [easyeditor/util/alg_dict.py:55-56]()

### Pattern 2: Domain-Specific Algorithms

Some algorithms like IKE have specialized versions for different domains:

```python
# General text editing
ALG_DICT = {
    'IKE': apply_ike_to_model,
}

# Multimodal editing
ALG_MULTIMODAL_DICT = {
    'IKE': apply_ike_to_multimodal_model,
}

# Personality editing
PER_ALG_DICT = {
    "IKE": apply_ike_to_per_model,
}
```

The same algorithm name maps to different implementations depending on the editing domain.

**Sources:** [easyeditor/util/alg_dict.py:35](), [easyeditor/util/alg_dict.py:57](), [easyeditor/util/alg_dict.py:64]()

### Pattern 3: Executor-Based Algorithms

Meta-learning algorithms use executor classes instead of direct functions:

```python
# Instantiate executor once and store its apply_to_model method
ALG_DICT = {
    'MEND': MendRewriteExecutor().apply_to_model,
    'SERAC': SeracRewriteExecutor().apply_to_model,
    'ULTRAEDIT': UltraEditRewriteExecutor().apply_to_model,
}
```

This pattern allows algorithms to maintain state across edits within the executor instance.

**Sources:** [easyeditor/util/alg_dict.py:33-34](), [easyeditor/util/alg_dict.py:47]()

---

## Advanced Extension: Unstructured Editing Algorithms

Recent additions like UnKE and UnKE-ARE demonstrate extending the framework for unstructured (long-form) text editing:

**UnKE Algorithm Structure**

```mermaid
graph TB
    subgraph "UnKE Algorithm Components"
        UnKEHParams["unkeHyperParams<br/>- layers: [7]<br/>- lr: 2e-4<br/>- optim_num_step: 50"]
        ComputeZ["compute_z()<br/>Computes target vectors"]
        ComputeKS["compute_ks()<br/>Computes current state"]
        ApplyUnKE["apply_unke_to_model()<br/>Layer-wise optimization"]
    end
    
    subgraph "Input Data Format"
        Question["question: unformatted text"]
        Answer["answer: long-form text"]
        ExData["ex_data: example texts"]
    end
    
    subgraph "Optimization Process"
        Target["Target activation<br/>at final layer"]
        Residual["Residual distribution<br/>across layers"]
        MSELoss["MSE Loss + Preservation"]
        LayerUpdate["Layer parameter updates"]
    end
    
    Question --> ComputeZ
    Answer --> ComputeZ
    ExData --> ApplyUnKE
    
    ComputeZ --> Target
    Target --> Residual
    Residual --> MSELoss
    MSELoss --> LayerUpdate
    
    UnKEHParams --> ApplyUnKE
    ComputeZ --> ApplyUnKE
    ComputeKS --> ApplyUnKE
```

**Key Differences from Structured Editing:**
- Input is unstructured question-answer pairs instead of (subject, relation, object) triples
- Optimization targets the last token representation rather than specific fact tokens
- Uses layer-wise residual distribution to propagate edits backward through the network
- Requires preservation loss on example data to maintain general capabilities

**Sources:** [easyeditor/models/unke/unke_main.py:61-203](), [easyeditor/models/unke_ARE/unke_ARE_main.py:61-260](), [hparams/UnKE_ARE/Qwen2.5-7B-Instruct.json:1-22]()

### UnKE-ARE: Auto-Regressive Extension

UnKE-ARE extends UnKE to handle long-form answers by processing them in windows:

**Window-Based Processing:**
- `window_size: 50` - Maximum tokens processed per iteration
- `overlap: 0` - Overlap between consecutive windows
- Multiple target vectors computed for different segments of the answer

This allows editing facts that require extensive explanation rather than single-token answers.

**Sources:** [easyeditor/models/unke_ARE/compute_z.py:10-203](), [hparams/UnKE_ARE/Qwen2.5-7B-Instruct.json:20-21]()

---

## Summary

The algorithm registry system provides:

1. **Extensibility**: Add new algorithms without modifying editor code
2. **Domain Specialization**: Separate registries for text, multimodal, personality, and safety editing
3. **Flexibility**: Custom registries for specialized workflows
4. **Uniform Interface**: Standard HyperParams + apply function pattern
5. **Runtime Selection**: Dynamic algorithm choice via configuration

To extend the framework with a new algorithm:
1. Implement `*HyperParams` dataclass
2. Implement `apply_*_to_model()` function with standard signature
3. Register in appropriate `*_DICT` in [easyeditor/util/alg_dict.py]()
4. Export from [easyeditor/models/__init__.py]()

**Sources:** [easyeditor/util/alg_dict.py:1-83](), [examples/run_AKEW_both.py:38-411]()

---

