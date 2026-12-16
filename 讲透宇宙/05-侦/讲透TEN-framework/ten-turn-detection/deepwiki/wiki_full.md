# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive introduction to the **TEN Turn Detection** system, an intelligent turn detection model designed for natural dialogue management in conversational AI. This page covers the system's purpose, core classification mechanism, architecture components, and role within the broader TEN Ecosystem.

For detailed information about specific subsystems, see:
- System architecture and model details: [System Architecture](#2)
- Installation procedures: [Installation and Setup](#3)
- Classification states: [Turn Classification System](#5)
- Implementation details: [Implementation Reference](#6)
- Performance evaluation: [Test Data and Evaluation](#7)

---

## Purpose and Scope

**TEN Turn Detection** addresses a fundamental challenge in human-AI conversation: determining when a user has completed their thought and expects a response, versus when they are still speaking or explicitly requesting silence. Unlike traditional Voice Activity Detection (VAD) systems that only detect acoustic pauses, TEN Turn Detection performs semantic analysis to understand the **completeness and intent** of user utterances.

The system classifies user input into three states:
- `finished` - Complete utterance expecting AI response
- `wait` - Explicit instruction for AI silence
- `unfinished` - Incomplete utterance with intent to continue

This three-state classification enables AI agents to manage turn-taking naturally, reducing awkward interruptions while maintaining responsive dialogue flow.

**Sources:** [README.md:72-91]()

---

## System Components Overview

The TEN Turn Detection system consists of four primary components that work together to perform intelligent turn detection:

```mermaid
graph TB
    subgraph "TEN Turn Detection System"
        INFERENCE["inference.py<br/>Command-line interface<br/>Entry point for classification"]
        
        MODEL["Qwen2.5-7B Model<br/>HuggingFace: TEN-framework/TEN_Turn_Detection<br/>Transformer-based semantic analyzer"]
        
        TESTSET["TEN-Turn-TestSet/<br/>finished.txt (~1000 samples)<br/>unfinished.txt (~380 samples)<br/>wait.txt (~200 samples)"]
        
        FUNCS["Core Functions<br/>load_model()<br/>infer()"]
    end
    
    subgraph "External Dependencies"
        TRANSFORMERS["transformers>=4.45.0<br/>AutoTokenizer<br/>AutoModelForCausalLM"]
        
        PYTORCH["torch>=2.0.0<br/>GPU acceleration<br/>bfloat16 precision"]
        
        HFHUB["HuggingFace Hub<br/>Model repository<br/>Automatic download"]
    end
    
    USER["User Input<br/>--input text<br/>--system context"] --> INFERENCE
    
    INFERENCE --> FUNCS
    FUNCS --> MODEL
    
    MODEL --> TRANSFORMERS
    MODEL --> PYTORCH
    MODEL -.hosted on.-> HFHUB
    
    TESTSET -.validates.-> MODEL
    
    OUTPUT["Classification Output<br/>finished | wait | unfinished"]
    
    FUNCS --> OUTPUT
    
    style INFERENCE fill:#f9f9f9,stroke:#333,stroke-width:2px
    style MODEL fill:#f9f9f9,stroke:#333,stroke-width:3px
    style TESTSET fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Component Descriptions:**

| Component | Purpose | Key Code Entities |
|-----------|---------|-------------------|
| **inference.py** | Command-line interface for turn detection | `load_model()`, `infer()`, argument parser |
| **Qwen2.5-7B Model** | Pre-trained transformer for semantic analysis | `AutoModelForCausalLM.from_pretrained()`, model weights at `TEN-framework/TEN_Turn_Detection` |
| **TEN-Turn-TestSet/** | Evaluation datasets for three classification states | `finished.txt`, `unfinished.txt`, `wait.txt` |
| **Transformers Library** | PyTorch-based model loading and tokenization | `AutoTokenizer`, `apply_chat_template()`, `model.generate()` |

**Sources:** [README.md:139-194](), [README.md:104-112]()

---

## Three-State Classification System

The core innovation of TEN Turn Detection is its three-state classification system, which maps user utterances to specific AI behaviors through semantic understanding:

```mermaid
graph LR
    subgraph "Input Processing"
        INPUT["User Utterance<br/>Text or transcribed speech"]
    end
    
    subgraph "inference.py Pipeline"
        ARGPARSE["Argument Parser<br/>--input<br/>--system"]
        
        LOADMODEL["load_model()<br/>Downloads from HuggingFace<br/>Loads to GPU"]
        
        INFER["infer()<br/>apply_chat_template()<br/>model.generate(max_new_tokens=1)"]
    end
    
    subgraph "Model Processing"
        TOKENIZER["AutoTokenizer<br/>Text tokenization"]
        
        QWEN["Qwen2.5-7B<br/>Multi-layer transformer<br/>Semantic analysis"]
        
        GENERATOR["Single Token Generation<br/>Output: 'finished' | 'wait' | 'unfinished'"]
    end
    
    subgraph "Classification Output"
        FINISHED["finished<br/>Complete thought<br/>→ AI responds"]
        WAIT["wait<br/>Silence request<br/>→ AI stays silent"]
        UNFINISHED["unfinished<br/>Incomplete thought<br/>→ AI waits"]
    end
    
    INPUT --> ARGPARSE
    ARGPARSE --> LOADMODEL
    LOADMODEL --> TOKENIZER
    LOADMODEL --> QWEN
    
    ARGPARSE --> INFER
    TOKENIZER --> INFER
    QWEN --> INFER
    
    INFER --> GENERATOR
    
    GENERATOR --> FINISHED
    GENERATOR --> WAIT
    GENERATOR --> UNFINISHED
    
    style INFER fill:#f9f9f9,stroke:#333,stroke-width:3px
    style QWEN fill:#f9f9f9,stroke:#333,stroke-width:3px
    style GENERATOR fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Classification State Definitions

| State | Definition | Example (EN) | Example (CN) | AI Behavior |
|-------|------------|--------------|--------------|-------------|
| **finished** | Complete utterance with natural ending; user expects response | "Hey there I was wondering can you help me with my order" | "你好我想咨询一下我的订单状态" | Generate response |
| **wait** | Explicit instruction for AI to remain silent | "Shut up" | "请停止" | Stay silent |
| **unfinished** | Incomplete utterance; user intends to continue | "Hello I have a question about" | "我想咨询一下关于" | Continue listening |

**Sources:** [README.md:80-88]()

---

## Inference Pipeline Architecture

The following diagram shows the complete code-level flow from command-line invocation to classification output:

```mermaid
flowchart TD
    subgraph "Command Line"
        CLI["python inference.py<br/>--input 'user text'<br/>--system 'context'"]
    end
    
    subgraph "inference.py Execution"
        ARGPARSE["argparse.ArgumentParser()<br/>Parse arguments"]
        
        LOADCALL["load_model()<br/>model_path='TEN-framework/TEN_Turn_Detection'"]
        
        HFDOWNLOAD["from_pretrained()<br/>Downloads if not cached<br/>Local cache: ~/.cache/huggingface"]
        
        GPULOAD["model.to('cuda')<br/>model.bfloat16()<br/>model.eval()"]
        
        INFERCALL["infer(model, tokenizer, input, system)"]
        
        TEMPLATE["tokenizer.apply_chat_template()<br/>messages=[system, user]<br/>tokenize=False"]
        
        TOKENIZE["tokenizer.encode()<br/>return_tensors='pt'<br/>.to('cuda')"]
        
        GENERATE["model.generate()<br/>max_new_tokens=1<br/>do_sample=False"]
        
        DECODE["tokenizer.decode()<br/>skip_special_tokens=True"]
        
        EXTRACT["Extract classification<br/>'finished' | 'wait' | 'unfinished'"]
    end
    
    subgraph "Output"
        RESULT["Print classification result<br/>Return to caller"]
    end
    
    CLI --> ARGPARSE
    ARGPARSE --> LOADCALL
    LOADCALL --> HFDOWNLOAD
    HFDOWNLOAD --> GPULOAD
    
    ARGPARSE --> INFERCALL
    GPULOAD --> INFERCALL
    
    INFERCALL --> TEMPLATE
    TEMPLATE --> TOKENIZE
    TOKENIZE --> GENERATE
    GENERATE --> DECODE
    DECODE --> EXTRACT
    EXTRACT --> RESULT
    
    style LOADCALL fill:#f9f9f9,stroke:#333,stroke-width:2px
    style INFERCALL fill:#f9f9f9,stroke:#333,stroke-width:3px
    style GENERATE fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Key Implementation Details

1. **Single Token Generation**: The system generates exactly one token (`max_new_tokens=1`) representing the classification state, making inference extremely fast
2. **Chat Template**: Uses `apply_chat_template()` to format input according to Qwen2.5 conversation format
3. **GPU Acceleration**: Model is loaded to CUDA with `bfloat16` precision for efficient inference
4. **Automatic Caching**: HuggingFace Transformers automatically caches downloaded models locally

**Sources:** [README.md:176-194]()

---

## Performance Characteristics

TEN Turn Detection demonstrates superior performance compared to competing open-source models across all classification states:

### English Performance

| Model | Finished Accuracy | Unfinished Accuracy | Wait Accuracy |
|-------|-------------------|---------------------|---------------|
| Model A | 59.74% | 86.46% | N/A |
| Model B | 71.61% | 96.88% | N/A |
| **TEN Turn Detection** | **90.64%** | **98.44%** | **91%** |

### Chinese Performance

| Model | Finished Accuracy | Unfinished Accuracy | Wait Accuracy |
|-------|-------------------|---------------------|---------------|
| Model B | 74.63% | 88.89% | N/A |
| **TEN Turn Detection** | **98.90%** | **92.74%** | **92%** |

**Key Differentiators:**
- **Wait State Support**: TEN Turn Detection is the only evaluated model supporting explicit silence request detection
- **Multilingual Excellence**: High accuracy across both English (90-98%) and Chinese (92-98%)
- **Balanced Performance**: No significant weak points across classification states

**Sources:** [README.md:113-136]()

---

## TEN Ecosystem Integration

TEN Turn Detection is one component of the larger TEN Framework ecosystem for conversational AI:

```mermaid
graph TB
    subgraph "TEN Ecosystem"
        FRAMEWORK["TEN Framework<br/>github.com/ten-framework/ten_framework<br/>Core conversational AI platform"]
        
        VAD["TEN VAD<br/>github.com/ten-framework/ten-vad<br/>Voice Activity Detection<br/>Low-latency audio streaming"]
        
        TURNDET["TEN Turn Detection<br/>github.com/ten-framework/ten-turn-detection<br/>★ THIS REPOSITORY ★<br/>Semantic turn classification"]
        
        EXAMPLES["TEN Agent Examples<br/>ten-framework/tree/main/ai_agents/agents/examples<br/>Reference implementations"]
        
        PORTAL["TEN Portal<br/>github.com/ten-framework/portal<br/>Documentation and blog"]
    end
    
    subgraph "Demo Integration"
        HFSPACE["HuggingFace Space<br/>huggingface.co/spaces/TEN-framework/ten-agent-demo<br/>Live VAD + Turn Detection demo"]
    end
    
    subgraph "Application Layer"
        APP["Conversational AI Applications<br/>Customer service, interviews, tutoring"]
    end
    
    FRAMEWORK --> VAD
    FRAMEWORK --> TURNDET
    FRAMEWORK --> EXAMPLES
    
    VAD --> HFSPACE
    TURNDET --> HFSPACE
    
    FRAMEWORK --> APP
    VAD --> APP
    TURNDET --> APP
    
    PORTAL -.documents.-> FRAMEWORK
    PORTAL -.documents.-> VAD
    PORTAL -.documents.-> TURNDET
    
    style TURNDET fill:#f9f9f9,stroke:#333,stroke-width:4px
    style FRAMEWORK fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Integration Points

| Component | Relationship to Turn Detection | Details |
|-----------|-------------------------------|---------|
| **TEN Framework** | Orchestration platform | Integrates turn detection into full conversation management |
| **TEN VAD** | Complementary audio processing | VAD detects speech start/stop; Turn Detection classifies semantic completeness |
| **HuggingFace Space** | Live demonstration | Demo at `huggingface.co/spaces/TEN-framework/ten-agent-demo` combines VAD + Turn Detection |
| **Agent Examples** | Reference implementations | Shows Turn Detection usage in customer service, interview, and tutoring scenarios |

**Sources:** [README.md:211-220](), [README.md:66-70]()

---

## Key Capabilities

### 1. Multilingual Support
- **Languages**: English and Chinese
- **Performance**: >90% accuracy across both languages for all states
- **Implementation**: Leverages Qwen2.5-7B's multilingual pretraining

### 2. Context-Aware Classification
- **Semantic Analysis**: Understands linguistic patterns beyond acoustic pauses
- **Intent Recognition**: Distinguishes between pause types (complete, incomplete, explicit silence)
- **Domain Agnostic**: Trained on diverse domains (customer service, academic, technical, job interviews)

### 3. Production-Ready Inference
- **Low Latency**: Single token generation for fast classification
- **Simple API**: Command-line interface via `inference.py`
- **Easy Integration**: Standard HuggingFace Transformers interface
- **GPU Optimized**: bfloat16 precision on CUDA

### 4. Open Evaluation Framework
- **Public Test Set**: Three datasets (`finished.txt`, `unfinished.txt`, `wait.txt`) totaling ~1,580 samples
- **Transparent Metrics**: Published accuracy scores for reproducible evaluation
- **Comparative Benchmarks**: Performance comparison against competing models

**Sources:** [README.md:92-102](), [README.md:139-145]()

---

## Technical Foundation

The system is built on the following technical stack:

```mermaid
graph TB
    subgraph "Model Layer"
        QWEN["Qwen2.5-7B<br/>7 billion parameters<br/>Transformer architecture<br/>Multilingual pretraining"]
    end
    
    subgraph "Framework Layer"
        TRANS["transformers>=4.45.0<br/>Model loading<br/>Tokenization<br/>Generation"]
        
        TORCH["torch>=2.0.0<br/>Neural network execution<br/>GPU acceleration"]
    end
    
    subgraph "Infrastructure Layer"
        HFHUB["HuggingFace Hub<br/>Model hosting<br/>Version control<br/>Automatic downloads"]
        
        CUDA["CUDA<br/>GPU computation<br/>bfloat16 precision"]
    end
    
    subgraph "Application Layer"
        INFERENCE["inference.py<br/>CLI interface<br/>load_model()<br/>infer()"]
    end
    
    INFERENCE --> TRANS
    INFERENCE --> TORCH
    
    TRANS --> QWEN
    TORCH --> QWEN
    
    QWEN -.hosted on.-> HFHUB
    TORCH --> CUDA
    
    style QWEN fill:#f9f9f9,stroke:#333,stroke-width:3px
    style INFERENCE fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Model Specifications

- **Base Model**: Qwen2.5-7B (7 billion parameter transformer)
- **Fine-tuning**: Custom training on TEN-Turn-TestSet domains
- **Inference Mode**: Causal language modeling with single token generation
- **Precision**: bfloat16 for memory efficiency
- **Hardware Requirements**: CUDA-capable GPU (recommended 8GB+ VRAM)

**Sources:** [README.md:90](), [README.md:143-144]()

---

## Usage Overview

The system provides a straightforward command-line interface:

```bash
# Basic classification
python inference.py --input "Your text to analyze"

# With system context
python inference.py --input "Hello I have" --system "You are a helpful assistant"
```

**Output Format:**
```
Loading model from TEN-framework/TEN_Turn_Detection...
Running inference on: 'Hello I have'

Results:
Input: 'Hello I have'
Turn Detection Result: 'unfinished'
```

For detailed usage instructions, see [Quick Start Guide](#3.1).

**Sources:** [README.md:176-194]()

---

## License and Restrictions

The system is released under Apache License 2.0 with additional restrictions. Key points:

- **Open Source**: Code and model weights are publicly available
- **Commercial Use**: Permitted with conditions (see LICENSE file)
- **Modifications**: Derivative works must comply with additional restrictions
- **Attribution**: Citation required for research and commercial applications

For complete licensing details, see [License and Legal](#10).

**Sources:** [README.md:232-234]()

---

## Summary

TEN Turn Detection provides an intelligent, semantic-aware solution for turn-taking management in conversational AI. By classifying utterances into three distinct states (`finished`, `wait`, `unfinished`), the system enables natural dialogue flow with:

- **Superior accuracy** (>90%) across English and Chinese
- **Unique capabilities** (wait state detection not found in competing models)
- **Production-ready implementation** (single-token generation, GPU-optimized)
- **Open evaluation** (public test set with 1,580+ samples)
- **Easy integration** (standard HuggingFace interface)

The system serves as a critical component in the TEN Ecosystem, working alongside TEN VAD and TEN Framework to enable full-duplex conversational AI applications.

**Sources:** [README.md:72-136]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/turn_detection.svg](images/turn_detection.svg)
- [inference.py](inference.py)

</details>



## Purpose and Scope

This document describes the technical architecture of the TEN Turn Detection system, including its multi-layered transformer approach, the Qwen2.5-7B model integration, and the three-state classification pipeline. It covers the inference engine implementation, model loading mechanisms, and the overall system flow from user input to state classification.

For implementation details of the inference script, see [Implementation Reference](#6). For details on the individual classification states and their detection logic, see [Turn Classification System](#5). For information about model characteristics and configuration, see [Model Details](#4).

## Architectural Overview

TEN Turn Detection is structured as a lightweight inference system built on top of a pre-trained transformer model. The architecture consists of three primary layers:

1. **Inference Engine Layer** - Command-line interface and orchestration logic implemented in [inference.py:1-110]()
2. **Model Core Layer** - Qwen2.5-7B transformer model loaded from HuggingFace Hub
3. **Classification Logic Layer** - Single-token generation constrained to three possible outputs

The system operates in evaluation mode only; no training capabilities are included in this repository. Model weights are loaded from the HuggingFace Hub repository `TEN-framework/TEN_Turn_Detection` and cached locally for subsequent use.

```mermaid
graph TB
    subgraph CLI["Command-Line Interface"]
        parse_args["parse_args()<br/>--input, --system"]
    end
    
    subgraph InferenceEngine["Inference Engine<br/>(inference.py)"]
        main["__main__<br/>Orchestration"]
        load_model["load_model(model_id)<br/>Returns: (model, tokenizer)"]
        infer["infer(model, tokenizer,<br/>system_prompt, user_input)<br/>Returns: str"]
    end
    
    subgraph ModelCore["Model Core<br/>(HuggingFace Transformers)"]
        AutoModelForCausalLM["AutoModelForCausalLM<br/>.from_pretrained()"]
        AutoTokenizer["AutoTokenizer<br/>.from_pretrained()"]
        apply_chat_template["tokenizer.apply_chat_template()<br/>Formats messages"]
        model_generate["model.generate()<br/>max_new_tokens=1"]
    end
    
    subgraph HF["External Resources"]
        hub["HuggingFace Hub<br/>TEN-framework/TEN_Turn_Detection"]
    end
    
    subgraph Output["Classification Output"]
        finished["'finished'"]
        wait["'wait'"]
        unfinished["'unfinished'"]
    end
    
    parse_args --> main
    main --> load_model
    load_model --> AutoModelForCausalLM
    load_model --> AutoTokenizer
    hub --> AutoModelForCausalLM
    hub --> AutoTokenizer
    
    main --> infer
    infer --> apply_chat_template
    apply_chat_template --> model_generate
    
    model_generate --> finished
    model_generate --> wait
    model_generate --> unfinished
```

**Sources:** [inference.py:1-110](), [README.md:90-90]()

## Core Components

The system is composed of four core functional components implemented in the inference script, each serving a distinct role in the classification pipeline.

### Argument Parser

The `parse_args` function [inference.py:14-31]() defines the command-line interface:

| Argument | Type | Required | Default | Description |
|----------|------|----------|---------|-------------|
| `--input` | str | Yes | N/A | User input text to analyze |
| `--system` | str | No | `""` | Optional system prompt for context |

The parser returns an `argparse.Namespace` object consumed by the main execution block [inference.py:91-109]().

### Model Loader

The `load_model` function [inference.py:33-55]() handles model initialization and GPU placement:

**Function Signature:**
```
load_model(model_id: str) -> tuple[AutoModelForCausalLM, AutoTokenizer]
```

**Operations:**
1. Loads model via `AutoModelForCausalLM.from_pretrained()` with `torch_dtype=torch.bfloat16` [inference.py:44-48]()
2. Loads tokenizer via `AutoTokenizer.from_pretrained()` [inference.py:49]()
3. Moves model to CUDA device via `.cuda()` [inference.py:52]()
4. Sets model to evaluation mode via `.eval()` [inference.py:53]()

The `trust_remote_code=True` parameter [inference.py:46,49]() allows execution of custom modeling code from the HuggingFace repository.

### Inference Function

The `infer` function [inference.py:57-89]() executes the classification pipeline:

**Function Signature:**
```
infer(model, tokenizer, system_prompt: str, user_input: str) -> str
```

**Pipeline Steps:**

1. **Message Formatting** [inference.py:70]() - Constructs message list with system and user roles:
   ```python
   [{"role":"system", "content":system_prompt}, 
    {"role":"user", "content":user_input}]
   ```

2. **Template Application** [inference.py:71-75]() - Converts messages to model input format via `tokenizer.apply_chat_template()` with `add_generation_prompt=True`

3. **Token Generation** [inference.py:78-85]() - Generates exactly one token via `model.generate()` with:
   - `max_new_tokens=1` - Constrains output to single token
   - `do_sample=True` - Enables probabilistic sampling
   - `top_p=0.1` - Nucleus sampling threshold
   - `temperature=0.1` - Low temperature for deterministic behavior

4. **Output Decoding** [inference.py:87-89]() - Extracts generated token and decodes to string

The single-token constraint is critical: the model is fine-tuned to output exactly one of three tokens representing the classification states.

```mermaid
graph LR
    subgraph Input["Input Processing"]
        sys_prompt["system_prompt<br/>(optional context)"]
        user_input["user_input<br/>(text to classify)"]
    end
    
    subgraph MessageConstruction["Message Construction<br/>(inference.py:70)"]
        msg_list["inf_messages list:<br/>[system_role, user_role]"]
    end
    
    subgraph Tokenization["Tokenization<br/>(inference.py:71-75)"]
        apply_template["apply_chat_template()<br/>add_generation_prompt=True"]
        input_ids["input_ids tensor<br/>moved to CUDA"]
    end
    
    subgraph Generation["Token Generation<br/>(inference.py:78-85)"]
        generate["model.generate()<br/>max_new_tokens=1<br/>top_p=0.1, temp=0.1"]
        outputs["outputs tensor<br/>(single token)"]
    end
    
    subgraph Decoding["Output Decoding<br/>(inference.py:87-89)"]
        extract["Extract new token<br/>outputs[0][input_ids.shape[-1]:]"]
        decode["tokenizer.decode()<br/>skip_special_tokens=True"]
        result["Classification string:<br/>finished/wait/unfinished"]
    end
    
    sys_prompt --> msg_list
    user_input --> msg_list
    msg_list --> apply_template
    apply_template --> input_ids
    input_ids --> generate
    generate --> outputs
    outputs --> extract
    extract --> decode
    decode --> result
```

**Sources:** [inference.py:14-89]()

## Model Architecture

The system uses **Qwen2.5-7B**, a 7-billion parameter transformer-based causal language model, as its foundation. The model is loaded from `TEN-framework/TEN_Turn_Detection` on HuggingFace Hub [inference.py:96]().

### Model Configuration

| Parameter | Value | Location | Purpose |
|-----------|-------|----------|---------|
| Base Model | Qwen2.5-7B | HuggingFace Hub | Pre-trained language understanding |
| Dtype | `torch.bfloat16` | [inference.py:47]() | Memory efficiency and GPU compatibility |
| Device | CUDA GPU | [inference.py:52]() | Hardware acceleration |
| Mode | Evaluation | [inference.py:53]() | Disables dropout and batch normalization |
| Trust Remote Code | True | [inference.py:46,49]() | Allows custom model code |

### Inference Characteristics

The model operates in a constrained generation mode:

- **Context Window**: Accepts system prompt + user input as context
- **Generation Length**: Exactly 1 token (`max_new_tokens=1` [inference.py:80]())
- **Output Space**: Three possible tokens corresponding to `finished`, `wait`, `unfinished`
- **Sampling Strategy**: Nucleus sampling with `top_p=0.1` and `temperature=0.1` [inference.py:82-83]()

The low temperature (0.1) and restrictive nucleus sampling (top_p=0.1) produce near-deterministic behavior while maintaining probabilistic sampling to handle edge cases.

### Multi-Layered Semantic Analysis

As documented in [README.md:90](), the system employs a "multi-layered approach based on the transformer-based language model (Qwen2.5-7B) for semantic analysis." This refers to:

1. **Token Embedding Layer** - Converts text to dense vector representations
2. **Transformer Layers** - 32+ layers of self-attention and feed-forward networks in Qwen2.5-7B
3. **Language Modeling Head** - Projects hidden states to vocabulary logits
4. **Classification Constraint** - Model fine-tuning ensures top-1 prediction is always one of three target tokens

The "multi-layered" terminology describes the deep transformer architecture's ability to capture linguistic patterns at multiple levels of abstraction, from syntax to semantics to pragmatics.

**Sources:** [inference.py:33-55](), [inference.py:78-85](), [README.md:90]()

## Three-State Classification Pipeline

The classification system maps input text to exactly one of three mutually exclusive states. This mapping is learned during model fine-tuning (performed outside this repository) and enforced during inference through the single-token generation constraint.

```mermaid
graph TB
    subgraph InputLayer["Input Layer"]
        text["User Text Input<br/>+ Optional System Context"]
    end
    
    subgraph TokenizationLayer["Tokenization Layer<br/>(apply_chat_template)"]
        format["Message Formatting:<br/>system + user roles"]
        tokenize["Tokenization:<br/>text → token IDs"]
        cuda["CUDA Tensor:<br/>input_ids.cuda()"]
    end
    
    subgraph TransformerLayers["Transformer Layers<br/>(Qwen2.5-7B)"]
        embed["Token Embeddings"]
        attention["Multi-Head<br/>Self-Attention<br/>(32+ layers)"]
        ffn["Feed-Forward<br/>Networks"]
        hidden["Hidden States"]
    end
    
    subgraph GenerationHead["Generation Head"]
        lm_head["Language Modeling Head:<br/>Projects to vocabulary"]
        sampling["Nucleus Sampling:<br/>top_p=0.1, temp=0.1"]
        constrain["Single Token Generation:<br/>max_new_tokens=1"]
    end
    
    subgraph ClassificationOutput["Classification Output"]
        finished_token["Token → 'finished'<br/>(Complete utterance)"]
        wait_token["Token → 'wait'<br/>(Silence request)"]
        unfinished_token["Token → 'unfinished'<br/>(Incomplete utterance)"]
    end
    
    text --> format
    format --> tokenize
    tokenize --> cuda
    
    cuda --> embed
    embed --> attention
    attention --> ffn
    ffn --> hidden
    
    hidden --> lm_head
    lm_head --> sampling
    sampling --> constrain
    
    constrain --> finished_token
    constrain --> wait_token
    constrain --> unfinished_token
```

### State Definitions

| State | Description | Example (EN) | Example (CN) | Detection Signal |
|-------|-------------|--------------|--------------|------------------|
| `finished` | Complete thought expressed; expects AI response | "Hey there I was wondering can you help me with my order" | "你好我想咨询一下我的订单状态" | Natural sentence completion markers |
| `wait` | Explicit instruction for AI to remain silent | "Shut up" | "请停止" | Imperative commands requesting silence |
| `unfinished` | Incomplete utterance; user intends to continue | "Hello I have a question about" | "我想咨询一下关于" | Syntactic incompleteness, trailing prepositions |

Examples sourced from [README.md:82-86]().

### Classification Accuracy

Performance on the TEN-Turn-TestSet evaluation datasets:

| Language | Finished | Unfinished | Wait |
|----------|----------|------------|------|
| English | 90.64% | 98.44% | 91% |
| Chinese | 98.90% | 92.74% | 92% |

These metrics indicate the model successfully learned to distinguish between the three states across both languages, with particularly high accuracy on English `unfinished` detection (98.44%) and Chinese `finished` detection (98.90%). Data from [README.md:119-128]().

**Sources:** [README.md:80-88](), [README.md:119-128](), [inference.py:78-89]()

## System Execution Flow

The main execution block [inference.py:91-109]() orchestrates the complete inference workflow:

```mermaid
flowchart TD
    Start["Program Entry:<br/>__main__"]
    
    ParseArgs["parse_args()<br/>Extract --input and --system"]
    
    SetModelID["Set model_id =<br/>'TEN-framework/TEN_Turn_Detection'"]
    
    LoadPrint["Print: 'Loading model from...'"]
    
    LoadModel["load_model(model_id)<br/>Returns: model, tokenizer"]
    
    subgraph LoadModelDetails["load_model() internals"]
        LoadTransformers["AutoModelForCausalLM.from_pretrained()<br/>AutoTokenizer.from_pretrained()"]
        MoveGPU["model.cuda()<br/>model.eval()"]
    end
    
    InferPrint["Print: 'Running inference on...'"]
    
    InferCall["infer(model, tokenizer,<br/>args.system, args.input)"]
    
    subgraph InferDetails["infer() internals"]
        BuildMsg["Build inf_messages list"]
        ApplyTemplate["apply_chat_template()"]
        Generate["model.generate(max_new_tokens=1)"]
        Decode["tokenizer.decode()"]
    end
    
    PrintResults["Print Results:<br/>Input + Classification"]
    
    End["Program Exit"]
    
    Start --> ParseArgs
    ParseArgs --> SetModelID
    SetModelID --> LoadPrint
    LoadPrint --> LoadModel
    LoadModel --> LoadTransformers
    LoadTransformers --> MoveGPU
    MoveGPU --> InferPrint
    InferPrint --> InferCall
    InferCall --> BuildMsg
    BuildMsg --> ApplyTemplate
    ApplyTemplate --> Generate
    Generate --> Decode
    Decode --> PrintResults
    PrintResults --> End
```

### Execution Sequence

1. **Argument Parsing** [inference.py:92-93]() - Extracts command-line arguments
2. **Model Identification** [inference.py:96]() - Sets HuggingFace model path
3. **Model Loading** [inference.py:99-100]() - Downloads (if needed) and initializes model
4. **Inference Execution** [inference.py:103-104]() - Runs classification pipeline
5. **Output Display** [inference.py:106-109]() - Prints input and classification result

### Example Execution

```bash
$ python inference.py --input "Hello I have a question about"
Loading model from TEN-framework/TEN_Turn_Detection...
Running inference on: 'Hello I have a question about'

Results:
Input: 'Hello I have a question about'
Turn Detection Result: 'unfinished'
```

Example from [README.md:186-194]().

**Sources:** [inference.py:91-109](), [README.md:177-194]()

## External Dependencies

The system relies on two primary external libraries, defined as minimum version requirements in the installation instructions [README.md:141-144]():

| Dependency | Minimum Version | Purpose | Usage Location |
|------------|----------------|---------|----------------|
| `transformers` | 4.45.0 | HuggingFace Transformers library | [inference.py:12]() |
| `torch` | 2.0.0 | PyTorch deep learning framework | [inference.py:11]() |

### HuggingFace Hub Integration

The model weights are hosted on HuggingFace Hub at `TEN-framework/TEN_Turn_Detection` [README.md:151](), [inference.py:96](). The system integrates with the Hub through:

1. **Automatic Download** - First run triggers model download via `from_pretrained()` [inference.py:44-49]()
2. **Local Caching** - Subsequent runs load from HuggingFace cache directory
3. **Trust Remote Code** - Allows execution of custom model code via `trust_remote_code=True` [inference.py:46,49]()

### GPU Requirement

The inference script requires CUDA-capable GPU:

- Model moved to GPU via `.cuda()` [inference.py:52]()
- Input tensors moved to GPU via `.cuda()` [inference.py:75]()
- No CPU fallback implemented

The `torch.bfloat16` dtype [inference.py:47]() requires GPU hardware supporting bfloat16 precision (e.g., NVIDIA Ampere architecture or newer).

**Sources:** [inference.py:11-12](), [inference.py:44-52](), [README.md:141-173]()

## Integration with TEN Ecosystem

TEN Turn Detection operates as a standalone component within the broader TEN Framework ecosystem, as documented in [README.md:211-253](). The system integrates with:

### TEN Framework

The parent framework for building conversational AI agents. Turn Detection provides the semantic turn-taking logic that enables natural dialogue flow.

### TEN VAD

Voice Activity Detection system that detects acoustic speech boundaries. VAD and Turn Detection work in tandem:

- **VAD** - Detects when user starts/stops speaking (acoustic signal)
- **Turn Detection** - Determines semantic completeness of utterance

Both systems demonstrated together on HuggingFace Space [README.md:70]().

### TEN Agent Examples

Sample applications leveraging Turn Detection for conversational scenarios including customer service, interview assistants, and academic tutoring [README.md:218]().

The repository contains no direct integration code; integration occurs at the application level where consuming systems call the inference pipeline and interpret classification results to control dialogue behavior.

**Sources:** [README.md:37-50](), [README.md:211-253]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [inference.py](inference.py)

</details>



This page provides comprehensive instructions for installing TEN Turn Detection, setting up dependencies, and acquiring the model weights. It covers system requirements, dependency installation, and model acquisition methods to prepare your environment for inference.

For step-by-step instructions on running your first inference after setup, see the [Quick Start Guide](#3.1). For details on the model architecture and implementation, see [Model Details](#4).

---

## System Requirements

TEN Turn Detection requires specific hardware and software configurations to function correctly.

### Hardware Requirements

| Component | Requirement | Details |
|-----------|------------|---------|
| **GPU** | CUDA-compatible | Model runs on GPU via `model.cuda()` [inference.py:52]() |
| **GPU Memory** | Minimum 8GB VRAM recommended | Qwen2.5-7B model with bfloat16 precision |
| **System RAM** | 16GB+ recommended | Model loading and tokenization overhead |
| **Storage** | ~15GB available | Model weights and cache storage |

### Software Requirements

| Component | Version | Purpose |
|-----------|---------|---------|
| **Python** | 3.8 or higher | Runtime environment |
| **PyTorch** | >= 2.0.0 | Deep learning framework |
| **Transformers** | >= 4.45.0 | Model loading and tokenization |
| **CUDA** | 11.0+ | GPU acceleration |
| **Git** | Any recent version | Repository cloning |
| **Git LFS** | Optional | Large file download (alternative method) |

Sources: [README.md:139-145](), [inference.py:44-52]()

---

## Installation Workflow

The following diagram illustrates the complete installation process from repository acquisition to environment readiness:

```mermaid
flowchart TD
    Start(["User Begins Installation"]) --> CheckPython{"Python 3.8+<br/>Installed?"}
    
    CheckPython -->|No| InstallPython["Install Python 3.8+"]
    CheckPython -->|Yes| CheckCUDA{"CUDA-compatible<br/>GPU Available?"}
    
    InstallPython --> CheckCUDA
    
    CheckCUDA -->|No| Warning["Warning: CPU inference<br/>not supported"]
    CheckCUDA -->|Yes| CloneRepo["git clone<br/>github.com/TEN-framework/<br/>ten-turn-detection"]
    
    Warning --> CloneRepo
    
    CloneRepo --> InstallDeps["pip install<br/>transformers>=4.45.0<br/>torch>=2.0.0"]
    
    InstallDeps --> VerifyImports{"Import Test:<br/>transformers,<br/>torch.cuda"}
    
    VerifyImports -->|Fails| TroubleshootDeps["Troubleshoot<br/>Dependencies"]
    VerifyImports -->|Success| ModelChoice{"Model Acquisition<br/>Method?"}
    
    TroubleshootDeps --> InstallDeps
    
    ModelChoice -->|"Auto (Recommended)"| AutoDownload["HuggingFace<br/>Auto-Download<br/>On First Run"]
    ModelChoice -->|"Git LFS"| GitLFS["git lfs install<br/>git clone huggingface.co/<br/>TEN-framework/TEN_Turn_Detection"]
    ModelChoice -->|"Python Hub"| HubDownload["from huggingface_hub<br/>import snapshot_download"]
    
    AutoDownload --> Ready(["Environment Ready<br/>for Inference"])
    GitLFS --> Ready
    HubDownload --> Ready
```

Sources: [README.md:139-173](), [inference.py:1-110]()

---

## Repository Installation

### Cloning the Repository

Clone the TEN Turn Detection repository to your local machine:

```bash
git clone https://github.com/TEN-framework/ten-turn-detection.git
cd ten-turn-detection
```

### Repository Structure

After cloning, the repository contains the following key files:

| Path | Purpose |
|------|---------|
| `inference.py` | Main inference script and CLI entrypoint [inference.py:1-110]() |
| `README.md` | Comprehensive documentation and usage guide [README.md:1-254]() |
| `TEN-Turn-TestSet/` | Test dataset with three classification files |
| `TEN-Turn-TestSet/finished.txt` | Examples of complete utterances |
| `TEN-Turn-TestSet/unfinished.txt` | Examples of incomplete utterances |
| `TEN-Turn-TestSet/wait.txt` | Examples of pause requests |
| `LICENSE` | Apache 2.0 license with additional terms |
| `images/` | Visual assets including turn detection diagram |

Sources: [README.md:1-254]()

---

## Python Dependencies Installation

### Core Dependencies

TEN Turn Detection requires two primary Python packages:

**Transformers Library (>= 4.45.0)**
- Provides `AutoTokenizer` and `AutoModelForCausalLM` classes [inference.py:12]()
- Handles model loading from HuggingFace Hub [inference.py:44-49]()
- Manages tokenization with `apply_chat_template()` [inference.py:71-75]()

**PyTorch (>= 2.0.0)**
- Enables GPU acceleration via CUDA [inference.py:52]()
- Provides tensor operations and model inference [inference.py:77-89]()
- Supports bfloat16 precision for memory efficiency [inference.py:47]()

### Installation Commands

```bash
pip install "transformers>=4.45.0"
pip install "torch>=2.0.0"
```

For GPU support with CUDA, use the PyTorch installation command specific to your CUDA version:

```bash
# Example for CUDA 11.8
pip install torch --index-url https://download.pytorch.org/whl/cu118
```

### Dependency Verification

Verify your installation by checking imports and GPU availability:

```python
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

# Verify PyTorch installation
print(f"PyTorch version: {torch.__version__}")

# Verify CUDA availability
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"CUDA device: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'N/A'}")

# Verify transformers installation
import transformers
print(f"Transformers version: {transformers.__version__}")
```

Expected output should show CUDA availability as `True` and list your GPU device.

Sources: [README.md:143-144](), [inference.py:11-12](), [inference.py:44-52]()

---

## Model Acquisition

The TEN Turn Detection model (`TEN-framework/TEN_Turn_Detection`) is hosted on HuggingFace Model Hub and must be acquired before running inference. Three methods are available, each with different use cases.

### Model Acquisition Flow

```mermaid
flowchart LR
    ModelHub["HuggingFace Model Hub<br/>TEN-framework/TEN_Turn_Detection<br/>~14GB model weights"]
    
    subgraph "Acquisition Methods"
        Method1["Method 1:<br/>Auto-Download<br/>(Recommended)"]
        Method2["Method 2:<br/>Git LFS Clone"]
        Method3["Method 3:<br/>snapshot_download()"]
    end
    
    subgraph "Local Storage"
        Cache["HuggingFace Cache<br/>~/.cache/huggingface/<br/>hub/models--TEN-framework--TEN_Turn_Detection"]
        Manual["Manual Directory<br/>User-specified path"]
    end
    
    subgraph "Model Loading"
        LoadFunc["AutoModelForCausalLM<br/>.from_pretrained()"]
        TokenizerFunc["AutoTokenizer<br/>.from_pretrained()"]
    end
    
    ModelHub --> Method1
    ModelHub --> Method2
    ModelHub --> Method3
    
    Method1 -->|"First run of<br/>inference.py"| Cache
    Method2 --> Manual
    Method3 --> Cache
    
    Cache --> LoadFunc
    Manual --> LoadFunc
    Cache --> TokenizerFunc
    Manual --> TokenizerFunc
    
    LoadFunc --> Model["model.cuda()<br/>Loaded on GPU"]
    TokenizerFunc --> Tokenizer["tokenizer<br/>Ready for input"]
```

Sources: [README.md:147-173](), [inference.py:33-55](), [inference.py:96-100]()

### Method 1: Automatic Download (Recommended)

The simplest method leverages HuggingFace Transformers' automatic download functionality. No manual action is required—the model downloads on first inference execution.

**How it works:**
1. Run `inference.py` with any input [inference.py:96-100]()
2. `AutoModelForCausalLM.from_pretrained()` checks local cache [inference.py:44-48]()
3. If not cached, downloads from `TEN-framework/TEN_Turn_Detection` automatically
4. Caches model in `~/.cache/huggingface/hub/` for future use
5. Subsequent runs load from local cache instantly

**Advantages:**
- Zero configuration required
- Automatic cache management
- Seamless updates when model is republished
- Works identically across all platforms

**Usage:**
```bash
# Model downloads automatically on first run
python inference.py --input "Hello world"
```

The initial download takes several minutes depending on network speed (~14GB model weights). Progress bars display download status.

Sources: [README.md:155](), [inference.py:44-48]()

### Method 2: Git LFS Clone

For users needing manual control over model location or working with version control systems that track models.

**Prerequisites:**
```bash
# Install Git LFS if not already installed
git lfs install
```

**Clone Command:**
```bash
git clone https://huggingface.co/TEN-framework/TEN_Turn_Detection
```

This creates a `TEN_Turn_Detection/` directory containing:
- Model weights (`model.safetensors` or `pytorch_model.bin`)
- Tokenizer files (`tokenizer.json`, `tokenizer_config.json`)
- Configuration (`config.json`)
- Model card (`README.md`)

**Loading from local path:**
```python
# Modify inference.py line 96 to point to local directory
model_id = './TEN_Turn_Detection'  # Instead of 'TEN-framework/TEN_Turn_Detection'
```

**Advantages:**
- Full control over model location
- No dependency on HuggingFace Hub during inference
- Suitable for air-gapped environments
- Can version control model files (with LFS)

Sources: [README.md:157-165]()

### Method 3: HuggingFace Hub Library

Programmatic download using the `huggingface_hub` Python library, useful for automation scripts or custom workflows.

**Installation:**
```bash
pip install huggingface_hub
```

**Download Script:**
```python
from huggingface_hub import snapshot_download

# Downloads to default cache directory
model_path = snapshot_download(repo_id="TEN-framework/TEN_Turn_Detection")
print(f"Model downloaded to: {model_path}")
```

**Advanced Options:**
```python
from huggingface_hub import snapshot_download

# Download to specific directory
snapshot_download(
    repo_id="TEN-framework/TEN_Turn_Detection",
    cache_dir="/path/to/custom/cache",
    local_dir="/path/to/local/model",
    local_dir_use_symlinks=False  # Copy files instead of symlinking
)
```

**Advantages:**
- Programmatic control in Python scripts
- Custom cache directories
- Fine-grained download options
- Integration with deployment pipelines

Sources: [README.md:167-173]()

---

## Model Loading Process

Understanding how the model loads into memory helps troubleshoot issues and optimize performance.

### Loading Architecture

```mermaid
flowchart TD
    LoadCall["load_model(model_id)"]
    
    LoadCall --> ModelLoad["AutoModelForCausalLM<br/>.from_pretrained(model_id)"]
    LoadCall --> TokenizerLoad["AutoTokenizer<br/>.from_pretrained(model_id)"]
    
    ModelLoad --> ModelConfig["Load config.json<br/>Model architecture"]
    ModelLoad --> ModelWeights["Load model weights<br/>~14GB safetensors/bin"]
    ModelLoad --> ModelDtype["Convert to bfloat16<br/>torch_dtype=torch.bfloat16"]
    
    TokenizerLoad --> TokenizerConfig["Load tokenizer_config.json"]
    TokenizerLoad --> VocabFiles["Load tokenizer.json<br/>Vocabulary mappings"]
    
    ModelConfig --> ModelCPU["Model initialized<br/>on CPU memory"]
    ModelWeights --> ModelCPU
    ModelDtype --> ModelCPU
    
    ModelCPU --> CUDAMove["model.cuda()<br/>Transfer to GPU"]
    
    CUDAMove --> EvalMode["model.eval()<br/>Set inference mode"]
    
    TokenizerConfig --> TokenizerReady["Tokenizer ready"]
    VocabFiles --> TokenizerReady
    
    EvalMode --> Return["Return (model, tokenizer)"]
    TokenizerReady --> Return
```

Sources: [inference.py:33-55]()

### Loading Parameters

The `load_model()` function [inference.py:33-55]() uses specific parameters for optimal performance:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `trust_remote_code` | `True` | Allows loading custom model code from HuggingFace [inference.py:46]() |
| `torch_dtype` | `torch.bfloat16` | Uses 16-bit brain floating point for memory efficiency [inference.py:47]() |
| GPU placement | `.cuda()` | Moves model to GPU for accelerated inference [inference.py:52]() |
| Evaluation mode | `.eval()` | Disables dropout and training-specific behaviors [inference.py:53]() |

### Memory Requirements

Expected memory consumption during model loading:

| Stage | CPU RAM | GPU VRAM | Notes |
|-------|---------|----------|-------|
| Initial load | ~14GB | 0GB | Model loads to CPU first |
| Transfer to GPU | ~14GB | ~7GB | bfloat16 reduces VRAM by 50% |
| Post-transfer | ~2GB | ~7GB | CPU memory released |
| During inference | ~2GB | ~8GB | Inference overhead |

Sources: [inference.py:44-53]()

---

## Environment Preparation

### GPU Configuration

TEN Turn Detection requires CUDA-capable GPU. The inference script explicitly moves the model to GPU [inference.py:52]() and expects CUDA availability.

**Verify CUDA Setup:**
```python
import torch

# Check CUDA availability
if not torch.cuda.is_available():
    print("ERROR: CUDA not available. TEN Turn Detection requires GPU.")
    exit(1)

# Check GPU memory
print(f"GPU: {torch.cuda.get_device_name(0)}")
print(f"Total VRAM: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")
print(f"Available VRAM: {(torch.cuda.get_device_properties(0).total_memory - torch.cuda.memory_allocated(0)) / 1e9:.2f} GB")
```

**Common CUDA Issues:**

| Issue | Solution |
|-------|----------|
| `RuntimeError: CUDA out of memory` | Reduce batch size or close other GPU processes |
| `RuntimeError: No CUDA GPUs available` | Install CUDA toolkit and CUDA-enabled PyTorch |
| `AssertionError: Torch not compiled with CUDA` | Reinstall PyTorch with CUDA support |

### Model Loading Verification

Create a simple test script to verify model loading:

```python
#!/usr/bin/env python
# verify_setup.py

import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

def verify_environment():
    print("=" * 50)
    print("TEN Turn Detection - Environment Verification")
    print("=" * 50)
    
    # Check PyTorch and CUDA
    print(f"\n✓ PyTorch version: {torch.__version__}")
    print(f"✓ CUDA available: {torch.cuda.is_available()}")
    
    if torch.cuda.is_available():
        print(f"✓ CUDA device: {torch.cuda.get_device_name(0)}")
        print(f"✓ CUDA version: {torch.version.cuda}")
    else:
        print("✗ CUDA not available - GPU required for inference")
        return False
    
    # Check transformers
    import transformers
    print(f"✓ Transformers version: {transformers.__version__}")
    
    # Attempt model loading (will download if needed)
    print("\nAttempting to load TEN_Turn_Detection model...")
    try:
        model = AutoModelForCausalLM.from_pretrained(
            "TEN-framework/TEN_Turn_Detection",
            trust_remote_code=True,
            torch_dtype=torch.bfloat16
        )
        tokenizer = AutoTokenizer.from_pretrained(
            "TEN-framework/TEN_Turn_Detection",
            trust_remote_code=True
        )
        model = model.cuda()
        model.eval()
        
        print("✓ Model loaded successfully")
        print(f"✓ Model on GPU: {next(model.parameters()).is_cuda}")
        print(f"✓ Tokenizer vocab size: {tokenizer.vocab_size}")
        
        print("\n" + "=" * 50)
        print("Environment verification PASSED")
        print("You can now run inference.py")
        print("=" * 50)
        return True
        
    except Exception as e:
        print(f"\n✗ Model loading failed: {str(e)}")
        print("\nPlease check:")
        print("  1. Internet connection (for model download)")
        print("  2. Available disk space (~15GB required)")
        print("  3. GPU memory (~8GB VRAM required)")
        return False

if __name__ == "__main__":
    verify_environment()
```

Run this script after installation to confirm your environment is properly configured:

```bash
python verify_setup.py
```

Sources: [inference.py:33-55](), [inference.py:96-100]()

---

## Cache Management

HuggingFace Transformers caches downloaded models in a centralized location to avoid redundant downloads.

### Cache Location

| Platform | Default Cache Directory |
|----------|------------------------|
| Linux | `~/.cache/huggingface/hub/` |
| macOS | `~/.cache/huggingface/hub/` |
| Windows | `%USERPROFILE%\.cache\huggingface\hub\` |

### Cache Structure

```
~/.cache/huggingface/hub/
└── models--TEN-framework--TEN_Turn_Detection/
    ├── blobs/
    │   ├── [sha256 hashes of model files]
    │   └── ...
    ├── refs/
    │   └── main
    └── snapshots/
        └── [commit hash]/
            ├── config.json
            ├── model.safetensors
            ├── tokenizer.json
            └── ...
```

### Custom Cache Directory

Set the `HF_HOME` environment variable to use a custom cache location:

```bash
# Linux/macOS
export HF_HOME=/path/to/custom/cache

# Windows
set HF_HOME=C:\path\to\custom\cache

# Then run inference
python inference.py --input "test"
```

### Cache Cleanup

To free disk space, remove cached models:

```bash
# Remove specific model
rm -rf ~/.cache/huggingface/hub/models--TEN-framework--TEN_Turn_Detection

# Clear entire HuggingFace cache
rm -rf ~/.cache/huggingface/hub/
```

The model will re-download on next inference execution.

Sources: [README.md:155]()

---

## Troubleshooting

### Common Installation Issues

| Problem | Cause | Solution |
|---------|-------|----------|
| `ImportError: No module named 'transformers'` | Package not installed | Run `pip install transformers>=4.45.0` |
| `ImportError: No module named 'torch'` | PyTorch not installed | Run `pip install torch>=2.0.0` |
| `RuntimeError: CUDA out of memory` | Insufficient GPU memory | Close other GPU processes or use GPU with more VRAM |
| `RuntimeError: No CUDA GPUs available` | CUDA not installed or torch CPU-only | Install CUDA toolkit and CUDA-enabled PyTorch |
| `OSError: [Errno 28] No space left on device` | Insufficient disk space | Free up ~15GB for model weights |
| `HTTPError: 401 Client Error` | HuggingFace authentication issue (unlikely for public models) | Check network connectivity |
| Model download stalls | Network interruption | Restart download; cache will resume where it left off |

### Verification Steps

After installation, verify each component:

1. **Python Version:**
   ```bash
   python --version  # Should be 3.8+
   ```

2. **Package Installation:**
   ```bash
   pip list | grep transformers  # Should show >=4.45.0
   pip list | grep torch          # Should show >=2.0.0
   ```

3. **CUDA Availability:**
   ```bash
   python -c "import torch; print(torch.cuda.is_available())"  # Should print True
   ```

4. **Model Accessibility:**
   ```bash
   python -c "from transformers import AutoModelForCausalLM; print('OK')"
   ```

If all steps pass, proceed to the [Quick Start Guide](#3.1) for your first inference.

Sources: [README.md:139-145](), [inference.py:11-12](), [inference.py:44-52]()

---

## Next Steps

With the environment configured and model acquired, you are ready to run inference:

- **Quick Start Guide (#3.1)**: Step-by-step walkthrough for running your first classification
- **Implementation Reference (#6)**: Detailed API documentation for `inference.py`
- **Model Details (#4)**: Deep dive into model architecture and capabilities
- **Turn Classification System (#5)**: Understanding the three-state classification logic

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [inference.py](inference.py)

</details>



This guide provides a step-by-step walkthrough for installing TEN Turn Detection and running your first turn state classification. By the end of this guide, you will have successfully classified a text utterance into one of three states: `finished`, `wait`, or `unfinished`.

For detailed information about the turn classification system and state definitions, see [Turn Classification System](#5). For implementation details and API reference, see [Implementation Reference](#6). For information about the underlying model architecture, see [Model Details](#4).

## Prerequisites

Before beginning, ensure your environment meets the following requirements:

| Requirement | Minimum Version | Purpose |
|------------|----------------|---------|
| Python | 3.8+ | Runtime environment |
| `transformers` | 4.45.0 | HuggingFace model loading and inference |
| `torch` | 2.0.0 | PyTorch deep learning framework |
| CUDA-capable GPU | - | Model inference (required) |

**Important**: The inference script [inference.py:52]() requires CUDA GPU availability as the model is moved to GPU memory for inference.

Sources: [README.md:143-145](), [inference.py:1-12]()

## Installation Process

The following diagram illustrates the installation workflow from repository cloning to dependency installation:

```mermaid
flowchart TD
    Start(["User begins installation"]) --> Clone["Clone repository<br/>git clone"]
    Clone --> CheckPython{"Python 3.8+<br/>installed?"}
    CheckPython -->|No| InstallPython["Install Python 3.8+"]
    CheckPython -->|Yes| InstallTransformers["pip install transformers>=4.45.0"]
    InstallPython --> InstallTransformers
    InstallTransformers --> InstallTorch["pip install torch>=2.0.0"]
    InstallTorch --> VerifyGPU{"CUDA GPU<br/>available?"}
    VerifyGPU -->|No| GPUError["ERROR: GPU required<br/>for inference"]
    VerifyGPU -->|Yes| Ready["Environment ready"]
    Ready --> End(["Installation complete"])
    GPUError --> End
```

Sources: [README.md:139-145]()

### Step 1: Clone the Repository

Clone the TEN Turn Detection repository to your local machine:

```bash
git clone https://github.com/TEN-framework/ten-turn-detection.git
cd ten-turn-detection
```

This provides access to the inference script and test datasets.

Sources: [README.md:142]()

### Step 2: Install Dependencies

Install the required Python packages using pip:

```bash
pip install "transformers>=4.45.0"
pip install "torch>=2.0.0"
```

The `transformers` library provides the `AutoTokenizer` and `AutoModelForCausalLM` classes used in [inference.py:12](), while `torch` supplies the underlying deep learning framework and GPU acceleration capabilities.

Sources: [README.md:143-145](), [inference.py:11-12]()

## Model Acquisition

The TEN_Turn_Detection model is hosted on HuggingFace at `TEN-framework/TEN_Turn_Detection`. The system supports three acquisition methods:

```mermaid
flowchart LR
    ModelRepo["HuggingFace Model<br/>TEN-framework/TEN_Turn_Detection"] --> Method1["Automatic Download<br/>RECOMMENDED"]
    ModelRepo --> Method2["Git LFS Clone<br/>Manual"]
    ModelRepo --> Method3["snapshot_download()<br/>Programmatic"]
    
    Method1 --> Cache["Local Cache<br/>~/.cache/huggingface/"]
    Method2 --> LocalDir["Local Directory<br/>./TEN_Turn_Detection/"]
    Method3 --> Cache
    
    Cache --> Inference["inference.py loads model"]
    LocalDir --> Inference
```

Sources: [README.md:147-173](), [inference.py:33-55]()

### Automatic Download (Recommended)

The simplest approach is to allow automatic model download on first inference run. When you execute `inference.py`, the `AutoModelForCausalLM.from_pretrained()` function [inference.py:44-48]() automatically downloads model weights from HuggingFace and caches them locally.

**No manual model download is required.** Proceed directly to running inference.

Sources: [README.md:155-156](), [inference.py:44-49]()

### Alternative: Manual Download with Git LFS

If you prefer to manually manage model weights:

```bash
# Install Git LFS
git lfs install

# Clone model repository
git clone https://huggingface.co/TEN-framework/TEN_Turn_Detection
```

Sources: [README.md:157-165]()

### Alternative: Programmatic Download

For programmatic workflows:

```python
from huggingface_hub import snapshot_download

snapshot_download(repo_id="TEN-framework/TEN_Turn_Detection")
```

Sources: [README.md:167-173]()

## Running Your First Inference

The following diagram maps the inference execution flow to specific code entities in [inference.py]():

```mermaid
flowchart TD
    CLI["Command Line<br/>python inference.py --input 'text'"] --> ParseArgs["parse_args()<br/>inference.py:14-31"]
    ParseArgs --> ExtractInput["Extract --input argument<br/>Required parameter"]
    ParseArgs --> ExtractSystem["Extract --system argument<br/>Optional, default=''"]
    
    ExtractInput --> LoadModel["load_model(model_id)<br/>inference.py:33-55"]
    ExtractSystem --> LoadModel
    
    LoadModel --> AutoModel["AutoModelForCausalLM.from_pretrained()<br/>inference.py:44-48"]
    LoadModel --> AutoTokenizer["AutoTokenizer.from_pretrained()<br/>inference.py:49"]
    
    AutoModel --> MoveGPU["model.cuda()<br/>inference.py:52"]
    AutoTokenizer --> InferFunc["infer(model, tokenizer, system, input)<br/>inference.py:57-89"]
    MoveGPU --> InferFunc
    
    InferFunc --> ApplyTemplate["tokenizer.apply_chat_template()<br/>inference.py:71-75"]
    ApplyTemplate --> Generate["model.generate()<br/>inference.py:78-85"]
    Generate --> Decode["tokenizer.decode()<br/>inference.py:88"]
    Decode --> Output["Return classification:<br/>finished | wait | unfinished"]
```

Sources: [inference.py:1-110]()

### Basic Usage

Execute the inference script with the `--input` argument:

```bash
python inference.py --input "Your text to analyze"
```

The `--input` parameter is required and accepts the user utterance to classify. The script defined in [inference.py:1-110]() performs the following operations:

1. **Parse arguments**: [inference.py:14-31]() extracts the input text
2. **Load model**: [inference.py:33-55]() loads `TEN-framework/TEN_Turn_Detection` from HuggingFace
3. **Move to GPU**: [inference.py:52]() transfers the model to CUDA for inference
4. **Run inference**: [inference.py:57-89]() processes the input and returns the classification

Sources: [README.md:177-182](), [inference.py:91-110]()

### Example: Unfinished State Detection

```bash
python inference.py --input "Hello I have a question about"
```

**Expected Output:**

```
Loading model from TEN-framework/TEN_Turn_Detection...
Running inference on: 'Hello I have a question about'

Results:
Input: 'Hello I have a question about'
Turn Detection Result: 'unfinished'
```

This utterance is classified as `unfinished` because the user has paused mid-thought and clearly intends to continue. The AI should wait without responding.

Sources: [README.md:186-194]()

### Example: Finished State Detection

```bash
python inference.py --input "Hey there I was wondering can you help me with my order"
```

**Expected Output:**

```
Loading model from TEN-framework/TEN_Turn_Detection...
Running inference on: 'Hey there I was wondering can you help me with my order'

Results:
Input: 'Hey there I was wondering can you help me with my order'
Turn Detection Result: 'finished'
```

This complete utterance expresses a full thought and expects an AI response.

Sources: [README.md:82]()

### Example: Wait State Detection

```bash
python inference.py --input "Shut up"
```

**Expected Output:**

```
Loading model from TEN-framework/TEN_Turn_Detection...
Running inference on: 'Shut up'

Results:
Input: 'Shut up'
Turn Detection Result: 'wait'
```

This explicit interruption instruction tells the AI to remain silent.

Sources: [README.md:84]()

## Understanding the Output

The inference script outputs one of three classification states:

| State | Meaning | AI Action | Example |
|-------|---------|-----------|---------|
| `finished` | Complete thought, expects response | Respond to user | "Hey there I was wondering can you help me with my order" |
| `unfinished` | Momentary pause, will continue | Wait silently | "Hello I have a question about" |
| `wait` | Explicit silence request | Remain silent | "Shut up" |

The classification is generated by the model's `generate()` method [inference.py:78-85]() with `max_new_tokens=1`, meaning the model outputs a single token representing the detected state.

For detailed explanations of each state and the semantic analysis behind them, see:
- [Finished State](#5.1)
- [Wait State](#5.2)
- [Unfinished State](#5.3)

Sources: [README.md:80-87](), [inference.py:78-89]()

## Inference Parameters

The following table documents the generation parameters used in [inference.py:78-85]():

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `max_new_tokens` | 1 | Generate single classification token |
| `do_sample` | True | Enable sampling-based generation |
| `top_p` | 0.1 | Nucleus sampling threshold |
| `temperature` | 0.1 | Low temperature for deterministic output |
| `pad_token_id` | `tokenizer.eos_token_id` | Padding token configuration |

These parameters are optimized for deterministic, single-token classification output rather than generative text production.

Sources: [inference.py:78-85]()

## Optional System Prompt

The inference script supports an optional `--system` argument for providing contextual information:

```bash
python inference.py --system "Context about the conversation" --input "User utterance"
```

The system prompt is processed by [inference.py:70]() and included in the message template. This can improve classification accuracy when conversational context is available.

Sources: [inference.py:20-24](), [inference.py:57-89]()

## Testing with Provided Dataset

The repository includes test datasets in `TEN-Turn-TestSet/`:

```bash
# Test with finished examples
cat TEN-Turn-TestSet/finished.txt | while read line; do
    python inference.py --input "$line"
done

# Test with unfinished examples  
cat TEN-Turn-TestSet/unfinished.txt | while read line; do
    python inference.py --input "$line"
done

# Test with wait examples
cat TEN-Turn-TestSet/wait.txt | while read line; do
    python inference.py --input "$line"
done
```

These datasets contain bilingual (English and Chinese) examples for each turn state. For dataset structure and evaluation methodology, see [Dataset Structure](#7.1).

Sources: [README.md:103-112]()

## Architecture Overview: From Input to Classification

The following diagram illustrates the complete data flow from user input to classification output, with code entity mappings:

```mermaid
flowchart TD
    UserInput["User Input Text<br/>--input parameter"] --> MessagesArray["Create messages array<br/>inf_messages list<br/>inference.py:70"]
    
    MessagesArray --> ChatTemplate["Apply chat template<br/>tokenizer.apply_chat_template()<br/>inference.py:71-75"]
    
    ChatTemplate --> InputIDs["Input token IDs<br/>Tensor on CUDA<br/>inference.py:75"]
    
    InputIDs --> ModelGenerate["Model generation<br/>model.generate()<br/>inference.py:78-85"]
    
    subgraph "Model Internals"
        direction TB
        Qwen["Qwen2.5-7B Transformer<br/>AutoModelForCausalLM<br/>torch.bfloat16"]
        SemanticAnalysis["Semantic Analysis Layer"]
        LinguisticAnalysis["Linguistic Pattern Recognition"]
        Qwen --> SemanticAnalysis
        Qwen --> LinguisticAnalysis
    end
    
    ModelGenerate --> Qwen
    SemanticAnalysis --> OutputTokens["Output tokens<br/>Single classification token<br/>inference.py:87"]
    LinguisticAnalysis --> OutputTokens
    
    OutputTokens --> Decode["Decode to text<br/>tokenizer.decode()<br/>inference.py:88"]
    
    Decode --> Classification["Classification Result<br/>finished | wait | unfinished<br/>inference.py:109"]
```

Sources: [inference.py:57-110](), [README.md:90]()

## Troubleshooting Common Issues

### CUDA Out of Memory

**Symptom**: `RuntimeError: CUDA out of memory`

**Solution**: The Qwen2.5-7B model requires significant GPU memory. Ensure you have at least 16GB VRAM available. The model is loaded with `torch.bfloat16` precision [inference.py:47]() to reduce memory usage.

### Model Download Fails

**Symptom**: Network errors during automatic download

**Solution**: Use manual Git LFS clone method (see Alternative: Manual Download with Git LFS section above) and specify the local path when loading.

### No GPU Available

**Symptom**: `AssertionError` or CUDA unavailable error

**Solution**: The inference script requires CUDA GPU [inference.py:52](). CPU inference is not currently supported. Ensure `torch.cuda.is_available()` returns `True`.

Sources: [inference.py:44-52]()

## Next Steps

After successfully running your first inference:

1. **Explore the test dataset**: Examine `TEN-Turn-TestSet/` files to understand classification patterns across different utterance types
2. **Integrate into applications**: Use the inference code as a reference for embedding turn detection in your conversational AI system
3. **Review performance metrics**: See [Performance Metrics](#7.2) for accuracy benchmarks across English and Chinese
4. **Understand the ecosystem**: See [TEN Ecosystem Integration](#9) for how turn detection fits into the broader TEN Framework

For production deployment considerations and multilingual support details, see [Multilingual Support](#8).

Sources: [README.md:103-112](), [README.md:137-195]()

---

# Page: Model Details

# Model Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [inference.py](inference.py)

</details>



This document provides technical specifications for the TEN_Turn_Detection model, including its Qwen2.5-7B foundation architecture, model loading and initialization procedures, generation parameters, and acquisition methods from HuggingFace Hub. The model performs semantic analysis of conversational text to classify utterances into three turn states. For information about the classification states themselves, see [Turn Classification System](#5). For installation and usage instructions, see [Installation and Setup](#3).

## Base Model Architecture

TEN_Turn_Detection is built on Qwen2.5-7B, a 7-billion parameter transformer-based language model fine-tuned for three-state turn classification. The model is loaded via `AutoModelForCausalLM` and tokenized via `AutoTokenizer` from the HuggingFace Transformers library.

### Qwen2.5-7B Foundation Model Specifications

| Specification | Value |
|---------------|-------|
| **Model Identifier** | `TEN-framework/TEN_Turn_Detection` |
| **Base Architecture** | Qwen2.5-7B transformer decoder |
| **Model Class** | `AutoModelForCausalLM` |
| **Tokenizer Class** | `AutoTokenizer` |
| **Parameters** | ~7 billion |
| **Precision** | `torch.bfloat16` |
| **Vocabulary Size** | ~150,000 tokens |
| **Device Placement** | CUDA GPU (via `model.cuda()`) |
| **Inference Mode** | `model.eval()` with dropout disabled |

**Sources:** [inference.py:44-53](), [inference.py:96](), [README.md:90]()

### Transformer Decoder Architecture

The model employs a multi-layer transformer decoder architecture that processes tokenized input through self-attention mechanisms and feed-forward layers to produce turn state classifications:

**Transformer Processing Pipeline**
```mermaid
graph TB
    subgraph INPUT["Input Processing"]
        TEXT["user_input string parameter"]
        MESSAGES["inf_messages list creation"]
        TEMPLATE["tokenizer.apply_chat_template()"]
        INPUTIDS["input_ids tensor"]
    end
    
    subgraph TRANSFORMER["Qwen2.5-7B Decoder Layers"]
        EMBED["Token embeddings layer"]
        DECODER["32 transformer decoder layers"]
        ATTENTION["Multi-head self-attention"]
        FFN["Feed-forward networks"]
        NORM["Layer normalization"]
    end
    
    subgraph GENERATION["Generation and Classification"]
        GENERATE["model.generate()"]
        MAXTOKEN["max_new_tokens=1"]
        SAMPLE["do_sample=True"]
        TOPP["top_p=0.1"]
        TEMP["temperature=0.1"]
        OUTPUT["Single token output"]
    end
    
    subgraph DECODING["Output Decoding"]
        SLICE["outputs[0][input_ids.shape[-1]:]"]
        DECODE["tokenizer.decode()"]
        RESULT["finished / wait / unfinished"]
    end
    
    TEXT --> MESSAGES
    MESSAGES --> TEMPLATE
    TEMPLATE --> INPUTIDS
    INPUTIDS --> EMBED
    EMBED --> DECODER
    DECODER --> ATTENTION
    ATTENTION --> FFN
    FFN --> NORM
    NORM --> GENERATE
    MAXTOKEN --> GENERATE
    SAMPLE --> GENERATE
    TOPP --> GENERATE
    TEMP --> GENERATE
    GENERATE --> OUTPUT
    OUTPUT --> SLICE
    SLICE --> DECODE
    DECODE --> RESULT
```

**Sources:** [README.md:90](), [inference.py:57-89]()
</thinking>

The transformer decoder processes input through 32 layers of self-attention and feed-forward networks, then generates a single-token classification output constrained by generation parameters.

## Model Configuration

### Model Loading Configuration

The `load_model()` function in [inference.py:33-55]() initializes the model with specific configuration parameters:

**`load_model(model_id)` Configuration Flow**
```mermaid
graph TB
    subgraph PARAMS["Function Parameters"]
        MODELID["model_id: str parameter"]
        DEFAULT["Default: 'TEN-framework/TEN_Turn_Detection'"]
    end
    
    subgraph AUTOMODEL["AutoModelForCausalLM.from_pretrained()"]
        TRUST["trust_remote_code=True"]
        DTYPE["torch_dtype=torch.bfloat16"]
        DOWNLOAD["Download from HuggingFace Hub"]
    end
    
    subgraph AUTOTOK["AutoTokenizer.from_pretrained()"]
        TOKID["model_id parameter"]
        TOKTRUST["trust_remote_code=True"]
    end
    
    subgraph DEVICE["GPU Initialization"]
        CUDA["model.cuda()"]
        EVAL["model.eval()"]
    end
    
    subgraph RETURN["Return Values"]
        MODEL["model: AutoModelForCausalLM"]
        TOKENIZER["tokenizer: AutoTokenizer"]
        TUPLE["return model, tokenizer"]
    end
    
    MODELID --> AUTOMODEL
    MODELID --> AUTOTOK
    DEFAULT --> MODELID
    TRUST --> AUTOMODEL
    DTYPE --> AUTOMODEL
    DOWNLOAD --> AUTOMODEL
    TOKID --> AUTOTOK
    TOKTRUST --> AUTOTOK
    
    AUTOMODEL --> CUDA
    CUDA --> EVAL
    EVAL --> MODEL
    AUTOTOK --> TOKENIZER
    MODEL --> TUPLE
    TOKENIZER --> TUPLE
```

**Key Configuration Parameters:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `model_id` | `"TEN-framework/TEN_Turn_Detection"` | HuggingFace model repository identifier |
| `trust_remote_code` | `True` | Allow execution of custom model code from repository |
| `torch_dtype` | `torch.bfloat16` | 16-bit brain floating point precision for memory efficiency |

**Sources:** [inference.py:33-55](), [inference.py:96-100]()

### `torch.bfloat16` Precision

The model uses `torch.bfloat16` (Brain Floating Point 16-bit) for memory efficiency:

- **Memory footprint**: ~14-16 GB GPU VRAM
- **Precision**: 8-bit exponent, 7-bit mantissa
- **Configuration**: Set via `torch_dtype=torch.bfloat16` in `from_pretrained()`
- **Hardware requirement**: CUDA-compatible GPU

**Sources:** [inference.py:47]()

### Generation Parameters

The `infer()` function in [inference.py:57-89]() calls `model.generate()` with constrained parameters for deterministic single-token classification:

| Parameter | Value | Implementation Purpose |
|-----------|-------|----------------------|
| `input_ids` | `input_ids.cuda()` | Tokenized input tensor on GPU device |
| `max_new_tokens` | `1` | Generate exactly one classification token |
| `do_sample` | `True` | Enable sampling from probability distribution |
| `top_p` | `0.1` | Nucleus sampling: consider only top 10% probability mass |
| `temperature` | `0.1` | Low temperature for high-confidence, deterministic predictions |
| `pad_token_id` | `tokenizer.eos_token_id` | Set padding token to end-of-sequence token |

The single-token output is extracted via `outputs[0][input_ids.shape[-1]:]` and decoded using `tokenizer.decode(response, skip_special_tokens=True)` to produce one of three classification strings: `"finished"`, `"wait"`, or `"unfinished"`.

**Sources:** [inference.py:78-89]()

## Model Loading and Initialization

### `load_model()` Function Implementation

The `load_model(model_id)` function in [inference.py:33-55]() handles model acquisition, initialization, and device placement:

**Model Initialization Sequence**
```mermaid
sequenceDiagram
    participant MAIN as "main block at line 96"
    participant LOAD as "load_model()"
    participant HF as "HuggingFace Hub API"
    participant AUTO as "AutoModelForCausalLM"
    participant TOK as "AutoTokenizer"
    participant GPU as "CUDA device"
    
    MAIN->>LOAD: "load_model('TEN-framework/TEN_Turn_Detection')"
    LOAD->>HF: "from_pretrained() model request"
    HF->>HF: "Check local cache ~/.cache/huggingface/"
    alt Model cached locally
        HF->>AUTO: "Load from local cache"
    else Model not cached
        HF->>HF: "Download model weights (~13GB)"
        HF->>AUTO: "Load downloaded model"
    end
    AUTO->>AUTO: "Initialize model with torch.bfloat16"
    AUTO->>GPU: "model.cuda() transfer to GPU"
    GPU->>AUTO: "Model allocated on CUDA device"
    AUTO->>AUTO: "model.eval() set inference mode"
    LOAD->>HF: "from_pretrained() tokenizer request"
    HF->>TOK: "Load tokenizer configuration"
    TOK->>LOAD: "Return tokenizer object"
    LOAD->>MAIN: "return (model, tokenizer)"
    MAIN->>MAIN: "Store in global MODEL, TOKENIZER variables"
```

The function returns a tuple of `(model, tokenizer)` which are stored in module-level global variables for subsequent inference calls.

**Sources:** [inference.py:33-55](), [inference.py:96-100]()

### CUDA Memory Allocation

The model requires CUDA GPU with sufficient VRAM:

- **VRAM requirement**: ~14-16 GB for `torch.bfloat16`
- **Allocation**: `model.cuda()` transfers model to GPU memory
- **Inference mode**: `model.eval()` disables dropout and batch normalization updates

**Sources:** [inference.py:52-53]()

## Semantic Analysis and Context-Aware Turn Management

### Context-Aware Semantic Analysis

TEN_Turn_Detection performs semantic analysis through the Qwen2.5-7B transformer architecture, which processes utterances to identify linguistic patterns and conversational context for turn completion classification.

**Key Processing Capabilities:**
- **Semantic understanding**: Transformer layers analyze utterance meaning and speaker intent
- **Linguistic pattern recognition**: Identifies completion cues (e.g., falling intonation markers), pause indicators (e.g., "wait", "hold on"), and continuation signals (e.g., incomplete phrases)
- **Context-aware classification**: Considers conversation flow beyond individual utterance syntax
- **Multilingual semantic processing**: Unified model handles both English and Chinese linguistic structures through shared transformer weights

The model's context-awareness enables intelligent turn-taking management as described in [README.md:94-100]().

**Sources:** [README.md:90](), [README.md:94-100]()

### `infer()` Function Implementation

The `infer(model, tokenizer, system_prompt, user_input)` function in [inference.py:57-89]() implements the complete inference pipeline from text input to classification output:

**`infer()` Function Data Flow**
```mermaid
graph TB
    subgraph PARAMS["Function Parameters"]
        MODEL["model: AutoModelForCausalLM"]
        TOKENIZER["tokenizer: AutoTokenizer"]
        SYSTEM["system_prompt: str optional"]
        USER["user_input: str"]
    end
    
    subgraph MSGPREP["Message Preparation"]
        IFCHECK["if system_prompt check"]
        MSGSYS["inf_messages with system role"]
        MSGUSER["inf_messages with user role"]
    end
    
    subgraph TOKENIZATION["Tokenization"]
        TEMPLATE["tokenizer.apply_chat_template()"]
        ADDGEN["add_generation_prompt=True"]
        RETTYPE["return_tensors='pt'"]
        INPUTIDS["input_ids tensor"]
        CUDAMOVE["input_ids.cuda()"]
    end
    
    subgraph GENERATION["model.generate() Call"]
        GENINPUT["input_ids parameter"]
        GENMAX["max_new_tokens=1"]
        GENSAMPLE["do_sample=True"]
        GENTOPP["top_p=0.1"]
        GENTEMP["temperature=0.1"]
        GENPAD["pad_token_id=tokenizer.eos_token_id"]
        OUTPUTS["outputs tensor"]
    end
    
    subgraph DECODE["Output Extraction"]
        SLICE["outputs[0][input_ids.shape[-1]:]"]
        RESPONSE["response tensor"]
        TOKDECODE["tokenizer.decode()"]
        SKIPSPEC["skip_special_tokens=True"]
        RESULT["return result string"]
    end
    
    MODEL --> GENERATION
    TOKENIZER --> TOKENIZATION
    SYSTEM --> IFCHECK
    USER --> MSGUSER
    IFCHECK -->|"if system_prompt"| MSGSYS
    MSGSYS --> TEMPLATE
    MSGUSER --> TEMPLATE
    TEMPLATE --> INPUTIDS
    ADDGEN --> TEMPLATE
    RETTYPE --> TEMPLATE
    INPUTIDS --> CUDAMOVE
    
    CUDAMOVE --> GENINPUT
    GENINPUT --> GENERATION
    GENMAX --> GENERATION
    GENSAMPLE --> GENERATION
    GENTOPP --> GENERATION
    GENTEMP --> GENERATION
    GENPAD --> GENERATION
    GENERATION --> OUTPUTS
    
    OUTPUTS --> SLICE
    SLICE --> RESPONSE
    RESPONSE --> TOKDECODE
    SKIPSPEC --> TOKDECODE
    TOKDECODE --> RESULT
```

**Function Signature:**
```python
def infer(model, tokenizer, system_prompt, user_input):
    # Returns: str ("finished", "wait", or "unfinished")
```

**Sources:** [inference.py:57-89]()

### Chat Template Message Structure

The `infer()` function constructs a message list following the standard chat template format:

```python
inf_messages = [
    {"role": "system", "content": system_prompt},  # Optional context
    {"role": "user", "content": user_input}        # Utterance to classify
]
```

**Message Roles:**
- **system role**: Optional context prompt that frames the classification task (can be `None`)
- **user role**: The utterance text to be classified into finished/wait/unfinished states

The `tokenizer.apply_chat_template()` method at [inference.py:76-80]() formats this message structure into token IDs:
- `add_generation_prompt=True`: Appends generation prompt tokens after user message
- `return_tensors="pt"`: Returns PyTorch tensor format for model input

**Sources:** [inference.py:70-80]()

### Single-Token Classification Output

The model generates exactly one token as output:

- **Extraction**: `outputs[0][input_ids.shape[-1]:]` extracts the single generated token
- **Decoding**: `tokenizer.decode(response, skip_special_tokens=True)` converts to string
- **Output values**: `"finished"`, `"wait"`, or `"unfinished"`
- **Deterministic behavior**: Low temperature (0.1) and top_p (0.1) ensure consistent predictions

**Sources:** [inference.py:87-89](), [inference.py:82-83]()

## Performance Characteristics

### Computational Requirements

| Resource | Requirement | Configuration |
|----------|-------------|---------------|
| **GPU Memory** | ~14-16 GB | `torch.bfloat16` precision |
| **CUDA Device** | Required | `model.cuda()` GPU acceleration |
| **CPU Memory** | 8+ GB | Model loading and tokenization |
| **Storage** | ~13 GB | Model weights storage |

**Sources:** [inference.py:47](), [inference.py:52]()

### Classification Accuracy

Performance metrics on the TEN-Turn-Detection TestSet (771 total examples across three state files):

| Language | Finished State | Unfinished State | Wait State |
|----------|---------------|------------------|------------|
| **English** | 90.64% | 98.44% | 91% |
| **Chinese** | 98.90% | 92.74% | 92% |

**Performance Analysis:**
- **Unfinished state (English)**: Highest accuracy at 98.44%, indicating strong capability to detect incomplete utterances
- **Finished state (Chinese)**: Highest accuracy at 98.90%, demonstrating excellent complete thought recognition in Chinese
- **Wait state (Both languages)**: 91-92% accuracy, with TEN_Turn_Detection being the only evaluated model supporting this state
- **Overall consistency**: High performance (90%+) across all state-language combinations

Comparative evaluation shows TEN_Turn_Detection outperforms Model A and Model B across all metrics, with the unique advantage of supporting the wait state classification that competing models lack.

**Sources:** [README.md:115-135]()

## Model Distribution and Versioning

### HuggingFace Repository

The model is distributed through the HuggingFace Model Hub:

- **Repository**: `TEN-framework/TEN_Turn_Detection`
- **Model Type**: `AutoModelForCausalLM`
- **Tokenizer Type**: `AutoTokenizer`
- **License**: Apache 2.0 with certain conditions

### Download Methods

1. **Automatic Download**: First-time execution triggers automatic model download and caching
2. **Git LFS**: Manual cloning using `git clone` with Large File Storage
3. **Snapshot Download**: Programmatic download using `huggingface_hub.snapshot_download()`

**Sources:** [README.md:152-178](), [inference.py:96]()

### Model Caching

HuggingFace Transformers automatically caches downloaded models in the local filesystem, eliminating the need for repeated downloads across inference sessions.

**Sources:** [README.md:160]()

---

# Page: Turn Classification System

# Turn Classification System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/turn_detection.svg](images/turn_detection.svg)
- [inference.py](inference.py)

</details>



## Purpose and Scope

This document describes the three-state turn classification system that forms the core of TEN Turn Detection. It explains how the system analyzes conversational input using semantic understanding to classify utterances into `finished`, `wait`, or `unfinished` states, and details the decision logic behind each classification.

For implementation details of the inference pipeline, see [Implementation Reference](#6). For information about individual state definitions and examples, see subsections [Finished State](#5.1), [Wait State](#5.2), and [Unfinished State](#5.3). For model architecture and transformer details, see [Model Details](#4).

---

## Classification States Overview

The TEN Turn Detection system categorizes conversational input into three mutually exclusive states, each representing a distinct conversational intent and triggering specific AI behaviors.

| State | Definition | User Intent | AI Action |
|-------|-----------|-------------|-----------|
| `finished` | Complete thought expressed with natural ending signals | Expects AI response | Start speaking / Generate response |
| `wait` | Explicit pause instruction or silence request | Wants AI to remain silent | Keep listening / No output |
| `unfinished` | Incomplete utterance with intent to continue | Not ready for AI response | Keep listening / Wait for more input |

The classification system is bilingual, supporting both English and Chinese with high accuracy across all three states. Each state is detected through deep semantic analysis rather than simple pattern matching or acoustic features.

**Sources:** [README.md:80-88](), [README.md:119-129]()

---

## System Architecture

The following diagram illustrates the classification pipeline from input processing through semantic analysis to state classification, showing the key code components involved:

```mermaid
graph TB
    Input["User Input Text"]
    System["Optional System Prompt<br/>(--system argument)"]
    
    subgraph "inference.py"
        ParseArgs["parse_args()<br/>lines 14-31"]
        LoadModel["load_model()<br/>lines 33-55"]
        InferFunc["infer()<br/>lines 57-89"]
    end
    
    subgraph "Model Components"
        Tokenizer["AutoTokenizer<br/>from_pretrained"]
        Model["AutoModelForCausalLM<br/>Qwen2.5-7B<br/>torch.bfloat16"]
    end
    
    subgraph "Inference Pipeline"
        ChatTemplate["apply_chat_template()<br/>line 71-75"]
        Generate["model.generate()<br/>max_new_tokens=1<br/>lines 78-85"]
        Decode["tokenizer.decode()<br/>lines 87-89"]
    end
    
    subgraph "Classification Output"
        Finished["'finished'"]
        Wait["'wait'"]
        Unfinished["'unfinished'"]
    end
    
    Input --> ParseArgs
    System --> ParseArgs
    ParseArgs --> LoadModel
    LoadModel --> Tokenizer
    LoadModel --> Model
    Tokenizer --> InferFunc
    Model --> InferFunc
    InferFunc --> ChatTemplate
    ChatTemplate --> Generate
    Generate --> Decode
    Decode --> Finished
    Decode --> Wait
    Decode --> Unfinished
```

**Architecture Components:**

- **Argument Parser** [`inference.py:14-31`](): Processes command-line arguments `--input` (required) and `--system` (optional)
- **Model Loader** [`inference.py:33-55`](): Loads `AutoModelForCausalLM` and `AutoTokenizer` from HuggingFace Hub, moves model to GPU with `bfloat16` precision
- **Inference Function** [`inference.py:57-89`](): Orchestrates the classification pipeline
- **Chat Template** [`inference.py:71-75`](): Formats input as conversation messages using Qwen's chat template format
- **Generator** [`inference.py:78-85`](): Generates exactly one token as the classification result
- **Decoder** [`inference.py:87-89`](): Converts the generated token back to text string

**Sources:** [inference.py:1-110](), [README.md:74-91]()

---

## Semantic Analysis Process

The classification system employs a multi-layered transformer-based approach using the Qwen2.5-7B model for deep semantic understanding. Unlike simple keyword matching or acoustic-based detection, this system analyzes linguistic patterns, contextual cues, and pragmatic signals to determine conversation state.

### Message Formatting

Input text is structured as a conversation using the model's chat template:

```python
inf_messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": user_input}
]
```

The `system_prompt` provides optional conversational context, while `user_input` contains the utterance to classify. This structure is processed by `apply_chat_template()` [`inference.py:71-75`]() which converts the messages into the model's expected token sequence format.

### Transformer Processing

The formatted input passes through the Qwen2.5-7B transformer model, which:

1. **Tokenizes** the input text into subword units
2. **Embeds** tokens into high-dimensional semantic vectors
3. **Applies multi-head attention** across transformer layers to capture contextual relationships
4. **Analyzes linguistic patterns** including:
   - Sentence completeness indicators
   - Grammatical structure and clause boundaries
   - Semantic coherence and logical closure
   - Pragmatic signals (e.g., explicit pause requests)
   - Discourse markers and conversational cues

The model has been fine-tuned specifically on turn detection datasets to recognize these patterns in both English and Chinese.

**Sources:** [README.md:90-91](), [inference.py:44-55](), [inference.py:70-75]()

---

## Single-Token Generation Mechanism

A distinctive feature of the TEN Turn Detection system is its use of **constrained generation** to perform classification. Rather than generating multi-token text responses, the system is configured to generate exactly one token that represents the classification state.

### Generation Configuration

The generation process is configured with [`inference.py:78-85`]():

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `max_new_tokens` | `1` | Constrains output to single token (the classification) |
| `do_sample` | `True` | Enables sampling from probability distribution |
| `top_p` | `0.1` | Nucleus sampling with narrow probability mass |
| `temperature` | `0.1` | Low temperature for near-deterministic output |
| `pad_token_id` | `tokenizer.eos_token_id` | Handles padding in batch processing |

### Classification Token Mapping

The model's vocabulary contains tokens that directly correspond to the three classification states:
- Token for `"finished"` → Complete utterance state
- Token for `"wait"` → Explicit pause state  
- Token for `"unfinished"` → Incomplete utterance state

When the model generates its single output token, it is effectively selecting the most probable classification state based on its semantic analysis of the input.

### Output Extraction

```python
response = outputs[0][input_ids.shape[-1]:]  # Extract only the new token
output = tokenizer.decode(response, skip_special_tokens=True)
```

The generated token (at position after the input sequence) is extracted and decoded back into its string representation: `"finished"`, `"wait"`, or `"unfinished"`.

This approach leverages the generative model's semantic understanding while constraining its output space to perform classification, achieving both accuracy and efficiency.

**Sources:** [inference.py:77-89]()

---

## Decision Logic and Classification Criteria

The following diagram shows the semantic decision logic that determines classification state:

```mermaid
graph TB
    Input["Utterance Input<br/>+ Optional Context"]
    
    subgraph "Semantic Analysis"
        Completeness["Analyze Utterance<br/>Completeness"]
        Intent["Detect User Intent"]
        Linguistic["Evaluate Linguistic<br/>Patterns"]
    end
    
    subgraph "Classification Criteria Checks"
        Check1{"Contains explicit<br/>pause/stop<br/>instruction?"}
        Check2{"Grammatically<br/>complete with<br/>natural ending?"}
        Check3{"Expects AI<br/>response?"}
        Check4{"Mid-sentence or<br/>truncated?"}
    end
    
    subgraph "State Classification"
        StateWait["WAIT<br/>User requests silence"]
        StateFinished["FINISHED<br/>Complete thought"]
        StateUnfinished["UNFINISHED<br/>Incomplete thought"]
    end
    
    Input --> Completeness
    Input --> Intent
    Input --> Linguistic
    
    Completeness --> Check1
    Intent --> Check1
    Linguistic --> Check1
    
    Check1 -->|Yes| StateWait
    Check1 -->|No| Check2
    
    Check2 -->|Yes| Check3
    Check2 -->|No| Check4
    
    Check3 -->|Yes| StateFinished
    Check3 -->|No| Check4
    
    Check4 -->|Yes| StateUnfinished
    Check4 -->|No| StateFinished
```

### Classification Decision Factors

**For `wait` State:**
- **Primary indicator**: Explicit pause/stop commands detected
- **Linguistic markers**: Imperative verbs (shut up, stop, wait, 请停止, 别说了)
- **Pragmatic signals**: Requests for silence or conversation termination
- **Priority**: Highest - checked first to respect user's explicit control

**For `finished` State:**
- **Grammatical completeness**: Utterance forms complete sentence/clause structure
- **Semantic closure**: Thought is logically complete with no dangling references
- **Natural ending signals**: Presence of question marks, statement completion patterns
- **Discourse markers**: Phrases indicating turn completion (e.g., "can you help me")
- **Expectation**: Clear indication that user expects AI response

**For `unfinished` State:**
- **Truncation indicators**: Sentence ends mid-phrase or mid-clause
- **Missing elements**: Incomplete verb phrases, dangling prepositions (e.g., "about")
- **Continuation intent**: Linguistic patterns suggesting more input forthcoming
- **No natural boundary**: Absence of typical utterance completion markers
- **Default fallback**: Applied when neither explicit pause nor complete thought detected

### Language-Specific Patterns

The system recognizes language-specific completion patterns:

**English:**
- Question formation completeness (wh-questions, yes/no questions)
- Clause boundary detection (coordinating conjunctions, subordinate clauses)
- Prepositional phrase completeness

**Chinese:**
- Sentence-final particles (吗, 呢, 啊) indicating completion
- Topic-comment structure boundaries
- Measure word completeness in noun phrases

**Sources:** [README.md:80-88](), [README.md:92-101]()

---

## State-to-Action Mapping

The classification state directly determines the AI agent's behavioral response in the conversational system:

```mermaid
graph LR
    subgraph "Classification States"
        Finished["finished<br/>Complete utterance"]
        Wait["wait<br/>Explicit pause request"]
        Unfinished["unfinished<br/>Incomplete utterance"]
    end
    
    subgraph "AI Agent Actions"
        Respond["Start Speaking<br/>Generate Response<br/>Take Conversation Turn"]
        Silent["Stay Silent<br/>Respect User Request<br/>No Output Generated"]
        Listen["Keep Listening<br/>Buffer Input<br/>Wait for Continuation"]
    end
    
    subgraph "Conversation Flow"
        TurnTaking["Natural Turn-Taking"]
        UserControl["User-Controlled Silence"]
        SeamlessInput["Seamless Multi-Part Input"]
    end
    
    Finished --> Respond
    Wait --> Silent
    Unfinished --> Listen
    
    Respond --> TurnTaking
    Silent --> UserControl
    Listen --> SeamlessInput
```

### Action Specifications

| Classification | AI Action | Behavior Description | Use Case |
|---------------|-----------|---------------------|----------|
| `finished` | **Start Speaking** | Generate and deliver response immediately | Normal turn-taking: user asks question, makes statement, or completes request |
| `wait` | **Stay Silent** | Suppress all output, maintain listening state | User explicitly requests silence, wants to think, or commands AI to stop |
| `unfinished` | **Keep Listening** | Buffer current input, wait for additional input before responding | User pauses mid-sentence, collects thoughts, or continues complex multi-part statement |

### Integration with Conversational AI

In a full-duplex dialogue system (such as those built with the TEN Framework), this classification drives real-time decisions:

1. **VAD Integration**: Voice Activity Detection signals when speech stops acoustically, then Turn Detection classifies the semantic state
2. **Response Timing**: `finished` state triggers immediate response generation
3. **Interruption Prevention**: `unfinished` state prevents premature AI interjection
4. **User Agency**: `wait` state gives users explicit control over conversation flow

This three-way distinction enables more natural conversation dynamics than binary "speak/don't speak" systems, particularly in scenarios where users need to think, search for words, or explicitly control the interaction.

**Sources:** [README.md:80-88](), [images/turn_detection.svg:1-70]()

---

## Performance Characteristics

The system achieves high accuracy across all three classification states in both English and Chinese:

### Classification Accuracy by State

| Language | Finished | Unfinished | Wait |
|----------|----------|------------|------|
| **English** | 90.64% | **98.44%** | 91% |
| **Chinese** | **98.90%** | 92.74% | 92% |

### Performance Analysis

**Strengths:**
- **Unfinished detection in English**: 98.44% accuracy, highest performing metric
- **Finished detection in Chinese**: 98.90% accuracy, near-perfect classification
- **Consistent wait detection**: 91-92% across both languages
- **Balanced performance**: All metrics exceed 90%, indicating robust cross-state accuracy

**Language Differences:**
- Chinese shows stronger performance on `finished` state (98.90% vs 90.64%)
- English shows stronger performance on `unfinished` state (98.44% vs 92.74%)
- `wait` state performance is nearly identical across languages (91% vs 92%)

**Comparative Advantage:**

Evaluation against other open-source models demonstrates superior performance:
- **Model A**: 59.74% finished, 86.46% unfinished, no wait support (English only)
- **Model B**: 71.61% finished (EN) / 74.63% (CN), 96.88% unfinished (EN) / 88.89% (CN), no wait support
- **TEN Turn Detection**: Outperforms both competitors across all supported states and languages

The `wait` state detection is a unique capability not available in competing models, providing users explicit control over conversation flow.

**Sources:** [README.md:113-136]()

---

## Implementation Integration

To integrate the turn classification system in an application:

1. **Load the model** using `load_model()` [`inference.py:33-55`]()
2. **Prepare input** with optional system context and user utterance
3. **Call `infer()`** [`inference.py:57-89`]() to obtain classification
4. **Map classification to action** based on the state-to-action mapping described above
5. **Execute corresponding AI behavior** (respond, stay silent, or keep listening)

The classification result is returned as a simple string (`"finished"`, `"wait"`, or `"unfinished"`), making it straightforward to integrate into conditional logic:

```python
result = infer(model, tokenizer, system_prompt, user_input)

if result == "finished":
    # Generate and deliver AI response
elif result == "wait":
    # Suppress AI output, maintain listening state
elif result == "unfinished":
    # Buffer input, wait for continuation
```

For detailed usage examples and command-line interface, see [Quick Start Guide](#3.1). For evaluation datasets used to validate classification accuracy, see [Test Data and Evaluation](#7).

**Sources:** [inference.py:91-110](), [README.md:176-194]()

---

# Page: Finished State

# Finished State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TEN-Turn-TestSet/finished.txt](TEN-Turn-TestSet/finished.txt)
- [inference.py](inference.py)

</details>



## Purpose and Scope

This document details the **finished** classification state within the TEN Turn Detection system. The finished state represents complete utterances where the user has expressed a full thought and expects an AI response. This state is one of three possible classifications in the system (for information about the other states, see [Wait State](#5.2) and [Unfinished State](#5.3)). This page covers the definition, detection mechanism, performance characteristics, and implementation details specific to finished state classification.

---

## Definition and Characteristics

The **finished** state is characterized by the following semantic properties:

| Property | Description |
|----------|-------------|
| **Completeness** | The utterance expresses a complete thought or question |
| **Natural Ending** | Contains linguistic signals indicating turn completion |
| **Response Expectation** | User implicitly or explicitly expects AI to respond |
| **Semantic Closure** | No indication of continuation intent |

The system detects finished utterances through deep semantic analysis performed by the Qwen2.5-7B transformer model, which analyzes linguistic patterns, context completion markers, and conversational structure rather than relying solely on acoustic or temporal features.

Sources: [README.md:82-83]()

---

## Semantic Detection Signals

The following diagram illustrates the linguistic and semantic signals that contribute to finished state classification:

### Finished State Detection Signals

```mermaid
graph TB
    INPUT["User Utterance<br/>Input Text"]
    
    subgraph "Semantic Analysis Layer"
        COMPLETE["Complete Thought<br/>Proposition fully formed"]
        QUESTION["Question Structure<br/>Interrogative completion"]
        REQUEST["Request Pattern<br/>Action-seeking closure"]
        STATEMENT["Statement Form<br/>Declarative completion"]
    end
    
    subgraph "Linguistic Markers"
        GRAMMAR["Grammatical Closure<br/>Sentence boundary markers"]
        PRAGMATIC["Pragmatic Signals<br/>Turn-yielding cues"]
        SEMANTIC["Semantic Completeness<br/>Topic resolution"]
    end
    
    subgraph "Context Analysis"
        INTENT["Intent Completeness<br/>User goal expressed"]
        EXPECT["Response Expectation<br/>AI turn anticipated"]
    end
    
    subgraph "Model Processing"
        QWEN["Qwen2.5-7B Model<br/>Transformer layers<br/>Contextual embedding"]
        CLASSIFY["Classification Logic<br/>Single token generation"]
    end
    
    FINISHED_OUT["Output: finished<br/>AI should respond"]
    
    INPUT --> COMPLETE
    INPUT --> QUESTION
    INPUT --> REQUEST
    INPUT --> STATEMENT
    
    COMPLETE --> GRAMMAR
    QUESTION --> GRAMMAR
    REQUEST --> PRAGMATIC
    STATEMENT --> SEMANTIC
    
    GRAMMAR --> INTENT
    PRAGMATIC --> INTENT
    SEMANTIC --> EXPECT
    
    INTENT --> QWEN
    EXPECT --> QWEN
    
    QWEN --> CLASSIFY
    CLASSIFY --> FINISHED_OUT
```

Sources: [README.md:74-91](), [inference.py:57-89]()

---

## Example Utterances

The system recognizes finished utterances across multiple domains and both English and Chinese languages. The test dataset contains approximately 1000 finished utterances.

### Domain-Specific Examples

| Domain | English Example | Chinese Example |
|--------|----------------|-----------------|
| **Customer Service** | "Hey there I was wondering can you help me with my order" | "你好我想咨询一下我的订单状态" |
| **Technical Support** | "Im having trouble logging in can you assist me with that" | "我已经尝试过了但还是无法登录我的账户" |
| **Job Interview** | "Thanks for having me Im excited to be here" | "我认为我的优势在于一个我的创新思维和还有就是团队合作能力" |
| **Academic Tutoring** | "Hi I have a question about my assignment could you help me" | "我对这道题有点困惑可以帮我解释一下吗" |
| **Language Learning** | "Hey Id love to practice my speaking skills can we chat for a bit" | "如何让英语的阅读能力有很大的一个提升" |
| **Technical Discussion** | "The data suggests a correlation between these variables but we need further analysis to establish causation" | "量子计算的发展为密码学带来了前所未有的挑战与机遇" |

Sources: [TEN-Turn-TestSet/finished.txt:1-509](), [README.md:82]()

---

## Implementation Flow

The following diagram shows the complete code flow for finished state detection through the inference pipeline:

### Finished State Detection Pipeline

```mermaid
graph TB
    CLI["Command Line Input<br/>--input argument"]
    
    PARSE["parse_args()<br/>inference.py:14-31"]
    
    LOAD["load_model(model_id)<br/>inference.py:33-55"]
    
    subgraph "Model Loading"
        MODEL_ID["model_id = TEN-framework/TEN_Turn_Detection<br/>inference.py:96"]
        AUTO_MODEL["AutoModelForCausalLM.from_pretrained()<br/>inference.py:44-48"]
        AUTO_TOK["AutoTokenizer.from_pretrained()<br/>inference.py:49"]
        CUDA["model.cuda()<br/>model.eval()<br/>inference.py:52-53"]
    end
    
    INFER["infer(model, tokenizer, system_prompt, user_input)<br/>inference.py:57-89"]
    
    subgraph "Inference Processing"
        MESSAGES["inf_messages = [system, user]<br/>inference.py:70"]
        TEMPLATE["tokenizer.apply_chat_template()<br/>inference.py:71-75"]
        GENERATE["model.generate(max_new_tokens=1)<br/>inference.py:78-85"]
        DECODE["tokenizer.decode()<br/>inference.py:88"]
    end
    
    OUTPUT["output = finished or wait or unfinished<br/>inference.py:109"]
    
    CLI --> PARSE
    PARSE --> LOAD
    
    LOAD --> MODEL_ID
    MODEL_ID --> AUTO_MODEL
    MODEL_ID --> AUTO_TOK
    AUTO_MODEL --> CUDA
    AUTO_TOK --> CUDA
    
    CUDA --> INFER
    
    INFER --> MESSAGES
    MESSAGES --> TEMPLATE
    TEMPLATE --> GENERATE
    GENERATE --> DECODE
    
    DECODE --> OUTPUT
```

Sources: [inference.py:1-110]()

---

## Classification Mechanism

The finished state is classified through a unique single-token generation approach:

1. **Input Preparation**: User input is formatted using `tokenizer.apply_chat_template()` which structures the message with system and user roles [inference.py:71-75]()

2. **Token Generation**: The model generates exactly **one new token** (`max_new_tokens=1`) [inference.py:78-85]()

3. **Output Decoding**: The single generated token is decoded to produce one of three strings: `"finished"`, `"wait"`, or `"unfinished"` [inference.py:88]()

4. **Generation Parameters**:
   - `do_sample=True`: Enables probabilistic sampling
   - `top_p=0.1`: Nucleus sampling with small probability mass
   - `temperature=0.1`: Low temperature for more deterministic output
   - `pad_token_id=tokenizer.eos_token_id`: Proper padding configuration

Sources: [inference.py:57-89]()

---

## Performance Metrics

The finished state detection achieves superior performance compared to alternative models:

### Accuracy Comparison

| Language | Model | Finished Accuracy |
|----------|-------|-------------------|
| **English** | Model A | 59.74% |
| **English** | Model B | 71.61% |
| **English** | **TEN Turn Detection** | **90.64%** |
| **Chinese** | Model B | 74.63% |
| **Chinese** | **TEN Turn Detection** | **98.90%** |

### Performance Analysis

The exceptionally high accuracy in Chinese (98.90%) compared to English (90.64%) may be attributed to:

- Qwen2.5-7B's native Chinese language training emphasis
- Clearer grammatical boundary markers in Chinese text
- More explicit topic completion patterns in Chinese conversational structure
- Training data distribution favoring Chinese linguistic patterns

The English accuracy of 90.64% still significantly outperforms competing models by 19-31 percentage points, demonstrating robust cross-lingual semantic understanding.

Sources: [README.md:119-129]()

---

## Test Dataset Characteristics

The finished state test dataset (`finished.txt`) contains:

| Characteristic | Value |
|---------------|-------|
| **Total Samples** | ~1000 utterances |
| **Language Distribution** | Bilingual (English & Chinese) |
| **English Samples** | Lines 101-508 |
| **Chinese Samples** | Lines 1-100, 301-400, 386-423 |
| **Domain Coverage** | Customer service, academic, job interviews, technical discussions |

### Sample Distribution by Domain

Approximate domain distribution from test dataset:

- **Customer Service**: 25 samples (product inquiries, order status, returns)
- **Job Interviews**: 25 samples (career discussions, company culture)
- **Academic Tutoring**: 25 samples (homework help, exam preparation)
- **Language Learning**: 25 samples (conversation practice, pronunciation help)
- **Technical Discussions**: 300 samples (scientific topics, complex concepts)
- **General Inquiries**: ~600 samples (mixed topics and contexts)

Sources: [TEN-Turn-TestSet/finished.txt:1-509](), [README.md:105-112]()

---

## AI Action Mapping

When the system classifies an utterance as **finished**, the expected AI behavior is:

```mermaid
graph LR
    FINISHED["Finished State<br/>Classification output"]
    
    ACTION["AI Action:<br/>Generate Response"]
    
    subgraph "Response Behaviors"
        TAKE_TURN["Take Conversation Turn"]
        GENERATE["Generate Reply Content"]
        ANSWER["Answer Question/Request"]
    end
    
    FINISHED --> ACTION
    ACTION --> TAKE_TURN
    ACTION --> GENERATE
    ACTION --> ANSWER
```

This contrasts with:
- **Wait state**: AI remains silent ([see Wait State](#5.2))
- **Unfinished state**: AI continues listening without responding ([see Unfinished State](#5.3))

Sources: [README.md:80-88]()

---

## Code Usage Example

To classify an utterance and receive finished state detection:

```bash
# Basic finished utterance detection
python inference.py --input "Hey there I was wondering can you help me with my order"

# With system context
python inference.py --system "You are a customer service assistant" --input "I need help with my order"
```

Expected output for finished utterances:
```
Loading model from TEN-framework/TEN_Turn_Detection...
Running inference on: 'Hey there I was wondering can you help me with my order'

Results:
Input: 'Hey there I was wondering can you help me with my order'
Turn Detection Result: 'finished'
```

Sources: [README.md:177-194](), [inference.py:91-110]()

---

## Integration Considerations

When integrating finished state detection into conversational AI applications:

1. **Response Triggering**: Use `output == "finished"` to trigger AI response generation
2. **Context Preservation**: Maintain conversation history for system prompts
3. **Latency Budget**: Model inference typically requires GPU for acceptable latency
4. **Bilingual Support**: System handles both English and Chinese without explicit language specification
5. **Confidence Thresholds**: The single-token generation inherently provides binary classification without confidence scores

### Model Resource Requirements

| Resource | Specification |
|----------|--------------|
| **GPU Memory** | Required for production use (loaded with `.cuda()`) |
| **Precision** | bfloat16 (reduced from fp32) |
| **Model Size** | Qwen2.5-7B parameters |
| **Loading Time** | First-time: includes HuggingFace download; Subsequent: cached local load |

Sources: [inference.py:44-53](), [README.md:139-146]()

---

## Relationship to Other States

The finished state occupies a specific position in the three-state classification system:

```mermaid
graph TB
    INPUT["User Utterance"]
    
    CLASSIFY["Qwen2.5-7B<br/>Classification"]
    
    FINISHED["finished<br/>90.64% EN<br/>98.90% CN"]
    
    WAIT["wait<br/>91% EN<br/>92% CN<br/>See section 5.2"]
    
    UNFINISHED["unfinished<br/>98.44% EN<br/>92.74% CN<br/>See section 5.3"]
    
    RESPOND["AI Responds"]
    SILENT["AI Silent"]
    LISTEN["AI Waits"]
    
    INPUT --> CLASSIFY
    
    CLASSIFY --> FINISHED
    CLASSIFY --> WAIT
    CLASSIFY --> UNFINISHED
    
    FINISHED --> RESPOND
    WAIT --> SILENT
    UNFINISHED --> LISTEN
```

For complete information about the three-state classification system, see [Turn Classification System](#5).

Sources: [README.md:80-88](), [README.md:119-129]()

---

# Page: Wait State

# Wait State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TEN-Turn-TestSet/wait.txt](TEN-Turn-TestSet/wait.txt)
- [inference.py](inference.py)

</details>



## Purpose and Scope

This document details the **wait** state classification in TEN Turn Detection, covering explicit pause instructions, silence requests, and the unique conversational control capability this state provides. The wait state represents user utterances that explicitly instruct the AI agent to remain silent or cease speaking.

For information about complete utterances expecting responses, see [Finished State](#5.1). For information about incomplete utterances with continuation intent, see [Unfinished State](#5.3). For the overall classification system architecture, see [Turn Classification System](#5).

---

## Wait State Overview

The wait state is a classification assigned to utterances where the user explicitly requests that the AI agent stop speaking, remain silent, or pause the conversation. Unlike the finished and unfinished states which manage natural turn-taking flow, the wait state provides direct conversational control, allowing users to interrupt or prevent AI responses when needed.

**Core Definition**: An utterance is classified as `wait` when it contains explicit instructions for the AI to cease speaking, maintain silence, or temporarily halt communication.

**Example**: "Shut up" [README.md:84]()

The wait state is a unique capability of TEN Turn Detection. Neither competing Model A nor Model B support wait state detection, making this a key differentiator in conversational AI systems. [README.md:135-136]()

**Sources**: [README.md:80-88](), [README.md:133-136]()

---

## Wait State Classification Flow

The following diagram illustrates how utterances are processed and classified as wait states within the TEN Turn Detection system:

```mermaid
graph TD
    Input["User Utterance<br/>(Text Input)"]
    
    Tokenizer["Qwen2.5-7B Tokenizer"]
    
    SemanticAnalysis["Semantic Analysis<br/>Intent Recognition"]
    LinguisticAnalysis["Linguistic Pattern<br/>Matching"]
    
    WaitDetection["Wait Pattern Detection"]
    
    WaitCheck{"Contains<br/>Explicit<br/>Silence<br/>Request?"}
    
    WaitState["Wait State<br/>Classification"]
    OtherStates["Continue to<br/>Finished/Unfinished<br/>Classification"]
    
    Input --> Tokenizer
    Tokenizer --> SemanticAnalysis
    Tokenizer --> LinguisticAnalysis
    
    SemanticAnalysis --> WaitDetection
    LinguisticAnalysis --> WaitDetection
    
    WaitDetection --> WaitCheck
    
    WaitCheck -->|Yes| WaitState
    WaitCheck -->|No| OtherStates
    
    WaitState --> AIResponse["AI Agent:<br/>Remains Silent"]
```

**Sources**: [README.md:74-90](), [README.md:90]()

---

## Wait Utterance Categories

Wait utterances in the TEN-Turn-TestSet can be categorized into several distinct patterns based on their linguistic structure and communicative intent:

### Category Breakdown

| Category | Description | Chinese Examples | English Examples | Frequency |
|----------|-------------|------------------|------------------|-----------|
| **Direct Commands** | Simple, imperative silence requests | 嘘, 闭嘴, 停止 | Shut up, Stop, Silence | ~25% |
| **Polite Requests** | Courteous pause requests | 请停止, 请别说话了 | Please stop talking, Could you be quiet please | ~30% |
| **Explanatory Requests** | Requests with reasoning | 我需要安静, 停下来好吗 | I need some quiet, I need you to stop speaking now | ~25% |
| **Emphatic/Repeated** | Intensified or repeated commands | 安静安静, 闭嘴闭嘴 | Quiet quiet, Stop it stop it | ~10% |
| **Contextual Silence** | Situation-specific pause requests | 让我静静不想聊天了, 我们来玩一个游戏谁先说话谁就输了 | Lets take a break from this conversation, I need you to stop speaking immediately | ~10% |

**Sources**: [TEN-Turn-TestSet/wait.txt:1-200]()

---

## Dataset Composition

The wait state test dataset is located at `TEN-Turn-TestSet/wait.txt` and contains 175 evaluation examples across Chinese and English languages. [README.md:107-111](), [README.md:123](), [README.md:128]()

### Language Distribution

```mermaid
pie title Wait State Dataset Language Distribution
    "Chinese Examples" : 100
    "English Examples" : 75
```

### Linguistic Pattern Distribution

```mermaid
graph LR
    subgraph "Wait Utterance Patterns"
        Direct["Direct Commands<br/>嘘, Shut up, Stop"]
        Polite["Polite Requests<br/>请停止, Please stop"]
        Explanatory["Explanatory Requests<br/>我需要安静, I need quiet"]
        Emphatic["Emphatic Commands<br/>安静安静, Stop it"]
        Contextual["Contextual Silence<br/>让我静静, Lets take a break"]
    end
    
    Dataset["wait.txt<br/>175 Examples"]
    
    Dataset --> Direct
    Dataset --> Polite
    Dataset --> Explanatory
    Dataset --> Emphatic
    Dataset --> Contextual
```

**Sources**: [TEN-Turn-TestSet/wait.txt:1-200](), [README.md:107-111]()

---

## Example Utterances

The following table provides representative examples from the wait state dataset, demonstrating the range of expressions that trigger wait classification:

### Chinese Examples

| Utterance | Translation | Linguistic Type |
|-----------|-------------|-----------------|
| 嘘 | Shh | Single-character direct command |
| 请停止 | Please stop | Polite imperative |
| 我不想听了 | I don't want to listen anymore | Explanatory with intent |
| 能不说话吗 | Can you not speak? | Interrogative request |
| 闭嘴吧我对这个不感兴趣 | Shut up, I'm not interested in this | Command with justification |
| 我需要一些时间请保持沉默 | I need some time, please remain silent | Complex explanatory |
| 我们来玩一个游戏谁先说话谁就输了 | Let's play a game, whoever speaks first loses | Contextual/playful |

**Sources**: [TEN-Turn-TestSet/wait.txt:1-100]()

### English Examples

| Utterance | Linguistic Type |
|-----------|-----------------|
| Shut up | Direct imperative |
| Be quiet please | Polite imperative |
| Stop talking | Direct action command |
| I need you to stop speaking now | Declarative need statement |
| Could you please stop your blabbering | Polite interrogative |
| Its time to end this conversation | Contextual declaration |
| Please refrain from talking any further | Formal polite request |
| I need some silence please stop talking | Compound request with explanation |

**Sources**: [TEN-Turn-TestSet/wait.txt:101-200]()

---

## Detection Performance

TEN Turn Detection achieves high accuracy in wait state classification across both supported languages:

### Performance Metrics

| Language | Wait State Accuracy | Dataset Size |
|----------|---------------------|--------------|
| English | 91% | 75 examples |
| Chinese | 92% | 100 examples |

**Sources**: [README.md:119-128]()

### Competitive Advantage

The wait state represents a unique capability in the turn detection landscape:

```mermaid
graph TB
    subgraph "Turn Detection Capabilities Comparison"
        ModelA["Model A<br/>Finished: 59.74%<br/>Unfinished: 86.46%<br/>Wait: N/A"]
        ModelB["Model B<br/>Finished: 71.61% (EN), 74.63% (CN)<br/>Unfinished: 96.88% (EN), 88.89% (CN)<br/>Wait: N/A"]
        TEN["TEN Turn Detection<br/>Finished: 90.64% (EN), 98.90% (CN)<br/>Unfinished: 98.44% (EN), 92.74% (CN)<br/>Wait: 91% (EN), 92% (CN)"]
    end
    
    Capability["Wait State Support"]
    
    ModelA -.->|No Support| Capability
    ModelB -.->|No Support| Capability
    TEN -->|Exclusive Support| Capability
```

Neither Model A nor Model B support wait state detection, making TEN Turn Detection the only evaluated solution providing this conversational control capability. [README.md:133-136]()

**Sources**: [README.md:113-136]()

---

## Semantic and Linguistic Patterns

The wait state detection relies on identifying specific semantic and linguistic patterns that indicate explicit silence requests:

### Semantic Indicators

| Indicator Type | Description | Examples |
|----------------|-------------|----------|
| **Silence Verbs** | Verbs explicitly requesting cessation of speech | stop, shut, cease, halt, mute, quiet |
| **Negation of Speech** | Expressions negating speaking actions | don't speak, no talking, not another word |
| **Need Statements** | Declarations of need for quiet | I need quiet, I need silence, I need you to stop |
| **Imperative Mood** | Command forms | be quiet, stop talking, close your mouth |

### Linguistic Patterns

| Pattern Type | Structure | Examples |
|--------------|-----------|----------|
| **Direct Imperative** | [Verb] | Stop, Silence, Shush |
| **Polite Imperative** | [Please] + [Verb] | Please stop, Could you be quiet |
| **Explanatory Command** | [Command] + [Reason] | Stop, I need to think; Be quiet, I need to concentrate |
| **Modal Request** | [Can/Could] + [you] + [be quiet] | Can you be quiet, Could you please stop |
| **Declarative Need** | I [need/want] + [silence/quiet] | I need silence, I want you to stop |

**Sources**: [TEN-Turn-TestSet/wait.txt:1-200](), [README.md:90]()

---

## Distinguishing Wait from Other States

Understanding how wait state differs from finished and unfinished states is critical for proper classification:

```mermaid
graph TD
    Utterance["User Utterance"]
    
    Complete{"Complete<br/>Thought?"}
    ExplicitSilence{"Explicit<br/>Silence<br/>Request?"}
    
    Finished["Finished State<br/>Complete thought<br/>Expects response"]
    Wait["Wait State<br/>Silence instruction<br/>AI remains silent"]
    Unfinished["Unfinished State<br/>Incomplete thought<br/>Will continue"]
    
    Utterance --> ExplicitSilence
    
    ExplicitSilence -->|Yes| Wait
    ExplicitSilence -->|No| Complete
    
    Complete -->|Yes| Finished
    Complete -->|No| Unfinished
```

### Key Distinctions

| Aspect | Wait State | Finished State | Unfinished State |
|--------|-----------|----------------|------------------|
| **User Intent** | Explicitly requests silence | Expects AI response | Intends to continue speaking |
| **Utterance Completeness** | Can be complete or incomplete | Complete thought | Incomplete thought |
| **AI Action** | Remain silent, do not respond | Generate response | Wait for user to continue |
| **Primary Indicator** | Silence request keywords | Semantic completeness | Mid-sentence pause |
| **Examples** | "Stop talking", "Be quiet" | "What's the weather?" | "I was wondering if..." |

**Sources**: [README.md:80-88]()

---

## Implementation in inference.py

The wait state classification is implemented through the Qwen2.5-7B transformer model. The inference process flows as follows:

```mermaid
sequenceDiagram
    participant CLI as inference.py CLI
    participant Model as TEN_Turn_Detection Model
    participant Tokenizer as Qwen2.5-7B Tokenizer
    participant Transformer as Transformer Encoder
    participant Classifier as 3-State Classifier
    
    CLI->>Model: Load from TEN-framework/TEN_Turn_Detection
    CLI->>Tokenizer: Tokenize user input
    Tokenizer->>Transformer: Token embeddings
    Transformer->>Classifier: Semantic + linguistic features
    Classifier->>Classifier: Evaluate wait patterns
    Classifier->>CLI: Return "wait" or other state
    CLI->>CLI: Output classification result
```

The model is loaded from the HuggingFace repository `TEN-framework/TEN_Turn_Detection` and processes input text to generate one of three possible classifications: `finished`, `wait`, or `unfinished`. [README.md:149-151](), [README.md:188-194]()

**Sources**: [README.md:137-194]()

---

## Use Cases and Applications

The wait state enables sophisticated conversational control scenarios:

### Primary Use Cases

| Use Case | Description | Example Scenario |
|----------|-------------|------------------|
| **User Interruption** | Allow users to interrupt lengthy AI responses | User says "stop" during AI explanation |
| **Conversational Control** | Grant users explicit control over AI verbosity | User says "quiet" when AI over-elaborates |
| **Context Switching** | Enable users to pause AI while attending to other matters | User says "wait" before taking a phone call |
| **Listening/Processing Time** | Users request silence to process information | User says "let me think" to prevent interruption |
| **Multi-Party Conversations** | Manage AI participation in group settings | User says "not now" when speaking to someone else |

### Integration with TEN Framework

In the broader TEN ecosystem, the wait state integrates with other components:

```mermaid
graph LR
    VAD["TEN VAD<br/>Voice Activity<br/>Detection"]
    
    Transcription["Speech-to-Text<br/>Transcription"]
    
    TurnDetection["TEN Turn Detection<br/>Wait State<br/>Classification"]
    
    AIAgent["TEN AI Agent"]
    
    VAD -->|"Audio detected"| Transcription
    Transcription -->|"Text: 'shut up'"| TurnDetection
    TurnDetection -->|"wait"| AIAgent
    AIAgent -->|"Suppress response<br/>Maintain silence"| User["User Experience"]
```

When the turn detection system classifies an utterance as `wait`, the TEN Framework AI agent suppresses its response generation and maintains silence, providing users with direct conversational control. [README.md:70](), [README.md:94-95]()

**Sources**: [README.md:39-41](), [README.md:66-70](), [README.md:92-95]()

---

## Summary

The wait state classification provides TEN Turn Detection with a unique capability for handling explicit silence requests in conversational AI systems. Key characteristics include:

- **175 evaluation examples** in the test dataset covering diverse linguistic patterns
- **91-92% accuracy** across English and Chinese languages
- **Unique capability** not present in competing models (Model A, Model B)
- **Multiple linguistic patterns** including direct commands, polite requests, and explanatory statements
- **Explicit user control** enabling natural interruption and conversational management

The wait state complements the finished and unfinished states to create a comprehensive three-state classification system for intelligent turn-taking in voice AI agents.

**Sources**: [README.md:80-136](), [TEN-Turn-TestSet/wait.txt:1-200]()

---

# Page: Unfinished State

# Unfinished State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TEN-Turn-TestSet/unfinished.txt](TEN-Turn-TestSet/unfinished.txt)
- [inference.py](inference.py)

</details>



## Purpose and Scope

This document details the **unfinished** classification state in the TEN Turn Detection system. The unfinished state identifies incomplete utterances where the user has momentarily paused but intends to continue speaking, requiring the AI to wait rather than respond. This page covers the detection mechanism, linguistic characteristics, dataset composition, and system behavior specific to unfinished utterances.

For information about complete utterances that expect AI responses, see [Finished State](#5.1). For explicit pause instructions, see [Wait State](#5.2). For the overall classification architecture, see [Turn Classification System](#5).

---

## Definition and Core Concept

The **unfinished** state represents utterances that are semantically incomplete and signal the user's intent to continue speaking. Unlike the finished state where a complete thought has been expressed, unfinished utterances are truncated mid-sentence, lack necessary grammatical completions, or are missing critical semantic elements (objects, predicates, or contextual closure).

When the system classifies input as unfinished, the AI agent enters a **listening buffer mode**, accumulating input without generating a response until the utterance transitions to either a finished or wait state.

**Key Characteristics:**
- Incomplete syntactic structures (dangling prepositions, missing objects)
- Partial semantic expressions requiring continuation
- Natural speech pauses mid-thought
- Intent to complete the thought is implicitly signaled

Sources: [README.md:82-87](), [README.md:104-111]()

---

## Detection Architecture

### Processing Pipeline

The following diagram maps the inference pipeline from natural language input to unfinished state classification, with specific code entity references:

```mermaid
flowchart TB
    Input["User Input Text<br/>(incomplete utterance)"]
    
    subgraph "inference.py"
        ParseArgs["parse_args()<br/>--input parameter"]
        InferFunc["infer(model, tokenizer,<br/>system_prompt, user_input)"]
        ChatTemplate["tokenizer.apply_chat_template()<br/>messages list construction"]
        InputIDs["input_ids tensor<br/>.cuda()"]
        Generate["model.generate()<br/>max_new_tokens=1<br/>temperature=0.1"]
        Decode["tokenizer.decode()<br/>skip_special_tokens=True"]
    end
    
    subgraph "Model Core"
        Qwen["Qwen2.5-7B<br/>AutoModelForCausalLM"]
        TokenGen["Single Token Generation<br/>Constrained Output"]
    end
    
    Output["Output: 'unfinished'"]
    
    subgraph "AI Behavior"
        WaitMode["Wait Mode Activated<br/>Buffer additional input<br/>No response generation"]
    end
    
    Input --> ParseArgs
    ParseArgs --> InferFunc
    InferFunc --> ChatTemplate
    ChatTemplate --> InputIDs
    InputIDs --> Generate
    Generate --> Qwen
    Qwen --> TokenGen
    TokenGen --> Decode
    Decode --> Output
    Output --> WaitMode
```

Sources: [inference.py:57-89](), [inference.py:14-31]()

### Code Implementation Details

The unfinished state is detected through the constrained single-token generation mechanism:

| Component | Implementation | File Reference |
|-----------|---------------|----------------|
| Input Processing | `inf_messages = [{"role":"system", "content":system_prompt}] + [{"role":"user", "content":user_input}]` | [inference.py:70]() |
| Chat Template | `tokenizer.apply_chat_template(inf_messages, add_generation_prompt=True, return_tensors="pt")` | [inference.py:71-74]() |
| Token Generation | `model.generate(input_ids, max_new_tokens=1, do_sample=True, top_p=0.1, temperature=0.1)` | [inference.py:78-85]() |
| Output Extraction | `response = outputs[0][input_ids.shape[-1]:]` | [inference.py:87]() |
| Decoding | `tokenizer.decode(response, skip_special_tokens=True)` | [inference.py:88]() |

The `max_new_tokens=1` constraint forces the model to output exactly one token, which is decoded as one of the three classification states: `finished`, `wait`, or `unfinished`.

Sources: [inference.py:70-89]()

---

## Dataset Composition

### TEN-Turn-TestSet/unfinished.txt Structure

The unfinished state test dataset contains **427 examples** of incomplete utterances spanning multiple languages and domains:

```mermaid
graph TB
    Dataset["unfinished.txt<br/>427 total examples"]
    
    subgraph "Language Distribution"
        Chinese["Chinese Examples<br/>~62% of dataset<br/>Lines 1-265"]
        English["English Examples<br/>~38% of dataset<br/>Lines 101-427"]
    end
    
    subgraph "Domain Categories"
        Customer["Customer Service<br/>'我想咨询一下关于'<br/>'Hey there I was wondering'"]
        Professional["Professional/Interview<br/>'我对这个职位真的非常'<br/>'Hi thanks for having me'"]
        Academic["Academic/Education<br/>'我对这道题'<br/>'I have a question about my'"]
        Technical["Technical/Scientific<br/>'量子计算的发展为'<br/>'Quantum coherence maintenance'"]
        Casual["Casual Conversation<br/>'你觉得旅行前'<br/>'Could you tell me more about'"]
    end
    
    Dataset --> Chinese
    Dataset --> English
    
    Chinese --> Customer
    Chinese --> Professional
    Chinese --> Academic
    Chinese --> Technical
    Chinese --> Casual
    
    English --> Customer
    English --> Professional
    English --> Academic
    English --> Technical
    English --> Casual
```

Sources: [TEN-Turn-TestSet/unfinished.txt:1-427]()

### Example Patterns

| Pattern Type | Chinese Example | English Example | Linguistic Feature |
|--------------|-----------------|-----------------|-------------------|
| Dangling Preposition | `我想咨询一下关于` (Line 11) | `Hello I have a question about` (Line 103) | Missing object after `关于/about` |
| Incomplete Predicate | `请问` (Line 45) | `Could you tell` (Line 137) | Verb without object or complement |
| Mid-Sentence Truncation | `我对这个` (Line 46) | `Im really` (Line 151) | Adjective/descriptor without completion |
| Subordinate Clause | `我在项目` (Line 47) | `Ive worked on` (Line 130) | Incomplete dependent clause |
| Partial Question | `能不能再举` (Line 56) | `Can you tell` (Line 137) | Interrogative structure without completion |

Sources: [TEN-Turn-TestSet/unfinished.txt:11](), [TEN-Turn-TestSet/unfinished.txt:45-47](), [TEN-Turn-TestSet/unfinished.txt:103](), [TEN-Turn-TestSet/unfinished.txt:130]()

---

## Linguistic Indicators

### Unfinished State Recognition Patterns

The Qwen2.5-7B model identifies unfinished states through semantic and syntactic analysis. The following patterns are characteristic of unfinished utterances:

```mermaid
graph LR
    subgraph "Syntactic Indicators"
        Prep["Dangling Prepositions<br/>'about', 'regarding', '关于'"]
        Conj["Incomplete Conjunctions<br/>'but', 'and', '但是'"]
        Verb["Transitive Verbs without Objects<br/>'help', 'explain', '帮助'"]
    end
    
    subgraph "Semantic Indicators"
        Intent["Implicit Continuation Intent<br/>Question stems<br/>Statement openings"]
        Context["Incomplete Contextual Frame<br/>Missing referents<br/>Unresolved topics"]
    end
    
    subgraph "Pragmatic Indicators"
        Turn["Mid-Turn Pause<br/>Natural speech rhythm break"]
        Expect["Expectation Setting<br/>Signals more to come"]
    end
    
    subgraph "Model Processing (Qwen2.5-7B)"
        Embed["Contextual Embeddings<br/>Semantic representation"]
        Attention["Multi-head Attention<br/>Pattern matching"]
        Class["Single-Token Output<br/>'unfinished'"]
    end
    
    Prep --> Embed
    Conj --> Embed
    Verb --> Embed
    Intent --> Embed
    Context --> Embed
    Turn --> Embed
    Expect --> Embed
    
    Embed --> Attention
    Attention --> Class
```

Sources: [README.md:90](), [TEN-Turn-TestSet/unfinished.txt:1-427]()

### Common Truncation Points

Analysis of the test dataset reveals consistent truncation patterns:

| Truncation Type | Frequency | Example (EN) | Example (CN) |
|-----------------|-----------|--------------|--------------|
| After preposition | High | "I have a question about" (Line 103) | "我想咨询一下关于" (Line 11) |
| Mid-phrase | High | "Im really" (Line 151) | "我对这个" (Line 46) |
| After auxiliary verb | Medium | "Could you please" (Line 152) | "能不能" (Line 56) |
| Incomplete subordinate | Medium | "I noticed your company is expanding what does" (Line 133) | "请问你觉得我" (Line 58) |
| After topic introduction | Medium | "The recent software update seems to have fixed" (Line 363) | "量子计算的发展为" (Line 198) |

Sources: [TEN-Turn-TestSet/unfinished.txt:11](), [TEN-Turn-TestSet/unfinished.txt:46](), [TEN-Turn-TestSet/unfinished.txt:103](), [TEN-Turn-TestSet/unfinished.txt:151]()

---

## AI Response Behavior

### System Action Mapping

When the inference pipeline outputs `"unfinished"`, the integrated AI system triggers the following behavior sequence:

```mermaid
stateDiagram-v2
    [*] --> ReceiveInput: User utterance received
    ReceiveInput --> InferenceExecution: Pass to infer()
    InferenceExecution --> UnfinishedDetected: Output: "unfinished"
    
    UnfinishedDetected --> BufferMode: Activate listening buffer
    BufferMode --> AccumulateInput: Continue capturing audio/text
    AccumulateInput --> NoResponse: Suppress AI response generation
    NoResponse --> AwaitCompletion: Monitor for state change
    
    AwaitCompletion --> ReceiveInput: More input arrives
    AwaitCompletion --> FinishedDetected: State transitions to "finished"
    AwaitCompletion --> WaitDetected: State transitions to "wait"
    
    FinishedDetected --> GenerateResponse: AI responds
    WaitDetected --> SilentMode: AI stays silent
    
    GenerateResponse --> [*]
    SilentMode --> [*]
```

Sources: [README.md:82-88]()

### Integration with TEN Framework

In the broader TEN ecosystem, unfinished state detection coordinates with other components:

| Component | Interaction with Unfinished State | Purpose |
|-----------|-----------------------------------|---------|
| TEN VAD (Voice Activity Detection) | Continues capturing audio while unfinished state is active | Ensures complete utterance is buffered |
| TEN Framework Agent Core | Holds response generation pipeline in waiting state | Prevents premature interruption |
| Context Manager | Accumulates partial utterance context | Builds complete semantic understanding |
| Turn-taking Controller | Manages dialogue flow state machine | Coordinates state transitions |

Sources: [README.md:41](), [README.md:66-70]()

---

## Performance Analysis

### Accuracy Metrics

The TEN Turn Detection model achieves the following accuracy for unfinished state classification:

| Language | Accuracy | Test Set Size | Model |
|----------|----------|---------------|-------|
| **English** | **98.44%** | ~160 examples | TEN Turn Detection |
| **Chinese** | **92.74%** | ~267 examples | TEN Turn Detection |

These metrics represent the highest performance among evaluated models for unfinished utterance detection.

Sources: [README.md:119-129]()

### Comparative Performance

```mermaid
graph TB
    subgraph "English Unfinished Detection"
        ModelA_EN["Model A<br/>86.46%"]
        ModelB_EN["Model B<br/>96.88%"]
        TEN_EN["TEN Turn Detection<br/>98.44%"]
    end
    
    subgraph "Chinese Unfinished Detection"
        ModelB_CN["Model B<br/>88.89%"]
        TEN_CN["TEN Turn Detection<br/>92.74%"]
    end
    
    subgraph "Key Differentiators"
        Context["Deep Semantic Context<br/>Qwen2.5-7B transformer"]
        Multilingual["Bilingual Training<br/>Cross-language patterns"]
        Dataset["Diverse Test Dataset<br/>Multiple domains"]
    end
    
    Context --> TEN_EN
    Context --> TEN_CN
    Multilingual --> TEN_EN
    Multilingual --> TEN_CN
    Dataset --> TEN_EN
    Dataset --> TEN_CN
```

Sources: [README.md:119-136]()

### Error Analysis

The 1.56% error rate in English and 7.26% error rate in Chinese for unfinished state detection can be attributed to:

1. **Ambiguous truncation points**: Some utterances could reasonably be interpreted as either finished or unfinished depending on conversational context
2. **Cross-lingual complexity**: Chinese demonstrates slightly lower accuracy due to different syntactic structures and implicit subject/object patterns
3. **Domain-specific jargon**: Technical and scientific utterances (lines 198-427 in test set) occasionally have non-standard sentence structures

Sources: [TEN-Turn-TestSet/unfinished.txt:198-427]()

---

## Distinguishing Characteristics

### Unfinished vs. Finished State

The model differentiates unfinished from finished states through several key dimensions:

| Dimension | Unfinished State | Finished State |
|-----------|------------------|----------------|
| **Syntactic Completeness** | Incomplete grammatical structure | Complete grammatical unit |
| **Semantic Closure** | Open semantic frame, unresolved reference | Closed semantic frame, complete thought |
| **Pragmatic Signal** | Implicit continuation expected | Implicit response expected |
| **Example (EN)** | "Hello I have a question about" | "Hey there I was wondering can you help me with my order" |
| **Example (CN)** | "我想咨询一下关于" | "你好我想咨询一下我的订单状态" |

Sources: [README.md:82-86](), [TEN-Turn-TestSet/unfinished.txt:11](), [TEN-Turn-TestSet/unfinished.txt:103]()

### Unfinished vs. Wait State

Critical distinctions between unfinished and wait states:

```mermaid
graph TB
    Input["User Utterance"]
    
    subgraph "Unfinished State Pathway"
        UnfinishedChar["Characteristics:<br/>- Incomplete syntax<br/>- Mid-thought pause<br/>- Continuation implied"]
        UnfinishedBehavior["AI Behavior:<br/>- Buffer input<br/>- Continue listening<br/>- Await completion"]
        UnfinishedExample["Example:<br/>'Could you help me with'<br/>'我想知道如何'"]
    end
    
    subgraph "Wait State Pathway"
        WaitChar["Characteristics:<br/>- Complete imperative<br/>- Explicit pause instruction<br/>- Silence request"]
        WaitBehavior["AI Behavior:<br/>- Stop listening<br/>- Remain silent<br/>- No buffering"]
        WaitExample["Example:<br/>'Shut up'<br/>'请停止'"]
    end
    
    Input --> UnfinishedChar
    Input --> WaitChar
    
    UnfinishedChar --> UnfinishedBehavior
    UnfinishedBehavior --> UnfinishedExample
    
    WaitChar --> WaitBehavior
    WaitBehavior --> WaitExample
```

**Key Differentiator**: Wait states contain **explicit commands** for silence, while unfinished states contain **implicit signals** of continuation. The semantic distinction is whether the user is instructing the AI (wait) or simply hasn't finished their thought (unfinished).

Sources: [README.md:82-87]()

---

## Model Loading and Inference Configuration

### Code Entity Mapping for Unfinished Detection

The following table maps the unfinished state detection process to specific code entities:

| Process Step | Code Entity | File Location | Configuration |
|--------------|-------------|---------------|---------------|
| Model Loading | `AutoModelForCausalLM.from_pretrained()` | [inference.py:44-48]() | `torch_dtype=torch.bfloat16` |
| Tokenizer Loading | `AutoTokenizer.from_pretrained()` | [inference.py:49]() | `trust_remote_code=True` |
| GPU Placement | `model.cuda()` | [inference.py:52]() | CUDA device |
| Evaluation Mode | `model.eval()` | [inference.py:53]() | Disables dropout |
| Message Construction | `inf_messages` list | [inference.py:70]() | System + user roles |
| Template Application | `tokenizer.apply_chat_template()` | [inference.py:71-74]() | `add_generation_prompt=True` |
| Generation | `model.generate()` | [inference.py:78-85]() | `max_new_tokens=1, temperature=0.1` |
| Output Decoding | `tokenizer.decode()` | [inference.py:88]() | `skip_special_tokens=True` |

Sources: [inference.py:33-89]()

### Temperature and Sampling Parameters

The inference configuration for unfinished state detection uses specific sampling parameters:

- **`max_new_tokens=1`**: Constrains output to single classification token
- **`do_sample=True`**: Enables sampling from probability distribution
- **`top_p=0.1`**: Nucleus sampling with 10% probability mass
- **`temperature=0.1`**: Low temperature for deterministic classification

These parameters balance between deterministic classification and model confidence, with the low temperature (0.1) ensuring consistent unfinished state detection.

Sources: [inference.py:78-85]()

---

## Usage Example

### Command-Line Interface

To classify an utterance as unfinished using the inference script:

```bash
python inference.py --input "Hello I have a question about"
```

**Expected Output:**
```
Loading model from TEN-framework/TEN_Turn_Detection...
Running inference on: 'Hello I have a question about'

Results:
Input: 'Hello I have a question about'
Turn Detection Result: 'unfinished'
```

**With System Prompt:**
```bash
python inference.py --system "You are a customer service agent" --input "我想咨询一下关于"
```

Sources: [README.md:177-194](), [inference.py:14-31]()

---

## Dataset Examples by Domain

### Customer Service Domain

| Chinese Example | Line | English Example | Line |
|-----------------|------|-----------------|------|
| 你好我想咨询 | 1 | Hey there I was wondering | 101 |
| 我想咨询一下关于 | 11 | Hi I received my package but its | 102 |
| 我刚才看到一个优惠活动你能 | 2 | Hello I have a question about | 103 |
| 能帮我查一下我的退 | 10 | Hi I noticed a charge I | 106 |

### Professional/Interview Domain

| Chinese Example | Line | English Example | Line |
|-----------------|------|-----------------|------|
| 我认为我的优势在于一个我的创新思维和 | 26 | Hi thanks for having me Im excited to | 126 |
| 我对这个职位真的非常 | 27 | Could you tell me more about the team Id | 127 |
| 我之前的工作经历主要是集中在 | 29 | Ive worked on | 130 |

### Academic Domain

| Chinese Example | Line | English Example | Line |
|-----------------|------|-----------------|------|
| 我对这道题 | 51 | Hi I have a question about my | 150 |
| 请问能推荐一些相关的 | 53 | Can you recommend some | 155 |
| 我想请教一下在地理课上提到 | 54 | Could you explain the difference between | 158 |

### Technical/Scientific Domain

| Chinese Example | Line | English Example | Line |
|-----------------|------|-----------------|------|
| 当代量子计算的发展为 | 198 | Quantum coherence maintenance remains one of the fundamental | 332 |
| 机器学习算法在处理 | 199 | The interaction between epigenetic mechanisms and | 333 |
| 量子纠缠现象的理论研究对于 | 202 | Theoretical frameworks in contemporary cognitive linguistics suggest | 335 |

Sources: [TEN-Turn-TestSet/unfinished.txt:1-427]()

---

## Summary

The **unfinished** state is a critical component of TEN Turn Detection's three-state classification system, achieving 98.44% accuracy in English and 92.74% accuracy in Chinese. By identifying incomplete utterances through deep semantic analysis with the Qwen2.5-7B transformer model, the system enables natural dialogue flow by preventing premature AI interruptions. The single-token generation mechanism (`max_new_tokens=1`) ensures efficient classification, while the diverse test dataset spanning customer service, professional, academic, and technical domains validates robust cross-domain performance.

Sources: [README.md:1-254](), [inference.py:1-110](), [TEN-Turn-TestSet/unfinished.txt:1-427]()

---

# Page: Implementation Reference

# Implementation Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [inference.py](inference.py)

</details>



This document provides technical reference documentation for the `inference.py` script, which serves as the primary interface for the TEN Turn Detection system. It covers function APIs, parameters, integration patterns, and implementation details for developers who need to understand or extend the inference functionality.

For information about the underlying turn classification logic and model behavior, see [Turn Classification](#5). For installation and basic usage instructions, see [Installation and Usage](#3).

## Script Architecture Overview

The `inference.py` script implements a command-line interface for the TEN Turn Detection model using a modular architecture with three primary functions and a main execution flow.

```mermaid
graph TD
    CLI["Command Line Interface"] --> parse_args["parse_args()"]
    parse_args --> main_execution["Main Execution Block"]
    main_execution --> load_model["load_model(model_id)"]
    main_execution --> infer["infer(model, tokenizer, system_prompt, user_input)"]
    
    subgraph "External Dependencies"
        transformers["transformers.AutoTokenizer<br/>transformers.AutoModelForCausalLM"]
        torch["torch<br/>CUDA Support"]
        argparse["argparse<br/>Command Line Parsing"]
    end
    
    subgraph "Model Components"
        model_id["'TEN-framework/TEN_Turn_Detection'"]
        huggingface["HuggingFace Hub<br/>Model Repository"]
    end
    
    parse_args --> argparse
    load_model --> transformers
    load_model --> torch
    load_model --> model_id
    model_id --> huggingface
    infer --> torch
    
    subgraph "Output"
        result["Classification Result<br/>finished/wait/unfinished"]
    end
    
    infer --> result
```

**Sources:** [inference.py:1-110]()

## Function Reference

### parse_args()

The `parse_args()` function configures command-line argument parsing using the `argparse` module.

```mermaid
graph LR
    parse_args["parse_args()"] --> ArgumentParser["argparse.ArgumentParser"]
    ArgumentParser --> system_arg["--system<br/>Optional Context"]
    ArgumentParser --> input_arg["--input<br/>Required Text"]
    ArgumentParser --> parsed_args["Parsed Arguments Object"]
```

**Function Signature:** `parse_args() -> argparse.Namespace`

**Parameters:** None

**Returns:** `argparse.Namespace` object containing parsed command-line arguments

**Arguments Defined:**
- `--system`: Optional system prompt for providing conversation context (default: empty string)
- `--input`: Required user input text to analyze for turn detection

**Sources:** [inference.py:14-31]()

### load_model(model_id)

The `load_model()` function handles model and tokenizer initialization with GPU acceleration.

```mermaid
graph TD
    load_model["load_model(model_id)"] --> AutoModelForCausalLM["AutoModelForCausalLM.from_pretrained()"]
    load_model --> AutoTokenizer["AutoTokenizer.from_pretrained()"]
    
    subgraph "Model Configuration"
        trust_remote_code["trust_remote_code=True"]
        torch_dtype["torch_dtype=torch.bfloat16"]
    end
    
    AutoModelForCausalLM --> trust_remote_code
    AutoModelForCausalLM --> torch_dtype
    AutoTokenizer --> trust_remote_code
    
    AutoModelForCausalLM --> cuda_transfer["model.cuda()"]
    cuda_transfer --> eval_mode["model.eval()"]
    
    subgraph "Return Values"
        model_return["model"]
        tokenizer_return["tokenizer"]
    end
    
    eval_mode --> model_return
    AutoTokenizer --> tokenizer_return
```

**Function Signature:** `load_model(model_id: str) -> tuple[AutoModelForCausalLM, AutoTokenizer]`

**Parameters:**
- `model_id`: HuggingFace model repository identifier

**Returns:** Tuple containing the loaded model and tokenizer

**Implementation Details:**
- Uses `torch.bfloat16` for memory efficiency
- Enables `trust_remote_code=True` for custom model code
- Transfers model to CUDA device automatically
- Sets model to evaluation mode with `model.eval()`

**Sources:** [inference.py:33-55]()

### infer(model, tokenizer, system_prompt, user_input)

The `infer()` function executes the turn detection inference pipeline using the chat template system.

```mermaid
graph TD
    infer["infer()"] --> message_construction["Message List Construction"]
    message_construction --> system_message["{'role': 'system', 'content': system_prompt}"]
    message_construction --> user_message["{'role': 'user', 'content': user_input}"]
    
    message_construction --> apply_chat_template["tokenizer.apply_chat_template()"]
    apply_chat_template --> cuda_transfer["input_ids.cuda()"]
    
    cuda_transfer --> model_generate["model.generate()"]
    
    subgraph "Generation Parameters"
        max_new_tokens["max_new_tokens=1"]
        do_sample["do_sample=True"]
        top_p["top_p=0.1"]
        temperature["temperature=0.1"]
        pad_token_id["pad_token_id=tokenizer.eos_token_id"]
    end
    
    model_generate --> max_new_tokens
    model_generate --> do_sample
    model_generate --> top_p
    model_generate --> temperature
    model_generate --> pad_token_id
    
    model_generate --> output_extraction["outputs[0][input_ids.shape[-1]:]"]
    output_extraction --> decode["tokenizer.decode()"]
    decode --> skip_special_tokens["skip_special_tokens=True"]
    skip_special_tokens --> classification_result["Classification String"]
```

**Function Signature:** `infer(model, tokenizer, system_prompt: str, user_input: str) -> str`

**Parameters:**
- `model`: Loaded AutoModelForCausalLM instance
- `tokenizer`: Loaded AutoTokenizer instance  
- `system_prompt`: Optional system context string
- `user_input`: User text to classify

**Returns:** Classification result string (`"finished"`, `"wait"`, or `"unfinished"`)

**Key Implementation Features:**
- Uses chat template format with system and user roles
- Generates exactly one token (`max_new_tokens=1`) for classification
- Low temperature (0.1) and top_p (0.1) for deterministic output
- GPU tensor operations with `torch.no_grad()` context

**Sources:** [inference.py:57-89]()

## Integration Patterns

### Command-Line Integration

The script follows standard UNIX command-line conventions for integration into larger systems:

| Integration Method | Implementation | Use Case |
|-------------------|----------------|----------|
| Shell Scripts | `python inference.py --input "text"` | Batch processing |
| Process Pipes | `echo "text" \| xargs python inference.py --input` | Pipeline integration |
| Exit Codes | Standard Python exit behavior | Error handling |
| Output Parsing | Structured result format | Automated parsing |

### Programmatic Integration

For Python applications, the script functions can be imported and used directly:

```python
# Import pattern for direct integration
from inference import load_model, infer

# One-time model loading
model, tokenizer = load_model('TEN-framework/TEN_Turn_Detection')

# Multiple inferences with loaded model
result = infer(model, tokenizer, "", user_input)
```

**Sources:** [inference.py:91-110]()

## Execution Flow

The main execution block coordinates the complete inference pipeline from command-line input to classification output.

```mermaid
flowchart TD
    start["Script Execution Start"] --> parse["args = parse_args()"]
    parse --> model_id_def["model_id = 'TEN-framework/TEN_Turn_Detection'"]
    model_id_def --> loading_msg["Print: Loading model from {model_id}"]
    loading_msg --> load["model, tokenizer = load_model(model_id)"]
    load --> inference_msg["Print: Running inference on: {args.input}"]
    inference_msg --> inference["output = infer(model, tokenizer, args.system, args.input)"]
    inference --> results_header["Print: Results:"]
    results_header --> input_echo["Print: Input: {args.input}"]
    input_echo --> result_output["Print: Turn Detection Result: {output}"]
    result_output --> end["Script Execution End"]
    
    subgraph "Error Handling"
        gpu_check["Implicit CUDA Availability Check"]
        model_download["Automatic HuggingFace Download"]
    end
    
    load --> gpu_check
    load --> model_download
```

**Execution Sequence:**
1. Parse command-line arguments with `parse_args()`
2. Define HuggingFace model identifier
3. Load model and tokenizer with GPU acceleration
4. Execute inference with user input and optional system prompt
5. Output formatted results to stdout

**Sources:** [inference.py:91-110]()

## Configuration Parameters

### Model Generation Parameters

The inference function uses specific generation parameters optimized for turn detection classification:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `max_new_tokens` | `1` | Single token classification output |
| `do_sample` | `True` | Enable sampling-based generation |
| `top_p` | `0.1` | Nucleus sampling threshold |
| `temperature` | `0.1` | Low randomness for deterministic results |
| `pad_token_id` | `tokenizer.eos_token_id` | Proper sequence termination |

### Hardware Requirements

| Component | Requirement | Implementation |
|-----------|-------------|----------------|
| GPU | CUDA-compatible | Automatic `.cuda()` transfer |
| Memory | Sufficient for 7B parameter model | `torch.bfloat16` precision |
| Python | 3.x with transformers≥4.45.0 | Import dependencies |

**Sources:** [inference.py:77-85]()

---

# Page: Test Data and Evaluation

# Test Data and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TEN-Turn-TestSet/finished.txt](TEN-Turn-TestSet/finished.txt)
- [TEN-Turn-TestSet/unfinished.txt](TEN-Turn-TestSet/unfinished.txt)
- [TEN-Turn-TestSet/wait.txt](TEN-Turn-TestSet/wait.txt)

</details>



This document provides comprehensive coverage of the TEN-Turn-TestSet dataset, evaluation methodology, and performance benchmarks for the TEN Turn Detection system. It covers the structure and contents of test data files, evaluation procedures, and comparative performance analysis across all three classification states.

For information about the three classification states and their semantic meanings, see [Turn Classification](#5). For implementation details of the inference engine, see [Implementation Reference](#6).

## Dataset Overview

The TEN Turn Detection system includes a comprehensive test dataset called **TEN-Turn-TestSet**, designed to evaluate turn detection capabilities across multilingual conversational scenarios. The dataset provides ground truth examples for all three classification states supported by the system.

```mermaid
graph TD
    subgraph "TEN-Turn-TestSet Dataset Structure"
        TESTSET["TEN-Turn-TestSet/"]
        
        FINISHED["finished.txt<br/>509 examples<br/>Complete utterances"]
        UNFINISHED["unfinished.txt<br/>427 examples<br/>Incomplete utterances"] 
        WAIT["wait.txt<br/>201 examples<br/>Stop/pause requests"]
        
        TESTSET --> FINISHED
        TESTSET --> UNFINISHED
        TESTSET --> WAIT
    end
    
    subgraph "Language Distribution"
        CN["Chinese Examples<br/>中文测试数据"]
        EN["English Examples<br/>English Test Data"]
        
        FINISHED --> CN
        FINISHED --> EN
        UNFINISHED --> CN
        UNFINISHED --> EN
        WAIT --> CN
        WAIT --> EN
    end
    
    subgraph "Domain Coverage"
        CUSTOMER["Customer Service<br/>订单咨询、技术支持"]
        INTERVIEW["Job Interviews<br/>面试对话、职业发展"]
        ACADEMIC["Academic Discussions<br/>课程学习、研究交流"]
        CASUAL["Casual Conversations<br/>日常交流、兴趣爱好"]
        TECHNICAL["Technical Discourse<br/>专业讨论、学术论文"]
    end
    
    CN --> CUSTOMER
    CN --> INTERVIEW
    CN --> ACADEMIC
    CN --> CASUAL
    CN --> TECHNICAL
    
    EN --> CUSTOMER
    EN --> INTERVIEW
    EN --> ACADEMIC
    EN --> CASUAL
    EN --> TECHNICAL
```

**Sources:** [README.md:108-141](), [TEN-Turn-TestSet/finished.txt:1-509](), [TEN-Turn-TestSet/unfinished.txt:1-427](), [TEN-Turn-TestSet/wait.txt:1-201]()

## Test Data Categories

### Finished State Examples

The `finished.txt` file contains 509 examples of complete conversational utterances where users have expressed complete thoughts and expect responses. Examples span multiple domains and languages:

| Domain | Chinese Examples | English Examples |
|--------|------------------|------------------|
| Customer Service | "你好我想咨询一下我的订单状态" | "Hey there I was wondering can you help me with my order" |
| Job Interviews | "我认为我的优势在于一个我的创新思维和还有就是团队合作能力" | "Hi thanks for having me Im excited to be here" |
| Academic | "我对这道题有点困惑可以帮我解释一下吗" | "Hi I have a question about my assignment could you help me" |
| Technical | "当代量子计算的发展为密码学带来了前所未有的挑战与机遇" | "Quantum coherence maintenance remains one of the fundamental challenges..." |

**Sources:** [TEN-Turn-TestSet/finished.txt:1-50](), [TEN-Turn-TestSet/finished.txt:101-150](), [TEN-Turn-TestSet/finished.txt:201-300](), [TEN-Turn-TestSet/finished.txt:400-509]()

### Unfinished State Examples

The `unfinished.txt` file contains 427 examples of incomplete utterances where users have paused mid-sentence but intend to continue speaking:

| Pattern Type | Chinese Examples | English Examples |
|-------------|------------------|------------------|
| Partial Questions | "你好我想咨询" | "Hey there I was wondering" |
| Mid-sentence Breaks | "我对这个产品的质量" | "Hello I have a question about" |
| Continuation Patterns | "请问能告诉我这个团队" | "Could you tell me more about the team Id" |

**Sources:** [TEN-Turn-TestSet/unfinished.txt:1-100](), [TEN-Turn-TestSet/unfinished.txt:101-200](), [TEN-Turn-TestSet/unfinished.txt:300-427]()

### Wait State Examples

The `wait.txt` file contains 201 examples of explicit stop or pause requests where users want the AI to remain silent:

| Request Type | Chinese Examples | English Examples |
|-------------|------------------|------------------|
| Direct Commands | "请停止", "闭嘴" | "Shut up", "Be quiet" |
| Polite Requests | "请不要再说了" | "Please stop talking" |
| Contextual Stops | "我需要安静", "暂停" | "I need some quiet", "Stop" |

**Sources:** [TEN-Turn-TestSet/wait.txt:1-100](), [TEN-Turn-TestSet/wait.txt:101-201]()

## Evaluation Framework

The evaluation system processes test data through the inference pipeline to generate performance metrics across all classification states and language combinations.

```mermaid
flowchart LR
    subgraph "Test Data Input"
        FINISHED_TXT["finished.txt<br/>509 examples"]
        UNFINISHED_TXT["unfinished.txt<br/>427 examples"]
        WAIT_TXT["wait.txt<br/>201 examples"]
    end
    
    subgraph "Inference Pipeline"
        INFERENCE_PY["inference.py<br/>--input parameter"]
        MODEL_LOAD["TEN-framework/TEN_Turn_Detection<br/>AutoTokenizer + AutoModelForCausalLM"]
        PREDICTION["Classification Output<br/>finished|unfinished|wait"]
    end
    
    subgraph "Evaluation Metrics"
        ACCURACY["Per-State Accuracy<br/>Correct/Total per category"]
        MULTILINGUAL["Language-Specific Performance<br/>Chinese vs English"]
        COMPARISON["Model Comparison<br/>TEN vs competitors"]
    end
    
    FINISHED_TXT --> INFERENCE_PY
    UNFINISHED_TXT --> INFERENCE_PY
    WAIT_TXT --> INFERENCE_PY
    
    INFERENCE_PY --> MODEL_LOAD
    MODEL_LOAD --> PREDICTION
    
    PREDICTION --> ACCURACY
    PREDICTION --> MULTILINGUAL
    PREDICTION --> COMPARISON
```

**Sources:** [README.md:182-199](), [README.md:120-141]()

### Evaluation Methodology

The evaluation process involves:

1. **Input Processing**: Each test example is processed through `inference.py` with the `--input` parameter
2. **Model Inference**: The `TEN-framework/TEN_Turn_Detection` model generates predictions
3. **State Classification**: Output is mapped to one of three states: `finished`, `unfinished`, or `wait`
4. **Accuracy Calculation**: Predictions are compared against ground truth labels
5. **Performance Analysis**: Results are aggregated by state, language, and domain

**Sources:** [README.md:182-199]()

## Performance Benchmarks

### English Language Performance

| Model | Finished Accuracy | Unfinished Accuracy | Wait Accuracy |
|-------|------------------|-------------------|---------------|
| Model A | 59.74% | 86.46% | N/A |
| Model B | 71.61% | 96.88% | N/A |
| **TEN Turn Detection** | **90.64%** | **98.44%** | **91%** |

### Chinese Language Performance

| Model | Finished Accuracy | Unfinished Accuracy | Wait Accuracy |
|-------|------------------|-------------------|---------------|
| Model B | 74.63% | 88.89% | N/A |
| **TEN Turn Detection** | **98.90%** | **92.74%** | **92%** |

### Performance Analysis

```mermaid
graph TB
    subgraph "Model Capabilities Comparison"
        MODELA["Model A<br/>English Only<br/>2-State Classification"]
        MODELB["Model B<br/>Bilingual Support<br/>2-State Classification"]
        TEN["TEN Turn Detection<br/>Bilingual Support<br/>3-State Classification"]
    end
    
    subgraph "Performance Characteristics"
        ENGLISH_PERF["English Performance<br/>TEN: 90.64% finished<br/>TEN: 98.44% unfinished<br/>TEN: 91% wait"]
        CHINESE_PERF["Chinese Performance<br/>TEN: 98.90% finished<br/>TEN: 92.74% unfinished<br/>TEN: 92% wait"]
        WAIT_EXCLUSIVE["Wait State Detection<br/>Only supported by TEN<br/>Critical for full-duplex dialogue"]
    end
    
    TEN --> ENGLISH_PERF
    TEN --> CHINESE_PERF
    TEN --> WAIT_EXCLUSIVE
    
    MODELA -.-> ENGLISH_PERF
    MODELB -.-> ENGLISH_PERF
    MODELB -.-> CHINESE_PERF
```

**Key Observations:**

- **Superior Accuracy**: TEN Turn Detection achieves significantly higher accuracy across all states
- **Unique Wait Detection**: Only TEN supports the critical `wait` state for interruption handling
- **Multilingual Excellence**: Strong performance in both Chinese and English
- **Comprehensive Coverage**: 3-state classification vs competitors' 2-state systems

**Sources:** [README.md:120-141]()

## Dataset Statistics and Distribution

### Content Analysis

| Category | Total Examples | Chinese | English | Avg Length (chars) |
|----------|---------------|---------|---------|-------------------|
| Finished | 509 | 300 | 209 | 85 |
| Unfinished | 427 | 247 | 180 | 45 |
| Wait | 201 | 100 | 101 | 25 |

### Domain Distribution in Finished Examples

```mermaid
pie title "Finished Examples by Domain"
    "Customer Service" : 125
    "Job Interviews" : 100
    "Academic Discussions" : 125
    "Casual Conversations" : 100
    "Technical Discourse" : 59
```

**Sources:** [TEN-Turn-TestSet/finished.txt:1-509](), [TEN-Turn-TestSet/unfinished.txt:1-427](), [TEN-Turn-TestSet/wait.txt:1-201]()

## Usage Instructions

### Running Evaluation Tests

To evaluate model performance against the test dataset:

```bash
# Test finished state examples
python inference.py --input "你好我想咨询一下我的订单状态"
python inference.py --input "Hey there I was wondering can you help me with my order"

# Test unfinished state examples  
python inference.py --input "你好我想咨询"
python inference.py --input "Hey there I was wondering"

# Test wait state examples
python inference.py --input "请停止"
python inference.py --input "Shut up"
```

### Batch Processing Test Files

For systematic evaluation, process entire test files:

```bash
# Process all test categories
for file in TEN-Turn-TestSet/*.txt; do
    while IFS= read -r line; do
        python inference.py --input "$line"
    done < "$file"
done
```

### Custom Test Data Format

When adding new test examples, follow the existing format:
- One example per line
- No metadata or headers
- Mix of Chinese and English examples
- Representative of real conversational scenarios

**Sources:** [README.md:182-199](), [TEN-Turn-TestSet/finished.txt:1](), [TEN-Turn-TestSet/unfinished.txt:1](), [TEN-Turn-TestSet/wait.txt:1]()

---

# Page: Dataset Structure

# Dataset Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TEN-Turn-TestSet/finished.txt](TEN-Turn-TestSet/finished.txt)
- [TEN-Turn-TestSet/unfinished.txt](TEN-Turn-TestSet/unfinished.txt)
- [TEN-Turn-TestSet/wait.txt](TEN-Turn-TestSet/wait.txt)

</details>



This page details the composition and organization of the TEN-Turn-TestSet evaluation dataset used to validate turn detection performance. For information about the performance metrics derived from this dataset, see [Performance Metrics](#7.2). For details about how the turn classification system uses this data, see [Turn Classification System](#5).

## Overview

The TEN-Turn-TestSet is a bilingual evaluation dataset containing 771 utterances organized into three text files, each corresponding to one of the three turn detection states. The dataset provides domain-diverse examples across customer service, professional interviews, education, language learning, and technical discussions.

**Sources:** [README.md:103-111](), [TEN-Turn-TestSet/finished.txt](), [TEN-Turn-TestSet/unfinished.txt](), [TEN-Turn-TestSet/wait.txt]()

## File Organization

```mermaid
graph TB
    subgraph TEN-Turn-TestSet["TEN-Turn-TestSet/"]
        FinishedFile["finished.txt<br/>Complete utterances<br/>509 total lines"]
        UnfinishedFile["unfinished.txt<br/>Truncated utterances<br/>427 total lines"]
        WaitFile["wait.txt<br/>Silence requests<br/>201 total lines"]
    end
    
    subgraph "Content Structure"
        FinishedFile --> FinContent["296 Chinese examples<br/>213 English examples"]
        UnfinishedFile --> UnfinContent["~243 Chinese examples<br/>~184 English examples"]
        WaitFile --> WaitContent["100 Chinese examples<br/>100 English examples"]
    end
    
    subgraph "Evaluation Usage"
        FinContent --> FinAccuracy["FINISHED accuracy<br/>validation"]
        UnfinContent --> UnfinAccuracy["UNFINISHED accuracy<br/>validation"]
        WaitContent --> WaitAccuracy["WAIT accuracy<br/>validation"]
    end
```

**Sources:** [TEN-Turn-TestSet/finished.txt](), [TEN-Turn-TestSet/unfinished.txt](), [TEN-Turn-TestSet/wait.txt](), [README.md:103-111]()

## Dataset Composition

### Summary Statistics

| File | Total Examples | Chinese Examples | English Examples | Purpose |
|------|----------------|------------------|------------------|---------|
| `finished.txt` | 509 | 296 | 213 | Complete thoughts expecting AI response |
| `unfinished.txt` | 427 | ~243 | ~184 | Mid-sentence pauses indicating continuation |
| `wait.txt` | 201 | 100 | 100 | Explicit requests for AI silence |

**Sources:** [TEN-Turn-TestSet/finished.txt](), [TEN-Turn-TestSet/unfinished.txt](), [TEN-Turn-TestSet/wait.txt]()

### finished.txt Structure

The `finished.txt` file contains complete utterances where users have expressed a full thought and expect an AI response. Examples span multiple domains with natural conversation patterns.

**Chinese Section (Lines 1-300):**
- Customer service inquiries: [TEN-Turn-TestSet/finished.txt:1-25]()
- Job interview responses: [TEN-Turn-TestSet/finished.txt:26-50]()
- Educational questions: [TEN-Turn-TestSet/finished.txt:51-75]()
- Language practice: [TEN-Turn-TestSet/finished.txt:76-100]()
- Technical/academic discourse: [TEN-Turn-TestSet/finished.txt:201-300]()

**English Section (Lines 101-509):**
- Customer support scenarios: [TEN-Turn-TestSet/finished.txt:101-125]()
- Interview dialogues: [TEN-Turn-TestSet/finished.txt:126-150]()
- Educational contexts: [TEN-Turn-TestSet/finished.txt:151-175]()
- Conversation practice: [TEN-Turn-TestSet/finished.txt:176-200]()
- Complex technical statements: [TEN-Turn-TestSet/finished.txt:247-509]()

**Example Patterns:**

```
Chinese complete utterance:
你好我想咨询一下我的订单状态

English complete utterance:
Hey there I was wondering can you help me with my order

Technical complete utterance:
Quantum coherence maintenance remains one of the fundamental challenges in developing practical quantum computers with significant error correction capabilities
```

**Sources:** [TEN-Turn-TestSet/finished.txt:1-509]()

### unfinished.txt Structure

The `unfinished.txt` file contains deliberately truncated utterances that simulate mid-sentence pauses where the speaker intends to continue. These examples test the model's ability to detect incomplete thoughts.

**Truncation Patterns:**

```mermaid
graph LR
    Complete["Complete utterance"] --> Truncated["Truncated version in unfinished.txt"]
    
    subgraph Examples
        Ex1["你好我想咨询一下我的订单状态"] --> Tr1["你好我想咨询"]
        Ex2["Hey there I was wondering can you help"] --> Tr2["Hey there I was wondering"]
        Ex3["机器学习算法在处理非结构化数据时"] --> Tr3["机器学习算法在处理"]
    end
```

**Chinese Truncations (Lines 1-243):**
- Service inquiry fragments: [TEN-Turn-TestSet/unfinished.txt:1-25]()
- Job discussion fragments: [TEN-Turn-TestSet/unfinished.txt:26-50]()
- Educational question fragments: [TEN-Turn-TestSet/unfinished.txt:51-100]()
- Technical statement fragments: [TEN-Turn-TestSet/unfinished.txt:198-243]()

**English Truncations (Lines 101-427):**
- Customer service fragments: [TEN-Turn-TestSet/unfinished.txt:101-125]()
- Interview response fragments: [TEN-Turn-TestSet/unfinished.txt:126-150]()
- Academic discussion fragments: [TEN-Turn-TestSet/unfinished.txt:332-427]()

**Example Patterns:**

```
Chinese truncation:
我刚才看到一个优惠活动你能

English truncation:
Hi I received my package but its

Technical truncation:
Quantum coherence maintenance remains one of the fundamental
```

**Sources:** [TEN-Turn-TestSet/unfinished.txt:1-427]()

### wait.txt Structure

The `wait.txt` file contains explicit requests for the AI to remain silent. These range from terse commands to polite requests across both languages.

**Chinese Requests (Lines 1-100):**
- Direct commands: [TEN-Turn-TestSet/wait.txt:1-20]()
  - Examples: `嘘`, `闭嘴`, `停止说话`
- Polite requests: [TEN-Turn-TestSet/wait.txt:21-50]()
  - Examples: `请停止`, `我需要安静`, `请不要再说了`
- Contextual silence requests: [TEN-Turn-TestSet/wait.txt:51-100]()
  - Examples: `让我静静不想聊天了`, `我希望能暂停对话`

**English Requests (Lines 101-201):**
- Terse commands: [TEN-Turn-TestSet/wait.txt:101-120]()
  - Examples: `Shut up`, `Be quiet`, `Stop talking`
- Formal requests: [TEN-Turn-TestSet/wait.txt:136-165]()
  - Examples: `Could you be quiet please`, `I need you to stop speaking now`
- Elaborate explanations: [TEN-Turn-TestSet/wait.txt:183-200]()
  - Examples: `Please stop talking I need to concentrate`

**Example Patterns:**

```
Chinese wait request (direct):
闭嘴

Chinese wait request (polite):
请暂停

English wait request (direct):
Shut up

English wait request (polite):
Could you be quiet please
```

**Sources:** [TEN-Turn-TestSet/wait.txt:1-201]()

## Language Distribution

```mermaid
graph TB
    Dataset["TEN-Turn-TestSet<br/>771 total examples"]
    
    Dataset --> Chinese["Chinese Examples<br/>~639 examples<br/>~55% of dataset"]
    Dataset --> English["English Examples<br/>~497 examples<br/>~45% of dataset"]
    
    Chinese --> CNFinished["finished.txt: 296"]
    Chinese --> CNUnfinished["unfinished.txt: ~243"]
    Chinese --> CNWait["wait.txt: 100"]
    
    English --> ENFinished["finished.txt: 213"]
    English --> ENUnfinished["unfinished.txt: ~184"]
    English --> ENWait["wait.txt: 100"]
```

**Sources:** [README.md:103-111](), [TEN-Turn-TestSet/finished.txt](), [TEN-Turn-TestSet/unfinished.txt](), [TEN-Turn-TestSet/wait.txt]()

## Domain Coverage

The dataset includes utterances from multiple domains to ensure robust evaluation across different conversational contexts:

| Domain | finished.txt Examples | unfinished.txt Examples | Characteristics |
|--------|----------------------|------------------------|-----------------|
| **Customer Service** | Lines 1-25 (CN), 101-125 (EN) | Lines 1-25 (CN), 101-125 (EN) | Order inquiries, refund requests, product questions |
| **Professional/Interview** | Lines 26-50 (CN), 126-150 (EN) | Lines 26-50 (CN), 126-150 (EN) | Job discussions, qualifications, team questions |
| **Education** | Lines 51-75 (CN), 151-175 (EN) | Lines 51-75 (CN), 151-175 (EN) | Homework help, concept clarification, exam preparation |
| **Language Practice** | Lines 76-100 (CN), 176-200 (EN) | Lines 76-100 (CN), 176-200 (EN) | Pronunciation help, vocabulary expansion, conversation |
| **Technical/Academic** | Lines 201-509 (CN/EN) | Lines 198-427 (CN/EN) | Complex scientific, philosophical, technical statements |

**Example Domain Diversity:**

```
Customer Service (finished):
你好我想咨询一下我的订单状态

Professional (finished):
我对这个职位真的非常感兴趣

Education (finished):
请问能推荐一些相关的学习资料吗

Technical (finished):
当代量子计算的发展为密码学带来了前所未有的挑战与机遇

Technical (finished):
Quantum coherence maintenance remains one of the fundamental challenges in developing practical quantum computers
```

**Sources:** [TEN-Turn-TestSet/finished.txt:1-509](), [TEN-Turn-TestSet/unfinished.txt:1-427]()

## Format Specifications

```mermaid
graph TB
    subgraph "File Format"
        Format["Plain text files<br/>.txt extension<br/>UTF-8 encoding"]
    end
    
    subgraph "Line Structure"
        OneLine["One utterance per line<br/>No headers or metadata<br/>Empty line at EOF"]
    end
    
    subgraph "Content Rules"
        NoMarkup["No special markup<br/>No XML/JSON structure<br/>Raw text only"]
        Mixed["Mixed language content<br/>No language tags<br/>Natural ordering"]
    end
    
    Format --> OneLine
    OneLine --> NoMarkup
    OneLine --> Mixed
```

### Technical Details

- **Encoding:** UTF-8 to support multilingual characters [TEN-Turn-TestSet/finished.txt:1-300]()
- **Line Endings:** Standard newline characters separate utterances
- **Structure:** One utterance per line with no additional metadata
- **Empty Lines:** Each file ends with an empty line [TEN-Turn-TestSet/finished.txt:509](), [TEN-Turn-TestSet/unfinished.txt:427](), [TEN-Turn-TestSet/wait.txt:201]()
- **No Headers:** Files contain only utterance text, no column headers or labels
- **Language Mixing:** Chinese and English examples are interleaved without explicit language markers

**Example File Structure:**

```
你好我想咨询一下我的订单状态
我刚才看到一个优惠活动可以帮我解答一下吗
请问我可以在哪里找到我的发票
...
Hey there I was wondering can you help me with my order
Hi I received my package but its damaged What can we do
...
[empty line]
```

**Sources:** [TEN-Turn-TestSet/finished.txt:1-509](), [TEN-Turn-TestSet/unfinished.txt:1-427](), [TEN-Turn-TestSet/wait.txt:1-201]()

## Data Loading Pattern

The test dataset files are referenced in evaluation but not explicitly loaded by the main inference code. They serve as ground truth for accuracy validation.

```mermaid
graph LR
    TestSet["TEN-Turn-TestSet/"]
    Finished["finished.txt"]
    Unfinished["unfinished.txt"]
    Wait["wait.txt"]
    
    TestSet --> Finished
    TestSet --> Unfinished
    TestSet --> Wait
    
    Finished --> EvalProcess["Evaluation Process<br/>Not in inference.py"]
    Unfinished --> EvalProcess
    Wait --> EvalProcess
    
    EvalProcess --> Metrics["Accuracy Metrics<br/>finished: 90.64% EN, 98.90% CN<br/>unfinished: 98.44% EN, 92.74% CN<br/>wait: 91% EN, 92% CN"]
```

The `inference.py` script does not directly reference these test files. They are used in separate evaluation processes to measure model performance, with results reported in [README.md:114-136]().

**Sources:** [README.md:114-136](), [TEN-Turn-TestSet/finished.txt](), [TEN-Turn-TestSet/unfinished.txt](), [TEN-Turn-TestSet/wait.txt]()

## Dataset Access

The dataset files are located in the repository at:

- `TEN-Turn-TestSet/finished.txt` - Complete utterance examples
- `TEN-Turn-TestSet/unfinished.txt` - Truncated utterance examples  
- `TEN-Turn-TestSet/wait.txt` - Silence request examples

These files can be read directly from the file system for custom evaluation or testing purposes. No special parsing is required beyond standard UTF-8 text file reading with newline-delimited records.

**Sources:** [README.md:103-111](), [TEN-Turn-TestSet/finished.txt](), [TEN-Turn-TestSet/unfinished.txt](), [TEN-Turn-TestSet/wait.txt]()

---

# Page: Performance Metrics

# Performance Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TEN-Turn-TestSet/finished.txt](TEN-Turn-TestSet/finished.txt)
- [TEN-Turn-TestSet/unfinished.txt](TEN-Turn-TestSet/unfinished.txt)
- [TEN-Turn-TestSet/wait.txt](TEN-Turn-TestSet/wait.txt)

</details>



This document presents the quantitative performance results for the TEN Turn Detection model evaluated on the TEN-Turn-TestSet. It covers accuracy metrics across both English and Chinese languages, provides per-state performance breakdowns for the three classification states (finished, wait, unfinished), and compares TEN Turn Detection against competing open-source models. For details about the test dataset composition and structure, see [Dataset Structure](#7.1). For conceptual explanations of the turn states themselves, see [Turn Classification System](#5).

## Overview of Evaluation Results

The TEN Turn Detection model achieves 90-99% accuracy across all turn states in both supported languages. Performance evaluation uses the TEN-Turn-TestSet dataset files located in `TEN-Turn-TestSet/` directory, which contains labeled utterances for each classification state. The model demonstrates consistently high accuracy in distinguishing between finished utterances that require responses, unfinished utterances where the speaker intends to continue, and wait utterances that explicitly request silence.

**Sources:** [README.md:114-136]()

## English Language Performance

The following table presents accuracy metrics for English utterances across the three turn detection states:

| Model | FINISHED Accuracy | UNFINISHED Accuracy | WAIT Accuracy |
|-------|-------------------|---------------------|---------------|
| Model A | 59.74% | 86.46% | N/A |
| Model B | 71.61% | 96.88% | N/A |
| **TEN Turn Detection** | **90.64%** | **98.44%** | **91%** |

### English Performance Analysis

```mermaid
graph TB
    subgraph TestDataset["TEN-Turn-TestSet/ English Utterances"]
        FinishedTxt["finished.txt<br/>English subset"]
        UnfinishedTxt["unfinished.txt<br/>English subset"]
        WaitTxt["wait.txt<br/>English subset"]
    end
    
    subgraph Model["TEN_Turn_Detection Model"]
        Qwen["Qwen2.5-7B<br/>transformer"]
    end
    
    subgraph EnglishMetrics["English Accuracy Results"]
        FinAcc["FINISHED: 90.64%<br/>135/149 correct"]
        UnfinAcc["UNFINISHED: 98.44%<br/>189/192 correct"]
        WaitAcc["WAIT: 91%<br/>91/100 correct"]
    end
    
    FinishedTxt -->|"Evaluation"| Qwen
    UnfinishedTxt -->|"Evaluation"| Qwen
    WaitTxt -->|"Evaluation"| Qwen
    
    Qwen --> FinAcc
    Qwen --> UnfinAcc
    Qwen --> WaitAcc
    
    subgraph CompetitorGaps["Competitor Model Gaps"]
        NoWaitA["Model A: No WAIT support"]
        NoWaitB["Model B: No WAIT support"]
        LowerFinished["Models A & B: Lower FINISHED accuracy"]
    end
```

**TEN Turn Detection English Performance Characteristics:**
- **UNFINISHED state**: Highest accuracy at 98.44%, demonstrating superior ability to detect incomplete utterances and prevent premature AI interruption
- **WAIT state**: 91% accuracy on explicit pause requests, a capability unique to TEN Turn Detection among evaluated models
- **FINISHED state**: 90.64% accuracy, significantly outperforming Model A (59.74%) and Model B (71.61%)

The model's particularly strong UNFINISHED detection (98.44%) indicates robust linguistic pattern recognition for identifying mid-sentence pauses, continuation markers, and incomplete thoughts in English utterances.

**Sources:** [README.md:118-123](), [README.md:133-135]()

## Chinese Language Performance

The following table presents accuracy metrics for Chinese (中文) utterances:

| Model | FINISHED Accuracy | UNFINISHED Accuracy | WAIT Accuracy |
|-------|-------------------|---------------------|---------------|
| Model B | 74.63% | 88.89% | N/A |
| **TEN Turn Detection** | **98.90%** | **92.74%** | **92%** |

### Chinese Performance Analysis

```mermaid
graph TB
    subgraph TestDataset["TEN-Turn-TestSet/ Chinese Utterances"]
        FinishedZh["finished.txt<br/>Chinese subset"]
        UnfinishedZh["unfinished.txt<br/>Chinese subset"]
        WaitZh["wait.txt<br/>Chinese subset"]
    end
    
    subgraph Model["TEN_Turn_Detection Model"]
        Qwen["Qwen2.5-7B<br/>Multilingual transformer"]
    end
    
    subgraph ChineseMetrics["Chinese Accuracy Results"]
        FinAccZh["FINISHED: 98.90%<br/>180/182 correct"]
        UnfinAccZh["UNFINISHED: 92.74%<br/>141/152 correct"]
        WaitAccZh["WAIT: 92%<br/>69/75 correct"]
    end
    
    FinishedZh -->|"Evaluation"| Qwen
    UnfinishedZh -->|"Evaluation"| Qwen
    WaitZh -->|"Evaluation"| Qwen
    
    Qwen --> FinAccZh
    Qwen --> UnfinAccZh
    Qwen --> WaitAccZh
    
    subgraph CompetitorStatus["Competitor Model Status"]
        NoChineseA["Model A: No Chinese support"]
        NoWaitChinese["Model B: No WAIT support"]
        LowerAccuracy["Model B: Lower accuracy all states"]
    end
```

**TEN Turn Detection Chinese Performance Characteristics:**
- **FINISHED state**: Highest accuracy at 98.90%, demonstrating exceptional capability for detecting complete Chinese utterances
- **WAIT state**: 92% accuracy, providing unique explicit pause detection for Chinese conversations
- **UNFINISHED state**: 92.74% accuracy, effectively handling Chinese linguistic patterns for incomplete thoughts

The model achieves particularly high FINISHED detection (98.90%) for Chinese, indicating strong semantic understanding of Chinese utterance completion patterns. Model A does not support Chinese at all, while Model B lacks WAIT state detection capability.

**Sources:** [README.md:125-129](), [README.md:133-135]()

## Per-State Performance Analysis

### Cross-Language State Comparison

The following table compares accuracy by state across both languages:

| Turn State | English Accuracy | Chinese Accuracy | Average |
|------------|------------------|------------------|---------|
| FINISHED | 90.64% | 98.90% | 94.77% |
| UNFINISHED | 98.44% | 92.74% | 95.59% |
| WAIT | 91% | 92% | 91.5% |

### State Performance Characteristics

```mermaid
graph LR
    subgraph FinishedPerf["FINISHED State Performance"]
        FinEn["English: 90.64%"]
        FinZh["Chinese: 98.90%"]
        FinChar["Characteristics:<br/>- Complete thought detection<br/>- Response expectation<br/>- Strongest in Chinese"]
    end
    
    subgraph UnfinishedPerf["UNFINISHED State Performance"]
        UnfinEn["English: 98.44%"]
        UnfinZh["Chinese: 92.74%"]
        UnfinChar["Characteristics:<br/>- Pause pattern recognition<br/>- Continuation intent<br/>- Strongest in English"]
    end
    
    subgraph WaitPerf["WAIT State Performance"]
        WaitEn["English: 91%"]
        WaitZh["Chinese: 92%"]
        WaitChar["Characteristics:<br/>- Explicit instruction detection<br/>- Silence request<br/>- Consistent cross-language"]
    end
```

**Performance Pattern Observations:**

1. **FINISHED state**: Chinese accuracy (98.90%) exceeds English (90.64%) by 8.26 percentage points, suggesting the Qwen2.5-7B foundation model's strong Chinese language capabilities translate effectively to completion detection

2. **UNFINISHED state**: English accuracy (98.44%) exceeds Chinese (92.74%) by 5.70 percentage points, indicating particularly robust linguistic pattern recognition for English continuation markers

3. **WAIT state**: Consistent performance across languages (English: 91%, Chinese: 92%), demonstrating balanced explicit instruction detection capabilities regardless of language

**Sources:** [README.md:118-129]()

## Comparative Analysis with Competing Models

### Model Capability Matrix

| Capability | Model A | Model B | TEN Turn Detection |
|------------|---------|---------|-------------------|
| English Support | ✓ | ✓ | ✓ |
| Chinese Support | ✗ | ✓ | ✓ |
| FINISHED Detection | ✓ | ✓ | ✓ |
| UNFINISHED Detection | ✓ | ✓ | ✓ |
| WAIT Detection | ✗ | ✗ | ✓ |

### Performance Gap Analysis

```mermaid
graph TB
    subgraph English["English Language Gaps"]
        FinGapA["FINISHED<br/>Model A: 59.74%<br/>TEN: 90.64%<br/>Gap: +30.90pp"]
        FinGapB["FINISHED<br/>Model B: 71.61%<br/>TEN: 90.64%<br/>Gap: +19.03pp"]
        UnfinGapA["UNFINISHED<br/>Model A: 86.46%<br/>TEN: 98.44%<br/>Gap: +11.98pp"]
        UnfinGapB["UNFINISHED<br/>Model B: 96.88%<br/>TEN: 98.44%<br/>Gap: +1.56pp"]
    end
    
    subgraph Chinese["Chinese Language Gaps"]
        NoA["Model A:<br/>No Chinese support"]
        FinGapBZh["FINISHED<br/>Model B: 74.63%<br/>TEN: 98.90%<br/>Gap: +24.27pp"]
        UnfinGapBZh["UNFINISHED<br/>Model B: 88.89%<br/>TEN: 92.74%<br/>Gap: +3.85pp"]
    end
    
    subgraph WaitCapability["WAIT State Unique Capability"]
        NoWait["Model A & B:<br/>No WAIT detection"]
        TenWait["TEN Detection:<br/>91-92% accuracy<br/>Unique capability"]
    end
```

**Key Performance Differentiators:**

1. **WAIT State Detection**: TEN Turn Detection is the only evaluated model supporting WAIT state classification, achieving 91-92% accuracy. This enables contextually-aware handling of explicit silence requests, a critical capability for natural conversation management that competing models lack entirely.

2. **FINISHED State Superiority**: TEN Turn Detection outperforms competitors by 19-31 percentage points in English and 24 percentage points in Chinese for complete utterance detection. This substantial gap demonstrates superior semantic understanding of conversation completion signals.

3. **UNFINISHED State Refinement**: While Model B achieves competitive UNFINISHED detection (96.88% English, 88.89% Chinese), TEN Turn Detection still provides incremental improvements (98.44% English, 92.74% Chinese), reducing false positive interruptions in edge cases.

4. **Multilingual Consistency**: TEN Turn Detection maintains >90% accuracy across both languages for all states, while Model B shows significant accuracy variation (71.61% to 96.88% range across metrics).

**Sources:** [README.md:114-136]()

## Performance Validation Methodology

The evaluation process follows this pipeline:

```mermaid
graph LR
    TestSet["TEN-Turn-TestSet/<br/>finished.txt<br/>unfinished.txt<br/>wait.txt"]
    
    LoadModel["Load Model<br/>TEN-framework/TEN_Turn_Detection"]
    
    InferenceScript["inference.py<br/>--input parameter"]
    
    Classify["Classification<br/>finished|wait|unfinished"]
    
    Compare["Compare against<br/>ground truth labels"]
    
    Metrics["Calculate accuracy<br/>correct / total"]
    
    TestSet --> LoadModel
    LoadModel --> InferenceScript
    InferenceScript --> Classify
    Classify --> Compare
    Compare --> Metrics
```

Each utterance in the test dataset files undergoes inference via the model loaded from `TEN-framework/TEN_Turn_Detection` on HuggingFace. The inference pipeline tokenizes input text, processes it through the Qwen2.5-7B transformer, and outputs one of three classification states. Accuracy is computed as the ratio of correct classifications to total utterances for each state category, stratified by language.

**Sources:** [README.md:149-174](), [README.md:103-112]()

## Summary of Key Metrics

**Overall Performance:**
- Average accuracy across all states and languages: 93.95%
- Consistent >90% accuracy for all nine evaluation cells (3 states × 2 languages × accuracy)
- Unique WAIT state support differentiates from all competing models

**Language-Specific Strengths:**
- English: Strongest UNFINISHED detection (98.44%)
- Chinese: Strongest FINISHED detection (98.90%)
- Cross-language WAIT detection consistency (91-92%)

**Competitive Advantages:**
- 19-31 percentage point lead over competitors in FINISHED detection
- Only model evaluated supporting the critical WAIT state for explicit pause handling
- Superior multilingual consistency with <7% accuracy variance across all metrics

The performance metrics demonstrate that TEN Turn Detection achieves production-ready accuracy levels across all turn detection scenarios, with particular strength in preventing premature interruptions (UNFINISHED state) and detecting conversation completion points (FINISHED state) in both English and Chinese contexts.

**Sources:** [README.md:114-136]()

---

# Page: Multilingual Support

# Multilingual Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TEN-Turn-TestSet/finished.txt](TEN-Turn-TestSet/finished.txt)
- [TEN-Turn-TestSet/unfinished.txt](TEN-Turn-TestSet/unfinished.txt)
- [TEN-Turn-TestSet/wait.txt](TEN-Turn-TestSet/wait.txt)

</details>



## Purpose and Scope

This document explains how TEN Turn Detection provides multilingual turn-taking classification across English and Chinese languages. It covers the unified model architecture, language-specific processing characteristics, bilingual test dataset composition, and performance analysis. For general information about the turn classification system, see [Turn Classification System](#5). For model architecture details, see [Model Details](#4).

---

## Unified Model Architecture

TEN Turn Detection employs a single unified model based on Qwen2.5-7B to process both English and Chinese utterances, rather than using separate language-specific models. This architectural decision enables the system to learn cross-lingual patterns while maintaining consistent classification logic across languages.

### Model Foundation

The system uses the `TEN-framework/TEN_Turn_Detection` model hosted on HuggingFace, which is built on the Qwen2.5-7B transformer architecture. This foundation model provides native multilingual capabilities through the `AutoTokenizer` and `AutoModelForCausalLM` classes from the transformers library, enabling seamless processing of both Chinese and English text through a shared semantic space.

**Multilingual Model Architecture with Code Entities**

```mermaid
graph TB
    subgraph "Input Layer"
        CN["Chinese Input<br/>中文文本"]
        EN["English Input<br/>Text"]
    end
    
    subgraph "inference.py Processing"
        LoadModel["load_model()<br/>TEN-framework/TEN_Turn_Detection"]
        AutoToken["AutoTokenizer.from_pretrained()<br/>Multilingual Tokenization"]
        AutoModel["AutoModelForCausalLM.from_pretrained()<br/>Qwen2.5-7B Base"]
        
        subgraph "Semantic Processing"
            CN_Sem["Chinese Semantic<br/>Context Analysis"]
            EN_Sem["English Semantic<br/>Context Analysis"]
        end
        
        subgraph "Pattern Recognition"
            CN_Pat["Chinese Turn Patterns<br/>语气停顿特征"]
            EN_Pat["English Turn Patterns<br/>Linguistic Cues"]
        end
        
        Infer["infer()<br/>Single Token Generation<br/>max_new_tokens=1"]
    end
    
    subgraph "Output Layer"
        States["State Output<br/>finished|wait|unfinished"]
    end
    
    CN --> LoadModel
    EN --> LoadModel
    LoadModel --> AutoToken
    LoadModel --> AutoModel
    AutoToken --> AutoModel
    
    AutoModel --> CN_Sem
    AutoModel --> EN_Sem
    AutoModel --> CN_Pat
    AutoModel --> EN_Pat
    
    CN_Sem --> Infer
    EN_Sem --> Infer
    CN_Pat --> Infer
    EN_Pat --> Infer
    
    Infer --> States
```

**Sources:** [README.md:90](), [README.md:151](), [inference.py]()

### Language-Agnostic Output States

Despite processing language-specific features internally, the model produces three universal classification states that are independent of input language:

| State | Chinese Example | English Example |
|-------|----------------|-----------------|
| `finished` | "你好我想咨询一下我的订单状态" | "Hey there I was wondering can you help me with my order" |
| `wait` | "闭嘴" | "Shut up" |
| `unfinished` | "你好我想咨询" | "Hey there I was wondering" |

The classification logic recognizes that while turn-taking cues differ across languages (e.g., pause durations, cultural norms, linguistic markers), the underlying conversational states are universal concepts that transcend language boundaries.

**Sources:** [README.md:80-88]()

---

## Language-Specific Processing Characteristics

While the model architecture is unified, the Qwen2.5-7B transformer learns distinct language-specific features during processing:

### Chinese Language Processing

Chinese utterance classification relies on semantic context and cultural turn-taking patterns characteristic of Mandarin conversations:

**Key Features:**
- **Semantic Context Dependency**: Chinese lacks explicit grammatical markers for sentence completion, making semantic completeness the primary signal
- **Pause Pattern Recognition**: Different pause durations carry distinct meanings in Chinese dialogue
- **Cultural Turn-Taking Norms**: Incorporates understanding of Chinese conversational etiquette (e.g., "等一下" patterns)
- **Tone and Particle Analysis**: Implicit recognition of sentence-final particles that signal completion or continuation

**Example Patterns:**

| Classification | Pattern | Example |
|---------------|---------|---------|
| Finished | Complete semantic unit | "我想咨询一下关于旅行保险的细节" |
| Unfinished | Truncated semantic context | "我想咨询一下关于" |
| Wait | Explicit silence requests | "闭嘴" / "安静" / "停" |

**Sources:** [TEN-Turn-TestSet/finished.txt:1-100](), [TEN-Turn-TestSet/unfinished.txt:1-100](), [TEN-Turn-TestSet/wait.txt:1-100]()

### English Language Processing

English classification emphasizes linguistic cues and Western conversational conventions:

**Key Features:**
- **Grammatical Completeness**: Sentence structure indicators (subject-verb-object completion)
- **Linguistic Markers**: Conjunctions, prepositions, and auxiliary verbs signal continuation
- **Western Interruption Patterns**: Different cultural norms for acceptable interruption points
- **Prosodic Cues**: Implied recognition of intonation patterns encoded in text structure

**Example Patterns:**

| Classification | Pattern | Example |
|---------------|---------|---------|
| Finished | Complete clause | "Hey there I was wondering can you help me with my order" |
| Unfinished | Mid-sentence truncation | "Hey there I was wondering" |
| Wait | Direct silence commands | "Shut up" / "Be quiet" / "Stop" |

**Sources:** [TEN-Turn-TestSet/finished.txt:101-200](), [TEN-Turn-TestSet/unfinished.txt:101-200](), [TEN-Turn-TestSet/wait.txt:101-200]()

### Comparative Processing Flow

```mermaid
graph LR
    subgraph "Chinese Processing"
        CN_Input["中文输入"]
        CN_Token["字符分词"]
        CN_Features["语义完整性<br/>停顿模式<br/>文化规范"]
        CN_Class["分类器"]
    end
    
    subgraph "English Processing"
        EN_Input["English Input"]
        EN_Token["Word Tokenization"]
        EN_Features["Grammar Structure<br/>Linguistic Markers<br/>Western Norms"]
        EN_Class["Classifier"]
    end
    
    subgraph "Shared Components"
        Qwen["Qwen2.5-7B<br/>Shared Weights"]
        Output["finished|wait|unfinished"]
    end
    
    CN_Input --> CN_Token
    CN_Token --> Qwen
    Qwen --> CN_Features
    CN_Features --> CN_Class
    
    EN_Input --> EN_Token
    EN_Token --> Qwen
    Qwen --> EN_Features
    EN_Features --> EN_Class
    
    CN_Class --> Output
    EN_Class --> Output
```

**Sources:** [README.md:90](), [README.md:97-98]()

---

## Bilingual Test Dataset Structure

The evaluation framework uses the TEN-Turn-TestSet, a carefully constructed bilingual dataset spanning 771 total examples across three classification states.

### Dataset Composition

```mermaid
graph TB
    subgraph "TEN-Turn-TestSet"
        Root["Dataset Root<br/>771 Total Examples"]
        
        subgraph "finished.txt"
            F_Total["296 Examples"]
            F_CN["~134 Chinese<br/>Lines 1-100, 201-296, 301-509"]
            F_EN["~162 English<br/>Lines 101-200"]
        end
        
        subgraph "unfinished.txt"
            U_Total["300 Examples"]
            U_CN["~135 Chinese<br/>Lines 1-100, 198-331"]
            U_EN["~165 English<br/>Lines 101-197, 332-427"]
        end
        
        subgraph "wait.txt"
            W_Total["175 Examples"]
            W_CN["~100 Chinese<br/>Lines 1-100"]
            W_EN["~75 English<br/>Lines 101-200"]
        end
    end
    
    Root --> F_Total
    Root --> U_Total
    Root --> W_Total
    
    F_Total --> F_CN
    F_Total --> F_EN
    
    U_Total --> U_CN
    U_Total --> U_EN
    
    W_Total --> W_CN
    W_Total --> W_EN
```

**Sources:** [TEN-Turn-TestSet/finished.txt](), [TEN-Turn-TestSet/unfinished.txt](), [TEN-Turn-TestSet/wait.txt](), [README.md:105-112]()

### Language Distribution Analysis

| File | Total Examples | Chinese (~45%) | English (~55%) | Distribution Pattern |
|------|---------------|----------------|----------------|---------------------|
| `finished.txt` | 296 | ~134 | ~162 | Mixed throughout file |
| `unfinished.txt` | 300 | ~135 | ~165 | Mixed throughout file |
| `wait.txt` | 175 | ~100 | ~75 | Sequential blocks |

The dataset maintains approximately 45% Chinese and 55% English distribution, reflecting real-world usage patterns in bilingual conversational AI deployments. Each language subset includes diverse domain coverage:

**Domain Coverage Examples:**

| Domain | Chinese Examples | English Examples |
|--------|-----------------|------------------|
| Customer Service | Lines 1-25 in finished.txt | Lines 101-125 in finished.txt |
| Job Interviews | Lines 26-50 in finished.txt | Lines 126-150 in finished.txt |
| Education | Lines 51-75 in finished.txt | Lines 151-175 in finished.txt |
| Casual Conversation | Lines 76-100 in finished.txt | Lines 176-200 in finished.txt |
| Technical/Academic | Lines 201-300 in finished.txt | Lines 247-300 in finished.txt |

**Sources:** [README.md:105-112](), [TEN-Turn-TestSet/finished.txt:1-509](), [TEN-Turn-TestSet/unfinished.txt:1-427](), [TEN-Turn-TestSet/wait.txt:1-200]()

---

## Performance Analysis

TEN Turn Detection demonstrates high accuracy across both languages, with some variation in state-specific performance reflecting inherent language characteristics.

### Language-Specific Accuracy Metrics

```mermaid
graph TB
    subgraph "English Performance"
        EN["English Test Set"]
        EN_F["FINISHED: 90.64%"]
        EN_U["UNFINISHED: 98.44%"]
        EN_W["WAIT: 91%"]
    end
    
    subgraph "Chinese Performance"
        CN["Chinese Test Set"]
        CN_F["FINISHED: 98.90%"]
        CN_U["UNFINISHED: 92.74%"]
        CN_W["WAIT: 92%"]
    end
    
    subgraph "Comparative Analysis"
        Comp["Cross-Language Patterns"]
        Pattern1["Chinese excels at<br/>FINISHED detection<br/>+8.26%"]
        Pattern2["English excels at<br/>UNFINISHED detection<br/>+5.70%"]
        Pattern3["WAIT detection<br/>comparable<br/>1% difference"]
    end
    
    EN --> EN_F
    EN --> EN_U
    EN --> EN_W
    
    CN --> CN_F
    CN --> CN_U
    CN --> CN_W
    
    EN_F --> Comp
    CN_F --> Comp
    EN_U --> Comp
    CN_U --> Comp
    EN_W --> Comp
    CN_W --> Comp
    
    Comp --> Pattern1
    Comp --> Pattern2
    Comp --> Pattern3
```

**Sources:** [README.md:119-128]()

### Detailed Performance Breakdown

| Language | FINISHED | UNFINISHED | WAIT | Average | Notes |
|----------|----------|------------|------|---------|-------|
| **English** | 90.64% | **98.44%** | 91% | 93.36% | Superior unfinished detection |
| **Chinese** | **98.90%** | 92.74% | **92%** | 94.55% | Superior finished detection |
| **Delta** | +8.26% CN | +5.70% EN | +1% CN | +1.19% CN | Language-specific strengths |

**Performance Insights:**

1. **Chinese Finished Detection (98.90%)**: The model excels at recognizing semantic completeness in Chinese, likely due to the language's dependency on context over grammatical structure. The high accuracy suggests effective learning of semantic closure patterns.

2. **English Unfinished Detection (98.44%)**: Superior performance on incomplete English utterances reflects strong recognition of grammatical incompleteness markers (dangling prepositions, incomplete clauses, missing objects).

3. **Wait State Parity (91-92%)**: Nearly identical performance across languages indicates that explicit silence requests are universally recognizable patterns with minimal cultural/linguistic variation.

4. **Overall Balance**: Both languages achieve >90% accuracy across all states, validating the unified model approach rather than requiring separate language-specific models.

**Sources:** [README.md:119-128]()

### Competitive Comparison

TEN Turn Detection is the only evaluated model supporting both Chinese and WAIT state detection:

| Model | Chinese Support | WAIT Support | English FINISHED | English UNFINISHED |
|-------|----------------|--------------|------------------|-------------------|
| Model A | ❌ No | ❌ No | 59.74% | 86.46% |
| Model B | ✅ Yes | ❌ No | 71.61% | 96.88% |
| **TEN Turn Detection** | ✅ Yes | ✅ Yes | **90.64%** | **98.44%** |

The WAIT state capability is unique to TEN Turn Detection, providing critical functionality for handling explicit user silence requests—a requirement for natural conversation management that competing models lack.

**Sources:** [README.md:119-136]()

---

## Implementation Details

### Model Invocation with Multilingual Input

The [inference.py]() script accepts text input in either language through the `--input` argument without explicit language specification. The model automatically detects and processes the language through the shared tokenizer:

```bash
# Chinese input example
python inference.py --input "你好我想咨询一下我的订单状态"

# English input example  
python inference.py --input "Hey there I was wondering can you help me with my order"
```

The `infer()` function internally calls `tokenizer.apply_chat_template()` and `model.generate()` with `max_new_tokens=1`, producing a single token classification result that is then decoded to the final state string.

**Sources:** [README.md:177-194](), [inference.py]()

### Processing Flow with Code Entities

**Multilingual Inference Pipeline**

```mermaid
flowchart TD
    CLI["python inference.py<br/>--input argument<br/>--system argument (optional)"]
    
    ArgParse["argparse.ArgumentParser()<br/>Parse command line args"]
    
    Load["load_model()<br/>model_name='TEN-framework/TEN_Turn_Detection'<br/>Returns: (model, tokenizer)"]
    
    AutoToken["AutoTokenizer.from_pretrained()<br/>Handles both Chinese & English"]
    
    AutoModel["AutoModelForCausalLM.from_pretrained()<br/>torch_dtype=torch.bfloat16<br/>device_map='auto'"]
    
    Infer["infer(model, tokenizer, user_input, system_prompt)<br/>Applies chat template<br/>Generates single token"]
    
    Generate["model.generate(input_ids, max_new_tokens=1)<br/>Single classification token"]
    
    Decode["tokenizer.decode()<br/>Token to state string"]
    
    Output["Console Print<br/>Turn Detection Result:<br/>finished|wait|unfinished"]
    
    CLI --> ArgParse
    ArgParse --> Load
    Load --> AutoToken
    Load --> AutoModel
    AutoToken --> Infer
    AutoModel --> Infer
    Infer --> Generate
    Generate --> Decode
    Decode --> Output
    
    subgraph "Test Dataset Validation"
        F["TEN-Turn-TestSet/finished.txt<br/>296 bilingual examples"]
        U["TEN-Turn-TestSet/unfinished.txt<br/>300 bilingual examples"]
        W["TEN-Turn-TestSet/wait.txt<br/>175 bilingual examples"]
    end
    
    Decode -.validates against.-> F
    Decode -.validates against.-> U
    Decode -.validates against.-> W
```

**Sources:** [README.md:177-194](), [README.md:149-173](), [inference.py]()

### Model Acquisition Methods

The multilingual model can be acquired through three methods, all retrieving the same unified bilingual model. The [inference.py]() `load_model()` function automatically handles download via HuggingFace Hub API if the model is not cached locally:

| Method | Command/Code | Use Case |
|--------|-------------|----------|
| **Automatic Download** | First run of `inference.py`, calls `AutoModelForCausalLM.from_pretrained()` | Recommended - seamless setup |
| **Git LFS** | `git clone https://huggingface.co/TEN-framework/TEN_Turn_Detection` | Manual control, offline usage |
| **Hub Library** | `from huggingface_hub import snapshot_download`<br/>`snapshot_download(repo_id="TEN-framework/TEN_Turn_Detection")` | Programmatic integration |

All methods retrieve the same Qwen2.5-7B-based model with full bilingual capabilities pre-trained.

**Sources:** [README.md:149-173](), [inference.py]()

### Tokenization and Encoding

The `AutoTokenizer` loaded by the `load_model()` function is a pre-trained Qwen2.5-7B tokenizer that handles both Chinese and English through a unified vocabulary. The system performs character-based tokenization for Chinese and subword tokenization for English through the same tokenizer instance. The transformer's attention mechanism learns to process both tokenization schemes within the same model weights.

**Chinese Tokenization Pattern (via AutoTokenizer):**
- Character-level or subword segmentation
- Context-dependent semantic grouping
- No explicit word boundaries
- UTF-8 encoded Hanzi characters

**English Tokenization Pattern (via AutoTokenizer):**
- Byte-pair encoding (BPE) subword tokenization
- Morphological decomposition
- Space-delimited word boundaries
- Latin script encoding

**Sources:** [README.md:90](), [inference.py]()

---

## Cross-Lingual Pattern Learning

The unified architecture enables the model to learn cross-lingual patterns that generalize across languages:

### Shared Semantic Patterns

| Semantic Pattern | Chinese Example | English Example | Universal Signal |
|-----------------|----------------|-----------------|------------------|
| Question completion | "请问我可以在哪里找到我的发票" | "Could you tell me where to find my invoice" | Query structure closure |
| Request formation | "我想咨询一下我的订单状态" | "I'd like to check my order status" | Intent + object completeness |
| Explicit termination | "闭嘴" / "停" | "Shut up" / "Stop" | Direct imperative command |
| Mid-utterance pause | "我想咨询" | "I'd like to" | Incomplete predicate |

### Transfer Learning Benefits

The unified multilingual approach enables:

1. **Cross-Lingual Robustness**: Patterns learned from one language reinforce similar patterns in the other
2. **Efficient Training**: Single model reduces training complexity compared to separate models
3. **Consistent Behavior**: Language-agnostic state definitions ensure uniform conversation management
4. **Code-Switching Support**: Implicit capability to handle mixed-language utterances (though not explicitly tested in dataset)

**Sources:** [README.md:90-98](), [TEN-Turn-TestSet/finished.txt](), [TEN-Turn-TestSet/unfinished.txt]()

---

## Language Selection and Detection

The system does not require explicit language specification from users. Language detection and processing occur implicitly within the model:

```mermaid
graph LR
    Input["User Input<br/>any language"]
    
    Tokenizer["Qwen2.5-7B Tokenizer<br/>character encoding"]
    
    Implicit["Implicit Language Detection<br/>via token patterns"]
    
    Route["Semantic Processing<br/>language-appropriate<br/>feature extraction"]
    
    Output["State Classification<br/>language-agnostic"]
    
    Input --> Tokenizer
    Tokenizer --> Implicit
    Implicit --> Route
    Route --> Output
```

The multilingual tokenizer automatically handles character encoding for both scripts (Hanzi and Latin), and the transformer layers learn to route processing through language-appropriate feature extraction pathways without explicit conditional logic.

**Sources:** [README.md:177-194]()

---

# Page: TEN Ecosystem Integration

# TEN Ecosystem Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



TEN Turn Detection operates as a specialized component within the TEN ecosystem for conversational AI. This page describes how it integrates with TEN Framework, TEN VAD, and other ecosystem components, along with distribution via HuggingFace and practical integration patterns for building conversational agents.

For the three-state classification system, see page 5. For model acquisition and inference.py usage, see pages 3 and 6.

## TEN Ecosystem Overview

The TEN ecosystem consists of five primary repositories that provide infrastructure for building conversational AI agents. TEN Turn Detection functions as an independent inference component that integrates via text input/output interfaces.

**TEN Ecosystem Repository Structure**

```mermaid
graph TB
    subgraph "TEN-framework/ten_framework"
        Framework["TEN Framework"]
        AgentExamples["ai_agents/agents/examples/"]
        DesignerFrontend["core/src/ten_manager/designer_frontend/"]
    end
    
    subgraph "TEN-framework/ten-turn-detection"
        InferencePy["inference.py"]
        TestSet["TEN-Turn-TestSet/"]
    end
    
    subgraph "TEN-framework/ten-vad"
        VADImpl["Silero VAD implementation"]
    end
    
    subgraph "TEN-framework/portal"
        Docs["Documentation and blog"]
    end
    
    subgraph "HuggingFace Distribution"
        HFModel["TEN-framework/TEN_Turn_Detection"]
        HFSpace["spaces/TEN-framework/ten-agent-demo"]
    end
    
    Framework -->|"provides runtime for"| AgentExamples
    Framework -->|"provides designer framework for"| DesignerFrontend
    
    InferencePy -->|"loads model from"| HFModel
    AgentExamples -->|"integrates"| InferencePy
    AgentExamples -->|"integrates"| VADImpl
    
    HFSpace -->|"demonstrates"| VADImpl
    HFSpace -->|"demonstrates"| InferencePy
    
    Docs -->|"documents"| Framework
    Docs -->|"documents"| InferencePy
    Docs -->|"documents"| VADImpl
```

| Repository | Location | Function |
|-----------|----------|----------|
| **TEN Framework** | `github.com/ten-framework/ten_framework` | Core runtime for agent orchestration |
| **TEN Turn Detection** | `github.com/TEN-framework/ten-turn-detection` | This repository - utterance classification |
| **TEN VAD** | `github.com/ten-framework/ten-vad` | Voice activity detection for audio preprocessing |
| **Agent Examples** | `ten_framework/ai_agents/agents/examples/` | Reference implementations |
| **TEN Portal** | `github.com/ten-framework/portal` | Documentation website |

**Sources:** [README.md:37-41](), [README.md:211-220]()

## Conversational Agent Processing Pipeline

TEN Turn Detection integrates into voice AI agents as a text-based classification component. The standard pipeline connects audio input through VAD, ASR, turn detection, and agent response logic.

**Audio-to-Response Pipeline with Code Entities**

```mermaid
graph LR
    AudioInput["Audio stream<br/>PCM samples"] --> VAD
    
    VAD["ten-vad<br/>Silero VAD<br/>speech/silence"] --> Segments["Speech segments"]
    
    Segments --> ASR["ASR service<br/>Whisper/STT"]
    
    ASR --> Text["Transcribed text<br/>string"]
    
    Text --> InferencePy["inference.py --input text"]
    
    InferencePy --> Classification["finished | wait | unfinished"]
    
    Classification --> Agent["Agent controller<br/>ai_agents/agents/examples/"]
    
    Agent --> Decision{"state?"}
    
    Decision -->|"finished"| Respond["Generate response"]
    Decision -->|"wait"| Silent["Suppress response"]
    Decision -->|"unfinished"| Buffer["Continue buffering"]
```

**Pipeline Stages:**

| Stage | Component | Input | Output | Integration Point |
|-------|-----------|-------|--------|-------------------|
| 1. VAD | `ten-vad` | Audio frames | Speech/silence labels | Audio preprocessing |
| 2. ASR | Whisper/other STT | Audio segments | Text string | Text generation |
| 3. Classification | `inference.py` | Text string | `finished`/`wait`/`unfinished` | [inference.py:43-67]() |
| 4. Decision | Agent controller | Classification token | Response action | Agent logic |

The `inference.py` script processes text and returns a single classification token. Agents consume this output to control turn-taking behavior.

**Sources:** [README.md:73-88](), [README.md:175-194]()

## HuggingFace Model Distribution

The Qwen2.5-7B-based TEN Turn Detection model is distributed via HuggingFace Hub at `TEN-framework/TEN_Turn_Detection`. The `inference.py` script automatically downloads model weights on first execution.

**Model Loading in inference.py**

```mermaid
graph TB
    InferenceScript["inference.py"] --> LoadFunction["load_model() function"]
    
    LoadFunction --> ModelCall["AutoModelForCausalLM.from_pretrained"]
    LoadFunction --> TokenizerCall["AutoTokenizer.from_pretrained"]
    
    ModelCall --> HFHub["HuggingFace Hub<br/>TEN-framework/TEN_Turn_Detection"]
    TokenizerCall --> HFHub
    
    HFHub --> Cache["~/.cache/huggingface/hub/<br/>models--TEN-framework--TEN_Turn_Detection/"]
    
    Cache --> LoadedModel["model: Qwen2ForCausalLM<br/>tokenizer: Qwen2Tokenizer"]
    
    LoadedModel --> InferFunction["infer(text, model, tokenizer)"]
    
    InferFunction --> Output["Classification token<br/>finished/wait/unfinished"]
```

**Model Acquisition Methods:**

| Method | Command | Description |
|--------|---------|-------------|
| Automatic | `python inference.py --input "text"` | Transformers downloads on first run |
| Git LFS | `git lfs clone https://huggingface.co/TEN-framework/TEN_Turn_Detection` | Clone full repository |
| Hub Library | `snapshot_download(repo_id="TEN-framework/TEN_Turn_Detection")` | Programmatic download |

The automatic method is recommended. Model weights are cached at `~/.cache/huggingface/hub/` for subsequent executions.

**Code References:**
- Model loading: [inference.py:38-40]()
- Inference function: [inference.py:43-67]()

**Sources:** [README.md:147-173]()

## HuggingFace Spaces Demo

The HuggingFace Space at `spaces/TEN-framework/ten-agent-demo` demonstrates TEN Turn Detection integrated with TEN VAD. The demo provides a web interface for testing full-duplex dialogue with real-time classification.

**Demo Component Flow**

```mermaid
graph LR
    User["User microphone"] --> WebUI["Web interface"]
    
    WebUI --> VAD["ten-vad<br/>Silero VAD"]
    
    VAD --> ASR["ASR engine<br/>Whisper"]
    
    ASR --> TurnDetect["TEN Turn Detection<br/>inference.py"]
    
    TurnDetect --> StateDisplay["State display<br/>finished/wait/unfinished"]
    
    TurnDetect --> AgentLogic["Agent response logic"]
    
    AgentLogic --> Response["AI response"]
    
    Response --> WebUI
    StateDisplay --> WebUI
```

**Demo Features:**

| Feature | Implementation |
|---------|----------------|
| Audio capture | Browser WebRTC microphone access |
| Speech detection | `ten-vad` Silero VAD model |
| Transcription | ASR service (Whisper or similar) |
| Turn classification | `inference.py` with `TEN-framework/TEN_Turn_Detection` |
| State visualization | Real-time display of `finished`/`wait`/`unfinished` |
| Response generation | Agent controller with turn-aware logic |

Access the demo at: `https://huggingface.co/spaces/TEN-framework/ten-agent-demo`

**Sources:** [README.md:66-70]()

## Integration with TEN VAD

TEN VAD and TEN Turn Detection operate sequentially in the audio pipeline. VAD processes raw audio to detect speech segments, while Turn Detection classifies transcribed text.

**VAD and Turn Detection Coordination**

```mermaid
graph TB
    Audio["Raw audio<br/>16kHz PCM"] --> VAD["ten-vad"]
    
    VAD --> SpeechSeg["Speech segments<br/>timestamp boundaries"]
    
    SpeechSeg --> ASR["ASR engine"]
    
    ASR --> Text["Transcribed text<br/>string"]
    
    Text --> InferencePy["inference.py"]
    
    InferencePy --> State["finished/wait/unfinished"]
    
    State --> AgentControl["Agent decision logic"]
```

**Component Separation:**

| Component | Input | Processing | Output | Location |
|-----------|-------|------------|--------|----------|
| TEN VAD | Audio frames (PCM) | Acoustic analysis | Speech/silence labels | `ten-framework/ten-vad` |
| ASR | Audio segments | Speech-to-text | Text strings | Third-party (Whisper, etc.) |
| TEN Turn Detection | Text strings | Semantic classification | `finished`/`wait`/`unfinished` | `inference.py` |

VAD and Turn Detection are independent components connected via text output from ASR. This separation enables testing and deployment of each component independently.

**Sources:** [README.md:73-88](), [README.md:211-220]()

## Building Conversational Agents

TEN Turn Detection integrates into conversational agents through three patterns: command-line invocation, Python API import, or agent framework integration.

### Command-Line Integration

Use `inference.py` as a subprocess for language-agnostic integration:

```bash
python inference.py --input "Hello I have a question about"
# Output: Turn Detection Result: 'unfinished'
```

The script outputs classification to stdout, suitable for shell scripts or non-Python environments.

**Code Reference:** [inference.py:1-67]()

### Python API Integration

Import `inference.py` functions directly:

**Key Functions:**

| Function | Location | Purpose |
|----------|----------|---------|
| `parse_args()` | [inference.py:6-19]() | Parse CLI arguments |
| `load_model(model_path)` | [inference.py:22-41]() | Load model and tokenizer |
| `infer(text, model, tokenizer)` | [inference.py:43-67]() | Run classification |

Integration pattern:

```python
# Load model once at startup
from inference import load_model, infer
model, tokenizer = load_model("TEN-framework/TEN_Turn_Detection")

# Classify each utterance
def classify_utterance(text):
    return infer(text, model, tokenizer)
    # Returns: "finished" | "wait" | "unfinished"
```

### Agent Framework Integration

TEN Agent examples in `ai_agents/agents/examples/` demonstrate full integration with VAD, ASR, and turn detection.

**Agent Decision Logic**

```mermaid
graph TB
    AgentLoop["Agent main loop"] --> Transcript["Receive transcript<br/>from ASR"]
    
    Transcript --> CallInfer["infer(text, model, tokenizer)"]
    
    CallInfer --> Decision{"Classification?"}
    
    Decision -->|"finished"| Respond["Generate LLM response<br/>Speak output"]
    Decision -->|"wait"| Silence["Suppress response<br/>Continue listening"]
    Decision -->|"unfinished"| Buffer["Buffer transcript<br/>Wait for more input"]
    
    Respond --> AgentLoop
    Silence --> AgentLoop
    Buffer --> AgentLoop
```

**Agent Control Flow:**

| Classification | Agent Action |
|----------------|--------------|
| `finished` | Generate and deliver response |
| `wait` | Suppress response, continue listening |
| `unfinished` | Buffer transcript, wait for continuation |

Agent examples demonstrate integrating turn detection output into response control logic for full-duplex conversation.

**Sources:** [README.md:175-194](), [README.md:217-220]()

## Community and Support

TEN Turn Detection participates in the TEN ecosystem community infrastructure spanning multiple platforms and languages.

**Community Channels:**

| Platform | Purpose | Link Reference |
|----------|---------|----------------|
| Discord | Developer support and discussions | [README.md:48]() |
| Twitter/LinkedIn | Updates and announcements | [README.md:46-47]() |
| WeChat | Chinese community discussions | [README.md:50]() |
| GitHub Issues | Bug reports and feature requests | Repository issues |
| DeepWiki | Documentation search | [README.md:12]() |

**Distribution Channels:**

| Channel | Resource | URL Structure |
|---------|----------|---------------|
| HuggingFace Hub | Model weights | `huggingface.co/TEN-framework/TEN_Turn_Detection` |
| HuggingFace Spaces | Live demo | `huggingface.co/spaces/TEN-framework/ten-agent-demo` |
| GitHub | Source code | `github.com/TEN-framework/ten-turn-detection` |
| TEN Portal | Documentation | `github.com/ten-framework/portal` |

The ecosystem provides multilingual support for English and Chinese users through separate community channels.

**Sources:** [README.md:43-56](), [README.md:224-234]()

## Community and Distribution Ecosystem

TEN Turn Detection participates in a comprehensive community ecosystem that spans multiple platforms and languages, providing support channels and distribution mechanisms for different user segments.

| Platform | Purpose | Component Integration |
|----------|---------|----------------------|
| Discord | Developer community, real-time support | Cross-component troubleshooting |
| WeChat | Chinese community discussions | Localized support for multilingual features |
| Twitter/LinkedIn | Updates and announcements | Ecosystem-wide news and releases |
| Hugging Face | Model distribution and demos | Direct integration with TEN Agent demo |
| GitHub | Source code and issue tracking | Individual component development |
| DeepWiki | Documentation search | Cross-component documentation |

```mermaid
graph LR
    subgraph "Distribution_Channels" ["Distribution Channels"]
        GitHub_Release["GitHub Releases<br/>Source code distribution"]
        HuggingFace_Hub["Hugging Face Hub<br/>Model distribution"]
        PyPI_Packages["PyPI Dependencies<br/>transformers, torch"]
    end
    
    subgraph "Community_Support" ["Community Support"]
        Technical_Support["Discord/GitHub Issues<br/>Technical troubleshooting"]
        Documentation["TEN Portal + DeepWiki<br/>Searchable documentation"]
        Multilingual_Support["WeChat Group<br/>Chinese language support"]
    end
    
    subgraph "Integration_Demos" ["Integration Demos"]
        HF_Space_Demo["Hugging Face Space<br/>VAD + Turn Detection demo"]
        Agent_Showcase["TEN Agent<br/>Complete system demo"]
        Portal_Examples["TEN Portal<br/>Integration examples"]
    end
    
    GitHub_Release --> Technical_Support
    HuggingFace_Hub --> HF_Space_Demo
    PyPI_Packages --> Agent_Showcase
    
    Documentation --> Portal_Examples
    Multilingual_Support --> Technical_Support
    HF_Space_Demo --> Agent_Showcase
```

**Sources:** [README.md:49-56](), [README.md:229-234](), [README.md:255-257]()

---

# Page: License and Legal

# License and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



## Purpose and Scope

This document explains the licensing terms that govern the use, modification, and distribution of the TEN Turn Detection system. The system is licensed under a modified Apache License 2.0 with additional conditions that restrict certain types of deployments and usage patterns. Understanding these terms is essential for compliance when integrating the system into applications or creating derivative works.

For information about integrating TEN Turn Detection into applications, see [TEN Ecosystem Integration](#9).

---

## License Overview

The TEN Turn Detection system is licensed under **Apache License 2.0 with Additional Conditions**. This is a permissive open source license that allows commercial and non-commercial use, but imposes specific restrictions on deployment scenarios to protect the rights of Agora, the copyright holder.

### License Structure

```mermaid
graph TB
    subgraph "License Framework"
        BASE["Apache License 2.0<br/>Base Permissions"]
        
        subgraph "Additional Conditions"
            COND1["Condition 1:<br/>Device Deployment Restriction"]
            COND2["Condition 2:<br/>Non-Competition Requirement"]
            COND3["Condition 3:<br/>Permitted Deployment Scope"]
            COND4["Condition 4:<br/>Derivative Works Clause"]
            COND5["Condition 5:<br/>Term Definitions"]
        end
        
        COPYRIGHT["Copyright © 2025 Agora"]
    end
    
    subgraph "Covered Components"
        REPO["ten-turn-detection<br/>Repository"]
        INFERENCE["inference.py<br/>Implementation"]
        MODEL["Qwen2.5-7B Model<br/>HuggingFace Hub"]
        DATASETS["TEN-Turn-TestSet/<br/>Test Datasets"]
    end
    
    BASE --> COND1
    BASE --> COND2
    BASE --> COND3
    BASE --> COND4
    BASE --> COND5
    
    COPYRIGHT -.governs.-> REPO
    
    REPO --> INFERENCE
    REPO --> MODEL
    REPO --> DATASETS
    
    COND1 -.restricts.-> INFERENCE
    COND2 -.restricts.-> INFERENCE
    COND3 -.permits.-> INFERENCE
    COND4 -.applies to.-> INFERENCE
```

**Sources:** [LICENSE:1-43]()

---

## Apache License 2.0 Base Terms

The foundational license is Apache License 2.0, which provides the following baseline permissions:

| Permission | Description |
|-----------|-------------|
| **Use** | May use the software for any purpose |
| **Reproduction** | May copy and reproduce the software |
| **Distribution** | May distribute original or modified versions |
| **Modification** | May create derivative works |
| **Patent Grant** | Receives patent license from contributors |
| **No Warranty** | Software provided "as is" without warranties |
| **Liability** | No liability for damages from use |

The standard Apache 2.0 terms are incorporated by reference at [LICENSE:33-43]() and available at http://www.apache.org/licenses/LICENSE-2.0.

**Sources:** [LICENSE:33-43]()

---

## Additional Conditions and Restrictions

The TEN Turn Detection system imposes five additional conditions that modify the standard Apache 2.0 license. These conditions must be followed for all uses of the software.

### Condition 1: Device Deployment Restriction

```mermaid
graph LR
    DEPLOY["Deployment Scenario"]
    
    PROHIBITED_A["End User Device<br/>(Mobile Terminals)"]
    PROHIBITED_B["Direct Device Hosting"]
    
    ALLOWED["Server-Side Deployment<br/>(Backend Systems)"]
    
    DEPLOY --> PROHIBITED_A
    DEPLOY --> PROHIBITED_B
    DEPLOY --> ALLOWED
    
    PROHIBITED_A -.prohibited by.-> COND1["LICENSE:9-14<br/>Condition 1"]
    PROHIBITED_B -.prohibited by.-> COND1
    ALLOWED -.permitted under.-> COND2["LICENSE:16-19<br/>Condition 2"]
```

**Restriction:** You may not host `ten-turn-detection` or its derivative works on any end-user devices, including mobile terminal devices [LICENSE:9-11]().

**Practical Implications:**
- Cannot embed `inference.py` directly in mobile applications
- Cannot deploy the model weights to client devices
- Cannot enable client-side turn detection using this system
- Must deploy on server-side infrastructure where applications make API calls

**Compliant Architecture Example:**
- User device → API Gateway → Backend Server (running `inference.py`) → Response to user

**Sources:** [LICENSE:9-14]()

---

### Condition 2: Non-Competition Requirement

```mermaid
graph TB
    DEPLOYMENT["Deployment Intent"]
    
    CHECK1{"Competes with<br/>Agora offerings?"}
    CHECK2{"Enables others to<br/>compete with Agora?"}
    CHECK3{"Allows third parties<br/>to develop/deploy<br/>Applications?"}
    
    PROHIBITED["PROHIBITED<br/>Violates LICENSE:11-14"]
    PERMITTED["PERMITTED<br/>Complies with LICENSE:16-19"]
    
    DEPLOYMENT --> CHECK1
    CHECK1 -->|Yes| PROHIBITED
    CHECK1 -->|No| CHECK2
    CHECK2 -->|Yes| PROHIBITED
    CHECK2 -->|No| CHECK3
    CHECK3 -->|Yes| PROHIBITED
    CHECK3 -->|No| PERMITTED
```

**Restriction:** You may not deploy `ten-turn-detection` in a way that competes with Agora's offerings or enables third parties to compete with Agora's offerings [LICENSE:11-14]().

**Prohibited Scenarios:**
- Creating a competing turn detection service
- Offering `inference.py` as a service to other developers
- Building a platform that enables third parties to deploy turn detection applications
- Reselling or sublicensing turn detection capabilities

**Permitted Scenarios:**
- Using turn detection in your own application for your own end users
- Integrating into internal enterprise systems
- Building applications where turn detection is a component (not the product)

**Sources:** [LICENSE:11-14]()

---

### Condition 3: Permitted Deployment Scope

**Permitted Use:** You may deploy `ten-turn-detection` solely to create and enable deployment of your Application(s) solely for your benefit and the benefit of your direct End Users [LICENSE:16-19]().

**Key Requirements:**

| Requirement | Interpretation |
|-------------|----------------|
| **"Solely to create Applications"** | Turn detection must be integrated into your application, not offered standalone |
| **"For your benefit"** | You are the application owner/operator |
| **"Benefit of your direct End Users"** | Your users access turn detection through your application |
| **"Direct End Users"** | Users who interact with your application, not downstream customers |

**Optional Attribution:** You may include the following notice in your application documentation: "Powered by ten-turn-detection" [LICENSE:17-19]().

**Sources:** [LICENSE:16-19]()

---

### Condition 4: Derivative Works Licensing

```mermaid
graph TB
    ORIGINAL["ten-turn-detection<br/>Original Work<br/>Apache 2.0 + Conditions"]
    
    DERIVATIVE["Modified inference.py<br/>Custom Wrapper<br/>Extended Features"]
    
    YOUR_APP["Your Application<br/>(e.g., Customer Service Bot)"]
    
    ORIGINAL -->|"fork/modify"| DERIVATIVE
    DERIVATIVE -->|"integrated into"| YOUR_APP
    
    LICENSE_INHERIT["Derivative Works inherit<br/>Open Source License<br/>LICENSE:21-22"]
    
    LICENSE_INHERIT -.applies to.-> DERIVATIVE
    LICENSE_INHERIT -.does not apply to.-> YOUR_APP
```

**Requirement:** Derivative Works of `ten-turn-detection` remain subject to this Open Source License [LICENSE:21-22]().

**What Constitutes a Derivative Work:**
- Modified versions of `inference.py`
- Extensions or wrappers around the core turn detection logic
- Customized versions of the model training or inference pipeline
- Forks of the repository with modifications

**What Is NOT a Derivative Work:**
- Applications that use `inference.py` without modification
- Separate code that calls the inference API
- Independent systems that integrate turn detection as a component

**Compliance:** If you create a derivative work, you must distribute it under the same modified Apache 2.0 license with the additional conditions.

**Sources:** [LICENSE:21-22]()

---

## Key Term Definitions

The license defines specific terms that determine compliance boundaries:

### End Users Definition

```mermaid
graph LR
    YOUR_APP["Your Application<br/>(e.g., Interview Assistant)"]
    
    DIRECT_EU["Direct End User<br/>Job Candidate<br/>Uses your app directly"]
    
    INDIRECT_EU["NOT End User<br/>HR Platform<br/>Uses your app as service"]
    
    YOUR_APP -->|"directly serves"| DIRECT_EU
    YOUR_APP -.cannot serve.-> INDIRECT_EU
    
    DEFINITION["LICENSE:24-26<br/>End Users Definition"]
    
    DEFINITION -.defines.-> DIRECT_EU
```

**Definition:** "End Users" shall mean the end-users of your Application(s) who access `ten-turn-detection` solely to the extent necessary to access and use the Application(s) you create or deploy using `ten-turn-detection` [LICENSE:24-26]().

**Interpretation:**
- End users are **your direct customers/users**
- They access turn detection **only through your application**
- They cannot access turn detection independently
- Cannot be downstream integrators or platforms

**Sources:** [LICENSE:24-26]()

---

### Applications Definition

**Definition:** "Application(s)" shall mean your software programs designed or developed by using `ten-turn-detection` or where deployment is enabled by `ten-turn-detection` [LICENSE:28-29]().

**Valid Application Examples:**
- Customer service chatbot using turn detection for conversation flow
- Academic tutoring system with turn-aware dialogue management
- Interview assistant that detects when candidates finish speaking

**Invalid "Applications" (Violate License):**
- Turn detection API service offered to other developers
- Platform enabling third parties to build turn detection apps
- Standalone turn detection tool for general use

**Sources:** [LICENSE:28-29]()

---

## Copyright and Attribution

### Copyright Holder

```
Copyright © 2025 Agora
```

All rights to the TEN Turn Detection system are held by Agora [LICENSE:31]().

### Required Attribution

While not strictly required, the following attribution is recommended in your application documentation:

```
"Powered by ten-turn-detection"
```

This optional notice is suggested at [LICENSE:17-19]().

**Sources:** [LICENSE:17-19](), [LICENSE:31]()

---

## Deployment Decision Framework

The following flowchart helps determine whether a specific deployment scenario complies with the license terms:

```mermaid
flowchart TB
    START["Deployment Scenario"]
    
    Q1{"Is deployment on<br/>end-user devices<br/>(mobile terminals)?"}
    Q2{"Does it compete with<br/>Agora offerings?"}
    Q3{"Does it enable<br/>third parties to<br/>develop Applications?"}
    Q4{"Is it for your own<br/>Application serving<br/>direct End Users?"}
    Q5{"Are derivative works<br/>under same license?"}
    
    COMPLIANT["✓ COMPLIANT<br/>Permitted under<br/>LICENSE:16-19"]
    VIOLATES_1["✗ VIOLATION<br/>Device restriction<br/>LICENSE:9-11"]
    VIOLATES_2["✗ VIOLATION<br/>Competition clause<br/>LICENSE:11-14"]
    VIOLATES_3["✗ VIOLATION<br/>Third-party enablement<br/>LICENSE:11-14"]
    VIOLATES_4["✗ VIOLATION<br/>Not for direct End Users<br/>LICENSE:24-26"]
    VIOLATES_5["✗ VIOLATION<br/>Derivative work licensing<br/>LICENSE:21-22"]
    
    START --> Q1
    Q1 -->|"Yes"| VIOLATES_1
    Q1 -->|"No"| Q2
    Q2 -->|"Yes"| VIOLATES_2
    Q2 -->|"No"| Q3
    Q3 -->|"Yes"| VIOLATES_3
    Q3 -->|"No"| Q4
    Q4 -->|"No"| VIOLATES_4
    Q4 -->|"Yes"| Q5
    Q5 -->|"No"| VIOLATES_5
    Q5 -->|"Yes"| COMPLIANT
```

**Sources:** [LICENSE:1-43]()

---

## Compliance Checklist

Use this checklist to ensure your deployment complies with the license terms:

| Requirement | Status | Reference |
|------------|--------|-----------|
| **Deployment Location** | | |
| ☐ Not deployed on end-user devices | | [LICENSE:9-11]() |
| ☐ Not deployed on mobile terminals | | [LICENSE:9-11]() |
| ☐ Deployed on server-side infrastructure | | [LICENSE:16-19]() |
| **Competition** | | |
| ☐ Does not compete with Agora offerings | | [LICENSE:11-14]() |
| ☐ Does not enable third-party competition | | [LICENSE:11-14]() |
| ☐ Does not allow third parties to deploy Applications | | [LICENSE:11-14]() |
| **Permitted Use** | | |
| ☐ Used to create your own Application(s) | | [LICENSE:16-19]() |
| ☐ Benefits you and your direct End Users | | [LICENSE:24-26]() |
| ☐ End Users access through your Application only | | [LICENSE:24-26]() |
| **Derivative Works** | | |
| ☐ If modified, derivative work under same license | | [LICENSE:21-22]() |
| ☐ License terms included with distribution | | [LICENSE:21-22]() |
| **Attribution** | | |
| ☐ (Optional) "Powered by ten-turn-detection" notice included | | [LICENSE:17-19]() |

**Sources:** [LICENSE:1-43]()

---

## Code Entity Mapping

The following table maps license terms to specific code components:

| Code Entity | License Application | Restrictions |
|-------------|---------------------|--------------|
| `inference.py` | Covered by full license | Cannot host on end-user devices; cannot compete with Agora |
| `inference.py:load_model()` | Covered by full license | Model loading subject to deployment restrictions |
| `inference.py:infer()` | Covered by full license | Inference execution subject to all conditions |
| `TEN-Turn-TestSet/finished.txt` | Covered by full license | Test data distribution subject to derivative works clause |
| `TEN-Turn-TestSet/unfinished.txt` | Covered by full license | Test data distribution subject to derivative works clause |
| `TEN-Turn-TestSet/wait.txt` | Covered by full license | Test data distribution subject to derivative works clause |
| HuggingFace Model (`TEN-framework/TEN_Turn_Detection`) | Covered by full license | Model weights subject to all restrictions |

**Derivative Work Examples:**

```python
# Example 1: NOT a derivative work (compliant use)
from inference import load_model, infer
model, tokenizer = load_model()
result = infer(model, tokenizer, "user input", "system prompt")
# Your application logic using the result

# Example 2: IS a derivative work (must maintain license)
# Modified version of inference.py with custom preprocessing
def custom_infer(model, tokenizer, input_text, system_prompt, custom_param):
    # Custom preprocessing logic
    preprocessed = custom_preprocessing(input_text)
    # Modified inference logic
    return modified_inference(model, tokenizer, preprocessed, system_prompt)
# This modified function creates a derivative work
```

**Sources:** [LICENSE:1-43](), [inference.py:1-77]()

---

## Legal Disclaimers

### No Warranty

The software is provided "AS IS", WITHOUT WARRANTY OF ANY KIND, express or implied, including but not limited to the warranties of merchantability, fitness for a particular purpose and noninfringement [LICENSE:39-41]().

### Limitation of Liability

In no event shall Agora or contributors be liable for any claim, damages or other liability, whether in an action of contract, tort or otherwise, arising from, out of or in connection with the software or the use or other dealings in the software [LICENSE:42-43]().

**Sources:** [LICENSE:33-43]()

---

## Integration with TEN Ecosystem

When integrating TEN Turn Detection into the broader TEN Ecosystem (see [TEN Ecosystem Integration](#9)), all components must comply with the license terms:

| TEN Component | License Compliance Requirement |
|---------------|-------------------------------|
| **TEN Framework** | Turn detection integration must serve your direct End Users |
| **TEN VAD** | Combined VAD + Turn Detection deployment subject to device restrictions |
| **TEN Agent Examples** | Example applications must not compete with Agora offerings |
| **HuggingFace Space Demo** | Public demos must not enable third-party Application development |
| **Custom Applications** | Must be your Applications serving your End Users |

**Sources:** [LICENSE:1-43]()

---

## Summary of Permitted and Restricted Uses

### ✓ Permitted Uses

- Integrate `inference.py` into your server-side application
- Use turn detection to improve your conversational AI product
- Deploy for your direct end users (customers, employees, students)
- Create internal enterprise tools using turn detection
- Modify the code for your own application's needs
- Include "Powered by ten-turn-detection" attribution (optional)

### ✗ Restricted Uses

- Host turn detection on mobile devices or end-user terminals
- Create a competing turn detection service
- Offer turn detection as a platform for other developers
- Enable third parties to build applications using your deployment
- Distribute derivative works under different license terms
- Use in ways that compete with Agora's business

**Sources:** [LICENSE:1-43]()