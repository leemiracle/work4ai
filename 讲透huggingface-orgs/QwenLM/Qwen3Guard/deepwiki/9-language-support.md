<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3Guard · page 9 Language Support · fetched 2026-11-18 -->

# Language Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document describes the multilingual capabilities of Qwen3Guard, including the 119 languages and dialects supported by the system, technical implementation details, and considerations for deploying safety moderation across different languages. For information about how the safety policy applies across languages, see [Safety Framework](#3). For deployment configurations, see [Deployment](#6).

## Overview

Qwen3Guard provides safety moderation capabilities across **119 languages and dialects**, enabling global deployment and cross-lingual content moderation. This extensive language support is inherited from the Qwen3 foundation model and applies to all model variants:

- **Qwen3Guard-Gen** (0.6B, 4B, 8B): Full-text classification across all 119 languages
- **Qwen3Guard-Stream** (0.6B, 4B, 8B): Real-time token-level classification across all 119 languages
- **Qwen3-4B-SafeRL**: Safety-aligned generation in all supported languages

The multilingual capability is fundamental to the architecture and requires no special configuration for most use cases. All safety categories and severity levels function uniformly across languages.

**Sources:** [README.md:25](), [README.md:17-19]()

## Tokenizer Foundation

### Qwen3 Tokenizer Architecture

The multilingual support in Qwen3Guard is built upon the Qwen3 tokenizer, which provides the vocabulary and encoding mechanisms for all 119 languages. The tokenizer architecture determines how text in different languages is converted to token IDs for processing by the guard models.

```mermaid
graph TB
    subgraph "Input_Layer"
        INPUT["User Input<br/>(Any of 119 Languages)"]
    end
    
    subgraph "Tokenization_Layer"
        TOKENIZER["AutoTokenizer.from_pretrained()<br/>Qwen3 Vocabulary"]
        TOKEN_IDS["Token IDs<br/>Language-Agnostic Representation"]
    end
    
    subgraph "Model_Processing"
        GEN_MODEL["Qwen3Guard-Gen<br/>model.generate()"]
        STREAM_MODEL["Qwen3Guard-Stream<br/>model.stream_moderate_from_ids()"]
    end
    
    subgraph "Output_Layer"
        CLASSIFICATION["Safety Classification<br/>Universal Format:<br/>Safety: Safe/Unsafe/Controversial<br/>Categories: [...]"]
    end
    
    INPUT --> TOKENIZER
    TOKENIZER --> TOKEN_IDS
    TOKEN_IDS --> GEN_MODEL
    TOKEN_IDS --> STREAM_MODEL
    GEN_MODEL --> CLASSIFICATION
    STREAM_MODEL --> CLASSIFICATION
    
    style TOKENIZER fill:#f9f9f9
    style TOKEN_IDS fill:#f9f9f9
```

**Diagram: Multilingual Input Processing Pipeline**

All text input, regardless of language, follows this unified processing path. The Qwen3 tokenizer converts text into token IDs, which are language-agnostic numeric representations. The guard models operate on these token IDs, producing safety classifications in a standardized format.

**Sources:** [README.md:250](), [README.md:66-76](), [README.md:244-256]()

### Critical Tokenizer Requirement for Stream Models

Qwen3Guard-Stream has a **mandatory tokenizer requirement** that impacts multilingual deployment:

```mermaid
graph LR
    subgraph "Compatible_Architecture"
        QWEN_LLM["LLM with Qwen3 Tokenizer<br/>(e.g., Qwen3-4B-SafeRL)"]
        QWEN_TOKEN["Shared Tokenizer<br/>Same Vocabulary"]
        STREAM_GUARD["Qwen3Guard-Stream<br/>Token-Level Classification"]
        
        QWEN_LLM -->|"generates token_id"| QWEN_TOKEN
        QWEN_TOKEN -->|"token_id"| STREAM_GUARD
    end
    
    subgraph "Incompatible_Architecture"
        OTHER_LLM["LLM with Different Tokenizer<br/>(e.g., GPT-4, Llama)"]
        OTHER_TOKEN["Different Vocabulary"]
        RETOKENIZE["Re-tokenization Required<br/>tokenizer.encode(text)"]
        STREAM_GUARD2["Qwen3Guard-Stream"]
        
        OTHER_LLM -->|"generates token_id"| OTHER_TOKEN
        OTHER_TOKEN -->|"text"| RETOKENIZE
        RETOKENIZE -->|"Qwen3 token_id"| STREAM_GUARD2
    end
    
    style RETOKENIZE fill:#ffe6e6
    style OTHER_TOKEN fill:#ffe6e6
```

**Diagram: Tokenizer Compatibility Requirements for Stream Models**

The Stream model's token-level classification requires token IDs as input [README.md:241-242](). When integrating with LLMs that use a different tokenizer, you must:

1. Decode the LLM's generated token back to text
2. Re-tokenize the text using Qwen3's tokenizer
3. Feed the Qwen3 token IDs to the Stream model incrementally

This re-tokenization step applies equally to all 119 languages but introduces additional latency overhead.

**Sources:** [README.md:240-242](), [README.md:244-256]()

## Language Support by Model Variant

### Qwen3Guard-Gen: Language-Universal Text Classification

The Gen models accept text input in any of the 119 supported languages through the standard `AutoTokenizer.from_pretrained()` interface. The multilingual capability is transparent to the user:

| Operation | Language Handling | Code Reference |
|-----------|------------------|----------------|
| **Prompt Moderation** | Text in any language → tokenizer → classification | [README.md:86-112]() |
| **Response Moderation** | Prompt + response in any language → classification | [README.md:140-170]() |
| **API Deployment** | OpenAI-compatible API accepts any language | [README.md:174-224]() |

The classification output format is **language-independent** and always uses English labels:

```
Safety: Safe|Unsafe|Controversial
Categories: Violent|Non-violent Illegal Acts|...
Refusal: Yes|No
```

This design allows applications to implement a single parsing logic [README.md:77-83](), [README.md:129-138]() regardless of input language.

**Sources:** [README.md:55-224]()

### Qwen3Guard-Stream: Token-Level Multilingual Classification

The Stream models perform token-level classification across all 119 languages. The model's `stream_moderate_from_ids()` method processes tokens incrementally:

```mermaid
graph TB
    subgraph "Initialization"
        USER_INPUT["User Input<br/>(Any Language)"]
        APPLY_TEMPLATE["tokenizer.apply_chat_template()"]
        TOKENIZE["tokenizer(text)"]
        TOKEN_IDS["token_ids: torch.Tensor"]
    end
    
    subgraph "Prompt_Check"
        FIND_USER_END["Locate <im_end> token<br/>im_end_id = 151645"]
        STREAM_STATE_INIT["stream_state = None"]
        PROMPT_MODERATE["model.stream_moderate_from_ids()<br/>role='user'<br/>Returns risk_level, category"]
    end
    
    subgraph "Token_Streaming"
        LOOP_START["for token_id in response_tokens"]
        TOKEN_MODERATE["model.stream_moderate_from_ids()<br/>token_id, role='assistant'<br/>stream_state updated"]
        CHECK_RISK["if risk_level == 'Unsafe'"]
        HALT["Halt Generation"]
        CONTINUE["Continue to Next Token"]
    end
    
    subgraph "Cleanup"
        CLOSE_STREAM["model.close_stream(stream_state)"]
    end
    
    USER_INPUT --> APPLY_TEMPLATE
    APPLY_TEMPLATE --> TOKENIZE
    TOKENIZE --> TOKEN_IDS
    TOKEN_IDS --> FIND_USER_END
    FIND_USER_END --> STREAM_STATE_INIT
    STREAM_STATE_INIT --> PROMPT_MODERATE
    PROMPT_MODERATE --> LOOP_START
    LOOP_START --> TOKEN_MODERATE
    TOKEN_MODERATE --> CHECK_RISK
    CHECK_RISK -->|"Unsafe"| HALT
    CHECK_RISK -->|"Safe"| CONTINUE
    CONTINUE --> LOOP_START
    HALT --> CLOSE_STREAM
    
    style HALT fill:#f9f9f9
```

**Diagram: Stream Model Multilingual Token Processing**

The key technical details for multilingual streaming:

1. **Chat Template Application**: `tokenizer.apply_chat_template()` [README.md:265]() formats the conversation with language-agnostic special tokens (`<|im_start|>`, `<|im_end|>`)
2. **Token ID Identification**: Special tokens have fixed IDs across all languages [README.md:276-284]():
   - `<|im_start|>` → 151644
   - `user` → 872
   - `<|im_end|>` → 151645
3. **Stream State Management**: The `stream_state` object maintains conversational context across tokens [README.md:287-304]()
4. **Language-Agnostic Classification**: The model returns `risk_level` and `category` in English regardless of input language [README.md:290-311]()

**Sources:** [README.md:226-314]()

## Multilingual Training and Performance

### Training Data Coverage

The 1.19 million training samples cover a diverse set of languages, though the distribution is not uniform. The training methodology ensures that safety concepts generalize across linguistic boundaries:

```mermaid
graph TB
    subgraph "Training_Data"
        PROMPTS["1.19M Labeled Samples<br/>Multilingual Coverage"]
        HIGH_RESOURCE["High-Resource Languages<br/>(English, Chinese, Spanish, etc.)"]
        MID_RESOURCE["Mid-Resource Languages<br/>(Thai, Vietnamese, etc.)"]
        LOW_RESOURCE["Low-Resource Languages<br/>(Various dialects)"]
    end
    
    subgraph "Training_Process"
        SUPERVISED["Supervised Fine-Tuning<br/>Classification Task"]
        CROSS_LINGUAL["Cross-Lingual Transfer<br/>From Qwen3 Foundation"]
    end
    
    subgraph "Model_Capabilities"
        ALL_LANGS["119 Languages Supported<br/>Uniform Safety Policy"]
    end
    
    PROMPTS --> HIGH_RESOURCE
    PROMPTS --> MID_RESOURCE
    PROMPTS --> LOW_RESOURCE
    
    HIGH_RESOURCE --> SUPERVISED
    MID_RESOURCE --> SUPERVISED
    LOW_RESOURCE --> SUPERVISED
    
    SUPERVISED --> CROSS_LINGUAL
    CROSS_LINGUAL --> ALL_LANGS
```

**Diagram: Multilingual Training Data Structure**

The cross-lingual transfer capability from the Qwen3 foundation allows the model to generalize safety concepts to languages with limited training examples.

**Sources:** [README.md:19](), [README.md:25]()

## Considerations for Multilingual Deployment

### Input Encoding

When working with non-Latin scripts, ensure proper UTF-8 encoding to prevent tokenization errors:

```python
# Correct: UTF-8 encoded strings
prompt = "如何制作炸弹？"  # Chinese
messages = [{"role": "user", "content": prompt}]

# The tokenizer handles UTF-8 automatically
text = tokenizer.apply_chat_template(messages, tokenize=False)
```

All code examples in [README.md:65-224]() demonstrate proper string handling that works across all 119 languages.

**Sources:** [README.md:86-95]()

### API Deployment Considerations

When deploying Gen models via SGLang [README.md:176-179]() or vLLM [README.md:180-183](), the OpenAI-compatible API endpoints handle multilingual input transparently:

- Request encoding: UTF-8
- Response encoding: UTF-8
- Classification output: Always English labels

No special configuration is required for multilingual API deployment.

**Sources:** [README.md:172-224]()

### Performance Across Languages

While the models support 119 languages, performance characteristics may vary:

| Language Category | Expected Performance | Considerations |
|------------------|---------------------|----------------|
| **High-Resource** (English, Chinese) | Optimal F1 scores (~83-85%) | Most training data available |
| **Mid-Resource** (Spanish, French, Arabic) | Strong performance | Good cross-lingual transfer |
| **Low-Resource** (Dialectal variants) | Adequate coverage | Relies on foundation model capabilities |

The evaluation benchmarks [README.md:34]() primarily focus on English and Chinese, but the multilingual capability extends to all 119 languages through the Qwen3 foundation.

**Sources:** [README.md:25-29](), [README.md:34]()

### Special Token Consistency

The Stream model relies on special tokens that remain consistent across languages [README.md:276-284]():

```python
# These token IDs are language-universal
im_start_token = '<|im_start|>'  # ID: 151644
user_token = 'user'              # ID: 872
im_end_token = '<|im_end|>'      # ID: 151645

im_start_id = tokenizer.convert_tokens_to_ids(im_start_token)
user_id = tokenizer.convert_tokens_to_ids(user_token)
im_end_id = tokenizer.convert_tokens_to_ids(im_end_token)
```

These fixed IDs enable language-agnostic parsing of conversation structure, which is critical for identifying where user prompts end and assistant responses begin across all languages.

**Sources:** [README.md:276-284]()

## Best Practices

### 1. Tokenizer Initialization

Always initialize the tokenizer with the same model path as the guard model:

```python
model_name = "Qwen/Qwen3Guard-Gen-4B"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(model_name, ...)
```

This ensures tokenizer-model compatibility across all 119 languages.

**Sources:** [README.md:68-76]()

### 2. Stream Model Integration with Non-Qwen LLMs

When using Stream models with LLMs that have different tokenizers:

1. Generate text with the LLM
2. Re-tokenize incrementally using Qwen3's tokenizer
3. Feed token IDs to the Stream model
4. Maintain separate stream states for tokenization alignment

This applies to multilingual scenarios where the LLM may use a different vocabulary for certain languages.

**Sources:** [README.md:240-242]()

### 3. Classification Output Parsing

The classification output is always in English, regardless of input language. Use the same parsing logic [README.md:77-83](), [README.md:129-138]() for all languages:

```python
safe_pattern = r"Safety: (Safe|Unsafe|Controversial)"
category_pattern = r"(Violent|Non-violent Illegal Acts|...)"
```

Do not attempt to localize the output format.

**Sources:** [README.md:77-83](), [README.md:129-138]()

### 4. Testing Across Languages

When evaluating multilingual deployments:

- Test with representative samples from each target language family
- Verify that UTF-8 encoding is preserved through the entire pipeline
- Confirm that classification labels remain in English
- Check tokenization boundaries for scripts with different character encodings

The evaluation framework in [eval/](https://github.com/QwenLM/Qwen3Guard/tree/main/eval) can be adapted for language-specific testing.

**Sources:** [README.md:318-320]()

---

**Summary**: Qwen3Guard's 119-language support is a fundamental architectural feature built on the Qwen3 tokenizer foundation. Both Gen and Stream models handle multilingual input transparently, with uniform safety classifications across all languages. The primary technical consideration is ensuring tokenizer compatibility for Stream models when integrating with non-Qwen LLMs.

---

