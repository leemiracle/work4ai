<!-- source: DeepWiki mcp.deepwiki.com · repo meta-llama/llama-models · page 7 Command Line Scripts · fetched 2026-11-26 -->

# Command Line Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/llama3/scripts/chat_completion.py](models/llama3/scripts/chat_completion.py)
- [models/llama3/scripts/completion.py](models/llama3/scripts/completion.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This document covers the command line scripts provided by the llama-models repository for interacting with Llama models. These scripts provide convenient entry points for text generation, chat completion, and multimodal tasks without requiring direct Python API usage.

For information about the underlying generation APIs and model loading, see [Model Loading and Generation](#6). For details about prompt formatting used by these scripts, see [Prompt Formats](#8).

## Overview

The repository provides six main CLI scripts that are automatically installed as system commands when the package is installed. These scripts offer standardized interfaces for different generation tasks across Llama model versions.

## Available Scripts

### Script Entry Points

The CLI scripts are defined as console entry points in the package configuration:

| Script Name | Module Path | Purpose |
|-------------|-------------|---------|
| `example_chat_completion` | `llama_models.scripts.example_chat_completion:main` | Basic chat completion interface |
| `example_text_completion` | `llama_models.scripts.example_text_completion:main` | Basic text completion interface |
| `multimodal_example_chat_completion` | `llama_models.scripts.multimodal_example_chat_completion:main` | Chat completion with image support |
| `multimodal_example_text_completion` | `llama_models.scripts.multimodal_example_text_completion:main` | Text completion with image support |
| `llama4_chat_completion` | `llama_models.llama4.scripts.chat_completion:main` | Llama 4 specific chat completion |
| `llama4_completion` | `llama_models.llama4.scripts.completion:main` | Llama 4 specific text completion |

Sources: [pyproject.toml:27-33]()

### Script Architecture

```mermaid
graph TB
    subgraph "CLI Entry Points"
        CC["example_chat_completion"]
        TC["example_text_completion"]
        MCC["multimodal_example_chat_completion"]
        MTC["multimodal_example_text_completion"]
        L4CC["llama4_chat_completion"]
        L4C["llama4_completion"]
    end
    
    subgraph "Core Functions"
        MAIN["main()"]
        RUN_MAIN["run_main()"]
        FIRE["fire.Fire()"]
    end
    
    subgraph "Model Systems"
        LLAMA3["Llama3.build()"]
        LLAMA4["Llama4 generation"]
        DEVICE["get_device()"]
    end
    
    subgraph "Generation APIs"
        CHAT_COMP["chat_completion()"]
        COMPLETION["completion()"]
        TOKEN_RES["token_results"]
    end
    
    CC --> MAIN
    TC --> MAIN
    MCC --> MAIN
    MTC --> MAIN
    L4CC --> MAIN
    L4C --> MAIN
    
    MAIN --> FIRE
    FIRE --> RUN_MAIN
    RUN_MAIN --> DEVICE
    RUN_MAIN --> LLAMA3
    RUN_MAIN --> LLAMA4
    
    LLAMA3 --> CHAT_COMP
    LLAMA3 --> COMPLETION
    LLAMA4 --> CHAT_COMP
    LLAMA4 --> COMPLETION
    
    CHAT_COMP --> TOKEN_RES
    COMPLETION --> TOKEN_RES
```

Sources: [models/llama3/scripts/chat_completion.py:120-125](), [models/llama3/scripts/completion.py:92-97](), [pyproject.toml:27-33]()

## Common Parameters

All CLI scripts share common parameters for model configuration and generation control:

### Model Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `ckpt_dir` | str | Required | Path to model checkpoint directory |
| `max_seq_len` | int | 512 | Maximum sequence length for generation |
| `max_batch_size` | int | 4 | Maximum batch size for processing |
| `world_size` | Optional[int] | None | Number of GPUs for distributed inference |
| `quantization_mode` | Optional[str] | None | Quantization mode (e.g., "fp8", "int4") |

### Generation Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `temperature` | float | 0.6 | Sampling temperature for randomness control |
| `top_p` | float | 0.9 | Nucleus sampling probability threshold |
| `max_gen_len` | int | max_seq_len | Maximum length of generated text |

Sources: [models/llama3/scripts/chat_completion.py:37-45](), [models/llama3/scripts/completion.py:38-46]()

## Device Detection and Configuration

### Automatic Device Selection

```mermaid
graph TD
    START["get_device()"]
    ENV_CHECK["Check DEVICE env var"]
    CUDA_CHECK["torch.cuda.is_available()"]
    XPU_CHECK["torch.xpu.is_available()"]
    
    ENV_SET["Return os.environ['DEVICE']"]
    CUDA_DEV["Return 'cuda'"]
    XPU_DEV["Return 'xpu'"]
    CPU_DEV["Return 'cpu'"]
    
    START --> ENV_CHECK
    ENV_CHECK -->|Set| ENV_SET
    ENV_CHECK -->|Not Set| CUDA_CHECK
    CUDA_CHECK -->|Available| CUDA_DEV
    CUDA_CHECK -->|Not Available| XPU_CHECK
    XPU_CHECK -->|Available| XPU_DEV
    XPU_CHECK -->|Not Available| CPU_DEV
```

The scripts automatically detect the best available compute device using the following priority:
1. Environment variable `DEVICE` if set
2. CUDA GPU if available
3. Intel XPU if available  
4. CPU as fallback

Sources: [models/llama3/scripts/chat_completion.py:27-35](), [models/llama3/scripts/completion.py:28-36]()

## Chat Completion Scripts

### Dialog Structure

Chat completion scripts process conversations as lists of `RawMessage` objects with different roles:

```mermaid
graph LR
    subgraph "Dialog Examples"
        D1["Single User Query"]
        D2["Multi-turn Conversation"]
        D3["System Prompt + User"]
        D4["Multimodal Input"]
    end
    
    subgraph "Message Components"
        ROLE["role: system|user|assistant"]
        CONTENT["content: str|List[RawTextItem|RawMediaItem]"]
        STOP["stop_reason: StopReason"]
    end
    
    subgraph "Processing Flow"
        BATCH["batch: List[Dialog]"]
        CHAT_API["generator.chat_completion()"]
        RESULTS["Iterator[List[TokenResult]]"]
    end
    
    D1 --> ROLE
    D2 --> ROLE
    D3 --> ROLE
    D4 --> ROLE
    ROLE --> CONTENT
    CONTENT --> STOP
    
    ROLE --> BATCH
    BATCH --> CHAT_API
    CHAT_API --> RESULTS
```

### Example Dialog Types

The chat completion scripts demonstrate several dialog patterns:

1. **Simple User Query**: Single message requesting information
2. **Multi-turn Conversation**: Assistant response followed by follow-up question
3. **System Prompt**: System message defining assistant behavior
4. **Multimodal Input**: Combined text and image content

Sources: [models/llama3/scripts/chat_completion.py:55-84]()

### Multimodal Support

Scripts automatically detect vision capabilities and include image examples:

```python
if generator.args.vision_chunk_size > 0:
    # Add image dialog example
```

Images are loaded as `RawMediaItem` objects with `BytesIO` data streams.

Sources: [models/llama3/scripts/chat_completion.py:85-99]()

## Text Completion Scripts

### Completion Content Types

Text completion scripts handle various input formats:

```mermaid
graph TD
    subgraph "Content Types"
        TEXT["Plain Text Strings"]
        INTERLEAVED["Interleaved Text + Media"]
        MEDIA["RawMediaItem Objects"]
    end
    
    subgraph "Processing"
        BATCH_PREP["Prepare batch: [content]"]
        COMPLETION_API["generator.completion()"]
        TOKEN_STREAM["Stream token results"]
        OUTPUT["Print generated text"]
    end
    
    TEXT --> BATCH_PREP
    INTERLEAVED --> BATCH_PREP
    MEDIA --> BATCH_PREP
    
    BATCH_PREP --> COMPLETION_API
    COMPLETION_API --> TOKEN_STREAM
    TOKEN_STREAM --> OUTPUT
```

### Example Completion Prompts

The completion scripts include diverse prompt examples:
- Sentence continuation
- Translation patterns
- Number sequences
- Creative prompts
- Multimodal descriptions (if vision enabled)

Sources: [models/llama3/scripts/completion.py:56-75]()

## Generation Flow and Output

### Token Streaming Process

```mermaid
graph LR
    subgraph "Generation Loop"
        START["Start Generation"]
        ITER["for token_results in generator"]
        GET_RESULT["result = token_results[0]"]
        CHECK_FINISH["if result.finished"]
        PRINT_TOKEN["print(result.text)"]
        CONTINUE["Continue Loop"]
        END_GEN["Break Loop"]
    end
    
    START --> ITER
    ITER --> GET_RESULT
    GET_RESULT --> CHECK_FINISH
    CHECK_FINISH -->|False| PRINT_TOKEN
    PRINT_TOKEN --> CONTINUE
    CONTINUE --> ITER
    CHECK_FINISH -->|True| END_GEN
```

All scripts use streaming generation with real-time token output:
1. Generator returns iterator over token results
2. Each result contains partial text and completion status
3. Text is printed immediately with colored output (`termcolor`)
4. Loop breaks when `result.finished` is True

Sources: [models/llama3/scripts/chat_completion.py:106-117](), [models/llama3/scripts/completion.py:79-90]()

## Usage Examples

### Basic Chat Completion
```bash
example_chat_completion --ckpt_dir /path/to/model --temperature 0.8 --max_seq_len 1024
```

### Text Completion with Quantization
```bash
example_text_completion --ckpt_dir /path/to/model --quantization_mode fp8 --max_batch_size 8
```

### Multimodal Chat (if vision enabled)
```bash
multimodal_example_chat_completion --ckpt_dir /path/to/multimodal_model --temperature 0.7
```

### Llama 4 Specific Scripts
```bash
llama4_chat_completion --ckpt_dir /path/to/llama4_model
llama4_completion --ckpt_dir /path/to/llama4_model
```

Sources: [models/llama3/scripts/chat_completion.py:46-53](), [models/llama3/scripts/completion.py:47-54]()

---

