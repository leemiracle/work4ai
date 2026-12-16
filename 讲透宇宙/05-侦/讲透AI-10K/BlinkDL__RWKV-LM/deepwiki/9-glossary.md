<!-- source: DeepWiki mcp.deepwiki.com · repo BlinkDL/RWKV-LM · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RWKV-v4neo/cuda/wkv5_cuda.cu](RWKV-v4neo/cuda/wkv5_cuda.cu)
- [RWKV-v4neo/cuda/wkv5_op.cpp](RWKV-v4neo/cuda/wkv5_op.cpp)
- [RWKV-v4neo/img_demoAE.py](RWKV-v4neo/img_demoAE.py)
- [RWKV-v4neo/run.py](RWKV-v4neo/run.py)
- [RWKV-v4neo/src/dataset.py](RWKV-v4neo/src/dataset.py)
- [RWKV-v4neo/src/model.py](RWKV-v4neo/src/model.py)
- [RWKV-v4neo/src/model_run.py](RWKV-v4neo/src/model_run.py)
- [RWKV-v4neo/src/utils.py](RWKV-v4neo/src/utils.py)
- [RWKV-v4neo/verify.py](RWKV-v4neo/verify.py)
- [RWKV-v5/cuda/wkv6_cuda.cu](RWKV-v5/cuda/wkv6_cuda.cu)
- [RWKV-v5/cuda/wkv6_op.cpp](RWKV-v5/cuda/wkv6_op.cpp)
- [RWKV-v5/src/model.py](RWKV-v5/src/model.py)
- [RWKV-v7/README.md](RWKV-v7/README.md)
- [RWKV-v7/cuda/wkv7.cu](RWKV-v7/cuda/wkv7.cu)
- [RWKV-v7/cuda/wkv7_op.cpp](RWKV-v7/cuda/wkv7_op.cpp)
- [RWKV-v7/misc/lambada_test.jsonl](RWKV-v7/misc/lambada_test.jsonl)
- [RWKV-v7/rwkv_v7_demo.py](RWKV-v7/rwkv_v7_demo.py)
- [RWKV-v7/train_temp/README.md](RWKV-v7/train_temp/README.md)
- [RWKV-v7/train_temp/demo-training-prepare.sh](RWKV-v7/train_temp/demo-training-prepare.sh)
- [RWKV-v7/train_temp/demo-training-run.sh](RWKV-v7/train_temp/demo-training-run.sh)
- [RWKV-v7/train_temp/rwkv7_train_simplified.py](RWKV-v7/train_temp/rwkv7_train_simplified.py)
- [RWKV-v7/train_temp/src/model.py](RWKV-v7/train_temp/src/model.py)
- [RWKV-v7/train_temp/train.py](RWKV-v7/train_temp/train.py)
- [RWKV-v8/README.md](RWKV-v8/README.md)

</details>



This page provides definitions and implementation details for core concepts, architectural components, and repository-specific jargon used throughout the RWKV-LM codebase.

## Core Architectural Terms

### RWKV
The name of the architecture, derived from its four primary parameters: **R**eceptance, **W**eight, **K**ey, and **V**alue [README.md:1-1](). It is a parallelizable RNN that achieves Transformer-level performance while maintaining linear complexity $O(L)$ in time and constant complexity $O(1)$ in space for inference [README.md:9-11]().

### WKV Operation
The Weighted Key-Value (WKV) operation is the fundamental mechanism that replaces standard Dot-Product Attention. It is implemented via custom CUDA kernels to maintain efficiency [RWKV-v4neo/src/model.py:47-78]().

| Term | Description | Code Entity |
|:---|:---|:---|
| **Receptance (R)** | Acts as the "gate" for the information, similar to the "query" in Transformers but processed through a sigmoid. | `r` in `RUN_CUDA` [RWKV-v4neo/src/model.py:134-135]() |
| **Weight (W)** | Represents the time-decay factor for the hidden state. | `w` in `RWKV7_OP` [RWKV-v7/rwkv_v7_demo.py:165-166]() |
| **Key (K)** | The information "address" used to update the state. | `k` in `WKV.forward` [RWKV-v4neo/src/model.py:49-62]() |
| **Value (V)** | The actual content stored in the state. | `v` in `WKV.forward` [RWKV-v4neo/src/model.py:49-62]() |

**Data Flow: Token to Hidden State (v4neo)**
```mermaid
graph TD
    subgraph "Natural Language Space"
    Prompt["Input Text"]
    end

    subgraph "Code Entity Space"
    Tokenizer["RWKV_TOKENIZER (src/utils.py)"]
    Model["RWKV_RNN (src/model_run.py)"]
    WKV_Kernel["WKV.forward (src/model.py)"]
    
    Prompt --> Tokenizer
    Tokenizer -->|"List[int]"| Model
    Model -->|"r, w, k, v tensors"| WKV_Kernel
    WKV_Kernel -->|"y (Output)"| Model
    end
```
Sources: [RWKV-v4neo/src/model.py:47-62](), [RWKV-v4neo/run.py:133-146](), [README.md:1-1]()

---

## Model Versions & Internal Names

### RWKV-v7 "Goose"
The latest generation (internal variant `x070`) featuring "Wind Backstepping" and a meta-in-context learning approach [README.md:9-11](). It introduces complex gating and value residuals [RWKV-v7/train_temp/src/model.py:43-82]().

### RWKV-v8 "Heron"
An upcoming version integrating **ROSA** (Rapid Online Suffix Automaton) to enhance discrete memory and pattern matching capabilities [RWKV-v8/README.md:1-15]().

### x060 / x052
Internal version identifiers for RWKV-6 and RWKV-5 respectively. RWKV-6 introduced "Time-Mixing" enhancements and more granular decay controls [RWKV-v5/src/model.py:77-133]().

---

## Training & Data Jargon

### Binidx
A binary data format used for high-performance training. It consists of a `.bin` file containing raw token IDs and a `.idx` file containing metadata [RWKV-v4neo/src/dataset.py:18-25]().

### Magic Prime
A specific prime number (satisfying $3n+2$) used in the `MyDataset` class to shuffle data indices deterministically across multiple nodes without full-memory overhead [RWKV-v7/train_temp/demo-training-run.sh:48-50](), [RWKV-v4neo/src/dataset.py:54-56]().

### Fancy Initialization
A repository-specific term for the custom weight initialization strategy that ensures training stability and enables "spike-free" scaling [README.md:50-54](). Implementation varies by version but typically involves specific ratios for layer IDs [RWKV-v4neo/src/model.py:153-162]().

**Training Pipeline Entity Mapping**
```mermaid
graph LR
    subgraph "System Logic"
    DL["Data Loading"]
    OPT["Optimization"]
    CKPT["Checkpointing"]
    end

    subgraph "Code Entities"
    MDS["MyDataset (src/dataset.py)"]
    PL["PyTorch Lightning (train.py)"]
    DS["DeepSpeed (demo-training-run.sh)"]
    Init["fancy_init (src/model.py)"]
    
    DL --- MDS
    OPT --- PL
    OPT --- DS
    CKPT --- PL
    Init -.-> OPT
    end
```
Sources: [RWKV-v4neo/src/dataset.py:14-103](), [RWKV-v7/train_temp/train.py:1-50](), [RWKV-v7/train_temp/demo-training-run.sh:56-62]()

---

## Implementation Components

### Time-Mixing (TMix)
The block responsible for mixing information across different time steps (recurrent component). In RWKV-v7, this is heavily optimized via the `rwkv7_tmix_mix6` kernel [RWKV-v7/train_temp/src/model.py:118-137]().

### Channel-Mixing (CMix)
The block responsible for mixing information within the same time step across different feature channels, analogous to a Feed-Forward Network (FFN) in Transformers [RWKV-v7/train_temp/src/model.py:86-114]().

### State-Passing
A technique used to process sequences longer than the training context window by passing the final RNN state of one chunk as the initial state of the next [RWKV-v4neo/src/model.py:40-41]().

### PreLN
A design choice where LayerNorm is applied before the mixing blocks. RWKV specifically uses standard `LayerNorm` instead of `RMSNorm` to facilitate better initial states [README.md:47-48]().

| Term | Implementation File | Key Class/Function |
|:---|:---|:---|
| **Tokenizer** | `RWKV-v7/rwkv_v7_demo.py` | `RWKV_TOKENIZER` [Line 53]() |
| **WKV Kernel** | `RWKV-v5/cuda/wkv6_cuda.cu` | `kernel_forward` [Line 7]() |
| **Training Loop** | `RWKV-v7/train_temp/train.py` | `pl.LightningModule` [Line 9]() |
| **RNN Inference** | `RWKV-v4neo/src/model_run.py` | `RWKV_RNN` [Line 133]() |

Sources: [RWKV-v7/train_temp/src/model.py:86-137](), [README.md:47-50](), [RWKV-v4neo/src/model.py:40-41](), [RWKV-v7/rwkv_v7_demo.py:53-129]()