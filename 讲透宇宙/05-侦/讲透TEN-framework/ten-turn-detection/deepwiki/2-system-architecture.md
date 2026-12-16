<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-turn-detection · page 2 System Architecture · fetched 2026-11-25 -->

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

