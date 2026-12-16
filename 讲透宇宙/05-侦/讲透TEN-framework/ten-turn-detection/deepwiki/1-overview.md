<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-turn-detection · page 1 Overview · fetched 2026-11-25 -->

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

