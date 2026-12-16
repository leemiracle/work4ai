<!-- source: DeepWiki mcp.deepwiki.com · repo BlinkDL/RWKV-LM · page 5 Inference · fetched 2026-11-19 -->

# Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RWKV-v4neo/img_demoAE.py](RWKV-v4neo/img_demoAE.py)
- [RWKV-v4neo/run.py](RWKV-v4neo/run.py)
- [RWKV-v4neo/src/model_run.py](RWKV-v4neo/src/model_run.py)
- [RWKV-v4neo/src/utils.py](RWKV-v4neo/src/utils.py)
- [RWKV-v4neo/verify.py](RWKV-v4neo/verify.py)
- [RWKV-v7/README.md](RWKV-v7/README.md)
- [RWKV-v7/cuda/wkv7.cu](RWKV-v7/cuda/wkv7.cu)
- [RWKV-v7/cuda/wkv7_op.cpp](RWKV-v7/cuda/wkv7_op.cpp)
- [RWKV-v7/misc/lambada_test.jsonl](RWKV-v7/misc/lambada_test.jsonl)
- [RWKV-v7/rwkv_v7_demo.py](RWKV-v7/rwkv_v7_demo.py)

</details>



This document provides an overview of inference capabilities in RWKV models, covering the core concepts, execution modes, and performance optimizations that enable text generation. For version-specific inference details, see [RWKV-v7 Inference](#5.1), [RWKV-v5 Inference](#5.2), or [RWKV-v4neo Inference](#5.3). For detailed information about inference modes, tokenization, and sampling, see [RNN Mode vs GPT Mode](#5.4), [Tokenization](#5.5), and [Sampling Strategies](#5.6).

## Overview

RWKV models support multiple inference modes optimized for different use cases:

- **GPT Mode**: Parallel processing of entire sequences, efficient for prompt prefilling [RWKV-v7/rwkv_v7_demo.py:17-19]().
- **RNN Mode**: Sequential token-by-token generation with constant memory, efficient for autoregressive generation [RWKV-v7/README.md:9]().
- **Hybrid Mode**: Combines GPT mode for initial prompt processing with RNN mode for generation [RWKV-v7/README.md:11]().

All inference modes share common components including tokenization via `RWKV_TOKENIZER` [RWKV-v7/rwkv_v7_demo.py:53-57](), state management for recurrent processing [RWKV-v4neo/src/model_run.py:119-120](), and sampling strategies for token selection [RWKV-v4neo/src/utils.py:49-51]().

Sources: [RWKV-v7/README.md:1-12](), [RWKV-v7/rwkv_v7_demo.py:17-19](), [RWKV-v4neo/src/model_run.py:119-120](), [RWKV-v4neo/src/utils.py:49-51]()

## Inference Modes

```mermaid
graph TB
    subgraph "GPT Mode"
        GPT_Input["Prompt Tokens<br/>[B, T]"]
        GPT_Process["Parallel Processing<br/>RWKV7_OP in rwkv_v7_demo.py"]
        GPT_Output["Logits [B, T, vocab_size]"]
        GPT_Input --> GPT_Process
        GPT_Process --> GPT_Output
    end
    
    subgraph "RNN Mode"
        RNN_State["State<br/>List of Tensors"]
        RNN_Token["Single Token"]
        RNN_Process["RWKV_RNN.forward in model_run.py"]
        RNN_Output["Logits + Updated State"]
        RNN_State --> RNN_Process
        RNN_Token --> RNN_Process
        RNN_Process --> RNN_Output
        RNN_Output -.-> RNN_State
    end
    
    subgraph "Hybrid Mode"
        Hybrid_Prompt["Prompt Tokens"]
        Hybrid_GPT["GPT Mode Prefill<br/>forward(preprocess_only=True)"]
        Hybrid_State["Final State"]
        Hybrid_RNN["RNN Mode Generation<br/>forward(x, state)"]
        Hybrid_Tokens["Generated Tokens"]
        Hybrid_Prompt --> Hybrid_GPT
        Hybrid_GPT --> Hybrid_State
        Hybrid_State --> Hybrid_RNN
        Hybrid_RNN --> Hybrid_Tokens
    end
```

**GPT Mode** processes entire sequences in parallel. In `rwkv_v7_demo.py`, the `RWKV7_OP` handles sequence processing, utilizing either the custom CUDA kernel or a JIT-scripted loop for non-CUDA environments [RWKV-v7/rwkv_v7_demo.py:135-191]().

**RNN Mode** processes tokens sequentially. The `RWKV_RNN` class in `RWKV-v4neo/src/model_run.py` maintains a recurrent state [RWKV-v4neo/src/model_run.py:35-44](). Each call to `forward` updates the state based on the current token, achieving O(1) time complexity per token relative to context length [RWKV-v4neo/run.py:202-206]().

**Hybrid Mode** is used in `RWKV-v4neo/run.py` to handle long prompts. It first iterates through the prompt tokens with `preprocess_only=True` to build the `init_state` [RWKV-v4neo/run.py:187-192](), then switches to full generation for subsequent tokens [RWKV-v4neo/run.py:206]().

Sources: [RWKV-v7/rwkv_v7_demo.py:135-191](), [RWKV-v4neo/src/model_run.py:35-44](), [RWKV-v4neo/run.py:187-206]()

## Inference Pipeline

**Inference Pipeline: From Text to Generated Output**

```mermaid
graph LR
    Text["Input Text"]
    Tokenizer["RWKV_TOKENIZER in rwkv_v7_demo.py"]
    Tokens["Token IDs"]
    Model["RWKV_RNN in model_run.py"]
    Logits["Logits"]
    Sampler["sample_logits in utils.py"]
    NextToken["Next Token ID"]
    Decoder["tokenizer.decode"]
    Output["Generated Text"]
    
    Text --> Tokenizer
    Tokenizer --> Tokens
    Tokens --> Model
    Model --> Logits
    Logits --> Sampler
    Sampler --> NextToken
    NextToken --> Decoder
    Decoder --> Output
    NextToken -.->|"Autoregressive Loop"| Model
```

The inference pipeline consists of several stages:

1. **Tokenization**: `RWKV_TOKENIZER.encode()` converts input text to token IDs [RWKV-v7/rwkv_v7_demo.py:112-113](). It uses precomputed tables like `self.table` for fast matching [RWKV-v7/rwkv_v7_demo.py:74-77]().
2. **Model Forward Pass**: Token IDs are processed through `RWKV_RNN.forward` to produce logits and update the recurrent `state` [RWKV-v4neo/src/model_run.py:35-112]().
3. **Sampling**: `sample_logits()` selects the next token using `temperature`, `top_p`, and `top_k` [RWKV-v4neo/src/utils.py:49-82]().
4. **Decoding**: `RWKV_TOKENIZER.decode()` converts token IDs back to UTF-8 text [RWKV-v7/rwkv_v7_demo.py:115-116]().

Sources: [RWKV-v7/rwkv_v7_demo.py:53-128](), [RWKV-v4neo/src/model_run.py:35-112](), [RWKV-v4neo/src/utils.py:49-82]()

## State Management

**RWKV State Structure (per layer)**

```mermaid
graph TB
    subgraph "State Components per Layer in RWKV-v4neo"
        FFN_XX["state[5*i+0]: ffn_xx"]
        ATT_XX["state[5*i+1]: att_xx"]
        ATT_AA["state[5*i+2]: att_aa"]
        ATT_BB["state[5*i+3]: att_bb"]
        ATT_PP["state[5*i+4]: att_pp"]
    end
    
    subgraph "State Update Logic"
        FF["FF method in model_run.py"]
        SA["SA method in model_run.py"]
        FFN_XX -.-> FF
        ATT_XX -.-> SA
        ATT_AA -.-> SA
        ATT_BB -.-> SA
        ATT_PP -.-> SA
    end
```

State management is critical for RNN-mode inference. In `RWKV-v4neo`, the state is structured as a list of tensors where each layer `i` manages 5 components [RWKV-v4neo/src/model_run.py:119-120]():

- **`ffn_xx`**: Time-mixing input for Channel-Mixing [RWKV-v4neo/src/model_run.py:124-134]().
- **`att_xx`**: Time-mixing input for Time-Mixing [RWKV-v4neo/src/model_run.py:145-158]().
- **`att_aa`, `att_bb`, `att_pp`**: Recurrent accumulation buffers for the WKV operation [RWKV-v4neo/src/model_run.py:170-185]().

Sources: [RWKV-v4neo/src/model_run.py:119-185]()

## CUDA Acceleration

**WKV CUDA Kernel Integration**

```mermaid
graph TB
    subgraph "Python Layer"
        Model["RWKV7_OP in rwkv_v7_demo.py"]
        WKV7_Func["WKV_7.apply"]
        Model --> WKV7_Func
    end
    
    subgraph "Torch Extension"
        LoadExt["torch.utils.cpp_extension.load"]
        CppExt["cuda/wkv7_op.cpp"]
        CudaKernel["cuda/wkv7.cu"]
        LoadExt --> CppExt
        LoadExt --> CudaKernel
    end
    
    subgraph "CUDA Implementation"
        Forward["forward in wkv7_op.cpp"]
        CudaForward["cuda_forward in wkv7.cu"]
        KernelLaunch["kernel_forward kernel"]
        Forward --> CudaForward
        CudaForward --> KernelLaunch
    end
    
    WKV7_Func -.->|"Calls"| Forward
```

RWKV uses custom CUDA kernels for the core WKV operation to achieve high performance. In RWKV-v7, this is loaded dynamically using `torch.utils.cpp_extension.load` [RWKV-v7/rwkv_v7_demo.py:137-140](). The C++ binding in `wkv7_op.cpp` [RWKV-v7/cuda/wkv7_op.cpp:9-11]() calls the `cuda_forward` function defined in `wkv7.cu` [RWKV-v7/cuda/wkv7.cu:51-55](), which launches the `kernel_forward` GPU kernel [RWKV-v7/cuda/wkv7.cu:9-49]().

Sources: [RWKV-v7/rwkv_v7_demo.py:135-166](), [RWKV-v7/cuda/wkv7_op.cpp:1-16](), [RWKV-v7/cuda/wkv7.cu:1-56]()

## Tokenizer Implementation

The `RWKV_TOKENIZER` class implements a custom BPE-style tokenizer [RWKV-v7/rwkv_v7_demo.py:53](). It supports:
- **Encoding**: Converts strings to bytes and then to token IDs using a greedy longest-match strategy [RWKV-v7/rwkv_v7_demo.py:88-113]().
- **Decoding**: Converts token IDs back to bytes and then to a UTF-8 string [RWKV-v7/rwkv_v7_demo.py:109-116]().
- **Vocabulary**: Loads from a specific file like `rwkv_vocab_v20230424.txt` [RWKV-v7/rwkv_v7_demo.py:129]().

In `RWKV-v4neo`, the tokenizer also supports a "char mode" for character-level models and can wrap `transformers` tokenizers for the Pile dataset [RWKV-v4neo/src/utils.py:16-37]().

Sources: [RWKV-v7/rwkv_v7_demo.py:53-129](), [RWKV-v4neo/src/utils.py:16-47]()

## Sampling Strategies

The `sample_logits` function in `RWKV-v4neo/src/utils.py` controls how the model chooses the next token [RWKV-v4neo/src/utils.py:49]():
- **Temperature**: Scales the logits before softmax to control randomness [RWKV-v4neo/src/utils.py:70-80]().
- **Top-p (Nucleus)**: Filters tokens based on cumulative probability [RWKV-v4neo/src/utils.py:65-78]().
- **Device Support**: Includes specific implementations for both CPU and GPU (CUDA) sampling [RWKV-v4neo/src/utils.py:63-82]().

Sources: [RWKV-v4neo/src/utils.py:49-82]()

## Model Evaluation

RWKV-LM includes scripts for verifying model consistency and evaluating performance. `RWKV-v4neo/verify.py` compares the outputs of the training model (`RWKV`) against the inference model (`RWKV_RNN`) to ensure mathematical parity [RWKV-v4neo/verify.py:43-105](). Benchmarking datasets like LAMBADA are used to measure the model's linguistic prediction accuracy [RWKV-v7/misc/lambada_test.jsonl:1-22]().

Sources: [RWKV-v4neo/verify.py:43-105](), [RWKV-v7/misc/lambada_test.jsonl:1-22]()

---

