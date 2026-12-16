<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/LLaVA-UHD · extra page Integrating New VLMs · fetched 2026-11-22 -->

# Integrating New VLMs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VLMEvalKit/docs/en/advanced_guides/Development.md](VLMEvalKit/docs/en/advanced_guides/Development.md)

</details>



## Purpose and Scope

This document provides technical guidance for integrating new Vision-Language Models (VLMs) into the VLMEvalKit evaluation framework. It covers the mandatory API requirements, optional features, and implementation patterns for adding support for both locally-hosted PyTorch/HuggingFace models and API-based models.

For information about implementing custom benchmarks, see [Implementing Custom Benchmarks](#3.5.1). For general VLMEvalKit architecture, see [Architecture and Design](#3.2).

---

## Core Integration Requirements

### The `generate_inner` Method

Every VLM integrated into VLMEvalKit **must implement** the `generate_inner(msgs, dataset=None)` method. This is the unified interface that the evaluation pipeline uses to obtain predictions from any model.

**Method Signature:**
```python
def generate_inner(self, msgs, dataset=None) -> str:
    """
    Args:
        msgs: Multi-modal message in list[dict] format
        dataset: Optional dataset name for inference strategy switching
    
    Returns:
        str: The model's prediction/response
    """
```

The method receives multi-modal messages and returns a single string prediction. The optional `dataset` parameter allows models to implement dataset-specific inference strategies if needed.

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:62-70]()

---

### Multi-Modal Message Format

VLMEvalKit uses a standardized multi-modal message format that supports arbitrarily interleaved images and text.

#### Message Structure

```mermaid
graph TB
    subgraph "Multi-Modal Message Structure"
        MSG["msgs: list[dict]"]
        DICT1["dict 1"]
        DICT2["dict 2"]
        DICT3["dict 3"]
        DICTN["dict N"]
        
        MSG --> DICT1
        MSG --> DICT2
        MSG --> DICT3
        MSG --> DICTN
        
        subgraph "Dictionary Format"
            TYPE["'type': str"]
            VALUE["'value': str"]
        end
        
        DICT1 -.contains.-> TYPE
        DICT1 -.contains.-> VALUE
        
        subgraph "Type Options"
            IMG_TYPE["'image'"]
            TXT_TYPE["'text'"]
        end
        
        TYPE --> IMG_TYPE
        TYPE --> TXT_TYPE
        
        subgraph "Value Options for Image"
            LOCAL["Local file path"]
            URL["Image URL"]
        end
        
        subgraph "Value Options for Text"
            PROMPT["Text prompt string"]
        end
        
        IMG_TYPE --> LOCAL
        IMG_TYPE --> URL
        TXT_TYPE --> PROMPT
    end
```

**Message Format Specification:**

| Field | Type | Description |
|-------|------|-------------|
| `type` | `str` | Message type: `"image"` or `"text"` |
| `value` | `str` | For `"image"`: local path or URL<br>For `"text"`: prompt string |

#### Example Messages

```python
# Single image with text prompt
IMAGE_PTH = 'assets/apple.jpg'
msg1 = [
    dict(type='image', value=IMAGE_PTH),
    dict(type='text', value='What is in this image?')
]

# Multiple images with text
IMAGE_URL = 'https://raw.githubusercontent.com/open-compass/VLMEvalKit/main/assets/apple.jpg'
msg2 = [
    dict(type='image', value=IMAGE_URL),
    dict(type='image', value=IMAGE_URL),
    dict(type='text', value='How many apples are there in these images?')
]

# Simplified string list format (auto-converted)
msg3 = [IMAGE_PTH, 'What is in this image?']
```

VLMEvalKit also accepts simplified string lists that are automatically converted to the dictionary format.

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:64-97]()

---

### Model Class Structure

All VLM implementations are located in the `vlmeval/vlm` directory. A minimal model integration requires inheriting from an appropriate base class and implementing `generate_inner`.

```mermaid
flowchart TB
    subgraph "VLM Class Hierarchy"
        BASE["Base VLM Class"]
        CUSTOM["Custom VLM Implementation"]
        
        BASE --> CUSTOM
        
        subgraph "Mandatory Method"
            GEN["generate_inner(msgs, dataset)"]
        end
        
        subgraph "Optional Methods"
            USE["use_custom_prompt(dataset)"]
            BUILD["build_prompt(line, dataset)"]
            CHAT["chat_inner(message, dataset)"]
        end
        
        subgraph "Class Attributes"
            INTERLEAVE["INTERLEAVE = True/False"]
        end
        
        CUSTOM --> GEN
        CUSTOM -.optional.-> USE
        CUSTOM -.optional.-> BUILD
        CUSTOM -.optional.-> CHAT
        CUSTOM -.optional.-> INTERLEAVE
    end
    
    subgraph "Evaluation Pipeline"
        REGISTRY["Model Registry<br>vlmeval/config.py"]
        EVAL["Evaluation Script"]
        
        REGISTRY --> EVAL
        EVAL --> GEN
    end
```

**Key Class Attributes:**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `INTERLEAVE` | `bool` | Set to `False` if model doesn't support interleaved images/text |

When `INTERLEAVE = False`, use `self.message_to_promptimg(message, dataset=dataset)` to extract the first image and concatenated text.

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:62-70]()

---

## Handling Non-Interleaved Models

Many VLMs do not support multiple images or interleaved image-text sequences. VLMEvalKit provides helper methods for these cases.

```mermaid
sequenceDiagram
    participant EP as "Evaluation Pipeline"
    participant VLM as "VLM Class"
    participant HELPER as "message_to_promptimg"
    
    Note over VLM: INTERLEAVE = False
    
    EP->>VLM: "generate_inner(msgs, dataset)"
    activate VLM
    
    VLM->>HELPER: "message_to_promptimg(msgs, dataset)"
    activate HELPER
    
    Note over HELPER: Extract first image<br>Concatenate text messages
    
    HELPER-->>VLM: "(prompt_str, image_path)"
    deactivate HELPER
    
    VLM->>VLM: "Model-specific inference"
    
    VLM-->>EP: "prediction: str"
    deactivate VLM
```

**Implementation Pattern:**

```python
class MyVLM:
    INTERLEAVE = False  # Model doesn't support interleaving
    
    def generate_inner(self, msgs, dataset=None):
        # Extract first image and concatenated text
        prompt, image_path = self.message_to_promptimg(msgs, dataset=dataset)
        
        # Use model-specific inference
        response = self.model.generate(image_path, prompt)
        return response
```

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:70-71]()

---

## Optional Features

### Custom Prompt Building

Models can implement custom prompt building strategies for specific datasets by implementing two optional methods:

```mermaid
graph TB
    subgraph "Custom Prompt System"
        DATASET["dataset: str"]
        
        USE_CHECK["use_custom_prompt(dataset)"]
        BUILD["build_prompt(line, dataset)"]
        DEFAULT["Default Prompt Builder"]
        CUSTOM["Custom Prompt Builder"]
        
        DATASET --> USE_CHECK
        
        USE_CHECK -->|"returns True"| BUILD
        USE_CHECK -->|"returns False"| DEFAULT
        
        BUILD --> CUSTOM
        DEFAULT --> |"standard format"| OUTPUT1["Multi-modal Message"]
        CUSTOM --> |"dataset-specific"| OUTPUT2["Multi-modal Message"]
    end
    
    subgraph "Input Data"
        LINE["line: dict<br>sample data"]
        LINE --> BUILD
    end
```

**Method Specifications:**

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `use_custom_prompt(dataset)` | `bool` | Check if custom prompt should be used for this dataset |
| `build_prompt(line, dataset)` | `list[dict]` | Build custom multi-modal message for the sample |

**Implementation Example:**

```python
def use_custom_prompt(self, dataset):
    """Return True for datasets requiring custom prompts"""
    custom_datasets = ['MMBench', 'SEEDBench_IMG']
    return dataset in custom_datasets

def build_prompt(self, line, dataset=None):
    """Build dataset-specific prompt"""
    if dataset == 'MMBench':
        # Custom MMBench prompt format
        prompt = f"Question: {line['question']}\nOptions: {line['options']}"
    else:
        prompt = line['question']
    
    return [
        dict(type='image', value=line['image_path']),
        dict(type='text', value=prompt)
    ]
```

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:99-107]()

---

### Multi-Turn Chat Support

Models can optionally support multi-turn chat evaluation by implementing the `chat_inner(message, dataset)` method.

```mermaid
sequenceDiagram
    participant USER as "User"
    participant EVAL as "Evaluation Pipeline"
    participant VLM as "VLM.chat_inner"
    
    Note over EVAL: Build chat history
    
    EVAL->>VLM: "[{role:'user', content:msg1}]"
    VLM-->>EVAL: "response1"
    
    EVAL->>VLM: "[{role:'user', content:msg1},<br>{role:'assistant', content:response1},<br>{role:'user', content:msg2}]"
    VLM-->>EVAL: "response2"
    
    EVAL->>VLM: "[..., {role:'user', content:msg3}]"
    VLM-->>EVAL: "response3"
    
    Note over VLM: Last role must be 'user'<br>Roles alternate: user/assistant
```

**Chat Message Format:**

```python
message = [
    dict(role='user', content=msg1),
    dict(role='assistant', content=msg2),
    dict(role='user', content=msg3),
    dict(role='assistant', content=msg4),
    # ... must end with user role
    dict(role='user', content=msgn),
]

response = model.chat(message)
```

**Requirements:**
- Message list must contain an odd number of utterances
- Roles must alternate between `"user"` and `"assistant"`
- Last message must have role `"user"`
- Each `content` field is a multi-modal message in the standard format

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:108-126]()

---

## Implementation Patterns by Model Type

### Pattern 1: Non-Interleaved Local Model

For models that do not support multiple images or interleaved content.

```mermaid
graph LR
    subgraph "Example: glm-4v-9b"
        CLASS["GLM4v9BModel"]
        INTERLEAVE_FLAG["INTERLEAVE = False"]
        GEN_METHOD["generate_inner()"]
        MSG_TO_PROMPT["message_to_promptimg()"]
        
        CLASS --> INTERLEAVE_FLAG
        CLASS --> GEN_METHOD
        GEN_METHOD --> MSG_TO_PROMPT
    end
    
    subgraph "Characteristics"
        NO_MULTI["Single image only"]
        NO_INTER["No interleaving"]
        NO_CUSTOM["No custom prompts"]
    end
    
    CLASS -.exhibits.-> NO_MULTI
    CLASS -.exhibits.-> NO_INTER
    CLASS -.exhibits.-> NO_CUSTOM
```

**Example PR:** [[Model] Support glm-4v-9b](https://github.com/open-compass/VLMEvalKit/pull/221)

**Key Features:**
- Sets `INTERLEAVE = False`
- Uses `message_to_promptimg()` helper
- Implements only `generate_inner()`
- No custom prompt building

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:130]()

---

### Pattern 2: Interleaved Model with Custom Prompts

For advanced models supporting interleaved content and dataset-specific prompts.

```mermaid
graph TB
    subgraph "Example: MiniCPM-Llama3-V-2.5"
        CLASS2["MiniCPMLlama3V25"]
        INTERLEAVE_FLAG2["INTERLEAVE = True"]
        GEN_METHOD2["generate_inner()"]
        USE_CUSTOM["use_custom_prompt()"]
        BUILD_PROMPT["build_prompt()"]
        
        CLASS2 --> INTERLEAVE_FLAG2
        CLASS2 --> GEN_METHOD2
        CLASS2 --> USE_CUSTOM
        CLASS2 --> BUILD_PROMPT
        
        USE_CUSTOM -.controls.-> BUILD_PROMPT
    end
    
    subgraph "Characteristics"
        MULTI["Multiple images"]
        INTER["Interleaved support"]
        CUSTOM["Dataset-specific prompts"]
    end
    
    CLASS2 -.exhibits.-> MULTI
    CLASS2 -.exhibits.-> INTER
    CLASS2 -.exhibits.-> CUSTOM
```

**Example PR:** [Add MiniCPM-Llama3-V-2.5](https://github.com/open-compass/VLMEvalKit/pull/205)

**Key Features:**
- Sets `INTERLEAVE = True`
- Handles multiple interleaved images
- Implements `use_custom_prompt()` and `build_prompt()`
- Dataset-aware inference strategies

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:131]()

---

### Pattern 3: API-Based Models

For proprietary models accessed through API endpoints.

```mermaid
graph TB
    subgraph "Example: GLM-V API"
        API_CLASS["GLMVAPIModel"]
        API_KEY["API Key Configuration"]
        RATE_LIMIT["Rate Limiting"]
        GEN_API["generate_inner()"]
        HTTP_CLIENT["HTTP Client"]
        
        API_CLASS --> API_KEY
        API_CLASS --> RATE_LIMIT
        API_CLASS --> GEN_API
        GEN_API --> HTTP_CLIENT
    end
    
    subgraph "API Configuration"
        ENV_FILE[".env file"]
        API_ENDPOINT["API Endpoint URL"]
        AUTH["Authentication"]
        
        ENV_FILE --> API_KEY
        API_ENDPOINT --> HTTP_CLIENT
        AUTH --> HTTP_CLIENT
    end
    
    subgraph "Error Handling"
        RETRY["Retry Logic"]
        TIMEOUT["Timeout Handling"]
        FALLBACK["Fallback Strategies"]
        
        HTTP_CLIENT --> RETRY
        HTTP_CLIENT --> TIMEOUT
        HTTP_CLIENT --> FALLBACK
    end
```

**Example PR:** [Feature add glmv](https://github.com/open-compass/VLMEvalKit/pull/201)

**Key Features:**
- API authentication and key management
- HTTP request/response handling
- Rate limiting and retry logic
- Error handling and timeouts
- Cost tracking (optional)

**API Configuration Requirements:**
- Store API keys in `.env` file (see [API Keys and Credentials](#4.2))
- Configure endpoint URLs in model class
- Implement proper error handling for API failures

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:132]()

---

## Model Registration and Configuration

After implementing the VLM class, you must register it in the VLMEvalKit configuration system.

```mermaid
graph TB
    subgraph "Registration Process"
        IMPL["Implement VLM Class<br>vlmeval/vlm/your_model.py"]
        IMPORT["Import in<br>vlmeval/vlm/__init__.py"]
        REGISTER["Register in<br>vlmeval/config.py"]
        
        IMPL --> IMPORT
        IMPORT --> REGISTER
    end
    
    subgraph "Configuration Registry"
        CONFIG["vlmeval/config.py"]
        SUPPORTED["supported_VLM dict"]
        MODEL_NAME["Model identifier"]
        MODEL_CLASS["Model class reference"]
        
        CONFIG --> SUPPORTED
        SUPPORTED --> MODEL_NAME
        MODEL_NAME --> MODEL_CLASS
    end
    
    subgraph "Usage"
        CLI["Command Line"]
        RUN_SCRIPT["run.py"]
        EVAL_PIPELINE["Evaluation Pipeline"]
        
        CLI --> RUN_SCRIPT
        RUN_SCRIPT --> SUPPORTED
        SUPPORTED --> EVAL_PIPELINE
    end
    
    REGISTER --> SUPPORTED
```

**Registration Steps:**

1. **Implement VLM class** in `vlmeval/vlm/your_model.py`
2. **Import in module init** at `vlmeval/vlm/__init__.py`:
   ```python
   from .your_model import YourModel
   ```
3. **Register in config** at `vlmeval/config.py`:
   ```python
   supported_VLM = {
       'your_model': YourModel,
       'your_model_variant': partial(YourModel, config='variant'),
       # ... other models
   }
   ```

**Model Naming Conventions:**

| Pattern | Example | Purpose |
|---------|---------|---------|
| Base name | `'llava-uhd'` | Default configuration |
| Variant name | `'llava-uhd-144-7b'` | Specific size/version |
| API name | `'gpt4v'` | API-based model |

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:58-60]()

---

## Implementation Checklist

Use this checklist when integrating a new VLM:

### Mandatory Requirements

- [ ] Create model class in `vlmeval/vlm/your_model.py`
- [ ] Implement `generate_inner(msgs, dataset=None)` method
- [ ] Handle multi-modal message format correctly
- [ ] Set `INTERLEAVE` attribute appropriately
- [ ] Import class in `vlmeval/vlm/__init__.py`
- [ ] Register in `vlmeval/config.py`

### Optional Features

- [ ] Implement `use_custom_prompt(dataset)` if needed
- [ ] Implement `build_prompt(line, dataset)` for custom prompts
- [ ] Implement `chat_inner(message, dataset)` for multi-turn support
- [ ] Add dataset-specific inference strategies
- [ ] Configure API keys (for API models)

### Testing and Validation

- [ ] Test on a small benchmark subset
- [ ] Verify output format is valid string
- [ ] Check handling of edge cases (empty images, long prompts)
- [ ] Validate interleaved input handling (if applicable)
- [ ] Run full evaluation on at least one benchmark
- [ ] Compare results with expected performance

### Documentation and Contribution

- [ ] Add model description to `vlmeval/config.py` comments
- [ ] Update model support list in documentation
- [ ] Run pre-commit checks before submitting PR
- [ ] Include example usage in PR description

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:134-144]()

---

## Pre-Commit Checks

Before submitting a pull request to add a new VLM, run the pre-commit checks to ensure code quality:

```bash
# Install pre-commit hook
pip install pre-commit
pre-commit install

# Run checks on all files
pre-commit run --all-files

# If checks pass, commit your changes
git add .
git commit -m "Add support for YourModel"
```

**Pre-commit checks include:**
- Code formatting (black, isort)
- Linting (flake8)
- Type checking
- Import sorting
- Trailing whitespace removal

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:134-144]()

---

## Complete Integration Example

This example shows a minimal but complete VLM integration:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Code as "vlmeval/vlm/example.py"
    participant Init as "__init__.py"
    participant Config as "config.py"
    participant Eval as "Evaluation System"
    
    Dev->>Code: "1. Implement ExampleVLM"
    Note over Code: class ExampleVLM:<br>  INTERLEAVE = True<br>  def generate_inner(...)
    
    Dev->>Init: "2. Import model"
    Note over Init: from .example import ExampleVLM
    
    Dev->>Config: "3. Register model"
    Note over Config: supported_VLM = {<br>  'example': ExampleVLM<br>}
    
    Dev->>Dev: "4. Run pre-commit"
    Note over Dev: pre-commit run --all-files
    
    Dev->>Eval: "5. Test integration"
    Note over Eval: python run.py --model example<br>  --data MMBench_DEV_EN
    
    Eval->>Code: "Call generate_inner()"
    Code-->>Eval: "Return predictions"
    
    Eval->>Dev: "Output results.xlsx"
    
    Dev->>Dev: "6. Submit PR"
    Note over Dev: Include test results<br>and example usage
```

**File Structure:**
```
vlmeval/
├── vlm/
│   ├── __init__.py          # Import your model
│   ├── example.py           # Your model implementation
│   └── ...
├── config.py                # Register your model
└── ...
```

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:58-144]()

---

## Common Issues and Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| `KeyError: 'your_model'` | Model not registered | Add to `supported_VLM` in `config.py` |
| Multi-image support error | `INTERLEAVE = True` but not handled | Implement proper interleave logic or set `INTERLEAVE = False` |
| Custom prompt not applied | `use_custom_prompt()` not implemented | Implement both `use_custom_prompt()` and `build_prompt()` |
| API timeout | No retry logic | Add exponential backoff retry mechanism |
| Memory overflow | Large images not resized | Add image preprocessing/resizing in `generate_inner()` |
| Type error on output | Returning non-string | Ensure `generate_inner()` returns `str` type |

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:1-144]()

---

