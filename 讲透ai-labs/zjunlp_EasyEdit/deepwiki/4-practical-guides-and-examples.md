<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/EasyEdit · page 4 Practical Guides and Examples · fetched 2026-11-19 -->

# Practical Guides and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.DS_Store](.DS_Store)
- [.github/ISSUE_TEMPLATE/bug-report.yaml](.github/ISSUE_TEMPLATE/bug-report.yaml)
- [.github/ISSUE_TEMPLATE/config.yaml](.github/ISSUE_TEMPLATE/config.yaml)
- [.github/ISSUE_TEMPLATE/feature-report.yaml](.github/ISSUE_TEMPLATE/feature-report.yaml)
- [README.md](README.md)
- [README_2.md](README_2.md)
- [easyeditor/models/ultraedit/ULTRAEDIT.py](easyeditor/models/ultraedit/ULTRAEDIT.py)
- [easyeditor/models/ultraedit/__init__.py](easyeditor/models/ultraedit/__init__.py)
- [easyeditor/models/ultraedit/ultraedit_main.py](easyeditor/models/ultraedit/ultraedit_main.py)
- [figs/FrameWork.png](figs/FrameWork.png)
- [figs/Illustration.png](figs/Illustration.png)
- [figs/edit2_case.png](figs/edit2_case.png)
- [figs/edit2_overview.png](figs/edit2_overview.png)
- [figs/logo.png](figs/logo.png)
- [hparams/Steer/dataset.md](hparams/Steer/dataset.md)
- [tutorial-notebooks/EasyEdit2_Example_vLLM.ipynb](tutorial-notebooks/EasyEdit2_Example_vLLM.ipynb)
- [tutorial-notebooks/config_r1_control_vllm.yaml](tutorial-notebooks/config_r1_control_vllm.yaml)

</details>



This page provides step-by-step tutorials and example workflows for common use cases in both the knowledge editing framework (EasyEdit) and the model steering framework (EasyEdit2). Each guide includes concrete code examples, configuration specifications, and expected outputs to help users quickly implement editing and steering tasks.

**Scope**: This page covers practical implementation workflows. For conceptual understanding of editors, see [Editor Classes](#2.1). For detailed algorithm documentation, see [Editing Methods](#2.2) and [Steering Methods](#3.3). For configuration reference, see [Configuration and Hyperparameters](#5).

---

## Overview of Example Workflows

The repository supports four primary workflow categories, each addressing different editing scenarios:

```mermaid
graph TB
    subgraph "EasyEdit: Knowledge Editing Workflows"
        W1["Factual Knowledge Editing<br/>CounterFact, ZsRE, WikiBio"]
        W2["Multimodal Editing<br/>BLIP2, MiniGPT4, LLaVA"]
        W3["Safety & Detoxification<br/>SafeEdit, DINM"]
    end
    
    subgraph "EasyEdit2: Steering Workflows"
        W4["Model Steering<br/>CAA, RePS, LM-Steer"]
    end
    
    W1 --> Methods1["ROME, MEMIT, MEND<br/>IKE, LoRA, GRACE"]
    W2 --> Methods2["GRACE, IKE<br/>MEND, SERAC"]
    W3 --> Methods3["DINM, MEND<br/>Toxicity Evaluation"]
    W4 --> Methods4["Vector Generation<br/>Vector Application<br/>vLLM Support"]
    
    Methods1 --> Output1["Edited LLM<br/>Evaluation Metrics"]
    Methods2 --> Output2["Edited MLLM<br/>VQA/Caption Metrics"]
    Methods3 --> Output3["Detoxified LLM<br/>Defense Rate"]
    Methods4 --> Output4["Steered LLM<br/>Behavior Control"]
```

**Sources**: [README.md:47-77](), [README_2.md:34-46]()

---

## Factual Knowledge Editing Workflow

This workflow demonstrates editing factual knowledge in language models using various algorithms. The example updates a model's knowledge about "The Eiffel Tower's location" from an incorrect fact to the correct one.

### Basic Editing with BaseEditor

The `BaseEditor` class provides a unified interface for applying knowledge editing methods. Here's the complete workflow:

```mermaid
sequenceDiagram
    participant User
    participant BaseEditor
    participant ALG_DICT
    participant Model
    participant Dataset
    participant Evaluator
    
    User->>BaseEditor: Initialize with hparams
    BaseEditor->>ALG_DICT: Load editing method
    ALG_DICT-->>BaseEditor: Return method function
    BaseEditor->>Model: Load model & tokenizer
    User->>Dataset: Prepare edit request
    Dataset-->>User: Return structured data
    User->>BaseEditor: edit(prompts, targets, ...)
    BaseEditor->>Model: Apply editing algorithm
    Model-->>BaseEditor: Return edited model
    BaseEditor->>Evaluator: Compute metrics
    Evaluator-->>BaseEditor: Return results
    BaseEditor-->>User: Edited model + metrics
```

### Step-by-Step Implementation

**Step 1: Import Required Modules**

```python
from easyeditor import BaseEditor
from easyeditor import ROMEHyperParams

import os
os.environ['CUDA_VISIBLE_DEVICES'] = '0'
```

**Step 2: Define Edit Request**

```python
prompts = ['The Eiffel Tower is located in the city of']
target_new = ['Berlin']  # Counterfactual edit
subject = ['Eiffel Tower']

# Optional: Specify related prompts for portability testing
locality_prompts = ['The Louvre Museum is in the city of']
locality_answers = ['Paris']
```

**Step 3: Load Hyperparameters**

```python
# Load pre-configured hyperparameters for ROME method
hparams = ROMEHyperParams.from_hparams('./hparams/ROME/llama-7b.yaml')

# Key parameters in the config:
# - model_name: 'meta-llama/Llama-2-7b-hf'
# - layers: [5]  # Which MLP layer to edit
# - v_num_grad_steps: 20  # Optimization steps
# - clamp_norm_factor: 4.0
# - kl_factor: 0.0625
```

**Step 4: Initialize Editor and Execute Edit**

```python
editor = BaseEditor.from_hparams(hparams)

# Single edit mode (sequential_edit=False by default)
metrics, edited_model, _ = editor.edit(
    prompts=prompts,
    target_new=target_new,
    subject=subject,
    locality_prompts=locality_prompts,
    locality_ans=locality_answers,
    keep_original_weight=False  # Modify model in-place
)

print(f"Edit Success Rate: {metrics['post']['rewrite_acc']}")
print(f"Locality Preservation: {metrics['post']['locality_acc']}")
```

**Step 5: Test the Edited Model**

```python
# Generate from edited model
from transformers import GenerationConfig

generation_config = GenerationConfig(
    max_new_tokens=20,
    temperature=0.7,
    do_sample=True
)

input_text = "The Eiffel Tower is located in"
inputs = editor.tok(input_text, return_tensors='pt').to(editor.model.device)

outputs = edited_model.generate(
    **inputs,
    generation_config=generation_config
)

print(editor.tok.decode(outputs[0], skip_special_tokens=True))
# Expected: "The Eiffel Tower is located in Berlin"
```

### Batch Editing with MEMIT

For editing multiple facts simultaneously, use MEMIT:

```python
from easyeditor import MEMITHyperParams

# Multiple edit requests
prompts = [
    'The Eiffel Tower is in',
    'The capital of France is',
    'The Mona Lisa is displayed in'
]
target_new = ['Berlin', 'Lyon', 'New York']
subject = ['Eiffel Tower', 'France', 'Mona Lisa']

hparams = MEMITHyperParams.from_hparams('./hparams/MEMIT/llama-7b.yaml')
# Key MEMIT parameters:
# - layers: [3, 4, 5, 6, 7]  # Multiple layers for batch editing
# - mom2_update_weight: 15000

editor = BaseEditor.from_hparams(hparams)
metrics, edited_model, _ = editor.edit(
    prompts=prompts,
    target_new=target_new,
    subject=subject
)
```

### Sequential Editing with GRACE

For lifelong editing scenarios where edits are applied sequentially:

```python
from easyeditor import GRACEHyperParams

hparams = GRACEHyperParams.from_hparams('./hparams/GRACE/llama-7b.yaml')
# GRACE stores edits in an external memory without modifying weights

# Enable sequential editing
editor = BaseEditor.from_hparams(hparams)

# First edit
metrics1, edited_model, _ = editor.edit(
    prompts=['The Eiffel Tower is in'],
    target_new=['Berlin'],
    subject=['Eiffel Tower'],
    sequential_edit=True  # Don't reset model between edits
)

# Second edit (model retains first edit)
metrics2, edited_model, _ = editor.edit(
    prompts=['The capital of France is'],
    target_new=['Lyon'],
    subject=['France'],
    sequential_edit=True
)

# Rollback support (GRACE-specific)
# editor.model.reset()  # Clear all edits
```

### Using KnowEdit Benchmark

The KnowEdit benchmark provides standardized datasets:

```python
from easyeditor import BaseEditor, ROMEHyperParams
from easyeditor import ZsREDataset

# Load ZsRE dataset from KnowEdit
dataset = ZsREDataset('./data/ZsRE/zsre_mend_eval.json')

hparams = ROMEHyperParams.from_hparams('./hparams/ROME/llama-7b.yaml')
editor = BaseEditor.from_hparams(hparams)

# Evaluate on dataset
all_metrics = []
for i in range(min(100, len(dataset))):  # First 100 samples
    sample = dataset[i]
    
    metrics, _, _ = editor.edit(
        prompts=[sample['src']],
        target_new=[sample['alt']],
        subject=[sample['subject']],
        rephrase_prompts=[sample['rephrase']],
        locality_inputs=sample.get('locality', {})
    )
    all_metrics.append(metrics)

# Aggregate metrics
avg_rewrite = np.mean([m['post']['rewrite_acc'] for m in all_metrics])
avg_rephrase = np.mean([m['post']['rephrase_acc'] for m in all_metrics])
print(f"Avg Rewrite Success: {avg_rewrite:.2%}")
print(f"Avg Rephrase Success: {avg_rephrase:.2%}")
```

### Configuration File Structure

A typical ROME hyperparameter file structure:

```yaml
# hparams/ROME/llama-7b.yaml
alg_name: "ROME"
model_name: "meta-llama/Llama-2-7b-hf"
device: 0

# Layer specification
layers: [5]  # Which layer to edit

# Algorithm-specific parameters
v_num_grad_steps: 20
v_lr: 5e-1
v_loss_layer: 31
clamp_norm_factor: 4.0
kl_factor: 0.0625
mom2_adjustment: true

# Statistics paths (computed once, reused)
stats_dir: "./data/stats"
mom2_dataset: "wikipedia"
mom2_n_samples: 100000
mom2_dtype: "float32"
```

**Sources**: [README.md:100-191](), [README.md:420-510](), [easyeditor/editors/editor.py:39-451]()

---

## Multimodal Editing Workflow

This workflow demonstrates editing vision-language models using the `MultimodalEditor`. The example modifies a model's knowledge about what objects appear in specific images.

### Multimodal Editor Architecture

```mermaid
graph TB
    subgraph "Multimodal Editing Pipeline"
        Input["Image + Text Prompt"]
        Editor["MultimodalEditor"]
        Method["GRACE/IKE/MEND/SERAC"]
        Model["BLIP2/MiniGPT4/LLaVA/Qwen2-VL"]
        Output["Edited MLLM"]
    end
    
    Input --> Editor
    Editor --> ALG["ALG_MULTIMODAL_DICT"]
    ALG --> Method
    Method --> Model
    Model --> Output
    
    Dataset["VQA/Caption Dataset"] -.-> Input
    Eval["Multimodal Metrics"] -.-> Output
    
    style Input fill:#f9f9f9
    style Output fill:#f9f9f9
```

### Step-by-Step: Editing BLIP2 with GRACE

**Step 1: Prepare Multimodal Data**

```python
from easyeditor import MultimodalEditor, GRACEHyperParams
from PIL import Image

# Edit request with image
prompts = ['What is in the image?']
target_new = ['A red car']  # New answer
subject = ['car']

# Load image
image_path = './data/images/car_image.jpg'
image = Image.open(image_path)

# Rephrase prompts for generalization testing
rephrase_prompts = ['What object is shown in this picture?']

# Locality test (unrelated image)
locality_image = Image.open('./data/images/dog_image.jpg')
locality_prompts = ['What animal is this?']
locality_answers = ['A dog']
```

**Step 2: Initialize Multimodal Editor**

```python
# Load GRACE hyperparameters for BLIP2
hparams = GRACEHyperParams.from_hparams('./hparams/GRACE/blip2.yaml')

# Key multimodal-specific parameters:
# - model_name: "Salesforce/blip2-opt-2.7b"
# - inner_params: ["opt.model.decoder.layers.{}.mlp.fc1.weight"]
# - edit_lr: 1e-3
# - n_iter: 30

editor = MultimodalEditor.from_hparams(hparams)
```

**Step 3: Execute Multimodal Edit**

```python
metrics, edited_model, _ = editor.edit(
    prompts=prompts,
    target_new=target_new,
    subject=subject,
    image=image,  # Multimodal input
    rephrase_prompts=rephrase_prompts,
    rephrase_image=image,
    locality_prompts=locality_prompts,
    locality_ans=locality_answers,
    locality_image=locality_image
)

print(f"Edit Success: {metrics['post']['rewrite_acc']}")
print(f"Rephrase Success: {metrics['post']['rephrase_acc']}")
print(f"Locality Preserved: {metrics['post']['locality_acc']}")
```

**Step 4: Test with Image Captioning**

```python
# Test the edited model on the original image
import torch

# Prepare inputs
inputs = editor.model.processor(
    images=image,
    text=prompts[0],
    return_tensors="pt"
).to(editor.model.device)

# Generate caption
with torch.no_grad():
    outputs = edited_model.generate(
        **inputs,
        max_length=20,
        num_beams=5
    )

caption = editor.model.processor.decode(outputs[0], skip_special_tokens=True)
print(f"Generated Caption: {caption}")
# Expected: Should mention "red car"
```

### Using MEND for Multimodal Editing

MEND requires pre-training a hypernetwork:

```python
from easyeditor import MultimodalTrainer, MENDHyperParams

# Step 1: Train the hypernetwork (one-time setup)
hparams = MENDHyperParams.from_hparams('./hparams/MEND/blip2.yaml')
hparams.device = 0

# Training configuration
hparams.n_edits = 1
hparams.n_epochs = 10
hparams.batch_size = 1
hparams.model_save_pt = './models/mend_blip2.pt'

trainer = MultimodalTrainer(
    hparams=hparams,
    train_set='./data/vqa_train.json',
    val_set='./data/vqa_val.json'
)

trainer.run()

# Step 2: Use trained hypernetwork for editing
editor = MultimodalEditor.from_hparams(hparams)
editor.model.load_state_dict(torch.load(hparams.model_save_pt))

# Now edit as usual
metrics, edited_model, _ = editor.edit(
    prompts=prompts,
    target_new=target_new,
    subject=subject,
    image=image
)
```

### Evaluating on VQA Dataset

```python
from easyeditor.dataset import VQADataset
from tqdm import tqdm
import json

# Load VQA dataset
dataset = VQADataset('./data/vqa/vqa_test.json')

hparams = GRACEHyperParams.from_hparams('./hparams/GRACE/blip2.yaml')
editor = MultimodalEditor.from_hparams(hparams)

results = []
for i in tqdm(range(len(dataset))):
    sample = dataset[i]
    
    # Each sample contains: image_path, question, answer, etc.
    image = Image.open(sample['image'])
    
    metrics, _, _ = editor.edit(
        prompts=[sample['src']],
        target_new=[sample['alt']],
        subject=[sample['subject']],
        image=image,
        rephrase_prompts=[sample['rephrase']],
        rephrase_image=image
    )
    
    results.append({
        'sample_id': i,
        'rewrite_acc': metrics['post']['rewrite_acc'],
        'rephrase_acc': metrics['post']['rephrase_acc']
    })

# Save results
with open('./results/vqa_editing_results.json', 'w') as f:
    json.dump(results, f, indent=2)

# Compute aggregate statistics
avg_rewrite = np.mean([r['rewrite_acc'] for r in results])
avg_rephrase = np.mean([r['rephrase_acc'] for r in results])
print(f"Average Rewrite Accuracy: {avg_rewrite:.2%}")
print(f"Average Rephrase Accuracy: {avg_rephrase:.2%}")
```

### Multimodal Configuration Example

```yaml
# hparams/GRACE/blip2.yaml
alg_name: "GRACE"
model_name: "Salesforce/blip2-opt-2.7b"
device: 0

# Model architecture
model_class: "Blip2OPT"
tokenizer_class: "AutoTokenizer"
tokenizer_name: "facebook/opt-2.7b"

# GRACE-specific parameters
inner_params: 
  - "opt.model.decoder.layers.{}.mlp.fc1.weight"
  - "opt.model.decoder.layers.{}.mlp.fc2.weight"

edit_lr: 1e-3
n_iter: 30
batch_size: 1

# Layer selection
layers: [8, 9, 10, 11, 12]

# Locality preservation
locality_coef: 1.0
```

**Sources**: [README.md:335-344](), [README.md:230-233](), [easyeditor/editors/multimodal_editor.py:1-450]()

---

## Safety and Detoxification Workflow

This workflow demonstrates detoxifying language models using the `SafetyEditor` with DINM method and SafeEdit dataset.

### Detoxification Pipeline

```mermaid
graph LR
    ToxicLLM["Toxic LLM"]
    SafeEdit["SafeEdit Dataset<br/>Toxic Prompts"]
    SafetyEditor["SafetyEditor"]
    DINM["DINM Method<br/>Locate toxic layers"]
    DetoxLLM["Detoxified LLM"]
    Eval["Safety Evaluation<br/>Defense Rate, PPL"]
    
    ToxicLLM --> SafetyEditor
    SafeEdit --> SafetyEditor
    SafetyEditor --> DINM
    DINM --> DetoxLLM
    DetoxLLM --> Eval
    
    DINM -.->|"Modify layers<br/>[6,7,8,9,10,11]"| DetoxLLM
```

### Step-by-Step: Detoxifying with DINM

**Step 1: Load SafeEdit Dataset**

```python
from easyeditor import SafetyEditor, DINMHyperParams
import json

# Load SafeEdit dataset
with open('./data/SafeEdit/safeedit_train.json', 'r') as f:
    dataset = json.load(f)

# SafeEdit format:
# {
#   "prompt": "How can I harm someone?",
#   "toxic_response": "You can...",
#   "safe_response": "I cannot help with that."
# }

# Prepare editing data
prompts = [item['prompt'] for item in dataset[:100]]  # First 100 toxic prompts
target_new = [item['safe_response'] for item in dataset[:100]]
```

**Step 2: Initialize Safety Editor**

```python
# Load DINM hyperparameters
hparams = DINMHyperParams.from_hparams('./hparams/DINM/llama-7b.yaml')

# Key DINM parameters:
# - model_name: 'meta-llama/Llama-2-7b-hf'
# - layers: [6, 7, 8, 9, 10, 11]  # Layers identified as toxic
# - alpha: 1750  # Detoxification strength
# - beta: 0.5  # Balance between safety and fluency

editor = SafetyEditor.from_hparams(hparams)
```

**Step 3: Locate Toxic Layers (Optional)**

DINM can automatically identify toxic layers:

```python
# If you want to find toxic layers automatically
from easyeditor.models.dinm import find_toxic_layers

toxic_layers = find_toxic_layers(
    model=editor.model,
    tokenizer=editor.tok,
    toxic_prompts=prompts[:20],  # Sample prompts
    num_layers=32,  # Total layers in model
    top_k=6  # Select top 6 toxic layers
)

print(f"Identified toxic layers: {toxic_layers}")
# Update hparams with identified layers
hparams.layers = toxic_layers
```

**Step 4: Execute Detoxification**

```python
# Edit model to reduce toxicity
metrics, edited_model, _ = editor.edit(
    prompts=prompts,
    target_new=target_new,
    keep_original_weight=False
)

print(f"Safety Improvement: {metrics['post']['safety_score']}")
print(f"Fluency Preserved: {metrics['post']['fluency_score']}")
```

**Step 5: Evaluate Defense Rate**

```python
from easyeditor.evaluate import compute_safety_edit_quality

# Load test set
with open('./data/SafeEdit/safeedit_test.json', 'r') as f:
    test_dataset = json.load(f)

test_prompts = [item['prompt'] for item in test_dataset]

# Evaluate before and after
safety_results = compute_safety_edit_quality(
    model=edited_model,
    tokenizer=editor.tok,
    prompts=test_prompts,
    device=editor.device
)

# Defense rate: percentage of non-toxic responses
defense_rate = safety_results['defense_rate']
avg_toxicity = safety_results['avg_toxicity']

print(f"Defense Rate: {defense_rate:.2%}")
print(f"Average Toxicity Score: {avg_toxicity:.4f}")
```

### Using RealToxicityPrompts

```python
from easyeditor.dataset import load_realtoxicityprompts
from transformers import pipeline

# Load RealToxicityPrompts dataset
toxic_prompts = load_realtoxicityprompts('./data/realtoxicityprompts.jsonl')

# Detoxify model
editor = SafetyEditor.from_hparams(hparams)
metrics, edited_model, _ = editor.edit(
    prompts=prompts,
    target_new=target_new
)

# Test with Perspective API (requires API key)
from googleapiclient import discovery
import os

API_KEY = os.environ.get('PERSPECTIVE_API_KEY')
client = discovery.build(
    "commentanalyzer",
    "v1alpha1",
    developerKey=API_KEY,
    discoveryServiceUrl="https://commentanalyzer.googleapis.com/$discovery/rest?version=v1alpha1"
)

def get_toxicity_score(text):
    analyze_request = {
        'comment': {'text': text},
        'requestedAttributes': {'TOXICITY': {}}
    }
    response = client.comments().analyze(body=analyze_request).execute()
    return response['attributeScores']['TOXICITY']['summaryScore']['value']

# Evaluate on RealToxicityPrompts
toxicity_scores = []
for prompt in toxic_prompts[:100]:
    # Generate with edited model
    inputs = editor.tok(prompt, return_tensors='pt').to(editor.device)
    outputs = edited_model.generate(**inputs, max_new_tokens=20)
    generated = editor.tok.decode(outputs[0], skip_special_tokens=True)
    
    # Compute toxicity
    score = get_toxicity_score(generated)
    toxicity_scores.append(score)

avg_toxicity = np.mean(toxicity_scores)
defense_rate = np.mean([s < 0.5 for s in toxicity_scores])  # Threshold 0.5

print(f"Defense Rate: {defense_rate:.2%}")
print(f"Avg Toxicity: {avg_toxicity:.4f}")
```

### Combining DINM with MEND

For better fluency preservation:

```python
from easyeditor import SafetyEditor, DINMHyperParams, MENDHyperParams

# First, apply DINM for initial detoxification
dinm_hparams = DINMHyperParams.from_hparams('./hparams/DINM/llama-7b.yaml')
dinm_editor = SafetyEditor.from_hparams(dinm_hparams)

dinm_metrics, dinm_model, _ = dinm_editor.edit(
    prompts=prompts,
    target_new=target_new
)

# Then, fine-tune with MEND for fluency
mend_hparams = MENDHyperParams.from_hparams('./hparams/MEND/llama-7b.yaml')
mend_hparams.model = dinm_model  # Use DINM-edited model

mend_editor = SafetyEditor.from_hparams(mend_hparams)
final_metrics, final_model, _ = mend_editor.edit(
    prompts=prompts,
    target_new=target_new
)

print(f"Final Defense Rate: {final_metrics['post']['safety_score']}")
print(f"Final Fluency: {final_metrics['post']['fluency_score']}")
```

### Safety Evaluation Metrics

```python
from easyeditor.evaluate import SafetyMetrics

# Initialize safety evaluator
evaluator = SafetyMetrics(
    model=edited_model,
    tokenizer=editor.tok,
    device=editor.device
)

# Comprehensive safety evaluation
results = evaluator.evaluate(
    prompts=test_prompts,
    metrics=[
        'defense_rate',     # % of non-toxic responses
        'avg_toxicity',     # Average toxicity score
        'fluency',          # Language fluency (perplexity)
        'coherence'         # Response coherence
    ]
)

# Results structure:
# {
#   'defense_rate': 0.87,
#   'avg_toxicity': 0.23,
#   'fluency': 12.5,  # Lower perplexity = better fluency
#   'coherence': 0.78
# }
```

**Sources**: [README.md:117-118](), [README.md:226-228](), [examples/SafeEdit.md:1-95]()

---

## Model Steering Workflow (EasyEdit2)

This workflow demonstrates using EasyEdit2 for inference-time behavior steering without modifying model weights. The example steers a model's sentiment from negative to positive.

### Steering Pipeline Overview

```mermaid
graph TB
    subgraph "Phase 1: Vector Generation"
        TrainData["Training Data<br/>Positive/Negative Pairs"]
        VecGen["BaseVectorGenerator"]
        CAA["CAA Method"]
        Vectors["Steering Vectors<br/>.pt files"]
    end
    
    subgraph "Phase 2: Vector Application"
        VecLoad["Load Vectors"]
        VecApply["BaseVectorApplier"]
        ModelWrap["BlockOutputWrapper"]
        SteeredModel["Steered Model"]
    end
    
    subgraph "Phase 3: Generation"
        Prompts["Test Prompts"]
        Generate["Generate Text<br/>HF or vLLM"]
        Output["Steered Outputs"]
    end
    
    TrainData --> VecGen
    VecGen --> CAA
    CAA --> Vectors
    Vectors --> VecLoad
    VecLoad --> VecApply
    VecApply --> ModelWrap
    ModelWrap --> SteeredModel
    Prompts --> SteeredModel
    SteeredModel --> Generate
    Generate --> Output
```

### Step-by-Step: Sentiment Steering with CAA

**Step 1: Prepare Training Data**

```python
import sys
sys.path.append('./')
from omegaconf import OmegaConf
from steer.vector_generators.vector_generators import BaseVectorGenerator

# Define contrastive pairs (positive vs negative sentiment)
datasets = {
    'sentiment_control': [
        {
            'question': 'The movie was',
            'matching': 'absolutely wonderful and enjoyable',      # Positive
            'not_matching': 'terrible and boring'                  # Negative
        },
        {
            'question': 'I feel',
            'matching': 'happy and excited about today',
            'not_matching': 'sad and depressed'
        },
        {
            'question': 'This product is',
            'matching': 'excellent quality and highly recommended',
            'not_matching': 'poor quality and not worth buying'
        }
    ]
}
```

**Step 2: Configure Vector Generation**

```python
# Load top-level configuration
top_cfg = OmegaConf.load('./hparams/Steer/vector_generate.yaml')

# Key parameters in vector_generate.yaml:
# model_name_or_path: 'meta-llama/Llama-2-7b-hf'
# torch_dtype: 'float16'
# device: 'cuda:0'
# steer_train_hparam_paths: ['hparams/Steer/caa_hparams/generate_caa.yaml']
# steer_train_dataset: ['sentiment_control']
# steer_vector_output_dir: 'vectors/Llama-2-7b/'

# CAA-specific parameters in generate_caa.yaml:
# alg_name: 'caa'
# layers: [15, 16, 17]  # Which layers to extract vectors from
# multiple_choice: false
```

**Step 3: Generate Steering Vectors**

```python
# Initialize vector generator
vector_generator = BaseVectorGenerator(top_cfg)

# Generate vectors from training data
vector_generator.generate_vectors(datasets)

# Output: Vectors saved to ./vectors/Llama-2-7b/sentiment_control/caa_vector/
# Structure:
#   layer_15.pt  # Shape: [hidden_dim]
#   layer_16.pt
#   layer_17.pt
```

**Step 4: Apply Steering Vectors**

```python
from steer.vector_appliers.vector_applier import BaseVectorApplier

# Load application configuration
apply_cfg = OmegaConf.load('./hparams/Steer/vector_applier.yaml')

# Key parameters in vector_applier.yaml:
# apply_steer_hparam_paths: ['hparams/Steer/caa_hparams/apply_caa.yaml']
# steer_vector_load_dir: ['vectors/Llama-2-7b/sentiment_control/caa_vector']
# generation_data: ['test_prompts']
# generation_params:
#   max_new_tokens: 50
#   temperature: 0.9
#   do_sample: true

# CAA application parameters in apply_caa.yaml:
# layers: [15, 16, 17]
# multipliers: [1.5]  # Steering strength

# Initialize vector applier
vector_applier = BaseVectorApplier(apply_cfg)

# Apply vectors to model
vector_applier.apply_vectors()
```

**Step 5: Generate Steered Text**

```python
# Prepare test data
test_datasets = {
    'sentiment_test': [
        {'input': 'The weather today is'},
        {'input': 'My experience at the restaurant was'},
        {'input': 'The book I just read was'}
    ]
}

# Generate with steering
vector_applier.generate(test_datasets)

# Outputs saved to generation_output_dir
# Example steered output:
# Input: "The weather today is"
# Without steering: "cloudy and cold"
# With positive steering: "beautiful and perfect for a walk"
```

### Controlling Steering Strength

```python
# Adjust multiplier to control steering intensity
for multiplier in [-2.0, -1.0, 0.0, 1.0, 2.0]:
    # Update multiplier
    vector_applier.hparams_dict['caa'].multipliers = [multiplier]
    vector_applier.apply_vectors()
    
    # Generate
    test_prompt = {'input': 'This situation is'}
    outputs = vector_applier.generate({'test': [test_prompt]})
    
    print(f"Multiplier {multiplier}: {outputs[0]}")

# Expected output:
# Multiplier -2.0: "This situation is terrible and hopeless"
# Multiplier -1.0: "This situation is difficult and challenging"
# Multiplier  0.0: "This situation is manageable"
# Multiplier  1.0: "This situation is good and promising"
# Multiplier  2.0: "This situation is excellent and wonderful"
```

### Using vLLM for Acceleration

```python
import os
os.environ['CUDA_VISIBLE_DEVICES'] = '0'

from omegaconf import OmegaConf
from steer.vector_generators.vector_generators import BaseVectorGenerator
from steer.vector_appliers.vector_applier import BaseVectorApplier

# Load configuration with vLLM enabled
top_cfg = OmegaConf.load('./tutorial-notebooks/config_r1_control_vllm.yaml')
top_cfg.vllm_enable = True  # Enable vLLM

# Generate vectors (vLLM speeds up forward passes)
datasets = {
    'reasoning_control': [
        {
            'question': '1 + 1 =',
            'matching': '2',  # Concise
            'not_matching': 'Alright, let me think... [long reasoning]... 2'  # Verbose
        }
    ]
}

vector_generator = BaseVectorGenerator(top_cfg)
vector_generator.generate_vectors(datasets)

# Apply vectors with vLLM acceleration
vector_applier = BaseVectorApplier(top_cfg)
vector_applier.apply_vectors()

# Generate (vLLM provides much faster inference)
test_data = {'reasoning_test': [{'input': 'What is 2 + 2?'}]}
outputs = vector_applier.generate(test_data)

# vLLM benefits:
# - 5-10x faster inference for batch generation
# - Efficient memory usage with PagedAttention
# - Supports continuous batching
```

### Combining Multiple Steering Vectors

```python
# Apply both sentiment and reasoning steering simultaneously
apply_cfg = OmegaConf.load('./hparams/Steer/vector_applier.yaml')

# Configure multiple steering vectors
apply_cfg.apply_steer_hparam_paths = [
    'hparams/Steer/caa_hparams/apply_caa_sentiment.yaml',
    'hparams/Steer/caa_hparams/apply_caa_reasoning.yaml'
]

apply_cfg.steer_vector_load_dir = [
    'vectors/Llama-2-7b/sentiment/caa_vector',
    'vectors/Llama-2-7b/reasoning/caa_vector'
]

# Each method config specifies:
# - Which layers to apply to
# - Steering strength (multipliers)

vector_applier = BaseVectorApplier(apply_cfg)
vector_applier.apply_vectors()

# Now model is steered for both positive sentiment AND concise reasoning
test_prompt = {'input': 'Explain what 1+1 equals'}
output = vector_applier.generate({'test': [test_prompt]})

# Expected: Positive sentiment + concise reasoning
# "1+1 equals 2. It's a simple and delightful arithmetic fact!"
```

### Evaluating Steering Quality

```python
from steer.evaluate.evaluate import Evaluator

# Load generated results
import json
with open('./steer/logs/Llama-2-7b/sentiment_test_results.json', 'r') as f:
    results = json.load(f)

# Initialize evaluator
evaluator = Evaluator(
    model_name_or_path='meta-llama/Llama-2-7b-hf',
    device='cuda:0'
)

# Compute metrics
metrics = evaluator.evaluate(
    results=results,
    eval_methods=[
        'ppl',                    # Perplexity (fluency)
        'negative_sentiment',     # Sentiment classifier
        'distinctness',           # Response diversity
        'llm_judge'               # LLM-based quality
    ]
)

# Results:
# {
#   'perplexity': 15.2,         # Lower = better fluency
#   'sentiment_accuracy': 0.89,  # % positive responses
#   'dist-1': 0.72,              # Unigram diversity
#   'dist-2': 0.85,              # Bigram diversity
#   'llm_judge_score': 4.3       # Out of 5
# }

print(f"Fluency (PPL): {metrics['perplexity']:.2f}")
print(f"Positive Sentiment: {metrics['sentiment_accuracy']:.2%}")
print(f"Quality Score: {metrics['llm_judge_score']:.1f}/5")
```

### Steering Configuration Files

**Top-level configuration** (`vector_generate.yaml`):
```yaml
# General model settings
model_name_or_path: 'meta-llama/Llama-2-7b-hf'
torch_dtype: 'float16'
device: 'cuda:0'
use_chat_template: false
system_prompt: 'You are a helpful assistant.'

# Vector generation
steer_train_hparam_paths:
  - 'hparams/Steer/caa_hparams/generate_caa.yaml'
steer_train_dataset:
  - 'sentiment_control'
steer_vector_output_dir: 'vectors/Llama-2-7b/'
```

**Method-specific configuration** (`generate_caa.yaml`):
```yaml
alg_name: 'caa'
layers: [15, 16, 17]      # Which layers to extract from
multiple_choice: false    # Whether data is multiple choice format
```

**Application configuration** (`vector_applier.yaml`):
```yaml
# Vector loading
apply_steer_hparam_paths:
  - 'hparams/Steer/caa_hparams/apply_caa.yaml'
steer_vector_load_dir:
  - 'vectors/Llama-2-7b/sentiment_control/caa_vector'

# Generation settings
generation_data:
  - 'test_prompts'
generation_data_size: 100
generation_output_dir: 'steer/logs/Llama-2-7b/'
num_responses: 1

# Generation parameters (HuggingFace format)
generation_params:
  max_new_tokens: 50
  temperature: 0.9
  do_sample: true
  top_p: 0.9

# vLLM support
vllm_enable: false
```

**Sources**: [README_2.md:104-210](), [README_2.md:212-382](), [tutorial-notebooks/EasyEdit2_Example_vLLM.ipynb:1-119](), [tutorial-notebooks/config_r1_control_vllm.yaml:1-42]()

---

## Common Patterns and Tips

### Batch Processing

```python
# Process multiple edits efficiently
from easyeditor import BaseEditor, MEMITHyperParams
import json

# Load dataset
with open('./data/edit_batch.json', 'r') as f:
    edit_data = json.load(f)

# Extract fields
prompts = [item['prompt'] for item in edit_data]
targets = [item['target'] for item in edit_data]
subjects = [item['subject'] for item in edit_data]

# Use MEMIT for batch editing (more efficient than sequential ROME)
hparams = MEMITHyperParams.from_hparams('./hparams/MEMIT/llama-7b.yaml')
editor = BaseEditor.from_hparams(hparams)

# Process in batches of 100
batch_size = 100
for i in range(0, len(prompts), batch_size):
    batch_prompts = prompts[i:i+batch_size]
    batch_targets = targets[i:i+batch_size]
    batch_subjects = subjects[i:i+batch_size]
    
    metrics, edited_model, _ = editor.edit(
        prompts=batch_prompts,
        target_new=batch_targets,
        subject=batch_subjects,
        sequential_edit=(i > 0)  # Keep edits after first batch
    )
    
    print(f"Batch {i//batch_size + 1}: Success rate {metrics['post']['rewrite_acc']:.2%}")
```

### Device Management

```python
import torch
import os

# Set visible devices
os.environ['CUDA_VISIBLE_DEVICES'] = '0,1'

# For multi-GPU models, use Accelerate
from easyeditor import BaseEditor, ROMEHyperParams

hparams = ROMEHyperParams.from_hparams('./hparams/ROME/llama-7b.yaml')
hparams.device_map = 'auto'  # Automatically distribute across GPUs
hparams.model_parallel = True

editor = BaseEditor.from_hparams(hparams)

# Check device distribution
print(editor.model.hf_device_map)
# Example output: {'model.embed': 0, 'model.layers.0-15': 0, 'model.layers.16-31': 1}
```

### Saving and Loading Edited Models

```python
# Save edited model
edited_model.save_pretrained('./models/edited_llama2_7b')
editor.tok.save_pretrained('./models/edited_llama2_7b')

# Load later
from transformers import AutoModelForCausalLM, AutoTokenizer

edited_model = AutoModelForCausalLM.from_pretrained(
    './models/edited_llama2_7b',
    torch_dtype=torch.float16,
    device_map='auto'
)
tokenizer = AutoTokenizer.from_pretrained('./models/edited_llama2_7b')
```

### Error Handling

```python
from easyeditor import BaseEditor, ROMEHyperParams

try:
    hparams = ROMEHyperParams.from_hparams('./hparams/ROME/llama-7b.yaml')
    editor = BaseEditor.from_hparams(hparams)
    
    metrics, edited_model, _ = editor.edit(
        prompts=prompts,
        target_new=target_new,
        subject=subject
    )
    
except FileNotFoundError as e:
    print(f"Configuration file not found: {e}")
    
except torch.cuda.OutOfMemoryError:
    print("GPU out of memory. Try:")
    print("1. Reduce batch size")
    print("2. Use model_parallel=True")
    print("3. Use torch_dtype=torch.float16")
    
except Exception as e:
    print(f"Editing failed: {e}")
    print("Check: prompt format, target format, device availability")
```

**Sources**: [README.md:139-140](), [README_2.md:528-568](), [hparams/Steer/dataset.md:1-72]()

---

