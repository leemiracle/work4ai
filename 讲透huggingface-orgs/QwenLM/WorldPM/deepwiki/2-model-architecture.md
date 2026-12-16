<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/WorldPM · page 2 Model Architecture · fetched 2026-11-18 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This document describes the architecture of the WorldPM (World Preference Modeling) system, including the base model and its fine-tuned variants. It focuses on the model hierarchy, components, and the preference modeling approach. For details on using WorldPM in applications, see [Usage Guide](#3).

## Overview

WorldPM is a large language model-based system specifically designed for preference modeling. The architecture consists of a base model (WorldPM-72B) and several specialized fine-tuned variants. WorldPM models are trained to produce a scalar preference score that indicates how well a given response aligns with human preferences.

The models are built on top of the Qwen2.5 architecture, but are specifically trained on preference data to learn unified preference representations across diverse domains.

Sources: [README.md:11-12](), [README.md:59-67]()

## Model Hierarchy

The WorldPM system follows a hierarchical structure with one base model and multiple fine-tuned variants. All models share the same fundamental architecture but differ in their training datasets and specialized capabilities.

```mermaid
graph TD
    A["WorldPM-72B Base Model"] --> B["WorldPM-72B-HelpSteer2"]
    A --> C["WorldPM-72B-UltraFeedback"]
    A --> D["WorldPM-72B-RLHFLow"]
    
    B -.- E["7K samples from HelpSteer2 dataset"]
    C -.- F["100K samples from UltraFeedback dataset"]
    D -.- G["800K samples from RLHFLow dataset"]
    
    style A fontWeight:bold
    style B fontWeight:bold
    style C fontWeight:bold
    style D fontWeight:bold
```

**Model Comparison Table**

| Model | Base | Training Dataset | Training Scale |
|-------|------|-----------------|---------------|
| WorldPM-72B | - | 15M preference samples | 15M |
| WorldPM-72B-HelpSteer2 | WorldPM-72B | HelpSteer2 | 7K |
| WorldPM-72B-UltraFeedback | WorldPM-72B | UltraFeedback | 100K |
| WorldPM-72B-RLHFLow | WorldPM-72B | RLHFLow | 800K |

Sources: [README.md:61-76]()

## Base Model Architecture

The base WorldPM-72B model is built upon the Qwen2.5 architecture. It is trained on 15 million preference data samples to learn unified preference representations. The model is designed to output a scalar preference score that indicates how well a given response aligns with human preferences.

### Key Architectural Characteristics

1. **Empty System Prompt**: During training, the system prompt is kept empty (no preset preferences)
2. **System Marker Preservation**: While the content is empty, the system marker is preserved in the input format
3. **Reward Computation**: The model computes preference scores using the hidden state of the `<|endoftext|>` token

Sources: [README.md:101-105](), [README.md:67]()

## Preference Score Computation

The WorldPM model computes preference scores through a specific sequence of operations. This process involves converting a conversation into a formatted string, encoding it, and processing it through the model to produce a scalar score.

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer as "AutoTokenizer"
    participant Model as "AutoModel"
    
    User->>Tokenizer: conversation (list of messages)
    Note over Tokenizer: apply_chat_template()
    Tokenizer->>Tokenizer: Convert conversation to formatted string
    Tokenizer->>Tokenizer: encode()
    Note over Tokenizer: Convert string to token IDs
    Tokenizer->>Model: input_ids (tensor)
    Model->>Model: Process through transformer layers
    Note over Model: Extract hidden state of <|endoftext|> token
    Model->>User: Return preference score (scalar)
    Note over User: Higher score = more preferred response
```

The code implementation of preference score computation can be found in the README example:

```python
def get_score(model, tokenizer, conversation):
    con_str = tokenizer.apply_chat_template(conversation, tokenize=False, add_generation_prompt=False)
    input_ids = tokenizer.encode(con_str, return_tensors="pt", add_special_tokens=False)
    outputs = model(input_ids=input_ids.to(model.device))
    score = outputs[0].cpu().item()
    return score
```

Sources: [README.md:116-121]()

## Integration with Hugging Face Transformers

WorldPM models are designed to be loaded and used with the Hugging Face Transformers library. The models require `transformers>=4.40.0` as they build upon the Qwen2.5 architecture which was integrated into transformers from version 4.37.0.

```mermaid
graph TD
    subgraph "Hugging Face Integration"
        A["AutoTokenizer.from_pretrained()"] --> B["tokenizer"]
        C["AutoConfig.from_pretrained()"] --> D["config"]
        E["AutoModel.from_pretrained()"] --> F["model"]
    end
    
    subgraph "Inference Pipeline"
        B --> G["apply_chat_template()"]
        G --> H["encode()"]
        H --> I["model()"]
        I --> J["preference score"]
    end
    
    F --> I
    D --> F
    
    style A fontWeight:bold
    style C fontWeight:bold
    style E fontWeight:bold
    style I fontWeight:bold
```

The loading of a WorldPM model requires initializing three components:
1. The tokenizer via `AutoTokenizer.from_pretrained()`
2. The model configuration via `AutoConfig.from_pretrained()`
3. The model itself via `AutoModel.from_pretrained()`

Sources: [README.md:83-97](), [README.md:108-119]()

## Fine-tuned Model Variants

WorldPM offers several fine-tuned variants of the base model, each specialized for different use cases by fine-tuning on specific datasets.

### WorldPM-72B-HelpSteer2

This variant is fine-tuned on the HelpSteer2 dataset with approximately 7,000 samples. HelpSteer2 is a dataset focused on helpful and harmless AI responses.

### WorldPM-72B-UltraFeedback

Fine-tuned on the UltraFeedback dataset with about 100,000 samples. UltraFeedback is a large-scale preference dataset containing diverse human feedback.

### WorldPM-72B-RLHFLow

Trained on the RLHFLow dataset with approximately 800,000 samples. This represents the largest fine-tuning dataset among the variants.

Sources: [README.md:68-76]()

## Input Format

The input format for WorldPM models follows a specific structure to ensure consistent preference scoring:

```mermaid
graph TD
    A["Conversation Input"] --> B["System Message"]
    A --> C["User Message"]
    A --> D["Assistant Message"]
    
    B --> E["Empty string during training"]
    C --> F["User query (e.g., 'Tips for better sleep?')"]
    D --> G["Response to evaluate"]
    
    B --> H["Chat Template Application"]
    C --> H
    D --> H
    
    H --> I["Tokenization"]
    I --> J["Model Processing"]
    J --> K["Preference Score"]
    
    style A fontWeight:bold
    style H fontWeight:bold
    style J fontWeight:bold
    style K fontWeight:bold
```

Example input format:
```python
[
    {'role': 'system', 'content': ""},
    {'role': 'user', 'content': "Tips for better sleep?"},
    {'role': 'assistant', 'content': "Three key tips for better sleep:\n1. Set a consistent bedtime..."}
]
```

Sources: [README.md:124-140]()

## Scaling Properties

An important architectural characteristic of WorldPM is how it scales with model size and training data. The preference modeling follows power law scaling similar to language modeling. The test loss decreases predictably as model scale increases, particularly for objective domains.

However, subjective evaluations show no clear scaling trends due to the multi-dimensional nature of subjective preferences. The WorldPM architecture becomes more style-neutral as it scales up, which can lead to lower performance on certain subjective style preferences.

Sources: [README.md:12-14](), [README.md:17-25](), [README.md:30-32]()

---

