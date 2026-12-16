<!-- source: DeepWiki mcp.deepwiki.com · repo Orchestra-Research/AI-Research-SKILLs · extra page Model Architecture and Emerging Techniques · fetched 2026-11-19 -->

# Model Architecture and Emerging Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01-model-architecture/litgpt/SKILL.md](01-model-architecture/litgpt/SKILL.md)
- [01-model-architecture/mamba/SKILL.md](01-model-architecture/mamba/SKILL.md)
- [01-model-architecture/mamba/references/architecture-details.md](01-model-architecture/mamba/references/architecture-details.md)
- [01-model-architecture/mamba/references/benchmarks.md](01-model-architecture/mamba/references/benchmarks.md)
- [01-model-architecture/mamba/references/training-guide.md](01-model-architecture/mamba/references/training-guide.md)
- [01-model-architecture/nanogpt/SKILL.md](01-model-architecture/nanogpt/SKILL.md)
- [01-model-architecture/nanogpt/references/architecture.md](01-model-architecture/nanogpt/references/architecture.md)
- [01-model-architecture/nanogpt/references/data.md](01-model-architecture/nanogpt/references/data.md)
- [01-model-architecture/nanogpt/references/training.md](01-model-architecture/nanogpt/references/training.md)
- [01-model-architecture/rwkv/references/architecture-details.md](01-model-architecture/rwkv/references/architecture-details.md)
- [01-model-architecture/rwkv/references/rwkv7.md](01-model-architecture/rwkv/references/rwkv7.md)
- [01-model-architecture/torchtitan/references/checkpoint.md](01-model-architecture/torchtitan/references/checkpoint.md)
- [01-model-architecture/torchtitan/references/custom-models.md](01-model-architecture/torchtitan/references/custom-models.md)
- [01-model-architecture/torchtitan/references/float8.md](01-model-architecture/torchtitan/references/float8.md)
- [01-model-architecture/torchtitan/references/fsdp.md](01-model-architecture/torchtitan/references/fsdp.md)
- [03-fine-tuning/axolotl/SKILL.md](03-fine-tuning/axolotl/SKILL.md)
- [03-fine-tuning/llama-factory/SKILL.md](03-fine-tuning/llama-factory/SKILL.md)
- [19-emerging-techniques/knowledge-distillation/SKILL.md](19-emerging-techniques/knowledge-distillation/SKILL.md)
- [19-emerging-techniques/knowledge-distillation/references/minillm.md](19-emerging-techniques/knowledge-distillation/references/minillm.md)
- [19-emerging-techniques/long-context/SKILL.md](19-emerging-techniques/long-context/SKILL.md)
- [19-emerging-techniques/long-context/references/extension_methods.md](19-emerging-techniques/long-context/references/extension_methods.md)
- [19-emerging-techniques/long-context/references/fine_tuning.md](19-emerging-techniques/long-context/references/fine_tuning.md)
- [19-emerging-techniques/long-context/references/rope.md](19-emerging-techniques/long-context/references/rope.md)
- [19-emerging-techniques/model-merging/SKILL.md](19-emerging-techniques/model-merging/SKILL.md)
- [19-emerging-techniques/model-merging/references/coefficient-tuning.md](19-emerging-techniques/model-merging/references/coefficient-tuning.md)
- [19-emerging-techniques/model-merging/references/evaluation.md](19-emerging-techniques/model-merging/references/evaluation.md)
- [19-emerging-techniques/model-merging/references/examples.md](19-emerging-techniques/model-merging/references/examples.md)
- [19-emerging-techniques/model-merging/references/methods.md](19-emerging-techniques/model-merging/references/methods.md)
- [19-emerging-techniques/model-pruning/SKILL.md](19-emerging-techniques/model-pruning/SKILL.md)
- [19-emerging-techniques/moe-training/SKILL.md](19-emerging-techniques/moe-training/SKILL.md)
- [19-emerging-techniques/speculative-decoding/SKILL.md](19-emerging-techniques/speculative-decoding/SKILL.md)
- [dev_data/GITHUB_SKILLS_SYNC_SETUP.md](dev_data/GITHUB_SKILLS_SYNC_SETUP.md)

</details>



This page provides an in-depth look into various model architectures and emerging techniques used in large language models (LLMs). It covers foundational implementations like LitGPT and nanoGPT, novel architectures such as Mamba and RWKV, and advanced training/deployment techniques including model merging, knowledge distillation, pruning, Mixture-of-Experts (MoE), long context handling, and speculative decoding. The purpose is to detail their implementation, data flow, and key functionalities within the context of the AI Research Skills repository.

## LitGPT: Clean LLM Implementations

LitGPT, developed by Lightning AI, offers clean, readable, and production-ready implementations of over 20 popular LLM architectures, including Llama, Gemma, Phi, Qwen, and Mistral [01-model-architecture/litgpt/SKILL.md:2-3](). It emphasizes single-file implementations without excessive abstraction layers, making it suitable for educational purposes and production fine-tuning with techniques like LoRA/QLoRA [01-model-architecture/litgpt/SKILL.md:3]().

### Key Features and Workflows

LitGPT provides a `litgpt` CLI for common operations [01-model-architecture/litgpt/SKILL.md:98-105]().

#### Model Loading and Generation

Models can be loaded and used for generation with a simple API [01-model-architecture/litgpt/SKILL.md:23-34]().

```python
from litgpt import LLM

llm = LLM.load("microsoft/phi-2")
result = llm.generate(
    "What is the capital of France?",
    max_new_tokens=50,
    temperature=0.7
)
print(result)
```
Sources: [01-model-architecture/litgpt/SKILL.md:23-34]()

#### Fine-tuning on Custom Datasets

LitGPT supports full fine-tuning and LoRA fine-tuning. Datasets can be prepared in formats like Alpaca JSON [01-model-architecture/litgpt/SKILL.md:77-88]().

**Full Fine-tuning**: Requires significant GPU memory (e.g., 40GB+ for 7B models) [01-model-architecture/litgpt/SKILL.md:97-105]().
**LoRA Fine-tuning**: More memory-efficient, suitable for single GPUs (e.g., 16GB) [01-model-architecture/litgpt/SKILL.md:107-117](). LoRA parameters like `lora_r`, `lora_alpha`, and `lora_dropout` can be configured, and LoRA can be applied to specific projection layers (query, value, projection) [01-model-architecture/litgpt/SKILL.md:158-167]().

```bash
# LoRA fine-tuning example
litgpt finetune_lora \
  microsoft/phi-2 \
  --data JSON \
  --data.json_path data/my_dataset.json \
  --lora_r 16 \          # LoRA rank (8-64, higher=more capacity)
  --lora_alpha 32 \      # LoRA scaling (typically 2×r)
  --lora_dropout 0.05 \  # Prevent overfitting
  --lora_query true \    # Apply LoRA to query projection
  --lora_value true \    # Apply LoRA to value projection
  --lora_projection true # Apply LoRA to output projection
```
Sources: [01-model-architecture/litgpt/SKILL.md:153-167]()

LoRA weights can optionally be merged back into the base model for deployment [01-model-architecture/litgpt/SKILL.md:196-200]().

#### Pretraining from Scratch

LitGPT facilitates pretraining new models on custom domain data. This involves preparing tokenized datasets using `scripts/prepare_dataset.py` [01-model-architecture/litgpt/SKILL.md:224-230](), configuring model architecture via YAML files (e.g., `config/pythia-160m.yaml`) [01-model-architecture/litgpt/SKILL.md:237-246](), and setting up multi-GPU training with FSDP [01-model-architecture/litgpt/SKILL.md:258-264]().

```bash
# Example pretraining command with FSDP
litgpt pretrain \
  --config config/pythia-1b.yaml \
  --data.data_dir data/pretrain \
  --devices 8 \
  --train.max_tokens 100_000_000_000
```
Sources: [01-model-architecture/litgpt/SKILL.md:258-264]()

### LitGPT Architecture Overview

LitGPT's design prioritizes clarity and directness in its model implementations.

```mermaid
graph TD
    subgraph "LitGPT System"
        A[User Command: `litgpt`] --> B{CLI Interface}
        B --> C{Model Selection}
        C --> D[Model Implementations: Llama, Gemma, Phi, Mistral, etc.]
        D -- "Load/Instantiate" --> E[LLM Class: `litgpt.LLM`]
        E -- "Generate Text" --> F[Output: Generated Text]

        subgraph "Fine-Tuning Workflow"
            G[User Data: JSON (Alpaca format)] --> H[Data Preparation]
            H --> I[Training Configuration: TOML/CLI Args]
            I -- "Full Fine-tuning" --> J[Trainer (e.g., `litgpt finetune`)]
            I -- "LoRA Fine-tuning" --> K[LoRA Trainer (e.g., `litgpt finetune_lora`)]
            J --> L[Checkpoints: `out/finetune/`]
            K --> L
            L -- "Optional Merge" --> M[Merged Model]
        end

        subgraph "Pretraining Workflow"
            N[Raw Corpus: `data/my_corpus.txt`] --> O[Tokenization Script: `scripts/prepare_dataset.py`]
            O --> P[Tokenized Data: `data/pretrain`]
            P --> Q[Model Config: `config/pythia-160m.yaml`]
            Q --> R[Pretrainer (e.g., `litgpt pretrain`)]
            R -- "Multi-GPU (FSDP)" --> S[Pretrained Model]
        end
    end
    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#ace,stroke:#333,stroke-width:2px
    style N fill:#ace,stroke:#333,stroke-width:2px
    style O fill:#ace,stroke:#333,stroke-width:2px
    style P fill:#ace,stroke:#333,stroke-width:2px
    style Q fill:#ace,stroke:#333,stroke-width:2px
    style R fill:#ace,stroke:#333,stroke-width:2px
    style S fill:#ace,stroke:#333,stroke-width:2px
```
**LitGPT Workflow Diagram**
Sources: [01-model-architecture/litgpt/SKILL.md]()

## nanoGPT: Minimalistic LLM Training

nanoGPT is a minimalistic, educational repository for training LLMs, focusing on simplicity and clarity. It provides a clean codebase for understanding the core components of transformer-based language models.

### Core Components

nanoGPT typically includes:
*   **Data Preparation**: Scripts for tokenizing and preparing text data.
*   **Model Definition**: A concise implementation of the GPT architecture.
*   **Training Loop**: A straightforward training script.

### Architecture

The `nanoGPT` architecture is a standard decoder-only transformer. Key files include `model.py` for the transformer block and `train.py` for the training loop.

```mermaid
graph TD
    subgraph "nanoGPT System"
        A[Raw Text Data] --> B[Data Loader: `data.py`]
        B -- "Batches of Token IDs" --> C[GPT Model: `model.py`]
        C -- "Logits" --> D[Loss Function: Cross-Entropy]
        D -- "Loss" --> E[Optimizer: AdamW]
        E -- "Parameter Updates" --> C
        C -- "Trained Model" --> F[Inference/Generation]
    end
    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
```
**nanoGPT Training Flow**
Sources: [01-model-architecture/nanogpt/references/architecture.md](), [01-model-architecture/nanogpt/references/data.md](), [01-model-architecture/nanogpt/references/training.md]()

## Mamba: State Space Models for Sequences

Mamba introduces a new class of sequence models based on structured state space models (SSMs), offering linear scaling with sequence length and high performance. It aims to combine the strengths of transformers (expressivity) with RNNs (efficiency) [01-model-architecture/mamba/SKILL.md:2-3]().

### Key Concepts

*   **Selective State Space Model (SSM)**: The core mechanism that allows Mamba to selectively propagate or forget information along the sequence dimension. This selectivity is context-dependent, enabling efficient handling of long dependencies.
*   **Hardware-Aware Design**: Mamba's design is optimized for modern hardware, particularly GPUs, by minimizing expensive memory access patterns (e.g., avoiding quadratic attention) [01-model-architecture/mamba/SKILL.md:3]().

### Architecture Details

The Mamba block replaces the traditional multi-head attention and feed-forward layers of a transformer. It consists of:
1.  **Linear Projection**: Maps input to a higher dimension.
2.  **SSM Layer**: The selective state space model, which includes:
    *   **Selection Mechanism**: Dynamically computes parameters (B, C, Δ) based on the input, allowing the model to focus on relevant information.
    *   **Recurrent/Convolutional Computation**: Efficiently processes the sequence.
3.  **Residual Connections**: Standard practice for deep neural networks.

```mermaid
graph TD
    subgraph "Mamba Block"
        A[Input Token Embeddings] --> B[Linear Projection]
        B --> C{Selective SSM Layer}
        C -- "Hidden State" --> D[Output Projection]
        D --> E[Residual Connection]
        E --> F[Output]
    end

    subgraph "Selective SSM Layer Details"
        C --> C1[Input x]
        C1 --> C2[Linear (x_proj)]
        C2 --> C3[Split: (B, C, Δ, D_in)]
        C3 --> C4[Discretization: A, B, C, Δ]
        C4 --> C5[SSM Core (Convolutional/Recurrent)]
        C5 --> C6[Output]
    end
    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style C1 fill:#ace,stroke:#333,stroke-width:2px
    style C2 fill:#ace,stroke:#333,stroke-width:2px
    style C3 fill:#ace,stroke:#333,stroke-width:2px
    style C4 fill:#ace,stroke:#333,stroke-width:2px
    style C5 fill:#ace,stroke:#333,stroke-width:2px
    style C6 fill:#ace,stroke:#333,stroke-width:2px
```
**Mamba Block Architecture**
Sources: [01-model-architecture/mamba/references/architecture-details.md]()

## RWKV: Receptance Weighted Key Value

RWKV (Receptance Weighted Key Value) is a novel neural network architecture that combines the parallelizable training of transformers with the efficient inference of RNNs [01-model-architecture/rwkv/SKILL.md:2-3](). It achieves "attention-free" transformers by replacing the quadratic attention mechanism with a linear recurrent mechanism.

### Key Concepts

*   **Linear RNN-like Recurrence**: RWKV processes sequences token by token, maintaining a fixed-size state, similar to RNNs. This allows for O(N) inference complexity (where N is sequence length) [01-model-architecture/rwkv/SKILL.md:3]().
*   **Parallelizable Training**: Despite its recurrent nature, RWKV's training can be parallelized like transformers, enabling efficient training on modern accelerators [01-model-architecture/rwkv/SKILL.md:3]().
*   **Receptance, Key, Value**: The core mechanism involves three components:
    *   **Receptance (R)**: Controls how much of the previous state is "forgotten" or "retained."
    *   **Key (K)**: Represents the current token's content.
    *   **Value (V)**: The information to be added to the state.
    *   **Weight (W)**: A learnable positional embedding that influences the interaction between past and current tokens.

### RWKV Block Architecture

An RWKV block processes an input token `x_t` and updates a hidden state `h_t`.

```mermaid
graph TD
    subgraph "RWKV Block"
        A[Input Token x_t] --> B[Linear Projection]
        B --> C1[Receptance (R)]
        B --> C2[Key (K)]
        B --> C3[Value (V)]
        
        C1 --> D{Element-wise Multiplication}
        C2 --> D
        C3 --> D
        
        D -- "Combined Output" --> E[Time-Mix Layer]
        E --> F[Channel-Mix Layer]
        F --> G[Output h_t]
    end
    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C1 fill:#ace,stroke:#333,stroke-width:2px
    style C2 fill:#ace,stroke:#333,stroke-width:2px
    style C3 fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
```
**RWKV Block Data Flow**
Sources: [01-model-architecture/rwkv/references/architecture-details.md]()

## TorchTitan: Scalable LLM Training Framework

TorchTitan is a framework for large-scale LLM training built on PyTorch, designed for efficiency and scalability. It supports various parallelism strategies and advanced features like Float8 training and distributed checkpointing.

### Custom Model Integration

Adding a custom model to TorchTitan involves defining model arguments (`BaseModelArgs`), the model itself (`ModelProtocol`), a parallelization function, and a `TrainSpec` to register the model with the framework [01-model-architecture/torchtitan/references/custom-models.md:27-160]().

```python
# Example: torchtitan/models/your_model/__init__.py
from torchtitan.protocols.train_spec import TrainSpec, register_train_spec
from .model.model import YourModel
from .model.args import YourModelArgs
from .infra.parallelize import parallelize_your_model

MODEL_CONFIGS = {
    "8B": YourModelArgs(dim=4096, n_layers=32, n_heads=32),
}

def get_train_spec(flavor: str) -> TrainSpec:
    return TrainSpec(
        model_cls=YourModel,
        model_args=MODEL_CONFIGS[flavor],
        parallelize_fn=parallelize_your_model,
        # ... other build functions
    )

register_train_spec("your_model", get_train_spec)
```
Sources: [01-model-architecture/torchtitan/references/custom-models.md:133-160]()

### Checkpointing

TorchTitan uses PyTorch Distributed Checkpoint (DCP) for fault-tolerant and interoperable checkpointing [01-model-architecture/torchtitan/references/checkpoint.md:2-3](). It supports:
*   **Basic Configuration**: `enable`, `folder`, `interval` [01-model-architecture/torchtitan/references/checkpoint.md:8-12]().
*   **Model-only Saves**: `last_save_model_only = true` to exclude optimizer states [01-model-architecture/torchtitan/references/checkpoint.md:15-19]().
*   **Excluding Keys**: `exclude_from_loading` for partial loading [01-model-architecture/torchtitan/references/checkpoint.md:28-32]().
*   **Async Checkpointing**: `async_mode = "async"` to reduce overhead [01-model-architecture/torchtitan/references/checkpoint.md:63-66]().
*   **HuggingFace Conversion**: Direct saving/loading in HF format or offline conversion scripts [01-model-architecture/torchtitan/references/checkpoint.md:74-107]().

### Float8 Training

TorchTitan supports Float8 training for significant speedups on H100+ GPUs by swapping `nn.Linear` with `Float8Linear` and enabling FSDP-specific optimizations [01-model-architecture/torchtitan/references/float8.md:16-21]().

```bash
# Example Float8 training command
CONFIG_FILE="./torchtitan/models/llama3/train_configs/llama3_8b.toml" ./run_train.sh \
  --model.converters="quantize.linear.float8" \
  --quantize.linear.float8.enable_fsdp_float8_all_gather \
  --quantize.linear.float8.precompute_float8_dynamic_scale_for_fsdp \
  --compile.enable
```
Sources: [01-model-architecture/torchtitan/references/float8.md:16-21]()

### FSDP2 Integration

TorchTitan leverages FSDP2 for efficient data parallelism, offering improved memory management and a simpler API compared to FSDP1 [01-model-architecture/torchtitan/references/fsdp.md:5-12](). It supports various sharding strategies (ZeRO-3, ZeRO-2 equivalents) and hybrid sharded data parallelism (HSDP) [01-model-architecture/torchtitan/references/fsdp.md:34-40]().

```python
# FSDP2 API example
from torch.distributed._composable.fsdp import fully_shard, MixedPrecisionPolicy

mp_policy = MixedPrecisionPolicy(param_dtype=torch.bfloat16)
fully_shard(model, mp_policy=mp_policy)
```
Sources: [01-model-architecture/torchtitan/references/fsdp.md:80-90]()

## Model Merging

Model merging combines parameters from multiple fine-tuned models to create a new model with blended capabilities, often without retraining [19-emerging-techniques/model-merging/SKILL.md:3](). This technique is useful for combining domain-specific expertise, improving performance, and rapid experimentation [19-emerging-techniques/model-merging/SKILL.md:16-19](). The `mergekit` library is a popular tool for this [19-emerging-techniques/model-merging/SKILL.md:25]().

### Merge Methods

*   **Linear Merge**: Simple weighted average of parameters, good for similar models [19-emerging-techniques/model-merging/SKILL.md:88-90]().
*   **SLERP (Spherical Linear Interpolation)**: Interpolates along a sphere in weight space, preserving magnitude. Best for merging two models [19-emerging-techniques/model-merging/SKILL.md:93-96]().
*   **Task Arithmetic**: Extracts "task vectors" (fine-tuned - base model) and combines them. Good for merging multiple specialized models [19-emerging-techniques/model-merging/SKILL.md:105-108]().
*   **TIES-Merging**: Combines task arithmetic with sparsification to resolve sign conflicts, suitable for many task-specific models [19-emerging-techniques/model-merging/SKILL.md:111-114]().
*   **DARE (Drop And REscale)**: Randomly drops and rescales fine-tuned parameters to reduce redundancy [19-emerging-techniques/model-merging/SKILL.md:117-119]().

### Configuration Example (mergekit)

Merging is typically configured via YAML files.

```yaml
# config.yml - SLERP Merge example
merge_method: slerp
slices:
  - sources:
      - model: mistralai/Mistral-7B-v0.1
        layer_range: [0, 32]
      - model: teknium/OpenHermes-2.5-Mistral-7B
        layer_range: [0, 32]
parameters:
  t: 0.5  # Interpolation factor (0=model1, 1=model2)
dtype: bfloat16
```
Sources: [19-emerging-techniques/model-merging/SKILL.md:70-80]()

### Unsupervised Coefficient Tuning

A key challenge in model merging is selecting optimal coefficients. The "Generation Consistency" method proposes an unsupervised approach:
*   **Core Idea**: Optimal coefficients lead to similar outputs from models with nearby coefficient values [19-emerging-techniques/model-merging/references/coefficient-tuning.md:26-27]().
*   **Algorithm**:
    1.  Define candidate coefficients (e.g., `alpha_min`, `alpha_max`, `step`) [19-emerging-techniques/model-merging/references/coefficient-tuning.md:47-50]().
    2.  Merge models for each candidate coefficient using `mergekit-yaml` [19-emerging-techniques/model-merging/references/coefficient-tuning.md:60-90]().
    3.  Run inference on a small, unlabeled dataset for each merged model [19-emerging-techniques/model-merging/references/coefficient-tuning.md:104-152]().
    4.  Compute a `ConsistencyScore` by comparing outputs of models with `alpha` and `alpha ± delta` (e.g., using ROUGE-L or token overlap) [19-emerging-techniques/model-merging/references/coefficient-tuning.md:157-171](). The coefficient with the highest consistency score is selected [19-emerging-techniques/model-merging/references/coefficient-tuning.md:35]().

```mermaid
graph TD
    subgraph "Unsupervised Coefficient Tuning (Generation Consistency)"
        A[Define Candidate Coefficients (α)] --> B{Loop for each α}
        B --> C[Merge Models with α (mergekit-yaml)]
        C --> D[Generate Responses on Unlabeled Data]
        D -- "Responses(α)" --> E[Compute Consistency Score]
        D -- "Responses(α-δ)" --> E
        D -- "Responses(α+δ)" --> E
        E --> F[Select α with Highest Score]
        F --> G[Optimal Merged Model]
    end
    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
```
**Generation Consistency Workflow**
Sources: [19-emerging-techniques/model-merging/references/coefficient-tuning.md:39-171]()

## Knowledge Distillation

Knowledge distillation compresses large "teacher" models into smaller "student" models while retaining performance [19-emerging-techniques/knowledge-distillation/SKILL.md:15-16](). This is crucial for reducing inference costs and deploying models on resource-constrained devices.

### Key Techniques

*   **Temperature Scaling**: Softens the teacher's probability distributions, revealing more information about relative probabilities to the student [19-emerging-techniques/knowledge-distillation/SKILL.md:185-198]().
*   **Soft Targets**: The student is trained to match the teacher's softened output probabilities (logits) using KL divergence [19-emerging-techniques/knowledge-distillation/SKILL.md:66-70]().
*   **Hard Targets**: Standard cross-entropy loss with true labels is often combined with soft targets [19-emerging-techniques/knowledge-distillation/SKILL.md:63-64]().
*   **Reverse KLD (MiniLLM)**: Instead of KL(Student || Teacher), MiniLLM uses KL(Teacher || Student). This encourages the student to cover all modes of the teacher's distribution, which is beneficial for generative models [19-emerging-techniques/knowledge-distillation/SKILL.md:117-121]().
*   **Response Distillation**: The teacher model generates synthetic responses to prompts, and the student is then fine-tuned on this teacher-generated data [19-emerging-techniques/knowledge-distillation/SKILL.md:156-172]().

```python
# Basic distillation loss combining hard and soft targets
def distillation_loss(student_logits, teacher_logits, labels, temperature=2.0, alpha=0.5):
    hard_loss = F.cross_entropy(student_logits.view(-1, student_logits.size(-1)), labels.view(-1))
    soft_targets = F.softmax(teacher_logits / temperature, dim=-1)
    soft_student = F.log_softmax(student_logits / temperature, dim=-1)
    soft_loss = F.kl_div(soft_student, soft_targets, reduction='batchmean') * (temperature ** 2)
    return alpha * soft_loss + (1 - alpha) * hard_loss
```
Sources: [19-emerging-techniques/knowledge-distillation/SKILL.md:60-70]()

## Model Pruning

Model pruning reduces the size and computational cost of neural networks by removing redundant weights or neurons. This leads to smaller models that are faster and require less memory, without significant performance degradation.

### Types of Pruning

*   **Unstructured Pruning**: Removes individual weights, leading to sparse models that require specialized hardware or software for acceleration.
*   **Structured Pruning**: Removes entire neurons, channels, or layers, resulting in smaller, dense models that can be run on standard hardware.

### Pruning Workflow

1.  **Train a dense model**: Start with a fully trained, over-parameterized model.
2.  **Determine pruning criteria**: Identify which weights/neurons to remove (e.g., based on magnitude, sensitivity).
3.  **Prune**: Remove the identified components.
4.  **Fine-tune**: Retrain the pruned model for a few epochs to recover performance.

## Mixture-of-Experts (MoE)

Mixture-of-Experts (MoE) models improve scalability and efficiency by conditionally activating only a subset of parameters for each input [19-emerging-techniques/moe-training/SKILL.md:2-3](). This allows for models with a vast number of parameters (high capacity) but with a constant computational cost per token (low FLOPs per inference) [19-emerging-techniques/moe-training/SKILL.md:3]().

### Core Components

*   **Sparse MoE Layer**: Replaces dense feed-forward networks (FFNs) in a transformer block.
*   **Router (Gating Network)**: A small neural network that determines which experts process a given input token [19-emerging-techniques/moe-training/SKILL.md:16-17](). It outputs a probability distribution over experts.
*   **Experts**: Independent FFNs (or other sub-networks) that specialize in different types of data or tasks [19-emerging-techniques/moe-training/SKILL.md:18]().
*   **Load Balancing Loss**: An auxiliary loss function that encourages the router to distribute tokens evenly among experts, preventing some experts from being underutilized [19-emerging-techniques/moe-training/SKILL.md:20-21]().

```mermaid
graph TD
    subgraph "MoE Layer"
        A[Input Token Embedding] --> B[Router (Gating Network)]
        B -- "Top-K Expert Weights" --> C{Weighted Sum of Expert Outputs}
        C --> D[Output]

        subgraph "Experts"
            E1[Expert 1 (FFN)]
            E2[Expert 2 (FFN)]
            E3[Expert 3 (FFN)]
            ...
            En[Expert N (FFN)]
        end

        B -- "Route Tokens" --> E1
        B -- "Route Tokens" --> E2
        B -- "Route Tokens" --> E3
        B -- "Route Tokens" --> En
    end
    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E1 fill:#ace,stroke:#333,stroke-width:2px
    style E2 fill:#ace,stroke:#333,stroke-width:2px
    style E3 fill:#ace,stroke:#333,stroke-width:2px
    style En fill:#ace,stroke:#333,stroke-width:2px
```
**Mixture-of-Experts Layer**
Sources: [19-emerging-techniques/moe-training/SKILL.md:16-21]()

## Long Context Techniques

Long context techniques enable transformer models to process and generate much longer sequences than their original training limits, crucial for tasks involving extensive documents or conversations [19-emerging-techniques/long-context/SKILL.md:15-16]().

### Key Methods

*   **RoPE (Rotary Position Embeddings)**: Encodes absolute position via rotation matrices, providing relative position dependency in attention and enabling length extrapolation [19-emerging-techniques/long-context/SKILL.md:163-168]().
*   **ALiBi (Attention with Linear Biases)**: Adds a non-learnable, linear bias to attention scores, where the bias is proportional to the distance between query and key tokens. This allows for extrapolation beyond trained sequence lengths [19-emerging-techniques/long-context/SKILL.md:90-134]().
*   **Position Interpolation**: A fine-tuning technique that scales down position indices to fit within the original trained range, then scales them back up during inference. This allows models like LLaMA to extend their context window significantly with minimal fine-tuning [19-emerging-techniques/long-context/SKILL.md:137-159]().
*   **YaRN (Yet another RoPE extensioN)**: An extension of RoPE that uses NTK-aware interpolation and attention temperature scaling to efficiently extend context windows (e.g., LLaMA to 128k tokens) [19-emerging-techniques/long-context/SKILL.md:185-204]().

```python
# Example of applying RoPE
def apply_rotary_pos_emb(q, k, cos, sin):
    q_embed = (q * cos) + (rotate_half(q) * sin)
    k_embed = (k * cos) + (rotate_half(k) * sin)
    return q_embed, k_embed
```
Sources: [19-emerging-techniques/long-context/SKILL.md:75-80]()

## Speculative Decoding

Speculative decoding accelerates LLM inference by using a smaller, faster "draft" model to predict a sequence of tokens, which are then verified in parallel by the larger "teacher" model [19-emerging-techniques/speculative-decoding/SKILL.md:2-3](). This can lead to significant speedups (2-3x) without changing the output quality [19-emerging-techniques/speculative-decoding/SKILL.md:3]().

### Workflow

1.  **Draft Generation**: The draft model generates `N` candidate tokens based on the current context.
2.  **Parallel Verification**: The teacher model processes the original context plus the `N` candidate tokens in a single forward pass.
3.  **Acceptance/Rejection**: Tokens where the teacher's prediction matches the draft model's prediction are accepted. If a mismatch occurs, the remaining tokens are rejected, and the teacher model generates the next token autoregressively.
4.  **Sampling**: A new token is sampled from the teacher's distribution for the first rejected token, and the process repeats.

```mermaid
graph TD
    subgraph "Speculative Decoding Workflow"
        A[Current Context] --> B[Draft Model (Small, Fast)]
        B -- "N Candidate Tokens" --> C[Teacher Model (Large, Accurate)]
        C -- "Verify N Tokens in Parallel" --> D{Comparison: Draft vs. Teacher Logits}
        D -- "Match" --> E[Accept Token(s)]
        D -- "Mismatch at Token k" --> F[Reject Tokens from k onwards]
        E --> G[Append Accepted Tokens to Context]
        F --> H[Teacher Model Generates 1 Token Autoregressively]
        H --> G
        G --> A
    end
    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
```
**Speculative Decoding Process**
Sources: [19-emerging-techniques/speculative-decoding/SKILL.md:15-20]()

Sources:
[01-model-architecture/litgpt/SKILL.md]()
[01-model-architecture/nanogpt/SKILL.md]()
[01-model-architecture/nanogpt/references/architecture.md]()
[01-model-architecture/nanogpt/references/data.md]()
[01-model-architecture/nanogpt/references/training.md]()
[01-model-architecture/mamba/SKILL.md]()
[01-model-architecture/mamba/references/architecture-details.md]()
[01-model-architecture/rwkv/SKILL.md]()
[01-model-architecture/rwkv/references/architecture-details.md]()
[01-model-architecture/torchtitan/references/checkpoint.md]()
[01-model-architecture/torchtitan/references/custom-models.md]()
[01-model-architecture/torchtitan/references/float8.md]()
[01-model-architecture/torchtitan/references/fsdp.md]()
[19-emerging-techniques/model-merging/SKILL.md]()
[19-emerging-techniques/model-merging/references/coefficient-tuning.md]()
[19-emerging-techniques/knowledge-distillation/SKILL.md]()
[19-emerging-techniques/model-pruning/SKILL.md]()
[19-emerging-techniques/moe-training/SKILL.md]()
[19-emerging-techniques/long-context/SKILL.md]()
[19-emerging-techniques/speculative-decoding/SKILL.md]()

---

