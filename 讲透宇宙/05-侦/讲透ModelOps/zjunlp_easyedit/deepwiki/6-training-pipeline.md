<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/easyedit · page 6 Training Pipeline · fetched 2026-11-28 -->

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyeditor/dataset/Cknowedit.py](easyeditor/dataset/Cknowedit.py)
- [easyeditor/editors/editor.py](easyeditor/editors/editor.py)
- [easyeditor/evaluate/evaluate.py](easyeditor/evaluate/evaluate.py)
- [easyeditor/evaluate/evaluate_utils.py](easyeditor/evaluate/evaluate_utils.py)
- [easyeditor/models/ike/ike_hparams.py](easyeditor/models/ike/ike_hparams.py)
- [easyeditor/models/lora/lora_hparams.py](easyeditor/models/lora/lora_hparams.py)
- [easyeditor/models/lora/lora_main.py](easyeditor/models/lora/lora_main.py)
- [easyeditor/models/mend/mend_hparams.py](easyeditor/models/mend/mend_hparams.py)
- [easyeditor/models/serac/__init__.py](easyeditor/models/serac/__init__.py)
- [easyeditor/models/serac/serac_hparams.py](easyeditor/models/serac/serac_hparams.py)
- [easyeditor/models/serac/serac_main.py](easyeditor/models/serac/serac_main.py)
- [easyeditor/models/serac/serac_multimodal_hparams.py](easyeditor/models/serac/serac_multimodal_hparams.py)
- [easyeditor/trainer/algs/SERAC.py](easyeditor/trainer/algs/SERAC.py)
- [easyeditor/trainer/blip2_models/mini_gpt4.py](easyeditor/trainer/blip2_models/mini_gpt4.py)
- [easyeditor/trainer/training_hparams/serac_multimodal_training_hparams.py](easyeditor/trainer/training_hparams/serac_multimodal_training_hparams.py)
- [easyeditor/trainer/training_hparams/serac_training_hparams.py](easyeditor/trainer/training_hparams/serac_training_hparams.py)
- [edit.py](edit.py)
- [examples/run_CKnowEdit.py](examples/run_CKnowEdit.py)
- [examples/run_knowedit_llama2.py](examples/run_knowedit_llama2.py)
- [hparams/LoRA/gpt2-xl.yaml](hparams/LoRA/gpt2-xl.yaml)
- [hparams/LoRA/llama-7b.yaml](hparams/LoRA/llama-7b.yaml)
- [hparams/MEND/minigpt4.yaml](hparams/MEND/minigpt4.yaml)
- [hparams/SERAC/llama-7b.yaml](hparams/SERAC/llama-7b.yaml)
- [hparams/TRAINING/MEND/llama3-8B.yaml](hparams/TRAINING/MEND/llama3-8B.yaml)
- [requirements.txt](requirements.txt)

</details>



This document describes the training infrastructure that prepares knowledge editing algorithms for deployment in the EasyEdit framework. The training pipeline is specifically designed for meta-learning algorithms like MEND and SERAC that require a preparation phase to learn how to efficiently modify language models, as opposed to direct editing methods like ROME or KN that can perform edits without prior training.

For information about the actual editing process using already trained models, see [Base Editing System](#2.1).

## Architecture Overview

The training pipeline consists of several key components that work together to train editing algorithms on example data.

```mermaid
graph TD
    A["EditTrainer"] --> B["Training Dataset"]
    A --> C["Validation Dataset"]
    A --> D["Algorithm-Specific Training Hyperparameters"]
    
    D --> D1["MENDTrainingHparams"]
    D --> D2["SERACTrainingHparams"]
    D --> D3["KETrainingHparams"]
    D --> D4["MALMENTrainingHparams"]
    
    A --> E["Model"]
    
    F["Training Loop"] --> G["Optimization"]
    F --> H["Evaluation"]
    F --> I["Checkpointing"]
    
    A --> F
    
    J["Training Utilities"] --> K["Performance Metrics"]
    J --> L["Evaluation Functions"]
    
    F --> J
```

Sources: [edit.py:132-141](). [edit.py:157-167](). [edit.py:432-442](). [easyeditor/trainer/training_hparams/serac_training_hparams.py:7-92]()

## Training Workflow

The training pipeline follows a specific workflow to prepare editing algorithms:

```mermaid
sequenceDiagram
    participant User
    participant Hyperparams as Training Hyperparameters
    participant Dataset as Training & Validation Datasets
    participant Trainer as EditTrainer
    participant Model
    participant Files as Checkpoint Files
    
    User->>Hyperparams: Load from YAML configuration
    User->>Dataset: Initialize with training data
    User->>Trainer: Create trainer with model & datasets
    Trainer->>Model: Initialize model architecture
    
    loop Training Process
        Trainer->>Dataset: Get training batch
        Trainer->>Model: Forward pass
        Trainer->>Model: Calculate loss
        Trainer->>Model: Backward pass & update
        
        alt Validation Interval
            Trainer->>Dataset: Get validation batch
            Trainer->>Model: Evaluate performance
            Trainer->>Trainer: Record metrics
        end
        
        alt Checkpoint Interval
            Trainer->>Files: Save model checkpoint
        end
    end
    
    Trainer->>Files: Save final model
    Trainer->>User: Return training metrics
```

Sources: [edit.py:132-166](). [edit.py:432-455](). [easyeditor/trainer/algs/SERAC.py:17-328]()

## Training Hyperparameters

Each algorithm has its own specialized hyperparameter class that inherits from the base `HyperParams` class. These hyperparameters control all aspects of the training process.

| Component | Classes | Purpose |
|-----------|---------|---------|
| Meta-learning | `MENDTrainingHparams`, `MALMENTrainingHparams` | Training hypernetworks that generate weight updates |
| Memory-based | `SERACTrainingHparams`, `SERACMultimodalTrainingHparams` | Training models that store and retrieve edit examples |
| Knowledge editors | `KETrainingHparams` | General training for editor models |

Sources: [edit.py:125-132](). [edit.py:157-167](). [edit.py:432-442](). [easyeditor/trainer/training_hparams/serac_training_hparams.py:7-92](). [easyeditor/trainer/training_hparams/serac_multimodal_training_hparams.py:7-108]()

### Example Hyperparameter Configuration

YAML configuration files are used to define the hyperparameters for training. Here's an example for MEND:

```yaml
# Model configuration
model_name: "./models/llama3-8B-Instruct"
model_class: LlamaForCausalLM
tokenizer_class: LlamaTokenizer
tokenizer_name: "./models/llama3-8B-Instruct"
model_parallel: True

# Method-specific parameters
alg: MEND
lr: 1e-6
edit_lr: 1e-4
seed: 42
cedit: 0.1
cloc: 1.0
cbase: 1.0
dropout: 0.0

# Training configuration
device: cuda:1
batch_size: 1
val_batch_size: 5
accumulate_bs: 10
max_iters: 100000
log_interval: 1000
val_interval: 1000
```

Sources: [hparams/TRAINING/MEND/llama3-8B.yaml:1-72]()

## EditTrainer Class

The `EditTrainer` is the central class that orchestrates the training process. It handles the training loop, evaluation, and model saving.

```mermaid
classDiagram
    class EditTrainer {
        +config: HyperParams
        +train_set: Dataset
        +val_set: Dataset
        +model: torch.nn.Module
        +run()
        +train_step()
        +val_step()
        +save_model()
        +load_model()
    }
    
    EditTrainer --> HyperParams
    EditTrainer --> Dataset
```

Sources: [edit.py:132-141](). [edit.py:157-167](). [edit.py:432-442]()

## Dataset Classes

The training pipeline works with several dataset classes that provide examples for training and validation:

| Dataset Class | Purpose | Example |
|---------------|---------|---------|
| `ZsreDataset` | Zero-shot relation extraction | "Who is Barack Obama's wife?" → "Michelle Obama" |
| `CounterFactDataset` | Counterfactual knowledge | "The Eiffel Tower is in [Rome]" → "The Eiffel Tower is in [Paris]" |
| `KnowEditDataset` | General knowledge editing | "The capital of France is [Berlin]" → "The capital of France is [Paris]" |
| `CKnowEditDataset` | Chinese knowledge editing | Chinese language knowledge pairs |

Sources: [edit.py:133-134](). [edit.py:172-173](). [edit.py:433-434](). [easyeditor/dataset/Cknowedit.py:14-215]()

## Algorithm-Specific Training

### MEND Training

MEND (Model Editor Neural Network) training involves learning a hypernetwork that efficiently generates weight updates for LLMs without requiring full fine-tuning.

```mermaid
graph TD
    A["Input Edit Example"] --> B["Calculate Gradients"]
    B --> C["MEND Hypernetwork"]
    C --> D["Generate Weight Updates"]
    D --> E["Apply to Model"]
    E --> F["Calculate Loss"]
    F --> G["Update MEND Parameters"]
    G --> B
```

Training MEND involves:
1. Loading edit examples (prompt, target pairs)
2. Calculating the gradients for these edits
3. Learning a low-rank parameterization of the edit
4. Optimizing the hypernetwork to generate these updates efficiently

Sources: [edit.py:157-167](). [hparams/TRAINING/MEND/llama3-8B.yaml:1-72]()

### SERAC Training

SERAC (Self-Reflective Explanations and Architectures for Compression) training is more complex as it needs to learn both a classifier and a compressed model.

```mermaid
graph TD
    A["Input Edit Example"] --> B["Embedding Network"]
    A --> C["Counterfactual Model"]
    
    B --> D["Similarity Classifier"]
    D --> E["Edit Prediction"]
    
    C --> F["Generate Counterfactual Output"]
    
    E --> G["Combined Loss"]
    F --> G
    
    G --> H["Update Classifier & Counterfactual Model"]
    H --> B
    H --> C
```

SERAC training involves:
1. Learning a classifier to determine when edits should be applied
2. Training a smaller counterfactual model to handle edited inputs
3. Optimizing the retrieval mechanism for finding relevant edits

Sources: [edit.py:432-455](). [easyeditor/trainer/algs/SERAC.py:17-328]()

## Example Usage

Here's an example of how to use the training pipeline to train a MEND editor:

```python
# Load training hyperparameters
training_hparams = MENDTrainingHparams.from_hparams('./hparams/TRAINING/MEND/llama-7b.yaml')

# Initialize datasets
train_ds = ZsreDataset('./data/zsre_mend_train.json', config=training_hparams)
eval_ds = ZsreDataset('./data/zsre_mend_eval.json', config=training_hparams)

# Create and run the trainer
trainer = EditTrainer(
    config=training_hparams,
    train_set=train_ds,
    val_set=eval_ds
)

# Start training
trainer.run()
```

Sources: [edit.py:157-167](). [edit.py:754-776]()

## Multimodal Training

The training pipeline also supports multimodal editing, which allows models to modify knowledge about visual content.

```mermaid
graph TD
    A["Input: Image + Text Edit Example"] --> B["Vision Encoder"]
    A --> C["Text Encoder"]
    
    B --> D["Visual Features"]
    C --> E["Text Features"]
    
    D --> F["Multimodal Fusion"]
    E --> F
    
    F --> G["Edit Generation"]
    
    G --> H["Loss Calculation"]
    H --> I["Update Model Parameters"]
    I --> B
    I --> C
```

Multimodal training requires:
1. Special hyperparameters for handling visual inputs
2. Multimodal datasets with image-text pairs
3. Vision-language models that can process both modalities

Sources: [easyeditor/trainer/training_hparams/serac_multimodal_training_hparams.py:7-108](). [easyeditor/trainer/blip2_models/mini_gpt4.py:22-345]()

## Training Requirements

Different algorithms have different computational requirements for training:

| Algorithm | GPU Memory | Training Time | Dataset Size |
|-----------|------------|---------------|--------------|
| MEND | Medium-High | Hours | 1,000-10,000 examples |
| SERAC | High | Hours-Days | 5,000-50,000 examples |
| KE | Medium | Hours | 1,000-10,000 examples |
| MALMEN | High | Days | 10,000+ examples |

Once trained, these editing models can be used with the editing interface described in the [Base Editing System](#2.1).

Sources: [edit.py:132-141](). [edit.py:157-167](). [edit.py:432-442](). [easyeditor/editors/editor.py:48-447]()

## Training Pipeline Integration with Editors

The training pipeline prepares models that are later used by editors to perform knowledge editing:

```mermaid
graph TD
    A["Training Pipeline"] --> B["Trained Editor Parameters"]
    B --> C["BaseEditor"]
    
    D["Edit Request"] --> C
    C --> E["ALG_DICT Lookup"]
    E --> F["Apply Trained Editor"]
    F --> G["Edited Model"]
    
    subgraph "Training Phase"
        A
        B
    end
    
    subgraph "Editing Phase"
        C
        D
        E
        F
        G
    end
```

The relationship between training and editing:
1. The training pipeline produces model weights/checkpoints
2. These are loaded by `BaseEditor` when an edit is requested
3. The trained editor efficiently applies the edit to the target model

Sources: [easyeditor/editors/editor.py:48-615](). [edit.py:157-167](). [edit.py:754-776]()

## Conclusion

The Training Pipeline is a crucial component of the EasyEdit framework that enables meta-learning approaches to model editing. By providing a standardized way to train different editing algorithms, it makes it possible to apply these methods efficiently to a wide range of language models and editing tasks.

---

