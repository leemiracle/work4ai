<!-- source: DeepWiki mcp.deepwiki.com · repo rasbt/LLMs-from-scratch · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [ch01/README.md](ch01/README.md)
- [ch01/reading-recommendations.md](ch01/reading-recommendations.md)
- [ch04/07_moe/README.md](ch04/07_moe/README.md)
- [ch05/19_cpu_mps_differences/1_cpu_mps_random_generator.ipynb](ch05/19_cpu_mps_differences/1_cpu_mps_random_generator.ipynb)
- [ch05/19_cpu_mps_differences/README.md](ch05/19_cpu_mps_differences/README.md)
- [ch05/README.md](ch05/README.md)

</details>





## Purpose and Scope

This repository provides a complete, from-scratch implementation of large language models (LLMs), serving as the official code companion to the book "Build a Large Language Model (From Scratch)" by Sebastian Raschka. The codebase progresses systematically from foundational concepts (tokenization, embeddings) through core transformer architectures (GPT-2) to modern production models (Llama3, Qwen3, Gemma, Olmo) and advanced training techniques (instruction finetuning, preference optimization).

The implementation philosophy emphasizes educational clarity over production optimization, with code designed to be readable and self-contained while remaining compatible with pretrained weights from HuggingFace and OpenAI.

For environment setup instructions, see [Getting Started](#2). For specific model architectures, see [Model Architectures](#5). For training procedures, see [Training Pipeline](#6). For finetuning applications, see [Fine-tuning](#7).

**Sources:** [README.md:1-258]()

## Repository Structure and Learning Path

The repository is organized into chapter-based directories that follow the book's pedagogical sequence. Each chapter builds upon previous concepts, culminating in a complete LLM implementation and deployment pipeline.

### Chapter-to-Code Mapping

```mermaid
graph TB
    subgraph "Ch02: Text Processing"
        Ch02["ch02/01_main-chapter-code/"]
        Ch02 --> DataLoader["dataloader.ipynb"]
        Ch02 --> BPE["05_bpe-from-scratch/"]
        Ch02 --> GPTDataset["GPTDatasetV1 class"]
    end
    
    subgraph "Ch03: Attention Mechanisms"
        Ch03["ch03/01_main-chapter-code/"]
        Ch03 --> MHA["multihead-attention.ipynb"]
        Ch03 --> CausalAttn["CausalAttention class"]
        Ch03 --> MultiHead["MultiHeadAttention class"]
    end
    
    subgraph "Ch04: Implementing a GPT Model"
        Ch04["ch04/01_main-chapter-code/"]
        Ch04 --> GPTCode["gpt.py"]
        Ch04 --> GPTModel["GPTModel class"]
        Ch04 --> TransformerBlock["TransformerBlock class"]
        Ch04 --> LayerNorm["LayerNorm class"]
        Ch04 --> FeedForward["FeedForward class"]
    end
    
    subgraph "Ch05: Pretraining on Unlabeled Data"
        Ch05["ch05/01_main-chapter-code/"]
        Ch05 --> Train["gpt_train.py"]
        Ch05 --> Generate["gpt_generate.py"]
        Ch05 --> Download["gpt_download.py"]
        Ch05 --> LoadWeights["load_weights_into_gpt function"]
    end
    
    subgraph "Ch06: Finetuning for Text Classification"
        Ch06["ch06/01_main-chapter-code/"]
        Ch06 --> ClassFT["gpt_class_finetune.py"]
        Ch06 --> GPTClassifier["replace_linear_with_lora function"]
    end
    
    subgraph "Ch07: Finetuning to Follow Instructions"
        Ch07["ch07/01_main-chapter-code/"]
        Ch07 --> InstFT["gpt_instruction_finetuning.py"]
        Ch07 --> Ollama["ollama_evaluate.py"]
        Ch07 --> DPO["04_preference-tuning-with-dpo/"]
    end
    
    Ch02 --> Ch03
    Ch03 --> Ch04
    Ch04 --> Ch05
    Ch05 --> Ch06
    Ch05 --> Ch07
```

**Sources:** [README.md:63-78]()

### Configuration and Model Variants

The base GPT implementation uses a configuration dictionary pattern that scales from 124M to 1558M parameters:

```mermaid
graph LR
    subgraph "GPT_CONFIG_124M"
        Config["vocab_size: 50257<br/>context_length: 1024<br/>emb_dim: 768<br/>n_heads: 12<br/>n_layers: 12<br/>drop_rate: 0.1<br/>qkv_bias: False"]
    end
    
    Config --> Small["GPTModel 124M<br/>ch04/01_main-chapter-code/gpt.py"]
    Config --> Medium["355M variant<br/>emb_dim: 1024<br/>n_layers: 24<br/>n_heads: 16"]
    Config --> Large["774M variant<br/>emb_dim: 1280<br/>n_layers: 36<br/>n_heads: 20"]
    Config --> XL["1558M variant<br/>emb_dim: 1600<br/>n_layers: 48<br/>n_heads: 25"]
```

**Sources:** [README.md:70]()

## Core Architecture Components

### GPTModel Class Hierarchy

The `GPTModel` implementation in [ch04/01_main-chapter-code/gpt.py]() follows a modular design with distinct components for embeddings, transformer blocks, and output projection:

```mermaid
graph TB
    GPTModel["GPTModel<br/>ch04/01_main-chapter-code/gpt.py"]
    GPTModel --> TokEmb["tok_emb: nn.Embedding<br/>vocab_size × emb_dim"]
    GPTModel --> PosEmb["pos_emb: nn.Embedding<br/>context_length × emb_dim"]
    GPTModel --> DropEmb["drop_emb: nn.Dropout"]
    GPTModel --> TrfBlocks["trf_blocks: nn.Sequential<br/>n_layers × TransformerBlock"]
    GPTModel --> FinalNorm["final_norm: LayerNorm"]
    GPTModel --> OutHead["out_head: nn.Linear<br/>emb_dim → vocab_size"]
    
    TrfBlocks --> TB["TransformerBlock"]
    TB --> Att["att: MultiHeadAttention"]
    TB --> FF["ff: FeedForward"]
    TB --> Norm1["norm1: LayerNorm"]
    TB --> Norm2["norm2: LayerNorm"]
    TB --> DropShortcut["drop_shortcut: nn.Dropout"]
    
    Att --> WQuery["W_query: nn.Linear"]
    Att --> WKey["W_key: nn.Linear"]
    Att --> WValue["W_value: nn.Linear"]
    Att --> OutProj["out_proj: nn.Linear"]
    
    FF --> Layers["layers: nn.Sequential"]
    Layers --> Linear1["Linear emb_dim → 4×emb_dim"]
    Layers --> GELU["GELU activation"]
    Layers --> Linear2["Linear 4×emb_dim → emb_dim"]
```

**Sources:** [README.md:70]()

### Attention Mechanism Implementations

The repository provides multiple attention implementations with increasing efficiency:

```mermaid
graph LR
    subgraph "Attention Variants"
        Base["CausalAttention<br/>ch03/"]
        MHA["MultiHeadAttention<br/>ch04/01_main-chapter-code/gpt.py"]
        GQA["GroupedQueryAttention<br/>ch04/04_gqa/"]
        MLA["MultiHeadLatentAttention<br/>ch04/05_mla/"]
        SWA["SlidingWindowAttention<br/>ch04/06_swa/"]
        DeltaNet["GatedDeltaNet<br/>ch04/08_deltanet/"]
    end
    
    Base --> MHA
    MHA --> GQA
    MHA --> MLA
    MHA --> SWA
    MHA --> DeltaNet
```

The `MultiHeadAttention` class uses scaled dot-product attention with causal masking:
- Query/Key/Value projections: `W_query`, `W_key`, `W_value` ([README.md:69]())
- Attention computation: `attn_scores = queries @ keys.transpose(2, 3)`
- Causal mask application: `mask_bool` buffer registered in `__init__`
- Output projection: `out_proj` combines attention heads

**Sources:** [README.md:69]()

## Data Processing Pipeline

### Tokenization and Dataset Construction

The data processing flow transforms raw text into batched tensors suitable for training:

```mermaid
graph LR
    RawText["Raw Text<br/>the-verdict.txt"]
    RawText --> Tokenizer["tiktoken.get_encoding('gpt2')<br/>BPE tokenizer<br/>vocab_size: 50257"]
    Tokenizer --> Dataset["GPTDatasetV1<br/>ch02/01_main-chapter-code/"]
    Dataset --> Sliding["Sliding window chunking<br/>stride = context_length"]
    Sliding --> DataLoader["create_dataloader_v1<br/>batch_size, shuffle, num_workers"]
    DataLoader --> Batches["Input batch: [B, T]<br/>Target batch: [B, T]<br/>T = context_length"]
    
    Batches --> Model["GPTModel.forward"]
    Model --> Logits["logits: [B, T, vocab_size]"]
```

The `GPTDatasetV1` class implements the sliding window approach:
- Input sequence: tokens `[i:i+max_length]`
- Target sequence: tokens `[i+1:i+max_length+1]` (next-token prediction)
- Stride controls overlap between consecutive samples

**Sources:** [README.md:67]()

### Token and Position Embeddings

The embedding layer combines token and position information:

```python
# From GPTModel.forward()
tok_embeds = self.tok_emb(in_idx)              # [batch_size, seq_len, emb_dim]
pos_embeds = self.pos_emb(torch.arange(seq_len))  # [seq_len, emb_dim]
x = tok_embeds + pos_embeds                     # Broadcast addition
x = self.drop_emb(x)                            # Apply dropout
```

**Sources:** [README.md:70]()

## Training Implementation

### Training Loop Structure

The `train_model_simple` function in [ch05/01_main-chapter-code/gpt_train.py:75-109]() implements the core training loop:

```mermaid
graph TB
    Start["train_model_simple<br/>ch05/01_main-chapter-code/gpt_train.py"]
    Start --> InitTracking["Initialize:<br/>train_losses = []<br/>val_losses = []<br/>tokens_seen = 0"]
    InitTracking --> EpochLoop["for epoch in range(num_epochs)"]
    
    EpochLoop --> BatchLoop["for input_batch, target_batch in train_loader"]
    BatchLoop --> ZeroGrad["optimizer.zero_grad()"]
    ZeroGrad --> CalcLoss["loss = calc_loss_batch<br/>CrossEntropyLoss"]
    CalcLoss --> Backward["loss.backward()"]
    Backward --> Step["optimizer.step()"]
    Step --> UpdateTokens["tokens_seen += input_batch.numel()"]
    
    UpdateTokens --> CheckEval{{"global_step % eval_freq == 0"}}
    CheckEval -->|Yes| Evaluate["evaluate_model<br/>train_loss, val_loss"]
    Evaluate --> AppendLoss["Append to train_losses, val_losses"]
    AppendLoss --> NextBatch
    CheckEval -->|No| NextBatch["Next batch"]
    
    NextBatch --> BatchLoop
    BatchLoop -->|Done| GenSample["generate_and_print_sample"]
    GenSample --> EpochLoop
    
    EpochLoop -->|Done| Return["Return train_losses, val_losses, tokens_seen"]
```

**Sources:** [README.md:71]()

### Loss Calculation

The `calc_loss_batch` function implements cross-entropy loss over all token positions:

```python
# ch05/01_main-chapter-code/gpt_train.py:28-32
def calc_loss_batch(input_batch, target_batch, model, device):
    input_batch, target_batch = input_batch.to(device), target_batch.to(device)
    logits = model(input_batch)  # [B, T, vocab_size]
    loss = torch.nn.functional.cross_entropy(
        logits.flatten(0, 1),      # [B*T, vocab_size]
        target_batch.flatten()      # [B*T]
    )
    return loss
```

The flattening operation reshapes predictions and targets to compute per-token loss across the entire batch.

**Sources:** [README.md:71]()

## Weight Loading and Model Conversion

### Pretrained Weight Loading Pipeline

The repository provides utilities to load pretrained GPT-2 weights from OpenAI:

```mermaid
graph LR
    Download["download_and_load_gpt2<br/>ch05/01_main-chapter-code/gpt_download.py"]
    Download --> HFHub["Download from HuggingFace<br/>.ckpt.data, .ckpt.index, .ckpt.meta"]
    HFHub --> TFLoad["Load TensorFlow checkpoint<br/>tf.train.load_checkpoint"]
    TFLoad --> ParamsDict["params dict<br/>Key: layer names<br/>Value: numpy arrays"]
    
    ParamsDict --> LoadFunc["load_weights_into_gpt<br/>ch05/01_main-chapter-code/gpt_generate.py"]
    LoadFunc --> Assign["Assign to GPTModel<br/>tok_emb.weight<br/>pos_emb.weight<br/>trf_blocks[i].att.W_query.weight<br/>..."]
    Assign --> Transpose["Transpose shapes<br/>TF [vocab, emb] → PyTorch [emb, vocab]"]
```

The weight mapping handles naming convention differences between OpenAI's TensorFlow implementation and the PyTorch reimplementation.

**Sources:** [README.md:71]()

## Alternative Architectures

### Modern LLM Implementations

The repository includes complete implementations of production architectures:

```mermaid
graph TB
    GPT["GPT-2 Base<br/>ch04/01_main-chapter-code/gpt.py<br/>Standard MHA + GELU"]
    
    Llama["Llama 3.2<br/>ch05/07_gpt_to_llama/<br/>RMSNorm + SwiGLU + RoPE + GQA"]
    
    Qwen["Qwen3<br/>ch05/11_qwen3/<br/>Base: 0.6B-32B<br/>MoE: 30B-A3B (128 experts)<br/>Next: Hybrid DeltaNet"]
    
    Gemma["Gemma 3 / Gemma 4<br/>ch05/12_gemma3/<br/>ch05/17_gemma4/<br/>Similar to Llama3"]
    
    Olmo["Olmo 3<br/>ch05/13_olmo3/<br/>Open research model"]
    
    GPT --> Llama
    GPT --> Qwen
    GPT --> Gemma
    GPT --> Olmo
```

Each implementation provides:
- Architecture-specific configuration classes
- Weight loading from HuggingFace Hub (`.safetensors` format)
- Tokenizer compatibility (`tokenizer.json`)
- Text generation functions adapted for the architecture

**Sources:** [ch05/README.md:30-34](), [ch05/README.md:31-33](), [ch05/README.md:34]()

### Attention Mechanism Variants

Modern architectures use optimized attention mechanisms:

| Variant | File Path | Key Feature | Complexity |
|---------|-----------|-------------|------------|
| Multi-Head Attention (MHA) | `ch03/01_main-chapter-code/` | Standard attention | O(n²) |
| Grouped-Query Attention (GQA) | `ch04/04_gqa/` | Share K/V across head groups | O(n²), reduced KV cache |
| Multi-Head Latent Attention (MLA) | `ch04/05_mla/` | Low-rank KV compression | O(n²), compressed KV |
| Sliding Window Attention (SWA) | `ch04/06_swa/` | Local context only | O(n×window) |
| Gated DeltaNet | `ch04/08_deltanet/` | Linear recurrent attention | O(n) |

**Sources:** [ch04/07_moe/README.md:1-144]()

## Fine-tuning Approaches

### Classification Fine-tuning

The classification fine-tuning workflow ([ch06/01_main-chapter-code/gpt_class_finetune.py]()) adapts GPT for binary/multi-class tasks:

```mermaid
graph TB
    Pretrained["Pretrained GPTModel<br/>Load from model.pth"]
    Pretrained --> Modify["Modify architecture"]
    
    Modify --> ReplaceHead["Replace out_head<br/>nn.Linear(emb_dim, num_classes)"]
    Modify --> LastToken["Extract last token output<br/>logits[:, -1, :]"]
    
    ReplaceHead --> Freeze{{"Layer freezing strategy"}}
    Freeze -->|last_layer| FreezeLL["Freeze all except out_head"]
    Freeze -->|last_block| FreezeLB["Freeze all except final TransformerBlock"]
    Freeze -->|all| FreezeAll["Train all parameters"]
    
    FreezeLL --> Train["Fine-tune on labeled data<br/>calc_loss_batch with new labels"]
    FreezeLB --> Train
    FreezeAll --> Train
```

**Sources:** [README.md:72]()

### Instruction Fine-tuning

Instruction fine-tuning ([ch07/01_main-chapter-code/gpt_instruction_finetuning.py]()) formats data as instruction-response pairs:

```mermaid
graph LR
    Dataset["InstructionDataset<br/>JSON format"]
    Dataset --> Format["Alpaca format<br/>###Instruction:\\n...###Response:\\n..."]
    Format --> Masking["Prompt masking<br/>Zero loss on instruction tokens"]
    
    Masking --> Collate["custom_collate_fn<br/>Pad sequences<br/>Create attention masks"]
    Collate --> Loader["DataLoader"]
    Loader --> Train["train_model_simple<br/>Only compute loss on response tokens"]
```

The key difference from pretraining is selective loss computation using masks that exclude instruction tokens from gradient updates.

**Sources:** [README.md:72]()

### Parameter-Efficient Fine-tuning (LoRA)

The LoRA implementation ([README.md:73]()) adds low-rank adaptation matrices:

```mermaid
graph TB
    Linear["Original nn.Linear<br/>weight: [out_features, in_features]"]
    Linear --> LoRALayer["LoRALayer wrapper"]
    
    LoRALayer --> Frozen["Frozen: original.weight"]
    LoRALayer --> A["Trainable: A [in_features, rank]"]
    LoRALayer --> B["Trainable: B [rank, out_features]"]
    LoRALayer --> Alpha["Scaling: alpha / rank"]
    
    Frozen --> Forward["forward(x):<br/>original(x) + alpha/rank * (x @ A @ B)"]
    A --> Forward
    B --> Forward
    Alpha --> Forward
```

Typical configuration: `rank=8`, `alpha=16`, resulting in ~0.1% trainable parameters compared to full fine-tuning.

**Sources:** [README.md:73]()

## Testing and Quality Assurance

### CI/CD Pipeline Structure

The repository employs comprehensive automated testing across multiple platforms:

```mermaid
graph TB
    Trigger["Git push / Pull request"]
    
    Trigger --> LinuxUV[".github/workflows/<br/>basic-tests-linux-uv.yml"]
    Trigger --> WindowsUVPip[".github/workflows/<br/>basic-tests-windows-uv-pip.yml"]
    Trigger --> MacOSUV[".github/workflows/<br/>basic-tests-macos-uv.yml"]
    
    LinuxUV --> Matrix["Test matrix:<br/>Python 3.10, 3.11, 3.12, 3.13<br/>PyTorch 2.3.0, 2.5.0+<br/>uv / pip / pixi"]
    WindowsUVPip --> Matrix
    MacOSUV --> Matrix
    
    Matrix --> Tests["Test suites"]
    Tests --> Pytest["pytest<br/>Unit tests"]
    Tests --> NBVal["nbval<br/>Notebook validation"]
    Tests --> Ruff["ruff<br/>PEP8 linting"]
    Tests --> Codespell["codespell<br/>Spelling check"]
    Tests --> Links["pytest --check-links<br/>URL validation"]
```

**Sources:** [README.md:57-59]()

### Package Structure

The repository provides an installable Python package:

```
pkg/
├── llms_from_scratch/
│   ├── __init__.py
│   ├── gpt.py            # GPTModel, TransformerBlock
│   ├── attention.py      # MultiHeadAttention variants
│   ├── dataset.py        # GPTDatasetV1, create_dataloader_v1
│   └── training.py       # train_model_simple, calc_loss_batch
└── pyproject.toml        # Package metadata
```

Installation: `pip install -e .` enables importing modules directly without modifying PYTHONPATH.

**Sources:** [README.md:233]()

## Environment Setup Options

The repository supports multiple environment managers to accommodate different workflows:

| Manager | Installation | Use Case |
|---------|--------------|----------|
| `uv` | `uv pip install -r requirements.txt` | Fast, recommended |
| `conda`/`mamba` | `conda env create -f environment.yml` | Traditional, isolated |
| `Docker` | `docker build -t llm-scratch .` | Containerized |
| `pixi` | `pixi install` | Polyglot dependencies |

All configurations install core dependencies:
- `torch>=2.3.0`: Neural network framework
- `tiktoken>=0.7.0`: BPE tokenizer
- `matplotlib>=3.9.0`: Plotting utilities
- `tqdm>=4.66.0`: Progress bars

**Sources:** [README.md:52](), [.gitignore:299-303]()

---

This overview establishes the foundational structure of the LLMs-from-scratch repository. For detailed implementation specifics, consult the individual chapter-specific wiki pages referenced throughout this document.

---

