<!-- source: DeepWiki mcp.deepwiki.com · repo meta-llama/llama · page 4 Text Generation System · fetched 2026-11-19 -->

# Text Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama/generation.py](llama/generation.py)
- [llama/tokenizer.py](llama/tokenizer.py)

</details>



The Text Generation System is the core component of the Llama 2 codebase responsible for generating text using the pretrained transformer model. This document explains how the system processes prompts, manages tokenization, and generates coherent text responses for both general text completion and chat-based applications. For information about the transformer architecture implementation, see [Model Architecture](#3).

## System Overview

The Text Generation System provides a high-level interface for using Llama 2 models, handling the complexities of model loading, token processing, and text generation with various sampling parameters. It serves as the bridge between user prompts and model outputs.

```mermaid
flowchart TD
    subgraph "Text Generation System"
        direction TB
        Llama["Llama Class"]
        TextCompletion["text_completion()"]
        ChatCompletion["chat_completion()"]
        Generate["generate()"]
        SampleTopP["sample_top_p()"]
    end

    User["User"] -->|"Provides Prompts"| API
    API["API Layer"] -->|"Calls"| TextCompletion
    API -->|"Calls"| ChatCompletion
    TextCompletion -->|"Uses"| Generate
    ChatCompletion -->|"Uses"| Generate
    Generate -->|"Uses"| SampleTopP
    
    Tokenizer["Tokenizer"] <-->|"Encodes/Decodes"| Generate
    Model["Transformer Model"] <-->|"Forward Pass"| Generate
```

Sources: [llama/generation.py:51-395](). [llama/tokenizer.py:14-68]().

## Core Components

### Llama Class

The `Llama` class serves as the main interface for text generation, encapsulating a pretrained transformer model and tokenizer. It provides methods for both text completion and chat completion.

```mermaid
classDiagram
    class Llama {
        +model: Transformer
        +tokenizer: Tokenizer
        +build(ckpt_dir, tokenizer_path, max_seq_len, max_batch_size, model_parallel_size, seed): Llama
        +generate(prompt_tokens, max_gen_len, temperature, top_p, logprobs, echo): Tuple
        +text_completion(prompts, temperature, top_p, max_gen_len, logprobs, echo): List
        +chat_completion(dialogs, temperature, top_p, max_gen_len, logprobs): List
    }
    
    class Transformer {
        +params: ModelArgs
        +forward(tokens, start_pos): Tensor
    }
    
    class Tokenizer {
        +sp_model: SentencePieceProcessor
        +n_words: int
        +bos_id: int
        +eos_id: int
        +pad_id: int
        +encode(s, bos, eos): List[int]
        +decode(t): str
    }
    
    Llama --> Transformer: contains
    Llama --> Tokenizer: contains
```

Sources: [llama/generation.py:51-51](). [llama/generation.py:125-127](). [llama/tokenizer.py:14-68]().

### Building a Llama Instance

The `build` static method initializes a Llama instance with the specified model weights and tokenizer:

1. Initializes distributed processing and model parallelism
2. Sets up CUDA device
3. Loads model checkpoints
4. Initializes the transformer model and tokenizer

```mermaid
flowchart LR
    Start["build() Start"] --> InitDist["Initialize Distributed Processing"]
    InitDist --> LoadCheckpoints["Load Checkpoint Files"]
    LoadCheckpoints --> LoadParams["Load params.json"]
    LoadParams --> CreateModel["Create Transformer Model"]
    LoadParams --> InitTokenizer["Initialize Tokenizer"]
    CreateModel --> LoadStateDict["Load Model Weights"]
    LoadStateDict --> ReturnLlama["Return Llama Instance"]
    InitTokenizer --> ReturnLlama
```

Sources: [llama/generation.py:52-123]().

## Text Generation Process

### The Generate Method

The `generate` method is the core function that handles text generation given tokenized prompts:

```mermaid
flowchart TD
    Start["generate() Start"] --> PrepareTokens["Prepare Token Tensors"]
    PrepareTokens --> Loop["For each position in sequence"]
    Loop --> ModelForward["Model Forward Pass"]
    ModelForward --> Sampling["Apply Temperature/Top-p Sampling"]
    Sampling --> UpdateTokens["Update Generated Tokens"]
    UpdateTokens --> CheckEOS["Check for EOS Token"]
    CheckEOS --> |"EOS Found for All"| End["Return Generated Tokens"]
    CheckEOS --> |"Continue Generation"| Loop
```

Sources: [llama/generation.py:129-231]().

The key components of the generation process are:

1. **Token Preparation**: Converting input prompts to token tensors and preparing for generation
2. **Incremental Generation**: Generating tokens one by one using the model's forward pass
3. **Sampling**: Applying temperature and top-p sampling to control randomness
4. **EOS Detection**: Detecting end-of-sequence to terminate generation appropriately

### Top-p (Nucleus) Sampling

The system uses top-p (nucleus) sampling for controlling the randomness in text generation:

```mermaid
flowchart LR
    Probs["Probability Distribution"] --> Sort["Sort Probabilities"]
    Sort --> Cumsum["Calculate Cumulative Sum"]
    Cumsum --> Mask["Create Mask where Cumsum > p"]
    Mask --> Zero["Zero-out Masked Probabilities"]
    Zero --> Normalize["Normalize Remaining Probabilities"]
    Normalize --> Sample["Sample from Distribution"]
```

Sources: [llama/generation.py:398-421]().

## Public APIs

### Text Completion

The `text_completion` method generates completions for general text prompts:

1. Tokenizes the input prompts
2. Calls the `generate` method
3. Decodes the generated tokens back to text
4. Returns the completions as a list of dictionaries

```
Input: "The best way to learn is to"
Output: "The best way to learn is to teach others what you've learned. When you explain a concept to someone else, you solidify your own understanding and identify gaps in your knowledge."
```

Sources: [llama/generation.py:233-282]().

### Chat Completion

The `chat_completion` method handles dialogue-based interactions:

1. Formats the dialog with special tokens (e.g., [INST], [/INST], <<SYS>>)
2. Validates the dialog structure (alternating user/assistant messages)
3. Tokenizes and generates responses
4. Includes safety checks to prevent prompt injection

```mermaid
flowchart TD
    Input["Input Dialogs"] --> FormatCheck["Check Dialog Format"]
    FormatCheck --> |"Valid Format"| ProcessSystem["Process System Message if Present"]
    FormatCheck --> |"Invalid Format"| Error["Raise Error"]
    ProcessSystem --> SafetyCheck["Check for Unsafe Content"]
    SafetyCheck --> TokenizeDialog["Tokenize Dialog"]
    TokenizeDialog --> GenerateResponse["Generate Response"]
    GenerateResponse --> DecodeTokens["Decode Tokens"]
    DecodeTokens --> |"Safe Content"| ReturnResponse["Return Assistant Response"]
    SafetyCheck --> |"Unsafe Content"| ReturnError["Return Error Message"]
```

Sources: [llama/generation.py:284-395]().

## Tokenization

The Tokenizer class provides methods to convert between text and token IDs:

| Method | Purpose | Key Parameters |
|--------|---------|---------------|
| `encode` | Convert text to token IDs | `s` (input string), `bos` (add beginning token), `eos` (add ending token) |
| `decode` | Convert token IDs to text | `t` (list of token IDs) |

Special tokens include:
- Beginning-of-sequence (BOS): Added at the start of sequences when `bos=True`
- End-of-sequence (EOS): Added at the end of sequences when `eos=True`
- Padding (PAD): Used for batched processing

Sources: [llama/tokenizer.py:14-68]().

## Safety Measures

The system implements safety measures to prevent prompt injection:

1. **Special Tag Detection**: Checks for special tags like `[INST]`, `[/INST]`, `<<SYS>>`, `<</SYS>>` in user inputs
2. **Error Handling**: Returns a predefined error message for unsafe requests
3. **Dialog Structure Validation**: Ensures dialogs follow the expected user/assistant alternating pattern

```
SPECIAL_TAGS = ["[INST]", "[/INST]", "<<SYS>>", "<</SYS>>"]
UNSAFE_ERROR = "Error: special tags are not allowed as part of the prompt."
```

Sources: [llama/generation.py:43-48](). [llama/generation.py:321-322](). [llama/generation.py:374-395]().

## Configuration Parameters

The Text Generation System can be configured with various parameters to control the generation process:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `temperature` | Controls randomness (higher = more random) | 0.6 |
| `top_p` | Probability threshold for nucleus sampling | 0.9 |
| `max_gen_len` | Maximum length of generated sequence | None (uses model's max_seq_len - 1) |
| `logprobs` | Whether to return token log probabilities | False |
| `echo` | Whether to include prompt in the output | False (text completion only) |

Sources: [llama/generation.py:129-231](). [llama/generation.py:233-282](). [llama/generation.py:284-395]().

---

