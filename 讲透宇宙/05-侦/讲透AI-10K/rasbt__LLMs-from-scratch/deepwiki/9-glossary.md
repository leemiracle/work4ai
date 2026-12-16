<!-- source: DeepWiki mcp.deepwiki.com · repo rasbt/LLMs-from-scratch · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [ch04/05_mla/README.md](ch04/05_mla/README.md)
- [ch04/06_swa/README.md](ch04/06_swa/README.md)
- [ch04/README.md](ch04/README.md)
- [ch05/07_gpt_to_llama/README.md](ch05/07_gpt_to_llama/README.md)
- [ch05/07_gpt_to_llama/tests/tests_rope_and_parts.py](ch05/07_gpt_to_llama/tests/tests_rope_and_parts.py)
- [ch05/README.md](ch05/README.md)
- [pkg/llms_from_scratch/README.md](pkg/llms_from_scratch/README.md)
- [pkg/llms_from_scratch/ch07.py](pkg/llms_from_scratch/ch07.py)
- [pkg/llms_from_scratch/llama3.py](pkg/llms_from_scratch/llama3.py)
- [pkg/llms_from_scratch/qwen3.py](pkg/llms_from_scratch/qwen3.py)
- [pkg/llms_from_scratch/tests/test_llama3.py](pkg/llms_from_scratch/tests/test_llama3.py)
- [pkg/llms_from_scratch/tests/test_qwen3.py](pkg/llms_from_scratch/tests/test_qwen3.py)
- [pyproject.toml](pyproject.toml)

</details>



This page defines key terms, jargon, abbreviations, and domain concepts specific to the LLMs-from-scratch codebase, providing pointers to relevant files and classes for deeper understanding.

## Attention Mechanisms

### Grouped-Query Attention (GQA)
GQA is an attention mechanism that optimizes Multi-Head Attention (MHA) by grouping multiple query heads to share a single key and value head [ch04/README.md:26-27](). This reduces the computational cost and memory footprint of the KV cache, especially for larger models. It is used in modern LLMs like Llama 3, Qwen3, and Gemma 3 [ch04/README.md:26-27]().

In the codebase, GQA is implemented in the `GroupedQueryAttention` class [pkg/llms_from_scratch/llama3.py:136-138]() and [pkg/llms_from_scratch/qwen3.py:168-175](). The `num_kv_groups` parameter in the configuration (`cfg`) determines how many query heads share a KV group [pkg/llms_from_scratch/llama3.py:146-152]().

**Diagram: Grouped-Query Attention (GQA) Data Flow**
```mermaid
graph TD
    A[Input Tensor X] --> B{W_query Linear Layer};
    A --> C{W_key Linear Layer};
    A --> D{W_value Linear Layer};
    B --> E[Queries (b, num_tokens, num_heads, head_dim)];
    C --> F[Keys (b, num_tokens, num_kv_groups, head_dim)];
    D --> G[Values (b, num_tokens, num_kv_groups, head_dim)];
    F --> H[Keys Transposed (b, num_kv_groups, num_tokens, head_dim)];
    G --> I[Values Transposed (b, num_kv_groups, num_tokens, head_dim)];
    E --> J[Queries Reshaped for KV Groups];
    H --> K[Repeat Keys for Query Heads];
    I --> L[Repeat Values for Query Heads];
    J --> M[Scaled Dot-Product Attention];
    K --> M;
    L --> M;
    M --> N[Concatenate Head Outputs];
    N --> O{Out_proj Linear Layer};
    O --> P[Output];

    subgraph GroupedQueryAttention [pkg/llms_from_scratch/llama3.py::GroupedQueryAttention]
        B; C; D; O;
    end
```
Sources:
- [ch04/README.md:26-27]()
- [pkg/llms_from_scratch/llama3.py:136-138]()
- [pkg/llms_from_scratch/llama3.py:146-152]()
- [pkg/llms_from_scratch/qwen3.py:168-175]()

### Multi-Head Latent Attention (MLA)
MLA is an attention mechanism used by DeepSeek V3, presented as an alternative to regular Multi-Head Attention (MHA) [ch04/README.md:27-27](). It is designed to improve efficiency and performance.

Sources:
- [ch04/README.md:27-27]()
- [ch04/05_mla/README.md]()

### Sliding Window Attention (SWA)
SWA is a local attention mechanism where each token attends only to a fixed-size window of tokens around its position, rather than the entire sequence [ch04/06_swa/README.md:10-12](). This significantly reduces the KV cache size and memory requirements, making it suitable for models with very long context lengths. Gemma 3 and Gemma 2 utilize SWA [ch04/06_swa/README.md:16-24](). The memory savings are primarily in the KV storage, where the sequence length is replaced by the window size in the calculation [ch04/06_swa/README.md:31-35]().

The codebase provides examples comparing MHA and SWA memory usage in `gpt_with_kv_mha.py` and `gpt_with_kv_swa.py` [ch04/06_swa/README.md:90-91]().

Sources:
- [ch04/06_swa/README.md:10-12]()
- [ch04/06_swa/README.md:16-24]()
- [ch04/06_swa/README.md:31-35]()
- [ch04/06_swa/README.md:90-91]()

## Model Architectures and Components

### Mixture-of-Experts (MoE)
MoE is an architectural pattern where, for each token, a router network selects a small number of "expert" feed-forward networks to process the token [ch04/README.md:13-13](). This allows models to scale up the number of parameters without a proportional increase in computational cost during inference. Qwen3 30B-A3B is an example of a model using MoE [pkg/llms_from_scratch/qwen3.py:106-120]().

The `MoEFeedForward` class [pkg/llms_from_scratch/qwen3.py:117-119]() implements the MoE layer, where a `gate` network determines the top-k experts to use [pkg/llms_from_scratch/tests/test_qwen3.py:150-151]().

Sources:
- [ch04/README.md:13-13]()
- [pkg/llms_from_scratch/qwen3.py:117-119]()
- [pkg/llms_from_scratch/qwen3.py:106-120]()
- [pkg/llms_from_scratch/tests/test_qwen3.py:150-151]()

### Rotary Positional Embeddings (RoPE)
RoPE is a type of positional embedding that encodes absolute position information with a rotation matrix and incorporates relative position information implicitly in the self-attention mechanism. It is used in models like Llama 3 and Qwen3 [pkg/llms_from_scratch/llama3.py:24-24](), [pkg/llms_from_scratch/qwen3.py:26-26](). The `compute_rope_params` function [pkg/llms_from_scratch/llama3.py:68-73]() calculates the cosine and sine components for the rotation. The `apply_rope` function [pkg/llms_from_scratch/tests/test_llama3.py:92-93]() applies these rotations to queries and keys.

Sources:
- [pkg/llms_from_scratch/llama3.py:24-24]()
- [pkg/llms_from_scratch/llama3.py:68-73]()
- [pkg/llms_from_scratch/qwen3.py:26-26]()
- [pkg/llms_from_scratch/tests/test_llama3.py:92-93]()

### Root Mean Square Normalization (RMSNorm)
RMSNorm is an alternative to Layer Normalization that normalizes the input by its root mean square, often used in modern LLMs like Llama 2/3 and Qwen3 [pkg/llms_from_scratch/llama3.py:64-64](), [pkg/llms_from_scratch/qwen3.py:132-133](). It is implemented in the `RMSNorm` class [pkg/llms_from_scratch/tests/test_qwen3.py:37-47]().

Sources:
- [pkg/llms_from_scratch/llama3.py:64-64]()
- [pkg/llms_from_scratch/qwen3.py:132-133]()
- [pkg/llms_from_scratch/tests/test_qwen3.py:37-47]()

### KV Cache
The KV cache stores the Key and Value tensors computed during previous attention steps, preventing redundant computations during autoregressive text generation [ch04/README.md:12-12](). This significantly speeds up inference. The codebase provides KV cache implementations for various models, including GPT-2 [pkg/llms_from_scratch/README.md:119-122](), Llama 3 [pkg/llms_from_scratch/README.md:143-146](), and Qwen3 [pkg/llms_from_scratch/README.md:163-175](). The `KVCache` class [pkg/llms_from_scratch/tests/test_qwen3.py:18-18]() manages the cached keys and values.

**Diagram: KV Cache Integration**
```mermaid
graph TD
    A[Input Token Sequence] --> B{Token Embedding};
    B --> C{Transformer Block 1};
    C --> D{Transformer Block N};
    D --> E[Output Logits];

    subgraph TransformerBlock [pkg/llms_from_scratch/qwen3.py::TransformerBlock]
        C_in[Input X] --> C_norm1[RMSNorm];
        C_norm1 --> C_att[GroupedQueryAttention];
        C_att --> C_add1[Add Shortcut];
        C_add1 --> C_norm2[RMSNorm];
        C_norm2 --> C_ff[FeedForward];
        C_ff --> C_add2[Add Shortcut];
        C_add2 --> C_out[Output X];
    end

    subgraph GroupedQueryAttention [pkg/llms_from_scratch/llama3.py::GroupedQueryAttention]
        C_att_in[Input X] --> C_att_wq[W_query];
        C_att_in --> C_att_wk[W_key];
        C_att_in --> C_att_wv[W_value];
        C_att_wq --> C_att_q[Queries];
        C_att_wk --> C_att_k[Keys];
        C_att_wv --> C_att_v[Values];
        C_att_k --> F[KV Cache Update];
        C_att_v --> F;
        F --> C_att_k_cached[Cached Keys];
        F --> C_att_v_cached[Cached Values];
        C_att_q --> C_att_sdpa[Scaled Dot-Product Attention];
        C_att_k_cached --> C_att_sdpa;
        C_att_v_cached --> C_att_sdpa;
        C_att_sdpa --> C_att_out[Attention Output];
    end
```
Sources:
- [ch04/README.md:12-12]()
- [pkg/llms_from_scratch/README.md:119-122]()
- [pkg/llms_from_scratch/README.md:143-146]()
- [pkg/llms_from_scratch/README.md:163-175]()
- [pkg/llms_from_scratch/tests/test_qwen3.py:18-18]()

## Fine-tuning Techniques

### Direct Preference Optimization (DPO)
DPO is a fine-tuning method that directly optimizes a language model to align with human preferences, without requiring a separate reward model or reinforcement learning [ch07/04_preference-tuning-with-dpo/README.md](). It simplifies the preference alignment process compared to methods like RLHF. The codebase includes functionality for preference dataset creation and DPO loss computation [pkg/llms_from_scratch/ch07.py:105-106]().

Sources:
- [ch07/04_preference-tuning-with-dpo/README.md]()
- [pkg/llms_from_scratch/ch07.py:105-106]()

### Low-Rank Adaptation (LoRA)
LoRA is a Parameter-Efficient Fine-tuning (PEFT) technique that reduces the number of trainable parameters during fine-tuning by injecting small, low-rank matrices into the transformer layers [ch07/03_bonus_lora/README.md](). This allows for efficient adaptation of large pre-trained models to new tasks with minimal computational overhead. The codebase implements `LoRALayer` and `LinearWithLoRA` classes [ch07/03_bonus_lora/README.md]() to demonstrate this technique.

Sources:
- [ch07/03_bonus_lora/README.md]()

## Tokenization

### Byte Pair Encoding (BPE)
BPE is a subword tokenization algorithm that iteratively merges the most frequent pairs of bytes or characters into new tokens [ch02/05_bpe-from-scratch/README.md](). This allows for a balance between character-level and word-level representations, handling out-of-vocabulary words and reducing vocabulary size. The codebase includes a from-scratch BPE tokenizer implementation [ch02/05_bpe-from-scratch/README.md]() and uses `tiktoken` for efficient BPE tokenization [pyproject.toml:22-22]().

Sources:
- [ch02/05_bpe-from-scratch/README.md]()
- [pyproject.toml:22-22]()

## Codebase Structure

### `previous_chapters`
This term refers to the practice of importing code from earlier chapters into later ones, facilitating a progressive learning experience and code reuse. For example, `llms_from_scratch.ch02` contains code from Chapter 2, which can be imported into subsequent chapters [pkg/llms_from_scratch/README.md:50-51](). This modular structure allows users to build upon previously developed components.

Sources:
- [pkg/llms_from_scratch/README.md:50-51]()

### `llms_from_scratch` package
This is the Python package containing the codebase, designed to allow convenient imports of code from various chapters of the book [pkg/llms_from_scratch/README.md:3-3](). It can be installed via `pip` or `uv` [pkg/llms_from_scratch/README.md:14-21](). The package structure organizes code by chapter (e.g., `ch02`, `ch03`, `ch04`) and includes bonus materials and specific model implementations like Llama 3 and Qwen3 [pkg/llms_from_scratch/README.md:49-175]().

**Diagram: `llms_from_scratch` Package Structure**
```mermaid
graph TD
    A[llms_from_scratch Package] --> B[ch02 Module];
    A --> C[ch03 Module];
    A --> D[ch04 Module];
    A --> E[ch05 Module];
    A --> F[ch06 Module];
    A --> G[ch07 Module];
    A --> H[appendix_a Module];
    A --> I[appendix_d Module];
    A --> J[kv_cache Module];
    A --> K[kv_cache_batched Module];
    A --> L[llama3 Module];
    A --> M[qwen3 Module];
    A --> N[utils Module];

    B -- "GPTDatasetV1, create_dataloader_v1" --> B_code;
    C -- "SelfAttention_v1, MultiHeadAttention" --> C_code;
    D -- "LayerNorm, GPTModel, generate_text_simple" --> D_code;
    E -- "generate, train_model_simple" --> E_code;
    F -- "SpamDataset, train_classifier_simple" --> F_code;
    G -- "InstructionDataset, query_model" --> G_code;
    J -- "GPTModel (KV), generate_text_simple (KV)" --> J_code;
    L -- "Llama3Model, Llama3Tokenizer" --> L_code;
    M -- "Qwen3Model, Qwen3Tokenizer" --> M_code;
```
Sources:
- [pkg/llms_from_scratch/README.md:3-3]()
- [pkg/llms_from_scratch/README.md:14-21]()
- [pkg/llms_from_scratch/README.md:49-175]()