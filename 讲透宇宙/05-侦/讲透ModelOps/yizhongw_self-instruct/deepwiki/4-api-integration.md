<!-- source: DeepWiki mcp.deepwiki.com · repo yizhongw/self-instruct · page 4 API Integration · fetched 2026-11-28 -->

# API Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [self_instruct/bootstrap_instructions.py](self_instruct/bootstrap_instructions.py)
- [self_instruct/gpt3_api.py](self_instruct/gpt3_api.py)

</details>



This page documents how the Self-Instruct system integrates with the OpenAI GPT-3 API, which is a critical component for generating instructions, identifying classification tasks, and creating input-output instances. This documentation covers the API interaction layer, authentication, error handling, and usage patterns across the Self-Instruct workflow.

For information about the actual instruction generation process, see [Instruction Generation](#3.1). For information about fine-tuning the model with the generated data, see [Fine-Tuning](#3.5).

## Overview of API Integration

The Self-Instruct system relies heavily on OpenAI's GPT-3 API to power its bootstrapping process. The API is used to:

1. Generate new instructions based on seed tasks
2. Identify whether instructions represent classification tasks
3. Generate input-output instances for each instruction
4. Fine-tune models with the prepared data

The integration is designed to be robust, with error handling and retry mechanisms to accommodate API rate limits and unexpected failures.

```mermaid
flowchart TD
    A["Self-Instruct Components"] --> B["API Integration Layer\n(gpt3_api.py)"]
    B --> C["OpenAI GPT-3 API"]
    C --> D["Response Processing"]
    D --> E["Error Handling"]
    D --> F["Data Transformation"]
    F --> G["Instruction Generation\nClassification Detection\nInstance Generation"]

    subgraph "API Authentication"
        H["API Key\n(Parameter or Environment)"]
        I["Organization ID\n(Optional)"]
    end

    H --> B
    I --> B
```

Sources: [self_instruct/gpt3_api.py:1-66]()

## Core API Interaction Module

The heart of API integration is the `make_requests()` function in `gpt3_api.py`. This function handles all aspects of GPT-3 API interaction, from authentication to response processing.

### Function Signature and Parameters

```python
def make_requests(
    engine, prompts, max_tokens, temperature, top_p, 
    frequency_penalty, presence_penalty, stop_sequences, 
    logprobs, n, best_of, retries=3, api_key=None, organization=None
)
```

This function encapsulates all parameters supported by the OpenAI Completion API, providing a standardized interface for all system components that need to interact with GPT-3.

| Parameter | Description | Default |
|-----------|-------------|---------|
| engine | The GPT-3 engine to use (e.g., "davinci") | Required |
| prompts | Single prompt or list of prompts | Required |
| max_tokens | Maximum number of tokens to generate | Required |
| temperature | Controls randomness (0-1) | Required |
| top_p | Nucleus sampling parameter | Required |
| frequency_penalty | Penalizes token repetition | Required |
| presence_penalty | Penalizes tokens already present | Required |
| stop_sequences | Sequences that stop generation | Required |
| logprobs | Number of log probabilities to return | Required |
| n | Number of completions per prompt | Required |
| best_of | Number of completions to generate and return best of | Required |
| retries | Number of retry attempts for failed requests | 3 |
| api_key | OpenAI API key (falls back to environment variable) | None |
| organization | OpenAI organization ID | None |

Sources: [self_instruct/gpt3_api.py:11-14]()

### Authentication Mechanism

The module supports authentication through:

1. Explicit API key parameter
2. Environment variable (OPENAI_API_KEY)
3. Organization ID for multi-team OpenAI accounts

```mermaid
flowchart LR
    A["API Request"] --> B{"API Key\nProvided?"}
    B -->|"Yes"| C["Use Provided Key"]
    B -->|"No"| D["Use Environment Variable\nOPENAI_API_KEY"]
    C --> E["Configure openai.api_key"]
    D --> E
    E --> F{"Organization\nProvided?"}
    F -->|"Yes"| G["Set openai.organization"]
    F -->|"No"| H["Use Default Organization"]
    G --> I["Make API Call"]
    H --> I
```

Sources: [self_instruct/gpt3_api.py:16-20]()

## Error Handling and Resilience

The API integration implements robust error handling to ensure system reliability, even when faced with API limitations or network issues.

### Retry Mechanism with Exponential Backoff

When an API call fails, the system:

1. Captures the exception
2. Waits for a backoff period (starting at 30 seconds)
3. Increases the backoff time by 50% for each retry
4. Limits retries to the configured maximum (default: 3)

### Context Length Adaptation

For errors related to prompt length:

1. Detects "Please reduce your prompt" errors
2. Automatically reduces the target token length by 20%
3. Retries the request with the reduced length

```mermaid
flowchart TD
    A["API Request"] --> B{"Request\nSuccessful?"}
    B -->|"Yes"| C["Return Response"]
    B -->|"No"| D{"Context Length\nError?"}
    D -->|"Yes"| E["Reduce Target Length\nby 20%"]
    E --> A
    D -->|"No"| F["Wait for Backoff Period"]
    F --> G["Increase Backoff Time\nby 50%"]
    G --> H{"Retry Count\n< Max Retries?"}
    H -->|"Yes"| A
    H -->|"No"| I["Return Error"]
```

Sources: [self_instruct/gpt3_api.py:21-48]()

## Response Processing

The API integration standardizes response handling regardless of whether a single prompt or batch of prompts is provided.

### Response Format

For each prompt, the system returns a dictionary containing:

```json
{
  "prompt": "The original prompt text",
  "response": {
    "choices": [
      {
        "text": "Generated text",
        "finish_reason": "stop",
        "logprobs": { ... }
      }
    ]
  },
  "created_at": "Timestamp"
}
```

### Batch Processing

When processing multiple prompts:

1. Each prompt is processed individually
2. Results are collected into a list of response objects
3. The structure maintains the relationship between prompts and their responses

Sources: [self_instruct/gpt3_api.py:50-66]()

## Integration in the Self-Instruct Workflow

The API integration is used by multiple components in the Self-Instruct system, each with specific configurations and purposes.

```mermaid
flowchart TD
    A["Seed Tasks"] --> B["Instruction Generation\n(bootstrap_instructions.py)"]
    B --> C["API Integration\n(make_requests)"]
    C --> D["New Instructions"]
    
    E["Instructions"] --> F["Classification Detection\n(identify_clf_or_not.py)"]
    F --> G["API Integration\n(make_requests)"]
    G --> H["Classification Metadata"]
    
    I["Instructions +\nClassification Info"] --> J["Instance Generation\n(generate_instances.py)"]
    J --> K["API Integration\n(make_requests)"]
    K --> L["Input-Output Instances"]
    
    M["Prepared Data"] --> N["Fine-tuning\n(finetune_gpt3.sh)"]
    N --> O["API Integration\n(OpenAI Fine-tuning API)"]
    O --> P["Fine-tuned Model"]
```

Sources: [self_instruct/bootstrap_instructions.py:173-187]()

### Instruction Generation Configuration

When generating new instructions, the API is configured with:

- Temperature: 0.7 (moderate randomness)
- Top p: 0.5 (nucleus sampling)
- Presence penalty: 2 (strong penalty for repetition)
- Stop sequences: ["\n\n", "\n16", "16.", "16 ."] (to limit generation scope)

```python
results = make_gpt3_requests(
    engine=args.engine,
    prompts=batch_inputs,
    max_tokens=1024,
    temperature=0.7,
    top_p=0.5,
    frequency_penalty=0,
    presence_penalty=2,
    stop_sequences=["\n\n", "\n16", "16.", "16 ."],
    logprobs=1,
    n=1,
    best_of=1,
    api_key=args.api_key,
    organization=args.organization,
)
```

Sources: [self_instruct/bootstrap_instructions.py:173-187]()

## Command-Line Interface

The `gpt3_api.py` module also provides a standalone command-line interface for batch processing of prompts.

### Command-Line Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| --input_file | File containing prompts | Required |
| --output_file | File to save responses | Required |
| --engine | GPT-3 engine to use | Required |
| --max_tokens | Maximum tokens to generate | 500 |
| --temperature | Controls randomness | 0.7 |
| --top_p | Nucleus sampling parameter | 0.5 |
| --frequency_penalty | Token repetition penalty | 0 |
| --presence_penalty | Token presence penalty | 0 |
| --stop_sequences | Sequences to stop generation | ["\n\n"] |
| --logprobs | Log probability count | 5 |
| --n | Completions per prompt | Required |
| --best_of | Generate and return best of n | Required |
| --use_existing_responses | Reuse existing responses | False |
| --request_batch_size | Batch size for requests | 20 |

### Batch Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line Interface"
    participant Loader as "Input Loader"
    participant API as "API Integration Layer"
    participant Writer as "Output Writer"
    
    User->>CLI: "Execute with parameters"
    CLI->>Loader: "Load prompts from input file"
    
    loop For each batch of prompts
        Loader->>CLI: "Batch of prompts"
        CLI->>API: "make_requests()"
        API->>CLI: "Response data"
        CLI->>Writer: "Write responses to output file"
    end
    
    Writer->>User: "Complete output file"
```

Sources: [self_instruct/gpt3_api.py:69-149](), [self_instruct/gpt3_api.py:152-193]()

## Best Practices for API Integration

Based on the implementation in the Self-Instruct system, here are recommended best practices for OpenAI API integration:

1. **Handle API Failures Gracefully**
   - Implement retry logic with exponential backoff
   - Adapt to context length errors by reducing target length

2. **Optimize API Usage**
   - Batch requests when possible to reduce API calls
   - Cache and reuse existing responses to minimize costs

3. **Configure Generation Parameters Appropriately**
   - Use appropriate temperature settings based on the task
   - Set proper stop sequences to control output format

4. **Secure API Credentials**
   - Support multiple authentication methods
   - Allow for organization ID specification

5. **Standardize Response Processing**
   - Create consistent output formats
   - Include metadata like timestamps for traceability

Sources: [self_instruct/gpt3_api.py:1-66](), [self_instruct/bootstrap_instructions.py:173-187]()

## API Usage in Scripts

The Self-Instruct system includes several shell scripts that use the API integration for different purposes:

1. **generate_instructions.sh** - Generates new instructions from seed tasks
2. **is_clf_or_not.sh** - Identifies classification tasks using the API
3. **generate_instances.sh** - Creates instances for each instruction
4. **finetune_gpt3.sh** - Uses the OpenAI fine-tuning API to train models

These scripts encapsulate common API usage patterns and provide convenient entry points for the system's primary functions.

Sources: [README.md:38-53]()

---

