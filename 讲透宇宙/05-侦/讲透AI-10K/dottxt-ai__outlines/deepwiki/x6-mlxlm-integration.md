<!-- source: DeepWiki mcp.deepwiki.com · repo dottxt-ai/outlines · extra page MLXLM Integration · fetched 2026-11-19 -->

# MLXLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/models/mlxlm.md](docs/features/models/mlxlm.md)
- [outlines/models/mlxlm.py](outlines/models/mlxlm.py)
- [tests/models/test_mlxlm.py](tests/models/test_mlxlm.py)

</details>



## Purpose and Scope

This document describes the MLX integration for running language models on Apple Silicon using the `mlx_lm` library. The MLXLM integration is a **steerable model** backend that provides direct logits control for structured generation on macOS devices with Apple Silicon (M1, M2, M3, M4 chips).

For other local model backends, see [Transformers Integration](#2.2.1) and [LlamaCpp Integration](#2.2.2). For information about multimodal capabilities, see [Vision and Multimodal Models](#2.4) (note: MLXLM does not support multimodal inputs).

**Sources:** [outlines/models/mlxlm.py:1-266]()

## Overview

The MLXLM integration wraps the `mlx_lm` library to provide Outlines' structured generation capabilities on Apple Silicon. MLX is Apple's machine learning framework optimized for unified memory architecture, making it particularly efficient for local inference on Mac devices.

Key characteristics:
- **Platform**: Apple Silicon only (M1/M2/M3/M4 chips) [tests/models/test_mlxlm.py:28]()
- **Model Access**: Steerable (direct logits control) [outlines/models/mlxlm.py:10-11]()
- **Constraint Support**: JSON Schema, Regex, CFG, Enum/Literal [tests/models/test_mlxlm.py:88-110]()
- **Input Types**: String and Chat (no multimodal) [outlines/models/mlxlm.py:41-61]()
- **Generation Modes**: Single, batch (unconstrained only), streaming [outlines/models/mlxlm.py:125-245]()
- **Backend**: Uses OutlinesCore for constraint enforcement via `OutlinesLogitsProcessor` [outlines/models/mlxlm.py:10-11]()

**Sources:** [outlines/models/mlxlm.py:1-16](), [outlines/models/mlxlm.py:86-116](), [docs/features/models/mlxlm.md:7-13]()

## Architecture and Components

### Component Diagram

```mermaid
graph TB
    User["User Code"]
    Generator["outlines.Generator"]
    
    subgraph "MLXLM Integration"
        MLXLM["MLXLM<br/>[outlines/models/mlxlm.py]"]
        MLXLMTypeAdapter["MLXLMTypeAdapter<br/>[format_input, format_output_type]"]
        TransformerTokenizer["TransformerTokenizer<br/>[outlines/models/transformers.py]"]
    end
    
    subgraph "MLX Library Components"
        MLXModel["nn.Module<br/>[mlx_lm model]"]
        MLXTokenizer["PreTrainedTokenizer<br/>[mlx_lm tokenizer]"]
        MLXGenerate["mlx_lm.generate"]
        MLXBatchGenerate["mlx_lm.batch_generate"]
        MLXStreamGenerate["mlx_lm.stream_generate"]
    end
    
    subgraph "Constraint Enforcement"
        OutlinesLogitsProcessor["OutlinesLogitsProcessor<br/>[outlines/processors/__init__.py]"]
        Backend["OutlinesCore Backend"]
    end
    
    User --> Generator
    Generator --> MLXLM
    MLXLM --> MLXLMTypeAdapter
    MLXLM --> TransformerTokenizer
    MLXLM --> MLXModel
    MLXLM --> MLXTokenizer
    
    MLXLM --> MLXGenerate
    MLXLM --> MLXBatchGenerate
    MLXLM --> MLXStreamGenerate
    
    MLXLMTypeAdapter --> OutlinesLogitsProcessor
    Backend --> OutlinesLogitsProcessor
    
    MLXGenerate --> OutlinesLogitsProcessor
    MLXStreamGenerate --> OutlinesLogitsProcessor
```

**Sources:** [outlines/models/mlxlm.py:19-25](), [outlines/models/mlxlm.py:90-123](), [outlines/models/mlxlm.py:149-236]()

### Class Structure

The MLXLM integration consists of three primary classes:

| Class | Purpose | Key Methods/Attributes |
|-------|---------|----------------------|
| `MLXLM` | Model wrapper for mlx_lm models | `generate()`, `generate_batch()`, `generate_stream()` |
| `MLXLMTypeAdapter` | Type adapter for input/output formatting | `format_input()`, `format_output_type()` |
| `TransformerTokenizer` | Tokenizer wrapper for constraint enforcement | `encode()`, `decode()`, `vocabulary` |

**Sources:** [outlines/models/mlxlm.py:19-88](), [outlines/models/mlxlm.py:90-245](), [outlines/models/transformers.py:1-150]()

## Model Initialization

### Using the Factory Function

The `from_mlxlm()` factory function creates an `MLXLM` instance from an mlx_lm model and tokenizer:

```python
from_mlxlm(model: nn.Module, tokenizer: PreTrainedTokenizer) -> MLXLM
```

This function is defined at [outlines/models/mlxlm.py:247-265]() and wraps the `MLXLM` constructor.

### MLXLM Class Initialization

The `MLXLM` class constructor at [outlines/models/mlxlm.py:100-123]() performs the following setup:

1. **Stores the mlx_lm model**: `self.model = model` [outlines/models/mlxlm.py:115]()
2. **Stores the mlx_lm tokenizer**: `self.mlx_tokenizer = tokenizer` (used by mlx-lm's generate functions) [outlines/models/mlxlm.py:117]()
3. **Creates a TransformerTokenizer**: `self.tokenizer = TransformerTokenizer(tokenizer._tokenizer)` (used by logits processors) [outlines/models/mlxlm.py:119]()
4. **Creates the type adapter**: `self.type_adapter = MLXLMTypeAdapter(tokenizer=tokenizer, has_chat_template=...)` [outlines/models/mlxlm.py:120-123]()
5. **Sets tensor library name**: `self.tensor_library_name = "mlx"` [outlines/models/mlxlm.py:98]()

The dual tokenizer setup is necessary because `mlx_tokenizer` is required by mlx-lm's native generation functions, while `tokenizer` (TransformerTokenizer) is required by Outlines' logits processors for vocabulary mapping.

**Sources:** [outlines/models/mlxlm.py:90-123](), [tests/models/test_mlxlm.py:29-39]()

## Input Type Adaptation

### Type Adapter Flow

```mermaid
graph LR
    subgraph "Input Types"
        StrInput["str"]
        ChatInput["Chat"]
        InvalidInput["list/other"]
    end
    
    subgraph "MLXLMTypeAdapter"
        FormatInput["format_input()"]
        FormatStr["format_str_input()"]
        FormatChat["format_chat_input()"]
    end
    
    subgraph "Output"
        FormattedStr["str (template applied if has_chat_template)"]
        FormattedChat["str (chat template applied)"]
        Error["NotImplementedError"]
    end
    
    StrInput --> FormatInput
    ChatInput --> FormatInput
    InvalidInput --> FormatInput
    
    FormatInput --> FormatStr
    FormatInput --> FormatChat
    
    FormatStr --> FormattedStr
    FormatChat --> FormattedChat
    FormatInput --> Error
```

**Sources:** [outlines/models/mlxlm.py:26-67]()

### Supported Input Types

The `MLXLMTypeAdapter` class at [outlines/models/mlxlm.py:19-88]() uses `singledispatchmethod` to handle different input types:

#### String Input
- **Format**: Plain text string
- **Processing**: If `has_chat_template` is true, it wraps the string in a user message and applies the chat template. Otherwise, it returns the string unchanged.
- **Implementation**: [outlines/models/mlxlm.py:46-50]()

#### Chat Input
- **Format**: `Chat` object with messages [outlines/inputs.py:1-50]()
- **Processing**: 
  1. Validates that all message content is string (no multimodal) [outlines/models/mlxlm.py:54-61]()
  2. Applies tokenizer's chat template via `apply_chat_template` [outlines/models/mlxlm.py:63-67]()
  3. Sets `add_generation_prompt=True` [outlines/models/mlxlm.py:66]()
- **Validation**: Raises `ValueError` if any message content is not a string [outlines/models/mlxlm.py:58-61]()

#### Invalid Input Types
Any input type other than `str` or `Chat` raises a `NotImplementedError` with message: "The input type {type} is not available with mlx-lm. The available types are `str` and `Chat`." [outlines/models/mlxlm.py:41-44]()

**Sources:** [outlines/models/mlxlm.py:19-67](), [tests/models/test_mlxlm.py:69-71]()

## Output Type Adaptation

### Logits Processor Conversion

The `format_output_type()` method at [outlines/models/mlxlm.py:69-87]() converts Outlines' constraint types into the format expected by mlx-lm:

```python
def format_output_type(
    self, output_type: Optional[OutlinesLogitsProcessor] = None,
) -> Optional[List[OutlinesLogitsProcessor]]:
```

**Behavior**:
- If `output_type` is `None`: Returns `None` (unconstrained generation) [outlines/models/mlxlm.py:85-86]()
- If `output_type` is an `OutlinesLogitsProcessor`: Wraps it in a list `[output_type]` [outlines/models/mlxlm.py:87]()

The mlx-lm library expects logits processors to be passed as a list to its `logits_processors` parameter.

**Sources:** [outlines/models/mlxlm.py:69-87](), [outlines/models/mlxlm.py:155]()

## Generation Methods

### Generation Method Comparison

| Method | Input | Output Type Support | Batching | Streaming | Implementation |
|--------|-------|-------------------|----------|-----------|----------------|
| `generate()` | Single prompt | ✓ Yes | ✗ No | ✗ No | [125-157]() |
| `generate_batch()` | List of prompts | ✗ No | ✓ Yes | ✗ No | [159-216]() |
| `generate_stream()` | Single prompt | ✓ Yes | ✗ No | ✓ Yes | [218-245]() |

**Sources:** [outlines/models/mlxlm.py:125-245]()

### Single Generation

The `generate()` method at [outlines/models/mlxlm.py:125-157]() provides standard text generation:

**Process**:
1. Formats input using `self.type_adapter.format_input(model_input)` [outlines/models/mlxlm.py:154]()
2. Formats output type using `self.type_adapter.format_output_type(output_type)` [outlines/models/mlxlm.py:155]()
3. Calls `mlx_lm.generate()` with the model, tokenizer, and formatted parameters [outlines/models/mlxlm.py:151-157]()
4. Returns the generated string.

**Sources:** [outlines/models/mlxlm.py:125-157]()

### Batch Generation

The `generate_batch()` method at [outlines/models/mlxlm.py:159-216]() generates multiple outputs in parallel:

**Process**:
1. **Checks for output_type**: Raises `NotImplementedError` if provided [outlines/models/mlxlm.py:186-189]()
2. Formats each input in the list [outlines/models/mlxlm.py:191]()
3. Tokenizes each prompt with special token handling [outlines/models/mlxlm.py:202-207]()
4. Calls `mlx_lm.batch_generate()` with tokenized inputs [outlines/models/mlxlm.py:209-214]()
5. Returns `response.texts` [outlines/models/mlxlm.py:216]()

**Special token handling** [outlines/models/mlxlm.py:195-201]():
- Determines if BOS token should be added based on whether the prompt already starts with it.
- Uses `add_special_tokens` flag during tokenization.

**Limitation**: Does not support constrained generation. This is a limitation of the underlying `mlx_lm.batch_generate` function.

**Sources:** [outlines/models/mlxlm.py:159-216](), [tests/models/test_mlxlm.py:133-142]()

### Streaming Generation

The `generate_stream()` method at [outlines/models/mlxlm.py:218-245]() provides token-by-token streaming:

**Process**:
1. Formats input and output type [outlines/models/mlxlm.py:240-241]()
2. Calls `mlx_lm.stream_generate()` which returns a generator [outlines/models/mlxlm.py:236-242]()
3. Yields `gen_response.text` for each generated token [outlines/models/mlxlm.py:244-245]()

**Sources:** [outlines/models/mlxlm.py:218-245](), [tests/models/test_mlxlm.py:113-119]()

## Structured Generation Support

### Constraint Type Support

The MLXLM integration supports all major constraint types through the OutlinesCore backend:

| Constraint Type | Support | Example | Test Reference |
|----------------|---------|---------|----------------|
| JSON Schema | ✓ Full | Pydantic models, TypedDict | [test_mlxlm.py:95-101]() |
| Regex | ✓ Full | Pattern matching | [test_mlxlm.py:88-92]() |
| CFG | ✓ Full | Context-free grammars | [docs/features/models/mlxlm.md:195-230]() |
| Enum/Literal | ✓ Full | Multiple choice | [test_mlxlm.py:104-111]() |
| Simple Types | ✓ Full | int, float, bool | [docs/features/models/mlxlm.md:123-137]() |

**Sources:** [tests/models/test_mlxlm.py:88-111](), [docs/features/models/mlxlm.md:119-230]()

### Constraint Enforcement Flow

```mermaid
sequenceDiagram
    participant User
    participant MLXLM
    participant TypeAdapter["MLXLMTypeAdapter"]
    participant MLXGenerate["mlx_lm.generate"]
    participant LogitsProcessor["OutlinesLogitsProcessor"]
    
    User->>MLXLM: generate(prompt, output_type)
    MLXLM->>TypeAdapter: format_input(prompt)
    TypeAdapter-->>MLXLM: formatted_prompt
    
    MLXLM->>TypeAdapter: format_output_type(output_type)
    TypeAdapter-->>MLXLM: [logits_processor]
    
    MLXLM->>MLXGenerate: generate(model, tokenizer, prompt, logits_processors)
    
    loop "Each Token"
        MLXGenerate->>LogitsProcessor: process_logits(input_ids, logits)
        LogitsProcessor-->>MLXGenerate: constrained_logits
    end
    
    MLXGenerate-->>MLXLM: generated_text
    MLXLM-->>User: generated_text
```

**Sources:** [outlines/models/mlxlm.py:125-157](), [outlines/models/mlxlm.py:19-88]()

## Limitations and Constraints

### Platform Requirements

- **Apple Silicon Only**: Requires macOS with M1/M2/M3/M4 chips.
- **MLX Metal Support**: Requires `mlx.core.metal.is_available()` to return `True`.
- Tests are skipped when MLX is not available: [tests/models/test_mlxlm.py:28]()

**Sources:** [tests/models/test_mlxlm.py:16-28](), [docs/features/models/mlxlm.md:9-13]()

### Input Limitations

| Feature | Support | Error Message |
|---------|---------|---------------|
| String input | ✓ Supported | - |
| Chat input | ✓ Supported | - |
| Multimodal (images) | ✗ Not supported | "mlx-lm does not support multi-modal messages." |
| List input | ✗ Not supported | "The input type {type} is not available with mlx-lm." |

**Multimodal Validation**: [outlines/models/mlxlm.py:54-61]() checks that all message content is a string and raises `ValueError` if any non-string content is found.

**Sources:** [outlines/models/mlxlm.py:41-61](), [tests/models/test_mlxlm.py:69-71]()

### Generation Limitations

1. **No Batch Constrained Generation**
   - `generate_batch()` raises `NotImplementedError` if `output_type` is provided [outlines/models/mlxlm.py:186-189]().
   - Test: [tests/models/test_mlxlm.py:134-142]().

2. **Backend Selection**
   - Uses the `mlx` tensor library adapter [outlines/models/mlxlm.py:98]().
   - Logits processing is integrated directly into the `mlx_lm` generation loop via the `logits_processors` parameter [outlines/models/mlxlm.py:155]().

**Sources:** [outlines/models/mlxlm.py:98](), [outlines/models/mlxlm.py:155](), [outlines/models/mlxlm.py:186-189]()

---

