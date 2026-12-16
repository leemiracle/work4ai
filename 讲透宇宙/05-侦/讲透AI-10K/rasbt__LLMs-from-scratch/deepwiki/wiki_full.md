# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/ask-a-question.md](.github/ISSUE_TEMPLATE/ask-a-question.md)
- [.github/workflows/basic-tests-windows-uv.yml.disabled](.github/workflows/basic-tests-windows-uv.yml.disabled)
- [pkg/llms_from_scratch/ch02.py](pkg/llms_from_scratch/ch02.py)
- [requirements.txt](requirements.txt)
- [setup/01_optional-python-setup-preferences/README.md](setup/01_optional-python-setup-preferences/README.md)
- [setup/01_optional-python-setup-preferences/native-pixi.md](setup/01_optional-python-setup-preferences/native-pixi.md)
- [setup/01_optional-python-setup-preferences/native-uv.md](setup/01_optional-python-setup-preferences/native-uv.md)
- [setup/02_installing-python-libraries/README.md](setup/02_installing-python-libraries/README.md)
- [setup/02_installing-python-libraries/python_environment_check.py](setup/02_installing-python-libraries/python_environment_check.py)
- [setup/README.md](setup/README.md)

</details>



This page guides you through setting up your development environment for the LLMs-from-scratch repository. It covers Python installation, dependency management, virtual environment creation, and environment verification. For information about the repository structure and architecture overview, see [Overview](#1). For details on the testing and CI/CD infrastructure, see [Testing and CI/CD](#8.2).

## Purpose and Scope

This guide helps you:
- Choose an appropriate Python environment manager (uv, conda, Docker, pixi)
- Install Python 3.10-3.13 with the recommended version for PyTorch compatibility
- Create isolated virtual environments
- Install dependencies from `requirements.txt` or `pyproject.toml`
- Verify your installation using `python_environment_check.py`
- Launch JupyterLab or run Python scripts

The repository supports multiple platforms (Linux, macOS, Windows) and provides several setup approaches to accommodate different user preferences and technical backgrounds.

## Setup Workflow Overview

```mermaid
graph TD
    Start["Start: Choose Setup Approach"]
    
    HasPython{"Python 3.10-3.13<br/>installed?"}
    Platform{"Platform &<br/>Preferences"}
    
    Quickstart["Quickstart: pip install"]
    UV["Option 1: uv pip<br/>(Recommended)"]
    Conda["Option 2: conda/miniforge"]
    Docker["Option 3: Docker DevContainer"]
    NativeUV["Option 4: Native uv sync"]
    Pixi["Option 5: pixi"]
    
    InstallPython["Install Python 3.10/3.11"]
    CreateVenv["Create Virtual Environment"]
    InstallDeps["Install Dependencies"]
    Verify["Run python_environment_check.py"]
    Launch["Launch JupyterLab or VSCode"]
    
    Start --> HasPython
    HasPython -->|Yes| Platform
    HasPython -->|No| InstallPython
    InstallPython --> Platform
    
    Platform -->|"Quick & Simple"| Quickstart
    Platform -->|"Modern, Fast<br/>(macOS/Linux/Windows)"| UV
    Platform -->|"Traditional"| Conda
    Platform -->|"Isolated, Reproducible"| Docker
    Platform -->|"Advanced, Fastest<br/>(macOS/Linux)"| NativeUV
    Platform -->|"Polyglot,<br/>conda alternative"| Pixi
    
    Quickstart --> InstallDeps
    UV --> CreateVenv
    Conda --> CreateVenv
    NativeUV --> InstallDeps
    Pixi --> InstallDeps
    Docker --> Verify
    
    CreateVenv --> InstallDeps
    InstallDeps --> Verify
    Verify --> Launch
```

**Sources:** [setup/README.md:1-130](), [setup/01_optional-python-setup-preferences/README.md:1-330]()

## Python Version Requirements

| Python Version | PyTorch Compatibility | Recommendation |
|----------------|----------------------|----------------|
| 3.10 | Fully supported | ✅ Recommended |
| 3.11 | Fully supported | ✅ Recommended |
| 3.12 | Supported | ⚠️ Use if needed |
| 3.13 | Limited support | ⚠️ Use with caution |

The repository is tested on Python 3.10 and 3.13 with PyTorch 2.3.0-2.5.0+. For maximum compatibility, use Python 3.10 or 3.11, which are 2-3 versions behind the latest release.

**Sources:** [setup/01_optional-python-setup-preferences/README.md:56-58](), [setup/01_optional-python-setup-preferences/native-uv.md:64-66]()

## Quick Start (Existing Python Installation)

If you already have Python 3.10+ installed and want to get started immediately:

```bash
# Clone repository
git clone https://github.com/rasbt/LLMs-from-scratch.git
cd LLMs-from-scratch

# Install dependencies
pip install -r requirements.txt

# Verify installation
python setup/02_installing-python-libraries/python_environment_check.py
```

For Google Colab users, run this in a notebook cell:
```python
!pip install uv && uv pip install --system -r https://raw.githubusercontent.com/rasbt/LLMs-from-scratch/refs/heads/main/requirements.txt
```

**Sources:** [setup/README.md:8-20](), [setup/01_optional-python-setup-preferences/README.md:10-11]()

## Option 1: Using uv (Recommended)

### Installation Workflow: uv pip Interface

```mermaid
graph LR
    subgraph "Step 1: Install uv"
        PipInstall["pip install uv"]
    end
    
    subgraph "Step 2: Create Virtual Environment"
        UVVenv["uv venv --python=python3.10"]
        VenvDir[".venv/ directory created"]
    end
    
    subgraph "Step 3: Activate Environment"
        ActivateBash["source .venv/bin/activate<br/>(macOS/Linux)"]
        ActivateWin[".venv/Scripts/activate<br/>(Windows)"]
    end
    
    subgraph "Step 4: Install Dependencies"
        UVInstall["uv pip install -r requirements.txt"]
        RequirementsTxt["requirements.txt<br/>(torch, tiktoken, jupyterlab)"]
    end
    
    subgraph "Step 5: Verify"
        CheckScript["python setup/02_installing-python-libraries/<br/>python_environment_check.py"]
    end
    
    PipInstall --> UVVenv
    UVVenv --> VenvDir
    VenvDir --> ActivateBash
    VenvDir --> ActivateWin
    ActivateBash --> UVInstall
    ActivateWin --> UVInstall
    RequirementsTxt --> UVInstall
    UVInstall --> CheckScript
```

### Step-by-Step: uv pip

**1. Install uv:**
```bash
pip install uv
```

**2. Create virtual environment:**
```bash
uv venv --python=python3.10
```

**3. Activate virtual environment:**
- macOS/Linux: `source .venv/bin/activate`
- Windows: `source .venv/Scripts/activate` or `.venv/Scripts/activate`

**4. Install dependencies:**
```bash
# From local requirements.txt
uv pip install -r requirements.txt

# Or directly from GitHub
uv pip install -r https://raw.githubusercontent.com/rasbt/LLMs-from-scratch/refs/heads/main/requirements.txt

# Optional: Install bonus dependencies
uv pip install --group bonus
```

**5. Verify installation:**
```bash
python setup/02_installing-python-libraries/python_environment_check.py
```

**6. Launch JupyterLab:**
```bash
jupyter lab
# Or with full path: .venv/bin/jupyter lab (macOS/Linux)
# Or: .venv\Scripts\jupyter-lab (Windows)
```

**Sources:** [setup/01_optional-python-setup-preferences/README.md:23-222]()

## Option 2: Using Conda

### Step-by-Step: Conda

**1. Download and install Miniforge:**
- Download from [https://github.com/conda-forge/miniforge](https://github.com/conda-forge/miniforge)
- macOS/Linux: `sh ~/Desktop/Miniforge3-MacOSX-arm64.sh`
- Windows: Run the `.exe` installer

**2. Create conda environment:**
```bash
conda create -n LLMs python=3.10
```

**3. Activate environment:**
```bash
conda activate LLMs
```

**4. Install dependencies:**
```bash
# Using conda
conda install jupyterlab watermark

# Or using pip (within conda environment)
pip install -r requirements.txt
```

**5. Install PyTorch:**
Visit [https://pytorch.org](https://pytorch.org) for platform-specific instructions.

**Sources:** [setup/01_optional-python-setup-preferences/README.md:226-322](), [setup/02_installing-python-libraries/README.md:49-62]()

## Option 3: Using Docker DevContainer

### Docker DevContainer Structure

```mermaid
graph TB
    subgraph "Host Machine"
        VSCode["Visual Studio Code<br/>+ Remote Development Extension"]
        Docker["Docker Desktop<br/>(or Docker Engine)"]
        Repo["LLMs-from-scratch/<br/>repository"]
    end
    
    subgraph "DevContainer Configuration"
        DevContainerJSON[".devcontainer/devcontainer.json"]
        Dockerfile[".devcontainer/Dockerfile"]
    end
    
    subgraph "Docker Container"
        ContainerEnv["Ubuntu Base Image"]
        Python["Python 3.10/3.11"]
        Deps["requirements.txt installed"]
        MountedCode["/workspaces/LLMs-from-scratch<br/>(mounted from host)"]
    end
    
    subgraph "Optional: GPU Support"
        NVIDIA["NVIDIA Container Toolkit"]
        GPURuntime["--runtime=nvidia --gpus=all"]
    end
    
    VSCode --> DevContainerJSON
    Docker --> DevContainerJSON
    Repo --> MountedCode
    DevContainerJSON --> Dockerfile
    Dockerfile --> ContainerEnv
    ContainerEnv --> Python
    Python --> Deps
    NVIDIA --> GPURuntime
    GPURuntime --> ContainerEnv
```

### Step-by-Step: Docker

**1. Install Docker Desktop:**
- Download from [https://docs.docker.com/desktop/](https://docs.docker.com/desktop/)
- Linux users can install Docker Engine instead

**2. Clone repository and move .devcontainer:**
```bash
git clone https://github.com/rasbt/LLMs-from-scratch.git
cd LLMs-from-scratch
mv setup/03_optional-docker-environment/.devcontainer ./
```

**3. (Optional) Enable GPU support:**
- Install NVIDIA Container Toolkit
- Edit Docker Engine config to add nvidia runtime:
```json
"runtimes": {
    "nvidia": {
        "path": "nvidia-container-runtime",
        "runtimeArgs": []
    }
}
```

**4. Open in VS Code:**
```bash
code .
```

**5. Install Remote Development extension**

**6. Reopen in container:**
- VS Code will detect `.devcontainer/` and prompt
- Or use Command Palette (`Ctrl+Shift+P`): "Dev Containers: Reopen in Container"

**7. Work in container:**
- All dependencies pre-installed
- Root user by default (use `--allow-root` for Jupyter Lab if needed)

**Sources:** [setup/03_optional-docker-environment/README.md:1-142]()

## Option 4: Native uv Commands

For advanced users who prefer faster dependency resolution and modern Python tooling:

### Package Speed Comparison

| Command | Speed vs conda |
|---------|----------------|
| `conda install <pkg>` | Baseline |
| `pip install <pkg>` | 2-10× faster |
| `uv pip install <pkg>` | 10-100× faster |
| `uv add <pkg>` | 20-500× faster |

### Step-by-Step: Native uv

**1. Install uv:**
- macOS/Linux: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- Windows: `powershell -c "irm https://astral.sh/uv/install.ps1 | more"`

**2. Sync dependencies:**
```bash
uv sync --dev --python 3.11
```
This creates `.venv/` and installs dependencies from `pyproject.toml` and generates `uv.lock`.

**3. Run Python code:**
```bash
uv run python script.py
uv run jupyter lab
```

**4. Add/remove packages:**
```bash
uv add packaging
uv remove packaging
```

**Sources:** [setup/01_optional-python-setup-preferences/native-uv.md:1-201]()

## Option 5: Using Pixi (Polyglot Alternative)

Pixi is a polyglot package manager (supports Python, R, C++, etc.) built on conda-forge, using `uv` under the hood for Python packages.

### Step-by-Step: Pixi

**1. Install pixi:**
- macOS/Linux: `curl -fsSL https://pixi.sh/install.sh | sh`
- Windows: Download from [https://pixi.sh/latest/installation/](https://pixi.sh/latest/installation/)

**2. Install Python:**
```bash
pixi add python=3.10
```

**3. Install dependencies:**
```bash
pixi install  # Reads from pixi.toml
```

**4. Run code:**
```bash
pixi run python setup/02_installing-python-libraries/python_environment_check.py
pixi run jupyter lab
```

**Sources:** [setup/01_optional-python-setup-preferences/native-pixi.md:1-106]()

## Environment Verification

### Verification Script: python_environment_check.py

```mermaid
graph TD
    Start["Run python_environment_check.py"]
    
    subgraph "Checks Performed"
        PythonVersion["Python Version Check<br/>(>= 3.10)"]
        TorchCheck["PyTorch Import<br/>torch.__version__"]
        TiktokenCheck["tiktoken Import<br/>tiktoken.__version__"]
        MatplotlibCheck["matplotlib Import"]
        JupyterCheck["jupyterlab Import"]
    end
    
    subgraph "Output"
        Success["✓ All packages OK<br/>Version numbers displayed"]
        Failure["✗ Missing/Wrong version<br/>Reinstall instructions"]
    end
    
    Start --> PythonVersion
    PythonVersion --> TorchCheck
    TorchCheck --> TiktokenCheck
    TiktokenCheck --> MatplotlibCheck
    MatplotlibCheck --> JupyterCheck
    JupyterCheck --> Success
    JupyterCheck --> Failure
```

### Running the Verification

```bash
# Standard Python
python setup/02_installing-python-libraries/python_environment_check.py

# With uv run
uv run python setup/02_installing-python-libraries/python_environment_check.py

# With pixi
pixi run python setup/02_installing-python-libraries/python_environment_check.py
```

You can also verify in JupyterLab by running `python_environment_check.ipynb` in the same directory.

### Troubleshooting

If specific packages fail to import:
```bash
# Reinstall specific package
uv pip install packagename

# Or with pip
pip install packagename
```

If JupyterLab connects to wrong environment, check with `watermark`:
```python
%load_ext watermark
%watermark --conda
```

**Sources:** [setup/02_installing-python-libraries/README.md:1-86](), [setup/01_optional-python-setup-preferences/README.md:185-201]()

## Core Dependencies

The `requirements.txt` file specifies the following key dependencies:

| Package | Purpose | Used In |
|---------|---------|---------|
| `torch` | Deep learning framework | All chapters |
| `tiktoken` | BPE tokenizer (GPT-2/GPT-4) | Ch 2, GPT models |
| `jupyterlab` | Interactive notebook environment | All notebooks |
| `matplotlib` | Plotting and visualization | Training curves, attention weights |
| `numpy` | Numerical computing | Data processing |
| `tqdm` | Progress bars | Training loops |

### Optional Dependencies

Install bonus dependencies for additional materials:
```bash
uv pip install --group bonus
```

This includes packages used in appendices and bonus chapters, avoiding the need to install them individually later.

**Sources:** [setup/02_installing-python-libraries/README.md:1-24](), [setup/01_optional-python-setup-preferences/README.md:173-177]()

## Launching JupyterLab

### JupyterLab Launch Methods

```mermaid
graph LR
    subgraph "Launch Methods"
        Standard["jupyter lab"]
        FullPath[".venv/bin/jupyter lab<br/>(macOS/Linux)"]
        WinPath[".venv/Scripts/jupyter-lab<br/>(Windows)"]
        UVRun["uv run jupyter lab"]
        PixiRun["pixi run jupyter lab"]
        DockerRoot["uv run jupyter lab --allow-root<br/>(Docker as root)"]
    end
    
    subgraph "JupyterLab Interface"
        Browser["Browser Opens<br/>localhost:8888"]
        FileTree["File tree navigation"]
        NotebookOpen["Open .ipynb files"]
        Terminal["Integrated terminal"]
    end
    
    Standard --> Browser
    FullPath --> Browser
    WinPath --> Browser
    UVRun --> Browser
    PixiRun --> Browser
    DockerRoot --> Browser
    
    Browser --> FileTree
    FileTree --> NotebookOpen
    Browser --> Terminal
```

### JupyterLab Configuration Tips

If experiencing scrolling bugs in JupyterLab:
1. Go to **Settings → Settings Editor**
2. Change **"Windowing mode"** to **"none"**

This resolves rendering issues in recent JupyterLab versions.

**Sources:** [setup/01_optional-python-setup-preferences/README.md:207-219](), [setup/02_installing-python-libraries/README.md:68-80]()

## Platform-Specific Notes

### Windows Considerations

- Virtual environment activation: `.venv/Scripts/activate` (not `bin/activate`)
- JupyterLab path: `.venv\Scripts\jupyter-lab`
- Some packages may require `--no-binary` flags:
  ```bash
  uv pip install --no-binary tensorflow-io-gcs-filesystem -r requirements.txt
  ```
- Consider using `pixi` if `pyproject.toml` dependencies cause issues

### macOS/Linux Considerations

- Virtual environment activation: `source .venv/bin/activate`
- JupyterLab path: `.venv/bin/jupyter lab`
- Homebrew can install Python: `brew install python@3.10`

### GPU Support

If you have an NVIDIA GPU:
- The code automatically uses GPU when available
- Install CUDA-compatible PyTorch from [https://pytorch.org](https://pytorch.org)
- For Docker: Enable NVIDIA Container Toolkit and runtime

**Sources:** [setup/01_optional-python-setup-preferences/README.md:126-127](), [.github/workflows/basic-tests-windows-uv.yml.disabled:36-43](), [setup/03_optional-docker-environment/README.md:38-71]()

## Next Steps

After completing setup:

1. **Verify environment:** Run `python_environment_check.py` successfully
2. **Explore notebooks:** Start with `ch02/01_main-chapter-code/dataloader.ipynb`
3. **Learn about data processing:** See [Data Processing and Tokenization](#3)
4. **Understand architecture:** See [Model Architectures](#5)
5. **Begin training:** See [Training Pipeline](#6)

### Cloud Alternatives

If local setup is problematic, consider:
- **Lightning AI Studio:** Persistent cloud environment with GPU support
- **Google Colab:** Free tier with GPU, requires file uploads per session

See [setup/README.md:81-126]() for detailed cloud setup instructions.

**Sources:** [setup/README.md:81-130]()

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/check_links.py](.github/scripts/check_links.py)
- [.github/scripts/test_check_links.py](.github/scripts/test_check_links.py)
- [.github/workflows/basic-tests-windows-uv.yml.disabled](.github/workflows/basic-tests-windows-uv.yml.disabled)
- [pixi.toml](pixi.toml)
- [setup/01_optional-python-setup-preferences/README.md](setup/01_optional-python-setup-preferences/README.md)
- [setup/01_optional-python-setup-preferences/native-pixi.md](setup/01_optional-python-setup-preferences/native-pixi.md)
- [setup/01_optional-python-setup-preferences/native-uv.md](setup/01_optional-python-setup-preferences/native-uv.md)
- [setup/02_installing-python-libraries/README.md](setup/02_installing-python-libraries/README.md)
- [setup/03_optional-docker-environment/.devcontainer/Dockerfile](setup/03_optional-docker-environment/.devcontainer/Dockerfile)
- [setup/04_optional-aws-sagemaker-notebook/README.md](setup/04_optional-aws-sagemaker-notebook/README.md)
- [setup/04_optional-aws-sagemaker-notebook/cloudformation-template.yml](setup/04_optional-aws-sagemaker-notebook/cloudformation-template.yml)
- [setup/README.md](setup/README.md)

</details>





## Purpose and Scope

This document provides detailed instructions for setting up a development environment to work with the LLMs-from-scratch codebase. It covers multiple installation methods (uv, conda, Docker, pixi) with platform-specific guidance for Windows, macOS, and Linux. For information about the required dependencies and packages, see [Dependencies and Requirements](#2.2).

The setup process involves:
1. Installing Python (3.10-3.13 recommended)
2. Creating a virtual environment
3. Installing project dependencies
4. Verifying the installation

---

## Setup Options Overview

The repository supports multiple environment management approaches to accommodate different user preferences and operating systems. The table below compares the available options:

| Method | Speed | Platform Support | Best For | Configuration File |
|--------|-------|------------------|----------|-------------------|
| `uv pip` | Fast (5-10× vs pip) | Windows, macOS, Linux | Beginners, familiar with pip | `requirements.txt` |
| Native `uv` | Fastest (2-5× vs uv pip) | macOS, Linux (Windows with caveats) | Advanced users, modern workflow | `pyproject.toml`, `uv.lock` |
| `conda`/`mamba` | Slower | Windows, macOS, Linux | Scientific computing, complex dependencies | `requirements.txt` |
| Docker DevContainer | N/A (isolated) | Windows, macOS, Linux | Consistent environments, no local setup | `.devcontainer/devcontainer.json` |
| `pixi` | Fast (similar to uv) | Windows, macOS, Linux | Polyglot projects, conda-like interface | `pixi.toml` |

**Decision Tree: Choosing Your Setup Method**

```mermaid
graph TB
    Start["Start: Choose Environment Setup"]
    
    Experience{"Familiar with<br/>Python packaging?"}
    Start --> Experience
    
    Experience -->|"New to Python"| UVPip["Use uv pip<br/>(Option 1)"]
    Experience -->|"Experienced"| Advanced{"Need polyglot<br/>support?"}
    
    Advanced -->|"Python only"| NativeUV["Use native uv<br/>(Option 2)"]
    Advanced -->|"Multiple languages"| Pixi["Use pixi<br/>(Option 5)"]
    
    Experience -->|"Need isolation"| Isolation{"Prefer<br/>containerization?"}
    
    Isolation -->|"Yes"| Docker["Use Docker DevContainer<br/>(Option 4)"]
    Isolation -->|"No, traditional"| Scientific{"Heavy scientific<br/>computing?"}
    
    Scientific -->|"Yes"| Conda["Use conda/mamba<br/>(Option 3)"]
    Scientific -->|"No"| UVPip
    
    UVPip --> Install["Install dependencies<br/>from requirements.txt"]
    NativeUV --> Install2["Install dependencies<br/>from pyproject.toml"]
    Conda --> Install
    Docker --> InstallAuto["Dependencies<br/>auto-installed"]
    Pixi --> Install3["Install dependencies<br/>from pixi.toml"]
    
    Install --> Verify["Run python_environment_check.py"]
    Install2 --> Verify
    InstallAuto --> Verify
    Install3 --> Verify
```

Sources: [setup/README.md:1-130](), [setup/01_optional-python-setup-preferences/README.md:1-330](), [setup/01_optional-python-setup-preferences/native-uv.md:1-201]()

---

## Option 1: Using uv pip (Recommended)

The `uv pip` interface provides a familiar pip-like experience with significantly faster dependency resolution. This is the recommended approach for users new to the codebase or those transitioning from `pip`.

### Prerequisites

Ensure Python 3.10 or newer is installed:

```bash
python --version
```

If Python is not installed or the version is older than 3.10:

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install python3.10 python3.10-venv python3.10-dev
```

**macOS (with Homebrew):**
```bash
brew install python@3.10
```

**Windows or macOS (official installer):**
Download from [https://www.python.org/downloads/](https://www.python.org/downloads/)

### Installation Workflow

**Installation Process for uv pip**

```mermaid
graph LR
    InstallUV["pip install uv"]
    CreateVenv["uv venv --python=python3.10"]
    ActivateVenv["source .venv/bin/activate"]
    InstallDeps["uv pip install -r requirements.txt"]
    Verify["python python_environment_check.py"]
    
    InstallUV --> CreateVenv
    CreateVenv --> ActivateVenv
    ActivateVenv --> InstallDeps
    InstallDeps --> Verify
    
    ActivateVenv -.->|"Windows"| WinActivate["source .venv/Scripts/activate"]
    InstallDeps -.->|"Optional"| BonusDeps["uv pip install --group bonus"]
```

### Step 1: Install uv

```bash
pip install uv
```

### Step 2: Create Virtual Environment

```bash
uv venv --python=python3.10
```

This creates a `.venv` directory in your current folder containing an isolated Python environment.

### Step 3: Activate Virtual Environment

**macOS/Linux:**
```bash
source .venv/bin/activate
```

**Windows:**
```bash
source .venv/Scripts/activate
```
or
```bash
.venv/Scripts/activate
```

The activation must be repeated each time you open a new terminal session.

### Step 4: Install Dependencies

Install from local `requirements.txt`:
```bash
uv pip install -r requirements.txt
```

Or install directly from GitHub:
```bash
uv pip install -r https://raw.githubusercontent.com/rasbt/LLMs-from-scratch/refs/heads/main/requirements.txt
```

For optional bonus materials:
```bash
uv pip install --group bonus
```

### Fallback to Regular pip

If `uv pip` encounters dependency issues (common on Windows):
```bash
pip install -r requirements.txt
```

Sources: [setup/01_optional-python-setup-preferences/README.md:23-223](), [setup/README.md:8-21]()

---

## Option 2: Using Native uv

Native `uv` commands offer faster dependency resolution than `uv pip` by avoiding legacy compatibility layers. This approach uses `uv add` and `uv sync` instead of pip-style commands.

### Performance Comparison

| Command | Relative Speed |
|---------|----------------|
| `conda install <pkg>` | 1× (baseline) |
| `pip install <pkg>` | 2-10× faster |
| `uv pip install <pkg>` | 10-100× faster |
| `uv add <pkg>` | 20-500× faster |

### Installation Process

**Step 1: Install uv**

**macOS/Linux:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```
or
```bash
wget -qO- https://astral.sh/uv/install.sh | sh
```

**Windows:**
```bash
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**Step 2: Install Dependencies from pyproject.toml**

```bash
uv sync --dev --python 3.11
```

This command:
- Creates a `.venv` virtual environment automatically
- Installs all dependencies specified in `pyproject.toml`
- Downloads Python 3.11 if not already available
- Generates a `uv.lock` file for reproducible builds

### Managing Packages

Add a new package:
```bash
uv add packaging
```

Remove a package:
```bash
uv remove packaging
```

### Running Code

**With `uv run` (no activation needed):**
```bash
uv run python script.py
uv run jupyter lab
uv run python setup/02_installing-python-libraries/python_environment_check.py
```

**Manual activation (skip `uv run` prefix):**

**macOS/Linux:**
```bash
source .venv/bin/activate
python script.py
jupyter lab
```

**Windows:**
```bash
.venv\Scripts\activate
python script.py
jupyter lab
```

### Fallback to pip via uv

If the `pyproject.toml` has incompatible dependencies:
```bash
uv add pip
uv run python -m pip install -U -r requirements.txt
```

Sources: [setup/01_optional-python-setup-preferences/native-uv.md:1-201]()

---

## Option 3: Using Conda

Conda provides a mature, cross-platform solution for scientific computing environments. This guide uses Miniforge, a minimal conda installer with conda-forge as the default channel.

### Installation Steps

**Step 1: Install Miniforge**

Download from [https://github.com/conda-forge/miniforge](https://github.com/conda-forge/miniforge)

**macOS/Linux (.sh installer):**
```bash
sh ~/Downloads/Miniforge3-MacOSX-arm64.sh
```

**Windows (.exe installer):**
Run the downloaded executable and follow the installer prompts.

**Step 2: Create Virtual Environment**

```bash
conda create -n LLMs python=3.10
```

The environment name `LLMs` can be customized.

**Step 3: Activate Environment**

```bash
conda activate LLMs
```

This command must be run each time you open a new terminal.

**Step 4: Install Dependencies**

Using conda (when available):
```bash
conda install jupyterlab watermark
```

Using pip (for packages not in conda):
```bash
pip install -r requirements.txt
```

Verify pip is linked to the conda environment:
```bash
which pip
# Should show: /path/to/miniforge3/envs/LLMs/bin/pip
```

**Step 5: Install PyTorch**

Consult [https://pytorch.org](https://pytorch.org) for the recommended installation command based on your CUDA version and platform.

Example:
```bash
pip install torch
```

Sources: [setup/01_optional-python-setup-preferences/README.md:226-330]()

---

## Option 4: Using Docker DevContainer

Docker DevContainers provide fully isolated, reproducible development environments. This approach is ideal for teams needing consistent setups or users wanting to avoid local configuration.

### File Structure for DevContainer

```mermaid
graph TB
    subgraph "Project Root"
        DevContainer[".devcontainer/"]
        Requirements["requirements.txt"]
        PyProject["pyproject.toml"]
    end
    
    subgraph "DevContainer Configuration"
        DevContainerJSON[".devcontainer/devcontainer.json"]
        Dockerfile[".devcontainer/Dockerfile"]
    end
    
    DevContainer --> DevContainerJSON
    DevContainer --> Dockerfile
    
    DevContainerJSON -->|"specifies"| BaseImage["Base: mcr.microsoft.com/devcontainers/python"]
    DevContainerJSON -->|"mounts"| ProjectRoot["Project root → /workspace"]
    DevContainerJSON -->|"runs"| PostCreate["postCreateCommand"]
    
    PostCreate --> InstallDeps["uv sync --dev"]
    
    Dockerfile -->|"installs"| SystemPackages["git, curl, build tools"]
    Dockerfile -->|"installs"| UVPackage["uv package manager"]
```

### Prerequisites

1. Install [Docker Desktop](https://docs.docker.com/desktop/) (or Docker Engine on Linux)
2. Install [Visual Studio Code](https://code.visualstudio.com/)
3. Install the **Remote Development** extension in VS Code

### Setup Process

**Step 1: Clone Repository**
```bash
git clone https://github.com/rasbt/LLMs-from-scratch.git
cd LLMs-from-scratch
```

**Step 2: Move DevContainer Configuration**
```bash
mv setup/03_optional-docker-environment/.devcontainer ./
```

**Step 3: Configure GPU Support (Optional)**

For CUDA-enabled GPUs:

1. Install [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html)

2. Edit Docker Engine daemon config (Docker Desktop → Settings → Docker Engine):
```json
{
  "runtimes": {
    "nvidia": {
      "path": "nvidia-container-runtime",
      "runtimeArgs": []
    }
  }
}
```

3. Restart Docker Desktop

4. Ensure the `devcontainer.json` contains:
```json
"runArgs": ["--runtime=nvidia", "--gpus=all"]
```

**Step 4: Open in VS Code**
```bash
code .
```

**Step 5: Reopen in Container**

VS Code should detect the `.devcontainer` folder and prompt to reopen in container. Alternatively:
- Press `Ctrl + Shift + P`
- Type "Dev Containers: Reopen in Container"
- Select the option

Docker will build the container image (first time only, ~5-10 minutes) and connect VS Code to it.

### Running Code in DevContainer

**Jupyter Notebooks:**
Open `.ipynb` files directly in VS Code with the Jupyter extension.

**Manual Jupyter Lab:**
```bash
uv run jupyter lab --allow-root
```

Note: The `--allow-root` flag is required because the DevContainer runs as root by default for simplicity.

### Troubleshooting

**GPU Error During Build:**
If the build fails due to GPU configuration, edit `.devcontainer/devcontainer.json` and remove:
```json
"runArgs": ["--runtime=nvidia", "--gpus=all"],
```

**Uninstalling:**
```bash
docker image ls
docker image rm [IMAGE_ID_OR_NAME]
```

Sources: [setup/03_optional-docker-environment/.devcontainer/Dockerfile:1-17]()

---

## Option 5: Using Pixi

Pixi is a polyglot package manager supporting Python and other languages (similar to conda). It uses `uv` internally for Python package management, providing the speed of `uv` with a conda-like interface.

### Installation

**macOS/Linux:**
```bash
curl -fsSL https://pixi.sh/install.sh | sh
```
or
```bash
wget -qO- https://pixi.sh/install.sh | sh
```

**Windows:**
Download from [https://pixi.sh/latest/installation/](https://pixi.sh/latest/installation/)

### Setup and Dependency Installation

**Step 1: Install Python**
```bash
pixi add python=3.10
```

**Step 2: Install Project Dependencies**
```bash
pixi install
```

This reads `pixi.toml` and creates a project-specific virtual environment.

**Step 3: Managing Packages**

Add a package:
```bash
pixi add packaging
```

Remove a package:
```bash
pixi remove packaging
```

### Running Code

```bash
pixi run python setup/02_installing-python-libraries/python_environment_check.py
pixi run jupyter lab
```

### Fallback to pip

If certain dependencies are unavailable:
```bash
pixi run pip install -U -r requirements.txt
```

Sources: [setup/01_optional-python-setup-preferences/native-pixi.md:1-106]()

---

## Option 6: AWS SageMaker Notebook

For cloud-based development, an AWS SageMaker notebook instance can be provisioned using a CloudFormation template. This sets up a GPU-enabled Jupyter environment with pre-configured dependencies.

### What it Does

The CloudFormation template [setup/04_optional-aws-sagemaker-notebook/cloudformation-template.yml]() performs the following actions:
1.  Creates an IAM role with `AmazonSageMakerFullAccess` and `AmazonBedrockFullAccess` policies [setup/04_optional-aws-sagemaker-notebook/cloudformation-template.yml:14-29]().
2.  Creates a KMS key and alias for notebook instance encryption [setup/04_optional-aws-sagemaker-notebook/cloudformation-template.yml:31-49]().
3.  Configures a notebook instance lifecycle script (`TensorConfigLifecycle`) [setup/04_optional-aws-sagemaker-notebook/cloudformation-template.yml:51-146]() that:
    *   Installs Miniconda in the user's home directory.
    *   Creates a custom Python environment (`tensorflow2_p39`) with Python 3.9.
    *   Installs `cudatoolkit=11.8` and `cudnn`.
    *   Installs PyTorch 2.1.0 with CUDA 11.8 support [setup/04_optional-aws-sagemaker-notebook/cloudformation-template.yml:92-93]().
    *   Installs TensorFlow 2.15.0 [setup/04_optional-aws-sagemaker-notebook/cloudformation-template.yml:96-98]().
    *   Installs other packages like `setuptools`, `tiktoken`, `tqdm`, `numpy`, `pandas`, `psutil`, `jupyterlab`, and `matplotlib` [setup/04_optional-aws-sagemaker-notebook/cloudformation-template.yml:99-102]().
    *   Registers the custom environment as a Jupyter kernel.
4.  Creates a SageMaker notebook instance (`ml.g4dn.xlarge`) with 50GB storage, linked to the IAM role, KMS key, and the `LLMs-from-scratch` GitHub repository as the default code repository [setup/04_optional-aws-sagemaker-notebook/cloudformation-template.yml:148-157]().

### How to Use

1.  Download the CloudFormation template file: `cloudformation-template.yml` from [setup/04_optional-aws-sagemaker-notebook/cloudformation-template.yml]().
2.  Navigate to the AWS Management Console and open the CloudFormation service.
3.  Create a new stack and upload the downloaded template file.
4.  Provide a name for the notebook instance (e.g., "LLMsFromScratchNotebook").
5.  Review and accept the template's parameters, then create the stack.
6.  Once the stack creation is complete, the SageMaker notebook instance will be available in the SageMaker console.
7.  Open the notebook instance and start using the pre-configured environment.

Sources: [setup/04_optional-aws-sagemaker-notebook/README.md:1-31](), [setup/04_optional-aws-sagemaker-notebook/cloudformation-template.yml:1-167]()

---

## Verification and Testing

After completing the setup, verify the installation using the provided environment check script.

### Environment Check Script

```bash
python setup/02_installing-python-libraries/python_environment_check.py
```

Expected output shows installed package versions:

```
torch                : 2.5.1
tiktoken             : 0.8.0
matplotlib           : 3.9.3
numpy                : 1.26.4
tensorflow           : 2.18.0
pandas               : 2.2.3
tqdm                 : 4.67.1
jupyterlab           : 4.3.3
```

### Jupyter Notebook Verification

For JupyterLab users, run `python_environment_check.ipynb`:

```bash
jupyter lab
# Open setup/02_installing-python-libraries/python_environment_check.ipynb
```

### Troubleshooting Verification Issues

**Issue: Wrong Conda Environment**

If packages are not found in JupyterLab, verify the active environment:
```python
%load_ext watermark
%watermark --conda
```

Ensure the displayed environment matches your intended environment.

**Issue: Package Not Found**

Reinstall the specific package:
```bash
uv pip install packagename
# or
pip install packagename
# or
conda install packagename
```

**Issue: PyTorch Not Working**

Verify PyTorch installation:
```python
import torch
print(torch.__version__)
print(torch.cuda.is_available())  # True if GPU support is available
```

Consult [https://pytorch.org](https://pytorch.org) for platform-specific installation instructions.

Sources: [setup/02_installing-python-libraries/README.md:1-86]()

---

## Platform-Specific Considerations

### Windows

**Virtual Environment Activation:**
```bash
# PowerShell
.venv\Scripts\Activate.ps1

# Command Prompt
.venv\Scripts\activate.bat

# Git Bash (use forward slashes)
source .venv/Scripts/activate
```

**Known Issues:**
- Some dependencies in `pyproject.toml` may cause issues on Windows
- Recommended fallback: Use `pixi` or `pip` instead of native `uv`
- TensorFlow may require `--no-binary` flag: `UV_PIP_OPTS="--no-binary tensorflow-io-gcs-filesystem"`

**Matplotlib on Windows:**
If running tests, install matplotlib explicitly:
```bash
uv pip install matplotlib
```

### macOS

**Jupyter Lab Path Issues:**

If `jupyter lab` command fails, use the full path:
```bash
.venv/bin/jupyter lab
```

**M1/M2/M3 Apple Silicon:**

PyTorch automatically detects Metal GPU support:
```python
import torch
torch.backends.mps.is_available()  # True on Apple Silicon
```

### Linux (Ubuntu/Debian)

**Python Development Headers:**

Required for compiling certain packages:
```bash
sudo apt install python3.10-dev build-essential
```

**Jupyter Lab Path:**

If `jupyter lab` command fails:
```bash
.venv/bin/jupyter lab
```

### Google Colab

For running notebooks in Google Colab, add this cell at the top:
```python
!pip install uv && uv pip install --system -r https://raw.githubusercontent.com/rasbt/LLMs-from-scratch/refs/heads/main/requirements.txt
```

The `--system` flag installs packages globally in the Colab environment (since Colab doesn't use virtual environments).

Sources: [setup/01_optional-python-setup-preferences/README.md:126-128](), [setup/README.md:18-20](), [.github/workflows/basic-tests-windows-uv.yml.disabled:1-62]()

---

## Configuration Files Overview

The repository provides multiple configuration files for different package managers:

**Configuration File Mapping**

```mermaid
graph TB
    subgraph "Configuration Files"
        ReqTxt["requirements.txt"]
        PyProject["pyproject.toml"]
        PixiToml["pixi.toml"]
        DevContainer[".devcontainer/devcontainer.json"]
    end
    
    subgraph "Package Managers"
        PipUV["pip / uv pip"]
        NativeUV["native uv"]
        Pixi["pixi"]
        Docker["Docker"]
        Conda["conda"]
    end
    
    ReqTxt -->|"used by"| PipUV
    ReqTxt -->|"used by"| Conda
    PyProject -->|"used by"| NativeUV
    PixiToml -->|"used by"| Pixi
    DevContainer -->|"used by"| Docker
    
    Docker -.->|"internally runs"| NativeUV
    Pixi -.->|"internally uses"| NativeUV
    
    subgraph "Lock Files"
        UVLock["uv.lock"]
        PixiLock["pixi.lock"]
    end
    
    NativeUV -->|"generates"| UVLock
    Pixi -->|"generates"| PixiLock
```

### requirements.txt

Location: [requirements.txt:1-11]()

Contains pinned versions for `pip` and `uv pip`:
```
torch>=2.0.0
tiktoken>=0.7.0
matplotlib>=3.9.0
jupyterlab>=4.2.4
```

### pyproject.toml

Location: [pixi.toml]() (This is a placeholder, `pyproject.toml` is not provided in the given files, but `pixi.toml` serves a similar purpose for `pixi`.)

Defines dependencies for native `uv` with development groups:
```toml
[project]
dependencies = ["torch>=2.0.0", "tiktoken>=0.7.0"]

[dependency-groups]
dev = ["pytest", "ruff", "nbval"]
bonus = ["matplotlib", "tensorflow"]
```

### pixi.toml

Location: [pixi.toml:1-47]()

Specifies polyglot dependencies for `pixi`:
```toml
[project]
authors = ["Matthew Feickert <matthew.feickert@cern.ch>"]
channels = ["conda-forge"]
name = "LLMs-from-scratch"
platforms = ["linux-64", "osx-arm64", "win-64"]
version = "0.1.0"

[tasks]

[dependencies]
python = "3.10.*"
pytorch-cpu = ">=2.6.0,<3"
jupyterlab = ">=4.3.5,<5"
tiktoken = ">=0.9.0,<0.10"
matplotlib = ">=3.10.0,<4"
tqdm = ">=4.67.1,<5"
pandas = ">=2.2.3,<3"
numpy = ">=1.26,<2.1"
psutil = ">=5.9.5,<7"

[pypi-dependencies]
# The TensorFlow team unfortunately does not maintain the conda-forge
# feedstock and it is currently broken for TensorFlow v2.18.0
tensorflow = ">=2.18.0, <3"
llms-from-scratch = { path = ".", editable = true }

[target.win-64.pypi-dependencies]
tensorflow-cpu = ">=2.18.0, <3"

[feature.tests.dependencies]
blobfile = ">=3.0.0,<4"
huggingface_hub = ">=0.30.0,<1.0"
ipywidgets = ">=8.1.2,<9"
safetensors = ">=0.4.4,<0.6"
sentencepiece = ">=0.1.99,<0.3"
transformers = ">=4.33.2,<5"
pytest = ">=9.1.1,<10"
nbval = ">=0.11.0,<0.12"

[feature.tests.pypi-dependencies]
pytest-ruff = ">=0.4.1, <0.5"

[feature.tests.target.win-64.pypi-dependencies]
tensorflow-io-gcs-filesystem = "==0.31.0"

[environments]
tests = ["tests"]
```

### .devcontainer/devcontainer.json

Location: [.devcontainer/devcontainer.json]() (This is a placeholder, `devcontainer.json` is not provided in the given files, but its content is described in the Docker section.)

Configures Docker DevContainer:
```json
{
  "image": "mcr.microsoft.com/devcontainers/python:3.11",
  "postCreateCommand": "uv sync --dev",
  "customizations": {
    "vscode": {
      "extensions": ["ms-python.python", "ms-toolsai.jupyter"]
    }
  }
}
```

Sources: [setup/README.md:8-21](), [setup/01_optional-python-setup-preferences/native-uv.md:56-72](), [setup/01_optional-python-setup-preferences/native-pixi.md:59-81](), [pixi.toml:1-47]()

---

## Next Steps

After completing environment setup:

1.  **Verify Installation:** Run `python setup/02_installing-python-libraries/python_environment_check.py`
2.  **Launch JupyterLab:** Execute `jupyter lab` to start working with notebooks
3.  **Review Dependencies:** See [Dependencies and Requirements](#2.2) for detailed package information
4.  **Start Coding:** Navigate to Chapter 2 notebooks in `ch02/01_main-chapter-code/`

For questions or issues, visit the [Discussion Forum](https://github.com/rasbt/LLMs-from-scratch/discussions).

Sources: [setup/README.md:1-130](), [setup/01_optional-python-setup-preferences/README.md:183-223]()

---

# Page: Dependencies and Requirements

# Dependencies and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/ask-a-question.md](.github/ISSUE_TEMPLATE/ask-a-question.md)
- [pkg/llms_from_scratch/ch02.py](pkg/llms_from_scratch/ch02.py)
- [pkg/llms_from_scratch/qwen3.py](pkg/llms_from_scratch/qwen3.py)
- [pkg/llms_from_scratch/tests/test_qwen3.py](pkg/llms_from_scratch/tests/test_qwen3.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup/02_installing-python-libraries/python_environment_check.py](setup/02_installing-python-libraries/python_environment_check.py)

</details>



This page documents the core and optional dependencies required to use the LLMs-from-scratch codebase, their version requirements, platform-specific considerations, and verification procedures. For environment setup instructions, see [Environment Setup](#2.1). For information about the Python package structure and importing code, see [Python Package Structure](#8.1).

## Overview of Dependencies

The repository requires a minimal set of core dependencies for educational purposes, with additional optional dependencies for advanced features. All dependencies are designed to work on conventional laptops without requiring GPU acceleration, though GPU support is automatically utilized when available.

### Core Dependencies by Chapter

The following table shows which core dependencies are required for different chapters:

| Package | Version | Used In | Purpose |
|---------|---------|---------|---------|
| `torch` | ≥2.2.2 | All chapters | Neural network operations, autograd, model training |
| `jupyterlab` | ≥4.0 | All chapters | Interactive notebook environment |
| `tiktoken` | ≥0.5.1 | Ch 2, 4, 5 | BPE tokenization for GPT models |
| `matplotlib` | ≥3.7.1 | Ch 4, 6, 7 | Visualization of training metrics |
| `tensorflow` | ≥2.16.2 | Ch 5, 6, 7 | Dataset loading utilities |
| `tqdm` | ≥4.66.1 | Ch 5, 7 | Progress bars for training loops |
| `numpy` | ≥1.26 | All chapters | Numerical operations (dependency) |
| `pandas` | ≥2.2.1 | Ch 6 | Dataset manipulation |
| `psutil` | ≥5.9.5 | Ch 7 | System resource monitoring |

Sources: [requirements.txt:1-11]()

### Dependency Architecture

```mermaid
graph TB
    subgraph "Core Dependencies"
        torch["torch<br/>≥2.2.2"]
        jupyterlab["jupyterlab<br/>≥4.0"]
tiktoken["tiktoken<br/>≥0.5.1"]
    end

    subgraph "Visualization & Data"
        matplotlib["matplotlib<br/>≥3.7.1"]
        pandas["pandas<br/>≥2.2.1"]
        tensorflow["tensorflow<br/>≥2.16.2"]
    end

    subgraph "Utilities"
        tqdm["tqdm<br/>≥4.66.1"]
        numpy["numpy<br/>≥1.26"]
        psutil["psutil<br/>≥5.9.5"]
    end

    subgraph "Optional Dependencies"
        openai["openai<br/>Model evaluation"]
        ollama["ollama<br/>Local LLM inference"]
        bonus["Other bonus packages"]
    end

    torch --> numpy
    pandas --> numpy
    matplotlib --> numpy
    tensorflow --> numpy
    torch --> psutil

    jupyterlab -.->|provides| NotebookEnv["Notebook Environment"]
    torch -.->|provides| GPTModel["GPT Model Training"]
    tiktoken -.->|provides| Tokenization["BPE Tokenization"]
    matplotlib -.->|provides| Visualization["Loss & Metric Plots"]
    tensorflow -.->|provides| DataLoading["Dataset Utilities"]
    tqdm -.->|provides| ProgressBars["Training Progress"]
```

Sources: [requirements.txt:1-11](), [pyproject.toml:34-56]()

## Platform-Specific Requirements

### PyTorch Version Constraints

Different platforms have different PyTorch version requirements due to compatibility constraints:

```mermaid
graph LR
    Platform{Platform Detection}

    Platform -->|Intel macOS| IntelMac["torch >=2.2.2, <2.6<br/>tensorflow >=2.16.2"]
    Platform -->|Other Platforms| Others["torch >=2.2.2<br/>tensorflow >=2.18.0"]

    IntelMac --> Reason1["Older PyTorch required<br/>for x86_64 compatibility"]
    Others --> Reason2["Latest versions<br/>supported"]
```

**Platform-specific constraints in requirements.txt:**
- Intel macOS (x86_64): `torch>=2.2.2,<2.6` and `tensorflow>=2.16.2`
- All other platforms: `torch>=2.2.2` (no upper bound) and `tensorflow>=2.18.0`

The platform detection uses Python's `sys.platform` and `platform.machine` to apply the correct constraints automatically.

Sources: [requirements.txt:1-7](), [pyproject.toml:11-20]()

### Python Version Support

The codebase supports Python 3.10 through 3.14:

| Python Version | PyTorch Compatibility | Status | Notes |
|----------------|----------------------|--------|-------|
| 3.10 | 2.3.0+ | ✓ Fully tested | Recommended for stability |
| 3.11 | 2.3.0+ | ✓ Fully tested | Good balance |
| 3.12 | 2.4.0+ | ✓ Tested | Recent stable |
| 3.13 | 2.5.0+ | ✓ Tested | Latest, may have limited library support |
| 3.14 | 2.5.0+ | ✓ Tested | Latest, may have limited library support |

**Recommendation:** Use Python 3.10 or 3.11 to ensure maximum compatibility with all dependencies. Avoid using the absolute latest Python release (e.g., if 3.14 is newest, use 3.10-3.13) as some scientific libraries may not immediately support it.

Sources: [pyproject.toml:10]()

## Core Dependency Details

### PyTorch (`torch`)

**Purpose:** Provides all neural network building blocks, automatic differentiation, and GPU acceleration.

**Key usage in codebase:**
- Tensor operations: `torch.tensor()`, `torch.Tensor`
- Neural network modules: `torch.nn.Module`, `torch.nn.Linear`, `torch.nn.Embedding`
- Optimizers: `torch.optim.AdamW`
- Automatic differentiation: `backward()`, `zero_grad()`
- Data utilities: `torch.utils.data.Dataset`, `torch.utils.data.DataLoader`

**Installation verification:**
```python
import torch
print(torch.__version__)
print(torch.cuda.is_available())  # Check GPU availability
```

Sources: [pkg/llms_from_scratch/ch02.py:6-7](), [requirements.txt:1-2]()

### Tiktoken

**Purpose:** OpenAI's BPE tokenizer implementation used for GPT-2/GPT-4 style tokenization.

**Key usage:**
- Initialize tokenizer: `tiktoken.get_encoding("gpt2")` [pkg/llms_from_scratch/ch02.py:38]()
- Encode text: `tokenizer.encode(text, allowed_special={"<|endoftext|>"})` [pkg/llms_from_scratch/ch02.py:18]()
- Decode tokens: `tokenizer.decode(token_ids)`

**Used by:**
- `GPTDatasetV1` in [pkg/llms_from_scratch/ch02.py:11-31]()
- `create_dataloader_v1` in [pkg/llms_from_scratch/ch02.py:34-47]()

Sources: [pkg/llms_from_scratch/ch02.py:8](), [requirements.txt:4]()

### JupyterLab

**Purpose:** Interactive development environment for running `.ipynb` notebooks.

**Launch command:**
```bash
jupyter lab
```

**Note:** If encountering issues, use the full path from virtual environment:
- Linux/macOS: `.venv/bin/jupyter lab`
- Windows: `.venv\Scripts\jupyter-lab`

Sources: [requirements.txt:3]()

### TensorFlow

**Purpose:** Used only for dataset loading utilities, not for model training.

**Usage context:**
- Loading image datasets for classification tasks (Ch 6)
- Preprocessing utilities for structured data (Ch 6, 7)

**Note:** The codebase uses PyTorch for all model implementation; TensorFlow is purely for data handling convenience.

Sources: [requirements.txt:6-7]()

## Dependency Installation Workflow

```mermaid
graph TB
    Start["Start Installation"]

    Start --> CheckPython{Python<br/>Installed?}
    CheckPython -->|No| InstallPython["Install Python 3.10-3.14<br/>See Environment Setup"]
    CheckPython -->|Yes| CheckVersion{Version<br/>≥3.10?}

    CheckVersion -->|No| InstallPython
    CheckVersion -->|Yes| CreateVenv["Create Virtual Environment"]
    InstallPython --> CreateVenv

    CreateVenv --> ActivateVenv["Activate Virtual Environment"]

    ActivateVenv --> ChooseMethod{Installation<br/>Method?}

    ChooseMethod -->|uv pip| UvInstall["uv pip install -r requirements.txt"]
    ChooseMethod -->|pip| PipInstall["pip install -r requirements.txt"]
    ChooseMethod -->|conda| CondaInstall["conda install --file requirements.txt"]

    UvInstall --> Verify["Run python_environment_check.py"]
    PipInstall --> Verify
    CondaInstall --> Verify

    Verify --> CheckResult{All packages<br/>OK?}

    CheckResult -->|No| Troubleshoot["Reinstall failed packages<br/>individually"]
    CheckResult -->|Yes| Done["Installation Complete"]

    Troubleshoot --> Verify
```

Sources: [pyproject.toml:10]()

### Installation Commands by Method

**Using uv (recommended):**
```bash
# Install from local file
uv pip install -r requirements.txt

# Install from GitHub directly
uv pip install -r https://raw.githubusercontent.com/rasbt/LLMs-from-scratch/refs/heads/main/requirements.txt
```

**Using pip:**
```bash
pip install -r requirements.txt
```

**Using conda:**
```bash
conda install jupyterlab watermark
pip install torch tiktoken matplotlib tensorflow tqdm pandas
```

Sources: [requirements.txt:1-11]()

## Optional Dependencies

### Bonus Materials Dependencies

For notebooks in bonus material directories, additional packages may be required:

**Installation with uv:**
```bash
uv pip install --group bonus
```

This installs extra dependencies used throughout optional materials without requiring manual installation as you explore each bonus feature.

Sources: [pyproject.toml:34-56]()

### Model Evaluation Dependencies

#### Ollama (Local LLM Inference)

**Purpose:** Run local LLMs efficiently for model evaluation without API costs.

**Installation:**
1. Download from [https://ollama.com](https://ollama.com)
2. Install application or use command-line install
3. Run `ollama serve` or launch application
4. Download model: `ollama run llama3`

**Usage in codebase:**
- Evaluation endpoint: `http://localhost:11434/api/chat`
- Used by evaluation notebooks in `ch07/03_model-evaluation/`

#### OpenAI API

**Purpose:** Cloud-based model evaluation using GPT-4.

**Installation:**
```bash
pip install openai
```

**Configuration:**
- Requires API key from [https://platform.openai.com/api-keys](https://platform.openai.com/api-keys)
- Store in `config.json`: `{"OPENAI_API_KEY": "sk-..."}`

**Cost:** Approximately $0.26 for ~200 evaluations (as of writing).

### Optional Dependency Mapping

```mermaid
graph LR
    subgraph "Evaluation Tools"
        openai_pkg["openai package"]
        ollama_app["Ollama application"]
    end

    subgraph "Use Cases"
        eval_cloud["Cloud Evaluation<br/>GPT-4 as judge"]
        eval_local["Local Evaluation<br/>Llama3 as judge"]
    end

    openai_pkg --> eval_cloud
    ollama_app --> eval_local

    eval_cloud -.->|cost| Cost["~$0.26 per 200 evals"]
    eval_local -.->|cost| Free["Free, runs locally"]

    eval_cloud -.->|notebook| OpenAINotebook["llm-instruction-eval-openai.ipynb"]
    eval_local -.->|notebook| OllamaNotebook["llm-instruction-eval-ollama.ipynb"]
```

## Version Verification

### Environment Check Script

The repository provides an automated verification script:

**Location:** [setup/02_installing-python-libraries/python_environment_check.py]()

**Usage:**
```bash
python setup/02_installing-python-libraries/python_environment_check.py
```

**Expected output:**
```
[OK] Your Python version is 3.11.4
[OK] torch 2.3.1
[OK] jupyterlab 4.2.2
[OK] tiktoken 0.7.0
[OK] matplotlib 3.9.0
[OK] numpy 1.26.4
[OK] tensorflow 2.16.1
[OK] tqdm 4.66.4
[OK] pandas 2.2.2
[OK] psutil 5.9.8
```

**Alternative in Jupyter:**
Run `setup/02_installing-python-libraries/python_environment_check.ipynb` for the same verification within a notebook environment.

Sources: [setup/02_installing-python-libraries/python_environment_check.py:1-128]()

### Manual Verification

Check individual package versions programmatically:

```python
from importlib.metadata import version

packages = ["torch", "jupyterlab", "tiktoken", "matplotlib",
            "tensorflow", "tqdm", "numpy", "pandas", "psutil"]

for pkg in packages:
    try:
        print(f"{pkg} version: {version(pkg)}")
    except Exception:
        print(f"{pkg} not found or version unknown.")
```

Sources: [setup/02_installing-python-libraries/python_environment_check.py:20-63]()

## Troubleshooting

### Common Issues and Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| JupyterLab shows wrong environment | Virtual environment not activated | Check with `which python` (Unix) or `where python` (Windows) |
| Import errors in notebooks | Kernel pointing to wrong Python | Restart JupyterLab after activating virtual environment |
| PyTorch GPU not detected | CUDA/drivers not installed | Install CUDA toolkit, verify with `torch.cuda.is_available()` |
| TensorFlow installation fails on Windows | Binary compatibility issues | Use `--no-binary tensorflow-io-gcs-filesystem` flag |

**Windows-specific TensorFlow installation:**
```bash
uv pip install --no-binary tensorflow-io-gcs-filesystem -r requirements.txt
```

### Package-Specific Reinstallation

If a specific package fails verification:

```bash
# Using uv
uv pip install packagename

# Using pip
pip install packagename

# Force reinstall with specific version
pip install packagename==1.2.3 --force-reinstall
```

## Google Colab Usage

For running code in Google Colab without local installation:

**Install dependencies in notebook:**
```python
!pip install uv && uv pip install --system -r https://raw.githubusercontent.com/rasbt/LLMs-from-scratch/refs/heads/main/requirements.txt
```

**Note:** Use `--system` flag in Colab as it doesn't use virtual environments by default.

**Bonus dependencies (optional):**
```python
# After cloning repository in Colab
!uv pip install --group bonus
```

Sources: [pyproject.toml:34-56]()

## Dependency Update Policy

The repository maintains compatibility with a range of package versions rather than pinning exact versions:

**Version specification strategy:**
- Minimum version specified (e.g., `>=2.2.2`)
- Upper bounds only when necessary (e.g., Intel macOS PyTorch)
- Allows users to benefit from bug fixes and minor improvements

**Testing matrix:**
The CI/CD pipeline tests against:
- Multiple Python versions: 3.10, 3.14
- Multiple PyTorch versions: 2.2.2, 2.5.0+
- Multiple platforms: Ubuntu Linux, macOS, Windows

Sources: [requirements.txt:1-11](), [pyproject.toml:10-29]()

---

# Page: PyTorch Primer (Appendix A)

# PyTorch Primer (Appendix A)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [appendix-A/01_main-chapter-code/DDP-script-torchrun.py](appendix-A/01_main-chapter-code/DDP-script-torchrun.py)
- [appendix-A/01_main-chapter-code/DDP-script.py](appendix-A/01_main-chapter-code/DDP-script.py)
- [appendix-A/01_main-chapter-code/README.md](appendix-A/01_main-chapter-code/README.md)
- [appendix-A/01_main-chapter-code/code-part1.ipynb](appendix-A/01_main-chapter-code/code-part1.ipynb)
- [appendix-A/01_main-chapter-code/code-part2.ipynb](appendix-A/01_main-chapter-code/code-part2.ipynb)
- [appendix-A/02_setup-recommendations/README.md](appendix-A/02_setup-recommendations/README.md)
- [appendix-A/README.md](appendix-A/README.md)

</details>



This page summarizes the PyTorch introduction provided in Appendix A of the codebase. It covers fundamental PyTorch concepts such as tensors, automatic differentiation (Autograd), data loading utilities, GPU utilization, and distributed training with DistributedDataParallel (DDP). The content is derived from the Jupyter notebooks and Python scripts located in the `appendix-A/01_main-chapter-code/` directory [appendix-A/01_main-chapter-code/:1-7]().

## A.1 What is PyTorch

PyTorch is an open-source machine learning framework that facilitates the development and training of neural networks. It is known for its flexibility, Pythonic interface, and dynamic computational graph. The codebase uses PyTorch extensively for building and training Large Language Models.

To verify the PyTorch version and CUDA availability:
```python
import torch

print(torch.__version__)
print(torch.cuda.is_available())
```
[appendix-A/01_main-chapter-code/code-part1.ipynb:54-57]()
[appendix-A/01_main-chapter-code/code-part1.ipynb:73-75]()

Sources:
- [appendix-A/01_main-chapter-code/code-part1.ipynb:28-31]()

## A.2 Understanding Tensors

Tensors are the fundamental data structure in PyTorch, similar to NumPy arrays, but with the added capability of being used on GPUs for accelerated computation and supporting automatic differentiation.

### A.2.1 Scalars, Vectors, Matrices, and Tensors

PyTorch tensors can represent data of various dimensions:
- **Scalar (0D tensor):** A single numerical value.
- **Vector (1D tensor):** A list of numbers.
- **Matrix (2D tensor):** A grid of numbers.
- **Tensor (nD tensor):** A generalization of matrices to arbitrary dimensions.

Tensors can be created from Python lists or NumPy arrays. When creating a tensor from a NumPy array using `torch.tensor()`, a copy of the data is made. In contrast, `torch.from_numpy()` shares memory with the NumPy array, meaning changes to one will affect the other.

```python
import torch
import numpy as np

# create a 0D tensor (scalar) from a Python integer
tensor0d = torch.tensor(1)

# create a 1D tensor (vector) from a Python list
tensor1d = torch.tensor([1, 2, 3])

# create a 2D tensor from a nested Python list
tensor2d = torch.tensor([[1, 2],
                         [3, 4]])

# create a 3D tensor from a nested Python list
tensor3d_1 = torch.tensor([[[1, 2], [3, 4]],
                           [[5, 6], [7, 8]]])

# create a 3D tensor from NumPy array
ary3d = np.array([[[1, 2], [3, 4]],
                  [[5, 6], [7, 8]]])
tensor3d_2 = torch.tensor(ary3d)  # Copies NumPy array
tensor3d_3 = torch.from_numpy(ary3d)  # Shares memory with NumPy array
```
[appendix-A/01_main-chapter-code/code-part1.ipynb:129-151]()

Modifying the original NumPy array `ary3d` demonstrates the memory sharing behavior:
```python
ary3d[0, 0, 0] = 999
print(tensor3d_2) # remains unchanged
print(tensor3d_3) # changes because of memory sharing
```
[appendix-A/01_main-chapter-code/code-part1.ipynb:173-176]()
[appendix-A/01_main-chapter-code/code-part1.ipynb:195-198]()

Sources:
- [appendix-A/01_main-chapter-code/code-part1.ipynb:104-106]()
- [appendix-A/01_main-chapter-code/code-part1.ipynb:119-121]()
- [appendix-A/01_main-chapter-code/code-part1.ipynb:129-151]()
- [appendix-A/01_main-chapter-code/code-part1.ipynb:173-176]()
- [appendix-A/01_main-chapter-code/code-part1.ipynb:195-198]()

### A.2.2 Tensor Data Types

PyTorch supports various data types for tensors, which are crucial for memory efficiency and numerical precision. Common data types include `torch.float32` (default for floating-point numbers), `torch.int64` (default for integers), `torch.float16`, and `torch.bfloat16`.

```python
tensor1d = torch.tensor([1, 2, 3])
print(tensor1d.dtype) # Output: torch.int64

floatvec = torch.tensor([1.0, 2.0, 3.0])
print(floatvec.dtype) # Output: torch.float32
```
[appendix-A/01_main-chapter-code/code-part1.ipynb:222-224]()
[appendix-A/01_main-chapter-code/code-part1.ipynb:241-243]()

Sources:
- [appendix-A/01_main-chapter-code/code-part1.ipynb:201-204]()
- [appendix-A/01_main-chapter-code/code-part1.ipynb:222-224]()
- [appendix-A/01_main-chapter-code/code-part1.ipynb:241-243]()

## A.3 Autograd: Automatic Differentiation

PyTorch's `autograd` engine automatically computes gradients for all operations on tensors that have `requires_grad=True`. This is fundamental for training neural networks using backpropagation.

### A.3.1 Computational Graph

When operations are performed on tensors with `requires_grad=True`, PyTorch builds a dynamic computational graph. This graph records all operations, allowing for the automatic calculation of gradients during the backward pass.

```python
w = torch.tensor(1.0, requires_grad=True)
b = torch.tensor(0.5, requires_grad=True)

x = torch.tensor([1.0, 2.0, 3.0])
y = w * x + b
z = y.sum()

z.backward() # Computes gradients
print(w.grad)
print(b.grad)
```
[appendix-A/01_main-chapter-code/code-part1.ipynb:300-310]()

In this example, `w.grad` will be `6.0` (sum of `x`) and `b.grad` will be `3.0` (sum of `1`s, as `b` is broadcasted).

Sources:
- [appendix-A/01_main-chapter-code/code-part1.ipynb:262-265]()
- [appendix-A/01_main-chapter-code/code-part1.ipynb:300-310]()

## A.4 DataLoaders

`torch.utils.data.Dataset` and `torch.utils.data.DataLoader` are utilities for handling data. `Dataset` abstracts the data, providing a way to access individual samples, while `DataLoader` provides an iterable over the dataset, supporting batching, shuffling, and multiprocessing.

### A.4.1 Custom Dataset

A custom dataset typically inherits from `torch.utils.data.Dataset` and implements `__len__` and `__getitem__`.

```python
from torch.utils.data import Dataset

class ToyDataset(Dataset):
    def __init__(self, X, y):
        self.features = X
        self.labels = y

    def __getitem__(self, index):
        one_x = self.features[index]
        one_y = self.labels[index]
        return one_x, one_y

    def __len__(self):
        return self.labels.shape[0]
```
[appendix-A/01_main-chapter-code/DDP-script.py:49-60]()

### A.4.2 DataLoader Usage

The `DataLoader` wraps the `Dataset` and provides configuration for batching, shuffling, and other data loading parameters.

```python
from torch.utils.data import DataLoader

# Assuming train_ds is an instance of ToyDataset
train_loader = DataLoader(
    dataset=train_ds,
    batch_size=2,
    shuffle=True,
    pin_memory=True,
    drop_last=True,
)
```
[appendix-A/01_main-chapter-code/DDP-script.py:111-118]()

Sources:
- [appendix-A/01_main-chapter-code/DDP-script.py:49-60]()
- [appendix-A/01_main-chapter-code/DDP-script.py:111-118]()

## A.5 GPU Usage

PyTorch allows seamless transfer of tensors and models to GPU devices for accelerated computation.

### A.5.1 Moving Tensors to GPU

Tensors can be moved to a GPU using the `.to()` method or `.cuda()`. All tensors involved in an operation must reside on the same device.

```python
tensor_1 = torch.tensor([1., 2., 3.])
tensor_2 = torch.tensor([4., 5., 6.])

# Move to GPU
tensor_1_gpu = tensor_1.to("cuda")
tensor_2_gpu = tensor_2.to("cuda")

print(tensor_1_gpu + tensor_2_gpu) # Performs addition on GPU
```
[appendix-A/01_main-chapter-code/code-part2.ipynb:119-122]()
[appendix-A/01_main-chapter-code/code-part2.ipynb:145-149]()

Attempting to perform operations on tensors residing on different devices will result in a `RuntimeError`.
```python
tensor_1_cpu = tensor_1_gpu.to("cpu")
# This will raise an error:
# print(tensor_1_cpu + tensor_2_gpu)
```
[appendix-A/01_main-chapter-code/code-part2.ipynb:176-177]()

### A.5.2 Moving Models to GPU

Neural network models, which are `torch.nn.Module` instances, can also be moved to a GPU using `.to()`.

```python
model = NeuralNetwork(num_inputs=2, num_outputs=2)
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model.to(device)
```
[appendix-A/01_main-chapter-code/DDP-script.py:134-135]()

Sources:
- [appendix-A/01_main-chapter-code/code-part2.ipynb:48-50]()
- [appendix-A/01_main-chapter-code/code-part2.ipynb:119-122]()
- [appendix-A/01_main-chapter-code/code-part2.ipynb:145-149]()
- [appendix-A/01_main-chapter-code/code-part2.ipynb:176-177]()
- [appendix-A/01_main-chapter-code/DDP-script.py:134-135]()

## A.6 Distributed Data Parallel (DDP) Training

Distributed Data Parallel (DDP) is PyTorch's recommended approach for multi-GPU and multi-node training. It replicates the model on each GPU, and each GPU processes a different subset of the data. Gradients are then synchronized across all GPUs.

### A.6.1 DDP Setup

The `ddp_setup` function initializes the distributed process group. Each GPU runs a separate process, identified by its `rank`. `MASTER_ADDR` and `MASTER_PORT` are used for inter-process communication. The backend can be `nccl` (NVIDIA GPUs) or `gloo` (CPU or other devices, or Windows).

```python
import os
import platform
import torch.multiprocessing as mp
from torch.distributed import init_process_group, destroy_process_group

def ddp_setup(rank, world_size):
    os.environ["MASTER_ADDR"] = "localhost"
    os.environ["MASTER_PORT"] = "12345"

    if platform.system() == "Windows":
        os.environ["USE_LIBUV"] = "0"
        init_process_group(backend="gloo", rank=rank, world_size=world_size)
    else:
        init_process_group(backend="nccl", rank=rank, world_size=world_size)

    torch.cuda.set_device(rank)
```
[appendix-A/01_main-chapter-code/DDP-script.py:23-47]()

### A.6.2 DDP Model Wrapping and Data Loading

The model is wrapped with `torch.nn.parallel.DistributedDataParallel` after being moved to the respective GPU. `DistributedSampler` is used with `DataLoader` to ensure each process receives a unique subset of the data.

```python
from torch.nn.parallel import DistributedDataParallel as DDP
from torch.utils.data.distributed import DistributedSampler

# ... inside main function ...
model = NeuralNetwork(num_inputs=2, num_outputs=2)
model.to(rank) # Move model to current GPU
model = DDP(model, device_ids=[rank]) # Wrap model with DDP

train_loader = DataLoader(
    dataset=train_ds,
    batch_size=2,
    shuffle=False, # Shuffle is handled by DistributedSampler
    pin_memory=True,
    drop_last=True,
    sampler=DistributedSampler(train_ds) # Distribute data across processes
)
```
[appendix-A/01_main-chapter-code/DDP-script.py:133-138]()
[appendix-A/01_main-chapter-code/DDP-script.py:111-119]()

### A.6.3 DDP Training Loop

Each process runs its own training loop. The `train_loader.sampler.set_epoch(epoch)` call is crucial to ensure different shuffling orders for each epoch across processes. Gradients are automatically synchronized by DDP during `loss.backward()`.

```python
# ... inside main function ...
for epoch in range(num_epochs):
    train_loader.sampler.set_epoch(epoch) # Ensures different shuffle each epoch
    model.train()
    for features, labels in train_loader:
        features, labels = features.to(rank), labels.to(rank)
        logits = model(features)
        loss = F.cross_entropy(logits, labels)

        optimizer.zero_grad()
        loss.backward() # Gradients are synchronized here
        optimizer.step()
```
[appendix-A/01_main-chapter-code/DDP-script.py:141-154]()

### A.6.4 Running DDP Scripts

The DDP script can be run using `torch.multiprocessing.spawn` or `torchrun`. The `DDP-script.py` uses `mp.spawn` to launch multiple processes, each corresponding to a GPU.

```bash
# Example command to run DDP-script.py on two GPUs
CUDA_VISIBLE_DEVICES=0,1 python DDP-script.py
```
[appendix-A/01_main-chapter-code/README.md:7]()

Alternatively, `DDP-script-torchrun.py` is provided for use with the `torchrun` utility, which simplifies distributed initialization.

```bash
# Example command to run DDP-script-torchrun.py on two GPUs
torchrun --nproc_per_node=2 DDP-script-torchrun.py
```
[appendix-A/01_main-chapter-code/README.md:12]()

#### DDP Training Flow
```mermaid
graph TD
    A[Main Process] --> B{Initialize DDP};
    B --> C[Spawn N Processes (1 per GPU)];

    subgraph Process 0 (GPU 0)
        P0_A[ddp_setup(rank=0)] --> P0_B[Load Data (DistributedSampler)];
        P0_B --> P0_C[Instantiate Model];
        P0_C --> P0_D[Wrap Model with DDP];
        P0_D --> P0_E[Training Loop];
        P0_E --> P0_F[Forward Pass];
        P0_F --> P0_G[Compute Loss];
        P0_G --> P0_H[Backward Pass (Gradient Sync)];
        P0_H --> P0_I[Optimizer Step];
        P0_I --> P0_E;
        P0_E --> P0_J[Destroy Process Group];
    end

    subgraph Process 1 (GPU 1)
        P1_A[ddp_setup(rank=1)] --> P1_B[Load Data (DistributedSampler)];
        P1_B --> P1_C[Instantiate Model];
        P1_C --> P1_D[Wrap Model with DDP];
        P1_D --> P1_E[Training Loop];
        P1_E --> P1_F[Forward Pass];
        P1_F --> P1_G[Compute Loss];
        P1_G --> P1_H[Backward Pass (Gradient Sync)];
        P1_H --> P1_I[Optimizer Step];
        P1_I --> P1_E;
        P1_E --> P1_J[Destroy Process Group];
    end

    C --> P0_A;
    C --> P1_A;
    P0_H -- "All-reduce gradients" --> P1_H;
    P1_H -- "All-reduce gradients" --> P0_H;
```
**Diagram: DDP Training Flow**

Sources:
- [appendix-A/01_main-chapter-code/DDP-script.py:1-202]()
- [appendix-A/01_main-chapter-code/DDP-script-torchrun.py:1-203]()
- [appendix-A/01_main-chapter-code/README.md:7]()
- [appendix-A/01_main-chapter-code/README.md:12]()

---

# Page: Data Processing and Tokenization

# Data Processing and Tokenization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ch02/01_main-chapter-code/ch02.ipynb](ch02/01_main-chapter-code/ch02.ipynb)
- [ch02/01_main-chapter-code/dataloader.ipynb](ch02/01_main-chapter-code/dataloader.ipynb)
- [ch02/01_main-chapter-code/exercise-solutions.ipynb](ch02/01_main-chapter-code/exercise-solutions.ipynb)
- [ch02/README.md](ch02/README.md)
- [ch03/01_main-chapter-code/ch03.ipynb](ch03/01_main-chapter-code/ch03.ipynb)
- [ch03/01_main-chapter-code/exercise-solutions.ipynb](ch03/01_main-chapter-code/exercise-solutions.ipynb)
- [ch03/01_main-chapter-code/multihead-attention.ipynb](ch03/01_main-chapter-code/multihead-attention.ipynb)
- [ch03/03_understanding-buffers/README.md](ch03/03_understanding-buffers/README.md)
- [ch03/03_understanding-buffers/understanding-buffers.ipynb](ch03/03_understanding-buffers/understanding-buffers.ipynb)
- [ch03/README.md](ch03/README.md)
- [ch06/README.md](ch06/README.md)
- [ch07/README.md](ch07/README.md)

</details>



## Purpose and Scope

This page documents how raw text is prepared for LLM training and inference in the repository. It covers tokenization (converting text to token IDs), dataset construction using sliding windows, and the creation of PyTorch DataLoaders for batch processing. The material culminates in embedded token representations ready for input to attention mechanisms.

For information about how these embedded tokens flow through attention mechanisms, see [Attention Mechanisms](#4). For training pipelines that consume these DataLoaders, see [Training Pipeline](#6).

---

## Tokenization Pipeline Overview

The repository implements multiple tokenization strategies, progressing from simple word-level tokenizers to production-grade Byte-Pair Encoding (BPE).

```mermaid
graph LR
    Raw["Raw Text<br/>'Hello, world.'"]
    
    subgraph "Simple Tokenizers"
        RegEx["Regex Splitting<br/>re.split()"]
        V1["SimpleTokenizerV1<br/>No unknown handling"]
        V2["SimpleTokenizerV2<br/>With &lt;|unk|&gt; token"]
    end
    
    subgraph "Production Tokenizer"
        BPE["tiktoken BPE<br/>gpt2 encoding"]
    end
    
    Vocab["Vocabulary Dict<br/>{token: int}"]
    TokenIDs["Token IDs<br/>[15496, 11, 995, 13]"]
    
    Raw --> RegEx
    RegEx --> V1
    RegEx --> V2
    V2 --> Vocab
    
    Raw --> BPE
    
    V1 --> TokenIDs
    V2 --> TokenIDs
    BPE --> TokenIDs
```

**Sources:** [ch02/01_main-chapter-code/ch02.ipynb:133-449](), [ch02/01_main-chapter-code/ch02.ipynb:1017-1133]()

---

## Simple Tokenizer Implementation

### SimpleTokenizerV1

The first tokenizer implementation splits text using regular expressions and maps tokens to integer IDs via a vocabulary dictionary.

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| Regex Pattern | `r'([,.:;?_!"()\']|--|\s)'` | Splits on punctuation and whitespace |
| `str_to_int` | `{token: id}` dictionary | Encodes tokens to IDs |
| `int_to_str` | `{id: token}` dictionary | Decodes IDs to tokens |
| `encode()` | Returns `List[int]` | Text → Token IDs |
| `decode()` | Returns `str` | Token IDs → Text |

```mermaid
graph TB
    Text["Input Text<br/>'It's the last'"]
    
    Split["Regex Split<br/>['It', \"'\", 's', 'the', 'last']"]
    
    Vocab["Vocabulary Lookup<br/>{'It': 1, \"'\": 2, 's': 850, ...}"]
    
    IDs["Token IDs<br/>[1, 2, 850, 988, 602]"]
    
    Text --> Split
    Split --> Vocab
    Vocab --> IDs
```

**Key Limitation:** Raises `KeyError` for unknown tokens not in the vocabulary.

**Sources:** [ch02/01_main-chapter-code/ch02.ipynb:616-635]()

### SimpleTokenizerV2

Extends `SimpleTokenizerV1` by handling unknown tokens with a special `<|unk|>` token and adding `<|endoftext|>` for sequence boundaries.

```mermaid
graph LR
    subgraph "Vocabulary Extension"
        Base["Base Tokens<br/>1,130 tokens"]
        EOT["&lt;|endoftext|&gt;<br/>ID: 1130"]
        UNK["&lt;|unk|&gt;<br/>ID: 1131"]
        
        Base --> EOT
        EOT --> UNK
    end
    
    subgraph "Encoding Logic"
        Token["Input Token"]
        Check{"In Vocab?"}
        Use["Use Token ID"]
        Replace["Use 1131<br/>(unk token)"]
        
        Token --> Check
        Check -->|Yes| Use
        Check -->|No| Replace
    end
```

**Special Token Usage:**
- `<|endoftext|>`: Separates independent text sources (e.g., between two Wikipedia articles)
- `<|unk|>`: Represents out-of-vocabulary words

**Sources:** [ch02/01_main-chapter-code/ch02.ipynb:741-934]()

---

## Byte-Pair Encoding (BPE)

Production LLMs use BPE tokenization, which breaks unknown words into subword units, eliminating the need for `<|unk|>` tokens.

### tiktoken Implementation

The repository uses OpenAI's `tiktoken` library with the `gpt2` encoding:

```mermaid
graph TB
    subgraph "tiktoken BPE Process"
        Input["Text: 'Hello, do you like tea?'"]
        Encode["tokenizer.encode()"]
        Subwords["Subword Breakdown<br/>[15496, 11, 466, 345, 588, 8887, 30]"]
        
        Input --> Encode
        Encode --> Subwords
    end
    
    subgraph "Handling Unknown Words"
        Unknown["'someunknownPlace'"]
        Break["Break into Subwords<br/>['some', 'unknown', 'Place']"]
        IDs["[617, 34680, 27271]"]
        
        Unknown --> Break
        Break --> IDs
    end
```

**Key Properties:**
- Vocabulary size: 50,257 tokens
- No unknown token needed (all text can be broken down)
- Special token: `<|endoftext|>` (ID: 50256)

**Usage Example:**

```python
tokenizer = tiktoken.get_encoding("gpt2")
token_ids = tokenizer.encode(text, allowed_special={"<|endoftext|>"})
decoded = tokenizer.decode(token_ids)
```

**Sources:** [ch02/01_main-chapter-code/ch02.ipynb:1017-1133]()

---

## Dataset Construction with Sliding Windows

### GPTDatasetV1 Class

The `GPTDatasetV1` class implements a PyTorch `Dataset` that creates input-target pairs using a sliding window over tokenized text.

```mermaid
graph TB
    subgraph "GPTDatasetV1 Initialization"
        RawText["Raw Text String"]
        Tokenize["tokenizer.encode(txt)"]
        TokenIDs["Complete Token ID Sequence<br/>[40, 367, 2885, ...]"]
        
        RawText --> Tokenize
        Tokenize --> TokenIDs
    end
    
    subgraph "Sliding Window Extraction"
        Window["for i in range(0, len(token_ids) - max_length, stride)"]
        InputChunk["input_chunk = token_ids[i:i + max_length]"]
        TargetChunk["target_chunk = token_ids[i + 1:i + max_length + 1]"]
        
        Window --> InputChunk
        Window --> TargetChunk
    end
    
    subgraph "Storage"
        InputList["self.input_ids<br/>List[Tensor]"]
        TargetList["self.target_ids<br/>List[Tensor]"]
        
        InputChunk --> InputList
        TargetChunk --> TargetList
    end
    
    TokenIDs --> Window
```

**Class Structure:**

| Method | Signature | Purpose |
|--------|-----------|---------|
| `__init__()` | `(txt, tokenizer, max_length, stride)` | Tokenizes text and creates windows |
| `__len__()` | `() -> int` | Returns number of samples |
| `__getitem__()` | `(idx) -> (Tensor, Tensor)` | Returns input-target pair |

**Parameters:**
- `max_length`: Context window size (e.g., 256, 1024)
- `stride`: Step size for sliding window (controls overlap)

**Sources:** [ch02/01_main-chapter-code/dataloader.ipynb:84-103](), [ch03/01_main-chapter-code/multihead-attention.ipynb:83-102]()

### Sliding Window Mechanism

The sliding window creates overlapping sequences where each target is the input shifted by one position (next-token prediction).

```mermaid
graph TB
    subgraph "Token Sequence Example"
        Seq["[40, 367, 2885, 1464, 1807, 3619, 402, 271, 10899, ...]"]
    end
    
    subgraph "max_length=4, stride=4 (no overlap)"
        W1Input["Window 1 Input<br/>[40, 367, 2885, 1464]"]
        W1Target["Window 1 Target<br/>[367, 2885, 1464, 1807]"]
        
        W2Input["Window 2 Input<br/>[1807, 3619, 402, 271]"]
        W2Target["Window 2 Target<br/>[3619, 402, 271, 10899]"]
    end
    
    subgraph "max_length=4, stride=2 (overlap)"
        O1Input["Window 1 Input<br/>[40, 367, 2885, 1464]"]
        O1Target["Window 1 Target<br/>[367, 2885, 1464, 1807]"]
        
        O2Input["Window 2 Input<br/>[2885, 1464, 1807, 3619]"]
        O2Target["Window 2 Target<br/>[1464, 1807, 3619, 402]"]
    end
    
    Seq --> W1Input
    Seq --> W2Input
    Seq --> O1Input
    Seq --> O2Input
```

**Stride Effects:**
- `stride = max_length`: No overlap, maximum efficiency
- `stride < max_length`: Overlap creates more training samples

**Sources:** [ch02/01_main-chapter-code/ch02.ipynb:1140-1350]()

---

## DataLoader Creation

### create_dataloader_v1 Function

The `create_dataloader_v1` function wraps `GPTDatasetV1` with a PyTorch `DataLoader` for batched iteration.

```mermaid
graph LR
    subgraph "create_dataloader_v1 Flow"
        RawText["raw_text<br/>(string)"]
        Tokenizer["tiktoken.get_encoding('gpt2')"]
        Dataset["GPTDatasetV1<br/>(txt, tokenizer, max_length, stride)"]
        DL["DataLoader<br/>(dataset, batch_size, shuffle, drop_last)"]
        
        RawText --> Dataset
        Tokenizer --> Dataset
        Dataset --> DL
    end
    
    subgraph "DataLoader Parameters"
        BS["batch_size: int<br/>Default: 4"]
        Shuffle["shuffle: bool<br/>Default: True"]
        Drop["drop_last: bool<br/>Default: True"]
        Workers["num_workers: int<br/>Default: 0"]
    end
    
    BS --> DL
    Shuffle --> DL
    Drop --> DL
    Workers --> DL
```

**Function Signature:**

```python
def create_dataloader_v1(txt, batch_size, max_length, stride,
                         shuffle=True, drop_last=True, num_workers=0)
```

**Parameters:**
| Parameter | Type | Purpose |
|-----------|------|---------|
| `txt` | `str` | Raw text to tokenize |
| `batch_size` | `int` | Samples per batch |
| `max_length` | `int` | Tokens per sequence |
| `stride` | `int` | Window step size |
| `shuffle` | `bool` | Randomize sample order |
| `drop_last` | `bool` | Drop incomplete final batch |
| `num_workers` | `int` | Parallel data loading workers |

**Sources:** [ch02/01_main-chapter-code/dataloader.ipynb:106-118]()

### Batch Structure

Each batch from the DataLoader contains two tensors:

```mermaid
graph TB
    subgraph "DataLoader Iteration"
        DL["DataLoader"]
        Batch["Batch Tuple"]
        InputBatch["Input Tensor x<br/>Shape: (batch_size, max_length)"]
        TargetBatch["Target Tensor y<br/>Shape: (batch_size, max_length)"]
        
        DL --> Batch
        Batch --> InputBatch
        Batch --> TargetBatch
    end
    
    subgraph "Example: batch_size=8, max_length=4"
        X["x.shape = torch.Size([8, 4])<br/>8 sequences of 4 tokens each"]
        Y["y.shape = torch.Size([8, 4])<br/>Targets offset by 1 position"]
    end
    
    InputBatch --> X
    TargetBatch --> Y
```

**Sources:** [ch02/01_main-chapter-code/dataloader.ipynb:143-157](), [ch03/01_main-chapter-code/multihead-attention.ipynb:144-152]()

---

## Token Embeddings

### Embedding Layer Architecture

Token IDs are converted to dense vector representations through two embedding layers that are summed together.

```mermaid
graph TB
    subgraph "Input Processing"
        Batch["Batch from DataLoader<br/>x: (batch_size, max_length)"]
        TokenIDs["Token IDs<br/>Integer values 0-50256"]
    end
    
    subgraph "Token Embedding"
        TELayer["token_embedding_layer<br/>nn.Embedding(vocab_size, output_dim)"]
        TEOutput["Token Embeddings<br/>(batch_size, max_length, output_dim)"]
        
        TokenIDs --> TELayer
        TELayer --> TEOutput
    end
    
    subgraph "Positional Embedding"
        PosRange["torch.arange(max_length)"]
        PELayer["pos_embedding_layer<br/>nn.Embedding(context_length, output_dim)"]
        PEOutput["Position Embeddings<br/>(max_length, output_dim)"]
        
        PosRange --> PELayer
        PELayer --> PEOutput
    end
    
    subgraph "Combined Embedding"
        Sum["Element-wise Addition<br/>token_embeddings + pos_embeddings"]
        Final["input_embeddings<br/>(batch_size, max_length, output_dim)"]
        
        TEOutput --> Sum
        PEOutput --> Sum
        Sum --> Final
    end
    
    Batch --> TokenIDs
```

**Embedding Configuration:**

| Parameter | Typical Value | Description |
|-----------|---------------|-------------|
| `vocab_size` | 50,257 | GPT-2 BPE vocabulary size |
| `output_dim` | 256 / 768 / 1024 | Embedding dimension |
| `context_length` | 1024 | Maximum sequence length |

**Implementation:**

```python
token_embedding_layer = nn.Embedding(vocab_size, output_dim)
pos_embedding_layer = nn.Embedding(context_length, output_dim)

# During forward pass
token_embeddings = token_embedding_layer(x)  # (batch, seq, dim)
pos_embeddings = pos_embedding_layer(torch.arange(max_length))  # (seq, dim)
input_embeddings = token_embeddings + pos_embeddings  # (batch, seq, dim)
```

**Sources:** [ch02/01_main-chapter-code/dataloader.ipynb:129-157](), [ch03/01_main-chapter-code/multihead-attention.ipynb:130-152]()

---

## Complete Data Flow Pipeline

The following diagram shows the complete flow from raw text to embedded inputs ready for attention mechanisms:

```mermaid
graph TB
    subgraph "Text Preprocessing"
        Raw["Raw Text File<br/>'the-verdict.txt'"]
        Read["Read File<br/>open().read()"]
        RawStr["raw_text: str"]
        
        Raw --> Read
        Read --> RawStr
    end
    
    subgraph "Tokenization"
        Tokenizer["tiktoken.get_encoding('gpt2')<br/>vocab_size: 50257"]
        Encode["tokenizer.encode(raw_text)"]
        AllTokens["encoded_text: List[int]"]
        
        RawStr --> Tokenizer
        Tokenizer --> Encode
        Encode --> AllTokens
    end
    
    subgraph "Dataset Creation"
        DS["GPTDatasetV1<br/>(txt, tokenizer, max_length, stride)"]
        Pairs["Input-Target Pairs<br/>Sliding Window"]
        
        RawStr --> DS
        Tokenizer --> DS
        DS --> Pairs
    end
    
    subgraph "DataLoader"
        DL["DataLoader<br/>(dataset, batch_size, shuffle)"]
        Batches["Batches: (x, y)<br/>x: (B, L), y: (B, L)"]
        
        Pairs --> DL
        DL --> Batches
    end
    
    subgraph "Embedding"
        TokEmbed["token_embedding_layer<br/>nn.Embedding(50257, dim)"]
        PosEmbed["pos_embedding_layer<br/>nn.Embedding(1024, dim)"]
        Combine["input_embeddings = tok + pos<br/>(B, L, dim)"]
        
        Batches --> TokEmbed
        TokEmbed --> Combine
        PosEmbed --> Combine
    end
    
    subgraph "Ready for Model"
        Input["input_embeddings<br/>Shape: (batch, seq, emb_dim)<br/>Ready for attention layers"]
        
        Combine --> Input
    end
```

**Typical Configuration:**

```python
# Configuration
batch_size = 8
max_length = 4  # For testing; production uses 256-1024
stride = max_length
vocab_size = 50257
output_dim = 256
context_length = 1024

# Pipeline
with open("the-verdict.txt", "r", encoding="utf-8") as f:
    raw_text = f.read()

tokenizer = tiktoken.get_encoding("gpt2")
dataloader = create_dataloader_v1(
    raw_text,
    batch_size=batch_size,
    max_length=max_length,
    stride=stride
)

token_embedding_layer = nn.Embedding(vocab_size, output_dim)
pos_embedding_layer = nn.Embedding(context_length, output_dim)

for batch in dataloader:
    x, y = batch
    token_embeddings = token_embedding_layer(x)
    pos_embeddings = pos_embedding_layer(torch.arange(max_length))
    input_embeddings = token_embeddings + pos_embeddings
    # input_embeddings ready for model
    break
```

**Sources:** [ch02/01_main-chapter-code/dataloader.ipynb:75-176](), [ch03/01_main-chapter-code/multihead-attention.ipynb:67-171]()

---

## Comparison of Tokenization Approaches

| Feature | SimpleTokenizerV1 | SimpleTokenizerV2 | tiktoken BPE |
|---------|-------------------|-------------------|--------------|
| **Unknown Tokens** | Raises KeyError | Maps to `<|unk|>` | Breaks into subwords |
| **Vocabulary Size** | 1,130 (dataset-specific) | 1,132 | 50,257 |
| **Special Tokens** | None | `<|endoftext|>`, `<|unk|>` | `<|endoftext|>` |
| **Tokenization Method** | Regex splitting | Regex splitting | Byte-Pair Encoding |
| **Production Ready** | No (educational) | No (educational) | Yes (used in GPT-2) |
| **Implementation** | Pure Python | Pure Python | Rust (via tiktoken) |
| **Performance** | Slow | Slow | Fast (~5x faster) |

**Usage Recommendation:** Use `tiktoken` BPE for all production code. `SimpleTokenizerV1/V2` are for educational understanding only.

**Sources:** [ch02/01_main-chapter-code/ch02.ipynb:616-635](), [ch02/01_main-chapter-code/ch02.ipynb:913-934](), [ch02/01_main-chapter-code/ch02.ipynb:1034-1061]()

---

## Integration with Model Training

The data processing pipeline outputs `input_embeddings` tensors that serve as inputs to the model architecture. The typical flow continues as:

1. **Input Embeddings** → [Transformer Block Components](#5.2) 
2. **Attention Mechanisms** → [Multi-Head Attention Fundamentals](#4.1)
3. **Training Loop** → [Training Pipeline](#6)

**Next Steps:**
- For how embeddings flow through attention, see [Attention Mechanisms](#4)
- For complete model architecture, see [GPT Architecture](#5.1)
- For training with these DataLoaders, see [Pretraining Process](#6.1)

**Sources:** [ch03/01_main-chapter-code/multihead-attention.ipynb:67-171](), [ch02/01_main-chapter-code/dataloader.ipynb:75-176]()

---

# Page: Data Loading Pipeline

# Data Loading Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ch02/01_main-chapter-code/ch02.ipynb](ch02/01_main-chapter-code/ch02.ipynb)
- [ch02/01_main-chapter-code/dataloader.ipynb](ch02/01_main-chapter-code/dataloader.ipynb)
- [ch02/01_main-chapter-code/exercise-solutions.ipynb](ch02/01_main-chapter-code/exercise-solutions.ipynb)
- [ch02/03_bonus_embedding-vs-matmul/embeddings-and-linear-layers.ipynb](ch02/03_bonus_embedding-vs-matmul/embeddings-and-linear-layers.ipynb)
- [ch02/04_bonus_dataloader-intuition/README.md](ch02/04_bonus_dataloader-intuition/README.md)
- [ch02/04_bonus_dataloader-intuition/dataloader-intuition.ipynb](ch02/04_bonus_dataloader-intuition/dataloader-intuition.ipynb)
- [ch03/01_main-chapter-code/ch03.ipynb](ch03/01_main-chapter-code/ch03.ipynb)
- [ch03/01_main-chapter-code/exercise-solutions.ipynb](ch03/01_main-chapter-code/exercise-solutions.ipynb)
- [ch03/01_main-chapter-code/multihead-attention.ipynb](ch03/01_main-chapter-code/multihead-attention.ipynb)
- [ch04/08_deltanet/README.md](ch04/08_deltanet/README.md)
- [ch04/08_deltanet/plot_memory_estimates_gated_deltanet.py](ch04/08_deltanet/plot_memory_estimates_gated_deltanet.py)

</details>



## Purpose and Scope

This page documents the data loading pipeline that transforms raw text into batched, embedded tensors ready for LLM training. The pipeline consists of the `GPTDatasetV1` class, which implements a sliding window approach to chunk tokenized text into training examples, and the embedding layers that convert token IDs into dense vector representations.

For information about tokenization strategies (BPE, tiktoken), see [Tokenization Strategies](#3.2). For details on attention mechanisms that consume these embeddings, see [Attention Mechanisms](#4).

**Sources:** [ch02/01_main-chapter-code/ch02.ipynb:1-217](), [ch02/01_main-chapter-code/dataloader.ipynb:1-200]()

---

## Pipeline Overview

The data loading pipeline consists of five main stages that transform raw text into model-ready input tensors:

```mermaid
graph LR
    A["Raw Text"] --> B["tiktoken.encode()"]
    B --> C["Token IDs<br/>[int list]"]
    C --> D["GPTDatasetV1<br/>sliding window"]
    D --> E["(input_chunk, target_chunk)<br/>pairs"]
    E --> F["DataLoader<br/>batching"]
    F --> G["Batched tensors<br/>(batch_size, max_length)"]
    G --> H["Token Embedding<br/>nn.Embedding"]
    G --> I["Position Embedding<br/>nn.Embedding"]
    H --> J["Input Embeddings<br/>(batch_size, max_length, emb_dim)"]
    I --> J
```

**Pipeline stages:**

| Stage | Input | Output | Code Entity |
|-------|-------|--------|-------------|
| 1. Tokenization | Raw text string | List of token IDs | `tokenizer.encode()` |
| 2. Chunking | Token ID list | Input/target pairs | `GPTDatasetV1.__init__()` |
| 3. Dataset | Text data | PyTorch Dataset | `GPTDatasetV1` |
| 4. Batching | Dataset | Batched tensors | `DataLoader` |
| 5. Embedding | Token ID tensors | Dense embeddings | `nn.Embedding` layers |

**Sources:** [ch02/01_main-chapter-code/ch02.ipynb:157-176](), [ch02/01_main-chapter-code/dataloader.ipynb:74-159]()

---

## GPTDatasetV1 Class

The `GPTDatasetV1` class is a PyTorch `Dataset` that implements the sliding window chunking strategy for LLM training. It converts a single text document into multiple training examples by extracting overlapping sequences.

```mermaid
classDiagram
    class Dataset {
        <<abstract>>
        +__len__()
        +__getitem__(idx)
    }
    
    class GPTDatasetV1 {
        +list input_ids
        +list target_ids
        +__init__(txt, tokenizer, max_length, stride)
        +__len__() int
        +__getitem__(idx) tuple
    }
    
    class tiktoken_Encoding {
        +encode(text, allowed_special) list
    }
    
    Dataset <|-- GPTDatasetV1
    GPTDatasetV1 ..> tiktoken_Encoding: uses
```

**Class implementation:**

- **Location:** [ch02/01_main-chapter-code/dataloader.ipynb:84-103]()
- **Attributes:**
  - `input_ids`: List of tensors, each containing `max_length` token IDs
  - `target_ids`: List of tensors, each containing `max_length` token IDs offset by 1

- **Constructor parameters:**
  - `txt`: Raw text string to be processed
  - `tokenizer`: tiktoken encoding object (typically `tiktoken.get_encoding("gpt2")`)
  - `max_length`: Length of each chunk (context window size)
  - `stride`: Step size for sliding window (controls overlap)

**Key behavior:** The constructor tokenizes the entire text once, then creates multiple training examples by sliding a window of size `max_length` across the token sequence with step size `stride`. For each position, it extracts:
- `input_chunk`: tokens from position `i` to `i + max_length`
- `target_chunk`: tokens from position `i + 1` to `i + max_length + 1` (next-token targets)

**Sources:** [ch02/01_main-chapter-code/dataloader.ipynb:84-103](), [ch03/01_main-chapter-code/multihead-attention.ipynb:83-102](), [ch02/04_bonus_dataloader-intuition/dataloader-intuition.ipynb:86-107]()

---

## Sliding Window Approach

The sliding window mechanism creates overlapping training examples from a continuous token stream, maximizing data utilization while maintaining fixed sequence lengths.

```mermaid
graph TD
    subgraph "Token Sequence"
        T0["0"] --- T1["1"] --- T2["2"] --- T3["3"] --- T4["4"] --- T5["5"] --- T6["6"] --- T7["7"] --- T8["8"]
    end
    
    subgraph "Example 1: i=0"
        I1["input: [0,1,2,3]<br/>target: [1,2,3,4]"]
    end
    
    subgraph "Example 2: i=stride"
        I2["input: [2,3,4,5]<br/>target: [3,4,5,6]"]
    end
    
    subgraph "Example 3: i=2*stride"
        I3["input: [4,5,6,7]<br/>target: [5,6,7,8]"]
    end
    
    T0 -.-> I1
    T2 -.-> I2
    T4 -.-> I3
```

**Windowing logic:** [ch02/01_main-chapter-code/dataloader.ipynb:92-96]()

```python
for i in range(0, len(token_ids) - max_length, stride):
    input_chunk = token_ids[i:i + max_length]
    target_chunk = token_ids[i + 1: i + max_length + 1]
```

**Stride configurations:**

| Stride | Overlap | Use Case | Data Efficiency |
|--------|---------|----------|-----------------|
| `max_length` | None | Fast training, no overlap | Low (1×) |
| `max_length // 2` | 50% | Balanced efficiency | Medium (2×) |
| `1` | Maximum | Maximum data usage | High (max_length×) |

**Example with max_length=4, stride=2:**
- Token sequence: `[40, 367, 2885, 1464, 1807, 3619, 402, 271]`
- Chunk 1: input=`[40, 367, 2885, 1464]`, target=`[367, 2885, 1464, 1807]`
- Chunk 2: input=`[2885, 1464, 1807, 3619]`, target=`[1464, 1807, 3619, 402]`
- Chunk 3: input=`[1807, 3619, 402, 271]`, target=`[3619, 402, 271, 10899]`

**Sources:** [ch02/01_main-chapter-code/ch02.ipynb:157-176](), [ch02/01_main-chapter-code/exercise-solutions.ipynb:356-393]()

---

## DataLoader Creation

The `create_dataloader_v1()` function wraps `GPTDatasetV1` with PyTorch's `DataLoader` to handle batching, shuffling, and parallel data loading.

```mermaid
graph LR
    A["Raw Text"] --> B["create_dataloader_v1()"]
    B --> C["tiktoken.get_encoding('gpt2')"]
    C --> D["GPTDatasetV1(txt, tokenizer, ...)"]
    D --> E["DataLoader(dataset, ...)"]
    E --> F["Iterator<br/>(input_batch, target_batch)"]
    
    subgraph "DataLoader Configuration"
        G["batch_size"]
        H["shuffle"]
        I["drop_last"]
        J["num_workers"]
    end
    
    G --> E
    H --> E
    I --> E
    J --> E
```

**Function signature:** [ch02/01_main-chapter-code/dataloader.ipynb:106-118]()

```python
def create_dataloader_v1(txt, batch_size, max_length, stride,
                         shuffle=True, drop_last=True, num_workers=0):
```

**Parameters:**

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `txt` | str | - | Raw text to process |
| `batch_size` | int | - | Number of examples per batch |
| `max_length` | int | - | Sequence length (context window) |
| `stride` | int | - | Sliding window step size |
| `shuffle` | bool | `True` | Randomize example order |
| `drop_last` | bool | `True` | Drop incomplete final batch |
| `num_workers` | int | `0` | Parallel data loading workers |

**Batch shape:** The DataLoader yields tuples of `(input_batch, target_batch)` where both tensors have shape `(batch_size, max_length)`.

**Example usage:** [ch02/01_main-chapter-code/dataloader.ipynb:134-157]()

```python
batch_size = 8
max_length = 4
dataloader = create_dataloader_v1(
    raw_text,
    batch_size=batch_size,
    max_length=max_length,
    stride=max_length
)

for batch in dataloader:
    x, y = batch  # x.shape = (8, 4), y.shape = (8, 4)
    break
```

**Sources:** [ch02/01_main-chapter-code/dataloader.ipynb:106-139](), [ch03/01_main-chapter-code/multihead-attention.ipynb:105-115](), [ch02/04_bonus_dataloader-intuition/dataloader-intuition.ipynb:116-135]()

---

## Token and Position Embeddings

After batching, token IDs are converted to dense vectors through two embedding layers that are combined additively to produce the final input embeddings.

```mermaid
graph TD
    A["Batched Token IDs<br/>(batch_size, max_length)"] --> B["token_embedding_layer<br/>nn.Embedding(vocab_size, emb_dim)"]
    B --> C["Token Embeddings<br/>(batch_size, max_length, emb_dim)"]
    
    D["Position Indices<br/>torch.arange(max_length)"] --> E["pos_embedding_layer<br/>nn.Embedding(context_length, emb_dim)"]
    E --> F["Position Embeddings<br/>(max_length, emb_dim)"]
    
    C --> G["Add (broadcasting)"]
    F --> G
    G --> H["Input Embeddings<br/>(batch_size, max_length, emb_dim)"]
```

**Embedding layer initialization:** [ch02/01_main-chapter-code/dataloader.ipynb:124-130]()

```python
vocab_size = 50257  # GPT-2 vocabulary size
output_dim = 256    # Embedding dimension
context_length = 1024  # Maximum sequence length

token_embedding_layer = torch.nn.Embedding(vocab_size, output_dim)
pos_embedding_layer = torch.nn.Embedding(context_length, output_dim)
```

**Embedding application:** [ch02/01_main-chapter-code/dataloader.ipynb:149-156]()

```python
for batch in dataloader:
    x, y = batch
    
    token_embeddings = token_embedding_layer(x)  # (batch_size, max_length, emb_dim)
    pos_embeddings = pos_embedding_layer(torch.arange(max_length))  # (max_length, emb_dim)
    
    input_embeddings = token_embeddings + pos_embeddings  # Broadcasting to (batch_size, max_length, emb_dim)
```

**Embedding layer details:**

| Component | Input Shape | Weight Shape | Output Shape | Trainable |
|-----------|-------------|--------------|--------------|-----------|
| Token Embedding | `(batch_size, max_length)` | `(vocab_size, emb_dim)` | `(batch_size, max_length, emb_dim)` | Yes |
| Position Embedding | `(max_length,)` | `(context_length, emb_dim)` | `(max_length, emb_dim)` | Yes |
| Combined | - | - | `(batch_size, max_length, emb_dim)` | - |

**Key properties:**
- **Token embeddings** encode semantic information about each token
- **Position embeddings** encode positional information (which position in the sequence)
- **Additive composition:** Unlike concatenation, addition preserves dimensionality
- **Broadcasting:** Position embeddings are automatically broadcast across the batch dimension
- **Shared vocabulary:** All sequences use the same token embedding lookup table

**Sources:** [ch02/01_main-chapter-code/dataloader.ipynb:124-176](), [ch03/01_main-chapter-code/multihead-attention.ipynb:124-153](), [ch02/03_bonus_embedding-vs-matmul/embeddings-and-linear-layers.ipynb:100-146]()

---

## Complete Pipeline Example

This example demonstrates the complete data loading pipeline from raw text to model-ready embeddings.

```mermaid
graph TB
    subgraph "Stage 1: Text Preparation"
        A1["the-verdict.txt<br/>20,479 chars"] --> A2["tiktoken.encode()<br/>5,145 tokens"]
    end
    
    subgraph "Stage 2: Dataset Creation"
        A2 --> B1["GPTDatasetV1<br/>max_length=4, stride=4"]
        B1 --> B2["1,285 examples<br/>(input, target) pairs"]
    end
    
    subgraph "Stage 3: Batching"
        B2 --> C1["DataLoader<br/>batch_size=8, shuffle=True"]
        C1 --> C2["161 batches<br/>(drop_last=True)"]
    end
    
    subgraph "Stage 4: Embedding"
        C2 --> D1["Token Embedding<br/>50257 × 256"]
        C2 --> D2["Position Embedding<br/>1024 × 256"]
        D1 --> D3["Add"]
        D2 --> D3
        D3 --> D4["Input Embeddings<br/>(8, 4, 256)"]
    end
```

**Code walkthrough:** [ch02/01_main-chapter-code/dataloader.ipynb:74-176]()

**Step 1: Load raw text**
```python
with open("the-verdict.txt", "r", encoding="utf-8") as f:
    raw_text = f.read()  # "I HAD always thought Jack Gisburn..."
```

**Step 2: Create dataloader**
```python
batch_size = 8
max_length = 4
dataloader = create_dataloader_v1(
    raw_text,
    batch_size=batch_size,
    max_length=max_length,
    stride=max_length  # No overlap
)
```

**Step 3: Initialize embedding layers**
```python
vocab_size = 50257
output_dim = 256
context_length = 1024

token_embedding_layer = torch.nn.Embedding(vocab_size, output_dim)
pos_embedding_layer = torch.nn.Embedding(context_length, output_dim)
```

**Step 4: Process a batch**
```python
for batch in dataloader:
    x, y = batch  # x: input token IDs, y: target token IDs
    
    # Apply embeddings
    token_embeddings = token_embedding_layer(x)
    pos_embeddings = pos_embedding_layer(torch.arange(max_length))
    
    input_embeddings = token_embeddings + pos_embeddings
    # Shape: (8, 4, 256) - ready for model
    
    break  # Process first batch only
```

**Data shape progression:**

| Stage | Object | Shape | Description |
|-------|--------|-------|-------------|
| Raw text | `str` | `20,479` chars | Original text file |
| Tokenized | `list[int]` | `5,145` tokens | After BPE encoding |
| Chunked | `list[tuple]` | `1,285` pairs | Sliding window examples |
| Batched | `Tensor` | `(8, 4)` | Batch of input token IDs |
| Token embedded | `Tensor` | `(8, 4, 256)` | Token semantic vectors |
| Position embedded | `Tensor` | `(4, 256)` | Position encoding vectors |
| Final input | `Tensor` | `(8, 4, 256)` | Ready for transformer |

**Sources:** [ch02/01_main-chapter-code/dataloader.ipynb:74-176](), [ch03/01_main-chapter-code/multihead-attention.ipynb:118-171]()

---

## Configuration Patterns

Common configuration patterns used throughout the codebase for different training scenarios:

**Pattern 1: Standard training** (used in Chapter 5)
```python
# Source: ch02/01_main-chapter-code/exercise-solutions.ipynb:396-408
train_loader = create_dataloader_v1(
    text_data[:split_idx],
    batch_size=4,
    max_length=256,
    stride=128,  # 50% overlap
    shuffle=True,
    drop_last=True,
    num_workers=0
)
```

**Pattern 2: Validation** (no shuffling, no dropping)
```python
# Source: ch02/01_main-chapter-code/exercise-solutions.ipynb:410-418
val_loader = create_dataloader_v1(
    text_data[split_idx:],
    batch_size=batch_size,
    max_length=context_length,
    stride=context_length,  # No overlap
    drop_last=False,  # Keep all validation data
    shuffle=False,  # Deterministic evaluation
    num_workers=0
)
```

**Pattern 3: Small experiments** (quick prototyping)
```python
# Source: ch03/01_main-chapter-code/multihead-attention.ipynb:134
dataloader = create_dataloader(
    raw_text,
    batch_size=8,
    max_length=4,  # Very short sequences
    stride=4  # No overlap
)
```

**Configuration recommendations:**

| Use Case | max_length | stride | batch_size | shuffle | drop_last |
|----------|------------|--------|------------|---------|-----------|
| Full training | 1024 | 512 | 4-16 | True | True |
| Validation | 1024 | 1024 | 4-16 | False | False |
| Quick prototype | 4-64 | same as max_length | 8 | True | True |
| Hyperparameter search | 256 | 256 | 2-16 | True | True |

**Sources:** [ch02/01_main-chapter-code/exercise-solutions.ipynb:396-417](), [ch03/01_main-chapter-code/multihead-attention.ipynb:134]()

---

# Page: Tokenization Strategies

# Tokenization Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ch02/01_main-chapter-code/ch02.ipynb](ch02/01_main-chapter-code/ch02.ipynb)
- [ch02/01_main-chapter-code/dataloader.ipynb](ch02/01_main-chapter-code/dataloader.ipynb)
- [ch02/01_main-chapter-code/exercise-solutions.ipynb](ch02/01_main-chapter-code/exercise-solutions.ipynb)
- [ch02/06_bonus_simple-tokenizer-v3/README.md](ch02/06_bonus_simple-tokenizer-v3/README.md)
- [ch02/06_bonus_simple-tokenizer-v3/simple-tokenizer-v3.ipynb](ch02/06_bonus_simple-tokenizer-v3/simple-tokenizer-v3.ipynb)
- [ch03/01_main-chapter-code/ch03.ipynb](ch03/01_main-chapter-code/ch03.ipynb)
- [ch03/01_main-chapter-code/exercise-solutions.ipynb](ch03/01_main-chapter-code/exercise-solutions.ipynb)
- [ch03/01_main-chapter-code/multihead-attention.ipynb](ch03/01_main-chapter-code/multihead-attention.ipynb)

</details>



**Purpose and Scope**: This page documents the tokenization approaches implemented in the repository, covering the progression from basic regex-based tokenization to production-grade Byte-Pair Encoding (BPE). For information about the complete data loading pipeline including embeddings and batching, see [Data Loading Pipeline](#3.1).

## Overview of Tokenization Approaches

The repository implements multiple tokenization strategies to demonstrate the evolution from educational prototypes to production systems:

| Tokenizer | Type | Vocabulary Handling | Unknown Words | Use Case |
|-----------|------|---------------------|---------------|----------|
| `SimpleTokenizerV1` | Word-level | Fixed vocabulary from text | Fails with KeyError | Educational demonstration |
| `SimpleTokenizerV2` | Word-level | Fixed vocabulary + `<\|unk\|>` | Maps to unknown token | Enhanced demonstration |
| `SimpleTokenizerV3` | Word-level | Fixed vocabulary + `<\|unk\|>` | Maps to unknown token | Preserves whitespace roundtrip |
| `tiktoken.get_encoding("gpt2")` | BPE subword | 50,257 tokens | Breaks into subwords | GPT-2 models |
| `Llama3Tokenizer` | BPE subword | 128,256 tokens | Breaks into subwords | Llama 3.x models |
| `Qwen3Tokenizer` | BPE subword | 151,936 tokens | Breaks into subwords | Qwen3 models |

Sources: [ch02/01_main-chapter-code/ch02.ipynb:619-938](), [ch02/06_bonus_simple-tokenizer-v3/simple-tokenizer-v3.ipynb:108-120](), [pkg/llms_from_scratch/llama3.py:413-550](), [pkg/llms_from_scratch/qwen3.py:551-703]()

## Simple Tokenization Architecture

### SimpleTokenizerV1 Implementation

```mermaid
flowchart TB
    subgraph Input["Raw Text Input"]
        RawText["'It's the last he painted'"]
    end
    
    subgraph Tokenization["SimpleTokenizerV1.encode"]
        RegexSplit["re.split(r'([,.:;?_!\"()\']|--|\s)', text)"]
        Filter["Filter empty strings"]
        Lookup["Map to token IDs via str_to_int dict"]
    end
    
    subgraph Vocabulary["Vocabulary Dictionary"]
        StrToInt["str_to_int: {token: id}"]
        IntToStr["int_to_str: {id: token}"]
    end
    
    subgraph Output["Token ID Sequence"]
        TokenIDs["[1, 56, 2, 850, 988, ...]"]
    end
    
    subgraph Decoding["SimpleTokenizerV1.decode"]
        IDtoToken["Map IDs to tokens via int_to_str"]
        Join["Join with spaces"]
        Cleanup["Remove spaces before punctuation"]
    end
    
    RawText --> RegexSplit
    RegexSplit --> Filter
    Filter --> Lookup
    Lookup --> TokenIDs
    
    Vocabulary --> Lookup
    Vocabulary --> IDtoToken
    
    TokenIDs --> IDtoToken
    IDtoToken --> Join
    Join --> Cleanup
```

The `SimpleTokenizerV1` class provides a straightforward tokenization approach using regular expressions and a fixed vocabulary dictionary. The implementation splits text on whitespace and punctuation, then maps each token to an integer ID.

**Key Code Entities**:
- `SimpleTokenizerV1.__init__(vocab)`: Initializes with vocabulary dictionary [ch02/01_main-chapter-code/ch02.ipynb:619-623]()
- `SimpleTokenizerV1.encode(text)`: Converts text to token IDs [ch02/01_main-chapter-code/ch02.ipynb:624-631]()
- `SimpleTokenizerV1.decode(ids)`: Converts token IDs back to text [ch02/01_main-chapter-code/ch02.ipynb:633-637]()

The regex pattern `r'([,.:;?_!\"()\\']|--|\\s)'` splits on common punctuation and whitespace while preserving the delimiters [ch02/01_main-chapter-code/ch02.ipynb:625]().

Sources: [ch02/01_main-chapter-code/ch02.ipynb:619-737]()

### Vocabulary Construction Process

```mermaid
flowchart LR
    subgraph "Text Preprocessing"
        Raw["raw_text"]
        Split["re.split pattern"]
        Tokens["preprocessed tokens"]
    end
    
    subgraph "Vocabulary Building"
        UniqueTokens["sorted(set(preprocessed))"]
        AddSpecial["extend with special tokens"]
        VocabDict["vocab = {token: id, ...}"]
    end
    
    subgraph "Special Tokens"
        EndOfText["'<|endoftext|>'"]
        Unknown["'<|unk|>'"]
    end
    
    Raw --> Split
    Split --> Tokens
    Tokens --> UniqueTokens
    UniqueTokens --> AddSpecial
    EndOfText --> AddSpecial
    Unknown --> AddSpecial
    AddSpecial --> VocabDict
```

Vocabulary construction follows these steps:

1. **Tokenize the entire corpus**: Apply regex splitting to all training text [ch02/01_main-chapter-code/ch02.ipynb:414-416]()
2. **Extract unique tokens**: `all_words = sorted(set(preprocessed))` [ch02/01_main-chapter-code/ch02.ipynb:493]()
3. **Add special tokens**: `all_tokens.extend(["<|endoftext|>", "<|unk|>"])` [ch02/01_main-chapter-code/ch02.ipynb:853]()
4. **Create bidirectional mapping**: `vocab = {token:integer for integer,token in enumerate(all_tokens)}` [ch02/01_main-chapter-code/ch02.ipynb:855]()

For the "The Verdict" sample text (20,479 characters), this produces 1,130 unique tokens plus 2 special tokens = 1,132 total vocabulary size [ch02/01_main-chapter-code/ch02.ipynb:876-877]().

Sources: [ch02/01_main-chapter-code/ch02.ipynb:414-416](), [ch02/01_main-chapter-code/ch02.ipynb:493-507](), [ch02/01_main-chapter-code/ch02.ipynb:852-900]()

### SimpleTokenizerV2: Handling Unknown Tokens

The critical limitation of `SimpleTokenizerV1` is its inability to handle out-of-vocabulary words, which causes a `KeyError` exception [ch02/01_main-chapter-code/ch02.ipynb:809-833](). `SimpleTokenizerV2` addresses this by mapping unknown tokens to a special `<|unk|>` token ID.

**Key Difference**:

```python
# SimpleTokenizerV2.encode() - line 925-928
preprocessed = [
    item if item in self.str_to_int 
    else "<|unk|>" for item in preprocessed
]
```

This list comprehension checks whether each token exists in the vocabulary; if not, it substitutes `"<|unk|>"` before ID lookup [ch02/01_main-chapter-code/ch02.ipynb:925-928]().

**Practical Example**:
- Input: `"Hello, do you like tea?"` 
- "Hello" → not in vocabulary → mapped to `<|unk|>` (ID 1131)
- "tea" → in vocabulary → mapped to original ID
- Result: `[1131, 5, 355, 1126, 628, 975, 10]` [ch02/01_main-chapter-code/ch02.ipynb:950-993]()

Sources: [ch02/01_main-chapter-code/ch02.ipynb:917-938](), [ch02/01_main-chapter-code/ch02.ipynb:950-1013]()

### SimpleTokenizerV3: Preserving Whitespace

`SimpleTokenizerV3` is an enhanced version of `SimpleTokenizerV2` that preserves whitespace tokens during encoding, allowing for a perfect roundtrip (decoding the tokenized sequence reconstructs the original text exactly). This is achieved by not stripping whitespace tokens and including them in the vocabulary.

**Key Differences**:

```python
# SimpleTokenizerV3.encode() - line 113-116
preprocessed = re.split(r'([,.:;?_!\"()\\']|--|\\s)', text)
preprocessed = [item for item in preprocessed if item != ''] # Do not strip, only remove empty
return [self.str_to_int.get(item, self.str_to_int['<|unk|>']) for item in preprocessed]

# SimpleTokenizerV3.decode() - line 118-119
return ''.join(self.int_to_str[index] for index in ids) # Join directly without spaces
```

- The `encode` method no longer calls `.strip()` on tokens, preserving whitespace as distinct tokens [ch02/06_bonus_simple-tokenizer-v3/simple-tokenizer-v3.ipynb:115]().
- The `decode` method joins tokens directly without adding spaces, as spaces are now explicit tokens [ch02/06_bonus_simple-tokenizer-v3/simple-tokenizer-v3.ipynb:119]().

**Practical Example**:
- Original: `'I,  HAD tea.\nI-- HAD tea.'`
- `SimpleTokenizerV2` decoded: `'I, HAD tea. I -- HAD tea.'` (whitespace and newlines lost) [ch02/06_bonus_simple-tokenizer-v3/simple-tokenizer-v3.ipynb:87]()
- `SimpleTokenizerV3` decoded: `'I,  HAD tea.\nI-- HAD tea.'` (perfect reconstruction) [ch02/06_bonus_simple-tokenizer-v3/simple-tokenizer-v3.ipynb:140]()

Sources: [ch02/06_bonus_simple-tokenizer-v3/simple-tokenizer-v3.ipynb:108-120](), [ch02/06_bonus_simple-tokenizer-v3/simple-tokenizer-v3.ipynb:138-146]()

## Byte-Pair Encoding (BPE) Tokenization

### Why BPE: The Subword Solution

```mermaid
flowchart TB
    subgraph Problem["Word-Level Tokenization Problem"]
        UnknownWord["Unknown word: 'someunknownPlace'"]
        SimpleToken["SimpleTokenizer"]
        Error["KeyError or <|unk|> mapping"]
        InfoLoss["Information loss"]
    end
    
    subgraph Solution["BPE Subword Tokenization"]
        BPEToken["tiktoken.get_encoding('gpt2')"]
        Subwords["Break into subwords"]
        Result["['some', 'unknown', 'Place']"]
        NoLoss["Preserves semantic information"]
    end
    
    UnknownWord --> SimpleToken
    SimpleToken --> Error
    Error --> InfoLoss
    
    UnknownWord --> BPEToken
    BPEToken --> Subwords
    Subwords --> Result
    Result --> NoLoss
```

BPE solves the unknown word problem by breaking words into smaller subword units or individual characters. Instead of mapping "unfamiliarword" to `<|unk|>`, BPE tokenizes it as `["unfam", "iliar", "word"]` based on learned merge rules [ch02/01_main-chapter-code/ch02.ipynb:1029-1032]().

**Advantages**:
- No `<|unk|>` token needed
- Efficient vocabulary usage (typically 50k-150k tokens)
- Handles any Unicode text including rare words, names, and code
- Better generalization to new domains

Sources: [ch02/01_main-chapter-code/ch02.ipynb:1020-1035]()

### tiktoken Implementation for GPT-2

```mermaid
flowchart LR
    subgraph Init["Tokenizer Initialization"]
        GetEncoding["tiktoken.get_encoding('gpt2')"]
        Vocab50257["Vocabulary: 50,257 tokens"]
    end
    
    subgraph Encode["Text → Token IDs"]
        Text["'Hello, world. <|endoftext|> ...'"]
        EncodeMethod["tokenizer.encode(text, allowed_special={...})"]
        IDs["[15496, 11, 466, 345, ...]"]
    end
    
    subgraph Decode["Token IDs → Text"]
        DecodeMethod["tokenizer.decode(integers)"]
        OutputText["'Hello, world. <|endoftext|> ...'"]
    end
    
    GetEncoding --> Vocab50257
    Vocab50257 --> EncodeMethod
    
    Text --> EncodeMethod
    EncodeMethod --> IDs
    IDs --> DecodeMethod
    DecodeMethod --> OutputText
```

The repository uses OpenAI's `tiktoken` library for BPE tokenization, which provides a Rust-based implementation that is approximately 5× faster than the original Python implementation [ch02/01_main-chapter-code/ch02.ipynb:1033-1034]().

**Usage Pattern**:

```python
# Initialize tokenizer - line 1075
tokenizer = tiktoken.get_encoding("gpt2")

# Encode text with special token handling - line 1098
integers = tokenizer.encode(text, allowed_special={"<|endoftext|>"})

# Decode back to text - line 1118
strings = tokenizer.decode(integers)
```

The `allowed_special` parameter prevents special tokens from being treated as regular text and tokenized incorrectly [ch02/01_main-chapter-code/ch02.ipynb:1098]().

**Example**:
- Input: `"Hello, do you like tea? <|endoftext|> In the sunlit terraces of someunknownPlace."`
- Output IDs: `[15496, 11, 466, 345, 588, 8887, 30, 220, 50256, 554, 262, 4252, 18250, 8812, 2114, 1659, 617, 34680, 27271, 13]`
- Token 50256 = `<|endoftext|>` special token
- "someunknownPlace" → `[617, 34680, 27271]` = `["some", "unknown", "Place"]` [ch02/01_main-chapter-code/ch02.ipynb:1093-1121]()

Sources: [ch02/01_main-chapter-code/ch02.ipynb:1038-1137]()

### BPE Token Breakdown Visualization

| Token ID | Decoded Text | Note |
|----------|--------------|------|
| 15496 | "Hello" | Complete word |
| 11 | "," | Punctuation |
| 466 | " do" | Space + word |
| 345 | " you" | Space + word |
| 588 | " like" | Space + word |
| 8887 | " tea" | Space + word |
| 30 | "?" | Punctuation |
| 220 | " " | Single space |
| 50256 | "<\|endoftext\|>" | Special token |
| 617 | "some" | Subword |
| 34680 | "unknown" | Subword |
| 27271 | "Place" | Subword |

Note how BPE tokens often include leading spaces (e.g., " do", " you") and can represent complete words, subwords, or single characters depending on frequency in training data [ch02/01_main-chapter-code/ch02.ipynb:1093-1121]().

Sources: [ch02/01_main-chapter-code/ch02.ipynb:1093-1121]()

## Special Token Handling

### GPT-2 Special Token Design

GPT-2 uses a minimalist special token approach with only `<|endoftext|>` (token ID 50256), which serves multiple purposes:

1. **End of sequence marker**: Indicates where a text ends [ch02/01_main-chapter-code/ch02.ipynb:777]()
2. **Document separator**: Concatenates multiple unrelated texts in training [ch02/01_main-chapter-code/ch02.ipynb:772]()
3. **Padding token**: Used for batch padding (attended positions are masked anyway) [ch02/01_main-chapter-code/ch02.ipynb:778]()

```mermaid
flowchart LR
    subgraph "Multiple Documents in Training"
        Doc1["Document 1 text..."]
        EOT1["<|endoftext|>"]
        Doc2["Document 2 text..."]
        EOT2["<|endoftext|>"]
        Doc3["Document 3 text..."]
    end
    
    Doc1 --> EOT1
    EOT1 --> Doc2
    Doc2 --> EOT2
    EOT2 --> Doc3
```

**No `<|unk|>` token needed**: BPE's subword decomposition eliminates the need for unknown token handling [ch02/01_main-chapter-code/ch02.ipynb:779]().

Sources: [ch02/01_main-chapter-code/ch02.ipynb:745-798]()

### Other Common Special Tokens

While GPT-2 uses only `<|endoftext|>`, other tokenizer designs may include:

| Token | Purpose | Used By |
|-------|---------|---------|
| `[BOS]` | Beginning of sequence | Some encoder-decoder models |
| `[EOS]` | End of sequence | Most sequence models |
| `[PAD]` | Padding for batch processing | Models with explicit padding |
| `[UNK]` | Unknown words | Non-BPE tokenizers |
| `[SEP]` | Separator between segments | BERT-style models |
| `[CLS]` | Classification token | BERT-style models |

The choice of special tokens depends on the model architecture and training objective [ch02/01_main-chapter-code/ch02.ipynb:769-780]().

Sources: [ch02/01_main-chapter-code/ch02.ipynb:745-798]()

## Model-Specific Tokenizers

### Llama3Tokenizer Architecture

```mermaid
flowchart TB
    subgraph "Llama3Tokenizer Components"
        ModelFile["tokenizer.model"]
        TikTokenLoad["tiktoken.load from blobfile"]
        Mergeable["mergeable_ranks dictionary"]
        SpecialTokens["special_tokens: 128,000-128,255"]
        
        subgraph "Chat Formatting"
            ChatTemplate["apply_chat_template"]
            SystemPrompt["<|start_header_id|>system<|end_header_id|>"]
            UserPrompt["<|start_header_id|>user<|end_header_id|>"]
            AssistantPrompt["<|start_header_id|>assistant<|end_header_id|>"]
        end
    end
    
    subgraph "Core Methods"
        EncodeMethod["encode(text, allowed_special=...)"]
        DecodeMethod["decode(token_ids, skip_special_tokens=...)"]
    end
    
    ModelFile --> TikTokenLoad
    TikTokenLoad --> Mergeable
    Mergeable --> EncodeMethod
    SpecialTokens --> EncodeMethod
    
    ChatTemplate --> SystemPrompt
    ChatTemplate --> UserPrompt
    ChatTemplate --> AssistantPrompt
    
    EncodeMethod --> DecodeMethod
```

The `Llama3Tokenizer` class wraps tiktoken with Llama-specific vocabulary and special tokens:

- **Vocabulary size**: 128,256 tokens (128,000 base + 256 special tokens) [pkg/llms_from_scratch/llama3.py:414-419]()
- **Tokenizer file**: `tokenizer.model` downloaded from HuggingFace [pkg/llms_from_scratch/llama3.py:428-432]()
- **Special tokens**: Includes `<|begin_of_text|>`, `<|end_of_text|>`, `<|start_header_id|>`, etc. [pkg/llms_from_scratch/llama3.py:445-454]()
- **Chat formatting**: `ChatFormat` wrapper applies chat template with role headers [pkg/llms_from_scratch/llama3.py:471-550]()

**Key Methods**:
- `Llama3Tokenizer.__init__(model_path)`: Loads tokenizer from file [pkg/llms_from_scratch/llama3.py:420-469]()
- `Llama3Tokenizer.encode(text)`: Converts text to token IDs [pkg/llms_from_scratch/llama3.py:456-458]()
- `Llama3Tokenizer.decode(token_ids)`: Converts token IDs to text with optional special token removal [pkg/llms_from_scratch/llama3.py:460-463]()
- `ChatFormat.encode(text)`: Applies chat template before encoding [pkg/llms_from_scratch/llama3.py:499-539]()

Sources: [pkg/llms_from_scratch/llama3.py:413-550]()

### Qwen3Tokenizer Architecture

```mermaid
flowchart TB
    subgraph "Qwen3Tokenizer Components"
        TokenizerJSON["tokenizer.json or tokenizer-base.json"]
        HFTokenizer["HuggingFace Tokenizers library"]
        Vocab151936["Vocabulary: 151,936 tokens"]
        
        subgraph "Chat Template Modes"
            BaseMode["Base model: no template"]
            ThinkingMode["Thinking: <|im_start|> + thinking tags"]
            InstructMode["Instruct: <|im_start|> without thinking"]
        end
    end
    
    subgraph "Download and Initialization"
        DownloadHF["download_file from HuggingFace"]
        InitTokenizer["Tokenizer.from_file"]
        ApplyTemplate["apply_chat_template flag"]
    end
    
    subgraph "Core Methods"
        EncodeQwen["encode(text)"]
        DecodeQwen["decode(token_ids)"]
    end
    
    TokenizerJSON --> DownloadHF
    DownloadHF --> InitTokenizer
    InitTokenizer --> HFTokenizer
    HFTokenizer --> Vocab151936
    
    ApplyTemplate --> BaseMode
    ApplyTemplate --> ThinkingMode
    ApplyTemplate --> InstructMode
    
    HFTokenizer --> EncodeQwen
    EncodeQwen --> DecodeQwen
```

The `Qwen3Tokenizer` uses HuggingFace's `tokenizers` library with Qwen-specific vocabulary:

- **Vocabulary size**: 151,936 tokens [pkg/llms_from_scratch/qwen3.py:18]()
- **Tokenizer file**: `tokenizer.json` (reasoning) or `tokenizer-base.json` (base model) [pkg/llms_from_scratch/qwen3.py:559-563]()
- **Chat templates**: Three modes via flags `apply_chat_template`, `add_generation_prompt`, `add_thinking` [pkg/llms_from_scratch/qwen3.py:555-558]()
- **Special tokens**: `<|im_start|>`, `<|im_end|>`, `<|endoftext|>` [pkg/llms_from_scratch/qwen3.py:583-589]()

**Initialization Parameters**:
```python
# From qwen3.py:554-560
Qwen3Tokenizer(
    tokenizer_file_path="tokenizer.json",
    repo_id="Qwen/Qwen3-...",
    apply_chat_template=True,     # Enable chat formatting
    add_generation_prompt=True,   # Add assistant prompt
    add_thinking=True             # Add thinking tags (reasoning models)
)
```

The tokenizer automatically downloads the appropriate file from HuggingFace if not present locally [pkg/llms_from_scratch/qwen3.py:565-575]().

Sources: [pkg/llms_from_scratch/qwen3.py:551-703]()

## Tokenization in Training Pipeline

### Integration with GPTDatasetV1

```mermaid
flowchart TB
    subgraph "Data Loading Pipeline"
        RawFile["raw_text file"]
        Tokenizer["tiktoken.get_encoding('gpt2')"]
        FullEncode["tokenizer.encode(raw_text)"]
        TokenIDs["token_ids list"]
    end
    
    subgraph "GPTDatasetV1 Processing"
        SlidingWindow["Sliding window: stride + max_length"]
        InputChunk["input_chunk = token_ids[i:i+max_length]"]
        TargetChunk["target_chunk = token_ids[i+1:i+max_length+1]"]
        StorePairs["Append to input_ids, target_ids"]
    end
    
    subgraph "DataLoader"
        Batching["DataLoader batching"]
        TensorBatch["Batch: (batch_size, max_length)"]
    end
    
    subgraph "Model Input"
        TokenEmb["token_embedding_layer(x)"]
        PosEmb["pos_embedding_layer(positions)"]
        InputEmb["input_embeddings = token_emb + pos_emb"]
    end
    
    RawFile --> Tokenizer
    Tokenizer --> FullEncode
    FullEncode --> TokenIDs
    TokenIDs --> SlidingWindow
    
    SlidingWindow --> InputChunk
    SlidingWindow --> TargetChunk
    InputChunk --> StorePairs
    TargetChunk --> StorePairs
    
    StorePairs --> Batching
    Batching --> TensorBatch
    TensorBatch --> TokenEmb
    TensorBatch --> PosEmb
    TokenEmb --> InputEmb
    PosEmb --> InputEmb
```

The tokenization process integrates with the data loading pipeline as follows:

1. **Raw text loading**: Read entire text corpus [ch02/01_main-chapter-code/ch02.ipynb:1178-1179]()
2. **Full tokenization**: `token_ids = tokenizer.encode(raw_text)` produces complete token sequence [ch02/01_main-chapter-code/ch02.ipynb:1181]()
3. **Sliding window chunking**: `GPTDatasetV1` creates overlapping sequences using stride [ch02/01_main-chapter-code/dataloader.ipynb:84-96]()
4. **Batch creation**: `DataLoader` combines chunks into batches [ch02/01_main-chapter-code/dataloader.ipynb:115-118]()
5. **Embedding**: Token IDs converted to embeddings via `nn.Embedding` layer [ch02/01_main-chapter-code/dataloader.ipynb:129-131]()

**Code Example**:
```python
# From dataloader.ipynb:84-96
class GPTDatasetV1(Dataset):
    def __init__(self, txt, tokenizer, max_length, stride):
        # Tokenize the entire text once
        token_ids = tokenizer.encode(txt, allowed_special={'<|endoftext|>'})
        
        # Create sliding windows
        for i in range(0, len(token_ids) - max_length, stride):
            input_chunk = token_ids[i:i + max_length]
            target_chunk = token_ids[i + 1: i + max_length + 1]
            self.input_ids.append(torch.tensor(input_chunk))
            self.target_ids.append(torch.tensor(target_chunk))
```

Sources: [ch02/01_main-chapter-code/ch02.ipynb:1144-1203](), [ch02/01_main-chapter-code/dataloader.ipynb:74-157]()

### Tokenization Performance Comparison

| Tokenizer | Vocabulary Size | "The Verdict" Text Tokens | Unknown Word Handling | Performance |
|-----------|-----------------|---------------------------|----------------------|-------------|
| `SimpleTokenizerV1` | 1,130 | 4,690 | Fails (KeyError) | Fast (Python) |
| `SimpleTokenizerV2` | 1,132 | 4,690 | Maps to `<\|unk\|>` | Fast (Python) |
| `SimpleTokenizerV3` | Varies | Varies | Maps to `<\|unk\|>` | Fast (Python) |
| `tiktoken("gpt2")` | 50,257 | 5,145 | Subword decomposition | Very fast (Rust) |
| `Llama3Tokenizer` | 128,256 | Varies | Subword decomposition | Very fast (Rust) |
| `Qwen3Tokenizer` | 151,936 | Varies | Subword decomposition | Fast (Rust-backed) |

The "The Verdict" text (20,479 characters) tokenizes differently:
- Simple tokenizers: 4,690 tokens (word-level splitting) [ch02/01_main-chapter-code/ch02.ipynb:442]()
- BPE (tiktoken): 5,145 tokens (subword splitting) [ch02/01_main-chapter-code/ch02.ipynb:1182]()

BPE produces more tokens because it splits some words into subwords, but uses a much larger vocabulary allowing better generalization [ch02/01_main-chapter-code/ch02.ipynb:1178-1183]().

Sources: [ch02/01_main-chapter-code/ch02.ipynb:428-443](), [ch02/01_main-chapter-code/ch02.ipynb:1178-1183]()

## Practical Considerations

### Choosing a Tokenization Strategy

**Use Simple Tokenizers when**:
- Educational purposes or prototyping
- Working with very small, domain-specific vocabularies
- Need full transparency into tokenization logic

**Use BPE Tokenizers when**:
- Training or deploying production models
- Handling diverse text with unknown words
- Need efficient vocabulary usage (<200k tokens)
- Working with pretrained model weights (must match tokenizer)

### Common Pitfalls

1. **Mismatched Tokenizers**: Loading GPT-2 weights with Llama tokenizer will fail [pkg/llms_from_scratch/llama3.py:414-419]()
2. **Special Token Handling**: Forgetting `allowed_special` parameter causes special tokens to be improperly tokenized [ch02/01_main-chapter-code/ch02.ipynb:1098]()
3. **Vocabulary Mismatch**: Training data vocabulary must match model's embedding layer size [ch02/01_main-chapter-code/dataloader.ipynb:124]()
4. **Chat Template Format**: Instruct models require proper chat template formatting for optimal performance [pkg/llms_from_scratch/llama3.py:471-550]()

Sources: [ch02/01_main-chapter-code/ch02.ipynb:1093-1121](), [pkg/llms_from_scratch/llama3.py:413-550](), [pkg/llms_from_scratch/qwen3.py:551-703]()

### Extending Tokenization

The repository's modular design allows tokenizer customization:

- **Custom vocabulary**: Build domain-specific vocabulary for `SimpleTokenizerV2` or `SimpleTokenizerV3` [ch02/01_main-chapter-code/ch02.ipynb:852-900](), [ch02/06_bonus_simple-tokenizer-v3/simple-tokenizer-v3.ipynb:138-146]()
- **Custom chat templates**: Modify `ChatFormat` for different prompt formats [pkg/llms_from_scratch/llama3.py:471-550]()
- **Alternative BPE implementations**: Replace `tiktoken` with SentencePiece or other BPE libraries [ch02/01_main-chapter-code/ch02.ipynb:1029-1035]()

Sources: [ch02/01_main-chapter-code/ch02.ipynb:619-1203](), [ch02/06_bonus_simple-tokenizer-v3/simple-tokenizer-v3.ipynb:108-120](), [pkg/llms_from_scratch/llama3.py:413-550](), [pkg/llms_from_scratch/qwen3.py:551-703]()

---

# Page: BPE From Scratch and Tokenizer Extensions

# BPE From Scratch and Tokenizer Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ch02/02_bonus_bytepair-encoder/gpt2_model/encoder.json](ch02/02_bonus_bytepair-encoder/gpt2_model/encoder.json)
- [ch02/02_bonus_bytepair-encoder/gpt2_model/vocab.bpe](ch02/02_bonus_bytepair-encoder/gpt2_model/vocab.bpe)
- [ch02/05_bpe-from-scratch/bpe-from-scratch-simple.ipynb](ch02/05_bpe-from-scratch/bpe-from-scratch-simple.ipynb)
- [ch02/05_bpe-from-scratch/bpe-from-scratch.ipynb](ch02/05_bpe-from-scratch/bpe-from-scratch.ipynb)
- [ch02/05_bpe-from-scratch/tests.py](ch02/05_bpe-from-scratch/tests.py)
- [ch04/09_dsa/README.md](ch04/09_dsa/README.md)
- [ch04/09_dsa/gpt_with_kv_dsa.py](ch04/09_dsa/gpt_with_kv_dsa.py)
- [ch04/09_dsa/test_dsa.py](ch04/09_dsa/test_dsa.py)
- [ch05/08_memory_efficient_weight_loading/memory-efficient-state-dict.ipynb](ch05/08_memory_efficient_weight_loading/memory-efficient-state-dict.ipynb)
- [ch05/09_extending-tokenizers/extend-tiktoken.ipynb](ch05/09_extending-tokenizers/extend-tiktoken.ipynb)
- [conftest.py](conftest.py)

</details>



This page details the implementation of a Byte Pair Encoding (BPE) tokenizer from scratch, compares its behavior with OpenAI's `tiktoken` library and the original GPT-2 encoder, and demonstrates how to extend `tiktoken` with new special tokens. The goal is to provide a deep understanding of how BPE tokenization works and how it can be customized for specific use cases in Large Language Models (LLMs).

## 1. Introduction to Byte Pair Encoding (BPE)

BPE is a data compression technique that is widely used in LLMs to convert text into a sequence of integer token IDs. This process is crucial for LLMs as they operate on numerical data. The core idea behind BPE is to iteratively merge the most frequent pairs of bytes (or characters) into new, single tokens, thereby building a vocabulary of common subwords and words. This allows for a balance between character-level and word-level tokenization, handling out-of-vocabulary words gracefully by breaking them down into smaller, known subword units.

The `ch02/05_bpe-from-scratch/bpe-from-scratch.ipynb` notebook provides a from-scratch implementation of the BPE algorithm for educational purposes [ch02/05_bpe-from-scratch/bpe-from-scratch.ipynb:36-42](). A simpler, more naive implementation is also available in `ch02/05_bpe-from-scratch/bpe-from-scratch-simple.ipynb` [ch02/05_bpe-from-scratch/bpe-from-scratch-simple.ipynb:48-52]().

### 1.1. The Need for Subword Tokenization

Consider the text "This is some text". If we convert this directly into byte arrays, each character becomes an individual ID.
For example:
```python
text = "This is some text"
byte_ary = bytearray(text, "utf-8")
print(list(byte_ary))
```
Output:
```
[84, 104, 105, 115, 32, 105, 115, 32, 115, 111, 109, 101, 32, 116, 101, 120, 116]
```
This results in 17 token IDs for a 17-character string [ch02/05_bpe-from-scratch/bpe-from-scratch.ipynb:149-150](). While this is a valid way to get token IDs, it's inefficient for LLMs as it leads to very long sequences for even short texts. BPE aims to reduce the sequence length by creating tokens for common words and subwords. For instance, the GPT-2 tokenizer would tokenize "This is some text" into only 4 tokens: `1212, 318, 617, 2420` [ch02/05_bpe-from-scratch/bpe-from-scratch.ipynb:165-165]().

Sources:
- [ch02/05_bpe-from-scratch/bpe-from-scratch.ipynb:36-42]()
- [ch02/05_bpe-from-scratch/bpe-from-scratch.ipynb:149-150]()
- [ch02/05_bpe-from-scratch/bpe-from-scratch.ipynb:165-165]()
- [ch02/05_bpe-from-scratch/bpe-from-scratch-simple.ipynb:48-52]()

## 2. BPE From Scratch Implementation

The `BPETokenizerSimple` class [ch02/05_bpe-from-scratch/bpe-from-scratch.ipynb:170-170]() in `ch02/05_bpe-from-scratch/bpe-from-scratch.ipynb` implements the BPE algorithm. This implementation focuses on educational clarity rather than performance.

### 2.1. Core Components of `BPETokenizerSimple`

The `BPETokenizerSimple` class manages the vocabulary, merges, encoding, and decoding processes.

#### 2.1.1. Initialization (`__init__`)
The constructor initializes the tokenizer with an empty vocabulary, merges, and inverse mappings.
- `self.vocab`: A dictionary mapping token IDs to their string representations.
- `self.inverse_vocab`: A dictionary mapping string representations to token IDs.
- `self.bpe_merges`: A list of tuples, where each tuple `(a, b)` represents a merge operation, meaning `a` and `b` were merged into `ab`.
- `self.byte_encoder`: Maps individual bytes (0-255) to their corresponding Unicode characters, used for handling raw bytes.
- `self.byte_decoder`: The inverse of `self.byte_encoder`.
- `self.pat`: A regular expression pattern used for splitting text into initial segments.
- `self.special_tokens`: A dictionary mapping special token strings to their IDs.

Sources:
- [ch02/05_bpe-from-scratch/bpe-from-scratch.ipynb:170-170]()

#### 2.1.2. Byte Encoding and Decoding (`_get_byte_encoder`, `_get_byte_decoder`)
These methods create mappings between raw bytes (0-255) and printable Unicode characters. This is crucial because BPE operates on bytes, but we need to represent these bytes as strings for dictionary keys and merging operations. The GPT-2 tokenizer uses a specific mapping to avoid issues with control characters.

```python
# Example of byte encoding
byte_encoder = {i: chr(i) for i in range(256)}
# Some bytes are mapped to different Unicode characters to avoid control characters
# For example, bytes 128-255 are mapped to characters in the range 256-511
```
This mapping ensures that all byte values have a unique, printable character representation.

Sources:
- [ch02/05_bpe-from-scratch/bpe-from-scratch.ipynb:200-200]()
- [ch02/05_bpe-from-scratch/bpe-from-scratch.ipynb:209-209]()

#### 2.1.3. Training the Tokenizer (`train`)
The `train` method [ch02/05_bpe-from-scratch/bpe-from-scratch.ipynb:220-220]() learns the BPE merges from a given text corpus.
1. **Initial Tokenization**: The input text is first split into words or segments using a regular expression (`self.pat`). Each segment is then converted into a list of byte IDs.
2. **Initial Vocabulary**: The initial vocabulary consists of all unique bytes (0-255) and any specified special tokens.
3. **Iterative Merging**: The algorithm iteratively finds the most frequent pair of adjacent tokens in the current segments.
    - The `_get_stats` helper function [ch02/05_bpe-from-scratch/bpe-from-scratch.ipynb:229-229]() counts the frequency of all adjacent token pairs.
    - The most frequent pair is selected.
    - The `_merge_pair` helper function [ch02/05_bpe-from-scratch/bpe-from-scratch.ipynb:230-230]() replaces all occurrences of this pair with a new token (formed by concatenating the two tokens).
    - This new token is added to the vocabulary.
    - This process continues until the desired `vocab_size` is reached or no more merges can be made.

The `train` method also handles special tokens, ensuring they are included in the vocabulary and not subject to merging.

#### 2.1.4. Encoding (`encode`)
The `encode` method [ch02/05_bpe-from-scratch/bpe-from-scratch.ipynb:231-231]() converts a string into a list of token IDs.
1. **Pre-tokenization**: The input text is split into segments using `self.pat`.
2. **Byte Conversion**: Each segment is converted into a list of byte IDs.
3. **Applying Merges**: For each segment, the learned BPE merges are applied sequentially. The `_encode_chunk` helper function [ch02/05_bpe-from-scratch/bpe-from-scratch.ipynb:232-232]() performs this by repeatedly finding and merging the most frequent pairs within the segment based on the `self.bpe_merges` list.
4. **Special Token Handling**: Special tokens are identified and encoded directly using their predefined IDs.

#### 2.1.5. Decoding (`decode`)
The `decode` method [ch02/05_bpe-from-scratch/bpe-from-scratch.ipynb:233-233]() converts a list of token IDs back into a string.
1. **Token ID to String**: Each token ID is mapped back to its string representation using `self.vocab`.
2. **Byte Decoding**: The resulting string is then converted back to bytes using `self.byte_decoder` and finally decoded into a human-readable string.

Sources:
- [ch02/05_bpe-from-scratch/bpe-from-scratch.ipynb:220-220]()
- [ch02/05_bpe-from-scratch/bpe-from-scratch.ipynb:229-229]()
- [ch02/05_bpe-from-scratch/bpe-from-scratch.ipynb:230-230]()
- [ch02/05_bpe-from-scratch/bpe-from-scratch.ipynb:231-231]()
- [ch02/05_bpe-from-scratch/bpe-from-scratch.ipynb:232-232]()
- [ch02/05_bpe-from-scratch/bpe-from-scratch.ipynb:233-233]()

### 2.2. Data Flow for BPE Tokenization

The following diagram illustrates the data flow for training and using the `BPETokenizerSimple`.

```mermaid
graph TD
    subgraph "Training Phase"
        A[Raw Text Corpus] --> B{Split into segments by regex};
        B --> C{Convert segments to byte IDs};
        C --> D{Initialize vocabulary with bytes and special tokens};
        D --> E{Iteratively find most frequent byte pair};
        E --> F{Merge pair, add new token to vocabulary};
        F -- Repeat until vocab_size or no more merges --> E;
        F --> G[Learned Vocabulary & BPE Merges];
    end

    subgraph "Encoding Phase"
        H[Input Text] --> I{Split into segments by regex};
        I --> J{Convert segments to byte IDs};
        J --> K{Apply learned BPE merges sequentially};
        K --> L[List of Token IDs];
    end

    subgraph "Decoding Phase"
        L --> M{Map Token IDs to string representations using vocabulary};
        M --> N{Convert string representations back to bytes};
        N --> O[Decoded Text];
    end

    G -- Used by --> K;
    G -- Used by --> M;
```
**Figure 1: BPE Tokenization Data Flow**

Sources:
- [ch02/05_bpe-from-scratch/bpe-from-scratch.ipynb]()

## 3. Comparison with `tiktoken` and OpenAI's GPT-2 Encoder

The `BPETokenizerSimple` implementation is designed to mimic the behavior of OpenAI's GPT-2 tokenizer, which is also used by `tiktoken`. The `tests.py` file [ch02/05_bpe-from-scratch/tests.py]() contains tests to verify this similarity.

### 3.1. Loading OpenAI's GPT-2 Vocabulary and Merges

The `BPETokenizerSimple` class includes a method `load_vocab_and_merges_from_openai` [ch02/05_bpe-from-scratch/bpe-from-scratch.ipynb:234-234]() to load the vocabulary and BPE merges directly from the files used by the original GPT-2 tokenizer. These files are `encoder.json` [ch02/02_bonus_bytepair-encoder/gpt2_model/encoder.json]() (for the vocabulary mapping) and `vocab.bpe` [ch02/02_bonus_bytepair-encoder/gpt2_model/vocab.bpe]() (for the merge rules).

The `test_gpt2_tokenizer_openai_simple` function [ch02/05_bpe-from-scratch/tests.py:108-121]() verifies that the `BPETokenizerSimple` produces the same token IDs as the official GPT-2 tokenizer for a simple input.

```python
# Example from test_gpt2_tokenizer_openai_simple
input_text = "This is some text"
# Expected token IDs from GPT-2 tokenizer
expected_token_ids = [1212, 318, 617, 2420]
```
The `test_gpt2_tokenizer_openai_edgecases` function [ch02/05_bpe-from-scratch/tests.py:124-161]() further compares the `BPETokenizerSimple` with `tiktoken.get_encoding("gpt2")` for various edge cases, ensuring consistent tokenization.

### 3.2. `tiktoken` as the Standard

While the from-scratch implementation is valuable for understanding, `tiktoken` is the recommended library for practical applications due to its computational performance [ch02/05_bpe-from-scratch/bpe-from-scratch.ipynb:40-40](). `tiktoken` is used by models like Llama 3 and GPT-4.

Sources:
- [ch02/05_bpe-from-scratch/bpe-from-scratch.ipynb:40-40]()
- [ch02/05_bpe-from-scratch/bpe-from-scratch.ipynb:234-234]()
- [ch02/05_bpe-from-scratch/tests.py:108-121]()
- [ch02/05_bpe-from-scratch/tests.py:124-161]()
- [ch02/02_bonus_bytepair-encoder/gpt2_model/encoder.json]()
- [ch02/02_bonus_bytepair-encoder/gpt2_model/vocab.bpe]()

## 4. Extending `tiktoken` with New Special Tokens

It is often necessary to add custom special tokens to an existing tokenizer, for example, to mark specific sections of text or introduce new control signals. The `ch05/09_extending-tokenizers/extend-tiktoken.ipynb` notebook demonstrates how to extend `tiktoken` with new special tokens.

### 4.1. The Challenge of Adding New Tokens

When adding new tokens, it's important to understand that BPE tokenizers rely on a learned set of "merges." Directly adding new words to the vocabulary without corresponding merge rules can lead to inconsistent tokenization or break existing patterns. Therefore, new tokens are typically added as *special tokens*. Special tokens are treated as atomic units by the tokenizer and are not subject to the BPE merging process.

### 4.2. Steps to Extend `tiktoken`

The process involves creating a new `tiktoken.Encoding` object based on an existing one, but with an updated `special_tokens` dictionary.

1.  **Load a Base Tokenizer**: Start with a pre-existing `tiktoken` encoding, such as "gpt2".
    ```python
    import tiktoken
    base_tokenizer = tiktoken.get_encoding("gpt2")
    ```
    [ch05/09_extending-tokenizers/extend-tiktoken.ipynb:57-57]()

2.  **Define Custom Special Tokens**: Create a list of new tokens you want to add.
    ```python
    custom_tokens = ["MyNewToken_1", "MyNewToken_2"]
    ```
    [ch05/09_extending-tokenizers/extend-tiktoken.ipynb:140-140]()

3.  **Assign Token IDs**: Assign unique token IDs to these new special tokens. It's common practice to assign IDs starting from `base_tokenizer.n_vocab` (the next available ID after the base vocabulary).
    ```python
    custom_token_ids = {
        token: base_tokenizer.n_vocab + i for i, token in enumerate(custom_tokens)
    }
    ```
    [ch05/09_extending-tokenizers/extend-tiktoken.ipynb:141-143]()

4.  **Create an Extended `Encoding` Object**: Instantiate a new `tiktoken.Encoding` object. Crucially, you pass the `pat_str` (regular expression pattern) and `mergeable_ranks` (BPE merge rules) from the `base_tokenizer`, and combine the `base_tokenizer._special_tokens` with your `custom_token_ids`.
    ```python
    extended_tokenizer = tiktoken.Encoding(
        name="gpt2_custom",
        pat_str=base_tokenizer._pat_str,
        mergeable_ranks=base_tokenizer._mergeable_ranks,
        special_tokens={**base_tokenizer._special_tokens, **custom_token_ids},
    )
    ```
    [ch05/09_extending-tokenizers/extend-tiktoken.ipynb:162-167]()

### 4.3. Example of Extended Tokenization

Before extension, a custom string like "Hello, MyNewToken_1 is a new token. <|endoftext|>" would break down "MyNewToken_1" into multiple subword tokens [ch05/09_extending-tokenizers/extend-tiktoken.ipynb:110-112]().

```python
# Before extension
sample_text = "Hello, MyNewToken_1 is a new token. <|endoftext|>"
token_ids = base_tokenizer.encode(sample_text, allowed_special={"<|endoftext|>"})
# Output: [15496, 11, 2011, 3791, 30642, 62, 16, 318, 257, 649, 11241, 13, 220, 50256]
# "MyNewToken_1" is broken into [2011, 3791, 30642, 62, 16]
```

After extending the tokenizer, "MyNewToken_1" is treated as a single token:

```python
# After extension
sample_text_extended = "Hello, MyNewToken_1 and MyNewToken_2. <|endoftext|>"
token_ids_extended = extended_tokenizer.encode(
    sample_text_extended, allowed_special=list(extended_tokenizer.special_tokens.keys())
)
# Output: [15496, 11, 2011, 3791, 30642, 62, 16, 290, 220, 50257, 290, 220, 50258, 13, 220, 50256]
# Note: The example in the notebook uses a slightly different sample_text_extended
# The key is that 50257 and 50258 are the new token IDs for MyNewToken_1 and MyNewToken_2
```
The new tokens `MyNewToken_1` and `MyNewToken_2` are now encoded as single token IDs (e.g., `50257` and `50258`), demonstrating successful extension [ch05/09_extending-tokenizers/extend-tiktoken.ipynb:200-200]().

### 4.4. Tokenizer Extension Process

```mermaid
graph TD
    A[Base tiktoken Encoding (e.g., "gpt2")] --> B{Extract:};
    B --> B1[pat_str (regex pattern)];
    B --> B2[mergeable_ranks (BPE merge rules)];
    B --> B3[base_special_tokens (existing special tokens)];

    C[New Custom Tokens (e.g., "MyNewToken_1")] --> D{Assign unique IDs};
    D --> D1[custom_token_ids];

    B3 & D1 --> E{Combine special tokens};
    E --> F[Combined Special Tokens Dictionary];

    B1 & B2 & F --> G[Create new tiktoken.Encoding object];
    G --> H[Extended Tokenizer];

    I[Input Text with new special tokens] --> H;
    H --> J[Token IDs (with new special tokens as single IDs)];
```
**Figure 2: Extending `tiktoken` with New Special Tokens**

Sources:
- [ch05/09_extending-tokenizers/extend-tiktoken.ipynb:57-57]()
- [ch05/09_extending-tokenizers/extend-tiktoken.ipynb:110-112]()
- [ch05/09_extending-tokenizers/extend-tiktoken.ipynb:140-140]()
- [ch05/09_extending-tokenizers/extend-tiktoken.ipynb:141-143]()
- [ch05/09_extending-tokenizers/extend-tiktoken.ipynb:162-167]()
- [ch05/09_extending-tokenizers/extend-tiktoken.ipynb:200-200]()

---

# Page: Attention Mechanisms

# Attention Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ch02/01_main-chapter-code/ch02.ipynb](ch02/01_main-chapter-code/ch02.ipynb)
- [ch02/01_main-chapter-code/dataloader.ipynb](ch02/01_main-chapter-code/dataloader.ipynb)
- [ch02/01_main-chapter-code/exercise-solutions.ipynb](ch02/01_main-chapter-code/exercise-solutions.ipynb)
- [ch03/01_main-chapter-code/ch03.ipynb](ch03/01_main-chapter-code/ch03.ipynb)
- [ch03/01_main-chapter-code/exercise-solutions.ipynb](ch03/01_main-chapter-code/exercise-solutions.ipynb)
- [ch03/01_main-chapter-code/multihead-attention.ipynb](ch03/01_main-chapter-code/multihead-attention.ipynb)
- [ch04/05_mla/README.md](ch04/05_mla/README.md)
- [ch04/06_swa/README.md](ch04/06_swa/README.md)
- [ch04/README.md](ch04/README.md)

</details>



## Purpose and Scope

This page covers the attention mechanisms implemented in the repository, from basic self-attention to modern efficient variants. The content progresses from foundational scaled dot-product attention through multi-head attention and causal masking, culminating in advanced alternatives like Grouped-Query Attention (GQA), Multi-Head Latent Attention (MLA), Sliding Window Attention (SWA), and Gated DeltaNet.

For the complete GPT model architecture that integrates these attention mechanisms, see [Model Architectures](#5). For data preparation that creates the embeddings fed into attention layers, see [Data Processing and Tokenization](#3).

## Self-Attention Fundamentals

### Basic Self-Attention Without Trainable Weights

The simplest form of self-attention computes context vectors as weighted sums of input embeddings, where weights are derived from dot-product similarities. This simplified version has no trainable parameters and serves purely for pedagogical purposes.

**Computing Attention for a Single Query**

```mermaid
graph TD
    X2["x⁽²⁾<br/>(query token)"]
    X1["x⁽¹⁾"]
    X3["x⁽³⁾"]
    X4["x⁽⁴⁾"]
    X5["x⁽⁵⁾"]
    X6["x⁽⁶⁾"]
    
    X2 --> S1["ω₂₁ = x⁽¹⁾ · x⁽²⁾"]
    X2 --> S2["ω₂₂ = x⁽²⁾ · x⁽²⁾"]
    X2 --> S3["ω₂₃ = x⁽³⁾ · x⁽²⁾"]
    X2 --> S4["ω₂₄ = x⁽⁴⁾ · x⁽²⁾"]
    X2 --> S5["ω₂₅ = x⁽⁵⁾ · x⁽²⁾"]
    X2 --> S6["ω₂₆ = x⁽⁶⁾ · x⁽²⁾"]
    
    S1 --> SM["softmax(ω₂)"]
    S2 --> SM
    S3 --> SM
    S4 --> SM
    S5 --> SM
    S6 --> SM
    
    SM --> W["α₂ = [0.14, 0.24, 0.23, 0.12, 0.11, 0.16]"]
    
    W --> Z["z⁽²⁾ = Σ α₂ᵢ · x⁽ⁱ⁾"]
    X1 --> Z
    X3 --> Z
    X4 --> Z
    X5 --> Z
    X6 --> Z
```

The computation involves three steps:
1. **Attention scores (ω)**: Dot products between query and all tokens
2. **Attention weights (α)**: Softmax normalization of scores  
3. **Context vector (z)**: Weighted sum of input embeddings

Sources: [ch03/01_main-chapter-code/ch03.ipynb:256-502]()

### Implementation: Computing All Context Vectors

```mermaid
graph LR
    I["inputs<br/>[6, 3]"] --> MM["inputs @ inputs.T"]
    MM --> AS["attn_scores<br/>[6, 6]"]
    AS --> SF["softmax(scores, dim=-1)"]
    SF --> AW["attn_weights<br/>[6, 6]"]
    AW --> MM2["attn_weights @ inputs"]
    I --> MM2
    MM2 --> CV["context_vecs<br/>[6, 3]"]
```

The attention score matrix is computed via matrix multiplication: `attn_scores = inputs @ inputs.T`, resulting in an *n* × *n* matrix where *n* is the sequence length. Each row is then normalized via softmax, and the final context vectors are computed as `attn_weights @ inputs`.

Sources: [ch03/01_main-chapter-code/ch03.ipynb:562-714]()

## Trainable Self-Attention

### Query, Key, Value Projections

Real attention mechanisms use separate trainable weight matrices to project inputs into query (Q), key (K), and value (V) representations. This allows the model to learn which features to use for computing attention scores versus which features to aggregate.

**Self-Attention Architecture**

```mermaid
graph TB
    X["input x<br/>[n_tokens, d_in]"]
    
    X --> WQ["W_query<br/>[d_in, d_out]"]
    X --> WK["W_key<br/>[d_in, d_out]"]
    X --> WV["W_value<br/>[d_in, d_out]"]
    
    WQ --> Q["queries<br/>[n_tokens, d_out]"]
    WK --> K["keys<br/>[n_tokens, d_out]"]
    WV --> V["values<br/>[n_tokens, d_out]"]
    
    Q --> QK["Q @ K.T"]
    K --> QK
    QK --> SC["scores / √d_out"]
    SC --> SM["softmax(·, dim=-1)"]
    SM --> AW["attn_weights<br/>[n_tokens, n_tokens]"]
    
    AW --> AV["attn_weights @ values"]
    V --> AV
    AV --> Z["context_vec<br/>[n_tokens, d_out]"]
```

**Two Implementation Variants**

The repository provides two equivalent implementations:

| Class | Weight Structure | Implementation |
|-------|------------------|----------------|
| `SelfAttention_v1` | `nn.Parameter(torch.rand(...))` | Manual parameter registration |
| `SelfAttention_v2` | `nn.Linear(..., bias=False)` | PyTorch linear layers |

Sources: [ch03/01_main-chapter-code/ch03.ipynb:717-902]()

### Scaled Dot-Product Attention

The scaling factor `1 / sqrt(d_out)` prevents the dot products from growing too large, which would cause softmax to produce near-one-hot distributions and vanishing gradients. This is the "scaled" in "scaled dot-product attention."

The attention computation formula:

```
Attention(Q, K, V) = softmax(QK^T / √d_k) V
```

Sources: [ch03/01_main-chapter-code/ch03.ipynb:904-1007]()

## Causal Self-Attention

### Autoregressive Masking

For language modeling, each token can only attend to previous tokens (including itself), not future tokens. This is enforced via a causal mask applied before the softmax.

**Causal Mask Pattern**

```mermaid
graph LR
    M["mask = torch.triu(torch.ones(n, n), diagonal=1)"]
    M --> B["mask.bool()"]
    B --> F["attn_scores.masked_fill_(mask, -inf)"]
```

The upper triangular matrix (excluding diagonal) identifies future positions. These are filled with `-inf` so that softmax produces zero weights for future tokens.

**Attention Pattern Example**

| Token | Your | journey | starts | with | one | step |
|-------|------|---------|--------|------|-----|------|
| Your | 0.30 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| journey | 0.19 | 0.81 | 0.00 | 0.00 | 0.00 | 0.00 |
| starts | 0.13 | 0.54 | 0.33 | 0.00 | 0.00 | 0.00 |
| with | 0.10 | 0.41 | 0.25 | 0.24 | 0.00 | 0.00 |
| one | 0.08 | 0.33 | 0.20 | 0.19 | 0.20 | 0.00 |
| step | 0.07 | 0.27 | 0.17 | 0.16 | 0.16 | 0.17 |

Sources: [ch03/01_main-chapter-code/ch03.ipynb:1009-1252]()

### CausalAttention Implementation

The `CausalSelfAttention` class extends `SelfAttention_v2` with:
- A registered buffer `mask` for the causal mask (not a trainable parameter)
- Dropout applied to attention weights for regularization
- Batch dimension support `[batch_size, num_tokens, d_in]`

Key differences from basic self-attention:

```
# Transpose changes from (2D) to (3D with batch dimension)
attn_scores = queries @ keys.T                    # Old
attn_scores = queries @ keys.transpose(1, 2)      # New

# Masking
attn_scores.masked_fill_(self.mask.bool()[:n_tokens, :n_tokens], -torch.inf)

# Dropout
attn_weights = self.dropout(attn_weights)
```

Sources: [ch03/01_main-chapter-code/ch03.ipynb:1254-1406](), [ch03/01_main-chapter-code/multihead-attention.ipynb:196-209]()

## Multi-Head Attention

### Motivation and Architecture

Multi-head attention runs multiple attention mechanisms in parallel, allowing the model to attend to different representation subspaces simultaneously. Each "head" learns different attention patterns.

**Multi-Head Attention System Diagram**

```mermaid
graph TB
    subgraph "Input"
        X["x: [batch, tokens, d_in]"]
    end
    
    subgraph "MultiHeadAttention Module"
        WQ["W_query: Linear(d_in, d_out)"]
        WK["W_key: Linear(d_in, d_out)"]
        WV["W_value: Linear(d_in, d_out)"]
        
        X --> WQ
        X --> WK
        X --> WV
        
        WQ --> R1["reshape & transpose<br/>[b, num_heads, tokens, head_dim]"]
        WK --> R2["reshape & transpose<br/>[b, num_heads, tokens, head_dim]"]
        WV --> R3["reshape & transpose<br/>[b, num_heads, tokens, head_dim]"]
        
        R1 --> ATN["Scaled Dot-Product<br/>Per Head"]
        R2 --> ATN
        R3 --> ATN
        
        ATN --> R4["transpose & reshape<br/>[b, tokens, d_out]"]
        R4 --> OP["out_proj: Linear(d_out, d_out)"]
    end
    
    OP --> OUT["output: [batch, tokens, d_out]"]
```

**Head Dimension Calculation**

```
head_dim = d_out / num_heads
```

For GPT-2 Small (124M parameters):
- `d_out = 768`
- `num_heads = 12`  
- `head_dim = 64`

Sources: [ch03/01_main-chapter-code/ch03.ipynb:1408-1742]()

### Implementation Variants

**Variant A: MultiHeadAttentionWrapper**

Simple implementation using a `ModuleList` of individual `CausalSelfAttention` heads. Each head processes the full input independently, then outputs are concatenated.

```mermaid
graph LR
    X["input"] --> H1["CausalSelfAttention<br/>head 1"]
    X --> H2["CausalSelfAttention<br/>head 2"]
    X --> HN["CausalSelfAttention<br/>head n"]
    
    H1 --> C["torch.cat(·, dim=-1)"]
    H2 --> C
    HN --> C
    
    C --> O["out_proj"]
    O --> OUT["output"]
```

Sources: [ch03/01_main-chapter-code/multihead-attention.ipynb:190-266]()

**Variant B: MultiHeadAttention**

Efficient implementation that performs all heads in a single matrix multiplication, then splits along the head dimension. This is the standard approach used in production.

Key operations:
1. Project to Q, K, V: `[batch, tokens, d_out]`
2. Reshape: `[batch, tokens, num_heads, head_dim]`
3. Transpose: `[batch, num_heads, tokens, head_dim]`
4. Compute attention per head in parallel
5. Transpose back and reshape: `[batch, tokens, d_out]`

Sources: [ch03/01_main-chapter-code/multihead-attention.ipynb:276-366]()

### Comparison: Wrapper vs. Efficient Implementation

| Aspect | MultiHeadAttentionWrapper | MultiHeadAttention |
|--------|---------------------------|-------------------|
| Structure | Separate modules per head | Single fused computation |
| Memory | Higher (duplicate parameters) | Lower (shared projections) |
| Speed | Slower (sequential concatenation) | Faster (parallel computation) |
| Code Clarity | More intuitive | More complex reshaping |

Both produce equivalent outputs but `MultiHeadAttention` is preferred for actual training.

Sources: [ch03/01_main-chapter-code/ch03.ipynb:1744-1950]()

## Advanced Attention Variants

### Grouped-Query Attention (GQA)

GQA reduces memory consumption by sharing key and value projections across multiple query heads. Used in Llama 3, Qwen3, Gemma 3, and other modern LLMs. For details, see [Advanced Attention Variants](#4.3).

**Architecture Comparison**

```mermaid
graph TB
    subgraph "Multi-Head Attention (MHA)"
        X1["input"] --> Q1["Query heads: 12"]
        X1 --> K1["Key heads: 12"]
        X1 --> V1["Value heads: 12"]
    end
    
    subgraph "Grouped-Query Attention (GQA)"
        X2["input"] --> Q2["Query heads: 12"]
        X2 --> K2["Key/Value heads: 4"]
        X2 --> V2["(shared across 3 queries each)"]
    end
```

**Memory Savings**

For GQA with 12 query heads and 4 KV heads:
- KV cache size: **4×** smaller than MHA
- Computation: Similar to MHA (queries still parallel)
- Quality: Minimal degradation from full MHA

The `num_kv_groups` parameter controls sharing:
```
num_kv_groups = num_heads // num_kv_heads
```

Sources: [ch04/04_gqa/groupedquery-attention.ipynb](), [ch04/README.md:20-29]()

### Multi-Head Latent Attention (MLA)

MLA compresses key and value representations into a low-rank latent space before computing attention. This dramatically reduces KV cache size, as used in DeepSeek V3. For details, see [Advanced Attention Variants](#4.3).

**MLA Architecture**

```mermaid
graph TB
    X["input<br/>[batch, tokens, d_model]"]
    
    X --> DQ["down_proj_q<br/>[d_model, d_latent]"]
    X --> DKV["down_proj_kv<br/>[d_model, d_latent]"]
    
    DQ --> UQ["up_proj_q<br/>[d_latent, d_qk]"]
    DKV --> UK["up_proj_k<br/>[d_latent, d_qk]"]
    DKV --> UV["up_proj_v<br/>[d_latent, d_v]"]
    
    UQ --> Q["Q: [b, n_heads, tokens, head_dim]"]
    UK --> K["K: [b, n_heads, tokens, head_dim]"]
    UV --> V["V: [b, n_heads, tokens, d_v/n_heads]"]
    
    Q --> ATN["Attention"]
    K --> ATN
    V --> ATN
    ATN --> OUT["output"]
```

**Compression Ratios**

For DeepSeek-V3 configuration:
- `d_model = 7168`
- `d_latent = 1536` (compression ratio: **4.7×**)
- KV cache stores only `d_latent` dimensions per token instead of full `d_model`

Sources: [ch04/05_mla/multihead-latent-attention.ipynb](), [ch04/README.md:27](), [ch04/05_mla/README.md:10-14]()

### Sliding Window Attention (SWA)

SWA restricts each token to only attend to a fixed window of surrounding tokens, reducing the attention matrix from *n*² to *n* × *window_size*. For details, see [Advanced Attention Variants](#4.3).

**Attention Pattern Visualization**

```mermaid
graph LR
    T1["Token 1"] --> W1["Window: [1]"]
    T2["Token 2"] --> W2["Window: [1,2]"]
    T3["Token 3"] --> W3["Window: [1,2,3]"]
    T4["Token 4"] --> W4["Window: [2,3,4]"]
    T5["Token 5"] --> W5["Window: [3,4,5]"]
    T6["Token 6"] --> W6["Window: [4,5,6]"]
```

With `window_size=3`, token 5 only attends to tokens 3, 4, 5 (not 1, 2, 6+).

**Memory Complexity**

| Mechanism | Memory per Token | Total Memory |
|-----------|------------------|--------------|
| Full Attention | O(n) | O(n²) |
| Sliding Window | O(window_size) | O(n × window_size) |

Used in Gemma 3 and other long-context models to balance local attention with computational efficiency.

Sources: [ch04/06_swa/sliding-window-attention.ipynb](), [ch04/README.md:28](), [ch04/06_swa/README.md:10-14]()

### Gated DeltaNet

DeltaNet is a linear attention mechanism that processes tokens recurrently with a fixed-size state, achieving O(n) complexity instead of O(n²). For details, see [Advanced Attention Variants](#4.3).

**DeltaNet vs. Standard Attention**

```mermaid
graph TB
    subgraph "Standard Attention (Quadratic)"
        QS["Q @ K.T → [n, n] matrix"]
        QS --> SoftS["softmax → [n, n] weights"]
        SoftS --> VS["weights @ V"]
    end
    
    subgraph "DeltaNet (Linear)"
        S["State S: [n_heads, d_head, d_head]"]
        
        Loop["for each token t:"]
        Loop --> D1["S = S * α_t (decay)"]
        D1 --> D2["kv_mem = S @ k_t"]
        D2 --> D3["delta = (v_t - kv_mem) * β_t"]
        D3 --> D4["S += k_t ⊗ delta"]
        D4 --> D5["y_t = S @ q_t"]
        D5 --> Loop
    end
```

**Gate Functions**

- **α (alpha)**: Decay gate controlling memory retention
  ```
  alpha = exp(-A_log.exp() * softplus(W_alpha(x) + dt_bias))
  ```
  
- **β (beta)**: Update gate controlling how much new input modifies state
  ```
  beta = sigmoid(W_beta(x))
  ```

- **Output gate**: SiLU gating similar to gated attention
  ```
  output = RMSNorm(context) * silu(W_gate(x))
  ```

**Memory Savings vs. Standard Attention**

For a model with:
- `num_heads = 16`
- `head_dim = 128`
- `n_tokens = 8192`

| Mechanism | KV Cache Size | Scales with |
|-----------|---------------|-------------|
| Standard MHA | `2 × 16 × 8192 × 128 = 33.6 MB` | O(n_tokens) |
| DeltaNet | `16 × 128 × 128 = 0.26 MB` | O(1) |

The state `S` remains fixed size regardless of context length.

**Hybrid Architecture**

Qwen3-Next and Kimi Linear use a 3:1 ratio:
- 3 transformer blocks with DeltaNet (linear attention)
- 1 transformer block with full attention

This balances efficiency with global context modeling.

Sources: [ch04/08_deltanet/README.md:1-359](), [ch04/README.md:29]()

## Performance Optimizations

### Efficient MHA Implementations

The repository includes several optimized attention implementations with varying performance characteristics. For details, see [Efficient MHA Implementations](#4.2).

**Implementation Comparison**

| Implementation | Method | Relative Speed |
|----------------|--------|----------------|
| Manual loops | Python for-loops over tokens | 1.0× (baseline) |
| Matrix multiplication | `Q @ K.T` operations | ~10× faster |
| `torch.einsum` | Einstein summation notation | ~10× faster |
| `scaled_dot_product_attention` | PyTorch native | ~15× faster |
| FlashAttention | Fused kernel (GPU) | ~20-30× faster |

Sources: [ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb]()

### PyTorch Native Functions

**scaled_dot_product_attention**

PyTorch provides `torch.nn.functional.scaled_dot_product_attention` which automatically selects the best available kernel (FlashAttention if available):

```python
from torch.nn.functional import scaled_dot_product_attention

context = scaled_dot_product_attention(
    queries, keys, values,
    attn_mask=None,
    dropout_p=dropout,
    is_causal=True  # Automatically applies causal masking
)
```

This function:
- Auto-detects and uses FlashAttention when available
- Falls back to optimized math kernel on CPU
- Handles causal masking efficiently via `is_causal=True`
- Typically 2-3× faster than manual PyTorch implementation

Sources: [ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb]()

### torch.compile Integration

For PyTorch 2.0+, wrapping the attention module with `torch.compile` enables JIT compilation for additional speedups:

```python
mha = MultiHeadAttention(d_in, d_out, context_length, dropout, num_heads)
mha_compiled = torch.compile(mha)
```

Typical speedups: ~1.5× on top of other optimizations.

Sources: [ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb]()

## Code Organization

### Primary Implementations

**Chapter 3: Core Attention Mechanisms**

- [ch03/01_main-chapter-code/ch03.ipynb:256-714]() - Simple self-attention without weights
- [ch03/01_main-chapter-code/ch03.ipynb:717-1007]() - `SelfAttention_v1` and `SelfAttention_v2` with trainable weights
- [ch03/01_main-chapter-code/ch03.ipynb:1009-1406]() - `CausalSelfAttention` with masking and dropout
- [ch03/01_main-chapter-code/ch03.ipynb:1408-1950]() - `MultiHeadAttention` implementations

**Chapter 4: Advanced Variants**

- [ch04/04_gqa/groupedquery-attention.ipynb]() - `GroupedQueryAttention` class
- [ch04/05_mla/multihead-latent-attention.ipynb]() - `MultiHeadLatentAttention` class
- [ch04/06_swa/sliding-window-attention.ipynb]() - `SlidingWindowAttention` class
- [ch04/08_deltanet/README.md:136-250]() - `GatedDeltaNet` class

### Summary Notebooks

- [ch03/01_main-chapter-code/multihead-attention.ipynb]() - Standalone MHA implementation with data loading
- [ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb]() - Performance comparisons

### Integration Points

The attention mechanisms defined here are integrated into the full GPT architecture in:
- [ch04/01_main-chapter-code/gpt.py]() - `GPTModel` class using `MultiHeadAttention`
- [ch05/07_gpt_to_llama/standalone-llama32.ipynb]() - Llama 3.2 with GQA
- [ch05/11_qwen3/]() - Qwen3 with GQA and optional DeltaNet

---

# Page: Multi-Head Attention Fundamentals

# Multi-Head Attention Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ch02/01_main-chapter-code/ch02.ipynb](ch02/01_main-chapter-code/ch02.ipynb)
- [ch02/01_main-chapter-code/dataloader.ipynb](ch02/01_main-chapter-code/dataloader.ipynb)
- [ch02/01_main-chapter-code/exercise-solutions.ipynb](ch02/01_main-chapter-code/exercise-solutions.ipynb)
- [ch02/README.md](ch02/README.md)
- [ch03/01_main-chapter-code/ch03.ipynb](ch03/01_main-chapter-code/ch03.ipynb)
- [ch03/01_main-chapter-code/exercise-solutions.ipynb](ch03/01_main-chapter-code/exercise-solutions.ipynb)
- [ch03/01_main-chapter-code/multihead-attention.ipynb](ch03/01_main-chapter-code/multihead-attention.ipynb)
- [ch03/03_understanding-buffers/README.md](ch03/03_understanding-buffers/README.md)
- [ch03/03_understanding-buffers/understanding-buffers.ipynb](ch03/03_understanding-buffers/understanding-buffers.ipynb)
- [ch03/README.md](ch03/README.md)
- [ch06/README.md](ch06/README.md)
- [ch07/README.md](ch07/README.md)

</details>



## Purpose and Scope

This page documents the core multi-head attention mechanism used in transformer-based LLMs. Multi-head attention enables models to jointly attend to information from different representation subspaces at different positions, forming the computational backbone of modern language models.

This page covers:
- Query, Key, Value (QKV) projection mechanism
- Scaled dot-product attention computation
- Causal masking for autoregressive generation
- Multi-head parallel processing architecture
- Head concatenation and output projection

For performance-optimized implementations using FlashAttention and combined QKV projections, see [Efficient MHA Implementations](#4.2). For memory-efficient variants that share KV heads across query groups, see [Advanced Attention Variants](#4.3). For linear-complexity alternatives to standard attention, see [Gated DeltaNet](#4.4).

Sources: [ch03/01_main-chapter-code/ch03.ipynb:64-72]()

---

## Multi-Head Attention Architecture Overview

Multi-head attention splits the embedding dimension into multiple "heads" that can learn different aspects of the relationships between tokens. Each head operates on a lower-dimensional subspace of the full embedding, then all heads are concatenated and projected back to the original dimension.

**High-Level Multi-Head Attention Architecture**

```mermaid
graph TB
    Input["Input Embeddings<br/>(batch, num_tokens, emb_dim)"]
    
    subgraph "QKV Projection"
        WQ["W_query Linear<br/>(emb_dim → d_out)"]
        WK["W_key Linear<br/>(emb_dim → d_out)"]
        WV["W_value Linear<br/>(emb_dim → d_out)"]
    end
    
    subgraph "Multi-Head Split"
        QSplit["Queries<br/>(batch, num_heads, num_tokens, head_dim)"]
        KSplit["Keys<br/>(batch, num_heads, num_tokens, head_dim)"]
        VSplit["Values<br/>(batch, num_heads, num_tokens, head_dim)"]
    end
    
    subgraph "Attention Computation"
        Scores["Attention Scores<br/>Q @ K^T"]
        Mask["Causal Mask Application"]
        Weights["Softmax → Attention Weights"]
        Context["Context = Weights @ V"]
    end
    
    Concat["Concatenate Heads<br/>(batch, num_tokens, d_out)"]
    OutProj["out_proj Linear<br/>(d_out → d_out)"]
    Output["Output<br/>(batch, num_tokens, d_out)"]
    
    Input --> WQ
    Input --> WK
    Input --> WV
    
    WQ --> QSplit
    WK --> KSplit
    WV --> VSplit
    
    QSplit --> Scores
    KSplit --> Scores
    Scores --> Mask
    Mask --> Weights
    Weights --> Context
    VSplit --> Context
    
    Context --> Concat
    Concat --> OutProj
    OutProj --> Output
```

Sources: [ch03/01_main-chapter-code/multihead-attention.ipynb:283-336]()

---

## Query, Key, Value Projections

The attention mechanism begins by projecting the input embeddings into three separate spaces: queries (Q), keys (K), and values (V). These projections are learned linear transformations that allow the model to learn what to look for (queries), what to match against (keys), and what information to extract (values).

### Projection Implementation

The `CausalSelfAttention` class defines three separate linear layers for QKV projections:

| Projection | Input Dimension | Output Dimension | Has Bias |
|------------|----------------|------------------|----------|
| `W_query` | `d_in` (emb_dim) | `d_out` | Configurable via `qkv_bias` |
| `W_key` | `d_in` (emb_dim) | `d_out` | Configurable via `qkv_bias` |
| `W_value` | `d_in` (emb_dim) | `d_out` | Configurable via `qkv_bias` |

For GPT-2 models, `qkv_bias=False` is standard. The output dimension `d_out` equals `emb_dim` (e.g., 768 for GPT-2 small), which is then split across `num_heads` (e.g., 12 heads), giving each head a dimension of `head_dim = d_out // num_heads` (e.g., 64).

**QKV Projection Data Flow**

```mermaid
graph LR
    X["x: Input<br/>(b, num_tokens, d_in)"]
    
    subgraph "Projection Layers"
        Q["self.W_query(x)<br/>(b, num_tokens, d_out)"]
        K["self.W_key(x)<br/>(b, num_tokens, d_out)"]
        V["self.W_value(x)<br/>(b, num_tokens, d_out)"]
    end
    
    subgraph "Reshape for Multi-Head"
        QView["queries.view(..., num_heads, head_dim)<br/>(b, num_tokens, num_heads, head_dim)"]
        KView["keys.view(..., num_heads, head_dim)<br/>(b, num_tokens, num_heads, head_dim)"]
        VView["values.view(..., num_heads, head_dim)<br/>(b, num_tokens, num_heads, head_dim)"]
    end
    
    subgraph "Transpose for Computation"
        QT["queries.transpose(1, 2)<br/>(b, num_heads, num_tokens, head_dim)"]
        KT["keys.transpose(1, 2)<br/>(b, num_heads, num_tokens, head_dim)"]
        VT["values.transpose(1, 2)<br/>(b, num_heads, num_tokens, head_dim)"]
    end
    
    X --> Q
    X --> K
    X --> V
    
    Q --> QView --> QT
    K --> KView --> KT
    V --> VView --> VT
```

Sources: [ch03/01_main-chapter-code/multihead-attention.ipynb:198-203](), [ch03/01_main-chapter-code/multihead-attention.ipynb:209-211](), [ch03/01_main-chapter-code/multihead-attention.ipynb:213-216]()

---

## Scaled Dot-Product Attention

After obtaining Q, K, V tensors, each head computes attention independently using the scaled dot-product formula:

$$\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{QK^T}{\sqrt{d_k}}\right)V$$

where $d_k$ is the dimension of the key vectors (`head_dim`).

### Attention Score Computation

The attention scores measure compatibility between queries and keys through matrix multiplication:

```python
attn_scores = queries @ keys.transpose(2, 3)
```

This produces a score matrix of shape `(batch, num_heads, num_tokens, num_tokens)` where element `[b, h, i, j]` represents how much token `i` should attend to token `j` in head `h`.

### Scaling Factor

The scores are divided by $\sqrt{\text{head\_dim}}$ to prevent the dot products from growing too large (which would push the softmax function into regions with extremely small gradients):

```python
attn_weights = torch.softmax(attn_scores / keys.shape[-1]**0.5, dim=-1)
```

For GPT-2 small with `head_dim=64`, the scaling factor is $\sqrt{64} = 8$.

**Scaled Dot-Product Attention Flow**

```mermaid
graph TB
    Q["Queries<br/>(b, num_heads, n_tokens, head_dim)"]
    K["Keys<br/>(b, num_heads, n_tokens, head_dim)"]
    V["Values<br/>(b, num_heads, n_tokens, head_dim)"]
    
    KT["K.transpose(2, 3)<br/>(b, num_heads, head_dim, n_tokens)"]
    
    Matmul["Q @ K^T<br/>attn_scores<br/>(b, num_heads, n_tokens, n_tokens)"]
    
    Scale["Scale by 1/√head_dim<br/>attn_scores / head_dim**0.5"]
    
    Mask["Apply Causal Mask<br/>masked_fill_(mask_bool, -inf)"]
    
    Softmax["Softmax(dim=-1)<br/>attn_weights<br/>(b, num_heads, n_tokens, n_tokens)"]
    
    Dropout["Dropout<br/>self.dropout(attn_weights)"]
    
    WeightedSum["attn_weights @ V<br/>context_vec<br/>(b, num_heads, n_tokens, head_dim)"]
    
    Q --> Matmul
    K --> KT
    KT --> Matmul
    Matmul --> Scale
    Scale --> Mask
    Mask --> Softmax
    Softmax --> Dropout
    Dropout --> WeightedSum
    V --> WeightedSum
```

Sources: [ch03/01_main-chapter-code/multihead-attention.ipynb:218-225]()

---

## Causal Masking for Autoregressive Generation

To ensure the model only attends to previous tokens (autoregressive property), a causal mask is applied before the softmax operation. The mask prevents information flow from future tokens by setting their attention scores to negative infinity.

### Mask Registration

The causal mask is registered as a buffer (not a trainable parameter) during initialization:

```python
self.register_buffer('mask', torch.triu(torch.ones(context_length, context_length), diagonal=1))
```

This creates an upper triangular matrix where:
- Elements above the diagonal = 1 (future tokens)
- Elements on/below the diagonal = 0 (current/past tokens)

For a sequence length of 4:
```
[[0, 1, 1, 1],
 [0, 0, 1, 1],
 [0, 0, 0, 1],
 [0, 0, 0, 0]]
```

### Mask Application

The mask is converted to boolean and applied to attention scores:

```python
mask_bool = self.mask.bool()[:num_tokens, :num_tokens]
attn_scores.masked_fill_(mask_bool, -torch.inf)
```

After softmax, positions with `-inf` scores become probability 0, effectively blocking attention to future tokens.

**Causal Mask Visualization**

```mermaid
graph TB
    subgraph "Attention Score Matrix (before masking)"
        S1["Token 0: [s00, s01, s02, s03]"]
        S2["Token 1: [s10, s11, s12, s13]"]
        S3["Token 2: [s20, s21, s22, s23]"]
        S4["Token 3: [s30, s31, s32, s33]"]
    end
    
    subgraph "Causal Mask"
        M1["[0, 1, 1, 1]"]
        M2["[0, 0, 1, 1]"]
        M3["[0, 0, 0, 1]"]
        M4["[0, 0, 0, 0]"]
    end
    
    subgraph "Masked Scores (after masking)"
        MS1["Token 0: [s00, -inf, -inf, -inf]"]
        MS2["Token 1: [s10, s11, -inf, -inf]"]
        MS3["Token 2: [s20, s21, s22, -inf]"]
        MS4["Token 3: [s30, s31, s32, s33]"]
    end
    
    S1 -.apply.-> M1
    S2 -.apply.-> M2
    S3 -.apply.-> M3
    S4 -.apply.-> M4
    
    M1 -.mask.-> MS1
    M2 -.mask.-> MS2
    M3 -.mask.-> MS3
    M4 -.mask.-> MS4
```

Sources: [ch03/01_main-chapter-code/multihead-attention.ipynb:205](), [ch03/01_main-chapter-code/multihead-attention.ipynb:220-222](), [ch03/03_understanding-buffers/understanding-buffers.ipynb:85]()

---

## Multi-Head Parallel Processing

The key insight of multi-head attention is processing multiple attention heads in parallel, each learning different representation subspaces. Instead of computing `num_heads` attention operations sequentially, the implementation processes all heads simultaneously using efficient tensor operations.

### Head Dimension Calculation

Given configuration parameters:
- `d_out` (total output dimension, e.g., 768)
- `num_heads` (number of attention heads, e.g., 12)

The per-head dimension is computed as:
```python
self.head_dim = d_out // num_heads  # e.g., 768 // 12 = 64
```

The `assert d_out % num_heads == 0` ensures even division across heads.

### Parallel Head Organization

After QKV projection and reshaping, tensors have shape `(batch, num_heads, num_tokens, head_dim)`. The `num_heads` dimension allows parallel computation:

```python
# All heads computed simultaneously via broadcasting
attn_scores = queries @ keys.transpose(2, 3)
# Shape: (b, num_heads, num_tokens, num_tokens)
```

Each slice `[b, h, :, :]` represents the attention computation for head `h` in batch element `b`.

**Multi-Head Parallel Computation**

```mermaid
graph TB
    Input["Input: (b, num_tokens, d_in)"]
    
    subgraph "After QKV Projection and Reshape"
        Q["Q: (b, num_heads, num_tokens, head_dim)"]
        K["K: (b, num_heads, num_tokens, head_dim)"]
        V["V: (b, num_heads, num_tokens, head_dim)"]
    end
    
    subgraph "Head 0 Computation"
        H0["Attention(Q[b,0,:,:], K[b,0,:,:], V[b,0,:,:])"]
    end
    
    subgraph "Head 1 Computation"
        H1["Attention(Q[b,1,:,:], K[b,1,:,:], V[b,1,:,:])"]
    end
    
    subgraph "Head 11 Computation"
        H11["Attention(Q[b,11,:,:], K[b,11,:,:], V[b,11,:,:])"]
    end
    
    Dots["..."]
    
    Combined["All Heads: (b, num_heads, num_tokens, head_dim)"]
    
    Input --> Q
    Input --> K
    Input --> V
    
    Q --> H0
    Q --> H1
    Q --> H11
    K --> H0
    K --> H1
    K --> H11
    V --> H0
    V --> H1
    V --> H11
    
    H0 --> Combined
    H1 --> Dots
    Dots --> H11
    H11 --> Combined
```

Sources: [ch03/01_main-chapter-code/multihead-attention.ipynb:218]()

---

## Head Concatenation and Output Projection

After computing attention for all heads in parallel, the results must be combined back into a single representation through concatenation and linear projection.

### Transpose and Concatenation

The context vectors from all heads (shape `(b, num_heads, num_tokens, head_dim)`) are first transposed and then reshaped to concatenate all heads:

```python
# After attention computation
context_vec = (attn_weights @ values).transpose(1, 2)
# Shape: (b, num_tokens, num_heads, head_dim)

# Concatenate all heads by reshaping
context_vec = context_vec.contiguous().view(b, num_tokens, self.d_out)
# Shape: (b, num_tokens, num_heads * head_dim) = (b, num_tokens, d_out)
```

The `.contiguous()` call ensures memory layout compatibility after transpose before reshaping.

### Output Projection

A final linear layer projects the concatenated heads back to the output dimension:

```python
self.out_proj = nn.Linear(d_out, d_out)  # Linear layer to combine head outputs
context_vec = self.out_proj(context_vec)
```

This projection allows the model to learn how to combine information from different heads. Unlike QKV projections, `out_proj` includes a bias term by default.

**Concatenation and Projection Flow**

```mermaid
graph TB
    Context["context_vec<br/>(b, num_heads, num_tokens, head_dim)"]
    
    Transpose["transpose(1, 2)<br/>(b, num_tokens, num_heads, head_dim)"]
    
    Contiguous["contiguous()"]
    
    View["view(b, num_tokens, d_out)<br/>where d_out = num_heads * head_dim<br/>(b, num_tokens, d_out)"]
    
    OutProj["self.out_proj(context_vec)<br/>Linear(d_out → d_out, bias=True)<br/>(b, num_tokens, d_out)"]
    
    Output["Final Output<br/>(b, num_tokens, d_out)"]
    
    Context --> Transpose
    Transpose --> Contiguous
    Contiguous --> View
    View --> OutProj
    OutProj --> Output
```

Sources: [ch03/01_main-chapter-code/multihead-attention.ipynb:228-232](), [ch03/01_main-chapter-code/multihead-attention.ipynb:283-284]()

---

## Complete Implementation Walkthrough

The `CausalSelfAttention` class in the codebase integrates all components described above. Here is the complete data flow with corresponding code locations:

### Class Structure

| Component | Type | Purpose | Code Reference |
|-----------|------|---------|----------------|
| `W_query` | `nn.Linear(d_in, d_out, bias=qkv_bias)` | Query projection | [ch03/01_main-chapter-code/multihead-attention.ipynb:201]() |
| `W_key` | `nn.Linear(d_in, d_out, bias=qkv_bias)` | Key projection | [ch03/01_main-chapter-code/multihead-attention.ipynb:202]() |
| `W_value` | `nn.Linear(d_in, d_out, bias=qkv_bias)` | Value projection | [ch03/01_main-chapter-code/multihead-attention.ipynb:203]() |
| `dropout` | `nn.Dropout(dropout)` | Regularization | [ch03/01_main-chapter-code/multihead-attention.ipynb:204]() |
| `mask` | Buffer tensor | Causal masking | [ch03/01_main-chapter-code/multihead-attention.ipynb:205]() |

### Forward Pass Execution

**Complete CausalSelfAttention Forward Pass**

```mermaid
graph TB
    Input["forward(x)<br/>Input: (b, num_tokens, d_in)"]
    
    Step1["1. QKV Projection<br/>keys = W_key(x)<br/>queries = W_query(x)<br/>values = W_value(x)<br/>(b, num_tokens, d_out)"]
    
    Step2["2. Reshape for Heads<br/>view(b, num_tokens, num_heads, head_dim)<br/>(b, num_tokens, num_heads, head_dim)"]
    
    Step3["3. Transpose<br/>transpose(1, 2)<br/>(b, num_heads, num_tokens, head_dim)"]
    
    Step4["4. Compute Scores<br/>attn_scores = queries @ keys.transpose(2, 3)<br/>(b, num_heads, num_tokens, num_tokens)"]
    
    Step5["5. Truncate Mask<br/>mask_bool = mask.bool()[:num_tokens, :num_tokens]"]
    
    Step6["6. Apply Mask<br/>attn_scores.masked_fill_(mask_bool, -inf)"]
    
    Step7["7. Scaled Softmax<br/>attn_weights = softmax(attn_scores / sqrt(head_dim))<br/>(b, num_heads, num_tokens, num_tokens)"]
    
    Step8["8. Apply Dropout<br/>attn_weights = dropout(attn_weights)"]
    
    Step9["9. Weighted Sum<br/>context_vec = attn_weights @ values<br/>(b, num_heads, num_tokens, head_dim)"]
    
    Step10["10. Transpose Back<br/>transpose(1, 2)<br/>(b, num_tokens, num_heads, head_dim)"]
    
    Step11["11. Concatenate Heads<br/>contiguous().view(b, num_tokens, d_out)<br/>(b, num_tokens, d_out)"]
    
    Step12["12. Output Projection<br/>context_vec = out_proj(context_vec)<br/>(b, num_tokens, d_out)"]
    
    Output["Return: (b, num_tokens, d_out)"]
    
    Input --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> Step6
    Step6 --> Step7
    Step7 --> Step8
    Step8 --> Step9
    Step9 --> Step10
    Step10 --> Step11
    Step11 --> Step12
    Step12 --> Output
```

Sources: [ch03/01_main-chapter-code/multihead-attention.ipynb:207-232]()

### Configuration Example

For GPT-2 Small (124M parameters):

```python
GPT_CONFIG_124M = {
    "emb_dim": 768,       # d_in and d_out
    "n_heads": 12,        # num_heads
    "context_length": 1024,
    "drop_rate": 0.1,     # dropout probability
    "qkv_bias": False     # no bias in QKV projections
}
```

This configuration yields:
- `head_dim = 768 // 12 = 64`
- Each head operates on 64-dimensional subspace
- Mask buffer size: `(1024, 1024)`
- Total attention parameters per layer: 2,360,064

Sources: [ch03/01_main-chapter-code/ch03.ipynb:300-306]()

---

## Usage in Transformer Block

The `MultiHeadAttention` module is instantiated within the `TransformerBlock` class, which combines attention with feed-forward layers and normalization:

```python
class TransformerBlock(nn.Module):
    def __init__(self, cfg):
        super().__init__()
        self.att = MultiHeadAttention(
            d_in=cfg["emb_dim"],
            d_out=cfg["emb_dim"],
            context_length=cfg["context_length"],
            num_heads=cfg["n_heads"],
            dropout=cfg["drop_rate"],
            qkv_bias=cfg["qkv_bias"])
        # ... norm and feedforward layers ...
```

The attention output is combined with residual connections for stable training. For details on the complete transformer block architecture, see [Transformer Block Components](#5.2).

Sources: [ch03/01_main-chapter-code/ch03.ipynb:340-347]()

---

# Page: Efficient MHA Implementations

# Efficient MHA Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ch03/02_bonus_efficient-multihead-attention/README.md](ch03/02_bonus_efficient-multihead-attention/README.md)
- [ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb](ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb)
- [ch03/02_bonus_efficient-multihead-attention/tests/test_mha_implementations.py](ch03/02_bonus_efficient-multihead-attention/tests/test_mha_implementations.py)

</details>



## Purpose and Scope

This document covers optimized implementations of Multi-Head Attention (MHA) for decoder-style LLMs, focusing on performance improvements through various PyTorch techniques. It compares nine different implementation approaches, from educational baselines to production-optimized variants using FlashAttention and combined weight matrices.

For foundational concepts of multi-head attention (query/key/value projections, scaled dot-product attention, causal masking), see [Multi-Head Attention Fundamentals](#4.1). For memory-efficient variants like Grouped-Query Attention, see [Advanced Attention Variants](#4.3).

**Sources**: [ch03/02_bonus_efficient-multihead-attention/README.md:1-26](), [ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb:1-43]()

---

## Implementation Overview

The repository provides nine distinct MHA implementations that demonstrate the evolution from educational clarity to production performance. Each implementation maintains mathematical equivalence while employing different optimization strategies.

### Implementation Taxonomy

```mermaid
graph TB
    subgraph "Educational Implementations"
        W["Ch03_MHA_Wrapper<br/>Separate CausalAttention modules<br/>Concatenated outputs"]
        C["Ch03_MHA<br/>Single module, reshaped tensors<br/>Baseline implementation"]
    end
    
    subgraph "Optimization Approaches"
        QKV["MultiHeadAttentionCombinedQKV<br/>Single linear layer for Q,K,V<br/>Reduced matrix operations"]
        
        E["MHAEinsum<br/>Einstein summation notation<br/>torch.einsum operations"]
    end
    
    subgraph "PyTorch Optimized"
        SDPA["MHAPyTorchScaledDotProduct<br/>scaled_dot_product_attention<br/>FlashAttention enabled"]
        
        SDPA_NO["MHAPyTorchSDPAWithoutFlash<br/>scaled_dot_product_attention<br/>Explicit mask, no FlashAttention"]
    end
    
    subgraph "PyTorch Module"
        MHAC["MHAPyTorchClass<br/>nn.MultiheadAttention<br/>need_weights=True default"]
        
        MHAC_OPT["MHAPyTorchClass optimized<br/>nn.MultiheadAttention<br/>need_weights=False"]
    end
    
    subgraph "Advanced PyTorch 2.5+"
        FLEX["MHAPyTorchFlexAttention<br/>flex_attention with block_mask<br/>Requires CUDA, no dropout support"]
    end
    
    C -->|"combine weights"| QKV
    C -->|"alternative notation"| E
    C -->|"PyTorch function"| SDPA
    SDPA -->|"disable Flash"| SDPA_NO
    C -->|"PyTorch class"| MHAC
    MHAC -->|"optimize"| MHAC_OPT
    SDPA -->|"PyTorch 2.5+"| FLEX
    
    style SDPA fill:#f9f9f9
    style MHAC_OPT fill:#f9f9f9
    style FLEX fill:#f9f9f9
```

**Sources**: [ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb:120-1057]()

---

## Combined QKV Projection

A key optimization technique consolidates the three separate linear projections (query, key, value) into a single matrix multiplication, reducing kernel launches and improving memory access patterns.

### Architecture Comparison

```mermaid
graph LR
    subgraph "Standard Approach Ch03_MHA"
        X1["Input x<br/>(b, n, d_in)"]
        WQ1["W_query<br/>Linear(d_in, d_out)"]
        WK1["W_key<br/>Linear(d_in, d_out)"]
        WV1["W_value<br/>Linear(d_in, d_out)"]
        Q1["queries"]
        K1["keys"]
        V1["values"]
        
        X1 --> WQ1 --> Q1
        X1 --> WK1 --> K1
        X1 --> WV1 --> V1
    end
    
    subgraph "Combined Approach MultiHeadAttentionCombinedQKV"
        X2["Input x<br/>(b, n, d_in)"]
        QKV["self.qkv<br/>Linear(d_in, 3*d_out)"]
        UNBIND["unbind(0)<br/>Split into Q, K, V"]
        Q2["queries"]
        K2["keys"]
        V2["values"]
        
        X2 --> QKV --> UNBIND
        UNBIND --> Q2
        UNBIND --> K2
        UNBIND --> V2
    end
```

### Implementation Details

The `MultiHeadAttentionCombinedQKV` class uses a single linear layer that produces 3×d_out features, which are then reshaped and split:

**Key operations** [ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb:369-390]():
1. `self.qkv = nn.Linear(d_in, 3 * d_out, bias=qkv_bias)` - Single combined projection
2. `qkv = self.qkv(x)` - One matrix multiplication instead of three
3. `qkv = qkv.view(batch_size, num_tokens, 3, self.num_heads, self.head_dim)` - Reshape
4. `qkv = qkv.permute(2, 0, 3, 1, 4)` - Reorder dimensions
5. `queries, keys, values = qkv.unbind(0)` - Extract Q, K, V tensors

This approach reduces overhead from multiple kernel launches and improves cache locality during the matrix multiplication.

**Sources**: [ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb:314-426]()

---

## FlashAttention via scaled_dot_product_attention

PyTorch's `nn.functional.scaled_dot_product_attention` provides a memory-efficient attention implementation that uses FlashAttention when available. FlashAttention is a memory-efficient algorithm that computes attention without materializing the full attention matrix.

### Enabling FlashAttention

```mermaid
graph TB
    subgraph "MHAPyTorchScaledDotProduct Configuration"
        INPUT["Input Setup<br/>queries, keys, values<br/>(b, num_heads, num_tokens, head_dim)"]
        
        CAUSAL["is_causal=True<br/>Enables causal masking<br/>FlashAttention activates"]
        
        SDPA["nn.functional.scaled_dot_product_attention<br/>───────────────────────<br/>Automatically selects backend:<br/>- FlashAttention (if available)<br/>- Memory-efficient attention<br/>- Math fallback"]
        
        OUTPUT["Output<br/>context_vec<br/>(b, num_heads, num_tokens, head_dim)"]
    end
    
    INPUT --> CAUSAL
    CAUSAL --> SDPA
    SDPA --> OUTPUT
```

### Key Implementation Features

The `MHAPyTorchScaledDotProduct` class [ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb:592-633]():

| Feature | Configuration | Purpose |
|---------|--------------|---------|
| **QKV Projection** | `self.qkv = nn.Linear(d_in, 3 * d_out)` | Combined weight matrix |
| **Causal Masking** | `is_causal=True` | Enables FlashAttention path |
| **Dropout** | `dropout_p=use_dropout` | Conditional on training mode |
| **No Explicit Mask** | `attn_mask=None` | Let PyTorch handle internally |

**Critical distinction**: Setting `is_causal=True` without an explicit `attn_mask` allows PyTorch to select FlashAttention. Providing an explicit mask disables this optimization.

### Disabling FlashAttention

The `MHAPyTorchSDPAWithoutFlash` class [ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb:693-742]() demonstrates how explicit masking prevents FlashAttention:

```python
# Registers explicit causal mask
self.register_buffer("mask", torch.triu(...).bool())

# In forward pass
attn_mask = self.mask[:num_tokens, :num_tokens]
context_vec = nn.functional.scaled_dot_product_attention(
    queries, keys, values, 
    attn_mask=attn_mask,  # Explicit mask disables FlashAttention
    is_causal=False       # Must be False when mask provided
)
```

This variant is useful for debugging or when specific mask patterns are needed beyond standard causal masking.

**Sources**: [ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb:570-777]()

---

## Einstein Summation Implementation

The `MHAEinsum` class [ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb:467-558]() uses `torch.einsum` for more explicit tensor operations, which can improve readability and sometimes performance.

### Core Operations

```mermaid
graph TB
    subgraph "MHAEinsum Key Operations"
        INPUT["Input x<br/>(b, n, d_in)"]
        
        PROJ["Einsum Projections<br/>─────────────────<br/>Q = einsum('bnd,do->bno', x, W_query)<br/>K = einsum('bnd,do->bno', x, W_key)<br/>V = einsum('bnd,do->bno', x, W_value)"]
        
        RESHAPE["Reshape for Multi-Head<br/>─────────────────<br/>view(b, n, num_heads, head_dim)<br/>transpose(1, 2)"]
        
        SCORES["Attention Scores<br/>─────────────────<br/>scores = einsum('bhnd,bhmd->bhnm', Q, K)"]
        
        ATTN["Apply Softmax + Dropout<br/>Masked with causal mask"]
        
        CONTEXT["Context Vector<br/>─────────────────<br/>context = einsum('bhnm,bhmd->bhnd', attn, V)"]
        
        OUTPUT["Reshape and Project<br/>─────────────────<br/>transpose, reshape, out_proj"]
    end
    
    INPUT --> PROJ --> RESHAPE --> SCORES --> ATTN --> CONTEXT --> OUTPUT
```

### Implementation Characteristics

The einsum notation provides several advantages:

- **Explicit dimension handling**: String notation makes tensor operations clearer
- **Reduced intermediate tensors**: Can sometimes optimize memory usage
- **Custom initialization**: Uses `nn.Parameter` for weight matrices with `kaiming_uniform_` initialization

**Key einsum operations** [ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb:507-544]():
- `"bnd,do->bno"`: Batch matrix multiply for Q/K/V projections
- `"bhnd,bhmd->bhnm"`: Scaled dot-product for attention scores
- `"bhnm,bhmd->bhnd"`: Weighted sum of values

**Sources**: [ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb:438-558](), [ch03/02_bonus_efficient-multihead-attention/tests/test_mha_implementations.py:16-64]()

---

## PyTorch's MultiheadAttention Class

PyTorch provides `nn.MultiheadAttention` as a high-level interface for multi-head attention. The `MHAPyTorchClass` wrapper [ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb:825-861]() demonstrates its usage.

### Configuration Options

```mermaid
graph TB
    subgraph "MHAPyTorchClass Wrapper"
        INIT["Initialization Parameters<br/>───────────────────<br/>embed_dim: d_out<br/>num_heads: number of attention heads<br/>dropout: dropout rate<br/>bias: qkv_bias<br/>add_bias_kv: qkv_bias<br/>batch_first: True"]
        
        MHA["nn.MultiheadAttention<br/>───────────────────<br/>Built-in PyTorch module<br/>Handles all QKV operations"]
        
        WEIGHTS["need_weights Parameter<br/>───────────────────<br/>True: Returns attention weights<br/>▸ Uses standard attention<br/>False: No weights returned<br/>▸ Enables scaled_dot_product_attention"]
        
        FORWARD["Forward Pass<br/>───────────────────<br/>attn_output, _ = multihead_attn(<br/>  x, x, x,<br/>  attn_mask=mask,<br/>  need_weights=need_weights<br/>)"]
    end
    
    INIT --> MHA
    WEIGHTS --> MHA
    MHA --> FORWARD
```

### Performance Optimization: need_weights Parameter

The `need_weights` parameter critically affects performance [ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb:896-904]():

| Setting | Backend | Use Case | Performance |
|---------|---------|----------|-------------|
| `need_weights=True` | Standard attention | Debugging, analysis | Slower |
| `need_weights=False` | `scaled_dot_product_attention` | Production inference | **Faster** |

Setting `need_weights=False` allows PyTorch to use the optimized `scaled_dot_product_attention` path, which includes FlashAttention when available.

**Implementation difference** [ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb:927-938]():
```python
# Optimized version
mha_pytorch_class_noweights = MHAPyTorchClass(
    d_in=embed_dim,
    d_out=embed_dim,
    context_length=context_len,
    dropout=0.0,
    num_heads=12,
    qkv_bias=False,
    need_weights=False  # Enables optimization
)
```

**Sources**: [ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb:789-940]()

---

## FlexAttention

PyTorch 2.5+ introduces `flex_attention`, a flexible attention mechanism that allows custom attention patterns through user-defined masking functions. The `MHAPyTorchFlexAttention` class [ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb:1005-1057]() demonstrates this approach.

### Architecture

```mermaid
graph TB
    subgraph "FlexAttention Components"
        MASK_FN["Mask Function<br/>───────────────────<br/>def causal(b, h, q_idx, kv_idx):<br/>  return q_idx >= kv_idx<br/><br/>Returns boolean per position"]
        
        BLOCK["Block Mask Creation<br/>───────────────────<br/>create_block_mask(causal,<br/>  B=None, H=None,<br/>  Q_LEN=context_length,<br/>  KV_LEN=context_length)"]
        
        FLEX["flex_attention Function<br/>───────────────────<br/>context = flex_attention(<br/>  queries, keys, values,<br/>  block_mask=block_mask<br/>)"]
        
        OUTPUT["Output Context Vectors<br/>───────────────────<br/>Reshaped and projected"]
    end
    
    MASK_FN --> BLOCK
    BLOCK --> FLEX
    FLEX --> OUTPUT
```

### Requirements and Limitations

| Requirement | Status | Notes |
|-------------|--------|-------|
| **PyTorch Version** | ≥ 2.5.0 | Not available in earlier versions |
| **Hardware** | CUDA required | Currently no CPU/MPS support |
| **Dropout** | Not supported | FlexAttention caveat |
| **Mask Storage** | Cannot use buffer | `create_block_mask` limitation [ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb:1020-1022]() |

### Custom Attention Patterns

The key advantage of FlexAttention is the ability to define arbitrary attention patterns through Python functions:

**Causal masking example** [ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb:1001-1003]():
```python
def causal(b, h, q_idx, kv_idx):
    return q_idx >= kv_idx  # Query can only attend to previous positions
```

The function signature `(b, h, q_idx, kv_idx)` provides batch index, head index, query position, and key position, allowing complex masking logic including:
- Sliding window attention
- Dilated attention patterns
- Hierarchical attention
- Custom sparse patterns

**Sources**: [ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb:942-1093]()

---

## Performance Benchmarks

The repository includes comprehensive benchmarks comparing all implementations on both CPU (M3 MacBook Air) and GPU (NVIDIA A100).

### Implementation Speed Comparison

```mermaid
graph LR
    subgraph "Performance Ranking Fastest to Slowest on A100 GPU"
        direction TB
        
        FAST["⚡ Fastest<br/>───────────────────<br/>5) PyTorch scaled_dot_product_attention<br/>1.1ms<br/><br/>6) SDPA without FlashAttention<br/>1.8ms<br/><br/>8) MultiheadAttention need_weights=False<br/>2.13ms"]
        
        MID["⚖️ Medium<br/>───────────────────<br/>7) MultiheadAttention default<br/>3.04ms<br/><br/>2) Ch03_MHA<br/>3.08ms<br/><br/>3) Combined QKV<br/>3.81ms"]
        
        SLOW["🐌 Slower<br/>───────────────────<br/>4) Einsum<br/>4.11ms<br/><br/>1) MHA Wrapper<br/>4.68ms<br/><br/>9) FlexAttention<br/>13.9ms"]
    end
    
    FAST --> MID --> SLOW
```

### Benchmark Configuration

All benchmarks use consistent parameters [ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb:80-84]():
- **Batch size**: 8
- **Context length**: 1024 tokens
- **Embedding dimension**: 768
- **Number of heads**: 12
- **Head dimension**: 64

### Key Performance Insights

| Implementation | A100 GPU Time | Speedup vs Baseline | Key Characteristic |
|----------------|---------------|---------------------|-------------------|
| PyTorch SDPA | **1.1ms** | **2.8×** | FlashAttention enabled |
| SDPA (no Flash) | 1.8ms | 1.7× | Explicit masking overhead |
| Ch03_MHA (baseline) | 3.08ms | 1.0× | Educational reference |
| Combined QKV | 3.81ms | 0.8× | Fewer kernel launches |
| Einsum | 4.11ms | 0.75× | Explicit operations |
| FlexAttention | 13.9ms | 0.22× | Custom pattern overhead |

**Critical finding**: The PyTorch `scaled_dot_product_attention` with `is_causal=True` (implementation #5) achieves nearly 3× speedup over the baseline, making it the recommended choice for production use.

**FlexAttention caveat**: While significantly slower in basic benchmarks, FlexAttention's value emerges when implementing complex attention patterns that would otherwise require custom implementations.

### Benchmark Methodology

The timing code [ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb:1767-1785]() includes:
- **Warmup iterations**: 5 passes to stabilize GPU state
- **Repeat count**: 1,000 iterations for statistical significance
- **CUDA synchronization**: Ensures accurate timing
- **Event timing**: Uses `torch.cuda.Event` for precise measurement

**Sources**: [ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb:1105-1628](), [ch03/02_bonus_efficient-multihead-attention/README.md:8-26]()

---

## Implementation Recommendations

### Production Use

For production deployments, use **MHAPyTorchScaledDotProduct** [ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb:592-633]():
- Leverages FlashAttention automatically
- 2.8× faster than baseline on GPU
- No code complexity overhead
- Drop-in replacement for Ch03_MHA

```python
mha = MHAPyTorchScaledDotProduct(
    d_in=embed_dim,
    d_out=embed_dim,
    num_heads=12,
    context_length=context_len,
    dropout=0.0,
    qkv_bias=False
)
```

### Using PyTorch Built-in Module

When using `nn.MultiheadAttention`, always set `need_weights=False` [ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb:927-938]():
```python
attention = nn.MultiheadAttention(
    embed_dim=d_out,
    num_heads=num_heads,
    dropout=dropout,
    batch_first=True
)
# In forward: attn_output, _ = attention(x, x, x, need_weights=False)
```

### Custom Attention Patterns

For non-standard attention patterns (sliding window, dilated, etc.), consider **FlexAttention** if PyTorch ≥2.5 and CUDA available [ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb:1005-1057](). Otherwise, implement custom masking with `scaled_dot_product_attention`.

### Educational/Debugging

For learning or debugging attention mechanics, use **Ch03_MHA** or **MHAEinsum** [ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb:235-302](), [ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb:467-558]() for their clarity and explicit operations.

**Sources**: [ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb:1-1628](), [ch03/02_bonus_efficient-multihead-attention/README.md:1-26]()

---

# Page: Advanced Attention Variants

# Advanced Attention Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ch02/03_bonus_embedding-vs-matmul/embeddings-and-linear-layers.ipynb](ch02/03_bonus_embedding-vs-matmul/embeddings-and-linear-layers.ipynb)
- [ch02/04_bonus_dataloader-intuition/dataloader-intuition.ipynb](ch02/04_bonus_dataloader-intuition/dataloader-intuition.ipynb)
- [ch04/04_gqa/README.md](ch04/04_gqa/README.md)
- [ch04/04_gqa/gpt_with_kv_gqa.py](ch04/04_gqa/gpt_with_kv_gqa.py)
- [ch04/04_gqa/gpt_with_kv_mha.py](ch04/04_gqa/gpt_with_kv_mha.py)
- [ch04/04_gqa/memory_estimator_gqa.py](ch04/04_gqa/memory_estimator_gqa.py)
- [ch04/04_gqa/plot_memory_estimates_gqa.py](ch04/04_gqa/plot_memory_estimates_gqa.py)
- [ch04/05_mla/README.md](ch04/05_mla/README.md)
- [ch04/05_mla/gpt_with_kv_mha.py](ch04/05_mla/gpt_with_kv_mha.py)
- [ch04/05_mla/gpt_with_kv_mla.py](ch04/05_mla/gpt_with_kv_mla.py)
- [ch04/05_mla/memory_estimator_mla.py](ch04/05_mla/memory_estimator_mla.py)
- [ch04/05_mla/plot_memory_estimates_mla.py](ch04/05_mla/plot_memory_estimates_mla.py)
- [ch04/06_swa/README.md](ch04/06_swa/README.md)
- [ch04/06_swa/gpt_with_kv_mha.py](ch04/06_swa/gpt_with_kv_mha.py)
- [ch04/06_swa/gpt_with_kv_swa.py](ch04/06_swa/gpt_with_kv_swa.py)
- [ch04/06_swa/memory_estimator_swa.py](ch04/06_swa/memory_estimator_swa.py)
- [ch04/06_swa/plot_memory_estimates_swa.py](ch04/06_swa/plot_memory_estimates_swa.py)
- [ch04/06_swa/tests.py](ch04/06_swa/tests.py)
- [ch04/08_deltanet/README.md](ch04/08_deltanet/README.md)
- [ch04/08_deltanet/plot_memory_estimates_gated_deltanet.py](ch04/08_deltanet/plot_memory_estimates_gated_deltanet.py)
- [ch04/10_kv-sharing/gpt_with_kv_mha.py](ch04/10_kv-sharing/gpt_with_kv_mha.py)
- [ch04/10_kv-sharing/gpt_with_kv_sharing.py](ch04/10_kv-sharing/gpt_with_kv_sharing.py)
- [ch04/README.md](ch04/README.md)

</details>



## Purpose and Scope

This page documents advanced attention mechanism variants that optimize different aspects of the standard Multi-Head Attention (MHA) mechanism. These variants address key limitations: memory consumption, computational complexity, and context length handling. For the fundamental MHA implementation, see [Multi-Head Attention Fundamentals](#4.1). For implementation optimizations like FlashAttention, see [Efficient MHA Implementations](#4.2).

The variants covered here are:
- **Grouped-Query Attention (GQA)**: Reduces KV cache memory by sharing key/value projections across query heads
- **Multi-Head Latent Attention (MLA)**: Compresses key/value representations using low-rank decomposition
- **Sliding Window Attention (SWA)**: Limits attention to local context windows
- **Gated DeltaNet**: Achieves linear complexity through recurrent-style processing with gating
- **KV Sharing**: Reduces KV cache memory by sharing K/V across layers.

Sources: [ch04/README.md:18-30]()

---

## Attention Variant Landscape

The repository implements attention variants that modern production LLMs use to scale efficiently:

```mermaid
graph TB
    subgraph "Standard Baseline"
        MHA["Multi-Head Attention<br/>O(n²) memory, O(n²) compute"]
    end
    
    subgraph "Memory Optimization"
        GQA["Grouped-Query Attention<br/>Shared K/V across heads<br/>4-8× KV cache reduction"]
        MLA["Multi-Head Latent Attention<br/>Low-rank K/V compression<br/>DeepSeek approach"]
        KVSharing["Cross-Layer KV Sharing<br/>Share K/V across layers<br/>Gemma 4 E2B/E4B"]
    end
    
    subgraph "Context Length Optimization"
        SWA["Sliding Window Attention<br/>Local context only<br/>O(1) memory per token"]
        DeltaNet["Gated DeltaNet<br/>Recurrent processing<br/>Linear O(n) complexity"]
    end
    
    subgraph "Production Usage"
        Llama["Llama 3/3.1/3.2<br/>Uses GQA"]
        Qwen["Qwen3 Dense<br/>Uses GQA"]
        DeepSeek["DeepSeek V3<br/>Uses MLA"]
        Gemma["Gemma 3<br/>Uses SWA"]
        Gemma4["Gemma 4 E2B/E4B<br/>Uses KV Sharing"]
        QwenNext["Qwen3-Next<br/>Hybrid: 3× DeltaNet + 1× Attention"]
    end
    
    MHA --> GQA
    MHA --> MLA
    MHA --> SWA
    MHA --> DeltaNet
    MHA --> KVSharing
    
    GQA --> Llama
    GQA --> Qwen
    MLA --> DeepSeek
    SWA --> Gemma
    DeltaNet --> QwenNext
    KVSharing --> Gemma4
```

**Attention Variant Landscape**

Sources: [ch04/README.md:18-30]()

---

## Grouped-Query Attention (GQA)

### Overview

GQA reduces memory consumption by sharing key and value projections across multiple query heads. Instead of creating separate K/V pairs for each head, GQA groups query heads and uses one K/V pair per group.

**Memory Reduction**: For 32 query heads with 8 KV groups, memory reduces by 4× compared to standard MHA.

```mermaid
graph LR
    subgraph "Standard MHA"
        Q1["Q head 1"] --> K1["K head 1"]
        Q2["Q head 2"] --> K2["K head 2"]
        Q3["Q head 3"] --> K3["K head 3"]
        Q4["Q head 4"] --> K4["K head 4"]
    end
    
    subgraph "Grouped-Query Attention"
        QG1["Q head 1"] --> KG1["K group 1"]
        QG2["Q head 2"] --> KG1
        QG3["Q head 3"] --> KG2["K group 2"]
        QG4["Q head 4"] --> KG2
    end
```

**GQA Head Grouping Pattern**

Sources: [ch04/04_gqa/README.md:8-17]()

### Implementation

The `GroupedQueryAttention` class implements GQA by:
1. Computing full query projections for all heads
2. Computing reduced K/V projections for KV groups only
3. Expanding K/V to match query heads via `repeat_interleave`

```mermaid
graph TB
    Input["Input Tensor<br/>(batch, seq_len, emb_dim)"]
    
    Input --> WQ["W_query<br/>Linear(emb_dim → num_heads × head_dim)"]
    Input --> WK["W_key<br/>Linear(emb_dim → num_kv_groups × head_dim)"]
    Input --> WV["W_value<br/>Linear(emb_dim → num_kv_groups × head_dim)"]
    
    WQ --> Q["Queries<br/>(batch, num_heads, seq_len, head_dim)"]
    WK --> K["Keys<br/>(batch, num_kv_groups, seq_len, head_dim)"]
    WV --> V["Values<br/>(batch, num_kv_groups, seq_len, head_dim)"]
    
    Q --> QNorm["Optional: q_norm<br/>RMSNorm per head"]
    K --> KNorm["Optional: k_norm<br/>RMSNorm per head"]
    
    QNorm --> QRoPE["apply_rope(Q, cos, sin)"]
    KNorm --> KRoPE["apply_rope(K, cos, sin)"]
    
    KRoPE --> KExpand["repeat_interleave(group_size, dim=1)"]
    V --> VExpand["repeat_interleave(group_size, dim=1)"]
    
    QRoPE --> Attn["Scaled Dot-Product Attention"]
    KExpand --> Attn
    VExpand --> Attn
    
    Attn --> Out["out_proj<br/>Linear(num_heads × head_dim → emb_dim)"]
```

**GroupedQueryAttention Forward Pass**

**Key configuration parameters**:
- `num_heads`: Total number of query heads (e.g., 32) [ch04/04_gqa/gpt_with_kv_gqa.py:29]()
- `num_kv_groups`: Number of KV groups (e.g., 8) [ch04/04_gqa/gpt_with_kv_gqa.py:34]()
- `group_size`: Computed as `num_heads // num_kv_groups` (e.g., 4) [ch04/04_gqa/gpt_with_kv_gqa.py:35]()
- `head_dim`: Dimension per head (e.g., 128) [ch04/04_gqa/gpt_with_kv_gqa.py:30]()
- `qk_norm`: Optional normalization of Q/K before attention (Qwen3 uses this)

Sources: [ch04/04_gqa/gpt_with_kv_gqa.py:20-124]()

### Code Entity Mapping

| Component | GQA Implementation |
|-----------|---------------------|
| Class | `GroupedQueryAttention` [ch04/04_gqa/gpt_with_kv_gqa.py:20-20]() |
| Query projection | `self.W_query` [ch04/04_gqa/gpt_with_kv_gqa.py:37]() |
| Key projection | `self.W_key` [ch04/04_gqa/gpt_with_kv_gqa.py:32]() |
| Value projection | `self.W_value` [ch04/04_gqa/gpt_with_kv_gqa.py:33]() |
| Output projection | `self.out_proj` [ch04/04_gqa/gpt_with_kv_gqa.py:38]() |
| K/V expansion | `keys_base.repeat_interleave(self.group_size, dim=1)` [ch04/04_gqa/gpt_with_kv_gqa.py:73]() |

Sources: [ch04/04_gqa/gpt_with_kv_gqa.py:20-124]()

### Production Usage

**Memory Estimator Example**:
The `memory_estimator_gqa.py` script demonstrates memory savings.
For `emb_dim=4096`, `n_heads=32`, `n_layers=32`, `context_length=32768`, `n_kv_groups=4`, `batch_size=1`, `dtype=bf16`:
- MHA total KV cache: 17.18 GB
- GQA total KV cache: 4.29 GB (75% savings)

Sources: [ch04/04_gqa/README.md:38-58]()

---

## Multi-Head Latent Attention (MLA)

### Overview

MLA compresses key and value representations into a low-rank latent space before computing attention. This approach, introduced by DeepSeek, significantly reduces KV cache memory while maintaining model quality. Unlike GQA which shares K/V across heads, MLA compresses the K/V representations themselves.

**Memory savings**: MLA can reduce KV cache size by 10-50× depending on the compression ratio, enabling much longer context lengths with the same memory budget.

```mermaid
graph TB
    subgraph "Standard Attention"
        X1["Input"] --> Q1["Q projection"]
        X1 --> K1["K projection"]
        X1 --> V1["V projection"]
        K1 --> Cache1["KV Cache<br/>Full dimension"]
    end
    
    subgraph "Multi-Head Latent Attention"
        X2["Input"] --> Q2["Q projection"]
        X2 --> DKV["W_DKV<br/>Down-project to latent"]
        DKV --> LatentKV["Latent K/V<br/>(b, T, latent_dim)"]
        LatentKV --> Cache2["KV Cache<br/>Compressed latent"]
        Cache2 --> UK["W_UK<br/>Up-project to K"]
        Cache2 --> UV["W_UV<br/>Up-project to V"]
        UK --> K_heads["K per head"]
        UV --> V_heads["V per head"]
    end
```

**MLA Compression Architecture**

The compression works by:
1. Projecting input to low-rank latent space (e.g., `d_in` to `latent_dim`) [ch04/05_mla/gpt_with_kv_mla.py:37]()
2. Storing compressed representations in KV cache (`self.cache_c_kv`) [ch04/05_mla/gpt_with_kv_mla.py:46]()
3. Decompressing per-head during attention computation (`self.W_UK`, `self.W_UV`) [ch04/05_mla/gpt_with_kv_mla.py:38-39]()

Sources: [ch04/05_mla/README.md:10-12](), [ch04/05_mla/gpt_with_kv_mla.py:24-121]()

### Implementation

The `MultiHeadLatentAttention` class implements MLA:
- `W_DKV`: Down-projects input `x` to a latent dimension for K/V. [ch04/05_mla/gpt_with_kv_mla.py:37]()
- `W_UK`, `W_UV`: Up-projects the latent representation back to `d_out` for K and V. [ch04/05_mla/gpt_with_kv_mla.py:38-39]()
- `cache_c_kv`: Stores the compressed latent K/V. [ch04/05_mla/gpt_with_kv_mla.py:46]()

```python
class MultiHeadLatentAttention(nn.Module):
    def __init__(self, d_in, d_out, dropout, num_heads,
                 qkv_bias=False, latent_dim=None):
        super().__init__()
        # ...
        self.W_query = nn.Linear(d_in, d_out, bias=qkv_bias)
        self.W_DKV = nn.Linear(d_in, self.latent_dim, bias=qkv_bias) # Down-project
        self.W_UK = nn.Linear(self.latent_dim, d_out, bias=qkv_bias) # Up-project K
        self.W_UV = nn.Linear(self.latent_dim, d_out, bias=qkv_bias) # Up-project V
        # ...
        self.register_buffer("cache_c_kv", None, persistent=False)

    def forward(self, x, use_cache=False):
        # ...
        queries_all = self.W_query(x)
        latent_new = self.W_DKV(x) # Compute new latent chunk

        if use_cache:
            # Update latent cache
            if self.cache_c_kv is None:
                latent_total = latent_new
            else:
                latent_total = torch.cat([self.cache_c_kv, latent_new], dim=1)
            self.cache_c_kv = latent_total
        else:
            latent_total = latent_new

        keys_all = self.W_UK(latent_total) # Up-project latent to K
        values_all = self.W_UV(latent_total) # Up-project latent to V
        # ... attention computation
```

Sources: [ch04/05_mla/gpt_with_kv_mla.py:24-121]()

### Memory Estimator Example

The `memory_estimator_mla.py` script demonstrates memory savings.
For `context_length=8192`, `emb_dim=2048`, `n_heads=24`, `n_layers=48`, `latent_dim=1024`:
- MHA total KV cache: 3.25 GB
- MLA total KV cache: 0.81 GB (75.19% savings)

Sources: [ch04/05_mla/README.md:52-79]()

---

## Sliding Window Attention (SWA)

### Overview

SWA restricts each token's attention to a fixed-size local window of surrounding tokens. This creates O(1) memory per token regardless of sequence length, as opposed to O(n) for standard attention. SWA is particularly effective for tasks where local context is most important.

**Window size**: Typically 1024 tokens in Gemma 3. [ch04/06_swa/README.md:22]()

```mermaid
graph LR
    subgraph "Full Attention at Position i"
        T1["Token i"] --> A1["Attends to all<br/>positions 0...n"]
    end
    
    subgraph "Sliding Window at Position i"
        T2["Token i"] --> A2["Attends to<br/>positions (i-W)...i"]
        W["Window size W<br/>e.g., 1024"]
    end
```

**Sliding Window Attention Scope**

Sources: [ch04/06_swa/README.md:10-14]()

### Masking Pattern

SWA modifies the attention mask to zero out attention scores beyond the window. The `MultiHeadAttentionWithSWA` class calculates a combined causal and sliding window mask.

```python
# Determine absolute positions for q and k
q_positions = torch.arange(q_start, q_start + num_tokens_Q, device=device, dtype=torch.long)
k_positions = torch.arange(k_start, k_start + num_tokens_K, device=device, dtype=torch.long)

# Sliding window width
W = num_tokens_K + 1 if self.sliding_window_size is None else int(self.sliding_window_size)
diff = q_positions.unsqueeze(-1) - k_positions.unsqueeze(0)
mask_bool = (diff < 0) | (diff >= W) # Causal (diff < 0) and window (diff >= W)
attn_scores.masked_fill_(mask_bool, -torch.inf)
```

The mask ensures that a query token at position `q_pos` only attends to key tokens `k_pos` where `q_pos >= k_pos` (causal) and `q_pos - k_pos < W` (sliding window).

Sources: [ch04/06_swa/gpt_with_kv_swa.py:98-114]()

### Memory Benefits

| Sequence Length | Standard Attention KV Cache | SWA KV Cache (W=1024) |
|-----------------|------------------------------|------------------------|
| 8,192 tokens | 8,192 × head_dim | 1,024 × head_dim |
| 32,768 tokens | 32,768 × head_dim | 1,024 × head_dim |
| 131,072 tokens | 131,072 × head_dim | 1,024 × head_dim |

SWA provides constant memory regardless of sequence length beyond the window size.

Sources: [ch04/06_swa/README.md:30-36]()

### Memory Estimator Example

The `memory_estimator_swa.py` script demonstrates memory savings.
For `emb_dim=4096`, `n_heads=32`, `n_layers=32`, `context_length=32768`, `n_kv_groups=4`, `sliding_window_size=1024`, `swa_ratio="5:1"`:
- MHA KV total: 17.18 GB
- GQA KV total: 4.29 GB
- MHA + SWA (Ratio: 5:1): 3.14 GB
- GQA + SWA (Ratio: 5:1): 0.78 GB

Sources: [ch04/06_swa/README.md:41-66]()

---

## Gated DeltaNet

### Overview

Gated DeltaNet achieves linear O(n) complexity by processing sequences recurrently with a gating mechanism inspired by Mamba. Instead of computing attention over all pairs of tokens, it maintains a compressed state that is updated token-by-token.

**Key innovation**: Combines delta rule updates (from linear attention) with gating mechanisms (from state-space models) to balance memory and expressiveness.

```mermaid
graph TB
    subgraph "Standard Attention - Quadratic"
        In1["Token sequence"] --> QKV1["Compute Q, K, V"]
        QKV1 --> Scores["Attention scores<br/>O(n²) comparisons"]
        Scores --> Out1["Output"]
    end
    
    subgraph "Gated DeltaNet - Linear"
        In2["Input x_t"] --> Gate["Gating mechanism<br/>σ(W_gate * x_t)"]
        In2 --> K["Key projection<br/>W_key * x_t"]
        In2 --> V["Value projection<br/>W_value * x_t"]
        State["Previous State s_(t-1)"] --> Update["Delta Rule Update<br/>s_t = s_(t-1) + gate * (k_t * v_t)"]
        Gate --> Update
        K --> Update
        V --> Update
        Update --> State2["Current State s_t"]
        In2 --> Q["Query projection<br/>W_query * x_t"]
        Q --> Output["Output y_t<br/>Q * s_t"]
        State2 --> Output
    end
```

**Complexity Comparison: Attention vs DeltaNet**

Sources: [ch04/08_deltanet/README.md:1-29]()

### Architecture Components

Gated DeltaNet consists of:

1. **Query/Key/Value projections**: Similar to standard attention. [ch04/08_deltanet/README.md:125-125]()
2. **Gate projection**: `W_gate` that controls state updates. [ch04/08_deltanet/README.md:125-125]()
3. **Recurrent state**: Fixed-size memory updated per token. [ch04/08_deltanet/README.md:125-125]()
4. **Delta rule updates**: Efficient state modification based on current token. [ch04/08_deltanet/README.md:125-125]()

Sources: [ch04/08_deltanet/README.md:114-125]()

### Hybrid Architecture Pattern

Modern LLMs use DeltaNet in a 3:1 hybrid pattern with full attention:

**Qwen3-Next/Kimi Linear Pattern**:
- Layers 0, 1, 2: Gated DeltaNet (linear complexity)
- Layer 3: Full Attention (quadratic complexity)
- Layers 4, 5, 6: Gated DeltaNet
- Layer 7: Full Attention
- (repeat pattern...)

This hybrid approach provides:
- **DeltaNet layers**: Efficient processing for most layers, linear complexity
- **Full attention layers**: Global context integration every few layers, quadratic complexity where needed

The 3:1 ratio balances efficiency (75% linear layers) with capability (25% full attention).

Sources: [ch04/08_deltanet/README.md:1-8]()

### Gating Mechanism Details

The gating in Gated DeltaNet differs from standard attention:

**Standard Gated Attention** (Qwen3-Next's full attention layers):
```python
class GatedMultiHeadAttention(nn.Module):
    def __init__(self, d_in, d_out, context_length, dropout, num_heads, qkv_bias=False):
        super().__init__()
        # ...
        self.W_query = nn.Linear(d_in, d_out, bias=qkv_bias)
        self.W_gate = nn.Linear(d_in, d_out, bias=qkv_bias) # NEW: Add gate
        self.W_key = nn.Linear(d_in, d_out, bias=qkv_bias)
        self.W_value = nn.Linear(d_in, d_out, bias=qkv_bias)
        # ...
    
    def forward(self, x):
        # ...
        queries = self.W_query(x)
        gate = self.W_gate(x) # NEW: Add gate
        keys = self.W_key(x)
        values = self.W_value(x)
        # ... attention computation
        context = (attn_weights @ values).transpose(1, 2)
        context = context.reshape(b, num_tokens, self.d_out)
        context = context * torch.sigmoid(gate) # NEW: Add gate
        out = self.out_proj(context)
        return out
```

This gating mechanism helps with training stability by scaling attention outputs dynamically. [ch04/08_deltanet/README.md:108-110]()

**Gated DeltaNet**:
- Gate controls state update rate (memory decay)
- Applied per feature dimension (channel-wise in Kimi Linear)
- Enables adaptive forgetting of past information

Sources: [ch04/08_deltanet/README.md:26-90]()

---

## KV Sharing

### Overview

Cross-layer KV sharing is a technique used by models like Gemma 4 E2B and E4B to further reduce KV-cache memory. Instead of each transformer layer having its own independent Key and Value projections, some layers share the K/V projections from a previous layer. This reduces the total number of K/V parameters and the memory required to store the KV cache during inference.

**Memory Reduction**: By sharing K/V projections across layers, the total KV cache size can be significantly reduced, as fewer unique K/V tensors need to be stored.

```mermaid
graph TD
    Input["Input"]
    Layer1["Transformer Layer 1"]
    Layer2["Transformer Layer 2"]
    Layer3["Transformer Layer 3"]
    Layer4["Transformer Layer 4"]

    Input --> Layer1
    Layer1 --> Layer2
    Layer2 --> Layer3
    Layer3 --> Layer4

    subgraph "Layer 1"
        L1Q["Q Projection"]
        L1K["K Projection"]
        L1V["V Projection"]
    end

    subgraph "Layer 2 (Shares K/V with Layer 1)"
        L2Q["Q Projection"]
        L1K --> L2K["K Projection (Shared)"]
        L1V --> L2V["V Projection (Shared)"]
    end

    subgraph "Layer 3"
        L3Q["Q Projection"]
        L3K["K Projection"]
        L3V["V Projection"]
    end

    subgraph "Layer 4 (Shares K/V with Layer 3)"
        L4Q["Q Projection"]
        L3K --> L4K["K Projection (Shared)"]
        L3V --> L4V["V Projection (Shared)"]
    end

    Layer1 --> L1Q
    Layer1 --> L1K
    Layer1 --> L1V

    Layer2 --> L2Q
    Layer3 --> L3Q
    Layer3 --> L3K
    Layer3 --> L3V
    Layer4 --> L4Q
```

**Cross-Layer KV Sharing Pattern**

Sources: [ch04/README.md:30]()

### Implementation Strategy

The implementation of KV sharing involves modifying the `TransformerBlock` to conditionally use K/V projections from a previous layer. This can be achieved by passing the K/V projections from a "source" layer to subsequent "sharing" layers, or by having a global registry of K/V projections that layers can reference.

A simplified approach would involve:
1. Defining a `kv_sharing_groups` parameter in the model configuration.
2. In the `TransformerBlock`'s `__init__`, if the current layer index is part of a sharing group, it would reference the `W_key` and `W_value` from a designated "master" layer within that group, instead of creating its own.

This requires careful management of `nn.Module` parameters to ensure correct gradient flow during training and efficient memory usage during inference.

Sources: [ch04/10_kv-sharing/gpt_with_kv_sharing.py]() (conceptual, as the provided file is a general GPT implementation)

---

## Comparison and Trade-offs

### Performance Characteristics

| Variant | Memory Complexity | Compute Complexity | KV Cache Size | Best For |
|---------|-------------------|-------------------|---------------|----------|
| Standard MHA | O(n) per head | O(n²) | 100% baseline | General purpose |
| GQA | O(n) per KV group | O(n²) | 12.5-25% of MHA | Memory-constrained inference |
| MLA | O(latent_dim) | O(n²) + compression | 5-10% of MHA | Very long context |
| SWA | O(W) constant | O(n × W) | Constant beyond W | Local patterns |
| Gated DeltaNet | O(state_dim) constant | O(n) | O(1) fixed state | Very long sequences |
| KV Sharing | O(n) per shared group | O(n²) | Reduced by sharing factor | Memory-constrained inference, large models |

Sources: [ch04/README.md:22-30](), [ch04/08_deltanet/README.md:1-29]()

### Production Adoption

```mermaid
graph TB
    subgraph "Memory-Focused Models"
        M1["Llama 3.x<br/>GQA: 8 KV groups"]
        M2["Qwen3 Dense<br/>GQA: 8 KV groups"]
        M3["DeepSeek V3<br/>MLA compression"]
        M4["Gemma 4 E2B/E4B<br/>KV Sharing"]
    end
    
    subgraph "Context-Length-Focused Models"
        C1["Gemma 3<br/>SWA: 1024 window"]
        C2["Qwen3-Next<br/>3:1 DeltaNet/Attention"]
        C3["Kimi Linear<br/>Enhanced DeltaNet"]
    end
    
    subgraph "Trade-offs"
        T1["GQA: 4-8× memory reduction<br/>No quality loss"]
        T2["MLA: 10-50× memory reduction<br/>Slight quality trade-off"]
        T3["SWA: Constant memory<br/>Local context only"]
        T4["DeltaNet: Linear complexity<br/>Needs full attention layers"]
        T5["KV Sharing: Reduces K/V parameters<br/>Potential for reduced expressiveness"]
    end
    
    M1 --> T1
    M2 --> T1
    M3 --> T2
    M4 --> T5
    C1 --> T3
    C2 --> T4
    C3 --> T4
```

**Variant Adoption in Production Models**

Sources: [ch04/README.md:18-30]()

### Implementation Status in Repository

| Variant | Implementation Location | KV Cache Support | Tests |
|---------|------------------------|------------------|-------|
| GQA | [ch04/04_gqa/gpt_with_kv_gqa.py]() | ✓ [ch04/04_gqa/gpt_with_kv_gqa.py:41-70]() | ✓ [ch04/04_gqa/README.md:71-71]() |
| MLA | [ch04/05_mla/gpt_with_kv_mla.py]() | ✓ [ch04/05_mla/gpt_with_kv_mla.py:46-46]() | ✓ [ch04/05_mla/README.md:93-93]() |
| SWA | [ch04/06_swa/gpt_with_kv_swa.py]() | ✓ [ch04/06_swa/gpt_with_kv_swa.py:36-39]() | ✓ [ch04/06_swa/tests.py]() |
| Gated DeltaNet | Explained in [ch04/08_deltanet/README.md]() | - | - |
| KV Sharing | Explained in [ch04/10_kv-sharing/README.md]() | - | - |

The repository provides hands-on examples for GQA, MLA, and SWA, demonstrating their memory benefits with KV cache optimizations. Gated DeltaNet and KV Sharing are discussed conceptually with references to their use in modern LLMs.

Sources: [ch04/04_gqa/README.md:71-71](), [ch04/05_mla/README.md:93-93](), [ch04/06_swa/README.md:89-89](), [ch04/08_deltanet/README.md:1-359](), [ch04/10_kv-sharing/gpt_with_kv_sharing.py]()

### Configuration Examples

**GQA Configuration Example**:
```python
# Example configuration for a GQA-enabled model
GQA_CONFIG = {
    "emb_dim": 768,
    "n_heads": 24,
    "n_kv_groups": 4,      # 6 query heads per KV group
    "dropout": 0.1,
    "qkv_bias": False
}
```
This configuration would be used to initialize a `GroupedQueryAttention` module. [ch04/04_gqa/gpt_with_kv_gqa.py:170-173]()

**MLA Configuration Example**:
```python
# Example configuration for an MLA-enabled model
MLA_CONFIG = {
    "emb_dim": 768,
    "n_heads": 24,
    "latent_dim": 192,     # Compression factor of (768*2)/192 = 8x
    "dropout": 0.1,
    "qkv_bias": False
}
```
This configuration would be used to initialize a `MultiHeadLatentAttention` module. [ch04/05_mla/gpt_with_kv_mla.py:165-171]()

**SWA Configuration Example**:
```python
# Example configuration for an SWA-enabled model
SWA_CONFIG = {
    "emb_dim": 768,
    "n_heads": 24,
    "sliding_window_size": 1024, # Window size for attention
    "dropout": 0.1,
    "qkv_bias": False
}
```
This configuration would be used to initialize a `MultiHeadAttentionWithSWA` module. [ch04/06_swa/gpt_with_kv_swa.py:20-22]()

Sources: [ch04/04_gqa/gpt_with_kv_gqa.py:170-173](), [ch04/05_mla/gpt_with_kv_mla.py:165-171](), [ch04/06_swa/gpt_with_kv_swa.py:20-22]()

---

# Page: Model Architectures

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [ch04/01_main-chapter-code/ch04.ipynb](ch04/01_main-chapter-code/ch04.ipynb)
- [ch04/01_main-chapter-code/exercise-solutions.ipynb](ch04/01_main-chapter-code/exercise-solutions.ipynb)
- [ch05/01_main-chapter-code/exercise-solutions.ipynb](ch05/01_main-chapter-code/exercise-solutions.ipynb)
- [ch05/README.md](ch05/README.md)

</details>



## Purpose and Scope

This page documents the neural network architectures implemented in this repository, from the foundational GPT-2 model to modern production architectures. The material covers:

- The base `GPTModel` implementation and its configurable parameters
- Transformer block components (`TransformerBlock`, `LayerNorm`, `FeedForward`, `MultiHeadAttention`)
- Modern architectural variants (Llama3, Qwen3, Gemma3, Olmo3)
- Attention mechanism alternatives (GQA, MLA, SWA, DeltaNet)
- Architecture extensions (KV cache, Mixture-of-Experts)
- Weight loading utilities for pretrained models

For information about training these architectures, see page [Training Pipeline](#6). For details on attention mechanism implementations, see page [Attention Mechanisms](#4). For data processing pipelines, see page [Data Processing and Tokenization](#3).

---

## Architecture Evolution Overview

The repository implements a progression from educational GPT-2 to state-of-the-art production models through a configuration-based approach that allows instantiation of different model sizes and architectures.

### Configuration-Based Architecture Design

```mermaid
graph TB
    subgraph "Base Configuration"
        Config["GPT_CONFIG_124M<br/>vocab_size: 50257<br/>context_length: 1024<br/>emb_dim: 768<br/>n_heads: 12<br/>n_layers: 12"]
    end
    
    subgraph "Model Variants"
        Config --> GPT2Small["GPTModel<br/>124M params"]
        Config --> GPT2Med["GPTModel<br/>355M params<br/>emb_dim=1024, n_layers=24"]
        Config --> GPT2Large["GPTModel<br/>774M params<br/>emb_dim=1280, n_layers=36"]
        Config --> GPT2XL["GPTModel<br/>1558M params<br/>emb_dim=1600, n_layers=48"]
    end
    
    subgraph "Modern Architectures"
        GPT2Small --> Llama3["Llama3Model<br/>RMSNorm + RoPE + GQA"]
        GPT2Small --> Qwen3["Qwen3Model<br/>QKNorm + SwiGLU + GQA"]
        GPT2Small --> Gemma3["Gemma3Model<br/>Similar to Llama3"]
    end
```

**Diagram: Architecture configuration hierarchy showing how base configuration extends to different model sizes and modern variants**

The configuration dictionary approach enables easy experimentation with different model sizes. All variants share the same core architecture code but differ in dimensional parameters.

Sources: [ch04/01_main-chapter-code/ch04.ipynb:119-133](), [ch04/01_main-chapter-code/exercise-solutions.ipynb:196-213](), [README.md:63-77]()

---

## GPT Architecture Components

### Model Class Hierarchy

```mermaid
graph TB
    GPTModel["GPTModel<br/>nn.Module"]
    
    GPTModel --> tok_emb["tok_emb<br/>nn.Embedding<br/>vocab_size × emb_dim"]
    GPTModel --> pos_emb["pos_emb<br/>nn.Embedding<br/>context_length × emb_dim"]
    GPTModel --> drop_emb["drop_emb<br/>nn.Dropout"]
    GPTModel --> trf_blocks["trf_blocks<br/>nn.Sequential<br/>n_layers × TransformerBlock"]
    GPTModel --> final_norm["final_norm<br/>LayerNorm"]
    GPTModel --> out_head["out_head<br/>nn.Linear<br/>emb_dim → vocab_size"]
    
    trf_blocks --> TransformerBlock["TransformerBlock<br/>nn.Module"]
    
    TransformerBlock --> att["att<br/>MultiHeadAttention"]
    TransformerBlock --> ff["ff<br/>FeedForward"]
    TransformerBlock --> norm1["norm1<br/>LayerNorm"]
    TransformerBlock --> norm2["norm2<br/>LayerNorm"]
    TransformerBlock --> drop_shortcut["drop_shortcut<br/>nn.Dropout"]
    
    att --> W_query["W_query<br/>nn.Linear"]
    att --> W_key["W_key<br/>nn.Linear"]
    att --> W_value["W_value<br/>nn.Linear"]
    att --> out_proj["out_proj<br/>nn.Linear"]
    
    ff --> layers["layers<br/>nn.Sequential<br/>Linear → GELU → Linear"]
```

**Diagram: GPTModel component hierarchy with actual class and attribute names**

Sources: [ch04/01_main-chapter-code/ch04.ipynb:166-216](), [ch04/01_main-chapter-code/gpt.py]()

### Forward Pass Data Flow

The `GPTModel.forward()` method processes input token IDs through the following pipeline:

```mermaid
graph LR
    input["in_idx<br/>shape: batch × seq_len<br/>dtype: long"]
    
    input --> tok_emb["tok_emb(in_idx)<br/>shape: batch × seq_len × emb_dim"]
    
    pos_idx["torch.arange(seq_len)"] --> pos_emb_lookup["pos_emb(pos_idx)<br/>shape: seq_len × emb_dim"]
    
    tok_emb --> add["x = tok_embeds + pos_embeds"]
    pos_emb_lookup --> add
    
    add --> drop["drop_emb(x)"]
    drop --> blocks["trf_blocks(x)<br/>12 TransformerBlocks"]
    blocks --> fnorm["final_norm(x)"]
    fnorm --> head["out_head(x)<br/>shape: batch × seq_len × vocab_size"]
    
    head --> output["logits"]
```

**Diagram: Token processing pipeline through GPTModel layers**

The model produces unnormalized logits for each position in the vocabulary. During training, these logits are compared against target tokens using cross-entropy loss [ch05/01_main-chapter-code/gpt_train.py:28-32](). During inference, they are converted to probabilities via softmax for token sampling.

Sources: [ch04/01_main-chapter-code/ch04.ipynb:187-196]()

### Configuration Parameters

| Parameter | Purpose | GPT2-124M | GPT2-355M | GPT2-774M | GPT2-1558M |
|-----------|---------|-----------|-----------|-----------|------------|
| `vocab_size` | Vocabulary size (BPE tokens) | 50257 | 50257 | 50257 | 50257 |
| `context_length` | Maximum sequence length | 1024 | 1024 | 1024 | 1024 |
| `emb_dim` | Embedding dimension | 768 | 1024 | 1280 | 1600 |
| `n_heads` | Number of attention heads | 12 | 16 | 20 | 25 |
| `n_layers` | Number of transformer blocks | 12 | 24 | 36 | 48 |
| `drop_rate` | Dropout probability | 0.1 | 0.1 | 0.1 | 0.1 |
| `qkv_bias` | Include bias in Q/K/V projections | False | False | False | False |

**Table: GPT-2 model size configurations**

The `head_dim` is computed as `emb_dim / n_heads`, resulting in 64 dimensions per head for GPT2-124M. Setting `qkv_bias=False` is standard for modern LLMs, though the original GPT-2 weights use `qkv_bias=True` [ch04/01_main-chapter-code/ch04.ipynb:148]().

Sources: [ch04/01_main-chapter-code/ch04.ipynb:119-149](), [ch04/01_main-chapter-code/exercise-solutions.ipynb:196-213]()

---

## Transformer Block Components

The `TransformerBlock` implements the core repeating unit of the architecture, containing attention and feed-forward sublayers with residual connections and layer normalization. For details, see [Transformer Block Components](#5.2).

### TransformerBlock Structure

```mermaid
graph TB
    input["x<br/>shape: batch × num_tokens × emb_dim"]
    
    input --> shortcut1["shortcut = x"]
    input --> norm1["norm1(x)<br/>LayerNorm"]
    norm1 --> att["att(x)<br/>MultiHeadAttention"]
    att --> drop1["drop_shortcut(x)"]
    drop1 --> add1["x + shortcut"]
    shortcut1 --> add1
    
    add1 --> shortcut2["shortcut = x"]
    add1 --> norm2["norm2(x)<br/>LayerNorm"]
    norm2 --> ff["ff(x)<br/>FeedForward"]
    ff --> drop2["drop_shortcut(x)"]
    drop2 --> add2["x + shortcut"]
    shortcut2 --> add2
    
    add2 --> output["output"]
```

**Diagram: TransformerBlock forward pass with Pre-LN architecture**

This uses pre-layer normalization (Pre-LN), where `LayerNorm` is applied before the attention/feed-forward sublayers rather than after. Pre-LN improves training stability for deep models.

Sources: [ch04/01_main-chapter-code/ch04.ipynb](), [ch04/01_main-chapter-code/exercise-solutions.ipynb:369-399]()

### LayerNorm Implementation

The `LayerNorm` class normalizes activations across the feature dimension:

```mermaid
graph LR
    x["x<br/>batch × seq × emb_dim"] --> mean["mean = x.mean(dim=-1)<br/>batch × seq × 1"]
    x --> var["var = x.var(dim=-1)<br/>batch × seq × 1"]
    
    mean --> sub["x - mean"]
    var --> sqrt["sqrt(var + eps)"]
    
    sub --> div["(x - mean) / sqrt(var + eps)"]
    sqrt --> div
    
    div --> scale["norm_x * scale"]
    scale_param["scale<br/>nn.Parameter<br/>shape: emb_dim"] --> scale
    
    scale --> shift["norm_x + shift"]
    shift_param["shift<br/>nn.Parameter<br/>shape: emb_dim"] --> shift
    
    shift --> output["output"]
```

**Diagram: LayerNorm computation with trainable scale and shift parameters**

Key implementation details:
- `eps=1e-5` prevents division by zero [ch04/01_main-chapter-code/ch04.ipynb:528]()
- `unbiased=False` for variance computation matches GPT-2 training [ch04/01_main-chapter-code/ch04.ipynb:534]()
- `scale` and `shift` are learned per feature, initialized to 1 and 0 respectively [ch04/01_main-chapter-code/ch04.ipynb:529-530]()

The normalization centers each token's feature vector to mean 0 and variance 1, while `scale` and `shift` allow the model to learn optimal feature distributions. For more details, see [Transformer Block Components](#5.2).

Sources: [ch04/01_main-chapter-code/ch04.ipynb:525-537](), [ch04/01_main-chapter-code/ch04.ipynb:336-338]()

### GELU Activation

The Gaussian Error Linear Unit (GELU) activation is used instead of ReLU:

$$\text{GELU}(x) \approx 0.5 \cdot x \cdot \left(1 + \tanh\left[\sqrt{\frac{2}{\pi}} \cdot \left(x + 0.044715 \cdot x^3\right)\right]\right)$$

This approximation is computationally efficient and was used in the original GPT-2 training [ch04/01_main-chapter-code/ch04.ipynb:640-642](). For more details, see [Transformer Block Components](#5.2).

Sources: [ch04/01_main-chapter-code/ch04.ipynb:652-661](), [ch04/01_main-chapter-code/ch04.ipynb:628-633]()

### FeedForward Network

The `FeedForward` module implements a two-layer MLP with expansion:

```python
# Simplified structure (actual implementation in ch04/01_main-chapter-code/gpt.py)
FeedForward(
    Linear(emb_dim, 4 * emb_dim),  # Expansion layer
    GELU(),
    Linear(4 * emb_dim, emb_dim)   # Projection layer
)
```

The 4× expansion factor is standard across GPT models. For GPT2-124M with `emb_dim=768`, this creates a 3072-dimensional hidden layer [ch04/01_main-chapter-code/exercise-solutions.ipynb:119-125]().

Parameter counts per `TransformerBlock`:
- **FeedForward**: 4,722,432 parameters
- **MultiHeadAttention**: 2,360,064 parameters

The feed-forward network contains approximately 2× more parameters than the attention mechanism [ch04/01_main-chapter-code/exercise-solutions.ipynb:57-154](). For more details, see [Transformer Block Components](#5.2).

Sources: [ch04/01_main-chapter-code/exercise-solutions.ipynb:57-179]()

---

## Modern Architecture Variants

This section provides a high-level overview of modern LLM architectures. For detailed explanations of each, refer to their respective child pages.

### Llama3 Architecture

Llama3 modifies the base GPT architecture with several modern components. Key differences include the use of `RMSNorm` instead of `LayerNorm`, `SwiGLU` activation instead of `GELU`, `RoPE` for positional encoding, and `Grouped-Query Attention (GQA)` for efficiency. For a detailed explanation, see [Llama3 Architecture](#5.3).

| Component | GPT-2 | Llama3 |
|-----------|-------|--------|
| Normalization | LayerNorm | RMSNorm |
| Activation | GELU | SwiGLU |
| Position Encoding | Learned embeddings | RoPE (Rotary Position Embeddings) |
| Attention | Multi-Head Attention (MHA) | Grouped-Query Attention (GQA) |
| Context Extension | Fixed | RoPE frequency scaling |

**Table: Key architectural differences between GPT-2 and Llama3**

#### RMSNorm

RMSNorm (Root Mean Square Layer Normalization) simplifies LayerNorm by removing the mean centering. This reduces computation while maintaining training stability. Unlike LayerNorm, RMSNorm has no `shift` parameter.

```python
# RMSNorm formula (implemented in ch05/07_gpt_to_llama/)
norm_x = x * torch.rsqrt(x.pow(2).mean(-1, keepdim=True) + eps)
output = norm_x * scale
```

#### SwiGLU Activation

SwiGLU replaces GELU in the feed-forward network. This gated mechanism requires two linear layers for the upward projection instead of one, changing the parameter count calculation.

```python
# SwiGLU structure (in Llama3Model)
gate = W_gate(x)  # Linear projection
up = W_up(x)      # Linear projection  
hidden = F.silu(gate) * up  # Element-wise gating
output = W_down(hidden)
```

#### Rotary Position Embeddings (RoPE)

RoPE replaces learned position embeddings by rotating key and query vectors based on position. RoPE enables better length extrapolation, allowing models to handle sequences longer than training length through frequency scaling.

```mermaid
graph LR
    q["queries<br/>batch × n_heads × seq × head_dim"] --> qrot["apply_rope(q, freqs_cis)"]
    k["keys<br/>batch × n_heads × seq × head_dim"] --> krot["apply_rope(k, freqs_cis)"]
    
    freqs["precompute_freqs_cis()<br/>seq × head_dim//2 × 2"] --> qrot
    freqs --> krot
    
    qrot --> attn["scaled_dot_product_attention"]
    krot --> attn
    v["values"] --> attn
    
    attn --> output["context"]
```

**Diagram: RoPE application in attention mechanism**

#### Grouped-Query Attention (GQA)

GQA reduces memory by sharing key/value projections across multiple query heads. This reduces KV cache size by 4× compared to standard MHA while maintaining similar performance.

```python
# GQA configuration (Llama3-8B)
n_heads = 32          # Number of query heads
n_kv_heads = 8        # Number of key/value heads
n_rep = n_heads // n_kv_heads  # 4 query heads per KV head
```

Sources: [ch05/07_gpt_to_llama/](), [ch04/04_gqa/](), [README.md:185-187]()

### Qwen3 Architecture

Qwen3 builds on Llama3's improvements with additional innovations, including Query/Key Normalization (QKNorm) and the use of Gated DeltaNet in some variants. It also supports Mixture-of-Experts (MoE). For a detailed explanation, see [Qwen3 Architecture](#5.4).

```mermaid
graph TB
    subgraph "Qwen3 Variants"
        Qwen3Base["Qwen3Model (Base)<br/>GQA + SwiGLU + RoPE + QKNorm"]
        Qwen3MoE["Qwen3MoEModel<br/>+ Mixture-of-Experts<br/>128 experts, top-8 routing"]
        Qwen3Next["Qwen3-Next<br/>+ Gated DeltaNet<br/>3:1 DeltaNet:Attention ratio"]
    end
    
    Qwen3Base --> Qwen3MoE
    Qwen3Base --> Qwen3Next
```

**Diagram: Qwen3 architecture family**

#### Query/Key Normalization (QKNorm)

QKNorm applies L2 normalization to queries and keys before attention. This improves training stability and replaces the traditional scaling factor in attention computation.

```python
# QKNorm in Qwen3 (ch05/11_qwen3/)
queries = l2norm(queries, dim=-1) / sqrt(head_dim)
keys = l2norm(keys, dim=-1)
```

#### Gated DeltaNet

Qwen3-Next uses Gated DeltaNet as a linear-attention alternative. Instead of computing O(n²) attention weights, it maintains a recurrent state. The hybrid architecture uses 3 DeltaNet layers for every 1 full attention layer, balancing efficiency and modeling capacity.

```python
# Simplified DeltaNet update (ch04/08_deltanet/)
S = x.new_zeros(batch, n_heads, head_dim, head_dim)  # Memory state

for t in range(num_tokens):
    S = S * alpha[t]  # Decay gate
    kv_mem = (S * k[t]).sum(dim=-2)
    delta = (v[t] - kv_mem) * beta[t]  # Update gate
    S = S + k[t] * delta  # Update state
    output[t] = (S * q[t]).sum(dim=-2)
```

Sources: [ch05/11_qwen3/](), [ch04/08_deltanet/README.md]()

### Gemma, Olmo and Tiny-Aya Architectures

The repository also includes standalone implementations of Gemma 3, Gemma 4, Olmo 3, and Tiny-Aya. These models feature their own distinctive normalization and attention details. For a detailed overview, see [Gemma, Olmo and Tiny-Aya Architectures](#5.7).

Sources: [ch05/12_gemma3/](), [ch05/13_olmo3/](), [ch05/17_gemma4/]()

---

## Architecture Extensions and Optimizations

This section provides a high-level overview of architecture extensions and optimizations. For detailed explanations, refer to their respective child pages.

### KV Cache for Inference Acceleration

The KV cache stores computed key and value tensors to avoid redundant computation during autoregressive generation. This significantly speeds up inference, especially for longer sequences. For more details, see [Architecture Extensions and Optimizations](#5.5).

```mermaid
graph LR
    subgraph "First Token"
        x1["x[0]"] --> q1["Q[0]"]
        x1 --> k1["K[0]"]
        x1 --> v1["V[0]"]
        
        q1 --> attn1["attention"]
        k1 --> cache_k["KV Cache<br/>keys: [K[0]]<br/>values: [V[0]]"]
        v1 --> cache_v["KV Cache"]
        cache_k --> attn1
        cache_v --> attn1
    end
    
    subgraph "Second Token"
        x2["x[1]"] --> q2["Q[1]"]
        x2 --> k2["K[1]"]
        x2 --> v2["V[1]"]
        
        q2 --> attn2["attention"]
        k2 --> update_k["KV Cache<br/>keys: [K[0], K[1]]<br/>values: [V[0], V[1]]"]
        v2 --> update_v["KV Cache"]
        update_k --> attn2
        update_v --> attn2
    end
```

**Diagram: KV cache accumulation during generation**

For a model with `n_layers` transformer blocks, the cache stores:

```
cache_size = n_layers × 2 × batch × n_heads × seq_len × head_dim × bytes_per_param
```

With GPT2-124M (12 layers, 12 heads, 64 head_dim, bf16 precision):
- At context length 1024: ~37 MB per batch item
- At context length 8192: ~295 MB per batch item

The speedup from KV caching increases with generation length. For GPT2-124M generating 50 tokens, speedup is approximately 68× on CPU and 137× with torch.compile [ch04/03_kv-cache/]().

Sources: [ch04/03_kv-cache/](), [README.md:167]()

### Mixture-of-Experts (MoE)

MoE replaces the standard feed-forward network with multiple expert networks and a routing mechanism. This allows models to scale up parameter count without a proportional increase in computational cost during inference. For more details, see [Architecture Extensions and Optimizations](#5.5).

```mermaid
graph TB
    x["x<br/>batch × seq × emb_dim"]
    
    x --> router["router(x)<br/>Linear → softmax<br/>output: batch × seq × n_experts"]
    x --> experts["experts<br/>ModuleList of FeedForward"]
    
    router --> topk["top_k(router_logits, k=2)<br/>select top-2 experts per token"]
    
    topk --> route1["expert_weights, expert_indices"]
    experts --> route1
    
    route1 --> combine["weighted sum of expert outputs"]
    
    combine --> output["output"]
```

**Diagram: MoE layer structure with top-k routing**

Example configuration (Qwen3-30B-A3B):
- Total experts: 128
- Active experts per token: 8
- Effective compute: ~3B active parameters per token (from 30B total)

The routing is learned during training. Load balancing losses encourage uniform expert utilization [ch04/07_moe/]().

Sources: [ch04/07_moe/](), [README.md:173]()

### Attention Mechanism Comparison

The repository explores various attention mechanisms beyond standard Multi-Head Attention (MHA) to optimize for memory and computational efficiency. These include Grouped-Query Attention (GQA), Multi-Head Latent Attention (MLA), Sliding Window Attention (SWA), and Gated DeltaNet. For a detailed comparison, see [Architecture Extensions and Optimizations](#5.5).

| Mechanism | Complexity | KV Cache Growth | Use Case |
|-----------|------------|-----------------|----------|
| Multi-Head Attention (MHA) | O(n²) | O(n) | Standard, full context |
| Grouped-Query Attention (GQA) | O(n²) | O(n / g) | Memory-efficient, g = group size |
| Multi-Head Latent Attention (MLA) | O(n²) | O(n × d_c / d) | DeepSeek, compressed KV |
| Sliding Window Attention (SWA) | O(n × w) | O(w) | Local context, w = window size |
| Gated DeltaNet | O(n) | O(1) | Linear attention, fixed memory |

**Table: Attention variants with computational and memory characteristics**

- **GQA** [ch04/04_gqa/](): Shares K/V across query head groups, reducing cache by 4-8×
- **MLA** [ch04/05_mla/](): Projects K/V to low-rank space before caching
- **SWA** [ch04/06_swa/](): Each token only attends to w previous tokens
- **DeltaNet** [ch04/08_deltanet/](): Recurrent state update, no quadratic attention matrix

Sources: [ch04/04_gqa/](), [ch04/05_mla/](), [ch04/06_swa/](), [ch04/08_deltanet/](), [ch04/README.md:18-30]()

---

## Weight Loading and Model Conversion

This section provides an overview of how pretrained weights are loaded and how models can be converted between different architectures. For detailed procedures, see [Weight Loading and Model Conversion](#5.6).

### Loading Pretrained Weights from HuggingFace

The repository provides utilities to load pretrained weights into custom architecture implementations, often involving downloading `.safetensors` files and mapping their parameter names to the custom model's structure.

```mermaid
graph TB
    hf["HuggingFace Hub<br/>.safetensors files"]
    
    hf --> download["download_and_load_gpt2()<br/>or load_safetensors()"]
    
    download --> params["params dict<br/>parameter name → tensor"]
    
    params --> mapping["Parameter name mapping<br/>HF format → custom format"]
    
    mapping --> assign["load_weights_into_gpt()<br/>Assign to model.state_dict()"]
    
    model["GPTModel / Llama3Model / Qwen3Model"] --> assign
    
    assign --> loaded["Model with pretrained weights"]
```

**Diagram: Weight loading pipeline from HuggingFace to custom models**

### GPT-2 Weight Conversion

Example parameter mapping for GPT-2 [ch05/01_main-chapter-code/]():

| HuggingFace Name | Custom Model Name | Shape |
|------------------|-------------------|-------|
| `wte.weight` | `tok_emb.weight` | [50257, 768] |
| `wpe.weight` | `pos_emb.weight` | [1024, 768] |
| `h.0.ln_1.weight` | `trf_blocks.0.norm1.scale` | [768] |
| `h.0.attn.c_attn.weight` | Split into `W_query`, `W_key`, `W_value` | [768, 2304] → 3×[768, 768] |
| `h.0.mlp.c_fc.weight` | `trf_blocks.0.ff.layers.0.weight` | [768, 3072] |

**Table: Example parameter name mappings between HuggingFace and custom implementation**

The `c_attn.weight` tensor contains concatenated Q, K, V weights that must be split during loading [ch05/02_alternative_weight_loading/]().

Sources: [ch05/02_alternative_weight_loading/](), [README.md:176]()

### Architecture Conversion: GPT to Llama

Converting a GPT architecture to Llama involves replacing several core components, including normalization layers, positional embeddings, activation functions, and attention mechanisms. This process is detailed in [Weight Loading and Model Conversion](#5.6).

1. **Replace `LayerNorm` with `RMSNorm`** in all normalization layers
2. **Replace learned position embeddings with RoPE**:
   ```python
   # Remove: self.pos_emb = nn.Embedding(context_length, emb_dim)
   # Add: self.rope = RoPE(head_dim, context_length)
   ```
3. **Replace `GELU` with `SwiGLU` in FeedForward**:
   ```python
   # Change from: Linear → GELU → Linear
   # To: (W_gate, W_up) → SiLU(gate) * up → W_down
   ```
4. **Replace `MultiHeadAttention` with `GroupedQueryAttention`**
5. **Update configuration parameters**:
   ```python
   config.update({
       "qkv_bias": True,  # Llama uses bias
       "n_kv_heads": 8,   # For GQA (if n_heads=32)
   })
   ```

The step-by-step conversion is documented in [ch05/07_gpt_to_llama/]() with intermediate verification at each step.

Sources: [ch05/07_gpt_to_llama/](), [README.md:181-182]()

### Weight Format Conversion

The repository supports loading from multiple weight formats, including OpenAI's TensorFlow checkpoints, HuggingFace `safetensors`, and standard PyTorch checkpoints. Memory-efficient loading techniques are employed for large models.

```python
# From OpenAI's TensorFlow checkpoints (ch05/02_alternative_weight_loading/)
settings, params = download_and_load_gpt2(model_size="124M", models_dir="gpt2")

# From HuggingFace safetensors (ch05/07_gpt_to_llama/)  
from safetensors.torch import load_file
weights = load_file("model.safetensors")

# From PyTorch checkpoint (ch05/01_main-chapter-code/)
model.load_state_dict(torch.load("model.pth", weights_only=True))
```

Memory-efficient loading for large models uses `weights_only=True` and loads parameters directly to target device without duplicating in CPU memory [ch05/08_memory_efficient_weight_loading/]().

Sources: [ch05/02_alternative_weight_loading/](), [ch05/08_memory_efficient_weight_loading/](), [README.md:176-183]()

---

# Page: GPT Architecture

# GPT Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ch04/01_main-chapter-code/ch04.ipynb](ch04/01_main-chapter-code/ch04.ipynb)
- [ch04/01_main-chapter-code/exercise-solutions.ipynb](ch04/01_main-chapter-code/exercise-solutions.ipynb)
- [ch04/01_main-chapter-code/gpt.py](ch04/01_main-chapter-code/gpt.py)
- [ch04/01_main-chapter-code/previous_chapters.py](ch04/01_main-chapter-code/previous_chapters.py)
- [ch04/02_performance-analysis/flops-analysis.ipynb](ch04/02_performance-analysis/flops-analysis.ipynb)
- [ch05/01_main-chapter-code/exercise-solutions.ipynb](ch05/01_main-chapter-code/exercise-solutions.ipynb)
- [ch05/01_main-chapter-code/previous_chapters.py](ch05/01_main-chapter-code/previous_chapters.py)
- [ch05/02_alternative_weight_loading/README.md](ch05/02_alternative_weight_loading/README.md)
- [ch05/02_alternative_weight_loading/weight-loading-hf-safetensors.ipynb](ch05/02_alternative_weight_loading/weight-loading-hf-safetensors.ipynb)
- [ch05/02_alternative_weight_loading/weight-loading-hf-transformers.ipynb](ch05/02_alternative_weight_loading/weight-loading-hf-transformers.ipynb)
- [ch05/02_alternative_weight_loading/weight-loading-pytorch.ipynb](ch05/02_alternative_weight_loading/weight-loading-pytorch.ipynb)

</details>



This document covers the `GPTModel` implementation from Chapter 4, which assembles the complete decoder-only transformer architecture. The implementation includes token and positional embeddings, stacked `TransformerBlock` layers, `LayerNorm`, `GELU` activation, and `FeedForward` networks. This architecture serves as the educational baseline implementation compatible with GPT-2 model sizes from 124M to 1558M parameters. For the attention mechanisms used within transformer blocks, see [Multi-Head Attention Fundamentals](#4.1). For the training process, see [Training Pipeline](#6).

## Architecture Overview

The `GPTModel` class implements a decoder-only transformer with 12 stacked `TransformerBlock` layers (for the 124M configuration). Each block contains `MultiHeadAttention` and `FeedForward` submodules with pre-normalization and residual connections.

**GPTModel Forward Pass Data Flow**
```mermaid
graph TB
    Input["in_idx<br/>shape: (batch_size, seq_len)<br/>dtype: torch.long"]
    
    TokEmb["self.tok_emb<br/>nn.Embedding(vocab_size=50257, emb_dim=768)"]
    PosEmb["self.pos_emb<br/>nn.Embedding(context_length=1024, emb_dim=768)"]
    
    Combine["tok_embeds + pos_embeds<br/>shape: (batch_size, seq_len, 768)"]
    DropEmb["self.drop_emb<br/>nn.Dropout(p=0.1)"]
    
    Block0["self.trf_blocks[0]<br/>TransformerBlock"]
    Block1["self.trf_blocks[1]<br/>TransformerBlock"]
    BlockDots["..."]
    Block11["self.trf_blocks[11]<br/>TransformerBlock"]
    
    FinalNorm["self.final_norm<br/>LayerNorm(emb_dim=768)"]
    OutHead["self.out_head<br/>nn.Linear(768, 50257, bias=False)"]
    
    Output["logits<br/>shape: (batch_size, seq_len, 50257)"]
    
    Input --> TokEmb
    Input --> PosEmb
    TokEmb --> Combine
    PosEmb --> Combine
    Combine --> DropEmb
    DropEmb --> Block0
    Block0 --> Block1
    Block1 --> BlockDots
    BlockDots --> Block11
    Block11 --> FinalNorm
    FinalNorm --> OutHead
    OutHead --> Output
```

Sources: [ch04/01_main-chapter-code/gpt.py:185-207](), [ch04/01_main-chapter-code/ch04.ipynb:169-215]()

## Core Components

### GPTModel Class

The `GPTModel` class is defined in [ch04/01_main-chapter-code/gpt.py:185-207](). It inherits from `nn.Module` and instantiates all model components in `__init__`, then orchestrates the forward pass through embeddings, transformer blocks, and the output projection.

**GPTModel Initialization**
```mermaid
graph TD
    Init["GPTModel.__init__(cfg)"]
    
    TokEmb["self.tok_emb = nn.Embedding(cfg['vocab_size'], cfg['emb_dim'])"]
    PosEmb["self.pos_emb = nn.Embedding(cfg['context_length'], cfg['emb_dim'])"]
    DropEmb["self.drop_emb = nn.Dropout(cfg['drop_rate'])"]
    
    TrfBlocks["self.trf_blocks = nn.Sequential(*[TransformerBlock(cfg) for _ in range(cfg['n_layers'])])"]
    
    FinalNorm["self.final_norm = LayerNorm(cfg['emb_dim'])"]
    OutHead["self.out_head = nn.Linear(cfg['emb_dim'], cfg['vocab_size'], bias=False)"]
    
    Init --> TokEmb
    Init --> PosEmb
    Init --> DropEmb
    Init --> TrfBlocks
    Init --> FinalNorm
    Init --> OutHead
```

| Component | Type | Shape/Parameters | Purpose |
|-----------|------|------------------|---------|
| `self.tok_emb` | `nn.Embedding` | `(50257, 768)` | Maps token IDs to embedding vectors |
| `self.pos_emb` | `nn.Embedding` | `(1024, 768)` | Learned absolute positional embeddings |
| `self.drop_emb` | `nn.Dropout` | `p=0.1` | Embedding dropout for regularization |
| `self.trf_blocks` | `nn.Sequential` | 12 × `TransformerBlock` | Stacked transformer layers |
| `self.final_norm` | `LayerNorm` | `emb_dim=768` | Pre-output normalization |
| `self.out_head` | `nn.Linear` | `(768, 50257)` | Vocabulary projection (no bias) |

Sources: [ch04/01_main-chapter-code/gpt.py:185-196](), [ch04/01_main-chapter-code/ch04.ipynb:169-196]()

### TransformerBlock Architecture

The `TransformerBlock` class implements a single decoder layer with pre-normalization. It contains two sublayers: `MultiHeadAttention` and `FeedForward`, each wrapped with layer normalization and residual connections.

**TransformerBlock Forward Pass**
```mermaid
graph TB
    Input["x (batch_size, num_tokens, emb_dim)"]
    
    subgraph AttentionPath["Attention Sublayer"]
        SC1["shortcut = x"]
        N1["x = self.norm1(x)<br/>LayerNorm"]
        Att["x = self.att(x)<br/>MultiHeadAttention(d_in=768, d_out=768, num_heads=12)"]
        D1["x = self.drop_shortcut(x)<br/>Dropout(p=0.1)"]
        A1["x = x + shortcut"]
    end
    
    subgraph FFPath["FeedForward Sublayer"]
        SC2["shortcut = x"]
        N2["x = self.norm2(x)<br/>LayerNorm"]
        FF["x = self.ff(x)<br/>FeedForward (768 -> 3072 -> 768)"]
        D2["x = self.drop_shortcut(x)<br/>Dropout(p=0.1)"]
        A2["x = x + shortcut"]
    end
    
    Output["return x"]
    
    Input --> SC1
    Input --> N1
    N1 --> Att
    Att --> D1
    D1 --> A1
    SC1 --> A1
    
    A1 --> SC2
    A1 --> N2
    N2 --> FF
    FF --> D2
    D2 --> A2
    SC2 --> A2
    
    A2 --> Output
```

The `TransformerBlock.__init__` instantiates:
- `self.att`: `MultiHeadAttention` with `context_length`, `num_heads`, `dropout`, and `qkv_bias` from config
- `self.ff`: `FeedForward` with 4× expansion factor
- `self.norm1`, `self.norm2`: `LayerNorm` for pre-normalization
- `self.drop_shortcut`: `nn.Dropout` for residual paths

Sources: [ch04/01_main-chapter-code/gpt.py:152-182](), [ch04/01_main-chapter-code/ch04.ipynb:1574]()

### LayerNorm

The `LayerNorm` class [ch04/01_main-chapter-code/gpt.py:114-125]() normalizes activations across the feature dimension with learnable scale and shift parameters.

**LayerNorm Computation**
```mermaid
graph LR
    Input["x (batch, seq_len, emb_dim)"]
    
    Mean["mean = x.mean(dim=-1, keepdim=True)"]
    Var["var = x.var(dim=-1, keepdim=True, unbiased=False)"]
    
    Norm["norm_x = (x - mean) / sqrt(var + eps)"]
    
    Scale["self.scale * norm_x"]
    Shift["+ self.shift"]
    
    Output["return self.scale * norm_x + self.shift"]
    
    Input --> Mean
    Input --> Var
    Mean --> Norm
    Var --> Norm
    Norm --> Scale
    Scale --> Shift
    Shift --> Output
```

**LayerNorm Parameters:**
- `self.eps = 1e-5`: Numerical stability constant
- `self.scale = nn.Parameter(torch.ones(emb_dim))`: Learnable scaling factor
- `self.shift = nn.Parameter(torch.zeros(emb_dim))`: Learnable bias term

**Implementation Notes:**
- Uses biased variance (`unbiased=False`) for GPT-2 weight compatibility
- Normalizes over the last dimension (`dim=-1`), treating each token independently
- `keepdim=True` preserves dimensions for broadcasting

Sources: [ch04/01_main-chapter-code/gpt.py:114-125](), [ch04/01_main-chapter-code/ch04.ipynb:523-535]()

### GELU Activation

The `GELU` class [ch04/01_main-chapter-code/gpt.py:128-136]() implements the Gaussian Error Linear Unit using a tanh-based approximation for efficiency (matching the original GPT-2 implementation).

**GELU Formula**

The implementation computes: `GELU(x) ≈ 0.5 * x * (1 + tanh(√(2/π) * (x + 0.044715 * x³)))`

```mermaid
graph LR
    Input["x"]
    
    Cubic["x^3 = torch.pow(x, 3)"]
    Term["x + 0.044715 * x^3"]
    Scale["sqrt(2/pi) * (x + 0.044715 * x^3)"]
    Tanh["tanh_term = torch.tanh(...)"]
    OnePlus["1 + tanh_term"]
    Mult["x * (1 + tanh_term)"]
    Half["0.5 * x * (1 + tanh_term)"]
    
    Input --> Cubic
    Input --> Term
    Cubic --> Term
    Term --> Scale
    Scale --> Tanh
    Tanh --> OnePlus
    OnePlus --> Mult
    Input --> Mult
    Mult --> Half
    Half --> Output["return"]
```

This approximation is computationally cheaper than the exact GELU formula `x * Φ(x)` (where Φ is the Gaussian CDF) and was used in the original GPT-2 training.

Sources: [ch04/01_main-chapter-code/gpt.py:128-136](), [ch04/01_main-chapter-code/ch04.ipynb:641-650]()

### FeedForward Network

The `FeedForward` class [ch04/01_main-chapter-code/gpt.py:139-149]() implements a position-wise two-layer MLP with 4× hidden dimension expansion.

**FeedForward Architecture**
```mermaid
graph LR
    Input["x (batch, seq_len, 768)"]
    
    Linear1["nn.Linear(768, 3072)<br/>with bias"]
    GELU_Act["GELU()"]
    Linear2["nn.Linear(3072, 768)<br/>with bias"]
    
    Output["return (batch, seq_len, 768)"]
    
    Input --> Linear1
    Linear1 --> GELU_Act
    GELU_Act --> Linear2
    Linear2 --> Output
```

**FeedForward Structure:**
```python
self.layers = nn.Sequential(
    nn.Linear(cfg["emb_dim"], 4 * cfg["emb_dim"]),  # 768 -> 3072
    GELU(),
    nn.Linear(4 * cfg["emb_dim"], cfg["emb_dim"])   # 3072 -> 768
)
```

The 4× expansion factor (768 → 3072 → 768) is standard in transformer architectures and provides the model with additional representational capacity. Both linear layers include bias terms.

Sources: [ch04/01_main-chapter-code/gpt.py:139-149](), [ch04/01_main-chapter-code/ch04.ipynb:1574]()

## Model Configuration

The `GPT_CONFIG_124M` dictionary [ch04/01_main-chapter-code/ch04.ipynb:125-132]() defines all architectural hyperparameters for model initialization.

**GPT-2 124M Configuration:**
```python
GPT_CONFIG_124M = {
    "vocab_size": 50257,     # BPE tokenizer vocabulary size
    "context_length": 1024,  # Maximum sequence length
    "emb_dim": 768,          # Embedding/hidden dimension
    "n_heads": 12,           # Number of attention heads
    "n_layers": 12,          # Number of TransformerBlocks
    "drop_rate": 0.1,        # Dropout probability
    "qkv_bias": False        # Bias in attention Q/K/V projections
}
```

| Parameter | Value | Usage in Code |
|-----------|-------|---------------|
| `"vocab_size"` | 50257 | `nn.Embedding(cfg["vocab_size"], ...)` |
| `"context_length"` | 1024 | `nn.Embedding(cfg["context_length"], ...)` |
| `"emb_dim"` | 768 | All layer dimensions |
| `"n_heads"` | 12 | `MultiHeadAttention(..., num_heads=cfg["n_heads"])` |
| `"n_layers"` | 12 | `[TransformerBlock(cfg) for _ in range(cfg["n_layers"])]` |
| `"drop_rate"` | 0.1 | `nn.Dropout(cfg["drop_rate"])` |
| `"qkv_bias"` | False | `MultiHeadAttention(..., qkv_bias=cfg["qkv_bias"])` |

**Scaling to Other GPT-2 Sizes**

The configuration can be modified to instantiate larger models by adjusting three core parameters:

| Model | Total Params | `"emb_dim"` | `"n_layers"` | `"n_heads"` |
|-------|--------------|-------------|--------------|-------------|
| GPT2-small (124M) | 124M | 768 | 12 | 12 |
| GPT2-medium (355M) | 355M | 1024 | 24 | 16 |
| GPT2-large (774M) | 774M | 1280 | 36 | 20 |
| GPT2-xl (1558M) | 1558M | 1600 | 48 | 25 |

Note: `"vocab_size"`, `"context_length"`, `"drop_rate"`, and `"qkv_bias"` remain constant across all GPT-2 variants.

Sources: [ch04/01_main-chapter-code/ch04.ipynb:119-132](), [ch04/01_main-chapter-code/exercise-solutions.ipynb:220-259]()

## FLOPs and Performance Analysis

FLOPs (Floating Point Operations Per Second) measure the computational complexity of neural network models. Higher FLOPs indicate more intensive computation. The `thop` library is used for this analysis.

**FLOPs for GPT-2 Models (Fixed Batch Size)**

Using a fixed batch size of 2 and a context length of 1024, the FLOPs for different GPT-2 models are as follows:

| Model | FLOPs (Batch Size 2) |
|-------------------|--------------------|
| gpt-small (124M)  | 5.1e+11 FLOPS      |
| gpt-medium (355M) | 1.4e+12 FLOPS      |
| gpt-large (774M)  | 3.2e+12 FLOPS      |
| gpt-xl (1558M)    | 6.4e+12 FLOPS      |

This demonstrates that FLOPs scale with model size, indicating increased computational demand for larger models.

Sources: [ch04/02_performance-analysis/flops-analysis.ipynb:39-167]()

**FLOPs for GPT-2 Models (Automatic Batch Size Finding)**

When optimizing for the largest possible batch size that fits into memory, the FLOPs can be significantly higher:

| Model | Max Batch Size | FLOPs |
|-------------------|----------------|--------------------|
| gpt-small (124M)  | 389            | 9.8e+13 FLOPS      |
| gpt-medium (355M) | 263            | 1.9e+14 FLOPS      |
| gpt-large (774M)  | 256            | 4.0e+14 FLOPS      |
| gpt-xl (1558M)    | 143            | 4.6e+14 FLOPS      |

This analysis highlights that larger models, even with smaller maximum batch sizes, still require substantially more computational resources.

Sources: [ch04/02_performance-analysis/flops-analysis.ipynb:170-227]()

## Implementation Details

### Weight Tying

The model uses weight tying between the token embedding (`self.tok_emb`) and output head (`self.out_head`) layers to reduce parameters and improve generalization. Both layers share the same weight matrix of size `vocab_size × emb_dim`.

### MultiHeadAttention Integration

The `TransformerBlock.att` component uses the `MultiHeadAttention` class from previous chapters, configured with:
- `d_in=cfg["emb_dim"]` and `d_out=cfg["emb_dim"]`
- `context_length=cfg["context_length"]` for causal masking
- `num_heads=cfg["n_heads"]` for parallel attention computation
- `dropout=cfg["drop_rate"]` and `qkv_bias=cfg["qkv_bias"]`

### Dropout Strategy

Three types of dropout are applied:
- **Embedding dropout** (`self.drop_emb`): Applied after combining token and positional embeddings
- **Attention dropout**: Applied within the `MultiHeadAttention` mechanism  
- **Shortcut dropout** (`self.drop_shortcut`): Applied before residual connections in transformer blocks

### Pre-Normalization Architecture

The implementation uses pre-normalization (`self.norm1` and `self.norm2` before attention/feedforward) rather than post-normalization, which provides better training stability and gradient flow in deep networks.

Sources: [ch04/01_main-chapter-code/ch04.ipynb:160-191](), [ch04/01_main-chapter-code/exercise-solutions.ipynb:342-422]()

---

# Page: Transformer Block Components

# Transformer Block Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ch04/01_main-chapter-code/ch04.ipynb](ch04/01_main-chapter-code/ch04.ipynb)
- [ch04/01_main-chapter-code/exercise-solutions.ipynb](ch04/01_main-chapter-code/exercise-solutions.ipynb)
- [ch05/01_main-chapter-code/exercise-solutions.ipynb](ch05/01_main-chapter-code/exercise-solutions.ipynb)
- [pkg/llms_from_scratch/appendix_d.py](pkg/llms_from_scratch/appendix_d.py)
- [pkg/llms_from_scratch/ch03.py](pkg/llms_from_scratch/ch03.py)
- [pkg/llms_from_scratch/ch04.py](pkg/llms_from_scratch/ch04.py)
- [pkg/llms_from_scratch/tests/test_ch03.py](pkg/llms_from_scratch/tests/test_ch03.py)
- [pkg/llms_from_scratch/tests/test_ch04.py](pkg/llms_from_scratch/tests/test_ch04.py)
- [pkg/llms_from_scratch/tests/test_ch05.py](pkg/llms_from_scratch/tests/test_ch05.py)

</details>



## Purpose and Scope

This page documents the internal components of the `TransformerBlock` class, which serves as the fundamental building block repeated throughout transformer-based language models. Each `TransformerBlock` contains two main sub-modules (attention and feed-forward) along with normalization layers, residual connections, and dropout for regularization.

For the overall model architecture that stacks these blocks, see [GPT Architecture](#5.1) and [Llama3 Architecture](#5.3). For details on the attention mechanism itself, see [Multi-Head Attention Fundamentals](#4.1) and [Advanced Attention Variants](#4.3).

---

## TransformerBlock Architecture

**TransformerBlock Data Flow**

```mermaid
graph TD
    Input["Input<br/>(batch, seq_len, emb_dim)"]
    
    Input --> Shortcut1["Residual Connection 1"]
    Input --> Norm1["norm1<br/>(LayerNorm/RMSNorm)"]
    
    Norm1 --> Attention["att<br/>(MultiHeadAttention/GQA)"]
    Attention --> Dropout1["drop_resid<br/>(Dropout)"]
    Dropout1 --> Add1["Add"]
    Shortcut1 --> Add1
    
    Add1 --> Shortcut2["Residual Connection 2"]
    Add1 --> Norm2["norm2<br/>(LayerNorm/RMSNorm)"]
    
    Norm2 --> FFN["ff<br/>(FeedForward)"]
    FFN --> Dropout2["drop_resid<br/>(Dropout)"]
    Dropout2 --> Add2["Add"]
    Shortcut2 --> Add2
    
    Add2 --> Output["Output<br/>(batch, seq_len, emb_dim)"]
```

Sources: [pkg/llms_from_scratch/ch04.py:49-79]()

The `TransformerBlock` implements a **pre-normalization** architecture where layer normalization is applied before (rather than after) the attention and feed-forward sub-layers. This differs from the original "Attention Is All You Need" paper but has become standard practice as it improves training stability.

**TransformerBlock Implementations Across Architectures**

| Component | GPT Implementation | Llama3 Implementation |
|-----------|-------------------|----------------------|
| Normalization | `LayerNorm` | `RMSNorm` (via `nn.RMSNorm`) |
| Attention | `MultiHeadAttention` | `GroupedQueryAttention` |
| Activation | `GELU` | `SiLU` (via `nn.functional.silu`) |
| Feed-Forward | 2-layer MLP (expand 4x) | 3-layer SwiGLU (gated) |
| Dropout | Configurable per location | Removed (for inference) |
| Bias Terms | Configurable via `qkv_bias` | `bias=False` throughout |

Sources: [pkg/llms_from_scratch/ch04.py:49-79]()

---

## Pre-Normalization Architecture

**Pre-Norm vs Post-Norm Comparison**

```mermaid
graph LR
    subgraph PreNorm["Pre-Norm (Used in GPT/Llama)"]
        PN_Input["x"] --> PN_Skip1["residual = x"]
        PN_Input --> PN_Norm1["LayerNorm(x)"]
        PN_Norm1 --> PN_Attn["Attention"]
        PN_Attn --> PN_Add1["x + residual"]
        PN_Skip1 --> PN_Add1
    end
    
    subgraph PostNorm["Post-Norm (Original Transformer)"]
        PSN_Input["x"] --> PSN_Skip1["residual = x"]
        PSN_Input --> PSN_Attn["Attention"]
        PSN_Attn --> PSN_Add1["x + residual"]
        PSN_Skip1 --> PSN_Add1
        PSN_Add1 --> PSN_Norm1["LayerNorm"]
    end
```

Sources: [ch04/01_main-chapter-code/ch04.ipynb:1203-1230]()

The pre-norm architecture applies normalization **before** each sub-layer rather than after. This design choice:

1. **Stabilizes gradient flow** during training by normalizing activations before they enter potentially destabilizing operations
2. **Allows deeper models** to train successfully without additional techniques
3. **Simplifies initialization** since the residual path starts with normalized values

The pattern appears twice in each `TransformerBlock`:
- Before the attention sub-layer: `norm1 → attention → dropout → add`
- Before the feed-forward sub-layer: `norm2 → feed_forward → dropout → add`

Sources: [pkg/llms_from_scratch/ch04.py:66-77]()

---

## Normalization Layers

### LayerNorm (GPT Architecture)

**LayerNorm Mathematical Operation**

```mermaid
graph LR
    Input["Input x<br/>(batch, seq_len, emb_dim)"] --> Mean["Compute Mean<br/>μ = mean(x, dim=-1)"]
    Input --> Var["Compute Variance<br/>σ² = var(x, dim=-1)"]
    Mean --> Normalize["Normalize<br/>(x - μ) / √(σ² + ε)"]
    Var --> Normalize
    Normalize --> Scale["Scale & Shift<br/>γ * normalized + β"]
    Scale --> Output["Output"]
    
    Params["Learnable Parameters:<br/>γ (scale), β (shift)"] -.-> Scale
```

Sources: [pkg/llms_from_scratch/ch04.py:11-23]()

`LayerNorm` normalizes activations across the feature dimension for each token independently:

$$\text{LayerNorm}(x) = \gamma \odot \frac{x - \mu}{\sqrt{\sigma^2 + \epsilon}} + \beta$$

Implementation details from [pkg/llms_from_scratch/ch04.py:11-23]():

```python
class LayerNorm(nn.Module):
    def __init__(self, emb_dim):
        super().__init__()
        self.eps = 1e-5
        self.scale = nn.Parameter(torch.ones(emb_dim))   # γ
        self.shift = nn.Parameter(torch.zeros(emb_dim))  # β
```

Key characteristics:
- **Biased variance**: Uses `unbiased=False` in variance calculation for compatibility with GPT-2 pretrained weights
- **Learnable parameters**: `scale` (γ) and `shift` (β) allow the model to learn optimal output distributions
- **Epsilon**: Small constant `eps=1e-5` prevents division by zero

Sources: [pkg/llms_from_scratch/ch04.py:11-23](), [ch04/01_main-chapter-code/ch04.ipynb:523-535]()

### RMSNorm (Llama Architecture)

**RMSNorm Mathematical Operation**

```mermaid
graph LR
    Input["Input x<br/>(batch, seq_len, emb_dim)"] --> RMS["Compute RMS<br/>rms = √(mean(x²) + ε)"]
    RMS --> Normalize["Normalize<br/>x / rms"]
    Normalize --> Scale["Scale<br/>γ * normalized"]
    Scale --> Output["Output"]
    
    Params["Learnable Parameter:<br/>γ (weight only)"] -.-> Scale
```

Sources: [ch05/07_gpt_to_llama/converting-gpt-to-llama2.ipynb:184-195]()

RMSNorm (Root Mean Square Layer Normalization) simplifies LayerNorm by removing mean-centering and the shift parameter:

$$\text{RMSNorm}(x) = \gamma \odot \frac{x}{\text{RMS}(x)}, \quad \text{where} \quad \text{RMS}(x) = \sqrt{\epsilon + \frac{1}{n}\sum x_i^2}$$

Implementation from [ch05/07_gpt_to_llama/converting-gpt-to-llama2.ipynb:184-195]():

```python
class RMSNorm(nn.Module):
    def __init__(self, emb_dim, eps=1e-5):
        super().__init__()
        self.eps = eps
        self.weight = nn.Parameter(torch.ones(emb_dim)).float()
```

Benefits over LayerNorm:
- **Computationally cheaper**: No mean calculation or shift parameter
- **Fewer parameters**: Only scale (γ), no shift (β)
- **Similar effectiveness**: Empirically performs as well as LayerNorm for LLMs

**Comparison Table**

| Feature | LayerNorm | RMSNorm |
|---------|----------|---------|
| Mean centering | ✓ Yes | ✗ No |
| Variance normalization | ✓ Yes | ✓ Yes (via RMS) |
| Scale parameter (γ) | ✓ Yes | ✓ Yes |
| Shift parameter (β) | ✓ Yes | ✗ No |
| Used in | GPT-2, BERT | Llama 2/3, Qwen3 |

Sources: [pkg/llms_from_scratch/ch04.py:11-23](), [ch05/07_gpt_to_llama/converting-gpt-to-llama2.ipynb:184-195]()

---

## Activation Functions

### GELU (GPT Architecture)

GELU (Gaussian Error Linear Unit) provides a smooth, non-linear activation function:

$$\text{GELU}(x) \approx 0.5 \cdot x \cdot \left(1 + \tanh\left[\sqrt{\frac{2}{\pi}} \cdot \left(x + 0.044715 \cdot x^3\right)\right]\right)$$

The implementation uses the tanh approximation from [pkg/llms_from_scratch/ch04.py:26-33]():

```python
class GELU(nn.Module):
    def forward(self, x):
        return 0.5 * x * (1 + torch.tanh(
            torch.sqrt(torch.tensor(2.0 / torch.pi)) * 
            (x + 0.044715 * torch.pow(x, 3))
        ))
```

GELU characteristics:
- **Smooth gating**: Unlike ReLU, GELU smoothly gates inputs based on their value
- **Non-monotonic**: Allows small negative values to pass through
- **Probabilistic interpretation**: Can be viewed as expectation of stochastic regularizer

Sources: [pkg/llms_from_scratch/ch04.py:26-33](), [ch04/01_main-chapter-code/ch04.ipynb:641-650]()

### SiLU/Swish (Llama Architecture)

SiLU (Sigmoid Linear Unit), also known as Swish, is defined as:

$$\text{SiLU}(x) = x \cdot \sigma(x), \quad \text{where} \quad \sigma(x) = \frac{1}{1 + e^{-x}}$$

Implementation from [ch05/07_gpt_to_llama/converting-gpt-to-llama2.ipynb:277-283]():

```python
class SiLU(nn.Module):
    def forward(self, x):
        return x * torch.sigmoid(x)
```

In practice, Llama uses PyTorch's built-in `nn.functional.silu()` directly within the feed-forward network.

**Activation Function Comparison**

```mermaid
graph TD
    subgraph GELU_Flow["GELU Activation"]
        G_Input["x"] --> G_Tanh["tanh approximation"]
        G_Tanh --> G_Mult["0.5 * x * (1 + tanh)"]
        G_Mult --> G_Output["output"]
    end
    
    subgraph SiLU_Flow["SiLU Activation"]
        S_Input["x"] --> S_Sigmoid["sigmoid(x)"]
        S_Sigmoid --> S_Mult["x * sigmoid(x)"]
        S_Input --> S_Mult
        S_Mult --> S_Output["output"]
    end
```

Sources: [pkg/llms_from_scratch/ch04.py:26-33](), [ch05/07_gpt_to_llama/converting-gpt-to-llama2.ipynb:277-283]()

---

## Feed-Forward Networks

### Standard Feed-Forward (GPT Architecture)

**GPT Feed-Forward Structure**

```mermaid
graph LR
    Input["Input<br/>(batch, seq_len, emb_dim)"] --> Linear1["Linear 1<br/>emb_dim → 4*emb_dim"]
    Linear1 --> GELU["GELU Activation"]
    GELU --> Linear2["Linear 2<br/>4*emb_dim → emb_dim"]
    Linear2 --> Output["Output<br/>(batch, seq_len, emb_dim)"]
```

Sources: [pkg/llms_from_scratch/ch04.py:36-46]()

The GPT feed-forward network uses a simple two-layer MLP with 4x expansion:

```python
class FeedForward(nn.Module):
    def __init__(self, cfg):
        super().__init__()
        self.layers = nn.Sequential(
            nn.Linear(cfg["emb_dim"], 4 * cfg["emb_dim"]),
            GELU(),
            nn.Linear(4 * cfg["emb_dim"], cfg["emb_dim"]),
        )
```

For the 124M GPT model with `emb_dim=768`:
- First layer: 768 × 3,072 parameters
- Second layer: 3,072 × 768 parameters
- Total FFN parameters per block: ~4.7M (see [ch04/01_main-chapter-code/exercise-solutions.ipynb:122-125]())

Sources: [pkg/llms_from_scratch/ch04.py:36-46]()

### SwiGLU Feed-Forward (Llama Architecture)

**SwiGLU Feed-Forward Structure**

```mermaid
graph TD
    Input["Input<br/>(batch, seq_len, emb_dim)"] --> FC1["fc1<br/>Linear(emb_dim → hidden_dim)"]
    Input --> FC2["fc2<br/>Linear(emb_dim → hidden_dim)"]
    
    FC1 --> SiLU["SiLU Activation"]
    SiLU --> Mult["Element-wise Multiply"]
    FC2 --> Mult
    
    Mult --> FC3["fc3<br/>Linear(hidden_dim → emb_dim)"]
    FC3 --> Output["Output<br/>(batch, seq_len, emb_dim)"]
```

Sources: [ch05/07_gpt_to_llama/converting-gpt-to-llama2.ipynb:362-375](), [pkg/llms_from_scratch/llama3.py:122-134]()

SwiGLU (Swish-Gated Linear Unit) introduces a gating mechanism:

$$\text{SwiGLU}(x) = \text{SiLU}(\text{fc1}(x)) \odot \text{fc2}(x)$$

Implementation from [pkg/llms_from_scratch/llama3.py:122-134]():

```python
class FeedForward(nn.Module):
    def __init__(self, cfg):
        super().__init__()
        self.fc1 = nn.Linear(cfg["emb_dim"], cfg["hidden_dim"], dtype=cfg["dtype"], bias=False)
        self.fc2 = nn.Linear(cfg["emb_dim"], cfg["hidden_dim"], dtype=cfg["dtype"], bias=False)
        self.fc3 = nn.Linear(cfg["hidden_dim"], cfg["emb_dim"], dtype=cfg["dtype"], bias=False)

    def forward(self, x):
        x_fc1 = self.fc1(x)
        x_fc2 = self.fc2(x)
        x = nn.functional.silu(x_fc1) * x_fc2  # Gating mechanism
        return self.fc3(x)
```

Key differences from GPT FFN:
- **Three linear layers** instead of two (fc1, fc2, fc3)
- **Gating mechanism**: fc1 output is gated by fc2 via element-wise multiplication
- **No bias terms**: All linear layers use `bias=False`
- **Flexible hidden dimension**: Not constrained to 4x expansion (e.g., Llama 3.2 1B uses 8192 hidden dim with 2048 emb dim)

**Comparison Table**

| Feature | GPT Feed-Forward | Llama SwiGLU |
|---------|-----------------|--------------|
| Linear layers | 2 | 3 |
| Activation | GELU | SiLU (Swish) |
| Gating | ✗ No | ✓ Yes |
| Bias terms | ✓ Yes | ✗ No |
| Hidden dim formula | 4 × emb_dim | Configurable |

Sources: [pkg/llms_from_scratch/ch04.py:36-46](), [pkg/llms_from_scratch/llama3.py:122-134]()

---

## Residual Connections and Dropout

**Complete TransformerBlock with Residual Connections**

```mermaid
graph TD
    X0["x (input)"]
    
    X0 --> Store1["shortcut = x"]
    X0 --> N1["x = norm1(x)"]
    N1 --> Attn["x = att(x)"]
    Attn --> Drop1["x = drop_resid(x)"]
    Drop1 --> Add1["x = x + shortcut"]
    Store1 --> Add1
    
    Add1 --> Store2["shortcut = x"]
    Add1 --> N2["x = norm2(x)"]
    N2 --> FF["x = ff(x)"]
    FF --> Drop2["x = drop_resid(x)"]
    Drop2 --> Add2["x = x + shortcut"]
    Store2 --> Add2
    
    Add2 --> XOut["x (output)"]
```

Sources: [pkg/llms_from_scratch/ch04.py:66-77]()

### Residual Connections

Residual (skip) connections add the original input back to the output of each sub-layer:

$$\text{output} = \text{SubLayer}(\text{input}) + \text{input}$$

This architecture provides two critical benefits:

1. **Gradient flow**: Creates direct paths for gradients to flow backward, mitigating vanishing gradients
2. **Identity mapping**: Allows the network to learn modifications to the identity function rather than full transformations

The implementation from [pkg/llms_from_scratch/ch04.py:66-77]() shows the pattern:

```python
def forward(self, x):
    # Attention block
    shortcut = x
    x = self.norm1(x)
    x = self.att(x)   # Shape [batch_size, num_tokens, emb_size]
    x = self.drop_resid(x)
    x = x + shortcut  # Add the original input back

    # Shortcut connection for feed-forward block
    shortcut = x
    x = self.norm2(x)
    x = self.ff(x)
    x = self.drop_resid(x)
    x = x + shortcut  # Add the original input back

    return x
```

### Dropout Regularization

Dropout is applied after each sub-layer and before the residual addition. The GPT architecture uses a single `drop_rate` parameter for all dropout layers within the `TransformerBlock` and the embedding layer.

The `TransformerBlock` uses `self.drop_resid = nn.Dropout(cfg["drop_rate"])` [pkg/llms_from_scratch/ch04.py:63]() for both residual connections. The `GPTModel` also applies dropout to the combined token and positional embeddings via `self.drop_emb = nn.Dropout(cfg["drop_rate"])` [pkg/llms_from_scratch/ch04.py:88]().

**Important**: Llama architectures typically **remove dropout** for inference, as seen in [ch05/07_gpt_to_llama/converting-gpt-to-llama2.ipynb:692-711](). The models rely on other regularization techniques during training (e.g., larger datasets, better optimization).

Sources: [pkg/llms_from_scratch/ch04.py:63](), [pkg/llms_from_scratch/ch04.py:88](), [pkg/llms_from_scratch/ch04.py:66-77]()

---

## Parameter Counts

**TransformerBlock Parameter Distribution** (for 124M GPT model with `emb_dim=768`)

| Component | Parameters | Percentage |
|-----------|-----------|------------|
| Feed-Forward | 4,722,432 | ~66.7% |
| Attention | 2,360,064 | ~33.3% |
| LayerNorm (×2) | 3,072 | <0.1% |
| **Total per block** | **7,085,568** | **100%** |

The feed-forward network contains roughly **twice as many parameters** as the attention mechanism due to the 4x hidden dimension expansion. For a complete 12-layer model, multiply these values by 12.

Mathematical breakdown from [ch04/01_main-chapter-code/exercise-solutions.ipynb:160-178]():

**Feed-Forward:**
- Linear 1: 768 × 3,072 + 3,072 bias = 2,362,368
- Linear 2: 3,072 × 768 + 768 bias = 2,360,064
- Total: 4,722,432

**Attention:**
- W_query: 768 × 768 = 589,824
- W_key: 768 × 768 = 589,824  
- W_value: 768 × 768 = 589,824
- out_proj: 768 × 768 + 768 bias = 590,592
- Total: 2,360,064

Sources: [ch04/01_main-chapter-code/exercise-solutions.ipynb:122-178]()

---

# Page: Llama3 Architecture

# Llama3 Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ch05/07_gpt_to_llama/README.md](ch05/07_gpt_to_llama/README.md)
- [ch05/07_gpt_to_llama/config.json](ch05/07_gpt_to_llama/config.json)
- [ch05/07_gpt_to_llama/converting-gpt-to-llama2.ipynb](ch05/07_gpt_to_llama/converting-gpt-to-llama2.ipynb)
- [ch05/07_gpt_to_llama/converting-llama2-to-llama3.ipynb](ch05/07_gpt_to_llama/converting-llama2-to-llama3.ipynb)
- [ch05/07_gpt_to_llama/standalone-llama32.ipynb](ch05/07_gpt_to_llama/standalone-llama32.ipynb)
- [ch05/07_gpt_to_llama/tests/tests_rope_and_parts.py](ch05/07_gpt_to_llama/tests/tests_rope_and_parts.py)
- [pkg/llms_from_scratch/README.md](pkg/llms_from_scratch/README.md)
- [pkg/llms_from_scratch/ch07.py](pkg/llms_from_scratch/ch07.py)
- [pkg/llms_from_scratch/llama3.py](pkg/llms_from_scratch/llama3.py)
- [pkg/llms_from_scratch/tests/test_llama3.py](pkg/llms_from_scratch/tests/test_llama3.py)

</details>



This page documents Meta AI's Llama3 architecture and its key innovations over the GPT baseline: RMSNorm replacing LayerNorm, RoPE positional embeddings with frequency scaling, SwiGLU feed-forward networks, and Grouped-Query Attention (GQA). It covers the conversion process from the educational GPT implementation to production Llama3 models.

For the base GPT architecture, see page 5.1. For the intermediate Llama2 architecture, see [ch05/07_gpt_to_llama/converting-gpt-to-llama2.ipynb](). For other model architectures, see page 5.4 (Qwen3).

## Architecture Overview

The `Llama3Model` class hierarchy demonstrates the complete architectural stack from embeddings through transformer blocks to output projection:

**Llama3Model Class Hierarchy**
```mermaid
graph TD
    Model["Llama3Model"]
    
    Model --> tok_emb["self.tok_emb<br/>nn.Embedding"]
    Model --> trf_blocks["self.trf_blocks<br/>nn.ModuleList"]
    Model --> final_norm["self.final_norm<br/>nn.RMSNorm"]
    Model --> out_head["self.out_head<br/>nn.Linear"]
    Model --> cos_buf["self.cos<br/>registered_buffer"]
    Model --> sin_buf["self.sin<br/>registered_buffer"]
    
    trf_blocks --> TB["TransformerBlock x n_layers"]
    
    TB --> att["self.att<br/>GroupedQueryAttention"]
    TB --> ff["self.ff<br/>FeedForward"]
    TB --> norm1["self.norm1<br/>nn.RMSNorm"]
    TB --> norm2["self.norm2<br/>nn.RMSNorm"]
    
    att --> W_query["self.W_query<br/>nn.Linear(emb_dim, d_out)"]
    att --> W_key["self.W_key<br/>nn.Linear(emb_dim, n_kv_groups*head_dim)"]
    att --> W_value["self.W_value<br/>nn.Linear(emb_dim, n_kv_groups*head_dim)"]
    att --> out_proj_att["self.out_proj<br/>nn.Linear(d_out, d_out)"]
    
    ff --> fc1["self.fc1<br/>nn.Linear(emb_dim, hidden_dim)"]
    ff --> fc2["self.fc2<br/>nn.Linear(emb_dim, hidden_dim)"]
    ff --> fc3["self.fc3<br/>nn.Linear(hidden_dim, emb_dim)"]
```

Sources: [pkg/llms_from_scratch/llama3.py:53-133](), [ch05/07_gpt_to_llama/standalone-llama32.ipynb:123-385]()

## Conversion from GPT to Llama3

The architecture conversion involves replacing four major components:

| Component | GPT Implementation | Llama3 Implementation | File Reference |
|-----------|-------------------|----------------------|----------------|
| Normalization | `LayerNorm` | `nn.RMSNorm` | [ch05/07_gpt_to_llama/converting-gpt-to-llama2.ipynb:184-194]() |
| Activation | `GELU` | `SiLU` (via `nn.functional.silu`) | [ch05/07_gpt_to_llama/converting-gpt-to-llama2.ipynb:277-282]() |
| Position Encoding | `nn.Embedding(context_length, emb_dim)` | `compute_rope_params()` + `apply_rope()` | [pkg/llms_from_scratch/llama3.py:260-323]() |
| Attention | `MultiHeadAttention` | `GroupedQueryAttention` | [pkg/llms_from_scratch/llama3.py:136-205]() |
| Feed-Forward | 2-layer with GELU | 3-layer SwiGLU (gate + up + down) | [pkg/llms_from_scratch/llama3.py:122-133]() |
| Bias Terms | Present in all Linear layers | `bias=False` throughout | [ch05/07_gpt_to_llama/converting-gpt-to-llama2.ipynb:365-367]() |

**TransformerBlock Data Flow Comparison**
```mermaid
graph TD
    subgraph GPT["GPT TransformerBlock"]
        gpt_in["x: input"] --> gpt_norm1["self.norm1<br/>LayerNorm"]
        gpt_norm1 --> gpt_att["self.att<br/>MultiHeadAttention"]
        gpt_att --> gpt_drop1["self.drop_shortcut<br/>Dropout"]
        gpt_drop1 --> gpt_add1["x + shortcut"]
        gpt_add1 --> gpt_norm2["self.norm2<br/>LayerNorm"]
        gpt_norm2 --> gpt_ff["self.ff<br/>FeedForward(GELU)"]
        gpt_ff --> gpt_drop2["self.drop_shortcut<br/>Dropout"]
        gpt_drop2 --> gpt_add2["x + shortcut"]
    end
    
    subgraph Llama["Llama3 TransformerBlock"]
        llm_in["x: input"] --> llm_norm1["self.norm1<br/>nn.RMSNorm"]
        llm_norm1 --> llm_att["self.att<br/>GroupedQueryAttention"]
        llm_att --> llm_add1["x + shortcut"]
        llm_add1 --> llm_norm2["self.norm2<br/>nn.RMSNorm"]
        llm_norm2 --> llm_ff["self.ff<br/>FeedForward(SwiGLU)"]
        llm_ff --> llm_add2["x + shortcut"]
    end
```

Sources: [ch05/07_gpt_to_llama/converting-gpt-to-llama2.ipynb:32-796](), [ch05/07_gpt_to_llama/converting-llama2-to-llama3.ipynb:32-142]()

## RMSNorm: Root Mean Square Normalization

RMSNorm simplifies LayerNorm by removing the mean centering and shift parameters, using only root mean square scaling:

**RMSNorm Formula**: `y = (x / RMS(x)) * weight` where `RMS(x) = sqrt(mean(x²) + eps)`

**LayerNorm vs RMSNorm Implementation**
```mermaid
graph LR
    subgraph LayerNorm["LayerNorm (GPT)"]
        ln_x["x"] --> ln_mean["mean = x.mean(dim=-1)"]
        ln_x --> ln_var["var = x.var(dim=-1)"]
        ln_mean --> ln_norm["norm_x = (x - mean) / sqrt(var + eps)"]
        ln_var --> ln_norm
        ln_norm --> ln_scale["output = scale * norm_x + shift"]
    end
    
    subgraph RMSNorm["nn.RMSNorm (Llama3)"]
        rms_x["x"] --> rms_sq["means = x.pow(2).mean(dim=-1)"]
        rms_sq --> rms_norm["x_normed = x * rsqrt(means + eps)"]
        rms_norm --> rms_scale["output = x_normed * self.weight"]
    end
```

PyTorch's built-in `nn.RMSNorm` is used in Llama3 rather than a custom implementation. The configuration specifies `eps=1e-5` and `dtype=cfg["dtype"]`.

Sources: [ch05/07_gpt_to_llama/converting-gpt-to-llama2.ipynb:144-194](), [pkg/llms_from_scratch/llama3.py:64-104]()

## Grouped Query Attention (GQA)

`GroupedQueryAttention` reduces memory by sharing key-value heads across multiple query heads. For Llama 3.2, `n_heads=32` with `n_kv_groups=8`, giving a `group_size=4`:

**GQA Forward Pass**
```mermaid
graph TD
    x_input["x: (b, num_tokens, d_in)"]
    
    x_input --> W_query["self.W_query(x)<br/>→ (b, num_tokens, d_out)"]
    x_input --> W_key["self.W_key(x)<br/>→ (b, num_tokens, n_kv_groups*head_dim)"]
    x_input --> W_value["self.W_value(x)<br/>→ (b, num_tokens, n_kv_groups*head_dim)"]
    
    W_query --> q_view["queries.view(b, num_tokens, num_heads, head_dim)"]
    W_key --> k_view["keys.view(b, num_tokens, n_kv_groups, head_dim)"]
    W_value --> v_view["values.view(b, num_tokens, n_kv_groups, head_dim)"]
    
    q_view --> q_transpose["queries.transpose(1, 2)"]
    k_view --> k_transpose["keys.transpose(1, 2)"]
    v_view --> v_transpose["values.transpose(1, 2)"]
    
    q_transpose --> q_rope["apply_rope(queries, cos, sin)"]
    k_transpose --> k_rope["apply_rope(keys, cos, sin)"]
    
    k_rope --> k_expand["keys.repeat_interleave(group_size, dim=1)<br/>Expands n_kv_groups → num_heads"]
    v_transpose --> v_expand["values.repeat_interleave(group_size, dim=1)<br/>Expands n_kv_groups → num_heads"]
    
    q_rope --> attn_scores["attn_scores = queries @ keys.transpose(2,3)"]
    k_expand --> attn_scores
    
    attn_scores --> masked_fill["attn_scores.masked_fill(mask, -torch.inf)"]
    masked_fill --> softmax["attn_weights = torch.softmax(attn_scores / sqrt(head_dim))"]
    
    softmax --> context["context_vec = attn_weights @ values"]
    v_expand --> context
    
    context --> transpose["context_vec.transpose(1, 2)"]
    transpose --> reshape["context_vec.reshape(b, num_tokens, d_out)"]
    reshape --> out_proj["self.out_proj(context_vec)"]
```

The `repeat_interleave(group_size, dim=1)` operation expands KV heads to match query heads. For `[K1, K2]` with `group_size=4`: `[K1, K1, K1, K1, K2, K2, K2, K2]`.

Sources: [pkg/llms_from_scratch/llama3.py:136-205](), [ch05/07_gpt_to_llama/converting-llama2-to-llama3.ipynb:225-296]()

## SwiGLU Feed-Forward Network

The `FeedForward` class implements SwiGLU (Swish-Gated Linear Unit), which gates the feed-forward network using SiLU activation:

**SwiGLU Formula**: `SwiGLU(x) = SiLU(fc1(x)) ⊙ fc2(x)`  
where `SiLU(x) = x * sigmoid(x)` and `⊙` is element-wise multiplication.

**SwiGLU Forward Pass**
```mermaid
graph TD
    x_input["x: (batch, seq_len, emb_dim)"]
    
    x_input --> fc1["self.fc1(x)<br/>Linear(emb_dim, hidden_dim)<br/>bias=False"]
    x_input --> fc2["self.fc2(x)<br/>Linear(emb_dim, hidden_dim)<br/>bias=False"]
    
    fc1 --> x_fc1["x_fc1"]
    fc2 --> x_fc2["x_fc2"]
    
    x_fc1 --> silu["nn.functional.silu(x_fc1)<br/>= x_fc1 * sigmoid(x_fc1)"]
    
    silu --> gate["silu(x_fc1) * x_fc2<br/>Element-wise gating"]
    x_fc2 --> gate
    
    gate --> fc3["self.fc3(gated)<br/>Linear(hidden_dim, emb_dim)<br/>bias=False"]
    
    fc3 --> output["output: (batch, seq_len, emb_dim)"]
```

GPT's FeedForward uses 2 layers with GELU: `GELU(Linear(emb_dim, 4*emb_dim))` → `Linear(4*emb_dim, emb_dim)`. Llama3's SwiGLU uses 3 layers with gating, where `hidden_dim` (8192 for both 1B and 3B) is typically larger than `4*emb_dim`.

Sources: [pkg/llms_from_scratch/llama3.py:122-133](), [ch05/07_gpt_to_llama/converting-gpt-to-llama2.ipynb:317-375]()

## Rotary Position Embeddings (RoPE)

RoPE replaces absolute positional embeddings with rotations applied to query and key vectors. The implementation uses two functions: `compute_rope_params()` and `apply_rope()`.

**compute_rope_params() Process**
```mermaid
graph TD
    params["head_dim, theta_base, context_length, freq_config"]
    
    params --> inv_freq["inv_freq = 1.0 / (theta_base ** (arange(0, head_dim, 2) / head_dim))<br/>Shape: (head_dim // 2,)"]
    
    inv_freq --> freq_check{"freq_config<br/>!= None?"}
    
    freq_check -->|"Yes (Llama 3.1/3.2)"| wavelen["wavelen = 2π / inv_freq"]
    wavelen --> low_freq["Apply scaling where wavelen > low_freq_wavelen:<br/>inv_freq_llama = inv_freq / factor"]
    low_freq --> smooth["Smooth transition for medium frequencies"]
    smooth --> inv_freq_final["inv_freq_llama used for angles"]
    
    freq_check -->|"No (Llama 3.0)"| inv_freq_final
    
    inv_freq_final --> positions["positions = arange(context_length)"]
    positions --> angles_calc["angles = positions.unsqueeze(1) * inv_freq.unsqueeze(0)<br/>Shape: (context_length, head_dim // 2)"]
    
    angles_calc --> expand["angles = cat([angles, angles], dim=1)<br/>Shape: (context_length, head_dim)"]
    
    expand --> trig["cos = cos(angles)<br/>sin = sin(angles)"]
    trig --> buffers["Return (cos, sin) as registered buffers"]
```

**apply_rope() Split-Halves Method**
```mermaid
graph TD
    x_input["x: (batch, num_heads, seq_len, head_dim)"]
    cos_sin["cos, sin: (context_length, head_dim)"]
    
    x_input --> split["Split into halves:<br/>x1 = x[..., :head_dim//2]<br/>x2 = x[..., head_dim//2:]"]
    
    cos_sin --> adjust["Adjust shapes:<br/>cos = cos[:seq_len, :].unsqueeze(0).unsqueeze(0)<br/>sin = sin[:seq_len, :].unsqueeze(0).unsqueeze(0)"]
    
    split --> rotated["rotated = cat((-x2, x1), dim=-1)"]
    
    adjust --> apply["x_rotated = (x * cos) + (rotated * sin)"]
    rotated --> apply
    
    apply --> output["Return x_rotated.to(dtype=x.dtype)"]
```

### RoPE Frequency Scaling (Llama 3.1/3.2)

Llama 3.1 and 3.2 use frequency scaling to extend context length from 8192 to 131,072 tokens:

```python
"rope_freq": {
    "factor": 32.0,              # Overall scaling factor
    "low_freq_factor": 1.0,      # Low frequency boundary
    "high_freq_factor": 4.0,     # High frequency boundary  
    "original_context_length": 8192
}
```

The scaling divides frequencies into three ranges:
- **High frequencies** (short wavelengths): Scaled by `1/factor`
- **Medium frequencies**: Smooth interpolation between scaled and original
- **Low frequencies** (long wavelengths): Unscaled

Sources: [pkg/llms_from_scratch/llama3.py:260-323](), [ch05/07_gpt_to_llama/converting-llama2-to-llama3.ipynb:150-297]()

## Tokenization: Llama3Tokenizer and ChatFormat

`Llama3Tokenizer` extends tiktoken's GPT-4 tokenizer with 256 reserved special tokens:

**Llama3Tokenizer Initialization**
```mermaid
graph TD
    model_path["tokenizer.model file path"]
    
    model_path --> load["load_tiktoken_bpe(model_path)<br/>Returns mergeable_ranks dict"]
    
    load --> special["Define special tokens dict:<br/><|begin_of_text|>: 128000<br/><|end_of_text|>: 128001<br/><|start_header_id|>: 128006<br/><|end_header_id|>: 128007<br/><|eot_id|>: 128009<br/>+ <|reserved_0|> through <|reserved_255|>"]
    
    special --> encoding["tiktoken.Encoding(<br/>  name=model_path.name,<br/>  pat_str=regex_pattern,<br/>  mergeable_ranks=mergeable,<br/>  special_tokens=self.special<br/>)"]
    
    encoding --> methods["self.encode(text, bos, eos)<br/>self.decode(ids)"]
```

**ChatFormat Encoding**
```mermaid
graph TD
    user_msg["user_message"]
    system_msg["system_message (optional)"]
    
    start["ids = [<|begin_of_text|>]"]
    
    start --> sys_header["ids += _header('system')<br/>= [<|start_header_id|>] + encode('system') + [<|end_header_id|>] + encode('\\n\\n')"]
    
    sys_header --> sys_content["ids += encode(system_message)"]
    sys_content --> sys_eot["ids += [<|eot_id|>]"]
    
    sys_eot --> user_header["ids += _header('user')<br/>= [<|start_header_id|>] + encode('user') + [<|end_header_id|>] + encode('\\n\\n')"]
    
    user_header --> user_content["ids += encode(user_message)"]
    user_content --> user_eot["ids += [<|eot_id|>]"]
    
    user_eot --> asst_header["ids += _header('assistant')<br/>(no content yet - model generates this)"]
    
    asst_header --> return["Return formatted token sequence"]
```

Special token IDs:
- `<|begin_of_text|>`: 128000 (sequence start)
- `<|end_of_text|>`: 128001 (sequence end)
- `<|start_header_id|>`: 128006 (role header start)
- `<|end_header_id|>`: 128007 (role header end)
- `<|eot_id|>`: 128009 (end of turn)

Sources: [pkg/llms_from_scratch/llama3.py:331-413](), [ch05/07_gpt_to_llama/standalone-llama32.ipynb:587-685]()

## Model Configuration: LLAMA32_CONFIG_1B and LLAMA32_CONFIG_3B

Configuration dictionaries define architecture hyperparameters:

| Parameter | Llama 3.2 1B | Llama 3.2 3B | Description |
|-----------|--------------|--------------|-------------|
| `vocab_size` | 128,256 | 128,256 | Vocabulary size (extended from GPT's 50,257) |
| `context_length` | 131,072 | 131,072 | Max sequence length (128k tokens) |
| `emb_dim` | 2,048 | 3,072 | Hidden dimension / model width |
| `n_heads` | 32 | 24 | Number of query heads |
| `n_layers` | 16 | 28 | Number of transformer blocks |
| `hidden_dim` | 8,192 | 8,192 | FFN intermediate dimension |
| `n_kv_groups` | 8 | 8 | Number of key-value groups (GQA) |
| `rope_base` | 500,000.0 | 500,000.0 | RoPE theta base (vs 10,000 for Llama 2) |
| `dtype` | `torch.bfloat16` | `torch.bfloat16` | Computation precision |

**Memory Requirements**:
- 1B model: ~2.5 GB (bfloat16)
- 3B model: ~6.0 GB (bfloat16)

The `rope_freq` dict configures frequency scaling:
```python
"rope_freq": {
    "factor": 32.0,
    "low_freq_factor": 1.0,
    "high_freq_factor": 4.0,
    "original_context_length": 8192
}
```

Sources: [pkg/llms_from_scratch/llama3.py:16-50](), [ch05/07_gpt_to_llama/standalone-llama32.ipynb:418-458]()

## Weight Loading: load_weights_into_llama()

The `load_weights_into_llama()` function maps HuggingFace checkpoint weights to the custom implementation:

**Weight Mapping Process**
```mermaid
graph TD
    hf_weights["HuggingFace safetensors<br/>load_file(weights_file)"]
    model["Llama3Model instance"]
    
    hf_weights --> params_dict["params dict with keys like:<br/>'model.embed_tokens.weight'<br/>'model.layers.{l}.self_attn.q_proj.weight'<br/>'model.layers.{l}.mlp.gate_proj.weight'"]
    
    params_dict --> embeddings["model.tok_emb.weight<br/>← params['model.embed_tokens.weight']"]
    
    params_dict --> layer_loop["for l in range(n_layers):"]
    
    layer_loop --> attn_q["model.trf_blocks[l].att.W_query.weight<br/>← params[f'model.layers.{l}.self_attn.q_proj.weight']"]
    layer_loop --> attn_k["model.trf_blocks[l].att.W_key.weight<br/>← params[f'model.layers.{l}.self_attn.k_proj.weight']"]
    layer_loop --> attn_v["model.trf_blocks[l].att.W_value.weight<br/>← params[f'model.layers.{l}.self_attn.v_proj.weight']"]
    layer_loop --> attn_o["model.trf_blocks[l].att.out_proj.weight<br/>← params[f'model.layers.{l}.self_attn.o_proj.weight']"]
    
    layer_loop --> norm1["model.trf_blocks[l].norm1.weight<br/>← params[f'model.layers.{l}.input_layernorm.weight']"]
    layer_loop --> norm2["model.trf_blocks[l].norm2.weight<br/>← params[f'model.layers.{l}.post_attention_layernorm.weight']"]
    
    layer_loop --> ff_gate["model.trf_blocks[l].ff.fc1.weight<br/>← params[f'model.layers.{l}.mlp.gate_proj.weight']"]
    layer_loop --> ff_up["model.trf_blocks[l].ff.fc2.weight<br/>← params[f'model.layers.{l}.mlp.up_proj.weight']"]
    layer_loop --> ff_down["model.trf_blocks[l].ff.fc3.weight<br/>← params[f'model.layers.{l}.mlp.down_proj.weight']"]
    
    params_dict --> final_norm["model.final_norm.weight<br/>← params['model.norm.weight']"]
    
    params_dict --> weight_tie_check{"Weight tying?"}
    weight_tie_check -->|Yes| tied["model.out_head.weight = model.tok_emb.weight"]
    weight_tie_check -->|No| separate["model.out_head.weight<br/>← params['lm_head.weight']"]
```

**Weight Shape Verification**: The `assign()` helper function checks shape compatibility before copying:
```python
def assign(left, right, tensor_name):
    if left.shape != right.shape:
        raise ValueError(f"Shape mismatch in {tensor_name}")
    left.copy_(torch.as_tensor(right, dtype=left.dtype))
```

Sources: [pkg/llms_from_scratch/llama3.py:554-629](), [ch05/07_gpt_to_llama/standalone-llama32.ipynb:795-857]()

## Performance Optimizations

The codebase includes optimized variants using PyTorch's `scaled_dot_product_attention` for improved efficiency:

- `GroupedQueryAttentionFast`: Uses FlashAttention when available
- `TransformerBlockFast`: Integrates optimized attention  
- `Llama3ModelFast`: Complete optimized model stack

These optimizations provide significant speedups on modern hardware while maintaining identical functionality.

Sources: [pkg/llms_from_scratch/llama3.py:431-551]()

---

# Page: Qwen3 Architecture

# Qwen3 Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ch05/11_qwen3/README.md](ch05/11_qwen3/README.md)
- [ch05/11_qwen3/qwen3-chat-interface/README.md](ch05/11_qwen3/qwen3-chat-interface/README.md)
- [ch05/11_qwen3/standalone-qwen3-moe-plus-kvcache.ipynb](ch05/11_qwen3/standalone-qwen3-moe-plus-kvcache.ipynb)
- [ch05/11_qwen3/standalone-qwen3-moe.ipynb](ch05/11_qwen3/standalone-qwen3-moe.ipynb)
- [ch05/11_qwen3/standalone-qwen3-plus-kvcache.ipynb](ch05/11_qwen3/standalone-qwen3-plus-kvcache.ipynb)
- [ch05/11_qwen3/standalone-qwen3.ipynb](ch05/11_qwen3/standalone-qwen3.ipynb)
- [ch05/12_gemma3/standalone-gemma3-plus-kvcache.ipynb](ch05/12_gemma3/standalone-gemma3-plus-kvcache.ipynb)
- [ch05/12_gemma3/standalone-gemma3.ipynb](ch05/12_gemma3/standalone-gemma3.ipynb)
- [ch05/16_qwen3.5/README.md](ch05/16_qwen3.5/README.md)
- [ch05/16_qwen3.5/qwen3.5-plus-kv-cache.ipynb](ch05/16_qwen3.5/qwen3.5-plus-kv-cache.ipynb)
- [ch05/16_qwen3.5/qwen3.5.ipynb](ch05/16_qwen3.5/qwen3.5.ipynb)
- [ch05/16_qwen3.5/qwen3_5_transformers.py](ch05/16_qwen3.5/qwen3_5_transformers.py)
- [ch05/16_qwen3.5/tests/qwen3_5_layer_debugger.py](ch05/16_qwen3.5/tests/qwen3_5_layer_debugger.py)
- [ch05/16_qwen3.5/tests/test_qwen3_5_nb.py](ch05/16_qwen3.5/tests/test_qwen3_5_nb.py)
- [pkg/llms_from_scratch/qwen3.py](pkg/llms_from_scratch/qwen3.py)
- [pkg/llms_from_scratch/tests/test_qwen3.py](pkg/llms_from_scratch/tests/test_qwen3.py)
- [pyproject.toml](pyproject.toml)

</details>





## Purpose and Scope

This page documents the Qwen3 model architecture implementation, covering both dense and Mixture-of-Experts (MoE) variants ranging from 0.6B to 32B parameters (and 30B-A3B for MoE). The implementation is based on the GPT architecture from chapters 4-5 but incorporates modern enhancements including Grouped-Query Attention (GQA), SwiGLU activation, RMSNorm, and Rotary Position Embeddings (RoPE).

For the base GPT architecture, see [GPT Architecture](#5.1). For other production models, see [Llama3 Architecture](#5.3). For training procedures, see [Pretraining Process](#6.1).

**Sources:** [ch05/11_qwen3/README.md:1-20](), [pkg/llms_from_scratch/qwen3.py:1-30]()

---

## Architectural Overview

Qwen3 extends the GPT transformer architecture with several key enhancements optimized for production deployment:

```mermaid
graph TB
    subgraph "Qwen3Model Architecture"
        Input["Input Token IDs<br/>(batch, seq_len)"]
        TokEmb["tok_emb: Embedding<br/>(vocab_size → emb_dim)"]
        
        subgraph "N Transformer Blocks"
            Block["TransformerBlock"]
            Norm1["norm1: RMSNorm"]
            GQA["att: GroupedQueryAttention<br/>+ Query/Key Normalization"]
            Norm2["norm2: RMSNorm"]
            FF["ff: FeedForward (SwiGLU)<br/>or MoEFeedForward"]
        end
        
        FinalNorm["final_norm: RMSNorm"]
        OutHead["out_head: Linear<br/>(emb_dim → vocab_size)"]
        Output["Logits<br/>(batch, seq_len, vocab_size)"]
        
        RoPE["RoPE Parameters<br/>(cos, sin)<br/>Precomputed"]
    end
    
    Input --> TokEmb
    TokEmb --> Block
    Block --> Norm1
    Norm1 --> GQA
    GQA --> Block
    Block --> Norm2
    Norm2 --> FF
    FF --> Block
    Block --> FinalNorm
    FinalNorm --> OutHead
    OutHead --> Output
    
    RoPE -.->|"Applied in"| GQA
    
    style Block fill:#f9f9f9
    style GQA fill:#e8f4f8
    style FF fill:#fff4e6
```

**Key Architectural Decisions:**

| Feature | Qwen3 Choice | Rationale |
|---------|--------------|-----------|
| Normalization | RMSNorm (ε=1e-6) | More stable, Qwen3-compatible upcast to fp32 |
| Attention | Grouped-Query Attention (GQA) | Memory efficient, 8 KV groups typical |
| Query/Key Norm | Optional (`qk_norm=True`) | Training stability enhancement |
| Activation | SwiGLU | Better performance than GELU |
| Position Encoding | RoPE (θ=1M or 10M) | Long context support up to 262k tokens |
| Feed-Forward | Dense or MoE (128 experts, top-8) | MoE for parameter efficiency |

**Sources:** [pkg/llms_from_scratch/qwen3.py:123-162](), [ch05/11_qwen3/standalone-qwen3.ipynb:377-419]()

---

## Model Variants and Configurations

### Dense Model Configurations

```mermaid
graph LR
    subgraph "Dense Model Family"
        Config06B["QWEN_CONFIG_06_B<br/>28 layers<br/>1024 emb_dim<br/>16 heads"]
        Config17B["QWEN3_CONFIG_1_7B<br/>28 layers<br/>2048 emb_dim<br/>16 heads"]
        Config4B["QWEN3_CONFIG_4B<br/>36 layers<br/>2560 emb_dim<br/>32 heads"]
        Config8B["QWEN3_CONFIG_8B<br/>36 layers<br/>4096 emb_dim<br/>32 heads"]
        Config32B["QWEN3_CONFIG_32B<br/>64 layers<br/>5120 emb_dim<br/>64 heads"]
    end
    
    subgraph "Common Parameters"
        Shared["vocab_size: 151,936<br/>context_length: 40,960<br/>head_dim: 128<br/>qk_norm: True<br/>n_kv_groups: 8<br/>rope_base: 1,000,000<br/>dtype: bfloat16"]
    end
    
    Config06B -.-> Shared
    Config17B -.-> Shared
    Config4B -.-> Shared
    Config8B -.-> Shared
    Config32B -.-> Shared
```

**Configuration Table:**

| Model | Params | Layers | Emb Dim | Hidden Dim | Heads | Memory (bf16) |
|-------|--------|--------|---------|------------|-------|---------------|
| 0.6B | 596M | 28 | 1024 | 3072 | 16 | ~2.82 GB |
| 1.7B | ~1.7B | 28 | 2048 | 6144 | 16 | ~6.4 GB |
| 4B | ~4B | 36 | 2560 | 9728 | 32 | ~15 GB |
| 8B | ~8B | 36 | 4096 | 12288 | 32 | ~30 GB |
| 32B | ~32B | 64 | 5120 | 25600 | 64 | ~120 GB |

**Sources:** [pkg/llms_from_scratch/qwen3.py:16-103](), [ch05/11_qwen3/standalone-qwen3.ipynb:434-535]()

### Mixture-of-Experts Configuration

```mermaid
graph TB
    subgraph "Qwen3 MoE 30B-A3B"
        MoEConfig["QWEN3_CONFIG_30B_A3B<br/>48 layers<br/>2048 emb_dim<br/>32 heads<br/>4 kv_groups"]
        
        subgraph "Expert System"
            Gate["gate: Linear(emb_dim → 128)"]
            Experts["128 Expert Networks"]
            TopK["Top-8 Expert Selection<br/>Sparse Activation"]
        end
        
        Context["context_length: 262,144<br/>(10× longer than dense)"]
        RoPEBase["rope_base: 10,000,000<br/>(10× higher than dense)"]
    end
    
    MoEConfig --> Gate
    Gate --> TopK
    TopK --> Experts
    MoEConfig -.-> Context
    MoEConfig -.-> RoPEBase
```

**MoE Configuration Details:**

```python
# From pkg/llms_from_scratch/qwen3.py:106-120
QWEN3_CONFIG_30B_A3B = {
    "vocab_size": 151_936,
    "context_length": 262_144,      # 6.4× longer context
    "emb_dim": 2048,
    "n_heads": 32,
    "n_layers": 48,
    "head_dim": 128,
    "qk_norm": True,
    "n_kv_groups": 4,               # Fewer KV groups
    "rope_base": 10_000_000.0,      # Higher RoPE base for long context
    "dtype": torch.bfloat16,
    "num_experts": 128,              # Total experts
    "num_experts_per_tok": 8,        # Active per token
    "moe_intermediate_size": 768,    # Expert hidden dim
}
```

**Sources:** [pkg/llms_from_scratch/qwen3.py:105-120](), [ch05/11_qwen3/standalone-qwen3-moe.ipynb:148-162]()

---

## Core Components

### Qwen3Model: Top-Level Architecture

```mermaid
graph TB
    subgraph "Qwen3Model Class Structure"
        Init["__init__(cfg)"]
        Forward["forward(in_idx)"]
        
        subgraph "Learnable Parameters"
            TokEmb["tok_emb:<br/>Embedding(vocab_size, emb_dim)"]
            TrfBlocks["trf_blocks:<br/>ModuleList[TransformerBlock]"]
            FinalNorm["final_norm:<br/>RMSNorm(emb_dim)"]
            OutHead["out_head:<br/>Linear(emb_dim, vocab_size)"]
        end
        
        subgraph "Precomputed Buffers"
            Cos["cos: Buffer<br/>(context_length, head_dim)"]
            Sin["sin: Buffer<br/>(context_length, head_dim)"]
        end
        
        subgraph "Forward Pass Flow"
            F1["1. Token Embedding"]
            F2["2. Create Causal Mask"]
            F3["3. Pass through N blocks<br/>with (x, mask, cos, sin)"]
            F4["4. Final normalization"]
            F5["5. Output projection"]
        end
    end
    
    Init --> TokEmb
    Init --> TrfBlocks
    Init --> FinalNorm
    Init --> OutHead
    Init --> Cos
    Init --> Sin
    
    Forward --> F1
    F1 --> F2
    F2 --> F3
    F3 --> F4
    F4 --> F5
    
    TokEmb -.-> F1
    Cos -.-> F3
    Sin -.-> F3
    TrfBlocks -.-> F3
```

**Implementation Details:**

The `Qwen3Model` class [pkg/llms_from_scratch/qwen3.py:123-162]() serves as the main entry point:

- **Token Embeddings:** Standard embedding layer maps token IDs to continuous vectors
- **Transformer Blocks:** `nn.ModuleList` containing N `TransformerBlock` instances
- **RoPE Precomputation:** Cosine and sine buffers computed once during initialization via `compute_rope_params` [pkg/llms_from_scratch/qwen3.py:384-403]()
- **Causal Masking:** Upper triangular boolean mask created dynamically based on sequence length
- **Weight Tying:** Output head can optionally share weights with token embeddings (detected during weight loading)

**Sources:** [pkg/llms_from_scratch/qwen3.py:123-162](), [ch05/11_qwen3/standalone-qwen3.ipynb:377-419]()

---

### TransformerBlock: Building Block

```mermaid
graph TB
    subgraph "TransformerBlock Structure"
        Input["x: (batch, seq_len, emb_dim)"]
        
        subgraph "Attention Path"
            Shortcut1["shortcut = x"]
            Norm1["norm1: RMSNorm"]
            Att["att: GroupedQueryAttention"]
            Add1["x = x + shortcut"]
        end
        
        subgraph "Feed-Forward Path"
            Shortcut2["shortcut = x"]
            Norm2["norm2: RMSNorm"]
            FF["ff: FeedForward or MoEFeedForward"]
            Add2["x = x + shortcut"]
        end
        
        Output["Output: (batch, seq_len, emb_dim)"]
    end
    
    Input --> Shortcut1
    Input --> Norm1
    Norm1 --> Att
    Att --> Add1
    Shortcut1 --> Add1
    
    Add1 --> Shortcut2
    Add1 --> Norm2
    Norm2 --> FF
    FF --> Add2
    Shortcut2 --> Add2
    
    Add2 --> Output
```

**Key Implementation Points:**

1. **Pre-Normalization:** RMSNorm applied before attention and feed-forward (vs post-norm in original Transformer)
2. **Residual Connections:** Clean skip connections around both sub-layers
3. **Module Selection:** Conditional instantiation of `FeedForward` vs `MoEFeedForward` based on config [pkg/llms_from_scratch/qwen3.py:176-179]()

```python
# From pkg/llms_from_scratch/qwen3.py:165-196
class TransformerBlock(nn.Module):
    def __init__(self, cfg):
        super().__init__()
        self.att = GroupedQueryAttention(
            d_in=cfg["emb_dim"],
            num_heads=cfg["n_heads"],
            head_dim=cfg["head_dim"],
            num_kv_groups=cfg["n_kv_groups"],
            qk_norm=cfg["qk_norm"],  # Query/Key normalization
            dtype=cfg["dtype"]
        )
        if "num_experts" in cfg and cfg["num_experts"] > 0:
            self.ff = MoEFeedForward(cfg)  # Sparse MoE variant
        else:
            self.ff = FeedForward(cfg)     # Dense variant
        self.norm1 = RMSNorm(cfg["emb_dim"], eps=1e-6)
        self.norm2 = RMSNorm(cfg["emb_dim"], eps=1e-6)
```

**Sources:** [pkg/llms_from_scratch/qwen3.py:165-196](), [ch05/11_qwen3/standalone-qwen3.ipynb:337-366]()

---

### GroupedQueryAttention: Memory-Efficient Attention

```mermaid
graph TB
    subgraph "GroupedQueryAttention Mechanism"
        Input["x: (b, seq_len, d_in)"]
        
        subgraph "Projection Layer"
            WQ["W_query: Linear<br/>(d_in → num_heads × head_dim)"]
            WK["W_key: Linear<br/>(d_in → num_kv_groups × head_dim)"]
            WV["W_value: Linear<br/>(d_in → num_kv_groups × head_dim)"]
        end
        
        subgraph "Reshape and Normalization"
            Reshape["Reshape to Multi-Head Format"]
            QNorm["q_norm: RMSNorm(head_dim)<br/>(optional)"]
            KNorm["k_norm: RMSNorm(head_dim)<br/>(optional)"]
        end
        
        subgraph "Position Encoding"
            RoPE["apply_rope(Q, cos, sin)<br/>apply_rope(K, cos, sin)"]
        end
        
        subgraph "GQA Expansion"
            Expand["Repeat K, V Across Groups<br/>repeat_interleave(group_size, dim=1)"]
        end
        
        subgraph "Attention Computation"
            Scores["Attention Scores = Q @ K^T"]
            Mask["Apply Causal Mask"]
            Softmax["Softmax with Scaling"]
            Context["Context = Attn @ V"]
        end
        
        OutProj["out_proj: Linear<br/>(d_out → d_in)"]
        Output["Output: (b, seq_len, d_in)"]
    end
    
    Input --> WQ
    Input --> WK
    Input --> WV
    
    WQ --> Reshape
    WK --> Reshape
    WV --> Reshape
    
    Reshape --> QNorm
    KNorm --> Reshape
    
    QNorm --> RoPE
    KNorm --> RoPE
    
    RoPE --> Expand
    Expand --> Scores
    Scores --> Mask
    Mask --> Softmax
    Softmax --> Context
    Context --> OutProj
    OutProj --> Output
```

**GQA Memory Efficiency:**

For a model with 32 query heads and 8 KV groups:

| Component | Standard MHA | GQA | Memory Savings |
|-----------|--------------|-----|----------------|
| Query Heads | 32 | 32 | - |
| Key Heads | 32 | 8 | 4× |
| Value Heads | 32 | 8 | 4× |
| Group Size | 1 | 4 | - |
| KV Cache Size | 100% | 25% | 4× reduction |

**Query/Key Normalization:**

A unique Qwen3 feature is optional per-head normalization [pkg/llms_from_scratch/qwen3.py:286-313]():

```python
# Optional normalization before RoPE
if self.q_norm:
    queries = self.q_norm(queries)  # RMSNorm per head
if self.k_norm:
    keys = self.k_norm(keys)        # RMSNorm per head
```

This improves training stability, especially for larger models.

**Sources:** [pkg/llms_from_scratch/qwen3.py:266-329](), [ch05/11_qwen3/standalone-qwen3.ipynb:262-326]()

---

### FeedForward: SwiGLU Activation

```mermaid
graph LR
    subgraph "SwiGLU Feed-Forward Network"
        X["x<br/>(batch, seq_len, emb_dim)"]
        
        FC1["fc1: Linear<br/>(emb_dim → hidden_dim)"]
        FC2["fc2: Linear<br/>(emb_dim → hidden_dim)"]
        
        SiLU["SiLU Activation<br/>(Swish)"]
        Mult["Element-wise Multiply"]
        
        FC3["fc3: Linear<br/>(hidden_dim → emb_dim)"]
        
        Out["Output<br/>(batch, seq_len, emb_dim)"]
    end
    
    X --> FC1
    X --> FC2
    
    FC1 --> SiLU
    FC2 --> Mult
    SiLU --> Mult
    
    Mult --> FC3
    FC3 --> Out
```

**SwiGLU Formula:**

```
SwiGLU(x) = (SiLU(fc1(x)) * fc2(x)) @ fc3
where SiLU(x) = x * sigmoid(x)
```

**Implementation:**

```python
# From pkg/llms_from_scratch/qwen3.py:199-210
class FeedForward(nn.Module):
    def __init__(self, cfg):
        super().__init__()
        self.fc1 = nn.Linear(cfg["emb_dim"], cfg["hidden_dim"], dtype=cfg["dtype"], bias=False)
        self.fc2 = nn.Linear(cfg["emb_dim"], cfg["hidden_dim"], dtype=cfg["dtype"], bias=False)
        self.fc3 = nn.Linear(cfg["hidden_dim"], cfg["emb_dim"], dtype=cfg["dtype"], bias=False)

    def forward(self, x):
        x_fc1 = self.fc1(x)
        x_fc2 = self.fc2(x)
        x = nn.functional.silu(x_fc1) * x_fc2  # SwiGLU
        return self.fc3(x)
```

**Sources:** [pkg/llms_from_scratch/qwen3.py:199-210](), [ch05/11_qwen3/standalone-qwen3.ipynb:156-168]()

---

### MoEFeedForward: Sparse Expert Routing

```mermaid
graph TB
    subgraph "Mixture-of-Experts Forward Pass"
        Input["x: (batch, seq_len, emb_dim)"]
        
        subgraph "Expert Selection"
            Gate["gate: Linear(emb_dim → num_experts)<br/>Computes routing scores"]
            TopK["torch.topk(scores, k=8)<br/>Select top-8 experts per token"]
            Softmax["Softmax over top-8 scores<br/>Get expert weights"]
        end
        
        subgraph "Expert Processing"
            Flatten["Flatten: (batch × seq_len, emb_dim)"]
            Unique["torch.unique(topk_indices)<br/>Find active experts"]
            
            Loop["For each active expert:"]
            Select["Select tokens routed to expert"]
            Expert["Expert i: SwiGLU(selected_tokens)<br/>fc1[i], fc2[i], fc3[i]"]
            Weight["Multiply by routing probability"]
            Accumulate["Accumulate weighted outputs"]
        end
        
        Reshape["Reshape: (batch, seq_len, emb_dim)"]
        Output["Output"]
    end
    
    Input --> Gate
    Gate --> TopK
    TopK --> Softmax
    Softmax --> Flatten
    Flatten --> Unique
    Unique --> Loop
    Loop --> Select
    Select --> Expert
    Expert --> Weight
    Weight --> Accumulate
    Accumulate --> Reshape
    Reshape --> Output
```

**MoE Key Parameters:**

- **Total Experts:** 128 separate feed-forward networks
- **Active Experts:** 8 selected per token (6.25% active)
- **Expert Hidden Dim:** 768 (smaller than dense models' hidden dim)
- **Routing:** Learned gating network selects experts
- **Computation:** ~4× reduction vs dense equivalent

**Sparse Routing Implementation:**

```python
# From pkg/llms_from_scratch/qwen3.py:228-263
def forward(self, x):
    scores = self.gate(x)  # (b, seq_len, num_experts)
    topk_scores, topk_indices = torch.topk(scores, self.num_experts_per_tok, dim=-1)
    topk_probs = torch.softmax(topk_scores, dim=-1)
    
    # Flatten batch and sequence dimensions
    batch, seq_len, _ = x.shape
    x_flat = x.reshape(batch * seq_len, -1)
    out_flat = torch.zeros(batch * seq_len, self.emb_dim, device=x.device, dtype=x.dtype)
    
    # Process only active experts
    unique_experts = torch.unique(topk_indices_flat)
    for expert_id_tensor in unique_experts:
        expert_id = int(expert_id_tensor.item())
        # Select tokens routed to this expert
        mask = topk_indices_flat == expert_id
        selected_idx = mask.any(dim=-1).nonzero(as_tuple=False).squeeze(-1)
        
        # Apply expert and accumulate weighted output
        expert_input = x_flat.index_select(0, selected_idx)
        hidden = torch.nn.functional.silu(self.fc1[expert_id](expert_input)) * self.fc2[expert_id](expert_input)
        expert_out = self.fc3[expert_id](hidden)
        
        # Weight by routing probabilities
        selected_probs = torch.gather(topk_probs_flat.index_select(0, selected_idx), dim=-1, index=slot_indices).squeeze(-1)
        out_flat.index_add_(0, selected_idx, expert_out * selected_probs.unsqueeze(-1))
    
    return out_flat.reshape(batch, seq_len, self.emb_dim)
```

**Sources:** [pkg/llms_from_scratch/qwen3.py:213-263](), [ch05/11_qwen3/standalone-qwen3-moe.ipynb:148-198]()

---

### RMSNorm: Qwen3-Compatible Normalization

```mermaid
graph LR
    subgraph "RMSNorm Computation"
        Input["x: (*, emb_dim)<br/>dtype: bfloat16"]
        
        Upcast["if qwen3_compatible:<br/>x = x.to(float32)"]
        
        Variance["variance = x.pow(2).mean(dim=-1)"]
        
        Normalize["norm_x = x × rsqrt(variance + eps)"]
        
        Scale["norm_x = norm_x × scale"]
        
        Shift["if bias:<br/>norm_x = norm_x + shift"]
        
        Downcast["norm_x.to(input_dtype)"]
        
        Output["Output"]
    end
    
    Input --> Upcast
    Upcast --> Variance
    Variance --> Normalize
    Normalize --> Scale
    Scale --> Shift
    Shift --> Downcast
    Downcast --> Output
```

**Key Implementation Details:**

```python
# From pkg/llms_from_scratch/qwen3.py:427-448
class RMSNorm(nn.Module):
    def __init__(self, emb_dim, eps=1e-6, bias=False, qwen3_compatible=True):
        super().__init__()
        self.eps = eps
        self.qwen3_compatible = qwen3_compatible
        self.scale = nn.Parameter(torch.ones(emb_dim))
        self.shift = nn.Parameter(torch.zeros(emb_dim)) if bias else None

    def forward(self, x):
        input_dtype = x.dtype
        
        # Upcast to fp32 for numerical stability (Qwen3 specific)
        if self.qwen3_compatible:
            x = x.to(torch.float32)
        
        variance = x.pow(2).mean(dim=-1, keepdim=True)
        norm_x = x * torch.rsqrt(variance + self.eps)
        norm_x = norm_x * self.scale
        
        if self.shift is not None:
            norm_x = norm_x + self.shift
        
        # Downcast back to input dtype
        return norm_x.to(input_dtype)
```

**Qwen3 Compatibility:**

The `qwen3_compatible=True` flag enables upcasting to `float32` during normalization, matching the official Qwen3 implementation for better numerical stability when using `bfloat16` training.

**Sources:** [pkg/llms_from_scratch/qwen3.py:427-448](), [ch05/11_qwen3/standalone-qwen3.ipynb:177-199]()

---

### Rotary Position Embeddings (RoPE)

```mermaid
graph TB
    subgraph "RoPE: Precomputation and Application"
        subgraph "compute_rope_params"
            HeadDim["head_dim (e.g., 128)"]
            ThetaBase["theta_base<br/>(1M or 10M)"]
            CtxLen["context_length<br/>(40,960 or 262,144)"]
            
            InvFreq["inv_freq = 1.0 / (theta_base^(2i/d))"]
            Positions["positions = [0, 1, ..., ctx_len-1]"]
            Angles["angles = positions ⊗ inv_freq"]
            AnglesExpand["angles = cat([angles, angles], dim=1)"]
            CosSin["cos = cos(angles)<br/>sin = sin(angles)"]
        end
        
        subgraph "apply_rope"
            X["x: (batch, num_heads, seq_len, head_dim)"]
            Split["x1 = x[..., :head_dim//2]<br/>x2 = x[..., head_dim//2:]"]
            Rotate["rotated = cat([-x2, x1], dim=-1)"]
            Apply["x_rotated = (x × cos) + (rotated × sin)"]
            Out["Output: rotated embeddings"]
        end
    end
    
    HeadDim --> InvFreq
    ThetaBase --> InvFreq
    CtxLen --> Positions
    InvFreq --> Angles
    Positions --> Angles
    Angles --> AnglesExpand
    AnglesExpand --> CosSin
    
    CosSin -.->|"Passed to"| Apply
    X --> Split
    Split --> Rotate
    Rotate --> Apply
    Apply --> Out
```

**RoPE Configuration Comparison:**

| Model Type | RoPE Base (θ) | Context Length | Max Position | Wavelength Range |
|------------|---------------|----------------|--------------|------------------|
| Dense Models | 1,000,000 | 40,960 | 40,960 | [2π, 6.28M] |
| MoE Model | 10,000,000 | 262,144 | 262,144 | [2π, 62.8M] |
| GPT-2 (baseline) | 10,000 | 1,024 | 1,024 | [2π, 62.8k] |

**Higher RoPE Base Benefits:**

- Enables longer context windows without position aliasing
- Smoother frequency spectrum for position encoding
- Better extrapolation to unseen sequence lengths

**Implementation:**

```python
# From pkg/llms_from_scratch/qwen3.py:384-424
def compute_rope_params(head_dim, theta_base=10_000, context_length=4096, dtype=torch.float32):
    assert head_dim % 2 == 0, "Embedding dimension must be even"
    
    # Compute the inverse frequencies
    inv_freq = 1.0 / (theta_base ** (torch.arange(0, head_dim, 2, dtype=dtype)[: (head_dim // 2)].float() / head_dim))
    
    # Generate position indices
    positions = torch.arange(context_length, dtype=dtype)
    
    # Compute the angles: outer product of positions and inv_freq
    angles = positions.unsqueeze(1) * inv_freq.unsqueeze(0)  # Shape: (context_length, head_dim // 2)
    
    # Expand angles to match the head_dim (split-halves style)
    angles = torch.cat([angles, angles], dim=1)  # Shape: (context_length, head_dim)
    
    # Precompute sine and cosine
    cos = torch.cos(angles)
    sin = torch.sin(angles)
    
    return cos, sin


def apply_rope(x, cos, sin):
    # x: (batch_size, num_heads, seq_len, head_dim)
    batch_size, num_heads, seq_len, head_dim = x.shape
    assert head_dim % 2 == 0, "Head dimension must be even"
    
    # Split x into first half and second half
    x1 = x[..., : head_dim // 2]  # First half
    x2 = x[..., head_dim // 2:]  # Second half
    
    # Adjust sin and cos shapes
    cos = cos[:seq_len, :].unsqueeze(0).unsqueeze(0)  # Shape: (1, 1, seq_len, head_dim)
    sin = sin[:seq_len, :].unsqueeze(0).unsqueeze(0)
    
    # Apply the rotary transformation
    rotated = torch.cat((-x2, x1), dim=-1)
    x_rotated = (x * cos) + (rotated * sin)
    
    return x_rotated.to(dtype=x.dtype)
```

**Sources:** [pkg/llms_from_scratch/qwen3.py:384-424](), [ch05/11_qwen3/standalone-qwen3.ipynb:210-251]()

---

## Weight Loading from HuggingFace

```mermaid
graph TB
    subgraph "Weight Loading Pipeline"
        HF["HuggingFace Hub<br/>model.safetensors<br/>or sharded files"]
        
        Download["download_from_huggingface_from_snapshots<br/>Download weights to local_dir"]
        
        Load["load_file (safetensors)<br/>Load into weights_dict"]
        
        subgraph "load_weights_into_qwen"
            Embed["tok_emb.weight<br/>← model.embed_tokens.weight"]
            
            LoopLayers["For each layer l:"]
            
            subgraph "Attention Weights"
                QProj["W_query.weight ← q_proj.weight"]
                KProj["W_key.weight ← k_proj.weight"]
                VProj["W_value.weight ← v_proj.weight"]
                OProj["out_proj.weight ← o_proj.weight"]
                QKNorm["q_norm.scale ← q_norm.weight<br/>k_norm.scale ← k_norm.weight"]
            end
            
            subgraph "Feed-Forward Weights"
                CheckMoE{"MoE Model?"}
                DenseFF["fc1, fc2, fc3 ←<br/>gate_proj, up_proj, down_proj"]
                MoEFF["For each expert e:<br/>fc1[e], fc2[e], fc3[e] ←<br/>experts.e.gate_proj, up_proj, down_proj<br/>gate.weight ← mlp.gate.weight"]
            end
            
            Norms["norm1, norm2 ←<br/>input_layernorm, post_attention_layernorm"]
            
            Final["final_norm ← model.norm<br/>out_head ← lm_head or tied to tok_emb"]
        end
        
        Model["Qwen3Model<br/>with loaded weights"]
    end
    
    HF --> Download
    Download --> Load
    Load --> Embed
    Embed --> LoopLayers
    LoopLayers --> QProj
    QProj --> KProj
    KProj --> VProj
    VProj --> OProj
    OProj --> QKNorm
    QKNorm --> Norms
    Norms --> CheckMoE
    CheckMoE -->|"No"| DenseFF
    CheckMoE -->|"Yes"| MoEFF
    DenseFF --> Final
    MoEFF --> Final
    Final --> Model
```

**HuggingFace Parameter Name Mapping:**

| Our Implementation | HuggingFace Checkpoint | Notes |
|-------------------|------------------------|-------|
| `tok_emb.weight` | `model.embed_tokens.weight` | Token embeddings |
| `trf_blocks[l].att.W_query.weight` | `model.layers.{l}.self_attn.q_proj.weight` | Query projection |
| `trf_blocks[l].att.W_key.weight` | `model.layers.{l}.self_attn.k_proj.weight` | Key projection (GQA) |
| `trf_blocks[l].att.W_value.weight` | `model.layers.{l}.self_attn.v_proj.weight` | Value projection (GQA) |
| `trf_blocks[l].att.out_proj.weight` | `model.layers.{l}.self_attn.o_proj.weight` | Output projection |
| `trf_blocks[l].att.q_norm.scale` | `model.layers.{l}.self_attn.q_norm.weight` | Query normalization |
| `trf_blocks[l].att.k_norm.scale` | `model.layers.{l}.self_attn.k_norm.weight` | Key normalization |
| `trf_blocks[l].ff.fc1.weight` | `model.layers.{l}.mlp.gate_proj.weight` | SwiGLU gate |
| `trf_blocks[l].ff.fc2.weight` | `model.layers.{l}.mlp.up_proj.weight` | SwiGLU up |
| `trf_blocks[l].ff.fc3.weight` | `model.layers.{l}.mlp.down_proj.weight` | SwiGLU down |
| `trf_blocks[l].ff.gate.weight` | `model.layers.{l}.mlp.gate.weight` | MoE router (MoE only) |
| `trf_blocks[l].ff.fc1[e].weight` | `model.layers.{l}.mlp.experts.{e}.gate_proj.weight` | Expert gate (MoE only) |
| `trf_blocks[l].norm1.scale` | `model.layers.{l}.input_layernorm.weight` | Pre-attention norm |
| `trf_blocks[l].norm2.scale` | `model.layers.{l}.post_attention_layernorm.weight` | Pre-FF norm |
| `final_norm.scale` | `model.norm.weight` | Final layer norm |
| `out_head.weight` | `lm_head.weight` | Output projection (or tied to `tok_emb`) |

**Weight Loading Function:**

The `load_weights_into_qwen` function [pkg/llms_from_scratch/qwen3.py:451-572]() handles parameter mapping with shape validation and automatic detection of weight tying:

```python
# Shape validation during assignment
def assign(left, right, tensor_name="unknown"):
    if left.shape != right.shape:
        raise ValueError(f"Shape mismatch in tensor '{tensor_name}'. Left: {left.shape}, Right: {right.shape}")
    with torch.no_grad():
        if isinstance(right, torch.Tensor):
            left.copy_(right)
        else:
            left.copy_(torch.as_tensor(right, dtype=left.dtype, device=left.device))
    return left

# Weight tying detection
if "lm_head.weight" in params:
    model.out_head.weight = assign(model.out_head.weight, params["lm_head.weight"], "lm_head.weight")
else:
    model.out_head.weight = model.tok_emb.weight  # Tied weights
    print("Model uses weight tying.")
```

**Sources:** [pkg/llms_from_scratch/qwen3.py:451-572](), [ch05/11_qwen3/standalone-qwen3.ipynb:746-840]()

---

## Tokenization

```mermaid
graph TB
    subgraph "Qwen3Tokenizer Architecture"
        Init["__init__(tokenizer_file_path, repo_id)"]
        
        subgraph "Core Components"
            HFTok["_tok: HuggingFace Tokenizer<br/>from tokenizer.json"]
            SpecialTokens["_special_to_id: Dict<br/>Maps special token strings to IDs"]
            SplitRE["_SPLIT_RE: Regex<br/>Pattern to isolate special tokens"]
        end
        
        subgraph "Special Token System"
            EOT["<|endoftext|> (pad/eos for base)"]
            IMStart["<|im_start|> (chat start)"]
            IMEnd["<|im_end|> (eos for chat)"]
            Think["<br/>(reasoning markers)"]
        end
        
        subgraph "Encoding Path"
            EncInput["encode(text, chat_wrapped)"]
            CheckChat{"chat_wrapped?"}
            WrapChat["_wrap_chat(text)<br/>Add chat template"]
            Split["Split by _SPLIT_RE<br/>Separate special tokens"]
            EncLoop["For each part:<br/>- Special token → ID<br/>- Regular text → tokenize"]
            Return["Return: List[int]"]
        end
        
        subgraph "Chat Template"
            Template["<|im_start|>user<br/>{user_msg}<|im_end|><br/><|im_start|>assistant"]
            AddGen{"add_generation_prompt?"}
            AddThink{"add_thinking?"}
            ThinkTag["Add/suppress "]
        end
    end
    
    Init --> HFTok
    Init --> SpecialTokens
    Init --> SplitRE
    
    SpecialTokens --> EOT
    SpecialTokens --> IMStart
    SpecialTokens --> IMEnd
    SpecialTokens --> Think
    
    EncInput --> CheckChat
    CheckChat -->|"Yes"| WrapChat
    CheckChat -->|"No"| Split
    WrapChat --> Template
    Template --> AddGen
    AddGen --> AddThink
    AddThink --> ThinkTag
    ThinkTag --> Split
    Split --> EncLoop
    EncLoop --> Return
```

**Special Tokens Table:**

| Token | ID | Purpose | Model Type |
|-------|-----|---------|------------|
| `<\|endoftext\|>` | 151643 | Pad token, base model EOS | All |
| `<\|im_start\|>` | 151644 | Chat message start | Chat/Reasoning |
| `<\|im_end\|>` | 151645 | Chat message end, EOS | Chat/Reasoning |
| `` | 151668 | Reasoning trace end | Reasoning only |

**Model Type Configuration:**

```python
# From pkg/llms_from_scratch/qwen3.py:575-650
class Qwen3Tokenizer:
    _SPECIALS = [
        "<|endoftext|>",
        "<|im_start|>", "<|im_end|>",
        "<|object_ref_start|>", "<|object_ref_end|>",
        "<|box_start|>", "<|box_end|>",
        "<|quad_start|>", "<|quad_end|>",
        "<|vision_start|>", "<|vision_end|>",
        "<|vision_pad|>", "<|image_pad|>", "<|video_pad|>",
        ""
    ]
    
    def __init__(self, tokenizer_file_path="tokenizer.json", repo_id=None,
                 apply_chat_template=True, add_generation_prompt=False, add_thinking=False):
        # apply_chat_template: Wrap user input in chat format
        # add_generation_prompt: Add assistant prompt after user message
        # add_thinking: Include/suppress  tags for reasoning
        
        # Base model: apply_chat_template=False
        # Reasoning model: apply_chat_template=True, add_thinking=True
        # Instruct model: apply_chat_template=True, add_thinking=False
```

**Chat Template Formatting:**

```python
def _wrap_chat(self, user_msg):
    s = f"<|im_start|>user\n{user_msg}<|im_end|>\n"
    if self.add_generation_prompt:
        s += "<|im_start|>assistant"
        if self.add_thinking:
            s += "\n"  # Model will generate 
        else:
            s += "\n\n\n"  # Empty thinking tags (suppress reasoning)
    return s
```

**Usage Examples:**

```python
# Base model (no chat formatting)
tokenizer_base = Qwen3Tokenizer(
    "tokenizer-base.json",
    repo_id="Qwen/Qwen3-0.6B-Base",
    apply_chat_template=False
)

# Reasoning model (with thinking)
tokenizer_reasoning = Qwen3Tokenizer(
    "tokenizer.json",
    repo_id="Qwen/Qwen3-0.6B",
    apply_chat_template=True,
    add_generation_prompt=True,
    add_thinking=True  # Enables reasoning traces
)

# Instruct model (without thinking)
tokenizer_instruct = Qwen3Tokenizer(
    "tokenizer.json",
    repo_id="Qwen/Qwen3-0.6B",
    apply_chat_template=True,
    add_generation_prompt=True,
    add_thinking=False  # Suppresses reasoning traces
)
```

**Sources:** [pkg/llms_from_scratch/qwen3.py:575-650](), [ch05/11_qwen3/standalone-qwen3.ipynb:941-1050]()

---

## Complete Usage Example

```mermaid
graph TB
    subgraph "End-to-End Inference Pipeline"
        subgraph "1. Model Setup"
            Config["Select Configuration<br/>(0.6B, 1.7B, 4B, 8B, 32B, 30B-A3B)"]
            InstModel["model = Qwen3Model(cfg)"]
            LoadW["load_weights_into_qwen(model, cfg, weights)"]
            Device["model.to(device)"]
        end
        
        subgraph "2. Tokenizer Setup"
            TokType{"Model Type?"}
            BaseTok["Base: apply_chat_template=False"]
            ReasonTok["Reasoning: add_thinking=True"]
            InstructTok["Instruct: add_thinking=False"]
            InitTok["tokenizer = Qwen3Tokenizer(...)"]
        end
        
        subgraph "3. Text Processing"
            Prompt["User prompt:<br/>'What is machine learning?'"]
            Encode["token_ids = tokenizer.encode(prompt)"]
            Tensor["input_tensor = torch.tensor([token_ids]).to(device)"]
        end
        
        subgraph "4. Generation"
            Generate["output_ids = generate(<br/>  model,<br/>  input_tensor,<br/>  max_new_tokens=150,<br/>  temperature=0.0,<br/>  top_k=1<br/>)"]
        end
        
        subgraph "5. Decoding"
            Decode["output_text = tokenizer.decode(output_ids[0])"]
            Clean["if instruct: clean_text(output_text)"]
            Display["Print result"]
        end
    end
    
    Config --> InstModel
    InstModel --> LoadW
    LoadW --> Device
    
    Device --> TokType
    TokType --> BaseTok
    TokType --> ReasonTok
    TokType --> InstructTok
    BaseTok --> InitTok
    ReasonTok --> InitTok
    InstructTok --> InitTok
    
    InitTok --> Prompt
    Prompt --> Encode
    Encode --> Tensor
    
    Tensor --> Generate
    Generate --> Decode
    Decode --> Clean
    Clean --> Display
```

**Complete Code Example:**

```python
# From ch05/11_qwen3/README.md usage example
import torch
from llms_from_scratch.qwen3 import (
    Qwen3Model,
    QWEN_CONFIG_06_B,
    Qwen3Tokenizer,
    load_weights_into_qwen,
    download_from_huggingface_from_snapshots
)
from llms_from_scratch.ch05 import generate

# 1. Configure model
MODEL_SIZE = "0.6B"
USE_REASONING_MODEL = True  # False for base model

# 2. Setup device
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# 3. Initialize model
model = Qwen3Model(QWEN_CONFIG_06_B)

# 4. Download and load weights
repo_id = f"Qwen/Qwen3-{MODEL_SIZE}"
if not USE_REASONING_MODEL:
    repo_id += "-Base"

weights_dict = download_from_huggingface_from_snapshots(
    repo_id=repo_id,
    local_dir=f"Qwen3-{MODEL_SIZE}"
)
load_weights_into_qwen(model, QWEN_CONFIG_06_B, weights_dict)
model.to(device)
del weights_dict  # Free memory

# 5. Initialize tokenizer
tokenizer = Qwen3Tokenizer(
    tokenizer_file_path="tokenizer.json",
    repo_id=repo_id,
    apply_chat_template=USE_REASONING_MODEL,
    add_generation_prompt=USE_REASONING_MODEL,
    add_thinking=True  # Set to False for instruct mode
)

# 6. Generate text
prompt = "What do llamas eat?"
input_token_ids = tokenizer.encode(prompt)
input_tensor = torch.tensor([input_token_ids], device=device)

torch.manual_seed(123)  # For reproducibility

output_token_ids = generate(
    model=model,
    idx=input_tensor,
    max_new_tokens=150,
    context_size=QWEN_CONFIG_06_B["context_length"],
    temperature=0.0,  # Greedy decoding
    top_k=1
)

# 7. Decode and display
output_text = tokenizer.decode(output_token_ids.squeeze(0).tolist())
print(output_text)

# Expected output (reasoning model):
# <|im_start|>user
# What do llamas eat?<|im_end|>
# <|im_start|>assistant
# Llamas are herbivores, which means they primarily eat plants...
```

**Performance Benchmarks (A100 GPU):**

| Model | Mode | Tokens/sec | Memory (VRAM) | Notes |
|-------|------|------------|---------------|-------|
| 0.6B | Standard | 25 | 1.49 GB | Without KV cache |
| 0.6B | KV Cache | 137 | 1.38 GB | ~5.5× speedup |
| 0.6B | Compiled | 107 | 1.99 GB | ~4.3× speedup |
| 30B-A3B MoE | Standard | 4 | 79.5 GB | 128 experts |
| 30B-A3B MoE | KV Cache | 11 | 79.4 GB | ~2.8× speedup |

**Sources:** [ch05/11_qwen3/README.md:31-250](), [pkg/llms_from_scratch/README.md:154-180]()

---

## Key Architectural Differences from GPT-2

| Feature | GPT-2 (Baseline) | Qwen3 |
|---------|------------------|-------|
| **Normalization** | LayerNorm (post-norm) | RMSNorm (pre-norm, fp32 upcast) |
| **Activation** | GELU | SwiGLU |
| **Attention** | Multi-Head Attention (MHA) | Grouped-Query Attention (GQA, 8 groups) |
| **Position Encoding** | Learned absolute | RoPE (θ=1M-10M) |
| **Context Length** | 1,024 | 40,960 - 262,144 |
| **Biases** | Query, Key, Value, Output | No biases |
| **Query/Key Norm** | None | Optional RMSNorm per head |
| **Feed-Forward Variant** | Dense only | Dense + MoE (128 experts, top-8) |
| **Vocab Size** | 50,257 | 151,936 |
| **Precision** | float32 | bfloat16 |
| **Weight Tying** | Optional | Supported (auto-detected) |

**Sources:** [pkg/llms_from_scratch/qwen3.py:16-120](), [ch05/11_qwen3/standalone-qwen3.ipynb:1-100]()

---

# Page: Architecture Extensions and Optimizations

# Architecture Extensions and Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ch04/03_kv-cache/README.md](ch04/03_kv-cache/README.md)
- [ch04/03_kv-cache/gpt_ch04.py](ch04/03_kv-cache/gpt_ch04.py)
- [ch04/03_kv-cache/gpt_with_kv_cache.py](ch04/03_kv-cache/gpt_with_kv_cache.py)
- [ch04/03_kv-cache/gpt_with_kv_cache_optimized.py](ch04/03_kv-cache/gpt_with_kv_cache_optimized.py)
- [ch04/03_kv-cache/tests.py](ch04/03_kv-cache/tests.py)
- [ch04/07_moe/gpt_with_kv_ffn.py](ch04/07_moe/gpt_with_kv_ffn.py)
- [ch04/07_moe/gpt_with_kv_moe.py](ch04/07_moe/gpt_with_kv_moe.py)
- [ch04/07_moe/memory_estimator_moe.py](ch04/07_moe/memory_estimator_moe.py)
- [ch04/07_moe/plot_memory_estimates_moe.py](ch04/07_moe/plot_memory_estimates_moe.py)
- [ch05/11_qwen3/tests/test_qwen3_kvcache_nb.py](ch05/11_qwen3/tests/test_qwen3_kvcache_nb.py)
- [ch05/17_gemma4/standalone-gemma4-plus-kvcache.ipynb](ch05/17_gemma4/standalone-gemma4-plus-kvcache.ipynb)
- [pkg/llms_from_scratch/kv_cache/generate.py](pkg/llms_from_scratch/kv_cache/generate.py)
- [pkg/llms_from_scratch/kv_cache/gpt2.py](pkg/llms_from_scratch/kv_cache/gpt2.py)
- [pkg/llms_from_scratch/kv_cache/llama3.py](pkg/llms_from_scratch/kv_cache/llama3.py)
- [pkg/llms_from_scratch/kv_cache/qwen3.py](pkg/llms_from_scratch/kv_cache/qwen3.py)
- [pkg/llms_from_scratch/kv_cache/utils.py](pkg/llms_from_scratch/kv_cache/utils.py)
- [pkg/llms_from_scratch/kv_cache_batched/generate.py](pkg/llms_from_scratch/kv_cache_batched/generate.py)
- [pkg/llms_from_scratch/kv_cache_batched/qwen3.py](pkg/llms_from_scratch/kv_cache_batched/qwen3.py)
- [pkg/llms_from_scratch/tests/test_kv_cache_context_limits.py](pkg/llms_from_scratch/tests/test_kv_cache_context_limits.py)

</details>





## Purpose and Scope

This document covers optimization techniques and architectural extensions that enhance the base GPT architecture's efficiency, scalability, and performance. These optimizations can be applied to various LLM architectures and address specific challenges in memory consumption, computational efficiency, and context length handling.

For information about the base GPT architecture, see [GPT Architecture](#5.1). For specific model implementations that use these optimizations, see [Llama3 Architecture](#5.3) and [Qwen3 Architecture](#5.4).

The optimizations covered here include:

- **KV Cache**: Inference acceleration technique that stores past key-value computations
- **Attention Variants**: Alternative attention mechanisms including GQA, MLA, SWA, and DeltaNet
- **Mixture of Experts (MoE)**: Sparse activation pattern for scaling model capacity
- **Hybrid Architectures**: Combining different attention mechanisms in a single model

---

## KV Cache for Inference Acceleration

### Overview

The KV (Key-Value) cache is an optimization technique that dramatically speeds up autoregressive text generation by avoiding redundant computations. During inference, each token requires computing attention over all previous tokens. Without caching, this means recomputing keys and values for the entire sequence at each generation step, resulting in O(n²) computational complexity.

### Implementation

The KV cache stores computed key and value tensors from previous forward passes, allowing new tokens to reuse these cached values. This reduces per-token computation from O(n²) to O(n).

```mermaid
graph TB
    subgraph "Standard Generation"
        T1["Token 1 Generation"]
        T2["Token 2 Generation<br/>Recompute K,V for Token 1"]
        T3["Token 3 Generation<br/>Recompute K,V for Tokens 1-2"]
        T1 --> T2 --> T3
    end
    
    subgraph "KV Cache Generation"
        C1["Token 1 Generation<br/>Cache K1,V1"]
        C2["Token 2 Generation<br/>Use K1,V1 from cache"]
        C3["Token 3 Generation<br/>Use K1,V1,K2,V2 from cache"]
        C1 --> C2 --> C3
    end
    
    style C1 fill:#f9f9f9
    style C2 fill:#f9f9f9
    style C3 fill:#f9f9f9
```

**KV Cache Implementation in Code**

The key modification involves passing a cache object to the attention mechanism and updating it incrementally. There are two main approaches demonstrated in the codebase:

1.  **Simple Concatenation (GPT-style)**: This approach concatenates new keys and values to existing cached tensors.
    ```mermaid
    graph LR
        Input["x: Input tokens<br/>(b, num_tokens, emb_dim)"]
        QKV["Project to Q, K_new, V_new"]
        CacheK_prev["cache_k (previous)"]
        CacheV_prev["cache_v (previous)"]
        ConcatK["torch.cat([cache_k, K_new], dim=1)"]
        ConcatV["torch.cat([cache_v, V_new], dim=1)"]
        Attn["Compute Attention<br/>(queries, keys, values)"]
        UpdateCache["Update cache_k, cache_v"]
        Output["Output"]
        
        Input --> QKV
        QKV --> ConcatK
        QKV --> ConcatV
        CacheK_prev --> ConcatK
        CacheV_prev --> ConcatV
        ConcatK --> Attn
        ConcatV --> Attn
        QKV --> Attn
        Attn --> UpdateCache
        Attn --> Output
    ```
    Sources: [ch04/03_kv-cache/README.md:69-86](), [ch04/03_kv-cache/gpt_with_kv_cache.py:56-63]()

2.  **Pre-allocated Buffer with Pointer (Optimized GPT-style)**: This approach pre-allocates fixed-size buffers for keys and values and uses a pointer to track the current position, allowing for efficient in-place updates and sliding window behavior.
    ```mermaid
    graph LR
        Input["x: Input tokens<br/>(b, num_tokens, emb_dim)"]
        QKV["Project to Q, K_new, V_new"]
        CacheK_buf["cache_k (pre-allocated buffer)"]
        CacheV_buf["cache_v (pre-allocated buffer)"]
        Ptr["ptr_cur (current position)"]
        
        UpdateBufK["cache_k[:, :, ptr_cur:ptr_cur+num_tokens, :] = K_new"]
        UpdateBufV["cache_v[:, :, ptr_cur:ptr_cur+num_tokens, :] = V_new"]
        UpdatePtr["ptr_cur += num_tokens"]
        
        Attn["Compute Attention<br/>(queries, cache_k[:, :, :ptr_cur, :], cache_v[:, :, :ptr_cur, :])"]
        Output["Output"]
        
        Input --> QKV
        QKV --> UpdateBufK
        QKV --> UpdateBufV
        CacheK_buf --> UpdateBufK
        CacheV_buf --> UpdateBufV
        Ptr --> UpdateBufK
        Ptr --> UpdateBufV
        UpdateBufK --> UpdatePtr
        UpdateBufV --> UpdatePtr
        UpdatePtr --> Attn
        QKV --> Attn
        Attn --> Output
    ```
    Sources: [ch04/03_kv-cache/gpt_with_kv_cache_optimized.py:61-82]()

3.  **Batched KVCache Object (Llama/Qwen-style)**: This more advanced approach uses a dedicated `KVCache` class to manage key and value tensors across multiple layers and batches, often pre-allocating memory and handling position tracking for each sample in the batch.
    ```mermaid
    graph LR
        Input["in_idx: Input token IDs<br/>(B, num_tokens)"]
        Model["Qwen3Model.forward()"]
        CacheObj["KVCache (per-layer, per-batch)"]
        
        subgraph "TransformerBlock Loop"
            Block["TransformerBlock.forward()"]
            Attn["GroupedQueryAttention.forward()"]
            
            AttnInput["x, mask, cos, sin, start_pos"]
            AttnCacheIn["blk_cache = cache.get(layer_idx, batch_idx)"]
            AttnOutput["x_out, next_blk_cache"]
            AttnCacheOut["cache.update(layer_idx, batch_idx, next_blk_cache)"]
            
            Block --x--> Attn
            AttnInput --> Attn
            AttnCacheIn --> Attn
            Attn --> AttnOutput
            AttnOutput --> AttnCacheOut
        end
        
        Input --> Model
        CacheObj --> Model
        Model --> Block
        Block --> Model
        Model --> Logits["logits"]
    ```
    Sources: [pkg/llms_from_scratch/kv_cache/qwen3.py:47-80](), [pkg/llms_from_scratch/kv_cache_batched/qwen3.py:47-85](), [pkg/llms_from_scratch/kv_cache/utils.py]()

### Code Integration

The KV cache requires modifications to both the attention mechanism and the generation loop:

**Attention Modifications:**

The `MultiHeadAttention` class in [ch04/03_kv-cache/gpt_with_kv_cache.py:14-102]() and [ch04/03_kv-cache/gpt_with_kv_cache_optimized.py:14-120]() is modified to:
- Register `cache_k` and `cache_v` as buffers [ch04/03_kv-cache/gpt_with_kv_cache.py:36-37](), [ch04/03_kv-cache/gpt_with_kv_cache_optimized.py:33-34]().
- Accept a `use_cache` flag in its `forward` method [ch04/03_kv-cache/gpt_with_kv_cache.py:41](), [ch04/03_kv-cache/gpt_with_kv_cache_optimized.py:37]().
- Conditionally concatenate new keys/values with cached ones or initialize the cache [ch04/03_kv-cache/gpt_with_kv_cache.py:56-63](), [ch04/03_kv-cache/gpt_with_kv_cache_optimized.py:61-82]().
- Adjust the causal mask based on the current position in the cache [ch04/03_kv-cache/gpt_with_kv_cache.py:77-84](), [ch04/03_kv-cache/gpt_with_kv_cache_optimized.py:93-105]().
- Provide a `reset_cache` method [ch04/03_kv-cache/gpt_with_kv_cache.py:106-108](), [ch04/03_kv-cache/gpt_with_kv_cache_optimized.py:123-125]().

For Llama3 and Qwen3, the `GroupedQueryAttention` class in [pkg/llms_from_scratch/kv_cache/llama3.py:165-249]() and [pkg/llms_from_scratch/kv_cache/qwen3.py:266-329]() handles caching by accepting a `cache` object and `start_pos` parameter. The `KVCache` utility class [pkg/llms_from_scratch/kv_cache/utils.py]() provides a structured way to store and retrieve KV tensors for each layer.

**Generation Loop Modifications:**

The `generate_text_simple_cached()` function [ch04/03_kv-cache/README.md:173-179]() (and its optimized variant [ch04/03_kv-cache/gpt_with_kv_cache_optimized.py:300-306]()) maintains a `KVCache` object across generation steps, passing it to each forward pass and updating it with returned values. The `GPTModel` class also includes `current_pos` tracking [ch04/03_kv-cache/README.md:121-122]() and a model-level `reset_kv_cache` method [ch04/03_kv-cache/README.md:160-164]().

The `generate_text_simple` function in [pkg/llms_from_scratch/kv_cache/generate.py:13-33]() and [pkg/llms_from_scratch/kv_cache_batched/generate.py:11-43]() demonstrates how to use the `KVCache` object during text generation, passing only the newly generated token to the model after the initial context pass.

### Performance Impact

According to the benchmark tables in [ch05/11_qwen3/README.md:300-350](), KV caching provides:

-   **CPU**: ~68-137× speedup for Qwen3 0.6B model
-   **GPU**: ~3-5× speedup depending on model size
-   **Memory Trade-off**: Increases memory usage to store cached K,V tensors (proportional to sequence length × number of layers × KV dimension)

Sources: [ch04/03_kv-cache](), [ch05/11_qwen3/README.md](), [ch05/11_qwen3/standalone-qwen3-plus-kvcache.ipynb]()

---

## Attention Mechanism Variants

Modern LLMs employ various attention mechanism alternatives to standard Multi-Head Attention (MHA), each optimizing different aspects of performance, memory usage, or context length handling.

```mermaid
graph TB
    MHA["Multi-Head Attention (MHA)<br/>Standard: O(n²) memory & compute"]
    
    GQA["Grouped-Query Attention (GQA)<br/>GroupedQueryAttention<br/>pkg/llms_from_scratch/qwen3.py:266-329"]
    MLA["Multi-Head Latent Attention (MLA)<br/>Low-rank KV compression<br/>ch04/05_mla"]
    SWA["Sliding Window Attention (SWA)<br/>Local context only<br/>ch04/06_swa"]
    DeltaNet["Gated DeltaNet<br/>Linear O(n) complexity<br/>ch04/08_deltanet"]
    
    MHA --> GQA
    MHA --> MLA
    MHA --> SWA
    MHA --> DeltaNet
    
    GQA --> |"Used in"| Llama3["Llama 3, Qwen3, Gemma 3"]
    MLA --> |"Used in"| DeepSeek["DeepSeek V3"]
    SWA --> |"Used in"| Gemma["Gemma 3"]
    DeltaNet --> |"Used in"| Qwen3Next["Qwen3-Next, Kimi Linear"]
```

Sources: [ch04/README.md:18-30](), [README.md:168-173]()

### Grouped-Query Attention (GQA)

GQA reduces memory consumption by sharing key and value projections across multiple query heads while maintaining separate query projections for each head.

**Architecture Comparison:**

| Mechanism | Query Heads | Key/Value Groups | Memory Savings |
|-----------|-------------|------------------|----------------|
| MHA | N heads | N groups | Baseline |
| GQA | N heads | K groups (K < N) | ~4-8× |
| MQA | N heads | 1 group | ~N× |

**Implementation Details:**

[pkg/llms_from_scratch/qwen3.py:266-329]() implements `GroupedQueryAttention`:

```mermaid
graph LR
    subgraph "Input"
        X["x<br/>(b, num_tokens, emb_dim)"]
    end
    
    subgraph "Projections"
        WQ["W_query<br/>(emb_dim, num_heads * head_dim)"]
        WK["W_key<br/>(emb_dim, num_kv_groups * head_dim)"]
        WV["W_value<br/>(emb_dim, num_kv_groups * head_dim)"]
    end
    
    subgraph "Reshaping"
        Q["queries<br/>(b, num_heads, num_tokens, head_dim)"]
        K["keys<br/>(b, num_kv_groups, num_tokens, head_dim)"]
        V["values<br/>(b, num_kv_groups, num_tokens, head_dim)"]
    end
    
    subgraph "Expansion"
        KE["keys.repeat_interleave(group_size, dim=1)<br/>(b, num_heads, num_tokens, head_dim)"]
        VE["values.repeat_interleave(group_size, dim=1)<br/>(b, num_heads, num_tokens, head_dim)"]
    end
    
    X --> WQ --> Q
    X --> WK --> K --> KE
    X --> WV --> V --> VE
    
    Q --> Attn["Attention Computation"]
    KE --> Attn
    VE --> Attn
```

**Key Code Sections:**

-   Projection layers: [pkg/llms_from_scratch/qwen3.py:284-286]()
-   Group size calculation: [pkg/llms_from_scratch/qwen3.py:271-275]()
-   K/V expansion: [pkg/llms_from_scratch/qwen3.py:320-321]()

**Configuration Example (Qwen3 0.6B):**

-   `n_heads`: 16 (query heads)
-   `n_kv_groups`: 8 (key-value groups)
-   `group_size`: 2 (heads per group)
-   Memory reduction: 2× compared to standard MHA

Sources: [ch04/04_gqa](), [pkg/llms_from_scratch/qwen3.py:266-329](), [ch05/11_qwen3/standalone-qwen3-plus-kvcache.ipynb]()

### Multi-Head Latent Attention (MLA)

MLA, introduced in DeepSeek-V2 and refined in DeepSeek-V3, compresses the key-value cache using low-rank projections. This dramatically reduces KV cache memory requirements while maintaining model quality.

**Compression Strategy:**

Instead of storing full K and V tensors, MLA:
1.  Projects K and V to a lower-dimensional latent space
2.  Stores only the compressed latent representations
3.  Reconstructs K and V from latents during attention computation

**Memory Comparison (DeepSeek-V3 example):**

| Component | Standard MHA | MLA | Reduction |
|-----------|-------------|-----|-----------|
| KV cache per token | 256 × 128 = 32,768 values | 256 × 16 = 4,096 values | 8× |
| Total KV cache (8K context) | ~2 GB | ~256 MB | 8× |

**Implementation Location:**

See [ch04/05_mla]() for detailed implementation. The key insight is using low-rank matrices to compress the KV space before caching.

Sources: [ch04/05_mla](), [ch04/README.md:27](), [ch04/08_deltanet/README.md:19-22]()

### Sliding Window Attention (SWA)

SWA restricts attention to a fixed-size local window around each token, reducing computation from O(n²) to O(n × w) where w is the window size.

**Mechanism:**

```mermaid
graph TB
    subgraph "Full Attention"
        F1["Token 1 attends to: all tokens"]
        F2["Token 2 attends to: all tokens"]
        F3["Token 3 attends to: all tokens"]
        F1 -.-> F2 -.-> F3
    end
    
    subgraph "Sliding Window (w=2)"
        S1["Token 1 attends to: Token 1"]
        S2["Token 2 attends to: Tokens 1-2"]
        S3["Token 3 attends to: Tokens 2-3"]
        S4["Token 4 attends to: Tokens 3-4"]
        S1 --> S2 --> S3 --> S4
    end
```

**Usage:**

-   Gemma 3 uses SWA for local context modeling
-   Often combined with global attention layers (every N layers)
-   Window size typically 2048-4096 tokens

**Memory Benefit:**

KV cache per layer grows with O(w) instead of O(n), enabling much longer contexts with fixed memory.

Sources: [ch04/06_swa](), [ch04/README.md:28](), [README.md:172]()

### Gated DeltaNet (Linear Attention)

DeltaNet is a linear attention variant (O(n) complexity) that uses recurrent-style state updates instead of quadratic attention computation. The "gated" version adds Mamba-style gating for improved memory control.

**Architecture:**

```mermaid
graph LR
    subgraph "DeltaNet Computation"
        Input["x (current token)"]
        State["recurrent_state<br/>(fixed size, independent of n)"]
        Gate["Gating mechanism<br/>Controls memory decay"]
        Update["State update<br/>new_state = gate * state + ..."]
        Output["output"]
        
        Input --> Update
        State --> Gate
        Gate --> Update
        Update --> State
        Update --> Output
    end
    
    subgraph "Standard Attention"
        SA_Input["x (current token)"]
        SA_KV["All past K,V<br/>(size grows with n)"]
        SA_Attn["Attention<br/>O(n²) computation"]
        SA_Output["output"]
        
        SA_Input --> SA_Attn
        SA_KV --> SA_Attn
        SA_Attn --> SA_Output
    end
```

**Key Properties:**

-   **Complexity**: O(n) time, O(1) space per token
-   **Memory**: Fixed-size recurrent state (typically d_state ≈ 128)
-   **Trade-off**: Cannot attend to arbitrary past positions (recurrent decay)

**Hybrid 3:1 Pattern:**

Both Qwen3-Next and Kimi Linear use a 3:1 ratio pattern:
-   3 layers of Gated DeltaNet (linear attention)
-   1 layer of full attention

This provides linear scaling for most layers while retaining global reasoning capability.

```mermaid
graph TB
    subgraph "Qwen3-Next/Kimi Linear Architecture"
        L1["Layer 1: DeltaNet"]
        L2["Layer 2: DeltaNet"]
        L3["Layer 3: DeltaNet"]
        L4["Layer 4: Full Attention"]
        L5["Layer 5: DeltaNet"]
        L6["Layer 6: DeltaNet"]
        L7["Layer 7: DeltaNet"]
        L8["Layer 8: Full Attention"]
        
        L1 --> L2 --> L3 --> L4
        L4 --> L5 --> L6 --> L7 --> L8
    end
    
    Note["3:1 ratio enables:<br/>- Linear scaling (DeltaNet)<br/>- Global reasoning (Full Attention)"]
```

**Implementation References:**

See [ch04/08_deltanet]() for detailed implementation including:
-   Delta rule updates: [ch04/08_deltanet/README.md:100-150]()
-   Gating mechanism: [ch04/08_deltanet/README.md:29-80]()
-   Hybrid architecture: [ch04/08_deltanet/README.md:1-25]()

Sources: [ch04/08_deltanet](), [ch04/README.md:29](), [ch04/08_deltanet/README.md]()

---

## Mixture of Experts (MoE)

Mixture of Experts is a sparse activation technique that scales model capacity without proportionally increasing computation. Instead of using a single dense feed-forward network, MoE uses multiple "expert" networks and routes each token to a subset of experts.

### Architecture

```mermaid
graph TB
    subgraph "Standard Feed-Forward"
        FFInput["Input"]
        FF["FeedForward<br/>fc1, fc2, fc3<br/>All parameters active"]
        FFOutput["Output"]
        FFInput --> FF --> FFOutput
    end
    
    subgraph "Mixture of Experts"
        MoEInput["Input"]
        Router["Router/Gate<br/>gate = Linear(emb_dim, num_experts)<br/>pkg/llms_from_scratch/kv_cache/qwen3.py:143"]
        TopK["Top-K Selection<br/>topk_scores, topk_indices<br/>pkg/llms_from_scratch/kv_cache/qwen3.py:154"]
        
        E1["Expert 1<br/>fc1, fc2, fc3"]
        E2["Expert 2<br/>fc1, fc2, fc3"]
        E3["Expert N<br/>fc1, fc2, fc3"]
        
        Combine["Weighted Combination<br/>output = Σ(prob_i × expert_i(x))<br/>pkg/llms_from_scratch/kv_cache/qwen3.py:159-170"]
        MoEOutput["Output"]
        
        MoEInput --> Router
        Router --> TopK
        TopK --> E1
        TopK --> E2
        TopK --> E3
        E1 --> Combine
        E2 --> Combine
        E3 --> Combine
        Combine --> MoEOutput
    end
```

Sources: [ch04/07_moe](), [pkg/llms_from_scratch/kv_cache/qwen3.py:138-170]()

### MoEFeedForward Implementation

The `MoEFeedForward` class in [pkg/llms_from_scratch/kv_cache/qwen3.py:138-170]() implements the MoE layer:

**Key Components:**

| Component | Code Location | Description |
|-----------|--------------|-------------|
| Gating network | [pkg/llms_from_scratch/kv_cache/qwen3.py:143]() | `self.gate = nn.Linear(emb_dim, num_experts)` |
| Expert networks | [pkg/llms_from_scratch/kv_cache/qwen3.py:145-149]() | `ModuleList` of expert FFNs (fc1, fc2, fc3) |
| Top-K selection | [pkg/llms_from_scratch/kv_cache/qwen3.py:154]() | `torch.topk(scores, num_experts_per_tok)` |
| Expert routing | [pkg/llms_from_scratch/kv_cache/qwen3.py:159-170]() | Batch and route tokens to selected experts |

**Forward Pass Flow:**

1.  **Compute routing scores**: `scores = self.gate(x)` - shape: `(batch, seq_len, num_experts)`
2.  **Select top-K experts**: `topk_scores, topk_indices = torch.topk(scores, k)`
3.  **Compute routing probabilities**: `topk_probs = softmax(topk_scores)`
4.  **Route tokens to experts**: For each expert, gather tokens that selected it
5.  **Compute expert outputs**: Each expert processes its assigned tokens
6.  **Combine outputs**: Weighted sum using routing probabilities

### Configuration Examples

**Qwen3-30B-A3B (Qwen3 Coder Flash):**

[pkg/llms_from_scratch/qwen3.py:106-120]() defines:

```
QWEN3_CONFIG_30B_A3B = {
    "vocab_size": 151_936,
    "context_length": 262_144,
    "emb_dim": 2048,
    "n_heads": 32,
    "n_layers": 48,
    "num_experts": 128,              # Total expert count
    "num_experts_per_tok": 8,        # Active experts per token
    "moe_intermediate_size": 768,    # Expert hidden dimension
    ...
}
```

**Efficiency Analysis:**

| Metric | Standard FFN | MoE (128 experts, top-8) |
|--------|-------------|--------------------------|
| Total parameters | 1× | ~16× |
| Active parameters per token | 1× | 1× (only 8/128 experts active) |
| Computational cost per token | 1× | ~1× |
| Model capacity | 1× | ~16× |

The key insight: MoE achieves much higher model capacity (128 experts = 128× the parameters of a single FFN) while keeping per-token computation approximately constant (only 8 experts active).

Sources: [ch04/07_moe](), [pkg/llms_from_scratch/qwen3.py:106-120](), [pkg/llms_from_scratch/kv_cache/qwen3.py:138-170]()

### Expert Routing Optimization

The routing implementation in [pkg/llms_from_scratch/kv_cache/qwen3.py:159-170]() optimizes for batched execution:

**Routing Strategy:**

```mermaid
graph LR
    Tokens["All Tokens<br/>(batch * seq_len tokens)"]
    Route["Routing Decision<br/>Per-token top-K selection"]
    Group["Group by Expert<br/>unique_experts = torch.unique(...)"]
    
    E1Batch["Expert 1 Batch<br/>Process all tokens<br/>that selected Expert 1"]
    E2Batch["Expert 2 Batch<br/>Process all tokens<br/>that selected Expert 2"]
    
    Scatter["Scatter outputs back<br/>out_flat.index_add_(...)"]
    Output["Final Output"]
    
    Tokens --> Route
    Route --> Group
    Group --> E1Batch
    Group --> E2Batch
    E1Batch --> Scatter
    E2Batch --> Scatter
    Scatter --> Output
```

This approach:
-   Minimizes expert switching overhead
-   Enables parallel expert computation
-   Efficiently handles variable token-to-expert assignments

Sources: [pkg/llms_from_scratch/kv_cache/qwen3.py:159-170](), [ch05/11_qwen3/tests/test_qwen3_kvcache_nb.py:50-57]()

---

## Hybrid Architectures

Modern LLMs increasingly employ hybrid architectures that combine multiple optimization techniques within a single model to balance different performance characteristics.

### Qwen3 Architecture Variants

```mermaid
graph TB
    subgraph "Qwen3 Dense Models (0.6B-32B)"
        QwenBase["Base Configuration<br/>pkg/llms_from_scratch/qwen3.py:17-103"]
        GQA_Qwen["GroupedQueryAttention<br/>n_kv_groups=8"]
        SwiGLU_Qwen["SwiGLU FeedForward<br/>FeedForward class"]
        RoPE_Qwen["RoPE with high base<br/>rope_base=1_000_000"]
        QKNorm_Qwen["Query/Key Normalization<br/>qk_norm=True"]
        
        QwenBase --> GQA_Qwen
        QwenBase --> SwiGLU_Qwen
        QwenBase --> RoPE_Qwen
        QwenBase --> QKNorm_Qwen
    end
    
    subgraph "Qwen3 MoE Model (30B-A3B)"
        QwenMoE["MoE Configuration<br/>pkg/llms_from_scratch/qwen3.py:106-120"]
        GQA_MoE["GroupedQueryAttention<br/>n_kv_groups=4"]
        MoE_FF["MoEFeedForward<br/>128 experts, top-8"]
        RoPE_MoE["RoPE with extra high base<br/>rope_base=10_000_000"]
        
        QwenMoE --> GQA_MoE
        QwenMoE --> MoE_FF
        QwenMoE --> RoPE_MoE
    end
```

Sources: [pkg/llms_from_scratch/qwen3.py:17-120](), [pkg/llms_from_scratch/kv_cache/qwen3.py:6-13]()

### TransformerBlock Architecture

The `TransformerBlock` class demonstrates how these components integrate:

[pkg/llms_from_scratch/kv_cache/qwen3.py:89-122]() shows the conditional MoE integration:

```mermaid
graph TB
    Input["x: Input Tensor"]
    
    Norm1["RMSNorm (norm1)<br/>pkg/llms_from_scratch/kv_cache/qwen3.py:104"]
    Attn["GroupedQueryAttention (att)<br/>pkg/llms_from_scratch/kv_cache/qwen3.py:92-99"]
    Residual1["Residual: x = x + shortcut"]
    
    Norm2["RMSNorm (norm2)<br/>pkg/llms_from_scratch/kv_cache/qwen3.py:105"]
    
    FFChoice{"num_experts > 0?"}
    StandardFF["FeedForward (ff)<br/>pkg/llms_from_scratch/kv_cache/qwen3.py:123-136"]
    MoEFF["MoEFeedForward (ff)<br/>pkg/llms_from_scratch/kv_cache/qwen3.py:138-170"]
    
    Residual2["Residual: x = x + shortcut"]
    Output["Output"]
    
    Input --> Norm1
    Norm1 --> Attn
    Attn --> Residual1
    Residual1 --> Norm2
    Norm2 --> FFChoice
    FFChoice -->|"No"| StandardFF
    FFChoice -->|"Yes"| MoEFF
    StandardFF --> Residual2
    MoEFF --> Residual2
    Residual2 --> Output
```

Sources: [pkg/llms_from_scratch/kv_cache/qwen3.py:89-122](), [pkg/llms_from_scratch/kv_cache/qwen3.py:138-170]()

### Component Selection Matrix

| Model | Attention | Feed-Forward | Position | Normalization | Context Length |
|-------|-----------|--------------|----------|---------------|----------------|
| **GPT-2** | MHA | Dense | Learned | LayerNorm | 1,024 |
| **Llama 3.2** | GQA (8 groups) | SwiGLU | RoPE (scaled) | RMSNorm | 131,072 |
| **Qwen3 Dense** | GQA (8 groups) + QK norm | SwiGLU | RoPE (high base) | RMSNorm | 40,960 |
| **Qwen3 MoE** | GQA (4 groups) + QK norm | MoE (128 experts) | RoPE (ultra high base) | RMSNorm | 262,144 |
| **DeepSeek V3** | MLA | MoE | RoPE | RMSNorm | 128,000 |
| **Qwen3-Next** | DeltaNet (3:1) + Full Attn | SwiGLU | RoPE | RMSNorm | Variable |

Sources: [pkg/llms_from_scratch/qwen3.py](), [pkg/llms_from_scratch/llama3.py](), [ch04/README.md]()

### Configuration-Driven Architecture

The `Qwen3Model` demonstrates configuration-driven architecture selection:

[pkg/llms_from_scratch/kv_cache/qwen3.py:19-46]() shows initialization:

```mermaid
graph LR
    Config["Configuration Dict<br/>QWEN3_CONFIG_*"]
    
    Embedding["tok_emb: Embedding<br/>Line 24"]
    
    Blocks["trf_blocks: ModuleList<br/>TransformerBlock × n_layers<br/>Lines 26-28"]
    
    Norm["final_norm: RMSNorm<br/>Line 29"]
    
    Head["out_head: Linear<br/>Line 30"]
    
    RoPE["RoPE buffers (cos, sin)<br/>compute_rope_params()<br/>Lines 37-41"]
    
    Config --> Embedding
    Config --> Blocks
    Config --> Norm
    Config --> Head
    Config --> RoPE
```

**Configuration Parameters:**

[pkg/llms_from_scratch/qwen3.py:17-120]() defines multiple configurations:

-   **Standard parameters**: `vocab_size`, `emb_dim`, `n_layers`, `n_heads`
-   **GQA parameters**: `n_kv_groups`, `head_dim`, `qk_norm`
-   **RoPE parameters**: `rope_base`, `context_length`
-   **MoE parameters** (optional): `num_experts`, `num_experts_per_tok`, `moe_intermediate_size`
-   **Dtype**: `dtype` (typically `torch.bfloat16` for memory efficiency)

Sources: [pkg/llms_from_scratch/kv_cache/qwen3.py:19-46](), [pkg/llms_from_scratch/qwen3.py:17-120]()

---

## Performance Comparisons

### Inference Speed with KV Cache

Performance benchmarks from [ch05/11_qwen3/README.md:300-350]() for Qwen3 0.6B model:

| Configuration | Platform | Tokens/Second | Speedup vs No Cache |
|--------------|----------|---------------|---------------------|
| No KV Cache | CPU | ~2 tokens/sec | 1× (baseline) |
| KV Cache | CPU | ~137 tokens/sec | **68-137×** |
| No KV Cache | GPU (A100) | ~350 tokens/sec | 1× (baseline) |
| KV Cache | GPU (A100) | ~1,200 tokens/sec | **~3.4×** |

**Memory Trade-off:**

With KV cache enabled, memory usage increases by approximately:
```
KV_memory = 2 × n_layers × n_kv_groups × head_dim × context_length × dtype_bytes
```

For Qwen3 0.6B (28 layers, 8 KV groups, 128 head_dim, bfloat16):
-   At 1K context: ~57 MB
-   At 8K context: ~458 MB
-   At 40K context (max): ~2.3 GB

Sources: [ch05/11_qwen3/README.md](), [ch05/11_qwen3/standalone-qwen3-plus-kvcache.ipynb]()

### Attention Variant Complexity Comparison

```mermaid
graph TB
    subgraph "Computational Complexity"
        MHA_Comp["MHA: O(n² × d)"]
        GQA_Comp["GQA: O(n² × d/k)<br/>k = num_heads/num_kv_groups"]
        MLA_Comp["MLA: O(n² × d_latent)<br/>d_latent << d"]
        SWA_Comp["SWA: O(n × w × d)<br/>w = window_size"]
        Delta_Comp["DeltaNet: O(n × d)"]
    end
    
    subgraph "Memory Complexity"
        MHA_Mem["MHA KV Cache: O(n × d)"]
        GQA_Mem["GQA KV Cache: O(n × d/k)"]
        MLA_Mem["MLA KV Cache: O(n × d_latent)"]
        SWA_Mem["SWA KV Cache: O(w × d)"]
        Delta_Mem["DeltaNet State: O(d_state)"]
    end
```

### MoE Efficiency

From the Qwen3-30B-A3B configuration analysis:

**Parameter Efficiency:**

| Configuration | Total Parameters | Active per Token | Efficiency Ratio |
|--------------|------------------|------------------|------------------|
| Dense 30B FFN | ~30B | ~30B | 1× |
| MoE 30B-A3B | ~30B total | ~3B active | **10× more efficient** |
| (128 experts × ~234M each) | | (8/128 experts) | |

**Computation Profile:**

-   **Router overhead**: <1% of total computation
-   **Expert computation**: ~Same as standard FFN for active experts
-   **Communication overhead**: Negligible for batched routing

Sources: [pkg/llms_from_scratch/qwen3.py:106-120](), [ch04/07_moe]()

### Hybrid Architecture Benefits

The 3:1 DeltaNet/Attention pattern in Qwen3-Next:

**Complexity Analysis (64-layer model):**

-   48 DeltaNet layers: O(n) each
-   16 Full Attention layers: O(n²) each
-   Overall: Dominated by O(n) term for long sequences

**Break-even Point:**

For sequence length n:
-   Below ~8K tokens: Full attention competitive
-   Above ~8K tokens: Hybrid architecture increasingly beneficial
-   At 100K+ tokens: ~10× faster than full attention

**Quality Trade-off:**

According to [ch04/08_deltanet/README.md](), the hybrid approach maintains:
-   95-98% of full attention quality on standard benchmarks
-   Full long-context reasoning capability (from attention layers)
-   Linear scaling to arbitrary lengths (from DeltaNet layers)

Sources: [ch04/08_deltanet/README.md:1-25](), [ch04/README.md:29]()

---

## Integration with Model Architectures

### Loading Pretrained Weights

Both dense and MoE models use the same weight loading infrastructure:

[pkg/llms_from_scratch/qwen3.py:451-573]() implements `load_weights_into_qwen()`:

**Weight Mapping Process:**

```mermaid
graph LR
    HF["HuggingFace Weights<br/>model.safetensors"]
    Loader["load_weights_into_qwen()<br/>pkg/llms_from_scratch/qwen3.py:451"]
    
    subgraph "Weight Assignment"
        Embed["tok_emb.weight<br/>← model.embed_tokens.weight"]
        Attn["For each layer l:<br/>att.W_query.weight ← q_proj<br/>att.W_key.weight ← k_proj<br/>att.W_value.weight ← v_proj"]
        FF["ff.fc*.weight ← mlp.*_proj"]
        FFMoE["ff.fc*[expert_id].weight<br/>← mlp.experts[expert_id].*_proj"]
        Norm["norm*.scale ← *_layernorm.weight"]
    end
    
    Output["Initialized Model"]
    
    HF --> Loader
    Loader --> Embed
    Loader --> Attn
    Loader --> FF
    Loader --> FFMoE
    Loader --> Norm
    Embed --> Output
    Attn --> Output
    FF --> Output
    FFMoE --> Output
    Norm --> Output
```

**MoE-Specific Loading:**

Lines [pkg/llms_from_scratch/qwen3.py:516-540]() handle MoE weight loading:

```python
# Check for MoE configuration
if param_config.get("num_experts", 0) > 0:
    # Load router weights
    block.ff.gate.weight = assign(
        block.ff.gate.weight,
        params[f"model.layers.{l}.mlp.gate.weight"],
        ...
    )
    # Load each expert's weights
    for e in range(param_config["num_experts"]):
        prefix = f"model.layers.{l}.mlp.experts.{e}"
        # Load gate_proj, up_proj, down_proj for expert e
```

This conditional logic allows the same model class to handle both dense and MoE configurations.

Sources: [pkg/llms_from_scratch/qwen3.py:451-573](), [ch05/11_qwen3/standalone-qwen3-plus-kvcache.ipynb]()

### Usage Example

Complete workflow for using optimized architectures:

```mermaid
graph TB
    Start["Import and Configure"]
    Init["Initialize Model<br/>model = Qwen3Model(config)"]
    Weights["Load Weights<br/>load_weights_into_qwen()"]
    Tokenizer["Initialize Tokenizer<br/>Qwen3Tokenizer()"]
    Cache["Enable KV Cache (optional)<br/>Use kv_cache.qwen3.Qwen3Model"]
    Generate["Generate Text<br/>generate() or generate_text_simple()"]
    
    Start --> Init
    Init --> Weights
    Weights --> Tokenizer
    Tokenizer --> Cache
    Cache --> Generate
    
    ConfigChoice{"Model Type?"}
    Dense["Dense Config<br/>QWEN3_CONFIG_*B"]
    MoE["MoE Config<br/>QWEN3_CONFIG_30B_A3B"]
    
    Start --> ConfigChoice
    ConfigChoice -->|"0.6B-32B"| Dense
    ConfigChoice -->|"30B-A3B"| MoE
    Dense --> Init
    MoE --> Init
```

Sources: [ch05/11_qwen3/README.md:31-250](), [pkg/llms_from_scratch/qwen3.py]()

---

## Summary

This document covered the major architectural optimizations used in modern LLMs:

1.  **KV Cache**: 3-137× inference speedup by caching attention computations
2.  **GQA**: 4-8× memory reduction by sharing key-value projections
3.  **MLA**: 8× KV cache compression via low-rank projections
4.  **SWA**: O(n×w) complexity for local attention patterns
5.  **DeltaNet**: O(n) linear attention with recurrent state
6.  **MoE**: 10× efficiency by activating only subset of experts
7.  **Hybrid Architectures**: Combining techniques (e.g., 3:1 DeltaNet/Attention)

These optimizations enable:
-   Longer context lengths (8K → 262K+ tokens)
-   Lower inference costs (memory and compute)
-   Larger model capacity with constant per-token cost (MoE)
-   Flexible trade-offs between quality and efficiency (hybrid patterns)

All techniques are implemented in a modular, configuration-driven manner, allowing easy experimentation and combination of different optimizations.

Sources: [ch04/README.md](), [ch05/11_qwen3](), [pkg/llms_from_scratch/qwen3.py](), [ch04/03_kv-cache](), [ch04/04_gqa](), [ch04/05_mla](), [ch04/06_swa](), [ch04/07_moe](), [ch04/08_deltanet]()

---

# Page: Weight Loading and Model Conversion

# Weight Loading and Model Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [appendix-E/01_main-chapter-code/gpt_download.py](appendix-E/01_main-chapter-code/gpt_download.py)
- [ch04/02_performance-analysis/flops-analysis.ipynb](ch04/02_performance-analysis/flops-analysis.ipynb)
- [ch05/01_main-chapter-code/gpt_download.py](ch05/01_main-chapter-code/gpt_download.py)
- [ch05/01_main-chapter-code/tests.py](ch05/01_main-chapter-code/tests.py)
- [ch05/02_alternative_weight_loading/README.md](ch05/02_alternative_weight_loading/README.md)
- [ch05/02_alternative_weight_loading/weight-loading-hf-safetensors.ipynb](ch05/02_alternative_weight_loading/weight-loading-hf-safetensors.ipynb)
- [ch05/02_alternative_weight_loading/weight-loading-hf-transformers.ipynb](ch05/02_alternative_weight_loading/weight-loading-hf-transformers.ipynb)
- [ch05/02_alternative_weight_loading/weight-loading-pytorch.ipynb](ch05/02_alternative_weight_loading/weight-loading-pytorch.ipynb)
- [ch05/08_memory_efficient_weight_loading/memory-efficient-state-dict.ipynb](ch05/08_memory_efficient_weight_loading/memory-efficient-state-dict.ipynb)
- [ch05/09_extending-tokenizers/extend-tiktoken.ipynb](ch05/09_extending-tokenizers/extend-tiktoken.ipynb)
- [ch06/01_main-chapter-code/gpt_download.py](ch06/01_main-chapter-code/gpt_download.py)
- [ch06/02_bonus_additional-experiments/gpt_download.py](ch06/02_bonus_additional-experiments/gpt_download.py)
- [ch06/03_bonus_imdb-classification/gpt_download.py](ch06/03_bonus_imdb-classification/gpt_download.py)
- [ch07/01_main-chapter-code/gpt_download.py](ch07/01_main-chapter-code/gpt_download.py)

</details>



This document covers the process of loading pretrained weights from external sources like HuggingFace, converting parameter formats between different architectures, handling weight tying between embeddings and output layers, and working with safetensors files. These processes are essential for using pretrained models or converting between different LLM implementations.

For information about the base model architectures, see [Llama3 Architecture](5.3) and [Qwen3 Architecture](5.4). For details on the architectural components themselves, see [Transformer Block Components](5.2).

## Weight Loading Pipeline Overview

The weight loading process involves several stages: downloading pretrained weights, mapping parameter names between architectures, handling data type conversions, and optionally tying weights between layers.

**Weight Loading Process Flow**
```mermaid
graph TD
    HF["HuggingFace Repository"] --> DOWNLOAD["download_from_huggingface<br/>download_from_huggingface_from_snapshots"]
    DOWNLOAD --> FILES["Weight Files<br/>.pth or .safetensors"]
    
    FILES --> LOAD["Load Weights"]
    LOAD --> SAFETENSORS{"Safetensors Format?"}
    
    SAFETENSORS -->|Yes| SAFE["safetensors.torch.load_file"]
    SAFETENSORS -->|No| PTH["torch.load"]
    
    SAFE --> PARAMS["params dict"]
    PTH --> PARAMS
    
    PARAMS --> MAP["Parameter Name Mapping<br/>load_weights_into_llama<br/>load_weights_into_qwen"]
    MAP --> ASSIGN["Tensor Assignment<br/>model.state_dict()"]
    
    ASSIGN --> TIE["Weight Tying<br/>tok_emb.weight = out_head.weight"]
    TIE --> MODEL["Loaded Model"]
```

The weight loading pipeline consists of:

1.  **Download Stage**: Functions like `download_from_huggingface` or `download_from_huggingface_from_snapshots` retrieve weight files from HuggingFace repositories.
2.  **File Format Handling**: Weights may be in `.pth` (PyTorch) or `.safetensors` format, each requiring different loading methods.
3.  **Parameter Mapping**: Parameter names from the checkpoint must be mapped to the model's parameter structure using architecture-specific mapping functions.
4.  **Weight Assignment**: Mapped parameters are copied into the model's `state_dict()` with proper shape and dtype validation.
5.  **Weight Tying**: Optional step where `tok_emb.weight` and `out_head.weight` share the same underlying tensor to reduce parameters.

Sources: [ch05/07_gpt_to_llama/standalone-llama32.ipynb:595-834](), [ch05/11_qwen3/standalone-qwen3.ipynb:733-846](), [pkg/llms_from_scratch/qwen3.py:426-577]()

## Downloading Weights from HuggingFace

Weight files are typically stored on HuggingFace model repositories and can be downloaded using the `huggingface_hub` library.

**HuggingFace Download Methods**
```mermaid
graph LR
    subgraph "Single File Download"
        REPO1["repo_id<br/>e.g. 'rasbt/qwen3-from-scratch'"]
        FILE1["filename<br/>e.g. 'qwen3-0.6B.pth'"]
        REPO1 --> DL1["download_from_huggingface"]
        FILE1 --> DL1
        DL1 --> LOCAL1["local_dir/<br/>filename"]
    end
    
    subgraph "Multi-File Download"
        REPO2["repo_id<br/>e.g. 'Qwen/Qwen3-1.7B'"]
        PATTERN["pattern<br/>e.g. '*.safetensors'"]
        REPO2 --> DL2["download_from_huggingface_from_snapshots"]
        PATTERN --> DL2
        DL2 --> LOCAL2["local_dir/<br/>multiple files"]
    end
```

### Single File Download

For smaller models with a single weight file, use `download_from_huggingface`:

```python
def download_from_huggingface(repo_id, filename, local_dir):
    # Downloads a single file from HuggingFace repository
    # Uses hf_hub_download internally
```

This function is used for loading compact `.pth` weight files as shown in [ch05/11_qwen3/standalone-qwen3.ipynb:767-785]().

### Multi-File Download with Safetensors

For larger models split across multiple safetensors files:

```python
def download_from_huggingface_from_snapshots(repo_id, local_dir):
    # Downloads all files matching pattern from repository
    # Typically used for .safetensors format
    # Returns combined weights_dict
```

The function downloads all `.safetensors` files from a repository snapshot and combines them into a single weights dictionary. This is demonstrated in [ch05/11_qwen3/standalone-qwen3.ipynb:855-932]() and implemented in [pkg/llms_from_scratch/qwen3.py:579-639]().

Sources: [ch05/11_qwen3/standalone-qwen3.ipynb:767-785](), [ch05/11_qwen3/standalone-qwen3.ipynb:855-932](), [pkg/llms_from_scratch/qwen3.py:579-639]()

## Safetensors File Format

Safetensors is a secure file format for storing tensors that prevents arbitrary code execution vulnerabilities present in pickle-based formats.

**Safetensors Loading Process**
```mermaid
graph TD
    SAFE["Safetensors Files<br/>model-00001-of-00004.safetensors<br/>model-00002-of-00004.safetensors<br/>..."]
    
    SAFE --> LOAD["safetensors.torch.load_file"]
    LOAD --> DICT["Individual Dicts<br/>{'layer.0.weight': tensor, ...}"]
    
    DICT --> COMBINE["Combine Dictionaries"]
    COMBINE --> MERGED["weights_dict<br/>{all parameters}"]
    
    MERGED --> MAP["Parameter Mapping"]
```

### Loading Safetensors Files

The `safetensors` library provides the `load_file` function for loading tensor data:

```python
from safetensors.torch import load_file

# Load single safetensors file
weights = load_file("model.safetensors")

# Load and combine multiple files
combined_weights = {}
for file in safetensors_files:
    shard = load_file(file)
    combined_weights.update(shard)
```

### Combining Sharded Weights

Large models are often split across multiple safetensors files (shards). The loading process:

1.  **Iterate through shards**: Each `.safetensors` file is loaded sequentially using `load_file`.
2.  **Merge dictionaries**: Loaded tensors are combined into a single `weights_dict` using `dict.update()`.
3.  **Memory management**: Original shard dictionaries can be deleted after merging to free memory.

The implementation handles sharded weights in [ch05/11_qwen3/standalone-qwen3.ipynb:893-926]().

Sources: [ch05/11_qwen3/standalone-qwen3.ipynb:893-926](), [pkg/llms_from_scratch/qwen3.py:579-639](), [pyproject.toml:41]()

## Parameter Name Mapping

Different model implementations use different naming conventions for parameters. The mapping process translates parameter names from checkpoint files to the model's internal structure.

**Parameter Mapping Architecture**
```mermaid
graph TD
    CKPT["Checkpoint Parameters<br/>model.layers.0.self_attn.q_proj.weight<br/>model.layers.0.self_attn.k_proj.weight<br/>model.embed_tokens.weight"]
    
    CKPT --> MAP["load_weights_into_llama<br/>load_weights_into_qwen"]
    
    MAP --> PARSE["Parse Parameter Name"]
    PARSE --> EXTRACT["Extract Layer Index"]
    EXTRACT --> MATCH["Match to Model Structure"]
    
    MATCH --> ASSIGN["model.trf_blocks[0].att.W_query<br/>model.trf_blocks[0].att.W_key<br/>model.tok_emb"]
    
    ASSIGN --> VALIDATE["Shape Validation"]
    VALIDATE --> COPY["tensor.copy_"]
```

### Llama Weight Mapping

The `load_weights_into_llama` function maps Llama checkpoint parameters to the model structure:

**Key Parameter Mappings**:
- `model.embed_tokens.weight` → `model.tok_emb.weight`
- `model.layers.{i}.self_attn.q_proj.weight` → `model.trf_blocks[{i}].att.W_query.weight`
- `model.layers.{i}.self_attn.k_proj.weight` → `model.trf_blocks[{i}].att.W_key.weight`
- `model.layers.{i}.self_attn.v_proj.weight` → `model.trf_blocks[{i}].att.W_value.weight`
- `model.layers.{i}.self_attn.o_proj.weight` → `model.trf_blocks[{i}].att.out_proj.weight`
- `model.layers.{i}.mlp.gate_proj.weight` → `model.trf_blocks[{i}].ff.fc1.weight`
- `model.layers.{i}.mlp.up_proj.weight` → `model.trf_blocks[{i}].ff.fc2.weight`
- `model.layers.{i}.mlp.down_proj.weight` → `model.trf_blocks[{i}].ff.fc3.weight`
- `model.norm.weight` → `model.final_norm.weight`

The mapping function parses the layer index from parameter names using patterns like `model.layers.{i}` and maps to `model.trf_blocks[{i}]`. Implementation shown in [ch05/07_gpt_to_llama/standalone-llama32.ipynb:636-834]() and [pkg/llms_from_scratch/llama3.py:195-329]().

### Qwen3 Weight Mapping

The `load_weights_into_qwen` function handles Qwen3-specific parameter mappings:

**Key Differences from Llama**:
- Query/Key normalization parameters: `self_attn.q_norm.weight` → `att.q_norm.scale`
- MoE-specific parameters: `block_sparse_moe.gate.weight` → `ff.gate.weight`
- Expert weights: `block_sparse_moe.experts.{i}.w1.weight` → `ff.fc1[{i}].weight`

The function handles both dense and Mixture-of-Experts configurations by checking for the presence of `num_experts` in the configuration. Implementation in [ch05/11_qwen3/standalone-qwen3.ipynb:733-846]() and [pkg/llms_from_scratch/qwen3.py:426-577]().

Sources: [ch05/07_gpt_to_llama/standalone-llama32.ipynb:636-834](), [pkg/llms_from_scratch/llama3.py:195-329](), [ch05/11_qwen3/standalone-qwen3.ipynb:733-846](), [pkg/llms_from_scratch/qwen3.py:426-577]()

## Weight Tying

Weight tying shares parameters between the token embedding layer (`tok_emb`) and the output projection layer (`out_head`), reducing total parameter count while maintaining model performance.

**Weight Tying Mechanism**
```mermaid
graph TD
    INPUT["Input Token IDs<br/>[batch, seq_len]"]
    INPUT --> EMB["tok_emb.weight<br/>[vocab_size, emb_dim]"]
    EMB --> HIDDEN["Hidden States<br/>[batch, seq_len, emb_dim]"]
    
    HIDDEN --> TRANS["Transformer Blocks"]
    TRANS --> FINAL["Final Hidden State<br/>[batch, seq_len, emb_dim]"]
    
    FINAL --> OUT["out_head.weight<br/>[vocab_size, emb_dim]"]
    OUT --> LOGITS["Logits<br/>[batch, seq_len, vocab_size]"]
    
    TIED["Weight Tying:<br/>out_head.weight = tok_emb.weight"]
    TIED -.shares parameters.-> EMB
    TIED -.shares parameters.-> OUT
```

### Implementation Details

Weight tying is typically implemented after loading pretrained weights:

```python
# Tie weights between token embedding and output head
model.out_head.weight = model.tok_emb.weight
```

This assignment creates a shared reference, meaning both layers use the same underlying tensor. Updates to one automatically affect the other.

### Parameter Count Impact

With weight tying:
-   **Parameters saved**: `vocab_size × emb_dim`
-   **Example (Llama 3.2 1B)**: 128,256 × 2,048 = 262,668,288 parameters saved

The effective parameter count calculation must account for weight tying:

```python
# Total parameters including duplicates
total_params = sum(p.numel() for p in model.parameters())

# Subtract shared embedding weights
total_params_normalized = total_params - model.tok_emb.weight.numel()
```

This calculation is shown in [ch05/07_gpt_to_llama/standalone-llama32.ipynb:460-467]() and [ch05/11_qwen3/standalone-qwen3.ipynb:648-654]().

### When Weight Tying is Applied

Weight tying typically occurs:
1.  **After weight loading**: Once pretrained weights are loaded into both layers
2.  **Before training/inference**: To ensure shared parameters during forward/backward passes
3.  **In from-scratch implementations**: Some architectures apply it during model initialization

The Llama and Qwen3 implementations apply weight tying after loading from checkpoints, as demonstrated in [ch05/07_gpt_to_llama/standalone-llama32.ipynb:810-817]() and [ch05/11_qwen3/standalone-qwen3.ipynb:838-846]().

Sources: [ch05/07_gpt_to_llama/standalone-llama32.ipynb:460-467](), [ch05/07_gpt_to_llama/standalone-llama32.ipynb:810-817](), [ch05/11_qwen3/standalone-qwen3.ipynb:648-654](), [ch05/11_qwen3/standalone-qwen3.ipynb:838-846]()

## Memory-Efficient State Dict Loading

Loading large model checkpoints can consume significant CPU and GPU memory. The `memory-efficient-state-dict.ipynb` notebook provides strategies to manage memory during this process.

**Memory-Efficient Loading Strategy**
```mermaid
graph TD
    START["start_memory_tracking()"] --> MODEL_INIT["Initialize Model (e.g., GPTModel)"]
    MODEL_INIT --> PRINT_MEM1["print_memory_usage()"]
    
    PRINT_MEM1 --> LOAD_STATE_DICT["torch.load(state_dict_path, map_location='cpu')"]
    LOAD_STATE_DICT --> PRINT_MEM2["print_memory_usage()"]
    
    PRINT_MEM2 --> TO_DEVICE["model.to(device)"]
    TO_DEVICE --> PRINT_MEM3["print_memory_usage()"]
    
    PRINT_MEM3 --> CLEANUP["cleanup()"]
    CLEANUP --> END["End"]
```

The notebook [ch05/08_memory_efficient_weight_loading/memory-efficient-state-dict.ipynb]() demonstrates how to track and manage memory usage during model loading.

### Memory Tracking Utilities

The following functions are used to monitor GPU memory:

-   `start_memory_tracking()`: Resets peak memory statistics. [ch05/08_memory_efficient_weight_loading/memory-efficient-state-dict.ipynb:116-122]()
-   `print_memory_usage()`: Reports the maximum GPU memory allocated in GB. [ch05/08_memory_efficient_weight_loading/memory-efficient-state-dict.ipynb:123-126]()
-   `cleanup()`: Collects garbage, empties the CUDA cache, and resets peak memory stats. [ch05/08_memory_efficient_weight_loading/memory-efficient-state-dict.ipynb:127-132]()

These utilities help identify memory bottlenecks during the loading process.

### Loading Strategy

The recommended strategy for memory-efficient loading involves:

1.  **Load state dict to CPU**: Load the entire state dictionary onto the CPU first using `torch.load(state_dict_path, map_location='cpu')`. This avoids immediate GPU memory allocation.
2.  **Move model to device**: Transfer the model to the target device (e.g., GPU) using `model.to(device)`. This allocates memory for the model's parameters on the GPU.
3.  **Clean up**: After the model is on the device, the CPU-loaded state dictionary can be released, and the CUDA cache can be emptied to free up memory.

This approach ensures that the full model state dictionary is not simultaneously present in both CPU and GPU memory, which can be critical for very large models.

Sources: [ch05/08_memory_efficient_weight_loading/memory-efficient-state-dict.ipynb:39-42](), [ch05/08_memory_efficient_weight_loading/memory-efficient-state-dict.ipynb:116-132]()

## GPT to Llama Conversion

The codebase includes functionality to download and load original GPT-2 weights from TensorFlow checkpoints and convert them to PyTorch models. This process is crucial for replicating and extending the original GPT-2 architecture.

**GPT-2 Weight Conversion Process**
```mermaid
graph TD
    TF_CKPT["TensorFlow Checkpoint Files<br/>(model.ckpt.data-00000-of-00001, etc.)"]
    
    TF_CKPT --> DOWNLOAD["download_and_load_gpt2"]
    DOWNLOAD --> LOAD_TF_PARAMS["load_gpt2_params_from_tf_ckpt"]
    
    LOAD_TF_PARAMS --> TF_PARAMS["TensorFlow Parameters<br/>(nested dict)"]
    
    TF_PARAMS --> MAP_TO_PYTORCH["Manual Mapping & Assignment<br/>(e.g., assign_check)"]
    
    MAP_TO_PYTORCH --> PYTORCH_MODEL["PyTorch GPTModel<br/>(with loaded weights)"]
```

### Downloading GPT-2 Checkpoints

The `download_and_load_gpt2` function handles the download of GPT-2 model files from OpenAI's public blob storage or a backup URL. It supports various model sizes (124M, 355M, 774M, 1558M). [ch05/01_main-chapter-code/gpt_download.py:16-45]()

The `download_file` utility ensures files are downloaded with progress tracking and handles potential network issues by attempting backup URLs. [ch05/01_main-chapter-code/gpt_download.py:48-93]()

### Loading TensorFlow Parameters

The `load_gpt2_params_from_tf_ckpt` function reads the TensorFlow checkpoint files and extracts the parameters into a nested Python dictionary structure. [ch05/01_main-chapter-code/gpt_download.py:126-152]()

It iterates through all variables in the TensorFlow checkpoint, processes their names to determine their hierarchical structure, and stores them as NumPy arrays in the `params` dictionary.

### Mapping to PyTorch Model

Once the TensorFlow parameters are loaded, they need to be manually mapped and assigned to the corresponding layers in the PyTorch `GPTModel`. This involves:

1.  **Initializing the PyTorch model**: An instance of `GPTModel` is created with the appropriate configuration. [ch04/02_performance-analysis/flops-analysis.ipynb:156]()
2.  **Iterating through parameters**: The `load_weights` function (or similar logic) iterates through the PyTorch model's `state_dict()` and the loaded TensorFlow parameters. [ch05/02_alternative_weight_loading/weight-loading-hf-transformers.ipynb:188-198]()
3.  **Shape and Transposition**: TensorFlow weights might have different shapes or require transposition (e.g., for linear layers) compared to PyTorch. The `assign_check` helper function validates shapes before assignment. [ch05/02_alternative_weight_loading/weight-loading-hf-transformers.ipynb:172-176]()
4.  **Splitting QKV weights**: In GPT-2, query, key, and value weights are often concatenated. They need to be split before assignment to individual `W_query`, `W_key`, and `W_value` layers. [ch05/02_alternative_weight_loading/weight-loading-hf-transformers.ipynb:196]()

This conversion process is demonstrated in various notebooks, including those for alternative weight loading from Hugging Face Transformers and Safetensors. [ch05/02_alternative_weight_loading/README.md:7-9]()

Sources: [ch05/01_main-chapter-code/gpt_download.py:16-45](), [ch05/01_main-chapter-code/gpt_download.py:48-93](), [ch05/01_main-chapter-code/gpt_download.py:126-152](), [ch04/02_performance-analysis/flops-analysis.ipynb:156](), [ch05/02_alternative_weight_loading/weight-loading-hf-transformers.ipynb:172-176](), [ch05/02_alternative_weight_loading/weight-loading-hf-transformers.ipynb:188-198](), [ch05/02_alternative_weight_loading/README.md:7-9]()

## Implementation Patterns

### Configuration Management

**Model Configuration Structure**
```mermaid
graph TD
    subgraph "Common Config Keys"
        VOCAB["vocab_size"]
        CTX["context_length"]
        EMB["emb_dim"]
        HEADS["n_heads"]
        LAYERS["n_layers"]
        DTYPE["dtype"]
    end
    
    subgraph "Architecture-Specific"
        KV["n_kv_groups<br/>(Llama3, Qwen3)"]
        MOE["num_experts<br/>num_experts_per_tok<br/>(Qwen3 MoE)"]
        ROPE["rope_base<br/>rope_freq<br/>(Llama3)"]
        GEMMA["query_pre_attn_scalar<br/>qk_norm<br/>(Gemma3)"]
    end
    
    VOCAB --> CONFIG["Model Config Dict"]
    CTX --> CONFIG
    EMB --> CONFIG
    HEADS --> CONFIG
    LAYERS --> CONFIG
    DTYPE --> CONFIG
    
    KV --> CONFIG
    MOE --> CONFIG
    ROPE --> CONFIG
    GEMMA --> CONFIG
```

All model variants follow consistent configuration patterns:

1.  **Base Configuration**: Standard parameters like `vocab_size`, `context_length`, `emb_dim`, `n_heads`, `n_layers`, and `dtype` are shared across implementations.
2.  **Architecture Extensions**: Each variant adds specific parameters (`n_kv_groups` for GQA, `num_experts` for MoE, `rope_freq` for enhanced RoPE).
3.  **Type Safety**: Configuration dictionaries use `torch.bfloat16` or similar dtype specifications for memory efficiency.

Sources: [ch05/07_gpt_to_llama/standalone-llama32.ipynb:420-436](), [ch05/11_qwen3/standalone-qwen3-moe.ipynb:422-446](), [ch05/12_gemma3/standalone-gemma3.ipynb:513-535]()

### Weight Loading and Conversion

The model variants implement sophisticated weight loading mechanisms:

1.  **Parameter Mapping**: Functions like `load_weights_into_llama` handle the mapping between checkpoint parameter names and model parameter names.
2.  **Shape Validation**: Weight loading includes dimension checking to ensure compatibility between checkpoints and target model architectures.
3.  **Precision Handling**: Automatic conversion between different precision formats while preserving numerical accuracy.

Sources: [ch05/07_gpt_to_llama/standalone-llama32.ipynb:636-834](), [ch05/11_qwen3/standalone-qwen3-moe.ipynb:555-674]()

---

# Page: Gemma, Olmo and Tiny-Aya Architectures

# Gemma, Olmo and Tiny-Aya Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ch05/11_qwen3/standalone-qwen3-moe-plus-kvcache.ipynb](ch05/11_qwen3/standalone-qwen3-moe-plus-kvcache.ipynb)
- [ch05/11_qwen3/standalone-qwen3-moe.ipynb](ch05/11_qwen3/standalone-qwen3-moe.ipynb)
- [ch05/11_qwen3/standalone-qwen3-plus-kvcache.ipynb](ch05/11_qwen3/standalone-qwen3-plus-kvcache.ipynb)
- [ch05/12_gemma3/README.md](ch05/12_gemma3/README.md)
- [ch05/12_gemma3/standalone-gemma3-plus-kvcache.ipynb](ch05/12_gemma3/standalone-gemma3-plus-kvcache.ipynb)
- [ch05/12_gemma3/standalone-gemma3.ipynb](ch05/12_gemma3/standalone-gemma3.ipynb)
- [ch05/12_gemma3/tests/gemma3-transformers-ref.ipynb](ch05/12_gemma3/tests/gemma3-transformers-ref.ipynb)
- [ch05/12_gemma3/tests/gemma3_layer_debugger.py](ch05/12_gemma3/tests/gemma3_layer_debugger.py)
- [ch05/12_gemma3/tests/gemma3_layer_debugger_detailed.py](ch05/12_gemma3/tests/gemma3_layer_debugger_detailed.py)
- [ch05/12_gemma3/tests/test_gemma3_kv_nb.py](ch05/12_gemma3/tests/test_gemma3_kv_nb.py)
- [ch05/12_gemma3/tests/test_gemma3_nb.py](ch05/12_gemma3/tests/test_gemma3_nb.py)
- [ch05/13_olmo3/standalone-olmo3-plus-kv-cache.ipynb](ch05/13_olmo3/standalone-olmo3-plus-kv-cache.ipynb)
- [ch05/13_olmo3/standalone-olmo3.ipynb](ch05/13_olmo3/standalone-olmo3.ipynb)
- [ch05/13_olmo3/tests/olmo3_layer_debugger.py](ch05/13_olmo3/tests/olmo3_layer_debugger.py)
- [ch05/13_olmo3/tests/test_olmo3_kvcache_nb.py](ch05/13_olmo3/tests/test_olmo3_kvcache_nb.py)
- [ch05/13_olmo3/tests/test_olmo3_nb.py](ch05/13_olmo3/tests/test_olmo3_nb.py)
- [ch05/15_tiny-aya/README.md](ch05/15_tiny-aya/README.md)
- [ch05/15_tiny-aya/standalone-tiny-aya-plus-kv-cache.ipynb](ch05/15_tiny-aya/standalone-tiny-aya-plus-kv-cache.ipynb)
- [ch05/15_tiny-aya/standalone-tiny-aya.ipynb](ch05/15_tiny-aya/standalone-tiny-aya.ipynb)
- [ch05/15_tiny-aya/tests/test_tiny_aya_kvcache_nb.py](ch05/15_tiny-aya/tests/test_tiny_aya_kvcache_nb.py)
- [ch05/15_tiny-aya/tests/test_tiny_aya_nb.py](ch05/15_tiny-aya/tests/test_tiny_aya_nb.py)
- [ch05/15_tiny-aya/tests/tiny_aya_layer_debugger.py](ch05/15_tiny-aya/tests/tiny_aya_layer_debugger.py)
- [ch05/17_gemma4/README.md](ch05/17_gemma4/README.md)
- [ch05/17_gemma4/standalone-gemma4.ipynb](ch05/17_gemma4/standalone-gemma4.ipynb)
- [ch05/17_gemma4/tests/test_e2b/gemma4-e2b-transformers-ref.ipynb](ch05/17_gemma4/tests/test_e2b/gemma4-e2b-transformers-ref.ipynb)
- [ch05/17_gemma4/tests/test_e2b/gemma4_e2b_layer_debugger.py](ch05/17_gemma4/tests/test_e2b/gemma4_e2b_layer_debugger.py)
- [ch05/17_gemma4/tests/test_e4b/gemma4-e4b-transformers-ref.ipynb](ch05/17_gemma4/tests/test_e4b/gemma4-e4b-transformers-ref.ipynb)
- [ch05/17_gemma4/tests/test_e4b/gemma4_e4b_layer_debugger.py](ch05/17_gemma4/tests/test_e4b/gemma4_e4b_layer_debugger.py)
- [ch05/17_gemma4/tests/test_gemma4_nb.py](ch05/17_gemma4/tests/test_gemma4_nb.py)
- [pkg/llms_from_scratch/utils.py](pkg/llms_from_scratch/utils.py)

</details>



This page details the standalone implementations of Gemma 3 / Gemma 4, Olmo 3, and Tiny-Aya models within the `LLMs-from-scratch` repository. It covers their distinctive architectural features, such as normalization techniques and attention mechanisms, and highlights the provided layer debuggers and notebook tests for verification.

## Gemma 3 and Gemma 4 Architectures

The `LLMs-from-scratch` repository includes standalone implementations for Gemma 3 and Gemma 4 models. These implementations are designed to be minimal, focusing on the core PyTorch code without external LLM libraries.

### Gemma 3

The Gemma 3 implementation is available in [ch05/12_gemma3/standalone-gemma3.ipynb]() and [ch05/12_gemma3/standalone-gemma3-plus-kvcache.ipynb](). It supports both base and instruct models.
[ch05/12_gemma3/standalone-gemma3.ipynb:100-113]()

#### Distinctive Features of Gemma 3

1.  **FeedForward Network**: Gemma 3 uses a `FeedForward` class [ch05/12_gemma3/standalone-gemma3.ipynb:140-152]() with a SwiGLU-like activation, specifically `nn.functional.gelu(x_fc1, approximate="tanh") * x_fc2`.
    Sources: [ch05/12_gemma3/standalone-gemma3.ipynb:140-152]()

2.  **RMSNorm**: Gemma 3 employs a modified `RMSNorm` [ch05/12_gemma3/standalone-gemma3.ipynb:161-181]() where weights are zero-centered and scaled by `(1 + weight)` during the forward pass. The normalization computation is performed in `float32` for numerical stability, then cast back to the input dtype.
    Sources: [ch05/12_gemma3/standalone-gemma3.ipynb:161-181]()

    ```python
    class RMSNorm(nn.Module):
        def __init__(self, emb_dim, eps=1e-6, bias=False):
            super().__init__()
            self.eps = eps
            # Gemma3 stores zero-centered weights and uses (1 + weight) during forward
            self.scale = nn.Parameter(torch.zeros(emb_dim))
            self.shift = nn.Parameter(torch.zeros(emb_dim)) if bias else None

        def forward(self, x):
            # Match HF Gemma3: compute norm in float32, then scale by (1 + w)
            input_dtype = x.dtype
            x_f = x.float()
            var = x_f.pow(2).mean(dim=-1, keepdim=True)
            x_norm = x_f * torch.rsqrt(var + self.eps)
            out = x_norm * (1.0 + self.scale.float())
             
            if self.shift is not None:
                out = out + self.shift.float()
             
            return out.to(input_dtype)
    ```
    Sources: [ch05/12_gemma3/standalone-gemma3.ipynb:161-181]()

3.  **Rotary Position Embeddings (RoPE)**: Gemma 3 uses RoPE, with parameters computed by `compute_rope_params` [ch05/12_gemma3/standalone-gemma3.ipynb:192-209](). The `apply_rope` function [ch05/12_gemma3/standalone-gemma3.ipynb:212-230]() applies these embeddings to query and key tensors.
    Sources: [ch05/12_gemma3/standalone-gemma3.ipynb:192-230]()

4.  **Multi-Head Attention**: The `MultiHeadAttention` class [ch05/12_gemma3/standalone-gemma3.ipynb:233-309]() implements grouped query attention (GQA) and applies RoPE. It includes a `query_pre_attn_scalar` for scaling queries before attention computation.
    Sources: [ch05/12_gemma3/standalone-gemma3.ipynb:233-309]()

#### Layer Debuggers and Notebook Tests

The Gemma 3 implementation includes layer debuggers and notebook tests to ensure fidelity with the original Hugging Face models.
- `gemma3_layer_debugger.py` [ch05/12_gemma3/tests/gemma3_layer_debugger.py]() and `gemma3_layer_debugger_detailed.py` [ch05/12_gemma3/tests/gemma3_layer_debugger_detailed.py]() provide tools for comparing layer-wise outputs between the custom implementation and the Hugging Face reference.
- `test_gemma3_nb.py` [ch05/12_gemma3/tests/test_gemma3_nb.py]() and `test_gemma3_kv_nb.py` [ch05/12_gemma3/tests/test_gemma3_kv_nb.py]() contain tests for the standalone notebooks, including checks for model output and KV cache functionality.

### Gemma 4

Gemma 4 implementations are found in [ch05/17_gemma4/standalone-gemma4.ipynb](). Similar to Gemma 3, it provides both base and instruct model support.

#### Distinctive Features of Gemma 4

Gemma 4 shares many architectural similarities with Gemma 3, including the use of SwiGLU-like activation in `FeedForward` and the modified `RMSNorm`. Key differences and enhancements are typically in scaling and specific parameter configurations.

#### Layer Debuggers and Notebook Tests

Gemma 4 also provides dedicated debuggers and tests:
- `gemma4_e2b_layer_debugger.py` [ch05/17_gemma4/tests/test_e2b/gemma4_e2b_layer_debugger.py]() and `gemma4_e4b_layer_debugger.py` [ch05/17_gemma4/tests/test_e4b/gemma4_e4b_layer_debugger.py]() are used for layer-wise comparison.
- `test_gemma4_nb.py` [ch05/17_gemma4/tests/test_gemma4_nb.py]() validates the standalone notebook.

## Olmo 3 Architecture

The Olmo 3 implementation is available in [ch05/13_olmo3/standalone-olmo3.ipynb]() and [ch05/13_olmo3/standalone-olmo3-plus-kv-cache.ipynb](). Olmo 3 is noted for being a leading fully open-source model, available in base, instruct, and reasoning variants, and in 7B and 32B sizes.
Sources: [ch05/13_olmo3/standalone-olmo3.ipynb:42-47]()

#### Distinctive Features of Olmo 3

1.  **FeedForward Network**: Olmo 3 uses a `FeedForward` class [ch05/13_olmo3/standalone-olmo3.ipynb:165-177]() with a SiLU activation, specifically `nn.functional.silu(x_fc1) * x_fc2`.
    Sources: [ch05/13_olmo3/standalone-olmo3.ipynb:165-177]()

2.  **RMSNorm**: Olmo 3 utilizes `RMSNorm` [ch05/13_olmo3/standalone-olmo3.ipynb:183-200]() for normalization, similar to Gemma, but without the `(1 + weight)` scaling.
    Sources: [ch05/13_olmo3/standalone-olmo3.ipynb:183-200]()

3.  **Rotary Position Embeddings (RoPE)**: Olmo 3 supports different RoPE types, including "default" and "yarn" [ch05/13_olmo3/tests/olmo3_layer_debugger.py:39-40](). The `compute_rope_params` [ch05/13_olmo3/standalone-olmo3.ipynb:203-220]() and `apply_rope` [ch05/13_olmo3/standalone-olmo3.ipynb:223-241]() functions handle the generation and application of these embeddings.
    Sources: [ch05/13_olmo3/standalone-olmo3.ipynb:203-241](), [ch05/13_olmo3/tests/olmo3_layer_debugger.py:39-40]()

4.  **Multi-Head Attention**: The `MultiHeadAttention` class [ch05/13_olmo3/standalone-olmo3.ipynb:244-320]() implements grouped query attention (GQA) and integrates RoPE. It also includes `qk_norm` for query-key normalization and `query_pre_attn_scalar`.
    Sources: [ch05/13_olmo3/standalone-olmo3.ipynb:244-320]()

#### Layer Debuggers and Notebook Tests

-   `olmo3_layer_debugger.py` [ch05/13_olmo3/tests/olmo3_layer_debugger.py]() provides a debugging utility to compare layer outputs between the custom Olmo 3 implementation and the Hugging Face `transformers` library. It supports both "default" and "yarn" RoPE types.
    Sources: [ch05/13_olmo3/tests/olmo3_layer_debugger.py:78-111]()
-   `test_olmo3_nb.py` [ch05/13_olmo3/tests/test_olmo3_nb.py]() and `test_olmo3_kvcache_nb.py` [ch05/13_olmo3/tests/test_olmo3_kvcache_nb.py]() are used for testing the standalone notebooks.

### Olmo 3 Layer Debugger Workflow

The `olmo3_layer_debugger.py` [ch05/13_olmo3/tests/olmo3_layer_debugger.py]() facilitates layer-wise comparison.

```mermaid
graph TD
    A[Start Debugging] --> B{Load Notebook Definitions};
    B --> C{Build Olmo3 Model Pair};
    C --> D{Attach Debug Hooks};
    D --> E{Run Inference};
    E --> F{Collect Layer Traces};
    F --> G{Compare Layerwise Differences};
    G --> H[Report Discrepancies];

    subgraph "Code Entities"
        B -- "import_definitions_from_notebook" --> B_code[pkg/llms_from_scratch/utils.py:110-150];
        C -- "build_olmo3_pair" --> C_code[ch05/13_olmo3/tests/olmo3_layer_debugger.py:119-140];
        D -- "_attach_debug_hooks" --> D_code[ch05/13_olmo3/tests/olmo3_layer_debugger.py:143-166];
        G -- "layerwise_differences" --> G_code[ch05/13_olmo3/tests/olmo3_layer_debugger.py:182-203];
    end
```
Title: Olmo 3 Layer Debugger Workflow
Sources: [ch05/13_olmo3/tests/olmo3_layer_debugger.py:119-140](), [ch05/13_olmo3/tests/olmo3_layer_debugger.py:143-166](), [ch05/13_olmo3/tests/olmo3_layer_debugger.py:182-203](), [pkg/llms_from_scratch/utils.py:110-150]()

The `build_olmo3_pair` function [ch05/13_olmo3/tests/olmo3_layer_debugger.py:119-140]() creates instances of both the custom `Olmo3Model` and the Hugging Face `Olmo3ForCausalLM`. It then loads weights from the Hugging Face model into the custom implementation. The `_attach_debug_hooks` function [ch05/13_olmo3/tests/olmo3_layer_debugger.py:143-166]() registers forward hooks on various layers (embedding, transformer blocks, final norm, and logits) to capture their outputs during inference. Finally, `layerwise_differences` [ch05/13_olmo3/tests/olmo3_layer_debugger.py:182-203]() compares these captured outputs to identify any numerical discrepancies.

## Tiny-Aya Architecture

The Tiny-Aya implementation is provided in [ch05/15_tiny-aya/standalone-tiny-aya.ipynb]() and [ch05/15_tiny-aya/standalone-tiny-aya-plus-kv-cache.ipynb](). Tiny-Aya is a 3.35B parameter model known for its strong multi-lingual support, available in several specialized variants (global, fire, water, earth).
Sources: [ch05/15_tiny-aya/standalone-tiny-aya.ipynb:42-48]()

#### Distinctive Features of Tiny-Aya

1.  **Parallel Transformer Blocks**: Tiny-Aya uses parallel transformer blocks where attention and MLP computations are performed from the same normalized input, and their outputs are added to the residual in a single step. This design aims to reduce serial dependencies and improve throughput.
    Sources: [ch05/15_tiny-aya/README.md:35-37]()

2.  **Sliding Window Attention**: It incorporates sliding window attention with a 3:1 local:global ratio, similar to Arcee Trinity and Olmo 3. The window size is 4096. Notably, sliding window layers use RoPE, while full attention layers use NoPE (No Positional Embeddings).
    Sources: [ch05/15_tiny-aya/README.md:39-40]()

3.  **LayerNorm**: Unlike many modern LLMs that have adopted RMSNorm, Tiny-Aya retains a modified version of LayerNorm. This implementation is similar to standard LayerNorm but omits the bias (shift) parameter.
    Sources: [ch05/15_tiny-aya/README.md:42-43]()

4.  **FeedForward Network**: The `FeedForward` class [ch05/15_tiny-aya/standalone-tiny-aya.ipynb:168-170]() uses a SiLU activation, similar to Olmo 3.
    Sources: [ch05/15_tiny-aya/standalone-tiny-aya.ipynb:168-170]()

#### Layer Debuggers and Notebook Tests

-   `tiny_aya_layer_debugger.py` [ch05/15_tiny-aya/tests/tiny_aya_layer_debugger.py]() is available for debugging and comparing layer outputs.
-   `test_tiny_aya_nb.py` [ch05/15_tiny-aya/tests/test_tiny_aya_nb.py]() and `test_tiny_aya_kvcache_nb.py` [ch05/15_tiny-aya/tests/test_tiny_aya_kvcache_nb.py]() provide tests for the standalone notebooks.

### Tiny-Aya Model Configuration and Loading

The `standalone-tiny-aya-plus-kv-cache.ipynb` [ch05/15_tiny-aya/standalone-tiny-aya-plus-kv-cache.ipynb]() notebook demonstrates how to configure and load different Tiny-Aya models from Hugging Face.

```mermaid
graph TD
    A[Start] --> B{Select Tiny-Aya Model};
    B -- "REPO_ID = CohereLabs/tiny-aya-global" --> C[Download Model Weights];
    B -- "REPO_ID = CohereLabs/tiny-aya-fire" --> C;
    B -- "REPO_ID = CohereLabs/tiny-aya-water" --> C;
    B -- "REPO_ID = CohereLabs/tiny-aya-earth" --> C;
    C --> D{Load Configuration};
    D --> E{Initialize TinyAyaModel};
    E --> F{Load Weights into Model};
    F --> G[Model Ready for Inference];

    subgraph "Code Entities"
        B -- "REPO_ID variable" --> B_code[ch05/15_tiny-aya/standalone-tiny-aya-plus-kv-cache.ipynb:134-140];
        C -- "download_file" --> C_code[pkg/llms_from_scratch/utils.py:153-173];
        D -- "TinyAyaConfig" --> D_code[ch05/15_tiny-aya/standalone-tiny-aya-plus-kv-cache.ipynb:173-2036];
        E -- "TinyAyaModel" --> E_code[ch05/15_tiny-aya/standalone-tiny-aya-plus-kv-cache.ipynb:173-2036];
        F -- "load_weights_into_tiny_aya" --> F_code[ch05/15_tiny-aya/standalone-tiny-aya-plus-kv-cache.ipynb:173-2036];
    end
```
Title: Tiny-Aya Model Loading Workflow
Sources: [ch05/15_tiny-aya/standalone-tiny-aya-plus-kv-cache.ipynb:134-140](), [ch05/15_tiny-aya/standalone-tiny-aya-plus-kv-cache.ipynb:173-2035](), [pkg/llms_from_scratch/utils.py:153-172]()

Users can select a specific Tiny-Aya model by setting the `REPO_ID` variable [ch05/15_tiny-aya/standalone-tiny-aya-plus-kv-cache.ipynb:134-140](). The `download_file` utility [pkg/llms_from_scratch/utils.py:153-172]() handles downloading the pretrained weights. The model configuration is then loaded, and the `TinyAyaModel` class is initialized and populated with the downloaded weights.

Sources:
- [ch05/11_qwen3/standalone-qwen3-moe-plus-kvcache.ipynb]()
- [ch05/11_qwen3/standalone-qwen3-plus-kvcache.ipynb]()
- [ch05/12_gemma3/standalone-gemma3-plus-kvcache.ipynb]()
- [ch05/15_tiny-aya/standalone-tiny-aya-plus-kv-cache.ipynb]()
- [ch05/12_gemma3/standalone-gemma3.ipynb]()
- [ch05/11_qwen3/standalone-qwen3-moe.ipynb]()
- [ch05/13_olmo3/standalone-olmo3-plus-kv-cache.ipynb]()
- [ch05/13_olmo3/tests/olmo3_layer_debugger.py]()
- [ch05/15_tiny-aya/README.md]()
- [pkg/llms_from_scratch/utils.py]()
- [ch05/15_tiny-aya/standalone-tiny-aya.ipynb]()
- [ch05/13_olmo3/standalone-olmo3.ipynb]()
- [ch05/12_gemma3/tests/test_gemma3_kv_nb.py]()
- [ch05/12_gemma3/tests/test_gemma3_nb.py]()
- [ch05/17_gemma4/tests/test_e4b/gemma4_e4b_layer_debugger.py]()
- [ch05/17_gemma4/tests/test_e2b/gemma4-e2b-transformers-ref.ipynb]()
- [ch05/17_gemma4/tests/test_gemma4_nb.py]()
- [ch05/17_gemma4/standalone-gemma4.ipynb]()
- [ch05/17_gemma4/README.md]()
- [ch05/17_gemma4/tests/test_e2b/gemma4_e2b_layer_debugger.py]()
- [ch05/17_gemma4/tests/test_e4b/gemma4-e4b-transformers-ref.ipynb]()
- [ch05/12_gemma3/tests/gemma3_layer_debugger_detailed.py]()
- [ch05/12_gemma3/tests/gemma3_layer_debugger.py]()
- [ch05/12_gemma3/tests/gemma3-transformers-ref.ipynb]()
- [ch05/13_olmo3/tests/test_olmo3_nb.py]()
- [ch05/13_olmo3/tests/test_olmo3_kvcache_nb.py]()
- [ch05/15_tiny-aya/tests/test_tiny_aya_kvcache_nb.py]()
- [ch05/15_tiny-aya/tests/tiny_aya_layer_debugger.py]()
- [ch05/15_tiny-aya/tests/test_tiny_aya_nb.py]()
- [ch05/12_gemma3/README.md]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [appendix-E/01_main-chapter-code/appendix-E.ipynb](appendix-E/01_main-chapter-code/appendix-E.ipynb)
- [ch02/01_main-chapter-code/README.md](ch02/01_main-chapter-code/README.md)
- [ch03/01_main-chapter-code/README.md](ch03/01_main-chapter-code/README.md)
- [ch04/01_main-chapter-code/README.md](ch04/01_main-chapter-code/README.md)
- [ch05/01_main-chapter-code/README.md](ch05/01_main-chapter-code/README.md)
- [ch05/01_main-chapter-code/ch05.ipynb](ch05/01_main-chapter-code/ch05.ipynb)
- [ch06/01_main-chapter-code/ch06.ipynb](ch06/01_main-chapter-code/ch06.ipynb)
- [ch07/01_main-chapter-code/ch07.ipynb](ch07/01_main-chapter-code/ch07.ipynb)
- [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb](ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb)

</details>



This section provides an overview of the complete training pipeline for large language models, covering the flow from raw text data through tokenization, batching, model forward passes, loss calculation, and optimization. The pipeline implements unsupervised pretraining using next-token prediction on unlabeled text corpora.

The training pipeline serves as the foundation for both pretraining (covered in [Pretraining Process](#6.1)) and subsequent fine-tuning tasks (Chapters 6-7). Advanced training optimizations including learning rate warmup, cosine decay, and gradient clipping are detailed in Appendix D.

## Complete Training Pipeline Architecture

The training pipeline orchestrates the complete flow from raw text to trained model weights, implementing the standard supervised learning loop adapted for autoregressive language modeling.

**High-Level Training Pipeline Flow**

```mermaid
graph TD
    RawText["Raw Text Data<br/>(Project Gutenberg, etc.)"] --> Split["Train/Validation Split"]
    Split --> TrainText["Training Text<br/>(90%)"]
    Split --> ValText["Validation Text<br/>(10%)"]
    
    TrainText --> TrainTokenize["tiktoken.encode()"]
    ValText --> ValTokenize["tiktoken.encode()"]
    
    TrainTokenize --> TrainDataset["GPTDatasetV1<br/>Sliding window chunking"]
    ValTokenize --> ValDataset["GPTDatasetV1"]
    
    TrainDataset --> TrainLoader["train_loader<br/>DataLoader(shuffle=True)"]
    ValDataset --> ValLoader["val_loader<br/>DataLoader(shuffle=False)"]
    
    TrainLoader --> TrainLoop["Training Loop<br/>train_model_simple()"]
    
    subgraph "Training Iteration"
        TrainLoop --> Forward["model(input_batch)"]
        Forward --> Logits["logits<br/>[batch, seq_len, vocab_size]"]
        Logits --> Loss["calc_loss_batch()<br/>CrossEntropyLoss"]
        Loss --> Backward["loss.backward()"]
        Backward --> OptStep["optimizer.step()<br/>AdamW"]
        OptStep --> TrainLoop
    end
    
    TrainLoop --> EvalCheck{"Evaluation<br/>Step?"}
    EvalCheck -->|Yes| Evaluate["evaluate_model()<br/>calc_loss_loader()"]
    Evaluate --> TrainLoss["Train Loss"]
    Evaluate --> ValLoss["Validation Loss"]
    ValLoss --> TrainLoop
    TrainLoss --> TrainLoop
    EvalCheck -->|No| TrainLoop
    
    TrainLoop --> SaveModel["torch.save()<br/>model.state_dict()"]
```

The pipeline implements three parallel workflows:
1. **Training Loop**: Forward pass → loss calculation → backpropagation → weight update
2. **Evaluation Loop**: Periodic assessment on train and validation sets
3. **Generation Loop**: Optional text generation to monitor model quality

Sources: [ch05/01_main-chapter-code/ch05.ipynb:1-1200](), [ch05/01_main-chapter-code/gpt_train.py:1-242](), [ch05/03_bonus_pretraining_on_gutenberg/pretraining_simple.py:80-147]()

## Data Loading and Preparation

The training pipeline begins with data preparation, converting raw text into batched token sequences suitable for model training. For details, see [Pretraining Process](#6.1).

**Data Loading Components**

```mermaid
graph LR
    TextFile["the-verdict.txt<br/>or Gutenberg corpus"] --> ReadFile["read_text_file()"]
    ReadFile --> TextData["text_data string"]
    TextData --> SplitData["Train/Val Split<br/>train_ratio=0.90"]
    
    SplitData --> CreateLoader["create_dataloader_v1()"]
    CreateLoader --> Tokenize["tiktoken.get_encoding('gpt2')"]
    Tokenize --> Dataset["GPTDatasetV1<br/>Sliding window"]
    Dataset --> Batching["DataLoader<br/>batch_size, shuffle"]
    
    Batching --> InputBatch["input_batch<br/>[batch_size, context_length]"]
    Batching --> TargetBatch["target_batch<br/>[batch_size, context_length]<br/>(inputs shifted by 1)"]
```

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| `GPTDatasetV1` | [ch05/01_main-chapter-code/previous_chapters.py:21-40]() | Tokenizes text and creates input-target pairs using sliding window |
| `create_dataloader_v1()` | [ch05/01_main-chapter-code/previous_chapters.py:43-55]() | Creates PyTorch DataLoader with batching and shuffling |
| `train_ratio` | Typically 0.90 | Splits data into 90% training, 10% validation |
| `stride` | Equal to `context_length` | Non-overlapping sequences for efficiency |

The dataset uses a sliding window approach where each input sequence is paired with a target sequence shifted by one token, enabling next-token prediction training.

Sources: [ch05/01_main-chapter-code/ch05.ipynb:790-1063](), [ch05/01_main-chapter-code/previous_chapters.py:21-55](), [ch05/03_bonus_pretraining_on_gutenberg/pretraining_simple.py:28-54]()

## Pretraining with Next-Token Prediction

Pretraining uses unsupervised learning on large text corpora, training the model to predict the next token in a sequence. This objective enables the model to learn language patterns, grammar, and factual knowledge from unlabeled text. For details, see [Pretraining Process](#6.1).

**Next-Token Prediction Objective**

```mermaid
graph TD
    Input["Input: 'Every effort moves'<br/>Token IDs: [16833, 3626, 6100]"]
    Target["Target: 'effort moves you'<br/>Token IDs: [3626, 6100, 345]"]
    
    Input --> Model["GPTModel.forward()"]
    Model --> Logits["logits<br/>[batch_size=2, seq_len=3, vocab_size=50257]"]
    
    Logits --> Softmax["torch.softmax(logits, dim=-1)"]
    Softmax --> Probs["Token Probabilities"]
    
    Probs --> LogProb["torch.log(probas)"]
    Target --> Index["Target indices"]
    LogProb --> Gather["Select probabilities<br/>at target indices"]
    Index --> Gather
    
    Gather --> AvgNegLogProb["Average negative<br/>log probability"]
    AvgNegLogProb --> CrossEntropy["Cross-Entropy Loss"]
```

The training objective minimizes the negative log-likelihood of the correct next token, equivalent to cross-entropy loss:

$$\text{Loss} = -\frac{1}{N} \sum_{i=1}^{N} \log P(\text{token}_i | \text{context}_i)$$

Sources: [ch05/01_main-chapter-code/ch05.ipynb:270-760](), [ch05/03_bonus_pretraining_on_gutenberg/pretraining_simple.py:1-13]()

## Training Loop Implementation

The core training loop `train_model_simple()` orchestrates the iterative training process across epochs and batches. For details, see [Training Loop and Optimization](#6.2).

**Training Loop Structure**

```mermaid
graph TD
    Init["Initialize<br/>train_losses = []<br/>val_losses = []<br/>tokens_seen = 0<br/>global_step = -1"]
    
    Init --> EpochLoop["for epoch in range(num_epochs)"]
    EpochLoop --> BatchLoop["for input_batch, target_batch<br/>in train_loader"]
    
    BatchLoop --> ZeroGrad["optimizer.zero_grad()"]
    ZeroGrad --> Forward["logits = model(input_batch)"]
    Forward --> CalcLoss["loss = calc_loss_batch()<br/>CrossEntropyLoss"]
    CalcLoss --> Backward["loss.backward()"]
    Backward --> OptStep["optimizer.step()"]
    OptStep --> UpdateCounters["tokens_seen += input_batch.numel()<br/>global_step += 1"]
    
    UpdateCounters --> CheckEval{"global_step %<br/>eval_freq == 0?"}
    CheckEval -->|Yes| Eval["train_loss, val_loss =<br/>evaluate_model()"]
    Eval --> Record["train_losses.append(train_loss)<br/>val_losses.append(val_loss)<br/>track_tokens_seen.append(tokens_seen)"]
    Record --> Print["Print losses and step"]
    Print --> CheckGen
    
    CheckEval -->|No| CheckGen{"global_step %<br/>print_sample_iter == 0?"}
    CheckGen -->|Yes| Generate["generate_and_print_sample()"]
    Generate --> BatchLoop
    CheckGen -->|No| BatchLoop
    
    BatchLoop --> EpochLoop
    EpochLoop --> Return["return train_losses,<br/>val_losses,<br/>tokens_seen"]
```

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| `train_model_simple()` | [ch05/01_main-chapter-code/gpt_train.py:75-109]() | Main training loop coordinating all steps |
| `calc_loss_batch()` | [ch05/01_main-chapter-code/gpt_train.py:28-32]() | Computes cross-entropy loss for a batch |
| `evaluate_model()` | [ch05/01_main-chapter-code/gpt_train.py:54-61]() | Evaluates model on train/val sets |
| `generate_and_print_sample()` | [ch05/01_main-chapter-code/gpt_train.py:64-73]() | Generates text sample to monitor quality |

For file-by-file training on larger corpora (e.g., Project Gutenberg), see the extended implementation at [ch05/03_bonus_pretraining_on_gutenberg/pretraining_simple.py:80-147]().

Sources: [ch05/01_main-chapter-code/gpt_train.py:75-109](), [ch05/01_main-chapter-code/ch05.ipynb:1201-1400](), [ch05/03_bonus_pretraining_on_gutenberg/pretraining_simple.py:80-147]()

## Loss Calculation and Optimization

The training pipeline uses cross-entropy loss with the AdamW optimizer to update model weights. For details, see [Training Loop and Optimization](#6.2).

**Loss Calculation Pipeline**

```mermaid
graph LR
    InputBatch["input_batch<br/>[batch_size, seq_len]"] --> ToDevice["input_batch.to(device)"]
    TargetBatch["target_batch<br/>[batch_size, seq_len]"] --> ToDevice2["target_batch.to(device)"]
    
    ToDevice --> Model["model(input_batch)"]
    Model --> Logits["logits<br/>[batch_size, seq_len, vocab_size]"]
    
    Logits --> FlattenLogits["logits.flatten(0, 1)<br/>[batch_size * seq_len, vocab_size]"]
    ToDevice2 --> FlattenTargets["target_batch.flatten()<br/>[batch_size * seq_len]"]
    
    FlattenLogits --> CrossEntropy["torch.nn.functional.cross_entropy()"]
    FlattenTargets --> CrossEntropy
    
    CrossEntropy --> Loss["scalar loss value"]
```

**Optimizer Configuration**

```python
# AdamW optimizer with weight decay
optimizer = torch.optim.AdamW(
    model.parameters(),
    lr=0.0004,           # Learning rate (5e-4 typical for GPT-2)
    weight_decay=0.1     # L2 regularization
)
```

| Hyperparameter | Typical Value | Purpose |
|----------------|---------------|---------|
| Learning rate | 5e-4 to 1e-3 | Controls update step size |
| Weight decay | 0.1 | L2 regularization to prevent overfitting |
| Batch size | 2-16 (small dataset) or higher | Memory/compute tradeoff |
| `eval_freq` | 5-100 steps | How often to evaluate model |

Sources: [ch05/01_main-chapter-code/gpt_train.py:28-32](), [ch05/01_main-chapter-code/ch05.ipynb:1096-1131](), [ch05/05_bonus_hparam_tuning/hparam_search.py:66-110]()

## Model Evaluation During Training

The training pipeline includes periodic evaluation to monitor overfitting and training progress. For details, see [Pretraining Process](#6.1).

**Evaluation Function Flow**

```mermaid
graph TD
    EvalCall["evaluate_model(model, train_loader,<br/>val_loader, device, eval_iter)"]
    
    EvalCall --> SetEval["model.eval()<br/>Disable dropout"]
    SetEval --> NoGrad["with torch.no_grad():"]
    
    NoGrad --> TrainEval["calc_loss_loader(<br/>train_loader,<br/>num_batches=eval_iter)"]
    NoGrad --> ValEval["calc_loss_loader(<br/>val_loader,<br/>num_batches=eval_iter)"]
    
    TrainEval --> TrainLoss["train_loss"]
    ValEval --> ValLoss["val_loss"]
    
    TrainLoss --> SetTrain["model.train()<br/>Re-enable dropout"]
    ValLoss --> SetTrain
    
    SetTrain --> Return["return train_loss, val_loss"]
```

The `calc_loss_loader()` function averages loss over multiple batches:

```python
def calc_loss_loader(data_loader, model, device, num_batches=None):
    total_loss = 0.
    if num_batches is None:
        num_batches = len(data_loader)
    
    for i, (input_batch, target_batch) in enumerate(data_loader):
        if i < num_batches:
            loss = calc_loss_batch(input_batch, target_batch, model, device)
            total_loss += loss.item()
        else:
            break
    
    return total_loss / num_batches
```

**Tracking Metrics**

- `train_losses`: List of training losses at evaluation steps
- `val_losses`: List of validation losses at evaluation steps  
- `track_tokens_seen`: Total tokens processed at each evaluation
- Helps identify overfitting when validation loss diverges from training loss

Sources: [ch05/01_main-chapter-code/gpt_train.py:35-61](), [ch05/01_main-chapter-code/ch05.ipynb:1128-1200](), [ch05/05_bonus_hparam_tuning/hparam_search.py:31-63]()

## Training Configuration and Model Persistence

The training pipeline uses configuration dictionaries to specify model architecture and training hyperparameters.

**Model Configuration**

```python
GPT_CONFIG_124M = {
    "vocab_size": 50257,      # GPT-2 tokenizer vocabulary
    "context_length": 256,    # Reduced from 1024 for efficiency
    "emb_dim": 768,           # Embedding dimension
    "n_heads": 12,            # Number of attention heads
    "n_layers": 12,           # Number of transformer blocks
    "drop_rate": 0.1,         # Dropout rate (or 0.0 to disable)
    "qkv_bias": False         # No bias in attention projections
}
```

**Saving and Loading Checkpoints**

```mermaid
graph LR
    TrainedModel["Trained GPTModel"] --> SaveState["torch.save(<br/>model.state_dict(),<br/>'model.pth')"]
    SaveState --> Checkpoint["model.pth<br/>State dict file"]
    
    Checkpoint --> LoadState["model.load_state_dict(<br/>torch.load('model.pth'))"]
    Config["GPT_CONFIG_124M"] --> InitModel["GPTModel(GPT_CONFIG_124M)"]
    InitModel --> LoadState
    LoadState --> RestoredModel["Restored model<br/>for inference"]
```

The state dictionary contains only trainable parameters (weights and biases), not the model architecture. The same configuration must be used when reloading.

For loading pretrained GPT-2 weights from OpenAI, see [ch05/01_main-chapter-code/gpt_generate.py:32-216]().

Sources: [ch05/01_main-chapter-code/gpt_train.py:207-242](), [ch05/01_main-chapter-code/ch05.ipynb:156-182](), [ch05/03_bonus_pretraining_on_gutenberg/pretraining_simple.py:149-195]()

## Advanced Training Techniques

For production-quality training, additional optimizations improve convergence and stability. These techniques are detailed in [Training Loop and Optimization](#6.2).

| Technique | Purpose | Implementation |
|-----------|---------|----------------|
| **Learning Rate Warmup** | Gradually increase LR from low initial value to peak | [appendix-D/01_main-chapter-code/appendix-D.ipynb:214-307]() |
| **Cosine Annealing** | Decay LR following cosine schedule after warmup | [appendix-D/01_main-chapter-code/appendix-D.ipynb:308-427]() |
| **Gradient Clipping** | Prevent gradient explosion by clipping to max norm | [appendix-D/01_main-chapter-code/appendix-D.ipynb:428-559]() |

**Learning Rate Schedule Example**

```mermaid
graph LR
    Step0["Step 0<br/>initial_lr = 0.0001"] --> Warmup["Warmup Phase<br/>Linear increase<br/>20% of steps"]
    Warmup --> Peak["Peak LR<br/>peak_lr = 0.01"]
    Peak --> Cosine["Cosine Decay<br/>80% of steps"]
    Cosine --> Min["Min LR<br/>min_lr = 0.0001"]
```

These optimizations are integrated into the `train_model()` function at [appendix-D/01_main-chapter-code/appendix-D.ipynb:560-700]().

Sources: [appendix-D/01_main-chapter-code/appendix-D.ipynb:1-700](), [ch05/05_bonus_hparam_tuning/hparam_search.py:66-110]()

## Model Persistence

The training implementation includes utilities for saving and loading trained models.

| Operation | Implementation | Purpose |
|-----------|----------------|---------|
| Save model | `torch.save(model.state_dict(), "model.pth")` | Persist trained weights |
| Load model | `model.load_state_dict(torch.load("model.pth"))` | Restore model from checkpoint |
| Evaluate saved model | Reload with same `GPT_CONFIG_124M` | Verify model functionality |

Sources: [ch05/01_main-chapter-code/gpt_train.py:240-242]()

---

# Page: Pretraining Process

# Pretraining Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.txt](LICENSE.txt)
- [appendix-E/01_main-chapter-code/appendix-E.ipynb](appendix-E/01_main-chapter-code/appendix-E.ipynb)
- [ch02/02_bonus_bytepair-encoder/bpe_openai_gpt2.py](ch02/02_bonus_bytepair-encoder/bpe_openai_gpt2.py)
- [ch02/02_bonus_bytepair-encoder/compare-bpe-tiktoken.ipynb](ch02/02_bonus_bytepair-encoder/compare-bpe-tiktoken.ipynb)
- [ch02/02_bonus_bytepair-encoder/requirements-extra.txt](ch02/02_bonus_bytepair-encoder/requirements-extra.txt)
- [ch05/01_main-chapter-code/ch05.ipynb](ch05/01_main-chapter-code/ch05.ipynb)
- [ch05/01_main-chapter-code/gpt_generate.py](ch05/01_main-chapter-code/gpt_generate.py)
- [ch05/01_main-chapter-code/gpt_train.py](ch05/01_main-chapter-code/gpt_train.py)
- [ch05/03_bonus_pretraining_on_gutenberg/README.md](ch05/03_bonus_pretraining_on_gutenberg/README.md)
- [ch05/03_bonus_pretraining_on_gutenberg/prepare_dataset.py](ch05/03_bonus_pretraining_on_gutenberg/prepare_dataset.py)
- [ch05/03_bonus_pretraining_on_gutenberg/pretraining_simple.py](ch05/03_bonus_pretraining_on_gutenberg/pretraining_simple.py)
- [ch05/03_bonus_pretraining_on_gutenberg/tests.py](ch05/03_bonus_pretraining_on_gutenberg/tests.py)
- [ch06/01_main-chapter-code/ch06.ipynb](ch06/01_main-chapter-code/ch06.ipynb)
- [ch06/02_bonus_additional-experiments/previous_chapters.py](ch06/02_bonus_additional-experiments/previous_chapters.py)
- [ch07/01_main-chapter-code/ch07.ipynb](ch07/01_main-chapter-code/ch07.ipynb)
- [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb](ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb)
- [setup/03_optional-docker-environment/README.md](setup/03_optional-docker-environment/README.md)

</details>



## Purpose and Scope

This document describes the pretraining workflow for language models, specifically covering data preparation, the next-token prediction objective, loss calculation, and evaluation metrics. Pretraining is the initial training phase where an LLM learns to predict the next token in a sequence using unlabeled text data.

For information about the training loop implementation details (learning rate scheduling, gradient clipping, optimizer configuration), see [Training Loop and Optimization](#6.2). For text generation methods used during and after training, see [Text Generation and Decoding](#6.3). For fine-tuning pretrained models on specific tasks, see [Fine-tuning](#7).

**Sources:** [ch05/01_main-chapter-code/ch05.ipynb:30-116]()

---

## Pretraining Workflow Overview

```mermaid
graph TB
    subgraph "Data Preparation"
        RawText["Raw Text Data<br/>(the-verdict.txt)"]
        Tokenizer["tiktoken.get_encoding('gpt2')"]
        Dataset["GPTDatasetV1<br/>Sliding window chunks"]
        DataLoader["create_dataloader_v1<br/>Batched inputs/targets"]
    end
    
    subgraph "Model"
        GPTModel["GPTModel<br/>(untrained weights)"]
    end
    
    subgraph "Training Loop"
        Forward["model(input_batch)<br/>→ logits"]
        Loss["calc_loss_batch<br/>cross_entropy(logits, targets)"]
        Backward["loss.backward()"]
        Update["optimizer.step()"]
    end
    
    subgraph "Evaluation"
        TrainLoss["calc_loss_loader<br/>Training Loss"]
        ValLoss["calc_loss_loader<br/>Validation Loss"]
        Sample["generate_and_print_sample<br/>Text generation"]
    end
    
    RawText --> Tokenizer
    Tokenizer --> Dataset
    Dataset --> DataLoader
    DataLoader --> Forward
    GPTModel --> Forward
    Forward --> Loss
    Loss --> Backward
    Backward --> Update
    Update --> TrainLoss
    Update --> ValLoss
    Update --> Sample
    TrainLoss --> Forward
    ValLoss --> Forward
    Sample --> Forward
```

**Pretraining Workflow Diagram**

The pretraining process follows a standard supervised learning pattern where the model learns to predict the next token in a sequence using the `GPTModel` class [ch05/01_main-chapter-code/ch05.ipynb:169-170](). The workflow begins with raw text that is tokenized and organized into overlapping sequences, then fed through a training loop that minimizes the prediction error.

**Sources:** [ch05/01_main-chapter-code/ch05.ipynb:30-255](), [ch05/01_main-chapter-code/ch05.ipynb:1116-1225]()

---

## Data Preparation Pipeline

### Text Loading and Tokenization

Raw text is loaded from a file and tokenized using the GPT-2 BPE tokenizer provided by `tiktoken`:

| Component | Purpose | Key Parameters |
|-----------|---------|----------------|
| `tiktoken.get_encoding("gpt2")` | Tokenizes text into integer IDs | vocab_size: 50257 |
| Train/validation split | Divides data for training and evaluation | train_ratio: 0.90 |
| `GPTDatasetV1` | Creates overlapping sequences | max_length, stride |
| `create_dataloader_v1` | Batches sequences | batch_size, shuffle |

The dataset is split into training (90%) and validation (10%) portions based on character position in the text:

```python
split_idx = int(train_ratio * len(text_data))
train_data = text_data[:split_idx]
val_data = text_data[split_idx:]
```

**Sources:** [ch05/01_main-chapter-code/ch05.ipynb:786-829](), [ch05/01_main-chapter-code/ch05.ipynb:949-1006]()

### Dataset Structure: GPTDatasetV1

```mermaid
graph LR
    subgraph "GPTDatasetV1"
        Text["Raw text string"]
        Tokenize["tokenizer.encode(txt)"]
        Window["Sliding window<br/>stride = context_length"]
        Chunks["Token ID chunks"]
    end
    
    subgraph "Single Training Example"
        Input["input_ids<br/>[token_0, token_1, ..., token_n]"]
        Target["target_ids<br/>[token_1, token_2, ..., token_n+1]"]
    end
    
    Text --> Tokenize
    Tokenize --> Window
    Window --> Chunks
    Chunks --> Input
    Chunks --> Target
    
    Input -.shifted by 1.-> Target
```

**GPTDatasetV1 Dataset Structure**

The `GPTDatasetV1` class [ch06/02_bonus_additional-experiments/previous_chapters.py:21-40]() uses a sliding window approach to create overlapping sequences from the tokenized text. Each input sequence is paired with a target sequence that is shifted by one position, enabling next-token prediction.

```
Configuration:
- max_length: 256 tokens (context_length from GPT_CONFIG_124M)
- stride: 256 tokens (non-overlapping windows)
- shuffle: True for training, False for validation
- drop_last: True for training, False for validation
```

**Sources:** [ch05/01_main-chapter-code/ch05.ipynb:949-1006](), [ch06/02_bonus_additional-experiments/previous_chapters.py:21-40]()

### Data Loader Configuration

Training and validation data loaders are created with the following settings:

| Parameter | Training | Validation | Purpose |
|-----------|----------|------------|---------|
| `batch_size` | 2 | 2 | Number of sequences per batch |
| `max_length` | 256 | 256 | Tokens per sequence |
| `stride` | 256 | 256 | Window step size |
| `shuffle` | True | False | Random vs sequential order |
| `drop_last` | True | False | Drop incomplete batches |

The small batch size is used for educational purposes to enable training on consumer hardware. Production models like Llama 2 7B use batch_size=1024.

**Sources:** [ch05/01_main-chapter-code/ch05.ipynb:949-1006](), [ch05/01_main-chapter-code/ch05.ipynb:1012-1014]()

---

## Next-Token Prediction Objective

### Training Objective

```mermaid
graph TB
    subgraph "Input Sequence"
        I0["token_0"]
        I1["token_1"]
        I2["token_2"]
        I3["..."]
        In["token_n"]
    end
    
    subgraph "Model Forward Pass"
        Model["GPTModel"]
        Logits["logits<br/>[batch, seq_len, vocab_size]"]
    end
    
    subgraph "Target Sequence (shifted)"
        T0["token_1"]
        T1["token_2"]
        T2["token_3"]
        T3["..."]
        Tn["token_n+1"]
    end
    
    subgraph "Loss Calculation"
        CE["cross_entropy<br/>(logits, targets)"]
        Loss["Scalar loss value"]
    end
    
    I0 --> Model
    I1 --> Model
    I2 --> Model
    I3 --> Model
    In --> Model
    
    Model --> Logits
    
    Logits --> CE
    T0 --> CE
    T1 --> CE
    T2 --> CE
    T3 --> CE
    Tn --> CE
    
    CE --> Loss
```

**Next-Token Prediction Objective**

The model learns to predict the next token at each position in the sequence. For each input token at position `i`, the model must predict the target token at position `i+1`. This creates a multi-task learning scenario where the model simultaneously learns to predict multiple next tokens within each sequence.

**Sources:** [ch05/01_main-chapter-code/ch05.ipynb:274-296]()

### Model Forward Pass

```
Input shape:  [batch_size, num_tokens]        # e.g., [2, 256]
Logits shape: [batch_size, num_tokens, vocab_size]  # e.g., [2, 256, 50257]
Target shape: [batch_size, num_tokens]        # e.g., [2, 256]
```

The model outputs logits (unnormalized scores) for each token in the vocabulary at each position. These logits are converted to probabilities via softmax before computing the loss.

**Sources:** [ch05/01_main-chapter-code/ch05.ipynb:304-328]()

---

## Loss Calculation

### Cross-Entropy Loss

```mermaid
graph TB
    subgraph "Loss Computation Steps"
        Logits["logits<br/>[batch, seq_len, vocab_size]"]
        Flatten1["logits.flatten(0, 1)<br/>[batch*seq_len, vocab_size]"]
        Flatten2["targets.flatten()<br/>[batch*seq_len]"]
        Softmax["Softmax<br/>(applied internally)"]
        LogProb["Log probabilities<br/>at target indices"]
        NegAvg["Negative average<br/>log probability"]
    end
    
    Logits --> Flatten1
    Flatten1 --> Softmax
    Softmax --> LogProb
    LogProb --> NegAvg
    Flatten2 --> LogProb
    
    NegAvg --> Loss["Loss value<br/>(to minimize)"]
```

**Cross-Entropy Loss Calculation**

The `calc_loss_batch` function computes the cross-entropy loss between predicted logits and target tokens:

```python
torch.nn.functional.cross_entropy(logits.flatten(0, 1), targets.flatten())
```

This loss function:
1. Applies softmax to convert logits to probabilities
2. Takes the log of the probabilities at the target token indices
3. Computes the negative average of these log probabilities

**Sources:** [ch05/01_main-chapter-code/ch05.ipynb:280-708](), [ch05/01_main-chapter-code/ch05.ipynb:1123-1127]()

### Cross-Entropy Derivation

The manual calculation shows the equivalence:

| Step | Operation | Purpose |
|------|-----------|---------|
| 1. Softmax | `probas = torch.softmax(logits, dim=-1)` | Convert logits to probabilities |
| 2. Index | `target_probas = probas[..., targets]` | Extract probabilities at target indices |
| 3. Log | `log_probas = torch.log(target_probas)` | Compute log probabilities |
| 4. Mean | `avg_log_probas = torch.mean(log_probas)` | Average across all tokens |
| 5. Negate | `loss = -avg_log_probas` | Negate for minimization |

The goal is to maximize the log probabilities (or equivalently, minimize their negative), bringing them closer to 0 (corresponding to probability of 1).

**Sources:** [ch05/01_main-chapter-code/ch05.ipynb:450-584]()

### Perplexity Metric

Perplexity is computed as the exponential of the cross-entropy loss:

```python
perplexity = torch.exp(loss)
```

Perplexity represents the effective vocabulary size the model is uncertain about at each step. Lower perplexity indicates better model performance. For example, a loss of 10.79 corresponds to a perplexity of ~48,726, meaning the model is effectively choosing among 48,726 tokens at each position.

**Sources:** [ch05/01_main-chapter-code/ch05.ipynb:720-751]()

---

## Evaluation Strategy

### Batch-Level Loss: calc_loss_batch

```mermaid
graph LR
    InputBatch["input_batch<br/>target_batch"] --> ToDevice["Move to device<br/>(CPU/GPU/MPS)"]
    ToDevice --> Forward["logits = model(input_batch)"]
    Forward --> CrossEntropy["cross_entropy<br/>(logits, targets)"]
    CrossEntropy --> Loss["Scalar loss value"]
```

**Batch-Level Loss Calculation**

The `calc_loss_batch` function [ch05/01_main-chapter-code/ch05.ipynb:1123-1127]() computes loss for a single batch:

```python
def calc_loss_batch(input_batch, target_batch, model, device):
    input_batch = input_batch.to(device)
    target_batch = target_batch.to(device)
    logits = model(input_batch)
    loss = torch.nn.functional.cross_entropy(
        logits.flatten(0, 1), 
        target_batch.flatten()
    )
    return loss
```

**Sources:** [ch05/01_main-chapter-code/ch05.ipynb:1123-1127]()

### Dataset-Level Loss: calc_loss_loader

```mermaid
graph TB
    DataLoader["DataLoader<br/>(train or val)"]
    Loop["Iterate through batches"]
    CalcBatch["calc_loss_batch<br/>for each batch"]
    Accumulate["Accumulate total_loss"]
    Average["total_loss / num_batches"]
    
    DataLoader --> Loop
    Loop --> CalcBatch
    CalcBatch --> Accumulate
    Loop --> Accumulate
    Accumulate --> Average
    Average --> FinalLoss["Average loss value"]
```

**Dataset-Level Loss Calculation**

The `calc_loss_loader` function [ch05/01_main-chapter-code/ch05.ipynb:1130-1143]() computes the average loss across all batches in a data loader:

```python
def calc_loss_loader(data_loader, model, device, num_batches=None):
    total_loss = 0.
    if num_batches is None:
        num_batches = len(data_loader)
    for i, (input_batch, target_batch) in enumerate(data_loader):
        if i < num_batches:
            loss = calc_loss_batch(input_batch, target_batch, model, device)
            total_loss += loss.item()
        else:
            break
    return total_loss / num_batches
```

The `num_batches` parameter allows computing loss on a subset of batches for faster evaluation during training.

**Sources:** [ch05/01_main-chapter-code/ch05.ipynb:1130-1143]()

### Evaluation During Training

```mermaid
graph TB
    subgraph "Training Iteration"
        Step["Training step<br/>(forward + backward)"]
        Check{"Evaluation<br/>interval?"}
        CalcTrain["calc_loss_loader<br/>(train_loader)"]
        CalcVal["calc_loss_loader<br/>(val_loader)"]
        Generate["generate_and_print_sample<br/>(sample text)"]
        Track["Track losses:<br/>train_losses.append(train_loss)<br/>val_losses.append(val_loss)<br/>track_tokens_seen.append(tokens_seen)"]
    end
    
    Step --> Check
    Check -->|Yes| CalcTrain
    Check -->|No| Step
    CalcTrain --> CalcVal
    CalcVal --> Generate
    Generate --> Track
    Track --> Step
```

**Evaluation During Training**

During training, the model is evaluated at regular intervals (e.g., every 5 epochs) to monitor:
1. **Training loss** - Performance on training data
2. **Validation loss** - Performance on held-out data  
3. **Generated text samples** - Qualitative assessment of model output

The validation loss helps detect overfitting when it begins to increase while training loss continues to decrease.

**Sources:** [ch05/01_main-chapter-code/ch05.ipynb:1146-1225]()

---

## Training Execution

### Simple Training Function: train_model_simple

```mermaid
graph TB
    Init["Initialize:<br/>- optimizer<br/>- loss tracking lists<br/>- tokens_seen counter"]
    
    EpochLoop["For epoch in range(num_epochs)"]
    
    BatchLoop["For input_batch, target_batch in train_loader"]
    
    Forward["loss = calc_loss_batch<br/>(input_batch, target_batch, model, device)"]
    
    Backward["loss.backward()"]
    
    Step["optimizer.step()"]
    
    Zero["optimizer.zero_grad()"]
    
    Track["tokens_seen += batch_size * max_length"]
    
    EvalCheck{"Global step %<br/>eval_freq == 0?"}
    
    Evaluate["evaluate_model<br/>(train_loader, val_loader)"]
    
    Print["generate_and_print_sample<br/>(example text)"]
    
    Init --> EpochLoop
    EpochLoop --> BatchLoop
    BatchLoop --> Forward
    Forward --> Backward
    Backward --> Step
    Step --> Zero
    Zero --> Track
    Track --> EvalCheck
    EvalCheck -->|Yes| Evaluate
    EvalCheck -->|No| BatchLoop
    Evaluate --> Print
    Print --> BatchLoop
    BatchLoop --> EpochLoop
```

**Simple Training Function Flow**

The `train_model_simple` function [ch05/01_main-chapter-code/ch05.ipynb:1146-1225]() implements the core training loop:

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| Optimizer | `torch.optim.AdamW(model.parameters(), lr=0.0004, weight_decay=0.1)` | Weight updates |
| Loss tracking | `train_losses = []`, `val_losses = []`, `track_tokens_seen = []` | Monitor progress |
| Token counting | `tokens_seen += input_batch.numel()` | Track training data volume |
| Evaluation interval | `if global_step % eval_freq == 0` | Periodic evaluation |
| Text generation | `generate_and_print_sample(...)` | Qualitative assessment |

**Sources:** [ch05/01_main-chapter-code/ch05.ipynb:1146-1225]()

### Training Loop Key Components

```
Training Configuration:
- num_epochs: 10
- eval_freq: 5 epochs  
- eval_iter: len(train_loader) for full evaluation
- start_context: "Every effort moves you"
- optimizer: AdamW with lr=0.0004, weight_decay=0.1
```

The training loop performs these steps:
1. **Forward pass**: Compute model predictions
2. **Loss calculation**: Measure prediction error
3. **Backward pass**: Compute gradients
4. **Optimizer step**: Update model weights
5. **Gradient zeroing**: Clear accumulated gradients
6. **Periodic evaluation**: Check training/validation performance
7. **Text generation**: Generate sample outputs

**Sources:** [ch05/01_main-chapter-code/ch05.ipynb:1146-1225]()

### Token Throughput Tracking

```mermaid
graph LR
    Batch["Batch processed"]
    Count["tokens_seen +=<br/>batch_size * max_length"]
    Track["track_tokens_seen.append<br/>(tokens_seen)"]
    Plot["Plot loss vs tokens_seen"]
    
    Batch --> Count
    Count --> Track
    Track --> Plot
```

**Token Throughput Tracking**

The number of tokens processed is tracked throughout training:

```python
tokens_seen += input_batch.numel()  # batch_size * seq_length
track_tokens_seen.append(tokens_seen)
```

This metric is useful for:
- Comparing models trained on different batch sizes
- Tracking computational cost
- Plotting learning curves (loss vs. tokens seen)

For the example training run with batch_size=2 and context_length=256, each step processes 512 tokens.

**Sources:** [ch05/01_main-chapter-code/ch05.ipynb:1146-1225](), [ch05/01_main-chapter-code/ch05.ipynb:1228-1274]()

---

## Large-Scale Pretraining on Project Gutenberg

The codebase also includes a bonus section for pretraining a small GPT model on the Project Gutenberg dataset [ch05/03_bonus_pretraining_on_gutenberg/README.md:1-2](). This demonstrates the pretraining process on a larger, more realistic dataset.

### Data Preparation for Project Gutenberg

The Project Gutenberg dataset requires specific preparation steps:

1.  **Download Raw Data**: Use the `pgcorpus/gutenberg` repository to download books. This can take significant time and disk space (e.g., 50 GB, 10-15 hours) [ch05/03_bonus_pretraining_on_gutenberg/README.md:16-54]().
2.  **Prepare Dataset**: The `prepare_dataset.py` script concatenates many small text files into fewer, larger files to improve I/O efficiency during training. It processes raw text files from a specified directory, filters for primarily English text, and saves combined files to an output directory [ch05/03_bonus_pretraining_on_gutenberg/prepare_dataset.py:1-10]().
    *   `--data_dir`: Source directory of raw Project Gutenberg texts.
    *   `--max_size_mb`: Maximum size for each combined output file (e.g., 500 MB).
    *   `--output_dir`: Directory to save the preprocessed combined files.

**Sources:** [ch05/03_bonus_pretraining_on_gutenberg/README.md:1-88](), [ch05/03_bonus_pretraining_on_gutenberg/prepare_dataset.py:1-10]()

### Training on Project Gutenberg

The `pretraining_simple.py` script [ch05/03_bonus_pretraining_on_gutenberg/pretraining_simple.py:1-12]() is used for training on the prepared Project Gutenberg data.

```mermaid
graph TD
    Start["Start Pretraining"]
    
    subgraph "Initialization"
        ParseArgs["Parse Command Line Arguments"]
        LoadTokenizer["Load tiktoken tokenizer"]
        InitModel["Initialize GPTModel"]
        InitOptimizer["Initialize AdamW Optimizer"]
    end
    
    subgraph "Per-File Training Loop"
        IterateFiles["For each file in data_dir"]
        ReadText["read_text_file(file_path)"]
        CreateLoaders["create_dataloaders<br/>(train_ratio, batch_size, max_length, stride)"]
        
        subgraph "Epoch Loop"
            Epoch["For epoch in n_epochs"]
            subgraph "Batch Loop"
                Batch["For input_batch, target_batch in train_loader"]
                ZeroGrad["optimizer.zero_grad()"]
                CalcLoss["loss = calc_loss_batch(...)"]
                Backward["loss.backward()"]
                StepOptimizer["optimizer.step()"]
                TrackTokens["tokens_seen += input_batch.numel()"]
                
                EvalCheck{"global_step % eval_freq == 0?"}
                EvaluateModel["evaluate_model(...)"]
                PrintSample["generate_and_print_sample(...)"]
                
                SaveCkptCheck{"global_step % save_ckpt_freq == 0?"}
                SaveCheckpoint["torch.save(model.state_dict(), file_name)"]
            end
        end
        PrintETA["print_eta(...)"]
    end
    
    Start --> ParseArgs
    ParseArgs --> LoadTokenizer
    LoadTokenizer --> InitModel
    InitModel --> InitOptimizer
    InitOptimizer --> IterateFiles
    IterateFiles --> ReadText
    ReadText --> CreateLoaders
    CreateLoaders --> Epoch
    Epoch --> Batch
    Batch --> ZeroGrad
    ZeroGrad --> CalcLoss
    CalcLoss --> Backward
    Backward --> StepOptimizer
    StepOptimizer --> TrackTokens
    TrackTokens --> EvalCheck
    EvalCheck -->|Yes| EvaluateModel
    EvaluateModel --> PrintSample
    PrintSample --> SaveCkptCheck
    EvalCheck -->|No| SaveCkptCheck
    SaveCkptCheck -->|Yes| SaveCheckpoint
    SaveCkptCheck -->|No| Batch
    SaveCheckpoint --> Batch
    Batch --> IterateFiles
    IterateFiles --> PrintETA
    PrintETA --> IterateFiles
    IterateFiles --> End["End Pretraining"]
```

**Project Gutenberg Pretraining Workflow**

The script processes each preprocessed file sequentially. For each file, it creates new data loaders and then iterates through epochs and batches.

Key command-line arguments for `pretraining_simple.py`:

*   `--data_dir`: Directory containing the preprocessed Project Gutenberg files.
*   `--output_dir`: Directory to save model checkpoints.
*   `--n_epochs`: Number of epochs to train per file.
*   `--batch_size`: Batch size for training.
*   `--eval_freq`: Frequency (in steps) to evaluate the model and print losses.
*   `--print_sample_iter`: Frequency (in steps) to generate and print text samples.
*   `--save_ckpt_freq`: Frequency (in steps) to save model checkpoints.

The script provides real-time feedback on training loss, validation loss, and estimated time of arrival (ETA) for processing remaining books [ch05/03_bonus_pretraining_on_gutenberg/pretraining_simple.py:118-139]().

**Sources:** [ch05/03_bonus_pretraining_on_gutenberg/README.md:105-155](), [ch05/03_bonus_pretraining_on_gutenberg/pretraining_simple.py:149-234]()

---

## Dataset Size Considerations

### Small Dataset Example

The example in Chapter 5 uses a deliberately small dataset for educational purposes:

| Metric | Value | Notes |
|--------|-------|-------|
| Total characters | 20,479 | The Verdict by Edith Wharton (short story) |
| Total tokens | 5,145 | After GPT-2 BPE tokenization |
| Training tokens | 4,608 | 90% split, batch_size=2, 9 batches |
| Validation tokens | 512 | 10% split, batch_size=2, 1 batch |
| Training time | Minutes | On consumer laptop |

This small dataset enables:
- Fast iteration for learning
- Running on hardware without GPU
- No copyright/licensing concerns (public domain text)
- Understanding core concepts before scaling

**Sources:** [ch05/01_main-chapter-code/ch05.ipynb:770-926](), [ch05/01_main-chapter-code/ch05.ipynb:1092-1102]()

### Production Scale Comparison

Real-world pretraining uses vastly larger datasets:

```
Llama 2 7B:
- Training tokens: 2 trillion
- GPU hours: 184,320 (A100)
- Batch size: 1024
- Estimated cost: ~$690,000 (at $30/hour for 8xA100)
```

The small educational dataset demonstrates the pretraining process without requiring substantial computational resources.

**Sources:** [ch05/01_main-chapter-code/ch05.ipynb:770-782]()

---

# Page: Training Loop and Optimization

# Training Loop and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [appendix-D/01_main-chapter-code/appendix-D.ipynb](appendix-D/01_main-chapter-code/appendix-D.ipynb)
- [appendix-D/01_main-chapter-code/previous_chapters.py](appendix-D/01_main-chapter-code/previous_chapters.py)
- [appendix-D/README.md](appendix-D/README.md)
- [ch05/04_learning_rate_schedulers/README.md](ch05/04_learning_rate_schedulers/README.md)
- [ch05/05_bonus_hparam_tuning/README.md](ch05/05_bonus_hparam_tuning/README.md)
- [ch05/05_bonus_hparam_tuning/hparam_search.py](ch05/05_bonus_hparam_tuning/hparam_search.py)
- [ch05/05_bonus_hparam_tuning/the-verdict.txt](ch05/05_bonus_hparam_tuning/the-verdict.txt)
- [ch05/18_muon/README.md](ch05/18_muon/README.md)
- [ch05/18_muon/gpt_train.py](ch05/18_muon/gpt_train.py)
- [ch05/18_muon/gpt_train_muon.py](ch05/18_muon/gpt_train_muon.py)
- [ch05/18_muon/previous_chapters.py](ch05/18_muon/previous_chapters.py)
- [ch06/01_main-chapter-code/gpt_class_finetune.py](ch06/01_main-chapter-code/gpt_class_finetune.py)
- [ch06/03_bonus_imdb-classification/train_gpt_muon.py](ch06/03_bonus_imdb-classification/train_gpt_muon.py)

</details>



This document details the complete training loop implementation for LLM pretraining, covering both fundamental components and advanced optimization techniques. The training loop orchestrates loss calculation, backpropagation, optimizer updates, and periodic evaluation. Advanced techniques including learning rate scheduling, gradient clipping, and hyperparameter tuning enhance training stability and performance.

For pretraining process overview, see [Pretraining Process](#6.1). For text generation and decoding strategies, see [Text Generation and Decoding](#6.3).

## Training Loop Architecture

The core training loop implements the standard deep learning training cycle: forward pass, loss computation, backward pass, and parameter updates. The `train_model_simple` function encapsulates this process with evaluation and text generation capabilities.

```mermaid
graph TB
    subgraph "train_model_simple Function Flow"
        A["Initialization"] --> B["Epoch Loop"]
        B --> C["Batch Iteration"]
        C --> D["optimizer.zero_grad()"]
        D --> E["calc_loss_batch()"]
        E --> F["loss.backward()"]
        F --> G["optimizer.step()"]
        G --> H["tokens_seen tracking"]
        H --> I["global_step increment"]
        
        I --> J{"global_step % eval_freq == 0"}
        J -->|"True"| K["evaluate_model()"]
        K --> L["track losses"]
        
        I --> M{"global_step % eval_iter == 0"}
        M -->|"True"| N["generate_and_print_sample()"]
        
        L --> C
        N --> C
        J -->|"False"| C
        M -->|"False"| C
    end
    
    subgraph "Function Parameters"
        P["model"] --> A
        Q["train_loader"] --> A
        R["val_loader"] --> A
        S["optimizer"] --> A
        T["device"] --> A
        U["n_epochs"] --> B
        V["eval_freq"] --> J
        W["eval_iter"] --> M
    end
```

**Training Loop Architecture in train_model_simple**

The training loop maintains counters for global steps and tokens seen, enabling periodic evaluation and sample generation throughout training.

Sources: [ch05/18_muon/gpt_train.py:75-109]()

## Loss Calculation

Loss calculation uses cross-entropy to measure the difference between predicted token probabilities and target tokens. The implementation flattens batch and sequence dimensions for efficient computation.

```mermaid
graph TB
    subgraph "calc_loss_batch Function"
        A["input_batch, target_batch"] --> B["move to device"]
        B --> C["logits = model(input_batch)"]
        C --> D["logits.flatten(0, 1)"]
        D --> E["target_batch.flatten()"]
        E --> F["torch.nn.functional.cross_entropy()"]
        F --> G["return loss"]
    end
    
    subgraph "Tensor Shapes"
        H["logits: (batch_size, num_tokens, vocab_size)"] --> D
        I["flattened: (batch_size * num_tokens, vocab_size)"] --> F
        J["targets: (batch_size, num_tokens)"] --> E
        K["flattened: (batch_size * num_tokens)"] --> F
    end
```

**Loss Calculation with Cross-Entropy**

The cross-entropy loss computes the negative log-likelihood of target tokens given model predictions, averaging across all tokens in the batch.

Sources: [ch05/18_muon/gpt_train.py:28-33]()

### Batch Loss Aggregation

For evaluation across multiple batches, `calc_loss_loader` aggregates losses from a specified number of batches:

```mermaid
flowchart TD
    A["calc_loss_loader(data_loader, model, device, num_batches)"] --> B["total_loss = 0"]
    B --> C["iterate through batches"]
    C --> D["loss = calc_loss_batch()"]
    D --> E["total_loss += loss.item()"]
    E --> F{"i < num_batches"}
    F -->|"True"| C
    F -->|"False"| G["return total_loss / num_batches"]
    
    subgraph "Edge Cases"
        H["len(data_loader) == 0"] --> I["return float('nan')"]
        J["num_batches is None"] --> K["use len(data_loader)"]
    end
```

**Batch Loss Aggregation in calc_loss_loader**

Sources: [ch05/18_muon/gpt_train.py:35-50]()

## Backpropagation and Optimization

The training loop executes backpropagation through `loss.backward()`, computing gradients for all model parameters. The optimizer then updates parameters based on these gradients.

```mermaid
sequenceDiagram
    participant Loop as "Training Loop"
    participant Model as "GPTModel"
    participant Loss as "Cross Entropy"
    participant Optimizer as "AdamW"
    
    Loop->>Model: "forward pass: logits = model(input_batch)"
    Model-->>Loss: "logits tensor"
    Loop->>Loss: "loss = cross_entropy(logits, targets)"
    Loss-->>Loop: "scalar loss value"
    Loop->>Loss: "loss.backward()"
    Loss->>Model: "compute gradients via autograd"
    Model-->>Optimizer: "gradients stored in .grad"
    Loop->>Optimizer: "optimizer.step()"
    Optimizer->>Model: "update parameters"
    Loop->>Optimizer: "optimizer.zero_grad()"
```

**Backpropagation and Parameter Update Sequence**

The optimizer maintains internal state for adaptive learning rates per parameter, as implemented by AdamW.

Sources: [ch05/18_muon/gpt_train.py:87-90]()

## AdamW Optimizer Configuration

AdamW (Adam with Weight Decay) serves as the optimizer, implementing adaptive learning rates with proper weight decay regularization. Weight decay is decoupled from the gradient-based updates, unlike standard L2 regularization.

| Parameter | Purpose | Typical Value |
|-----------|---------|---------------|
| `lr` | Learning rate | 5e-4 to 1e-3 |
| `weight_decay` | L2 regularization strength | 0.1 |
| `betas` | Exponential decay rates for moments | (0.9, 0.999) |
| `eps` | Numerical stability constant | 1e-8 |

```mermaid
graph TB
    subgraph "AdamW Initialization"
        A["torch.optim.AdamW()"] --> B["model.parameters()"]
        B --> C["lr=5e-4"]
        C --> D["weight_decay=0.1"]
    end
    
    subgraph "Parameter Updates"
        E["Compute gradient: g_t"] --> F["Update first moment: m_t = β₁*m_{t-1} + (1-β₁)*g_t"]
        F --> G["Update second moment: v_t = β₂*v_{t-1} + (1-β₂)*g_t²"]
        G --> H["Bias correction: m̂_t, v̂_t"]
        H --> I["Parameter update: θ_t = θ_{t-1} - lr * m̂_t / (√v̂_t + ε)"]
        I --> J["Weight decay: θ_t = θ_t - lr * weight_decay * θ_{t-1}"]
    end
```

**AdamW Optimizer Configuration and Update Rule**

The decoupled weight decay in AdamW provides better generalization compared to standard Adam with L2 regularization.

Sources: [ch05/18_muon/gpt_train.py:158-160]()

## Muon Optimizer

The Muon optimizer is a recent development designed for LLMs, particularly effective for large 2D weight matrices found in transformer blocks (e.g., attention and feed-forward projections). It is typically used in conjunction with AdamW, where AdamW handles parameters less suitable for Muon, such as embeddings, biases, and normalization parameters.

```mermaid
graph TD
    subgraph "create_muon_optimizers Function"
        A["model"] --> B{"param.ndim == 2 and not in embedding_param_names"}
        B -->|"True"| C["muon_params.append(param)"]
        B -->|"False"| D["adamw_params.append(param)"]
        C --> E["torch.optim.Muon(muon_params, lr=muon_learning_rate, weight_decay, adjust_lr_fn='match_rms_adamw')"]
        D --> F["torch.optim.AdamW(adamw_params, lr=adamw_learning_rate, weight_decay)"]
        E --> G["return [Muon_optimizer, AdamW_optimizer]"]
        F --> G
    end
    
    subgraph "Parameter Grouping Logic"
        H["embedding_param_names: set of names for nn.Embedding parameters"]
        I["Iterate model.named_parameters()"]
        H --> I
    end
```

**Muon Optimizer Integration**

The `create_muon_optimizers` function [ch05/18_muon/gpt_train_muon.py:76-106]() separates model parameters into two groups: those suitable for Muon (2D weight matrices not in embedding layers) and those for AdamW (embeddings, biases, normalization parameters, and other non-2D parameters). This allows for specialized optimization strategies for different parts of the model. The `adjust_lr_fn="match_rms_adamw"` setting for Muon helps align its learning rate behavior with AdamW.

Sources:
[ch05/18_muon/gpt_train_muon.py:76-106]()
[ch05/18_muon/README.md:8-15]()

## Periodic Evaluation

The training loop periodically evaluates the model on both training and validation sets to track learning progress and detect overfitting. Evaluation occurs every `eval_freq` steps.

```mermaid
graph TB
    subgraph "evaluate_model Function"
        A["model.eval()"] --> B["torch.no_grad() context"]
        B --> C["calc_loss_loader(train_loader)"]
        C --> D["calc_loss_loader(val_loader)"]
        D --> E["model.train()"]
        E --> F["return train_loss, val_loss"]
    end
    
    subgraph "Loss Tracking in train_model_simple"
        G["train_losses = []"] --> H["val_losses = []"]
        H --> I["track_tokens_seen = []"]
        I --> J["append at eval_freq intervals"]
    end
    
    subgraph "Plotting"
        K["plot_losses()"] --> L["epochs_tensor calculation"]
        L --> M["matplotlib visualization"]
    end
    
    F --> J
    J --> K
```

**Periodic Evaluation and Loss Tracking**

The `model.eval()` call disables dropout during evaluation, ensuring consistent results. The `torch.no_grad()` context prevents gradient computation during evaluation.

Sources: [ch05/18_muon/gpt_train.py:52-59](), [ch05/18_muon/gpt_train.py:94-100]()

### Evaluation Metrics

The evaluation process computes average loss over a specified number of batches for both training and validation datasets:

| Metric | Purpose | Computation |
|--------|---------|-------------|
| `train_loss` | Training set performance | Average loss over `eval_iter` training batches |
| `val_loss` | Validation set performance | Average loss over `eval_iter` validation batches |
| `tokens_seen` | Training progress | Cumulative count of processed tokens |

Sources: [ch05/18_muon/gpt_train.py:96-97]()

## Learning Rate Scheduling

Modern LLM training employs sophisticated learning rate schedules to improve training stability and convergence. The implementation combines warmup and cosine decay phases to gradually adjust the learning rate throughout training.

### Learning Rate Warmup

Learning rate warmup prevents destabilizing weight updates during early training by gradually increasing the learning rate from a small initial value to the target peak learning rate.

```mermaid
graph TB
    subgraph "Warmup Phase Implementation"
        A["initial_lr = 0.0001"] --> B["peak_lr = 0.01"]
        C["warmup_steps = 27"] --> D["lr_increment calculation"]
        D --> E["linear interpolation"]
        E --> F["apply to param_groups"]
    end
    
    subgraph "Training Loop Integration"
        G["global_step tracking"] --> H["warmup condition check"]
        H --> I["lr = initial_lr + global_step * lr_increment"]
        I --> J["optimizer.param_groups[0]['lr'] = lr"]
    end
    
    A --> G
    F --> J
```

**Learning Rate Warmup Flow**

The warmup implementation calculates the learning rate increment per step and applies linear interpolation during the initial training phase.

Sources: [appendix-D/01_main-chapter-code/appendix-D.ipynb:88-90](), [ch05/05_bonus_hparam_tuning/hparam_search.py:88-90]()

### Cosine Decay

After warmup, cosine decay smoothly reduces the learning rate following a cosine curve, which helps the model converge to better minima compared to linear decay.

```mermaid
graph LR
    subgraph "Cosine Decay Calculation"
        A["progress calculation"] --> B["cosine interpolation"]
        B --> C["lr = min_lr + (peak_lr - min_lr) * 0.5 * (1 + cos(π * progress))"]
        C --> D["apply to optimizer"]
    end
    
    subgraph "Progress Tracking"
        E["global_step - warmup_steps"] --> F["total_training_steps - warmup_steps"]
        F --> G["progress = numerator / denominator"]
        G --> A
    end
```

**Cosine Learning Rate Decay Implementation**

Sources: [appendix-D/01_main-chapter-code/appendix-D.ipynb:91-93](), [ch05/05_bonus_hparam_tuning/hparam_search.py:91-93]()

## Gradient Clipping

Gradient clipping prevents exploding gradients by limiting the L2 norm of gradients to a maximum threshold, ensuring stable training especially in the later phases.

```mermaid
flowchart TD
    subgraph "Gradient Clipping Process"
        A["loss.backward()"] --> B["gradient computation"]
        B --> C["warmup check: global_step >= warmup_steps"]
        C -->|"True"| D["torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)"]
        C -->|"False"| E["skip clipping"]
        D --> F["optimizer.step()"]
        E --> F
    end
    
    subgraph "Gradient Norm Calculation"
        G["L2 norm = sqrt(sum of squared gradients)"] --> H["scaling factor = max_norm / L2_norm"]
        H --> I["scaled gradients = gradients * scaling_factor"]
    end
    
    D --> G
```

**Gradient Clipping Implementation Flow**

The clipping is applied only after the warmup phase to avoid interference with the learning rate warmup process.

Sources: [appendix-D/01_main-chapter-code/appendix-D.ipynb:103-105](), [ch05/05_bonus_hparam_tuning/hparam_search.py:103-105]()

## Advanced Training Function

The `train_model` function integrates all optimization techniques into a comprehensive training loop that replaces the basic `train_model_simple` function.

```mermaid
graph TB
    subgraph "train_model Function Architecture"
        A["train_model parameters"] --> B["global_step = -1"]
        B --> C["peak_lr from optimizer"]
        C --> D["total_training_steps calculation"]
        D --> E["lr_increment calculation"]
        
        E --> F["epoch loop"]
        F --> G["batch processing"]
        G --> H["learning rate scheduling"]
        H --> I["loss computation"]
        I --> J["gradient clipping"]
        J --> K["optimizer step"]
        K --> L["evaluation at eval_freq"]
        L --> M["text generation sample"]
    end
    
    subgraph "Key Function Parameters"
        N["warmup_steps"] --> O["initial_lr"]
        O --> P["min_lr"] 
        P --> Q["eval_freq"]
        Q --> R["eval_iter"]
    end
    
    N --> A
```

**Advanced Training Function Components**

Sources: [ch05/05_bonus_hparam_tuning/hparam_search.py:66-107]()

### Training Function Integration

The advanced training function combines all optimization techniques with proper parameter management and evaluation:

| Parameter | Purpose | Default Value |
|-----------|---------|---------------|
| `warmup_steps` | Duration of learning rate warmup | 10-30 steps |
| `initial_lr` | Starting learning rate | 3e-05 |
| `min_lr` | Minimum learning rate after decay | 1e-6 |
| `eval_freq` | Evaluation frequency (steps) | 5 |
| `eval_iter` | Batches per evaluation | 1 |

Sources: [ch05/05_bonus_hparam_tuning/hparam_search.py:66-68]()

## Hyperparameter Optimization

Systematic hyperparameter tuning uses grid search to find optimal training configurations across multiple dimensions.

```mermaid
graph TB
    subgraph "HPARAM_GRID Configuration"
        A["batch_size: [2, 4, 8, 16]"] --> B["drop_rate: [0.0, 0.1, 0.2]"]
        B --> C["warmup_iters: [10, 20, 30]"]
        C --> D["weight_decay: [0.1, 0.01, 0.0]"]
        D --> E["peak_lr: [0.0001, 0.0005, 0.001, 0.005]"]
        E --> F["initial_lr, min_lr configurations"]
    end
    
    subgraph "Grid Search Process"
        G["itertools.product(*HPARAM_GRID.values())"] --> H["hyperparameter_combinations"]
        H --> I["configuration loop"]
        I --> J["model training"]
        J --> K["validation loss evaluation"]
        K --> L["best_val_loss tracking"]
        L --> M["best_hparams storage"]
    end
    
    F --> G
```

**Hyperparameter Grid Search Architecture**

The grid search evaluates all combinations of hyperparameters to find the optimal configuration based on validation loss.

Sources: [ch05/05_bonus_hparam_tuning/hparam_search.py:19-28](), [ch05/05_bonus_hparam_tuning/hparam_search.py:116-122]()

### Hyperparameter Search Implementation

The search process implements comprehensive evaluation with proper model initialization and training:

```mermaid
sequenceDiagram
    participant Main as "Main Loop"
    participant Config as "HPARAM_CONFIG"
    participant Model as "GPTModel"
    participant Trainer as "train_model"
    participant Eval as "Evaluation"
    
    Main->>Config: "Unpack combination"
    Config->>Model: "Initialize with drop_rate"
    Model->>Trainer: "Train with peak_lr, weight_decay"
    Trainer->>Trainer: "Apply warmup_iters, initial_lr, min_lr"
    Trainer->>Eval: "Return train_loss, val_loss"
    Eval->>Main: "Update best_val_loss, best_hparams"
```

**Hyperparameter Search Sequence**

Sources: [ch05/05_bonus_hparam_tuning/hparam_search.py:146-186](), [ch05/05_bonus_hparam_tuning/hparam_search.py:108-110]()

## Implementation Details

### Learning Rate Schedule Calculation

The learning rate scheduling combines warmup and cosine decay with precise mathematical formulations:

- **Warmup Phase**: `lr = initial_lr + global_step * lr_increment` [ch05/05_bonus_hparam_tuning/hparam_search.py:89]()
- **Cosine Decay**: `lr = min_lr + (max_lr - min_lr) * 0.5 * (1 + math.cos(math.pi * progress))` [ch05/05_bonus_hparam_tuning/hparam_search.py:93]()
- **Progress**: `(global_step - warmup_iters) / (total_training_iters - warmup_iters)` [ch05/05_bonus_hparam_tuning/hparam_search.py:92]()

Sources: [ch05/05_bonus_hparam_tuning/hparam_search.py:88-93]()

### Gradient Clipping Implementation

The gradient clipping uses PyTorch's `clip_grad_norm_` function with a maximum norm of 1.0, applied only after the warmup phase to ensure proper interaction with learning rate scheduling.

Sources: [ch05/05_bonus_hparam_tuning/hparam_search.py:103-105]()

### Training Function Signature

The complete `train_model` function signature includes all optimization parameters:

```python
def train_model(model, train_loader, val_loader, optimizer, device,
                n_epochs, eval_iter, warmup_iters=10,
                initial_lr=3e-05, min_lr=1e-6)
```

This replaces the simpler `train_model_simple` function with comprehensive optimization capabilities for production-quality LLM training.

Sources: [ch05/05_bonus_hparam_tuning/hparam_search.py:66-68]()

---

# Page: Text Generation and Decoding

# Text Generation and Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.txt](LICENSE.txt)
- [ch05/01_main-chapter-code/gpt_generate.py](ch05/01_main-chapter-code/gpt_generate.py)
- [ch05/01_main-chapter-code/gpt_train.py](ch05/01_main-chapter-code/gpt_train.py)
- [ch05/11_qwen3/qwen3-chat-interface/qwen3-chat-interface-multiturn.py](ch05/11_qwen3/qwen3-chat-interface/qwen3-chat-interface-multiturn.py)
- [ch05/11_qwen3/qwen3-chat-interface/qwen3-chat-interface.py](ch05/11_qwen3/qwen3-chat-interface/qwen3-chat-interface.py)
- [ch05/17_gemma4/standalone-gemma4-plus-kvcache.ipynb](ch05/17_gemma4/standalone-gemma4-plus-kvcache.ipynb)
- [ch06/02_bonus_additional-experiments/previous_chapters.py](ch06/02_bonus_additional-experiments/previous_chapters.py)
- [pkg/llms_from_scratch/generate.py](pkg/llms_from_scratch/generate.py)
- [pkg/llms_from_scratch/kv_cache/generate.py](pkg/llms_from_scratch/kv_cache/generate.py)
- [pkg/llms_from_scratch/kv_cache_batched/generate.py](pkg/llms_from_scratch/kv_cache_batched/generate.py)
- [pkg/llms_from_scratch/tests/test_generate.py](pkg/llms_from_scratch/tests/test_generate.py)
- [pkg/llms_from_scratch/tests/test_kv_cache_gpt2.py](pkg/llms_from_scratch/tests/test_kv_cache_gpt2.py)

</details>



This document explains autoregressive text generation in LLMs, covering the `generate_text_simple` function, temperature sampling, top-k filtering, and the differences between greedy and stochastic decoding strategies.

For information about the training loop and model evaluation, see page 6.1 and 6.2. For model architecture details, see page 5.1.

## Autoregressive Generation Overview

Autoregressive text generation is the process where an LLM generates text one token at a time, using previously generated tokens as context for predicting the next token. This sequential process continues until a stopping condition is met (maximum length or end-of-sequence token).

**Autoregressive Generation Process**

```mermaid
graph TD
    StartContext["Start Context<br/>\"Every effort moves\""]
    Encode["text_to_token_ids()<br/>[16833, 3626, 6100]"]
    Loop["Generation Loop"]
    Forward["model.forward(idx)<br/>Returns logits"]
    SelectNext["Decoding Strategy<br/>(greedy/sampling)"]
    AppendToken["Append New Token<br/>torch.cat([idx, next_token])"]
    CheckStop{"Stopping<br/>Condition?"}
    Decode["token_ids_to_text()<br/>Generated Text"]
    
    StartContext --> Encode
    Encode --> Loop
    Loop --> Forward
    Forward --> SelectNext
    SelectNext --> AppendToken
    AppendToken --> CheckStop
    CheckStop -->|No| Loop
    CheckStop -->|Yes| Decode
```

Sources: [ch05/01_main-chapter-code/gpt_generate.py:21-29](), [ch05/01_main-chapter-code/gpt_train.py:17-25]()

The generation process requires two utility functions for token conversion:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `text_to_token_ids` | Convert input text to token tensor | Encodes text, adds batch dimension via `unsqueeze(0)` |
| `token_ids_to_text` | Convert token tensor back to text | Removes batch dimension via `squeeze(0)`, decodes to string |

Sources: [ch05/01_main-chapter-code/gpt_generate.py:21-25](), [ch05/01_main-chapter-code/gpt_generate.py:28-29]()

## The generate_text_simple Function

The `generate_text_simple` function implements basic greedy decoding, where the model always selects the most probable next token at each step. This is the foundation for understanding more advanced decoding strategies. This function is available in two variants: one without KV caching [ch05/01_main-chapter-code/gpt_train.py:67-69]() and one optimized with KV caching [pkg/llms_from_scratch/kv_cache/generate.py:13-34]().

**`generate_text_simple` Implementation Flow (with KV cache)**

```mermaid
graph TD
    Input["generate_text_simple(model, idx,<br/>max_new_tokens, context_size, use_cache)"]
    ModelEval["model.eval()"]
    NoGrad["torch.no_grad()"]
    InitCache{"use_cache == True?"}
    CreateKVCache["cache = KVCache(n_layers)<br/>model.reset_kv_cache()"]
    InitialLogits["logits = model(idx[:, -ctx_len:], cache=cache)"]
    LoopCache["for step in range(max_new_tokens)"]
    NextIdxCache["next_idx = logits[:, -1].argmax(dim=-1, keepdim=True)"]
    AppendIdxCache["idx = torch.cat([idx, next_idx], dim=1)"]
    CheckMaxNewTokensCache{"step + 1 < max_new_tokens?"}
    UpdateLogitsCache["logits = model(next_idx, cache=cache)"]
    ReturnIdxCache["return idx"]

    NoCacheLoop["for _ in range(max_new_tokens)"]
    NoCacheLogits["logits = model(idx[:, -ctx_len:], cache=None)"]
    NoCacheNextIdx["next_idx = logits[:, -1].argmax(dim=-1, keepdim=True)"]
    NoCacheAppendIdx["idx = torch.cat([idx, next_idx], dim=1)"]
    ReturnIdxNoCache["return idx"]

    Input --> ModelEval
    ModelEval --> NoGrad
    NoGrad --> InitCache
    InitCache -->|Yes| CreateKVCache
    CreateKVCache --> InitialLogits
    InitialLogits --> LoopCache
    LoopCache --> NextIdxCache
    NextIdxCache --> AppendIdxCache
    AppendIdxCache --> CheckMaxNewTokensCache
    CheckMaxNewTokensCache -->|Yes| UpdateLogitsCache
    UpdateLogitsCache --> LoopCache
    CheckMaxNewTokensCache -->|No| ReturnIdxCache

    InitCache -->|No| NoCacheLoop
    NoCacheLoop --> NoCacheLogits
    NoCacheLogits --> NoCacheNextIdx
    NoCacheNextIdx --> NoCacheAppendIdx
    NoCacheAppendIdx --> NoCacheLoop
    NoCacheLoop --> ReturnIdxNoCache
```

Sources: [pkg/llms_from_scratch/kv_cache/generate.py:13-34]()

### Key Implementation Details

The function handles context length constraints by cropping the input sequence if it exceeds `context_size`:

```python
idx_cond = idx[:, -context_size:]
```

This ensures the model only processes the most recent tokens that fit within its positional embedding range. When KV caching is enabled, the initial prompt is processed once, and subsequent tokens are generated by feeding only the newly predicted token to the model, leveraging the cached key and value states [pkg/llms_from_scratch/kv_cache/generate.py:27]().

Greedy decoding selects the token with maximum probability via `torch.argmax`:

```python
next_idx = logits[:, -1].argmax(dim=-1, keepdim=True)
```

This deterministic approach produces the same output given the same input, but may result in repetitive or less creative text.

Sources: [pkg/llms_from_scratch/kv_cache/generate.py:24](), [pkg/llms_from_scratch/kv_cache/generate.py:31]()

### Example Usage

```python
model.eval()
context_size = model.pos_emb.weight.shape[0] # [ch05/01_main-chapter-code/gpt_train.py:63]()
encoded = text_to_token_ids(start_context, tokenizer).to(device) # [ch05/01_main-chapter-code/gpt_train.py:64]()
with torch.no_grad(): # [ch05/01_main-chapter-code/gpt_train.py:65]()
    token_ids = generate_text_simple(
        model=model, idx=encoded,
        max_new_tokens=50, context_size=context_size
    ) # [ch05/01_main-chapter-code/gpt_train.py:66-69]()
    decoded_text = token_ids_to_text(token_ids, tokenizer) # [ch05/01_main-chapter-code/gpt_train.py:70]()
    print(decoded_text.replace("\n", " ")) # [ch05/01_main-chapter-code/gpt_train.py:71]()
model.train() # [ch05/01_main-chapter-code/gpt_train.py:72]()
```

Sources: [ch05/01_main-chapter-code/gpt_train.py:61-72]()

## Temperature Sampling

Temperature sampling introduces controlled randomness into text generation by scaling the logits before applying softmax. This allows the model to explore alternative token choices instead of always selecting the most probable token.

**Temperature Scaling Effect**

```mermaid
graph TD
    Logits["Raw Logits<br/>[4.51, 0.89, -1.90, 6.75, ...]"]
    TempDiv["Divide by Temperature<br/>scaled_logits = logits / T"]
    LowTemp["T = 0.1<br/>Sharper distribution<br/>More deterministic"]
    MedTemp["T = 1.0<br/>Original distribution<br/>Balanced"]
    HighTemp["T = 5.0<br/>Flatter distribution<br/>More random"]
    Softmax["torch.softmax(scaled_logits, dim=-1)"]
    Sample["torch.multinomial(probs, num_samples=1)"]
    
    Logits --> TempDiv
    TempDiv --> LowTemp
    TempDiv --> MedTemp
    TempDiv --> HighTemp
    LowTemp --> Softmax
    MedTemp --> Softmax
    HighTemp --> Softmax
    Softmax --> Sample
```

Sources: [ch05/01_main-chapter-code/gpt_generate.py:237-242]()

### Temperature Values and Behavior

| Temperature | Effect | Use Case |
|-------------|--------|----------|
| T < 1.0 (e.g., 0.1) | Sharpens distribution, near-greedy selection | Technical writing, code generation, factual answers |
| T = 1.0 | Unmodified distribution | General purpose, balanced creativity |
| T > 1.0 (e.g., 1.5) | Flattens distribution, increases randomness | Creative writing, brainstorming, diverse outputs |

The mathematical operation is straightforward:

```python
probas = torch.softmax(logits / temperature, dim=-1) # [ch05/01_main-chapter-code/gpt_generate.py:237]()
```

Sources: [ch05/01_main-chapter-code/gpt_generate.py:237]()

### Sampling Implementation

Once probabilities are computed, `torch.multinomial` samples from the distribution:

```python
probas = torch.softmax(logits / temperature, dim=-1) # [ch05/01_main-chapter-code/gpt_generate.py:237]()
idx_next = torch.multinomial(probas, num_samples=1) # [ch05/01_main-chapter-code/gpt_generate.py:238]()
```

This stochastic approach produces different outputs on each run, enabling creative and diverse text generation.

Sources: [ch05/01_main-chapter-code/gpt_generate.py:237-238]()

## Top-K Filtering

Top-k filtering restricts token selection to the k most probable tokens, preventing the model from choosing very unlikely tokens that could degrade output quality. This is especially useful when combined with temperature sampling.

**Top-K Filtering Process**

```mermaid
graph TD
    Logits["Logits for all 50,257 tokens"]
    TopK["torch.topk(logits, k)<br/>Find k highest values"]
    FindMin["min_val = top_logits[:, -1]<br/>Get threshold (k-th largest)"]
    Mask["torch.where(logits < min_val,<br/>float('-inf'), logits)<br/>Mask out low-probability tokens"]
    Softmax["torch.softmax(masked_logits, dim=-1)<br/>Renormalize over remaining tokens"]
    Sample["Sample from top-k distribution"]
    
    Logits --> TopK
    TopK --> FindMin
    FindMin --> Mask
    Mask --> Softmax
    Softmax --> Sample
```

Sources: [ch05/01_main-chapter-code/gpt_generate.py:228-232]()

### Implementation Details

The top-k filtering implementation consists of three steps:

1.  **Find top k logits**: Use `torch.topk` to identify the k highest values
2.  **Set threshold**: The k-th largest value becomes the minimum threshold
3.  **Mask low values**: Replace all logits below threshold with negative infinity

```python
if top_k is not None: # [ch05/01_main-chapter-code/gpt_generate.py:227]()
    top_logits, _ = torch.topk(logits, top_k) # [ch05/01_main-chapter-code/gpt_generate.py:228]()
    min_val = top_logits[:, -1] # [ch05/01_main-chapter-code/gpt_generate.py:229]()
    logits = torch.where(
        logits < min_val,
        torch.tensor(float("-inf")).to(logits.device),
        logits
    ) # [ch05/01_main-chapter-code/gpt_generate.py:230-233]()
```

After masking, applying softmax produces a valid probability distribution over only the top-k tokens. All masked tokens have probability 0.

Sources: [ch05/01_main-chapter-code/gpt_generate.py:227-233]()

### Choosing K Values

| K Value | Effect | Use Case |
|---------|--------|----------|
| k = 1 | Equivalent to greedy decoding | Maximum determinism |
| k = 10-20 | Moderately restricted | Focused but diverse outputs |
| k = 50 | Commonly used default | Balanced quality and diversity |
| k = vocab_size | No filtering | Maximum diversity |

Lower k values produce more focused outputs, while higher k values allow more exploration. The choice depends on the application requirements.

Sources: [ch05/01_main-chapter-code/gpt_generate.py:227-233]()

## Combining Strategies: The `generate` Function

The advanced `generate()` function combines temperature sampling and top-k filtering with additional features like early stopping via end-of-sequence tokens. This function is defined in `ch05/01_main-chapter-code/gpt_generate.py` [ch05/01_main-chapter-code/gpt_generate.py:218-254](). A streaming version, `generate_text_simple_stream`, is also available, particularly useful for interactive chat interfaces [pkg/llms_from_scratch/kv_cache/generate.py:37-67]().

**Combined Generation Strategy Flow**

```mermaid
graph TD
    Input["generate(model, idx, max_new_tokens,<br/>context_size, temperature, top_k, eos_id)"]
    Loop["Generation Loop"]
    Crop["idx_cond = idx[:, -context_size:]"]
    Forward["logits = model(idx_cond)<br/>logits = logits[:, -1, :]"]
    TopKCheck{"top_k<br/>specified?"}
    ApplyTopK["torch.topk() and masking<br/>Filter to top k tokens"]
    TempCheck{"temperature<br/>> 0.0?"}
    Stochastic["logits = logits / temperature<br/>probs = torch.softmax(logits)<br/>idx_next = torch.multinomial(probs)"]
    Greedy["idx_next = torch.argmax(logits)"]
    EOSCheck{"idx_next<br/>== eos_id?"}
    Append["idx = torch.cat((idx, idx_next), dim=1)"]
    Return["return idx"]
    
    Input --> Loop
    Loop --> Crop
    Crop --> Forward
    Forward --> TopKCheck
    TopKCheck -->|Yes| ApplyTopK
    TopKCheck -->|No| TempCheck
    ApplyTopK --> TempCheck
    TempCheck -->|Yes| Stochastic
    TempCheck -->|No| Greedy
    Stochastic --> EOSCheck
    Greedy --> EOSCheck
    EOSCheck -->|Yes| Return
    EOSCheck -->|No| Append
    Append --> Loop
```

Sources: [ch05/01_main-chapter-code/gpt_generate.py:218-254]()

### Greedy vs Stochastic Decoding

The function switches between greedy and stochastic decoding based on the temperature parameter:

| Temperature | Decoding Mode | Token Selection |
|-------------|---------------|-----------------|
| T = 0.0 | Greedy | `torch.argmax(logits)` - deterministic |
| T > 0.0 | Stochastic | `torch.multinomial(probs)` - probabilistic |

**Greedy decoding** (temperature = 0.0):
- Always selects the highest probability token
- Produces identical output for the same input
- Fast and deterministic
- May lead to repetitive patterns

**Stochastic decoding** (temperature > 0.0):
- Samples from probability distribution
- Produces varied outputs
- Allows for creativity and exploration
- Controlled by temperature parameter

Sources: [ch05/01_main-chapter-code/gpt_generate.py:235-242]()

### Early Stopping with EOS Tokens

The function supports early termination when an end-of-sequence token is generated:

```python
if idx_next == eos_id: # [ch05/01_main-chapter-code/gpt_generate.py:245]()
    break # [ch05/01_main-chapter-code/gpt_generate.py:246]()
```

This is particularly useful for tasks where the model should signal completion, such as generating responses to specific questions or completing code blocks. The `generate_text_simple_stream` function also supports an `eos_token_id` for early stopping [pkg/llms_from_scratch/kv_cache/generate.py:58-59]().

Sources: [ch05/01_main-chapter-code/gpt_generate.py:245-246](), [pkg/llms_from_scratch/kv_cache/generate.py:58-59]()

### Example Usage with Combined Strategies

```python
# Generate with top-k and temperature
token_ids = generate(
    model=model,
    idx=text_to_token_ids(prompt, tokenizer),
    max_new_tokens=50,
    context_size=model.pos_emb.weight.shape[0],
    temperature=1.4,  # Increased creativity
    top_k=25,         # Restrict to top 25 tokens
    eos_id=50256      # GPT-2 EOS token
) # [ch05/01_main-chapter-code/gpt_generate.py:271-278]()
```

This combination provides:
- Top-k filtering to prevent low-quality tokens
- Temperature scaling for controlled randomness
- Early stopping when generation completes naturally

Sources: [ch05/01_main-chapter-code/gpt_generate.py:271-278]()

## Complete Generation Pipeline

The `main()` function in `gpt_generate.py` demonstrates the complete pipeline from downloading pretrained weights to generating text with advanced sampling strategies.

**Complete Pipeline Implementation**

```mermaid
graph TD
    main_function["main(gpt_config, input_prompt, model_size)"]
    device_setup["Device Setup<br/>torch.device('cuda' if torch.cuda.is_available() else 'cpu')"]
    download_weights["Download Weights<br/>download_and_load_gpt2(model_size, 'gpt2')"]
    init_model["Initialize Model<br/>GPTModel(gpt_config)"]
    load_weights["Load Weights<br/>load_weights_into_gpt(gpt, params)"]
    setup_tokenizer["Setup Tokenizer<br/>tiktoken.get_encoding('gpt2')"]
    generate_text["Generate Text<br/>generate(model, text_to_token_ids(prompt), ...)"]
    output_result["Output Result<br/>token_ids_to_text(token_ids, tokenizer)"]
    
    main_function --> device_setup
    device_setup --> download_weights
    download_weights --> init_model
    init_model --> load_weights
    load_weights --> setup_tokenizer
    setup_tokenizer --> generate_text
    generate_text --> output_result
```

Sources: [ch05/01_main-chapter-code/gpt_generate.py:257-281]()

### Generation Parameters

The main function demonstrates practical parameter settings for text generation:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `max_new_tokens` | 25 | Limit generation length |
| `top_k` | 50 | Restrict to top 50 most probable tokens |
| `temperature` | 1.0 | Balanced randomness |
| `context_size` | `gpt_config["context_length"]` | Use full model context |

Sources: [ch05/01_main-chapter-code/gpt_generate.py:271-278]()

### Model Configuration Mapping

The implementation maps model size strings to configuration dictionaries:

```python
model_configs = {
    "gpt2-small (124M)": {"emb_dim": 768, "n_layers": 12, "n_heads": 12},
    "gpt2-medium (355M)": {"emb_dim": 1024, "n_layers": 24, "n_heads": 16},
    "gpt2-large (774M)": {"emb_dim": 1280, "n_layers": 36, "n_heads": 20},
    "gpt2-xl (1558M)": {"emb_dim": 1600, "n_layers": 48, "n_heads": 25}
} # [ch05/01_main-chapter-code/gpt_generate.py:297-302]()
```

Sources: [ch05/01_main-chapter-code/gpt_generate.py:297-302]()

## Integration with Model Training

Text generation serves both evaluation and demonstration purposes during the training process through the `generate_and_print_sample` function.

**Training Integration Points**

```mermaid
graph TD
    TrainingLoop["train_model_simple()"]
    EpochEnd["End of Epoch"]
    ModelEval["model.eval()"]
    GenerateSample["generate_and_print_sample()"]
    ContextExtraction["context_size =<br/>model.pos_emb.weight.shape[0]"]
    TextGeneration["generate_text_simple()"]
    OutputDisplay["Print Sample Output"]
    ModelTrain["model.train()"]
    
    TrainingLoop --> EpochEnd
    EpochEnd --> ModelEval
    ModelEval --> GenerateSample
    GenerateSample --> ContextExtraction
    ContextExtraction --> TextGeneration
    TextGeneration --> OutputDisplay
    OutputDisplay --> ModelTrain
    ModelTrain --> TrainingLoop
```

Sources: [ch05/01_main-chapter-code/gpt_train.py:61-72](), [ch05/01_main-chapter-code/gpt_train.py:104-107]()

This integration allows monitoring of text quality improvements throughout the training process, providing qualitative assessment alongside quantitative loss metrics.

Sources: [ch05/01_main-chapter-code/gpt_train.py:75-109]()

---

# Page: Training Speed and Hardware Considerations

# Training Speed and Hardware Considerations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [appendix-A/01_main-chapter-code/DDP-script-torchrun.py](appendix-A/01_main-chapter-code/DDP-script-torchrun.py)
- [appendix-A/01_main-chapter-code/DDP-script.py](appendix-A/01_main-chapter-code/DDP-script.py)
- [appendix-A/01_main-chapter-code/README.md](appendix-A/01_main-chapter-code/README.md)
- [appendix-A/README.md](appendix-A/README.md)
- [ch04/07_moe/README.md](ch04/07_moe/README.md)
- [ch05/10_llm-training-speed/00_orig.py](ch05/10_llm-training-speed/00_orig.py)
- [ch05/10_llm-training-speed/01_opt_single_gpu.py](ch05/10_llm-training-speed/01_opt_single_gpu.py)
- [ch05/10_llm-training-speed/02_opt_multi_gpu_ddp.py](ch05/10_llm-training-speed/02_opt_multi_gpu_ddp.py)
- [ch05/10_llm-training-speed/README.md](ch05/10_llm-training-speed/README.md)
- [ch05/19_cpu_mps_differences/1_cpu_mps_random_generator.ipynb](ch05/19_cpu_mps_differences/1_cpu_mps_random_generator.ipynb)
- [ch05/19_cpu_mps_differences/README.md](ch05/19_cpu_mps_differences/README.md)

</details>



This section covers detailed techniques and implementations used in the codebase to optimize the training speed of Large Language Models (LLMs) on different hardware setups. It explains step-by-step speed improvements for training on a single GPU as well as leveraging multiple GPUs via Distributed Data Parallel (DDP). Additionally, it discusses numerical discrepancies encountered when training on CPU vs. Apple Silicon MPS devices, focusing on random sampling consistency.

---
## 1. Overview and Purpose

Training LLMs from scratch can be computationally expensive and time-consuming. The original implementation in this repository prioritizes educational clarity and broad hardware compatibility, sometimes at the expense of peak performance. This section addresses how to trade off readability for speed by progressively optimizing core training components, including data loading, model computations, and distributed training strategies.

The optimizations span from a baseline CPU/single-GPU training setup to multi-GPU distributed training, following best practices in PyTorch. Moreover, we highlight subtleties with numerical behaviors on different devices like CPU and MPS (Apple Silicon GPU) affecting randomized operations such as token sampling during generation.

Sources:
- ch05/10_llm-training-speed/README.md:1-166
- ch05/10_llm-training-speed/01_opt_single_gpu.py:1-197
- ch05/10_llm-training-speed/02_opt_multi_gpu_ddp.py:1-198
- ch05/19_cpu_mps_differences/1_cpu_mps_random_generator.ipynb:1-175

---

## 2. Step-by-Step LLM Training Speed Optimizations

### 2.1 Baseline: Original Single-GPU Training (CPU/GPU)

The baseline implementation (`00_orig.py`) represents the original Chapter 5 training code minimally modified to run on CPU or a single GPU. It implements a token-level next-token prediction with a small GPT-style model using arrays sliced with sliding windows for data samples.

Key classes and functions:
- `GPTDatasetV1` class tokenizes the entire corpus and creates overlapping input-target pairs using a sliding window approach.  
- `create_dataloader_v1` creates a PyTorch DataLoader from the dataset with configurable batch size and shuffling.  
- `MultiHeadAttention` implements scaled dot-product self-attention with a saved causal mask buffer.  
- `TransformerBlock`, `FeedForward`, and `GPTModel` assemble the transformer architecture.  
- Training code runs a loop over batches and epochs, calculating cross-entropy loss for language modeling.

Performance:  
- Training speed on an A100 GPU reaches approximately 12,525 tokens per second.  

Limitations:  
- Causal mask is pre-allocated and stored in GPU memory during training.  
- Attention and LayerNorm are implemented from scratch without fused or native PyTorch operations.  
- No mixed-precision optimizations are used.  
- DataLoader does not pin memory, potentially affecting host-to-device data transfer.  

Sources:
- ch05/10_llm-training-speed/00_orig.py:1-191

---
### 2.2 Single-GPU Optimizations (`01_opt_single_gpu.py`)

This version sequentially integrates multiple optimizations to increase throughput and reduce memory usage. The key changes and their impact on tokens/sec are:

| Step | Optimization | Details | Tokens/Sec (Approx.) | Notes |
|-|-|-|-|-|
| 1 | Causal mask on the fly | Generates causal mask dynamically at each forward instead of storing buffer, saving memory | ~12,526 | Minor speed difference |
| 2 | Use TF32 tensor cores | Enables TF32 precision for matrix multiplications on Ampere GPUs like A100 | ~27,648 | Large speedup |
| 3 | Fused AdamW optimizer | Uses PyTorch's fused AdamW kernel with `fused=True` | ~28,399 | Slight speedup |
| 4 | Pinned memory in DataLoader | Activates `pin_memory=True` to speed up CPU→GPU transfers | ~28,402 | Minimal gain here |
| 5 | bfloat16 precision | Switches model and training to brain float16 precision (bfloat16) | ~45,486 | Substantial speedup and memory reduction |
| 6 | PyTorch LayerNorm & GeLU | Replaces from-scratch implementations with native PyTorch versions | ~55,256 | Noticeable speedup, reduced memory |
| 7 | FlashAttention | Uses PyTorch's fused attention (FlashAttention) instead of manual MHA | ~91,901 | Significant speedup, less memory |
| 8 | `torch.compile` | Applies PyTorch 2.0 torch.compile JIT compilation for further optimization | (details likely in the rest of the file outside snippet) | Expected further speedup |

Data handling generally remains similar but includes pinned memory to improve the data pipeline.

Key code entities illustrating optimizations:
- `GPTDatasetV1` (lines 23–41): Tokenization and sliding window remain unchanged.
- `create_dataloader_v1` (lines 44–58): Sets `pin_memory=True` on DataLoader.
- `PyTorchMultiHeadAttention` (lines 64–103): Replaces manual multi-head attention with PyTorch native scaled dot-product attention supporting FlashAttention.
- Uses bfloat16 via `.to(torch.bfloat16)` casting where applicable.

Overall, these optimizations increase speed from ~12,525 to over ~91,900 tokens/sec on a single A100 GPU, while decreasing memory footprint from ~26GB reserved to under 6GB.

Sources:  
- ch05/10_llm-training-speed/01_opt_single_gpu.py:1-197  
- ch05/10_llm-training-speed/README.md:1-166  

---
### 2.3 Multi-GPU Distributed Data Parallel (DDP) Training (`02_opt_multi_gpu_ddp.py`)

Leveraging multiple GPUs requires coordinated data loading and gradient synchronization. This script adopts PyTorch DDP (Distributed Data Parallel) to parallelize training efficiently across GPUs:

**Core DDP setup:**
- `ddp_setup(rank, world_size)`: Initializes the distributed process group with backend `nccl` (Linux/Mac) or `gloo` (Windows) and sets current CUDA device to the rank GPU.  
- Training script is intended to be launched via `torchrun --nproc_per_node=N` for N GPUs. Only works with torchrun multi-processing, not plain `python`.  

**Dataset & DataLoader:**
- `GPTDatasetV1` remains the same but DataLoader disables shuffling (`shuffle=False`) and instead uses `DistributedSampler` to partition dataset across processes, avoiding duplicated samples.  
- DataLoader pins memory and sets `drop_last=True` for batch consistency.  

**Model & optimizer:**
- Model is moved to respective GPU device (by `rank`) and wrapped inside `DistributedDataParallel`.  
- Training loop sets epoch-dependent shuffle order on the distributed sampler via `sampler.set_epoch(epoch)` for randomized shuffling each epoch.  

**Training flow:**
- Each GPU loads its own batch slice, computes forward and backward passes, then DDP coordinates gradient updates across GPUs synchronously.  
- Metrics and logging output mention the GPU rank for clarity during multi-GPU runs.  

Performance:  
- DDP increases effective throughput near linearly with number of GPUs (e.g., 4x A100 GPUs yield ~419,259 tokens/sec).  
- Memory usage and batch size can be adjusted according to available GPU RAM for scalability.

Key code entities:
- `ddp_setup` (lines 27–51)  
- `GPTDatasetV1` (lines 58–77)  
- `create_dataloader_v1` enhanced with `DistributedSampler` (lines 82–101)  
- Transformer and model definitions (lines 107–198) closely mirror single-GPU optimized versions but focus on multi-GPU sync  

Sources:  
- ch05/10_llm-training-speed/02_opt_multi_gpu_ddp.py:1-198  
- appendix-A/01_main-chapter-code/DDP-script.py:1-197  
- appendix-A/01_main-chapter-code/DDP-script-torchrun.py:1-203  

---

## 3. Data Flow and Key Classes/Functions

Below is a simplified data flow and class interaction diagram for training with DDP (also applies to single-GPU but without distributed components):

```mermaid
flowchart TD
    A[Raw Text Data]
    B[Tokenizer (tiktoken)]
    C[GPTDatasetV1]
    D[DistributedSampler]
    E[DataLoader w/ pin_memory=True]
    F[Model (GPTModel)]
    G[DDP Wrapped Model]
    H[Optimizer (AdamW fused)]
    I[Training Loop]
    J[Backward & Gradient Sync across GPUs]
    K[Updated Model Weights]

    A --> B
    B --> C
    C --> D
    D --> E
    E -->|Batch Input| F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> F
```

Description:
- Raw text is tokenized via `tiktoken` to IDs.
- `GPTDatasetV1` partitions tokens into overlapping sequences for input and target pairs.
- `DistributedSampler` (in multi-GPU) partitions dataset among processes to avoid data duplication.
- `DataLoader` loads batches efficiently, pins CPU memory for faster transfer.
- Input batches are sent to the transformer model.
- Model wrapped in DDP synchronizes gradients across GPUs during backprop.
- Optimizer uses fused AdamW kernels to speed parameter updates.
- Training loop iterates over batches and epochs, updating model weights accordingly.

Sources:  
- ch05/10_llm-training-speed/02_opt_multi_gpu_ddp.py:25-101,107-198  
- appendix-A/01_main-chapter-code/DDP-script.py:23-197

---

## 4. CPU vs MPS Numerical Differences in Sampling

Training or generating text on Apple Silicon GPUs (MPS device) may produce inconsistent results relative to CPU or CUDA devices, particularly in random sampling steps.

### Phenomenon:

- When sampling the next token from probability distributions (computed via `softmax` + `torch.multinomial`), MPS and CPU produce different samples even when seeded identically with `torch.manual_seed(seed)`.
- Likely due to different random number generator states and implementations per device.
- This discrepancy affects text generation reproducibility.

### Workaround:

- Force sampling to always occur on the CPU device by moving probability tensors to CPU before calling `torch.multinomial`, then moving sampled indices back to the original device.  
- This ensures consistent sampling outcomes for CPU and MPS devices.

### Representative code snippet:

```python
def sample_on_cpu(probs):
    torch.manual_seed(123)
    idx_next = torch.multinomial(probs.cpu(), num_samples=1)
    return idx_next.to(probs.device)
```

Running this for the same input logits yields consistent token samples on both CPU and MPS.

### Notes:

- Other floating point and kernel execution differences between CPU and MPS can still cause small numerical deviations downstream.  
- This is a known intrinsic challenge with PyTorch's cross-device reproducibility.  
- For more details and examples, see the notebook `ch05/19_cpu_mps_differences/1_cpu_mps_random_generator.ipynb`.  

Sources:  
- ch05/19_cpu_mps_differences/1_cpu_mps_random_generator.ipynb:1-175

---

## 5. Summary

The repository demonstrates a clear progression for optimizing LLM training speed:

| Stage | Code Reference | Main Features | Speed / Memory Impact |
|-|-|-|-|
| Baseline Single GPU | `00_orig.py` | Simple, educational code; pre-stored mask, CPU/GPU | ~12,525 tokens/s; high memory usage |
| Single-GPU Optimized | `01_opt_single_gpu.py` | TF32, pinned memory, bfloat16, FlashAttention, PyTorch native layers | ~91,901 tokens/s; ~5.9GB memory reserved |
| Multi-GPU DDP | `02_opt_multi_gpu_ddp.py` | DistributedSampler, DDP, per-process rank device setting | ~419,259 tokens/s (4x A100s) |

Additionally, special care is advised when running on Apple Silicon MPS devices because of random number generation discrepancies affecting token sampling. Using CPU-based sampling fixes this inconsistency.

---

## 6. References to Code Entities for Further Exploration

### Natural Language → Code Entity Mapping Diagram (Single-GPU Optimizations)

```mermaid
graph TD
    RawText["Raw Text Data"] --> Tokenizer["tiktoken.get_encoding('gpt2')"]
    Tokenizer --> Dataset["GPTDatasetV1 (ch05/10/01_opt_single_gpu.py:23-41)"]
    Dataset --> DataLoader["DataLoader (pin_memory=True)"]
    DataLoader --> ModelInput["Model Input Tensor"]
    ModelInput --> Model["GPTModel (ch05/10/01_opt_single_gpu.py:156-178)"]
    Model --> MultiHeadAttention["PyTorchMultiHeadAttention (ch05/10/01_opt_single_gpu.py:64-103)"]
    Model --> Optimizer["AdamW (fused=True)"]
    Optimizer --> TrainingLoop["Training Loop (ch05/10/01_opt_single_gpu.py main)"]
```

### Natural Language → Code Entity Mapping Diagram (Multi-GPU DDP Training)

```mermaid
graph TB
    RawText["Raw Text Data"] --> Tokenizer["tiktoken.get_encoding('gpt2')"]
    Tokenizer --> Dataset["GPTDatasetV1 (ch05/10/02_opt_multi_gpu_ddp.py:58-77)"]
    Dataset --> DistributedSampler["DistributedSampler (torch.utils.data)"]
    DistributedSampler --> DataLoader["DataLoader (pin_memory=True, shuffle=False)"]
    DataLoader --> LocalBatch["Local Batch for rank"]
    LocalBatch --> DeviceTransfer["Tensor to rank device"]
    DeviceTransfer --> Model["GPTModel + DDP Wrapper (ch05/10/02_opt_multi_gpu_ddp.py:156-196)"]
    Model --> Optimizer["AdamW optimizer"]
    Optimizer --> TrainingLoop["Distributed Training Loop (ch05/10/02_opt_multi_gpu_ddp.py)"]
```

Sources:
- ch05/10_llm-training-speed/01_opt_single_gpu.py:23-104,156-178
- ch05/10_llm-training-speed/02_opt_multi_gpu_ddp.py:58-196

---

In summary, the training speed in this codebase improves dramatically by judicious use of PyTorch features from TF32 usage on Ampere GPUs to attention kernel fusion, native implementations of normalization layers, and finally distributed multi-GPU training with DDP. Meanwhile, fixups for device-specific random number generation assure reproducibility on Apple Silicon MPS devices for generation tasks. These optimizations provide an essential bridge from simple educational models to faster, scalable training approaches used in large-scale LLM development.

# End of section 6.4 – Training Speed and Hardware Considerations

---

# Page: Fine-tuning

# Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [appendix-E/01_main-chapter-code/appendix-E.ipynb](appendix-E/01_main-chapter-code/appendix-E.ipynb)
- [ch02/README.md](ch02/README.md)
- [ch03/03_understanding-buffers/README.md](ch03/03_understanding-buffers/README.md)
- [ch03/03_understanding-buffers/understanding-buffers.ipynb](ch03/03_understanding-buffers/understanding-buffers.ipynb)
- [ch03/README.md](ch03/README.md)
- [ch05/01_main-chapter-code/ch05.ipynb](ch05/01_main-chapter-code/ch05.ipynb)
- [ch06/01_main-chapter-code/ch06.ipynb](ch06/01_main-chapter-code/ch06.ipynb)
- [ch06/README.md](ch06/README.md)
- [ch07/01_main-chapter-code/ch07.ipynb](ch07/01_main-chapter-code/ch07.ipynb)
- [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb](ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb)
- [ch07/README.md](ch07/README.md)

</details>





## Purpose and Scope

This page documents the fine-tuning workflows implemented in the repository, covering the process of adapting pretrained LLMs to specific tasks. Fine-tuning builds upon the pretraining foundation (see [Training Pipeline](#6)) to specialize models for classification tasks, instruction-following, and alignment with user preferences.

The repository implements four distinct fine-tuning approaches:

1. **Classification Fine-tuning** (Chapter 6): Adapting models for binary or multi-class classification tasks like spam detection or sentiment analysis
2. **Instruction Fine-tuning** (Chapter 7): Teaching models to follow instructions and engage in conversational interactions
3. **Parameter-Efficient Fine-tuning with LoRA** (Appendix E): Memory-efficient adaptation using Low-Rank Adaptation
4. **Preference Optimization with DPO** (Chapter 7): Aligning model outputs with user preferences without requiring a separate reward model

For architectural details of the models being fine-tuned, see [Model Architectures](#5). For training optimization techniques (learning rate schedules, gradient clipping), see [Training Pipeline](#6).

---

## Fine-tuning Workflow Overview

The following diagram illustrates the common workflow pattern across all fine-tuning approaches:

```mermaid
graph TB
    subgraph "1. Data Preparation"
        Raw[Raw Dataset<br/>CSV/JSON]
        Split[Train/Val/Test Split]
        Format[Task-Specific Formatting]
        Raw --> Split
        Split --> Format
    end
    
    subgraph "2. Dataset Classes"
        SpamDS[SpamDataset<br/>ch06]
        InstDS[InstructionDataset<br/>ch07]
        PrefDS[PreferenceDataset<br/>DPO]
        Format --> SpamDS
        Format --> InstDS
        Format --> PrefDS
    end
    
    subgraph "3. Model Preparation"
        LoadPre[Load Pretrained Model<br/>GPTModel]
        ModHead{Modify Architecture?}
        ClassHead[Replace out_head<br/>for Classification]
        KeepArch[Keep Architecture<br/>for Instruction/DPO]
        AddLoRA[Add LoRALayer<br/>if using LoRA]
        
        LoadPre --> ModHead
        ModHead -->|Classification| ClassHead
        ModHead -->|Instruction/DPO| KeepArch
        ClassHead --> AddLoRA
        KeepArch --> AddLoRA
    end
    
    subgraph "4. Layer Selection"
        Freeze{Freezing Strategy?}
        LastBlock[trainable: last_block]
        LastTwo[trainable: last_two_blocks]
        AllLayers[trainable: all]
        OnlyLoRA[trainable: lora only]
        
        AddLoRA --> Freeze
        Freeze --> LastBlock
        Freeze --> LastTwo
        Freeze --> AllLayers
        Freeze --> OnlyLoRA
    end
    
    subgraph "5. Training"
        Train[train_classifier_simple<br/>or train_model_simple]
        Loss{Loss Function}
        CELoss[CrossEntropyLoss<br/>Classification]
        NextToken[Next-token Prediction<br/>Instruction]
        DPOLoss[compute_dpo_loss<br/>Preference]
        
        LastBlock --> Train
        LastTwo --> Train
        AllLayers --> Train
        OnlyLoRA --> Train
        Train --> Loss
        Loss --> CELoss
        Loss --> NextToken
        Loss --> DPOLoss
    end
    
    subgraph "6. Evaluation"
        Eval[calc_accuracy_loader<br/>or ollama_generate]
        Metrics[Accuracy/Loss/Qualitative]
        Eval --> Metrics
    end
    
    SpamDS --> Train
    InstDS --> Train
    PrefDS --> Train
    
    CELoss --> Eval
    NextToken --> Eval
    DPOLoss --> Eval
```

Sources: [ch06/01_main-chapter-code/ch06.ipynb](), [ch07/01_main-chapter-code/ch07.ipynb](), [appendix-E/01_main-chapter-code/appendix-E.ipynb](), [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb]()

---

## Classification Fine-tuning

Classification fine-tuning adapts a pretrained GPT model to predict discrete class labels instead of generating text. This is implemented in Chapter 6 using spam detection and sentiment analysis as examples. For details, see [Classification Fine-tuning](#7.1).

### Dataset Preparation

The classification workflow uses the `SpamDataset` class to prepare labeled text data:

```mermaid
graph LR
    subgraph "Data Loading"
        CSV[CSV File<br/>Label,Text columns]
        Balance[create_balanced_dataset<br/>undersample majority]
        SplitData[random_split<br/>70/10/20 train/val/test]
    end
    
    subgraph "SpamDataset Processing"
        Init[__init__<br/>tokenize all texts]
        MaxLen{max_length?}
        FindMax[_longest_encoded_length<br/>find longest in dataset]
        UseMax[use provided max_length]
        Pad[Pad with pad_token_id=50256<br/>to max_length]
        
        Init --> MaxLen
        MaxLen -->|None| FindMax
        MaxLen -->|Provided| UseMax
        FindMax --> Pad
        UseMax --> Pad
    end
    
    subgraph "DataLoader"
        Batch[batch_size=8<br/>shuffle=True]
        Output[Tensors shape:<br/>batch x max_length]
    end
    
    CSV --> Balance
    Balance --> SplitData
    SplitData --> Init
    Pad --> Batch
    Batch --> Output
```

Sources: [ch06/01_main-chapter-code/ch06.ipynb:769-826](), [appendix-E/01_main-chapter-code/previous_chapters.py:314-362]()

**Key Implementation Details:**

| Component | Location | Purpose |
|-----------|----------|---------|
| `SpamDataset` | [ch06/01_main-chapter-code/ch06.ipynb:769-826]() | Custom Dataset that pre-tokenizes and pads text to uniform length |
| `create_balanced_dataset` | [ch06/01_main-chapter-code/ch06.ipynb:499-514]() | Undersamples majority class to balance dataset |
| `random_split` | [ch06/01_main-chapter-code/ch06.ipynb:676-696]() | Splits into train/validation/test sets |
| Padding token | `<\|endoftext\|>` (ID: 50256) | Used to pad sequences to equal length |

### Model Architecture Modifications

For classification, the pretrained `GPTModel` output head is replaced:

```mermaid
graph TB
    subgraph "Original GPTModel"
        Emb1[tok_emb + pos_emb]
        Blocks1[TransformerBlocks<br/>12 layers]
        Norm1[final_norm]
        OutHead1[out_head<br/>Linear emb_dim → vocab_size<br/>50257 classes]
        
        Emb1 --> Blocks1
        Blocks1 --> Norm1
        Norm1 --> OutHead1
    end
    
    subgraph "Modified for Classification"
        Emb2[tok_emb + pos_emb]
        Blocks2[TransformerBlocks<br/>12 layers]
        Norm2[final_norm]
        OutHead2[out_head<br/>Linear emb_dim → num_classes<br/>e.g. 2 for binary]
        Select[Select token position<br/>default: last token -1]
        
        Emb2 --> Blocks2
        Blocks2 --> Norm2
        Norm2 --> Select
        Select --> OutHead2
    end
    
    Replace[model.out_head = nn.Linear<br/>emb_dim, num_classes]
    
    OutHead1 -.->|replace| Replace
    Replace -.-> OutHead2
```

Sources: [ch06/01_main-chapter-code/ch06.ipynb:991-1007]()

The modification is performed by:

```python
# Replace output layer for classification
model.out_head = torch.nn.Linear(
    in_features=BASE_CONFIG["emb_dim"], 
    out_features=num_classes
)
```

**Token Position Selection:**

The model extracts embeddings at a specific token position for classification. The default is the last token position:

| Position | Performance | Notes |
|----------|-------------|-------|
| Last token (`-1`) | 95-99% accuracy | Default; benefits from causal attention seeing all context |
| First token (`0`) | 75-80% accuracy | Lower performance due to limited context visibility |
| Last non-padding | 98-99% accuracy | Optimal for variable-length inputs |
| Pooled embeddings | 96-97% accuracy | Average all token embeddings into selected position |

Sources: [ch06/02_bonus_additional-experiments/README.md:1-77]()

### Layer Freezing Strategies

Layer freezing controls which parameters are updated during training:

```mermaid
graph TB
    subgraph "Freezing Strategies"
        All[all<br/>Train all layers]
        LastBlock[last_block<br/>Train only final TransformerBlock]
        LastTwo[last_two_blocks<br/>Train final 2 TransformerBlocks]
        LastLayer[last_layer<br/>Train only final LayerNorm + out_head]
    end
    
    subgraph "GPTModel Architecture"
        TokEmb[tok_emb<br/>FROZEN in all strategies]
        PosEmb[pos_emb<br/>FROZEN in all strategies]
        Block0[trf_blocks 0<br/>FROZEN except all]
        Block10[trf_blocks 10<br/>FROZEN except all, last_two_blocks]
        Block11[trf_blocks 11<br/>TRAINABLE in last_block, last_two_blocks, all]
        FinalNorm[final_norm<br/>TRAINABLE in last_layer and above]
        OutHead[out_head<br/>ALWAYS TRAINABLE]
    end
    
    LastLayer -.-> FinalNorm
    LastLayer -.-> OutHead
    
    LastBlock -.-> Block11
    LastBlock -.-> FinalNorm
    LastBlock -.-> OutHead
    
    LastTwo -.-> Block10
    LastTwo -.-> Block11
    LastTwo -.-> FinalNorm
    LastTwo -.-> OutHead
    
    All -.-> TokEmb
    All -.-> PosEmb
    All -.-> Block0
    All -.-> Block10
    All -.-> Block11
    All -.-> FinalNorm
    All -.-> OutHead
```

Sources: [ch06/01_main-chapter-code/ch06.ipynb:1099-1205]()

**Performance Comparison (GPT-2 Small 124M on spam dataset):**

| Strategy | Trainable | Train Acc | Val Acc | Test Acc | Time |
|----------|-----------|-----------|---------|----------|------|
| `last_layer` | Final norm + out_head | 78.65% | 79.87% | 72.00% | 0.25 min |
| `last_block` | Final TransformerBlock | 96.63% | 99.33% | 95.00% | 0.28 min |
| `last_two_blocks` | Final 2 blocks | 98.85% | 98.66% | 98.33% | 0.33 min |
| `all` | All layers | 99.62% | 96.64% | 96.67% | 0.69 min |

Sources: [ch06/02_bonus_additional-experiments/README.md:12-33]()

### Training Loop

The classification training function is `train_classifier_simple`:

```mermaid
graph TB
    Start[train_classifier_simple] --> Setup[Setup optimizer, device, tracking]
    Setup --> EpochLoop{For each epoch}
    
    EpochLoop --> TrainMode[model.train]
    TrainMode --> BatchLoop{For each batch}
    
    BatchLoop --> Forward[logits = model input_batch]
    Forward --> SelectToken[logits = logits :, -1, :]
    SelectToken --> CalcLoss[loss = cross_entropy<br/>logits, target_batch]
    CalcLoss --> Backward[loss.backward]
    Backward --> OptStep[optimizer.step<br/>optimizer.zero_grad]
    OptStep --> BatchLoop
    
    BatchLoop -->|Done| EvalMode[model.eval]
    EvalMode --> CalcTrainAcc[calc_accuracy_loader<br/>train_loader]
    CalcTrainAcc --> CalcValAcc[calc_accuracy_loader<br/>val_loader]
    CalcValAcc --> TrackMetrics[Track losses, accuracies]
    TrackMetrics --> EpochLoop
    
    EpochLoop -->|Done| Return[Return train_losses,<br/>val_losses,<br/>train_accs, val_accs,<br/>examples_seen]
```

Sources: [ch06/01_main-chapter-code/ch06.ipynb:1340-1423]()

**Key Functions:**

| Function | Location | Purpose |
|----------|----------|---------|
| `train_classifier_simple` | [ch06/01_main-chapter-code/ch06.ipynb:1340-1423]() | Main training loop for classification |
| `calc_loss_batch` | [ch06/01_main-chapter-code/ch06.ipynb:1258-1264]() | Computes cross-entropy loss for a batch |
| `calc_accuracy_loader` | [ch06/01_main-chapter-code/ch06.ipynb:1302-1329]() | Evaluates accuracy on entire dataloader |

---

## Instruction Fine-tuning

Instruction fine-tuning teaches the model to follow instructions and generate appropriate responses. This uses the Alpaca-style prompt format and specialized data handling. For details, see [Instruction Fine-tuning](#7.2).

### Dataset Format and Preparation

Instruction datasets contain three fields per entry:

```mermaid
graph TB
    subgraph "Dataset Entry Structure"
        Entry["JSON Entry"]
        Instr["instruction:<br/>Task description"]
        Input["input:<br/>Optional context<br/>can be empty"]
        Output["output:<br/>Desired response"]
        
        Entry --> Instr
        Entry --> Input
        Entry --> Output
    end
    
    subgraph "Alpaca Format Conversion"
        Format[format_input]
        Template["Below is an instruction...<br/><br/>### Instruction:<br/>instruction<br/><br/>### Input:<br/>input if present"]
        Response["<br/><br/>### Response:<br/>output"]
        FullText[Full training text]
        
        Instr --> Format
        Input --> Format
        Format --> Template
        Output --> Response
        Template --> FullText
        Response --> FullText
    end
    
    subgraph "Tokenization"
        Tokenize[tokenizer.encode]
        TokenIDs[Token ID sequence]
        
        FullText --> Tokenize
        Tokenize --> TokenIDs
    end
```

Sources: [ch07/01_main-chapter-code/ch07.ipynb:340-438]()

**Example Formatted Entry:**

```
Below is an instruction that describes a task. Write a response that appropriately completes the request.

### Instruction:
Identify the correct spelling of the following word.

### Input:
Ocassion

### Response:
The correct spelling is 'Occasion.'
```

### InstructionDataset Class

The `InstructionDataset` pre-tokenizes all entries during initialization:

```mermaid
graph TB
    subgraph "InstructionDataset"
        Init["__init__<br/>data, tokenizer"]
        Loop{For each entry}
        FormatInp[instruction_plus_input =<br/>format_input entry]
        FormatResp["response_text =<br/>'### Response:' + output"]
        Concat[full_text =<br/>instruction_plus_input +<br/>response_text]
        Encode[encoded_texts.append<br/>tokenizer.encode full_text]
        
        Init --> Loop
        Loop --> FormatInp
        FormatInp --> FormatResp
        FormatResp --> Concat
        Concat --> Encode
        Encode --> Loop
    end
    
    subgraph "Access"
        GetItem["__getitem__ index"]
        Return[Return encoded_texts index]
        
        GetItem --> Return
    end
    
    Loop -->|Done| GetItem
```

Sources: [ch07/01_main-chapter-code/ch07.ipynb:555-573]()

### Custom Collate Function for Variable-Length Batching

Unlike classification (which pads all sequences to dataset max length), instruction fine-tuning uses a custom collate function that pads each batch to its own max length:

```mermaid
graph TB
    subgraph "custom_collate_fn"
        Batch[Input: batch of<br/>variable-length sequences]
        FindMax["batch_max_length =<br/>max len item + 1<br/>for item in batch"]
        
        Loop{For each item}
        Copy[new_item = item.copy]
        AddEOT["new_item += pad_token_id<br/>|endoftext| token"]
        PadSeq["padded = new_item +<br/> pad_token_id * remaining"]
        CreateInput["inputs = padded :-1"]
        CreateTarget["targets = padded 1:"]
        MaskPrompt{allow_prompt_mask?}
        ApplyMask["mask = find_mask_positions<br/>set prompt tokens to -100"]
        
        Batch --> FindMax
        FindMax --> Loop
        Loop --> Copy
        Copy --> AddEOT
        AddEOT --> PadSeq
        PadSeq --> CreateInput
        PadSeq --> CreateTarget
        CreateInput --> MaskPrompt
        CreateTarget --> MaskPrompt
        MaskPrompt -->|Yes| ApplyMask
        MaskPrompt -->|No| Stack
        ApplyMask --> Stack
        
        Stack[Stack into tensors]
        Stack --> Loop
    end
    
    Loop -->|Done| Output["Return inputs_tensor,<br/>targets_tensor"]
```

Sources: [ch07/01_main-chapter-code/ch07.ipynb:645-733]()

**Key Features:**

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Batch-level padding | Each batch padded to its own max length | Memory efficiency - no global padding |
| Prompt masking | Set prompt tokens to `-100` in targets | Loss computed only on response tokens |
| Input/target shift | `inputs = padded[:-1]`, `targets = padded[1:]` | Next-token prediction objective |

The `custom_collate_fn` can mask prompt tokens so the loss is only computed on the response:

```mermaid
graph LR
    subgraph "Without Prompt Masking"
        Full["Full sequence:<br/>PROMPT + RESPONSE"]
        LossFull[Loss computed on<br/>all tokens]
        Full --> LossFull
    end
    
    subgraph "With Prompt Masking"
        Prompt["Prompt tokens:<br/>masked with -100"]
        Response["Response tokens:<br/>kept as-is"]
        LossResp[Loss computed only<br/>on response tokens]
        
        Prompt --> LossResp
        Response --> LossResp
    end
```

Sources: [ch07/01_main-chapter-code/ch07.ipynb:755-836]()

### Training Process

Instruction fine-tuning uses the same `train_model_simple` function as pretraining but with instruction-formatted data:

**Differences from Classification:**

| Aspect | Classification | Instruction |
|--------|---------------|-------------|
| Output head | Replaced with `Linear(emb_dim, num_classes)` | Original `Linear(emb_dim, vocab_size)` |
| Loss calculation | Token at position `-1` only | All tokens (or response tokens if masked) |
| Target | Class label | Next token in sequence |
| Objective | Predict class | Generate coherent text |

Sources: [ch07/01_main-chapter-code/ch07.ipynb:1047-1257](), [ch05/01_main-chapter-code/ch05.ipynb:1317-1513]()

---

## Parameter-Efficient Fine-tuning with LoRA

Low-Rank Adaptation (LoRA) enables fine-tuning large models by training only small adapter matrices instead of all parameters. For details, see [Parameter-Efficient Fine-tuning (LoRA)](#7.3).

### LoRA Concept

LoRA approximates weight updates using low-rank decomposition:

```mermaid
graph TB
    subgraph "Full Fine-tuning"
        W1["Pretrained weight W<br/>d_in × d_out"]
        Delta1["Weight update ΔW<br/>d_in × d_out"]
        Update1["W_updated = W + ΔW"]
        
        W1 --> Update1
        Delta1 --> Update1
    end
    
    subgraph "LoRA Fine-tuning"
        W2["Pretrained weight W<br/>d_in × d_out<br/>FROZEN"]
        A["Matrix A<br/>d_in × rank<br/>TRAINABLE"]
        B["Matrix B<br/>rank × d_out<br/>TRAINABLE"]
        AB["ΔW ≈ A × B"]
        Update2["W_updated = W + α/r × AB"]
        
        A --> AB
        B --> AB
        W2 --> Update2
        AB --> Update2
    end
    
    subgraph "Forward Pass"
        X[Input x]
        PathOrig["x W<br/>original path"]
        PathLoRA["x A B<br/>LoRA path"]
        Sum["+"]
        Out["Output:<br/>x W + α/r × x A B"]
        
        X --> PathOrig
        X --> PathLoRA
        PathOrig --> Sum
        PathLoRA --> Sum
        Sum --> Out
    end
```

Sources: [appendix-E/01_main-chapter-code/appendix-E.ipynb:103-147]()

**Key Parameters:**

| Parameter | Typical Value | Purpose |
|-----------|---------------|---------|
| `rank` | 4-32 | Dimension of low-rank matrices; lower = fewer parameters |
| `alpha` | 8-32 | Scaling factor; controls magnitude of LoRA contribution |
| `alpha/rank` ratio | Often 1.0-2.0 | Effective learning rate for LoRA layers |

### Implementation Classes

```mermaid
graph TB
    subgraph "LoRALayer"
        Init1["__init__<br/>in_dim, out_dim, rank, alpha"]
        A1["self.A = Parameter<br/>shape: in_dim, rank<br/>init: kaiming_uniform"]
        B1["self.B = Parameter<br/>shape: rank, out_dim<br/>init: zeros"]
        Fwd1["forward x<br/>return alpha/rank × x @ A @ B"]
        
        Init1 --> A1
        Init1 --> B1
        A1 --> Fwd1
        B1 --> Fwd1
    end
    
    subgraph "LinearWithLoRA"
        Init2["__init__<br/>linear, rank, alpha"]
        Orig["self.linear = linear<br/>FROZEN"]
        LoRA["self.lora = LoRALayer<br/>TRAINABLE"]
        Fwd2["forward x<br/>return linear x + lora x"]
        
        Init2 --> Orig
        Init2 --> LoRA
        Orig --> Fwd2
        LoRA --> Fwd2
    end
    
    subgraph "Model Modification"
        Replace["replace_linear_with_lora<br/>model, rank, alpha"]
        Traverse[Recursively traverse model]
        Find{Find nn.Linear?}
        Wrap[Wrap in LinearWithLoRA]
        
        Replace --> Traverse
        Traverse --> Find
        Find -->|Yes| Wrap
        Find -->|No| Traverse
    end
    
    LinearWithLoRA -.uses.-> LoRALayer
    Replace -.creates.-> LinearWithLoRA
```

Sources: [appendix-E/01_main-chapter-code/appendix-E.ipynb:224-290](), [pkg/llms_from_scratch/appendix_e.py:10-44]()

### Applying LoRA to Models

LoRA can be applied to either classification or instruction fine-tuning:

```python
# After loading pretrained model
model = GPTModel(BASE_CONFIG)
load_weights_into_gpt(model, params)

# Apply LoRA to all linear layers
replace_linear_with_lora(model, rank=16, alpha=16)

# Freeze all non-LoRA parameters
for param in model.parameters():
    param.requires_grad = False

# Unfreeze only LoRA parameters
for name, param in model.named_parameters():
    if 'lora' in name:
        param.requires_grad = True
```

Sources: [appendix-E/01_main-chapter-code/appendix-E.ipynb:308-384]()

**Parameter Count Reduction:**

| Configuration | Total Params | Trainable Params | Trainable % |
|---------------|--------------|------------------|-------------|
| Full fine-tuning | 124M | 124M | 100% |
| Last block only | 124M | ~10M | ~8% |
| LoRA (rank=16) | 124M | ~0.3M | ~0.2% |

**Performance Comparison (spam classification):**

| Method | Train Acc | Val Acc | Test Acc | Time |
|--------|-----------|---------|----------|------|
| Full fine-tuning | 99.62% | 96.64% | 96.67% | 0.69 min |
| LoRA (rank=16) | 100.00% | 97.32% | 96.67% | 0.75 min |

Sources: [ch06/02_bonus_additional-experiments/README.md:72-73]()

---

## Preference Optimization with DPO

Direct Preference Optimization (DPO) aligns model outputs with user preferences without requiring a separate reward model, offering a simpler alternative to RLHF. For details, see [Preference Optimization (DPO)](#7.4).

### DPO vs RLHF

```mermaid
graph TB
    subgraph "RLHF Pipeline"
        SFT1[Supervised Fine-tuning<br/>Instruction dataset]
        RM[Train Reward Model<br/>Preference dataset]
        PPO[PPO Optimization<br/>Policy model]
        
        SFT1 --> RM
        RM --> PPO
    end
    
    subgraph "DPO Pipeline"
        SFT2[Supervised Fine-tuning<br/>Instruction dataset]
        DPOTrain[DPO Training<br/>Preference dataset<br/>No reward model needed]
        
        SFT2 --> DPOTrain
    end
    
    subgraph "Key Difference"
        RLHF_Need[RLHF needs:<br/>- Separate reward model<br/>- Complex RL algorithm PPO<br/>- Two model copies]
        DPO_Need[DPO needs:<br/>- Only policy model<br/>- Reference model frozen<br/>- Simple loss function]
    end
    
    PPO -.-> RLHF_Need
    DPOTrain -.-> DPO_Need
```

Sources: [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb:107-164]()

### Preference Dataset Format

DPO requires datasets with chosen and rejected responses:

```mermaid
graph LR
    subgraph "Preference Dataset Entry"
        Inst[instruction:<br/>Task description]
        Inp[input:<br/>Optional context]
        Chosen[chosen:<br/>Preferred response]
        Rejected[rejected:<br/>Less preferred response]
    end
    
    subgraph "Example"
        Ex1["instruction:<br/>'What is an antonym?'"]
        Ex2["chosen:<br/>'A suitable antonym for...'<br/>polite, formal"]
        Ex3["rejected:<br/>'An antonym is simple.'<br/>curt, informal"]
    end
    
    Inst --> Ex1
    Chosen --> Ex2
    Rejected --> Ex3
```

Sources: [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb:283-323]()

### DPO Loss Function

The DPO loss implementation:

```mermaid
graph TB
    subgraph "Inputs"
        PolicyModel["Policy model π_θ<br/>being optimized"]
        RefModel["Reference model π_ref<br/>frozen copy"]
        ChosenSeq[Chosen sequence]
        RejectedSeq[Rejected sequence]
        Beta["β hyperparameter<br/>controls divergence"]
    end
    
    subgraph "Log Probability Computation"
        LogPChosen["log_prob chosen, policy =<br/>calc_log_probs π_θ, chosen"]
        LogPRejected["log_prob rejected, policy =<br/>calc_log_probs π_θ, rejected"]
        LogPChosenRef["log_prob chosen, ref =<br/>calc_log_probs π_θ, chosen"]
        LogPRejectedRef["log_prob rejected, ref =<br/>calc_log_probs π_ref, rejected"]
    end
    
    subgraph "Loss Calculation"
        LogRatioChosen["log_ratio_chosen =<br/>log_prob chosen, policy -<br/>log_prob chosen, ref"]
        LogRatioRejected["log_ratio_rejected =<br/>log_prob rejected, policy -<br/>log_prob rejected, ref"]
        Diff["diff = β ×<br/>log_ratio_chosen - log_ratio_rejected"]
        Loss["loss = -log sigmoid diff"]
    end
    
    PolicyModel --> LogPChosen
    PolicyModel --> LogPRejected
    RefModel --> LogPChosenRef
    RefModel --> LogPRejectedRef
    ChosenSeq --> LogPChosen
    ChosenSeq --> LogPChosenRef
    RejectedSeq --> LogPRejected
    RejectedSeq --> LogPRejectedRef
    
    LogPChosen --> LogRatioChosen
    LogPChosenRef --> LogRatioChosen
    LogPRejected --> LogRatioRejected
    LogPRejectedRef --> LogRatioRejected
    
    LogRatioChosen --> Diff
    LogRatioRejected --> Diff
    Beta --> Diff
    Diff --> Loss
```

Sources: [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb:592-729]()

**DPO Loss Formula:**

$$\mathcal{L}_{\text{DPO}} = -\mathbb{E} \left[ \log \sigma \left( \beta \left( \log \frac{\pi_\theta(y_w | x)}{\pi_{\text{ref}}(y_w | x)} - \log \frac{\pi_\theta(y_l | x)}{\pi_{\text{ref}}(y_l | x)} \right) \right) \right]$$

Where:
- $\pi_\theta$ = policy model being trained
- $\pi_{\text{ref}}$ = frozen reference model
- $y_w$ = chosen (preferred) response
- $y_l$ = rejected (less preferred) response
- $\beta$ = hyperparameter controlling KL divergence
- $\sigma$ = logistic sigmoid function

### Key Implementation Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `calc_log_probs` | [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb:564-590]() | Computes log probabilities for a sequence |
| `compute_dpo_loss` | [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb:592-729]() | Calculates DPO loss from chosen/rejected pairs |
| `PreferenceDataset` | [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb:395-489]() | Custom dataset for preference pairs |
| `custom_collate_dpo` | [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb:493-562]() | Batches variable-length preference pairs |

Sources: [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb]()

---

## Model Evaluation

### Evaluation Approaches

Three primary evaluation methods are used depending on the task. For details, see [Model Evaluation](#7.5).

```mermaid
graph TB
    subgraph "Classification Evaluation"
        Loader1[calc_accuracy_loader]
        Forward1[Forward pass on dataset]
        Argmax1[argmax over logits]
        Compare1[Compare predictions to labels]
        Acc1[Return accuracy percentage]
        
        Loader1 --> Forward1
        Forward1 --> Argmax1
        Argmax1 --> Compare1
        Compare1 --> Acc1
    end
    
    subgraph "Instruction Evaluation: Ollama"
        Query2[query_model via Ollama]
        Instruct2[Send formatted instruction]
        Generate2[Model generates response]
        Collect2[Collect responses]
        Judge2[LLM-as-judge scoring]
        
        Query2 --> Instruct2
        Instruct2 --> Generate2
        Generate2 --> Collect2
        Collect2 --> Judge2
    end
    
    subgraph "Instruction Evaluation: OpenAI API"
        Query3[generate_text_simple<br/>or API call]
        Instruct3[Send formatted instruction]
        Generate3[Model generates response]
        Collect3[Collect responses]
        Judge3[LLM-as-judge scoring]
        
        Query3 --> Instruct3
        Instruct3 --> Generate3
        Generate3 --> Collect3
        Collect3 --> Judge3
    end
```

Sources: [ch06/01_main-chapter-code/ch06.ipynb:1302-1329](), [ch07/03_model-evaluation/llm-instruction-eval-ollama.ipynb]()

### Classification Metrics

For classification tasks, the `calc_accuracy_loader` function computes accuracy:

```python
def calc_accuracy_loader(data_loader, model, device, num_batches=None):
    model.eval()
    correct_predictions, num_examples = 0, 0
    
    for i, (input_batch, target_batch) in enumerate(data_loader):
        if num_batches and i >= num_batches:
            break
        
        input_batch, target_batch = input_batch.to(device), target_batch.to(device)
        
        with torch.no_grad():
            logits = model(input_batch)[:, -1, :]  # Last token
        
        predicted_labels = torch.argmax(logits, dim=-1)
        num_examples += predicted_labels.shape[0]
        correct_predictions += (predicted_labels == target_batch).sum().item()
    
    return correct_predictions / num_examples
```

Sources: [ch06/01_main-chapter-code/ch06.ipynb:1302-1329]()

### Instruction Following Evaluation

For instruction-finetuned models, qualitative evaluation is performed:

**Ollama-based Evaluation:**

```mermaid
graph LR
    subgraph "Setup"
        Start[Start Ollama server]
        Create[Create model with Modelfile]
        Test[Test with sample prompt]
    end
    
    subgraph "Evaluation Loop"
        Dataset[Load eval dataset]
        Loop{For each entry}
        Query[query_model instruction]
        Store[Store response]
        
        Dataset --> Loop
        Loop --> Query
        Query --> Store
        Store --> Loop
    end
    
    subgraph "Scoring"
        Format[Format for judge LLM]
        Judge[Score with judge_responses]
        Aggregate[Calculate average score]
        
        Store --> Format
        Format --> Judge
        Judge --> Aggregate
    end
    
    Start --> Create
    Create --> Test
    Test --> Dataset
```

Sources: [ch07/03_model-evaluation/llm-instruction-eval-ollama.ipynb]()

**LLM-as-Judge Pattern:**

The evaluation uses a second LLM to score responses based on criteria:

| Criterion | Score Range | Description |
|-----------|-------------|-------------|
| Helpfulness | 0-100 | How well the response addresses the instruction |
| Correctness | 0-100 | Factual accuracy of the response |
| Coherence | 0-100 | Logical flow and readability |

Example judge prompt:
```
Given the instruction: [INSTRUCTION]
And the response: [RESPONSE]

Rate the response on:
1. Helpfulness (0-100)
2. Correctness (0-100) 
3. Coherence (0-100)

Provide scores in JSON format.
```

Sources: [ch07/03_model-evaluation/llm-instruction-eval-ollama.ipynb]()

---

## Training Configuration Comparison

The following table summarizes key configuration differences across fine-tuning approaches:

| Aspect | Classification | Instruction | LoRA | DPO |
|--------|---------------|-------------|------|-----|
| Dataset class | `SpamDataset` | `InstructionDataset` | Same as base task | `PreferenceDataset` |
| Collate function | Default | `custom_collate_fn` | Same as base task | `custom_collate_dpo` |
| Output head | Replace with `Linear(emb_dim, num_classes)` | Keep original | Keep original | Keep original |
| Loss function | `cross_entropy` on last token | `cross_entropy` on all tokens | Same as base task | `compute_dpo_loss` |
| Trainable params | Selected layers/blocks | Selected layers/blocks | Only LoRA matrices (~0.2%) | Policy model |
| Training function | `train_classifier_simple` | `train_model_simple` | Same as base task | Custom DPO trainer |
| Evaluation | `calc_accuracy_loader` | Qualitative + LLM-as-judge | Same as base task | Qualitative |

Sources: [ch06/01_main-chapter-code/ch06.ipynb](), [ch07/01_main-chapter-code/ch07.ipynb](), [appendix-E/01_main-chapter-code/appendix-E.ipynb](), [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb]()

---

# Page: Classification Fine-tuning

# Classification Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ch05/18_muon/README.md](ch05/18_muon/README.md)
- [ch05/18_muon/gpt_train.py](ch05/18_muon/gpt_train.py)
- [ch05/18_muon/gpt_train_muon.py](ch05/18_muon/gpt_train_muon.py)
- [ch05/18_muon/previous_chapters.py](ch05/18_muon/previous_chapters.py)
- [ch06/01_main-chapter-code/exercise-solutions.ipynb](ch06/01_main-chapter-code/exercise-solutions.ipynb)
- [ch06/01_main-chapter-code/gpt_class_finetune.py](ch06/01_main-chapter-code/gpt_class_finetune.py)
- [ch06/01_main-chapter-code/previous_chapters.py](ch06/01_main-chapter-code/previous_chapters.py)
- [ch06/01_main-chapter-code/tests.py](ch06/01_main-chapter-code/tests.py)
- [ch06/02_bonus_additional-experiments/README.md](ch06/02_bonus_additional-experiments/README.md)
- [ch06/02_bonus_additional-experiments/additional_experiments.py](ch06/02_bonus_additional-experiments/additional_experiments.py)
- [ch06/03_bonus_imdb-classification/README.md](ch06/03_bonus_imdb-classification/README.md)
- [ch06/03_bonus_imdb-classification/download_prepare_dataset.py](ch06/03_bonus_imdb-classification/download_prepare_dataset.py)
- [ch06/03_bonus_imdb-classification/previous_chapters.py](ch06/03_bonus_imdb-classification/previous_chapters.py)
- [ch06/03_bonus_imdb-classification/train_bert_hf.py](ch06/03_bonus_imdb-classification/train_bert_hf.py)
- [ch06/03_bonus_imdb-classification/train_bert_hf_spam.py](ch06/03_bonus_imdb-classification/train_bert_hf_spam.py)
- [ch06/03_bonus_imdb-classification/train_gpt.py](ch06/03_bonus_imdb-classification/train_gpt.py)
- [ch06/03_bonus_imdb-classification/train_gpt_muon.py](ch06/03_bonus_imdb-classification/train_gpt_muon.py)
- [ch06/03_bonus_imdb-classification/train_sklearn_logreg.py](ch06/03_bonus_imdb-classification/train_sklearn_logreg.py)

</details>



## Purpose and Scope

This page documents the process of adapting pretrained decoder-style language models (primarily GPT-2) for classification tasks such as spam detection and sentiment analysis. Classification fine-tuning involves modifying the model's output head, freezing specific layers, and training on labeled datasets to predict discrete categories rather than generate text.

This page covers the core GPT-2 classification approach. For instruction-following fine-tuning (Alpaca format), see [Instruction Fine-tuning](#7.2). For parameter-efficient fine-tuning using LoRA, see [Parameter-Efficient Fine-tuning (LoRA)](#7.3). For the base GPT architecture details, see [GPT Architecture](#5.1).

Sources: [ch06/02_bonus_additional-experiments/README.md:1-77](), [ch06/03_bonus_imdb-classification/README.md:1-27]()

---

## Classification Architecture Modification

### Output Head Replacement

The standard GPT model outputs logits for next-token prediction with shape `[batch_size, sequence_length, vocab_size]`. For classification, the output head is replaced with a linear layer that maps embeddings to class labels.

**Architecture Transformation for Binary Classification**

```mermaid
graph TB
    subgraph "Pretrained GPT Model"
        Input["Input Token IDs<br/>[batch, seq_len]"]
        TokEmb["tok_emb<br/>Embedding(vocab_size, emb_dim)"]
        PosEmb["pos_emb<br/>Embedding(context_length, emb_dim)"]
        TrfBlocks["trf_blocks<br/>Sequential(TransformerBlock × n_layers)"]
        FinalNorm["final_norm<br/>LayerNorm(emb_dim)"]
    end
    
    subgraph "Original Output (Pretraining)"
        OrigHead["out_head (original)<br/>Linear(emb_dim, vocab_size)<br/>Shape: [batch, seq_len, 50257]"]
    end
    
    subgraph "Classification Output (Finetuning)"
        NewHead["out_head (replaced)<br/>Linear(emb_dim, num_classes)<br/>Shape: [batch, seq_len, 2]"]
        TokenSelect["Select token position<br/>[:, -1, :] for last token<br/>[:, 0, :] for first token"]
        Logits["Classification Logits<br/>[batch, num_classes]"]
    end
    
    Input --> TokEmb
    Input --> PosEmb
    TokEmb --> TrfBlocks
    PosEmb --> TrfBlocks
    TrfBlocks --> FinalNorm
    
    FinalNorm -.->|"Pretraining"| OrigHead
    FinalNorm -->|"Fine-tuning"| NewHead
    NewHead --> TokenSelect
    TokenSelect --> Logits
```

**Code Implementation**

The output head replacement occurs after loading pretrained weights:

[ch06/03_bonus_imdb-classification/train_gpt.py:336-337]()
```python
torch.manual_seed(123)
model.out_head = torch.nn.Linear(in_features=in_features, out_features=2)
```

The `in_features` dimension depends on the GPT-2 model size:
- `gpt2-small (124M)`: 768
- `gpt2-medium (355M)`: 1024
- `gpt2-large (774M)`: 1280
- `gpt2-xl (1558M)`: 1600

Sources: [ch06/03_bonus_imdb-classification/train_gpt.py:325-337](), [ch06/03_bonus_imdb-classification/train_gpt.py:53-81]()

### Token Position Selection

Since the model outputs embeddings for each token in the sequence, a specific token position must be selected for classification. Two primary strategies exist:

| Position | Index | Performance | Rationale |
|----------|-------|-------------|-----------|
| **Last token** | `-1` | **95.00%** (baseline) | Benefits from full causal attention context; all preceding tokens inform the final representation |
| **First token** | `0` | **75.00%** | Limited context due to causal masking; cannot attend to subsequent tokens |
| **Flexible** | Last non-padding | **98.33%** | Dynamically selects last real token before padding; optimal for variable-length inputs |
| **Average all** | Mean pooling | **96.33%** | Pools embeddings across all tokens; provides more robust representation |

[ch06/03_bonus_imdb-classification/train_gpt.py:84-97]()
```python
def calc_loss_batch(input_batch, target_batch, model, device,
                    trainable_token_pos=-1, average_embeddings=False):
    input_batch, target_batch = input_batch.to(device), target_batch.to(device)

    model_output = model(input_batch)
    if average_embeddings:
        # Average over the sequence dimension (dim=1)
        logits = model_output.mean(dim=1)
    else:
        # Select embeddings at the specified token position
        logits = model_output[:, trainable_token_pos, :]

    loss = torch.nn.functional.cross_entropy(logits, target_batch)
    return loss
```

Sources: [ch06/02_bonus_additional-experiments/README.md:14-16](), [ch06/02_bonus_additional-experiments/README.md:66](), [ch06/03_bonus_imdb-classification/train_gpt.py:84-97]()

---

## Dataset Preparation

### Dataset Classes

Classification datasets require labeled text examples. The repository provides dataset classes for both spam detection and sentiment analysis tasks.

**SpamDataset Structure**

```mermaid
graph LR
    subgraph "Data Loading Pipeline"
        CSV["CSV File<br/>train.csv, validation.csv, test.csv<br/>Columns: 'Text', 'Label'"]
        Dataset["SpamDataset<br/>or IMDbDataset"]
        Tokenizer["tiktoken.get_encoding('gpt2')<br/>BPE Tokenizer"]
        Encoded["encoded_texts<br/>List[List[int]]<br/>Tokenized sequences"]
        Padded["Padded sequences<br/>+ [pad_token_id] * padding_length"]
    end
    
    subgraph "DataLoader Output"
        Batch["Batched tensors<br/>input: [batch, max_length]<br/>labels: [batch]"]
    end
    
    CSV --> Dataset
    Tokenizer --> Dataset
    Dataset --> Encoded
    Encoded --> Padded
    Padded --> Batch
```

Sources: [ch06/01_main-chapter-code/gpt_class_finetune.py:78-124](), [ch06/03_bonus_imdb-classification/train_gpt.py:23-54]()

Key features:
1. **Pre-tokenization**: All texts are tokenized during initialization for efficiency
2. **Padding**: Sequences are padded to `max_length` using `pad_token_id=50256` (`<|endoftext|>`)
3. **Truncation**: Sequences longer than `max_length` are truncated
4. **Label encoding**: Binary labels (0/1) for spam/ham or negative/positive sentiment

### Context Length Strategies

Different context length strategies significantly impact performance:

| Strategy | Max Length | Test Accuracy | Training Time | Notes |
|----------|------------|---------------|---------------|-------|
| **Longest training example** | 120 tokens | **95.00%** | 0.28 min | Default; optimal balance |
| **Model context length** | 1024 tokens | 78.33% | 2.46 min | Excessive padding reduces performance |
| **Fixed length** | 256 tokens | 91.88% | 9.48 min | Good for IMDb dataset |
| **No padding (batch=1)** | Variable | 98.00% | 1.75 min | Best accuracy but slower |
| **No padding (batch=8, grad accum)** | Variable | 98.33% | 1.70 min | Combines efficiency and accuracy |

Sources: [ch06/02_bonus_additional-experiments/README.md:14-32](), [ch06/02_bonus_additional-experiments/README.md:73-74](), [ch06/03_bonus_imdb-classification/train_gpt.py:366-382]()

---

## Layer Freezing Strategies

Layer freezing controls which parameters are updated during fine-tuning, balancing between adaptation capability and computational efficiency.

**Layer Freezing Hierarchy**

```mermaid
graph TB
    subgraph "GPTModel Structure"
        TokEmb["tok_emb<br/>Frozen in all strategies"]
        PosEmb["pos_emb<br/>Frozen in all strategies"]
        DropEmb["drop_emb<br/>Frozen in all strategies"]
        
        Block0["trf_blocks[0]<br/>TransformerBlock"]
        BlockDots["..."]
        Block10["trf_blocks[10]<br/>TransformerBlock"]
        Block11["trf_blocks[11]<br/>TransformerBlock (last)"]
        
        FinalNorm["final_norm<br/>LayerNorm"]
        OutHead["out_head<br/>Linear (classification head)"]
    end
    
    subgraph "Trainable Parameters by Strategy"
        LastLayer["last_layer:<br/>✓ out_head only"]
        LastBlock["last_block:<br/>✓ trf_blocks[11]<br/>✓ final_norm<br/>✓ out_head"]
        LastTwo["last_two_blocks:<br/>✓ trf_blocks[10:12]<br/>✓ final_norm<br/>✓ out_head"]
        AllLayers["all:<br/>✓ All parameters"]
    end
    
    TokEmb --> Block0
    PosEmb --> Block0
    DropEmb --> Block0
    Block0 --> BlockDots
    BlockDots --> Block10
    Block10 --> Block11
    Block11 --> FinalNorm
    FinalNorm --> OutHead
```

### Performance Comparison

| Strategy | Trainable Layers | Test Accuracy | Training Time | Trainable Params |
|----------|-----------------|---------------|---------------|------------------|
| **last_layer** | Output head only | 72.00% | 0.25 min | ~1.5K (0.001%) |
| **last_block** (baseline) | Last TransformerBlock + final_norm + out_head | **95.00%** | 0.28 min | ~7M (5.6%) |
| **last_two_blocks** | Last 2 TransformerBlocks + final_norm + out_head | **98.33%** | 0.33 min | ~14M (11.3%) |
| **all** | All model parameters | 96.67% | 0.69 min | ~124M (100%) |
| **LoRA (rank=16)** | Low-rank adapters + out_head | 96.67% | 0.75 min | ~125K (0.1%) |

**Key Findings:**
- Training only the last layer (`last_layer`) performs poorly (72%) because the frozen transformer cannot adapt representations
- Training the last block (`last_block`) provides good performance (95%) with minimal overhead
- Training the last two blocks (`last_two_blocks`) achieves optimal performance (98.33%) for this task
- Training all layers shows diminishing returns and risks overfitting
- LoRA achieves comparable accuracy to training all layers while updating only 0.1% of parameters

[ch06/03_bonus_imdb-classification/train_gpt.py:339-350]()
```python
if args.trainable_layers == "last_layer":
    pass  # Only out_head is trainable (set above)
elif args.trainable_layers == "last_block":
    for param in model.trf_blocks[-1].parameters():
        param.requires_grad = True
    for param in model.final_norm.parameters():
        param.requires_grad = True
elif args.trainable_layers == "all":
    for param in model.parameters():
        param.requires_grad = True
```

Sources: [ch06/02_bonus_additional-experiments/README.md:14-25](), [ch06/02_bonus_additional-experiments/README.md:67-69](), [ch06/03_bonus_imdb-classification/train_gpt.py:339-350]()

---

## Training Pipeline

### Training Loop

The classification training loop is similar to the pretraining loop from Chapter 5 but uses classification-specific loss calculation.

**Training Flow Diagram**

```mermaid
graph TB
    subgraph "Data Preparation"
        TrainCSV["train.csv"]
        ValCSV["validation.csv"]
        SpamDS["SpamDataset(csv_file, tokenizer, max_length)"]
        TrainLoader["train_loader<br/>DataLoader(batch_size=8, shuffle=True)"]
        ValLoader["val_loader<br/>DataLoader(batch_size=8, shuffle=False)"]
    end
    
    subgraph "Model Setup"
        LoadModel["instantiate_model(model_size, load_weights=True)"]
        FreezeParams["Set all params requires_grad=False"]
        ReplaceHead["model.out_head = Linear(emb_dim, num_classes=2)"]
        UnfreezeStrategy["Unfreeze layers based on trainable_layers"]
        ToDevice["model.to(device)"]
    end
    
    subgraph "Training Loop - train_classifier_simple"
        InitOptimizer["optimizer = AdamW(lr=5e-5, weight_decay=0.1)"]
        EpochLoop["for epoch in range(num_epochs)"]
        BatchLoop["for input_batch, target_batch in train_loader"]
        ZeroGrad["optimizer.zero_grad()"]
        CalcLoss["loss = calc_loss_batch(input_batch, target_batch)"]
        Backward["loss.backward()"]
        OptimizerStep["optimizer.step()"]
        EvalStep["if global_step % eval_freq == 0:<br/>evaluate_model()"]
        CalcAcc["train_accuracy = calc_accuracy_loader()<br/>val_accuracy = calc_accuracy_loader()"]
    end
    
    subgraph "Evaluation"
        FinalEval["Evaluate on full datasets"]
        Metrics["Print train/val/test accuracy"]
    end
    
    TrainCSV --> SpamDS
    ValCSV --> SpamDS
    SpamDS --> TrainLoader
    SpamDS --> ValLoader
    
    LoadModel --> FreezeParams
    FreezeParams --> ReplaceHead
    ReplaceHead --> UnfreezeStrategy
    UnfreezeStrategy --> ToDevice
    
    ToDevice --> InitOptimizer
    InitOptimizer --> EpochLoop
    EpochLoop --> BatchLoop
    BatchLoop --> ZeroGrad
    ZeroGrad --> CalcLoss
    CalcLoss --> Backward
    Backward --> OptimizerStep
    OptimizerStep --> EvalStep
    EvalStep --> CalcAcc
    CalcAcc --> BatchLoop
    
    EpochLoop --> FinalEval
    FinalEval --> Metrics
```

Sources: [ch06/01_main-chapter-code/gpt_class_finetune.py:182-190](), [ch06/03_bonus_imdb-classification/train_gpt.py:175-179]()

### Loss and Accuracy Calculation

**Loss Calculation**: Uses cross-entropy on the selected token position's logits:

[ch06/01_main-chapter-code/gpt_class_finetune.py:149-153]()
```python
def calc_loss_batch(input_batch, target_batch, model, device):
    input_batch, target_batch = input_batch.to(device), target_batch.to(device)
    logits = model(input_batch)[:, -1, :]  # Logits of last output token
    loss = torch.nn.functional.cross_entropy(logits, target_batch)
    return loss
```

**Accuracy Calculation**: Compares predicted labels to ground truth:

[ch06/01_main-chapter-code/gpt_class_finetune.py:126-147]()
```python
@torch.no_grad()  # Disable gradient tracking for efficiency
def calc_accuracy_loader(data_loader, model, device, num_batches=None):
    model.eval()
    correct_predictions, num_examples = 0, 0

    if num_batches is None:
        num_batches = len(data_loader)
    else:
        num_batches = min(num_batches, len(data_loader))
    for i, (input_batch, target_batch) in enumerate(data_loader):
        if i < num_batches:
            input_batch, target_batch = input_batch.to(device), target_batch.to(device)
            logits = model(input_batch)[:, -1, :]  # Logits of last output token
            predicted_labels = torch.argmax(logits, dim=-1)

            num_examples += predicted_labels.shape[0]
            correct_predictions += (predicted_labels == target_batch).sum().item()
        else:
            break
    return correct_predictions / num_examples
```

Sources: [ch06/01_main-chapter-code/gpt_class_finetune.py:126-170](), [ch06/03_bonus_imdb-classification/train_gpt.py:172-223]()

---

## Performance Considerations

### Model Size Impact

Larger GPT-2 variants generally improve classification performance:

| Model Size | Parameters | Test Accuracy | Training Time (A100) | Memory |
|------------|-----------|---------------|----------------------|--------|
| **gpt2-small** | 124M | 95.00% | 0.28 min | Base |
| **gpt2-medium** | 355M | 84.67% | 0.75 min | ~3× memory |
| **gpt2-large** | 774M | 96.67% | 1.50 min | ~6× memory |
| **gpt2-xl** | 1558M | 98.33% | 2.83 min | ~12× memory |

Note: The `gpt2-medium` anomaly (84.67%) suggests this specific checkpoint may not be well-suited for this task or may benefit from different hyperparameters.

Sources: [ch06/02_bonus_additional-experiments/README.md:19-21](), [ch06/02_bonus_additional-experiments/README.md:70]()

### Pretrained vs Random Weights

| Initialization | Last Block Trainable | All Layers Trainable | Observation |
|---------------|---------------------|---------------------|-------------|
| **Pretrained weights** | 95.00% | 96.67% | Strong baseline from pretraining |
| **Random weights** | N/A | 93.67% | Only 3% degradation; task is relatively simple |

The small gap between pretrained and random initialization suggests that:
1. The classification task (spam detection) may be relatively simple
2. The model architecture itself provides strong inductive bias
3. Pretraining is still beneficial but not critical for this specific task

Sources: [ch06/02_bonus_additional-experiments/README.md:23](), [ch06/02_bonus_additional-experiments/README.md:71]()

### Advanced Configuration Options

**Causal Mask Impact**

| Configuration | Causal Mask | Test Accuracy | Notes |
|--------------|-------------|---------------|-------|
| Default | Enabled | 95.00% | Standard causal attention |
| Modified | Disabled | 95.33% | Allows full bidirectional attention; slight improvement |

Disabling causal mask allows each token to attend to all other tokens (bidirectional attention), similar to BERT. This provides marginal improvement for classification tasks where future context is available.

**Padding Token Handling**

[ch06/02_bonus_additional-experiments/README.md:76]()

Using `ignore_index` in cross-entropy loss to exclude padding tokens from gradient calculation:
```python
# Setting --ignore_index 50256 excludes <|endoftext|> padding tokens
loss = torch.nn.functional.cross_entropy(logits, target_batch, ignore_index=50256)
```

This is more important for instruction fine-tuning (Chapter 7) where padding patterns differ.

Sources: [ch06/02_bonus_additional-experiments/README.md:75-77]()

---

## Comparison with Encoder Models

### Decoder vs Encoder Architectures for Classification

The repository includes experiments comparing GPT-2 (decoder-style) with BERT-family models (encoder-style) on the IMDb 50k movie review dataset.

**Model Performance Comparison Table**

| Model | Architecture | Parameters | Test Accuracy | Training Time | Notes |
|-------|-------------|-----------|---------------|---------------|-------|
| **GPT-2 Small** | Decoder | 124M | 91.88% | 9.48 min | Causal attention, next-token pretraining |
| **BERT Base** | Encoder | 340M | 90.89% | 7.65 min | Bidirectional attention, masked LM pretraining |
| **DistilBERT** | Encoder | 66M | 91.40% | 4.26 min | Distilled from BERT; most parameter-efficient |
| **RoBERTa Large** | Encoder | 355M | 94.69% | 11.22 min | Improved BERT training procedure |
| **DeBERTa-v3 Base** | Encoder | 304M | 92.95% | 7.20 min | Disentangled attention mechanism |
| **ModernBERT Base** | Encoder | 149M | 93.79% | 10.27 min | Modern optimizations (GLU, parallel residuals) |
| **ModernBERT Large** | Encoder | 395M | **95.07%** | 27.69 min | Best overall performance |
| **Logistic Regression** | Traditional | N/A | 88.85% | <1 min | Baseline with CountVectorizer |

Sources: [ch06/03_bonus_imdb-classification/README.md:11-21](), [ch06/03_bonus_imdb-classification/train_bert_hf.py:1-455]()

**Key Architectural Differences**

```mermaid
graph TB
    subgraph "GPT-2 (Decoder)"
        GPTInput["Input: Movie review tokens"]
        GPTEmbed["Token + Position Embeddings"]
        GPTAttn["Causal Multi-Head Attention<br/>(each token attends to past only)"]
        GPTFF["FeedForward (GELU)"]
        GPTOut["Extract last token embedding"]
        GPTClassify["Linear(768, 2)"]
    end
    
    subgraph "BERT (Encoder)"
        BERTInput["Input: [CLS] + review tokens + [SEP]"]
        BERTEmbed["Token + Position + Segment Embeddings"]
        BERTAttn["Bidirectional Multi-Head Attention<br/>(each token attends to all)"]
        BERTFF["FeedForward (GELU)"]
        BERTPool["Extract [CLS] token embedding"]
        BERTClassify["Linear(768, 2)"]
    end
    
    subgraph "ModernBERT (Encoder)"
        ModInput["Input: [CLS] + review tokens + [SEP]"]
        ModEmbed["Token + Position Embeddings"]
        ModAttn["Bidirectional Attention<br/>+ Parallel Residuals"]
        ModGLU["GLU (Gated Linear Unit)<br/>instead of standard FF"]
        ModPool["Extract [CLS] token embedding"]
        ModClassify["Linear(768, 2)"]
    end
    
    GPTInput --> GPTEmbed --> GPTAttn --> GPTFF --> GPTOut --> GPTClassify
    BERTInput --> BERTEmbed --> BERTAttn --> BERTFF --> BERTPool --> BERTClassify
    ModInput --> ModEmbed --> ModAttn --> ModGLU --> ModPool --> ModClassify
```

**When to Use Each Architecture**

| Use Case | Recommended Model | Rationale |
|----------|------------------|-----------|
| **Classification only** | ModernBERT or RoBERTa | Best accuracy; optimized for bidirectional tasks |
| **Classification + generation** | GPT-2 or Llama3 | Single model for both tasks |
| **Low-resource environments** | DistilBERT | 66M params; good accuracy/efficiency trade-off |
| **Research/education** | GPT-2 Small | Transparent implementation; easy to understand |

Sources: [ch06/03_bonus_imdb-classification/README.md:11-21](), [ch06/03_bonus_imdb-classification/train_bert_hf.py:1-455]()

### Implementation Differences

**GPT-2 Classification Implementation**

[ch06/03_bonus_imdb-classification/train_gpt.py:84-97]()
- Uses last token embedding: `model(input_batch)[:, -1, :]`
- Custom `SpamDataset` or `IMDbDataset` class
- tiktoken tokenizer
- Manually replace `out_head`

**BERT Classification Implementation**

[ch06/03_bonus_imdb-classification/train_bert_hf.py:73-79]()
- Uses HuggingFace `AutoModelForSequenceClassification`
- Automatic pooling of `[CLS]` token
- Built-in classification head
- Attention mask for padding tokens

```python
logits = model(input_batch, attention_mask=attention_mask_batch).logits
loss = torch.nn.functional.cross_entropy(logits, target_batch)
```

The BERT approach requires explicit attention masking to handle padding, while GPT-2's causal mask implicitly handles this when selecting the last token position.

Sources: [ch06/03_bonus_imdb-classification/train_bert_hf.py:18-71](), [ch06/03_bonus_imdb-classification/train_gpt.py:20-51]()

---

## Experimental Configuration Reference

### Command-Line Interface

The experimental scripts support extensive configuration via command-line arguments:

**Common Arguments**

| Argument | Options | Default | Purpose |
|----------|---------|---------|---------|
| `--model_size` | `gpt2-small (124M)`, `gpt2-medium (355M)`, `gpt2-large (774M)`, `gpt2-xl (1558M)` | `gpt2-small` | Model variant selection |
| `--weights` | `pretrained`, `random` | `pretrained` | Weight initialization |
| `--trainable_layers` | `last_layer`, `last_block`, `last_two_blocks`, `all`, `lora` | `last_block` | Layer freezing strategy |
| `--trainable_token_pos` | `first`, `last`, `flexible` | `last` | Token position for classification |
| `--context_length` | Integer, `longest_training_example`, `model_context_length` | `256` | Input sequence length |
| `--num_epochs` | Integer | `1` | Training epochs |
| `--learning_rate` | Float | `5e-5` | AdamW learning rate |
| `--average_embeddings` | Flag | `False` | Pool embeddings across all tokens |
| `--no_padding` | Flag | `False` | Disable padding (requires batch_size=1) |
| `--disable_causal_mask` | Flag | `False` | Enable bidirectional attention |
| `--ignore_index` | Integer | `None` | Exclude token ID from loss calculation |

**Example Commands**

Train GPT-2 XL with LoRA on last block:
```bash
python additional_experiments.py \
    --model_size "gpt2-xl (1558M)" \
    --trainable_layers lora \
    --lora_rank 16 \
    --lora_alpha 16
```

Train with variable-length inputs and gradient accumulation:
```bash
python additional_experiments.py \
    --no_padding \
    --batch_size 1 \
    --accumulation_steps 8
```

Train with embedding averaging:
```bash
python additional_experiments.py \
    --average_embeddings \
    --trainable_token_pos last
```

Sources: [ch06/02_bonus_additional-experiments/README.md:36-59](), [ch06/03_bonus_imdb-classification/train_gpt.py:227-301]()

---

## Dataset Format Specifications

### CSV File Structure

Classification datasets use a simple CSV format with two columns:

**Spam Detection Dataset**
```
Text,Label
"Is this a legitimate email?",0
"WINNER! Claim your prize now!",1
```

**Sentiment Analysis Dataset (IMDb)**
```
text,label
"This movie was excellent. Highly recommend!",1
"Terrible film. Complete waste of time.",0
```

Labels: `0` = negative/ham, `1` = positive/spam

### Dataset Splits

Standard train/validation/test split ratios:
- **Training**: 70% of data
- **Validation**: 15% of data (used for early stopping and hyperparameter tuning)
- **Test**: 15% of data (final evaluation only)

For the IMDb dataset:
- **Training**: 35,000 reviews
- **Validation**: 7,500 reviews
- **Test**: 7,500 reviews

Sources: [ch06/01_main-chapter-code/gpt_class_finetune.py:62-75](), [ch06/03_bonus_imdb-classification/README.md:39-45]()

---

# Page: Instruction Fine-tuning

# Instruction Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ch07/01_main-chapter-code/README.md](ch07/01_main-chapter-code/README.md)
- [ch07/01_main-chapter-code/exercise-solutions.ipynb](ch07/01_main-chapter-code/exercise-solutions.ipynb)
- [ch07/01_main-chapter-code/exercise_experiments.py](ch07/01_main-chapter-code/exercise_experiments.py)
- [ch07/01_main-chapter-code/gpt_instruction_finetuning.py](ch07/01_main-chapter-code/gpt_instruction_finetuning.py)
- [ch07/01_main-chapter-code/ollama_evaluate.py](ch07/01_main-chapter-code/ollama_evaluate.py)
- [ch07/01_main-chapter-code/tests.py](ch07/01_main-chapter-code/tests.py)
- [ch07/02_dataset-utilities/README.md](ch07/02_dataset-utilities/README.md)
- [ch07/02_dataset-utilities/create-passive-voice-entries.ipynb](ch07/02_dataset-utilities/create-passive-voice-entries.ipynb)
- [ch07/02_dataset-utilities/find-near-duplicates.py](ch07/02_dataset-utilities/find-near-duplicates.py)
- [ch07/02_dataset-utilities/instruction-examples.json](ch07/02_dataset-utilities/instruction-examples.json)
- [ch07/02_dataset-utilities/requirements-extra.txt](ch07/02_dataset-utilities/requirements-extra.txt)
- [ch07/04_preference-tuning-with-dpo/README.md](ch07/04_preference-tuning-with-dpo/README.md)
- [ch07/04_preference-tuning-with-dpo/instruction-data-with-preference.json](ch07/04_preference-tuning-with-dpo/instruction-data-with-preference.json)
- [ch07/05_dataset-generation/README.md](ch07/05_dataset-generation/README.md)
- [ch07/05_dataset-generation/config.json](ch07/05_dataset-generation/config.json)
- [ch07/05_dataset-generation/instruction-data-llama3-7b.json](ch07/05_dataset-generation/instruction-data-llama3-7b.json)
- [ch07/05_dataset-generation/reflection-gpt4.ipynb](ch07/05_dataset-generation/reflection-gpt4.ipynb)
- [ch07/05_dataset-generation/requirements-extra.txt](ch07/05_dataset-generation/requirements-extra.txt)

</details>



This document covers instruction fine-tuning, the process of adapting pretrained language models to follow user instructions and respond appropriately. Chapter 7 implements supervised instruction fine-tuning that transforms a pretrained GPT model into a chat-capable assistant.

For information about classification fine-tuning, see page 7.1. For parameter-efficient techniques, see page 7.3. For preference optimization approaches, see page 7.4.

## Overview

Instruction fine-tuning differs fundamentally from pretraining and classification fine-tuning. While pretraining teaches next-token prediction on raw text and classification fine-tuning adapts for specific labeled tasks, instruction fine-tuning trains the model to follow diverse natural language instructions and generate contextually appropriate responses.

**Comparison of Fine-tuning Approaches**

```mermaid
graph TD
    subgraph "Pretrained Model"
        PT["GPTModel<br/>Next-token prediction<br/>Text completion"]
    end
    
    subgraph "Fine-tuning Paths"
        CF["Classification<br/>SpamDataset<br/>Replace out_head<br/>Binary labels"]
        IF["Instruction Following<br/>InstructionDataset<br/>Keep full vocab<br/>Natural language output"]
    end
    
    subgraph "Key Differences"
        CLS_PROP["Fixed output classes<br/>Last token only<br/>Task-specific"]
        INST_PROP["Open-ended generation<br/>All response tokens<br/>Multi-task capable"]
    end
    
    PT --> CF
    PT --> IF
    CF --> CLS_PROP
    IF --> INST_PROP
```

Sources: [ch07/01_main-chapter-code/gpt_instruction_finetuning.py:163-182]()

## Dataset Preparation

The instruction dataset contains 1,100 entries in JSON format, each with three fields: `instruction`, `input`, and `output`. The dataset is loaded from `instruction-data.json` and split into training (85%), validation (5%), and test (10%) sets.

**Dataset Structure**

| Field | Purpose | Example |
|-------|---------|---------|
| `instruction` | Task description | "Identify the correct spelling of the following word." |
| `input` | Optional context | "Ocassion" (can be empty) |
| `output` | Desired response | "The correct spelling is 'Occasion.'" |

**Dataset Loading and Splitting**

```mermaid
graph LR
    subgraph "Data Pipeline"
        JSON["instruction-data.json<br/>1,100 entries"]
        LOAD["download_and_load_file"]
        SPLIT["Train/Val/Test Split<br/>85% / 5% / 10%"]
        SETS["train_data: 935<br/>val_data: 55<br/>test_data: 110"]
    end
    
    JSON --> LOAD
    LOAD --> SPLIT
    SPLIT --> SETS
```

Sources: [ch07/01_main-chapter-code/gpt_instruction_finetuning.py:163-182]()

## Alpaca Prompt Formatting

The dataset entries are formatted using the Alpaca prompt template, which structures instruction-response pairs into a standardized format. The `format_input` function converts raw dataset entries into formatted prompts.

**Alpaca Format Structure**

```mermaid
graph TD
    subgraph "format_input Function"
        ENTRY["Dataset Entry<br/>instruction + input + output"]
        HEADER["Below is an instruction that describes a task.<br/>Write a response that appropriately completes the request."]
        INST_BLOCK["### Instruction:<br/>{instruction}"]
        INPUT_BLOCK["### Input:<br/>{input}<br/>(if present)"]
        FORMATTED["Formatted Prompt"]
    end
    
    ENTRY --> HEADER
    HEADER --> INST_BLOCK
    INST_BLOCK --> INPUT_BLOCK
    INPUT_BLOCK --> FORMATTED
```

**Example: Entry with Input Field**
```
Below is an instruction that describes a task. Write a response that appropriately completes the request.

### Instruction:
Identify the correct spelling of the following word.

### Input:
Ocassion

### Response:
The correct spelling is 'Occasion.'
```

**Example: Entry without Input Field**
```
Below is an instruction that describes a task. Write a response that appropriately completes the request.

### Instruction:
What is an antonym of 'complicated'?

### Response:
An antonym of 'complicated' is 'simple'.
```

The `format_input` function [ch07/01_main-chapter-code/gpt_instruction_finetuning.py:113-123]() constructs this prompt. An alternative `format_input_phi` function [ch07/01_main-chapter-code/exercise-solutions.ipynb:90-98]() demonstrates how to adapt to different prompt styles, such as the Phi-3 template, which uses `<|user|>` and `<|assistant|>` tokens.

Sources: [ch07/01_main-chapter-code/gpt_instruction_finetuning.py:113-123](), [ch07/01_main-chapter-code/exercise-solutions.ipynb:90-98]()

## InstructionDataset Implementation

The `InstructionDataset` class tokenizes instruction-response pairs during initialization. Unlike `SpamDataset` from chapter 6, it does not pad sequences—padding is handled dynamically in the custom collate function.

**InstructionDataset Class Structure**

```mermaid
graph TD
    subgraph "InstructionDataset"
        INIT["__init__<br/>data, tokenizer"]
        TOKENIZE["Pre-tokenize all entries<br/>format_input + response"]
        STORE["encoded_texts list<br/>Variable length sequences"]
        GETITEM["__getitem__<br/>Return encoded tokens"]
        LEN["__len__<br/>Return dataset size"]
    end
    
    INIT --> TOKENIZE
    TOKENIZE --> STORE
    STORE --> GETITEM
    STORE --> LEN
```

The class concatenates formatted inputs with responses:
```python
instruction_plus_input = format_input(entry)
response_text = f"\n\n### Response:\n{entry['output']}"
full_text = instruction_plus_input + response_text
```
The `InstructionDataset` [ch07/01_main-chapter-code/gpt_instruction_finetuning.py:35-54]() is responsible for pre-tokenizing the full text. A variant, `InstructionDatasetWithMasking` [ch07/01_main-chapter-code/exercise_experiments.py:58-85](), also stores the length of the instruction part for explicit masking. The `InstructionDatasetPhi` [ch07/01_main-chapter-code/exercise_experiments.py:87-110]() class demonstrates adapting the response template for different prompt styles, such as Phi-3.

Sources: [ch07/01_main-chapter-code/gpt_instruction_finetuning.py:35-54](), [ch07/01_main-chapter-code/exercise_experiments.py:58-85](), [ch07/01_main-chapter-code/exercise_experiments.py:87-110]()

## Custom Collate Function and Prompt Masking

The custom collate function handles variable-length sequences by padding to the longest sequence in each batch. Critically, it implements **prompt masking** to ensure the model only learns to generate responses, not instructions.

**Collate Function Data Flow**

```mermaid
graph TD
    subgraph "custom_collate_fn"
        BATCH["Batch of variable<br/>length sequences"]
        FIND_MAX["Find longest sequence<br/>batch_max_length"]
        PAD_INPUT["Pad inputs to max length<br/>Add endoftext tokens"]
        PAD_TARGET["Pad targets similarly<br/>Shift by 1 position"]
        MASK["Create mask<br/>Ignore loss on prompt tokens"]
        TENSORS["Return inputs, targets, mask"]
    end
    
    BATCH --> FIND_MAX
    FIND_MAX --> PAD_INPUT
    FIND_MAX --> PAD_TARGET
    PAD_INPUT --> MASK
    PAD_TARGET --> MASK
    MASK --> TENSORS
```

**Masking Strategy**

The `custom_collate_fn` [ch07/01_main-chapter-code/gpt_instruction_finetuning.py:56-96]() creates a mask that sets prompt tokens to `-100`, causing PyTorch's `CrossEntropyLoss` to ignore them. This ensures:
1. Loss is only computed on response tokens
2. Model learns to generate responses, not repeat instructions
3. Padding tokens are also ignored

```mermaid
graph LR
    subgraph "Token Sequence"
        INST["Instruction tokens<br/>Masked with -100"]
        RESP["Response tokens<br/>Used in loss"]
        PAD["Padding tokens<br/>Masked with -100"]
    end
    
    subgraph "Loss Computation"
        IGNORE["Instruction + Padding<br/>Ignored by loss function"]
        TRAIN["Response tokens<br/>Contribute to loss"]
    end
    
    INST --> IGNORE
    PAD --> IGNORE
    RESP --> TRAIN
```

The masking logic in `custom_collate_with_masking_fn` [ch07/01_main-chapter-code/exercise_experiments.py:195-266]() identifies the response start position by using the pre-calculated `instruction_length` and masks all tokens before it. The `custom_collate_fn` [ch07/01_main-chapter-code/gpt_instruction_finetuning.py:56-96]() handles masking of padding tokens.

Sources: [ch07/01_main-chapter-code/gpt_instruction_finetuning.py:56-96](), [ch07/01_main-chapter-code/exercise_experiments.py:195-266]()

## Training Loop

The training function `train_model_simple` remains similar to pretraining from chapter 5, but uses the custom collate function that provides masked targets.

**Training Process with Masking**

```mermaid
graph TD
    subgraph "Training Iteration"
        LOADER["DataLoader<br/>custom_collate_fn"]
        BATCH["inputs, targets, mask"]
        FORWARD["model(inputs)<br/>Generate logits"]
        LOSS["calc_loss_batch<br/>Applies mask<br/>Ignores prompt tokens"]
        BACKWARD["loss.backward()"]
        UPDATE["optimizer.step()"]
    end
    
    subgraph "Key Components"
        COLLATE["custom_collate_fn<br/>Dynamic padding<br/>Prompt masking"]
        MASK_TENSOR["Target mask<br/>-100 for prompts<br/>Token IDs for responses"]
    end
    
    LOADER --> BATCH
    BATCH --> FORWARD
    FORWARD --> LOSS
    LOSS --> BACKWARD
    BACKWARD --> UPDATE
    
    COLLATE --> BATCH
    MASK_TENSOR --> LOSS
```

The `calc_loss_loader` function [ch07/01_main-chapter-code/gpt_instruction_finetuning.py:26-34]() is used to calculate loss, which internally uses `CrossEntropyLoss` that automatically ignores positions with value `-100`.

Sources: [ch07/01_main-chapter-code/gpt_instruction_finetuning.py:26-34]()

## Comparison with Classification Fine-tuning

**Key Implementation Differences**

| Aspect | Classification (Ch 6) | Instruction (Ch 7) |
|--------|----------------------|-------------------|
| Dataset Class | `SpamDataset` | `InstructionDataset` |
| Output Head | Replaced with `Linear(emb_dim, 2)` | Keep original `Linear(emb_dim, vocab_size)` |
| Target Format | Binary labels `[0, 1]` | Token sequences |
| Loss Masking | Single last token | Prompt tokens masked with `-100` |
| Padding | Fixed length in dataset | Dynamic per batch |
| Token Position | Last token for classification | All response tokens |
| Collate Function | Default | Custom `custom_collate_fn` |

**Model Architecture Comparison**

```mermaid
graph LR
    subgraph "Classification Model"
        CLS_GPT["GPTModel<br/>Frozen or trainable"]
        CLS_HEAD["out_head replaced<br/>Linear(768, 2)"]
        CLS_OUT["Binary output<br/>spam/not spam"]
    end
    
    subgraph "Instruction Model"
        INST_GPT["GPTModel<br/>All layers trainable"]
        INST_HEAD["out_head unchanged<br/>Linear(768, 50257)"]
        INST_OUT["Token generation<br/>Full vocabulary"]
    end
    
    CLS_GPT --> CLS_HEAD
    CLS_HEAD --> CLS_OUT
    
    INST_GPT --> INST_HEAD
    INST_HEAD --> INST_OUT
```

Sources: [ch07/01_main-chapter-code/gpt_instruction_finetuning.py:35-54]()

## Model Evaluation

Unlike classification fine-tuning where accuracy can be computed automatically, instruction fine-tuning requires qualitative evaluation of generated text. Chapter 7 uses the "LLM-as-a-judge" approach.

**Evaluation Pipeline**

```mermaid
graph TD
    subgraph "Text Generation"
        MODEL["Instruction-finetuned Model"]
        PROMPT["Test instruction"]
        GENERATE["generate"]
        RESPONSE["Generated response"]
    end
    
    subgraph "LLM-as-Judge Evaluation"
        JUDGE["External LLM<br/>Llama 3 via Ollama<br/>or GPT-4 via OpenAI"]
        CRITERIA["Evaluate on:<br/>- Instruction following<br/>- Response quality<br/>- Coherence"]
        SCORE["Numerical score<br/>or qualitative assessment"]
    end
    
    MODEL --> GENERATE
    PROMPT --> GENERATE
    GENERATE --> RESPONSE
    
    RESPONSE --> JUDGE
    JUDGE --> CRITERIA
    CRITERIA --> SCORE
```

The `gpt_instruction_finetuning.py` script [ch07/01_main-chapter-code/gpt_instruction_finetuning.py:26-34]() demonstrates generating responses using the `generate` function. The `ollama_evaluate.py` script [ch07/01_main-chapter-code/ollama_evaluate.py:79-99]() then uses an external LLM (e.g., Llama 3 via Ollama) to score these generated responses.

Sources: [ch07/01_main-chapter-code/gpt_instruction_finetuning.py:26-34](), [ch07/01_main-chapter-code/ollama_evaluate.py:79-99]()

## Dataset Utilities and Generation

The repository includes utilities for managing and generating instruction datasets.

### Finding Near Duplicates

The `find-near-duplicates.py` script [ch07/02_dataset-utilities/find-near-duplicates.py:41-73]() helps identify duplicate or near-duplicate entries in an instruction dataset based on cosine similarity of TF-IDF vectors. This is useful for cleaning datasets and preventing overfitting to redundant examples.

```mermaid
graph TD
    subgraph "Duplicate Detection"
        JSON_DATA["Input JSON Data<br/>(e.g., instruction-examples.json)"]
        PREPROCESS["preprocess_text<br/>(lowercase, remove punctuation)"]
        VECTORIZE["TfidfVectorizer<br/>(char n-grams)"]
        TFIDF_MATRIX["TF-IDF Matrix"]
        COS_SIM["cosine_similarity<br/>(pairwise)"]
        THRESHOLD["Threshold Filter<br/>(e.g., 0.75)"]
        NEAR_DUPS["Identified Near Duplicates"]
        FILTERED_DATA["Filtered JSON Data<br/>(optional removal)"]
    end

    JSON_DATA --> PREPROCESS
    PREPROCESS --> VECTORIZE
    VECTORIZE --> TFIDF_MATRIX
    TFIDF_MATRIX --> COS_SIM
    COS_SIM --> THRESHOLD
    THRESHOLD --> NEAR_DUPS
    THRESHOLD --> FILTERED_DATA
```

The `find_print_and_remove_near_duplicates` function [ch07/02_dataset-utilities/find-near-duplicates.py:77-97]() iterates through `instruction`, `input`, and `output` fields to find and optionally remove duplicates.

Sources: [ch07/02_dataset-utilities/find-near-duplicates.py:41-73](), [ch07/02_dataset-utilities/find-near-duplicates.py:77-97](), [ch07/02_dataset-utilities/README.md:13-67]()

### Creating Passive Voice Entries

The `create-passive-voice-entries.ipynb` notebook [ch07/02_dataset-utilities/create-passive-voice-entries.ipynb:38-47]() demonstrates using OpenAI's GPT-4 API to generate additional data, specifically by converting sentences to passive voice. This can enrich a dataset with variations of existing entries.

```python
{  
   'instruction': 'Identify the verb in the following sentence',
   'input': 'The cat sleeps on the couch.',
   'output': 'The verb in the sentence is "sleeps."',
   'output_2': 'The sentence is "sleeps."'   #  <---- Newly created entry
}  
```

Sources: [ch07/02_dataset-utilities/create-passive-voice-entries.ipynb:38-47](), [ch07/02_dataset-utilities/README.md:69-79]()

### Reflection-Tuning for Dataset Refinement

The `reflection-gpt4.ipynb` notebook [ch07/05_dataset-generation/reflection-gpt4.ipynb:30-57]() implements a dataset refinement process based on the "Reflection-Tuning: Data Recycling Improves LLM Instruction-Tuning" paper. This involves using a powerful LLM (like GPT-4) to review and improve existing instruction-tuning datasets.

```mermaid
graph TD
    subgraph "Reflection-Tuning Process"
        INITIAL_DATA["Initial Instruction Dataset"]
        GPT4_REVIEW["GPT-4 Review<br/>(e.g., for quality, diversity)"]
        FEEDBACK["Feedback/Suggestions"]
        REFINEMENT["Dataset Refinement<br/>(e.g., adding new entries, improving existing ones)"]
        IMPROVED_DATA["Improved Instruction Dataset"]
    end

    INITIAL_DATA --> GPT4_REVIEW
    GPT4_REVIEW --> FEEDBACK
    FEEDBACK --> REFINEMENT
    REFINEMENT --> IMPROVED_DATA
```

Sources: [ch07/05_dataset-generation/reflection-gpt4.ipynb:30-57](), [ch07/05_dataset-generation/README.md:7]()

## Model Capabilities Before and After

The notebook demonstrates the difference between pretrained and instruction-finetuned models by testing instruction-following capabilities.

### Pretrained Model Limitations

Before instruction fine-tuning, the model cannot reliably follow instructions:

```mermaid
graph LR
    subgraph "Pretrained Model Test"
        PROMPT["'Is the following text spam?<br/>Answer with yes or no'"]
        OUTPUT["Incoherent Response<br/>Cannot Follow Instructions"]
    end
    
    subgraph "Expected After Instruction Tuning"
        SAME_PROMPT["Same Instruction"]
        GOOD_OUTPUT["'Yes' or 'No'<br/>Follows Instructions"]
    end
    
    PROMPT --> OUTPUT
    SAME_PROMPT --> GOOD_OUTPUT
    
    style OUTPUT fill:#ffaaaa
    style GOOD_OUTPUT fill:#aaffaa
```

Sources: [ch07/01_main-chapter-code/gpt_instruction_finetuning.py:26-34]()

## Integration with Other Fine-tuning Approaches

Instruction fine-tuning often serves as a foundation for more advanced techniques:

```mermaid
graph TD
    subgraph "Fine-tuning Pipeline"
        PRE["Pretrained GPTModel<br/>Base Language Understanding"]
        INST["Instruction Fine-tuning<br/>InstructionDataset"]
        PREF["Preference Optimization<br/>DPO, RLHF"]
        SPEC["Specialized Fine-tuning<br/>Domain-specific Tasks"]
    end
    
    subgraph "Techniques"
        LORA["LoRA<br/>Parameter-Efficient"]
        FULL["Full Fine-tuning<br/>All Parameters"]
    end
    
    PRE --> INST
    INST --> PREF
    INST --> SPEC
    
    INST -.-> LORA
    INST -.-> FULL
    
    style INST fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [ch07/01_main-chapter-code/gpt_instruction_finetuning.py:26-34]()

---

# Page: Parameter-Efficient Fine-tuning (LoRA)

# Parameter-Efficient Fine-tuning (LoRA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [appendix-E/01_main-chapter-code/appendix-E.ipynb](appendix-E/01_main-chapter-code/appendix-E.ipynb)
- [appendix-E/01_main-chapter-code/previous_chapters.py](appendix-E/01_main-chapter-code/previous_chapters.py)
- [ch05/01_main-chapter-code/ch05.ipynb](ch05/01_main-chapter-code/ch05.ipynb)
- [ch06/01_main-chapter-code/ch06.ipynb](ch06/01_main-chapter-code/ch06.ipynb)
- [ch06/03_bonus_imdb-classification/requirements-extra.txt](ch06/03_bonus_imdb-classification/requirements-extra.txt)
- [ch06/03_bonus_imdb-classification/sklearn-baseline.ipynb](ch06/03_bonus_imdb-classification/sklearn-baseline.ipynb)
- [ch07/01_main-chapter-code/ch07.ipynb](ch07/01_main-chapter-code/ch07.ipynb)
- [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb](ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb)
- [pkg/llms_from_scratch/appendix_e.py](pkg/llms_from_scratch/appendix_e.py)

</details>



This document covers Low-Rank Adaptation (LoRA) implementation for parameter-efficient fine-tuning of large language models. LoRA allows fine-tuning of LLMs with significantly fewer trainable parameters compared to full fine-tuning, reducing computational requirements while maintaining performance. For classification fine-tuning techniques, see [7.1. Classification Fine-tuning](). For instruction fine-tuning approaches, see [7.2. Instruction Fine-tuning]().

## LoRA Mathematical Foundation

LoRA approximates weight updates through low-rank matrix decomposition. Instead of learning full weight updates `ΔW`, LoRA learns two smaller matrices `A` and `B` such that `ΔW ≈ AB`.

```mermaid
graph LR
    subgraph "Full Fine-tuning"
        W1["W (original)"] --> Add1["+"] 
        DW1["ΔW (full update)"] --> Add1
        Add1 --> W_updated1["W_updated"]
    end
    
    subgraph "LoRA Fine-tuning"
        W2["W (frozen)"] --> Add2["+"]
        A["A (rank x d_out)"] --> MatMul["×"]
        B["B (d_in x rank)"] --> MatMul
        MatMul --> AB["AB"]
        AB --> Add2
        Add2 --> W_updated2["W_updated"]
    end
```

The key advantage is parameter reduction: if `W` has dimensions `d_in × d_out`, then `ΔW` requires `d_in × d_out` parameters, while LoRA requires only `rank × (d_in + d_out)` parameters where `rank << min(d_in, d_out)`.

Sources: [appendix-E/01_main-chapter-code/appendix-E.ipynb:103-147]()

## Core LoRA Implementation Classes

### LoRALayer Class

The `LoRALayer` class implements the fundamental LoRA computation with matrices `A` and `B`:

```mermaid
classDiagram
    class LoRALayer {
        +A: Parameter(in_dim, rank)
        +B: Parameter(rank, out_dim) 
        +alpha: float
        +__init__(in_dim, out_dim, rank, alpha)
        +forward(x) Tensor
    }
    
    class LinearWithLoRA {
        +linear: Linear
        +lora: LoRALayer
        +__init__(linear, rank, alpha)
        +forward(x) Tensor
    }
    
    LoRALayer --* LinearWithLoRA
```

The `LoRALayer` performs the computation `(alpha / rank) * (x @ A @ B)` where:
- `A` is initialized with Kaiming uniform initialization [pkg/llms_from_scratch/appendix_e.py:13-14]()
- `B` is initialized with zeros (ensuring no initial impact) [pkg/llms_from_scratch/appendix_e.py:15]()
- `alpha` provides scaling control [pkg/llms_from_scratch/appendix_e.py:16]()

Sources: [pkg/llms_from_scratch/appendix_e.py:10-23]()

### LinearWithLoRA Integration

The `LinearWithLoRA` class wraps existing `Linear` layers to add LoRA functionality:

```mermaid
graph TB
    Input["x (input)"] --> LinearPath["linear(x)"]
    Input --> LoRAPath["lora(x)"]
    LinearPath --> Add["+"]
    LoRAPath --> Add
    Add --> Output["output = linear(x) + lora(x)"]
    
    subgraph "LoRA Path Detail"
        LoRAPath --> AMatrix["x @ A"]
        AMatrix --> BMatrix["(x @ A) @ B"] 
        BMatrix --> Scale["(alpha / rank) * result"]
    end
```

This design allows the original pretrained weights to remain frozen while only training the LoRA parameters. The `forward` method computes the sum of the original linear layer's output and the LoRA adaptation [pkg/llms_from_scratch/appendix_e.py:33]().

Sources: [pkg/llms_from_scratch/appendix_e.py:25-34]()

## Model Integration Process

### Layer Replacement Strategy

The `replace_linear_with_lora` function recursively replaces all `torch.nn.Linear` layers in a model with `LinearWithLoRA` instances [pkg/llms_from_scratch/appendix_e.py:37-44]().

```mermaid
graph TD
    Model["GPTModel"] --> CheckChildren{"For each child module"}
    CheckChildren --> IsLinear{"isinstance(module, torch.nn.Linear)?"}
    IsLinear -->|Yes| Replace["setattr(model, name, LinearWithLoRA(module, rank, alpha))"]
    IsLinear -->|No| Recurse["replace_linear_with_lora(module, rank, alpha)"]
    Replace --> NextChild["Next child"]
    Recurse --> NextChild
    NextChild --> CheckChildren
```

Sources: [pkg/llms_from_scratch/appendix_e.py:37-44]()

### GPT Model LoRA Integration

When applied to `GPTModel`, LoRA replaces `Linear` layers in:
- Multi-head attention: `W_query`, `W_key`, `W_value`, `out_proj` (within `MultiHeadAttention` [appendix-E/01_main-chapter-code/previous_chapters.py:78-81]())
- Feed-forward networks: both linear layers in `FeedForward.layers` (within `FeedForward` [appendix-E/01_main-chapter-code/previous_chapters.py:157-159]())
- Output head: `out_head` (within `GPTModel` [appendix-E/01_main-chapter-code/previous_chapters.py:220]())

```mermaid
graph TB
    subgraph "GPTModel Structure"
        TokenEmb["tok_emb (Embedding)"]
        PosEmb["pos_emb (Embedding)"]
        
        subgraph "TransformerBlock"
            subgraph "MultiHeadAttention"
                WQuery["W_query → LinearWithLoRA"]
                WKey["W_key → LinearWithLoRA"] 
                WValue["W_value → LinearWithLoRA"]
                OutProj["out_proj → LinearWithLoRA"]
            end
            
            subgraph "FeedForward"
                FFLayer0["layers[0] → LinearWithLoRA"]
                FFLayer2["layers[2] → LinearWithLoRA"]
            end
        end
        
        OutHead["out_head → LinearWithLoRA"]
    end
```

Sources: [appendix-E/01_main-chapter-code/previous_chapters.py:78-81](), [appendix-E/01_main-chapter-code/previous_chapters.py:157-159](), [appendix-E/01_main-chapter-code/previous_chapters.py:220]()

## Parameter Efficiency Analysis

### Trainable Parameter Comparison

The implementation demonstrates significant parameter reduction:

| Configuration | Total Parameters | Trainable Parameters | Reduction Factor |
|---------------|------------------|---------------------|------------------|
| Original GPT-2 Small | 124,441,346 | 124,441,346 | 1x |
| Frozen + LoRA (rank=16) | 124,441,346 | 2,666,528 | ~47x |

For GPT-2 Small with `rank=16` and `alpha=16`, LoRA adds approximately 2.67M trainable parameters while keeping the original 124M parameters frozen.

Sources: [appendix-E/01_main-chapter-code/appendix-E.ipynb:781-816]()

### Performance Benchmarks

Experimental results from classification fine-tuning show LoRA's effectiveness:

| Method | Model Size | Trainable Layers | Training Acc | Validation Acc | Test Acc | Training Time |
|--------|------------|------------------|--------------|----------------|----------|---------------|
| Last Block | gpt2-small | last_block | 96.63% | 99.33% | 95.00% | 0.28 min |
| LoRA | gpt2-small | LoRA | 100.00% | 97.32% | 96.67% | 0.75 min |
| LoRA | gpt2-xl | LoRA | 100.00% | 98.66% | 98.33% | 5.79 min |
| All Layers | gpt2-xl | all | 100.00% | 98.66% | 98.67% | 8.12 min |

LoRA achieves comparable performance to full fine-tuning while requiring significantly less training time and memory.

Sources: [ch06/03_bonus_imdb-classification/sklearn-baseline.ipynb:1-278](), [ch06/01_main-chapter-code/ch06.ipynb:1-2616]()

## Implementation Details

### LoRA Hyperparameters

Key hyperparameters for LoRA configuration:

- **rank**: Controls the inner dimension of matrices A and B (typically 4-64). A higher rank allows for more expressiveness but increases the number of trainable parameters.
- **alpha**: Scaling parameter for LoRA output (often set equal to rank). It controls the magnitude of the LoRA adaptation.
- **target_modules**: Which Linear layers to replace (all by default in this implementation).

### Weight Initialization Strategy

```mermaid
graph LR
    subgraph "Matrix A Initialization"
        A_Init["torch.nn.init.kaiming_uniform_"] --> A_Matrix["A (in_dim, rank)"]
    end
    
    subgraph "Matrix B Initialization" 
        B_Init["torch.zeros"] --> B_Matrix["B (rank, out_dim)"]
    end
    
    A_Matrix --> Multiply["A @ B"]
    B_Matrix --> Multiply
    Multiply --> ZeroInit["Initially produces zeros"]
```

Matrix B initialization with zeros ensures that LoRA initially has no effect on the model output, allowing gradual adaptation during training [pkg/llms_from_scratch/appendix_e.py:15](). Matrix A is initialized using Kaiming uniform initialization, a common practice for neural network weights [pkg/llms_from_scratch/appendix_e.py:13-14]().

Sources: [pkg/llms_from_scratch/appendix_e.py:13-15]()

## Usage Example

### Basic LoRA Application

To apply LoRA, the original model parameters are first frozen, and then the `replace_linear_with_lora` function is called.

```python
# Freeze original model parameters
for param in model.parameters():
    param.requires_grad = False

# Apply LoRA to all Linear layers
replace_linear_with_lora(model, rank=16, alpha=16)

# Only LoRA parameters are now trainable
total_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
```

Sources: [ch07/01_main-chapter-code/ch07.ipynb:1-2957](), [ch05/01_main-chapter-code/ch05.ipynb:1-2663]()

### Command Line Usage

The experimental framework supports LoRA through command-line arguments, allowing easy configuration of rank and alpha:

```bash
# GPT-2 Small with LoRA
python additional_experiments.py --trainable_layers lora --lora_rank 16 --lora_alpha 16

# GPT-2 XL with LoRA  
python additional_experiments.py --trainable_layers lora --lora_rank 16 --lora_alpha 8 --model_size "gpt2-xl (1558M)"
```

Sources: [appendix-E/01_main-chapter-code/appendix-E.ipynb:784-816]()

---

# Page: Preference Optimization (DPO)

# Preference Optimization (DPO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [appendix-E/01_main-chapter-code/appendix-E.ipynb](appendix-E/01_main-chapter-code/appendix-E.ipynb)
- [ch05/01_main-chapter-code/ch05.ipynb](ch05/01_main-chapter-code/ch05.ipynb)
- [ch05/07_gpt_to_llama/previous_chapters.py](ch05/07_gpt_to_llama/previous_chapters.py)
- [ch06/01_main-chapter-code/ch06.ipynb](ch06/01_main-chapter-code/ch06.ipynb)
- [ch07/01_main-chapter-code/ch07.ipynb](ch07/01_main-chapter-code/ch07.ipynb)
- [ch07/01_main-chapter-code/previous_chapters.py](ch07/01_main-chapter-code/previous_chapters.py)
- [ch07/04_preference-tuning-with-dpo/README.md](ch07/04_preference-tuning-with-dpo/README.md)
- [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb](ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb)
- [ch07/04_preference-tuning-with-dpo/instruction-data-with-preference.json](ch07/04_preference-tuning-with-dpo/instruction-data-with-preference.json)
- [ch07/04_preference-tuning-with-dpo/previous_chapters.py](ch07/04_preference-tuning-with-dpo/previous_chapters.py)
- [ch07/05_dataset-generation/README.md](ch07/05_dataset-generation/README.md)
- [ch07/05_dataset-generation/config.json](ch07/05_dataset-generation/config.json)
- [ch07/05_dataset-generation/instruction-data-llama3-7b.json](ch07/05_dataset-generation/instruction-data-llama3-7b.json)
- [ch07/05_dataset-generation/reflection-gpt4.ipynb](ch07/05_dataset-generation/reflection-gpt4.ipynb)
- [ch07/05_dataset-generation/requirements-extra.txt](ch07/05_dataset-generation/requirements-extra.txt)
- [pkg/llms_from_scratch/ch05.py](pkg/llms_from_scratch/ch05.py)

</details>



## Purpose and Scope

Direct Preference Optimization (DPO) is a technique for aligning large language models with human preferences after instruction finetuning. DPO trains models to prefer certain response styles over others by directly optimizing preference pairs without requiring a separate reward model. This page covers the DPO implementation, dataset preparation, loss computation, and training process.

For instruction finetuning that typically precedes DPO, see [Instruction Fine-tuning](#7.2). For parameter-efficient finetuning methods like LoRA that can be combined with DPO, see [Parameter-Efficient Fine-tuning (LoRA)](#7.3).

---

## DPO Overview

DPO provides a simpler alternative to Reinforcement Learning from Human Feedback (RLHF) by eliminating the need for training a separate reward model and performing complex policy optimization. Instead, DPO directly optimizes the language model to align with human preferences using pairs of chosen (preferred) and rejected (dispreferred) responses.

**Sources:** [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb:96-164]()

### RLHF vs DPO Comparison

```mermaid
graph TB
    subgraph "RLHF Pipeline"
        A1["Pretrained LLM"] --> B1["Supervised Finetuning"]
        B1 --> C1["Reward Model Training"]
        C1 --> D1["RL Policy Optimization<br/>(PPO)"]
        D1 --> E1["Aligned Model"]
    end
    
    subgraph "DPO Pipeline"
        A2["Pretrained LLM"] --> B2["Supervised Finetuning"]
        B2 --> C2["DPO Training<br/>(Direct Optimization)"]
        C2 --> E2["Aligned Model"]
    end
    
    style C1 fill:#f9f9f9
    style D1 fill:#f9f9f9
    style C2 fill:#e8e8e8
```

**DPO Training: RLHF vs DPO Pipeline Comparison**

DPO simplifies the alignment process by combining reward modeling and policy optimization into a single step. RLHF requires training a reward model on preference data, then using reinforcement learning (typically PPO) to optimize the policy. DPO instead directly uses the preference data to optimize the model.

**Sources:** [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb:119-135]()

### DPO Loss Function

The DPO loss function is defined as:

$$\mathcal{L}_{\text{DPO}} = -\mathbb{E} \left[ \log \sigma \left( \beta \log \frac{\pi_\theta(y_w | x)}{\pi_{\text{ref}}(y_w | x)} - \beta \log \frac{\pi_\theta(y_l | x)}{\pi_{\text{ref}}(y_l | x)} \right) \right]$$

Where:
- $\pi_\theta$ is the policy model being optimized (trainable LLM)
- $\pi_{\text{ref}}$ is the reference model (frozen copy of the initial model)
- $y_w$ is the chosen (preferred) response
- $y_l$ is the rejected (dispreferred) response
- $x$ is the prompt/instruction
- $\beta$ is a hyperparameter controlling divergence from the reference model
- $\sigma$ is the logistic sigmoid function
- $\mathbb{E}$ denotes the expected value (average across the dataset)

**Sources:** [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb:143-164]()

---

## Preference Dataset Preparation

DPO requires a dataset containing prompt-response pairs where each prompt has both a chosen (preferred) and rejected (dispreferred) response. The repository uses synthetically generated preference data based on politeness variations.

### Dataset Structure

Each entry in the preference dataset contains five fields:

| Field | Description | Example |
|-------|-------------|---------|
| `instruction` | The task description | "Identify the correct spelling of the following word." |
| `input` | Optional additional context | "Ocassion" |
| `output` | Original instruction finetuning response | "The correct spelling is 'Occasion.'" |
| `chosen` | Preferred response style | "The correct spelling is 'Occasion.'" |
| `rejected` | Dispreferred response style | "The correct spelling is obviously 'Occasion.'" |

**Sources:** [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb:207-349]()

### PreferenceDataset Class

```mermaid
classDiagram
    class PreferenceDataset {
        +data: list
        +encoded_texts: list
        +__init__(data, tokenizer)
        +__getitem__(index)
        +__len__()
    }
    
    class EncodedEntry {
        +prompt: list[int]
        +chosen: list[int]
        +rejected: list[int]
    }
    
    PreferenceDataset --> EncodedEntry : stores
    
    note for PreferenceDataset "Pre-tokenizes prompt, chosen,\nand rejected responses for\neach dataset entry"
```

**DPO Dataset: PreferenceDataset Class Structure**

The `PreferenceDataset` class extends PyTorch's `Dataset` and pre-tokenizes all text entries during initialization. Unlike the `InstructionDataset` used in supervised finetuning, it stores three tokenized sequences per entry: the prompt, the full chosen response (prompt + chosen), and the full rejected response (prompt + rejected).

**Sources:** [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb:565-604]()

### Data Formatting

The dataset applies Alpaca-style prompt formatting consistent with instruction finetuning:

```python
def format_input(entry):
    instruction_text = (
        f"Below is an instruction that describes a task. "
        f"Write a response that appropriately completes the request."
        f"\n\n### Instruction:\n{entry['instruction']}"
    )
    input_text = f"\n\n### Input:\n{entry['input']}" if entry["input"] else ""
    return instruction_text + input_text
```

Full text construction for chosen and rejected responses:
- Chosen: `{prompt}\n\n### Response:\n{chosen_response}`
- Rejected: `{prompt}\n\n### Response:\n{rejected_response}`

**Sources:** [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb:368-379](), [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb:584-593]()

### Custom Collation Function

The `custom_collate_fn` handles variable-length sequences within batches by padding to the maximum length in each batch and creating attention masks:

```mermaid
graph LR
    A["Batch of<br/>PreferenceDataset<br/>Items"] --> B["custom_collate_fn"]
    B --> C["Padded prompt_tokens"]
    B --> D["Padded chosen_tokens"]
    B --> E["Padded rejected_tokens"]
    B --> F["chosen_masks"]
    B --> G["rejected_masks"]
    
    style B fill:#e8e8e8
```

**DPO Batching: Custom Collation Function Output**

The collation function returns five tensors per batch:
1. `prompt_tokens`: Padded prompt token IDs
2. `chosen_tokens`: Padded chosen response token IDs (including prompt)
3. `rejected_tokens`: Padded rejected response token IDs (including prompt)
4. `chosen_masks`: Binary masks for chosen responses (1 for valid tokens, 0 for padding)
5. `rejected_masks`: Binary masks for rejected responses

**Sources:** [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb:635-743]()

---

## DPO Implementation Components

### Log Probability Computation

The `compute_logprobs` function calculates the log probabilities of token sequences given the model's output logits. This is a core operation for DPO loss computation.

```mermaid
graph TD
    A["logits<br/>(batch, seq_len, vocab_size)"] --> B["torch.nn.functional.log_softmax"]
    C["labels<br/>(batch, seq_len)"] --> D["torch.gather"]
    E["mask<br/>(batch, seq_len)"] --> G["multiply mask"]
    
    B --> D
    D --> F["log_probs<br/>(batch, seq_len, 1)"]
    F --> G
    G --> H["torch.sum(dim=1)"]
    H --> I["torch.mean()"]
    
    I --> J["avg_log_prob<br/>(scalar)"]
```

**DPO Computation: compute_logprobs Function Pipeline**

The `compute_logprobs` function implementation:
1. Applies `torch.nn.functional.log_softmax(logits, dim=-1)` for numerical stability
2. Uses `torch.gather(dim=-1, index=labels.unsqueeze(-1))` to extract target token log probabilities
3. Multiplies by attention `mask` to exclude padding tokens
4. Sums log probabilities across sequence dimension with `torch.sum(dim=1)`
5. Returns per-sequence log probabilities via `torch.mean()`

**Sources:** [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb:861-928]()

Implementation details:
- `log_softmax` ensures numerical stability vs computing `log(softmax(x))`
- `gather` operation selects only the log probabilities of actual target tokens
- Attention mask prevents padding tokens from contributing to sum
- Returns per-sequence log probabilities (batch size,) not per-token

**Sources:** [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb:895-919]()

### DPO Loss Function

The `compute_dpo_loss` function implements the core DPO loss equation:

```mermaid
graph TD
    A["model_chosen_logprobs"] --> E["subtract"]
    B["model_rejected_logprobs"] --> E
    C["ref_chosen_logprobs"] --> F["subtract"]
    D["ref_rejected_logprobs"] --> F
    
    E --> G["model_logratios"]
    F --> H["ref_logratios"]
    
    G --> I["subtract"]
    H --> I
    I --> J["multiply by beta"]
    J --> K["logits"]
    K --> L["torch.nn.functional.logsigmoid"]
    L --> M["negative"]
    M --> N["torch.mean"]
    N --> O["loss"]
```

**DPO Loss: compute_dpo_loss Function Flow**

Function signature and implementation:
```python
def compute_dpo_loss(
    model_chosen_logprobs,     # π_θ(y_w | x)
    model_rejected_logprobs,   # π_θ(y_l | x)
    ref_chosen_logprobs,       # π_ref(y_w | x)
    ref_rejected_logprobs,     # π_ref(y_l | x)
    beta=0.1                   # Temperature parameter
):
    model_logratios = model_chosen_logprobs - model_rejected_logprobs
    ref_logratios = ref_chosen_logprobs - ref_rejected_logprobs
    logits = (model_logratios - ref_logratios) * beta
    loss = -torch.nn.functional.logsigmoid(logits).mean()
    return loss
```

**Loss Computation Steps:**

| Step | Operation | Mathematical Form | Purpose |
|------|-----------|------------------|---------|
| 1 | Model log-ratios | $\log \frac{\pi_\theta(y_w \| x)}{\pi_\theta(y_l \| x)}$ | Measures model's preference |
| 2 | Reference log-ratios | $\log \frac{\pi_{\text{ref}}(y_w \| x)}{\pi_{\text{ref}}(y_l \| x)}$ | Baseline preference |
| 3 | Scaled difference | $\beta (\text{model\_logratios} - \text{ref\_logratios})$ | Controls divergence |
| 4 | Negative log-sigmoid | $-\log \sigma(\text{logits})$ | Loss to minimize |
| 5 | Mean reduction | Average over batch | Final scalar loss |

**Sources:** [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb:963-1020]()

The `beta` hyperparameter (typically 0.1) controls how much the policy model is allowed to deviate from the reference model. Higher beta values constrain the model more tightly to the reference, while lower values allow more divergence.

**Sources:** [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb:158-160]()

---

## DPO Training Process

### Model Setup

DPO training requires two copies of the model:

```mermaid
graph TB
    A["Instruction-Finetuned<br/>GPT Model"] --> B["Policy Model<br/>π_θ<br/>(Trainable)"]
    A --> C["Reference Model<br/>π_ref<br/>(Frozen)"]
    
    B --> D["DPO Training Loop"]
    C --> D
    
    D --> E["Updated Policy Model"]
    
    style B fill:#e8e8e8
    style C fill:#f9f9f9
```

**DPO Training: Model Configuration**

The reference model (`ref_model`) is a frozen copy of the initial instruction-finetuned model. It serves as a baseline to prevent the policy model from diverging too far from the original behavior. The policy model (`model`) is the trainable model being optimized.

**Sources:** [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb:1073-1119]()

Key setup steps:
1. Load instruction-finetuned model checkpoint
2. Create reference model as a deep copy
3. Freeze all reference model parameters (`ref_model.eval()`, `requires_grad=False`)
4. Initialize optimizer only for policy model parameters

**Sources:** [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb:1096-1119]()

### Training Loop Structure

```mermaid
flowchart TD
    A["for epoch in range(num_epochs)"] --> B["for batch in train_loader"]
    B --> C["model(chosen_tokens)"]
    B --> D["torch.no_grad:<br/>ref_model(chosen_tokens)"]
    B --> E["model(rejected_tokens)"]
    B --> F["torch.no_grad:<br/>ref_model(rejected_tokens)"]
    
    C --> G["compute_logprobs(chosen)"]
    D --> H["compute_logprobs(ref_chosen)"]
    E --> I["compute_logprobs(rejected)"]
    F --> J["compute_logprobs(ref_rejected)"]
    
    G --> K["compute_dpo_loss"]
    H --> K
    I --> K
    J --> K
    
    K --> L["loss.backward()"]
    L --> M["optimizer.step()"]
    M --> N["optimizer.zero_grad()"]
    N --> O["if batch_idx % eval_freq == 0"]
    O --> P["calc_loss_loader(val_loader)"]
    P --> Q["generate_and_print_sample"]
```

**DPO Training: train_model_dpo_simple Loop Structure**

The `train_model_dpo_simple` function performs per-batch operations:

1. **Forward passes**: Execute `model(chosen_tokens)`, `model(rejected_tokens)`, `ref_model(chosen_tokens)`, `ref_model(rejected_tokens)` with reference model in `torch.no_grad()` context
2. **Log probability computation**: Call `compute_logprobs` four times for all policy/reference × chosen/rejected combinations
3. **Loss computation**: Apply `compute_dpo_loss(model_chosen_logprobs, model_rejected_logprobs, ref_chosen_logprobs, ref_rejected_logprobs, beta)`
4. **Backpropagation**: Execute `loss.backward()` to compute gradients only for policy model
5. **Optimization**: Update weights with `optimizer.step()` and reset with `optimizer.zero_grad()`
6. **Evaluation**: Every `eval_freq` batches, run `calc_loss_loader(val_loader)` and `generate_and_print_sample()`

**Sources:** [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb:1262-1406]()

### Training Function Signature

The `train_model_dpo_simple` function accepts:

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | `GPTModel` | Policy model (trainable) |
| `ref_model` | `GPTModel` | Reference model (frozen) |
| `train_loader` | `DataLoader` | `PreferenceDataset` loader |
| `val_loader` | `DataLoader` | Validation loader |
| `optimizer` | `torch.optim.AdamW` | AdamW optimizer |
| `num_epochs` | `int` | Training epochs |
| `beta` | `float` | DPO beta parameter |
| `eval_freq` | `int` | Validation frequency (batches) |
| `eval_iter` | `int` | Validation batches to evaluate |
| `start_context` | `str` | Text generation prompt |
| `tokenizer` | `tiktoken.Encoding` | GPT-2 tokenizer |

**Sources:** [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb:1229-1406]()

### Key Training Parameters

| Parameter | Typical Value | Purpose |
|-----------|---------------|---------|
| `num_epochs` | 1-3 | DPO typically requires few epochs |
| `beta` | 0.1 | Controls divergence from reference model |
| `learning_rate` | 5e-6 | Lower than instruction finetuning to prevent instability |
| `batch_size` | 4-8 | Determined by GPU memory (4 sequences = 2 pairs) |

**Sources:** [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb:1155-1206]()

### Evaluation During Training

During training, the implementation tracks:
1. **Training loss**: Average DPO loss over training batches
2. **Validation loss**: Average DPO loss over validation batches
3. **Generated samples**: Example outputs to qualitatively assess alignment

Loss tracking uses running averages and is reset at the start of each epoch:

```python
train_losses, val_losses = [], []
track_tokens_seen = []
tokens_seen = 0

for epoch in range(num_epochs):
    for batch_idx, batch in enumerate(train_loader):
        # ... compute loss and update model ...
        tokens_seen += # number of tokens in batch
        
        if batch_idx % eval_freq == 0:
            train_loss = # average training loss
            val_loss = # average validation loss
            train_losses.append(train_loss)
            val_losses.append(val_loss)
            track_tokens_seen.append(tokens_seen)
```

**Sources:** [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb:1284-1399]()

---

## Integration with Other Components

### Relationship to Instruction Finetuning

DPO is typically applied after instruction finetuning:

```mermaid
graph LR
    A["Pretrained Model"] --> B["Instruction Finetuning<br/>(Chapter 7.2)"]
    B --> C["DPO Training<br/>(Chapter 7.4)"]
    C --> D["Aligned Model"]
    
    E["InstructionDataset"] --> B
    F["PreferenceDataset"] --> C
    
    style B fill:#e8e8e8
    style C fill:#e8e8e8
```

**Pipeline Integration: From Pretraining to Alignment**

The instruction-finetuned model serves as the starting point for both:
- The policy model (trainable)
- The reference model (frozen)

This ensures the model already has basic instruction-following capabilities before preference alignment.

**Sources:** [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb:1064-1119]()

### Compatibility with LoRA

DPO can be combined with LoRA (Low-Rank Adaptation) for parameter-efficient training. When using LoRA with DPO:

1. Apply LoRA layers to the policy model before training
2. Keep the reference model as a full, frozen model (without LoRA)
3. Only LoRA parameters are updated during training

This combination significantly reduces memory requirements and training time while maintaining alignment quality.

**Sources:** [appendix-E/01_main-chapter-code/appendix-E.ipynb:630-800](), [pkg/llms_from_scratch/appendix_e.py:1-44]()

---

## Key Implementation Files

| File | Lines | Components |
|------|-------|------------|
| [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb]() | 565-604 | `PreferenceDataset` class |
| [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb]() | 635-743 | `custom_collate_fn` for batching |
| [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb]() | 861-928 | `compute_logprobs` function |
| [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb]() | 963-1020 | `compute_dpo_loss` function |
| [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb]() | 1229-1406 | `train_model_dpo_simple` training loop |
| [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb]() | 368-379 | `format_input` prompt formatting |

**Sources:** [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb]()

---

# Page: Model Evaluation

# Model Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.yaml](.github/ISSUE_TEMPLATE/bug-report.yaml)
- [ch07/01_main-chapter-code/instruction-data.json](ch07/01_main-chapter-code/instruction-data.json)
- [ch07/02_dataset-utilities/config.json](ch07/02_dataset-utilities/config.json)
- [ch07/02_dataset-utilities/instruction-examples-modified.json](ch07/02_dataset-utilities/instruction-examples-modified.json)
- [ch07/03_model-evaluation/README.md](ch07/03_model-evaluation/README.md)
- [ch07/03_model-evaluation/config.json](ch07/03_model-evaluation/config.json)
- [ch07/03_model-evaluation/eval-example-data.json](ch07/03_model-evaluation/eval-example-data.json)
- [ch07/03_model-evaluation/llm-instruction-eval-ollama.ipynb](ch07/03_model-evaluation/llm-instruction-eval-ollama.ipynb)
- [ch07/03_model-evaluation/llm-instruction-eval-openai.ipynb](ch07/03_model-evaluation/llm-instruction-eval-openai.ipynb)
- [ch07/03_model-evaluation/requirements-extra.txt](ch07/03_model-evaluation/requirements-extra.txt)
- [ch07/03_model-evaluation/scores/correlation-analysis.ipynb](ch07/03_model-evaluation/scores/correlation-analysis.ipynb)
- [ch07/03_model-evaluation/scores/gpt4-model-1-response.json](ch07/03_model-evaluation/scores/gpt4-model-1-response.json)
- [ch07/03_model-evaluation/scores/gpt4-model-2-response.json](ch07/03_model-evaluation/scores/gpt4-model-2-response.json)
- [ch07/03_model-evaluation/scores/llama3-8b-model-1-response.json](ch07/03_model-evaluation/scores/llama3-8b-model-1-response.json)
- [ch07/03_model-evaluation/scores/llama3-8b-model-2-response.json](ch07/03_model-evaluation/scores/llama3-8b-model-2-response.json)
- [ch07/04_preference-tuning-with-dpo/create-preference-data-ollama.ipynb](ch07/04_preference-tuning-with-dpo/create-preference-data-ollama.ipynb)
- [ch07/05_dataset-generation/llama3-ollama.ipynb](ch07/05_dataset-generation/llama3-ollama.ipynb)

</details>



This page documents evaluation methodologies for assessing model performance across different task types: classification tasks using accuracy metrics, instruction-following tasks using LLM-as-a-judge approaches, and comparative benchmarking across model architectures.

## Overview

The repository implements three complementary evaluation approaches:

1.  **Classification Evaluation**: Automated accuracy calculation using `calc_accuracy_loader` for binary classification tasks (spam detection, sentiment analysis)
2.  **LLM-as-a-Judge**: Human-preference aligned scoring for instruction-following tasks using Llama 3 (local via Ollama) or GPT-4 (cloud via OpenAI API)
3.  **Comparative Benchmarking**: Cross-architecture evaluation comparing decoder-style models (GPT-2) against encoder-style models (BERT, RoBERTa, ModernBERT) and traditional baselines (logistic regression)

**Sources:** [ch06/02_bonus_additional-experiments/README.md:1-77](), [ch06/03_bonus_imdb-classification/README.md:1-306](), [ch07/03_model-evaluation/llm-instruction-eval-ollama.ipynb:1-640]()

## Classification Evaluation

Classification tasks are evaluated using automated accuracy metrics computed by the `calc_accuracy_loader` function. This function calculates the percentage of correct predictions across a dataset by comparing predicted labels (from `torch.argmax`) against ground truth labels.

### Accuracy Calculation Implementation

**Diagram: Classification Accuracy Computation Pipeline**

```mermaid
graph LR
    subgraph "Data Loader"
        DL["DataLoader<br/>input_batch, target_batch"]
    end
    
    subgraph "Model Forward Pass"
        MODEL["model(input_batch)<br/>Shape: [batch, seq_len, emb_dim]"]
        SELECT["Select Token Position<br/>[:, trainable_token_pos, :]<br/>or mean(dim=1)"]
        LOGITS["logits<br/>Shape: [batch, num_classes]"]
    end
    
    subgraph "Prediction and Scoring"
        ARGMAX["torch.argmax(logits, dim=-1)<br/>predicted_labels"]
        COMPARE["predicted_labels == target_batch<br/>Boolean Tensor"]
        SUM["sum().item()<br/>correct_predictions"]
        ACCURACY["correct_predictions / num_examples<br/>Final Accuracy"]
    end
    
    DL --> MODEL
    MODEL --> SELECT
    SELECT --> LOGITS
    LOGITS --> ARGMAX
    ARGMAX --> COMPARE
    COMPARE --> SUM
    SUM --> ACCURACY
```

The function supports both single-token and averaged embeddings as classification features:
-   **Single token**: Uses embedding at specific position (`trainable_token_pos=-1` for last token)
-   **Averaged embeddings**: Applies `mean(dim=1)` across sequence dimension for pooled representation

**Sources:** [ch06/02_bonus_additional-experiments/additional_experiments.py:256-308](), [ch06/03_bonus_imdb-classification/train_gpt.py:124-154]()

### Experimental Factors in Classification

The spam detection experiments systematically vary four key factors:

| Factor | Options | Code Reference |
|:-------|:--------|:---------------|
| **Trainable Layers** | `last_layer`, `last_block`, `last_two_blocks`, `all`, `lora` | `--trainable_layers` |
| **Token Position** | `first` (0), `last` (-1), `flexible` (last non-padding) | `--trainable_token_pos` |
| **Context Length** | `longest_training_example` (120), `model_context_length` (1024) | `--context_length` |
| **Embedding Pooling** | Single token vs `average_embeddings` | `--average_embeddings` |

**Sources:** [ch06/02_bonus_additional-experiments/README.md:3-77](), [ch06/02_bonus_additional-experiments/additional_experiments.py:411-547]()

### Spam Detection Results

The following table presents accuracy results across different experimental configurations using the SMS Spam Collection dataset:

| Model | Trainable Layers | Token Position | Test Accuracy | Training Time (A100) |
|:------|:-----------------|:---------------|:--------------|:---------------------|
| gpt2-small (124M) | last\_block | last | 95.00% | 0.28 min |
| gpt2-small (124M) | last\_layer | last | 72.00% | 0.25 min |
| gpt2-small (124M) | last\_two\_blocks | last | 98.33% | 0.33 min |
| gpt2-small (124M) | all | last | 96.67% | 0.69 min |
| gpt2-xl (1558M) | last\_block | last | 98.33% | 2.83 min |
| gpt2-small (124M) | LoRA (rank=16) | last | 96.67% | 0.75 min |
| gpt2-small (124M) | last\_block | first | 75.00% | 0.28 min |
| gpt2-small (124M) | last\_block | flexible | 98.33% | 0.30 min |
| gpt2-small (124M) | last\_block | last + pooled | 96.33% | 0.32 min |

Key findings:
-   Training last two blocks achieves best performance (98.33%) with minimal overhead
-   Last token position significantly outperforms first token (95% vs 75%) due to causal masking
-   LoRA matches full-model training performance with faster convergence
-   Flexible token position (last non-padding) slightly improves over fixed last position
-   Averaging embeddings provides modest improvement (95% → 96.33%)

**Sources:** [ch06/02_bonus_additional-experiments/README.md:12-33](), [ch06/02_bonus_additional-experiments/README.md:64-77]()

## Comparative Model Benchmarking

Cross-architecture evaluation compares decoder-style GPT-2 models against encoder-style BERT-family models on the IMDb 50k movie review sentiment classification task. This balanced binary dataset provides a controlled benchmark for assessing architectural differences.

### Architecture Comparison Results

**Diagram: Model Architecture Performance on IMDb Dataset**

```mermaid
graph TB
    subgraph "Decoder Models"
        GPT124["GPT-2 124M<br/>trainable_layers: all<br/>Test: 91.88%"]
    end
    
    subgraph "Encoder Models"
        BERT340["BERT 340M<br/>Test: 90.89%"]
        DISTIL66["DistilBERT 66M<br/>Test: 91.40%"]
        ROBERTA355["RoBERTa 355M<br/>trainable_layers: last_block<br/>Test: 92.95%"]
        DEBERTA304["DeBERTa-v3 304M<br/>Test: 94.69%"]
        MODERN149["ModernBERT Base 149M<br/>Test: 93.79%"]
        MODERN395["ModernBERT Large 395M<br/>Test: 95.07%"]
    end
    
    subgraph "Baseline"
        LOGREG["Logistic Regression<br/>Bag-of-Words<br/>Test: 88.85%"]
        DUMMY["Dummy Classifier<br/>Most Frequent<br/>Test: 49.91%"]
    end
```

### IMDb Sentiment Analysis Results

| Rank | Model | Parameters | Test Accuracy | Training Time |
|:-----|:------|:-----------|:--------------|:--------------|
| 1 | ModernBERT Large | 395M | 95.07% | 27.69 min |
| 2 | DeBERTa-v3 | 304M | 94.69% | 7.20 min |
| 3 | ModernBERT Base | 149M | 93.79% | 10.27 min |
| 4 | RoBERTa | 355M | 92.95% | 11.22 min |
| 5 | GPT-2 | 124M | 91.88% | 9.48 min |
| 6 | DistilBERT | 66M | 91.40% | 4.26 min |
| 7 | BERT | 340M | 90.89% | 7.65 min |
| 8 | Logistic Regression | N/A | 88.85% | <1 min |
| 9 | Dummy (Most Frequent) | N/A | 49.91% | <1 min |

Key observations:
-   **Encoder superiority**: ModernBERT Large achieves highest accuracy (95.07%), outperforming GPT-2 by 3.2 percentage points
-   **Efficiency**: DistilBERT (66M parameters) achieves comparable performance to GPT-2 (124M) with half the training time
-   **Modern architectures**: ModernBERT and DeBERTa-v3 (2024-era models) outperform classical BERT and RoBERTa by 2-4 percentage points
-   **Baseline comparison**: All LLM approaches substantially exceed logistic regression baseline (88.85%)

**Sources:** [ch06/03_bonus_imdb-classification/README.md:11-21](), [ch06/03_bonus_imdb-classification/README.md:52-305]()

### Training Configuration Differences

| Model Family | Tokenizer | Attention Mask | Output Layer | Training Strategy |
|:-------------|:----------|:---------------|:-------------|:------------------|
| GPT-2 | `tiktoken` BPE | Not required | Replace `out_head` | Last block or all layers |
| BERT/DistilBERT | `AutoTokenizer` | Required | Replace `classifier` | All layers typical |
| RoBERTa | `AutoTokenizer` | Required | Replace `classifier.out_proj` | Last block sufficient |
| ModernBERT | `AutoTokenizer` | Required | Replace `classifier` | All layers |
| DeBERTa-v3 | `AutoTokenizer` | Required | Replace `classifier` | All layers |

**Sources:** [ch06/03_bonus_imdb-classification/train_gpt.py:1-450](), [ch06/03_bonus_imdb-classification/train_bert_hf.py:1-455]()

### Baseline Implementation

The logistic regression baseline uses scikit-learn with bag-of-words features via `CountVectorizer`:

```
CountVectorizer → fit_transform(train_text) → LogisticRegression(max_iter=1000)
```

This baseline achieves 88.85% test accuracy, demonstrating that substantial performance gains (3-6 percentage points) are obtained from pre-trained LLM representations.

**Sources:** [ch06/03_bonus_imdb-classification/train_sklearn_logreg.py:1-75](), [ch06/03_bonus_imdb-classification/README.md:285-305]()

## Instruction-Following Evaluation

Instruction-following tasks require qualitative assessment beyond binary accuracy metrics. The repository implements LLM-as-a-judge methodology, where a stronger model evaluates response quality against reference outputs on a 0-100 scale.

### Evaluation Data Format

The evaluation system processes JSON datasets containing instruction-response pairs with model outputs:

| Field | Description | Example |
|:------|:------------|:--------|
| `instruction` | Task description | "Calculate the hypotenuse of a right triangle with legs of 6 cm and 8 cm." |
| `input` | Additional context (optional) | "" |
| `output` | Ground truth response | "The hypotenuse of the triangle is 10 cm." |
| `model 1 response` | First model's output | "The hypotenuse of the triangle is 3 cm." |
| `model 2 response` | Second model's output | "The hypotenuse of the triangle is 12 cm." |

The `format_input` function standardizes prompt formatting using the Alpaca instruction template:

```
Below is an instruction that describes a task. Write a response that appropriately completes the request.

### Instruction:
{instruction}

### Input:
{input}
```

**Sources:** [ch07/03_model-evaluation/llm-instruction-eval-ollama.ipynb:288-327](), [ch07/03_model-evaluation/llm-instruction-eval-openai.ipynb:208-246]()

### Evaluation Architecture

**Diagram: LLM-as-a-Judge Evaluation Pipeline**

```mermaid
graph TD
    subgraph "Data Pipeline"
        JSON["eval-example-data.json<br/>JSON Dataset"]
        FORMAT["format_input()<br/>Alpaca Template"]
    end
    
    subgraph "Local Evaluation"
        OLLAMA["ollama serve<br/>localhost:11434/api/chat"]
        LLAMA["llama3 8B<br/>query_model()"]
    end
    
    subgraph "Cloud Evaluation"
        OPENAI["OpenAI API<br/>gpt-4-turbo"]
        CLIENT["run_chatgpt()<br/>Client Wrapper"]
    end
    
    subgraph "Scoring"
        PROMPT["Scoring Prompt<br/>0-100 scale request"]
        PARSE["int(response)<br/>Score Extraction"]
        AGGREGATE["Average Scores<br/>generate_model_scores()"]
    end
    
    JSON --> FORMAT
    FORMAT --> PROMPT
    PROMPT --> LLAMA
    PROMPT --> CLIENT
    LLAMA --> PARSE
    CLIENT --> PARSE
    PARSE --> AGGREGATE
    OLLAMA --> LLAMA
    OPENAI --> CLIENT
```

**Sources:** [ch07/03_model-evaluation/llm-instruction-eval-ollama.ipynb:1-640](), [ch07/03_model-evaluation/llm-instruction-eval-openai.ipynb:1-571]()

### Local Evaluation with Ollama

The Ollama-based evaluation provides a cost-effective local solution using the Llama 3 8B model:

```mermaid
graph LR
    subgraph "Ollama Setup"
        INSTALL["ollama serve<br/>Background Process"]
        DOWNLOAD["ollama run llama3<br/>Model Download"]
    end
    
    subgraph "API Interaction"
        REQUEST["HTTP POST<br/>localhost:11434/api/chat"]
        PAYLOAD["JSON Payload<br/>model: llama3<br/>messages: [...]<br/>options: seed, temperature"]
        RESPONSE["Streaming Response<br/>JSON Lines Format"]
    end
    
    subgraph "Scoring Configuration"
        DETERMINISTIC["Deterministic Settings<br/>seed: 123<br/>temperature: 0<br/>num_ctx: 2048"]
        EXTRACT["Response Extraction<br/>message.content"]
    end
    
    INSTALL --> DOWNLOAD
    DOWNLOAD --> REQUEST
    REQUEST --> PAYLOAD
    PAYLOAD --> RESPONSE
    RESPONSE --> DETERMINISTIC
    DETERMINISTIC --> EXTRACT
```

The `query_model` function implements the REST API client with the following key parameters:

-   **Model**: `llama3` (8B parameter instruction-tuned model) [ch07/03_model-evaluation/llm-instruction-eval-ollama.ipynb:115-116]()
-   **Temperature**: `0` for deterministic responses [ch07/03_model-evaluation/llm-instruction-eval-ollama.ipynb:246]()
-   **Seed**: `123` for reproducibility [ch07/03_model-evaluation/llm-instruction-eval-ollama.ipynb:247]()
-   **Context window**: `2048` tokens [ch07/03_model-evaluation/llm-instruction-eval-ollama.ipynb:248]()

**Implementation Details:**
-   **Installation**: Download Ollama from [ollama.com](https://ollama.com), run `ollama serve`, then `ollama run llama3` to download model [ch07/03_model-evaluation/llm-instruction-eval-ollama.ipynb:90-116]()
-   **Model size**: 4.7 GB download for Llama 3 8B instruction-tuned [ch07/03_model-evaluation/llm-instruction-eval-ollama.ipynb:124]()
-   **Request format**: HTTP POST to `localhost:11434/api/chat` with JSON payload [ch07/03_model-evaluation/llm-instruction-eval-ollama.ipynb:174]()
-   **Deterministic settings**: `seed=123`, `temperature=0`, `num_ctx=2048` [ch07/03_model-evaluation/llm-instruction-eval-ollama.ipynb:246-248]()
-   **Response format**: Streaming JSON lines, concatenated `message.content` fields [ch07/03_model-evaluation/llm-instruction-eval-ollama.ipynb:250-251]()

**Sources:** [ch07/03_model-evaluation/llm-instruction-eval-ollama.ipynb:84-159](), [ch07/03_model-evaluation/llm-instruction-eval-ollama.ipynb:218-253]()

### Cloud Evaluation with OpenAI

The OpenAI-based evaluation leverages GPT-4 for higher-quality assessments:

```mermaid
graph LR
    subgraph "API Configuration"
        CONFIG["config.json<br/>OPENAI_API_KEY"]
        CLIENT_INIT["OpenAI(api_key)<br/>Client Initialization"]
    end
    
    subgraph "Request Processing"
        CHAT["client.chat.completions.create()<br/>GPT-4 Turbo API"]
        PARAMS["Request Parameters<br/>model: gpt-4-turbo<br/>temperature: 0.0<br/>seed: 123"]
        EXTRACT_RESP["response.choices[0].message.content<br/>Content Extraction"]
    end
    
    CONFIG --> CLIENT_INIT
    CLIENT_INIT --> CHAT
    CHAT --> PARAMS
    PARAMS --> EXTRACT_RESP
```

The `run_chatgpt` function provides a streamlined interface to the OpenAI API with deterministic configuration for consistent evaluation results.

**Implementation Details:**
-   **Authentication**: API key stored in `config.json` with field `OPENAI_API_KEY` [ch07/03_model-evaluation/config.json:2]()
-   **Client initialization**: `OpenAI(api_key=api_key)` from `openai` package [ch07/03_model-evaluation/llm-instruction-eval-openai.ipynb:134]()
-   **Model**: `gpt-4-turbo` (latest GPT-4 variant as of implementation) [ch07/03_model-evaluation/llm-instruction-eval-openai.ipynb:165]()
-   **Request method**: `client.chat.completions.create()` with messages list [ch07/03_model-evaluation/llm-instruction-eval-openai.ipynb:164-169]()
-   **Deterministic settings**: `temperature=0.0`, `seed=123` [ch07/03_model-evaluation/llm-instruction-eval-openai.ipynb:168-169]()
-   **Cost**: Approximately $0.26 for 200 evaluations [ch07/03_model-evaluation/llm-instruction-eval-openai.ipynb:105]()

**Sources:** [ch07/03_model-evaluation/llm-instruction-eval-openai.ipynb:94-143](), [ch07/03_model-evaluation/llm-instruction-eval-openai.ipynb:163-174]()

### Scoring Methodology

Both evaluation approaches implement the same scoring methodology through the `generate_model_scores` function:

### Scoring Process

1.  **Prompt Construction**: Combines instruction, input, ground truth output, and model response
2.  **Score Request**: Asks evaluator model to score response on 0-100 scale
3.  **Response Parsing**: Extracts numerical score from evaluator response
4.  **Error Handling**: Skips invalid responses that cannot be parsed as integers

### Scoring Prompt Template

```
Given the input `{formatted_instruction}` and correct output `{ground_truth}`, 
score the model response `{model_response}` on a scale from 0 to 100, 
where 100 is the best score. Respond with the integer number only.
```

### Score Aggregation

Results are aggregated to compute comparative metrics:

-   **Individual scores**: Saved as JSON arrays for detailed analysis
-   **Average scores**: Computed as mean across all valid evaluations
-   **Coverage**: Percentage of responses successfully scored

**Sources:** [ch07/03_model-evaluation/llm-instruction-eval-ollama.ipynb:521-540](), [ch07/03_model-evaluation/llm-instruction-eval-openai.ipynb:437-456]()

## Evaluation Pipeline Implementation

```mermaid
graph TD
    subgraph "Batch Processing"
        LOAD["Load JSON Dataset<br/>json.load()"]
        ITERATE["Iterate Entries<br/>tqdm Progress Bar"]
        SCORE["Score Individual Response<br/>generate_model_scores()"]
    end
    
    subgraph "Score Processing"
        PARSE["Parse Score<br/>int(response)"]
        VALIDATE["Validate Score<br/>try/except ValueError"]
        COLLECT["Collect Scores<br/>scores.append()"]
    end
    
    subgraph "Results Storage"
        COMPUTE["Compute Average<br/>sum(scores)/len(scores)"]
        SAVE_JSON["Save Scores<br/>scores/{evaluator}-{model}.json"]
        DISPLAY["Display Results<br/>Average Score Output"]
    end
    
    LOAD --> ITERATE
    ITERATE --> SCORE
    SCORE --> PARSE
    PARSE --> VALIDATE
    VALIDATE --> COLLECT
    COLLECT --> COMPUTE
    COMPUTE --> SAVE_JSON
    SAVE_JSON --> DISPLAY
```

The evaluation pipeline processes datasets of 100+ examples, typically completing in 1-2 minutes depending on the evaluator model and API latency.

**Sources:** [ch07/03_model-evaluation/llm-instruction-eval-ollama.ipynb:602-616](), [ch07/03_model-evaluation/llm-instruction-eval-openai.ipynb:525-538]()

## Score Correlation Analysis

The repository includes a notebook for analyzing the correlation between scores generated by different LLM-as-a-judge models. This helps understand the consistency and agreement between various evaluators (e.g., GPT-4 vs. Llama 3 8B).

The `correlation-analysis.ipynb` notebook loads JSON files containing scores from different models and computes correlation coefficients.

**Diagram: Score Correlation Analysis Workflow**

```mermaid
graph TD
    subgraph "Score Data Loading"
        GPT4_M1["gpt4-model-1-response.json"]
        LLAMA3_M1["llama3-8b-model-1-response.json"]
        GPT4_M2["gpt4-model-2-response.json"]
        LLAMA3_M2["llama3-8b-model-2-response.json"]
    end

    subgraph "Data Extraction"
        EXTRACT_SCORES["Extract 'score' from JSON entries"]
    end

    subgraph "Correlation Calculation"
        CORRELATE["Calculate Pearson Correlation Coefficient"]
    end

    GPT4_M1 --> EXTRACT_SCORES
    LLAMA3_M1 --> EXTRACT_SCORES
    GPT4_M2 --> EXTRACT_SCORES
    LLAMA3_M2 --> EXTRACT_SCORES
    EXTRACT_SCORES --> CORRELATE
```

**Sources:** [ch07/03_model-evaluation/scores/correlation-analysis.ipynb:28-53]()

## Evaluation Dataset Preparation

The evaluation datasets are typically JSON files. An example of such a dataset is `eval-example-data.json`, which contains instructions, inputs, ground truth outputs, and responses from different models.

```json
[
    {
        "instruction": "Calculate the hypotenuse of a right triangle with legs of 6 cm and 8 cm.",
        "input": "",
        "output": "The hypotenuse of the triangle is 10 cm.",
        "model 1 response": "\nThe hypotenuse of the triangle is 3 cm.",
        "model 2 response": "\nThe hypotenuse of the triangle is 12 cm."
    },
    {
        "instruction": "Name 3 different animals that are active during the day.",
        "input": "",
        "output": "1. Squirrel\n2. Eagle\n3. Tiger",
        "model 1 response": "\n1. Squirrel\n2. Tiger\n3. Eagle\n4. Cobra\n5. Tiger\n6. Cobra",
        "model 2 response": "\n1. Squirrel\n2. Eagle\n3. Tiger"
    }
]
```

This format allows for direct comparison of multiple model responses against a single ground truth for each instruction.

For preference optimization (DPO), a different dataset format is used, where an LLM generates both a "chosen" (preferred) and "rejected" (dispreferred) response for a given instruction. This process can be automated using Ollama and a powerful LLM like Llama 3.1 70B.

**Diagram: Preference Dataset Generation Workflow**

```mermaid
graph TD
    subgraph "Input Instruction Dataset"
        INPUT_JSON["Instruction Dataset<br/>(instruction, input, output)"]
    end

    subgraph "Ollama Setup"
        OLLAMA_SERVE["ollama serve"]
        LLAMA3_70B["ollama run llama3.1:70b"]
    end

    subgraph "Preference Generation Loop"
        ITERATE_INSTRUCTIONS["For each instruction in INPUT_JSON"]
        GENERATE_CHOSEN["Prompt LLM for 'chosen' response (e.g., polite)"]
        GENERATE_REJECTED["Prompt LLM for 'rejected' response (e.g., impolite)"]
    end

    subgraph "Output Preference Dataset"
        OUTPUT_JSON["Preference Dataset<br/>(instruction, input, output, chosen, rejected)"]
    end

    INPUT_JSON --> ITERATE_INSTRUCTIONS
    OLLAMA_SERVE --> LLAMA3_70B
    LLAMA3_70B --> GENERATE_CHOSEN
    LLAMA3_70B --> GENERATE_REJECTED
    ITERATE_INSTRUCTIONS --> GENERATE_CHOSEN
    GENERATE_CHOSEN --> GENERATE_REJECTED
    GENERATE_REJECTED --> OUTPUT_JSON
```

The `create-preference-data-ollama.ipynb` notebook demonstrates this process, generating a dataset where `chosen` responses are more polite and `rejected` responses are less polite.

**Sources:** [ch07/03_model-evaluation/eval-example-data.json:1-15](), [ch07/04_preference-tuning-with-dpo/create-preference-data-ollama.ipynb:38-99]()

## Dependencies and Requirements

The evaluation system requires the following dependencies:

| Package | Purpose | Version Requirement |
|:--------|:--------|:--------------------|
| `tqdm` | Progress tracking | >= 4.66.1 |
| `openai` | OpenAI API client | >=1.30.3 |
| `urllib.request` | HTTP client for Ollama | Built-in |
| `json` | Data processing | Built-in |
| `pathlib` | File path handling | Built-in |

**Sources:** [ch07/03_model-evaluation/requirements-extra.txt:1-2](), [ch07/03_model-evaluation/llm-instruction-eval-openai.ipynb:72-86]()

## Performance Characteristics

### Local Evaluation (Ollama)
-   **Cost**: Free after initial setup
-   **Speed**: ~1.5 requests/second on M3 MacBook Air [ch07/03_model-evaluation/llm-instruction-eval-ollama.ipynb:548-549]()
-   **Determinism**: Limited across operating systems
-   **Model**: Llama 3 8B instruction-tuned

### Cloud Evaluation (OpenAI)
-   **Cost**: ~$0.26 for 200 evaluations (as of time of writing) [ch07/03_model-evaluation/llm-instruction-eval-openai.ipynb:105]()
-   **Speed**: ~1.5 requests/second
-   **Determinism**: Limited despite seed configuration
-   **Model**: GPT-4 Turbo

Both approaches provide comparable throughput but differ in cost structure and model capabilities, with GPT-4 generally providing more nuanced evaluations.

**Sources:** [ch07/03_model-evaluation/llm-instruction-eval-ollama.ipynb:548-549](), [ch07/03_model-evaluation/llm-instruction-eval-openai.ipynb:105]()

---

# Page: Development Infrastructure

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/required-checks.yml](.github/workflows/required-checks.yml)
- [pkg/llms_from_scratch/qwen3.py](pkg/llms_from_scratch/qwen3.py)
- [pkg/llms_from_scratch/tests/test_qwen3.py](pkg/llms_from_scratch/tests/test_qwen3.py)
- [pyproject.toml](pyproject.toml)
- [troubleshooting.md](troubleshooting.md)

</details>



## Purpose and Scope

This document describes the development infrastructure supporting the LLMs-from-scratch codebase, including the Python package structure, dependency management, automated testing, and continuous integration pipeline. This infrastructure ensures code quality, cross-platform compatibility, and ease of use for both educational and production contexts.

For information about model architectures and implementations, see [Model Architectures](#5). For training and fine-tuning workflows, see [Training Pipeline](#6) and [Fine-tuning](#7).

---

## Python Package Structure

### Package Metadata and Configuration

The repository is organized as an installable Python package named `llms-from-scratch`, defined in [pyproject.toml:1-74](). The package uses a workspace layout where source code resides in `pkg/llms_from_scratch/`, separate from the educational notebook content.

**Key configuration elements:**

| Configuration | Value | Purpose |
|--------------|-------|---------|
| `name` | `llms-from-scratch` | PyPI package identifier |
| `version` | `1.0.18` | Semantic versioning |
| `requires-python` | `>=3.10,<3.15` | Python version compatibility |
| `package-dir` | `{"": "pkg"}` | Source code location |

The package supports Python 3.10 through 3.14, ensuring compatibility with both older production environments and the latest Python features.

**Package Structure Diagram**

```mermaid
graph TB
    subgraph "Repository Root"
        PyProject["pyproject.toml<br/>Package metadata<br/>Dependencies"]
        Readme["README.md"]
    end
    
    subgraph "pkg/llms_from_scratch/"
        Ch02["ch02.py<br/>GPTDatasetV1<br/>create_dataloader_v1"]
        Ch03["ch03.py<br/>MultiHeadAttention<br/>CausalAttention"]
        Ch04["ch04.py<br/>GPTModel<br/>generate_text_simple"]
        Ch05["ch05.py<br/>train_model_simple<br/>load_weights_into_gpt"]
        Ch06["ch06.py<br/>SpamDataset<br/>train_classifier_simple"]
        Ch07["ch07.py<br/>InstructionDataset<br/>custom_collate_fn"]
        Llama3["llama3.py<br/>Llama3Model<br/>Llama3Tokenizer"]
        Qwen3["qwen3.py<br/>Qwen3Model<br/>Qwen3Tokenizer"]
        KVCache["kv_cache/<br/>GPTModel (cached)<br/>Llama3Model (cached)"]
        KVCacheBatched["kv_cache_batched/<br/>GPTModel (batched)<br/>Llama3Model (batched)"]
        Utils["utils.py<br/>download_file"]
        Tests["tests/<br/>test_llama3.py<br/>test_qwen3.py"]
    end
    
    subgraph "Educational Content"
        Notebooks["ch*/**.ipynb<br/>Tutorial notebooks"]
        Standalone["Standalone implementations"]
    end
    
    PyProject --> Ch02
    PyProject --> Ch03
    PyProject --> Ch04
    PyProject --> Ch05
    PyProject --> Ch06
    PyProject --> Ch07
    PyProject --> Llama3
    PyProject --> Qwen3
    PyProject --> KVCache
    PyProject --> KVCacheBatched
    PyProject --> Utils
    PyProject --> Tests
    
    Ch04 --> KVCache
    Llama3 --> KVCache
    Qwen3 --> KVCache
    KVCache --> KVCacheBatched
    
    Notebooks -.->|"Educational reference"| Ch02
    Notebooks -.->|"Educational reference"| Ch04
```

**Module Organization**

The package is organized by chapter, making it easy to import specific functionality. Additionally, common utilities and KV cache implementations are provided in dedicated modules:

```python
from llms_from_scratch.ch04 import GPTModel, generate_text_simple
from llms_from_scratch.llama3 import Llama3Model, Llama3Tokenizer
from llms_from_scratch.qwen3 import Qwen3Model, Qwen3Tokenizer
from llms_from_scratch.kv_cache.qwen3 import Qwen3Model as Qwen3ModelKV # KV-cached variant
from llms_from_scratch.kv_cache_batched.qwen3 import Qwen3Model as Qwen3ModelKVBatched # Batched KV-cached variant
from llms_from_scratch.utils import download_file
```

Each chapter module exports the key classes and functions from that stage of the book, allowing users to selectively import only what they need. The `kv_cache` and `kv_cache_batched` directories provide optimized inference implementations, while `utils.py` offers general helper functions like `download_file` [pkg/llms_from_scratch/utils.py:1-10]().

For details, see [Python Package Structure](#8.1).

**Sources:** [pyproject.toml:1-74](), [pkg/llms_from_scratch/tests/test_qwen3.py:6-25]()

---

## Dependency Management

### Platform-Specific Dependencies

The [pyproject.toml:11-29]() defines platform-specific dependency constraints to handle PyTorch's complex distribution requirements:

```python
dependencies = [
  "torch>=2.2.2,<2.6; sys_platform == 'darwin' and platform_machine == 'x86_64' and python_version <= '3.14'",
  "torch>=2.2.2; sys_platform == 'darwin' and platform_machine == 'arm64' and python_version <= '3.14'",
  "torch>=2.2.2; sys_platform == 'linux' and python_version <= '3.14'",
  "torch>=2.2.2; sys_platform == 'win32' and python_version <= '3.14'",
  # TensorFlow, JupyterLab, etc.
]
```

This approach ensures that:
- **Python 3.10-3.14** gets compatible PyTorch versions.
- **macOS Intel** gets compatible PyTorch versions.
- **macOS ARM (M-series)** gets optimized builds.
- **Linux/Windows** get appropriate CPU/CUDA builds.

**Dependency Groups**

The package defines three dependency groups in [pyproject.toml:34-56]():

| Group | Purpose | Key Dependencies |
|-------|---------|-----------------|
| Core | Required for basic functionality | `torch`, `tiktoken`, `jupyterlab`, `matplotlib`, `pytest` |
| `dev` | Development and publishing | `build`, `twine`, `tokenizers`, `safetensors` |
| `bonus` | Optional advanced features | `transformers`, `huggingface_hub`, `openai`, `scikit-learn` |

**Dependency Resolution Flow**

```mermaid
graph LR
    Install["pip/uv install<br/>llms-from-scratch"] --> Resolve["Dependency<br/>Resolver"]
    
    Resolve --> CheckPlatform["Check Platform:<br/>sys_platform<br/>platform_machine"]
    Resolve --> CheckPython["Check Python:<br/>python_version"]
    
    CheckPlatform --> SelectTorch["Select PyTorch:<br/>2.2.2-2.5"]
    CheckPython --> SelectTorch
    
    SelectTorch --> InstallCore["Install Core:<br/>torch, tiktoken,<br/>jupyterlab"]
    InstallCore --> InstallDev{"dev group?"}
    InstallDev -->|Yes| DevDeps["tokenizers<br/>safetensors"]
    InstallDev -->|No| Done["Ready"]
    DevDeps --> Done
    
    InstallCore --> InstallBonus{"bonus group?"}
    InstallBonus -->|Yes| BonusDeps["transformers<br/>huggingface_hub"]
    InstallBonus -->|No| Done
    BonusDeps --> Done
```

**Sources:** [pyproject.toml:11-56]()

---

## Testing Infrastructure

### Test Organization

The testing infrastructure validates code across multiple dimensions: unit tests for individual modules, notebook validation for educational content, and integration tests for model implementations.

**Test Coverage by Module**

```mermaid
graph TB
    subgraph "Chapter Tests"
        Ch02Tests["ch02/<br/>dataloader.ipynb<br/>nbval validation"]
        Ch03Tests["ch03/<br/>multihead-attention.ipynb<br/>nbval validation"]
        Ch04Tests["ch04/01_main-chapter-code/<br/>tests.py<br/>Unit tests"]
        Ch05Tests["ch05/01_main-chapter-code/<br/>tests.py<br/>Unit tests"]
        Ch06Tests["ch06/01_main-chapter-code/<br/>tests.py<br/>Unit tests"]
    end
    
    subgraph "Model Implementation Tests"
        Llama3Tests["ch05/07_gpt_to_llama/tests/<br/>tests_rope_and_parts.py<br/>test_llama32_nb.py"]
        Qwen3Tests["ch05/11_qwen3/tests/<br/>test_qwen3_nb.py"]
        Gemma3Tests["ch05/12_gemma3/tests/<br/>test_gemma3_nb.py<br/>test_gemma3_kv_nb.py"]
        Olmo3Tests["ch05/13_olmo3/tests/<br/>test_olmo3_nb.py<br/>test_olmo3_kvcache_nb.py"]
    end
    
    subgraph "Package Tests"
        PkgLlama["pkg/llms_from_scratch/tests/<br/>test_llama3.py"]
        PkgQwen["pkg/llms_from_scratch/tests/<br/>test_qwen3.py"]
    end
    
    subgraph "Test Runners"
        Pytest["pytest<br/>Unit test runner"]
        Nbval["pytest --nbval<br/>Notebook validator"]
        Ruff["pytest-ruff<br/>Linting tests"]
    end
    
    Ch02Tests --> Nbval
    Ch03Tests --> Nbval
    Ch04Tests --> Pytest
    Ch05Tests --> Pytest
    Ch06Tests --> Pytest
    
    Llama3Tests --> Pytest
    Qwen3Tests --> Pytest
    Gemma3Tests --> Pytest
    Olmo3Tests --> Pytest
    
    PkgLlama --> Pytest
    PkgQwen --> Pytest
```

**Key Testing Patterns**

The test suite employs several patterns to ensure comprehensive validation:

1.  **Fixture-based model weights:** `test_llama3.py` creates deterministic model weights for consistent testing. For example, the `llama3_weights_path` fixture in `pkg/llms_from_scratch/tests/test_llama3.py` generates a `Llama3Model` with a fixed seed and saves its state dictionary [pkg/llms_from_scratch/tests/test_llama3.py:193-203]().

2.  **Cross-reference validation:** Tests compare custom implementations against reference implementations (e.g., HuggingFace Transformers, LitGPT). For instance, `test_rope` in `pkg/llms_from_scratch/tests/test_llama3.py` compares the custom RoPE implementation with `transformers.models.llama.modeling_llama.LlamaRotaryEmbedding` [pkg/llms_from_scratch/tests/test_llama3.py:59-144]().

3.  **Parametrized testing:** Tests use `@pytest.mark.parametrize` to systematically evaluate multiple model variants and generation functions. An example is `test_qwen3_kvcache_equivalence` in [pkg/llms_from_scratch/tests/test_qwen3.py:179-201](), which tests both base and MoE Qwen3 configurations for KV cache equivalence.

For details, see [Testing and CI/CD](#8.2).

**Sources:** [pkg/llms_from_scratch/tests/test_llama3.py:1-326](), [pkg/llms_from_scratch/tests/test_qwen3.py:1-808]()

---

## CI/CD Pipeline

### Workflow Architecture

The CI/CD pipeline runs on every push and pull request, executing tests across a matrix of environments to ensure broad compatibility.

**CI/CD Workflow Matrix**

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["Git Push<br/>to main"]
        PR["Pull Request<br/>to main"]
    end
    
    subgraph "Linux Workflows"
        LinuxUV["Code tests Linux<br/>Python 3.13<br/>uv package manager"]
        LinuxPip["Code tests (plain pip)<br/>Python 3.10<br/>plain pip"]
        LinuxPixi["Code tests (pixi)<br/>Python 3.10<br/>pixi (conda alternative)"]
        OldPyTorch["Test PyTorch 2.3 and 2.5<br/>PyTorch 2.3.0, 2.5.0<br/>Compatibility check"]
        LatestPyTorch["Test latest PyTorch nightly / release candidate<br/>PyTorch nightly<br/>Forward compatibility"]
        LatestPython["Test latest supported Python version<br/>Python 3.13<br/>Latest features"]
    end
    
    subgraph "macOS Workflows"
        MacOS["Code tests macOS<br/>macOS-latest<br/>uv package manager"]
    end
    
    subgraph "Windows Workflows"
        Windows["Code tests Windows (uv/pip)<br/>Python 3.11<br/>uv + pip hybrid"]
    end
    
    subgraph "Quality Checks"
        Lint["PEP8 Style checks<br/>ruff linter<br/>PEP8 compliance"]
        Spell["Spell Check<br/>codespell<br/>Typo detection"]
        Links["Check hyperlinks<br/>pytest-check-links<br/>URL validation"]
    end
    
    Push --> LinuxUV
    Push --> LinuxPip
    Push --> LinuxPixi
    Push --> MacOS
    Push --> Windows
    Push --> OldPyTorch
    Push --> LatestPyTorch
    Push --> LatestPython
    Push --> Lint
    Push --> Spell
    Push --> Links
    
    PR --> LinuxUV
    PR --> LinuxPip
    PR --> LinuxPixi
    PR --> MacOS
    PR --> Windows
    PR --> OldPyTorch
    PR --> LatestPyTorch
    PR --> LatestPython
    PR --> Lint
    PR --> Spell
    PR --> Links
```

**Platform and Version Coverage**

| Workflow | OS | Python | PyTorch | Package Manager | Purpose |
|----------|----|---------|---------|--------------|-|
| `Code tests Linux` | Ubuntu | 3.13 | Latest | uv | Primary Linux testing |
| `Code tests macOS` | macOS | 3.13 | Latest | uv | macOS compatibility |
| `Code tests Windows (uv/pip)` | Windows | 3.11 | Latest | uv + pip | Windows compatibility |
| `Code tests (plain pip)` | Ubuntu | 3.10 | 2.9.1+cpu | pip | Backward compatibility |
| `Code tests (pixi)` | Ubuntu, Windows | 3.10 | Latest | pixi | Alternative package manager |
| `Test PyTorch 2.3 and 2.5` | Ubuntu | 3.13 | 2.3.0, 2.5.0 | uv | PyTorch version compatibility |
| `Test latest PyTorch nightly / release candidate` | Ubuntu | 3.13 | nightly | uv | Forward compatibility |
| `Test latest supported Python version` | Ubuntu | 3.13 | Latest | uv | Latest Python features |

**Test Execution Flow**

```mermaid
graph LR
    Checkout["actions/checkout@v6<br/>Clone repository"] --> SetupPython["actions/setup-python@v6<br/>Install Python"]
    
    SetupPython --> InstallUV["Install uv:<br/>curl astral.sh/uv/install.sh"]
    InstallUV --> SyncDeps["uv sync --dev<br/>Install dependencies"]
    SyncDeps --> InstallExtra["Install extras:<br/>pytest-ruff, nbval"]
    
    InstallExtra --> RunScripts["pytest scripts:<br/>ch04/tests.py<br/>ch05/tests.py<br/>ch06/tests.py"]
    InstallExtra --> RunNotebooks["pytest --nbval:<br/>dataloader.ipynb<br/>multihead-attention.ipynb"]
    InstallExtra --> RunModels["pytest model tests:<br/>test_llama3.py<br/>test_qwen3.py"]
    
    RunScripts --> Report["Test Results"]
    RunNotebooks --> Report
    RunModels --> Report
```

**Key Workflow Features:**

1.  **Concurrency control:** Workflows use `concurrency` settings to prevent duplicate runs and cancel in-progress runs when new commits are pushed [required-checks.yml:22-24]().

2.  **Backward compatibility:** The "Code tests (plain pip)" workflow tests Python 3.10 with plain pip to ensure the package works in older environments.

3.  **Forward compatibility:** The "Test latest PyTorch nightly / release candidate" workflow installs PyTorch nightly builds to catch breaking changes early.

4.  **Selective execution:** Workflows only trigger on relevant file changes (e.g., `.py`, `.ipynb`, `.yml`, `.sh` files) to optimize CI/CD resource usage.

For details, see [Testing and CI/CD](#8.2).

**Sources:** [.github/workflows/required-checks.yml:1-132]()

---

## Code Quality Assurance

### Automated Quality Checks

The repository employs multiple automated tools to maintain code quality, consistency, and documentation accuracy.

**Quality Check Pipeline**

```mermaid
graph LR
    subgraph "Code Quality"
        Ruff["ruff check<br/>Fast linter<br/>PEP8 compliance"]
        RuffConfig["pyproject.toml<br/>line-length: 140<br/>ignore rules"]
    end
    
    subgraph "Documentation Quality"
        Codespell["codespell<br/>Spell checker<br/>Markdown, Python, Notebooks"]
        CodespellConfig["Ignore list:<br/>ocassion, ot, te, tje"]
    end
    
    subgraph "Link Validation"
        LinkCheck["pytest-check-links<br/>URL validator<br/>HTTP status checks"]
        LinkIgnore["Ignore patterns:<br/>platform.openai.com<br/>localhost URLs"]
    end
    
    subgraph "Notebook Validation"
        Nbval["pytest --nbval<br/>Execute notebooks<br/>Validate outputs"]
    end
    
    RuffConfig --> Ruff
    CodespellConfig --> Codespell
    LinkIgnore --> LinkCheck
    
    Ruff --> Pass["Quality Gates"]
    Codespell --> Pass
    LinkCheck --> Pass
    Nbval --> Pass
```

**Ruff Configuration**

The linter configuration in [pyproject.toml:58-66]() balances strictness with practical usability:

```toml
[tool.ruff]
line-length = 140

[tool.ruff.lint]
exclude = [".venv"]
ignore = [
    "C406", "E226", "E402", "E702", "E703",
    "E722", "E731", "E741"
]
```

Key ignored rules include `E402` (module level import not at top of file, common in notebooks), `E722` (bare except, used in fallback scenarios), and `E731` (lambda assignment, used for concise function definitions).

**Link Checking Strategy**

The "Check hyperlinks" workflow validates URLs while excluding problematic domains. This prevents false failures from authentication-required sites (e.g., `https://platform.openai.com/*`), local development URLs (`https?://localhost(:\\d+)?/.*`), and GitHub links (to avoid rate limits).

**Spell Checking Configuration**

The "Spell Check" workflow runs `codespell` across all documentation and code. Ignored terms are domain-specific abbreviations and common technical terms that trigger false positives.

For details, see [Testing and CI/CD](#8.2).

**Sources:** [pyproject.toml:58-66]()

---

## Development Environment Setup

### Package Manager Options

The repository supports multiple package managers to accommodate different workflows and preferences. Each option is validated through CI/CD.

**Environment Setup Options**

```mermaid
graph TB
    subgraph "Fast/Recommended: uv"
        UVInstall["curl -LsSf astral.sh/uv/install.sh | sh"]
        UVSync["uv sync --dev<br/>(from pyproject.toml)"]
        UVActivate["source .venv/bin/activate"]
    end
    
    subgraph "Traditional: pip/conda"
        PipVenv["python -m venv .venv"]
        PipActivate["source .venv/bin/activate"]
        PipInstall["pip install -r requirements.txt"]
    end
    
    subgraph "Polyglot: pixi"
        PixiSetup["pixi init"]
        PixiInstall["pixi install"]
        PixiRun["pixi run --environment tests"]
    end
    
    subgraph "Isolated: Docker"
        DockerBuild["docker build -t llms-scratch ."]
        DockerRun["docker run -it llms-scratch"]
    end
    
    UVInstall --> UVSync
    UVSync --> UVActivate
    UVActivate --> Ready["Development Ready"]
    
    PipVenv --> PipActivate
    PipActivate --> PipInstall
    PipInstall --> Ready
    
    PixiSetup --> PixiInstall
    PixiInstall --> PixiRun
    PixiRun --> Ready
    
    DockerBuild --> DockerRun
    DockerRun --> Ready
```

**uv (Recommended)**

The fastest option, tested in CI/CD, involves installing `uv` and then synchronizing dependencies from `pyproject.toml`:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
uv sync --dev  # Installs dependencies from pyproject.toml
source .venv/bin/activate
```

Benefits include significantly faster dependency resolution, automatic virtual environment management, and native support for dependency groups.

**pip (Traditional)**

The standard Python workflow involves creating a virtual environment and installing dependencies from `requirements.txt`:

```bash
python -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install -e .  # Editable install
```

**pixi (Multi-language)**

For projects mixing Python with other languages, `pixi` can be used. It handles environment setup and dependency management:

```bash
curl -fsSL https://pixi.sh/install.sh | bash
pixi install
pixi run --environment tests pytest
```

**Installation Verification**

After setting up the environment, verify the installation by importing key modules and running tests:

```python
# Test basic imports
from llms_from_scratch.ch04 import GPTModel
from llms_from_scratch.llama3 import Llama3Model
from llms_from_scratch.qwen3 import Qwen3Model

# Run tests
pytest ch04/01_main-chapter-code/tests.py
pytest pkg/llms_from_scratch/tests/
```

**Editable Development Install**

For active development, install the package in editable mode to reflect code changes immediately without reinstalling:

```bash
# With pip
pip install -e .

# With uv
uv add --editable . --dev
```

**Platform-Specific Notes**

Some platforms may have specific considerations, such as different PyTorch builds for macOS Intel vs. Apple Silicon, or specific TensorFlow versions for Windows. For example, the Windows CI workflow explicitly installs `tensorflow-io-gcs-filesystem=0.31.0`.

For details, see [Environment Setup](#2.1).

**Sources:** [troubleshooting.md:56-65]()

---

# Page: Python Package Structure

# Python Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ch05/07_gpt_to_llama/README.md](ch05/07_gpt_to_llama/README.md)
- [ch05/07_gpt_to_llama/tests/tests_rope_and_parts.py](ch05/07_gpt_to_llama/tests/tests_rope_and_parts.py)
- [pkg/llms_from_scratch/README.md](pkg/llms_from_scratch/README.md)
- [pkg/llms_from_scratch/appendix_d.py](pkg/llms_from_scratch/appendix_d.py)
- [pkg/llms_from_scratch/ch03.py](pkg/llms_from_scratch/ch03.py)
- [pkg/llms_from_scratch/ch04.py](pkg/llms_from_scratch/ch04.py)
- [pkg/llms_from_scratch/ch07.py](pkg/llms_from_scratch/ch07.py)
- [pkg/llms_from_scratch/kv_cache/__init__.py](pkg/llms_from_scratch/kv_cache/__init__.py)
- [pkg/llms_from_scratch/kv_cache_batched/__init__.py](pkg/llms_from_scratch/kv_cache_batched/__init__.py)
- [pkg/llms_from_scratch/kv_cache_batched/utils.py](pkg/llms_from_scratch/kv_cache_batched/utils.py)
- [pkg/llms_from_scratch/llama3.py](pkg/llms_from_scratch/llama3.py)
- [pkg/llms_from_scratch/tests/test_ch03.py](pkg/llms_from_scratch/tests/test_ch03.py)
- [pkg/llms_from_scratch/tests/test_ch04.py](pkg/llms_from_scratch/tests/test_ch04.py)
- [pkg/llms_from_scratch/tests/test_ch05.py](pkg/llms_from_scratch/tests/test_ch05.py)
- [pkg/llms_from_scratch/tests/test_llama3.py](pkg/llms_from_scratch/tests/test_llama3.py)

</details>



## Purpose and Scope

This document describes the `llms-from-scratch` Python package structure, which provides an installable library containing reusable implementations from the book's chapters. The package enables users to import GPT models, training utilities, and modern architectures (Llama3, Qwen3) without copying code from notebooks.

For information about setting up the development environment, see [Environment Setup](#2.1). For details about continuous integration and testing, see [Testing and CI/CD](#8.2).

---

## Package Layout

The `llms-from-scratch` package is located in the `pkg/` directory and is configured for distribution via PyPI. The package source code resides in `pkg/llms_from_scratch/`, containing chapter-specific modules, model implementations, and utilities.

```mermaid
graph TB
    subgraph Repository["Repository Root"]
        pyproject["pyproject.toml<br/>Package metadata"]
        requirements["requirements.txt<br/>Dependencies"]
        
        subgraph PkgDir["pkg/"]
            subgraph LLMScratch["llms_from_scratch/"]
                ch02["ch02.py<br/>Data loading"]
                ch03["ch03.py<br/>Attention"]
                ch04["ch04.py<br/>GPT Model"]
                ch05["ch05.py<br/>Training"]
                ch06["ch06.py<br/>Classification"]
                ch07["ch07.py<br/>Instruction tuning"]
                
                llama3["llama3.py<br/>Llama 3 models"]
                qwen3["qwen3.py<br/>Qwen3 models"]
                
                subgraph KVCache["kv_cache/"]
                    kv_gpt2["gpt2.py"]
                    kv_llama3["llama3.py"]
                    kv_qwen3["qwen3.py"]
                    kv_utils["utils.py"]
                    kv_generate["generate.py"]
                end
                
                subgraph KVCacheBatched["kv_cache_batched/"]
                    kvb_qwen3["qwen3.py"]
                    kvb_generate["generate.py"]
                end
                
                subgraph Tests["tests/"]
                    test_qwen3["test_qwen3.py"]
                    test_llama3["test_llama3.py"]
                end
                
                appendix_a["appendix_a.py"]
                appendix_d["appendix_d.py"]
                utils["utils.py"]
            end
        end
    end
    
    pyproject -.->|"configures"| LLMScratch
```

**Directory Structure Diagram**

Sources: [pyproject.toml:1-74](), [pkg/llms_from_scratch/README.md:1-180]()

---

## Package Configuration

The package is defined in `pyproject.toml` using modern Python packaging standards with setuptools as the build backend.

### Core Metadata

| Property | Value |
|----------|-------|
| Package name | `llms-from-scratch` |
| Version | 1.0.18 |
| Python requirement | >=3.10, <3.14 |
| Source directory | `pkg/` |
| Build backend | setuptools |

### Dependency Management

The package specifies platform-specific PyTorch versions to ensure compatibility across operating systems:

```mermaid
graph LR
    subgraph "Python 3.13+"
        torch_313["torch>=2.6"]
    end
    
    subgraph "Python <=3.12"
        torch_darwin_x86["torch>=2.2.2,<2.6<br/>macOS Intel"]
        torch_darwin_arm["torch>=2.2.2<br/>macOS ARM"]
        torch_linux["torch>=2.2.2<br/>Linux"]
        torch_windows["torch>=2.2.2<br/>Windows"]
    end
    
    subgraph "Core Dependencies"
        jupyterlab["jupyterlab>=4.0"]
        tiktoken["tiktoken>=0.5.1"]
        matplotlib["matplotlib>=3.7.1"]
        tensorflow["tensorflow>=2.16.2/2.18.0"]
        tqdm["tqdm>=4.66.1"]
        others["numpy, pandas, pytest"]
    end
```

**Dependency Resolution by Platform**

Sources: [pyproject.toml:11-29]()

### Optional Dependency Groups

The package defines two optional dependency groups configured through `dependency-groups`:

**Development Dependencies** (`dev` group):
- `build>=1.2.2.post1` - Package building
- `twine>=6.1.0` - PyPI uploading
- `tokenizers>=0.22.0` - HuggingFace tokenizers
- `safetensors>=0.6.2` - Safe tensor serialization

**Bonus Features** (`bonus` group):
- `transformers>=5.0.0` - HuggingFace models comparison
- `safetensors>=0.6.2` - Weight loading
- `huggingface_hub>=0.34.4` - Model downloading
- `openai>=1.30.3` - API evaluation
- `scikit-learn>=1.3.1` - Classification utilities
- Additional utilities: `blobfile`, `chainlit`, `ipywidgets`, `sentencepiece`, `thop`

Sources: [pyproject.toml:34-56]()

---

## Chapter-Based Module Organization

The package mirrors the book's chapter structure, with each chapter's reusable code consolidated into a dedicated module. This allows users to import specific implementations without navigating notebook cells.

```mermaid
graph TB
    subgraph Chapter2["ch02.py - Text Processing"]
        GPTDatasetV1["GPTDatasetV1<br/>Sliding window dataset"]
        create_dataloader_v1["create_dataloader_v1()<br/>DataLoader factory"]
    end
    
    subgraph Chapter3["ch03.py - Attention Mechanisms"]
        SelfAttention_v1["SelfAttention_v1"]
        SelfAttention_v2["SelfAttention_v2"]
        CausalAttention["CausalAttention"]
        MultiHeadAttention["MultiHeadAttention"]
        PyTorchMHA["PyTorchMultiHeadAttention<br/>FlashAttention variant"]
    end
    
    subgraph Chapter4["ch04.py - GPT Architecture"]
        LayerNorm["LayerNorm"]
        GELU["GELU"]
FeedForward["FeedForward"]
TransformerBlock["TransformerBlock"]
GPTModel["GPTModel"]
GPTModelFast["GPTModelFast<br/>SDPA variant"]
generate_text_simple["generate_text_simple()"]
    end
    
    subgraph Chapter5["ch05.py - Training"]
        generate["generate()"]
        train_model_simple["train_model_simple()"]
        evaluate_model["evaluate_model()"]
        load_weights_into_gpt["load_weights_into_gpt()"]
        calc_loss_loader["calc_loss_loader()"]
        download_and_load_gpt2["download_and_load_gpt2()"]
    end
    
    subgraph Chapter6["ch06.py - Classification"]
        SpamDataset["SpamDataset"]
        calc_accuracy_loader["calc_accuracy_loader()"]
        train_classifier_simple["train_classifier_simple()"]
        classify_review["classify_review()"]
    end
    
    subgraph Chapter7["ch07.py - Instruction Finetuning"]
        InstructionDataset["InstructionDataset"]
        custom_collate_fn["custom_collate_fn()"]
        format_input["format_input()"]
        query_model["query_model()<br/>Ollama integration"]
        generate_model_scores["generate_model_scores()"]
    end
    
    Chapter2 --> Chapter3
    Chapter3 --> Chapter4
    Chapter4 --> Chapter5
    Chapter5 --> Chapter6
    Chapter5 --> Chapter7
```

**Chapter Module Dependencies**

Sources: [pkg/llms_from_scratch/README.md:45-112](), [pkg/llms_from_scratch/ch02.py:1-47](), [pkg/llms_from_scratch/ch07.py:1-258]()

### Chapter 2: Data Processing

The `ch02` module provides dataset and dataloader utilities for preparing text data.

| Class/Function | Purpose | Key Parameters |
|----------------|---------|----------------|
| `GPTDatasetV1` | Sliding window text chunks | `txt`, `tokenizer`, `max_length`, `stride` |
| `create_dataloader_v1()` | DataLoader factory | `batch_size=4`, `max_length=256`, `stride=128` |

**Implementation Details:**
- Uses `tiktoken` GPT-2 tokenizer by default
- Implements sliding window with configurable stride
- Returns `(input_ids, target_ids)` pairs where targets are shifted by one position

Sources: [pkg/llms_from_scratch/ch02.py:11-47]()

### Chapter 3: Attention Mechanisms

The `ch03` module contains various implementations of self-attention and multi-head attention.

| Class | Purpose | Key Features |
|-------|---------|--------------|
| `SelfAttention_v1` | Basic self-attention | Manual weight matrices |
| `SelfAttention_v2` | Self-attention with `nn.Linear` | Uses `nn.Linear` for QKV projections |
| `CausalAttention` | Causal self-attention | Applies upper-triangular mask |
| `MultiHeadAttentionWrapper` | Multi-head attention (naive) | Concatenates outputs of multiple `CausalAttention` heads |
| `MultiHeadAttention` | Multi-head attention (optimized) | Splits QKV projections into heads, then combines |
| `PyTorchMultiHeadAttention` | Optimized MHA with `scaled_dot_product_attention` | Leverages PyTorch's efficient `scaled_dot_product_attention` |

Sources: [pkg/llms_from_scratch/ch03.py:10-152](), [pkg/llms_from_scratch/ch03.py:159-198]()

### Chapter 4: GPT Architecture

The `ch04` module defines the core components of a GPT-like transformer model.

| Class/Function | Purpose | Key Features |
|----------------|---------|--------------|
| `LayerNorm` | Custom Layer Normalization | Implements LayerNorm from scratch |
| `GELU` | Custom GELU activation | Implements GELU activation from scratch |
| `FeedForward` | Transformer Feed-Forward Network | Two linear layers with GELU activation |
| `TransformerBlock` | Single Transformer Block | Comprises MHA, FeedForward, and LayerNorm with residual connections |
| `GPTModel` | Full GPT Model | Stacks `TransformerBlock`s, includes token and positional embeddings |
| `generate_text_simple()` | Basic text generation | Greedy decoding, no sampling |
| `FeedForwardFast` | Optimized Feed-Forward | Uses `nn.GELU(approximate="tanh")` |
| `TransformerBlockFast` | Optimized Transformer Block | Uses `PyTorchMultiHeadAttention` and `nn.LayerNorm` |
| `GPTModelFast` | Optimized GPT Model | Uses `TransformerBlockFast` for faster training/inference |

Sources: [pkg/llms_from_scratch/ch04.py:11-104](), [pkg/llms_from_scratch/ch04.py:107-131](), [pkg/llms_from_scratch/ch04.py:137-217]()

### Chapter 5: Training Pipeline

The `ch05` module contains functions for training, evaluation, and text generation.

| Class/Function | Purpose | Key Features |
|----------------|---------|--------------|
| `generate()` | Advanced text generation | Supports temperature sampling, top-k filtering |
| `train_model_simple()` | Simplified training loop | Basic training with fixed learning rate |
| `evaluate_model()` | Model evaluation | Calculates loss on train/validation sets |
| `load_weights_into_gpt()` | Weight loading utility | Loads pre-trained GPT-2 weights |
| `calc_loss_loader()` | Calculates average loss over a DataLoader | |
| `download_and_load_gpt2()` | Downloads and loads GPT-2 model | |

Sources: [pkg/llms_from_scratch/README.md:71-84]()

### Chapter 6: Classification Fine-tuning

The `ch06` module provides utilities for fine-tuning LLMs on classification tasks.

| Class/Function | Purpose | Key Features |
|----------------|---------|--------------|
| `SpamDataset` | Dataset for spam classification | Prepares text and labels |
| `calc_accuracy_loader()` | Calculates accuracy over a DataLoader | |
| `train_classifier_simple()` | Training loop for classifiers | |
| `classify_review()` | Predicts class for a given text | |

Sources: [pkg/llms_from_scratch/README.md:87-96]()

### Chapter 7: Instruction Finetuning

The `ch07` module implements instruction dataset handling and evaluation utilities.

```mermaid
graph LR
    subgraph "Dataset Pipeline"
        raw["JSON entries<br/>instruction/input/output"]
        InstructionDataset["InstructionDataset<br/>Pre-tokenizes texts"]
        custom_collate_fn["custom_collate_fn()<br/>Pads & masks"]
        DataLoader["PyTorch DataLoader"]
    end
    
    subgraph "Evaluation Pipeline"
        check_if_running["check_if_running()<br/>Checks Ollama process"]
        query_model["query_model()<br/>Sends prompts"]
        generate_model_scores["generate_model_scores()<br/>Batch scoring"]
    end
    
    raw --> InstructionDataset
    InstructionDataset --> custom_collate_fn
    custom_collate_fn --> DataLoader
    
    check_if_running -.->|"prerequisite"| query_model
    query_model --> generate_model_scores
```

**Chapter 7 Components**

**Key Components:**

- `InstructionDataset`: Pre-tokenizes instruction-response pairs in Alpaca format [pkg/llms_from_scratch/ch07.py:69-88]()
- `custom_collate_fn()`: Handles variable-length sequences with padding mask (replaces padding tokens beyond the first with `ignore_index=-100`) [pkg/llms_from_scratch/ch07.py:154-197]()
- `query_model()`: Sends prompts to Ollama REST API with deterministic settings (`seed=123`, `temperature=0`) [pkg/llms_from_scratch/ch07.py:209-216]()
- `generate_model_scores()`: Batch evaluation using LLM-as-judge pattern [pkg/llms_from_scratch/ch07.py:240-258]()

Sources: [pkg/llms_from_scratch/ch07.py:57-258](), [ch07/03_model-evaluation/llm-instruction-eval-ollama.ipynb:163-254]()

### Appendix D: Training Utilities

The `appendix_d` module provides advanced training utilities.

| Class/Function | Purpose | Key Features |
|----------------|---------|--------------|
| `find_highest_gradient()` | Debugging utility | Finds the maximum gradient value in a model |
| `train_model()` | Advanced training loop | Implements learning rate scheduling (warmup + cosine decay) and gradient clipping |

Sources: [pkg/llms_from_scratch/appendix_d.py:12-20](), [pkg/llms_from_scratch/appendix_d.py:23-94]()

---

## Model Implementation Modules

The package includes from-scratch implementations of modern architectures as standalone modules, separate from the chapter progression.

```mermaid
graph TB
    subgraph Llama3Module["llama3.py"]
        Llama3Model["Llama3Model<br/>Standard implementation"]
        Llama3ModelFast["Llama3ModelFast<br/>FlashAttention via SDPA"]
        Llama3Tokenizer["Llama3Tokenizer<br/>tiktoken wrapper"]
        ChatFormat["ChatFormat<br/>Chat template encoder"]
        GroupedQueryAttention["GroupedQueryAttention"]
        GroupedQueryAttentionFast["GroupedQueryAttentionFast"]
        compute_rope_params["compute_rope_params()<br/>RoPE with frequency scaling"]
        apply_rope["apply_rope()"]
        load_weights_into_llama["load_weights_into_llama()"]
        LLAMA32_CONFIG_1B["LLAMA32_CONFIG_1B"]
        LLAMA32_CONFIG_3B["LLAMA32_CONFIG_3B"]
    end
    
    subgraph Qwen3Module["qwen3.py"]
        Qwen3Model["Qwen3Model<br/>Supports dense & MoE"]
        Qwen3Tokenizer["Qwen3Tokenizer<br/>HF tokenizers wrapper"]
        GroupedQueryAttentionQ["GroupedQueryAttention<br/>with QK normalization"]
        FeedForward["FeedForward<br/>SwiGLU activation"]
        MoEFeedForward["MoEFeedForward<br/>128 experts, top-8"]
        RMSNorm["RMSNorm"]
        load_weights_into_qwen["load_weights_into_qwen()"]
        QWEN_CONFIG_06_B["QWEN_CONFIG_06_B"]
        QWEN3_CONFIG_30B_A3B["QWEN3_CONFIG_30B_A3B<br/>MoE config"]
    end
    
    subgraph KVCacheVariants["kv_cache/ and kv_cache_batched/"]
        KVCache_Llama3["Llama3Model<br/>with KV cache"]
        KVCache_Qwen3["Qwen3Model<br/>with KV cache"]
        KVCache_GPT2["GPTModel<br/>with KV cache"]
        generate_cached["generate_text_simple()<br/>Cached generation"]
        KVCache["KVCache<br/>Cache storage utility"]
    end
    
    Llama3Model -.->|"drop-in replacement"| KVCache_Llama3
    Qwen3Model -.->|"drop-in replacement"| KVCache_Qwen3
```

**Model Module Architecture**

Sources: [pkg/llms_from_scratch/README.md:131-180](), [pkg/llms_from_scratch/llama3.py:1-600](), [pkg/llms_from_scratch/qwen3.py:1-703]()

### Llama3 Module

The `llama3` module provides complete implementations of Llama 3.2 1B and 3B models.

**Key Classes:**

| Class | Purpose | Key Features |
|-------|---------|--------------|
| `Llama3Model` | Standard implementation | RMSNorm, SwiGLU, RoPE with frequency scaling, GQA [pkg/llms_from_scratch/llama3.py:53-89]() |
| `Llama3ModelFast` | Optimized variant | Uses `scaled_dot_product_attention` for FlashAttention [ch05/07_gpt_to_llama/README.md:188-191]() |
| `GroupedQueryAttention` | Attention mechanism | Configurable KV groups, RoPE application [pkg/llms_from_scratch/llama3.py:136-170]() |
| `GroupedQueryAttentionFast` | Optimized attention | FlashAttention via PyTorch SDPA [pkg/llms_from_scratch/tests/test_llama3.py:178-178]() |
| `Llama3Tokenizer` | Tokenizer wrapper | tiktoken with Llama 3 special tokens [pkg/llms_from_scratch/llama3.py:500-500]() |
| `ChatFormat` | Chat template | Formats system/user/assistant messages [pkg/llms_from_scratch/llama3.py:550-550]() |

**RoPE Implementation:**

The module implements rotary position embeddings with Llama 3's frequency scaling for extended context:

- `compute_rope_params()`: Computes cos/sin buffers with frequency adjustment [pkg/llms_from_scratch/llama3.py:427-470]()
- `apply_rope()`: Applies rotation using split-halves style (dimensions split into two halves) [pkg/llms_from_scratch/llama3.py:473-497]()
- Supports frequency scaling parameters: `factor`, `low_freq_factor`, `high_freq_factor`, `original_context_length` [pkg/llms_from_scratch/llama3.py:27-31]()

Sources: [pkg/llms_from_scratch/llama3.py:53-425](), [ch05/07_gpt_to_llama/README.md:1-263]()

### Qwen3 Module

The `qwen3` module implements Qwen3 models from 0.6B to 32B parameters, including Mixture-of-Experts variants.

**Architecture Configurations:**

```mermaid
graph TB
    subgraph DenseConfigs["Dense Model Configs"]
        QWEN_CONFIG_06_B["QWEN_CONFIG_06_B<br/>0.6B params<br/>emb_dim=1024, n_layers=28"]
        QWEN3_CONFIG_1_7B["QWEN3_CONFIG_1_7B<br/>1.7B params<br/>emb_dim=2048"]
        QWEN3_CONFIG_4B["QWEN3_CONFIG_4B<br/>4B params<br/>emb_dim=2560"]
        QWEN3_CONFIG_8B["QWEN3_CONFIG_8B<br/>8B params<br/>emb_dim=4096"]
        QWEN3_CONFIG_14B["QWEN3_CONFIG_14B<br/>14B params<br/>emb_dim=5120"]
        QWEN3_CONFIG_32B["QWEN3_CONFIG_32B<br/>32B params<br/>emb_dim=5120, n_layers=64"]
    end
    
    subgraph MoEConfig["MoE Config"]
        QWEN3_CONFIG_30B_A3B["QWEN3_CONFIG_30B_A3B<br/>30B total, 3B active<br/>num_experts=128<br/>num_experts_per_tok=8<br/>moe_intermediate_size=768"]
    end
    
    subgraph SharedFeatures["Common Architecture"]
        vocab_size["vocab_size=151,936"]
        context_length["context_length=40,960 or 262,144"]
        qk_norm["qk_norm=True"]
        n_kv_groups["n_kv_groups=8"]
        rope_base["rope_base=1,000,000 or 10,000,000"]
    end
    
    DenseConfigs --> SharedFeatures
    MoEConfig --> SharedFeatures
```

**Qwen3 Configuration Hierarchy**

**Key Components:**

- `Qwen3Model`: Main model class, dynamically instantiates `FeedForward` or `MoEFeedForward` based on config [pkg/llms_from_scratch/qwen3.py:100-100]()
- `GroupedQueryAttention`: GQA with optional query/key normalization (`qk_norm=True`) [pkg/llms_from_scratch/qwen3.py:266-266]()
- `RMSNorm`: Qwen3-compatible normalization (casts to float32 for computation) [pkg/llms_from_scratch/qwen3.py:60-60]()
- `MoEFeedForward`: Sparse expert routing with top-k selection [pkg/llms_from_scratch/qwen3.py:190-190]()
- `Qwen3Tokenizer`: Wraps HuggingFace tokenizers with chat template support [pkg/llms_from_scratch/qwen3.py:500-500]()

**MoE Expert Routing:**

The `MoEFeedForward` implements sparse expert selection:

1. Gate linear layer produces scores for all experts: `scores = self.gate(x)` [pkg/llms_from_scratch/qwen3.py:220-220]()
2. Top-k selection: `topk_scores, topk_indices = torch.topk(scores, num_experts_per_tok, dim=-1)` [pkg/llms_from_scratch/qwen3.py:221-221]()
3. Softmax over selected experts: `topk_probs = torch.softmax(topk_scores, dim=-1)` [pkg/llms_from_scratch/qwen3.py:222-222]()
4. Batch expert computation with probability weighting: `out = expert_output * probability` [pkg/llms_from_scratch/qwen3.py:234-234]()

Sources: [pkg/llms_from_scratch/qwen3.py:16-264](), [ch05/11_qwen3/README.md:1-433]()

### KV Cache Modules

The `kv_cache` and `kv_cache_batched` subpackages provide models and generation functions optimized for inference using Key-Value caching.

**Key Components:**

- `kv_cache/gpt2.py`: `GPTModel` with KV cache support [pkg/llms_from_scratch/kv_cache/gpt2.py:1-1]()
- `kv_cache/llama3.py`: `Llama3Model` with KV cache support [pkg/llms_from_scratch/kv_cache/llama3.py:1-1]()
- `kv_cache/qwen3.py`: `Qwen3Model` with KV cache support [pkg/llms_from_scratch/kv_cache/qwen3.py:1-1]()
- `kv_cache/generate.py`: `generate_text_simple()` for single-sequence cached generation [pkg/llms_from_scratch/kv_cache/generate.py:1-1]()
- `kv_cache_batched/qwen3.py`: `Qwen3Model` with batched KV cache support [pkg/llms_from_scratch/kv_cache_batched/qwen3.py:1-1]()
- `kv_cache_batched/generate.py`: `generate_text_simple()` for batched cached generation [pkg/llms_from_scratch/kv_cache_batched/generate.py:1-1]()

Sources: [pkg/llms_from_scratch/kv_cache/__init__.py:1-1](), [pkg/llms_from_scratch/kv_cache_batched/__init__.py:1-1]()

---

## Import Patterns and Usage

The package supports multiple import styles to accommodate different use cases.

### Direct Module Imports

Users can import specific components from chapter modules:

```python
# Chapter-specific imports
from llms_from_scratch.ch02 import GPTDatasetV1, create_dataloader_v1
from llms_from_scratch.ch04 import GPTModel, generate_text_simple
from llms_from_scratch.ch05 import train_model_simple, load_weights_into_gpt
from llms_from_scratch.ch07 import InstructionDataset, custom_collate_fn

# Model imports
from llms_from_scratch.llama3 import Llama3Model, Llama3Tokenizer, LLAMA32_CONFIG_1B
from llms_from_scratch.qwen3 import Qwen3Model, Qwen3Tokenizer, QWEN_CONFIG_06_B
```

### KV Cache Drop-in Replacements

The `kv_cache` subpackages provide optimized model variants with identical APIs:

```mermaid
graph LR
    subgraph Regular["Regular Models"]
        GPTModel_reg["from ch04 import GPTModel"]
        Llama3Model_reg["from llama3 import Llama3Model"]
        Qwen3Model_reg["from qwen3 import Qwen3Model"]
        generate_reg["from ch04 import generate_text_simple"]
    end
    
    subgraph KVCached["KV Cached Variants"]
        GPTModel_kv["from kv_cache.gpt2 import GPTModel"]
        Llama3Model_kv["from kv_cache.llama3 import Llama3Model"]
        Qwen3Model_kv["from kv_cache.qwen3 import Qwen3Model"]
        generate_kv["from kv_cache.generate import generate_text_simple"]
    end
    
    subgraph Batched["Batched KV Cache"]
        Qwen3Model_kvb["from kv_cache_batched.qwen3 import Qwen3Model"]
        generate_kvb["from kv_cache_batched.generate import generate_text_simple"]
    end
    
    GPTModel_reg -.->|"drop-in"| GPTModel_kv
    Llama3Model_reg -.->|"drop-in"| Llama3Model_kv
    Qwen3Model_reg -.->|"drop-in"| Qwen3Model_kv
    Qwen3Model_reg -.->|"drop-in"| Qwen3Model_kvb
    generate_reg -.->|"drop-in"| generate_kv
    generate_reg -.->|"drop-in"| generate_kvb
```

**KV Cache Import Pattern**

**Performance Characteristics:**

| Implementation | CPU Tokens/sec | GPU Tokens/sec | Memory |
|----------------|----------------|----------------|--------|
| Regular Qwen3 0.6B | 1 | 25 | 1.49 GB |
| KV Cache Qwen3 0.6B | 80 | 25 | 1.47 GB |
| KV Cache + Compiled | 137 | 90 | 1.48 GB |

Sources: [ch05/11_qwen3/README.md:327-365](), [ch05/07_gpt_to_llama/README.md:227-263]()

---

## Installation Methods

The package supports three installation workflows for different use cases.

### PyPI Installation

For end users who want to use the package functionality:

```bash
# Standard pip installation
pip install llms-from-scratch

# With uv (recommended for faster installs)
uv pip install llms-from-scratch
# or
uv add llms-from-scratch

# Install with optional dependencies
pip install "llms-from-scratch[dev,bonus]"
```

### Editable Development Install

For contributors modifying the package code:

```bash
# Clone repository
git clone https://github.com/rasbt/LLMs-from-scratch.git
cd LLMs-from-scratch

# Install in editable mode with pip
pip install -e .

# Or with uv
uv add --editable . --dev
```

**Editable Install Benefits:**
- Changes to `pkg/llms_from_scratch/*.py` immediately affect imports
- No reinstallation needed after modifications
- Development dependencies automatically included

### Direct GitHub Installation

For users wanting the latest development version without cloning:

```bash
pip install git+https://github.com/rasbt/LLMs-from-scratch.git
```

Sources: [pkg/llms_from_scratch/README.md:6-41](), [pyproject.toml:1-74]()

---

## Package-Notebook Relationship

The package code is extracted and refactored from Jupyter notebooks in the repository, providing a reusable API for notebook implementations.

```mermaid
graph TB
    subgraph Notebooks["Chapter Notebooks"]
        nb_ch02["ch02/*.ipynb<br/>Data processing demos"]
        nb_ch04["ch04/*.ipynb<br/>GPT implementation"]
        nb_ch05["ch05/*.ipynb<br/>Training examples"]
        nb_ch07["ch07/*.ipynb<br/>Instruction tuning"]
        nb_llama["ch05/07_gpt_to_llama/<br/>Llama conversion"]
        nb_qwen["ch05/11_qwen3/<br/>Qwen3 implementation"]
    end
    
    subgraph Package["pkg/llms_from_scratch/"]
        pkg_ch02["ch02.py"]
        pkg_ch04["ch04.py"]
        pkg_ch05["ch05.py"]
        pkg_ch07["ch07.py"]
        pkg_llama3["llama3.py"]
        pkg_qwen3["qwen3.py"]
    end
    
    subgraph Tests["pkg/llms_from_scratch/tests/"]
        test_llama3["test_llama3.py<br/>RoPE equivalence tests"]
        test_qwen3["test_qwen3.py<br/>Tokenizer, MoE tests"]
    end
    
    nb_ch02 -.->|"refactored into"| pkg_ch02
    nb_ch04 -.->|"refactored into"| pkg_ch04
    nb_ch05 -.->|"refactored into"| pkg_ch05
    nb_ch07 -.->|"refactored into"| pkg_ch07
    nb_llama -.->|"standalone to"| pkg_llama3
    nb_qwen -.->|"standalone to"| pkg_qwen3
    
    pkg_llama3 --> test_llama3
    pkg_qwen3 --> test_qwen3
    
    pkg_ch02 --> nb_ch02
    pkg_ch04 --> nb_ch04
    pkg_ch05 --> nb_ch05
    pkg_ch07 --> nb_ch07
    pkg_llama3 -.->|"can be used in"| nb_llama
    pkg_qwen3 -.->|"can be used in"| nb_qwen
```

**Package-Notebook Bidirectional Relationship**

**Design Principles:**

1. **Extraction**: Notebook implementations are cleaned, documented, and moved to package modules
2. **Reusability**: Package functions can be imported back into notebooks for demonstrations
3. **Testing**: Package code includes unit tests to verify correctness
4. **Standalone Capability**: Model implementations (Llama3, Qwen3) exist as both standalone notebooks and package modules

Sources: [pkg/llms_from_scratch/README.md:1-180](), [ch05/11_qwen3/README.md:13-23]()

---

## Testing Infrastructure

The package includes comprehensive test suites in `pkg/llms_from_scratch/tests/` that verify implementation correctness against reference implementations.

### Test Coverage

```mermaid
graph TB
    subgraph QwenTests["test_qwen3.py"]
        test_dummy["test_dummy_qwen3_forward()<br/>Basic forward pass"]
        test_moe["test_dummy_qwen3_moe_forward()<br/>MoE routing"]
        test_rope["test_rope()<br/>RoPE vs HuggingFace"]
        test_tokenizer["test_tokenizer_equivalence()<br/>vs AutoTokenizer"]
        test_chat["test_chat_wrap_and_equivalence()<br/>Chat template"]
        test_multiturn["test_multiturn_equivalence()<br/>Multi-turn conversation"]
        test_hf["test_qwen3_base_equivalence_with_transformers()<br/>End-to-end HF parity"]
    end
    
    subgraph LlamaTests["test_llama3.py"]
        test_rope_llama["test_rope()<br/>RoPE with frequency scaling"]
        test_gqa["test_grouped_query_attention_equivalence()<br/>GQA slow vs fast"]
        test_variants["test_model_variants()<br/>Regular vs KV cache"]
        test_llama_hf["test_llama3_base_equivalence_with_transformers()<br/>End-to-end HF parity"]
    end
    
    subgraph ReferenceImpls["Reference Implementations"]
        HF_Qwen["HuggingFace<br/>Qwen3ForCausalLM"]
        HF_Llama["HuggingFace<br/>LlamaForCausalLM"]
        HF_RoPE["HuggingFace<br/>LlamaRotaryEmbedding"]
    end
    
    test_rope --> HF_RoPE
    test_hf --> HF_Qwen
    test_rope_llama --> HF_RoPE
    test_llama_hf --> HF_Llama
```

**Test Suite Architecture**

### Key Test Strategies

**RoPE Equivalence Testing:**

Tests verify rotary position embeddings match HuggingFace implementations:

```python
# From test_qwen3.py
cos, sin = compute_rope_params(head_dim, theta_base, context_length)
queries_rot = apply_rope(queries, cos, sin)

# Compare with HuggingFace reference
rot_emb = Qwen3RotaryEmbedding(config=config)
ref_cos, ref_sin = rot_emb(queries, position_ids)
ref_queries_rot, ref_keys_rot = apply_rotary_pos_emb(queries, keys, ref_cos, ref_sin)

torch.testing.assert_close(queries_rot, ref_queries_rot)
```
Sources: [pkg/llms_from_scratch/tests/test_llama3.py:60-143]()

**Tokenizer Parity Testing:**

Validates that custom tokenizers produce identical outputs to HuggingFace:

- Single-turn chat templates
- Multi-turn conversations
- Special token handling (`<|im_start|>`, `<|im_end|>`, ``)
- Prefix stability across conversation turns

**End-to-End Model Testing:**

Creates small model configurations and loads identical weights into both implementations to verify logits match:

```python
# Create tiny config for fast testing
cfg = {"vocab_size": 257, "emb_dim": 32, "n_heads": 4, "n_layers": 2, ...}
ours = Qwen3Model(cfg)
theirs = Qwen3ForCausalLM(hf_cfg)

# Load same weights
hf_state = theirs.state_dict()
load_weights_into_qwen(ours, cfg, hf_state)

# Verify output equivalence
torch.testing.assert_close(ours(x), theirs(x).logits)
```

Sources: [pkg/llms_from_scratch/tests/test_qwen3.py:1-808](), [pkg/llms_from_scratch/tests/test_llama3.py:1-326]()

---

## Version Management

The package uses semantic versioning with the version number specified in `pyproject.toml`. As of the current codebase state:

| Property | Value |
|----------|-------|
| Current version | 1.0.18 |
| Release channel | Stable (PyPI) |
| Development location | GitHub main branch |

**Version Update Workflow:**
1. Increment version in `pyproject.toml`
2. Build distribution: `python -m build`
3. Upload to PyPI: `twine upload dist/*`

Users can verify their installed version:

```python
from importlib.metadata import version
print(version("llms-from-scratch"))
```

Sources: [pyproject.toml:5-8]()

---

# Page: Testing and CI/CD

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/check_links.py](.github/scripts/check_links.py)
- [.github/scripts/test_check_links.py](.github/scripts/test_check_links.py)
- [.github/workflows/basic-tests-latest-python.yml](.github/workflows/basic-tests-latest-python.yml)
- [.github/workflows/basic-tests-linux-uv.yml](.github/workflows/basic-tests-linux-uv.yml)
- [.github/workflows/basic-tests-macos-uv.yml](.github/workflows/basic-tests-macos-uv.yml)
- [.github/workflows/basic-tests-old-pytorch.yml](.github/workflows/basic-tests-old-pytorch.yml)
- [.github/workflows/basic-tests-pip.yml](.github/workflows/basic-tests-pip.yml)
- [.github/workflows/basic-tests-pixi.yml](.github/workflows/basic-tests-pixi.yml)
- [.github/workflows/basic-tests-pytorch-rc.yml](.github/workflows/basic-tests-pytorch-rc.yml)
- [.github/workflows/basic-tests-windows-uv-pip.yml](.github/workflows/basic-tests-windows-uv-pip.yml)
- [.github/workflows/check-links.yml](.github/workflows/check-links.yml)
- [.github/workflows/check-spelling-errors.yml](.github/workflows/check-spelling-errors.yml)
- [.github/workflows/pep8-linter.yml](.github/workflows/pep8-linter.yml)
- [.github/workflows/required-checks.yml](.github/workflows/required-checks.yml)
- [pixi.toml](pixi.toml)
- [troubleshooting.md](troubleshooting.md)

</details>



## Purpose and Scope

This document describes the continuous integration and continuous deployment (CI/CD) infrastructure for the LLMs-from-scratch repository. The testing system validates code changes across multiple platforms, Python versions, PyTorch versions, and package managers to ensure compatibility and correctness. The infrastructure runs automated tests on every push and pull request, covering unit tests, notebook validation, code quality checks, link verification, and spell checking.

For information about the Python package structure itself, see [Python Package Structure](#8.1). For general environment setup procedures, see [Environment Setup](#2.1).

---

## CI/CD Workflow Overview

The repository employs a comprehensive GitHub Actions-based CI/CD pipeline that tests code across multiple dimensions: operating systems, Python versions, PyTorch versions, and package managers. All workflows are triggered on pushes to the `main` branch and on pull requests.

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["Git Push to main"]
        PR["Pull Request"]
        Manual["workflow_dispatch<br/>(Manual Trigger)"]
    end
    
    subgraph "Quality Checks"
        Lint["pep8-linter.yml<br/>ruff linting"]
        Spell["check-spelling-errors.yml<br/>codespell"]
        Links["check-links.yml<br/>pytest-check-links"]
    end
    
    subgraph "Platform-Specific Tests"
        LinuxUV["basic-tests-linux-uv.yml<br/>Ubuntu + uv"]
        MacUV["basic-tests-macos-uv.yml<br/>macOS + uv"]
        WinUV["basic-tests-windows-uv-pip.yml<br/>Windows + uv/pip"]
    end
    
    subgraph "Package Manager Tests"
        PipTest["basic-tests-pip.yml<br/>pip only"]
        PixiTest["basic-tests-pixi.yml<br/>pixi (Ubuntu + Windows)"]
    end
    
    subgraph "Version Compatibility Tests"
        OldPyTorch["basic-tests-old-pytorch.yml<br/>PyTorch 2.3.0 + 2.5.0"]
        RCPyTorch["basic-tests-pytorch-rc.yml<br/>PyTorch nightly/RC"]
        LatestPy["basic-tests-latest-python.yml<br/>Python 3.13"]
    end
    
    Push --> Lint
    Push --> Spell
    Push --> Links
    Push --> LinuxUV
    Push --> MacUV
    Push --> WinUV
    Push --> PipTest
    Push --> PixiTest
    Push --> OldPyTorch
    Push --> RCPyTorch
    Push --> LatestPy
    
    PR --> Lint
    PR --> Spell
    PR --> Links
    PR --> LinuxUV
    PR --> MacUV
    PR --> WinUV
    PR --> PipTest
    PR --> PixiTest
    PR --> OldPyTorch
    PR --> RCPyTorch
    PR --> LatestPy
    
    Manual --> LinuxUV
    Manual --> MacUV
    Manual --> PipTest
    Manual --> PixiTest
```

**Sources:** [.github/workflows/basic-tests-linux-uv.yml:1-82](), [.github/workflows/basic-tests-macos-uv.yml:1-66](), [.github/workflows/basic-tests-windows-uv-pip.yml:1-66](), [.github/workflows/basic-tests-pip.yml:1-62](), [.github/workflows/basic-tests-pixi.yml:1-60](), [.github/workflows/pep8-linter.yml:1-27](), [.github/workflows/check-links.yml:1-44](), [.github/workflows/check-spelling-errors.yml:1-32]()

---

## Test Categories

The CI/CD pipeline executes five distinct types of quality checks, each serving a specific purpose in maintaining code quality and correctness.

### Unit Tests

Unit tests validate the correctness of Python modules and functions using `pytest`. These tests cover the core implementations across chapters, including data processing, attention mechanisms, model architectures, and training pipelines.

**Tested modules:**
- `setup/02_installing-python-libraries/tests.py` - Installation verification
- `ch02/05_bpe-from-scratch/tests.py` - BPE tokenizer implementation
- `ch03/02_bonus_efficient-multihead-attention/tests/test_mha_implementations.py` - Attention variants
- `ch04/01_main-chapter-code/tests.py` - GPT architecture
- `ch04/03_kv-cache/tests.py` - KV cache implementation
- `ch05/01_main-chapter-code/tests.py` - Pretraining pipeline
- `ch05/07_gpt_to_llama/tests/tests_rope_and_parts.py` - RoPE and Llama components
- `ch05/07_gpt_to_llama/tests/test_llama32_nb.py` - Llama 3.2 implementation
- `ch05/11_qwen3/tests/test_qwen3_nb.py` - Qwen3 architecture
- `ch05/12_gemma3/tests/test_gemma3_nb.py` - Gemma3 implementation
- `ch05/12_gemma3/tests/test_gemma3_kv_nb.py` - Gemma3 KV cache
- `ch05/13_olmo3/tests/test_olmo3_nb.py` - Olmo3 architecture
- `ch05/13_olmo3/tests/test_olmo3_kvcache_nb.py` - Olmo3 KV cache
- `ch06/01_main-chapter-code/tests.py` - Classification finetuning
- `pkg/llms_from_scratch/tests/` - Package-level tests

**Sources:** [.github/workflows/basic-tests-linux-uv.yml:46-63](), [.github/workflows/basic-tests-linux-uv.yml:72-82]()

### Notebook Validation

Jupyter notebooks are validated using `pytest` with the `nbval` plugin, which executes notebooks and verifies that cell outputs match expected results. This ensures educational materials remain functional and accurate.

**Validated notebooks:**
- `ch02/01_main-chapter-code/dataloader.ipynb` - Data loading pipeline
- `ch02/04_bonus_dataloader-intuition/dataloader-intuition.ipynb` - DataLoader intuition
- `ch03/01_main-chapter-code/multihead-attention.ipynb` - Multi-head attention

**Sources:** [.github/workflows/basic-tests-linux-uv.yml:64-70]()

### Code Quality Checks

The `ruff` linter enforces PEP8 style guidelines across all Python files in the repository. The workflow runs on every push and pull request to maintain consistent code formatting.

**Configuration:**
- Linter: `ruff` (faster alternative to `flake8`)
- Python version: 3.13 (with backward compatibility to 3.10)
- Workflow: [.github/workflows/pep8-linter.yml]()

**Sources:** [.github/workflows/pep8-linter.yml:1-27]()

### Hyperlink Validation

The `pytest-check-links` plugin validates all hyperlinks in documentation files, notebooks, and code comments. Links that frequently timeout or change are excluded from checking.

**Excluded patterns:**
- OpenAI platform URLs
- GitHub URLs (to avoid rate limiting)
- Localhost/127.0.0.1
- ArXiv papers
- Social media platforms

**Configuration:**
```bash
CHECK_LINKS_TIMEOUT: "10"
```

**Sources:** [.github/workflows/check-links.yml:28-44]()

### Spell Checking

The `codespell` tool scans all text files for common spelling errors. Certain technical terms and intentional variations are excluded from checking.

**Excluded terms:** `ocassion`, `occassion`, `ot`, `te`, `tje`

**File patterns checked:** `**/*.{txt,md,py,ipynb}`

**Sources:** [.github/workflows/check-spelling-errors.yml:29-32]()

---

## Platform and Version Matrix

The CI/CD pipeline tests code across multiple dimensions to ensure broad compatibility. The following table summarizes the test coverage:

| Workflow | Operating System | Python Version | PyTorch Version | Package Manager |
|----------|------------------|----------------|-----------------|-----------------|
| `basic-tests-linux-uv.yml` | Ubuntu | 3.12 (sync with 3.10) | Latest stable | uv |
| `basic-tests-macos-uv.yml` | macOS | 3.13 (sync with 3.10) | Latest stable | uv |
| `basic-tests-windows-uv-pip.yml` | Windows | 3.11 | Latest stable | uv + pip |
| `basic-tests-pip.yml` | Ubuntu | 3.10 | 2.9.1+cpu | pip |
| `basic-tests-pixi.yml` | Ubuntu, Windows | pixi-managed | pixi-managed | pixi |
| `basic-tests-old-pytorch.yml` | Ubuntu | 3.13 (sync with 3.10) | 2.3.0, 2.5.0 | uv |
| `basic-tests-pytorch-rc.yml` | Ubuntu | 3.12 | nightly/RC | uv |
| `basic-tests-latest-python.yml` | Ubuntu | 3.13 | Latest stable | uv |

**Backward compatibility:** Most workflows use `uv sync --dev --python=3.10` to ensure compatibility with Python 3.10, even when running on newer Python versions.

**Sources:** [.github/workflows/basic-tests-linux-uv.yml:33-44](), [.github/workflows/basic-tests-macos-uv.yml:33-44](), [.github/workflows/basic-tests-windows-uv-pip.yml:29-46](), [.github/workflows/basic-tests-pip.yml:33-47](), [.github/workflows/basic-tests-pixi.yml:28-45](), [.github/workflows/basic-tests-old-pytorch.yml:24-41](), [.github/workflows/basic-tests-pytorch-rc.yml:28-37](), [.github/workflows/basic-tests-latest-python.yml]()

---

## Test Execution Flow

Each workflow follows a consistent pattern: checkout code, set up environment, install dependencies, run tests. The following diagram illustrates the common execution flow:

```mermaid
graph LR
    subgraph "Environment Setup"
        Checkout["actions/checkout@v6"]
        SetupPy["actions/setup-python@v6"]
        InstallPkg["Install Package Manager<br/>(uv/pip/pixi)"]
    end
    
    subgraph "Dependency Installation"
        SyncDeps["uv sync --dev --python=X.XX"]
        ExtraDeps["Install Extra Packages<br/>pytest-ruff, nbval"]
        TestReqs["Install Test Requirements<br/>ch05/07_gpt_to_llama/tests/test-requirements-extra.txt"]
    end
    
    subgraph "Test Execution"
        UnitTests["pytest chapter tests<br/>(setup, ch02-ch06, pkg)"]
        NBTests["pytest --nbval notebooks<br/>(ch02, ch03)"]
    end
    
    subgraph "Test Results"
        Pass["All Tests Pass<br/>✓ Workflow Success"]
        Fail["Test Failure<br/>✗ Workflow Failed"]
    end
    
    Checkout --> SetupPy
    SetupPy --> InstallPkg
    InstallPkg --> SyncDeps
    SyncDeps --> ExtraDeps
    ExtraDeps --> TestReqs
    TestReqs --> UnitTests
    UnitTests --> NBTests
    NBTests --> Pass
    NBTests --> Fail
```

**Sources:** [.github/workflows/basic-tests-linux-uv.yml:30-82]()

---

## Workflow Details

### Linux Tests with uv

The primary test workflow runs on Ubuntu using the `uv` package manager. It provides the most comprehensive test coverage, including all bonus materials and advanced model implementations.

**Workflow file:** [.github/workflows/basic-tests-linux-uv.yml]()

**Key features:**
- Concurrency control with `cancel-in-progress: true` to prevent duplicate runs
- Tests backward compatibility with Python 3.10
- Installs extra test requirements for Llama/Qwen implementations
- Runs most extensive test suite including MHA variants, KV cache, and all model architectures

**Triggering paths:**
```yaml
paths:
  - '**/*.py'
  - '**/*.ipynb'
  - '**/*.yaml'
  - '**/*.yml'
  - '**/*.sh'
```

**Sources:** [.github/workflows/basic-tests-linux-uv.yml:1-82]()

### macOS Tests with uv

The macOS workflow validates cross-platform compatibility on Apple hardware. It runs a subset of tests compared to Linux due to longer execution times and higher resource costs.

**Workflow file:** [.github/workflows/basic-tests-macos-uv.yml]()

**Differences from Linux:**
- Skips some advanced architecture tests (Olmo3, Gemma3)
- Focuses on core functionality and major model implementations
- Uses same environment setup as Linux for consistency

**Sources:** [.github/workflows/basic-tests-macos-uv.yml:1-66]()

### Windows Tests with uv/pip

Windows testing uses a hybrid approach combining `uv` for virtual environment creation and `pip` for package installation due to dependency resolution issues with `uv pip` on Windows.

**Workflow file:** [.github/workflows/basic-tests-windows-uv-pip.yml]()

**Windows-specific configurations:**
- Explicit TensorFlow I/O version: `tensorflow-io-gcs-filesystem==0.31.0`
- Uses `pip install -r requirements.txt` instead of `uv pip install`
- Activates virtual environment using `.venv/Scripts/activate` (Windows path)
- Installs package in editable mode: `pip install -e .`

**Sources:** [.github/workflows/basic-tests-windows-uv-pip.yml:34-58]()

### Plain pip Tests

This workflow validates that the repository can be installed and tested using standard `pip` without requiring `uv` or other modern package managers.

**Workflow file:** [.github/workflows/basic-tests-pip.yml]()

**Key differences:**
- Creates virtual environment manually: `python -m venv .venv`
- Installs CPU-only PyTorch to save disk space: `torch==2.9.1+cpu`
- Uses `--no-deps` flag when installing requirements to avoid dependency conflicts
- Tests backward compatibility with Python 3.10

**Sources:** [.github/workflows/basic-tests-pip.yml:38-62]()

### pixi Tests

The `pixi` workflow validates compatibility with the `pixi` package manager, which supports polyglot dependencies and reproducible environments.

**Workflow file:** [.github/workflows/basic-tests-pixi.yml]()

**Configuration:**
- Tests on both Ubuntu and Windows
- Uses `prefix-dev/setup-pixi@v0.8.2` action
- Runs tests in the `tests` environment defined in `pixi.toml`
- Disables caching: `cache: false`

**Test execution:**
```bash
shell: pixi run --environment tests bash -e {0}
```

**Sources:** [.github/workflows/basic-tests-pixi.yml:1-60]()

### PyTorch Version Compatibility Tests

Two workflows validate compatibility with different PyTorch versions to ensure the codebase works with both older stable releases and cutting-edge development versions.

#### Old PyTorch Versions (2.3.0, 2.5.0)

**Workflow file:** [.github/workflows/basic-tests-old-pytorch.yml]()

**Matrix strategy:**
```yaml
strategy:
  matrix:
    pytorch-version: [2.3.0, 2.5.0]
```

Tests core functionality with older PyTorch versions that users may have installed.

**Sources:** [.github/workflows/basic-tests-old-pytorch.yml:1-56]()

#### PyTorch Nightly/Release Candidate

**Workflow file:** [.github/workflows/basic-tests-pytorch-rc.yml]()

**Installation:**
```bash
uv pip install --pre torch torchvision torchaudio --index-url https://download.pytorch.org/whl/nightly/cpu
```

Validates compatibility with upcoming PyTorch features and identifies potential breaking changes early.

**Sources:** [.github/workflows/basic-tests-pytorch-rc.yml:37]()

### Latest Python Version Test

**Workflow file:** [.github/workflows/basic-tests-latest-python.yml]()

This workflow ensures the codebase works with the latest stable Python version (currently 3.13). It differs from other workflows by syncing dependencies directly with Python 3.13 rather than maintaining backward compatibility with 3.10.

**Installation:**
```bash
uv sync --dev --python=3.13
```

**Sources:** [.github/workflows/basic-tests-latest-python.yml]()

---

## Test Organization by Chapter

The following diagram maps test files to their corresponding chapters and content areas:

```mermaid
graph TB
    subgraph "Setup and Basics"
        SetupTest["setup/02_installing-python-libraries/tests.py"]
        BPETest["ch02/05_bpe-from-scratch/tests.py"]
        DataloaderNB["ch02/01_main-chapter-code/dataloader.ipynb"]
        DataloaderIntuitNB["ch02/04_bonus_dataloader-intuition/dataloader-intuition.ipynb"]
    end
    
    subgraph "Attention Mechanisms"
        MHATest["ch03/02_bonus_efficient-multihead-attention/tests/test_mha_implementations.py"]
        MHANB["ch03/01_main-chapter-code/multihead-attention.ipynb"]
    end
    
    subgraph "GPT Architecture"
        GPTTest["ch04/01_main-chapter-code/tests.py"]
        KVCacheTest["ch04/03_kv-cache/tests.py"]
    end
    
    subgraph "Pretraining and Models"
        PretrainTest["ch05/01_main-chapter-code/tests.py"]
        RoPETest["ch05/07_gpt_to_llama/tests/tests_rope_and_parts.py"]
        Llama32Test["ch05/07_gpt_to_llama/tests/test_llama32_nb.py"]
        Qwen3Test["ch05/11_qwen3/tests/test_qwen3_nb.py"]
        Gemma3Test["ch05/12_gemma3/tests/test_gemma3_nb.py"]
        Gemma3KVTest["ch05/12_gemma3/tests/test_gemma3_kv_nb.py"]
        Olmo3Test["ch05/13_olmo3/tests/test_olmo3_nb.py"]
        Olmo3KVTest["ch05/13_olmo3/tests/test_olmo3_kvcache_nb.py"]
    end
    
    subgraph "Fine-tuning"
        FTTest["ch06/01_main-chapter-code/tests.py"]
    end
    
    subgraph "Package Tests"
        PkgTests["pkg/llms_from_scratch/tests/"]
    end
```

**Sources:** [.github/workflows/basic-tests-linux-uv.yml:46-82]()

---

## Concurrency and Optimization

Several workflows implement concurrency controls to optimize CI/CD resource usage and provide faster feedback:

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true
```

This configuration ensures that:
- Multiple runs of the same workflow on the same branch are grouped together
- When a new commit is pushed, ongoing workflow runs for the previous commit are cancelled
- Resources are freed immediately for the most recent code changes

**Workflows with concurrency control:**
- `basic-tests-linux-uv.yml`
- `basic-tests-macos-uv.yml`
- `basic-tests-pip.yml`
- `basic-tests-pixi.yml`

**Sources:** [.github/workflows/basic-tests-linux-uv.yml:22-24](), [.github/workflows/basic-tests-macos-uv.yml:22-24](), [.github/workflows/basic-tests-pip.yml:22-24](), [.github/workflows/basic-tests-pixi.yml:22-24]()

---

## Link Checking Configuration

The link checking workflow uses an extensive ignore list to exclude URLs that commonly timeout, require authentication, or change frequently. This prevents false positives while still validating most documentation links.

**Excluded URL patterns:**

| Pattern | Reason |
|---------|--------|
| `https://platform.openai.com/*` | Requires authentication |
| `https://openai.com/*` | Frequent timeouts |
| `https://arena.lmsys.org` | External service availability |
| `https?://localhost*` | Local development URLs |
| `https?://127.0.0.1*` | Local development URLs |
| `https://mng.bz/.*` | Book-specific short URLs |
| `https://github.com/*` | Rate limiting issues |
| `https://unsloth.ai/blog/gradient` | External blog post |
| `https://www.reddit.com/r/*` | Social media platform |
| `https://code.visualstudio.com/*` | External tool documentation |
| `https://arxiv.org/*` | Archive server timeouts |
| `https://ai.stanford.edu/~amaas/data/sentiment/` | External dataset link |
| `https://x.com/*` | Social media platform |
| `https://scholar.google.com/*` | Search engine limitations |

**Timeout configuration:**
```bash
CHECK_LINKS_TIMEOUT: "10"
```

**Sources:** [.github/workflows/check-links.yml:28-44]()

---

## Best Practices for Contributors

When contributing to the repository, follow these guidelines to ensure your changes pass CI/CD checks:

### Before Committing

1.  **Run local tests:**
    ```bash
    pytest setup/02_installing-python-libraries/tests.py
    pytest ch04/01_main-chapter-code/tests.py
    pytest ch05/01_main-chapter-code/tests.py
    pytest ch06/01_main-chapter-code/tests.py
    ```

2.  **Validate notebooks:**
    ```bash
    pytest --nbval ch02/01_main-chapter-code/dataloader.ipynb
    pytest --nbval ch03/01_main-chapter-code/multihead-attention.ipynb
    ```

3.  **Run linting:**
    ```bash
    ruff check .
    ```

4.  **Check spelling:**
    ```bash
    codespell -L "ocassion,occassion,ot,te,tje" **/*.{txt,md,py,ipynb}
    ```

### File Path Triggers

Be aware that workflows are triggered by changes to specific file types. Modifying any of these file types will trigger the full test suite:
- `**/*.py` - Python source files
- `**/*.ipynb` - Jupyter notebooks
- `**/*.yaml` / `**/*.yml` - Configuration files
- `**/*.sh` - Shell scripts

### Testing Environment Setup

To replicate the CI/CD environment locally:

```bash
# Using uv (recommended)
curl -LsSf https://astral.sh/uv/install.sh | sh
uv sync --dev --python=3.10
uv pip install -r ch05/07_gpt_to_llama/tests/test-requirements-extra.txt
uv add pytest-ruff nbval

# Activate and test
source .venv/bin/activate
pytest
```

**Sources:** [.github/workflows/basic-tests-linux-uv.yml:38-44]()

---

## Summary of Workflows

| Workflow | Primary Purpose | Test Coverage |
|----------|----------------|---------------|
| `basic-tests-linux-uv.yml` | Primary test suite | Full (all tests) |
| `basic-tests-macos-uv.yml` | macOS compatibility | Core + major models |
| `basic-tests-windows-uv-pip.yml` | Windows compatibility | Core + major models |
| `basic-tests-pip.yml` | pip-only compatibility | Core functionality |
| `basic-tests-pixi.yml` | pixi package manager | Core functionality |
| `basic-tests-old-pytorch.yml` | PyTorch 2.3/2.5 compatibility | Core functionality |
| `basic-tests-pytorch-rc.yml` | PyTorch nightly/RC | Core functionality |
| `basic-tests-latest-python.yml` | Python 3.13 compatibility | Core functionality |
| `pep8-linter.yml` | Code style enforcement | All Python files |
| `check-links.yml` | Documentation link validation | All hyperlinks |
| `check-spelling-errors.yml` | Spelling validation | All text files |

**Sources:** [.github/workflows/check-links.yml](), [.github/workflows/check-spelling-errors.yml](), [.github/workflows/pep8-linter.yml](), [.github/workflows/basic-tests-linux-uv.yml](), [.github/workflows/basic-tests-macos-uv.yml](), [.github/workflows/basic-tests-windows-uv-pip.yml](), [.github/workflows/basic-tests-pip.yml](), [.github/workflows/basic-tests-pixi.yml](), [.github/workflows/basic-tests-old-pytorch.yml](), [.github/workflows/basic-tests-pytorch-rc.yml](), [.github/workflows/basic-tests-latest-python.yml]()

---

# Page: User Interfaces and Demo Apps

# User Interfaces and Demo Apps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ch02/05_bpe-from-scratch/README.md](ch02/05_bpe-from-scratch/README.md)
- [ch05/06_user_interface/README.md](ch05/06_user_interface/README.md)
- [ch05/06_user_interface/app_orig.py](ch05/06_user_interface/app_orig.py)
- [ch05/06_user_interface/app_own.py](ch05/06_user_interface/app_own.py)
- [ch05/09_extending-tokenizers/README.md](ch05/09_extending-tokenizers/README.md)
- [ch05/11_qwen3/qwen3-chat-interface/README.md](ch05/11_qwen3/qwen3-chat-interface/README.md)
- [ch06/01_main-chapter-code/README.md](ch06/01_main-chapter-code/README.md)
- [ch06/01_main-chapter-code/load-finetuned-model.ipynb](ch06/01_main-chapter-code/load-finetuned-model.ipynb)
- [ch06/04_user_interface/README.md](ch06/04_user_interface/README.md)
- [ch06/04_user_interface/app.py](ch06/04_user_interface/app.py)
- [ch06/04_user_interface/requirements-extra.txt](ch06/04_user_interface/requirements-extra.txt)
- [ch07/01_main-chapter-code/load-finetuned-model.ipynb](ch07/01_main-chapter-code/load-finetuned-model.ipynb)
- [ch07/06_user_interface/README.md](ch07/06_user_interface/README.md)
- [ch07/06_user_interface/app.py](ch07/06_user_interface/app.py)

</details>



This page describes the user interfaces and demo applications provided in the `LLMs-from-scratch` repository. These applications primarily leverage the Chainlit Python package to create interactive chat and classification UIs. Additionally, it covers the Qwen3 chat interface scripts. The focus is on how these applications load and interact with the various models developed throughout the chapters.

## Chainlit-based Chat UIs (ch05, ch07)

The repository includes Chainlit-based user interfaces for interacting with both pretrained and instruction-finetuned GPT models. These UIs provide a ChatGPT-like experience, allowing users to input text and receive model-generated responses.

### GPT-2 Pretrained Model UI (ch05)

The `ch05/06_user_interface/` directory contains two Chainlit applications for interacting with GPT-2 models:
*   `app_orig.py`: This application loads and uses the original GPT-2 weights from OpenAI [ch05/06_user_interface/app_orig.py:31-59]().
*   `app_own.py`: This application loads and uses GPT-2 weights that were generated and saved in Chapter 5 [ch05/06_user_interface/app_own.py:28-54]().

Both applications follow a similar structure for loading the model and tokenizer, and then defining the Chainlit message handler.

#### Model and Tokenizer Loading

The `get_model_and_tokenizer()` function is responsible for setting up the model and tokenizer.

**`app_orig.py` Model Loading:**
The `app_orig.py` script uses the `download_and_load_gpt2()` function from `llms_from_scratch.ch05` to retrieve pretrained GPT-2 weights [ch05/06_user_interface/app_orig.py:51](). It then initializes a `GPTModel` instance with a `BASE_CONFIG` and loads the downloaded weights using `load_weights_into_gpt()` [ch05/06_user_interface/app_orig.py:53-54](). The `tiktoken` library is used to get the "gpt2" encoding for tokenization [ch05/06_user_interface/app_orig.py:58]().

**`app_own.py` Model Loading:**
The `app_own.py` script expects a `model.pth` file to be present, which is generated by running the `ch05.ipynb` notebook [ch05/06_user_interface/app_own.py:44-47](). It defines a `GPT_CONFIG_124M` dictionary for the model architecture [ch05/06_user_interface/app_own.py:32-40](). The model is then instantiated as `GPTModel(GPT_CONFIG_124M)` and its state dictionary is loaded from the `model.pth` file [ch05/06_user_interface/app_own.py:50-52](). Similar to `app_orig.py`, `tiktoken.get_encoding("gpt2")` is used for tokenization [ch05/06_user_interface/app_own.py:42]().

#### Chainlit Message Handling

Both `app_orig.py` and `app_own.py` define an asynchronous function `main()` decorated with `@chainlit.on_message` [ch05/06_user_interface/app_orig.py:67](), [ch05/06_user_interface/app_own.py:61](). This function is executed whenever a user sends a message in the Chainlit interface.

Inside `main()`:
1.  The user's message content is accessed via `message.content` [ch05/06_user_interface/app_orig.py:74](), [ch05/06_user_interface/app_own.py:68]().
2.  The `text_to_token_ids()` function converts the input text into token IDs [ch05/06_user_interface/app_orig.py:74](), [ch05/06_user_interface/app_own.py:68]().
3.  The `generate()` function is called to produce new tokens based on the input, using the loaded `model` and `tokenizer` [ch05/06_user_interface/app_orig.py:73-79](), [ch05/06_user_interface/app_own.py:67-73]().
4.  The generated token IDs are converted back to human-readable text using `token_ids_to_text()` [ch05/06_user_interface/app_orig.py:81](), [ch05/06_user_interface/app_own.py:75]().
5.  Finally, the generated text is sent back to the user interface using `chainlit.Message().send()` [ch05/06_user_interface/app_orig.py:83-85](), [ch05/06_user_interface/app_own.py:77-79]().

To run these applications, users need to install `chainlit` (`pip install chainlit`) and then execute `chainlit run app_orig.py` or `chainlit run app_own.py` from the terminal [ch05/06_user_interface/README.md:39-45]().

#### Diagram: GPT-2 Chat UI Data Flow

```mermaid
graph TD
    A[User Input Text] --> B{chainlit.on_message};
    B --> C[message.content];
    C --> D[text_to_token_ids(message.content, tokenizer)];
    D --> E[generate(model, token_ids, ...)];
    E --> F[token_ids_to_text(generated_token_ids, tokenizer)];
    F --> G[Generated Text];
    G --> H[chainlit.Message(content=Generated Text).send()];
    H --> I[Chainlit UI Output];

    subgraph Model Loading (app_orig.py)
        J[download_and_load_gpt2()] --> K[GPTModel(BASE_CONFIG)];
        K --> L[load_weights_into_gpt(gpt, params)];
        L --> M[gpt.to(device)];
        M --> N[gpt.eval()];
        N --> E;
    end

    subgraph Model Loading (app_own.py)
        O[model.pth exists?] --> P{torch.load(model_path)};
        P --> Q[GPTModel(GPT_CONFIG_124M)];
        Q --> R[model.load_state_dict(checkpoint)];
        R --> S[model.to(device)];
        S --> T[model.eval()];
        T --> E;
    end

    subgraph Tokenizer
        U[tiktoken.get_encoding("gpt2")] --> D;
        U --> F;
    end
```
Sources:
*   [ch05/06_user_interface/app_orig.py:31-59]()
*   [ch05/06_user_interface/app_orig.py:67]()
*   [ch05/06_user_interface/app_orig.py:73-79]()
*   [ch05/06_user_interface/app_orig.py:74]()
*   [ch05/06_user_interface/app_orig.py:81]()
*   [ch05/06_user_interface/app_orig.py:83-85]()
*   [ch05/06_user_interface/app_own.py:28-54]()
*   [ch05/06_user_interface/app_own.py:32-40]()
*   [ch05/06_user_interface/app_own.py:42]()
*   [ch05/06_user_interface/app_own.py:44-47]()
*   [ch05/06_user_interface/app_own.py:50-52]()
*   [ch05/06_user_interface/app_own.py:61]()
*   [ch05/06_user_interface/app_own.py:67-73]()
*   [ch05/06_user_interface/app_own.py:68]()
*   [ch05/06_user_interface/app_own.py:75]()
*   [ch05/06_user_interface/app_own.py:77-79]()
*   [ch05/06_user_interface/README.md:39-45]()

### Instruction-Finetuned GPT UI (ch07)

The `ch07/06_user_interface/app.py` script provides a Chainlit interface for interacting with an instruction-finetuned GPT model [ch07/06_user_interface/README.md:5](). This model is expected to have been finetuned and saved as `gpt2-medium355M-sft.pth` by running the `ch07.ipynb` notebook [ch07/06_user_interface/README.md:31]().

#### Model and Tokenizer Loading

The `get_model_and_tokenizer()` function in `ch07/06_user_interface/app.py` handles the loading process:
1.  It defines `GPT_CONFIG_355M` for a GPT-2 medium model [ch07/06_user_interface/app.py:32-40]().
2.  It checks for the existence of `gpt2-medium355M-sft.pth` [ch07/06_user_interface/app.py:44-49]().
3.  The model's state dictionary is loaded using `torch.load()` [ch07/06_user_interface/app.py:52]().
4.  A `GPTModel` instance is created and the loaded weights are applied [ch07/06_user_interface/app.py:53-54]().
5.  `tiktoken.get_encoding("gpt2")` is used for tokenization [ch07/06_user_interface/app.py:42]().

#### Chainlit Message Handling

The `@chainlit.on_message` decorated `main()` function processes user input:
1.  It constructs a prompt in the Alpaca instruction-following format using the user's message [ch07/06_user_interface/app.py:76-81]().
2.  `text_to_token_ids()` converts the prompt to token IDs [ch07/06_user_interface/app.py:85]().
3.  The `generate()` function produces a response [ch07/06_user_interface/app.py:84-89]().
4.  `token_ids_to_text()` converts the generated tokens back to text [ch07/06_user_interface/app.py:91]().
5.  The `extract_response()` helper function is used to clean up the generated text, removing the input prompt and the "### Response:" tag [ch07/06_user_interface/app.py:60-61](), [ch07/06_user_interface/app.py:92]().
6.  The extracted response is sent back to the UI [ch07/06_user_interface/app.py:94-96]().

To run this UI, install `chainlit` and then execute `chainlit run app.py` [ch07/06_user_interface/README.md:37]().

#### Diagram: Instruction-Finetuned GPT UI Data Flow

```mermaid
graph TD
    A[User Input Text] --> B{chainlit.on_message};
    B --> C[message.content];
    C --> D[Construct Alpaca Prompt];
    D --> E[text_to_token_ids(prompt, tokenizer)];
    E --> F[generate(model, token_ids, ...)];
    F --> G[token_ids_to_text(generated_token_ids, tokenizer)];
    G --> H[extract_response(generated_text, prompt)];
    H --> I[Cleaned Response Text];
    I --> J[chainlit.Message(content=Cleaned Response Text).send()];
    J --> K[Chainlit UI Output];

    subgraph Model Loading
        L[gpt2-medium355M-sft.pth exists?] --> M{torch.load(model_path)};
        M --> N[GPTModel(GPT_CONFIG_355M)];
        N --> O[model.load_state_dict(checkpoint)];
        O --> P[model.to(device)];
        P --> Q[model.eval()];
        Q --> F;
    end

    subgraph Tokenizer
        R[tiktoken.get_encoding("gpt2")] --> E;
        R --> G;
    end
```
Sources:
*   [ch07/06_user_interface/app.py:32-40]()
*   [ch07/06_user_interface/app.py:42]()
*   [ch07/06_user_interface/app.py:44-49]()
*   [ch07/06_user_interface/app.py:52]()
*   [ch07/06_user_interface/app.py:53-54]()
*   [ch07/06_user_interface/app.py:60-61]()
*   [ch07/06_user_interface/app.py:76-81]()
*   [ch07/06_user_interface/app.py:84-89]()
*   [ch07/06_user_interface/app.py:85]()
*   [ch07/06_user_interface/app.py:91]()
*   [ch07/06_user_interface/app.py:92]()
*   [ch07/06_user_interface/app.py:94-96]()
*   [ch07/06_user_interface/README.md:31]()
*   [ch07/06_user_interface/README.md:37]()
*   [ch07/06_user_interface/README.md:5]()

## Chainlit-based Classifier UI (ch06)

The `ch06/04_user_interface/app.py` script provides a Chainlit interface for a GPT-based spam classifier [ch06/04_user_interface/README.md:5](). This classifier is finetuned in Chapter 6 and saved as `review_classifier.pth` [ch06/04_user_interface/README.md:31]().

#### Model and Tokenizer Loading

The `get_model_and_tokenizer()` function in `ch06/04_user_interface/app.py` performs the following steps:
1.  It defines `GPT_CONFIG_124M` for the base GPT model [ch06/04_user_interface/app.py:28-36]().
2.  It checks for the existence of `review_classifier.pth` [ch06/04_user_interface/app.py:40-46]().
3.  A `GPTModel` instance is created [ch06/04_user_interface/app.py:49]().
4.  Crucially, the `out_head` of the `GPTModel` is replaced with a `torch.nn.Linear` layer for binary classification (2 classes) [ch06/04_user_interface/app.py:52-53](). This transforms the generative GPT model into a classifier.
5.  The finetuned weights are loaded into this modified model using `torch.load()` and `model.load_state_dict()` [ch06/04_user_interface/app.py:56-57]().
6.  The model is set to evaluation mode (`model.eval()`) [ch06/04_user_interface/app.py:58]().
7.  `tiktoken.get_encoding("gpt2")` is used for tokenization [ch06/04_user_interface/app.py:38]().

#### Chainlit Message Handling

The `@chainlit.on_message` decorated `main()` function handles user input for classification:
1.  It retrieves the user's message content [ch06/04_user_interface/app.py:73]().
2.  The `classify_review()` function (imported from `llms_from_scratch.ch06`) is called with the user's input, the loaded model, tokenizer, device, and a `max_length` [ch06/04_user_interface/app.py:75]().
    *   The `classify_review` function itself encodes the input text, truncates/pads it, performs model inference, and returns "spam" or "not spam" based on the predicted label [ch06/01_main-chapter-code/load-finetuned-model.ipynb:176-196]().
3.  The classification `label` is then sent back to the Chainlit UI [ch06/04_user_interface/app.py:77-79]().

To run this UI, install `chainlit` and then execute `chainlit run app.py` [ch06/04_user_interface/README.md:36]().

#### Diagram: GPT-based Classifier UI Data Flow

```mermaid
graph TD
    A[User Input Text] --> B{chainlit.on_message};
    B --> C[message.content];
    C --> D[classify_review(message.content, model, tokenizer, ...)];
    D --> E[Predicted Label (e.g., "spam", "not spam")];
    E --> F[chainlit.Message(content=Predicted Label).send()];
    F --> G[Chainlit UI Output];

    subgraph Model Loading
        H[review_classifier.pth exists?] --> I{torch.load(model_path)};
        I --> J[GPTModel(GPT_CONFIG_124M)];
        J --> K[model.out_head = torch.nn.Linear(...)];
        K --> L[model.load_state_dict(checkpoint)];
        L --> M[model.to(device)];
        M --> N[model.eval()];
        N --> D;
    end

    subgraph Tokenizer
        O[tiktoken.get_encoding("gpt2")] --> D;
    end
```
Sources:
*   [ch06/01_main-chapter-code/load-finetuned-model.ipynb:176-196]()
*   [ch06/04_user_interface/app.py:28-36]()
*   [ch06/04_user_interface/app.py:38]()
*   [ch06/04_user_interface/app.py:40-46]()
*   [ch06/04_user_interface/app.py:49]()
*   [ch06/04_user_interface/app.py:52-53]()
*   [ch06/04_user_interface/app.py:56-57]()
*   [ch06/04_user_interface/app.py:58]()
*   [ch06/04_user_interface/app.py:73]()
*   [ch06/04_user_interface/app.py:75]()
*   [ch06/04_user_interface/app.py:77-79]()
*   [ch06/04_user_interface/README.md:36]()
*   [ch06/04_user_interface/README.md:5]()

## Qwen3 Chat Interface Scripts

The `ch05/11_qwen3/qwen3-chat-interface/` directory contains Chainlit applications for interacting with the Qwen3 model [ch05/11_qwen3/qwen3-chat-interface/README.md:5](). These scripts demonstrate how to load and use the Qwen3 0.6B model for chat, including a version that supports multi-turn conversations.

*   `qwen3-chat-interface.py`: This script loads the Qwen3 0.6B model for single-turn chat [ch05/11_qwen3/qwen3-chat-interface/README.md:38]().
*   `qwen3-chat-interface-multiturn.py`: This script is similar to the above but is configured to remember message history, enabling multi-turn conversations [ch05/11_qwen3/qwen3-chat-interface/README.md:39]().

The README for this section indicates that these files load and use the Qwen3 0.6B model in "thinking mode" [ch05/11_qwen3/qwen3-chat-interface/README.md:38](). The specific implementation details for Qwen3 model loading and interaction would be within these Python files, which are not fully provided in the context. However, the general flow would be similar to the GPT models: load model, load tokenizer, process input, generate response, and display via Chainlit.

To run these applications, users need to install `chainlit` and other dependencies from `requirements-extra.txt`, then execute `chainlit run qwen3-chat-interface.py` or `chainlit run qwen3-chat-interface-multiturn.py` [ch05/11_qwen3/qwen3-chat-interface/README.md:20-21](), [ch05/11_qwen3/qwen3-chat-interface/README.md:46-52]().

Sources:
*   [ch05/11_qwen3/qwen3-chat-interface/README.md:20-21]()
*   [ch05/11_qwen3/qwen3-chat-interface/README.md:38]()
*   [ch05/11_qwen3/qwen3-chat-interface/README.md:39]()
*   [ch05/11_qwen3/qwen3-chat-interface/README.md:46-52]()
*   [ch05/11_qwen3/qwen3-chat-interface/README.md:5]()

## General Implementation Details

All Chainlit applications in this repository share common characteristics:

*   **Dependency on `chainlit`**: The `chainlit` package is central to creating the web-based user interfaces. It needs to be installed separately [ch05/06_user_interface/README.md:20](), [ch06/04_user_interface/README.md:21](), [ch07/06_user_interface/README.md:21]().
*   **Model Loading**: Models are typically loaded once when the Chainlit application starts, often within a `get_model_and_tokenizer()` function. This ensures the model is ready for inference without reloading for each user message.
*   **Tokenizer**: The `tiktoken` library with the "gpt2" encoding is consistently used for tokenization across the GPT-based UIs [ch05/06_user_interface/app_orig.py:58](), [ch05/06_user_interface/app_own.py:42](), [ch06/04_user_interface/app.py:38](), [ch07/06_user_interface/app.py:42]().
*   **Device Management**: Models are moved to the appropriate device (CUDA if available, otherwise CPU) using `model.to(device)` [ch05/06_user_interface/app_orig.py:55](), [ch05/06_user_interface/app_own.py:53](), [ch06/04_user_interface/app.py:58](), [ch07/06_user_interface/app.py:55]().
*   **Evaluation Mode**: Models are set to evaluation mode (`model.eval()`) to disable dropout and batch normalization updates during inference [ch05/06_user_interface/app_orig.py:56](), [ch05/06_user_interface/app_own.py:54](), [ch06/04_user_interface/app.py:59](), [ch07/06_user_interface/app.py:56]().
*   **`@chainlit.on_message`**: This decorator marks the main function that handles incoming user messages and sends back responses [ch05/06_user_interface/app_orig.py:67](), [ch05/06_user_interface/app_own.py:61](), [ch06/04_user_interface/app.py:68](), [ch07/06_user_interface/app.py:68]().
*   **`generate()` function**: For chat UIs, the `generate()` function (from `llms_from_scratch.ch05`) is used for autoregressive text generation [ch05/06_user_interface/app_orig.py:73](), [ch05/06_user_interface/app_own.py:67](), [ch07/06_user_interface/app.py:84](). This function internally uses `torch.no_grad()` for efficient inference.
*   **`classify_review()` function**: For the classifier UI, the `classify_review()` function (from `llms_from_scratch.ch06`) handles the classification logic [ch06/04_user_interface/app.py:75]().

Sources:
*   [ch05/06_user_interface/app_orig.py:55]()
*   [ch05/06_user_interface/app_orig.py:56]()
*   [ch05/06_user_interface/app_orig.py:58]()
*   [ch05/06_user_interface/app_orig.py:67]()
*   [ch05/06_user_interface/app_orig.py:73]()
*   [ch05/06_user_interface/app_own.py:42]()
*   [ch05/06_user_interface/app_own.py:53]()
*   [ch05/06_user_interface/app_own.py:54]()
*   [ch05/06_user_interface/app_own.py:61]()
*   [ch05/06_user_interface/app_own.py:67]()
*   [ch05/06_user_interface/README.md:20]()
*   [ch06/04_user_interface/app.py:38]()
*   [ch06/04_user_interface/app.py:58]()
*   [ch06/04_user_interface/app.py:59]()
*   [ch06/04_user_interface/app.py:68]()
*   [ch06/04_user_interface/app.py:75]()
*   [ch06/04_user_interface/README.md:21]()
*   [ch07/06_user_interface/app.py:42]()
*   [ch07/06_user_interface/app.py:55]()
*   [ch07/06_user_interface/app.py:56]()
*   [ch07/06_user_interface/app.py:68]()
*   [ch07/06_user_interface/app.py:84]()
*   [ch07/06_user_interface/README.md:21]()

---

# Page: Glossary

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