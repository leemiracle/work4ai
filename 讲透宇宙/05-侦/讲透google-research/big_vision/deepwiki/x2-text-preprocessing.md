<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/big_vision · extra page Text Preprocessing · fetched 2026-11-24 -->

# Text Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [big_vision/pp/ops_general_test.py](big_vision/pp/ops_general_test.py)
- [big_vision/pp/ops_text.py](big_vision/pp/ops_text.py)
- [big_vision/pp/ops_text_test.py](big_vision/pp/ops_text_test.py)

</details>



## Purpose and Scope

This document covers text-specific preprocessing operations in the big_vision framework. Text preprocessing operations transform raw text data into tokenized sequences suitable for model consumption. For general preprocessing pipeline architecture and operation registration, see [Preprocessing Pipeline](#2.4). For image-specific preprocessing, see the image operations in the same preprocessing system.

Text preprocessing primarily handles:
- Tokenization using SentencePiece models
- Text transformations (lowercasing, formatting)
- Label name conversions for classification tasks
- Token padding and truncation strategies

All text operations are defined in [big_vision/pp/ops_text.py:1-412]() and registered in the preprocessing operation registry.

---

## Text Preprocessing Operations Overview

Text preprocessing operations follow the same functional pattern as other preprocessing ops: they receive a data dictionary and return a modified dictionary. The most commonly used output key for tokenized text is `"labels"`.

```mermaid
graph TB
    subgraph "Text Preprocessing Flow"
        RawText["Raw Text Data<br/>{'text': 'Hello world'}"]
        PreprocessOp["Preprocessing Operation<br/>(e.g., tokenize, lower)"]
        TokenizedData["Tokenized Data<br/>{'labels': [1, 42, 123, 2]}"]
        
        RawText --> PreprocessOp
        PreprocessOp --> TokenizedData
    end
    
    subgraph "Operation Types"
        Tokenization["Tokenization<br/>get_pp_tokenize()"]
        TextTransforms["Text Transforms<br/>get_lower()<br/>get_strfmt()"]
        LabelConversion["Label Conversion<br/>get_pp_clip_i1k_label_names()<br/>get_pp_i21k_label_names()"]
        ExtractionOps["Extraction<br/>get_coco_captions()"]
    end
    
    PreprocessOp -.-> Tokenization
    PreprocessOp -.-> TextTransforms
    PreprocessOp -.-> LabelConversion
    PreprocessOp -.-> ExtractionOps
```

Sources: [big_vision/pp/ops_text.py:15-22]()

---

## Tokenization with SentencePiece

### Known Tokenizer Models

The framework provides several pre-configured SentencePiece tokenizer models accessible by name:

| Tokenizer Name | Vocabulary Size | Description | Model Path |
|---------------|-----------------|-------------|------------|
| `mc4` | 250,000 | Multilingual models (mT5, PaLI) | `gs://t5-data/vocabs/mc4.250000.100extra/` |
| `cc_all` | 32,000 | All languages | `gs://t5-data/vocabs/cc_all.32000/` |
| `c4_en` | 32,000 | English only (default) | `gs://t5-data/vocabs/cc_en.32000/` |
| `t5` | 32,100 | cc_all + 100 extra dummy tokens | `gs://t5-data/vocabs/cc_all.32000.100extra/` |
| `mt5` | 250,100 | mc4 + 100 extra dummy tokens | `gs://t5-data/vocabs/mc4.250000.100extra/` |

Sources: [big_vision/pp/ops_text.py:49-60]()

### Core Tokenization Function

The `tokenize()` function [big_vision/pp/ops_text.py:77-112]() provides the low-level tokenization logic with padding and EOS token handling:

```mermaid
graph TB
    InputText["Input Text<br/>(string or batch)"]
    TokenizerTokenize["tokenizer.tokenize()<br/>(TensorFlow Text)"]
    CheckMultiText{"multi_text<br/>flag?"}
    
    SingleTextPath["Single Text Path"]
    MultiTextPath["Multi-Text Path<br/>to_tensor()<br/>reshape()<br/>map_fn()"]
    
    PadLogic["Padding Logic"]
    ForceEOS{"force_eos<br/>flag?"}
    TruncateWithEOS["Truncate to max_len-1<br/>Keep final EOS token"]
    SimpleTruncate["Truncate to max_len<br/>Pad with pad_value"]
    
    FinalTokens["Final Tokens<br/>[max_len]"]
    
    InputText --> TokenizerTokenize
    TokenizerTokenize --> CheckMultiText
    CheckMultiText -->|No| SingleTextPath
    CheckMultiText -->|Yes| MultiTextPath
    
    SingleTextPath --> PadLogic
    MultiTextPath --> PadLogic
    
    PadLogic --> ForceEOS
    ForceEOS -->|Yes| TruncateWithEOS
    ForceEOS -->|No| SimpleTruncate
    
    TruncateWithEOS --> FinalTokens
    SimpleTruncate --> FinalTokens
```

Sources: [big_vision/pp/ops_text.py:77-112]()

---

## EOS Token Handling Strategies

The `get_pp_tokenize()` operation [big_vision/pp/ops_text.py:114-203]() provides three distinct strategies for handling end-of-sentence (EOS) tokens, controlled by the `eos` parameter:

### Strategy Comparison

Assuming `max_len=3`, `id("</s>")=1`, `id("a")=2`, and `pad_value=0`:

| Strategy | Short Text ("a") | Medium Text ("aa") | Long Text ("aaa") | Use Case |
|----------|------------------|-------------------|-------------------|----------|
| `eos="none"` | `[2, 0, 0]` | `[2, 2, 0]` | `[2, 2, 2]` | No EOS needed |
| `eos="yes"` | `[2, 1, 0]` | `[2, 2, 1]` | `[2, 2, 2]` | Generative models learning to predict EOS |
| `eos="sticky"` | `[2, 1, 0]` | `[2, 2, 1]` | `[2, 2, 1]` | Contrastive models using last token |

With `eos="sticky"` and `pad_value=1`:

| Text | Result | Description |
|------|--------|-------------|
| "a" | `[2, 1, 1]` | EOS followed by EOS padding |
| "aa" | `[2, 2, 1]` | Natural EOS position |
| "aaa" | `[2, 2, 1]` | EOS forced at end |

**Key Insight**: The `"sticky"` mode ensures the last token is always EOS, making it suitable for models that pool embeddings from the final position (similar to BERT's `[CLS]` token pattern in contrastive models like CLIP).

Sources: [big_vision/pp/ops_text.py:125-154]()

### EOS Handling Implementation

```mermaid
graph LR
    subgraph "eos='none'"
        NoneInput["'aaa'"] --> NoneTokenize["Tokenize without EOS"]
        NoneTokenize --> NoneTrunc["Truncate [2,2,2]"]
    end
    
    subgraph "eos='yes'"
        YesInput["'aaa'"] --> YesTokenize["Tokenize with EOS<br/>[2,2,2,1]"]
        YesTokenize --> YesTrunc["Simple truncate<br/>[2,2,2]"]
    end
    
    subgraph "eos='sticky'"
        StickyInput["'aaa'"] --> StickyTokenize["Tokenize with EOS<br/>[2,2,2,1]"]
        StickyTokenize --> StickyForce["Force EOS at end<br/>[2,2,1]"]
    end
```

Sources: [big_vision/pp/ops_text.py:83-98](), [big_vision/pp/ops_text.py:175-176]()

---

## SentencepieceTokenizer Class

The `SentencepieceTokenizer` class [big_vision/pp/ops_text.py:322-411]() wraps TensorFlow Text's SentencePiece implementation and provides a clean interface for tokenization operations.

### Architecture and Initialization

```mermaid
graph TB
    subgraph "Initialization"
        ModelPath["Model Path or Name<br/>('c4_en', 'mc4', etc.)"]
        KnownTokenizers["KNOWN_TOKENIZERS<br/>Dictionary lookup"]
        ModelBytes["Load Model Bytes<br/>from GCS"]
        
        TokensetsParam["tokensets Parameter<br/>(e.g., ['loc', 'seg'])"]
        GetExtraTokens["bv_tok.get_extra_tokens()"]
        AddPieces["_add_pieces()<br/>Extend vocabulary"]
        
        LoadProcessor["SPProcessor()<br/>LoadFromSerializedProto()"]
        
        ModelPath --> KnownTokenizers
        KnownTokenizers --> ModelBytes
        TokensetsParam --> GetExtraTokens
        ModelBytes --> AddPieces
        GetExtraTokens --> AddPieces
        AddPieces --> LoadProcessor
    end
    
    subgraph "Core Methods"
        ToInt["to_int(text, bos, eos)<br/>String → Token IDs"]
        ToStr["to_str(tokens, stop_at_eos)<br/>Token IDs → String"]
        ToPiece["to_piece(idx)<br/>ID → String piece"]
        
        Properties["Properties:<br/>pad_token<br/>eos_token<br/>bos_token<br/>vocab_size"]
    end
    
    subgraph "TensorFlow Operations"
        ToIntTF["to_int_tf_op()<br/>TF graph-compatible"]
        ToStrTF["to_str_tf_op()<br/>TF graph-compatible"]
    end
    
    LoadProcessor --> ToInt
    LoadProcessor --> ToStr
    LoadProcessor --> ToPiece
    LoadProcessor --> Properties
    
    ToInt -.-> ToIntTF
    ToStr -.-> ToStrTF
```

Sources: [big_vision/pp/ops_text.py:322-411]()

### Key Methods

#### `to_int(text, *, bos=False, eos=False)`
Converts text to token IDs. Supports both single strings and lists of strings.

```python
# Single text
tokens = tokenizer.to_int("Hello world")  # [123, 456, 789]

# With BOS/EOS
tokens = tokenizer.to_int("Hello", bos=True, eos=True)  # [1, 123, 2]

# Batch of texts
tokens = tokenizer.to_int(["Hello", "World"])  # [[123], [456]]
```

Sources: [big_vision/pp/ops_text.py:340-349]()

#### `to_str(tokens, *, stop_at_eos=True)`
Converts token IDs back to text. The `stop_at_eos` flag controls whether decoding terminates at the first EOS token.

```python
# Stop at EOS (default)
text = tokenizer.to_str([123, 2, 456])  # Returns text up to EOS

# Decode all tokens
text = tokenizer.to_str([123, 2, 456], stop_at_eos=False)  # Decodes all
```

Sources: [big_vision/pp/ops_text.py:351-362]()

### Vocabulary Extension with Tokensets

The tokenizer supports extending the base vocabulary with special tokens through the `tokensets` parameter. This is commonly used for adding location tokens (`<loc0000>` through `<loc1023>`) or segmentation tokens.

```mermaid
graph LR
    BaseModel["Base SentencePiece<br/>Model (e.g., 256k vocab)"]
    Tokensets["tokensets=['loc', 'seg']"]
    GetExtras["bv_tok.get_extra_tokens()<br/>Registry lookup"]
    ExtraTokens["Extra Tokens:<br/><loc0000>...<loc1023><br/><seg001>...<seg128>"]
    AddPieces["_add_pieces()<br/>Update model proto"]
    ExtendedModel["Extended Model<br/>(256k + 1024 + 128)"]
    
    BaseModel --> AddPieces
    Tokensets --> GetExtras
    GetExtras --> ExtraTokens
    ExtraTokens --> AddPieces
    AddPieces --> ExtendedModel
```

Sources: [big_vision/pp/ops_text.py:331-338](), [big_vision/pp/ops_text.py:274-309]()

---

## Text Transformation Operations

### Lowercasing: `get_lower()`

Simple operation that lowercases text, commonly used before tokenization to normalize input.

```python
# Usage in preprocessing pipeline
"lower|tokenize(max_len=32, eos='sticky')"
```

Sources: [big_vision/pp/ops_text.py:239-247]()

### String Formatting: `get_strfmt()`

Formats strings using template syntax with data from the input dictionary. Useful for constructing prompts or combining multiple fields.

```mermaid
graph LR
    DataDict["Data Dictionary<br/>{'label': 'cat'<br/>'count': 5}"]
    Template["Template String<br/>'A photo of {count} {label}s'"]
    Parser["string.Formatter().parse()"]
    Constructor["Build output:<br/>literals + field values"]
    Output["Output String<br/>'A photo of 5 cats'"]
    
    DataDict --> Constructor
    Template --> Parser
    Parser --> Constructor
    Constructor --> Output
```

**Example Usage:**
```python
# Create prompt from label
"strfmt(template='A photo of a {label}', outkey='text')"

# Combine multiple fields
"strfmt(template='Question: {question}. Answer: {answer}')"
```

Sources: [big_vision/pp/ops_text.py:250-271]()

### Label Name Conversion

Two operations convert numeric labels to text class names:

#### `get_pp_clip_i1k_label_names()`
Converts ImageNet-1k label indices to CLIP-style class names.

```python
# Input: {"label": 0}
# Output: {"labels": "tench"}
```

Sources: [big_vision/pp/ops_text.py:217-225]()

#### `get_pp_i21k_label_names()`
Converts ImageNet-21k label indices to class name strings.

```python
# Input: {"label": 0}
# Output: {"labels": "organism"}
```

Sources: [big_vision/pp/ops_text.py:228-236]()

---

## Integration with Preprocessing Pipeline

Text operations integrate seamlessly with the preprocessing pipeline DSL. They are registered in the operation registry and can be composed with other operations.

### Registration Pattern

```mermaid
graph TB
    Registry["Registry.register()<br/>decorator"]
    OpFunction["Operation Function<br/>get_pp_tokenize()"]
    InKeyOutKey["@utils.InKeyOutKey<br/>decorator"]
    
    RegisteredOp["Registered Operation<br/>'preprocess_ops.tokenize'"]
    PipelineString["Pipeline String<br/>'tokenize(max_len=32,eos=sticky)'"]
    Builder["pp/builder.py<br/>get_preprocess_fn()"]
    
    Registry --> OpFunction
    InKeyOutKey --> OpFunction
    OpFunction --> RegisteredOp
    RegisteredOp --> PipelineString
    PipelineString --> Builder
```

Sources: [big_vision/pp/ops_text.py:114](), [big_vision/pp/ops_text.py:322]()

### Common Pipeline Patterns

#### Contrastive Learning (CLIP-style)
```python
# Image-text pairing with sticky EOS for embedding pooling
"lower|tokenize(max_len=32, eos='sticky', pad_value=1)"
```

#### Generative Modeling
```python
# Learn to predict EOS token
"lower|tokenize(max_len=128, eos='yes', pad_value=0)"
```

#### Classification with Text Labels
```python
# Convert numeric labels to text, then format
"clip_i1k_label_names|strfmt(template='A photo of a {labels}')|tokenize"
```

#### Multi-field Text Construction
```python
# Combine caption with metadata
"strfmt(template='{caption} Taken in {location}')|lower|tokenize"
```

Sources: [big_vision/pp/ops_text.py:114-203]()

---

## Special Considerations

### Multi-Text Handling

The `sample_if_multi` parameter in `get_pp_tokenize()` controls behavior when input contains multiple texts:

- `sample_if_multi=True`: Randomly selects one text (deprecated pattern)
- `sample_if_multi=False`: Processes all texts, preserving batch dimensions

```mermaid
graph TB
    MultiInput["Input: ['Hello', 'World']"]
    CheckFlag{"sample_if_multi?"}
    
    Sample["Sample One:<br/>Randomly pick 'Hello' or 'World'"]
    ProcessAll["Process All:<br/>[[tok_hello], [tok_world]]"]
    
    SingleOutput["Output: [tok_single]"]
    BatchOutput["Output: [[tok1], [tok2]]"]
    
    MultiInput --> CheckFlag
    CheckFlag -->|True| Sample
    CheckFlag -->|False| ProcessAll
    
    Sample --> SingleOutput
    ProcessAll --> BatchOutput
```

**Note**: The `sample_if_multi=True` path is deprecated. Use explicit `choice()` and `setdefault()` operations instead.

Sources: [big_vision/pp/ops_text.py:184-189]()

### Padding Token Selection

The `pad_value` parameter can be either:
- An integer token ID
- A string (e.g., `"<pad>"`) which gets tokenized to its first token

This flexibility allows matching model-specific padding conventions:

```python
# Padding with 0 (common default)
tokenize(max_len=32, pad_value=0)

# Padding with EOS (for contrastive models)
tokenize(max_len=32, eos='sticky', pad_value=1)

# Padding with explicit token
tokenize(max_len=32, pad_value="<pad>")
```

Sources: [big_vision/pp/ops_text.py:180-181]()

### TensorFlow Graph Compatibility

The `SentencepieceTokenizer` class provides both eager and graph-mode operations:

- `to_int()`, `to_str()`: Python-native, works in eager mode
- `to_int_tf_op()`, `to_str_tf_op()`: TensorFlow operations for use in `tf.data` pipelines

The graph-compatible versions use `tf.py_function()` internally to wrap the SentencePiece C++ implementation.

Sources: [big_vision/pp/ops_text.py:390-411]()

---

## Testing and Validation

The test suite [big_vision/pp/ops_text_test.py:1-201]() validates:

1. **Tokenization correctness**: Round-trip encoding/decoding
2. **EOS handling**: All three strategies (`none`, `yes`, `sticky`)
3. **Tokenset extension**: Adding special tokens like `<loc0000>`
4. **Batch processing**: Single vs. multiple texts
5. **TensorFlow integration**: Both eager and graph modes

Example test pattern:
```python
def test_sentencepiece_tokenizer(self):
    tok = pp.SentencepieceTokenizer("test_model.model")
    assert tok.to_int("blah") == [80, 180, 60]
    assert tok.to_str([80, 180, 60]) == "blah"
```

Sources: [big_vision/pp/ops_text_test.py:88-117]()

---

