<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/EasyEdit · extra page Fine-Tuning Methods · fetched 2026-11-19 -->

# Fine-Tuning Methods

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



This page documents parameter-efficient and full fine-tuning methods used for knowledge editing in EasyEdit. These methods modify model weights through gradient-based optimization rather than direct parameter manipulation or in-context learning.

For methods that modify specific layers without gradient descent, see [Locate-then-Edit Methods](#2.2.1). For methods using external memory or in-context examples, see [Memory-Based Methods](#2.2.3).

---

## Overview

Fine-tuning methods adapt model parameters through gradient descent to inject new knowledge or modify existing behaviors. Unlike locate-then-edit approaches that directly compute parameter updates, fine-tuning methods optimize a loss function over training data. EasyEdit implements both traditional fine-tuning and parameter-efficient variants that reduce computational costs and memory requirements.

### Method Categories

```mermaid
graph TB
    subgraph "Fine-Tuning Methods"
        FT["FT<br/>(Full Fine-Tuning)"]
        LoRA["LoRA<br/>(Low-Rank Adaptation)"]
        AdaLoRA["AdaLoRA<br/>(Adaptive LoRA)"]
        QLoRA["QLoRA<br/>(Quantized LoRA)"]
        DPO["DPO<br/>(Direct Preference Optimization)"]
    end
    
    subgraph "Characteristics"
        Full["Full Parameter Updates"]
        PEFT["Parameter-Efficient"]
        Quant["Quantization-Based"]
        Pref["Preference-Based"]
    end
    
    subgraph "Data Format Support"
        Structured["Structured Triplets"]
        Unstructured["Long-Form Text"]
    end
    
    FT --> Full
    FT --> Structured
    FT --> Unstructured
    
    LoRA --> PEFT
    LoRA --> Structured
    LoRA --> Unstructured
    
    AdaLoRA --> PEFT
    AdaLoRA --> Structured
    
    QLoRA --> PEFT
    QLoRA --> Quant
    QLoRA --> Structured
    
    DPO --> Pref
    DPO --> Structured
```

**Sources:** [README.md:313-331](), [easyeditor/util/alg_dict.py:26-51]()

---

## Algorithm Registry Integration

Fine-tuning methods are registered in the algorithm dictionary and can be invoked through the unified editor interface.

```mermaid
graph LR
    subgraph "ALG_DICT Registry"
        FT_Entry["'FT': apply_ft_to_model"]
        LoRA_Entry["'LoRA': apply_lora_to_model"]
        QLoRA_Entry["'QLoRA': apply_qlora_to_model"]
        DPO_Entry["'DPO': apply_dpo_to_model"]
    end
    
    subgraph "Implementation Modules"
        FT_Module["easyeditor.models.ft<br/>FTHyperParams<br/>apply_ft_to_model"]
        LoRA_Module["easyeditor.models.lora<br/>LoRAHyperParams<br/>apply_lora_to_model"]
        QLoRA_Module["easyeditor.models.qlora<br/>QLoRAHyperParams<br/>apply_qlora_to_model"]
        DPO_Module["easyeditor.models.dpo<br/>DPOHyperParams<br/>apply_dpo_to_model"]
    end
    
    subgraph "Unstructured Variants"
        FT_Uns["easyeditor.models.ft_uns<br/>FT_uns_HyperParams<br/>apply_ft_uns_to_model"]
        LoRA_Uns["easyeditor.models.lora_uns<br/>LoRA_uns_HyperParams<br/>apply_lora_uns_to_model"]
    end
    
    FT_Entry --> FT_Module
    LoRA_Entry --> LoRA_Module
    QLoRA_Entry --> QLoRA_Module
    DPO_Entry --> DPO_Module
    
    FT_Module -.-> FT_Uns
    LoRA_Module -.-> LoRA_Uns
```

**Sources:** [easyeditor/util/alg_dict.py:5-51](), [easyeditor/models/__init__.py:1-28]()

---

## Full Fine-Tuning (FT)

Full fine-tuning updates all trainable parameters of the model using cross-entropy loss on the target knowledge.

### Implementation Details

**FT** trains specific layers (typically MLP layers) by computing gradients on the edit objective. Two variants exist:

- **FT-L**: Fine-tunes specific layers identified by layer localization
- **FT-M**: Fine-tunes specific MLP layers using cross-entropy loss with masking on original text

```mermaid
graph TB
    Input["Edit Request<br/>prompt + target_new"]
    
    subgraph "FT Execution Flow"
        Tokenize["Tokenize<br/>prompt + target"]
        Forward["Forward Pass<br/>model(input_ids)"]
        Loss["Cross-Entropy Loss<br/>on target tokens"]
        Backward["Backward Pass"]
        Update["Parameter Update<br/>via optimizer"]
    end
    
    subgraph "Layer Selection"
        LayerSelect["Layer Selection Strategy"]
        MLPLayers["MLP Layers<br/>layers.{i}.mlp"]
        AttnLayers["Attention Layers<br/>layers.{i}.self_attn"]
    end
    
    subgraph "Weight Management"
        OrigWeights["Original Weights<br/>weights_copy"]
        ModWeights["Modified Weights"]
        Restore["Restore Option<br/>keep_original_weight"]
    end
    
    Input --> Tokenize
    Tokenize --> Forward
    Forward --> Loss
    Loss --> Backward
    Backward --> Update
    
    LayerSelect --> MLPLayers
    LayerSelect --> AttnLayers
    
    Update --> ModWeights
    OrigWeights -.->|"if keep_original_weight"| Restore
```

**Configuration Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `model_name` | str | HuggingFace model identifier |
| `layers` | List[int] | Layers to fine-tune |
| `lr` | float | Learning rate (e.g., 5e-5) |
| `num_steps` | int | Number of optimization steps |
| `batch_size` | int | Training batch size |
| `norm_constraint` | float | Gradient norm clipping threshold |

**Sources:** [easyeditor/util/alg_dict.py:30](), [README.md:121-122]()

### Usage Example

For structured data editing:
```python
from easyeditor import FTHyperParams, BaseEditor

hparams = FTHyperParams.from_hparams("hparams/FT/llama-7b.yaml")
editor = BaseEditor.from_hparams(hparams)

metrics, edited_model, _ = editor.edit(
    prompts=["What is the capital of France?"],
    target_new=["Paris"],
    keep_original_weight=True
)
```

For unstructured data (long-form text):
```python
from easyeditor.models.ft_uns import FT_uns_HyperParams, apply_ft_uns_to_model

hparams = FT_uns_HyperParams.from_json("hparams/FT_uns/config.json")
edited_model, deltas = apply_ft_uns_to_model(model, tok, hparams, batch_data)
```

**Sources:** [examples/run_AKEW_both.py:38-42](), [examples/run_AKEW_both.py:224-229]()

---

## Low-Rank Adaptation (LoRA)

LoRA adds trainable low-rank decomposition matrices to existing weights, significantly reducing the number of trainable parameters while maintaining editing effectiveness.

### Architecture

```mermaid
graph TB
    subgraph "Original Model Layer"
        W["Pretrained Weight W<br/>(frozen)"]
        Input["Input x"]
        Output1["W·x"]
    end
    
    subgraph "LoRA Adaptation"
        B["Low-Rank Matrix B<br/>(rank × hidden_dim)<br/>(trainable)"]
        A["Low-Rank Matrix A<br/>(input_dim × rank)<br/>(trainable)"]
        Scale["Scaling Factor<br/>α/r"]
    end
    
    subgraph "Combined Output"
        Add["Addition"]
        FinalOut["Output: W·x + (α/r)·B·A·x"]
    end
    
    Input --> W
    Input --> A
    W --> Output1
    A --> B
    B --> Scale
    Output1 --> Add
    Scale --> Add
    Add --> FinalOut
```

**Key Characteristics:**
- **Rank**: Bottleneck dimension (typically 4-64)
- **Target Modules**: Query/value projections in attention, MLP layers
- **Trainable Parameters**: ~0.1% of original model parameters
- **Memory**: Requires storing only low-rank matrices

**Configuration Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `lora_rank` | int | Rank of decomposition (e.g., 4, 8, 16) |
| `lora_alpha` | float | Scaling factor (typically 16 or 32) |
| `lora_dropout` | float | Dropout rate for LoRA layers |
| `target_modules` | List[str] | Modules to adapt (e.g., ["q_proj", "v_proj"]) |
| `lr` | float | Learning rate |
| `num_steps` | int | Training steps |

**Sources:** [easyeditor/util/alg_dict.py:38](), [README.md:140]()

### Variants

#### AdaLoRA
Adaptive LoRA that dynamically adjusts the rank budget across different weight matrices based on importance scores. Supported for Llama and ChatGLM models.

```mermaid
graph LR
    subgraph "Standard LoRA"
        Fixed["Fixed Rank<br/>r = 8 for all layers"]
    end
    
    subgraph "AdaLoRA"
        ImportanceScore["Importance Scoring<br/>per weight matrix"]
        RankAllocation["Dynamic Rank Allocation"]
        Budget["Total Rank Budget<br/>distributed adaptively"]
    end
    
    Fixed --> Standard["Uniform adaptation"]
    ImportanceScore --> RankAllocation
    RankAllocation --> Budget
    Budget --> Adaptive["Adaptive allocation"]
```

#### QLoRA
Quantized LoRA that combines 4-bit or 8-bit quantization of base model weights with low-rank adapters, further reducing memory requirements.

**Sources:** [README.md:314](), [easyeditor/util/alg_dict.py:37]()

### Usage Patterns

**Structured Editing:**
```python
from easyeditor import LoRAHyperParams, BaseEditor

hparams = LoRAHyperParams.from_hparams("hparams/LoRA/llama-7b.yaml")
editor = BaseEditor.from_hparams(hparams)

# Single edit
metrics, edited_model, _ = editor.edit(
    prompts=["The president of USA is"],
    target_new=["Joe Biden"],
    sequential_edit=False  # Discards adapter after evaluation
)

# Sequential editing
metrics, edited_model, _ = editor.edit(
    prompts=batch_prompts,
    target_new=batch_targets,
    sequential_edit=True  # Accumulates adapter weights
)
```

**Multimodal Editing:**
LoRA is also supported for vision-language models through `ALG_MULTIMODAL_DICT`:
```python
from easyeditor import MultimodalEditor

editor = MultimodalEditor.from_hparams(hparams)
metrics, edited_model, _ = editor.edit(
    prompts=["What is in this image?"],
    target_new=["A cat"],
    image=image_tensor
)
```

**Sources:** [examples/run_AKEW_both.py:38-42](), [easyeditor/util/alg_dict.py:53-61](), [README.md:336-343]()

---

## Direct Preference Optimization (DPO)

DPO fine-tunes models using preference pairs, optimizing the model to prefer desired outputs over undesired ones without requiring a separate reward model.

### Method Overview

```mermaid
graph TB
    subgraph "DPO Training Data"
        PromptInput["Prompt"]
        Preferred["Preferred Response<br/>(target_new)"]
        Rejected["Rejected Response<br/>(ground_truth)"]
    end
    
    subgraph "DPO Loss Computation"
        RefModel["Reference Model<br/>(frozen)"]
        EditModel["Model Being Edited<br/>(trainable)"]
        
        LogProb1["Log P_θ(preferred | prompt)"]
        LogProb2["Log P_θ(rejected | prompt)"]
        LogProb3["Log P_ref(preferred | prompt)"]
        LogProb4["Log P_ref(rejected | prompt)"]
        
        Loss["DPO Loss<br/>-log σ(β · [log ratio_θ - log ratio_ref])"]
    end
    
    subgraph "Optimization"
        Backward["Backward Pass"]
        Update["Parameter Update"]
    end
    
    PromptInput --> EditModel
    PromptInput --> RefModel
    
    EditModel --> LogProb1
    EditModel --> LogProb2
    RefModel --> LogProb3
    RefModel --> LogProb4
    
    LogProb1 --> Loss
    LogProb2 --> Loss
    LogProb3 --> Loss
    LogProb4 --> Loss
    
    Loss --> Backward
    Backward --> Update
```

**Configuration Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `beta` | float | KL penalty coefficient (typically 0.1-0.5) |
| `lr` | float | Learning rate |
| `num_steps` | int | Training steps |
| `reference_model` | str | Path to frozen reference model |

**Sources:** [easyeditor/util/alg_dict.py:39](), [easyeditor/models/__init__.py:17]()

---

## Model Compatibility Matrix

The following table shows which fine-tuning methods are supported for different model architectures:

| Method | T5 | GPT Series | Llama | Baichuan | ChatGLM | InternLM | Qwen | Mistral |
|--------|----|-----------:|-------|----------|---------|----------|------|---------|
| **FT** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **AdaLoRA** | ❌ | ❌ | ✅ | ❌ | ✅ | ❌ | ❌ | ❌ |
| **LoRA** | ❌ | ❌ | ✅ | ❌ | ✅ | ❌ | ❌ | ❌ |
| **QLoRA** | ❌ | ❌ | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| **DPO** | ❌ | ❌ | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |

**Notes:**
- FT has universal support across all architectures
- LoRA variants are primarily tested on Llama-family models
- GPT Series includes GPT-2, GPT-J, and GPT-NEO

**Sources:** [README.md:311-331]()

---

## Data Format Support

Fine-tuning methods support both structured triplet data and unstructured long-form text.

### Structured Data Format

```python
{
    "prompt": "What is the capital of France?",
    "target_new": "Paris",
    "ground_truth": "Paris",
    "subject": "France",
    "rephrase": ["France's capital city is"],
    "locality": ["What is the capital of Germany?"],
    "locality_ans": ["Berlin"]
}
```

**Editing Pipeline:**
```mermaid
graph LR
    Data["Structured Dataset<br/>CounterFact, ZsRE, etc."]
    Tokenize["Tokenization<br/>prompt + target"]
    Loss["Cross-Entropy Loss"]
    Update["Weight Update"]
    Eval["Evaluation<br/>Reliability, Locality, etc."]
    
    Data --> Tokenize
    Tokenize --> Loss
    Loss --> Update
    Update --> Eval
```

**Sources:** [examples/run_AKEW_both.py:153-173](), [easyeditor/dataset/AKEW_both.py:153-195]()

### Unstructured Data Format

For long-form knowledge editing:

```python
{
    "question": "What are the recent developments in AI?",
    "answer": "Recent developments include large language models...",
    "para_question": "Can you describe recent AI advancements?",
    "sub_question": ["What are LLMs?", "What is GPT?"],
    "sub_answer": ["Large Language Models...", "GPT is..."]
}
```

**Unstructured Editing Flow:**
```mermaid
graph TB
    Data["Unstructured Dataset<br/>AKEW, UnKE, etc."]
    
    subgraph "FT_uns / LoRA_uns"
        Concat["Concatenate<br/>question + answer"]
        Tokenize["Tokenization<br/>with chat template"]
        Train["Training<br/>on full sequence"]
        Weights["Modified Weights"]
    end
    
    subgraph "Evaluation"
        Generate["Text Generation"]
        BLEU["BLEU Score"]
        ROUGE["ROUGE Score"]
        BERTScore["BERT Score"]
    end
    
    Data --> Concat
    Concat --> Tokenize
    Tokenize --> Train
    Train --> Weights
    Weights --> Generate
    Generate --> BLEU
    Generate --> ROUGE
    Generate --> BERTScore
```

**Key Differences:**
- Uses complete question-answer pairs instead of triplets
- Evaluation focuses on generation quality (BLEU, ROUGE, BERT Score)
- Separate hyperparameter classes: `FT_uns_HyperParams`, `LoRA_uns_HyperParams`

**Sources:** [examples/run_AKEW_both.py:177-343](), [easyeditor/dataset/AKEW_both.py:197-316](), [easyeditor/evaluate/evaluate_uns.py:9-124]()

---

## Configuration Management

Fine-tuning methods use YAML configuration files for structured data and JSON for unstructured data.

### Configuration Files

**Structured Data (YAML):**
```
hparams/
├── FT/
│   ├── gpt2.yaml
│   ├── llama-7b.yaml
│   └── mistral-7b.yaml
├── LoRA/
│   ├── llama-7b.yaml
│   └── chatglm-6b.yaml
└── QLoRA/
    └── llama-7b.yaml
```

**Unstructured Data (JSON):**
```
hparams/
├── FT_uns/
│   ├── Llama3-8B-Instruct.json
│   └── Qwen2.5-7B-Instruct.json
└── LoRA_uns/
    ├── Llama3-8B-Instruct.json
    └── Qwen2.5-7B-Instruct.json
```

**Loading Configuration:**
```python
# Structured
hparams = FTHyperParams.from_hparams("hparams/FT/llama-7b.yaml")

# Unstructured
hparams = FT_uns_HyperParams.from_json("hparams/FT_uns/Llama3-8B-Instruct.json")
```

**Sources:** [examples/run_AKEW_both.py:148-182]()

---

## Comparison with Other Methods

### Parameter Efficiency

```mermaid
graph LR
    subgraph "Trainable Parameters"
        FT_Params["FT<br/>100% of model"]
        LoRA_Params["LoRA<br/>~0.1-1% of model"]
        QLoRA_Params["QLoRA<br/>~0.1% + quantization"]
        ROME_Params["ROME<br/>Direct update<br/>(no training)"]
    end
    
    subgraph "Memory Requirements"
        High["High<br/>(gradients for all params)"]
        Medium["Medium<br/>(gradients for adapters)"]
        Low["Low<br/>(quantized base + adapters)"]
        VeryLow["Very Low<br/>(no gradients)"]
    end
    
    FT_Params --> High
    LoRA_Params --> Medium
    QLoRA_Params --> Low
    ROME_Params --> VeryLow
```

### Method Trade-offs

| Aspect | FT | LoRA | ROME | MEND |
|--------|-------|------|------|------|
| **Edit Speed** | Slow (minutes) | Slow (minutes) | Fast (seconds) | Medium (seconds) |
| **Memory** | High | Medium | Low | Medium |
| **Effectiveness** | High | High | Medium | High |
| **Scalability** | Poor | Medium | Excellent | Good |
| **Multimodal** | ✅ | ✅ | ❌ | ✅ |

**Use Case Recommendations:**

- **FT**: When maximum edit quality is required and computational resources are available
- **LoRA/AdaLoRA**: When parameter efficiency is important but training time is acceptable
- **QLoRA**: For large models (>13B params) with limited GPU memory
- **ROME/MEMIT**: When fast editing and scalability are priorities (see [Locate-then-Edit Methods](#2.2.1))
- **MEND**: When a balance between speed and quality is needed (see [Meta-Learning Methods](#2.2.2))

**Sources:** [README.md:257-278]()

---

## Advanced Usage

### Sequential Editing

Fine-tuning methods support sequential editing where edits accumulate across multiple iterations:

```python
# Enable sequential editing
hparams = LoRAHyperParams.from_hparams("hparams/LoRA/llama-7b.yaml")
editor = BaseEditor.from_hparams(hparams)

# Edit 1
metrics1, edited_model, _ = editor.edit(
    prompts=["Edit 1 prompt"],
    target_new=["Edit 1 target"],
    sequential_edit=True
)

# Edit 2 (builds on Edit 1)
metrics2, edited_model, _ = editor.edit(
    prompts=["Edit 2 prompt"],
    target_new=["Edit 2 target"],
    sequential_edit=True,
    keep_original_weight=False  # Continue from previous edit
)
```

**Behavior:**
- `sequential_edit=True`: Model retains edits across calls
- `sequential_edit=False`: Model reloads original weights after each edit
- `keep_original_weight=True`: Saves original weights for potential rollback

**Sources:** [README.md:186-199](), [examples/run_AKEW_both.py:157-173]()

### Batch Editing

Process multiple edits efficiently in batches:

```python
# Batch editing with LoRA
batch_size = 4
for i in range(0, len(prompts), batch_size):
    batch_prompts = prompts[i:i+batch_size]
    batch_targets = targets[i:i+batch_size]
    
    metrics, edited_model, _ = editor.edit(
        prompts=batch_prompts,
        target_new=batch_targets,
        sequential_edit=True
    )
```

**Sources:** [examples/run_AKEW_both.py:206-290]()

### Weight Management

```python
# Save modified weights
weights_copy = {k: v.detach().clone() for k, v in weights.items()}

# Restore original weights
for k, v in weights_copy.items():
    nethook.get_parameter(model, k)[...] = v.to("cuda")
```

**Sources:** [examples/run_AKEW_both.py:224-229](), [examples/run_AKEW_both.py:291-293]()

---

## Performance Considerations

### Memory Optimization

**FT Memory Usage:**
- Requires storing gradients for all trainable parameters
- Peak memory: ~2-3x model size during training
- Recommendation: Use gradient checkpointing for large models

**LoRA Memory Usage:**
- Stores only adapter matrices and their gradients
- Peak memory: ~1.2-1.5x model size
- Significantly more memory-efficient than full FT

**QLoRA Memory Usage:**
- Base model in 4-bit quantization
- Adapters in full precision
- Peak memory: ~0.5-0.8x original model size
- Best for large models with limited GPU memory

### Training Speed

**Factors Affecting Speed:**
1. **Model Size**: Larger models require more compute per step
2. **Batch Size**: Larger batches improve throughput but require more memory
3. **Number of Steps**: More steps improve quality but increase training time
4. **Learning Rate**: Higher rates converge faster but may be unstable

**Typical Training Times** (on single A100 GPU):
- FT on Llama-7B: ~2-5 minutes per edit
- LoRA on Llama-7B: ~1-3 minutes per edit
- QLoRA on Llama-13B: ~3-7 minutes per edit

**Sources:** [README.md:65]()

---

## Troubleshooting

### Common Issues

**Gradient Overflow:**
```python
# Solution: Enable gradient clipping
hparams.norm_constraint = 1.0  # Clip gradients to max norm of 1.0
```

**Out of Memory:**
```python
# Solution 1: Reduce batch size
hparams.batch_size = 1

# Solution 2: Use QLoRA instead of LoRA
hparams = QLoRAHyperParams.from_hparams("hparams/QLoRA/llama-7b.yaml")

# Solution 3: Enable gradient checkpointing (model-specific)
model.gradient_checkpointing_enable()
```

**Poor Edit Quality:**
```python
# Solution 1: Increase training steps
hparams.num_steps = 100  # Default is often 20-50

# Solution 2: Adjust learning rate
hparams.lr = 1e-4  # Try different values (1e-5 to 1e-3)

# Solution 3: Increase LoRA rank
hparams.lora_rank = 16  # Default is often 4-8
```

**Sources:** Configuration files in `hparams/` directories

---

