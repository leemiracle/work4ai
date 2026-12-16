<!-- source: DeepWiki mcp.deepwiki.com · repo FareedKhan-dev/train-llm-from-scratch · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/config.py](config/config.py)
- [data_loader/__init__.py](data_loader/__init__.py)
- [docs/foundations/attention.md](docs/foundations/attention.md)
- [docs/foundations/objectives.md](docs/foundations/objectives.md)
- [docs/foundations/optimization.md](docs/foundations/optimization.md)
- [docs/foundations/tokenization.md](docs/foundations/tokenization.md)
- [scripts/train_transformer.py](scripts/train_transformer.py)
- [src/models/attention.py](src/models/attention.py)
- [src/models/transformer.py](src/models/transformer.py)

</details>



This page provides definitions and technical context for codebase-specific terms, abbreviations, and domain concepts used throughout the **train-llm-from-scratch** repository. It serves as a reference for onboarding engineers to bridge the gap between theoretical LLM concepts and their specific implementation in this repository.

## Core Architecture Terms

### Transformer Backbone
The primary neural network architecture. In this codebase, it refers to a decoder-only GPT-style transformer [src/models/transformer.py:9-149](). It consists of an embedding layer, a stack of identical blocks, and a final language modeling head [src/models/transformer.py:41-45]().

### Block
A single layer of the transformer stack [src/models/transformer_block.py:7-104](). Each block contains a Multi-Head Attention module followed by a Feed-Forward MLP, with Layer Normalization applied before each (Pre-LN) and residual connections around both [src/models/transformer_block.py:38-44]().

### MLP (Multi-Layer Perceptron)
The feed-forward network within each transformer block [src/models/mlp.py:6-48](). It expands the embedding dimension by a factor of 4 using a linear layer, applies a ReLU activation, and projects back to the original dimension [src/models/mlp.py:27-29]().

### Causal Masking
A mechanism used in the self-attention layer to ensure that the prediction for a token at position $t$ can only depend on tokens at positions $s \leq t$ [src/models/attention.py:32-33](). This is implemented using a lower triangular matrix (`tril`) that masks future tokens with $-\infty$ before the softmax operation [src/models/attention.py:53-54]().

### Head / Multi-Head Attention (MHA)
A "Head" is a single instance of scaled dot-product attention [src/models/attention.py:6-58](). "Multi-Head Attention" runs multiple heads in parallel, concatenating their outputs to allow the model to attend to information from different representation subspaces [src/models/attention.py:60-99]().

**Natural Language Space to Code Entity Space: Architecture**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Input Text"]
        B["Token ID Sequence"]
        C["Context Window"]
    end

    subgraph "Code Entity Space"
        direction TB
        T["Transformer Class [src/models/transformer.py]"]
        MHA["MultiHeadAttention [src/models/attention.py]"]
        BLK["Block [src/models/transformer_block.py]"]
        MLP["MLP [src/models/mlp.py]"]
        
        T -- "contains" --> BLK
        BLK -- "contains" --> MHA
        BLK -- "contains" --> MLP
    end

    A -- "tiktoken.get_encoding" --> B
    B -- "idx input to" --> T
    C -- "enforced by self.tril in" --> MHA
```
Sources: [src/models/transformer.py:9-45](), [src/models/transformer_block.py:7-44](), [src/models/attention.py:6-99](), [src/models/mlp.py:6-29]()

---

## Training & Optimization Terms

### AMP (Automatic Mixed Precision)
A technique to speed up training and reduce VRAM usage by performing certain operations in `float16` or `bfloat16` while maintaining weights in `float32` [config/config.py:32-33](). Controlled via the `USE_AMP` and `AMP_DTYPE` flags [config/config.py:62-63]().

### Gradient Accumulation
A method to simulate a larger batch size by summing gradients over multiple "micro-batches" before performing an optimizer step [config/config.py:35](). The effective batch size is `T_BATCH_SIZE * GRAD_ACCUM_STEPS` [scripts/train_transformer.py:72-91]().

### Gradient Checkpointing
A VRAM-saving technique that trades compute for memory by not storing intermediate activations during the forward pass. Instead, it recomputes them during the backward pass [src/models/transformer.py:37-40](). In this code, it is applied at the `Block` level [src/models/transformer.py:81-85]().

### Weight Decay (AdamW)
A regularization technique that decays the weights of the model during optimization. This codebase applies weight decay only to parameters with 2 or more dimensions (weight matrices), while excluding 1D parameters like biases and LayerNorm scales [docs/foundations/optimization.md:77-87]().

**Natural Language Space to Code Entity Space: Training Flow**

```mermaid
flowchart TD
    subgraph "Logic"
        D["Dataset on Disk"]
        L["Learning Rate Schedule"]
        C["Checkpointing"]
    end

    subgraph "Implementation"
        BI["get_batch_iterator [data_loader/pretrain_loader.py]"]
        OPT["configure_optimizer [src/post_training/optim.py]"]
        STC["save_training_checkpoint [scripts/train_transformer.py]"]
        LRS["lr_for_step [scripts/train_transformer.py]"]
    end

    D -- "loaded by" --> BI
    L -- "calculated by" --> LRS
    LRS -- "applied in" --> OPT
    C -- "managed by" --> STC
```
Sources: [scripts/train_transformer.py:160-200](), [config/config.py:1-68](), [docs/foundations/optimization.md:1-125]()

---

## Post-Training & Alignment Terms

### SFT (Supervised Fine-Tuning)
The first stage of alignment where the model is trained on (Prompt, Response) pairs [docs/foundations/objectives.md:92-102](). It uses a `loss_mask` to ensure the model only learns to predict the assistant's response, not the user's prompt [docs/foundations/tokenization.md:74-110]().

### Reward Model (RM)
A transformer backbone with a scalar head that outputs a single value representing human preference for a given completion [src/post_training/reward_model.py](). It is trained using a Bradley-Terry pairwise loss on "chosen" vs "rejected" samples [docs/foundations/objectives.md:238]().

### DPO (Direct Preference Optimization)
An alignment algorithm that optimizes the policy directly from preference data without requiring a separate reward model or RL training [docs/foundations/objectives.md:141-171](). It uses the log-ratio of the policy and a reference model to update weights [docs/foundations/objectives.md:161-168]().

### PPO (Proximal Policy Optimization)
An RLHF algorithm that uses a Reward Model to provide scores for sampled responses. It involves a "Policy" (the LLM being trained) and a "Value Head" (the critic) to stabilize updates via an advantage estimate [docs/foundations/objectives.md:173-209]().

### GRPO (Group Relative Policy Optimization)
An RL algorithm (popularized by DeepSeek-R1) that replaces the PPO critic with group-relative rewards [docs/foundations/objectives.md:211-231](). It samples multiple outputs for a single prompt and normalizes the rewards within that group to compute advantages [docs/foundations/objectives.md:222-227]().

### Verifiable Reward
A reward signal derived from objective truth (e.g., a regex check for a math answer in GSM8K) rather than a neural reward model [docs/foundations/tokenization.md:141-144](). This is primarily used in GRPO for reasoning tasks [docs/foundations/objectives.md:229-231]().

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Logits** | The raw, unnormalized output of the `lm_head`. | [src/models/transformer.py:102]() |
| **Perplexity** | Exponentiated cross-entropy loss; a measure of model uncertainty. | [docs/foundations/objectives.md:70-74]() |
| **EOT ID** | The token ID representing the end of a sequence (usually 50256). | [docs/foundations/tokenization.md:9]() |
| **Context Length** | The maximum sequence length the model can process. | [config/config.py:7]() |
| **VRAM Budget** | Estimated GPU memory required for parameters and optimizer states. | [scripts/train_transformer.py:72-91]() |

Sources: [docs/foundations/objectives.md:1-242](), [docs/foundations/tokenization.md:1-160](), [src/models/transformer.py:101-112]()