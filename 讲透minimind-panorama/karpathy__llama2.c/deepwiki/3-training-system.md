<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/llama2.c · page 3 Training System · fetched 2026-11-26 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model.py](model.py)
- [train.py](train.py)

</details>



This document provides a technical overview of the llama2.c training system, which allows users to train Llama 2 language models from scratch or fine-tune existing models. The training system is designed with a focus on simplicity, hackability, and educational value, enabling users to train custom models for specific domains.

For information about model inference, see [Inference Engines](#2). For details on exporting trained models for inference, see [Model Export](#4).

## System Overview

The training system in llama2.c consists of several Python components working together to train transformer-based language models:

```mermaid
graph TD
    subgraph "Training System Components"
        train["train.py - Main Training Script"]
        model["model.py - Model Architecture"]
        tinystories["tinystories.py - Data Pipeline"]
        configurator["configurator.py - Parameter Management"]
    end
    
    subgraph "Data Processing"
        rawData["Raw Text Data"]
        tokenizedData["Tokenized Data"]
        batches["Training Batches"]
    end
    
    subgraph "Model"
        modelArgs["ModelArgs Configuration"]
        transformer["Transformer Model"]
        checkpoint["PyTorch Checkpoint"]
        exportedModel["Binary Model Export"]
    end
    
    rawData --> tinystories
    tinystories --> tokenizedData
    tokenizedData --> batches
    batches --> train
    
    model --> transformer
    modelArgs --> transformer
    configurator --> train
    transformer --> train
    
    train --> checkpoint
    train --> exportedModel
```

Sources: [train.py:1-17](), [model.py:1-11]()

## Model Architecture

The Transformer model architecture is defined in `model.py` and implements the Llama 2 architecture with several key components:

```mermaid
classDiagram
    class ModelArgs {
        +dim: int
        +n_layers: int
        +n_heads: int
        +n_kv_heads: Optional[int]
        +vocab_size: int
        +hidden_dim: Optional[int]
        +multiple_of: int
        +norm_eps: float
        +max_seq_len: int
        +dropout: float
    }

    class Transformer {
        +tok_embeddings: nn.Embedding
        +layers: nn.ModuleList
        +norm: RMSNorm
        +output: nn.Linear
        +forward(tokens, targets)
        +generate(idx, max_new_tokens)
        +configure_optimizers()
        +estimate_mfu()
    }

    class TransformerBlock {
        +attention: Attention
        +feed_forward: FeedForward
        +attention_norm: RMSNorm
        +ffn_norm: RMSNorm
        +forward(x, freqs_cos, freqs_sin)
    }

    class Attention {
        +wq: nn.Linear
        +wk: nn.Linear
        +wv: nn.Linear
        +wo: nn.Linear
        +forward(x, freqs_cos, freqs_sin)
    }

    class FeedForward {
        +w1: nn.Linear
        +w2: nn.Linear
        +w3: nn.Linear
        +dropout: nn.Dropout
        +forward(x)
    }

    class RMSNorm {
        +weight: Parameter
        +eps: float
        +forward(x)
    }

    Transformer *-- ModelArgs
    Transformer *-- "n_layers" TransformerBlock
    TransformerBlock *-- Attention
    TransformerBlock *-- FeedForward
    TransformerBlock *-- RMSNorm
    Transformer *-- RMSNorm
```

Sources: [model.py:12-26](), [model.py:206-244](), [model.py:183-203](), [model.py:94-164](), [model.py:167-180](), [model.py:27-38]()

Key architectural features:
- **Token Embeddings**: Converts token indices to dense vector representations
- **Transformer Blocks**: Consists of alternating attention and feed-forward layers
- **RMSNorm**: Used instead of LayerNorm for normalization
- **Rotary Positional Embeddings (RoPE)**: Handles token positions in the sequence
- **Multi-Query Attention**: Optimized attention mechanism with shared key/value heads
- **SwiGLU Activation**: Enhanced activation function in the feed-forward network
- **Weight Tying**: Input embeddings and output projection share the same weights

Sources: [model.py:215-224](), [model.py:41-81](), [model.py:94-164]()

## Training Process Flow

The training process is orchestrated by `train.py` and follows a standard deep learning training loop with several enhancements:

```mermaid
flowchart TD
    subgraph "Initialization Phase"
        config["Load Configuration"]
        model_init["Initialize Model"]
        optimizer_init["Setup Optimizer"]
        ddp_setup["Setup Distributed Training"]
    end
    
    subgraph "Training Loop"
        get_lr["Set Learning Rate"]
        evaluate["Evaluate Model"]
        checkpoint["Save Checkpoint"]
        
        subgraph "Iteration"
            get_batch["Get Batch"]
            forward["Forward Pass"]
            loss_calc["Calculate Loss"]
            backward["Backward Pass"]
            grad_clip["Clip Gradients"]
            optimizer_step["Update Parameters"]
        end
        
        get_lr --> evaluate
        evaluate --> checkpoint
        checkpoint --> get_batch
        
        get_batch --> forward
        forward --> loss_calc
        loss_calc --> backward
        backward --> grad_clip
        grad_clip --> optimizer_step
        optimizer_step --> get_batch
    end
    
    config --> model_init
    model_init --> optimizer_init
    optimizer_init --> ddp_setup
    ddp_setup --> get_lr
```

Sources: [train.py:247-340](), [train.py:142-145](), [train.py:229-240]()

## Configuration System

The training system uses a comprehensive configuration system with sensible defaults that can be overridden through command line arguments or configuration files:

| Category | Parameters | Description |
|----------|------------|-------------|
| I/O | `out_dir`, `eval_interval`, `log_interval` | Control output and evaluation frequency |
| Data | `batch_size`, `max_seq_len`, `vocab_source`, `vocab_size` | Configure data processing |
| Model | `dim`, `n_layers`, `n_heads`, `n_kv_heads`, `multiple_of` | Define model architecture |
| Optimizer | `learning_rate`, `weight_decay`, `beta1`, `beta2`, `grad_clip` | Control optimization process |
| LR Schedule | `decay_lr`, `warmup_iters`, `max_iters` | Configure learning rate scheduling |
| System | `device`, `dtype`, `compile` | Hardware and performance settings |

Sources: [train.py:34-80](), [train.py:81-82]()

The configuration is loaded at the beginning of training:

```python
config_keys = [
    k
    for k, v in globals().items()
    if not k.startswith("_") and isinstance(v, (int, float, bool, str))
]
exec(open("configurator.py").read())  # overrides from command line or config file
config = {k: globals()[k] for k in config_keys}
```

Sources: [train.py:75-81]()

## Distributed Training Support

The training system supports distributed data parallel (DDP) training across multiple GPUs and nodes:

```mermaid
flowchart TB
    subgraph "Distributed Training Setup"
        init["Initialize Process Group"]
        device_setup["Set Device & CUDA"]
        world_size["Calculate World Size"]
        grad_accum["Scale Gradient Accumulation"]
        
        init --> device_setup
        device_setup --> world_size
        world_size --> grad_accum
    end
    
    subgraph "DDP Model Wrapping"
        compile_model["Optional: Compile Model"]
        ignore_buffers["Ignore freqs_cis Buffer"]
        wrap_ddp["Wrap Model in DDP"]
        
        compile_model --> ignore_buffers
        ignore_buffers --> wrap_ddp
    end
    
    subgraph "Synchronized Training"
        sync["Gradient Synchronization"]
        no_sync["Gradient Accumulation (no_sync)"]
        
        sync --> no_sync
    end
    
    device_setup --> compile_model
    wrap_ddp --> sync
```

Sources: [train.py:93-116](), [train.py:201-208](), [train.py:296-303]()

The code supports both single-node multi-GPU training and multi-node distributed training:

```python
# Single node multi-GPU example
# $ torchrun --standalone --nproc_per_node=4 train.py

# Multi-node example (2 nodes, 4 GPUs each)
# Node 1: $ torchrun --nproc_per_node=4 --nnodes=2 --node_rank=0 --master_addr=123.456.123.456 --master_port=1234 train.py
# Node 2: $ torchrun --nproc_per_node=4 --nnodes=2 --node_rank=1 --master_addr=123.456.123.456 --master_port=1234 train.py
```

Sources: [train.py:1-17]()

## Data Preparation and Batch Generation

Before training begins, raw text data must be processed and tokenized:

```mermaid
flowchart LR
    subgraph "Data Preparation"
        raw["Raw Text Data"]
        download["Download Dataset"]
        train_vocab["Train Tokenizer (Optional)"]
        pretokenize["Pretokenize Data"]
        tokens["Token IDs"]
    end
    
    subgraph "Batch Generation"
        iter_batches["iter_batches Function"]
        batch_X["Input Tokens (X)"]
        batch_Y["Target Tokens (Y)"]
        to_device["Move to Device"]
        data_loader["Training Data Loader"]
    end
    
    raw --> download
    download --> train_vocab
    download --> pretokenize
    train_vocab --> pretokenize
    pretokenize --> tokens
    tokens --> iter_batches
    iter_batches --> data_loader
    data_loader --> batch_X
    data_loader --> batch_Y
    batch_X --> to_device
    batch_Y --> to_device
```

Sources: [train.py:131-140](), [README.md:160-176](), [README.md:202-243]()

The `iter_batches` function from the `Task` class handles batch generation during training:

```python
iter_batches = partial(
    Task.iter_batches,
    batch_size=batch_size,
    max_seq_len=max_seq_len,
    vocab_size=vocab_size,
    vocab_source=vocab_source,
    device=device,
    num_workers=0,
)
```

Sources: [train.py:131-140]()

## Loss Calculation and Optimization

The training system uses cross-entropy loss and the AdamW optimizer with weight decay applied selectively:

```mermaid
flowchart TD
    subgraph "Forward Pass"
        input["Input Tokens"]
        embedding["Token Embeddings"]
        transformer["Transformer Layers"]
        norm["Final RMSNorm"]
        logits["Output Logits"]
    end
    
    subgraph "Loss Calculation"
        ce_loss["Cross Entropy Loss"]
        last_loss["Store in last_loss"]
    end
    
    subgraph "Optimization"
        decay_params["Weight Decay Parameters"]
        nodecay_params["No Decay Parameters"]
        adamw["AdamW Optimizer"]
        grad_scale["Gradient Scaling (FP16)"]
        grad_clip["Gradient Clipping"]
    end
    
    input --> embedding
    embedding --> transformer
    transformer --> norm
    norm --> logits
    logits --> ce_loss
    ce_loss --> last_loss
    
    last_loss --> grad_scale
    grad_scale --> grad_clip
    grad_clip --> adamw
    decay_params --> adamw
    nodecay_params --> adamw
```

Sources: [model.py:249-269](), [model.py:271-295](), [train.py:296-320]()

Key optimization features:
- **Weight Decay Separation**: Applied only to 2D parameter tensors (weights)
- **Gradient Scaling**: For mixed-precision training
- **Gradient Clipping**: To prevent exploding gradients 
- **Gradient Accumulation**: For simulating larger batch sizes
- **Learning Rate Scheduling**: Cosine decay with warmup

Sources: [model.py:271-295](), [train.py:229-240](), [train.py:296-320]()

## Performance Monitoring and Optimization

The training system includes several performance monitoring mechanisms:

```mermaid
flowchart TD
    subgraph "Performance Metrics"
        loss["Training/Validation Loss"]
        lr["Current Learning Rate"]
        mfu["Model FLOPs Utilization"]
        timing["Iteration Time"]
    end
    
    subgraph "Logging"
        console["Console Logging"]
        wandb["Weights & Biases (Optional)"]
        checkpoint["Checkpoint Saving"]
    end
    
    subgraph "Optimizations"
        dtype["Mixed Precision (BF16/FP16)"]
        tf32["TF32 Math Support"]
        compile["PyTorch Compilation"]
        flash["Flash Attention"]
    end
    
    loss --> console
    lr --> console
    mfu --> console
    timing --> console
    
    loss --> wandb
    lr --> wandb
    mfu --> wandb
    
    loss --> checkpoint
```

Sources: [train.py:262-277](), [train.py:322-334](), [train.py:196-200](), [train.py:120-129](), [model.py:112-118](), [model.py:297-311]()

The system includes Model FLOPs Utilization (MFU) estimation to measure hardware efficiency:

```python
def estimate_mfu(self, fwdbwd_per_iter, dt):
    """ estimate model flops utilization (MFU) in units of A100 bfloat16 peak FLOPS """
    # first estimate the number of flops we do per iteration.
    N = sum(p.numel() for p in self.parameters())
    cfg = self.params
    L, H, Q, T = cfg.n_layers, cfg.n_heads, cfg.dim//cfg.n_heads, cfg.max_seq_len
    flops_per_token = 6*N + 12*L*H*Q*T
    flops_per_fwdbwd = flops_per_token * T
    flops_per_iter = flops_per_fwdbwd * fwdbwd_per_iter
    # express our flops throughput as ratio of A100 bfloat16 peak flops
    flops_achieved = flops_per_iter * (1.0/dt) # per second
    flops_promised = 312e12 # A100 GPU bfloat16 peak flops is 312 TFLOPS
    mfu = flops_achieved / flops_promised
    return mfu
```

Sources: [model.py:297-311]()

## Example Usage

The training system is designed to be simple to use. Here's how to train a model from scratch:

1. Download and pretokenize a dataset (e.g., TinyStories):
   ```bash
   python tinystories.py download
   python tinystories.py pretokenize
   ```

2. Train a model with default parameters:
   ```bash
   python train.py
   ```

3. Train with custom parameters:
   ```bash
   python train.py --dim=512 --n_layers=8 --n_heads=8 --batch_size=32 --learning_rate=3e-4
   ```

4. Distributed training on multiple GPUs:
   ```bash
   torchrun --standalone --nproc_per_node=4 train.py
   ```

Sources: [README.md:160-176](), [train.py:1-17]()

## Model Sizes and Performance

The repository provides several example model sizes that can be trained:

| Model | Dimension | Layers | Heads | KV Heads | Context Length | Parameters |
|-------|-----------|--------|-------|----------|---------------|------------|
| Tiny  | 64        | 5      | 8     | 4        | 512           | 260K       |
| Small | 288       | 6      | 6     | 6        | 256           | 15M        |
| Medium| 512       | 8      | 8     | 8        | 1024          | 42M        |
| Large | 768       | 12     | 12    | 12       | 1024          | 110M       |

Sources: [README.md:147-157]()

## Configuration Guidelines

Based on the README, here are key guidelines for configuring the training system:

- Set the total batch size (batch_size × gradient_accumulation_steps × world_size) to around 100K tokens
- Use the highest stable learning rate (smaller models can use higher learning rates)
- Adjust model dimensions together following the patterns in Chinchilla scaling laws
- Context length should be set based on the specific application needs
- Dropout of 0.1 helps prevent overfitting for medium-sized models

Sources: [README.md:174]()

---

