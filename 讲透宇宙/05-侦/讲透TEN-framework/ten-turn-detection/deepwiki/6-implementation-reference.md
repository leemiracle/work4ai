<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-turn-detection · page 6 Implementation Reference · fetched 2026-11-25 -->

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

