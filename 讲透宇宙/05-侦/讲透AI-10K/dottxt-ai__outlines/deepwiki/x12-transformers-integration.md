<!-- source: DeepWiki mcp.deepwiki.com · repo dottxt-ai/outlines · extra page Transformers Integration · fetched 2026-11-19 -->

# Transformers Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/models/transformers.md](docs/features/models/transformers.md)
- [docs/features/models/transformers_multimodal.md](docs/features/models/transformers_multimodal.md)
- [outlines/models/tokenizer.py](outlines/models/tokenizer.py)
- [outlines/models/transformers.py](outlines/models/transformers.py)
- [tests/models/test_llamacpp_type_adapter.py](tests/models/test_llamacpp_type_adapter.py)
- [tests/models/test_mlxlm_type_adapter.py](tests/models/test_mlxlm_type_adapter.py)
- [tests/models/test_tokenizer.py](tests/models/test_tokenizer.py)
- [tests/models/test_transformers.py](tests/models/test_transformers.py)
- [tests/models/test_transformers_multimodal.py](tests/models/test_transformers_multimodal.py)
- [tests/models/test_transformers_multimodal_type_adapter.py](tests/models/test_transformers_multimodal_type_adapter.py)
- [tests/models/test_transformers_type_adapter.py](tests/models/test_transformers_type_adapter.py)
- [tests/models/test_vllm_offline_type_adapter.py](tests/models/test_vllm_offline_type_adapter.py)

</details>



The Transformers integration provides support for HuggingFace Transformers models within Outlines, enabling structured generation through direct logits manipulation. This integration is categorized as a **steerable model**, meaning Outlines has complete access to the model's logits during generation, allowing precise constraint enforcement through logits processors.

This page covers both text-only models (via the `Transformers` class) and multimodal models (via the `TransformersMultiModal` class). For information about other local model backends, see [LlamaCpp Integration](#2.2.2) and [MLXLM Integration](#2.2.3). For API-based models that don't provide logits access, see [API-Based Models](#2.1).

**Sources:** [outlines/models/transformers.py:1-23]()

---

## Architecture Overview

The Transformers integration follows the standard Outlines adapter pattern with several specialized components:

### Natural Language Space to Code Entity Space: Architecture
Title: Transformers Integration Architecture
```mermaid
graph TB
    subgraph "Entry Point"
        from_transformers["from_transformers()"]
    end
    
    subgraph "Model Classes"
        Transformers["Transformers<br/>(text-only models)"]
        TransformersMultiModal["TransformersMultiModal<br/>(multimodal models)"]
    end
    
    subgraph "Type Adapters"
        TransformersTypeAdapter["TransformersTypeAdapter<br/>format_input()<br/>format_output_type()"]
        TransformersMultiModalTypeAdapter["TransformersMultiModalTypeAdapter<br/>format_input()<br/>format_output_type()"]
    end
    
    subgraph "Tokenizer"
        TransformerTokenizer["TransformerTokenizer<br/>(Outlines protocol wrapper)"]
        HFTokenizer["PreTrainedTokenizer"]
    end
    
    subgraph "HuggingFace Components"
        PreTrainedModel["PreTrainedModel<br/>(model.generate())"]
        PreTrainedTokenizerClass["PreTrainedTokenizer/<br/>PreTrainedTokenizerFast"]
        ProcessorMixin["ProcessorMixin<br/>(multimodal processor)"]
    end
    
    from_transformers -->|tokenizer| Transformers
    from_transformers -->|processor| TransformersMultiModal
    
    Transformers --> TransformersTypeAdapter
    TransformersMultiModal --> TransformersMultiModalTypeAdapter
    
    Transformers --> TransformerTokenizer
    TransformersMultiModal --> TransformerTokenizer
    
    TransformerTokenizer --> HFTokenizer
    HFTokenizer --> PreTrainedTokenizerClass
    
    Transformers --> PreTrainedModel
    TransformersMultiModal --> PreTrainedModel
    TransformersMultiModal --> ProcessorMixin
```

**Sources:** [outlines/models/transformers.py:133-196](), [outlines/models/transformers.py:198-413](), [outlines/models/transformers.py:415-601](), [outlines/models/transformers.py:603-684](), [outlines/models/transformers.py:686-733]()

---

## Model Factory Function

### `from_transformers()`

The `from_transformers()` function serves as the unified entry point for creating Outlines model instances from HuggingFace models. It automatically detects whether to instantiate a text-only or multimodal model based on the second argument type.

Title: Factory Function Logic
```mermaid
graph LR
    Input["from_transformers(model,<br/>tokenizer_or_processor,<br/>device_dtype)"]
    
    Check{"Is second arg<br/>ProcessorMixin?"}
    
    TextModel["Transformers<br/>(text-only)"]
    MultiModalModel["TransformersMultiModal<br/>(multimodal)"]
    
    Input --> Check
    Check -->|"No<br/>(PreTrainedTokenizer)"| TextModel
    Check -->|"Yes"| MultiModalModel
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | `PreTrainedModel` | HuggingFace model instance (e.g., from `AutoModelForCausalLM`) |
| `tokenizer_or_processor` | `PreTrainedTokenizer` or `ProcessorMixin` | Tokenizer for text models, processor for multimodal |
| `device_dtype` | `Optional[torch.dtype]` | Optional dtype for model tensors |

**Sources:** [outlines/models/transformers.py:686-733]()

---

## Model Classes

### Transformers Class

The `Transformers` class wraps HuggingFace text models and implements the steerable model interface. It manages model initialization, input preparation, generation orchestration, and output decoding.

#### Key Responsibilities

| Responsibility | Methods | Description |
|---------------|---------|-------------|
| **Initialization** | `__init__()` | Wraps model and tokenizer, creates type adapter |
| **Input Preparation** | `_prepare_model_inputs()` | Converts user inputs to model-ready tensors |
| **Generation** | `generate()`, `generate_batch()` | Orchestrates constrained generation |
| **Output Decoding** | `_decode_generation()` | Converts token IDs to strings |

#### Supported Model Types

The integration supports multiple HuggingFace model architectures:

- **Decoder-only models** (`PreTrainedModelForCausalLM`): GPT, Llama, Mistral, etc. [outlines/models/transformers.py:252-254]()
- **Encoder-decoder models** (`PreTrainedModelForSeq2Seq`): BART, T5, etc. [outlines/models/transformers.py:256-258]()
- **State-space models** (`PreTrainedMambaForCausalLM`): Mamba architectures [outlines/models/transformers.py:260-262]()

**Sources:** [outlines/models/transformers.py:198-413](), [tests/models/test_transformers.py:32-49]()

#### Generation Flow

Title: Generation Execution Flow
```mermaid
sequenceDiagram
    participant User
    participant Transformers
    participant TypeAdapter
    participant TransformerTokenizer
    participant HFModel as "HuggingFace Model"
    participant Backend as "Logits Processor"
    
    User->>Transformers: generate(input, output_type)
    Transformers->>TypeAdapter: format_input(input)
    TypeAdapter-->>Transformers: formatted_prompt
    
    Transformers->>TransformerTokenizer: encode(prompt)
    TransformerTokenizer-->>Transformers: input_ids, attention_mask
    
    Transformers->>TypeAdapter: format_output_type(output_type)
    TypeAdapter-->>Transformers: LogitsProcessorList
    
    Transformers->>HFModel: generate(input_ids, logits_processor)
    
    loop "Each token generation"
        HFModel->>Backend: process_logits(token_ids, logits)
        Backend-->>HFModel: constrained_logits
    end
    
    HFModel-->>Transformers: generated_token_ids
    Transformers->>TransformerTokenizer: decode(token_ids)
    TransformerTokenizer-->>Transformers: decoded_text
    Transformers-->>User: result
```

**Sources:** [outlines/models/transformers.py:305-349](), [outlines/models/transformers.py:382-396]()

---

### TransformersMultiModal Class

The `TransformersMultiModal` class extends `Transformers` to support vision and audio models through HuggingFace processors. It handles multimodal input preparation by processing both text and asset data (images, videos, audio).

#### Key Differences from Transformers

| Aspect | Transformers | TransformersMultiModal |
|--------|-------------|------------------------|
| **Second Constructor Arg** | `PreTrainedTokenizer` | `ProcessorMixin` |
| **Input Format** | `str` or `Chat` | `list` (text + assets) or `Chat` |
| **Input Processing** | Tokenizer only | Processor (handles text + assets) |
| **Type Adapter** | `TransformersTypeAdapter` | `TransformersMultiModalTypeAdapter` |

#### Processor Configuration

The class automatically configures the processor for batch processing:

```python
# Key initialization from outlines/models/transformers.py:638-641
self.processor = processor
self.processor.padding_side = "left"
self.processor.pad_token = "[PAD]"
```

**Sources:** [outlines/models/transformers.py:603-684](), [tests/models/test_transformers_multimodal.py:51-62]()

---

## Type Adapters

Type adapters implement the `ModelTypeAdapter` protocol, providing two critical transformations:

1. **Input Formatting**: Convert user inputs to model-specific format
2. **Output Type Formatting**: Convert constraint specifications to logits processors

### TransformersTypeAdapter

Handles text-only model input/output formatting.

Title: Text Input Formatting Dispatch
```mermaid
graph TD
    FormatInput["format_input()"]
    
    StrDispatch["@format_input.register(str)"]
    ChatDispatch["@format_input.register(Chat)"]
    
    StrHandler["format_str_input():<br/>return prompt as-is"]
    ChatHandler["format_chat_input():<br/>apply_chat_template()"]
    
    FormatInput --> StrDispatch
    FormatInput --> ChatDispatch
    
    StrDispatch --> StrHandler
    ChatDispatch --> ChatHandler
```

| Input Type | Method | Transformation |
|------------|--------|----------------|
| `str` | `format_str_input()` | Pass through unchanged (or wrap in chat if `has_chat_template` is True) [outlines/models/transformers.py:160-165]() |
| `Chat` | `format_chat_input()` | Apply tokenizer's chat template with `add_generation_prompt=True` [outlines/models/transformers.py:166-172]() |

**Sources:** [outlines/models/transformers.py:133-196](), [tests/models/test_transformers_type_adapter.py:48-62]()

#### Output Type Formatting

The `format_output_type()` method wraps an `OutlinesLogitsProcessor` in a HuggingFace `LogitsProcessorList`:

```python
# From outlines/models/transformers.py:174-195
def format_output_type(
    self,
    output_type: Optional[OutlinesLogitsProcessor] = None,
) -> Optional["LogitsProcessorList"]:
    from transformers import LogitsProcessorList
    
    if output_type is not None:
        return LogitsProcessorList([output_type])
    return None
```

**Sources:** [outlines/models/transformers.py:174-195](), [tests/models/test_transformers_type_adapter.py:72-82]()

---

### TransformersMultiModalTypeAdapter

Handles multimodal model input/output formatting with complex asset processing logic.

Title: Multimodal Input Processing Components
```mermaid
graph TD
    FormatInput["format_input()"]
    
    ListDispatch["@format_input.register(list)"]
    ChatDispatch["@format_input.register(Chat)"]
    
    ListHandler["format_list_input():<br/>{'text': prompt,<br/>'images': [...]}"]
    ChatHandler["format_chat_input():<br/>process messages<br/>+ assets"]
    
    ExtractAssets["_extract_assets_from_content()"]
    FormatAsset["_format_asset_for_template()"]
    PrepareMessage["_prepare_message()"]
    
    FormatInput --> ListDispatch
    FormatInput --> ChatDispatch
    
    ListDispatch --> ListHandler
    ChatDispatch --> ChatHandler
    
    ChatHandler --> PrepareMessage
    PrepareMessage --> ExtractAssets
    PrepareMessage --> FormatAsset
```

#### List Input Format

When the input is a list `[prompt, asset1, asset2, ...]`, the adapter:

1. Extracts the first element as the text prompt
2. Groups remaining assets by type (all must be same type)
3. Returns a dictionary with appropriate keys:

| Asset Type | Output Keys | Example |
|------------|-------------|---------|
| `Image` | `text`, `images` | `{"text": "...", "images": [img1, img2]}` |
| `Audio` | `text`, `audio` | `{"text": "...", "audio": [aud1]}` |
| `Video` | `text`, `videos` | `{"text": "...", "videos": [vid1]}` |

**Sources:** [outlines/models/transformers.py:545-577](), [tests/models/test_transformers_multimodal_type_adapter.py:56-76]()

#### Chat Input Format

For `Chat` inputs, the adapter processes each message's content:

Title: Chat Content Processing Logic
```mermaid
graph TD
    ProcessChat["Process Chat messages"]
    
    CheckContent{"content type?"}
    
    StringContent["String:<br/>{'role': role,<br/>'content': text}"]
    ListContent["List:<br/>Check format"]
    
    CheckListFormat{"List items<br/>all dicts?"}
    
    HFFormat["HF multimodal template:<br/>[{'type': 'text', 'text': ...},<br/>{'type': 'image', 'image': ...}]"]
    SimpleFormat["Simple format:<br/>[text, asset1, asset2]"]
    
    ConvertToHF["Convert to HF format"]
    ExtractAssets["Extract assets"]
    
    ProcessChat --> CheckContent
    CheckContent -->|string| StringContent
    CheckContent -->|list| ListContent
    
    ListContent --> CheckListFormat
    CheckListFormat -->|Yes| HFFormat
    CheckListFormat -->|No| SimpleFormat
    
    SimpleFormat --> ConvertToHF
    HFFormat --> ExtractAssets
    ConvertToHF --> ExtractAssets
```

**Supported Content Formats:**

1. **String content**: `{"role": "user", "content": "Hello"}` [outlines/models/transformers.py:448-450]()
2. **Simple list**: `{"role": "user", "content": ["Describe this:", Image(...)]}` [outlines/models/transformers.py:451-453]()
3. **HF multimodal template**: `{"role": "user", "content": [{"type": "text", "text": "..."}, {"type": "image", "image": Image(...)}]}` [outlines/models/transformers.py:454-456]()

**Sources:** [outlines/models/transformers.py:443-487](), [outlines/models/transformers.py:489-529](), [tests/models/test_transformers_multimodal_type_adapter.py:78-99]()

#### Asset Validation

The adapter performs strict validation on assets:

| Validation | Error Condition | Error Message |
|------------|----------------|---------------|
| Type key presence | Missing `'type'` in dict | "Each item in the content list must be a dictionary with a 'type' key" [outlines/models/transformers.py:491-495]() |
| Asset key matching | Type is 'image' but no 'image' key | "Item with type 'image' must contain a 'image' key" [outlines/models/transformers.py:500-503]() |
| Asset type validity | Asset is not `Image`, `Video`, or `Audio` | "Assets must be of type `Image`, `Video` or `Audio`" [outlines/models/transformers.py:514-518]() |
| Multiple keys | Dict has `'type'` + multiple asset keys | "Found item with multiple keys" [outlines/models/transformers.py:519-523]() |

**Sources:** [outlines/models/transformers.py:489-529](), [tests/models/test_transformers_multimodal_type_adapter.py:148-173](), [tests/models/test_transformers_multimodal_type_adapter.py:175-188]()

---

## TransformerTokenizer

The `TransformerTokenizer` class wraps a HuggingFace tokenizer to implement Outlines' `Tokenizer` protocol, ensuring compatibility with the backend constraint enforcement systems.

### Key Responsibilities

Title: Tokenizer Protocol Implementation
```mermaid
graph LR
    subgraph "TransformerTokenizer Wrapper"
        Init["__init__():<br/>Store HF tokenizer<br/>Extract special tokens<br/>Build vocabulary"]
        Encode["encode():<br/>Add padding<br/>Return tensors"]
        Decode["decode():<br/>Batch decode<br/>Skip special tokens"]
        Convert["convert_token_to_string():<br/>Handle Llama workaround"]
    end
    
    subgraph "HF Tokenizer"
        HFEncode["__call__()"]
        HFDecode["batch_decode()"]
        HFConvert["convert_tokens_to_string()"]
    end
    
    Encode --> HFEncode
    Decode --> HFDecode
    Convert --> HFConvert
```

### Special Token Handling

The tokenizer manages padding tokens automatically:

```python
# From outlines/models/transformers.py:78-83
if self.tokenizer.pad_token_id is None:
    self.tokenizer.pad_token_id = self.tokenizer.eos_token_id
    self.pad_token_id = self.eos_token_id
else:
    self.pad_token_id = self.tokenizer.pad_token_id
    self.pad_token = self.tokenizer.pad_token
```

**Sources:** [outlines/models/transformers.py:69-131]()

### Llama Tokenizer Workaround

The tokenizer includes special handling for Llama-family tokenizers to address space handling issues:

```python
# From outlines/models/transformers.py:102-108
def convert_token_to_string(self, token: str) -> str:
    string = self.tokenizer.convert_tokens_to_string([token])

    if token.startswith(SPIECE_UNDERLINE) or token == "<0x20>":
        return " " + string

    return string
```

**Supported Llama Variants:**
- `LlamaTokenizer`
- `LlamaTokenizerFast`
- `CodeLlamaTokenizer`
- `CodeLlamaTokenizerFast`

**Sources:** [outlines/models/transformers.py:27-66](), [outlines/models/transformers.py:102-108]()

---

## Input Processing Pipeline

### Text Model Input Flow

Title: Text Input Processing Pipeline
```mermaid
graph TB
    UserInput["User provides:<br/>str or Chat"]
    
    PrepareInputs["_prepare_model_inputs()"]
    
    FormatInput["type_adapter.format_input()"]
    EncodeInput["tokenizer.encode()"]
    
    MoveTensors["Move to device<br/>Apply device_dtype"]
    
    Result["Return:<br/>(prompts, inputs_dict)"]
    
    UserInput --> PrepareInputs
    PrepareInputs --> FormatInput
    FormatInput --> EncodeInput
    EncodeInput --> MoveTensors
    MoveTensors --> Result
```

The `_prepare_model_inputs()` method handles both single and batch inputs:

| Input Mode | Processing |
|------------|------------|
| Single (`is_batch=False`) | Format once, encode, move to device [outlines/models/transformers.py:280-285]() |
| Batch (`is_batch=True`) | Format each item in list, encode together, move to device [outlines/models/transformers.py:286-301]() |

**Sources:** [outlines/models/transformers.py:279-303]()

### Multimodal Model Input Flow

Title: Multimodal Input Processing Pipeline
```mermaid
graph TB
    UserInput["User provides:<br/>list or Chat"]
    
    PrepareInputs["_prepare_model_inputs()"]
    
    FormatInput["type_adapter.format_input()"]
    
    CheckBatch{"is_batch?"}
    
    MergeBatch["Merge batch dicts:<br/>concatenate asset lists<br/>collect text prompts"]
    SingleDict["Single dict:<br/>{'text': ..., 'images': [...]}"]
    
    ProcessorCall["processor():<br/>padding=True<br/>return_tensors='pt'"]
    
    MoveTensors["Move to device<br/>Apply device_dtype"]
    
    Result["Return:<br/>(text_prompts, inputs_dict)"]
    
    UserInput --> PrepareInputs
    PrepareInputs --> FormatInput
    FormatInput --> CheckBatch
    
    CheckBatch -->|Yes| MergeBatch
    CheckBatch -->|No| SingleDict
    
    MergeBatch --> ProcessorCall
    SingleDict --> ProcessorCall
    
    ProcessorCall --> MoveTensors
    MoveTensors --> Result
```

**Batch Merging Logic:**

When processing a batch of multimodal inputs, the adapter merges dictionaries:

```python
# From outlines/models/transformers.py:664-672
if is_batch:
    merged_prompts = defaultdict(list)
    for d in prompts:
        for key, value in d.items():
            if key == "text":
                merged_prompts[key].append(value)
            else:
                merged_prompts[key].extend(value)
```

**Sources:** [outlines/models/transformers.py:650-683]()

---

## Generation Methods

### Single Generation: `generate()`

Handles single-prompt generation with optional structured output:

| Parameter | Type | Description |
|-----------|------|-------------|
| `model_input` | `str`, `dict`, or `Chat` | User's prompt |
| `output_type` | `Optional[OutlinesLogitsProcessor]` | Constraint specification |
| `**inference_kwargs` | `Any` | Arguments passed to HF's `generate()` |

**Return Types:**
- Single sample: `str` [outlines/models/transformers.py:343-344]()
- Multiple samples (`num_return_sequences > 1`): `List[str]` [outlines/models/transformers.py:346-347]()

**Sources:** [outlines/models/transformers.py:305-349]()

### Batch Generation: `generate_batch()`

Processes multiple prompts in a single batch:

```python
# Signature from outlines/models/transformers.py:351-356
def generate_batch(
    self,
    model_input: List[Union[str, dict, Chat]],
    output_type: Optional[OutlinesLogitsProcessor] = None,
    **inference_kwargs: Any,
) -> List[Union[str, List[str]]]:
```

**Return Structure:**
- Each prompt returns `str` (single sample) or `List[str]` (multiple samples)
- Final result: `List[Union[str, List[str]]]` [outlines/models/transformers.py:366-370]()

**Example Return Shapes:**

| Configuration | Input | Output Shape |
|---------------|-------|--------------|
| 2 prompts, 1 sample each | `[p1, p2]` | `[str, str]` |
| 2 prompts, 2 samples each | `[p1, p2]` with `num_return_sequences=2` | `[[str, str], [str, str]]` |

**Sources:** [outlines/models/transformers.py:351-370](), [tests/models/test_transformers.py:155-187]()

---

## Output Decoding

The `_decode_generation()` method handles tensor-to-string conversion with multiple return shapes:

Title: Output Decoding Logic
```mermaid
graph TD
    DecodeGen["_decode_generation(generated_ids)"]
    
    CheckShape{"Tensor shape?"}
    
    Shape1D["1D tensor:<br/>Single token sequence"]
    Shape2D["2D tensor:<br/>Batch of sequences"]
    Shape3D["3D tensor:<br/>Batch with multiple samples"]
    
    Decode1["decode([tensor])[0]:<br/>Return single string"]
    Decode2["decode(tensor):<br/>Return list of strings"]
    Decode3["Loop over batch:<br/>decode each<br/>Return list of lists"]
    
    DecodeGen --> CheckShape
    
    CheckShape -->|"len(shape) == 1"| Shape1D
    CheckShape -->|"len(shape) == 2"| Shape2D
    CheckShape -->|"len(shape) == 3"| Shape3D
    
    Shape1D --> Decode1
    Shape2D --> Decode2
    Shape3D --> Decode3
```

| Tensor Shape | Scenario | Return Type |
|--------------|----------|-------------|
| 1D: `[seq_len]` | Single prompt, single sample | `str` [outlines/models/transformers.py:401-402]() |
| 2D: `[batch, seq_len]` | Multiple prompts OR single prompt with `num_return_sequences=1` | `List[str]` [outlines/models/transformers.py:404-405]() |
| 3D: `[batch, num_samples, seq_len]` | Multiple prompts with `num_return_sequences > 1` | `List[List[str]]` [outlines/models/transformers.py:407-412]() |

**Sources:** [outlines/models/transformers.py:398-412]()

---

## Encoder-Decoder Model Handling

The integration automatically detects and handles encoder-decoder models differently:

```python
# From outlines/models/transformers.py:390-394
# encoder-decoder returns output_ids only, decoder-only returns full seq ids
if self.model.config.is_encoder_decoder:
    generated_ids = output_ids
else:
    generated_ids = output_ids[:, input_ids.shape[1] :]
```

| Model Type | Output Processing | Reasoning |
|------------|------------------|-----------|
| Encoder-decoder (BART, T5) | Use `output_ids` directly | Only generates new tokens [outlines/models/transformers.py:391]() |
| Decoder-only (GPT, Llama) | Slice to remove input tokens: `output_ids[:, input_ids.shape[1]:]` | Returns full sequence including input [outlines/models/transformers.py:393]() |

**Sources:** [outlines/models/transformers.py:382-396](), [tests/models/test_transformers.py:77-99]()

---

## Structured Generation Support

The Transformers integration supports all constraint types available in Outlines because it's a steerable model with direct logits access:

| Constraint Type | Example Usage | Backend Support |
|----------------|---------------|-----------------|
| **JSON Schema** | Pydantic models, TypedDict | ✅ All backends |
| **Regex** | `Regex(r"\d{3}-\d{2}-\d{4}")` | ✅ All backends |
| **CFG** | `CFG(grammar_string)` | ✅ All backends |
| **Choice/Enum** | `Literal["a", "b", "c"]` | ✅ All backends |
| **Python types** | `int`, `float`, `bool` | ✅ All backends |

The logits processor is passed to HuggingFace's `generate()` method, where it intercepts each generation step:

```python
# Flow: User constraint → Backend → LogitsProcessor → HF generate()
output_ids = self.model.generate(
    **inputs,
    logits_processor=logits_processor,  # Enforces constraints
    **inference_kwargs,
)
```

**Sources:** [outlines/models/transformers.py:335-340](), [tests/models/test_transformers.py:122-143]()

---

## Framework Support and Deprecation

The integration historically supported multiple tensor frameworks but is now focused on PyTorch:

Title: Framework Support and Deprecation Status
```mermaid
graph TD
    CheckFramework["Detect model framework"]
    
    IsTorch{"PyTorch model?"}
    IsJax{"JAX/Flax model?"}
    IsTF{"TensorFlow model?"}
    
    TorchPath["Set tensor_library_name = 'torch'<br/>Full structured generation support"]
    JaxPath["Set tensor_library_name = 'jax'<br/>⚠️ Deprecated - no structured generation"]
    TFPath["Set tensor_library_name = 'tensorflow'<br/>⚠️ Deprecated - no structured generation"]
    
    CheckFramework --> IsTorch
    IsTorch -->|Yes| TorchPath
    IsTorch -->|No| IsJax
    IsJax -->|Yes| JaxPath
    IsJax -->|No| IsTF
    IsTF -->|Yes| TFPath
```

**Deprecation Warnings:**

Both JAX and TensorFlow support are deprecated and will be removed in version 1.4.0. Only PyTorch models support structured generation. [outlines/models/transformers.py:265-277]()

**Sources:** [outlines/models/transformers.py:248-277]()

---

## Limitations

### Streaming Not Supported

The Transformers integration does not currently support streaming generation:

```python
# From outlines/models/transformers.py:372-380
def generate_stream(self, model_input, output_type, **inference_kwargs):
    """Not available for `transformers` models.
    
    TODO: implement following completion of 
    https://github.com/huggingface/transformers/issues/30810
    """
    raise NotImplementedError(
        "Streaming is not implemented for Transformers models."
    )
```

**Sources:** [outlines/models/transformers.py:372-380](), [tests/models/test_transformers.py:230-232]()

---

## Component Summary

| Component | Purpose | Key Methods/Attributes |
|-----------|---------|----------------------|
| `from_transformers()` | Factory function for creating model instances | - [outlines/models/transformers.py:686]() |
| `Transformers` | Text-only model wrapper | `generate()`, `generate_batch()`, `_prepare_model_inputs()`, `_decode_generation()` [outlines/models/transformers.py:198]() |
| `TransformersMultiModal` | Multimodal model wrapper (inherits from `Transformers`) | `_prepare_model_inputs()` (overridden) [outlines/models/transformers.py:603]() |
| `TransformersTypeAdapter` | Text input/output formatting | `format_input()`, `format_output_type()` [outlines/models/transformers.py:133]() |
| `TransformersMultiModalTypeAdapter` | Multimodal input/output formatting | `format_input()`, `_prepare_message()`, `_extract_assets_from_content()`, `_format_asset_for_template()` [outlines/models/transformers.py:415]() |
| `TransformerTokenizer` | HF tokenizer wrapper implementing Outlines protocol | `encode()`, `decode()`, `convert_token_to_string()` [outlines/models/transformers.py:69]() |

**Sources:** All files in [outlines/models/transformers.py]()

---

