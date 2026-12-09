<!-- source: DeepWiki mcp.deepwiki.com · repo locuslab/wanda · page 4 Fine-tuning Pruned Models · fetched 2026-11-28 -->

# Fine-tuning Pruned Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dense_ft/README.md](dense_ft/README.md)
- [dense_ft/sparse_trainer.py](dense_ft/sparse_trainer.py)
- [dense_ft/trainer.py](dense_ft/trainer.py)
- [lora_ft/README.md](lora_ft/README.md)

</details>



## Purpose and Scope

This document explains the techniques and implementations for fine-tuning models after they have been pruned using Wanda or other pruning methods. The goal of fine-tuning pruned models is to recover performance lost during pruning while maintaining the sparsity benefits. For information about the pruning process itself, see [Main Pruning Pipeline](#2).

The Wanda repository supports two distinct approaches to fine-tuning pruned models:
1. **LoRA Fine-tuning** - Uses low-rank adaptation matrices
2. **Sparse Fine-tuning** - Maintains sparsity while updating non-zero weights

## Fine-tuning Overview

After a model has been pruned to achieve desired sparsity levels, its performance typically degrades. Fine-tuning helps recover this performance without sacrificing the efficiency gains from pruning.

```mermaid
flowchart TD
    A["Pruned Model"] --> B["Fine-tuning Decision"]
    B -->|"Approach 1"| C["LoRA Fine-tuning"]
    B -->|"Approach 2"| D["Sparse Fine-tuning"]
    
    C --> E["Train LoRA adapters<br>while freezing<br>original weights"]
    D --> F["Train non-zero weights<br>while maintaining<br>sparsity pattern"]
    
    E --> G["Pruned Model<br>with LoRA Adapters"]
    F --> H["Fine-tuned Sparse Model"]
```

Sources: [lora_ft/README.md:1-34](), [dense_ft/README.md:1-3]()

## LoRA Fine-tuning

### Concept and Mechanism

LoRA (Low-Rank Adaptation) is a parameter-efficient fine-tuning technique that adds trainable low-rank matrices to the original model weights while keeping the original weights frozen. For pruned models, LoRA has the advantage of maintaining the original sparsity pattern while adding a small number of trainable parameters.

```mermaid
flowchart LR
    subgraph "LoRA Fine-tuning Mechanism"
        A["Input"] --> B["Frozen Pruned Weights"]
        A --> C["LoRA Adapter<br>(Low-rank matrices)"]
        B --> D["Output"]
        C --> D
    end
    
    subgraph "Matrix Operation"
        E["W = W_original + ΔW"]
        F["ΔW = A × B"]
        G["rank(ΔW) << min(d_in, d_out)"]
    end
```

Sources: [lora_ft/README.md:1-9]()

### Implementation Details

The LoRA fine-tuning implementation in Wanda is based on Hugging Face's `run_clm.py` with adaptations for working with pruned models. The implementation makes several key customizations:

1. Setup of LLaMA-7B for LoRA fine-tuning
2. Configuration of training arguments
3. Loading the tokenizer from Vicuna (which fixes issues with some special tokens)
4. Loading the C4 training dataset

Sources: [lora_ft/README.md:4-8]()

### Usage

To fine-tune a pruned model with LoRA, you can use the provided script with the following command:

```bash
CUDA_VISIBLE_DEVICES=0 python lora_ft/finetune_lm.py \
    --model_name_or_path [PATH to load sparse pruned model] \
    --config_name "decapoda-research/llama-7b-hf" \
    --dataset_name c4 \
    --num_train_epochs 1 \
    --block_size 1024 \
    --per_device_train_batch_size 1 \
    --per_device_eval_batch_size 8 \
    --do_train \
    --do_eval \
    --max_train_samples 30000 \
    --max_eval_samples 128 \
    --learning_rate 1e-4 \
    --overwrite_output_dir \
    --output_dir [PATH to save the LoRA weights]
```

Key parameters include:
- `--model_name_or_path`: Path to the pruned model
- `--block_size`: Context window size (can be increased to 2048 with sufficient GPU memory)
- `--max_train_samples`: Number of training sequences (30000 needs approximately 12 hours on 1 GPU)
- `--learning_rate`: Learning rate for LoRA fine-tuning

Sources: [lora_ft/README.md:10-33]()

## Sparse Fine-tuning

### Concept and Mechanism

Sparse fine-tuning directly updates the non-zero weights of a pruned model while maintaining the original sparsity pattern. This is achieved by masking the gradients of pruned (zero) weights during training, ensuring they remain zero throughout the fine-tuning process.

```mermaid
flowchart TD
    A["Pruned Model<br>(With sparsity pattern)"] --> B["Forward Pass"]
    B --> C["Compute Loss"]
    C --> D["Backward Pass<br>(Calculate Gradients)"]
    D --> E["mask_grad()<br>Zero out gradients<br>for pruned weights"]
    E --> F["Optimizer Step<br>Update non-zero weights"]
    F --> G["Fine-tuned Model<br>with same sparsity pattern"]
```

Sources: [dense_ft/README.md:1-3](), [dense_ft/sparse_trainer.py:25-39]()

### Implementation Details

The sparse fine-tuning implementation uses a custom `SparseTrainer` class that extends Hugging Face's `Trainer` class. The key modifications are:

1. **Gradient Masking**: The `mask_grad()` function identifies zero weights and zeroes out their corresponding gradients, ensuring pruned weights remain at zero.

2. **Custom Training Step**: The `training_step` method in `SparseTrainer` calls `mask_grad()` after gradient computation but before the optimizer update.

The implementation is designed to be a drop-in replacement for the standard Hugging Face Trainer, making it easy to integrate into existing training pipelines.

```mermaid
classDiagram
    class Trainer {
        +training_step()
        +compute_loss()
    }
    
    class SparseTrainer {
        +training_step()
        +compute_loss()
    }
    
    class mask_grad {
        +find_layers()
        +zero_gradients_for_pruned_weights()
    }
    
    Trainer <|-- SparseTrainer
    SparseTrainer ..> mask_grad : calls
```

Sources: [dense_ft/sparse_trainer.py:1-160](), [dense_ft/README.md:1-3]()

### Usage

To use sparse fine-tuning, replace the standard Hugging Face `Trainer` with the `SparseTrainer` in your training script:

```python
from sparse_trainer import SparseTrainer

# Initialize model, tokenizer, datasets as usual

# Use SparseTrainer instead of Trainer
trainer = SparseTrainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=eval_dataset,
    tokenizer=tokenizer,
)

# Train as usual
trainer.train()
```

The `SparseTrainer` will automatically maintain the sparsity pattern of the pruned model during fine-tuning.

Sources: [dense_ft/sparse_trainer.py:66-73](), [dense_ft/README.md:1-3]()

## Gradient Masking Mechanism

The core of sparse fine-tuning is the gradient masking mechanism, which ensures pruned weights remain at zero during training.

```mermaid
flowchart LR
    subgraph "Weight and Gradient Matrices"
        W["Weight Matrix (W)"]
        M["Pruning Mask (M)<br>1 where W ≠ 0<br>0 where W = 0"]
        G["Gradient Matrix (G)"]
        MG["Masked Gradient (G ⊙ M)"]
    end
    
    subgraph "Masking Process"
        A["Identify zero weights in W"] --> B["Create binary mask M"]
        B --> C["Element-wise multiply:<br>G ⊙ M"]
        C --> D["Update weights with masked gradients"]
    end
```

The implementation of this mechanism in the code involves:

1. Finding all linear layers in the model
2. For each layer, creating a mask where pruned (zero) weights are identified
3. Setting the gradients of these pruned weights to zero before the optimizer update

This ensures that during the optimization step, only the non-zero weights are updated.

Sources: [dense_ft/sparse_trainer.py:25-39](), [dense_ft/sparse_trainer.py:94-116]()

## Choosing Between LoRA and Sparse Fine-tuning

Both fine-tuning methods have strengths and are suited for different scenarios:

| Aspect | LoRA Fine-tuning | Sparse Fine-tuning |
|--------|------------------|-------------------|
| **Memory Efficiency** | Very efficient (adds few parameters) | Requires full model gradient computation |
| **Sparsity Preservation** | Original model sparsity maintained | Sparsity pattern preserved through gradient masking |
| **Training Speed** | Faster (fewer parameters to update) | Slower (computes gradients for all parameters) |
| **Inference Overhead** | Additional matrix multiplications at inference | No inference overhead |
| **Implementation** | More complex (requires LoRA implementation) | Simpler (modifies standard training loop) |
| **Adaptability** | Can be applied to frozen pruned models | Directly updates pruned model weights |

The choice between these methods depends on your specific requirements:

- **LoRA Fine-tuning** is preferable when memory efficiency is critical or when you want to maintain the original pruned model while adding task-specific adapters.

- **Sparse Fine-tuning** is advantageous when you want to directly update the pruned model without adding inference overhead.

Sources: [lora_ft/README.md:1-34](), [dense_ft/README.md:1-3](), [dense_ft/sparse_trainer.py:66-116]()

## Integration with the Pruning Pipeline

The fine-tuning methods integrate with the overall Wanda pruning pipeline as follows:

```mermaid
flowchart TD
    A["Pre-trained Model"] --> B["Wanda Pruning"]
    B --> C["Pruned Model"]
    C --> D{"Fine-tuning Approach"}
    
    D -->|"LoRA"| E["LoRA Fine-tuning<br>lora_ft/finetune_lm.py"]
    D -->|"Sparse"| F["Sparse Fine-tuning<br>dense_ft/sparse_trainer.py"]
    
    E --> G["Evaluate Perplexity<br>lora_ft/evaluate_ppl.py"]
    F --> H["Evaluate Performance"]
    
    G --> I["Final Fine-tuned<br>Pruned Model"]
    H --> I
```

After pruning a model using Wanda, you can choose either fine-tuning approach based on your needs. The repository provides scripts for both methods, as well as evaluation tools to measure the performance of fine-tuned models.

Sources: [lora_ft/README.md:1-34](), [dense_ft/README.md:1-3]()

## Conclusion

Fine-tuning pruned models is a crucial step in the model compression pipeline, allowing you to recover performance while maintaining the efficiency benefits of pruning. The Wanda repository provides two complementary approaches:

1. **LoRA Fine-tuning** - Adds trainable low-rank adapters while keeping the pruned model frozen
2. **Sparse Fine-tuning** - Updates non-zero weights directly while maintaining the sparsity pattern

By choosing the appropriate fine-tuning method based on your specific requirements, you can achieve an optimal balance between model performance and efficiency.

---

