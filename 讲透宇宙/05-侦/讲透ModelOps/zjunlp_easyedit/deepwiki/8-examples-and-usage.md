<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/easyedit · page 8 Examples and Usage · fetched 2026-11-28 -->

# Examples and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyeditor/editors/utils.py](easyeditor/editors/utils.py)
- [easyeditor/models/rome/layer_stats.py](easyeditor/models/rome/layer_stats.py)
- [easyeditor/models/rome/repr_tools.py](easyeditor/models/rome/repr_tools.py)
- [easyeditor/models/wise/WISE.py](easyeditor/models/wise/WISE.py)
- [easyeditor/models/wise/utils.py](easyeditor/models/wise/utils.py)
- [easyeditor/models/wise/wise_hparams.py](easyeditor/models/wise/wise_hparams.py)
- [easyeditor/models/wise/wise_main.py](easyeditor/models/wise/wise_main.py)
- [easyeditor/util/alg_train_dict.py](easyeditor/util/alg_train_dict.py)
- [easyeditor/util/generate.py](easyeditor/util/generate.py)
- [easyeditor/util/globals.py](easyeditor/util/globals.py)
- [examples/README.md](examples/README.md)
- [examples/run_wise_editing.py](examples/run_wise_editing.py)
- [examples/run_wise_editing.sh](examples/run_wise_editing.sh)
- [examples/run_zsre_llama2.py](examples/run_zsre_llama2.py)
- [hparams/MEMIT/mistral-7b.yaml](hparams/MEMIT/mistral-7b.yaml)
- [hparams/WISE/gpt-j-6B.yaml](hparams/WISE/gpt-j-6B.yaml)
- [hparams/WISE/gpt2-xl.yaml](hparams/WISE/gpt2-xl.yaml)
- [hparams/WISE/llama-7b.yaml](hparams/WISE/llama-7b.yaml)

</details>



This document provides practical examples and usage guidelines for the EasyEdit framework. It demonstrates how to use various knowledge editing methods, work with different datasets, and evaluate editing quality. For information about the architecture and core components, see [Architecture](#2).

## Editing Workflow Overview

The knowledge editing process in EasyEdit follows a consistent workflow regardless of the specific editing method:

```mermaid
flowchart TD
    A["Prepare Edit Requests"] --> B["Initialize Editor"]
    B --> C["Apply Edits"]
    C --> D["Evaluate Results"]
    
    A1["Define prompts and target_new"] --> A
    A2["Optional: rephrase_prompts, locality_inputs"] --> A
    
    B1["Select editing method\n(ROME, MEMIT, WISE, etc.)"] --> B
    B2["Configure hyperparameters"] --> B
    
    C1["Single edit"] --> C
    C2["Batch edit"] --> C
    C3["Sequential edit"] --> C
    
    D1["Reliability: edit success"] --> D
    D2["Locality: preservation of other knowledge"] --> D
    D3["Portability: generalization to rephrased queries"] --> D
```

Sources: [examples/run_zsre_llama2.py:84-94](), [easyeditor/editors/utils.py:56-164]()

## Basic Usage: Editing LLaMA 2 with Various Methods

The `run_zsre_llama2.py` script demonstrates how to edit LLaMA 2 using different editing methods on the ZsRE dataset:

```mermaid
graph TD
    subgraph "EasyEdit Framework"
        BaseEditor["BaseEditor.from_hparams()"]
        edit["editor.edit()"]
        metrics["Evaluation Metrics"]
    end
    
    subgraph "Knowledge Editing Methods"
        ROME["ROMEHyperParams"]
        MEMIT["MEMITHyperParams"]
        FT["FTHyperParams"]
        KN["KNHyperParams"]
        IKE["IKEHyperParams"]
        LoRA["LoRAHyperParams"]
        WISE["WISEHyperParams"]
    end
    
    data["ZsRE Dataset"] --> input
    input["prompts, target_new, subject"] --> edit
    
    ROME --> BaseEditor
    MEMIT --> BaseEditor
    FT --> BaseEditor
    KN --> BaseEditor
    IKE --> BaseEditor
    LoRA --> BaseEditor
    WISE --> BaseEditor
    
    BaseEditor --> edit
    edit --> metrics
    edit --> edited_model["Edited Model"]
```

Sources: [examples/run_zsre_llama2.py:16-96]()

### Command Line Usage

To run an edit on LLaMA 2 using one of the supported editing methods:

```bash
python run_zsre_llama2.py \
    --editing_method=ROME \
    --hparams_dir=../hparams/ROME/llama-7b \
    --data_dir=./data
```

Key parameters:
- `editing_method`: Editing algorithm (ROME, MEMIT, FT, KN, IKE, LoRA)
- `hparams_dir`: Directory containing hyperparameters for the selected method
- `data_dir`: Path to dataset directory
- `ds_size`: Optional parameter to limit dataset size for testing
- `metrics_save_dir`: Directory to save evaluation metrics

Sources: [examples/run_zsre_llama2.py:23-29](), [examples/README.md:83-89]()

### Examples for Different Editing Methods

Each editing method has its own approach to modifying the model's knowledge. Below are examples for the main methods:

#### ROME (Rank-One Model Editing)

```python
from easyeditor import BaseEditor, ROMEHyperParams

# Load hyperparameters
hparams = ROMEHyperParams.from_hparams("../hparams/ROME/llama-7b")

# Initialize editor and apply edit
editor = BaseEditor.from_hparams(hparams)
metrics, edited_model, _ = editor.edit(
    prompts=prompts,
    target_new=target_new,
    subject=subject
)
```

ROME directly modifies the model weights using a rank-one update to change specific factual associations.

Sources: [examples/README.md:82-88]()

#### MEMIT (Multi-layer Editing by Modifying Internal Transformer weights)

```python
from easyeditor import BaseEditor, MEMITHyperParams

# Load hyperparameters
hparams = MEMITHyperParams.from_hparams("../hparams/MEMIT/llama-7b")

editor = BaseEditor.from_hparams(hparams)
metrics, edited_model, _ = editor.edit(
    prompts=prompts,
    target_new=target_new,
    subject=subject
)
```

MEMIT requires pre-computed statistical data about the model's activations. These statistics need to be stored in the data directory at:
```
data/stats/._hugging_cache_llama-2-7b/wikipedia_stats/model.layers.{layer_num}.mlp.down_proj_float32_mom2_100000.npz
```

Sources: [examples/README.md:96-103](), [examples/README.md:104-122](), [easyeditor/models/rome/layer_stats.py:77-198]()

#### IKE (In-Context Knowledge Editing)

IKE requires additional setup with a sentence transformer model to encode editing facts:

```python
from easyeditor import BaseEditor, IKEHyperParams
from easyeditor.models.ike import encode_ike_facts
from sentence_transformers import SentenceTransformer
from easyeditor import ZsreDataset

# Load hyperparameters
hparams = IKEHyperParams.from_hparams("../hparams/IKE/llama-7b")

# Prepare sentence transformer and training dataset
train_data_path = "./data/zsre_mend_train_10000.json"
train_ds = ZsreDataset(train_data_path)
sentence_model = SentenceTransformer(hparams.sentence_model_name).to(f'cuda:{hparams.device}')
encode_ike_facts(sentence_model, train_ds, hparams)

# Initialize editor with the encoded facts
editor = BaseEditor.from_hparams(hparams)
metrics, edited_model, _ = editor.edit(
    prompts=prompts,
    target_new=target_new,
    subject=subject,
    train_ds=train_ds
)
```

Sources: [examples/run_zsre_llama2.py:75-83]()

#### Other Methods

The framework also supports FT (Fine-Tuning), KN (Knowledge Neurons), and LoRA (Low-Rank Adaptation) methods. Each method is initialized and used with the same pattern, but with different hyperparameters:

```python
from easyeditor import BaseEditor, MethodHyperParams

hparams = MethodHyperParams.from_hparams("../hparams/METHOD/llama-7b")
editor = BaseEditor.from_hparams(hparams)
metrics, edited_model, _ = editor.edit(
    prompts=prompts,
    target_new=target_new,
    subject=subject
)
```

Sources: [examples/README.md:124-139](), [examples/README.md:141-156]()

## Advanced Usage: WISE Method

WISE (Weight-based Iterative Sparse Editing) is designed for continuous model editing across multiple sessions:

```mermaid
graph TD
    subgraph "WISE Editing Process"
        init["Initialize WISE Editor"] --> edit["Apply Edit to Model"]
        edit --> eval["Evaluate Edit Quality"]
        eval --> save["Save Editor State"]
        save --> next["Apply Next Edit"]
        next --> eval
        
        save -.-> load["Load Editor in New Session"]
        load --> continue["Continue Editing"]
    end
    
    hyperparams["WISE Hyperparameters:\n- mask_ratio\n- edit_lr\n- act_margin\n- merge_freq"] --> init
    
    edit --> neurons["Modify Selected Weights\nBased on Weight Mask"]
    neurons --> merge["Periodically Merge\nEdited Weights"]
    
    edit_data["Edit Requests:\n- prompts\n- target_new\n- subject"] --> edit
```

Sources: [easyeditor/models/wise/WISE.py:44-162](), [easyeditor/models/wise/wise_main.py:8-39]()

### Running WISE Editing

To run WISE editing:

```bash
python run_wise_editing.py \
  --editing_method=WISE \
  --hparams_dir=../hparams/WISE/llama-7b.yaml \
  --data_dir=../data/wise \
  --ds_size=10 \
  --data_type=ZsRE \
  --sequential_edit
```

Key hyperparameters for WISE editing:
- `mask_ratio`: Proportion of weights to update (e.g., 0.2)
- `edit_lr`: Learning rate for weight updates
- `n_iter`: Number of iterations for each edit
- `act_margin`: Activation margin parameters [alpha, beta, gamma]
- `save_freq`: Frequency for saving weights
- `merge_freq`: Frequency for merging edited weights
- `inner_params`: Layer to modify (e.g., "model.layers[27].mlp.down_proj.weight")

Sources: [examples/run_wise_editing.sh:1-7](), [hparams/WISE/llama-7b.yaml:1-34]()

### Saving and Loading WISE State

WISE supports saving and loading the editor state to continue editing across sessions:

```python
# Save WISE editor state
editor.alg.save("wise_checkpoint/wise.pt")

# Load WISE editor state in a new session
editor = BaseEditor.from_hparams(hparams)
editor.alg.load("wise_checkpoint/wise.pt")
```

Sources: [easyeditor/models/wise/WISE.py:305-331](), [easyeditor/models/wise/WISE.py:332-358](), [easyeditor/models/wise/wise_main.py:21-26]()

## Dataset Preparation and Usage

EasyEdit works with structured datasets containing edit requests and evaluation data:

### Dataset Structure

The main datasets used in EasyEdit examples:

| Dataset | Purpose | Key Files |
|---------|---------|-----------|
| ZsRE | Question-answering edits | zsre_mend_eval.json, zsre_mend_train.json |
| Counterfact | Entity-based factual edits | counterfact-edit.json, counterfact-train.json |
| Locality | Testing edit locality | counterfact_distracting_neighbor.json, counterfact_other_attribution.json |
| Portability | Testing edit generalization | zsre_inverse_relation.json, zsre_subject_replace.json |

Example ZsRE edit request format:

```json
{
  "src": "Where was X born?",
  "alt": "Y",             // Target new answer
  "rephrase": "What is X's birthplace?",  // Rephrased question
  "loc": "What is X known for?",          // Locality test question
  "loc_ans": "X is known for Z",          // Locality test answer
  "subject": "X",                         // Subject entity
  "portability": {
    "New Question": "When was X born?",   // Related question
    "New Answer": "X was born in 19XX"    // Related answer
  }
}
```

Sources: [examples/README.md:20-63](), [examples/run_zsre_llama2.py:48-72]()

### Creating Edit Requests

Edit requests are prepared using the `_prepare_requests` function, which formats input data for the editor:

```python
requests = _prepare_requests(
    prompts=prompts,                     # Original prompts
    target_new=target_new,               # New target answers
    ground_truth=ground_truth,           # Original answers
    rephrase_prompts=rephrase_prompts,   # Rephrased prompts for evaluation
    locality_inputs=locality_inputs,     # Data for locality evaluation
    portability_inputs=portability_inputs # Data for portability evaluation
)
```

Sources: [easyeditor/editors/utils.py:57-164]()

## Evaluation Metrics

EasyEdit provides comprehensive metrics to evaluate edit quality:

```mermaid
graph TD
    subgraph "Evaluation Metrics"
        reliability["Reliability:\nEdit Success Rate"]
        locality["Locality:\nPreservation of Other Knowledge"]
        portability["Portability:\nGeneralization to Related Queries"]
    end
    
    reliability --> r1["rewrite_acc: % of successful edits"]
    reliability --> r2["rewrite_ppl: Perplexity on edited facts"]
    
    locality --> l1["neighborhood: Related unedited facts"]
    locality --> l2["distracting_neighbor: Facts with similar structure"]
    locality --> l3["other_attribution: Other contexts"]
    
    portability --> p1["rephrase_acc: Different phrasings"]
    portability --> p2["one_hop: Related questions"]
    portability --> p3["inverse_relation: Inverse relationships"]
    
    edit["Editing Process"] --> metrics["Collect Metrics"]
    metrics --> pre["Pre-edit Performance"]
    metrics --> post["Post-edit Performance"]
    
    pre --> summary["Summary Statistics"]
    post --> summary
    summary --> output["Results JSON File"]
```

Sources: [easyeditor/editors/utils.py:28-56]()

### Using Custom Evaluation Metrics

You can specify custom evaluation metrics:

```python
editor = BaseEditor.from_hparams(hparams)
metrics, edited_model, _ = editor.edit(
    prompts=prompts,
    target_new=target_new,
    subject=subject,
    eval_metric="token em"  # Options: "token em", "ppl", "ood_ppl"
)
```

Sources: [examples/run_wise_editing.py:110-126]()

## Advanced Techniques

### Sequential Editing

To perform sequential edits, maintaining changes between edits:

```python
editor = BaseEditor.from_hparams(hparams)
metrics, edited_model, _ = editor.edit(
    prompts=prompts,
    target_new=target_new,
    subject=subject,
    sequential_edit=True,  # Enable sequential editing
    keep_original_weight=False  # Don't revert to original weights
)
```

Sources: [examples/run_wise_editing.py:27-126]()

### Text Generation with Edited Models

The framework provides utilities for generating text with edited models:

```python
from easyeditor.util.generate import generate_fast

generated_text = generate_fast(
    model=edited_model,
    tok=tokenizer,
    prompts=["What is the capital of France?"],
    n_gen_per_prompt=1,
    top_k=5,
    max_out_len=100
)
```

Sources: [easyeditor/util/generate.py:77-175]()

## Summary

This document demonstrated how to use EasyEdit to modify knowledge in large language models using different editing methods. Key points:

1. EasyEdit provides a standardized interface via `BaseEditor` for multiple editing methods
2. Each method has specific requirements and hyperparameters
3. The framework includes tools for evaluation and sequential editing
4. Methods like WISE support continuous editing across sessions

For more information about the internal architecture, see [Base Editing System](#2.1) and [Knowledge Editing Methods](#2.2).