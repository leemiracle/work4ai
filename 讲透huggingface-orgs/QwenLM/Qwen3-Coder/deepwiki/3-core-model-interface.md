<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-Coder · page 3 Core Model Interface · fetched 2026-11-18 -->

# Core Model Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/Qwen2.5-Coder-Instruct-stream.py](examples/Qwen2.5-Coder-Instruct-stream.py)
- [examples/Qwen2.5-Coder-Instruct.md](examples/Qwen2.5-Coder-Instruct.md)
- [examples/Qwen2.5-Coder-Instruct.py](examples/Qwen2.5-Coder-Instruct.py)
- [examples/Qwen2.5-Coder-fim.py](examples/Qwen2.5-Coder-fim.py)
- [examples/Qwen2.5-Coder-repolevel-fim.py](examples/Qwen2.5-Coder-repolevel-fim.py)
- [examples/Qwen2.5-Coder-repolevel.py](examples/Qwen2.5-Coder-repolevel.py)
- [examples/Qwen2.5-Coder.md](examples/Qwen2.5-Coder.md)
- [examples/Qwen2.5-Coder.py](examples/Qwen2.5-Coder.py)

</details>



This document covers the primary interface for interacting with Qwen3-Coder models through the Hugging Face transformers library. The Core Model Interface provides standardized methods for model loading, text generation, and specialized code completion tasks including Fill-in-the-Middle (FIM) and repository-level completion.

For information about fine-tuning these models, see [Fine-tuning and Training](#5). For evaluation and benchmarking, see [Evaluation Framework](#6). For practical application examples, see [Examples and Applications](#4).

## Interface Architecture

The Core Model Interface is built on the transformers library's standard components, providing a unified API across all Qwen3-Coder model variants.

### Primary Interface Flow

```mermaid
flowchart TD
    subgraph "User Input Layer"
        A[prompt_text]
        B[messages_list]
        C[fim_formatted_input]
        D[repo_structured_input]
    end
    
    subgraph "Transformers Interface"
        E["AutoTokenizer.from_pretrained()"]
        F["AutoModelForCausalLM.from_pretrained()"]
        G["tokenizer.apply_chat_template()"]
        H["tokenizer([text], return_tensors='pt')"]
        I["model.generate()"]
        J["tokenizer.batch_decode()"]
    end
    
    subgraph "Model Output"
        K[generated_tokens]
        L[decoded_text]
    end
    
    A --> E
    B --> G
    C --> H
    D --> H
    E --> H
    F --> I
    G --> H
    H --> I
    I --> K
    K --> J
    J --> L
```

Sources: [README.md:70-102](), [examples/Qwen2.5-Coder-Instruct.py:1-37]()

### Model Variants and Loading

Qwen3-Coder supports multiple model variants with consistent interface patterns:

| Model Variant | Type | Context Length | Usage Pattern |
|---------------|------|----------------|---------------|
| `Qwen3-Coder-480B-A35B-Instruct` | Instruction-tuned | 256K | Chat, function calling |
| `Qwen3-Coder-30B-A3B-Instruct` | Instruction-tuned | 256K | Chat, general coding |
| `Qwen2.5-Coder-32B` | Base model | 32K | Code completion, FIM |
| `Qwen2.5-Coder-32B-Instruct` | Instruction-tuned | 32K | Chat, instruction following |

All models use the same loading pattern through `AutoModelForCausalLM.from_pretrained()` and `AutoTokenizer.from_pretrained()`.

Sources: [README.md:50-55](), [examples/Qwen2.5-Coder-Instruct.py:5-7]()

## Generation Modes and Special Tokens

The interface supports multiple specialized generation modes through special token sequences:

### Token-based Mode Selection

```mermaid
flowchart LR
    subgraph "Input Processing"
        A[raw_input]
        B["Chat Format<br/>apply_chat_template()"]
        C["FIM Format<br/><fim_prefix><fim_suffix><fim_middle>"]
        D["Repo Format<br/><repo_name><file_sep>"]
    end
    
    subgraph "Token Sequences"
        E["chat_tokens<br/>messages -> ChatML"]
        F["fim_tokens<br/>151663,151661,151662"]
        G["repo_tokens<br/>special_repo_tokens"]
    end
    
    subgraph "Generation Parameters"
        H["model.generate()<br/>max_new_tokens<br/>eos_token_id<br/>do_sample"]
    end
    
    subgraph "Output Processing"
        I["generated_ids"]
        J["tokenizer.batch_decode()"]
        K[final_output]
    end
    
    A --> B
    A --> C
    A --> D
    B --> E
    C --> F
    D --> G
    E --> H
    F --> H
    G --> H
    H --> I
    I --> J
    J --> K
```

Sources: [README.md:118-161](), [examples/Qwen2.5-Coder-fim.py:8-25](), [examples/Qwen2.5-Coder-repolevel.py:9-82]()

### Special Token Definitions

The interface uses specific token IDs for controlling generation behavior:

| Token Type | Token String | Token IDs | Purpose |
|------------|--------------|-----------|---------|
| FIM Prefix | `<|fim_prefix|>` | 151663 | Start of prefix context |
| FIM Suffix | `<|fim_suffix|>` | 151661 | Start of suffix context |
| FIM Middle | `<|fim_middle|>` | 151662 | Generation point |
| Repository | `<|repo_name|>` | - | Repository identifier |
| File Separator | `<|file_sep|>` | - | File boundary marker |
| EOS Tokens | Various | 151659, 151661, 151662, 151663, 151664, 151643, 151645 | Generation termination |

Sources: [examples/Qwen2.5-Coder-fim.py:18](), [examples/Qwen2.5-Coder-repolevel-fim.py:96](), [README.md:155]()

## Core Interface Components

### Model and Tokenizer Initialization

The standard initialization pattern used across all model variants:

```python
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(
    model_name,
    torch_dtype="auto",
    device_map="auto"
)
```

Key configuration parameters:
- `torch_dtype="auto"` - Automatic precision selection
- `device_map="auto"` - Automatic multi-GPU distribution
- `.eval()` - Sets model to evaluation mode

Sources: [README.md:75-80](), [examples/Qwen2.5-Coder-Instruct.py:5-7]()

### Generation Pipeline

The generation process follows a consistent pattern:

1. **Input Tokenization**: Convert text to tokens using `tokenizer([text], return_tensors="pt")`
2. **Generation**: Call `model.generate()` with appropriate parameters
3. **Decoding**: Extract and decode new tokens using `tokenizer.batch_decode()`

Critical generation parameters:
- `max_new_tokens` - Controls output length
- `eos_token_id` - Specifies termination tokens
- `do_sample` - Controls deterministic vs. stochastic generation

Sources: [examples/Qwen2.5-Coder-fim.py:17-25](), [README.md:91-101]()

### Chat Template Integration

For instruction-tuned models, the `apply_chat_template()` method converts message lists to model input format:

```python
messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": user_prompt}
]
text = tokenizer.apply_chat_template(
    messages,
    tokenize=False,
    add_generation_prompt=True
)
```

The `add_generation_prompt=True` parameter adds the `<|im_start|>assistant\n` prompt for response generation.

Sources: [README.md:83-90](), [examples/Qwen2.5-Coder-Instruct.py:13-22]()

## Specialized Completion Modes

### Fill-in-the-Middle (FIM) Mode

FIM mode enables code insertion within existing code contexts using a three-part token structure:

Input format: `<|fim_prefix|>prefix_code<|fim_suffix|>suffix_code<|fim_middle|>`

The model generates the missing code segment between the prefix and suffix contexts. This mode is essential for IDE integrations and code completion tasks.

Sources: [README.md:117-139](), [examples/Qwen2.5-Coder-fim.py:8-15]()

### Repository-level Completion

Repository-level completion provides multi-file context understanding through structured input formatting:

```
<|repo_name|>repository_name
<|file_sep|>file_path1
file_content1
<|file_sep|>file_path2  
file_content2
```

This enables cross-file code understanding and generation with awareness of project structure and dependencies.

Sources: [examples/Qwen2.5-Coder-repolevel.py:9-73](), [examples/Qwen2.5-Coder.md:70-82]()

### Combined FIM and Repository Mode

The interface supports combining repository context with FIM completion by incorporating FIM tokens within the repository structure:

```
<|repo_name|>repository_name
<|file_sep|>context_file1
context_content
<|file_sep|>target_file
<|fim_prefix|>prefix<|fim_suffix|>suffix<|fim_middle|>
```

This provides the most comprehensive code understanding for complex completion tasks.

Sources: [examples/Qwen2.5-Coder-repolevel-fim.py:10-91]()

## Integration Points

### Streaming Generation

The interface supports both `TextStreamer` and `TextIteratorStreamer` for real-time output:

- `TextStreamer` - Direct console output
- `TextIteratorStreamer` - Queue-based iteration for downstream applications

Sources: [examples/Qwen2.5-Coder-Instruct-stream.py:25-35](), [examples/Qwen2.5-Coder-Instruct.md:82-99]()

### VLLM Integration  

The transformers interface integrates with VLLM for high-throughput serving through `SamplingParams` and batch processing capabilities.

Sources: [examples/Qwen2.5-Coder.md:321-346]()

### Training Pipeline Integration

The Core Model Interface serves as the foundation for fine-tuning workflows, providing the model loading and tokenization components used in SFT and DPO training pipelines.

This interface layer abstracts the complexity of different model variants while maintaining consistent access patterns across all Qwen3-Coder capabilities, making it the primary entry point for both development and production usage.

---

