<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/hart · page 4 External Dependencies · fetched 2026-11-22 -->

# External Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.py](app.py)

</details>



This page documents the external models and libraries that HART relies on to function. It focuses on the key dependencies required for text processing, safety filtering, and image generation. For information about installation and setup, see [Getting Started](#2).

## Overview

HART requires several external components to operate fully, particularly for text processing and safety filtering. The system architecture is designed to be modular, allowing these external models to be integrated seamlessly with the core HART image generation pipeline.

```mermaid
graph TD
    subgraph "External Dependencies"
        Qwen["Qwen2-VL-1.5B-Instruct Text Encoder"]
        Shield["ShieldGemma-2B Safety Filter"]
        PyT["PyTorch"]
        Grad["Gradio"]
        Trans["Transformers"]
    end

    subgraph "HART Core Components"
        Tok["Hybrid Tokenizer"]
        AR["Autoregressive Model"]
        Diff["Residual Diffusion Module"]
        Dec["Image Decoder"]
    end

    User["User"] -->|"Text Prompt"| UI["User Interface"]
    UI --> Shield
    Shield -->|"Safe Prompt"| Qwen
    Qwen -->|"Text Embeddings"| Tok
    Tok --> AR
    Tok --> Diff
    AR --> Dec
    Diff --> Dec
    Dec -->|"Generated Image"| UI
    UI --> User
```

Sources: [README.md:29-45](), [app.py:66-90]()

## Key External Models

HART integrates two main external models to handle text processing and safety filtering before image generation occurs.

### Text Encoding: Qwen2-VL-1.5B-Instruct

The Qwen2-VL-1.5B-Instruct model serves as the text encoder for HART, converting user text prompts into embeddings that the HART model can process.

**Role in HART:**
- Processes and encodes user text prompts
- Generates embeddings that serve as conditioning for the image generation process
- Acts as the interface between natural language and HART's visual generation capabilities

**Integration Details:**
- Loaded using HuggingFace's Transformers library
- Operates in half-precision (float16) to optimize memory usage
- Maximum token length configurable (default: 300)

```mermaid
sequenceDiagram
    participant User
    participant TextEncoder as "Qwen2-VL-1.5B-Instruct"
    participant HART as "HART Generator"
    
    User->>TextEncoder: Text Prompt
    Note over TextEncoder: Tokenization
    Note over TextEncoder: Embedding Generation
    TextEncoder->>HART: Text Embeddings
    Note over HART: Image Generation Process
    HART->>User: Generated Image
```

Sources: [app.py:160-166](), [README.md:29-33]()

### Safety Filtering: ShieldGemma-2B

HART uses Google DeepMind's ShieldGemma-2B model to filter out potentially unsafe prompts before they are processed.

**Role in HART:**
- Analyzes user prompts for unsafe content
- Replaces unsafe prompts with a safe default ("A red heart")
- Acts as a gatekeeper to ensure responsible use of the system

**Integration Details:**
- Loaded using HuggingFace's Transformers library
- Operates in bfloat16 precision
- Implemented as an optional but recommended component for public-facing deployments

```mermaid
flowchart TD
    UserPrompt["User Prompt"] --> Safety["ShieldGemma-2B\nsafety_check.is_dangerous()"]
    Safety -->|"Safe"| TextEncoder["Qwen2-VL-1.5B-Instruct"]
    Safety -->|"Unsafe"| DefaultPrompt["Default Safe Prompt:\n'A red heart'"]
    DefaultPrompt --> TextEncoder
    TextEncoder --> HART["HART Generator"]
```

Sources: [app.py:168-173](), [app.py:66-69](), [README.md:41-47]()

## Integration Workflow

The diagram below shows how external dependencies are initialized and integrated into the HART workflow:

```mermaid
sequenceDiagram
    participant App as "Gradio App/CLI"
    participant Safety as "ShieldGemma-2B"
    participant Text as "Qwen2-VL-1.5B"
    participant HART as "HART Model"
    
    Note over App,HART: Initialization Phase
    App->>Safety: Load tokenizer & model
    App->>Text: Load tokenizer & model
    App->>HART: Load model & EMA weights
    
    Note over App,HART: Inference Phase
    App->>Safety: Check prompt safety
    alt Unsafe prompt
        Safety->>App: Return "A red heart"
    else Safe prompt
        Safety->>App: Return original prompt
    end
    App->>Text: Encode prompt
    Text->>App: Return embeddings
    App->>HART: Generate with embeddings
    HART->>App: Return generated image
```

Sources: [app.py:152-173](), [app.py:52-114]()

## Software Dependencies

In addition to the external models, HART relies on several software libraries for its operation:

| Dependency | Purpose |
|------------|---------|
| PyTorch | Core deep learning framework |
| CUDA | GPU acceleration for efficient inference |
| Transformers | Loading and running external models |
| Gradio | Web interface for the demo application |
| Numpy | Numerical operations and array handling |
| PIL | Image processing |

Sources: [app.py:10-14](), [README.md:17-27]()

### CUDA Requirements

HART is designed to run on CUDA-capable GPUs for efficient inference. The repository includes custom CUDA kernels that need to be compiled as part of the installation process.

```bash
# Required CUDA setup steps from README
conda install -c nvidia cuda-toolkit -y
cd hart/kernels && python setup.py install
```

Sources: [README.md:24-26]()

## Configuration

External models can be configured through command-line arguments in both the demo application and CLI tools:

| Parameter | Description | Default | File Reference |
|-----------|-------------|---------|----------------|
| `--text_model_path` | Path to Qwen2-VL-1.5B-Instruct | "Qwen2-VL-1.5B-Instruct" | [app.py:126-130]() |
| `--shield_model_path` | Path to ShieldGemma-2B | "google/shieldgemma-2b" | [app.py:132-136]() |
| `--max_token_length` | Maximum token length for text encoder | 300 | [app.py:139]() |
| `--use_llm_system_prompt` | Whether to use system prompt | True | [app.py:140]() |

Sources: [app.py:119-150]()

## Data Flow

The following diagram illustrates the data flow between HART and its external dependencies during the image generation process:

```mermaid
graph TD
    subgraph "User Input"
        Prompt["Text Prompt"]
    end
    
    subgraph "Safety Module"
        Prompt --> ShieldCheck["safety_check.is_dangerous()"]
        ShieldCheck -->|"Safe"| OrigPrompt["Original Prompt"]
        ShieldCheck -->|"Unsafe"| SafePrompt["Safe Default Prompt"]
        OrigPrompt --> TextProc["Text Processing"]
        SafePrompt --> TextProc
    end
    
    subgraph "Text Encoding"
        TextProc --> Encoder["encode_prompts()"]
        Encoder --> Embeddings["Text Embeddings:\n- context_tokens\n- context_mask\n- context_position_ids\n- context_tensor"]
    end
    
    subgraph "HART Generation"
        Embeddings --> InferFunc["model.autoregressive_infer_cfg()"]
        InferFunc --> RawOutput["Raw Output Images"]
    end
    
    subgraph "Post-Processing"
        RawOutput --> Convert["Convert to PIL"]
        Convert --> FinalImg["Final Images"]
    end
```

Sources: [app.py:52-114]()

## Version Compatibility

When using external models with HART, it's important to use compatible versions. The system has been tested with:

- Qwen2-VL-1.5B-Instruct from Hugging Face
- ShieldGemma-2B from Google DeepMind

These models are loaded at their default version from the Hugging Face hub or local clone of the repositories.

Sources: [README.md:29-45]()

---

