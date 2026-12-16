<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/gpt-neox · page 7 Text Generation · fetched 2026-11-18 -->

# Text Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [megatron/initialize.py](megatron/initialize.py)
- [megatron/text_generation_utils.py](megatron/text_generation_utils.py)

</details>



This document provides an in-depth explanation of the text generation capabilities in GPT-NeoX. It covers the architecture, APIs, and internal mechanisms for generating text with trained language models. For information on sampling strategies specifically, see [Sampling Strategies](#7.1).

## Overview

GPT-NeoX provides multiple APIs for text generation, allowing users to generate completions from context prompts using trained models. The text generation system supports various sampling strategies and configuration options to control the generation process.

```mermaid
flowchart TD
    subgraph "Text Generation System"
        direction TB
        UserInput["User Input\n(Text Prompt)"] --> Tokenizer["Tokenizer\n(Context Tokens)"]
        Tokenizer --> ModelInference["Model Inference\n(stream_tokens)"]
        ModelInference --> Sampling["Token Sampling\n(filter_logits)"]
        Sampling --> TokenSelection["Token Selection"]
        TokenSelection --> |"Append to\ncontext"| ModelInference
        TokenSelection --> |"Terminal condition\nreached"| OutputText["Output Text"]
    end
```

Sources: [megatron/text_generation_utils.py:18-19](), [megatron/text_generation_utils.py:198-404]()

## Generation APIs

GPT-NeoX provides several APIs for text generation, each serving different use cases:

| Function Name | Purpose | Input Source | Output Destination |
|---------------|---------|--------------|-------------------|
| `generate_samples_from_prompt` | Generate completions from text prompts | Text string or list of strings | Returns dictionary of results |
| `generate_samples_input_from_file` | Generate completions from prompts in a file | Input file | Output JSONL file |
| `generate_samples_unconditional` | Generate text without a prompt | None (unconditional) | Returns dictionary or writes to file |
| `generate_samples_interactive` | Interactive text generation interface | Command line input | Command line output |

Sources: [megatron/text_generation_utils.py:407-556](), [megatron/text_generation_utils.py:559-644](), [megatron/text_generation_utils.py:647-710](), [megatron/text_generation_utils.py:713-822]()

## Generation Parameters

The text generation system supports various parameters to control the generation process:

```mermaid
classDiagram
    class "GenerationParameters" {
        temperature: float
        top_k: int
        top_p: float
        maximum_tokens: int
        recompute: bool
        eos_token_id: int
        stop_tokens: List[List[int]]
    }
    note for "GenerationParameters" "temperature(0.0): greedy decoding\ntop_k(0)/top_p(0.0): no filtering\nrecompute: whether to use KV cache"
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `temperature` | float | 0.0 | Controls randomness. Higher = more random. 0 = greedy. |
| `top_k` | int | 0 | Limits sampling to top k tokens. 0 = no limit. |
| `top_p` | float | 0.0 | Nucleus sampling threshold. 0 = no filtering. |
| `maximum_tokens` | int | Model dependent | Maximum tokens to generate. |
| `recompute` | bool | False | Whether to recompute all tokens or use KV cache. |
| `eos_token_id` | int | tokenizer.eod | Token that signals end of text. |
| `stop_tokens` | List | None | Additional tokens that stop generation. |

Sources: [megatron/text_generation_utils.py:88-124](), [megatron/text_generation_utils.py:407-435]()

## Generation Process

The core text generation process in GPT-NeoX is implemented in the `stream_tokens` function, which iteratively produces text completions token by token.

```mermaid
flowchart TD
    Start["Start"] --> Preprocess["Preprocess Input\n(pad_batch, get_batch)"]
    Preprocess --> Loop["Start Token Generation Loop"]
    
    Loop --> ModelInference["Model Inference\n(forward_model)"]
    ModelInference --> TokenSelection["Sample Next Token\n(filter_logits)"]
    TokenSelection --> UpdateContext["Update Context Tokens"]
    UpdateContext --> CheckTermination{"Check for\nTermination"}
    
    CheckTermination -->|"Continue"| Loop
    CheckTermination -->|"Done"| Yield["Yield Results"]
    
    subgraph "Termination Conditions"
        MaxTokens["Maximum tokens reached"]
        EOSToken["EOS token generated"]
        StopTokens["Stop tokens encountered"]
    end
    
    CheckTermination -.-> MaxTokens
    CheckTermination -.-> EOSToken
    CheckTermination -.-> StopTokens
```

The generation process works as follows:

1. **Context Preparation**: The input prompt is tokenized and padded to create the initial context.
2. **Iterative Generation**: For each step:
   - The model processes the current context to produce logits for the next token
   - The logits are filtered according to sampling parameters
   - A token is selected and appended to the context
   - Termination conditions are checked
3. **Result Yield**: The generated text is returned once generation is complete

Sources: [megatron/text_generation_utils.py:198-404]()

## Token Sampling Implementation

When generating text, three main sampling strategies are supported, implemented in the `filter_logits` function:

```mermaid
flowchart TD
    Logits["Model Output Logits"] --> IsGreedy{"Greedy?\n(temp=0, top_k=0, top_p=0)"}
    
    IsGreedy -->|"Yes"| ArgMax["Select Highest Probability Token\n(torch.argmax)"]
    
    IsGreedy -->|"No"| ApplyTemp{"Apply Temperature?\n(temp > 0)"}
    ApplyTemp -->|"Yes"| DivideTemp["Divide Logits by Temperature"]
    ApplyTemp -->|"No"| CheckTopK["Check top_k"]
    DivideTemp --> CheckTopK
    
    CheckTopK -->|"top_k > 0"| ApplyTopK["Filter to Top-k Tokens"]
    CheckTopK -->|"top_k = 0"| CheckTopP["Check top_p"]
    ApplyTopK --> CheckTopP
    
    CheckTopP -->|"top_p > 0"| ApplyTopP["Apply Nucleus (Top-p) Sampling"]
    CheckTopP -->|"top_p = 0"| Normalize["Normalize Probabilities\n(softmax)"]
    ApplyTopP --> Normalize
    
    Normalize --> Sample["Random Sampling\n(multinomial)"]
    
    ArgMax --> ReturnToken["Return Selected Token"]
    Sample --> ReturnToken
```

Sources: [megatron/text_generation_utils.py:88-124](), [megatron/text_generation_utils.py:336-350]()

### Top-K Sampling

In top-K sampling, only the K most likely next tokens are considered, and the probability mass is redistributed among just those K tokens:

```python
if top_k > 0:
    # Remove all tokens with probability less than the last token of top-k
    indices_to_remove = logits < torch.topk(logits, top_k)[0][..., -1, None]
    logits[indices_to_remove] = filter_value  # -inf
```

Sources: [megatron/text_generation_utils.py:103-107]()

### Top-P (Nucleus) Sampling

In top-P sampling, the smallest set of tokens whose cumulative probability exceeds probability P is selected:

```python
if top_p > 0.0:
    # Convert to 1D
    sorted_logits, sorted_indices = torch.sort(logits, descending=True, dim=-1)
    cumulative_probs = torch.cumsum(F.softmax(sorted_logits, dim=-1), dim=-1)

    # Remove tokens with cumulative probability above threshold
    sorted_indices_to_remove = cumulative_probs > top_p
    # Shift indices to keep first token above threshold
    sorted_indices_to_remove[..., 1:] = sorted_indices_to_remove[..., :-1].clone()
    sorted_indices_to_remove[..., 0] = 0
```

Sources: [megatron/text_generation_utils.py:109-122]()

## System Architecture

The following diagram shows how the text generation system integrates with the rest of GPT-NeoX:

```mermaid
flowchart TD
    subgraph "GPT-NeoX System"
        direction TB
        ModelTraining["Model Training"]
        ConfigSystem["NeoXArgs\nConfiguration System"]
        ModelArch["GPT-NeoX\nModel Architecture"]
        Tokenizer["Tokenizer\n(TokenizerClass)"]
        
        ConfigSystem --> |"configures"| TextGeneration
        ModelArch --> |"provides inference"| TextGeneration
        Tokenizer --> |"tokenizes/detokenizes"| TextGeneration
    end
    
    subgraph "TextGeneration"
        direction TB
        GenerationAPIs["Generation APIs\n- generate_samples_from_prompt\n- generate_samples_input_from_file\n- generate_samples_interactive\n- generate_samples_unconditional"]
        StreamTokens["stream_tokens\n(Core Generation Loop)"]
        Sampling["Sampling Methods\n(filter_logits)"]
        
        GenerationAPIs --> StreamTokens
        StreamTokens --> Sampling
        Sampling --> StreamTokens
    end
    
    User --> |"prompts"| GenerationAPIs
    GenerationAPIs --> |"completions"| User
```

Sources: [megatron/text_generation_utils.py:18-1001]()

## Usage Examples

Here are examples of how to use the different text generation APIs:

### Generate from Prompt

```python
# Generate text from a prompt
generated_text = generate_samples_from_prompt(
    neox_args=args,
    model=model,
    text="Once upon a time",
    maximum_tokens=100,
    temperature=0.7,
    top_k=50,
    top_p=0.9
)
```

### Interactive Generation

```python
# Start interactive generation session
generate_samples_interactive(
    neox_args=args,
    model=model,
    maximum_tokens=100,
    temperature=0.7
)
```

### File-Based Generation

```python
# Generate completions for prompts in a file
generate_samples_input_from_file(
    neox_args=args,
    model=model,
    input_file="prompts.txt",
    output_file="completions.jsonl",
    maximum_tokens=100
)
```

Sources: [megatron/text_generation_utils.py:407-556](), [megatron/text_generation_utils.py:559-644](), [megatron/text_generation_utils.py:713-822]()

## Initialization and Integration

The text generation system works with the broader initialization framework of GPT-NeoX, particularly through the initialization of distributed training components:

```mermaid
flowchart TD
    InitGPTNeoX["initialize_megatron"] --> InitDistributed["_initialize_distributed"]
    InitDistributed --> SetupDeepSpeed["setup_deepspeed_random_and_activation_checkpointing"]
    SetupDeepSpeed --> RandomSeed["_set_random_seed"]
    
    RandomSeed --> ModelLoad["Load Model"]
    ModelLoad --> TextGeneration["Text Generation APIs"]
    
    TextGeneration --> StreamTokens["stream_tokens"]
    StreamTokens --> ForwardModel["forward_model"]
    ForwardModel --> Inference["Model Inference"]
    Inference --> Sampling["Token Sampling"]
```

Sources: [megatron/initialize.py:34-87](), [megatron/text_generation_utils.py:135-170]()

## Implementation Details

### Model Forward Pass

The text generation system handles differences between standard models and pipeline-parallel models through the `forward_model` function:

```python
def forward_model(model, model_inputs, is_pipe_parallel=False) -> torch.Tensor:
    """
    Runs model.forward(model_inputs)
    We need to create a wrapper for this function because deepspeed pipe parallel 
    modules operate differently to normal models.
    """
    if not is_pipe_parallel:
        return model.module(model_inputs)
    else:
        # Handle pipeline parallel case...
```

Sources: [megatron/text_generation_utils.py:135-170]()

### Handling Stop Tokens

The system can stop generation when specific tokens or sequences are encountered:

```python
def stop_tokens_in_completion(stop_tokens, context_tokens, batch_index, current_index):
    if stop_tokens is None:
        return False
    res = []
    for token_group in stop_tokens:
        context = context_tokens[batch_index, :current_index + 1]
        context = context[-len(token_group):]
        if context.shape[0] == token_group.shape[0]:
            res.append(all(token_group == context))
        else:
            res.append(False)
    return any(res)
```

Sources: [megatron/text_generation_utils.py:184-195]()

## Performance Considerations

When generating text, several options can impact performance:

1. **KV-Cache Usage**: The `recompute` parameter controls whether previous tokens are recomputed at each step (slower but memory-efficient) or cached (faster but more memory-intensive).

2. **Batch Processing**: Generation can be performed in batches to increase throughput when generating multiple completions.

3. **Pipeline Parallelism**: For pipe-parallel models, token generation involves coordination across multiple GPU stages, which affects performance.

4. **Sampling Strategy**: Greedy decoding (temperature=0) is faster than sampling-based approaches that require additional computation.

Sources: [megatron/text_generation_utils.py:198-404](), [megatron/text_generation_utils.py:336-350]()

---

