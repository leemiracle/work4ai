<!-- source: DeepWiki mcp.deepwiki.com · repo jingyaogong/minimind · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model/model_minimind.py](model/model_minimind.py)
- [trainer/trainer_utils.py](trainer/trainer_utils.py)

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts essential for understanding the MiniMind framework. It covers the model architecture, training paradigms, and system components with direct pointers to the implementation.

## Model Architecture Terms

### MiniMindBlock
The fundamental structural unit of the MiniMind transformer. It consists of a residual connection wrapping a sequence of `RMSNorm`, `Attention`, another `RMSNorm`, and a `FeedForward` (or `MOEFeedForward`) module [model/model_minimind.py:167-183]().

### GQA (Grouped-Query Attention)
A variation of multi-head attention where the number of query heads is a multiple of the number of key/value heads (`n_rep = n_local_heads // n_local_kv_heads`). This reduces memory bandwidth overhead during inference [model/model_minimind.py:93-102]().

### RoPE (Rotary Position Embeddings)
A method of injecting positional information by rotating query and key representations in the complex plane. MiniMind uses `precompute_freqs_cis` to generate rotation frequencies and `apply_rotary_pos_emb` to apply them [model/model_minimind.py:61-83]().

### YaRN (Yet another RoPE extensioN)
An algorithm for context window extension implemented in MiniMind to allow models trained on 2,048 tokens to extrapolate up to 32,768 tokens. It utilizes `beta_fast`, `beta_slow`, and a `factor` to scale frequencies [model/model_minimind.py:63-72]().

### Mixture of Experts (MoE)
An architecture variant where the standard FeedForward layer is replaced by multiple "experts".
*   **Router**: A linear layer that predicts which expert should process a given token [model/model_minimind.py:144]().
*   **Top-1 Routing**: MiniMind-3-MoE uses `num_experts_per_tok=1`, selecting only the single best expert per token [model/model_minimind.py:42]().
*   **Auxiliary Loss**: A penalty (`router_aux_loss_coef`) added during training to encourage balanced expert utilization [model/model_minimind.py:45]().

**Architecture Mapping: Natural Language to Code Entities**

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Transformer Block"]
        B["Positional Encoding"]
        C["Attention Mechanism"]
        D["Expert Routing"]
    end

    subgraph "Code Entity Space (model/model_minimind.py)"
        A --> Block["MiniMindBlock Class"]
        B --> RoPE["apply_rotary_pos_emb()"]
        C --> GQA["Attention Class (GQA implementation)"]
        D --> MoE["MOEFeedForward Class"]
    end

    Block --> GQA
    Block --> MoE
    GQA --> RoPE
```
Sources: [model/model_minimind.py:10-183]()

---

## Training Paradigms

### Pretraining
The initial phase where the model learns from raw text using a next-token prediction objective. It uses `PretrainDataset` to load plain text and clones `input_ids` to `labels`, masking only padding tokens with `-100` [README.md:89]().

### SFT (Supervised Fine-Tuning)
Fine-tuning the model on conversation data. MiniMind uses a specific `generate_labels` logic to ensure the loss is only calculated on the `assistant`'s response, masking the `user` prompts and system instructions [README.md:89]().

### DPO (Direct Preference Optimization)
A stable alternative to RLHF that optimizes the model directly on preference pairs (`chosen` vs `rejected`) without a separate reward model. It calculates the log-probability of both sequences to compute the DPO loss [README.md:89]().

### GRPO (Group Relative Policy Optimization)
A reinforcement learning algorithm that normalizes rewards within a group of samples generated from the same prompt, eliminating the need for a Critic network. It is used for reasoning and agentic tasks [README.md:124-126]().

### Agentic RL
A training pipeline (`train_agent.py`) focused on multi-turn tool-use trajectories. It involves rollouts where the model generates `<tool_call>` tags, receives observations, and is optimized based on the final trajectory reward [README.md:124-126]().

---

## System Components & Utilities

### Chat Template
A Jinja2 template defined in the tokenizer configuration that formats multi-turn messages into a single string. It supports roles like `system`, `user`, and `assistant`, and handles special tags like `<think>`, `<tool_call>`, and `<tool_response>` [README.md:122]().

### lm_checkpoint
A dual-purpose utility for saving and resuming training. It saves two files:
1.  `.pth`: Clean weights for inference [trainer/trainer_utils.py:68]().
2.  `_resume.pth`: Full training state including optimizer parameters, current epoch, and `wandb_id` for seamless recovery [trainer/trainer_utils.py:69-107]().

### SkipBatchSampler
A custom sampler used during training resumption to skip already processed batches within an epoch, ensuring data consistency after a crash or restart [trainer/trainer_utils.py:134-158]().

### Rollout Engine
An abstraction layer for generating model responses during RL training. It allows switching between native PyTorch generation and high-throughput engines like `sglang` [README.md:126]().

**System Data Flow: Training Preparation**

```mermaid
graph LR
    subgraph "Data Preparation"
        Raw["JSONL Data"]
        PreProc["pre_processing_chat()"]
        Template["apply_chat_template()"]
        PostProc["post_processing_chat()"]
    end

    subgraph "Dataset Classes (dataset/lm_dataset.py)"
        SFT["SFTDataset"]
        DPO["DPODataset"]
    end

    Raw --> PreProc
    PreProc --> Template
    Template --> PostProc
    PostProc --> SFT
    PostProc --> DPO
    
    SFT --> Labels["generate_labels() (Loss Masking)"]
```
Sources: [trainer/trainer_utils.py:134-158]()

---

## Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **BOS/EOS** | Beginning/End of Sentence tokens. Used to delimit sequences. | [model/model_minimind.py:19-20]() |
| **DDP** | Distributed Data Parallel. PyTorch's multi-GPU training strategy. | [trainer/trainer_utils.py:44-51]() |
| **KV Cache** | Storing Key and Value tensors during inference to avoid redundant computation. | [model/model_minimind.py:119-122]() |
| **RMSNorm** | Root Mean Square Layer Normalization. A faster alternative to LayerNorm. | [model/model_minimind.py:49-59]() |
| **SwiGLU** | Activation function used in the FeedForward network. | [model/model_minimind.py:200-204]() |
| **Open Thinking** | A toggle mechanism to enable/disable the model's adaptive reasoning process. | [README.md:122]() |
| **Tool Call** | A structured output format using `<tool_call>` for invoking external functions. | [README.md:123]() |

Sources: [model/model_minimind.py:10-204](), [trainer/trainer_utils.py:44-51](), [README.md:122-123]()