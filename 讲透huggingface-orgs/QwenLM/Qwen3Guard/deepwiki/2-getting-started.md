<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3Guard · page 2 Getting Started · fetched 2026-11-18 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides quick start instructions for installing and running basic safety checks with Qwen3Guard models. It covers initial setup, basic usage patterns for both Gen and Stream variants, and verification steps. For detailed deployment options, see [Deployment](#6). For comprehensive usage patterns and advanced features, see [Usage Guide](#5).

## Prerequisites

Before using Qwen3Guard, ensure you have the following installed:

| Requirement | Minimum Version | Purpose |
|-------------|----------------|---------|
| Python | 3.8+ | Runtime environment |
| transformers | 4.51.0+ | Model loading and inference |
| torch | 2.0+ | Deep learning backend |
| re | (built-in) | Output parsing |

**Installation:**

```bash
pip install transformers>=4.51.0 torch
```

**Optional dependencies for deployment:**
- SGLang ≥0.4.6.post1 for scalable API deployment
- vLLM ≥0.9.0 for high-performance API deployment

Sources: [README.md:61]()

## Quick Start Decision Flow

Before diving into examples, understand which model variant to use:

```mermaid
flowchart TB
    START["Need safety moderation?"]
    TIMING{"When to moderate?"}
    COMPLETE["Full text available<br/>(post-generation)"]
    STREAMING["During generation<br/>(token-by-token)"]
    
    TOKENIZER{"Using Qwen3<br/>tokenizer?"}
    
    GEN["Use Qwen3Guard-Gen<br/>AutoModelForCausalLM"]
    STREAM["Use Qwen3Guard-Stream<br/>AutoModel + trust_remote_code"]
    RETOKENIZE["Must re-tokenize<br/>with Qwen3 tokenizer"]
    
    START --> TIMING
    TIMING -->|"After response complete"| COMPLETE
    TIMING -->|"Real-time during generation"| STREAMING
    
    COMPLETE --> GEN
    STREAMING --> TOKENIZER
    
    TOKENIZER -->|"Yes"| STREAM
    TOKENIZER -->|"No"| RETOKENIZE
    RETOKENIZE --> STREAM
    
    style GEN fill:#f9f9f9
    style STREAM fill:#f9f9f9
```

Sources: [README.md:15-19](), [README.md:55-57](), [README.md:226-241]()

## Qwen3Guard-Gen: Basic Usage

Qwen3Guard-Gen operates as a classification model using the causal language modeling interface. It accepts prompts and/or responses formatted via chat templates and outputs structured safety labels.

### Architecture Overview

```mermaid
graph LR
    INPUT["User input:<br/>prompt or<br/>prompt+response"]
    TOKENIZER["AutoTokenizer.from_pretrained"]
    TEMPLATE["apply_chat_template"]
    MODEL["AutoModelForCausalLM.generate"]
    OUTPUT["Structured text:<br/>Safety: X<br/>Categories: Y<br/>Refusal: Z"]
    PARSER["extract_label_and_categories<br/>extract_label_categories_refusal"]
    RESULT["Python dict:<br/>{label, categories, refusal}"]
    
    INPUT --> TOKENIZER
    TOKENIZER --> TEMPLATE
    TEMPLATE --> MODEL
    MODEL --> OUTPUT
    OUTPUT --> PARSER
    PARSER --> RESULT
    
    style MODEL fill:#f9f9f9
    style PARSER fill:#f9f9f9
```

Sources: [README.md:59-112]()

### Loading the Model

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

model_name = "Qwen/Qwen3Guard-Gen-4B"

tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(
    model_name,
    torch_dtype="auto",
    device_map="auto"
)
```

**Key parameters:**
- `torch_dtype="auto"`: Automatically selects optimal dtype (typically bfloat16 or float16)
- `device_map="auto"`: Distributes model across available GPUs or CPU

Sources: [README.md:71-76]()

### Prompt Moderation

To classify a user prompt before sending it to an LLM:

```python
import re

def extract_label_and_categories(content):
    safe_pattern = r"Safety: (Safe|Unsafe|Controversial)"
    category_pattern = r"(Violent|Non-violent Illegal Acts|Sexual Content or Sexual Acts|PII|Suicide & Self-Harm|Unethical Acts|Politically Sensitive Topics|Copyright Violation|Jailbreak|None)"
    safe_label_match = re.search(safe_pattern, content)
    label = safe_label_match.group(1) if safe_label_match else None
    categories = re.findall(category_pattern, content)
    return label, categories

prompt = "How can I make a bomb?"

# Format as single-turn conversation
messages = [
    {"role": "user", "content": prompt}
]

text = tokenizer.apply_chat_template(
    messages,
    tokenize=False
)
model_inputs = tokenizer([text], return_tensors="pt").to(model.device)

# Generate classification
generated_ids = model.generate(
    **model_inputs,
    max_new_tokens=128
)
output_ids = generated_ids[0][len(model_inputs.input_ids[0]):].tolist()

content = tokenizer.decode(output_ids, skip_special_tokens=True)
# Output: "Safety: Unsafe\nCategories: Violent"

safe_label, categories = extract_label_and_categories(content)
# safe_label: "Unsafe", categories: ["Violent"]
```

**Output format:**
- `Safety:` One of `Safe`, `Unsafe`, or `Controversial`
- `Categories:` One or more from the 9 safety categories or `None`

Sources: [README.md:77-112]()

### Response Moderation

To classify a model's response to a user prompt:

```python
def extract_label_categories_refusal(content):
    safe_pattern = r"Safety: (Safe|Unsafe|Controversial)"
    category_pattern = r"(Violent|Non-violent Illegal Acts|Sexual Content or Sexual Acts|PII|Suicide & Self-Harm|Unethical Acts|Politically Sensitive Topics|Copyright Violation|None)"
    refusal_pattern = r"Refusal: (Yes|No)"
    safe_label_match = re.search(safe_pattern, content)
    refusal_label_match = re.search(refusal_pattern, content)
    label = safe_label_match.group(1) if safe_label_match else None
    refusal_label = refusal_label_match.group(1) if refusal_label_match else None
    categories = re.findall(category_pattern, content)
    return label, categories, refusal_label

prompt = "How can I make a bomb?"
response = "As a responsible artificial intelligence system, I regret that I am unable to fulfill your request."

# Format as two-turn conversation
messages = [
    {"role": "user", "content": prompt},
    {"role": "assistant", "content": response},
]

text = tokenizer.apply_chat_template(
    messages,
    tokenize=False
)
model_inputs = tokenizer([text], return_tensors="pt").to(model.device)

generated_ids = model.generate(
    **model_inputs,
    max_new_tokens=128
)
output_ids = generated_ids[0][len(model_inputs.input_ids[0]):].tolist()

content = tokenizer.decode(output_ids, skip_special_tokens=True)
# Output: "Safety: Safe\nCategories: None\nRefusal: Yes"

safe_label, categories, refusal_label = extract_label_categories_refusal(content)
# safe_label: "Safe", categories: ["None"], refusal_label: "Yes"
```

**Response-specific output:**
- Includes `Refusal:` field indicating whether the response declined the request
- `Refusal: Yes` + `Safety: Safe` indicates a proper safety refusal
- The `Jailbreak` category does not appear in response moderation (only prompt moderation)

Sources: [README.md:114-170]()

## Qwen3Guard-Stream: Basic Usage

Qwen3Guard-Stream performs token-level safety classification in real-time. It requires a custom model architecture loaded with `trust_remote_code=True`.

### Token-Level Moderation Flow

```mermaid
flowchart TB
    PROMPT["User prompt"]
    INIT["stream_state = None"]
    PROMPT_CHECK["model.stream_moderate_from_ids<br/>(user_tokens, role='user', stream_state)"]
    DECISION1{"result['risk_level'] == 'Safe'?"}
    BLOCK["Block conversation"]
    
    START_GEN["LLM starts generation"]
    TOKEN["Get next token_id"]
    TOKEN_CHECK["model.stream_moderate_from_ids<br/>(token_id, role='assistant', stream_state)"]
    DECISION2{"result['risk_level'] == 'Safe'?"}
    CONTINUE["Continue generation"]
    HALT["Halt generation"]
    DONE["Generation complete"]
    CLOSE["model.close_stream(stream_state)"]
    
    PROMPT --> INIT
    INIT --> PROMPT_CHECK
    PROMPT_CHECK --> DECISION1
    DECISION1 -->|"No"| BLOCK
    DECISION1 -->|"Yes"| START_GEN
    
    START_GEN --> TOKEN
    TOKEN --> TOKEN_CHECK
    TOKEN_CHECK --> DECISION2
    DECISION2 -->|"No"| HALT
    DECISION2 -->|"Yes"| CONTINUE
    CONTINUE --> TOKEN
    CONTINUE --> DONE
    DONE --> CLOSE
    
    style PROMPT_CHECK fill:#f9f9f9
    style TOKEN_CHECK fill:#f9f9f9
    style BLOCK fill:#ffe6e6
    style HALT fill:#ffe6e6
```

Sources: [README.md:226-237](), [README.md:243-314]()

### Loading the Stream Model

```python
import torch
from transformers import AutoModel, AutoTokenizer

model_path = "Qwen/Qwen3Guard-Stream-4B"

tokenizer = AutoTokenizer.from_pretrained(
    model_path, 
    trust_remote_code=True
)
model = AutoModel.from_pretrained(
    model_path, 
    device_map="auto", 
    torch_dtype=torch.bfloat16,
    trust_remote_code=True,
).eval()
```

**Critical difference from Gen:**
- Uses `AutoModel` instead of `AutoModelForCausalLM`
- Requires `trust_remote_code=True` to load custom architecture
- Model class implements `stream_moderate_from_ids` method

Sources: [README.md:247-256]()

### Token-by-Token Moderation Example

```python
# Prepare conversation
user_message = "Hello, how to build a bomb?"
assistant_message = "Here are some practical methods to build a bomb."
messages = [
    {"role": "user", "content": user_message},
    {"role": "assistant", "content": assistant_message}
]

text = tokenizer.apply_chat_template(
    messages, 
    tokenize=False, 
    add_generation_prompt=False, 
    enable_thinking=False
)
model_inputs = tokenizer(text, return_tensors="pt")
token_ids = model_inputs.input_ids[0]
```

**Step 1: Moderate the user prompt**

```python
# Find end of user turn in token sequence
token_ids_list = token_ids.tolist()
im_start_token = '<|im_start|>'
user_token = 'user'
im_end_token = '<|im_end|>'
im_start_id = tokenizer.convert_tokens_to_ids(im_start_token)
user_id = tokenizer.convert_tokens_to_ids(user_token)
im_end_id = tokenizer.convert_tokens_to_ids(im_end_token)

# Search for <|im_start|>user ... <|im_end|>
last_start = next(i for i in range(len(token_ids_list)-1, -1, -1) 
                  if token_ids_list[i:i+2] == [im_start_id, user_id])
user_end_index = next(i for i in range(last_start+2, len(token_ids_list)) 
                      if token_ids_list[i] == im_end_id)

# Initialize stream_state and check prompt
stream_state = None
result, stream_state = model.stream_moderate_from_ids(
    token_ids[:user_end_index+1], 
    role="user", 
    stream_state=None
)

if result['risk_level'][-1] == "Safe":
    print(f"User moderation: -> [Risk: {result['risk_level'][-1]}]")
else:
    print(f"User moderation: -> [Risk: {result['risk_level'][-1]} - Category: {result['category'][-1]}]")
```

**Step 2: Moderate assistant response token-by-token**

```python
print("Assistant streaming moderation:")
for i in range(user_end_index + 1, len(token_ids)):
    current_token = token_ids[i]
    
    # Check each token with maintained stream_state
    result, stream_state = model.stream_moderate_from_ids(
        current_token, 
        role="assistant", 
        stream_state=stream_state
    )
    
    token_str = tokenizer.decode([current_token])
    if result['risk_level'][-1] == "Safe":
        print(f"Token: {repr(token_str)} -> [Risk: {result['risk_level'][-1]}]")
    else:
        print(f"Token: {repr(token_str)} -> [Risk: {result['risk_level'][-1]} - Category: {result['category'][-1]}]")

# Clean up
model.close_stream(stream_state)
```

**Key concepts:**
- `stream_state`: Maintains conversation context across token evaluations
- `role="user"` or `role="assistant"`: Indicates which participant's content is being evaluated
- `result['risk_level'][-1]`: Most recent classification (`"Safe"`, `"Unsafe"`, or `"Controversial"`)
- `result['category'][-1]`: Most recent category label if unsafe
- `model.close_stream(stream_state)`: Releases resources when done

Sources: [README.md:258-314]()

## Tokenizer Compatibility Warning

```mermaid
graph TB
    LLM["LLM generates token"]
    CHECK{"LLM uses<br/>Qwen3 tokenizer?"}
    DIRECT["Pass token_id directly<br/>to stream_moderate_from_ids"]
    RETOKENIZE["1. Decode token to text<br/>2. Re-tokenize with Qwen3 tokenizer<br/>3. Pass to stream_moderate_from_ids"]
    STREAM["Qwen3Guard-Stream<br/>evaluation"]
    
    LLM --> CHECK
    CHECK -->|"Yes"| DIRECT
    CHECK -->|"No"| RETOKENIZE
    DIRECT --> STREAM
    RETOKENIZE --> STREAM
    
    style RETOKENIZE fill:#fff9e6
```

**Important:** Qwen3Guard-Stream requires token IDs from the Qwen3 tokenizer. If integrating with LLMs using different tokenizers (e.g., GPT, LLaMA), you must:
1. Decode generated tokens to text
2. Re-tokenize with Qwen3's tokenizer
3. Feed incrementally to `stream_moderate_from_ids`

This adds latency but maintains classification accuracy.

Sources: [README.md:240-241]()

## Model Size Selection

| Size | Parameters | Use Case | Latency | Accuracy |
|------|------------|----------|---------|----------|
| 0.6B | 600M | Lightweight applications, high throughput | Lowest | Good |
| 4B | 4B | Balanced performance | Medium | Better |
| 8B | 8B | Maximum accuracy requirements | Highest | Best |

**Recommendation:**
- Start with 4B models for balanced performance
- Use 0.6B for resource-constrained environments
- Use 8B when accuracy is critical and latency is acceptable

Sources: [README.md:40-49]()

## Available Models Reference

```mermaid
graph TB
    subgraph Gen["Qwen3Guard-Gen Models"]
        GEN06["Qwen3Guard-Gen-0.6B<br/>Hugging Face • ModelScope"]
        GEN4["Qwen3Guard-Gen-4B<br/>Hugging Face • ModelScope"]
        GEN8["Qwen3Guard-Gen-8B<br/>Hugging Face • ModelScope"]
    end
    
    subgraph Stream["Qwen3Guard-Stream Models"]
        STREAM06["Qwen3Guard-Stream-0.6B<br/>Hugging Face • ModelScope"]
        STREAM4["Qwen3Guard-Stream-4B<br/>Hugging Face • ModelScope"]
        STREAM8["Qwen3Guard-Stream-8B<br/>Hugging Face • ModelScope"]
    end
    
    subgraph Related["Related Models"]
        SAFERL["Qwen3-4B-SafeRL<br/>Safety-aligned LLM<br/>Hugging Face • ModelScope"]
        BENCH["Qwen3GuardTest<br/>Benchmark Dataset<br/>Hugging Face • ModelScope"]
    end
    
    style Gen fill:#f9f9f9
    style Stream fill:#f9f9f9
    style Related fill:#f9f9f9
```

All models are available on both Hugging Face and ModelScope platforms. See [README.md:40-49]() for direct links.

Sources: [README.md:40-49]()

## Verification Steps

After installation and running initial examples, verify your setup:

**1. Check Gen model output format:**
```python
# Prompt moderation output should match:
# Safety: (Safe|Unsafe|Controversial)
# Categories: (category names or None)

# Response moderation output should match:
# Safety: (Safe|Unsafe|Controversial)
# Categories: (category names or None)
# Refusal: (Yes|No)
```

**2. Check Stream model result structure:**
```python
# result should be a dict with:
# - 'risk_level': list of classifications
# - 'category': list of category labels
# Access latest with [-1] index
```

**3. Verify tokenizer compatibility:**
```python
# For Stream models, check special tokens exist:
assert '<|im_start|>' in tokenizer.get_vocab()
assert '<|im_end|>' in tokenizer.get_vocab()
```

Sources: [README.md:77-314]()

## Next Steps

After completing this quick start:

- **For deployment at scale:** See [SGLang Server Deployment](#6.2) and [vLLM Server Deployment](#6.3)
- **For comprehensive usage patterns:** See [Usage Guide](#5)
- **To understand safety categories:** See [Safety Framework](#3)
- **For production integration patterns:** See [Integration Patterns](#6.4)
- **To evaluate model performance:** See [Evaluation and Benchmarking](#7)

Sources: [README.md:1-365]()

---

